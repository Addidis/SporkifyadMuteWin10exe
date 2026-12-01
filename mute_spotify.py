import ctypes
import ctypes.wintypes
import time
import os
import comtypes
from pycaw.pycaw import AudioUtilities

# Initialize Windows COM for background audio control
comtypes.CoInitialize()

EnumWindows = ctypes.windll.user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
GetWindowText = ctypes.windll.user32.GetWindowTextW
GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
IsWindowVisible = ctypes.windll.user32.IsWindowVisible
GetWindowThreadProcessId = ctypes.windll.user32.GetWindowThreadProcessId

def get_spotify_window_title():
    # Find all Process IDs (PIDs) belonging to Spotify.exe
    spotify_pids = set()
    for session in AudioUtilities.GetAllSessions():
        if session.Process and session.Process.name().lower() == "spotify.exe":
            spotify_pids.add(session.Process.pid)

    spotify_title = None
    def foreach_window(hwnd, lParam):
        nonlocal spotify_title
        if IsWindowVisible(hwnd):
            pid = ctypes.wintypes.DWORD()
            GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            # Check if this visible window actually belongs to Spotify
            if pid.value in spotify_pids:
                length = GetWindowTextLength(hwnd)
                if length > 0:
                    buff = ctypes.create_unicode_buffer(length + 1)
                    GetWindowText(hwnd, buff, length + 1)
                    spotify_title = buff.value
                    return False  # Stop searching once found
        return True

    EnumWindows(EnumWindowsProc(foreach_window), 0)
    return spotify_title

def set_spotify_mute(mute_state):
    for session in AudioUtilities.GetAllSessions():
        if session.Process and session.Process.name().lower() == "spotify.exe":
            session.SimpleAudioVolume.SetMute(mute_state, None)

# Creates a log file on your Desktop so we can verify what it sees
log_path = os.path.join(os.path.expanduser("~"), "Desktop", "spotify_muter_log.txt")
last_title = ""

while True:
    try:
        title = get_spotify_window_title()
        if title:
            # Log whenever Spotify's title changes
            if title != last_title:
                with open(log_path, "a", encoding="utf-8") as f:
                    f.write(f"Detected title: {title}\n")
                last_title = title

            # Normal songs always have " - " (Artist - Song). Ads usually don't!
            if title in ["Advertisement", "Spotify", "Spotify Free"] or " - " not in title:
                set_spotify_mute(1)
            else:
                set_spotify_mute(0)
    except Exception as e:
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(f"Error: {e}\n")
            
    time.sleep(1)
