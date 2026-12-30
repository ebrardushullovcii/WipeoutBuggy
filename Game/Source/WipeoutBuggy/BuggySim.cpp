#include "BuggySim.h"
#include "DrainFlood.h"
#include "Engine/World.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

namespace
{
	constexpr float Metre = 100.f; // one metre in Unreal's centimetres

	EBuggyGround FromHit(const FHitResult& Hit)
	{
		const UPhysicalMaterial* Mat = Hit.PhysMaterial.Get();
		switch (Mat ? Mat->SurfaceType.GetValue() : SurfaceType_Default)
		{
		case SurfaceType2: return EBuggyGround::Grass;
		case SurfaceType3: return EBuggyGround::Sand;
		case SurfaceType4: return EBuggyGround::Mud;
		case SurfaceType5: return EBuggyGround::Wood;
		default: return EBuggyGround::Dirt;
		}
	}

	float Approach(float From, float To, float Rate, float Dt)
	{
		return FMath::Lerp(To, From, FMath::Exp(-Rate * Dt));
	}
}

const FBuggySurface& FBuggySim::Surface(EBuggyGround G, const UBuggyTuning& T) const
{
	switch (G)
	{
	case EBuggyGround::Grass: return T.Grass;
	case EBuggyGround::Sand: return T.Sand;
	case EBuggyGround::Mud: return T.Mud;
	case EBuggyGround::Water: return T.Water;
	case EBuggyGround::Wood: return T.Wood;
	default: return T.Dirt;
	}
}

bool FBuggySim::TakeLanding(FBuggyLanding& Out)
{
	if (Landings.IsEmpty()) return false;
	Out = Landings[0];
	Landings.RemoveAt(0);
	return true;
}

void FBuggySim::ClearAir()
{
	State.AirTime = State.AirFlips = State.AirSpins = 0.f;
	bAirborne = bTrickHeld = bBailed = false;
	FlipBoost.bDive = false;
	LandGrace = 0.f;
	Landings.Reset();
}

void FBuggySim::ResetMotion(const FVector& Vel, float SignedForward, bool bKeepSteering)
{
	// A live car swap is still the same turn. A rescue or a new start is not.
	const bool bKeepDrift = bKeepSteering && State.bDrifting;
	const float Steer = bKeepSteering ? State.SteerAngle : 0.f;
	const float KeptBoost = State.Boost;
	const float KeptPace = State.GroundPace;
	const bool bKeptBoosting = State.bBoosting;
	const uint32 KeptSteps = State.Steps;
	State = FBuggyState();
	State.Boost = KeptBoost;
	State.GroundPace = KeptPace;
	State.bBoosting = bKeptBoosting;
	State.Steps = KeptSteps;
	State.Velocity = Vel;
	State.ForwardSpeed = SignedForward;
	State.SteerAngle = Steer;
	State.bDrifting = bKeepDrift;
	for (float& L : PrevLift) L = 0.f;
	ClimbSpeed = CalmTime = 0.f;
	SinceLanding = 100.f; LandGrace = 0.f;
	GroundEta = 10.f; HighUp = 0.f;
	EtaNormal = FVector::UpVector;
	EtaCountdown = 0;
	bAirborne = bTrickHeld = bHurry = bScraped = bBailed = false;
	FlipBoost.bDive = false;
	if (!bKeepSteering) { DriftSide = 1.f; DriftExit = 0.f; OtherWay = 0.f; DriftLean = 1.f; }
	SpinTime = 0.f; SpinLength = 1.f; SpinTurn = 0.f;
	WallNormal = FVector::ZeroVector; WallTime = 0.f; WallSide = 0.f;
	SpeedScale = 1.f; SpeedFloor = 0.f;
	Landings.Reset();
}

void FBuggySim::ResetAll(bool bForRound)
{
	bInRound = bForRound;
	ResetMotion(FVector::ZeroVector, 0.f);
	State.Boost = 0.f;
	State.GroundPace = 1.f;
	State.bBoosting = false;
	FlipBoost = FFlipBoost();
	State.Steps = 0;
	RumblePhase = 0.f;
	AirGravity = 1.f;
	bFly = false; FlyZ = 0.f;
	Guide = 0.f;
	Boss = FBossForces();
	Through = 1.f;
	Pace = 1.f;
	Place = FMapForces();
}

void FBuggySim::Step(float Dt, Chaos::FRigidBodyHandle_Internal& Body, const FBuggyInput& Given, const UBuggyTuning& T)
{
	++State.Steps;
	SpinTime = FMath::Max(SpinTime - Dt, 0.f);
	State.bSpinning = SpinTime > 0.f;
	const FBuggyInput In = SpinTime > 0.f ? FBuggyInput() : Given;
	const FQuat Rot = Body.R();
	const FVector Pos = Body.X();
	const FVector Com = Pos + Rot.RotateVector(Body.CenterOfMass());
	const FVector Up = Rot.GetUpVector(), Fwd = Rot.GetForwardVector();
	FVector Vel = Body.V();
	FVector Spin = Body.W();
	const float Mass = Body.M();
	const float G = T.Gravity * (bAirborne ? AirGravity * Place.AirGravity : Place.GroundGravity) * Metre;

	// World gravity is applied by the engine; make up the difference if the tuning asks for more or less.
	Body.AddForce(FVector(0, 0, -(G - 981.f) * Mass));
	if (!Place.Pull.IsZero()) Body.AddForce(Place.Pull * Mass);
	// On a belt the wheels only know the belt. All speeds below are measured from it, and at the end they become real ones again.
	const bool bBelt = State.GroundedWheels > 0 && !Place.Carry.IsZero();
	if (bBelt) Vel -= Place.Carry;
	const auto SetSpeed = [&] { Body.SetV(bBelt ? Vel + Place.Carry : Vel); };

	const float Omega = 2.f * PI * T.SpringHz;
	const float Quarter = Mass * 0.25f;
	const float K = Quarter * Omega * Omega;
	const float Sag = G / (Omega * Omega);
	const float Droop = T.TravelDown * Metre, Bump = T.TravelUp * Metre, Travel = Droop + Bump;

	FCollisionQueryParams Query(SCENE_QUERY_STAT(BuggyWheel), true, Self);
	Query.bReturnPhysicalMaterial = true;
	Query.AddIgnoredActors(Others);

	// ---- Suspension
	FVector Force = FVector::ZeroVector, Torque = FVector::ZeroVector;
	FVector NormalSum = FVector::ZeroVector;
	int32 Grounded = 0;
	float Depth = 0.f;
	FBuggySurface Mix; Mix.Grip = Mix.Accel = Mix.TopSpeed = Mix.Drag = Mix.Rumble = 0.f;
	int32 Votes[8] = {};
	RumblePhase += Vel.Size() * Dt * 0.011f;
	CalmTime = FMath::Max(CalmTime - Dt, 0.f);

	for (int32 i = 0; i < 4; ++i)
	{
		FBuggyWheelState& W = State.Wheels[i];
		const FVector Low = Pos + Rot.RotateVector(Mounts[i] - FVector(0, 0, Droop));
		const float Ball = Radii[i] * 0.72f; // smaller than the tyre, so steep walls don't count as ground
		const float Reach = Radii[i] - Ball;
		const float Lead = 45.f;
		FHitResult Hit;
		const bool bHit = World->SweepSingleByChannel(Hit, Low + Up * (Travel + Lead), Low - Up * Reach, FQuat::Identity,
			ECC_Vehicle, FCollisionShape::MakeSphere(Ball), Query) && (Hit.ImpactNormal | Up) > 0.25f;

		W.bGrounded = bHit;
		float Lift = 0.f;
		if (bHit)
		{
			const float Along = Hit.Time * (Travel + Lead + Reach);
			Lift = FMath::Min(Travel + Lead - Along + Reach, Travel + 12.f);
			W.Contact = Hit.ImpactPoint;
			W.Normal = Hit.ImpactNormal;
			W.Ground = FromHit(Hit);
			const float WheelDepth = WaterLevel - Hit.ImpactPoint.Z;
			if (WheelDepth > 4.f) W.Ground = EBuggyGround::Water;
			Depth = FMath::Max(Depth, WheelDepth);

			const FBuggySurface& S = Surface(W.Ground, T);
			const float Shake = S.Rumble * FMath::Sin(RumblePhase * (5.1f + i * 0.83f) + i * 2.1f) * FMath::Min(Vel.Size() / (12.f * Metre), 1.f);
			const float Squeeze = Lift - Droop + Sag + Shake; // zero is the relaxed spring

			const FVector Arm = W.Contact - Com;
			const float Closing = -((Vel + (Spin ^ Arm)) | W.Normal);
			// Measure the incoming motion once, before the front springs can change
			// it. Use the road plane so following a downhill slope isn't a drop.
			// A fan changes AirGravity even on the Coast. Only the map opts out.
			if (!Grounded && !State.GroundedWheels && State.AirTime > .18f && Place.AirGravity > .9f)
			{
				const float Into = FMath::Max(-float(Vel | W.Normal) / Metre, 0.f);
				LandingCalm = CalmAt(float(FVector::VectorPlaneProject(Vel, W.Normal).Size()) / Metre, Into);
				CalmTime = .45f;
			}
			const float Calm = CalmTime > 0.f ? LandingCalm : 0.f;
			const float Usual = (Closing > 0 ? T.DampingIn : T.DampingOut) / FMath::Max(T.Bounciness, 0.05f), Settles = Closing > 0 ? 0.40f : 0.45f;
			const float C = 2.f * (Usual + FMath::Max(Settles - Usual, 0.f) * Calm) * Quarter * Omega;
			float F = K * Squeeze + C * Closing;

			// Last part of the travel: soak up hard landings instead of slamming the body into the ground.
			const float Deep = FMath::Clamp((Lift - Travel * 0.62f) / (Travel * 0.38f), 0.f, 1.3f);
			if (Deep > 0 && Closing > 0) F += Deep * (T.LandingAbsorb + FMath::Max(0.16f - T.LandingAbsorb, 0.f) * FMath::Min(Calm, 1.f)) * Quarter * Closing / Dt;
			// What stops the body at the end of the travel would also throw it up again.
			if (Deep > 0) F += K * 1.6f * Deep * Deep * Travel * 0.38f * (Closing > 0 ? 1.f : 1.f - FMath::Min(Calm, 1.f));
			F = FMath::Max(F, 0.f);

			W.Load = F;
			Force += W.Normal * F;
			// Springs push at the wheel mount. Their sideways part goes through the centre so slopes don't trip the car.
			Torque += (W.Contact - Com) ^ (Up * (F * (W.Normal | Up)));

			NormalSum += W.Normal;
			++Grounded;
			++Votes[(int32)W.Ground];
			const float Heavy = W.Ground == EBuggyGround::Sand || W.Ground == EBuggyGround::Mud ? T.SoftGround : 1.f;
			Mix.Grip += S.Grip; Mix.Accel += FMath::Max(1.f - (1.f - S.Accel) * Heavy, 0.15f); Mix.TopSpeed += FMath::Max(1.f - (1.f - S.TopSpeed) * Heavy, 0.2f); Mix.Drag += S.Drag;
		}
		else
		{
			W.Load = 0.f;
			W.Ground = EBuggyGround::Air;
			Lift = FMath::Max(PrevLift[i] - 260.f * Dt, 0.f);
		}
		PrevLift[i] = Lift;
		W.Lift = Lift;
	}

	// Resist leaning, one axle at a time. Wheels are ordered front left, front right, rear left, rear right.
	for (int32 A = 0; A < 4; A += 2)
	{
		if (State.Wheels[A].bGrounded || State.Wheels[A + 1].bGrounded)
		{
			const float Diff = PrevLift[A] - PrevLift[A + 1];
			Torque += Fwd * (Diff * K * T.AntiRoll * FMath::Abs(Mounts[A].Y));
		}
	}

	State.GroundedWheels = Grounded;
	State.WaterDepth = Grounded ? Depth : FMath::Max(WaterLevel - (Pos.Z - 60.f), 0.f);
	const FVector Normal = Grounded ? NormalSum.GetSafeNormal() : FVector::UpVector;
	if (Grounded)
	{
		const float Inv = 1.f / Grounded;
		Mix.Grip *= Inv * Place.Grip; Mix.Accel *= Inv; Mix.TopSpeed *= Inv; Mix.Drag *= Inv;
		int32 Best = 1;
		for (int32 g = 1; g < 8; ++g) if (Votes[g] > Votes[Best]) Best = g;
		State.Ground = (EBuggyGround)Best;
		State.GroundPace = Mix.TopSpeed;
		State.GroundNormal = Normal;
		Mix.Grip *= Boss.Grip; Mix.TopSpeed *= Boss.Pace; Mix.Accel *= Boss.Pace;
	}
	else State.Ground = EBuggyGround::Air;

	if (SpeedScale < 1.f)
	{
		const float Flat = Vel.Size2D();
		if (Flat > SpeedFloor * Metre)
		{
			const float To = FMath::Max(Flat * SpeedScale, SpeedFloor * Metre) / Flat;
			Vel.X *= To; Vel.Y *= To;
			SetSpeed();
		}
		SpeedScale = 1.f;
	}
	if (!Boss.Push.IsZero()) Body.AddForce(Boss.Push * Mass);
	const float FlatSpeed = Vel | Fwd;
	State.ForwardSpeed = FlatSpeed;

	// ---- Steering
	const float SteerMax = FMath::Lerp(T.SteerAngleSlow, T.SteerAngleFast, FMath::Clamp(FMath::Abs(FlatSpeed) / (T.TopSpeed * Metre), 0.f, 1.f));
	State.SteerAngle = Approach(State.SteerAngle, In.Steer * SteerMax, T.SteerResponse * (FMath::Abs(In.Steer) < 0.1f ? 1.6f : 1.f), Dt);

	// ---- Boost
	// A fresh press while pointing down commits to this half-turn only.
	const bool bPushInAir = FlipBoost.Update(In.bBoost, !Grounded && bTrickHeld && Fwd.Z < 0.0, bHurry, BoostInFlips, bTapToDive);
	const bool bWasBoosting = State.bBoosting;
	State.bBoosting = In.bBoost && State.Boost > (bWasBoosting ? 0.f : 0.04f);
	if (State.bBoosting) State.Boost = FMath::Max(State.Boost - Dt / (T.BoostSeconds + ExtraBoostSeconds), 0.f);

	const bool bOnGround = Grounded >= 2;
	// Slower than drifting, which has its own, and nothing for standing about, for flying or while boosting.
	if (DriveRefill > 0.f && bOnGround && !State.bBoosting && !State.bDrifting)
		AddBoost(DriveRefill * FMath::Clamp((float(Vel.Size2D()) / FMath::Max(T.TopSpeed * Metre, 1.f) - RefillFrom) / (RefillFull - RefillFrom), 0.f, 1.f) * Dt);
	if (Grounded)
	{
		const float Contact = Grounded * 0.25f;
		const FVector F = FVector::VectorPlaneProject(Fwd, Normal).GetSafeNormal();
		const FVector R = (Normal ^ F).GetSafeNormal();
		const float Vf = Vel | F, Vr = Vel | R;
		const float Speed = FMath::Max(FMath::Abs(Vf), 1.f);

		// ---- Drift: commit to a side, then steer to tighten or widen the slide
		State.SlipAngle = FMath::RadiansToDegrees(FMath::Atan2(Vr, Speed));
		const bool bWasDrifting = State.bDrifting;
		if (!In.bDrift || !bOnGround || FlatSpeed < 6.f * Metre) State.bDrifting = false;
		else if (!State.bDrifting && FMath::Abs(In.Steer) > 0.25f)
		{
			State.bDrifting = true;
			DriftSide = FMath::Sign(In.Steer);
			DriftLean = DriftSide; // starting a slide is quick, only changing sides takes its time
			OtherWay = 0.f;
		}
		else if (State.bDrifting)
		{
			// Steering clearly the other way sends the car over to that side.
			OtherWay = In.Steer * DriftSide < -0.4f ? OtherWay + Dt : 0.f;
			if (OtherWay > 0.05f) { DriftSide = -DriftSide; OtherWay = 0.f; }
		}
		if (bWasDrifting && !State.bDrifting) DriftExit = 0.45f;
		DriftExit = State.bDrifting ? 0.f : FMath::Max(DriftExit - Dt, 0.f);

		// ---- Engine and brakes
		const float Cap = (State.bBoosting ? T.BoostTopSpeed * FMath::Lerp(Mix.TopSpeed, 1.f, 0.5f) * FMath::Lerp(1.f, Pace, 0.5f) : T.TopSpeed * Mix.TopSpeed * Pace) * Through * Metre;
		// Too slow to slide yet, but steering with the gas down: the player wants to get going, so the brake lets go.
		const bool bHandbrake = In.bDrift && !State.bDrifting && !(In.Throttle > 0.3f && FMath::Abs(In.Steer) > 0.25f && FMath::Abs(Vf) < 6.5f * Metre);
		float Push = 0.f;
		if (bHandbrake) Push = -FMath::Clamp(Vf / Dt, -T.HandbrakeAccel * T.SpaceBrake * Metre, T.HandbrakeAccel * T.SpaceBrake * Metre);
		else if (State.bDrifting) Push = 0.f; // the slide has its own speed, below
		else if (State.bBoosting)
		{
			Push = T.BoostAccel * Metre * FMath::Clamp((Cap - Vf) / (6.f * Metre), 0.f, 1.f);
		}
		else if (In.Throttle > 0.02f)
		{
			const float Left = 1.f - Vf / Cap;
			Push = Vf < -1.f * Metre ? T.BrakeAccel * Metre : T.EngineAccel * Metre * Mix.Accel * Pace * Through * FMath::Clamp(Left * 2.4f, 0.f, 1.f) * In.Throttle;
		}
		else if (In.Throttle < -0.02f)
		{
			if (Vf > 1.f * Metre) Push = T.BrakeAccel * Metre * Mix.Grip * In.Throttle;
			else Push = T.EngineAccel * Metre * Mix.Accel * In.Throttle * FMath::Clamp((1.f + Vf / (T.ReverseSpeed * Metre)) * 2.f, 0.f, 1.f);
		}
		// Ease back to the limit after a boost or a downhill run rather than hitting a wall. Corn slows a boosting car, too.
		if (Vf > Cap && (!State.bBoosting || Through < 0.99f) && !State.bDrifting) Push -= FMath::Min((Vf - Cap) * 0.9f, 7.f * Metre);
		// Rolling drag. Holds the car still on gentle slopes when nothing is pressed.
		if (FMath::Abs(In.Throttle) < 0.05f && !State.bBoosting && !State.bDrifting) Push -= FMath::Clamp(Vf / Dt, -Mix.Drag * Metre, Mix.Drag * Metre);
		// Big wheels wade deeper before the water holds the car back. For the buggy this is 25 cm.
		const float Wade = 25.f * Radii[2] / 57.f;
		if (Depth > Wade) Push -= Vf * FMath::Min((Depth - Wade) * 0.02f, 1.6f);

		const float HillPull = -G * F.Z;
		if (bHandbrake) { if (FMath::Abs(Vf) < 1.5f * Metre) Push -= HillPull; }
		else if (HillPull * FMath::Sign(In.Throttle + (State.bBoosting ? 1.f : 0.f)) < 0.f) Push -= HillPull * T.HillHelp;
		else if (FMath::Abs(In.Throttle) < 0.05f && FMath::Abs(Vf) < 1.5f * Metre) Push -= HillPull;
		Force += F * (Push * Mass * Contact);
		Force += FDrainFlood::Push(Self, Vel) * (Mass * Contact); // the flood in the race "Down the Drain", zero everywhere else

		// ---- Nosing into a tree or rock: slide round it instead of sitting there
		WallTime = FMath::Max(WallTime - Dt, 0.f);
		const FVector Wall = FVector::VectorPlaneProject(WallNormal, Normal).GetSafeNormal();
		const float Pushing = State.bBoosting ? 1.f : In.Throttle;
		const FVector Going = F * FMath::Sign(Pushing);
		if (WallTime > 0.f && FMath::Abs(Pushing) > 0.3f && (Going | Wall) < -0.25f && Vel.Size() < 7.f * Metre)
		{
			if (WallSide == 0.f)
			{
				// Head-on, go the way the player steers, or else the shorter way round. A car that already runs along the wall keeps its way: steering at the
				// wall would choose the way back there, and with the nose held against the wall it never gets round to it.
				const float Lean = Going | (Normal ^ Wall);
				const float Angle = SlideAngle();
				const bool bSteers = FMath::Abs(In.Steer) > 0.2f && (Angle >= 90.f || FMath::Abs(Lean) < FMath::Sin(FMath::DegreesToRadians(Angle)));
				WallSide = bSteers ? FMath::Sign(In.Steer * Pushing) * FMath::Sign(R | (Normal ^ Wall)) : Lean >= 0 ? 1.f : -1.f;
			}
			const FVector Round = (Normal ^ Wall) * WallSide;
			Force += (Round * 13.f + Wall * 5.f) * (Metre * Mass * Contact);
			const float Yaw = FMath::Sign((Going ^ Round) | Normal) * 1.9f;
			Spin += Normal * ((Yaw - (Spin | Normal)) * FMath::Min(8.f * Dt, 1.f));
			Body.SetW(Spin);
		}
		else if (WallTime <= 0.f) WallSide = 0.f;

		if (SpinTime > 0.f)
		{
			// Fastest at first, easing out as the car comes round to face the way it slides.
			const float Yaw = SpinTurn * 2.f * SpinTime / FMath::Square(SpinLength);
			Spin += Normal * ((Yaw - (Spin | Normal)) * FMath::Min(16.f * Dt, 1.f));
			Body.SetW(Spin);
			Force -= FVector::VectorPlaneProject(Vel, Normal).GetSafeNormal() * (FMath::Min((float)Vel.Size() / Dt, 7.f * Metre) * Mass * Contact);
		}
		else if (State.bDrifting)
		{
			// Lean is how far the weight has swung over: 1 fully into a right slide, -1 fully into a left one. Changing sides moves
			// it slowly from one to the other, and it drives both the pull and the slide angle. So the car eases out of one slide,
			// passes through straight and builds up the next. Steering back halfway just turns it round from where it is.
			const bool bSwinging = FMath::Abs(DriftSide - DriftLean) > 0.02f;
			DriftLean = FMath::FInterpConstantTo(DriftLean, DriftSide, Dt, 2.f / FMath::Max(T.DriftSwitchSeconds, 0.05f));
			const float Side = DriftLean >= 0.f ? 1.f : -1.f, Weight = FMath::Abs(DriftLean);
			const float Into = In.Steer * DriftSide; // 1 steers into the turn, -1 counter-steers
			const float WantSlip = T.DriftAngle * (Into > 0 ? 0.68f + 0.32f * Into : 0.68f + 0.46f * Into);
			const FVector Dir = FVector::VectorPlaneProject(Vel, Normal).GetSafeNormal();
			const float Flat = FMath::Max((float)Vel.Size(), 5.f * Metre);
			// The path curves less hard as the slide slows down, so the car turns at the same pace in a tighter bend.
			const float Curve = T.DriftTurn * Metre * FMath::Clamp(Flat / (T.TopSpeed * Metre), 0.6f, 1.f) * FMath::Lerp(Mix.Grip, 1.f, 0.5f) * (Into > 0 ? 0.62f + 0.38f * Into : 0.62f + 0.5f * Into);
			const FVector Inward = (Normal ^ Dir) * Side;
			// Ease the pull in as the slide builds, so it starts with a swing rather than a jerk.
			const float Slide = -State.SlipAngle * Side;
			Force += Inward * (Curve * Weight * FMath::Clamp(0.35f + Slide / T.DriftAngle, 0.35f, 1.f) * Mass * Contact);
			// Turn with the path, plus whatever is needed to hold the angle.
			const float Yaw = Side * (Curve * Weight / Flat + FMath::Clamp((WantSlip * Weight - Slide) * T.DriftSnap, -2.4f, 2.8f));
			Spin += Normal * ((Yaw - (Spin | Normal)) * FMath::Min(9.f * Dt, 1.f));
			Body.SetW(Spin);
			// Space is the brake here too: the slide scrubs speed off, quickly at first, down to a pace the gas can hold for as
			// long as you like. Without gas it keeps slowing, and boost pushes through it. Swinging across costs little extra.
			const float Hold = (State.bBoosting ? T.TopSpeed : In.Throttle > 0.02f ? T.DriftHoldSpeed * FMath::Lerp(1.f, Mix.TopSpeed, 0.5f) : 3.f) * Through * Metre;
			const float Slow = In.Throttle < -0.02f ? T.BrakeAccel * Metre : FMath::Min((Flat - Hold) * T.DriftBrake, T.HandbrakeAccel * Metre) * (Flat > Hold ? T.SpaceBrake : 1.f) * (bSwinging ? 0.4f : 1.f);
			Force += Dir * (FMath::Clamp(-Slow, -T.BrakeAccel * T.SpaceBrake * Metre, (State.bBoosting ? T.BoostAccel : T.EngineAccel * 0.75f) * Metre) * Mass * Contact);
			// Swinging across counts too, so weaving left and right keeps the boost coming.
			AddBoost((bSwinging ? 1.f : FMath::Clamp((Slide - 10.f) / 16.f, 0.f, 1.f)) * T.DriftBoostPerSecond * BoostGain * Dt);
		}
		else
		{
			// ---- Sideways grip, per axle
			const float Limit = GripNow(T) * Metre * Mix.Grip;
			for (int32 A = 0; A < 2; ++A)
			{
				const FBuggyWheelState& L = State.Wheels[A * 2];
				const FBuggyWheelState& Rt = State.Wheels[A * 2 + 1];
				const float Share = 0.25f * ((L.bGrounded ? 1 : 0) + (Rt.bGrounded ? 1 : 0));
				if (Share <= 0.f) continue;
				const FVector Axle = Pos + Rot.RotateVector((Mounts[A * 2] + Mounts[A * 2 + 1]) * 0.5f);
				// Front wheels turned into a wall the car rubs along push the nose into it, and their grip then brakes the car to walking pace.
				const bool bAlongWall = bWallFreesWheels && WallTime > 0.f && !Wall.IsZero() && (WallNormal | Normal) < 0.5f;
				const FVector Side = A == 0 ? R.RotateAngleAxis(bAlongWall ? 0.f : State.SteerAngle, Normal) : R;
				const float Slip = (Vel + (Spin ^ (Axle - Com))) | Side;
				const float Accel = FMath::Clamp(-Slip * T.GripStiffness, -Limit, Limit);
				const FVector Tyre = Side * (Accel * Mass * Share);
				Force += Tyre;
				FVector Arm = Axle - Com;
				const float Below = Arm | Normal;
				Arm -= Normal * Below;
				Torque += (Arm + Normal * (Below * T.LeanAmount)) ^ Tyre;
			}
			// Leaving a drift swings the speed round to where the nose points instead of scrubbing it off.
			if (DriftExit > 0.f && Vf > 4.f * Metre)
			{
				const FVector Along = FVector::VectorPlaneProject(Vel, Normal);
				const FVector Rest = Vel - Along;
				const FVector Turned = FMath::Lerp(Along.GetSafeNormal(), F, FMath::Min(8.f * Dt, 1.f)).GetSafeNormal() * Along.Size();
				Vel = Turned + Rest;
				SetSpeed();
			}
			// Swing the nose to follow the steering, never faster than the grip can hold.
			const float Round = Vf * FMath::Tan(FMath::DegreesToRadians(State.SteerAngle)) / FMath::Abs(Mounts[0].X - Mounts[2].X);
			const float Hold = Limit / FMath::Max(FMath::Abs(Vf), 3.f * Metre);
			const float WantYaw = FMath::Clamp(Round, -Hold, Hold) + Guide;
			if (WallTime <= 0.f) Spin += Normal * ((WantYaw - (Spin | Normal)) * FMath::Min(T.TurnIn * Contact * Dt, 1.f));
			Body.SetW(Spin);
		}
	}
	else
	{
		State.bDrifting = false;
		DriftExit = 0.f;
		State.SlipAngle = 0.f;
		if (State.bBoosting && bPushInAir)
		{
			// Like a rocket: wherever the nose points, up to the same top speed as on the ground. Even a heavy car has to beat gravity.
			const float Push = FMath::Max(T.BoostAccel, T.Gravity * 1.7f) * T.BoostAir, Climb = FMath::Max((float)Fwd.Z, 0.f);
			// Straight up it gets less far, and high above the ground it runs out of breath. Nobody should leave the island by accident.
			const float Cap = T.BoostTopSpeed * (1.f - 0.4f * Climb) * Metre, Breath = 1.f - Climb * FMath::Clamp((HighUp - 18.f) / 14.f, 0.f, 1.f);
			Force += Fwd * (Push * Metre * Mass * Breath * FMath::Clamp((Cap - float(Vel | Fwd)) / (6.f * Metre), 0.f, 1.f));
		}
	}
	if (bFly)
	{
		// Like a plane on rails: hold the height, push along the nose, and turn the flight with the steering.
		const float Rise = FMath::Clamp((FlyZ - (float)Pos.Z) * 5.f - (float)Vel.Z * 3.2f, -16.f * Metre, 30.f * Metre);
		Force.Z += (Rise + G) * Mass;
		if (Grounded == 0)
		{
			const FVector Nose = FVector(Fwd.X, Fwd.Y, 0).GetSafeNormal().RotateAngleAxis(In.Steer * 50.f, FVector::UpVector);
			const FVector Want = Nose * ((In.Throttle < -0.1f ? 0.35f : 1.f) * (State.bBoosting ? 30.f : 23.f) * Metre);
			Force += FVector(Want.X - Vel.X, Want.Y - Vel.Y, 0) * (1.6f * Mass);
		}
	}

	else if (Place.bFloat)
	{
		// No gravity: it goes up to its height and drifts. Gas and boost push it slowly the way the nose and the steering point.
		const float Rise = FMath::Clamp((Place.FloatZ - (float)Pos.Z) * 1.6f - (float)Vel.Z * 2.4f, -12.f * Metre, 16.f * Metre);
		Force.Z += (Rise + G) * Mass;
		if (Grounded == 0 && (FMath::Abs(In.Throttle) > 0.1f || State.bBoosting))
		{
			const FVector Nose = FVector(Fwd.X, Fwd.Y, 0).GetSafeNormal().RotateAngleAxis(In.Steer * 50.f, FVector::UpVector);
			const FVector Want = Nose * ((State.bBoosting ? 22.f : 14.f * In.Throttle) * Metre);
			Force += FVector(Want.X - Vel.X, Want.Y - Vel.Y, 0) * (0.8f * Mass);
		}
	}

	// ---- Tipping over sideways. With one side up on a bank or thrown up by a bump, look a moment ahead at where the roll is
	// going. A lean is fine and stays loose; past that the roll is slowed and turned round, harder the further it goes.
	// Flips turn about the car's side axis, so this never touches them.
	const float Guard = T.RollGuard * FMath::Clamp((10.f - T.TipEase) / 7.f, 0.f, 1.4f);
	if (Guard > 0.f && !(Grounded == 0 && bTrickHeld))
	{
		// On a slope the ground counts as level, as long as enough wheels stand on it to know.
		const FVector Level = Grounded >= 3 ? Normal : Grounded ? (Normal + FVector::UpVector).GetSafeNormal() : FVector::UpVector;
		if ((Up | Level) > 0.f)
		{
			const float Lean = FMath::Asin(FMath::Clamp(float(Rot.GetRightVector() | Level), -1.f, 1.f)), Rolling = Spin | Fwd;
			const float Free = FMath::DegreesToRadians(FMath::Max(T.FreeLean + (T.TipEase - 3.f) * 4.f, 4.f)), Soon = Lean + Rolling * 0.16f;
			const float Over = FMath::Abs(Soon) - Free;
			if (Over > 0.f)
			{
				const float Side = FMath::Sign(Soon), Want = -Side * FMath::Min(Over * 4.f, 3.2f);
				if ((Rolling - Want) * Side > 0.f)
				{
					Spin += Fwd * ((Want - Rolling) * FMath::Min(Guard * FMath::Min(5.f + Over * 26.f, 24.f) * Dt, 1.f));
					Body.SetW(Spin);
				}
			}
		}
	}

	// ---- Jumps and landings
	LandGrace = FMath::Max(LandGrace - Dt, 0.f);
	SinceLanding = FMath::Min(SinceLanding + Dt, 100.f);
	if (Grounded == 0)
	{
		if (!bAirborne)
		{
			ClearAir();
			bAirborne = true;
			Takeoff = Pos;
			EtaCountdown = 0;
		}
		if (bScraped)
		{
			// The body hit something. Tumbling along the ground doesn't count as air or tricks.
			State.AirTime = State.AirFlips = State.AirSpins = 0.f;
			bBailed = true;
		}
		State.AirTime += Dt;
		ClimbSpeed = Vel.Z;
		Air(Dt, Body, In, T);
	}
	else if (bAirborne)
	{
		if (LandGrace <= 0.f && State.AirTime > 0.f) LandGrace = 0.22f;
		const bool bUpright = (Up | Normal) > 0.55f;
		if (Grounded >= 3 || LandGrace <= Dt * 1.5f)
		{
			FBuggyLanding L;
			L.AirTime = State.AirTime;
			L.Distance = float(FVector::Dist2D(Takeoff, Pos) / Metre);
			L.Impact = FMath::Max(-ClimbSpeed, 0.f) / Metre;
			L.Flips = State.AirFlips;
			L.Spins = State.AirSpins;
			L.bClean = bUpright && !bBailed;
			L.bTrickHeld = bTrickHeld;
			ClearAir();
			if (L.AirTime > T.LandingMinAir) SinceLanding = 0.f;
			Landings.Add(L);
		}
	}

	Body.AddForce(Force);
	Body.AddTorque(Torque);

	for (int32 i = 0; i < 4; ++i)
	{
		FBuggyWheelState& W = State.Wheels[i];
		const float Free = In.Throttle * 40.f + (State.bBoosting ? 30.f : 0.f);
		const float Want = W.bGrounded ? FlatSpeed / Radii[i] : Free;
		W.SpinSpeed = Approach(W.SpinSpeed, Want, W.bGrounded ? 25.f : 2.5f, Dt);
	}
	bScraped = false;
	State.Velocity = bBelt ? Vel + Place.Carry : Vel;
	State.AngularVelocity = Spin;
}

void FBuggySim::Air(float Dt, Chaos::FRigidBodyHandle_Internal& Body, const FBuggyInput& In, const UBuggyTuning& T)
{
	const FQuat Rot = Body.R();
	const FVector Pos = Body.X(), Vel = Body.V();
	FVector Spin = Body.W();
	const FVector Right = Rot.GetRightVector(), Up = Rot.GetUpVector();

	// Look along the flight path a few times a second for where and when the car will land.
	if (--EtaCountdown <= 0)
	{
		EtaCountdown = 6;
		GroundEta = 10.f;
		EtaNormal = FVector::UpVector;
		FCollisionQueryParams Query(SCENE_QUERY_STAT(BuggyLanding), true, Self);
		Query.AddIgnoredActors(Others);
		FHitResult Below;
		State.HighUp = HighUp = World->LineTraceSingleByChannel(Below, Pos, Pos - FVector(0, 0, 10000), ECC_Vehicle, Query) ? Below.Distance / Metre : 100.f;
		FVector From = Pos;
		for (float Time = 0.f; Time < 3.6f; Time += 0.12f)
		{
			const float Next = Time + 0.12f;
			const FVector To = Pos + Vel * Next - FVector(0, 0, 0.5f * T.Gravity * AirGravity * Place.AirGravity * Metre * Next * Next);
			FHitResult Hit;
			if (World->LineTraceSingleByChannel(Hit, From, To - FVector(0, 0, 60), ECC_Vehicle, Query))
			{
				GroundEta = Time + 0.12f * Hit.Time;
				if (Hit.ImpactNormal.Z > 0.5f) EtaNormal = Hit.ImpactNormal;
				break;
			}
			From = To;
		}
	}
	GroundEta -= Dt;

	// ---- Flips, as in Hill Climb Racing: gas turns the car forward, reverse backward, also when the key was down since the ground.
	// Everybody holds the gas while driving, so a turn only starts when the flight is long enough to finish it. From then on the
	// speed is matched to the time that is left. After the last turn that fits, the car levels out, whatever is pressed.
	const float Gas = FMath::Abs(In.Throttle) > 0.25f ? FMath::Sign(In.Throttle) * (T.bGasFlipsForward ? 1.f : -1.f) : 0.f;
	const float Rolling = FMath::Abs(float(Spin | Right));
	bool bFlip = false;
	float FlipSpeed = 0.f;
	const float MinAir = FMath::Max(T.FlipMinAir, Place.FlipMinAir);
	if (Gas != 0.f && !bBailed && !bFly && !Place.bFloat && State.AirTime + GroundEta >= MinAir)
	{
		const float Turned = State.AirFlips * Gas, Done = FMath::FloorToFloat(Turned + 0.04f), Part = Turned - Done;
		const float Left = (1.f - Part) * 2.f * PI, Time = FMath::Max(GroundEta - 0.2f, 0.04f);
		const float First = FMath::Max(T.FlipRate, 2.f * PI / FMath::Max(MinAir - 0.2f, 0.3f) * 1.04f), More = T.FlipRate * 1.45f;
		// Busy means in the middle of a turn that started, not merely tilted: a nose that is down a bit must not begin one that no longer fits.
		const bool bBusy = (Part > 0.08f && (bTrickHeld || !bOnlyWhatFits)) || (Done <= 0.f && float(Spin | Right) * Gas > 0.4f && Left / Time < First * 1.25f), bStarts = Left / Time <= (Done > 0.f ? More : First), bAnother = (Left + 2.f * PI) / Time <= More;
		// The last stretch belongs to the levelling below, which matches the ground, unless another turn follows.
		bFlip = bBusy ? Left > 1.25f || bAnother : bStarts;
		FlipSpeed = FMath::Clamp((bAnother ? Left + 2.f * PI : Left) / Time, T.FlipRate, FMath::Max(T.FlipRate, 7.5f));
	}
	bTrickHeld = bFlip;
	bHurry = bFlip && FlipSpeed > T.FlipRate * 1.45f;
	if (bFlip)
	{
		// It eases in by itself. The other key stops a turn quicker than it built up.
		const float Now = Spin | Right, Goal = Gas * FlipSpeed, Build = (Goal * Now < 0.f ? T.FlipStop : T.FlipBuild) * Dt;
		Spin = Right * (Now + FMath::Clamp(Goal - Now, -Build, Build)) + (Spin - Right * Now) * FMath::Exp(-5.f * Dt);
	}
	else
	{
		// Bring the car round to match the ground it is about to meet, nose along the flight path.
		const FVector FlatVel(Vel.X, Vel.Y, 0);
		const FVector Heading = FlatVel.Size() > 3.f * Metre ? FlatVel.GetSafeNormal() : Rot.GetForwardVector();
		const float Blend = FMath::Clamp(1.f - (GroundEta - 0.15f) / 0.9f, 0.f, 1.f);
		const FVector WantUp = FMath::Lerp(FVector::UpVector, EtaNormal, Blend).GetSafeNormal();
		FQuat Target = FRotationMatrix::MakeFromZX(WantUp, Heading).ToQuat();
		// Before the landing takes over, let the nose follow the arc of the jump a little, and let the player lean.
		const float Arc = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Vel.Z, FMath::Max(FlatVel.Size(), 5.f * Metre))), -30.f, 30.f);
		float Lean = (Arc * 0.55f) * (1.f - Blend);
		// While boosting, the nose stays with the flight, up or down, instead of levelling out. The landing still takes over in time.
		const bool bRocket = State.bBoosting && T.BoostAir > 0.f;
		// Reverse pulls the nose up, also when the jump is too short for a flip.
		if (bRocket && In.Throttle < -0.25f) Lean = 72.f * (1.f - Blend);
		else if (bRocket) Lean = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(Vel.Z, FMath::Max(FlatVel.Size(), 2.f * Metre))), -65.f, 75.f) * (1.f - Blend);
		Target = Target * FQuat(FRotator(Lean, 0, 0));

		FQuat Delta = Target * Rot.Inverse();
		if (Delta.W < 0) Delta = FQuat(-Delta.X, -Delta.Y, -Delta.Z, -Delta.W);
		FVector Axis; double Angle;
		Delta.ToAxisAndAngle(Axis, Angle);
		// Past the halfway point of a flip, carry on the way it was already turning.
		if (Angle > 2.3 && Rolling > 1.5f && (Axis | (Right * FMath::Sign(Spin | Right))) < 0.0) { Axis = -Axis; Angle = 2.0 * PI - Angle; }
		// Turn faster when there is little time left, but never so fast that it looks like a snap.
		const float Hurry = FMath::Clamp(Angle / FMath::Max(GroundEta, 0.12f), 0.f, T.RightingRate * 1.7f);
		const float Calm = bRocket && In.Throttle >= -0.25f ? FMath::Lerp(0.35f, 1.f, Blend) : 1.f;
		const float Rate = FMath::Max(FMath::Min((float)Angle * 3.2f, T.RightingRate) * Calm, Hurry * 0.8f);
		const FVector Want = Axis * FMath::Min(Rate, (float)Angle * 9.f) + FVector(0, 0, In.Steer * T.AirLean * T.AirSteer);
		Spin += (Want - Spin) * FMath::Min(6.f * Dt, 1.f);
	}
	Body.SetW(Spin);
	if (!bBailed && FMath::Abs(In.Steer) > 0.1f) Body.SetV(Vel.RotateAngleAxis(FMath::RadiansToDegrees(In.Steer * T.AirTurn * T.AirSteer * Dt), FVector::UpVector));

	State.AirFlips += (Spin | Right) * Dt / (2.f * PI);
	State.AirSpins += (Spin | Up) * Dt / (2.f * PI);
}
