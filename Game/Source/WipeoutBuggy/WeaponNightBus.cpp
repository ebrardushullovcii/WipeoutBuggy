#include "TripArms.h"

/**
 * Night bus: the bus line and the ghost cars. It doesn't drive past, it has a whole route: from stop to stop through the thickest places of the crowd, with the map of the line drawn on the ground. You can see right through it, and it still hurts.
 *
 * Its effect, Everybody Off: at every stop the doors fly open, and so does everybody who is waiting there.
 */
class FNightBusAct : public FTripArmAct
{
	struct FRoute { FShot W; TArray<FVector, TInlineAllocator<12>> Stops; FVector At = FVector::ZeroVector, Was = FVector::ZeroVector, Way = FVector::ForwardVector; int32 Next = 1; float T = 0, Wait = 0, Gone = -1.f; FPropMemo Memo; };
	TArray<FRoute> Routes;
	static constexpr int32 Most = 3;
	static FLinearColor Night() { return FLinearColor(0.35f, 0.75f, 1.f); }

public:
	virtual TArray<FName> Pieces() const override { return { "Bus_Double", "Ghost_Puff" }; }
	virtual void Forget() override { Routes.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || Routes.Num() >= Most) return false;
		const TArray<FSurfer*> List = Seen(Near(CarFlat(), W.Reach, W), 2300.f); // across the picture, and not right at the lens
		if (List.IsEmpty() && !Always()) return false;
		FRoute R; R.W = W;
		const double Hand = Dice().FRand() < 0.5f ? -1. : 1.;
		R.Stops.Add(Grounded(CarAt() + Ahead() * 1700. + FVector(-Ahead().Y, Ahead().X, 0) * Hand * 2200.)); // it comes in from the side
		for (int32 k = 0; k < FMath::Clamp(W.Count, 2, 10); ++k)
		{
			// The next stop: where many wait, and not right next to one it already has.
			const FSurfer* S = Choose(List, 14, [&](const FSurfer& O)
			{
				double Close = 1e9; for (const FVector& P : R.Stops) Close = FMath::Min(Close, FVector::Dist2D(P, O.Pos));
				return Close < 1100. ? -1e9f : float(Around(O.Flat(), 700.f)) + (O.Info->bBoss ? 12.f : 0.f) - float(FVector::Dist2D(R.Stops.Last(), O.Pos)) / 900.f;
			});
			const FVector P = S ? Grounded(S->Pos) : Grounded(CarAt() + Toward(Car()->GetActorRotation().Yaw + 70.f * k) * 2000.);
			double Close = 1e9; for (const FVector& Q : R.Stops) Close = FMath::Min(Close, FVector::Dist2D(Q, P));
			if (Close > 900.) R.Stops.Add(P);
		}
		if (R.Stops.Num() < 2) return false;
		R.At = R.Was = R.Stops[0]; R.Way = (R.Stops[1] - R.Stops[0]).GetSafeNormal2D();
		Routes.Add(MoveTemp(R));
		Say("trip_night_horn", CarAt());
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0) { Forget(); return; }
		for (int32 i = Routes.Num() - 1; i >= 0; --i)
		{
			FRoute& R = Routes[i];
			R.T += Dt;
			if (R.Gone >= 0.f) { if ((R.Gone += Dt) > 0.4f) Routes.RemoveAtSwap(i); continue; }
			if (R.T < 0.35f) continue;
			if (R.Wait > 0.f) { R.Wait -= Dt; if (R.Wait <= 0.f && ++R.Next >= R.Stops.Num()) R.Gone = 0.f; continue; }
			const FShot W = R.W;
			const FVector Goal = R.Stops[R.Next], To = Goal - R.At;
			const float Step = Effect(TEXT("Speed")) * 100.f * Dt;
			R.Was = R.At;
			const bool bThere = To.Size2D() <= Step;
			if (!bThere) R.Way = FMath::VInterpTo(R.Way, To.GetSafeNormal2D(), Dt, 14.f).GetSafeNormal2D();
			R.At = bThere ? Goal : Grounded(R.At + To.GetSafeNormal2D() * Step);
			Hum("trip_night_loop", R.At, 1.f);
			TArray<int32, TInlineAllocator<64>> Ids;
			for (const int32 Id : Along2D(R.Was, R.At, W.Radius, W)) if (Due(Id, 0.3f)) Ids.Add(Id);
			const FVector Way = R.Way, From = R.At;
			if (bThere) R.Wait = 0.16f;
			if (Ids.Num()) Say("surfer_bonk", From, 0.7f, 0.75f);
			if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { FBlow Blow = Away(S, From, 560.f, 620.f); Blow.Kick += Way * 700.; return Blow; })) return;
			if (!bThere) continue;
			Fx().Ring(Goal, 420.f, Night(), 0.3f); Say("trip_night_stop", Goal, EffectOn() ? 1.f : 0.6f);
			if (!EffectOn()) continue;
			Shake(Goal, 0.25f);
			Show("Ghost_Puff", "Puff_Rise", FTransform(FQuat::Identity, Goal + Skyward(60), FVector(2.f)), ClipSeconds("Ghost_Puff", "Puff_Rise"), 0.2f);
			if (!Blast(Goal, Far(TEXT("Metres")), W.Damage * Effect(TEXT("Damage")), W, Night(), 760.f, 860.f)) return;
		}
	}

	virtual void Draw() override
	{
		for (FRoute& R : Routes)
		{
			const float Out = R.Gone >= 0.f ? FMath::Max(1.f - R.Gone / 0.4f, 0.f) : 1.f;
			// The map of the line. What it has driven goes dark.
			for (int32 k = FMath::Max(R.Next, 1); k < R.Stops.Num(); ++k)
			{
				const FVector A = k == R.Next ? R.At : R.Stops[k - 1], B = R.Stops[k], Dir = (B - A).GetSafeNormal2D(), Side(-Dir.Y, Dir.X, 0);
				if (FVector::DistSquared2D(A, B) < 100.) continue;
				constexpr int32 Parts = 4;
				for (int32 p = 0; p < Parts; ++p) Fx().Band(Grounded(FMath::Lerp(A, B, double(p) / Parts), 12.f), Grounded(FMath::Lerp(A, B, double(p + 1) / Parts), 12.f), Side, 130.f, Night(), 0.85f * Out);
				Fx().Disc(Grounded(B, 14.f), EffectOn() ? Far(TEXT("Metres")) : 260.f, Night(), 0.24f * Out); Fx().Disc(Grounded(B, 17.f), 150.f, Froth, 0.95f * Out);
			}
			const float Size = 0.85f * R.W.Look * FMath::Clamp(R.T / 0.35f, 0.05f, 1.f), Len = FMath::Max(ClipSeconds("Bus_Double", "Drive"), 0.1f);
			Put("Bus_Double", FTransform(FPropArt::Facing(YawAlong(R.Way)) * FQuat(FVector::ForwardVector, R.Wait > 0.f ? -0.1f : 0.f), R.At + Skyward(35.f + 14.f * FMath::Sin(R.T * 9.f)), FVector(Size)), "Drive", FMath::Fmod(R.T, Len), &R.Memo, 0.9f * Out, 0.4f);
			const FVector Side(-R.Way.Y, R.Way.X, 0);
			for (const float S : { -1.f, 1.f }) { FWeaponStage::Tail(Fx(), R.At + Side * S * 130. * Size + Skyward(110), R.Way, 1300.f, 75.f, Night(), Froth); FWeaponStage::Ray(Fx(), R.At + R.Way * 420. * Size + Side * S * 80. + Skyward(110), R.At + R.Way * 1500. + Side * S * 200. + Skyward(30), 130.f, Sun, 0.3f * Out); }
		}
	}
};

static TTripArm<FNightBusAct> NightBus(TEXT("NightBus"), TEXT("Stops"));
static FMergeEffect NightBusEffect(TEXT("NightBus"), TEXT("Everybody Off"));
