# MQTT topics, envelope and results — what eNet takes from the EoS design

**Status:** proposed. This note records what the EoS v10.2.1 design
assigns to the MQTT lane, so that eNet's design record and `eos/net`
work from the same text. The source is `docs/ecosystem/architecture.md`
§5.2 in embeddedos-org/.github, which is itself proposed and still in
review (embeddedos-org/.github#44). If they differ, the source wins.

Nothing here is implemented. In `eos/net`, MQTT connect and disconnect
work on host builds; publish, subscribe and the receive loop return
`-1` (eos#268).

## Topics

```text
eos/v1/{site}/{device}/{class}
```

| Class | Carries |
|---|---|
| `state` | Reported state |
| `desired` | Desired state |
| `telemetry` | Measurements; a newer one replaces an older one |
| `events` | Events that must not be lost |
| `requests` | Requests to a device |
| `results` | Results of requests |
| `health` | Health of the device |

- Identifiers are checked and have a length limit before they are used
  in a topic. An identifier never contains `/`, `+` or `#`: these would
  change the topic levels and with them the access rules.
- Topics and logs contain no secrets.
- The access rules in
  [mqtt-broker-hardening.md](mqtt-broker-hardening.md) apply. Its vectors
  use `fleet/device-a/#` as an example of a granted prefix. In this scheme
  the same grant is `eos/v1/{site}/{device}/#`.

## Envelope

Devices speak MQTT 3.1.1, which has no message expiry and no correlation
data. Both travel in the payload, in the EC10 envelope (observation,
request, result).

| Need | Where it is in MQTT 5 | Where it is here |
|---|---|---|
| Expiry | Message Expiry Interval | EC10 envelope |
| Matching a result to its request | Correlation Data | EC10 envelope |
| Sender, epoch, sequence, time | not defined | EC10 envelope |

A gateway may use MQTT 5 between its own services. It must not move
expiry or correlation out of the envelope, because the device cannot
read MQTT 5 properties. `eos/net` is the only MQTT client on a device.

## Results (EC17)

A broker acknowledgement means that the broker has the message. It does
not mean that a device received the request, accepted it or carried it
out. Only a message in the `results` class says that.

Statuses: `received`, `authorized`, `accepted`, `executing`, `completed`,
`rejected`, `expired`, `outcome_unknown`.

`outcome_unknown` is a real answer. The sender uses it when a request may
have been carried out but no result arrived. It reads the actual state
first and never repeats the request blindly.

## Time (EC18)

- Local deadlines use a monotonic clock. Wall-clock time is used for
  audit and certificate expiry, with its uncertainty stated.
- After a restart a device starts a new epoch, reads its actual state and
  treats earlier handles and leases as expired. A request from an earlier
  epoch is rejected.
- Queues for offline operation have a fixed bound and drop duplicates.

## Open

- The EC10 envelope for MQTT has no published schema yet, and EC17 and
  EC18 have none at all (contract index in embeddedos-org/.github#44).
- Bounds (identifier length, queue size, expiry) are not set by the
  design. They belong to the implementation work in eos#268.
