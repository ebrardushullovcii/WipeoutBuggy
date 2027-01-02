#pragma once
// Two-thumb phone driver for the headless harness.
// Drives the game's own STouchControls (Touch->Finger, Touch->Soften, Touch->Drive, Touch->Buttons,
// Touch->StickHome, Touch->Reach) rather than copying touch math, while modeling human reaction latency,
// imprecise thumb direction, finite glass slide speed, occasional thumb lifts/slide-offs, and a single
// right thumb that presses one button (Boost, Drift, Item1/Grandpa, Item2/Goat) at a time and slides between boost and drift to hold both.

#include "BuggyPawn.h"
#include "Fingers.h"
#include "Items.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TouchControls.h"
#include <deque>

struct FThumbProfile
{
	FString Name;
	// Reaction delay from seeing a steering/button change to moving thumbs (seconds).
	float ReactionSec = 0.25f;
	// Correlated left-thumb position jitter on the fixed stick (sheet pixels; Reach = 135 px).
	float SteerNoisePx = 26.f;
	// Correlated left-thumb angular imprecision (degrees).
	float SteerAngleDeg = 12.f;
	// Maximum speed the left thumb slides across the glass (sheet px/s).
	float SlideSpeedPx = 1500.f;
	// Rate per second of brief left-thumb lifts to re-center during hard turning.
	float LiftRate = 0.07f;
	// Duration the left thumb stays off the glass during a lift / reposition (seconds).
	float LiftSec = 0.32f;
	// Chance on a sudden hard steering reversal that the thumb slides off / loses stick grip.
	float SlideOffProb = 0.14f;
	// Scatter (sheet px) around StickHome() when re-touching after a lift.
	float RelandErrPx = 40.f;
	// Travel time (seconds) for the single right thumb to lift off one button and press another.
	float BtnSwitchSec = 0.14f;
	// Chance a rushed right-thumb press misses the button catch radius and needs a quick retry.
	float BtnMissProb = 0.06f;
	// Extra delay (seconds) recognizing takeoff before pushing stick up/down to flip.
	float FlipReactExtraSec = 0.08f;

	static FThumbProfile Preset(const FString& Kind)
	{
		FThumbProfile P;
		P.Name = Kind.IsEmpty() ? TEXT("normal") : Kind;
		if (Kind == TEXT("good") || Kind == TEXT("better"))
		{
			P.ReactionSec = 0.20f;
			P.SteerNoisePx = 14.f;
			P.SteerAngleDeg = 6.f;
			P.SlideSpeedPx = 2200.f;
			P.LiftRate = 0.03f;
			P.LiftSec = 0.22f;
			P.SlideOffProb = 0.05f;
			P.RelandErrPx = 22.f;
			P.BtnSwitchSec = 0.095f;
			P.BtnMissProb = 0.02f;
			P.FlipReactExtraSec = 0.04f;
		}
		else if (Kind == TEXT("clumsy") || Kind == TEXT("clumsier"))
		{
			P.ReactionSec = 0.32f;
			P.SteerNoisePx = 42.f;
			P.SteerAngleDeg = 20.f;
			P.SlideSpeedPx = 1050.f;
			P.LiftRate = 0.14f;
			P.LiftSec = 0.48f;
			P.SlideOffProb = 0.26f;
			P.RelandErrPx = 68.f;
			P.BtnSwitchSec = 0.21f;
			P.BtnMissProb = 0.14f;
			P.FlipReactExtraSec = 0.14f;
		}
		return P;
	}
};

struct FThumbDriver
{
	bool bActive = false;
	FThumbProfile Profile;
	FRandomStream Dice;

	struct FSample
	{
		double Time = 0.0;
		FBuggyInput Ideal;
		int32 WantItem = INDEX_NONE;
		bool bAirborne = false;
	};
	std::deque<FSample> Queue;

	// Left thumb state (finger index 0, fixed stick at bottom-left).
	bool bLeftDown = false;
	FVector2f LeftPos = FVector2f::ZeroVector;
	FVector2f NoisePos = FVector2f::ZeroVector;
	float NoiseAngleRad = 0.f;
	float LiftLeft = 0.f;
	float PrevIdealSteer = 0.f;
	float ReversalCooldown = 0.f;
	float FlipAirTimer = 0.f;
	bool bWasAirborne = false;

	// Right thumb state (finger index 1, single button at a time).
	bool bRightDown = false;
	EAct RightAct = EAct::Count;
	FVector2f RightPos = FVector2f::ZeroVector;
	float SwitchWait = 0.f;
	EAct PendingAct = EAct::Count;
	float ItemHoldLeft = 0.f;
	float MissRetryLeft = 0.f;

	// Telemetry counters (exported to round JSON).
	int32 Lifts = 0;
	int32 SlideOffs = 0;
	int32 RelandMisses = 0;
	int32 BtnMisses = 0;
	int32 BtnSwitches = 0;
	double BlockedBoostWhileDriftSec = 0.0;
	double BlockedDriveWhileItemSec = 0.0;

	void Init(int32 Seed, const FThumbProfile& InProfile, ARoundController* Ctrl)
	{
		bActive = true;
		Profile = InProfile;
		Dice.Initialize(int32(uint32(Seed) * 31337u + 17u));
		Queue.clear();
		bLeftDown = bRightDown = false;
		RightAct = PendingAct = EAct::Count;
		NoisePos = FVector2f::ZeroVector;
		NoiseAngleRad = 0.f;
		LiftLeft = ReversalCooldown = FlipAirTimer = SwitchWait = ItemHoldLeft = MissRetryLeft = 0.f;
		PrevIdealSteer = 0.f;
		bWasAirborne = false;
		Lifts = SlideOffs = RelandMisses = BtnMisses = BtnSwitches = 0;
		BlockedBoostWhileDriftSec = BlockedDriveWhileItemSec = 0.0;

		if (Ctrl && Ctrl->Touch.IsValid())
		{
			STouchControls& T = *Ctrl->Touch;
			// Match iPhone 16 Pro Max landscape layout sheet from TouchControls.cpp:187.
			T.W = 2346.f;
			T.H = 1080.f;
			T.Scale = 1.f;
			T.LetGo();
			T.Show(STouchControls::EMode::Drive);
			LeftPos = T.StickHome();
		}
	}

	float RandNormal()
	{
		// Box-Muller using ThumbDriver's own seeded stream (never touches game dice).
		const float U1 = FMath::Max(Dice.FRand(), 1e-6f);
		const float U2 = Dice.FRand();
		return FMath::Sqrt(-2.f * FMath::Loge(U1)) * FMath::Cos(2.f * PI * U2);
	}

	static int32 DecideItemSlot(ARoundGame* Game, ABuggyPawn* Car, const bool UseItem[AItemThrower::Slots])
	{
		if (!Game || !Car) return INDEX_NONE;
		AItemThrower* T = Game->Items();
		if (!T || (!UseItem[0] && !UseItem[1]) || Game->Phase != ERoundPhase::Fighting || !T->MayThrow() || T->IsHeld()) return INDEX_NONE;
		const FVector C = Car->GetActorLocation();
		const FVector2f CarFlat(C.X, C.Y);
		for (int32 Slot = 0; Slot < AItemThrower::Slots; ++Slot)
		{
			if (!UseItem[Slot] || T->Left(Slot) <= 0) continue;
			bool bWant = false;
			if (Slot == 0)
			{
				int32 NearCar = 0, Urgent = 0;
				for (const FSurfer& S : Game->Surfers->Surfers)
				{
					if (S.bDead || S.bOurs) continue;
					if (FVector2f::DistSquared(S.Flat(), CarFlat) < FMath::Square(2800.f)) ++NearCar;
					if (S.Left < 40.f) ++Urgent;
				}
				bWant = NearCar >= AItemThrower::SleepsBelow || (Urgent > 0 && Game->Surfers->Alive() >= AItemThrower::SleepsBelow);
			}
			else
			{
				int32 Ground = 0;
				float Closest = MAX_flt;
				for (const FSurfer& S : Game->Surfers->Surfers)
				{
					if (S.bDead || S.bOurs || S.bUnder || S.Info->bHuntsCar || S.Info->bFlies) continue;
					++Ground;
					Closest = FMath::Min(Closest, S.Left);
				}
				bWant = Ground >= 4 && Closest < 180.f;
			}
			if (bWant) return Slot;
		}
		return INDEX_NONE;
	}

	void TickTouchTimers(STouchControls& T, float Dt)
	{
		// Keep TouchControls layout dimensions & quick-tap throw release active without overwriting W/H via stub FGeometry.
		T.W = 2346.f;
		T.H = 1080.f;
		T.Scale = 1.f;
		if (T.ThrowKey.IsValid())
		{
			T.ThrowWait += Dt;
			const ARoundController* C = T.InRound();
			const AItemThrower* Items = C && C->GetRound() ? C->GetRound()->Items() : nullptr;
			if (!Items || !Items->IsHeld() || Items->IsAiming() || T.ThrowWait > .8f)
			{
				const FKey K = T.ThrowKey;
				T.ThrowKey = FKey();
				T.Send(K, false);
			}
		}
		T.Soften(Dt);
	}

	void Step(float Dt, double Now, const FBuggyInput& Ideal, ARoundController* Ctrl, ARoundGame* Game, ABuggyPawn* Car, const bool UseItem[AItemThrower::Slots])
	{
		if (!bActive || !Ctrl || !Ctrl->Touch.IsValid() || !Game || !Car || Dt <= 0.f) return;
		STouchControls& T = *Ctrl->Touch;
		T.W = 2346.f;
		T.H = 1080.f;
		T.Scale = 1.f;
		if (T.Mode() != STouchControls::EMode::Drive) T.Show(STouchControls::EMode::Drive);

		const FBuggyState& St = Car->GetState();
		const bool bAirNow = St.GroundedWheels == 0;
		const int32 WantItemNow = DecideItemSlot(Game, Car, UseItem);

		// 1. Reaction-time delay buffer (200-300 ms human latency).
		Queue.push_back({ Now, Ideal, WantItemNow, bAirNow });
		FSample Delayed = Queue.front();
		const double Cutoff = Now - double(Profile.ReactionSec);
		while (Queue.size() > 1 && Queue[1].Time <= Cutoff) Queue.pop_front();
		Delayed = Queue.front();

		// 2. Smooth correlated hand imprecision (Ornstein-Uhlenbeck, tau = 0.25 s).
		const float Tau = 0.25f;
		const float Alpha = FMath::Exp(-Dt / Tau);
		const float SigmaStep = FMath::Sqrt(FMath::Max(1.f - Alpha * Alpha, 0.f));
		NoisePos.X = NoisePos.X * Alpha + RandNormal() * Profile.SteerNoisePx * SigmaStep;
		NoisePos.Y = NoisePos.Y * Alpha + RandNormal() * (Profile.SteerNoisePx * 0.7f) * SigmaStep;
		NoiseAngleRad = NoiseAngleRad * Alpha + RandNormal() * FMath::DegreesToRadians(Profile.SteerAngleDeg) * SigmaStep;

		// 3. Left thumb on fixed stick at bottom-left (finger 0).
		const FVector2f Home = T.StickHome();
		const float Reach = FMath::Max(T.Reach(), 1.f);
		ReversalCooldown = FMath::Max(0.f, ReversalCooldown - Dt);

		// Detect sharp steering reversal (~0.1-0.25s snap across center) or prolonged hard lock -> occasional slide-off or lift.
		const float SteerDelta = FMath::Abs(Delayed.Ideal.Steer - PrevIdealSteer);
		PrevIdealSteer += (Delayed.Ideal.Steer - PrevIdealSteer) * FMath::Min(Dt * 4.f, 1.f);
		if (bLeftDown && LiftLeft <= 0.f)
		{
			if (ReversalCooldown <= 0.f && SteerDelta > 1.20f && FMath::Abs(Delayed.Ideal.Steer) > 0.75f)
			{
				ReversalCooldown = 2.5f;
				if (Dice.FRand() < Profile.SlideOffProb)
				{
					// Thumb slides past stick edge / loses grip, then lifts to re-center.
					LiftLeft = Profile.LiftSec * (0.85f + 0.3f * Dice.FRand());
					++SlideOffs;
					T.Finger(0, ETouchType::Ended, LeftPos * T.Scale);
					bLeftDown = false;
				}
			}
			else if (FMath::Abs(Delayed.Ideal.Steer) > 0.35f && Dice.FRand() < Profile.LiftRate * Dt)
			{
				LiftLeft = Profile.LiftSec * (0.75f + 0.5f * Dice.FRand());
				++Lifts;
				T.Finger(0, ETouchType::Ended, LeftPos * T.Scale);
				bLeftDown = false;
			}
		}

		if (LiftLeft > 0.f)
		{
			LiftLeft -= Dt;
			if (LiftLeft <= 0.f)
			{
				// Re-touch near StickHome() with human landing scatter.
				// TouchControls::SteersAt() decides whether the landing actually catches the fixed stick.
				const FVector2f Land = Home + FVector2f(RandNormal() * Profile.RelandErrPx, RandNormal() * Profile.RelandErrPx);
				LeftPos = FVector2f(FMath::Clamp(Land.X, 4.f * STouchControls::Mm, T.W * 0.48f), FMath::Clamp(Land.Y, T.H * 0.35f, T.H - 20.f));
				T.Finger(0, ETouchType::Began, LeftPos * T.Scale);
				bLeftDown = true;
				const auto* F = T.Down.Find(0);
				if (!F || F->What != STouchControls::FFinger::Stick)
				{
					++RelandMisses;
					// Notice miss after reaction delay and lift to retry.
					LiftLeft = Profile.ReactionSec;
					T.Finger(0, ETouchType::Ended, LeftPos * T.Scale);
					bLeftDown = false;
				}
			}
		}
		else
		{
			// Track airborne time for extra human flip hesitation.
			if (bAirNow) FlipAirTimer += Dt;
			else FlipAirTimer = 0.f;
			bWasAirborne = bAirNow;

			// Compute desired stick vector in sheet coordinates relative to Home.
			// Note: TouchControls::Drive() uses Pull.Y = -((Soft.Y - Home.Y) / Reach),
			// so negative screen Y = up (front flip), positive screen Y = down (brake past BrakeFrom=0.6).
			float TargetX = FMath::Clamp(Delayed.Ideal.Steer, -1.f, 1.f) * Reach;
			float TargetY = 0.f;
			if (bAirNow && St.AirTime > 0.12f)
			{
				const bool bWantFlip = FMath::Abs(Delayed.Ideal.Throttle) > 0.45f && FlipAirTimer >= Profile.ReactionSec + Profile.FlipReactExtraSec;
				TargetY = bWantFlip ? -FMath::Sign(Delayed.Ideal.Throttle) * 0.82f * Reach : 0.f;
			}
			else if (Delayed.Ideal.Throttle < -0.25f)
			{
				// Braking pulls down past BrakeFrom (0.6).
				TargetY = 0.82f * Reach;
			}

			// Rotate target direction by correlated angular error and add XY hand jitter.
			const float CosA = FMath::Cos(NoiseAngleRad), SinA = FMath::Sin(NoiseAngleRad);
			const FVector2f Rotated(TargetX * CosA - TargetY * SinA, TargetX * SinA + TargetY * CosA);
			const FVector2f Aim = Home + (Rotated + NoisePos).GetClampedToMaxSize(Reach * 1.15f);

			if (!bLeftDown)
			{
				LeftPos = Home + FVector2f(RandNormal() * Profile.RelandErrPx * 0.5f, RandNormal() * Profile.RelandErrPx * 0.5f);
				T.Finger(0, ETouchType::Began, LeftPos * T.Scale);
				bLeftDown = true;
			}
			else
			{
				const FVector2f Delta = Aim - LeftPos;
				const float Dist = Delta.Size();
				const float MaxMove = Profile.SlideSpeedPx * Dt;
				if (Dist > MaxMove && Dist > 1e-4f) LeftPos += Delta * (MaxMove / Dist);
				else LeftPos = Aim;
				T.Finger(0, ETouchType::Moved, LeftPos * T.Scale);
			}
		}

		// 4. Right thumb: ONE button at a time (Boost, Drift, Item1/Grandpa, Item2/Goat), finger index 1.
		// Boost and drift lie beside each other. A thumb that slides from one to the other holds both (STouchControls::FFinger::Also), as the game's own hint says.
		const bool bBoth = Delayed.Ideal.bBoost && Delayed.Ideal.bDrift;
		const bool bOnPair = bRightDown && (RightAct == EAct::Boost || RightAct == EAct::Drift);
		// Track when keyboard-like intent wanted boost+drift and didn't have both yet, or boost/drift during an item throw.
		if (bBoth && !(T.IsDown(EAct::Boost) && T.IsDown(EAct::Drift))) BlockedBoostWhileDriftSec += Dt;
		if ((Delayed.Ideal.bBoost || Delayed.Ideal.bDrift) && Delayed.WantItem != INDEX_NONE) BlockedDriveWhileItemSec += Dt;

		EAct WantAct = EAct::Count;
		if (ItemHoldLeft > 0.f)
		{
			ItemHoldLeft -= Dt;
			WantAct = RightAct;
		}
		else if (Delayed.WantItem == 0) WantAct = EAct::Item1;
		else if (Delayed.WantItem == 1) WantAct = EAct::Item2;
		else if (bBoth) WantAct = bOnPair ? RightAct : EAct::Boost;
		else if (Delayed.Ideal.bDrift) WantAct = EAct::Drift;
		else if (Delayed.Ideal.bBoost) WantAct = EAct::Boost;

		// Find real button positions from STouchControls::Buttons().
		const TArray<STouchControls::FButton> Btns = T.Buttons();
		const auto FindBtn = [&Btns](EAct A) -> const STouchControls::FButton*
		{
			for (const STouchControls::FButton& B : Btns) if (B.Act == A) return &B;
			return nullptr;
		};

		if (MissRetryLeft > 0.f)
		{
			MissRetryLeft -= Dt;
			if (bRightDown)
			{
				T.Finger(1, ETouchType::Ended, RightPos * T.Scale);
				bRightDown = false;
				RightAct = EAct::Count;
			}
		}
		else if (SwitchWait > 0.f)
		{
			SwitchWait -= Dt;
			if (SwitchWait <= 0.f && PendingAct != EAct::Count)
			{
				if (const STouchControls::FButton* B = FindBtn(PendingAct))
				{
					// Press button (occasionally mis-tapping just outside the catch radius on rushed presses).
					if (Dice.FRand() < Profile.BtnMissProb)
					{
						++BtnMisses;
						const float Ang = Dice.FRand() * 2.f * PI;
						const float MissDist = B->R + 2.6f * STouchControls::Mm;
						RightPos = B->At + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * MissDist;
						T.Finger(1, ETouchType::Began, RightPos * T.Scale);
						T.Finger(1, ETouchType::Ended, RightPos * T.Scale);
						bRightDown = false;
						RightAct = EAct::Count;
						MissRetryLeft = 0.16f;
					}
					else
					{
						RightPos = B->At + FVector2f(RandNormal() * 14.f, RandNormal() * 14.f + 1.2f * STouchControls::Mm);
						T.Finger(1, ETouchType::Began, RightPos * T.Scale);
						bRightDown = true;
						RightAct = PendingAct;
						if (RightAct == EAct::Item1 || RightAct == EAct::Item2) ItemHoldLeft = 0.08f; // quick tap throws via STouchControls::ThrowKey
					}
				}
				PendingAct = EAct::Count;
			}
		}
		else if (WantAct != RightAct)
		{
			// Must release current button before moving the single right thumb to another button.
			if (bRightDown)
			{
				T.Finger(1, ETouchType::Ended, RightPos * T.Scale);
				bRightDown = false;
				RightAct = EAct::Count;
			}
			if (WantAct != EAct::Count)
			{
				++BtnSwitches;
				PendingAct = WantAct;
				SwitchWait = Profile.BtnSwitchSec * (0.8f + 0.4f * Dice.FRand());
			}
		}

		// A held boost or drift slides over to the other one while both are wanted, and back afterwards.
		if (bRightDown && (RightAct == EAct::Boost || RightAct == EAct::Drift))
			if (const STouchControls::FButton* B = FindBtn(!bBoth ? RightAct : RightAct == EAct::Boost ? EAct::Drift : EAct::Boost); B && FVector2f::Distance(RightPos, B->At) > B->R * .5f)
			{
				const FVector2f Way = B->At - RightPos;
				RightPos += Way * FMath::Min(Profile.SlideSpeedPx * Dt / FMath::Max(Way.Size(), 1.f), 1.f);
				T.Finger(1, ETouchType::Moved, RightPos * T.Scale);
			}

		// 5. Run STouchControls' real 1 Euro filter & quick-tap throw release timer.
		TickTouchTimers(T, Dt);
	}
};
