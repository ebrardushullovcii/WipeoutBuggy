#include "SmallProgress.h"
// The moon's small surprises. Crater Mice so far, Mint Condition follows. The pictures are in art/small-surprises/new-maps, the guide is docs/small-surprises-new-maps.md.
#include "BuggyPawn.h"
#include "Crowd.h"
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
		const float Turned = Luck(Game).FRandRange(0.f, 360.f), Cycle = Period();
		for (int32 i = 0; i < Count; ++i)
		{
			FMouse& M = Mice.AddDefaulted_GetRef();
			M.At = Put(Game, Flat(Middle) + Way(Turned + i * 360.f / Count) * Ring, (float)Middle.Z + 300.f);
			// One after the other, so there is always one to go for.
			M.Late = i * Cycle / Count;
			M.Yaw = M.Hole = Luck(Game).FRandRange(0.f, 360.f);
		}
		Age = 0.f; Left = Count; AllAt = Gone = -1.f;
		Runs(Game, Middle);
		Game.Noise("MicePop", Middle);
		Shout(Game, TEXT("CRATER MICE!"), TEXT("Tap a helmet before it ducks"));
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("place"), Place); K(TEXT("age"), Age); K(TEXT("gone"), Gone); K(TEXT("all"), AllAt); K(TEXT("left"), Left, 0, 8);
		K.List(TEXT("mice"), Mice, [](FMapKeep& One, FMouse& M)
		{
			One(TEXT("at"), M.At); One(TEXT("up"), M.Up, 0.f, 1.f); One(TEXT("late"), M.Late);
			One(TEXT("yaw"), M.Yaw); One(TEXT("since"), M.Since); One(TEXT("hole"), M.Hole); One(TEXT("tapped"), M.bTapped);
		}, 8);
		if (K.Reads()) { if (Mice.IsEmpty()) return false; Runs(Game, Place); }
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

// ---------------------------------------------------------------- Mint Condition

namespace MoonFacts
{
	static const FLinearColor Mint(0.55f, 1.f, 0.8f), Floss(0.97f, 1.f, 0.98f), Plastic(0.25f, 0.7f, 0.75f);
}

/**
 * Somebody has strung dental floss across the road, from its box to a pick, and a few surfers stand behind it and wonder how to get past.
 * Drive through it, and it twangs: everybody behind it is flung back down the road.
 */
class FMintCondition : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Moon"; }
	virtual const TCHAR* Title() const override { return TEXT("Mint Condition"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("MintBox", "Mint_Open") && Art.Has("MintPick") && Art.Has("MintStrand"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { for (const FName N : { FName("MintBox"), FName("MintPick"), FName("MintStrand") }) Art.Need(N); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		const ABuggyPawn* Car = Game.Car();
		if ((bPlain && !Toys) || !Car || !Game.Crowd()) return false;
		int32 Road = INDEX_NONE;
		float Along = 0.f;
		if (!SmallNew::RoadAhead(Game, FMath::Max(Num(TEXT("MintLeadMetres")), 8.f), 4.f, bForced, Road, Along)) return false;
		const FRoad& R = Game.Map().Roads[Road];
		const float High = (float)Car->GetActorLocation().Z + 800.f;
		// Across the road: the box on one side, the pick on the other. The surfers come up the road and wait just before it.
		Ahead = R.Forward(Along).GetSafeNormal();
		Box = Put(Game, R.At(Along, HalfWide), High);
		Pick = Put(Game, R.At(Along, -HalfWide), High);
		Waits = Put(Game, R.At(Along - 3.5f), High);
		Age = 0.f; Twanged = -1.f; Pull = 1.f; Flung = 0;
		AskIn = Luck(Game).FRandRange(0.f, 0.3f);

		CallToLine(Game);
		Call(Game);

		Runs(Game, (Box + Pick) * 0.5);
		Game.Noise("MintOpens", Place);
		Shout(Game, TEXT("MINT CONDITION!"), TEXT("Drive through the floss"));
		return true;
	}

	void CallToLine(ARoundGame& Game)
	{
		const float Long = Num(TEXT("MintSeconds")) + 3.f;
		FAttraction A;
		A.Kind = "MintCondition";
		A.At = Waits;
		A.bPulls = false;
		A.Ring = 1.5f;
		A.Holds = 8;
		A.Stay = A.Walk = Long;
		A.Clip = ESurferClip::Idle;
		Id = Game.Crowd()->Attract(MoveTemp(A));
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("box"), Box); K(TEXT("pick"), Pick); K(TEXT("waits"), Waits); K(TEXT("ahead"), Ahead);
		K(TEXT("age"), Age); K(TEXT("twanged"), Twanged); K(TEXT("pull"), Pull); K(TEXT("askIn"), AskIn);
		K(TEXT("flung"), Flung, 0, 8);
		if (K.Reads())
		{
			Id = 0;
			if (Twanged < 0.f) CallToLine(Game);
			Runs(Game, (Box + Pick) * .5);
		}
		SmallProgress::Guests(*Game.Crowd(), Id, K);
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt;
		const float Long = Num(TEXT("MintSeconds"));
		if (Twanged >= 0.f) { Twanged += Dt; return Twanged < After; }
		if (Age >= Long) return false;
		// Whoever comes up the road joins the others, until it is full.
		if ((AskIn -= Dt) <= 0.f) { AskIn = 0.4f; Call(Game); }
		const ABuggyPawn* Car = Game.Car();
		if (Age < 0.4f || Age >= Long - 1.f || !Car) return true;
		// Through the line from the box to the pick, at whatever speed.
		const FVector C = Car->GetActorLocation();
		const FVector2f Line = Flat(Pick) - Flat(Box), Off = Flat(C) - Flat(Box);
		const FVector2f Near = Off - Line * FMath::Clamp((Off | Line) / FMath::Max(Line.SizeSquared(), 1.f), 0.f, 1.f);
		if (FMath::Abs(C.Z - Place.Z) > 450. || Near.SizeSquared() > FMath::Square(170.f + 60.f * FMath::Max(Car->GetSize() - 1.f, 0.f))) return true;
		Twanged = 0.f;
		// The floss gives way from the car, the way it drives.
		const FVector Drive = Car->GetState().Velocity;
		Pull = (Flat(Drive.SizeSquared2D() > FMath::Square(300.) ? Drive : Car->GetActorForwardVector()) | Ahead) >= 0.f ? 1.f : -1.f;
		Fling(Game);
		return true;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (bPlain && !Toys) return;
		const float Long = Num(TEXT("MintSeconds"));
		const float Grown = Smooth(Age / 0.3f) * (Twanged >= 0.f ? Smooth((After - Twanged) / 0.4f) : Smooth((Long - Age) / 0.4f));
		if (Grown <= 0.01f) return;
		const float Yaw = SmallNew::YawOf(Ahead);
		if (!bPlain)
		{
			// The models, as art/small-surprises/new-maps/mint-condition says: the box opens once and stays open.
			Art.Put("MintBox", FTransform(FPropArt::Facing(Yaw + 180.f), Box, FVector(Grown)), "Mint_Open", Age, &BoxMemo);
			Art.Put("MintPick", FTransform(FPropArt::Facing(Yaw + 180.f), Pick, FVector(Grown)), NAME_None, 0.f, &PickMemo);
		}
		else
		{
			const FSmallFigure Case(*Toys, Box, SmallNew::Facing(Yaw), Grown);
			Case.Part(ESmallShape::Cube, FVector(0, 0, 120), FVector(110, 150, 240), MoonFacts::Mint);
			Case.Part(ESmallShape::Cube, FVector(0, 80, 262), FVector(110, 150, 16), MoonFacts::Plastic, FQuat(FVector::ForwardVector, -0.9 * Smooth(Age / 0.4f)));
			const FSmallFigure Stick(*Toys, Pick, SmallNew::Facing(Yaw), Grown);
			Stick.Part(ESmallShape::Cylinder, FVector(0, 0, 95), FVector(26, 26, 190), MoonFacts::Plastic);
			Stick.Part(ESmallShape::Cone, FVector(0, 0, 215), FVector(22, 22, 60), MoonFacts::Plastic);
		}
		// Three strands, each in two halves that meet in the middle. The twang pulls the middles away in 0.16 s and lets them snap back in 0.12 s, and then the floss is gone.
		if (Twanged >= Pulls + Snaps) return;
		const float Bent = Twanged < 0.f ? 0.f : Twanged < Pulls ? Twanged / Pulls : 1.f - (Twanged - Pulls) / Snaps;
		for (int32 i = 0; i < 3; ++i)
		{
			const FVector Up(0., 0., 105. + 25. * i);
			const FVector Middle = (Box + Pick) * 0.5 + Up + Raise(Ahead * Pull * 220.f * Bent, 0.) + FVector(0, 0, Twanged < 0.f ? 3. * FMath::Sin(Age * 5.f + i) : 0.);
			for (int32 k = 0; k < 2; ++k)
			{
				const FVector From = (k ? Pick : Box) + Up, Run = Middle - From;
				const FQuat Turn(FRotationMatrix::MakeFromX(Run).ToQuat());
				if (!bPlain) Art.Put("MintStrand", FTransform(Turn, From, FVector(Run.Size() / 100., 1., 1.)), NAME_None, 0.f, &StrandMemos[i * 2 + k]);
				else Toys->Put(ESmallShape::Cube, From + Run * 0.5, FVector(Run.Size(), 5., 5.), MoonFacts::Floss, Turn, 1.2f);
			}
		}
	}

	virtual void Stop(ARoundGame& Game) override
	{
		// On a miss everybody goes on from where they stand.
		if (ACrowd* Crowd = Game.Crowd(); Crowd && Id) Crowd->StopAttracting(Id);
		Id = 0;
		Over();
	}

	virtual bool Points(FVector& Where) const override { Where = (Box + Pick) * 0.5 + FVector(0, 0, 330); return Twanged < 0.f; }
	virtual const TCHAR* PointsText() const override { return TEXT("Through it"); }

private:
	/** Sends ordinary surfers who are still on their way up the road to the place before the floss. */
	void Call(ARoundGame& Game)
	{
		ACrowd& Crowd = *Game.Crowd();
		const FAttraction* A = Crowd.Attraction(Id);
		const int32 Seats = FMath::Clamp(FMath::RoundToInt(Num(TEXT("MintCount"))), 0, 8);
		if (!A || A->Coming + A->There >= Seats) return;
		int32 Left = Seats - A->Coming - A->There;
		Crowd.Gather(Flat(Waits), FMath::Max(Num(TEXT("MintCallMetres")), 5.f) * 100.f, Found);
		Found.Sort([this](const FSurfer& One, const FSurfer& Two) { return FVector::DistSquared2D(One.Pos, Waits) < FVector::DistSquared2D(Two.Pos, Waits); });
		for (FSurfer* S : Found)
		{
			if (Left <= 0) break;
			// Nobody who is past it already turns round for it.
			if (!IsNormal(*S) || !IsFree(*S) || FMath::Abs(S->Pos.Z - Waits.Z) > 600. || ((S->Flat() - Flat(Waits)) | Ahead) > 200.f || !Crowd.Lure(*S, Id)) continue;
			--Left;
		}
		Found.Reset();
	}

	/** Everybody who waits at the floss goes back down the road, through the air. */
	void Fling(ARoundGame& Game)
	{
		ACrowd& Crowd = *Game.Crowd();
		const float Back = FMath::Max(Num(TEXT("MintBackMetres")), 0.f);
		Found = Crowd.Fans(Id);
		// First they are free again, then they fly.
		Crowd.StopAttracting(Id);
		Id = 0;
		for (FSurfer* S : Found)
		{
			// Whoever hasn't got there yet just goes on.
			if (S->bDead || Crowd.InAir(*S) || FVector::DistSquared2D(S->Pos, Waits) > FMath::Square(900.)) continue;
			const float Far = Crowd.RoomBack(*S, Back); // not all on one spot
			FVector2f Home = Crowd.BackFrom(*S, Far) - S->Flat();
			Home = Home.IsNearlyZero() ? -Ahead : Home.GetSafeNormal();
			Crowd.SetBack(*S, Far);
			// So fast that the way back takes 0.65 s.
			Crowd.KnockDown(*S, Raise(Home * Far * 100.f / 0.65f, 480.));
			++Flung;
		}
		Found.Reset();
		Game.Noise("MintTwang", Place);
		Game.Fx()->Burst(Place + FVector(0, 0, 130), 16, 1.f, MoonFacts::Floss, MoonFacts::Mint, 0.6f);
		Shout(Game, TEXT("TWANG!"), Flung > 0 ? FString::Printf(TEXT("%d flossed back down the road"), Flung) : FString(TEXT("Nobody was waiting")));
	}

	/** Seconds: the pull, the snap back, and how long the kit stays after that. */
	static constexpr float Pulls = 0.16f, Snaps = 0.12f, After = 1.4f;
	/** In cm: from the middle of the road to the box and to the pick. */
	static constexpr float HalfWide = 480.f;
	FVector Box = FVector::ZeroVector, Pick = FVector::ZeroVector, Waits = FVector::ZeroVector;
	/** Up the road, towards the tank. */
	FVector2f Ahead = FVector2f(1.f, 0.f);
	/** Seconds since the twang, below zero before it. Which way the floss gives: 1 is up the road. */
	float Age = 0.f, Twanged = -1.f, Pull = 1.f, AskIn = 0.f;
	int32 Id = 0, Flung = 0;
	TArray<FSurfer*> Found;
	FPropMemo BoxMemo, PickMemo, StrandMemos[6];
};

TUniquePtr<FSmallSurprise> MakeMintCondition() { return MakeUnique<FMintCondition>(); }
