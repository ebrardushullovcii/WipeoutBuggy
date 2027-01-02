#include "PhoneSpend.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "PhoneHeat.h"
#include "PhonePicture.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"
#include "TuneMenu.h"

namespace PhoneSpendLocal
{
	static int32 PackNow = 0;
	static int32 AnisoMode = 0;   // 0 Off, 1 -> 8x
	static int32 Edges = 0;       // 0 Off, 1 FXAA Q4 + Upscale Q3, 2 SMAA Med, 3 SMAA High
	static int32 Shadows = 0;     // 0 Off, 1 Tighter 2-cascade (Exp 3.0), 2 3 cascades + fine radius
	static int32 Bloom = 0;       // 0 Off, 1 Q3, 2 Q5
	static int32 CrowdLodIdx = 0; // 0 Off, 1 -> 0.90, 2 -> 1.00
	static bool bEffects = false; // false Off, true -> Emitter 1.0 + 480 puffs
	static int32 CrowdCapIdx = 0; // 0 Off, 1 -> 500, 2 -> 600
	static int32 ScreenPopIdx = 0;// 0 Off (94/95), 1 -> 98/98, 2 -> 100/100

	static void AddSwitch(FName Key, const TCHAR* Title, TArray<FSpeedSwitch::FChoice> Choices, TFunction<void(float)> ApplyFn)
	{
		for (const FSpeedSwitch& Existing : FSpeedSwitches::All())
		{
			if (Existing.Key == Key) return;
		}
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = Key;
		Sw.Category = TEXT("PhoneSpend");
		Sw.Title = Title;
		Sw.Choices = MoveTemp(Choices);
		Sw.Apply = MoveTemp(ApplyFn);
	}

	static void RegisterSwitches()
	{
		AddSwitch("PhoneSpendPack", TEXT("Phone quality spend: preset bundle"),
			{ { TEXT("Off (0.82)"), 0.f }, { TEXT("Balanced+ (~0 W net)"), 1.f }, { TEXT("Best+ (~0.15 W)"), 2.f }, { TEXT("Best+ with SMAA (~0.20 W)"), 3.f } },
			[](float V) { FPhoneSpend::SetPack(FMath::RoundToInt(V)); });
		AddSwitch("PhoneSpendAniso", TEXT("Phone spend: texture sharpness at flat angles (8x aniso)"),
			{ { TEXT("Off"), 0.f }, { TEXT("8x"), 1.f } },
			[](float V) { FPhoneSpend::SetAniso(FMath::RoundToInt(V)); });
		AddSwitch("PhoneSpendEdges", TEXT("Phone spend: edge smoothing & upscale"),
			{ { TEXT("Off (FXAA Q1)"), 0.f }, { TEXT("FXAA Q4 + Upscale Q3"), 1.f }, { TEXT("SMAA Medium"), 2.f }, { TEXT("SMAA High"), 3.f } },
			[](float V) { FPhoneSpend::SetEdgeMode(FMath::RoundToInt(V)); });
		AddSwitch("PhoneSpendShadows", TEXT("Phone spend: sharper sun shadows"),
			{ { TEXT("Off (2 casc Exp 2.0)"), 0.f }, { TEXT("Tighter 2 casc (Exp 3.0, 0 mW)"), 1.f }, { TEXT("3 cascades + fine radius"), 2.f } },
			[](float V) { FPhoneSpend::SetShadowMode(FMath::RoundToInt(V)); });
		AddSwitch("PhoneSpendBloom", TEXT("Phone spend: smoother light glow (bloom)"),
			{ { TEXT("Off (Q1 quarter-res)"), 0.f }, { TEXT("Smooth (Q3 half-res)"), 1.f }, { TEXT("Full PC (Q5)"), 2.f } },
			[](float V) { FPhoneSpend::SetBloomMode(FMath::RoundToInt(V)); });
		AddSwitch("PhoneSpendCrowdLod", TEXT("Phone spend: surfer detail distance"),
			{ { TEXT("Off (0.75)"), 0.f }, { TEXT("Closer to PC (0.90)"), 1.f }, { TEXT("PC Ultra (1.00)"), 2.f } },
			[](float V) { FPhoneSpend::SetCrowdLodMode(FMath::RoundToInt(V)); });
		AddSwitch("PhoneSpendEffects", TEXT("Phone spend: full splashes, debris & puffs"),
			{ { TEXT("Off (0.8x / 420)"), 0.f }, { TEXT("Full PC (1.0x / 480)"), 1.f } },
			[](float V) { FPhoneSpend::SetFullEffects(V > 0.5f); });
		AddSwitch("PhoneSpendCrowdCap", TEXT("Phone spend: late-wave surfer limit"),
			{ { TEXT("Off (400)"), 0.f }, { TEXT("500 surfers"), 1.f }, { TEXT("600 surfers (PC)"), 2.f } },
			[](float V) { FPhoneSpend::SetCrowdCapMode(FMath::RoundToInt(V)); });
		AddSwitch("PhoneSpendScreenPop", TEXT("Phone spend: bright whites & blue sky (OLED only)"),
			{ { TEXT("Off (94% / 95%)"), 0.f }, { TEXT("Brighter (98% / 98%)"), 1.f }, { TEXT("Full PC (100% / 100%)"), 2.f } },
			[](float V) { FPhoneSpend::SetScreenPop(FMath::RoundToInt(V)); });
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::GetOnPostEngineInit().AddStatic(&RegisterSwitches);
	});

	static FTunePageMaker Page(TEXT("Phone quality spend"), 13, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Picture;
		P.Choice(TEXT("Quality preset bundle (off = 0.82)"), "PhoneSpendPack",
			[] { return TArray<FString>{ TEXT("Off (0.82)"), TEXT("Balanced+ (~0 W net)"), TEXT("Best+ (~0.15 W)"), TEXT("Best+ with SMAA (~0.20 W)") }; },
			[] { return FPhoneSpend::Pack(); }, [](int32 I) { FPhoneSpend::SetPack(I); }).Starts(0).EveryCar();
		P.Choice(TEXT("Flat-angle road & sand sharpness (anisotropy)"), "PhoneSpendAniso",
			[] { return TArray<FString>{ TEXT("As in 0.82 (2x / 4x)"), TEXT("8x (PC Ultra)") }; },
			[] { return FPhoneSpend::Aniso() > 0 ? 1 : 0; }, [](int32 I) { FPhoneSpend::SetAniso(I); }).Starts(0).EveryCar();
		P.Choice(TEXT("Edge smoothing & upscale"), "PhoneSpendEdges",
			[] { return TArray<FString>{ TEXT("As in 0.82 (FXAA Q1 / Upscale Q2)"), TEXT("FXAA Q4 + Upscale Q3"), TEXT("SMAA Medium + Upscale Q3"), TEXT("SMAA High + Upscale Q3") }; },
			[] { return FPhoneSpend::EdgeMode(); }, [](int32 I) { FPhoneSpend::SetEdgeMode(I); }).Starts(0).EveryCar();
		P.Choice(TEXT("Sun shadow sharpness"), "PhoneSpendShadows",
			[] { return TArray<FString>{ TEXT("As in 0.82 (2 casc, Exp 2.0)"), TEXT("Tighter 2 cascades (Exp 3.0, 0 mW)"), TEXT("3 cascades + fine radius (~0.06 W)") }; },
			[] { return FPhoneSpend::ShadowMode(); }, [](int32 I) { FPhoneSpend::SetShadowMode(I); }).Starts(0).EveryCar();
		P.Choice(TEXT("Light glow (bloom)"), "PhoneSpendBloom",
			[] { return TArray<FString>{ TEXT("As in 0.82 (Q1 quarter-res)"), TEXT("Smooth (Q3 half-res)"), TEXT("Full PC (Q5)") }; },
			[] { return FPhoneSpend::BloomMode(); }, [](int32 I) { FPhoneSpend::SetBloomMode(I); }).Starts(0).EveryCar();
		P.Choice(TEXT("Surfer detail by distance"), "PhoneSpendCrowdLod",
			[] { return TArray<FString>{ TEXT("As in 0.82 (0.75)"), TEXT("Closer to PC (0.90)"), TEXT("PC Ultra (1.00)") }; },
			[] { return FPhoneSpend::CrowdLodMode(); }, [](int32 I) { FPhoneSpend::SetCrowdLodMode(I); }).Starts(0).EveryCar();
		P.Switch(TEXT("Full PC splashes, debris & puffs (1.0x / 480)"), "PhoneSpendEffects",
			[] { return FPhoneSpend::FullEffects(); }, [](bool bOn) { FPhoneSpend::SetFullEffects(bOn); }).Starts(0).EveryCar();
		P.Choice(TEXT("Late-wave surfer limit"), "PhoneSpendCrowdCap",
			[] { return TArray<FString>{ TEXT("As in 0.82 (400)"), TEXT("500 surfers"), TEXT("600 surfers (PC)") }; },
			[] { return FPhoneSpend::CrowdCapMode(); }, [](int32 I) { FPhoneSpend::SetCrowdCapMode(I); }).Starts(0).EveryCar();
		P.Choice(TEXT("Bright whites & blue sky (OLED screen only)"), "PhoneSpendScreenPop",
			[] { return TArray<FString>{ TEXT("As in 0.82 (94% / 95%)"), TEXT("Brighter (98% / 98%)"), TEXT("Full PC (100% / 100%)") }; },
			[] { return FPhoneSpend::ScreenPop(); }, [](int32 I) { FPhoneSpend::SetScreenPop(I); }).Starts(0).EveryCar();
	}, [](UWorld*) { return FPhoneHeat::On(); });
}

int32 FPhoneSpend::Pack() { return PhoneSpendLocal::PackNow; }

void FPhoneSpend::SetPack(int32 Mode)
{
	using namespace PhoneSpendLocal;
	Mode = FMath::Clamp(Mode, 0, 3);
	PackNow = Mode;
	if (Mode == 0)
	{
		AnisoMode = 0; Edges = 0; Shadows = 0; Bloom = 0; CrowdLodIdx = 0; bEffects = false; CrowdCapIdx = 0; ScreenPopIdx = 0;
	}
	else if (Mode == 1)
	{
		// Balanced+: ~0.03 W gross -> net even/under 0.82 on Wave 20/Race and ~-0.17 W below 0.82 in late rounds.
		AnisoMode = 1; Edges = 1; Shadows = 1; Bloom = 0; CrowdLodIdx = 0; bEffects = true; CrowdCapIdx = 0; ScreenPopIdx = 0;
	}
	else if (Mode == 2)
	{
		// Best+: ~0.15 W gross (still net below 0.82 in late rounds thanks to ios/late-gpu's -0.20 W).
		AnisoMode = 1; Edges = 1; Shadows = 2; Bloom = 1; CrowdLodIdx = 1; bEffects = true; CrowdCapIdx = 0; ScreenPopIdx = 0;
	}
	else
	{
		// Best+ with SMAA: swaps FXAA Q4 for UE 5.9 SMAA Medium (~+0.05 W over FXAA Q4) for direct A/B visual review.
		AnisoMode = 1; Edges = 2; Shadows = 2; Bloom = 1; CrowdLodIdx = 1; bEffects = true; CrowdCapIdx = 0; ScreenPopIdx = 0;
	}
	Apply();
}

int32 FPhoneSpend::Aniso() { return PhoneSpendLocal::AnisoMode > 0 ? 8 : 0; }
void FPhoneSpend::SetAniso(int32 Mode) { PhoneSpendLocal::AnisoMode = FMath::Clamp(Mode, 0, 1); Apply(); }

int32 FPhoneSpend::EdgeMode() { return PhoneSpendLocal::Edges; }
void FPhoneSpend::SetEdgeMode(int32 Mode) { PhoneSpendLocal::Edges = FMath::Clamp(Mode, 0, 3); Apply(); }

int32 FPhoneSpend::ShadowMode() { return PhoneSpendLocal::Shadows; }
void FPhoneSpend::SetShadowMode(int32 Mode) { PhoneSpendLocal::Shadows = FMath::Clamp(Mode, 0, 2); Apply(); }

int32 FPhoneSpend::BloomMode() { return PhoneSpendLocal::Bloom; }
void FPhoneSpend::SetBloomMode(int32 Mode) { PhoneSpendLocal::Bloom = FMath::Clamp(Mode, 0, 2); Apply(); }

float FPhoneSpend::CrowdLod() { static constexpr float Vals[] = { 0.f, 0.90f, 1.0f }; return Vals[PhoneSpendLocal::CrowdLodIdx]; }
int32 FPhoneSpend::CrowdLodMode() { return PhoneSpendLocal::CrowdLodIdx; }
void FPhoneSpend::SetCrowdLodMode(int32 Mode) { PhoneSpendLocal::CrowdLodIdx = FMath::Clamp(Mode, 0, 2); Apply(); }

bool FPhoneSpend::FullEffects() { return PhoneSpendLocal::bEffects; }
void FPhoneSpend::SetFullEffects(bool bOn) { PhoneSpendLocal::bEffects = bOn; Apply(); }

int32 FPhoneSpend::CrowdCap() { static constexpr int32 Caps[] = { 0, 500, 600 }; return Caps[PhoneSpendLocal::CrowdCapIdx]; }
int32 FPhoneSpend::CrowdCapMode() { return PhoneSpendLocal::CrowdCapIdx; }
void FPhoneSpend::SetCrowdCapMode(int32 Mode) { PhoneSpendLocal::CrowdCapIdx = FMath::Clamp(Mode, 0, 2); Apply(); }

int32 FPhoneSpend::ScreenPop() { return PhoneSpendLocal::ScreenPopIdx; }
void FPhoneSpend::SetScreenPop(int32 Mode) { PhoneSpendLocal::ScreenPopIdx = FMath::Clamp(Mode, 0, 2); Apply(); }

void FPhoneSpend::Apply()
{
	using namespace PhoneSpendLocal;
	if (!FPhoneHeat::On()) return;
	FSharedSettings::FHold Hold;
	constexpr FSharedSettings::EOwner Owner = FSharedSettings::EOwner::Phone;

	// Edge smoothing & upscale
	if (Edges == 1)
	{
		FSharedSettings::Want(Owner, TEXT("r.FXAA.Quality"), TEXT("4"));
		FSharedSettings::Want(Owner, TEXT("r.Upscale.Quality"), TEXT("3"));
		FSharedSettings::Drop(Owner, TEXT("r.SMAA.Quality"));
		if (!FPhoneHeat::bSmoothClouds) FSharedSettings::Drop(Owner, TEXT("r.Mobile.AntiAliasing"));
	}
	else if (Edges >= 2)
	{
		FSharedSettings::Drop(Owner, TEXT("r.FXAA.Quality"));
		FSharedSettings::Want(Owner, TEXT("r.Upscale.Quality"), TEXT("3"));
		FSharedSettings::Want(Owner, TEXT("r.SMAA.Quality"), Edges == 2 ? TEXT("1") : TEXT("2"));
		if (!FPhoneHeat::bSmoothClouds) FSharedSettings::Want(Owner, TEXT("r.Mobile.AntiAliasing"), TEXT("5"));
	}
	else
	{
		FSharedSettings::Drop(Owner, TEXT("r.FXAA.Quality"));
		FSharedSettings::Drop(Owner, TEXT("r.Upscale.Quality"));
		FSharedSettings::Drop(Owner, TEXT("r.SMAA.Quality"));
		if (!FPhoneHeat::bSmoothClouds) FSharedSettings::Drop(Owner, TEXT("r.Mobile.AntiAliasing"));
	}

	// Shadows (cascade count + exponent are applied in PhoneHeat::SunShadows every tick and on refresh)
	if (Shadows == 2)
	{
		FSharedSettings::Want(Owner, TEXT("r.Shadow.CSM.MaxCascades"), TEXT("3"));
		FSharedSettings::Want(Owner, TEXT("r.Shadow.RadiusThreshold"), TEXT("0.02"));
	}
	else
	{
		FSharedSettings::Drop(Owner, TEXT("r.Shadow.CSM.MaxCascades"));
		FSharedSettings::Drop(Owner, TEXT("r.Shadow.RadiusThreshold"));
	}

	// Bloom
	if (Bloom == 1) FSharedSettings::Want(Owner, TEXT("r.BloomQuality"), TEXT("3"));
	else if (Bloom == 2) FSharedSettings::Want(Owner, TEXT("r.BloomQuality"), TEXT("5"));
	else FSharedSettings::Drop(Owner, TEXT("r.BloomQuality"));

	// Screen white/blue cap (OLED display power only, 0 W GPU)
	if (ScreenPopIdx == 1) { FPhoneHeat::White = 0.98f; FPhoneHeat::Blue = 0.98f; }
	else if (ScreenPopIdx == 2) { FPhoneHeat::White = 1.0f; FPhoneHeat::Blue = 1.0f; }
	else { FPhoneHeat::White = 0.94f; FPhoneHeat::Blue = 0.95f; }

	// Re-apply PhonePicture (anisotropy, surfer LOD, emitters)
	FPhonePicture::Apply();
}

void FPhoneSpend::ApplyFromCommandLine()
{
	if (!FPhoneHeat::On()) return;
	FString Arg;
	if (!FParse::Value(FCommandLine::Get(), TEXT("PhoneSpend="), Arg)) return;
	Arg = Arg.TrimStartAndEnd();
	if (Arg.Equals(TEXT("Balanced"), ESearchCase::IgnoreCase) || Arg == TEXT("1")) SetPack(1);
	else if (Arg.Equals(TEXT("Best"), ESearchCase::IgnoreCase) || Arg == TEXT("2")) SetPack(2);
	else if (Arg.Equals(TEXT("BestSMAA"), ESearchCase::IgnoreCase) || Arg == TEXT("3")) SetPack(3);
	else if (Arg.Equals(TEXT("Off"), ESearchCase::IgnoreCase) || Arg == TEXT("0")) SetPack(0);
}
