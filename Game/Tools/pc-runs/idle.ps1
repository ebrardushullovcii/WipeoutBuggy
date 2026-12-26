# Seconds since anybody touched keyboard or mouse, as Windows counts them. Prints "unknown" when Windows doesn't say.
Add-Type -Namespace W -Name U -MemberDefinition '[StructLayout(LayoutKind.Sequential)] public struct LII { public uint cbSize; public uint dwTime; } [DllImport("user32.dll")] public static extern bool GetLastInputInfo(ref LII p);'
$i = New-Object W.U+LII; $i.cbSize = 8
if ([W.U]::GetLastInputInfo([ref]$i)) { [int](([uint32][Environment]::TickCount - $i.dwTime) / 1000) } else { 'unknown' }
