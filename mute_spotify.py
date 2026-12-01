import ctypes
import ctypes.wintypes
import time
import os
import sys
import comtypes
from pycaw.pycaw import AudioUtilities

# Set to True to create a diagnostic log on your Desktop, False to keep it clean
LOGGING = False

# How often to check Spotify's title in seconds (0.05 = 50ms)
POLL_INTERVAL = 0.05

comtypes.CoInitialize()

EnumWindows = ctypes.windll.user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
GetWindowText = ctypes.windll.user32.GetWindowTextW
GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
IsWindowVisible = ctypes.windll.user32.IsWindowVisible
GetWindowThreadProcessId = ctypes.windll.user32.GetWindowThreadProcessId

# Fast, zero-overhead Windows API to list all running Spotify.exe PIDs
TH32CS_SNAPPROCESS = 0x00000002

class PROCESSENTRY32(ctypes.Structure):
    _fields_ = [
        ("dwSize", ctypes.wintypes.DWORD),
        ("cntUsage", ctypes.wintypes.DWORD),
        ("th32ProcessID", ctypes.wintypes.DWORD),
        ("th32DefaultHeapID", ctypes.POINTER(ctypes.c_ulong)),
        ("th32ModuleID", ctypes.wintypes.DWORD),
        ("cntThreads", ctypes.wintypes.DWORD),
        ("th32ParentProcessID", ctypes.wintypes.DWORD),
        ("pcPriClassBase", ctypes.c_long),
        ("dwFlags", ctypes.wintypes.DWORD),
        ("szExeFile", ctypes.c_char * 260),
    ]

def get_all_spotify_pids():
    pids = set()
    hSnapshot = ctypes.windll.kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if hSnapshot == -1:
        return pids
    pe32 = PROCESSENTRY32()
    pe32.dwSize = ctypes.sizeof(PROCESSENTRY32)
    if ctypes.windll.kernel32.Process32First(hSnapshot, ctypes.byref(pe32)):
        while True:
            if pe32.szExeFile.decode("utf-8", errors="ignore").lower() == "spotify.exe":
                pids.add(pe32.th32ProcessID)
            if not ctypes.windll.kernel32.Process32Next(hSnapshot, ctypes.byref(pe32)):
                break
    ctypes.windll.kernel32.CloseHandle(hSnapshot)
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
    muted_any = False
    for session in AudioUtilities.GetAllSessions():
        if session.Process and session.Process.name().lower() == "spotify.exe":
            session.SimpleAudioVolume.SetMute(mute_state, None)
            muted_any = True
    return muted_any

def write_log(message):
    if LOGGING:
        log_path = os.path.join(os.path.expanduser("~"), "Desktop", "spotify_muter_log.txt")
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(message + "\n")

# Wait up to 15 seconds for Spotify.exe to appear
for _ in range(15):
    if get_all_spotify_pids():
        break
    time.sleep(1)

last_title = ""
current_mute_state = None
spotify_pids = get_all_spotify_pids()
last_process_check = time.time()

while True:
    now = time.time()

    # Refresh Spotify PIDs and check if Spotify closed every 1 second
    if now - last_process_check >= 1.0:
        spotify_pids = get_all_spotify_pids()
        if not spotify_pids:
            write_log("Spotify closed. Exiting muter.")
            sys.exit(0)
        last_process_check = now

    try:
        title = get_spotify_window_title(spotify_pids)
        if title:
            if title != last_title:
                write_log(f"Detected title: {title}")
                last_title = title

            should_mute = 1 if (title in ["Advertisement", "Spotify", "Spotify Free"] or " - " not in title) else 0

            # Only update state if an active Spotify audio session was actually found & muted
            if should_mute != current_mute_state:
                if set_spotify_mute(should_mute):
                    current_mute_state = should_mute

    except Exception as e:
        write_log(f"Error: {e}")

    time.sleep(POLL_INTERVAL)
