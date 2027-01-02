// The board at the end of a trip that shows what it has opened, one big card after the other. It comes before the numbers, and one press goes on.
#include "TripScreens.h"
#include "InputCoreTypes.h"
#include "RoadTrip.h"
#include "TripAlbum.h"
#include "TripBook.h"
#include "TripSettings.h"
#include "TripSigns.h"

using namespace TripSigns;

namespace { constexpr int32 MostCards = 5; }

/** What was met and hasn't been shown. Money is no card, it only adds up below. */
TArray<FTripGoal> FTripPages::Unwrapped() const
{
	TArray<FTripGoal> Out;
	for (const FTripGoal& G : FTripBook::Get().Fresh()) if (!Shown.Contains(G.Name) && !G.bHad) Out.Add(G);
	return Out;
}

bool FTripPages::HasReveal(const ARoadTrip& Trip) const
{
	if (!TripSettings::bChallenges || Trip.bPauseTrip || !IsStopped(Trip)) return false;
	return Unwrapped().ContainsByPredicate([](const FTripGoal& G) { return G.Kind != "Money"; });
}

void FTripPages::EndReveal()
{
	for (const FTripGoal& G : Unwrapped()) Shown.Add(G.Name);
	PageAt = Now - .35; // the board with the numbers drops in now
	Spots.Begin(); Spots.Focus("First");
}

void FTripPages::Reveal(const FPainter& P, ARoadTrip& R, float W, float H)
{
	const float T = float(Now - PageAt);
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f * FMath::Min(T * 3.f, 1.f)));
	// Something for the next trip first, then the cards. Two challenges can open the same thing.
	TArray<FTripGoal> New;
	int32 Pay = 0;
	for (const FTripGoal& G : Unwrapped())
		if (G.Kind == "Money") Pay += FCString::Atoi(*G.Opens.Replace(TEXT(","), TEXT("")));
		else if (!New.ContainsByPredicate([&G](const FTripGoal& X) { return X.Kind == G.Kind && X.Thing == G.Thing; })) New.Add(G);
	const auto First = [](const FTripGoal& G) { return G.Kind == "Feature" ? 0 : G.Kind == "Car" ? 1 : G.Kind == "Driver" ? 2 : G.Kind == "Card" ? 4 : G.Kind == "Skill" || G.Kind == "Skill3" || G.Kind == "Target" || G.Kind == "Local" ? 5 : 3; };
	New.StableSort([&First](const FTripGoal& A, const FTripGoal& B) { return First(A) < First(B); });

	float Y, An; Drop(T / .75f, Y, An);
	const FString Title = R.IsOver() && !R.bWonTrip ? TEXT("NOT FOR NOTHING!") : TEXT("LOOK WHAT YOU WON!");
	const FPainter S = P.Group({ W * .5f - 440, -14 + Y }, { 880, 176 }, 1, An, { .5f, -1.1f });
	S.Rope(120, 0); S.Rope(742, 0); S.Plate(EPlate::Rivets, { 0, 0 }, { 880, 176 });
	S.Text(Title, { 440, 30 }, EFont::Sign, Fit(Title, EFont::Sign, 72, 780.f), Mustard, EAlign::Center);
	const FString Line = New.Num() == 1 ? FString(TEXT("This is yours from now on")) : FString::Printf(TEXT("These %d are yours from now on"), New.Num());
	S.Text(Line, { 440, 118 }, EFont::Bold, 30, Cream, EAlign::Center);
	P.Layer = S.Layer;

	const int32 Many = FMath::Min(New.Num(), MostCards);
	const float Space = 24.f, Wide = FMath::Min(344.f, (W - 80.f - Space * (Many - 1)) / Many), High = FMath::Min(600.f, H - (New.Num() > MostCards ? 470.f : 400.f)), Left = (W - Many * Wide - (Many - 1) * Space) * .5f;
	for (int32 i = 0; i < Many; ++i)
	{
		const float In = EaseOut(FMath::Clamp((T - .45f - .16f * i) / .32f, 0.f, 1.f));
		if (In <= 0.f) break;
		const FTripGoal& G = New[i];
		const FTripTile Tile = TripAlbum::TileOf(G.Kind, G.Thing);
		const FPainter Q = P.Faded(In);
		const FVector2f At(Left + i * (Wide + Space), 232.f + (1.f - In) * 90.f);
		Q.Plate(EPlate::Cream, At, { Wide, High });
		const FString Word = G.Opens.Contains(TEXT(": ")) ? G.Opens.Left(G.Opens.Find(TEXT(": "))) : G.Kind == "Skill" || G.Kind == "Skill3" ? FString(TEXT("Practice")) : FString(TEXT("New"));
		Q.Fill(At + FVector2f(Wide * .5f - 84, 20), { 168, 40 }, DarkRed, 12);
		Q.Text(Word, At + FVector2f(Wide * .5f, 25), EFont::ExtraBold, Fit(Word, EFont::ExtraBold, 24, 150.f), Cream, EAlign::Center);
		const float Pic = FMath::Min(Wide - 60.f, 210.f);
		if (!Tile.Icon.IsEmpty() && HasPicture(Tile.Icon)) { if (Tile.bCar) Q.Standing(Tile.Icon, At + FVector2f(20, 76), { Wide - 40, Pic }); else Q.Image(Tile.Icon, At + FVector2f((Wide - Pic) * .5f, 76), { Pic, Pic }); }
		else { const FVector2f Mid = At + FVector2f(Wide * .5f, 76 + Pic * .5f); Q.Circle(Mid, Pic * .42f, Tile.Color, 7.f, Ink); Q.Star(Mid, Pic * .26f, Mustard); }
		Q.Text(Tile.Title, At + FVector2f(Wide * .5f, 84 + Pic), EFont::Sign, Fit(Tile.Title, EFont::Sign, 36, Wide - 64), Navy, EAlign::Center);
		Block(Q, Tile.What, At + FVector2f(26, 138 + Pic), { Wide - 52, High - Pic - 138 - 96 }, EFont::Bold, 25, Ink, EAlign::Center);
		Q.Fill(At + FVector2f(14, High - 84), { Wide - 28, 68 }, Navy, 12);
		Q.Piece(TEXT("check"), At + FVector2f(26, High - 66), { 32, 32 });
		Q.Text(G.Title, At + FVector2f(68, High - 64), EFont::ExtraBold, Fit(G.Title, EFont::ExtraBold, 26, Wide - 96), Cream);
		P.Layer = FMath::Max(P.Layer, Q.Layer);
	}
	FString Rest = New.Num() > Many ? FString::Printf(TEXT("and %d more in the garage"), New.Num() - Many) : FString();
	if (Pay > 0) Rest = FString::Printf(TEXT("+%s gas money from challenges"), *Number(Pay)) + (Rest.IsEmpty() ? FString() : TEXT("   ") + Rest);
	// The others are there too, small.
	const int32 Small = FMath::Min(New.Num() - Many, FMath::FloorToInt((W - 80.f) / 70.f));
	for (int32 i = 0; i < Small; ++i)
	{
		const float In = EaseOut(FMath::Clamp((T - .5f - .16f * Many - .05f * i) / .25f, 0.f, 1.f));
		if (In <= 0.f) break;
		const FTripTile Tile = TripAlbum::TileOf(New[Many + i].Kind, New[Many + i].Thing);
		const FVector2f At((W - Small * 70.f) * .5f + i * 70.f, 240.f + High + (1.f - In) * 30.f);
		const FPainter Q = P.Faded(In);
		Q.Circle(At + FVector2f(35, 30), 29.f, Cream, 4.f, Ink);
		if (!Tile.Icon.IsEmpty() && HasPicture(Tile.Icon)) { if (Tile.bCar) Q.Standing(Tile.Icon, At + FVector2f(7, 6), { 56, 46 }); else Q.Image(Tile.Icon, At + FVector2f(11, 6), { 48, 48 }); }
		else Q.Star(At + FVector2f(35, 30), 17.f, Mustard);
		P.Layer = FMath::Max(P.Layer, Q.Layer);
	}
	if (!Rest.IsEmpty() && Small <= 0) P.Text(Rest, { W * .5f, 242.f + High }, EFont::Sign, 30, Mustard, EAlign::Center, 4);
	else if (!Rest.IsEmpty()) P.Text(Rest, { W * .5f + 214.f, H - 86.f }, EFont::Sign, Fit(Rest, EFont::Sign, 26, W * .5f - 254.f), Mustard, EAlign::Left, 4);
	if (T < .95f) return;
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	Button(P, Spots, "First", EPlate::Mustard, { W * .5f - 170.f, H - 116.f }, { 340, 88 }, TEXT("Nice"), 32, [this] { EndReveal(); }, &Key);
}
