// The five newest tricks: the lawnmower's Fresh Cut, the bumper car's Ding Ding, the swan's Ugly Takeoff, the dragster's Parasol Brake and the limo's Red Carpet.
// Times, reach and damage come from data/car_extras.csv through FNewCars::Num, so the F1 menu can change them in the middle of a trick.
#include "NewCars.h"

#if defined(WB_NEW_CARS)
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "HomeCars.h"
#include "MapActors.h"
#include "NewCarLooks.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace NewCarTricks
{
	const FDamageFrom ByTrick{ INDEX_NONE, "Trick" };
	const FLinearColor Straw(.86f, .6f, .16f), DarkStraw(.62f, .4f, .09f), Skin(.95f, .55f, .34f), LightGreen(.3f, .62f, .1f), DarkGreen(.09f, .34f, .05f), Red(.62f, .015f, .03f), Gold(1.f, .6f, .08f), Dust(.8f, .68f, .5f), White(.95f, .95f, .92f), Fire(1.f, .45f, .08f);

	static float Soft(float A) { A = FMath::Clamp(A, 0.f, 1.f); return A * A * (3.f - 2.f * A); }
	static FVector2f FlatOf(const FVector& V) { return FVector2f(V.X, V.Y); }
	static float YawOf(const FVector2f& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
	static FVector FootOf(const ABuggyPawn& Car) { return Car.GetActorLocation() - Car.GetActorUpVector() * Car.Model().HullHeight; }
	/** Along the ground, whichever way the car is tilted. */
	static FVector2f NoseOf(const ABuggyPawn& Car) { return FlatOf(Car.GetActorForwardVector()).GetSafeNormal(); }
	static FVector Up(const FVector2f& D, float Z) { return FVector(D.X, D.Y, Z); }
	/** On the ground and not in the hands of somebody else. */
	static bool IsFree(const ACrowd& C, const FSurfer& S) { return !S.bDead && !C.InAir(S) && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Fly && C.Clock() >= S.FlatUntil; }
	static FSurfer* Find(ACrowd& C, int32 Id) { return C.Find(Id); }
	// Whether his model can show him tied into a hay bale. That needs the clip Surfer_Baled, and docs/new-car-code/baled-and-afloat.patch.
#if WB_NEW_CARS > 1
	static bool Tie(const ACrowd& C, FSurfer& S) { if (!C.Has(S, ESurferClip::Baled)) return false; S.HoldClip = ESurferClip::Baled; return true; }
	static bool Untie(FSurfer& S) { if (S.HoldClip != ESurferClip::Baled) return false; S.HoldClip = ESurferClip::Dragged; S.Tilt = 0.f; return true; }
#else
	static bool Tie(const ACrowd&, FSurfer&) { return false; }
	static bool Untie(FSurfer&) { return false; }
#endif
	/** Hits him so that he flies this way, whether it beats him or not. */
	static void Strike(ACrowd& C, FSurfer& S, float Damage, const FVector& Way)
	{
		S.Kick = Way;
		C.Hurt(S, Damage, ByTrick);
		S.Kick = FVector::ZeroVector;
		if (!S.bDead && !S.Info->bBoss) C.KnockDown(S, Way);
	}
}

float FNewCarTrick::Hits(const FSurfer& S) const { return S.MaxHealth * Num(S.Info->bBoss ? TEXT("TrickBossShare") : TEXT("TrickHealthShare")) * FCarTrick::PowerScale; }
bool FNewCarTrick::Once(const ARoundGame& Round, FSurfer& S) { if (S.TrickUse == Round.Trick.Used) return false; S.TrickUse = Round.Trick.Used; return true; }

// ---------------------------------------------------------------- the lawnmower: Fresh Cut. In at the front, out at the side, tied up

class FFreshCut : public FNewCarTrick
{
public:
	FFreshCut() : FNewCarTrick("Lawnmower") {}

	virtual void Start(ARoundGame& Round) override { Round.Noise("MowerCut", Round.Car()->GetActorLocation()); LastStripe = FVector2f::ZeroVector; }

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		using namespace NewCarTricks;
		ABuggyPawn& Car = *Round.Car();
		ACrowd& C = *Round.Crowd();
		FNewCarMoves::Get().Deck = 1.f;
		const FVector At = Car.GetActorLocation(), Foot = FootOf(Car);
		const FVector2f Nose = NoseOf(Car), Right(-Nose.Y, Nose.X), Mouth = FlatOf(At) + Nose * Car.Model().Box.X * .6f;
		// ---- whoever is small enough and in front goes in
		const float Reach = Num(TEXT("TrickRadius")) * 100.f + Car.Model().Box.X;
		for (FSurfer* S : C.Gather(FlatOf(At) + Nose * Reach * .5f, Reach * .5f + 120.f))
		{
			const FVector2f D = S->Flat() - FlatOf(At);
			const float Ahead = D.X * Nose.X + D.Y * Nose.Y, Side = D.X * Right.X + D.Y * Right.Y;
			if (Ahead < 0.f || Ahead > Reach || FMath::Abs(Side) > 90.f + Ahead * .22f || FMath::Abs(S->Pos.Z - Foot.Z) > 250. || !IsFree(C, *S) || !Fits(*S) || S->TrickUse == Round.Trick.Used) continue;
			Suck(Round, *S);
		}
		// ---- the cut stripe
		const FVector2f Here = FlatOf(Foot);
		if (Car.GetState().GroundedWheels >= 2 && Car.GetState().Ground != EBuggyGround::Water && FVector2f::Distance(Here, LastStripe) > 95.f)
		{
			LastStripe = Here;
			Stripes.Add({ FTransform(Car.GetActorQuat(), Foot), C.Clock() + FNewCars::StripeStays });
			if (Stripes.Num() > 400) Stripes.RemoveAt(0);
		}
		if (FMath::FRand() < Dt * 24.f) Round.Fx()->Burst(FVector(Mouth.X, Mouth.Y, Foot.Z + 30.) + Up(Right * 100.f, 0.f), 3, .5f, LightGreen, DarkGreen);
	}

	virtual void Stop(ARoundGame& Round, bool bCut) override
	{
		FNewCarMoves::Get().Deck = 0.f;
		if (!bCut) return;
		// The round is over: everybody out, no bales.
		ACrowd& C = *Round.Crowd();
		for (const FIn& I : In) if (FSurfer* S = NewCarTricks::Find(C, I.Id)) Free(C, *S, FVector::ZeroVector);
		for (const FBale& B : Bales) if (FSurfer* S = NewCarTricks::Find(C, B.Id)) Free(C, *S, FVector::ZeroVector);
		In.Reset(); Bales.Reset();
		FNewCarMoves::Get().Flap = 0.f;
	}

	virtual bool Meets(ARoundGame& Round, FSurfer& S) override
	{
		using namespace NewCarTricks;
		ACrowd& C = *Round.Crowd();
		if (C.InAir(S)) return false;
		if (S.TrickUse == Round.Trick.Used) return true;
		if (Fits(S)) Suck(Round, S);
		else
		{
			// Too big for the chute: only a shave.
			S.TrickUse = Round.Trick.Used;
			C.Hurt(S, Hits(S), ByTrick);
			Round.Noise("MowerScrape", S.Pos);
			Round.Fx()->Burst(S.Pos + FVector(0, 0, 40), 6, .6f, LightGreen, Straw);
		}
		return true;
	}

	virtual void Always(ARoundGame& Round, float Dt) override
	{
		using namespace NewCarTricks;
		ABuggyPawn* Car = Round.Car();
		if (!Car) return;
		ACrowd& C = *Round.Crowd();
		const double Now = C.Clock();
		Stripes.RemoveAll([Now](const FStripe& S) { return S.Until < Now; });
		// ---- through the machine: a quarter of a second to get in, and then they wait for their turn at the chute
		const FVector Foot = FootOf(*Car);
		const FVector2f Nose = NoseOf(*Car);
		const FVector Under = Foot + Up(Nose * Car->Model().Box.X * .5f, 20.f);
		bool bWaiting = false;
		for (FIn& I : In)
		{
			FSurfer* S = Find(C, I.Id);
			if (!S || S->Mood != ESurferMood::Held) { I.Id = 0; continue; }
			I.T += Dt / .25f;
			S->HoldUntil = FMath::Max(S->HoldUntil, Now + .5);
			S->Pos = FMath::Lerp(I.From, Under, double(FMath::Min(I.T * I.T, 1.f)));
			S->Yaw = YawOf(Nose);
			if (I.T >= 1.f) { S->FlatUntil = Now + .1; bWaiting = true; } // nobody draws him now
		}
		In.RemoveAll([](const FIn& I) { return I.Id == 0; });
		ShotRest = FMath::Max(ShotRest - Dt, 0.f);
		FNewCarMoves::Get().Flap = bWaiting || ShotRest > 0.f || Round.Trick.IsOn() ? 1.f : 0.f;
		if (bWaiting && ShotRest <= 0.f)
		{
			const int32 i = In.IndexOfByPredicate([](const FIn& X) { return X.T >= 1.f; });
			const int32 Id = In[i].Id;
			In.RemoveAt(i);
			Shoot(Round, *Car, Id);
		}
		// ---- the bales
		for (FBale& B : Bales) Roll(Round, B, Dt);
		Bales.RemoveAll([](const FBale& B) { return B.bOver; });
	}

	virtual bool DropBale(ARoundGame& Round) override 
	{
		if (!Round.Car()) return false;
		Shoot(Round, *Round.Car(), 0);
		// Not a bale of the trick: it may hit whoever the trick or another bale has hit already, and it hits as hard as the table says.
		Bales.Last().Use = --Loose;
		Bales.Last().Share = Num(TEXT("HabitHealthShare"));
		return true;
	}

	virtual void Draw(ARoundGame& Round, FPropArt& Art, FPropArt& Painted) override
	{
		using namespace NewCarTricks;
		const double Now = Round.Crowd()->Clock();
		for (const FStripe& S : Stripes)
		{
			// Two lanes, one lighter than the other, 1.44 m together.
			const float Left = FMath::Clamp(float(S.Until - Now), 0.f, 1.f);
			for (const float Side : { -1.f, 1.f }) FNewCars::Shape(TEXT("Cube"), Side < 0.f ? LightGreen : DarkGreen, FTransform(S.At.GetRotation(), S.At.TransformPosition(FVector(0, Side * 36., 1.))), FVector(104, 72.f * Left, 2));
		}
		for (const FBale& B : Bales)
		{
			// The bale lies across its way and rolls. In the art its long side is Y.
			const FQuat Lies = FQuat(FRotator(0, YawOf(B.Way), 0)) * FQuat(FVector::RightVector, B.Turned);
			const FTransform T(Lies, B.At);
			if (Painted.Has("HayBale")) Painted.Put("HayBale", T);
			else
			{
				FNewCars::Shape(TEXT("Cylinder"), Straw, FTransform(Lies * FQuat(FVector::ForwardVector, PI * .5f), B.At), FVector(92, 92, 110));
				for (const float Y : { -28.f, 28.f }) FNewCars::Shape(TEXT("Cylinder"), DarkStraw, FTransform(Lies * FQuat(FVector::ForwardVector, PI * .5f), T.TransformPosition(FVector(0, Y, 0))), FVector(95, 95, 7));
			}
			if (!B.Id || B.bTied) continue;
			// Somebody is in there: a head on one side, two feet on the other.
			FNewCars::Shape(TEXT("Sphere"), Skin, FTransform(Lies, T.TransformPosition(FVector(0, 72, 0))), FVector(34));
			for (const float X : { -14.f, 14.f }) FNewCars::Shape(TEXT("Cylinder"), Skin, FTransform(Lies * FQuat(FVector::ForwardVector, PI * .5f), T.TransformPosition(FVector(X, -72, 0))), FVector(15, 15, 44));
		}
	}

private:
	/** On his way in. T goes to 1, and from there on he waits. */
	struct FIn { int32 Id = 0; FVector From = FVector::ZeroVector; float T = 0.f; };
	/** Id is who is inside, or 0 when he is already beaten. Share is how much of their health it costs, below 0 what the trick does. Tied is when his model shows him in there. */
	struct FBale { int32 Id = 0, Use = 0; float Share = -1.f; FVector At = FVector::ZeroVector; FVector2f Way = FVector2f(1, 0); float Speed = 0.f, Rise = 0.f, Turned = 0.f, Age = 0.f; bool bOver = false, bTied = false; };
	struct FStripe { FTransform At; double Until = 0; };
	static constexpr float Fat = 46.f; // half as thick as a bale is
	TArray<FIn> In;
	TArray<FBale> Bales;
	TArray<FStripe> Stripes;
	FVector2f LastStripe = FVector2f::ZeroVector;
	float ShotRest = 0.f;
	int32 Loose = -1;

	static bool Fits(const FSurfer& S) { return S.Info->Name == "SmallSurfer" || (FNewCars::bNormalOnesToo && S.Info->Name == "Surfer"); }
	static void Free(ACrowd& C, FSurfer& S, const FVector& Speed) { S.FlatUntil = 0; if (NewCarTricks::Untie(S)) S.Pos.Z -= Fat; C.LetGo(S, Speed); }

	void Suck(ARoundGame& Round, FSurfer& S)
	{
		if (!Round.Crowd()->Hold(S, 3.f, ESurferClip::Dragged, true)) return;
		S.TrickUse = Round.Trick.Used;
		FIn& I = In.AddDefaulted_GetRef();
		I.Id = S.Id; I.From = S.Pos;
		Round.Noise("MowerSuck", S.Pos);
	}

	void Shoot(ARoundGame& Round, const ABuggyPawn& Car, int32 Id)
	{
		using namespace NewCarTricks;
		ACrowd& C = *Round.Crowd();
		const FVector2f Nose = NoseOf(Car), Right(-Nose.Y, Nose.X);
		const FVector V = Car.GetState().Velocity;
		FBale& B = Bales.AddDefaulted_GetRef();
		// 1.6 m from the middle, or it would cut through the step. It keeps half of the mower's own speed.
		B.At = FootOf(Car) + Up(Right * 160.f + Nose * 12.f, Fat + 10.f);
		const FVector2f Speed = Right * FNewCars::BaleSpeed * 100.f + FlatOf(V) * .5f;
		B.Way = Speed.GetSafeNormal(); B.Speed = Speed.Size(); B.Rise = 160.f; B.Use = Round.Trick.Used;
		ShotRest = .12f;
		Round.Noise("MowerShoot", B.At);
		Round.Fx()->Burst(B.At, 8, .7f, Straw, LightGreen);
		FSurfer* S = Find(C, Id);
		if (!S) return;
		S->Kick = Up(Speed * .3f, 200.f);
		S->FlatUntil = 0;
		C.Hurt(*S, Hits(*S), ByTrick);
		S->Kick = FVector::ZeroVector;
		if (S->bDead) return;
		B.Id = Id;
		B.bTied = NewCarTricks::Tie(C, *S); // Unreal has a Tie of its own
	}

	void Roll(ARoundGame& Round, FBale& B, float Dt)
	{
		using namespace NewCarTricks;
		ACrowd& C = *Round.Crowd();
		const double Now = C.Clock();
		B.Age += Dt;
		B.Speed = FMath::Max(B.Speed - 420.f * Dt, 0.f);
		B.Rise -= 1400.f * Dt;
		const FVector Next = B.At + Up(B.Way * B.Speed * Dt, B.Rise * Dt);
		const float Floor = C.Ground(FlatOf(Next), B.At.Z) + Fat;
		// A step it can't roll up is a wall. Everything lower it hops over.
		const bool bWall = Floor > Next.Z + 90.f && B.Age > .1f;
		if (!bWall) B.At = Next;
		if (B.At.Z <= Floor) { B.At.Z = Floor; B.Rise = B.Rise < -420.f ? -B.Rise * .35f : 0.f; }
		B.Turned = FMath::Fmod(B.Turned + B.Speed * Dt / Fat, 2.f * PI);

		// ---- compost: rolled into a tower, and the tower likes it
		ATowerActor* Hit = nullptr;
		const float Near = Num(TEXT("TowerBonusRadius")) * 100.f;
		for (ATowerActor* T : Round.AllTowers()) if (FVector::Dist2D(T->GetActorLocation(), B.At) < Near && FMath::Abs(T->GetActorLocation().Z - B.At.Z) < 500.) Hit = T;
		if (Hit)
		{
			if (!Hit->IsKnockedOut() && Hit->Health < Hit->MaxHealth)
			{
				Hit->Health = FMath::Min(Hit->Health + Hit->MaxHealth * Num(TEXT("TowerBonusValue")), Hit->MaxHealth);
				Round.Fx()->Ring(Hit->GetActorLocation(), 480.f, LightGreen, .5f);
				Round.Noise("MowerCompost", B.At);
			}
			Break(Round, B);
			return;
		}
		// ---- and whoever stands in its way
		if (B.Speed > 250.f)
			for (FSurfer* S : C.Gather(FlatOf(B.At), 150.f))
			{
				if (S->Id == B.Id || S->TrickUse == B.Use || !IsFree(C, *S) || FMath::Abs(S->Pos.Z - B.At.Z) > 200.) continue;
				S->TrickUse = B.Use;
				Strike(C, *S, B.Share < 0.f || S->Info->bBoss ? Hits(*S) : S->MaxHealth * B.Share, Up(B.Way * B.Speed * .55f, 480.f));
				Round.Noise("MowerBowl", B.At);
				B.Speed *= S->Info->bBoss ? .2f : .94f;
			}
		if (FSurfer* S = Find(C, B.Id))
		{
			if (S->Mood != ESurferMood::Held) { Untie(*S); B.Id = 0; } // somebody else took him out
			else
			{
				// Tied in, he turns with the bale: both have the middle of it as their origin. Without that clip nobody sees him.
				S->Pos = B.At - FVector(0, 0, B.bTied ? 0.f : Fat);
				S->Yaw = YawOf(B.Way) + 90.f; S->HoldUntil = FMath::Max(S->HoldUntil, Now + .5);
				if (B.bTied) S->Tilt = FMath::RadiansToDegrees(B.Turned); else S->FlatUntil = Now + .1;
			}
		}
		else
		{
			if (B.bTied) if (FSurfer* Gone = C.Find(B.Id, true)) Untie(*Gone);
			B.Id = 0;
		}
		if (bWall || B.Speed < 60.f || B.Age > 5.f) Break(Round, B);
	}

	void Break(ARoundGame& Round, FBale& B)
	{
		using namespace NewCarTricks;
		B.bOver = true;
		Round.Fx()->Burst(B.At, 22, 1.f, Straw, DarkStraw);
		Round.Noise("MowerBreak", B.At);
		if (FSurfer* S = Find(*Round.Crowd(), B.Id)) Free(*Round.Crowd(), *S, Up(B.Way * 180.f, 380.f));
	}
};

// ---------------------------------------------------------------- the bumper car: Ding Ding. One more ride, and every bump makes it faster

class FDingDing : public FNewCarTrick
{
public:
	FDingDing() : FNewCarTrick("BumperCar") {}

	virtual void Start(ARoundGame& Round) override
	{
		Bumps = 0;
		FNewCarMoves& Looks = FNewCarMoves::Get();
		Looks.Ding = 0.f; Looks.DingLong = Whole;
		Round.Noise("BumperBell", Round.Car()->GetActorLocation());
	}

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		ABuggyPawn& Car = *Round.Car();
		Car.SetPace(1.f + Faster());
		// Bosses aren't in the way like the others, so they are asked here.
		const FVector At = Car.GetActorLocation();
		for (FSurfer& S : Round.Crowd()->Surfers)
			if (S.Info->bBoss && !S.bDead && FVector2f::Distance(S.Flat(), NewCarTricks::FlatOf(At)) < 520.f && FMath::Abs(S.Pos.Z - At.Z) < 500. && Once(Round, S)) { More(Round, Car, S.Flat()); Round.Crowd()->Hurt(S, Hits(S) * (1.f + Faster()), NewCarTricks::ByTrick); break; }
		if (Bumps > 0 && FMath::FRand() < Dt * 6.f * Bumps) Round.Fx()->Puff(Car.OnDrawn(FVector(-150, 0, -30)), 45.f, NewCarTricks::Gold, .35f, .6f, 1.2f);
	}

	virtual void Stop(ARoundGame& Round, bool bCut) override
	{
		FNewCarMoves::Get().Ding = -1.f;
		if (!Round.Car()) return;
		Round.Car()->SetPace(1.f);
		if (!bCut) Round.Noise("BumperEnds", Round.Car()->GetActorLocation());
	}

	virtual bool Meets(ARoundGame& Round, FSurfer& S) override
	{
		using namespace NewCarTricks;
		ACrowd& C = *Round.Crowd();
		if (C.InAir(S)) return false;
		if (!Once(Round, S)) return true;
		ABuggyPawn& Car = *Round.Car();
		More(Round, Car, S.Flat());
		const FVector2f Out = (S.Flat() - FlatOf(Car.GetActorLocation())).GetSafeNormal();
		const float Harder = 1.f + Faster();
		S.Vel = Car.GetState().Velocity * .5;
		Strike(C, S, Hits(S) * Harder, Up(Out * 620.f * Harder + FlatOf(Car.GetState().Velocity) * .5f, 520.f));
		return true;
	}

	virtual void Bumped(ABuggyPawn& Car) override { ++Bumps; }

private:
	int32 Bumps = 0;
	/** Up to five bumps count. */
	float Faster() const { return Num(TEXT("TrickValue")) * FMath::Min(Bumps, 5); }
	void More(ARoundGame& Round, ABuggyPawn& Car, const FVector2f& From)
	{
		++Bumps;
		const FVector L = FRotator(0, Car.GetActorRotation().Yaw, 0).UnrotateVector(NewCarTricks::Up(From - NewCarTricks::FlatOf(Car.GetActorLocation()), 0.f));
		FNewCars::Bounced(Car, FVector2f(L.X, L.Y), 8.f);
		// The bell climbs with every bump.
		Round.Noise("BumperDing", Car.GetActorLocation(), 1.f, 1.f + .11f * FMath::Min(Bumps - 1, 7));
	}
};

// ---------------------------------------------------------------- the swan: Ugly Takeoff. It isn't flying, it's falling with style

class FUglyTakeoff : public FNewCarTrick
{
public:
	FUglyTakeoff() : FNewCarTrick("SwanBoat") {}

	virtual void Start(ARoundGame& Round) override
	{
		bFlew = true; Slides = Falls = 0.f; NextFlap = 0.f; Lower = 0.f;
		const FVector At = Round.Car()->GetActorLocation();
		Round.Noise("SwanTakeoff", At);
		for (int32 i = 0; i < 10; ++i) Round.Fx()->Puff(At + FMath::VRand() * 150., FMath::FRandRange(20.f, 45.f), NewCarTricks::White, 1.f, .9f, .2f, FMath::VRand() * 260. + FVector(0, 0, 200));
	}

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		using namespace NewCarTricks;
		ABuggyPawn& Car = *Round.Car();
		ACrowd& C = *Round.Crowd();
		FNewCarMoves::Get().Wings = 1.f;
		const FVector At = Car.GetActorLocation();
		// The flight holds its height softly: on a road that drops away it stays behind by what the road drops in 0.64 s (BuggySim.cpp, 3.2 / 5).
		// At flying speed down the coast's hill that was 3 m more, so it aims that much lower. That can be below the road: it never gets there, as long as the road keeps dropping,
		// and where the hill ends the 6 m it looks ahead bring the aim back up in time.
		const FVector2f Going = FlatOf(Car.GetState().Velocity);
		const float High = FNewCars::FlyHigh * 100.f, Fast = Going.Size();
		const float Drops = Fast > 300.f ? FMath::Min((C.Ground(FlatOf(At) + Going / Fast * 600.f, float(At.Z)) - C.Ground(FlatOf(At), float(At.Z))) / 600.f * Fast, 0.f) : 0.f;
		Lower = FMath::FInterpTo(Lower, FMath::Max(Drops, -1500.f) * .64f * FNewCars::FlyDownhill, Dt, 5.f);
		// The round sets this every step, before the tricks. So it falls by itself as soon as the trick is over.
		Car.SetAir(1.f, true, High + Lower + Car.Model().HullHeight);
		const FVector2f Nose = NoseOf(Car), Right(-Nose.Y, Nose.X);
		const float Reach = Num(TEXT("TrickRadius")) * 100.f;
		for (FSurfer* S : C.Gather(FlatOf(At), Reach))
		{
			if (S->Info->bBoss ? S->TrickUse == Round.Trick.Used : !IsFree(C, *S) || S->TrickUse == Round.Trick.Used) continue;
			if (At.Z - S->Pos.Z > 1200. || S->Pos.Z - At.Z > 300.) continue;
			S->TrickUse = Round.Trick.Used;
			const FVector2f D = S->Flat() - FlatOf(At);
			const float Side = D.X * Right.X + D.Y * Right.Y >= 0.f ? 1.f : -1.f, Close = 1.f - .5f * D.Size() / FMath::Max(Reach, 1.f);
			Strike(C, *S, Hits(*S), Up(Right * Side * 900.f * Close + Nose * 160.f, 470.f * Close));
		}
		if ((NextFlap -= Dt) > 0.f) return;
		NextFlap = .6f; // as fast as the wings beat
		Round.Noise("SwanFlap", At);
		for (const float Side : { -1.f, 1.f }) for (int32 i = 0; i < 3; ++i) Round.Fx()->Puff(At + Up(Right * Side * 170.f, -120.f), FMath::FRandRange(60.f, 110.f), Dust, .5f, .35f, .1f, Up(Right * Side * FMath::FRandRange(600.f, 1100.f), -120.f));
	}

	virtual void Stop(ARoundGame& Round, bool bCut) override
	{
		FNewCarMoves::Get().Wings = 0.f;
		if (Round.Car()) Round.Car()->SetAir(1.f, false);
		if (bCut) { bFlew = false; Slides = 0.f; if (Round.Car()) Round.Car()->SetStunt(0.f, 0.f); }
	}

	virtual void Landed(ARoundGame& Round) override
	{
		if (!bFlew || Round.Trick.IsOn()) return;
		// On its bum, and ten metres on.
		bFlew = false;
		const FVector At = Round.Car()->GetActorLocation();
		Slides = FMath::Clamp(10.f / FMath::Max(float(Round.Car()->GetState().Velocity.Size2D()) / 100.f, 8.f), .3f, 1.2f);
		Round.Car()->Shake(.45f);
		Round.Noise("SwanLands", At);
		Round.Fx()->Foam(At - FVector(0, 0, 60), .8f);
	}

	virtual bool Meets(ARoundGame& Round, FSurfer& S) override { return true; } // they are under it

	virtual void Always(ARoundGame& Round, float Dt) override
	{
		// It never got off the ground, or something caught it. Then the next jump is only a jump.
		if (bFlew && !Round.Trick.IsOn() && (Falls += Dt) > 3.f) bFlew = false;
		if (Slides <= 0.f || !Round.Car()) return;
		Slides -= Dt;
		ABuggyPawn& Car = *Round.Car();
		Car.SetStunt(Slides > 0.f ? 13.f : 0.f, 0.f);
		if (Car.GetState().GroundedWheels > 0 && FMath::FRand() < Dt * 40.f) Round.Fx()->Puff(NewCarTricks::FootOf(Car) - Car.GetActorForwardVector() * 190. + FVector(0, 0, 20), 60.f, NewCarTricks::Dust, .6f, .5f, .1f, FMath::VRand() * 120. + FVector(0, 0, 120));
	}

private:
	bool bFlew = false;
	/** Seconds left on its bum, seconds since the wings gave up, and seconds until they beat again. */
	float Slides = 0.f, Falls = 0.f, NextFlap = 0.f;
	/** How many cm lower it aims right now, because the road drops away. Never above 0. */
	float Lower = 0.f;
};

// ---------------------------------------------------------------- the dragster: Parasol Brake. Stops, turns, and leaves the way it came

class FParasolBrake : public FNewCarTrick
{
public:
	FParasolBrake() : FNewCarTrick("Dragster") {}

	virtual float Long(float Seconds) const override { return FNewCars::ParasolStop + Seconds; }

	virtual void Start(ARoundGame& Round) override
	{
		const ABuggyPawn& Car = *Round.Car();
		const FVector V = Car.GetState().Velocity;
		// Back the way it came. That's where it was going, not where the nose points in a slide.
		const FVector2f Nose = NewCarTricks::NoseOf(Car);
		Was = V.Size2D() > 300. && Car.GetState().ForwardSpeed > 0.f ? NewCarTricks::FlatOf(V).GetSafeNormal() : Nose;
		Turn = FMath::FindDeltaAngleDegrees(NewCarTricks::YawOf(Nose), NewCarTricks::YawOf(-Was));
		bTurned = false;
		FNewCarMoves::Get().Umbrella = 1.f; FNewCarMoves::Get().bInsideOut = false;
		Round.Noise("ParasolOpens", Car.GetActorLocation());
	}

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		using namespace NewCarTricks;
		ABuggyPawn& Car = *Round.Car();
		if (bTurned)
		{
			// The umbrella holds until just after the blast, and closes on the way out.
			FNewCarMoves::Get().bInsideOut = Since < FNewCars::ParasolStop + .1f;
			Car.SetPace(FMath::Max(Car.Tuning().BoostTopSpeed / FMath::Max(Car.Tuning().TopSpeed * Car.GetState().GroundPace, 1.f), 1.f));
			return;
		}
		const float Stops = FMath::Max(FNewCars::ParasolStop, .1f), A = Since / Stops;
		FNewCarMoves::Get().bInsideOut = A > .75f;
		if (A < 1.f || Car.GetState().GroundedWheels < 2)
		{
			// Down to walking pace in that time, however fast it was. Only what you see turns: the car itself would tip over.
			if (Car.GetState().GroundedWheels > 0) Car.Bump(FMath::Exp(-4.6f / Stops * Dt), 0.f);
			Car.SetStunt(0.f, Turn * Soft((A - .15f) / .85f));
			if (FMath::FRand() < Dt * 60.f) Round.Fx()->Puff(FootOf(Car) + FMath::VRand() * 120. * FVector(1, 1, 0) + FVector(0, 0, 15), 60.f, Dust, .6f, .5f, .1f, Up(Was * 260.f, 90.f));
			return;
		}
		// ---- and gone. The picture has turned all the way, so the real car can take its place
		bTurned = true;
		const FVector At = Car.GetActorLocation(), Foot = FootOf(Car);
		Car.SetStunt(0.f, 0.f);
		Car.PlaceAt(At, Up(-Was, 0.f), Car.Tuning().BoostTopSpeed, false);
		FNewCarMoves::Get().Umbrella = 0.f;
		const float Reach = Num(TEXT("TrickRadius")) * 100.f;
		for (FSurfer* S : Round.Crowd()->Gather(FlatOf(At), Reach + 250.f))
		{
			const FVector2f D = S->Flat() - FlatOf(At);
			// Everybody on the side it leaves. The ones right beside the car count as well.
			if ((!S->Info->bBoss && !IsFree(*Round.Crowd(), *S)) || D.Size() > Reach + (S->Info->bBoss ? 250.f : 0.f) || D.X * Was.X + D.Y * Was.Y < -80.f || FMath::Abs(S->Pos.Z - At.Z) > 500. || !Once(Round, *S)) continue;
			Strike(*Round.Crowd(), *S, Hits(*S), Up(Was * 780.f + D.GetSafeNormal() * 260.f, 500.f));
		}
		const float Yaw = YawOf(Was);
		for (int32 i = 0; i < 34; ++i)
		{
			const float Off = FMath::DegreesToRadians(Yaw + FMath::FRandRange(-55.f, 55.f)), Fast = FMath::FRandRange(.5f, 1.f) * Reach * 1.9f;
			Round.Fx()->Puff(Foot + FVector(0, 0, FMath::FRandRange(40.f, 130.f)), FMath::FRandRange(60.f, 150.f), i % 3 ? Dust : Fire, .55f, .6f, i % 3 ? .1f : 1.6f, FVector(FMath::Cos(Off) * Fast, FMath::Sin(Off) * Fast, FMath::FRandRange(20.f, 200.f)));
		}
		Car.Shake(.8f);
		Round.Noise("ParasolBlast", At);
	}

	virtual void Stop(ARoundGame& Round, bool bCut) override
	{
		FNewCarMoves::Get().Umbrella = 0.f; FNewCarMoves::Get().bInsideOut = false;
		if (!Round.Car()) return;
		Round.Car()->SetPace(1.f);
		Round.Car()->SetStunt(0.f, 0.f);
	}

	/** Nobody gets rammed by a car that stands still. */
	virtual bool Meets(ARoundGame& Round, FSurfer& S) override { return !bTurned; }

private:
	FVector2f Was = FVector2f(1, 0);
	float Turn = 180.f;
	bool bTurned = false;
};

// ---------------------------------------------------------------- the limo: Red Carpet. Everybody waves, and then the carpet leaves with all of them in it

class FRedCarpet : public FNewCarTrick
{
public:
	FRedCarpet() : FNewCarTrick("StretchLimo") {}

	virtual bool CanStart(ARoundGame& Round) override { Lay(Round, Points); const bool bFits = Points.Num() > 7; if (!bFits) Points.Reset(); return bFits; }

	virtual void Start(ARoundGame& Round) override
	{
		if (Points.Num() < 2) Lay(Round, Points);
		Inside.Reset(); Tail = 0.f;
		Round.Noise("CarpetOut", Round.Car()->GetActorLocation());
	}

	virtual void Advance(ARoundGame& Round, float Dt) override
	{
		using namespace NewCarTricks;
		if (Points.Num() < 2) return;
		ACrowd& C = *Round.Crowd();
		const double Now = C.Clock();
		const float Long1 = float(Points.Num() - 1), Rolls = FMath::Min(.9f, Whole * .3f), Head = Long1 * Soft(Since / FMath::Min(.6f, Whole * .25f));
		const float Before = Tail;
		Tail = Long1 * FMath::Square(FMath::Clamp((Since - (Whole - Rolls)) / Rolls, 0.f, 1.f));
		if (Before <= 0.f && Tail > 0.f) Round.Noise("CarpetRolls", Points[0]);
		FNewCarMoves::Get().Roll = 1.f - Head / Long1;

		// ---- the limo is faster on its own carpet
		ABuggyPawn& Car = *Round.Car();
		float Along = 0.f, Side = 0.f;
		Place(FlatOf(Car.GetActorLocation()), Along, Side);
		Car.SetPace(Along > -6.f && Along < Head + 2.f && FMath::Abs(Side) < Half + 150.f && Car.GetState().GroundedWheels > 0 ? 1.f + Num(TEXT("TrickValue")) : 1.f);

		// ---- everybody on it stops and waves, until the roll comes
		const FVector2f Mid = FlatOf((Points[0] + Points.Last()) * .5);
		for (FSurfer* S : C.Gather(Mid, Long1 * 50.f + 300.f))
		{
			Place(S->Flat(), Along, Side);
			if (Along < Tail - .5f || Along > Head || FMath::Abs(Side) > Half + 30.f || FMath::Abs(S->Pos.Z - Height(Along)) > 200.f) continue;
			if (S->Info->bBoss) { if (Once(Round, *S)) C.Hurt(*S, Hits(*S), ByTrick); continue; }
			if (!IsFree(C, *S)) continue;
			if (Tail > 0.f && Along < Tail + .8f)
			{
				if (C.Hold(*S, Whole - Since + 1.f, ESurferClip::Juggled, true)) { S->TrickUse = Round.Trick.Used; Inside.Add(S->Id); Round.Noise("CarpetGrabs", S->Pos); }
				continue;
			}
			C.Stop(*S, .35f, false, INDEX_NONE, true);
			S->StopClip = ESurferClip::DancePoint;
			if (!Waved.Contains(S->Id)) { Waved.Add(S->Id); if (FMath::FRand() < .3f) Round.Fx()->Star(S->Pos + FVector(0, 0, 210), 0.f, .5f, false); }
		}
		const FVector At = Spot(Tail);
		for (const int32 Id : Inside) if (FSurfer* S = Find(C, Id); S && S->Mood == ESurferMood::Held) { S->Pos = At; S->HoldUntil = FMath::Max(S->HoldUntil, Now + .5); S->FlatUntil = Now + .1; }
		// Somebody takes pictures.
		if (Tail <= 0.f && FMath::FRand() < Dt * 7.f) Round.Fx()->Puff(Spot(FMath::FRand() * Head) + FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), 170.), 60.f, White, .12f, 1.f, 8.f);
	}

	virtual void Stop(ARoundGame& Round, bool bCut) override
	{
		using namespace NewCarTricks;
		FNewCarMoves::Get().Roll = 1.f;
		if (Round.Car()) Round.Car()->SetPace(1.f);
		ACrowd& C = *Round.Crowd();
		if (Points.Num() > 1)
		{
			const FVector End = Points.Last();
			const FVector2f Way = FlatOf(End - Points[Points.Num() - 2]).GetSafeNormal();
			if (!bCut && Inside.Num()) { Round.Noise("CarpetDumps", End); Round.Fx()->Burst(End + FVector(0, 0, 80), 20, 1.f, Red, Gold); }
			for (const int32 Id : Inside)
			{
				FSurfer* S = Find(C, Id);
				if (!S || S->Mood != ESurferMood::Held) continue;
				S->FlatUntil = 0;
				const float Off = FMath::DegreesToRadians(YawOf(Way) + Round.Luck().FRandRange(-50.f, 50.f)), Fast = Round.Luck().FRandRange(350.f, 800.f);
				const FVector Out = bCut ? FVector::ZeroVector : FVector(FMath::Cos(Off) * Fast, FMath::Sin(Off) * Fast, Round.Luck().FRandRange(480.f, 720.f));
				if (!bCut) { S->Kick = Out; C.Hurt(*S, Hits(*S), ByTrick); S->Kick = FVector::ZeroVector; }
				if (!S->bDead) C.LetGo(*S, Out);
			}
		}
		Inside.Reset(); Waved.Reset(); Points.Reset(); Tail = 0.f;
	}

	virtual void Draw(ARoundGame& Round, FPropArt& Art, FPropArt& Painted) override
	{
		using namespace NewCarTricks;
		if (Points.Num() < 2) return;
		const float Long1 = float(Points.Num() - 1), Head = Long1 * Soft(Since / FMath::Min(.6f, Whole * .25f));
		for (int32 i = 0; i + 1 < Points.Num(); ++i)
		{
			// Each piece is one metre and follows the ground, so it bends over bumps.
			const float A = FMath::Max(float(i), Tail), B = FMath::Min(float(i + 1), Head);
			if (B - A < .02f) continue;
			const FVector P = Spot(A), Q = Spot(B);
			const FTransform At((Q - P).Rotation(), (P + Q) * .5 + FVector(0, 0, 3));
			const float Far = float((Q - P).Size());
			FNewCars::Shape(TEXT("Cube"), Red, At, FVector(Far + 4.f, Half * 2.f, 4));
			for (const float Side : { -1.f, 1.f }) FNewCars::Shape(TEXT("Cube"), Gold, FTransform(At.GetRotation(), At.TransformPosition(FVector(0, Side * (Half - 12.f), 1.))), FVector(Far + 4.f, 10, 4), .15f);
		}
		const FQuat Across = FQuat(FRotator(0, YawOf(FlatOf(Points.Last() - Points[0])), 0)) * FQuat(FVector::ForwardVector, PI * .5f);
		const auto Rolled = [&](float Along, float Thick) { FNewCars::Shape(TEXT("Cylinder"), Red, FTransform(Across, Spot(Along) + FVector(0, 0, Thick * .5f)), FVector(Thick, Thick, Half * 2.f)); };
		if (Head < Long1) Rolled(Head, FMath::Lerp(70.f, 20.f, Head / Long1));
		if (Tail <= 0.f) return;
		const float Thick = FMath::Lerp(40.f, 130.f, Tail / Long1);
		if (Art.Has("CarpetBurrito"))
		{
			// The art's burrito is 1.04 m thick, with feet, a waving hand and somebody who still films. It rolls towards the end of the carpet.
			const FQuat Rolling = FPropArt::Facing(YawOf(FlatOf(Points.Last() - Points[0]))) * FQuat(FVector::ForwardVector, -Tail * 100.f / 52.f);
			Art.Put("CarpetBurrito", FTransform(Rolling, Spot(Tail) + FVector(0, 0, Thick * .5f), FVector(1., Thick / 104., Thick / 104.)));
			return;
		}
		Rolled(Tail, Thick);
		// Feet, on both ends.
		for (int32 i = 0; i < FMath::Min(Inside.Num() * 2, 12); ++i)
		{
			const float A = i * 2.4f + Tail * 3.f, R = Thick * .28f;
			const FVector Off = Across.RotateVector(FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, (i % 2 ? 1.f : -1.f) * (Half + 18.f)));
			FNewCars::Shape(TEXT("Cylinder"), Skin, FTransform(Across, Spot(Tail) + FVector(0, 0, Thick * .5f) + Off), FVector(15, 15, 44));
		}
	}

private:
	static constexpr float Half = 150.f; // of its width, in cm
	/** The middle of the carpet, one point for each metre. */
	TArray<FVector> Points;
	TArray<int32> Inside;
	TSet<int32> Waved;
	/** How far the roll from behind has come, in metres. */
	float Tail = 0.f;

	/** Straight ahead from the bumper, up and down with the ground, until a wall, a cliff or the water. */
	void Lay(ARoundGame& Round, TArray<FVector>& Into) const
	{
		using namespace NewCarTricks;
		Into.Reset();
		const ABuggyPawn* Car = Round.Car();
		if (!Car) return;
		const FVector2f Nose = NoseOf(*Car), From = FlatOf(Car->GetActorLocation()) + Nose * (Car->Model().Box.X * Car->GetSize() + 20.f);
		const int32 Most = FMath::Clamp(FMath::RoundToInt(Num(TEXT("TrickRadius"))), 2, 80);
		const double Sea = ADriveMap::WaterAt(Round.GetWorld());
		float Z = FootOf(*Car).Z;
		for (int32 i = 0; i <= Most; ++i)
		{
			const FVector2f P = From + Nose * (i * 100.f);
			const float Next = Round.Crowd()->Ground(P, Z);
			if (FMath::Abs(Next - Z) > 90.f || Next < Sea - 20.) break;
			Z = Next;
			Into.Add(FVector(P.X, P.Y, Z));
		}
	}
	FVector Spot(float Along) const
	{
		const int32 i = FMath::Clamp(FMath::FloorToInt(Along), 0, Points.Num() - 2);
		return FMath::Lerp(Points[i], Points[i + 1], double(FMath::Clamp(Along - i, 0.f, 1.f)));
	}
	float Height(float Along) const { return float(Spot(Along).Z); }
	/** Metres along the carpet, and centimetres to its right. */
	void Place(const FVector2f& P, float& Along, float& Side) const
	{
		const FVector2f A = NewCarTricks::FlatOf(Points[0]), Way = (NewCarTricks::FlatOf(Points.Last()) - A).GetSafeNormal(), D = P - A;
		Along = (D.X * Way.X + D.Y * Way.Y) / 100.f; Side = D.Y * Way.X - D.X * Way.Y;
	}
};

// ----------------------------------------------------------------

const TCHAR* FNewCarTrick::TitleOf(FName Kind)
{
	return Kind == "FreshCut" ? TEXT("Fresh cut") : Kind == "DingDing" ? TEXT("Ding ding") : Kind == "UglyTakeoff" ? TEXT("Ugly takeoff") : Kind == "ParasolBrake" ? TEXT("Parasol brake") : Kind == "RedCarpet" ? TEXT("Red carpet") : FHomeCars::TitleOf(Kind);
}

TSharedPtr<FNewCarTrick> FNewCarTrick::Make(FName Kind)
{
	if (Kind == "FreshCut") return MakeShared<FFreshCut>();
	if (Kind == "DingDing") return MakeShared<FDingDing>();
	if (Kind == "UglyTakeoff") return MakeShared<FUglyTakeoff>();
	if (Kind == "ParasolBrake") return MakeShared<FParasolBrake>();
	if (Kind == "RedCarpet") return MakeShared<FRedCarpet>();
	return FHomeCars::MakeTrick(Kind);
}
#endif
