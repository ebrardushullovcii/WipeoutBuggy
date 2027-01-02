<# Makes the see-through paints for towers that stand between the camera and the car, out of the towers' own paints.
   Needs the imported towers and their joined meshes (build_tower_skins.py). No Blender or art cache. Writes only Content/Art/TowerFade. #>
param([string]$Engine = $env:UE_ROOT)
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'Common.ps1')
$Engine = Find-Engine $Engine
Build-Alone 'build_tower_fade.py' 'TowerFade' 'tower fade'
