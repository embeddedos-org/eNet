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

Reconciliation with the existing eHub-Pro pins: this is the same
shape already pinned for the hub — the ESP32-C6 is the certified
platform for the Thread border router + Zigbee bridge bearer,
with the hub SoC staying the NXP i.MX 8M Mini
([ehub-pro-spec.md](ehub-pro-spec.md), pin refresh 2026-11-21).
But the bring-up contract is explicit that coexistence on that
one chip is **unverified, not solved**: the C6 Zigbee coordinator
firmware, its coexistence with the Thread RCP role, and the
channel/time-share policy are an open follow-up, and no Zigbee
coordinator behaviour is asserted yet
([ehub-pro-c6-radio-bringup.md](ehub-pro-c6-radio-bringup.md) §7).
So multipan here is a design assumption to design *for*, not a
claim that EoS or eHub-Pro has validated it; the ESP-IDF example
above shows the pattern ships elsewhere and transfers no
validation to our radio, firmware, or channel plan. One radio,
two protocols also means time-shared, never simultaneous on the
same channel.

Key-material separation is part of the same assumption: sharing a
radio must not merge trust domains. Thread network key/dataset,
Zigbee network and trust-centre link keys, and Matter fabric
keys/NOCs and the DAC attestation private key are separately
generated, stored, scoped, rotated, and revoked, so compromise
or rotation in one domain exposes none of the others. Long-lived
identity material (above all the DAC private key) belongs in a
secure element where the hardware provides one — separate slots
and access policies per domain — and is never exportable to
builder/host tooling. The bridge translates application
semantics between Zigbee and Matter; it does not pool their keys.

## 2. Target the controller-implemented Matter subset, not paper

The bundle's spec target remains Matter 1.6.1: that baseline is
locked, not unverified — target lock 2026-10-30 in
[home-systems-plan.md](home-systems-plan.md) (CSA Core
Specification document 23-27349, accepted by the CSA Board
2026-09-16). But
**publication is not controller or device support**. The claimable
subset for any future EoS device is the device types and clusters
controllers actually implement (today, roughly the 1.4/1.5 device
types), verified per controller — not 1.6.1 paper features.
Joint Fabric, NFC commissioning, and partitioned CRLs are not
dependencies to build on until controllers ship them.

Evidence status: only the controller-lag picture — which 1.6.1
features controllers actually implement, Joint Fabric included —
is **UNVERIFIED** (secondary source, Dec 7:
https://iown.city/en/glossary/matter-smart-home-standard/); the
locked 1.6.1 baseline above is not in question. The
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
— wired relay/blind control offered in Thread and Wi-Fi variants
— rather than a long tail of unrelated device types.

Closure is the exception, and this note follows the decision
already taken in
[ehub-pro-closure-eval.md](ehub-pro-closure-eval.md): adopt
Closure only as a candidate **controller** surface (Closure
Controller 0x023E) for third-party garage doors, gates, and roof
windows, and do **not** add a Closure end device to the eHub-Pro
cast. No Closure end device is built until a named product
exists in the CSA ledger *and* a cast decision is taken (with
the safety review that eval requires before any end-device work
in this category: obstruction handling, calibration, fail-safe
state). So closure/cover semantics belong in this profile as
controller-side contract for third-party devices — not as an
end-device commitment, and not "from the first device". The HA
2026.12 support above is evidence for that controller surface,
nothing more.

## 4. Builder/host tooling is inside the trust boundary

ESPHome's next stable release was **scheduled** for Dec 16 —
after this note's date, so at writing it is **UNVERIFIED /
scheduled, not published**, and nothing below relies on it. The
same applies to beta notes dated Dec 16 (ESP-IDF 6.1.1 default,
entity-key hashing, OpenThread `poll_period` cap, Zigbee battery
reporting/refactor): future-dated preview material, to be
re-read and re-labelled only once the stable release actually
publishes. They are not cited here as published evidence.
Separately, ESPHome 2026.11.3 / 2026.12.0b3 shipped a critical
security update for orjson flaws in the **Device Builder — host
tooling, not device firmware**; the fix is to update the builder,
with no reflash (first-party:
https://esphome.io/blog/2026/12/11/critical-security-update-in-esphome-2026-11-3/).
Home Assistant 2026.12.2 (above) similarly fixed critical orjson
flaws host-side.

Design consequence: the config builders, flashers, and
commissioning helpers themselves are **eBuild subcommands** —
tooling lives with the build tool, not in eNet. eNet keeps the
profile/contract only: it states the requirements those eBuild
subcommands must satisfy, and owns no builder/flasher
implementation. Writing firmware to a device is a separate step with
a separate authority: the proposed EoS design (contract EC09, ADR-205
decision 6) wants one programming owner, not chosen yet, so an eBuild
subcommand asks that owner to program a device and does not become a
second one. The contract requirement from this section: the
eBuild home subcommands must **pin and audit their JSON stack**
— exact versions, CVE watch, update path that does not require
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

- Controller lag against the locked Matter 1.6.1 baseline —
  which features (Joint Fabric included) controllers actually
  implement (§2). The baseline itself is locked (CSA 23-27349)
  and is not unverified.
- Thread/Zigbee multipan coexistence on the eHub-Pro ESP32-C6 —
  coordinator firmware, RCP coexistence, channel/time-share
  policy (§1, bring-up contract §7).
- ESPHome Dec 16 stable/beta material — scheduled/future-dated
  at writing, not published evidence (§4).
- Dec 2 Matter-over-Thread lock certification details (§2).
- Hue/Apple Home scope and Alexa+ Update 12 (§5).
- Whether OpenThread/Zephyr-home/CSA-spec movement since Dec 4 is
  truly nil — absence in the Dec 11 research sweep, not proof of
  no movement.

Sources are the 2026-12-11 research brief §3; first-party vs
secondary status is labelled inline above and must be preserved
when citing this note.

— av_mando
