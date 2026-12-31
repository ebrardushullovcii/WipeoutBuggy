<#
.SYNOPSIS
  Builds the two new game modes, Tower Defense and Road Trip, in a folder of their own, checks both and measures how fast they are.
  Run it from that folder, which is a second worktree of the repo. It copies the art from the main folder and only reads there. The desktop version and every saved game stay as they are.
.EXAMPLE
  # From the main folder, with a commit that has both modes:
  git fetch origin <branch>; git worktree add --detach D:\wipeout-modes <commit>; pwsh -NoProfile -File D:\wipeout-modes\Game\Tools\Test-Modes.ps1 -From (Get-Location)
  .\Test-Modes.ps1 -Only speed    # after the first time: levels, look, speed or play
  .\Test-Modes.ps1 -NoQueue       # when whoever starts it already holds the turn: it would wait for itself otherwise
#>
param([string]$From, [ValidateSet('all', 'build', 'levels', 'look', 'speed', 'play')][string]$Only = 'all', [int]$Jobs = 3, [int]$KeepFreeGB = 40, [string]$Engine = $env:UE_ROOT, [switch]$NoQueue,
  [string]$Step, [string]$Saves) # the last two are only for itself
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$exe = "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"
$content = Join-Path $Game 'Content'
$said = [Collections.Generic.List[string]]::new()
$bad = [Collections.Generic.List[string]]::new()
$clock = [Diagnostics.Stopwatch]::StartNew()
$report = Join-Path $Game 'Saved\modes-report.txt'
$turn = 'D:/UnrealSetup/turn.sh'
# Saves and F1 values of the tests. A new folder every time, so nobody's own are read or written.
$saves = if ($Saves) { $Saves } else { Join-Path $Game "Saved\modes-$(Get-Date -Format yyyyMMdd-HHmmss)" }
New-Item -ItemType Directory -Force $saves | Out-Null

# Every heavy step takes a turn of its own in the shared queue, so others get theirs in between. A step that has to make room starts again later.
# That's why each one writes what it found only when it's done.
if (-not $Step) {
  $steps = @(
    if ($Only -in 'all', 'build') { 'build' }
    if ($Only -in 'all', 'build', 'levels') { 'levels' }
    if ($Only -in 'all', 'look') { 'tidetrip', 'tideisles' }
    if ($Only -in 'all', 'speed') { 'tidespeed', 'tripspeed' }
    if ($Only -in 'all', 'play') { 'tide', 'tidepad', 'tidewin', 'trip' }
  )
  if ($From) { $From = (Resolve-Path $From).Path }
  $shell = (Get-Process -Id $PID).Path
  $all = [Collections.Generic.List[string]]::new()
  foreach ($one in $steps) {
    $a = @('-NoProfile', '-File', $PSCommandPath, '-Step', $one, '-Saves', $saves, '-Jobs', $Jobs, '-KeepFreeGB', $KeepFreeGB, '-Engine', $Engine)
    if ($From) { $a += '-From', $From }
    if (-not $NoQueue -and (Test-Path $turn)) {
      $was = $env:PRIO
      # Compiling has a kind of its own in the queue. As 'unreal' it could run beside somebody else's compile.
      $kind = if ($one -eq 'build') { 'compile', 4300 } else { 'unreal', 4000 }
      # A measurement at the queue's usual, lowest priority says nothing.
      if ($one -like '*speed') { $env:PRIO = '0' }
      try { & (Join-Path $env:ProgramFiles 'Git\bin\bash.exe') $turn @kind $shell @a } finally { $env:PRIO = $was }
    } else { & $shell @a }
    $code = $LASTEXITCODE
    $found = Join-Path $saves "$one.txt"
    if (Test-Path $found) { foreach ($line in Get-Content $found) { if ($line.StartsWith('BAD ')) { $bad.Add($line.Substring(4)) } else { $all.Add($line) } } }
    elseif ($code) { $bad.Add("$one stopped with code $code"); $all.Add("$one DID NOT FINISH, see above and Saved\Logs") }
    if ($bad.Count -and $one -in 'build', 'levels') { break }
  }
  if ($Only -in 'all', 'look', 'play') { $all.Add("The pictures are in $(Join-Path $Game 'Saved\MenuTests')") }
  @($all) + $(if ($bad.Count) { "NOT GOOD: $($bad -join ', ')" } else { 'ALL GOOD' }) | Set-Content $report
  Write-Host "`n$(Get-Content -Raw $report)`nThe report: $report"
  exit [int]($bad.Count -gt 0)
}
# The game writes its picture settings when it ends. It gets a file of its own for that, always with the same quality, so measurements can be compared.
$settings = Join-Path $saves "$Step.ini"
@('[ScalabilityGroups]', 'sg.ResolutionQuality=100') + @('ViewDistance', 'AntiAliasing', 'Shadow', 'GlobalIllumination', 'Reflection', 'PostProcess', 'Texture', 'Effects', 'Foliage', 'Shading', 'Landscape' | ForEach-Object { "sg.${_}Quality=3" }) | Set-Content $settings

function Say([string]$Line) { $said.Add($Line); Write-Host ('{0:hh\:mm\:ss}  {1}' -f $clock.Elapsed, $Line) }

# One start of the game, with a limit. Only this very process is ever stopped.
function Play([string]$Name, [string]$Level, [string[]]$More, [int]$Minutes) {
  $log = Join-Path $Game "Saved\Logs\modes-$Name.log"
  $a = @($Project, "/Game/Maps/$Level", '-game', '-unattended', '-nosplash', '-nosound', '-RenderOffscreen', '-windowed', '-ResX=1920', '-ResY=1080', "-ProfileDir=$saves\$Name", "-TuneFile=$saves\$Name-f1.json", "-GameUserSettingsINI=$settings", "-abslog=$log") + $More
  $job = Start-Tool $exe $a "modes-$Name"
  if (-not $job.Process.WaitForExit($Minutes * 60000)) { $job.Process.Kill(); $job.Process.WaitForExit(); $bad.Add("$Name took longer than $Minutes minutes"); Say "$Name DID NOT FINISH" }
  elseif ($job.Process.ExitCode) { $bad.Add("$Name ended with code $($job.Process.ExitCode)") }
  $log
}

# A test of the menus says for each stop whether it was right.
function Check([string]$Name, [string]$Level, [string[]]$More = @(), [int]$Minutes = 6) {
  $log = Play $Name $Level (@("-MenuTest=$Name", "-MenuTag=modes-$Name") + $More) $Minutes
  $lines = @(if (Test-Path -LiteralPath $log) { Select-String -LiteralPath $log -Pattern 'MENU:|Ensure condition|Fatal error' | ForEach-Object { $_.Line -replace '^\[.*?\]\[.*?\]', '' } })
  $lines | Where-Object { $_ -match 'FAILED|SPEED|Ensure|Fatal' } | ForEach-Object { Say "  $($_ -replace '^LogTemp: Display: ', '')" }
  if ($lines -match 'ALL GOOD') { Say "$Name all good" } else { $bad.Add($Name); Say "$Name NOT GOOD, see $log" }
}

if ($Step -eq 'build') {
  if ($From) {
    $main = (Resolve-Path $From).Path
    if (Test-Path "$main\Game\Content") { $main = "$main\Game" }
    if ((Resolve-Path $main).Path -eq $Game) { throw 'This is the main folder. Run it from a worktree of its own.' }
    $size = (Get-ChildItem "$main\Content" -Recurse -File | Measure-Object Length -Sum).Sum / 1GB
    $free = (Get-PSDrive (Split-Path $Game -Qualifier).TrimEnd(':')).Free / 1GB
    $there = if (Test-Path $content) { (Get-ChildItem $content -Recurse -File | Measure-Object Length -Sum).Sum / 1GB } else { 0 }
    if ($free + $there - $size -lt $KeepFreeGB) { throw ('Not enough room: the art takes {0:n0} GB, {1:n0} GB are free, and {2} GB should stay free.' -f $size, $free, $KeepFreeGB) }
    Say ('Copying {0:n0} GB of art' -f $size)
    robocopy "$main\Content" $content /E /XO /XJ /MT:8 /R:1 /W:1 /NFL /NDL /NJH /NJS /NP | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "Copying the art failed ($LASTEXITCODE)." }
    $global:LASTEXITCODE = 0
    # What the light of a level is made from. Only the recipes are needed, no models.
    if (Test-Path "$main\ArtCache\map\layout.json") { New-Item -ItemType Directory -Force "$Game\ArtCache\map" | Out-Null; Copy-Item "$main\ArtCache\map\layout.json" "$Game\ArtCache\map" -Force }
  }
  if (-not (Test-Path "$content\Maps\Coast.umap")) { throw 'There is no art in this folder yet. Add -From with the main folder.' }
  Say 'Compiling'
  & (Join-Path $PSScriptRoot 'Build.ps1') -Engine $Engine -Jobs $Jobs
}
if ($Step -eq 'levels') {
  Say 'Importing the pictures of both modes'
  & (Join-Path $PSScriptRoot 'Import-Art.ps1') -Only screens -NoBlender -Engine $Engine
  Say 'Building the levels of both modes'
  & (Join-Path $PSScriptRoot 'Import-Art.ps1') -Only tide -NoBlender -Engine $Engine
  $log = Join-Path $Game 'Saved\Logs\BuildBlank.log'
  Wait-Tool (Start-Tool $exe @($Project, "-ExecutePythonScript=$(Join-Path $PSScriptRoot 'build_blank.py')", '-ini:Engine:[/Script/EngineSettings.GameMapsSettings]:EditorStartupMap=/Engine/Maps/Entry', '-unattended', '-nosplash', '-RenderOffscreen', '-nosound', "-abslog=$log") 'build-blank')
  # An older level may still lie there, so the log has to be clean too.
  if (Select-String -LiteralPath $log -Pattern 'LogPython: Error' -Quiet) { throw "Road Trip's level wasn't built. See $log" }
  foreach ($level in 'Tide', 'Blank') { if (-not (Test-Path "$content\Maps\$level.umap")) { throw "The level $level wasn't built. See Saved\Logs." } }
}
$fast = '-ExecCmds=r.VSync 0,t.MaxFPS 0'
switch ($Step) {
  'tidetrip' { Check 'tidetrip' 'Coast' }
  'tideisles' { Check 'tideisles' 'Tide' -Minutes 30 }
  'tidespeed' { Check 'tidespeed' 'Tide' @($fast) 15 }
  'tripspeed' {
    $result = Join-Path $Game 'Saved\TripTests\drive.json'
    if (Test-Path $result) { Remove-Item $result }
    $null = Play 'tripspeed' 'Blank' @('-TripTest=120', '-TripCrowd=600', '-TripSeed=7', $fast) 10
    if (Test-Path $result) { $r = Get-Content -Raw $result | ConvertFrom-Json; Say ('Road Trip with 600 people: {0:n1} fps on average, slowest 1 in 100 {1:n1} ms' -f $r.allFPS, $r.allP99ms) } else { $bad.Add('tripspeed'); Say 'tripspeed gave no result' }
  }
  'tide' { Check 'tide' 'Tide' }
  'tidepad' { Check 'tidepad' 'Tide' }
  'tidewin' { Check 'tidewin' 'Tide' @('-TideRush=5') 20 }
  'trip' { Check 'trip' 'Coast' @('-benchmark', '-UseFixedTimeStep', '-FPS=30') 25 }
}
@($said) + @($bad | ForEach-Object { "BAD $_" }) | Set-Content (Join-Path $saves "$Step.txt")
exit 0
