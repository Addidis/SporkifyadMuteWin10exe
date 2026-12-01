import ctypes
import ctypes.wintypes
import time
import os
import sys
import subprocess
import comtypes
from pycaw.pycaw import AudioUtilities

# Set to True to create a diagnostic log on your Desktop, False to keep it clean
LOGGING = False

comtypes.CoInitialize()

EnumWindows = ctypes.windll.user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
GetWindowText = ctypes.windll.user32.GetWindowTextW
GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
IsWindowVisible = ctypes.windll.user32.IsWindowVisible
GetWindowThreadProcessId = ctypes.windll.user32.GetWindowThreadProcessId

def is_spotify_running():
    # Checks Windows processes silently without flashing a black command box
    output = subprocess.check_output(
        'tasklist /FI "IMAGENAME eq Spotify.exe"',
        creationflags=0x08000000
    )
    return b"spotify.exe" in output.lower()

def get_spotify_window_title():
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
            if pid.value in spotify_pids:
                length = GetWindowTextLength(hwnd)
                if length > 0:
                    buff = ctypes.create_unicode_buffer(length + 1)
                    GetWindowText(hwnd, buff, length + 1)
                    spotify_title = buff.value
                    return False
        return True

    EnumWindows(EnumWindowsProc(foreach_window), 0)
    return spotify_title

def set_spotify_mute(mute_state):
    for session in AudioUtilities.GetAllSessions():
        if session.Process and session.Process.name().lower() == "spotify.exe":
            session.SimpleAudioVolume.SetMute(mute_state, None)

def write_log(message):
    if LOGGING:
        log_path = os.path.join(os.path.expanduser("~"), "Desktop", "spotify_muter_log.txt")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(message + "\n")

# Wait up to 15 seconds for Spotify to finish launching
for _ in range(15):
    if is_spotify_running():
        break
    time.sleep(1)

last_title = ""

while True:
    # Automatically close this muter program as soon as Spotify exits
    if not is_spotify_running():
        write_log("Spotify closed. Exiting muter.")
        sys.exit(0)

    try:
        title = get_spotify_window_title()
        if title:
            if title != last_title:
                write_log(f"Detected title: {title}")
                last_title = title

            if title in ["Advertisement", "Spotify", "Spotify Free"] or " - " not in title:
                set_spotify_mute(1)
            else:
                set_spotify_mute(0)
    except Exception as e:
        write_log(f"Error: {e}")

    time.sleep(1)
