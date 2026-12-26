#pragma once

#include "WeaponStage.h"
#include "WeaponTrick.h"

/**
 * Wobbly Tower, the mini evolution of the crab crew. Nine crabs stand on top of each other, under their own sign that says MAX. 3 CRABS.
 * The one at the bottom runs and pinches ankles, the king on top snaps at flyers, and then they all fall over onto the crowd.
 */
class FWobblyTowerAct : public FTrickAct
{
	enum class EStep : uint8 { Build, Run, Snap, Fall, Gone };
	/** T counts the seconds of the current step. Yaw is where it runs and where it falls. */
	struct FStack
	{
		FShot W;
		FVector At;
		int32 Target = 0, Prey = 0;
		EStep Step = EStep::Build;
		float T = 0, Ran = 0, Yaw = 0, NextPinch = 0, NextSnap = 0;
		/** All the damage it has left. Pinches and snaps take their part, and the fall shares out the rest. */
		float Power = 0;
		bool bDone = false;
		TArray<int32> Pinched;
		FPropMemo Memo;
	};
	TArray<FStack> Stacks;
	/** The crabs of the table can't reach anybody in the air. These can. */
	FWeaponInfo Tall;
	/** Damage of the shots since the last tower. Every shot sends its crabs, and they wait until nine good ones are together. */
	float Saved = 0;
	double NextStack = 0;

	/** How far the king reaches up and to the side, and how close an ankle has to be, in cm.
	 * From the art, at 24 a second: the king's claw is shut on frame 9 of Snap, the tower hits the ground on frame 21 of Fall, on a strip 5 m long. */
	static constexpr float Snaps = 8 / 24.f, Lands = 20 / 24.f, Long = 520.f, KingReach = 650.f, KingSide = 350.f, Ankles = 150.f;
	static inline const FLinearColor Sand = FLinearColor(0.85f, 0.68f, 0.42f);

public:
	static inline FTrickNumber Most = FTrickNumber(TEXT("Towers"), 3.f);
	static inline FTrickNumber Every = FTrickNumber(TEXT("Every"), 3.3f);
	static inline FTrickNumber Pace = FTrickNumber(TEXT("Pace"), 7.f);
	static inline FTrickNumber FallAfter = FTrickNumber(TEXT("FallAfter"), 4.f);
	static inline FTrickNumber FallOn = FTrickNumber(TEXT("FallOn"), 4.f);
	static inline FTrickNumber Wide = FTrickNumber(TEXT("Wide"), 4.5f);
	/** What the king's snap is worth in pinches of a single crab. */
	static inline FTrickNumber KingBite = FTrickNumber(TEXT("KingBite"), 3.f);
	/** One pinch or snap never takes more than this share of what the tower has left, so there is always something to fall with. */
	static inline FTrickNumber MostOfIt = FTrickNumber(TEXT("MostOfIt"), 0.25f);
	/** One fall never takes more than this share of a boss's full health, whatever the car's speed, effects or a critical hit add. A boss often lies below it alone and would get the whole tower. What he doesn't get stays for the next tower. 0 is no limit. */
	static inline FTrickNumber BossFall = FTrickNumber(TEXT("BossFall"), 0.f);
	/** Shots that pile up for the next tower at most, and how close to each other two towers may start, in metres. */
	static inline FTrickNumber Queue = FTrickNumber(TEXT("Queue"), 6.f);
	static inline FTrickNumber Apart = FTrickNumber(TEXT("Apart"), 6.f);
	static inline FTrickNumber Crabs = FTrickNumber(TEXT("Height"), 13.f);

	virtual TArray<FName> Pieces() const override { return { "WobblyTower" }; }
	virtual void Clear() override { Stacks.Reset(); Saved = 0; NextStack = 0; }

	virtual bool Fire(const FShot& In) override
	{
		FShot W = In;
		if (In.Info) Tall = *In.Info;
		Tall.FlyerDamage = FMath::Max(Tall.FlyerDamage, 1.f);
		W.Info = &Tall;
		// They need a moment to climb on top of each other. So they look for a crowd where the car will be by then, and the driver sees them fall.
		const TOptional<FDriversView> View = Car() ? TOptional<FDriversView>(FDriversView(*Car())) : TOptional<FDriversView>();
		const FVector Soon = View ? View->At + View->Way * FMath::Min(View->Pace * 1.2, 2500.) : CarAt();
		TArray<FSurfer*> List = Near(FVector2f(Soon.X, Soon.Y), W.Reach, W);
		if (List.IsEmpty()) List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const float Worth = W.Damage * W.Count;
		Saved = FMath::Min(Saved + Worth, Worth * Tuned(Queue));
		if (Now() < NextStack || Stacks.Num() >= FMath::RoundToInt(Tuned(Most))) return true;
		// Their taste is still the same: whoever attacks a tower. But now a whole crowd of them, and not where the last tower already is.
		const float Gap = Tuned(Apart) * 100.f;
		List.RemoveAll([this, Gap](const FSurfer* S) { return Stacks.ContainsByPredicate([S, Gap](const FStack& O) { return O.Step != EStep::Fall && FVector::DistSquared2D(O.At, S->Pos) < Gap * Gap; }); });
		// Best ahead of the car, and not between the camera and the road, where it would have to fade.
		const FSurfer* S = Choose(List, 16, [this, &View](const FSurfer& O)
		{
			const float Seen = View ? 6.f * float(1. - View->Behind(O.Pos)) - (View->Room(O.Pos, 200.) < 0. ? 3.f : 0.f) : 0.f;
			return (float)Around(O.Flat(), 400.f) + Seen + (O.Mood == ESurferMood::HitTower ? 3.f : 0.f);
		});
		if (!S && !Always()) return true;
		FStack B;
		B.W = W; B.Power = Saved; B.Target = S ? S->Id : 0;
		// They dig themselves out of the sand between the car and the crowd.
		const FVector There = S ? S->Pos : CarAt() + Ahead() * 1500.;
		const FVector Back = CarAt() - There;
		B.At = There + Back.GetSafeNormal2D() * FMath::Min(float(Back.Size2D()) * 0.6f, 800.f);
		// Out of the car's way, or it stands right in front of the camera.
		FVector Closest;
		if (const double Free = View ? View->Room(B.At, 200.) : 1.; Free < 0.)
		{
			View->Room(There, 0., &Closest);
			const FVector Out = (There - Closest).GetSafeNormal2D();
			B.At += (Out.IsNearlyZero() ? FVector(-View->Way.Y, View->Way.X, 0) : Out) * FMath::Min(-Free, 700.);
		}
		B.At.Z = Floor(FVector2f(B.At.X, B.At.Y), There.Z);
		B.Yaw = YawAlong(There - B.At);
		Say("wobbly_build", B.At);
		Fx().Puff(B.At + Skyward(20), 120.f, Sand, 0.6f, 0.6f);
		Stacks.Add(MoveTemp(B));
		Saved = 0.f; NextStack = Now() + Tuned(Every);
		return true;
	}

	virtual void Move(float Dt) override
	{
		float Best = MAX_flt; FVector Closest = CarAt();
		for (int32 k = 0; k < Stacks.Num(); ++k)
		{
			FStack& B = Stacks[k];
			B.T += Dt;
			switch (B.Step)
			{
			case EStep::Build:
				if (B.T >= ClipSeconds("WobblyTower", "Tower_Build")) Next(B, EStep::Run);
				break;
			case EStep::Run:
			{
				if (const float D = FVector::DistSquared(B.At, CarAt()); D < Best) { Best = D; Closest = B.At; }
				B.Ran += Dt;
				const FSurfer* S = Who(B.Target);
				if (!S)
				{
					// Somebody else was quicker. On to the next crowd close by.
					const FVector2f Here(B.At.X, B.At.Y);
					S = Choose(Near(Here, 1500.f, B.W), 12, [&](const FSurfer& O) { return (float)Around(O.Flat(), 400.f) - FVector2f::Distance(O.Flat(), Here) / 400.f; });
					B.Target = S ? S->Id : 0;
				}
				const FVector To = S ? S->Pos - B.At : Toward(B.Yaw);
				B.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(B.Yaw, YawAlong(To)), -150.f * Dt, 150.f * Dt);
				B.At += Toward(B.Yaw) * (Tuned(Pace) * 100.f * Dt);
				B.At.Z = Floor(FVector2f(B.At.X, B.At.Y), B.At.Z);
				// Enough people ahead, the one they were after is within reach, or nobody can hold it any longer.
				if (B.Ran >= Tuned(FallAfter) || (B.Ran > 0.4f && (Below(B, B.Yaw, Lands).Num() >= FMath::RoundToInt(Tuned(FallOn)) || (S && To.Size2D() < Long * 0.5f * Size(B)))))
				{
					Aim(B);
					Next(B, EStep::Fall);
					Say("wobbly_fall", B.At);
					break;
				}
				if (B.Ran >= B.NextPinch)
				{
					B.NextPinch = B.Ran + 0.12f;
					Pinch(k);
					if (!Stacks.IsValidIndex(k)) return;
				}
				if (B.Ran < B.NextSnap) break;
				if (const FSurfer* Kite = Flyer(B)) { B.Prey = Kite->Id; B.bDone = false; Next(B, EStep::Snap); Say("wobbly_snap", B.At); }
				break;
			}
			case EStep::Snap:
				if (B.T >= Snaps && !B.bDone)
				{
					B.bDone = true;
					if (FSurfer* S = Who(B.Prey))
					{
						// Down with it, so that the others can have a go as well
						const FShot W = B.W;
						const float Bite = FMath::Min(W.Damage * Tuned(KingBite), B.Power * Tuned(MostOfIt));
						B.Power -= Bite;
						Crowd().Ground(*S, 3.f);
						FBlow Blow; Blow.End = ESurferClip::Dropped;
						Strike(*S, Bite, W, Blow);
						if (!Stacks.IsValidIndex(k)) return;
					}
				}
				if (B.T >= ClipSeconds("WobblyTower", "Tower_Snap")) { B.NextSnap = B.Ran + 0.6f; Next(B, EStep::Run); B.bDone = false; }
				break;
			case EStep::Fall:
				if (B.T >= Lands && !B.bDone)
				{
					B.bDone = true;
					Topple(k);
					if (!Stacks.IsValidIndex(k)) return;
				}
				if (B.T >= ClipSeconds("WobblyTower", "Tower_Fall")) B.Step = EStep::Gone; // dug into the sand again
				break;
			default: break;
			}
		}
		Stacks.RemoveAll([](const FStack& B) { return B.Step == EStep::Gone; });
		if (Best < MAX_flt) Hum("wobbly_loop", Closest);
	}

	virtual void Draw() override
	{
		for (FStack& B : Stacks)
		{
			static const FName Clips[] = { "Tower_Build", "Tower_Wobble", "Tower_Snap", "Tower_Fall" };
			if (B.Step == EStep::Gone) continue;
			const FName Clip = Clips[(int32)B.Step];
			const float Time = B.Step == EStep::Run ? FMath::Fmod(B.Ran * 1.3f, ClipSeconds("WobblyTower", Clip)) : B.T;
			// Crabs run and fall sideways: the art's +X leads the way. On a slope it falls along the ground.
			FQuat Turn = FPropArt::Facing(B.Yaw + 90.f);
			if (B.Step == EStep::Fall) Turn = FQuat::Slerp(Turn, OnSlope(B.At, B.Yaw + 90.f), Eased(B.T / Lands));
			// It's only there for a few seconds. Beside the road it hides nothing, so all of it stays.
			const TGuardValue<bool> Solid(FWeaponShow::bSolid, FWeaponShow::bSolid || FWeaponStage::Aside(Car(), Crowd(), B.At, 150.f * Size(B)));
			Put("WobblyTower", FTransform(Turn, B.At, FVector(Size(B))), Clip, Time, &B.Memo);
		}
	}

private:
	static void Next(FStack& B, EStep Step) { B.Step = Step; B.T = 0.f; }
	/** The model is nine crabs high, about 4.9 m. */
	float Size(const FStack& B) const { return B.W.Look * Tuned(Crabs) / 9.f; }

	/** Everybody who will be on the strip it falls on after so many seconds, flyers as well if they hang low enough. */
	TArray<FSurfer*> Below(const FStack& B, float Yaw, float Seconds) const
	{
		const FVector Dir = Toward(Yaw);
		const float Far = Long * Size(B), Half = FMath::Max(Tuned(Wide) * 50.f * Size(B), 60.f);
		const FVector Middle = B.At + Dir * Far * 0.5f;
		TArray<FSurfer*> List = Near(Middle, Far * 0.5f + Half + 500.f * Seconds, B.W);
		List.RemoveAll([&](const FSurfer* S)
		{
			const FVector D = (Seconds > 0.f ? Lead(*S, Seconds) : S->Pos) - B.At;
			const double Out = FVector::DotProduct(D, Dir);
			return S->bDead || S->Mood == ESurferMood::Held || Out < 0. || Out > Far + 40. || FMath::Abs(D.X * Dir.Y - D.Y * Dir.X) > Half || D.Z < -250. || D.Z > Far;
		});
		return List;
	}

	/** Leans a little to one side before it falls, to where the most will be standing. */
	void Aim(FStack& B) const
	{
		int32 Top = 0; float Turned = B.Yaw;
		for (const float Off : { 0.f, 15.f, -15.f, 30.f, -30.f, 45.f, -45.f })
			if (const int32 N = Below(B, B.Yaw + Off, Lands).Num(); N > Top) { Top = N; Turned = B.Yaw + Off; }
		B.Yaw = Turned;
	}

	/** Somebody in the air that the king can grab when he stretches. */
	const FSurfer* Flyer(const FStack& B) const
	{
		for (const FSurfer* S : Near(B.At, KingSide * Size(B), B.W))
			if (Crowd().InAir(*S) && S->Pos.Z - B.At.Z < KingReach * Size(B)) return S;
		return nullptr;
	}

	/** The one at the bottom still does his job. Everybody only once, or he'd hold up the traffic. */
	void Pinch(int32 k)
	{
		FStack& B = Stacks[k];
		for (FSurfer* S : Near(B.At, Ankles * Size(B), B.W))
		{
			if (S->bDead || S->Mood == ESurferMood::Held || Crowd().InAir(*S) || FMath::Abs(S->Pos.Z - B.At.Z) > 200. || B.Pinched.Contains(S->Id)) continue;
			B.Pinched.Add(S->Id);
			const FShot W = B.W; const int32 Id = S->Id; const double Stood = S->StopUntil;
			const float Bite = FMath::Min(W.Damage, B.Power * Tuned(MostOfIt));
			B.Power -= Bite;
			Say("crab_pinch", B.At);
			FBlow Blow; Blow.End = ESurferClip::HotFeet; Blow.Kick = (S->Pos - B.At).GetSafeNormal2D() * 200. + Skyward(Dice().FRandRange(750.f, 1050.f));
			Strike(*S, Bite, W, Blow);
			if (FSurfer* V = Who(Id); V && V->StopUntil > Stood) V->StopClip = ESurferClip::HotFeet;
			return; // one at a time
		}
	}

	/** Nine crabs, one sign and a flag on everybody's head. */
	void Topple(int32 k)
	{
		const FStack& B = Stacks[k];
		const FVector Dir = Toward(B.Yaw), From = B.At;
		const float Far = Long * Size(B);
		const TArray<FSurfer*> List = Below(B, B.Yaw, 0.f);
		const FShot W = B.W;
		const float Each = B.Power / FMath::Max(List.Num(), 1);
		// Small clouds along both edges of what gets hit, because one big one would hide everything.
		const FVector Across = FVector(-Dir.Y, Dir.X, 0) * (Tuned(Wide) * 50.f * Size(B));
		for (int32 i = 0; i < 8; ++i) Fx().Puff(From + Dir * (Far * (i / 2 + 1) / 4.f) + Across * (i % 2 ? 0.7f : -0.7f) + Skyward(20), 130.f, Sand, 0.6f, 0.6f, 0.4f, Across * (i % 2 ? 0.6f : -0.6f));
		Shake(From + Dir * Far * 0.5f, 0.5f);
		for (FSurfer* S : List)
		{
			const FVector Side = FVector(-Dir.Y, Dir.X, 0) * (Dice().FRand() < 0.5f ? -1. : 1.);
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Side * 380. + Dir * 150. + Skyward(Dice().FRandRange(500.f, 750.f));
			const float Limit = Tuned(BossFall);
			const bool bHeld = S->Info->bBoss && Limit > 0.f;
			const float His = bHeld ? FMath::Min(Each, S->MaxHealth * Limit) : Each;
			if (bHeld) Blow.Most = S->MaxHealth * Limit;
			Saved += FMath::Max(Each - FMath::Min(His, S->Health), 0.f); // what wasn't needed is there for the next tower
			Strike(*S, His, W, Blow);
			if (!Stacks.IsValidIndex(k)) return;
		}
	}
};
