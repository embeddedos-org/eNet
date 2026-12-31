# eHub-Pro: HA 2026.12 child devices + Matter camera night-vision controls evaluation (SH13)

Status: evaluation note, 2026-12-06. Growth-backlog item SH11
(`growth-backlog.md`, SH3 follow-on; remainder of the SH11 evidence
line, backlog:954). Home: eNet (spec §8 device-type surface). Refs:
eHub-Pro spec ([ehub-pro-spec.md](ehub-pro-spec.md) §8, §8.1), eNet #7
(bundle tracker, stays open by design), SH11
([ehub-pro-closure-eval.md](ehub-pro-closure-eval.md), eNet #27).

Verdict, in one line: **adopt child-device presentation for
third-party multi-outlet Matter devices as controller surface, and
adopt Camera 0x0142 as the candidate Matter device type for
eCamera-Home (with Video Doorbell 0x0143 as the candidate for
eDoorbell); treat Matter camera night-vision on/off/auto as a
controller-surface candidate pending the Application Cluster read.**
No new cast device, no hardware, no new commissioning flow, no
version change follows from this evaluation. It has no CY1
dependency and makes no claim that depends on CY1 (still held).

## 1. What changed (verified, first-party)

- **Home Assistant 2026.12.0, stable 2 Dec 2026** (last release of
  2026): Matter devices that expose the same kind of outlet on
  several endpoints — "such as the sockets of a multi-socket smart
  plug" — are now represented as **separate child devices when the
  device names them, with semantic tags or a known label**. Source:
  Home Assistant release notes 2026.12,
  `home-assistant.io/blog/2026/12/02/release-202612`
  ("Backward-incompatible changes", Matter bullet).
- **What the split does, same source:** previously all non-bridged
  endpoints of a node were collapsed onto a single device and the
  duplicated entities were disambiguated with a numeric or label
  suffix, e.g. `Switch (top)` and `Switch (bottom)`. Each such
  outlet now becomes its own child device of the main device, named
  e.g. `Top`, `Bottom`, or `Channel 1`, and its entities drop the
  suffix. Existing entity IDs are preserved and keep working in
  automations, scripts, and dashboards; targeting the main device
  still controls all of its child devices.
- **Scope of the split, same source:** "Only On/Off Plug-in Unit
  endpoints (outlets and relays) that appear on more than one
  endpoint of the same device, and that the device names, are
  split." When the device reports per-outlet power and energy
  through a separate measurement endpoint linked by Power Topology,
  those sensors move to the outlet's child device too and lose
  their numeric suffix. "Multi-button remotes, bridged devices and
  composed appliances are unchanged, apart from the parts of a split
  outlet, which go to its child device."
- **Night vision, same source** ("Noteworthy improvements to
  existing integrations", Matter bullet): "Matter cameras that
  support it, like the Aqara Camera Hub G350, can switch night
  vision on, off, or to auto." The same release notes record that
  2026.11 (4 Nov) already added Matter camera two-way audio.
- **Same pattern on other transports, same source (context, not
  this slice's subject):** HomeKit accessories with more than one
  outlet or light of the same kind now get a child device per
  outlet/light, and Zigbee devices with several identical outputs
  (multi-gang switches and relays, power strips, dual dimmers and
  cover modules, dual plugs and dual valves) now get a child device
  per output. The child-device presentation is a platform-wide
  2026.12 change; the Matter leg is the one this evaluation pins.

## 2. What the spec says (CSA Device Library 1.5.1, §5.1, §16)

The definitions below are read from the CSA Matter Device Library
Specification v1.5.1, document 23-27351, Board-accepted 2026-03-16
(first-party,
`csa-iot.org/wp-content/uploads/2026/03/23-27351-009_Matter-1.5.1-Device-Library-Specification.pdf`).
Matter 1.6.1 remains the standing eHub-Pro target lock (spec §3);
nothing in this evaluation claims a 1.7 feature, and no 1.7 claim is
made anywhere in it.

### 2.1 Multi-outlet: On/Off Plug-in Unit 0x010A (§5.1)

| Device type | ID | Rev | Class | Mandatory clusters (server unless noted) |
|---|---|---|---|---|
| On/Off Plug-in Unit | 0x010A | 4 | Simple, Endpoint | Identify 0x0003 (M); Groups 0x0004 (M); On/Off 0x0006 (M); Scenes Management 0x0062 (M) |
| Dimmable Plug-In Unit | 0x010B | 5 | Simple, Endpoint | Identify 0x0003 (M); Groups 0x0004 (M); On/Off 0x0006 (M); Level Control 0x0008 (M); Scenes Management 0x0062 (M) |
| Mounted On/Off Control | 0x010F | 2 | Simple, Endpoint | Same cluster set as 0x010A; superset of On/Off Plug-in Unit |

Points that matter for the hub, all from the same Device Library read:

- **A multi-socket plug is several endpoints of one node, not a
  new device type.** The Device Library defines no "multi-outlet"
  device type. A multi-socket smart plug is a node whose endpoints
  each carry On/Off Plug-in Unit 0x010A (or Dimmable 0x010B); the
  child-device presentation is the platform's way of showing those
  endpoints, not a Matter type the hub must implement. There is
  therefore no device-type row to add for child devices — the
  candidate surface is the hub's presentation of third-party
  0x010A endpoints, and the hub must surface the **device's own**
  outlet names (semantic tags or a known label); unnamed endpoints
  stay collapsed, per the HA notes.
- **Mounted vs plug-in is a superset distinction, not a second
  type to track.** Mounted On/Off Control 0x010F (added Matter
  1.4) has identical cluster requirements to 0x010A and is marked
  its superset; permanently mounted load controllers SHALL use
  0x010F, plug-in units 0x010A. A client that meets a pre-1.4
  mounted unit may see 0x010A with revision 3 or lower; the
  Device Library gives a revision heuristic to tell them apart.
  A hub controller reads the DeviceTypeList, it does not need to
  guess.
- **Level Control is optional on 0x010A, mandatory on 0x010B.**
  On 0x010A the Level Control cluster 0x0008 is optional and, if
  present, SHALL NOT affect the actual level except through
  on/off commands. A child-device outlet that reports a level is
  a dimmable unit (0x010B), not a plain outlet.

### 2.2 Cameras: Camera 0x0142 and its composites (§16.1–§16.6)

| Device type | ID | Rev | Class | Mandatory clusters (server unless noted) |
|---|---|---|---|---|
| Camera | 0x0142 | 1 | Simple, Endpoint | Camera AV Stream Management 0x0551 (M); WebRTC Transport Provider 0x0553 (M); WebRTC Transport Requestor 0x0554 (M) |
| Video Doorbell | 0x0143 | 1 | Simple, Endpoint | Composed of Camera 0x0142 (M) + Doorbell 0x0148 (M) |
| Audio Doorbell | 0x0141 | 2 | Simple, Endpoint | Identify 0x0003 (M); Switch 0x003B (M); Camera AV Stream Management 0x0551 (M) |
| Intercom | 0x0140 | 2 | Simple, Endpoint | Camera AV Stream Management 0x0551 (M); WebRTC Transport Provider 0x0553 (M); WebRTC Transport Requestor 0x0554 (M) |
| Floodlight Camera | 0x0144 | 1 | Simple, Endpoint | Composed of On/Off Light (min 1, M) + Camera 0x0142 (1, M) |
| Snapshot Camera | §16.6 | 1 | Simple, Endpoint | Snapshot-only camera; cluster table per §16.6 (not pinned here) |

Points that matter for the hub, all from the same Device Library read:

- **A Camera device "provides interfaces for controlling and
  transporting captured media, such as Audio, Video or
  Snapshots"** (§16.1). Its element requirements pin the Camera AV
  Stream Management 0x0551 features Video, Audio, and Snapshot all
  mandatory (M), and the Zone Management 0x0550 feature
  TwoDimensionalCartesianZone mandatory (M). Optional clusters:
  Push AV Stream Transport 0x0555, Camera AV Settings User Level
  Management 0x0552, Zone Management 0x0550, Occupancy Sensing
  0x0406, Identify 0x0003.
- **A camera MAY compose with other device types on different
  endpoints** (§16.1.4), and a camera that does optical-sensor
  occupancy detection MAY expose it via an Occupancy Sensing
  cluster on the primary endpoint — but SHALL NOT add the
  Occupancy Sensor device type to that endpoint's DeviceTypeList.
  An independent occupancy sensor goes on a child endpoint as
  Occupancy Sensor 0x0107. Endpoint composition, including child
  endpoints, is therefore already the Device Library's own model
  for cameras — the HA child-device presentation and the Matter
  composition model are two views of the same endpoints, not two
  different things.
- **Night vision is NOT pinned in the Device Library 1.5.1
  read.** A text search of the document returns no match for
  "NightVision" or "Night Vision", and the Camera element
  requirements (§16.1.7) list only Video / Audio / Snapshot
  features for 0x0551. The night-vision feature and its
  attributes live in the **Application Cluster Specification**
  (Camera AV Stream Management 0x0551), which was not read for
  this slice. **UNVERIFIED in this read:** which cluster
  attribute or feature the HA on/off/auto control maps to, and
  whether it is a standardised feature or a vendor extension the
  platform surfaces. Do not pin a night-vision attribute, command,
  or enum value until that cluster-spec read happens.
- **Third-party pointer only, not a pin:** public device telemetry
  for the Aqara Camera Hub G350 (matter-survey.org, third-party)
  lists a NightVision feature on its Camera AV Stream Management
  cluster with a `NightVisionUsesInfrared` attribute. That is
  consistent with the HA notes naming the G350 as the example
  camera, but it is device telemetry, not a first-party spec read
  — used here only to say the cluster-spec read is likely to find
  a real feature, not to pin it.

## 3. What it means for eHub-Pro

- **No cast device is a multi-outlet plug.** The eHub-Pro datasheet
  product family, read live for SH11
  (`ePhysicalAI-PCB-Hardware-Designs/eConsumer_CAD_Design/smart_home/product_datasheet.md`,
  v1.0, 2026-06-03), is eThermostat, eDoorbell, eCamera-Home, and
  eSpeaker-AI — no smart plug, power strip, or multi-gang switch
  hardware. Child devices therefore imply no new cast hardware.
  The hub-side change is controller presentation, not an end
  device: a third-party multi-socket plug commissioned through
  the hub appears in Home Assistant 2026.12+ as one main device
  with a child device per named outlet, and targeting the main
  device still controls all of them.
- **The hub-app queue item inherits a naming note.** The spec's
  hub-app queue item (§4, §7) must expect that displayed names
  for split outlets are now built from the child device's name
  (e.g. `Top`, `Bottom Kettle`) instead of the main device's, and
  that device-based grouping or per-entity customisations on those
  entities may need review after the update — the same class of
  note SH11 recorded for the Matter cover device-class change.
  Entity IDs are preserved, so automations, scripts, and
  dashboards keep working.
- **Spec §8.1 UNKNOWN is now partially answered — type
  existence, not the pin.** The spec §8.1 blocker ("read the
  Matter 1.6.1 Device Library for camera/doorbell device types
  before pinning anything") was written against the R1.1 read,
  which found no Camera or Doorbell type at all. The 1.5.1 read
  in this slice finds Camera 0x0142, Video Doorbell 0x0143,
  Audio Doorbell 0x0141, Doorbell 0x0148, Intercom 0x0140, and
  Floodlight Camera 0x0144 — so the "does the type exist" half of
  the UNKNOWN is closed for both eCamera-Home and eDoorbell. The
  "pin it against 1.6.1" half is still open: the target lock is
  Matter 1.6.1 and the 1.6.1 Device Library re-read has not
  happened. This doc records candidate types from 1.5.1; it does
  not move the §8.1 pin itself.
- **eCamera-Home is already in the cast, so the camera half is a
  type pin, not a cast decision.** The spec cast (§1) lists
  eCamera-Home as a Wi-Fi 6 indoor camera end device. Its Matter
  device type was UNKNOWN; it is now candidate Camera 0x0142.
  Night vision is a capability of that camera, not a new device
  type: the hub as Matter controller would issue night-vision
  mode (on / off / auto) through the Camera AV Stream Management
  client once the cluster-spec read pins the attribute — a
  follow-on slice, not this one.
- **Commissioning is unchanged.** Child devices change
  presentation, not PASE / attestation / NOC / CASE; night vision
  changes a camera control, not commissioning. A multi-outlet
  plug or a camera commissions like any other Matter device, over
  the spec §5 flow. No new commissioning bearer, no DAC/CY1
  change, and no new dependency on the held CY1 co-design follows
  from either half of this slice. This evaluation is deliberately
  CY1-independent.

## 4. Recommendation

1. **Add candidate rows to spec §8** (device-type surface,
   follow-on slice, not this doc): Camera 0x0142, status
   candidate, for eCamera-Home; Video Doorbell 0x0143, status
   candidate, for eDoorbell; and a child-device presentation note
   for third-party On/Off Plug-in Unit 0x010A endpoints (no new
   type row — presentation only). The rows record controller
   surface and cast types; the cast (§1, §4) is otherwise
   unchanged.
2. **Sequence it after the Matter stack exists.** Spec §8 records
   the Matter stack row as OPEN (no stack shipped). Camera
   control (WebRTC 0x0553/0x0554 client + Camera AV Stream
   Management 0x0551 client) and child-device presentation are
   client-surface additions on top of a working controller, not
   first slices. Rough size once the controller exists: **S**
   (spec rows + child-device presentation + night-vision mode
   client after the cluster-spec read). No size is claimed for
   the Matter stack itself.
3. **Follow-on read before any night-vision code:** read the
   Matter 1.5.1 Application Cluster Specification for the Camera
   AV Stream Management 0x0551 NightVision feature and its
   control attribute, and the Matter 1.6.1 Device Library for the
   §8.1 pin. Until both reads land, night vision stays a
   candidate control, not a pinned attribute.
4. **Home repo per piece:** eNet — spec §8 rows and this
   evaluation (this doc); eos / eNet — Camera AV Stream
   Management + WebRTC client implementation when the Matter
   stack lands; EoSim — a multi-outlet plug commissioning /
   child-device sim scenario as a later slice (the H4 Thread
   border-router + Matter commissioning sim is the pattern).
5. **Privacy note (judgment, not a cited claim):** cameras are
   privacy-relevant — night vision changes what is recorded in
   the dark. The Device Library read for this slice states no
   privacy requirements. A controller-only surface, as
   recommended here, only issues the mode a certified device
   already implements; any future eCamera-Home recording,
   storage, or retention work needs its own privacy review before
   it is specified. Do not build a recording or cloud-upload
   surface on the back of this evaluation.
6. **Do not build a multi-outlet plug end device** (smart-plug /
   power-strip hardware, or a cast addition) until a named product
   need exists and a cast decision is taken. That decision is a
   future slice, not this one.

## 5. What it does NOT change (non-goals)

- Target versions: Matter 1.6.1 / Thread 1.4 target lock (spec §3)
  stands; no 1.7 claim is made.
- Certification: no Matter certification is claimed for any type,
  per the SH11 backlog rule and spec §10. Candidate rows are
  design targets, not certified claims.
- Cast, hub hardware (NXP i.MX 8M Mini), radio pin (ESP32-C6,
  §8.2), Thread border router, Zigbee bridge, voice split (§9),
  cloud chain (§7): all unchanged.
- Commissioning flow (§5) and DAC / CY1: unchanged; this
  evaluation has no CY1 dependency.
- Spec §8.1 doorbell/camera UNKNOWN: **partially answered by
  this slice** (type existence confirmed from Device Library
  1.5.1 — see §3), but the 1.6.1 Device Library re-read for the
  pin itself is still open. The UNKNOWN is not closed until
  that re-read lands.

## 6. Sources

| Claim | Source (first-party unless noted) |
|---|---|
| HA 2026.12.0 stable 2 Dec 2026; Matter child devices for multi-outlet products; scope (On/Off Plug-in Unit only, named endpoints only); entity-ID preservation; main-device control still controls children | Home Assistant release notes 2026.12, `home-assistant.io/blog/2026/12/02/release-202612` ("Backward-incompatible changes", Matter bullet) |
| HA 2026.12 Matter camera night vision on/off/auto; Aqara Camera Hub G350 as example; 2026.11 Matter camera two-way audio | Same release notes ("Noteworthy improvements to existing integrations", Matter bullet) |
| HA 2026.12 child devices on HomeKit and Zigbee (context) | Same release notes ("Backward-incompatible changes", HomeKit / Zigbee bullets) |
| On/Off Plug-in Unit 0x010A / Dimmable 0x010B / Mounted On/Off Control 0x010F; mandatory clusters; superset + revision heuristic | CSA Matter Device Library Specification v1.5.1, doc 23-27351, Board-accepted 2026-03-16, §5.1–§5.3 |
| Camera 0x0142 / Video Doorbell 0x0143 / Audio Doorbell 0x0141 / Intercom 0x0140 / Floodlight Camera 0x0144; mandatory clusters; Video/Audio/Snapshot features M; camera endpoint composition incl. child endpoints | Same Device Library, §16.1–§16.6 |
| eHub-Pro cast has no multi-outlet plug hardware; eCamera-Home is a Wi-Fi 6 indoor camera end device | eHub-Pro product datasheet, `ePhysicalAI-PCB-Hardware-Designs/eConsumer_CAD_Design/smart_home/product_datasheet.md` v1.0, 2026-06-03, Product Family table (read live 2026-12-05, SH11) |
| Matter 1.6.1 / Thread 1.4 target lock; spec §8 gap map; §8.1 cluster pins + UNKNOWN | eHub-Pro spec ([ehub-pro-spec.md](ehub-pro-spec.md) §3, §8, §8.1) |
| G350 NightVision feature + NightVisionUsesInfrared attribute | **Third-party telemetry, not first-party verified** (matter-survey.org device page) — pointer only, not a pin |
| Night-vision cluster attribute / command / enum mapping | **UNVERIFIED** — lives in the Application Cluster Specification (Camera AV Stream Management 0x0551), not read in this slice; the Device Library 1.5.1 contains no "NightVision" / "Night Vision" text |

— av_mando
