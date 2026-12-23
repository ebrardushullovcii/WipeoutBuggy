#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "WeaponAct.h"

/**
 * Sunscreen slick: a vampire on a beach holiday pumps sunscreen like mad, and all of it lands on the ground behind the car. Whoever steps on it slips.
 * It hurts only a little. What counts is that nobody gets past it quickly.
 */
class FSunscreenAct : public FWeaponAct
{
	struct FPatch { FShot W; FVector At; FQuat Turn; double Born = 0, Until = 0, Check = 0; float Long = 3; bool bSmile = false; };
	struct FGlob { FVector From, To; float T = 0, Size = 1; FPropMemo Memo; };
	TArray<FPatch> Patches;
	TArray<FGlob> Globs;
	/** Until when each surfer is safe from the next bit of damage. Patches overlap, but nobody pays twice. */
	TMap<int32, double> Rested;
	/** Where the last patch ended, how many there were, and when he last pumped. */
	FVector LastAt = FVector::ZeroVector;
	int32 Laid = 0;
	double Pumped = -100;
	float Grown = 0;
	FPropMemo HimMemo, BottleMemo;
	/** The closest ones are shown, like the burning ground of the fire trail. */
	static constexpr int32 MostSeen = 110;
	static constexpr float Every = 300.f, GlobTime = 0.35f;

public:
	virtual TArray<FName> Pieces() const override { return { "Slick", "Slick_Sun", "Glob", "Coffin_Count", "Bottle_1", "Bottle_2", "Bottle_3", "Bottle_4", "Bottle_5" }; }
	virtual void Clear() override { Patches.Reset(); Globs.Reset(); Rested.Reset(); LastAt = FVector::ZeroVector; Laid = 0; Pumped = -100; Grown = 0; }

	/** The trail follows the car without gaps, so Move() lays it. This only says whether he is at it. */
	virtual bool Fire(const FShot& W) override { return Now() - Pumped < 0.6; }

	virtual void Move(float Dt) override
	{
		Lay(Dt);
		const double T = Now();
		for (int32 k = 0; k < Patches.Num(); ++k)
		{
			FPatch& P = Patches[k];
			if (T < P.Check || T >= P.Until) continue;
			P.Check = T + 0.25;
			const FShot W = P.W; const FVector At = P.At;
			for (FSurfer* S : Near(FVector2f(At.X, At.Y), W.Radius, W))
			{
				if (S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || S->Pos.Z > At.Z + 160.f) continue;
				double& Rest = Rested.FindOrAdd(S->Id);
				if (T < Rest) continue;
				Rest = T + 0.5;
				const int32 Id = S->Id;
				// Off to one side of where they were going, so the slick never carries anybody towards the tank.
				const FVector Off = Toward(S->Yaw + (Dice().FRand() < 0.5f ? 90.f : -90.f));
				const bool bSlips = Crowd().CanStop(*S) && !S->Info->bBoss;
				FBlow Blow; Blow.End = ESurferClip::Dropped; Blow.Kick = Off * 250. + Skyward(Dice().FRandRange(500.f, 750.f));
				Strike(*S, W.Damage * 0.5f, W, Blow); // the table says damage per second
				if (!Patches.IsValidIndex(k)) return;
				FSurfer* V = bSlips ? Who(Id) : nullptr;
				if (!V) continue;
				Crowd().Push(*V, 1.5f + 2.f * W.L->StopSeconds, FVector2f(Off.X, Off.Y));
				Say("slick_slip", V->Pos);
				Fx().Foam(V->Pos + Skyward(15), 0.5f);
			}
		}
		if (Patches.IsEmpty() && Rested.Num() > 200) Rested.Reset();
		Patches.RemoveAll([T](const FPatch& P) { return T >= P.Until + DryTime; });
	}

	virtual void Draw() override
	{
		DrawPart();
		for (FGlob& G : Globs)
		{
			const FVector D = (G.To - G.From).GetSafeNormal();
			Put("Glob", FTransform(FRotationMatrix::MakeFromYZ(D, FVector::UpVector).ToQuat(), Along(G), FVector(G.Size)), "Glob_Fly", G.T, &G.Memo);
		}
		const double T = Now();
		const FVector C = CarAt();
		TArray<TPair<float, int32>> Order;
		for (int32 i = 0; i < Patches.Num(); ++i) Order.Add({ (float)FVector::DistSquared(Patches[i].At, C), i });
		if (Order.Num() > MostSeen) Order.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
		for (int32 n = 0; n < FMath::Min(Order.Num(), MostSeen); ++n)
		{
			const FPatch& P = Patches[Order[n].Value];
			const float Age = float(T - P.Born), Bye = float(T - P.Until);
			const FName Clip = Bye > 0.f ? "Slick_Dry" : "Slick_Land";
			const float Time = Bye > 0.f ? Bye : Age;
			// As wide as it is slippery: the tile is made for 2 m to each side, and 2 m long. A little longer, so that no gap opens in curves.
			Put("Slick", FTransform(P.Turn, P.At + Skyward(4), FVector(P.W.Radius / 200.f, P.Long / 200.f * 1.08f, 1.f)), Clip, Time);
			if (P.bSmile) Put("Slick_Sun", FTransform(P.Turn, P.At + Skyward(9), FVector(FMath::Lerp(0.6f, 1.4f, FMath::Min(P.W.Look, 1.f)))), Clip, Time);
		}
	}

private:
	static constexpr float DryTime = 1.f;

	/** One patch for every three metres of driving. A jump leaves a gap. */
	void Lay(float Dt)
	{
		const ABuggyPawn* Buggy = Car();
		const bool bOn = Buggy && Level() > 0 && !Round().IsOver();
		Grown = Level() > 0 ? Grown + Dt : 0.f;
		for (FGlob& G : Globs)
		{
			G.T += Dt;
			if (G.T >= GlobTime) Show("Glob", "Glob_Splat", FTransform(FPropArt::Facing(YawAlong(G.To - G.From)), G.To + Skyward(8), FVector(G.Size)), 0.6f, 0.2f);
		}
		Globs.RemoveAll([](const FGlob& G) { return G.T >= GlobTime; });
		if (!bOn) { LastAt = FVector::ZeroVector; return; }
		const double T = Now();
		const FVector C = CarAt();
		const FVector Here(C.X, C.Y, Floor(CarFlat(), C.Z));
		const float Gone = FVector::Dist2D(Here, LastAt);
		if (Gone > 1200.f || Buggy->GetState().GroundedWheels == 0) LastAt = Here;
		else if (Gone >= Every)
		{
			const FShot W = Shot();
			const FVector Dir = (Here - LastAt).GetSafeNormal2D();
			const int32 N = FMath::Clamp(FMath::RoundToInt(Gone / Every), 1, 4);
			for (int32 i = 0; i < N; ++i)
			{
				FPatch P;
				P.W = W;
				P.At = FMath::Lerp(LastAt, Here, (i + 0.5f) / N) - Dir * 260.f; // from under the rear wheels
				P.At.Z = Floor(FVector2f(P.At.X, P.At.Y), P.At.Z);
				P.Turn = OnSlope(P.At, YawAlong(Dir));
				P.Born = T; P.Until = T + W.Seconds; P.Check = T + 0.1 + 0.05 * (Laid % 5); P.Long = Gone / N;
				P.bSmile = Laid % 4 == 3; // somebody drew a sun in the cream
				if (Laid++ % 2 == 0)
				{
					FGlob G;
					G.From = Nozzle(); G.To = P.At; G.Size = (Level() >= 5 ? 2.f : 1.f) * FMath::Max(W.Look, 0.6f);
					Globs.Add(MoveTemp(G));
				}
				Patches.Add(MoveTemp(P));
			}
			LastAt = Here; Pumped = T;
		}
		if (T - Pumped < 0.6) Hum("slick_loop", C);
	}

	static FVector Along(const FGlob& G)
	{
		const float A = FMath::Min(G.T / GlobTime, 1.f);
		return FMath::Lerp(G.From, G.To, A) + Skyward(120.f * FMath::Sin(A * PI));
	}

	/** At level 5 he stands on a bottle as big as himself, 49.6 cm higher. */
	float Raised() const { return Level() >= 5 ? 49.6f : 0.f; }
	FVector Nozzle() const { return PartPlace().TransformPosition(FVector(0, 47, 56 + Raised())); }

	/** He draws himself instead of leaving it to the arsenal, because his bottle is a different one at every level. */
	void DrawPart()
	{
		const ABuggyPawn* Buggy = Car();
		const int32 L = Level();
		if (!Buggy || L <= 0 || AArsenal::bHideParts) return;
		static const FName Bottles[] = { "Bottle_1", "Bottle_2", "Bottle_3", "Bottle_4", "Bottle_5" };
		FTransform At = PartPlace();
		// The same sizes as the other parts, and out of nothing when he is new.
		At.SetScale3D(At.GetScale3D() * (Buggy->Model().PartSize * FMath::Lerp(0.7f, 1.f, FMath::Min(Shot().Look, 1.f)) * FMath::Max(Eased(Grown / 0.4f), 0.02f)));
		const bool bPumps = Now() - Pumped < 0.6;
		const FName Clip = bPumps ? "Count_Pump" : "Count_Idle";
		Put("Coffin_Count", FTransform(FVector(0, 0, Raised())) * At, Clip, FMath::Fmod(Clock(), ClipSeconds("Coffin_Count", Clip)), &HimMemo);
		Put(Bottles[FMath::Min(L, 5) - 1], At, NAME_None, 0.f, &BottleMemo);
	}
};

static TWeaponAct<FSunscreenAct> SunscreenWeapon(TEXT("SunscreenSlick"), TEXT("Sunscreen"));
