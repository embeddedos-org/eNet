# The deterministic-comms lane: TSN + EtherCAT

**Status:** direction (2026-10-08). eNet's wireless work (LoRaWAN study,
Matter/Thread note, sub-GHz three-way plan) covers the IoT edge. This
document opens the *deterministic* lane: Time-Sensitive Networking and
EtherCAT for industrial control, robotics, and onboard-AI flight
systems -- where "best effort" is not an option.

## Why now: named hardware

Two October 2026 boards make this lane concrete instead of aspirational:

- **NXP FRDM-IMXRT1186** -- M7 @ 800MHz + M33 @ 300MHz, **dual GbE TSN**
  plus 2x Fast Ethernet for EtherCAT/TSN, motor-control headers. One
  board carries both the TSN endpoint and the EtherCAT master story,
  plus the motor it would drive.
- **Upbeat Bluemag Pi** -- SiFive E3 (flight-critical) + E2 (AI/system)
  RISC-V flight controller with onboard AI, announced for CEATEC,
  October 2026.
  Onboard-AI flight control needs deterministic comms between the
  real-time core and the AI core -- exactly the TSN use case.

## Lane scope

| Layer | eNet position |
|---|---|
| TSN endpoint (802.1AS time sync, 802.1Qbv scheduling) | Planned; FRDM-IMXRT1186 is the reference target |
| EtherCAT master | Planned; same board, 2x Fast Eth |
| CAN FD | Noted (Arduino VENTUNO Q carries it; the robotics lane overlaps) |
| Deterministic inter-core comms (dual-brain boards) | Design input from Bluemag Pi / VENTUNO Q |

## Non-goals

eNet does not implement a full TSN switch stack on day one. The lane
starts at the *endpoint*: time sync + scheduled transmission on the
reference board, with the switch-side work explicitly out of scope
until an endpoint ships.

## Watch items

- **Bluemag Pi latency numbers**: CEATEC (2026-10-13 to 16) has passed.
  A web search on 2026-12-23 found launch coverage but no published
  latency or jitter numbers for the E3/E2 split, so eNet has no
  reference budget from it yet.
- **Apple's October 13 event**: tracked in
  [subghz-three-way-plan.md](subghz-three-way-plan.md).

## Cross-references

- EoSim `eosim/platforms/nxp-frdm-imxrt1186/platform.yml` -- the board def.
- EoSim `eosim/platforms/bluemag-pi/platform.yml` -- the board def.
- [`subghz-three-way-plan.md`](subghz-three-way-plan.md) -- the wireless lane (complementary, not competing).

## Hardware anchor: i.MX RT1186 TSN switch profile

The FRDM-IMXRT1186 is not just a TSN *endpoint* board — the i.MX RT1186
carries **dual Gigabit Ethernet with TSN switching** in silicon, plus two
Fast Ethernet ports for EtherCAT/TSN. That makes it the bridging-model
reference for the lane, not only the endpoint reference.

**Bridging model.** The on-chip TSN switch sits between the two GbE MACs:
time-aware shaping (802.1Qbv) and time sync (802.1AS) apply at the switch
ports, so scheduled traffic keeps its latency budget *across* the bridge,
not just on the wire. The two Fast Ethernet ports hang off the same
switching fabric for the EtherCAT/TSN segment — one board can bridge a
TSN backbone to an EtherCAT cell.

**eNet surface mapping.**

| eNet surface | RT1186 mapping | Lane phase |
|---|---|---|
| TSN endpoint (802.1AS, 802.1Qbv Tx) | Either GbE MAC as endpoint | Now — the lane's day-one scope |
| TSN bridge/switch | On-chip TSN switch, dual GbE | Later — explicitly out of scope until an endpoint ships |
| EtherCAT master | Fast Ethernet ports | Planned, same board |

**Trust note (per the eSec posture).** A bridge is a privileged position:
it sees every frame. The bridge path boots fail-closed — the switch
configuration is part of the measured boot chain (eBoot #162 envelope
thinking applied to network config), and a bridge that cannot attest its
config does not forward. An unattested switch is a wiretap with a
datasheet.
