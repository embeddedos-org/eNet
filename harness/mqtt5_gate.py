#!/usr/bin/env python3
"""CONN5 MQTT 5 broker-negotiation gate: reference decision model.

Implements the decision logic of
docs/mqtt5-broker-negotiation-gate.md as pure functions so the
acceptance vectors (CONN5-V1..V4) run in CI today. This is NOT a
broker or Home Assistant integration: it opens no sockets and
proves nothing about any real broker. Running the vectors against
a live broker + HA pair is the HM2/EoSim consumption step.

Fail-closed throughout: undeclared capability is not deployable,
a refused MQTT 5 CONNECT never falls back to 3.1.1 on the
HA-facing leg, and retry is bounded.
"""

from dataclasses import dataclass, field

MQTT5 = "5"
MQTT311 = "3.1.1"

MAX_CONNECT_ATTEMPTS = 5
RETRY_BASE_SECONDS = 5
RETRY_CAP_SECONDS = 300


@dataclass(frozen=True)
class BrokerDeclaration:
    """Capability declaration shape from the contract doc section 1."""

    broker_id: str
    ha_facing_versions: tuple = ()
    device_leg_versions: tuple = ()
    retained_discovery: bool = False
    discovery_prefix: str = ""


@dataclass(frozen=True)
class Verdict:
    state: str
    deployable: bool
    alarm: str = ""
    fallback_allowed: bool = False
    detail: dict = field(default_factory=dict)


def evaluate_declaration(declaration):
    """Gate a declaration before deployment. None means undeclared."""
    if declaration is None:
        return Verdict(
            state="undeclared_not_deployable",
            deployable=False,
            alarm="no broker capability declaration supplied; "
            "undeclared capability is not deployable",
        )
    if MQTT5 not in declaration.ha_facing_versions:
        return Verdict(
            state="mqtt5_not_declared_ha_leg",
            deployable=False,
            alarm="HA-facing leg does not declare MQTT 5 "
            f"(declared: {list(declaration.ha_facing_versions) or 'none'}); "
            "repair: enable/upgrade broker MQTT 5 or choose another broker",
        )
    if not declaration.retained_discovery or not declaration.discovery_prefix:
        return Verdict(
            state="retained_discovery_not_declared",
            deployable=False,
            alarm="retained discovery not declared (flag or discovery "
            "prefix missing); repair: enable retained discovery and "
            "declare its prefix",
        )
    return Verdict(state="ready", deployable=True)


def on_connect_refused(attempt, reason=""):
    """Outcome for a refused MQTT 5 CONNECT on the HA-facing leg.

    attempt is 1-based. Returns the named alarm plus a bounded
    retry plan; fallback to 3.1.1 is never allowed.
    """
    if attempt < 1:
        raise ValueError("attempt is 1-based")
    if attempt > MAX_CONNECT_ATTEMPTS:
        return Verdict(
            state="mqtt5_connect_refused",
            deployable=False,
            alarm="MQTT 5 CONNECT refused and retry bound exhausted; "
            "alarm stands for a human, no 3.1.1 fallback",
            detail={"attempt": attempt, "retry_after_seconds": None,
                    "exhausted": True, "reason": reason},
        )
    delay = min(RETRY_BASE_SECONDS * (2 ** (attempt - 1)), RETRY_CAP_SECONDS)
    return Verdict(
        state="mqtt5_connect_refused",
        deployable=False,
        alarm="MQTT 5 CONNECT refused; repair the broker declaration/"
        "configuration, retry is bounded, no 3.1.1 fallback",
        detail={"attempt": attempt, "retry_after_seconds": delay,
                "exhausted": False, "reason": reason},
    )


def check_dual_version(declaration, ha_negotiated, device_negotiated):
    """Dual-version coexistence: each leg on its own declared terms."""
    verdict = evaluate_declaration(declaration)
    if not verdict.deployable:
        return verdict
    if ha_negotiated != MQTT5:
        return Verdict(
            state="mqtt5_downgrade_detected",
            deployable=False,
            alarm=f"HA-facing leg negotiated {ha_negotiated!r}, not MQTT 5",
        )
    if device_negotiated not in declaration.device_leg_versions:
        return Verdict(
            state="device_leg_version_not_declared",
            deployable=False,
            alarm=f"device leg negotiated {device_negotiated!r}, not in "
            f"declared {list(declaration.device_leg_versions)}",
        )
    return Verdict(state="ready", deployable=True)


def check_session_history(ha_leg_versions):
    """Mid-session downgrade: once 5, later 3.1.1 on the HA leg alarms."""
    seen_mqtt5 = False
    for version in ha_leg_versions:
        if version == MQTT5:
            seen_mqtt5 = True
        elif seen_mqtt5:
            return Verdict(
                state="mqtt5_downgrade_detected",
                deployable=False,
                alarm=f"HA-facing session downgraded from MQTT 5 to "
                f"{version!r}; session is not healthy, no silent "
                "3.1.1 continuation",
            )
    if not seen_mqtt5:
        return Verdict(
            state="mqtt5_not_declared_ha_leg",
            deployable=False,
            alarm="HA-facing session never negotiated MQTT 5",
        )
    return Verdict(state="ready", deployable=True)


def check_discovery_survival(before, after):
    """Retained discovery must survive restart / HA upgrade unchanged.

    before/after map discovery topic -> payload (bytes or str).
    """
    missing = sorted(set(before) - set(after))
    changed = sorted(t for t in set(before) & set(after)
                       if before[t] != after[t])
    if missing or changed:
        return Verdict(
            state="discovery_not_surviving",
            deployable=False,
            alarm="retained discovery did not survive restart/upgrade; "
            f"missing={missing} changed={changed}; do not silently "
            "re-create entities under new identities",
            detail={"missing": missing, "changed": changed},
        )
    return Verdict(state="ready", deployable=True)
