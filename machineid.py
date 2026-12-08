#!/usr/bin/env python3
r"""Print the exact machines key used by current Cairn on this Windows PC.

Requires Python 3.8+; uses only the standard library and works offline.
Run on the TARGET computer: py machineid.py
Optional: py machineid.py --output machineid-result.txt --pause

Contract: SHA256(UTF8(MachineGuid.strip().lower())), reading the 64-bit
HKLM\SOFTWARE\Microsoft\Cryptography registry view, even in 32-bit Python.
The output is already the license machines key; do NOT hash it a second time.
No username, MAC address, uuid.getnode(), CAIRN- prefix, environment override,
or editable machine_id file is used. Raw MachineGuid is never printed/saved.
This script does not change the registry, Cairn, or the license file.
"""

import argparse
import hashlib
from pathlib import Path
import sys


def machine_digest(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Windows MachineGuid must be a non-empty string.")
    return hashlib.sha256(value.strip().lower().encode("utf-8")).hexdigest()


def read_machine_digest():
    # No fallback: substituting a different identity would hide the mismatch.
    import winreg

    with winreg.OpenKey(
        winreg.HKEY_LOCAL_MACHINE,
        r"SOFTWARE\Microsoft\Cryptography",
        0,
        winreg.KEY_READ | winreg.KEY_WOW64_64KEY,
    ) as key:
        value, value_type = winreg.QueryValueEx(key, "MachineGuid")
    if value_type != winreg.REG_SZ:
        raise ValueError("Windows MachineGuid must have registry type REG_SZ.")
    return machine_digest(value)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Also save the digest to a NEW text file.")
    parser.add_argument("--pause", action="store_true", help="Wait for Enter before closing.")
    args = parser.parse_args(argv)
    status = 0
    try:
        digest = read_machine_digest()
        if args.output is not None:
            # Never replace an existing report or another user file.
            with args.output.open("x", encoding="utf-8", newline="\n") as report:
                report.write(digest + "\n")
        print(digest)
    except (OSError, ValueError, ImportError):
        print(
            "Could not read the Windows 64-bit MachineGuid or create the output file. "
            "Run on the target Windows PC; choose a NEW output filename if supplied. "
            "No substitute machine ID was generated.",
            file=sys.stderr,
        )
        status = 1
    if args.pause:
        try:
            input("Press Enter to close...")
        except EOFError:
            pass
    return status


if __name__ == "__main__":
    raise SystemExit(main())
