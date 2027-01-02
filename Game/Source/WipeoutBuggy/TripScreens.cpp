#include "TripScreens.h"
#include "Barefoot.h"
#include "DriverVoice.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Challenges.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "LootScreen.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "TripBook.h"
#include "TripAlbum.h"
#include "TripDares.h"
#include "TripExtras.h"
#include "TripScrapbook.h"
#include "TripSets.h"
#include "TripTabs.h"
#include "TripSettings.h"
#include "TripShop.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TripGarageLook.h"
#include "TripVacation.h"

using namespace TripSigns;

namespace TripGarage
{
	const FPageInfo Pages[] =
	{
		{ TEXT("Route"), TEXT("Where are we going?"), 0, TEXT("Route"), nullptr, TEXT("secret-map") }, { TEXT("Car"), TEXT("Pick a car"), 0, TEXT("Car"), nullptr, TEXT("buggy") },
		{ TEXT("Driver"), TEXT("Who drives?"), 0, TEXT("Driver"), nullptr, TEXT("driver-nitro") }, { TEXT("Weapon"), TEXT("What's on the roof?"), 0, TEXT("Weapon"), nullptr, TEXT("roof-rack") },
		{ TEXT("Badge"), TEXT("One card of a set from the start"), 0, TEXT("Badge"), TEXT("Badges"), TEXT("nitro-sticker") }, { TEXT("Freight"), TEXT("Something to deliver"), 0, TEXT("Freight"), TEXT("Freight"), TEXT("freight-piano") }, { TEXT("Dares"), TEXT("Odd trips"), 1, TEXT("Dare"), TEXT("Dares"), TEXT("dead-end") },
		{ TEXT("Today"), TEXT("New every day"), 1, TEXT("Day"), TEXT("Daily"), TEXT("fortune-cookie") },
		{ TEXT("Vacation"), TEXT("Seven stops"), 1, TEXT("Vacation"), TEXT("Vacations"), TEXT("stamp-long-weekend") },
		{ TEXT("Shop"), TEXT("It stays on every car"), 2, TEXT("Ware"), nullptr, TEXT("shop-toolbox") }, { TEXT("Car stuff"), TEXT("It only looks good"), 2, TEXT("Trim"), TEXT("Trimmings"), TEXT("trim-duck") }, { TEXT("Ranks"), TEXT("Driving makes them better"), 2, TEXT("Rank"), nullptr, TEXT("racing-stripes") },
		{ TEXT("Packing"), TEXT("Pin cards or leave them at home"), 2, TEXT("Home"), TEXT("Home"), TEXT("lost-sock") },
		{ TEXT("Challenges"), TEXT("Each opens something"), 3, TEXT("Goal"), nullptr, TEXT("bumper-sticker") }, { TEXT("Album"), TEXT("Everything there is to find"), 3, TEXT("Card"), nullptr, TEXT("dash-cam") },
		{ TEXT("Secrets"), TEXT("One in every land"), 3, TEXT("Secret"), nullptr, TEXT("crystal-ball") }, { TEXT("Scrapbook"), TEXT("Plates, letters and recipes"), 3, TEXT("Scrap"), nullptr, TEXT("keep-postcard") },
		{ TEXT("Records"), TEXT("Your best so far"), 3, TEXT("Record"), nullptr, TEXT("paper-crown") }
	};
	static_assert(UE_ARRAY_COUNT(Pages) == FTripPages::Count);
	const TCHAR* const GoalFilters[7] = { TEXT("All"), TEXT("Still open"), TEXT("Done"), TEXT("New cards"), TEXT("In the garage"), TEXT("Stronger"), TEXT("Gas money") };
}

namespace
{
	/** What only makes something better that is there already. */
	bool bBetter(FName Kind) { return Kind == "Skill" || Kind == "Skill3" || Kind == "Target" || Kind == "Local"; }

}

namespace TripGarage
{
	TArray<FTripGoal> GoalsIn(int32 Filter)
	{
		TArray<FTripGoal> Out = FTripBook::Get().Goals();
		if (Filter > 0) Out.RemoveAll([Filter](const FTripGoal& G) { return !(Filter == 1 ? !G.bDone : Filter == 2 ? G.bDone : Filter == 3 ? G.Kind == "Card" : Filter == 5 ? bBetter(G.Kind) : Filter == 6 ? G.Kind == "Money" : G.Kind != "Card" && G.Kind != "Money" && !bBetter(G.Kind)); });
		return Out;
	}
}

// ---------------------------------------------------------------- the garage

void FTripPages::Open(ARoadTrip& Trip, EPage At)
{
	bOpen = bKeys = true; Page = At; Selected = 0; Filter = 0;
	TripDares::Want(NAME_None); // the garage shows what was picked, and "once more" remembers the dare by itself
	bWaiting = At == Routes && Trip.News.RoundSeconds <= 0.f && FTripSave::Has();
	if (bWaiting) Spots.Focus("GoOn");
	Desk.Close();
	Landing.Reset();
	for (int32 i = 0; i < Count; ++i) if (Exists(EPage(i)) && TripTabs::IsNew(i)) Landing.Add(i, 0.);
	if (!Exists(At)) Page = Routes;
	Turn(0);
	UGameplayStatics::SetGamePaused(&Trip, true);
}

int32 FTripPages::Many() const
{
	const FTripBook& Book = FTripBook::Get();
	if (const FTripTilePage* Tiles = TilesOf(Page)) return Tiles->Tiles(Filter).Num();
	switch (Page)
	{
	case Routes: return TripRoutes::All().Num() + 2 + TripRoutes::Levels().Num() + HasBare(); // and the own one, "Surprise me" and the barefoot switch
	case Cars: return Book.Cars().Num();
	case Drivers: return Book.Drivers().Num();
	case Weapons: return Book.Weapons().Num();
	case Badges: return Book.Badges().Num();
	case Goals: return TripGarage::GoalsIn(Filter).Num();
	default: break;
	}
	return 0;
}

int32 FTripPages::Columns() const
{
	if (Page == Goals) return 2;
	if (Page == Routes) return 7;
	const FTripTilePage* Tiles = TilesOf(Page);
	const int32 Usual = Tiles ? FMath::Max(Tiles->Columns(), 1) : Page == Weapons ? 7 : 5;
	// So many on a usual screen, and more of them instead of larger ones where there is room.
	return FMath::Max(Usual, FMath::FloorToInt(ShelfWide * Usual / 1262.f + .02f));
}

void FTripPages::Turn(int32 Way)
{
	int32 To = Page;
	for (int32 i = 0; i < Count && Way; ++i) { To = (To + (Way > 0 ? 1 : -1) + int32(Count)) % int32(Count); if (Exists(EPage(To))) break; }
	TurnTo(EPage(To));
}

FTripTilePage* FTripPages::TilesOf(EPage Of)
{
	switch (Of)
	{
	case Shop: return &TripShop::Page();
	case Home: return &TripAlbum::Home();
	case Album: return &TripAlbum::Album();
	case Freight: return TripExtras::Page(ETripShelf::Freight);
	case Dares: return TripExtras::Page(ETripShelf::Dares);
	case Daily: return TripExtras::Page(ETripShelf::Daily);
	case Vacation: return TripExtras::Page(ETripShelf::Vacation);
	case Ranks: return TripExtras::Page(ETripShelf::Ranks);
	case Secrets: return TripExtras::Page(ETripShelf::Secrets);
	case Scrapbook: return TripExtras::Page(ETripShelf::Scrapbook);
	case Trims: return TripExtras::Page(ETripShelf::Trims);
	default: return nullptr;
	}
}

FTripPages::EPage FTripPages::FirstIn(int32 Part)
{
	for (int32 i = 0; i < Count; ++i) if (TripGarage::Pages[i].Part == Part && Exists(EPage(i))) return EPage(i);
	return Count;
}

FTripPages::EPage FTripPages::NewOr(EPage Usual)
{
	for (const int32 i : TripTabs::Came()) if (TripTabs::IsNew(i) && Exists(EPage(i))) return EPage(i);
	return Exists(Usual) ? Usual : Routes;
}

TArray<FTripGoal> FTripPages::Opened()
{
	TArray<FTripGoal> Out = FTripBook::Get().Fresh();
	Out.RemoveAll([](const FTripGoal& G) { return TripTabs::IsHeldBack(G); });
	return Out;
}

bool FTripPages::HasBare() { return Exists(Shop); }

bool FTripPages::Exists(EPage Of)
{
	if (!TripTabs::IsHere(Of)) return false;
	if (Of != Freight && Of != Dares && Of != Daily && Of != Vacation && Of != Ranks && Of != Secrets && Of != Scrapbook && Of != Trims) return true;
	const FTripTilePage* Tiles = TilesOf(Of);
	return Tiles && Tiles->Tiles(0).Num() > 0;
}

int32 FTripPages::NewOn(EPage Of) { return int32(TripTabs::IsNew(Of)) + (Of == Scrapbook ? TripScrapbook::News() : 0) + FTripBook::Get().News(TripGarage::Pages[Of].Kind) + FTripBook::Get().IsNew("Feature", TripGarage::Pages[Of].Feature ? FName(TripGarage::Pages[Of].Feature) : NAME_None); }

bool FTripPages::IsLocked(EPage Of, FTripGoal& How, FString& What)
{
	const TCHAR* Feature = TripGarage::Pages[Of].Feature;
	if (!Feature || !FTripBook::Get().HowToOpen("Feature", Feature, How)) return false;
	TripTables::Read(TEXT("trip_features.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == FName(Feature)) What = R.Text("What"); });
	return true;
}

void FTripPages::TurnTo(EPage To)
{
	Page = To; LastIn[TripGarage::Pages[To].Part] = To; TurnedAt = Now;
	Selected = 0; Filter = 0; FirstRow = 0;
	const bool bJustCame = TripTabs::IsNew(To);
	TripTabs::Seen(To);
	if (To == Scrapbook) TripScrapbook::Seen();
	if (const TCHAR* Feature = TripGarage::Pages[To].Feature) FTripBook::Get().Seen("Feature", Feature);
	const FTripBook& Book = FTripBook::Get();
	const TArray<FTripChoice> All = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Page == Weapons ? Book.Weapons() : Page == Badges ? Book.Badges() : TArray<FTripChoice>();
	for (int32 i = 0; i < All.Num(); ++i) if (All[i].bPicked) Selected = i;
	// Whoever comes here for the first time looks at the new one and not at what is there already.
	if (bJustCame) for (int32 i = 0; i < All.Num(); ++i) if (!All[i].bPicked && All[i].bOpen && !All[i].Name.IsNone()) { Selected = i; break; }
	if (Page == Routes) Selected = TripOwnRoute::IsOwn(Book.Route()) ? TripRoutes::All().Num() : FMath::Max(TripRoutes::All().IndexOfByPredicate([&Book](const FTripRoute& R) { return R.Name == Book.Route(); }), 0);
}

void FTripPages::Drive(ARoadTrip& Trip)
{
	// From the pause there is a trip that would end, and nobody should lose it to one key.
	if (Trip.bPauseTrip && !Trip.IsOver() && !Trip.bAtFinish && Trip.News.RoundSeconds > 0.f)
	{
		bOpen = false; Was = 1; PageAt = Now;
		const FTripBook::FLoan Wish = FTripBook::Get().Loan;
		TripDares::Restore();
		Spots.Focus("First");
		Ask(TEXT("Start a new trip?"), TEXT("Start over"), [this, Wish, T = &Trip] { FTripBook::Get().Loan = Wish; DriveOff(*T); });
		return;
	}
	DriveOff(Trip);
}

void FTripPages::DriveOff(ARoadTrip& Trip)
{
	const FTripBook& Book = FTripBook::Get();
	bOpen = false;
	// An ordinary trip, or the same with nothing bought.
	const FName How = Barefoot::bOn ? FName("Barefoot") : FName();
	if (TripDares::Running() != How) { TripDares::Want(How); Trip.bGivesUp = true; Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld()); return; }
	TripDares::Want(How);
	const FName Gun = Book.Weapon();
	// The trip behind the garage hasn't begun and is the right one already.
	if (Trip.News.RoundSeconds <= 0.f && Trip.Setup.Car == Book.Car() && Trip.Setup.Driver == Book.Driver() && Trip.Journey.Route.Name == Book.Route() && Trip.Journey.Level.Name == Book.Hardness() && Gun == Trip.Meta.FirstGun()) { UGameplayStatics::SetGamePaused(&Trip, false); return; }
	Trip.bGivesUp = true;
	Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());
}

bool FTripPages::Press(ARoadTrip& Trip, const FKey& Key)
{
	if (!bOpen) return false;
	FTripGoal Locked; FString LockedWhat;
	const bool bLocked = IsLocked(Page, Locked, LockedWhat);
	if (bWaiting)
	{
		const bool bLeft = Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left, bRight = Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right;
		if (bLeft || bRight) { Spots.Step(FVector2f(bLeft ? -1.f : 1.f, 0.f)); TripSigns::Say(&Trip, TEXT("ui_hop"), 6); }
		else if (Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::Gamepad_FaceButton_Bottom) Spots.Act();
		else if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right) { TripSigns::Say(&Trip, TEXT("ui_back"), 2); Leave(Trip); }
		return true;
	}
	if (Desk.IsOpen())
	{
		Desk.Press(Trip, Key, Spots);
		if (const FTripMapDesk::EWish Wish = Desk.TakeWish(); Wish != FTripMapDesk::EWish::None) TakeOwnRoute(Trip, Wish == FTripMapDesk::EWish::Drive);
		return true;
	}
	if (Key != EKeys::MouseScrollUp && Key != EKeys::MouseScrollDown && Key != EKeys::Enter && Key != EKeys::Escape && Key != EKeys::SpaceBar) bKeys = true;
	const int32 N = Many(), Wide = Columns(), WasPage = Page, WasSelected = Selected;
	const FTripTilePage* Own = TilesOf(Page);
	const bool bLine = Own && !Own->CanDriveOff(Filter); // the stops on a map stand below each other
	if (Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder) Turn(-1);
	else if (Key == EKeys::E || Key == EKeys::Tab || Key == EKeys::Gamepad_RightShoulder) Turn(1);
	else if (Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left) Selected = N ? (Selected + N - 1) % N : 0;
	else if (Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right) Selected = N ? (Selected + 1) % N : 0;
	else if (Page == Routes && (Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up || Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down))
	{
		// Rows of routes, and below them one of levels that are wider.
		const bool bUp = Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up;
		const int32 Levels = FMath::Max(TripRoutes::Levels().Num(), 1), Tiles = N - Levels - HasBare(), Last = (Tiles - 1) / Wide, Bare = HasBare() ? N - 1 : -9; // the switch lies between both, on the right
		if (Selected == Bare) Selected = bUp ? Tiles - 1 : Bare - 1;
		else if (bUp && Selected == Bare - 1) Selected = Bare;
		else if (Selected >= Tiles) { if (bUp) Selected = FMath::Min(Last * Wide + FMath::FloorToInt((Selected - Tiles + .5f) * Wide / Levels), Tiles - 1); }
		else if (bUp) Selected -= Selected >= Wide ? Wide : 0;
		else Selected = Selected / Wide < Last ? FMath::Min(Selected + Wide, Tiles - 1) : Tiles + FMath::Min(FMath::FloorToInt((Selected % Wide + .5f) * Levels / Wide), Levels - 1);
	}
	else if (Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up) { if (bLine && N) Selected = (Selected + N - 1) % N; else if (Selected >= Wide) Selected -= Wide; }
	else if (Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down) { if (bLine && N) Selected = (Selected + 1) % N; else if (Selected + Wide < N) Selected += Wide; else if (N && Selected / Wide < (N - 1) / Wide) Selected = N - 1; }
	else if ((Key == EKeys::F || Key == EKeys::Gamepad_FaceButton_Left) && (Page == Goals || TilesOf(Page)))
	{
		const int32 Many = Page == Goals ? int32(UE_ARRAY_COUNT(TripGarage::GoalFilters)) : TilesOf(Page)->Filters().Num();
		if (Many > 1) { Filter = (Filter + 1) % Many; Selected = FirstRow = 0; Trip.Noise2D("Click"); }
	}
	else if (Key == EKeys::MouseScrollUp || Key == EKeys::MouseScrollDown)
	{
		// A row further, and the same place in it.
		if (Key == EKeys::MouseScrollUp ? Selected >= Wide : Selected / Wide < (N - 1) / Wide) { const int32 By = Key == EKeys::MouseScrollUp ? -1 : 1; Selected = FMath::Min(Selected + By * Wide, N - 1); FirstRow = FMath::Max(FirstRow + By, 0); }
	}
	else if (Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom)
	{
		FTripBook& Book = FTripBook::Get();
		if (bLocked) { Trip.Noise2D("Denied"); return true; }
		if (FTripTilePage* Tiles = TilesOf(Page))
		{
			const TArray<FTripTile> All = Tiles->Tiles(Filter);
			if (All.IsValidIndex(Selected) && !Tiles->Verb(All[Selected]).IsEmpty())
			{
				const bool bTook = Tiles->Take(Trip, All[Selected]);
				Trip.Noise2D(!bTook ? FName("Denied") : Page == Vacation ? TripVacation::ChoiceSound() : FName("TripBuys"));
				if (bTook && Page == Vacation) Selected = 0; // every choice there brings others
			}
			return true;
		}
		if (Page == Routes) { TakeRoute(Trip); return true; }
		const TArray<FTripChoice> All = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Page == Weapons ? Book.Weapons() : Page == Badges ? Book.Badges() : TArray<FTripChoice>();
		if (All.IsValidIndex(Selected) && !All[Selected].bPicked)
		{
			// A locked car that can be paid for is bought first.
			if (Page == Cars && !All[Selected].bOpen && !Book.Buy(FName(*(TEXT("Car.") + All[Selected].Name.ToString())))) { Trip.Noise2D("Denied"); return true; }
			if (Book.Pick(Page == Cars ? "Car" : Page == Drivers ? "Driver" : Page == Badges ? "Badge" : "Weapon", All[Selected].Name))
			{
				if (Page != Drivers) Trip.Noise2D(Page == Cars ? "TripPickCar" : Page == Badges ? "TripPickBadge" : "TripPickWeapon");
				// Cars and drivers say hello, like in the main game's garage.
				if (Page == Cars) TripSigns::Say(&Trip, *FString::Printf(TEXT("pick_car_%02d"), Selected % 10 + 1));
				else if (Page == Drivers && !UDriverVoice::Hello(&Trip, All[Selected].Name)) TripSigns::Say(&Trip, *FString::Printf(TEXT("pick_driver_%02d"), Selected % 10 + 1));
			}
		}
		else Drive(Trip);
	}
	else if (Key == EKeys::SpaceBar || Key == EKeys::Gamepad_Special_Right || Key == EKeys::Gamepad_FaceButton_Top)
	{
		const FTripTilePage* Tiles = TilesOf(Page);
		if (Tiles && !Tiles->CanDriveOff(Filter)) return Press(Trip, EKeys::Enter);
		Drive(Trip);
	}
	else if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right)
	{
		bOpen = false;
		if (!Trip.IsOver() && !Trip.bAtFinish) TripDares::Restore(); // the dare on the road goes on
		// Back to the page it came from. In front of a new trip there is none, so that's the title.
		if (Trip.News.RoundSeconds > 0.f)
		{
			if (!IsStopped(Trip) && !Trip.IsPicking() && !Trip.Journey.IsBetween() && !Settings.IsOpen())
				UGameplayStatics::SetGamePaused(&Trip, false);
			return true;
		}
		Trip.bStopping = true;
		UGameplayStatics::SetGamePaused(&Trip, false);
		UGameplayStatics::OpenLevel(&Trip, TEXT("/Game/Maps/Coast"));
	}
	else return false;
	if (Page != WasPage || Selected != WasSelected) Trip.Noise2D("Click");
	return true;
}

void FTripPages::Paint(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	if (bWaiting) { PaintWaiting(P, Trip, W, H); return; }
	if (Desk.IsOpen())
	{
		// A click only wishes for something, and here nobody is going through the buttons any more.
		if (const FTripMapDesk::EWish Wish = Desk.TakeWish(); Wish != FTripMapDesk::EWish::None) TakeOwnRoute(Trip, Wish == FTripMapDesk::EWish::Drive);
		if (!bOpen) return;
		if (Desk.IsOpen()) { Desk.Paint(P, Trip, Spots, W, H, Now); return; }
	}
	PaintFrame(P, Trip, W, H);
	FString GoodFor;
	if (FTripGoal How; IsLocked(Page, How, GoodFor)) PaintLocked(P, How, GoodFor, W, H);
	else if (const FTripTilePage* Tiles = TilesOf(Page))
	{
		PaintTiles(P, Trip, *Tiles, W, H);
		// Whatever stands on the big sign has been seen.
		if (const TArray<FTripTile> All = Tiles->Tiles(Filter); All.IsValidIndex(Selected) && All[Selected].bNew) for (const TCHAR* Kind : { TripGarage::Pages[Page].Kind, TEXT("Card"), TEXT("Car"), TEXT("Driver") }) { FString Front, Car; FTripBook::Get().Seen(Kind, Page == Shop && All[Selected].Name.ToString().Split(TEXT("."), &Front, &Car) && Front != TEXT("Car") ? FName(*Front) : All[Selected].Name); }
	}
	else if (Page == Routes) PaintRoutes(P, Trip, W, H);
	else if (Page == Goals) PaintGoals(P, Trip, W, H);
	else if (Page == Records) PaintRecords(P, Trip, W, H);
	else PaintChoices(P, Trip, W, H);
	if (const FTripTilePage* Tiles = TilesOf(Page); !Tiles || Tiles->CanDriveOff(Filter)) PaintDrive(P, Trip, W, H);
}
