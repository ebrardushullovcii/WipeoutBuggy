<#
.SYNOPSIS
  Films the same short drive with two or three looks and joins them into one video, with each look's frame rate on its part.
  To judge what a speed change costs in looks. No window, no sound, one game at a time. docs/compare-looks.md has the details.
.EXAMPLE
  .\Compare-Looks.ps1                                           # the coast, Ultra against Fast, 8 seconds
  .\Compare-Looks.ps1 -Scenes fights                            # merged_crowd and crowd_700, with a camera that flies around the fight
  .\Compare-Looks.ps1 -Scenes maps -Looks 'Ultra; Fast'         # all 8 maps. races: all 7 races. everything: maps, races and fights
  .\Compare-Looks.ps1 -Looks 'Fast; Fast 75%: Fast, FastMode=3' # a speed switch by its name and choice, as in -SpeedOn=
  .\Compare-Looks.ps1 -Looks 'Now: Ultra; No bloom: Ultra, r.BloomQuality=0; Few: Ultra, rules.MostEnemiesAlive=450'
  .\Compare-Looks.ps1 -Exe D:\Builds\Windows\WipeoutBuggy.exe   # a packaged game, for frame rates as players get them
  .\Compare-Looks.ps1 -Layout split,side,turns -Seconds 6 -Size 2560x1440
#>
param([string]$Scenes = 'map_coast', [string]$Looks = 'Ultra; Fast', [string]$Base = 'Ultra', [double]$Seconds = 8, [double]$FpsSeconds = 0,
  [string]$Size = '1920x1080', [int]$Fps = 60, [string]$Layout = 'split,turns', [ValidateSet('auto', 'drive', 'fly')][string]$Camera = 'auto',
  [string]$Out, [string]$Name = 'last', [string]$Exe, [string]$Data, [string]$Font, [string]$Commands, [string]$Extra, [int]$Crf = 0, [int]$FinalCrf = 12, [ValidateSet('half', 'full')][string]$Colour = 'half', [int]$Timeout = 900,
  [switch]$NoFps, [switch]$Force, [switch]$Keep, [switch]$DryRun,
  [string]$FFmpeg = $(if ($env:FFMPEG) { $env:FFMPEG } else { 'ffmpeg' }), [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$a = @('--scenes', $Scenes, '--looks', $Looks, '--base', $Base, '--seconds', $Seconds.ToString([Globalization.CultureInfo]::InvariantCulture),
  '--size', $Size, '--fps', $Fps, '--layout', $Layout, '--camera', $Camera, '--name', $Name, '--crf', $Crf, '--final-crf', $FinalCrf, '--colour', $Colour, '--timeout', $Timeout, '--ffmpeg', $FFmpeg)
if ($FpsSeconds) { $a += '--fps-seconds', $FpsSeconds.ToString([Globalization.CultureInfo]::InvariantCulture) }
if ($Exe) { $a += '--exe', $Exe } else { $a += '--engine', (Find-Engine $Engine) }
if ($Out) { $a += '--out', $Out }
if ($Data) { $a += '--data', $Data }
if ($Font) { $a += '--font', $Font }
if ($Commands) { $a += "--commands=$Commands" }
if ($Extra) { $a += "--extra=$Extra" }
if ($NoFps) { $a += '--no-fps' }
if ($Force) { $a += '--force' }
if ($Keep) { $a += '--keep' }
if ($DryRun) { $a += '--dry-run' }
# The Python part starts the game, and stops it again whatever happens: an error, a timeout or Ctrl+C.
python -X utf8 (Join-Path $PSScriptRoot 'compare_looks.py') @a
exit $LASTEXITCODE
