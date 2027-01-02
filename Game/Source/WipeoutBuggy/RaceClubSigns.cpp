#include "RaceClubSigns.h"
#include "Challenges.h"
#include "GameSettings.h"
#include "Misc/DateTime.h"
#include "RaceData.h"

using namespace Sign;

void ClubSigns::Fit(const FPainter& P, const FString& Text, FVector2f At, float Room, EFont Face, float Px, const FLinearColor& Color, EAlign Align)
{
	const float K = FMath::Min(1.f, Room / FMath::Max(Measure(Text, Font(Face, Px)).X, 1.f));
	P.Text(Text, At + FVector2f(0, Px * (1.f - K) * .7f), Face, Px * K, Color, Align);
}

void ClubSigns::Trophy(const FPainter& P, int32 Which, FVector2f At, float Size)
{
	static const TCHAR* Names[] = { TEXT("trophy-gold"), TEXT("trophy-bronze"), TEXT("trophy-silver"), TEXT("trophy-gold") };
	P.Image(Names[FMath::Clamp(Which, 0, 3)], At, { Size, Size }, Which > 0 ? FLinearColor::White : FLinearColor(.02f, .05f, .09f, .75f));
}

void ClubSigns::Medal(const FPainter& P, int32 Which, FVector2f C, float R)
{
	static const FLinearColor Colors[] = { Empty, Hex(0xC47440), Hex(0xC4D2DE), Mustard };
	const FLinearColor Is = Colors[FMath::Clamp(Which, 0, 3)];
	if (Which > 0) for (const float X : { -1.f, 1.f })
	{
		const FVector2f Ribbon[4] = { C + FVector2f(X * R * .1f, -R * .3f), C + FVector2f(X * R * .75f, -R * 1.55f), C + FVector2f(X * R * 1.25f, -R * 1.35f), C + FVector2f(X * R * .7f, -R * .2f) };
		P.Shape(X > 0.f ? MakeArrayView(Ribbon, 4) : MakeArrayView(Ribbon, 4), X > 0.f ? Red : Cream);
	}
	P.Circle(C, R, Ink); P.Circle(C, R * .86f, Is);
	if (Which > 0) { P.Circle(C, R * .62f, FMath::Lerp(Is, Ink, .22f)); P.Star(C, R * .5f, Is); }
}

void ClubSigns::Face(const FPainter& P, FName Who, FName Driver, FVector2f C, float R, bool bHere, bool bDark)
{
	const bool bYou = Who == "You";
	P.Circle(C, R, bHere ? Mustard : Cream); P.Circle(C, R * .9f, Ink); P.Circle(C, R * .83f, Teal);
	P.Image(bYou ? FChallenges::Icon(Driver, true) : TEXT("rival-") + Who.ToString().ToLower(), C - FVector2f(R, R) * .83f, FVector2f(R, R) * 1.66f, bDark ? FLinearColor(.05f, .08f, .12f) : FLinearColor::White);
}

FString ClubSigns::CoursePicture(FName Course)
{
	const FString Own = TEXT("race-") + Course.ToString().ToLower();
	return HasPicture(Own) ? Own : Course == "SaltRush" ? FString(TEXT("race-start")) : FString();
}

void ClubSigns::CourseShot(const FPainter& P, FName Course, FVector2f At, FVector2f Size, bool bDark)
{
	P.Outlined(At, Size, Teal, 9, 3);
	const FString Shot = CoursePicture(Course);
	if (Shot.IsEmpty()) return;
	// Cut to the frame, never squeezed.
	const FVector2f Is = PictureSize(Shot);
	const float K = FMath::Max(Size.X / FMath::Max(Is.X, 1.f), Size.Y / FMath::Max(Is.Y, 1.f));
	P.Out.PushClip(FSlateClippingZone(P.Geo.ToPaintGeometry(Size, FSlateLayoutTransform(At))));
	P.Image(Shot, At + (Size - Is * K) * .5f, Is * K, bDark ? FLinearColor(.3f, .32f, .38f) : FLinearColor::White);
	P.Out.PopClip();
}

void ClubSigns::Table(const FPainter& P, const TArray<FRaceStanding>& List, FName Driver, FVector2f At, FVector2f Size, bool bLast)
{
	const float Row = Size.Y / FMath::Max(List.Num(), 1), Px = FMath::Min(34.f, Row * .58f);
	for (int32 i = 0; i < List.Num(); ++i)
	{
		const FRaceStanding& S = List[i];
		const bool bYou = S.Who == "You";
		const float Y = At.Y + i * Row, Mid = Y + Row * .5f;
		const FLinearColor C = bYou ? Ink : Cream;
		P.Fill({ At.X, Y + 2 }, { Size.X, Row - 4 }, bYou ? Mustard : Hex(0x0E1B28, i % 2 ? .25f : .45f), 10);
		P.Text(FString::FromInt(i + 1), { At.X + 40, Mid - Px * .72f }, EFont::Sign, Px, C, EAlign::Center);
		Face(P, S.Who, Driver, { At.X + 104, Mid }, FMath::Min(Row * .46f, 30.f));
		P.Text(bYou ? FString(TEXT("You")) : S.Who.ToString(), { At.X + 152, Mid - Px * .62f }, EFont::ExtraBold, Px, C);
		if (bLast && S.Last > 0) P.Text(FString::Printf(TEXT("+%d"), FRaceClub::PointsFor(S.Last)), { At.X + Size.X - 130, Mid - Px * .56f }, EFont::Bold, Px * .9f, bYou ? Ink : Hex(0xFBF0D0, .7f), EAlign::Right);
		P.Text(FString::FromInt(S.Points), { At.X + Size.X - 26, Mid - Px * .68f }, EFont::Black, Px * 1.12f, C, EAlign::Right);
	}
}

void ClubSigns::Podium(const FPainter& P, const FRaceClub::FPrize& Prize, FName Driver, FVector2f At, FVector2f Size, float T)
{
	const bool bCalm = FGameSettings::Live.bCalm;
	const float Third = Size.X / 3.f, Floor = At.Y + Size.Y;
	static const int32 Spot[] = { 1, 0, 2 };
	static const float High[] = { .46f, .32f, .22f };
	static const FLinearColor Tops[] = { Mustard, Hex(0xC4D2DE), Hex(0xC47440) };
	// The third comes first, and the winner last.
	for (int32 i = FMath::Min(3, Prize.Table.Num()) - 1; i >= 0; --i)
	{
		const float Since = T - .25f - (2 - i) * .35f;
		if (Since < 0.f && !bCalm) continue;
		const float Up = bCalm ? 1.f : Pop(Since / .4f), Tall = Size.Y * High[i] * Up, X = At.X + Spot[i] * Third, Top = Floor - Tall;
		const bool bYou = Prize.Table[i].Who == "You";
		P.Outlined({ X + 8, Top }, { Third - 16, Tall }, NavyLight, 10, 4);
		P.Fill({ X + 8, Top }, { Third - 16, FMath::Min(20.f, Tall) }, Tops[i], 8);
		if (const float Px = FMath::Min(54.f, Tall * .46f); Px > 30.f) P.Text(FString::FromInt(i + 1), { X + Third * .5f, Top + (Tall + 20.f) * .5f - Px * .7f }, EFont::Sign, Px, Tops[i], EAlign::Center);
		const float R = FMath::Min(Third * .3f, 74.f);
		Face(P, Prize.Table[i].Who, Driver, { X + Third * .5f, Top - R - 46 }, R, bYou);
		P.Text(bYou ? FString(TEXT("You")) : Prize.Table[i].Who.ToString(), { X + Third * .5f, Top - 42 }, EFont::ExtraBold, 30, bYou ? Mustard : Cream, EAlign::Center);
		if (bYou && Since > .3f)
		{
			float An = 0.f; const float S = bCalm ? 1.f : Slam((Since - .3f) / .35f, An);
			const float Duck = FMath::Min(Third * .62f, 170.f);
			const FPainter Q = P.Group({ X + Third * .5f + R * .35f, Top - Duck - 6 }, { Duck, Duck }, S, An + 8.f);
			Trophy(Q, Prize.Trophy, { 0, 0 }, Duck);
			P.Layer = Q.Layer;
		}
	}
}

FString ClubSigns::PrizeTitle(const FRaceClub::FPrize& Prize)
{
	static const TCHAR* Titles[] = { TEXT("NO DUCK TODAY"), TEXT("BRONZE DUCK!"), TEXT("SILVER DUCK!"), TEXT("GOLDEN DUCK!") };
	return Titles[FMath::Clamp(Prize.Trophy, 0, 3)];
}

FString ClubSigns::PrizeText(const FRaceClub::FPrize& Prize)
{
	const FRaceCupRow* C = FRaceCupRow::Of(Prize.Cup);
	const FString Cup = C ? C->Title : FString();
	switch (Prize.Trophy)
	{
	case 3: return TEXT("You win the ") + Cup + TEXT(". The duck has been told to look happy about it.");
	case 2: return TEXT("Second in the ") + Cup + TEXT(". This duck was gold until it heard.");
	case 1: return TEXT("Third in the ") + Cup + TEXT(". It's the color of an old tap, but it's yours.");
	default: return TEXT("The first three in the ") + Cup + TEXT(" get a duck. You get a wave from the duck.");
	}
}

FString ClubSigns::UntilTomorrow()
{
	const int32 Left = 86400 - int32(FDateTime::UtcNow().ToUnixTimestamp() % 86400);
	return Left >= 3600 ? FString::Printf(TEXT("%d h %d min"), Left / 3600, Left % 3600 / 60) : FString::Printf(TEXT("%d min"), FMath::Max(Left / 60, 1));
}
