# eNet: Execution flow

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Entry points

| Entry point | Kind | Path |
| --- | --- | --- |
| `python3 ci/check_docs.py` | CLI, run by CI and by contributors | [ci/check_docs.py](../../ci/check_docs.py) (`main()`) |
| `python3 -m unittest discover -s ci -p 'test_*.py'` | Unit tests for the docs check; run by hand, not by CI | [ci/test_check_docs.py](../../ci/test_check_docs.py) |
| CI workflow "CI", job "Docs check" | GitHub Actions, on push and pull request to `master` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| Workflow "Linked issue policy" | GitHub Actions, on pull request opened, edited, reopened, synchronize | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) |

There is no boot, service start or library entry point; networking runtime entry points (`eos_net_*`, `eos_mqtt_*`) are in eos `net/`.

## Main sequence diagrams

```mermaid
sequenceDiagram
  participant C as Contributor
  participant PR as Pull request
  participant CI as ci.yml Docs check
  participant LI as linked-issue.yml
  participant POL as .github linked-issue-policy.yml at 9c70a24
  C->>C: python3 ci/check_docs.py (local run)
  C->>PR: open pull request with a closing-issue line from the template
  PR->>CI: pull_request event to master
  CI->>CI: checkout, set up Python 3.13, run check_docs.py
  CI-->>PR: pass (exit 0) or fail (exit 1)
  PR->>LI: pull_request opened, edited, reopened or synchronize
  LI->>POL: call reusable workflow
  POL-->>PR: linked-issue verdict
  PR->>CI: push event to master after merge
```

The docs check walks every Markdown file under `docs/` plus the root `README.md`, checks one H1 per file (except `docs/wiki/_Sidebar.md`) and checks that every relative link outside code fences resolves ([ci/check_docs.py](../../ci/check_docs.py) `doc_files`, `check_h1`, `check_links`).

## Build, test and release flow through the allowlisted workflows

- Build: none.
- Test: the docs check in CI; its own unit tests are not run by CI ([README.md](../../README.md) "Build and test").
- Release: none. No tag and no release workflow exist at d9f8e5d.
- Allowlist status: the organisation allows `ci.yml`, `pr-policy.yml`, `codeql.yml`, `scorecard.yml`, `scheduled.yml`, `release.yml` and `docs.yml` (organisation `governance/workflows.json`). `ci.yml` is on the list; `linked-issue.yml` is not (the allowlisted home for the linked-issue check is `pr-policy.yml`). `ci.yml` does not call the workflow guard or the approval gate.

## Place in the end-to-end flow

| Stage | eNet's role | Source |
| --- | --- | --- |
| Stage 9 deploy | "eNet (design; implementation in `eos/net`)"; current state "it holds design only; the socket API and MQTT codec live in `eos/net` (EI09)" | [end-to-end-flow.md stage 9](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md#stage-9-deploy-device-d-and-gateway-g-profiles) |
| Stage 10 operate | Listed with eIPC as an owning repository; contracts EC10, EC17, EC18 | [end-to-end-flow.md stage 10](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md#stage-10-operate-local-control-authority-trust-zones-observability) |
| Gate G3 secure local link | Listed among G3 repositories with eSec, eIPC, eos and eDB | [architecture.md §12.1](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#121-gate-roadmap-capacity-dependent-no-calendar-promises) |

```mermaid
flowchart LR
  S9["Stage 9: deploy (design input)"] --> S10["Stage 10: operate (MQTT lane via eos/net)"]
  ENET["eNet design record"] -. "requirements" .-> S9
  ENET -. "broker requirements" .-> S10
  S10 --> G3["G3 secure local link (EI08, EI09, EI19)"]
```

## Current state

As above: one docs check in CI, one linked-issue workflow, no build or release. eNet contributes design documents to stages 9 and 10; it runs nothing in those stages.

## Target state (v10.2.1)

- Workflows are limited to the allowlisted file names; `ci.yml` calls the workflow guard; pull-request CI waits for an approving review (organisation `governance/workflows.json`).
- Evidence lanes, if any are added, run only in allowlisted workflows (ADR-208 decision 5).
- G3 evidence (authenticated peers, replay and freshness, offline, outbox and restart) is produced by the implementing repositories; eNet supplies the requirements its notes define (architecture.md §12.1).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| `linked-issue.yml` is outside the organisation workflow allowlist, and `ci.yml` does not call the workflow guard or approval gate | [.github/workflows/](../../.github/workflows/ci.yml) contains `ci.yml` and `linked-issue.yml`; organisation `governance/workflows.json` | [eNet#35](https://github.com/embeddedos-org/eNet/issues/35) |
| CI does not run the docs check's unit tests, and no Markdown lint runs in CI | [ci.yml](../../.github/workflows/ci.yml) runs only `python3 ci/check_docs.py`; [README.md](../../README.md) "Unit tests for the docs check (CI does not run these)" | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| The design lists eNet among G3 repositories and stage 10 owners but does not say what a docs-only repository contributes to G3 evidence | architecture.md §12.1 G3 row; end-to-end-flow.md stage 10 "Owning repos" | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
