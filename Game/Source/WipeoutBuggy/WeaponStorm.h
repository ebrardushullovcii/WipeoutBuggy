#pragma once

#include "BuggyPawn.h"
#include "FxField.h"
#include "WeaponMerge.h"
#include "WeaponStage.h"

/** The two merged tornadoes, Sharknado and Fire tornado. They hunt crowds of their own choice, and differ in their looks and in what they do to people. */
class FStormAct : public FMergeAct
{
protected:
	struct FLook
	{
		FName Piece, Appear, Loop, Vanish, Start, Hum, End;
		/** The radius the model is made for, in cm. */
		float MadeFor = 500.f;
		FLinearColor Dust = FLinearColor::White;
		int32 MostSeen = 6;
		/** The jets of those that go without the model. The light ones are the colour of the dust. */
		FLinearColor Jets = FLinearColor::White;
	};
	struct FStorm { FShot W; FVector At = FVector::ZeroVector, Aim = FVector::ZeroVector; double Born = 0, Until = 0, Next = 0, Look = 0; float Yaw = 0; int32 Caught[3] = {}; bool bSeen = true, bBye = false, bLeft = false; FPropMemo Memo; };
	TArray<FStorm> Storms;

	virtual const FLook& Style() const = 0;
	/** Every frame, for each one that is out. bLeft in FStorm is for the Fire tornado, see there. */
	virtual void Whirl(FStorm& S, float Dt) {}
	/** How it throws somebody. Away points from the middle to them. */
	virtual FBlow Fling(const FVector2f& Away) const
	{
		FBlow Blow; Blow.End = ESurferClip::Spun;
		Blow.Kick = FVector(-Away.Y * 750.f + Away.X * 350.f, Away.X * 750.f + Away.Y * 350.f, Dice().FRandRange(800.f, 1200.f));
		return Blow;
	}
	/** After a hit, if they are still there. */
	virtual void Singe(FSurfer& S) {}

	int32 Out() const { int32 N = 0; for (const FStorm& S : Storms) N += !S.bBye; return N; }
	FTransform Place(const FStorm& S) const { return FTransform(FPropArt::Facing(S.Yaw), S.At, FVector(S.W.Radius / Style().MadeFor * S.W.Look)); }

	/** Damage per second comes in portions, twice a second. */
	static constexpr float Portion = 0.5f;
	/** From the tornado drift: how fast they hunt and how far they see, in cm. */
	static constexpr float Pace = 600.f, Sees = 3000.f, StartsAt = 700.f, Leaves = 1.1f;

public:
	virtual void Clear() override { FMergeAct::Clear(); Storms.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Always() && Near(CarFlat(), Sees + StartsAt, W).IsEmpty()) return false;
		const double T = Now();
		int32 Shown = 0;
		for (const FStorm& S : Storms) Shown += S.bSeen;
		const float Front = YawAlong(Ahead());
		for (int32 i = 0; i < W.Count; ++i)
		{
			// They start in a ring around the car, the first one where the driver sees it.
			const FVector P = CarAt() + Toward(Front + 35.f + i * 360.f / W.Count) * StartsAt;
			FStorm S;
			S.W = W; S.Born = T; S.Until = T + W.Seconds; S.Next = T + AArsenal::FirstPortion(i, W.Count, Portion);
			S.At = S.Aim = OnFloor(FVector2f(P.X, P.Y), CarAt().Z);
			S.Yaw = Looks(S.At);
			S.bSeen = Shown++ < Style().MostSeen;
			Storms.Add(MoveTemp(S));
		}
		Say(Style().Start, CarAt());
		Fx().Ring(CarAt(), StartsAt, Style().Dust, 0.4f);
		Shake(CarAt(), 0.3f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		const double T = Now();
		for (int32 k = 0; k < Storms.Num(); ++k)
		{
			FStorm& S = Storms[k];
			if (T >= S.Until)
			{
				if (S.bBye) continue;
				S.bBye = true;
				Say(Style().End, S.At);
				for (int32& Id : S.Caught) { if (FSurfer* V = Id ? Who(Id) : nullptr) Release(*V, Dice().VRand().GetSafeNormal2D() * 700. + Skyward(600)); Id = 0; }
				continue;
			}
			Hunt(k, Dt);
			Hum(Style().Hum, S.At);
			S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, Looks(S.At)) * FMath::Min(Dt * 3.f, 1.f);
			if (S.bSeen && FMath::FRand() < Dt * 24.f)
			{
				const float A = FMath::FRand() * 2.f * PI;
				const FVector Foot = S.At + FVector(FMath::Cos(A), FMath::Sin(A), 0) * S.W.Radius * 0.7f + Skyward(25);
				// Dust close to the camera is only a big ball of dots.
				if (FWeaponStage::Twist() <= 0.f || FVector::DistSquared(Foot, FWeaponShow::Eye) > FMath::Square(1300.)) Fx().Puff(Foot, 45.f, Style().Dust, 0.5f, 0.5f, 0.05f, FVector(-FMath::Sin(A), FMath::Cos(A), 0.4f) * 600.f);
			}
			Whirl(S, Dt); // doesn't hit anybody, so the list stays as it is
			if (T < S.Next) continue;
			S.Next = T + Portion;
			// Copies, because a hit can end the round and clear the list.
			const FShot W = S.W;
			const FVector Mid = S.At;
			for (FSurfer* V : Near(Mid, W.Radius, W))
			{
				const FVector2f Off = (V->Flat() - FVector2f(Mid.X, Mid.Y)).GetSafeNormal();
				Strike(*V, W.Damage * Portion, W, Fling(Off));
				if (!V->bDead) Singe(*V);
				if (!V->bDead && V->Mood != ESurferMood::Held && V->Info->PushTaken >= 0.8f && Dice().FRand() < 0.5f) Crowd().KnockDown(*V, FVector(-Off.Y * 520.f, Off.X * 520.f, 620.f));
			}
			if (!Storms.IsValidIndex(k)) return;
		}
		Storms.RemoveAll([T](const FStorm& S) { return T >= S.Until + Leaves; });
	}

	virtual void Draw() override
	{
		const double T = Now();
		const FLook& L = Style();
		int32 Plains = 0;
		for (FStorm& S : Storms)
		{
			const float Age = float(T - S.Born), Bye = float(T - S.Until);
			// Too many at once, or the model isn't there yet: a plain one still shows where it is.
			if (!S.bSeen || !Arms->Art().Has(L.Piece))
			{
				if (Bye >= 0.f) continue;
				if (const float Plain = Arms->PlainStorms; Plain < 1.f)
				{
					// Only the first few keep their jets, and thin ones. The others are the spot they hit.
					if (Plain > 0.f && Plains++ < 3 && FWeaponStage::Twist() > 0.f) FWeaponStage::Twister(Fx(), S.At, S.W.Radius, S.W.Radius * 1.1f, Clock() * 7.f, L.Jets, L.Dust, FWeaponStage::Twist() * Plain, .7f);
					else Fx().Disc(S.At, S.W.Radius, L.Jets, .08f);
				}
				else if (FWeaponStage::Twist() > 0.f) FWeaponStage::Twister(Fx(), S.At, S.W.Radius, S.W.Radius * 1.1f, Clock() * 7.f, L.Jets, L.Dust);
				else Fx().Tornado(S.At, S.W.Radius, S.W.Radius * 2.f, Clock() * 7.f);
				continue;
			}
			const FTransform At = Place(S);
			if (Bye > 0.f) Put(L.Piece, At, L.Vanish, Bye, &S.Memo, FMath::Clamp((Leaves - Bye) * 5.f, 0.f, 1.f));
			else if (Age * 1.6f < ClipSeconds(L.Piece, L.Appear)) Put(L.Piece, At, L.Appear, Age * 1.6f, &S.Memo);
			else Put(L.Piece, At, L.Loop, Age, &S.Memo);
		}
	}

private:
	/** Their faces are worth seeing, so they turn them to the camera. */
	float Looks(const FVector& At) const { return Car() ? YawAlong(Car()->CameraPlace().GetLocation() - At) : 0.f; }

	void Hunt(int32 k, float Dt)
	{
		FStorm& S = Storms[k];
		const double T = Now();
		if (T >= S.Look)
		{
			// The thickest crowd nearby that no other one is after.
			S.Look = T + 0.5;
			const FVector2f Me(S.At.X, S.At.Y);
			const FSurfer* To = Choose(Near(S.At, Sees, S.W), 12, [&](const FSurfer& V)
			{
				float Worth = Around(V.Flat(), S.W.Radius) / (1.f + FVector2f::Distance(V.Flat(), Me) / 1000.f);
				for (int32 i = 0; i < Storms.Num(); ++i) if (i != k && !Storms[i].bBye && FVector::Dist2D(Storms[i].Aim, V.Pos) < S.W.Radius * 1.5f) Worth *= 0.2f;
				return Worth;
			});
			if (To) S.Aim = Lead(*To, 0.5f);
		}
		const FVector Way = (S.Aim - S.At) * FVector(1, 1, 0);
		const float Step = FMath::Min(Pace * Dt, float(Way.Size()));
		const FVector P = S.At + Way.GetSafeNormal() * Step;
		S.At = OnFloor(FVector2f(P.X, P.Y), S.At.Z);
	}
};
