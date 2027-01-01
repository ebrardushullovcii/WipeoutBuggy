#include "PhoneHeat.h"
#include "BuggyPawn.h"
#include "Camera/CameraComponent.h"
#include "Containers/Ticker.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformTime.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/Parse.h"
#include "Phone.h"
#include "PhoneDetail.h"
#include "PlantDraw.h"
#include "PuffField.h"
#include "RoundGame.h"
#include "SharedSettings.h"
#include "SoftSpots.h"
#include "SpeedSwitches.h"
#include "TuneMenu.h"
#include "ViewCull.h"
#include "WeaponCalm.h"
#include "WeaponStage.h"

// Measured on a Mac with an M3, about as many dots as an iPhone, full wave, graphics only: 60 pictures a second 1.6 W and 30 only 0.8 W, but 70 to 55 % of the size just 0.15 W less.
FPhoneHeat::FStep FPhoneHeat::Steps[Num] = {
	{ TEXT("Best picture"), 85.f, 360, 400, 60, 110.f },
	{ TEXT("Balanced"), 75.f, 240, 400, 60, 90.f },
	{ TEXT("Warm"), 70.f, 150, 300, 40, 60.f },
	{ TEXT("Hot"), 62.5f, 90, 250, 30, 30.f } };

namespace PhoneHeatLocal
{
	static FPhoneHeat::EWant Want = FPhoneHeat::EWant::Balanced;
	static int32 Step = 1, Pictures = 0;
	static float Dots = 0.f, SinceDots = 0.f, CoolerFor = 0.f;
	static bool bIdle = false, bSmooth = false;
	/** From the command line. Below 0 the phone itself says it. */
	static int32 Given = -1, GivenWant = -1;
	static bool bHeld = false;

	/** Seconds of rest and of driving. Each runs down again while the other one runs. */
	static float Rested = 0.f, Drove = 0.f, SlowFor = 0.f;
	/** After a long rest the chip is cool again, but iOS still says warm for up to twenty minutes more. Then 60 gets a try. */
	static bool bTries = false;
	static uint64 LastFrame = 0;

	static bool Saves() { return Phone::LowPower(); }

	/** Warm as far as the picture is concerned. */
	static int32 Counts() { const int32 Said = FPhoneHeat::Warm(); return bTries && Said == 1 ? 0 : Said; }

	static void Rest(float Dt)
	{
		using P = FPhoneHeat;
		Rested = bIdle ? FMath::Min(Rested + Dt, P::RestFor) : FMath::Max(Rested - Dt, 0.f);
		Drove = bIdle ? FMath::Max(Drove - Dt, 0.f) : FMath::Min(Drove + Dt, P::EarlyAfter + 60.f);
		const float Rate = float(GFrameCounter - LastFrame) / FMath::Max(Dt, 0.01f);
		LastFrame = GFrameCounter;
		// Falling well short of its 60 for some seconds is the first sign, long before iOS says anything.
		SlowFor = !bIdle && Pictures == 60 && Rate < 50.f ? SlowFor + Dt : 0.f;
		if (!bTries && P::Warm() == 1 && Rested >= P::RestFor) { bTries = true; Step = FMath::Max(Step - 1, 0); }
		else if (bTries && (P::Warm() != 1 || SlowFor > 5.f)) { bTries = false; Rested = 0.f; }
	}

	/** What the player chose is where it starts, and the warmth only makes it easier. */
	static int32 Wanted()
	{
		const int32 From = Want == FPhoneHeat::EWant::Best ? 0 : Want == FPhoneHeat::EWant::Balanced ? 1 : 2;
		const int32 Warm = Counts();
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

	static ABuggyPawn* Car()
	{
		const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
		UWorld* World = View ? View->GetWorld() : nullptr;
		const APlayerController* Who = World ? World->GetFirstPlayerController() : nullptr;
		return Who ? Cast<ABuggyPawn>(Who->GetPawn()) : nullptr;
	}

	/** The maps' suns are made for the PC's virtual shadow maps and have no reach of their own for a phone's kind of shadow, so without this nothing throws one. */
	static void SunShadows(float Metres)
	{
		USoftSpots::bReal = Metres > 0.f;
		// The surfers near the car throw real ones too. Those behind them, whose model is too simple for that, stand on a spot.
		FSpeedLab::bStandInCrowdBlobs = true;
		const bool bShort = Metres < 50.f; // only the car and what is right around it
		USoftSpots::CrowdFrom = Metres <= 0.f ? 0 : bShort ? 2 : 3;
		if (bShort) FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("wb.CrowdShadowLod"), TEXT("2"));
		else FSharedSettings::Drop(FSharedSettings::EOwner::Phone, TEXT("wb.CrowdShadowLod"));
		const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
		UWorld* World = View ? View->GetWorld() : nullptr;
		if (!World) return;
		for (TActorIterator<ADirectionalLight> It(World); It; ++It)
			if (UDirectionalLightComponent* Sun = Cast<UDirectionalLightComponent>(It->GetLightComponent()); Sun && Sun->CastShadows)
			{
				if (Sun->DynamicShadowDistanceMovableLight != Metres * 100.f) Sun->SetDynamicShadowDistanceMovableLight(Metres * 100.f);
				// A fine one around the car and a wider one behind it. Warm phones get by with one.
				Sun->SetDynamicShadowCascades(Metres > 70.f ? 2 : 1);
				Sun->SetCascadeDistributionExponent(2.f);
				Sun->SetCascadeTransitionFraction(0.2f);
				Sun->SetShadowDistanceFadeoutFraction(0.2f); // no hard line where they end
			}
	}

	/** White and blue cost the most on this kind of screen, so the brightest parts of the world are a little calmer. Signs stay as they are. */
	static void Softer()
	{
		FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.Color.Max"), FString::SanitizeFloat(FPhoneHeat::White));
		if (ABuggyPawn* Mine = Car()) if (UCameraComponent* Lens = Mine->FindComponentByClass<UCameraComponent>())
		{
			Lens->PostProcessSettings.bOverride_ColorGainHighlights = FPhoneHeat::Blue < 1.f;
			Lens->PostProcessSettings.ColorGainHighlights = FVector4(1.f, 1.f, FPhoneHeat::Blue, 1.f);
		}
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

	static bool Look(float)
	{
		// Unreal hands over how long the last picture took, not how long ago it called here. Time in the background doesn't count.
		static double Last = FPlatformTime::Seconds();
		const double Now = FPlatformTime::Seconds();
		const float Dt = FMath::Clamp(float(Now - Last), 0.f, 1.f);
		Last = Now;
		using P = FPhoneHeat;
		CalmDown();
		Rest(Dt);
		const int32 To = Wanted();
		// Easier at once. Richer only after it has stayed cooler for a while, one step at a time, or it would go back and forth.
		if (To >= Step) { Step = To; CoolerFor = 0.f; }
		else if ((CoolerFor += Dt) >= P::Patience) { --Step; CoolerFor = 0.f; }
		const P::FStep& S = P::Steps[Step];
		// A little less after some minutes without a rest, while the phone still says it's cool: a hot chip needs more power for the same work.
		const bool bEarly = Drove >= P::EarlyAfter && Step < 2;
		const float Size = bEarly ? FMath::Max(S.Dots - P::EarlyDots, P::Steps[2].Dots) : S.Dots;
		FViewCull::MaxGlobalPuffs = bEarly ? S.Specks * 2 / 3 : S.Specks;
		SunShadows(S.Shadows);
		FPhoneDetail::Update(Car());
		bIdle = Idles();
		// Decided for everybody: Best picture always makes 60 and Cool always 40. Balanced makes 60 until the phone is warm.
		// With Low Power Mode the screen itself only makes 60, and 40 would stutter there.
		const int32 Moving = Want == P::EWant::Best ? 60 : Saves() ? 30 : S.Pictures;
		SetPictures(bIdle ? FMath::Min(P::IdlePictures, Moving) : Moving);
		// Smooth clouds in place of dotted ones, for 0.17 W more. A hot phone does without.
		const bool bSmoothNow = !bHeld && P::bSmoothClouds && Want == P::EWant::Best && Counts() < 2;
		if (bSmoothNow != bSmooth)
		{
			bSmooth = bSmoothNow;
			if (bSmooth) FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.Mobile.AntiAliasing"), TEXT("2"));
			else FSharedSettings::Drop(FSharedSettings::EOwner::Phone, TEXT("r.Mobile.AntiAliasing"));
		}
		if (bHeld) return true; // -PhoneHold, for measuring: size and smoothing stay as they were set by hand
		// The size glides. While a page covers the world nobody sees it, so it jumps there.
		SinceDots += Dt;
		if (Dots <= 0.f || (Dots != Size && (SinceDots >= 1.5f || bIdle)))
		{
			Dots = Dots <= 0.f || bIdle ? Size : FMath::FInterpConstantTo(Dots, Size, 1.f, 2.5f);
			SinceDots = 0.f;
			FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.ScreenPercentage"), FString::SanitizeFloat(Dots));
		}
		Softer();
		static int32 Told = -1;
		const int32 Tell = Step * 1000 + Pictures + (bEarly ? 100000 : 0) + (bTries ? 200000 : 0);
		if (Told != Tell)
		{
			Told = Tell;
			UE_LOG(LogTemp, Display, TEXT("PhoneHeat: %s, at most %d surfers, smoothing %s"), *P::Summary(), S.Surfers, *IConsoleManager::Get().FindConsoleVariable(TEXT("r.Mobile.AntiAliasing"))->GetString());
		}
		return true;
	}

	static void Start()
	{
		if (!FPhoneHeat::On()) return;
		FParse::Value(FCommandLine::Get(), TEXT("PhoneWarm="), Given);
		bHeld = FParse::Param(FCommandLine::Get(), TEXT("PhoneHold"));
		FParse::Value(FCommandLine::Get(), TEXT("PhoneRest="), FPhoneHeat::RestFor);
		FParse::Value(FCommandLine::Get(), TEXT("PhoneEarly="), FPhoneHeat::EarlyAfter);
		if (FParse::Value(FCommandLine::Get(), TEXT("PhoneWant="), GivenWant)) Want = FPhoneHeat::EWant(FMath::Clamp(GivenWant, 0, 2));
		FPhoneLook::Surfers = 1.2f; FPhoneLook::Bosses = 1.f; FPhoneLook::Loot = 1.3f; FPhoneLook::Camera = 0.9f;
		USoftSpots::CrowdDark = 0.85f;
		USoftSpots::bCars = true; // the car is always in the middle of the picture, so it stands on the ground at every step
		FPlantDraw::bQuick = false; // the processor picks the plants in view, which takes a third fewer orders to draw: 650 in place of 1,015 in a full wave
		FPhoneDetail::Start();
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
		P.Number(TEXT("Rest after which it tries 60 again, though iOS still says warm"), TEXT("s"), "HeatRest", 30, 0, 1200, 0, [] { return H::RestFor; }, [](double V) { H::RestFor = float(V); });
		P.Number(TEXT("Driving after which it gets a little lighter, though the phone is cool"), TEXT("s"), "HeatEarly", 30, 0, 1800, 0, [] { return H::EarlyAfter; }, [](double V) { H::EarlyAfter = float(V); });
		P.Number(TEXT("How much smaller the picture gets then"), TEXT("%"), "HeatEarlyDots", 2.5, 0, 20, 1, [] { return H::EarlyDots; }, [](double V) { H::EarlyDots = float(V); });
		P.Number(TEXT("How bright white gets"), TEXT("%"), "PhoneWhite", 1, 70, 100, 0, [] { return H::White * 100.0; }, [](double V) { H::White = float(V / 100.0); });
		P.Number(TEXT("How strong bright blue gets"), TEXT("%"), "PhoneBlue", 1, 70, 100, 0, [] { return H::Blue * 100.0; }, [](double V) { H::Blue = float(V / 100.0); });
		P.Number(TEXT("Pictures a second in menus and while building"), TEXT(""), "HeatIdle", 10, 20, 60, 0, [] { return H::IdlePictures; }, [](double V) { H::IdlePictures = FMath::RoundToInt(V); });
		P.Switch(TEXT("Best picture has smooth clouds in place of dotted ones"), "HeatSmooth", [] { return H::bSmoothClouds; }, [](bool b) { H::bSmoothClouds = b; });
		static const TCHAR* const Short[H::Num] = { TEXT("Best"), TEXT("Balanced"), TEXT("Warm"), TEXT("Hot") };
		for (int32 i = 0; i < H::Num; ++i)
		{
			H::FStep* S = &H::Steps[i];
			P.Number(*FString::Printf(TEXT("%s: size of the picture"), S->Name), TEXT("%"), FName(*FString::Printf(TEXT("Heat%sDots"), Short[i])), 2.5, 30, 100, 1, [S] { return S->Dots; }, [S](double V) { S->Dots = float(V); });
			P.Number(*FString::Printf(TEXT("%s: most specks of foam and dust"), S->Name), TEXT(""), FName(*FString::Printf(TEXT("Heat%sSpecks"), Short[i])), 30, 30, 600, 0, [S] { return S->Specks; }, [S](double V) { S->Specks = FMath::RoundToInt(V); });
			P.Number(*FString::Printf(TEXT("%s: how far real shadows reach"), S->Name), TEXT("m"), FName(*FString::Printf(TEXT("Heat%sShadows"), Short[i])), 10, 0, 200, 0, [S] { return S->Shadows; }, [S](double V) { S->Shadows = float(V); });
			P.Number(*FString::Printf(TEXT("%s: most surfers"), S->Name), TEXT(""), FName(*FString::Printf(TEXT("Heat%sSurfers"), Short[i])), 50, 100, 600, 0, [S] { return S->Surfers; }, [S](double V) { S->Surfers = FMath::RoundToInt(V); });
		}
		const auto Share = [&P](const TCHAR* Text, FName Key, float& Value, double Low, double High) { P.Number(Text, TEXT("%"), Key, 5, Low, High, 0, [&Value] { return Value * 100.0; }, [&Value](double V) { Value = float(V / 100.0); }); };
		Share(TEXT("Weapons may cover this much, compared with the PC"), "PhoneCalm", H::Calm, 30, 100);
		P.Switch(TEXT("Models and textures keep their details while boosting"), "PhoneKeepDetail", [] { return FPhoneDetail::bKeep; }, [](bool b) { FPhoneDetail::bKeep = b; });
		Share(TEXT("Streaks at the edges while boosting, compared with the PC"), "PhoneLines", FPhoneDetail::Lines, 0, 150);
		P.Switch(TEXT("One soft spot under the car and each rival when there are no real shadows"), "PhoneCarSpots", [] { return USoftSpots::bCars; }, [](bool b) { USoftSpots::bCars = b; });
		Share(TEXT("How dark the spot right under them is"), "PhoneCarUnder", USoftSpots::Under, 0, 90);
		Share(TEXT("How dark the spots under surfers far away are"), "PhoneCrowdSpots", USoftSpots::CrowdDark, 0, 100);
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
	return FString::Printf(TEXT("Your phone is %s%s. Right now that means %d pictures a second while you drive."), Names[Warm()], Saves() ? TEXT(" and saves power") : TEXT(""), Want == FPhoneHeat::EWant::Best ? 60 : Saves() ? 30 : Steps[Step].Pictures);
}

FString FPhoneHeat::Summary()
{
	using namespace PhoneHeatLocal;
	static const TCHAR* const Names[] = { TEXT("cool"), TEXT("warm"), TEXT("hot") };
	return FString::Printf(TEXT("%s: phone %s%s, picture %.1f %%, %d a second%s"), Steps[Step].Name, Names[Warm()], Saves() ? TEXT(", saves power") : TEXT(""), Dots, Pictures, bIdle ? TEXT(" (nothing moves)") : bTries ? TEXT(" (tries it after a rest)") : Drove >= EarlyAfter ? TEXT(" (a little less after long driving)") : TEXT(""));
}
