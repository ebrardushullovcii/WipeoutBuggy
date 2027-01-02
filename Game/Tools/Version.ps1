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

# The title shows it, so a build for players isn't packed without one. 13.8's first package came out without a number because somebody had to remember it.
function Get-ReleaseNumber([switch]$Needed) {
  if ([string]::IsNullOrWhiteSpace($env:WB_DISPLAY_VERSION)) {
    if ($Needed) { throw "Packaging Shipping needs the release number for the title. Run this first, with the right number: `$env:WB_DISPLAY_VERSION = '13.8'" }
    return
  }
  $number = $env:WB_DISPLAY_VERSION.Trim()
  if ($number -notmatch '^[0-9]+(\.[0-9]+){1,3}$' -or $number.Length -gt 20) { throw 'WB_DISPLAY_VERSION must be a release number such as 13.8.' }
  $number
}

# Date, commit, configuration, and whether there were changes that aren't committed.
function Set-Version([string]$Folder, [string]$Config = 'Development', [switch]$DesktopShipping) {
  $hash = ''; $changed = $false
  try {
    $hash = "$(git -C $Game rev-parse --short HEAD)".Trim()
    $changed = [bool](git -C $Game status --porcelain --untracked-files=no)
  } catch { $hash = '' }
  $name = (Get-Date).ToString('yyyy-MM-dd_HHmmss', [Globalization.CultureInfo]::InvariantCulture)
  if ($hash) { $name += "_$hash" }
  if ($changed) { $name += '-changed' }
  $stamp = [ordered]@{ version = $name; commit = $hash; config = $Config; separate_friends = $true; separate_store = $true; uncommitted_changes = $changed; desktop_shipping = [bool]$DesktopShipping }
  # The same value reaches both halves of a desktop build and a table-only refresh.
  if ($number = Get-ReleaseNumber) { $stamp.displayVersion = $number }
  Write-Json $stamp (Join-Path $Folder 'version.json')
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
  # Older Shipping builds wrote desktop crashes into %LOCALAPPDATA%\WipeoutBuggy\Saved\Crashes unless -NotInstalled is passed.
  $stampFile = Join-Path $Folder 'version.json'
  $stamp = Read-Json $stampFile
  if ($stamp -and $stamp.config -eq 'Shipping' -and $null -eq $stamp.desktop_shipping -and (Test-Path $stampFile)) {
    $userCrashes = Join-Path $env:LOCALAPPDATA 'WipeoutBuggy\Saved\Crashes'
    if (Test-Path $userCrashes) {
      $since = (Get-Item $stampFile).LastWriteTime
      $recent = @(Get-ChildItem $userCrashes -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -ge $since })
      if ($recent.Count) {
        New-Item -ItemType Directory -Force (Join-Path $to 'Crashes') | Out-Null
        $recent | ForEach-Object { Copy-Item $_.FullName (Join-Path $to 'Crashes') -Recurse -Force }
      }
    }
  }
  if ($WithProgram -and (Get-ChildItem (Join-Path $to 'Crashes') -ErrorAction SilentlyContinue)) {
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

# Extracts a readable reason from a crash directory (CrashContext.runtime-xml or ShippingCrash_*.txt).
function Get-CrashWhy($Items) {
  foreach ($item in @($Items)) {
    if ($item.PSIsContainer) {
      $xmlPath = Join-Path $item.FullName 'CrashContext.runtime-xml'
      if (Test-Path $xmlPath) {
        $raw = Get-Content $xmlPath -Raw -ErrorAction SilentlyContinue
        if ($raw -match '<ErrorMessage>(.*?)</ErrorMessage>') { return ($Matches[1] -replace '&amp;', '&' -replace '&lt;', '<' -replace '&gt;', '>' -replace '\s+', ' ').Trim() }
      }
    } elseif ($item.Name -like 'ShippingCrash_*.txt') {
      $first = @(Get-Content $item.FullName -TotalCount 4 -ErrorAction SilentlyContinue | Where-Object { $_ -match '\w' }) -join ' / '
      if ($first) { return $first }
    }
  }
  ''
}

# Starts the packaged game in $Folder with a test and waits. The log goes to $Log, so the player's own logs stay as they are.
function Invoke-Game([string]$Folder, [string[]]$Arguments, [string]$Log, [int]$Seconds = 240, [switch]$Native) {
  if (Test-Path $Log) { Remove-Item $Log }
  $crashDir = Join-Path $Folder 'Windows\WipeoutBuggy\Saved\Crashes'
  $hadCrashes = @(if (Test-Path $crashDir) { Get-ChildItem $crashDir -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name })
  # -NotInstalled keeps Shipping test outputs and crashes inside $Folder instead of touching %LOCALAPPDATA%\WipeoutBuggy\Saved.
  $always = @('-NotInstalled', '-RenderOffscreen', '-unattended', '-nosound', '-windowed', "-abslog=$Log")
  if ($Native) { $always += '-ResX=1920', '-ResY=1080', '-ForceRes' }
  else { $always += '-ResX=1280', '-ResY=720' }
  $job = Start-Tool (Join-Path $Folder 'Windows\WipeoutBuggy.exe') ($always + $Arguments) "check-$([IO.Path]::GetFileNameWithoutExtension($Log))"
  $done = $job.Process.WaitForExit($Seconds * 1000)
  if (-not $done) { Stop-Game $job.Process; $null = $job.Process.WaitForExit(20000) }
  $lines = @(if (Test-Path $Log) { Get-Content $Log })
  $code = if ($done) { $job.Process.ExitCode } else { $null }
  $newCrashes = @(if (Test-Path $crashDir) { Get-ChildItem $crashDir -ErrorAction SilentlyContinue | Where-Object { $_.Name -notin $hadCrashes } })
  if ($newCrashes.Count) {
    $copyTo = Join-Path (Split-Path $Log) 'Crashes'
    New-Item -ItemType Directory -Force $copyTo | Out-Null
    $newCrashes | ForEach-Object { Copy-Item $_.FullName $copyTo -Recurse -Force }
  }
  # An Unreal crash prints its reason right after "Fatal error".
  $at = -1
  for ($i = 0; $i -lt $lines.Count; ++$i) { if ($lines[$i] -match 'Fatal error|Unhandled Exception|Assertion failed') { $at = $i; break } }
  $why = if ($at -ge 0) { ($lines[$at..([Math]::Min($at + 3, $lines.Count - 1))] | ForEach-Object { ($_ -replace '^\[.*?\]\[.*?\]', '' -replace '^\w+: (Error: )?', '').Trim() } | Where-Object { $_ -match '\w' } | Select-Object -Unique) -join ' / ' }
  if (-not $why -and $newCrashes.Count) { $why = Get-CrashWhy $newCrashes }
  [pscustomobject]@{
    TimedOut = -not $done
    Crashed = ($at -ge 0) -or ($newCrashes.Count -gt 0)
    Code = $code
    Why = "$why"
    Errors = @($lines | Where-Object { $_ -match 'Error: \S|Ensure condition failed' -and $_ -notmatch '\[Callstack\]|===' } | ForEach-Object { Get-Plain $_ } | Select-Object -Unique)
    # A paint that isn't allowed on its kind of model. Unreal only warns, and then draws the piece another way or in its grey default paint.
    WrongPaint = @($lines | Where-Object { $_ -match 'missing usage flag|Default Material will be used' } | ForEach-Object { Get-Plain $_ } | Select-Object -Unique)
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

# The test rounds of one start. Every round has to end and the car has to drive in every one of them.
# Knocking somebody out is partly luck in 45 seconds: the car makes most of the kills, and in about one round of eight it meets no easy group in time
# (6 of 50 seeds on 25 December 2026, in the game and in the simulation alike). So that only counts when no round of them has a single one.
function Test-Round($Result, [int]$Rounds = 1) {
  $bad = @(); $notes = @()
  $all = @(if ($Result) { @($Result.rounds) | Where-Object { $_ } })
  if (-not $all.Count) { return @{ Bad = @('The test round left no result.'); Notes = @() } }
  if ($all.Count -lt $Rounds) { $bad += "Only $($all.Count) of $Rounds test rounds left a result." }
  $n = 0
  foreach ($round in $all) {
    $n++; $which = if ($all.Count -gt 1) { " $n" } else { '' }
    if ($round.result -eq 'took too long') { $bad += "Test round$which never ended." }
    if ($round.speed -lt 1) { $bad += "The car hardly moved in test round$which ($($round.speed) m/s on average)." }
    if (-not @($round.towers | Where-Object { $_ }).Count) { $notes += "round${which}: no tower was built" }
    foreach ($place in @($round.troubles | Where-Object { $_ })) { $notes += "round${which}: $place" }
  }
  if (-not @($all | Where-Object { $_.kills -gt 0 }).Count) {
    $bad += "Nobody was knocked out in $($all.Count) test round$(if ($all.Count -ne 1) { 's' }) of $($all[0].seconds) s, neither by the car nor by the towers."
  }
  @{ Bad = $bad; Notes = $notes }
}

# The ghost cars' test writes one line of text: "GhostCars 5: 2178 damage, 121 wiped out in 9 s".
function Test-Ghosts([string]$File) {
  $line = @(if (Test-Path $File) { Get-Content $File | Where-Object { $_ -match 'GhostCars' } }) | Select-Object -First 1
  if (-not $line) { return @{ Bad = @('The ghost cars left no result.'); Notes = @() } }
  if ($line -notmatch '(\d+) wiped out' -or [int]$Matches[1] -lt 1) { return @{ Bad = @("The ghost cars knocked nobody out: $line"); Notes = @() } }
  @{ Bad = @(); Notes = @() }
}

# Plays one test. A crash counts at once. Anything else gets a second try, because Unreal now and then hangs while another program works hard.
function Invoke-Check([string]$Title, [string]$Folder, [string[]]$Arguments, [string]$Result, [scriptblock]$Judge, [string]$To, [string[]]$Known, [int]$Seconds = 240) {
  $notes = @()
  $file = Join-Path $Folder "Windows\WipeoutBuggy\Saved\$Result"
  $name = $Title -replace ' ', '-'
  foreach ($try in 1, 2) {
    Write-Host "Checking the new version: $Title$(if ($try -eq 2) { ', second try' })..."
    if (Test-Path $file) { Remove-Item $file }
    $played = Invoke-Game $Folder $Arguments (Join-Path $To "$name-$try.log") $Seconds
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
    # Whatever else happened in this run: a paint that may not be on its model is in every run again, so it fails at once.
    $bad += @($played.WrongPaint | Select-Object -First 3 | ForEach-Object { "A paint isn't allowed on its model: $_" })
    if (-not $bad -or $played.Crashed -or $played.WrongPaint) { break }
    if ($try -eq 1) { $notes += $bad | ForEach-Object { "first try of the ${Title}: $_" } }
  }
  # What went wrong twice is a problem, not a note.
  $notes = @($notes | Where-Object { $_ -notin @($bad | ForEach-Object { "first try of the ${Title}: $_" }) })
  [pscustomobject]@{ Bad = @($bad); Notes = @($notes); Errors = @($played.Errors); Log = $played.Log }
}

# ---------------------------------------------------------------- speed

function Get-Middle([double[]]$Numbers) {
  $s = @($Numbers | Sort-Object)
  if (-not $s.Count) { return 0 }
  $m = [Math]::Floor($s.Count / 2)
  if ($s.Count % 2 -eq 0) { ($s[$m - 1] + $s[$m]) / 2 } else { $s[$m] }
}

# Slower only counts when it's more than the limit AND more than the old version's own ups and downs.
function Compare-Speed($Old, $New) {
  $say = @()
  foreach ($kind in @(@('avg_fps', 'Average', 0.05), @('low_1_fps', 'Slowest 1%', 0.10))) {
    $was = @($Old | ForEach-Object { [double]$_.($kind[0]) }); $is = @($New | ForEach-Object { [double]$_.($kind[0]) })
    $a = Get-Middle $was; $b = Get-Middle $is
    if ($a -le 0) { continue }
    $range = $was | Measure-Object -Maximum -Minimum
    $slower = ($a - $b) -gt $a * $kind[2] -and ($a - $b) -gt ($range.Maximum - $range.Minimum)
    $say += [pscustomobject]@{ Key = $kind[0]; What = $kind[1]; Old = $a; New = $b; Percent = [Math]::Round(($b / $a - 1) * 100, 1); Slower = $slower }
  }
  $say
}

# Runs the fixed five-scene speed test (-SpeedTest=all, ~2 minutes) on one packaged folder.
function Invoke-SpeedRun([string]$Folder, [string]$Log, [string]$SaveAs) {
  $file = Join-Path $Folder 'Windows\WipeoutBuggy\Saved\SpeedTests\speed.json'
  if (Test-Path $file) { Remove-Item $file }
  $played = Invoke-Game $Folder @('-SpeedTest=all', '-SpeedTag=speed', '-Seed=1', '-ExecCmds=t.MaxFPS 0, r.VSync 0, sg.ResolutionQuality 100, r.ScreenPercentage 100') $Log 360
  $data = Read-Json $file
  if ($data -and (Test-Path $file)) { Copy-Item $file $SaveAs -Force }
  [pscustomobject]@{ Played = $played; Data = $data }
}

# Old and new take turns, so a warm PC or a busy moment hits both.
function Measure-Speed([string]$Old, [string]$New, [string]$To, [int]$Turns = 2) {
  $out = [pscustomobject]@{ Bad = @(); Notes = @(); Lines = @(); Log = ''; HasScenes = $false }
  if (Get-Process WipeoutBuggy* -ErrorAction SilentlyContinue) { $out.Notes += 'speed: not compared, because the game is open'; return $out }
  $hasOld = Test-Path (Join-Path $Old 'Windows\WipeoutBuggy.exe')
  $oldCheck = if ($hasOld) { Read-Json (Join-Path $Old 'check.json') } else { $null }
  $oldHasScenes = [bool]($oldCheck -and $oldCheck.speed_scenes)

  # Both with the player's picture settings.
  $ini = 'Windows\WipeoutBuggy\Saved\Config\Windows\GameUserSettings.ini'
  $srcIni = if ($hasOld -and (Test-Path (Join-Path $Old $ini))) { Join-Path $Old $ini } else { Join-Path $env:LOCALAPPDATA 'WipeoutBuggy\Saved\Config\Windows\GameUserSettings.ini' }
  if (Test-Path $srcIni) { New-Item -ItemType Directory -Force (Split-Path (Join-Path $New $ini)) | Out-Null; Copy-Item $srcIni (Join-Path $New $ini) -Force }

  $runs = @{ old = @(); new = @() }
  if (-not $hasOld -or -not $oldHasScenes) {
    # First build with -SpeedTest=all (or no desktop build yet): run once on the new version to verify no crash and save a baseline.
    Write-Host 'Measuring speed: new version (baseline, 5 scenes)...'
    $got = Invoke-SpeedRun $New (Join-Path $To 'speed-new-1.log') (Join-Path $To 'speed-new-1.json')
    if ($got.Played.Crashed) { $out.Bad += "The game crashed in the speed test. $($got.Played.Why)"; $out.Log = $got.Played.Log; return $out }
    if ($got.Played.WrongPaint) { $out.Bad += "A paint isn't allowed on its model (speed test): $($got.Played.WrongPaint[0])" }
    if (-not $got.Data -or $got.Played.TimedOut -or -not @($got.Data.scenes).Count) { $out.Notes += 'speed: baseline gave no result'; return $out }
    $runs.new += $got.Data
    $out.HasScenes = $true
    $out.Notes += if (-not $hasOld) { 'speed: not compared, there is no old version yet (baseline saved)' } else { 'speed: old desktop version is from before -SpeedTest; baseline saved for the next version' }
  } else {
    foreach ($turn in 1..$Turns) {
      foreach ($which in 'old', 'new') {
        Write-Host "Measuring speed: $which version, $turn of $Turns (5 scenes)..."
        $folder = if ($which -eq 'old') { $Old } else { $New }
        $got = Invoke-SpeedRun $folder (Join-Path $To "speed-$which-$turn.log") (Join-Path $To "speed-$which-$turn.json")
        if ($which -eq 'new' -and $got.Played.WrongPaint -and $turn -eq 1) { $out.Bad += "A paint isn't allowed on its model (speed test): $($got.Played.WrongPaint[0])" }
        if ($got.Data -and -not $got.Played.Crashed -and -not $got.Played.TimedOut -and @($got.Data.scenes).Count) { $runs[$which] += $got.Data; continue }
        if ($which -eq 'new' -and $got.Played.Crashed) { $out.Bad += "The game crashed in the speed test. $($got.Played.Why)"; $out.Log = $got.Played.Log }
        else { $out.Notes += "speed: not compared, the $which version gave no result in turn $turn" }
        return $out
      }
    }
    $out.HasScenes = $true
  }

  $mb = [Math]::Round((Get-ChildItem (Join-Path $New 'Windows\WipeoutBuggy\Content') -Recurse -File -ErrorAction SilentlyContinue | Measure-Object Length -Sum).Sum / 1MB)
  $newVer = Get-Version $New
  $oldVer = if ($runs.old.Count) { Get-Version $Old } else { '' }
  $sceneNames = @($runs.new[0].scenes | ForEach-Object { $_.name })
  $allNewAvg = @(); $allNewLow = @(); $allNewWorst = @(); $allOldAvg = @(); $allOldLow = @()

  foreach ($scene in $sceneNames) {
    $newList = @($runs.new | ForEach-Object { @($_.scenes | Where-Object { $_.name -eq $scene -and -not $_.skipped }) } | Where-Object { $_ })
    if (-not $newList.Count) {
      $skip = @($runs.new[0].scenes | Where-Object name -eq $scene)[0]
      if ($skip -and $skip.skipped) { $out.Notes += "speed ($scene): $($skip.skipped)" }
      continue
    }
    $oldList = @($runs.old | ForEach-Object { @($_.scenes | Where-Object { $_.name -eq $scene -and -not $_.skipped }) } | Where-Object { $_ })
    $title = if ($newList[0].display_name) { $newList[0].display_name } else { $scene }
    $avgFps = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.avg_fps })), 1)
    $lowFps = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.low_1_fps })), 1)
    $avgMs = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.avg_ms })), 2)
    $lowMs = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.low_1_ms })), 2)
    $worstMs = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.worst_ms })), 2)
    $gAvg = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.game_avg_ms })), 2)
    $gLow = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.game_low_1_ms })), 2)
    $gMax = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.game_worst_ms })), 2)
    $dAvg = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.draw_avg_ms })), 2)
    $dLow = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.draw_low_1_ms })), 2)
    $dMax = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.draw_worst_ms })), 2)
    $gpuAvg = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.gpu_avg_ms })), 2)
    $gpuLow = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.gpu_low_1_ms })), 2)
    $gpuMax = [Math]::Round((Get-Middle @($newList | ForEach-Object { [double]$_.gpu_worst_ms })), 2)

    $allNewAvg += $avgFps; $allNewLow += $lowFps; $allNewWorst += $worstMs
    $oldAvg = ''; $oldLow = ''

    if ($oldList.Count) {
      $cmp = @(Compare-Speed $oldList $newList)
      $cAvg = @($cmp | Where-Object Key -eq 'avg_fps')[0]
      $cLow = @($cmp | Where-Object Key -eq 'low_1_fps')[0]
      $oldAvg = if ($cAvg) { [Math]::Round($cAvg.Old, 1) } else { 0 }
      $oldLow = if ($cLow) { [Math]::Round($cLow.Old, 1) } else { 0 }
      $allOldAvg += [double]$oldAvg; $allOldLow += [double]$oldLow
      $pct = if ($cAvg) { $cAvg.Percent } else { 0 }
      $slower = [bool](($cAvg -and $cAvg.Slower) -or ($cLow -and $cLow.Slower))
      $text = '{0}: {1:0.0} -> {2:0.0} fps ({3:+0.0;-0.0;0}%) | 1%: {4:0.0} -> {5:0.0} fps | max {6:0.0} ms | game {7:0.0} / draw {8:0.0} / gpu {9:0.0} ms' -f $title, $oldAvg, $avgFps, $pct, $oldLow, $lowFps, $worstMs, $gAvg, $dAvg, $gpuAvg
      if ($slower) { $text += '  SLOWER' }
      $out.Lines += $text
    } else {
      $out.Lines += ('{0}: {1:0.0} fps | 1%: {2:0.0} fps | max {3:0.0} ms | game {4:0.0} / draw {5:0.0} / gpu {6:0.0} ms' -f $title, $avgFps, $lowFps, $worstMs, $gAvg, $dAvg, $gpuAvg)
    }

    [pscustomobject]@{
      version = $newVer; scene = $scene; map = $newList[0].map
      avg_fps = $avgFps; low_1_fps = $lowFps; avg_ms = $avgMs; low_1_ms = $lowMs; worst_ms = $worstMs
      game_avg_ms = $gAvg; game_low_1_ms = $gLow; game_worst_ms = $gMax
      draw_avg_ms = $dAvg; draw_low_1_ms = $dLow; draw_worst_ms = $dMax
      gpu_avg_ms = $gpuAvg; gpu_low_1_ms = $gpuLow; gpu_worst_ms = $gpuMax
      content_mb = $mb; compared_with = $oldVer; old_avg_fps = $oldAvg; old_low_1_fps = $oldLow
    } | Export-Csv (Join-Path (Get-Kept) 'speed-scenes.csv') -Append -NoTypeInformation -Encoding UTF8
  }

  # Also append one overall summary row to speed.csv so the long-term history stays unbroken.
  if ($allNewAvg.Count) {
    $sumNewAvg = [Math]::Round(($allNewAvg | Measure-Object -Average).Average, 1)
    $sumNewLow = [Math]::Round(($allNewLow | Measure-Object -Average).Average, 1)
    $sumNewWorst = [Math]::Round(($allNewWorst | Measure-Object -Maximum).Maximum, 1)
    $sumOldAvg = if ($allOldAvg.Count) { [Math]::Round(($allOldAvg | Measure-Object -Average).Average, 1) } else { '' }
    $sumOldLow = if ($allOldLow.Count) { [Math]::Round(($allOldLow | Measure-Object -Average).Average, 1) } else { '' }
    [pscustomobject]@{ version = $newVer; median_fps = $sumNewAvg; low_1_fps = $sumNewLow; worst_ms = $sumNewWorst; content_mb = $mb; compared_with = $oldVer; old_median_fps = $sumOldAvg; old_low_1_fps = $sumOldLow } |
      Export-Csv (Join-Path (Get-Kept) 'speed.csv') -Append -NoTypeInformation -Encoding UTF8
  }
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
  # Three of them in one start, always with the same dice. They take three times as long, so the game gets three times as long before it counts as hung.
  $parts += Invoke-Check 'test round' $New @('-RoundTest=mixed', '-RoundTag=package', '-FromWave=4', '-Xp=900', '-RoundSeconds=45', '-Seed=1', '-Rounds=3') 'RoundTests\package.json' { param($r) Test-Round $r 3 } $to $known 720
  # The ghost cars, once as the buggy's own and once with a sheet of another car. They draw the car's wheels and their sheets many at once, which nothing above does:
  # a paint that isn't allowed for that is gray only in the packed game, and its line in the log ("missing usage flag") fails the check like in every other run.
  foreach ($sheet in '', 'TowTruck') {
    $tag = "package-ghosts$sheet"
    $ghost = @('/Game/Maps/Coast', '-WeaponTest=GhostCars5', "-WeaponTag=$tag", '-benchmark', '-UseFixedTimeStep', '-FPS=60') + @(if ($sheet) { "-GhostSheet=$sheet" })
    $title = if ($sheet) { 'ghost cars with a sheet' } else { 'ghost cars' }
    $parts += Invoke-Check $title $New $ghost "WeaponTests\$tag\numbers.txt" { param($r) Test-Ghosts (Join-Path $New "Windows\WipeoutBuggy\Saved\WeaponTests\$tag\numbers.txt") } $to $known
  }
  $desktop = (Read-Json (Join-Path $New 'version.json')).desktop_shipping
  $verified = $false
  if ($desktop -and -not @($parts.Bad | Where-Object { $_ }).Count) {
    Test-DesktopPair (Join-Path $Game 'PackagedDev') $New $to
    $verified = $true
  }
  $speed = $null
  # No need to measure a version that already failed.
  if (-not $NoSpeed -and -not @($parts.Bad | Where-Object { $_ }).Count) { $speed = Measure-Speed $Old $New $to; $parts += $speed }
  $bad = @($parts.Bad | Where-Object { $_ } | Select-Object -Unique); $notes = @($parts.Notes | Where-Object { $_ })
  $errors = @($parts.Errors | Where-Object { $_ } | Select-Object -Unique)
  if ($verified) {
    $devCheck = Read-Json (Join-Path $Game 'PackagedDev\check.json')
    $errors = @((@($errors) + @($devCheck.errors)) | Where-Object { $_ } | Select-Object -Unique)
  }
  Write-Json ([ordered]@{ version = Get-Version $New; passed = -not $bad.Count; desktop_verified = $verified; problems = $bad; notes = $notes; speed = @(if ($speed) { $speed.Lines }); speed_scenes = [bool]($speed -and $speed.HasScenes); errors = $errors; files = $to }) $verdict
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
  if ($check.version -ne (Get-Version $New)) { return 'The result belongs to another version.' }
  if (-not $check.passed) {
    if (!$check.problems) { return 'Its check did not pass.' }
    @($check.problems)
  }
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

# ---------------------------------------------------------------- paired desktop builds

function Get-CleanRevision {
  $rev = git -C $Game rev-parse HEAD
  if ($LASTEXITCODE -or !$rev) { throw 'Cannot identify the source revision.' }
  $dirty = git -C $Game status --porcelain --untracked-files=normal
  if ($LASTEXITCODE -or $dirty) { throw 'A paired desktop build needs one clean commit.' }
  $rev
}

function Copy-DisplaySettings([string]$Old, [string]$New) {
  # Copy at the last possible moment, also for -NoSpeed and a delayed -Swap.
  $ini = 'Windows\WipeoutBuggy\Saved\Config\Windows\GameUserSettings.ini'
  $source = Join-Path $Old $ini
  if (!(Test-Path -LiteralPath $source -PathType Leaf)) { return }
  $dest = Join-Path $New $ini
  New-Item -ItemType Directory -Force (Split-Path $dest) | Out-Null
  Copy-Item -LiteralPath $source -Destination $dest -Force
  if ((Get-FileHash -LiteralPath $source).Hash -ne (Get-FileHash -LiteralPath $dest).Hash) { throw 'The display settings did not copy intact.' }
}

function Keep-Development([string]$Folder, [string]$Dev) {
  $stamp = Read-Json (Join-Path $Folder 'version.json')
  if ($stamp.config -ne 'Development' -or $stamp.uncommitted_changes -or @(Get-Problems $Folder).Count) {
    throw 'The Development package did not pass.'
  }
  if (Test-Path -LiteralPath $Dev) {
    $prior = Read-Json (Join-Path $Dev 'version.json')
    if ($prior.config -ne 'Development' -or $prior.for_friends -or $prior.for_store -or
        ((Get-Item -LiteralPath $Dev).Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        (Resolve-Path -LiteralPath $Dev).Path -ne (Join-Path $Game 'PackagedDev')) { throw 'Unexpected folder in place of PackagedDev.' }
    Save-Version $Dev -WithProgram
    Remove-Item -LiteralPath $Dev -Recurse -Force
  }
  Rename-Item -LiteralPath $Folder -NewName 'PackagedDev'
}

function Save-ShippingSymbols([string]$Folder) {
  $stamp = Read-Json (Join-Path $Folder 'version.json')
  if ($stamp.config -ne 'Shipping' -or $stamp.version -notmatch '^\d{4}-\d\d-\d\d_\d{6}(_[0-9a-f]+)?(-changed)?$') { throw 'Invalid Shipping stamp.' }
  $identity = python -B (Join-Path $PSScriptRoot 'check_package.py') --symbols $Folder
  if ($LASTEXITCODE -or !$identity) { throw 'The matching Shipping symbols are required.' }
  # Outside the rolling crash history. A first crash can be reported long after the build was replaced.
  $to = Join-Path (Get-Kept) "Symbols\$($stamp.version)"
  New-Item -ItemType Directory -Force $to | Out-Null
  foreach ($part in 'version.json', 'Windows\WipeoutBuggy\Binaries\Win64\WipeoutBuggy-Win64-Shipping.exe', 'Windows\WipeoutBuggy\Binaries\Win64\WipeoutBuggy-Win64-Shipping.pdb') {
    $source = Join-Path $Folder $part
    $dest = Join-Path $to (Split-Path $source -Leaf)
    if (!(Test-Path -LiteralPath $dest)) { Copy-Item -LiteralPath $source -Destination $dest }
    if ((Get-FileHash -LiteralPath $source).Hash -ne (Get-FileHash -LiteralPath $dest).Hash) { throw "Different files have the same version. Check $to." }
  }
  Write-Host "Saved matching Shipping symbols $identity in $to"
}

function Test-DesktopPair([string]$Dev, [string]$Ship, [string]$To) {
  $proof = Join-Path $To ('Desktop-' + [guid]::NewGuid().ToString('N'))
  # Never reuse the desktop's ini or previous test results. Speed tests skip the in-game settings menu.
  foreach ($config in 'Development', 'Shipping') {
    $folder = if ($config -eq 'Development') { $Dev } else { $Ship }
    $user = Join-Path $proof $config
    $ini = Join-Path $user 'Saved\Config\Windows\GameUserSettings.ini'
    New-Item -ItemType Directory -Force (Split-Path $ini) | Out-Null
    $lines = @('[/Script/Engine.GameUserSettings]', 'Version=5', 'bUseVSync=False', 'FrameRateLimit=0.0', '[ScalabilityGroups]', 'sg.ResolutionQuality=100')
    foreach ($group in 'ViewDistance','AntiAliasing','Shadow','GlobalIllumination','Reflection','PostProcess','Texture','Effects','Foliage','Shading') {
      $lines += "sg.$($group)Quality=3"
    }
    Set-Content -LiteralPath $ini -Encoding Ascii -Value $lines
    $options = @("-UserDir=$user", '-SpeedTest=crowd_700+towers_35', '-SpeedTag=desktop', '-Seed=1', '-SpeedWarmup=5', '-SpeedSeconds=4',
      '-novsync', '-ExecCmds=t.MaxFPS 0,r.VSync 0,sg.ResolutionQuality 100,r.ScreenPercentage 100')
    $run = Invoke-Game $folder $options (Join-Path $proof "$config.log") 360 -Native
    if ($run.Crashed -or $run.TimedOut -or $run.Code -or $run.WrongPaint) { throw "$config picture check failed. $($run.Why) See $proof." }
  }
  $keys = Join-Path $proof 'Keys'
  New-Item -ItemType Directory -Force "$keys\Saved" | Out-Null
  $options = @("-UserDir=$keys", '-MenuTest=kept', '-MenuTag=desktop', '-PlayLog', '-DesktopCheck', "-MenuResult=$keys\Saved\keys.json")
  $run = Invoke-Game $Ship $options (Join-Path $proof 'Keys.log') 360 -Native
  if ($run.Crashed -or $run.TimedOut -or $run.Code) { throw "Shipping F1/F2/F3 check failed. $($run.Why) See $proof." }
  python -B (Join-Path $PSScriptRoot 'check_package.py') --desktop $Dev $Ship $proof
  if ($LASTEXITCODE) { throw "Desktop check failed. See $proof." }
}
