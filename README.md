# 🔇 Spotify Ad Muter (Windows)

A lightweight background utility that automatically mutes Spotify audio during advertisements while keeping other system audio active.

## ✨ Features
- **App-Specific Muting:** Targets `Spotify.exe` audio sessions using Windows Core Audio (`pycaw`).
- **Fast Detection:** Polls Spotify windows 20 times per second with a stabilization buffer.
- **Smart Auto-Exit:** Closes automatically shortly after Spotify shuts down.
- **Silent Operation:** Runs invisibly in the background.

## 📦 What's in the Release
- `Spotify AD muter Launcher.VBS`: Silent launcher managing Spotify and the background engine.
- `bin\`: Contains the compiled executable and required runtime libraries.

## 🚀 Quick Setup & Usage
1. Extract the release contents to a permanent directory.
2. Run `Spotify AD muter Launcher.VBS` to start the utility alongside Spotify.
3. If Windows SmartScreen displays a prompt due to an unsigned binary, click **More info** → **Run anyway**.

## 🛡️ Troubleshooting Windows Defender
Unsigned standalone binaries may occasionally trigger heuristic alerts. To resolve this:
- Add your installation folder to Windows Security exclusions.
- Restore the flagged file from Windows Defender Protection History if quarantined.
