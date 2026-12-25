#include "FxField.h"
#include "RoundGame.h"
#include "WeaponMerge.h"

/**
 * Nuclear ducks: rubber ducks and bubble blower. A bathtub blows giant bubbles with a duck in each. The bubble pops, the duck spits out its plug, swells up, and becomes an even bigger duck of foam.
 * Round effect, foam party: every blast leaves a patch of foam for the rest of the round. Surfers wade through it slowly, and something heavy sets off the whole lot.
 */
class FNuclearDucksAct : public FMergeAct
{
	/** One duck. It waits below 0, then floats, and then its fuse burns. */
	struct FDuck { FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector, At = FVector::ZeroVector; int32 Target = 0; float T = 0, Yaw = 0; bool bSeen = true, bOut = false, bFuse = false; FPropMemo Memo, Bubble; };
	struct FBoom { FVector At = FVector::ZeroVector; float T = 0, Yaw = 0, Size = 1; FPropMemo Memo; };
	/** Foam that stays. Go is when it goes off, below 0 while nobody has set it off. Chain is the one it belongs to. */
	struct FFoam { FVector At = FVector::ZeroVector; double Born = 0, Go = -1; int32 Chain = 0; };
	TArray<FDuck> Ducks;
	TArray<FBoom> Booms;
	TArray<FFoam> Foams;
	TSet<int32> Waded;
	/** What every boss has already lost in a chain, as a share of its full health. */
	struct FLost { int32 Chain = 0, Boss = 0; float Share = 0; };
	TArray<FLost> Lost;
	int32 Chains = 0;
	double NextWade = 0;

	static constexpr int32 MostDucks = 8, MostBooms = 6;
	/** The bubbles leave the tub on frames 9, 13, 17, 21 and 25, and the duck is gone on frame 41 of its fuse. */
	static constexpr float Frame = 1.f / 30.f, Floats = 1.05f, Burns = 40.f / 30.f, Above = 95.f, MadeFor = 750.f, Arch = 500.f;
	static constexpr double Settles = 1.0;

public:
	virtual TArray<FName> Pieces() const override { return { "BathDuck", "BathDuck_Bubble", "FoamDuck", "Warning_Ring" }; }
	virtual FPartClips Part() const override { return { TEXT("BathTub_Idle"), TEXT("BathTub_Fire"), 1.f }; }
	virtual void Clear() override { FMergeAct::Clear(); Ducks.Reset(); Booms.Reset(); Foams.Reset(); Waded.Reset(); Lost.Reset(); NextWade = 0; }

	virtual bool Fire(const FShot& W) override
	{
		TArray<FVector> Taken;
		int32 Out = 0;
		for (const FDuck& D : Ducks) Out += D.bSeen;
		for (int32 i = 0; i < W.Count; ++i)
		{
			const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), i ? 8 : 14, [&](const FSurfer& O)
			{
				float Heads = Around(O.Flat(), W.Radius);
				for (const FVector& P : Taken) if (FVector::Dist2D(P, O.Pos) < W.Radius * 1.4f) Heads *= 0.15f;
				return Heads;
			});
			if (!S) break;
			FDuck D;
			D.W = W; D.Target = S->Id; D.T = -Frame * (8.f + 4.f * FMath::Min(i, 4)) - 0.05f * FMath::Max(i - 5, 0);
			D.To = Lead(*S, Floats + Burns - D.T); D.bSeen = Out++ < MostDucks;
			Taken.Add(D.To);
			Ducks.Add(MoveTemp(D));
		}
		if (Taken.IsEmpty()) return false;
		Say("nuke_tub", CarAt());
		return true;
	}

	virtual void Move(float Dt) override
	{
		const FVector Eye = Car() ? Car()->CameraPlace().GetLocation() : CarAt();
		for (FBoom& B : Booms) B.T += Dt;
		Booms.RemoveAll([this](const FBoom& B) { return B.T >= ClipSeconds("FoamDuck", "FoamDuck_Boom"); });
		for (int32 k = 0; k < Ducks.Num(); ++k)
		{
			FDuck& D = Ducks[k];
			D.T += Dt;
			if (const FSurfer* S = Who(D.Target); S && D.T < Floats * 0.8f) D.To = FMath::VInterpTo(D.To, Lead(*S, Floats + Burns - D.T), Dt, 6.f);
			if (D.T < 0.f) continue;
			if (!D.bOut) { D.bOut = true; D.From = PartPoint("Duck_Spawn", FVector(0, -40, 80)); }
			D.Yaw = YawAlong(Eye - D.At);
			if (D.T < Floats)
			{
				const float U = D.T / Floats, S = Eased(U);
				D.At = FMath::Lerp(D.From, D.To + Skyward(Above * D.W.Look), double(S)) + Skyward(Arch * 4.f * U * (1.f - U));
				continue;
			}
			D.At = D.To + Skyward(Above * D.W.Look);
			if (!D.bFuse) { D.bFuse = true; if (D.bSeen) { Say("nuke_fuse", D.At); Fx().Splash(D.At, 0.5f); } }
			if (D.T < Floats + Burns) continue;
			const FDuck Gone = D;
			Ducks.RemoveAt(k--);
			if (!Boom(Gone)) return;
		}
		Party();
	}

	virtual void Draw() override
	{
		for (FDuck& D : Ducks)
		{
			if (D.T < 0.f || !D.bSeen) continue;
			const bool bFloat = D.T < Floats;
			const FName Clip = bFloat ? "Duck_Float" : "Duck_Fuse";
			const float Time = bFloat ? D.T : D.T - Floats, Pops = bFloat ? FMath::Min(0.25f + D.T * 3.f, 1.f) : 1.f;
			// The duck lands on the ground by itself inside the clip.
			const FTransform At(FPropArt::Facing(D.Yaw), D.At, FVector(D.W.Look * Pops));
			Put("BathDuck", At, Clip, Time, &D.Memo);
			Put("BathDuck_Bubble", At, Clip, Time, &D.Bubble);
			if (!bFloat) Put("Warning_Ring", FTransform(OnSlope(D.To, 0.f), D.To + Skyward(20), FVector(D.W.Radius / 800.f)), NAME_None, 0.f, nullptr, FMath::Clamp(Time * 3.f, 0.f, 1.f));
		}
		for (FBoom& B : Booms) Put("FoamDuck", FTransform(OnSlope(B.At, B.Yaw), B.At, FVector(B.Size)), "FoamDuck_Boom", B.T, &B.Memo);
		DrawFoam();
	}

private:
	/** False if it ended the round. */
	bool Boom(const FDuck& D)
	{
		const FVector At = OnFloor(FVector2f(D.To.X, D.To.Y), D.To.Z);
		if (Booms.Num() < MostBooms) { FBoom B; B.At = At; B.Yaw = D.Yaw; B.Size = D.W.Radius / MadeFor * D.W.Look; Booms.Add(MoveTemp(B)); }
		Say("nuke_boom", At);
		Fx().Foam(At + Skyward(60), 1.6f);
		Fx().Ring(At, D.W.Radius, Froth, 0.35f);
		Shake(At, 0.35f);
		Leave(At);
		const int32 Serial = Round().Serial;
		for (FSurfer* S : Near(At, D.W.Radius, D.W))
		{
			FBlow Blow; Blow.End = ESurferClip::Blasted;
			Blow.Kick = (S->Pos - At).GetSafeNormal2D() * Dice().FRandRange(600.f, 1000.f) + Skyward(Dice().FRandRange(750.f, 1150.f));
			Strike(*S, D.W.Damage, D.W, Blow);
			if (Round().Serial != Serial || Round().IsOver()) return false;
		}
		return true;
	}

	// ---- the round effect: foam party

	void Leave(const FVector& At)
	{
		if (!EffectOn() || Foams.Num() >= FMath::RoundToInt(Effect(TEXT("FoamCount")))) return;
		const float Apart = Far(TEXT("FoamApart"));
		if (Foams.ContainsByPredicate([&](const FFoam& F) { return FVector::Dist(F.At, At) < Apart; })) return;
		FFoam F; F.At = At; F.Born = Now();
		Foams.Add(F);
		After(0.35f, [this, At] { Say("foamparty_patch", At); });
	}

	/** Bosses, carriers and breakers, if they stand on the ground. */
	bool IsHeavy(const FSurfer& S) const { return !Crowd().InAir(S) && S.Mood != ESurferMood::Fly && (S.Info->bBoss || S.Info->Name == "CrowdCarrier" || S.Info->Name == "TowerBreaker"); }

	void Party()
	{
		if (AskedFor())
		{
			// Foam everywhere, in a spiral around the car.
			const int32 N = FMath::RoundToInt(Effect(TEXT("FoamCount")));
			for (int32 i = 1; i <= N * 2; ++i) { const FVector P = CarAt() + Toward(i * 137.5f) * (Far(TEXT("FoamApart")) * 0.95f * FMath::Sqrt(float(i))); Leave(OnFloor(FVector2f(P.X, P.Y), CarAt().Z)); }
		}
		if (!EffectOn()) { Foams.Reset(); bWading = false; return; }
		if (Foams.IsEmpty()) return;
		const double T = Now();
		const float Radius = Far(TEXT("FoamRadius"));
		if (T >= NextWade)
		{
			NextWade = T + 0.2;
			const FVector* Closest = nullptr;
			double ClosestDistSq = 0.0;
			const FVector CarPos = CarAt();
			const float Slow = Effect(TEXT("FoamSlow"));
			Waded.Reset();
			if (Radius >= 0.f)
				for (int32 i = 0; i < Foams.Num(); ++i)
					Crowd().Near(FVector2f(Foams[i].At.X, Foams[i].At.Y), Radius + 1.f, [&](FSurfer& S)
					{
						if (Crowd().InAir(S) || Waded.Contains(S.Id) || FVector::Dist(Foams[i].At, S.Pos) > Radius) return;
						Waded.Add(S.Id);
						Crowd().Chill(S, Slow, 0.35f);
						const double DistSq = FVector::DistSquared(Foams[i].At, CarPos);
						if (!Closest || DistSq < ClosestDistSq) { Closest = &Foams[i].At; ClosestDistSq = DistSq; }
						if (Foams[i].Go < 0.0 && T >= Foams[i].Born + Settles && IsHeavy(S)) Light(i);
					});
			bWading = Closest != nullptr;
			if (Closest) Wading = *Closest;
		}
		if (bWading) Hum("foamparty_wade_loop", Wading);
		for (int32 k = 0; k < Foams.Num(); ++k)
		{
			if (Foams[k].Go < 0.0 || T < Foams[k].Go) continue;
			const FFoam F = Foams[k];
			Foams.RemoveAt(k--);
			if (!GoOff(F)) return;
		}
	}
	bool bWading = false;
	FVector Wading = FVector::ZeroVector;

	/** Sets one off, and all that are close enough to it, and all that are close enough to those. */
	void Light(int32 First)
	{
		const float Reach = Far(TEXT("ChainMetres"));
		const double T = Now();
		++Chains;
		Foams[First].Go = T + 0.15; Foams[First].Chain = Chains;
		TArray<int32> Open; Open.Add(First);
		for (int32 k = 0; k < Open.Num(); ++k)
			for (int32 i = 0; i < Foams.Num(); ++i)
			{
				const FFoam& From = Foams[Open[k]];
				if (Foams[i].Go >= 0.0 || FVector::Dist(Foams[i].At, From.At) > Reach) continue;
				Foams[i].Go = From.Go + 0.13 + 0.05 * (i % 3); Foams[i].Chain = Chains;
				Open.Add(i);
			}
		Lost.RemoveAll([this](const FLost& L) { return L.Chain < Chains - 4; });
	}

	bool GoOff(const FFoam& F)
	{
		const float Radius = Far(TEXT("FoamRadius"));
		const FShot W = Shot();
		Say("foamparty_goes", F.At);
		Fx().Foam(F.At + Skyward(60), 2.2f);
		Fx().Burst(F.At + Skyward(60), 10, 1.4f, Froth, Pinky, 0.5f);
		Fx().Ring(F.At, Radius, Froth, 0.35f);
		Shake(F.At, 0.25f);
		const int32 Serial = Round().Serial;
		for (FSurfer* S : Near(F.At, Radius, W))
		{
			if (S->Info->bBoss)
			{
				// A share of its full health, and never more than so much per chain.
				FLost* L = Lost.FindByPredicate([&](const FLost& X) { return X.Chain == F.Chain && X.Boss == S->Id; });
				if (!L) { FLost New; New.Chain = F.Chain; New.Boss = S->Id; L = &Lost.Add_GetRef(New); }
				const float Share = FMath::Min(Effect(TEXT("BossShare")), Effect(TEXT("BossMost")) - L->Share);
				if (Share <= 0.f) continue;
				L->Share += Share;
				Crowd().Hurt(*S, S->MaxHealth * Share, { INDEX_NONE, W.Name() });
			}
			else
			{
				FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.bAlone = true;
				Blow.Kick = (S->Pos - F.At).GetSafeNormal2D() * Dice().FRandRange(500.f, 900.f) + Skyward(Dice().FRandRange(900.f, 1400.f));
				Wound(*S, Effect(TEXT("ChainDamage")), W, Blow);
			}
			if (Round().Serial != Serial || Round().IsOver()) return false;
		}
		return true;
	}

	/** A white disc with lazy bubbles on it, until the foam decal of art/effects/wet is in the game. */
	void DrawFoam()
	{
		const double T = Now();
		const float Radius = Far(TEXT("FoamRadius"));
		for (const FFoam& F : Foams)
		{
			const float In = Eased(float(T - F.Born) / float(Settles)), Swells = F.Go < 0.0 ? 1.f : 1.f + 0.12f * FMath::Sin(Clock() * 40.f);
			Fx().Disc(F.At + Skyward(10), Radius * In * Swells, Froth, 0.55f);
			if (FMath::FRand() > 0.06f || FVector::Dist(F.At, CarAt()) > 7000.) continue;
			const FVector P = F.At + Toward(FMath::FRand() * 360.f) * (Radius * 0.9f * FMath::Sqrt(FMath::FRand()) * In);
			Fx().Puff(OnFloor(FVector2f(P.X, P.Y), F.At.Z) + Skyward(15), FMath::FRandRange(45.f, 110.f), Froth, 1.6f, 0.9f, 0.1f, Skyward(25));
		}
	}
};

static TWeaponAct<FNuclearDucksAct> NuclearDucks(TEXT("NuclearDucks"), TEXT("Ducks"));
static FMergeEffect FoamParty(TEXT("NuclearDucks"), TEXT("foam that stays, until something heavy steps in"));
