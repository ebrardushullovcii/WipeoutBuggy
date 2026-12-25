#include "ThreadWork.h"

#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

// The tests without Unreal draw nothing, so there's no other thread to look at.
#if WITH_ENGINE
#include "DynamicRHI.h"
#include "RenderingThread.h"
#include "RHICommandList.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#include <intrin.h>
#include "Windows/HideWindowsPlatformTypes.h"
#elif PLATFORM_LINUX
#include <time.h>
#include <sys/resource.h>
#include <stdio.h>
#endif

namespace ThreadWorkLocal
{
	/** What this thread has used of the processor so far. On Windows in ticks of the processor's clock, elsewhere in nanoseconds. */
	static uint64 Used()
	{
#if PLATFORM_WINDOWS
		ULONG64 Ticks = 0;
		::QueryThreadCycleTime(::GetCurrentThread(), &Ticks);
		return Ticks;
#elif PLATFORM_LINUX
		timespec T;
		clock_gettime(CLOCK_THREAD_CPUTIME_ID, &T);
		return uint64(T.tv_sec) * 1000000000ull + uint64(T.tv_nsec);
#else
		return 0;
#endif
	}

	/** The clock that Used() counts in. */
	static uint64 Ticks()
	{
#if PLATFORM_WINDOWS
		return __rdtsc();
#else
		return uint64(FPlatformTime::Seconds() * 1e9);
#endif
	}

	/** Seconds that all cores together have worked: for everything on this computer, and for this game. */
	static bool Cores(double& All, double& Mine)
	{
#if PLATFORM_WINDOWS
		const auto Sec = [](const FILETIME& F) { return double((uint64(F.dwHighDateTime) << 32) | F.dwLowDateTime) * 1e-7; };
		FILETIME Idle, Kernel, User, Born, Gone, MyKernel, MyUser;
		if (!::GetSystemTimes(&Idle, &Kernel, &User) || !::GetProcessTimes(::GetCurrentProcess(), &Born, &Gone, &MyKernel, &MyUser)) return false;
		All = Sec(Kernel) - Sec(Idle) + Sec(User);  // The kernel's time includes the idle time.
		Mine = Sec(MyKernel) + Sec(MyUser);
		return true;
#elif PLATFORM_LINUX
		FILE* F = fopen("/proc/stat", "r");
		if (!F) return false;
		unsigned long long User = 0, Nice = 0, System = 0;
		const int Got = fscanf(F, "cpu %llu %llu %llu", &User, &Nice, &System);
		fclose(F);
		rusage R;
		if (Got != 3 || getrusage(RUSAGE_SELF, &R) != 0) return false;
		All = double(User + Nice + System) / 100.0;
		Mine = double(R.ru_utime.tv_sec + R.ru_stime.tv_sec) + double(R.ru_utime.tv_usec + R.ru_stime.tv_usec) * 1e-6;
		return true;
#else
		return false;
#endif
	}

	struct FPicture { uint64 Frame = 0; float Ms = 0, Game = 0, Draw = 0, DrawWait = 0, Gpu = 0; uint64 Used = 0; };
	struct FDrawn { uint64 Frame = 0; double Took = 0; uint64 Used = 0; };
	struct FSent { uint64 Frame = 0; uint64 Used = 0; };

	static TArray<FPicture> Pictures;
	static uint64 GameUsed = 0, StartTicks = 0;
	static double StartTime = 0, StartAll = 0, StartMine = 0;
	static bool bCores = false;

	// Each list belongs to the thread that fills it. End() waits for both before it reads them.
	static TArray<FDrawn> Drawn;
	static TArray<FSent> Sent;
	static uint64 DrawUsed = 0, RhiUsed = 0;
	static double DrawAt = 0;
	static FDelegateHandle Handle;
	static bool bActive = false;

	static void DrawingDone()
	{
		const double Now = FPlatformTime::Seconds();
		const uint64 Mine = Used(), Frame = GFrameCounterRenderThread;
		if (DrawAt > 0) Drawn.Add({ Frame, (Now - DrawAt) * 1000.0, Mine - DrawUsed });
		DrawAt = Now;
		DrawUsed = Mine;
		// Without a thread of its own, sending is part of the drawing thread's work.
		if (IsRunningRHIInSeparateThread()) FRHICommandListImmediate::Get().EnqueueLambda([Frame](FRHICommandListImmediate&)
		{
			const uint64 Rhi = Used();
			if (RhiUsed) Sent.Add({ Frame, Rhi - RhiUsed });
			RhiUsed = Rhi;
		});
	}

	static float At(TArray<float> List, float Share)
	{
		if (List.IsEmpty()) return 0.f;
		List.Sort();
		return List[FMath::Clamp(FMath::FloorToInt(Share * List.Num()), 0, List.Num() - 1)];
	}
}

bool FThreadWork::Wanted()
{
	static const bool bWanted = FParse::Param(FCommandLine::Get(), TEXT("ThreadWork"));
	return bWanted;
}

void FThreadWork::Sample(float FrameMs)
{
	using namespace ThreadWorkLocal;
	const uint64 Mine = Used();
	if (!bActive)
	{
		FlushRenderingCommands();
		Pictures.Reset(20000); Drawn.Reset(20000); Sent.Reset(20000);
		DrawAt = 0; RhiUsed = 0;
		bActive = true;
		ENQUEUE_RENDER_COMMAND(ThreadWork_Start)([](FRHICommandListImmediate&)
		{
			Handle = FCoreDelegates::OnEndFrameRT.AddStatic(&DrawingDone);
		});
		StartTime = FPlatformTime::Seconds();
		StartTicks = Ticks();
		bCores = Cores(StartAll, StartMine);
	}
	else
	{
		Pictures.Add({ GFrameCounter, FrameMs, float(FPlatformTime::ToMilliseconds(GGameThreadTime)), float(FPlatformTime::ToMilliseconds(GRenderThreadTime)),
			float(FPlatformTime::ToMilliseconds(GRenderThreadWaitTime)), float(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles())), Mine - GameUsed });
	}
	GameUsed = Mine;
}

void FThreadWork::End(const FString& Tag, const FString& Scene)
{
	using namespace ThreadWorkLocal;
	if (!bActive) return;
	bActive = false;
	const double Seconds = FMath::Max(FPlatformTime::Seconds() - StartTime, 0.001);
	const double PerMs = FMath::Max(double(Ticks() - StartTicks) / (Seconds * 1000.0), 1.0);
	double All = 0, Mine = 0;
	bCores = bCores && Cores(All, Mine);

	ENQUEUE_RENDER_COMMAND(ThreadWork_Stop)([](FRHICommandListImmediate&)
	{
		FCoreDelegates::OnEndFrameRT.Remove(Handle);
		Handle.Reset();
	});
	FlushRenderingCommands();

	TMap<uint64, const FPicture*> ByFrame;
	for (const FPicture& P : Pictures) ByFrame.Add(P.Frame, &P);
	TMap<uint64, float> SentMs;
	for (const FSent& S : Sent) SentMs.Add(S.Frame, float(S.Used / PerMs));

	// The drawing thread hands the pictures over, so its pace is what's seen on the screen. The game thread worked on the same picture a little earlier.
	struct FRow { float Took, Game, Draw, Rhi, SaidDraw, SaidWait, Gpu; uint64 Frame; };
	TArray<FRow> Rows;
	for (const FDrawn& D : Drawn)
	{
		const FPicture* const* Seen = ByFrame.Find(D.Frame);
		// Sample() runs in the middle of a picture, so what it reads is about the one before it.
		const FPicture* const* Later = ByFrame.Find(D.Frame + 1);
		if (!Seen || !Later) continue;
		Rows.Add({ float(D.Took), float((*Later)->Used / PerMs), float(D.Used / PerMs), SentMs.FindRef(D.Frame), (*Later)->Draw, (*Later)->DrawWait, (*Later)->Gpu, D.Frame });
	}
	if (Rows.IsEmpty()) return;

	TArray<FString> Lines { TEXT("picture,took_ms,game_worked_ms,draw_worked_ms,rhi_worked_ms,unreal_says_draw_ms,unreal_says_draw_waited_ms,unreal_says_gpu_ms") };
	for (const FRow& R : Rows) Lines.Add(FString::Printf(TEXT("%llu,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f"), R.Frame, R.Took, R.Game, R.Draw, R.Rhi, R.SaidDraw, R.SaidWait, R.Gpu));
	FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / TEXT("SpeedTests") / FString::Printf(TEXT("%s-%s-threads.csv"), *Tag, *Scene)));

	const auto Tell = [&Rows, &Scene](const TCHAR* Name, float FRow::* Field)
	{
		TArray<float> List;
		for (const FRow& R : Rows) List.Add(R.*Field);
		UE_LOG(LogTemp, Display, TEXT("ThreadWork %s: %s median %.2f, 99%% %.2f, most %.2f ms"), *Scene, Name, At(List, .5f), At(List, .99f), At(List, 1.f));
	};
	Tell(TEXT("picture took"), &FRow::Took);
	Tell(TEXT("game thread worked"), &FRow::Game);
	Tell(TEXT("drawing thread worked"), &FRow::Draw);
	Tell(TEXT("RHI thread worked"), &FRow::Rhi);
	Tell(TEXT("Unreal says drawing"), &FRow::SaidDraw);

	Rows.Sort([](const FRow& A, const FRow& B) { return A.Took > B.Took; });
	const int32 Slow = FMath::Max(Rows.Num() / 100, FMath::Min(Rows.Num(), 10));
	int32 Game = 0, Draw = 0, Rhi = 0, None = 0;
	for (int32 i = 0; i < Slow; ++i)
	{
		const FRow& R = Rows[i];
		const float Most = FMath::Max3(R.Game, R.Draw, R.Rhi);
		// Worked through at least four fifths of the picture: that's the thread that held it up.
		if (Most < .8f * R.Took) ++None; else if (Most == R.Game) ++Game; else if (Most == R.Draw) ++Draw; else ++Rhi;
		if (i < 10) UE_LOG(LogTemp, Display, TEXT("ThreadWork %s: slow picture %llu took %.2f ms. Worked: game %.2f, drawing %.2f, RHI %.2f. Unreal says drawing %.2f, card %.2f"),
			*Scene, R.Frame, R.Took, R.Game, R.Draw, R.Rhi, R.SaidDraw, R.Gpu);
	}
	UE_LOG(LogTemp, Display, TEXT("ThreadWork %s: of the %d slowest pictures, the game thread held up %d, drawing %d, RHI %d. In %d no thread worked through, so they waited for the card, the driver, helpers or a free core"),
		*Scene, Slow, Game, Draw, Rhi, None);
	if (bCores)
	{
		const double Total = Seconds * FPlatformMisc::NumberOfCoresIncludingHyperthreads();
		UE_LOG(LogTemp, Display, TEXT("ThreadWork %s: the game used %.0f%% of the processor, everything else on this computer %.0f%%"), *Scene, 100.0 * (Mine - StartMine) / Total, 100.0 * FMath::Max(All - StartAll - (Mine - StartMine), 0.0) / Total);
	}
}

#else

bool FThreadWork::Wanted() { return false; }
void FThreadWork::Sample(float) {}
void FThreadWork::End(const FString&, const FString&) {}

#endif
