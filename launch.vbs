Set fso = CreateObject("Scripting.FileSystemObject")
Set WshShell = CreateObject("WScript.Shell")

appDir = fso.GetParentFolderName(WScript.ScriptFullName)
batFile = appDir & "\launch.bat"

If Not fso.FileExists(batFile) Then
    MsgBox "Could not find launch.bat in:" & vbCrLf & appDir, vbCritical, "Prompt Agent"
    WScript.Quit
End If

WshShell.Run """" & batFile & """", 0, False

WScript.Sleep 5000
WshShell.Run "cmd /c start http://localhost:8501", 0, False
