#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "RoundGame.h"
#include "TunePanel.h"
#include "WeaponMerge.h"
#include "WeaponTrick.h"

/**
 * Pinball: beach ball and boomerang surfboard. Giant balls and boards bounce between crowds and grow with every bounce.
 * Round effect, Jackpot: counts every Pinball hit (including bosses). Every Hits hits drops a normal chest 8 m in front
 * of the car, up to PerWave per wave, staying for ChestSeconds.
 */
class FPinballAct : public FMergeAct
{
	struct FPinball
	{
		FShot W;
		FVector From = FVector::ZeroVector, To = FVector::ZeroVector, At = FVector::ZeroVector, Zip = FVector::ZeroVector;
		int32 Target = 0, Hits = 0;
		float Radius = 100.f, Time = 0.f, Flight = 0.3f, Arch = 200.f, Spin = 0.f, Out = -1.f;
		bool bSeen = true, bBonk = false;
		FPropMemo Memo;
	};

	TArray<FPinball> Balls;
	int32 JackpotHits = 0;
	int32 WaveChests = 0;
	int32 LastWave = 0;

	static constexpr int32 MostSeen = 8;

public:
	static inline bool bNearJackpot = false;
	static inline int32 ShownHits = 0;

	virtual TArray<FName> Pieces() const override { return { "Boing", "Bonk" }; }
	virtual FPartClips Part() const override { return { TEXT(""), TEXT("Machine_Fire"), 1.1f }; }
	virtual void Clear() override
	{
		FMergeAct::Clear();
		Balls.Reset();
		JackpotHits = 0;
		WaveChests = 0;
		LastWave = 0;
		ShownHits = 0;
		bNearJackpot = false;
	}

	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty()) return false;
		const FVector Origin = PartPoint("Ball_Spawn", FVector(0, 80, 60));
		int32 SeenNow = 0;
		for (const FPinball& Existing : Balls) SeenNow += Existing.bSeen;
		for (int32 i = 0; i < W.Count; ++i)
		{
			const FSurfer* Pick = Choose(List, i ? 5 : 14, [this](const FSurfer& Other) { return float(Around(Other.Flat(), 350.f)); });
			if (!Pick) break;
			FPinball Ball;
			Ball.W = W;
			Ball.bBonk = (i % 5) >= 3;
			Ball.Target = Pick->Id;
			Ball.From = Ball.At = Origin;
			Ball.To = Pick->Pos;
			Ball.Radius = FMath::Min(FMath::Max(W.Radius, 40.f), AArsenal::BallLargest * 100.f);
			Ball.Flight = FMath::Clamp(float(FVector::Dist2D(Origin, Pick->Pos)) / 3200.f, 0.26f, 0.8f);
			Ball.Arch = 160.f + FVector::Dist2D(Origin, Pick->Pos) * 0.22f;
			Ball.Time = -0.13f * (i % 5) / Ball.Flight;
			Ball.Spin = Dice().FRand() * 360.f;
			Ball.bSeen = SeenNow++ < MostSeen;
			Balls.Add(MoveTemp(Ball));
		}
		Say("PinballFire", Origin);
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (Level() == 0) { JackpotHits = 0; WaveChests = 0; }
		const int32 CurWave = Round().Wave();
		if (CurWave != LastWave) { LastWave = CurWave; WaveChests = 0; }

		const int32 Need = FMath::Max(FMath::RoundToInt(Effect(TEXT("Hits"))), 1);
		if (bNearJackpot)
		{
			bNearJackpot = false;
			if (EffectOn()) JackpotHits = FMath::Max(Need - 10, 0);
		}
		if (AskedFor()) DropJackpotChest();

		const float MostRadiusM = Round().Rule("BallMostRadius");
		for (int32 b = 0; b < Balls.Num(); ++b)
		{
			FPinball& Ball = Balls[b];
			Ball.Spin += Dt * (Ball.bBonk ? 900.f : 320.f);
			if (Ball.Out >= 0.f)
			{
				Ball.Out += Dt;
				Ball.Zip = (Ball.Zip + FMath::VRand() * 9000.f * Dt).GetClampedToSize(900., 1700.);
				Ball.At += Ball.Zip * Dt;
				if (Ball.bSeen && FMath::FRand() < Dt * 45.f) Fx().Puff(Ball.At, 26.f, FLinearColor::White, 0.35f);
				continue;
			}
			Ball.Time += Dt / Ball.Flight;
			if (Ball.Time < 0.f) { Ball.At = Ball.From; continue; }
			if (const FSurfer* TargetNow = Who(Ball.Target)) Ball.To = TargetNow->Pos;
			const FVector Dest = Ball.To + Skyward(Ball.Radius * 0.9f * Ball.W.Look);
			const float Alpha = FMath::Min(Ball.Time, 1.f);
			Ball.At = FMath::Lerp(Ball.From, Dest, Alpha) + Skyward(Ball.Arch * 4.f * Alpha * (1.f - Alpha));
			if (Ball.Time < 1.f) continue;

			const FVector2f FlatP(Ball.To.X, Ball.To.Y);
			const FShot BallShot = Ball.W;
			const float Damage = BallShot.Damage * (1.f + BallShot.L->Grow * Ball.Hits);
			const FVector Dir = (Dest - Ball.From).GetSafeNormal2D();
			const float CurRadius = Ball.Radius;
			const bool bSeenBall = Ball.bSeen;
			int32 HitCount = 0;
			for (FSurfer* Victim : Near(FlatP, CurRadius, BallShot))
			{
				FBlow Blow;
				Blow.bAlone = true;
				Blow.End = ESurferClip::Stuffed;
				Blow.Kick = Dir * Dice().FRandRange(250.f, 600.f) + FVector(Victim->Flat().X - FlatP.X, Victim->Flat().Y - FlatP.Y, 0) * 2.5f + Skyward(Dice().FRandRange(520.f, 900.f));
				Strike(*Victim, Damage, BallShot, Blow);
				++HitCount;
			}
			if (!Balls.IsValidIndex(b)) return;
			if (EffectOn() && HitCount > 0) CountJackpotHits(HitCount);
			if (bSeenBall)
			{
				Fx().Burst(Ball.To, 7, 0.5f + CurRadius / 500.f, Sun, FLinearColor::White, 1.6f);
				Fx().Ring(Ball.To, CurRadius * 1.3f, Sun, 0.22f);
				Say(Ball.bBonk ? "PinballBonk" : "PinballBounce", Ball.To, 1.f, 1.f);
				if (HitCount) Say("PinballBumper", Ball.To);
				if (CurRadius > 250.f) Shake(Ball.To, 0.14f);
			}
			++Ball.Hits;
			Ball.Radius = FMath::Min(Ball.Radius * (1.f + BallShot.L->Grow * 0.5f), MostRadiusM * 100.f * FMath::Min(1.f + Arms->Power().Area, AArsenal::BallLargest / FMath::Max(MostRadiusM, 0.1f)));
			FSurfer* NextTarget = Ball.Hits < BallShot.Bounces
				? Choose(Near(FlatP, 1200.f, BallShot), 10, [&](const FSurfer& Other) { return float(Around(Other.Flat(), CurRadius + 100.f)) - (FVector2f::Distance(Other.Flat(), FlatP) < CurRadius ? 100.f : 0.f); })
				: nullptr;
			Ball.From = Ball.To + Skyward(Ball.Radius * 0.9f);
			if (!NextTarget) { Ball.Out = 0.f; Ball.Zip = Skyward(1000.f) + FMath::VRand() * 700.f; continue; }
			const float Extra = FMath::Max((Ball.Time - 1.f) * Ball.Flight, 0.f);
			Ball.Target = NextTarget->Id;
			Ball.To = NextTarget->Pos;
			const float Dist = FVector::Dist2D(Ball.From, Ball.To);
			Ball.Flight = FMath::Clamp(Dist / 2600.f, 0.24f, 0.46f);
			Ball.Arch = 170.f + Dist * 0.18f + Ball.Radius * 0.6f;
			Ball.Time = FMath::Min(Extra / Ball.Flight, 0.99f);
		}
		Balls.RemoveAll([](const FPinball& Ball) { return Ball.Out > 0.55f; });
		ShownHits = JackpotHits;
	}

	virtual void Draw() override
	{
		const FVector CarPos = CarAt();
		for (FPinball& Ball : Balls)
		{
			if (!Ball.bSeen || Ball.Time < 0.f) continue;
			const float Gone = Ball.Out >= 0.f ? FMath::Clamp(1.f - Ball.Out / 0.5f, 0.f, 1.f) : 1.f;
			const float Yaw = YawAlong(CarPos - Ball.At);
			if (!Ball.bBonk)
				Put("Boing", FTransform(FPropArt::Facing(Yaw), Ball.At, FVector(Ball.Radius / 200.f * Gone * Ball.W.Look)), Ball.Hits % 4 == 3 ? FName("Boing_Flip") : FName("Boing_Bounce"), Ball.Time * ClipSeconds("Boing", "Boing_Bounce"), &Ball.Memo);
			else
				Put("Bonk", FTransform(FPropArt::Facing(Yaw + Ball.Spin * 0.4f), Ball.At, FVector(Ball.Radius / 225.f * Gone * Ball.W.Look)), "Bonk_Bounce", Ball.Time * ClipSeconds("Bonk", "Bonk_Bounce"), &Ball.Memo);
		}
	}

private:
	void CountJackpotHits(int32 Added)
	{
		const int32 Need = FMath::Max(FMath::RoundToInt(Effect(TEXT("Hits"))), 1);
		const int32 Cap = FMath::Max(FMath::RoundToInt(Effect(TEXT("PerWave"))), 0);
		JackpotHits += Added;
		while (JackpotHits >= Need && WaveChests < Cap)
		{
			JackpotHits -= Need;
			++WaveChests;
			DropJackpotChest();
		}
	}

	void DropJackpotChest() const
	{
		if (!Car()) return;
		ALootField* Loot = Round().Loot();
		if (!Loot) return;
		const FVector InFront = CarAt() + Ahead() * 800.f;
		const FVector ChestAt = OnFloor(FVector2f(InFront.X, InFront.Y), CarAt().Z);
		Loot->Drop(ChestAt, false, Effect(TEXT("ChestSeconds")));
		Fx().Confetti(ChestAt + Skyward(120), 20);
		Say("PinballBumper", ChestAt, 1.2f, 1.3f);
	}
};

static TWeaponAct<FPinballAct> PinballWeapon(TEXT("Pinball"), TEXT("Balls"));
static FMergeEffect JackpotEffect(TEXT("Pinball"), TEXT("every 2,500 hits drop a chest in front of you"));

static FTunePageMaker PinballJackpotLine(TEXT("Merge effects"), 47, [](FTunePage& P, UTunePanel&)
{
	P.Action(TEXT("Pinball, Jackpot: set the ball hits to 2,490"), [] { FPinballAct::bNearJackpot = true; },
		[] { return FString::Printf(TEXT("%d / %.0f hits"), FPinballAct::ShownHits, FMergeNumbers::Get("Pinball", "Hits")); });
}, FTricks::Shown);
