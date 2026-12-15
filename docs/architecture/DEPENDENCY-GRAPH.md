# eNet: Dependency graph

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Build and runtime dependencies

eNet has no runtime. Its only executable is the docs check, which uses the Python standard library ([ci/check_docs.py](../../ci/check_docs.py) module docstring, "Checks (stdlib only)"). There is no dependency manifest: [AGENTS.md](../../AGENTS.md) lists the absence of `package.json`, `pyproject.toml`, `CMakeLists.txt`, `Makefile`, `pom.xml`, `Cargo.toml` and `go.mod`.

| Dependency | Version | Where pinned |
| --- | --- | --- |
| Python | `3.13` | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) (`actions/setup-python` input) |
| `actions/checkout` | `v4` (tag reference) | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| `actions/setup-python` | `v5` (tag reference) | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |
| Organisation linked-issue policy (reusable workflow) | commit `9c70a2440f2cfca5551523fc0a18d7e77bf31ab3` | [.github/workflows/linked-issue.yml](../../.github/workflows/linked-issue.yml) (`uses:` and `policy_ref`) |
| Runner image | `ubuntu-latest` (not pinned) | [.github/workflows/ci.yml](../../.github/workflows/ci.yml) |

## Organisation repositories consumed and consuming

| Direction | Repository | What | Evidence |
| --- | --- | --- | --- |
| Consumed (CI) | embeddedos-org/.github | `linked-issue-policy.yml` reusable workflow | [linked-issue.yml](../../.github/workflows/linked-issue.yml) |
| Consumed (facts cited) | ePhysicalAI-PCB-Hardware-Designs | Product datasheets as hardware source of truth | [ehub-pro-spec.md](../ehub-pro-spec.md), [ocpp-target-decision.md](../ocpp-target-decision.md) |
| Consumed (controls cited) | eSec | Hostile-protocol posture for bridges | [device-bridges.md](../device-bridges.md) "Trust notes" |
| Consuming (requirements) | eos | `net/` implements the networking that this record specifies | [README.md](../../README.md) "Status", [dns-hardening.md](../dns-hardening.md) |
| Consuming (manifest) | embeddedos-stack | `manifests/enet-wifi.yml` names the `enet/wifi` component | [README.md](../../README.md) "Where it fits in EoS" |
| Neighbours named in plans | EoSim, eVera | Radio simulation; voice surface | [home-systems-plan.md](../home-systems-plan.md) section 5 |

## Dependency diagram

```mermaid
graph LR
  ENET["eNet"]
  GH[".github (linked-issue policy @9c70a24)"]
  PY["Python 3.13 stdlib"]
  ACT["actions/checkout v4, actions/setup-python v5"]
  HW["ePhysicalAI-PCB-Hardware-Designs (datasheets)"]
  ESEC["eSec (cited controls)"]
  EOS["eos (net/)"]
  STACK["embeddedos-stack (manifests/enet-wifi.yml)"]
  ENET --> GH
  ENET --> PY
  ENET --> ACT
  ENET -. "cites" .-> HW
  ENET -. "cites" .-> ESEC
  EOS -. "implements requirements from" .-> ENET
  STACK -. "names component" .-> ENET
```

## Licence notes

eNet is MIT licensed ([LICENSE](../../LICENSE)). The design notes cite external specifications and vendor documentation by reference and URL; no third-party code is vendored (no source tree exists). The licences of external standards cited in the notes are not assessed here.

## Current state

The dependency set is the table above. No lock file exists because nothing is installed beyond the runner's Python. Consumers depend on eNet through a component manifest, not through this repository ([README.md](../../README.md) "Where it fits in EoS").

## Target state (v10.2.1)

- Component pins and profile composition live in embeddedos-stack (ADR-203, referenced by the composer, not by eNet).
- Workflows use only allowlisted file names and call the workflow guard and approval gate (organisation `governance/workflows.json`); see [EXECUTION-FLOW.md](EXECUTION-FLOW.md).
- When code moves here, its dependencies are pinned and recorded in this file (standard set).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The README points consumers to `manifests/enet-wifi.yml` as a worked example; that manifest describes Wi-Fi station and AP management as "Implemented in eos under net/", but eos `net/` at eos 72237db contains only `net.c`, `net_posix.c` and the MQTT codec, and the Wi-Fi functions are declared in eos `hal/include/eos/hal_extended.h` with stub bodies in `hal/src/hal_extended_stubs.c`. The implementation claim is not verified | [README.md](../../README.md) "Where it fits in EoS"; embeddedos-stack `manifests/enet-wifi.yml` at bf799e0 | [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) (the same gap is recorded in the eos architecture set; one issue covers both) |
