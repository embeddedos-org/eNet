# eNet: Architecture document set

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

This directory is eNet's architecture record under the EoS v10.2.1 organisation design. It uses the **short variant** of the [architecture template](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture-template.md), because the adoption map records eNet as a docs-only repository: it holds the networking design record, and the networking code lives in [`eos`](https://github.com/embeddedos-org/eos) under `net/` ([README.md](../../README.md), sections "Status" and "When code moves here").

## Role in the ecosystem

| Field | Value | Source |
| --- | --- | --- |
| Role | Networking design record | [Adoption map](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/adoption-map.md) |
| Runtime layer | L5 platform services (eIPC, MQTT and eNet) | [architecture.md §1.2](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#12-stable-runtime-layers); the repository README says "Services group (layer L5)" |
| Product family | EoS Connect and Trust (eIPC, eNet, eSec) | [architecture.md §1.1](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#11-product-families-and-responsibility) |
| Engineering plane | None. eNet is not an ebuild plane (EP0 to EP6) | Adoption map |
| Code location | `eos/net` (current home); eNet is the target owner of networking design (ADR-207 decision 3) | [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) |

```mermaid
flowchart LR
  ENET["eNet (design record, this repository)"] -- "requirements and studies" --> EOSNET["eos/net (implementation)"]
  EOSNET -- "EC10 envelopes over MQTT 3.1.1 (target)" --> GW["Gateway units (EI19, target)"]
  ESEC["eSec (policy, Z1 target)"] -. "security controls" .-> ENET
  EIPC["eIPC (host messaging)"] -. "same L5 family" .-> ENET
```

## Audited maturity

**Experimental** (Phase 1 audit of 2026-12-15, as printed in the adoption map). No release, tag or maturity evidence exists in this repository: `git tag` at d9f8e5d lists no tags, and the only workflows are [ci.yml](../../.github/workflows/ci.yml) and [linked-issue.yml](../../.github/workflows/linked-issue.yml) (no release workflow).

## Document index

| File | Content |
| --- | --- |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context, build targets |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | The parts of the design record and their responsibilities |
| [DATA-FLOW.md](DATA-FLOW.md) | What moves from this record into implementations and evidence |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Tooling, organisation repositories consumed and consuming |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Docs check, CI, place in the end-to-end flow |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Pass, fail and not run for the docs check; error semantics the design asks of `eos/net` |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Assets, trust boundaries, controls present and required |

## Organisation ADRs to ratify or reference

| ADR | eNet role | Ratification status | Record |
| --- | --- | --- | --- |
| [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) runtime domains, trust zones and local control authority | ref | Not recorded. ADR-207 is Proposed; the eNet reference record `decisions/RATIFY-ADR-207.md` does not exist at d9f8e5d | To add under [eNet#37](https://github.com/embeddedos-org/eNet/issues/37) |

The documents also cite ADR-205 and ADR-208 for evidence and signing rules, but the adoption map does not ask eNet to ratify or reference them.

## Contracts produced and consumed

| Contract | eNet role | Note |
| --- | --- | --- |
| EC10 observation, request and result | Consumer (per the [contract index](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/contracts/contract-index.csv)) | eNet holds no code; see [DATA-FLOW.md](DATA-FLOW.md) |

eNet produces no EC contract.

## Backlog items owned, with their GitHub issues

None. The adoption map states that eNet owns no backlog item in this edition, and that its adoption actions are tracked through issues in this repository until an item is allocated. Related items owned elsewhere that name eNet or its MQTT lane:

- EI09 authenticated runtime events: [embeddedos-org/eSec#21](https://github.com/embeddedos-org/eSec/issues/21)
- EI19 gateway base units: [embeddedos-org/eos#629](https://github.com/embeddedos-org/eos/issues/629)
- EI15 private security advisories: [embeddedos-org/.github#56](https://github.com/embeddedos-org/.github/issues/56)
- MQTT prerequisite: [embeddedos-org/eos#268](https://github.com/embeddedos-org/eos/issues/268)

## Repository-local ADRs

None. There is no `decisions/` or `docs/adr/` directory at d9f8e5d. Several design notes record local decisions in prose, for example [ble-commissioning-audit.md](../ble-commissioning-audit.md) and [ocpp-target-decision.md](../ocpp-target-decision.md); they are not numbered ADRs.

## How to keep the set current

1. When a change touches scope, the move criteria in [README.md](../../README.md) or a design note listed in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md), update the affected file and the "Last verified against" line.
2. Run `python3 ci/check_docs.py` ([ci/check_docs.py](../../ci/check_docs.py)); it covers this directory because it walks `docs/`.
3. Run markdownlint with the organisation configuration before opening a pull request.
4. When code moves from `eos/net` into this repository, switch from the short variant to the standard set.

## Organisation design

- Package: <https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem>
- End-to-end flow: <https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md>
- Adoption issue: [embeddedos-org/eNet#37](https://github.com/embeddedos-org/eNet/issues/37)
- Backlog issues: none owned (see [Backlog items owned](#backlog-items-owned-with-their-github-issues))

## Gap tracking

The gaps in this set that no existing backlog item covered are tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (one checklist; P1 gaps have their own linked issues). Organisation-level gaps found in the same pass became backlog items EI27 to EI35 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No ADR-207 reference record and no ADR directory | No `decisions/` or `docs/adr/` at d9f8e5d; ADR-207 ratification table lists `decisions/RATIFY-ADR-207.md` (ref) for eNet | [eNet#37](https://github.com/embeddedos-org/eNet/issues/37) |
