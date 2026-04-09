#!/usr/bin/env python3
"""
Fresh SB4 BLE bugreport capture helper for Android via adb.

Confirmed workflow:
- force-stop SOUNDBOKS app
- disable Bluetooth
- wait until Bluetooth state is 0
- enable Bluetooth
- wait until Bluetooth state is 1
- launch SOUNDBOKS app
- wait for user to finish exactly one action on the phone
- pull a fresh bugreport to a timestamped local file prefix

Tested command concepts:
- adb shell cmd bluetooth_manager disable
- adb shell cmd bluetooth_manager enable
- adb shell settings get global bluetooth_on
- adb shell monkey -p com.soundboks.SOUNDBOKS -c android.intent.category.LAUNCHER 1
- adb bugreport <output_prefix>
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional


DEFAULT_PACKAGE = "com.soundboks.SOUNDBOKS"


class AdbError(RuntimeError):
    pass


def run(
    cmd: list[str],
    *,
    check: bool = True,
    capture_output: bool = True,
    timeout: Optional[int] = None,
) -> subprocess.CompletedProcess[str]:
    print(f"$ {' '.join(cmd)}")
    result = subprocess.run(
        cmd,
        text=True,
        capture_output=capture_output,
        timeout=timeout,
    )
    if capture_output:
        if result.stdout.strip():
            print(result.stdout.strip())
        if result.stderr.strip():
            print(result.stderr.strip(), file=sys.stderr)
    if check and result.returncode != 0:
        raise AdbError(
            f"Command failed with exit code {result.returncode}: {' '.join(cmd)}"
        )
    return result


def adb(*args: str, **kwargs) -> subprocess.CompletedProcess[str]:
    return run(["adb", *args], **kwargs)


def adb_shell(*args: str, **kwargs) -> subprocess.CompletedProcess[str]:
    return run(["adb", "shell", *args], **kwargs)


def sanitize_label(label: str) -> str:
    label = label.strip().lower()
    label = re.sub(r"[^a-z0-9._-]+", "_", label)
    label = re.sub(r"_+", "_", label).strip("_.-")
    return label or "capture"


def ensure_single_device() -> None:
    result = adb("devices")
    lines = [line.strip() for line in result.stdout.splitlines()]
    device_lines = [line for line in lines[1:] if line.endswith("\tdevice")]
    if not device_lines:
        raise AdbError("No adb device in 'device' state found.")
    if len(device_lines) > 1:
        raise AdbError(
            "More than one adb device found. Disconnect extras or extend the script with -s SERIAL support."
        )


def package_exists(package: str) -> bool:
    result = adb_shell("pm", "list", "packages", package)
    return f"package:{package}" in result.stdout


def force_stop_app(package: str) -> None:
    adb_shell("am", "force-stop", package)


def get_bluetooth_state() -> Optional[int]:
    result = adb_shell("settings", "get", "global", "bluetooth_on")
    value = result.stdout.strip()
    if value in {"0", "1"}:
        return int(value)
    return None


def wait_for_bluetooth_state(expected: int, timeout_seconds: int = 15) -> None:
    start = time.time()
    while time.time() - start < timeout_seconds:
        state = get_bluetooth_state()
        if state == expected:
            return
        time.sleep(0.5)
    raise AdbError(
        f"Bluetooth state did not become {expected} within {timeout_seconds} seconds."
    )


def set_bluetooth(enabled: bool) -> None:
    action = "enable" if enabled else "disable"
    adb_shell("cmd", "bluetooth_manager", action)
    wait_for_bluetooth_state(1 if enabled else 0)


def launch_app(package: str) -> None:
    adb_shell(
        "monkey",
        "-p",
        package,
        "-c",
        "android.intent.category.LAUNCHER",
        "1",
    )


def build_output_prefix(output_dir: Path, label: str) -> Path:
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    safe_label = sanitize_label(label)
    output_dir.mkdir(parents=True, exist_ok=True)
    return output_dir / f"{timestamp}_{safe_label}"


def generate_bugreport(prefix: Path) -> None:
    adb("bugreport", str(prefix))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Automate a fresh SOUNDBOKS BLE adb capture via bugreport."
    )
    parser.add_argument(
        "--label",
        default="sb4_capture",
        help="Short label used in the output filename prefix.",
    )
    parser.add_argument(
        "--package",
        default=DEFAULT_PACKAGE,
        help="Android package name to launch.",
    )
    parser.add_argument(
        "--output-dir",
        default="bugreports",
        help="Directory where bugreport files will be stored.",
    )
    parser.add_argument(
        "--skip-force-stop",
        action="store_true",
        help="Do not force-stop the app before the test.",
    )
    parser.add_argument(
        "--disable-wait",
        type=float,
        default=2.0,
        help="Extra wait after Bluetooth is disabled.",
    )
    parser.add_argument(
        "--enable-wait",
        type=float,
        default=4.0,
        help="Extra wait after Bluetooth is enabled.",
    )
    parser.add_argument(
        "--launch-wait",
        type=float,
        default=2.0,
        help="Wait after launching the app before handing control to you.",
    )
    args = parser.parse_args()

    try:
        ensure_single_device()

        if not package_exists(args.package):
            raise AdbError(f"Package not found: {args.package}")

        output_prefix = build_output_prefix(Path(args.output_dir), args.label)
        print(f"Output prefix: {output_prefix}")

        if not args.skip_force_stop:
            print("Stopping app...")
            force_stop_app(args.package)

        print("Disabling Bluetooth...")
        set_bluetooth(False)
        if args.disable_wait > 0:
            time.sleep(args.disable_wait)

        print("Enabling Bluetooth...")
        set_bluetooth(True)
        if args.enable_wait > 0:
            time.sleep(args.enable_wait)

        print("Launching app...")
        launch_app(args.package)
        if args.launch_wait > 0:
            time.sleep(args.launch_wait)

        print()
        print("Now do exactly one action on the phone.")
        print("Examples: one EQ preset change, one TeamUp change, one role change.")
        input("Press Enter here when you are completely done... ")

        print("Generating bugreport...")
        generate_bugreport(output_prefix)

        print()
        print("Done.")
        print(f"Expected local files start with: {output_prefix}")
        print("Typical result is a .zip bugreport file and sometimes an extra .txt.")
        return 0

    except KeyboardInterrupt:
        print("\nAborted by user.", file=sys.stderr)
        return 130
    except Exception as exc:
        print(f"\nERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
