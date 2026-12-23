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
