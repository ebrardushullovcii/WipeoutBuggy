// The pages of the garage that are a shelf of cards: cars, drivers, first weapons and badges from FTripBook, and every FTripTilePage. TripGarageLook.cpp paints them.
#include "TripExtras.h"
#include "Challenges.h"
#include "GameData.h"
#include "MenuKit.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripGarageLook.h"
#include "TripScreens.h"
#include "TripSets.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TripTrims.h"

using namespace TripSigns;

void FTripPages::PaintTiles(const FPainter& P, ARoadTrip& Trip, const FTripTilePage& Of, float W, float H)
{
	const TArray<FTripTile> All = Of.Tiles(Filter);
	const TArray<FString> Filters = Of.Filters();
	Selected = FMath::Clamp(Selected, 0, FMath::Max(All.Num() - 1, 0));
	const float Room = TripGarage::Room(W);
	float Y = TripGarage::Top;
	if (Filters.Num() > 1) Y += PaintFilters(P, Filters, { 34, Y }, Room);
	// Most pages say in their tab how far one is. What doesn't fit there stands below the cards.
	const FString Line = Page == Shop || Page == Ranks || Page == Album ? FString() : Of.Line();
	if (ARoadTrip* T = &Trip; Of.Draw(P, Filter, Selected, { 34, Y }, { Room, H - Y - 40.f }, [&](int32 i, FVector2f At, FVector2f Size) { Spots.Add({ FName(*FString::Printf(TEXT("Tile%d"), i)), At, Size, [this, T, i] { Selected = i; Press(*T, EKeys::Enter); }, true }); }))
	{
		if (All.IsValidIndex(Selected)) PaintSide(P, Trip, All[Selected], Of.Verb(All[Selected]), W, H);
		return;
	}
	PaintShelf(P, Trip, All, { 34, Y }, { Room, H - Y - (Line.IsEmpty() ? 40.f : 86.f) });
	if (!Line.IsEmpty()) MenuKit::Fitted(P, Line, { 38, H - 70.f }, Room - 8.f, EFont::ExtraBold, 29, Cream, EAlign::Left, 5);
	if (All.IsValidIndex(Selected)) PaintSide(P, Trip, All[Selected], Of.Verb(All[Selected]), W, H);
}

/** On the page of car stuff the real car stands beside the tiles, with the thing that is looked at on it. It's a single picture, so it costs nothing while nobody moves on. */
void FTripPages::ShowModel(ARoadTrip& Trip)
{
	static const FName None;
	const FTripTilePage* Of = bOpen && (Page == Trims || (Page == Freight && Filter == 0)) ? TilesOf(Page) : nullptr;
	if (!Of) { if (!ModelOf.IsNone()) { ModelOf = None; Model.Prepare(nullptr, None, None, false); } return; }
	const TArray<FTripTile> All = Of->Tiles(Filter);
	const FName Look = All.IsValidIndex(Selected) ? All[Selected].Name : None;
	const FTripBook& Book = FTripBook::Get();
	FTitleCar::FDress Dress = TripTrims::Picture(Look);
	// Whoever runs through the tiles doesn't get a car built for each of them.
	if (Dress.Key != ModelOf) { ModelOf = Dress.Key; ModelAt = Now; }
	if (Now - ModelAt > .12) Model.Prepare(Trip.GetWorld(), Book.Car(), Book.Driver(), Dress);
	bModel = Now - ModelAt > .12;
}

void FTripPages::PaintChoices(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	const FTripBook& Book = FTripBook::Get();
	const TArray<FTripChoice> Can = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Page == Badges ? Book.Badges() : Book.Weapons();
	const bool bCar = Page == Cars;
	TArray<FTripTile> All;
	for (const FTripChoice& C : Can)
	{
		FTripTile T;
		T.Name = C.Name; T.Title = C.Title; T.What = C.What; T.How = C.How; T.Now = C.Now; T.Need = C.Need; T.bOpen = C.bOpen; T.bPicked = C.bPicked; T.bCar = bCar;
		T.bNew = !C.bPicked && Book.IsNew(TripGarage::Pages[Page].Kind, C.Name);
		if (bCar) T.Icon = TripGarage::CarPicture(C.Name);
		else if (const FTripSet* Set = Page == Badges ? FTripSets::Find(C.Name) : nullptr) { T.Icon = FLootScreen::Icon(Set->Members[0]); T.Color = Set->Color; T.bDisc = true; } // a disc in the set's color with its first weapon on it
		else if (!C.Name.IsNone()) T.Icon = Page == Drivers ? FChallenges::Icon(C.Name) : FLootScreen::Icon(C.Name);
		All.Add(T);
	}
	const float Room = TripGarage::Room(W);
	PaintShelf(P, Trip, All, { 34, TripGarage::Top }, { Room, H - TripGarage::Top - 190.f });
	if (Exists(Goals)) PaintNext(P, { 34, H - 168.f }, Room);
	if (!All.IsValidIndex(Selected)) return;
	FTripTile& C = All[Selected];
	FTripBook::Get().Seen(TripGarage::Pages[Page].Kind, C.Name);
	FString Verb = C.bPicked || !C.bOpen ? FString() : Page == Cars ? TEXT("Take this car") : Page == Drivers ? TEXT("Take along") : Page == Badges ? C.Name.IsNone() ? TEXT("Wear none") : TEXT("Wear it") : TEXT("Put it on the roof");
	if (!bCar) { PaintSide(P, Trip, C, Verb, W, H); return; }
	if (!C.bOpen)
	{
		const TArray<FTripWare> Wares = Book.Shop();
		const FName Key(*(TEXT("Car.") + C.Name.ToString()));
		if (const FTripWare* Ware = Wares.FindByPredicate([Key](const FTripWare& X) { return X.Key == Key; })) { Verb = FString::Printf(TEXT("Or buy it for %s"), *Number(Ware->Price)); C.bFaint = !Ware->bCanBuy; }
	}
	PaintSide(P, Trip, C, Verb, W, H, 132.f, [&P, &C](FVector2f At, float Wide)
	{
		const FDataRow* Row = FGameData::Get().Table(TEXT("cars")).Find(C.Name);
		if (!Row) return;
		struct FMeasure { const TCHAR* Title; FName Of; float Least, Most; };
		static const FMeasure Bars[] = { { TEXT("Speed"), "TopSpeed", 8.f, 17.5f }, { TEXT("Pull"), "Acceleration", 3.f, 10.f }, { TEXT("Health"), "Health", 30.f, 120.f }, { TEXT("Ramming"), "RamDamage", 0.f, 60.f } };
		float More = 1.f;
		TripTables::Read(TEXT("trip_cars.csv"), [&](const FDataRow& R) { if (R.Name("Name") == C.Name) More = R.Num("Health"); });
		for (const FMeasure& B : Bars)
		{
			const float Is = FMath::Clamp(FMath::Pow((Row->Num(B.Of) * (B.Of == "Health" ? More : 1.f) - B.Least) / (B.Most - B.Least), B.Least > 0.f ? 1.f : .5f), .05f, 1.f);
			P.Text(B.Title, At + FVector2f(0, -3), EFont::ExtraBold, 25, Cream);
			// Ten lights instead of a bar, because it's only about more and less.
			const float X = 128.f, Each = (Wide - X) / 10.f;
			for (int32 i = 0; i < 10; ++i) P.Fill(At + FVector2f(X + i * Each, 3), { Each - 5.f, 20 }, i < FMath::RoundToInt(Is * 10.f) ? Mustard : Ink, 5);
			At.Y += 32.f;
		}
	});
}
