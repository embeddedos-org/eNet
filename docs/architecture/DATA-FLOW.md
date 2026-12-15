# eNet: Data flow

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

eNet moves no runtime data. The data that flows through this repository is design information: requirements and test vectors flow out to implementers, and facts from standards, hardware datasheets and other repositories flow in. Runtime data that the design associates with eNet (EC10 envelopes over MQTT) is produced and consumed by `eos/net` and gateway units, not by code here.

## Data objects and formats

| Object | Format | Where | Cross-repository contract |
| --- | --- | --- | --- |
| Hardening requirements and test vectors | Markdown tables; MQTT vectors are `MQTTV-01` to `MQTTV-08`, DNS vectors are numbered 1 to 8 and called `DNSV-*` in the MQTT note | [dns-hardening.md](../dns-hardening.md), [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) | None (not an EC contract) |
| Design notes, studies, decisions | Markdown | `docs/*.md` | None |
| LLM docs bundle | Plain text concatenation | [llms-full.txt](../../llms-full.txt) | None |
| Observation, request and result envelopes (runtime, target) | Typed runtime envelopes; framing bound to eIPC `protocol/*.go` (interim) | `eos/net` and gateway units, not this repository | EC10 (eNet listed as consumer) |
| Status and error (runtime, target) | Application statuses and errors | `eos/net`, not this repository | EC17 (eNet not listed) |
| Component manifest for Wi-Fi | YAML (`components.embeddedos.org/v1`) | embeddedos-stack `manifests/enet-wifi.yml` | Component manifest schema in embeddedos-stack |

## Flow diagram

```mermaid
flowchart LR
  STD["Standards and first-party vendor docs"] --> NOTES["eNet docs/*.md"]
  HWF["ePhysicalAI-PCB-Hardware-Designs datasheets"] --> NOTES
  NOTES -- "DNSV and MQTTV vectors" --> IMPL["eos/net and broker-like components"]
  NOTES -- "bring-up contract" --> HUB["eHub-Pro hub radio work"]
  NOTES --> LLMS["llms-full.txt (hand-maintained)"]
  IMPL -- "EC10 over MQTT 3.1.1 (target)" --> GWU["Gateway units (EI19, target)"]
  IMPL -. "vector results (target, store undefined)" .-> EVID["Evidence record (ADR-208, EI18)"]
```

## Persistence

All persistent data is Markdown, YAML, Python and text files in Git. Nothing is generated at build time; `llms-full.txt` is maintained by hand ([AGENTS.md](../../AGENTS.md)).

## Provenance and evidence records produced

eNet produces no ADR-205 signed artefacts and no ADR-208 evidence receipts. The design notes record their own sources inline (for example the first-party URLs and dates in [home-profile.md](../home-profile.md)). The only automated result is the docs-check exit status in [.github/workflows/ci.yml](../../.github/workflows/ci.yml), which is not retained as a receipt.

## Current state

- Requirements flow out as Markdown; [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) "Adoption" asks whoever next touches a broker-like component to implement the vectors as tests named after their IDs and to record the result against the note.
- No eNet document records the MQTT topic namespace or the EC10 envelope mapping: a search of the design notes (`docs/*.md` and `docs/wiki/`, outside this directory) for `eos/v1` and `EC10` returns no match at d9f8e5d.

## Target state (v10.2.1)

- MQTT topics follow the proposed shape `eos/v1/{site}/{device}/{class}` (state, telemetry, events, requests, results, health, desired); expiry and correlation travel in the EC10 envelope because devices speak MQTT 3.1.1; broker acknowledgement is not command completion ([architecture.md §5.2](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#52-communication-matrix-and-safe-authority); ADR-207 decision 6).
- Results from test vectors adopted by implementers are recorded as typed evidence for the exact target and artefact (ADR-208), in an evidence store named per EI18.
- The contract index stays in `.github` `docs/ecosystem/contracts/` until OD-4 names a permanent home (EC10 row).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The eNet design record does not capture the MQTT topic namespace, the EC10 envelope mapping onto MQTT 3.1.1 (expiry, correlation) or the result semantics that architecture.md §5.2 assigns to the MQTT lane | No match for `eos/v1` or `EC10` in the design notes outside `docs/architecture/`; architecture.md §5.2 "MQTT" paragraph | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| The contract index lists eNet as an EC10 consumer and architecture.md §2 calls eNet "Networking design record and contracts", but eNet holds no code and produces no EC contract; which repository actually consumes EC10 on the device path (`eos/net`) and what eNet owns for EC10 is not stated | contract-index.csv row EC10; architecture.md §2 eNet row; [README.md](../../README.md) "Status" | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (related: EI02, [embeddedos-stack#67](https://github.com/embeddedos-org/embeddedos-stack/issues/67)) |
| The hardening notes ask implementers to record vector results against the note, but the design does not say whether those results are ADR-208 receipts or which evidence store holds them | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) "Adoption"; ADR-208 decisions 2 and 7 | EI18 ([.github#58](https://github.com/embeddedos-org/.github/issues/58)), which names the evidence store |
