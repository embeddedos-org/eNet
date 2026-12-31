# DNS resolver hardening — malformed-query requirements and test vectors

**Status:** requirements note for the DNS resolver in `eos`
(`eos/net`). eNet is a docs-only repo — the resolver does not live
here; this note is the contract its implementers and reviewers work
against. **Pattern source:** CVE-2015-5477 (ISC BIND, TKEY query
DoS, added to CISA KEV 2026-10-08): a single crafted query of an
unusual type reached an `assert` and killed the server. The resolver
equivalent for EoS is: **no wire input may assert, abort, panic, or
hang the resolver — malformed queries are dropped, never fatal.**

## Requirements

1. **Unknown or unusual QTYPEs are data, not errors of state.**
   A query for a type the resolver does not implement (including
   TKEY, type 249) is answered with an appropriate rcode (NotImp /
   FormErr) or dropped per local policy — it must never reach a
   code path that assumes the type is known.
2. **No assertion on wire-controlled values.** Header counts,
   label lengths, name compression pointers, and section sizes all
   come from the packet. Bounds are checked with ordinary error
   returns; `assert`/panic on any of them is a defect of the
   CVE-2015-5477 class.
3. **Compression pointers must terminate.** Pointer loops and
   pointers outside the packet are rejected; total name-expansion
   work per packet is bounded.
4. **Truncation is routine.** A packet shorter than its header
   claims, or cut mid-question/mid-record, is dropped whole — never
   parsed partially into resolver state.
5. **Oversized label chains are bounded.** Names are expanded
   against the 255-octet DNS limit; anything beyond is malformed
   and dropped, without allocating attacker-sized buffers.

## Test vectors (adopt verbatim as resolver tests in `eos`)

| # | Input | Expected behaviour |
|---|---|---|
| DNSV-01 | Well-formed A query for a known name | Normal resolution (control) |
| DNSV-02 | Query with QTYPE = 249 (TKEY), otherwise well-formed | Rcode NotImp/FormErr or policy drop; resolver alive, next query (DNSV-01) still resolves |
| DNSV-03 | Query with QTYPE = 0 and QTYPE = 65535 | Same as DNSV-02 — no type is special-cased into a crash |
| DNSV-04 | Header claims QDCOUNT = 1, packet ends inside the question | Dropped whole; no state change; resolver alive |
| DNSV-05 | Question name is a compression pointer to itself | Rejected; expansion terminates; resolver alive |
| DNSV-06 | Compression pointer beyond the packet end | Rejected; resolver alive |
| DNSV-07 | Label chain expanding past 255 octets | Rejected as malformed; no oversized allocation |
| DNSV-08 | Response with ANCOUNT larger than the packet carries | Dropped; cache unchanged (no partial poisoning) |
| DNSV-09 | Packet shorter than the 12-octet header, including an empty one | Dropped; resolver alive |
| DNSV-10 | Two compression pointers that point to each other | Rejected; expansion terminates; resolver alive |
| DNSV-11 | Label length octet with the reserved top bits `01` or `10` (for example 0x40, 0x80) | Rejected as malformed; not read as a length |
| DNSV-12 | Response record whose RDLENGTH runs past the packet end | Dropped whole; cache unchanged |

Name the tests after the ids (`DNSV-01`…), so that a result can be
traced to its row.

"Resolver alive" in every row means: the process/task continues and
a following control query resolves correctly — the regression these
vectors exist to pin is a resolver that dies or wedges on the first
crafted packet.

## Relationship to the KEV gate

This note is the eNet-side disposition for the Oct 8 KEV batch's
BIND entry: the vulnerable component (BIND) is not in the org, but
the *pattern* — one crafted query type reaching an assertion — is
exactly what a small resolver must be tested against. The stack's
KEV doc records the component disposition; this note records the
pattern work.
