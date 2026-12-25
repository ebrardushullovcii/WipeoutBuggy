// One game at a time. See OneGame.h.
#include "OneGame.h"
#include "HAL/PlatformMisc.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "SafeFile.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#include "Windows/HideWindowsPlatformTypes.h"
#else
#include <fcntl.h>
#include <sys/file.h>
#include <unistd.h>
#include <string>
#endif

bool FOneGame::Claim(const TCHAR* Name)
{
#if PLATFORM_WINDOWS
	// Windows gives it back by itself when the process ends, also after a crash. "Local" means this person's session: two people on one PC have two saves.
	// The name is built first and the answer read at once: freeing memory in between could change the last error, and a second game would slip through.
	const FString Whole = FString(TEXT("Local\\")) + Name;
	const HANDLE Mine = ::CreateMutexW(nullptr, 0, *Whole);
	const DWORD Answer = ::GetLastError();
	if (!Mine) return true; // nobody can tell, and then nobody is kept out
	if (Answer != ERROR_ALREADY_EXISTS) return true; // kept open on purpose, for as long as the game runs
	::CloseHandle(Mine);
	return false;
#else
	// The same with a locked file, which the system also lets go of when the process ends.
	const std::string File = std::string("/tmp/") + TCHAR_TO_UTF8(Name) + ".lock";
	const int Mine = ::open(File.c_str(), O_CREAT | O_RDWR | O_CLOEXEC, 0666);
	if (Mine < 0) return true;
	if (::flock(Mine, LOCK_EX | LOCK_NB) == 0) return true; // kept open on purpose
	::close(Mine);
	return false;
#endif
}

bool FOneGame::Asks()
{
#if WITH_EDITOR
	if (GIsEditor) return false;
#endif
	// A test with its own folder saves somewhere else and may run beside the game.
	FString Folder;
	return !FSafeFile::IsTest() && !FParse::Value(FCommandLine::Get(), TEXT("ProfileDir="), Folder) && !FApp::IsUnattended();
}

// Runs before the engine starts, long before the game opens its save. The test build has no such moment and asks Claim itself.
#if __has_include("Misc/DelayedAutoRegister.h")
#include "Misc/DelayedAutoRegister.h"
static FDelayedAutoRegisterHelper OneGameAtStart(EDelayedRegisterRunPhase::ObjectSystemReady, []
{
	if (!FOneGame::Asks() || FOneGame::Claim(TEXT("WipeoutBuggy-OneGame"))) return;
#if PLATFORM_WINDOWS
	::MessageBoxW(nullptr, TEXT("Wipeout Buggy is already running.\n\nLook for it in the taskbar at the bottom of the screen. If it isn't there, it may still be closing: wait a moment and start it again."), TEXT("Wipeout Buggy"), MB_OK | MB_ICONINFORMATION | MB_SETFOREGROUND);
#endif
	// At once, and without the usual goodbye: this one must not write anything.
	FPlatformMisc::RequestExit(true);
});
#endif
