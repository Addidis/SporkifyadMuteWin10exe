import ctypes
import ctypes.wintypes
import time
import os
import sys
import comtypes
from pycaw.pycaw import AudioUtilities

# Set to True to create a diagnostic log on your Desktop, False to disable logging
LOGGING = True
POLL_INTERVAL = 0.05

comtypes.CoInitialize()

EnumWindows = ctypes.windll.user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
GetWindowText = ctypes.windll.user32.GetWindowTextW
GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
IsWindowVisible = ctypes.windll.user32.IsWindowVisible
GetWindowThreadProcessId = ctypes.windll.user32.GetWindowThreadProcessId

OpenProcess = ctypes.windll.kernel32.OpenProcess
CloseHandle = ctypes.windll.kernel32.CloseHandle
QueryFullProcessImageNameW = ctypes.windll.kernel32.QueryFullProcessImageNameW
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000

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
    "dependencies": ["pycaw", "comtypes", "pyinstaller"],
    "audio_control": "pycaw AudioUtilities.GetAllSessions() targeting only session.Process.name().lower() == 'spotify.exe'",
    "process_detection": "Windows API EnumWindows + QueryFullProcessImageNameW matching '\\\\spotify.exe' (avoids 64-bit ctypes struct alignment issues)",
    "lifecycle": "Launched silently via LaunchSpotify.vbs alongside 'spotify:'. Waits up to 15s for Spotify window; auto-exits via sys.exit(0) if Spotify window is missing for 3s (60 ticks at 50ms).",
    "build_pipeline": "Compiled on Windows runner via GitHub Actions (.github/workflows/build.yml) using 'pyinstaller --onefile --noconsole mute_spotify.py' so end users do not need Python installed."
  },
  "detection_rule": {
    "poll_interval_seconds": 0.05,
    "current_mute_condition": "title in ['Advertisement', 'Spotify', 'Spotify Free'] or ' - ' not in title",
    "known_failure_modes": [
      "Spotify introduces a new ad window title containing ' - ' (e.g., 'Brand - Promo'), bypassing the ' - ' not in title check.",
      "Spotify opens a secondary visible popup window for video ads while the main window retains the previous 'Artist - Song' title (fix: enumerate all visible Spotify windows rather than returning False on the first match)."
    ]
  },
  "ai_assistant_instructions": [
    "1. Analyze the timestamped window title logs below to identify the exact title string or multi-window pattern that failed to trigger mute=1.",
    "2. Provide the user with updated mute_spotify.py code that handles the new pattern while preserving the LOGGING header, 50ms polling, Spotify-only pycaw muting, and 3s auto-exit logic.",
    "3. Remind the user to commit the updated mute_spotify.py to GitHub, run the 'Build Windows EXE' workflow under Actions, download the new artifact, right-click Properties -> Unblock the .exe, and replace their old mute_spotify.exe."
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

def is_pid_spotify(pid):
    hProcess = OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
    if not hProcess:
        return False
    buf = ctypes.create_unicode_buffer(512)
    size = ctypes.wintypes.DWORD(512)
    success = QueryFullProcessImageNameW(hProcess, 0, buf, ctypes.byref(size))
    CloseHandle(hProcess)
    if success:
        return buf.value.lower().endswith("\\spotify.exe")
    return False

def get_spotify_window_title():
    spotify_title = None
    def foreach_window(hwnd, lParam):
        nonlocal spotify_title
        if IsWindowVisible(hwnd):
            length = GetWindowTextLength(hwnd)
            if length > 0:
                pid = ctypes.wintypes.DWORD()
                GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if is_pid_spotify(pid.value):
                    buff = ctypes.create_unicode_buffer(length + 1)
                    GetWindowText(hwnd, buff, length + 1)
                    spotify_title = buff.value
                    return False
        return True

    EnumWindows(EnumWindowsProc(foreach_window), 0)
    return spotify_title

def set_spotify_mute(mute_state):
    muted_any = False
    for session in AudioUtilities.GetAllSessions():
        if session.Process and session.Process.name().lower() == "spotify.exe":
            session.SimpleAudioVolume.SetMute(mute_state, None)
            muted_any = True
    return muted_any

write_log("=== Muter started ===")

# Wait up to 15 seconds for Spotify's window to appear
spotify_found = False
for _ in range(30):
    if get_spotify_window_title() is not None:
        spotify_found = True
        write_log("Found Spotify window!")
        break
    time.sleep(0.5)

if not spotify_found:
    write_log("Timed out waiting for Spotify window. Exiting.")
    sys.exit(0)

last_title = ""
current_mute_state = None
missing_ticks = 0

while True:
    try:
        title = get_spotify_window_title()
        if title is None:
            missing_ticks += 1
            # Exit only if Spotify's window stays gone for 3 seconds (60 ticks at 50ms)
            if missing_ticks >= 60:
                write_log("Spotify window gone for 3s. Exiting muter.")
                sys.exit(0)
        else:
            missing_ticks = 0
            if title != last_title:
                write_log(f"Title changed to: '{title}'")
                last_title = title

            should_mute = 1 if (title in ["Advertisement", "Spotify", "Spotify Free"] or " - " not in title) else 0

            if should_mute != current_mute_state:
                success = set_spotify_mute(should_mute)
                write_log(f"Attempted mute={should_mute} | Audio session found={success}")
                if success:
                    current_mute_state = should_mute

    except Exception as e:
        write_log(f"Error: {e}")

    time.sleep(POLL_INTERVAL)
