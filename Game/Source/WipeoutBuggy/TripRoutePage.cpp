// The page where a route and its level are picked, and the picture between two lands.
#include "TripScreens.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "RoundScreens.h"
#include "TripBook.h"
#include "TripDetours.h"
#include "TripSettings.h"
#include "TripSigns.h"

using namespace TripSigns;

namespace
{
	constexpr int32 RouteColumns = 5;
	FString PictureOf(FName Land)
	{
		// Its own picture, as it looks on a trip, or else the one of the map.
		if (const FString Own = TEXT("trip-") + Land.ToString().ToLower(); HasPicture(Own)) return Own;
		return Land == "Coast" ? FString(TEXT("overview")) : TEXT("map-") + Land.ToString().ToLower();
	}

	/** The middle of a picture, as much of it as the box shows, without stretching it. */
	void Cover(const FPainter& P, const FString& Name, FVector2f At, FVector2f Box, const FLinearColor& Tint = FLinearColor::White)
	{
		if (!HasPicture(Name)) { P.Fill(At, Box, Hex(0x1B5F74) * Tint, 10); return; }
		static TMap<FString, TSharedPtr<FSlateBrush>> Cut;
		const float Want = Box.X / FMath::Max(Box.Y, 1.f);
		TSharedPtr<FSlateBrush>& B = Cut.FindOrAdd(FString::Printf(TEXT("%s%.2f"), *Name, Want));
		if (!B)
		{
			B = MakeShared<FSlateBrush>(PictureToKeep(Name));
			const float Is = float(B->ImageSize.X) / FMath::Max(float(B->ImageSize.Y), 1.f), X = Is > Want ? (1.f - Want / Is) * .5f : 0.f, Y = Is < Want ? (1.f - Is / Want) * .5f : 0.f;
			B->SetUVRegion(FBox2f(FVector2f(X, Y), FVector2f(1.f - X, 1.f - Y)));
		}
		FSlateDrawElement::MakeBox(P.Out, ++P.Layer, P.Geo.ToPaintGeometry(Box, FSlateLayoutTransform(At)), B.Get(), ESlateDrawEffect::None, FLinearColor(Tint.R, Tint.G, Tint.B, Tint.A * P.Fade));
	}

	FString LandTitle(const ARoadTrip& R, const TArray<FLandZone>& Zones, FName Land)
	{
		const FLandZone* Z = Zones.FindByPredicate([Land](const FLandZone& X) { return X.Name == Land; });
		return Z ? Z->DisplayName : Land.ToString();
	}
}

void FTripPages::TakeRoute(ARoadTrip& Trip)
{
	FTripBook& Book = FTripBook::Get();
	const TArray<FTripRoute>& All = TripRoutes::All();
	const int32 N = All.Num();
	if (Selected > N)
	{
		const FTripLevel& L = TripRoutes::Levels()[FMath::Min(Selected - N - 1, TripRoutes::Levels().Num() - 1)];
		if (L.Name == Book.Hardness()) { Drive(Trip); return; }
		Book.Pick("Level", L.Name);
		if (L.Name != "Hard" && L.Name != "Wipeout") TripDetours::Pick(Book.Route(), 0);
		Trip.Noise2D("Trick");
		return;
	}
	if (Selected == N)
	{
		// Wherever the road goes: any open route but the last one.
		TArray<FName> Can;
		for (const FTripRoute& R : All) if (Book.IsRouteOpen(R.Name) && R.Name != Book.Route()) Can.Add(R.Name);
		if (Can.IsEmpty()) { Trip.Noise2D("Denied"); return; }
		const FName Goes = Can[FMath::RandRange(0, Can.Num() - 1)];
		Book.Pick("Route", Goes);
		Selected = All.IndexOfByPredicate([Goes](const FTripRoute& R) { return R.Name == Goes; });
		Trip.Noise2D("Trick");
		return;
	}
	if (All[Selected].Name == Book.Route()) { Drive(Trip); return; }
	Trip.Noise2D(Book.Pick("Route", All[Selected].Name) ? "Trick" : "Denied");
}

void FTripPages::PaintRoutes(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	const FTripBook& Book = FTripBook::Get();
	const TArray<FTripChoice> All = Book.Routes();
	const TArray<FTripRoute>& Infos = TripRoutes::All();
	const TArray<FTripLevel>& Levels = TripRoutes::Levels();
	const float Left = W * .5f - 900.f, Top = 218.f, Grid = 1260.f, Space = 14.f, TileW = (Grid - Space * (RouteColumns - 1)) / RouteColumns;
	const float Low = H - 130.f, LevelHigh = 138.f, High = FMath::Min((Low - Top - LevelHigh - 74.f - Space) * .5f, 268.f);
	ARoadTrip* T = &Trip;
	const auto Tile = [this, T](int32 i, FVector2f At, FVector2f Size) { Spots.Add({ FName(*FString::Printf(TEXT("Tile%d"), i)), At, Size, [this, T, i] { Selected = i; Press(*T, EKeys::Enter); }, true }); };
	for (int32 i = 0; i <= All.Num(); ++i)
	{
		const FVector2f At(Left + (i % RouteColumns) * (TileW + Space), Top + (i / RouteColumns) * (High + Space)), Size(TileW, High), Pic(TileW - 24.f, High - 66.f);
		const bool bAny = i == All.Num();
		P.Plate(!bAny && All[i].bPicked ? EPlate::Teal : EPlate::Navy, At, Size);
		if (i == Selected) P.FocusRing(At, Size);
		Tile(i, At, Size);
		if (bAny)
		{
			P.Fill(At + FVector2f(12, 12), Pic, Hex(0xE8A21C), 10);
			P.Image(TEXT("qbox"), At + FVector2f(TileW * .5f - 44.f, High * .5f - 74.f), { 88, 108 });
			P.Text(TEXT("Surprise me"), At + FVector2f(TileW * .5f, High - 44), EFont::ExtraBold, 24, Cream, EAlign::Center);
			continue;
		}
		const FTripChoice& C = All[i];
		Cover(P, Infos[i].Picture, At + FVector2f(12, 12), Pic, C.bOpen ? FLinearColor::White : FLinearColor(.2f, .22f, .26f));
		if (!C.bOpen) P.Image(TEXT("lock"), At + FVector2f(TileW * .5f - 34, 12 + Pic.Y * .5f - 34), { 68, 68 });
		P.Text(C.Title, At + FVector2f(TileW * .5f, High - 46), EFont::ExtraBold, Fit(C.Title, EFont::ExtraBold, 25, TileW - 24), C.bOpen ? Cream : Foam.CopyWithNewOpacity(.6f), EAlign::Center);
		if (C.bPicked) P.Piece(TEXT("check"), At + FVector2f(TileW - 50, 16), { 38, 38 });
		// A star for every level it was finished on.
		for (int32 L = 0, X = 0; L < Levels.Num(); ++L) if (Book.Finished(C.Name, Levels[L].Name)) P.Star(At + FVector2f(34.f + 36.f * X++, 34.f), 16.f, L == 0 ? Foam : L == 1 ? Mustard : L == 2 ? Orange : Red);
		TripDetours::PaintBadge(P, C.Name, At, Size);
	}
	// How hard, below the routes.
	const float Y = Top + 2 * (High + Space) + 48.f, Lw = (Grid - Space * (Levels.Num() - 1)) / FMath::Max(Levels.Num(), 1);
	P.Text(TEXT("How hard?"), { Left + 4.f, Y - 42.f }, EFont::Sign, 28, Mustard, EAlign::Left, 4);
	for (int32 i = 0; i < Levels.Num(); ++i)
	{
		const FVector2f At(Left + i * (Lw + Space), Y), Size(Lw, LevelHigh);
		const bool bOn = Levels[i].Name == Book.Hardness();
		P.Plate(bOn ? EPlate::Teal : EPlate::Navy, At, Size);
		if (Selected == All.Num() + 1 + i) P.FocusRing(At, Size);
		Tile(All.Num() + 1 + i, At, Size);
		P.Text(Levels[i].Title, At + FVector2f(26, 16), EFont::Sign, 34, Mustard);
		if (bOn) P.Piece(TEXT("check"), At + FVector2f(Lw - 54, 14), { 38, 38 });
		Block(P, Levels[i].Line, At + FVector2f(26, 66), { Lw - 50.f, 60 }, EFont::Bold, 24, Cream, EAlign::Left);
	}

	const int32 Seen = Selected < All.Num() ? Selected : All.IndexOfByPredicate([](const FTripChoice& C) { return C.bPicked; });
	if (!All.IsValidIndex(Seen)) return;
	const FTripChoice& C = All[Seen];
	const FTripRoute& I = Infos[Seen];
	const TArray<FLandZone>& Zones = Trip.Land->AllZones();
	const FVector2f Side(Left + Grid + 24.f, Top);
	const float Room = 1800.f - Grid - 24.f, Tall = Low - Top, Wide = Room - 60.f;
	P.Plate(EPlate::Cream, Side, { Room, Tall });
	Cover(P, I.Picture, Side + FVector2f(22, 22), { Room - 44.f, 170 }, C.bOpen ? FLinearColor::White : FLinearColor(.35f, .37f, .42f));
	P.Text(C.Title, Side + FVector2f(Room * .5f, 204), EFont::Sign, Fit(C.Title, EFont::Sign, 42, Wide), Navy, EAlign::Center);
	Block(P, C.What, Side + FVector2f(30, 260), { Wide, 66 }, EFont::Bold, 25, Ink, EAlign::Center);
	float Down = 324.f;
	if (!C.bOpen)
	{
		P.Text(TEXT("Locked"), Side + FVector2f(Room * .5f, Down), EFont::Sign, 30, DarkRed, EAlign::Center);
		Block(P, C.How, Side + FVector2f(30, Down + 44), { Wide, 62.f }, EFont::ExtraBold, 24, Ink, EAlign::Center);
		if (C.Need > 1.f) P.Bar(Side + FVector2f(50, Down + 114), { Room - 100, 26 }, C.Now / C.Need, Mustard, 8, true);
		Down += C.Need > 1.f ? 152.f : 112.f;
	}
	// Two short ones share a line.
	int32 Half = 0;
	const auto Fact = [&](const TCHAR* Word, const FString& Says, bool bShort = true)
	{
		if (!bShort && Half) { Down += 60.f; Half = 0; }
		const float Px = 22.f, X = Half ? 30.f + Wide * .5f : 30.f, Of = bShort ? Wide * .5f - 10.f : Wide;
		P.Text(Word, Side + FVector2f(X, Down), EFont::Sign, Fit(Word, EFont::Sign, 20, Of), Teal);
		if (bShort)
		{
			P.Text(Says, Side + FVector2f(X, Down + 25), EFont::Bold, Fit(Says, EFont::Bold, Px, Of), Ink);
			if (Half) Down += 60.f;
			Half = !Half;
			return;
		}
		const float Tall1 = FMath::Min(LineCount(Says, Wide, Font(EFont::Bold, Px)), 3) * Px * 1.18f;
		Block(P, Says, Side + FVector2f(X, Down + 25), { Wide, Tall1 + 2.f }, EFont::Bold, Px, Ink, EAlign::Left);
		Down += Tall1 + 36.f;
	};
	FString On;
	for (const FName L : I.Lands) On += (On.IsEmpty() ? TEXT("") : TEXT(", ")) + LandTitle(Trip, Zones, L);
	Fact(TEXT("Starts in"), LandTitle(Trip, Zones, I.Start));
	Fact(TEXT("The king waits in"), LandTitle(Trip, Zones, I.End));
	Fact(TEXT("Exits to"), I.Lands.Num() > 7 ? FString(TEXT("Every land there is")) : On, false);
	if (const FTripPart* Part = TripCards::Find(I.Rule)) Fact(TEXT("House rule"), Part->Title);
	if (const float Pays = I.Money * TripRoutes::Level(Book.Hardness()).Money; FMath::Abs(Pays - 1.f) > .01f) Fact(TEXT("Gas money"), FString::Printf(TEXT("%d%% of the usual"), FMath::RoundToInt(Pays * 100.f)));
	if (const int32 Best = Book.BossesOn(C.Name, Book.Hardness()); Best > 0)
		Fact(TEXT("Your best"), Book.Finished(C.Name, Book.Hardness()) ? FString(TEXT("Finished")) : FString::Printf(TEXT("%d of %d bosses"), FMath::Min(Best, TripSettings::BossGoal), TripSettings::BossGoal));
	if (C.bOpen) TripDetours::PaintCard(P, Spots, Trip, C.Name, Side + FVector2f(30.f, Tall - 126.f), Wide);
	const bool bHasDetours = C.bOpen && TripDetours::IsOpen(C.Name);
	P.Text(P.bPad
		? (bHasDetours ? TEXT("A  Pick, and again to drive      X  Detour      Y  Drive      B  Back") : TEXT("A  Pick, and again to drive      Y  Drive      B  Back"))
		: (bHasDetours ? TEXT("Enter  Pick, and again to drive      F  Detour      Space  Drive      Esc  Back") : TEXT("Enter  Pick, and again to drive      Space  Drive      Esc  Back")),
		{ W * .5f, H - 72.f }, EFont::ExtraBold, 26, Cream, EAlign::Center, 4);
}

void FTripPages::GoOnLater(ARoadTrip& Trip)
{
	bOpen = bWaiting = false;
	FTripSave::GoOnNext();
	Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());
}

void FTripPages::PaintWaiting(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	const FTripSave::FWaits Is = FTripSave::Waits();
	const TArray<FLandZone>& Zones = Trip.Land->AllZones();
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28));
	Cover(P, PictureOf(Is.Land), { 0, 0 }, { W, H }, FLinearColor(.5f, .54f, .6f));
	const FVector2f Size(1180, 640), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size);
	P.Text(TEXT("YOUR CAR IS STILL PARKED OUT THERE"), At + FVector2f(Size.X * .5f, 38), EFont::Sign, 48, Mustard, EAlign::Center);
	const FVector2f Shot = At + FVector2f(54, 128);
	Cover(P, PictureOf(Is.Land), Shot, { 470, 300 });
	P.Text(LandTitle(Trip, Zones, Is.Land), Shot + FVector2f(235, 244), EFont::Sign, 32, Cream, EAlign::Center, 5);
	float Y = 124.f;
	const auto Line = [&](const TCHAR* Word, const FString& Says) { Y += Dotted(P, At + FVector2f(564, Y), 560, Word, Says); };
	Line(TEXT("Route"), TripRoutes::Route(Is.Route).Title);
	Line(TEXT("How hard"), TripRoutes::Level(Is.Level).Title);
	Line(TEXT("On the road for"), Watch(Is.Seconds));
	Line(TEXT("Level"), FString::FromInt(Is.Rank));
	Line(TEXT("Bosses"), Is.bWon ? FString::Printf(TEXT("%d, and no end in sight"), Is.Bosses) : FString::Printf(TEXT("%d of %d"), Is.Bosses, TripSettings::BossGoal));
	const float Of = 56.f, Gap = 10.f;
	for (int32 i = 0; i < FMath::Min(Is.Weapons.Num(), 8); ++i) Badge(P, Is.Weapons[i], ETripCard::Weapon, At + FVector2f(54 + Of * .5f + i * (Of + Gap), 466), Of);
	ARoadTrip* T = &Trip;
	const FKeyName Go = FGameSettings::Get().Hint(EAct::Accept);
	Button(P, Spots, "GoOn", EPlate::Mustard, At + FVector2f(54, 514), { 610, 92 }, TEXT("Go on"), 42, [this, T] { Say(T, TEXT("ui_click"), 3); GoOnLater(*T); }, Spots.Is("GoOn") ? &Go : nullptr);
	Button(P, Spots, "New", EPlate::Navy, At + FVector2f(690, 514), { 436, 92 }, TEXT("New trip"), 32, [this, T] { Say(T, TEXT("ui_click"), 3); bWaiting = false; }, Spots.Is("New") ? &Go : nullptr);
	P.Text(TEXT("A new trip ends this one. Its gas money and challenges are yours either way."), At + FVector2f(Size.X - 54, 462), EFont::Bold, 22, Cream, EAlign::Right);
}

void FTripPages::Between(const FPainter& P, const ARoadTrip& R, float W, float H) const
{
	const FTripJourney& J = R.Journey;
	const float A = J.Shown(), T = J.Age();
	if (A <= 0.f) return;
	const TArray<FLandZone>& Zones = R.Land->AllZones();
	const FLandZone& To = Zones[FMath::Clamp(J.Going().Zone, 0, Zones.Num() - 1)];
	const FPainter Q = P.Faded(A);
	Q.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28));
	// Slowly closer, like a look out of the window.
	const float Zoom = 1.06f + .02f * T;
	const FVector2f Big = FVector2f(W, H) * Zoom;
	Cover(Q, PictureOf(To.Name), (FVector2f(W, H) - Big) * .5f, Big, FLinearColor(.72f, .76f, .82f));
	Q.Fill({ 0, H - 330.f }, { W, 330.f }, Hex(0x0E1B28, .82f));
	const int32 Of = FMath::Max(TripSettings::BossGoal, 1), Now1 = J.Stretch();
	const float In = EaseOut(FMath::Clamp((T - .15f) / .4f, 0.f, 1.f));
	Q.Text(To.DisplayName.ToUpper(), { W * .5f, H - 560.f + (1.f - In) * 40.f }, EFont::Sign, Fit(To.DisplayName.ToUpper(), EFont::Sign, 130, W - 200.f), Mustard, EAlign::Center, 9, 6);
	const FString Line = R.bWonTrip ? FString(TEXT("And on it goes")) : Now1 >= Of - 1 ? FString(TEXT("The last stretch. The king is waiting")) : FString::Printf(TEXT("Stretch %d of %d"), Now1 + 1, Of);
	Q.Text(Line + TEXT("   ·   ") + FTripJourney::PerkTitle(J.Going().Perk), { W * .5f, H - 400.f + (1.f - In) * 40.f }, EFont::ExtraBold, 38, Cream, EAlign::Center, 5);
	if (R.bWonTrip) { P.Layer = Q.Layer; return; }
	// The whole road: a stop for every boss.
	const float X0 = W * .5f - 690.f, Step = 1380.f / FMath::Max(Of - 1, 1), Ry = H - 176.f;
	const auto X = [&](float Stop) { return X0 + Stop * Step; };
	Q.Fill({ X0 - 60.f, Ry - 13.f }, { 1380.f + 120.f, 26.f }, Hex(0x3A4754), 13);
	for (float x = X0 - 40.f; x < X0 + 1420.f; x += 46.f) Q.Fill({ x, Ry - 2.f }, { 24, 4 }, Cream.CopyWithNewOpacity(.75f), 2);
	for (int32 i = 0; i < Of; ++i)
	{
		const bool bBeen = i < Now1, bHere = i == Now1;
		Q.Circle({ X(float(i)), Ry }, 33.f, bBeen ? Teal : bHere ? Mustard : Hex(0x22303C), 5.f, Cream);
		if (bBeen) Q.Piece(TEXT("check"), { X(float(i)) - 21.f, Ry - 21.f }, { 42, 42 });
		else if (i == Of - 1) Q.Image(SRoundScreens::EnemyIcon("SurferKing"), { X(float(i)) - 25.f, Ry - 25.f }, { 50, 50 });
		const FString Name = J.Lands.IsValidIndex(i) ? Zones[J.Lands[i]].DisplayName : bHere ? To.DisplayName : FString(i == Of - 1 ? TEXT("The king") : TEXT("?"));
		Q.Text(Name, { X(float(i)), Ry + 46.f }, EFont::ExtraBold, Fit(Name, EFont::ExtraBold, 25, Step - 24.f), bHere ? Mustard : Cream, EAlign::Center);
	}
	// The car rolls on from the stop before.
	const float Go = EaseOut(FMath::Clamp((T - .5f) / 1.3f, 0.f, 1.f)), Cx = X(FMath::Max(Now1 - 1 + Go, 0.f));
	Q.Image(TEXT("buggy"), { Cx - 62.f, Ry - 128.f + 3.f * FMath::Sin(T * 24.f) * (1.f - Go) }, { 124, 106 });
	P.Layer = Q.Layer;
}
