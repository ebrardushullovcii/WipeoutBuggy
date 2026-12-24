<#
.SYNOPSIS
  Gives the races' spectators and their boards lighter versions for far away. Unreal makes them from the imported models, so this needs no Blender.
  Run it after Import-Race.ps1 has placed the level. The game only uses them with the switch "Race: far spectators in their lighter versions". See docs\race-speed.md.
.EXAMPLE
  .\Lighten-People.ps1                   # every race that has spectators
  .\Lighten-People.ps1 -Track SaltRush   # one race
#>
param(
  [string]$Track = '',
  [string]$Engine = $env:UE_ROOT
)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$env:WB_TRACK = $Track
$log = Join-Path $Game 'Saved\Logs\LightenPeople.log'
$p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'lighten_people.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'lighten-people'
$p.Process.WaitForExit()
$lines = Get-Content $log | Select-String 'WB:|LogPython: Error|Traceback|  File '
$lines | ForEach-Object { $_.Line }
if (-not ($lines -match 'WB: OK people')) { throw "No lighter versions were made. See $log" }
Write-Host 'Done.'
