# eNet: Execution flow

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Entry points

| Entry point | Kind | Path |
| --- | --- | --- |
| `python3 ci/check_docs.py` | CLI, run by CI and by contributors | [ci/check_docs.py](../../ci/check_docs.py) (`main()`) |
| `python3 -m unittest discover -s ci -p 'test_*.py'` | Unit tests for the docs check; run by hand, not by CI | [ci/test_check_docs.py](../../ci/test_check_docs.py) |
| Workflow `CI`, job `docs` ("Docs check") | GitHub Actions, on `push` and `pull_request` to `master` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| Workflow "Linked issue policy", job `policy` | GitHub Actions, on `pull_request` types `opened`, `edited`, `reopened`, `synchronize` | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) |

There is no boot, service start or library entry point; networking runtime entry points (`eos_net_init`, `eos_mqtt_connect` and the rest of `net/include/eos/net.h`) are in eos `net/`.

## Main sequence diagrams

### Pull request and push

```mermaid
sequenceDiagram
  participant C as Contributor
  participant PR as Pull request
  participant CI as ci.yml job docs
  participant LI as linked-issue.yml job policy
  participant POL as .github linked-issue-policy.yml at 9c70a24
  C->>C: python3 ci/check_docs.py (local run)
  C->>PR: open pull request with "Fixes #n" from the template
  PR->>CI: pull_request event to master
  CI->>CI: actions/checkout v4, actions/setup-python v5 (3.13)
  CI->>CI: python3 ci/check_docs.py
  CI-->>PR: pass (exit 0) or fail (exit 1)
  PR->>LI: opened, edited, reopened or synchronize
  LI->>POL: call reusable workflow with policy_ref
  POL-->>PR: linked-issue verdict
  Note over LI: concurrency group per PR number, cancel-in-progress
  PR->>CI: push event to master after merge
```

### Docs check internals

`main()` calls `doc_files()`, which walks `docs/` with sorted directory and file names and appends the root `README.md`. For each file it computes the repository-relative path and calls `check_h1` then `check_links`. Both read the file as UTF-8 and iterate `_outside_fences(lines)`, which skips lines inside fenced code blocks (a fence opens on three or more backticks or tildes and closes on a line starting with the same character). Errors are collected, not raised, so every problem is reported in one run. The flowchart is in [COMPONENT-DESIGN.md §3](COMPONENT-DESIGN.md#3-docs-check).

### How a design note is produced

The notes follow one pattern, visible in their status lines: an issue or growth-backlog item (for example SH1, SH7, SH9, H6, EV1, EV8, HM1) leads to a scoped note, which lands through a pull request with a closing-issue line; trackers such as [eNet#7](https://github.com/embeddedos-org/eNet/issues/7) stay open across slices "by design" ([ehub-pro-spec.md](../ehub-pro-spec.md) status line).

```mermaid
sequenceDiagram
  participant I as Issue or growth item
  participant A as Author
  participant N as docs/*.md note
  participant P as Pull request
  participant CI as ci.yml
  I->>A: scoped slice (for example SH9)
  A->>A: read first-party sources and other repositories
  A->>N: write note with status line, sources, non-claims
  A->>P: open with "Fixes #n" or "Refs #7"
  P->>CI: docs check
  CI-->>P: exit 0 or 1
  P-->>I: merged, tracker stays open if it spans slices
```

### Hub-radio bring-up sequence (target, from the bring-up contract)

This is the sequence [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.2 and §9 require; nothing runs it in this repository.

```mermaid
sequenceDiagram
  participant H as i.MX 8M Mini host
  participant R as ESP32-C6 RCP
  participant T as Thread device (H2 or H4 sim)
  H->>R: RESET/BOOT, flash ot_rcp image on first boot
  H->>R: Spinel over HDLC/UART 460800 with CTS/RTS
  R-->>H: RCP firmware and Spinel versions (criterion 1)
  H->>H: generate fresh dataset, form mesh (criterion 2)
  T->>H: join, SRP register (criterion 3)
  H->>T: bi-directional IPv6 via border router (criterion 4)
  H->>R: repeat over SPI, then choose one transport
```

## Build, test and release flow through the allowlisted workflows

- Build: none.
- Test: the docs check in CI; its own unit tests are not run by CI ([README.md](../../README.md) "Build and test").
- Release: none. No tag and no release workflow exist at d9f8e5d.
- Allowlist status: the organisation allows `ci.yml`, `pr-policy.yml`, `codeql.yml`, `scorecard.yml`, `scheduled.yml`, `release.yml` and `docs.yml` (organisation `governance/workflows.json`). `ci.yml` is on the list; `linked-issue.yml` is not (the allowlisted home for the linked-issue check is `pr-policy.yml`). `ci.yml` does not call the workflow guard or the approval gate.

## Place in diagrams 05, 07 and 08

| Diagram | Node | eNet's place | Evidence |
| --- | --- | --- | --- |
| `diagrams/05-build-dag.mmd` | None | Not applicable: eNet has no build. It enters the build only as a contract consumer in the `RT` node of `diagrams/02-ownership-and-dependencies.mmd` | [README.md](../../README.md) "Build and test" |
| `diagrams/07-update-feedback.mmd` | `ISSUE` "Triage + issue + org ADR + change-impact analysis" | Design notes are the change record for networking design | Status lines of the notes; [linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| `diagrams/07-update-feedback.mmd` | `TEST` "Build, affected tests and evidence in allowlisted workflows" | The docs check in `ci.yml` (allowlisted); no evidence is retained | [ci.yml](../../.github/workflows/ci.yml) |
| `diagrams/07-update-feedback.mmd` | `STAGE`, `TRIAL`, `COMMIT` | Not applicable: no deployable artefact | No release workflow |
| `diagrams/08-qualification-lanes.mmd` | `E2` "G3-G4: identity, link, lifecycle" | Requirements source for the link part of G3; contributes no evidence lane | architecture.md §12.1 G3 row; [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| `diagrams/08-qualification-lanes.mmd` | `E0` "G0: inventory, contracts, ownership ..." | This architecture set and the EI33 ownership decision feed G0 | EI33 ([.github#63](https://github.com/embeddedos-org/.github/issues/63)) |

```mermaid
flowchart LR
  ISSUE["07 ISSUE: issue and change analysis"] --> NOTE["eNet note in docs/"]
  NOTE --> TEST["07 TEST: ci.yml docs check"]
  NOTE -. "requirements" .-> E2["08 E2: G3-G4 identity, link, lifecycle"]
  ARCH["docs/architecture"] -. "inventory and ownership" .-> E0["08 E0: G0 truth gate"]
  NOTE -. "contract consumer" .-> RT["02 RT node, then 05 build (not applicable)"]
```

## Place in the end-to-end flow

| Stage | eNet's role | Source |
| --- | --- | --- |
| Stage 5 verification | Source of DNS and MQTT vectors for implementers' tests; no run in eNet | [dns-hardening.md](../dns-hardening.md), [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) |
| Stage 9 deploy | "eNet (design; implementation in `eos/net`)"; current state "it holds design only; the socket API and MQTT codec live in `eos/net` (EI09)" | [end-to-end-flow.md stage 9](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md#stage-9-deploy-device-d-and-gateway-g-profiles) |
| Stage 10 operate | Listed with eIPC as an owning repository; contracts EC10, EC17, EC18 | [end-to-end-flow.md stage 10](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md#stage-10-operate-local-control-authority-trust-zones-observability) |
| Stage 12 feedback and change | Notes are produced from issues and growth items | See "How a design note is produced" |
| Gate G3 secure local link | Listed among G3 repositories with eSec, eIPC, eos and eDB | [architecture.md §12.1](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#121-gate-roadmap-capacity-dependent-no-calendar-promises) |

The home-systems and EV notes use their own journey stages ("Stage 1 choosing hardware", "Stage 3 building", "Stage 6 integrating/shipping"); these are not end-to-end flow stages (gap in [README.md](README.md#gaps)).

## Current state

As above: one docs check in CI, one linked-issue workflow, no build or release. eNet contributes design documents to stages 5, 9, 10 and 12; it runs nothing in those stages.

## Target state (v10.2.1)

- Workflows are limited to the allowlisted file names; `ci.yml` calls the workflow guard; pull-request CI waits for an approving review (organisation `governance/workflows.json`).
- Evidence lanes, if any are added, run only in allowlisted workflows (ADR-208 decision 5).
- G3 evidence (authenticated peers, replay and freshness, offline, outbox and restart) is produced by the implementing repositories; eNet supplies the requirements its notes define (architecture.md §12.1).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| `linked-issue.yml` is outside the organisation workflow allowlist, and `ci.yml` does not call the workflow guard or approval gate | `.github/workflows/` contains `ci.yml` and `linked-issue.yml`; organisation `governance/workflows.json` | [eNet#35](https://github.com/embeddedos-org/eNet/issues/35) |
| CI does not run the docs check's unit tests, and no Markdown lint runs in CI | [ci.yml](../../.github/workflows/ci.yml) runs only `python3 ci/check_docs.py`; [README.md](../../README.md) "Unit tests for the docs check (CI does not run these)" | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| The design lists eNet among G3 repositories and stage 10 owners but does not say what a docs-only repository contributes to G3 evidence | architecture.md §12.1 G3 row; end-to-end-flow.md stage 10 "Owning repos" | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
