# Multi-Box TeamUp Behavior

## Summary

The mobile app can maintain **simultaneous BLE connections to both SB4s** during TeamUp sessions.
This is one of the most important protocol findings because it means group actions are not necessarily host-only at the BLE level.

## Stable observations

### Session A

Stable settled state:

- `#360355 = host`
- `#304327 = join`

Observed group-volume increase on both boxes:

- start around raw `0x2e`
- end at raw `0x3c`

### Session B

Stable settled state:

- `#304327 = host`
- `#360355 = join`

Observed group-volume decrease on both boxes:

- start at raw `0x3c`
- end at raw `0x16`

Later in the same session, TeamUp termination changed both boxes to:

- `solo`

## Practical interpretation

### Strongly supported

Group-volume changes from the app appear to be implemented as **parallel direct BLE updates to both connected boxes**.

This is stronger than a host-only model where the phone would write only to the host and rely on the host to propagate the change internally.

## TeamUp-related token field

Characteristic:

- `64215c77-5e08-4d7e-a082-b99d8e6fe809`

Observed behavior:

- often zero in `solo`
- can become a non-zero 8-byte value on the join-side during active TeamUp

Example values observed:

- `90:3f:a3:3a:6d:0e:ab:a1`
- `90:3f:a2:8f:c9:72:bd:c0`

### Important caution

This field is **not yet confirmed** as a boolean “SKAA Pro enabled” flag.
It is better described as an **opaque TeamUp-related token**.

## Startup noise warning

In dual-box sessions, very early reads can be transient or malformed-looking.
For documentation, settled state later in the capture should be preferred over the first startup snapshot.
