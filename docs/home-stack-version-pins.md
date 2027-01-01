# Home-stack version pins — Matter / Thread target contract

Status: **target contract only. eNet implements none of this yet** — this
repository is a design record with no networking code (see
[matter-thread-note.md](matter-thread-note.md) and
[home-systems-plan.md](home-systems-plan.md)). Nothing below is a support,
certification, or compatibility claim. The pins exist so that design,
simulation, and commissioning work all aim at the same versions instead of
each slice doing its own version archaeology. Advances CONN3 / HM6.

## The pins

```json
{
  "matter_spec": "1.6.1",
  "matter_sdk": "v1.6.1.0",
  "thread": "1.4",
  "matter_next": {"version": "1.7", "status": "draft-only", "claim": "none"},
  "certification_prerequisites_status": "UNVERIFIED-secondary"
}
```

| Item | Pin | Basis |
| --- | --- | --- |
| Matter core specification | **1.6.1** (2026-09-16) | CSA first-party: <https://csa-iot.org/wp-content/uploads/2026/09/23-27349-012_Matter-1.6.1-Core-Specification.pdf> |
| Matter SDK (connectedhomeip) | **v1.6.1.0** | First-party repo: <https://github.com/project-chip/connectedhomeip/issues/76247> |
| Thread | **1.4**, including credential sharing (below) | Thread Group first-party white paper: <https://www.threadgroup.org/Portals/0/Documents/Thread_1.4_Features_White_Paper_September_2024.pdf> |
| Matter 1.7 | **Draft only — no claim** | No 1.7 specification was found from a CSA first-party source in the 2027-01-01 sweep; 1.7 data-model material in the SDK repo is untagged/draft (connectedhomeip issue above) |

These pins restate and make machine-checkable the target lock already
recorded in [home-systems-plan.md](home-systems-plan.md) and
[matter-thread-note.md](matter-thread-note.md); where those notes and this
file disagree, this file is the pin of record and the disagreement is a bug
to fix in the same change that notices it.

## What the pinned versions commit the design to

- **NFC commissioning (Matter 1.6).** Matter 1.6 adds NFC commissioning
  with the full exchange possible before the device is powered, alongside
  the existing bearers. Commissioning design and simulation must treat NFC
  as a first-class bearer option, not an afterthought. CSA first-party:
  <https://csa-iot.org/newsroom/matter-1-6-enables-more-intuitive-setup-multi-ecosystem-experiences-and-context-driven-control/>
- **Joint Fabric (Matter 1.6).** The same CSA announcement covers Joint
  Fabric multi-admin sharing. Sharing design must assume a device can be
  shared across ecosystems through Joint Fabric, and must name the exact
  subset actually implemented before any ecosystem claim is made (the rule
  in [home-profile.md](home-profile.md)).
- **Thread 1.4 credential sharing.** Sharing a Thread network follows the
  Thread Group flow: a one-time passcode is used to derive an ePSKc, a DTLS
  session is established with it, and the operational dataset is
  transferred over that session. The passcode is deleted when sharing ends
  or times out — a timed-out or completed share must leave no reusable
  passcode behind. Any eNet/eApps sharing UX must expose the timeout and
  passcode-deletion states explicitly rather than failing silently.
- **Matter 1.7 stays draft-only.** No design, simulation vector, or
  document in this repo may present 1.7 behaviour as a target or a claim
  until a CSA first-party 1.7 specification exists and this pin is bumped.
  Provisional material (for example draft data-model files, or features
  marked provisional in the 1.6.1 IDL) may be noted as provisional only.

## Certification prerequisites — UNVERIFIED (secondary)

Before any Matter or Zigbee certification or logo claim, prerequisites
reported by secondary sources include CSA membership, a Vendor ID, a
Distributed Compliance Ledger (DCL) entry, and the relevant transport
certification: <https://www.spilma.com/en/guides/matter-certification>

This paragraph is **UNVERIFIED secondary** reporting. It is recorded so the
prerequisites are not forgotten, not as authority: verify each item
against a CSA first-party source before relying on it, budgeting for it,
or repeating it as fact. Until then, and until a product actually passes
certification, eNet makes no certified-product claim of any kind.

## Changing a pin

A pin changes only in a pull request that, in the same commit:

1. cites the first-party source for the new version (CSA for Matter,
   Thread Group for Thread, the connectedhomeip repo for the SDK);
2. updates the machine-readable block above, this prose, the README and
   `llms.txt` indexes if their wording names a version, and
   `llms-full.txt`;
3. keeps `ci/test_home_stack_pins.py` green — it parses the block, checks
   the prose still names the pinned versions and the flows above, and
   fails on any 1.7 support-claim wording.

Ecosystem movement (a controller or SDK shipping newer features early) is
a reason to review a pin, never by itself a reason to bump one.

— av_mando
