// The ski valley: a long jump onto a loaded slope starts an avalanche, everybody sleds downhill, the rink is slippery, and in wave 10 the snowman loses his head. The chairlifts run all the time, with surfers in them.
// King Kelvin's ski school and the animals are only to look at.
// The numbers and places come from art/map-ski.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "EngineUtils.h"
#include "FlyAways.h"
#include "FxField.h"
#include "InstancePool.h"
#include "MapActors.h"
#include "MapTrick.h"
#include "RoundGame.h"
#include "TankHats.h"
#include "TunePanel.h"

namespace SkiTrick
{
	const TCHAR* Ski = TEXT("Ski");
	static const FName FrontA("Avalanche_Front_A"), FrontB("Avalanche_Front_B"), Hops("Avalanche_Lump"), Debris("Avalanche_Catch");
	static const FName CrackPiece("Slope_Crack"), Pennant("Slope_Pennant"), GroovePiece("Head_Groove");
	const FMapValue Sled(Ski, TEXT("SledSpeed")), SledSlopes(Ski, TEXT("SledOnSlopes")), AirTime(Ski, TEXT("AirTime")), Wide(Ski, TEXT("SnowWidth")), Hurts(Ski, TEXT("SnowHurts")), Buried(Ski, TEXT("BuriedSeconds")),
		Refill(Ski, TEXT("RefillWaves")), SnowSpeed(Ski, TEXT("SnowSpeed")), Surf(Ski, TEXT("SurfTheSnow")), Slippery(Ski, TEXT("RinkSlippery")),
		HeadSize(Ski, TEXT("HeadSize")), HeadSpeed(Ski, TEXT("HeadSpeed")), HeadHolds(Ski, TEXT("HeadHolds")), HeadLaps(Ski, TEXT("HeadLaps")), HeadRams(Ski, TEXT("HeadRams")), HeadHurts(Ski, TEXT("HeadHurts")),
		LiftSpeed(Ski, TEXT("LiftSpeed")), LiftRiders(Ski, TEXT("LiftRiders")), LiftBack(Ski, TEXT("LiftBack")),
		SchoolPupils(Ski, TEXT("SchoolPupils")), SchoolSpeed(Ski, TEXT("SchoolSpeed")), SchoolRest(Ski, TEXT("SchoolRest")), SkiAnimals(Ski, TEXT("SkiAnimals"));
	const FLinearColor Snow(.93f, .97f, 1.f), Shade(.55f, .75f, .95f), Crack(.12f, .45f, .9f), Flag(.95f, .25f, .1f), Carrot(1.f, .45f, .05f), Coal(.05f, .05f, .06f);
	/** Where the snow is loaded, as a share of the way from the crack to the foot. */
	constexpr float Loaded = .68f;
	/** The head's size when it falls off, in metres. */
	constexpr float Small = 12.f;
	/** How far apart the chairs of a lift hang, in metres. */
	constexpr float ChairGap = 15.f;
	/** From how far away riders, pupils and animals are drawn, in cm. */
	constexpr float Seen = 14000.f;
}

class FSkiTrick : public FMapTrick
{
public:
	void StartNearest()
	{
		const ABuggyPawn* C = Buggy();
		FSlope* Best = nullptr;
		float Near = 1e9f;
		if (C) for (FSlope& S : Slopes) if (const float D = FVector2f::Distance((S.At + S.To) * .5f, FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y)); D < Near) { Near = D; Best = &S; }
		if (Best) Start(*Best);
	}
	void StartAll() { for (FSlope& S : Slopes) Start(S); }
	void StandAll() { LooseThings.Reset(); }
	FString LooseText() const { return FString::Printf(TEXT("%d of %d lie around"), LooseThings.Away(), LooseThings.Num()); }
	void RefillAll() { for (FSlope& S : Slopes) S.ReadyIn = 0; }
	FString Text() const
	{
		int32 N = 0;
		for (const FSlope& S : Slopes) N += IsReady(S);
		return FString::Printf(TEXT("%d of %d slopes are full"), N, Slopes.Num());
	}

	/** The ski school sets off now, down the slope that is nearest to the car. */
	void SendSchool() { StartSchool(); }
	FString SchoolText() const { return School.On == INDEX_NONE ? FString::Printf(TEXT("next one in %d s"), FMath::CeilToInt(FMath::Max(School.Rest, 0.f))) : FString(TEXT("on their way")); }
	void FillChairs()
	{
		// Show the F1 riders but keep the real respawn timers for the hat.
		for (const auto& Chair : Emptied) Refilled.Add(Chair.Key);
	}
	FString RiderText() const { return FString::Printf(TEXT("%d knocked out so far"), Knocked); }

	virtual void Begin() override
	{
		for (const FMapZone* Z : FMapTables::Zones(FName(SkiTrick::Ski), "Slope"))
		{
			FSlope& S = Slopes.AddDefaulted_GetRef();
			S.At = Z->At; S.To = Z->To; S.Half = Z->Width * .5f;
		}
		FindChairs();
		// Begin runs as soon as the walking grid is loaded, even while the round clock is stopped.
		if (Art().HasModel("Ski_Ibex") && Art().HasModel("Ski_Marmot") && Art().HasModel("Ski_Hare") && Art().HasModel("Ski_Chough")) FindAnimals();
		FindHead();
		LooseThings.Begin(Home->GetWorld(), { { TEXT("Avalanche_fence") }, { TEXT("Slope_flag"), true }, { TEXT("Piste_disc"), true }, { TEXT("Sign_") }, { TEXT("Metre_board") }, { TEXT("Hockey_goal") },
			{ TEXT("Skis_in_the_snow") }, { TEXT("Sledge") }, { TEXT("Snowballs") }, { TEXT("Surfer_in_the_snow") } });
	}

	virtual void NewRound() override
	{
		for (FSlope& S : Slopes) { S.ReadyIn = S.EarnIn = 0; S.Front = -1.f; S.Hit.Reset(); }
		Under.Reset(); Ride = FVector2f::ZeroVector; bHead = false; Stuck.Reset(); Groove.Reset(); Trail.Reset(); UnderBoss.Reset(); BossWas.Reset(); LooseThings.Reset();
		Emptied.Reset(); Refilled.Reset(); Fallen.Reset(); RiderWas.Reset(); Knocked = 0; School = FSchool();
		Scenery.Initialize(26); AnimalsAsk = 0.f;
		for (FAnimal& A : Animals) A.Hit = FTossed();
	}
	virtual void NewWave(int32 Wave) override { WaveNow = Wave; }

	virtual void Step(float Dt) override
	{
		using namespace SkiTrick;
		if (!ChairsReady()) { Hang.Reset(); Emptied.Reset(); Refilled.Reset(); Fallen.Reset(); }
		else if (LiftSpeed > 0.f || Hang.IsEmpty()) MoveChairs(LiftSpeed / ChairGap * Dt);
		ABuggyPawn* C = Buggy();
		StepRiders(C, Dt);
		StepSchool(C, Dt);
		StepAnimals(C, Dt);
		LooseThings.Step(Dt, C, [this, C](const FVector& At, const FVector& Fast, const FString& Mesh)
		{
			const bool bSnow = Mesh.StartsWith(TEXT("Snowballs")) || Mesh.StartsWith(TEXT("Surfer")) || Mesh.StartsWith(TEXT("Skis"));
			const float Hard = FMath::Clamp(float(Fast.Size2D()) / 2500.f, .3f, 1.f);
			Round().Noise(bSnow ? "SnowballHit" : "Ram", At, .5f * Hard, bSnow ? 1.1f : 1.5f);
			Round().Fx()->Burst(At, 12, .8f * Hard, Snow, bSnow ? Shade : FLinearColor(.45f, .25f, .12f), .1f);
			C->Shake(.12f * Hard);
		});
		// A landing says how long the jump was.
		if (C && !C->OnLanded.IsBoundToObject(Home)) C->OnLanded.AddWeakLambda(Home, [this](const FBuggyLanding& L, float) { Landed(L.AirTime); });
		const FVector2f P = C ? FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y) : FVector2f(1e9f, 1e9f);
		FVector2f Want = FVector2f::ZeroVector;
		for (FSlope& S : Slopes) if (S.Front >= 0.f) Slip(S, Dt, P, Want);
		Ride += (Want - Ride) * FMath::Min(Dt * 4.f, 1.f);
		if (Want.IsZero() && Ride.Size() < 5.f) Ride = FVector2f::ZeroVector;
		Car.Carry = FVector(Ride.X, Ride.Y, 0);

		Car.Grip = 1.f;
		if (const FMapZone* Z = FMapTables::Zone(FName(Ski), "Ice"))
		{
			const FVector2f Along = Z->Way(), D = P - Z->At;
			if (const float U = D | Along; U > 0.f && U < Z->Length() && FMath::Abs(D | FVector2f(-Along.Y, Along.X)) < Z->Width * .5f) Car.Grip = FMath::Clamp(1.f - Slippery / 100.f, .05f, 1.f);
		}
		for (auto It = Under.CreateIterator(); It; ++It) if (Now() > It->Value) It.RemoveCurrent();
	}

	// ---- the crowd

	virtual float Pace(const FSurfer& S) override
	{
		using namespace SkiTrick;
		if (S.Info->bBoss || S.Info->bFlies || S.Info->bHuntsCar || Sled <= 4.f) return 1.f;
		if (SledSlopes.On() && !Slopes.ContainsByPredicate([&](const FSlope& Is) { return IsOn(Is, S.Flat(), 1.f); })) return 1.f;
		// Only where it goes down. Uphill they have to walk.
		const float Yaw = FMath::DegreesToRadians(S.Yaw), Down = -(Slope(S.Flat()) | FVector2f(FMath::Cos(Yaw), FMath::Sin(Yaw)));
		return FMath::Lerp(1.f, Sled / 4.f, FMath::Clamp((Down - .02f) / .06f, 0.f, 1.f));
	}

	virtual float Lift(const FSurfer& S, double Clock) override
	{
		if (Under.IsEmpty()) return 0.f;
		const double* Until = Under.Find(S.Id);
		// Only the legs and the board stick out, and at the end they dig themselves out.
		return Until ? -105.f * FMath::Clamp(float(*Until - Clock) * 1.5f, 0.f, 1.f) : 0.f;
	}

	virtual void Moved(FSurfer& S, float Dt) override
	{
		if (Stuck.IsEmpty() || S.Mood != ESurferMood::Held) return;
		// Round and round with the head.
		if (const FVector* On = Stuck.Find(S.Id)) { S.Pos = HeadMiddle() + Turned.RotateVector(*On) * (Size * 50.f + 20.f) - FVector(0, 0, 80); S.Yaw += 60.f * Dt; }
	}

	virtual bool CanPutBack(const FVector& At, float Clearance) const override
	{
		// The head has no collision yet on the way down.
		return !bHead || FVector2f::DistSquared(FVector2f(At.X, At.Y), Head) > FMath::Square(Size * 50.f + Clearance);
	}

	// ---- the snowman's head

	virtual void EventBegins() override
	{
		const FMapZone* Man = FMapTables::Zone(FName(SkiTrick::Ski), "SnowHead");
		const FMapZone* Ring = FMapTables::Zone(FName(SkiTrick::Ski), "SnowRing");
		if (!Man || !Ring) return;
		Head = Man->At; Middle = Ring->At; Radius = Ring->Width;
		HeadVel = (Middle - Head).GetSafeNormal() * (SkiTrick::HeadSpeed * 100.f);
		Size = SkiTrick::Small; Fall = 34.f; Turned = FQuat::Identity; Gone = 0.f; Rams = Most = 0; Loose = RamRest = 0.f;
		bHead = true; Groove.Reset(); Trail.Reset(); Stuck.Reset();
		Round().Noise2D("LullabyBroken");
	}

	virtual void EventStep(float Dt) override
	{
		using namespace SkiTrick;
		if (!bHead) return;
		Fall = FMath::Max(Fall - Dt * 26.f, 0.f);
		RamRest -= Dt; Loose -= Dt;
		const FVector2f Was = Head, From = Head - Middle;
		const float Far = From.Size(), Speed = HeadSpeed * 100.f;
		const FVector2f Out = From / FMath::Max(Far, 1.f), Round2(-Out.Y, Out.X);
		// Along its ring, and back onto it from wherever it is. After a shove it goes where you sent it for a while.
		const FVector2f Want = (Round2 * FMath::Clamp(1.4f - FMath::Abs(Far - Radius) / 5000.f, 0.f, 1.f) + Out * FMath::Clamp((Radius - Far) / 2500.f, -1.f, 1.f)).GetSafeNormal() * Speed;
		HeadVel += (Want - HeadVel) * FMath::Min(Dt * (Loose > 0.f ? .08f : 1.1f), 1.f);
		// Never up the hill to the tank.
		const FVector2f FromTank = Head - Round().Map().Tank;
		if (const float D = FromTank.Size(); D < 6500.f && (HeadVel | FromTank) < 0.f) HeadVel += FromTank / FMath::Max(D, 1.f) * 1600.f * Dt * (1.f + (6500.f - D) / 800.f);
		Head += HeadVel * Dt;
		Head.X = FMath::Clamp(Head.X, -31000.f, 31000.f); Head.Y = FMath::Clamp(Head.Y, -27000.f, 27000.f);
		const FVector2f Moved2 = Head - Was;
		if (Far < Radius * 1.25f) Gone += FMath::Abs(FMath::Atan2(From.X * (Head - Middle).Y - From.Y * (Head - Middle).X, From | (Head - Middle))) / (2.f * PI);
		Size = FMath::Lerp(Small, FMath::Max(HeadSize.Get(), Small), FMath::Clamp(Gone / FMath::Max(HeadLaps.Get(), .1f), 0.f, 1.f));
		const float R = Size * 50.f;
		if (!Moved2.IsNearlyZero()) Turned = FQuat(FVector(-Moved2.Y, Moved2.X, 0).GetSafeNormal(), Moved2.Size() / R) * Turned;
		Turned.Normalize();
		if (Groove.IsEmpty() || FVector2f::Distance(Groove.Last(), Head) > 700.f)
		{
			if (Groove.Num() >= 320) { Groove.RemoveAt(0); Trail.RemoveAt(0); }
			Groove.Add(Head);
			FTransform Track = Lies(Head, FMath::RadiansToDegrees(FMath::Atan2(HeadVel.Y, HeadVel.X)), 4.f);
			Track.SetScale3D(FVector(1, Size / Small * .9f, 1));
			Trail.Add(Track);
		}
		if (Fall > 0.f) return;

		for (FSurfer* S : Crowd().Gather(Head, R * .8f + 120.f))
		{
			if (!IsLight(*S)) continue;
			if (Stuck.Num() < HeadHolds && Crowd().Hold(*S, 300.f, ESurferClip::Cheer, true))
			{
				// On the side that touches the ground right now, a little to the left or right.
				const FVector Dir = Turned.UnrotateVector(FVector(HeadVel.X, HeadVel.Y, 0).GetSafeNormal() * .8 + FVector(Dice.FRandRange(-.7f, .7f), Dice.FRandRange(-.7f, .7f), -.4)).GetSafeNormal();
				Stuck.Add(S->Id, Dir);
				Most = FMath::Max(Most, Stuck.Num());
				if (!Home->EventByHand() && CanEarn()) FTankHats::Best("StuckToHead", Most);
				Round().Noise("SnowballHit", S->Pos, .6f);
			}
			else if (S->Mood != ESurferMood::Held) Crowd().KnockDown(*S, FVector(HeadVel.X * .9f, HeadVel.Y * .9f, 700.));
		}

		if (ABuggyPawn* C = Buggy(); C && RamRest <= 0.f)
		{
			const FVector P = C->GetActorLocation(), V = C->GetState().Velocity;
			const FVector2f To = Head - FVector2f(P.X, P.Y), Fast(V.X, V.Y);
			if (To.Size() < R + 330.f && P.Z < High(Head) + R * 2.f && ((Fast - HeadVel) | To.GetSafeNormal()) > 500.f)
			{
				RamRest = .8f; Loose = 5.f; ++Rams;
				HeadVel = HeadVel * .45f + To.GetSafeNormal() * Fast.Size() * .8f;
				C->Shake(.5f);
				Round().Noise("SnowballHit", P, 1.3f, .7f);
				Round().Fx()->Burst(HeadMiddle() - FVector(To.X, To.Y, 0).GetSafeNormal() * R, 34, 1.4f, Snow, Shade, .1f);
			}
		}
		if (Gone >= HeadLaps || Rams >= HeadRams) { Burst(); Home->Clock.StopNow(); }
	}

	virtual void EventEnds() override { if (bHead) Burst(); }

	// ---- what a save keeps: the slopes' snow, whoever lies under it, and the head with its groove and everybody who sticks to it
	virtual void EventResumes() override
	{
		if (const FMapZone* Ring = FMapTables::Zone(FName(SkiTrick::Ski), "SnowRing")) { Middle = Ring->At; Radius = Ring->Width; }
	}
	virtual void Keep(FMapKeep& K) override
	{
		K(TEXT("slide"), Ride);
		int32 Seed = Scenery.GetCurrentSeed();
		K(TEXT("sceneryDice"), Seed, MIN_int32, MAX_int32);
		if (K.Reads()) Scenery.Initialize(Seed);
		K(TEXT("knocked"), Knocked, 0, 100000000);
		K(TEXT("chairShare"), ChairShare, 0.f, 1.f);
		K(TEXT("chairs"), ChairNow);
		K(TEXT("refilled"), Refilled);
		TMap<int32, double> Empty;
		if (!K.Reads()) for (const auto& Seat : Emptied) Empty.Add(Seat.Key, Seat.Value);
		K(TEXT("emptyChairs"), Empty);
		if (K.Reads())
		{
			for (const auto& Seat : Empty) if (ChairSpots.IsValidIndex(Seat.Key)) Emptied.Add(Seat.Key, float(FMath::Clamp(Seat.Value, 0., 3600.)));
			if (ChairNow.Num() != ChairSpots.Num() || ChairNow.ContainsByPredicate([this](int32 i) { return !NextChair.IsValidIndex(i); })) ChairNow.Reset();
			if (ChairsReady() && !ChairNow.IsEmpty()) MoveChairs(0.f);
		}
		K.List(TEXT("fallen"), Fallen, [](FMapKeep& One, FFaller& F)
		{
			if (One.Reads()) { F.At = F.Vel = FVector::ZeroVector; F.Was = MakeShared<FPropMemo>(); }
			One(TEXT("piece"), F.Piece); One(TEXT("at"), F.At); One(TEXT("vel"), F.Vel);
			One(TEXT("yaw"), F.Yaw); One(TEXT("spin"), F.Spin); One(TEXT("lies"), F.Lies);
		}, 512);
		K(TEXT("schoolSlope"), School.On, INDEX_NONE, Slopes.Num() - 1);
		K(TEXT("schoolGone"), School.Gone); K(TEXT("schoolRest"), School.Rest); K(TEXT("scream"), School.Scream);
		auto Toss = [](FMapKeep& One, FTossed& F)
		{
			One(TEXT("off"), F.Off); One(TEXT("vel"), F.Vel); One(TEXT("spin"), F.Spin); One(TEXT("air"), F.bAir);
		};
		K.List(TEXT("skiClass"), School.Who, Toss, 13);
		K(TEXT("animalsAsk"), AnimalsAsk);
		K.List(TEXT("skiAnimals"), Animals, [&Toss](FMapKeep& One, FAnimal& A)
		{
			One(TEXT("piece"), A.Piece); One(TEXT("at"), A.At); One(TEXT("yaw"), A.Yaw);
			if (One.Reads()) A.Ring = 700.f;
			One(TEXT("clock"), A.Clock, 0.f); One(TEXT("ring"), A.Ring, 1.f, 1e5f); One(TEXT("up"), A.Up); One(TEXT("free"), A.bFree);
			Toss(One, A.Hit);
		}, 512);
		TArray<int32> Ready, Earn;
		TArray<FVector2f> Down;
		for (const FSlope& S : Slopes) { Ready.Add(S.ReadyIn); Earn.Add(S.EarnIn); Down.Add(FVector2f(S.Front, S.bEarns ? 1.f : 0.f)); }
		K(TEXT("slopesReady"), Ready, 64); K(TEXT("slopesEarn"), Earn, 64); K(TEXT("slopesDown"), Down, 64);
		for (int32 i = 0; i < Slopes.Num(); ++i)
		{
			FSlope& S = Slopes[i];
			if (K.Reads())
			{
				if (Ready.IsValidIndex(i)) S.ReadyIn = FMath::Clamp(Ready[i], 0, 100000);
				if (Earn.IsValidIndex(i)) S.EarnIn = FMath::Clamp(Earn[i], 0, 100000);
				if (Down.IsValidIndex(i)) { S.Front = FMath::Clamp(Down[i].X, -1.f, 1e6f); S.bEarns = Down[i].Y > .5f; }
			}
			if (S.Front >= 0.f || K.Reads()) K.Who(*FString::Printf(TEXT("slopeHit%d"), i), S.Hit);
		}
		// Times on the round's clock, which starts somewhere else after loading.
		const double Clock = Now();
		TMap<int32, double> Buried;
		for (const TPair<int32, double>& U : Under) Buried.Add(U.Key, U.Value - Clock);
		K.Who(TEXT("under"), Buried);
		if (K.Reads() && K.Has(TEXT("under"))) { Under.Reset(); for (const TPair<int32, double>& U : Buried) Under.Add(U.Key, Clock + FMath::Clamp(U.Value, 0., 600.)); }

		K(TEXT("head"), bHead); K(TEXT("headAt"), Head); K(TEXT("headVel"), HeadVel); K(TEXT("headTurn"), Turned);
		K(TEXT("headMiddle"), Middle); K(TEXT("headRing"), Radius, 100.f, 100000.f);
		K(TEXT("headSize"), Size, SkiTrick::Small, 10000.f); K(TEXT("headFall"), Fall, 0.f, 34.f); K(TEXT("headGone"), Gone, 0.f, 1000.f);
		K(TEXT("headRams"), Rams, 0, 1000); K(TEXT("headMost"), Most, 0, 10000); K(TEXT("headLoose"), Loose, -1e6f, 60.f); K(TEXT("headRamRest"), RamRest, -1e6f, 60.f);
		K.Who(TEXT("headStuck"), Stuck);
		// The groove with how wide each piece of it is. How it lies on the snow is worked out again.
		TArray<FVector> Dug;
		for (int32 i = 0; i < Groove.Num(); ++i) Dug.Add(FVector(Groove[i].X, Groove[i].Y, Trail.IsValidIndex(i) ? Trail[i].GetScale3D().Y : 1.));
		K(TEXT("headGroove"), Dug, 320);
		if (!K.Reads() || !K.Has(TEXT("headGroove"))) return;
		Groove.Reset(); Trail.Reset();
		for (const FVector& D : Dug) Groove.Add(FVector2f(float(D.X), float(D.Y)));
		for (int32 i = 0; i < Groove.Num(); ++i)
		{
			const FVector2f Along = Groove[FMath::Min(i + 1, Groove.Num() - 1)] - Groove[FMath::Max(i - 1, 0)];
			FTransform Track = Lies(Groove[i], FMath::RadiansToDegrees(FMath::Atan2(Along.Y, Along.X)), 4.f);
			Track.SetScale3D(FVector(1., FMath::Clamp(Dug[i].Z, .1, 50.), 1.));
			Trail.Add(Track);
		}
	}
	virtual void Restored() override
	{
		Car.Carry = FVector(Ride.X, Ride.Y, 0.);
		// The head is only there while its event runs. Its groove stays.
		if (!IsEventOn()) { bHead = false; Stuck.Reset(); }
		if (HeadVel.Size() > 20000.f) HeadVel = HeadVel.GetSafeNormal() * 20000.f;
		for (auto It = Stuck.CreateIterator(); It; ++It)
		{
			// Nobody is held when a moment is loaded, so the head takes hold of its own again.
			FSurfer* S = Crowd().Find(It->Key);
			if (!S || !IsLight(*S) || !Crowd().Hold(*S, 300.f, ESurferClip::Cheer, true)) It.RemoveCurrent();
			else It->Value = It->Value.IsNearlyZero() ? FVector(0., 0., -1.) : It->Value.GetSafeNormal();
		}
	}

	virtual void Lines(TArray<FMapLine>& Out) override
	{
		// The slopes that are ready to slide.
		for (const FSlope& S : Slopes)
		{
			if (!IsReady(S)) continue;
			FMapLine& L = Out.AddDefaulted_GetRef();
			L.Color = SkiTrick::Snow; L.Width = 7.f; L.Points = { S.At, FMath::Lerp(S.At, S.To, SkiTrick::Loaded) };
		}
		if (bHead) { FMapLine& L = Out.AddDefaulted_GetRef(); L.Color = SkiTrick::Carrot; L.Width = 10.f; L.Points = { Head - HeadVel * .5f, Head + HeadVel * .5f }; }
	}

	/** The shark rider swims under snow here. */
	virtual bool Instead(FName Piece, const FTransform& At, FName Clip, float Time, int32 Id) override
	{
		static const TMap<FName, FName> Snowy = { { "SharkFin", "Snow_Fin" }, { "SandBulge", "Snow_Bulge" }, { "SandWake", "Snow_Wake" } };
		const FName* Mine = Snowy.Find(Piece);
		if (!Mine || !Shows(*Mine) || UnderBoss.Num() >= 12) return false;
		UnderBoss.Add({ *Mine, At, Clip, Time, Id });
		return true;
	}

	virtual void Draw() override
	{
		using namespace SkiTrick;
		const float T = (float)Now();
		for (const FUnderBoss& U : UnderBoss) Art().Put(U.Piece, U.At, U.Clip, U.Time, &BossWas.FindOrAdd({ U.Id, U.Piece }));
		UnderBoss.Reset();
		DrawRiders(T);
		DrawSchool(T);
		DrawAnimals();
		// Keep the whole warning and wall visible while a partial import is still missing pieces.
		const bool bModels = Shows(FrontA) && Shows(FrontB) && Shows(Hops) && Shows(Debris) && Shows(CrackPiece) && Shows(Pennant);
		if (bModels) DrawModels(T);
		else for (const FSlope& S : Slopes)
		{
			const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), Side(-Downhill.Y, Downhill.X);
			const float Half = S.Half * Wide / 100.f, Yaw = FMath::RadiansToDegrees(FMath::Atan2(Downhill.Y, Downhill.X));
			if (IsReady(S))
			{
				// The blue crack at the top, with little flags.
				for (float V = -Half; V <= Half; V += 380.f) Put(EToyShape::Cube, OnGround(S.At + Side * V + Downhill * 60.f * FMath::Sin(V * .01f), 6.f), FVector(70, 420, 14), Crack, FQuat(FRotator(0, Yaw + 14.f * FMath::Sin(V * .017f), 0)), .3f);
				for (const float V : { -1.f, -.33f, .33f, 1.f })
				{
					Put(EToyShape::Cylinder, OnGround(S.At + Side * V * Half, 150.f), FVector(12, 12, 300), Coal);
					Put(EToyShape::Cone, OnGround(S.At + Side * V * Half, 260.f), FVector(70, 14, 110), Flag, FQuat(FRotator(90.f, Yaw + 20.f * FMath::Sin(T * 3.f + V), 0)), .3f);
				}
			}
			if (S.Front < 0.f) continue;
			// Three rows of tumbling snow, the first one the highest. It gets lower on the last metres.
			const float Long = FVector2f::Distance(S.At, S.To), Low = FMath::Clamp((Long - S.Front) / 1200.f, .15f, 1.f) * FMath::Clamp(S.Front / 800.f, .2f, 1.f);
			const int32 N = FMath::Clamp(FMath::CeilToInt(Half * 2.f / 380.f), 3, 60);
			for (int32 Row = 0; Row < 3; ++Row) for (int32 i = 0; i < N; ++i)
			{
				const float V = FMath::Lerp(-Half, Half, (i + .5f) / N), Wild = FMath::Sin(T * 7.f + i * 2.3f + Row * 1.7f), U = S.Front - Row * 420.f + Wild * 70.f - FMath::Abs(V) * .12f;
				if (U < 0.f) continue;
				const float Big = (560.f - Row * 120.f + Wild * 80.f) * Low;
				Put(EToyShape::Sphere, OnGround(S.At + Downhill * U + Side * V, Big * .25f), FVector(Big * 1.1f, Big * 1.2f, Big), Row == 1 ? Shade : Snow, FQuat(FRotator(T * -300.f + i * 40.f, Yaw, 0)));
			}
		}
		if (Shows(GroovePiece)) for (const FTransform& G : Trail) Art().Put(GroovePiece, G);
		else for (const FVector2f& G : Groove) Put(EToyShape::Cylinder, OnGround(G, 3.f), FVector(820, 820, 6), Shade);

		const FMapZone* Man = FMapTables::Zone(FName(Ski), "SnowHead");
		const bool bSoon = Home->Clock.Stage == EMapEvent::Soon && !bHead;
		const float Big = (bHead ? Size : Small) * 100.f;
		Place(Ball, FTransform(Turned, HeadMiddle()), bHead && Fall <= 0.f);
		if (Ball && bHead) Ball->SetWorldScale3D(FVector(Big / 100.f));
		if (bHead && !Ball) Ball = Wall(EToyShape::Sphere, FVector(Big));
		if (IsValid(OwnHead)) { DrawOwnHead(bSoon, T); return; }
		if (!bHead && !(bSoon && Man)) return;
		// Crooked already, one wave before.
		const FQuat Q = bHead ? Turned : FQuat(FRotator(0, 90, 9.f + 6.f * FMath::Sin(T * 1.7f)));
		const FVector M = bHead ? HeadMiddle() : OnGround(Man->At, 4000.f);
		Put(EToyShape::Sphere, M, FVector(Big), Snow);
		const auto Bit = [&](EToyShape Shape, const FVector& Where, const FVector& Long, const FLinearColor& Color, const FRotator& Turn = FRotator::ZeroRotator) { Put(Shape, M + Q.RotateVector(Where * Big), Long * Big, Color, Q * FQuat(Turn)); };
		Bit(EToyShape::Cone, FVector(.62, 0, 0), FVector(.13, .13, .36), Carrot, FRotator(-90, 0, 0));
		for (const float Y : { -.17f, .17f }) Bit(EToyShape::Sphere, FVector(.42, Y, .2), FVector(.11), Coal);
		for (int32 i = -2; i <= 2; ++i) Bit(EToyShape::Sphere, FVector(.42 - .015 * i * i, i * .09, -.2 + .02 * i * i), FVector(.06), Coal);
	}

private:
	struct FSlope
	{
		FVector2f At = FVector2f::ZeroVector, To = FVector2f::ZeroVector;
		float Half = 0.f;
		/** The first wave in which it's full again. */
		int32 ReadyIn = 0, EarnIn = 0;
		bool bEarns = false;
		/** How far down the snow is, in cm, or below zero while it lies still. Whoever it has reached. */
		float Front = -1.f;
		TSet<int32> Hit;
		/** Where its crack and its pennants stand, worked out once for each width. */
		TArray<FTransform> Cracks, Pennants;
		float MarkedFor = -1.f;
		/** Where the pieces of its snow were in the last picture. */
		FPropMemo FrontWas[30], LumpWas[44];
	};

	/** Somebody the car hit, only for looks: they fly away from where they belong, land and slide back. */
	struct FTossed
	{
		/** Along the ground, and in Z above it. */
		FVector Off = FVector::ZeroVector, Vel = FVector::ZeroVector;
		float Spin = 0.f;
		bool bAir = false;
		FPropMemo Was;

		void Throw(const FVector& Push) { Vel = Push; bAir = true; }
		/** True when they land. */
		bool Step(float Dt)
		{
			if (!bAir) { Off *= FMath::Exp(-1.6f * Dt); return false; }
			Off += Vel * Dt; Vel.Z -= 1900. * Dt; Spin += 560.f * Dt;
			if (Off.Z > 0. || Vel.Z > 0.) return false;
			Off.Z = 0.; Spin = 0.f; bAir = false;
			return true;
		}
	};

	/** The push from a car that drives into somebody. */
	static FVector Bump(const ABuggyPawn& C, const FVector& From)
	{
		const FVector V = C.GetState().Velocity, Out = (From - C.GetActorLocation()).GetSafeNormal2D();
		return FVector(V.X, V.Y, 0) * .75 + Out * 300. + FVector(0, 0, 750. + .15 * V.Size2D());
	}
	static bool Hits(const ABuggyPawn* C, const FVector& At, float Reach) { return C && FVector::DistSquared(C->GetActorLocation(), At) < FMath::Square(Reach) && C->GetState().Velocity.SizeSquared() > FMath::Square(300.); }
	bool IsNear(const FVector& At, float Far) const { const ABuggyPawn* C = Buggy(); return C && FVector::DistSquared(C->GetActorLocation(), At) < FMath::Square(Far); }
	/** Lifted by the throw, and turning over around their middle. */
	static FTransform Thrown(const FTransform& Stands, const FTossed& W, float Belly)
	{
		const FQuat Q = Stands.GetRotation() * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(W.Spin));
		return FTransform(Q, Stands.GetLocation() + FVector(0, 0, W.Off.Z) + Stands.GetRotation().RotateVector(FVector(0, 0, Belly)) - Q.RotateVector(FVector(0, 0, Belly)));
	}

	// ---- the surfers in the chairlifts

	bool CanEarn() const
	{
		// A robot can load a player's saved setup too. Keep the existing F1 override for deliberate hat tests.
		return !Round().bQuiet && !Round().IsOver() && (FTankHats::bAlways || (Round().HasSetup() && Buggy() && !Buggy()->bAutoDrive));
	}
	bool ChairsReady() const { return IsValid(Chairs) && !ChairSpots.IsEmpty() && Chairs->GetInstanceCount() == ChairSpots.Num(); }
	bool RidersThere() const { return !Hang.IsEmpty() && ChairsReady() && Shows("Lift_Rider_A") && Shows("Lift_Rider_B") && Shows("Lift_Rider_C"); }
	static FName RiderOf(int32 Chair, int32 Seat)
	{
		static const FName Looks[3] = { "Lift_Rider_A", "Lift_Rider_B", "Lift_Rider_C" };
		return Looks[(Chair * 2 + Seat) % 3];
	}
	/** How many sit in this chair: nobody, or one to three. */
	int32 Riders(int32 Chair) const { return FMath::Frac(Chair * .618034f + .31f) * 100.f < SkiTrick::LiftRiders && (!Emptied.Contains(Chair) || Refilled.Contains(Chair)) ? 1 + Chair * 7 % 3 : 0; }
	FVector SeatAt(int32 Chair, int32 Seat) const { return Hang[Chair].TransformPosition(FVector(52, Seat == 0 ? 0 : Seat == 1 ? -100 : 100, 8)); }

	void StepRiders(const ABuggyPawn* C, float Dt)
	{
		using namespace SkiTrick;
		for (auto It = Emptied.CreateIterator(); It; ++It) if ((It->Value -= Dt) <= 0.f) { Refilled.Remove(It->Key); It.RemoveCurrent(); }
		if (!RidersThere()) { Fallen.Reset(); return; }
		const bool bMoving = C && C->IsFree() && C->GetState().Velocity.SizeSquared() > FMath::Square(300.);
		for (int32 i = 0; bMoving && i < Hang.Num(); ++i)
		{
			if (FVector::DistSquared(C->GetActorLocation(), Hang[i].GetLocation()) > FMath::Square(600.)) continue;
			const FVector Bench = Hang[i].TransformPosition(FVector(20, 0, 60));
			if (!Hits(C, Bench, 420.f)) continue;
			const int32 N = Riders(i);
			if (!N) continue;
			for (int32 k = 0; k < N; ++k)
			{
				FFaller& F = Fallen.AddDefaulted_GetRef();
				F.Piece = RiderOf(i, k); F.At = SeatAt(i, k); F.Yaw = Hang[i].Rotator().Yaw; F.Was = MakeShared<FPropMemo>();
				F.Vel = Bump(*C, F.At) + FVector(Scenery.FRandRange(-250.f, 250.f), Scenery.FRandRange(-250.f, 250.f), Scenery.FRandRange(0.f, 300.f));
			}
			if (!Refilled.Contains(i) && CanEarn()) FTankHats::Add("LiftKnocks", N);
			Refilled.Remove(i);
			Emptied.Add(i, FMath::Max(LiftBack.Get(), 1.f));
			Knocked += N;
			Round().Noise("Ram", Bench, .8f, 1.3f);
			Round().Detail("surfer_voice_wipeout", Bench, .3f, true, 1.1f);
		}
		for (int32 i = Fallen.Num() - 1; i >= 0; --i)
		{
			FFaller& F = Fallen[i];
			// Deep in the snow, with the legs up, and gone after a while.
			if (F.Lies > 0.f) { if ((F.Lies -= Dt) <= 0.f) Fallen.RemoveAt(i); continue; }
			F.Vel.Z -= 981. * Dt; F.At += F.Vel * Dt; F.Spin += 420.f * Dt;
			const float Floor = High(FVector2f(F.At.X, F.At.Y));
			if (F.At.Z > Floor + 20.f) continue;
			F.At.Z = Floor + 20.f; F.Spin = 180.f; F.Lies = 5.f;
			Round().Noise("SnowballHit", F.At, .9f);
			Round().Fx()->Burst(F.At, 18, 1.1f, Snow, Shade, .1f);
		}
	}

	void DrawRiders(float T)
	{
		const ABuggyPawn* C = Buggy();
		if (!C || !RidersThere()) return;
		const FVector CarAt = C->GetActorLocation();
		static const FName WaveClip("Wave");
		RiderWas.SetNum(Hang.Num() * 3);
		for (int32 i = 0; i < Hang.Num(); ++i)
		{
			if (FVector::DistSquared(CarAt, Hang[i].GetLocation()) >= FMath::Square(SkiTrick::Seen)) continue;
			const int32 N = Riders(i);
			if (!N) continue;
			const FQuat Looks = FPropArt::Facing(Hang[i].Rotator().Yaw);
			for (int32 k = 0; k < N; ++k) Art().Put(RiderOf(i, k), FTransform(Looks, SeatAt(i, k)), WaveClip, T + i * .83f + k * 1.1f, &RiderWas[i * 3 + k]);
		}
		// Head over heels around the belly, 80 cm above the seat.
		for (const FFaller& F : Fallen)
		{
			if (!IsNear(F.At, SkiTrick::Seen)) continue;
			const FQuat Q = FPropArt::Facing(F.Yaw) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(F.Spin));
			Art().Put(F.Piece, FTransform(Q, F.At + FVector(0, 0, 80) - Q.RotateVector(FVector(0, 0, 80))), WaveClip, T * 3.f, F.Was.Get(), F.Lies > 0.f ? FMath::Min(F.Lies * 2.f, 1.f) : 1.f);
		}
	}

	// ---- King Kelvin's ski school

	bool SchoolThere() const { return Shows("Ski_Teacher") && Shows("Ski_Pupil_A") && Shows("Ski_Pupil_B") && Shows("Ski_Pupil_C"); }

	static int32 PupilCount() { return FMath::Clamp(FMath::RoundToInt(SkiTrick::SchoolPupils.Get()), 0, 12); }
	void StartSchool()
	{
		if (!SchoolThere() || !PupilCount()) return;
		const ABuggyPawn* C = Buggy();
		if (!C) return;
		const FVector2f P(C->GetActorLocation().X, C->GetActorLocation().Y);
		int32 Best = INDEX_NONE;
		float Close = 1e12f;
		for (int32 i = 0; i < Slopes.Num(); ++i)
			if (const float D = FVector2f::DistSquared((Slopes[i].At + Slopes[i].To) * .5f, P); Slopes[i].Front < 0.f && D < Close) { Close = D; Best = i; }
		if (Best == INDEX_NONE) return;
		School.On = Best; School.Gone = 0.f; School.Scream = 1.f;
		School.Who.Reset(); School.Who.SetNum(1 + PupilCount());
	}

	/** How far down the slope each one of them is. */
	float FarDown(int32 Who) const { return School.Gone - (Who ? 380.f + Who * 270.f : 0.f); }
	/** Where they belong on their long curves, one behind the other. */
	static FVector2f LineAt(const FSlope& S, float U, float& Yaw)
	{
		constexpr float Bend = 2.f * PI / 5600.f;
		const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), Side(-Downhill.Y, Downhill.X);
		const float Swing = S.Half * .4f;
		const FVector2f Way = Downhill + Side * (Swing * Bend * FMath::Cos(U * Bend));
		Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
		return S.At + Downhill * U + Side * (Swing * FMath::Sin(U * Bend));
	}

	void StepSchool(const ABuggyPawn* C, float Dt)
	{
		using namespace SkiTrick;
		if (!SchoolThere() || !PupilCount()) { School.On = INDEX_NONE; return; }
		if (!Slopes.IsValidIndex(School.On)) { School.On = INDEX_NONE; if ((School.Rest -= Dt) <= 0.f) StartSchool(); return; }
		if (School.Who.Num() != 1 + PupilCount()) School.Who.SetNum(1 + PupilCount());
		const FSlope& S = Slopes[School.On];
		const float Long = FVector2f::Distance(S.At, S.To);
		School.Gone += SchoolSpeed * 100.f * Dt;
		if (FarDown(School.Who.Num() - 1) > Long) { School.On = INDEX_NONE; School.Rest = SchoolRest; return; }
		if (!IsNear(OnGround((S.At + S.To) * .5f), Seen + Long * .5f)) return;
		const FVector2f Downhill = (S.To - S.At).GetSafeNormal();
		float Yaw;
		for (int32 i = 0; i < School.Who.Num(); ++i)
		{
			FTossed& W = School.Who[i];
			const float U = FarDown(i);
			if (U < 0.f || U > Long) continue;
			const bool bLands = W.Step(Dt);
			const FVector At = OnGround(LineAt(S, U, Yaw) + FVector2f(W.Off.X, W.Off.Y), W.Off.Z + (i ? 60.f : 180.f));
			if (bLands) { Round().Noise("SnowballHit", At, i ? .5f : 1.f, i ? 1.3f : .7f); Round().Fx()->Burst(At, i ? 8 : 24, i ? .7f : 1.3f, Snow, Shade, .1f); }
			if (W.bAir) continue;
			// An avalanche takes them along just like a car.
			const bool bSnow = S.Front >= 0.f && U < S.Front + 100.f && U > S.Front - 700.f;
			if (!bSnow && !Hits(C, At, i ? 330.f : 480.f)) continue;
			W.Throw((bSnow ? FVector(Downhill.X, Downhill.Y, .9) * Scenery.FRandRange(800.f, 1100.f) : Bump(*C, At)) * (i ? 1. : .6));
			Round().Noise(i ? "SnowballHit" : "Ram", At, .7f, i ? 1.2f : .8f);
			Round().Detail("surfer_voice_wipeout", At, .3f, true, i ? 1.35f : .75f);
		}
		// Somebody is always screaming.
		if ((School.Scream -= Dt) > 0.f) return;
		School.Scream = Scenery.FRandRange(1.6f, 3.f);
		const int32 Loud = Scenery.RandRange(1, School.Who.Num() - 1);
		if (const float U = FarDown(Loud); U > 0.f && U < Long) Round().Detail("surfer_voice_wipeout", OnGround(LineAt(S, U, Yaw), 100.f), 1.f, true, 1.35f);
	}

	void DrawSchool(float T)
	{
		if (!Slopes.IsValidIndex(School.On) || !SchoolThere() || !PupilCount()) return;
		static const FName Pupils[3] = { "Ski_Pupil_A", "Ski_Pupil_B", "Ski_Pupil_C" }, Teacher("Ski_Teacher");
		const FSlope& S = Slopes[School.On];
		const float Long = FVector2f::Distance(S.At, S.To);
		if (!IsNear(OnGround((S.At + S.To) * .5f), SkiTrick::Seen + Long * .5f)) return;
		for (int32 i = 0; i < School.Who.Num(); ++i)
		{
			FTossed& W = School.Who[i];
			const float U = FarDown(i), Fade = FMath::Clamp(FMath::Min(U, Long - U) / 500.f, 0.f, 1.f);
			if (Fade <= 0.f) continue;
			float Yaw;
			const FVector2f Is = LineAt(S, U, Yaw) + FVector2f(W.Off.X, W.Off.Y);
			// The art looks along +Y, and Lies() wants to know where +X points.
			Art().Put(i ? Pupils[i % 3] : Teacher, Thrown(Lies(Is, Yaw - 90.f, 2.f), W, i ? 60.f : 180.f), i ? "Scream" : "Teach", T + i * .37f, &W.Was, Fade);
		}
	}

	// ---- animals, only to look at

	bool AnimalsThere() const { return SkiTrick::SkiAnimals.On() && Shows("Ski_Marmot") && Shows("Ski_Hare") && Shows("Ski_Ibex") && Shows("Ski_Chough"); }

	void FindAnimals()
	{
		// Always the same places, and without touching the round's own dice.
		FRandomStream Luck(26);
		const auto Add = [&](FName Piece, int32 HowMany, int32 Tries, float Apart)
		{
			for (int32 i = 0; i < HowMany; ++i)
			{
				FVector2f Best = FVector2f::ZeroVector;
				float Top = -1e9f;
				for (int32 k = 0, Good = 0; k < 80 && Good < Tries; ++k)
				{
					const float X = Luck.FRandRange(-29000.f, 29000.f), Y = Luck.FRandRange(-24000.f, 24000.f);
					const FVector2f P(X, Y);
					if (!IsFree(P, 6000.f) || Slopes.ContainsByPredicate([&](const FSlope& S) { return IsOn(S, P, 1.1f); })) continue;
					if (Animals.ContainsByPredicate([&](const FAnimal& A) { return FVector2f::DistSquared(A.At, P) < FMath::Square(Apart); })) continue;
					++Good;
					if (const float H = High(P); H > Top) { Top = H; Best = P; }
				}
				if (Top < -1e8f) continue;
				FAnimal& A = Animals.AddDefaulted_GetRef();
				A.Piece = Piece; A.At = Best; A.Yaw = Luck.FRandRange(0.f, 360.f); A.Clock = Luck.FRandRange(0.f, 9.f); A.Ring = Luck.FRandRange(700.f, 1300.f); A.Up = Luck.FRandRange(1300.f, 2100.f);
			}
		};
		// An ibex likes it high up, so it takes the highest of many places.
		Add("Ski_Ibex", 5, 25, 7000.f);
		Add("Ski_Marmot", 10, 1, 3000.f);
		Add("Ski_Hare", 6, 1, 3000.f);
		Add("Ski_Chough", 5, 1, 3000.f);
	}

	void StepAnimals(const ABuggyPawn* C, float Dt)
	{
		if (!C || !AnimalsThere()) return;
		// Somebody may build where they live.
		if ((AnimalsAsk -= Dt) <= 0.f) { AnimalsAsk = 1.f; for (FAnimal& A : Animals) A.bFree = IsFree(A.At); }
		const FVector2f P(C->GetActorLocation().X, C->GetActorLocation().Y);
		for (FAnimal& A : Animals)
		{
			if (!A.bFree || FVector2f::DistSquared(A.At, P) > FMath::Square(SkiTrick::Seen)) continue;
			const float D = FVector2f::Distance(A.At, P);
			const float Was = A.Clock;
			A.Clock += Dt;
			if (A.Piece == "Ski_Marmot")
			{
				// Six seconds up, five below. It ducks when a car comes, and waits there until it's gone.
				if (D < 1600.f) { if (Was >= 6.f) A.Clock = 6.f; else if (Was > .2f && Was < 5.6f) A.Clock = 5.6f; }
				if (Was < 3.4f && A.Clock >= 3.4f && A.Clock < 4.f) Round().Detail("lifeguard_whistle", OnGround(A.At, 180.f), 5.f, false, 1.7f);
				if (A.Clock > 11.f) A.Clock = 0.f;
			}
			else if (A.Piece == "Ski_Hare") { if (D < 2600.f) A.Clock += Dt * .5f; }
			else if (A.Piece == "Ski_Ibex")
			{
				const bool bLands = A.Hit.Step(Dt);
				const FVector At = OnGround(A.At + FVector2f(A.Hit.Off.X, A.Hit.Off.Y), A.Hit.Off.Z + 200.f);
				if (bLands) { Round().Detail("goat_lands", At, .5f); Round().Fx()->Burst(At, 20, 1.2f, SkiTrick::Snow, SkiTrick::Shade, .1f); }
				if (A.Hit.bAir) continue;
				// It looks at you, and it isn't impressed.
				if (D < 5000.f) A.Yaw += FMath::Clamp(FRotator::NormalizeAxis(FMath::RadiansToDegrees(FMath::Atan2(P.Y - A.At.Y, P.X - A.At.X)) - A.Yaw), -50.f * Dt, 50.f * Dt);
				if (Hits(C, At, 420.f)) { A.Hit.Throw(Bump(*C, At)); Round().Detail("goat_flies", At, .5f); }
			}
		}
	}

	void DrawAnimals()
	{
		const ABuggyPawn* C = Buggy();
		if (!C || Animals.IsEmpty() || !AnimalsThere()) return;
		const FVector2f P(C->GetActorLocation().X, C->GetActorLocation().Y);
		for (FAnimal& A : Animals)
		{
			if (!A.bFree || FVector2f::DistSquared(A.At, P) > FMath::Square(SkiTrick::Seen)) continue;
			if (A.Piece == "Ski_Marmot") Art().Put(A.Piece, Lies(A.At, A.Yaw - 90.f, 0.f), "Peek", A.Clock < 6.f ? FMath::Min(A.Clock, 5.95f) : 0.f, &A.Hit.Was);
			else if (A.Piece == "Ski_Hare")
			{
				// Six hops round its circle, then it sits for as long as two more. A hop takes two thirds of a second, and its feet are up for the first two thirds of that.
				constexpr float Hop = .6667f;
				const float N = A.Clock / Hop, In = FMath::Fmod(N, 8.f), Hops = FMath::FloorToFloat(N / 8.f) * 6.f + FMath::Min(FMath::FloorToFloat(In) + FMath::Min(FMath::Frac(In) / .66f, 1.f), 6.f);
				const float Angle = Hops * 210.f / A.Ring;
				Art().Put(A.Piece, Lies(A.At + FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * A.Ring, FMath::RadiansToDegrees(Angle), 0.f), "Hop", In < 6.f ? FMath::Frac(In) * Hop : Hop - .01f, &A.Hit.Was);
			}
			else if (A.Piece == "Ski_Chough")
			{
				// Round and round with its cheese, leaning into the turn.
				const float Angle = A.Clock * 900.f / (A.Ring * 1.6f);
				const FVector At = OnGround(A.At, A.Up + 120.f * FMath::Sin(A.Clock * .9f)) + FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0) * (A.Ring * 1.6f);
				Art().Put(A.Piece, FTransform(FPropArt::Facing(FMath::RadiansToDegrees(Angle) + 90.f) * FQuat(FVector::RightVector, FMath::DegreesToRadians(24.f)), At), "Fly", A.Clock, &A.Hit.Was);
			}
			else Art().Put(A.Piece, Thrown(Lies(A.At + FVector2f(A.Hit.Off.X, A.Hit.Off.Y), A.Yaw - 90.f, 0.f), A.Hit, 200.f), "Chew", A.Clock, &A.Hit.Was);
		}
	}

	/** Flat on the snow, looking along Yaw. */
	FTransform Lies(const FVector2f& At, float Yaw, float Up) const
	{
		const FVector2f S = Slope(At);
		return FTransform(FQuat::FindBetweenNormals(FVector::UpVector, FVector(-S.X, -S.Y, 1.).GetSafeNormal()) * FQuat(FRotator(0, Yaw, 0)), OnGround(At, Up));
	}

	/** The same as the plain shapes in Draw(), with the models of art/map-ski/events. Downhill is their +X. */
	void DrawModels(float T)
	{
		using namespace SkiTrick;
		const ABuggyPawn* C = Buggy();
		const FVector2f CarAt = C ? FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y) : FVector2f(1e9f, 1e9f);
		for (FSlope& S : Slopes)
		{
			const bool bFull = IsReady(S);
			if (!bFull && S.Front < 0.f) continue;
			const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), Side(-Downhill.Y, Downhill.X);
			const float Half = S.Half * Wide / 100.f, Yaw = FMath::RadiansToDegrees(FMath::Atan2(Downhill.Y, Downhill.X));
			if (bFull)
			{
				if (S.MarkedFor != Half)
				{
					S.MarkedFor = Half; S.Cracks.Reset(); S.Pennants.Reset();
					for (float V = -Half + 190.f; V < Half; V += 380.f) S.Cracks.Add(Lies(S.At + Side * V, Yaw, 4.f));
					// Twice their size, across the top and down both sides of the loaded snow, so that a full slope can be told from far away.
					for (const float V : { -1.f, -.33f, .33f, 1.f }) S.Pennants.Add(FTransform(FRotator(0, Yaw, 0), OnGround(S.At + Side * V * Half), FVector(2)));
					for (const float U : { .22f, .45f, Loaded }) for (const float V : { -1.f, 1.f }) S.Pennants.Add(FTransform(FRotator(0, Yaw, 0), OnGround(FMath::Lerp(S.At, S.To, U) + Side * V * Half), FVector(2)));
				}
				for (const FTransform& Is : S.Cracks) Art().Put(CrackPiece, Is);
				// They tremble while somebody is near enough to see it, and stand still for everybody else.
				const bool bNear = FVector2f::DistSquared(CarAt, S.At) < FMath::Square(9000.f);
				for (int32 i = 0; i < S.Pennants.Num(); ++i)
				{
					FTransform Is = S.Pennants[i];
					if (bNear) Is.SetRotation(FQuat(FRotator(2.f * FMath::Sin(T * 23.f + i), Yaw + 9.f * FMath::Sin(T * 3.f + i * 1.9f), 2.f * FMath::Sin(T * 19.f + i * 2.f))));
					Art().Put(Pennant, Is);
				}
			}
			if (S.Front < 0.f) continue;
			const float Long = FVector2f::Distance(S.At, S.To), Low = FMath::Clamp((Long - S.Front) / 1200.f, .15f, 1.f) * FMath::Clamp(S.Front / 800.f, .2f, 1.f);
			// The wall: pieces side by side, each one heaving in its own time.
			const int32 N = FMath::Clamp(FMath::CeilToInt(Half * 2.f / 780.f), 3, 30);
			for (int32 i = 0; i < N; ++i)
			{
				const float V = FMath::Lerp(-Half, Half, (i + .5f) / N), Wild = FMath::Sin(T * 6.f + i * 2.3f), U = S.Front - 100.f + Wild * 45.f - FMath::Abs(V) * .12f;
				if (U < 0.f) continue;
				const FVector2f At = S.At + Downhill * U + Side * V;
				// It ducks under a car that surfs on it, or nobody would see the car.
				const float Room = FMath::Clamp((FVector2f::Distance(CarAt, At - Downhill * 250.f) - 650.f) / 500.f, .3f, 1.f);
				FTransform Is = Lies(At, Yaw, -10.f);
				Is.SetRotation(Is.GetRotation() * FQuat(FRotator(4.f * FMath::Sin(T * 5.f + i * 1.7f), 0, 0)));
				Is.SetScale3D(FVector(FMath::Max(Low, .45f), FMath::Max(Half * 2.f / N / 780.f, .8f), Low * Room * (1.f + .08f * Wild)));
				Art().Put(i & 1 ? FrontB : FrontA, Is, NAME_None, 0.f, &S.FrontWas[i]);
			}
			// Lumps that hop along in front of it, and every sixth with something it took along.
			const int32 Lumps = FMath::Clamp(FMath::CeilToInt(Half * 2.f / 420.f), 4, 44);
			for (int32 i = 0; i < Lumps; ++i)
			{
				const float Luck = FMath::Frac(i * .618f), V = FMath::Lerp(-Half, Half, (i + .5f) / Lumps), Hop = FMath::Abs(FMath::Sin(T * (3.2f + Luck) + i * 2.1f)), U = S.Front + 260.f + 420.f * Luck - FMath::Abs(V) * .12f;
				if (U > Long + 200.f) continue;
				const bool bCatch = i % 6 == 2;
				const float Big = (bCatch ? 1.25f : .55f + .8f * Luck) * Low;
				Art().Put(bCatch ? Debris : Hops, FTransform(FQuat(FRotator(0, Yaw, 0)) * FQuat(FRotator(-FMath::Fmod(T * (260.f + 90.f * Luck) + i * 40.f, 360.f), 0, 0)) * FQuat(FRotator(0, i * 71.f, 0)),
					OnGround(S.At + Downhill * U + Side * V, 75.f * Big + 260.f * Hop * Low), FVector(Big)), NAME_None, 0.f, &S.LumpWas[i]);
			}
		}
	}

	/** The level's own snowman has a head with a face, one piece whose middle is its origin. The plain valley's stands on the ground and stays where it is. */
	void FindHead()
	{
		for (TActorIterator<AArtInstances> It(Home->GetWorld()); It && !OwnHead; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* M : All)
			{
				const UStaticMesh* Is = M->GetStaticMesh();
				if (!Is || Is->GetName() != TEXT("Snowman_head_float") || M->GetInstanceCount() != 1 || Is->GetBounds().Origin.Size() > 300.) continue;
				OwnHead = M;
				M->GetInstanceTransform(0, HeadRest, true);
				M->SetMobility(EComponentMobility::Movable);
				break;
			}
		}
	}

	/** The same head sits on his shoulders, wobbles, rolls through the valley, and is gone after that. */
	void DrawOwnHead(bool bSoon, float T)
	{
		FTransform Is = HeadRest;
		if (bHead) Is = FTransform(Turned * HeadRest.GetRotation(), HeadMiddle(), FVector(Size / SkiTrick::Small));
		else if (bSoon) Is.SetRotation(HeadRest.GetRotation() * FQuat(FRotator(4.f * FMath::Sin(T * 2.3f), 0, 9.f + 6.f * FMath::Sin(T * 1.7f))));
		else if (Home->Clock.bHappened) Is.SetScale3D(FVector(.001));
		if (Is.Equals(HeadIs, 1e-4)) return;
		HeadIs = Is;
		static TArray<FTransform> One;
		One.SetNum(1); One[0] = Is;
		OwnHead->BatchUpdateInstancesTransforms(0, One, true, FInstancePool::bRebuild, true);
	}

	/** The chairs hang in two rows on each lift and face the way they go. Down one row and back up the other makes a ring, and every chair goes on to where the next one hung. */
	void FindChairs()
	{
		for (TActorIterator<AArtInstances> It(Home->GetWorld()); It && !Chairs; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* M : All) if (M->GetStaticMesh() && M->GetStaticMesh()->GetName() == TEXT("Chair_float")) { Chairs = M; break; }
		}
		if (!Chairs) return;
		TArray<TArray<int32>> Rows;
		ChairSpots.SetNum(Chairs->GetInstanceCount());
		for (int32 i = 0; i < ChairSpots.Num(); ++i)
		{
			if (!Chairs->GetInstanceTransform(i, ChairSpots[i], true)) { ChairSpots.Reset(); return; }
			TArray<int32>* Row = Rows.FindByPredicate([&](const TArray<int32>& R) { return (ChairSpots[R[0]].GetRotation().GetForwardVector() | ChairSpots[i].GetRotation().GetForwardVector()) > .99; });
			(Row ? *Row : Rows.AddDefaulted_GetRef()).Add(i);
		}
		NextChair.Init(INDEX_NONE, ChairSpots.Num());
		for (TArray<int32>& R : Rows)
		{
			const FVector Ahead = ChairSpots[R[0]].GetRotation().GetForwardVector();
			R.Sort([&](int32 A, int32 B) { return (ChairSpots[A].GetLocation() | Ahead) < (ChairSpots[B].GetLocation() | Ahead); });
			for (int32 i = 1; i < R.Num(); ++i) NextChair[R[i - 1]] = R[i];
		}
		for (const TArray<int32>& R : Rows)
		{
			// On to the row that comes back. Without one they start again at the front.
			const FVector Ahead = ChairSpots[R[0]].GetRotation().GetForwardVector();
			const TArray<int32>* Back = Rows.FindByPredicate([&](const TArray<int32>& B) { return (ChairSpots[B[0]].GetRotation().GetForwardVector() | Ahead) < -.99; });
			NextChair[R.Last()] = Back ? (*Back)[0] : R[0];
		}
		Chairs->SetMobility(EComponentMobility::Movable);
		// Shadows of moving things cost the most on the graphics card, and nobody misses these.
		Chairs->SetCastShadow(false);
	}

	/** By this share of the way to the next chair. */
	void MoveChairs(float By)
	{
		if (!IsValid(Chairs)) return;
		ChairShare += By;
		// Whoever has arrived counts as the next chair from here on, so nothing jumps.
		for (; ChairShare >= 1.f; ChairShare -= 1.f) for (int32& At : ChairAt()) At = NextChair[At];
		Hang.Reset(ChairSpots.Num());
		for (const int32 At : ChairAt())
		{
			const FTransform &A = ChairSpots[At], &B = ChairSpots[NextChair[At]];
			// Always turns the same way round at the ends.
			const float Yaw = FRotator::ClampAxis(B.Rotator().Yaw - A.Rotator().Yaw + 1.) - 1.;
			Hang.Emplace(FQuat(FVector::UpVector, FMath::DegreesToRadians(Yaw * ChairShare)) * A.GetRotation(), FMath::Lerp(A.GetLocation(), B.GetLocation(), ChairShare), A.GetScale3D());
		}
		Chairs->BatchUpdateInstancesTransforms(0, Hang, true, FInstancePool::bRebuild, true);
	}

	/** Which chair's place each one left last. */
	TArray<int32>& ChairAt()
	{
		if (ChairNow.IsEmpty()) for (int32 i = 0; i < ChairSpots.Num(); ++i) ChairNow.Add(i);
		return ChairNow;
	}

	bool IsReady(const FSlope& S) const { return S.Front < 0.f && WaveNow >= S.ReadyIn; }
	/** Somewhere on this slope, up to this share of the way down. */
	bool IsOn(const FSlope& S, const FVector2f& P, float Share) const
	{
		const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), D = P - S.At;
		const float U = D | Downhill;
		return U > -200.f && U < FVector2f::Distance(S.At, S.To) * Share && FMath::Abs(D | FVector2f(-Downhill.Y, Downhill.X)) < S.Half;
	}

	void Landed(float Air)
	{
		const ABuggyPawn* C = Buggy();
		if (!C || Round().IsOver() || Air < SkiTrick::AirTime) return;
		for (FSlope& S : Slopes) if (IsReady(S) && IsOn(S, FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y), SkiTrick::Loaded)) Start(S, true);
	}

	void Start(FSlope& S, bool bLanded = false)
	{
		if (S.Front >= 0.f) return;
		S.Front = 0.f; S.Hit.Reset();
		S.bEarns = bLanded && WaveNow >= S.EarnIn;
		S.ReadyIn = WaveNow + FMath::RoundToInt(SkiTrick::Refill.Get());
		S.EarnIn = S.ReadyIn; // an early F1 refill cannot bring the hat forward
		Round().Noise("BigBang", OnGround(S.At), 1.2f, .55f);
		if (ABuggyPawn* C = Buggy()) C->Shake(.45f);
	}

	/** One step of an avalanche. It rolls from the crack to the foot, where the fence stands. */
	void Slip(FSlope& S, float Dt, const FVector2f& CarAt, FVector2f& Takes)
	{
		using namespace SkiTrick;
		const FVector2f Downhill = (S.To - S.At).GetSafeNormal(), Side(-Downhill.Y, Downhill.X);
		const float Long = FVector2f::Distance(S.At, S.To), Half = S.Half * Wide / 100.f, Was = S.Front;
		S.Front += SnowSpeed * 100.f * Dt;
		const float To = FMath::Min(S.Front, Long);
		// Everybody between where it was and where it is now.
		for (FSurfer* X : Crowd().Gather(S.At + Downhill * (Was + To) * .5f, FMath::Sqrt(FMath::Square(Half) + FMath::Square((To - Was) * .5f + 500.f))))
		{
			const FVector2f D = X->Flat() - S.At;
			const float U = D | Downhill;
			if (U < Was - 500.f || U > To + 100.f || FMath::Abs(D | Side) > Half || S.Hit.Contains(X->Id)) continue;
			S.Hit.Add(X->Id);
			if (X->Info->bBoss) { Crowd().Push(*X, 3.f, FVector2f::ZeroVector, INDEX_NONE, true); continue; }
			if (Crowd().InAir(*X) || X->Mood == ESurferMood::Held) continue;
			Crowd().Hurt(*X, X->MaxHealth * Hurts / 100.f, { INDEX_NONE, "Avalanche" });
			if (X->bDead) continue;
			Crowd().Stop(*X, Buried, false, INDEX_NONE, true);
			X->StopClip = ESurferClip::Idle;
			Under.Add(X->Id, Now() + Buried);
			if (S.bEarns && CanEarn() && Buried > 0.f) FTankHats::Add("SnowBuried");
		}
		// You can surf on it: it takes the car along.
		const FVector2f D = CarAt - S.At;
		if (const float U = D | Downhill; Surf.On() && U > S.Front - 1500.f && U < S.Front + 400.f && U < Long && FMath::Abs(D | Side) < Half) Takes = Downhill * (SnowSpeed * 80.f);
		if (FMath::FRand() < Dt * 30.f) Round().Fx()->Puff(OnGround(S.At + Downhill * To + Side * Dice.FRandRange(-Half, Half), 300.f), 420.f, Snow, 1.1f, .5f, .05f, FVector(Downhill.X, Downhill.Y, .5) * 700.);
		if (S.Front < Long) return;
		S.Front = -1.f; S.Hit.Reset();
		for (int32 i = 0; i < 12; ++i) Round().Fx()->Puff(OnGround(S.To + Side * FMath::Lerp(-Half, Half, i / 11.f), 200.f), 520.f, Snow, 1.6f, .6f, .05f, FVector(Downhill.X, Downhill.Y, .8) * 350.);
	}

	FVector HeadMiddle() const { return OnGround(Head, Size * 50.f + Fall * 100.f); }

	void Burst()
	{
		using namespace SkiTrick;
		bHead = false;
		const FVector M = HeadMiddle();
		Round().Noise("BigBang", M, 1.5f, .8f);
		Round().Fx()->Burst(M, 120, 3.f, Snow, Shade, .1f);
		for (FSurfer& S : Crowd().Surfers)
		{
			const FVector* On = Stuck.Find(S.Id);
			if (!On || S.bDead || S.Mood != ESurferMood::Held) continue;
			FVector Out = Turned.RotateVector(*On) * 1300.;
			Out.Z = 900. + FMath::Abs(Out.Z) * .4;
			S.Pos.Z = FMath::Max(S.Pos.Z, (double)High(S.Flat()) + 100.);
			Crowd().LetGo(S, Out);
			Crowd().Hurt(S, S.MaxHealth * HeadHurts / 100.f, { INDEX_NONE, "Snowman" });
		}
		Stuck.Reset();
		const int32 Won = Home->Plan ? FMath::Min(Most / 15, Home->Plan->Chests) : 0;
		if (Won > 0) Chests(Head, Won, 1400.f);
	}

	TArray<FSlope> Slopes;
	/** Who is buried until when, and who sticks where to the head. */
	TMap<int32, double> Under;
	TMap<int32, FVector> Stuck;
	/** What the shark rider shows of herself and the snow, until the next picture. */
	struct FUnderBoss { FName Piece; FTransform At; FName Clip; float Time; int32 Id; };
	TArray<FUnderBoss> UnderBoss;
	TMap<TPair<int32, FName>, FPropMemo> BossWas;
	TArray<FVector2f> Groove;
	/** The same places, as they lie on the snow. */
	TArray<FTransform> Trail;
	int32 WaveNow = 1, Rams = 0, Most = 0;
	FVector2f Ride = FVector2f::ZeroVector, Head = FVector2f::ZeroVector, HeadVel = FVector2f::ZeroVector, Middle = FVector2f::ZeroVector;
	FQuat Turned = FQuat::Identity;
	float Radius = 13600.f, Size = SkiTrick::Small, Fall = 0.f, Gone = 0.f, Loose = 0.f, RamRest = 0.f;
	bool bHead = false;
	UStaticMeshComponent* Ball = nullptr;

	/** The snowman's own head, part of the level, and where it sits. */
	UInstancedStaticMeshComponent* OwnHead = nullptr;
	FTransform HeadRest, HeadIs;

	/** Fences, flags and signs that fly away when the car hits them. */
	FFlyAways LooseThings;

	/** The lifts' chairs, part of the level. Where each one hangs in it, which place comes after that, and how far they are on the way there. */
	UInstancedStaticMeshComponent* Chairs = nullptr;
	TArray<FTransform> ChairSpots;
	TArray<int32> NextChair, ChairNow;
	float ChairShare = 0.f;
	/** Where each chair hangs right now. */
	TArray<FTransform> Hang;

	/** Chairs that the car has emptied, and for how many seconds. Their riders on the way down. */
	TMap<int32, float> Emptied;
	TSet<int32> Refilled;
	struct FFaller { FName Piece; FVector At, Vel; float Yaw = 0.f, Spin = 0.f, Lies = 0.f; TSharedPtr<FPropMemo> Was; };
	TArray<FFaller> Fallen;
	TArray<FPropMemo> RiderWas;
	int32 Knocked = 0;

	/** The class: the teacher first, then the pupils. On is the slope, Gone how far down the teacher is, in cm. */
	struct FSchool { int32 On = INDEX_NONE; float Gone = 0.f, Rest = 12.f, Scream = 0.f; TArray<FTossed> Who; };
	FSchool School;

	struct FAnimal { FName Piece; FVector2f At = FVector2f::ZeroVector; float Yaw = 0.f, Clock = 0.f, Ring = 0.f, Up = 0.f; bool bFree = true; FTossed Hit; };
	TArray<FAnimal> Animals;
	float AnimalsAsk = 0.f;
	// The map's Dice also place reward chests. Decorative hits and voices must never advance them.
	FRandomStream Scenery{26};
};

static FMapTrickMaker SkiMaker(TEXT("Ski"), [] { return TUniquePtr<FMapTrick>(new FSkiTrick); });

static FTunePageMaker SkiPage(TEXT("Ski"), 6, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	AMapTricks::EventLines(P, Panel, TEXT("Ski"));
	P.Action(TEXT("Start the nearest avalanche"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.StartNearest(); }));
	P.Action(TEXT("Start all six avalanches"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.StartAll(); }));
	P.Action(TEXT("Fill all slopes with snow now"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.RefillAll(); }),
		[Me] { const FMapTrick* T = AMapTricks::On(Me); return T ? static_cast<const FSkiTrick*>(T)->Text() : FString(TEXT("-")); });
	P.Action(TEXT("Send the ski school down the nearest slope"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.SendSchool(); }),
		[Me] { const FMapTrick* T = AMapTricks::On(Me); return T ? static_cast<const FSkiTrick*>(T)->SchoolText() : FString(TEXT("-")); });
	P.Action(TEXT("Put surfers back into the chairlifts"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.FillChairs(); }),
		[Me] { const FMapTrick* T = AMapTricks::On(Me); return T ? static_cast<const FSkiTrick*>(T)->RiderText() : FString(TEXT("-")); });
	FMapTables::Lines(P, "Ski", { TEXT("SnowWidth"), TEXT("SnowHurts"), TEXT("BuriedSeconds"), TEXT("RefillWaves"), TEXT("AirTime"), TEXT("SnowSpeed"), TEXT("SurfTheSnow"), TEXT("SledSpeed"), TEXT("SledOnSlopes"), TEXT("RinkSlippery"),
		TEXT("HeadSize"), TEXT("HeadSpeed"), TEXT("HeadHolds"), TEXT("HeadLaps"), TEXT("HeadRams"), TEXT("HeadHurts"),
		TEXT("LiftSpeed"), TEXT("LiftRiders"), TEXT("LiftBack"), TEXT("SchoolPupils"), TEXT("SchoolSpeed"), TEXT("SchoolRest"), TEXT("SkiAnimals") });
	FFlyAways::Lines(P);
	P.Action(TEXT("Stand them all up again"), AMapTricks::Do<FSkiTrick>(Me, [](FSkiTrick& T) { T.StandAll(); }),
		[Me] { const FMapTrick* T = AMapTricks::On(Me); return T ? static_cast<const FSkiTrick*>(T)->LooseText() : FString(TEXT("-")); });
	AMapTricks::WaveLines(P, TEXT("Ski"));
}, [](UWorld* W) { return AMapTricks::IsOn(W, TEXT("Ski")); });
