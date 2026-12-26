# Where the mouse cursor is, as "x,y". A person at the PC moves it. Programs that only send a key now and then don't. Prints "unknown" when Windows doesn't say.
Add-Type -Namespace W -Name C -MemberDefinition '[StructLayout(LayoutKind.Sequential)] public struct PT { public int X; public int Y; } [DllImport("user32.dll")] public static extern bool GetCursorPos(out PT p);'
$p = New-Object W.C+PT
if ([W.C]::GetCursorPos([ref]$p)) { "$($p.X),$($p.Y)" } else { 'unknown' }
