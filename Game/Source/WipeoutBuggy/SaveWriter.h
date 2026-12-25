#pragma once

#include "Async/Future.h"
#include "CoreMinimal.h"
#include "SafeFile.h"

/**
 * Writes one FSafeFile on a thread of its own, so the picture never waits for the disk. The text is made before, on the game's own thread.
 * Only one text is written at a time. When newer ones come in meanwhile, only the newest is written next.
 * While something is being written, nobody else may touch the file: Wait() before loading it or setting it aside.
 */
class FSaveWriter
{
public:
	struct FDone { bool bGood = false; float Ms = 0.f; int32 Characters = 0; };

	explicit FSaveWriter(FSafeFile& InFile) : File(InFile) {}
	FSaveWriter(const FSaveWriter&) = delete;
	FSaveWriter& operator=(const FSaveWriter&) = delete;

	void Give(FString Text);
	/** Until all of it is written. */
	void Wait();
	/** The same, but not for longer than that. For a crash, where the writer itself may be what's broken. */
	void WaitAtMost(double Seconds);
	bool IsBusy();
	/** How the last write went. True only once for each. */
	bool Take(FDone& Out);

private:
	void Work();

	FSafeFile& File;
	FCriticalSection Lock;
	/** Everything below belongs to the lock, except that only the game's own thread touches Running. */
	FString Next;
	bool bNext = false, bWorks = false, bNews = false;
	FDone Last;
	std::atomic<uint32> Worker{ 0 };
	TFuture<void> Running;
};
