# eNet: Security architecture

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

eNet holds documents and a docs check, not networking code. Its security architecture therefore has two parts: protecting the integrity of the design record itself, and stating which trust zones, flows and controls the organisation design assigns to the networking lane that `eos/net` implements and that eNet specifies.

Open security findings are tracked through private security advisories (backlog item EI15); this document does not describe them.

## Assets

| Asset | Why it matters | Where |
| --- | --- | --- |
| Hardening requirements and test vectors | Implementers in other repositories adopt them as tests; their integrity determines what gets tested | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md), [dns-hardening.md](../dns-hardening.md) |
| Design decisions and bring-up contracts | Constrain hardware and protocol choices in other repositories | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md), [ocpp-target-decision.md](../ocpp-target-decision.md) |
| Bridge provenance and trial rules | Decide whether a bridge may enter the lane | [mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md), [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) |
| Repository and CI configuration | Controls what runs on pull requests | [.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Networking-lane key material (target, held elsewhere) | Thread dataset, Zigbee network and trust-centre keys, Matter fabric keys, NOCs and the DAC key; broker and bridge credentials | [home-profile.md](../home-profile.md) §1; [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.3; [mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md) "Credential isolation" |

## Trust boundaries and zones (ADR-207)

The repository itself runs in the engineering context (zone Z5: engineering, CI, simulation and offline signing). The runtime roles its notes specify map to zones as follows. The mapping is this document's reading of ADR-207, architecture.md §5.3 and the runtime diagram `diagrams/06-runtime.mmd`; no eNet note records it yet ([eNet#39](https://github.com/embeddedos-org/eNet/issues/39)).

| Role specified by an eNet note | Zone (reading) | Design basis | eNet note |
| --- | --- | --- | --- |
| Device MQTT client in `eos/net` | Z0 (device publisher) | flow F05; ADR-207 decision 6 | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) (broker side only) |
| Gateway MQTT broker | Z2 | `diagrams/06-runtime.mmd` node `BRK` | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) |
| DNS resolver in `eos/net` | Z0 or Z2, by profile | Not stated by the design | [dns-hardening.md](../dns-hardening.md) |
| MCP device bridges and hub MCP server | Z3 (MCP adapters) | architecture.md §5.3 Z3; EI14 | [device-bridges.md](../device-bridges.md), [ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md) |
| Hub host: border router, Matter controller | Z2 (restricted local services) | Not stated by the design (track not placed, EI33) | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.3 |
| Hub RCP firmware update | Z4 (maintenance) | ADR-207 Z4; EC09 | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.3 item 4 |
| Vendor cloud behind the agent surface | Z6 | flow F32 | [ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md) |
| DAC and key provisioning | Z1 (eSec) | ADR-207 decision 8 | [ehub-pro-spec.md](../ehub-pro-spec.md) §5 |

```mermaid
flowchart TB
  subgraph Z5["Z5 engineering context: eNet repository"]
    DOCS["docs/*.md design record"]
    CHK["ci/check_docs.py"]
  end
  subgraph CI["GitHub Actions"]
    CIY["ci.yml job docs"]
    LIY["linked-issue.yml job policy"]
  end
  ORG[".github reusable policy (pinned by commit)"]
  CONTRIB["Contributors and pull requests"]
  subgraph RT["Networking lane at runtime (target, implemented in eos)"]
    Z0["Z0 device: eos/net single MQTT client"]
    Z2["Z2 gateway broker and local services"]
    Z3["Z3 MCP bridges and agents (optional)"]
    Z1["Z1 eSec trust and policy (no implementation today)"]
    Z4["Z4 maintenance: RCP and firmware install"]
    Z6["Z6 site, fleet and cloud (optional)"]
  end
  CONTRIB -- "pull request" --> CIY
  CONTRIB -- "pull request" --> LIY
  LIY --> ORG
  DOCS -. "requirements" .-> RT
  Z0 -- "flow F05: events" --> Z2
  Z3 -- "flow F13: proposals only" --> Z2
  Z1 -. "decisions" .-> Z2
  Z3 -. "flow F28: DENY" .-> Z0
  Z6 -. "flow F32: DENY" .-> Z0
  Z2 -. "flow F34: MQTT topic to raw actuation DENY" .-> Z0
```

Zone names follow the glossary (Z0 device controller and protection, Z1 identity, policy, keys and audit, Z2 local services, Z3 model workers, apps, agents and parsers, Z4 maintenance updater and factory provisioning, Z5 engineering, CI, simulation and offline signing, Z6 site, fleet and cloud).

## Forbidden flows F28 to F34 as required controls

Each forbidden flow of the [flow matrix](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/flow-matrix.csv) is a required control. The table states which ones the networking lane must deny and where an eNet note already states a supporting requirement. The negative tests themselves belong in the implementing repositories' `ci.yml` (end-to-end-flow.md stage 10, "Evidence and CI lane").

| Flow | Required control (flow matrix) | Applies to eNet's lane | Supporting requirement in an eNet note |
| --- | --- | --- | --- |
| flow F28 | Z3 any to Z0 output or driver: DENY; direct access negative test | Yes: MCP bridges and agents | Bridge allowlists and bounded command sets ([mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) "Safety shape"); ADR-207 decision 2 not yet cited ([eNet#39](https://github.com/embeddedos-org/eNet/issues/39)) |
| flow F29 | Z3 any to Z1 key export or audit delete: DENY | Yes: bridges hold credentials | Agent never holds credentials; bridge brokers them ([mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md) "Credential isolation") |
| flow F30 | Z2 ordinary or Z3 any to Z4 activation or slot write: DENY | Yes: hub RCP update and debug-probe bridges | No eNet note cites Z4 separation (see the EC09 gap in [README.md](README.md#gaps)) |
| flow F31 | Z5 coding agent or CI identity to Z5 production signing key: DENY | eNet CI only | eNet holds no signing key and has no release workflow |
| flow F32 | Z6 cloud or fleet to Z0 actuator: DENY; remote command bypass fails | Yes: cloud agent surface, Alexa Skill surface | Hub keeps local control without the cloud ([ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md) "Auth model"); voice surface B not proposed ([ehub-pro-voice-split.md](../ehub-pro-voice-split.md) §3) |
| flow F33 | Z3 model worker to arbitrary network or device node: DENY unless a separate contract | Network allowlist side only | Bridges reach only allowlisted endpoints; network discovery off ([device-bridges.md](../device-bridges.md) "Trust notes") |
| flow F34 | MQTT any topic to Z0 raw actuation: DENY without authenticated ingress checks; broker ACK or retained command is not permission | Yes: the MQTT lane | Authentication before session, per-topic authorization, retained publish authorized as a publish ([mqtt-broker-hardening.md](../mqtt-broker-hardening.md) requirements 1 to 3) |

## Identities, keys and signing

- eNet holds no signing keys and produces no signed artefacts. There is no release workflow ([ci.yml](../../.github/workflows/ci.yml) and [linked-issue.yml](../../.github/workflows/linked-issue.yml) are the only workflows).
- Design requirement (ADR-205 decision 8): signing identities are never available to pull-request CI, and signing runs only in allowlisted workflows.
- The notes require separate key domains on a shared radio, with the DAC key in a secure element where present and never exportable to host tooling ([home-profile.md](../home-profile.md) §1), and identity delegated to eSec for DAC and PASE/CASE ([ehub-pro-spec.md](../ehub-pro-spec.md) §5), in line with ADR-207 decision 8.

## Supply-chain controls

- The organisation linked-issue policy is called by full commit SHA `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3`, with the same value as `policy_ref` ([linked-issue.yml](../../.github/workflows/linked-issue.yml)).
- The docs check uses only the Python standard library, so no package is installed at CI time ([ci/check_docs.py](../../ci/check_docs.py)).
- No third-party code is vendored; the repository has no source tree ([AGENTS.md](../../AGENTS.md) "Repo contents").
- For candidates it evaluates, the bridge lane requires a pinned source commit and a reproducible build before any trial ([mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md) "Provenance checklist"), and the home profile requires host builder tooling to pin and audit its dependencies ([home-profile.md](../home-profile.md) §4).

## Controls present today (with paths)

| Control | Path |
| --- | --- |
| Linked-issue workflow triggers on `pull_request`, not `pull_request_target` | [linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Reusable policy pinned by commit SHA | [linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Docs integrity check (one H1, relative links resolve) on every push and pull request to `master` | [ci.yml](../../.github/workflows/ci.yml), [ci/check_docs.py](../../ci/check_docs.py) |
| Private disclosure guidance (no public issues for suspected vulnerabilities) | [docs/wiki/Security.md](../wiki/Security.md), [README.md](../../README.md) "Contributing" |
| Pull request template requires a closing-issue reference | [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) |
| Design requirements for implementers: broker authentication and per-topic authorization, fail-closed parsing, bounded resources | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) "Requirements"; [dns-hardening.md](../dns-hardening.md) "Requirements" |
| Design requirements for bridges: allowlisted destinations, identity binding, no credentials held by the agent, bounded commands, fail-closed on every failure path | [device-bridges.md](../device-bridges.md) "Trust notes"; [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) "Safety shape" |
| Design requirement: per-hub generated Thread dataset; separate key domains on a shared radio | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.3 item 3; [home-profile.md](../home-profile.md) §1 |

The design-requirement rows are documents, not enforcement; no code in this repository implements them.

## Controls the design requires

- Trust zones Z0 to Z6 and local control authority; no direct route from an MQTT message, MCP tool, workflow or cloud service to a HAL or actuator (ADR-207 decisions 1 and 2).
- Negative tests for every forbidden flow F28 to F34 in the owning repositories' `ci.yml` (end-to-end-flow.md stage 10).
- Authenticated runtime events with identity, epoch, sequence and freshness checks on the MQTT lane (EI09, EC10).
- Identity delegated to eSec; no repository-local identity authority in an EoS profile (ADR-207 decision 8).
- Z3 components (agents, MCP adapters, bridges) enter a profile only with separate identity, a tool allowlist, no ambient credentials, budgets and boundary tests (EI14).
- No autonomous agent invokes an irreversible operation (ADR-205 decision 9).
- Isolation claims require enforcement plus tests; names and containers are not isolation evidence (ADR-207 decision 10).
- Every component enters a profile under the same profile and security rules (ADR-207 decision 9).
- Workflows limited to the organisation allowlist, with pull-request CI/CD behind an approving review (organisation `governance/workflows.json`).

## Current state

eNet checks its design record with the docs check and a SHA-pinned linked-issue workflow, as listed above. It holds no secrets, keys or runtime services. The runtime controls for networking are design requirements in documents; their implementation status belongs to `eos` and eSec.

## Target state (v10.2.1)

- The ADR-207 reference record states the current home (`eos/net`) and target owner for each networking role.
- Each networking note maps the runtime roles it specifies to a zone and cites the ADR-207, EI09 and EI14 controls and the forbidden flows above.
- Named owners and a CODEOWNERS file per open decision OD-7 (EI33).

## Gaps that are not security findings

These gaps are documentation and ownership gaps. None of them is a security finding.

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Networking roles in the design notes are not mapped to trust zones Z0 to Z6, and the forbidden flows are not cited | No zone ID or flow ID in the design notes outside `docs/architecture/`; ADR-207 ratification table asks eNet to record current home versus target owner per role | [eNet#39](https://github.com/embeddedos-org/eNet/issues/39) (related: [eNet#37](https://github.com/embeddedos-org/eNet/issues/37)) |
| No CODEOWNERS and no named owners | No `CODEOWNERS` file at d9f8e5d | EI33 ([.github#63](https://github.com/embeddedos-org/.github/issues/63)), open decision OD-7 |
