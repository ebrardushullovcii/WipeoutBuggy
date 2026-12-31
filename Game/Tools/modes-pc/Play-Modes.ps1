# Opens this worktree to play both unfinished modes, with a save, picture settings and F1 values of its own in Game\Saved\ModesPlayer.
$ErrorActionPreference='Stop'
$base=(Resolve-Path "$PSScriptRoot\..\..\..").Path
$game=Join-Path $base 'Game'
. (Join-Path $PSScriptRoot '..\Common.ps1')
$exe="$(Find-Engine $env:UE_ROOT)\Engine\Binaries\Win64\UnrealEditor.exe"
$private=Join-Path $game 'Saved\ModesPlayer'
foreach($file in @($exe,"$game\WipeoutBuggy.uproject","$game\Binaries\Win64\UnrealEditor-WipeoutBuggy.dll","$game\Content\Maps\Tide.umap","$game\Content\Maps\Blank.umap","$base\data\modes.csv")) {
  if(!(Test-Path -LiteralPath $file)) { throw "Missing $file" }
}
foreach($dir in @($base,$game,"$game\Saved",$private)) {
  if ((Test-Path -LiteralPath $dir) -and (Get-Item -LiteralPath $dir).LinkType) {throw "Unexpected link $dir"}
}
New-Item -ItemType Directory -Force -Path $private | Out-Null
$tune=Join-Path $private 'DrivingTune.json'
$values=if(Test-Path -LiteralPath $tune){Get-Content -Raw -LiteralPath $tune | ConvertFrom-Json -AsHashtable}else{@{setup=1}}
if(!$values.other){$values.other=@{}}
$values.other.ShowUnfinishedModes=@{value=1}
$values | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $tune -Encoding utf8
Start-Process -FilePath $exe -WorkingDirectory $game -ArgumentList @("$game\WipeoutBuggy.uproject",'/Game/Maps/Coast','-game','-nosplash','-windowed','-ResX=1920','-ResY=1080','-NotInstalled',"-DataDir=$base\data","-UserDir=$private","-ProfileDir=$private\Profile","-GameUserSettingsINI=$private\GameUserSettings.ini","-TuneFile=$tune")
