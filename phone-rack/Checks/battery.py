"""Print a local, read-only battery snapshot for wired Android devices. No files written.
Repeat after your workload. Check the serial list, the charging flag and battery levels.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path


def read(*args):
    tool = shutil.which("adb") or str(
        Path.home() / "Library/Android/sdk/platform-tools/adb"
    )
    return subprocess.run(
        [tool, *args], timeout=10, check=True, capture_output=True, text=True
    ).stdout


def snapshot(run=read):
    rows = []
    for line in run("devices", "-l").splitlines():
        cols = line.split()
        if len(cols) < 2 or not any(x.startswith("usb:") for x in cols[2:]):
            continue
        serial, state = cols[:2]
        if state != "device":
            rows.append(f"{serial}  {state}")
            continue
        try:
            result = run("-s", serial, "shell", "dumpsys", "battery")
            fields = dict(
                re.findall(
                    r"^\s*(level|scale|status|USB powered|AC powered):\s*(\S+)",
                    result,
                    re.MULTILINE,
                )
            )
            value = round(100 * int(fields["level"]) / int(fields["scale"]))
            status = {
                "2": "charging",
                "3": "discharging",
                "4": "idle",
                "5": "full",
            }.get(fields.get("status"), "unknown")
            rows.append(
                f"{serial}  {value}%  {status}  USB={fields.get('USB powered', '?')}  AC={fields.get('AC powered', '?')}"
            )
        except (subprocess.SubprocessError, KeyError, ValueError, ZeroDivisionError):
            rows.append(f"{serial}  battery unavailable")
    return rows


if __name__ == "__main__":
    try:
        rows = snapshot()
    except (OSError, subprocess.SubprocessError) as e:
        sys.exit(f"Could not run adb. Check Android Platform Tools. {e}")
    print(*rows, sep="\n")
    if not rows:
        sys.exit(
            "No USB paths reported. Check adb devices -l directly. Some adb versions omit the usb: field."
        )
