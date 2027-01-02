# eNet: Data flow

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

eNet moves no runtime data. The data that flows through this repository is design information: requirements, test vectors, pinned identifiers and decisions flow out to implementers, and facts from standards, hardware datasheets and other repositories flow in. Runtime data that the design associates with eNet (EC10 envelopes over MQTT) is produced and consumed by `eos/net` and gateway units, not by code here. This file lists the formats the notes define, the flow-matrix rows eNet takes part in, and where everything is stored.

## Data objects and formats

| Object | Format | Defined in | Consumer | Cross-repository contract |
| --- | --- | --- | --- | --- |
| DNS resolver requirements and vectors | Markdown: requirements 1 to 5; vector table with columns `#`, `Input`, `Expected behaviour`, rows 1 to 8 (row 1 is the control query); called `DNSV-*` in the MQTT note | [dns-hardening.md](../dns-hardening.md) | eos `net/` resolver | None (not in the contract index) |
| MQTT broker requirements and vectors | Markdown: requirements 1 to 6; vector table with columns `#`, `Vector`, `Input shape`, `Expected broker behaviour`, IDs `MQTTV-01` to `MQTTV-08`; tests to be named after the IDs | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) | Any broker-like component; named by architecture.md §5.2 | None (not in the contract index) |
| MQTT topic shape in examples | Grant prefixes of the form `fleet/device-a/#` in vectors `MQTTV-03` to `MQTTV-05` | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) | Test authors | The design's proposed shape is `eos/v1/{site}/{device}/{class}` (architecture.md §5.2); not recorded in eNet ([eNet#38](https://github.com/embeddedos-org/eNet/issues/38)) |
| Hub-radio wire contract (target) | Spinel frames HDLC-encoded over UART at 460800 baud with CTS/RTS (fallback 230400), or Spinel over SPI; RESET and BOOT lines for RCP update | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5 | Hub host and hardware integration | None (not in the contract index) |
| Thread network dataset (target) | Network key, PAN ID, channel, mesh-local prefix; generated per hub, never the example default; stored with the hub credential store | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.3 item 3 | Hub host | None |
| Matter identifiers pinned or proposed | Cluster and device-type IDs: On/Off 0x0006, Level Control 0x0008, Thermostat 0x0201 (pinned, spec §8.1); Closure Controller 0x023E, Camera 0x0142, Video Doorbell 0x0143 (candidate rows); On/Off Plug-in Unit 0x010A (presentation) | [ehub-pro-spec.md](../ehub-pro-spec.md) §8.1, [ehub-pro-closure-eval.md](../ehub-pro-closure-eval.md) §4, [ehub-pro-child-nightvision-eval.md](../ehub-pro-child-nightvision-eval.md) §4 | Future controller implementation | None |
| Gap-map rows | Markdown table `Area`, `Has today (evidence)`, `Missing`, `Owner repo`, `Status` with status key OPEN, BLOCKED, UNKNOWN, PARTIAL | [ehub-pro-spec.md](../ehub-pro-spec.md) §8 | Track planning | None |
| Agent tool set (target) | Five MCP tools: `list_devices`, `list_groups`, `set_params`, `list_schedules`, `set_schedule`; per-user permissions | [ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md) | Future hub MCP server | EC14 would apply if adopted (not stated in the note) |
| Bridge provenance record (target) | Five written answers per candidate (pinned source, reproducible build, endpoint ownership, credential isolation, read/write separation); trial report with adopt / defer / reject | [mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md), [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) | Bridge lane | None |
| Design notes, studies, decisions | Markdown with a status line and, where versions are pinned, a non-claims list | `docs/*.md` | Readers and implementers | None |
| LLM docs bundle | Plain text; sources separated by `# === docs/<file>.md ===` headings | [llms-full.txt](../../llms-full.txt) | LLM tools | None |
| Docs-check result | Text on standard output (`OK: N docs checked, ...` or `FAIL: docs check found N problem(s):` with one line per problem) and exit code | [ci/check_docs.py](../../ci/check_docs.py) `main` | CI log | None |
| Observation, request and result envelopes (runtime, target) | Typed runtime envelopes; framing bound to eIPC `protocol/*.go` (interim) | `eos/net` and gateway units, not this repository | Gateway units | EC10 (eNet listed as consumer) |
| Status and error; time and counter (runtime, target) | Application statuses and errors; timestamp, epoch, monotonic counter | `eos/net`, not this repository | Gateway units | EC17, EC18 (eNet not listed) |
| Component manifest for Wi-Fi | YAML (`components.embeddedos.org/v1`) | embeddedos-stack `manifests/enet-wifi.yml` | Composer | EC07 schema in embeddedos-stack |

## Flow diagram

```mermaid
flowchart LR
  STD["Standards and first-party vendor docs"] --> NOTES["eNet docs/*.md"]
  HWF["ePhysicalAI-PCB-Hardware-Designs datasheets"] --> NOTES
  EOSR["eos tree reads (hal/, net/, examples/)"] --> NOTES
  SIMR["EoSim H4 scenarios"] --> NOTES
  NOTES -- "DNSV and MQTTV vectors" --> IMPL["eos/net and broker-like components"]
  NOTES -- "Spinel bring-up contract, dataset rules" --> HUB["eHub-Pro hub work (target)"]
  NOTES -- "candidate Matter rows" --> HUB
  NOTES --> LLMS["llms-full.txt (hand-maintained)"]
  IMPL -- "flow F05: EC10 over MQTT 3.1.1 (target)" --> BRK["Gateway broker Z2 (target)"]
  IMPL -. "vector results (target, store undefined)" .-> EVID["Evidence record (ADR-208, EI18)"]
```

## Flow-matrix rows

The rows of the [flow matrix](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/baseline/flow-matrix.csv) in which eNet's design responsibility appears. "Carry" means eNet's notes specify requirements for the transport; eNet runs nothing.

| Flow | Source to destination | Transport | Required authority or constraint | Negative acceptance | eNet part | eNet evidence |
| --- | --- | --- | --- | --- | --- | --- |
| flow F05 | Z0 device publisher to Z2 broker/eventd | authenticated device link/MQTT | ACL, schema, epoch, freshness | broker loss, duplicate, malformed event | Carry (requirements) | ACL: MQTT requirement 2 and `MQTTV-03`, `MQTTV-04`; malformed: requirement 5 and `MQTTV-07`; schema, epoch, freshness, broker loss and duplicate: no eNet requirement or vector |
| flow F09 | Z2 deviced to Z0 controller ingress | qualified board link | receiver auth, epoch, lease, expected mode/limits | wrong sender/epoch, replay, stale, out of bounds | Design home of the MCU-to-host link by reading (architecture.md §5.2 "MCU <-> host" row: "MQTT or CAN adapter"; ADR-207 decision 3); the design does not name eNet | No eNet note |
| flow F10 | Z0 controller to Z2 deviced | qualified board link | request ID, epoch, actual status/feedback | unknown after reboot, reconcile actual state | As flow F09 | No eNet note |
| flow F13 | Z3 agent/MCP adapter to Z2 workflowd | typed restricted tool API | task, tool schema, budgets and caller identity | injection, undeclared tool, cancel/restart | Overlap: the bridge lane | Bridge notes route agents to devices through bridges, not proposals to workflowd ([eNet#39](https://github.com/embeddedos-org/eNet/issues/39)) |
| flow F23 | Z2 site exporter to Z6 fleet | allowlisted bridge | redacted approved summaries, bounded queues | WAN outage and tenant leakage | Register E08 names "eNet bridge" | No eNet note |
| flow F34 | MQTT any topic to Z0 raw actuation | none (forbidden) | DENY without authenticated ingress checks | broker ACK/retained command not permission | Must deny (required control) | MQTT requirements 2 and 3 (per-topic authorization; retained publish authorized as a publish); no vector states that a broker acknowledgement or retained message is not permission |

The other forbidden flows are listed with their required controls in [SECURITY-ARCHITECTURE.md](SECURITY-ARCHITECTURE.md#forbidden-flows-f28-to-f34-as-required-controls).

## Persistence

All persistent data is Markdown, YAML, Python and text files in Git. Nothing is generated at build time; `llms-full.txt` is maintained by hand ([AGENTS.md](../../AGENTS.md)). The notes name stores that belong to the target hub, not to this repository: the hub credential store holds the Thread dataset ([ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5.3), and the host image carries a known-good RCP image (§8).

## Provenance and evidence records produced

eNet produces no ADR-205 signed artefacts and no ADR-208 evidence receipts. The notes record their own sources inline, with first-party versus secondary labels and read dates (for example [home-profile.md](../home-profile.md) "UNVERIFIED register for this note", [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §11 "Sources and unverified list"). The only automated result is the docs-check exit status in [.github/workflows/ci.yml](../../.github/workflows/ci.yml), which is not retained as a receipt.

## Current state

- Requirements flow out as Markdown; [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) "Adoption" asks whoever next touches a broker-like component to implement the vectors as tests named after their IDs and to record the result against the note. No result is recorded in eNet at d9f8e5d.
- No eNet document records the MQTT topic namespace or the EC10 envelope mapping: a search of the design notes (`docs/*.md` and `docs/wiki/`, outside this directory) for `eos/v1` and `EC10` returns no match at d9f8e5d.

## Target state (v10.2.1)

- MQTT topics follow the proposed shape `eos/v1/{site}/{device}/{class}` (state, telemetry, events, requests, results, health, desired); expiry and correlation travel in the EC10 envelope because devices speak MQTT 3.1.1; broker acknowledgement is not command completion; no retained one-time command ([architecture.md §5.2](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#52-communication-matrix-and-safe-authority); ADR-207 decision 6).
- Each flow-matrix row above has an eNet requirement and a vector for its negative acceptance (template rule 8).
- Results from test vectors adopted by implementers are recorded as typed evidence for the exact target and artefact (ADR-208), in an evidence store named per EI18.
- The contract index stays in `.github` `docs/ecosystem/contracts/` until OD-4 names a permanent home (EC10 row).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The eNet design record does not capture the MQTT topic namespace, the EC10 envelope mapping onto MQTT 3.1.1 or the result semantics of architecture.md §5.2 | No match for `eos/v1` or `EC10` in the design notes outside `docs/architecture/` | [eNet#38](https://github.com/embeddedos-org/eNet/issues/38) |
| The contract index lists eNet as an EC10 consumer, but eNet holds no code and what it owns for EC10 is not stated | contract-index.csv row EC10; architecture.md §2 eNet row | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (related: EI29) |
| The MQTT vectors do not trace to the flow-matrix negative acceptance of flow F05 (broker loss, duplicate event) and flow F34 (a broker acknowledgement or retained message is not permission) | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) "Test vectors"; flow-matrix.csv rows F05 and F34 | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (related: [eNet#38](https://github.com/embeddedos-org/eNet/issues/38) covers broker acknowledgement as not command completion, not broker loss, duplicate events or retained commands) |
| eNet publishes cross-repository interfaces that the contract index does not list: the DNS and MQTT vector sets and the hub-radio Spinel bring-up contract | [dns-hardening.md](../dns-hardening.md), [mqtt-broker-hardening.md](../mqtt-broker-hardening.md), [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §5; contract-index.csv has no such row | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (related: EI29) |
| The hardening notes ask implementers to record vector results against the note, but the design does not say whether those results are ADR-208 receipts or which evidence store holds them | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) "Adoption"; ADR-208 decisions 2 and 7 | EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)) |
