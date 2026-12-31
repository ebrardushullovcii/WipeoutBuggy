// F3 saves a playable race separately from the single waiting defense.
#include "RaceMoment.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "BuggyTuning.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "DrainFlood.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "GameData.h"
#include "Kismet/GameplayStatics.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RacePlane.h"
#include "RaceRival.h"
#include "TunePanel.h"

namespace RaceReport
{
	using FList = TArray<TSharedPtr<FJsonValue>>;
	static TSharedPtr<FJsonObject> Pending;

	static FName Name(const FJsonObject& O, const TCHAR* Key)
	{
		FString S;
		return O.TryGetStringField(Key, S) && !S.IsEmpty() && S.Len() < NAME_SIZE ? FName(*S) : NAME_None;
	}

	static TSharedPtr<FJsonObject> Object(const FJsonObject& O, const TCHAR* Key)
	{
		const TSharedPtr<FJsonObject>* Part = nullptr;
		return O.TryGetObjectField(Key, Part) && Part ? *Part : nullptr;
	}

	static const FList* List(const FJsonObject& O, const TCHAR* Key)
	{
		const FList* Parts = nullptr;
		return O.TryGetArrayField(Key, Parts) ? Parts : nullptr;
	}

	static TSharedPtr<FJsonObject> Row(const FList* Parts, int32 i)
	{
		const TSharedPtr<FJsonObject>* Part = nullptr;
		return Parts && Parts->IsValidIndex(i) && (*Parts)[i] && (*Parts)[i]->TryGetObject(Part) && Part ? *Part : nullptr;
	}

	// One description in both directions. Files can come from other players. Check indices
	// against the actual level before they can reach AI, physics or an item lookup.
	struct FFields
	{
		FJsonObject& O;
		bool bRead;
		void Num(const TCHAR* Key, float& V, float Low = -1000000.f, float High = 1000000.f) const
		{
			if (!bRead) { O.SetNumberField(Key, V); return; }
			double X;
			if (O.TryGetNumberField(Key, X) && FMath::IsFinite(X)) V = (float)FMath::Clamp(X, double(Low), double(High));
		}
		void Int(const TCHAR* Key, int32& V, int32 Low = 0, int32 High = 1000000) const
		{
			if (!bRead) { O.SetNumberField(Key, V); return; }
			double X;
			if (O.TryGetNumberField(Key, X) && FMath::IsFinite(X)) V = (int32)FMath::RoundToInt64(FMath::Clamp(X, double(Low), double(High)));
		}
		template<typename T> void Kind(const TCHAR* Key, T& V, int32 High) const
		{
			int32 I = int32(V);
			Int(Key, I, 0, High);
			if (bRead) V = T(I);
		}
		void Flag(const TCHAR* Key, bool& V) const
		{
			if (bRead) O.TryGetBoolField(Key, V); else O.SetBoolField(Key, V);
		}
		void Text(const TCHAR* Key, FString& V) const
		{
			if (!bRead) { O.SetStringField(Key, V); return; }
			FString S;
			if (O.TryGetStringField(Key, S)) V = S.Left(120);
		}
		void Vec(const TCHAR* Key, FVector& V, double Limit = 1e7) const
		{
			if (!bRead)
			{
				const auto A = MakeShared<FJsonObject>();
				A->SetNumberField(TEXT("x"), V.X); A->SetNumberField(TEXT("y"), V.Y); A->SetNumberField(TEXT("z"), V.Z);
				O.SetObjectField(Key, A);
				return;
			}
			const auto A = Object(O, Key);
			double X, Y, Z;
			if (A && A->TryGetNumberField(TEXT("x"), X) && A->TryGetNumberField(TEXT("y"), Y) && A->TryGetNumberField(TEXT("z"), Z)
				&& FMath::Abs(X) <= Limit && FMath::Abs(Y) <= Limit && FMath::Abs(Z) <= Limit) V = FVector(X, Y, Z);
		}
		void Pose(const TCHAR* Key, FTransform& T) const
		{
			FVector P = T.GetLocation();
			const FRotator R = T.Rotator();
			FVector Angles(R.Pitch, R.Yaw, R.Roll);
			Vec(Key, P);
			Vec(*(FString(Key) + TEXT("Rotation")), Angles, 360.);
			if (bRead) T = FTransform(FRotator(Angles.X, Angles.Y, Angles.Z).Quaternion(), P, T.GetScale3D());
		}
		void Seed(const TCHAR* Key, FRandomStream& Stream) const
		{
			int32 S = Stream.GetCurrentSeed();
			Int(Key, S, MIN_int32, MAX_int32);
			if (bRead) Stream.Initialize(S);
		}
		void Ids(const TCHAR* Key, TSet<int32>& Set, int32 Count) const
		{
			for (int32 i = 0; i < Count; ++i)
			{
				bool bHas = Set.Contains(i);
				Flag(*FString::Printf(TEXT("%s%d"), Key, i), bHas);
				if (bRead && bHas) Set.Add(i);
			}
		}
		template<typename F> void Rows(const TCHAR* Key, int32 Count, F Visit) const
		{
			FList Out;
			const FList* In = bRead ? List(O, Key) : nullptr;
			for (int32 i = 0; i < Count; ++i)
			{
				if (bRead)
				{
					if (const auto V = Row(In, i)) Visit(FFields{ *V, true }, i);
				}
				else
				{
					const auto V = MakeShared<FJsonObject>();
					Visit(FFields{ *V, false }, i);
					Out.Add(MakeShared<FJsonValueObject>(V));
				}
			}
			if (!bRead) O.SetArrayField(Key, Out);
		}
	};

	static void Brain(const FFields& F, FRaceBrain& B, int32 Last)
	{
		F.Seed(TEXT("brainSeed"), B.Dice);
		F.Num(TEXT("lane"), B.Lane); F.Num(TEXT("brainTime"), B.Clock);
		F.Int(TEXT("cutAsked"), B.CutAsked, -1); F.Int(TEXT("lipAsked"), B.LipAsked, -1);
		F.Int(TEXT("bridgeAsked"), B.BridgeAsked, -1); F.Int(TEXT("rowAsked"), B.RowAsked, -1);
		F.Flag(TEXT("takeCut"), B.bTakeCut); F.Flag(TEXT("wantCut"), B.bWantCut);
		F.Flag(TEXT("wantBridge"), B.bWantBridge); F.Flag(TEXT("wantBox"), B.bWantBox);
		F.Num(TEXT("flip"), B.Flip); F.Num(TEXT("driftSide"), B.DriftSide);
		F.Num(TEXT("driftRoll"), B.DriftRoll); F.Num(TEXT("driftRest"), B.DriftRest);
		F.Int(TEXT("target"), B.Target, -1, Last); F.Num(TEXT("anger"), B.Anger); F.Num(TEXT("fightRest"), B.FightRest);
		F.Kind(TEXT("slip"), B.Slip, 3); F.Num(TEXT("slipTime"), B.SlipTime); F.Num(TEXT("slipSide"), B.SlipSide);
		F.Num(TEXT("itemWait"), B.ItemWait); F.Flag(TEXT("boosting"), B.bBoosting);
		F.Num(TEXT("blocked"), B.BlockTime); F.Vec(TEXT("blockFrom"), B.BlockFrom);
		F.Num(TEXT("reverse"), B.BackTime); F.Num(TEXT("backSteer"), B.BackSteer); F.Num(TEXT("backRest"), B.BackRest);
		F.Num(TEXT("backStall"), B.BackStall); F.Int(TEXT("tries"), B.BackTries);
		FRaceAttack& H = B.Hunt;
		F.Kind(TEXT("attack"), H.Move, 5); F.Num(TEXT("age"), H.Age); F.Num(TEXT("warn"), H.Warn);
		F.Num(TEXT("most"), H.Most); F.Num(TEXT("late"), H.Late); F.Num(TEXT("side"), H.Side);
		F.Num(TEXT("attackLane"), H.Lane); F.Num(TEXT("attackSpeed"), H.Speed);
		F.Flag(TEXT("attackBoost"), H.bBoost); F.Flag(TEXT("attackBrake"), H.bBrake);
		F.Num(TEXT("rest"), H.Rest); F.Num(TEXT("grudge"), H.Grudge);
	}

	static void Racer(const FFields& F, FRacer& X, int32 Last, int32 LastCut)
	{
		if (!F.bRead) F.O.SetStringField(TEXT("name"), X.bPlayer ? FString(TEXT("Player")) : X.Row.Name.ToString());
		F.Int(TEXT("place"), X.Place, 1, Last + 1);
		F.Num(TEXT("health"), X.Health); F.Num(TEXT("maxHealth"), X.MostHealth, .01f, 100000.f);
		F.Num(TEXT("s"), X.Spot.S); F.Num(TEXT("u"), X.Spot.U); F.Num(TEXT("above"), X.Spot.Above);
		F.Num(TEXT("half"), X.Spot.Half, .01f); F.Int(TEXT("cut"), X.Spot.Cut, -1, LastCut);
		F.Num(TEXT("cutS"), X.Spot.CutS); F.Vec(TEXT("dir"), X.Spot.Dir, 2); F.Vec(TEXT("right"), X.Spot.Right, 2);
		F.Kind(TEXT("item"), X.Item, 4); F.Num(TEXT("itemAge"), X.ItemAge);
		F.Num(TEXT("mercy"), X.Mercy); F.Num(TEXT("down"), X.Down); F.Num(TEXT("fall"), X.Fall);
		F.Num(TEXT("ghost"), X.Ghost); F.Num(TEXT("stuck"), X.Stuck); F.Num(TEXT("away"), X.Away);
		F.Num(TEXT("backS"), X.BackS); F.Num(TEXT("backU"), X.BackU); F.Int(TEXT("backCut"), X.BackCut, -1, LastCut);
		F.Num(TEXT("backSpeed"), X.BackSpeed, 0, 50);
		F.Int(TEXT("offCut"), X.OffCut, -1, LastCut); F.Num(TEXT("offS"), X.OffCutS); F.Num(TEXT("offUntil"), X.OffUntil);
		F.Int(TEXT("hitBy"), X.HitBy, -1, Last); F.Num(TEXT("hitAge"), X.HitAge); F.Num(TEXT("shaken"), X.Shaken);
		F.Flag(TEXT("finished"), X.bFinished); F.Num(TEXT("time"), X.Time);
		F.Num(TEXT("mark"), X.Mark); F.Num(TEXT("markAge"), X.MarkAge); F.Vec(TEXT("roam"), X.Roam); F.Num(TEXT("roamAge"), X.RoamAge);
		F.Num(TEXT("top"), X.Top, 0, 300); F.Num(TEXT("boostTop"), X.BoostTop, 0, 300);
		F.Num(TEXT("want"), X.Want); F.Num(TEXT("keeps"), X.Keeps, .01f, 10); F.Int(TEXT("wasCut"), X.WasCut, -1, LastCut);
		F.Int(TEXT("falls"), X.Falls); F.Int(TEXT("hits"), X.Hits); F.Int(TEXT("taken"), X.HitsTaken);
		F.Int(TEXT("wipeouts"), X.Wipeouts); F.Int(TEXT("rammed"), X.Rammed); F.Int(TEXT("cuts"), X.Cuts);
		F.Int(TEXT("overtakes"), X.Overtakes); F.Int(TEXT("stuckCount"), X.StuckCount);
		Brain(F, X.Brain, Last);
	}

	static void Motion(const FFields& F, FBuggyState& S)
	{
		F.Vec(TEXT("velocity"), S.Velocity, 100000.);
		F.Vec(TEXT("spin"), S.AngularVelocity, 100.);
		F.Num(TEXT("boost"), S.Boost, 0, 1); F.Num(TEXT("forward"), S.ForwardSpeed, -100000, 100000);
		F.Num(TEXT("steer"), S.SteerAngle); F.Num(TEXT("slipAngle"), S.SlipAngle);
		F.Num(TEXT("airTime"), S.AirTime); F.Num(TEXT("flips"), S.AirFlips); F.Num(TEXT("spins"), S.AirSpins);
		F.Num(TEXT("high"), S.HighUp); F.Int(TEXT("grounded"), S.GroundedWheels, 0, 4);
		F.Kind(TEXT("ground"), S.Ground, 6); F.Vec(TEXT("normal"), S.GroundNormal, 2);
		F.Num(TEXT("groundPace"), S.GroundPace, 0, 10); F.Num(TEXT("depth"), S.WaterDepth);
		F.Rows(TEXT("wheels"), 4, [&](const FFields& Wheel, int32 i)
		{
			auto& W = S.Wheels[i];
			Wheel.Num(TEXT("lift"), W.Lift); Wheel.Num(TEXT("spin"), W.SpinSpeed);
			Wheel.Num(TEXT("load"), W.Load); Wheel.Flag(TEXT("touching"), W.bGrounded);
			Wheel.Vec(TEXT("contact"), W.Contact); Wheel.Vec(TEXT("normal"), W.Normal, 2); Wheel.Kind(TEXT("ground"), W.Ground, 6);
		});
		F.Flag(TEXT("boostOn"), S.bBoosting); F.Flag(TEXT("drifting"), S.bDrifting); F.Flag(TEXT("spinning"), S.bSpinning);
	}
}

void FBuggyMoment::Suspension(FBuggySim& Sim, FJsonObject& Data, bool bRead)
{
	const RaceReport::FFields F{ Data, bRead };
	for (int32 w = 0; w < 4; ++w) F.Num(*FString::Printf(TEXT("lift%d"), w), Sim.PrevLift[w]);
	F.Num(TEXT("grace"), Sim.LandGrace); F.Num(TEXT("sinceLanding"), Sim.SinceLanding, 0, 100); F.Num(TEXT("climbSpeed"), Sim.ClimbSpeed);
	// A held button is not a fresh tap when a flip resumes. Older driving models have no tap-to-dive state.
	[&F](auto& Vehicle)
	{
		if constexpr (requires { Vehicle.FlipBoost.bHeld; Vehicle.FlipBoost.bDive; })
		{
			F.Flag(TEXT("flipBoostHeld"), Vehicle.FlipBoost.bHeld);
			F.Flag(TEXT("flipBoostDive"), Vehicle.FlipBoost.bDive);
		}
	}(Sim);
	F.Num(TEXT("groundEta"), Sim.GroundEta); F.Num(TEXT("height"), Sim.HighUp);
	F.Vec(TEXT("etaNormal"), Sim.EtaNormal, 2); F.Int(TEXT("etaCountdown"), Sim.EtaCountdown, -1, 100);
	F.Flag(TEXT("airborne"), Sim.bAirborne); F.Flag(TEXT("trickHeld"), Sim.bTrickHeld);
	F.Flag(TEXT("hurry"), Sim.bHurry); F.Flag(TEXT("scraped"), Sim.bScraped); F.Flag(TEXT("bailed"), Sim.bBailed);
	F.Num(TEXT("driftDirection"), Sim.DriftSide); F.Num(TEXT("driftExit"), Sim.DriftExit);
	F.Num(TEXT("spinTime"), Sim.SpinTime); F.Num(TEXT("spinLength"), Sim.SpinLength, .001f);
	F.Num(TEXT("spinTurn"), Sim.SpinTurn); F.Num(TEXT("otherWay"), Sim.OtherWay);
	F.Num(TEXT("lean"), Sim.DriftLean); F.Vec(TEXT("wall"), Sim.WallNormal, 2);
	F.Num(TEXT("wallTime"), Sim.WallTime); F.Num(TEXT("wallSide"), Sim.WallSide);
	F.Num(TEXT("through"), Sim.Through, 0, 10);
}

void FBuggyMoment::Drive(ABuggyPawn& Car, FJsonObject& Data, bool bRead, bool bWrecked)
{
	const RaceReport::FFields F{ Data, bRead };
	FVector At = Car.GetActorLocation();
	FQuat Turn = Car.GetActorQuat();
	F.Vec(TEXT("position"), At, 1e6);
	// A flip can be vertical. Keep the quaternion directly so reading a pitch at 90 degrees never picks a new roll.
	FVector Axis(Turn.X, Turn.Y, Turn.Z);
	F.Vec(TEXT("axis"), Axis, 1.);
	if (bRead)
	{
		double W;
		if (Data.TryGetNumberField(TEXT("w"), W) && FMath::Abs(W) <= 1.)
		{
			const FQuat Saved(Axis.X, Axis.Y, Axis.Z, W);
			if (FMath::Abs(Saved.SizeSquared() - 1.) < 1e-6) Turn = Saved;
		}
	}
	else Data.SetNumberField(TEXT("w"), Turn.W);
	FBuggyState S;
	if (!bRead)
	{
		S = Car.GetState();
		FScopeLock Lock(&Car.Guard);
		S.Boost = Car.Sim.State.Boost;
	}
	RaceReport::Motion(F, S);
	// The body can already have been tossed since the pawn last published its velocity.
	// Gameplay still sees that last sample until the next physics tick.
	FVector Velocity = bRead ? S.Velocity : Car.Hull->GetPhysicsLinearVelocity();
	FVector Spin = bRead ? S.AngularVelocity : Car.Hull->GetPhysicsAngularVelocityInRadians();
	F.Vec(TEXT("bodyVelocity"), Velocity, 100000.);
	F.Vec(TEXT("bodySpin"), Spin, 100.);
	F.Flag(TEXT("driven"), Car.bHasDriven);
	if (bRead)
	{
		Car.SetActorLocationAndRotation(At, Turn, false, nullptr, ETeleportType::ResetPhysics);
		Car.Hull->SetPhysicsLinearVelocity(Velocity);
		Car.Hull->SetPhysicsAngularVelocityInRadians(Spin);
		Car.bCutCamera = true;
		Car.CamDir = Turn.GetForwardVector().GetSafeNormal2D();
		Car.bWrecked = bWrecked; // SetWrecked also adds a second upward impulse.
	}
	FScopeLock Lock(&Car.Guard);
	FBuggySim& Sim = Car.Sim;
	if (bRead)
	{
		Sim.ResetMotion(S.Velocity, S.ForwardSpeed);
		Car.State = Sim.State = S;
	}
	Suspension(Sim, Data, bRead);
	F.Vec(TEXT("takeoff"), Sim.Takeoff);
	F.Flag(TEXT("fanFlight"), Sim.bFly); F.Num(TEXT("fanHeight"), Sim.FlyZ);
	F.Num(TEXT("guide"), Sim.Guide, -100.f, 100.f);
	F.Num(TEXT("calmTime"), Sim.CalmTime, 0.f, 60.f); F.Num(TEXT("landingCalm"), Sim.LandingCalm, 0.f, 2.f);
	F.Num(TEXT("rumble"), Sim.RumblePhase); F.Num(TEXT("gravity"), Sim.AirGravity, 0.f, 10.f);
	F.Num(TEXT("scale"), Sim.SpeedScale, 0.f, 10.f); F.Num(TEXT("speedFloor"), Sim.SpeedFloor, 0.f, 100000.f);
}

void FRaceMoment::State(ARaceDirector& D, FJsonObject& Data, bool bRead)
{
	using namespace RaceReport;
	const FFields Root{ Data, bRead };
	const int32 Count = D.Racers.Num(), LastCut = D.Track->Cuts.Num() - 1;
	Root.Kind(TEXT("phase"), D.Phase, 2);
	Root.Num(TEXT("clock"), D.Clock, -60, 86400);
	Root.Num(TEXT("firstFinish"), D.FirstFinish); Root.Num(TEXT("gas"), D.GasAge);
	Root.Num(TEXT("doneAge"), D.DoneAge); Root.Num(TEXT("wrongWay"), D.WrongWay); Root.Num(TEXT("wipe"), D.Wipe);
	Root.Num(TEXT("beat"), D.BeatLeft, 0, .05f); Root.Flag(TEXT("started"), D.bBeatStarted);
	Root.Num(TEXT("bounce"), D.BounceClock);
	Root.Int(TEXT("score"), D.Score); Root.Int(TEXT("styleHits"), D.StyleHits);
	Root.Num(TEXT("scoreAge"), D.ScoreAge); Root.Num(TEXT("hurtAge"), D.HurtAge);
	Root.Num(TEXT("placeAge"), D.PlaceAge); Root.Num(TEXT("usedAge"), D.UsedAge);
	Root.Flag(TEXT("firstHitTaken"), D.bFirstHitTaken); Root.Flag(TEXT("missed"), D.bMissed);
	Root.Flag(TEXT("flying"), D.bFlying); Root.Seed(TEXT("seed"), D.Dice);
	Root.Text(TEXT("call"), D.Call); Root.Text(TEXT("sub"), D.CallSub);
	Root.Text(TEXT("longCall"), D.LongCall); Root.Num(TEXT("callAge"), D.CallAge);
	Root.Num(TEXT("huntTop"), D.Hunt.CarTop, .01f, 300); Root.Num(TEXT("normal"), D.Hunt.Normal);
	// The player opening a report may have a different win history. A fresh restart consults their own profile again.
	Root.Flag(TEXT("wonCourse"), D.Hunt.bWonCourse);
	Root.Num(TEXT("pace"), D.Hunt.Pace); Root.Num(TEXT("garageTop"), D.Hunt.GarageTop, .01f, 300); Root.Num(TEXT("upgrades"), D.Hunt.Upgrades, 0, 1);
	Root.Num(TEXT("owed"), D.Hunt.Owed); Root.Num(TEXT("forgiven"), D.Hunt.Forgiven); Root.Num(TEXT("clean"), D.Hunt.Clean);
	Root.Num(TEXT("break"), D.Hunt.Break); Root.Num(TEXT("nextAttack"), D.Hunt.Next);
	Root.Int(TEXT("seenHits"), D.Hunt.SeenHits); Root.Int(TEXT("seenFalls"), D.Hunt.SeenFalls);
	Root.Int(TEXT("seenWipeouts"), D.Hunt.SeenWipeouts);

	for (int32 i = 0; i < Count; ++i) for (int32 j = i + 1; j < Count; ++j)
	{
		const uint32 Pair = i * 16 + j;
		float At = D.Bumped.Contains(Pair) ? D.Bumped.FindRef(Pair) : -100.f;
		Root.Num(*FString::Printf(TEXT("bump%d"), Pair), At);
		if (bRead && At >= 0.f && At <= D.Clock) D.Bumped.Add(Pair, At);
	}
	Root.Rows(TEXT("racers"), Count, [&](const FFields& F, int32 i)
	{
		FRacer& X = D.Racers[i];
		Racer(F, X, Count - 1, LastCut);
		FTransform At = X.Actor()->GetActorTransform();
		F.Pose(TEXT("position"), At);
		FBuggyState S = X.State();
		if (!bRead)
		{
			auto* Body = X.Car ? X.Car->Hull.Get() : X.Rival->Hull.Get();
			S.Velocity = Body->GetPhysicsLinearVelocity();
			S.AngularVelocity = Body->GetPhysicsAngularVelocityInRadians();
		}
		Motion(F, S);
		const auto Suspension = [&](FBuggySim& Sim) { FBuggyMoment::Suspension(Sim, F.O, bRead); };
		if (!bRead)
		{
			if (X.Car) { FScopeLock Lock(&X.Car->Guard); Suspension(X.Car->Sim); }
			else { FScopeLock Lock(&X.Rival->Guard); Suspension(X.Rival->Sim); }
		}
		if (X.Rival)
		{
			auto& In = X.Rival->Input;
			F.Num(TEXT("throttle"), In.Throttle, -1, 1); F.Num(TEXT("steering"), In.Steer, -1, 1);
			F.Flag(TEXT("pushBoost"), In.bBoost); F.Flag(TEXT("pullBrake"), In.bDrift);
		}
		if (X.Rival && X.Down > 0.f)
		{
			if (bRead) X.Rival->Wipeout(FVector::ZeroVector, 1.f);
			F.Vec(TEXT("rider"), X.Rival->FlyPos); F.Vec(TEXT("riderVelocity"), X.Rival->FlyVel, 100000.);
			F.Vec(TEXT("riderAxis"), X.Rival->FlyAxis, 1.); F.Num(TEXT("riderSpin"), X.Rival->FlySpin);
		}
		if (!bRead) return;
		// A newer course may have removed the ramp this rival was heading for.
		if (!D.Track->Lips.IsValidIndex(X.Brain.LipAsked)) X.Brain.LipAsked = -1;
		if (!D.Track->Cuts.IsValidIndex(X.Brain.CutAsked)) { X.Brain.bTakeCut = X.Brain.bWantCut = false; X.Brain.CutAsked = -1; }
		X.Pos = At.GetLocation(); X.Vel = S.Velocity;
		// PlaceAt snaps to the ground. An airborne car needs the actual pitch, roll and vertical speed.
		X.Actor()->SetActorLocationAndRotation(X.Pos, At.GetRotation(), false, nullptr, ETeleportType::ResetPhysics);
		const auto Move = [&](auto& Vehicle)
		{
			Vehicle.bHold = D.Phase == ERacePhase::Count;
			Vehicle.Hull->SetPhysicsLinearVelocity(S.Velocity);
			Vehicle.Hull->SetPhysicsAngularVelocityInRadians(S.AngularVelocity);
			FScopeLock Lock(&Vehicle.Guard);
			Vehicle.Sim.ResetMotion(S.Velocity, S.ForwardSpeed);
			Vehicle.State = Vehicle.Sim.State = S;
			Suspension(Vehicle.Sim);
		};
		if (X.Car)
		{
			Move(*X.Car);
			X.Car->bCutCamera = true;
			X.Car->CamDir = At.GetRotation().GetForwardVector().GetSafeNormal2D();
		}
		else
		{
			Move(*X.Rival);
			X.Rival->SetSpeed(X.Top * ARaceDirector::RivalSpeed, X.BoostTop * ARaceDirector::RivalSpeed, FMath::Lerp(1.f, FRaceData::Get().Rule(TEXT("ChasePull")), X.Eager));
			X.Rival->SetGhost(X.Ghost > 0.f || X.bFinished);
			X.Rival->LatchInput();
		}
	});
	Root.Rows(TEXT("boxes"), D.Boxes.Num(), [&](const FFields& F, int32 i) { F.Num(TEXT("away"), D.Boxes[i].Away); });
	Root.Rows(TEXT("bridges"), D.Bridges.Num(), [&](const FFields& F, int32 i)
	{
		FRaceBridge& B = D.Bridges[i];
		F.Kind(TEXT("stage"), B.Stage, 3); F.Num(TEXT("time"), B.Time, 0);
		F.Int(TEXT("by"), B.By, -1, Count - 1); F.Int(TEXT("victims"), B.Victims);
		F.Flag(TEXT("escaped"), B.bEscaped); F.Ids(TEXT("hit"), B.Hit, Count);
		if (bRead && D.Plates.IsValidIndex(i)) D.Plates[i]->SetVisibility(B.Stage == FRaceBridge::EStage::Ready);
	});
	const auto* Items = List(Data, TEXT("items"));
	const int32 Many = bRead ? (Items ? FMath::Min(Items->Num(), 256) : 0) : D.Things.Num();
	Root.Rows(TEXT("items"), Many, [&](const FFields& F, int32 i)
	{
		FRaceThing& T = bRead ? D.Things.AddDefaulted_GetRef() : D.Things[i];
		F.Kind(TEXT("kind"), T.Kind, 4);
		F.Int(TEXT("owner"), T.Owner, 0, Count - 1); F.Int(TEXT("target"), T.Target, -1, Count - 1);
		F.Int(TEXT("cut"), T.Cut, -1, LastCut); F.Int(TEXT("stage"), T.Stage, 0, 1);
		F.Int(TEXT("victims"), T.Victims); F.Ids(TEXT("hit"), T.Hit, Count);
		F.Vec(TEXT("from"), T.From); F.Vec(TEXT("to"), T.To); F.Vec(TEXT("pos"), T.Pos);
		F.Num(TEXT("s"), T.S); F.Num(TEXT("u"), T.U); F.Num(TEXT("age"), T.Age, 0);
		F.Num(TEXT("life"), T.Life, .001f, 600);
		if (!bRead) return;
		if (T.Kind == ERaceItem::None || T.Owner < 0 || (T.Kind == ERaceItem::Gull && T.Target < 0)) D.Things.RemoveAt(D.Things.Num() - 1);
		else D.ShowItem(T);
	});
	if (D.Track->TrackName == "DownTheDrain")
	{
		// On a fresh level the arch and the floating props have not met this track yet.
		if (bRead) FDrainFlood::Tick(D, 0.f);
		float Finish = float(FDrainFlood::At), Turn = float(FDrainFlood::Turned);
		Root.Num(TEXT("floatingFinish"), Finish, 0.f, D.Track->Length);
		Root.Num(TEXT("drainTurn"), Turn);
		Root.Flag(TEXT("loose"), FDrainFlood::bLoose);
		if (bRead)
		{
			FDrainFlood::At = Finish; FDrainFlood::Turned = Turn;
			FDrainFlood::Tick(D, 0.f);
		}
	}
	if (D.Field.IsThere())
	{
		const int32 Cells = D.Field.Cols * D.Field.Rows;
		if (bRead)
		{
			if (const auto* Flat = List(Data, TEXT("flat")))
				for (const auto& Cell : *Flat)
				{
					double V;
					if (Cell && Cell->TryGetNumber(V) && V >= 0 && V < Cells)
					{
						const FVector2f Center = D.Field.MiddleOf(int32(V));
						D.Field.Mow(Center, Center, 1.f);
					}
				}
			D.Field.Lanes.bDirty = D.Field.bLook = true;
		}
		else
		{
			FList Flat;
			for (int32 i = 0; i < Cells; ++i) if (D.Field.Lanes.IsFlat(i)) Flat.Add(MakeShared<FJsonValueNumber>(i));
			Data.SetArrayField(TEXT("flat"), Flat);
		}
	}
	if (bRead)
	{
		if (D.Phase == ERacePhase::Done)
		{
			D.Final = D.GetOrder();
			D.ResultLines.Add({ TEXT("Practice from a report"), 0, TEXT("-") });
		}
		D.DrawItems(D.BeatLeft); D.DrawBridges(D.BeatLeft); D.MakeWarnings();
	}
}

void FRaceMoment::PlaneState(ARacePlane& Plane, FJsonObject& Data, bool bRead)
{
	using namespace RaceReport;
	const FFields F{ Data, bRead };
	auto& N = Plane.Now;
	F.Flag(TEXT("here"), Plane.bHere); F.Flag(TEXT("warned"), Plane.bWarned);
	F.Num(TEXT("door"), Plane.DoorDown, 0, 1); F.Num(TEXT("rolling"), N.Rolling, -1, 86400);
	F.Num(TEXT("window"), N.Window, 0, 90); F.Num(TEXT("extra"), N.Extra, 0, 30);
	F.Num(TEXT("away"), N.Away, -1, 86400); F.Num(TEXT("tail"), N.Tail);
	F.Num(TEXT("speed"), N.Speed); F.Num(TEXT("high"), N.High); F.Num(TEXT("climb"), N.Climb);
	if (!Plane.Race) return;
	const int32 Count = Plane.Race->GetRacers().Num();
	F.Ids(TEXT("hurry"), Plane.Hurries, Count);
	const auto* Seats = List(Data, TEXT("seats"));
	const int32 Many = bRead ? (Seats ? FMath::Min(Seats->Num(), Count) : 0) : Plane.Taken.Num();
	F.Rows(TEXT("seats"), Many, [&](const FFields& Seat, int32 i)
	{
		auto& S = bRead ? Plane.Taken.AddDefaulted_GetRef() : Plane.Taken[i];
		Seat.Int(TEXT("id"), S.Id, 0, Count - 1);
		if (bRead && S.Id < 0) { Plane.Taken.RemoveAt(Plane.Taken.Num() - 1); return; }
		Seat.Int(TEXT("number"), S.Number, 0, Count - 1);
		Seat.Num(TEXT("age"), S.Age); Seat.Num(TEXT("still"), S.Still); Seat.Num(TEXT("lost"), S.Lost);
		Seat.Num(TEXT("glide"), S.Glide, -1, 2); Seat.Flag(TEXT("fixed"), S.bFixed);
		if (S.Glide >= 0.f) Seat.Pose(TEXT("from"), S.From);
		if (S.bFixed || S.Glide >= 0.f) Seat.Pose(TEXT("place"), S.Place);
	});
}

void FRaceMoment::RestorePlane(ARacePlane& Plane)
{
	if (!Plane.Race || !Plane.Race->KeptPlane) return;
	PlaneState(Plane, *Plane.Race->KeptPlane, true);
	Plane.Race->KeptPlane.Reset();
	if (Plane.Now.IsShut()) Plane.Solid(false);
}

TSharedPtr<FJsonObject> FRaceMoment::Take(ARaceDirector& D, const FString& What)
{
	if (!D.Track || !D.GetPlayer() || !D.GetPlayer()->Car) return nullptr;
	const auto Data = MakeShared<FJsonObject>();
	Data->SetStringField(TEXT("race"), D.Track->TrackName.ToString());
	Data->SetNumberField(TEXT("longer"), FRaceFeel::LongerNow);
	Data->SetBoolField(TEXT("long"), FRaceFeel::IsLong());
	Data->SetStringField(TEXT("what"), What);
	Data->SetStringField(TEXT("driver"), D.Driver.ToString());
	Data->SetStringField(TEXT("car"), D.GetPlayer()->Car->Model().Name.ToString());
	Data->SetStringField(TEXT("bonus"), D.RacePick.ToString());
	const auto Levels = MakeShared<FJsonObject>();
	for (const auto& Part : D.RaceLevels) Levels->SetNumberField(Part.Key.ToString(), Part.Value);
	Data->SetObjectField(TEXT("levels"), Levels);
	State(D, *Data, false);
	if (ARacePlane* Plane = ARacePlane::Of(D.GetWorld()))
	{
		const auto P = MakeShared<FJsonObject>();
		PlaneState(*Plane, *P, false);
		Data->SetObjectField(TEXT("plane"), P);
	}
	return Data;
}

bool FRaceMoment::Restore(ARaceDirector& D, const TSharedRef<FJsonObject>& From, FString& Why)
{
	using namespace RaceReport;
	const FName Track = Name(*From, TEXT("race")), Driver = Name(*From, TEXT("driver")), Car = Name(*From, TEXT("car")), Bonus = Name(*From, TEXT("bonus"));
	const FList* Rows = List(*From, TEXT("racers"));
	const auto& Tables = FGameData::Get();
	if (!D.Track || D.Track->TrackName != Track || !D.GetPlayer() || !Rows || Rows->Num() != D.Racers.Num() ||
		!Tables.Table("cars").Find(Car) || !Tables.Table("drivers").Find(Driver) || (!Bonus.IsNone() && !Tables.Table("drivers").Find(Bonus)))
	{
		Why = TEXT("The course, car, driver or number of rivals has changed.");
		return false;
	}
	for (int32 i = 0; i < Rows->Num(); ++i)
	{
		const auto Entry = Row(Rows, i);
		const FRacer& X = D.Racers[i];
		if (!Entry || !Object(*Entry, TEXT("position")) || Name(*Entry, TEXT("name")) != (X.bPlayer ? FName("Player") : X.Row.Name))
		{
			Why = TEXT("The report has an incomplete or different grid.");
			return false;
		}
	}

	D.Restart();
	D.bFromMoment = true;
	D.Driver = Driver; D.RacePick = Bonus; D.RaceLevels.Reset();
	if (const auto Levels = Object(*From, TEXT("levels")))
		for (const FName Part : UProfile::Parts())
		{
			int32 Level = 0;
			FFields{ *Levels, true }.Int(*Part.ToString(), Level, 0, UProfile::MostLevels);
			D.RaceLevels.Add(Part, Level);
		}
	FRacer& Me = D.Racers[D.PlayerId];
	Me.Car->DriveThis(Car);
	Me.Car->SetDriver(Driver);
	D.ApplyRaceCar(Driver);
	for (FRacer& X : D.Racers) if (X.Rival) { X.Rival->TuneTo(X.Type, D.PlayerTuning()); D.TellTop(X); }
	State(D, *From, true);
	D.KeptPlane = Object(*From, TEXT("plane"));
	return true;
}

bool FRaceMoment::Travel(UWorld* World, const TSharedRef<FJsonObject>& From, FString& Why)
{
	const FName Course = RaceReport::Name(*From, TEXT("race"));
	if (!World || Course.IsNone() || !SMenuScreens::IsRaceThere(Course))
	{
		Why = TEXT("That course isn't installed.");
		return false;
	}
	if (bool bLong = false; From->TryGetBoolField(TEXT("long"), bLong) && bLong && !FRaceFeel::HasLong(Course)) { Why = TEXT("The longer version of that course isn't installed."); return false; }
	const auto* Grid = RaceReport::List(*From, TEXT("racers"));
	if (!Grid || Grid->Num() < 1 || Grid->Num() > FRaceData::Get().Rivals.Num() + 1)
	{
		Why = TEXT("The report has no usable starting grid.");
		return false;
	}
	RaceReport::Pending = From;
	// The same track as there. A report from before tracks could get longer says nothing, and its track was as it was built.
	double Longer = 1.;
	bool bLong = false;
	From->TryGetNumberField(TEXT("longer"), Longer);
	From->TryGetBoolField(TEXT("long"), bLong);
	FRaceFeel::NextLonger = FMath::Clamp(float(Longer), 1.f, 3.f);
	UGameplayStatics::OpenLevel(World, FName(*FRaceData::Get().Track(Course).LevelOf(bLong)));
	return true;
}

int32 FRaceMoment::GridRivals(FName Course, int32 Usual)
{
	const auto& Pending = RaceReport::Pending;
	if (Pending && RaceReport::Name(*Pending, TEXT("race")) == Course)
		if (const auto* Rows = RaceReport::List(*Pending, TEXT("racers"))) return Rows->Num() - 1;
	return Usual;
}

bool FRaceMoment::Arrive(ARaceDirector& Race)
{
	if (!RaceReport::Pending) return false;
	const auto From = RaceReport::Pending.ToSharedRef();
	RaceReport::Pending.Reset();
	FString Why;
	if (!Restore(Race, From, Why))
	{
		// The grid already came from the file. A failed restore must never turn it into a paying race.
		Race.bFromMoment = true;
		if (UTunePanel* Panel = Race.GetGameInstance() ? Race.GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr) Panel->Say(Why + TEXT(" Practice only."), 5.f);
	}
	if (ARaceController* C = Cast<ARaceController>(Race.GetWorld()->GetFirstPlayerController())) C->Stop(true);
	return true;
}
