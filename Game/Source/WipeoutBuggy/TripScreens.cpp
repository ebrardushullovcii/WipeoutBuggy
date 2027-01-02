#include "TripScreens.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Challenges.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "LootScreen.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "TripBook.h"
#include "TripSets.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"

using namespace TripSigns;

namespace
{
	const TCHAR* PageNames[] = { TEXT("Route"), TEXT("Cars"), TEXT("Drivers"), TEXT("First weapon"), TEXT("Badges"), TEXT("Shop"), TEXT("Challenges"), TEXT("Records") };

	/** 1.6 seconds, but 12,000 metres. */
	FString Tally(float V, bool bSmall) { return bSmall ? FString::Printf(TEXT("%.1f"), V) : Number(FMath::FloorToInt(V)); }

	void Hints(const FPainter& P, const FString& Line, float W, float Y) { P.Text(Line, { W * .5f, Y }, EFont::ExtraBold, 26, Cream, EAlign::Center, 4); }
}

// ---------------------------------------------------------------- the garage

void FTripPages::Open(ARoadTrip& Trip, EPage At)
{
	bOpen = true; Page = At; Selected = 0;
	bWaiting = At == Routes && Trip.News.RoundSeconds <= 0.f && FTripSave::Has();
	if (bWaiting) Spots.Focus("GoOn");
	Turn(0);
	UGameplayStatics::SetGamePaused(&Trip, true);
}

int32 FTripPages::Many() const
{
	const FTripBook& Book = FTripBook::Get();
	switch (Page)
	{
	case Routes: return TripRoutes::All().Num() + 1 + TripRoutes::Levels().Num();
	case Cars: return Book.Cars().Num();
	case Drivers: return Book.Drivers().Num();
	case Weapons: return Book.Weapons().Num();
	case Badges: return Book.Badges().Num();
	case Shop: return Book.Shop().Num();
	case Goals: return Book.Goals().Num();
	case Records: case Count: break;
	}
	return 0;
}

int32 FTripPages::Columns() const { return Page == Goals ? 2 : Page == Shop ? 3 : Page == Weapons ? 7 : 5; }

void FTripPages::Turn(int32 Way)
{
	Page = EPage((int32(Page) + Way + int32(Count)) % int32(Count));
	Selected = 0;
	const FTripBook& Book = FTripBook::Get();
	const TArray<FTripChoice> All = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Page == Weapons ? Book.Weapons() : Page == Badges ? Book.Badges() : TArray<FTripChoice>();
	for (int32 i = 0; i < All.Num(); ++i) if (All[i].bPicked) Selected = i;
	if (Page == Routes) for (int32 i = 0; i < TripRoutes::All().Num(); ++i) if (TripRoutes::All()[i].Name == Book.Route()) Selected = i;
}

void FTripPages::Drive(ARoadTrip& Trip)
{
	const FTripBook& Book = FTripBook::Get();
	bOpen = false;
	const FName Gun = Book.Weapon();
	// The trip behind the garage hasn't begun and is the right one already.
	if (Trip.News.RoundSeconds <= 0.f && Trip.Setup.Car == Book.Car() && Trip.Setup.Driver == Book.Driver() && Trip.Journey.Route.Name == Book.Route() && Trip.Journey.Level.Name == Book.Hardness() && Gun == Trip.Meta.FirstGun()) { UGameplayStatics::SetGamePaused(&Trip, false); return; }
	Trip.bGivesUp = true;
	Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());
}

bool FTripPages::Press(ARoadTrip& Trip, const FKey& Key)
{
	if (!bOpen) return false;
	if (bWaiting)
	{
		const bool bLeft = Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left, bRight = Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right;
		if (bLeft || bRight) { Spots.Step(FVector2f(bLeft ? -1.f : 1.f, 0.f)); TripSigns::Say(&Trip, TEXT("ui_hop"), 6); }
		else if (Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::Gamepad_FaceButton_Bottom) Spots.Act();
		else if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right) { TripSigns::Say(&Trip, TEXT("ui_back"), 2); Leave(Trip); }
		return true;
	}
	const int32 N = Many(), Wide = Columns(), WasPage = Page, WasSelected = Selected;
	if (Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder) Turn(-1);
	else if (Key == EKeys::E || Key == EKeys::Tab || Key == EKeys::Gamepad_RightShoulder) Turn(1);
	else if (Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left) Selected = N ? (Selected + N - 1) % N : 0;
	else if (Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right) Selected = N ? (Selected + 1) % N : 0;
	else if (Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up) { if (Selected >= Wide) Selected -= Wide; }
	else if (Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down) { if (Selected + Wide < N) Selected += Wide; else if (N && Selected / Wide < (N - 1) / Wide) Selected = N - 1; }
	else if (Page == Shop && (Key == EKeys::F || Key == EKeys::Gamepad_FaceButton_Left)) { if (FTripBook::Get().Refund()) Trip.Noise2D("XpPickup"); }
	else if (Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom)
	{
		FTripBook& Book = FTripBook::Get();
		if (Page == Shop)
		{
			const TArray<FTripWare> Wares = Book.Shop();
			if (Wares.IsValidIndex(Selected) && Book.Buy(Wares[Selected].Key)) Trip.Noise2D("XpLarge");
			else Trip.Noise2D("Denied");
			Selected = FMath::Clamp(Selected, 0, FMath::Max(Many() - 1, 0));
			return true;
		}
		if (Page == Routes) { TakeRoute(Trip); return true; }
		const TArray<FTripChoice> All = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Page == Weapons ? Book.Weapons() : Page == Badges ? Book.Badges() : TArray<FTripChoice>();
		if (All.IsValidIndex(Selected) && !All[Selected].bPicked)
		{
			// A locked car that can be paid for is bought first.
			if (Page == Cars && !All[Selected].bOpen && !Book.Buy(FName(*(TEXT("Car.") + All[Selected].Name.ToString())))) { Trip.Noise2D("Denied"); return true; }
			if (Book.Pick(Page == Cars ? "Car" : Page == Drivers ? "Driver" : Page == Badges ? "Badge" : "Weapon", All[Selected].Name)) Trip.Noise2D("Trick");
		}
		else Drive(Trip);
	}
	else if (Key == EKeys::SpaceBar || Key == EKeys::Gamepad_Special_Right || Key == EKeys::Gamepad_FaceButton_Top) Drive(Trip);
	else if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right)
	{
		bOpen = false;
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
	const FTripBook& Book = FTripBook::Get();
	const float Mid = W * .5f, Left = Mid - 900.f, Top = 218.f;
	ARoadTrip* T = &Trip;
	if (bWaiting) { PaintWaiting(P, Trip, W, H); return; }
	// A click picks what it's on, and once more takes it, like Enter.
	const auto Tile = [this, T](int32 i, FVector2f At, FVector2f Size) { Spots.Add({ FName(*FString::Printf(TEXT("Tile%d"), i)), At, Size, [this, T, i] { Selected = i; Press(*T, EKeys::Enter); }, true }); };
	P.Fill({ 0, 0 }, { W, H }, Ink.CopyWithNewOpacity(.9f));
	P.Text(TEXT("PACK FOR THE ROAD TRIP"), { Mid, 22 }, EFont::Sign, 62, Mustard, EAlign::Center, 6, 4);
	for (int32 i = 0; i < Count; ++i)
	{
		const FVector2f At(Mid + (i - Count * .5f) * 218.f + 8.f, 118.f);
		P.Plate(i == Page ? EPlate::Mustard : EPlate::Navy, At, { 206, 66 });
		P.Text(PageNames[i], At + FVector2f(103, 17), EFont::Sign, Fit(PageNames[i], EFont::Sign, 24, 166.f), i == Page ? Ink : Cream, EAlign::Center);
		Spots.Add({ FName(*FString::Printf(TEXT("Tab%d"), i)), At, { 206, 66 }, [this, i] { Turn(i - int32(Page)); }, true });
	}
	P.Text(FGameSettings::Get().Caption(EAct::Previous, P.bPad), { Mid - Count * 109.f - 30.f, 134 }, EFont::Black, 30, Cream, EAlign::Center);
	P.Text(FGameSettings::Get().Caption(EAct::Next, P.bPad), { Mid + Count * 109.f + 30.f, 134 }, EFont::Black, 30, Cream, EAlign::Center);

	P.Text(Number(Book.Money()) + TEXT(" gas money"), { Left + 1800.f, 40 }, EFont::Sign, 32, Mustard, EAlign::Right, 4);
	if (Page == Routes) { PaintRoutes(P, Trip, W, H); return; }
	const int32 Wide = Columns();
	if (Page == Shop)
	{
		const TArray<FTripWare> All = Book.Shop();
		const int32 Rows = 6, First = FMath::Clamp(Selected / Wide - Rows / 2, 0, FMath::Max(0, (All.Num() + Wide - 1) / Wide - Rows));
		for (int32 i = First * Wide; i < FMath::Min(All.Num(), (First + Rows) * Wide); ++i)
		{
			const FTripWare& G = All[i];
			const FVector2f At(Left + (i % Wide) * 607.f, Top + (i / Wide - First) * 122.f), Size(586, 110);
			P.Plate(G.IsFull() ? EPlate::Teal : EPlate::Navy, At, Size);
			if (i == Selected) P.FocusRing(At, Size);
			Tile(i, At, Size);
			// Cars have their picture from the garage, and everything else one of its own.
			const FString Key = G.Key.ToString(), Icon = G.Kind == "Car" ? TEXT("car-") + FLootScreen::Icon(FName(*Key.RightChop(4))) : TEXT("shop-") + FLootScreen::Icon(G.Kind == "Tuning" ? FName("Tuning") : G.Key);
			const float In = HasPicture(Icon) ? 112.f : 24.f, Wide1 = G.Kind == "Car" ? 430.f - In : 440.f - In;
			if (In > 24.f) { if (G.Kind == "Car") P.Standing(Icon, At + FVector2f(12, 14), { 92, 82 }, FLinearColor::White); else P.Image(Icon, At + FVector2f(14, 11), { 88, 88 }); }
			P.Text(G.Title, At + FVector2f(In, 12), EFont::Sign, Fit(G.Title, EFont::Sign, 26, Wide1), Mustard);
			Block(P, G.What, At + FVector2f(In, 48), { Wide1, 56 }, EFont::Bold, 20, Cream, EAlign::Left);
			if (G.Kind != "Car") Dots(P, At + FVector2f(562.f - (G.Most - 1) * 19.f - 8.f, 30), G.Level, G.Most);
			P.Text(G.IsFull() ? FString(TEXT("Full")) : Number(G.Price), At + FVector2f(562, 56), EFont::Sign, 30, G.IsFull() ? Cream : G.bCanBuy ? Green : Foam.CopyWithNewOpacity(.55f), EAlign::Right);
		}
		Hints(P, P.bPad ? TEXT("A  Buy      X  Give all upgrades back      Y  Drive      B  Back") : TEXT("Enter  Buy      F  Give all upgrades back      Space  Drive      Esc  Back"), W, H - 72.f);
		return;
	}
	if (Page == Goals)
	{
		const TArray<FTripGoal> All = Book.Goals();
		int32 Done = 0;
		for (const FTripGoal& G : All) Done += G.bDone;
		const int32 Rows = 6, First = FMath::Clamp(Selected / Wide - Rows / 2, 0, FMath::Max(0, (All.Num() + Wide - 1) / Wide - Rows));
		for (int32 i = First * Wide; i < FMath::Min(All.Num(), (First + Rows) * Wide); ++i)
		{
			const FTripGoal& G = All[i];
			const FVector2f At(Left + (i % Wide) * 910.f, Top + (i / Wide - First) * 122.f), Size(890, 110);
			P.Plate(G.bDone ? EPlate::Teal : EPlate::Navy, At, Size);
			if (i == Selected) P.FocusRing(At, Size);
			P.Text(G.Title, At + FVector2f(26, 12), EFont::Sign, Fit(G.Title, EFont::Sign, 29, 380.f), Mustard);
			P.Text(G.Opens, At + FVector2f(864, 16), EFont::ExtraBold, Fit(G.Opens, EFont::ExtraBold, 22, 430.f), Foam, EAlign::Right);
			P.Text(G.What, At + FVector2f(26, 56), EFont::Bold, Fit(G.What, EFont::Bold, 23, G.bDone ? 760.f : 560.f), Cream);
			if (G.bDone) P.Piece(TEXT("check"), At + FVector2f(806, 50), { 44, 44 });
			else
			{
				P.Bar(At + FVector2f(620, 52), { 244, 22 }, G.Now / FMath::Max(G.Need, .001f), Mustard, 8, true);
				P.Text(FString::Printf(TEXT("%s / %s"), *Tally(G.Now, FMath::Frac(G.Need) > .01f), *Tally(G.Need, FMath::Frac(G.Need) > .01f)), At + FVector2f(742, 76), EFont::Bold, 19, Cream, EAlign::Center);
			}
		}
		P.Text(FString::Printf(TEXT("%d of %d done"), Done, All.Num()), { Mid, H - 118.f }, EFont::Sign, 30, Mustard, EAlign::Center, 4);
		Hints(P, P.bPad ? TEXT("D-pad  Browse      A  Drive      B  Back") : TEXT("Arrows  Browse      Enter  Drive      Esc  Back"), W, H - 64.f);
		return;
	}
	if (Page == Records)
	{
		const TArray<FTripRecord> All = Book.Records();
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const FVector2f At(Left + (i % 2) * 910.f, Top + (i / 2) * 84.f);
			P.Plate(EPlate::Navy, At, { 890, 74 });
			P.Text(All[i].Title, At + FVector2f(28, 19), EFont::Bold, Fit(All[i].Title, EFont::Bold, 28, 500.f), Cream);
			P.Text(All[i].Value, At + FVector2f(862, 17), EFont::Sign, Fit(All[i].Value, EFont::Sign, 32, 320.f), All[i].bNew ? Green : All[i].bNone ? Foam.CopyWithNewOpacity(.5f) : Mustard, EAlign::Right);
		}
		Hints(P, P.bPad ? TEXT("A  Drive      B  Back") : TEXT("Enter  Drive      Esc  Back"), W, H - 64.f);
		return;
	}

	const TArray<FTripChoice> All = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Page == Badges ? Book.Badges() : Book.Weapons();
	const float Grid = 1260.f, Space = 14.f, TileW = (Grid - Space * (Wide - 1)) / Wide, High = Page == Weapons ? 154.f : 216.f;
	const int32 Rows = FMath::FloorToInt((H - Top - 160.f) / (High + Space)), First = FMath::Clamp(Selected / Wide - Rows / 2, 0, FMath::Max(0, (All.Num() + Wide - 1) / Wide - Rows));
	const auto Face = [this](const FPainter& Q, const FTripChoice& C, FVector2f At, FVector2f Box)
	{
		const FLinearColor Tint = C.bOpen ? FLinearColor::White : FLinearColor(.16f, .18f, .2f, .8f);
		if (Page == Cars) { Q.Standing(C.Name == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(C.Name), At, Box, Tint); return; }
		const float S = FMath::Min(Box.X, Box.Y);
		const FVector2f Corner = At + (Box - FVector2f(S, S)) * .5f;
		if (C.Name.IsNone()) Q.Star(Corner + FVector2f(S, S) * .5f, S * .4f, Mustard);
		else if (const FTripSet* Set = Page == Badges ? FTripSets::Find(C.Name) : nullptr)
		{
			// A badge is a disc in the set's color with its first weapon on it.
			Q.Circle(Corner + FVector2f(S, S) * .5f, S * .5f, C.bOpen ? Set->Color : Tint);
			Q.Image(FLootScreen::Icon(Set->Members[0]), Corner + FVector2f(S, S) * .17f, { S * .66f, S * .66f }, Tint);
		}
		else Q.Image(Page == Drivers ? FChallenges::Icon(C.Name) : FLootScreen::Icon(C.Name), Corner, { S, S }, Tint);
	};
	for (int32 i = First * Wide; i < FMath::Min(All.Num(), (First + Rows) * Wide); ++i)
	{
		const FTripChoice& C = All[i];
		const FVector2f At(Left + (i % Wide) * (TileW + Space), Top + (i / Wide - First) * (High + Space)), Size(TileW, High);
		P.Plate(C.bPicked ? EPlate::Teal : EPlate::Navy, At, Size);
		if (i == Selected) P.FocusRing(At, Size);
		Tile(i, At, Size);
		Face(P, C, At + FVector2f(16, 12), { TileW - 32, High - 62 });
		P.Text(C.Title, At + FVector2f(TileW * .5f, High - 42), EFont::ExtraBold, Fit(C.Title, EFont::ExtraBold, 22, TileW - 24), C.bOpen ? Cream : Foam.CopyWithNewOpacity(.6f), EAlign::Center);
		if (!C.bOpen) P.Image(TEXT("lock"), At + FVector2f(TileW * .5f - 36, High * .5f - 60), { 72, 72 });
		if (C.bPicked) P.Piece(TEXT("check"), At + FVector2f(TileW - 46, 8), { 38, 38 });
	}
	// What is the closest to being done, so there is always a reason for one more.
	const TArray<FTripGoal> Next = Book.Next(3);
	for (int32 i = 0; i < Next.Num(); ++i)
	{
		const FTripGoal& G = Next[i];
		const FVector2f At(Left + i * 607.f, H - 152.f), Size(586, 76);
		P.Plate(EPlate::Navy, At, Size);
		P.Text(G.What, At + FVector2f(22, 11), EFont::Bold, Fit(G.What, EFont::Bold, 22, 330.f), Cream);
		P.Bar(At + FVector2f(22, 45), { 330, 14 }, G.Now / FMath::Max(G.Need, .001f), Mustard, 6, true);
		P.Text(G.Opens, At + FVector2f(564, 25), EFont::Sign, Fit(G.Opens, EFont::Sign, 24, 190.f), Mustard, EAlign::Right);
	}
	if (!All.IsValidIndex(Selected)) return;
	const FTripChoice& C = All[Selected];
	const FVector2f Side(Left + Grid + 24.f, Top);
	const float Room = 1800.f - Grid - 24.f, Tall = H - Top - 160.f;
	const bool bCar = Page == Cars;
	const float Name = bCar ? 222.f : 282.f, Says = Name + 62.f; // a car needs the room for its bars
	P.Plate(EPlate::Cream, Side, { Room, Tall });
	Face(P, C, Side + FVector2f(30, 28), { Room - 60, bCar ? 186.f : 242.f });
	P.Text(C.Title, Side + FVector2f(Room * .5f, Name), EFont::Sign, Fit(C.Title, EFont::Sign, 44, Room - 60), Navy, EAlign::Center);
	Block(P, C.What, Side + FVector2f(34, Says), { Room - 68, bCar ? 128.f : C.bOpen ? Tall - Says - 38.f : 140.f }, EFont::Bold, bCar ? 24 : 26, Ink, EAlign::Center);
	if (const FDataRow* Row = bCar ? FGameData::Get().Table(TEXT("cars")).Find(C.Name) : nullptr)
	{
		struct FMeasure { const TCHAR* Title; FName Of; float Least, Most; };
		static const FMeasure Bars[] = { { TEXT("Speed"), "TopSpeed", 8.f, 17.5f }, { TEXT("Pull"), "Acceleration", 3.f, 10.f }, { TEXT("Health"), "Health", 30.f, 120.f }, { TEXT("Ramming"), "RamDamage", 0.f, 60.f } };
		float Y = Says + 138.f, More = 1.f;
		TripTables::Read(TEXT("trip_cars.csv"), [&](const FDataRow& R) { if (R.Name("Name") == C.Name) More = R.Num("Health"); });
		for (const FMeasure& B : Bars)
		{
			P.Text(B.Title, Side + FVector2f(40, Y - 5), EFont::ExtraBold, 22, Navy);
			P.Bar(Side + FVector2f(170, Y), { Room - 210, 18 }, FMath::Clamp(FMath::Pow((Row->Num(B.Of) * (B.Of == "Health" ? More : 1.f) - B.Least) / (B.Most - B.Least), B.Least > 0.f ? 1.f : .5f), .05f, 1.f), Teal, 7, true);
			Y += 30.f;
		}
	}
	if (!C.bOpen)
	{
		P.Text(TEXT("Locked"), Side + FVector2f(Room * .5f, bCar ? 542.f : 506.f), EFont::Sign, 28, DarkRed, EAlign::Center);
		Block(P, C.How, Side + FVector2f(34, bCar ? 578.f : 546.f), { Room - 68, bCar ? 34.f : 62.f }, EFont::ExtraBold, bCar ? 22 : 24, Ink, EAlign::Center);
		if (Page == Cars)
		{
			const TArray<FTripWare> Wares = Book.Shop();
			const FName Key(*(TEXT("Car.") + C.Name.ToString()));
			if (const FTripWare* Ware = Wares.FindByPredicate([Key](const FTripWare& X) { return X.Key == Key; }))
				P.Text(FString::Printf(TEXT("or buy it for %s"), *Number(Ware->Price)), Side + FVector2f(Room * .5f, 610), EFont::ExtraBold, 22, Ware->bCanBuy ? Teal : DarkRed, EAlign::Center);
		}
		P.Bar(Side + FVector2f(50, Tall - 52), { Room - 100, 24 }, C.Now / FMath::Max(C.Need, .001f), Mustard, 8, true);
	}
	Hints(P, C.bPicked ? (P.bPad ? TEXT("A  Drive      D-pad  Browse      B  Back") : TEXT("Enter  Drive      Arrows  Browse      Esc  Back")) : C.bOpen ? (P.bPad ? TEXT("A  Pick      Y  Drive      B  Back") : TEXT("Enter  Pick      Space  Drive      Esc  Back")) : (P.bPad ? TEXT("Y  Drive      B  Back") : TEXT("Space  Drive      Esc  Back")), W, H - 72.f);
}
