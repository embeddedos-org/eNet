# EV8 decision + EV3 charger-side gap map (ev-charging lane)

Status: decision + gap map, 2026-12-10 (cycle-4 roster step,
ev-charging). Home repo: eNet (protocol surfaces). Companion:
[`ocpp-target-decision.md`](ocpp-target-decision.md) (EV1, merged as eNet #8) — this note
consumes its §4 sequencing and §5 use case; it does not revise EV1's
version decision (OCPP 2.0.1 floor, 2.1 forward target, 1.6 excluded).

Seam served: journey stage 1 (choosing hardware — the decision fixes
the charger controller's scope before any silicon is picked) and
journey stage 3 (building — no charger code before the three charger-side pieces are
separately gated), with journey stage 6 (integrating/shipping) as the
risk the date gate creates. (Journey stages are the growth-backlog
model, not the twelve stages of the EoS end-to-end flow.) This note ships no charging capability.

## 0. Live premises (re-verified 2026-12-10)

- Code search: `OCPP` = 1 hit in eNet (`docs/ocpp-target-decision.md`
  only), 0 hits in eos. `15118` = 1 hit in eNet (same doc). There is
  still no OCPP code, no vehicle-link code, no EVSE controller, and
  no CSMS anywhere in the lane.
- eBMS-100A datasheet (ePhysicalAI-PCB-Hardware-Designs,
  `eEnergy_CAD_Design/battery_products/product_datasheet.md`, blob
  `2b7b21ec`, 1,032 B, v1.0 2026-06-03, Design Phase) is unchanged:
  STM32G474 + LTC6813, 12–96 V, CAN FD / SMBus / RS-485 / BLE. It is
  a BMS datasheet. No charger hardware exists today.
- The use case (EV1 §5, register): eBMS-100A as battery guardian of a
  depot charging post — the BMS watches a 10 kWh eLiPack pack and
  reports pack state/limits over CAN FD to a charger controller that
  speaks OCPP 2.0.1 to its CSMS. The "vehicle" in this demonstrator
  is a stationary pack behind a BMS, not a road vehicle presenting
  an EVCC to a charge point.
- CSMS transport remains held: eos #268 (MQTT slice 3) is still open
  (verified live 2026-12-10), and the MQTT multi-look hold stands.
  Contract-first, transport later — unchanged by this note.

## 1. EV8 decision: ISO 15118-20 vehicle link is OUT of scope for the depot demonstrator

**Decision: out of scope.** The depot demonstrator has no ISO
15118-20 vehicle link, no Plug & Charge, and no EVCC/SECC surface.
EV6 (ISO 15118-20 survey + Plug & Charge trust note) is therefore
deferred, not executed, until a trigger in §1.3 fires.

### 1.1 Why — the demonstrator has no vehicle to link to

ISO 15118 is the vehicle↔charger link (EV1 §2 boundary). This
demonstrator's energy sink is the eLiPack pack, reached through the
BMS over CAN FD under the EV2 contract. There is no road vehicle, no
charge inlet, no EVCC, and no payment/identity event for Plug &
Charge to authenticate. Adding a vehicle link would mean inventing
a second, vehicle-facing product inside a battery-guardian
demonstrator — scope the use case never selected. The charger
controller's upstream interface is EV2 (CAN FD); its downstream
interface is OCPP to the CSMS. Nothing in the selected chain speaks
15118.

### 1.2 Why now — the 1 Jan 2027 date gate has no verification path

- AFIR (EU) 2025/656 is reported (secondary, convergent — not read
  first-party in this lane) to require ISO 15118-20 capability at
  in-scope recharging points from **1 Jan 2027**, 22 days from this
  note. This demonstrator is not a public recharging point and this
  note makes no claim about AFIR's legal scope; the date matters
  because it is the point after which a vehicle-facing variant
  could no longer treat 15118-20 as optional.
- CharIN's 28 Apr 2026 position (secondary, convergent) reports **no
  AC EVSE certification scheme**, fewer than 10 labs, and AC
  conformance test cases **not before late 2027**. So even if the
  vehicle link were pulled into scope today, there is no
  certification or conformance path by which this org could verify
  an AC 15118-20 implementation against the 1 Jan 2027 date. A
  mandate with no test path is a shipping risk, not a work item:
  building toward it now would produce unverifiable code and an
  unclaimable result.
- The US parallel points the same way for a demonstrator: 23 CFR
  §680.108(a) (read first-party 2026-11-26) requires ISO 15118-2
  with hardware capable of 15118-20 + Plug and Charge for
  NEVI-funded chargers — a funding condition on public chargers,
  not a requirement this depot demonstrator carries, and not one it
  could evidence today.

Conclusion: deferring is not falling behind a deadline; it is
refusing to spend the lane's next slice on a surface the use case
does not have and cannot verify. The effort goes to EV4 instead
(§3), where a contract can actually be written and tested.

### 1.3 Reopen triggers (any one reopens EV8 and un-defers EV6)

1. The use case changes to a vehicle-facing charge point (a road
   vehicle with an EVCC is the energy sink), public or fleet.
2. A certification/conformance path for AC 15118-20 actually opens
   (CharIN scheme + published AC test cases), making the surface
   verifiable.
3. A funding or customer requirement (AFIR-scoped deployment, NEVI,
   or a named customer) attaches 15118-20 to a product this org
   intends to ship.
4. OCPP 2.1 work starts in earnest (2.1 carries 15118-20 and
   bidirectional transfer) — the vehicle link then re-enters as part
   of that decision, evaluated upstream-first (e.g. LF Energy
   EVerest as a candidate to evaluate, not adopt — EV6's note).

Until then: no 15118 code, no Plug & Charge claim, no AFIR-readiness
claim, and the charger controller is not specified with a
vehicle-link interface "just in case" — an unpopulated SECC-shaped
hole is still scope.

## 2. EV3 gap map: three separately-gated pieces

The charger side is three pieces, gated separately. No piece's gate
passing implies another's; no charger code before its own gate.
Today all three are absent (§0).

### 2.1 Power stage (the charger hardware)

- **Exists today:** nothing. No charger, no power-stage design, no
  BOM line. The eBMS-100A datasheet covers the BMS only; the pack is
  48 V / 10 kWh (eLiPack-10kWh row), BMS range 12–96 V.
- **Gap:** topology and rating (AC-fed vs DC-fed depot post, charge
  power, isolation), metering point, contactor/inhibit actuation
  path from the BMS safe state, thermal and protection design, and
  which standards attach to *this* product (EV1 §6(e) is still open:
  IEC 62619 / UL 1973 / IEC 62477-1 / IEC 62933 / IEC 62368-1 attach
  per product, not to "ev-charging" as a blur).
- **Gate to build:** a Specify-stage spec in ePhysicalAI-PCB-Hardware-Designs
  naming rating, topology, metering, safe-state actuation, and the
  per-product standards list — consuming EV2's safe-state table.
  Until then, no power-stage claim of any kind.
- **Home:** ePhysicalAI-PCB-Hardware-Designs (hardware consequence in the BOM).

### 2.2 EVSE controller (the charge-point controller)

- **Exists today:** nothing. No controller board, no firmware, no
  session state machine.
- **Gap:** session lifecycle (authorise → charge under a CSMS
  charging profile → meter → stop, per EV1 §5), EV2 consumption
  (pack state/limits in, contactor-open / charge-inhibit out),
  local fallback behaviour when the CSMS link is down, and the
  controller's compute/networking needs (Ethernet/Wi-Fi/cellular
  bearer is undecided).
- **MCU: TBD at Specify — explicitly not assumed to be the BMS's
  STM32G474.** The BMS chip was chosen for cell monitoring and motor-
  control-grade ADCs; the controller's load is protocol stacks
  (OCPP client, TLS for Security Profile 2, networking), which may
  want a different class entirely (including a Linux-capable part).
  Inheriting the G474 by proximity is how the wrong silicon gets
  locked in before EV4 sizes the stack.
- **Gate to build:** EV4's contract (§3) landed, so the controller
  is built against a written OCPP surface; EV2's contract landed,
  so its upstream interface is written too; MCU/bearer decision
  recorded at Specify. Simulation first (EV5) before hardware.
- **Home:** eNet (protocol surfaces) + eos (controller profile, if
  EoS-hosted) + ePhysicalAI-PCB-Hardware-Designs (board, at Specify).

### 2.3 CSMS surface (charger ↔ management system)

- **Exists today:** nothing — no OCPP code in eNet or eos (§0), no
  CSMS, no mock CSMS.
- **Gap:** the OCPP 2.0.1 device model for this charge point, the
  Security Profile 2 client behaviour (TLS, certificate handling),
  the message subset the depot session actually uses, and the
  transport that carries it.
- **Gate to build:** EV4 contract first (device model + SP2 client
  contract, message subset pinned). **Transport stays held on the
  MQTT multi-look** (eos #268 open, §0): the contract is written
  transport-aware but no CSMS bearer is committed, and no interop
  claim is made, until the multi-look clears and a transport lands.
  OCPP 2.1 remains the forward target only — no 2.1 certification
  programme exists to claim against, and none is claimed.
- **Home:** eNet.

## 3. Sequencing after this note

1. **EV4 next:** OCPP 2.0.1 device-model + Security Profile 2 client
   contract in eNet (size M). Contract-first; transport held (§2.3).
2. **EV5 follows EV4's message set:** depot charge-session simulator
   (BMS + charger controller + mock CSMS) in EoSim — the session is
   testable before any charger hardware exists.
3. **EV2** remains the upstream gate for the controller (§2.2) and is
   shared with the automotive lane — one BMS contract, not two.
4. **EV6 deferred** under EV8 (§1.3 triggers). **Power stage** waits
   on its Specify spec (§2.1); nothing here authorises charger
   hardware.
5. Stage stays **selected**: this note is a decision + gap map, not
   a Specify spec and not a bundle. The chain (BMS → CAN FD →
   charger controller → OCPP/CSMS → depot visibility → session
   analytics) is not walkable until EV4/EV5 land at minimum.

## 4. Non-claims box (explicit)

No OCPP implementation. No ISO 15118-20 support. No Plug & Charge.
No AFIR compliance or readiness. No NEVI compliance. No charger
hardware, no EVSE controller, no CSMS. No certification of any kind.
AFIR and CharIN dates above are secondary-convergent as recorded in
the lane's research; §680.108 is the only first-party regulatory
read cited. This note decides scope and maps gaps; it certifies
nothing and ships no charging capability.

— av_mando
