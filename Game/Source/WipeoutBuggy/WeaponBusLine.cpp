#include "TripArms.h"

/**
 * Bus line. The number 9 is late, as always, and so he takes the short way: a dead straight line through where most people stand. First you see his lane on the ground, then you hear the horn, then you see him.
 * It doesn't matter where the car looks. What matters is that the crowd is in one place.
 *
 * Its last trick, Last Stop: a double-decker, and it doesn't drive past. At the far end of the crowd it stands on the brakes, and everybody it has brought along comes out at once.
 */
class FBusLineAct : public FTripArmAct
{
	struct FBus { FShot W; FVector From = FVector::ZeroVector, Way = FVector::ForwardVector, At = FVector::ZeroVector; float T = 0, Gone = 0, Long = 0, Stop = -1.f; int32 Hits = 0; bool bHorn = false, bDouble = false; FPropMemo Memo; };
	TArray<FBus> Buses;
	FPropMemo Carried;
	static constexpr int32 Most = 7;

public:
	static inline FTrickNumber Warning = FTrickNumber(TEXT("Warning"), 0.7f);
	static inline FTrickNumber Speed = FTrickNumber(TEXT("Speed"), 62.f);
	static inline FTrickNumber StopHit = FTrickNumber(TEXT("StopHit"), 1.3f);
	static inline FTrickNumber StopEach = FTrickNumber(TEXT("StopEach"), 0.04f);
	static inline FTrickNumber StopMost = FTrickNumber(TEXT("StopMost"), 2.f);
	static inline FTrickNumber StopWide = FTrickNumber(TEXT("StopWide"), 9.f);

	virtual TArray<FName> Pieces() const override { return { "Bus", "Bus_Double" }; }
	virtual void Forget() override { Buses.Reset(); }

	virtual bool Fire(const FShot& W0) override
	{
		if (!Car()) return false;
		const FShot W = IsOn() && !W0.bEvolved ? FTricks::Stronger(W0) : W0;
		const FVector Mid = Thickest(W.Reach * 0.5f, 900.f, W, 12, Tuned(Warning) + W.Reach * 0.5f / FMath::Max(Tuned(Speed) * 100.f, 1.f));
		if (Mid.IsZero() && !Always()) return false;
		const FVector Through = Mid.IsZero() ? CarAt() + Ahead() * 1800. : Mid;
		// Which way through there meets the most?
		float Best = -1.f, Yaw = 0.f;
		const TArray<FSurfer*> All = Near(FVector2f(Through.X, Through.Y), W.Reach * 0.5f, W);
		const float First = Dice().FRandRange(0.f, 22.f);
		for (int32 k = 0; k < 8; ++k)
		{
			const float Y = First + 22.5f * k;
			const FVector D = Toward(Y);
			float Sum = 0.f;
			for (const FSurfer* S : All) { const FVector O = S->Pos - Through; if (FMath::Abs(O.X * D.Y - O.Y * D.X) < W.Radius) Sum += S->Info->bBoss ? 15.f : 1.f; }
			// Across in front of the car is better to look at than right over it from behind.
			Sum *= 1.25f - 0.5f * FMath::Abs(float(D | Ahead()));
			if (Sum > Best) { Best = Sum; Yaw = Y; }
		}
		if (Dice().FRand() < 0.5f) Yaw += 180.f;
		const int32 Count = FMath::Clamp(W.Count, 1, Most);
		for (int32 i = 0; i < Count; ++i)
		{
			FBus B; B.W = W; B.Way = Toward(Yaw); B.Long = W.Reach; B.bDouble = IsOn();
			const FVector Side(-B.Way.Y, B.Way.X, 0);
			// The next ones drive beside it, the other way round every time, like real traffic.
			const float Lane = (i % 2 ? 1.f : -1.f) * ((i + 1) / 2) * W.Radius * 2.3f;
			if (i % 2) B.Way = -B.Way;
			B.From = B.At = Grounded(Through + Side * Lane - B.Way * B.Long * 0.5);
			B.T = -0.35f * i;
			if (Buses.Num() < Most * 2) Buses.Add(B);
		}
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 i = Buses.Num() - 1; i >= 0; --i) if (!Drive(i, Dt)) return;
	}

	virtual void Draw() override
	{
		OnCar("Bus", 0.13f, 0.f, Carried, "Drive", FMath::Fmod(Clock(), FMath::Max(ClipSeconds("Bus", "Drive"), 0.1f)));
		for (FBus& B : Buses)
		{
			if (B.T < 0.f) continue;
			const float Warn = Tuned(Warning), In = FMath::Min(B.T / Warn, 1.f);
			const FVector Side(-B.Way.Y, B.Way.X, 0), End = B.From + B.Way * B.Long;
			if (B.Stop < 0.f)
			{
				// His lane, in pieces so that it follows the ground. What he has behind him is gone.
				constexpr int32 Parts = 6;
				for (int32 k = 0; k < Parts; ++k)
				{
					const float U0 = float(k) / Parts, U1 = float(k + 1) / Parts;
					if (U1 * B.Long < B.Gone) continue;
					if (U0 > In) break;
					Fx().Band(Grounded(FMath::Lerp(B.From, End, double(FMath::Max(U0, B.Gone / B.Long))), 11.f), Grounded(FMath::Lerp(B.From, End, double(FMath::Min(U1, FMath::Max(In, U0 + 0.01f)))), 11.f), Side, B.W.Radius * 2.f, B.bDouble ? Fiery : Sun, 0.2f + 0.14f * FMath::Abs(FMath::Sin(B.T * 9.f)));
				}
			}
			if (B.T < Warn * 0.75f) continue;
			const float Size = SizeOf(B.W), Pop = FMath::Clamp((B.T - Warn * 0.75f) / 0.2f, 0.05f, 1.f) * (B.Stop > 0.55f ? FMath::Max(1.f - (B.Stop - 0.55f) / 0.25f, 0.05f) : 1.f);
			const float Nose = B.Stop >= 0.f ? -13.f * FMath::Exp(-B.Stop * 6.f) * FMath::Cos(B.Stop * 15.f) : 1.5f * FMath::Sin(B.T * 21.f);
			const FName Piece = B.bDouble ? FName("Bus_Double") : FName("Bus");
			Put(Piece, FTransform(FPropArt::Facing(YawAlong(B.Way)) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(Nose)), B.At + Skyward(6), FVector(Size * Pop)), "Drive", FMath::Fmod(B.T, FMath::Max(ClipSeconds(Piece, "Drive"), 0.1f)), &B.Memo);
			if (B.Stop < 0.f && B.Gone > 0.f) { FWeaponStage::Tail(Fx(), B.At + Side * 130. * Size + Skyward(90), B.Way, 900.f, 60.f, Sun, Froth); FWeaponStage::Tail(Fx(), B.At - Side * 130. * Size + Skyward(90), B.Way, 900.f, 60.f, Sun, Froth); }
		}
	}

private:
	static float SizeOf(const FShot& W) { return 0.62f * Grown(W, 0.75f) * FMath::Clamp(W.Radius / 240.f, 0.85f, 1.3f); }

	bool Drive(int32 i, float Dt)
	{
		FBus& B = Buses[i];
		B.T += Dt;
		if (B.T < 0.f) return true;
		const float Warn = Tuned(Warning);
		if (!B.bHorn && B.T > Warn * 0.35f) { B.bHorn = true; Say("trip_bus_horn", FMath::Lerp(B.From, CarAt(), 0.5), 1.f, B.bDouble ? 0.84f : 1.f); }
		if (B.T < Warn) return true;
		if (B.Stop >= 0.f) { B.Stop += Dt; if (B.Stop > 0.8f) Buses.RemoveAtSwap(i); return true; }
		const FVector Was3 = B.At, Way = B.Way;
		if (B.Gone <= 0.f) Say("trip_bus_passes", B.From + Way * B.Long * 0.5, 1.f, B.bDouble ? 0.9f : 1.f);
		B.Gone += Tuned(Speed) * 100.f * Dt;
		B.At = Grounded(FVector(B.From.X + Way.X * B.Gone, B.From.Y + Way.Y * B.Gone, B.At.Z));
		const FShot W = B.W; const FVector Now3 = B.At;
		TArray<int32, TInlineAllocator<64>> Ids = Along2D(Was3, Now3 + Way * 200., W.Radius, W);
		Ids.RemoveAll([this](int32 Id) { return !Due(Id, 0.3f); });
		B.Hits += Ids.Num();
		if (Ids.Num()) { Say("surfer_bonk", Now3, FMath::Min(0.5f + 0.1f * Ids.Num(), 1.f), 0.75f); Fx().Burst(Now3 + Way * 250. + Skyward(90), 5, 0.8f, Froth, Sun, 0.2f); Shake(Now3, 0.1f); }
		const int32 Hits = B.Hits;
		const bool bEnd = B.Gone >= B.Long, bDouble = B.bDouble;
		if (bEnd) { if (bDouble) B.Stop = 0.f; else Buses.RemoveAtSwap(i); }
		const int32 Was = Life;
		const FVector Side(-Way.Y, Way.X, 0);
		if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Way * 950. + Side * (((S.Pos - Now3) | Side) > 0. ? 620. : -620.) + Skyward(Dice().FRandRange(520.f, 860.f)); return Blow; })) return false;
		if (!bEnd || !bDouble) return true;
		const FVector End = Now3 + Way * 300.;
		const float Wide = Tuned(StopWide) * 100.f * W.Radius / FMath::Max(W.L->Radius * 100.f, 1.f);
		Say("trip_bus_brakes", End); Shake(End, 0.5f); Fx().Foam(End, 1.3f); Fx().Ring(End, Wide, Fiery, 0.45f); Fx().Confetti(End + Skyward(250), 20);
		Smack(End, Wide, W.Damage * Tuned(StopHit) * FMath::Min(1.f + Tuned(StopEach) * Hits, 1.f + Tuned(StopMost)), W, [&](const FSurfer& S) { return Away(S, End, 760.f, 760.f); });
		return Life == Was;
	}
};

static TTripArm<FBusLineAct> BusLine(TEXT("BusLine"), TEXT("Buses"));

static FTripArmLines BusLineLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Bus line: his lane shows so long before he comes"), TEXT("s"), TEXT("BusLine"), FBusLineAct::Warning, 0.05, 0.05, 3, 2);
	FTricks::Line(P, TEXT("Bus line: how fast he drives"), TEXT("m/s"), TEXT("BusLine"), FBusLineAct::Speed, 2, 10, 150, 0);
	FTricks::Line(P, TEXT("Bus line, Last Stop: damage of the stop, in hits"), TEXT(""), TEXT("BusLine"), FBusLineAct::StopHit, 0.1, 0, 15, 1);
	FTricks::Line(P, TEXT("Bus line, Last Stop: more with everybody he hit"), TEXT(""), TEXT("BusLine"), FBusLineAct::StopEach, 0.01, 0, 1, 2);
	FTricks::Line(P, TEXT("Bus line, Last Stop: at most so much more"), TEXT(""), TEXT("BusLine"), FBusLineAct::StopMost, 0.25, 0, 20, 2);
	FTricks::Line(P, TEXT("Bus line, Last Stop: how far around"), TEXT("m"), TEXT("BusLine"), FBusLineAct::StopWide, 0.5, 1, 25, 1);
});
