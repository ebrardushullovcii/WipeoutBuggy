#include "MapKeep.h"
// The airport's small surprises. Goose Control so far, Boarding Denied follows. The pictures are in art/small-surprises/new-maps, the guide is docs/small-surprises-new-maps.md.
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "SmallNewMaps.h"

using namespace SmallTools;

namespace AirportFacts
{
	static const FLinearColor Feathers(0.95f, 0.95f, 0.92f), Beak(1.f, 0.55f, 0.1f), Vest(0.8f, 1.f, 0.15f), Wand(1.f, 0.4f, 0.05f), Card(0.62f, 0.45f, 0.25f);
}

// ---------------------------------------------------------------- Goose Control

/**
 * A goose in a safety vest waves two glowing wands on the tarmac, and a few surfers with cardboard wings queue up behind him for take-off.
 * Drive under a wand, and he clears them: the whole flight follows the car for the rest of the time, past whatever towers you lead it to.
 */
class FGooseControl : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Airport"; }
	virtual const TCHAR* Title() const override { return TEXT("Goose Control"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override { return Art.Has("GooseMarshal", "Marshal_Idle") && Art.Has("GooseMarshal", "Marshal_Clear") && Art.Has("CardboardWings"); }
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("GooseMarshal"); Art.Need("CardboardWings"); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		const ABuggyPawn* Car = Game.Car();
		if ((bPlain && !Toys) || !Car || !Game.Crowd()) return false;
		const float Away = FMath::Max(Num(TEXT("GooseAwayMetres")), 10.f) * 100.f;
		if (!SmallNew::OpenGround(Game, Away * 0.8f, Away * 1.3f, 500.f, At)) return false;
		// He looks at the car, and his flight queues up behind him.
		Yaw = SmallNew::YawOf(Flat(Car->GetActorLocation()) - Flat(At));
		Lead = Queue();
		Age = Since = 0.f; State = EState::Waves; Flight.Reset();
		// Not all in the same picture as everything else that asks every so often.
		AskIn = Luck(Game).FRandRange(0.f, 0.3f);

		MakeFlight(Game);
		Call(Game);

		Runs(Game, At);
		Game.Noise("GooseHere", At);
		Shout(Game, TEXT("GOOSE CONTROL!"), TEXT("Drive under a glowing wand"));
		return true;
	}

	void MakeFlight(ARoundGame& Game)
	{
		const float Long = Num(TEXT("GooseSeconds")) + 5.f;
		FAttraction A;
		A.Kind = "GooseControl";
		// The place moves: first it is the queue, then it is the car.
		A.Where = [this] { return Lead; };
		A.bPulls = false;
		A.Ring = 2.5f;
		A.Holds = 8;
		A.Speed = FMath::Clamp(Num(TEXT("GooseSpeed")), 0.5f, 3.f);
		A.Stay = A.Walk = Long;
		A.Clip = ESurferClip::Idle;
		Id = Game.Crowd()->Attract(MoveTemp(A));
		if (State == EState::Clears) if (FAttraction* Active = Game.Crowd()->Attraction(Id))
		{
			Active->Ring = 4.f; Active->Clip = ESurferClip::Cheer;
		}
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		int32 Phase = int32(State);
		K(TEXT("phase"), Phase, 0, int32(EState::Packs));
		K(TEXT("at"), At); K(TEXT("lead"), Lead); K(TEXT("yaw"), Yaw);
		K(TEXT("age"), Age); K(TEXT("since"), Since); K(TEXT("askIn"), AskIn);
		if (K.Reads()) { State = EState(Phase); MakeFlight(Game); Runs(Game, At); }
		K.List(TEXT("flight"), Flight, [this, &Game](FMapKeep& One, FPilot& P)
		{
			One.Who(TEXT("id"), P.Id);
			FSurfer* S = Game.Crowd()->Find(P.Id);
			if (!S) return;
			if (One.Reads() && !Game.Crowd()->Lure(*S, Id)) { P.Id = INDEX_NONE; return; }
			One(TEXT("until"), S->LureUntil); One(TEXT("stay"), S->LureStay, 0.f, 600.f);
			One(TEXT("there"), S->bLureThere);
			bool bGather = S->Mood == ESurferMood::Gather;
			One(TEXT("gather"), bGather);
			if (One.Reads() && bGather) S->Mood = ESurferMood::Gather;
		}, 8);
		if (K.Reads()) Flight.RemoveAll([](const FPilot& P) { return P.Id <= 0; });
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt; Since += Dt;
		ACrowd& Crowd = *Game.Crowd();
		const float Long = Num(TEXT("GooseSeconds"));
		// Whoever was beaten or taken by something else is off the flight.
		for (int32 i = Flight.Num() - 1; i >= 0; --i)
			if (const FSurfer* S = Find(Game, Flight[i].Id); !S || S->bDead || S->Lure != Id) Flight.RemoveAtSwap(i);
		switch (State)
		{
		case EState::Waves:
			Lead = Queue();
			// Seats are still free until take-off.
			if ((AskIn -= Dt) <= 0.f) { AskIn = 0.4f; Call(Game); }
			if (Age > 0.8f && (UnderWand(Game, -1.f) || UnderWand(Game, 1.f)))
			{
				Go(EState::Clears);
				// Around the car they keep a little more room than in the queue.
				if (FAttraction* A = Crowd.Attraction(Id)) { A->Ring = 4.f; A->Clip = ESurferClip::Cheer; }
				Game.Noise("GooseClears", At);
				Shout(Game, TEXT("CLEARED FOR TAKE-OFF!"), Flight.IsEmpty() ? FString(TEXT("Nobody was boarding")) : FString::Printf(TEXT("A flight of %d follows you"), Flight.Num()));
			}
			else if (Age >= Long - Packs) Go(EState::Packs);
			break;
		case EState::Clears:
			if (const ABuggyPawn* Car = Game.Car()) Lead = Car->GetActorLocation();
			if ((AskIn -= Dt) <= 0.f && !Flight.IsEmpty()) { AskIn = 1.1f; if (const FSurfer* S = Find(Game, Flight[0].Id)) Game.Noise("GooseFlaps", S->Pos, 0.6f); }
			break;
		case EState::Packs:
			break;
		}
		return Age < Long;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (bPlain && !Toys) return;
		// He is there at once, salutes when somebody passes, and is gone after that. Without a pass he packs up at the end.
		const float Grown = Smooth(Age / 0.3f) * (State == EState::Waves ? 1.f : Smooth(1.f - (Since - (State == EState::Clears ? Salute : 0.f)) / Packs));
		if (State == EState::Waves)
			for (const float Side : { -1.f, 1.f }) Game.Fx()->Disc(WandAt(Side) + FVector(0, 0, 6), 110.f, AirportFacts::Wand, 0.45f + 0.2f * FMath::Sin(Age * 6.f + Side));
		if (!bPlain)
		{
			// The models, as art/small-surprises/new-maps/goose-control says: the wings hang 1.01 m above a runner's feet and look where he runs.
			if (Grown > 0.01f) Art.Put("GooseMarshal", FTransform(FPropArt::Facing(Yaw), At, FVector(Grown)), State == EState::Clears ? "Marshal_Clear" : "Marshal_Idle", State == EState::Clears ? Since : Age, &Memo);
			for (FPilot& P : Flight)
				if (const FSurfer* S = Find(Game, P.Id)) Art.Put("CardboardWings", FTransform(FPropArt::Facing(S->Yaw) * FQuat(FVector::RightVector, Bank(P)), S->Pos + FVector(0, 0, 101. * S->Size), FVector(S->Size)), NAME_None, 0.f, &P.Memo);
			return;
		}
		if (Grown > 0.01f)
		{
			const FSmallFigure Goose(*Toys, At, SmallNew::Facing(Yaw), 1.5f * Grown);
			for (const float Side : { -1.f, 1.f }) Goose.Part(ESmallShape::Cylinder, FVector(0, 30 * Side, 30), FVector(14, 14, 60), AirportFacts::Beak);
			Goose.Part(ESmallShape::Ball, FVector(0, 0, 105), FVector(150, 105, 110), AirportFacts::Feathers);
			Goose.Part(ESmallShape::Cylinder, FVector(8, 0, 108), FVector(150, 112, 56), AirportFacts::Vest, FQuat::Identity, 0.6f);
			Goose.Part(ESmallShape::Cylinder, FVector(46, 0, 200), FVector(34, 34, 130), AirportFacts::Feathers);
			Goose.Part(ESmallShape::Ball, FVector(54, 0, 270), FVector(64, 52, 52), AirportFacts::Feathers);
			Goose.Part(ESmallShape::Cone, FVector(98, 0, 266), FVector(26, 26, 48), AirportFacts::Beak, FQuat(FVector::RightVector, HALF_PI));
			// The wands: up and down while he waves, both forward once he has cleared somebody.
			for (const float Side : { -1.f, 1.f })
			{
				const double Swing = State == EState::Clears ? HALF_PI : 0.5 * FMath::Sin(Age * 5.f + Side);
				Goose.Part(ESmallShape::Cylinder, FVector(10 + 50 * FMath::Sin(Swing), 140 * Side, 175 + 40 * FMath::Cos(Swing)), FVector(16, 16, 120), AirportFacts::Wand, FQuat(FVector::RightVector, Swing), 3.f);
			}
		}
		for (const FPilot& P : Flight)
			if (const FSurfer* S = Find(Game, P.Id)) Toys->Put(ESmallShape::Cube, S->Pos + FVector(0, 0, 150. * S->Size), FVector(70., 338., 6.) * S->Size, AirportFacts::Card, SmallNew::Facing(S->Yaw) * FQuat(FVector::ForwardVector, Bank(P)));
	}

	virtual void Stop(ARoundGame& Game) override
	{
		// Sends everybody back to their roads.
		if (ACrowd* Crowd = Game.Crowd(); Crowd && Id) Crowd->StopAttracting(Id);
		Id = 0;
		Flight.Reset();
		Over();
	}

	virtual bool Points(FVector& Where) const override { Where = At + FVector(0, 0, 460); return State == EState::Waves; }
	virtual const TCHAR* PointsText() const override { return TEXT("Under a wand"); }

private:
	enum class EState : uint8 { Waves, Clears, Packs };
	struct FPilot
	{
		int32 Id = 0;
		FPropMemo Memo;
	};
	void Go(EState Next) { State = Next; Since = 0.f; }
	/** Where his flight waits: a few metres behind him. */
	FVector Queue() const { return At - Raise(Way(Yaw) * 480.f, 0.); }
	/** The ground under one of his wands: -1 is the one to his left, 1 the one to his right. */
	FVector WandAt(float Side) const { return At + Raise(Way(Yaw) * 16.f + Way(Yaw + 90.f) * Side * 210.f, 0.); }
	bool UnderWand(const ARoundGame& Game, float Side) const { return SmallNew::CarWithin(Game, WandAt(Side), FMath::Max(Num(TEXT("GooseReachMetres")), 0.5f) * 100.f); }
	/** Cardboard wings wobble, each pair in its own time. */
	double Bank(const FPilot& P) const { return 0.16 * FMath::Sin(Age * 7.f + P.Id * 1.7f); }

	/** Gives wings to ordinary surfers near him until the flight is full. */
	void Call(ARoundGame& Game)
	{
		const int32 Seats = FMath::Clamp(FMath::RoundToInt(Num(TEXT("GooseFlight"))), 0, 8);
		if (Flight.Num() >= Seats) return;
		ACrowd& Crowd = *Game.Crowd();
		Crowd.Gather(Flat(At), FMath::Max(Num(TEXT("GooseCallMetres")), 5.f) * 100.f, Found);
		// The closest ones first.
		Found.Sort([this](const FSurfer& A, const FSurfer& B) { return FVector2f::DistSquared(A.Flat(), Flat(At)) < FVector2f::DistSquared(B.Flat(), Flat(At)); });
		for (FSurfer* S : Found)
		{
			if (Flight.Num() >= Seats) break;
			if (!IsNormal(*S) || !IsFree(*S) || FMath::Abs(S->Pos.Z - At.Z) > 600. || !Crowd.Lure(*S, Id)) continue;
			Flight.AddDefaulted_GetRef().Id = S->Id;
		}
		Found.Reset();
	}

	/** Seconds: his salute, and how long he takes to pack up. */
	static constexpr float Salute = 0.6f, Packs = 0.4f;
	EState State = EState::Waves;
	FVector At = FVector::ZeroVector, Lead = FVector::ZeroVector;
	float Yaw = 0.f, Age = 0.f, Since = 0.f, AskIn = 0.f;
	/** The number of the place they gather at, from the crowd. */
	int32 Id = 0;
	TArray<FPilot> Flight;
	TArray<FSurfer*> Found;
	FPropMemo Memo;
};

TUniquePtr<FSmallSurprise> MakeGooseControl() { return MakeUnique<FGooseControl>(); }

// ---------------------------------------------------------------- Boarding Denied

namespace AirportFacts
{
	static const FLinearColor Post(0.55f, 0.6f, 0.68f), Lamp(1.f, 0.15f, 0.1f);
	/** The three boards, from the lowest one up. */
	static const FLinearColor Boards[] = { FLinearColor(0.2f, 0.45f, 0.95f), FLinearColor(0.95f, 0.2f, 0.15f), FLinearColor(1.f, 0.75f, 0.15f) };
	static const FName Jammed[] = { "JammedBlue", "JammedRed", "JammedGold" };
	/** Where each lies in the stack, in the gate's own space in cm with X to its right and Y to its front, and how it is tipped, in degrees. */
	static const FVector Lies[] = { FVector(-43., 123., 75.5), FVector(45., 157., 125.3), FVector(-22., 194., 182.4) };
	static constexpr float Tipped[] = { -7.45f, 6.3f, -8.02f };
}

/**
 * A carry-on scanner stands on the road, with three surfboards jammed into it that were never going to fit. Ram the stack with the car,
 * and the boards shoot out the other side, fanned out, and take everybody they meet off their feet.
 */
class FBoardingDenied : public FSmallNewSurprise
{
public:
	virtual FName Map() const override { return "Airport"; }
	virtual const TCHAR* Title() const override { return TEXT("Boarding Denied"); }
	virtual bool HasArt(const FPropArt& Art, const FWildArt&) const override
	{
		for (const FName N : AirportFacts::Jammed) if (!Art.Has(N)) return false;
		return Art.Has("CarryOnGate", "Gate_Spin");
	}
	virtual void Need(FPropArt& Art, FWildArt&) const override { Art.Need("CarryOnGate"); for (const FName N : AirportFacts::Jammed) Art.Need(N); }

	virtual bool Start(ARoundGame& Game, bool bForced) override
	{
		const ABuggyPawn* Car = Game.Car();
		if ((bPlain && !Toys) || !Car) return false;
		int32 Road = INDEX_NONE;
		float Along = 0.f;
		// On the road, so there is somebody for the boards to meet.
		if (!SmallNew::RoadAhead(Game, FMath::Max(Num(TEXT("DeniedLeadMetres")), 8.f), 0.f, bForced, Road, Along)) return false;
		Gate = Put(Game, Game.Map().Roads[Road].At(Along), (float)Car->GetActorLocation().Z + 800.f);
		// The stack looks at the car.
		Yaw = SmallNew::YawOf(Flat(Car->GetActorLocation()) - Flat(Gate));
		Age = Since = 0.f; State = EState::Jams; Down = 0; Met.Reset();
		Runs(Game, Gate);
		Game.Noise("DeniedBeeps", Gate);
		Shout(Game, TEXT("BOARDING DENIED!"), TEXT("Ram the stack of boards"));
		return true;
	}

	virtual bool KeepActive(ARoundGame& Game, FMapKeep& K) override
	{
		int32 Phase = int32(State);
		K(TEXT("phase"), Phase, 0, int32(EState::Done)); K(TEXT("place"), Place);
		K(TEXT("gate"), Gate); K(TEXT("from"), From); K(TEXT("shot"), Shot);
		K(TEXT("age"), Age); K(TEXT("since"), Since); K(TEXT("yaw"), Yaw); K(TEXT("down"), Down, 0);
		K.Who(TEXT("met"), Met);
		if (K.Reads()) { State = EState(Phase); Runs(Game, Place); }
		return true;
	}

	virtual bool Step(ARoundGame& Game, float Dt) override
	{
		Age += Dt; Since += Dt;
		const float Long = Num(TEXT("DeniedSeconds")), Lasts = FMath::Max(Num(TEXT("DeniedBoardSeconds")), 0.1f);
		switch (State)
		{
		case EState::Jams:
			if (Age >= Long) return false;
			if (Age < 0.4f || Age >= Long - 1.f || !AtStack(Game)) break;
			{
				// Out the other side: the way the car drives, or else away from it.
				const ABuggyPawn* Car = Game.Car();
				const FVector Drive = Car->GetState().Velocity;
				Shot = (Drive.SizeSquared2D() > FMath::Square(300.) ? Flat(Drive) : Flat(Stack()) - Flat(Car->GetActorLocation())).GetSafeNormal();
				if (Shot.IsNearlyZero()) Shot = Way(Yaw + 180.f);
				From = Stack();
				State = EState::Flies; Since = 0.f;
				Game.Noise("DeniedFling", From);
				Game.Fx()->Burst(From + FVector(0, 0, 120), 14, 0.9f, AirportFacts::Boards[1], AirportFacts::Boards[2], 0.3f);
			}
			break;
		case EState::Flies:
			if (Since < Lasts) { Sweep(Game, Dt); break; }
			State = EState::Done; Since = 0.f;
			if (Down > 0) { Game.Noise("DeniedStrike", From); Shout(Game, TEXT("OVERSIZE BAGGAGE!"), FString::Printf(TEXT("%d flattened"), Down)); }
			break;
		case EState::Done:
			if (Since >= Packs) return false;
			break;
		}
		return true;
	}

	virtual void Draw(ARoundGame& Game, FPropArt& Art, FWildArt&) override
	{
		if (bPlain && !Toys) return;
		const float Long = Num(TEXT("DeniedSeconds")), Lasts = FMath::Max(Num(TEXT("DeniedBoardSeconds")), 0.1f);
		const float Grown = Smooth(Age / 0.4f) * (State == EState::Done ? Smooth(1.f - Since / Packs) : Smooth((Long - Age) / 0.4f + (State == EState::Flies ? 1.f : 0.f)));
		const FQuat Faces = FPropArt::Facing(Yaw);
		if (Grown > 0.01f)
		{
			if (!bPlain) Art.Put("CarryOnGate", FTransform(Faces, Gate, FVector(Grown)), "Gate_Spin", Age, &GateMemo);
			else
			{
				const FSmallFigure Frame(*Toys, Gate, SmallNew::Facing(Yaw), Grown);
				for (const float Side : { -1.f, 1.f }) Frame.Part(ESmallShape::Cylinder, FVector(0, 230 * Side, 130), FVector(34, 34, 260), AirportFacts::Post);
				Frame.Part(ESmallShape::Cube, FVector(0, 0, 270), FVector(40, 493, 30), AirportFacts::Post);
				Frame.Part(ESmallShape::Ball, FVector(0, 0, 300), FVector(40.), AirportFacts::Lamp, FQuat::Identity, 1.5f + 1.5f * FMath::Sin(Age * 10.f));
			}
		}
		if (State == EState::Done) return;
		for (int32 i = 0; i < 3; ++i)
		{
			// Jammed into the gate, or on its way: flat, across the way it flies, and gone in the last moment.
			FVector At = Gate + Faces.RotateVector(AirportFacts::Lies[i]);
			FQuat Turn = Faces * FQuat(FVector::RightVector, FMath::DegreesToRadians((double)AirportFacts::Tipped[i]));
			float Size = Grown;
			if (State == EState::Flies)
			{
				const FVector2f Dir = Fan(i);
				At = From + Raise(Dir * Speed() * Since, 110. + 25. * i);
				Turn = FPropArt::Facing(SmallNew::YawOf(Dir)) * FQuat(FVector::UpVector, (double)(Since * (i - 1) * 2.f));
				Size = Smooth((Lasts - Since) / 0.12f);
			}
			if (Size <= 0.01f) continue;
			if (!bPlain) Art.Put(AirportFacts::Jammed[i], FTransform(Turn, At, FVector(Size)), NAME_None, 0.f, &BoardMemos[i]);
			else Toys->Put(ESmallShape::Cube, At, FVector(742., 62., 14.) * Size, AirportFacts::Boards[i], Turn);
		}
	}

	virtual void Stop(ARoundGame&) override { Met.Reset(); Over(); }

	virtual bool Points(FVector& Where) const override { Where = Stack() + FVector(0, 0, 380); return State == EState::Jams; }
	virtual const TCHAR* PointsText() const override { return TEXT("Ram it"); }

private:
	enum class EState : uint8 { Jams, Flies, Done };
	static float Speed() { return FMath::Max(Num(TEXT("DeniedBoardSpeed")), 1.f) * 100.f; }
	/** The middle of the stack on the ground: 1.59 m in front of the gate. */
	FVector Stack() const { return Gate + Raise(Way(Yaw) * 159.f, 0.); }
	/** The car is in the stack: 8.3 m wide and 1.2 m deep, and a car's length around that. */
	bool AtStack(const ARoundGame& Game) const
	{
		const ABuggyPawn* Car = Game.Car();
		if (!Car) return false;
		const FVector Off = Car->GetActorLocation() - Stack();
		const FVector2f Ahead = Way(Yaw);
		return FMath::Abs(Off.Z) < 450. && FMath::Abs(Flat(Off) | Ahead) < 60.f + 260.f && FMath::Abs(Flat(Off) | FVector2f(-Ahead.Y, Ahead.X)) < 415.f + 130.f;
	}
	/** Which way each board flies: 16 degrees to one side, straight, and 16 to the other. */
	FVector2f Fan(int32 i) const { return Way(SmallNew::YawOf(Shot) + (i - 1) * 16.f); }

	/** Everybody a board's long edge meets on its way gets it once, whichever of the three it is. */
	void Sweep(ARoundGame& Game, float Dt)
	{
		const float Hit = SmallNew::HitWorth(Game, Num(TEXT("DeniedDamage"))), Moved = Speed() * Dt;
		for (int32 i = 0; i < 3; ++i)
		{
			const FVector2f Dir = Fan(i), Across(-Dir.Y, Dir.X), Middle = Flat(From) + Dir * Speed() * Since;
			for (FSurfer* S : Game.Crowd()->Gather(Middle, 371.f + 80.f))
			{
				if (!IsNormal(*S) || FMath::Abs(S->Pos.Z - From.Z) > 400. || Met.Contains(S->Id)) continue;
				const FVector2f Off = S->Flat() - Middle;
				// Whoever the edge has passed since the last step, with a little to spare.
				if (FMath::Abs(Off | Across) > 371.f + 40.f || (Off | Dir) > 60.f || (Off | Dir) < -Moved - 60.f) continue;
				Met.Add(S->Id);
				Down += SmallNew::Bump(Game, *S, Hit, "BoardingDenied", Raise(Dir * 520.f + Across * ((Off | Across) > 0.f ? 120.f : -120.f), 400.));
				Game.Noise("DeniedPin", S->Pos, 0.8f);
			}
		}
	}

	/** Seconds the gate takes to fold up after the boards are gone. */
	static constexpr float Packs = 0.8f;
	EState State = EState::Jams;
	FVector Gate = FVector::ZeroVector, From = FVector::ZeroVector;
	FVector2f Shot = FVector2f(1.f, 0.f);
	float Yaw = 0.f, Age = 0.f, Since = 0.f;
	int32 Down = 0;
	/** Whom a board has met already. */
	TArray<int32> Met;
	FPropMemo GateMemo, BoardMemos[3];
};

TUniquePtr<FSmallSurprise> MakeBoardingDenied() { return MakeUnique<FBoardingDenied>(); }
