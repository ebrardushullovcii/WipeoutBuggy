#include "ShaderPrep.h"
#include "PhoneQuickStart.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "UObject/SoftObjectPath.h"
#include "UObject/StrongObjectPtr.h"
#include "Containers/Ticker.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "HAL/PlatformTime.h"
#include "Misc/App.h"
#include "PipelineStateCache.h"
#include "RoundArt.h"
#include "Settle.h"
#include "SignKit.h"
#include "UObject/Package.h"

namespace
{
	/** Models whose shaders still have to be asked for, and those of this level that were. */
	TArray<TWeakObjectPtr<UStaticMesh>> ToAsk;
	TSet<TObjectKey<UStaticMesh>> Asked;
	/** Session-wide precached meshes on phone (Metal keeps PSOs for process lifetime). */
	TSet<FString> AskedSession;
	TStrongObjectPtr<UInstancedStaticMeshComponent> ReusableDoll;
	TWeakObjectPtr<UWorld> AskedIn;
	FTSTicker::FDelegateHandle Asking;
	/** The wait that is on now, for the screen, and what had held up pictures when the last one ended. */
	bool bWaiting = false, bRaceHeld = false;
	double WaitBegan = 0.0;
	int32 MostNow = 0;
	uint32 LateBefore = 0;

	uint32 AllLate()
	{
		const FPSORuntimeCreationStats Now = PipelineStateCache::GetPSORuntimeCreationStats();
		return Now.GraphicsPSOHitches + Now.ComputePSOHitches;
	}

	/** Unreal knows best which shaders a model needs, but it only asks for them for a component. So one that is in no level wears each model for a moment, the way the pools do. */
	void AskFor(UStaticMesh* Model)
	{
		UInstancedStaticMeshComponent* Doll = nullptr;
		if (FPhoneQuickStart::FastShaders())
		{
			static bool bReleaser = false;
			if (!bReleaser)
			{
				bReleaser = true;
				FPhoneQuickStart::RegisterMemoryReleaser([]
				{
					if (ReusableDoll.IsValid()) ReusableDoll->SetStaticMesh(nullptr);
					ReusableDoll.Reset();
				});
			}
			if (!ReusableDoll.IsValid())
			{
				UInstancedStaticMeshComponent* Created = NewObject<UInstancedStaticMeshComponent>(GetTransientPackage(), NAME_None, RF_Transient);
				Created->bDisableCollision = true;
				Created->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				Created->SetGenerateOverlapEvents(false);
				Created->SetCanEverAffectNavigation(false);
				Created->SetMobility(EComponentMobility::Movable);
				Created->bReceivesDecals = false;
				ReusableDoll.Reset(Created);
			}
			Doll = ReusableDoll.Get();
		}
		else
		{
			Doll = NewObject<UInstancedStaticMeshComponent>(GetTransientPackage(), NAME_None, RF_Transient);
			Doll->bDisableCollision = true;
			Doll->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Doll->SetGenerateOverlapEvents(false);
			Doll->SetCanEverAffectNavigation(false);
			Doll->SetMobility(EComponentMobility::Movable);
			Doll->bReceivesDecals = false;
		}
		Doll->SetStaticMesh(Model);
		Doll->PrecachePSOs();
		Doll->SetStaticMesh(nullptr);
	}

	bool AskSome(float)
	{
		// Behind the loading screen there's time for more of them in one picture.
		const double Until = FPlatformTime::Seconds() + (bWaiting ? 0.02 : FRoundArt::PoolMs / 1000.0);
		while (ToAsk.Num() && FPlatformTime::Seconds() < Until) if (UStaticMesh* Model = ToAsk.Pop(EAllowShrinking::No).Get()) AskFor(Model);
		if (ToAsk.Num()) return true;
		Asking.Reset();
		return false;
	}
}

void FShaderPrep::Want(const TArray<UObject*>& Loaded)
{
	if (!bOn || !FApp::CanEverRender()) return;
	const bool bSessionCache = FPhoneQuickStart::FastShaders();
	if (AskedIn.Get() != GWorld) { AskedIn = GWorld; Asked.Reset(); ToAsk.Reset(); }
	for (UObject* Thing : Loaded)
	{
		UStaticMesh* Model = Cast<UStaticMesh>(Thing);
		if (!Model) continue;
		if (bSessionCache)
		{
			bool bKnownSession = false;
			AskedSession.Add(Model->GetPathName(), &bKnownSession);
			if (bKnownSession) continue;
		}
		bool bKnown = false;
		Asked.Add(Model, &bKnown);
		if (!bKnown) ToAsk.Add(Model);
	}
	if (ToAsk.Num() && !Asking.IsValid()) Asking = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&AskSome));
}

int32 FShaderPrep::Left() { return ToAsk.Num() + int32(PipelineStateCache::NumActivePrecacheRequests()); }
int32 FShaderPrep::Late() { return int32(AllLate() - LateBefore); }
bool FShaderPrep::Waits() { return bWaiting; }
bool FShaderPrep::HoldsRace() { return bRaceHeld; }

void FShaderPrep::Drop()
{
	if (bWaiting) PipelineStateCache::PrecachePSOsBoostToHighestPriority(false);
	bWaiting = bRaceHeld = false;
}

void FShaderPrep::Paint(const Sign::FPainter& P, FVector2f Middle)
{
	using namespace Sign;
	// Most of the time it's over before anybody could read this.
	if (!bWaiting || MostNow <= 0 || FPlatformTime::Seconds() - WaitBegan < 1.5) return;
	const float Done = 1.f - FMath::Clamp(float(Left()) / MostNow, 0.f, 1.f), Wide = 520.f;
	P.Text(TEXT("Getting your graphics card ready"), Middle, EFont::Bold, 34, Cream, EAlign::Center, 4);
	P.Text(TEXT("It only takes this long the first time"), Middle + FVector2f(0, 48), EFont::Bold, 26, Cream, EAlign::Center, 3);
	P.Fill(Middle + FVector2f(-Wide * .5f, 104), { Wide, 18 }, Ink);
	P.Fill(Middle + FVector2f(-Wide * .5f + 4, 108), { (Wide - 8) * Done, 10 }, Mustard);
}

void FShaderPrep::Begin()
{
	bUp = bWaiting = bOn && MostSeconds > 0.f && FSettle::HasPlayer();
	Began = WaitBegan = FPlatformTime::Seconds();
	bRaceHeld = false;
	Quiet = MostNow = 0;
	if (bUp) PipelineStateCache::PrecachePSOsBoostToHighestPriority(true);
}

bool FShaderPrep::Step(const FString& Where)
{
	if (!bUp) return false;
	const int32 Now = Left() + FRoundArt::PoolsLeft();
	MostNow = FMath::Max(MostNow, Now);
	// Unreal looks up what a thing needs in the background before it asks, so a single picture without requests doesn't say that all is done.
	Quiet = Now > 0 ? 0 : Quiet + 1;
	const double Took = FPlatformTime::Seconds() - Began;
	const int32 NeedQuiet = (FPhoneQuickStart::FastShaders() && MostNow == 0) ? 2 : 6;
	if (Quiet < NeedQuiet && Took < MostSeconds) return true;
	bUp = bWaiting = false;
	PipelineStateCache::PrecachePSOsBoostToHighestPriority(false);
	LastSeconds = float(Took); LastMost = MostNow; LastLeft = Now; LateBefore = AllLate();
	UE_LOG(LogTemp, Display, TEXT("Shaders: the loading screen of %s waited %.2f s for them. At most %d were on their way at once, %d still were at the end"), *Where, LastSeconds, LastMost, LastLeft);
	return false;
}

bool FShaderPrep::StepRace(const UWorld* World)
{
	static FShaderPrep Wait;
	static TWeakObjectPtr<const UWorld> For;
	if (For.Get() != World) { For = World; Wait.Begin(); }
	return bRaceHeld = Wait.Step(World->GetMapName());
}
