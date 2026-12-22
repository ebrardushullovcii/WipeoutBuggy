# Where to build it

**Plan:** Unreal Engine on the Windows PC. Use the Mac for planning, lighter Blender work and directing the PC remotely.

*Checked in December 2026.*

## Why the PC

- **Power:** its RTX 4060 suits big maps and huge crowds much better than the MacBook Air (M3, 16 GB, no fan).
- **Windows version:** developers report that Unreal can't make a Windows build from a Mac, and the game is for PC first.
- **Compatibility:** the Mac's macOS and Xcode are newer than the versions Epic recommends. One developer reported failed builds on macOS 27 with Unreal 5.8.

## Good to know

- Both machines have 16 GB of memory. Epic recommends 32 GB on Mac, and 32 GB is the first upgrade to consider for the PC.
- Unreal 5.8 and 5.9 reportedly include an experimental plugin from Epic that lets AI agents control the editor. It has no remote access, so the agent has to run on the PC too.
- Unreal and Blender aren't in the Mac's Applications folder. The PC hasn't been checked for them.
- The older buggy, tower and map models are still in another AI chat and need to be downloaded from there.

## Sources

- [Epic: macOS requirements](https://dev.epicgames.com/documentation/unreal-engine/macos-development-requirements-for-unreal-engine)
- [Forum: Windows builds from a Mac](https://forums.unrealengine.com/t/cant-launch-c-windows-project-on-mac/2447257)
- [Forum: failed builds on macOS 27](https://forums.unrealengine.com/t/ue5-8-unable-to-build-game-on-macos-27/2746676)
- [Unreal's AI agent plugin](https://better-design.com/blog/unreal-mcp)
