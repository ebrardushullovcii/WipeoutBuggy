#include "RaceBrain.h"
#include "BuggyPawn.h"
#include "Components/PrimitiveComponent.h"
#include "RaceBelts.h"
#include "RaceDirector.h"
#include "RacePlane.h"
#include "RaceRival.h"

AActor* FRacer::Actor() const { return bPlayer ? static_cast<AActor*>(Car) : static_cast<AActor*>(Rival); }
const FBuggyState& FRacer::State() const { return bPlayer ? Car->GetState() : Rival->GetState(); }
void FRacer::PutAt(const FVector& Where, const FVector& Heading, float Speed) { if (bPlayer) Car->PlaceAt(Where, Heading, Speed); else Rival->PlaceAt(Where, Heading, Speed); }
void FRacer::Knock(const FVector& Push, float SpinSeconds, float Side) { if (bPlayer) Car->Knock(Push, SpinSeconds, Side); else Rival->Knock(Push, SpinSeconds, Side); }
float FRacer::Mass() const
{
	const UPrimitiveComponent* Root = bPlayer && Car ? Cast<UPrimitiveComponent>(Car->GetRootComponent()) : nullptr;
	return Root ? FMath::Max(Root->GetMass(), 100.f) : Type.Mass;
}
void FRacer::AddBoost(float Amount) { if (bPlayer) Car->AddBoost(Amount); else Rival->AddBoost(Amount); }

namespace
{
	/** A point further along the way this racer means to go: the road, a shortcut, or from one onto the other. */
	FVector PointAhead(const ARaceTrack& T, const FRacer& Me, float Ahead, float Lane)
	{
		const FTrackSpot& P = Me.Spot;
		int32 c = P.Cut;
		float L = P.CutS;
		if (c < 0 && Me.Brain.bTakeCut && T.Cuts.IsValidIndex(Me.Brain.CutAsked) && P.S < T.Cuts[Me.Brain.CutAsked].End - 30.f)
		{
			c = Me.Brain.CutAsked;
			L = P.S - T.Cuts[c].Start; // the first metres of both lines run together
		}
		if (c >= 0 && L + Ahead > 0.f)
		{
			const FRaceCut& C = T.Cuts[c];
			const float To = L + Ahead;
			if (To <= C.Length) return T.At(To, FMath::Clamp(Lane, 1.8f - T.HalfAt(To, c), T.HalfAt(To, c) - 1.8f), c);
			return T.At(C.End + To - C.Length, FMath::Clamp(Lane, -6.f, 6.f));
		}
		return T.At(P.S + Ahead, Lane);
	}
}

FBuggyInput RaceThink(ARaceDirector& Race, FRacer& Me, float Dt)
{
	FRaceBrain& B = Me.Brain;
	const ARaceTrack& T = *Race.GetTrack();
	const FBuggyState& S = Me.State();
	const FTrackSpot& P = Me.Spot;
	const FRaceRivalRow& Who = Me.Row;
	const float Speed = S.Velocity.Size2D() * 0.01f;
	const float FwdSpeed = S.ForwardSpeed * 0.01f;
	const float ToLip = T.ToLip(P.S);
	const bool bOnCut = P.Cut >= 0;
	const float OffRoad = bOnCut ? 0.f : FMath::Max(FMath::Abs(P.U) - P.Half, 0.f);
	const bool bBoat = Me.Type.Name == "Boat", bBoard = Me.Type.Name == "Board";
	B.Clock += Dt;
	B.bUseItem = false;

	FBuggyInput In;
	In.Throttle = 1.f;

	// ---- After the finish: roll out and stop before the tank
	const ARacePlane* Plane = ARacePlane::Of(Race.GetWorld());
	if (Me.bFinished || Race.IsMissed() || (Plane && Plane->IsShut() && P.S >= T.Length))
	{
		if (Plane && Plane->Carries(Me)) return Plane->Settle(Me); // or on the way to their seat
		const float Off = FMath::FindDeltaAngleDegrees(Me.Actor()->GetActorRotation().Yaw, (T.At(P.S + 12.f, Me.Id * 1.6f - 6.f) - Me.Pos).Rotation().Yaw);
		In.Steer = FMath::Clamp(Off / 20.f, -0.6f, 0.6f);
		const float Left = T.Length + 20.f - P.S;
		In.Throttle = S.ForwardSpeed < 100.f ? 0.f : Speed > FMath::Sqrt(FMath::Max(Left, 0.f) * 16.f) ? -0.8f : 0.f;
		return In;
	}

	// ---- Decisions that are made once per place
	for (int32 c = 0; c < T.Cuts.Num(); ++c)
	{
		const float To = T.Cuts[c].Start - P.S;
		if (To > 0.f && To < 55.f && B.CutAsked != c)
		{
			B.CutAsked = c;
			// The second one is narrower. Heavy boats mostly know better. Standing corn isn't worth it for them, so the player decides which lanes get opened.
			// The robot that drives for the player in test races goes into standing corn too, because somebody has to open the lanes.
			B.bTakeCut = (Race.IsOpen(c) || Me.bPlayer) && B.Dice.FRand() < Who.Brave * (T.IsFirstCut(c) ? 0.95f : 0.75f) && B.Slip == FRaceBrain::ESlip::None;
			B.bWantCut = B.bTakeCut;
		}
	}
	// The robot player picks its shortcut up again after a spin, a knock or being put back, as a person would. A rival stays on the road then.
	if (Me.bPlayer && B.bWantCut && !B.bTakeCut && !bOnCut && T.Cuts.IsValidIndex(B.CutAsked) && P.S < T.Cuts[B.CutAsked].Start + 20.f
		&& !S.bSpinning && B.BackTime <= 0.f && OffRoad < 1.5f) B.bTakeCut = true;
	const bool bToCut = B.bTakeCut && B.CutAsked >= 0 && P.S > T.Cuts[B.CutAsked].Start - 40.f && P.S < T.Cuts[B.CutAsked].End;
	if (B.bTakeCut && !bOnCut && (P.S > T.Cuts[B.CutAsked].Start + 45.f || S.bSpinning || B.BackTime > 0.f || (P.S > T.Cuts[B.CutAsked].Start && OffRoad > 1.5f))) B.bTakeCut = false; // missed it or knocked off line, stay on the road

	for (int32 j = 0; j < T.Lips.Num(); ++j)
	{
		if (B.LipAsked == j || T.Lips[j] < P.S || T.Lips[j] - P.S > 40.f) continue;
		B.LipAsked = j;
		B.Flip = B.Dice.FRand() < Who.Tricks ? (B.Dice.FRand() < 0.6f ? -1.f : 1.f) : 0.f;
	}

	// ---- Mistakes
	const bool bCalm = !bToCut && !bOnCut && OffRoad < 1.5f && ToLip > 45.f && T.GapAt(P.S, 25.f) < 0 && S.GroundedWheels >= 3 && B.BackTime <= 0.f && !S.bSpinning;
	B.SlipTime -= Dt;
	if (B.SlipTime <= 0.f || S.bSpinning || OffRoad > 1.5f || B.BackTime > 0.f) B.Slip = FRaceBrain::ESlip::None;
	if (B.Slip == FRaceBrain::ESlip::None && bCalm && Race.GetClock() > 6.f && B.Dice.FRand() < Who.Slips * (Me.bPlayer ? 1.f : ARaceDirector::RivalMistakes * FMath::Lerp(1.f, FRaceData::Get().Rule(TEXT("ChaseMistakes")), Me.Eager)) * Dt / 60.f)
	{
		const float R = B.Dice.FRand();
		B.Slip = R < 0.45f ? FRaceBrain::ESlip::Wide : R < 0.75f ? FRaceBrain::ESlip::Lift : FRaceBrain::ESlip::Wobble;
		B.SlipTime = B.Dice.FRandRange(0.8f, 1.7f);
		B.SlipSide = B.Dice.FRand() < 0.5f ? -1.f : 1.f;
	}

	// ---- Where across the road to be
	const float Edge = FMath::Max(P.Half - (bBoat ? 2.f : bBoard ? 1.2f : 1.7f), 0.3f);
	const float Bend = (T.BendAt(P.S + 14.f) + T.BendAt(P.S + 26.f)) * 0.5f;
	float Want = Who.Lane * P.Half * 0.45f + FMath::Clamp(Bend * 55.f, -1.f, 1.f) * Edge * 0.6f;
	Want += FMath::PerlinNoise1D(B.Clock * 0.23f + Me.Id * 17.3f) * 2.2f;
	if (const ARaceBelts* Belts = bToCut || bOnCut ? nullptr : ARaceBelts::Of(Race.GetWorld())) Want = Belts->LaneFor(Me, Want, Edge);

	// Item boxes
	if (Me.Item == ERaceItem::None && !bToCut && !bOnCut && OffRoad < 1.5f)
	{
		float RowS = 0.f;
		if (const int32 Box = Race.BoxAhead(P.S + 6.f, P.S + 48.f, B.Lane, RowS); Box >= 0)
		{
			const int32 RowId = Box / 4 + T.LapAt(RowS) * 1000; // a new choice in every lap
			if (B.RowAsked != RowId) { B.RowAsked = RowId; B.bWantBox = B.Dice.FRand() < 0.85f; }
			if (B.bWantBox) Want = Race.BoxLane(Box);
		}
	}
	// The plate that drops a bridge: worth it when someone is close behind
	if (const int32 Br = Race.PlateAhead(P.S, 34.f); Br >= 0)
	{
		if (const int32 Ask = Br + T.LapAt(P.S) * 1000; B.BridgeAsked != Ask)
		{
			B.BridgeAsked = Ask;
			bool bPlayerThere = false;
			const int32 Behind = Race.CountBehind(Me, 6.f, 24.f, bPlayerThere);
			B.bWantBridge = Behind > 0 && B.Dice.FRand() < (Me.bPlayer ? 0.7f : Who.Fight * (bPlayerThere ? 0.75f : 0.3f));
		}
		const float PlateLane = Race.PlateLane(Br);
		if (B.bWantBridge) Want = PlateLane;
		else if (!Me.bPlayer && FMath::Abs(Want - PlateLane) < 3.2f) Want = PlateLane - FMath::Sign(PlateLane) * 3.6f; // leave it for others
	}

	// ---- Fighting
	B.FightRest -= Dt;
	B.Anger -= Dt;
	bool bCharge = false;
	if (B.Anger <= 0.f)
	{
		B.Target = -1;
		if (B.FightRest <= 0.f && bCalm && Race.GetClock() > 5.f)
		{
			B.FightRest = B.Dice.FRandRange(1.2f, 3.2f);
			if (B.Dice.FRand() < Who.Fight * (Me.bPlayer ? 1.f : ARaceDirector::RivalFight))
			{
				float Best = 1e9f;
				for (const FRacer& O : Race.GetRacers())
				{
					if (O.Id == Me.Id || (O.IsHuman() && (O.bPlayer || !Me.bPlayer)) || O.bFinished || O.Down > 0.f || O.Fall > 0.f || O.Mercy > 0.f || O.Spot.Cut >= 0) continue;
					const float Ds = O.Spot.S - P.S, Du = O.Spot.U - P.U;
					if (Ds < -3.f || Ds > (bBoat ? 16.f : 9.f) || FMath::Abs(Du) > 7.f) continue;
					// Small ones don't pick on the big ones. Who goes after the player, and when, is up to FRaceHunt.
					const float Far = (FMath::Abs(Ds) + FMath::Abs(Du)) * (O.Mass() > Me.Mass() * 1.6f ? 3.f : 1.f);
					if (Far < Best) { Best = Far; B.Target = O.Id; }
				}
				if (Best > 30.f) B.Target = -1;
				if (B.Target >= 0) B.Anger = B.Dice.FRandRange(1.1f, 2.f);
			}
		}
	}
	const bool bHunt = !Me.bPlayer && B.Hunt.IsOn();
	if (bHunt)
	{
		Want = B.Hunt.Lane;
		bCharge = true;
	}
	else if (B.Target >= 0 && B.Anger > 0.f)
	{
		const FRacer& O = Race.GetRacers()[B.Target];
		const float Ds = O.Spot.S - P.S;
		if (Ds < -5.f || Ds > 20.f || O.Down > 0.f || O.Fall > 0.f || !bCalm) { B.Target = -1; B.Anger = 0.f; }
		else
		{
			// Alongside: swing out a touch, then lean in. From behind: go for the back corner.
			const float Du = O.Spot.U - P.U;
			Want = Ds < 3.5f ? O.Spot.U + FMath::Sign(Du) * 1.5f : O.Spot.U + (P.U > O.Spot.U ? 0.8f : -0.8f);
			bCharge = true;
		}
	}
	else
	{
		// ---- Not hitting things: slow racers and bananas
		for (const FRacer& O : Race.GetRacers())
		{
			if (O.Id == Me.Id || O.Fall > 0.f) continue;
			const float Ds = O.Spot.S - P.S, Du = O.Spot.U - P.U;
			const float Room = bBoat ? 3.2f : 2.6f;
			const float Slower = Speed - O.Vel.Size2D() * 0.01f;
			if (Ds > 2.f && Ds < 7.f + FMath::Max(Slower, 0.f) * 1.6f && FMath::Abs(O.Spot.U - Want) < Room && Slower > -1.5f)
			{
				const float Side = O.Spot.U > Edge - 2.5f ? -1.f : O.Spot.U < -Edge + 2.5f ? 1.f : Du > 0.f ? -1.f : 1.f;
				Want = O.Spot.U + Side * Room;
			}
		}
	}
	if (const float Dodge = Race.BananaAhead(Me, 5.f, 34.f); Dodge != 0.f && !bOnCut) Want = Dodge;

	if (B.Slip == FRaceBrain::ESlip::Wide) Want = B.SlipSide * (P.Half + 1.5f);
	if (ToLip < 34.f || OffRoad > 1.5f) Want = FMath::Clamp(Want, -Edge * 0.6f, Edge * 0.6f);
	if (bToCut || bOnCut) Want = FMath::Clamp(Want, -3.6f, 3.6f);
	Want = FMath::Clamp(Want, -Edge - (B.Slip == FRaceBrain::ESlip::Wide ? 3.f : 0.f), Edge + (B.Slip == FRaceBrain::ESlip::Wide ? 3.f : 0.f));
	if (Plane) Want = Plane->LaneFor(Me, Want);
	B.Lane = FMath::FInterpConstantTo(B.Lane, Want, Dt, OffRoad > 1.5f ? 10.f : bCharge ? 9.f : 5.5f);

	// ---- Steering
	// Far beside the road at speed: look further ahead so the car rejoins at a clean angle instead of shooting across into the far bank.
	const float Ahead = 4.5f + Speed * 0.42f + (OffRoad > 0.f && Speed > 5.f ? FMath::Min(OffRoad * 0.9f, 16.f) : 0.f);
	const FVector Aim = PointAhead(T, Me, Ahead, B.Lane);
	const FVector Fwd = Me.Actor()->GetActorForwardVector();
	const float NoseOff = FMath::FindDeltaAngleDegrees(Fwd.Rotation().Yaw, (Aim - Me.Pos).Rotation().Yaw);
	// On the wheels (or slow), always steer by where the nose points — never by a near-zero or reversing velocity vector.
	const FVector Dir = (S.GroundedWheels && !S.bDrifting) || Speed <= 3.f ? Fwd : S.Velocity.GetSafeNormal2D();
	const float Off = FMath::FindDeltaAngleDegrees(Dir.Rotation().Yaw, (Aim - Me.Pos).Rotation().Yaw);
	In.Steer = FMath::Clamp(Off / 14.f, -1.f, 1.f);

	// ---- Getting out of trouble: back out when blocked or pointing outward off the road, and J-turn smoothly if rolling backwards
	B.BackRest = FMath::Max(B.BackRest - Dt, 0.f);
	// On a belt that runs against the race, a car that pulls away is slow for a moment without anything in its way. Backing out there only hands it to the belt.
	const ARaceBelts* Belt = bOnCut ? nullptr : ARaceBelts::Of(Race.GetWorld());
	const bool bPullsAway = Belt && Belt->TakesBack(Me) > 0.f;
	if (B.BlockFrom.IsZero() || Speed > 5.f || (Me.Pos - B.BlockFrom).Size2D() > 220.f)
	{
		B.BlockFrom = Me.Pos;
		B.BlockTime = 0.f;
		if (Speed > 6.5f) B.BackTries = 0;
	}
	else if (B.BackTime <= 0.f && B.BackRest <= 0.f && S.GroundedWheels >= 2 && !S.bSpinning && Race.GetClock() > 1.5f && Speed < 2.6f && FwdSpeed > -1.2f && !bPullsAway)
	{
		B.BlockTime += Dt;
	}

	const bool bPointingOut = !bOnCut && FMath::Abs(P.U) > P.Half * 0.85f && (Fwd | P.Right) * FMath::Sign(P.U) > 0.25f;
	if (ARaceDirector::bRivalBackOut && B.BackTime <= 0.f && B.BackRest <= 0.f && S.GroundedWheels >= 2 && !S.bSpinning && Race.GetClock() > 1.5f)
	{
		const bool bBlocked = B.BlockTime > 0.45f;
		const bool bOffWrongWay = bPointingOut && FMath::Abs(NoseOff) > 100.f && Speed < 4.5f && FwdSpeed > -0.8f;
		if (bBlocked || bOffWrongWay)
		{
			// In reverse, positive steer swings the nose left and negative swings it right.
			float Side = FMath::Abs(NoseOff) > 30.f ? -FMath::Sign(NoseOff)
				: FMath::Abs(P.U) > 1.5f ? FMath::Sign(P.U)
				: (B.Dice.FRand() < 0.5f ? 1.f : -1.f);
			// Only alternate sides on a second attempt when the obstacle was straight ahead; otherwise always turn toward the road.
			if (FMath::Abs(NoseOff) <= 45.f && B.BackTries % 2 == 1) Side = -Side;
			B.BackSteer = Side;
			B.BackTime = ARaceDirector::BackOutSeconds * (bBlocked && B.BackTries > 0 ? 1.25f : 1.f);
			B.BackStall = 0.f;
			++B.BackTries;
			B.BlockTime = 0.f;
			B.BlockFrom = Me.Pos;
		}
	}

	if (B.BackTime > 0.f)
	{
		B.BackTime -= Dt;
		In.Throttle = -1.f;
		In.Steer = B.BackSteer;
		B.DriftSide = 0.f;
		B.bBoosting = false;
		const float Backed = (Me.Pos - B.BlockFrom).Size2D();
		const bool bBackedClear = (Backed > 240.f && FMath::Abs(NoseOff) < 58.f) || Backed > 420.f;
		B.BackStall = (S.GroundedWheels >= 2 && FwdSpeed > -0.7f && Speed < 1.5f) ? B.BackStall + Dt : 0.f;
		if (B.BackTime <= 0.f || B.BackStall > 0.35f || bBackedClear)
		{
			B.BackTime = 0.f;
			B.BackRest = 0.9f;
			B.BlockTime = 0.f;
			B.BlockFrom = Me.Pos;
		}
	}
	else if (ARaceDirector::bRivalBackOut && S.GroundedWheels >= 2 && !S.bSpinning && FwdSpeed < -1.5f && FMath::Abs(NoseOff) > 95.f)
	{
		// Already rolling backwards after a spin: whip the nose round with a J-turn, then brake and launch forward.
		In.Throttle = FwdSpeed > -5.5f ? -0.85f : 0.f;
		In.Steer = -FMath::Sign(NoseOff);
	}
	else
	{
		if (FMath::Abs(NoseOff) > 85.f && FwdSpeed > 5.f) In.Throttle = -0.75f;
		else if (FMath::Abs(NoseOff) > 55.f && FwdSpeed > 9.f) In.Throttle = FwdSpeed > 13.f ? -0.5f : 0.f;
		else if (FMath::Abs(NoseOff) > 100.f) In.Throttle = 0.85f;
		// While still rolling backwards (e.g. braking out of reverse), counter-steer so the nose keeps turning toward the road.
		if (FwdSpeed < -0.5f && S.GroundedWheels >= 2 && !S.bDrifting) In.Steer = -In.Steer;
		if (bToCut && !bOnCut && P.S > T.Cuts[B.CutAsked].Start - 15.f && FMath::Abs(Off) > 9.f && Speed > 17.f) In.Throttle = -0.3f;
		if (B.Slip == FRaceBrain::ESlip::Lift) In.Throttle = 0.f;
		if (B.Slip == FRaceBrain::ESlip::Wobble) In.Steer = FMath::Clamp(In.Steer + FMath::Sin(B.Clock * 13.f) * 0.9f, -1.f, 1.f);
	}

	// ---- Off the gas, or on the brake, before a crest that would throw it off the road
	float Limit = 1e3f;
	// Whoever chases the player brakes later for bends.
	const float Holds = 0.45f * (Me.bPlayer ? 1.f : FMath::Lerp(1.f, FRaceData::Get().Rule(TEXT("ChaseGrip")), Me.Eager));
	if (!bOnCut && !bToCut && ARaceDirector::bBrakes && B.BackTime <= 0.f)
		for (float D = 0.f; D < 56.f; D += 2.f) Limit = FMath::Min(Limit, FMath::Sqrt(FMath::Square(T.SafeAt(P.S + D) * (0.94f + 0.12f * Who.Brave)) + 2.f * 11.f * FMath::Max(D - 3.f, 0.f)));
	// Bends count too once it goes faster than the road was made for: only so much holds a car on its line.
#if defined(WB_HARNESS)
	// In the harness, slow the test player down to what this car's own grip allows in the next bend so every car is judged fairly.
	if (Me.bPlayer && Race.IsTest() && Me.Car && !bOnCut && B.BackTime <= 0.f)
	{
		const UBuggyTuning& CT = Me.Car->Tuning();
		const float Surf = S.Ground == EBuggyGround::Sand ? CT.Sand.Grip : S.Ground == EBuggyGround::Mud ? CT.Mud.Grip : S.Ground == EBuggyGround::Grass ? CT.Grass.Grip : S.Ground == EBuggyGround::Water ? CT.Water.Grip : S.Ground == EBuggyGround::Wood ? CT.Wood.Grip : CT.Dirt.Grip;
		const float Grip = CT.SideGrip * Surf, Decel = FMath::Max(CT.BrakeAccel * Surf * 0.6f, 4.f);
		for (float D = 4.f; D < 96.f; D += 4.f)
			if (const float Round = FMath::Abs(T.BendAt(P.S + D)); Round > 0.004f)
				Limit = FMath::Min(Limit, FMath::Sqrt(0.35f * Grip / Round + 2.f * Decel * FMath::Max(D - 8.f, 0.f)));
	}
	else
#endif
	if (!Me.bPlayer && !bOnCut && B.BackTime <= 0.f && Speed > 22.f)
		for (float D = 4.f; D < 72.f; D += 4.f) if (const float Round = FMath::Abs(T.BendAt(P.S + D)); Round > 0.004f) Limit = FMath::Min(Limit, FMath::Sqrt(Holds * Me.Type.SideGrip / Round + 2.f * 8.f * FMath::Max(D - 8.f, 0.f)));
	if (B.BackTime <= 0.f && Speed > Limit && S.GroundedWheels && B.Slip == FRaceBrain::ESlip::None) In.Throttle = FMath::Min(In.Throttle, Speed > Limit + 1.f ? -0.7f : 0.f);

	// ---- After the player: keeps the speed the attack asks for
	if (bHunt && B.BackTime <= 0.f && S.GroundedWheels)
	{
		if (B.Hunt.bBrake) In.Throttle = -1.f;
		else if (Speed > B.Hunt.Speed + 1.f) In.Throttle = FMath::Min(In.Throttle, Speed > B.Hunt.Speed + 3.5f ? -0.6f : 0.f);
	}

	// ---- Drifting through bends fills the boost, for them as for the player
	B.DriftRest -= Dt;
#if defined(WB_HARNESS)
	const bool bBendBrake = Me.bPlayer && Race.IsTest() && Speed > Limit;
#else
	constexpr bool bBendBrake = false;
#endif
	if (!bBendBrake && B.BackTime <= 0.f && !S.bSpinning && OffRoad < 1.f && FMath::Abs(NoseOff) < 45.f && S.GroundedWheels >= 3 && !bToCut && !bOnCut && ToLip > 30.f && Speed > 13.f && B.Slip == FRaceBrain::ESlip::None && !bCharge)
	{
		const FVector Far = T.At(P.S + 21.f, B.Lane);
		const float Turn = FMath::FindDeltaAngleDegrees(S.Velocity.Rotation().Yaw, (Far - Me.Pos).Rotation().Yaw);
		if (B.DriftSide == 0.f && FMath::Abs(Turn) > 8.f && B.DriftRest <= 0.f)
		{
			B.DriftRest = 1.5f;
			if (B.Dice.FRand() < (bBoat ? 0.25f : 0.35f + 0.5f * Who.Tricks)) B.DriftSide = FMath::Sign(Turn);
		}
		else if (FMath::Abs(Turn) < 3.f || Turn * B.DriftSide < 0.f) B.DriftSide = 0.f;
		if (B.DriftSide != 0.f)
		{
			In.bDrift = true;
			In.Throttle = 1.f;
			In.Steer = S.bDrifting ? FMath::Clamp(Turn / 14.f, -1.f, 1.f) : B.DriftSide;
		}
	}
	else B.DriftSide = 0.f;

	// ---- Boost on straights, to catch up, or to hit someone
	const bool bStraight = FMath::Abs(T.BendAt(P.S + 10.f)) < 0.006f && FMath::Abs(T.BendAt(P.S + 28.f)) < 0.012f;
	const bool bSafe = B.BackTime <= 0.f && !S.bSpinning && OffRoad < 1.f && !bOnCut && !bToCut && Speed < Limit - 2.f && FMath::Abs(NoseOff) < 10.f && (ToLip > 26.f || Who.Brave > 0.6f);
	if (!B.bBoosting && bSafe && ((S.Boost > (bCharge ? 0.15f : 0.45f) && (bStraight || bCharge)) || S.Boost > 0.95f)) B.bBoosting = true;
	if (S.Boost < 0.03f || !bSafe) B.bBoosting = false;
	if (bHunt) B.bBoosting = B.Hunt.bBoost && bSafe && S.Boost > 0.03f;
	In.bBoost = B.bBoosting && !In.bDrift;

	// ---- In the air
	if (S.GroundedWheels == 0)
	{
		In.bDrift = false;
		In.Steer = 0.f;
		In.bBoost = false;
		// Gas that was down at takeoff does nothing, so let go first, then hold it until the turn is nearly round. The car levels the rest.
		In.Throttle = 0.f;
		const bool bOffLip = B.LipAsked >= 0 && P.S > T.Lips[B.LipAsked] - 2.f && P.S < T.Lips[B.LipAsked] + 60.f;
		if (B.Flip != 0.f && bOffLip && S.AirTime > 0.1f && FMath::Abs(S.AirFlips) < 0.78f) In.Throttle = B.Flip;
	}

	// ---- Items
	if (Me.Item != ERaceItem::None && Me.ItemAge > B.ItemWait && (bCalm || Me.Item == ERaceItem::Gull) && (Me.bPlayer || !Race.IsLastPeace())) B.bUseItem = Race.WorthUsing(Me) || Me.ItemAge > 11.f;

	if (B.Human > 0.f)
	{
		// A person sees, decides, then moves. Steering comes in with a delay and never quite right.
		const float K = 1.f - FMath::Exp(-Dt / (0.12f * B.Human));
		const float Miss = FMath::PerlinNoise1D(B.Clock * 1.7f) * 0.22f * B.Human;
		if (!S.bDrifting && S.GroundedWheels) In.Steer = FMath::Clamp(B.Late.Steer + (In.Steer + Miss - B.Late.Steer) * K, -1.f, 1.f);
		B.Late = In;
	}
	return In;
}
