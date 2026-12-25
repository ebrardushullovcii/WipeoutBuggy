// Writes a save beside the game instead of in the middle of a picture. See SaveWriter.h.
#include "SaveWriter.h"
#include "Async/Async.h"
#include "HAL/PlatformTLS.h"
#include "HAL/PlatformTime.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"

void FSaveWriter::Give(FString Text)
{
	{
		const FScopeLock Only(&Lock);
		Next = MoveTemp(Text);
		bNext = true;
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
		FString Text;
		{
			const FScopeLock Only(&Lock);
			if (!bNext) { bWorks = false; Worker = 0; return; }
			Text = MoveTemp(Next);
			bNext = false;
		}
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_SaveWriter);
		const double From = FPlatformTime::Seconds();
		FDone Now;
		Now.bGood = File.SaveText(Text);
		Now.Ms = float((FPlatformTime::Seconds() - From) * 1000.0);
		Now.Characters = Text.Len();
		const FScopeLock Only(&Lock);
		Last = Now;
		bNews = true;
	}
}

void FSaveWriter::Wait() { if (Running.IsValid()) Running.Wait(); }

void FSaveWriter::WaitAtMost(double Seconds)
{
	if (Running.IsValid() && Worker != FPlatformTLS::GetCurrentThreadId()) Running.WaitFor(FTimespan::FromSeconds(Seconds));
}

bool FSaveWriter::IsBusy() { const FScopeLock Only(&Lock); return bWorks; }

bool FSaveWriter::Take(FDone& Out)
{
	const FScopeLock Only(&Lock);
	if (!bNews) return false;
	bNews = false;
	Out = Last;
	return true;
}
