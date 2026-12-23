$Game = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Project = Join-Path $Game 'WipeoutBuggy.uproject'

function Find-Engine([string]$Hint) {
  $places = @($Hint, 'D:\Epic Games\UE_5.9', 'C:\Program Files\Epic Games\UE_5.9')
  foreach ($p in $places) { if ($p -and (Test-Path "$p\Engine\Build\BatchFiles\Build.bat")) { return $p } }
  throw 'Unreal Engine 5.9 not found. Set the UE_ROOT environment variable to its folder.'
}

function Start-Tool([string]$Exe, [string[]]$Arguments, [string]$Name) {
  $logs = Join-Path $Game 'Saved\Logs'
  New-Item -ItemType Directory -Force $logs | Out-Null
  $quoted = $Arguments | ForEach-Object { if ($_ -match '\s') { '"' + $_ + '"' } else { $_ } }
  $p = Start-Process $Exe -ArgumentList $quoted -PassThru -WindowStyle Hidden -RedirectStandardOutput "$logs\$Name.out.txt" -RedirectStandardError "$logs\$Name.err.txt"
  $null = $p.Handle # keeps the exit code readable
  [pscustomobject]@{ Process = $p; Name = $Name; Log = "$logs\$Name.out.txt" }
}

function Wait-Tool($Job) {
  $Job.Process.WaitForExit()
  if ($Job.Process.ExitCode -ne 0) { Get-Content $Job.Log -Tail 25; throw "$($Job.Name) failed ($($Job.Process.ExitCode)). See $($Job.Log)" }
}

# Runs build_content.py in Unreal for the given stages. Every single stage has to report that it's done, and an old log never counts.
function Build-Content([string]$Engine, [string]$Art, [string]$Stages, [string]$Name) {
  $env:WB_ART = $Art; $env:WB_STAGES = $Stages
  $log = Join-Path $Game "Saved\Logs\$Name.log"
  if (Test-Path $log) { Remove-Item $log }
  # Starts in an empty level. Opening the whole coast first would take memory for nothing.
  $p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_content.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") "$Name-content"
  $p.Process.WaitForExit()
  if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
  $lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line })
  $lines
  $done = $lines | ForEach-Object { if ($_ -match 'WB: OK (\w+)') { $Matches[1] } }
  $missing = $Stages -split ',' | Where-Object { $_ -notin $done }
  if ($missing) { throw "Not finished: $($missing -join ', '). See $log" }
}
