# eNet: Architecture document set

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

This directory is eNet's architecture record under the EoS v10.2.1 organisation design. It uses the **short variant** of the [architecture template](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture-template.md), because the adoption map records eNet as a docs-only repository: it holds the networking design record, and the networking code lives in [`eos`](https://github.com/embeddedos-org/eos) under `net/` ([README.md](../../README.md), sections "Status" and "When code moves here"). Per template rule 7 the set is as deep as the repository: every one of its thirteen subsystems has a subsection in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md), and every design note is reconciled below.

## Role in the ecosystem

| Field | Value | Source |
| --- | --- | --- |
| Role | Networking design record | [Adoption map](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/adoption-map.md) |
| Runtime layer | L5 platform services (eIPC, MQTT and eNet) | [architecture.md §1.2](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#12-stable-runtime-layers); the repository README says "Services group (layer L5)" |
| Product family | EoS Connect and Trust (eIPC, eNet, eSec) | [architecture.md §1.1](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#11-product-families-and-responsibility) |
| Engineering plane | None. eNet is not an ebuild plane (EP0 to EP6) | Adoption map |
| Code location | `eos/net` (current home); eNet is the target owner of networking design (ADR-207 decision 3) | [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) |
| Service family | A connectivity, "eNet and eos" | [component-catalog.md](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/component-catalog.md), "Mapping the 12 service families" |

```mermaid
flowchart LR
  ENET["eNet (design record, this repository)"] -- "requirements and test vectors" --> EOSNET["eos/net (implementation)"]
  EOSNET -- "EC10 envelopes over MQTT 3.1.1 (target)" --> GW["Gateway units (EI19, target)"]
  ENET -- "broker requirements (architecture.md 5.2)" --> BRK["Gateway MQTT broker Z2 (target)"]
  ESEC["eSec (policy, Z1 target)"] -. "security controls" .-> ENET
  EIPC["eIPC (host messaging)"] -. "same L5 family" .-> ENET
  EOSIM["EoSim (H4 border-router sim)"] -. "simulation of commissioning" .-> ENET
```

## Audited maturity

**Experimental** (Phase 1 audit of 2026-12-15, as printed in the adoption map). No release, tag or maturity evidence exists in this repository: `git tag` at d9f8e5d lists no tags, and the only workflows are [ci.yml](../../.github/workflows/ci.yml) and [linked-issue.yml](../../.github/workflows/linked-issue.yml) (no release workflow).

## Document index

| File | Content |
| --- | --- |
| [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Purpose, scope, context, build targets |
| [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) | The thirteen subsystems, each with path, responsibility, interface, structure, dependencies and tests |
| [DATA-FLOW.md](DATA-FLOW.md) | Data objects and formats, flow-matrix rows eNet takes part in, persistence, evidence |
| [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md) | Tool pins, design-target pins in the notes, upstream projects named, organisation repositories |
| [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Docs check and CI sequences, place in diagrams 05, 07 and 08, end-to-end stages |
| [ERROR-HANDLING.md](ERROR-HANDLING.md) | Docs-check messages and exit codes; status vocabularies of the notes mapped to ADR-208 |
| [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Assets, zones, forbidden flows F28 to F34 as required controls, controls present |

### Subsystem coverage

| # | Subsystem | Path | Where described | Status |
| --- | --- | --- | --- | --- |
| 1 | Repository entry | `README.md`, `AGENTS.md`, `LICENSE`, `.gitignore` | [COMPONENT-DESIGN.md §1](COMPONENT-DESIGN.md#1-repository-entry), [SYSTEM-OVERVIEW.md](SYSTEM-OVERVIEW.md) | Described |
| 2 | Workflows and pull-request template | `.github/` | [COMPONENT-DESIGN.md §2](COMPONENT-DESIGN.md#2-workflows-and-pull-request-template), [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Described |
| 3 | Docs check | `ci/` | [COMPONENT-DESIGN.md §3](COMPONENT-DESIGN.md#3-docs-check), [ERROR-HANDLING.md](ERROR-HANDLING.md) | Described (with diagram) |
| 4 | LLM index | `llms.txt`, `llms-full.txt` | [COMPONENT-DESIGN.md §4](COMPONENT-DESIGN.md#4-llm-index), [DATA-FLOW.md](DATA-FLOW.md) | Described |
| 5 | Wiki mirror | `docs/wiki/` | [COMPONENT-DESIGN.md §5](COMPONENT-DESIGN.md#5-wiki-mirror) | Described; stale snapshot is a gap |
| 6 | Architecture set | `docs/architecture/` | [COMPONENT-DESIGN.md §6](COMPONENT-DESIGN.md#6-architecture-set) | Described |
| 7 | Protocol hardening specifications | `docs/dns-hardening.md`, `docs/mqtt-broker-hardening.md` | [COMPONENT-DESIGN.md §7](COMPONENT-DESIGN.md#7-protocol-hardening-specifications), [DATA-FLOW.md](DATA-FLOW.md) | Described |
| 8 | BLE commissioning audit | `docs/ble-commissioning-audit.md` | [COMPONENT-DESIGN.md §8](COMPONENT-DESIGN.md#8-ble-commissioning-audit) | Described |
| 9 | MCP device-bridge lane | `docs/device-bridges.md`, `docs/mcp-bridge-*.md` | [COMPONENT-DESIGN.md §9](COMPONENT-DESIGN.md#9-mcp-device-bridge-lane), [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md) | Described (with diagram); not placed by the design |
| 10 | Radio and fieldbus studies | `docs/matter-thread-note.md`, `docs/lorawan-study.md`, `docs/subghz-three-way-plan.md`, `docs/tsn-ethercat-lane.md` | [COMPONENT-DESIGN.md §10](COMPONENT-DESIGN.md#10-radio-and-fieldbus-studies) | Described; partly not placed by the design |
| 11 | Home-systems plan and home profile | `docs/home-systems-plan.md`, `docs/home-profile.md` | [COMPONENT-DESIGN.md §11](COMPONENT-DESIGN.md#11-home-systems-plan-and-home-profile) | Described; placement is EI33 |
| 12 | eHub-Pro hub specification set | `docs/ehub-pro-*.md` (six files) | [COMPONENT-DESIGN.md §12](COMPONENT-DESIGN.md#12-ehub-pro-hub-specification-set), [ERROR-HANDLING.md](ERROR-HANDLING.md), [EXECUTION-FLOW.md](EXECUTION-FLOW.md) | Described (with diagram); placement is EI33 |
| 13 | EV-charging lane | `docs/ocpp-target-decision.md`, `docs/ev8-afir-decision-ev3-gapmap.md` | [COMPONENT-DESIGN.md §13](COMPONENT-DESIGN.md#13-ev-charging-lane) | Described; placement is EI33 |

No vendored, generated or third-party code is tracked (`git ls-tree -r d9f8e5d` lists 37 files, all first-party documents, workflows or the docs check).

## Design-flow traceability

Status words apply to eNet's responsibility, which the design defines as networking **design** with implementation in `eos/net` (ADR-207 decision 3). "Implemented" means an eNet note covers the responsibility; "partial" means a note covers part of it; "not implemented" means no eNet note covers it. No row claims that `eos/net` implements anything; implementation status is not verified in this repository.

| Kind | Design item | eNet role | Status | Evidence or reason |
| --- | --- | --- | --- | --- |
| Catalog cluster | eNet/link/time/discovery (home "eos/net, eNet"; acceptance "freshness, clock/lease, reconnect, ACL") | Design owner | Partial | ACL: [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) requirement 2; freshness, clock or lease, reconnect, time and discovery: no eNet note |
| Catalog cluster | eIPC and broker (home "eIPC/upstream Mosquitto") | Supplies broker requirements | Partial | architecture.md §5.2 names [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) as the broker requirement source; owner of broker configuration is ambiguous (gap in [DEPENDENCY-GRAPH.md](DEPENDENCY-GRAPH.md#gaps)) |
| Catalog cluster | Agent/MCP (home "eVera/eFlow") | Not placed; eNet homes a bridge lane | Not applicable by design, overlaps | [device-bridges.md](../device-bridges.md); gap in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#gaps) |
| Register | A01 eTCPIP (eos/net; eNet, G3) | Co-owner | Partial | README scope lists TCP/IP; the decision of record is eos ADR-014 (lwIP, Proposed), linked from [README.md](../../README.md) "Documentation"; no eNet note |
| Register | A02 eNIC, A04 eDHCP, A10 eNetDiag (eos/net, G3) | Design home of eos/net (ADR-207 decision 3) | Not implemented | No eNet note (a case-insensitive search of `docs/*.md` for `dhcp` and `diagnos` matches only one hub failure-table row in [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §8) |
| Register | A03 eDNS (eos/net; selected stack, G3) | Design home | Partial | [dns-hardening.md](../dns-hardening.md) covers malformed input; caching, timeouts, stale resolution and mDNS are not covered |
| Register | A05 eTLS (eSec policy) | None | Not applicable | Owner eSec; README scope "Security integration through eSec/TLS" only |
| Register | A06 eVPN (eNet, G9) | Owner | Not implemented | No eNet note |
| Register | A07 eMQTT (eNet client; gateway Mosquitto, G3) | Owner (client) | Partial | Broker side: [mqtt-broker-hardening.md](../mqtt-broker-hardening.md); client topic namespace, EC10 mapping and EC17/EC18 semantics missing ([eNet#38](https://github.com/embeddedos-org/eNet/issues/38)) |
| Register | A08 eCoAP (eNet, G9) | Owner | Not implemented | README scope lists CoAP; no eNet note |
| Register | A09 eBluetooth (eos/drivers; eNet, G9) | Co-owner | Partial | [ble-commissioning-audit.md](../ble-commissioning-audit.md) records the commissioning-bearer audit; pairing, GATT permissions and credential reset have no eNet note |
| Register | A11 eTime (eos time/clock service) | Named in catalog cluster only | Not applicable by register | Register owner is eos; the catalog cluster name includes "time" (gap below) |
| Register | A12 eDiscovery (eNet; eIPC registry, G3) | Owner | Not implemented | README scope "Device discovery"; no eNet note (mDNS/SRP appear only as hub-host duties in [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.3) |
| Register | D07 eStream (eNet/eIPC streaming, G3) | Co-owner | Not implemented | No eNet note |
| Register | E08 eTelemetry (eNet bridge; eDB outbox, G3) | Owner (bridge) | Not implemented | No eNet note on the telemetry bridge |
| Register | G12 eServiceDiscovery (eIPC registry + eNet discovery, G3) | Co-owner | Not implemented | No eNet note |
| Register | H01 eCAN (eos/drivers CAN; eNet adapter, G9) | Owner (adapter) | Not implemented | [tsn-ethercat-lane.md](../tsn-ethercat-lane.md) "Lane scope" marks CAN FD "Noted"; no adapter design |
| Register | H03 eIndustrial, H06 eFieldbus (domain adapter) | None by register | Not applicable by register, overlaps | eNet notes scope modbus-mcp and an EtherCAT master ([device-bridges.md](../device-bridges.md), [tsn-ethercat-lane.md](../tsn-ethercat-lane.md)); gap in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md#gaps) |
| Register | I03 eGateway (gateway profile; eNet/eIPC, G3) | Co-owner | Not implemented | No eNet note on device-to-site bridge semantics |
| Register | I04 eBroker (gateway Mosquitto) | Requirements | Partial | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) requirements 1 to 6 |
| Register | S2-05, S2-06, S2-52 (aggregates naming eNet/eIPC or eNet bridge) | Co-owner via I03, E08 | Not implemented | As I03 and E08 |
| Register | S2-08 Networking Service (eNet), aggregates A01, A02, A06, A07, A09, A10 | Owner | Partial | As the linked rows |
| Register | S2-09 eMQTT, S2-18 eMessage | Co-owner via A07, D07 | Partial | As A07 and D07 |
| Register | S2-11 eDiscovery, S2-20 eAPI | Co-owner via A12, G12 | Not implemented | As A12 and G12 |
| Register | S2-57 eCAN | Owner (adapter) | Not implemented | As H01 |
| Register | S2-60 eTelemetry | Owner (bridge) | Not implemented | As E08 |
| Register | S2-62 eMesh (eNet mesh adapter, G3/G9) | Owner | Partial | Thread mesh design targets in [matter-thread-note.md](../matter-thread-note.md) and [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md); "one actual mesh protocol" evaluation not run |
| Register | V1038 token reduction and network comparison (eAI/eNet/EoSim, G5) | Co-owner | Not implemented | No eNet note; no eNet note claims token or cost savings (`rg -i token docs/*.md` matches credential tokens only), consistent with ADR-207 decision 6 |
| Register | AO07 MCP and external agent adapters (eFlow/eSyncBridge-Agents) | None by register | Not applicable by register, overlaps | See the Agent/MCP cluster row |
| Flow | flow F05 Z0 device publisher to Z2 broker | Specifies requirements (carry) | Partial | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) requirements 1, 2, 5; see [DATA-FLOW.md](DATA-FLOW.md#flow-matrix-rows) |
| Flow | flow F09, flow F10 deviced to controller board link | Design home by this set's reading: architecture.md §5.2 "MCU <-> host" row names a "selected authenticated link, MQTT or CAN adapter", and ADR-207 decision 3 makes eNet the networking design owner; neither the flow matrix nor §5.2 names eNet | Not implemented | No eNet note on the MCU-to-host link |
| Flow | flow F13 Z3 agent or MCP adapter to Z2 workflowd | Bridge lane overlaps | Conflict | Bridge notes route agents to devices through bridges ([device-bridges.md](../device-bridges.md)); [eNet#39](https://github.com/embeddedos-org/eNet/issues/39) |
| Flow | flow F23 Z2 site exporter to Z6 through an allowlisted bridge | E08 "eNet bridge" | Not implemented | No eNet note |
| Flow | flow F22 Z6 fleet to Z2 | None | Not applicable | eFleet deferred; no eNet role named |
| Flow | flow F28, flow F32, flow F34 (forbidden) | Must deny | Partial | Required controls in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#forbidden-flows-f28-to-f34-as-required-controls) |
| Flow | flow F29, flow F30, flow F31, flow F33 (forbidden) | None | Not applicable | eNet holds no keys, updater, signer or model worker; listed in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#forbidden-flows-f28-to-f34-as-required-controls) |
| Diagram | `diagrams/02-ownership-and-dependencies.mmd` node `RT` "eos, eBoot, eFirmware, eNet, eIPC, eSec" | Contract consumer | Partial | Placement holds; the ADR-207 reference record is missing ([eNet#37](https://github.com/embeddedos-org/eNet/issues/37)) |
| Diagram | `diagrams/06-runtime.mmd` node `BRK` "MQTT broker Z2"; `baseline/diagrams/01-system.mmd` node `B` | Broker requirements | Partial | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) |
| Diagram | `baseline/diagrams/04-daemon-readiness.mmd` node `N` "Network and local Mosquitto" | Design home of network bring-up | Not implemented | No eNet note on gateway network readiness; no unit owner in EI19 |
| Diagram | `diagrams/00-end-to-end-flow.mmd` nodes `S9`, `S10` | Design input | Partial | See stages below |
| Diagram | `diagrams/08-qualification-lanes.mmd` node `E2` "G3-G4: identity, link, lifecycle"; `baseline/diagrams/08-gates.mmd` node `G3` "Secure link G3" | Requirements only | Partial | eNet listed among G3 repositories (architecture.md §12.1); contribution undefined ([eNet#40](https://github.com/embeddedos-org/eNet/issues/40)) |
| Diagram | `diagrams/07-update-feedback.mmd` nodes `ISSUE`, `TEST` | Docs change control | Partial | Notes land through issues and [ci.yml](../../.github/workflows/ci.yml); see [EXECUTION-FLOW.md](EXECUTION-FLOW.md#place-in-diagrams-05-07-and-08) |
| Diagram | `diagrams/05-build-dag.mmd` | None | Not applicable | No build (README "Build and test") |
| Diagram | `diagrams/01`, `03`, `04`, `09`; `baseline/diagrams/02`, `03`, `05`, `06`, `07` | None | Not applicable | eNet is not a node; no hardware, storage, update or control-authority role |
| Stage | Stage 9 deploy | "eNet (design; implementation in `eos/net`)" | Partial | [end-to-end-flow.md stage 9](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md#stage-9-deploy-device-d-and-gateway-g-profiles) |
| Stage | Stage 10 operate | Owning repository with eIPC | Partial | EC10, EC17, EC18 lane semantics missing ([eNet#38](https://github.com/embeddedos-org/eNet/issues/38)) |
| Stage | Stage 5 verification | Vector source | Partial | Vectors defined in [dns-hardening.md](../dns-hardening.md) and [mqtt-broker-hardening.md](../mqtt-broker-hardening.md); adoption by implementers not verified |
| Stage | Stage 12 feedback and change | Change records | Implemented | Notes reference their issues (for example [eNet#7](https://github.com/embeddedos-org/eNet/issues/7) in [home-systems-plan.md](../home-systems-plan.md)); [linked-issue.yml](../../.github/workflows/linked-issue.yml) grades closing-issue links |
| Stage | Stages 1 to 4, 6 to 8, 11 | None | Not applicable | No build, release, factory or update role |
| Contract | EC10 observation, request and result | Consumer (contract index) | Not implemented | [eNet#38](https://github.com/embeddedos-org/eNet/issues/38), [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| Contract | EC17 status and error; EC18 time and counter | Not listed as producer or consumer in the contract index; end-to-end stage 10 names these contracts and lists eNet with eIPC among its owning repositories | Not implemented | [eNet#38](https://github.com/embeddedos-org/eNet/issues/38) |
| Contract | EC07 component release | None | Not applicable | No release; the `enet/wifi` manifest lives in embeddedos-stack |

## Organisation ADRs to ratify or reference

| ADR | eNet role | Ratification status | Record |
| --- | --- | --- | --- |
| [ADR-207](https://github.com/embeddedos-org/.github/blob/master/decisions/ADR-207-runtime-domains-trust-zones-and-local-control-authority.md) runtime domains, trust zones and local control authority | ref | Not recorded. ADR-207 is Proposed; the eNet reference record `decisions/RATIFY-ADR-207.md` does not exist at d9f8e5d | To add under [eNet#37](https://github.com/embeddedos-org/eNet/issues/37) |

The documents also cite ADR-205, ADR-208 and ADR-209 for signing, evidence and product-scope rules; the adoption map does not ask eNet to ratify or reference them.

## Contracts produced and consumed

| Contract | eNet role | Note |
| --- | --- | --- |
| EC10 observation, request and result | Consumer (per the [contract index](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/contracts/contract-index.csv)) | eNet holds no code; see [DATA-FLOW.md](DATA-FLOW.md) |

eNet produces no EC contract. It does publish cross-repository interfaces that the contract index does not list (the DNS and MQTT vector sets and the hub-radio bring-up contract; gap in [DATA-FLOW.md](DATA-FLOW.md#gaps)).

## Backlog items owned, with their GitHub issues

| Item | Role | Issue | What it asks of eNet |
| --- | --- | --- | --- |
| EI33 Owners for unassigned components and tracks | Co-owner (listed in `owner_repo` in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml)) | [.github#63](https://github.com/embeddedos-org/.github/issues/63) | "The eNet home-systems and EV-charging tracks are placed relative to ADR-209 (in scope, deferred or out of scope)" |

Related items owned elsewhere that bear on eNet's lane (none lists eNet in `owner_repo`; EI09 names the MQTT lane through `eos/net`):

- EI09 authenticated runtime events: [embeddedos-org/eSec#21](https://github.com/embeddedos-org/eSec/issues/21)
- EI19 gateway base units: [embeddedos-org/eos#629](https://github.com/embeddedos-org/eos/issues/629)
- EI14 optional agent, site and enterprise profile containment: [embeddedos-org/eFlow#30](https://github.com/embeddedos-org/eFlow/issues/30)
- EI29 contract index coverage: [embeddedos-org/embeddedos-stack#71](https://github.com/embeddedos-org/embeddedos-stack/issues/71)
- MQTT prerequisite: [embeddedos-org/eos#268](https://github.com/embeddedos-org/eos/issues/268)

## Repository-local ADRs and design documents

There is no `decisions/` or `docs/adr/` directory at d9f8e5d, so there are no numbered local ADRs. Several notes record local decisions in prose. Each in-repository design document is reconciled with this set and the organisation design below.

| Document | Kind | Reconciliation | Notes |
| --- | --- | --- | --- |
| [README.md](../../README.md) | Scope and move criteria | Agrees | Move criteria match ADR-207 decision 3 (design in eNet, code in `eos/net`) |
| [AGENTS.md](../../AGENTS.md) | Contributor notes | Agrees | Same commands as [EXECUTION-FLOW.md](EXECUTION-FLOW.md) |
| [dns-hardening.md](../dns-hardening.md) | Requirements | Agrees | Partial coverage of register A03 |
| [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) | Requirements | Agrees | Named by architecture.md §5.2; vectors do not trace to flow F05 and flow F34 negative acceptance (gap in [DATA-FLOW.md](DATA-FLOW.md#gaps)) |
| [ble-commissioning-audit.md](../ble-commissioning-audit.md) | Decision record (SH1) | Agrees | "Simulate" keeps sim and hardware evidence separate, as ADR-208 asks |
| [device-bridges.md](../device-bridges.md) | Lane catalogue | Conflict | Ownership against register AO07 and the Agent/MCP cluster; zone mapping ([eNet#39](https://github.com/embeddedos-org/eNet/issues/39)) |
| [mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md) | Evaluation | Conflict | Same lane ownership; its provenance checklist matches EI14 elements (allowlist, no ambient credentials) |
| [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) | Trial plan | Conflict | Same lane ownership; "deferred by environment" is a not-run result, consistent with ADR-208 |
| [matter-thread-note.md](../matter-thread-note.md) | Study | Agrees | Maps to register S2-62 and A09; placement of the home track is EI33 |
| [lorawan-study.md](../lorawan-study.md) | Study | Agrees, not placed | No register entry for LoRaWAN |
| [subghz-three-way-plan.md](../subghz-three-way-plan.md) | Study | Agrees, not placed | No register entry for sub-GHz radios |
| [tsn-ethercat-lane.md](../tsn-ethercat-lane.md) | Direction | Conflict | Register H06 places EtherCAT with a domain adapter |
| [home-systems-plan.md](../home-systems-plan.md) | Track scoping | Agrees, not placed | Placement is EI33 |
| [home-profile.md](../home-profile.md) | Design assumptions (HM1) | Conflict | §4 places builders, flashers and commissioning helpers in "eBuild subcommands"; EC09 names eFirmware and eBoot as the programming producers with one programming owner |
| [ehub-pro-spec.md](../ehub-pro-spec.md) | Use-case specification | Agrees, not placed | Placement is EI33 |
| [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) | Bring-up contract (SH9) | Conflict | §5.3 item 4 has the hub host re-flash RCP firmware; the design routes installation through Z4 maintenance and EC09 |
| [ehub-pro-voice-split.md](../ehub-pro-voice-split.md) | Scoping (H6) | Conflict | §7 uses "Stage 6 (integrating/shipping)", which collides with end-to-end flow stage 6 (composition) |
| [ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md) | Design note (SH12) | Conflict | Cloud-hosted MCP surface not mapped to zones ([eNet#39](https://github.com/embeddedos-org/eNet/issues/39)) |
| [ehub-pro-closure-eval.md](../ehub-pro-closure-eval.md) | Evaluation (SH11) | Agrees, not placed | Placement is EI33 |
| [ehub-pro-child-nightvision-eval.md](../ehub-pro-child-nightvision-eval.md) | Evaluation (SH13) | Agrees, not placed | Placement is EI33 |
| [ocpp-target-decision.md](../ocpp-target-decision.md) | Decision (EV1) | Conflict | "Stage 6", "Stage 3" journey numbering collides with end-to-end flow stages; placement is EI33 |
| [ev8-afir-decision-ev3-gapmap.md](../ev8-afir-decision-ev3-gapmap.md) | Decision and gap map (EV8, EV3) | Conflict | "Stage 1", "Stage 3", "Stage 6" numbering, as above; placement is EI33 |
| [docs/wiki/](../wiki/Home.md) | Navigation mirror | Superseded | This set supersedes its inventory; the pages describe commit `67c544c` |
| [llms.txt](../../llms.txt), [llms-full.txt](../../llms-full.txt) | Index | Agrees, incomplete | 11 of 20 notes ([eNet#40](https://github.com/embeddedos-org/eNet/issues/40)) |

## How to keep the set current

1. When a change touches scope, the move criteria in [README.md](../../README.md) or a design note listed in [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md), update the affected subsection, the coverage and reconciliation tables above, and the "Last verified against" line.
2. Run `python3 ci/check_docs.py` ([ci/check_docs.py](../../ci/check_docs.py)); it covers this directory because it walks `docs/`.
3. Run markdownlint with the organisation configuration and a Mermaid parse before opening a pull request.
4. When code moves from `eos/net` into this repository, switch from the short variant to the standard set.

## Organisation design

- Package: <https://github.com/embeddedos-org/.github/tree/master/docs/ecosystem>
- End-to-end flow: <https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/end-to-end-flow.md>
- Adoption issue: [embeddedos-org/eNet#37](https://github.com/embeddedos-org/eNet/issues/37)
- Backlog issues: [.github#63](https://github.com/embeddedos-org/.github/issues/63) (EI33, co-owner)

## Gap tracking

The gaps in this set that no existing backlog item covered are tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (one checklist; P1 gaps have their own linked issues). Gaps found in the second pass (2026-12-16, design-flow traceability) are in the "Second pass" section of [eNet#40](https://github.com/embeddedos-org/eNet/issues/40); those whose fix belongs in the organisation design are tracked there by EI36 to EI40 in the [ecosystem backlog](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/backlog/ecosystem-backlog.yaml) or by open decisions OD-13 to OD-16 ([open decisions](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/open-decisions.md)).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| No ADR-207 reference record and no ADR directory | No `decisions/` or `docs/adr/` at d9f8e5d; ADR-207 ratification table lists `decisions/RATIFY-ADR-207.md` (ref) for eNet | [eNet#37](https://github.com/embeddedos-org/eNet/issues/37) |
| Register entries that name eNet at gate G3 have no eNet design note: A12 and G12 (discovery), E08 and S2-60 (telemetry bridge), D07 (streaming), I03 (gateway), and the MCU-to-host link of flow F09 and flow F10 | Traceability table above; a case-insensitive search of `docs/*.md` for `discovery`, `telemetry` and `stream` finds no design section for these | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| Register entries that name eNet at gates G5 and G9 have no eNet design note: A06 VPN, A08 CoAP, H01 and S2-57 CAN adapter, V1038 network comparison | Traceability table above; README scope lists CoAP and CAN/CAN-FD only | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| The catalog cluster "eNet/link/time/discovery" includes time, but register A11 names "eos time/clock service; host time adapter" and no eNet note covers time, clock or lease | component-catalog.md cluster row; capability-register.json A11 | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| The eHub-Pro voice split, OCPP and EV8 notes number journey stages ("Stage 1", "Stage 3", "Stage 6") in a model that collides with the twelve end-to-end flow stages | [ocpp-target-decision.md](../ocpp-target-decision.md) "Seam served"; [ev8-afir-decision-ev3-gapmap.md](../ev8-afir-decision-ev3-gapmap.md) "Seam served"; [ehub-pro-voice-split.md](../ehub-pro-voice-split.md) §7; end-to-end-flow.md stage headings | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| Two notes place firmware programming outside the EC09 owners: [home-profile.md](../home-profile.md) §4 (flashers as "eBuild subcommands") and [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.3 item 4 (hub host re-flashes the RCP) | contract-index.csv EC09 ("one programming owner"); ADR-207 zone Z4 | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| The adoption map's eNet row lists backlog "none", while the same page, the backlog (EI33 `owner_repo`) and [eNet#37](https://github.com/embeddedos-org/eNet/issues/37) list EI33 for eNet | adoption-map.md eNet row and "Repositories without backlog items" paragraph; ecosystem-backlog.yaml EI33 | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
