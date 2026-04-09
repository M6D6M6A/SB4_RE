# SOUNDBOKS 4 BLE Reverse Engineering

Public working repository for documenting the SOUNDBOKS 4 BLE/GATT protocol, multi-box TeamUp behavior, and observed proprietary transport traffic.

This repository is intentionally conservative.
It separates **Confirmed**, **Strongly supported**, and **Open** findings and avoids inventing meanings for fields that are not yet fully decoded.

## Scope

This repo currently focuses on:

- BLE device identification
- primary GATT control surface
- volume, TeamUp, stereo role, and EQ mappings
- dual-box TeamUp observations
- proprietary transport service layout and observed command families
- research methodology and open questions

It does **not** claim full decoding of the proprietary transport protocol.

## Confidence model

- **Confirmed**: reproducible, directly observed, and stable across targeted tests
- **Strongly supported**: multiple captures point to the same behavior, but one semantic step remains inferred
- **Open**: documented as unknown or only partially constrained

## Repository layout

```text
.
├── README.md
├── LICENSE
├── CONTRIBUTING.md
├── knowledge.md
├── docs/
│   ├── protocol.md
│   ├── methodology.md
│   ├── capture-index.md
│   ├── multi-box-teamup.md
│   ├── transport.md
│   └── open-questions.md
└── tools/
    └── sb4_adb_capture.py
```

## Current practical status

The practical BLE control surface is largely mapped:

- **Volume**: confirmed
- **TeamUp**: confirmed
- **Stereo role**: confirmed
- **EQ state struct**: confirmed

Still open:

- exact byte semantics of the 6-byte secondary status field
- exact meaning of the 8-byte TeamUp-related token field
- formal decoding of the proprietary transport messages

## Canonical documentation

Start here:

- [`docs/protocol.md`](docs/protocol.md)
- [`docs/multi-box-teamup.md`](docs/multi-box-teamup.md)
- [`docs/transport.md`](docs/transport.md)
- [`docs/open-questions.md`](docs/open-questions.md)

## Tooling

`tools/sb4_adb_capture.py` automates an Android ADB workflow for generating fresh bugreport-based capture bundles after a controlled Bluetooth restart and SOUNDBOKS app launch.

## Notes for contributors

- Prefer **UUIDs**, not handles, when documenting the protocol.
- Treat handles as session-local debugging aids.
- Keep new claims tied to a capture and a minimal reproducible action.
- Do not rename open fields to friendly names unless the meaning is actually confirmed.
