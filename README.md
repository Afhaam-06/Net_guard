# 5G Guard

Disconnects your laptop from your phone's hotspot when the phone drops off 5G, and reconnects when 5G returns.

## Requirements

- Python 3
- ADB (Android SDK Platform-Tools) on your PATH
  - Windows: `winget install Google.PlatformTools`
  - Fedora: `sudo dnf install android-tools`
- An Android phone with USB debugging on, connected by USB
- The hotspot saved on the laptop (connect to it once)

The phone on the cable must be the one sharing the hotspot.

## Usage

    python 5g_guard.py "YourHotspotName"

On Linux use `python3`. Press Ctrl+C to stop.

## Limitations

- Checks every 5 seconds, so a little 4G data can get through.
- Tested on Windows with a Galaxy A36. The Linux path is untested.
- iPhones are not supported.
- On Windows the hotspot profile is set to manual connection. To undo:
  `netsh wlan set profileparameter name="YourHotspotName" connectionmode=auto`
- Newer Windows 11 versions may need Location services on to read the Wi-Fi name.

## Planned

A wireless version using a companion Android app.
