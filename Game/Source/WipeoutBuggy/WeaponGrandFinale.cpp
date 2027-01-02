#include "TripArms.h"

/**
 * Grand finale: moving day and the disco ball. The piano lands on its feet for once and plays. Everybody comes closer and dances, and every beat goes through the whole audience.
 *
 * Its effect, Bring the House Down: with the last note the disco ball falls on the piano. It's the biggest single hit of them all.
 */
class FGrandFinaleAct : public FTripArmAct
{
	struct FConcert { FShot W; FVector At = FVector::ZeroVector; float T = 0, Next = 0, Pulse = 0; int32 Beat = 0, Lure = 0; bool bDown = false; FPropMemo Piano, Ball; };
	TArray<FConcert> Concerts;
	FPropMemo Carried;
	static constexpr float FallFor = 0.7f, EndFor = 0.45f;
	static constexpr int32 Most = 3;

public:
	virtual TArray<FName> Pieces() const override { return { "Piano", "DiscoBall" }; }
	virtual void Forget() override { Concerts.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || Concerts.Num() >= Most) return false;
		const FVector Mid = Thickest(W.Reach, W.Radius, W, 12, FallFor);
		if (Mid.IsZero() && !Always()) return false;
		FConcert C; C.W = W; C.At = Grounded(Mid.IsZero() ? CarAt() + Ahead() * 1700. : Mid);
		Concerts.Add(C);
		Say("trip_move_falls", C.At, 1.f, 1.2f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0) { for (FConcert& C : Concerts) if (C.Lure) Crowd().StopAttracting(C.Lure); Forget(); return; }
		for (int32 i = Concerts.Num() - 1; i >= 0; --i)
		{
			FConcert& C = Concerts[i];
			C.T += Dt; C.Pulse = FMath::Max(C.Pulse - Dt * 4.f, 0.f);
			if (C.T < FallFor) continue;
			const FShot W = C.W; const FVector At = C.At;
			if (!C.bDown)
			{
				C.bDown = true; C.Next = 0.3f;
				FAttraction A; A.Kind = "Concert"; A.At = At; A.Reach = W.Radius * 0.0165f; A.Ring = 3.5f; A.Holds = 60; A.Speed = 1.6f; A.Stay = W.Seconds; A.Rest = 3.f; A.Walk = W.Seconds; A.bHunters = true; A.Clip = ESurferClip::DanceTwist;
				C.Lure = Crowd().Attract(MoveTemp(A));
				Say("trip_finale_lands", At); Shake(At, 0.4f);
				if (!Blast(At, W.Radius * 0.5f, W.Damage * 1.5f, W, Sun)) return;
				continue;
			}
			if (C.T > FallFor + W.Seconds + (EffectOn() ? EndFor : 0.f))
			{
				Crowd().StopAttracting(C.Lure);
				Concerts.RemoveAtSwap(i);
				if (!EffectOn()) continue;
				Say("trip_finale_end", At); Shake(At, 0.7f); Fx().Confetti(At + Skyward(260), 40);
				for (int32 k = 0; k < 4; ++k) Fx().Ring(At, Far(TEXT("Metres")) * (0.4f + 0.2f * k), FWeaponStage::Disco(k), 0.35f + 0.1f * k);
				if (!Blast(At, Far(TEXT("Metres")), W.Damage * Effect(TEXT("Damage")), W, Pinky, 950.f, 1100.f)) return;
				continue;
			}
			Hum("disco_loop", At, 0.35f); // the piano plays the tune
			if (C.T > FallFor + W.Seconds || !Every(C.Next, Dt, W.L->Seconds / FMath::Max(W.Count, 1))) continue; // who lasts longer plays more beats
			++C.Beat; C.Pulse = 1.f;
			// G, G, C, G, D, C, D and the low D, which wants to go home: to the last chord.
			static constexpr int32 Riff[8] = { 0, 0, 5, 0, 7, 5, 7, -5 };
			Say("trip_finale_beat", At, 1.f, FMath::Pow(2.f, Riff[(C.Beat - 1) % 8] / 12.f));
			Fx().Ring(At, W.Radius, FWeaponStage::Disco(C.Beat), 0.34f);
			if (!Smack(At, W.Radius, W.Damage, W, [](const FSurfer& S) { FBlow Blow; Blow.End = ESurferClip::Loud; Blow.Kick = Skyward(330); Blow.bAlone = true; return Blow; })) return;
		}
	}

	virtual void Draw() override
	{
		OnCar("Piano", 0.2f, 0.f, Carried);
		for (FConcert& C : Concerts)
		{
			const float U = FMath::Clamp(C.T / FallFor, 0.f, 1.f), End = FMath::Clamp((C.T - FallFor - C.W.Seconds) / EndFor, 0.f, 1.f), Look = C.W.Look;
			const float Hop = C.Pulse * 45.f;
			Put("Piano", FTransform(FPropArt::Facing(YawAlong(CarAt() - C.At) + 8.f * FMath::Sin(C.Beat * 2.f)) * FQuat(FVector::ForwardVector, 0.1f * C.Pulse * (C.Beat % 2 ? 1.f : -1.f) + (1.f - U) * 1.2f), C.At + Skyward(112.f * Look + Hop + 2800.f * (1.f - U * U)), FVector(1.55f * Look)), NAME_None, 0.f, &C.Piano, 1.f, 0.15f * C.Pulse);
			if (!C.bDown) { Fx().Disc(Grounded(C.At, 12.f), C.W.Radius * 0.5f, Fiery, 0.35f * U); continue; }
			// The floor: coloured fields that change with every beat.
			for (int32 k = 0; k < 8; ++k)
			{
				const FVector P = Grounded(C.At + Toward(45.f * k + 6.f * C.Beat) * C.W.Radius * 0.66f, 11.f);
				Fx().Disc(P, C.W.Radius * 0.27f, FWeaponStage::Disco(k + C.Beat), 0.45f + 0.35f * C.Pulse, OnSlope(P, 0.f));
				FWeaponStage::Spot(Fx(), P, C.W.Radius * 0.27f, 900.f * (k % 2 ? 1.f : 0.6f), FWeaponStage::Disco(k + C.Beat));
			}
			Fx().Disc(Grounded(C.At, 9.f), C.W.Radius, FWeaponStage::Disco(C.Beat), 0.14f + 0.12f * C.Pulse);
			if (EffectOn())
			{
				const float High = FMath::Lerp(700.f, 240.f, End * End), In = FMath::Clamp((C.T - FallFor) / 0.4f, 0.05f, 1.f);
				Put("DiscoBall", FTransform(FRotator(0, Clock() * 90.f, 0), C.At + Skyward(High), FVector(1.6f * Look * In)), "Disco_Party", FMath::Fmod(Clock(), FMath::Max(ClipSeconds("DiscoBall", "Disco_Party"), 0.1f)), &C.Ball, 1.f, 0.2f);
				if (End > 0.f) Fx().Disc(Grounded(C.At, 15.f), Far(TEXT("Metres")), Pinky, 0.3f * End);
			}
		}
	}
};

static TTripArm<FGrandFinaleAct> GrandFinale(TEXT("GrandFinale"), TEXT("Beats"));
static FMergeEffect GrandFinaleEffect(TEXT("GrandFinale"), TEXT("Bring the House Down"));
