// Big Phony, the taunt tower who pretends to be the water tank and throws Nana's Handbag into the thickest crowd near him.
// Follows docs/big-phony.md, art/decoy-tower/README.md, and art/road-items/README.md.
#include "PhonyAct.h"
#include "GameSettings.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "FxField.h"
#include "Handbag.h"
#include "MergedArt.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor TomatoCol(0.88f, 0.14f, 0.10f), FlashCol(1.f, 0.98f, 0.88f), GoldCol(1.f, 0.78f, 0.15f);
	const FLinearColor FireCol(1.f, 0.42f, 0.06f), CyanCol(0.15f, 0.85f, 0.95f), DustCol(0.85f, 0.78f, 0.62f);

	constexpr float TomatoReleaseSec = 0.62f;
	constexpr float ToppleHit1Sec = 0.72f;
	constexpr float ToppleHit2Sec = 2.36f;
	constexpr float ToppleTotalSec = 3.40f;
	constexpr float RocketLaunchSec = 2.60f;
	constexpr float RocketFallSec = 1.05f;
	constexpr float RocketLandSec = 2.68f;
	constexpr float RocketHomeSec = 2.10f;
	constexpr float RocketArriveSec = 1.60f;
	constexpr float TurnRateDeg = 360.f;

	const TCHAR* const PhonyMoveNames[] = {
		TEXT("Idle"), TEXT("Wave"), TEXT("Throw"), TEXT("Sweat"), TEXT("Topple"), TEXT("KnockedOut"), TEXT("Revive"),
		TEXT("Punch"), TEXT("Trophy"), TEXT("BlastLaunch"), TEXT("BlastFall"), TEXT("BlastLand"), TEXT("BlastHome"), TEXT("BlastArrive"),
		TEXT("BagTake"), TEXT("BagHold"), TEXT("BagThrow"), TEXT("PurseTake"), TEXT("PurseHold"), TEXT("PurseThrow"), TEXT("BagPunch"), TEXT("BagShop")
	};

	FVector2f Flat2(const FVector& P) { return FVector2f(float(P.X), float(P.Y)); }

	/** Samples a move's tilt curve (in degrees) at Seconds. */
	float SampleTilt(const FTowerMove* Move, float Fps, float Seconds)
	{
		if (!Move || Move->Tilt.IsEmpty()) return 0.f;
		const float Frame = FMath::Clamp(Seconds * Fps, 0.f, float(Move->Tilt.Num() - 1));
		const int32 I0 = FMath::FloorToInt(Frame);
		const int32 I1 = FMath::Min(I0 + 1, Move->Tilt.Num() - 1);
		return FMath::Lerp(Move->Tilt[I0], Move->Tilt[I1], Frame - float(I0));
	}

	/**
	 * Computes BP_Body's local transform for a topple tilt (degrees) toward LocalDir (unit 2D vector in Unreal tower space, where +Y is front).
	 * Matches topple() in art/decoy-tower/source/moves.py converted to Unreal axes and cm.
	 */
	FTransform ComputeToppleBody(float TiltDeg, FVector2f LocalDir, bool bBall, const FTowerMoves* AllMoves)
	{
		float AngleRad = FMath::DegreesToRadians(TiltDeg);
		if (AngleRad < 0.f) { AngleRad = -AngleRad; LocalDir = -LocalDir; }
		if (LocalDir.IsNearlyZero()) LocalDir = FVector2f(0.f, 1.f);
		else LocalDir.Normalize();

		// Axis = Up x Dir = (-Dir.Y, Dir.X, 0): FQuat(Axis, +Angle) tilts +Z toward Dir.
		const FVector Axis(-LocalDir.Y, LocalDir.X, 0.f);
		const FQuat Rot(Axis, AngleRad);

		if (bBall)
		{
			const float BallR = AllMoves && AllMoves->Ball > 1.f ? AllMoves->Ball : 380.f;
			const FVector Pivot(0.f, 0.f, BallR);
			const FVector Roll(LocalDir.X * BallR * AngleRad, LocalDir.Y * BallR * AngleRad, 0.f);
			return FTransform(Rot, Roll + Pivot + Rot.RotateVector(-Pivot));
		}

		float Edge = 300.f;
		if (AllMoves && AllMoves->Support.Num())
		{
			Edge = -1e9f;
			for (const FVector2f& Pt : AllMoves->Support)
				Edge = FMath::Max(Edge, Pt.X * LocalDir.X + Pt.Y * LocalDir.Y);
			Edge = FMath::Max(Edge, 100.f);
		}
		const FVector Foot(LocalDir.X * Edge, LocalDir.Y * Edge, 0.f);
		return FTransform(Rot, Foot + Rot.RotateVector(-Foot));
	}

	/** Evaluates a bag track from FTowerMove::Bag at ClipSeconds. */
	bool SampleBagTrack(const FTowerMove* Move, float Fps, FName BagName, float ClipSeconds, FTransform& OutLocal)
	{
		if (!Move || !Move->Bag.IsSet()) return false;
		if (ClipSeconds < Move->Bag.Starts) return false;
		if (Move->Bag.LetGo >= 0.f && ClipSeconds >= Move->Bag.LetGo) return false;

		const FMoveTrack* Tr = Move->Bag.Tracks.Find(BagName);
		if (!Tr && Move->Bag.Tracks.Num()) Tr = &Move->Bag.Tracks.CreateConstIterator().Value();
		if (!Tr) return false;

		const float TrackFrame = FMath::Max(0.f, (ClipSeconds - Move->Bag.Starts) * Fps);
		OutLocal = FTransform::Identity;
		Tr->Into(OutLocal, TrackFrame, 1.f);
		return true;
	}

	bool FindBagCrowd(ARoundGame& Round, const FVector2f& FromTower, float ReachCm, bool bHunters, int32 MinCount, float LeadSeconds, FVector& OutLand, FSurfer*& OutSeed)
	{
		ACrowd* Crowd = Round.Crowd();
		if (!Crowd) return false;

		TArray<FSurfer*> Pool = Crowd->Gather(FromTower, ReachCm);
		Pool.RemoveAll([&](const FSurfer* S)
		{
			if (!S || S->bDead || S->bOurs || S->bUnder || S->Info->bBoss) return true;
			if (Crowd->InAir(*S) || !Crowd->CanFool(*S)) return true;
			if (S->Info->Name == "ChainSurfer" || Crowd->Newer.InRing(*S)) return true;
			if (S->Info->bHuntsCar && !bHunters) return true;
			return FVector2f::DistSquared(S->Flat(), FromTower) < FMath::Square(1000.f);
		});
		if (Pool.Num() < MinCount) return false;

		struct FCandidate { FSurfer* Seed = nullptr; int32 Count = 0; float LeftToTank = 1e9f; };
		TArray<FCandidate> Ranked;
		const int32 Step = FMath::Max(1, Pool.Num() / 14);
		for (int32 idx = 0; idx < Pool.Num(); idx += Step)
		{
			FSurfer* Sample = Pool[idx];
			int32 NearCnt = 0;
			const FVector2f SampleFlat = Sample->Flat();
			for (const FSurfer* Other : Pool)
				if (FVector2f::DistSquared(Other->Flat(), SampleFlat) <= FMath::Square(1200.f)) ++NearCnt;
			if (NearCnt >= MinCount) Ranked.Add({ Sample, NearCnt, Crowd->LeftToTank(*Sample) });
		}
		if (Ranked.IsEmpty()) return false;

		Ranked.Sort([](const FCandidate& Lhs, const FCandidate& Rhs)
		{
			if (Lhs.Count != Rhs.Count) return Lhs.Count > Rhs.Count;
			return Lhs.LeftToTank < Rhs.LeftToTank; // tie-break: closer to tank
		});

		for (const FCandidate& Cand : Ranked)
		{
			const float LeadCm = Cand.Seed->Info->Speed * 100.f * LeadSeconds;
			const FVector2f Ahead = Crowd->Farther(*Cand.Seed, LeadCm);
			if (FHandbags::FindLandingSpot(Round, FromTower, Ahead, float(Cand.Seed->Pos.Z), OutLand))
			{
				OutSeed = Cand.Seed;
				return true;
			}
		}
		return false;
	}

	bool FindChasedCarTarget(ARoundGame& Round, const FVector2f& FromTower, int32 MinChased, float LeadSeconds, FVector& OutLand)
	{
		ACrowd* Crowd = Round.Crowd();
		const ABuggyPawn* Car = Round.Car();
		if (!Crowd || !Car) return false;

		const FVector CarPos = Car->GetActorLocation();
		const FVector2f CarFlat = Flat2(CarPos);
		const double NowClock = Crowd->Clock();
		TArray<FSurfer*> NearCar = Crowd->Gather(CarFlat, 2500.f);

		FVector2f Sum = FVector2f::ZeroVector;
		int32 Chasing = 0;
		for (const FSurfer* S : NearCar)
		{
			if (!S || S->bDead || S->bOurs || S->bUnder || S->Info->bBoss) continue;
			if (Crowd->InAir(*S) || !Crowd->CanFool(*S)) continue;
			if (S->Info->Name == "ChainSurfer" || Crowd->Newer.InRing(*S)) continue;
			if (!S->Info->bHuntsCar && NowClock >= S->AngryUntil) continue;
			Sum += S->Flat();
			++Chasing;
		}
		if (Chasing < MinChased) return false;

		const FVector2f Avg = Sum / float(Chasing);
		const FVector CarVel = Car->GetState().Velocity;
		const FVector2f Want = Avg + FVector2f(float(CarVel.X), float(CarVel.Y)) * FMath::Min(LeadSeconds * 0.35f, 0.8f);
		return FHandbags::FindLandingSpot(Round, FromTower, Want, float(CarPos.Z), OutLand)
			|| FHandbags::FindLandingSpot(Round, FromTower, CarFlat, float(CarPos.Z), OutLand);
	}
}

class FPhonyAct;
static TArray<FPhonyAct*> AllPhonies;

class FPhonyAct : public FTowerAct
{
public:
	using FTowerAct::FTowerAct;
	virtual ~FPhonyAct() override { AllPhonies.Remove(this); }

	virtual void Begin() override
	{
		AllPhonies.AddUnique(this);
		HomeYaw = T.GetActorRotation().Yaw;
		BagCooldown = 5.f;
		RocketCooldown = 14.f;
		T.SetBlock(340.f);
		OpenLure();
	}

	virtual void End() override
	{
		AllPhonies.Remove(this);
		CancelHandBag(false);
		CancelToppleAndRocket();
		CancelTomato();
		if (IsValid(C) && LureId) { C->StopAttracting(LureId); LureId = 0; }
		FHandbags::ForgetOwner(R, &T, true);
	}

	virtual void TiersChanged() override
	{
		Girth = 520.f;
		T.SetBlock(340.f);
		if (B >= 6 && RocketCooldown <= 0.f && RocketState == ERocketState::None)
			RocketCooldown = T.Stat("RocketEvery", 14.f); // prevents immediate takeoff in -TowerTest=tiers
		Loop(IdleLoopName());
		SyncLure();
	}

	virtual void KnockedOut(bool bOut) override
	{
		if (bOut)
		{
			if (LureId) { C->StopAttracting(LureId); LureId = 0; }
			CancelHandBag(true); // bag in hand is lost, ready again as soon as he stands; bag on ground stays!
			CancelToppleAndRocket();
			CancelTomato();
			Play("KnockedOut");
			R.Noise2D("DecoyDeath");
			return;
		}
		StopMove("KnockedOut");
		Play("Revive", 1.f, 0.f);
		if (bBagInterrupted) { BagCooldown = 0.f; bBagInterrupted = false; }
		OpenLure();
	}

	virtual void MeetCar(float Dt, ABuggyPawn& Car) override
	{
		if (T.IsKnockedOut() || MergedTowers::Whole(R, T)) return;
		if (RocketState != ERocketState::None) return;

		const FVector CarPos = Car.GetActorLocation();
		const float DistToCar = float(FVector::Dist2D(CarPos, T.GetActorLocation()));

		// ---- Stuntman 3+: ramming him makes him topple onto the crowd
		if (T.Stat("SwingEvery") > 0.f && !bToppling && DistToCar < 1400.f)
		{
			const FBuggyState& State = Car.GetState();
			const float SpeedMs = float(State.Velocity.Size2D()) / 100.f;
			if (SpeedMs > 7.f && State.GroundedWheels > 0 && T.Every("ram", T.Stat("RamEvery", 4.f)))
			{
				FVector2f Dir = FVector2f(float(State.Velocity.X), float(State.Velocity.Y)).GetSafeNormal();
				if (Dir.IsNearlyZero()) Dir = Flat2(T.GetActorRightVector());
				StartTopple(Dir, T.Stat("RamSwing", 1.5f));
				if (T.Stat("RocketEvery") > 0.f) RocketCooldown = FMath::Max(RocketCooldown - T.Stat("RocketRamSkip", 3.f), 0.f);
			}
		}

		// ---- Your car's part: drive past with >= 5 pursuers and he throws the bag at them
		if (!bToppling && BagPhase == EBagPhase::Holding && DistToCar <= T.Stat("BagCarReach", 14.f) * 100.f)
		{
			FVector Land;
			if (FindChasedCarTarget(R, Here(), FMath::Max(1, FMath::RoundToInt(T.Stat("BagChased", 5.f))), 2.2f, Land))
				BeginBagThrow(Land, true, INDEX_NONE);
		}
	}

	virtual void Think(float Dt, TArray<FSurfer*>& InRange) override
	{
		if (T.IsKnockedOut()) return;

		static const FName K_SelfRepair("SelfRepair"), K_FlashEvery("FlashEvery"), K_FlashRadius("FlashRadius"), K_Flash("flash");
		static const FName K_PremiereEvery("PremiereEvery"), K_Premiere("premiere"), K_SwingEvery("SwingEvery"), K_Swing("swing");
		static const FName K_RocketEvery("RocketEvery"), K_Damage("Damage"), K_Interval("Interval"), K_Punch("Punch"), K_Throw("Throw"), K_DecoyThrow("DecoyThrow");

		// ---- self-repair (10/s)
		if (const float HealRate = T.Stat(K_SelfRepair); HealRate > 0.f && T.Health < T.MaxHealth)
			T.Health = FMath::Min(T.MaxHealth, T.Health + HealRate * Dt);

		// ---- merged tower check: cancel personal hand-bag / rocket if just merged, and let FMergedAct throw the big bag
		const bool bNowMerged = MergedTowers::Whole(R, T) != nullptr;
		if (bNowMerged)
		{
			if (!bWasMerged)
			{
				CancelHandBag(false);
				CancelToppleAndRocket();
				CancelTomato();
				FHandbags::ForgetOwner(R, &T, true);
			}
			bWasMerged = true;
		}
		else if (bWasMerged)
		{
			bWasMerged = false;
			OpenLure();
		}

		SyncLure();

		// ---- between waves: turn cleanly back toward HomeYaw so saves match
		const bool bFighting = R.GetPhase() == ERoundPhase::Fighting;
		if (!bFighting && !bNowMerged && RocketState == ERocketState::None && BagPhase != EBagPhase::Turning && BagPhase != EBagPhase::Throwing)
		{
			const float CurYaw = T.GetActorRotation().Yaw;
			const float NextYaw = FMath::FixedTurn(CurYaw, HomeYaw, TurnRateDeg * 0.5f * Dt);
			if (!FMath::IsNearlyEqual(CurYaw, NextYaw, 0.01f)) T.SetActorRotation(FRotator(0.f, NextYaw, 0.f));
		}

		// ---- advance active sub-systems
		AdvanceTomato(Dt);
		if (FlashShowTimer > 0.f) FlashShowTimer = FMath::Max(FlashShowTimer - Dt, 0.f);
		if (RocketCooldown > 0.f && RocketState == ERocketState::None) RocketCooldown = FMath::Max(RocketCooldown - Dt * T.Rate, 0.f);

		if (RocketState != ERocketState::None)
		{
			AdvanceRocket(Dt);
			return; // while in the air he fools nobody and throws nothing
		}

		if (bToppling) AdvanceTopple(Dt);
		if (!bNowMerged) AdvanceBag(Dt, bFighting);

		// ---- Superstar 3+: Paparazzi Flashes
		if (T.Stat(K_FlashEvery) > 0.f && bFighting)
		{
			const float FlashR = T.Stat(K_FlashRadius, 12.f) * 100.f;
			const FAttraction* Attr = LureId ? C->Attraction(LureId) : nullptr;
			const bool bAnyNear = (Attr && Attr->There > 0) || C->AnyNear(Here(), FlashR, [](const FSurfer& S) { return !S.bDead; });
			if (bAnyNear && T.Every(K_Flash, T.Stat(K_FlashEvery) / T.Rate)) DoFlash();
		}

		// ---- Superstar 6: World Premiere
		if (T.Stat(K_PremiereEvery) > 0.f && bFighting && InRange.Num() > 3 && T.Every(K_Premiere, T.Stat(K_PremiereEvery) / T.Rate))
			DoPremiere();

		// ---- Stuntman 3+: Wobble man automatic topple
		if (!bToppling && !bNowMerged && T.Stat(K_SwingEvery) > 0.f && bFighting)
		{
			FVector2f ToppleDir;
			int32 CrowdCnt = 0;
			if (FindToppleDir(ToppleDir, CrowdCnt) && CrowdCnt >= 4 && T.Every(K_Swing, T.Stat(K_SwingEvery) / T.Rate))
				StartTopple(ToppleDir, 1.f);
		}

		// ---- Stuntman 6: Blockbuster rocket
		if (!bToppling && !bNowMerged && T.Stat(K_RocketEvery) > 0.f && bFighting && RocketCooldown <= 0.f)
			TryStartRocket(false);

		// ---- base ranged attack: tomato throw
		if (!bToppling && !bTomatoPending && T.Cooldown <= 0.f && InRange.Num() && T.Stat(K_Damage) > 0.f)
		{
			if (FSurfer* Victim = T.First(InRange))
			{
				T.Cooldown = T.Stat(K_Interval, 1.4f) / T.Rate;
				TomatoTargetId = Victim->Id;
				TomatoTargetPos = Victim->Pos;
				const bool bHandsFree = BagPhase == EBagPhase::Waiting && Playing(K_Punch) < 0.f;
				if (bHandsFree)
				{
					bTomatoPending = true;
					TomatoTimer = 0.f;
					Play(K_Throw);
					R.Noise(K_DecoyThrow, T.GetActorLocation() + FVector(0, 0, 900));
				}
				else
				{
					LaunchTomato();
				}
			}
		}
	}

	// ---- F1 menu requests
	FString HandleAsk(FName What)
	{
		if (T.IsKnockedOut()) return TEXT("Repair him first");
		if (What == "Throw")
		{
			if (MergedTowers::Whole(R, T)) return TEXT("He is part of a merged tower");
			FVector Land;
			FSurfer* Seed = nullptr;
			const float ReachCm = EffectiveBagReach() * 100.f;
			if (!FindBagCrowd(R, Here(), ReachCm, BagAcceptsHunters(false), 1, 2.f, Land, Seed))
			{
				const FVector2f InFront = Here() + Flat2(T.GetActorRightVector()) * 2200.f;
				if (!FHandbags::FindLandingSpot(R, Here(), InFront, float(T.GetActorLocation().Z), Land))
					return TEXT("No walkable spot in front of him");
			}
			CancelHandBag(false);
			BagPhase = EBagPhase::Holding;
			ActiveBagName = FHandbags::BagForTier(FMath::Max(A, B));
			BeginBagThrow(Land, false, Seed ? Seed->Id : INDEX_NONE);
			return FString();
		}
		if (What == "ThrowChased")
		{
			if (MergedTowers::Whole(R, T)) return TEXT("He is part of a merged tower");
			FVector Land;
			if (!FindChasedCarTarget(R, Here(), 1, 1.5f, Land))
			{
				if (!R.Car() || !FHandbags::FindLandingSpot(R, Here(), Flat2(R.Car()->GetActorLocation()), float(R.Car()->GetActorLocation().Z), Land))
					return TEXT("No clear spot near your car");
			}
			CancelHandBag(false);
			BagPhase = EBagPhase::Holding;
			ActiveBagName = FHandbags::BagForTier(FMath::Max(A, B));
			BeginBagThrow(Land, true, INDEX_NONE);
			return FString();
		}
		if (What == "Premiere")
		{
			if (A < 6) return TEXT("Only with Superstar at tier 6");
			DoPremiere();
			return FString();
		}
		if (What == "Topple")
		{
			if (B < 3) return TEXT("Only with Stuntman at tier 3 or up");
			FVector2f Dir = Flat2(T.GetActorRightVector());
			int32 UnusedCnt = 0;
			FindToppleDir(Dir, UnusedCnt);
			StartTopple(Dir, 1.f);
			return FString();
		}
		if (What == "Rocket")
		{
			if (B < 6) return TEXT("Only with Stuntman at tier 6");
			if (RocketState != ERocketState::None) return TEXT("Already in flight");
			if (!TryStartRocket(true)) return TEXT("No crowd to land on");
			return FString();
		}
		if (What == "Move")
		{
			const int32 Idx = FMath::Clamp(FPhony::TryMove, 0, int32(UE_ARRAY_COUNT(PhonyMoveNames)) - 1);
			Play(FName(PhonyMoveNames[Idx]));
			return FString();
		}
		return FString();
	}

	const ARoundGame* Where() const { return &R; }
	ATowerActor& Tower() const { return T; }

protected:
	virtual void OffscreenShape(float Dt) override
	{
		if (T.IsKnockedOut() || BagPhase == EBagPhase::Waiting || bBagReleased || RocketState != ERocketState::None || bToppling)
			FHandbags::ClearHeld(R, &T);
	}

	virtual void Shape(float Dt) override
	{
		const bool bOut = T.IsKnockedOut();
		VisualClock += Dt;

		// ---- idle loop choice
		if (!bOut && RocketState == ERocketState::None)
		{
			if (BagPhase == EBagPhase::Holding && CanHoldInHands()) Loop(ActiveBagName == "Purse" ? FName("PurseHold") : FName("BagHold"));
			else Loop(IdleLoopName());
		}

		// ---- Superstar 6 running marquee bulbs (swap every 0.15 s)
		if (A >= 6 && !bOut)
		{
			const bool bPhaseA = (FMath::FloorToInt(VisualClock / 0.15f) & 1) == 0;
			Show("A6_Bulbs_A", bPhaseA);
			Show("A6_Bulbs_B", !bPhaseA);
		}

		// ---- Superstar 3+ camera flashes
		const bool bFlashing = FlashShowTimer > 0.f && !bOut && !FGameSettings::Live.bCalm;
		for (const FName FlashPiece : { FName("A3_FX_Flash_1"), FName("A3_FX_Flash_2"), FName("A3_FX_Flash_3"), FName("A3_FX_Flash_4") })
			Show(FlashPiece, bFlashing);

		// ---- Stuntman 6 rocket visibility: hide while recharging or parachuting home
		if (B >= 6)
		{
			const bool bShowRocket = RocketState == ERocketState::None && RocketCooldown <= 0.f && !bOut;
			if (!bShowRocket && RocketState != ERocketState::Launch && RocketState != ERocketState::Fall)
			{
				Show("S6_Rocket", false);
				Show("S6_FX_Fuse", false);
			}
		}

		// ---- dynamic topple BP_Body tilt (in any direction)
		if (bToppling && !bOut)
		{
			const FTowerMoves* AllM = AllMoves();
			const FTowerMove* ToppleMove = AllM ? AllM->Find("Topple") : nullptr;
			const float TiltDeg = SampleTilt(ToppleMove, AllM ? AllM->Fps : 30.f, ToppleTime);
			if (const int32 BodyIdx = Piece("BP_Body"); BodyIdx != INDEX_NONE)
			{
				const FVector Local3 = T.GetActorQuat().UnrotateVector(FVector(ToppleWorldDir.X, ToppleWorldDir.Y, 0.f));
				Pose[BodyIdx] = ComputeToppleBody(TiltDeg, FVector2f(float(Local3.X), float(Local3.Y)), B >= 3, AllM);
			}
		}

		// ---- Blockbuster rocket body flight & landing tilt
		if (RocketState != ERocketState::None && !bOut) ApplyRocketPose();

		// ---- held bag on fingers / gloves / souvenir shop (or ready sign for gloves / Superstar 6)
		UpdateHeldBagVisual();

		// ---- debug reach disc in F1 menu
		if (FPhony::bShowReach && !bOut && R.Fx() && !MergedTowers::Whole(R, T))
		{
			R.Fx()->Disc(T.GetActorLocation() + FVector(0, 0, 22), EffectiveLureRange() * 100.f, CyanCol, 0.14f);
			if (EffectiveBagReach() < 500.f)
				R.Fx()->Disc(T.GetActorLocation() + FVector(0, 0, 26), EffectiveBagReach() * 100.f, GoldCol, 0.08f);
		}
	}

private:
	enum class EBagPhase : uint8 { Waiting, Taking, Holding, Turning, Throwing };
	enum class ERocketState : uint8 { None, Launch, Fall, Land, Home, Arrive };

	FVector2f Here() const { return Flat2(T.GetActorLocation()); }
	FName IdleLoopName() const { return A >= 6 ? FName("Trophy") : FName("Idle"); }
	bool CanHoldInHands() const { return A < 6 && B < 1; }

	float EffectiveLureRange() const
	{
		const float TableRange = T.Stat("LureRange", 75.f);
		const float UpgradeBonus = FMath::Max(TableRange - 75.f, 0.f);
		return (FPhony::LureRange + UpgradeBonus) * T.Reach;
	}

	float EffectiveBagEvery() const { return FMath::IsNearlyEqual(FPhony::BagEvery, 25.f, 0.01f) ? T.Stat("BagEvery", 25.f) : FPhony::BagEvery; }
	float EffectiveBagPull() const { return FMath::IsNearlyEqual(FPhony::BagPull, 20.f, 0.01f) ? T.Stat("BagPull", 20.f) : FPhony::BagPull; }
	float EffectiveBagSeconds() const { return FMath::IsNearlyEqual(FPhony::BagSeconds, 12.f, 0.01f) ? T.Stat("BagSeconds", 12.f) : FPhony::BagSeconds; }
	int32 EffectiveBagLeast() const { return FPhony::BagLeast == 4 ? FMath::Max(1, FMath::RoundToInt(T.Stat("BagLeast", 4.f))) : FMath::Max(1, FPhony::BagLeast); }

	float EffectiveBagReach() const
	{
		const float TableReach = T.Stat("BagReach", 75.f);
		if (TableReach >= 500.f) return TableReach; // Stuntman 6 reaches the whole map
		return (FMath::IsNearlyEqual(FPhony::BagReach, 75.f, 0.01f) ? TableReach : FPhony::BagReach) * T.Reach;
	}

	bool TowerAcceptsHunters() const
	{
		if (FPhony::CarHunters == 0) return false;
		if (FPhony::CarHunters == 2) return true;
		return T.Stat("LuresAll") > 0.f;
	}

	bool BagAcceptsHunters(bool bForCar) const
	{
		if (FPhony::CarHunters == 0) return false;
		if (FPhony::CarHunters == 2) return true;
		return bForCar || T.Stat("LuresAll") > 0.f;
	}

	// ---- fooling attraction

	void OpenLure()
	{
		if (LureId || !IsValid(C) || T.IsKnockedOut() || RocketState != ERocketState::None) return;
		TWeakObjectPtr<ATowerActor> WeakTower = &T;
		FAttraction Pull;
		Pull.Kind = "Fooled";
		Pull.At = T.GetActorLocation();
		Pull.Where = [WeakTower]() { return WeakTower.IsValid() ? WeakTower->GetActorLocation() : FVector::ZeroVector; };
		Pull.Reach = EffectiveLureRange();
		Pull.Ring = 5.4f;
		Pull.Holds = FMath::Max(1, FMath::RoundToInt(T.Stat("LureHolds", 7.f)));
		Pull.Speed = T.Stat("LureSpeed", 2.5f);
		Pull.Stay = T.Stat("LureSeconds", 4.f);
		Pull.Rest = FPhony::RestSeconds;
		Pull.Walk = 15.f;
		Pull.bHunters = TowerAcceptsHunters();
		Pull.bPulls = true;
		Pull.bGroundOnly = false; // kite surfers DO fall for Big Phony himself
		Pull.bNoChains = true;    // surfer chains ignore him
		Pull.Tower = T.Index;
		Pull.Clip = ESurferClip::Cheer;
		Pull.Falls = [this, WeakTower](FSurfer& Surfer)
		{
			if (!WeakTower.IsValid()) return;
			Surfer.AngryUntil = 0;
			if (T.Every("wave", 4.5f))
			{
				if (BagPhase == EBagPhase::Waiting && !bToppling && RocketState == ERocketState::None) Play("Wave");
				R.Noise("DecoyWave", T.GetActorLocation() + FVector(0, 0, 900));
			}
			const float DropAmt = T.Stat("LureXp");
			if (DropAmt > 0.f && T.Dice.FRand() < T.Stat("LureXpChance"))
			{
				const float Ang = T.Dice.FRandRange(0.f, 2.f * PI);
				const float Rad = T.Dice.FRandRange(500.f, 900.f);
				const FVector2f DropFlat = Here() + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Rad;
				R.DropXp(FVector(DropFlat.X, DropFlat.Y, C->Ground(DropFlat, float(T.GetActorLocation().Z)) + 60.f), DropAmt);
			}
		};
		Pull.Poke = [this, WeakTower](FSurfer& Surfer)
		{
			if (!WeakTower.IsValid() || T.IsKnockedOut()) return;
			R.HurtTower(T.Index, FMath::Max(1.f, Surfer.Info->TowerDamage) * C->Force(Surfer));
			if (T.IsKnockedOut()) return;
			if (T.Every("sweat", 1.8f))
			{
				if (BagPhase == EBagPhase::Waiting && !bToppling && RocketState == ERocketState::None) Play("Sweat");
				R.Noise("DecoySweat", T.GetActorLocation() + FVector(0, 0, 900));
			}
			const float HitBack = T.Stat("HitBack");
			if (HitBack > 0.f)
			{
				if (B >= 1 && BagPhase == EBagPhase::Waiting && !bToppling && RocketState == ERocketState::None && T.Every("punch", 0.9f))
				{
					Play("Punch");
					R.Noise("DecoyPunch", T.GetActorLocation() + FVector(0, 0, 900));
				}
				TArray<FSurfer*> Close = C->Gather(Surfer.Flat(), 250.f);
				for (FSurfer* Victim : Close) if (Victim && !Victim->bDead) C->Hurt(*Victim, HitBack, Me());
			}
		};
		Pull.Leaves = [this, WeakTower](FSurfer& Surfer)
		{
			if (!WeakTower.IsValid() || T.IsKnockedOut()) return;
			const float Share = T.Stat("TurnShare");
			if (Share > 0.f && T.Dice.FRand() < Share) C->TurnBack(Surfer, T.Index);
		};
		LureId = C->Attract(MoveTemp(Pull));
	}

	void SyncLure()
	{
		if (!LureId || !IsValid(C)) return;
		if (FAttraction* Attr = C->Attraction(LureId))
		{
			Attr->Tower = T.Index;
			Attr->Reach = EffectiveLureRange();
			Attr->Holds = FMath::Max(1, FMath::RoundToInt(T.Stat("LureHolds", 7.f)));
			Attr->Speed = T.Stat("LureSpeed", 2.5f);
			Attr->Stay = T.Stat("LureSeconds", 4.f);
			Attr->Rest = FPhony::RestSeconds;
			Attr->bHunters = TowerAcceptsHunters();
		}
	}

	// ---- tomato throw

	void LaunchTomato()
	{
		const FSurfer* Aimed = TomatoTargetId != INDEX_NONE ? C->Find(TomatoTargetId) : nullptr;
		const FVector Target = Aimed ? Aimed->Pos : TomatoTargetPos;
		if (!TomatoMesh) TomatoMesh = Copy("X_Tomato");
		bTomatoFlying = true;
		TomatoFrom = Spot("BP_Hand_R");
		TomatoTo = Target;
		TomatoFlyTime = 0.f;
		TomatoFlyLen = FMath::Clamp(float(FVector::Dist2D(T.GetActorLocation(), TomatoTo)) / 4200.f, 0.35f, 0.9f);
		if (TomatoMesh) TomatoMesh->SetVisibility(true, false);
	}

	void AdvanceTomato(float Dt)
	{
		if (bTomatoPending)
		{
			TomatoTimer += Dt;
			if (TomatoTimer >= TomatoReleaseSec) { bTomatoPending = false; LaunchTomato(); }
		}
		if (bTomatoFlying)
		{
			TomatoFlyTime += Dt;
			const float Q = FMath::Clamp(TomatoFlyTime / FMath::Max(TomatoFlyLen, 0.05f), 0.f, 1.f);
			if (const FSurfer* Track = C->Find(TomatoTargetId)) TomatoTo = Track->Pos;
			const FVector At = FMath::Lerp(TomatoFrom, TomatoTo, double(Q)) + FVector(0, 0, double(4.f * 320.f * Q * (1.f - Q)));
			if (TomatoMesh) TomatoMesh->SetWorldLocationAndRotation(At, FRotator(TomatoFlyTime * 360.f, TomatoFlyTime * 180.f, 0.f));
			if (Q >= 1.f)
			{
				bTomatoFlying = false;
				if (TomatoMesh) TomatoMesh->SetVisibility(false, false);
				const float SplashR = T.Stat("SplashRadius", 3.5f) * 100.f;
				const float Dmg = T.Stat("Damage", 24.f);
				TArray<FSurfer*> HitList = C->Gather(Flat2(TomatoTo), SplashR);
				for (FSurfer* Victim : HitList) if (Victim && !Victim->bDead) C->Hurt(*Victim, Dmg, Me());
				R.Noise("DecoyTomato", TomatoTo);
				if (R.Fx()) R.Fx()->Burst(TomatoTo + FVector(0, 0, 50), 10, 0.55f, TomatoCol, DustCol, 0.05f);
				if (!SplatMesh) SplatMesh = Copy("X_Splat");
				if (SplatMesh)
				{
					SplatMesh->SetWorldLocation(FVector(TomatoTo.X, TomatoTo.Y, C->Ground(Flat2(TomatoTo), float(TomatoTo.Z)) + 4.f));
					SplatMesh->SetVisibility(true, false);
					SplatTimer = 1.6f;
				}
			}
		}
		if (SplatTimer > 0.f)
		{
			SplatTimer -= Dt;
			if (SplatTimer <= 0.f && SplatMesh) SplatMesh->SetVisibility(false, false);
		}
	}

	void CancelTomato()
	{
		bTomatoPending = false;
		bTomatoFlying = false;
		if (TomatoMesh) TomatoMesh->SetVisibility(false, false);
		if (SplatMesh) SplatMesh->SetVisibility(false, false);
		SplatTimer = 0.f;
	}

	// ---- paparazzi & world premiere

	void DoFlash()
	{
		FlashShowTimer = 0.22f;
		const float FlashR = T.Stat("FlashRadius", 12.f) * 100.f;
		const float StunSec = T.Stat("FlashSeconds", 0.7f);
		const float FlashDmg = T.Stat("FlashDamage", 115.f);
		TArray<FSurfer*> HitList = C->Gather(Here(), FlashR);
		for (FSurfer* Victim : HitList)
		{
			if (!Victim || Victim->bDead) continue;
			C->Stop(*Victim, StunSec, false, T.Index);
			C->Hurt(*Victim, FlashDmg, Me());
		}
		R.Noise("DecoyFlash", T.GetActorLocation() + FVector(0, 0, 1100));
		if (R.Fx() && !FGameSettings::Live.bCalm)
		{
			R.Fx()->Ring(T.GetActorLocation() + FVector(0, 0, 80), FlashR, FlashCol, 0.35f);
			R.Fx()->Burst(T.GetActorLocation() + FVector(0, 0, 1100), 14, 0.8f, FlashCol, GoldCol, 0.8f);
		}
	}

	void DoPremiere()
	{
		const float RadCm = T.Stat("PremiereRadius", 26.f) * 100.f;
		const float WithinCm = FMath::Max(EffectiveLureRange() * 100.f, T.Range());
		FVector Center = T.GetActorLocation() + T.GetActorRightVector() * 1500.0;
		Cluster(Here(), WithinCm, RadCm, 10, Center);

		const float Dmg = T.Stat("PremiereDamage", 1500.f);
		TArray<FSurfer*> CrowdList = C->Gather(Flat2(Center), RadCm);
		if (FPhony::bRoadPremiere && !CrowdList.IsEmpty())
		{
			// Follow one road through the selected crowd, including distant walkers.
			// The existing TurnBack rules still protect bosses and the end of a wave.
			const FSurfer* Lead = CrowdList[0];
			for (const FSurfer* Candidate : CrowdList)
				if (FVector::DistSquared2D(Candidate->Pos, Center) < FVector::DistSquared2D(Lead->Pos, Center)) Lead = Candidate;
			const int32 ShowRoad = Lead->Road;
			CrowdList.Reset();
			for (FSurfer& Fan : C->Surfers)
				if (ACrowd::IsFoe(Fan) && Fan.Road == ShowRoad) CrowdList.Add(&Fan);
		}
		FVector2f FleeDir = Flat2(Center) - R.Map().Tank;
		if (FleeDir.IsNearlyZero()) FleeDir = Flat2(T.GetActorRightVector());
		FleeDir.Normalize();

		for (FSurfer* Victim : CrowdList)
		{
			if (!Victim || Victim->bDead) continue;
			C->Hurt(*Victim, Dmg, Me());
			if (!Victim->bDead) C->TurnBack(*Victim, T.Index);
		}

		// Snapping false teeth chase the crowd for show!
		for (int32 k = 0; k < 4; ++k)
		{
			const float Spread = (float(k) - 1.5f) * 280.f;
			const FVector2f SideVec(-FleeDir.Y, FleeDir.X);
			const FVector2f StartFlat = Flat2(Center) + SideVec * Spread;
			const FVector StartAt(StartFlat.X, StartFlat.Y, C->Ground(StartFlat, float(Center.Z)));
			FHandbags::SpawnShowTeeth(R, StartAt, FleeDir, 4.2f);
		}

		R.Noise2D("DecoyPremiere");
		if (R.Fx())
		{
			R.Fx()->Ring(Center + FVector(0, 0, 40), RadCm, GoldCol, 0.7f);
			R.Fx()->Confetti(T.GetActorLocation() + FVector(0, 0, 1800), 45);
		}
	}

	// ---- Stuntman 3-5 topple

	bool FindToppleDir(FVector2f& OutDir, int32& OutCount) const
	{
		const float SwingR = T.Stat("SwingRadius", 9.f) * 100.f;
		TArray<FSurfer*> Nearby = C->Gather(Here(), 900.f + SwingR);
		Nearby.RemoveAll([this](const FSurfer* S) { return !S || S->bDead || C->InAir(*S); });
		if (Nearby.IsEmpty()) return false;

		OutCount = 0;
		const int32 Step = FMath::Max(1, Nearby.Num() / 6);
		for (int32 idx = 0; idx < Nearby.Num(); idx += Step)
		{
			const FVector2f Dir = (Nearby[idx]->Flat() - Here()).GetSafeNormal();
			if (Dir.IsNearlyZero()) continue;
			const FVector2f SpotPt = Here() + Dir * 900.f;
			int32 Cnt = 0;
			for (const FSurfer* Other : Nearby)
				if (FVector2f::DistSquared(Other->Flat(), SpotPt) <= SwingR * SwingR) ++Cnt;
			if (Cnt > OutCount) { OutCount = Cnt; OutDir = Dir; }
		}
		return OutCount > 0;
	}

	void StartTopple(const FVector2f& Dir, float Power)
	{
		CancelHandBag(true); // toppling with bag in hand drops it and makes next one ready immediately
		bToppling = true;
		ToppleTime = 0.f;
		TopplePower = Power;
		ToppleWorldDir = Dir.IsNearlyZero() ? Flat2(T.GetActorRightVector()) : Dir.GetSafeNormal();
		bToppleHit1 = false;
		bToppleHit2 = false;
		Play("Topple");
		R.Noise("DecoyTopple", T.GetActorLocation() + FVector(0, 0, 800));
	}

	void ToppleImpact(const FVector2f& Dir)
	{
		const float SwingR = T.Stat("SwingRadius", 9.f) * 100.f;
		const FVector2f HitFlat = Here() + Dir * 900.f;
		const FVector HitPos(HitFlat.X, HitFlat.Y, C->Ground(HitFlat, float(T.GetActorLocation().Z)));
		const float Dmg = T.Stat("SwingDamage", 450.f) * TopplePower;
		const float StunSec = T.Stat("SwingSeconds", 0.8f);
		const float BurnShare = T.Stat("SwingBurnShare");

		TArray<FSurfer*> HitList = C->Gather(HitFlat, SwingR);
		for (FSurfer* Victim : HitList)
		{
			if (!Victim || Victim->bDead || C->InAir(*Victim)) continue;
			C->Stop(*Victim, StunSec, false, T.Index);
			C->Hurt(*Victim, Dmg, Me());
			if (!Victim->bDead && BurnShare > 0.f) Ignite(*Victim, Dmg * BurnShare, 3.f);
		}
		if (R.Fx())
		{
			R.Fx()->Ring(HitPos + FVector(0, 0, 30), SwingR, BurnShare > 0.f ? FireCol : DustCol, 0.45f);
			R.Fx()->Burst(HitPos + FVector(0, 0, 70), BurnShare > 0.f ? 28 : 16, 1.1f, BurnShare > 0.f ? FireCol : DustCol, GoldCol, BurnShare > 0.f ? 0.5f : 0.05f);
		}
		if (BurnShare > 0.f) R.Noise("DecoyFireworks", HitPos);
	}

	void AdvanceTopple(float Dt)
	{
		ToppleTime += Dt;
		if (!bToppleHit1 && ToppleTime >= ToppleHit1Sec) { bToppleHit1 = true; ToppleImpact(ToppleWorldDir); }
		if (!bToppleHit2 && T.Stat("Swings", 1.f) >= 2.f && ToppleTime >= ToppleHit2Sec) { bToppleHit2 = true; ToppleImpact(-ToppleWorldDir); }
		if (ToppleTime >= ToppleTotalSec)
		{
			bToppling = false;
			if (bBagInterrupted) { BagCooldown = 0.f; bBagInterrupted = false; }
		}
	}

	// ---- Stuntman 6 Blockbuster rocket

	bool TryStartRocket(bool bForce)
	{
		FVector Target = FVector::ZeroVector;
		int32 FoundBagId = 0;
		float GroundAge = 0.f;
		const float WaitBag = T.Stat("RocketBagWait", 3.f);

		if (FHandbags::GroundBagOf(R, &T, GroundAge, Target, FoundBagId) && (bForce || GroundAge >= WaitBag))
		{
			RocketBagId = FoundBagId;
		}
		else
		{
			RocketBagId = 0;
			if (!bForce && C->Alive() <= 8) return false;
			if (!Cluster(R.Map().Tank, 99900.f, T.Stat("RocketRadius", 14.f) * 100.f, 14, Target)) return false;
		}

		// While in the air he fools nobody and throws nothing.
		if (LureId) { C->StopAttracting(LureId); LureId = 0; }
		CancelHandBag(true);
		CancelTomato();

		RocketTarget = FVector(Target.X, Target.Y, C->Ground(Flat2(Target), float(Target.Z)));
		RocketState = ERocketState::Launch;
		RocketTime = 0.f;
		Play("BlastLaunch");
		R.Noise("DecoyRocket", T.GetActorLocation() + FVector(0, 0, 1000));

		if (!XMarkMesh) XMarkMesh = Copy("X_Mark");
		if (!XShadowMesh) XShadowMesh = Copy("X_Shadow");
		if (XMarkMesh) { XMarkMesh->SetWorldLocation(RocketTarget + FVector(0, 0, 8)); XMarkMesh->SetVisibility(true, false); }
		if (XShadowMesh) { XShadowMesh->SetWorldLocation(RocketTarget + FVector(0, 0, 12)); XShadowMesh->SetWorldScale3D(FVector(0.2f)); XShadowMesh->SetVisibility(true, false); }
		return true;
	}

	void AdvanceRocket(float Dt)
	{
		RocketTime += Dt;
		if (RocketState == ERocketState::Launch)
		{
			if (RocketTime >= RocketLaunchSec)
			{
				RocketState = ERocketState::Fall;
				RocketTime = 0.f;
				Loop("BlastFall");
				R.Noise("DecoyRocketFall", RocketTarget + FVector(0, 0, 2500));
			}
		}
		else if (RocketState == ERocketState::Fall)
		{
			if (XShadowMesh)
			{
				const float ShadowScale = FMath::Lerp(0.2f, 1.f, FMath::Clamp(RocketTime / RocketFallSec, 0.f, 1.f));
				XShadowMesh->SetWorldScale3D(FVector(ShadowScale));
			}
			if (RocketTime >= RocketFallSec)
			{
				RocketState = ERocketState::Land;
				RocketTime = 0.f;
				if (XMarkMesh) XMarkMesh->SetVisibility(false, false);
				if (XShadowMesh) XShadowMesh->SetVisibility(false, false);
				Loop(IdleLoopName());
				Play("BlastLand");
				R.Noise("DecoyRocketLand", RocketTarget);

				const float BlastR = T.Stat("RocketRadius", 14.f) * 100.f;
				const float BlastDmg = T.Stat("RocketDamage", 5200.f);
				const float BurnShare = T.Stat("SwingBurnShare");
				TArray<FSurfer*> HitList = C->Gather(Flat2(RocketTarget), BlastR);
				for (FSurfer* Victim : HitList)
				{
					if (!Victim || Victim->bDead || C->InAir(*Victim)) continue;
					C->Hurt(*Victim, BlastDmg, Me());
					if (!Victim->bDead && BurnShare > 0.f) Ignite(*Victim, BlastDmg * BurnShare, 3.f);
				}

				// If he landed on his bag, burst all layers at once and let the teeth fly!
				if (RocketBagId) FHandbags::BurstAllAtOnce(R, RocketBagId);
				else
				{
					float AnyAge = 0.f; FVector AnyAt; int32 AnyId = 0;
					if (FHandbags::GroundBagOf(R, &T, AnyAge, AnyAt, AnyId) && FVector::Dist2D(AnyAt, RocketTarget) <= BlastR)
						FHandbags::BurstAllAtOnce(R, AnyId);
				}
				RocketBagId = 0;
				++FPhony::RocketsLanded;

				if (R.Fx())
				{
					R.Fx()->Ring(RocketTarget + FVector(0, 0, 40), BlastR, FireCol, 0.65f);
					R.Fx()->Burst(RocketTarget + FVector(0, 0, 120), 42, 1.6f, FireCol, GoldCol, 0.6f);
				}
				if (BurnShare > 0.f) R.Noise("DecoyFireworks", RocketTarget);
				if (R.Car() && FVector::Dist2D(R.Car()->GetActorLocation(), RocketTarget) < 6000.0) R.Car()->Shake(0.85f);
			}
		}
		else if (RocketState == ERocketState::Land)
		{
			if (RocketTime >= RocketLandSec)
			{
				RocketState = ERocketState::Home;
				RocketTime = 0.f;
				Loop("BlastHome");
			}
		}
		else if (RocketState == ERocketState::Home)
		{
			if (RocketTime >= RocketHomeSec)
			{
				RocketState = ERocketState::Arrive;
				RocketTime = 0.f;
				Loop(IdleLoopName());
				Play("BlastArrive");
			}
		}
		else if (RocketState == ERocketState::Arrive)
		{
			if (RocketTime >= RocketArriveSec)
			{
				RocketState = ERocketState::None;
				RocketTime = 0.f;
				RocketCooldown = T.Stat("RocketEvery", 14.f) / T.Rate;
				if (bBagInterrupted) { BagCooldown = 0.f; bBagInterrupted = false; }
				OpenLure();
			}
		}
	}

	void ApplyRocketPose()
	{
		const int32 BodyIdx = Piece("BP_Body");
		if (BodyIdx == INDEX_NONE) return;
		const FTransform TowerXform = T.GetActorTransform();
		const FVector LocalTarget = TowerXform.InverseTransformPosition(RocketTarget);

		if (RocketState == ERocketState::Fall)
		{
			const float Q = FMath::Clamp(RocketTime / RocketFallSec, 0.f, 1.f);
			const float High = FMath::Lerp(6500.f, 0.f, Q * Q);
			Pose[BodyIdx].AddToTranslation(LocalTarget + FVector(0.f, 0.f, High));
		}
		else if (RocketState == ERocketState::Land)
		{
			const FTowerMoves* AllM = AllMoves();
			const FTowerMove* LandMove = AllM ? AllM->Find("BlastLand") : nullptr;
			const float TiltDeg = SampleTilt(LandMove, AllM ? AllM->Fps : 30.f, RocketTime);
			FTransform LandBody = ComputeToppleBody(TiltDeg, FVector2f(0.f, 1.f), true, AllM);
			LandBody.AddToTranslation(LocalTarget);
			Pose[BodyIdx] = LandBody;
		}
		else if (RocketState == ERocketState::Home)
		{
			const float Q = FMath::Clamp(RocketTime / RocketHomeSec, 0.f, 1.f);
			const FVector HomePos = FMath::Lerp(LocalTarget, FVector::ZeroVector, double(Q)) + FVector(0.f, 0.f, 2400.f * FMath::Sin(Q * PI));
			Pose[BodyIdx].AddToTranslation(HomePos);
		}
	}

	void CancelToppleAndRocket()
	{
		bToppling = false;
		RocketState = ERocketState::None;
		RocketBagId = 0;
		if (XMarkMesh) XMarkMesh->SetVisibility(false, false);
		if (XShadowMesh) XShadowMesh->SetVisibility(false, false);
		StopMove("Topple");
		StopMove("BlastLaunch");
		StopMove("BlastLand");
		StopMove("BlastArrive");
	}

	// ---- handbag throwing

	FName ThrowClipForStyle() const
	{
		if (A >= 6) return "BagShop";
		if (B >= 1) return "BagPunch";
		return ActiveBagName == "Purse" ? FName("PurseThrow") : FName("BagThrow");
	}

	FName ThrowSoundForStyle() const
	{
		if (A >= 6) return "DecoyBagShop";
		if (B >= 1) return "DecoyBagPunch";
		return ActiveBagName == "Purse" ? FName("DecoyPurseThrow") : FName("DecoyBagThrow");
	}

	float ReleaseTimeForClip(FName Clip) const
	{
		if (const FTowerMoves* AllM = AllMoves())
			if (const FTowerMove* M = AllM->Find(Clip); M && M->Bag.LetGo >= 0.f) return M->Bag.LetGo;
		if (Clip == "BagShop") return 0.80f;
		if (Clip == "BagPunch") return 1.07f;
		if (Clip == "PurseThrow") return 0.633f;
		return 1.40f;
	}

	void CancelHandBag(bool bInterrupted)
	{
		if (BagPhase == EBagPhase::Taking || BagPhase == EBagPhase::Holding || BagPhase == EBagPhase::Turning || (BagPhase == EBagPhase::Throwing && !bBagReleased))
		{
			if (bInterrupted) bBagInterrupted = true;
			StopMove("BagTake"); StopMove("PurseTake");
			StopMove("BagThrow"); StopMove("PurseThrow"); StopMove("BagPunch"); StopMove("BagShop");
			BagPhase = EBagPhase::Waiting;
			bBagReleased = false;
			FHandbags::ClearHeld(R, &T);
		}
	}

	void BeginBagThrow(const FVector& TargetLand, bool bForCar, int32 SeedId)
	{
		BagTarget = TargetLand;
		bBagForCar = bForCar;
		BagSeedId = SeedId;
		bBagReleased = false;
		BagPhase = EBagPhase::Turning;
		BagPhaseTime = 0.f;
		const FVector2f To = Flat2(BagTarget) - Here();
		BagAimYaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)) - 90.f; // tower front is +Y
	}

	void AdvanceBag(float Dt, bool bFighting)
	{
		// Wait until his current bag on the map is gone. The throw itself still ends.
		if (BagPhase != EBagPhase::Throwing && FHandbags::HasActiveBag(R, &T))
		{
			BagCooldown = EffectiveBagEvery() / T.Rate;
			return;
		}
		if (BagCooldown > 0.f && BagPhase == EBagPhase::Waiting)
		{
			if (bFighting) BagCooldown = FMath::Max(BagCooldown - Dt * T.Rate, 0.f);
			return;
		}

		if (BagPhase == EBagPhase::Waiting)
		{
			if (!bFighting) return;
			ActiveBagName = FHandbags::BagForTier(FMath::Max(A, B));
			if (CanHoldInHands())
			{
				BagPhase = EBagPhase::Taking;
				BagPhaseTime = 0.f;
				const FName TakeClip = ActiveBagName == "Purse" ? FName("PurseTake") : FName("BagTake");
				Play(TakeClip);
				R.Noise("DecoyBagTake", T.GetActorLocation() + FVector(0, 0, 900));
			}
			else
			{
				BagPhase = EBagPhase::Holding;
				BagPhaseTime = 0.f;
			}
			return;
		}

		if (BagPhase == EBagPhase::Taking)
		{
			BagPhaseTime += Dt;
			const float Len = ActiveBagName == "Purse" ? 0.9f : 1.0f;
			if (BagPhaseTime >= Len) { BagPhase = EBagPhase::Holding; BagPhaseTime = 0.f; }
			return;
		}

		if (BagPhase == EBagPhase::Holding)
		{
			BagPhaseTime += Dt;
			if (!bFighting || bToppling) return;

			// Look for the thickest crowd at most twice a second.
			CrowdPoll -= Dt;
			if (CrowdPoll > 0.f) return;
			CrowdPoll = 0.5f;

			ActiveBagName = FHandbags::BagForTier(FMath::Max(A, B));
			FVector Land;
			FSurfer* Seed = nullptr;
			const int32 MinCrowd = EffectiveBagLeast();
			if (FindBagCrowd(R, Here(), EffectiveBagReach() * 100.f, BagAcceptsHunters(false), MinCrowd, 2.8f, Land, Seed))
				BeginBagThrow(Land, false, Seed ? Seed->Id : INDEX_NONE);
			return;
		}

		if (BagPhase == EBagPhase::Turning)
		{
			BagPhaseTime += Dt;
			UpdateAimAhead(1.6f + ReleaseTimeForClip(ThrowClipForStyle()));
			const float CurYaw = T.GetActorRotation().Yaw;
			const float NextYaw = FMath::FixedTurn(CurYaw, BagAimYaw, TurnRateDeg * Dt);
			T.SetActorRotation(FRotator(0.f, NextYaw, 0.f));
			if (FMath::Abs(FMath::FindDeltaAngleDegrees(NextYaw, BagAimYaw)) < 3.f || BagPhaseTime >= 0.55f)
			{
				BagPhase = EBagPhase::Throwing;
				BagPhaseTime = 0.f;
				bBagReleased = false;
				ActiveThrowClip = ThrowClipForStyle();
				Play(ActiveThrowClip);
				R.Noise(ThrowSoundForStyle(), T.GetActorLocation() + FVector(0, 0, 900));
			}
			return;
		}

		if (BagPhase == EBagPhase::Throwing)
		{
			BagPhaseTime += Dt;
			const float ReleaseAt = ReleaseTimeForClip(ActiveThrowClip);
			if (!bBagReleased)
			{
				UpdateAimAhead(FMath::Max(0.2f, ReleaseAt - BagPhaseTime) + FPhony::FlightSeconds);
				const float CurYaw = T.GetActorRotation().Yaw;
				T.SetActorRotation(FRotator(0.f, FMath::FixedTurn(CurYaw, BagAimYaw, TurnRateDeg * Dt), 0.f));
				if (BagPhaseTime >= ReleaseAt)
				{
					bBagReleased = true;
					FHandbags::ClearHeld(R, &T);
					ReleaseBagNow();
				}
			}
			const FTowerMove* M = AllMoves() ? AllMoves()->Find(ActiveThrowClip) : nullptr;
			const float ClipEnd = M ? M->Seconds : 1.7f;
			if (BagPhaseTime >= ClipEnd)
			{
				BagPhase = EBagPhase::Waiting;
				BagPhaseTime = 0.f;
				BagCooldown = EffectiveBagEvery() / T.Rate;
			}
		}
	}

	void UpdateAimAhead(float LeadSeconds)
	{
		if (BagSeedId == INDEX_NONE) return;
		const FSurfer* Seed = C->Find(BagSeedId);
		if (!Seed || Seed->bDead) return;
		const FVector2f Ahead = C->Farther(*Seed, Seed->Info->Speed * 100.f * LeadSeconds);
		FVector Fresh;
		if (FHandbags::FindLandingSpot(R, Here(), Ahead, float(Seed->Pos.Z), Fresh))
		{
			BagTarget = Fresh;
			const FVector2f To = Flat2(BagTarget) - Here();
			BagAimYaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)) - 90.f;
		}
	}

	void ReleaseBagNow()
	{
		FVector FromPos = RestSpot(A >= 6 ? FName("A5_Shop") : B >= 1 ? FName("S1_Glove_R") : FName("BP_Hand_R"));
		int32 StartFlyFrame = 9;
		float ReleaseScale = A >= 6 ? 0.55f : 1.f;
		if (const FTowerMoves* AllM = AllMoves())
		{
			if (const FTowerMove* M = AllM->Find(ActiveThrowClip))
			{
				const FBagFlight* Fl = M->Bag.Flight.Find(ActiveBagName);
				if (!Fl && M->Bag.Flight.Num()) Fl = &M->Bag.Flight.CreateConstIterator().Value();
				if (Fl)
				{
					FromPos = T.GetActorTransform().TransformPosition(Fl->Root);
					StartFlyFrame = Fl->FlyFrame;
				}
				FTransform EndLocal;
				if (M->Bag.LetGo > 0.f && SampleBagTrack(M, AllM->Fps, ActiveBagName, M->Bag.LetGo - 0.005f, EndLocal))
					ReleaseScale = FMath::Clamp(float(EndLocal.GetScale3D().X), 0.35f, 1.f);
			}
		}

		TWeakObjectPtr<ATowerActor> WeakMe = &T;
		FBagSpec Spec;
		Spec.Owner = &T;
		Spec.SizeName = ActiveBagName;
		Spec.From = FromPos;
		Spec.To = BagTarget;
		Spec.PullRadius = EffectiveBagPull();
		Spec.MaxSeconds = EffectiveBagSeconds();
		Spec.StartScale = ReleaseScale;
		Spec.FlyStartFrame = StartFlyFrame;
		Spec.bHunters = BagAcceptsHunters(bBagForCar);
		Spec.OnDone = [this, WeakMe]()
		{
			if (WeakMe.IsValid()) BagCooldown = EffectiveBagEvery() / T.Rate;
		};
		FHandbags::Launch(R, MoveTemp(Spec));
	}

	void UpdateHeldBagVisual()
	{
		if (T.IsKnockedOut() || MergedTowers::Whole(R, T) || RocketState != ERocketState::None || bToppling)
		{
			FHandbags::ClearHeld(R, &T);
			return;
		}

		// With gloves or Superstar 6, show a small hovering handbag ready sign over his head while waiting for a crowd.
		if (!CanHoldInHands() && (BagPhase == EBagPhase::Holding || BagPhase == EBagPhase::Turning))
		{
			const float Bob = FMath::Sin(VisualClock * 3.5f) * 35.f;
			const FVector SignAt = T.GetActorLocation() + FVector(0.f, 0.f, (A >= 6 ? 2550.f : 1650.f) + Bob);
			const FQuat Spin(FVector::UpVector, VisualClock * 1.4f);
			FHandbags::RegisterHeld(R, &T, ActiveBagName, FTransform(Spin, SignAt, FVector(0.45f)), VisualClock, FName(*(ActiveBagName.ToString() + TEXT("_Idle"))));
			return;
		}

		FName ActiveClip = NAME_None;
		float ClipSec = BagPhaseTime;
		if (BagPhase == EBagPhase::Taking) ActiveClip = ActiveBagName == "Purse" ? FName("PurseTake") : FName("BagTake");
		else if (BagPhase == EBagPhase::Holding || BagPhase == EBagPhase::Turning)
		{
			if (!CanHoldInHands()) { FHandbags::ClearHeld(R, &T); return; }
			ActiveClip = ActiveBagName == "Purse" ? FName("PurseHold") : FName("BagHold");
			ClipSec = FMath::Fmod(BagPhaseTime, ActiveBagName == "Purse" ? 1.5f : 3.0f);
		}
		else if (BagPhase == EBagPhase::Throwing && !bBagReleased) ActiveClip = ActiveThrowClip;
		else { FHandbags::ClearHeld(R, &T); return; }

		if (const float LiveTime = Playing(ActiveClip); LiveTime >= 0.f) ClipSec = LiveTime;

		const FTowerMoves* AllM = AllMoves();
		const FTowerMove* M = AllM ? AllM->Find(ActiveClip) : nullptr;
		FTransform BagLocal;
		if (SampleBagTrack(M, AllM ? AllM->Fps : 30.f, ActiveBagName, ClipSec, BagLocal))
		{
			const int32 ParentIdx = Piece(M->Bag.On);
			const FTransform ParentWorld = ParentIdx != INDEX_NONE ? T.PieceWorldTransform(ParentIdx) : T.GetActorTransform();
			FHandbags::RegisterHeld(R, &T, ActiveBagName, BagLocal * ParentWorld, VisualClock);
		}
		else if (BagPhase == EBagPhase::Holding || BagPhase == EBagPhase::Turning)
		{
			// Fallback when tower_moves.json isn't rebuilt with phony-bag-moves yet.
			const FVector HandAt = Spot("BP_Hand_R");
			FHandbags::RegisterHeld(R, &T, ActiveBagName, FTransform(T.GetActorQuat(), HandAt - FVector(0, 0, 120)), VisualClock);
		}
		else
		{
			FHandbags::ClearHeld(R, &T);
		}
	}

	// ---- state
	int32 LureId = 0;
	float HomeYaw = 0.f, VisualClock = 0.f;
	bool bWasMerged = false;

	// Tomato
	bool bTomatoPending = false, bTomatoFlying = false;
	float TomatoTimer = 0.f, TomatoFlyTime = 0.f, TomatoFlyLen = 0.5f, SplatTimer = 0.f;
	int32 TomatoTargetId = INDEX_NONE;
	FVector TomatoFrom = FVector::ZeroVector, TomatoTo = FVector::ZeroVector, TomatoTargetPos = FVector::ZeroVector;
	UStaticMeshComponent* TomatoMesh = nullptr;
	UStaticMeshComponent* SplatMesh = nullptr;

	// Flashes
	float FlashShowTimer = 0.f;

	// Topple
	bool bToppling = false, bToppleHit1 = false, bToppleHit2 = false;
	float ToppleTime = 0.f, TopplePower = 1.f;
	FVector2f ToppleWorldDir = FVector2f(0.f, 1.f);

	// Rocket
	ERocketState RocketState = ERocketState::None;
	float RocketCooldown = 14.f, RocketTime = 0.f;
	FVector RocketTarget = FVector::ZeroVector;
	int32 RocketBagId = 0;
	UStaticMeshComponent* XMarkMesh = nullptr;
	UStaticMeshComponent* XShadowMesh = nullptr;

	// Bag
	EBagPhase BagPhase = EBagPhase::Waiting;
	FName ActiveBagName = "Purse", ActiveThrowClip = NAME_None;
	float BagCooldown = 5.f, BagPhaseTime = 0.f, CrowdPoll = 0.f, BagAimYaw = 0.f;
	FVector BagTarget = FVector::ZeroVector;
	int32 BagSeedId = INDEX_NONE;
	bool bBagForCar = false, bBagReleased = false, bBagInterrupted = false;
};

// ---------------------------------------------------------------- four merged towers with Big Phony

namespace
{
	enum class EMergedBagPhase : uint8 { Cooldown, Ready, Throwing };

	struct FMergedBagState
	{
		EMergedBagPhase Phase = EMergedBagPhase::Cooldown;
		float Cooldown = 6.f, Poll = 0.f, ThrowTime = 0.f, Clock = 0.f;
		FVector Target = FVector::ZeroVector;
		bool bReleased = false, bHunters = false;
	};

	TMap<const FMergedAct*, FMergedBagState> MergedBags;

	struct FMergedBagProfile
	{
		FName ReadyClip, WaitClip, ThrowClip, Sound;
		float ReleaseSec = 0.6f, ClipEndSec = 2.0f, HeldZOffset = 0.f;
		int32 FlyStartFrame = 9;
		EBagTwist Twist = EBagTwist::None;
	};

	bool ProfileForMerge(const FMergeInfo& Info, FMergedBagProfile& Out)
	{
		if (Info.Name == "DunkTank") { Out = { NAME_None, NAME_None, "Bag", "DunkBag", 22.f / 30.f, 60.f / 30.f, 0.f, 9, EBagTwist::Wet }; return true; }
		if (Info.Name == "WackyWalter") { Out = { NAME_None, NAME_None, "Throw", "WalterBag", 31.f / 30.f, 100.f / 30.f, -330.f, 9, EBagTwist::Push }; return true; }
		if (Info.Name == "FreeSamples") { Out = { "BagReady", NAME_None, "BagThrow", "SamplesBag", 16.f / 30.f, 60.f / 30.f, 0.f, 21, EBagTwist::Slow }; return true; }
		if (Info.Name == "BugZapper") { Out = { "BagUp", "BagWait", "BagThrow", "ZapperBag", 14.f / 30.f, 60.f / 30.f, 0.f, 9, EBagTwist::Shock }; return true; }
		return false;
	}

	float TwistValueOf(const FMergeInfo& Info, EBagTwist Twist)
	{
		if (Twist == EBagTwist::Push) return Info.BagPush;
		if (Twist == EBagTwist::Slow) return Info.BagSlowSeconds;
		if (Twist == EBagTwist::Shock) return Info.BagShock;
		return 0.f;
	}
}

void FPhony::MergedStop(FMergedAct& Merged, bool bRemoveBags)
{
	MergedBags.Remove(&Merged);
	const UWorld* World = Merged.OwnerTower().GetWorld();
	if (World && !World->bIsTearingDown) FHandbags::ForgetOwner(Merged.OwnerRound(), &Merged.OwnerTower(), bRemoveBags);
}

void FPhony::MergedTick(FMergedAct& Merged, float Dt)
{
	FMergedBagProfile Prof;
	if (!ProfileForMerge(Merged.Merge, Prof)) return;

	ARoundGame& Round = Merged.OwnerRound();
	ATowerActor& Tower = Merged.OwnerTower();
	if (Tower.IsKnockedOut()) { MergedStop(Merged, false); return; }

	FMergedBagState& St = MergedBags.FindOrAdd(&Merged);
	St.Clock += Dt;
	const bool bFighting = Round.GetPhase() == ERoundPhase::Fighting;

	// Determine the Big Phony half for reach (if Stuntman 6 has 999 m, the longer reach counts!) and Superstar 4 hunters flag.
	const ATowerActor* DecoyHalf = nullptr;
	for (int32 i = 0; i < 2; ++i)
		if (const ATowerActor* H = Merged.Part(i); H && H->Info && H->Info->Name == "Decoy") DecoyHalf = H;

	const float DecoyReach = DecoyHalf ? (DecoyHalf->Stat("BagReach", 75.f) >= 500.f ? DecoyHalf->Stat("BagReach") : FPhony::BagReach * DecoyHalf->Reach) : FPhony::BagReach;
	const float ReachM = FMath::Max(DecoyReach, Merged.Merge.BagReach);
	const bool bHunters = FPhony::CarHunters == 2 || (FPhony::CarHunters == 1 && DecoyHalf && DecoyHalf->Stat("LuresAll") > 0.f);

	// Show held bag on the merged tower's "bag" spot when ready or before release.
	const bool bShowHeld = (St.Phase == EMergedBagPhase::Ready) || (St.Phase == EMergedBagPhase::Throwing && !St.bReleased);
	if (bShowHeld)
	{
		FTransform SpotXform;
		if (Merged.MergedBagSpot(SpotXform))
		{
			if (Prof.HeldZOffset != 0.f) SpotXform.AddToTranslation(FVector(0.f, 0.f, Prof.HeldZOffset));
			FHandbags::RegisterHeld(Round, &Tower, "HandbagBig", SpotXform, St.Clock, "HandbagBig_Idle");
		}
	}
	else
	{
		FHandbags::ClearHeld(Round, &Tower);
	}

	if (FHandbags::HasActiveBag(Round, &Tower))
	{
		St.Cooldown = FPhony::BagEvery / FMath::Max(Tower.Rate, 0.2f);
		return;
	}

	if (St.Phase == EMergedBagPhase::Cooldown)
	{
		if (!bFighting) return;
		St.Cooldown -= Dt * Tower.Rate;
		if (St.Cooldown <= 0.f)
		{
			St.Phase = EMergedBagPhase::Ready;
			if (!Merged.IsAttacking() && !Prof.ReadyClip.IsNone() && FMergedArt::Seconds(Merged.Merge.Name, Prof.ReadyClip) > 0.f)
				Merged.StartClip(Prof.ReadyClip);
		}
		return;
	}

	if (St.Phase == EMergedBagPhase::Ready)
	{
		if (!Merged.IsAttacking() && !Prof.WaitClip.IsNone() && Merged.CurrentClip() == "Idle" && FMergedArt::Seconds(Merged.Merge.Name, Prof.WaitClip) > 0.f)
			Merged.StartClip(Prof.WaitClip);

		if (!bFighting || Merged.IsAttacking()) return;

		St.Poll -= Dt;
		if (St.Poll > 0.f) return;
		St.Poll = 0.5f;

		FVector Land;
		FSurfer* Seed = nullptr;
		const FVector2f Center = Flat2(Tower.GetActorLocation());
		if (FindBagCrowd(Round, Center, ReachM * 100.f, bHunters, FMath::Max(1, FPhony::BagLeast), 2.4f, Land, Seed))
		{
			St.Phase = EMergedBagPhase::Throwing;
			St.ThrowTime = 0.f;
			St.bReleased = false;
			St.Target = Land;
			St.bHunters = bHunters;
			if (FMergedArt::Seconds(Merged.Merge.Name, Prof.ThrowClip) > 0.f) Merged.StartClip(Prof.ThrowClip);
			Round.Noise(Prof.Sound, Tower.GetActorLocation() + FVector(0, 0, 1200));
		}
		return;
	}

	if (St.Phase == EMergedBagPhase::Throwing)
	{
		St.ThrowTime += Dt;
		if (!St.bReleased && St.ThrowTime >= Prof.ReleaseSec)
		{
			St.bReleased = true;
			FHandbags::ClearHeld(Round, &Tower);
			FTransform SpotXform;
			const FVector FromPos = Merged.MergedBagSpot(SpotXform) ? SpotXform.GetLocation() : (Tower.GetActorLocation() + FVector(0, 0, 1200));

			FBagSpec Spec;
			Spec.Owner = &Tower;
			Spec.SizeName = "HandbagBig";
			Spec.From = FromPos;
			Spec.To = St.Target;
			Spec.PullRadius = FPhony::BagPull;
			Spec.MaxSeconds = FPhony::BagSeconds;
			Spec.FlyStartFrame = Prof.FlyStartFrame;
			Spec.bHunters = St.bHunters;
			Spec.bFromMerged = true;
			Spec.Twist = Prof.Twist;
			Spec.TwistValue = TwistValueOf(Merged.Merge, Prof.Twist);
			FHandbags::Launch(Round, MoveTemp(Spec));
		}
		if (St.ThrowTime >= Prof.ClipEndSec)
		{
			St.Phase = EMergedBagPhase::Cooldown;
			St.Cooldown = FPhony::BagEvery / FMath::Max(Tower.Rate, 0.2f);
		}
	}
}

// ---------------------------------------------------------------- public FPhony helpers & factory

TArray<FString> FPhony::MoveNames()
{
	TArray<FString> Out;
	for (const TCHAR* N : PhonyMoveNames) Out.Add(N);
	return Out;
}

FString FPhony::Ask(ARoundGame& Round, FName What)
{
	const ABuggyPawn* Car = Round.Car();
	const FVector Ref = Car ? Car->GetActorLocation() : FVector(Round.Map().Tank.X, Round.Map().Tank.Y, 0.0);
	FPhonyAct* Best = nullptr;
	double BestD2 = TNumericLimits<double>::Max();
	for (FPhonyAct* Act : AllPhonies)
	{
		if (!Act || Act->Where() != &Round) continue;
		const double D2 = FVector::DistSquared2D(Act->Tower().GetActorLocation(), Ref);
		if (D2 < BestD2) { BestD2 = D2; Best = Act; }
	}
	return Best ? Best->HandleAsk(What) : FString(TEXT("Put Big Phony somewhere first"));
}

TSharedPtr<FTowerAct> MakePhony(ATowerActor& Tower) { return MakeShared<FPhonyAct>(Tower); }
