#pragma once

#include "BuggyPawn.h"
#include "RoundGame.h"
#include "TankActor.h"
#include "WeaponTrick.h"

/**
 * Strike!, the mini evolution of the sunscreen slick. Whoever slips becomes a bowling ball, slides on through the crowd and knocks over everybody in the way.
 * The faster you drove there, the farther. The trail itself still belongs to WeaponSunscreen.cpp: it asks here how a tile looks, and hands over whoever slips.
 */
class FStrikeAct : public FTrickAct
{
	struct FBall
	{
		FShot W;
		int32 Id = 0, Hits = 0;
		FVector From, Dir;
		float Far = 0, Long = 1, T = 0;
		bool bStopped = false, bGone = false;
		TArray<int32> Done;
		FPropMemo Memo;
	};
	struct FPin { FVector At, Speed; float T = 0, Turn = 0, Low = 0; FPropMemo Memo; };
	TArray<FBall> Balls;
	TArray<FPin> Pins;
	/** One STRIKE! at a time. */
	FVector SignAt = FVector::ZeroVector;
	double SignBorn = -100;

	static constexpr int32 MostBalls = 12, MostPins = 20;
	/** Balls start with this speed in cm/s and slow down evenly. DizzyTime is how long they sit there afterwards. */
	static constexpr float Pace = 1600.f, DizzyTime = 1.f;
	/** Surfer_Bowl from art/evolutions/strike goes here, once the crowd's clips have it. */
	static constexpr ESurferClip Bowls = ESurferClip::Slide;

public:
	static inline FTrickNumber Roll = FTrickNumber(TEXT("Roll"), 6.f);
	static inline FTrickNumber SpeedRoll = FTrickNumber(TEXT("SpeedRoll"), 14.f);
	/** How far to the side the ball hits, in cm around the middle of it, and how hard: seconds of standing in the slick. */
	static inline FTrickNumber BallWide = FTrickNumber(TEXT("BallWide"), 130.f);
	static inline FTrickNumber BallHit = FTrickNumber(TEXT("BallHit"), 1.f);
	static inline FTrickNumber ForStrike = FTrickNumber(TEXT("ForStrike"), 3.f);
	static inline FTrickNumber Letters = FTrickNumber(TEXT("Letters"), 100.f);

	virtual TArray<FName> Pieces() const override { return { "Lane", "Lane_Arrows", "Lane_End", "StrikeBall", "Pin", "StrikeSign", "CountBall", "Coffin_Bald" }; }
	virtual void Clear() override { Balls.Reset(); Pins.Reset(); SignBorn = -100; }
	/** The trail does it all. */
	virtual bool Fire(const FShot& W) override { return false; }

	/** Which way the lane points: along the trail, but never towards the tank. Nobody gets a lift there. */
	FVector LaneAlong(const FVector& At, const FVector& Driven) const
	{
		const ATankActor* Tank = Round().Tank();
		return Tank && FVector::DotProduct(Driven, Tank->GetActorLocation() - At) > 0. ? -Driven : Driven;
	}

	/** Somebody slipped. Fast is how fast the car was there, 1 is its top speed. False if they only fall over like before. */
	bool Slips(FSurfer& S, const FShot& W, const FVector& Along, float Fast)
	{
		if (Balls.Num() >= MostBalls) return false;
		FBall B;
		B.Far = (Tuned(Roll) + Tuned(SpeedRoll) * FMath::Clamp(Fast, 0.f, 1.3f)) * 100.f;
		B.Long = FMath::Min(2.f * B.Far / Pace, LongestHold - DizzyTime - 0.1f);
		const FVector Start = S.Pos;
		if (!Grab(S, B.Long + DizzyTime + 0.1f, Bowls)) return false;
		B.W = W; B.Id = S.Id; B.From = Start; B.Dir = Best(S, Along, B.Far);
		Balls.Add(MoveTemp(B));
		return true;
	}

	virtual void Move(float Dt) override
	{
		for (int32 k = 0; k < Balls.Num(); ++k)
		{
			FBall& B = Balls[k];
			B.T += Dt;
			FSurfer* S = Who(B.Id);
			if (!S || S->Mood != ESurferMood::Held) { B.bGone = true; continue; }
			if (B.bStopped)
			{
				if (B.T < DizzyTime) continue;
				B.bGone = true;
				Release(*S, Skyward(150));
				S->AngryUntil = 0;
				continue;
			}
			const float A = FMath::Min(B.T / B.Long, 1.f);
			FVector To = B.From + B.Dir * (B.Far * (1.f - FMath::Square(1.f - A)));
			const float Ground = Floor(FVector2f(To.X, To.Y), S->Pos.Z);
			if (A >= 1.f || Ground > S->Pos.Z + 90.f) { Stop(B); continue; } // a wall, or out of steam
			To.Z = FMath::Max(Ground, float(S->Pos.Z) - 1300.f * Dt);
			S->Pos = To;
			S->Yaw = YawAlong(B.Dir);
			Bowl(k);
			if (!Balls.IsValidIndex(k)) return;
		}
		Balls.RemoveAll([](const FBall& B) { return B.bGone; });
		for (FPin& P : Pins)
		{
			P.T += Dt; P.Speed.Z -= 1500. * Dt; P.At += P.Speed * Dt;
			if (P.At.Z < P.Low && P.Speed.Z < 0.) { P.At.Z = P.Low; P.Speed.Z *= -0.4; } // hops once more
		}
		Pins.RemoveAll([](const FPin& P) { return P.T > 1.1f; });
	}

	virtual void Draw() override
	{
		for (FBall& B : Balls)
		{
			const FSurfer* S = Who(B.Id);
			if (!S) continue;
			const float Pop = ClipSeconds("StrikeBall", "Ball_Pop");
			const FName Clip = B.bStopped ? "Ball_Dizzy" : B.T < Pop ? "Ball_Pop" : "Ball_Roll";
			const float Time = B.bStopped ? FMath::Fmod(B.T, ClipSeconds("StrikeBall", Clip)) : B.T < Pop ? B.T : FMath::Fmod(B.T - Pop, ClipSeconds("StrikeBall", Clip));
			// Over their head, which leads the way
			const FTransform Lying(FPropArt::Facing(S->Yaw), S->Pos, FVector(S->Size));
			Put("StrikeBall", FTransform(FVector(0, 98, 42)) * Lying, Clip, Time, &B.Memo);
		}
		for (FPin& P : Pins)
		{
			Put("Pin", FTransform(FPropArt::Facing(P.Turn), P.At, FVector(FMath::Clamp((1.1f - P.T) * 5.f, 0.05f, 1.f))), "Pin_Spin", FMath::Fmod(P.T, ClipSeconds("Pin", "Pin_Spin")), &P.Memo);
		}
		const ABuggyPawn* Buggy = Car();
		if (const float Shown = SinceStrike(); Buggy && Shown < ClipSeconds("StrikeSign", "Strike_Pop"))
			Put("StrikeSign", FTransform(FPropArt::Facing(YawAlong(Buggy->CameraPlace().GetLocation() - SignAt)), SignAt, FVector(Tuned(Letters) / 100.f)), "Strike_Pop", Shown);
	}

	/** Seconds since the last STRIKE!. The vampire cheers for it. */
	float SinceStrike() const { return float(Now() - SignBorn); }

	/** One tile of the trail. First and last are its rounded ends. */
	void DrawTile(const FShot& W, const FVector& At, const FQuat& Turn, float TileLong, bool bArrows, int32 End, FName LandOrDry, float Time) const
	{
		// The art is 8.2 m wide between the gutters, and one tile is 2 m long.
		const float Across = W.Radius / 410.f;
		const bool bDry = LandOrDry == "Lane_Dry";
		Put(bArrows ? "Lane_Arrows" : "Lane", FTransform(Turn, At, FVector(Across, TileLong / 200.f * 1.04f, 1.f)), LandOrDry, Time);
		if (!End) return;
		const FTransform Tile(End > 0 ? Turn : Turn * FQuat(FVector::UpVector, PI), At, FVector::OneVector);
		Put("Lane_End", FTransform(FQuat::Identity, FVector(0, TileLong * 0.5f, 0), FVector(Across, 1.f, 1.f)) * Tile, bDry ? "Lane_End_Dry" : "Lane_End_Land", Time);
	}

private:
	static void Stop(FBall& B) { B.bStopped = true; B.T = 0.f; }

	/** Along the lane, but a good player aims a little: at most 30 degrees to where the most pins stand. */
	FVector Best(const FSurfer& S, const FVector& Along, float Far) const
	{
		const TArray<FSurfer*> List = Near(S.Flat(), Far, Balls.IsEmpty() ? Shot() : Balls[0].W);
		FVector Out = Along; int32 Top = -1;
		for (const float Off : { 0.f, 10.f, -10.f, 20.f, -20.f, 30.f, -30.f })
		{
			const FVector Dir = Toward(YawAlong(Along) + Off);
			int32 N = 0;
			for (const FSurfer* O : List)
			{
				const FVector D = O->Pos - S.Pos;
				N += O->Id != S.Id && FVector::DotProduct(D, Dir) > 50. && FMath::Abs(D.X * Dir.Y - D.Y * Dir.X) < Tuned(BallWide);
			}
			if (N > Top) { Top = N; Out = Dir; }
		}
		return Out;
	}

	/** Whoever stands in the way of this ball goes flying. */
	void Bowl(int32 k)
	{
		FBall& B = Balls[k];
		const FSurfer* Me = Who(B.Id);
		if (!Me) return;
		const FVector Head = Me->Pos + B.Dir * 60.;
		const FShot W = B.W; const FVector Dir = B.Dir;
		for (FSurfer* S : Near(Head, Tuned(BallWide), W))
		{
			if (S->bDead || S->Id == B.Id || S->Mood == ESurferMood::Held || Crowd().InAir(*S) || FMath::Abs(S->Pos.Z - Head.Z) > 160. || B.Done.Contains(S->Id)) continue;
			B.Done.Add(S->Id);
			const int32 Id = S->Id;
			const FVector Hit = S->Pos;
			const bool bHeavy = TooHeavy(*S), bFalls = !bHeavy && Crowd().CanStop(*S);
			const FVector Side = FVector(-Dir.Y, Dir.X, 0) * (FVector::DotProduct(Hit - Head, FVector(-Dir.Y, Dir.X, 0)) < 0. ? -1. : 1.);
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Dir * 420. + Side * 260. + Skyward(Dice().FRandRange(450.f, 650.f));
			++B.Hits;
			if (B.Hits == FMath::RoundToInt(Tuned(ForStrike)) && SinceStrike() > ClipSeconds("StrikeSign", "Strike_Pop"))
			{
				SignAt = Hit + Skyward(500); SignBorn = Now();
				Say("surfer_voice_cheer", Hit);
			}
			Say("pinball_bonk", Hit);
			if (Pins.Num() < MostPins)
			{
				FPin P;
				P.At = Hit + Skyward(60); P.Speed = Blow.Kick * 1.1 + Side * 150.; P.Low = Hit.Z; P.Turn = Dice().FRandRange(0.f, 360.f);
				Pins.Add(MoveTemp(P));
			}
			if (bHeavy) Stop(B); // the ball bounces off
			Strike(*S, W.Damage * Tuned(BallHit), W, Blow);
			if (!Balls.IsValidIndex(k)) return;
			if (FSurfer* V = bFalls ? Who(Id) : nullptr) Crowd().KnockDown(*V, Blow.Kick * 0.8);
			if (bHeavy) return;
		}
	}
};
