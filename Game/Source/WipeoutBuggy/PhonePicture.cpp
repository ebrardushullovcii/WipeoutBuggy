#include "PhonePicture.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PhoneDetail.h"
#include "PhoneHeat.h"
#include "PhoneSpend.h"
#include "PlantDraw.h"
#include "SharedSettings.h"

namespace PhonePictureLocal
{
	struct FRow { FName Key; int32 Steps, Battery, Balanced, Best, Now; };
	static TArray<FRow>& Rows()
	{
		static TArray<FRow> All = {
			{ "pic_sharp", 4, 0, 1, 2, 1 }, { "pic_far", 4, 0, 3, 3, 3 }, { "pic_plants", 3, 0, 2, 2, 2 }, { "pic_shadows", 3, 1, 2, 2, 2 },
			{ "pic_effects", 3, 0, 2, 2, 2 }, { "pic_crowd", 3, 0, 1, 1, 1 }, { "pic_blur", 3, 1, 1, 1, 1 }, { "pic_boost", 2, 1, 1, 1, 1 } };
		return All;
	}
	/** The command line decides, and nobody else. */
	static bool bFixed = false;
	static bool bWarm = false;
	static int32 Most(FName Key) { return !bWarm ? MAX_int32 : Key == "pic_far" ? 2 : Key == "pic_plants" ? 1 : MAX_int32; }
	static FRow* Find(FName Key) { return Rows().FindByPredicate([Key](const FRow& R) { return R.Key == Key; }); }
	static int32 At(FName Key) { const FRow* R = Find(Key); return R ? R->Now : 0; }

	static void Want(const TCHAR* Setting, float Value) { FSharedSettings::Want(FSharedSettings::EOwner::Phone, Setting, FString::SanitizeFloat(Value)); }

	static void Use(FName Key, int32 S)
	{
		S = FMath::Min(S, Most(Key));
		if (Key == "pic_sharp")
		{
			static constexpr float Ground[] = { 1, 2, 4, 8 };
			const float Aniso = FPhoneSpend::Aniso() > 0 ? FMath::Max(Ground[S], float(FPhoneSpend::Aniso())) : Ground[S];
			Want(TEXT("r.MaxAnisotropy"), Aniso);
		}
		else if (Key == "pic_far")
		{
			// Measured on a Mac: all of this together costs next to nothing, except for surfers in more detail (up to 0.45 W), so those only get a little.
			// How far small things show at all, when models get simpler (more is sooner), and the same for people, surfers and both kinds of towers
			static constexpr float See[] = { .45f, .6f, 1.f, 1.2f }, Sooner[] = { 2.f, 1.6f, 1.f, .8f }, People[] = { .35f, .45f, .8f, 1.f }, Crowd[] = { .5f, .6f, .65f, .75f }, Merged[] = { .55f, .7f, .9f, 1.f }, Towers[] = { .65f, .8f, 1.f, 1.2f };
			Want(TEXT("r.ViewDistanceScale"), See[S]);
			Want(TEXT("r.StaticMeshLODDistanceScale"), Sooner[S]);
			Want(TEXT("r.SkeletalMeshLODRadiusScale"), People[S]);
			const float CrowdLod = FPhoneSpend::CrowdLod() > 0.f ? FMath::Max(Crowd[S], FPhoneSpend::CrowdLod()) : Crowd[S];
			Want(TEXT("wb.CrowdLodScale"), CrowdLod);
			Want(TEXT("wb.MergedLodScale"), Merged[S]);
			Want(TEXT("wb.TowerSkinLodScale"), Towers[S]);
		}
		else if (Key == "pic_plants")
		{
			static constexpr float Detail[] = { .7f, 1.f, 1.6f };
			static constexpr float Reach[] = { .25f, .7f, 1.5f };
			FPlantDraw::Detail = Detail[S]; FPlantDraw::Reach = Reach[S];
			const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
			if (View && View->GetWorld()) { FPlantDraw::Apply(View->GetWorld()); for (TActorIterator<AArtInstances> It(View->GetWorld()); It; ++It) It->ApplyCull(); }
		}
		else if (Key == "pic_effects")
		{
			static constexpr float Share[] = { .35f, .5f, .8f };
			const float Emit = FPhoneSpend::FullEffects() ? FMath::Max(Share[S], 1.0f) : Share[S];
			Want(TEXT("r.EmitterSpawnRateScale"), Emit);
		}
		else if (Key == "pic_blur") FPhoneDetail::Lines = .5f * S;
		else if (Key == "pic_boost") FPhoneDetail::bKeep = S > 0;
		// Size, shadows, specks and surfers are asked for by PhoneHeat.cpp, which may go below them
	}
}

void FPhonePicture::Set(FName Key, int32 Step)
{
	if (PhonePictureLocal::bFixed) return;
	PhonePictureLocal::FRow* R = PhonePictureLocal::Find(Key);
	if (!R) { UE_LOG(LogTemp, Warning, TEXT("PhonePicture: there is no %s"), *Key.ToString()); return; }
	Step = FMath::Clamp(Step, 0, R->Steps - 1);
	if (R->Now == Step) return;
	R->Now = Step;
	if (FPhoneHeat::On()) PhonePictureLocal::Use(Key, Step);
}

int32 FPhonePicture::Get(FName Key) { return PhonePictureLocal::At(Key); }
int32 FPhonePicture::Steps(FName Key) { const PhonePictureLocal::FRow* R = PhonePictureLocal::Find(Key); return R ? R->Steps : 0; }

TMap<FName, int32> FPhonePicture::Preset(int32 Which)
{
	TMap<FName, int32> Out;
	for (const PhonePictureLocal::FRow& R : PhonePictureLocal::Rows()) Out.Add(R.Key, Which <= 0 ? R.Battery : Which == 1 ? R.Balanced : R.Best);
	return Out;
}

float FPhonePicture::Dots() { static constexpr float Size[] = { 65.f, 75.f, 87.5f, 100.f }; return Size[PhonePictureLocal::At("pic_sharp")]; }
float FPhonePicture::Shadows() { static constexpr float Reach[] = { 0.f, 45.f, 110.f }; return Reach[PhonePictureLocal::At("pic_shadows")]; }
int32 FPhonePicture::Specks() { static constexpr int32 Most[] = { 150, 280, 420 }; const int32 Base = Most[PhonePictureLocal::At("pic_effects")]; return FPhoneSpend::FullEffects() ? FMath::Max(Base, 480) : Base; }
int32 FPhonePicture::Surfers() { static constexpr int32 Most[] = { 250, 400, 600 }; const int32 Base = Most[PhonePictureLocal::At("pic_crowd")]; return FPhoneSpend::CrowdCap() > 0 ? FMath::Max(Base, FPhoneSpend::CrowdCap()) : Base; }
bool FPhonePicture::Smooth() { return PhonePictureLocal::At("pic_sharp") >= 2; }

void FPhonePicture::FromCommandLine()
{
	FString Text;
	int32 Want = 0, Keep = 0;
	const bool bFix = FParse::Value(FCommandLine::Get(), TEXT("PhoneWant="), Want) || FParse::Value(FCommandLine::Get(), TEXT("PhoneKeep="), Keep);
	if (!FParse::Value(FCommandLine::Get(), TEXT("PhonePic="), Text, false)) { PhonePictureLocal::bFixed = bFix; return; }
	TArray<FString> Parts;
	Text.ParseIntoArray(Parts, TEXT(","));
	for (const FString& One : Parts) { FString Key, Step; if (One.Split(TEXT(":"), &Key, &Step)) Set(*Key, FCString::Atoi(*Step)); }
	PhonePictureLocal::bFixed = true;
}

void FPhonePicture::Warm(bool bIs)
{
	using namespace PhonePictureLocal;
	if (bWarm == bIs) return;
	bWarm = bIs;
	for (const FName Key : { FName("pic_far"), FName("pic_plants") }) Use(Key, At(Key));
}

void FPhonePicture::Apply()
{
	if (FPhoneHeat::On()) for (const PhonePictureLocal::FRow& R : PhonePictureLocal::Rows()) PhonePictureLocal::Use(R.Key, R.Now);
}
