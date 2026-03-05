$projectDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$desktop    = [Environment]::GetFolderPath("Desktop")

$shell    = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut("$desktop\Prompt Agent.lnk")

$shortcut.TargetPath       = Join-Path $projectDir "launch.vbs"
$shortcut.WorkingDirectory = $projectDir
$shortcut.IconLocation     = Join-Path $projectDir "prompt_agent.ico"
$shortcut.Description      = "Turn plain English into expert LLM prompts"
$shortcut.Save()

Write-Host "Desktop shortcut created: $desktop\Prompt Agent.lnk"
