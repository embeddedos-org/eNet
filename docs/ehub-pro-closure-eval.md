# eHub-Pro: Matter Closure device type evaluation (SH11)

Status: evaluation note, 2026-12-05. Growth-backlog item SH11
(`growth-backlog.md`, SH3 follow-on). Home: eNet (spec §8 device-type
surface). Refs: eHub-Pro spec ([ehub-pro-spec.md](ehub-pro-spec.md) §8),
eNet #7 (bundle tracker, stays open by design).

Verdict, in one line: **adopt Closure as a candidate controller surface
(Closure Controller 0x023E) for third-party garage doors, gates, and
roof windows; do NOT add a Closure end device to the eHub-Pro cast.**
No hardware, no new commissioning flow, no version change follows from
this evaluation. It has no CY1 dependency and makes no claim that
depends on CY1 (still held).

## 1. What changed (verified, first-party)

- **Home Assistant 2026.12.0, stable 2 Dec 2026**: "Matter now supports
  the new closure devices from Matter 1.5, like garage doors, gates,
  and roof windows, as covers." The same release ships a redesigned
  cover dialog (a drawing of the cover type, with Open / Stop / Close
  buttons) and, for Matter cameras, night-vision on/off/auto. Source:
  Home Assistant release notes 2026.12,
  `home-assistant.io/blog/2026/12/02/release-202612` (Matter bullet
  under "Noteworthy improvements to existing integrations"; cover
  dialog under "A cover dialog you can grab").
- **Backward-incompatible change in the same release** (same source,
  "Backward-incompatible changes"): "Matter covers of type shutter,
  projector screen or unknown used the `awning` device class. Shutters
  now use `shutter`, and the other types no longer have a device
  class. If you use the device class in automations, templates or
  dashboards, update them." Any eHub-Pro hub-app or automation surface
  that filters Matter covers by device class must expect this; the
  spec's hub-app queue item (§4, §7) inherits the note.
- **Matter 1.5 is the revision that defines Closure.** The definition
  below is read from the CSA Matter Device Library Specification
  v1.5.1, document 23-27351, Board-accepted 2026-03-16 (first-party,
  `csa-iot.org/wp-content/uploads/2026/03/23-27351-009_Matter-1.5.1-Device-Library-Specification.pdf`).
  Matter 1.6.1 remains the standing eHub-Pro target lock (spec §3);
  nothing in this evaluation claims a 1.7 feature, and no 1.7 claim is
  made anywhere in it.

## 2. What Closure is (CSA Device Library 1.5.1, §8.5–§8.7)

A Closure "is an element that seals an opening (such as a window,
door, cabinet, wall, facade, ceiling, or roof)". It is a **composed**
device type: it MAY contain one or more Closure Panel device types on
separate child endpoints. Common characteristics live in the Closure
Control cluster; moving parts / physical aspects are exposed with the
Closure Dimension cluster.

| Device type | ID | Rev | Class | Mandatory clusters (server unless noted) |
|---|---|---|---|---|
| Closure | 0x0230 | 1 | Simple, Endpoint | Identify 0x0003 (M, server); Closure Control 0x0104 (M, server) |
| Closure Panel | 0x0231 | 1 | Simple, Endpoint | Closure Dimension 0x0105 (M, server) |
| Closure Controller | 0x023E | 1 | Simple, Endpoint | Closure Control 0x0104 (M, **client**); Closure Dimension 0x0105 (O, client); Identify 0x0003 (O, client); Groups 0x0004 (O, client) |

Points that matter for the hub, all from the same Device Library read:

- **Window Covering 0x0102 is excluded in revision 1.** On a Closure
  endpoint it "SHALL NOT be present"; the same exclusion applies to
  Closure Panel endpoints. The restriction exists to prevent conflicts
  with non-standard implementations until data-dependency language is
  defined. A Closure is therefore NOT a Window Covering with a new
  label — it is a new model with its own clusters. Any controller
  that today drives a garage door through the Window Covering cluster
  is driving a different device type, and keeps working as that type
  (see §3).
- **Two control levels** (Device Library §8.7.1): basic level through
  the Closure Control cluster — commands `MoveTo()` / `Calibrate()`,
  states Running / Stopped / Disengaged — for simple controllers such
  as wall switches; advanced level through the Closure Dimension
  cluster — commands `SetTarget()` / `Step()`, positioning and
  limits — for an application with a UI. A hub controller that only
  implements the basic level can open / stop / close and calibrate,
  but cannot do fine positioning.
- **Semantic tags are mandatory and namespaced.** A Closure endpoint
  SHALL carry exactly one tag from the Closure namespace (0x44) in
  the Descriptor cluster TagList to identify the type of closure
  device, and SHALL NOT carry any tag from the ClosurePanel namespace
  (0x45); a Closure Panel carries exactly one tag from 0x45 and none
  from 0x44. The Device Library names "Window", "Covering", and
  "Cabinet" as examples.
- **Optional composition:** a Closure MAY be composed with a Door
  Lock (0x000A), an On/Off Light (superset rules apply), or Closure
  Panels. A gate with an integrated lock, or a closure with a light,
  is therefore expressible without a second device.
- **UNVERIFIED in this read:** the exact semantic-tag *values* for
  "garage door" and "gate" inside namespace 0x44. The Device Library
  defines the namespace and the exactly-one-tag rule; the tag-value
  table lives in the Core Specification, which was not read for this
  slice. Do not pin a tag value for a garage door or a gate until
  that read happens. (The HA release notes describe garage doors,
  gates, and roof windows as the products; that is platform
  behaviour, not a tag-value pin.)

## 3. What it means for eHub-Pro

- **No cast device is a closure.** The eHub-Pro datasheet product
  family, read live for this slice
  (`ePhysicalAI-PCB-Hardware-Designs/eConsumer_CAD_Design/smart_home/product_datasheet.md`,
  v1.0, 2026-06-03), is eThermostat, eDoorbell, eCamera-Home, and
  eSpeaker-AI — no garage door, gate, roof window, blind, or shutter
  hardware. The backlog's journey-stage-1 note ("Closure implies gate/garage
  actuation hardware") therefore applies only to a *future* cast
  device, not to this hub. No new hardware is implied by Closure
  itself, and none is proposed here.
- **The hub-side change is controller surface, not an end device.**
  eHub-Pro as Matter controller should implement **Closure
  Controller 0x023E** — client of Closure Control 0x0104, optionally
  client of Closure Dimension 0x0105 — so that third-party Closure
  devices commissioned through the hub appear in Home Assistant
  2026.12+ as covers with the new dialog. The basic level (open /
  stop / close / calibrate) is the minimum useful controller; the
  advanced level (positioning / limits) is a follow-on.
- **Existing garage-door products are unaffected.** Devices already
  on the market keep the device type their makers chose (on/off,
  door lock, window covering, or plug-in unit) unless a firmware
  update moves them to the Closure model; HA 2026.12 changes only
  how devices using the new types are presented. Third-party
  coverage reports that, as of 3 Dec 2026, no model in the CSA's
  public device ledger lists the Matter 1.5 closure device type —
  **third-party report, not first-party verified** — which is
  consistent with Closure being groundwork for devices that come
  next rather than a type with shipping products today. The
  recommendation below is sized for that reality: controller surface
  now, no end-device work until products exist.
- **Commissioning is unchanged.** Closure changes device-type
  semantics, not PASE / attestation / NOC / CASE. A Closure end
  device commissions like any other Matter device, over the spec §5
  flow (BLE bearer first, per plan §2 step 1). No new commissioning
  bearer, no DAC/CY1 change, and no new dependency on the held CY1
  co-design follows from Closure. This evaluation is deliberately
  CY1-independent.

## 4. Recommendation

1. **Add a candidate row to spec §8** (device-type surface, follow-on
   slice, not this doc): Closure Controller 0x023E, status candidate,
   home eNet. The row records the controller surface only; the cast
   (§1, §4) is unchanged.
2. **Sequence it after the Matter stack exists.** Spec §8 records the
   Matter stack row as OPEN (no stack shipped). Closure control is a
   client-cluster addition on top of a working controller, not a
   first slice. Rough size once the controller exists: **S** (spec
   row + Closure Control client, basic level; advanced level a
   second S). No size is claimed for the Matter stack itself.
3. **Home repo per piece:** eNet — spec §8 row and this evaluation
   (this doc); eos / eNet — Closure Control client implementation
   when the Matter stack lands; EoSim — a closure commissioning /
   control sim scenario as a later slice (the H4 Thread
   border-router + Matter commissioning sim is the pattern).
4. **Safety note (judgment, not a cited claim):** garage doors and
   gates are safety-relevant actuation — a moving panel that can
   injure or trap. The Device Library read for this slice states no
   safety requirements. Any future eHub-Pro *end-device* work in
   this category needs a safety review (obstruction handling,
   calibration, fail-safe state) before it is specified. A
   controller-only surface, as recommended here, does not create
   that obligation; it only issues the commands a certified device
   already implements.
5. **Do not build a Closure end device** (garage/gate hardware, or a
   cast addition) until a named product exists in the CSA ledger and
   a cast decision is taken. That decision is a future slice, not
   this one.

## 5. What it does NOT change (non-goals)

- Target versions: Matter 1.6.1 / Thread 1.4 target lock (spec §3)
  stands; no 1.7 claim is made.
- Certification: no Matter certification is claimed for any type, per
  the SH11 backlog rule and spec §10. A controller-surface row is a
  design target, not a certified claim.
- Cast, hub hardware (NXP i.MX 8M Mini), radio pin (ESP32-C6, §8.2),
  Thread border router, Zigbee bridge, voice split (§9), cloud chain
  (§7): all unchanged.
- Commissioning flow (§5) and DAC / CY1: unchanged; this evaluation
  has no CY1 dependency.
- Spec §8.1 doorbell/camera UNKNOWN: **not resolved by this slice.**
  Side observation for a follow-on, not a pin: the Device Library
  1.5.1 read (via the nRF Connect SDK data-model table, which
  reproduces Device Library descriptions) now lists Camera, Video
  Doorbell, Audio Doorbell, Doorbell, Chime, and Intercom device
  types. Their cluster tables still need a direct Device Library
  read before anything is pinned for eDoorbell / eCamera-Home.

## 6. Sources

| Claim | Source (first-party unless noted) |
|---|---|
| HA 2026.12.0 stable 2 Dec 2026; Matter closure devices as covers; cover dialog; camera night vision | Home Assistant release notes 2026.12, `home-assistant.io/blog/2026/12/02/release-202612` |
| Matter cover device-class change (shutter → `shutter`; projector screen / unknown → none) | Same release notes, "Backward-incompatible changes" |
| Closure 0x0230 / Panel 0x0231 / Controller 0x023E; mandatory clusters; Window Covering exclusion rev 1; two control levels; semantic-tag namespaces 0x44 / 0x45; optional Door Lock / On/Off Light composition | CSA Matter Device Library Specification v1.5.1, doc 23-27351, Board-accepted 2026-03-16, §8.5–§8.7 |
| eHub-Pro cast has no closure hardware | eHub-Pro product datasheet, `ePhysicalAI-PCB-Hardware-Designs/eConsumer_CAD_Design/smart_home/product_datasheet.md` v1.0, 2026-06-03, Product Family table (read live 2026-12-05) |
| Matter 1.6.1 / Thread 1.4 target lock; spec §8 gap map; §8.1 cluster pins | eHub-Pro spec ([ehub-pro-spec.md](ehub-pro-spec.md) §3, §8, §8.1) |
| No CSA-ledger model lists the 1.5 closure type as of 3 Dec 2026 | **Third-party report, not first-party verified** (matterhome.io coverage of HA 2026.12) — used only to size the recommendation, not as a pin |
| Tag values for "garage door" / "gate" in namespace 0x44 | **UNVERIFIED** — tag-value table lives in the Core Specification, not read in this slice |

— av_mando
