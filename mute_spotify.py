import time
import os
import sys
import comtypes
import psutil
import win32gui
import win32process
from pycaw.pycaw import AudioUtilities

# Set to True to create a diagnostic log on your Desktop, False to disable logging
LOGGING = True
POLL_INTERVAL = 0.05

# Seconds a real song title ("Artist - Song") must stay visible before unmuting.
# Prevents split-second title flickers between back-to-back ads from leaking audio.
UNMUTE_DELAY_SECONDS = 0.75

comtypes.CoInitialize()

LOG_HEADER = """================================================================================
SPOTIFY AD MUTER - DIAGNOSTIC LOG & AI TROUBLESHOOTING CONTEXT
================================================================================
HUMAN-READABLE EXPLANATION:
This file records Spotify window title changes detected by mute_spotify.exe.
If Spotify updates its app and an advertisement fails to mute, upload or paste
this entire file into a Gemini AI chat. The structured block below tells the AI
how this program works, how it is compiled via GitHub Actions, and how to give
you updated code to fix the new ad format. You can safely delete this file at
any time; it will automatically recreate itself unless LOGGING = False is set.

--- BEGIN MACHINE-READABLE AI CONTEXT ---
{
  "project": "Spotify Ad Muter (Windows 10/11)",
  "architecture": {
    "language": "Python 3.11",
    "dependencies": ["pycaw", "comtypes", "pywin32", "psutil", "nuitka"],
    "audio_control": "pycaw AudioUtilities.GetAllSessions() targeting all sessions where session.Process.name().lower() == 'spotify.exe'",
    "process_detection": "win32gui.EnumWindows + psutil.Process(pid).name() matching 'spotify.exe'",
    "lifecycle": "Launched silently via Spotify AD muter Launcher.VBS alongside 'spotify:'. Waits up to 15s for Spotify window; auto-exits via sys.exit(0) if no visible Spotify windows exist for 3s (60 ticks at 50ms).",
    "build_pipeline": "Compiled on Windows runner via GitHub Actions (.github/workflows/build.yml) using Nuitka --standalone."
  },
  "detection_rule": {
    "poll_interval_seconds": 0.05,
    "unmute_debounce_seconds": 0.75,
    "current_mute_condition": "Any visible Spotify window has an empty title '', is in ['Advertisement', 'Spotify', 'Spotify Free'], or does not contain ' - '. Continuously enforces mute=1 across all Spotify audio sessions throughout the entire ad break; requires 0.75s of continuous song title before unmuting.",
    "known_failure_modes": [
      "Spotify introduces a new ad window title containing ' - ' (e.g., 'Brand - Promo'), bypassing the ' - ' not in title check.",
      "Spotify plays ad audio through a helper process not named 'spotify.exe' (e.g., WebView2 or browser helper)."
    ]
  },
  "ai_assistant_instructions": [
    "1. Analyze the timestamped window title logs below to identify the exact title list or pattern that failed to trigger mute=1.",
    "2. Provide the user with updated mute_spotify.py code that handles the new pattern while preserving the LOGGING header, continuous mute enforcement during ads, 0.75s unmute debounce, Spotify-only pycaw muting, and 3s auto-exit logic.",
    "3. Remind the user to commit the updated mute_spotify.py to GitHub, run the 'Build Windows EXE' workflow under Actions, download the new artifact, and replace their old bin folder."
  ]
}
--- END MACHINE-READABLE AI CONTEXT ---

=== LIVE DIAGNOSTIC LOG ===
"""

def write_log(message):
    if LOGGING:
        log_path = os.path.join(os.path.expanduser("~"), "Desktop", "spotify_muter_log.txt")
        file_exists = os.path.exists(log_path)
        with open(log_path, "a", encoding="utf-8") as f:
            if not file_exists:
                f.write(LOG_HEADER)
            f.write(f"[{time.strftime('%H:%M:%S')}] {message}\n")

def get_spotify_pids():
    pids = set()
    for proc in psutil.process_iter(["pid", "name"]):
        try:
            if proc.info["name"] and proc.info["name"].lower() == "spotify.exe":
                pids.add(proc.info["pid"])
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return pids

def get_all_spotify_window_titles():
    spotify_pids = get_spotify_pids()
    if not spotify_pids:
        return []

    titles = []
    def foreach_window(hwnd, _):
        if win32gui.IsWindowVisible(hwnd):
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            if pid in spotify_pids:
                titles.append(win32gui.GetWindowText(hwnd))
        return True

    win32gui.EnumWindows(foreach_window, None)
    return titles

def set_spotify_mute(mute_state):
    muted_any = False
    for session in AudioUtilities.GetAllSessions():
        if session.Process and session.Process.name().lower() == "spotify.exe":
            if session.SimpleAudioVolume.GetMute() != mute_state:
                session.SimpleAudioVolume.SetMute(mute_state, None)
            muted_any = True
    return muted_any

write_log("=== Muter started ===")

# Wait up to 15 seconds for any visible Spotify window to appear
spotify_found = False
for _ in range(30):
    if get_all_spotify_window_titles():
        spotify_found = True
        write_log("Found Spotify window!")
        break
    time.sleep(0.5)

if not spotify_found:
    write_log("Timed out waiting for Spotify window. Exiting.")
    sys.exit(0)

last_titles = None
current_mute_state = None
missing_ticks = 0
song_title_stable_since = None

while True:
    try:
        titles = get_all_spotify_window_titles()
        if not titles:
            missing_ticks += 1
            if missing_ticks >= 60:
                write_log("Spotify window gone for 3s. Exiting muter.")
                sys.exit(0)
        else:
            missing_ticks = 0
            if titles != last_titles:
                write_log(f"Visible titles: {titles}")
                last_titles = list(titles)

            # Check if ANY visible Spotify window indicates an ad
            ad_detected = False
            for t in titles:
                if t.strip() == "" or t in ["Advertisement", "Spotify", "Spotify Free"] or " - " not in t:
                    ad_detected = True
                    break

            if ad_detected:
                song_title_stable_since = None
                if set_spotify_mute(1):
                    if current_mute_state != 1:
                        write_log(f"Mute set to 1 | Titles: {titles}")
                        current_mute_state = 1
            else:
                if song_title_stable_since is None:
                    song_title_stable_since = time.time()

                if current_mute_state is None or (current_mute_state == 1 and (time.time() - song_title_stable_since) >= UNMUTE_DELAY_SECONDS):
                    if set_spotify_mute(0):
                        if current_mute_state != 0:
                            write_log(f"Mute set to 0 | Titles: {titles}")
                            current_mute_state = 0
    except Exception:
        pass

    time.sleep(POLL_INTERVAL)
