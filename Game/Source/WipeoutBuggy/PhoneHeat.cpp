#include "PhoneHeat.h"
#include "PhoneQuickStart.h"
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
#include "LensClear.h"
#include "LensRoom.h"
#include "Phone.h"
#include "PhoneDetail.h"
#include "PhonePicture.h"
#include "PhoneScreen.h"
#include "PlantDraw.h"
#include "PuffField.h"
#include "RoundGame.h"
#include "SeeCar.h"
#include "SharedSettings.h"
#include "SoftSpots.h"
#include "SpeedSwitches.h"
#include "TowerShadows.h"
#include "TuneMenu.h"
#include "ViewCull.h"
#include "WeaponCalm.h"
#include "WeaponStage.h"
#include "WildMoving.h"
#include "WorldOff.h"

// Measured on a Mac with an M3, about as many dots as an iPhone, full wave, graphics only: 60 pictures a second 1.6 W and 30 only 0.8 W, but 70 to 55 % of the size just 0.15 W less.
FPhoneHeat::FStep FPhoneHeat::Steps[Num] = {
	{ TEXT("Best picture"), 100.f, 420, 600, 110.f }, // what the player picked counts here, see PhonePicture.h. The others are the most it may be on a warmer phone
	{ TEXT("Balanced"), 75.f, 420, 400, 90.f },
	{ TEXT("Warm"), 70.f, 150, 300, 60.f },
	{ TEXT("Hot"), 62.5f, 90, 250, 30.f },
	{ TEXT("Hot, and still 60"), 55.f, 60, 200, 30.f }, // whoever wants 60 on a hot phone gets it from a simpler picture
	{ TEXT("Critical"), 45.f, 30, 200, 0.f } }; // the simplest there is. Not fewer surfers than on a hot phone, or the round would get easier

namespace PhoneHeatLocal
{
	static FPhoneHeat::EWant Want = FPhoneHeat::EWant::Balanced;
	static int32 Step = 1, Pictures = 0;
	static float Dots = 0.f, SinceDots = 0.f, CoolerFor = 0.f;
	static bool bIdle = false, bSmooth = false;
	/** From the command line. Below 0 the phone itself says it. */
	static int32 Given = -1, GivenWant = -1, GivenPace = -1;
	static FPhoneHeat::EPace Pace = FPhoneHeat::EPace::Always60;
	/** How warm the phone counts for the pace. Up at once, and down one step after a cooler while. */
	static int32 Heated = 0;
	static float HeatedCooler = 0.f;
	/** Seconds at each heat since the start, and how long it has been critical without a break. */
	static float SpentAt[4] = {}, CriticalFor = 0.f;
	static bool bLast = false;
	static double BusyUntil = 0.;
	static const TCHAR* Because = TEXT("");
	static bool bHeld = false;
	static int32 LastWildDouble = -1;

	static void ApplyBetween(bool bForce = false)
	{
		static IConsoleVariable* Double = nullptr;
		static IConsoleVariable* Rests = nullptr;
		static IConsoleVariable* Check = nullptr;
		if (!Double) Double = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.Double"));
		if (!Rests) Rests = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.DoubleRest"));
		if (!Check) Check = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Wild.Check"));
		const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
		const UWorld* World = View ? View->GetWorld() : nullptr;
		const bool bWorldPaused = World && World->IsPaused();
		const bool bTesting = Check && Check->GetInt() > 0;
		const bool bWorldOff = FWorldOff::Is();
		const int32 WantDouble = (Pictures == 120 && FPhoneHeat::bBetween120 && !bIdle && !bWorldPaused && !bWorldOff && !bTesting && FPhoneScreen::MayMakeUp()) ? 1 : 0;
		if (Double && (bForce || WantDouble != LastWildDouble))
		{
			LastWildDouble = WantDouble;
			Double->Set(WantDouble, ECVF_SetByCode);
		}
		if (Rests)
		{
			const int32 WantRest = (bIdle || bWorldPaused || bWorldOff || Pictures <= 60) ? 1 : 0;
			if (Rests->GetInt() != WantRest) Rests->Set(WantRest, ECVF_SetByCode);
		}
		if (!WantDouble && !bTesting && FWildMoving::bOn) FWildMoving::Reset();
	}

	/** Seconds of rest and of driving. Each runs down again while the other one runs. */
	static float Rested = 0.f, Drove = 0.f, SlowFor = 0.f;
	/** After a long rest the chip is cool again, but iOS still says warm for up to twenty minutes more. Then 60 gets a try. */
	static bool bTries = false;
	static uint64 LastFrame = 0;

	static bool Saves() { return Phone::LowPower(); }
	static bool FreshRace() { return FPhoneDetail::bRaceFresh && FPhoneDetail::bRaces; }

	/** Warm as far as the picture is concerned. */
	static int32 Counts() { const int32 Said = FPhoneHeat::Warm(); return bTries && Said == 1 ? 0 : Said; }

	static void Rest(float Dt)
	{
		using P = FPhoneHeat;
		Rested = bIdle ? FMath::Min(Rested + Dt, P::RestFor) : FMath::Max(Rested - Dt, 0.f);
		Drove = bIdle ? FMath::Max(Drove - Dt, 0.f) : FMath::Min(Drove + Dt, P::EarlyAfter + 60.f);
		SpentAt[P::Warm()] += Dt;
		CriticalFor = P::Warm() == 3 ? CriticalFor + Dt : 0.f;
		const float Rate = float(GFrameCounter - LastFrame) / FMath::Max(Dt, 0.01f);
		LastFrame = GFrameCounter;
		// Falling well short of its 60 for some seconds is the first sign, long before iOS says anything.
		SlowFor = !bIdle && Pictures >= 60 && Rate < 50.f ? SlowFor + Dt : 0.f;
		if (!bTries && P::Warm() == 1 && Rested >= P::RestFor) { bTries = true; Step = FMath::Max(Step - 1, 0); }
		else if (bTries && (P::Warm() != 1 || SlowFor > 5.f)) { bTries = false; Rested = 0.f; }
	}

	/** What the player chose is where it starts, and the warmth only makes it easier. */
	static int32 Wanted()
	{
		const int32 From = Want == FPhoneHeat::EWant::Best ? 0 : Want == FPhoneHeat::EWant::Balanced ? 1 : 2;
		const int32 Warm = Counts() == 1 && FreshRace() ? 0 : Counts();
		if (Warm == 3) return FPhoneHeat::Num - 1;
		return FMath::Max3(From, Warm == 2 ? (Pace == FPhoneHeat::EPace::Always60 || Pace == FPhoneHeat::EPace::Always120 ? 4 : 3) : Warm == 1 ? (From == 0 ? 1 : 2) : 0, Saves() ? 2 : 0);
	}

	/** A page is open and the world waits behind it. Building isn't that: there the camera moves. Neither are an open chest and the countdown. */
	static bool Idles()
	{
		const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
		UWorld* World = View ? View->GetWorld() : nullptr;
		if (!World) return false;
		const TActorIterator<ARoundGame> Round(World);
		// Keep full frame pace during the short world-settle reveal so Settle finishes quickly at 60 fps instead of 30 fps.
		if (FPhoneQuickStart::FastSettle() && Round && Round->bSettling && !View->bDisableWorldRendering) return false;
		// Chest cards stay smooth at 60 fps even while FWorldOff stops drawing the 3D world behind them.
		if (Round && !Round->IsPaused() && (Round->IsBuilding() || Round->IsPicking() || Round->CountDown() > 0.f)) return false;
		if (View->bDisableWorldRendering) return true;
		return World->IsPaused() || (Round && Round->IsPaused());
	}

	/** Building, chest picking, and the unpause countdown keep the world paused while UI or the build camera still move. */
	static bool CalmPause()
	{
		const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
		UWorld* World = View ? View->GetWorld() : nullptr;
		if (!World) return false;
		const TActorIterator<ARoundGame> Round(World);
		if (!Round || Round->IsPaused()) return false;
		if (Round->IsPicking()) return true;
		if (View->bDisableWorldRendering) return false;
		return Round->IsBuilding() || Round->CountDown() > 0.f;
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

	/** Whether even the simplest picture wasn't enough. Once it is so, it stays until the phone has been cooler for a while. */
	static void LastResort()
	{
		using P = FPhoneHeat;
		bLast = P::bLastResort && Heated == 3 && (bLast || CriticalFor > P::CriticalMost || (CriticalFor > 0.f && SlowFor > P::SlowMost));
	}

	/** How many pictures a second, and why. */
	static void Repace()
	{
		using P = FPhoneHeat;
		int32 To = 60;
		if (Pace == P::EPace::Always60) Because = TEXT("because you chose it");
		else if (Pace == P::EPace::Always120)
		{
			// The screen itself stops at 60 when the phone saves power, and a hot one would only get hotter and then stutter.
			if (P::MostFrames() < 120) Because = TEXT("this screen can't show more");
			else if (Saves()) Because = TEXT("the phone saves power, so no 120");
			else if (Heated >= 2) Because = TEXT("the phone is hot, so no 120");
			else { To = 120; Because = TEXT("because you chose it"); }
		}
		else if (Pace == P::EPace::Always30) { To = 30; Because = TEXT("because you chose it"); }
		// With Low Power Mode the screen itself only makes 60, and 40 would stutter there.
		else if (Saves()) { To = 30; Because = TEXT("the phone saves power"); }
		else if (Heated >= 2) { To = 30; Because = TEXT("the phone is hot"); }
		else if (Heated == 1) { To = 40; Because = TEXT("the phone is warm"); }
		else Because = bTries ? TEXT("the phone had a rest") : TEXT("the phone is cool");
		// 40 only runs evenly on a screen that makes 120.
		if (const int32 Least = Saves() || P::MostFrames() < 120 ? 30 : 40; bLast && To > Least) { To = Least; Because = TEXT("the phone is far too hot, until it has cooled down"); }
		const int32 RestRate = FWorldOff::Pictures();
		const int32 IdleRate = RestRate > 0 ? FMath::Min(P::IdlePictures, RestRate) : P::IdlePictures;
		if (bIdle && FPlatformTime::Seconds() > BusyUntil && IdleRate < To) { To = IdleRate; Because = TEXT("a menu is open and nothing moves"); }
		else if (!bIdle && To > 60 && P::bBetween120 && CalmPause()) { To = 60; Because = TEXT("the world is paused"); }
		// The screen or the phone may not manage it. Then all 60 are really drawn, and never 30 drawn and 30 made up.
		if (To > 60) if (const int32 Gets = FPhoneScreen::Allow(To); Gets < To) { To = Gets; Because = FPhoneScreen::Why(); }
		SetPictures(To);
		ApplyBetween();
	}

	static ABuggyPawn* Car()
	{
		const UGameViewportClient* View = GEngine ? GEngine->GameViewport : nullptr;
		UWorld* World = View ? View->GetWorld() : nullptr;
		const APlayerController* Who = World ? World->GetFirstPlayerController() : nullptr;
		return Who ? Cast<ABuggyPawn>(Who->GetPawn()) : nullptr;
	}

	/** In a race: how far they reach, how much of that gets the fine map, and how far they may be moved (Unreal's own is 10). */
	static float RaceReach = 80.f, RaceFine = 16.f, RaceBias = 5.f;

	/** The maps' suns are made for the PC's virtual shadow maps and have no reach of their own for a phone's kind of shadow, so without this nothing throws one. */
	static void SunShadows(float Metres)
	{
		// The coarser a shadow map, the further Unreal moves the shadow away from what throws it. In the wide view of a boost that was half a metre, more than there is under the car, so its shadow went away.
		const bool bRace = FPhoneDetail::bRaces && Metres > 0.f;
		if (bRace) { Metres = FMath::Min(Metres, RaceReach); FSharedSettings::Want(FSharedSettings::EOwner::Phone, TEXT("r.Shadow.CSMDepthBias"), FString::SanitizeFloat(RaceBias)); }
		else FSharedSettings::Drop(FSharedSettings::EOwner::Phone, TEXT("r.Shadow.CSMDepthBias"));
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
				// A fine one around the car and a wider one behind it. Warm phones get by with one, but not in a race: a boost opens the view so wide that one map for all of it has no room left for the car.
				Sun->SetDynamicShadowCascades(bRace || Metres > 70.f ? 2 : 1);
				Sun->SetCascadeDistributionExponent(bRace ? FMath::Max(Metres / RaceFine - 1.f, 1.f) : 2.f);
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

	/** -PhoneTell: every five seconds all that decides how rich the picture is, to compare a race with a round. */
	static void TellAll(float Dt, bool bEarly)
	{
		static const bool bTells = FParse::Param(FCommandLine::Get(), TEXT("PhoneTell"));
		static float Since = 0.f;
		if (!bTells || (Since += Dt) < 5.f) return;
		Since = 0.f;
		const auto Is = [](const TCHAR* Name) { const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name); return V ? V->GetString() : FString(TEXT("-")); };
		const UWorld* World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
		FString Picks;
		for (const TCHAR* Key : { TEXT("sharp"), TEXT("far"), TEXT("plants"), TEXT("shadows"), TEXT("effects"), TEXT("crowd"), TEXT("blur"), TEXT("boost") }) Picks += FString::Printf(TEXT(" %s %d"), Key, FPhonePicture::Get(FName(*(FString(TEXT("pic_")) + Key))));
		const ABuggyPawn* Mine = Car();
		UE_LOG(LogTemp, Display, TEXT("PhoneTell: %s %s idle %d step %d drove %.0f early %d size %s puffs %d |%s | aniso %s view %s lod %s boost %s full %s aa %s csm %s/%s plants %.2f/%.2f fov %.0f"),
			World ? *World->GetMapName() : TEXT("-"), FPhoneDetail::bRaces ? TEXT("race") : TEXT("round"), bIdle ? 1 : 0, Step, Drove, bEarly ? 1 : 0, *Is(TEXT("r.ScreenPercentage")), FViewCull::MaxGlobalPuffs, *Picks,
			*Is(TEXT("r.MaxAnisotropy")), *Is(TEXT("r.ViewDistanceScale")), *Is(TEXT("r.StaticMeshLODDistanceScale")), *Is(TEXT("r.Streaming.Boost")), *Is(TEXT("r.Streaming.FramesForFullUpdate")), *Is(TEXT("r.Mobile.AntiAliasing")),
			*Is(TEXT("r.Shadow.MaxCSMResolution")), *Is(TEXT("r.Shadow.CSMDepthBias")), FPlantDraw::Detail, FPlantDraw::Reach, Mine ? Mine->CameraFov() : 0.f);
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
		FPhoneDetail::Update(Car());
		const int32 To = Wanted();
		static bool bWasFresh = false;
		if (FreshRace() != bWasFresh) { bWasFresh = !bWasFresh; Step = To; CoolerFor = 0.f; Dots = 0.f; } // at once, under the loading picture
		// Easier at once. Richer only after it has stayed cooler for a while, one step at a time, or it would go back and forth.
		if (To >= Step) { Step = To; CoolerFor = 0.f; }
		else if ((CoolerFor += Dt) >= P::Patience) { --Step; CoolerFor = 0.f; }
		const P::FStep& S = P::Steps[Step];
		FPhonePicture::Warm(Step == P::Num - 1 ? 2 : Counts() > (FreshRace() ? 1 : 0) ? 1 : 0);
		// A little less after some minutes without a rest, while the phone still says it's cool: a hot chip needs more power for the same work.
		const bool bEarly = Drove >= P::EarlyAfter && Step < 2 && !FreshRace();
		const float Mine = FMath::Min(S.Dots, FPhonePicture::Dots());
		const float Size = bEarly ? FMath::Max(Mine - P::EarlyDots, FMath::Min(Mine, P::Steps[2].Dots)) : Mine;
		const int32 Specks = FMath::Min(S.Specks, FPhonePicture::Specks());
		FViewCull::MaxGlobalPuffs = bEarly ? Specks * 2 / 3 : Specks;
		SunShadows(FMath::Min(S.Shadows, FPhonePicture::Shadows()));
		bIdle = Idles();
		if (Counts() >= Heated) { Heated = Counts(); HeatedCooler = 0.f; }
		else if ((HeatedCooler += Dt) >= P::Patience) { --Heated; HeatedCooler = 0.f; }
		LastResort();
		FPhoneScreen::Look(Dt, Pictures, LastWildDouble == 1, !bIdle && !FWorldOff::Is());
		Repace();
		// Smooth clouds in place of dotted ones, for 0.17 W more. A hot phone does without. So does a race: it mixes several pictures, and at boost speed the road lost a quarter of its sharpness and the wheels fell apart into dots.
		const bool bSmoothNow = !bHeld && P::bSmoothClouds && FPhonePicture::Smooth() && Counts() < 2 && !(FPhoneDetail::bKeep && FPhoneDetail::bRaces);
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
		TellAll(Dt, bEarly);
		static int32 Told = -1;
		const int32 Tell = Step * 1000 + Pictures + (bEarly ? 100000 : 0) + (bTries ? 200000 : 0) + (Because == FPhoneScreen::Why() ? 400000 : 0);
		if (Told != Tell)
		{
			Told = Tell;
			const IConsoleVariable* const Smoothing = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Mobile.AntiAliasing"));
			UE_LOG(LogTemp, Display, TEXT("PhoneHeat: %s. %s. At most %d surfers. So far %s. Smoothing %s"), *P::Summary(), *P::Why(), P::Surfers(), *P::Spent(), Smoothing ? *Smoothing->GetString() : TEXT("-"));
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
		if (FParse::Value(FCommandLine::Get(), TEXT("PhonePace="), GivenPace)) Pace = FPhoneHeat::EPace(FMath::Clamp(GivenPace, 0, 3));
		if (FParse::Param(FCommandLine::Get(), TEXT("NoBetween120"))) FPhoneHeat::bBetween120 = false;
		Heated = Counts();
		FPhoneLook::Surfers = 1.2f; FPhoneLook::Bosses = 1.f; FPhoneLook::Loot = 1.3f; FPhoneLook::Camera = 0.9f; FPhoneLook::bSolidDust = FPhoneLook::bDotRings = true; FLensRoom::Most = 0.2f;
		USoftSpots::CrowdDark = 0.85f;
		FSeeCar::BossLens = 220.f;
		FLensClear::Near = 170.f;
		USoftSpots::bCars = true; // the car is always in the middle of the picture, so it stands on the ground at every step
		FPlantDraw::bQuick = false; // the processor picks the plants in view, which takes a third fewer orders to draw: 650 in place of 1,015 in a full wave
		FPhoneHeat::ApplyTowerShadowDefaultOnce();
		for (const TPair<FName, int32>& One : FPhonePicture::Preset(int32(Want))) FPhonePicture::Set(One.Key, One.Value);
		FPhoneDetail::Start();
		FPhonePicture::FromCommandLine();
		FPhonePicture::Apply();
		// The huge GO! filled Unreal's font pictures, and then it threw all of them away and read the fonts again, 35 ms in the very moment a race starts. A few MB more keep them.
		for (const TPair<const TCHAR*, const TCHAR*>& One : { TPair<const TCHAR*, const TCHAR*>(TEXT("Slate.MaxFontAtlasPagesBeforeFlush"), TEXT("4")), TPair<const TCHAR*, const TCHAR*>(TEXT("Slate.MaxFontNonAtlasTexturesBeforeFlush"), TEXT("8")), TPair<const TCHAR*, const TCHAR*>(TEXT("Slate.UnloadFreeTypeDataOnFlush"), TEXT("0")) })
			FSharedSettings::Want(FSharedSettings::EOwner::Phone, One.Key, One.Value);
		Step = Wanted();
		FTSTicker::GetCoreTicker().AddTicker(TEXT("PhoneHeat"), 0.25f, &Look);
	}
	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, [] { FCoreDelegates::GetOnPostEngineInit().AddStatic(&Start); });

	static FTunePageMaker Page(TEXT("Battery and heat"), 12, [](FTunePage& P, UTunePanel&)
	{
		using H = FPhoneHeat;
		P.Group = ETuneGroup::Picture;
		P.Action(TEXT("Right now"), [] {}, [] { return H::Summary(); }).OnlyShown();
		P.Action(TEXT("Frames per second right now, and why"), [] {}, [] { return H::Why(); }).OnlyShown();
		P.Action(TEXT("Minutes at each heat since the game started"), [] {}, [] { return H::Spent(); }).OnlyShown();
		P.Switch(TEXT("Critically hot, and the simplest picture isn't enough: 40 pictures a second"), "HeatLastResort", [] { return H::bLastResort; }, [](bool b) { H::bLastResort = b; });
		P.Number(TEXT("Cooler for this long before the picture gets richer"), TEXT("s"), "HeatPatience", 10, 0, 300, 0, [] { return H::Patience; }, [](double V) { H::Patience = float(V); });
		P.Number(TEXT("Rest after which it tries 60 again, though iOS still says warm"), TEXT("s"), "HeatRest", 30, 0, 1200, 0, [] { return H::RestFor; }, [](double V) { H::RestFor = float(V); });
		P.Number(TEXT("Driving after which it gets a little lighter, though the phone is cool"), TEXT("s"), "HeatEarly", 30, 0, 1800, 0, [] { return H::EarlyAfter; }, [](double V) { H::EarlyAfter = float(V); });
		P.Number(TEXT("How much smaller the picture gets then"), TEXT("%"), "HeatEarlyDots", 2.5, 0, 20, 1, [] { return H::EarlyDots; }, [](double V) { H::EarlyDots = float(V); });
		P.Number(TEXT("How bright white gets"), TEXT("%"), "PhoneWhite", 1, 70, 100, 0, [] { return H::White * 100.0; }, [](double V) { H::White = float(V / 100.0); });
		P.Number(TEXT("How strong bright blue gets"), TEXT("%"), "PhoneBlue", 1, 70, 100, 0, [] { return H::Blue * 100.0; }, [](double V) { H::Blue = float(V / 100.0); });
		P.Number(TEXT("Frames per second in menus while nothing moves"), TEXT(""), "HeatIdle", 10, 20, 60, 0, [] { return H::IdlePictures; }, [](double V) { H::IdlePictures = FMath::RoundToInt(V); });
		P.Switch(TEXT("Best picture smooths over several pictures: calmer edges, but softer and more power"), "HeatSmooth", [] { return H::bSmoothClouds; }, [](bool b) { H::bSmoothClouds = b; });
		static const TCHAR* const Short[H::Num] = { TEXT("Best"), TEXT("Balanced"), TEXT("Warm"), TEXT("Hot"), TEXT("Hot60"), TEXT("Critical") };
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
		struct FPick { const TCHAR* Text; FName Key; TArray<FString> Steps; };
		static const FPick Picks[] = {
			{ TEXT("Picture: sharpness"), "pic_sharp", { TEXT("Low"), TEXT("Medium"), TEXT("High"), TEXT("Full") } }, { TEXT("Picture: detail in the distance"), "pic_far", { TEXT("Near"), TEXT("Medium"), TEXT("Far"), TEXT("Very far") } },
			{ TEXT("Picture: plants"), "pic_plants", { TEXT("Few"), TEXT("Some"), TEXT("Many") } }, { TEXT("Picture: shadows"), "pic_shadows", { TEXT("Off"), TEXT("Near"), TEXT("Far") } },
			{ TEXT("Picture: foam and dust"), "pic_effects", { TEXT("Few"), TEXT("Normal"), TEXT("Many") } }, { TEXT("Picture: surfers at the same time"), "pic_crowd", { TEXT("Fewer"), TEXT("Normal"), TEXT("More") } } };
		for (const FPick& One : Picks) P.Choice(One.Text, FName(*(TEXT("Phone_") + One.Key.ToString())), [&One] { return One.Steps; }, [&One] { return FPhonePicture::Get(One.Key); }, [&One](int32 I) { FPhonePicture::Set(One.Key, I); });
		P.Switch(TEXT("Models and textures keep their details while boosting"), "PhoneKeepDetail", [] { return FPhoneDetail::bKeep; }, [](bool b) { FPhoneDetail::bKeep = b; });
		Share(TEXT("Streaks at the edges while boosting, compared with the PC"), "PhoneLines", FPhoneDetail::Lines, 0, 150);
		P.Switch(TEXT("In a race: neither driving before it nor a warm phone make the picture poorer"), "PhoneRaceFresh", [] { return FPhoneDetail::bRaceFresh; }, [](bool b) { FPhoneDetail::bRaceFresh = b; });
		P.Number(TEXT("In a race: how far real shadows reach"), TEXT("m"), "PhoneRaceReach", 10, 20, 150, 0, [] { return RaceReach; }, [](double V) { RaceReach = float(V); });
		P.Number(TEXT("In a race: how much of that gets the fine shadows"), TEXT("m"), "PhoneRaceFine", 2, 8, 60, 0, [] { return RaceFine; }, [](double V) { RaceFine = float(V); });
		P.Number(TEXT("In a race: how far shadows may be moved off their things"), TEXT(""), "PhoneRaceBias", 1, 0, 20, 0, [] { return RaceBias; }, [](double V) { RaceBias = float(V); });
		P.Switch(TEXT("One soft spot under the car and each rival when there are no real shadows"), "PhoneCarSpots", [] { return USoftSpots::bCars; }, [](bool b) { USoftSpots::bCars = b; });
		Share(TEXT("How dark the spot right under them is"), "PhoneCarUnder", USoftSpots::Under, 0, 90);
		Share(TEXT("How dark the spots under surfers far away are"), "PhoneCrowdSpots", USoftSpots::CrowdDark, 0, 100);
		Share(TEXT("Surfers look this big"), "PhoneSurfers", FPhoneLook::Surfers, 80, 160);
		Share(TEXT("Bosses look this big"), "PhoneBosses", FPhoneLook::Bosses, 80, 150);
		Share(TEXT("Chests and XP stars look this big"), "PhoneLoot", FPhoneLook::Loot, 80, 200);
		P.Switch(TEXT("Dust from the wheels is small crumbs, not soft balls"), "PhoneSolidDust", [] { return FPhoneLook::bSolidDust; }, [](bool b) { FPhoneLook::bSolidDust = b; });
		P.Number(TEXT("In races, flags and plants this near the lens aren't drawn"), TEXT("cm"), "PhoneLensClear", 10, 0, 300, 0, [] { return FLensClear::Near; }, [](double V) { FLensClear::Near = float(V); });
		P.Number(TEXT("A boss this near the lens isn't drawn"), TEXT("cm"), "PhoneBossLens", 20, 0, 600, 0, [] { return FSeeCar::BossLens; }, [](double V) { FSeeCar::BossLens = float(V); });
		Share(TEXT("One thing close to the camera takes at most this much of the picture. 0 is no limit"), "PhoneLensRoom", FLensRoom::Most, 0, 100);
		P.Switch(TEXT("How far towers and hits reach is a ring of dots on the ground, not a flat plate"), "PhoneDotRings", [] { return FPhoneLook::bDotRings; }, [](bool b) { FPhoneLook::bDotRings = b; });
		Share(TEXT("How far away the camera is"), "PhoneCamera", FPhoneLook::Camera, 60, 120);
	}, [](UWorld*) { return FPhoneHeat::On(); });
}

bool FPhoneHeat::On()
{
	if (Phone::Is()) return true;
	static const bool bTry = FParse::Param(FCommandLine::Get(), TEXT("PhoneHeat"));
	return bTry;
}

void FPhoneHeat::ApplyTowerShadowDefaultOnce()
{
	if (!On()) return;
	static bool bApplied = false;
	if (bApplied) return;
	bApplied = true;
	const int32 TowerVer = FParse::Param(FCommandLine::Get(), TEXT("NoPhoneTowerShadow")) ? 0 : 3;
	FTowerShadows::Version = TowerVer;
	if (IConsoleVariable* Var = IConsoleManager::Get().FindConsoleVariable(TEXT("wb.TowerShadowVersion"))) Var->Set(TowerVer, ECVF_SetByCode);
}

void FPhoneHeat::Choose(EWant To, bool bApplyPreset)
{
	using namespace PhoneHeatLocal;
	if (To == Want || GivenWant >= 0) return;
	Want = To;
	// Whoever changes single ones afterwards passes bApplyPreset=false so switching to "My own" doesn't double-apply Best first.
	if (bApplyPreset) for (const TPair<FName, int32>& One : FPhonePicture::Preset(int32(To))) FPhonePicture::Set(One.Key, One.Value);
	Step = Wanted(); // the player asked for it, so no waiting
	CoolerFor = 0.f;
}

void FPhoneHeat::SyncBetween()
{
	if (!On()) return;
	PhoneHeatLocal::bIdle = PhoneHeatLocal::Idles();
	PhoneHeatLocal::Repace();
	PhoneHeatLocal::ApplyBetween(true);
}

void FPhoneHeat::Choose(EPace To)
{
	using namespace PhoneHeatLocal;
	if (To == Pace || GivenPace >= 0) return;
	FPhoneScreen::TryAgain();
	Pace = To;
	Step = Wanted();
	CoolerFor = HeatedCooler = 0.f;
	Heated = Counts();
	if (On()) { bIdle = Idles(); Repace(); }
}

void FPhoneHeat::Busy(double Seconds)
{
	using namespace PhoneHeatLocal;
	const double Now = FPlatformTime::Seconds();
	const bool bSlept = Now > BusyUntil;
	BusyUntil = FMath::Max(BusyUntil, Now + Seconds);
	if (bSlept && On()) { bIdle = Idles(); Repace(); } // now, and not with the next look a quarter of a second later
}

void FPhoneHeat::Wake()
{
	using namespace PhoneHeatLocal;
	if (!On()) return;
	bIdle = Idles();
	Repace();
}

FString FPhoneHeat::Why() { return FString::Printf(TEXT("%d, %s"), PhoneHeatLocal::Pictures, PhoneHeatLocal::Because); }

bool FPhoneHeat::Wants120() { return PhoneHeatLocal::Pace == EPace::Always120; }

int32 FPhoneHeat::MostFrames()
{
#if PLATFORM_IOS
#if !UE_BUILD_SHIPPING
	// For the page's test on a Mac, whose screen only makes 60.
	static const int32 Given = [] { int32 N = 0; FParse::Value(FCommandLine::Get(), TEXT("PhoneMost="), N); return N; }();
	if (Given > 0) return Given;
#endif
	return Phone::MostFrames();
#else
	static const int32 Most = [] { int32 N = 120; FParse::Value(FCommandLine::Get(), TEXT("PhoneMost="), N); return N; }();
	return Most;
#endif
}

int32 FPhoneHeat::Now() { return PhoneHeatLocal::Step; }
int32 FPhoneHeat::Surfers() { return On() ? FMath::Min(Steps[PhoneHeatLocal::Step].Surfers, FPhonePicture::Surfers()) : MAX_int32; }

int32 FPhoneHeat::Warm()
{
	if (PhoneHeatLocal::Given >= 0) return FMath::Min(PhoneHeatLocal::Given, 3);
	return FMath::Min(int32(Phone::Heat()), 3);
}

FString FPhoneHeat::Words()
{
	using namespace PhoneHeatLocal;
	static const TCHAR* const Names[] = { TEXT("cool"), TEXT("warm"), TEXT("hot"), TEXT("very hot") };
	static const TCHAR* const Rich[Num] = { TEXT("as rich as it gets"), TEXT("nearly as rich as it gets"), TEXT("a little simpler"), TEXT("simpler"), TEXT("much simpler"), TEXT("as simple as it gets, until it has cooled down") };
	return FString::Printf(TEXT("How rich the picture is. Your phone is %s%s, so right now it's %s."), Names[Warm()], Saves() ? TEXT(" and saves power") : TEXT(""), Rich[Step]);
}

FString FPhoneHeat::Spent()
{
	const float* const S = PhoneHeatLocal::SpentAt;
	return FString::Printf(TEXT("cool %.1f, warm %.1f, hot %.1f, critical %.1f min"), S[0] / 60.f, S[1] / 60.f, S[2] / 60.f, S[3] / 60.f);
}

void FPhoneHeat::LookNow() { PhoneHeatLocal::Look(0.f); }

FString FPhoneHeat::Summary()
{
	using namespace PhoneHeatLocal;
	static const TCHAR* const Names[] = { TEXT("cool"), TEXT("warm"), TEXT("hot"), TEXT("critical") };
	return FString::Printf(TEXT("%s: phone %s%s, picture %.1f %%, %d a second%s"), Steps[Step].Name, Names[Warm()], Saves() ? TEXT(", saves power") : TEXT(""), Dots, Pictures, bTries ? TEXT(" (tries it after a rest)") : Drove >= EarlyAfter && Step < 2 && !FreshRace() ? TEXT(" (a little less after long driving)") : TEXT(""));
}
