# Exercise the real script in a disposable project. The only build tools here record arguments.
$ErrorActionPreference = 'Stop'
$root = Join-Path ([IO.Path]::GetTempPath()) ("build test " + [guid]::NewGuid())
$batch = Join-Path $root 'Engine\Build\BatchFiles'
$build = Join-Path $root 'Build.ps1'
$log = Join-Path $batch 'calls'
$cpp = Join-Path $root 'test file.cpp'

function Run-BuildCase($Options, $Expected, $Failure = '') {
  if (Test-Path $log) { Remove-Item -LiteralPath $log }
  try {
    & $build -Engine $root @Options
    if ($Failure) { throw "Expected failure $Failure" }
  } catch {
    if (-not $Failure -or $_.Exception.Message -notlike $Failure) { throw }
  }
  $calls = @(if (Test-Path $log) { Get-Content -LiteralPath $log })
  if ($calls.Count -ne $Expected.Count) { throw "Unexpected calls $calls" }
  for ($i = 0; $i -lt $calls.Count; $i++) {
    if ($calls[$i].Replace('"', '') -notmatch $Expected[$i]) { throw "Unexpected arguments $($calls[$i])" }
  }
}

$numberBefore = $env:WB_DISPLAY_VERSION; $env:WB_DISPLAY_VERSION = $null
New-Item -ItemType Directory -Path $root | Out-Null
try {
  New-Item -ItemType Directory -Path $batch, "$root\Game", "$root\data" | Out-Null
  New-Item -ItemType File -Path $cpp, "$root\data\one.csv", "$root\data\one.bin.gz", "$root\Version.ps1" | Out-Null
  # The real check of the release number, without the rest of that file.
  $version = Get-Content -Raw (Join-Path $PSScriptRoot 'Version.ps1')
  if ($version -notmatch '(?ms)^function Get-ReleaseNumber.*?^}') { throw 'Version.ps1 has no Get-ReleaseNumber.' }
  Set-Content -LiteralPath "$root\Version.ps1" -Value $Matches[0]
  # Stub the measurement as well. The disposable engine has no editor.
  $driver = Get-Content -Raw (Join-Path $PSScriptRoot 'Build.ps1')
  $driver.Replace('& "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe"', '& "$batch\Measure.bat"') | Set-Content -LiteralPath $build
  Set-Content "$batch\Measure.bat" -Encoding Ascii -Value '@echo %* > "%~dp0measured"', '@exit /b 0'
  Set-Content "$root\Common.ps1" -Encoding Ascii -Value @(
    '$Game = Join-Path $PSScriptRoot "Game"'
    '$Project = "sample.uproject"'
    'function Find-Engine($Hint) { $Hint }'
    'function Get-Runtime($Hint) { }'
  )
  # A machine with both installers but no loose runtime files must request prerequisites.
  $redist = Join-Path $root 'Engine\Extras\Redist\en-us'
  New-Item -ItemType Directory -Path $redist | Out-Null
  New-Item -ItemType File -Path "$redist\vc_redist.x64.exe", "$redist\vc_redist.arm64.exe" | Out-Null
  $record = '@echo %* >> "%~dp0calls"'
  Set-Content "$batch\Build.bat" -Encoding Ascii -Value $record, '@exit /b 0'
  # Stop at the packaging boundary, before checks or a swap.
  Set-Content "$batch\RunUAT.bat" -Encoding Ascii -Value $record, '@exit /b 1'
  $editor = '^WipeoutBuggyEditor Win64 Development -Project=sample\.uproject -WaitMutex -NoUBA -DisableAdaptiveUnity -MaxParallelActions=3'
  $game = '^WipeoutBuggy Win64 Development .* -MaxParallelActions=3'
  $stop = ' -StopCompilationAfterErrors'
  $single = ' -SingleFile=' + [regex]::Escape($cpp)
  Run-BuildCase @{} @(($editor + ' *$'))
  Run-BuildCase @{GameOnly=$true; Shipping=$true; Jobs=2; FailFast=$true} @('^WipeoutBuggy Win64 Shipping .* -MaxParallelActions=2 -StopCompilationAfterErrors *$')
  Run-BuildCase @{Package=$true; Iterative=$true; SingleFile=$cpp; FailFast=$true} @(
    ($editor + $stop + $single + ' *$')
    ($editor + $stop + ' *$')
    ($game + $stop + ' *$')
    '^BuildCookRun .* -iterativecooking -prereqs *$'
  ) 'Packaging failed.'
  Run-BuildCase @{Package=$true; SkipCompile=$true; FullCook=$true} @('^BuildCookRun .* -AdditionalCookerOptions=-fullcook -prereqs *$') 'Packaging failed.'
  # The measurement starts the game, so it needs a save folder of its own, and leaves nothing behind.
  if ((Get-Content -Raw "$batch\measured").Replace('"', '') -notmatch '-ProfileDir=(\S*wipeout-measuring-\S+) -TuneFile=\S*wipeout-measuring-') { throw 'The measurement would use the real save.' }
  if (Test-Path -LiteralPath $Matches[1]) { throw 'The measurement left its save folder behind.' }
  Run-BuildCase @{Iterative=$true} @() 'Use -Iterative*'
  Run-BuildCase @{Iterative=$true; Package=$true; Shipping=$true} @() 'Use -Iterative*'
  Run-BuildCase @{Iterative=$true; Package=$true; FullCook=$true} @() 'Use -Iterative*'
  Run-BuildCase @{SingleFile=$cpp; SkipCompile=$true} @() '-SingleFile needs*'
  Run-BuildCase @{SingleFile=$build} @() '-SingleFile needs*'
  Set-Content "$batch\Build.bat" -Encoding Ascii -Value $record, '@exit /b 1'
  Run-BuildCase @{SingleFile=$cpp} @(($editor + $single + ' *$')) 'Checking * failed.'
  Run-BuildCase @{Package=$true; FailFast=$true} @(($editor + $stop + ' *$')) 'Compiling * failed.'
  Run-BuildCase @{DesktopShipping=$true; Package=$true; SkipCompile=$true} @() 'Use -Package -DesktopShipping*'
  Run-BuildCase @{DesktopShipping=$true; Package=$true; Iterative=$true} @() 'Use -Package -DesktopShipping*'
  # A package for players needs its number, and that is said before anything is compiled or cooked. Development goes without, as above.
  Run-BuildCase @{Package=$true; Shipping=$true} @() 'Packaging Shipping needs the release number*'
  Run-BuildCase @{Package=$true; DesktopShipping=$true} @() 'Packaging Shipping needs the release number*'
  $env:WB_DISPLAY_VERSION = 'soon'
  Run-BuildCase @{Package=$true; Shipping=$true} @() 'WB_DISPLAY_VERSION must be*'
  $env:WB_DISPLAY_VERSION = '13.8'
  Run-BuildCase @{Package=$true; Shipping=$true; SkipCompile=$true} @('^BuildCookRun .* -prereqs *$') 'Packaging failed.'
  Write-Host '18 build script cases passed.'
} finally {
  $env:WB_DISPLAY_VERSION = $numberBefore
  Remove-Item -LiteralPath $root -Recurse -Force
}
