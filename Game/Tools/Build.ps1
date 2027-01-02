<#
.SYNOPSIS
  Compiles the game code. Add -Package to also make the playable build and the desktop shortcut.
  Add -Shipping to build and package the fast Shipping configuration (Development stays the default for tests and logs).
  Packaging Shipping needs the release number for the title: $env:WB_DISPLAY_VERSION = '13.8'
  -Package -DesktopShipping checks a Development build first, then checks and promotes Shipping from the same commit.
  Packaging defaults to -FullCook. Use -Iterative only with -Package for local Development builds.
  With -NoSwap the new build waits in PackagedNew and the desktop version stays as it is.
  -Swap only puts that waiting build behind the shortcut, after you have tried it.
  Every new version has to drive and play by itself first. If that fails, the desktop version stays, and you read why. -Anyway takes it all the same.
  -PackTo <folder> uses that folder in place of PackagedNew, with -NoSwap or -Check. Windows asks about its firewall for every new place a game starts from, and that window holds the keyboard.
  -Check repeats only that check on the waiting build. -NoSpeed leaves out the speed comparison, which takes about five minutes.
  -CrashReporter packs Unreal's crash tool too. Not tried yet, so it's off by default.
  On a shared PC, packaging can be split into a step that only compiles and one that never does: -GameOnly, then -Package -SkipCompile.
  -FailFast asks Unreal to stop compiling after an error. Leave it off to see errors across files.
  -SingleFile <path.cpp> checks one source file on the first target before the usual full build.
#>
param([switch]$Package, [switch]$DesktopShipping, [switch]$Shipping, [switch]$Iterative, [switch]$FullCook, [switch]$NoSwap, [switch]$Swap, [switch]$GameOnly, [switch]$SkipCompile, [switch]$Check, [switch]$Anyway, [switch]$NoSpeed, [switch]$CrashReporter, [int]$Jobs = 3, [string]$Engine = $env:UE_ROOT, [switch]$FailFast, [string]$SingleFile, [string]$PackTo)
$ErrorActionPreference = 'Stop'
if ($Iterative -and ($FullCook -or $Shipping -or -not $Package)) {
  throw 'Use -Iterative with -Package for Development only. Leave out -FullCook and -Shipping.'
}
. (Join-Path $PSScriptRoot 'Common.ps1')
. (Join-Path $PSScriptRoot 'Version.ps1')
$Engine = Find-Engine $Engine
$out = Join-Path $Game 'Packaged'
$new = Join-Path $Game 'PackagedNew'
$dev = Join-Path $Game 'PackagedDev'
if ($PackTo) {
  if ($DesktopShipping -or $Swap -or -not ($NoSwap -or $Check)) { throw 'Use -PackTo with -Package -NoSwap or with -Check. Only PackagedNew can go onto the desktop.' }
  if ((Split-Path $PackTo -Leaf) -notlike 'Packaged*') { throw '-PackTo needs a folder whose name starts with Packaged, because what is in it gets replaced.' }
  $new = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($PackTo)
}
if ($DesktopShipping) {
  if (-not $Package -or $GameOnly -or $SkipCompile -or $Iterative -or $SingleFile -or $Check -or $Swap) {
    throw 'Use -Package -DesktopShipping for two full builds, with optional -NoSwap or -NoSpeed.'
  }
  $null = Get-ReleaseNumber -Needed
  $revision = Get-CleanRevision
  # The first invocation ends before any swap. Keep its binaries for diagnostic tools that need the engine log.
  & $PSCommandPath -Package -NoSwap -NoSpeed:$NoSpeed -Engine $Engine -Jobs $Jobs -FailFast:$FailFast -CrashReporter:$CrashReporter
  if ((Get-CleanRevision) -ne $revision) { throw 'The source changed during Development packaging.' }
  Keep-Development $new $dev
  $Shipping = $true
}
# Before anything takes time: a package for players needs its number.
if ($Package) { $null = Get-ReleaseNumber -Needed:$Shipping }
$batch = "$Engine\Engine\Build\BatchFiles"
$config = if ($Shipping) { 'Shipping' } else { 'Development' }
# On 25 December, 29 compiler processes used 0.6 to 1.4 GB of RAM each, with about 1.6 to 2.2 GB committed per process.
# Allow about 7.5 GB free before trying a fourth job. -NoUBA makes the UBA-only -UBADisableWaitOnMem flag redundant.
# Only one compiler can run at a time, across all checkouts. -WaitMutex waits for the other one, the compile inside RunUAT would just fail.
$targets = if ($SkipCompile -or (($Swap -or $Check) -and -not $Package)) { @() } elseif ($GameOnly) { @('WipeoutBuggy') } elseif ($Package) { @('WipeoutBuggyEditor', 'WipeoutBuggy') } else { @('WipeoutBuggyEditor') }
if ($SingleFile) {
  if (-not $targets) { throw '-SingleFile needs a build that compiles code.' }
  $source = Get-Item -LiteralPath $SingleFile
  if ($source.PSIsContainer -or $source.Extension -ne '.cpp') { throw '-SingleFile needs a .cpp file.' }
}
$compile = @("-Project=$Project", '-WaitMutex', '-NoUBA', '-DisableAdaptiveUnity', "-MaxParallelActions=$Jobs")
if ($FailFast) { $compile += '-StopCompilationAfterErrors' }
foreach ($target in $targets) {
  $targetConfig = if ($target -eq 'WipeoutBuggy') { $config } else { 'Development' }
  if ($SingleFile) {
    & "$batch\Build.bat" $target Win64 $targetConfig @compile "-SingleFile=$($source.FullName)"
    if ($LASTEXITCODE) { throw "Checking $SingleFile failed." }
    $SingleFile = $null
  }
  & "$batch\Build.bat" $target Win64 $targetConfig @compile
  if ($LASTEXITCODE) { throw "Compiling $target ($targetConfig) failed." }
}
if ($Package) {
  # Build next to the playable version, drive the new one for a few seconds, and only then swap them. There is always a working game.
  # The numbers travel with the game, and it only reads that copy. Start it with -DataDir=<folder> to try others.
  New-Item -ItemType Directory -Force (Join-Path $Game 'Content\Data') | Out-Null
  Copy-Item (Join-Path $Game '..\data\*.csv') (Join-Path $Game 'Content\Data') -Force
  Copy-Item (Join-Path $Game '..\data\*.bin.gz') (Join-Path $Game 'Content\Data') -Force # where surfers can walk, and the corn field
  # Bosses, enemies and weapons move far out of the box Unreal knows, so the game brings along a box for all of their moves. Measuring takes about a minute.
  # This starts the game, and without a folder of its own it would write into the player's real save.
  $own = Join-Path ([IO.Path]::GetTempPath()) "wipeout-measuring-$([guid]::NewGuid())"
  New-Item -ItemType Directory $own | Out-Null
  & "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $Project -game -nullrhi -nosplash -nosound -unattended '-MoveBoxes=Write' "-ProfileDir=$own" "-TuneFile=$own\DrivingTune.json" | Out-Null
  $measured = $LASTEXITCODE
  Remove-Item -LiteralPath $own -Recurse -Force -ErrorAction SilentlyContinue
  if ($measured) { Write-Warning "The boxes of the moving models could not all be measured. Those models are always drawn, which only costs a little speed. Game\Saved\Logs\WipeoutBuggy.log names them." }
  if (Test-Path $new) { Save-Version $new; Remove-Item $new -Recurse -Force }
  # UAT translates -iterativecooking to -iterate. Pass -fullcook directly to the cooker to override local defaults.
  $more = @(if ($Iterative) { '-iterativecooking' } else { '-AdditionalCookerOptions=-fullcook' })
  if ($CrashReporter) { $more += '-CrashReporter' }
  # Microsoft's runtime, for computers without it. It goes in twice: as single files beside the game, and as the installer, which WipeoutBuggy.exe only offers when it finds no good ones.
  # Unreal would add both by itself only when packaging from the editor. The files are copied below, because RunUAT.bat stumbles over spaces and brackets in a path.
  $redist = "$Engine\Engine\Extras\Redist\en-us"
  $runtime = Get-Runtime $Engine
  $installer = (Test-Path "$redist\vc_redist.x64.exe") -and (Test-Path "$redist\vc_redist.arm64.exe") # Unreal packs both or stops
  if ($installer) { $more += '-prereqs' } else { Write-Warning "$redist lacks vc_redist.x64.exe or vc_redist.arm64.exe, so the package comes without the installer." }
  if (-not $installer -and -not $runtime) { throw 'This Unreal has neither the files of the Visual C++ runtime nor its installer, so the game would not start on other computers. Verify the engine in the Epic launcher.' }
  & "$batch\RunUAT.bat" BuildCookRun "-project=$Project" -noP4 -platform=Win64 "-clientconfig=$config" -skipbuild -nocompileeditor -cook -stage -pak -iostore -archive "-archivedirectory=$new" -unattended -utf8output @more
  if ($LASTEXITCODE) { throw 'Packaging failed.' }
  # Much is loaded by name, so nothing warns when a folder was left out of the package. Compare what is there with what got cooked.
  $listed = Get-Content (Join-Path $new 'Windows\Manifest_UFSFiles_Win64.txt') -Raw
  foreach ($folder in Get-ChildItem (Join-Path $Game 'Content\Art') -Directory | Where-Object Name -notin 'Parts', 'Map', 'Plants', 'Water', 'Birds') {
    if ((Get-ChildItem $folder.FullName -Recurse -Filter *.uasset | Select-Object -First 1) -and $listed -notmatch "Art/$($folder.Name)/") { throw "Content\Art\$($folder.Name) did not get into the package. Add it to DefaultGame.ini." }
  }
  # The same for every level and folder in DefaultGame.ini. What isn't imported on this computer can't be packed, so that is only said.
  foreach ($line in Select-String -Path (Join-Path $Game 'Config\DefaultGame.ini') -Pattern '^\+(MapsToCook|DirectoriesToAlwaysCook)=\((?:FilePath|Path)="/Game/([^"]+)"') {
    $level = $line.Matches[0].Groups[1].Value -eq 'MapsToCook'; $what = $line.Matches[0].Groups[2].Value
    $here = Join-Path $Game "Content\$($what -replace '/', '\')$(if ($level) { '.umap' })"
    if (-not (Test-Path $here)) { Write-Warning "$what isn't imported here, so this version doesn't have it."; continue }
    if (-not $level -and -not (Get-ChildItem $here -Recurse -Filter *.uasset | Select-Object -First 1)) { continue }
    if ($listed -notmatch "/Content/$([regex]::Escape($what))$(if ($level) { '\.umap' } else { '/' })") { throw "$what did not get into the package, although it's in DefaultGame.ini." }
  }
  # Every table of data\ has to be in the package, whole: the packed game reads only that copy, and a table that is missing there shows up as an empty screen much later.
  $packedData = Join-Path $new 'Windows\WipeoutBuggy\Content\Data'
  $lostTables = @(Get-ChildItem (Join-Path $Game '..\data\*.csv') | Where-Object { $there = Join-Path $packedData $_.Name; -not (Test-Path $there) -or (Get-Item $there).Length -ne $_.Length } | ForEach-Object { $_.Name })
  if ($lostTables) { throw "These tables did not get into the package, or not whole: $($lostTables -join ', ')." }
  # What the game needs on a computer that has never seen Unreal or Visual Studio.
  Add-Runtime $runtime (Join-Path $new 'Windows')
  if ($installer -and -not (Test-Path (Join-Path $new 'Windows\Engine\Extras\Redist\en-us\vc_redist.x64.exe'))) { throw "Microsoft's installer (vc_redist.x64.exe) did not get into the package." }
  # A crash file can only be read together with the debug file of exactly this build.
  $bin = Join-Path $new 'Windows\WipeoutBuggy\Binaries\Win64'
  $pdbName = if ($Shipping) { 'WipeoutBuggy-Win64-Shipping.pdb' } else { 'WipeoutBuggy.pdb' }
  $pdb = Join-Path $Game "Binaries\Win64\$pdbName"
  if ((Test-Path $pdb) -and -not (Test-Path (Join-Path $bin $pdbName))) { Copy-Item $pdb $bin }
  if ($DesktopShipping -and (Get-CleanRevision) -ne $revision) { throw 'The source changed during Shipping packaging.' }
  Set-Version $new $config -DesktopShipping:$DesktopShipping
  if ($Shipping) { Save-ShippingSymbols $new }
}
if ($Package -or $Check) {
  if (-not (Test-Path (Join-Path $new 'Windows\WipeoutBuggy.exe'))) { throw 'There is no new version waiting in PackagedNew.' }
  $waiting = Read-Json (Join-Path $new 'version.json')
  $baseline = $out
  if ($waiting.config -eq 'Development' -and (Read-Json (Join-Path $out 'version.json')).config -eq 'Shipping' -and
      (Read-Json (Join-Path $dev 'version.json')).config -eq 'Development') { $baseline = $dev }
  Test-Version $new $baseline -NoSpeed:($NoSpeed -or $waiting.desktop_shipping)
  $problems = @(Get-Problems $new)
  if ($problems -and -not $Anyway) { throw "The new version failed its check, so the desktop version stays as it was. $($problems -join ' ')" }
  if ($NoSwap) { Write-Host "Ready beside the current version: $new\Windows\WipeoutBuggy.exe"; return }
}
if ($Package -or $Swap) {
  if (-not (Test-Path (Join-Path $new 'Windows\WipeoutBuggy.exe'))) { throw 'There is no new version waiting in PackagedNew.' }
  if (Get-Process WipeoutBuggy* -ErrorAction SilentlyContinue) { throw "The game is open, so the old version stays. The new one is ready in $new." }
  $problems = @(Get-Problems $new)
  if ($problems) {
    if (-not $Anyway) { Show-Problems $new; throw "This version may not replace the desktop version. $($problems -join ' ')" }
    Write-Warning "Taken although it failed its check: $($problems -join ' ')"
  }
  $waiting = Read-Json (Join-Path $new 'version.json')
  if ($waiting.for_friends -or (Test-Path -LiteralPath "$new\Windows\WipeoutBuggy\Binaries\Win64\WipeoutBuggy.friends")) { throw 'A friends copy cannot replace the desktop.' }
  if ($waiting.for_store -or (Test-Path -LiteralPath "$new\Windows\WipeoutBuggy\Binaries\Win64\WipeoutBuggy.store")) { throw 'A store copy cannot replace the desktop.' }
  if ($waiting.desktop_shipping) {
    $proof = Read-Json (Join-Path $new 'check.json')
    if (!$proof.passed -or !$proof.desktop_verified -or $proof.version -ne $waiting.version) { throw 'This Shipping build needs its matching desktop check.' }
    Save-ShippingSymbols $new
  }
  Copy-DisplaySettings $out $new
  $old = Join-Path $Game 'PackagedOld'
  # Logs and crash files live inside the game's folder, so they have to be saved before it goes.
  Save-Version $old -WithProgram
  Save-Version $out -WithProgram
  if (Test-Path $old) { Remove-Item $old -Recurse -Force }
  if (Test-Path $out) { Rename-Item $out 'PackagedOld' }
  try { Rename-Item -LiteralPath $new -NewName 'Packaged' }
  catch {
    if ((Test-Path -LiteralPath $old) -and !(Test-Path -LiteralPath $out)) { Rename-Item -LiteralPath $old -NewName 'Packaged' }
    throw
  }
  Add-KnownErrors $out
  $exe = Join-Path $out 'Windows\WipeoutBuggy.exe'
  $link = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) 'Wipeout Buggy.lnk'))
  $link.TargetPath = $exe
  $link.WorkingDirectory = Split-Path $exe
  $link.Arguments = if ($waiting.config -eq 'Shipping') { '-NotInstalled' } else { '' }
  $link.Save()
  Write-Host "Ready: $exe"
}
