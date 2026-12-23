# Heavy jobs share this PC with someone who may be playing. Waits until nobody plays, enough memory is free
# and, for Blender jobs, no other Blender is running.
function Wait-Turn([double]$FreeGB = 4, [switch]$Blender) {
  $said = ''
  while ($true) {
    $free = [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 1)
    $why = @()
    if ($free -lt $FreeGB) { $why += "only $free GB free" }
    # A game started from this folder is one of our own tests.
    $played = Get-Process WipeoutBuggy* -ErrorAction SilentlyContinue | Where-Object { -not $_.Path -or -not $_.Path.StartsWith($Game) }
    if ($played) { $why += 'the game is being played' }
    if ($Blender -and (Get-Process blender -ErrorAction SilentlyContinue)) { $why += 'another Blender is running' }
    if (-not $why) { return }
    $now = ($why | ForEach-Object { $_ -replace '[\d.]+ GB', 'little memory' }) -join ', '
    if ($now -ne $said) { Write-Host "Waiting: $($why -join ', ')"; $said = $now }
    Start-Sleep 10
  }
}
