#pragma once

#include "Async/Future.h"
#include "CoreMinimal.h"
#include "SafeFile.h"

/**
 * Writes the profile and the round on one thread of its own, so the picture never waits for the disk. A round can hand over its own snapshot for preparation on the same thread as the write.
 * One text is written at a time, in the order they came in. When the last one in the row gets a newer text for the same file, only the newer one is written.
 * While something is on its way, nobody else may touch those files: Wait() before loading one or setting it aside, and before its FSafeFile goes away.
 * Closing the game waits for everything, a crash only for a moment.
 */
class FSaveWriter
{
public:
	struct FDone { bool bGood = false; float Ms = 0.f; int32 Characters = 0; float PrepareMs = 0.f; };

	static FSaveWriter& Get();
	/** From the F1 menu. Off writes every file right away, in the middle of the picture, as it was before. */
	static inline bool bBeside = true;

	void Give(FSafeFile& File, FString Text);
	/** Queued in the same order as finished text. Capture only owned data, never the live world. */
	void Prepare(FSafeFile& File, TFunction<FString()> MakeText);
	/** Until all of it is written. While the game closes, it gives up on a disk that doesn't answer for CloseSeconds, and never waits for that one again. */
	void Wait();
	static inline double CloseSeconds = 8.;
	/** The same, but not for longer than that. For a crash, where the writer itself may be what's broken. */
	void WaitAtMost(double Seconds);
	bool IsBusy();
	/** How the last write of this file went. True only once for each. */
	bool Take(const FSafeFile& File, FDone& Out);

private:
	FSaveWriter();
	FSaveWriter(const FSaveWriter&) = delete;
	FSaveWriter& operator=(const FSaveWriter&) = delete;
	void Work();

	struct FJob { FSafeFile* File = nullptr; FString Text; TFunction<FString()> MakeText; };
	void Queue(FJob Job);

	FCriticalSection Lock;
	/** These belong to the lock. */
	TArray<FJob> Row;
	TMap<const FSafeFile*, FDone> News;
	bool bWorks = false;

	std::atomic<uint32> Worker{ 0 };
	/** The disk didn't answer while the game closed. */
	bool bGaveUp = false;
	/** Only the game's own thread touches it. */
	TFuture<void> Running;
};
