# eNet: Component design

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

eNet has no software components. Its parts are thirteen subsystems: twelve groups of tracked files (design notes, tooling, workflows, indexes) plus this architecture set. Every subsystem below was listed from `git ls-files` at d9f8e5d. Owners are listed as "eNet maintainers (TBD)" because the repository has no CODEOWNERS file and named owners are open decision OD-7 (backlog item EI33, which eNet co-owns).

## Component table

| # | Name | Path | Responsibility | Owner |
| --- | --- | --- | --- | --- |
| 1 | Repository entry | [README.md](../../README.md), [AGENTS.md](../../AGENTS.md), [LICENSE](../../LICENSE), [.gitignore](../../.gitignore) | Status, scope, move criteria, layout, licence | eNet maintainers (TBD, OD-7) |
| 2 | Workflows and pull-request template | [.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml), [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md) | Run the docs check; call the organisation linked-issue policy | eNet maintainers (TBD) |
| 3 | Docs check | [ci/check_docs.py](../../ci/check_docs.py), [ci/test_check_docs.py](../../ci/test_check_docs.py) | One H1 per document; relative links resolve | eNet maintainers (TBD) |
| 4 | LLM index | [llms.txt](../../llms.txt), [llms-full.txt](../../llms-full.txt) | Index and hand-maintained concatenation for LLM tools | eNet maintainers (TBD) |
| 5 | Wiki mirror | [docs/wiki/](../wiki/Home.md) | Navigation copy; not authoritative | eNet maintainers (TBD) |
| 6 | Architecture set | `docs/architecture/` (this directory) | Organisation architecture record | eNet maintainers (TBD) |
| 7 | Protocol hardening specifications | [dns-hardening.md](../dns-hardening.md), [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) | Numbered requirements and test-vector tables for implementers | eNet maintainers (TBD) |
| 8 | BLE commissioning audit | [ble-commissioning-audit.md](../ble-commissioning-audit.md) | Audit of the eos BLE stack and the H4 port-versus-simulate decision | eNet maintainers (TBD) |
| 9 | MCP device-bridge lane | [device-bridges.md](../device-bridges.md), [mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md), [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) | Bridge catalogue, evaluation, trial plan | eNet maintainers (TBD) |
| 10 | Radio and fieldbus studies | [matter-thread-note.md](../matter-thread-note.md), [lorawan-study.md](../lorawan-study.md), [subghz-three-way-plan.md](../subghz-three-way-plan.md), [tsn-ethercat-lane.md](../tsn-ethercat-lane.md) | Research notes; not roadmap commitments | eNet maintainers (TBD) |
| 11 | Home-systems plan and home profile | [home-systems-plan.md](../home-systems-plan.md), [home-profile.md](../home-profile.md) | Track scoping (eNet#7) and design assumptions (HM1) | eNet maintainers (TBD) |
| 12 | eHub-Pro hub specification set | [ehub-pro-spec.md](../ehub-pro-spec.md), [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md), [ehub-pro-voice-split.md](../ehub-pro-voice-split.md), [ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md), [ehub-pro-closure-eval.md](../ehub-pro-closure-eval.md), [ehub-pro-child-nightvision-eval.md](../ehub-pro-child-nightvision-eval.md) | Hub use-case specification, radio bring-up contract and evaluations | eNet maintainers (TBD) |
| 13 | EV-charging lane | [ocpp-target-decision.md](../ocpp-target-decision.md), [ev8-afir-decision-ev3-gapmap.md](../ev8-afir-decision-ev3-gapmap.md) | Protocol version and scope decisions, charger-side gap map | eNet maintainers (TBD) |

## Public interfaces

eNet exposes no API. Its interfaces are documents and one CLI:

- The docs check CLI `python3 ci/check_docs.py` (subsystem 3) and its module functions `doc_files`, `check_h1`, `check_links`, `main`.
- The DNS vectors 1 to 8 and MQTT vectors `MQTTV-01` to `MQTTV-08`, written to be transcribed into tests (subsystem 7).
- The move criteria for code ([README.md](../../README.md), "When code moves here").
- The hub-radio bring-up contract and its acceptance criteria 1 to 8 (subsystem 12).
- The networking API itself (`eos_net_*`, `eos_mqtt_*`, `eos_http_*`, `eos_mdns_*`) is declared in eos `net/include/eos/net.h`, not here (cross-read at eos 72237db).

## Component diagram

```mermaid
flowchart TB
  subgraph TOOLS["Tooling and indexes"]
    WF[".github/workflows (ci.yml, linked-issue.yml)"]
    CHK["ci/check_docs.py"]
    LLMS["llms.txt and llms-full.txt"]
    WIKI["docs/wiki mirror"]
  end
  subgraph RECORD["Design record (docs/*.md)"]
    HARD["7 Protocol hardening (DNS, MQTT)"]
    BLE["8 BLE commissioning audit"]
    BR["9 MCP device-bridge lane"]
    STUD["10 Radio and fieldbus studies"]
    HOME["11 Home-systems plan and profile"]
    HUB["12 eHub-Pro set"]
    EV["13 EV-charging lane"]
  end
  README["1 README.md (scope, move criteria)"]
  ARCH["6 docs/architecture"]
  WF -- "runs" --> CHK
  CHK -- "H1 and links" --> RECORD
  CHK --> ARCH
  CHK --> WIKI
  LLMS -. "indexes 11 of 20 notes" .-> RECORD
  README --> RECORD
  STUD -- "Matter/Thread prerequisites" --> BLE
  HOME -- "narrows" --> STUD
  HUB -- "pins and contracts" --> HOME
  BR -- "bench broker rules" --> HARD
  HUB -- "commissioning bearer" --> BLE
  EV -. "CSMS transport waits on MQTT lane" .-> HARD
```

## Subsystems

### 1. Repository entry

- Path: [README.md](../../README.md), [AGENTS.md](../../AGENTS.md), [LICENSE](../../LICENSE), [.gitignore](../../.gitignore).
- Responsibility: states that eNet is a design record with no networking code, lists the intended scope (Ethernet, Wi-Fi, BLE, Thread, Zigbee, CAN/CAN-FD; TCP/IP, UDP, DHCP, DNS, MQTT, CoAP, HTTP, WebSocket; eSec/TLS integration; discovery and network configuration) and the four move criteria in "When code moves here".
- Public interface: the README sections "Status", "What eNet covers (scope)", "Where it fits in EoS", "When code moves here", "Build and test"; AGENTS.md "Build / Test / Lint".
- Internal structure: README groups the design notes into five headings (protocol hardening and audits, device bridges, radio and fieldbus studies, home systems and eHub-Pro, EV charging). `.gitignore` ignores `build/`, `dist/`, object and library files, `__pycache__/`, `*.py[cod]`, `.venv/` and `.DS_Store`.
- Dependencies: points to eos `net/`, eos ADR-014 (lwIP, Proposed) and embeddedos-stack `manifests/enet-wifi.yml`.
- Tests: the README is in the docs check's file set (`doc_files` appends the root `README.md`); AGENTS.md is not checked ([AGENTS.md](../../AGENTS.md) says so).

### 2. Workflows and pull-request template

- Path: [.github/workflows/ci.yml](../../.github/workflows/ci.yml), [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml), [.github/PULL_REQUEST_TEMPLATE.md](../../.github/PULL_REQUEST_TEMPLATE.md).
- Responsibility: run the docs check on push and pull request to `master`; grade each pull request's closing-issue link through the organisation policy.
- Public interface: workflow `CI`, job `docs` (name "Docs check"), step "Check docs (one H1 per doc, relative links resolve)"; workflow "Linked issue policy", job `policy` calling `embeddedos-org/.github/.github/workflows/linked-issue-policy.yml` at commit `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3` with input `policy_ref`. The template asks for a "Fixes #" line.
- Internal structure: `linked-issue.yml` sets `concurrency` group `linked-issue-${{ github.event.pull_request.number }}` with `cancel-in-progress: true`.
- Dependencies: `actions/checkout@v4`, `actions/setup-python@v5` with Python `3.13`, runner `ubuntu-latest`; the organisation reusable workflow.
- Tests: none for the workflows themselves; their runs are the evidence.

### 3. Docs check

- Path: [ci/check_docs.py](../../ci/check_docs.py) (128 lines), [ci/test_check_docs.py](../../ci/test_check_docs.py) (61 lines).
- Responsibility: fail the build when a Markdown document under `docs/` or the root README has other than one H1, or when a relative link outside fenced code does not resolve.
- Public interface: CLI `python3 ci/check_docs.py` (exit 0 or 1); functions `doc_files()`, `_outside_fences(lines)`, `check_h1(path, rel)`, `check_links(path, rel)`, `main()`; module constants `REPO_ROOT`, `DOCS_DIR`, `H1_EXEMPT` (`docs/wiki/_Sidebar.md`), `LINK_RE`, `ABS_URL_RE`, `FENCE_RE`.
- Internal structure: see the diagram below. Link resolution order: skip absolute URLs (`ABS_URL_RE`, any `scheme:`) and pure `#` anchors; strip the fragment; resolve `/`-prefixed links from `REPO_ROOT`, others from the linking file's directory; if no file exists and the target has no extension, try `<target>.md` (wiki convention).
- Dependencies: Python standard library only (`os`, `re`, `sys`).
- Tests: `RootRelativeLinkTest` with five cases (root-relative link to an existing file, into a subfolder with an anchor, extensionless wiki link, missing file fails, plain relative link resolves from the file). Run by hand only; CI does not run them (README "Build and test"). This pass ran both commands in the worktree: `OK: 35 docs checked, one H1 each, all relative links resolve` and `Ran 5 tests ... OK` (35 includes the eight files of this set).

```mermaid
flowchart LR
  MAIN["main()"] --> DF["doc_files(): os.walk docs/ sorted, plus README.md"]
  DF --> EMPTY{"no files?"}
  EMPTY -- "yes" --> F1["stderr FAIL, return 1"]
  EMPTY -- "no" --> EACH["for each file: rel = relpath"]
  EACH --> H1["check_h1: count lines starting '# ' outside fences"]
  EACH --> LNK["check_links: LINK_RE matches outside fences"]
  H1 --> FENCE["_outside_fences: tracks backtick or tilde fence marker"]
  LNK --> FENCE
  LNK --> RES{"absolute URL or #anchor?"}
  RES -- "yes" --> SKIP["skip"]
  RES -- "no" --> ROOT{"starts with / ?"}
  ROOT -- "yes" --> FROMROOT["join REPO_ROOT"]
  ROOT -- "no" --> FROMFILE["join file directory"]
  FROMROOT --> EXIST{"file exists, or extensionless + .md exists?"}
  FROMFILE --> EXIST
  EXIST -- "no" --> ERR["error: dangling relative link"]
  H1 --> SUM{"errors?"}
  ERR --> SUM
  SUM -- "yes" --> F2["print FAIL list, return 1"]
  SUM -- "no" --> OK["print OK, return 0"]
```

### 4. LLM index

- Path: [llms.txt](../../llms.txt) (32 lines), [llms-full.txt](../../llms-full.txt) (1134 lines).
- Responsibility: an index of design notes for LLM tools and a concatenation of the same notes.
- Public interface: the `## Docs` list in `llms.txt` (11 entries) and the `Sources, in order` list in `llms-full.txt`.
- Internal structure: `llms-full.txt` separates sources with `# === docs/<file>.md ===` headings; AGENTS.md requires it to be updated in the same commit as a listed source.
- Dependencies: none; maintained by hand.
- Tests: none; the docs check does not read `llms*.txt` (AGENTS.md "Build / Test / Lint"). The 11-of-20 coverage is tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40).

### 5. Wiki mirror

- Path: [docs/wiki/Home.md](../wiki/Home.md), [Getting-Started.md](../wiki/Getting-Started.md), [Development.md](../wiki/Development.md), [Security.md](../wiki/Security.md), [FAQ.md](../wiki/FAQ.md), `docs/wiki/_Sidebar.md`.
- Responsibility: navigation copy of the GitHub wiki; each page says the source tree is authoritative.
- Public interface: wiki-style extensionless links (a link target `Home` with no `.md`), which `check_links` resolves to `<page>.md`.
- Internal structure: every page records an inspected source commit `67c544ccdf5e` (the repository's initial commit, 2026-08-29); [Development.md](../wiki/Development.md) reports "0 test-related paths among 3 files", which predates `ci/`.
- Dependencies: none.
- Tests: in the docs check's file set; `_Sidebar.md` is exempt from the H1 rule.

### 6. Architecture set

- Path: `docs/architecture/` (eight files).
- Responsibility: the organisation architecture record for eNet (template short variant, deepened to subsystem level in this pass).
- Public interface: the eight files and the README tables (coverage, traceability, reconciliation).
- Internal structure: one file per template section set; each file ends with a Gaps table.
- Dependencies: the organisation design package in `embeddedos-org/.github` `docs/ecosystem/`.
- Tests: the docs check covers this directory because `doc_files` walks `docs/`; markdownlint and the Mermaid parse were run by hand for this pass (not in CI).

### 7. Protocol hardening specifications

- Path: [dns-hardening.md](../dns-hardening.md) (59 lines), [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) (86 lines).
- Responsibility: the requirements that the DNS resolver in `eos/net` and any MQTT broker-like component in the organisation are built and reviewed against. [architecture.md §5.2](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#52-communication-matrix-and-safe-authority) names `mqtt-broker-hardening.md` as the source of broker requirements.
- Public interface: DNS requirements 1 to 5 and vectors 1 to 8 (vector 1 is the control query; "resolver alive" means a following control query resolves). MQTT requirements 1 to 6 (authentication before session, per-topic authorization, retained publish authorized as a publish, bounded CONNECT handling, fail-closed parsing, last will within the client's own grant) and vectors `MQTTV-01` to `MQTTV-08`.
- Internal structure: each note is "Scope or Status, Requirements, Test vectors, Adoption or Relationship". The MQTT note's "Adoption" section asks the next implementer to name tests after the vector IDs and record results against the note.
- Dependencies: consumed by eos (`net/`, DNS resolver; MQTT client codec) and any broker owner; the MQTT note references the DNS note for its fail-closed rule.
- Tests: none in eNet. Whether eos has adopted the vectors is not verified in this repository.

### 8. BLE commissioning audit

- Path: [ble-commissioning-audit.md](../ble-commissioning-audit.md) (149 lines).
- Responsibility: decision record for growth item SH1: whether the eos BLE stack can carry Matter commissioning, and whether the EoSim H4 simulation should wait for it.
- Public interface: the one-sentence decision ("SIMULATE"), findings 1 to 6, the port-versus-simulate table, "What H4 needs next" and "Verification limits".
- Internal structure: decision, scope, findings each with a cited eos path (for example `hal/include/eos/hal_extended.h`), consequence, decision table, next steps, limits, references.
- Dependencies: reads eos (`hal/`, `examples/ble-sensor/`) and EoSim; feeds [matter-thread-note.md](../matter-thread-note.md) prerequisite 1 and the eHub-Pro set (spec §5, bring-up §6).
- Tests: none (audit only).

### 9. MCP device-bridge lane

- Path: [device-bridges.md](../device-bridges.md) (38 lines), [mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md) (77 lines), [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) (141 lines).
- Responsibility: catalogue five bridges (mcp2serial, mcp2mqtt and mcp2tcp, modbus-mcp, embedded-debugger-mcp, xds110_mcp_server), evaluate three of them, and plan two trials. The plan "adopts nothing"; adoption needs a trial report in this directory.
- Public interface: the provenance checklist (pinned source, reproducible build, endpoint ownership, credential isolation, read/write separation); the "broker rule" (the bridge holds credentials, the agent never does); trial success criteria 1 to 5, including the five refused unauthenticated shapes in criterion 4; the exit decision adopt / defer / reject.
- Internal structure: catalogue, then evaluation (trial order mcp2mqtt, modbus-mcp read-first, mcp2tcp last), then trial plan with a dated feasibility probe (2026-10-22) recording that the trial is "deferred by environment, not by evidence about the bridge".
- Dependencies: eSec `docs/mcp-hostile-protocol-hardening.md` (cited posture), EoSim (simulated device), [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) (bench broker), [tsn-ethercat-lane.md](../tsn-ethercat-lane.md) (modbus-mcp fit).
- Tests: none; no trial report exists at d9f8e5d (`ls docs/` shows no report file).

```mermaid
flowchart LR
  AG["Agent (MCP client)"] --> GW["Organisation MCP gateway"]
  GW --> B1["mcp2mqtt (trial 1)"]
  GW --> B2["modbus-mcp (read-first, own plan later)"]
  GW --> B3["mcp2tcp (trial 2, bench-only)"]
  B1 --> BRK["Bench broker at mqtt-broker-hardening.md"]
  BRK --> SIM["EoSim simulated device"]
  B3 --> STUB["Stub endpoint with documented framing"]
  STORE["Bridge credential store"] -. "credentials at call time" .-> B1
  STORE -.-> B3
  B1 --> REP{"Trial report: adopt, defer or reject"}
  B3 --> REP
```

The diagram is the plan's target shape, not running infrastructure.

### 10. Radio and fieldbus studies

- Path: [matter-thread-note.md](../matter-thread-note.md) (98 lines), [lorawan-study.md](../lorawan-study.md) (69 lines), [subghz-three-way-plan.md](../subghz-three-way-plan.md) (37 lines), [tsn-ethercat-lane.md](../tsn-ethercat-lane.md) (79 lines).
- Responsibility: research positions. The Matter/Thread note lists five commissioning prerequisites (BLE bearer, OpenThread port, border router, DAC with eSec, On/Off and LevelControl first) and pins Thread 1.4 and Matter 1.6.1 as targets. The LoRaWAN study proposes a native LoRaWAN 1.0.x Class A backend in `eos/net` following the Zephyr 4.5 pattern, EU868 first. The sub-GHz plan frames Wi-Fi HaLow, Thread Sub-GHz and Zigbee "Suzi" coexistence work. The TSN/EtherCAT note scopes a TSN endpoint (802.1AS, 802.1Qbv) and an EtherCAT master on FRDM-IMXRT1186, with the switch side out of scope.
- Public interface: the prerequisite lists, version pins, "What eNet would need" lists and lane-scope tables.
- Internal structure: each is a stand-alone note with a status line; the Matter/Thread note carries the SH1 audit outcome inline.
- Dependencies: EoSim board definitions (`eosim/platforms/nxp-frdm-imxrt1186/platform.yml`, `eosim/platforms/bluemag-pi/platform.yml`, cited by the TSN note), eSec (key storage), eos `net/`.
- Tests: none.

### 11. Home-systems plan and home profile

- Path: [home-systems-plan.md](../home-systems-plan.md) (201 lines), [home-profile.md](../home-profile.md) (196 lines).
- Responsibility: the plan scopes the home-systems track for tracker [eNet#7](https://github.com/embeddedos-org/eNet/issues/7): protocol and platform inventory, a Matter-first sequence, decision inputs (Alexa's two surfaces, Zigbee, Z-Wave), sub-GHz coexistence, neighbouring repositories, a modular-adoption check and a first slice. The profile (HM1) records five design assumptions: one multipan 802.15.4 radio for Thread and Zigbee with separate key domains; target the controller-implemented Matter subset; closures as a controller surface only; builder and host tooling inside the trust boundary; a per-ecosystem claim-subset rule; plus an UNVERIFIED register.
- Public interface: plan §2 sequence steps, §5 neighbour roles (EoSim, eSec, eVera, eos) and §7 slices; profile §1 to §5 rules.
- Internal structure: numbered sections; the profile cross-references the eHub-Pro spec and bring-up contract.
- Dependencies: EoSim, eSec, eVera, eos `net/`; the profile §4 names "eBuild subcommands" as the home of builders and flashers (see reconciliation in [README.md](README.md#repository-local-adrs-and-design-documents)).
- Tests: none.

### 12. eHub-Pro hub specification set

- Path: [ehub-pro-spec.md](../ehub-pro-spec.md) (275 lines), [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) (454 lines), [ehub-pro-voice-split.md](../ehub-pro-voice-split.md) (161 lines), [ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md) (100 lines), [ehub-pro-closure-eval.md](../ehub-pro-closure-eval.md) (198 lines), [ehub-pro-child-nightvision-eval.md](../ehub-pro-child-nightvision-eval.md) (292 lines).
- Responsibility: the eHub-Pro use case "household Matter controller + Thread border router + Zigbee bridge". The spec fixes roles, protocol targets (Matter 1.6.1, Thread 1.4), the commissioning sequence (PASE, attestation, NOC, CASE; BLE bearer first), the cloud and self-check chain, a completed gap map (§8, status key OPEN / BLOCKED / UNKNOWN / PARTIAL), pinned cluster IDs (§8.1: On/Off 0x0006, Level Control 0x0008, Thermostat 0x0201) and the ESP32-C6 radio pin (§8.2). The bring-up contract fixes the RCP split (ESP32-C6 running OpenThread RCP firmware; i.MX 8M Mini host running the Thread stack, otbr-agent and the Matter controller) over Spinel.
- Public interface: spec §10 and bring-up §12 "Must NOT be claimed" checklists; bring-up §3 version pins, §5 protocol and wiring (Spinel over HDLC on UART at 460800 baud with CTS/RTS, fallback 230400; SPI preferred for latency; RESET and BOOT lines for RCP update), §8 failure table, §9 acceptance criteria 1 to 8; agent-surface five-tool set (`list_devices`, `list_groups`, `set_params`, `list_schedules`, `set_schedule`); closure and night-vision candidate rows (Closure Controller 0x023E; Camera 0x0142; Video Doorbell 0x0143; On/Off Plug-in Unit 0x010A presentation).
- Internal structure: the spec is the parent; the bring-up contract implements spec §8.2; voice split implements spec §9 (owner of the voice surface: eVera); agent surface, closure and night-vision evaluations add candidate rows to spec §8.
- Dependencies: ePhysicalAI-PCB-Hardware-Designs product datasheet (hardware facts), EoSim H4 (`commission_device`, `mesh_map`, `commission_timeout` scenarios, cited by the spec), eSec CY1 (DAC provisioning), eos (`net/` MQTT slice 3, BLE backend), eVera, eApps (hub app queue item); upstream OpenThread, esp-thread-br, ESP-IDF.
- Tests: none in eNet. The bring-up contract states that until criterion 5 runs on hardware the status is "brought up in sim, hardware bring-up pending".

```mermaid
flowchart TB
  SPEC["ehub-pro-spec.md (roles, targets, gap map 8)"]
  BRING["ehub-pro-c6-radio-bringup.md (SH9 RCP split)"]
  VOICE["ehub-pro-voice-split.md (H6)"]
  AGENT["ehub-pro-agent-surface.md (SH12)"]
  CLOS["ehub-pro-closure-eval.md (SH11)"]
  NV["ehub-pro-child-nightvision-eval.md (SH13)"]
  AUD["ble-commissioning-audit.md (SH1)"]
  SPEC -- "8.2 platform pin" --> BRING
  SPEC -- "9 voice pointer" --> VOICE
  AGENT -. "candidate surface" .-> SPEC
  CLOS -. "candidate row 0x023E" .-> SPEC
  NV -. "candidate rows 0x0142, 0x0143" .-> SPEC
  AUD -- "BLE bearer blocked; simulate" --> SPEC
  subgraph TARGET["Target hub shape (bring-up contract 2)"]
    HOST["i.MX 8M Mini Linux: OpenThread stack, otbr-agent, Matter controller"]
    RCP["ESP32-C6: OpenThread RCP firmware, 802.15.4 only"]
    HOST -- "Spinel over HDLC/UART or SPI" --> RCP
  end
  BRING --> TARGET
```

### 13. EV-charging lane

- Path: [ocpp-target-decision.md](../ocpp-target-decision.md) (136 lines), [ev8-afir-decision-ev3-gapmap.md](../ev8-afir-decision-ev3-gapmap.md) (197 lines).
- Responsibility: EV1 decides OCPP 2.0.1 as the floor, OCPP 2.1 as the forward target and OCPP 1.6 excluded; it separates OCPP (charger to CSMS), OCPI (roaming) and ISO 15118 (vehicle link). EV8 puts the ISO 15118-20 vehicle link out of scope for the depot demonstrator and maps the charger side as three separately gated pieces (power stage, EVSE controller, CSMS surface).
- Public interface: the decision bullets, boundary statement, sequencing EV1, EV2, EV3, then charger code, the EV8 reopen triggers (§1.3) and the non-claims boxes.
- Internal structure: EV8 consumes EV1 §4 and §5 and does not revise the version decision.
- Dependencies: the eBMS-100A datasheet in the hardware repository (cited under its former name eCAD-Hardware-Products), eos `products/ev.h` (named as a profile header only), eos MQTT slice 3 for the CSMS transport (eos#268, open per EV8 §0).
- Tests: none.

## Extension points

- New design notes go under `docs/` with exactly one H1 and resolvable relative links, enforced by [ci/check_docs.py](../../ci/check_docs.py).
- [AGENTS.md](../../AGENTS.md) asks that `llms-full.txt` is updated in the same commit as a source doc it lists.
- A bridge enters the lane only through a trial report in `docs/` ([mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md), "Exit decision").
- Code is not an extension point until the README move criteria are met.

## Current state

The table and subsections cover every tracked path at d9f8e5d (`git ls-tree -r d9f8e5d` lists 37 files: 20 design notes, 6 wiki pages, 2 CI scripts, 3 `.github` files and 6 root files; the 8 files of this set are added on the documentation branch). No subsystem holds code beyond the docs check. Version and status statements inside the notes are design targets; each note carries its own non-claims list where it pins a version.

## Target state (v10.2.1)

- Each networking role records its current home (`eos/net`) and target owner (eNet design) in the ADR-207 reference record (ADR-207 decision 3 and ratification table).
- The MCP bridge and agent-surface notes align with Z3 admission (EI14), ADR-207 decision 2 and ADR-205 decision 9.
- Each register entry the v10.2.1 register assigns to eNet has a design note or a recorded deferral (see [README.md](README.md#design-flow-traceability)).
- Named owners per open decision OD-7 (EI33).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The MCP device-bridge and agent-surface notes predate v10.2.1 and do not reference ADR-207 trust zones, EI14 Z3 admission or ADR-205 decision 9 | A search of `docs/*.md` (outside this directory) for `ADR-20`, `Z0` to `Z6` and `EI1` returns no match at d9f8e5d; [device-bridges.md](../device-bridges.md) bridge table | [eNet#39](https://github.com/embeddedos-org/eNet/issues/39) |
| The design places MCP adapters with eFlow and eSyncBridge-Agents (register AO07) and the Agent/MCP catalog cluster with eVera and eFlow, while eNet homes an MCP device-bridge lane; the design does not say who owns protocol bridges behind MCP | [device-bridges.md](../device-bridges.md) "The bridges"; capability-register.json AO07; component-catalog.md "Agent/MCP" row | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| eNet's radio and fieldbus studies have no home in the design: the register has no LoRaWAN or sub-GHz entry, and places EtherCAT (H06) and Modbus (H03) with domain adapters | [lorawan-study.md](../lorawan-study.md), [subghz-three-way-plan.md](../subghz-three-way-plan.md), [tsn-ethercat-lane.md](../tsn-ethercat-lane.md) "Lane scope"; capability-register.json H03, H06 | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| `llms.txt` indexes 11 of the 20 design notes | [llms.txt](../../llms.txt) "Docs" list | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| The wiki mirror describes the initial commit `67c544c` and reports no tests and three files | [docs/wiki/Development.md](../wiki/Development.md) "Verification baseline"; `ci/test_check_docs.py` exists at d9f8e5d | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| No CODEOWNERS file; component owners are not named | No `CODEOWNERS` in the root, `docs/` or `.github/` | EI33 ([.github#63](https://github.com/embeddedos-org/.github/issues/63)), open decision OD-7 |
