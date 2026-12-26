<#
.SYNOPSIS
  Drives the car along scripted routes and prints the numbers: jumps, landings, tricks, places it got stuck.
.EXAMPLE
  .\Test-Drive.ps1                       # everything, about two minutes, no window
  .\Test-Drive.ps1 -Runs 'gorge_*+drift' # some of it
  .\Test-Drive.ps1 -Map Redwater         # another map, with its own routes from Tests/drives-Redwater.json
  .\Test-Drive.ps1 -Map Dam -Water -50   # with the water at this height in metres. The dam's lake is empty then
  .\Test-Drive.ps1 -Runs 'show_*' -Video D:\drive.mp4   # film it, with sound
  .\Test-Drive.ps1 -Runs 'water_*' -Shots 1.5          # a picture every 1.5 seconds, in Saved\DriveTests\shots
#>
param([string]$Runs = 'all', [string]$Map = 'Coast', [string]$Tag = 'last', [Nullable[double]]$Water, [string]$Video, [double]$Shots, [string]$FFmpeg = $(if ($env:FFMPEG) { $env:FFMPEG } else { 'ffmpeg' }), [string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$a = @($Project, '-game', '-unattended', '-nosplash', '-nosound', '-benchmark', '-UseFixedTimeStep', '-FPS=60', "-DriveTest=$Runs", "-DriveTag=$Tag")
if ($Map -ne 'Coast') { $a = @($a[0], "/Game/Maps/$Map") + $a[1..($a.Count - 1)] + "-DriveFile=$(Join-Path $Game "Tests\drives-$Map.json")" }
if ($null -ne $Water) { $a += "-DriveWater=$($Water.ToString([Globalization.CultureInfo]::InvariantCulture))" }
if ($Video) {
  $raw = [IO.Path]::ChangeExtension($Video, 'raw.mp4')
  $a += '-RenderOffscreen', '-windowed', '-ResX=1920', '-ResY=1080', "-DriveVideo=$raw", "-FFmpeg=$FFmpeg"
} elseif ($Shots) { $a += '-RenderOffscreen', '-windowed', '-ResX=1920', '-ResY=1080', "-DriveShots=$Shots" } else { $a += '-nullrhi' }
if ($Tag.IndexOfAny([IO.Path]::GetInvalidFileNameChars()) -ge 0) { throw 'Tag must be a file name.' }
$result = Join-Path $Game "Saved\DriveTests\$Tag.json"
$air = Join-Path $Game "Saved\DriveTests\${Tag}_air.csv"
foreach ($stale in $result, $air) {
  if (Test-Path -LiteralPath $stale -PathType Leaf) { Remove-Item -LiteralPath $stale -Force }
}
$job = Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" $a "drive-$Tag"
Wait-Tool $job
if (-not (Test-Path -LiteralPath $result -PathType Leaf)) { throw "Missing result $result. See $($job.Log)" }
python -X utf8 (Join-Path $PSScriptRoot 'drive_report.py') $Tag
if ($LASTEXITCODE) { throw "drive_report.py failed ($LASTEXITCODE)." }
if ($Video) {
  $codec = Get-FilmCodec $FFmpeg 6M 12M
  & $FFmpeg -y -loglevel error -i $raw -i ([IO.Path]::ChangeExtension($raw, 'wav')) @codec -af loudnorm=I=-18 -ar 48000 -c:a aac -b:a 128k -movflags +faststart -shortest $Video
  if ($LASTEXITCODE) { throw 'Could not finish the video.' }
  Remove-Item $raw, ([IO.Path]::ChangeExtension($raw, 'wav'))
  Write-Host "Video: $Video"
}
