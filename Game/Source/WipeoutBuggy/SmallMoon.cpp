// The moon's small surprises. Crater Mice so far, Mint Condition follows. The pictures are in art/small-surprises/new-maps, the guide is docs/small-surprises-new-maps.md.
#include "BuggyPawn.h"
#include "FxField.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "SmallNewMaps.h"

using namespace SmallTools;

namespace MoonFacts
{
	static const FLinearColor Cheese(0.95f, 0.78f, 0.25f), Rind(0.75f, 0.5f, 0.1f), Dark(0.2f, 0.13f, 0.03f), Suit(0.92f, 0.92f, 0.96f), Glass(0.55f, 0.85f, 1.f), Fur(0.55f, 0.5f, 0.5f), Pink(1.f, 0.55f, 0.6f), Star(1.f, 0.9f, 0.3f);
}

// ---------------------------------------------------------------- Crater Mice

/** A few mice in space suits nibble holes in the moon and look out of them in turns. Tap a helmet with the car before it ducks, and the mouse spits out its XP. */
class FCraterMice : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Moon"; }
	virtual const TCHAR* Title() const override { return TEXT("Crater Mice"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("CraterMouse", "Mouse_Idle") && Art.Has("CraterMouse", "Mouse_Bonk") && Art.Has("MouseBurrow"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("CraterMouse"); Art.Need("MouseBurrow"); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		if (bPlain && !Toys) return false;
		const int32 Count = FMath::Clamp(FMath::RoundToInt(Num(TEXT("MiceCount"))), 1, 8);
		// The holes sit on a ring, so far apart that one pass of the car never taps two.
		const float Apart = FMath::Max(Num(TEXT("MiceApartMetres")), 4.f) * 100.f, Ring = Count > 1 ? Apart * 0.5f / FMath::Sin(PI / Count) : 0.f;
		FVector Middle;
		if (!SmallNew::OpenGround(Game, 1800.f + Ring, 3200.f + Ring, Ring + 250.f, Middle)) return false;
		Mice.Reset();
		const float Turned = FMath::FRandRange(0.f, 360.f), Cycle = Period();
		for (int32 i = 0; i < Count; ++i)
		{
			FMouse& M = Mice.AddDefaulted_GetRef();
			M.At = Put(Game, Flat(Middle) + Way(Turned + i * 360.f / Count) * Ring, (float)Middle.Z + 300.f);
			// One after the other, so there is always one to go for.
			M.Late = i * Cycle / Count;
			M.Yaw = M.Hole = FMath::FRandRange(0.f, 360.f);
		}
		Age = 0.f; Left = Count; AllAt = Gone = -1.f;
		Runs(Game, Middle);
		Game.Noise("MicePop", Middle);
		Shout(Game, TEXT("CRATER MICE!"), TEXT("Tap a helmet before it ducks"));
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt;
		const float Long = Num(TEXT("MiceSeconds")), Up = FMath::Max(Num(TEXT("MiceUpSeconds")), 0.3f), Cycle = Period(), Reach = Num(TEXT("MiceTapMetres")) * 100.f;
		const bool bLate = Age >= Long || (AllAt >= 0.f && Age >= AllAt + 1.5f);
		if (bLate && Gone < 0.f) Gone = Age;
		const ABuggyPawn* Car = Game.Car();
		for (FMouse& M : Mice)
		{
			if (M.bTapped) M.Since += Dt;
			// Up for a while, down for a while. A tapped one sways for a moment and then stays down for good.
			const float Turn = FMath::Fmod(Age - Open - M.Late + Cycle * 8.f, Cycle);
			const bool bWants = !bLate && Age >= Open && (M.bTapped ? M.Since < Dizzy : Turn < Up);
			const float Was = M.Up;
			M.Up = FMath::FInterpConstantTo(M.Up, bWants ? 1.f : 0.f, Dt, 1.f / 0.3f);
			if (M.Up > 0.5f && Was <= 0.5f && !M.bTapped) Game.Noise("MicePop", M.At, 0.7f);
			if (Car && M.Up > 0.3f && !M.bTapped) M.Yaw = SmallNew::YawOf(Flat(Car->GetActorLocation()) - Flat(M.At));
			if (M.bTapped || M.Up < 0.6f || !SmallNew::CarWithin(Game, M.At, Reach)) continue;
			M.bTapped = true; M.Since = 0.f;
			--Left;
			const float Xp = Num(TEXT("MiceXp"));
			SmallNew::Pay(Game, Xp);
			Game.Noise("MiceBonk", M.At);
			Game.Fx()->Burst(M.At + FVector(0, 0, 200), 14, 0.8f, MoonFacts::Cheese, MoonFacts::Rind, 0.4f);
			if (Left > 0) Shout(Game, TEXT("BONK!"), FString::Printf(TEXT("+%d XP"), FMath::RoundToInt(Xp)));
			else
			{
				AllAt = Age;
				Game.Noise("MiceAll", M.At);
				Shout(Game, TEXT("EVERY LAST MOUSE!"), FString::Printf(TEXT("+%d XP"), FMath::RoundToInt(Xp * Mice.Num())));
			}
		}
		return Gone < 0.f || Age < Gone + Shut;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		// The holes open at the start and close behind the last mouse.
		const float Wide = Smooth(Age / Open) * (Gone < 0.f ? 1.f : Smooth(1.f - (Age - Gone) / Shut));
		if (!bPlain)
		{
			// The models, as art/small-surprises/new-maps/crater-mice says: both stand on the cheese in the middle of the hole, and the mouse comes up from below the rim.
			for (int32 i = 0; i < Mice.Num(); ++i)
			{
				FMouse& M = Mice[i];
				if (Wide > 0.01f) Art.Put("MouseBurrow", FTransform(FPropArt::Facing(M.Hole), M.At, FVector(Wide)), NAME_None, 0.f, &M.HoleMemo);
				// The tap is one clip, and the dive is in it.
				if (M.bTapped) { if (M.Since < Dizzy) Art.Put("CraterMouse", FTransform(FPropArt::Facing(M.Yaw), M.At), "Mouse_Bonk", M.Since, &M.Memo); }
				else if (M.Up > 0.02f) Art.Put("CraterMouse", FTransform(FPropArt::Facing(M.Yaw), M.At - FVector(0, 0, Deep * (1.f - Smooth(M.Up)))), "Mouse_Idle", Age + i * 0.53f, &M.Memo);
			}
			return;
		}
		if (!Toys) return;
		for (int32 i = 0; i < Mice.Num(); ++i)
		{
			const FMouse& M = Mice[i];
			if (Wide > 0.01f)
			{
				Toys->Put(ESmallShape::Cylinder, M.At + FVector(0, 0, 4), FVector(230., 230., 8.) * Wide, MoonFacts::Dark);
				// What they've nibbled off lies around the rim.
				for (int32 k = 0; k < 6; ++k) Toys->Put(ESmallShape::Cube, M.At + Raise(Way(k * 60.f + i * 17.f) * 135.f * Wide, 14.), FVector(30. + 6. * (k % 3)) * Wide, k % 2 ? MoonFacts::Rind : MoonFacts::Cheese, FQuat(FVector::UpVector, k * 1.3));
			}
			if (M.Up <= 0.02f) continue;
			// Dizzy ones sway.
			const FQuat Sway = M.bTapped ? FQuat(FVector::ForwardVector, 0.3 * FMath::Sin(M.Since * 13.f)) : FQuat(FVector::RightVector, 0.06 * FMath::Sin(Age * 9.f + i));
			const FSmallFigure Body(*Toys, M.At + FVector(0, 0, FMath::Lerp(-290.f, 0.f, Smooth(M.Up))), SmallNew::Facing(M.Yaw) * Sway, 1.35f);
			Body.Part(ESmallShape::Ball, FVector(0, 0, 70), FVector(105, 105, 140), MoonFacts::Suit);
			Body.Part(ESmallShape::Ball, FVector(0, 0, 160), FVector(125.), MoonFacts::Glass, FQuat::Identity, 0.5f);
			for (const float Side : { -1.f, 1.f }) Body.Part(ESmallShape::Ball, FVector(-5, 52 * Side, 212), FVector(20, 56, 56), MoonFacts::Fur);
			Body.Part(ESmallShape::Cone, FVector(66, 0, 156), FVector(24, 24, 36), MoonFacts::Pink, FQuat(FVector::RightVector, HALF_PI));
			// The piece it was going to leave with.
			if (!M.bTapped) Body.Part(ESmallShape::Cube, FVector(58, 0, 96), FVector(56, 56, 34), MoonFacts::Cheese, FQuat(FVector::UpVector, 0.6));
			else for (int32 k = 0; k < 3; ++k) Body.Part(ESmallShape::Ball, FVector(0, 0, 250) + Raise(Way(M.Since * 400.f + k * 120.f) * 60.f, 0.), FVector(22.), MoonFacts::Star, FQuat::Identity, 2.f);
		}
	}

	virtual void Stop(ARoundGame&) override { Mice.Reset(); Gone = -1.f; Over(); }

	virtual bool Points(FVector& At) const override
	{
		// The one that is up, or else the next one to come up.
		const FMouse* Best = nullptr;
		for (const FMouse& M : Mice) if (!M.bTapped && (!Best || M.Up > Best->Up)) Best = &M;
		if (!Best || Gone >= 0.f) return false;
		At = Best->At + FVector(0, 0, 400);
		return true;
	}
	virtual const TCHAR* PointsText() const override { return TEXT("Tap it"); }

private:
	struct FMouse
	{
		FVector At = FVector::ZeroVector;
		/** How far it is out of its hole, 0 to 1, and how many seconds after the others its turn comes. */
		float Up = 0.f, Late = 0.f, Yaw = 0.f, Since = 0.f;
		/** Which way its hole is turned. */
		float Hole = 0.f;
		bool bTapped = false;
		FPropMemo Memo, HoleMemo;
	};
	static float Period() { return FMath::Max(Num(TEXT("MiceUpSeconds")), 0.3f) + FMath::Max(Num(TEXT("MiceDownSeconds")), 0.1f); }

	/** Seconds the holes take to open and to close. */
	static constexpr float Open = 0.6f, Shut = 0.6f;
	/** Seconds a tapped mouse still shows: as long as the clip Mouse_Bonk in which it dives. And how many cm below its rim an idle mouse waits. */
	static constexpr float Dizzy = 0.6f, Deep = 375.f;
	TArray<FMouse> Mice;
	float Age = 0.f, Gone = -1.f, AllAt = -1.f;
	int32 Left = 0;
};

TUniquePtr<FSmallSurprise> MakeCraterMice() { return MakeUnique<FCraterMice>(); }
