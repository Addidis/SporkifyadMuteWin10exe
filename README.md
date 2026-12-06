# 🔇 Spotify Ad Muter (Windows)

![Platform](https://shields.io)
![Python](https://shields.io)
![Build](https://shields.io)

A lightweight, silent Windows background utility that automatically mutes **only Spotify** whenever an audio or video advertisement plays—leaving your browser, games, and system audio completely untouched.

When paired with the included `.vbs` launcher, the muter starts invisibly alongside Spotify and automatically exits the moment you close Spotify.

---

## ✨ Features
* **Continuous App-Specific Muting:** Uses Windows Core Audio (`pycaw`) to continuously enforce muting across **all** `Spotify.exe` child processes and audio sessions during ad breaks—catching newly spawned commercial audio streams mid-break while leaving your browser and games untouched.
* **Near-Instant Detection (`50ms`) + Anti-Flicker Buffer (`0.75s`):** Polls all visible Spotify windows 20 times per second to cut off commercials immediately, while requiring a real song title (`Artist - Song`) to remain stable for `0.75s` before unmuting so back-to-back ads never leak audio.
* **Smart Auto-Exit:** Waits up to 15 seconds for Spotify to launch, and automatically terminates itself 3 seconds after Spotify's window closes so it never wastes background resources.
* **Completely Silent:** Compiles with `--noconsole` and launches via VBScript so no command prompt windows ever flash on screen.
* **AI-Ready Diagnostic Log:** Generates a self-documenting log file on your Desktop that can be uploaded directly to Gemini to get an instant code fix if Spotify ever changes its ad behavior.

---

## 📦 What's in the Release `.zip`
* `mute_spotify.exe` – The compiled background audio monitor.
* `LaunchSpotify.vbs` – Silent launcher that starts both Spotify and `mute_spotify.exe` together.
* `README.md` – Setup, logging, and troubleshooting guide.
Spotify AD muter Launcher.VBS 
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

## 📋 Diagnostic Log & Updating with Gemini AI

By default (`LOGGING = True`), this program creates a single text file on your Desktop:
> **`C:\Users\<YourUsername>\Desktop\spotify_muter_log.txt`**

### What It Does & How to Manage It
* **Purpose:** Records every window title change and mute action so you can see exactly what Spotify displayed during an ad.
* **Safe to Delete Anytime:** You can delete `spotify_muter_log.txt` whenever you want to clear it. As long as logging is enabled, the program will harmlessly recreate a fresh copy the next time you launch Spotify.
* **How to Disable Logging Permanently:** Open `mute_spotify.py` in your GitHub repository, change `LOGGING = True` to `LOGGING = False` at the top of the file, and rebuild your `.exe` using the GitHub Actions instructions below.

### How to Fix Unmuted Ads Using Gemini
If Spotify updates its app and a new type of ad slips through unmuted:
1. Open [Gemini](https://google.com) in your browser.
2. Upload **`spotify_muter_log.txt`** from your Desktop (using the **+** button) or copy-paste its entire contents into the chat, along with a short message like: *"This ad played at [time] and didn't mute—please update the code."*
3. The top of the log file contains a built-in machine-readable context block that automatically brings Gemini up to speed on the codebase, Windows APIs, and GitHub Actions build steps so it can generate a drop-in code fix right away.

---

## 🛠️ Building from Source (Via GitHub Actions)

You don't need Python installed on your PC to compile changes:

1. Fork or clone this repository.
2. Edit `mute_spotify.py` if desired.
3. Go to the **Actions** tab → select **Build Windows EXE** → click **Run workflow**.
4. Once the build finishes (~1 minute), download the **`SpotifyMuter`** artifact from the bottom of the workflow summary page.

### Configuration Options
At the top of `mute_spotify.py`, you can customize three flags before building:
```python
LOGGING = True               # Set to False to disable the Desktop diagnostic log
POLL_INTERVAL = 0.05         # Check speed in seconds (0.05 = 50ms)
UNMUTE_DELAY_SECONDS = 0.75  # Seconds a song title must stay visible before unmuting
```

---

## 🔍 Troubleshooting

* **Detection Logic:** During normal playback, Spotify formats its window title as `Artist - Song Title`. Whenever any visible Spotify window shows a blank title `""`, `Advertisement`, `Spotify`, `Spotify Free`, or drops the ` - ` separator, `mute_spotify.exe` continuously enforces `mute=1` across all active `Spotify.exe` audio sessions until a real song title remains visible for `0.75s`.
* **Verify It's Running:** Press `Ctrl + Shift + Esc` to open **Task Manager**, click the **Details** tab, and look for `mute_spotify.exe`.
* **Minimizing vs. Closing:** If Spotify is configured to minimize to the system tray when clicking `X`, `Spotify.exe` remains active in the background—so `mute_spotify.exe` will stay running until you fully exit Spotify (right-click the Spotify tray icon → **Exit**).
