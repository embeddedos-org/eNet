#!/usr/bin/env python3
"""CONN5 MQTT 5 broker-negotiation gate: reference decision model.

Implements the decision logic of
docs/mqtt5-broker-negotiation-gate.md as pure functions so the
acceptance vectors (CONN5-V1..V4) run in CI today. This is NOT a
broker or Home Assistant integration: it opens no sockets and
proves nothing about any real broker. Running the vectors against
a live broker + HA pair is the HM2/EoSim consumption step.

Fail-closed throughout: undeclared or malformed capability is not
deployable, a refused MQTT 5 CONNECT never falls back to 3.1.1 on
the HA-facing leg, and retry is bounded.
"""

from dataclasses import dataclass, field

MQTT5 = "5"
MQTT311 = "3.1.1"

# At most MAX_CONNECT_ATTEMPTS CONNECT attempts in total. A retry is
# scheduled only after attempts 1..MAX-1 (waits 5, 10, 20, 40 s);
# refusal of the 5th attempt stops -- no 6th connect is scheduled.
# RETRY_CAP_SECONDS is a hard ceiling on any single wait; the
# current schedule's longest wait (40 s) stays below it.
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


def _malformed(problems):
    return Verdict(
        state="malformed_declaration_not_deployable",
        deployable=False,
        alarm="broker capability declaration is malformed: "
        + "; ".join(problems)
        + "; repair the declaration, capability is never inferred",
        detail={"problems": list(problems)},
    )


def _version_list_problems(name, value):
    """Version fields are sequences of version strings, never a bare
    string (``"5" in "15"`` substring matching must never pass)."""
    if isinstance(value, (str, bytes)) or not isinstance(value, (tuple, list)):
        return [f"{name} must be a tuple/list of version strings, "
                f"got {type(value).__name__}"]
    problems = []
    for entry in value:
        if not isinstance(entry, str) or not entry.strip():
            problems.append(
                f"{name} entries must be non-empty version strings, "
                f"got {entry!r}")
    return problems


def _declaration_problems(declaration):
    """Shape/type validation, run before any semantic gate check."""
    if not isinstance(declaration, BrokerDeclaration):
        return [f"declaration must be a BrokerDeclaration, "
                f"got {type(declaration).__name__}"]
    problems = []
    if not isinstance(declaration.broker_id, str) \
            or not declaration.broker_id.strip():
        problems.append("broker_id must be a non-empty string")
    problems += _version_list_problems(
        "ha_facing_versions", declaration.ha_facing_versions)
    problems += _version_list_problems(
        "device_leg_versions", declaration.device_leg_versions)
    if isinstance(declaration.device_leg_versions, (tuple, list)) \
            and not declaration.device_leg_versions:
        problems.append("device_leg_versions must declare at least "
                        "one device-leg version")
    if type(declaration.retained_discovery) is not bool:
        problems.append(
            "retained_discovery must be a boolean, got "
            f"{type(declaration.retained_discovery).__name__}")
    if not isinstance(declaration.discovery_prefix, str):
        problems.append(
            "discovery_prefix must be a string, got "
            f"{type(declaration.discovery_prefix).__name__}")
    return problems


def evaluate_declaration(declaration):
    """Gate a declaration before deployment. None means undeclared."""
    if declaration is None:
        return Verdict(
            state="undeclared_not_deployable",
            deployable=False,
            alarm="no broker capability declaration supplied; "
            "undeclared capability is not deployable",
        )
    problems = _declaration_problems(declaration)
    if problems:
        return _malformed(problems)
    # Exact membership: "15" and "5.0" are not MQTT 5.
    if MQTT5 not in declaration.ha_facing_versions:
        return Verdict(
            state="mqtt5_not_declared_ha_leg",
            deployable=False,
            alarm="HA-facing leg does not declare MQTT 5 "
            f"(declared: {list(declaration.ha_facing_versions) or 'none'}); "
            "repair: enable/upgrade broker MQTT 5 or choose another broker",
        )
    if not declaration.retained_discovery \
            or not declaration.discovery_prefix.strip():
        return Verdict(
            state="retained_discovery_not_declared",
            deployable=False,
            alarm="retained discovery not declared (flag false or "
            "discovery prefix empty/blank); repair: enable retained "
            "discovery and declare its prefix",
        )
    return Verdict(state="ready", deployable=True)


def on_connect_refused(attempt, reason=""):
    """Outcome for a refused MQTT 5 CONNECT on the HA-facing leg.

    attempt is 1-based and counts CONNECT attempts, at most
    MAX_CONNECT_ATTEMPTS in total: refusals of attempts 1-4 schedule
    the next attempt after 5/10/20/40 s; refusal of attempt 5 (or
    any later, never-scheduled attempt) is exhausted and schedules
    nothing. Fallback to 3.1.1 is never allowed.
    """
    if type(attempt) is not int or attempt < 1:
        raise ValueError("attempt is a 1-based integer")
    if attempt >= MAX_CONNECT_ATTEMPTS:
        return Verdict(
            state="mqtt5_connect_refused",
            deployable=False,
            alarm="MQTT 5 CONNECT refused and retry bound exhausted "
            f"({MAX_CONNECT_ATTEMPTS} attempts); alarm stands for a "
            "human, no further connect scheduled, no 3.1.1 fallback",
            detail={"attempt": attempt, "retry_after_seconds": None,
                    "exhausted": True, "reason": reason},
        )
    delay = min(RETRY_BASE_SECONDS * (2 ** (attempt - 1)),
                RETRY_CAP_SECONDS)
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
    """HA-leg history: every entry must be MQTT 5.

    Any non-5 entry alarms -- a downgrade after a 5 entry, and a
    non-5 entry before the first 5 (that session should never have
    run). A history with no 5 at all never negotiated MQTT 5.
    """
    if isinstance(ha_leg_versions, (str, bytes)):
        history = [ha_leg_versions]
    else:
        try:
            history = list(ha_leg_versions)
        except TypeError:
            history = []
    if MQTT5 not in history:
        return Verdict(
            state="mqtt5_not_declared_ha_leg",
            deployable=False,
            alarm="HA-facing session never negotiated MQTT 5",
        )
    for version in history:
        if version != MQTT5:
            return Verdict(
                state="mqtt5_downgrade_detected",
                deployable=False,
                alarm=f"HA-facing session history contains non-MQTT-5 "
                f"entry {version!r}; session is not healthy, no "
                "silent 3.1.1 continuation",
            )
    return Verdict(state="ready", deployable=True)


def check_discovery_survival(before, after):
    """Retained discovery must survive restart / HA upgrade unchanged.

    before/after map discovery topic -> payload (bytes or str).
    Survival means the identical topic set with identical payloads:
    missing, changed, AND added topics all alarm, and an empty
    before snapshot proves nothing, so it is not surviving.
    """
    if not isinstance(before, dict) or not isinstance(after, dict):
        return Verdict(
            state="discovery_not_surviving",
            deployable=False,
            alarm="retained discovery snapshots must be topic->payload "
            "mappings; survival cannot be verified",
            detail={"missing": [], "changed": [], "added": [],
                    "empty_before": False},
        )
    missing = sorted(set(before) - set(after))
    added = sorted(set(after) - set(before))
    changed = sorted(t for t in set(before) & set(after)
                     if before[t] != after[t])
    empty_before = not before
    if empty_before or missing or changed or added:
        return Verdict(
            state="discovery_not_surviving",
            deployable=False,
            alarm="retained discovery did not survive restart/upgrade; "
            f"empty_before={empty_before} missing={missing} "
            f"changed={changed} added={added}; do not silently "
            "re-create entities under new identities",
            detail={"missing": missing, "changed": changed,
                    "added": added, "empty_before": empty_before},
        )
    return Verdict(state="ready", deployable=True)
