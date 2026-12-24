#include "FxField.h"
#include "WeaponJoyride.h"
#include "WeaponStage.h"

/**
 * UFO: an alien on holiday who found the best claw machine in the galaxy. Saucers leave the arcade machine on the car, stop at random places and stay there.
 * Each one waits for somebody to come by, takes the strongest, and drops them on whoever is next to them. The claw never holds.
 */
class FUfoAct : public FWeaponAct
{
	enum class EStep : uint8 { Come, Look, Grab, Lift, Drop, Leave, Gone };
	/** One saucer. T counts the seconds of its current step. */
	struct FSaucer
	{
		FShot W;
		/** Where it hovers. Home is the ground below its place, Let and Lands are the start and the end of the fall. */
		FVector From, At, Home, Let, Lands;
		int32 Target = 0;
		EStep Step = EStep::Come;
		float T = 0, Yaw = 0, Waited = 0, Fall = 0.45f;
		bool bOpen = false, bDown = false;
		FPropMemo Memo;
	};
	TArray<FSaucer> Saucers;
	/** More than these still do their damage, but unseen. */
	static constexpr int32 MostSeen = 8;
	/** From the art: the small saucer leaves the machine on frame 13, the claw closes on frame 14 and opens on frame 6, at 24 a second. */
	static constexpr float Starts = 12 / 24.f, Closes = 13 / 24.f, Opens = 5 / 24.f, Flight = 0.6f, Patience = 5.f;
	static inline const FLinearColor Alien = FLinearColor(0.35f, 1.f, 0.3f);

public:
	virtual TArray<FName> Pieces() const override { return { "UFO" }; }
	virtual FPartClips Part() const override { return { TEXT("Arcade_Idle"), TEXT("Arcade_Fire"), 1.f }; }
	virtual void Clear() override { Saucers.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const FVector Machine = PartPlace().TransformPosition(FVector(0, 0, 80));
		for (int32 i = 0; i < W.Count; ++i)
		{
			// Any place will do, as long as somebody is near it.
			const FSurfer* S = Any(List);
			if (S && S->bDead) continue;
			const FVector Middle = S ? Lead(*S, Starts + Flight) : CarAt() + Toward(Dice().FRandRange(0.f, 360.f)) * W.Reach * 0.5f;
			if (S && Saucers.Num() >= MostSeen)
			{
				const FVector Where = S->Pos;
				Bump(Where, W, 0);
				if (Crowd().Surfers.IsEmpty()) return true; // that hit ended the round
				continue;
			}
			FSaucer U;
			U.W = W;
			U.Home = Middle + Toward(Dice().FRandRange(0.f, 360.f)) * Dice().FRandRange(0.f, W.Radius * 1.5f);
			U.Home.Z = Floor(FVector2f(U.Home.X, U.Home.Y), Middle.Z);
			U.From = U.At = Machine; U.T = -Starts - 0.12f * i; U.Yaw = YawAlong(U.Home - Machine);
			Saucers.Add(MoveTemp(U));
		}
		Say("ufo_fire", Machine);
		return true;
	}

	virtual void Move(float Dt) override
	{
		float Best = MAX_flt; FVector Closest = CarAt();
		for (int32 k = 0; k < Saucers.Num(); ++k)
		{
			FSaucer& U = Saucers[k];
			U.T += Dt;
			if (U.T < 0.f) { U.From = U.At = PartPlace().TransformPosition(FVector(0, 0, 80)); continue; }
			if (const float D = FVector::DistSquared(U.At, CarAt()); D < Best) { Best = D; Closest = U.At; }
			U.Yaw += FMath::FindDeltaAngleDegrees(U.Yaw, YawAlong(CarAt() - U.At)) * FMath::Min(Dt * 3.f, 1.f); // he likes to be watched
			FSurfer* S = Who(U.Target);
			const FVector Above = U.Home + Skyward(High(U));
			switch (U.Step)
			{
			case EStep::Come:
			{
				const float A = Eased(U.T / Flight);
				U.At = FMath::Lerp(U.From, Above, A) + Skyward(260.f * FMath::Sin(A * PI));
				if (U.T >= Flight) Next(U, EStep::Look);
				break;
			}
			case EStep::Look:
				U.At = FMath::VInterpTo(U.At, Above, Dt, 4.f);
				U.Waited += Dt;
				if (const FSurfer* Prey = Strongest(U)) { U.Target = Prey->Id; Next(U, EStep::Grab); Say("ufo_grab", Prey->Pos); }
				else if (U.Waited > Patience) Next(U, EStep::Leave);
				break;
			case EStep::Grab:
			{
				if (!S) { U.Target = 0; Next(U, EStep::Look); break; }
				// Over its prey just in time for the claw to close around the head
				const FVector To = Lead(*S, FMath::Max(Closes - U.T, 0.f));
				U.At = FMath::VInterpTo(U.At, FVector(To.X, To.Y, S->Pos.Z + High(U)), Dt, 11.f);
				if (U.T < Closes) break;
				U.Step = EStep::Lift; // the same clip goes on, so the clock does too
				if (Catch(*S, U.W.L->StopSeconds + Opens + 1.2f, ESurferClip::Dropped)) break;
				// Too heavy, or not in the mood. It still hurts.
				U.Target = 0;
				Next(U, EStep::Leave);
				const FShot W = U.W; const FVector Where = S->Pos;
				Bump(Where, W, 0);
				if (!Saucers.IsValidIndex(k)) return;
				break;
			}
			case EStep::Lift:
				if (!S || S->Mood != ESurferMood::Held) { U.Target = 0; Next(U, EStep::Leave); break; }
				U.At = FMath::VInterpTo(U.At, Above + FVector(FMath::Sin(U.T * 5.f), FMath::Cos(U.T * 4.f), 0) * 25.f, Dt, 3.f);
				Hang(U, *S);
				if (U.T >= Closes + U.W.L->StopSeconds) { Next(U, EStep::Drop); Say("ufo_drop", S->Pos); }
				break;
			case EStep::Drop:
				if (S && S->Mood == ESurferMood::Held && !U.bDown)
				{
					if (U.T < Opens) { Hang(U, *S); break; }
					if (!U.bOpen) { U.bOpen = true; U.Let = S->Pos; Aim(U); }
					const float A = FMath::Min((U.T - Opens) / U.Fall, 1.f);
					S->Pos = FMath::Lerp(U.Let, U.Lands, A);
					S->Pos.Z = FMath::Lerp(U.Let.Z, U.Lands.Z, A * A) + (Throws(U.W) ? 160.f * FMath::Sin(A * PI) : 0.f);
					S->Yaw += Dt * 300.f;
					if (A < 1.f) break;
					U.bDown = true;
					const FShot W = U.W; const FVector Where = U.Lands; const int32 Id = U.Target;
					Bump(Where, W, Id);
					if (!Saucers.IsValidIndex(k)) return;
					break;
				}
				if (U.T >= ClipSeconds("UFO", "UFO_Drop")) Next(U, EStep::Leave);
				break;
			case EStep::Leave:
				U.At += (Skyward(900.f) + Toward(U.Yaw + 90.f) * 700.f) * (Dt * FMath::Min(U.T * 4.f, 2.5f));
				if (U.T >= 0.8f) U.Step = EStep::Gone;
				break;
			default: break;
			}
		}
		Saucers.RemoveAll([](const FSaucer& U) { return U.Step == EStep::Gone; });
		if (Best < MAX_flt) Hum("ufo_hover_loop", Closest);
	}

	virtual void Draw() override
	{
		for (FSaucer& U : Saucers)
		{
			if (U.T < 0.f) continue;
			float Grow = 1.f;
			if (U.Step == EStep::Come) Grow = 0.2f + 0.8f * Eased(U.T / Flight); // it was a toy a moment ago
			if (U.Step == EStep::Leave) Grow = 1.f - Eased(U.T / 0.8f);
			if (Grow <= 0.02f) continue;
			FName Clip; float Time;
			Moves(U, Clip, Time);
			FTransform Tf = Place(U);
			Tf.SetScale3D(Tf.GetScale3D() * Grow);
			Put("UFO", Tf, Clip, Time, &U.Memo);
			// The light on the ground shows whom the landing will hit.
			if (U.Step == EStep::Come || U.Step == EStep::Leave || U.bDown) continue;
			const FVector Below = U.bOpen ? U.Lands : FVector(U.At.X, U.At.Y, Floor(FVector2f(U.At.X, U.At.Y), U.Home.Z));
			Fx().Disc(Below, U.W.Radius, Alien, 0.3f + 0.08f * FMath::Sin(Clock() * 9.f));
			FWeaponStage::Ray(Fx(), Below, U.At, U.W.Radius * 1.1f, Alien);
		}
	}

private:
	static void Next(FSaucer& U, EStep Step) { U.Step = Step; U.T = 0.f; }
	/** From level 5 on they are thrown instead of dropped. */
	static bool Throws(const FShot& W) { return W.L->Level >= 5; }
	/** The model is made for the 2.5 m of level 1. */
	static float SizeOf(const FSaucer& U) { return U.W.Radius / 250.f * U.W.Look; }
	/** So high that the claw just reaches somebody's head. */
	float High(const FSaucer& U) const
	{
		const float Low = -Spot("UFO", "UFO_Grip", "UFO_Grab", Closes).GetLocation().Z;
		return 165.f + (Low > 1.f ? Low : 370.f) * SizeOf(U);
	}
	FTransform Place(const FSaucer& U) const { return FTransform(FPropArt::Facing(U.Yaw), U.At, FVector(SizeOf(U))); }

	/** What the model plays right now. */
	void Moves(const FSaucer& U, FName& Clip, float& Time) const
	{
		Clip = "UFO_Hover"; Time = Clock() + U.Home.X * 0.01f;
		if (Time < 0.f) Time = -Time;
		if (U.Step == EStep::Drop) { Clip = "UFO_Drop"; Time = U.T; return; }
		if (U.Step != EStep::Grab && U.Step != EStep::Lift) return;
		const float Long = ClipSeconds("UFO", "UFO_Grab");
		if (U.T < Long) { Clip = "UFO_Grab"; Time = U.T; }
		else { Clip = "UFO_Carry"; Time = FMath::Fmod(U.T - Long, ClipSeconds("UFO", "UFO_Carry")); }
	}

	/** Its taste: the strongest one within reach of its claw, and nobody another saucer is after. Whoever can't be lifted again yet comes last. */
	const FSurfer* Strongest(const FSaucer& U) const
	{
		TArray<FSurfer*> List = Near(FVector2f(U.Home.X, U.Home.Y), U.W.Radius * 2.f, U.W);
		List.RemoveAll([this](const FSurfer* S)
		{
			return S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || Saucers.ContainsByPredicate([S](const FSaucer& O) { return O.Target == S->Id; });
		});
		return Choose(List, 400, [this](const FSurfer& O) { return O.Health * (Crowd().CanStop(O) ? 1.f : 0.1f); });
	}

	/** Head in the claw. The clip turns around the middle of the body, and the crowd adds that height by itself. */
	void Hang(const FSaucer& U, FSurfer& S) const
	{
		FName Clip; float Time;
		Moves(U, Clip, Time);
		S.Pos = Place(U).TransformPosition(Spot("UFO", "UFO_Grip", Clip, Time).GetLocation()) - Skyward(165.f * S.Size);
		S.Yaw = U.Yaw;
	}

	/** Where the fall ends: on somebody else, if there is anybody. */
	void Aim(FSaucer& U) const
	{
		const FVector2f Below(U.Let.X, U.Let.Y);
		const bool bThrow = Throws(U.W);
		U.Fall = bThrow ? 0.6f : 0.45f;
		TArray<FSurfer*> List = Near(Below, U.W.Radius * (bThrow ? 4.f : 2.f), U.W);
		List.RemoveAll([&U](const FSurfer* S) { return S->Id == U.Target || S->Mood == ESurferMood::Held; });
		// Dropped on the closest one, thrown into the thickest crowd
		const FSurfer* S = Choose(List, bThrow ? 12 : 400, [&](const FSurfer& O) { return bThrow ? (float)Around(O.Flat(), U.W.Radius) : -FVector2f::DistSquared(O.Flat(), Below); });
		U.Lands = S ? Lead(*S, U.Fall) : U.Let;
		U.Lands.Z = Floor(FVector2f(U.Lands.X, U.Lands.Y), S ? S->Pos.Z : U.Home.Z);
	}

	/** Somebody lands on the others. Dropped is the one who fell, or 0. */
	void Bump(const FVector& Where, const FShot& W, int32 Dropped) const
	{
		if (FSurfer* S = Who(Dropped))
		{
			FBlow Blow; Blow.End = ESurferClip::Dropped; Blow.Kick = Toward(Dice().FRandRange(0.f, 360.f)) * 160. + Skyward(420);
			Release(*S, Blow.Kick);
			Wound(*S, W.Damage, W, Blow);
		}
		for (FSurfer* S : Near(FVector2f(Where.X, Where.Y), W.Radius, W))
		{
			if (S->Id == Dropped) continue;
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - Where).GetSafeNormal2D() * 450. + Skyward(Dice().FRandRange(550.f, 800.f));
			Strike(*S, W.Damage, W, Blow);
		}
		Fx().Foam(Where, 1.1f);
		Fx().Ring(Where, W.Radius, Alien, 0.35f);
	}
};

static TWeaponAct<TEvolvingAct<FUfoAct, FJoyrideAct>> UfoWeapon(TEXT("UFO"), TEXT("Saucers"));

static FTunePageMaker JoyrideLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("UFO, Joyride: aliens at once"), TEXT(""), TEXT("UFO"), FJoyrideAct::Most, 1, 1, 9, 0);
	FTricks::Line(P, TEXT("UFO, Joyride: how fast they fly"), TEXT("m/s"), TEXT("UFO"), FJoyrideAct::Pace, 1, 5, 35, 0);
	FTricks::Line(P, TEXT("UFO, Joyride: tips the net out after"), TEXT("s"), TEXT("UFO"), FJoyrideAct::TipAfter, 0.2, 1.6, 4.4, 1);
	FTricks::Line(P, TEXT("UFO, Joyride: surfers in a net"), TEXT(""), TEXT("UFO"), FJoyrideAct::Room, 1, 1, 6, 0);
	FTricks::Line(P, TEXT("UFO, Joyride: how wide it hits where somebody lands"), TEXT("times"), TEXT("UFO"), FJoyrideAct::Splash, 0.1, 0.5, 3, 1);
}, FTricks::Shown);
