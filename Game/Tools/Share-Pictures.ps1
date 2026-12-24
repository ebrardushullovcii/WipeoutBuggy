<#
.SYNOPSIS
  Keeps one of every picture that was imported several times, and lets all materials use that one. Run it after an import, with the editor closed.
.EXAMPLE
  .\Share-Pictures.ps1 -OnlyLook   # lists the copies and changes nothing
  .\Share-Pictures.ps1
#>
param([switch]$OnlyLook, [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine; $log = Join-Path $Game 'Saved\Logs\SharePictures.log'
if (Test-Path $log) { Remove-Item $log }
$env:WB_ONLY_LOOK = if ($OnlyLook) { '1' } else { '' }
$p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'share_pictures.py')", '-unattended', '-nosplash', '-nullrhi', '-nosound', "-abslog=$log") 'SharePictures'
$p.Process.WaitForExit()
if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
$lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line }); $lines
if (-not ($lines -match 'WB: OK shared')) { throw "Not finished. See $log" }
