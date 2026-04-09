# Methodology

## Core RE rules

- Only confirmed points are treated as authoritative.
- Unknown fields remain unknown, even when they correlate with visible UI changes.
- When a diff contains multiple state changes, causal claims must be conservative.
- For new write paths, start with the smallest known characteristic, not the proprietary transport.
- Prefer a fresh capture per test action.

## Capture strategy

### Single-box tests

Use for:
- volume
- EQ preset
- one EQ band
- stereo role
- TeamUp state on a single connected unit

### Dual-box tests

Use for:
- TeamUp host/join transitions
- group volume behavior
- termination to `solo`
- join-side or host-side token behavior

## Clean-capture pattern

1. stop app
2. disable Bluetooth
3. enable Bluetooth
4. relaunch app
5. connect only required boxes
6. perform exactly one action if possible
7. stop and archive the capture immediately

## Evidence quality

### High-value evidence

- direct write to known characteristic
- matching notification
- later stable readback
- same result across repeated clean runs

### Lower-value evidence

- noisy startup reads
- combined multi-action sessions
- transport blobs without clear structural framing
