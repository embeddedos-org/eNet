# eHub-Pro agent surface — vendor MCP server over a self-hosted cloud (SH12)

**Status:** design note (2026-12-02). Scopes how an agent reaches the
eHub-Pro hub's own devices — the shape of the surface only, not the
implementation and not the cloud vendor.

Pattern: Espressif RainMaker Neo (open-sourced Aug 2026, Apache 2.0):
a vendor MCP server deployed with the backend, the assistant acting
only within the signed-in user's permissions. Adapted here to the hub
and to the org's self-hosted direction.

## Where this sits

- Layer: MCP. The server wraps the hub's device-control API — the
  hub's own Matter/Thread/Zigbee control surface underneath. The MCP
  server is a client of that API, not a second control plane.
- Relation to the bridge lane: the bridge lane
  ([`mcp-bridge-evaluation.md`](mcp-bridge-evaluation.md),
  [`mcp-bridge-trial-plan.md`](mcp-bridge-trial-plan.md)) puts
  *protocols* behind MCP — mcp2mqtt first. This server is different:
  it puts the *hub's own devices* behind MCP, through the hub's
  cloud backend. That backend does not exist yet: the cloud chain
  waits on MQTT in eos (spec §7) and on the hosting choice below.
  The two meet at the gateway.
- Seam: integrating/shipping + after shipping. No agent surface
  exists for the hub today; the bridge lane covers protocol bridges,
  not the hub's own devices.

## Tool set — five tools, Neo-narrow

Mirror Neo's five-tool narrowness. The server exposes exactly:

| Tool | Does | Does not do |
|---|---|---|
| `list_devices` | List the signed-in user's devices, with current state | — |
| `list_groups` | List the user's groups/rooms | — |
| `set_params` | Set a device parameter (on/off, level, mode) | Add, remove, or rename devices |
| `list_schedules` | List schedules on the user's devices | Report past usage |
| `set_schedule` | Create/update a schedule | — |

Rules carried over from Neo: the assistant acts only within the
signed-in user's permissions — a device the user cannot see is a
device the tool cannot touch. No tool adds, removes, or renames
devices, changes groups, or reports past usage; those stay in the
hub app / admin surface. Commissioning is out of scope: Matter
commissioning stays on the BLE/PASE bearer
([`ble-commissioning-audit.md`](ble-commissioning-audit.md)). The
agent surface never commissions; it only operates commissioned
devices.

## Auth model — per-user permissions

- Identity: the signed-in user, not the hub. The cloud holds the
  user-to-device permission map; the hub enforces the same map
  locally for Matter-local control
  ([`ehub-pro-voice-split.md`](ehub-pro-voice-split.md)).
- Hub-local vs cloud identity: the hub knows devices by fabric
  identity (Matter fabric, Thread network, Zigbee coordinator);
  the cloud knows them by user account. The mapping lives in the
  cloud, and the hub must keep operating without the cloud for
  local control — the cloud is a remote surface, not the hub's brain.
- Credential isolation follows the bridge lane's broker rule: the
  server holds cloud credentials; the agent never does.

## Self-hosted cloud choice — no default pick

Neo is AWS serverless in the user's own account. This note does NOT
pick AWS by default. The choice is between the org's self-hosted
gateway direction (Klavis Strata selected 2026-10-05, not yet stood
up — the server deploys beside the gateway, credentials stay in org
infrastructure) and Neo's AWS-serverless reference, the latter only
if the self-hosted gateway cannot carry the hub's cloud workload,
and then as a deliberate vendor choice, not a default. Either way
the server is deployed with the backend it serves — never as a
third-party service holding user credentials.

## Dependency — CY1 DAC provisioning (noted, not solved)

Device identity for the cloud's per-user permission model depends on
CY1 (DAC provisioning): the cloud cannot attribute a device to a
user until the device carries a provisioned identity. CY1 is blocked
on CY5 (PQC readiness). Noted here; not designed here.

## What this note does NOT decide

- Implementation: language, framework, or server code.
- Cloud vendor: AWS or self-hosted is a separate decision (above).
- The hub device-control API itself: that is the API layer's job;
  this server is its MCP wrapper.
- Schedule semantics beyond Neo's: what a schedule may drive is the device-control API's contract, not this note's.

## Dependencies

- SH9 C6 bring-up contract (landed, eNet #22, 2026-11-24).
- Target lock: Matter 1.6.1 / Thread 1.4 ([`ehub-pro-spec.md`](ehub-pro-spec.md) §3).
- mcp2mqtt bridge trial — the bridge lane this server sits beside.
- CY1 DAC provisioning — device identity for per-user permissions.

## Cross-references

- [`mcp-bridge-evaluation.md`](mcp-bridge-evaluation.md) · [`mcp-bridge-trial-plan.md`](mcp-bridge-trial-plan.md) — the bridge lane.
- [`ehub-pro-spec.md`](ehub-pro-spec.md) · [`ehub-pro-c6-radio-bringup.md`](ehub-pro-c6-radio-bringup.md) · [`ble-commissioning-audit.md`](ble-commissioning-audit.md) · [`ehub-pro-voice-split.md`](ehub-pro-voice-split.md) — spec, SH9 contract, commissioning, local vs cloud split.
