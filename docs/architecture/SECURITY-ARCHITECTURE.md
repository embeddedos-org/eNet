# eNet: Security architecture

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

eNet holds documents and a docs check, not networking code. Its security architecture therefore has two parts: protecting the integrity of the design record itself, and stating which trust zones and controls the organisation design assigns to the networking lane that `eos/net` implements.

Open security findings are tracked through private security advisories (backlog item EI15); this document does not describe them.

## Assets

| Asset | Why it matters | Where |
| --- | --- | --- |
| Hardening requirements and test vectors | Implementers in other repositories adopt them as tests; their integrity determines what gets tested | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md), [dns-hardening.md](../dns-hardening.md) |
| Design decisions and bring-up contracts | Constrain hardware and protocol choices in other repositories | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md), [ocpp-target-decision.md](../ocpp-target-decision.md) |
| Repository and CI configuration | Controls what runs on pull requests | [.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Networking-lane key material (target, held elsewhere) | Device, broker, bridge and radio-domain credentials described as design requirements | [home-profile.md](../home-profile.md) section 1 (key-material separation); [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) "Safety shape" |

## Trust boundaries and zones (ADR-207)

```mermaid
flowchart TB
  subgraph REPO["eNet repository (Z5 engineering context)"]
    DOCS["docs/*.md design record"]
    CHK["ci/check_docs.py"]
  end
  subgraph CI["GitHub Actions"]
    CIY["ci.yml Docs check"]
    LIY["linked-issue.yml"]
  end
  ORG[".github reusable policy (pinned by commit)"]
  CONTRIB["Contributors and pull requests"]
  subgraph RT["Networking lane at runtime (target, implemented in eos)"]
    Z0["Z0 device: eos/net single MQTT client"]
    Z2["Z2 gateway services and broker"]
    Z3["Z3 MCP bridges and agents (optional)"]
    Z1["Z1 eSec trust and policy (no implementation today)"]
  end
  CONTRIB -- "pull request" --> CIY
  CONTRIB -- "pull request" --> LIY
  LIY --> ORG
  DOCS -. "requirements" .-> RT
  Z3 -- "requests via policy only" --> Z2
  Z2 -- "EC10 over MQTT" --> Z0
  Z1 -. "identity and policy decisions" .-> Z2
```

Zone names follow the glossary (Z0 device controller and protection, Z1 identity, policy, keys and audit, Z2 local services, Z3 model workers, apps, agents and parsers, Z5 engineering, CI, simulation and offline signing). The runtime part of the diagram is a target; the zone placement of the broker and bridges is this document's reading of ADR-207 and architecture.md §5.3, not a recorded decision.

## Identities, keys and signing

- eNet holds no signing keys and produces no signed artefacts. There is no release workflow ([.github/workflows/ci.yml](../../.github/workflows/ci.yml) and [linked-issue.yml](../../.github/workflows/linked-issue.yml) are the only workflows).
- Design requirement (ADR-205 decision 8): signing identities are never available to pull-request CI, and signing runs only in allowlisted workflows.

## Supply-chain controls

- The organisation linked-issue policy is called by full commit SHA `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3`, with the same value as `policy_ref` ([linked-issue.yml](../../.github/workflows/linked-issue.yml)).
- The docs check uses only the Python standard library, so no package is installed at CI time ([ci/check_docs.py](../../ci/check_docs.py)).
- No third-party code is vendored; the repository has no source tree ([AGENTS.md](../../AGENTS.md) "Repo contents").

## Controls present today (with paths)

| Control | Path |
| --- | --- |
| Linked-issue workflow triggers on `pull_request`, not `pull_request_target` | [linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Reusable policy pinned by commit SHA | [linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Docs integrity check (one H1, relative links resolve) on every push and pull request to `master` | [ci.yml](../../.github/workflows/ci.yml), [ci/check_docs.py](../../ci/check_docs.py) |
| Private disclosure guidance (no public issues for suspected vulnerabilities) | [docs/wiki/Security.md](../wiki/Security.md), [README.md](../../README.md) "Contributing" |
| Pull request template requires a closing-issue reference | [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) |
| Design requirements for implementers: broker authentication and per-topic authorization, fail-closed parsing, bounded resources | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) "Requirements"; [dns-hardening.md](../dns-hardening.md) "Requirements" |
| Design requirements for bridges: allowlisted destinations, identity binding, no credentials held by the agent, bounded commands | [device-bridges.md](../device-bridges.md) "Trust notes"; [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) "Safety shape" |
| Design requirement: separate key domains on a shared radio | [home-profile.md](../home-profile.md) section 1 |

The design-requirement rows are documents, not enforcement; no code in this repository implements them.

## Controls the design requires

- Trust zones Z0 to Z6 and local control authority; no direct route from an MQTT message, MCP tool, workflow or cloud service to a HAL or actuator (ADR-207 decisions 1 and 2).
- Authenticated runtime events with identity, epoch, sequence and freshness checks on the MQTT lane (EI09, EC10).
- Identity delegated to eSec; no repository-local identity authority in an EoS profile (ADR-207 decision 8).
- Z3 components (agents, MCP adapters, bridges) enter a profile only with separate identity, a tool allowlist, no ambient credentials, budgets and boundary tests (EI14).
- No autonomous agent invokes an irreversible operation (ADR-205 decision 9).
- Isolation claims require enforcement plus tests; names and containers are not isolation evidence (ADR-207 decision 10).
- A component with open private P0 or P1 security findings enters no profile until they are fixed or owner-accepted (ADR-207 decision 9, EI15).
- Workflows limited to the organisation allowlist, with pull-request CI/CD behind an approving review (organisation `governance/workflows.json`).

## Current state

eNet checks its design record with the docs check and a SHA-pinned linked-issue workflow, as listed above. It holds no secrets, keys or runtime services. The runtime controls for networking are design requirements in documents; their implementation status belongs to `eos` and eSec.

## Target state (v10.2.1)

- The ADR-207 reference record states the current home (`eos/net`) and target owner for each networking role.
- The networking design record maps each runtime role it specifies (device client, gateway broker, bridges) to a trust zone and cites the ADR-207, EI09 and EI14 controls above.
- Named owners and a CODEOWNERS file per open decision OD-7.

## Gaps that are not security findings

These gaps are documentation and ownership gaps. None of them is a security finding.

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| Networking roles in the design notes are not mapped to trust zones Z0 to Z6 | No zone ID in the design notes outside `docs/architecture/`; ADR-207 ratification table asks eNet to record current home versus target owner per role | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (related: [eNet#37](https://github.com/embeddedos-org/eNet/issues/37)) |
| No CODEOWNERS and no named owners | No `CODEOWNERS` file at d9f8e5d | EI01 ([embeddedos-stack#66](https://github.com/embeddedos-org/embeddedos-stack/issues/66)), open decision OD-7 |
