#include "PhoneDetail.h"
#include "BuggyPawn.h"
#include "GameSettings.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PhonePicture.h"
#include "RaceClouds.h"
#include "RaceController.h"
#include "SharedSettings.h"
#include "SharpUpscalePage.h"
#if !defined(WB_HARNESS)
#include "SceneView.h"
#include "SceneViewExtension.h"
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
	FParse::Value(FCommandLine::Get(), TEXT("RaceFlat="), RaceFlat);
	FParse::Value(FCommandLine::Get(), TEXT("RaceTiny="), RaceTiny);
	FParse::Value(FCommandLine::Get(), TEXT("RaceSharp="), RaceSharp);
	FParse::Value(FCommandLine::Get(), TEXT("RaceClouds="), FRaceClouds::Most);
	FParse::Value(FCommandLine::Get(), TEXT("RaceRoad="), RaceRoad);
	if (int32 Fresh = 1; FParse::Value(FCommandLine::Get(), TEXT("RaceFresh="), Fresh)) bRaceFresh = Fresh != 0;
	int32 Given = 1;
	if (FParse::Value(FCommandLine::Get(), TEXT("PhoneKeep="), Given)) { if (!Given) { FPhonePicture::Set("pic_boost", 0); FPhonePicture::Set("pic_blur", 2); } }
#if !defined(WB_HARNESS)
	PhoneDetailLocal::Keeper = FSceneViewExtensions::NewExtension<PhoneDetailLocal::FKeepDetail>();
#endif
}

void FPhoneDetail::Flat()
{
	const int32 Own = FPhonePicture::Flat();
	FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.MaxAnisotropy"), FString::FromInt(bRaces ? FMath::Max(Own, RaceFlat) : Own));
}

void FPhoneDetail::Update(const ABuggyPawn* Car)
{
	using FShared = FSharedSettings;
	static bool bAsks = false;
	bRaces = Car && Cast<ARaceController>(Car->GetController());
	static int32 WasFlat = -1;
	if (const int32 Now = bRaces ? RaceFlat : 0; Now != WasFlat) { WasFlat = Now; Flat(); }
	static int32 WasSharp = 0, OwnSharp = 0;
	if (const int32 Now = bRaces ? RaceSharp : 0; Now != WasSharp)
	{
		if (!WasSharp) OwnSharp = FSharpUpscale::Method();
		FSharpUpscale::SetMethod(Now ? Now : OwnSharp);
		WasSharp = Now;
	}
	static float WasRoad = 0.f;
	if (const float Now = bRaces && !FGameSettings::Live.bCalm ? RaceRoad : 0.f; Now != WasRoad)
	{
		WasRoad = Now;
		if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Sharp.Road"))) Var->Set(Now, ECVF_SetByCode);
	}
	FRaceClouds::Show(Car ? Car->GetWorld() : nullptr, bRaces);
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
