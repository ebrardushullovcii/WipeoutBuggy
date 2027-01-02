// The page where a route and its level are picked, and the picture between two lands.
#include "TripScreens.h"
#include "Barefoot.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "RoundScreens.h"
#include "TripBook.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "Challenges.h"
#include "MenuKit.h"
#include "MenuWay.h"
#include "ShaderPrep.h"
#include "TripGarageLook.h"
#include "TripOwnRoute.h"

using namespace TripSigns;

namespace
{
	using TripGarage::PictureOf;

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

void FTripPages::TakeOwnRoute(ARoadTrip& Trip, bool bDrive)
{
	FTripBook& Book = FTripBook::Get();
	Desk.Close();
	TurnedAt = Now; bKeys = true;
	if (!bDrive) return;
	const FTripOwnMap Map = TripOwnRoute::Get(TripOwnRoute::Current());
	Book.Pick("Route", TripOwnRoute::NameOf(Map));
	Book.Pick("Level", TripRoutes::Levels()[FMath::Clamp(Map.Level, 0, TripRoutes::Levels().Num() - 1)].Name);
	Drive(Trip);
}

/** First all routes, then the own one, then a surprise, and the levels at the end. */
void FTripPages::TakeRoute(ARoadTrip& Trip)
{
	FTripBook& Book = FTripBook::Get();
	const TArray<FTripRoute>& All = TripRoutes::All();
	const int32 N = All.Num();
	if (Selected > N + 1 + TripRoutes::Levels().Num()) { Barefoot::Press(); Trip.Noise2D("Trick"); return; }
	if (Selected > N + 1)
	{
		const FTripLevel& L = TripRoutes::Levels()[FMath::Min(Selected - N - 2, TripRoutes::Levels().Num() - 1)];
		if (L.Name == Book.Hardness()) { Drive(Trip); return; }
		Book.Pick("Level", L.Name);
		Trip.Noise2D("TripPickLevel");
		return;
	}
	if (Selected == N)
	{
		if (!TripOwnRoute::IsOpen()) { Trip.Noise2D("Denied"); return; }
		Book.Seen("Feature", "OwnRoute");
		Desk.Open(Spots);
		Trip.Noise2D("TripPickRoute");
		return;
	}
	if (Selected == N + 1)
	{
		// Wherever the road goes: any open route but the last one.
		TArray<FName> Can;
		for (const FTripRoute& R : All) if (Book.IsRouteOpen(R.Name) && R.Name != Book.Route()) Can.Add(R.Name);
		if (Can.IsEmpty()) { Trip.Noise2D("Denied"); return; }
		const FName Goes = Can[FMath::RandRange(0, Can.Num() - 1)];
		Book.Pick("Route", Goes);
		Selected = All.IndexOfByPredicate([Goes](const FTripRoute& R) { return R.Name == Goes; });
		Trip.Noise2D("TripPickRoute");
		return;
	}
	if (All[Selected].Name == Book.Route()) { Drive(Trip); return; }
	const bool bPicked = Book.Pick("Route", All[Selected].Name);
	Trip.Noise2D(bPicked ? "TripPickRoute" : "Denied");
}

namespace
{
	/** The land a route begins in, and for the one through all of them a slice of each. */
	void RoutePhoto(const FPainter& P, const FTripRoute& R, FVector2f At, FVector2f Size, const FLinearColor& Tint, float Zoom)
	{
		if (const int32 Six = R.Order.Num()) // an own one shows all of them, as stripes across
		{
			const int32 Wide = Six > 3 ? 2 : 1, High = Six / Wide;
			const FVector2f Each(Size.X / Wide, Size.Y / High);
			for (int32 i = 0; i < Wide * High; ++i) MenuKit::Photo(P, PictureOf(R.Order[i]), At + FVector2f((i % Wide) * Each.X, (i / Wide) * Each.Y), Each - FVector2f(i % Wide < Wide - 1 ? 3.f : 0.f, i / Wide < High - 1 ? 3.f : 0.f), Zoom, { .5f, .5f }, Tint);
			return;
		}
		if (R.Opens != "All") { MenuKit::Photo(P, PictureOf(R.Start), At, Size, Zoom, { .5f, .5f }, Tint); return; }
		const int32 N = FMath::Min(R.Lands.Num(), 5);
		for (int32 i = 0; i < N; ++i) MenuKit::Photo(P, PictureOf(R.Lands[i]), At + FVector2f(i * Size.X / N, 0), { Size.X / N - (i < N - 1 ? 3.f : 0.f), Size.Y }, Zoom, { .5f, .5f }, Tint);
	}
	const FLinearColor LevelColor(int32 i) { return i == 0 ? Teal : i == 1 ? Mustard : i == 2 ? Orange : Red; }
}

void FTripPages::PaintRoutes(const FPainter& P, ARoadTrip& Trip, float W, float H)
{
	const FTripBook& Book = FTripBook::Get();
	TArray<FTripChoice> All = Book.Routes();
	TArray<FTripRoute> Infos = TripRoutes::All();
	{
		// The one that is picked, or the one on the desk.
		const FTripRoute* Own = TripOwnRoute::Find(TripOwnRoute::IsOwn(Book.Route()) ? Book.Route() : TripOwnRoute::NameOf(TripOwnRoute::Get(TripOwnRoute::Current())));
		FTripChoice C;
		C.Name = "OwnRoute"; C.Title = TEXT("Your own route"); C.What = TEXT("Pick every stop, a good rule and a bad one, and send it to a friend");
		C.bOpen = TripOwnRoute::IsOpen(); C.bPicked = TripOwnRoute::IsOwn(Book.Route());
		if (C.bPicked && Own) C.Title = Own->Title;
		if (FTripGoal How; !C.bOpen && Book.HowToOpen("Feature", "OwnRoute", How)) { C.How = How.What; C.Now = How.Now; C.Need = How.Need; }
		All.Add(C); Infos.Add(Own ? *Own : Infos[0]);
	}
	const TArray<FTripLevel>& Levels = TripRoutes::Levels();
	const int32 Across = Columns(), Any = All.Num();
	const float Top = TripGarage::Top, Room = TripGarage::Room(W), Space = 13.f, TileW = (Room - Space * (Across - 1)) / Across, LevelHigh = 146.f, LevelTop = H - 40.f - LevelHigh, High = (LevelTop - 50.f - Top - Space) * .5f;
	constexpr int32 Rows = 2;
	const int32 Whole = Any / Across + 1, FirstTile = FirstShown(Selected > Any ? FMath::Min(FirstRow + Rows, Whole) - 1 : Selected / Across, Rows, Whole) * Across;
	ARoadTrip* T = &Trip;
	static MenuKit::FSpring Lift[24];
	const auto Tile = [this, T](int32 i, FVector2f At, FVector2f Size) { Spots.Add({ FName(*FString::Printf(TEXT("Tile%d"), i)), At, Size, [this, T, i] { Selected = i; if (i < UE_ARRAY_COUNT(Lift)) Lift[i].Speed = 7.f; Press(*T, EKeys::Enter); }, true }); };
	for (int32 i = FirstTile; i <= FMath::Min(Any, FirstTile + Rows * Across - 1); ++i)
	{
		const bool bHere = i == Selected;
		const int32 Line = (i - FirstTile) / Across;
		const float Up = Lift[i % UE_ARRAY_COUNT(Lift)].To(bHere ? 1.f : 0.f, Dt), Come = In(.02f * (i % Across) + .05f * Line);
		const FVector2f Spot(34.f + (i % Across) * (TileW + Space), Top + Line * (High + Space)), Size(TileW, High);
		const FPainter Q = P.Group(Spot + FVector2f(0.f, (1.f - Come) * 50.f), Size, 1.f + .035f * Up, (i % 2 ? .7f : -.7f) * (1.f - Up)).Faded(Come);
		if (bHere) Q.FocusRing({ 0, 0 }, Size);
		const float Photo = High - 98.f;
		if (i == Any)
		{
			Q.Plate(bHere ? EPlate::Mustard : EPlate::Cream, { 0, 0 }, Size);
			Q.Fill({ 11, 11 }, { TileW - 22.f, Photo + 6.f }, Ink, 7); Q.Fill({ 14, 14 }, { TileW - 28.f, Photo }, Hex(0xE8A21C), 5);
			Q.Fan({ TileW * .5f, 14.f + Photo * .5f }, FMath::Min(Photo, TileW - 28.f) * .49f, 10, FGameSettings::Live.bCalm ? 0.f : float(FMath::Fmod(Now * 12., 360.)), Hex(0xF7C549));
			Q.Standing(TEXT("qbox"), { TileW * .5f - 52.f, 24.f - 5.f * Up }, { 104, Photo - 22.f });
		}
		else
		{
			MenuKit::Postcard(Q, Size, Photo, FString(), 1.f, { .5f, .5f }, bHere);
			RoutePhoto(Q, Infos[i], { 14, 14 }, { TileW - 28.f, Photo }, All[i].bOpen ? FLinearColor::White : FLinearColor(.16f, .2f, .27f), 1.04f + .07f * Up);
		}
		const FString Title = i == Any ? FString(TEXT("Surprise me")) : All[i].Title;
		// On two lines, and as large as the longest word allows.
		float Px = 26.f;
		{ TArray<FString> Words; Title.ParseIntoArray(Words, TEXT(" ")); for (const FString& Word : Words) Px = FMath::Min(Px, Fit(Word, EFont::Sign, 26.f, TileW - 34.f)); }
		while (Px > 15.f && LineCount(Title, TileW - 30.f, Font(EFont::Sign, Px)) > 2) Px -= 1.f;
		Q.Wrapped(Title, { 15.f, High - 46.f - LineCount(Title, TileW - 30.f, Font(EFont::Sign, Px)) * Px * .56f }, TileW - 30.f, EFont::Sign, Px, Ink, 1.12f, EAlign::Center);
		if (i < Any)
		{
			const FTripChoice& C = All[i];
			if (!C.bOpen) Q.Image(TEXT("lock"), { TileW * .5f - 38, 14 + Photo * .5f - 40 }, { 76, 76 });
			if (C.bPicked) { Q.Fill({ TileW - 66.f, 20 }, { 46, 46 }, Teal, 23); Q.Piece(TEXT("check"), { TileW - 60.f, 26 }, { 34, 34 }); }
			else if (i == Any - 1 ? C.bOpen && Book.IsNew("Feature", C.Name) : Book.IsNew("Route", C.Name)) Q.Circle({ TileW - 26.f, 26 }, 12.f, Red, 3.f, Cream);
			// A star for every level it was finished on.
			int32 X = 0;
			for (int32 L = 0; L < Levels.Num(); ++L) if (Book.Finished(C.Name, Levels[L].Name)) { if (!X) Q.Fill({ 18, Photo - 26.f }, { 31.f * Levels.Num() + 8.f, 34 }, Ink.CopyWithNewOpacity(.7f), 11); Q.Star({ 37.f + 31.f * X++, Photo - 9.f }, 13.5f, LevelColor(L)); }
		}
		P.Layer = Q.Layer;
		Tile(i, Spot, Size);
	}
	if (Whole > Rows)
	{
		// Where the list goes on.
		const float X = 34.f + Room + 9.f, Tall = Rows * (High + Space) - Space, Part = (Tall - 12.f) / Whole;
		P.Fill({ X, Top }, { 16.f, Tall }, Ink, 8);
		P.Fill({ X + 4.f, Top + 6.f + FirstTile / Across * Part }, { 8.f, Rows * Part }, Mustard, 4);
	}
	// How hard, below the routes.
	P.Text(TEXT("How hard?"), { 40.f, LevelTop - 43.f }, EFont::Sign, 30, Mustard, EAlign::Left, 5);
	{
		const int32 Which = Any + 1 + Levels.Num();
		const FVector2f At(34.f + Room - 300.f, LevelTop - 47.f), Size(300.f, 40.f);
		const FName Goes = Selected < Any ? All[Selected].Name : Book.Route();
		Barefoot::Face(P, At, Size, Selected == Which, "Survival", Goes);
		if (Selected == Which || Barefoot::JustPressed()) Barefoot::Note(P, { At.X - 120.f, At.Y }, 420.f, true, "Survival", Goes);
		Tile(Which, At, Size);
	}
	const float Lw = (Room - Space * (Levels.Num() - 1)) / FMath::Max(Levels.Num(), 1);
	for (int32 i = 0; i < Levels.Num(); ++i)
	{
		const int32 Which = Any + 1 + i;
		const bool bOn = Levels[i].Name == Book.Hardness(), bHere = Selected == Which;
		const float Up = Lift[Which % UE_ARRAY_COUNT(Lift)].To(bHere ? 1.f : 0.f, Dt), Come = In(.12f + .03f * i);
		const FVector2f At(34.f + i * (Lw + Space), LevelTop), Size(Lw, LevelHigh);
		const FPainter Q = P.Group(At + FVector2f(0.f, (1.f - Come) * 50.f), Size, 1.f + .03f * Up).Faded(Come);
		if (bHere) Q.FocusRing({ 0, 0 }, Size);
		Q.Plate(bHere ? EPlate::Mustard : bOn ? EPlate::Teal : EPlate::Navy, { 0, 0 }, Size);
		const float SW = MenuKit::Fitted(Q, Levels[i].Title, { 26, 15 }, Lw - (bOn ? 194.f : 150.f), EFont::Sign, 36, bHere ? Ink : Cream);
		// As many waves as it is hard.
		const float X = 26.f + Measure(Levels[i].Title, Font(EFont::Sign, SW)).X + 22.f;
		for (int32 k = 0; k < 4; ++k) Q.Circle({ X + k * 19.f, 40 }, 7.f, k <= i ? (bHere ? Ink : LevelColor(i)) : Hex(0x0E1B28, .35f), 2.f, bHere ? Ink : Cream);
		if (bOn) Q.Piece(TEXT("check"), { Lw - 54.f, 12 }, { 36, 36 });
		Block(Q, Levels[i].Line, { 26, 66 }, { Lw - 50.f, 66 }, EFont::ExtraBold, 25, bHere ? Ink : Cream, EAlign::Left);
		P.Layer = Q.Layer;
		Tile(Which, At, Size);
	}

	// ---- where it goes
	const int32 Seen = Selected < Any ? Selected : All.IndexOfByPredicate([](const FTripChoice& C) { return C.bPicked; });
	if (!All.IsValidIndex(Seen)) return;
	const FTripChoice& C = All[Seen];
	const FTripRoute& I = Infos[Seen];
	if (Seen < Any - 1) FTripBook::Get().Seen("Route", C.Name);
	const TArray<FLandZone>& Zones = Trip.Land->AllZones();
	const float Plate = TripGarage::Plate, Tall = H - Top - TripGarage::Under, Wide = Plate - 84.f;
	const FVector2f Side(W - 590.f, Top), L = Side + FVector2f(42, 0);
	P.Plate(EPlate::Rivets, Side, { Plate, Tall });
	MenuKit::Fitted(P, C.Title, Side + FVector2f(Plate * .5f, 20), Wide, EFont::Sign, 48, Mustard, EAlign::Center);
	Block(P, C.What, L + FVector2f(0, 88), { Wide, 72 }, EFont::Bold, 28, Cream, EAlign::Center);

	// The way as a road: where it starts, what may come, and where the king waits.
	const float RoadY = 246.f;
	P.Fill(L + FVector2f(60, RoadY - 13.f), { Wide - 120.f, 26 }, Hex(0x2B3742), 13);
	for (float x = 74.f; x < Wide - 90.f; x += 36.f) P.Fill(L + FVector2f(x, RoadY - 2.f), { 20, 4 }, Cream.CopyWithNewOpacity(.8f), 2);
	const auto Stop = [&](float X, FName Land, const TCHAR* Word)
	{
		const FVector2f B = L + FVector2f(X, RoadY - 62.f);
		P.Fill(B - FVector2f(5, 5), { 170, 118 }, Cream, 10);
		MenuKit::Photo(P, PictureOf(Land), B, { 160, 108 });
		MenuKit::Tag(P, B + FVector2f(80, -24), Word, EPlate::Navy, FString(), false, 21, EAlign::Center);
		MenuKit::Fitted(P, LandTitle(Trip, Zones, Land), B + FVector2f(80, 118), 176, EFont::ExtraBold, 25, Cream, EAlign::Center);
	};
	Stop(0.f, I.Start, TEXT("Start"));
	Stop(Wide - 160.f, I.End, TEXT("The king"));
	P.Image(SRoundScreens::EnemyIcon("SurferKing"), L + FVector2f(Wide - 62.f, RoadY - 6.f), { 74, 74 });
	// The car on its way.
	const float Rolls = FGameSettings::Live.bCalm ? .5f : .5f + .5f * FMath::Sin(float(FMath::Fmod(Now, 1000.)) * .7f);
	P.Standing(TripGarage::CarPicture(Book.Car()), L + FVector2f(184.f + Rolls * 34.f, RoadY - 50.f), { 74, 54 });

	float Y = 342.f;
	P.Text(I.Order.Num() ? TEXT("On the way, in this order") : I.Lands.Num() > 7 ? TEXT("On the way: every land there is") : TEXT("On the way, as you like"), L + FVector2f(Wide * .5f, Y), EFont::ExtraBold, 25, Mustard, EAlign::Center);
	Y += 36.f;
	TArray<FName> Via = I.Lands;
	if (I.Order.Num() > 2) Via = TArray<FName>(I.Order.GetData() + 1, I.Order.Num() - 2);
	const int32 N = FMath::Min(Via.Num(), 6), Row = 3;
	const float Cell = (Wide + 10.f) / FMath::Max(FMath::Min(N, Row), 1);
	if (N > Row || N < Row) // two rows of names, each with its land behind it
	{
		for (int32 i = 0; i < N; ++i)
		{
			const int32 InRow = i / Row == (N - 1) / Row ? N - i / Row * Row : Row;
			const FVector2f B = L + FVector2f((i % Row) * Cell + (Row - InRow) * Cell * .5f * (N > Row ? 1.f : 0.f), Y + (i / Row) * 58.f), Size(Cell - 10.f, 50);
			P.Fill(B - FVector2f(3, 3), Size + FVector2f(6, 6), Ink, 9);
			MenuKit::Photo(P, PictureOf(Via[i]), B, Size, 1.f, { .5f, .55f }, FLinearColor(.62f, .66f, .72f));
			MenuKit::Fitted(P, LandTitle(Trip, Zones, Via[i]), B + FVector2f(Size.X * .5f, 9), Size.X - 12.f, EFont::ExtraBold, 24, Cream, EAlign::Center, 4);
		}
		Y += N > Row ? 118.f : 62.f;
	}
	else
	{
		for (int32 i = 0; i < N; ++i)
		{
			const FVector2f B = L + FVector2f(i * Cell, Y), Size(Cell - 10.f, 50);
			MenuKit::Photo(P, PictureOf(Via[i]), B, Size, 1.f, { .5f, .55f }, FLinearColor(.62f, .66f, .72f));
			MenuKit::Fitted(P, LandTitle(Trip, Zones, Via[i]), B + FVector2f(Size.X * .5f, 9), Size.X - 12.f, EFont::ExtraBold, 24, Cream, EAlign::Center, 4);
		}
		Y += 62.f;
	}
	// From below: the button or what is missing, and above it two facts in a row.
	float Low = Tall - 32.f;
	const int32 Level = Selected > Any + Levels.Num() ? -1 : FMath::Clamp(Selected - Any - 1, -1, Levels.Num() - 1);
	const bool bLevel = Level >= 0;
	const FString Verb = Selected == Any ? FString(TEXT("Anywhere but here")) : bLevel ? Levels[Level].Name == Book.Hardness() ? FString() : FString::Printf(TEXT("Make it %s"), *Levels[Level].Title.ToLower()) : Seen == Any - 1 && Selected == Seen && C.bOpen ? FString(TEXT("Open the map")) : C.bOpen && !C.bPicked ? FString(TEXT("Take this road")) : FString();
	if (!Verb.IsEmpty())
	{
		const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
		Button(P, Spots, "Take", EPlate::Teal, Side + FVector2f(34, Low - 76.f), { Plate - 68.f, 76 }, Verb, 32, [this, T] { Press(*T, EKeys::Enter); }, &Key, true);
		Low -= 90.f;
	}
	else if (C.bPicked) { MenuKit::Tag(P, Side + FVector2f(Plate * .5f, Low - 52.f), TEXT("This is the way"), EPlate::Teal, TEXT("check"), false, 27, EAlign::Center); Low -= 68.f; }
	else if (!C.bOpen)
	{
		const float Box = C.Need > 1.f ? 112.f : 84.f;
		P.Fill(Side + FVector2f(28, Low - Box), { Plate - 56.f, Box }, Ink.CopyWithNewOpacity(.75f), 14);
		P.Image(TEXT("lock"), Side + FVector2f(40, Low - Box + 11.f), { 62, 62 });
		Block(P, C.How, Side + FVector2f(116, Low - Box + (LineCount(C.How, Wide - 76.f, Font(EFont::ExtraBold, 27)) > 1 ? 11.f : 26.f)), { Wide - 76.f, 62 }, EFont::ExtraBold, 27, Cream, EAlign::Left);
		if (C.Need > 1.f) P.Bar(Side + FVector2f(46, Low - 34.f), { Plate - 92.f, 20 }, C.Now / C.Need, Mustard, 8, true);
		Low -= Box + 12.f;
	}
	TArray<TPair<FString, FString>, TInlineAllocator<4>> Facts;
	if (const FTripPart* Part = TripCards::Find(I.Rule)) Facts.Add({ TEXT("House rule"), Part->Title });
	if (const float Pays = I.Money * TripRoutes::Level(Book.Hardness()).Money; FMath::Abs(Pays - 1.f) > .01f) Facts.Add({ TEXT("Gas money"), FString::Printf(TEXT("%d%%"), FMath::RoundToInt(Pays * 100.f)) });
	if (const int32 Best = Book.BossesOn(C.Name, Book.Hardness()); Best > 0) Facts.Add({ TEXT("Your best"), Book.Finished(C.Name, Book.Hardness()) ? FString(TEXT("Finished")) : FString::Printf(TEXT("%d of %d bosses"), FMath::Min(Best, TripSettings::BossGoal), TripSettings::BossGoal) });
	const float Fw = (Wide + 12.f) / FMath::Max(Facts.Num(), 1);
	for (int32 i = 0; i < Facts.Num() && Low - Y > 78.f; ++i)
	{
		const FVector2f B = L + FVector2f(i * Fw, Y + (Low - Y - 80.f) * .5f), Size(Fw - 12.f, 78);
		P.Fill(B, Size, NavyLight, 12);
		MenuKit::Fitted(P, Facts[i].Key, B + FVector2f(Size.X * .5f, 8), Size.X - 20.f, EFont::ExtraBold, 23, Mustard, EAlign::Center);
		MenuKit::Fitted(P, Facts[i].Value, B + FVector2f(Size.X * .5f, 36), Size.X - 20.f, EFont::ExtraBold, 29, Cream, EAlign::Center);
	}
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
	const float T = float(Now - PageAt);
	static MenuKit::FScene Scene;
	Scene.Show(PictureOf(Is.Land), Now);
	FPainter B = P;
	Scene.Paint(B, { W, H }, Now, true, .3f, FGameSettings::Live.bCalm);
	P.Layer = B.Layer;
	MenuKit::ShadeDown(P, { 0, 0 }, { W, 170 }, .55f, 0.f);
	MenuKit::Fitted(P, TEXT("Your car is still parked out there"), { W * .5f + 100.f, 26 }, W - 560.f, EFont::Sign, 52, Mustard, EAlign::Center, 6);
	ARoadTrip* Mine = &Trip;
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Back), Go = FGameSettings::Get().Hint(EAct::Accept);

	// A postcard from where it stands, with the car in front of it.
	const float Calm = FGameSettings::Live.bCalm ? 1.f : 0.f, Falls = FMath::Max(EaseOut(FMath::Clamp(T / .45f, 0.f, 1.f)), Calm);
	const FVector2f Card(FMath::Min(W - 860.f, 1060.f), H - 330.f), At(60.f + (W - 740.f - Card.X) * .25f, 150.f);
	const FPainter Q = P.Group(At + FVector2f(0.f, (1.f - Falls) * -220.f), Card, 1.f, -2.2f - (1.f - Falls) * 7.f).Faded(Falls);
	MenuKit::Postcard(Q, Card, Card.Y - 118.f, PictureOf(Is.Land), 1.05f, { .5f, .55f }, false);
	MenuKit::Fitted(Q, LandTitle(Trip, Zones, Is.Land), { 34, Card.Y - 104.f }, Card.X - 470.f, EFont::Sign, 50, Navy);
	Q.Text(TEXT("Wish you were here"), { 36, Card.Y - 48.f }, EFont::Bold, 27, DarkRed);
	P.Layer = Q.Layer;
	const float Rolls = FMath::Max(EaseOut(FMath::Clamp((T - .25f) / .7f, 0.f, 1.f)), Calm);
	const FVector2f Car(At.X + Card.X - 470.f - (1.f - Rolls) * 500.f, At.Y + Card.Y - 330.f);
	const FPainter C = P.Faded(FMath::Min(Rolls * 2.f, 1.f));
	C.Standing(TripGarage::CarPicture(Is.Car), Car, { 480, 340 });
	if (!Is.Driver.IsNone()) { C.Circle(Car + FVector2f(56, 60), 62.f, Teal, 6.f, Cream); C.Image(FChallenges::Icon(Is.Driver), Car + FVector2f(0, 2), { 112, 112 }); }
	P.Layer = C.Layer;

	const FVector2f Plate(W - 650.f, 130.f), Size(620.f, H - 130.f - 150.f);
	P.Plate(EPlate::Rivets, Plate, Size);
	P.Text(TEXT("What you left"), Plate + FVector2f(Size.X * .5f, 24), EFont::Sign, 44, Mustard, EAlign::Center);
	float Y = 104.f;
	const auto Line = [&](const TCHAR* Word, const FString& Says) { Y += Dotted(P, Plate + FVector2f(46, Y), Size.X - 92.f, Word, Says); };
	Line(TEXT("Route"), TripRoutes::Route(Is.Route).Title);
	Line(TEXT("How hard"), TripRoutes::Level(Is.Level).Title);
	Line(TEXT("On the road for"), Watch(Is.Seconds));
	Line(TEXT("Level"), FString::FromInt(Is.Rank));
	Line(TEXT("Bosses"), Is.bWon ? FString::Printf(TEXT("%d, and no end in sight"), Is.Bosses) : FString::Printf(TEXT("%d of %d"), Is.Bosses, TripSettings::BossGoal));
	const int32 Guns = FMath::Min(Is.Weapons.Num(), 8);
	if (Guns)
	{
		const float Each = FMath::Min((Size.X - 92.f) / Guns, 104.f), Of = FMath::Min(Each - 10.f, 90.f);
		P.Fill(Plate + FVector2f(36, Y + 22.f), { Size.X - 72.f, Of + 40.f }, Ink.CopyWithNewOpacity(.6f), 14);
		for (int32 i = 0; i < Guns; ++i) Badge(P, Is.Weapons[i], ETripCard::Weapon, Plate + FVector2f(Size.X * .5f + (i - (Guns - 1) * .5f) * Each, Y + 42.f + Of * .5f), Of);
		Y += Of + 76.f;
	}
	Block(P, TEXT("A new trip ends this one. Its gas money and challenges are yours either way."), Plate + FVector2f(46, FMath::Max(Y, Size.Y - 120.f)), { Size.X - 92.f, 76 }, EFont::Bold, 27, Cream, EAlign::Center);

	Button(P, Spots, "New", EPlate::Cream, { W - 1010.f, H - 120.f }, { 330, 80 }, TEXT("New trip"), 32, [this, Mine] { Say(Mine, TEXT("ui_click"), 3); bWaiting = false; TurnedAt = Now; }, Spots.Is("New") ? &Go : nullptr);
	Button(P, Spots, "GoOn", EPlate::Mustard, { W - 650.f, H - 134.f }, { 620, 104 }, TEXT("Drive on"), 46, [this, Mine] { Say(Mine, TEXT("ui_click"), 3); GoOnLater(*Mine); }, Spots.Is("GoOn") ? &Go : nullptr);
	Button(P, Spots, "Back", EPlate::Cream, { 30, 24 }, { 240, 66 }, TEXT("Back"), 26, [this, Mine] { Say(Mine, TEXT("ui_back"), 2); Leave(*Mine); }, &Key, true);
}

void FTripPages::Arriving(const FPainter& P, const ARoadTrip& R, float InW, float InH, float Shown)
{
	if (!R.Land) return;
	// In the size of the menus, because from the title the postcard simply stays.
	const float K = FMath::Min(InW / 1920.f, 1.f), W = InW / K, H = InH / K;
	const FPainter Card = P.Group({ 0, 0 }, { W, H }, K, 0.f, { 0, 0 });
	if (!FMenuWay::Arrives(Card, "RoadTrip", W, H, Shown) && Shown > 0.f)
	{
		const TArray<FLandZone>& Zones = R.Land->AllZones();
		const FLandZone& In = Zones[FMath::Clamp(R.ZoneIndex, 0, Zones.Num() - 1)];
		const FPainter Q = Card.Faded(Shown);
		Q.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28));
		Cover(Q, PictureOf(In.Name), { 0, 0 }, { W, H });
		FMenuWay::Words(Q, "RoadTrip", In.DisplayName, W, H, 1.f);
		FShaderPrep::Paint(Q, { W * .5f, H * .5f - 60.f });
		Card.Layer = Q.Layer;
	}
	P.Layer = Card.Layer;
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
	Q.Standing(TripGarage::CarPicture(R.Setup.Car), { Cx - 75.f, Ry - 132.f + 3.f * FMath::Sin(T * 24.f) * (1.f - Go) }, { 150, 110 });
	P.Layer = Q.Layer;
}
