$Game = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Project = Join-Path $Game 'WipeoutBuggy.uproject'

function Find-Engine([string]$Hint) {
  $places = @($Hint, 'D:\Epic Games\UE_5.9', 'C:\Program Files\Epic Games\UE_5.9')
  foreach ($p in $places) { if ($p -and (Test-Path "$p\Engine\Build\BatchFiles\Build.bat")) { return $p } }
  throw 'Unreal Engine 5.9 not found. Set the UE_ROOT environment variable to its folder.'
}

# The kind of processor a program or DLL is made for, from its own header: 0x8664 is 64 bit Intel and AMD. 0 when it isn't one.
function Get-Machine([string]$File) {
  $bytes = [IO.File]::ReadAllBytes($File)
  if ($bytes.Length -lt 64 -or $bytes[0] -ne 0x4D -or $bytes[1] -ne 0x5A) { return 0 }
  $at = [BitConverter]::ToInt32($bytes, 60)
  if ($at -lt 0 -or $at + 6 -gt $bytes.Length -or [BitConverter]::ToUInt32($bytes, $at) -ne 0x4550) { return 0 }
  [int][BitConverter]::ToUInt16($bytes, $at + 4)
}

# The files of the Visual C++ runtime that Unreal brings along for games, 64 bit Intel and AMD only. Of two with the same name, the newer one.
function Get-Runtime([string]$Engine) {
  $from = "$Engine\Engine\Binaries\ThirdParty\AppLocalDependencies\Win64"
  if (Test-Path "$from\x64") { $from = "$from\x64" }
  if (-not (Test-Path $from)) { return }
  # arm64ec calls itself 0x8664 too, so the folder's name counts as well.
  Get-ChildItem $from -Recurse -Filter *.dll | Where-Object { $_.FullName -notmatch '[\\/]arm64(ec)?[\\/]' -and (Get-Machine $_.FullName) -eq 0x8664 } |
    Group-Object Name | ForEach-Object { $_.Group | Sort-Object { $_.VersionInfo.FileVersionRaw } -Descending | Select-Object -First 1 }
}

# Puts them beside every program of a packaged game, where Windows looks first, and checks that the three every Unreal game needs are there.
function Add-Runtime($Files, [string]$Windows) {
  if (-not $Files) { Write-Warning "This Unreal brings no 64 bit runtime files in AppLocalDependencies, so the game relies on Microsoft's installer on other computers."; return }
  foreach ($folder in 'WipeoutBuggy\Binaries\Win64', 'Engine\Binaries\Win64') {
    $to = Join-Path $Windows $folder
    if (Test-Path $to) { $Files | ForEach-Object { Copy-Item $_.FullName $to -Force } }
  }
  foreach ($name in 'vcruntime140.dll', 'vcruntime140_1.dll', 'msvcp140.dll') {
    $there = Join-Path $Windows "WipeoutBuggy\Binaries\Win64\$name"
    if (-not (Test-Path $there) -or (Get-Machine $there) -ne 0x8664) { throw "No 64 bit $name got beside the game, so it would not start on a computer without Visual C++." }
  }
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

# What the merged towers and Whistler's lifeguards do to the big enemies and the bosses writes its own files, next to its .blend. Gives back the ones that belong to the crowd and the lifeguards, or the two that belong to the merged towers: the foam hat and the tongue.
# How a film gets its final form: on the graphics card where there's one that can, otherwise with four threads of the processor.
# The graphics card is four times as fast, and leaves the processor and gigabytes of memory to everyone else.
function Get-FilmCodec([string]$FFmpeg, [string]$Most, [string]$Buffer) {
  $ways = @(@('h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', '21', '-b:v', '0'), @('h264_videotoolbox', '-q:v', '65'))
  foreach ($way in $ways) {
    & $FFmpeg -y -loglevel quiet -f lavfi -i color=black:s=256x256:d=0.1 -c:v $way[0] -f null -
    if (-not $LASTEXITCODE) { return @('-c:v') + $way + @('-maxrate', $Most, '-bufsize', $Buffer, '-pix_fmt', 'yuv420p') }
  }
  return '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-threads', '4', '-maxrate', $Most, '-bufsize', $Buffer, '-pix_fmt', 'yuv420p'
}

function Export-BigMoves([string]$Blender, [string]$Art, [switch]$ForTowers) {
  $big = Join-Path $Art 'big-enemy-moves'; $from = 'guilty', 'snow-globe', 'car-wash', 'free-samples', 'carry-off', 'wrestling'
  if ($from | Where-Object { -not (Test-Path "$big\$_.blend") }) { return }
  $find = { @($from | ForEach-Object { Get-Item "$big\$_-*.glb" }) }
  $sources = @($from | ForEach-Object { "$big\$_.blend" }) + "$big\source\export.py", "$Art\merged-towers\car-wash\surfer-scrubbed.blend", "$Art\merged-towers\free-samples\surfer-lick.blend"
  $newest = (Get-Item $sources | Sort-Object LastWriteTime | Select-Object -Last 1).LastWriteTime
  $files = & $find
  if ($files.Count -ne 44 -or ($files | Where-Object { $_.LastWriteTime -lt $newest })) {
    Wait-Tool (Start-Tool $Blender (@('-b', '--factory-startup', '-t', '2', '--python-exit-code', '1', '-P', "$big\source\export.py", '--') + $from) 'export-big-moves')
    $files = & $find
    if ($files.Count -ne 44) { throw "Expected 44 files from big-enemy-moves, but there are $($files.Count)." }
  }
  $files | Where-Object { ($_.BaseName -in 'car-wash-SurferFoam', 'free-samples-SurferTongue') -eq [bool]$ForTowers }
}

# What bake_crowd.py needs to know about every boss whose .glb lies next to his .blend: his kind, and one look per damage step. With $Cache only those who aren't in the crowd there yet, or have a newer file.
function Get-BossLooks([string]$Art, [string]$Cache) {
  $bosses = @('SurfVan', 'Van', 'surf-van'), @('BoardGiant', 'Giant', 'board-giant'), @('KiteCaptain', 'Captain', 'kite-captain'), @('SharkRider', 'Shark', 'shark-rider'), @('SurferKing', 'King', 'surfer-king\surfer-king'),
    @('LordThermidor', 'Thermidor', 'lord-thermidor\lord-thermidor'), @('BigBrenda', 'Brenda', 'big-brenda\big-brenda'), @('ExcessBaggage', 'Baggage', 'excess-baggage\excess-baggage'), @('CuckooKlaus', 'Klaus', 'cuckoo-klaus\cuckoo-klaus'), @('PlanetGouda', 'Gouda', 'planet-gouda\planet-gouda'), @('RiggedRita', 'Rita', '..\road-trip\new-lands\bosses\rita'), @('RedLightFred', 'Fred', '..\road-trip\new-lands\bosses\fred'), @('Lefty', 'Lefty', '..\road-trip\new-lands\bosses\lefty')
  foreach ($b in $bosses) {
    $g = Join-Path $Art "bosses\$($b[2]).glb"
    if (-not (Test-Path $g)) { continue }
    if ($Cache) {
      $done = Join-Path $Cache "crowd\$($b[0])\bones_$($b[0]).exr"
      if ((Test-Path $done) -and (Get-Item $done).LastWriteTime -ge (Get-Item $g).LastWriteTime) { continue }
    }
    # The suitcase comes in three sizes, and looks 4 to 6 are the same three with plasters.
    $steps = @('0', '1', '2', '3') + @(if ($b[0] -eq 'ExcessBaggage') { '0D1', '1D1', '2D1' })
    for ($i = 0; $i -lt $steps.Count; $i++) { "$($b[0]):$($b[1])$i=$g#*$($steps[$i])" }
  }
}

# Runs one of the scripts that build on content that is already there, in an editor that can draw. It has to say "WB: OK <what>", and an old log never counts.
function Build-Alone([string]$Script, [string]$Name, [string]$What) {
  $log = Join-Path $Game "Saved\Logs\$Name.log"
  if (Test-Path $log) { Remove-Item $log }
  $p = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot $Script)", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") $Name
  $p.Process.WaitForExit()
  if (-not (Test-Path $log)) { throw "Unreal didn't start. See $($p.Log)" }
  $lines = @(Get-Content $log | Select-String 'WB:|LogPython: Error' | ForEach-Object { $_.Line })
  $lines
  if (-not ($lines -match "WB: OK $What")) { throw "Not finished. See $log" }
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
