# SOUNDBOKS 4 BLE Reverse Engineering Wiki

Status: working draft for public reuse  
Scope: BLE/GATT protocol and observed proprietary transport behavior  
Confidence model: **Confirmed**, **Strongly supported**, **Open**

## 1. Scope and methodology

This document covers the SOUNDBOKS 4 BLE control surface as observed from Android BLE captures and direct GATT inspection.

Rules used during RE:

- Only one variable was changed per clean test whenever possible.
- Confirmed findings require reproducible readback and stable mapping.
- Multi-state captures are treated conservatively.
- Unknown fields are documented as unknown, even when they correlate with visible UI behavior.
- Handles are recorded for observed sessions, but UUIDs are the real protocol identifiers and should be treated as canonical.

## 2. Device identification

### Confirmed

SOUNDBOKS devices can be identified in advertising by:

- **Manufacturer Data Company ID**: `2136`
- **Primary custom service UUID in advertising**: `f5c26570-64ec-4906-b998-6a7302879a2b`

Concrete boxes can be distinguished by Team ID or AppControl name, for example:

- `#304327`
- `#360355`

Observed GATT / advertised name formats:

- `AppControl #360355`
- `#360355`

## 3. High-level confirmed characteristic map

> Note: handles below are from observed sessions and are useful for debugging, but UUIDs are the stable identifiers.

| Function | Service UUID | Characteristic UUID | Typical Handle | Type | Status |
|---|---|---|---:|---|---|
| Volume | `445b9ffb-348f-4e1b-a417-3559b8138390` | `7649b19f-c605-46e2-98f8-6c1808e0cfb4` | `0x0087` | `uint8` | Confirmed |
| TeamUp mode | `46c69d1b-7194-46f0-837c-ab7a6b94566f` | `37bffa18-7f5a-4c8d-8a2d-362866cedfad` | `0x0092` | ASCII string | Confirmed |
| TeamUp-related token | `46c69d1b-7194-46f0-837c-ab7a6b94566f` | `64215c77-5e08-4d7e-a082-b99d8e6fe809` | `0x0095` | 8-byte opaque field | Open |
| EQ state struct | `3bbed7cf-287c-4333-9abf-2f0fbf161c79` | `57a394fb-6d89-4105-8f07-bf730338a9b2` | `0x00c2` | 7-byte binary struct | Confirmed |
| Stereo role | `3bbed7cf-287c-4333-9abf-2f0fbf161c79` | `7d0d651e-62ae-4ef2-a727-0e8f3e9b4dfb` | `0x00c4` | `uint8 enum` | Confirmed |
| Secondary status struct | `3bbed7cf-287c-4333-9abf-2f0fbf161c79` | `8d36814f-3741-4cb5-a018-ef4a2d8e24f1` | `0x00c7` | 6-byte binary struct | Open |

## 4. Volume

### Confirmed

- UUID: `7649b19f-c605-46e2-98f8-6c1808e0cfb4`
- Type: `uint8`
- Meaning: primary volume raw value
- Observed properties: readable, writable, notifiable

### Exact confirmed mapping

| Display / App Level | Raw Range |
|---|---|
| L0 | `0` |
| L1 | `1..16` |
| L2 | `17..44` |
| L3 | `45..72` |
| L4 | `73..100` |
| L5 | `101..128` |
| L6 | `129..156` |
| L7 | `157..184` |
| L8 | `185..212` |
| L9 | `213..240` |
| L10 | `241..254` |
| L11 | `255` |

### Notes

- This is the canonical volume field.
- In TeamUp dual-box sessions, group volume changes from the app are reflected as direct BLE updates on **both connected boxes**.

## 5. TeamUp mode

### Confirmed

- UUID: `37bffa18-7f5a-4c8d-8a2d-362866cedfad`
- Type: ASCII string
- Confirmed values:
  - `solo`
  - `host`
  - `join`
- Observed as readable, writable, and notifiable
- Direct write path confirmed from app captures

### Practical meaning

This is the primary TeamUp state field. It should be treated as authoritative for host / join / solo state.

## 6. Stereo role

### Confirmed

- UUID: `7d0d651e-62ae-4ef2-a727-0e8f3e9b4dfb`
- Type: `uint8 enum`
- Confirmed mapping:
  - `00 = M`
  - `01 = L`
  - `02 = R`

### Direct write path status

Confirmed through clean transitions:

- `M -> L`
- `L -> R`
- `R -> M`

Each transition showed:

- direct write to the characteristic
- matching notification
- matching later readback

### Open nuance

The exact semantic expansion of `M` remains slightly open. It likely represents a mono or non-split role, but the public wiki should avoid overclaiming this unless firmware or app symbols confirm it.

## 7. EQ state struct

### Confirmed

- UUID: `57a394fb-6d89-4105-8f07-bf730338a9b2`
- Type: 7-byte binary struct
- Observed as readable, writable, and notifiable

### Struct layout

| Byte | Meaning | Status |
|---:|---|---|
| 0 | active EQ preset | Confirmed |
| 1 | custom band 1 | Confirmed |
| 2 | custom band 2 | Confirmed |
| 3 | custom band 3 | Confirmed |
| 4 | custom band 4 | Confirmed |
| 5 | custom band 5 | Confirmed |
| 6 | custom band 6 | Confirmed |

### Preset mapping

| Byte 0 | Preset |
|---:|---|
| `00` | Dancefloor |
| `01` | Stage |
| `02` | Lounge |
| `03` | Custom |

### Custom band encoding

Confirmed behavior:

- `0` is encoded as raw `0x00`
- for all non-zero values, the observed mapping is:

```text
raw = 51 + 5 * value
```

### Confirmed examples

| Band Value | Raw |
|---:|---:|
| -10 | `0x01` |
| -9 | `0x06` |
| -4 | `0x1f` |
| -3 | `0x24` |
| -2 | `0x29` |
| -1 | `0x2e` |
| 0 | `0x00` |
| 1 | `0x38` |
| 2 | `0x3d` |
| 3 | `0x42` |
| 4 | `0x47` |
| 5 | `0x4c` |
| 6 | `0x51` |
| 8 | `0x5b` |
| 10 | `0x65` |

### Confirmed persistence behavior

Switching away from Custom changes only byte 0. Bytes 1 through 6 remain stored. This means the Custom profile persists even when another preset is active.

### Direct write path status

Direct writes to the EQ struct characteristic are confirmed. App captures show real writes of the 7-byte EQ payload, followed by readback and additional transport chatter.

## 8. Secondary 6-byte status struct

### Open, but constrained

- UUID: `8d36814f-3741-4cb5-a018-ef4a2d8e24f1`
- Type: 6-byte binary field
- Meaning: **not fully decoded**

### Confirmed negative findings

This field is **not**:

- the primary volume field
- the primary EQ field
- the primary TeamUp field

### Strongly supported observations

- It changes with topology and TeamUp state.
- It changes with some stereo-role changes.
- In `host` role captures, `L` can be distinguished from the others, while `M` and `R` may collapse to the same observed value.
- TeamUp sessions can produce values such as:
  - `00 00 00 02 00 08`
  - `00 00 00 01 00 08`
  - `00 00 00 03 00 08`
  - `00 10 00 02 00 08`

### Current interpretation

Treat this as a **secondary status / topology struct** with unresolved byte semantics.

## 9. TeamUp-related opaque token field

### Open

- UUID: `64215c77-5e08-4d7e-a082-b99d8e6fe809`
- Type: observed as 8-byte opaque binary value

### Observed behavior

- In solo, often all zero
- On the join-side during active TeamUp, it can become a non-zero token-like value

Example observed values:

- `90 3f a3 3a 6d 0e ab a1`
- `90 3f a2 8f c9 72 bd c0`

### Current interpretation

This is **not yet confirmed** as a simple SKAA Pro flag. It is more likely a peer, session, group, or link token.

## 10. Proprietary transport service

### Service UUID

- `f5c26570-64ec-4906-b998-6a7302879a2b`

### Endpoint layout

| Handle | Characteristic UUID | Observed Direction / Properties | Status |
|---:|---|---|---|
| `0x0009` | `49535343-aca3-481c-91ec-d85e28a60318` | notify + write | Confirmed structurally |
| `0x000c` | `49535343-1e4d-4bd9-ba61-23c647249616` | notify only | Confirmed structurally |
| `0x000f` | `49535343-8841-43f4-a8d4-ecbe34729bb3` | write only | Confirmed structurally |

### Strongly supported transport model

Observed repeatedly:

- app writes a short command to `0x000f`
- device responds via notifications on `0x000c`

This strongly suggests a request / response or command / event transport.

### Observed recurring command families

The following write payload families have been observed on the transport write endpoint:

- `gdc`-like payloads
- `gu2`-like payloads
- `ski`-like payloads

The exact semantics remain open.

### Strongly supported observations

- The long `gu2`-related response contains current state data, including EQ bytes.
- Role-dependent values also appear inside the long response.
- The transport is active during EQ saves and topology changes.
- The transport does **not** invalidate the fact that Volume, TeamUp, StereoRole, and EQ are all directly controllable via their own characteristics.

## 11. Dual-box TeamUp behavior

### Confirmed

In TeamUp sessions, the phone app can maintain **simultaneous BLE connections to both boxes**.

This is one of the most important protocol findings.

### Practical consequences

- The app reads state from **each box individually**.
- Group actions such as volume are reflected as **direct per-device BLE updates**.
- TeamUp termination updates both boxes to `solo`.

### Observed stable session examples

#### Session A

- `#360355 = host`
- `#304327 = join`
- group volume increased from raw `0x2e` to raw `0x3c` on both boxes

#### Session B

- early reads were transient
- stable state converged to:
  - `#304327 = host`
  - `#360355 = join`
- group volume decreased from raw `0x3c` to raw `0x16` on both boxes
- TeamUp termination later changed both boxes to `solo`

### Important caution

Early startup reads in dual-box sessions can be transient. Public documentation should treat only the **settled** part of a TeamUp log as canonical.

## 12. Practical API surface for third-party tools

### Ready for use

These fields are stable enough for third-party tools and should be treated as the practical BLE control surface:

- Volume
- TeamUp mode
- Stereo role
- EQ state struct

### Use with caution

- Secondary 6-byte status struct
- TeamUp-related token field
- proprietary transport messages

## 13. Open questions

1. Exact byte semantics of `8d36814f-3741-4cb5-a018-ef4a2d8e24f1`
2. Exact meaning of `64215c77-5e08-4d7e-a082-b99d8e6fe809`
3. Formal decoding of transport messages on the proprietary `f5c26570...` service
4. Exact semantic expansion of stereo role `M`

## 14. Recommended language for public sharing

Use these phrases in public documentation:

- **Confirmed** when the value was repeatedly observed with readback and consistent mapping
- **Strongly supported** when repeated captures correlate tightly, but byte-level semantics remain incomplete
- **Open** when the field is discovered but not safely decoded

Avoid these phrases unless you have stronger evidence later:

- “SKAA Pro flag” for `64215c77...`
- exact semantic expansion of `M`
- a fully decoded transport struct

## 15. Minimal public summary

The SOUNDBOKS 4 exposes a practical BLE/GATT control interface with direct characteristics for Volume, TeamUp mode, Stereo role, and a 7-byte EQ state struct. A second custom transport service exists and is clearly active, but appears to act as an auxiliary command / event layer rather than replacing the direct control characteristics. Multi-box TeamUp sessions show that the mobile app can connect to both speakers simultaneously and apply group operations by issuing direct BLE updates to each connected device.
