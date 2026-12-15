# eNet: Error handling

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

eNet's only executable is the docs check, so its own error model is small. This file also records the error semantics the organisation design asks of the networking lane, because eNet is the design record for that lane.

## Error model and codes

| Source | Condition | Result | Path |
| --- | --- | --- | --- |
| Docs check | A Markdown file under `docs/` or the root README has zero or more than one H1 (except `docs/wiki/_Sidebar.md`) | Message `expected exactly one H1`, exit 1 | [ci/check_docs.py](../../ci/check_docs.py) `check_h1` |
| Docs check | A relative link outside code fences does not resolve to a file | Message `dangling relative link`, exit 1 | [ci/check_docs.py](../../ci/check_docs.py) `check_links` |
| Docs check | No Markdown files found | `FAIL: no markdown docs found under docs/` on stderr, exit 1 | [ci/check_docs.py](../../ci/check_docs.py) `main` |
| Docs check | All checks pass | `OK: N docs checked, ...`, exit 0 | [ci/check_docs.py](../../ci/check_docs.py) `main` |

Absolute URLs and pure `#` anchors are skipped, not checked ([ci/check_docs.py](../../ci/check_docs.py) module docstring).

```mermaid
flowchart TD
  START["check_docs.py main()"] --> FIND{"Markdown files found?"}
  FIND -- "no" --> F1["FAIL on stderr, exit 1"]
  FIND -- "yes" --> LOOP["check_h1 and check_links per file"]
  LOOP --> ERR{"Any errors?"}
  ERR -- "yes" --> F2["print each problem, exit 1"]
  ERR -- "no" --> OK["print OK, exit 0"]
```

## Timeouts and retries

None in the docs check. The CI job relies on the GitHub Actions default job timeout; [ci.yml](../../.github/workflows/ci.yml) sets no `timeout-minutes`. The linked-issue workflow cancels a superseded run for the same pull request (`concurrency` with `cancel-in-progress: true` in [linked-issue.yml](../../.github/workflows/linked-issue.yml)).

## Pass, fail and not run

| Check | Pass | Fail | Not run |
| --- | --- | --- | --- |
| Docs check in CI | exit 0 | exit 1 | Job skipped or cancelled; not a pass (ADR-208 decision 3) |
| Docs-check unit tests | Only when run by hand | Only when run by hand | Always "not run" in CI ([README.md](../../README.md) "Build and test") |
| Hardening test vectors | Not applicable in eNet; results belong to the implementing repository | Same | Not run in eNet (no code) |

ADR-208 rule applied to the networking lane: a stub that returns an error, a skipped vector or a timeout is never a pass. The README records that several `eos/net` functions return `-1` ([README.md](../../README.md) "Status"); those operations count as "not implemented", not as supported.

## Recovery and rollback

Recovery is a Git revert of the offending documentation change. There is no deployed artefact to roll back.

## Logging

The docs check writes its result to standard output (and the "no docs" failure to standard error); the CI log is the only record. Nothing is retained as an ADR-208 receipt.

## Current state

The docs check fails closed on any H1 or link error and reports every problem before exiting ([ci/check_docs.py](../../ci/check_docs.py) `main`). The hardening notes define fail-closed behaviour for implementers, for example "Oversized and malformed packets fail closed" in [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) requirement 5 and "malformed queries are dropped, never fatal" in [dns-hardening.md](../dns-hardening.md).

## Target state (v10.2.1)

- On the MQTT lane, broker acknowledgement is not command completion; application statuses are received, authorized, accepted, executing, completed, rejected, expired and outcome_unknown, and transport exit is distinct from result (EC17; architecture.md §5.2).
- On reboot, the epoch is re-established and ambiguous actions are reconciled, never blindly retried; local deadlines use a monotonic clock (EC18; architecture.md §5.2).
- Every reported result distinguishes pass, fail, blocked, not run, unsupported and cancelled (ADR-208 decision 2).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The EC17 status and EC18 time semantics for the MQTT lane are not recorded in eNet's design notes; this is part of the EC10 and MQTT mapping gap in [DATA-FLOW.md](DATA-FLOW.md#gaps) | No match for `EC17`, `EC18` or `outcome_unknown` in the design notes outside `docs/architecture/` | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
