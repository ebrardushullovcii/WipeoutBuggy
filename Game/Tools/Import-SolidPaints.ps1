<# Adds only the four optional solid paints. No model import or art cache needed.
   Keep M_CrowdFar if any outfits use it. See how-to-run.md for rollback. #>
param([string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
$scriptPath = Join-Path $PSScriptRoot 'build_solid_paints.py'
Wait-Tool (Start-Tool "$Engine\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" @(
  $Project, '-run=pythonscript', "-script=$scriptPath", '-AllowCommandletRendering', '-RenderOffscreen', '-unattended', '-nosplash', '-nop4', '-nosound'
) 'SolidPaints')
