# 🔇 Spotify Ad Muter (Windows)

![Platform](https://shields.io)
![Python](https://shields.io)
![Build](https://shields.io)

A lightweight, silent Windows background utility that automatically mutes **only Spotify** whenever an audio or video advertisement plays—leaving your browser, games, and system audio completely untouched.

When paired with the included `.vbs` launcher, the muter starts invisibly alongside Spotify and automatically exits the moment you close Spotify.

---

## ✨ Features
* **App-Specific Muting:** Uses Windows Core Audio (`pycaw`) to target strictly `Spotify.exe`, so other apps stay audible during ad breaks.
* **Near-Instant Detection (`50ms`):** Polls Spotify's window title 20 times per second to catch and mute commercials before you hear them—optimized using native Windows APIs (`QueryFullProcessImageNameW`) to keep CPU usage near zero.
* **Smart Auto-Exit:** Waits up to 15 seconds for Spotify to launch, and automatically terminates itself 3 seconds after Spotify's window closes so it never wastes background resources.
* **Completely Silent:** Compiles with `--noconsole` and launches via VBScript so no command prompt windows ever flash on screen.
* **Cloud-Built:** Includes a GitHub Actions workflow to compile the `.exe` in the cloud without needing Python installed locally.

---

## 📦 What's in the Release `.zip`
* `mute_spotify.exe` *(v6)* – The compiled background audio monitor.
* `LaunchSpotify.vbs` – Silent launcher that starts both Spotify and `mute_spotify.exe` together.
* `README.md` – Setup and usage guide.

---

## 🚀 Quick Setup (Using the Release `.zip`)

1. **Unblock & Extract the Archive**
   * Right-click the downloaded `.zip` file → **Properties** → check **Unblock** at the bottom → click **Apply** → **OK**. *(This prevents Windows from asking "Do you want to run this file?" every time you launch Spotify.)*
   * Extract all files into a permanent folder on your PC (e.g., `C:\Users\YourName\Documents\SpotifyMuter`).
   > **Important:** Keep `mute_spotify.exe` and `LaunchSpotify.vbs` in the **same folder**, or the launcher will not be able to locate the executable.

2. **Create Your Desktop Shortcut**
   * Right-click `LaunchSpotify.vbs` → **Show more options** → **Send to** → **Desktop (create shortcut)**.
   * Rename the new shortcut on your Desktop to **`Spotify`**.
   * *(Optional)* To give it the official green Spotify icon: Right-click the shortcut → **Properties** → **Change Icon...** → paste `%APPDATA%\Spotify\Spotify.exe` and press **Enter** → click **OK**.

3. **Launch Spotify**
   Double-click your new **`Spotify`** shortcut instead of the default Spotify icon.
   * *First-time launch:* Because the `.exe` is self-compiled without a paid code-signing certificate, Windows SmartScreen may show a blue warning pop-up once. Click **More info** → **Run anyway**.

---

## 🛠️ Building from Source (Via GitHub Actions)

You don't need Python installed on your PC to compile changes:

1. Fork or clone this repository.
2. Edit `mute_spotify.py` if desired.
3. Go to the **Actions** tab → select **Build Windows EXE** → click **Run workflow**.
4. Once the build finishes (~1 minute), download the **`SpotifyMuter`** artifact from the bottom of the workflow summary page.

### Configuration Options
At the top of `mute_spotify.py`, you can customize two flags before building:
```python
LOGGING = False       # Set to True to save a diagnostic log on your Desktop
POLL_INTERVAL = 0.05  # Check speed in seconds (0.05 = 50ms, 0.01 = 10ms)
```

---

## 🔍 How It Works & Troubleshooting

* **Detection Logic:** During normal playback, Spotify formats its window title as `Artist - Song Title`. During audio or video commercials, the title changes to `Advertisement`, `Spotify`, `Spotify Free`, or drops the ` - ` separator. When that happens, `mute_spotify.exe` mutes `Spotify.exe` in the Windows Volume Mixer and unmutes it as soon as `" - "` returns.
* **Verify It's Running:** Press `Ctrl + Shift + Esc` to open **Task Manager**, click the **Details** tab, and look for `mute_spotify.exe`.
* **Minimizing vs. Closing:** If Spotify is configured to minimize to the system tray when clicking `X`, `Spotify.exe` remains active in the background—so `mute_spotify.exe` will stay running until you fully exit Spotify (right-click the Spotify tray icon → **Exit**).
