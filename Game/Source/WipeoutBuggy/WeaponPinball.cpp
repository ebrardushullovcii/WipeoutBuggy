#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "RoundGame.h"
#include "TunePanel.h"
#include "WeaponMerge.h"
#include "PhoneRealCpu.h"
#include "WeaponTrick.h"

/**
 * Pinball: beach ball and boomerang surfboard. Giant balls and boards bounce between crowds and grow with every bounce.
 * Round effect, Jackpot: every hit of a ball counts, on bosses too. Every Hits hits the machine on the car goes wild for a moment,
 * and a normal chest pops out 8 m in front of the car and stays for ChestSeconds. At most PerWave of them come in one wave.
 * A jackpot that is full when the wave has had its chests waits for the next wave. Its numbers are the Pinball rows of data/merge_effect_stats.csv.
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
	/** The show of one jackpot. Time is below 0 while there is none. Waiting ones follow, one after the other. */
	struct FJackpot { float Time = -1.f, Sparks = 0.f; int32 Waiting = 0, Rings = 0; bool bChest = false; FVector Chest = FVector::ZeroVector; };
	FJackpot Show;

	static constexpr int32 MostSeen = 8;
	// The chest pops out at 2.4 s of the sound, and the light stays on it a little longer so nobody drives past it.
	static constexpr float Pops = 2.4f, ShowEnds = 6.5f, ChestAhead = 800.f;
	/** A bell for every fifth of the way to the next jackpot. */
	static constexpr int32 Bells = 5;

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
		Show = FJackpot();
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
		if (AskedFor()) ++Show.Waiting;
		if (!EffectOn()) Show = FJackpot();
		// A full jackpot that had to wait for the next wave.
		else if (Fighting()) CountJackpotHits(0);
		MoveShow(Dt);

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
				Put(WB_HOT_NAME("Boing"), FTransform(FPropArt::Facing(Yaw), Ball.At, FVector(Ball.Radius / 200.f * Gone * Ball.W.Look)), Ball.Hits % 4 == 3 ? WB_HOT_NAME("Boing_Flip") : WB_HOT_NAME("Boing_Bounce"), Ball.Time * ClipSeconds(WB_HOT_NAME("Boing"), WB_HOT_NAME("Boing_Bounce")), &Ball.Memo);
			else
				Put(WB_HOT_NAME("Bonk"), FTransform(FPropArt::Facing(Yaw + Ball.Spin * 0.4f), Ball.At, FVector(Ball.Radius / 225.f * Gone * Ball.W.Look)), WB_HOT_NAME("Bonk_Bounce"), Ball.Time * ClipSeconds(WB_HOT_NAME("Bonk"), WB_HOT_NAME("Bonk_Bounce")), &Ball.Memo);
		}
		if (Show.Time < 0.f || !Car()) return;
		if (!Show.bChest)
		{
			// A column of gold out of the machine that gets wider until the chest pops out.
			const FVector From = Machine();
			const float Grown = Eased(Show.Time / Pops);
			Fx().LightBeam(From, From + Skyward(2600), 120.f + 260.f * Grown, Sun, 1.6f, 0.3f);
			Fx().LightBeam(From, From + Skyward(2600), 50.f + 90.f * Grown, FLinearColor::White, 2.f, 0.3f);
			return;
		}
		// And then one on the chest, which fades away.
		const float Fade = 1.f - Eased((Show.Time - Pops - 2.f) / (ShowEnds - Pops - 2.f));
		Fx().LightBeam(Show.Chest, Show.Chest + Skyward(3500), 420.f, Sun, 1.4f, 0.3f * Fade);
		Fx().LightBeam(Show.Chest, Show.Chest + Skyward(3500), 160.f, FLinearColor::White, 1.8f, 0.26f * Fade);
	}

private:
	void CountJackpotHits(int32 Added)
	{
		const int32 Need = FMath::Max(FMath::RoundToInt(Effect(TEXT("Hits"))), 1);
		const int32 Cap = FMath::Max(FMath::RoundToInt(Effect(TEXT("PerWave"))), 0);
		const int32 Before = JackpotHits;
		JackpotHits += Added;
		while (JackpotHits >= Need && WaveChests < Cap)
		{
			JackpotHits -= Need;
			++WaveChests;
			++Show.Waiting;
		}
		// Once the wave has had its chests, one more jackpot fills up and waits. More than that would be lost anyway.
		JackpotHits = FMath::Min(JackpotHits, Need);
		// A bell and a few sparks on the machine for every fifth of the way, each a bit higher than the last.
		const int32 Step = JackpotHits * Bells / Need;
		if (Added > 0 && Step > Before * Bells / Need && Step < Bells && Car())
		{
			const FVector At = Machine();
			Fx().Burst(At, 4 + 2 * Step, 0.6f, Sun, FLinearColor::White, 1.6f);
			Say("PinballBumper", At, 0.9f, 1.f + 0.09f * Step);
		}
	}

	/** Above the machine on the car. */
	FVector Machine() const { return PartPlace().GetLocation() + Skyward(120); }

	void MoveShow(float Dt)
	{
		if (Show.Time < 0.f)
		{
			if (Show.Waiting <= 0 || !Car() || Round().IsOver()) return;
			--Show.Waiting;
			Show.Time = 0.f; Show.Sparks = 0.f; Show.Rings = 0; Show.bChest = false;
			// The reels go wild and every bell rings.
			Say("jackpot", CarAt());
			Shake(CarAt(), 0.4f);
			Fx().Confetti(Machine(), 40);
			return;
		}
		Show.Time += Dt;
		if (!Car() || Round().IsOver()) { Show.Time = -1.f; return; }
		if (!Show.bChest)
		{
			// Gold out of the machine, faster and faster, and three rings around the car.
			for (Show.Sparks += Dt * (10.f + 22.f * Show.Time / Pops); Show.Sparks >= 1.f; Show.Sparks -= 1.f)
				Fx().Burst(Machine() + FMath::VRand() * 60., 5, 0.9f + 0.5f * Show.Time / Pops, Sun, FMath::RandBool() ? FLinearColor::White : Pinky, 2.2f, 700.f);
			if (Show.Time >= Show.Rings * 0.8f && Show.Rings < 3) { Fx().Ring(CarAt(), 700.f + 500.f * Show.Rings, Sun, 0.6f); ++Show.Rings; }
			if (Show.Time < Pops) return;
			PopChest();
			return;
		}
		if (Show.Time >= ShowEnds) Show.Time = -1.f;
	}

	/** In front of where the car is going, so that a fast one doesn't drive under it while it falls. */
	void PopChest()
	{
		Show.bChest = true;
		ALootField* Loot = Round().Loot();
		if (!Loot) { Show.Time = -1.f; return; }
		const FVector Speed = Car()->GetState().Velocity;
		const FVector InFront = CarAt() + Ahead() * ChestAhead + FVector(Speed.X, Speed.Y, 0.) * 0.9;
		const int32 Had = Loot->Chests().Num();
		// The sound of the jackpot has the chest's own in it.
		Loot->Drop(OnFloor(FVector2f(InFront.X, InFront.Y), CarAt().Z), false, Effect(TEXT("ChestSeconds")), true);
		Show.Chest = Loot->Chests().Num() > Had ? Loot->Chests().Last().At : FVector(InFront.X, InFront.Y, CarAt().Z);
		Fx().Confetti(Show.Chest + Skyward(160), 60);
		Fx().Burst(Show.Chest + Skyward(80), 24, 1.8f, Sun, FLinearColor::White, 2.5f);
		Fx().Ring(Show.Chest, 600.f, Sun, 0.5f);
		Fx().Ring(Show.Chest, 1100.f, FLinearColor::White, 0.8f);
		Shake(Show.Chest, 0.7f);
	}
};

static TWeaponAct<FPinballAct> PinballWeapon(TEXT("Pinball"), TEXT("Balls"));
static FMergeEffect JackpotEffect(TEXT("Pinball"), TEXT("every 2,500 hits, a chest pops out in front of you"));

static FTunePageMaker PinballJackpotLine(TEXT("Merge effects"), 47, [](FTunePage& P, UTunePanel&)
{
	P.Action(TEXT("Pinball, Jackpot: set the ball hits to 2,490"), [] { FPinballAct::bNearJackpot = true; },
		[] { return FString::Printf(TEXT("%d / %.0f hits"), FPinballAct::ShownHits, FMergeNumbers::Get("Pinball", "Hits")); });
}, FTricks::Shown);
