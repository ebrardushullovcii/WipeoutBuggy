#pragma once

#include "FxField.h"
#include "TunePanel.h"
#include "WeaponStage.h"
#include "WeaponTrick.h"

/**
 * Walkabout, the mini evolution of the black hole drain. The hole has pushed a mouth up through the ring, with thick lips and two eyes on stalks, and goes looking for lunch.
 * It slides over the ground from group to group, with the plug rattling along behind it. Whoever stands in front of it gets eaten, up to four at a time.
 * Whoever is still alive after the chewing is spat out again.
 */
class FWalkaboutAct : public FTrickAct
{
	enum class EDo : uint8 { Rises, Roams, Gulps, Leaves };
	/** Somebody on the way into the mouth, or in it. */
	struct FLunch { int32 Id = 0; FVector From = FVector::ZeroVector; };
	/** One hungry hole. T runs through the clip of what it does, Steps through the one for walking. */
	struct FWalker
	{
		FShot W;
		EDo Do = EDo::Rises;
		float T = 0, Steps = 0, Yaw = 0, Speed = 0, Life = 0, Rest = 0, Thinks = 0, Bites = 0;
		int32 Goal = 0;
		FVector At = FVector::ZeroVector, Up = FVector::UpVector;
		bool bTold = false, bTook = false, bShut = false, bGone = false;
		TArray<FLunch> Mouth;
		FPropMemo Memo;
		/** The model is made for a radius of 4 m. */
		float Size() const { return W.Radius / 400.f; }
		FTransform Place() const { return FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Up) * FPropArt::Facing(Yaw), At, FVector(Size())); }
	};
	TArray<FWalker> Walkers;

	/** From the art, at 30 a second: the plug pops on frame 5 of Rise. In Gulp he pulls them in from frame 8 to 13, the lips shut on 14 and he swallows on 28. In Leave he burps on 11, and the plug drops in on 36. */
	static constexpr float Pops = 4 / 30.f, Pulls = 7 / 30.f, Pulled = 12 / 30.f, Shuts = 13 / 30.f, Burps = 10 / 30.f, Plugs = 35 / 30.f;
	/** Walking looks right at this speed, for the size at level 5. Both in the art's own scale, so a bigger one takes bigger steps. In cm per second. */
	static constexpr float StepPace = 185.f;
	/** What he can reach with his mouth: this far ahead of his middle, and this wide around it. On the model's own scale, in cm. */
	static constexpr float MouthAhead = 230.f, MouthWide = 190.f;
	/** Its damage comes in small bites, so many seconds apart. */
	static constexpr float BiteEvery = 0.5f;
	/** How far it looks for a group, and how close together a group stands. In cm. */
	static constexpr float Sight = 3500.f, Group = 600.f;
	/** Degrees a second. The plug swings behind it, so it can't turn quickly. */
	static constexpr float TurnSpeed = 75.f;
	/** Below this share of a normal push somebody is too wide for the mouth. */
	static constexpr float WidePush = 0.6f;
	/** The pool is flat. This much higher it stays above small bumps. */
	static constexpr float Above = 6.f;

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber WalkSeconds = FTrickNumber(TEXT("WalkSeconds"), 9.f);
	static inline FTrickNumber WalkSpeed = FTrickNumber(TEXT("WalkSpeed"), 4.5f); // m/s
	static inline FTrickNumber WalkDamage = FTrickNumber(TEXT("WalkDamage"), 0.5f); // of the pool, as a share of the drain's. It works nearly all the time now
	static inline FTrickNumber LunchCount = FTrickNumber(TEXT("LunchCount"), 4.f); // surfers per bite
	static inline FTrickNumber LunchDamage = FTrickNumber(TEXT("LunchDamage"), 3.f); // of a bite, as a share of what the drain does in a second
	static inline FTrickNumber LunchPause = FTrickNumber(TEXT("LunchPause"), 1.5f); // s between two bites

	virtual TArray<FName> Pieces() const override { return { "Walkabout" }; }
	virtual void Clear() override { Walkers.Reset(); }

	/** Up they come, near somebody. There are never more at once than drains before. */
	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if ((List.IsEmpty() && !Always()) || Walkers.Num() >= W.Count) return false;
		for (int32 n = Walkers.Num(); n < W.Count; ++n)
		{
			for (int32 k = 0; k < 8; ++k)
			{
				const FSurfer* S = Any(List);
				FVector About = S ? S->Pos : CarAt() + Ahead() * W.Reach * 0.4f;
				if (S && FTricks::bWalkaboutAir && Crowd().InAir(*S)) About.Z = Floor(S->Flat(), About.Z);
				FVector P = About + Toward(Dice().FRandRange(0.f, 360.f)) * (W.Radius + Dice().FRandRange(0.f, 400.f));
				P.Z = Floor(FVector2f(P.X, P.Y), About.Z);
				// Not under the car, not on top of another one, and not down a cliff.
				if (FVector::Dist2D(P, CarAt()) < W.Radius + 300. || FMath::Abs(P.Z - About.Z) > 400.) continue;
				if (Walkers.ContainsByPredicate([&](const FWalker& O) { return FVector::Dist2D(O.At, P) < O.W.Radius + W.Radius; })) continue;
				FWalker N;
				N.W = W; N.At = P; N.Yaw = YawAlong(About - P); N.Goal = S ? S->Id : 0;
				Lies(N, 1.f);
				Walkers.Add(MoveTemp(N));
				Say("walkabout_rise", P);
				break;
			}
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		for (int32 k = 0; k < Walkers.Num(); ++k)
		{
			FWalker& N = Walkers[k];
			N.T += Dt;
			const float Long = ClipSeconds("Walkabout", ClipOf(N.Do));
			switch (N.Do)
			{
				case EDo::Rises:
					if (!N.bTold && N.T >= Pops) { N.bTold = true; Fx().Splash(N.At, 0.9f); Shake(N.At, 0.2f); }
					if (N.T >= Long) Next(N, EDo::Roams);
					break;
				case EDo::Roams:
				{
					Roam(N, Dt);
					// The drain's shot already includes Longer lasting and Professor Puddle.
					const float Duration = FTricks::bLongWalk && N.W.L && N.W.L->Seconds > 0.f ? N.W.Seconds / N.W.L->Seconds : 1.f;
					if (N.Life >= Tuned(WalkSeconds) * Duration || Level() == 0) { Next(N, EDo::Leaves); Say("walkabout_leave", N.At); }
					else if (N.Rest <= 0.f && Smells(N)) { Next(N, EDo::Gulps); Say("walkabout_gulp", N.At + Skyward(200)); }
					break;
				}
				case EDo::Gulps:
					if (!Eat(k, Dt)) return;
					if (Walkers[k].T >= Long) { Spit(Walkers[k]); Next(Walkers[k], EDo::Roams); Walkers[k].Rest = Tuned(LunchPause); }
					break;
				case EDo::Leaves:
					if (!N.bTold && N.T >= Burps) { N.bTold = true; Fx().Foam(N.At + Toward(N.Yaw) * 150. * N.Size(), 0.9f); }
					if (!N.bShut && N.T >= Plugs) { N.bShut = true; Fx().Splash(N.At, 0.5f); }
					N.bGone = N.T >= Long;
					break;
			}
			if (!Pool(k, Dt)) return;
		}
		Walkers.RemoveAll([](const FWalker& N) { return N.bGone; });
	}

	virtual void Draw() override
	{
		for (FWalker& N : Walkers)
		{
			const FName Clip = ClipOf(N.Do);
			const float Long = FMath::Max(ClipSeconds("Walkabout", Clip), 0.1f);
			Put("Walkabout", N.Place(), Clip, N.Do == EDo::Roams ? FMath::Fmod(N.Steps, Long) : FMath::Min(N.T, Long - 0.01f), &N.Memo);
			// A column of light shows from far away where he walks and how wide his pool is, and while he eats the water twists up into the air.
			const float Strong = FWeaponStage::Light(), Out = N.Do == EDo::Rises ? Eased(N.T / Long) : N.Do == EDo::Leaves ? 1.f - Eased(N.T / Long) : 1.f;
			if (Strong <= 0.f) continue;
			Fx().LightBeam(N.At, N.At + Skyward(1000.f * Out), N.W.Radius * 1.5f, Sea, 0.9f * Strong, FMath::Min(0.2f * Strong * Out, 0.6f));
			if (N.Do == EDo::Gulps) FWeaponStage::Spout(Fx(), N.At, N.W.Radius * 0.65f, 950.f * FMath::Sin(PI * FMath::Min(N.T / Long, 1.f)), Clock() * 4.f);
		}
	}

private:
	static FName ClipOf(EDo Do)
	{
		switch (Do)
		{
			case EDo::Rises: return "Walkabout_Rise";
			case EDo::Gulps: return "Walkabout_Gulp";
			case EDo::Leaves: return "Walkabout_Leave";
			default: return "Walkabout_Roam";
		}
	}
	/** All clips join the first frame of the walk. */
	static void Next(FWalker& N, EDo Do) { N.Do = Do; N.T = N.Steps = 0.f; N.bTold = N.bTook = N.bShut = false; }
	/** The middle of what he can reach with his mouth. */
	static FVector Reaches(const FWalker& N) { return N.At + Toward(N.Yaw) * MouthAhead * N.Size(); }
	static bool Fits(const FSurfer& S) { return S.Info->PushTaken >= WidePush; }

	/** Lies on the ground: the plane through four points around him, and never below the middle. Share is how much of the way it goes there. */
	void Lies(FWalker& N, float Share) const
	{
		const float Out = 250.f * N.Size();
		const FVector F = Toward(N.Yaw) * Out, R = Toward(N.Yaw + 90.f) * Out;
		const auto High = [&](const FVector& Off) { return (double)Floor(FVector2f(N.At.X + Off.X, N.At.Y + Off.Y), N.At.Z); };
		const double Front = High(F), Back = High(-F), Right = High(R), Left = High(-R), Middle = High(FVector::ZeroVector);
		const FVector Flat = (F / Out * ((Back - Front) / (2. * Out)) + R / Out * ((Left - Right) / (2. * Out)) + FVector::UpVector).GetSafeNormal();
		N.Up = FMath::Lerp(N.Up, Flat, Share).GetSafeNormal();
		N.At.Z = FMath::Lerp(N.At.Z, FMath::Max((Front + Back + Right + Left) * 0.25, Middle) + Above, (double)Share);
	}

	/** Slides on to the nearest thick group. */
	void Roam(FWalker& N, float Dt)
	{
		N.Life += Dt; N.Rest -= Dt; N.Thinks -= Dt;
		const FSurfer* S = Who(N.Goal);
		if (S && (S->bDead || FVector::Dist2D(S->Pos, N.At) > Sight * 1.3f)) S = nullptr;
		if (!S || N.Thinks <= 0.f)
		{
			N.Thinks = 1.5f;
			TArray<FSurfer*> List = Near(N.At, Sight, N.W);
			List.RemoveAll([this](const FSurfer* O) { return O->Mood == ESurferMood::Held || (Crowd().InAir(*O) ? !FTricks::bWalkaboutAir : !Fits(*O)); });
			S = Choose(List, 12, [&](const FSurfer& O)
			{
				// Whoever stands behind him is a long way around.
				const float Round1 = FMath::Abs(FMath::FindDeltaAngleDegrees(N.Yaw, YawAlong(O.Pos - N.At)));
				return 3.f * FMath::Min(Around(O.Flat(), Group), 8) - float(FVector::Dist2D(O.Pos, N.At)) / 100.f - Round1 / 12.f;
			});
			N.Goal = S ? S->Id : 0;
		}
		float Want = 0.f;
		if (S)
		{
			const FVector To = S->Pos - N.At;
			const float Off = FMath::FindDeltaAngleDegrees(N.Yaw, YawAlong(To));
			N.Yaw += FMath::Clamp(Off, -TurnSpeed * Dt, TurnSpeed * Dt);
			// Slower in a tight turn, and he stops with his mouth right in front of them.
			Want = Tuned(WalkSpeed) * 100.f * FMath::Clamp(1.4f - FMath::Abs(Off) / 90.f, 0.25f, 1.f) * FMath::Clamp((float(To.Size2D()) - MouthAhead * N.Size() * 0.6f) / 150.f, 0.f, 1.f);
		}
		N.Speed = FMath::FInterpTo(N.Speed, Want, Dt, 4.f);
		N.At += Toward(N.Yaw) * N.Speed * Dt;
		N.Steps += Dt * FMath::Max(N.Speed / (StepPace * N.Size()), 0.25f);
		Lies(N, FMath::Min(Dt * 6.f, 1.f));
		Hum("walkabout_loop", N.At);
	}

	/** Somebody is right in front of his mouth. */
	bool Smells(const FWalker& N) const
	{
		return Near(Reaches(N), MouthWide * N.Size() * 0.8f, N.W).ContainsByPredicate([this](const FSurfer* S) { return !Crowd().InAir(*S) && CanGrab(*S) && Fits(*S) && S->Mood != ESurferMood::Fly; });
	}

	/** Opens wide, pulls them in, snaps shut and chews. False if that ended the round. */
	bool Eat(int32 k, float Dt)
	{
		FWalker& N = Walkers[k];
		N.Life += Dt;
		// He leans into it.
		N.Speed = N.T < Shuts ? Tuned(WalkSpeed) * 50.f : 0.f;
		N.At += Toward(N.Yaw) * N.Speed * Dt;
		Lies(N, FMath::Min(Dt * 6.f, 1.f));
		if (N.T < Pulls) return true;
		const float Long = ClipSeconds("Walkabout", "Walkabout_Gulp");
		if (!N.bTook)
		{
			N.bTook = true;
			const int32 Most = FMath::RoundToInt(Tuned(LunchCount));
			for (FSurfer* S : Near(Reaches(N), MouthWide * N.Size(), N.W))
			{
				if (N.Mouth.Num() >= Most) break;
				if (Crowd().InAir(*S) || !Fits(*S) || S->Mood == ESurferMood::Fly || !Grab(*S, Long - Pulls + 0.4f, ESurferClip::Dropped)) continue;
				N.Mouth.Add({ S->Id, S->Pos });
			}
		}
		// A surfer's middle goes to the middle of the mouth.
		const FVector Inside = N.Place().TransformPosition(Spot("Walkabout", "mouth", "Walkabout_Gulp", N.T).GetLocation()) - Skyward(80);
		const float U = FMath::Clamp((N.T - Pulls) / (Pulled - Pulls), 0.f, 1.f);
		for (const FLunch& L : N.Mouth)
		{
			FSurfer* S = Who(L.Id);
			if (!S || S->bDead || S->Mood != ESurferMood::Held) continue;
			S->Pos = FMath::Lerp(L.From, Inside, U * U);
			S->Yaw += Dt * 500.f;
			if (N.T >= Shuts) S->FlatUntil = Now() + 0.2; // nobody sees them in there
		}
		if (N.bShut || N.T < Shuts) return true;

		// Snap.
		N.bShut = true;
		Fx().Foam(Inside, 0.7f);
		Shake(Inside, 0.3f);
		TArray<int32> Bitten;
		for (const FLunch& L : N.Mouth) Bitten.Add(L.Id);
		// Whoever is too wide for it gets the bite, but stays outside.
		for (const FSurfer* S : Near(Reaches(N), MouthWide * N.Size(), N.W)) if (!Fits(*S)) Bitten.AddUnique(S->Id);
		const FShot W = N.W;
		const FVector Way = Toward(N.Yaw);
		for (const int32 Id : Bitten)
		{
			FSurfer* S = Who(Id);
			if (!S || S->bDead) continue;
			FBlow Blow; Blow.End = ESurferClip::Spun; Blow.Kick = Skyward(200); Blow.bAlone = true;
			if (!Fits(*S)) Blow.Kick = Way * 300. + Skyward(500);
			else S->FlatUntil = Now() + 3.; // whoever this beats is never seen again
			Wound(*S, W.Damage * Tuned(LunchDamage), W, Blow);
			if (!Walkers.IsValidIndex(k)) return false;
		}
		return true;
	}

	/** Swallowed. Whoever survived that comes out again, dizzy, and forgets about the car. */
	void Spit(FWalker& N) const
	{
		const FVector Out = Reaches(N) + Skyward(120.f * N.Size());
		for (const FLunch& L : N.Mouth)
		{
			FSurfer* S = Who(L.Id);
			if (!S || S->bDead || S->Mood != ESurferMood::Held) continue;
			S->FlatUntil = 0;
			S->Pos = Out;
			S->AngryUntil = 0;
			Release(*S, Toward(N.Yaw + Dice().FRandRange(-40.f, 40.f)) * Dice().FRandRange(500.f, 750.f) + Skyward(Dice().FRandRange(550.f, 800.f)));
		}
		if (N.Mouth.Num()) Fx().Splash(Out, 0.5f);
		N.Mouth.Reset();
	}

	/** Whoever stands in the water gets hurt and slowed, like in the drain. False if that ended the round. */
	bool Pool(int32 k, float Dt)
	{
		FWalker& N = Walkers[k];
		if (N.Do == EDo::Leaves || (N.Do == EDo::Rises && N.T < Pops)) return true;
		N.Bites += Dt;
		if (N.Bites < BiteEvery) return true;
		N.Bites -= BiteEvery;
		const FShot W = N.W; const FVector Middle = N.At;
		for (FSurfer* S : Near(Middle, W.Radius, W))
		{
			if (S->bDead || S->Mood == ESurferMood::Held || (!FTricks::bWalkaboutAir && Crowd().InAir(*S))) continue;
			FBlow Blow; Blow.End = ESurferClip::Spun; Blow.Kick = (Middle - S->Pos).GetSafeNormal2D() * 250. + Skyward(420);
			Strike(*S, W.Damage * Tuned(WalkDamage) * BiteEvery, W, Blow);
			if (!Walkers.IsValidIndex(k)) return false;
		}
		return true;
	}
};
