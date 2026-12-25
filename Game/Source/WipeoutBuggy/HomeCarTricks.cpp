// The tricks of the five cars that are at home somewhere: the snow cat's Hairball, the harvester's Hot Popcorn, the piano's High Note, the suitcase's Dirty Laundry
// and the saucer's Tea Time. Times, reach and damage come from data/car_extras.csv through FNewCars::Num, so the F1 menu can change them in the middle of a trick.
#include "HomeCars.h"

#if defined(WB_NEW_CARS)
#include "BuggyPawn.h"
#include "CarTrick.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "MapActors.h"
#include "RoundGame.h"

namespace HomeCarTricks
{
	const FDamageFrom ByTrick{ INDEX_NONE, "Trick" };
	const FLinearColor Fur(.86f, .33f, .06f), DarkFur(.42f, .11f, .02f), Slime(.62f, .86f, .3f), Corn(1.f, .93f, .74f), Butter(1.f, .68f, .14f), Brass(1.f, .6f, .08f), Ink(.03f, .02f, .04f), Tea(.42f, .16f, .03f), Steam(.95f, .95f, .92f);
	const FLinearColor Clothes[6] = { FLinearColor(.9f, .1f, .16f), FLinearColor(.95f, .92f, .84f), FLinearColor(.08f, .4f, .85f), FLinearColor(1.f, .62f, .1f), FLinearColor(.95f, .3f, .55f), FLinearColor(.12f, .62f, .4f) };

	static FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
	static FVector Up(const FVector2f& D, float Z) { return FVector(D.X, D.Y, Z); }
	static FVector Foot(const ABuggyPawn& Car) { return Car.GetActorLocation() - Car.GetActorUpVector() * Car.Model().HullHeight; }
	static FVector2f Nose(const ABuggyPawn& Car) { return Flat(Car.GetActorForwardVector()).GetSafeNormal(); }
	static bool Free(const ACrowd& C, const FSurfer& S) { return !S.bDead && !C.InAir(S) && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Fly && C.Clock() >= S.FlatUntil; }
	/** Hits him so that he flies this way, whether it beats him or not. */
	static void Hit(ACrowd& C, FSurfer& S, float Damage, const FVector& Way)
	{
		S.Kick = Way;
		C.Hurt(S, Damage, ByTrick);
		S.Kick = FVector::ZeroVector;
		if (!S.bDead && !S.Info->bBoss) C.KnockDown(S, Way);
	}
	/** A number that stays the same for the same two, from 0 to 1. */
	static float Dice(int32 A, int32 B) { return FMath::Frac(FMath::Abs(FMath::Sin(A * 12.9898f + B * 78.233f)) * 43758.547f); }

	/** Something small that flies in a curve and lies there for a moment. */
	struct FBit { FVector At, Speed; float Size = 14.f, Turn = 0.f, Age = 0.f, Life = 2.f, Floor = 0.f; int32 Look = 0; bool bLies = false; };
	static void Fly(TArray<FBit>& Bits, float Dt)
	{
		for (FBit& B : Bits)
		{
			B.Age += Dt;
			if (B.bLies) continue;
			B.Speed.Z -= 980.f * Dt;
			B.At += B.Speed * Dt;
			B.Turn += Dt * 9.f;
			if (B.At.Z > B.Floor || B.Speed.Z > 0.) continue;
			B.At.Z = B.Floor;
			if (B.Speed.Z < -260.) { B.Speed.Z *= -.35; B.Speed.X *= .5; B.Speed.Y *= .5; } else B.bLies = true;
		}
		Bits.RemoveAll([](const FBit& B) { return B.Age > B.Life; });
	}
}

// ---------------------------------------------------------------- the snow cat: Hairball. First it coughs, then it's out, and then it rolls

class FHairball : public FNewCarTrick
{
public:
	FHairball() : FNewCarTrick(FHomeCars::Cat) {}

	virtual void Start(ARoundGame& Round) override { bOut = false; Round.Noise("CatCough", Round.Car()->GetActorLocation()); }

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		using namespace HomeCarTricks;
		FHomeMoves::Get().Act = bOut ? 0.f : 1.f;
		if (bOut || Since < .55f) return;
		bOut = true;
		const ABuggyPawn& Car = *Round.Car();
		FBall& B = Balls.AddDefaulted_GetRef();
		B.Way = Nose(Car);
		B.Use = Round.Trick.Used;
		B.Speed = FHomeCars::BallSpeed * 100.f + FMath::Max(Car.GetState().ForwardSpeed, 0.f);
		B.Fat = 38.f;
		B.At = Foot(Car) + Up(B.Way * (Car.Model().Box.X * Car.GetSize() + 40.f), 90.f);
		B.Rise = 120.f;
		Round.Noise("CatHairball", B.At);
		Round.Fx()->Burst(B.At, 14, .8f, Slime, Fur);
	}

	virtual void Stop(ARoundGame& Round, bool bCut) override { FHomeMoves::Get().Act = 0.f; if (bCut) Balls.Reset(); }

	virtual void Always(ARoundGame& Round, float Dt) override
	{
		for (FBall& B : Balls) Roll(Round, B, Dt);
		Balls.RemoveAll([](const FBall& B) { return B.bOver; });
	}

	virtual void Draw(ARoundGame& Round, FPropArt& Art, FPropArt& Painted) override
	{
		using namespace HomeCarTricks;
		for (const FBall& B : Balls)
		{
			const FQuat Lies = FQuat(FRotator(0, FMath::RadiansToDegrees(FMath::Atan2(B.Way.Y, B.Way.X)), 0)) * FQuat(FVector::RightVector, B.Turned);
			FNewCars::Shape(TEXT("Sphere"), DarkFur, FTransform(Lies, B.At), FVector(B.Fat * 1.8f));
			// Tufts all over it, and a fish bone somebody has been missing.
			for (int32 i = 0; i < 11; ++i)
			{
				const float Z = 1.f - 2.f * (i + .5f) / 11.f, R = FMath::Sqrt(1.f - Z * Z), A = i * 2.4f;
				const FVector Out(FMath::Cos(A) * R, FMath::Sin(A) * R, Z);
				FNewCars::Shape(TEXT("Cone"), i % 3 ? Fur : DarkFur, FTransform(Lies * FQuat::FindBetweenVectors(FVector::UpVector, Out), B.At + Lies.RotateVector(Out * B.Fat * .95f)), FVector(B.Fat * .95f, B.Fat * .95f, B.Fat * .7f));
			}
			FNewCars::Shape(TEXT("Cylinder"), Steam, FTransform(Lies * FQuat(FVector::ForwardVector, 1.1f), B.At + Lies.RotateVector(FVector(0, B.Fat * .7f, B.Fat * .7f))), FVector(5, 5, B.Fat * 1.1f));
		}
	}

private:
	struct FBall { FVector At = FVector::ZeroVector; FVector2f Way = FVector2f(1, 0); float Speed = 0.f, Rise = 0.f, Fat = 38.f, Turned = 0.f, Age = 0.f; int32 Use = 0; bool bOver = false; };
	TArray<FBall> Balls;
	bool bOut = false;

	void Roll(ARoundGame& Round, FBall& B, float Dt)
	{
		using namespace HomeCarTricks;
		ACrowd& C = *Round.Crowd();
		B.Age += Dt;
		B.Rise -= 1400.f * Dt;
		const float Most = Num(TEXT("TrickRadius")) * 100.f, Far = B.Speed * Dt;
		B.Fat = FMath::Min(B.Fat + Far / 100.f * FHomeCars::BallGrows, Most);
		const FVector Next = B.At + Up(B.Way * Far, B.Rise * Dt);
		const float Floor = C.Ground(Flat(Next), B.At.Z - B.Fat) + B.Fat;
		// A step it can't roll up is a wall. Everything lower it hops over.
		const bool bWall = Floor > Next.Z + 60.f + B.Fat && B.Age > .15f;
		if (!bWall) B.At = Next;
		if (B.At.Z <= Floor) { B.At.Z = Floor; B.Rise = B.Rise < -420.f ? -B.Rise * .3f : 0.f; }
		B.Turned = FMath::Fmod(B.Turned + Far / FMath::Max(B.Fat, 1.f), 2.f * PI);
		for (FSurfer* S : C.Gather(Flat(B.At), B.Fat + 90.f))
		{
			if (S->TrickUse == B.Use || (!S->Info->bBoss && !Free(C, *S)) || FMath::Abs(S->Pos.Z - B.At.Z) > B.Fat + 200.f) continue;
			S->TrickUse = B.Use;
			const FVector2f Off = (S->Flat() - Flat(B.At)).GetSafeNormal();
			Hit(C, *S, Hits(*S), Up(B.Way * B.Speed * .45f + Off * 260.f, 520.f));
			Round.Noise("CatBowl", B.At, FMath::Min(.5f + B.Fat / 200.f, 1.2f));
			if (S->Info->bBoss) { B.bOver = true; break; }
		}
		if (FMath::FRand() < Dt * 8.f) Round.Fx()->Puff(B.At - FVector(0, 0, B.Fat * .6f), B.Fat * .7f, Fur, .4f, .35f);
		if (!bWall && !B.bOver && B.Age < Num(TEXT("TrickValue"))) return;
		B.bOver = true;
		Round.Fx()->Burst(B.At, 26, 1.2f, Fur, DarkFur);
		Round.Noise("CatBursts", B.At);
	}
};

// ---------------------------------------------------------------- the harvester: Hot Popcorn. Sprays to all sides for as long as the kettle holds

class FHotPopcorn : public FNewCarTrick
{
public:
	FHotPopcorn() : FNewCarTrick(FHomeCars::Harvester) {}

	virtual void Start(ARoundGame& Round) override { NextPop = 0.f; Round.Noise("PopcornStart", Round.Car()->GetActorLocation()); }

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		using namespace HomeCarTricks;
		FHomeMoves::Get().Act = 1.f;
		const ABuggyPawn& Car = *Round.Car();
		ACrowd& C = *Round.Crowd();
		const FVector At = Car.GetActorLocation(), Kettle = At + Car.GetActorUpVector() * 130. - Car.GetActorForwardVector() * 95.;
		const float Reach = Num(TEXT("TrickRadius")) * 100.f;
		// ---- one corn after the other, so the crowd goes down like popcorn too and not all at once
		if ((NextPop -= Dt) <= 0.f)
		{
			NextPop = .1f;
			TArray<FSurfer*> Near = C.Gather(Flat(At), Reach + 200.f);
			Near.RemoveAll([&](const FSurfer* S) { return S->TrickUse == Round.Trick.Used || (!S->Info->bBoss && !Free(C, *S)) || FVector2f::Distance(S->Flat(), Flat(At)) > Reach + (S->Info->bBoss ? 200.f : 0.f) || FMath::Abs(S->Pos.Z - At.Z) > 600.; });
			Near.Sort([&At](const FSurfer& A, const FSurfer& B) { return FVector2f::DistSquared(A.Flat(), Flat(At)) < FVector2f::DistSquared(B.Flat(), Flat(At)); });
			const int32 Most = FMath::Max(FMath::CeilToInt(Near.Num() / 4.f), 2);
			for (int32 i = 0; i < FMath::Min(Near.Num(), Most); ++i)
			{
				FSurfer& S = *Near[i];
				if (!Once(Round, S)) continue;
				const FVector2f Out = (S.Flat() - Flat(At)).GetSafeNormal();
				Round.Fx()->Burst(S.Pos + FVector(0, 0, 110), 6, .6f, Corn, Butter);
				Hit(C, S, Hits(S), Up(Out * 420.f, 460.f));
			}
			Round.Noise("PopcornPops", Kettle, .8f, FMath::FRandRange(.9f, 1.2f));
		}
		const int32 More = FMath::RoundToInt(FHomeCars::PopcornAmount * 60.f * Dt + FMath::FRand());
		for (int32 i = 0; i < More && Bits.Num() < 220; ++i)
		{
			const float A = FMath::FRand() * 2.f * PI, Fast = FMath::FRandRange(.35f, 1.f) * Reach;
			FBit& B = Bits.AddDefaulted_GetRef();
			B.At = Kettle;
			B.Speed = FVector(FMath::Cos(A) * Fast, FMath::Sin(A) * Fast, FMath::FRandRange(480.f, 820.f)) + Car.GetState().Velocity * .6;
			B.Size = FMath::FRandRange(13.f, 24.f); B.Life = FMath::FRandRange(1.6f, 3.f); B.Look = FMath::RandHelper(5);
			B.Floor = Foot(Car).Z + 8.f;
		}
	}

	virtual void Stop(ARoundGame& Round, bool bCut) override { FHomeMoves::Get().Act = 0.f; if (bCut) Bits.Reset(); }
	virtual void Always(ARoundGame& Round, float Dt) override { HomeCarTricks::Fly(Bits, Dt); }

	virtual void Draw(ARoundGame& Round, FPropArt& Art, FPropArt& Painted) override
	{
		using namespace HomeCarTricks;
		for (const FBit& B : Bits)
		{
			// Two balls that grew into each other: from a car that is exactly what popcorn looks like.
			const float Size = B.Size * FMath::Clamp((B.Life - B.Age) * 3.f, 0.f, 1.f);
			const FQuat Q(FVector(.5, .7, .51).GetSafeNormal(), B.Turn + B.Look);
			FNewCars::Shape(TEXT("Sphere"), B.Look ? Corn : Butter, FTransform(Q, B.At), FVector(Size));
			FNewCars::Shape(TEXT("Sphere"), Corn, FTransform(Q, B.At + Q.RotateVector(FVector(Size * .45, Size * .2, 0))), FVector(Size * .75f));
		}
	}

private:
	TArray<HomeCarTricks::FBit> Bits;
	float NextPop = 0.f;
};

// ---------------------------------------------------------------- the piano: High Note. A deep breath, and then nobody stands any more

class FHighNote : public FNewCarTrick
{
public:
	FHighNote() : FNewCarTrick(FHomeCars::Piano) {}

	virtual void Start(ARoundGame& Round) override { Front = 0.f; Rings = 0; Round.Noise("PianoBreath", Round.Car()->GetActorLocation()); }

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		using namespace HomeCarTricks;
		const ABuggyPawn& Car = *Round.Car();
		ACrowd& C = *Round.Crowd();
		const FVector At = Car.GetActorLocation();
		const float Reach = Num(TEXT("TrickRadius")) * 100.f, Breath = FMath::Min(.45f, Whole * .3f);
		FHomeMoves::Get().Act = FMath::Clamp(Since / Breath, 0.f, 1.f);
		if (Since < Breath) return;
		if (Front <= 0.f) { Round.Noise("PianoHighNote", At); Round.Car()->Shake(.5f); }
		Front = FMath::Clamp((Since - Breath) / FMath::Max(Whole - Breath - .15f, .1f), .001f, 1.f) * Reach;
		if (const int32 Now = FMath::FloorToInt((Since - Breath) / .16f); Now >= Rings) { Rings = Now + 1; Round.Fx()->Ring(Foot(Car) + FVector(0, 0, 40), Reach, Rings % 2 ? Brass : Steam, FMath::Max(Whole - Since, .25f)); }
		for (FSurfer* S : C.Gather(Flat(At), Front + 250.f))
		{
			const FVector2f D = S->Flat() - Flat(At);
			if ((!S->Info->bBoss && !Free(C, *S)) || D.Size() > Front + (S->Info->bBoss ? 250.f : 0.f) || FMath::Abs(S->Pos.Z - At.Z) > 700. || !Once(Round, *S)) continue;
			const float Close = 1.f - .5f * D.Size() / FMath::Max(Reach, 1.f);
			Hit(C, *S, Hits(*S), Up(D.GetSafeNormal() * 760.f * Close, 430.f * Close));
			if (FMath::FRand() < .3f) Round.Fx()->Star(S->Pos + FVector(0, 0, 210), 0.f, .6f, false);
		}
		// ---- notes in the air
		if (FMath::FRand() < Dt * 26.f)
		{
			const float A = FMath::FRand() * 2.f * PI;
			FBit& B = Notes.AddDefaulted_GetRef();
			B.At = At + FVector(FMath::Cos(A) * 90., FMath::Sin(A) * 90., 120.);
			B.Speed = FVector(FMath::Cos(A) * 700.f, FMath::Sin(A) * 700.f, FMath::FRandRange(520.f, 760.f)) + Car.GetState().Velocity * .5;
			B.Size = FMath::FRandRange(26.f, 40.f); B.Life = 1.3f; B.Floor = -1.e6f; B.Look = FMath::RandHelper(2);
		}
	}

	virtual void Stop(ARoundGame& Round, bool bCut) override { FHomeMoves::Get().Act = 0.f; if (bCut) Notes.Reset(); }
	virtual void Always(ARoundGame& Round, float Dt) override { HomeCarTricks::Fly(Notes, Dt); }

	virtual void Draw(ARoundGame& Round, FPropArt& Art, FPropArt& Painted) override
	{
		using namespace HomeCarTricks;
		for (const FBit& B : Notes)
		{
			const float Size = B.Size * FMath::Clamp((B.Life - B.Age) * 4.f, 0.f, 1.f);
			const FQuat Q(FRotator(0, B.Turn * 20.f, 14.f));
			const FLinearColor& Paint = B.Look ? Brass : Ink;
			FNewCars::Shape(TEXT("Sphere"), Paint, FTransform(Q, B.At), FVector(Size * .7f, Size, Size * .75f));
			FNewCars::Shape(TEXT("Cylinder"), Paint, FTransform(Q, B.At + Q.RotateVector(FVector(0, Size * .42, Size * .95))), FVector(Size * .16f, Size * .16f, Size * 1.9f));
			FNewCars::Shape(TEXT("Cube"), Paint, FTransform(Q, B.At + Q.RotateVector(FVector(0, Size * .75, Size * 1.7))), FVector(Size * .14f, Size * .7f, Size * .32f));
		}
	}

private:
	TArray<HomeCarTricks::FBit> Notes;
	float Front = 0.f;
	int32 Rings = 0;
};

// ---------------------------------------------------------------- the suitcase: Dirty Laundry. It bursts open, and everybody around wears somebody's laundry

class FDirtyLaundry : public FNewCarTrick
{
public:
	FDirtyLaundry() : FNewCarTrick(FHomeCars::Luggage) {}

	virtual void Start(ARoundGame& Round) override
	{
		using namespace HomeCarTricks;
		const ABuggyPawn& Car = *Round.Car();
		ACrowd& C = *Round.Crowd();
		const FVector At = Car.GetActorLocation(), Open = At + Car.GetActorUpVector() * 70. - Car.GetActorForwardVector() * 80.;
		const float Reach = Num(TEXT("TrickRadius")) * 100.f;
		Round.Noise("LuggageBursts", Open);
		Round.Fx()->Ring(Foot(Car) + FVector(0, 0, 30), Reach, Clothes[3], .5f);
		for (int32 i = 0; i < 70; ++i)
		{
			const float A = FMath::FRand() * 2.f * PI, Fast = FMath::FRandRange(.2f, 1.f) * Reach * .95f;
			FBit& B = Laundry.AddDefaulted_GetRef();
			B.At = Open;
			B.Speed = FVector(FMath::Cos(A) * Fast, FMath::Sin(A) * Fast, FMath::FRandRange(420.f, 780.f)) + Car.GetState().Velocity * .5;
			B.Size = FMath::FRandRange(34.f, 62.f); B.Life = Whole + FMath::FRandRange(0.f, 1.2f); B.Look = FMath::RandHelper(6);
			B.Floor = Foot(Car).Z + 4.f;
		}
		Buried.Reset();
		for (FSurfer* S : C.Gather(Flat(At), Reach + 250.f))
		{
			const float Far = FVector2f::Distance(S->Flat(), Flat(At));
			if (FMath::Abs(S->Pos.Z - At.Z) > 600. || Far > Reach + (S->Info->bBoss ? 250.f : 0.f)) continue;
			if (S->Info->bBoss) { if (Once(Round, *S)) C.Hurt(*S, Hits(*S), ByTrick); continue; }
			if (!Free(C, *S) || !Once(Round, *S)) continue;
			C.Stop(*S, Whole, false, INDEX_NONE, true);
			Buried.Add(S->Id);
		}
	}

	virtual void Advance(ARoundGame& Round, float Dt) override { FHomeMoves::Get().Act = Since < Whole * .55f ? 1.f : 0.f; }

	virtual void Stop(ARoundGame& Round, bool bCut) override
	{
		using namespace HomeCarTricks;
		FHomeMoves::Get().Act = 0.f;
		ACrowd& C = *Round.Crowd();
		// Blind, wrapped in a stranger's trousers, and then they walk. That can only end one way.
		if (!bCut)
			for (const int32 Id : Buried)
				if (FSurfer* S = C.Find(Id); S && Free(C, *S))
				{
					const float A = Round.Luck().FRand() * 2.f * PI;
					Hit(C, *S, Hits(*S), FVector(FMath::Cos(A) * 300.f, FMath::Sin(A) * 300.f, 380.f));
					Round.Fx()->Burst(S->Pos + FVector(0, 0, 120), 5, .6f, Clothes[Id % 6], Clothes[(Id + 2) % 6]);
				}
		if (!bCut && Buried.Num()) Round.Noise("LuggageTrips", Round.Car() ? Round.Car()->GetActorLocation() : FVector::ZeroVector);
		if (bCut) Laundry.Reset();
		Buried.Reset();
	}

	/** They can't see it coming. */
	virtual bool Meets(ARoundGame& Round, FSurfer& S) override { return false; }
	virtual void Always(ARoundGame& Round, float Dt) override { HomeCarTricks::Fly(Laundry, Dt); }

	virtual void Draw(ARoundGame& Round, FPropArt& Art, FPropArt& Painted) override
	{
		using namespace HomeCarTricks;
		for (const FBit& B : Laundry)
		{
			// Socks, shirts and trousers, as far as anybody can tell at this speed.
			const float Size = B.Size * FMath::Clamp((B.Life - B.Age) * 3.f, 0.f, 1.f);
			const FQuat Q = B.bLies ? FQuat(FRotator(0, B.Turn * 57.f, 0)) : FQuat(FVector(.3, .8, .52).GetSafeNormal(), B.Turn);
			const FLinearColor& Paint = Clothes[B.Look];
			if (B.Look % 3 == 0) { FNewCars::Shape(TEXT("Cube"), Paint, FTransform(Q, B.At), FVector(Size, Size * .9f, 5)); FNewCars::Shape(TEXT("Cube"), Paint, FTransform(Q, B.At + Q.RotateVector(FVector(Size * .3, 0, 0))), FVector(Size * .35f, Size * 1.6f, 5)); }
			else if (B.Look % 3 == 1) { FNewCars::Shape(TEXT("Cube"), Paint, FTransform(Q, B.At), FVector(Size * .9f, Size * .3f, 9)); FNewCars::Shape(TEXT("Cube"), Paint, FTransform(Q, B.At + Q.RotateVector(FVector(Size * .36, Size * .28, 0))), FVector(Size * .3f, Size * .5f, 9)); }
			else for (const float Side : { -1.f, 1.f }) FNewCars::Shape(TEXT("Cube"), Paint, FTransform(Q * FQuat(FVector::UpVector, Side * .18f), B.At + Q.RotateVector(FVector(0, Side * Size * .26, 0))), FVector(Size * 1.4f, Size * .42f, 6));
		}
		if (!Round.Trick.IsOn()) return;
		// And one piece over every head.
		for (const int32 Id : Buried)
			if (const FSurfer* S = Round.Crowd()->Find(Id); S && !S->bDead)
			{
				const FLinearColor& Paint = Clothes[Id % 6];
				const FVector Head = S->Pos + FVector(0, 0, S->Info->Name == "SmallSurfer" ? 118 : 168);
				const FQuat Q(FRotator(8.f * FMath::Sin(Since * 9.f + Id), S->Yaw + 40.f * Dice(Id, 3), 0));
				FNewCars::Shape(TEXT("Sphere"), Paint, FTransform(Q, Head), FVector(62, 62, 56));
				FNewCars::Shape(TEXT("Cone"), Paint, FTransform(Q, Head - FVector(0, 0, 24)), FVector(92, 92, 62));
			}
	}

private:
	TArray<HomeCarTricks::FBit> Laundry;
	TArray<int32> Buried;
};

// ---------------------------------------------------------------- the saucer: Tea Time. One hop, and everything in the cup ends up under it

class FTeaTime : public FNewCarTrick
{
public:
	FTeaTime() : FNewCarTrick(FHomeCars::Saucer) {}

	virtual float Long(float Seconds) const override { return Seconds + 3.f; }

	virtual void Start(ARoundGame& Round) override
	{
		using namespace HomeCarTricks;
		ABuggyPawn& Car = *Round.Car();
		bSpilled = false;
		// As high as the menu says, whatever the gravity here is.
		const float G = Car.Tuning().Gravity * 100.f * FMath::Max(Car.MapGravity(), .1f);
		const FVector V = Car.GetState().Velocity;
		Car.Toss(FVector(V.X, V.Y, FMath::Max(float(V.Z), 0.f) + FMath::Sqrt(2.f * G * FHomeCars::TeaHop * 100.f)));
		Round.Noise("SaucerHop", Car.GetActorLocation());
		Round.Fx()->Ring(Foot(Car), 420.f, Slime, .4f);
	}

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		FHomeMoves::Get().Act = bSpilled ? 0.f : 1.f;
		const FBuggyState& S = Round.Car()->GetState();
		if (!bSpilled && (Since > 2.9f || (Since > .5f && S.GroundedWheels > 1))) Spill(Round);
	}

	virtual void Landed(ARoundGame& Round) override { if (Round.Trick.IsOn() && !bSpilled && Since > .2f) Spill(Round); }
	virtual void Stop(ARoundGame& Round, bool bCut) override { FHomeMoves::Get().Act = 0.f; if (bCut) Pools.Reset(); }

	virtual void Always(ARoundGame& Round, float Dt) override
	{
		using namespace HomeCarTricks;
		ACrowd& C = *Round.Crowd();
		const double Now = C.Clock();
		Pools.RemoveAll([Now](const FPool& P) { return P.Until < Now; });
		if (Pools.IsEmpty()) return;
		if ((NextStep -= Dt) <= 0.f)
		{
			NextStep = .2f;
			// Hot feet: whoever walks in gets it once, and everybody in it is slow.
			for (const FPool& P : Pools)
				for (FSurfer* S : C.Gather(Flat(P.At), P.Radius))
				{
					if (S->Info->bBoss || !Free(C, *S) || FMath::Abs(S->Pos.Z - P.At.Z) > 250.) continue;
					C.Chill(*S, Num(TEXT("TrickValue")), .5f);
					if (S->TrickUse != P.Use) { S->TrickUse = P.Use; Hit(C, *S, Hits(*S), FVector(Round.Luck().FRandRange(-160.f, 160.f), Round.Luck().FRandRange(-160.f, 160.f), 520.f)); Round.Noise("SaucerHot", S->Pos); }
				}
		}
		for (const FPool& P : Pools)
			if (FMath::FRand() < Dt * 14.f)
			{
				const float A = FMath::FRand() * 2.f * PI, R = P.Radius * FMath::Sqrt(FMath::FRand());
				Round.Fx()->Puff(P.At + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 30), FMath::FRandRange(60.f, 120.f), Steam, 1.1f, .3f, .1f, FVector(0, 0, 150));
			}
	}

	virtual void Draw(ARoundGame& Round, FPropArt& Art, FPropArt& Painted) override
	{
		using namespace HomeCarTricks;
		const double Now = Round.Crowd()->Clock();
		for (const FPool& P : Pools)
			for (int32 i = 0; i < P.Drops.Num(); ++i)
			{
				// Flat round puddles that overlap, each at the height of the ground under it.
				const float Size = P.Drops[i].W * FMath::Clamp(float(P.Until - Now) * 1.2f, 0.f, 1.f) * FMath::Clamp(float(Now - P.From) * 5.f, 0.f, 1.f);
				FNewCars::Shape(TEXT("Cylinder"), Tea, FTransform(FVector(P.Drops[i])), FVector(Size, Size, 4), .06f);
			}
	}

private:
	struct FPool { FVector At = FVector::ZeroVector; float Radius = 0.f; double From = 0, Until = 0; int32 Use = 0; TArray<FVector4> Drops; };
	TArray<FPool> Pools;
	bool bSpilled = false;
	float NextStep = 0.f;

	void Spill(ARoundGame& Round)
	{
		using namespace HomeCarTricks;
		bSpilled = true;
		ABuggyPawn& Car = *Round.Car();
		ACrowd& C = *Round.Crowd();
		const FVector Down = Foot(Car);
		const float Reach = Num(TEXT("TrickRadius")) * 100.f;
		FPool& P = Pools.AddDefaulted_GetRef();
		P.At = FVector(Down.X, Down.Y, C.Ground(Flat(Down), Down.Z)); P.Radius = Reach; P.From = C.Clock(); P.Until = P.From + Num(TEXT("TrickSeconds")); P.Use = Round.Trick.Used;
		for (int32 i = 0; i < 15; ++i)
		{
			const float R = i ? Reach * .72f * FMath::Sqrt(i / 14.f) : 0.f, A = i * 2.4f, Size = i ? Reach * FMath::FRandRange(.38f, .62f) : Reach * 1.25f;
			const FVector2f D = Flat(P.At) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R;
			const float Z = C.Ground(D, P.At.Z);
			if (FMath::Abs(Z - P.At.Z) < 150.f) P.Drops.Add(FVector4(D.X, D.Y, Z + 2.f + .3f * i, Size));
		}
		for (FSurfer& S : C.Surfers)
			if (S.Info->bBoss && !S.bDead && FVector2f::Distance(S.Flat(), Flat(P.At)) < Reach + 250.f && Once(Round, S)) C.Hurt(S, Hits(S), ByTrick);
		Round.Fx()->Burst(P.At + FVector(0, 0, 60), 30, 1.3f, Tea, Butter);
		Round.Fx()->Ring(P.At + FVector(0, 0, 30), Reach, Butter, .5f);
		Car.Shake(.5f);
		Round.Noise("SaucerSpill", P.At);
	}
};

// ----------------------------------------------------------------

const TCHAR* FHomeCars::TitleOf(FName Kind)
{
	return Kind == "Hairball" ? TEXT("Hairball") : Kind == "HotPopcorn" ? TEXT("Hot popcorn") : Kind == "HighNote" ? TEXT("High note") : Kind == "DirtyLaundry" ? TEXT("Dirty laundry") : Kind == "TeaTime" ? TEXT("Tea time") : TEXT("");
}

TSharedPtr<FNewCarTrick> FHomeCars::MakeTrick(FName Kind)
{
	if (Kind == "Hairball") return MakeShared<FHairball>();
	if (Kind == "HotPopcorn") return MakeShared<FHotPopcorn>();
	if (Kind == "HighNote") return MakeShared<FHighNote>();
	if (Kind == "DirtyLaundry") return MakeShared<FDirtyLaundry>();
	if (Kind == "TeaTime") return MakeShared<FTeaTime>();
	return nullptr;
}
#endif
