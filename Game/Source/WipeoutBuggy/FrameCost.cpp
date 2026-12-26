#include "FrameCost.h"

#if WITH_ENGINE
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/Parse.h"
#include "RenderTimer.h"
#include "SpeedTest.h"
#include "Stats/ThreadIdleStats.h"

namespace FrameCostLocal
{
	static TWeakObjectPtr<UGameViewportClient> Client;
	static FDelegateHandle Input, WorldStart, PreActors, PostActors, WorldEnd, PreUpdates;
	static FDelegateHandle DrawStart, Drawn, DrawEnd, PreSlate, PostSlate;
	static uint64 LastDraw = MAX_uint64;

	static bool Ours(const UWorld* W)
	{
		return W && Client.IsValid() && Client->GetWorld() == W;
	}
}

#endif

// A named game scope takes precedence over its surrounding engine phase.
// Waits is the same per-thread sleep/event counter FViewport subtracts from Game.
void FFrameCost::Charge(uint32 Now, uint32 Idle)
{
	const int32 Part = Running != INDEX_NONE ? Running : Phase;
	if (Part != INDEX_NONE)
	{
		const uint32 Elapsed = Now - Since;
		const uint32 Slept = Idle >= Waits ? Idle - Waits : 0;
		if (Elapsed > Slept) Ms[Part] += FPlatformTime::ToMilliseconds(Elapsed - Slept);
	}
	Since = Now;
	Waits = Idle;
}

void FFrameCost::Switch(int32 Part)
{
#if WITH_ENGINE
	Charge(FPlatformTime::Cycles(), bDetailed ? UE::Stats::FThreadIdleStats::Get().Waits : 0);
#else
	Charge(FPlatformTime::Cycles(), 0);
#endif
	Running = Part;
}

void FFrameCost::SetPhase(int32 NewPhase)
{
	if (!IsInGameThread()) return;
	Switch(Running);
	Phase = NewPhase;
}

void FFrameCost::Publish()
{
	At = GFrameCounter;
	for (int32 i = 0; i < Num; ++i) { Last[i] = Ms[i]; Ms[i] = 0.0; }
}

#if WITH_ENGINE
void FFrameCost::BeginDraw()
{
	// UnrealClient.cpp publishes GGameThreadTime once, just before the viewport client draws.
	// Its thread-local idle counter has already been reset. Close the old interval with the saved total.
	if (FrameCostLocal::LastDraw != GFrameCounter)
	{
		Charge(FPlatformTime::Cycles(), GGameThreadWaitTime);
		Waits = 0;
		Publish();
		FrameCostLocal::LastDraw = GFrameCounter;
	}
	SetPhase(Viewport);
}

void FFrameCost::Start()
{
	using namespace FrameCostLocal;
	bDetailed = true;
	Client = GEngine->GameViewport.Get();
	Input = FCoreDelegates::OnSamplingInput.AddLambda([] { SetPhase(InputAndEngine); });
	WorldStart = FWorldDelegates::OnWorldTickStart.AddLambda([](UWorld* W, ELevelTick, float)
	{
		if (Ours(W)) SetPhase(World);
	});
	PreActors = FWorldDelegates::OnWorldPreActorTick.AddLambda([](UWorld* W, ELevelTick, float)
	{
		if (Ours(W)) SetPhase(ActorGroups);
	});
	PostActors = FWorldDelegates::OnWorldPostActorTick.AddLambda([](UWorld* W, ELevelTick, float)
	{
		if (Ours(W)) SetPhase(World);
	});
	WorldEnd = FWorldDelegates::OnWorldTickEnd.AddLambda([](UWorld* W, ELevelTick, float)
	{
		if (Ours(W)) SetPhase(INDEX_NONE);
	});
	DrawStart = Client->OnBeginDraw().AddStatic(&BeginDraw);
	// No matching post-update delegate. Include the remaining scene submission through OnDrawn.
	PreUpdates = FWorldDelegates::OnWorldPreSendAllEndOfFrameUpdates.AddLambda([](UWorld* W)
	{
		if (Ours(W) && Phase == Viewport) SetPhase(SceneSubmit);
	});
	Drawn = Client->OnDrawn().AddLambda([] { SetPhase(Viewport); });
	DrawEnd = Client->OnEndDraw().AddLambda([] { SetPhase(AfterDraw); });
	if (FSlateApplication::IsInitialized())
	{
		PreSlate = FSlateApplication::Get().OnPreTick().AddLambda([](float) { SetPhase(Slate); });
		PostSlate = FSlateApplication::Get().OnPostTick().AddLambda([](float) { SetPhase(INDEX_NONE); });
	}
}

void FFrameCost::Shutdown()
{
	using namespace FrameCostLocal;
	if (!bDetailed) return;
	FCoreDelegates::OnSamplingInput.Remove(Input);
	FWorldDelegates::OnWorldTickStart.Remove(WorldStart);
	FWorldDelegates::OnWorldPreActorTick.Remove(PreActors);
	FWorldDelegates::OnWorldPostActorTick.Remove(PostActors);
	FWorldDelegates::OnWorldTickEnd.Remove(WorldEnd);
	FWorldDelegates::OnWorldPreSendAllEndOfFrameUpdates.Remove(PreUpdates);
	if (UGameViewportClient* V = Client.Get())
	{
		V->OnBeginDraw().Remove(DrawStart);
		V->OnDrawn().Remove(Drawn);
		V->OnEndDraw().Remove(DrawEnd);
	}
	if (FSlateApplication::IsInitialized())
	{
		FSlateApplication::Get().OnPreTick().Remove(PreSlate);
		FSlateApplication::Get().OnPostTick().Remove(PostSlate);
	}
	Client.Reset();
	LastDraw = MAX_uint64;
	bDetailed = false;
	Phase = INDEX_NONE;
	Waits = 0;
}

void FFrameCost::NextFrame()
{
	using namespace FrameCostLocal;
	static const bool bDisabled = FParse::Param(FCommandLine::Get(), TEXT("NoFramePhases"));
	const bool bWant = !bDisabled && (bShow || ASpeedTest::IsRunning()) && GEngine && IsValid(GEngine->GameViewport.Get());
	if (bDetailed && (!bWant || Client.Get() != GEngine->GameViewport.Get())) Shutdown();
	if (bWant && !bDetailed) Start();
	if (bDetailed) SetPhase(INDEX_NONE);
	if (!bDetailed || LastDraw != GFrameCounter - 1)
	{
		if (Running != INDEX_NONE) Since = FPlatformTime::Cycles();
		Publish();
	}
}
#else
// Portable tests have no game viewport, Slate frame or engine sleep counters.
void FFrameCost::NextFrame() { Publish(); }
void FFrameCost::Shutdown() {}
#endif
