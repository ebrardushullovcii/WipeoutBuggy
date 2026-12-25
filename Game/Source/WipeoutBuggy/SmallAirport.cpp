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
		AskIn = FMath::FRandRange(0.f, 0.3f);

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
		Call(Game);

		Runs(Game, At);
		Game.Noise("GooseHere", At);
		Shout(Game, TEXT("GOOSE CONTROL!"), TEXT("Drive under a glowing wand"));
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
