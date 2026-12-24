// The two merged towers with Max Volume in them: Go With the Flow and Good Coach, Bad Coach. What all merged towers share is in MergedTowers.cpp.
#include "BuggyPawn.h"
#include "FxField.h"
#include "KickerAct.h"
#include "MaxAct.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor Foam(0.86f, 0.96f, 1.f), Sea(0.03f, 0.42f, 0.52f), Lime(0.45f, 0.75f, 0.05f), Powder(0.32f, 0.58f, 0.86f), Gold(1.f, 0.62f, 0.09f);

	/** The models face +Y. */
	FQuat Facing(float Yaw) { return FQuat(FRotator(0, Yaw - 90.f, 0)); }
	FVector2f Level(const FVector& P) { return FVector2f(P.X, P.Y); }
	float YawOf(const FVector& Way) { return FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)); }
}

// ---------------------------------------------------------------- Go With the Flow

/** A wellness retreat. A calm whirlpool opens in the thickest crowd, they sit down in rubber rings, close their eyes, and go down the plughole one after the other. */
class FFlowAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

	virtual void TryHere(const FVector& At) override { if (bArt && !T.IsKnockedOut()) Open(At); }

protected:
	virtual void Started(const TArray<FSurfer*>& Them) override
	{
		if (!Cluster(Flat(), Merge.Radius * T.Reach, Wide(), 8, Next)) Next = OnGround(Level(T.GetActorLocation() + T.GetActorRightVector() * 2600.), T.GetActorLocation().Z + 200.f);
		Lure(Next, Merge.HitSecond, 5.f);
	}

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		if (bArt) Open(Next);
		// The rings are for the ones in the whirlpool. Everybody else just stands there and relaxes.
		FMergedAct::Blow(Them.FilterByPredicate([this](const FSurfer* S) { return !Guests.ContainsByPredicate([S](const FGuest& G) { return G.Id == S->Id; }); }));
	}

	virtual void Always(float Dt) override
	{
		const double Now = C->Clock();
		const ABuggyPawn* Car = R.Car();
		const float Fast = Car ? Car->GetState().Velocity.Size2D() : 0.f, Length = FMergedArt::Seconds(Merge.Name, "Faster");

		// ---- you drift around it, and everything goes twice as fast
		bStirred = bOpen && Car && Car->GetState().bDrifting && FVector::Dist2D(Car->GetActorLocation(), Middle.GetLocation()) < Wide() + 1000.f;
		Pace = FMath::FInterpTo(Pace, bStirred ? 2.f : 1.f, Dt, 5.f);
		if (bStirred && Length > 0.f && Play.Clip != "Faster" && (AttackAt < 0.f || AttackAt > Merge.HitSecond + 0.5f)) { PlayClip("Faster"); Say(TEXT("Faster"), Where("GU_Lid")); }
		if (bGoesRound && !bStirred && Length > 0.f) Play.Time = FMath::Fmod(Play.Time, Length); // this round to its end, and no more
		bGoesRound = bStirred && Play.Clip == "Faster";

		// ---- SHHH!
		const bool bHurt = T.Health < HadHealth - 0.01f, bLoud = Car && Fast > 2200.f && Near(T.GetActorLocation(), 2500.f);
		HadHealth = T.Health;
		if ((bHurt || bLoud) && Play.Clip == "Idle" && T.Every("shush", 12.f)) { PlayClip("Shush"); Say(TEXT("Shush"), Where("MV_Head")); }

		if (bOpen) Drift(Dt);
		if (bOpen && Guests.IsEmpty() && Now >= Until) { bOpen = false; bSaysGone = true; Water.Start("PoolClose"); }
		if (bSaysGone && (Play.Clip == "Idle" || Play.Clip == "Faster")) { bSaysGone = false; PlayClip("Gone"); Say(TEXT("Gone"), Where("GU_Lid")); }
	}

	virtual bool HasActiveShow() const override { return !Water.Clip.IsNone() || Guests.Num() > 0; }

	virtual void Show(float Dt) override
	{
		if (Water.Clip.IsNone()) return;
		Water.Rate = Water.Clip == "PoolDrift" ? Pace : 1.f;
		Water.Advance(Dt);
		if (Water.Clip == "PoolOpen" && Water.Time >= FMergedArt::Seconds("FlowPool", "PoolOpen")) Water.Start("PoolDrift");
		if (Water.Clip == "PoolClose" && Water.Time >= FMergedArt::Seconds("FlowPool", "PoolClose")) { Water = FMergedPlay(); return; }
		Art.Put("FlowPool", Middle, Water, &WaterMemo);
		if (Water.Clip != "PoolClose") Hum("whirlpool_loop", Middle.GetLocation(), bStirred ? 0.8f : 0.45f);
		if (bStirred && FMath::FRand() < Dt * 40.f)
		{
			const float Way = FMath::FRand() * 2.f * PI;
			const FVector D(FMath::Cos(Way), FMath::Sin(Way), 0);
			R.Fx()->Puff(Middle.TransformPosition(D * 950. + FVector(0, 0, 80)), FMath::FRandRange(24.f, 60.f), FMath::FRand() < 0.6f ? Foam : Sea, 0.6f, 0.75f, 0.1f, FVector(-D.Y * 380., D.X * 380., 160.));
		}
		if (!FMerged::bRings) return;
		for (FGuest& G : Guests)
		{
			const FSurfer* S = Someone(G.Id);
			const float Size = G.Big * FMath::SmoothStep(0.f, 0.2f, G.Age) * (1.f - FMath::SmoothStep(Under, Under + 0.4f, G.Down));
			if (Size > 0.02f) Art.Put("FlowRing", FTransform(Facing(S ? S->Yaw : G.Yaw), G.Where, FVector(Size)), FMergedPlay(), &G.Memo);
			if (!S || S->Kind != 0 || !Near(S->Pos, 5000.f) || (S->Clip != ESurferClip::Drift && S->Clip != ESurferClip::DriftDown)) continue;
			// Cucumber moves with his head: the same clip, just as far.
			FMergedPlay Same;
			Same.Clip = S->Clip == ESurferClip::Drift ? "Drift" : "DriftDown"; Same.Time = S->ClipTime;
			Art.Put("FlowSlices", FTransform(Facing(S->Yaw), S->Pos, FVector(S->Size)), Same, &G.Slices);
		}
	}

	virtual void Stopped() override
	{
		LetAllGo(false);
		if (bOpen) Water.Start("PoolClose");
		bOpen = bSaysGone = bStirred = bGoesRound = false;
	}

private:
	/** One who let go of the board. Angle is where he is in the circle, From how far out he starts as a share of the whirlpool, and Life how many seconds he takes to the middle. */
	struct FGuest
	{
		int32 Id = INDEX_NONE;
		float Angle = 0.f, From = 0.8f, Life = 3.f, In = 0.f, Age = 0.f, Down = 0.f, Yaw = 0.f, Big = 1.f;
		bool bOn = false, bDown = false;
		FVector Start = FVector::ZeroVector, Where = FVector::ZeroVector;
		FMergedMemo Memo, Slices;
	};

	/** The model is made for 10 m. Then seconds into the last clip when he is under water, and between two who go down. */
	static constexpr float Made = 1000.f, Under = 1.2f, Apart = 0.22f;
	/** How far the closest ones still stay away from the hole while they wait, as a share. */
	static constexpr float Edge = 0.13f;
	static float Wide() { return Made * FMerged::Pool / 100.f; }

	void Open(const FVector& At)
	{
		LetAllGo(true);
		const float Radius = Wide(), Size = Radius / Made;
		FVector Low = OnGround(Level(At), At.Z + 100.f), Rim[8];
		// It lies along the road, high enough for its rim to be free. The same as Gurgle's own.
		for (int32 i = 0; i < 8; ++i)
		{
			const FVector P = Low + FVector(FMath::Cos(i * PI / 4.f), FMath::Sin(i * PI / 4.f), 0) * Radius * 0.9;
			Rim[i] = OnGround(Level(P), Low.Z + 150.f);
			if (FMath::Abs(Rim[i].Z - Low.Z) > Radius * 0.5f) Rim[i].Z = Low.Z; // the edge of a bridge
		}
		FVector Up = ((Rim[0] - Rim[4]) ^ (Rim[2] - Rim[6])).GetSafeNormal();
		if (Up.Z < 0.85) Up = FVector::UpVector;
		double Lift = 0.;
		for (const FVector& P : Rim) Lift = FMath::Max(Lift, FMath::Min((P - Low) | Up, 120.));
		Middle = FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Up), Low + Up * (Lift + 3.), FVector(Size, Size, FMath::Sqrt(Size)));
		bOpen = true; bSaysGone = false; Until = C->Clock() + FMath::Max(HoldFor(), 1.5f); LastDown = 0;
		WaterMemo = FMergedMemo(); Water = FMergedPlay(); Water.Start("PoolOpen");
		R.Fx()->Ring(Low + FVector(0, 0, 40), Radius * 1.1f, Foam, 0.8f);

		// Whoever is closest gets a ring.
		TArray<FSurfer*> Them = C->Gather(Level(Low), Radius * 1.6f);
		Them.RemoveAll([this](const FSurfer* S) { return S->bDead || !Light(*S) || S->Info->bFlies || S->Mood == ESurferMood::Held || C->Special.Hides(*S); });
		Them.Sort([&Low](const FSurfer& X, const FSurfer& Y) { return FVector::DistSquared2D(X.Pos, Low) < FVector::DistSquared2D(Y.Pos, Low); });
		const int32 Count = FMath::Min(Them.Num(), FMerged::Show * 2);
		const float Stay = FMath::Max(HoldFor(), 1.f);
		for (int32 i = 0; i < Count; ++i)
		{
			const FSurfer& S = *Them[i];
			const float Share = (i + 0.5f) / Count;
			FGuest& G = Guests.AddDefaulted_GetRef();
			// The first ones start close to the middle and are soon gone.
			G.Id = S.Id; G.Start = G.Where = S.Pos; G.Yaw = S.Yaw; G.Big = S.Size;
			G.Angle = FMath::Atan2(S.Pos.Y - Low.Y, S.Pos.X - Low.X);
			G.From = 0.3f + 0.55f * FMath::Pow(Share, 0.7f); G.Life = Stay * (0.7f + Share);
		}
		if (Count) Say(TEXT("Caught"), Low);
	}

	void Drift(float Dt)
	{
		const double Now = C->Clock();
		for (FGuest& G : Guests)
		{
			FSurfer* S = Someone(G.Id);
			G.Age += Dt;
			if (S && !G.bOn)
			{
				G.bOn = true;
				if (!C->Hold(*S, 30.f, ESurferClip::Drift, true)) { G.Id = INDEX_NONE; G.Down = 9.f; Strike(*S); continue; }
				S->WetUntil = FMath::Max(S->WetUntil, Now + 8.);
			}
			// Somebody else beat him, or took him. His ring stays a moment longer.
			if (!S || S->Mood != ESurferMood::Held) { if (G.Down < Under) G.Down = Under; G.Id = INDEX_NONE; S = nullptr; }
			if (S && !G.bDown)
			{
				G.In += Dt * Pace * FMerged::Inwards / 100.f;
				// One after the other, and the next one waits at the edge of the hole.
				if (G.In >= G.Life && Now >= LastDown + Apart / Pace) { G.bDown = true; LastDown = Now; S->HoldClip = ESurferClip::DriftDown; }
			}
			if (G.bDown || !S) G.Down += Dt;
			if (S)
			{
				const float Far = G.bDown ? Edge * (1.f - FMath::SmoothStep(0.f, 0.25f, G.Down)) : FMath::Lerp(G.From, Edge, FMath::Min(G.In / G.Life, 1.f));
				// Once around in 8 seconds, like the water, and faster in the middle. Clockwise from above.
				G.Angle += Dt * Pace * 2.f * PI / 8.f * (1.f + 0.6f * (1.f - Far));
				G.Yaw += FMath::RadiansToDegrees(Dt * Pace * 2.f * PI / 8.f);
				const FVector On(FMath::Cos(G.Angle) * Far * Made, FMath::Sin(G.Angle) * Far * Made, 100. * (0.2f + 0.62f * (1.f - FMath::Pow(1.f - Far, 2.4f))));
				const float Settled = FMath::SmoothStep(0.f, 0.5f, G.Age);
				G.Where = FMath::Lerp(G.Start, Middle.TransformPosition(On), Settled) + FVector(0, 0, 110. * FMath::Sin(Settled * PI));
				S->Pos = G.Where; S->Yaw = G.Yaw; S->Vel = FVector::ZeroVector;
				if (G.Down >= Under) { G.Id = INDEX_NONE; Gone(*S); }
			}
		}
		Guests.RemoveAll([](const FGuest& G) { return G.Down >= Under + 0.4f; });
	}

	/** Down the plughole. Whoever is still not relaxed after that comes up again. */
	void Gone(FSurfer& S)
	{
		R.Fx()->Splash(S.Pos + FVector(0, 0, 30), 0.6f);
		S.EndClip = ESurferClip::Dropped; S.Kick = FVector(0, 0, 1); // straight down
		Harm(S);
		if (S.bDead) { S.GoneAt = C->Clock(); return; }
		S.EndClip = ESurferClip::Num; S.Kick = FVector::ZeroVector;
		const float Way = FMath::FRand() * 2.f * PI;
		C->LetGo(S, FVector(FMath::Cos(Way) * 420., FMath::Sin(Way) * 420., 820.));
	}

	/** Everybody gets out. With bAnyway they get what the ones before them got. */
	void LetAllGo(bool bAnyway)
	{
		for (FGuest& G : Guests) if (FSurfer* S = G.bOn ? Someone(G.Id) : nullptr; S && S->Mood == ESurferMood::Held)
		{
			if (bAnyway) { S->Kick = FVector(0, 0, 420); Harm(*S); }
			if (!S->bDead) { S->Kick = FVector::ZeroVector; C->LetGo(*S, FVector(0, 0, 420)); }
		}
		Guests.Reset();
	}

	TArray<FGuest> Guests;
	FVector Next = FVector::ZeroVector;
	FTransform Middle;
	FMergedPlay Water;
	FMergedMemo WaterMemo;
	double Until = 0, LastDown = 0;
	/** 2 while you drift around it. */
	float Pace = 1.f, HadHealth = 0.f;
	bool bOpen = false, bStirred = false, bSaysGone = false;
};

// ---------------------------------------------------------------- Good Coach, Bad Coach

/** She shouts LEFT, he shouts RIGHT, and half of the crowd listens to her. Over their ramp, both hold up a score, and together it's always sixteen. */
class FCoachAct : public FMergedAct
{
public:
	using FMergedAct::FMergedAct;

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		// Kicker's half guides the car, throws it off the ramp and keeps the camera between the legs. This one only sees that somebody jumped.
		if (FKicker::Jumps == Jumps) return;
		Jumps = FKicker::Jumps;
		if (FVector::Dist2D(Car.GetActorLocation(), T.GetActorLocation()) > 1800. || Hers) return;
		// The faster you jump, the more she gives you. He'd find that unfair, so he gives the rest.
		const float Metres = Car.GetState().Velocity.Size2D() / 100.f;
		Hers = FMerged::Score >= 6 ? FMath::Min(FMerged::Score, 10) : 6 + FMath::RoundToInt(4.f * FMath::Clamp((Metres - Slow) / (Best - Slow), 0.f, 1.f));
		Told = Hers;
	}

	virtual FString CarLanded(const FBuggyLanding& L, int32 Flips) override
	{
		if (!Told) return FString();
		const int32 One = Told;
		Told = 0;
		return FString::Printf(TEXT(". She says %d, he says %d. Every tower is motivated"), One, 16 - One);
	}

	virtual void TryHere(const FVector& At) override
	{
		if (T.IsKnockedOut()) return;
		Attack();
		Middle = OnGround(Level(At), At.Z + 100.f);
	}

protected:
	virtual void Started(const TArray<FSurfer*>& Them) override
	{
		LetAllGo();
		if (!Cluster(Flat(), Merge.Radius * T.Reach, Crowded, 8, Middle)) Middle = OnGround(Level(T.GetActorLocation() + T.GetActorRightVector() * 2600.), T.GetActorLocation().Z + 200.f);
	}

	virtual void Step(float Was, float Is, float Dt) override
	{
		if (Passed(Shout, Was, Is)) Orders();
		if (Runners.Num()) Run(Is);
		if (Passed(Merge.HitSecond, Was, Is) && Runners.Num())
		{
			R.Fx()->Ring(Middle + FVector(0, 0, 60), 700.f, Gold, 0.4f);
			R.Fx()->Burst(Middle + FVector(0, 0, 140), 30, 1.1f, Lime, Powder, 0.8f);
			Say(TEXT("Bonk"), Middle);
			if (R.Car() && Near(Middle, 5000.f)) R.Car()->Shake(0.25f);
		}
		if (Passed(FliesBack, Was, Is))
		{
			TArray<FRunner> All = MoveTemp(Runners);
			Runners.Reset();
			for (const FRunner& One : All) if (FSurfer* S = Someone(One.Id)) Strike(*S);
		}
	}

	virtual void Blow(const TArray<FSurfer*>& Them) override
	{
		// The ones in the crash fly a moment later, all at once.
		FMergedAct::Blow(Them.FilterByPredicate([this](const FSurfer* S) { return !Runners.ContainsByPredicate([S](const FRunner& One) { return One.Id == S->Id; }); }));
	}

	virtual void Always(float Dt) override
	{
		// ---- both hold up a card. Never during an attack, and an attack waits until they have put it down
		if (Hers && !IsAttacking())
		{
			PlayClip(FName(*FString::Printf(TEXT("Score_%d"), Hers)));
			Say(TEXT("Score"), T.GetActorLocation() + FVector(0, 0, 2000));
			ScoreAt = 0.f; Hers = 0;
		}
		if (ScoreAt >= 0.f)
		{
			const float Was = ScoreAt, Long = FMath::Max(FMergedArt::Seconds(Merge.Name, "Score_6"), Sixteen + 0.5f);
			ScoreAt += Dt;
			T.Cooldown = FMath::Max(T.Cooldown, Long - ScoreAt);
			if (Passed(Sixteen, Was, ScoreAt))
			{
				if (const ATowerActor* Max = Part(0)) FMax::Motivate(R, *Max, R.Rule("SixteenSeconds"));
				R.Fx()->Confetti(T.GetActorLocation() + FVector(0, 0, 1900), 60);
			}
			if (ScoreAt >= Long) ScoreAt = -1.f;
		}

		// ---- something hit them, and it was the other one's fault
		const bool bHurt = T.Health < HadHealth - 0.01f;
		HadHealth = T.Health;
		if (bHurt && Play.Clip == "Idle" && T.Every("blame", 8.f)) { PlayClip("Blame"); Say(TEXT("Blame"), T.GetActorLocation() + FVector(0, 0, 2000)); }
	}

	virtual bool HasActiveShow() const override { return !Arrows.Clip.IsNone(); }

	virtual void Show(float Dt) override
	{
		if (Arrows.Clip.IsNone()) return;
		Arrows.Advance(Dt);
		if (Arrows.Time >= FMergedArt::Seconds("CoachArrows", "RoadOrders")) { Arrows = FMergedPlay(); return; }
		Art.Put("CoachArrows", FTransform(Facing(Front), Middle), Arrows, &ArrowMemo);
	}

	virtual void Stopped() override { LetAllGo(); Hers = Told = 0; ScoreAt = -1.f; Arrows = FMergedPlay(); }

private:
	/** Seconds into the attack: they shout, and the pile flies back. The crash is HitSecond in data/merged_looks.csv. Sixteen is into the score. And the crash is so far into the surfers' own clip. */
	static constexpr float Shout = 0.55f, FliesBack = 2.15f, Sixteen = 1.32f, Crash = 0.2f;
	/** How close together a crowd has to be, in cm, and the speeds for her 6 and her 10, in m/s. */
	static constexpr float Crowded = 1100.f, Slow = 14.f, Best = 28.f;
	/** Side is where he comes from: 1 for the right half, which runs left. To is where he crashes. */
	struct FRunner { int32 Id; float Side; FVector From, To; };

	void Orders()
	{
		// Along the road if there is one, with the writing to the tower.
		const FVector2f Here = Level(Middle);
		FVector Faces = T.GetActorLocation() - Middle;
		float Closest = 1500.f;
		for (const FRoad& Way : R.Map().Roads)
		{
			const float Along = Way.Closest(Here);
			if (const float Far = FVector2f::Distance(Way.At(Along), Here); Far < Closest)
			{
				Closest = Far;
				const FVector2f F = Way.Forward(Along);
				const FVector Side(-F.Y, F.X, 0);
				Faces = (Side | (T.GetActorLocation() - Middle)) < 0. ? -Side : Side;
			}
		}
		Front = YawOf(Faces);
		if (bArt) { Arrows = FMergedPlay(); Arrows.Start("RoadOrders"); ArrowMemo = FMergedMemo(); }

		// Right is where the model has +X.
		const FVector Right = Facing(Front).RotateVector(FVector::ForwardVector), Ahead = Facing(Front).RotateVector(FVector::RightVector);
		const auto Listens = [this](const FSurfer* S) { return !S->bDead && Light(*S) && !S->Info->bFlies && S->Mood != ESurferMood::Held && !C->Special.Hides(*S); };
		TArray<FSurfer*> Pile = C->Gather(Here, Crowded * 1.3f).FilterByPredicate(Listens);
		Pile.Sort([this](const FSurfer& X, const FSurfer& Y) { return FVector::DistSquared2D(X.Pos, Middle) < FVector::DistSquared2D(Y.Pos, Middle); });
		if (const int32 Most = FMerged::Show * 2; Pile.Num() > Most) Pile.SetNum(Most);
		for (FSurfer* S : Targets())
		{
			if (!Listens(S) || Pile.Contains(S)) continue;
			// Too far away to run into anybody. They still have no idea where to go.
			C->Stop(*S, Merge.HitSecond - Shout, false, Either().Tower, true);
			S->StopClip = ESurferClip::WhichWay;
		}
		Pile.Sort([Right](const FSurfer& X, const FSurfer& Y) { return (X.Pos | Right) < (Y.Pos | Right); });
		for (int32 i = 0; i < Pile.Num(); ++i)
		{
			FSurfer& S = *Pile[i];
			const float Side = i * 2 < Pile.Num() ? -1.f : 1.f;
			// The ones closest to the other half are in front.
			const int32 Rank = Side < 0.f ? (Pile.Num() - 1) / 2 - i : i - (Pile.Num() + 1) / 2;
			const FVector To = Middle + Right * Side * (55. + 95. * (Rank / 3)) + Ahead * (FMath::Clamp((S.Pos - Middle) | Ahead, -300., 300.) + (Rank % 3 - 1) * 70.);
			if (!C->Hold(S, FliesBack - Shout + 1.f, ESurferClip::WhichWay, true)) continue;
			S.ClipTime = FMath::FRand() * 1.6f;
			Runners.Add({ S.Id, Side, S.Pos, OnGround(Level(To), S.Pos.Z + 150.f) });
		}
	}

	void Run(float Is)
	{
		const FVector Right = Facing(Front).RotateVector(FVector::ForwardVector);
		const float Goes = Shout + FMath::Clamp(FMerged::Hesitate, 0.f, 1.f), Hits = Merge.HitSecond;
		for (FRunner& One : Runners)
		{
			FSurfer* S = Someone(One.Id);
			if (!S || S->Mood != ESurferMood::Held) { One.Id = INDEX_NONE; continue; }
			S->Vel = FVector::ZeroVector;
			if (Is < Goes) continue;
			const float Way = FMath::Min((Is - Goes) / FMath::Max(Hits - Goes, 0.1f), 1.f);
			S->HoldClip = Is >= Hits - Crash ? ESurferClip::Bonk : ESurferClip::Run;
			const FVector P = FMath::Lerp(One.From, One.To, Way);
			S->Pos = OnGround(Level(P), P.Z + 150.f);
			S->Yaw = YawOf(One.To - One.From - Right * One.Side * 200.);
		}
		Runners.RemoveAll([](const FRunner& One) { return One.Id == INDEX_NONE; });
	}

	void LetAllGo()
	{
		for (const FRunner& One : Runners) if (FSurfer* S = Someone(One.Id)) C->LetGo(*S, FVector(0, 0, 200));
		Runners.Reset();
	}

	TArray<FRunner> Runners;
	FVector Middle = FVector::ZeroVector;
	FMergedPlay Arrows;
	FMergedMemo ArrowMemo;
	/** Her number for a jump they haven't shown yet, and for one that hasn't landed yet. */
	int32 Hers = 0, Told = 0, Jumps = FKicker::Jumps;
	float Front = 0.f, ScoreAt = -1.f, HadHealth = 0.f;
};

TSharedPtr<FTowerAct> MakeMergedMax(ATowerActor& Tower, const FMergeInfo& Merge)
{
	if (Merge.Name == "GoWithTheFlow") return MakeShared<FFlowAct>(Tower, Merge);
	if (Merge.Name == "GoodCoachBadCoach") return MakeShared<FCoachAct>(Tower, Merge);
	return nullptr;
}
