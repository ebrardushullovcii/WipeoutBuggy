#include "SmallProgress.h"
// The ship's small surprises. Reserved so far, Abandon Pool! follows. The pictures are in art/small-surprises/new-maps, the guide is docs/small-surprises-new-maps.md.
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "SmallNewMaps.h"

using namespace SmallTools;

namespace ShipFacts
{
	static const FLinearColor Wood(0.8f, 0.62f, 0.4f), Cloth(0.95f, 0.95f, 0.9f), Puff(1.f, 1.f, 1.f);
	/** The four towels, in the order of their models. */
	static const FLinearColor Towels[] = { FLinearColor(1.f, 0.45f, 0.4f), FLinearColor(0.25f, 0.75f, 0.9f), FLinearColor(0.7f, 0.2f, 0.5f), FLinearColor(1.f, 0.8f, 0.2f) };
	static const FName Rolls[] = { "DeckRollCoral", "DeckRollPool", "DeckRollBerry", "DeckRollSun" };
}

// ---------------------------------------------------------------- Reserved

/**
 * A few surfers find loungers on deck, and the towels that were reserving them roll them up on the spot.
 * Clip a lounger with the car, and its bundle goes bowling across the deck and takes everybody in its way off their feet.
 */
class FReserved : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Ship"; }
	virtual const TCHAR* Title() const override { return TEXT("Reserved"); }
	// The loungers are plain shapes either way: the ship's own ones are part of the map and no model the game can place.
	virtual bool NeedsShapes() const override { return true; }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { for (const FName N : ShipFacts::Rolls) if (!Art.Has(N)) return false; return true; }
	virtual void Need(FPropArt& Art, FWildArt&) const override { for (const FName N : ShipFacts::Rolls) Art.Need(N); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		const ABuggyPawn* Car = Game.Car();
		if (!Toys || !Car || !Game.Crowd()) return false;
		ACrowd& Crowd = *Game.Crowd();
		const FVector From = Car->GetActorLocation();
		const int32 Most = FMath::Clamp(FMath::RoundToInt(Num(TEXT("ReservedCount"))), 1, 8);
		const float Long = Num(TEXT("ReservedSeconds"));
		// The loungers stand where the surfers are: the closest ones to the car who have room around them.
		// From the menu it looks three times as far, so it can be seen in a wave that has only begun.
		Crowd.Gather(Flat(From), FMath::Max(Num(TEXT("ReservedCallMetres")), 5.f) * (bForced ? 300.f : 100.f), Found);
		Found.Sort([From](const FSurfer& A, const FSurfer& B) { return FVector::DistSquared2D(A.Pos, From) < FVector::DistSquared2D(B.Pos, From); });
		TArray<FSurfer*> Picked;
		Chairs.Reset();
		for (FSurfer* S : Found)
		{
			if (Picked.Num() >= Most) break;
			if (!IsNormal(*S) || !IsFree(*S) || S->Info->PushTaken < 0.2f || !Crowd.CanFool(*S) || FMath::Abs(S->Pos.Z - From.Z) > 600. || FVector::DistSquared2D(S->Pos, From) < FMath::Square(700.)) continue;
			if (Picked.ContainsByPredicate([S](const FSurfer* Other) { return FVector::DistSquared2D(Other->Pos, S->Pos) < FMath::Square(Apart); }) || !SmallNew::IsOpen(Game, S->Flat(), 180.f)) continue;
			Picked.Add(S);
		}
		Found.Reset();
		// One lounger alone is no pack to bowl into.
		if (Picked.Num() < (bForced ? 1 : 2)) return false;
		for (FSurfer* S : Picked)
		{
			if (!Crowd.Hold(*S, Long + 3.f, ESurferClip::Idle, true)) continue;
			Crowd.Fool(*S, Long + 3.f);
			FChair& C = Chairs.AddDefaulted_GetRef();
			C.Id = S->Id;
			C.At = Put(Game, S->Flat(), (float)S->Pos.Z + 200.f);
			// The pillow is on the far side, so the car sees who lies there.
			C.Yaw = SmallNew::YawOf(S->Flat() - Flat(From));
			C.Paint = (Chairs.Num() - 1) % 4;
		}
		if (Chairs.Num() < (bForced ? 1 : 2)) { Free(Game); return false; }
		Age = 0.f;
		FVector Centre = FVector::ZeroVector;
		for (const FChair& C : Chairs) Centre += C.At / Chairs.Num();
		Runs(Game, Centre);
		Game.Noise("ReservedWraps", Centre);
		Shout(Game, TEXT("RESERVED!"), TEXT("Clip a lounger and send its towel bowling"));
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("age"), Age); K(TEXT("place"), Place);
		K.List(TEXT("chairs"), Chairs, [&Game](FMapKeep& One, FChair& C)
		{
			One.Who(TEXT("who"), C.Id); One(TEXT("paint"), C.Paint, 0, 3);
			int32 Phase = int32(C.State);
			One(TEXT("phase"), Phase, 0, int32(EState::Empty));
			One(TEXT("at"), C.At); One(TEXT("rolled"), C.Rolled); One(TEXT("direction"), C.Dir);
			One(TEXT("yaw"), C.Yaw); One(TEXT("since"), C.Since); One(TEXT("turned"), C.Turned);
			TArray<int32> Hit;
			if (!One.Reads()) for (int32 Who : C.Hit) Hit.Add(Who);
			One.Who(TEXT("hit"), Hit, 1600);
			if (One.Reads()) { C.State = EState(Phase); for (int32 Who : Hit) C.Hit.Add(Who); }
			if (C.State != EState::Empty) SmallProgress::Rider(*Game.Crowd(), C.Id, One);
		}, 8);
		if (K.Reads()) Runs(Game, Place);
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt;
		ACrowd& Crowd = *Game.Crowd();
		const float Long = Num(TEXT("ReservedSeconds")), Lean = Num(TEXT("ReservedLeanDegrees"));
		const float Reach = FMath::Max(Num(TEXT("ReservedReachMetres")), 0.5f) * 100.f;
		const float Pace = FMath::Max(Num(TEXT("ReservedRollSpeed")), 1.f) * 100.f, RollFor = FMath::Max(Num(TEXT("ReservedRollSeconds")), 0.1f);
		bool bBusy = false;
		for (FChair& C : Chairs)
		{
			if (C.State == EState::Empty) continue;
			FSurfer* S = Find(Game, C.Id);
			// Beaten in his towel: the lounger is free again.
			if (!S || S->bDead || S->Mood != ESurferMood::Held) { if (S) S->Tilt = 0.f; C.State = EState::Empty; C.Since = 0.f; continue; }
			C.Since += Dt;
			if (C.State == EState::Sits)
			{
				// He lies on his back, feet towards the car.
				S->Pos = Feet(C); S->Yaw = C.Yaw + 180.f; S->Tilt = -Lean * Smooth(Age / Wraps);
				if (Age >= Long - Unwraps) { Release(Game, C, *S, FVector(0, 0, 220)); continue; }
				if (Age < Wraps || !SmallNew::CarWithin(Game, C.At, Reach)) continue;
				// Away from the car, the way it drives.
				const ABuggyPawn* Car = Game.Car();
				const FVector Drive = Car->GetState().Velocity;
				C.Dir = (Drive.SizeSquared2D() > FMath::Square(300.) ? Flat(Drive) : Flat(C.At) - Flat(Car->GetActorLocation())).GetSafeNormal();
				if (C.Dir.IsNearlyZero()) C.Dir = Way(C.Yaw);
				C.State = EState::Rolls; C.Since = 0.f; C.Rolled = C.At; C.Turned = 0.f; C.Hit.Reset();
				// Tumbling clips turn around the middle of the body, which is what a bundle does.
				if (Crowd.Has(*S, ESurferClip::Spun)) S->HoldClip = ESurferClip::Spun;
				Game.Noise("ReservedRolls", C.At);
				Game.Fx()->Burst(C.At + FVector(0, 0, 100), 10, 0.7f, ShipFacts::Towels[C.Paint], ShipFacts::Puff, 0.2f);
				bBusy = true;
				continue;
			}
			// It lies down for a moment, and then it rolls.
			bBusy = true;
			const float Gone = C.Since - Lays;
			if (Gone > 0.f)
			{
				const FVector2f Next = Flat(C.Rolled) + C.Dir * Pace * Dt;
				// A wall, the rail or the pool ends the trip early. Nobody goes overboard in a towel.
				const bool bStops = Gone >= RollFor || (Crowd.Grid.IsLoaded() && !Crowd.Grid.CanWalk(Next));
				if (!bStops)
				{
					C.Rolled = Put(Game, Next, (float)C.Rolled.Z + 150.f);
					C.Turned += Pace * Dt / Radius;
					Bowl(Game, C, *S);
				}
				else
				{
					const int32 Down = C.Hit.Num();
					S->Pos = C.Rolled;
					Release(Game, C, *S, Raise(C.Dir * Pace * 0.4f, 380.));
					Game.Fx()->Burst(C.Rolled + FVector(0, 0, 80), 12, 0.8f, ShipFacts::Towels[C.Paint], ShipFacts::Puff, 0.2f);
					if (Down > 0) { Game.Noise("ReservedStrike", C.Rolled); Shout(Game, Down >= 3 ? TEXT("STRIKE!") : TEXT("TOWEL BOWLING!"), FString::Printf(TEXT("%d bowled over"), Down)); }
					continue;
				}
			}
			// The bundle's middle is this far above the deck, and so is the middle of whoever is in it.
			const float Lift = Middle * Smooth(C.Since / Lays);
			S->Pos = C.Rolled + FVector(0, 0, Lift - (S->HoldClip == ESurferClip::Spun ? 85.f * S->Size : 0.f));
			S->Yaw = SmallNew::YawOf(C.Dir);
			S->Tilt = FMath::Fmod(FMath::RadiansToDegrees(C.Turned), 360.f);
		}
		// Until the last bundle has stopped.
		return Age < Long || bBusy;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (!Toys) return;
		const float Long = Num(TEXT("ReservedSeconds")), Lean = FMath::DegreesToRadians(Num(TEXT("ReservedLeanDegrees")));
		// The loungers unfold at the start and fold away at the end.
		const float Grown = Smooth(Age / 0.3f) * Smooth((Long - Age) / 0.4f);
		for (FChair& C : Chairs)
		{
			if (Grown > 0.01f)
			{
				const FSmallFigure Chair(*Toys, C.At, SmallNew::Facing(C.Yaw), 1.32f * Grown);
				Chair.Part(ESmallShape::Cube, FVector(-62, 0, 50), FVector(150, 68, 9), ShipFacts::Cloth);
				// The back rest leans as far as whoever lies on it.
				Chair.Part(ESmallShape::Cube, FVector(18 + 52 * FMath::Sin(Lean), 0, 54 + 52 * FMath::Cos(Lean)), FVector(9, 68, 112), ShipFacts::Cloth, FQuat(FVector::RightVector, Lean));
				for (int32 i = 0; i < 4; ++i) Chair.Part(ESmallShape::Cube, FVector(i < 2 ? -125 : 10, i % 2 ? 28 : -28, 23), FVector(8, 8, 46), ShipFacts::Wood);
			}
			if (C.State == EState::Empty) continue;
			const FSurfer* S = Find(Game, C.Id);
			if (!S || S->bDead) continue;
			// The towel: around him on the lounger, head to the pillow. On the deck: on its side, across the way it rolls.
			const FVector Head = Raise(Way(C.Yaw) * FMath::Sin(Lean), FMath::Cos(Lean));
			const FQuat Lies(FRotationMatrix::MakeFromZX(Head, FVector::UpVector).ToQuat());
			FVector At = Feet(C) + Head * 79.;
			FQuat Turn = Lies;
			float Length = FMath::Lerp(0.05f, 1.f, Smooth(Age / Wraps));
			if (C.State == EState::Rolls)
			{
				const FVector Across = Raise(FVector2f(-C.Dir.Y, C.Dir.X), 0.);
				const float Laid = Smooth(C.Since / Lays);
				const FQuat Side(FRotationMatrix::MakeFromZX(Across, Raise(C.Dir, 0.)).ToQuat());
				Turn = FQuat::Slerp(Lies, Side * FQuat(FVector::UpVector, C.Turned), Laid);
				At = FMath::Lerp(At, C.Rolled + FVector(0, 0, Middle), (double)Laid);
				Length = 1.f;
			}
			if (!bPlain) Art.Put(ShipFacts::Rolls[C.Paint], FTransform(Turn, At, FVector(1., 1., Length)), NAME_None, 0.f, &C.Memo);
			else
			{
				Toys->Put(ESmallShape::Cylinder, At, FVector(Radius * 2., Radius * 2., 112. * Length), ShipFacts::Towels[C.Paint], Turn);
				// A stripe, so it can be seen to roll.
				Toys->Put(ESmallShape::Cube, At + Turn.RotateVector(FVector(Radius, 0., 0.)), FVector(6., 30., 112. * Length), ShipFacts::Cloth, Turn);
			}
		}
	}

	virtual void Stop(ARoundGame& Game) override { Free(Game); Over(); }

	virtual bool Points(FVector& Where) const override
	{
		// The closest lounger that still has somebody on it.
		const FChair* Best = nullptr;
		for (const FChair& C : Chairs) if (C.State == EState::Sits && (!Best || FVector::DistSquared2D(C.At, Place) < FVector::DistSquared2D(Best->At, Place))) Best = &C;
		if (!Best) return false;
		Where = Best->At + FVector(0, 0, 380);
		return true;
	}
	virtual const TCHAR* PointsText() const override { return TEXT("Clip it"); }

private:
	enum class EState : uint8 { Sits, Rolls, Empty };
	struct FChair
	{
		int32 Id = 0, Paint = 0;
		EState State = EState::Sits;
		/** Where the lounger stands and which way its pillow points. Then where the bundle is on the deck, which way it rolls, and how far it has turned, in radians. */
		FVector At = FVector::ZeroVector, Rolled = FVector::ZeroVector;
		FVector2f Dir = FVector2f(1.f, 0.f);
		float Yaw = 0.f, Since = 0.f, Turned = 0.f;
		/** Whom this bundle has bowled over already. */
		TArray<int32, TInlineAllocator<12>> Hit;
		FPropMemo Memo;
	};

	/** Where his feet are on the lounger, as the model guide has it: 0.4 m towards the foot end, 0.79 m up. */
	static FVector Feet(const FChair& C) { return C.At + Raise(Way(C.Yaw) * -40.f, 79.); }

	/** Out of the towel and back on his own feet, or through the air. */
	void Release(ARoundGame& Game, FChair& C, FSurfer& S, const FVector& Speed)
	{
		S.Tilt = 0.f;
		S.Pos.Z = FMath::Max(S.Pos.Z, C.State == EState::Rolls ? C.Rolled.Z : C.At.Z);
		Game.Crowd()->LetGo(S, Speed);
		Game.Crowd()->Fool(S, 0.f);
		C.State = EState::Empty; C.Since = 0.f;
	}

	/** Everybody the bundle meets sits down, once. Nobody is hurt. */
	void Bowl(ARoundGame& Game, FChair& C, const FSurfer& Rider)
	{
		ACrowd& Crowd = *Game.Crowd();
		Crowd.Gather(Flat(C.Rolled), 190.f, Found);
		for (FSurfer* S : Found)
		{
			if (S->Id == Rider.Id || !IsNormal(*S) || !IsFree(*S) || FMath::Abs(S->Pos.Z - C.Rolled.Z) > 300. || C.Hit.Contains(S->Id) || C.Hit.Num() >= 12) continue;
			C.Hit.Add(S->Id);
			// To the side it comes from, and up.
			const FVector2f Off = (S->Flat() - Flat(C.Rolled)).GetSafeNormal();
			Crowd.KnockDown(*S, Raise(C.Dir * 380.f + Off * 220.f, 360.));
			Game.Noise("ReservedPin", S->Pos, 0.8f);
		}
		Found.Reset();
	}

	/** Lets go of everybody who is still in a towel. */
	void Free(ARoundGame& Game)
	{
		for (FChair& C : Chairs)
			if (FSurfer* S = C.State == EState::Empty ? nullptr : Find(Game, C.Id))
			{
				if (!S->bDead && S->Mood == ESurferMood::Held) Release(Game, C, *S, FVector(0, 0, 220));
				else S->Tilt = 0.f;
			}
		Chairs.Reset();
	}

	/** Seconds: a towel takes this long to roll him up, to let him out before the end, and to lie down on the deck before it rolls. */
	static constexpr float Wraps = 0.4f, Unwraps = 1.f, Lays = 0.2f;
	/** In cm: from one lounger to the next at least, a bundle's radius (one turn every 3.46 m), and how high its middle is above the deck. */
	static constexpr float Apart = 420.f, Radius = 55.f, Middle = 60.f;
	TArray<FChair> Chairs;
	TArray<FSurfer*> Found;
	float Age = 0.f;
};

TUniquePtr<FSmallSurprise> MakeReserved() { return MakeUnique<FReserved>(); }

// ---------------------------------------------------------------- Abandon Pool!

namespace ShipFacts
{
	static const FLinearColor Duck(1.f, 0.85f, 0.15f), Bill(1.f, 0.5f, 0.1f), Cap(0.95f, 0.95f, 1.f), Navy(0.1f, 0.15f, 0.4f);
}

/**
 * A duck in a captain's cap marches three ducklings round the deck, and a fourth one has lost the line and stands in the middle of it.
 * Nudge the lost one with the car, and it hops back into line: the captain salutes and pays.
 */
class FAbandonPool : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Ship"; }
	virtual const TCHAR* Title() const override { return TEXT("Abandon Pool!"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("PoolCaptain", "Captain_Idle") && Art.Has("PoolCaptain", "Captain_Salute") && Art.Has("PoolDuckling", "Duckling_Idle"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("PoolCaptain"); Art.Need("PoolDuckling"); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		if (bPlain && !Toys) return false;
		const float Away = FMath::Max(Num(TEXT("PoolAwayMetres")), 10.f) * 100.f;
		Ring = FMath::Max(Num(TEXT("PoolRingMetres")), 5.f) * 100.f;
		// They march in a circle, so the whole parade stays on the free deck that was found for it.
		if (!SmallNew::OpenGround(Game, Away * 0.8f + Ring, Away * 1.3f + Ring, Ring + 300.f, Centre)) return false;
		Age = 0.f; Hopped = -1.f; bPaid = false;
		Turned = Luck(Game).FRandRange(0.f, 2.f * PI);
		Spin = Luck(Game).FRand() < 0.5f ? 1.f : -1.f;
		Runs(Game, Centre);
		Game.Noise("PoolMarch", Centre);
		Shout(Game, TEXT("ABANDON POOL!"), TEXT("Nudge the lost duckling back into line"));
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		K(TEXT("centre"), Centre); K(TEXT("ring"), Ring, 1.f, 1e5f); K(TEXT("turned"), Turned);
		K(TEXT("spin"), Spin, -1.f, 1.f); K(TEXT("age"), Age); K(TEXT("hopped"), Hopped); K(TEXT("paid"), bPaid);
		if (K.Reads()) Runs(Game, Centre);
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt;
		const float Long = Num(TEXT("PoolSeconds"));
		Turned += Spin * FMath::Max(Num(TEXT("PoolWalkSpeed")), 0.f) * 100.f * Dt / Ring;
		if (Hopped < 0.f)
		{
			if (Age > 0.8f && Age < Long - 1.f && SmallNew::CarWithin(Game, Centre, FMath::Max(Num(TEXT("PoolReachMetres")), 0.5f) * 100.f))
			{
				Hopped = 0.f;
				Game.Noise("PoolHop", Centre);
			}
		}
		else if ((Hopped += Dt) >= HopFor && !bPaid)
		{
			bPaid = true;
			const float Xp = Num(TEXT("PoolXp"));
			SmallNew::Pay(Game, Xp);
			const FVector Landed = Spot(Game, 3);
			Game.Noise("PoolSalute", Landed);
			Game.Fx()->Burst(Landed + FVector(0, 0, 60), 12, 0.7f, ShipFacts::Duck, ShipFacts::Cap, 0.4f);
			Shout(Game, TEXT("ALL ABOARD!"), FString::Printf(TEXT("+%d XP"), FMath::RoundToInt(Xp)));
		}
		// With everybody in line they march on for a moment, and that's it.
		return Age < Long && (!bPaid || Hopped < HopFor + After);
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (bPlain && !Toys) return;
		const float Long = Num(TEXT("PoolSeconds"));
		const float Left = bPaid ? FMath::Min(Long - Age, HopFor + After - Hopped) : Long - Age;
		const float Grown = Smooth(Age / 0.4f) * Smooth(Left / 0.4f);
		if (Grown <= 0.01f) return;
		const bool bSalutes = bPaid && Hopped < HopFor + 0.8f;
		for (int32 i = 0; i < 5; ++i)
		{
			// The captain, three in line, and the lost one: in the middle, in the air, or last in line.
			FVector At = Spot(Game, FMath::Min(i, 3));
			float Yaw = Heading(FMath::Min(i, 3));
			if (i == 4)
			{
				const float Share = Hopped < 0.f ? 0.f : FMath::Min(Hopped / HopFor, 1.f);
				// It looks after the captain, wherever he goes.
				if (Hopped < 0.f) Yaw = SmallNew::YawOf(Flat(Spot(Game, 0)) - Flat(Centre));
				At = FMath::Lerp(Centre, At, (double)Share) + FVector(0, 0, 70. * 4. * Share * (1.f - Share));
			}
			const bool bCaptain = i == 0;
			if (!bPlain)
			{
				// The models, as art/small-surprises/new-maps/abandon-pool says: both stand on the deck, the captain 1.63 times as big.
				if (bCaptain) Art.Put("PoolCaptain", FTransform(FPropArt::Facing(Yaw), At, FVector(1.63 * Grown)), bSalutes ? "Captain_Salute" : "Captain_Idle", bSalutes ? Hopped - HopFor : Age, &Memos[i]);
				else Art.Put("PoolDuckling", FTransform(FPropArt::Facing(Yaw), At, FVector(Grown)), "Duckling_Idle", Age + i * 0.27f, &Memos[i]);
				continue;
			}
			const FSmallFigure Body(*Toys, At + FVector(0, 0, 8. * FMath::Abs(FMath::Sin(Age * 6.f + i))), SmallNew::Facing(Yaw) * FQuat(FVector::ForwardVector, 0.12 * FMath::Sin(Age * 6.f + i)), (bCaptain ? 1.63f : 1.f) * Grown);
			Body.Part(ESmallShape::Ball, FVector(0, 0, 55), FVector(120, 95, 90), ShipFacts::Duck);
			Body.Part(ESmallShape::Ball, FVector(38, 0, 122), FVector(70, 66, 64), ShipFacts::Duck);
			Body.Part(ESmallShape::Cone, FVector(82, 0, 116), FVector(30, 40, 34), ShipFacts::Bill, FQuat(FVector::RightVector, HALF_PI));
			Body.Part(ESmallShape::Cone, FVector(-62, 0, 78), FVector(40, 50, 40), ShipFacts::Duck, FQuat(FVector::RightVector, -0.9));
			if (!bCaptain) continue;
			Body.Part(ESmallShape::Cylinder, FVector(36, 0, 158), FVector(74, 74, 16), ShipFacts::Cap);
			Body.Part(ESmallShape::Cylinder, FVector(52, 0, 150), FVector(84, 84, 5), ShipFacts::Navy);
		}
	}

	virtual void Stop(ARoundGame& Game) override
	{
		if (Hopped >= 0.f && !bPaid && !Game.IsOver() && !bRoundGone) { bPaid = true; SmallNew::Pay(Game, Num(TEXT("PoolXp"))); }
		Over();
	}

	virtual bool Points(FVector& Where) const override { Where = Centre + FVector(0, 0, 300); return Hopped < 0.f; }
	virtual const TCHAR* PointsText() const override { return TEXT("Nudge it"); }

private:
	/** The yaw somebody in the line walks along: 0 is the captain, 1 to 3 the ducklings behind him. */
	float Angle(int32 Slot) const { return Turned - Spin * (Slot ? 360.f + 280.f * (Slot - 1) : 0.f) / Ring; }
	float Heading(int32 Slot) const { return FMath::RadiansToDegrees(Angle(Slot)) + 90.f * Spin; }
	FVector Spot(const ARoundGame& Game, int32 Slot) const
	{
		const float A = Angle(Slot);
		return SmallNew::OnGround(Game, Flat(Centre) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Ring, Centre.Z);
	}

	/** Seconds: the hop back into line, and how long they march on after it. */
	static constexpr float HopFor = 0.6f, After = 2.5f;
	FVector Centre = FVector::ZeroVector;
	/** The circle's radius in cm, where the captain is on it in radians, and which way round they go. */
	float Ring = 700.f, Turned = 0.f, Spin = 1.f;
	/** Seconds since the nudge, below zero before it. */
	float Age = 0.f, Hopped = -1.f;
	bool bPaid = false;
	FPropMemo Memos[5];
};

TUniquePtr<FSmallSurprise> MakeAbandonPool() { return MakeUnique<FAbandonPool>(); }
