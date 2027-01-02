#include "PhoneDetail.h"
#include "BuggyPawn.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PhonePicture.h"
#include "RaceController.h"
#include "SharedSettings.h"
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
			if (!FPhoneDetail::bKeep || View.FOV <= 90.f || View.FOV >= 170.f) return;
			View.LODDistanceFactor = 1.f / FMath::Tan(FMath::DegreesToRadians(View.FOV * 0.5f));
		}
	};
	static TSharedPtr<FKeepDetail, ESPMode::ThreadSafe> Keeper;
}
#endif

void FPhoneDetail::Start()
{
	if (int32 Fresh = 1; FParse::Value(FCommandLine::Get(), TEXT("RaceFresh="), Fresh)) bRaceFresh = Fresh != 0;
	int32 Given = 1;
	if (FParse::Value(FCommandLine::Get(), TEXT("PhoneKeep="), Given)) { if (!Given) { FPhonePicture::Set("pic_boost", 0); FPhonePicture::Set("pic_blur", 2); } }
#if !defined(WB_HARNESS)
	PhoneDetailLocal::Keeper = FSceneViewExtensions::NewExtension<PhoneDetailLocal::FKeepDetail>();
#endif
}

void FPhoneDetail::Update(const ABuggyPawn* Car)
{
	using FShared = FSharedSettings;
	static bool bAsks = false;
	bRaces = Car && Cast<ARaceController>(Car->GetController());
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
