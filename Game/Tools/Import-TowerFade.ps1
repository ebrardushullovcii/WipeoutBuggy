<# Makes the see-through paints for towers that stand between the camera and the car, out of the towers' own paints.
   Needs the imported towers and their joined meshes (build_tower_skins.py). No Blender or art cache. Writes only Content/Art/TowerFade. #>
param([string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$log = Join-Path $Game 'Saved\Logs\TowerFade.log'
if (Test-Path $log) { Remove-Item $log }
$job = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_tower_fade.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'TowerFade'
$job.Process.WaitForExit()
if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($job.Log)" }
$lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line })
$lines
if (-not ($lines -match 'WB: OK tower fade')) { throw "Not finished. See $log" }
