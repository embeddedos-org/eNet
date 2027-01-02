# eNet: System overview

- Status: Proposed
- Last verified against: master at d9f8e5d
- Organisation design: EoS v10.2.1 (`.github/docs/ecosystem/`)

## Purpose and scope

eNet is the networking component of EoS. In this repository it exists as a **design record**: requirements, test-vector tables, evaluations, studies and decisions for link technologies, network protocols and device discovery ([README.md](../../README.md), sections "What eNet covers (scope)" and "What is in this repository"). The intended scope listed in the README is Ethernet, Wi-Fi, BLE, Thread, Zigbee and CAN/CAN-FD links; TCP/IP, UDP, DHCP, DNS, MQTT, CoAP, HTTP and WebSocket protocols; security integration through eSec and TLS; and device discovery and network configuration. The README states that most of this scope is planned, not built.

## Out of scope

- Networking code. The README states that this repository contains no networking code and that work on networking code happens in `eos` (`net/`) until the move criteria in "When code moves here" are all met ([README.md](../../README.md)).
- A duplicate protocol stack. [architecture.md §2](https://github.com/embeddedos-org/.github/blob/master/docs/ecosystem/architecture.md#2-repository-and-artifact-ownership) lists "Duplicate protocol stack for brand reasons" as what eNet must not own.
- Security policy, identity and key handling, which belong to eSec (Z1 target, ADR-207).

## Context diagram

```mermaid
flowchart TB
  subgraph ORG["embeddedos-org"]
    ENET["eNet (design record)"]
    EOS["eos (net/, current implementation home)"]
    ESEC["eSec (security policy)"]
    EIPC["eIPC (host messaging, EC10 framing)"]
    EOSIM["EoSim (radio and border-router simulation)"]
    STACK["embeddedos-stack (component manifests)"]
    HW["ePhysicalAI-PCB-Hardware-Designs (hardware facts)"]
    EVERA["eVera (voice surface)"]
  end
  subgraph EXT["Outside the organisation"]
    STD["Standards: MQTT, DNS, Matter, Thread, OCPP, LoRaWAN"]
    VEND["Vendor platforms and MCP bridges"]
  end
  ENET -- "requirements, test vectors" --> EOS
  ENET -. "cites controls" .-> ESEC
  ENET -. "simulation plans" .-> EOSIM
  STACK -- "manifests/enet-wifi.yml" --> ENET
  HW -- "datasheet facts cited" --> ENET
  ENET -. "voice split" .-> EVERA
  STD --> ENET
  VEND --> ENET
  EIPC -. "same L5 family" .-> ENET
```

The neighbours come from [home-systems-plan.md](../home-systems-plan.md) section 5, [ehub-pro-voice-split.md](../ehub-pro-voice-split.md), [ehub-pro-spec.md](../ehub-pro-spec.md) and the README.

## Deployment or build targets

None. The README states "There is no build". The only executable artefact is the docs check [ci/check_docs.py](../../ci/check_docs.py), run by [.github/workflows/ci.yml](../../.github/workflows/ci.yml). eNet ships when eos ships (README, "When code moves here").

## Current state

- Content: 20 design notes in `docs/` grouped into seven subsystems (protocol hardening, BLE commissioning audit, MCP device-bridge lane, radio and fieldbus studies, home-systems plan and profile, eHub-Pro hub set, EV-charging lane), a wiki mirror in `docs/wiki/` ([docs/wiki/Home.md](../wiki/Home.md)), an LLM index, the docs check in `ci/` and two workflows. [COMPONENT-DESIGN.md](COMPONENT-DESIGN.md) describes all thirteen subsystems.
- Implementation status of `eos/net`, as stated in the README "Status" section: a socket API that maps to POSIX sockets on host builds, an MQTT 3.1.1 codec with connect and disconnect wired up, and HTTP and mDNS declared as functions that return `-1`. These are statements about another repository; they were cross-read against eos `net/include/eos/net.h`, `net/src/net.c` (publish, subscribe, unsubscribe, loop and the mDNS functions return `-1`) and `docs/process/STATUS.md` at eos 72237db for this document but are not evidence held in eNet.
- The README summarises the eos status page as listing Networking (eNet) as "Planned"; the eos row at eos 72237db reads "Planned (bare-metal); Experimental (host sockets, MQTT connect/disconnect)".
- Audited maturity: Experimental (adoption map). No tag or release exists.

## Target state (v10.2.1)

- eNet stays a design record; code stays in `eos/net` until the move criteria are met (adoption map row; ADR-207 decision 3).
- Devices speak MQTT 3.1.1 through `eos/net` as the single client, with expiry and correlation carried in the EC10 envelope (ADR-207 decision 6; architecture.md §5.2). Broker requirements come from [mqtt-broker-hardening.md](../mqtt-broker-hardening.md) (architecture.md §5.2).
- eNet supports ES06 (gateway and optional smart monitor, "eNet/MQTT, eDB, eSec, eAI optional") through its design record; the work items are EI08, EI09, EI19 and EI20 (ADR-209).
- eNet adds an ADR-207 reference record recording current home versus target owner for each networking role (ADR-207 ratification table).

## Gaps

| Gap | Evidence | Tracked by |
| --- | --- | --- |
| The ES06 MQTT lane depends on MQTT publish, subscribe and event loop in `eos/net`, and on eos ADR-014 (lwIP, Proposed) for bare-metal targets | [README.md](../../README.md) "Status"; adoption map row "MQTT prerequisite is eos#268" | [eos#268](https://github.com/embeddedos-org/eos/issues/268) |
| The v10.2.1 design is silent on the home-systems track (eHub-Pro hub, home profile) and the EV-charging lane that this repository homes; neither appears in the adoption map, architecture.md or the end-to-end flow, so their place relative to ADR-209 (EnviroSense first) is undefined; backlog item EI33 now asks for that placement | [ehub-pro-spec.md](../ehub-pro-spec.md) ("Home repo: eNet, as owner of the home-systems track"); [ocpp-target-decision.md](../ocpp-target-decision.md) ("Home repo: eNet (protocol track)"); no match for eHub, OCPP or Matter in `.github/docs/ecosystem/*.md` | EI33 acceptance criterion ([.github#63](https://github.com/embeddedos-org/.github/issues/63)); checklist [eNet#40](https://github.com/embeddedos-org/eNet/issues/40) |
