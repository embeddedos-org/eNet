# Trust zones of the bridge and agent-surface notes

**Status:** proposed. The bridge and agent-surface notes are older than
the EoS v10.2.1 design. This note places their roles in its trust zones
(ADR-207) and names the rules that follow. The design is proposed and
still in review (embeddedos-org/.github#44). Nothing here is implemented.

## Zones used here

| Zone | Who runs there |
|---|---|
| Z0 | The device controller. It owns its outputs |
| Z1 | Trust, policy and audit (eSec) |
| Z2 | Restricted local services, such as the MQTT broker |
| Z3 | Agents, MCP and third-party code |
| Z4 | Maintenance and update |
| Z5 | Engineering, CI and lab |
| Z6 | Site, fleet and cloud administration |

## Roles

| Role | Note | Zone |
|---|---|---|
| Device MQTT client (`eos/net`) | [mqtt-broker-hardening.md](mqtt-broker-hardening.md) | Z0 |
| MQTT broker | [mqtt-broker-hardening.md](mqtt-broker-hardening.md) | Z2 |
| mcp2mqtt, mcp2tcp, modbus-mcp, mcp2serial | [device-bridges.md](device-bridges.md), [mcp-bridge-evaluation.md](mcp-bridge-evaluation.md) | Z3 |
| Bench broker and stub endpoint of the trials | [mcp-bridge-trial-plan.md](mcp-bridge-trial-plan.md) | Z5 |
| embedded-debugger-mcp, xds110_mcp_server | [device-bridges.md](device-bridges.md) | Z5 only |
| Hub MCP server | [ehub-pro-agent-surface.md](ehub-pro-agent-surface.md) | Z3 |
| Hub cloud backend | [ehub-pro-agent-surface.md](ehub-pro-agent-surface.md) | Z6 |

## Rules that follow

1. **No direct route to an output (ADR-207 decision 2).** A bridge call is
   a request. eFlow and eSec decide whether it is allowed, and the device
   controller checks mode, sensor state, bounds, epoch and deadline
   itself. This holds for the "one non-safety write topic" of the
   mcp2mqtt trial, for `set_params` of the hub server, and for Modbus
   writes. A topic access rule alone is not enough.
2. **Admission to Z3 (EI14).** Before it is part of a product profile, a
   bridge needs its own identity, a tool allowlist, no ambient
   credentials, budgets for tokens, spend, time and device use, and tests
   of its boundary. The provenance checklist in
   [mcp-bridge-evaluation.md](mcp-bridge-evaluation.md) covers identity,
   allowlist and credentials. It does not cover budgets or boundary tests.
3. **No irreversible operation by an agent (ADR-205 decision 9).** An
   autonomous agent does not program, erase, set fuses or sign. For the two
   debug-probe bridges this leaves inspection. "Flash" in the bridge table
   means a step that a person starts and approves.
4. **Debug probes stay in the lab.** A probe reaches memory and registers
   directly, past every check of rule 1. The debug-probe bridges are not
   part of a gateway or product profile.

## Open

- Rule 1 depends on Z1, which has no implementation. Until it has one, a
  bridge that writes can run only on a bench.
- Who owns protocol bridges behind MCP is an open decision of the design
  (OD-13).
