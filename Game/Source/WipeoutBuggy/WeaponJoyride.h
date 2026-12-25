#pragma once

#include "WeaponTrick.h"

/**
 * Joyride, the mini evolution of the UFO. The claw never held anything, so he bought a net, and a convertible.
 * He roams, drags the net through one group after the other, and tips everybody out over the next one.
 */
class FJoyrideAct : public FTrickAct
{
	enum class EStep : uint8 { Come, Roam, Seek, Scoop, Carry, Tip, Leave, Gone };
	struct FGuest { int32 Id = 0; FVector From; float In = 0; };
	/** One alien on tour. T counts the seconds of his current step. */
	struct FRider
	{
		FShot W;
		FVector At, From, Way = FVector::ZeroVector;
		int32 Target = 0, Tries = 0, Out = 0;
		EStep Step = EStep::Come;
		float T = 0, Yaw = 0, Lap = 0;
		/** When the first one of today's net got in. */
		double First = 0;
		/** A shot he hasn't delivered yet. */
		bool bJob = true;
		TArray<FGuest> Net;
		TArray<int32> Touched;
		FPropMemo Memo;
	};
	struct FFaller { FShot W; int32 Id = 0; FVector From, To; float T = 0; bool bDown = false; };
	TArray<FRider> Riders;
	TArray<FFaller> Fallers;
	/** Shots that fired while all riders were busy, waiting for the next rider to come free. */
	TArray<FShot> Pending;

	/** From the art, at 30 a second: the ring drags through the group on frames 10 to 20 of Scoop, about 2.8 m behind the saucer. In Tip everybody is out between frames 14 and 24, one every two. */
	static constexpr float RingFrom = 9 / 30.f, RingTo = 19 / 30.f, RingBehind = 280.f, TipFrom = 13 / 30.f, TipEvery = 2 / 30.f;
	static constexpr float Height = 580.f, Arrive = 0.7f, Vanish = 0.8f, FallTime = 0.6f;
	static constexpr int32 Seats = 6, QueueCap = 8;
	static inline const FLinearColor Alien = FLinearColor(0.35f, 1.f, 0.3f);

public:
	static inline FTrickNumber Most = FTrickNumber(TEXT("Riders"), 3.f);
	static inline FTrickNumber Pace = FTrickNumber(TEXT("Pace"), 12.f);
	static inline FTrickNumber TipAfter = FTrickNumber(TEXT("TipAfter"), 4.2f);
	/** A shot does as much as all the drops of one at level 5, times Worth, shared out among whoever is actually in the net. */
	static inline FTrickNumber Worth = FTrickNumber(TEXT("Worth"), 1.15f);
	static inline FTrickNumber Room = FTrickNumber(TEXT("Room"), Seats);
	/** How wide it hits where somebody comes down, next to the light of level 5. */
	static inline FTrickNumber Splash = FTrickNumber(TEXT("Splash"), 1.5f);

	virtual TArray<FName> Pieces() const override { return { "Joyride" }; }
	virtual void Clear() override { Riders.Reset(); Fallers.Reset(); Pending.Reset(); }

	/** A shot is one round trip: somebody who is back already flies it, one more comes along, or it queues until a rider is free. */
	virtual bool Fire(const FShot& W) override
	{
		if (Near(CarFlat(), W.Reach, W).IsEmpty() && !Always()) return false;
		const FVector Machine = PartPlace().TransformPosition(FVector(0, 0, 80));
		if (FRider* U = Riders.FindByPredicate([](const FRider& O) { return O.Step == EStep::Roam && !O.bJob; }))
		{
			U->W = W; U->bJob = true; U->Tries = 0;
			return true;
		}
		if (Riders.Num() >= FMath::RoundToInt(Tuned(Most)))
		{
			if (Pending.Num() < QueueCap) Pending.Add(W);
			else Pending.Last().Damage += W.Damage;
			return true;
		}
		FRider U;
		U.W = W; U.From = U.At = Machine; U.Lap = 137.f * Riders.Num(); U.Yaw = YawAlong(Ahead());
		Riders.Add(MoveTemp(U));
		Say("ufo_fire", Machine);
		return true;
	}

	virtual void Move(float Dt) override
	{
		float Best = MAX_flt; FVector Closest = CarAt();
		for (int32 k = 0; k < Riders.Num(); ++k)
		{
			FRider& U = Riders[k];
			U.T += Dt;
			if (const float D = FVector::DistSquared(U.At, CarAt()); D < Best) { Best = D; Closest = U.At; }
			U.Net.RemoveAll([this](const FGuest& G) { const FSurfer* S = Who(G.Id); return !S || S->Mood != ESurferMood::Held; });
			const float Speed = Tuned(Pace) * 100.f, Age = U.Net.IsEmpty() ? 0.f : float(Now() - U.First);
			FVector Want = FVector::ZeroVector;
			float Eager = 4.f;
			switch (U.Step)
			{
			case EStep::Come:
			{
				const float A = Eased(U.T / Arrive);
				U.At = FMath::Lerp(U.From, CarAt() + Skyward(High(U)), A);
				if (U.T >= Arrive) Next(U, EStep::Roam);
				continue;
			}
			case EStep::Roam:
			{
				if (!IsOn()) { Next(U, EStep::Leave); break; }
				if (!U.bJob && !Pending.IsEmpty()) { U.W = Pending[0]; Pending.RemoveAt(0); U.bJob = true; U.Tries = 0; }
				if (U.bJob && Pick(U, false)) { Next(U, EStep::Seek); break; }
				if (U.bJob && U.T > 1.5f) U.bJob = false; // nobody there. The next shot asks again
				// Circles around the car until somebody shows up
				const FVector To = CarAt() + Toward(Clock() * 40.f + U.Lap) * 1100. - U.At;
				Want = To.GetSafeNormal2D() * FMath::Min(float(To.Size2D()) * 1.5f, 6000.f);
				break;
			}
			case EStep::Seek:
			{
				const FSurfer* S = Who(U.Target);
				if (!U.Net.IsEmpty() && Age > FMath::Min(Tuned(TipAfter), LongestHold) - 1.6f) { ToTheNext(U); break; }
				if (!S || U.T > 4.f)
				{
					if (++U.Tries < 4 && Pick(U, false)) U.T = 0.f;
					else if (!U.Net.IsEmpty()) ToTheNext(U);
					else { U.bJob = false; Next(U, EStep::Roam); }
					break;
				}
				const FVector To = Lead(*S, 0.5f) - U.At;
				Want = To.GetSafeNormal2D() * Speed;
				// So that the ring, not the saucer, is over them in the middle of the sweep
				if (To.Size2D() > Speed * (RingFrom + RingTo) * 0.5f - RingBehind * U.W.Look) break;
				U.Way = Want.IsNearlyZero() ? Toward(U.Yaw) * Speed : Want;
				U.Touched.Reset();
				Next(U, EStep::Scoop);
				Say("joyride_scoop", S->Pos);
				break;
			}
			case EStep::Scoop:
				Want = U.Way;
				if (U.T >= RingFrom && U.T <= RingTo)
				{
					Sweep(k);
					if (!Riders.IsValidIndex(k)) return;
				}
				if (U.T < ClipSeconds("Joyride", "Joyride_Scoop")) break;
				if (U.Net.Num() < Fits() && Age < 1.6f && ++U.Tries < 4 && Pick(U, false)) Next(U, EStep::Seek); // room for one more group
				else if (!U.Net.IsEmpty()) ToTheNext(U);
				else { U.bJob = false; Next(U, EStep::Roam); }
				break;
			case EStep::Carry:
			{
				if (U.Net.IsEmpty()) { U.bJob = false; Next(U, EStep::Roam); break; }
				const FSurfer* S = Who(U.Target);
				if (!S && Pick(U, true)) S = Who(U.Target);
				const FVector To = S ? Lead(*S, 0.8f) - U.At : FVector::ZeroVector;
				Want = To.GetSafeNormal2D() * Speed * 1.25f;
				if (S && To.Size2D() > Speed * 0.3f && Age < FMath::Min(Tuned(TipAfter), LongestHold - 1.6f)) break;
				// However many are in there, a full net and a half empty one are worth the same shot.
				U.W.Damage *= Tuned(Worth) * U.W.Count / FMath::Max((float)U.Net.Num(), 1.f);
				U.Out = 0;
				Next(U, EStep::Tip);
				Say("joyride_tip", U.At);
				break;
			}
			case EStep::Tip:
				Eager = 7.f; // brakes
				while (!U.Net.IsEmpty() && U.T >= TipFrom + TipEvery * U.Out) { LetFall(U); ++U.Out; }
				if (U.T >= ClipSeconds("Joyride", "Joyride_Tip")) { U.bJob = false; Next(U, EStep::Roam); }
				break;
			case EStep::Leave:
				U.At += (Skyward(900.f) + Toward(U.Yaw) * 900.f) * (Dt * FMath::Min(U.T * 4.f, 2.5f));
				if (U.T >= Vanish) U.Step = EStep::Gone;
				continue;
			default: continue;
			}
			U.Way = FMath::VInterpTo(U.Way, Want, Dt, Eager);
			U.At += U.Way * Dt;
			U.At.Z = FMath::FInterpTo(float(U.At.Z), Floor(FVector2f(U.At.X, U.At.Y), U.At.Z - High(U)) + High(U), Dt, 4.f);
			if (U.Way.Size2D() > 150.) U.Yaw += FMath::FindDeltaAngleDegrees(U.Yaw, YawAlong(U.Way)) * FMath::Min(Dt * 5.f, 1.f);
			Seat(U, Dt);
		}
		Riders.RemoveAll([](const FRider& U) { return U.Step == EStep::Gone; });
		if (Best < MAX_flt) Hum("joyride_loop", Closest);

		for (int32 k = 0; k < Fallers.Num(); ++k)
		{
			FFaller& F = Fallers[k];
			F.T += Dt;
			FSurfer* S = Who(F.Id);
			if (!S || S->Mood != ESurferMood::Held) { F.bDown = true; continue; }
			const float A = FMath::Min(F.T / FallTime, 1.f);
			S->Pos = FMath::Lerp(F.From, F.To, A);
			S->Pos.Z = FMath::Lerp(F.From.Z, F.To.Z, A * A) + 110.f * FMath::Sin(A * PI);
			S->Yaw += Dt * 300.f;
			if (A < 1.f) continue;
			F.bDown = true;
			const FShot W = F.W; const FVector Where = F.To; const int32 Id = F.Id;
			Crash(Where, W, Id, Alien);
			if (!Fallers.IsValidIndex(k)) return;
		}
		Fallers.RemoveAll([](const FFaller& F) { return F.bDown; });
	}

	virtual void Draw() override
	{
		for (FRider& U : Riders)
		{
			float Grow = 1.f;
			if (U.Step == EStep::Come) Grow = 0.2f + 0.8f * Eased(U.T / Arrive);
			if (U.Step == EStep::Leave) Grow = 1.f - Eased(U.T / Vanish);
			if (Grow <= 0.02f) continue;
			FTransform Tf = Place(U);
			Tf.SetScale3D(Tf.GetScale3D() * Grow);
			FName Clip; float Time;
			Moves(U, Clip, Time);
			Put("Joyride", Tf, Clip, Time, &U.Memo);
			// The light on the ground shows whom the net catches, and where they come down.
			if (U.Step != EStep::Scoop && U.Step != EStep::Tip) continue;
			FVector Below = U.At - (U.Step == EStep::Scoop ? Toward(U.Yaw) * RingBehind * U.W.Look : FVector::ZeroVector);
			Below.Z = Floor(FVector2f(Below.X, Below.Y), U.At.Z - High(U));
			Fx().Disc(Below, U.W.Radius, Alien, 0.3f + 0.08f * FMath::Sin(Clock() * 9.f));
		}
	}

private:
	static void Next(FRider& U, EStep Step) { U.Step = Step; U.T = 0.f; }
	int32 Fits() const { return FMath::Clamp(FMath::RoundToInt(Tuned(Room)), 1, Seats); }
	static float High(const FRider& U) { return Height * U.W.Look; }
	static FTransform Place(const FRider& U) { return FTransform(FPropArt::Facing(U.Yaw), U.At, FVector(U.W.Look)); }

	void Moves(const FRider& U, FName& Clip, float& Time) const
	{
		if (U.Step == EStep::Scoop) { Clip = "Joyride_Scoop"; Time = U.T; return; }
		if (U.Step == EStep::Tip) { Clip = "Joyride_Tip"; Time = U.T; return; }
		Clip = U.Net.IsEmpty() ? "Joyride_FlyEmpty" : "Joyride_FlyFull";
		Time = U.T;
	}

	/** The next group: the thickest crowd that isn't far. For the net he wants people he can still catch. */
	bool Pick(FRider& U, bool bToTip) const
	{
		const FVector2f Here(U.At.X, U.At.Y);
		const auto Unfit = [&](const FSurfer* S)
		{
			if (S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || FVector2f::Distance(S->Flat(), CarFlat()) > U.W.Reach * 1.3f) return true;
			return Riders.ContainsByPredicate([&U, S](const FRider& O) { return &O != &U && O.Target == S->Id; });
		};
		TArray<FSurfer*> List = Near(Here, 2200.f, U.W);
		List.RemoveAll(Unfit);
		if (List.IsEmpty()) { List = Near(CarFlat(), U.W.Reach, U.W); List.RemoveAll(Unfit); }
		const FSurfer* S = Choose(List, 16, [&](const FSurfer& O)
		{
			return (float)Around(O.Flat(), U.W.Radius) - FVector2f::Distance(O.Flat(), Here) / 700.f + (!bToTip && CanGrab(O) ? 4.f : 0.f);
		});
		U.Target = S ? S->Id : 0;
		return S != nullptr;
	}
	void ToTheNext(FRider& U) const { Pick(U, true); Next(U, EStep::Carry); }

	/** The ring drags along the ground: whoever it touches is in the net. */
	void Sweep(int32 k)
	{
		FRider& U = Riders[k];
		const FVector Ring = U.At - Toward(U.Yaw) * RingBehind * U.W.Look - Skyward(High(U));
		const FShot W = U.W;
		for (FSurfer* S : Near(Ring, W.Radius, W))
		{
			if (S->bDead || S->Mood == ESurferMood::Held || U.Touched.Contains(S->Id)) continue;
			if (TooHeavy(*S))
			{
				// The net slides off. It still hurts.
				U.Touched.Add(S->Id);
				Strike(*S, W.Damage, W);
				if (!Riders.IsValidIndex(k)) return;
				continue;
			}
			if (U.Net.Num() >= Fits() || !Grab(*S, LongestHold, U.Net.Num() < 3 ? ESurferClip::Bubble : ESurferClip::Dropped)) continue;
			if (U.Net.IsEmpty()) U.First = Now();
			FGuest G; G.Id = S->Id; G.From = S->Pos;
			U.Net.Add(G);
		}
	}

	/** Everybody has a place in the net. The bones are those of the art, and the offsets are from its README. */
	FVector SeatAt(const FRider& U, int32 i) const
	{
		static const FName Bones[Seats] = { "net_1", "net_2", "net_3", "net_4", "net_5", "net_6" };
		static const FVector Off[Seats] = { FVector(0, 0, 0), FVector(0, -22, -22), FVector(0, 0, 0), FVector(-12, 36, 55), FVector(18, 10, 47), FVector(0, -34, 43) };
		FName Clip; float Time;
		Moves(U, Clip, Time);
		return Place(U).TransformPosition(Spot("Joyride", Bones[i], Clip, Time).GetLocation() + Off[i]);
	}
	void Seat(FRider& U, float Dt) const
	{
		for (int32 i = 0; i < U.Net.Num(); ++i)
		{
			FGuest& G = U.Net[i];
			FSurfer* S = Who(G.Id);
			if (!S) continue;
			G.In += Dt;
			// Both clips turn around the middle of the body, and the crowd adds that height by itself.
			S->Pos = FMath::Lerp(G.From, SeatAt(U, FMath::Min(i + (U.Step == EStep::Tip ? U.Out : 0), Seats - 1)) - Skyward(85.f * S->Size), Eased(G.In / 0.25f));
			S->Yaw = U.Yaw + 60.f * i;
		}
	}

	/** The next one falls out, onto somebody who is standing below if there is anybody. */
	void LetFall(FRider& U)
	{
		const FGuest G = U.Net[0];
		U.Net.RemoveAt(0);
		const FSurfer* S = Who(G.Id);
		if (!S) return;
		FFaller F;
		F.W = U.W; F.Id = G.Id; F.From = S->Pos;
		F.W.Radius *= Tuned(Splash);
		const FVector2f Below(U.At.X, U.At.Y);
		TArray<FSurfer*> List = Near(Below, U.W.Radius * 2.f, U.W);
		List.RemoveAll([this](const FSurfer* O) { return O->Mood == ESurferMood::Held || Fallers.ContainsByPredicate([O](const FFaller& Other) { return FVector::DistSquared2D(Other.To, O->Pos) < 100. * 100.; }); });
		if (const FSurfer* Under = Choose(List, 6, [&](const FSurfer& O) { return (float)Around(O.Flat(), U.W.Radius); })) F.To = Lead(*Under, FallTime);
		else F.To = U.At + Toward(Dice().FRandRange(0.f, 360.f)) * Dice().FRandRange(0.f, U.W.Radius);
		F.To.Z = Floor(FVector2f(F.To.X, F.To.Y), U.At.Z - High(U));
		Fallers.Add(MoveTemp(F));
	}
};
