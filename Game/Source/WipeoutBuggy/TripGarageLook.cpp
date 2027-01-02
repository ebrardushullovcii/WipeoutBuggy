// How every page of the garage looks: the land of the chosen route behind it, four parts with their pages on top, cards to choose from at the left,
// the one that is looked at on a plate at the right, and one big sign for driving off. It is the same order as on the islands of Tower Defense and the maps of the main game.
#include "TripGarageLook.h"
#include "TripHabits.h"
#include "Challenges.h"
#include "GameSettings.h"
#include "InputCoreTypes.h"
#include "MenuKit.h"
#include "RoadTrip.h"
#include "TripAlbum.h"
#include "TripExtras.h"
#include "TripRecipes.h"
#include "TripRoute.h"
#include "TripBossPhotos.h"
#include "TripScrapbook.h"
#include "TripScreens.h"
#include "TripSets.h"
#include "TripSigns.h"
#include "TripTabs.h"
#include "TripTrims.h"
#include "TripFreight.h"

using namespace TripSigns;

namespace
{
	/** What nobody has yet is only its dark shape. */
	const FLinearColor Shape(.03f, .055f, .09f);
	const FLinearColor Dim = Hex(0x9DB0C0);
	constexpr int32 Lifts = 48;
	MenuKit::FSpring Lift[Lifts], Grows;
	MenuKit::FScene Scene;
	FName PopFor;
	const FKeyName GoKey{ TEXT("Space"), TEXT("Y") }, OtherKey{ TEXT("F"), TEXT("X") };

	/** The picture of something, or a disc with a star on it. */
	void Face(const FPainter& P, const FTripTile& T, FVector2f At, FVector2f Box)
	{
		const bool bHas = T.bOpen && !T.bHidden;
		const FLinearColor Tint = bHas ? FLinearColor::White : Shape;
		const float S = FMath::Min(Box.X, Box.Y);
		const FVector2f Mid = At + Box * .5f;
		if (!T.Icon.IsEmpty() && HasPicture(T.Icon))
		{
			if (T.Icon.StartsWith(TEXT("trip-"))) { const FVector2f Size(FMath::Min(Box.X, S * 1.5f), S * .9f); P.Fill(Mid - Size * .5f - FVector2f(4, 4), Size + FVector2f(8, 8), Cream, 8); MenuKit::Photo(P, T.Icon, Mid - Size * .5f, Size, 1.f, { .5f, .5f }, bHas ? FLinearColor::White : FLinearColor(.12f, .16f, .22f)); return; }
			if (T.bDisc) { P.Circle(Mid, S * .46f, bHas ? T.Color : Hex(0x48647C), S * .03f, Ink); P.Image(T.Icon, Mid - FVector2f(S, S) * .33f, { S * .66f, S * .66f }, Tint); return; }
			P.Standing(T.Icon, At, Box, Tint);
			return;
		}
		P.Circle(Mid, S * .44f, bHas ? T.Color : Hex(0x48647C), S * .035f, Ink);
		if (T.bHidden) P.Text(TEXT("?"), Mid - FVector2f(0.f, S * .36f), EFont::Sign, S * .5f, Dim, EAlign::Center);
		else P.Star(Mid, S * .26f, bHas ? Mustard : Dim.CopyWithNewOpacity(.6f));
	}

	/** What a tab says about its page. The book is asked for it only now and then, because adding it all up takes a while. */
	struct FTabSays { FString Icon, Line, Photo; FLinearColor Color = Teal; bool bDisc = false; int32 New = 0; };
}

FString TripGarage::PictureOf(FName Land)
{
	// Its own picture, as it looks on a trip, or else the one of the map.
	if (const FString Own = TEXT("trip-") + Land.ToString().ToLower(); HasPicture(Own)) return Own;
	return Land == "Coast" ? FString(TEXT("overview")) : TEXT("map-") + Land.ToString().ToLower();
}

FString TripGarage::CarPicture(FName Car) { return Car == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(Car); }

float FTripPages::In(float After, float Long) const { return MenuKit::Come(float(Now - TurnedAt), After, Long, FGameSettings::Live.bCalm); }

int32 FTripPages::FirstShown(int32 Row, int32 Rows, int32 Whole)
{
	FirstRow = FMath::Clamp(FirstRow, FMath::Max(Row - Rows + 1, 0), Row);
	return FirstRow = FMath::Clamp(FirstRow, 0, FMath::Max(Whole - Rows, 0));
}

void FTripPages::PaintFrame(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	const FTripBook& Book = FTripBook::Get();
	const TArray<FTripRoute>& Routes = TripRoutes::All();
	// On its own page the route that is looked at, and everywhere else the one the trip goes.
	const FTripRoute& Goes = Page == EPage::Routes && Routes.IsValidIndex(Selected) ? Routes[Selected] : TripRoutes::Route(Book.Route());
	Scene.Show(TripGarage::PictureOf(Goes.Lands.Num() > 7 || Goes.Opens == "All" ? Goes.End : Goes.Start), Now);
	FPainter Q = P;
	Scene.Paint(Q, { W, H }, Now, Page != EPage::Routes, Page == EPage::Routes ? .14f : .36f, FGameSettings::Live.bCalm);
	P.Layer = Q.Layer;
	MenuKit::ShadeDown(P, { 0, 0 }, { W, 260 }, .62f, 0.f);

	// Keys move from card to card, and the mouse may be on anything. Whoever has touched neither yet is on the card.
	if (Spots.Current.IsNone() || bKeys) Spots.Focus(FName(*FString::Printf(TEXT("Tile%d"), Selected)));
	ARoadTrip* T = &Trip;
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Back);
	Button(P, Spots, "Back", EPlate::Cream, { 30, 24 }, { 240, 66 }, TEXT("Back"), 26, [this, T] { Say(T, TEXT("ui_back"), 2); Press(*T, EKeys::Escape); }, &Key, true);
	if (Exists(Shop) || Book.Money() > 0) MenuKit::Purse(P, W - 30.f, 16.f, FString(), Number(Book.Money()), TEXT("gas"), TEXT("money"), [](const FPainter& On, FVector2f Mid, float R) { Gas(On, Mid, R); });
	PaintTabs(P, Trip, W);
}

float FTripPages::Landed(ARoadTrip& Trip, int32 Of, int32 Order)
{
	double* Since = Landing.Find(Of);
	if (!Since) return 1.f;
	if (*Since == 0.) *Since = Now + .35 + .3 * Order;
	const float T = float(Now - *Since) / .6f, Last = float(Now - Dt - *Since) / .6f;
	if (T >= .5f && Last < .5f) Trip.Noise2D("TripPickBadge");
	return FMath::Clamp(FGameSettings::Live.bCalm && T > 0.f ? 1.f : T, 0.f, 1.f);
}

/** Four parts, and below them the pages of the open one: each says what is picked there or how far one is. A red number says how much is new. */
void FTripPages::PaintTabs(const FPainter& P, ARoadTrip& Trip, float W)
{
	static const TCHAR* const Parts[] = { TEXT("Drive"), TEXT("Specials"), TEXT("Grow"), TEXT("Collect") };
	static FTabSays Says[Count];
	static double AskedAt = -100.;
	static int32 AskedFor = -1;
	static float PartNew[4];
	const FTripBook& Book = FTripBook::Get();
	const int32 Part = TripGarage::Pages[Page].Part;
	if (const int32 For = Page * 1000 + Filter; FMath::Abs(Now - AskedAt) > .25 || For != AskedFor)
	{
		AskedAt = Now; AskedFor = For;
		for (float& New : PartNew) New = 0;
		for (int32 k = 0; k < Count; ++k)
		{
			FTabSays& S = Says[k] = FTabSays();
			if (!Exists(EPage(k))) continue;
			S.New = NewOn(EPage(k)); PartNew[TripGarage::Pages[k].Part] += S.New;
			if (TripGarage::Pages[k].Part != Part) continue;
			S.Icon = TripGarage::Pages[k].Icon;
			FTripGoal How; FString GoodFor;
			if (IsLocked(EPage(k), How, GoodFor)) { S.Icon = TEXT("lock"); S.Line = TEXT("Locked"); continue; }
			const auto Picked = [&S](const TArray<FTripChoice>& All) { FName Is; for (const FTripChoice& C : All) if (C.bPicked) { S.Line = C.Title; Is = C.Name; } return Is; };
			switch (k)
			{
			case Routes: S.Line = TripRoutes::Route(Book.Route()).Title; S.Photo = TripGarage::PictureOf(TripRoutes::Route(Book.Route()).Start); break;
			case Cars: S.Icon = TripGarage::CarPicture(Picked(Book.Cars())); break;
			case Drivers: S.Icon = FChallenges::Icon(Picked(Book.Drivers())); break;
			case Weapons: { const FName Gun = Picked(Book.Weapons()); S.Icon = Gun.IsNone() ? FString(TEXT("roof-rack")) : FLootScreen::Icon(Gun); break; }
			case Badges: if (const FTripSet* Set = FTripSets::Find(Picked(Book.Badges()))) { S.Icon = FLootScreen::Icon(Set->Members[0]); S.Color = Set->Color; S.bDisc = true; } break;
			case Goals: { int32 Done = 0, All = 0; for (const FTripGoal& G : Book.Goals()) { Done += G.bDone; ++All; } S.Line = FString::Printf(TEXT("%d of %d done"), Done, All); break; }
			case Shop: case Ranks: case Album: if (const FTripTilePage* Tiles = TilesOf(EPage(k))) S.Line = Tiles->Line(); break;
			case Freight: if (const TripFreight::FPiece* F = TripFreight::Find(TripFreight::Picked())) { S.Line = TEXT("Packed"); S.Icon = F->Icon; } else S.Line = TEXT("3 offers"); break;
			case Trims: S.Line = FString::Printf(TEXT("%d of %d"), TripTrims::Owned(), TripTrims::All().Num()); break;
			case Habits: S.Line = TripHabits::HowManyOn() ? FString::Printf(TEXT("%d on"), TripHabits::HowManyOn()) : FString::Printf(TEXT("%d of 12 turns"), TripHabits::TurnsWon()); break;
			case Scrapbook: S.Line = FString::Printf(TEXT("%d of %d found"), TripScrapbook::LettersAnswered() + TripScrapbook::PlatesFound() + TripRecipes::Found() + TripBossPhotos::Taken(), TripScrapbook::Letters().Num() + TripScrapbook::Plates().Num() * TripScrapbook::PlateLevels + TripRecipes::All().Num() + TripBossPhotos::Most()); break;
			default: S.Line = TripGarage::Pages[k].About; break;
			}
		}
	}

	const float Mid = W * .5f;
	const float PartWide = FMath::Min((W - 580.f) / 4.f, 275.f); // between Back and the money, close enough to Back for the arrow keys
	TArray<int32, TInlineAllocator<4>> There;
	for (int32 i = 0; i < 4; ++i) if (FirstIn(i) != Count) There.Add(i);
	// On the first day there is only one part, so its name would say nothing.
	if (There.Num() < 2) { P.Text(TripGarage::Pages[Page].About, { Mid, 24.f }, EFont::Sign, 46, Mustard, EAlign::Center, 6); There.Reset(); }
	for (int32 n = 0; n < There.Num(); ++n)
	{
		const int32 i = There[n];
		const FName Id(*FString::Printf(TEXT("Part%d"), i));
		const FVector2f At(Mid + (n - There.Num() * .5f) * PartWide + 6.f, 22.f), Size(PartWide - 12.f, 70);
		const FPainter Q = P.Group(At, Size, Spots.Is(Id) && i != Part ? 1.04f : 1.f);
		if (Spots.Is(Id)) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(i == Part ? EPlate::Mustard : EPlate::Navy, { 0, 0 }, Size);
		MenuKit::Fitted(Q, Parts[i], { Size.X * .5f, 13 }, Size.X - 44.f, EFont::Sign, 34, i == Part ? Ink : Cream, EAlign::Center);
		MenuKit::News(Q, { Size.X - 12.f, 12.f }, int32(PartNew[i]), Now, FGameSettings::Live.bCalm);
		P.Layer = Q.Layer;
		Spots.Add({ Id, At, Size, [this, i] { if (TripGarage::Pages[Page].Part != i) TurnTo(Exists(LastIn[i]) ? LastIn[i] : FirstIn(i)); }, true });
	}

	TArray<int32, TInlineAllocator<16>> Here;
	for (int32 k = 0; k < Count; ++k) if (TripGarage::Pages[k].Part == Part && Exists(EPage(k))) Here.Add(k);
	// An empty place says that there is more to come here.
	if (Here.Num() < 8 && TripTabs::IsMore(Part)) Here.Add(Count);
	int32 Order = 0;
	const FKeyName Back = FGameSettings::Get().Hint(EAct::Previous), Next = FGameSettings::Get().Hint(EAct::Next);
	const float KB = FPainter::KeyWidth(Back, P.bPad), KN = FPainter::KeyWidth(Next, P.bPad), Space = 10.f;
	const float Each = FMath::Min((W - 68.f - KB - KN - 24.f + Space) / Here.Num(), 380.f), Wide = Each * Here.Num() - Space;
	float X = Mid - Wide * .5f;
	P.Key(Back, { X - KB - 12.f, 133.f });
	P.Key(Next, { X + Wide + 12.f, 133.f });
	for (const int32 k : Here)
	{
		if (k == Count)
		{
			const FPainter Q = P.Group({ X, 112.f }, { Each - Space, 84.f }).Faded(.8f);
			Q.Fill({ 0, 0 }, { Each - Space, 84.f }, Ink.CopyWithNewOpacity(.55f), 16);
			Q.Text(TEXT("?"), { 44, 12 }, EFont::Sign, 42, Mustard, EAlign::Center);
			MenuKit::Fitted(Q, TEXT("Comes with more trips"), { 78, 28 }, Each - Space - 92.f, EFont::ExtraBold, 24, Cream);
			P.Layer = Q.Layer;
			continue;
		}
		const bool bCame = Landing.Contains(k);
		const float Down = Landed(Trip, k, bCame ? Order++ : 0);
		const FTabSays& S = Says[k];
		const FName Id(*FString::Printf(TEXT("Tab%d"), k));
		const FVector2f At(X, 112.f), Size(Each - Space, 84.f);
		const bool bHere = k == Page;
		X += Each;
		if (Down <= 0.f) continue;
		float Y = 0.f, Angle = 0.f;
		if (Down < 1.f) Drop(Down, Y, Angle);
		const FPainter Q = P.Group(At + FVector2f(0.f, Y * .4f), Size, Spots.Is(Id) && !bHere ? 1.03f : 1.f, Angle);
		if (Spots.Is(Id)) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(bHere ? EPlate::Mustard : EPlate::Navy, { 0, 0 }, Size);
		if (!S.Photo.IsEmpty()) { Q.Fill({ 13, 15 }, { 62, 54 }, bHere ? Ink : Cream, 8); MenuKit::Photo(Q, S.Photo, { 16, 18 }, { 56, 48 }); }
		else if (S.bDisc) { Q.Circle({ 44, 42 }, 29.f, S.Color, 3.f, Ink); Q.Image(S.Icon, { 24, 22 }, { 40, 40 }); }
		else Q.Standing(S.Icon, { 12, 9 }, { 64, 64 });
		const float Left = 86.f, Long = Size.X - Left - 16.f;
		MenuKit::Fitted(Q, TripGarage::Pages[k].Title, { Left, 11 }, Long, EFont::Sign, 27, bHere ? Ink : Cream);
		MenuKit::Fitted(Q, S.Line, { Left, 45 }, Long, EFont::ExtraBold, 24, bHere ? Ink : Mustard);
		if (bCame) MenuKit::Tag(Q, { Size.X + 8.f, -25.f }, TEXT("New"), EPlate::Mustard, FString(), true, 22, EAlign::Right);
		else MenuKit::News(Q, { Size.X - 8.f, 10.f }, S.New, Now, FGameSettings::Live.bCalm);
		P.Layer = Q.Layer;
		Spots.Add({ Id, At, Size, [this, k] { TurnTo(EPage(k)); }, true });
	}
}

void FTripPages::PaintDrive(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	ARoadTrip* T = &Trip;
	const FTripBook& Book = FTripBook::Get();
	const bool bOut = Trip.News.RoundSeconds > 0.f && !Trip.IsOver() && !Trip.bAtFinish, bOn = Spots.Is("Drive");
	const FVector2f At(W - 590.f, H - 134.f), Size(TripGarage::Plate, 104.f);
	const FPainter Q = P.Group(At, Size, bOn ? 1.03f : 1.f);
	if (bOn) Q.FocusRing({ 0, 0 }, Size);
	Q.Plate(EPlate::Mustard, { 0, 0 }, Size);
	const float KW = FPainter::KeyWidth(GoKey, P.bPad);
	Q.Standing(TripGarage::CarPicture(Book.Car()), { 22, 12 }, { 120, 78 });
	MenuKit::Fitted(Q, bOut ? TEXT("Start a new trip") : TEXT("Drive off"), { 158, 12 }, Size.X - 158.f - KW - 44.f, EFont::Sign, 42, Ink);
	MenuKit::Fitted(Q, TripRoutes::Route(Book.Route()).Title + TEXT(", ") + TripRoutes::Level(Book.Hardness()).Title.ToLower(), { 160, 62 }, Size.X - 160.f - KW - 44.f, EFont::ExtraBold, 25, Ink);
	Q.Key(GoKey, { Size.X - KW - 24.f, 31.f });
	P.Layer = Q.Layer;
	Spots.Add({ "Drive", At, Size, [this, T] { Press(*T, EKeys::SpaceBar); }, true });
}

float FTripPages::PaintFilters(const FPainter& P, const TArray<FString>& Names, FVector2f At, float Room)
{
	const float KW = P.Key(OtherKey, At + FVector2f(0, 4)) + 12.f, Each = FMath::Min((Room - KW + 8.f) / Names.Num(), 230.f);
	P.Fill(At + FVector2f(KW - 6.f, -5.f), { Each * Names.Num() + 4.f, 58.f }, Ink.CopyWithNewOpacity(.72f), 15);
	for (int32 i = 0; i < Names.Num(); ++i)
	{
		const FName Id(*FString::Printf(TEXT("Only%d"), i));
		const FVector2f B = At + FVector2f(KW + i * Each, 0.f), Size(Each - 8.f, 48.f);
		if (i == Filter) P.Fill(B, Size, Mustard, 11); else if (Spots.Is(Id)) P.Fill(B, Size, NavyLight, 11);
		MenuKit::Fitted(P, Names[i], B + FVector2f(Size.X * .5f, 8.f), Size.X - 18.f, EFont::ExtraBold, 26, i == Filter ? Ink : Cream, EAlign::Center);
		Spots.Add({ Id, B, Size, [this, i] { Filter = i; Selected = 0; FirstRow = 0; TurnedAt = Now; }, true });
	}
	return 66.f;
}

void FTripPages::PaintShelf(const FPainter& P, ARoadTrip& Trip, const TArray<FTripTile>& All, FVector2f At, FVector2f Room)
{
	ShelfWide = Room.X;
	constexpr float Space = 13.f;
	const int32 Wide = Columns(), Whole = (All.Num() + Wide - 1) / Wide;
	const float TileW = (Room.X - Space * (Wide - 1)) / Wide, Best = FMath::Clamp(TileW * .98f, 176.f, 236.f);
	const int32 Rows = FMath::Max(FMath::RoundToInt((Room.Y + Space) / (Best + Space)), 1);
	const float High = FMath::Min((Room.Y + Space) / Rows - Space, TileW * 1.1f);
	const int32 First = FirstShown(Selected / Wide, Rows, Whole);
	ARoadTrip* T = &Trip;
	for (int32 i = First * Wide; i < FMath::Min(All.Num(), (First + Rows) * Wide); ++i)
	{
		const FTripTile& C = All[i];
		const int32 k = i - First * Wide;
		const bool bHere = i == Selected, bHas = C.bOpen && !C.bHidden;
		const float Up = Lift[k % Lifts].To(bHere ? 1.f : 0.f, Dt), Come = In(.012f * (k % Wide) + .03f * (k / Wide));
		const FVector2f Size(TileW, High), Spot = At + FVector2f((i % Wide) * (TileW + Space), (i / Wide - First) * (High + Space));
		const FPainter Q = P.Group(Spot + FVector2f(0.f, (1.f - Come) * 46.f), Size, 1.f + .035f * Up).Faded(Come);
		if (bHere) Q.FocusRing({ 0, 0 }, Size);
		const EPlate Kind = bHere ? EPlate::Mustard : C.bPicked ? EPlate::Teal : bHas ? EPlate::Cream : EPlate::Navy;
		Q.Plate(Kind, { 0, 0 }, Size);
		const FLinearColor Words = Kind == EPlate::Mustard || Kind == EPlate::Cream ? Ink : bHas ? Cream : Dim;
		const bool bBar = !C.bOpen && !C.bHidden && C.Need > 0.f;
		const float Foot = 48.f + (C.Most || bBar ? 20.f : 0.f), Pic = High - Foot - 12.f, R = FMath::Min(Pic * .5f, TileW * .4f);
		const FVector2f Mid(TileW * .5f, 12.f + Pic * .5f);
		if (!C.Icon.StartsWith(TEXT("trip-")) && !C.bDisc) Q.Circle(Mid, R, bHere ? Hex(0xE08A12, .6f) : C.bPicked ? Hex(0x0A6E72) : bHas ? Hex(0xC9DCD3) : Hex(0x4A6780));
		const float Long = C.bCar ? TileW - 26.f : R * 1.84f;
		Face(Q, C, { Mid.X - Long * .5f, Mid.Y - R * .92f - 4.f * Up }, { Long, R * 1.84f });
		MenuKit::Fitted(Q, C.bHidden ? FString(TEXT("???")) : C.Title, { TileW * .5f, High - 43.f }, TileW - 24.f, EFont::ExtraBold, 25, Words, EAlign::Center);
		if (C.Most)
		{
			const int32 Of = FMath::Min(C.Most, 10); const float Step = FMath::Min(17.f, (TileW - 30.f) / Of), Dot = Step * .36f;
			for (int32 d = 0; d < Of; ++d) Q.Circle({ TileW * .5f + (d - (Of - 1) * .5f) * Step, High - 55.f }, Dot, d < C.Level ? (bHere ? Cream : Kind == EPlate::Cream ? Red : Mustard) : Hex(0x0E1B28, .3f), 2.f, Ink);
		}
		else if (bBar) Q.Bar({ 20, High - 62.f }, { TileW - 40.f, 14 }, C.Now / FMath::Max(C.Need, .001f), Mustard, 6, true);
		if (!C.bOpen && !C.bHidden) Q.Image(TEXT("lock"), { TileW - 52.f, 8 }, { 44, 44 });
		if (!C.Note.IsEmpty()) MenuKit::Tag(Q, { -3, -7 }, C.Note, bHere ? EPlate::Navy : C.bFaint || !bHas ? EPlate::Navy : C.bPicked ? EPlate::Navy : EPlate::Mustard, C.bCosts ? FString(TEXT("jerry-can")) : FString(), false, TileW > 190.f ? 22.f : 19.f);
		if (C.bPicked) Q.Piece(TEXT("check"), { TileW - 48.f, 8 }, { 38, 38 });
		else if (C.bNew) Q.Circle({ TileW - 20.f, 20 }, 11.f, Red, 3.f, Cream);
		P.Layer = Q.Layer;
		Spots.Add({ FName(*FString::Printf(TEXT("Tile%d"), i)), Spot, Size, [this, T, i, k] { Selected = i; Lift[k % Lifts].Speed = 8.f; Press(*T, EKeys::Enter); }, true });
	}
	// Where the list goes on, above or below.
	if (Whole > Rows)
	{
		const float X = At.X + Room.X + 9.f, Tall = Rows * (High + Space) - Space, Part = (Tall - 12.f) / Whole;
		P.Fill({ X, At.Y }, { 16.f, Tall }, Ink, 8);
		P.Fill({ X + 4.f, At.Y + 6.f + First * Part }, { 8.f, Rows * Part }, Mustard, 4);
	}
}

void FTripPages::PaintSide(const FPainter& P, ARoadTrip& Trip, const FTripTile& C, const FString& Verb, float W, float H, float MoreHigh, TFunction<void(FVector2f, float)> More)
{
	ARoadTrip* T = &Trip;
	const float Wide = TripGarage::Plate, Tall = H - TripGarage::Top - TripGarage::Under, Words = Wide - 84.f;
	const FVector2f Box(W - 590.f, TripGarage::Top);
	const bool bHas = C.bOpen && !C.bHidden, bLocked = !C.bOpen && !C.How.IsEmpty();
	if (PopFor != C.Name) { PopFor = C.Name; Grows.At = .55f; }
	const float Grow = FMath::Max(FGameSettings::Live.bCalm ? 1.f : Grows.To(1.f, Dt, 260.f, 17.f), .1f);
	P.Plate(EPlate::Rivets, Box, { Wide, Tall });

	// From below: what Enter does, what is missing, and what the page adds. The words get what is left.
	float Low = Tall - 32.f;
	if (!Verb.IsEmpty())
	{
		const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
		Button(P, Spots, "Take", C.bFaint ? EPlate::Off : EPlate::Teal, Box + FVector2f(34, Low - 76.f), { Wide - 68.f, 76 }, Verb, 32, [this, T] { Press(*T, EKeys::Enter); }, &Key, true);
		Low -= 92.f;
	}
	else if (C.bPicked) { MenuKit::Tag(P, Box + FVector2f(Wide * .5f, Low - 52.f), TEXT("Comes along"), EPlate::Teal, TEXT("check"), false, 27, EAlign::Center); Low -= 70.f; }
	if (bLocked)
	{
		const float Px = 26.f, Lines = FMath::Min(LineCount(C.How, Words - 76.f, Font(EFont::ExtraBold, Px)), 3) * Px * 1.2f, High = FMath::Max(Lines, 60.f) + (C.Need > 0.f ? 62.f : 28.f);
		P.Fill(Box + FVector2f(28, Low - High), { Wide - 56.f, High }, Ink.CopyWithNewOpacity(.75f), 14);
		P.Image(TEXT("lock"), Box + FVector2f(40, Low - High + 12.f), { 62, 62 });
		Block(P, C.How, Box + FVector2f(116, Low - High + 11.f + (62.f - FMath::Min(Lines, 62.f)) * .5f), { Words - 76.f, Lines + 4.f }, EFont::ExtraBold, Px, Cream, EAlign::Left);
		if (C.Need > 0.f) P.Bar(Box + FVector2f(46, Low - 38.f), { Wide - 92.f, 22 }, C.Now / FMath::Max(C.Need, .001f), Mustard, 8, true);
		Low -= High + 14.f;
	}
	if (MoreHigh > 0.f) { Low -= MoreHigh; More(Box + FVector2f(42, Low), Words); Low -= 8.f; }

	// Every paragraph counts, with the room between two of them. For a long text the picture gets smaller before the letters do.
	TArray<FString> Parts;
	C.What.ParseIntoArray(Parts, TEXT("\n"));
	float Need = FMath::Max(Parts.Num() - 1, 0) * 13.f;
	for (const FString& Part : Parts) Need += LineCount(Part, Words, Font(EFont::Bold, 28)) * 34.f;
	const float Dots1 = C.Most ? 32.f : 0.f;
	const float Pic = FMath::Clamp(Low - 20.f - 70.f - Dots1 - Need - 12.f, 130.f, 330.f);
	const FVector2f Mid(Box.X + Wide * .5f, Box.Y + 24.f + Pic * .5f);
	const float Sway = FGameSettings::Live.bCalm ? 0.f : 3.f * FMath::Sin(float(FMath::Fmod(Now, 1000.)) * 1.7f);
	P.Circle(Mid, Pic * .5f, bHas ? Teal : Hex(0x4A6780), 5.f, Ink);
	if (bHas) P.Fan(Mid, Pic * .5f - 4.f, 9, FGameSettings::Live.bCalm ? 0.f : float(FMath::Fmod(Now * 5., 360.)), Hex(0x1B9A97, .8f));
	const float Long = C.bCar ? FMath::Min(Pic * 1.7f, Wide - 60.f) : Pic * .94f;
	const FPainter Q = P.Group(Mid - FVector2f(Long, Pic * .94f) * .5f, { Long, Pic * .94f }, Grow, C.bCar ? 0.f : Sway);
	FPainter Stand = P;
	if ((Page == Trims || (Page == Freight && Filter == 0)) && bModel && Model.DrawPair(Stand, Mid + FVector2f(0, Pic * .5f), { Wide - 36.f, Pic })) P.Layer = Stand.Layer;
	else { Face(Q, C, { 0, C.bCar ? Sway : 0.f }, { Long, Pic * .94f }); P.Layer = Q.Layer; }
	float Y = 24.f + Pic + 6.f;
	MenuKit::Fitted(P, C.bHidden ? FString(TEXT("???")) : C.Title, Box + FVector2f(Wide * .5f, Y), Words, EFont::Sign, 46, Mustard, EAlign::Center);
	Y += 66.f;
	if (C.Most)
	{
		const int32 Of = FMath::Min(C.Most, 20); const float Step = FMath::Min(30.f, Words / Of);
		for (int32 d = 0; d < Of; ++d) P.Circle(Box + FVector2f(Wide * .5f + (d - (Of - 1) * .5f) * Step, Y + 9.f), Step * .33f, d < C.Level ? Mustard : Ink, 3.f, d < C.Level ? Cream : Hex(0x5B7288));
		Y += Dots1;
	}
	Block(P, C.What, Box + FVector2f(42, Y), { Words, FMath::Max(Low - Y, 30.f) }, EFont::Bold, 28, Cream, EAlign::Center);
}

void FTripPages::PaintNext(const FPainter& P, FVector2f At, float Room)
{
	static TArray<FTripGoal> Next; static TArray<FTripTile> Prize; static double AskedAt = -100.;
	if (FMath::Abs(Now - AskedAt) > .5)
	{
		AskedAt = Now; Next = FTripBook::Get().Next(3); Prize.Reset();
		for (const FTripGoal& G : Next) Prize.Add(TripAlbum::TileOf(G.Kind, G.Thing));
	}
	if (Next.IsEmpty()) return;
	P.Text(TEXT("Almost there"), At, EFont::Sign, 27, Mustard, EAlign::Left, 5);
	const float Each = (Room + 13.f) / 3.f;
	for (int32 i = 0; i < Next.Num(); ++i)
	{
		const FTripGoal& G = Next[i];
		const FVector2f B = At + FVector2f(i * Each, 40.f), Size(Each - 13.f, 92.f);
		P.Plate(EPlate::Navy, B, Size);
		Face(P, Prize[i], B + FVector2f(14, 10), { 70, 70 });
		MenuKit::Fitted(P, G.What, B + FVector2f(98, 10), Size.X - 118.f, EFont::ExtraBold, 25, Cream);
		MenuKit::Fitted(P, G.Opens, B + FVector2f(98, 37), Size.X - 118.f, EFont::Bold, 23, Mustard);
		P.Bar(B + FVector2f(98, 67), { Size.X - 120.f, 14 }, G.Now / FMath::Max(G.Need, .001f), Mustard, 6, true);
	}
}

// ---------------------------------------------------------------- challenges, records, and a page that isn't open yet

void FTripPages::PaintGoals(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	TArray<FString> Names; for (const TCHAR* N : TripGarage::GoalFilters) Names.Add(N);
	float Top = TripGarage::Top; Top += PaintFilters(P, Names, { 34, Top }, FMath::Min(W - 68.f, 1600.f));
	const TArray<FTripGoal> All = TripGarage::GoalsIn(Filter);
	constexpr float Space = 12.f;
	const int32 Rows = FMath::Max(FMath::FloorToInt((H - Top - TripGarage::Under + Space) / (104.f + Space)), 1), Whole = (All.Num() + 1) / 2, First = FirstShown(Selected / 2, Rows, Whole);
	const float High = (H - Top - TripGarage::Under + Space) / Rows - Space, Wide = (W - 68.f - 26.f - 16.f) * .5f;
	const auto Tally = [](float V, bool bSmall) { return bSmall ? FString::Printf(TEXT("%.1f"), V) : Number(FMath::FloorToInt(V)); }; // 1.6 seconds, but 12,000 metres
	static TMap<FName, FTripTile> Prizes;
	for (int32 i = First * 2; i < FMath::Min(All.Num(), (First + Rows) * 2); ++i)
	{
		const FTripGoal& G = All[i];
		const int32 k = i - First * 2;
		const bool bHere = i == Selected;
		const float Come = In(.03f * (k / 2));
		const FVector2f At(34.f + (i % 2) * (Wide + 16.f), Top + (k / 2) * (High + Space)), Size(Wide, High);
		const FPainter Q = P.Group(At + FVector2f(0.f, (1.f - Come) * 40.f), Size).Faded(Come);
		if (bHere) Q.FocusRing({ 0, 0 }, Size);
		const EPlate Kind = bHere ? EPlate::Mustard : G.bDone ? EPlate::Teal : EPlate::Cream;
		Q.Plate(Kind, { 0, 0 }, Size);
		const FLinearColor Words = Kind == EPlate::Teal ? Cream : Ink;
		// What it opens as a picture, and a shape as long as it's a surprise.
		FTripTile* Prize = Prizes.Find(G.Name);
		if (!Prize) Prize = &Prizes.Add(G.Name, TripAlbum::TileOf(G.Kind, G.Thing));
		FTripTile Shows = *Prize;
		if (G.Kind == "Money") Shows.Icon = TEXT("jerry-can");
		Shows.bHidden = G.bSecret && !G.bDone;
		const float Pic = High - 24.f;
		Q.Circle({ 20.f + Pic * .5f, High * .5f }, Pic * .5f, bHere ? Hex(0xE08A12, .6f) : G.bDone ? Hex(0x0A6E72) : Hex(0xC9DCD3));
		Face(Q, Shows, { 26, 18 }, { Pic - 12.f, Pic - 12.f });
		const float Left = Pic + 42.f, Bar = 210.f, Long = Wide - Left - Bar - 50.f;
		MenuKit::Fitted(Q, G.Title, { Left, High * .5f - 42.f }, Long, EFont::Sign, 30, Words);
		MenuKit::Fitted(Q, G.What, { Left, High * .5f + 2.f }, Long, EFont::Bold, 27, Words);
		const float X = Wide - Bar - 26.f;
		MenuKit::Fitted(Q, G.Opens, { X + Bar, High * .5f - 41.f }, FMath::Max(Bar, Wide - Left - 60.f - FMath::Min(Measure(G.Title, Font(EFont::Sign, 30)).X, Long)), EFont::ExtraBold, 24, Words, EAlign::Right);
		if (G.bDone) { Q.Piece(TEXT("check"), { X + Bar - 40.f, High * .5f - 2.f }, { 38, 38 }); Q.Text(TEXT("Done"), { X + Bar - 52.f, High * .5f }, EFont::ExtraBold, 27, Words, EAlign::Right); }
		else
		{
			Q.Bar({ X, High * .5f - 4.f }, { Bar, 20 }, G.Now / FMath::Max(G.Need, .001f), bHere ? Red : Mustard, 8, true);
			const bool bSmall = FMath::Frac(G.Need) > .01f;
			Q.Text(Tally(G.Now, bSmall) + TEXT(" / ") + Tally(G.Need, bSmall), { X + Bar, High * .5f + 18.f }, EFont::ExtraBold, 23, Words, EAlign::Right);
		}
		P.Layer = Q.Layer;
		Spots.Add({ FName(*FString::Printf(TEXT("Tile%d"), i)), At, Size, [this, i] { Selected = i; }, true });
	}
	if (Whole > Rows)
	{
		const float X = W - 46.f, Tall = H - Top - TripGarage::Under, Part = (Tall - 12.f) / Whole;
		P.Fill({ X, Top }, { 16.f, Tall }, Ink, 8);
		P.Fill({ X + 4.f, Top + 6.f + First * Part }, { 8.f, FMath::Max(Rows * Part, 14.f) }, Mustard, 4);
	}
	P.Text(TEXT("A trip meets them by itself. Nothing has to be picked."), { 38, H - 98.f }, EFont::ExtraBold, 28, Cream, EAlign::Left, 5);
}

void FTripPages::PaintRecords(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	const TArray<FTripRecord> All = FTripBook::Get().Records();
	const int32 Rows = FMath::Max((All.Num() + 1) / 2, 1);
	constexpr float Space = 12.f;
	const float High = FMath::Min((H - TripGarage::Top - TripGarage::Under + Space) / Rows - Space, 104.f), Wide = (W - 68.f - 16.f) * .5f;
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const float Come = In(.025f * (i / 2));
		const FVector2f At(34.f + (i % 2) * (Wide + 16.f), TripGarage::Top + (i / 2) * (High + Space) + (1.f - Come) * 40.f);
		const FPainter Q = P.Faded(Come);
		Q.Plate(All[i].bNew ? EPlate::Teal : All[i].bNone ? EPlate::Navy : EPlate::Cream, At, { Wide, High });
		const FLinearColor Words = All[i].bNew || All[i].bNone ? Cream : Ink;
		MenuKit::Fitted(Q, All[i].Title, At + FVector2f(32, High * .5f - 21.f), Wide * .5f, EFont::ExtraBold, 33, All[i].bNone ? Dim : Words);
		const float VW = FMath::Min(Measure(All[i].Value, Font(EFont::Sign, 38)).X, Wide * .42f);
		MenuKit::Fitted(Q, All[i].Value, At + FVector2f(Wide - 32.f, High * .5f - 27.f), Wide * .42f, EFont::Sign, 38, All[i].bNone ? Dim : All[i].bNew ? Mustard : DarkRed, EAlign::Right);
		if (All[i].bNew) MenuKit::Tag(Q, At + FVector2f(Wide - 52.f - VW, High * .5f - 23.f), TEXT("New"), EPlate::Mustard, FString(), true, 25, EAlign::Right);
		P.Layer = Q.Layer;
	}
}

/** Before a part of the garage is open: what it will be good for, and what to do for it. */
void FTripPages::PaintLocked(const FPainter& P, const FTripGoal& How, const FString& What, float W, float H)
{
	const FVector2f Size(980, 470);
	float Y = 0.f, Angle = 0.f;
	if (!FGameSettings::Live.bCalm) Drop(FMath::Clamp(float(Now - TurnedAt) / .75f, 0.f, 1.f), Y, Angle);
	const FPainter Q = P.Group({ (W - Size.X) * .5f, 270.f + Y }, Size, 1.f, Angle, { .5f, -.3f });
	MenuKit::Ropes(Q, 90.f, Size.X - 90.f, -80.f, 10.f);
	Q.Plate(EPlate::Rivets, { 0, 0 }, Size);
	Q.Circle({ Size.X * .5f, 96 }, 68.f, Hex(0x4A6780), 5.f, Ink);
	Q.Image(TEXT("lock"), { Size.X * .5f - 52, 44 }, { 104, 104 });
	MenuKit::Fitted(Q, TripGarage::Pages[Page].Title, { Size.X * .5f, 170 }, Size.X - 120.f, EFont::Sign, 48, Mustard, EAlign::Center);
	Block(Q, What, { 70, 240 }, { Size.X - 140, 76 }, EFont::Bold, 31, Cream, EAlign::Center);
	Q.Fill({ 44, 330 }, { Size.X - 88, 108 }, Ink.CopyWithNewOpacity(.75f), 14);
	MenuKit::Fitted(Q, How.What, { Size.X * .5f, 344 }, Size.X - 150.f, EFont::ExtraBold, 32, Cream, EAlign::Center);
	Q.Bar({ 90, 394 }, { Size.X - 180, 26 }, How.Now / FMath::Max(How.Need, .001f), Mustard, 9, true);
	P.Layer = Q.Layer;
}
