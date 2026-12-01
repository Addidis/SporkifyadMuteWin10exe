Set WshShell = CreateObject("WScript.Shell")
WshShell.Run "spotify:", 1, False
WshShell.Run """" & Replace(WScript.ScriptFullName, WScript.ScriptName, "mute_spotify.exe") & """", 0, False
