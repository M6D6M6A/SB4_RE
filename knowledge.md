# knowledge.md

Project: Custom ChatGPT knowledge file for SOUNDBOKS 4 BLE reverse engineering

## Purpose

Use this file as high-priority project context for answering questions about the SOUNDBOKS 4 BLE protocol, building tooling, or writing documentation. Prefer confirmed findings over speculation. Always separate **Confirmed**, **Strongly supported**, and **Open** items.

## Confirmed device identification

- SOUNDBOKS devices are reliably identified in advertising by:
  - Manufacturer Data Company ID `2136`
  - custom service UUID `f5c26570-64ec-4906-b998-6a7302879a2b`
- Concrete boxes are typically distinguished by Team ID / AppControl name, for example:
  - `#304327`
  - `#360355`
- Observed names:
  - `AppControl #360355`
  - `#360355`

## Confirmed primary BLE control surface

### Volume
- Service UUID: `445b9ffb-348f-4e1b-a417-3559b8138390`
- Characteristic UUID: `7649b19f-c605-46e2-98f8-6c1808e0cfb4`
- Type: `uint8`
- Meaning: primary raw volume field
- Properties observed: read, write, notify

Confirmed mapping:
- L0 = `0`
- L1 = `1..16`
- L2 = `17..44`
- L3 = `45..72`
- L4 = `73..100`
- L5 = `101..128`
- L6 = `129..156`
- L7 = `157..184`
- L8 = `185..212`
- L9 = `213..240`
- L10 = `241..254`
- L11 = `255`

### TeamUp mode
- Service UUID: `46c69d1b-7194-46f0-837c-ab7a6b94566f`
- Characteristic UUID: `37bffa18-7f5a-4c8d-8a2d-362866cedfad`
- Type: ASCII string
- Confirmed values:
  - `solo`
  - `host`
  - `join`
- Direct write path confirmed

### Stereo role
- Service UUID: `3bbed7cf-287c-4333-9abf-2f0fbf161c79`
- Characteristic UUID: `7d0d651e-62ae-4ef2-a727-0e8f3e9b4dfb`
- Type: `uint8 enum`
- Confirmed mapping:
  - `00 = M`
  - `01 = L`
  - `02 = R`
- Direct write transitions confirmed:
  - `M -> L`
  - `L -> R`
  - `R -> M`
- Exact human-readable expansion of `M` is still slightly open

### EQ state struct
- Service UUID: `3bbed7cf-287c-4333-9abf-2f0fbf161c79`
- Characteristic UUID: `57a394fb-6d89-4105-8f07-bf730338a9b2`
- Type: 7-byte binary struct
- Direct write path confirmed

Struct layout:
- Byte 0 = preset
- Bytes 1..6 = custom bands 1..6

Preset mapping:
- `00 = Dancefloor`
- `01 = Stage`
- `02 = Lounge`
- `03 = Custom`

Custom band encoding:
- `0` is raw `0x00`
- otherwise: `raw = 51 + 5 * value`

Examples:
- `-10 = 0x01`
- `-9 = 0x06`
- `-4 = 0x1f`
- `-3 = 0x24`
- `-2 = 0x29`
- `-1 = 0x2e`
- `0 = 0x00`
- `1 = 0x38`
- `2 = 0x3d`
- `3 = 0x42`
- `4 = 0x47`
- `5 = 0x4c`
- `6 = 0x51`
- `8 = 0x5b`
- `10 = 0x65`

Persistence rule:
- Switching away from Custom changes only byte 0.
- Bytes 1..6 remain stored.

## Strongly supported multi-box TeamUp behavior

- The mobile app can maintain simultaneous BLE connections to **both** SB4s during TeamUp.
- Group volume changes are applied as direct BLE updates on **both** connected boxes.
- TeamUp termination updates both boxes to `solo`.
- Stable settled state matters more than noisy startup reads in dual-box sessions.

Observed stable sessions:
- Session A:
  - `#360355 = host`
  - `#304327 = join`
  - volume increase mirrored on both boxes from raw `0x2e` to `0x3c`
- Session B:
  - stable state converged to:
    - `#304327 = host`
    - `#360355 = join`
  - volume decrease mirrored on both boxes from raw `0x3c` to `0x16`
  - TeamUp termination later changed both to `solo`

## Open but important fields

### Secondary status struct
- UUID: `8d36814f-3741-4cb5-a018-ef4a2d8e24f1`
- Type: 6-byte binary field
- Not primary volume, EQ, or TeamUp field
- Correlates with topology / TeamUp / stereo-role state
- Example observed values:
  - `00 00 00 02 00 08`
  - `00 00 00 01 00 08`
  - `00 00 00 03 00 08`
  - `00 10 00 02 00 08`
- Treat as open secondary status struct

### TeamUp-related token field
- UUID: `64215c77-5e08-4d7e-a082-b99d8e6fe809`
- Type: observed as 8-byte opaque field
- Often zero in solo
- Can become a non-zero token on the join-side during active TeamUp
- Do **not** call it a confirmed “SKAA Pro flag”

## Proprietary transport service

Service UUID:
- `f5c26570-64ec-4906-b998-6a7302879a2b`

Observed endpoint layout:
- `49535343-aca3-481c-91ec-d85e28a60318` = notify + write
- `49535343-1e4d-4bd9-ba61-23c647249616` = notify only
- `49535343-8841-43f4-a8d4-ecbe34729bb3` = write only

Observed transport behavior:
- app writes short commands to the write endpoint
- device responds via notifications on the notify endpoint
- recurring command families include `gdc`, `gu2`, `ski`
- `gu2`-related responses appear to carry synchronized high-level state including EQ bytes
- transport semantics are not fully decoded yet

## Guidance for future answers

- Prefer UUIDs over handles when describing the protocol.
- Mention handles only as session-local debugging aids.
- Distinguish clearly between:
  - Confirmed
  - Strongly supported
  - Open
- Do not invent meanings for the proprietary transport fields.
- Do not claim the 8-byte TeamUp token is a boolean SKAA Pro flag.
- When discussing app architecture, note that the mobile app can talk to both boxes directly in TeamUp sessions.
- For software design advice, recommend a UUID-based client, not a handle-based client.

## Safe implementation recommendations

For a future app, the safest direct-control BLE surface is:
- Volume
- TeamUp mode
- Stereo role
- EQ state struct

Use caution with:
- the 6-byte secondary status field
- the 8-byte TeamUp-related token field
- the proprietary transport service

## Remaining research items

1. Exact byte semantics of `8d36814f-3741-4cb5-a018-ef4a2d8e24f1`
2. Exact meaning of `64215c77-5e08-4d7e-a082-b99d8e6fe809`
3. Formal transport message decoding for `f5c26570-64ec-4906-b998-6a7302879a2b`
4. Exact semantic expansion of stereo role `M`
