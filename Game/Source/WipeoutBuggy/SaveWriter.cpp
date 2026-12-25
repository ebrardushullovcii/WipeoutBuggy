// Writes a save beside the game instead of in the middle of a picture. See SaveWriter.h.
#include "SaveWriter.h"
#include "Async/Async.h"
#include "HAL/PlatformTLS.h"
#include "HAL/PlatformTime.h"
#include "Misc/CoreDelegates.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

FSaveWriter& FSaveWriter::Get() { static FSaveWriter One; return One; }

FSaveWriter::FSaveWriter()
{
	// Whoever closes the game loses nothing that was on its way to the disk. A crash waits only a moment, because the writer may be a part of it.
	FCoreDelegates::OnPreExit.AddLambda([this] { Wait(); });
	FCoreDelegates::GetApplicationWillTerminateDelegate().AddLambda([this] { WaitAtMost(5.0); });
	FCoreDelegates::OnHandleSystemError.AddLambda([this] { WaitAtMost(3.0); });
}

void FSaveWriter::Give(FSafeFile& File, FString Text)
{
	{
		const FScopeLock Only(&Lock);
		// Only the last one in the row may be replaced. Anywhere else, a file would overtake the other one.
		if (Row.Num() && Row.Last().File == &File) Row.Last().Text = MoveTemp(Text);
		else Row.Add({ &File, MoveTemp(Text) });
		if (bWorks) return; // it looks once more before it stops
		bWorks = true;
	}
	// A thread and not a task: a slow disk must never hold up one of the threads that the picture needs.
	Running = AsyncThread([this] { Work(); }, 0, TPri_BelowNormal);
}

void FSaveWriter::Work()
{
	Worker = FPlatformTLS::GetCurrentThreadId();
	for (;;)
	{
		FJob Job;
		{
			const FScopeLock Only(&Lock);
			if (Row.IsEmpty()) { bWorks = false; Worker = 0; return; }
			Job = MoveTemp(Row[0]);
			Row.RemoveAt(0);
		}
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_SaveWriter);
		const double From = FPlatformTime::Seconds();
		FDone Now;
		Now.bGood = Job.File->SaveText(Job.Text);
		Now.Ms = float((FPlatformTime::Seconds() - From) * 1000.0);
		Now.Characters = Job.Text.Len();
		const FScopeLock Only(&Lock);
		News.Add(Job.File, Now);
	}
}

void FSaveWriter::Wait() { if (Running.IsValid()) Running.Wait(); }

void FSaveWriter::WaitAtMost(double Seconds)
{
	if (Running.IsValid() && Worker != FPlatformTLS::GetCurrentThreadId()) Running.WaitFor(FTimespan::FromSeconds(Seconds));
}

bool FSaveWriter::IsBusy() { const FScopeLock Only(&Lock); return bWorks; }

bool FSaveWriter::Take(const FSafeFile& File, FDone& Out)
{
	const FScopeLock Only(&Lock);
	return News.RemoveAndCopyValue(&File, Out);
}
