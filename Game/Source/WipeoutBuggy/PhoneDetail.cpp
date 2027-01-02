#include "PhoneDetail.h"
#include "BuggyPawn.h"
#include "GameSettings.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PhonePicture.h"
#include "RaceController.h"
#include "SharedSettings.h"
#include "SharpUpscalePage.h"
#if !defined(WB_HARNESS)
#include "../../Plugins/WildPicture/Source/WildPicture/Public/WildRoad.h"
#include "CarModels.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Features/IModularFeatures.h"
#include "GameFramework/PlayerController.h"
#include "SceneView.h"
#include "SceneViewExtension.h"
#endif

namespace PhoneDetailLocal
{
	/** -RaceRoad=0.5, for tests. Below 0 the player's setting counts. */
	static float GivenRoad = -1.f;
}

#if !defined(WB_HARNESS)
namespace PhoneDetailLocal
{
	/** The jets of boosting cars, so their outlines stay sharp while the road under them streaks. The player's come first. */
	struct FJets : IWildRoad
	{
		virtual void Flames(const UWorld& World, const FVector& Eye, TArray<FWildFlame>& Out) override
		{
			const APlayerController* Who = World.GetFirstPlayerController();
			const ABuggyPawn* Mine = Who ? Cast<ABuggyPawn>(Who->GetPawn()) : nullptr;
			if (Mine) Add(*Mine, Out);
			for (TActorIterator<ABuggyPawn> It(&World); It; ++It)
				if (*It != Mine && FVector::DistSquared(It->GetActorLocation(), Eye) < FMath::Square(3500.)) Add(**It, Out);
		}
		static void Add(const ABuggyPawn& Car, TArray<FWildFlame>& Out)
		{
			for (int32 i = 0; i < FCarModel::MaxJets; ++i)
				if (const ABuggyPawn::FJetSeen& J = Car.LastJet(i); J.bBurns) Out.Add({ J.At, J.At + J.Way * J.Long, 32.f });
		}
	};
	static FJets Jets;
}
#endif

#if !defined(WB_HARNESS)
namespace PhoneDetailLocal
{
	/** The last word on how soon models get simpler, for each picture. A setting would do the same, but another value for one of those every picture makes Unreal look at everything again. */
	class FKeepDetail : public FSceneViewExtensionBase
	{
	public:
		FKeepDetail(const FAutoRegister& Register) : FSceneViewExtensionBase(Register) {}
		virtual void SetupViewFamily(FSceneViewFamily&) override {}
		virtual void BeginRenderViewFamily(FSceneViewFamily&) override {}
		virtual void SetupView(FSceneViewFamily&, FSceneView& View) override
		{
			if (FPhoneDetail::bKeep && View.FOV > 90.f && View.FOV < 170.f) View.LODDistanceFactor = 1.f / FMath::Tan(FMath::DegreesToRadians(View.FOV * 0.5f));
			if (FPhoneDetail::bRaces) View.LODDistanceFactor /= FMath::Max(FPhoneDetail::RaceFar, 0.1f);
		}
	};
	static TSharedPtr<FKeepDetail, ESPMode::ThreadSafe> Keeper;
}
#endif

void FPhoneDetail::Start()
{
	FParse::Value(FCommandLine::Get(), TEXT("RaceDots="), RaceDots);
	FParse::Value(FCommandLine::Get(), TEXT("RaceFar="), RaceFar);
	FParse::Value(FCommandLine::Get(), TEXT("RaceTiny="), RaceTiny);
	FParse::Value(FCommandLine::Get(), TEXT("RaceSharp="), RaceSharp);
	FParse::Value(FCommandLine::Get(), TEXT("RaceRoad="), PhoneDetailLocal::GivenRoad);
	if (int32 Fresh = 1; FParse::Value(FCommandLine::Get(), TEXT("RaceFresh="), Fresh)) bRaceFresh = Fresh != 0;
	int32 Given = 1;
	if (FParse::Value(FCommandLine::Get(), TEXT("PhoneKeep="), Given)) { if (!Given) { FPhonePicture::Set("pic_boost", 0); FPhonePicture::Set("pic_blur", 2); } }
#if !defined(WB_HARNESS)
	IModularFeatures::Get().RegisterModularFeature(IWildRoad::FeatureName(), &PhoneDetailLocal::Jets);
	PhoneDetailLocal::Keeper = FSceneViewExtensions::NewExtension<PhoneDetailLocal::FKeepDetail>();
#endif
}

void FPhoneDetail::Update(const ABuggyPawn* Car)
{
	using FShared = FSharedSettings;
	static bool bAsks = false;
	bRaces = Car && Cast<ARaceController>(Car->GetController());
	static int32 WasSharp = 0, OwnSharp = 0;
	if (const int32 Now = bRaces ? RaceSharp : 0; Now != WasSharp)
	{
		if (!WasSharp) OwnSharp = FSharpUpscale::Method();
		FSharpUpscale::SetMethod(Now ? Now : OwnSharp);
		WasSharp = Now;
	}
	static float WasRoad = 0.f;
	if (const float Now = bRaces && !FGameSettings::Live.bCalm ? (PhoneDetailLocal::GivenRoad >= 0.f ? PhoneDetailLocal::GivenRoad : RaceRoad) : 0.f; Now != WasRoad)
	{
		WasRoad = Now;
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.Road"))) Var->Set(Now, ECVF_SetByCode);
	}
	static float WasTiny = 0.f;
	if (const float Now = bRaces ? RaceTiny : 0.f; Now != WasTiny)
	{
		WasTiny = Now;
		if (Now > 0.f) FShared::Want(FShared::EOwner::Phone, TEXT("r.Shadow.RadiusThreshold"), FString::SanitizeFloat(Now / 100.f));
		else FShared::Drop(FShared::EOwner::Phone, TEXT("r.Shadow.RadiusThreshold"));
	}
	const bool bWant = bKeep && bRaces;
	if (bWant == bAsks) return;
	bAsks = bWant;
	if (bWant)
	{
		FShared::Want(FShared::EOwner::Phone, TEXT("r.Streaming.Boost"), TEXT("2"));
		FShared::Want(FShared::EOwner::Phone, TEXT("r.Streaming.FramesForFullUpdate"), TEXT("10"));
	}
	else
	{
		FShared::Drop(FShared::EOwner::Phone, TEXT("r.Streaming.Boost"));
		FShared::Drop(FShared::EOwner::Phone, TEXT("r.Streaming.FramesForFullUpdate"));
	}
}
