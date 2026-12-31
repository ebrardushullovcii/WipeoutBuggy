#include "PhoneHeat.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "RoundGame.h"
#include "SharedSettings.h"
#include "TuneMenu.h"
#include "ViewCull.h"
#if PLATFORM_IOS
#include "HAL/PlatformFramePacer.h"
#endif

FPhoneHeat::FStep FPhoneHeat::Steps[Num] = {
	{ TEXT("Best picture"), 70.f, 360, 400, 60 },
	{ TEXT("Balanced"), 60.f, 240, 400, 60 },
	{ TEXT("Warm"), 52.5f, 150, 300, 60 },
	{ TEXT("Hot"), 45.f, 90, 250, 40 } };

namespace PhoneHeatLocal
{
	static FPhoneHeat::EWant Want = FPhoneHeat::EWant::Balanced;
	static int32 Step = 1, Pictures = 0;
	static float Dots = 0.f, SinceDots = 0.f, CoolerFor = 0.f;
	static bool bIdle = false;

	static bool Saves() { return FPlatformMisc::IsInLowPowerMode(); }

	/** What the player chose is where it starts, and the warmth only makes it easier. */
	static int32 Wanted()
	{
		const int32 From = Want == FPhoneHeat::EWant::Best ? 0 : Want == FPhoneHeat::EWant::Balanced ? 1 : 2;
		const int32 Warm = FPhoneHeat::Warm();
		return FMath::Max3(From, Warm == 2 ? 3 : Warm == 1 ? (From == 0 ? 1 : 2) : 0, Saves() ? 2 : 0);
	}

	/** A page is open, the round stands still, or somebody builds. */
	static bool Idles()
	{
		const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
		UWorld* World = View ? View->GetWorld() : nullptr;
		if (!World) return false;
		if (View->bDisableWorldRendering || World->IsPaused()) return true;
		const TActorIterator<ARoundGame> Round(World);
		return Round && (Round->IsPaused() || Round->IsBuilding());
	}

	static void SetPictures(int32 To)
	{
		if (To == Pictures) return;
		Pictures = To;
#if PLATFORM_IOS
		// The screen shows 120 a second, so 60, 40 and 30 are all even. An older one with 60 can't do 40.
		if (!FPlatformRHIFramePacer::SupportsFramePace(To)) To = 30;
		FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.VSync"), TEXT("1")); // the phone only listens to a new pace with this on
		FPlatformRHIFramePacer::SetFramePace(To);
#else
		static const bool bMeasures = FString(FCommandLine::Get()).Contains(TEXT("-SpeedTest"));
		if (!bMeasures) FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("t.MaxFPS"), FString::FromInt(To));
#endif
	}

	static bool Look(float Dt)
	{
		using P = FPhoneHeat;
		const int32 To = Wanted();
		// Easier at once. Richer only after it has stayed cooler for a while, one step at a time, or it would go back and forth.
		if (To >= Step) { Step = To; CoolerFor = 0.f; }
		else if ((CoolerFor += Dt) >= P::Patience) { --Step; CoolerFor = 0.f; }
		const P::FStep& S = P::Steps[Step];
		FViewCull::MaxGlobalPuffs = S.Specks;
		bIdle = Idles();
		SetPictures(bIdle ? FMath::Min(P::IdlePictures, S.Pictures) : Want == P::EWant::Cool ? FMath::Min(40, S.Pictures) : S.Pictures);
		// The size glides. While a page covers the world nobody sees it, so it jumps there.
		SinceDots += Dt;
		if (Dots <= 0.f || (Dots != S.Dots && (SinceDots >= 1.5f || bIdle)))
		{
			Dots = Dots <= 0.f || bIdle ? S.Dots : FMath::FInterpConstantTo(Dots, S.Dots, 1.f, 2.5f);
			SinceDots = 0.f;
			FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.ScreenPercentage"), FString::SanitizeFloat(Dots));
		}
		return true;
	}

	static void Start()
	{
		if (!FPhoneHeat::On()) return;
		FParse::Value(FCommandLine::Get(), TEXT("PhoneWarm="), FPhoneHeat::Pretend);
		FPhoneLook::Surfers = 1.2f; FPhoneLook::Bosses = 1.1f; FPhoneLook::Loot = 1.3f; FPhoneLook::Camera = 0.9f;
		Step = Wanted();
		FTSTicker::GetCoreTicker().AddTicker(TEXT("PhoneHeat"), 0.25f, &Look);
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });

	static FTunePageMaker Page(TEXT("Battery and heat"), 12, [](FTunePage& P, UTunePanel&)
	{
		using H = FPhoneHeat;
		P.Group = ETuneGroup::Picture;
		P.Action(TEXT("Right now"), [] {}, [] { return H::Summary(); }).OnlyShown();
		P.Choice(TEXT("Pretend the phone is"), NAME_None, [] { return TArray<FString>{ TEXT("As it really is"), TEXT("Cool"), TEXT("Warm"), TEXT("Hot") }; }, [] { return H::Pretend + 1; }, [](int32 I) { H::Pretend = I - 1; });
		P.Number(TEXT("Cooler for this long before the picture gets richer"), TEXT("s"), "HeatPatience", 10, 0, 300, 0, [] { return H::Patience; }, [](double V) { H::Patience = float(V); });
		P.Number(TEXT("Pictures a second in menus and while building"), TEXT(""), "HeatIdle", 10, 20, 60, 0, [] { return H::IdlePictures; }, [](double V) { H::IdlePictures = FMath::RoundToInt(V); });
		static const TCHAR* const Short[H::Num] = { TEXT("Best"), TEXT("Balanced"), TEXT("Warm"), TEXT("Hot") };
		for (int32 i = 0; i < H::Num; ++i)
		{
			H::FStep* S = &H::Steps[i];
			P.Number(*FString::Printf(TEXT("%s: size of the picture"), S->Name), TEXT("%"), FName(*FString::Printf(TEXT("Heat%sDots"), Short[i])), 2.5, 30, 100, 1, [S] { return S->Dots; }, [S](double V) { S->Dots = float(V); });
			P.Number(*FString::Printf(TEXT("%s: most specks of foam and dust"), S->Name), TEXT(""), FName(*FString::Printf(TEXT("Heat%sSpecks"), Short[i])), 30, 30, 600, 0, [S] { return S->Specks; }, [S](double V) { S->Specks = FMath::RoundToInt(V); });
			P.Number(*FString::Printf(TEXT("%s: most surfers"), S->Name), TEXT(""), FName(*FString::Printf(TEXT("Heat%sSurfers"), Short[i])), 50, 100, 600, 0, [S] { return S->Surfers; }, [S](double V) { S->Surfers = FMath::RoundToInt(V); });
		}
		const auto Share = [&P](const TCHAR* Text, FName Key, float& Value, double Low, double High) { P.Number(Text, TEXT("%"), Key, 5, Low, High, 0, [&Value] { return Value * 100.0; }, [&Value](double V) { Value = float(V / 100.0); }); };
		Share(TEXT("Surfers look this big"), "PhoneSurfers", FPhoneLook::Surfers, 80, 160);
		Share(TEXT("Bosses look this big"), "PhoneBosses", FPhoneLook::Bosses, 80, 150);
		Share(TEXT("Chests and XP stars look this big"), "PhoneLoot", FPhoneLook::Loot, 80, 200);
		Share(TEXT("How far away the camera is"), "PhoneCamera", FPhoneLook::Camera, 60, 120);
	}, [](UWorld*) { return FPhoneHeat::On(); });
}

bool FPhoneHeat::On()
{
#if PLATFORM_IOS
	return true;
#else
	static const bool bTry = FParse::Param(FCommandLine::Get(), TEXT("PhoneHeat"));
	return bTry;
#endif
}

void FPhoneHeat::Choose(EWant To)
{
	using namespace PhoneHeatLocal;
	if (To == Want) return;
	Want = To;
	Step = Wanted(); // the player asked for it, so no waiting
	CoolerFor = 0.f;
}

int32 FPhoneHeat::Now() { return PhoneHeatLocal::Step; }
int32 FPhoneHeat::Surfers() { return On() ? Steps[PhoneHeatLocal::Step].Surfers : MAX_int32; }

int32 FPhoneHeat::Warm()
{
	if (Pretend >= 0) return FMath::Min(Pretend, 2);
	const int32 State = int32(FPlatformMisc::GetDeviceThermalState());
	return State >= int32(EDeviceThermalState::Moderate) ? 2 : State >= int32(EDeviceThermalState::Light) ? 1 : 0;
}

FString FPhoneHeat::Summary()
{
	using namespace PhoneHeatLocal;
	static const TCHAR* const Names[] = { TEXT("cool"), TEXT("warm"), TEXT("hot") };
	return FString::Printf(TEXT("%s: phone %s%s, picture %.1f %%, %d a second%s"), Steps[Step].Name, Names[Warm()], Saves() ? TEXT(", saves power") : TEXT(""), Dots, Pictures, bIdle ? TEXT(" (nothing moves)") : TEXT(""));
}
