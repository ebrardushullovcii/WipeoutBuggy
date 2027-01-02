// The small signs on a chest's cards: the facts behind them and how they look.
#include "CardSigns.h"
#include "Fingers.h"
#include "FlyerFacts.h"
#include "GameData.h"
#include "Loadout.h"
#include "SignKit.h"

using namespace Sign;

namespace
{
	using ESays = FCardSigns::ESays;

	/** The words that weapons.csv and card_signs.csv use. */
	bool Read(FName Word, ESays& Out)
	{
		static const TMap<FName, ESays> Known = { { "Always", ESays::Itself }, { "Itself", ESays::Itself }, { "Drive", ESays::Drive }, { "Boost", ESays::Boost }, { "Drift", ESays::Drift }, { "Landing", ESays::Jump }, { "Jump", ESays::Jump }, { "Ram", ESays::Ram }, { "Fast", ESays::Fast },
			{ "Tricks", ESays::Tricks }, { "Towers", ESays::Towers }, { "Strong", ESays::Strong }, { "Grows", ESays::Grows }, { "Hits", ESays::Flyers } };
		const ESays* S = Known.Find(Word);
		if (S) Out = *S;
		return S != nullptr;
	}

	/** The first level already gives at least a third of what the last one gives, of everything it changes. */
	bool StrongFromTheStart(const FEffectInfo& E)
	{
		const auto Third = [](const float (&L)[3]) { return FMath::Abs(L[0]) * 3.f >= FMath::Abs(L[2]) * .999f; };
		return Third(E.Level) && Third(E.Level2);
	}
}

TArray<ESays, TInlineAllocator<3>> FCardSigns::Of(const FLoadout& Load, const FOffer& O)
{
	TArray<ESays, TInlineAllocator<3>> Out;
	const FGameData& D = FGameData::Get();
	const FDataRow* Row = D.Table("card_signs").Find(O.Name);
	const FWeaponInfo* W = O.bEffect ? nullptr : Load.Weapon(O.Name);
	const FEffectInfo* E = O.bEffect ? Load.Effect(O.Name) : nullptr;
	ESays S;
	if (Row && Read(Row->Name("Does"), S)) Out.Add(S);
	else if (E) Out.Add(ESays::Itself);
	else if (W && Read(W->Trigger, S)) Out.Add(S);

	if (O.To >= FMath::RoundToInt(D.Rule(O.bEffect ? "EffectMaxLevel" : "WeaponMaxLevel"))) Out.Add(ESays::Grown);
	else if (E) Out.Add(StrongFromTheStart(*E) ? ESays::Strong : ESays::Grows);
	else if (Row && Read(Row->Name("AtFirst"), S)) Out.Add(S);

	// An effect only has this one when it hurts somebody itself.
	if (W) Out.Add(W->FlyerDamage <= 0.f ? ESays::NoFlyers : W->FlyerDamage < .5f ? ESays::FewFlyers : ESays::Flyers);
	else if (Row && Read(Row->Name("Flyers"), S)) Out.Add(S);
	return Out;
}

void FCardSigns::Words(ESays S, FString& First, FString& Second)
{
	switch (S)
	{
	case ESays::Itself: First = TEXT("Works by"); Second = TEXT("itself"); return;
	case ESays::Drive: First = TEXT("When you"); Second = TEXT("drive"); return;
	case ESays::Boost: First = TEXT("When you"); Second = TEXT("boost"); return;
	case ESays::Drift: First = TEXT("When you"); Second = TEXT("drift"); return;
	case ESays::Jump: First = TEXT("When you"); Second = TEXT("jump"); return;
	case ESays::Ram: First = TEXT("When you"); Second = TEXT("ram"); return;
	case ESays::Fast: First = TEXT("When you"); Second = TEXT("go fast"); return;
	case ESays::Tricks: First = TEXT("When you"); Second = TEXT("do tricks"); return;
	case ESays::Towers: First = TEXT("Needs"); Second = TEXT("towers"); return;
	case ESays::Strong: First = TEXT("Strong"); Second = TEXT("now"); return;
	case ESays::Grows: First = TEXT("Grows"); Second.Reset(); return;
	case ESays::Grown: First = TEXT("Fully"); Second = TEXT("grown"); return;
	case ESays::Flyers: First = TEXT("Hits"); Second = TEXT("flyers"); return;
	case ESays::FewFlyers: First = TEXT("Weak on"); Second = TEXT("flyers"); return;
	case ESays::NoFlyers: First = TEXT("Misses"); Second = TEXT("flyers"); return;
	}
}

namespace
{
	/** About 34 px around C. Mustard is what you do or get, and grey is what it can't do. */
	void Picture(const FPainter& P, ESays S, FVector2f C)
	{
		const auto At = [C](float X, float Y) { return C + FVector2f(X, Y); };
		const auto Bolt = [&](float Size, const FLinearColor& Color)
		{
			P.Shape({ At(3 * Size, -17 * Size), At(-11 * Size, 3 * Size), At(1 * Size, 3 * Size) }, Color);
			P.Shape({ At(-3 * Size, 17 * Size), At(11 * Size, -3 * Size), At(-1 * Size, -3 * Size) }, Color);
		};
		switch (S)
		{
		case ESays::Itself:
		{
			// Goes round and round without you.
			TArray<FVector2f> Ring;
			for (int32 i = 0; i <= 18; ++i) { const float A = FMath::DegreesToRadians(-40.f + i * 16.f); Ring.Add(At(12.f * FMath::Cos(A), 12.f * FMath::Sin(A))); }
			P.Line(Ring, Teal, 5.f);
			P.Shape({ At(-3, -20), At(8, -11), At(-4, -4) }, Teal);
			P.Circle(C, 4.f, Cream);
			break;
		}
		case ESays::Boost:
		case ESays::Fast:
			for (int32 i = 0; i < 2; ++i) P.Line({ At(-12.f + i * 13.f, -12), At(-1.f + i * 13.f, 0), At(-12.f + i * 13.f, 12) }, S == ESays::Boost ? Orange : WaterLight, 6.f);
			break;
		case ESays::Drive:
			// A wheel.
			P.Circle(C, 15.f, Cream);
			P.Circle(C, 9.f, Hex(0x0E1B28));
			P.Circle(C, 4.f, Orange);
			break;
		case ESays::Drift:
			// Two tire marks around a corner.
			for (int32 i = 0; i < 2; ++i) P.Line({ At(-15.f + i * 10.f, 15), At(-13.f + i * 9.f, 3), At(-6.f + i * 7.f, -7.f + i * 4.f), At(4.f + i * 3.f, -13.f + i * 8.f), At(16, -15.f + i * 11.f) }, Orange, 5.f);
			break;
		case ESays::Jump:
			P.Line({ At(-15, 15), At(15, 15) }, Cream, 4.f);
			P.Line({ At(0, 9), At(0, -10) }, Orange, 6.f);
			P.Shape({ At(0, -19), At(11, -5), At(-11, -5) }, Orange);
			break;
		case ESays::Ram:
			P.Star(C, 18.f, Orange, 12.f);
			break;
		case ESays::Tricks:
		{
			// A loop, with the way in and out.
			TArray<FVector2f> Loop = { At(-17, 13) };
			for (int32 i = 0; i <= 14; ++i) { const float A = FMath::DegreesToRadians(90.f - i * 360.f / 14.f); Loop.Add(At(11.f * FMath::Cos(A), 2.f + 11.f * FMath::Sin(A))); }
			Loop.Add(At(17, 13));
			P.Line(Loop, Orange, 5.f);
			break;
		}
		case ESays::Towers:
			P.Fill(At(-7, -6), { 14, 22 }, Orange, 2);
			P.Fill(At(-13, -15), { 26, 10 }, Cream, 3);
			P.Fill(At(-13, 13), { 26, 5 }, Cream, 2);
			break;
		case ESays::Strong:
			Bolt(1.f, Mustard);
			break;
		case ESays::Grows:
			for (int32 i = 0; i < 3; ++i) P.Fill(At(-15.f + i * 11.f, 5.f - i * 10.f), { 8, 11.f + i * 10.f }, i == 2 ? Green : Hex(0x6CC24A, .45f + .2f * i), 2);
			break;
		case ESays::Grown:
			for (int32 i = 0; i < 3; ++i) P.Fill(At(-15.f + i * 11.f, 5.f - i * 10.f), { 8, 11.f + i * 10.f }, Mustard, 2);
			break;
		case ESays::Flyers:
			FFlyerFacts::Kite(P, At(0, -2), 26.f);
			break;
		case ESays::FewFlyers:
			FFlyerFacts::Kite(P.Faded(.5f), At(0, -2), 26.f);
			break;
		case ESays::NoFlyers:
		{
			const FPainter Pale = P.Faded(.4f);
			FFlyerFacts::Kite(Pale, At(0, -2), 26.f);
			P.Layer = FMath::Max(P.Layer, Pale.Layer);
			P.Line({ At(-14, 15), At(14, -17) }, Ink, 9.f);
			P.Line({ At(-14, 15), At(14, -17) }, Red, 5.f);
			break;
		}
		}
	}
}

void FCardSigns::Paint(const FPainter& P, const FLoadout& Load, const FOffer& O, FVector2f At, float Wide)
{
	const auto All = Of(Load, O);
	if (All.IsEmpty()) return;
	const bool bTouch = Fingers::Used(); // bigger letters on a phone, and less air around them
	const float Gap = 6.f, PictureWide = bTouch ? 41.f : 44.f, Px = bTouch ? 25.f : 22.f, Air = bTouch ? 5.f : 16.f;
	const float Cell = (Wide - Gap * (All.Num() - 1)) / All.Num();
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FVector2f A = At + FVector2f(i * (Cell + Gap), 0);
		P.Fill(A, { Cell, High }, Hex(0x0E1B28, .82f), 10);
		FString First, Second;
		Words(All[i], First, Second);
		const float Text = FMath::Max(Measure(First, Font(EFont::ExtraBold, Px)).X, Measure(Second, Font(EFont::ExtraBold, Px)).X), Room = Cell - PictureWide - Air, Fits = FMath::Min(1.f, Room / FMath::Max(Text, 1.f));
		// Picture and words sit in the middle together, so two wide signs look as tidy as three.
		const float X = A.X + (Cell - PictureWide - Text * Fits) * .5f;
		const bool bNo = All[i] == ESays::NoFlyers || All[i] == ESays::FewFlyers;
		const FLinearColor Color = bNo ? Hex(0xB9C4CC) : Cream;
		Picture(P, All[i], { X + PictureWide * .5f - 3.f, A.Y + High * .5f });
		if (Second.IsEmpty()) { P.Text(First, { X + PictureWide, A.Y + (bTouch ? 16 : 18) }, EFont::ExtraBold, Px * Fits, Color); continue; }
		P.Text(First, { X + PictureWide, A.Y + (bTouch ? 3 : 6) }, EFont::ExtraBold, Px * Fits, Color);
		P.Text(Second, { X + PictureWide, A.Y + (bTouch ? 29 : 30) }, EFont::ExtraBold, Px * Fits, Color);
	}
}
