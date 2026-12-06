$ErrorActionPreference = 'Stop'

$launcher = (Get-Command togpt-gui.exe -CommandType Application).Source
$programs = [Environment]::GetFolderPath('Programs')
$shortcutPath = Join-Path $programs 'toGPT.lnk'
$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($shortcutPath)
$shortcut.TargetPath = $launcher
$shortcut.WorkingDirectory = $env:USERPROFILE
$shortcut.IconLocation = "$(Join-Path $PSScriptRoot 'togpt_gui\copy-files.ico'),0"
$shortcut.Description = 'Copy files and directory trees to the clipboard'
$shortcut.Save()
Write-Output $shortcutPath
