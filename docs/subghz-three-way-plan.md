# Sub-GHz three-way plan

Date: 2026-10-07. Sibling to [`lorawan-study.md`](lorawan-study.md) and
[`matter-thread-note.md`](matter-thread-note.md).

## The three lanes

Sub-GHz IoT is splitting into three standards lanes, and eNet needs a
position on all three:

1. **Wi-Fi HaLow (802.11ah)** — long-range Wi-Fi for IP-native sensor
   networks; simplest application-layer story.
2. **Thread Sub-GHz** — Thread's 802.15.4 radio moved down from 2.4 GHz;
   Mesh over IP for smart-home/industrial.
3. **Zigbee "Suzi"** — the CSA's brand for 802.15.4 sub-GHz (EU 868 /
   NA 915 MHz). Certification opened in 2026; already shipping in products
   (pierregode/ragnar, Sept 26).

## The design question: coexistence

HaLow and Suzi share the same 868/915 MHz bands. Running both stacks on one
device — or in one deployment — is not a free lunch. Required before eNet
commits to a dual-stack story:

- **Duty-cycle accounting** per band/region (EU 868 has strict duty-cycle
  caps; NA 915 has dwell-time rules).
- **Channel planning** so HaLow's wider channels don't deafen Suzi/Thread
  reception.
- **Interference testing in EoSim** — simulate the mixed-band environment
  before it is built (pairs with the M5Stack SX1262 radio platform def).

## Open follow-up: Apple's October 13 event

This plan was to be revisited after Apple's home event of 2026-10-13. The
event has passed, and its outcome has not been checked against Apple's own
pages or recorded here. The question to answer: do the products announced
there act as Thread border routers? If they do, the **Thread Border Router
story becomes table stakes** for any eNet smart-home positioning.
