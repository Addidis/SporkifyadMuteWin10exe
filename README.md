# 🔇 Spotify Ad Muter (Windows)

![Platform](https://shields.io)
![Python](https://shields.io)
![Build](https://shields.io)

A lightweight, silent Windows background utility that automatically mutes **only Spotify** whenever an advertisement plays—leaving your browser, games, and system audio completely untouched.

When paired with the included `.vbs` launcher, the muter starts invisibly alongside Spotify and automatically exits the moment you close Spotify.

---

## ✨ Features
* **App-Specific Muting:** Uses Windows Core Audio (`pycaw`) to target strictly `Spotify.exe`, so other apps stay audible during ad breaks.
* **Fast Detection:** Polls Spotify's window title every `1 second` to mute commercials almost immediately.
* **Zero Background Bloat:** Automatically detects when `Spotify.exe` closes and terminates itself.
* **Completely Silent:** Compiles with `--noconsole` and launches via VBScript so no command prompt windows ever flash on screen.
* **Cloud-Built:** Includes a GitHub Actions workflow to compile the `.exe` in the cloud without needing Python installed locally.

---

## 📦 What's in the Release `.zip`
* `mute_spotify.exe` *(v4)* – The compiled background audio monitor.
* `LaunchSpotify.vbs` – Silent launcher that starts both Spotify and `mute_spotify.exe` together.
* `Spotify` *(Shortcut)* – Pre-configured shortcut pointing to `LaunchSpotify.vbs`.
* `README.md` – Setup and usage guide.

---

## 🚀 Quick Setup (Using the Release `.zip`)

1. **Extract the Archive**
   Download and extract all files from the `.zip` into a permanent folder on your PC (e.g., `C:\Users\YourName\Documents\SpotifyMuter`).
   > **Important:** Keep `mute_spotify.exe` and `LaunchSpotify.vbs` in the **same folder**, or the launcher will not be able to locate the executable.

2. **Set Up Your Desktop Shortcut**
   * Move the included **`Spotify`** shortcut to your Desktop (or pin it to your Start Menu).
   * *Note: If the shortcut stops working after moving the folder, right-click `LaunchSpotify.vbs` → **Show more options** → **Send to** → **Desktop (create shortcut)** to generate a fresh shortcut.*
   * *(Optional)* To restore the official icon: Right-click the shortcut → **Properties** → **Change Icon...** → paste `%APPDATA%\Spotify\Spotify.exe` and press **Enter**.

3. **Launch Spotify**
   Double-click your new **`Spotify`** shortcut instead of the default Spotify icon.
   * *First-time launch:* Because the `.exe` is self-compiled without a paid code-signing certificate, Windows SmartScreen may show a warning. Click **More info** → **Run anyway**.

---

## 🛠️ Building from Source (Via GitHub Actions)

You don't need Python installed on your PC to compile changes:

1. Fork or clone this repository.
2. Edit `mute_spotify.py` if desired.
3. Go to the **Actions** tab → select **Build Windows EXE** → click **Run workflow**.
4. Once the build finishes (~1 minute), download the **`SpotifyMuter`** artifact from the bottom of the workflow summary page.

### Enabling Diagnostic Logging
Logging is disabled (`LOGGING = False`) by default to keep your Desktop clean. If Spotify ever changes how it formats ad window titles, open `mute_spotify.py` and set:
```python
LOGGING = True
```
Rebuild the `.exe` and run it to generate a `spotify_muter_log.txt` file on your Desktop showing detected window titles.

---

## 🔍 How It Works & Troubleshooting

* **Detection Logic:** During normal playback, Spotify formats its window title as `Artist - Song Title`. During commercials, the title changes to `Advertisement`, `Spotify`, `Spotify Free`, or drops the ` - ` separator. When that happens, `mute_spotify.exe` mutes `Spotify.exe` in the Windows Volume Mixer and unmutes it as soon as `" - "` returns.
* **Verify It's Running:** Press `Ctrl + Shift + Esc` to open **Task Manager**, click the **Details** tab, and look for `mute_spotify.exe`.
* **Minimizing vs. Closing:** If Spotify is configured to minimize to the system tray when clicking `X`, `Spotify.exe` remains active in the background—so `mute_spotify.exe` will stay running until you fully exit Spotify (right-click the Spotify tray icon → **Exit**).
