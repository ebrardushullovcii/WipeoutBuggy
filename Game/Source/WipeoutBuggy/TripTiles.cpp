// Draws the pages of the garage that are made of tiles, and reads their keys. What is on them comes from a FTripTilePage.
#include "TripExtras.h"
#include "InputCoreTypes.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripScreens.h"
#include "TripSigns.h"

using namespace TripSigns;

namespace
{
	constexpr float Grid = 1260.f, Space = 12.f, Top = 218.f;

	void Face(const FPainter& P, const FTripTile& T, FVector2f At, FVector2f Box)
	{
		const FLinearColor Tint = T.bHidden ? FLinearColor(.02f, .03f, .05f, .9f) : T.bOpen ? FLinearColor::White : FLinearColor(.16f, .18f, .2f, .85f);
		const float S = FMath::Min(Box.X, Box.Y);
		if (!T.Icon.IsEmpty() && HasPicture(T.Icon)) { if (T.bCar) P.Standing(T.Icon, At, Box, Tint); else P.Image(T.Icon, At + (Box - FVector2f(S, S)) * .5f, { S, S }, Tint); return; }
		const FVector2f Mid = At + Box * .5f;
		P.Circle(Mid, S * .44f, T.bOpen && !T.bHidden ? T.Color : Tint, S * .035f, Ink);
		if (T.bHidden) P.Text(TEXT("?"), Mid - FVector2f(0.f, S * .36f), EFont::Sign, S * .5f, Foam, EAlign::Center);
		else P.Star(Mid, S * .26f, T.bOpen ? Mustard : Foam.CopyWithNewOpacity(.35f));
	}
}

void FTripPages::PaintTiles(const FPainter& P, ARoadTrip& Trip, const FTripTilePage& Of, float W, float H)
{
	const TArray<FTripTile> All = Of.Tiles(Filter);
	const TArray<FString> Filters = Of.Filters();
	Selected = FMath::Clamp(Selected, 0, FMath::Max(All.Num() - 1, 0));
	const float Left = W * .5f - 900.f, Low = H - 124.f;
	const int32 Wide = FMath::Max(Of.Columns(), 1);
	float Y = Top;
	ARoadTrip* T = &Trip;
	if (Filters.Num() > 1)
	{
		const float Each = FMath::Min((Grid + 8.f) / Filters.Num(), 210.f);
		for (int32 i = 0; i < Filters.Num(); ++i)
		{
			const FVector2f At(Left + i * Each, Y - 8.f), Size(Each - 8.f, 46.f);
			P.Fill(At, Size, i == Filter ? Teal : Ink, 10);
			P.Text(Filters[i], At + FVector2f(Size.X * .5f, 10.f), EFont::ExtraBold, Fit(Filters[i], EFont::ExtraBold, 23, Size.X - 16.f), i == Filter ? Cream : Foam, EAlign::Center);
			Spots.Add({ FName(*FString::Printf(TEXT("Only%d"), i)), At, Size, [this, i] { Filter = i; Selected = 0; }, true });
		}
		Y += 52.f;
	}
	const bool bOwn = Of.Draw(P, Filter, Selected, { Left, Y }, { Grid, Low - Y }, [&](int32 i, FVector2f At, FVector2f Size) { Spots.Add({ FName(*FString::Printf(TEXT("Tile%d"), i)), At, Size, [this, T, i] { Selected = i; Press(*T, EKeys::Enter); }, true }); });
	const float TileW = (Grid - Space * (Wide - 1)) / Wide, High = FMath::Min(TileW * .92f, 196.f);
	const int32 Rows = FMath::Max(FMath::FloorToInt((Low - Y + Space) / (High + Space)), 1), Last = FMath::Max(0, (All.Num() + Wide - 1) / Wide - Rows), First = FMath::Clamp(Selected / Wide - Rows / 2, 0, Last);
	for (int32 i = First * Wide; i < FMath::Min(All.Num(), (First + Rows) * Wide) && !bOwn; ++i)
	{
		const FTripTile& C = All[i];
		const FVector2f At(Left + (i % Wide) * (TileW + Space), Y + (i / Wide - First) * (High + Space)), Size(TileW, High);
		P.Plate(C.bPicked ? EPlate::Teal : EPlate::Navy, At, Size);
		if (i == Selected) P.FocusRing(At, Size);
		Spots.Add({ FName(*FString::Printf(TEXT("Tile%d"), i)), At, Size, [this, T, i] { Selected = i; Press(*T, EKeys::Enter); }, true });
		Face(P, C, At + FVector2f(14, 10), { TileW - 28, High - (C.Most ? 66.f : 50.f) });
		const FString Title = C.bHidden ? FString(TEXT("???")) : C.Title;
		P.Text(Title, At + FVector2f(TileW * .5f, High - 36), EFont::ExtraBold, Fit(Title, EFont::ExtraBold, 20, TileW - 20), C.bOpen && !C.bHidden ? Cream : Foam.CopyWithNewOpacity(.6f), EAlign::Center);
		if (C.Most) Dots(P, At + FVector2f(TileW * .5f - (FMath::Min(C.Most, 10) - 1) * 7.3f, High - 48.f), C.Level, FMath::Min(C.Most, 10), 5.f);
		if (!C.bOpen && !C.bHidden) P.Image(TEXT("lock"), At + FVector2f(TileW * .5f - 26, High * .5f - 46), { 52, 52 });
		if (!C.Note.IsEmpty()) P.Text(C.Note, At + FVector2f(14, 10), EFont::ExtraBold, 22, C.bFaint ? Foam.CopyWithNewOpacity(.6f) : Mustard, EAlign::Left, 3);
		if (C.bPicked) P.Piece(TEXT("check"), At + FVector2f(TileW - 42, 8), { 34, 34 });
		else if (C.bNew) P.Circle(At + FVector2f(TileW - 20, 20), 10.f, Red, 3.f, Cream);
	}
	// Where the list goes on, above or below.
	if (Last > 0 && !bOwn)
	{
		const float Tall = Rows * (High + Space) - Space, Part = Tall / (Last + Rows);
		P.Fill({ Left - 18.f, Y }, { 7.f, Tall }, Ink, 3.5f);
		P.Fill({ Left - 18.f, Y + First * Part }, { 7.f, Rows * Part }, Mustard, 3.5f);
	}
	if (const FString Line = Of.Line(); !Line.IsEmpty() && !bOwn) P.Text(Line, { Left + Grid * .5f, H - 112.f }, EFont::Sign, 28, Mustard, EAlign::Center, 4);

	const FVector2f Side(Left + Grid + 24.f, Top);
	const float Room = 1800.f - Grid - 24.f, Tall = Low - Top;
	P.Plate(EPlate::Cream, Side, { Room, Tall });
	FString Verb;
	if (All.IsValidIndex(Selected))
	{
		const FTripTile& C = All[Selected];
		const bool bLocked = !C.bOpen && !C.How.IsEmpty();
		const float Foot = bLocked ? 190.f : 30.f;
		Face(P, C, Side + FVector2f(30, 24), { Room - 60, 220 });
		const FString Title = C.bHidden ? FString(TEXT("???")) : C.Title;
		P.Text(Title, Side + FVector2f(Room * .5f, 254), EFont::Sign, Fit(Title, EFont::Sign, 42, Room - 60), Navy, EAlign::Center);
		float At = 314.f;
		if (C.Most) { Dots(P, Side + FVector2f(Room * .5f - (FMath::Min(C.Most, 20) - 1) * 10.f, At + 8.f), C.Level, FMath::Min(C.Most, 20), 7.f); At += 34.f; }
		Block(P, C.What, Side + FVector2f(34, At), { Room - 68, FMath::Max(Tall - At - Foot, 40.f) }, EFont::Bold, 26, Ink, EAlign::Center);
		if (bLocked)
		{
			P.Text(TEXT("Locked"), Side + FVector2f(Room * .5f, Tall - 184.f), EFont::Sign, 28, DarkRed, EAlign::Center);
			Block(P, C.How, Side + FVector2f(34, Tall - 144.f), { Room - 68, 76.f }, EFont::ExtraBold, 24, Ink, EAlign::Center);
			if (C.Need > 0.f) P.Bar(Side + FVector2f(50, Tall - 52), { Room - 100, 24 }, C.Now / FMath::Max(C.Need, .001f), Mustard, 8, true);
		}
		Verb = Of.Verb(C);
	}
	FString Keys;
	const auto Say = [&Keys](const FString& Key, const FString& What) { Keys += (Keys.IsEmpty() ? TEXT("") : TEXT("      ")) + Key + TEXT("  ") + What; };
	if (!Verb.IsEmpty()) Say(P.bPad ? TEXT("A") : TEXT("Enter"), Verb);
	if (Filters.Num() > 1) Say(P.bPad ? TEXT("X") : TEXT("F"), TEXT("Show others"));
	if (Of.CanDriveOff(Filter)) Say(P.bPad ? TEXT("Y") : TEXT("Space"), TEXT("Drive"));
	Say(P.bPad ? TEXT("B") : TEXT("Esc"), TEXT("Back"));
	P.Text(Keys, { W * .5f, H - 64.f }, EFont::ExtraBold, 26, Cream, EAlign::Center, 4);
}

/** Before a part of the garage is open: what it will be good for, and what to do for it. */
void FTripPages::PaintLocked(const FPainter& P, const FTripGoal& How, const FString& What, float W, float H)
{
	const FVector2f Size(900, 430), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Navy, At, Size);
	P.Image(TEXT("lock"), At + FVector2f(Size.X * .5f - 52, 34), { 104, 104 });
	Block(P, What, At + FVector2f(60, 158), { Size.X - 120, 76 }, EFont::Bold, 30, Cream, EAlign::Center);
	Block(P, How.What, At + FVector2f(60, 250), { Size.X - 120, 76 }, EFont::ExtraBold, 32, Mustard, EAlign::Center);
	P.Bar(At + FVector2f(150, 348), { Size.X - 300, 28 }, How.Now / FMath::Max(How.Need, .001f), Mustard, 9, true);
	P.Text(P.bPad ? TEXT("Y  Drive      B  Back") : TEXT("Space  Drive      Esc  Back"), { W * .5f, H - 64.f }, EFont::ExtraBold, 26, Cream, EAlign::Center, 4);
}
