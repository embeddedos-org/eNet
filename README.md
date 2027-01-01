# eNet

Networking component of the EmbeddedOS (EoS) platform: link technologies,
network protocols, and device discovery. This repository holds eNet's design
record. The networking code lives in [`eos`](https://github.com/embeddedos-org/eos)
under `net/`.

## Status

**Planned, with a partial implementation in `eos/net/`. This repository contains
no networking code.**

What exists today in `eos/net/` (see `net/include/eos/net.h` and `net/src/` in
`eos`):

- A socket API (`eos_net_*`: init, socket, connect, bind, listen, accept,
  send/recv, sendto/recvfrom, close, resolve). On host (POSIX) builds it maps to
  POSIX sockets (`net/src/net_posix.c`).
- An MQTT 3.1.1 packet codec (`net/src/mqtt_codec.c`, QoS 0/1) and an
  `eos_mqtt_*` client in which connect/disconnect are wired up; publish,
  subscribe, unsubscribe and the receive loop still return `-1`.
- HTTP (`eos_http_*`) and mDNS (`eos_mdns_*`) functions are declared but are
  stubs that return `-1`.
- On bare-metal targets there is no IP stack: the socket functions are stubs and
  `eos_net_connect()` returns `-1`.
  [ADR-014](https://github.com/embeddedos-org/eos/blob/master/docs/adr/ADR-014-tcpip-via-lwip.md)
  proposes lwIP for the Nano and Edge profiles (ADR status: Proposed).

The eos status page,
[`docs/process/STATUS.md`](https://github.com/embeddedos-org/eos/blob/master/docs/process/STATUS.md),
lists Networking (eNet) as **Planned**. eNet is not production-ready.

## What eNet covers (scope)

The intended scope of the component. Most of it is planned, not built:

- Link technologies: Ethernet, Wi-Fi, BLE, Thread, Zigbee, CAN/CAN-FD
- Network protocols: TCP/IP, UDP, DHCP, DNS, MQTT, CoAP, HTTP, WebSocket
- Security integration through eSec/TLS
- Device discovery and network configuration

## Where it fits in EoS

eNet sits in the Services group (layer L5) of the EoS repository architecture.
It is a networking boundary document: the code stays in `eos/net`, there is no
duplicate implementation here, and code would be extracted only once eNet has its
own release lifecycle.

To depend on eNet, use a component manifest rather than this repository. See
`manifests/enet-wifi.yml` in
[embeddedos-stack](https://github.com/embeddedos-org/embeddedos-stack) for a
worked example.

### When code moves here

Only when eNet has all of the following, not just one:

- a stable interface (`eos/net.h` is at 0.x and still changing)
- a release lifecycle independent of `eos` (today eNet ships when eos ships)
- clear maintainers distinct from the eos maintainers
- multiple consumers depending on it as a component

Until then, work on networking code happens in `eos`.

## What is in this repository

Design notes, requirements, evaluations and studies, all under `docs/`:

**Protocol hardening and audits**

- [DNS resolver hardening](docs/dns-hardening.md): requirements and test
  vectors for the DNS resolver in `eos/net`
- [MQTT broker hardening](docs/mqtt-broker-hardening.md): requirements and
  test vectors for any EoS component that accepts MQTT connections
- [MQTT topics, envelope and results](docs/mqtt-topics-and-results.md): what
  the EoS design assigns to the MQTT lane
- [MQTT 5 broker-negotiation gate](docs/mqtt5-broker-negotiation-gate.md):
  broker capability declaration and CONN5 acceptance vectors
  (`harness/mqtt5_gate.py` reference model)
- [BLE commissioning-bearer audit](docs/ble-commissioning-audit.md): audit of
  the eos BLE stack and the decision that followed

**Device bridges (MCP)**

- [Device bridges: the hardware-bridge lane](docs/device-bridges.md)
- [MCP bridge evaluation: mcp2mqtt, mcp2tcp, modbus-mcp](docs/mcp-bridge-evaluation.md)
- [MCP bridge trial plan](docs/mcp-bridge-trial-plan.md)
- [Trust zones of the bridge and agent-surface notes](docs/bridge-trust-zones.md)

**Radio and fieldbus studies**

- [LoRaWAN study](docs/lorawan-study.md)
- [Matter / Thread landscape note](docs/matter-thread-note.md)
- [Sub-GHz three-way plan](docs/subghz-three-way-plan.md)
- [Deterministic comms: TSN + EtherCAT](docs/tsn-ethercat-lane.md)

**Home systems and the eHub-Pro hub**

- [Home-systems plan](docs/home-systems-plan.md)
- [Home profile: design assumptions](docs/home-profile.md)
- [eHub-Pro use-case specification](docs/ehub-pro-spec.md)
- [eHub-Pro hub-radio bring-up contract](docs/ehub-pro-c6-radio-bringup.md)
- [eHub-Pro voice split scoping](docs/ehub-pro-voice-split.md)
- [eHub-Pro agent surface](docs/ehub-pro-agent-surface.md)
- [eHub-Pro Matter Closure device type evaluation](docs/ehub-pro-closure-eval.md)
- [eHub-Pro child devices and camera night-vision evaluation](docs/ehub-pro-child-nightvision-eval.md)

**EV charging**

- [OCPP target decision](docs/ocpp-target-decision.md)
- [EV8 AFIR decision and EV3 charger-side gap map](docs/ev8-afir-decision-ev3-gapmap.md)

These are design documents. Unless a note says otherwise, the protocols and
devices they describe are not implemented.

## Build and test

There is no build. CI runs the docs check and its unit tests
([`.github/workflows/ci.yml`](.github/workflows/ci.yml)). They use only the
Python standard library:

```sh
# Every doc under docs/ and this README has one H1 (docs/wiki/_Sidebar.md is
# exempt); every relative link resolves
python3 ci/check_docs.py

# Unit tests for the docs check (CI runs these too)
python3 -m unittest discover -s ci -p 'test_*.py'
```

On a pull request, the docs check starts only after an approving review. Before
that, two checks run: the workflow guard (only allowed files in
`.github/workflows/`) and the linked-issue policy (the pull request must close an
issue in this repository). Run the commands above yourself before you ask for
review.

## Repository layout

```
docs/               design notes, requirements, evaluations, studies
docs/wiki/          wiki mirror (navigation only; repo files are authoritative)
ci/                 docs check script and its unit tests
llms.txt            docs index for LLM tools
llms-full.txt       concatenation of the docs listed in llms.txt
AGENTS.md           notes for coding agents working in this repo
.github/            CI workflows and code owners
```

## Documentation

- Wiki mirror: [Home](docs/wiki/Home.md), [Getting Started](docs/wiki/Getting-Started.md),
  [Development](docs/wiki/Development.md), [Security](docs/wiki/Security.md),
  [FAQ](docs/wiki/FAQ.md)
- Code: [`eos`](https://github.com/embeddedos-org/eos), `net/`
- Decision of record:
  [ADR-014 — TCP/IP via lwIP](https://github.com/embeddedos-org/eos/blob/master/docs/adr/ADR-014-tcpip-via-lwip.md)
- Organization: [embeddedos-org/.github](https://github.com/embeddedos-org/.github)

## Contributing

There is no `CONTRIBUTING.md` in this repository. Changes to networking code go
to `eos` (`net/`). Changes here are documentation: keep them scoped, run the docs
check above before opening a pull request, and fill in every section of the
[organization's pull request template](https://github.com/embeddedos-org/.github/blob/master/.github/PULL_REQUEST_TEMPLATE.md),
which GitHub inserts for you.

Do not report suspected vulnerabilities in public issues. See
[docs/wiki/Security.md](docs/wiki/Security.md).

## License

MIT. Copyright (c) 2024-2026 EmbeddedOS (EoS) Research Foundation. See
[LICENSE](LICENSE).
