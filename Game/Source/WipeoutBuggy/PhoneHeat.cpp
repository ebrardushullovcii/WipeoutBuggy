#include "PhoneHeat.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "Phone.h"
#include "PlantDraw.h"
#include "PuffField.h"
#include "RoundGame.h"
#include "SharedSettings.h"
#include "TuneMenu.h"
#include "ViewCull.h"
#include "WeaponCalm.h"
#include "WeaponStage.h"

// Measured on a Mac with an M3, about as many dots as an iPhone, full wave, graphics only: 60 pictures a second 1.6 W and 30 only 0.8 W, but 70 to 55 % of the size just 0.15 W less.
FPhoneHeat::FStep FPhoneHeat::Steps[Num] = {
	{ TEXT("Best picture"), 85.f, 360, 400, 60 },
	{ TEXT("Balanced"), 75.f, 240, 400, 60 },
	{ TEXT("Warm"), 70.f, 150, 300, 40 },
	{ TEXT("Hot"), 62.5f, 90, 250, 30 } };

namespace PhoneHeatLocal
{
	static FPhoneHeat::EWant Want = FPhoneHeat::EWant::Balanced;
	static int32 Step = 1, Pictures = 0;
	static float Dots = 0.f, SinceDots = 0.f, CoolerFor = 0.f;
	static bool bIdle = false, bSmooth = false;
	/** From the command line. Below 0 the phone itself says it. */
	static int32 Given = -1, GivenWant = -1;

	static bool Saves() { return Phone::LowPower(); }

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
		FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.VSync"), TEXT("1")); // the phone only listens to a new pace with this on
		Phone::Pace(To);
#else
		static const bool bMeasures = FString(FCommandLine::Get()).Contains(TEXT("-SpeedTest"));
		if (!bMeasures) FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("t.MaxFPS"), FString::FromInt(To));
#endif
	}

	/** Less around the car: the weapons share a smaller part of the picture, and what is nearly gone isn't drawn as loose dots. */
	static void CalmDown()
	{
		static float Was = -1.f;
		if (Was == FPhoneHeat::Calm) return;
		Was = FPhoneHeat::Calm;
		for (FCalmNumber& N : FCalmView::Picture) N.Mine = N.Usual() * Was;
		for (FCalmNumber& N : FCalmView::Most) N.Mine = N.Usual() * Was;
		for (FCalmNumber& N : FCalmView::Shows) N.Mine = FMath::Min(N.Usual() * 0.5f, 0.75f);
		FWeaponStage::Beams.Mine = FWeaponStage::Lights.Mine = 0.f; // on a small screen these lines and lights hid the fight
		FCalmView::SkipBelow = 0.45f; // the simple smoothing leaves see-through pieces as dots, so the faint ones go
		UPuffField::FadeCutMode = 2;
	}

	static bool Look(float Dt)
	{
		using P = FPhoneHeat;
		CalmDown();
		const int32 To = Wanted();
		// Easier at once. Richer only after it has stayed cooler for a while, one step at a time, or it would go back and forth.
		if (To >= Step) { Step = To; CoolerFor = 0.f; }
		else if ((CoolerFor += Dt) >= P::Patience) { --Step; CoolerFor = 0.f; }
		const P::FStep& S = P::Steps[Step];
		FViewCull::MaxGlobalPuffs = S.Specks;
		bIdle = Idles();
		// Decided for everybody: Best picture always makes 60 and Cool always 40. Balanced makes 60 until the phone is warm.
		int32 Moving = Want == P::EWant::Best ? 60 : S.Pictures;
		// F1 > Wild picture: with every second picture made up, 60 cost about what 30 do. So it shows 60 even when warm, and never makes any up while it rests at 30.
		static IConsoleVariable* const Double = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.Double"));
		static IConsoleVariable* const Rests = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.DoubleRest"));
		if (Double && Double->GetInt() > 0)
		{
			Moving = 60;
			if (Rests && (Rests->GetInt() > 0) != bIdle) Rests->Set(bIdle ? 1 : 0, ECVF_SetByCode);
		}
		SetPictures(bIdle ? FMath::Min(P::IdlePictures, Moving) : Moving);
		// Smooth clouds in place of dotted ones, for 0.17 W more. A hot phone does without.
		const bool bSmoothNow = P::bSmoothClouds && Want == P::EWant::Best && P::Warm() < 2;
		if (bSmoothNow != bSmooth)
		{
			bSmooth = bSmoothNow;
			if (bSmooth) FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.Mobile.AntiAliasing"), TEXT("2"));
			else FSharedSettings::Drop(FSharedSettings::EOwner::Phone, TEXT("r.Mobile.AntiAliasing"));
		}
		// The size glides. While a page covers the world nobody sees it, so it jumps there.
		SinceDots += Dt;
		if (Dots <= 0.f || (Dots != S.Dots && (SinceDots >= 1.5f || bIdle)))
		{
			Dots = Dots <= 0.f || bIdle ? S.Dots : FMath::FInterpConstantTo(Dots, S.Dots, 1.f, 2.5f);
			SinceDots = 0.f;
			FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.ScreenPercentage"), FString::SanitizeFloat(Dots));
		}
		static int32 Told = -1;
		if (Told != Step * 1000 + Pictures)
		{
			Told = Step * 1000 + Pictures;
			UE_LOG(LogTemp, Display, TEXT("PhoneHeat: %s, at most %d surfers, smoothing %s"), *P::Summary(), S.Surfers, *IConsoleManager::Get().FindConsoleVariable(TEXT("r.Mobile.AntiAliasing"))->GetString());
		}
		return true;
	}

	static void Start()
	{
		if (!FPhoneHeat::On()) return;
		FParse::Value(FCommandLine::Get(), TEXT("PhoneWarm="), Given);
		if (FParse::Value(FCommandLine::Get(), TEXT("PhoneWant="), GivenWant)) Want = FPhoneHeat::EWant(FMath::Clamp(GivenWant, 0, 2));
		FPhoneLook::Surfers = 1.2f; FPhoneLook::Bosses = 1.f; FPhoneLook::Loot = 1.3f; FPhoneLook::Camera = 0.9f;
		FPlantDraw::bQuick = false; // the processor picks the plants in view, which takes a third fewer orders to draw: 650 in place of 1,015 in a full wave
		Step = Wanted();
		FTSTicker::GetCoreTicker().AddTicker(TEXT("PhoneHeat"), 0.25f, &Look);
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });

	static FTunePageMaker Page(TEXT("Battery and heat"), 12, [](FTunePage& P, UTunePanel&)
	{
		using H = FPhoneHeat;
		P.Group = ETuneGroup::Picture;
		P.Action(TEXT("Right now"), [] {}, [] { return H::Summary(); }).OnlyShown();
		P.Number(TEXT("Cooler for this long before the picture gets richer"), TEXT("s"), "HeatPatience", 10, 0, 300, 0, [] { return H::Patience; }, [](double V) { H::Patience = float(V); });
		P.Number(TEXT("Pictures a second in menus and while building"), TEXT(""), "HeatIdle", 10, 20, 60, 0, [] { return H::IdlePictures; }, [](double V) { H::IdlePictures = FMath::RoundToInt(V); });
		P.Switch(TEXT("Best picture has smooth clouds in place of dotted ones"), "HeatSmooth", [] { return H::bSmoothClouds; }, [](bool b) { H::bSmoothClouds = b; });
		static const TCHAR* const Short[H::Num] = { TEXT("Best"), TEXT("Balanced"), TEXT("Warm"), TEXT("Hot") };
		for (int32 i = 0; i < H::Num; ++i)
		{
			H::FStep* S = &H::Steps[i];
			P.Number(*FString::Printf(TEXT("%s: size of the picture"), S->Name), TEXT("%"), FName(*FString::Printf(TEXT("Heat%sDots"), Short[i])), 2.5, 30, 100, 1, [S] { return S->Dots; }, [S](double V) { S->Dots = float(V); });
			P.Number(*FString::Printf(TEXT("%s: most specks of foam and dust"), S->Name), TEXT(""), FName(*FString::Printf(TEXT("Heat%sSpecks"), Short[i])), 30, 30, 600, 0, [S] { return S->Specks; }, [S](double V) { S->Specks = FMath::RoundToInt(V); });
			P.Number(*FString::Printf(TEXT("%s: most surfers"), S->Name), TEXT(""), FName(*FString::Printf(TEXT("Heat%sSurfers"), Short[i])), 50, 100, 600, 0, [S] { return S->Surfers; }, [S](double V) { S->Surfers = FMath::RoundToInt(V); });
		}
		const auto Share = [&P](const TCHAR* Text, FName Key, float& Value, double Low, double High) { P.Number(Text, TEXT("%"), Key, 5, Low, High, 0, [&Value] { return Value * 100.0; }, [&Value](double V) { Value = float(V / 100.0); }); };
		Share(TEXT("Weapons may cover this much, compared with the PC"), "PhoneCalm", H::Calm, 30, 100);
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
	if (To == Want || GivenWant >= 0) return;
	Want = To;
	Step = Wanted(); // the player asked for it, so no waiting
	CoolerFor = 0.f;
}

int32 FPhoneHeat::Now() { return PhoneHeatLocal::Step; }
int32 FPhoneHeat::Surfers() { return On() ? Steps[PhoneHeatLocal::Step].Surfers : MAX_int32; }

int32 FPhoneHeat::Warm()
{
	if (PhoneHeatLocal::Given >= 0) return FMath::Min(PhoneHeatLocal::Given, 2);
	return FMath::Min(int32(Phone::Heat()), 2);
}

FString FPhoneHeat::Words()
{
	using namespace PhoneHeatLocal;
	static const TCHAR* const Names[] = { TEXT("cool"), TEXT("warm"), TEXT("hot") };
	return FString::Printf(TEXT("Your phone is %s%s. Right now that means %d pictures a second while you drive."), Names[Warm()], Saves() ? TEXT(" and saves power") : TEXT(""), Want == FPhoneHeat::EWant::Best ? 60 : Steps[Step].Pictures);
}

FString FPhoneHeat::Summary()
{
	using namespace PhoneHeatLocal;
	static const TCHAR* const Names[] = { TEXT("cool"), TEXT("warm"), TEXT("hot") };
	return FString::Printf(TEXT("%s: phone %s%s, picture %.1f %%, %d a second%s"), Steps[Step].Name, Names[Warm()], Saves() ? TEXT(", saves power") : TEXT(""), Dots, Pictures, bIdle ? TEXT(" (nothing moves)") : TEXT(""));
}
