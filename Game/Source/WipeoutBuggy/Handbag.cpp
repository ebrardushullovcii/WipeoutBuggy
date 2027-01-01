// Nana's Handbag and false teeth: flight, landing, attraction, nested bursts, merged tower twists, plain fallback, and RoundSave.
#include "Handbag.h"
#include "PhoneUnseen.h"
#include "ViewCull.h"
#include "TowerSquares.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "FxField.h"
#include "GameData.h"
#include "InstancePool.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MovingWater.h"
#include "PhonyAct.h"
#include "PropArt.h"
#include "RoundGame.h"
#include "ShoreKit.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor TealCol(0.05f, 0.56f, 0.56f), GoldCol(0.95f, 0.72f, 0.14f), RedCol(0.86f, 0.16f, 0.22f);
	const FLinearColor YellowCol(0.96f, 0.80f, 0.14f), WhiteCol(0.95f, 0.94f, 0.90f), PinkCol(0.92f, 0.42f, 0.52f);
	const FLinearColor FrostCol(0.45f, 0.85f, 1.f), VioletCol(0.55f, 0.35f, 1.f), WindCol(0.85f, 0.94f, 1.f);

	constexpr float BagFps = 30.f;
	constexpr float BurstPopDelay = 9.f / BagFps;   // frame 9 of _Burst: next bag or teeth pops out
	constexpr float LandClipLen = 27.f / BagFps;
	constexpr float PopClipLen = 24.f / BagFps;
	constexpr float BurstClipLen = 59.f / BagFps;
	constexpr float TeethPopLen = 24.f / BagFps;
	constexpr float TeethGoneLen = 30.f / BagFps;
	constexpr float TeethSpeedCm = 340.f;           // 1.36 m per 0.4 s loop so its trainers never slide

	enum class EBagStagePhase : uint8 { Fly, Land, PopWait, PopOut, Ground };
	enum class ETeethPhase : uint8 { Wait, PopOut, Chatter, Gone };

	struct FBagTableRow
	{
		FName Name;
		int32 FromTier = 0, Holds = 8;
		float Health = 42.f, HealthPerWave = 4.2f;
		TArray<float> Shares;
	};

	TArray<FBagTableRow> ReadBagTable()
	{
		TArray<FBagTableRow> Rows;
		const FDataTableFile& Tbl = FGameData::Get().Table("handbags");
		for (const FDataRow& Row : Tbl.Rows)
		{
			FBagTableRow Out;
			Out.Name = FName(*Row.Cells[0]);
			Out.FromTier = Row.Int("FromTier");
			Out.Holds = FMath::Max(Row.Int("Holds"), 1);
			Out.Health = FMath::Max(Row.Num("Health"), 1.f);
			Out.HealthPerWave = FMath::Max(Row.Num("HealthPerWave"), 0.f);
			TArray<FString> Parts;
			Row.Text("Shares").ParseIntoArray(Parts, TEXT(";"));
			for (const FString& Part : Parts)
			{
				const float V = FCString::Atof(*Part);
				if (V > 0.f) Out.Shares.Add(V);
			}
			if (Out.Shares.IsEmpty()) Out.Shares.Add(1.f);
			Rows.Add(MoveTemp(Out));
		}
		if (Rows.IsEmpty())
		{
			Rows.Add({ "Purse", 0, 8, 42.f, 4.2f, { 1.f } });
			Rows.Add({ "HandbagSmall", 3, 12, 78.f, 7.8f, { 0.75f, 0.25f } });
			Rows.Add({ "HandbagBig", 5, 15, 120.f, 12.f, { 0.6f, 0.3f, 0.1f } });
		}
		return Rows;
	}

	FBagTableRow FindBagRow(FName BagName)
	{
		const TArray<FBagTableRow> Rows = ReadBagTable();
		for (const FBagTableRow& Row : Rows) if (Row.Name == BagName) return Row;
		return Rows[0];
	}

	TArray<FName> StageChainFor(FName TopName)
	{
		if (TopName == "HandbagBig") return { "HandbagBig", "HandbagSmall", "Purse" };
		if (TopName == "HandbagSmall") return { "HandbagSmall", "Purse" };
		return { "Purse" };
	}

	int32 BagVariant(FName StageName) { return StageName == "HandbagBig" ? 1 : StageName == "HandbagSmall" ? 2 : 3; }
	int32 PopVariant(FName StageName) { return StageName == "HandbagSmall" ? 1 : 2; }
	float RingForStage(FName StageName) { return StageName == "HandbagBig" ? 1.7f : StageName == "HandbagSmall" ? 1.15f : 0.85f; }
	FName ClipNamed(FName Piece, const TCHAR* Suffix) { return FName(*(Piece.ToString() + Suffix)); }

	void PlayBagVariantSound(ARoundGame& Round, const TCHAR* BaseName, int32 Variant, const FVector& At, float Volume = 1.f)
	{
		Round.Noise(FName(*FString::Printf(TEXT("%s#%d"), BaseName, FMath::Clamp(Variant, 1, 3))), At, Volume);
	}

	float YawToCamera(const ARoundGame& Round, const FVector& From)
	{
		if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(&Round, 0))
		{
			const FVector D = Cam->GetCameraLocation() - From;
			if (D.SizeSquared2D() > 1.0) return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X));
		}
		if (const ABuggyPawn* Car = Round.Car())
		{
			const FVector D = Car->GetActorLocation() - From;
			if (D.SizeSquared2D() > 1.0) return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X));
		}
		return 0.f;
	}

	struct FActiveBag
	{
		int32 Id = 0;
		TWeakObjectPtr<ATowerActor> Owner;
		FName SizeName = "Purse";
		TArray<FName> Stages;
		TArray<float> StageMaxHp;
		int32 StageIdx = 0;
		float StageHp = 42.f;
		float TotalHp = 42.f;

		EBagStagePhase Phase = EBagStagePhase::Fly;
		FVector From = FVector::ZeroVector, To = FVector::ZeroVector, At = FVector::ZeroVector;
		float Yaw = 0.f;
		float FlightSec = 1.6f, ArchCm = 600.f, PhaseTime = 0.f, LandAge = 0.f, MaxSeconds = 12.f;
		float PullRadius = 20.f, StartScale = 1.f;
		int32 Holds = 8, FlyStartFrame = 0;
		int32 AttractionId = 0;
		bool bHunters = false, bFromMerged = false;
		EBagTwist Twist = EBagTwist::None;
		float TwistValue = 0.f;
		TFunction<void()> OnDone;
		FPropMemo Memo;

		FName CurrentStage() const { return Stages.IsValidIndex(StageIdx) ? Stages[StageIdx] : FName("Purse"); }
	};

	struct FBurstGhost
	{
		FName Piece = "Purse";
		FVector At = FVector::ZeroVector;
		float Yaw = 0.f, Time = 0.f;
		FPropMemo MainMemo, StuffMemo;
	};

	struct FTeethRunner
	{
		ETeethPhase Phase = ETeethPhase::Wait;
		FVector At = FVector::ZeroVector;
		FVector2f Dir = FVector2f(1.f, 0.f);
		float Yaw = 0.f, Time = 0.f, ChatterDuration = 2.4f;
		bool bShowOnly = false;
		FPropMemo Memo;
	};

	struct FHeldEntry
	{
		TWeakObjectPtr<const ATowerActor> Owner;
		FName BagName = "Purse";
		FName ClipOverride;
		FTransform WorldAt = FTransform::Identity;
		float ClipTime = 0.f;
		uint64 SeenFrame = 0;
		FPropMemo Memo;
	};

	struct FPlainPool
	{
		FInstancePool Cube, Sphere;
		TWeakObjectPtr<UInstancedStaticMeshComponent> CubeMesh, SphereMesh;

		void Begin(ARoundGame& Round)
		{
			const auto Ensure = [&](FInstancePool& Pool, TWeakObjectPtr<UInstancedStaticMeshComponent>& WeakMesh, const TCHAR* ShapeName)
			{
				if (!WeakMesh.IsValid() && Round.Fx())
				{
					if (UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), ShapeName, ShapeName)).TryLoad()))
					{
						UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
						WeakMesh = FInstancePool::Make(Round.Fx(), Mesh, 5, true, false, 16, Paint);
					}
					Pool.Mesh = WeakMesh.Get();
				}
				Pool.Begin();
			};
			Ensure(Cube, CubeMesh, TEXT("Cube"));
			Ensure(Sphere, SphereMesh, TEXT("Sphere"));
		}

		void End() { Cube.End(); Sphere.End(); }

		void DrawFallbackBag(FName Piece, const FTransform& Where)
		{
			const FLinearColor MainCol = Piece == "HandbagBig" ? TealCol : Piece == "HandbagSmall" ? RedCol : YellowCol;
			const FVector BodyScale = Piece == "HandbagBig" ? FVector(2.8, 1.5, 2.2) : Piece == "HandbagSmall" ? FVector(1.7, 1.1, 1.5) : FVector(1.2, 0.7, 1.0);
			Cube.Add(FTransform(FQuat::Identity, FVector(0, 0, BodyScale.Z * 50.0), BodyScale) * Where, { MainCol.R, MainCol.G, MainCol.B, 0.1f, 1.f });
			Cube.Add(FTransform(FQuat::Identity, FVector(0, 0, BodyScale.Z * 102.0), FVector(BodyScale.X * 0.75, BodyScale.Y * 0.28, 0.25)) * Where, { GoldCol.R, GoldCol.G, GoldCol.B, 0.35f, 1.f });
			if (Piece == "HandbagBig")
				Sphere.Add(FTransform(FQuat::Identity, FVector(0, BodyScale.Y * 52.0, BodyScale.Z * 58.0), FVector(0.55, 0.2, 0.55)) * Where, { GoldCol.R, GoldCol.G, GoldCol.B, 0.7f, 1.f });
		}

		void DrawFallbackTeeth(const FTransform& Where)
		{
			Sphere.Add(FTransform(FQuat::Identity, FVector(0, 0, 52.0), FVector(1.0, 0.9, 0.6)) * Where, { PinkCol.R, PinkCol.G, PinkCol.B, 0.1f, 1.f });
			Cube.Add(FTransform(FQuat::Identity, FVector(0, 35.0, 50.0), FVector(0.85, 0.4, 0.28)) * Where, { WhiteCol.R, WhiteCol.G, WhiteCol.B, 0.2f, 1.f });
		}
	};

	struct FBagWorld
	{
		TWeakObjectPtr<const ARoundGame> Round;
		int32 Serial = -1;
		int32 NextBagId = 1;
		TArray<FActiveBag> Bags;
		TArray<FBurstGhost> Bursts;
		TArray<FTeethRunner> Teeth;
		TArray<FHeldEntry> Held;
		FPlainPool Fallback;
	};

	FBagWorld BagFieldState;

	FBagWorld& FieldOf(const ARoundGame& Round)
	{
		if (BagFieldState.Round.Get() != &Round || BagFieldState.Serial != Round.Serial)
		{
			// The stand-in shapes live on the effect field, which outlives a round. A fresh pool would leave the last round's shapes standing there forever,
			// and make two more groups for every round.
			FPlainPool Kept = MoveTemp(BagFieldState.Fallback);
			const bool bSameField = Kept.CubeMesh.IsValid() && Kept.SphereMesh.IsValid() && Kept.CubeMesh->GetOwner() == Round.Fx() && Kept.SphereMesh->GetOwner() == Round.Fx();
			BagFieldState = FBagWorld();
			if (bSameField) BagFieldState.Fallback = MoveTemp(Kept);
			BagFieldState.Round = &Round;
			BagFieldState.Serial = Round.Serial;
		}
		return BagFieldState;
	}

	float CurrentWaterZ(const ARoundGame& Round)
	{
		float Level = float(ADriveMap::WaterAt(Round.GetWorld()));
		if (const ACrowd* Crowd = Round.Crowd(); Crowd && Crowd->Grid.IsLoaded()) Level = FMath::Max(Level, Crowd->Grid.Water());
		Level = FMath::Max(Level, AMovingWater::DryZ);
		if (const AMovingWater* Moving = AMovingWater::Get(Round.GetWorld()); Moving && Moving->HasRise()) Level = FMath::Max(Level, Moving->Metres() * 100.f);
		return Level;
	}

	bool CheckLandingPoint(ARoundGame& Round, const FVector2f& FromTower, const FVector2f& Candidate, float NearZ, float WaterZ, FVector& OutSpot)
	{
		ACrowd* Crowd = Round.Crowd();
		if (!Crowd) return false;
		if (FVector2f::Distance(Candidate, Round.Map().Tank) < 2500.f) return false;
		if (FVector2f::Distance(Candidate, FromTower) < 1000.f) return false;
		if (FHandbags::TooCloseToBag(Round, Candidate, 4000.f)) return false;

		float GroundZ = NearZ;
		if (Crowd->Grid.IsLoaded())
		{
			if (!Crowd->Grid.CanWalk(Candidate)) return false;
			GroundZ = Crowd->Ground(Candidate, NearZ);
		}
		else
		{
			if (!FShore::CanStand(Round, Candidate, NearZ, GroundZ)) return false;
		}
		if (GroundZ < WaterZ + 15.f) return false;
		OutSpot = FVector(Candidate.X, Candidate.Y, GroundZ);
		return true;
	}

	void ApplyMergedBurstTwist(ARoundGame& Round, const FActiveBag& Bag, const TArray<FSurfer*>& FansList)
	{
		ACrowd* Crowd = Round.Crowd();
		if (!Crowd || Bag.Twist == EBagTwist::None) return;
		const int32 OwnerIdx = Bag.Owner.IsValid() ? Bag.Owner->Index : INDEX_NONE;
		const FDamageFrom FromTower = { OwnerIdx, NAME_None };

		if (Bag.Twist == EBagTwist::Push && Bag.TwistValue > 0.f)
		{
			for (FSurfer* S : FansList) if (S && !S->bDead) Crowd->Push(*S, Bag.TwistValue, FVector2f::ZeroVector, OwnerIdx, true);
			if (Round.Fx()) { Round.Fx()->Ring(Bag.At + FVector(0, 0, 35), 900.f, WindCol, 0.5f); Round.Fx()->Burst(Bag.At + FVector(0, 0, 80), 22, 1.1f, WindCol, WhiteCol, 0.1f); }
			Round.Noise("FanGust", Bag.At);
		}
		else if (Bag.Twist == EBagTwist::Slow && Bag.TwistValue > 0.f)
		{
			for (FSurfer* S : FansList) if (S && !S->bDead) Crowd->Chill(*S, 0.5f, Bag.TwistValue, OwnerIdx);
			if (Round.Fx()) { Round.Fx()->Ring(Bag.At + FVector(0, 0, 35), 750.f, FrostCol, 0.55f); Round.Fx()->Burst(Bag.At + FVector(0, 0, 80), 24, 1.0f, FrostCol, WhiteCol, 0.25f); }
			Round.Noise("FreezeHit", Bag.At);
		}
		else if (Bag.Twist == EBagTwist::Shock && Bag.TwistValue > 0.f)
		{
			TArray<FSurfer*> HitList = Crowd->Gather(FVector2f(Bag.At.X, Bag.At.Y), 600.f);
			int32 Zaps = 0;
			for (FSurfer* S : HitList)
			{
				if (!S || S->bDead) continue;
				if (Round.Fx() && Zaps < 8) { Round.Fx()->Bolt(Bag.At + FVector(0, 0, 120), S->Pos + FVector(0, 0, 90), 28.f, VioletCol, S->Id * 17 + Zaps); ++Zaps; }
				Crowd->Hurt(*S, Bag.TwistValue, FromTower);
			}
			if (Round.Fx()) { Round.Fx()->Ring(Bag.At + FVector(0, 0, 40), 600.f, VioletCol, 0.45f); Round.Fx()->Burst(Bag.At + FVector(0, 0, 90), 28, 1.2f, VioletCol, GoldCol, 0.6f); }
			Round.Noise("ZapperZap", Bag.At, 1.15f);
		}
	}

	void SpawnBurstVisual(FBagWorld& Field, ARoundGame& Round, FName Piece, const FVector& At, float Yaw)
	{
		FBurstGhost& Ghost = Field.Bursts.AddDefaulted_GetRef();
		Ghost.Piece = Piece; Ghost.At = At; Ghost.Yaw = Yaw; Ghost.Time = 0.f;
		PlayBagVariantSound(Round, TEXT("bag_bursts"), BagVariant(Piece), At);
		if (Round.Fx())
		{
			const FLinearColor MainCol = Piece == "HandbagBig" ? TealCol : Piece == "HandbagSmall" ? RedCol : YellowCol;
			Round.Fx()->Burst(At + FVector(0, 0, 90), 18, 0.9f, MainCol, GoldCol, 0.15f);
		}
	}

	void SpawnTeethFromBag(FBagWorld& Field, const FVector& At, const FVector2f& Dir, float WaitSeconds, float ChatterSeconds, bool bShowOnly)
	{
		FTeethRunner& Runner = Field.Teeth.AddDefaulted_GetRef();
		Runner.Phase = WaitSeconds > 0.f ? ETeethPhase::Wait : ETeethPhase::PopOut;
		Runner.At = At;
		Runner.Dir = Dir.IsNearlyZero() ? FVector2f(1.f, 0.f) : Dir.GetSafeNormal();
		Runner.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Runner.Dir.Y, Runner.Dir.X));
		Runner.Time = WaitSeconds;
		Runner.ChatterDuration = ChatterSeconds;
		Runner.bShowOnly = bShowOnly;
	}

	void StartBagAttraction(ARoundGame& Round, FActiveBag& Bag)
	{
		ACrowd* Crowd = Round.Crowd();
		if (!Crowd) return;
		const int32 TargetBagId = Bag.Id;
		ARoundGame* RoundPtr = &Round;

		FAttraction Pull;
		Pull.Kind = "Fooled";
		Pull.At = Bag.At;
		Pull.Reach = Bag.PullRadius;
		Pull.Ring = RingForStage(Bag.CurrentStage());
		Pull.Holds = Bag.Holds;
		Pull.Speed = 1.5f;
		Pull.Stay = FMath::Max(Bag.MaxSeconds - Bag.LandAge + 2.f, 2.f);
		Pull.Rest = FPhony::RestSeconds;
		Pull.Walk = 15.f;
		Pull.bHunters = Bag.bHunters;
		Pull.bPulls = true;
		Pull.bGroundOnly = true;
		Pull.bNoChains = true;
		Pull.bDirectWay = true;
		Pull.bKeepClip = true;
		Pull.Tower = Bag.Owner.IsValid() ? Bag.Owner->Index : INDEX_NONE;
		Pull.Clip = ESurferClip::Tug;
		Pull.Falls = [](FSurfer& Surfer)
		{
			Surfer.AngryUntil = 0;
			++FPhony::SurfersBagged;
		};
		Pull.Arrives = [RoundPtr, TargetBagId](FSurfer& Surfer)
		{
			if (!IsValid(RoundPtr) || !RoundPtr->Crowd()) return;
			FBagWorld& F = FieldOf(*RoundPtr);
			if (const FActiveBag* Found = F.Bags.FindByPredicate([TargetBagId](const FActiveBag& Item) { return Item.Id == TargetBagId; }))
				if (Found->Twist == EBagTwist::Wet) Surfer.WetUntil = FMath::Max(Surfer.WetUntil, RoundPtr->Crowd()->Clock() + 8.0);
		};
		Pull.Poke = [RoundPtr, TargetBagId](FSurfer& Surfer)
		{
			if (!IsValid(RoundPtr) || !RoundPtr->Crowd()) return;
			FBagWorld& F = FieldOf(*RoundPtr);
			FActiveBag* Found = F.Bags.FindByPredicate([TargetBagId](const FActiveBag& Item) { return Item.Id == TargetBagId; });
			if (!Found) return;
			if (Found->Twist == EBagTwist::Wet) Surfer.WetUntil = FMath::Max(Surfer.WetUntil, RoundPtr->Crowd()->Clock() + 8.0);
			const float HitDmg = FMath::Max(1.f, Surfer.Info->TowerDamage * RoundPtr->Crowd()->Force(Surfer));
			// On a square for them the bag takes longer to come apart, so they fight over it longer.
			Found->StageHp -= HitDmg / TowerSquares::Grip(*RoundPtr, Surfer, Found->Owner.IsValid() ? Found->Owner->Index : INDEX_NONE);
		};
		Bag.AttractionId = Crowd->Attract(MoveTemp(Pull));
	}

	void FinishBag(FBagWorld& Field, ARoundGame& Round, int32 BagArrayIdx, bool bSpawnTeeth, bool bApplyTwist)
	{
		if (!Field.Bags.IsValidIndex(BagArrayIdx)) return;
		FActiveBag Bag = MoveTemp(Field.Bags[BagArrayIdx]);
		Field.Bags.RemoveAt(BagArrayIdx);

		ACrowd* Crowd = Round.Crowd();
		TArray<FSurfer*> FansList;
		if (Crowd && Bag.AttractionId)
		{
			FansList = Crowd->Fans(Bag.AttractionId);
			if (bApplyTwist) ApplyMergedBurstTwist(Round, Bag, FansList);
			Crowd->StopAttracting(Bag.AttractionId);
		}
		if (bSpawnTeeth)
		{
			SpawnBurstVisual(Field, Round, Bag.CurrentStage(), Bag.At, Bag.Yaw);
			FVector2f RunDir(FMath::Cos(FMath::DegreesToRadians(Bag.Yaw)), FMath::Sin(FMath::DegreesToRadians(Bag.Yaw)));
			if (FansList.Num() && FansList[0])
			{
				const FVector2f AwayFromTank = FansList[0]->Flat() - Round.Map().Tank;
				if (!AwayFromTank.IsNearlyZero()) RunDir = AwayFromTank.GetSafeNormal();
			}
			SpawnTeethFromBag(Field, Bag.At, RunDir, BurstPopDelay, 2.4f, false);
		}
		if (Bag.OnDone) Bag.OnDone();
	}

	void UpdateBagLoops(ARoundGame& Round, const FBagWorld& Field)
	{
		AArsenal* Arms = Round.Arms();
		const ABuggyPawn* Car = Round.Car();
		if (!Arms || !Car) return;

		const FVector CarAt = Car->GetActorLocation();
		const auto NearFade = [&CarAt](const FVector& Pos)
		{
			return FMath::Square(FMath::Clamp(1.f - float(FVector::Dist(CarAt, Pos)) / 7500.f, 0.f, 1.f));
		};

		float FightVol = 0.f, StrainVol = 0.f, TeethVol = 0.f;
		ACrowd* Crowd = Round.Crowd();
		for (const FActiveBag& Bag : Field.Bags)
		{
			if (Bag.Phase != EBagStagePhase::Ground || !Crowd || !Bag.AttractionId) continue;
			const FAttraction* Attr = Crowd->Attraction(Bag.AttractionId);
			if (!Attr || Attr->There <= 0) continue;
			const float CrowdGain = FMath::Lerp(0.55f, 1.f, FMath::Clamp((float(Attr->There) - 2.f) / 13.f, 0.f, 1.f));
			const float MaxHp = Bag.StageMaxHp.IsValidIndex(Bag.StageIdx) ? Bag.StageMaxHp[Bag.StageIdx] : 1.f;
			const float Loud = NearFade(Bag.At) * CrowdGain;
			if (Bag.StageHp <= MaxHp * 0.30f) StrainVol = FMath::Max(StrainVol, Loud);
			else FightVol = FMath::Max(FightVol, Loud);
		}
		for (const FTeethRunner& Runner : Field.Teeth)
			if (Runner.Phase == ETeethPhase::Chatter) TeethVol = FMath::Max(TeethVol, NearFade(Runner.At));

		Arms->Loops.FindOrAdd("bag_fight_loop") = FightVol;
		Arms->Loops.FindOrAdd("bag_strains_loop") = StrainVol;
		Arms->Loops.FindOrAdd("bag_teeth_loop") = TeethVol;
	}
}

// ---------------------------------------------------------------- public API

FName FHandbags::BagForTier(int32 TopTier, bool bForceBig)
{
	if (bForceBig) return "HandbagBig";
	if (FPhony::WhichBag == 1) return "Purse";
	if (FPhony::WhichBag == 2) return "HandbagSmall";
	if (FPhony::WhichBag == 3) return "HandbagBig";
	const TArray<FBagTableRow> Rows = ReadBagTable();
	FName Pick = "Purse";
	int32 BestFrom = -1;
	for (const FBagTableRow& Row : Rows)
		if (Row.FromTier <= TopTier && Row.FromTier >= BestFrom) { BestFrom = Row.FromTier; Pick = Row.Name; }
	return Pick;
}

bool FHandbags::HasActiveBag(const ARoundGame& Round, const ATowerActor* Owner)
{
	const FBagWorld& Field = FieldOf(Round);
	return Field.Bags.ContainsByPredicate([Owner](const FActiveBag& Bag) { return Bag.Owner.Get() == Owner; });
}

bool FHandbags::TooCloseToBag(const ARoundGame& Round, const FVector2f& Spot, float MinDistanceCm)
{
	const float Min2 = MinDistanceCm * MinDistanceCm;
	for (const FActiveBag& Bag : FieldOf(Round).Bags)
		if (FVector2f::DistSquared(FVector2f(Bag.To.X, Bag.To.Y), Spot) < Min2) return true;
	return false;
}

bool FHandbags::FindLandingSpot(ARoundGame& Round, const FVector2f& FromTower, const FVector2f& Want, float NearZ, FVector& OutSpot)
{
	const float WaterZ = CurrentWaterZ(Round);
	if (CheckLandingPoint(Round, FromTower, Want, NearZ, WaterZ, OutSpot)) return true;

	// Search outward up to 6 m in 2 m rings (per docs/big-phony.md).
	for (float Radius = 200.f; Radius <= 600.f; Radius += 200.f)
	{
		bool bFound = false;
		float BestDist2 = MAX_flt;
		FVector BestSpot = FVector::ZeroVector;
		for (int32 k = 0; k < 12; ++k)
		{
			const float Ang = k * (2.f * PI / 12.f);
			const FVector2f Test = Want + FVector2f(FMath::Cos(Ang), FMath::Sin(Ang)) * Radius;
			FVector ValidSpot;
			if (CheckLandingPoint(Round, FromTower, Test, NearZ, WaterZ, ValidSpot))
			{
				const float D2 = FVector2f::DistSquared(Test, Want);
				if (D2 < BestDist2) { BestDist2 = D2; BestSpot = ValidSpot; bFound = true; }
			}
		}
		if (bFound) { OutSpot = BestSpot; return true; }
	}
	return false;
}

int32 FHandbags::Launch(ARoundGame& Round, FBagSpec Spec)
{
	FBagWorld& Field = FieldOf(Round);
	const FBagTableRow Row = FindBagRow(Spec.SizeName);
	const int32 WaveNum = FMath::Max(Round.Wave(), 1);
	const float TotalHealth = FMath::Max((Row.Health + Row.HealthPerWave * float(WaveNum)) * (FPhony::BagHealth / 100.f), 1.f);

	FActiveBag& Bag = Field.Bags.AddDefaulted_GetRef();
	Bag.Id = Field.NextBagId++;
	Bag.Owner = Spec.Owner;
	Bag.SizeName = Row.Name;
	Bag.Stages = StageChainFor(Row.Name);
	Bag.TotalHp = TotalHealth;
	for (int32 i = 0; i < Bag.Stages.Num(); ++i)
	{
		const float Share = Row.Shares.IsValidIndex(i) ? Row.Shares[i] : (1.f / float(Bag.Stages.Num()));
		Bag.StageMaxHp.Add(FMath::Max(TotalHealth * Share, 1.f));
	}
	Bag.StageIdx = 0;
	Bag.StageHp = Bag.StageMaxHp[0];

	Bag.Phase = EBagStagePhase::Fly;
	Bag.From = Spec.From;
	Bag.To = Spec.To;
	Bag.At = Spec.From;
	Bag.Yaw = YawToCamera(Round, Spec.To);
	Bag.FlightSec = FMath::Clamp(FPhony::FlightSeconds, 0.4f, 4.f);
	const float DistCm = float(FVector::Dist2D(Spec.From, Spec.To));
	Bag.ArchCm = FMath::Max(550.f, DistCm * 0.24f) * (FPhony::FlightArch / 100.f);
	Bag.PhaseTime = 0.f;
	Bag.LandAge = 0.f;
	Bag.MaxSeconds = FMath::Max(Spec.MaxSeconds, 2.f);
	Bag.PullRadius = FMath::Max(Spec.PullRadius, 5.f);
	Bag.StartScale = FMath::Clamp(Spec.StartScale, 0.25f, 1.f);
	Bag.Holds = FMath::Max(1, FMath::RoundToInt(float(Row.Holds) * (FPhony::BagRoom / 100.f)));
	Bag.FlyStartFrame = Spec.FlyStartFrame;
	Bag.bHunters = Spec.bHunters;
	Bag.bFromMerged = Spec.bFromMerged;
	Bag.Twist = Spec.Twist;
	Bag.TwistValue = Spec.TwistValue;
	Bag.OnDone = MoveTemp(Spec.OnDone);

	++FPhony::BagsThrown;
	Round.Noise("BagFlies", Spec.From, 1.f, FMath::Clamp(1.6f / Bag.FlightSec, 0.5f, 2.f));
	return Bag.Id;
}

bool FHandbags::GroundBagOf(const ARoundGame& Round, const ATowerActor* Owner, float& OutAge, FVector& OutAt, int32& OutBagId)
{
	const FBagWorld& Field = FieldOf(Round);
	for (const FActiveBag& Bag : Field.Bags)
	{
		if (Bag.Owner.Get() == Owner && Bag.Phase != EBagStagePhase::Fly)
		{
			OutAge = Bag.LandAge;
			OutAt = Bag.At;
			OutBagId = Bag.Id;
			return true;
		}
	}
	return false;
}

bool FHandbags::BurstAllAtOnce(ARoundGame& Round, int32 BagId)
{
	FBagWorld& Field = FieldOf(Round);
	const int32 Idx = Field.Bags.IndexOfByPredicate([BagId](const FActiveBag& Bag) { return Bag.Id == BagId; });
	if (Idx == INDEX_NONE) return false;
	const FActiveBag& TargetBag = Field.Bags[Idx];
	for (int32 s = TargetBag.StageIdx; s < TargetBag.Stages.Num() - 1; ++s)
		SpawnBurstVisual(Field, Round, TargetBag.Stages[s], TargetBag.At, TargetBag.Yaw + float(s - TargetBag.StageIdx) * 35.f);
	Field.Bags[Idx].StageIdx = Field.Bags[Idx].Stages.Num() - 1;
	FinishBag(Field, Round, Idx, true, true);
	return true;
}

void FHandbags::SpawnShowTeeth(ARoundGame& Round, const FVector& At, const FVector2f& Dir, float Seconds)
{
	FBagWorld& Field = FieldOf(Round);
	SpawnTeethFromBag(Field, At, Dir, 0.f, FMath::Max(Seconds, 1.f), true);
	Round.Noise("BagTeethOut", At, 0.9f);
}

void FHandbags::RegisterHeld(ARoundGame& Round, const ATowerActor* Owner, FName BagName, const FTransform& WorldAt, float ClipTime, FName ClipOverride)
{
	if (!Owner) return;
	FBagWorld& Field = FieldOf(Round);
	FHeldEntry* Entry = Field.Held.FindByPredicate([Owner](const FHeldEntry& Item) { return Item.Owner.Get() == Owner; });
	if (!Entry) { Entry = &Field.Held.AddDefaulted_GetRef(); Entry->Owner = Owner; }
	Entry->BagName = BagName;
	Entry->ClipOverride = ClipOverride;
	Entry->WorldAt = WorldAt;
	Entry->ClipTime = ClipTime;
	Entry->SeenFrame = GFrameCounter;
}

void FHandbags::ClearHeld(ARoundGame& Round, const ATowerActor* Owner)
{
	FieldOf(Round).Held.RemoveAll([Owner](const FHeldEntry& Item) { return !Item.Owner.IsValid() || Item.Owner.Get() == Owner; });
}

void FHandbags::ForgetOwner(ARoundGame& Round, const ATowerActor* Owner, bool bRemoveBags)
{
	FBagWorld& Field = FieldOf(Round);
	ClearHeld(Round, Owner);
	if (!bRemoveBags) return;
	for (int32 i = Field.Bags.Num() - 1; i >= 0; --i)
		if (Field.Bags[i].Owner.Get() == Owner) FinishBag(Field, Round, i, false, false);
}

void FHandbags::Clear(ARoundGame& Round)
{
	FBagWorld& Field = FieldOf(Round);
	if (ACrowd* Crowd = Round.Crowd())
		for (const FActiveBag& Bag : Field.Bags) if (Bag.AttractionId) Crowd->StopAttracting(Bag.AttractionId);
	Field.Bags.Reset();
	Field.Bursts.Reset();
	Field.Teeth.Reset();
	Field.Held.Reset();
	if (AArsenal* Arms = Round.Arms())
	{
		for (const FName LoopName : { FName("bag_fight_loop"), FName("bag_strains_loop"), FName("bag_teeth_loop") })
			if (float* Vol = Arms->Loops.Find(LoopName)) *Vol = 0.f;
	}
}

void FHandbags::Advance(ARoundGame& Round, float Dt)
{
	FBagWorld& Field = FieldOf(Round);
	ACrowd* Crowd = Round.Crowd();
	if (!Crowd) return;

	// ---- active bags
	for (int32 i = Field.Bags.Num() - 1; i >= 0; --i)
	{
		FActiveBag& Bag = Field.Bags[i];
		Bag.PhaseTime += Dt;
		if (Bag.Phase == EBagStagePhase::Fly)
		{
			const float Prog = FMath::Clamp(Bag.PhaseTime / FMath::Max(Bag.FlightSec, 0.05f), 0.f, 1.f);
			Bag.At = FMath::Lerp(Bag.From, Bag.To, double(Prog)) + FVector(0, 0, double(4.f * Bag.ArchCm * Prog * (1.f - Prog)));
			if (Prog >= 1.f)
			{
				Bag.At = Bag.To;
				Bag.Yaw = YawToCamera(Round, Bag.At);
				Bag.Phase = EBagStagePhase::Land;
				Bag.PhaseTime = 0.f;
				Bag.LandAge = 0.f;
				PlayBagVariantSound(Round, TEXT("bag_lands"), BagVariant(Bag.CurrentStage()), Bag.At);
				if (Round.Fx()) Round.Fx()->Ring(Bag.At + FVector(0, 0, 25), Bag.PullRadius * 100.f * 0.25f, GoldCol, 0.45f);
				StartBagAttraction(Round, Bag);
			}
			continue;
		}

		Bag.LandAge += Dt;
		if (FAttraction* Attr = Bag.AttractionId ? Crowd->Attraction(Bag.AttractionId) : nullptr)
		{
			Attr->Tower = Bag.Owner.IsValid() ? Bag.Owner->Index : INDEX_NONE;
			Attr->Reach = Bag.PullRadius;
			Attr->Rest = FPhony::RestSeconds;
		}

		if (Bag.Phase == EBagStagePhase::Land && Bag.PhaseTime >= LandClipLen) { Bag.Phase = EBagStagePhase::Ground; Bag.PhaseTime = 0.f; }
		else if (Bag.Phase == EBagStagePhase::PopWait && Bag.PhaseTime >= BurstPopDelay)
		{
			Bag.Phase = EBagStagePhase::PopOut; Bag.PhaseTime = 0.f;
			PlayBagVariantSound(Round, TEXT("bag_pops_out"), PopVariant(Bag.CurrentStage()), Bag.At);
		}
		else if (Bag.Phase == EBagStagePhase::PopOut && Bag.PhaseTime >= PopClipLen) { Bag.Phase = EBagStagePhase::Ground; Bag.PhaseTime = 0.f; }

		// Time limit reached -> final burst directly into teeth.
		if (Bag.LandAge >= Bag.MaxSeconds)
		{
			FinishBag(Field, Round, i, true, true);
			continue;
		}

		// Current stage broke -> pop the next bag inside, or finish with teeth.
		if (Bag.StageHp <= 0.f)
		{
			if (Bag.StageIdx + 1 >= Bag.Stages.Num())
			{
				FinishBag(Field, Round, i, true, true);
				continue;
			}
			SpawnBurstVisual(Field, Round, Bag.CurrentStage(), Bag.At, Bag.Yaw);
			++Bag.StageIdx;
			Bag.StageHp = Bag.StageMaxHp[Bag.StageIdx];
			Bag.Phase = EBagStagePhase::PopWait;
			Bag.PhaseTime = 0.f;
			if (FAttraction* Attr = Bag.AttractionId ? Crowd->Attraction(Bag.AttractionId) : nullptr)
				Attr->Ring = RingForStage(Bag.CurrentStage());
		}
	}

	// ---- burst ghosts
	for (int32 i = Field.Bursts.Num() - 1; i >= 0; --i)
	{
		Field.Bursts[i].Time += Dt;
		if (Field.Bursts[i].Time >= BurstClipLen) Field.Bursts.RemoveAt(i);
	}

	// ---- snapping false teeth
	const float WaterZ = CurrentWaterZ(Round);
	for (int32 i = Field.Teeth.Num() - 1; i >= 0; --i)
	{
		FTeethRunner& Runner = Field.Teeth[i];
		if (Runner.Phase == ETeethPhase::Wait)
		{
			Runner.Time -= Dt;
			if (Runner.Time <= 0.f) { Runner.Phase = ETeethPhase::PopOut; Runner.Time = 0.f; Round.Noise("BagTeethOut", Runner.At); }
			continue;
		}
		Runner.Time += Dt;
		if (Runner.Phase == ETeethPhase::PopOut)
		{
			if (Runner.Time >= TeethPopLen) { Runner.Phase = ETeethPhase::Chatter; Runner.Time = 0.f; }
		}
		else if (Runner.Phase == ETeethPhase::Chatter)
		{
			const FVector2f FlatNow(Runner.At.X, Runner.At.Y);
			FVector2f NextFlat = FlatNow + Runner.Dir * (TeethSpeedCm * Dt);
			if (Crowd->Grid.IsLoaded() && !Crowd->Grid.CanWalk(NextFlat))
			{
				// Bounce off walls or water edge so teeth keep snapping on dry ground.
				Runner.Dir = FVector2f(-Runner.Dir.Y, Runner.Dir.X);
				Runner.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Runner.Dir.Y, Runner.Dir.X));
				NextFlat = FlatNow + Runner.Dir * (TeethSpeedCm * Dt);
			}
			const float NextZ = Crowd->Ground(NextFlat, float(Runner.At.Z));
			if (NextZ >= WaterZ) Runner.At = FVector(NextFlat.X, NextFlat.Y, NextZ);
			if (Runner.Time >= Runner.ChatterDuration)
			{
				Runner.Phase = ETeethPhase::Gone;
				Runner.Time = 0.f;
				Round.Noise("BagTeethGone", Runner.At);
			}
		}
		else if (Runner.Phase == ETeethPhase::Gone && Runner.Time >= TeethGoneLen)
		{
			Field.Teeth.RemoveAt(i);
		}
	}

	UpdateBagLoops(Round, Field);
}

void FHandbags::Draw(ARoundGame& Round, FPropArt& Art, float Dt)
{
	FBagWorld& Field = FieldOf(Round);
	const bool bHasArt = Art.Has("HandbagBig") || Art.Has("Purse");
	if (!bHasArt) Field.Fallback.Begin(Round);

	const auto PutBagPiece = [&](FName Piece, const FTransform& Where, FName Clip, float Time, FPropMemo* Memo)
	{
		if (Art.Has(Piece)) Art.Put(Piece, Where, Clip, Time, Memo);
		else if (!bHasArt) Field.Fallback.DrawFallbackBag(Piece, Where);
	};

	// ---- held bags (on Big Phony's fingers/gloves/shop or a merged tower's bag bone)
	for (int32 i = Field.Held.Num() - 1; i >= 0; --i)
	{
		FHeldEntry& Entry = Field.Held[i];
		if (!Entry.Owner.IsValid()) { Field.Held.RemoveAt(i); continue; }
		if (Entry.SeenFrame < GFrameCounter) Entry.ClipTime += Dt;
		const FName Clip = Entry.ClipOverride.IsNone() ? ClipNamed(Entry.BagName, TEXT("_Held")) : Entry.ClipOverride;
		PutBagPiece(Entry.BagName, Entry.WorldAt, Clip, Entry.ClipTime, &Entry.Memo);
	}

	// ---- flying and ground bags
	ACrowd* Crowd = Round.Crowd();
	const bool bPhoneOff = FPhoneUnseen::OffscreenSkip();
	const FViewCull* View = bPhoneOff ? &FViewCull::Current(Round.GetWorld()) : nullptr;
	if (View && !View->bValid) View = nullptr;
	for (FActiveBag& Bag : Field.Bags)
	{
		if (Bag.Phase == EBagStagePhase::PopWait) continue;
		if (View && !View->InViewOrShadow(Bag.At, FMath::Max(Bag.PullRadius * 100.f, 350.f), 350.f)) continue;
		const FName Piece = Bag.CurrentStage();
		FName Clip = ClipNamed(Piece, TEXT("_Idle"));
		float ClipTime = Bag.PhaseTime;
		float Scale = 1.f;

		if (Bag.Phase == EBagStagePhase::Fly)
		{
			Clip = ClipNamed(Piece, TEXT("_Fly"));
			const float Prog = FMath::Clamp(Bag.PhaseTime / FMath::Max(Bag.FlightSec, 0.05f), 0.f, 1.f);
			const int32 Turns = FMath::Clamp(FPhony::Somersaults, 1, 5);
			const float TotalFrames = FMath::Max(1.f, float(24 * Turns + 1 - Bag.FlyStartFrame));
			ClipTime = (float(Bag.FlyStartFrame) + TotalFrames * Prog) / BagFps;
			Scale = FMath::Lerp(Bag.StartScale, 1.f, FMath::Clamp(Bag.PhaseTime / 0.1f, 0.f, 1.f));
		}
		else if (Bag.Phase == EBagStagePhase::Land) Clip = ClipNamed(Piece, TEXT("_Land"));
		else if (Bag.Phase == EBagStagePhase::PopOut) Clip = ClipNamed(Piece, TEXT("_PopOut"));
		else if (Crowd && Bag.AttractionId)
		{
			const FAttraction* Attr = Crowd->Attraction(Bag.AttractionId);
			if (Attr && Attr->There > 0)
			{
				const float MaxHp = Bag.StageMaxHp.IsValidIndex(Bag.StageIdx) ? Bag.StageMaxHp[Bag.StageIdx] : 1.f;
				Clip = ClipNamed(Piece, Bag.StageHp <= MaxHp * 0.30f ? TEXT("_Strain") : TEXT("_Tug"));
			}
		}

		const FTransform Where(FPropArt::Facing(Bag.Yaw), Bag.At, FVector(Scale));
		PutBagPiece(Piece, Where, Clip, ClipTime, &Bag.Memo);

		if (FPhony::bShowReach && Round.Fx() && Bag.Phase != EBagStagePhase::Fly)
			Round.Fx()->Disc(Bag.At + FVector(0, 0, 22), Bag.PullRadius * 100.f, GoldCol, 0.18f);
	}

	// ---- burst ghosts + _Stuff (drawn ONLY during _Burst)
	for (FBurstGhost& Ghost : Field.Bursts)
	{
		const FTransform Where(FPropArt::Facing(Ghost.Yaw), Ghost.At);
		const FName BurstClip = ClipNamed(Ghost.Piece, TEXT("_Burst"));
		PutBagPiece(Ghost.Piece, Where, BurstClip, Ghost.Time, &Ghost.MainMemo);
		const FName StuffPiece = ClipNamed(Ghost.Piece, TEXT("_Stuff"));
		if (Art.Has(StuffPiece)) Art.Put(StuffPiece, Where, BurstClip, Ghost.Time, &Ghost.StuffMemo);
	}

	// ---- false teeth
	for (FTeethRunner& Runner : Field.Teeth)
	{
		if (Runner.Phase == ETeethPhase::Wait) continue;
		const FName Clip = Runner.Phase == ETeethPhase::PopOut ? FName("Teeth_PopOut") : Runner.Phase == ETeethPhase::Chatter ? FName("Teeth_Chatter") : FName("Teeth_Gone");
		const FTransform Where(FPropArt::Facing(Runner.Yaw), Runner.At);
		if (Art.Has("Teeth")) Art.Put("Teeth", Where, Clip, Runner.Time, &Runner.Memo);
		else if (!bHasArt) Field.Fallback.DrawFallbackTeeth(Where);
	}

	if (!bHasArt) Field.Fallback.End();
}

// ---------------------------------------------------------------- RoundSave

void FHandbags::Save(const ARoundGame& Round, FJsonObject& Out, const TMap<const ATowerActor*, int32>& TowerIds, const TMap<int32, int32>& SurferIds)
{
	const FBagWorld& Field = FieldOf(Round);
	if (Field.Bags.IsEmpty()) return;

	TArray<TSharedPtr<FJsonValue>> BagList;
	const ACrowd* Crowd = Round.Crowd();
	for (const FActiveBag& Bag : Field.Bags)
	{
		const TSharedRef<FJsonObject> Item = MakeShared<FJsonObject>();
		Item->SetStringField(TEXT("size"), Bag.SizeName.ToString());
		Item->SetNumberField(TEXT("stage"), Bag.StageIdx);
		Item->SetNumberField(TEXT("stageHp"), FMath::RoundToDouble(Bag.StageHp * 100.0) / 100.0);
		Item->SetNumberField(TEXT("totalHp"), FMath::RoundToDouble(Bag.TotalHp * 100.0) / 100.0);
		Item->SetNumberField(TEXT("phase"), int32(Bag.Phase));
		Item->SetNumberField(TEXT("phaseTime"), FMath::RoundToDouble(Bag.PhaseTime * 100.0) / 100.0);
		Item->SetNumberField(TEXT("landAge"), FMath::RoundToDouble(Bag.LandAge * 100.0) / 100.0);
		Item->SetNumberField(TEXT("maxSec"), Bag.MaxSeconds);
		Item->SetNumberField(TEXT("pull"), Bag.PullRadius);
		Item->SetNumberField(TEXT("holds"), Bag.Holds);
		Item->SetNumberField(TEXT("flight"), Bag.FlightSec);
		Item->SetNumberField(TEXT("arch"), Bag.ArchCm);
		Item->SetNumberField(TEXT("flyFrame"), Bag.FlyStartFrame);
		Item->SetNumberField(TEXT("yaw"), FMath::RoundToDouble(Bag.Yaw * 100.0) / 100.0);
		Item->SetBoolField(TEXT("hunters"), Bag.bHunters);
		Item->SetBoolField(TEXT("merged"), Bag.bFromMerged);
		Item->SetNumberField(TEXT("twist"), int32(Bag.Twist));
		Item->SetNumberField(TEXT("twistVal"), Bag.TwistValue);
		Item->SetNumberField(TEXT("fromX"), Bag.From.X); Item->SetNumberField(TEXT("fromY"), Bag.From.Y); Item->SetNumberField(TEXT("fromZ"), Bag.From.Z);
		Item->SetNumberField(TEXT("toX"), Bag.To.X); Item->SetNumberField(TEXT("toY"), Bag.To.Y); Item->SetNumberField(TEXT("toZ"), Bag.To.Z);
		Item->SetNumberField(TEXT("x"), Bag.At.X); Item->SetNumberField(TEXT("y"), Bag.At.Y); Item->SetNumberField(TEXT("z"), Bag.At.Z);
		if (const int32* OwnerId = Bag.Owner.IsValid() ? TowerIds.Find(Bag.Owner.Get()) : nullptr) Item->SetNumberField(TEXT("owner"), *OwnerId);

		if (Crowd && Bag.AttractionId && SurferIds.Num())
		{
			TArray<TSharedPtr<FJsonValue>> Fighters;
			for (const FSurfer& S : Crowd->Surfers)
			{
				if (S.bDead || S.Lure != Bag.AttractionId) continue;
				if (const int32* SavedIdx = SurferIds.Find(S.Id))
				{
					const TSharedRef<FJsonObject> F = MakeShared<FJsonObject>();
					F->SetNumberField(TEXT("surfer"), *SavedIdx);
					F->SetBoolField(TEXT("there"), S.bLureThere);
					Fighters.Add(MakeShared<FJsonValueObject>(F));
				}
			}
			if (Fighters.Num()) Item->SetArrayField(TEXT("fighters"), Fighters);
		}
		BagList.Add(MakeShared<FJsonValueObject>(Item));
	}
	Out.SetArrayField(TEXT("handbags"), BagList);
}

void FHandbags::Load(ARoundGame& Round, const FJsonObject& In, const TArray<ATowerActor*>& TowersById, const TArray<int32>& SurferIdsBySlot)
{
	const TArray<TSharedPtr<FJsonValue>>* BagList = nullptr;
	if (!In.TryGetArrayField(TEXT("handbags"), BagList) || !BagList) return;
	FBagWorld& Field = FieldOf(Round);
	ACrowd* Crowd = Round.Crowd();

	const auto ReadNum = [](const TSharedPtr<FJsonObject>& SrcObj, const TCHAR* Key, double Or = 0.0)
	{
		double V = Or;
		return SrcObj && SrcObj->TryGetNumberField(Key, V) && FMath::IsFinite(V) ? V : Or;
	};
	const auto ReadInt = [&ReadNum](const TSharedPtr<FJsonObject>& SrcObj, const TCHAR* Key, int32 Least, int32 Most, int32 Or)
	{
		return FMath::RoundToInt(FMath::Clamp(ReadNum(SrcObj, Key, double(Or)), double(Least), double(Most)));
	};
	const auto ReadCoord = [&ReadNum](const TSharedPtr<FJsonObject>& SrcObj, const TCHAR* Key)
	{
		return FMath::Clamp(ReadNum(SrcObj, Key, 0.0), -1e6, 1e6);
	};

	for (const TSharedPtr<FJsonValue>& Val : *BagList)
	{
		if (Field.Bags.Num() >= 200) break; // more than a round can hold: every tower has one at most
		const TSharedPtr<FJsonObject>* ObjPtr = nullptr;
		if (!Val || !Val->TryGetObject(ObjPtr) || !ObjPtr || !ObjPtr->IsValid()) continue;
		const TSharedPtr<FJsonObject>& Obj = *ObjPtr;

		FString SizeStr;
		if (!Obj->TryGetStringField(TEXT("size"), SizeStr) || SizeStr.IsEmpty() || SizeStr.Len() >= NAME_SIZE) continue;
		const FName SizeName(*SizeStr);
		const FBagTableRow Row = FindBagRow(SizeName);

		FActiveBag& Bag = Field.Bags.AddDefaulted_GetRef();
		Bag.Id = Field.NextBagId++;
		const int32 OwnerIdx = ReadInt(Obj, TEXT("owner"), -1, 1000000, -1); // out of range means nobody
		if (TowersById.IsValidIndex(OwnerIdx)) Bag.Owner = TowersById[OwnerIdx];
		Bag.SizeName = Row.Name;
		Bag.Stages = StageChainFor(Row.Name);
		Bag.TotalHp = float(FMath::Clamp(ReadNum(Obj, TEXT("totalHp"), Row.Health), 1.0, 1e7));
		for (int32 i = 0; i < Bag.Stages.Num(); ++i)
		{
			const float Share = Row.Shares.IsValidIndex(i) ? Row.Shares[i] : (1.f / float(Bag.Stages.Num()));
			Bag.StageMaxHp.Add(FMath::Max(Bag.TotalHp * Share, 1.f));
		}
		Bag.StageIdx = ReadInt(Obj, TEXT("stage"), 0, Bag.Stages.Num() - 1, 0);
		Bag.StageHp = float(FMath::Clamp(ReadNum(Obj, TEXT("stageHp"), Bag.StageMaxHp[Bag.StageIdx]), 0.1, double(Bag.StageMaxHp[Bag.StageIdx]) * 2.0));
		Bag.Phase = EBagStagePhase(ReadInt(Obj, TEXT("phase"), 0, int32(EBagStagePhase::Ground), 4));
		Bag.PhaseTime = float(FMath::Clamp(ReadNum(Obj, TEXT("phaseTime"), 0.0), 0.0, 60.0));
		Bag.LandAge = float(FMath::Clamp(ReadNum(Obj, TEXT("landAge"), 0.0), 0.0, 60.0));
		Bag.MaxSeconds = float(FMath::Clamp(ReadNum(Obj, TEXT("maxSec"), 12.0), 2.0, 120.0));
		Bag.PullRadius = float(FMath::Clamp(ReadNum(Obj, TEXT("pull"), 20.0), 5.0, 100.0));
		Bag.Holds = ReadInt(Obj, TEXT("holds"), 1, 60, Row.Holds);
		Bag.FlightSec = float(FMath::Clamp(ReadNum(Obj, TEXT("flight"), 1.6), 0.2, 10.0));
		Bag.ArchCm = float(FMath::Clamp(ReadNum(Obj, TEXT("arch"), 600.0), 50.0, 5000.0));
		Bag.FlyStartFrame = ReadInt(Obj, TEXT("flyFrame"), 0, 24, 0);
		Bag.Yaw = float(FMath::Clamp(ReadNum(Obj, TEXT("yaw"), 0.0), -360.0, 360.0));
		Obj->TryGetBoolField(TEXT("hunters"), Bag.bHunters);
		Obj->TryGetBoolField(TEXT("merged"), Bag.bFromMerged);
		Bag.Twist = EBagTwist(ReadInt(Obj, TEXT("twist"), 0, int32(EBagTwist::Shock), 0));
		Bag.TwistValue = float(FMath::Clamp(ReadNum(Obj, TEXT("twistVal"), 0.0), -1e9, 1e9));
		Bag.From = FVector(ReadCoord(Obj, TEXT("fromX")), ReadCoord(Obj, TEXT("fromY")), ReadCoord(Obj, TEXT("fromZ")));
		Bag.To = FVector(ReadCoord(Obj, TEXT("toX")), ReadCoord(Obj, TEXT("toY")), ReadCoord(Obj, TEXT("toZ")));
		Bag.At = FVector(ReadCoord(Obj, TEXT("x")), ReadCoord(Obj, TEXT("y")), ReadCoord(Obj, TEXT("z")));

		if (Bag.Phase != EBagStagePhase::Fly && Crowd)
		{
			StartBagAttraction(Round, Bag);
			const TArray<TSharedPtr<FJsonValue>>* Fighters = nullptr;
			if (Bag.AttractionId && Obj->TryGetArrayField(TEXT("fighters"), Fighters) && Fighters)
			{
				for (const TSharedPtr<FJsonValue>& FVal : *Fighters)
				{
					const TSharedPtr<FJsonObject>* FObj = nullptr;
					if (!FVal || !FVal->TryGetObject(FObj) || !FObj || !FObj->IsValid()) continue;
					const int32 SIdx = ReadInt(*FObj, TEXT("surfer"), -1, 1000000, -1); // out of range means nobody
					if (!SurferIdsBySlot.IsValidIndex(SIdx) || SurferIdsBySlot[SIdx] <= 0) continue;
					FSurfer* SurferPtr = Crowd->Find(SurferIdsBySlot[SIdx]);
					if (!SurferPtr) continue;
					FSurfer& Surfer = *SurferPtr;
					const double SavedRest = Surfer.FooledRest;
					Surfer.FooledRest = 0.0; // allow immediate re-attachment to saved bag
					if (Crowd->Lure(Surfer, Bag.AttractionId))
					{
						bool bWasThere = false;
						(*FObj)->TryGetBoolField(TEXT("there"), bWasThere);
						if (bWasThere)
						{
							Surfer.bLureThere = true;
							Surfer.LureUntil = Crowd->Clock() + FMath::Max(Bag.MaxSeconds - Bag.LandAge + 2.f, 2.f);
							Surfer.FooledRest = Surfer.LureUntil + FPhony::RestSeconds;
						}
					}
					else
					{
						Surfer.FooledRest = SavedRest;
					}
				}
			}
		}
	}
}
