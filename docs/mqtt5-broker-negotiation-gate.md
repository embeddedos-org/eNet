# MQTT 5 broker-negotiation gate — capability declaration and acceptance vectors (CONN5, 2026-12-31)

Status: **contract spec + executable reference-model harness only.**
eNet ships no MQTT broker and no Home Assistant integration today
(see [mqtt-broker-hardening.md](mqtt-broker-hardening.md) for the
broker requirements this note extends, and
[home-profile.md](home-profile.md) for the home bundle this feeds).
Nothing below is a claim that any broker, Home Assistant release,
or EoS component supports MQTT 5. The harness in
`harness/mqtt5_gate.py` encodes the gate's *decision logic* so the
acceptance vectors run in CI today; running them against a real
broker and a real Home Assistant instance is the HM2/EoSim
consumption step, not done here. This note does not clear the
eos #268 MQTT hold and adds no MQTT code to eos.

Forcing event: Home Assistant 2027.1 (beta reported 2026-12-30,
stable expected ~2027-01-06; MQTT 5-only broker connections are
secondary-convergent reporting, not a first-party-verified fact at
writing). The gate is written so that, if that lands, an
incompatible broker fails loudly at declaration/connect time —
before deployment — instead of silently degrading in a user's
home. Current pins (HA 2026.12.4 / ESPHome 2026.12.3) stand until
the vectors pass against the beta.

## 1. Broker capability declaration

Every broker a home bundle deploys against carries an explicit
declaration. The shape (field names are the contract; encoding is
the deployer's choice):

| Field | Meaning |
|---|---|
| `broker_id` | Stable identity of the broker deployment the declaration describes. |
| `ha_facing_versions` | MQTT protocol versions the broker accepts on the Home-Assistant-facing leg, e.g. `["5"]` or `["5", "3.1.1"]`. |
| `device_leg_versions` | Versions accepted on the separate device leg, e.g. `["3.1.1"]`. |
| `retained_discovery` | Whether retained discovery messages persist across broker restart. |
| `discovery_prefix` | Topic prefix under which retained discovery is published (e.g. `homeassistant`). |

Rules:

1. **MQTT 5 is required on the HA-facing leg.** A declaration
   whose `ha_facing_versions` does not include `"5"` is
   **not deployable** for an HA-facing bundle, whatever the device
   leg offers.
2. **The 3.1.1 device leg is separate.** Devices that only speak
   MQTT 3.1.1 connect on the device leg; their presence never
   downgrades, substitutes for, or masks the HA-facing leg.
   Dual-version coexistence (HA leg on 5, device leg on 3.1.1,
   one broker) is a contract shape, not a fallback.
3. **Undeclared or malformed means not deployable.** No
   declaration evaluates to `undeclared_not_deployable`;
   `retained_discovery` false or an empty/blank `discovery_prefix`
   evaluates to `retained_discovery_not_declared`. Shape is
   validated before any semantic check, and a malformed
   declaration evaluates to
   `malformed_declaration_not_deployable`, never `ready`:
   `broker_id` must be a non-empty string;
   `ha_facing_versions` and `device_leg_versions` must be
   sequences of non-empty version strings (a bare string such as
   `"15"` is malformed, never substring-matched), with
   `device_leg_versions` declaring at least one version;
   `retained_discovery` must be a boolean; `discovery_prefix`
   must be a string. Version membership is exact: only the entry
   `"5"` declares MQTT 5 — `"15"` and `"5.0"` do not. Capability
   is never inferred from a successful TCP connection or a 3.1.1
   CONNACK.
4. **Retained discovery is part of the declaration**, because
   discovery that evaporates on restart or HA upgrade recreates
   entities and breaks automations (the HM4 identity-preservation
   failure class).

## 2. Named states, alarms, and bounded retry

Every gate outcome is a named state an operator (or a read-only
MCP status surface later) can act on; there is no silent path.

| State | Meaning | Required behaviour |
|---|---|---|
| `ready` | Declaration satisfies §1. | Deployable. |
| `undeclared_not_deployable` | No declaration supplied. | Refuse deployment; alarm names the missing declaration. |
| `malformed_declaration_not_deployable` | Declaration fails §1 rule 3 shape validation (empty `broker_id`, version fields not sequences of version strings, empty `device_leg_versions`, non-boolean `retained_discovery`, non-string `discovery_prefix`). | Refuse deployment; alarm names each malformed field; never `ready`. |
| `mqtt5_not_declared_ha_leg` | HA-facing leg lacks MQTT 5 (e.g. 3.1.1-only broker). | Refuse deployment; alarm names the repair (enable/upgrade broker MQTT 5, or choose another broker). |
| `retained_discovery_not_declared` | `retained_discovery` false, or `discovery_prefix` empty/blank. | Refuse deployment; alarm names the repair. |
| `device_leg_version_not_declared` | Device leg negotiated a version not in the declared `device_leg_versions`. | Refuse deployment; alarm names the negotiated version and the declared set. |
| `mqtt5_connect_refused` | Broker refused the MQTT 5 CONNECT (CONNACK refusal / disconnect). | Raise the named repair/alarm, retry with bounded backoff (below), and **never silently fall back to 3.1.1** on the HA-facing leg. |
| `mqtt5_downgrade_detected` | Any HA-facing session-history entry is not MQTT 5 — a session negotiated as MQTT 5 later presents as 3.1.1 (reconnect, broker restart with changed config, middlebox), or a non-5 entry precedes the first 5. A history with no 5 entry at all is `mqtt5_not_declared_ha_leg`. | Alarm immediately; the session is not treated as healthy; no silent continuation at 3.1.1. |
| `discovery_not_surviving` | Retained discovery after a restart/HA upgrade is not the identical topic set with identical payloads as before: a topic is missing, changed, or **added** — or the before snapshot is empty, which proves nothing. | Alarm naming the missing/changed/added discovery topics; do not silently re-create entities under new identities. |

Bounded retry for `mqtt5_connect_refused`: at most 5 CONNECT
attempts in total. Refusals of attempts 1–4 schedule the next
attempt after exactly 5 s, 10 s, 20 s, and 40 s respectively
(exponential backoff from 5 s, doubling); refusal of the 5th
attempt stops — no 6th connect is scheduled — and leaves the
alarm standing for a human. The 300 s cap is a hard ceiling on
any single wait; the current schedule's longest wait (40 s)
stays below it, so the cap binds only if the base or attempt
bound is ever raised. A refused CONNECT is a configuration
fact, not a transient to storm against; retrying forever, or
retrying as 3.1.1, are both contract violations.

## 3. Acceptance vectors

Executable today against the reference model
(`harness/test_mqtt5_gate.py`, run in CI); to be re-run against a
real broker + HA by HM2/EoSim before any support claim.

| # | Vector | Input shape | Expected gate behaviour |
|---|---|---|---|
| CONN5-V1 | 3.1.1-only broker | Declaration with `ha_facing_versions=["3.1.1"]`; MQTT 5 CONNECT refused | Not deployable (`mqtt5_not_declared_ha_leg`); refused CONNECT yields `mqtt5_connect_refused` alarm, bounded retry plan, `fallback_allowed=false` |
| CONN5-V2 | Dual-version coexistence | Declaration `ha_facing_versions=["5"]`, `device_leg_versions=["3.1.1"]`, retained discovery declared; HA leg negotiates 5, device leg 3.1.1 | `ready`; both legs accepted on their own terms; retained discovery intact |
| CONN5-V3 | Mid-session downgrade | Session history negotiates `5`, then a later (re)connect presents `3.1.1` on the HA-facing leg | `mqtt5_downgrade_detected` alarm; session not healthy; no silent 3.1.1 continuation |
| CONN5-V4 | Discovery survival | Retained discovery snapshot before broker restart / HA 2026.12.4 → 2027.1-beta upgrade, snapshot after | Identical discovery topic set and payloads: pass. Any missing, changed, or added topic, or an empty before snapshot: `discovery_not_surviving` alarm naming it |

Negative cases covered alongside the vectors: undeclared broker
(not deployable), malformed declaration (not deployable, never
`ready` — including bare-string version fields and `"15"` /
`"5.0"` entries, which do not declare MQTT 5), retained
discovery not declared (not deployable), undeclared device-leg
version (`device_leg_version_not_declared`), added discovery
topic and empty before snapshot (`discovery_not_surviving`),
non-5 HA-leg history entry before the first 5
(`mqtt5_downgrade_detected`), and retry exhaustion at the
5-attempt bound (alarm stands, no 6th connect scheduled, still
no fallback).

## 4. Adoption

Whoever wires a real broker or HA integration (HM2 harness in
EoSim consuming this contract) runs CONN5-V1…V4 against the live
pair and records the result against this note. A vector passing
against the reference model proves the decision logic only; it is
not broker or Home Assistant compatibility evidence, and no
"MQTT 5 supported" claim may be made from it.

— av_mando
