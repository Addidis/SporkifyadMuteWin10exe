# Spotify Ad Muter (v4)

Automatically mutes Spotify's volume on Windows whenever an advertisement plays, while leaving your browser, games, and system sounds untouched. 

When launched using the included shortcut, the muter starts silently in the background alongside Spotify and automatically exits the moment you close Spotify.

---

## What's Inside This Folder
* **`mute_spotify.exe` (v4)** – The background audio-monitoring program.
* **`LaunchSpotify.vbs`** – A silent launcher script that opens Spotify and `mute_spotify.exe` at the same time.
* **`Spotify` (Shortcut)** – A ready-to-use shortcut pointing to `LaunchSpotify.vbs`.
* **`README.txt`** – This instruction guide.

---

## Setup Instructions

1. **Extract Everything Together**
   Extract all files from the `.zip` archive into a permanent folder on your PC (for example: `C:\Users\YourName\Documents\SpotifyMuter`). 
   > *Important: Keep `mute_spotify.exe` and `LaunchSpotify.vbs` in the exact same folder, or the launcher won't be able to find the muter.*

2. **Place Your Shortcut**
   Move the **`Spotify`** shortcut onto your Desktop (or pin it to your Start Menu). 
   * *Note: If you moved the folder after creating the shortcut, right-click `LaunchSpotify.vbs` > **Show more options > Send to > Desktop (create shortcut)** to make a fresh shortcut pointing to the new location.*

3. **Run Spotify**
   Double-click your new **`Spotify`** shortcut instead of the original Spotify icon. 
   * If Windows Defender shows a *"Windows protected your PC"* pop-up the first time you run `mute_spotify.exe`, click **More info** > **Run anyway**.

---

## How It Works
* **Smart Ad Detection:** Every 1 second, the program checks Spotify's window title. Regular songs always format the title as `Artist - Song Title`. When an ad plays (`Advertisement`, `Spotify`, or any title missing ` - `), Spotify is muted in the Windows Volume Mixer and unmuted as soon as your music resumes.
* **Auto-Exit:** The muter checks if `Spotify.exe` is still running. Once you close Spotify, `mute_spotify.exe` automatically shuts itself down so it never wastes background resources.

---

## Troubleshooting & Notes
* **Want to verify it's running?** Open **Task Manager** (`Ctrl + Shift + Esc`), go to the **Details** tab, and look for `mute_spotify.exe`.
* **Spotify minimizes to the system tray:** If you click the `X` on Spotify and have *"Close button should minimize the Spotify window"* enabled in Spotify's settings, Spotify stays running in the background—so `mute_spotify.exe` will stay active until you fully quit Spotify (right-click the Spotify tray icon > **Exit**).
* **Diagnostic Logging:** Logging is disabled (`LOGGING = False`) by default to keep your Desktop clean. If Spotify ever updates its window naming and stops muting ads, set `LOGGING = True` in the source code and rebuild to generate a `spotify_muter_log.txt` diagnostic file on your Desktop.
