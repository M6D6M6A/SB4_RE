# Contributing

## Principles

1. Change only one variable per clean capture whenever possible.
2. Record the exact user action sequence.
3. Prefer direct readback confirmation over UI-only observation.
4. Treat startup reads in dual-box TeamUp sessions as potentially transient.
5. Prefer UUIDs over handles in public documentation.
6. Keep the confidence model strict:
   - Confirmed
   - Strongly supported
   - Open

## Suggested capture naming

Use timestamped names with a short action label, for example:

```text
2026-04-09_22-17-16_role_l_to_r.zip
2026-04-09_22-36-16_teamup_host_volume_down_terminate.zip
```

## Minimum data to include with a new finding

- capture file name
- box or boxes involved
- stable start state
- exact action performed
- relevant UUIDs and payloads
- resulting readback
- whether disconnect or retry behavior occurred
