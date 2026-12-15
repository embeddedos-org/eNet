# eNet: Component design

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

eNet has no software components. Its "components" are groups of design documents plus the docs-check tooling. Owners are listed as "eNet maintainers (TBD)" because the repository has no CODEOWNERS file and named owners are open decision OD-7.

## Component table

| Name | Path | Responsibility | Owner |
| --- | --- | --- | --- |
| Repository entry and scope | [README.md](../../README.md), [AGENTS.md](../../AGENTS.md) | Status, scope, move criteria ("When code moves here"), layout | eNet maintainers (TBD, OD-7) |
| Protocol hardening specs | [dns-hardening.md](../dns-hardening.md), [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) | Numbered requirements and test-vector tables (`MQTTV-01` to `MQTTV-08`; DNS vectors 1 to 8) for implementers in `eos/net` and any broker-like component | eNet maintainers (TBD) |
| Commissioning audit | [ble-commissioning-audit.md](../ble-commissioning-audit.md) | Decision record on the BLE commissioning bearer (decision: simulate, H4) | eNet maintainers (TBD) |
| Device bridges (MCP) | [device-bridges.md](../device-bridges.md), [mcp-bridge-evaluation.md](../mcp-bridge-evaluation.md), [mcp-bridge-trial-plan.md](../mcp-bridge-trial-plan.md) | Bridge lane description, evaluation and trial plan; adopts nothing until a trial report says so | eNet maintainers (TBD) |
| Radio and fieldbus studies | [lorawan-study.md](../lorawan-study.md), [matter-thread-note.md](../matter-thread-note.md), [subghz-three-way-plan.md](../subghz-three-way-plan.md), [tsn-ethercat-lane.md](../tsn-ethercat-lane.md) | Research notes; not roadmap commitments | eNet maintainers (TBD) |
| Home systems and eHub-Pro | [home-systems-plan.md](../home-systems-plan.md), [home-profile.md](../home-profile.md), [ehub-pro-spec.md](../ehub-pro-spec.md), [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md), [ehub-pro-voice-split.md](../ehub-pro-voice-split.md), [ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md), [ehub-pro-closure-eval.md](../ehub-pro-closure-eval.md), [ehub-pro-child-nightvision-eval.md](../ehub-pro-child-nightvision-eval.md) | Home-systems track (tracker eNet#7): plan, design assumptions, hub specification and evaluations | eNet maintainers (TBD) |
| EV charging | [ocpp-target-decision.md](../ocpp-target-decision.md), [ev8-afir-decision-ev3-gapmap.md](../ev8-afir-decision-ev3-gapmap.md) | Protocol target decisions and a charger-side gap map | eNet maintainers (TBD) |
| Wiki mirror | [docs/wiki/Home.md](../wiki/Home.md) and siblings | Navigation copy; README states repository files are authoritative | eNet maintainers (TBD) |
| LLM index | [llms.txt](../../llms.txt), [llms-full.txt](../../llms-full.txt) | Docs index and hand-maintained concatenation for LLM tools | eNet maintainers (TBD) |
| Docs check | [ci/check_docs.py](../../ci/check_docs.py), [ci/test_check_docs.py](../../ci/test_check_docs.py) | One H1 per doc, relative links resolve; unit tests for the check | eNet maintainers (TBD) |
| Architecture set | this directory | Organisation architecture record (short variant) | eNet maintainers (TBD) |

## Public interfaces

eNet exposes no API. Its interfaces are documents that other repositories consume:

- The DNS and MQTT test-vector tables, written "so it can be transcribed into tests verbatim" ([mqtt-broker-hardening.md](../mqtt-broker-hardening.md), "Scope" and "Adoption").
- The move criteria for code ([README.md](../../README.md), "When code moves here").
- The bring-up contract for the eHub-Pro hub radio ([ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md)).

The networking API itself (`eos_net_*`, `eos_mqtt_*`, `eos_http_*`, `eos_mdns_*`) is defined in eos `net/include/eos/net.h`, not here.

## Component diagram

```mermaid
flowchart TB
  README["README.md (scope, move criteria)"]
  HARD["Hardening specs (DNS, MQTT)"]
  BR["MCP device-bridge notes"]
  STUD["Radio and fieldbus studies"]
  HOME["Home systems and eHub-Pro"]
  EV["EV charging decisions"]
  ARCH["docs/architecture (this set)"]
  CHECK["ci/check_docs.py"]
  WIKI["docs/wiki (mirror)"]
  LLMS["llms.txt and llms-full.txt"]
  README --> HARD
  README --> BR
  README --> STUD
  README --> HOME
  README --> EV
  CHECK -- "checks H1 and links" --> HARD
  CHECK --> BR
  CHECK --> STUD
  CHECK --> HOME
  CHECK --> EV
  CHECK --> ARCH
  CHECK --> WIKI
  LLMS -. "indexes a subset" .-> HARD
```

## Extension points

- New design notes go under `docs/` with exactly one H1 and resolvable relative links, enforced by [ci/check_docs.py](../../ci/check_docs.py).
- [AGENTS.md](../../AGENTS.md) asks that `llms-full.txt` is updated in the same commit as a source doc it lists.
- Code is not an extension point here until the move criteria are met.

## Current state

The table above lists every tracked file group at d9f8e5d (checked with `find . -type f` excluding `.git`). [llms.txt](../../llms.txt) lists 11 of the 20 design notes; the eHub-Pro, EV-charging and BLE commissioning notes are not in it.

## Target state (v10.2.1)

- Each networking role records its current home (`eos/net`) and target owner (eNet design) in the ADR-207 reference record (ADR-207 ratification table).
- MCP bridge and agent-surface notes align with the Z3 admission criteria (EI14) and the ADR-207 rule that no MCP tool or MQTT message reaches a HAL or actuator directly (ADR-207 decision 2), and with ADR-205 decision 9 (no autonomous agent invokes an irreversible operation).
- Named owners per open decision OD-7.

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The MCP device-bridge and agent-surface notes predate v10.2.1 and do not reference ADR-207 trust zones, EI14 Z3 admission or ADR-205 decision 9; the mapping is a documentation task | A search of the design notes outside `docs/architecture/` for `ADR-20`, zone IDs `Z0` to `Z6` and `EI1` IDs returns no match at d9f8e5d; [device-bridges.md](../device-bridges.md) lists a debug-probe bridge for "flash/verify/inspect" | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (related: EI14, [eFlow#30](https://github.com/embeddedos-org/eFlow/issues/30)) |
| `llms.txt` indexes 11 of the 20 design notes | [llms.txt](../../llms.txt) "Docs" list | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| No CODEOWNERS file; component owners are not named | No `CODEOWNERS` in the root, `docs/` or `.github/` | EI01 (open decision OD-7 is recorded at G0 under EI01), [embeddedos-stack#66](https://github.com/embeddedos-org/embeddedos-stack/issues/66) |
