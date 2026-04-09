# Open Questions

## 1. Secondary 6-byte status struct

Characteristic:

- `8d36814f-3741-4cb5-a018-ef4a2d8e24f1`

Known:

- not primary volume
- not primary EQ
- not primary TeamUp mode
- correlates with topology, TeamUp, and some stereo-role states

Observed values include:

- `00 00 00 02 00 08`
- `00 00 00 01 00 08`
- `00 00 00 03 00 08`
- `00 10 00 02 00 08`

Open:

- exact byte semantics
- whether any bytes are flags vs compact enums vs session markers

## 2. TeamUp-related 8-byte token field

Characteristic:

- `64215c77-5e08-4d7e-a082-b99d8e6fe809`

Known:

- zero in many `solo` states
- non-zero on the join-side in active TeamUp sessions

Open:

- is it a group/session token, peer token, or some form of SKAA-related state bundle
- whether host and join values have a deterministic relationship

## 3. Proprietary transport protocol

Known:

- write and notify endpoints are identified
- recurring command families exist
- some responses carry synced state

Open:

- formal message framing
- request/response schema
- transport-only fields vs mirrored GATT state

## 4. Exact semantic expansion of stereo role `M`

Known:

- `M` is the confirmed app-visible state for role byte `00`

Open:

- whether `M` should be interpreted publicly as mono, main, master, or a slightly different internal concept

## 5. Additional stable but still non-essential custom characteristics

Several discovered characteristics appear stable across sessions but are not yet on the critical path for control-surface documentation.
These can be documented later as an appendix if the scope expands toward fuller internal mapping.
