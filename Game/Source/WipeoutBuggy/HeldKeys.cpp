#include "HeldKeys.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#include "Windows/HideWindowsPlatformTypes.h"
#endif

bool FHeldKeys::Woke()
{
#if PLATFORM_WINDOWS
	// Windows counts sleep and hibernation in uptime but excludes them from unbiased time.
	// A long frame or a slow disk advances both clocks equally and must not pause play.
	ULONGLONG Awake = 0;
	if (::QueryUnbiasedInterruptTime(&Awake)) return CheckSleep(int64(::GetTickCount64()) - int64(Awake / 10000));
#endif
	return false;
}
