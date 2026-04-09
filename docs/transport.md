# Proprietary Transport Service

## Service

- `f5c26570-64ec-4906-b998-6a7302879a2b`

## Observed endpoint layout

| Characteristic UUID | Typical Handle | Properties | Status |
|---|---:|---|---|
| `49535343-aca3-481c-91ec-d85e28a60318` | `0x0009` | write + notify | Confirmed |
| `49535343-1e4d-4bd9-ba61-23c647249616` | `0x000c` | notify only | Confirmed |
| `49535343-8841-43f4-a8d4-ecbe34729bb3` | `0x000f` | write only | Confirmed |

## What is confirmed

- the app writes short opaque commands to the write endpoint
- the device responds with notifications on the notify endpoint
- the transport is active during startup sync and around state changes
- `gu2`-related responses have been observed carrying synchronized high-level state including current EQ bytes

## Observed command families

Documented byte patterns include short payloads that render as:

- `gdc`
- `gu2`
- `ski`

There are also longer request and response payloads whose full framing is not yet decoded.

## Practical interpretation

### Confirmed

The transport service is a real protocol path used by the app.

### Open

- exact command semantics
- exact response framing
- whether every state-changing operation needs transport participation, or whether the transport mainly supports sync, save, or acknowledgement behavior

## Documentation rule

Do not assign friendly names to these commands yet beyond their observed byte form unless further evidence confirms the meaning.
