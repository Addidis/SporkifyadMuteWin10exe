Set fso = CreateObject("Scripting.FileSystemObject")
Set WshShell = CreateObject("WScript.Shell")

scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
exePath = """" & scriptDir & "\bin\mute_spotify.exe"""

WshShell.Run "spotify:", 1, False
WshShell.Run exePath, 0, False
