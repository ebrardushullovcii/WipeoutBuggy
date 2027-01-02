// The menus under a finger: how big a page is on a phone, what a finger does, and the title. The map page and the towers are in MenuPrep.cpp. See MenuScreens.h and Fingers.h.
#include "MenuScreens.h"
#include "Fingers.h"
#include "Phone.h"
#include "PhoneHeat.h"
#include "PhoneSheet.h"
#include "PhoneApp.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "Arsenal.h"
#include "FirstHour.h"
#include "GameData.h"
#include "MapActors.h"
#include "RoundScreens.h"
#include "Surprises.h"
#include "TankHats.h"
#include "TunePanel.h"
#include "Tutorial.h"
#include "WorldOff.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"

using namespace Sign;

/** The page becomes this high in its own units, and never narrower than Least. Fewer units: everything is bigger. */
void SMenuScreens::PhoneSheet(float High, float Least)
{
	const FMargin S = Fingers::Safe();
	const float K = Owner.IsValid() ? FMath::Max(Owner->ViewScale(), .01f) : 1.f;
	// The bar at the bottom only needs half of what it asks for, as long as nothing is pressed there.
	Around = FMargin(S.Left / K, S.Top / K, S.Right / K, S.Bottom / K * .5f);
	const FVector2f Room(Whole.X - Around.Left - Around.Right, Whole.Y - Around.Top - Around.Bottom);
	Fit = FMath::Max(FMath::Min(Room.Y / High, Room.X / Least), .01f);
	W = Room.X / Fit; H = Room.Y / Fit;
}

void SMenuScreens::PhoneSheetFor(bool bTop)
{
	if (!Fingers::Has()) { Around = FMargin(0.f); return; }
	if (!Fingers::Used()) { PhoneSheet(1080, 1920); return; }
	if (bTop && bAsking) { PhoneSheet(Asked.bPad ? 860 : 760, 1000); return; }
	if (bTop && bCredits) { PhoneSheet(800, 1240); return; }
	if (bTop && !ListOf.IsNone()) { PhoneSheet(860, 1160); return; }
	switch (Page)
	{
	case EMenu::Title: PhoneSheet(800, 1300); break;
	case EMenu::Map: case EMenu::Towers: case EMenu::Ride: case EMenu::Garage: PhoneSheet(820, 1500); break;
	case EMenu::Pause: PhoneSheet(800, 1400); break;
	case EMenu::Settings: PhoneSheet(820, 1400); break;
	case EMenu::Result: PhoneSheet(800, 1400); break;
	case EMenu::Book: PhoneSheet(780, 1500); break;
	case EMenu::Hard: PhoneSheet(1000, 1760); break;
	case EMenu::Meet: PhoneSheet(900, 1500); break;
	default: PhoneSheet(1080, 1920); break;
	}
}

FPainter SMenuScreens::PhonePainter(const FPainter& Screen) const
{
	FPainter P = Screen;
	// A real scale, not a picture made bigger: letters stay sharp.
	P.Geo = Screen.Geo.MakeChild(FVector2f(W, H), FSlateLayoutTransform(Fit, FVector2f(Around.Left, Around.Top)));
	Sign::SheetSize = FVector2f(W, H);
	Sign::SheetRim = FMargin(Around.Left / Fit, Around.Top / Fit, Around.Right / Fit, Around.Bottom / Fit);
	return P;
}

void SMenuScreens::Finger(ETouchType::Type Type, FVector2f Pixels)
{
	if (!Owner.IsValid() || !IsOpen()) { bFinger = false; FingerSlider = NAME_None; return; }
	FWorldOff::Busy(1.5);
	FPhoneHeat::Busy(1.5);
	const float Unit = FMath::Max(Owner->ViewScale(), .01f);
	if (Type == ETouchType::Began)
	{
		bFinger = true; bFingerMoved = false; FingerAt = FingerWas = Pixels; FingerFocus = Spots.Current; FingerSlider = NAME_None;
		if (Page == EMenu::Result && !bAsking && !ResultReady()) { bFinger = false; return; }
		MouseMoved(Pixels); // the ring shows what is under the finger
		bPointing = true;
		if (Page == EMenu::Settings && !bAsking && ListOf.IsNone() && MouseAt.Y >= 116.f && MouseAt.Y < SliderBottom)
			for (const FSlider& S : Sliders)
				if (MouseAt.X > S.At.X - 24 && MouseAt.X < S.At.X + S.Size.X + 24 && MouseAt.Y > S.At.Y - 20 && MouseAt.Y < S.At.Y + S.Size.Y + 20)
				{
					FingerSlider = S.Row->Key;
					return;
				}
		return;
	}
	if (!bFinger) return;
	if (bDragging)
	{
		MouseMoved(Pixels);
		if (Type == ETouchType::Ended) { bDragging = false; bFinger = false; FingerSlider = NAME_None; }
		return;
	}
	const FVector2f Way = Pixels - FingerAt;
	const float Threshold = FingerSlider.IsNone() ? 26.f * Unit : 16.f * Unit;
	if (!bFingerMoved && Way.Size() > Threshold)
	{
		bFingerMoved = true;
		if (!FingerSlider.IsNone() && FMath::Abs(Way.X) > FMath::Abs(Way.Y) * 1.3f)
		{
			Spots.Focus(FName(*(TEXT("Row_") + FingerSlider.ToString())));
			bDragging = true;
			MouseMoved(Pixels);
			return;
		}
		FingerSlider = NAME_None;
		Spots.Focus(FingerFocus);
	}
	if (bFingerMoved && !bAsking && ListOf.IsNone())
	{
		if (Page == EMenu::Map) MapScroll -= (Pixels.X - FingerWas.X) / (Unit * Fit);
		if (Page == EMenu::Settings || Page == EMenu::Book) RowScroll -= (Pixels.Y - FingerWas.Y) / (Unit * Fit);
	}
	FingerWas = Pixels;
	if (Type != ETouchType::Ended) return;
	const FName TapSlider = FingerSlider;
	bFinger = false; FingerSlider = NAME_None;
	if (bFingerMoved || bGoing || !LeaveTo.IsNone() || bArriving) return;
	if (!TapSlider.IsNone())
	{
		Spots.Focus(FName(*(TEXT("Row_") + TapSlider.ToString())));
		bDragging = true; MouseMoved(Pixels); bDragging = false;
		Fingers::Tick();
		return;
	}
	MouseMoved(Pixels);
	if (Spots.Hover(MouseAt)) Fingers::Tick();
	Click();
}

void SMenuScreens::PhoneMore(FPainter& P, FName Id, FVector2f At, FVector2f Size, int32 Way, float& Scroll, float By, FVector2f Strip)
{
	if (Strip.Y > 0.f)
	{
		const float Begin = At.Y - 10.f;
		SliderBottom = FMath::Min(SliderBottom, Begin);
		P.Fill({ Strip.X, Begin }, { Strip.Y, H - Begin + SheetRim.Bottom }, Ink);
		Add("MoreStrip", { Strip.X, Begin }, { Strip.Y, H - Begin }, [] {}, true);
	}
	Button(P, Id, EPlate::Mustard, At, Size, FString(), 30, [this, To = &Scroll, By] { *To += By; Sound(TEXT("ui_hop"), 2); }, nullptr, true);
	const FVector2f Mid = At + Size * .5f, Ahead = Way == 0 ? FVector2f(1, 0) : Way == 1 ? FVector2f(0, 1) : Way == 2 ? FVector2f(-1, 0) : FVector2f(0, -1), Side(-Ahead.Y, Ahead.X);
	const float S = FMath::Min(Size.X, Size.Y) * .24f;
	const TArray<FVector2f> Arrow = { Mid - Ahead * S * .5f + Side * S, Mid + Ahead * S * .6f, Mid - Ahead * S * .5f - Side * S };
	P.Line(Arrow, Ink, 11);
}

void SMenuScreens::PhoneTitle(FPainter& P)
{
	const bool bWaits = HasContinue();
	const bool bFirst = !bWaits && (IsNew() || Me().OffersTutorial());
	Grid = FGrid{ { 14, 292 }, 600, 104, 0 };
	if (bWaits) ContinuePlanks(P, 0);
	else Plank(P, "Play", 0, 0, 0, TEXT("Play"), [this] { Play(); }, true, EPlate::Mustard, Me().OffersTutorial() ? FString(TEXT("Tutorial or maps")) : bFirst ? FString(TEXT("Choose a map")) : UpNext());
	Plank(P, "Garage", 0, 0, 0, TEXT("Garage"), [this] { GarageDoor(); });
	Plank(P, "Book", 0, 0, 0, TEXT("All upgrades"), [this] { OpenBook(); });
	Plank(P, "Tutorial", 0, 0, 0, TEXT("Tutorial"), [this] { StartTutorial(); }, false, bFirst ? EPlate::Teal : EPlate::Navy);
	Plank(P, "Settings", 0, 0, 0, TEXT("Settings"), [this] { OpenSettings(); });
	Grid.Reset();
	DriverBadge(P);
	Button(P, "F1", EPlate::Teal, { W - 214, H - 250 }, { 200, 84 }, TEXT("F1 menu"), 30, [this] { Fingers::OpenF1(Owner.Get()); }, nullptr, true);
	Button(P, "Credits", EPlate::Navy, { W - 214, H - 150 }, { 200, 84 }, TEXT("Credits"), 28, [this] { bCredits = true; Spots.ForgetButtons(); Spots.Focus("CloseCredits"); Sound(TEXT("ui_click"), 3); }, nullptr, true);
}

void SMenuScreens::PhoneLeaves(bool bGone)
{
	if (!Owner.IsValid() || !Round) return;
	Fingers::Reset();
	Phone::Shake(0.f, 0.f, 0.f);
	Owner->PauseForWindow(TEXT("belongs to another app"));
	// Save on deactivate as well as background: iOS runs ApplicationWillDeactivateDelegate synchronously on the game thread
	// before suspending it, and may Jetsam-kill the process in the background without another word.
	if (Round->IsOver() && Round->HasSetup() && !Round->bQuiet && !Round->FromMoment() && !bPaidOut)
	{
		Goals.Watch(*Round, Me(), 0.f);
		PayResult();
	}
	Me().Keep();
	if (!Round->IsOver() && !Round->FromMoment()) KeepForLater();
	FTankHats::RetrySave();
	if (bGone)
	{
		UE_LOG(LogTemp, Display, TEXT("The app went away. A round waits: %s"), FRoundSave::Get().Has(Me()) ? TEXT("yes") : TEXT("no"));
	}
}

void SMenuScreens::PhoneResult(FPainter& P)
{
	const float T = Now - PageAt;
	const bool bEndless = Round->IsEndless(), bWon = Last.bWon || bEndless, bShort = Last.bShort;
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .5f * FMath::Min(T * 4.f, 1.f)));
	const float Half = W * .5f;

	// ---- what happened
	const FVector2f At(14, 14), Size(Half - 30.f, H - 28.f), In = At + FVector2f(34, 0);
	const float Wide = Size.X - 68.f;
	P.Plate(bWon ? EPlate::Rivets : EPlate::Navy, At, Size);
	const auto Line = [&](const FString& S, float Y, EFont Face, float Px, const FLinearColor& C)
	{
		const float K = FMath::Min(1.f, Wide / FMath::Max(Measure(S, Font(Face, Px)).X, 1.f));
		P.Text(S, { In.X, Y + Px * (1.f - K) * .6f }, Face, Px * K, C);
	};
	Line(bEndless ? TEXT("WHAT A TIDE!") : bWon ? bShort ? TEXT("TUTORIAL DONE!") : TEXT("THE TANK LIVES!") : TEXT("WIPEOUT!"), At.Y + 22, EFont::Sign, 74, bWon ? Mustard : Red);
	const FString Hard = Round->DifficultyInfo().DisplayName;
	Line(bEndless ? FString::Printf(TEXT("%d extra waves. Your win is safe"), Round->ExtraCleared()) : bWon ? FString::Printf(TEXT("All %d waves on %s"), Last.Waves, *Hard)
		: FString::Printf(TEXT("%s on wave %d of %d, %s"), Round->LostByCar() ? TEXT("Your car broke") : TEXT("The tank burst"), Round->Wave(), Last.Waves, *Hard), At.Y + 124, EFont::ExtraBold, 36, Cream);
	float Y = At.Y + 180;
	// The numbers, two beside each other: small, but all of them.
	TArray<TPair<FString, FString>> Facts = { { TEXT("Surfers wiped out"), Number(Last.Kills) } };
	if (bEndless) Facts.Add({ TEXT("Extra waves"), Number(Round->ExtraCleared()) + (Pay.bBestWave && Round->ExtraCleared() ? TEXT(", record") : TEXT("")) });
	else if (bWon) Facts.Add({ TEXT("Water saved"), FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Round->TankShare() * 100)) });
	else Facts.Add({ TEXT("Waves cleared"), FString::FromInt(Last.Cleared) + (Pay.bBestWave && Last.Cleared > 0 ? TEXT(", your best") : TEXT("")) });
	{ const int32 Took = FMath::RoundToInt(Last.Seconds); Facts.Add({ TEXT("Your time"), FString::Printf(TEXT("%d:%02d"), Took / 60, Took % 60) + (Pay.bBestTime ? TEXT(", your best") : TEXT("")) }); }
	Facts.Add({ TEXT("Points for ") + Hard, FString::Printf(TEXT("×%s"), *FString::SanitizeFloat(Round->DifficultyInfo().GaragePoints, 0)) });
	if (const int32 Hits = Round->News.ItemHits; Hits > 0) Facts.Add({ TEXT("Grandpa and the goat"), FString::Printf(TEXT("%s %s"), *Number(Hits), Hits == 1 ? TEXT("hit") : TEXT("hits")) });
	const FWaveStory Story = Round->WholeRound();
	const float Column = (Wide - 30.f) * .5f;
	for (int32 i = 0; i < Facts.Num(); ++i)
	{
		const FVector2f F(In.X + i % 2 * (Column + 30.f), Y + i / 2 * 48.f);
		const float Need = Measure(Facts[i].Key, Font(EFont::Bold, 27)).X + Measure(Facts[i].Value, Font(EFont::Black, 32)).X + 14.f, K = FMath::Min(1.f, Column / FMath::Max(Need, 1.f));
		P.Text(Facts[i].Key, F + FVector2f(0, 4 + 14 * (1 - K)), EFont::Bold, 27 * K, Hex(0xC9D2D6));
		P.Text(Facts[i].Value, F + FVector2f(Column, 16 * (1 - K)), EFont::Black, 32 * K, Cream, EAlign::Right);
	}
	Y += FMath::DivideAndRoundUp(Facts.Num(), 2) * 48.f + 2.f;
	const auto Told = [&](const TCHAR* What, const FString& Who, float Share)
	{
		const FString S = FString::Printf(TEXT("%s: %s, %d%%"), What, *Who, FMath::RoundToInt(Share * 100.f));
		const float K = FMath::Min(1.f, Wide / FMath::Max(Measure(S, Font(EFont::ExtraBold, 29)).X, 1.f));
		P.Text(S, { In.X, Y + 15 * (1 - K) }, EFont::ExtraBold, 29 * K, Cream);
		Y += 40.f;
	};
	if (!bWon && !Story.Worst.IsNone()) Told(TEXT("Hurt the tank most"), SRoundScreens::Many(Story.Worst), Story.WorstShare);
	if (!Story.Best.IsNone()) Told(TEXT("Helped you most"), Round->NameOf(Story), Story.BestShare);
	const float Count = FMath::Clamp((T - .3f) / .6f, 0.f, 1.f);
	P.Text(TEXT("Garage points"), { In.X, Y + 14 }, EFont::Sign, 34);
	P.Text(TEXT("+") + Number(FMath::RoundToInt(Pay.Points * Count)), { In.X + Wide - 64, Y }, EFont::Black, 56, Mustard, EAlign::Right);
	Bolt(P, { In.X + Wide - 54, Y + 8 }, 52);
	Y += 78;
	if (!bShort && bWon) { StarRow(P, { In.X + Wide * .5f, Y + 34 }, 54, Pay.Stars, Pay.StarsBefore, T - .3f); Y += 112; }
	// What you carried, and which of it did the most.
	float Floor = At.Y + Size.Y - 16.f;
	if (const AArsenal* Arms = Round->Arms(); Arms && Arms->Load.Weapons.Num())
	{
		float Sum = 0.f, Most = 0.f; FName Best;
		for (const TPair<FName, float>& D : Arms->Dealt) { Sum += D.Value; if (D.Value > Most && Arms->Load.Weapon(D.Key)) { Most = D.Value; Best = D.Key; } }
		Floor -= 96.f;
		PhoneCarries(P, { In.X - 10.f, Floor }, Wide + 20.f, Most > 0.f ? Best : NAME_None);
		if (Most > 0.f)
		{
			Floor -= 38.f;
			const FString S = FString::Printf(TEXT("%s did %d%% of your car's damage"), *Arms->Load.Weapon(Best)->DisplayName, FMath::RoundToInt(Most / Sum * 100.f));
			const float K = FMath::Min(1.f, Wide / FMath::Max(Measure(S, Font(EFont::ExtraBold, 28)).X, 1.f));
			P.Text(S, { In.X, Floor + 1.f }, EFont::ExtraBold, 28 * K, Mustard);
		}
	}
	TArray<FString> News = FTankHats::NewLines();
	for (const FName U : Pay.Opened) News.Add(OpensText(U));
	// Something to do differently next time, where there is room for it without pushing unlocks onto the weapons row.
	if (!bWon && !bShort && !Round->FromMoment() && Floor - Y > (News.Num() ? 150.f : 104.f))
	{
		const bool bFinish = Me().OffersFinishTip();
		if (bFinish) Me().SawFinishTip();
		const FGarageOffer Next = Me().Cheapest(Pick.Car);
		const int32 Lacks = Next.Level ? Next.Cost - Me().Points() : 0;
		const FString Tip = bFinish ? FFirstHour::FinishText() : Round->LostByCar() ? FString::Printf(TEXT("Drive through the tank's garage for repairs. It resets in %d s."), FMath::RoundToInt(Round->Rule("RepairCooldown")))
			: Lacks > 0 ? FString::Printf(TEXT("%s more points buy %s %d in the garage."), *Number(Lacks), *FSpelled::Of(Next.Part), Next.Level) : FString(TEXT("When a new road opens, keep some XP for a tower there."));
		P.Fill({ In.X - 8.f, Y }, { Wide + 16.f, 96.f }, Ink, 12);
		P.Image(TEXT("duck"), { In.X + 8.f, Y + 18.f }, { 64.f, 60.f });
		PhoneText(P, Tip, { In.X + 88.f, Y + 12.f }, Wide - 100.f, 76.f, 29, Cream, 1.1f);
		Y += 106.f;
	}
	const int32 Fits = FMath::Max(int32((Floor - 2.f - Y) / 42.f), News.Num() && Floor - Y >= 36.f ? 1 : 0);
	for (int32 i = 0; i < FMath::Min(News.Num(), Fits); ++i, Y += 42)
	{
		const bool bRest = i == Fits - 1 && News.Num() > Fits;
		const FString S = bRest ? (Fits == 1 && News.Num() ? FString::Printf(TEXT("%d new things are waiting"), News.Num()) : FString::Printf(TEXT("And %d more new things"), News.Num() - i)) : News[i];
		P.Star({ In.X + 16, Y + 19 }, 15, Mustard);
		const float K = FMath::Min(1.f, (Wide - 46) / FMath::Max(Measure(S, Font(EFont::ExtraBold, 30)).X, 1.f));
		P.Text(S, { In.X + 42, Y }, EFont::ExtraBold, 30 * K, Mustard);
	}
	if (!ResultReady()) return;

	// ---- what comes next, the biggest first
	struct FChoice { FName Id; EPlate Kind; FString Text, Under; TFunction<void()> Act; };
	TArray<FChoice> All;
	const FName Here = Round->MapName();
	const auto Again = [this] { if (Last.bShort) StartTutorial(); else StartRound(); };
	const FGarageOffer Offer = Me().Cheapest(Pick.Car);
	const FString Shop = Me().CanAfford(Pick.Car) > 0 && Offer.Level ? FString::Printf(TEXT("You can afford %s %d"), *FSpelled::Of(Offer.Part), Offer.Level) : FString();
	if (bShort)
	{
		const FMenuPick& Own = Me().Loadout();
		All.Add({ "First", EPlate::Mustard, TEXT("Play ") + MapInWords(Own.Map), FGameData::Get().LevelName(Own.Difficulty), [this] { StartOwnRound(); } });
		All.Add({ "Second", EPlate::Teal, TEXT("All maps"), FString(), [this] { Pick = Me().Loadout(); ShowMap(Pick.Map); ShownRace = NAME_None; Sound(TEXT("ui_click"), 3); Open(EMenu::Map); } });
	}
	else if (bWon)
	{
		// The map after this one: its race first, and once that is won the map itself.
		FName Race, Map;
		for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows)
		{
			const FName To = R.Name("Unlocks");
			if (R.Name("Kind") != "Race" || R.Name("OpensWith") != Here) continue;
			if (Me().CanUse("Map", To)) { if (Map.IsNone()) Map = To; }
			else if (Race.IsNone() && FMenuHooks::Races(To) && Me().IsRaceOpen(To)) Race = To;
		}
		if (!Race.IsNone()) All.Add({ "First", EPlate::Mustard, TEXT("Next map"), TEXT("Race to ") + MapInWords(Race), [this, Race] { Open(EMenu::None); FMenuHooks::Race(Round->GetWorld(), Race); } });
		else if (!Map.IsNone()) All.Add({ "First", EPlate::Mustard, TEXT("Next map"), MapTitle(Map), [this, Map] { PickMap(Map); ShowMap(Map); StartRound(); } });
		All.Add({ All.Num() ? FName("Second") : FName("First"), All.Num() ? EPlate::Teal : EPlate::Mustard, TEXT("Again"), TEXT("A new round on ") + Hard, Again });
		if (!bEndless) All.Add({ "Endless", EPlate::Navy, TEXT("Go on in Endless"), TEXT("Keep everything, your win is safe"), [this] { Stay(); } });
	}
	else
	{
		All.Add({ "First", EPlate::Mustard, TEXT("Again"), TEXT("A new round on ") + Hard, Again });
		if (Last.Difficulty != "Easy") All.Add({ "Easy", EPlate::Teal, TEXT("Try it on Easy"), FString(), [this] { Pick.Difficulty = "Easy"; StartRound(); } });
		All.Add({ "Second", EPlate::Navy, TEXT("Change towers"), FString(), [this] { Sound(TEXT("ui_click"), 3); Open(EMenu::Towers); } });
	}
	const float X = Half + 4.f, ButtonWide = W - X - 14.f, LowRow = 112.f, Step = FMath::Min((H - 28.f - LowRow - 14.f) / FMath::Max(All.Num(), 1), 214.f);
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FChoice& C = All[i];
		const FVector2f B(X, 14 + i * Step), Box(ButtonWide, Step - 14);
		const FLinearColor Color = C.Kind == EPlate::Mustard ? Ink : Cream;
		const float Px = i ? 50.f : 66.f;
		Button(P, C.Id, C.Kind, B, Box, FString(), 40, C.Act, nullptr, true);
		const float K = FMath::Min(1.f, (ButtonWide - 60) / FMath::Max(Measure(C.Text, Font(EFont::Sign, Px)).X, 1.f)), Mid = Box.Y * .5f - (C.Under.IsEmpty() ? 0.f : 20.f);
		P.Text(C.Text, B + FVector2f(ButtonWide * .5f, Mid - Px * K * .7f), EFont::Sign, Px * K, Color, EAlign::Center);
		if (!C.Under.IsEmpty())
		{
			const float U = FMath::Min(34.f, 34.f * (ButtonWide - 60) / FMath::Max(Measure(C.Under, Font(EFont::ExtraBold, 34)).X, 1.f));
			P.Text(C.Under, B + FVector2f(ButtonWide * .5f, Mid + Px * K * .62f), EFont::ExtraBold, U, Color, EAlign::Center);
		}
	}
	const FVector2f Low(X, H - 14 - LowRow);
	const float Piece = (ButtonWide - 14.f) * .5f;
	Button(P, "Home", EPlate::Cream, Low, { Piece, LowRow }, TEXT("Main menu"), 36, [this] { Sound(TEXT("ui_back"), 2); Open(EMenu::Title); }, nullptr, true);
	Button(P, "Third", Shop.IsEmpty() ? EPlate::Navy : EPlate::Teal, Low + FVector2f(Piece + 14, 0), { Piece, LowRow }, Shop.IsEmpty() ? FString(TEXT("Garage")) : FString(), 40, [this] { Sound(TEXT("ui_click"), 3); Open(EMenu::Garage); }, nullptr, true);
	if (!Shop.IsEmpty())
	{
		// What the points buy, as on the PC.
		const FVector2f Mid = Low + FVector2f(Piece * 1.5f + 14, 0);
		P.Text(TEXT("Garage"), Mid + FVector2f(0, 12), EFont::Sign, 38, Cream, EAlign::Center);
		const float K = FMath::Min(1.f, (Piece - 40) / FMath::Max(Measure(Shop, Font(EFont::ExtraBold, 29)).X, 1.f));
		P.Text(Shop, Mid + FVector2f(0, 62), EFont::ExtraBold, 29 * K, Cream, EAlign::Center);
	}
}

void SMenuScreens::CoverWorld()
{
	if (!Owner.IsValid()) return;
	UWorld* World = Owner->GetWorld();
	if (CoversWorld())
	{
		FWorldOff::Want(World, FWorldOff::EWho::Menus, true);
		return;
	}
	if (!FWorldOff::Enabled())
	{
		FWorldOff::Want(World, FWorldOff::EWho::Menus, false);
		return;
	}
	// Whoever has F1 open wants to see live changes; arrival/settle and the Picture tab also need the live world.
	const UTunePanel* F1Panel = World && World->GetGameInstance() ? World->GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	if ((F1Panel && F1Panel->IsOpen()) || bArriving || Settle.IsUp())
	{
		FWorldOff::Cover(Owner.Get(), FWorldOff::EWho::Menus, false, false);
		return;
	}
	if (Page == EMenu::Settings || Page == EMenu::Book)
	{
		FWorldOff::Want(World, FWorldOff::EWho::Menus, !ShowsPicture());
		return;
	}
	const bool bPause = Page == EMenu::Pause;
	const bool bChest = !IsOpen() && Round && Round->IsPicking();
	const bool bResult = Page == EMenu::Result;
	if (bPause || bChest || bResult)
	{
		// Keep visible scenes sharp (Pause, Victory Result, runaway chest); soften regular chests and loss/endless results.
		const bool bCaught = bChest && Round && ASurprises::Header(*Round) != nullptr;
		const bool bSoft = (bChest && !bCaught) || (bResult && Round && (!Last.bWon || Round->IsEndless()));
		FWorldOff::Cover(Owner.Get(), FWorldOff::EWho::Menus, true, bSoft);
		return;
	}
	FWorldOff::Cover(Owner.Get(), FWorldOff::EWho::Menus, false, false);
}

bool SMenuScreens::Moves() const
{
	if (!IsOpen()) return true;
	return Now - PageAt < (Page == EMenu::Result ? 3. : .8) || Page == EMenu::Meet || (Page == EMenu::Title && !FGameSettings::Live.bCalm) || bGoing || bArriving || !LeaveTo.IsNone() || Settle.IsUp()
		|| Paper.Num() || bDragging || bFinger || (bAsking && (Asked.Seconds > 0.f || Now - AskedAt < .5)) || Now - ShakeAt < .5 || FMath::Abs(ShownPoints - Me().Points()) > .5f;
}
