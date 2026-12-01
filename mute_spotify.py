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

# How often to check Spotify's title in seconds (0.05 = 50ms, 0.01 = 10ms)
POLL_INTERVAL = 0.05

comtypes.CoInitialize()

EnumWindows = ctypes.windll.user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
GetWindowText = ctypes.windll.user32.GetWindowTextW
GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
IsWindowVisible = ctypes.windll.user32.IsWindowVisible
GetWindowThreadProcessId = ctypes.windll.user32.GetWindowThreadProcessId

def is_spotify_running():
    output = subprocess.check_output(
        'tasklist /FI "IMAGENAME eq Spotify.exe"',
        creationflags=0x08000000
    )
    return b"spotify.exe" in output.lower()

def get_spotify_pids():
    pids = set()
    for session in AudioUtilities.GetAllSessions():
        if session.Process and session.Process.name().lower() == "spotify.exe":
            pids.add(session.Process.pid)
    return pids

def get_spotify_window_title(spotify_pids):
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
current_mute_state = None
spotify_pids = get_spotify_pids()
last_process_check = time.time()

while True:
    now = time.time()

    # Only run the heavy process/PID check once every 2 seconds
    if now - last_process_check >= 2.0:
        if not is_spotify_running():
            write_log("Spotify closed. Exiting muter.")
            sys.exit(0)
        spotify_pids = get_spotify_pids()
        last_process_check = now

    try:
        title = get_spotify_window_title(spotify_pids)
        if title:
            if title != last_title:
                write_log(f"Detected title: {title}")
                last_title = title

            should_mute = 1 if (title in ["Advertisement", "Spotify", "Spotify Free"] or " - " not in title) else 0

            # Only call Windows Audio API when the mute state actually changes
            if should_mute != current_mute_state:
                set_spotify_mute(should_mute)
                current_mute_state = should_mute

    except Exception as e:
        write_log(f"Error: {e}")

    time.sleep(POLL_INTERVAL)
