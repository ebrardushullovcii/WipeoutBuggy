#include "BuggyPawn.h"
#include "FxField.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "WaveFoot.h"
#include "WeaponMapShow.h"
#include "WeaponSendBack.h"

/**
 * Tsunami: personal wave and whale drop. A giant ring of ten whales rolls out from the car, carrying crowds along.
 * Round effect, the Big One: once per wave, when everybody has landed and more than Enemies are alive, or when the tank has lost
 * more than TankLost health in this wave. A siren, then one closed wave as wide as the map with giant Flos on it. It starts behind
 * the tank and carries everybody on its crest to the beach of the road with the most towers, where they land in one heap: soaked, dizzy,
 * calm and weak. Flyers near the tank are carried out and stay on the ground, and bosses on the ground lose BossMetres of their road.
 * It does no damage of its own, and its numbers are the Tsunami rows of data/merge_effect_stats.csv.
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
	/** Somebody the Big One has not reached yet, and how far along its way that one stands, in cm. */
	struct FAhead { float Along = 0.f; int32 Id = 0; };
	/** Somebody on the crest. Side and Back are where that one rides, HeapAlong and HeapSide where it comes down, all in cm seen from the heap. Flyers get off earlier. */
	struct FRider { int32 Id = 0; float Side = 0.f, Back = 0.f, Since = 0.f, HeapAlong = 0.f, HeapSide = 0.f, RoadAt = 0.f, RoadOff = 0.f, Bob = 0.f; bool bFlyer = false; };
	/** The Big One. Stage 0: nothing. 1: the siren. 2: the wave crosses the map. 3: the Flos sink into the beach. */
	struct FBigOne
	{
		static constexpr int32 Spans = 12;
		int32 Stage = 0, Road = 0, Next = 0;
		float Time = 0.f, Age = 0.f;
		/** The middle of the heap, the way the wave rolls, and its left. Along that way the heap is at 0 and the wave starts at Start, which is below 0. */
		FVector2f Heap = FVector2f::ZeroVector, Way = FVector2f(1.f, 0.f), Left = FVector2f(0.f, 1.f);
		/** Wide is the width of one piece of the wave, Total that of all of them. */
		float Start = 0.f, Front = 0.f, Middle = 0.f, Wide = 2000.f, Total = 24000.f, TankAlong = 0.f, Foam = 0.f, Rumble = 0.f;
		/** How high the heap lies, and from where the wave looks down for its ground. */
		float HeapHigh = 0.f, Sky = 0.f;
		TArray<FAhead> Ahead;
		TArray<FRider> Riders;
		/** Too heavy to carry, or busy: they are put down with the others at the end. */
		TArray<int32> Late;
		/** Everybody who came down in the heap, and when they have had time to get up and be dizzy. */
		TArray<int32> Heaped;
		double DizzyAt = -1.0, ScatterAt = -1.0;
		/** The ground under the ends of the wave's pieces. */
		float Ground[Spans + 1] = {};
		FPropMemo Memo[10];
	};

	TArray<FTide> Tides;
	/** A boss on his way back, and how high his own wave has lifted him by now, in cm. */
	struct FBossRide : FWayBack { float Up = 0.f; };
	TArray<FBossRide> Sending;
	FBigOne Big;
	int32 SeenWave = 0, SeenRound = 0;
	float TankWas = 0.f, TankLost = 0.f;
	bool bWashedWave = false;
	/** The foam where the Big One meets the ground, and whether it was shown lately. */
	FInstancePool FootRolls;
	bool bRolls = false;

	static constexpr int32 MostSeen = 3;
	static constexpr float CoverMetres = 45.f;
	static constexpr float BossSlideSpeed = 16.f;
	// The siren howls for 3 s before the wave comes, as long as in its sound. The wave takes 5 s for the map, however big that is, and its sound is made for that too.
	static constexpr float Warns = 3.f, Crosses = 5.f, Sinks = 1.4f;
	/** One Flo is this wide at size 1, in cm: a tenth of a ring of 30 m. On a wide map they grow, but never beyond this many times that. */
	static constexpr float FloWide = 1850.f, TallestFlo = 2.6f, BiggestFlo = 5.f;
	/** The wave is one model laid end to end this many times, so it can follow the ground. One of them is SpanWide cm long at size 1. */
	static constexpr int32 Spans = FBigOne::Spans, MostFlos = 10;
	static constexpr float SpanWide = 2000.f;
	/** Where the crest is in the wave's model at size 1, in cm: ahead of its middle, and above the ground. */
	static constexpr float CrestAhead = 86.f, CrestHigh = 337.f;
	/** Neighbours are tucked into each other: every piece is this much longer than its place, and every second one this much bigger, so the two never lie in the same plane and no crack opens where the ground bends. The model has a streak of foam at both ends that lies over the seam. */
	static constexpr float Overlap = 1.03f, Outer = 1.006f;
	/** A boss gets a short wave of his own under his feet, of this size. */
	static constexpr float BossWave = 1.f;
	/** It rises this far behind the last one it has to take along, in cm. */
	static constexpr float Behind = 2500.f;
	/** The heap is this wide to each side of the road, in cm. From the first to the last frame after landing, everybody has got up after this many seconds. */
	static constexpr float HeapHalf = 300.f, UpAgain = 1.6f;
	/** The foam at the wave's foot: one roll every so many cm, shown up to this far from the camera, and half as thick as this share of the wave's height. */
	static constexpr float RollStep = 380.f, RollsFar = 10500.f, RollThick = 0.10f;

public:
	virtual TArray<FName> Pieces() const override { return { "FloWave", "BigWave", "BigWaveEnd_L", "BigWaveEnd_R", "BigFlo", "BigFoam" }; }
	virtual FPartClips Part() const override { return { TEXT(""), TEXT("Flippers_Wave"), 1.f }; }
	virtual void Prewarm() override { if (!FootRolls.Mesh && Arms) FootRolls.Mesh = FWaveFoot::MakeRoll(Arms); }
	virtual void Clear() override
	{
		FSendBackAct::Clear();
		Tides.Reset();
		FBigWaveShow::Clear();
		SetDown();
		Big = FBigOne();
		SeenWave = SeenRound = 0;
		TankWas = TankLost = 0.f;
		bWashedWave = false;
	}

	virtual bool Fire(const FShot& W) override
	{
		// While the siren howls and the wave rolls, the car's own ring waits. Otherwise it clears the crowd before the wave gets there, and nobody is left to ride it.
		if (bHoldRing && (Big.Stage == 1 || Big.Stage == 2)) return false;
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
		if (!EffectOn() || Round().IsOver())
		{
			SetDown();
			CallOff();
			return;
		}
		for (int32 i = Sending.Num() - 1; i >= 0; --i)
		{
			// A boss rides back on a wave of his own, up on its crest. At the end of his way it lets him down before it is gone.
			FBossRide& B = Sending[i];
			const bool bGoing = GoBack(B, Dt);
			FSurfer* S = Who(B.Id);
			B.Up = FMath::FInterpTo(B.Up, bGoing ? BossUp(B) : 0.f, Dt, 6.f);
			if (!S || S->bDead || (!bGoing && B.Up < 3.f))
			{
				if (S && !S->bDead) S->Pos.Z = Floor(S->Flat(), S->Pos.Z);
				Sending.RemoveAtSwap(i);
				continue;
			}
			S->Pos.Z = Floor(S->Flat(), S->Pos.Z) + B.Up;
		}
		// What the tank lost in this wave. Whatever fills it up again in between doesn't take that back.
		const int32 CurWave = Round().Wave();
		const float TankNow = Round().TankNow();
		if (CurWave != SeenWave || Round().Serial != SeenRound)
		{
			SeenWave = CurWave; SeenRound = Round().Serial;
			TankLost = 0.f;
			bWashedWave = false;
		}
		else TankLost += FMath::Max(TankWas - TankNow, 0.f);
		TankWas = TankNow;

		const bool bManual = AskedFor();
		if (Big.Stage == 0 && (bManual || (Fighting() && !bWashedWave)))
		{
			const bool bMany = Round().QueueLeft() == 0 && Crowd().Alive() > FMath::RoundToInt(Effect(TEXT("Enemies")));
			if (bManual || bMany || TankLost > Effect(TEXT("TankLost"))) { bWashedWave = true; Warn(); }
		}
		MoveBigOne(Dt);
	}

	virtual void Draw() override
	{
		DrawTides();
		DrawBigOne();
		DrawRolls();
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

	/** The road with the most towers along it, counted as for the Kraken's Bouncer and with its metres. */
	int32 BestTowerRoad() const
	{
		const TArray<FRoad>& Roads = Round().Map().Roads;
		if (Roads.IsEmpty()) return 0;
		const float KrakenCover = FMergeNumbers::Get("Kraken", "CoverMetres"), CoverCm = (KrakenCover > 0.f ? KrakenCover : CoverMetres) * 100.f;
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

	// ---- the round effect: the Big One

	/** How high a boss should stand on his own wave, in cm. It rises under him at the start and sinks towards the end of his way. */
	float BossUp(const FWayBack& B) const
	{
		const float All = FMath::Max(Effect(TEXT("BossMetres")), 1.f), Ramp = FMath::Min(4.f, All * 0.3f);
		return CrestHigh * BossWave * Eased(FMath::Min(All - B.Left, B.Left) / Ramp);
	}
	/** Nobody is sent back any more, and whoever was on the way stands on the ground again. */
	void SetDown()
	{
		for (const FBossRide& B : Sending) if (FSurfer* S = Who(B.Id)) S->Pos.Z = Floor(S->Flat(), S->Pos.Z);
		Sending.Reset();
	}

	/** Where a place is along the wave's way and to its left, in cm from the heap, and back. */
	float AlongOf(const FVector2f& P) const { return FVector2f::DotProduct(P - Big.Heap, Big.Way); }
	float SideOf(const FVector2f& P) const { return FVector2f::DotProduct(P - Big.Heap, Big.Left); }
	FVector2f OnWay(float Forth, float Side) const { return Big.Heap + Big.Way * Forth + Big.Left * Side; }
	/** The ends of the wave's pieces, from the right to the left. */
	float EndSide(int32 i) const { return Big.Middle + (i - Spans * 0.5f) * Big.Wide; }
	/** How big the Flos and their wave are. On a wider map they grow by themselves, and the F1 line scales that. */
	float Tall() const { return FMath::Clamp(FMath::Min(Big.Total / 10.f / FloWide, TallestFlo) * FloSize, 0.3f, BiggestFlo); }
	/** The crest of the wave: how far it is ahead of the wave's middle and how high above the ground, in cm. */
	float CrestAt() const { return CrestAhead * Tall(); }
	float CrestUp() const { return CrestHigh * Tall(); }
	/** As many Flos as fit side by side at their size, and where each one is. */
	int32 FloCount() const { return FMath::Clamp(FMath::FloorToInt(Big.Total / (FloWide * Tall() * 0.75f)), 3, MostFlos); }
	float FloSide(int32 i, int32 Count) const { return Big.Middle + (i + 0.5f - Count * 0.5f) * Big.Total / Count; }
	/** The ground under the wave at that place of its width. */
	float GroundAt(float Side) const
	{
		const float At = FMath::Clamp((Side - EndSide(0)) / Big.Wide, 0.f, Spans - 0.001f);
		const int32 i = FMath::FloorToInt(At);
		return FMath::Lerp(Big.Ground[i], Big.Ground[i + 1], At - i);
	}
	FVector HeapAt() const { return FVector(Big.Heap.X, Big.Heap.Y, Big.HeapHigh); }
	float HeapMetres() const { return FMath::Max(Effect(TEXT("HeapMetres")), 1.f); }

	/** The siren. It works out where the wave comes from and where it puts everybody down, so the rings on the beach can already show the place. */
	void Warn()
	{
		const TArray<FRoad>& Roads = Round().Map().Roads;
		if (Roads.IsEmpty()) return;
		Big = FBigOne();
		Big.Stage = 1;
		Big.Road = BestTowerRoad();
		const FRoad& Beach = Roads[Big.Road];
		const float Half = FMath::Min(HeapMetres(), FMath::Max(Beach.Length(), 1.f)) * 0.5f;
		const FVector2f Tank2D = Round().Map().Tank;
		Big.Heap = Beach.At(Half);
		// From behind the tank out to the beach. If that road starts beside the tank, down the road instead.
		FVector2f Out = Big.Heap - Tank2D;
		if (Out.SizeSquared() < FMath::Square(2000.f)) Out = -Beach.Forward(Half);
		Big.Way = Out.GetSafeNormal();
		if (Big.Way.IsNearlyZero()) Big.Way = FVector2f(1.f, 0.f);
		Big.Left = FVector2f(-Big.Way.Y, Big.Way.X);
		// As wide as the map with all its roads. It rises a little behind the tank and the car, or behind whoever is farther back when it sets off,
		// so it spends its seconds on the crowd and not on the empty end of the map.
		float Least = 0.f, Most = 0.f;
		const auto Cover = [&](const FVector2f& P) { const float Side = SideOf(P); Least = FMath::Min(Least, Side); Most = FMath::Max(Most, Side); };
		for (const FRoad& R : Roads) for (float Metres = 0.f; Metres <= R.Length(); Metres += 5.f) Cover(R.At(Metres));
		Cover(Tank2D); Cover(CarFlat());
		Big.Start = Big.Front = FMath::Min3(AlongOf(Tank2D), AlongOf(CarFlat()), 0.f) - Behind;
		Big.Middle = (Least + Most) * 0.5f;
		Big.Total = FMath::Max(Most - Least + 4000.f, FloWide * 10.f);
		Big.Wide = Big.Total / Spans;
		Big.TankAlong = AlongOf(Tank2D);
		Big.Sky = FMath::Max(TankAt().Z, CarAt().Z) + 3000.f;
		Big.HeapHigh = Floor(Big.Heap, Big.Sky);
		for (int32 i = 0; i <= Spans; ++i) Big.Ground[i] = Floor(OnWay(Big.Front, EndSide(i)), Big.Sky);
		Say("bigone_siren", CarAt());
		Fx().Ring(CarAt(), 1400.f, Sea, 0.7f);
		Fx().Ring(HeapAt() + Skyward(30), HeapMetres() * 100.f, Sea, 0.9f);
	}

	/** The wave sets off. From here on it knows who is in its way, from the first one it reaches to the last. */
	void Roll()
	{
		Big.Stage = 2; Big.Time = 0.f;
		Big.Ahead.Reset();
		for (const FSurfer& S : Crowd().Surfers) if (ACrowd::IsFoe(S)) Big.Ahead.Add({ AlongOf(S.Flat()), S.Id });
		Big.Ahead.Sort([](const FAhead& A, const FAhead& B) { return A.Along != B.Along ? A.Along < B.Along : A.Id < B.Id; });
		// Somebody behind where it starts would be left out.
		if (Big.Ahead.Num() && Big.Ahead[0].Along - Behind < Big.Start) Big.Start = Big.Front = Big.Ahead[0].Along - Behind;
		Big.Next = 0;
		Say("bigone_wave", CarAt());
		Shake(CarAt(), 0.35f);
	}

	void MoveBigOne(float Dt)
	{
		if (Big.DizzyAt >= 0.0 && Now() >= Big.DizzyAt) Dizzy();
		if (Big.ScatterAt >= 0.0 && Now() >= Big.ScatterAt) Apart();
		if (Big.Stage == 0) return;
		const float Before = Big.Time;
		Big.Time += Dt; Big.Age += Dt;
		if (Big.Stage == 1)
		{
			// One ring a second where they will land. The siren is for whoever looks the other way.
			if (FMath::FloorToInt(Big.Time) != FMath::FloorToInt(Before)) Fx().Ring(HeapAt() + Skyward(30), HeapMetres() * 100.f, Sea, 0.9f);
			if (Big.Time >= Warns) Roll();
			return;
		}
		if (Big.Stage == 3) { if (Big.Time >= Sinks) Big.Stage = 0; return; }

		const float Gone = FMath::Min(Big.Time / Crosses, 1.f);
		Big.Front = Big.Start * (1.f - Gone);
		for (int32 i = 0; i <= Spans; ++i) Big.Ground[i] = FMath::FInterpTo(Big.Ground[i], Floor(OnWay(Big.Front, EndSide(i)), Big.Sky), Dt, 5.f);
		while (Big.Next < Big.Ahead.Num() && Big.Ahead[Big.Next].Along <= Big.Front) Take(Big.Ahead[Big.Next++].Id);
		Carry();
		// What you see of it: the foot of the wave lifts whoever it reaches, and carries them up to the crest. Where they count as standing stays as it is.
		FBigWaveShow::bOn = bPickUp;
		FBigWaveShow::From = Big.Heap; FBigWaveShow::Way = Big.Way; FBigWaveShow::Front = Big.Front;
		FBigWaveShow::Unit = CrestUp() / 1.02f; FBigWaveShow::Clock = Big.Time;

		// Spray along the whole front, and half of it where the driver looks.
		const float CarSide = SideOf(CarFlat());
		for (Big.Foam += Dt * 36.f; Big.Foam >= 1.f; Big.Foam -= 1.f)
		{
			const float Side = FMath::RandBool() ? FMath::FRandRange(EndSide(0), EndSide(Spans)) : FMath::Clamp(CarSide + FMath::FRandRange(-5000.f, 5000.f), EndSide(0), EndSide(Spans));
			const FVector2f P = OnWay(Big.Front + CrestAt() * 2.2f, Side);
			Fx().Splash(FVector(P.X, P.Y, GroundAt(Side) + FMath::FRandRange(60.f, CrestUp())), FMath::FRandRange(1.f, 2.2f), EFxLook::Water, FVector(Big.Way.X, Big.Way.Y, 0.4f) * 700.f);
		}
		// The ground trembles as it comes closer.
		if ((Big.Rumble -= Dt) <= 0.f)
		{
			Big.Rumble = 0.2f;
			const FVector2f P = OnWay(Big.Front, FMath::Clamp(CarSide, EndSide(0), EndSide(Spans)));
			Shake(FVector(P.X, P.Y, CarAt().Z), 0.45f);
		}
		if (Gone >= 1.f) Land();
	}

	/** The front has reached this one. */
	void Take(int32 Id)
	{
		FSurfer* S = Who(Id);
		if (!S || !ACrowd::IsFoe(*S)) return;
		const float Rest = FMath::Max(Crosses - Big.Time, 0.f);
		if (S->Info->bBoss)
		{
			// Flying bosses don't care. The others lose a bit of their road, and can go on fighting.
			const float Metres = Effect(TEXT("BossMetres"));
			if (S->Info->bFlies || Metres <= 0.f || !CanSendBack(*S) || Sending.ContainsByPredicate([Id](const FBossRide& B) { return B.Id == Id; })) return;
			TurnAround(*S);
			FBossRide Back; Back.Id = Id; Back.Left = Metres; Back.Speed = BossSlideSpeed;
			Sending.Add(Back);
			S->WetUntil = FMath::Max(S->WetUntil, Now() + 3.0);
			Fx().Splash(S->Pos + Skyward(200), 2.5f);
			return;
		}
		S->WetUntil = FMath::Max(S->WetUntil, Now() + Rest + 2.0);
		if (S->Info->bFlies)
		{
			// Whoever flies close to the tank is carried out. Farther away it only brings them down.
			if (Rest > 0.2f && FVector2f::Distance(S->Flat(), Round().Map().Tank) < Far(TEXT("FlyerMetres")) && Crowd().Hold(*S, Rest + 0.5f, ESurferClip::StadiumWave, true))
			{
				FRider R; R.Id = Id; R.bFlyer = true; R.Side = SideOf(S->Flat()); R.Since = Big.Front; R.Bob = Dice().FRand();
				Big.Riders.Add(R); FBigWaveShow::Taken.Add(Id, Big.Time);
			}
			else PutDown(*S);
			return;
		}
		if (Rest > 0.3f && Round().Map().Roads.IsValidIndex(Big.Road) && Crowd().Hold(*S, Rest + 0.5f, ESurferClip::StadiumWave, true))
		{
			S->Lure = 0; S->bLureThere = false; S->AngryUntil = 0;
			FRider R; R.Id = Id; R.Side = SideOf(S->Flat()); R.Since = Big.Front; R.Bob = Dice().FRand();
			R.Back = Dice().FRandRange(-1.f, 1.f);
			R.RoadAt = Dice().FRandRange(0.f, HeapMetres()); R.RoadOff = Dice().FRandRange(-HeapHalf, HeapHalf);
			const FVector2f Lands = Round().Map().Roads[Big.Road].At(R.RoadAt, R.RoadOff);
			R.HeapAlong = AlongOf(Lands); R.HeapSide = SideOf(Lands);
			Big.Riders.Add(R); FBigWaveShow::Taken.Add(Id, Big.Time);
			if (Big.Riders.Num() == 1) Say("TsunamiRide", S->Pos);
			return;
		}
		Big.Late.Add(Id);
	}

	/** Everybody on the crest rides along, and drifts over to the place in the heap that is theirs. */
	void Carry()
	{
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Big.Way.Y, Big.Way.X)), FlyerFar = Far(TEXT("FlyerMetres"));
		// Everybody stands on top of the crest, where the foam is, and the wave keeps tossing them up, so you see them against the sky from both sides.
		const float Top = CrestUp() + 40.f, Deep = 110.f * Tall(), Toss = FMath::Min(140.f * Tall(), 420.f);
		const int32 Count = FloCount();
		const float Each = Big.Total / Count, Body = 250.f * Tall();
		const FVector2f Tank2D = Round().Map().Tank;
		for (int32 i = Big.Riders.Num() - 1; i >= 0; --i)
		{
			const FRider R = Big.Riders[i];
			FSurfer* S = Who(R.Id);
			if (!S || S->Mood != ESurferMood::Held)
			{
				// Beaten on the way, or somebody else has got hold of them.
				if (S && !R.bFlyer) Big.Late.Add(R.Id);
				Big.Riders.RemoveAtSwap(i);
				continue;
			}
			const float Mix = R.bFlyer ? 0.f : Eased((Big.Front - R.Since) / FMath::Max(-R.Since, 1.f));
			float Side = FMath::Lerp(R.Side, R.HeapSide, Mix);
			// Nobody rides inside a Flo. Whoever would is beside her.
			const float Mid = FloSide(FMath::Clamp(FMath::FloorToInt((Side - EndSide(0)) / Each), 0, Count - 1), Count);
			Side = Mid + (Side < Mid ? -1.f : 1.f) * FMath::Lerp(FMath::Min(Body, Each * 0.4f), Each * 0.5f, FMath::Min(FMath::Abs(Side - Mid) / (Each * 0.5f), 1.f));
			const FVector2f P = OnWay(Big.Front + FMath::Lerp(CrestAt() + R.Back * Deep, R.HeapAlong, Mix), Side);
			S->Pos = FVector(P.X, P.Y, GroundAt(Side) + Top + Toss * FMath::Abs(FMath::Sin(Big.Time * 3.4f + R.Bob * PI)));
			S->Yaw = Yaw;
			if (!R.bFlyer || Big.Front < Big.TankAlong || FVector2f::Distance(P, Tank2D) < FlyerFar) continue;
			Crowd().LetGo(*S, FVector(Big.Way.X, Big.Way.Y, 0.f) * 300. + Skyward(200));
			PutDown(*S);
			Big.Riders.RemoveAtSwap(i);
		}
	}

	/** Soaked, harmless for a while, and flyers stay on the ground. */
	void PutDown(FSurfer& S) const
	{
		const float SoakedSeconds = Effect(TEXT("SoakedSeconds")), Taken = Effect(TEXT("SoakedTaken")), WeakShare = Effect(TEXT("WeakShare")), WeakSeconds = Effect(TEXT("WeakSeconds")), Calm = Effect(TEXT("CalmSeconds"));
		if (SoakedSeconds > 0.f)
		{
			S.WetUntil = FMath::Max(S.WetUntil, Now() + SoakedSeconds);
			if (Taken > 1.f) Crowd().Wear(S, Taken, SoakedSeconds);
		}
		if (WeakSeconds > 0.f && WeakShare >= 0.f && WeakShare < 1.f) Crowd().Weaken(S, WeakShare, WeakSeconds);
		if (Calm > 0.f) S.NextAttack = FMath::Max(S.NextAttack, Now() + Calm);
		if (S.Info->bFlies && Effect(TEXT("FlyerSeconds")) > 0.f) Crowd().Ground(S, Effect(TEXT("FlyerSeconds")));
	}

	/** The wave breaks on the beach and puts everybody down in one heap. */
	void Land()
	{
		Big.Stage = 3; Big.Time = 0.f;
		FBigWaveShow::Clear();
		// Whoever stood beyond the heap gets there without a ride.
		while (Big.Next < Big.Ahead.Num()) Take(Big.Ahead[Big.Next++].Id);
		const bool bRoad = Round().Map().Roads.IsValidIndex(Big.Road);
		for (const FRider& R : Big.Riders)
		{
			FSurfer* S = Who(R.Id);
			if (!S || S->Mood != ESurferMood::Held) continue;
			// They tumble off the crest and fall the last bit.
			Crowd().LetGo(*S, FVector(Big.Way.X, Big.Way.Y, 0.f) * Dice().FRandRange(80.f, 320.f) + FVector(Big.Left.X, Big.Left.Y, 0.f) * Dice().FRandRange(-160.f, 160.f) + Skyward(Dice().FRandRange(120.f, 380.f)));
			PutDown(*S);
			if (R.bFlyer || !bRoad) continue;
			S->Road = Big.Road; S->Along = R.RoadAt; S->Off = S->WantOff = R.RoadOff;
			S->bFree = false; S->Gate = INDEX_NONE; S->Tower = INDEX_NONE;
			S->SpinSpeed = Dice().FRandRange(-260.f, 260.f);
			Big.Heaped.Add(R.Id);
		}
		for (const int32 Id : Big.Late)
		{
			FSurfer* S = Who(Id);
			if (!S || !ACrowd::IsFoe(*S) || S->Info->bBoss) continue;
			PutDown(*S);
			if (!bRoad || S->Mood == ESurferMood::Held || Crowd().InAir(*S)) continue;
			S->Road = Big.Road; S->Off = S->WantOff = Dice().FRandRange(-HeapHalf, HeapHalf);
			S->bFree = false; S->Gate = INDEX_NONE;
			Crowd().BlowToSea(*S, Dice().FRandRange(0.f, HeapMetres()));
			Big.Heaped.Add(Id);
		}
		Crowd().MarkRoadDirty();
		Big.Riders.Reset(); Big.Late.Reset(); Big.Ahead.Reset(); Big.Next = 0;
		Big.DizzyAt = Now() + UpAgain;

		Big.HeapHigh = GroundAt(0.f);
		const FVector At = HeapAt();
		const float Reach = HeapMetres() * 100.f;
		Say("bigone_lands", At);
		for (int32 i = 0; i < 7; ++i) Fx().Splash(At + FVector(Big.Left.X, Big.Left.Y, 0.f) * ((i - 3) * Reach * 0.3f) + Skyward(150), 2.8f);
		Fx().Foam(At + Skyward(40), 3.f);
		Fx().Ring(At + Skyward(30), Reach, Froth, 0.5f);
		Fx().Ring(At + Skyward(30), Reach * 1.8f, Sea, 0.9f);
		Shake(At, 1.f);
		Shake(CarAt(), 0.3f);
	}

	/** They have got up, and look around. */
	void Dizzy()
	{
		Big.DizzyAt = -1.0;
		const float Seconds = Effect(TEXT("DizzySeconds"));
		for (const int32 Id : Big.Heaped)
		{
			FSurfer* S = Who(Id);
			if (!S || Seconds <= 0.f || S->Mood == ESurferMood::Held) continue;
			Daze(*S, Seconds);
			if (Crowd().Has(*S, ESurferClip::Dazed)) S->StopClip = ESurferClip::Dazed;
		}
		Big.ScatterAt = Now() + FMath::Max(Seconds, 0.f);
	}

	/** The heap was the joke, a clump that stays isn't: the last of the water carries them apart, and everybody goes on by themselves. */
	void Apart()
	{
		Big.ScatterAt = -1.0;
		for (const int32 Id : Big.Heaped) if (FSurfer* S = Who(Id)) Crowd().Scatter(*S, 6.f);
		Big.Heaped.Reset();
	}

	/** The effect was switched off, or the round is over: whoever is on the crest comes down where they are. */
	void CallOff()
	{
		if (Big.Stage == 0 && Big.DizzyAt < 0.0 && Big.ScatterAt < 0.0) return;
		FBigWaveShow::Clear();
		for (const FRider& R : Big.Riders) if (FSurfer* S = Who(R.Id); S && S->Mood == ESurferMood::Held) Crowd().LetGo(*S, FVector::ZeroVector);
		Big = FBigOne();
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

	void DrawBigOne()
	{
		DrawBossWaves();
		if (Big.Stage == 0) return;
		if (!Arms->Art().Has("BigWave")) { DrawBigOneAsRing(); return; }
		// It comes out of the ground while the siren howls, and sinks into the beach at the end.
		const float Up = Big.Stage == 1 ? Eased(Big.Time / Warns) : Big.Stage == 3 ? 1.f - Eased(Big.Time / Sinks) : 1.f;
		const float Size = Tall(), Down = CrestUp() * 1.3f * (1.f - Up);
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Big.Way.Y, Big.Way.X)) + 180.f; // the Flos ride it backwards, as on the ring
		const FQuat Turn = FPropArt::Facing(Yaw);
		const FVector Rolls(Big.Way.X, Big.Way.Y, 0.f);
		// The calm view takes away whatever fills the picture, and that was the whole wave whenever it was near the car. It is the round's one big moment, so it stays whole.
		const TGuardValue<bool> Clearly(FWeaponShow::bSolid, FWeaponShow::bSolid || bWhole);
		const FVector2f Eye(FWeaponShow::Eye.X, FWeaponShow::Eye.Y);
		const float EyeAhead = AlongOf(Eye) - Big.Front, EyeSide = SideOf(Eye), Unit = CrestUp() / 1.02f;
		// How far the camera is from the wave between two places along it, on the map. 0 while the wave is over it.
		const auto Away = [&](float FromSide, float ToSide)
		{
			const float Across = FMath::Max3(FromSide - EyeSide, EyeSide - ToSide, 0.f), Forth = FMath::Max3(EyeAhead - 1.1f * Unit, -0.7f * Unit - EyeAhead, 0.f);
			return FMath::Sqrt(Across * Across + Forth * Forth);
		};
		// 1 is all of the foam, 0 none: right in front of the camera it is only big white blocks.
		const auto Foams = [&](float FromSide, float ToSide) { return FoamAway <= 0.f ? 1.f : FMath::SmoothStep(FoamAway * 100.f, FoamAway * 220.f, Away(FromSide, ToSide)); };
		const bool bQuarters = Arms->Art().Has("BigWaveFoam_1");
		static const FName Quarter[] = { "BigWaveFoam_1", "BigWaveFoam_2", "BigWaveFoam_3", "BigWaveFoam_4" };
		// One closed wave: the same model end to end. Each leans so that its ends are on the ground, and is that much longer, so it meets its neighbours.
		for (int32 i = 0; i < Spans; ++i)
		{
			const FVector2f P = OnWay(Big.Front, (EndSide(i) + EndSide(i + 1)) * 0.5f);
			const float Low = Big.Ground[i], Next = Big.Ground[i + 1], Long = FMath::Sqrt(FMath::Square(Next - Low) + FMath::Square(Big.Wide));
			const FQuat Lean(Rolls, -FMath::Atan2(Next - Low, Big.Wide));
			const float Fat = Size * (i % 2 ? Outer : 1.f);
			const FTransform Span(Lean * Turn, FVector(P.X, P.Y, (Low + Next) * 0.5f - Down), FVector(Long * Overlap / SpanWide, Fat, Fat));
			Put("BigWave", Span);
			// Its foam, in four quarters. With the turn the model's +X is the wave's left.
			for (int32 q = 0; bQuarters && q < 4; ++q)
			{
				const float From = FMath::Lerp(EndSide(i), EndSide(i + 1), q * 0.25f), Seen = Foams(From, From + Big.Wide * 0.25f);
				if (Seen > 0.f) Put(Quarter[q], FTransform(Span.GetRotation(), Span.TransformPosition(FVector((q - 1.5f) * SpanWide * 0.25f, 0., 0.)), Span.GetScale3D()), NAME_None, 0.f, nullptr, Seen);
			}
		}
		// Both outer ends run out into foam. They start a little inside the last piece, and are the other size.
		const float In = Big.Wide * (Overlap - 1.f);
		const FVector2f Right = OnWay(Big.Front, EndSide(0) + In), Left = OnWay(Big.Front, EndSide(Spans) - In);
		// The ends are nearly all foam, so near the camera they used to go as a whole, and left the wave's open cut behind. With the water at its foot they stay.
		const float EndLong = 900.f * Size;
		const auto EndFoams = [&](float FromSide, float ToSide) { return FWaveFoot::bOn ? 1.f : Foams(FromSide, ToSide); };
		Put("BigWaveEnd_R", FTransform(Turn, FVector(Right.X, Right.Y, GroundAt(EndSide(0) + In) - Down), FVector(Size * Outer)), NAME_None, 0.f, nullptr, EndFoams(EndSide(0) - EndLong, EndSide(0)));
		Put("BigWaveEnd_L", FTransform(Turn, FVector(Left.X, Left.Y, GroundAt(EndSide(Spans) - In) - Down), FVector(Size, Size, Size)), NAME_None, 0.f, nullptr, EndFoams(EndSide(Spans), EndSide(Spans) + EndLong));
		const int32 Count = FloCount();
		for (int32 i = 0; i < Count; ++i)
		{
			const float Side = FloSide(i, Count);
			const FVector2f P = OnWay(Big.Front, Side);
			const FTransform At(Turn, FVector(P.X, P.Y, GroundAt(Side) - Down), FVector(Size));
			Put("BigFlo", At, "Flo_StadiumWave", Big.Age + i * 0.17f, &Big.Memo[i]);
			Put("BigFoam", At, NAME_None, 0.f, nullptr, Foams(Side - 300.f * Size, Side + 300.f * Size));
		}
	}

	/** Rolls of foam along the line where the wave's water meets the ground, on the camera's side of it and only near the camera. */
	void DrawRolls()
	{
		if (!FootRolls.Mesh) return;
		const FWalkGrid& Ground = Crowd().Grid;
		const bool bShow = Big.Stage != 0 && FWaveFoot::bOn && FWaveFoot::Foam > 0.f && Ground.IsLoaded() && Arms->Art().Has("BigWave");
		if (!bShow && !bRolls) return;
		FootRolls.Begin();
		if (bShow) PutRolls(Ground);
		FootRolls.End();
		bRolls = bShow || !FootRolls.IsDormant();
	}
	void PutRolls(const FWalkGrid& Ground)
	{
		const float Up = Big.Stage == 1 ? Eased(Big.Time / Warns) : Big.Stage == 3 ? 1.f - Eased(Big.Time / Sinks) : 1.f;
		const float Unit = FWaveFoot::Unit * Tall(), Down = CrestUp() * 1.3f * (1.f - Up);
		const FVector2f Eye(FWeaponShow::Eye.X, FWeaponShow::Eye.Y);
		const float EyeSide = SideOf(Eye), Facing = AlongOf(Eye) >= Big.Front ? 1.f : -1.f;
		FVector Last = FVector::ZeroVector;
		bool bLast = false;
		// One roll from the place before to this one. From lies on the wave's middle line, Outward is the way its water runs there, and Foot is how high its foot lies.
		// The heights come from the walking grid, so nothing is traced.
		const auto Next = [&](const FVector2f& From, const FVector2f& Outward, float Foot, int32 Which)
		{
			// Down the water's own shape until it is at the ground. Every step is a better guess of how far out that is.
			FVector Meets = FVector::ZeroVector;
			float Deep = 0.f;
			bool bMeets = true;
			for (int32 Guess = 0; Guess < 3 && bMeets; ++Guess)
			{
				const FVector2f P = From + Outward * (FWaveFoot::OutAt(Deep) * Unit);
				bMeets = Ground.IsInside(P);
				Meets = FVector(P.X, P.Y, Ground.HeightAt(P));
				Deep = (Foot - float(Meets.Z)) / Unit;
			}
			// Higher than its foot the wave is inside a hill, and deeper than its water there's a gorge.
			bMeets = bMeets && Deep > -0.2f && Deep < FWaveFoot::Deepest();
			if (bMeets && bLast && FVector::DistSquared(Meets, Last) < FMath::Square(3.f * RollStep))
			{
				const FVector Mid = (Meets + Last) * 0.5, Along = Meets - Last;
				const float Off = float(FVector::Dist(Mid, FWeaponShow::Eye)), Odd = FMath::Frac(FMath::Abs(FMath::Sin(Which * 12.9898f)) * 437.585f);
				// Not in the lens, and none that pops up far away.
				const float Seen = FMath::SmoothStep(400.f, 900.f, Off) * (1.f - FMath::SmoothStep(RollsFar * 0.75f, RollsFar, Off));
				const float Half = Unit * RollThick * (0.75f + 0.5f * Odd) * (1.f + 0.12f * FMath::Sin(Big.Age * 5.f + Odd * UE_TWO_PI)) * FWaveFoot::Foam * Seen, Fat = Half * 2.f / FWaveFoot::Thick;
				if (Half > 4.f) FootRolls.Add(FTransform(FQuat::FindBetweenNormals(FVector::ForwardVector, Along.GetSafeNormal()), Mid + Skyward(Half * 0.2f), FVector(Along.Size() * 1.25 / 100., Fat, Fat)));
			}
			Last = Meets; bLast = bMeets;
		};
		// Along the wave they keep their places while the camera moves.
		const int32 Closest = FMath::RoundToInt((EyeSide - Big.Middle) / RollStep), Many = FMath::CeilToInt(RollsFar / RollStep);
		for (int32 i = Closest - Many; i <= Closest + Many; ++i)
		{
			const float Side = Big.Middle + i * RollStep;
			if (Side < EndSide(0) || Side > EndSide(Spans)) { bLast = false; continue; }
			Next(OnWay(Big.Front, Side), Big.Way * Facing, GroundAt(Side) - Down, i);
		}
		// And around an end that is near, from the wave's front to its back.
		for (const float Edge : { -1.f, 1.f })
		{
			const float Side = EndSide(Edge < 0.f ? 0 : Spans), Long = FWaveFoot::EndLong * Tall(), Deepness = FWaveFoot::FootOut * Unit;
			if (FMath::Abs(Side - EyeSide) > RollsFar) continue;
			bLast = false;
			const int32 Steps = FMath::Clamp(FMath::CeilToInt(2.2f * (Long + Unit) / RollStep), 6, 30);
			for (int32 k = 0; k <= Steps; ++k)
			{
				const float Angle = UE_PI * k / Steps, Sin = FMath::Sin(Angle), Cos = FMath::Cos(Angle);
				const FVector2f Normal = FVector2f(Cos / Deepness, Sin / Long).GetSafeNormal();
				const FVector2f Outward = Big.Way * Normal.X + Big.Left * (Edge * Normal.Y);
				Next(OnWay(Big.Front + Deepness * Cos, Side + Edge * Long * Sin) - Outward * Deepness, Outward, GroundAt(Side) - Down, 1000 + k);
			}
		}
	}

	/** A short piece of the same wave under every boss on his way back. */
	void DrawBossWaves()
	{
		if (Sending.IsEmpty() || !Arms->Art().Has("BigWave")) return;
		const TArray<FRoad>& Roads = Round().Map().Roads;
		for (const FBossRide& B : Sending)
		{
			const FSurfer* S = Who(B.Id);
			if (!S || !Roads.IsValidIndex(S->Road)) continue;
			const float Grown = B.Up / (CrestHigh * BossWave);
			if (Grown < 0.03f) continue;
			// He goes back down his road, so that is where his wave rolls.
			const FVector2f Dir = -Roads[S->Road].Forward(S->Along), Side(-Dir.Y, Dir.X);
			const FVector2f Mid = S->Flat() - Dir * (CrestAhead * BossWave);
			const float Low = Floor(Mid, S->Pos.Z), Half = SpanWide * 0.19f;
			const FQuat Turn = FPropArt::Facing(FMath::RadiansToDegrees(FMath::Atan2(Dir.Y, Dir.X)) + 180.f);
			const FVector Scale(0.4f, BossWave, BossWave * Grown);
			Put("BigWave", FTransform(Turn, FVector(Mid.X, Mid.Y, Low), Scale * FVector(1.f, Outer, Outer)));
			Put("BigWaveEnd_L", FTransform(Turn, FVector(Mid.X + Side.X * Half, Mid.Y + Side.Y * Half, Low), Scale));
			Put("BigWaveEnd_R", FTransform(Turn, FVector(Mid.X - Side.X * Half, Mid.Y - Side.Y * Half, Low), Scale));
		}
	}

	/** Until the wave's own model is in the game: ten pieces of the ring side by side, as before. */
	void DrawBigOneAsRing()
	{
		const float Up = Big.Stage == 1 ? Eased(Big.Time / Warns) : Big.Stage == 3 ? 1.f - Eased(Big.Time / Sinks) : 1.f;
		const float Each = Big.Total / 10.f, High = FMath::Min(Tall(), TallestFlo);
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Big.Way.Y, Big.Way.X)) + 180.f;
		const FVector Rolls(Big.Way.X, Big.Way.Y, 0.f);
		for (int32 i = 0; i < 10; ++i)
		{
			const float From = Big.Middle + (i - 5) * Each, Low = GroundAt(From), Next = GroundAt(From + Each);
			const FVector2f P = OnWay(Big.Front, From + Each * 0.5f);
			const FQuat Lean(Rolls, -FMath::Atan2(Next - Low, Each));
			Put("FloWave", FTransform(Lean * FPropArt::Facing(Yaw), FVector(P.X, P.Y, (Low + Next) * 0.5f - 520.f * High * (1.f - Up)), FVector(Each / FloWide, High, High)), "Flo_StadiumWave", Big.Age + i * 0.08f, &Big.Memo[i]);
		}
	}

public:
	/** F1: how many times bigger the Big One's Flos and their wave are than the ring's would be on this map. */
	static inline float FloSize = 2.f;
	/** F1: the car's own ring holds its fire from the siren until the wave has landed. */
	static inline bool bHoldRing = true;
	/** F1: the foot of the wave lifts everybody it reaches and carries them up to the crest, instead of them being up there at once. Only what you see. */
	static inline bool bPickUp = true;
	/** F1: the wave stays whole however much of the picture it fills. Off, the calm view takes it away near the car. */
	static inline bool bWhole = true;
	/** F1: closer to the camera than this, in metres, the wave's foam shrinks away, and the spray that is there anyway is what's left. 0 leaves all of it. */
	static inline float FoamAway = 12.f;
};

static TWeaponAct<FTsunamiAct> TsunamiWeapon(TEXT("Tsunami"), TEXT("Waves"));
static FMergeEffect BigOneEffect(TEXT("Tsunami"), TEXT("once a wave, everybody gets washed back into one heap"));

static FTunePageMaker BigOneSizeLine(TEXT("Merge numbers"), 48, [](FTunePage& P, UTunePanel&)
{
	P.Number(TEXT("Tsunami, Big One: size of the Flos and their wave"), TEXT("x"), "BigOneFloSize", 0.1, 0.5, 3, 1, [] { return double(FTsunamiAct::FloSize); }, [](double V) { FTsunamiAct::FloSize = float(V); }).Starts(2);
	P.Number(TEXT("Tsunami, Big One: its foam shrinks away this close to the camera"), TEXT("m"), "BigOneFoamAway", 1, 0, 40, 0, [] { return double(FTsunamiAct::FoamAway); }, [](double V) { FTsunamiAct::FoamAway = float(V); }).Starts(12);
	P.Number(TEXT("Tsunami, Big One: how thick the foam is where it meets the ground"), TEXT("x"), "BigOneFootFoam", 0.1, 0, 3, 1, [] { return double(FWaveFoot::Foam); }, [](double V) { FWaveFoot::Foam = float(V); }).Starts(1);
}, FTricks::Shown);

static FTunePageMaker BigOneRingLine(TEXT("Merge effects"), 47, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Tsunami, Big One: the car's ring waits while the siren and the wave run"), "BigOneHoldRing", [] { return FTsunamiAct::bHoldRing; }, [](bool b) { FTsunamiAct::bHoldRing = b; }).Starts(1);
	P.Switch(TEXT("Tsunami, Big One: the foot of the wave picks everybody up and carries them to the crest"), "BigOnePickUp", [] { return FTsunamiAct::bPickUp; }, [](bool b) { FTsunamiAct::bPickUp = b; }).Starts(1);
	P.Switch(TEXT("Tsunami, Big One: the wave stays whole when it fills the picture"), "BigOneWhole", [] { return FTsunamiAct::bWhole; }, [](bool b) { FTsunamiAct::bWhole = b; }).Starts(1);
	P.Switch(TEXT("Tsunami: water runs down the foot of its waves to the ground (off: the bare blue edge)"), "WaveFoot", [] { return FWaveFoot::bOn; }, [](bool b) { FWaveFoot::bOn = b; }).Starts(1);
}, FTricks::Shown);
