#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "WeaponSendBack.h"

/**
 * Tsunami: personal wave and whale drop. A giant ring of ten whales rolls out from the car, carrying crowds along.
 * Round effect, The Big One: once per wave (when everybody has landed and more than Enemies are alive, or the tank lost
 * more than TankLost health in this wave), everybody on the map gets washed back into a soaked, dizzy, calm, weakened heap
 * at the start of the best-defended road. Flyers are pushed out and grounded; ground bosses lose BossMetres of their road.
 */
class FTsunamiAct : public FSendBackAct
{
	struct FTide
	{
		FShot W;
		FVector At = FVector::ZeroVector, Vel = FVector::ZeroVector;
		float Front = 300.f, Time = 0.f;
		bool bSeen = true;
		TSet<int32> Done;
		TArray<int32> Riders;
		FPropMemo Memo[10];
	};
	struct FSurge
	{
		bool bOn = false;
		float Time = 0.f;
		int32 Road = 0;
		FPropMemo Memo[10];
	};

	TArray<FTide> Tides;
	TArray<FWayBack> Sending;
	FSurge Surge;
	int32 SeenWave = 0;
	float WaveStartTank = 0.f;
	bool bWashedWave = false;

	static constexpr int32 MostSeen = 3;
	static constexpr float CoverMetres = 45.f;
	static constexpr float BossSlideSpeed = 16.f;
	static constexpr float SurgeDuration = 2.4f;

public:
	virtual TArray<FName> Pieces() const override { return { "FloWave" }; }
	virtual FPartClips Part() const override { return { TEXT(""), TEXT("Flippers_Wave"), 1.f }; }
	virtual void Clear() override
	{
		FSendBackAct::Clear();
		Tides.Reset();
		Sending.Reset();
		Surge = FSurge();
		SeenWave = 0;
		WaveStartTank = 0.f;
		bWashedWave = false;
	}

	virtual bool Fire(const FShot& W) override
	{
		if (!Always() && Near(CarFlat(), W.Reach, W).IsEmpty()) return false;
		int32 SeenNow = 0;
		for (const FTide& Existing : Tides) SeenNow += Existing.bSeen;
		FTide Tide;
		Tide.W = W;
		Tide.At = CarAt();
		Tide.Vel = Car() ? Car()->GetState().Velocity * 0.7f : FVector::ZeroVector;
		Tide.Time = -0.2f;
		Tide.bSeen = SeenNow < MostSeen;
		Tides.Add(MoveTemp(Tide));
		Say("TsunamiWave", CarAt());
		if (Dice().FRand() < 0.2f) After(0.6f, [this] { if (Car()) Say("TsunamiCheer", CarAt()); });
		return true;
	}

	virtual void Move(float Dt) override
	{
		MoveTides(Dt);
		if (!EffectOn())
		{
			Sending.Reset();
			Surge.bOn = false;
			return;
		}
		for (int32 i = Sending.Num() - 1; i >= 0; --i) if (!GoBack(Sending[i], Dt)) Sending.RemoveAtSwap(i);
		if (Surge.bOn)
		{
			Surge.Time += Dt;
			if (Surge.Time >= SurgeDuration) Surge.bOn = false;
		}
		const int32 CurWave = Round().Wave();
		if (CurWave != SeenWave)
		{
			SeenWave = CurWave;
			WaveStartTank = Round().TankNow();
			bWashedWave = false;
		}
		const bool bManual = AskedFor();
		if (!Fighting() && !bManual) return;
		const bool bMany = Round().QueueLeft() == 0 && Crowd().Alive() > FMath::RoundToInt(Effect(TEXT("Enemies")));
		const bool bTankHurt = (WaveStartTank - Round().TankNow()) > Effect(TEXT("TankLost"));
		if (bManual || (!bWashedWave && (bMany || bTankHurt)))
		{
			bWashedWave = true;
			WashAll();
		}
	}

	virtual void Draw() override
	{
		DrawTides();
		DrawSurge();
	}

private:
	void MoveTides(float Dt)
	{
		static const FName RideSpots[4] = { "RideSpot_1", "RideSpot_2", "RideSpot_3", "RideSpot_4" };
		const double CurTime = Now();
		for (int32 k = 0; k < Tides.Num(); ++k)
		{
			FTide& Tide = Tides[k];
			Tide.Time += Dt;
			Tide.At += FVector(Tide.Vel.X, Tide.Vel.Y, 0) * Dt;
			Tide.Vel *= FMath::Exp(-0.5f * Dt);
			if (Tide.Time < 0.f) { Tide.At = CarAt(); continue; }
			Tide.Front = FMath::Lerp(300.f, Tide.W.Reach, FMath::Min(Tide.Time / 2.f, 1.f));
			const FVector2f Center(Tide.At.X, Tide.At.Y);
			const bool bEnd = Tide.Time >= 2.f;
			const FShot TideShot = Tide.W;
			for (FSurfer* Surfer : Near(Center, Tide.Front + 60.f, TideShot))
			{
				if (Tide.Done.Contains(Surfer->Id)) continue;
				Tide.Done.Add(Surfer->Id);
				Surfer->WetUntil = FMath::Max(Surfer->WetUntil, CurTime + 2.0);
				if (!Surfer->bSurfsToCar && Tide.bSeen && Tide.Riders.Num() < 14 && Dice().FRand() < 0.6f && Crowd().Hold(*Surfer, 2.f - Tide.Time + 0.2f, ESurferClip::StadiumWave, true))
				{
					Tide.Riders.Add(Surfer->Id);
					if (Tide.Riders.Num() == 1) Say("TsunamiRide", Surfer->Pos);
					continue;
				}
				const FVector Dir = (Surfer->Pos - Tide.At).GetSafeNormal2D();
				FBlow Blow;
				Blow.Kick = Dir * Dice().FRandRange(900.f, 1500.f) + Skyward(Dice().FRandRange(600.f, 1100.f));
				Strike(*Surfer, TideShot.Damage, TideShot, Blow);
				if (!Tides.IsValidIndex(k)) return;
			}
			const float Scale = Tide.Front / 3000.f;
			FVector RiderSpots[4];
			if (!Tide.Riders.IsEmpty())
			{
				for (int32 SpotIdx = 0; SpotIdx < 4; ++SpotIdx)
				{
					const FVector Loc = Spot("FloWave", RideSpots[SpotIdx]).GetLocation();
					RiderSpots[SpotIdx] = Loc.IsNearlyZero() ? FVector(200.f * SpotIdx - 300.f, 0, 420.f) : Loc;
				}
			}
			for (int32 i = 0; i < Tide.Riders.Num(); ++i)
			{
				FSurfer* Surfer = Who(Tide.Riders[i]);
				if (!Surfer || Surfer->Mood != ESurferMood::Held) continue;
				const float Ang = ((i * 7) % 10) * 36.f;
				const FVector2f FlatAt = Center + FVector2f(FMath::Cos(FMath::DegreesToRadians(Ang)), FMath::Sin(FMath::DegreesToRadians(Ang))) * Tide.Front;
				const FTransform Flo(FPropArt::Facing(Ang + 180.f), FVector(FlatAt.X, FlatAt.Y, Floor(FlatAt, Tide.At.Z)), FVector(Scale));
				Surfer->Pos = Flo.TransformPosition(RiderSpots[i % 4]);
				Surfer->Yaw = Ang + 180.f;
				if (!bEnd) continue;
				FBlow Blow;
				Blow.Kick = Toward(Ang) * Dice().FRandRange(700.f, 1100.f) + Skyward(Dice().FRandRange(700.f, 1000.f));
				Crowd().LetGo(*Surfer, Blow.Kick);
				Strike(*Surfer, TideShot.Damage, TideShot, Blow);
				if (!Tides.IsValidIndex(k)) return;
			}
			if (Tide.bSeen && FMath::FRand() < Dt * 40.f)
			{
				const float Ang = FMath::FRand() * 2.f * PI;
				const FVector2f FlatAt = Center + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Tide.Front;
				Fx().Splash(FVector(FlatAt.X, FlatAt.Y, Floor(FlatAt, Tide.At.Z) + 100.f * Scale), 0.8f);
			}
		}
		Tides.RemoveAll([](const FTide& Tide) { return Tide.Time >= 2.4f; });
	}

	/** Road with the most tower weight within 45 m, counted the same way as Kraken's Bouncer. */
	int32 BestTowerRoad() const
	{
		const TArray<FRoad>& Roads = Round().Map().Roads;
		if (Roads.IsEmpty()) return 0;
		const float CoverCm = CoverMetres * 100.f;
		TArray<int32> Strength;
		Strength.SetNumZeroed(Roads.Num());
		for (const TObjectPtr<ATowerActor>& Tower : Round().AllTowers())
		{
			if (!Tower || Tower->IsKnockedOut()) continue;
			const FVector2f Pos2D(Tower->GetActorLocation().X, Tower->GetActorLocation().Y);
			for (int32 i = 0; i < Roads.Num(); ++i)
				if (FVector2f::Distance(Roads[i].At(Roads[i].Closest(Pos2D)), Pos2D) <= CoverCm)
					Strength[i] += 1 + Tower->Tier[0] + Tower->Tier[1];
		}
		int32 Best = 0;
		for (int32 i = 1; i < Roads.Num(); ++i) if (Strength[i] > Strength[Best]) Best = i;
		return Best;
	}

	void WashAll()
	{
		const TArray<FRoad>& Roads = Round().Map().Roads;
		if (Roads.IsEmpty()) return;
		const int32 BestRoad = BestTowerRoad();
		const double CurTime = Now();
		const float HeapM = FMath::Max(Effect(TEXT("HeapMetres")), 1.f);
		const float DizzySec = Effect(TEXT("DizzySeconds"));
		const float CalmSec = Effect(TEXT("CalmSeconds"));
		const float SoakedTaken = Effect(TEXT("SoakedTaken"));
		const float SoakedSec = Effect(TEXT("SoakedSeconds"));
		const float WeakShare = Effect(TEXT("WeakShare"));
		const float WeakSec = Effect(TEXT("WeakSeconds"));
		const float FlyerFarCm = Far(TEXT("FlyerMetres"));
		const float FlyerSec = Effect(TEXT("FlyerSeconds"));
		const float BossBackM = Effect(TEXT("BossMetres"));
		const FVector2f Tank2D = Round().Map().Tank;
		const FVector2f FallbackAway = (Roads[BestRoad].At(0.f, 0.f) - Tank2D).GetSafeNormal();

		auto ApplyDebuffs = [&](FSurfer& Surfer)
		{
			if (SoakedSec > 0.f)
			{
				Surfer.WetUntil = FMath::Max(Surfer.WetUntil, CurTime + SoakedSec);
				if (SoakedTaken > 1.f) Crowd().Wear(Surfer, SoakedTaken, SoakedSec, false);
			}
			if (WeakSec > 0.f && WeakShare > 0.f && WeakShare < 1.f) Crowd().Weaken(Surfer, WeakShare, WeakSec);
			if (CalmSec > 0.f) Surfer.NextAttack = FMath::Max(Surfer.NextAttack, CurTime + CalmSec);
			if (DizzySec > 0.f) Daze(Surfer, DizzySec);
		};

		for (FSurfer& Surfer : Crowd().Surfers)
		{
			if (!ACrowd::IsFoe(Surfer)) continue;
			if (Surfer.Info->bBoss)
			{
				if (Surfer.Info->bFlies) continue; // Flying bosses don't care.
				if (BossBackM > 0.f && CanSendBack(Surfer))
				{
					TurnAround(Surfer);
					FWayBack Back;
					Back.Id = Surfer.Id;
					Back.Left = BossBackM;
					Back.Speed = BossSlideSpeed;
					Sending.Add(Back);
				}
				continue;
			}
			if (Surfer.Info->bFlies)
			{
				if (FlyerFarCm > 0.f && FVector2f::Distance(Surfer.Flat(), Tank2D) < FlyerFarCm)
				{
					FVector2f Away = (Surfer.Flat() - Tank2D).GetSafeNormal();
					if (Away.IsNearlyZero()) Away = FallbackAway.IsNearlyZero() ? FVector2f(1.f, 0.f) : FallbackAway;
					const FVector2f Dest = Tank2D + Away * FlyerFarCm;
					Surfer.Pos = FVector(Dest.X, Dest.Y, Floor(Dest, Surfer.Pos.Z));
					Surfer.Was = Surfer.Pos;
				}
				if (FlyerSec > 0.f) Crowd().Ground(Surfer, FlyerSec);
				ApplyDebuffs(Surfer);
				continue;
			}
			if (Surfer.Mood != ESurferMood::Held)
			{
				Surfer.Road = BestRoad;
				Surfer.bFree = false;
				Surfer.Off = Dice().FRandRange(-4.f, 4.f);
				Crowd().BlowToSea(Surfer, Dice().FRandRange(0.f, HeapM));
			}
			ApplyDebuffs(Surfer);
		}

		Surge.bOn = true;
		Surge.Time = 0.f;
		Surge.Road = BestRoad;
		const FVector HeapAt = OnFloor(Roads[BestRoad].At(HeapM * 0.5f, 0.f), CarAt().Z);
		Fx().Splash(HeapAt + Skyward(120), 2.5f);
		Say("TsunamiWave", CarAt(), 1.2f, 0.75f);
		Say("TsunamiCheer", CarAt());
		Shake(CarAt(), 0.4f);
	}

	void DrawTides()
	{
		static FVector2f RingDir[20];
		static bool bRingInit = false;
		if (!bRingInit)
		{
			bRingInit = true;
			for (int32 k = 0; k < 20; ++k)
			{
				const float Rad = FMath::DegreesToRadians(k * 18.f);
				RingDir[k] = FVector2f(FMath::Cos(Rad), FMath::Sin(Rad));
			}
		}
		for (FTide& Tide : Tides)
		{
			if (!Tide.bSeen || Tide.Time < 0.f) continue;
			const float Scale = Tide.Front / 3000.f;
			const float Sink = FMath::Clamp((Tide.Time - 2.f) / 0.4f, 0.f, 1.f);
			const FVector2f Center2D(Tide.At.X, Tide.At.Y);
			const auto GroundDir = [&](const FVector2f& Dir) { const FVector2f FlatP = Center2D + Dir * Tide.Front; return FVector(FlatP.X, FlatP.Y, Floor(FlatP, Tide.At.Z)); };
			FVector Edges[10];
			for (int32 i = 0; i < 10; ++i) Edges[i] = GroundDir(RingDir[i * 2 + 1]);
			for (int32 i = 0; i < 10; ++i)
			{
				const float Ang = i * 36.f;
				const FVector Pos = GroundDir(RingDir[i * 2]), LeftP = Edges[(i + 9) % 10], RightP = Edges[i];
				const FQuat Lean(FVector(RingDir[i * 2].X, RingDir[i * 2].Y, 0.f), -FMath::Atan2(float(RightP.Z - LeftP.Z), float(FVector::Dist2D(RightP, LeftP))));
				Put("FloWave", FTransform(Lean * FPropArt::Facing(Ang + 180.f), Pos - Skyward(500.f * Scale * Sink), FVector(Scale, Scale * FMath::Max(Tide.W.Look, 0.6f), Scale * Tide.W.Look)), "Flo_StadiumWave", Tide.Time + i * 0.08f, &Tide.Memo[i]);
			}
		}
	}

	void DrawSurge()
	{
		if (!Surge.bOn || !Round().Map().Roads.IsValidIndex(Surge.Road)) return;
		const FRoad& BestR = Round().Map().Roads[Surge.Road];
		const float Alpha = FMath::Clamp(Surge.Time / 1.8f, 0.f, 1.f);
		const float Sink = FMath::Clamp((Surge.Time - 1.8f) / 0.6f, 0.f, 1.f);
		const float AlongNow = FMath::Lerp(BestR.Length(), 0.f, Alpha);
		const FVector2f Fwd = BestR.Forward(AlongNow);
		const FVector2f Side(-Fwd.Y, Fwd.X);
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(-Fwd.Y, -Fwd.X));
		const FVector2f Mid = BestR.At(AlongNow, 0.f);
		for (int32 i = 0; i < 10; ++i)
		{
			const float Offset = (i - 4.5f) * 1400.f;
			const FVector2f FlatP = Mid + Side * Offset;
			const FVector Pos = OnFloor(FlatP, CarAt().Z) - Skyward(600.f * Sink);
			Put("FloWave", FTransform(FPropArt::Facing(Yaw), Pos, FVector(2.2f)), "Flo_StadiumWave", Surge.Time + i * 0.06f, &Surge.Memo[i]);
		}
	}
};

static TWeaponAct<FTsunamiAct> TsunamiWeapon(TEXT("Tsunami"), TEXT("Waves"));
static FMergeEffect BigOneEffect(TEXT("Tsunami"), TEXT("once a wave, everybody gets washed back into one heap"));
