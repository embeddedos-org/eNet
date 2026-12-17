# eNet: Error handling

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

eNet's only executable is the docs check, so its own error model is small. The design notes, however, define several status vocabularies and failure tables for the systems they specify. This file records both, maps the note vocabularies to ADR-208, and records the error semantics the organisation design asks of the networking lane.

## Error model and codes

### Docs check

| Condition | Message (format string in the code) | Stream | Exit | Function |
| --- | --- | --- | --- | --- |
| A Markdown file under `docs/` or the root README has zero or more than one H1 outside fences (except `docs/wiki/_Sidebar.md`) | `%s: expected exactly one H1, found %d (%s)` (the last field lists `line N` or `none`) | stdout | 1 | `check_h1` |
| A relative link outside fences does not resolve to a file, also after trying `<target>.md` for an extensionless target | `%s:%d: dangling relative link '%s' (no such file)` | stdout | 1 | `check_links` |
| Any error above | Header `FAIL: docs check found %d problem(s):` then one line per error, prefixed with `-` | stdout | 1 | `main` |
| No Markdown files found | `FAIL: no markdown docs found under docs/` | stderr | 1 | `main` |
| All checks pass | `OK: %d docs checked, one H1 each, all relative links resolve` | stdout | 0 | `main` |

Absolute URLs (any `scheme:` prefix) and pure `#` anchors are skipped, not checked; anchor fragments are stripped before a file is resolved, so the check verifies files, not headings ([ci/check_docs.py](../../ci/check_docs.py) `check_links`).

```mermaid
flowchart TD
  START["check_docs.py main()"] --> FIND{"Markdown files found?"}
  FIND -- "no" --> F1["FAIL on stderr, exit 1"]
  FIND -- "yes" --> LOOP["check_h1 and check_links per file"]
  LOOP --> ERR{"Any errors?"}
  ERR -- "yes" --> F2["print FAIL header and each problem, exit 1"]
  ERR -- "no" --> OK["print OK, exit 0"]
```

### Status vocabularies defined by the design notes

| Note | Vocabulary | Meaning in the note | ADR-208 mapping |
| --- | --- | --- | --- |
| [ehub-pro-spec.md](../ehub-pro-spec.md) §8 | OPEN, BLOCKED, UNKNOWN, PARTIAL | Gap known; named prerequisite first; evidence does not exist yet; sim or partial piece exists, real piece does not | None of them is a pass. PARTIAL with a sim leg is "pass in simulation only", never a hardware pass |
| [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §9 | "brought up in sim, hardware bring-up pending" | Criteria 1 to 8 must all be observable; sim first | Simulation evidence and hardware evidence are separate targets (ADR-208 decision 2) |
| [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) "Exit decision" | adopt, defer, reject; "deferred by environment" | Any unauthenticated fallback is an automatic reject; silence is not adoption | "Deferred by environment" is not run; reject is fail; only a written report counts |
| [ble-commissioning-audit.md](../ble-commissioning-audit.md) | Decision SIMULATE; "Verification limits" | The sim models the bearer, not the eos HAL | Sim results carry no hardware claim |
| [home-profile.md](../home-profile.md) "UNVERIFIED register" | UNVERIFIED; first-party versus secondary | Claims labelled by source quality | Unverified is not evidence |
| Notes that pin versions (spec §10, bring-up §12, OCPP §7, EV8 §4) | "Must NOT be claimed" / non-claims boxes | Explicit lists of statements the note does not make | Matches template rule 2 (no claim without evidence) |

## Timeouts and retries

None in the docs check. The CI job relies on the GitHub Actions default job timeout; [ci.yml](../../.github/workflows/ci.yml) sets no `timeout-minutes`. The linked-issue workflow cancels a superseded run for the same pull request (`concurrency` with `cancel-in-progress: true` in [linked-issue.yml](../../.github/workflows/linked-issue.yml)).

The notes specify timeouts and retries for target systems, as design requirements:

- DNS: "Resolver alive" after each malformed vector; malformed queries are dropped, never fatal ([dns-hardening.md](../dns-hardening.md)).
- MQTT: half-open CONNECT handshakes time out in seconds; pending-handshake caps before session state (requirement 4, `MQTTV-06`).
- Hub radio: Spinel link heartbeat or timeout, then reset and re-attach "after N retries (N set at implementation)"; UART fallback from 460800 to 230400 baud ([ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.2, §8).

## Pass, fail and not run

| Check | Pass | Fail | Not run |
| --- | --- | --- | --- |
| Docs check in CI | exit 0 | exit 1 | Job skipped or cancelled; not a pass (ADR-208 decision 3) |
| Docs-check unit tests | Only when run by hand | Only when run by hand | Always "not run" in CI ([README.md](../../README.md) "Build and test") |
| Hardening test vectors | Not applicable in eNet; results belong to the implementing repository | Same | Not run in eNet (no code) |
| MCP bridge trials | A written "adopt" report | "reject" | Deferred by environment (2026-10-22 probe) |
| Hub-radio acceptance criteria | All of criteria 1 to 7 observable on hardware | Any criterion not observable | Hardware leg not run; sim leg only |

ADR-208 rule applied to the networking lane: a stub that returns an error, a skipped vector or a timeout is never a pass. The README records that several `eos/net` functions return `-1` ([README.md](../../README.md) "Status"); those operations count as "not implemented", not as supported.

## Recovery and rollback

Recovery in this repository is a Git revert of the offending documentation change; there is no deployed artefact to roll back.

The bring-up contract defines recovery for the target hub radio ([ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §8), as requirements:

| Failure | Detection | Required fallback or safe state |
| --- | --- | --- |
| Spinel link dead | Heartbeat or Spinel timeout | Reset the C6 and re-attach; report after N retries |
| RCP firmware mismatch | Version handshake at attach | Re-flash through BOOT; otherwise "radio unavailable" |
| Host daemon crash (otbr-agent) | Process supervisor | Restart; re-attach to the existing dataset, never generate a new one silently |
| Thread mesh partition | Mesh map or SRP expiry | Report devices unreachable; no synthesized state |
| Dataset loss | Load failure at boot | Refuse to form a new mesh; operator re-provisioning |
| C6 hardware fault | Attach failure after reset and re-flash | Report radio fault; other links unaffected |
| Power loss mid-flash | Boot-mode check on next attach | Re-flash from the known-good image in the host image |

Its hub-wide safe-state rule is "no synthesized data, no control output from a stale reading, no silent re-provisioning", which agrees with the design's "reconcile, never blindly retry" (architecture.md §5.2).

## Logging

The docs check writes its result to standard output (and the "no docs" failure to standard error); the CI log is the only record. Nothing is retained as an ADR-208 receipt. The trial plan requires each refusal to be "visible in the bridge's log" (success criteria 3 and 4), a requirement on the bridge, not on eNet.

## Current state

The docs check fails closed on any H1 or link error and reports every problem before exiting ([ci/check_docs.py](../../ci/check_docs.py) `main`). The hardening notes define fail-closed behaviour for implementers ("Oversized and malformed packets fail closed", [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) requirement 5; "malformed queries are dropped, never fatal", [dns-hardening.md](../dns-hardening.md)).

## Target state (v10.2.1)

- On the MQTT lane, broker acknowledgement is not command completion; application statuses are received, authorized, accepted, executing, completed, rejected, expired and outcome_unknown, and transport exit is distinct from result (EC17; architecture.md §5.2).
- On reboot, the epoch is re-established and ambiguous actions are reconciled, never blindly retried; local deadlines use a monotonic clock (EC18; architecture.md §5.2).
- Every reported result distinguishes pass, fail, blocked, not run, unsupported and cancelled (ADR-208 decision 2). The note vocabularies above map onto these values when results are recorded.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The EC17 status and EC18 time semantics for the MQTT lane are not recorded in eNet's design notes | No match for `EC17`, `EC18` or `outcome_unknown` in the design notes outside `docs/architecture/` | [eNet#38](https://github.com/embeddedos-org/eNet/issues/38) |
