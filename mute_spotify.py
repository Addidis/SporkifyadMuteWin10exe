import ctypes
import time
from pycaw.pycaw import AudioUtilities

EnumWindows = ctypes.windll.user32.EnumWindows
EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int))
GetWindowText = ctypes.windll.user32.GetWindowTextW
GetWindowTextLength = ctypes.windll.user32.GetWindowTextLengthW
IsWindowVisible = ctypes.windll.user32.IsWindowVisible

def get_window_titles():
    titles = []
    def foreach_window(hwnd, lParam):
        if IsWindowVisible(hwnd):
            length = GetWindowTextLength(hwnd)
            buff = ctypes.create_unicode_buffer(length + 1)
            GetWindowText(hwnd, buff, length + 1)
            titles.append(buff.value)
        return True
    EnumWindows(EnumWindowsProc(foreach_window), 0)
    return titles

def set_spotify_mute(mute_state):
    sessions = AudioUtilities.GetAllSessions()
    for session in sessions:
        if session.Process and session.Process.name().lower() == "spotify.exe":
            session.SimpleAudioVolume.SetMute(mute_state, None)

while True:
    time.sleep(1)  # Checks every 1 second
    titles = get_window_titles()
    
    # Spotify changes its window title to "Advertisement" or just "Spotify" during ads
    if "Advertisement" in titles or "Spotify" in titles:
        set_spotify_mute(1)
    else:
        set_spotify_mute(0)
