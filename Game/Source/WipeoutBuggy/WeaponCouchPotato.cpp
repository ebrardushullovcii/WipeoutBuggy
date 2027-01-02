#include "TripArms.h"

/**
 * Couch potato: couch surfing and pass the corn. A sofa floats along on each side of the car, and somebody on it throws hot corn at everybody who stands in front of the TV. It never stops, not even for the ads.
 *
 * Its effect, Crumbs Everywhere: where the corn lands it leaves a mess. Who walks through is slow and keeps getting hurt.
 */
class FCouchPotatoAct : public FTripArmAct
{
	struct FSeat { FVector At = FVector::ZeroVector; float Kick = 0, Yaw = 0; FPropMemo Memo, Ear; };
	struct FCorn { FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; int32 Target = 0; float T = 0, Flight = 0.4f; FPropMemo Memo; };
	struct FMess { FShot W; FVector At = FVector::ZeroVector; float T = 0, Next = 0; };
	FSeat Seats[4]; TArray<FCorn> Corn; TArray<FMess> Mess;
	int32 Turn = 0;
	double NextLaugh = 0.;
	static constexpr int32 MostCorn = 40, MostMess = 14;

public:
	virtual TArray<FName> Pieces() const override { return { "Sofa", "HotEar", "Pop_Burst" }; }
	virtual void Forget() override { for (FSeat& S : Seats) S = FSeat(); Corn.Reset(); Mess.Reset(); Turn = 0; NextLaugh = 0.; }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car()) return false;
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		for (int32 k = 0; k < Sofas(W) && Corn.Num() < MostCorn; ++k)
		{
			FSeat& Of = Seats[(Turn + k) % Sofas(W)];
			const FSurfer* S = Choose(List, 7, [&](const FSurfer& O) { return float(Around(O.Flat(), W.Radius)) + (O.Info->bBoss ? 4.f : 0.f) - float(FVector::Dist2D(O.Pos, Of.At)) / 700.f; });
			FCorn C; C.W = W; C.From = (Of.At.IsZero() ? CarAt() : Of.At) + Skyward(170); C.Target = S ? S->Id : 0; C.To = S ? S->Pos : Grounded(CarAt() + Ahead() * 1500.);
			C.Flight = FMath::Clamp(float(FVector::Dist2D(C.From, C.To)) / 3600.f, 0.16f, 0.7f);
			Of.Kick = 1.f; Of.Yaw = YawAlong(C.To - C.From);
			Corn.Add(C);
		}
		++Turn;
		Say("trip_corn_throw", CarAt(), 0.7f, Dice().FRandRange(0.95f, 1.15f));
		if (Now() >= NextLaugh) { if (NextLaugh > 0.) Say("trip_tv_laughs", CarAt()); NextLaugh = Now() + Dice().FRandRange(7.f, 13.f); }
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0 || !Car()) { Corn.Reset(); Mess.Reset(); return; }
		const FShot Now2 = Shot();
		const int32 Num = Sofas(Now2);
		const FVector Side(-Ahead().Y, Ahead().X, 0);
		for (int32 k = 0; k < Num; ++k)
		{
			FSeat& S = Seats[k];
			S.Kick = FMath::Max(S.Kick - Dt * 6.f, 0.f);
			const FVector Goal = CarAt() + Side * (k % 2 ? 1. : -1.) * 470. - Ahead() * (k < 2 ? 60. : 520.);
			S.At = S.At.IsZero() || FVector::Dist(S.At, Goal) > 2500. ? Goal : FMath::VInterpTo(S.At, Goal, Dt, 14.f);
			S.At.Z = Grounded(S.At).Z;
		}
		for (int32 i = Corn.Num() - 1; i >= 0; --i)
		{
			FCorn& C = Corn[i];
			if (const FSurfer* S = Who(C.Target); S && !S->bDead) C.To = S->Pos;
			if ((C.T += Dt) < C.Flight) continue;
			const FCorn Done = C; Corn.RemoveAtSwap(i);
			const FVector At = Grounded(Done.To);
			Say("popcorn_pop", At, 0.5f, Dice().FRandRange(0.85f, 1.2f));
			Show("Pop_Burst", "Pop_Burst", FTransform(FPropArt::Facing(Dice().FRandRange(0.f, 360.f)), At + Skyward(40), FVector(1.1f)), ClipSeconds("Pop_Burst", "Pop_Burst"), 0.1f);
			Fx().Ring(At, Done.W.Radius, Sun, 0.25f);
			if (!Smack(At, Done.W.Radius, Done.W.Damage, Done.W, [&](const FSurfer& S) { return Away(S, At, 480.f, 620.f); })) return;
			if (!EffectOn()) continue;
			bool bNew = true;
			for (FMess& M : Mess) if (FVector::DistSquared2D(M.At, At) < FMath::Square(Far(TEXT("Metres")) * 0.6)) { M.T = 0.f; bNew = false; break; }
			if (bNew && Mess.Num() < MostMess) { FMess M; M.W = Done.W; M.At = At; Mess.Add(M); }
		}
		for (int32 i = Mess.Num() - 1; i >= 0; --i)
		{
			FMess& M = Mess[i];
			if ((M.T += Dt) > Effect(TEXT("Seconds"))) { Mess.RemoveAtSwap(i); continue; }
			if (!Every(M.Next, Dt, 0.4f)) continue;
			const FShot W = M.W; const FVector At = M.At;
			for (FSurfer* S : Near(At, Far(TEXT("Metres")), W)) if (!S->bDead) Crowd().Chill(*S, Effect(TEXT("Slow")), 0.7f);
			if (!Smack(At, Far(TEXT("Metres")), W.Damage * Effect(TEXT("Damage")), W, [](const FSurfer& S) { FBlow Blow; Blow.bAlone = true; Blow.End = ESurferClip::HotFeet; return Blow; })) return;
		}
	}

	virtual void Draw() override
	{
		if (Level() == 0 || !Car()) return;
		const FShot W = Shot();
		const float Idle = FMath::Max(ClipSeconds("HotEar", "HotEar_Idle"), 0.1f), CarYaw = YawAlong(Ahead());
		for (int32 k = 0; k < Sofas(W); ++k)
		{
			FSeat& S = Seats[k];
			if (S.At.IsZero()) continue;
			const float Out = k % 2 ? 90.f : -90.f, Bob = 9.f * FMath::Sin(Clock() * 3.f + k * 2.f);
			Put("Sofa", FTransform(FPropArt::Facing(CarYaw + Out) * FQuat(FVector::ForwardVector, 0.14f * S.Kick), S.At + Skyward(92.f + Bob), FVector(0.78f * W.Look)), NAME_None, 0.f, &S.Memo);
			Put("HotEar", FTransform(FPropArt::Facing(S.Kick > 0.f ? S.Yaw : CarYaw + Out), S.At + Skyward(105.f + Bob + 30.f * S.Kick), FVector(0.55f * W.Look)), "HotEar_Idle", FMath::Fmod(Clock() + k, Idle), &S.Ear);
			Fx().Disc(Grounded(S.At, 11.f), 130.f, Sun, 0.25f);
		}
		for (FCorn& C : Corn)
		{
			const float U = FMath::Clamp(C.T / C.Flight, 0.f, 1.f); const FVector At = Arc(C.From, C.To + Skyward(60), U, 130.f), Way = (C.To - C.From).GetSafeNormal();
			Put("HotEar", FTransform(FPropArt::Facing(YawAlong(Way)) * FQuat(FVector::ForwardVector, -U * 12.f), At, FVector(0.5f * C.W.Look)), "HotEar_Idle", 0.f, &C.Memo, 1.f, 0.3f);
			FWeaponStage::Tail(Fx(), At, Way, 520.f, 60.f, Fiery, Sun);
		}
		for (const FMess& M : Mess)
		{
			const float Out = FMath::Clamp(FMath::Min(M.T / 0.15f, (Effect(TEXT("Seconds")) - M.T) / 0.5f), 0.f, 1.f);
			Fx().Disc(Grounded(M.At, 11.f), Far(TEXT("Metres")), FLinearColor(1.f, 0.72f, 0.2f), 0.34f * Out, OnSlope(M.At, 0.f));
		}
	}

private:
	static int32 Sofas(const FShot& W) { return FMath::Clamp(W.Count, 1, 4); }
};

static TTripArm<FCouchPotatoAct> CouchPotato(TEXT("CouchPotato"), TEXT("Sofas"));
static FMergeEffect CouchPotatoEffect(TEXT("CouchPotato"), TEXT("Crumbs Everywhere"));
