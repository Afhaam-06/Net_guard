#!/usr/bin/env python3
"""Disconnect this laptop from a phone hotspot when the phone leaves 5G.

Usage: python 5g_guard.py "YourHotspotName"
"""
import platform
import re
import subprocess
import sys
import time

WINDOWS = platform.system() == "Windows"
NR = re.compile(r"(network|override|overrideNetwork)=NR")


def run(*cmd):
    """Return the command's output, or an empty string if it fails."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True,
                           errors="replace", timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return r.stdout if r.returncode == 0 else ""


def on_5g():
    out = run("adb", "shell", "dumpsys", "telephony.registry")
    # Only the current-state lines; the rest of the dump is history
    return any(line.strip().startswith("mTelephonyDisplayInfo=")
               and NR.search(line) for line in out.splitlines())


def connected(name):
    if WINDOWS:
        out = run("netsh", "wlan", "show", "interfaces")
        return name in re.findall(r"^\s*SSID\s*:\s*(.*?)\s*$", out, re.M)
    out = run("nmcli", "-t", "-f", "NAME", "connection", "show", "--active")
    return name in out.splitlines()


def connect(name):
    if WINDOWS:
        run("netsh", "wlan", "connect", f"name={name}")
    else:
        run("nmcli", "connection", "up", name)


def disconnect(name):
    if WINDOWS:
        run("netsh", "wlan", "disconnect")
    else:
        run("nmcli", "connection", "down", name)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    name = sys.argv[1]
    if WINDOWS:
        # Stop Windows from reconnecting to the hotspot on its own
        run("netsh", "wlan", "set", "profileparameter",
            f"name={name}", "connectionmode=manual")

    was_5g = None
    print("5G Guard running. Press Ctrl+C to stop.")
    while True:
        now_5g = on_5g()
        if now_5g != was_5g:
            print(time.strftime("%H:%M:%S"),
                  "5G: connecting" if now_5g else "No 5G: disconnecting")
        if now_5g and not connected(name):
            connect(name)  # retried every loop until it works
        elif not now_5g and connected(name):
            disconnect(name)
        was_5g = now_5g
        time.sleep(5)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped.")
