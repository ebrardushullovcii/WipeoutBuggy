#include "FingerSettingsTest.h"
#include "Containers/Ticker.h"
#include "Engine/GameInstance.h"
#include "Fingers.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "HAL/IConsoleManager.h"
#include "MenuScreens.h"
#include "Misc/Paths.h"
#include "PhoneDetail.h"
#include "PhoneHeat.h"
#include "PhonePicture.h"
#include "PlantDraw.h"
#include "Profile.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceScreens.h"
#include "RaceTrack.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TouchControls.h"
#include "UnrealClient.h"

namespace
{
	/** What the settings ask for, and what the game really does with it. */
	TMap<FString, FString> Really()
	{
		TMap<FString, FString> Out;
		FGameSettings& S = FGameSettings::Get();
		for (const FSettingPage& P : S.Pages()) for (const FSettingRow& R : P.Rows) Out.Add(TEXT("setting ") + R.Key.ToString(), FString::FromInt(S.Num(R.Key)));
		for (const FSettingPage& P : S.Pages()) for (const FSettingRow& R : P.Rows) if (FGameSettings::IsPhonePicture(R.Key)) Out.Add(TEXT("picture ") + R.Key.ToString(), FString::FromInt(FPhonePicture::Get(R.Key)));
		for (const TCHAR* Name : { TEXT("r.MaxAnisotropy"), TEXT("r.ScreenPercentage"), TEXT("r.ViewDistanceScale"), TEXT("r.StaticMeshLODDistanceScale"), TEXT("r.SkeletalMeshLODRadiusScale"), TEXT("wb.CrowdLodScale"), TEXT("wb.MergedLodScale"), TEXT("wb.TowerSkinLodScale"), TEXT("r.EmitterSpawnRateScale"), TEXT("t.MaxFPS") })
			if (const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name)) Out.Add(Name, FString::SanitizeFloat(V->GetFloat()));
		Out.Add(TEXT("plants detail"), FString::SanitizeFloat(FPlantDraw::Detail));
		Out.Add(TEXT("plants reach"), FString::SanitizeFloat(FPlantDraw::Reach));
		Out.Add(TEXT("speed lines"), FString::SanitizeFloat(FPhoneDetail::Lines));
		Out.Add(TEXT("details while boosting"), FPhoneDetail::bKeep ? TEXT("1") : TEXT("0"));
		Out.Add(TEXT("specks"), FString::FromInt(FPhonePicture::Specks()));
		Out.Add(TEXT("surfers"), FString::FromInt(FPhonePicture::Surfers()));
		Out.Add(TEXT("shadows"), FString::SanitizeFloat(FPhonePicture::Shadows()));
		Out.Add(TEXT("pace"), FPhoneHeat::Why());
		return Out;
	}
}

/** One of them, outside of any level, because it goes through three. */
class FFingerTrip : public TSharedFromThis<FFingerTrip>
{
public:
	/** Do comes again and again until it says true, each time after every finger has been lifted. */
	struct FStep { FString Name; float Wait = .3f; TFunction<bool()> Do; TFunction<bool()> Check; bool bShot = false; };
	TArray<FStep> Steps;
	TWeakObjectPtr<UGameInstance> Game;
	TArray<TPair<ETouchType::Type, FVector2f>> Touches;
	TMap<FString, FString> Round, Race;
	int32 At = 0, Tries = 0, Wrong = 0, Right = 0;
	float Wait = 6.f;
	double Began = 0.;
	bool bDid = false, bShotAsked = false;

	UWorld* World() const { return Game.IsValid() ? Game->GetWorld() : nullptr; }
	APlayerController* Who() const { return World() ? World()->GetFirstPlayerController() : nullptr; }
	ARaceController* Racer() const { return Cast<ARaceController>(Who()); }
	ARoundController* Rounder() const { return Cast<ARoundController>(Who()); }

	void Say(bool bOk, const FString& What) { ++(bOk ? Right : Wrong); UE_LOG(LogTemp, Display, TEXT("FingerTrip: %s %s"), bOk ? TEXT("ok   ") : TEXT("WRONG"), *What); }
	void Compare(const TMap<FString, FString>& A, const TMap<FString, FString>& B, const TCHAR* What)
	{
		int32 Same = 0;
		for (const TPair<FString, FString>& One : A)
			if (const FString* Other = B.Find(One.Key); Other && *Other == One.Value) ++Same;
			else Say(false, FString::Printf(TEXT("%s: %s was %s and is %s"), What, *One.Key, *One.Value, Other ? **Other : TEXT("gone")));
		Say(Same == A.Num() && Same > 40, FString::Printf(TEXT("%s: %d of %d values are the same"), What, Same, A.Num()));
	}

	// Everything private of the screens goes through here.
	FVector2f PixelsOf(FName Id) const;
	FFingerSettings* Pages() const;
	FVector2f ToPixels(FVector2f Sheet) const;
	bool IsThere(FName Id) const { return PixelsOf(Id).X >= 0.f; }

	void Tap(FVector2f P) { Touches.Add({ ETouchType::Began, P }); Touches.Add({ ETouchType::Stationary, P }); Touches.Add({ ETouchType::Ended, P }); }
	void Drag(FVector2f A, FVector2f B, int32 Pictures = 8)
	{
		Touches.Add({ ETouchType::Began, A });
		for (int32 i = 1; i <= Pictures; ++i) Touches.Add({ ETouchType::Moved, FMath::Lerp(A, B, float(i) / Pictures) });
		Touches.Add({ ETouchType::Ended, B });
	}
	/** Scrolls with the finger until it is there, and then taps it. */
	bool Find(FName Id, bool bTap = true);

	void Step(FString Name, float For, TFunction<bool()> Do, TFunction<bool()> Check = nullptr, bool bShot = false) { Steps.Add({ MoveTemp(Name), For, MoveTemp(Do), MoveTemp(Check), bShot }); }
	void TapOn(FString Name, FName Id, TFunction<bool()> Check = nullptr, bool bShot = true, float Wait2 = .7f) { Step(MoveTemp(Name), Wait2, [this, Id] { return Find(Id); }, MoveTemp(Check), bShot); }
	void Fill();
	/** Scrolls up and down from many places on the page that is open. Nothing may change, and no other page may open. */
	void Scrolls(const FString& Name);
	void Picks(const TCHAR* Where, TArray<TPair<FName, int32>> What);
	bool Tick(float Dt);
};

FFingerSettings* FFingerTrip::Pages() const
{
	return FFingerSettingsTest::Pages(Who());
}

FVector2f FFingerTrip::PixelsOf(FName Id) const { return FFingerSettingsTest::PixelsOf(Who(), Id); }
FVector2f FFingerTrip::ToPixels(FVector2f Sheet) const { return FFingerSettingsTest::ToPixels(Who(), Sheet); }

bool FFingerTrip::Find(FName Id, bool bTap)
{
	FFingerSettings* P = Pages();
	const FVector2f Pixels = PixelsOf(Id);
	float Y = 0.f, Low = 1e9f;
	if (P) FFingerSettingsTest::Where(*P, Id, Y, Low);
	if (!P || (Pixels.X >= 0.f && (Y < 116.f ? Id.ToString().StartsWith(TEXT("Page")) || Id == "Leave" : Y > 150.f && Y < Low - 30.f) ) || FFingerSettingsTest::Covered(*P))
	{
		if (Pixels.X < 0.f) return false;
		if (bTap) Tap(Pixels);
		return true;
	}
	// Up first, and down again when the end is reached.
	const bool bDown = Pixels.X >= 0.f ? Y <= 150.f : Tries > 18;
	Drag(ToPixels({ 120.f, bDown ? 300.f : 620.f }), ToPixels({ 120.f, bDown ? 560.f : 360.f }), 6);
	return false;
}

void FFingerTrip::Scrolls(const FString& Name)
{
	const TSharedRef<TMap<FString, FString>> Was = MakeShared<TMap<FString, FString>>();
	const TSharedRef<int32> Tab = MakeShared<int32>(0);
	const TSharedRef<float> Most = MakeShared<float>(0.f);
	Step(Name + TEXT("_scrolls"), .15f, [this, Was, Tab, Most]
	{
		FFingerSettings* P = Pages();
		if (!P) return false;
		if (Tries == 1) { for (const TPair<FString, FString>& One : Really()) if (One.Key.StartsWith(TEXT("setting"))) Was->Add(One.Key, One.Value); *Tab = FFingerSettingsTest::Tab(*P); }
		*Most = FMath::Max(*Most, FFingerSettingsTest::Scroll(*P));
		// From 28 places all over the page, a little sideways as thumbs do, up and down in turns.
		if (Tries > 28) return true;
		const int32 i = Tries - 1;
		const float X = 90.f + (i % 7) * 185.f, Y = 210.f + (i / 7) * 130.f, Way = i % 3 ? -260.f : 180.f;
		Drag(ToPixels({ X, Y }), ToPixels({ X + 40.f, Y + Way }), 7);
		return false;
	}, [this, Was, Tab, Most]
	{
		FFingerSettings* P = Pages();
		int32 Changed = 0;
		const TMap<FString, FString> Is = Really();
		for (const TPair<FString, FString>& One : *Was) if (Is.FindRef(One.Key) != One.Value) { ++Changed; UE_LOG(LogTemp, Display, TEXT("FingerTrip: scrolling changed %s from %s to %s"), *One.Key, *One.Value, *Is.FindRef(One.Key)); }
		UE_LOG(LogTemp, Display, TEXT("FingerTrip: scrolled up to %.0f, %d of %d settings changed"), *Most, Changed, Was->Num());
		return P && FFingerSettingsTest::Tab(*P) == *Tab && !FFingerSettingsTest::Covered(*P) && Was->Num() > 30 && Changed == 0;
	});
}

void FFingerTrip::Picks(const TCHAR* Where, TArray<TPair<FName, int32>> What)
{
	for (const TPair<FName, int32>& One : What)
		Step(FString::Printf(TEXT("%s_%s_%d"), Where, *One.Key.ToString(), One.Value), .4f, [this, One] { return Find(FName(*FString::Printf(TEXT("Seg_%s_%d"), *One.Key.ToString(), One.Value))); },
			[One] { return FGameSettings::Get().Num(One.Key) == One.Value && (!FGameSettings::IsPhonePicture(One.Key) || FPhonePicture::Get(One.Key) == One.Value); });
}

void FFingerTrip::Fill()
{
	const auto Menu = [this] { return Rounder() ? Rounder()->Menu() : nullptr; };
	const auto Is = [Menu](EMenu To) { return TFunction<bool()>([Menu, To] { return Menu() && Menu()->Current() == To; }); };
	const auto Nothing = [] { return true; };
	const auto Driving = [this, Menu] { return Menu() && !Menu()->IsOpen() && Rounder()->GetRound() && !Rounder()->GetRound()->IsPaused(); };
	const FName To = "Redwater", Race1 = FFingerSettingsTest::RaceTo(To);

	// ---- a round: My own picture, all of it with the finger
	Step(TEXT("start"), 6.f, [this] { Game->GetSubsystem<UProfile>()->WinMap("Coast", "Medium"); FFingerSettingsTest::StartRound(Who()); return true; }, Driving, true);
	Step(TEXT("round_pause"), 1.f, [Menu] { Menu()->PauseGame(); return true; }, Is(EMenu::Pause), true);
	TapOn(TEXT("round_picture"), "Picture", Is(EMenu::Settings));
	Scrolls(TEXT("round_picture"));
	Picks(TEXT("round"), { { "heat", 2 }, { "pace", 3 }, { "pic_sharp", 3 }, { "pic_far", 1 }, { "pic_plants", 0 }, { "pic_shadows", 1 }, { "pic_effects", 2 }, { "pic_crowd", 2 }, { "pic_blur", 2 }, { "pic_boost", 0 } });
	Step(TEXT("round_own"), .2f, Nothing, [] { return FGameSettings::Get().Num("heat") == 3; }, true);
	TapOn(TEXT("round_back"), "Leave", Is(EMenu::Pause), false);
	TapOn(TEXT("round_goes_on"), "Resume", nullptr, false, 9.f);
	Step(TEXT("round_really"), .2f, [this] { Round = Really(); return true; }, Driving);

	// ---- the menus' way into the race
	Step(TEXT("maps"), 1.5f, [this, Menu] { FFingerSettingsTest::LeaveRound(Who()); Menu()->Open(EMenu::Map); return true; }, Is(EMenu::Map), true);
	Step(TEXT("map_slides"), .8f, [this] { const FVector2f P = ToPixels({ 1300.f, 300.f }); Drag(P, P - FVector2f(700.f, 30.f)); return true; }, [this, Race1, Is] { return Is(EMenu::Map)() && !IsThere(FFingerSettingsTest::RaceSpot(Race1)); });
	Step(TEXT("map_slides_back"), .8f, [this] { const FVector2f P = ToPixels({ 200.f, 300.f }); Drag(P, P + FVector2f(900.f, 30.f)); return true; }, [this, Race1, Is] { return Is(EMenu::Map)() && IsThere(FFingerSettingsTest::RaceSpot(Race1)); });
	Step(TEXT("race_card"), 1.f, [this, To] { const FName Spot = FFingerSettingsTest::RaceSpot(FFingerSettingsTest::RaceTo(To)); if (!IsThere(Spot)) return false; Tap(PixelsOf(Spot)); return true; }, [this, Race1] { return FFingerSettingsTest::ShownRace(Who()) == Race1; }, true);
	// A finger that slides off a button or off a card doesn't press it.
	Step(TEXT("card_slides_off"), .6f, [this] { Drag(PixelsOf("Go"), PixelsOf("Go") - FVector2f(260.f, 120.f)); return true; }, Is(EMenu::Map));
	TapOn(TEXT("race_ride"), "Go", Is(EMenu::Ride));
	Step(TEXT("ride_slides_off"), .6f, [this] { Drag(PixelsOf("Go"), PixelsOf("Go") - FVector2f(260.f, 120.f)); return true; }, Is(EMenu::Ride));
	TapOn(TEXT("race_garage"), "Parts", Is(EMenu::Garage));
	TapOn(TEXT("race_garage_back"), "Go", Is(EMenu::Ride), false);
	TapOn(TEXT("race_starts"), "Go", nullptr, false, 14.f);
	Step(TEXT("race_runs"), 6.f, [this] { return Racer() != nullptr && Racer()->GetRace() != nullptr; }, [this] { return Racer() && Racer()->GetRace()->GetPhase() == ERacePhase::Race; }, true);
	Step(TEXT("same_in_race"), .2f, [this] { Race = Really(); return true; }, [this] { const int32 Was = Wrong; Compare(Round, Race, TEXT("from the round into the race")); return Wrong == Was; });

	// ---- the race's own pause and every page of its settings
	Step(TEXT("race_pause"), 1.f, [this] { Racer()->Stop(true); return true; }, [this] { return Racer()->IsStopped(); }, true);
	Step(TEXT("pause_slides_off"), .5f, [this] { Drag(PixelsOf("Settings"), PixelsOf("Settings") + FVector2f(0.f, 300.f)); return true; }, [this] { return Racer()->IsStopped() && !Pages(); });
	TapOn(TEXT("race_settings"), "Settings", [this] { return Pages() && FFingerSettingsTest::Tab(*Pages()) == 0; });
	const TCHAR* const Names[] = { TEXT("comfort"), TEXT("driving"), TEXT("touch"), TEXT("picture"), TEXT("sound") };
	for (int32 i = 0; i < 5; ++i)
	{
		TapOn(FString::Printf(TEXT("race_%s"), Names[i]), FName(*FString::Printf(TEXT("Page%d"), i)), [this, i] { const UGameViewportClient* V = World()->GetGameViewport(); return Pages() && FFingerSettingsTest::Tab(*Pages()) == i && V && V->bDisableWorldRendering == (i != 3); });
		Scrolls(FString::Printf(TEXT("race_%s"), Names[i]));
		Step(FString::Printf(TEXT("race_%s_down"), Names[i]), .5f, [this] { Drag(ToPixels({ 120.f, 700.f }), ToPixels({ 120.f, 180.f })); return Tries >= 6; }, nullptr, true);
	}
	// A list, a question, and a slider that goes sideways.
	TapOn(TEXT("driving_again"), "Page1", nullptr, false);
	TapOn(TEXT("race_list"), "Row_camback", [this] { return Pages() && FFingerSettingsTest::Covered(*Pages()); });
	TapOn(TEXT("race_list_pick"), "Opt_0", [this] { return Pages() && !FFingerSettingsTest::Covered(*Pages()) && FGameSettings::Get().Num("camback") == 5; });
	TapOn(TEXT("race_question"), "Reset", [this] { return Pages() && FFingerSettingsTest::Covered(*Pages()); });
	TapOn(TEXT("race_question_no"), "No", [this] { return Pages() && !FFingerSettingsTest::Covered(*Pages()) && FGameSettings::Get().Num("camback") == 5; });
	TapOn(TEXT("sound_again"), "Page4", nullptr, false);
	Step(TEXT("race_slider"), .5f, [this] { const FVector2f P = ToPixels(FFingerSettingsTest::SliderAt(*Pages(), "music", .7f)); Drag(P, ToPixels(FFingerSettingsTest::SliderAt(*Pages(), "music", .3f))); return true; }, [] { return FGameSettings::Get().Num("music") == 30; }, true);
	// Move a button, as in a round.
	TapOn(TEXT("touch_again"), "Page2", nullptr, false);
	TapOn(TEXT("race_moves"), "MoveButtons", [this] { return Racer()->Thumbs() && Racer()->Thumbs()->IsArranging(); });
	Step(TEXT("race_moved"), .5f, [this]
	{
		int32 X = 0, Y = 0; Racer()->GetViewportSize(X, Y);
		const FVector2f Boost(X - 24.f * Y / 1080.f - 122.f * Y / 1080.f, Y - 24.f * Y / 1080.f - 120.f * Y / 1080.f);
		Drag(Boost, Boost - FVector2f(120.f, 60.f));
		return true;
	}, [this] { int32 Moved = 0; for (int32 i = 0; i < Fingers::Movable; ++i) for (int32 Axis = 0; Axis < 2; ++Axis) Moved += FGameSettings::Get().Num(Fingers::PlaceKey(i, Axis)) != 0; return Moved > 0; }, true);
	Step(TEXT("race_moves_done"), .5f, [this] { int32 X = 0, Y = 0; Racer()->GetViewportSize(X, Y); Tap(FVector2f(X * .5f + 170.f * Y / 1080.f, Y * .5f)); return true; }, [this] { return !Racer()->Thumbs()->IsArranging() && Pages(); });

	// ---- the race sets another picture, and the round has to have it
	TapOn(TEXT("picture_again"), "Page3", nullptr, false);
	Picks(TEXT("race"), { { "heat", 0 }, { "heat", 1 }, { "pace", 1 }, { "pic_sharp", 2 }, { "pic_far", 3 }, { "pic_plants", 2 }, { "pic_shadows", 1 }, { "pic_effects", 1 }, { "pic_crowd", 0 }, { "pic_blur", 1 }, { "pic_boost", 1 } });
	Step(TEXT("race_own"), .2f, Nothing, [] { return FGameSettings::Get().Num("heat") == 3; }, true);
	TapOn(TEXT("race_undo"), "Undo", [] { FGameSettings& S = FGameSettings::Get(); return S.Num("pace") == 3 && S.Num("pic_sharp") == 3 && S.Num("pic_plants") == 0 && S.Num("heat") == 3; });
	Picks(TEXT("again"), { { "pace", 1 }, { "pic_sharp", 2 }, { "pic_far", 3 }, { "pic_plants", 2 }, { "pic_effects", 1 }, { "pic_crowd", 0 }, { "pic_blur", 1 }, { "pic_boost", 1 } });
	TapOn(TEXT("race_back"), "Leave", [this] { return !Pages() && Racer()->IsStopped(); }, false);
	TapOn(TEXT("race_restart_ask"), "Again", [this] { return Racer()->IsStopped() && !Pages(); });
	TapOn(TEXT("race_restart_no"), "Resume", [this] { return Racer()->IsStopped(); }, false);
	TapOn(TEXT("race_goes_on"), "Resume", [this] { return !Racer()->IsStopped() && !World()->GetGameViewport()->bDisableWorldRendering; }, true, 9.f);
	Step(TEXT("race_really"), .2f, [this] { Race = Really(); return true; });

	// ---- the result
	Step(TEXT("race_ends"), 9.f, [this] { ARaceDirector* D = Racer()->GetRace(); D->StartFrom(D->GetTrack()->Length - 32.f); return true; }, [this] { return Racer() && Racer()->GetRace()->GetPhase() == ERacePhase::Done; }, true);
	Step(TEXT("result_slides_off"), .6f, [this] { Drag(PixelsOf("Menu"), PixelsOf("Menu") - FVector2f(0.f, 400.f)); return true; }, [this] { return Racer() && IsThere("Menu"); });
	TapOn(TEXT("result_maps"), "Menu", nullptr, false, 12.f);
	Step(TEXT("coast_again"), 6.f, [this] { if (!Rounder()) return false; FFingerSettingsTest::StartRound(Who()); return true; }, Driving, true);
	Step(TEXT("coast_drives"), 9.f, Nothing, Driving);
	Step(TEXT("same_in_round"), .2f, [this] { Round = Really(); return true; }, [this] { const int32 Was = Wrong; Compare(Race, Round, TEXT("from the race into the round")); return Wrong == Was; });
}

bool FFingerTrip::Tick(float)
{
	const double Now = FPlatformTime::Seconds();
	static double Last = Now;
	const float Dt = FMath::Min(float(Now - Last), .1f);
	Last = Now;
	if (!Who()) return true;
	if (Touches.Num())
	{
		const TPair<ETouchType::Type, FVector2f> One = Touches[0];
		Touches.RemoveAt(0);
		Who()->InputTouch(FTouchId(IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(), ETouchIndex::Touch1), One.Key, FVector2D(One.Value), 1.f, FPlatformTime::Cycles64());
		return true;
	}
	if ((Wait -= Dt) > 0.f) return true;
	if (!Steps.IsValidIndex(At))
	{
		UE_LOG(LogTemp, Display, TEXT("FingerTrip: finished, %d right, %d wrong"), Right, Wrong);
		FPlatformMisc::RequestExitWithStatus(false, Wrong ? 1 : 0);
		return false;
	}
	FStep& S = Steps[At];
	if (!bDid)
	{
		++Tries;
		if (S.Do()) { bDid = true; Wait = S.Wait; return true; }
		if (Tries < 60) { Wait = .08f; return true; }
		Say(false, S.Name + TEXT(": couldn't be done, so the rest is left out"));
		At = Steps.Num(); // everything after it needs it
		return true;
	}
	else if (S.bShot && !bShotAsked)
	{
		bShotAsked = true;
		FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / FString::Printf(TEXT("FingerTrip/%03d_%s.png"), At, *S.Name)), true, false);
		Wait = .4f;
		return true;
	}
	else Say(!S.Check || S.Check(), S.Name);
	++At; Tries = 0; bDid = bShotAsked = false; Wait = .05f;
	return true;
}

// ---------------------------------------------------------------- the friend of all screens

FFingerSettings* FFingerSettingsTest::Pages(APlayerController* Who)
{
	if (const ARaceController* C = Cast<ARaceController>(Who); C && C->Screens()) return C->Screens()->Settings.IsOpen() ? &C->Screens()->Settings.Phone : nullptr;
	const ARoundController* C = Cast<ARoundController>(Who);
	return C && C->Menu() && C->Menu()->HasThumb() ? &C->Menu()->Thumb : nullptr;
}

FVector2f FFingerSettingsTest::ToPixels(APlayerController* Who, FVector2f Sheet)
{
	int32 X = 0, Y = 0; if (Who) Who->GetViewportSize(X, Y);
	if (const ARaceController* C = Cast<ARaceController>(Who); C && C->Screens()) return (Sheet * C->Screens()->Sheet.Fit + C->Screens()->Sheet.At) * (Y / 1080.f);
	if (const ARoundController* C = Cast<ARoundController>(Who); C && C->Menu()) return (Sheet * C->Menu()->Fit + FVector2f(C->Menu()->Around.Left, C->Menu()->Around.Top)) * (Y / 1080.f);
	return FVector2f(-1.f, -1.f);
}

FVector2f FFingerSettingsTest::PixelsOf(APlayerController* Who, FName Id)
{
	if (const ARaceController* C = Cast<ARaceController>(Who); C && C->Screens()) return C->Screens()->PixelsOf(Id);
	const ARoundController* C = Cast<ARoundController>(Who);
	const FVector2f Middle = C && C->Menu() ? C->Menu()->Spots.MiddleOf(Id) : FVector2f(-1.f, -1.f);
	return Middle.X < 0.f ? Middle : ToPixels(Who, Middle);
}

void FFingerSettingsTest::Where(const FFingerSettings& P, FName Id, float& Y, float& Low) { Y = P.Spots.MiddleOf(Id).Y; Low = FMath::Min(P.SliderBottom, P.H); }
int32 FFingerSettingsTest::Tab(const FFingerSettings& P) { return P.Tab; }
float FFingerSettingsTest::Scroll(const FFingerSettings& P) { return P.Scroll; }
bool FFingerSettingsTest::Covered(const FFingerSettings& P) { return P.IsCovered(); }
FVector2f FFingerSettingsTest::SliderAt(const FFingerSettings& P, FName Key, float Share)
{
	const FFingerSettings::FSlider* S = P.Sliders.FindByPredicate([Key](const FFingerSettings::FSlider& One) { return One.Row->Key == Key; });
	return S ? S->At + S->Size * FVector2f(Share, .5f) : FVector2f(-1.f, -1.f);
}
void FFingerSettingsTest::StartRound(APlayerController* Who) { SMenuScreens& M = *CastChecked<ARoundController>(Who)->Menu(); M.ShownRace = NAME_None; M.Pick = M.Me().Loadout(); M.Pick.Map = "Coast"; M.Pick.Difficulty = "Easy"; M.StartRound(); }
void FFingerSettingsTest::LeaveRound(APlayerController* Who) { CastChecked<ARoundController>(Who)->Menu()->LeaveRound(); }
FName FFingerSettingsTest::ShownRace(APlayerController* Who) { const ARoundController* C = Cast<ARoundController>(Who); return C && C->Menu() ? C->Menu()->ShownRace : NAME_None; }
FName FFingerSettingsTest::RaceTo(FName Map) { return SMenuScreens::RaceTo(Map); }
FName FFingerSettingsTest::RaceSpot(FName Race) { return SMenuScreens::RaceSpot(Race); }

void FFingerSettingsTest::Start(UWorld* World)
{
	static bool bRunning = false; // the way back leads through here as well
	if (bRunning || !FParse::Param(FCommandLine::Get(), TEXT("FingerTrip"))) return;
	bRunning = true;
	const TSharedRef<FFingerTrip> Trip = MakeShared<FFingerTrip>();
	Trip->Game = World->GetGameInstance();
	Trip->Fill();
	FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Trip](float Dt) { return Trip->Tick(Dt); }));
}
