#include "BuggyPawn.h"
#include "Engine/World.h"
#include "FxField.h"
#include "PhoneHeat.h"
#include "PhonePace.h"
#include "PhoneUnseen.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "ViewCull.h"
#include "WaveFoot.h"
#include "WeaponDriversView.h"
#include "WeaponMapShow.h"
#include "WeaponSendBack.h"

/**
 * Tsunami: personal wave and whale drop. A closed ring of water rolls out from the car, carrying crowds along, and whales leap out of it, roll over and dive back in.
 * Round effect, the Big One: once per wave, when everybody has landed and more than Enemies are alive, or when the tank has lost
 * more than TankLost health in this wave. A siren, then one closed wave as wide as the map with giant Flos on it. It starts behind
 * the tank and carries everybody on its crest to the beach of the road with the most towers, where they land in one heap: soaked, dizzy,
 * calm and weak. Flyers near the tank are carried out and stay on the ground, and bosses on the ground lose BossMetres of their road.
 * Whales burst out of its face all the way, and the last one belly flops beside the heap.
 * All of them are the whole whale of the whale drop, always in her own proportions: Leaping(). The older Flo, only a head and flippers that sat on the wave, is still there in F1 to compare.
 * It does no damage of its own, and its numbers are the Tsunami rows of data/merge_effect_stats.csv.
 */
class FTsunamiAct : public FSendBackAct
{
	static constexpr int32 MostRingWhales = 8;
	struct FTide
	{
		FShot W;
		FVector At = FVector::ZeroVector, Vel = FVector::ZeroVector;
		float Front = 300.f, Time = 0.f;
		bool bSeen = true;
		TSet<int32> Done;
		TArray<int32> Riders;
		FPropMemo Memo[10];
		/** The way the car looked when it set off, and to which side the first whale leaps. */
		float Yaw = 0.f, Side = 1.f;
		FPropMemo Whale[MostRingWhales];
		/** Where the pieces of the ring were in the last frame. */
		FTransform Was[FWaveFoot::RingParts];
		uint64 WasAt = 0;
	};
	/** A whale in the air or half in the water: the middle of her body, and how she's turned. */
	struct FLeaper { FVector Mid = FVector::ZeroVector; float Yaw = 0.f, Tip = 0.f, Roll = 0.f, Size = 1.f, Stretch = 0.f; };
	/** One whale of the Big One. Side is her place along the wave, Phase where in her round of leaping and diving she starts. */
	struct FLane { float Side = 0.f, Phase = 0.f, Size = 1.f, Turn = 0.f, Seen = 1.f; FPropMemo Memo; };
	/** The last whale of the Big One. She leaps off the crest over the heap and belly flops beyond it. T is her own clock, and below 0 there's none. */
	struct FFlop { FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = -1.f, Yaw = 0.f, Size = 1.f, Seen = 1.f; bool bLanded = false; FPropMemo Memo; };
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
		TArray<FLane> Lanes;
		bool bFlopped = false;
	};

	TArray<FTide> Tides;
	FFlop Flop;
	/** The water of the car's own rings. */
	FInstancePool RingWater;
	bool bRingShown = false;
	int32 RingsSoFar = 0;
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
	virtual TArray<FName> Pieces() const override { return { "FloWave", "BigWave", "BigWaveEnd_L", "BigWaveEnd_R", "BigFlo", "BigFoam", "Whale", "Splash" }; }
	virtual FPartClips Part() const override { return { TEXT(""), TEXT("Flippers_Wave"), 1.f }; }
	virtual void Prewarm() override
	{
		if (!FootRolls.Mesh && Arms) FootRolls.Mesh = FWaveFoot::MakeRoll(Arms);
		if (!RingWater.Mesh && Arms) { RingWater.Mesh = FWaveFoot::MakeRing(Arms); RingWater.bWildIgnore = true; }
	}
	virtual void Clear() override
	{
		FSendBackAct::Clear();
		Tides.Reset();
		Flop = FFlop();
		RingsSoFar = 0;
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
		Tide.Yaw = YawAlong(Ahead());
		Tide.Side = ++RingsSoFar % 2 ? 1.f : -1.f;
		Tides.Add(MoveTemp(Tide));
		Say("TsunamiWave", CarAt());
		if (Dice().FRand() < 0.2f) After(0.6f, [this] { if (Car()) Say("TsunamiCheer", CarAt()); });
		return true;
	}

	virtual void Move(float Dt) override
	{
		if (bRingNow)
		{
			bRingNow = false;
			const bool bAsUsual = AArsenal::bAlways;
			AArsenal::bAlways = true;
			Fire(Shot());
			AArsenal::bAlways = bAsUsual;
		}
		MoveTides(Dt);
		MoveFlop(Dt);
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
		DrawFlop();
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
			const float Before = Tide.Time;
			Tide.Time += Dt;
			Tide.At += FVector(Tide.Vel.X, Tide.Vel.Y, 0) * Dt;
			Tide.Vel *= FMath::Exp(-0.5f * Dt);
			if (Tide.Time < 0.f) { Tide.At = CarAt(); continue; }
			Tide.Front = FMath::Lerp(300.f, Tide.W.Reach, FMath::Min(Tide.Time / 2.f, 1.f));
			const FVector2f Center(Tide.At.X, Tide.At.Y);
			const bool bEnd = Tide.Time >= 2.f;
			if (Tide.bSeen && RealWhales()) RingSplashes(Tide, Before);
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
				if (RealWhales()) Surfer->Pos.Z = Flo.GetLocation().Z + RingHigh(Tide) * 1.05f; // on the crest that is there now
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
				Fx().Splash(FVector(FlatAt.X, FlatAt.Y, VisualFloor(FlatAt, Tide.At.Z) + 100.f * Scale), 0.8f);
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
		PlanLanes();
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
		LaneSplashes(Before);
		if (!Big.bFlopped && RealWhales() && Big.Time >= Crosses - FlopFrom) StartFlop();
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
		Flop = FFlop();
		if (Big.Stage == 0 && Big.DizzyAt < 0.0 && Big.ScatterAt < 0.0) return;
		FBigWaveShow::Clear();
		for (const FRider& R : Big.Riders) if (FSurfer* S = Who(R.Id); S && S->Mood == ESurferMood::Held) Crowd().LetGo(*S, FVector::ZeroVector);
		Big = FBigOne();
	}

	// ---- the whales

	/** The whole whale instead of the old Flo, if her model and the ring's water are there. */
	bool RealWhales() const { return RingWater.Mesh && Arms->Art().HasModel("Whale"); }

	/** Her middle on a leap that lasts from U = 0 to 1. She starts and ends Low under the water and gets High above it. Rise is how steep the way up is there, per U. */
	static float LeapUp(float U, float Low, float High, float* Rise = nullptr)
	{
		if (Rise) *Rise = (High + Low) * 4.f * (1.f - 2.f * U);
		return (High + Low) * 4.f * U * (1.f - U) - Low;
	}
	/** A big body moves slower than a small one. */
	static float Beat(float Size) { return 0.75f / FMath::Sqrt(FMath::Clamp(Size, 0.3f, 4.f)); }

	/** A place on the map, without its height. */
	static FVector2f Below(const FVector& P) { return FVector2f(float(P.X), float(P.Y)); }

	/** Always the same scale in all directions, but for a little squash and stretch along her body. */
	void PutWhale(const FLeaper& L, float Time, FPropMemo* Memo, float Fade = 1.f, FName Clip = "Whale_Fall_Loop") const
	{
		const FQuat Turn = FQuat(FRotator(L.Tip, L.Yaw, L.Roll)) * FPropArt::Facing(0.f);
		const FVector Scale = FVector(1.f - 0.5f * L.Stretch, 1.f + L.Stretch, 1.f - 0.5f * L.Stretch) * L.Size;
		Put("Whale", FTransform(Turn, L.Mid - Turn.RotateVector(Skyward(WhaleMiddle * float(Scale.Z))), Scale), Clip, Time, Memo, Fade);
	}

	// ---- the car's own ring

	/** How high its water stands now, in cm. It grows with the ring, and never so high that the road behind it is gone. */
	float RingHigh(const FTide& Tide) const { return FMath::Min(25.f + 0.05f * Tide.Front, RingHighest * 100.f) * (1.f - Eased((Tide.Time - 2.f) / 0.4f)); }
	static float RingWhaleSize(const FTide& Tide) { return RingWhale * FMath::Lerp(0.35f, 1.f, FMath::Clamp(Tide.Front / FMath::Max(Tide.W.Reach, 1.f), 0.f, 1.f)); }
	static int32 RingCount() { return FMath::Clamp(FMath::RoundToInt(RingWhales), 0, MostRingWhales); }
	/** Every whale leaps once while her ring rolls, one after the other. This is how far she is: 0 when she comes out and 1 when she's back in. */
	static float RingLeap(float Time, int32 i) { return (Time - 0.28f - 0.17f * (i % 4)) / RingFlight; }
	/** The way from the middle of the ring to where she comes out. The first two are ahead of the car, one beside each edge of the road, and the others go round. */
	static float RingYaw(const FTide& Tide, int32 i, int32 Count) { return Tide.Yaw + Tide.Side * (i == 0 ? 30.f : i == 1 ? -38.f : 30.f + 292.f * (i - 1) / FMath::Max(Count - 1, 1)); }

	/** Where she is at U. She leaps along the crest, away from the road, while the ring carries her outwards. */
	FLeaper RingLeaper(const FTide& Tide, int32 i, int32 Count, float U) const
	{
		FLeaper L;
		L.Size = RingWhaleSize(Tide);
		const float Way = i % 2 ? -Tide.Side : Tide.Side, Yaw = RingYaw(Tide, i, Count), Long = 1150.f * L.Size;
		const FVector Side = Toward(Yaw + 90.f * Way);
		const FVector2f Flat = Below(Tide.At + Toward(Yaw) * (Tide.Front + 0.2f * RingHigh(Tide)) + Side * (Long * (U - 0.3f) * 2.f));
		float Rise = 0.f;
		const float Up = LeapUp(U, 330.f * L.Size, 700.f * L.Size, &Rise);
		L.Mid = FVector(Flat.X, Flat.Y, VisualFloor(Flat, Tide.At.Z) + RingHigh(Tide) * 0.5f + Up);
		// Seen from the side, so you see all of her.
		L.Yaw = Yaw + 68.f * Way;
		L.Tip = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Rise, Long * 2.4f)), -62.f, 62.f);
		// She leans over on the way, so you see that she is round.
		L.Roll = Way * 28.f * FMath::Sin(UE_PI * FMath::Clamp(U, 0.f, 1.f));
		L.Stretch = 0.10f * FMath::Cos(UE_TWO_PI * FMath::Clamp(U, 0.f, 1.f));
		return L;
	}

	/** Water flies where she breaks out and where she goes back in, and all along the front when the wave breaks. */
	void RingSplashes(const FTide& Tide, float Before) const
	{
		const int32 Count = RingCount();
		for (int32 i = 0; i < Count; ++i)
			for (const float U : { 0.13f, 0.87f })
			{
				if (RingLeap(Before, i) >= U || RingLeap(Tide.Time, i) < U) continue;
				const FLeaper L = RingLeaper(Tide, i, Count, U);
				const FVector At(L.Mid.X, L.Mid.Y, VisualFloor(Below(L.Mid), Tide.At.Z) + RingHigh(Tide));
				Fx().Splash(At, (U < 0.5f ? 1.5f : 2.2f) * L.Size * 2.f, EFxLook::Water, Toward(Tide.Yaw) * 150.);
				Fx().Foam(At, 1.6f * L.Size);
				if (i == 0 && U > 0.5f) { Say("WhaleFlop", At, 0.35f, 1.3f); Shake(At, 0.12f); }
			}
		if (Before < 2.f && Tide.Time >= 2.f)
			for (int32 k = -2; k <= 2; ++k)
			{
				const FVector2f P = Below(Tide.At + Toward(Tide.Yaw + k * 17.f) * Tide.Front);
				Fx().Splash(FVector(P.X, P.Y, VisualFloor(P, Tide.At.Z) + 60.f), 1.3f);
			}
	}

	void DrawRing(FTide& Tide)
	{
		constexpr int32 Parts = FWaveFoot::RingParts;
		const float High = RingHigh(Tide), Wide = Tide.Front / FWaveFoot::RingWide, Step = 360.f / Parts;
		if (High < 2.f) return;
		// The water runs round while the ring grows. The pieces meet on the ground between them, so there's never a gap, on slopes neither.
		const float Spin = Tide.Side * Tide.Time * 22.f;
		FVector Edges[Parts];
		for (int32 i = 0; i < Parts; ++i)
		{
			const FVector2f P = Below(Tide.At + Toward(Spin + (i + 0.5f) * Step) * Tide.Front);
			Edges[i] = FVector(P.X, P.Y, VisualFloor(P, Tide.At.Z));
		}
		const bool bKnown = Tide.WasAt + FPhonePace::FrameGap() >= GFrameCounter;
		float Tips[Parts];
		for (int32 i = 0; i < Parts; ++i) { const FVector &Last = Edges[(i + Parts - 1) % Parts], &Next = Edges[i]; Tips[i] = FMath::Atan2(float(Next.Z - Last.Z), float(FVector::Dist2D(Next, Last))); }
		for (int32 i = 0; i < Parts; ++i)
		{
			const FVector &Last = Edges[(i + Parts - 1) % Parts], &Next = Edges[i], Out = Toward(Spin + i * Step);
			const FVector2f P = Below(Tide.At + Out * Tide.Front);
			const FQuat Lean(Out, Tips[i]);
			// A leaning piece covers less ground, and its upper corner moves away from a neighbour that leans less.
			float Longer = 1.f;
			if (FPhoneLook::bCloseRing)
			{
				// Only over a hump. In a dip their upper corners run into each other anyway, and a longer piece would stick out.
				const float Turn = FMath::Max3(Tips[(i + Parts - 1) % Parts] - Tips[i], Tips[i] - Tips[(i + 1) % Parts], 0.f);
				Longer = FMath::Min(1.f / FMath::Max(FMath::Cos(Tips[i]), 0.5f) + High * FMath::Tan(Turn * 0.5f) / (Tide.Front * FMath::Sin(UE_PI / Parts)), 1.35f);
			}
			const FTransform Now(Lean * FPropArt::Facing(Spin + i * Step + 180.f), FVector(P.X, P.Y, (Last.Z + Next.Z) * 0.5), FVector(Wide * Longer, Wide, High / 100.f));
			RingWater.Add(Now, bKnown ? Tide.Was[i] : Now);
			Tide.Was[i] = Now;
		}
		Tide.WasAt = GFrameCounter;
	}

	void DrawRealTides()
	{
		RingWater.Begin();
		if (!Round().IsOver() && Car())
		{
			const FViewCull* OffView = (FPhoneUnseen::OffscreenSkip() && !Arms->Art().Recording) ? &FViewCull::Current(Round().GetWorld()) : nullptr;
			if (OffView && !OffView->bValid) OffView = nullptr;
			const FDriversView View(*Car());
			// She has her own rules for staying out of the way. The calm view would shrink her to a toy whenever there's a lot going on.
			const TGuardValue<bool> Clearly(FWeaponShow::bSolid, true);
			for (FTide& Tide : Tides)
			{
				if (!Tide.bSeen || Tide.Time < 0.f) continue;
				if (OffView && !OffView->InViewOrShadow(Tide.At, Tide.Front + 900.f, 700.f)) continue;
				DrawRing(Tide);
				const int32 Count = RingCount();
				for (int32 i = 0; i < Count; ++i)
				{
					const float U = RingLeap(Tide.Time, i);
					if (U <= 0.f || U >= 1.f) continue;
					const FLeaper L = RingLeaper(Tide, i, Count, U);
					PutWhale(L, Tide.Time * Beat(L.Size) + i * 0.13f, &Tide.Whale[i], View.Hides(L.Mid, 480.f * L.Size) ? 0.45f : 1.f);
				}
			}
		}
		RingWater.End();
	}

	// ---- the Big One's whales

	/** Every whale is under water for a part of her round. In seconds, for one of this size. */
	static float LaneRound(const FLane& L) { return 1.25f + 0.55f * L.Size; }
	static constexpr float LaneAir = 0.8f;
	/** How far she is on her leap. Below 0 or above 1 she's in the wave. */
	static float LaneLeap(const FLane& L, float Time) { return FMath::Frac(Time / LaneRound(L) + L.Phase) / LaneAir; }

	/** Mothers and calves by turns, all over the wave. The one closest to the car leaps just as the wave gets there, and none comes down on it. */
	void PlanLanes()
	{
		Big.Lanes.Reset();
		const float Grown = FMath::Clamp(Tall() * 0.42f, 0.7f, 2.1f) * BigWhale, CarSide = SideOf(CarFlat());
		const int32 Count = FMath::Clamp(FMath::RoundToInt(Big.Total / (1600.f * Grown)), 4, 16);
		const float Each = Big.Total / Count, Reaches = Big.Start < -1.f ? Crosses * FMath::Clamp(1.f - AlongOf(CarFlat()) / Big.Start, 0.f, 1.f) : 0.f;
		int32 Closest = 0;
		for (int32 i = 0; i < Count; ++i)
		{
			FLane& L = Big.Lanes.AddDefaulted_GetRef();
			L.Side = Big.Middle + (i + 0.5f - Count * 0.5f) * Each;
			L.Size = Grown * (i % 2 ? 0.55f : 1.f);
			L.Phase = FMath::Frac(i * 0.618f);
			L.Turn = i % 2 ? -1.f : 1.f;
			if (FMath::Abs(L.Side - CarSide) < FMath::Abs(Big.Lanes[Closest].Side - CarSide)) Closest = i;
		}
		for (int32 i = 0; i < Count; ++i)
		{
			FLane& L = Big.Lanes[i];
			if (i == Closest) L.Size = FMath::Min(Grown, 1.5f * BigWhale); // or she wouldn't fit into the picture
			const float Free = 620.f * L.Size + 350.f, Off = L.Side - CarSide;
			if (FMath::Abs(Off) < Free) L.Side = CarSide + (Off < 0.f ? -Free : Free);
			if (i == Closest) L.Phase = FMath::Frac(0.5f * LaneAir - (Reaches - 0.8f) / LaneRound(L) + 8.f);
		}
	}

	FLeaper LaneLeaper(const FLane& L, float U, float Down) const
	{
		FLeaper Out;
		Out.Size = L.Size;
		// She bursts out of the wave's face, below the lip and its foam, and dives into the water at its foot. Up on the crest she'd be hidden by the foam from afar, and above the picture from close by.
		const float Unit = CrestUp() / 1.02f, Long = 0.6f * Unit + 1100.f * L.Size, Side = L.Side + L.Turn * Long * 0.4f * (U - 0.5f);
		const FVector2f P = OnWay(Big.Front + 0.4f * Unit + Long * U, Side);
		const float From = 0.2f * CrestUp(), To = -330.f * L.Size, Rise = To - From + 620.f * L.Size * 4.f * (1.f - 2.f * U);
		Out.Mid = FVector(P.X, P.Y, GroundAt(Side) - Down + FMath::Lerp(From, To, U) + 620.f * L.Size * 4.f * U * (1.f - U));
		Out.Yaw = YawAlong(FVector(Big.Way.X, Big.Way.Y, 0.f)) + L.Turn * 34.f;
		Out.Tip = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Rise, Long * 1.7f)), -58.f, 58.f);
		Out.Roll = L.Turn * 38.f * FMath::Sin(UE_PI * FMath::Clamp(U, 0.f, 1.f));
		Out.Stretch = 0.08f * FMath::Cos(UE_TWO_PI * FMath::Clamp(U, 0.f, 1.f));
		return Out;
	}

	void LaneSplashes(float Before)
	{
		if (!RealWhales()) return;
		for (const FLane& L : Big.Lanes)
			for (const float U : { 0.12f, 0.86f })
			{
				if (LaneLeap(L, Before) >= U || LaneLeap(L, Big.Time) < U) continue;
				FVector At = LaneLeaper(L, U, 0.f).Mid;
				if (U > 0.5f) At.Z = GroundAt(L.Side) + 100.f;
				Fx().Splash(At, 2.6f * L.Size, EFxLook::Water, FVector(Big.Way.X, Big.Way.Y, 0.3f) * 500.f);
				Fx().Foam(At, 2.2f * L.Size);
				if (U > 0.5f && FVector::Dist2D(At, CarAt()) < 5000.) { Say("WhaleFlop", At, 0.7f, 1.05f); Shake(At, 0.4f); }
			}
	}

	// ---- the last whale

	/** She leaves the crest this long before the wave is at the beach, flies for FlopFlight, and lies there until her blowhole has been and gone. */
	static constexpr float FlopFrom = 1.0f, FlopFlight = 1.4f, FlopLies = 1.95f, FlopSinks = 0.7f;
	void StartFlop()
	{
		Big.bFlopped = true;
		Flop = FFlop();
		Flop.T = 0.f;
		Flop.Size = FMath::Clamp(Tall() * 0.48f, 0.9f, 2.3f) * BigWhale;
		// Beside the heap, on the side away from the car, so she never comes down on anybody you want to see.
		const float Side = (SideOf(CarFlat()) > 0.f ? -1.f : 1.f) * (HeapMetres() * 50.f + 950.f * Flop.Size);
		const FVector2f From = OnWay(Big.Front + CrestAt(), Side), To = OnWay(200.f, Side);
		Flop.From = FVector(From.X, From.Y, GroundAt(Side) + CrestUp());
		Flop.To = FVector(To.X, To.Y, Floor(To, Big.Sky));
		// She lands with her face to the driver.
		Flop.Yaw = YawAlong(CarAt() - Flop.To);
		Say("WhaleFall", Flop.From, 1.f, 0.8f);
		Fx().Splash(Flop.From, 3.f);
	}
	void MoveFlop(float Dt)
	{
		if (Flop.T < 0.f) return;
		Flop.T += Dt;
		if (Flop.T > FlopFlight + FlopLies + FlopSinks) { Flop = FFlop(); return; }
		if (Flop.bLanded || Flop.T < FlopFlight) return;
		Flop.bLanded = true;
		const float Wide = 800.f * Flop.Size;
		Show("Splash", "Splash_Burst", FTransform(FPropArt::Facing(Flop.Yaw), Flop.To, FVector(Flop.Size * 1.1f)), 1.2f, 0.2f);
		for (int32 k = 0; k < 6; ++k) Fx().Splash(Flop.To + Toward(k * 60.f) * (Wide * 0.8f) + Skyward(60), 2.4f, EFxLook::Water, Toward(k * 60.f) * 500.);
		Fx().Foam(Flop.To + Skyward(40), 3.f);
		Fx().Ring(Flop.To + Skyward(30), Wide * 2.f, Froth, 0.7f);
		Say("WhaleFlop", Flop.To, 1.f, 0.75f);
		Shake(Flop.To, 1.f);
		// The whole beach feels her, less the farther away the car is.
		Shake(CarAt(), 0.45f * FMath::Clamp(1.f - float(FVector::Dist2D(CarAt(), Flop.To)) / 16000.f, 0.25f, 1.f));
	}
	void DrawFlop()
	{
		if (Flop.T < 0.f || !RealWhales() || !Car()) return;
		const TGuardValue<bool> Clearly(FWeaponShow::bSolid, true);
		FLeaper L;
		L.Size = Flop.Size; L.Yaw = Flop.Yaw;
		if (Flop.T < FlopFlight)
		{
			const float U = Flop.T / FlopFlight, High = 1500.f * Flop.Size;
			const FVector To = Flop.To + Skyward(WhaleMiddle * Flop.Size);
			L.Mid = FMath::Lerp(Flop.From, To, double(U)) + Skyward(High * 4.f * U * (1.f - U));
			// One slow somersault, and flat on her belly in time.
			L.Tip = 0.f; L.Roll = 360.f * Eased(U / 0.85f);
			L.Stretch = 0.08f * (1.f - U);
			PutWhale(L, Flop.T * Beat(L.Size), &Flop.Memo, FDriversView(*Car()).Soften(Flop.Seen, L.Mid, 560.f * L.Size, Round().GetWorld()->GetDeltaSeconds()));
			return;
		}
		// Her own clip has the wobble, the peg that pops off and the jet of water.
		const float Lies = Flop.T - FlopFlight;
		L.Mid = Flop.To + Skyward(WhaleMiddle * Flop.Size - 950.f * Flop.Size * Eased((Lies - FlopLies) / FlopSinks));
		PutWhale(L, Lies, &Flop.Memo, 1.f, "Whale_Flop");
	}

	void DrawTides()
	{
		if (RealWhales()) { bRingShown = true; DrawRealTides(); return; }
		if (bRingShown) { RingWater.Begin(); RingWater.End(); bRingShown = !RingWater.IsDormant(); }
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
		const FViewCull* OffView = (FPhoneUnseen::OffscreenSkip() && !Arms->Art().Recording) ? &FViewCull::Current(Round().GetWorld()) : nullptr;
		if (OffView && !OffView->bValid) OffView = nullptr;
		for (FTide& Tide : Tides)
		{
			if (!Tide.bSeen || Tide.Time < 0.f) continue;
			if (OffView && !OffView->InViewOrShadow(Tide.At, Tide.Front + 900.f, 700.f)) continue;
			const float Scale = Tide.Front / 3000.f;
			const float Sink = FMath::Clamp((Tide.Time - 2.f) / 0.4f, 0.f, 1.f);
			const FVector2f Center2D(Tide.At.X, Tide.At.Y);
			const auto GroundDir = [&](const FVector2f& Dir) { const FVector2f FlatP = Center2D + Dir * Tide.Front; return FVector(FlatP.X, FlatP.Y, VisualFloor(FlatP, Tide.At.Z)); };
			const float SegRad = FMath::Max(Tide.Front * 0.36f, 450.f) + 350.f * Scale;
			FVector Edges[10];
			bool bEdgeReady[10] = {};
			const auto EdgeAt = [&](int32 Idx) -> const FVector&
			{
				if (!bEdgeReady[Idx]) { Edges[Idx] = GroundDir(RingDir[Idx * 2 + 1]); bEdgeReady[Idx] = true; }
				return Edges[Idx];
			};
			for (int32 i = 0; i < 10; ++i)
			{
				const FVector2f SegFlat = Center2D + RingDir[i * 2] * Tide.Front;
				if (OffView && !OffView->InViewOrShadow(FVector(SegFlat.X, SegFlat.Y, Tide.At.Z), SegRad, 650.f)) continue;
				const float Ang = i * 36.f;
				const FVector Pos(SegFlat.X, SegFlat.Y, VisualFloor(SegFlat, Tide.At.Z));
				const FVector& LeftP = EdgeAt((i + 9) % 10);
				const FVector& RightP = EdgeAt(i);
				const FQuat Lean(FVector(RingDir[i * 2].X, RingDir[i * 2].Y, 0.f), FMath::Atan2(float(RightP.Z - LeftP.Z), float(FVector::Dist2D(RightP, LeftP))));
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
			const FQuat Lean(Rolls, FMath::Atan2(Next - Low, Big.Wide));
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
		Put("BigWaveEnd_R", FTransform(Turn, FVector(Right.X, Right.Y, GroundAt(EndSide(0) + In) - Down), FVector(Size * Outer)), NAME_None, 0.f, nullptr, 1.f);
		Put("BigWaveEnd_L", FTransform(Turn, FVector(Left.X, Left.Y, GroundAt(EndSide(Spans) - In) - Down), FVector(Size, Size, Size)), NAME_None, 0.f, nullptr, 1.f);
		if (RealWhales())
		{
			// While the siren howls the wave is still coming out of the ground, and nobody leaps.
			if (Big.Stage == 1 || !Car()) return;
			const FDriversView View(*Car());
			const float Time = Big.Stage == 3 ? Crosses + Big.Time : Big.Time;
			for (FLane& L : Big.Lanes)
			{
				const float U = LaneLeap(L, Time);
				// Once the wave sinks, nobody comes out any more.
				if (U >= 1.f || (Big.Stage == 3 && U * LaneAir * LaneRound(L) < Big.Time)) continue;
				const FLeaper Leaps = LaneLeaper(L, U, Down);
				PutWhale(Leaps, Big.Age * Beat(L.Size) + L.Phase, &L.Memo, FMath::Max(View.Soften(L.Seen, Leaps.Mid, 480.f * L.Size, Round().GetWorld()->GetDeltaSeconds()), 0.5f));
			}
			return;
		}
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
		const bool bShow = Big.Stage != 0 && FWaveFoot::Foam > 0.f && Ground.IsLoaded() && Arms->Art().Has("BigWave");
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
			const float Low = VisualFloor(Mid, S->Pos.Z), Half = SpanWide * 0.19f;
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
			const FQuat Lean(Rolls, FMath::Atan2(Next - Low, Each));
			Put("FloWave", FTransform(Lean * FPropArt::Facing(Yaw), FVector(P.X, P.Y, (Low + Next) * 0.5f - 520.f * High * (1.f - Up)), FVector(Each / FloWide, High, High)), "Flo_StadiumWave", Big.Age + i * 0.08f, &Big.Memo[i]);
		}
	}

public:
	/** F1: how many times bigger the Big One's Flos and their wave are than the ring's would be on this map. */
	static inline float FloSize = 2.f;
	/** The middle of the whale's body above her belly at size 1, in cm, and how long a leap out of the ring lasts, in seconds. */
	static constexpr float WhaleMiddle = 350.f, RingFlight = 1.1f;
	/** F1: size of the ring's whales when it is widest, how many there are in one ring, how high its water gets at most in metres, and the size of the Big One's whales. */
	static inline float RingWhale = 0.65f, RingWhales = 5.f, RingHighest = 1.6f, BigWhale = 1.f;
	/** F1: a ring sets off right now. */
	static inline bool bRingNow = false;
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
	P.Number(TEXT("Tsunami: size of the whales in the car's ring"), TEXT("x"), "TsunamiRingWhale", 0.05, 0.1, 1.2, 2, [] { return double(FTsunamiAct::RingWhale); }, [](double V) { FTsunamiAct::RingWhale = float(V); }).Starts(0.65);
	P.Number(TEXT("Tsunami: whales in one ring"), TEXT(""), "TsunamiRingWhales", 1, 0, 8, 0, [] { return double(FTsunamiAct::RingWhales); }, [](double V) { FTsunamiAct::RingWhales = float(V); }).Starts(5);
	P.Number(TEXT("Tsunami: how high the ring's water gets"), TEXT("m"), "TsunamiRingHigh", 0.2, 0.6, 5, 1, [] { return double(FTsunamiAct::RingHighest); }, [](double V) { FTsunamiAct::RingHighest = float(V); }).Starts(1.6);
	P.Number(TEXT("Tsunami, Big One: size of its whales, from the next one on"), TEXT("x"), "BigOneWhale", 0.1, 0.3, 2, 1, [] { return double(FTsunamiAct::BigWhale); }, [](double V) { FTsunamiAct::BigWhale = float(V); }).Starts(1);
	P.Number(TEXT("Tsunami, Big One: its foam shrinks away this close to the camera"), TEXT("m"), "BigOneFoamAway", 1, 0, 40, 0, [] { return double(FTsunamiAct::FoamAway); }, [](double V) { FTsunamiAct::FoamAway = float(V); }).Starts(12);
	P.Number(TEXT("Tsunami, Big One: how thick the foam is where it meets the ground"), TEXT("x"), "BigOneFootFoam", 0.1, 0, 3, 1, [] { return double(FWaveFoot::Foam); }, [](double V) { FWaveFoot::Foam = float(V); }).Starts(1);
}, FTricks::Shown);

static FTunePageMaker BigOneRingLine(TEXT("Merge effects"), 47, [](FTunePage& P, UTunePanel&)
{
	P.Action(TEXT("Tsunami: a ring rolls out right now, with the Tsunami on the car"), [] { FTsunamiAct::bRingNow = true; });
	P.Switch(TEXT("Tsunami, Big One: the car's ring waits while the siren and the wave run"), "BigOneHoldRing", [] { return FTsunamiAct::bHoldRing; }, [](bool b) { FTsunamiAct::bHoldRing = b; }).Starts(1);
	P.Switch(TEXT("Tsunami, Big One: the foot of the wave picks everybody up and carries them to the crest"), "BigOnePickUp", [] { return FTsunamiAct::bPickUp; }, [](bool b) { FTsunamiAct::bPickUp = b; }).Starts(1);
	P.Switch(TEXT("Tsunami, Big One: the wave stays whole when it fills the picture"), "BigOneWhole", [] { return FTsunamiAct::bWhole; }, [](bool b) { FTsunamiAct::bWhole = b; }).Starts(1);
}, FTricks::Shown);
