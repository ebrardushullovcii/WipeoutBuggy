# Checks a freshly packaged game before it may replace the desktop version, compares its speed with the old one,
# and keeps logs, crash files and test results of every version. Build.ps1 uses it. See docs/version-check.md.

# ---------------------------------------------------------------- where things are kept

# Not in the game's folder, because every new version replaces that one.
function Get-Kept {
  $dir = if ($env:WB_VERSIONS) { $env:WB_VERSIONS } else { Join-Path $env:LOCALAPPDATA 'WipeoutBuggy\Versions' }
  New-Item -ItemType Directory -Force $dir | Out-Null
  $dir
}

function Write-Json($Data, [string]$File) { ConvertTo-Json $Data -Depth 8 | Set-Content $File -Encoding UTF8 }
function Read-Json([string]$File) { if (Test-Path $File) { try { Get-Content $File -Raw | ConvertFrom-Json } catch { $null } } }

# Date, commit, and whether there were changes that aren't committed.
function Set-Version([string]$Folder) {
  $hash = ''; $changed = $false
  try {
    $hash = "$(git -C $Game rev-parse --short HEAD)".Trim()
    $changed = [bool](git -C $Game status --porcelain --untracked-files=no)
  } catch { $hash = '' }
  $name = (Get-Date).ToString('yyyy-MM-dd_HHmmss', [Globalization.CultureInfo]::InvariantCulture)
  if ($hash) { $name += "_$hash" }
  if ($changed) { $name += '-changed' }
  Write-Json ([ordered]@{ version = $name; commit = $hash; uncommitted_changes = $changed }) (Join-Path $Folder 'version.json')
}

# Versions from before this script have no stamp. The date of the game file names them.
function Get-Version([string]$Folder) {
  $stamp = Read-Json (Join-Path $Folder 'version.json')
  if ($stamp) { return $stamp.version }
  $exe = Get-Item (Join-Path $Folder 'Windows\WipeoutBuggy.exe') -ErrorAction SilentlyContinue
  if ($exe) { $exe.LastWriteTime.ToString('yyyy-MM-dd_HHmmss', [Globalization.CultureInfo]::InvariantCulture) + '_unstamped' }
}

# Copies what a packaged version wrote. -WithProgram adds the program and its debug file if it crashed, since a crash file can't be read without them.
function Save-Version([string]$Folder, [switch]$WithProgram) {
  if (-not (Test-Path $Folder)) { return }
  $name = Get-Version $Folder
  if (-not $name) { return }
  $root = Get-Kept
  $to = Join-Path $root $name
  New-Item -ItemType Directory -Force $to | Out-Null
  foreach ($file in 'version.json', 'check.json') { $from = Join-Path $Folder $file; if (Test-Path $from) { Copy-Item $from $to -Force } }
  $inside = Join-Path $Folder 'Windows\WipeoutBuggy'
  foreach ($part in 'Logs', 'Crashes') {
    $from = Join-Path $inside "Saved\$part"
    if (Test-Path $from) { New-Item -ItemType Directory -Force (Join-Path $to $part) | Out-Null; Copy-Item (Join-Path $from '*') (Join-Path $to $part) -Recurse -Force }
  }
  if ($WithProgram -and (Get-ChildItem (Join-Path $to 'Crashes') -Directory -ErrorAction SilentlyContinue)) {
    New-Item -ItemType Directory -Force (Join-Path $to 'Program') | Out-Null
    Get-ChildItem (Join-Path $inside 'Binaries\Win64\*') -Include *.exe, *.pdb -ErrorAction SilentlyContinue | ForEach-Object {
      if (-not (Test-Path (Join-Path $to "Program\$($_.Name)"))) { Copy-Item $_.FullName (Join-Path $to 'Program') }
    }
  }
  # Logs of the last 20 versions, programs of the last 2 that crashed. Only folders named by this script are ever removed.
  $all = @(Get-ChildItem $root -Directory | Where-Object Name -match '^\d{4}-\d\d-\d\d_\d{6}_' | Sort-Object Name -Descending)
  $all | Select-Object -Skip 20 | ForEach-Object { Remove-Item $_.FullName -Recurse -Force }
  $all | Select-Object -First 20 | ForEach-Object { Join-Path $_.FullName 'Program' } | Where-Object { Test-Path $_ } | Select-Object -Skip 2 | ForEach-Object { Remove-Item $_ -Recurse -Force }
}

# ---------------------------------------------------------------- playing by itself

# The packaged exe only starts the real game, so both have to go. This is always a game that this script started.
function Stop-Game($Process) { cmd /c "taskkill /PID $($Process.Id) /T /F >nul 2>&1" }

# Starts the packaged game in $Folder with a test and waits. The log goes to $Log, so the player's own logs stay as they are.
function Invoke-Game([string]$Folder, [string[]]$Arguments, [string]$Log, [int]$Seconds = 240) {
  if (Test-Path $Log) { Remove-Item $Log }
  $always = @('-RenderOffscreen', '-unattended', '-nosound', '-windowed', '-ResX=1280', '-ResY=720', "-abslog=$Log")
  $job = Start-Tool (Join-Path $Folder 'Windows\WipeoutBuggy.exe') ($always + $Arguments) "check-$([IO.Path]::GetFileNameWithoutExtension($Log))"
  $done = $job.Process.WaitForExit($Seconds * 1000)
  if (-not $done) { Stop-Game $job.Process; $null = $job.Process.WaitForExit(20000) }
  $lines = @(if (Test-Path $Log) { Get-Content $Log })
  $code = if ($done) { $job.Process.ExitCode } else { $null }
  # An Unreal crash prints its reason right after "Fatal error".
  $at = -1
  for ($i = 0; $i -lt $lines.Count; ++$i) { if ($lines[$i] -match 'Fatal error|Unhandled Exception|Assertion failed') { $at = $i; break } }
  $why = if ($at -ge 0) { ($lines[$at..([Math]::Min($at + 3, $lines.Count - 1))] | ForEach-Object { ($_ -replace '^\[.*?\]\[.*?\]', '' -replace '^\w+: (Error: )?', '').Trim() } | Where-Object { $_ -match '\w' } | Select-Object -Unique) -join ' / ' }
  [pscustomobject]@{
    TimedOut = -not $done
    Crashed = $at -ge 0
    Code = $code
    Why = "$why"
    Errors = @($lines | Where-Object { $_ -match 'Error: \S|Ensure condition failed' -and $_ -notmatch '\[Callstack\]|===' } | ForEach-Object { Get-Plain $_ } | Select-Object -Unique)
    Seconds = $Seconds
    Log = $Log
  }
}

# The same error reads the same every time: without the clock, numbers and addresses.
function Get-Plain([string]$Line) {
  $text = ($Line -replace '^\[.*?\]\[.*?\]', '' -replace '0x[0-9a-fA-F]+', '#' -replace '\d+([.,]\d+)?', '#').Trim()
  if ($text.Length -gt 220) { $text.Substring(0, 220) } else { $text }
}

# ---------------------------------------------------------------- what counts as failed

# Every answer below is a list with one plain sentence per problem. Notes are worth reading, but don't stop anything.
function Test-Drives($Result, $Plan, [string[]]$Names) {
  $bad = @(); $notes = @()
  if (-not $Result) { return @{ Bad = @('The test drive left no result.'); Notes = @() } }
  foreach ($name in $Names) {
    $run = @($Result.runs | Where-Object name -eq $name)[0]
    if (-not $run) { $bad += "The drive ""$name"" is missing from the result."; continue }
    $asked = @($Plan.runs | Where-Object name -eq $name)[0]
    # Weaving, random and holding runs have no finish. They always end when their time is over.
    $free = $asked -and @($asked.PSObject.Properties.Name | Where-Object { $_ -in 'weave', 'random', 'hold' })
    if ($run.result -ne 'finished' -and -not $free) { $bad += "The drive ""$name"" didn't reach its finish ($($run.result) after $($run.time) s and $($run.travelled) m)." }
    if ($run.max_speed -lt 3) { $bad += "In the drive ""$name"" the car hardly moved (fastest $($run.max_speed) m/s)." }
    $places = @($run.troubles | Where-Object { $_ })
    # Coordinates are metres east and north, as in the map notes. What the camera did is only a note.
    $where = @($places | Where-Object { $_ -notmatch '^camera|^rolled over' } | Select-Object -First 3) -join '; '
    $where = if ($where) { " ($where)" }
    if ($run.recoveries -gt 0) { $bad += "In the drive ""$name"" the car had to be put back on the road $($run.recoveries)x$where." }
    elseif ($run.stands -gt 0) { $bad += "In the drive ""$name"" the car didn't move for $($run.stands) s with the gas down$where." }
    foreach ($place in $places) { $notes += "${name}: $place" }
  }
  @{ Bad = $bad; Notes = $notes }
}

function Test-Round($Result) {
  $bad = @(); $notes = @()
  $round = if ($Result) { @($Result.rounds)[0] }
  if (-not $round) { return @{ Bad = @('The test round left no result.'); Notes = @() } }
  if ($round.result -eq 'took too long') { $bad += 'The test round never ended.' }
  if ($round.kills -le 0) { $bad += "Nobody was knocked out in $($round.seconds) s, neither by the car nor by the towers." }
  if ($round.speed -lt 1) { $bad += "The car hardly moved in the test round ($($round.speed) m/s on average)." }
  if (-not @($round.towers | Where-Object { $_ }).Count) { $notes += 'round: no tower was built' }
  foreach ($place in @($round.troubles | Where-Object { $_ })) { $notes += "round: $place" }
  @{ Bad = $bad; Notes = $notes }
}

# Plays one test. A crash counts at once. Anything else gets a second try, because Unreal now and then hangs while another program works hard.
function Invoke-Check([string]$Title, [string]$Folder, [string[]]$Arguments, [string]$Result, [scriptblock]$Judge, [string]$To, [string[]]$Known) {
  $notes = @()
  $file = Join-Path $Folder "Windows\WipeoutBuggy\Saved\$Result"
  $name = $Title -replace ' ', '-'
  foreach ($try in 1, 2) {
    Write-Host "Checking the new version: $Title$(if ($try -eq 2) { ', second try' })..."
    if (Test-Path $file) { Remove-Item $file }
    $played = Invoke-Game $Folder $Arguments (Join-Path $To "$name-$try.log")
    $wrote = Test-Path $file
    if ($wrote) { Copy-Item $file (Join-Path $To "$name-$try.json") -Force }
    $bad = @()
    if ($played.Crashed) { $bad += "The game crashed in the $Title. $($played.Why)" }
    elseif ($played.Code -and -not $wrote) { $bad += "The game closed with code $($played.Code) before the $Title was done." }
    elseif ($played.TimedOut) { $bad += "The $Title wasn't done after $($played.Seconds) s, so the game hung or was far too slow." }
    else {
      $say = & $Judge (Read-Json $file)
      $bad += $say.Bad
      foreach ($one in $say.Notes) { if ($one -notin $notes) { $notes += $one } }
      if ($played.Code) { $notes += "The $Title was done, but the game closed with code $($played.Code)" }
      if ($null -ne $Known) {
        $fresh = @($played.Errors | Where-Object { $_ -notin $Known })
        $bad += @($fresh | Select-Object -First 5 | ForEach-Object { "New error in the log: $_" })
        if ($fresh.Count -gt 5) { $bad += "And $($fresh.Count - 5) more kinds of new errors, see the log." }
      }
    }
    if (-not $bad -or $played.Crashed) { break }
    if ($try -eq 1) { $notes += $bad | ForEach-Object { "first try of the ${Title}: $_" } }
  }
  # What went wrong twice is a problem, not a note.
  $notes = @($notes | Where-Object { $_ -notin @($bad | ForEach-Object { "first try of the ${Title}: $_" }) })
  [pscustomobject]@{ Bad = @($bad); Notes = @($notes); Errors = @($played.Errors); Log = $played.Log }
}

# ---------------------------------------------------------------- speed

function Get-Middle([double[]]$Numbers) { $s = @($Numbers | Sort-Object); $s[[Math]::Floor($s.Count / 2)] }

# Slower only counts when it's more than the limit AND more than the old version's own ups and downs.
function Compare-Speed($Old, $New) {
  $say = @()
  foreach ($kind in @(@('median_fps', 'Usual speed', 0.05), @('low_1_fps', 'Slowest 1% of the pictures', 0.10))) {
    $was = @($Old | ForEach-Object { [double]$_.($kind[0]) }); $is = @($New | ForEach-Object { [double]$_.($kind[0]) })
    $a = Get-Middle $was; $b = Get-Middle $is
    if ($a -le 0) { continue }
    $range = $was | Measure-Object -Maximum -Minimum
    $slower = ($a - $b) -gt $a * $kind[2] -and ($a - $b) -gt ($range.Maximum - $range.Minimum)
    $say += [pscustomobject]@{ What = $kind[1]; Old = $a; New = $b; Percent = [Math]::Round(($b / $a - 1) * 100, 1); Slower = $slower }
  }
  $say
}

# Old and new take turns, so a warm PC or a busy moment hits both.
function Measure-Speed([string]$Old, [string]$New, [string]$To) {
  $out = [pscustomobject]@{ Bad = @(); Notes = @(); Lines = @(); Log = '' }
  if (-not (Test-Path (Join-Path $Old 'Windows\WipeoutBuggy.exe'))) { $out.Notes += 'speed: not compared, there is no old version yet'; return $out }
  if (Get-Process WipeoutBuggy* -ErrorAction SilentlyContinue) { $out.Notes += 'speed: not compared, because the game is open'; return $out }
  # Both with the player's picture settings.
  $ini = 'Windows\WipeoutBuggy\Saved\Config\Windows\GameUserSettings.ini'
  if (Test-Path (Join-Path $Old $ini)) { New-Item -ItemType Directory -Force (Split-Path (Join-Path $New $ini)) | Out-Null; Copy-Item (Join-Path $Old $ini) (Join-Path $New $ini) -Force }
  $runs = @{ old = @(); new = @() }
  foreach ($turn in 1..3) {
    foreach ($which in 'old', 'new') {
      Write-Host "Measuring speed: $which version, $turn of 3..."
      $folder = if ($which -eq 'old') { $Old } else { $New }
      $file = Join-Path $folder 'Windows\WipeoutBuggy\Saved\RoundTests\speed.json'
      if (Test-Path $file) { Remove-Item $file }
      $played = Invoke-Game $folder @('-RoundTest=crowd', '-RoundTag=speed', '-ExecCmds=t.MaxFPS 0, r.VSync 0') (Join-Path $To "speed-$which-$turn.log")
      $data = Read-Json $file
      if ($data -and -not $played.Crashed -and -not $played.TimedOut -and @($data.rounds)[0].median_fps) { $runs[$which] += @($data.rounds)[0]; continue }
      if ($which -eq 'new' -and $played.Crashed) { $out.Bad += "The game crashed with the biggest crowd. $($played.Why)"; $out.Log = $played.Log }
      else { $out.Notes += "speed: not compared, the $which version gave no result in turn $turn" }
      return $out
    }
  }
  foreach ($one in Compare-Speed $runs.old $runs.new) {
    $text = '{0}: {1:0} fps before, {2:0} fps now ({3:+0.0;-0.0;0}%)' -f $one.What, $one.Old, $one.New, $one.Percent
    if ($one.Slower) { $text += '  SLOWER' }
    $out.Lines += $text
  }
  $mb = [Math]::Round((Get-ChildItem (Join-Path $New 'Windows\WipeoutBuggy\Content') -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1MB)
  [pscustomobject]@{ version = Get-Version $New; median_fps = Get-Middle $runs.new.median_fps; low_1_fps = Get-Middle $runs.new.low_1_fps; worst_ms = Get-Middle $runs.new.worst_ms; content_mb = $mb; compared_with = Get-Version $Old; old_median_fps = Get-Middle $runs.old.median_fps; old_low_1_fps = Get-Middle $runs.old.low_1_fps } |
    Export-Csv (Join-Path (Get-Kept) 'speed.csv') -Append -NoTypeInformation -Encoding UTF8
  $out
}

# ---------------------------------------------------------------- all together

# Checks the version waiting in $New. The answer goes into its check.json, and -Swap reads it.
function Test-Version([string]$New, [string]$Old, [switch]$NoSpeed) {
  $verdict = Join-Path $New 'check.json'
  if (Test-Path $verdict) { Remove-Item $verdict }
  $to = Join-Path (Join-Path (Get-Kept) (Get-Version $New)) 'Checks'
  New-Item -ItemType Directory -Force $to | Out-Null
  $list = Join-Path (Get-Kept) 'known-errors.txt'
  $known = if (Test-Path $list) { , @(Get-Content $list | Where-Object { $_ }) } else { $null }
  $names = 'garage', 'weave_keys', 'trick_backflip'
  $file = Join-Path $Game 'Tests\drives.json'
  $plan = Read-Json $file
  $parts = @(Invoke-Check 'test drive' $New @("-DriveTest=$($names -join '+')", "-DriveFile=$file", '-DriveTag=package') 'DriveTests\package.json' { param($r) Test-Drives $r $plan $names } $to $known)
  # And a piece of a round, with towers, crowd and screens.
  $parts += Invoke-Check 'test round' $New @('-RoundTest=mixed', '-RoundTag=package', '-FromWave=4', '-Xp=900', '-RoundSeconds=45') 'RoundTests\package.json' { param($r) Test-Round $r } $to $known
  $speed = $null
  # No need to measure a version that already failed.
  if (-not $NoSpeed -and -not @($parts.Bad | Where-Object { $_ }).Count) { $speed = Measure-Speed $Old $New $to; $parts += $speed }
  $bad = @($parts.Bad | Where-Object { $_ } | Select-Object -Unique); $notes = @($parts.Notes | Where-Object { $_ })
  $errors = @($parts.Errors | Where-Object { $_ } | Select-Object -Unique)
  Write-Json ([ordered]@{ version = Get-Version $New; passed = -not $bad.Count; problems = $bad; notes = $notes; speed = @(if ($speed) { $speed.Lines }); errors = $errors; files = $to }) $verdict
  Save-Version $New
  if ($notes) { Write-Host 'Worth a look, but no reason to stop:'; $notes | ForEach-Object { Write-Host "  - $_" } }
  if ($null -eq $known -and $errors) { Write-Host "$($errors.Count) kinds of errors in the log. They become the list of known ones once this version is on the desktop." }
  if ($speed) { $speed.Lines | ForEach-Object { Write-Host $_ } }
  if ($speed -and ($speed.Lines -match 'SLOWER$')) { Write-Warning 'The new version is slower than the one on the desktop. This only warns. Close other programs and measure again with -Check before you believe it.' }
  if ($bad) { return Show-Problems $New }
  Write-Host "The new version passed. Logs and results: $to"
}

# Says why a version isn't good enough. Empty when it is.
function Get-Problems([string]$New) {
  $check = Read-Json (Join-Path $New 'check.json')
  if (-not $check) { return 'It was never checked to the end.' }
  if (-not $check.passed) { @($check.problems) }
}

function Show-Problems([string]$New) {
  $check = Read-Json (Join-Path $New 'check.json')
  Write-Host ''
  Write-Host 'THE NEW VERSION FAILED ITS CHECK' -ForegroundColor Red
  Get-Problems $New | ForEach-Object { Write-Host "  - $_" -ForegroundColor Red }
  if ($check) { Write-Host "  Logs and results: $($check.files)" }
  Write-Host '  Check it again without packaging:   .\Build.ps1 -Check'
  Write-Host '  Put it on the desktop all the same: .\Build.ps1 -Swap -Anyway'
  Write-Host ''
}

# What the accepted version still writes into its log is known from now on.
function Add-KnownErrors([string]$Folder) {
  $check = Read-Json (Join-Path $Folder 'check.json')
  if (-not $check) { return }
  $list = Join-Path (Get-Kept) 'known-errors.txt'
  $all = @(if (Test-Path $list) { Get-Content $list }) + @($check.errors) | Where-Object { $_ } | Select-Object -Unique
  Set-Content $list @($all) -Encoding UTF8
}
