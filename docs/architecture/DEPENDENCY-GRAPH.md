# eNet: Dependency graph

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Build and runtime dependencies

eNet has no runtime. Its only executable is the docs check, which uses the Python standard library (`os`, `re`, `sys`; [ci/check_docs.py](../../ci/check_docs.py) module docstring, "Checks (stdlib only)"). The unit tests add `tempfile` and `unittest` ([ci/test_check_docs.py](../../ci/test_check_docs.py)). There is no dependency manifest: [AGENTS.md](../../AGENTS.md) lists the absence of `package.json`, `pyproject.toml`, `CMakeLists.txt`, `Makefile`, `pom.xml`, `Cargo.toml` and `go.mod`.

| Dependency | Version | Where pinned |
| --- | --- | --- |
| Python | `3.13` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) (`actions/setup-python` input `python-version`) |
| `actions/checkout` | `v4` (tag reference) | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| `actions/setup-python` | `v5` (tag reference) | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| Organisation linked-issue policy (reusable workflow) | commit `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3` | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) (`uses:` and `policy_ref`) |
| Runner image | `ubuntu-latest` (not pinned) | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |

No component is vendored: `git ls-tree -r d9f8e5d` lists no third-party source, submodule or lock file.

## Design-target pins recorded in the notes

These are versions the design notes pin as **targets** for future implementations. None of them is a dependency of anything in this repository, and every note that pins one also states it is not a shipped or certified stack.

| Item | Pinned target | Where pinned |
| --- | --- | --- |
| Matter | 1.6.1 (CSA document 23-27349) | [ehub-pro-spec.md](../ehub-pro-spec.md) §3; [matter-thread-note.md](../matter-thread-note.md) "Version pins"; [home-profile.md](../home-profile.md) §2 |
| Thread | 1.4 (border router) | [ehub-pro-spec.md](../ehub-pro-spec.md) §3; [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §3 |
| Hub radio platform | Espressif ESP32-C6 | [ehub-pro-spec.md](../ehub-pro-spec.md) §8.2 |
| ESP-IDF for RCP firmware | v5.5.6 | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §3 |
| RCP firmware source | `esp-idf/examples/openthread/ot_rcp`, target `esp32c6` | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §3 |
| OpenThread release; otbr-agent release | Explicitly not pinned | [ehub-pro-c6-radio-bringup.md](../ehub-pro-c6-radio-bringup.md) §3 |
| Matter Device Library read for cluster IDs | R1.1 (document 22-27351) | [ehub-pro-spec.md](../ehub-pro-spec.md) §8.1 |
| OCPP | 2.0.1 floor, 2.1 forward target, 1.6 excluded | [ocpp-target-decision.md](../ocpp-target-decision.md) §1 |
| LoRaWAN | 1.0.x Class A, EU868 first (Zephyr 4.5 pattern) | [lorawan-study.md](../lorawan-study.md) |
| MQTT | 3.1.1 and 5 reason codes in requirement 1 | [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) |

## Upstream projects named by the notes

Named as references or candidates, not consumed: OpenThread (`src/lib/spinel`, Pyspinel), OpenThread Border Router (otbr-agent), Espressif esp-thread-br and ESP-IDF, connectedhomeip (chip-tool lineage, "not pinned"), Zephyr (LoRaWAN backend pattern), mcp2serial, mcp2mqtt, mcp2tcp, modbus-mcp, embedded-debugger-mcp (probe-rs), xds110_mcp_server, cramen/modbus_connector, and Mosquitto (as a missing bench broker in the trial plan's feasibility probe).

## Organisation repositories consumed and consuming

| Direction | Repository | What | Evidence |
| --- | --- | --- | --- |
| Consumed (CI) | embeddedos-org/.github | `linked-issue-policy.yml` reusable workflow | [linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Consumed (facts cited) | ePhysicalAI-PCB-Hardware-Designs | eHub-Pro product datasheet; eBMS-100A datasheet | [ehub-pro-spec.md](../ehub-pro-spec.md), [ocpp-target-decision.md](../ocpp-target-decision.md) |
| Consumed (tree read) | eos | `hal/include/eos/hal_extended.h`, `examples/ble-sensor/`, `net/`, `products/ev.h` | [ble-commissioning-audit.md](../ble-commissioning-audit.md), [ehub-pro-spec.md](../ehub-pro-spec.md) §8, [ocpp-target-decision.md](../ocpp-target-decision.md) §3 |
| Consumed (controls cited) | eSec | `docs/mcp-hostile-protocol-hardening.md`; DAC co-design (CY1) | [device-bridges.md](../device-bridges.md) "Trust notes"; [ehub-pro-spec.md](../ehub-pro-spec.md) §5 |
| Consumed (simulation) | EoSim | H4 Thread border-router and Matter commissioning sim; board definitions | [ehub-pro-spec.md](../ehub-pro-spec.md) §7; [tsn-ethercat-lane.md](../tsn-ethercat-lane.md) "Cross-references" |
| Consumed (voice) | eVera | `docs/hub-voice-split-scoping.md` | [ehub-pro-voice-split.md](../ehub-pro-voice-split.md) |
| Consuming (requirements) | eos | `net/` implements the networking that this record specifies | [README.md](../../README.md) "Status", [dns-hardening.md](../dns-hardening.md) |
| Consuming (manifest) | embeddedos-stack | `manifests/enet-wifi.yml` names the `enet/wifi` component | [README.md](../../README.md) "Where it fits in EoS" |
| Named owner of a piece | eApps | Hub app queue item | [ehub-pro-spec.md](../ehub-pro-spec.md) §8 "Hub app" row |

## Dependency diagram

```mermaid
graph LR
  ENET["eNet"]
  GH[".github (linked-issue policy @9c70a24)"]
  PY["Python 3.13 stdlib"]
  ACT["actions/checkout v4, actions/setup-python v5"]
  HW["ePhysicalAI-PCB-Hardware-Designs (datasheets)"]
  ESEC["eSec (cited controls, DAC co-design)"]
  EOSIM["EoSim (H4 sim, board defs)"]
  EVERA["eVera (voice scoping)"]
  EOS["eos (net/, hal/)"]
  STACK["embeddedos-stack (manifests/enet-wifi.yml)"]
  EAPPS["eApps (hub app queue item)"]
  ENET --> GH
  ENET --> PY
  ENET --> ACT
  ENET -. "cites" .-> HW
  ENET -. "cites" .-> ESEC
  ENET -. "cites" .-> EOSIM
  ENET -. "cites" .-> EVERA
  ENET -. "reads tree" .-> EOS
  EOS -. "implements requirements from" .-> ENET
  STACK -. "names component" .-> ENET
  ENET -. "names owner" .-> EAPPS
```

## Licence notes

eNet is MIT licensed ([LICENSE](../../LICENSE)). The notes cite external specifications and vendor documentation by reference and URL; no third-party code is vendored. The licences of external standards and of the upstream projects named above are not assessed here, except where a note records one (for example Apache 2.0 for RainMaker Neo in [ehub-pro-agent-surface.md](../ehub-pro-agent-surface.md) and for OpenThread in [matter-thread-note.md](../matter-thread-note.md) "References").

## Current state

The dependency set is the first table above. No lock file exists because nothing is installed beyond the runner's Python. Consumers depend on eNet through a component manifest, not through this repository ([README.md](../../README.md) "Where it fits in EoS").

## Target state (v10.2.1)

- Component pins and profile composition live in embeddedos-stack (ADR-203).
- Workflows use only allowlisted file names and call the workflow guard and approval gate (organisation `governance/workflows.json`); see [EXECUTION-FLOW.md](EXECUTION-FLOW.md).
- When code moves here, its dependencies are pinned and recorded in this file (standard set).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The README points consumers to `manifests/enet-wifi.yml`; that manifest describes Wi-Fi station and AP management as "Implemented in eos under net/", but eos `net/` at eos 72237db contains `net.c`, `net_posix.c` and the MQTT codec only. The implementation claim is not verified | [README.md](../../README.md) "Where it fits in EoS"; embeddedos-stack `manifests/enet-wifi.yml` at bf799e0 | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
| No single owner for the gateway MQTT broker: the catalog homes "eIPC and broker" in eIPC/upstream Mosquitto, the register names "eNet client; gateway profile/Mosquitto" (A07) and "gateway Mosquitto" (I04), architecture.md §5.2 takes broker requirements from eNet, and the "Network and local Mosquitto" node of baseline diagram 04 has no unit owner in EI19 | component-catalog.md; capability-register.json A07, I04; architecture.md §5.2; `baseline/diagrams/04-daemon-readiness.mmd` | tracked in [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
