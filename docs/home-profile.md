# eNet home profile — design assumptions (HM1, 2026-12-11)

Status: **design-assumption note only. EoS does not implement this
profile yet** — no Matter stack, no Thread stack, no Zigbee
coordinator/bridge, and no Alexa/Google/Apple endpoint ships today
(see [home-systems-plan.md](home-systems-plan.md) and
[matter-thread-note.md](matter-thread-note.md), which this note
narrows, not replaces). Nothing below is a support, certification,
or compatibility claim. It records what a future home bundle should
assume so early design choices do not paint it into a corner.

## 1. One radio, multipan: Thread+Matter *and* a Zigbee bridge

Assume a single 802.15.4 radio shared by Thread (carrying Matter)
and Zigbee, not a Thread-only design. Thread/Zigbee coexistence is
the shipped pattern elsewhere: ESP-IDF v6.1.1 documentation ships
`ot_zb_multipan` (OpenThread + Zigbee sharing one 802.15.4 RCP),
alongside `ot_br` (border router) and `ot_rcp` (first-party:
https://docs.espressif.com/projects/esp-idf/en/stable/esp32/api-reference/network/esp_openthread.html).
CSA listings likewise keep bridging the installed Zigbee base into
Matter rather than abandoning it — e.g. Sonoff Zigbee Bridge Ultra
and NSPanel Pro are listed as Matter-enabled Zigbee gateways
(first-party listings, undated:
https://csa-iot.org/csa_product/zigbee-bridge-ultra/ and
https://csa-iot.org/csa_product/nspanel-pro/).

Design consequence: radio scheduling, channel choice, and the
border-router/coordinator roles must be designed for coexistence
from the start; a Thread-only first cut that assumes exclusive
radio ownership would need rework to add the bridge later.

## 2. Target the controller-implemented Matter subset, not paper

The bundle's spec target remains Matter 1.6.1 per the existing
target lock in [home-systems-plan.md](home-systems-plan.md), but
**publication is not controller or device support**. The claimable
subset for any future EoS device is the device types and clusters
controllers actually implement (today, roughly the 1.4/1.5 device
types), verified per controller — not 1.6.1 paper features.
Joint Fabric, NFC commissioning, and partitioned CRLs are not
dependencies to build on until controllers ship them.

Evidence status: the 1.6.1 baseline / controller-lag picture is
**UNVERIFIED** (secondary source, Dec 7:
https://iown.city/en/glossary/matter-smart-home-standard/); the
rule above is deliberately robust to that uncertainty — target
what controllers demonstrably implement, whichever spec revision
that turns out to be. A Matter-over-Thread lock reportedly
certified Dec 2 against Matter 1.4 (CSA265XKMAT57096-24) is
likewise **UNVERIFIED** (secondary reporting of a CSA listing;
certification is not launch, and no price/availability was
reported: https://homekitnews.com/2026/12/06/global-link-motorhome-smart-lock-gains-matter-over-thread-certification/)
— noted only as consistent with controllers certifying against
older revisions than the newest published spec.

## 3. Reference device shape: closures, wired relay/blind control

Home Assistant 2026.12 (Dec 2, final 2026 release; 2026.12.2
security patch Dec 10) supports Matter 1.5 closure devices —
garage doors, gates, roof windows — as covers (first-party:
https://www.home-assistant.io/blog/2026/12/02/release-202612 and
https://www.home-assistant.io/blog). The same release coverage
notes WAGO joining Works with Home Assistant with six Matter
devices: Thread or Wi-Fi relays/blind controls (first-party HA
blog, above).

Design consequence: the certified-device shape a future eNet
smart-home bundle should mirror is **one function, two transports**
— wired relay/blind (and closure) control offered in Thread and
Wi-Fi variants — rather than a long tail of unrelated device
types. Closure/cover semantics (position, obstruction, safety
interlocks) belong in the profile from the first device, not as a
later add-on.

## 4. Builder/host tooling is inside the trust boundary

ESPHome's stable release is gated to **Dec 16** (first-party Open
Home calendar: https://contributors.home-assistant.io/community/reference/events/).
Its beta notes (dated Dec 16, marked beta) default ESP32 builds to
**ESP-IDF 6.1.1** + Arduino 4.0.0, make entity keys an FNV-1 hash
of the raw name (update Home Assistant to >=2026.9.0 first), cap
OpenThread MTD `poll_period` at 2h, and add Zigbee battery
reporting plus an ESP32 Zigbee refactor (first-party:
https://beta.esphome.io/blog/2026/12/16/esphome-2026-12/).
Separately, ESPHome 2026.11.3 / 2026.12.0b3 shipped a critical
security update for orjson flaws in the **Device Builder — host
tooling, not device firmware**; the fix is to update the builder,
with no reflash (first-party:
https://esphome.io/blog/2026/12/11/critical-security-update-in-esphome-2026-11-3/).
Home Assistant 2026.12.2 (above) similarly fixed critical orjson
flaws host-side.

Design consequence: eNet home tooling (config builders, flashers,
commissioning helpers) must **pin and audit its JSON stack** —
exact versions, CVE watch, update path that does not require
reflashing devices — with the same discipline as on-device code.
A builder compromise reaches every device it provisions, so
"host-side" does not mean "out of scope".

## 5. Per-ecosystem claim-subset rule

Even flagship integrations ship partial: Philips Hue wired Secure
cameras/doorbell reportedly gained Apple Home live view and
notifications on Dec 8 with **no** HomeKit Secure Video, and
battery models excluded — **UNVERIFIED** (secondary-convergent:
https://www.macrumors.com/2026/12/10/philips-hue-cameras-doorbell-with-apple-home/).
Alexa+ "Update 12" multi-action smart-home commands (Dec 7) are
likewise **UNVERIFIED** (secondary roundup only, no Amazon
first-party read: https://homeautomationweekly.com/archive).
Google Home's Gemini "Saved Info" memory is first-party
documented but narrowly gated (US English, Google Home Premium,
Voice Match + personal results, adults only, retained 12 months
after subscription ends:
https://support.google.com/googlehome/answer/7536723).

Rule: **every ecosystem claim names its exact subset** — device
type, clusters/features, transport, and known exclusions — per
ecosystem (Home Assistant, Apple Home, Google Home, Alexa,
SmartThings). "Works with X" without the subset is not a claim
this project makes, for cameras or anything else.

## UNVERIFIED register for this note

- Matter 1.6.1 baseline and Joint Fabric controller status (§2).
- Dec 2 Matter-over-Thread lock certification details (§2).
- Hue/Apple Home scope and Alexa+ Update 12 (§5).
- Whether OpenThread/Zephyr-home/CSA-spec movement since Dec 4 is
  truly nil — absence in the Dec 11 research sweep, not proof of
  no movement.

Sources are the 2026-12-11 research brief §3; first-party vs
secondary status is labelled inline above and must be preserved
when citing this note.

— av_mando
