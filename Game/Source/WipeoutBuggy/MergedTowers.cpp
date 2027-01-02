// Merged towers: who can merge, what stays of the two, and what all of them share. Their own shows are in MergedShows.cpp, MergedCrowds.cpp and MergedMax.cpp.
#include "MergedTowers.h"
#include "FrameBlackBox.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "ClamAct.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Endless.h"
#include "FirstLook.h"
#include "FxField.h"
#include "GameData.h"
#include "MapTrick.h"
#include "PhonyAct.h"
#include "RoundArt.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TowerBase.h"

namespace
{
	/** How far two linked squares are apart at most, in cm. Then in seconds: the wait before the first attack, how long they stay wet, and how long kites stay down.
	 * And how close a road has to be, in metres. All as in the simulator. */
	constexpr double Apart = 2236.;
	constexpr float FirstWait = 3.f, WetFor = 8.f, DownFor = 4.f, RoadWithin = 60.f, CloseBy = 26.f;
	const FLinearColor Shine(1.f, 0.85f, 0.35f);

	/** In the order of ESurferClip, up to the last one that a merged tower uses. */
	const TCHAR* const ClipNames[] = { TEXT("Run"), TEXT("Idle"), TEXT("Attack"), TEXT("Hit"), TEXT("Slide"), TEXT("GetUp"), TEXT("Ride"), TEXT("WipeoutA"), TEXT("WipeoutB"), TEXT("WipeoutC"), TEXT("Cheer"), TEXT("Arrive"), TEXT("SpecialIn"),
		TEXT("SpecialLoop"), TEXT("SpecialOut"), TEXT("Dazed"), TEXT("Spun"), TEXT("Bubble"), TEXT("Dropped"), TEXT("Blasted"), TEXT("HotFeet"), TEXT("Loud"), TEXT("DancePoint"), TEXT("DanceSwim"), TEXT("DanceTwist"), TEXT("Dragged"), TEXT("Swatted"), TEXT("Stuffed"), TEXT("StadiumWave") };
	static_assert(UE_ARRAY_COUNT(ClipNames) == (int32)ESurferClip::StadiumWave + 1, "Somebody put a new clip in the middle of ESurferClip. New ones go to the end.");

	ESurferClip ClipNamed(const FString& Name)
	{
		for (int32 i = 0; i < UE_ARRAY_COUNT(ClipNames); ++i) if (Name == ClipNames[i]) return (ESurferClip)i;
		return ESurferClip::Hit;
	}

	FMergeInfo Read(const FDataRow& Row)
	{
		FMergeInfo M;
		M.Name = FName(*Row.Cells[0]); M.DisplayName = Row.Text("DisplayName"); M.What = Row.Text("What");
		M.From[0] = Row.Name("Tower1"); M.From[1] = Row.Name("Tower2");
		M.Every = Row.Num("Every"); M.Radius = Row.Num("Radius") * 100.f; M.Damage = Row.Num("Damage"); M.HoldSeconds = Row.Num("HoldSeconds"); M.PushBack = Row.Num("PushBack"); M.BoostFill = Row.Num("BoostFill");
		M.BagReach = Row.Num("BagReach"); M.BagPush = Row.Num("BagPush"); M.BagSlowSeconds = Row.Num("BagSlowSeconds"); M.BagShock = Row.Num("BagShock");
		M.bWholeRoad = Row.Flag("WholeRoad"); M.bOnlyWet = Row.Flag("OnlyWet"); M.bWet = Row.Flag("Wet"); M.bLures = Row.Flag("Lures"); M.bReady = Row.Flag("Ready");
		if (const FDataRow* Look = FGameData::Get().Table("merged_looks").Find(M.Name))
		{
			M.Sound = Look->Text("Sound");
			M.Place[0] = Look->Num("Place1") * 100.f; M.Place[1] = Look->Num("Place2") * 100.f; M.Gate = Look->Num("Gate") * 100.f; M.Ramp = FMath::Max(Look->Num("Ramp"), 1.f);
			M.HitSecond = Look->Num("HitSecond"); M.Speed = Look->Num("Speed") * 100.f; M.Turn = Look->Num("Turn"); M.HurtAfter = Look->Num("HurtAfter"); M.bFrozen = Look->Flag("Frozen");
			M.Clip = ClipNamed(Look->Text("Clip")); M.BigClip = ClipNamed(Look->Text("BigClip"));
		}
		return M;
	}

	/** The round has the list, but only lets others read it. Merging and splitting change it the same way as ARoundGame::Build() and FreeTower(). */
	TArray<TObjectPtr<ATowerActor>>& List(ARoundGame& Round) { return const_cast<TArray<TObjectPtr<ATowerActor>>&>(Round.AllTowers()); }

	FMergedAct* ActOf(const ATowerActor& Tower) { return MergedTowers::IsMerged(Tower) ? static_cast<FMergedAct*>(Tower.Character()) : nullptr; }
}

// ---------------------------------------------------------------- who and when

namespace MergedTowers
{
	TOptional<FMergeInfo> Of(FName One, FName Two)
	{
		for (const FDataRow& Row : FGameData::Get().Table("merged_towers").Rows)
		{
			const FName X = Row.Name("Tower1"), Y = Row.Name("Tower2");
			if ((X == One && Y == Two) || (X == Two && Y == One)) return Read(Row);
		}
		return {};
	}

	TOptional<FMergeInfo> Info(FName Merged)
	{
		const FDataRow* Row = FGameData::Get().Table("merged_towers").Find(Merged);
		return Row ? TOptional<FMergeInfo>(Read(*Row)) : TOptional<FMergeInfo>();
	}

	TArray<FName> Names()
	{
		TArray<FName> Out;
		for (const FDataRow& Row : FGameData::Get().Table("merged_towers").Rows) Out.Add(FName(*Row.Cells[0]));
		return Out;
	}

	void AddTo(const FDataTableFile& Table, TMap<FName, FTowerInfo>& Towers)
	{
		for (const FDataRow& Row : Table.Rows)
		{
			FTowerInfo Tower;
			Tower.Name = FName(*Row.Cells[0]); Tower.DisplayName = Row.Text("DisplayName"); Tower.What = Row.Text("What"); Tower.bReady = Row.Flag("Ready");
			Tower.BuildXp = 0; Tower.Health = 0.f;
			for (const FName Column : { FName("Tower1"), FName("Tower2") }) if (const FTowerInfo* Half = Towers.Find(Row.Name(Column))) { Tower.BuildXp += Half->BuildXp; Tower.Health += Half->Health; }
			Towers.Add(Tower.Name, Tower);
		}
	}

	bool IsMerged(const ATowerActor& Tower) { return Tower.Character() && Tower.IsMergedTower(); }

	ATowerActor* Whole(const ARoundGame& Round, const ATowerActor& Part)
	{
		for (ATowerActor* Tower : Round.AllTowers()) if (const FMergedAct* Act = Tower ? ActOf(*Tower) : nullptr; Act && Act->HasPart(Part)) return Tower;
		return nullptr;
	}

	static bool Finished(const ARoundGame& Round, const ATowerActor& Tower)
	{
		return Tower.Site && (Tower.Tier[0] >= 6 || Tower.Tier[1] >= 6) && !Tower.IsKnockedOut() && !IsMerged(Tower) && !Whole(Round, Tower);
	}

	/** Two squares have to belong together. In free places being close is enough, also next to a square. */
	static bool Linked(const FTowerSite& A, const FTowerSite& B) { return (A.bAdded || B.bAdded || (A.Group && A.Group == B.Group)) && FVector::Dist2D(A.Where, B.Where) <= Apart; }

	static bool HasRoom(const ATowerActor& One, const ATowerActor& Two, FName Merged)
	{
		const FVector A = One.GetActorLocation(), B = Two.GetActorLocation(), Mid = (A + B) * .5;
		return !FMapTrick::NoBuildFor(FVector2f(Mid.X, Mid.Y), Merged, (B - A).Rotation().Yaw, true);
	}

	ATowerActor* Partner(const ARoundGame& Round, const ATowerActor& Tower, FMergeInfo* Becomes)
	{
		if (!Finished(Round, Tower)) return nullptr;
		for (ATowerActor* Other : Round.AllTowers())
		{
			if (Other == &Tower || !Finished(Round, *Other) || !Linked(*Other->Site, *Tower.Site)) continue;
			const TOptional<FMergeInfo> M = Of(Tower.Info->Name, Other->Info->Name);
			if (!M || !HasRoom(Tower, *Other, M->Name)) continue;
			if (Becomes) *Becomes = *M;
			return Other;
		}
		return nullptr;
	}

	int32 RoundPrice() { return FMath::RoundToInt(FMath::Max(FMerged::RoundXp >= 0.f ? FMerged::RoundXp : FGameData::Get().Rule("MergeRoundXp"), 0.f)); }

	int32 Price(const ARoundGame& Round) { return FMerged::bFree ? 0 : Round.IsEndless() ? FMath::RoundToInt(Round.Rule("MergeXp")) : RoundPrice(); }

	float Chance() { return FMath::Clamp(FMerged::RoundChance >= 0.f ? FMerged::RoundChance : FGameData::Get().Rule("MergeChance"), 0.f, 100.f); }

	bool IsLucky(const ARoundGame& Round)
	{
		const float Of100 = Chance();
		if (Of100 <= 0.f || Round.IsEndless()) return false;
		FRandomStream Luck(int32(uint32(Round.Seed()) * 37u + 19u));
		return Luck.FRand() * 100.f < Of100;
	}

	bool AllowedThisRound(const ARoundGame& Round)
	{
		return !Round.IsOver() && (Round.IsEndless() || FMerged::bAnyRound ||
			(IsLucky(Round) && !Round.AllTowers().ContainsByPredicate([](const ATowerActor* T) { return T && IsMerged(*T); })));
	}

	bool GrowingPair(const ARoundGame& Round, const ATowerActor& One, const ATowerActor& Two, bool bAllLevels)
	{
		if (&One == &Two || !One.Site || !Two.Site || !Linked(*One.Site, *Two.Site)) return false;
		for (const ATowerActor* T : { &One, &Two })
			if ((!bAllLevels && FMath::Max(T->Tier[0], T->Tier[1]) < 4) || T->bTowed || T->IsKnockedOut() || IsMerged(*T) || Whole(Round, *T)) return false;
		const TOptional<FMergeInfo> Pair = Of(One.Info->Name, Two.Info->Name);
		return Pair && (Pair->bReady || FMerged::bAnyRound) && HasRoom(One, Two, Pair->Name);
	}

	const ATowerActor* PreviewPair(const ARoundGame& Round, const ATowerActor& Tower, FMergeInfo& M)
	{
		if (!Tower.Site || Whole(Round, Tower)) return nullptr;
		// Prefer the very pair that Buy would make, even with several matching neighbours.
		const ATowerActor* Mate = Partner(Round, Tower, &M);
		if (!Mate) for (const ATowerActor* Other : Round.AllTowers())
		{
			if (!Other || Other == &Tower || !Other->Site || !Linked(*Tower.Site, *Other->Site) || IsMerged(*Other) || Whole(Round, *Other)) continue;
			const TOptional<FMergeInfo> Pair = Of(Tower.Info->Name, Other->Info->Name);
			if (!Pair || (!Pair->bReady && !FMerged::bAnyRound) || !HasRoom(Tower, *Other, Pair->Name)) continue;
			Mate = Other; M = *Pair;
			break;
		}
		return Mate && (M.bReady || FMerged::bAnyRound) ? Mate : nullptr;
	}

	FString Hint(const ARoundGame& Round, const ATowerActor& Tower)
	{
		FMergeInfo M;
		const ATowerActor* Mate = PreviewPair(Round, Tower, M);
		if (!Mate) return {};
		const FString Who = FString::Printf(TEXT("Merge with %s into %s. "), *Mate->Info->DisplayName, *M.DisplayName);
		if (!AllowedThisRound(Round)) return Who + TEXT("No merge available this round.");
		if (Tower.bTowed || Mate->bTowed) return Who + TEXT("Set the tower down first.");
		if (Tower.IsKnockedOut() || Mate->IsKnockedOut()) return Who + TEXT("Repair the knocked-out tower first.");
		const int32 A = FMath::Max(Tower.Tier[0], Tower.Tier[1]), B = FMath::Max(Mate->Tier[0], Mate->Tier[1]);
		if (A < 6 || B < 6) return Who + FString::Printf(TEXT("One path each to tier 6 (%d/6 and %d/6). %d XP."), A, B, Price(Round));
		const int32 Short = Price(Round) - FClam::Purse(Round);
		return Who + (Short > 0 ? FString::Printf(TEXT("%d more XP needed."), Short) : FString(TEXT("Choose a finished tier to merge.")));
	}

	bool Offered(const ARoundGame& Round, const ATowerActor& Tower, ATowerActor*& Other, FMergeInfo& Becomes)
	{
		if (!AllowedThisRound(Round)) return false;
		Other = Partner(Round, Tower, &Becomes);
		return Other && (Becomes.bReady || FMerged::bAnyRound);
	}

	bool Buy(ARoundGame& Round, ATowerActor& Tower)
	{
		ATowerActor* Other = nullptr;
		FMergeInfo Becomes;
		const int32 Cost = Price(Round);
		if (!Offered(Round, Tower, Other, Becomes) || FClam::Purse(Round) < Cost || !Merge(Round, Tower, *Other)) return false;
		Round.Xp -= Cost;
		if (AEndless* Endless = AEndless::Of(&Round)) Endless->AddWorth(Tower, Cost); // comes back when this half is sold
		++Round.News.Paid;
		if (!FMerged::bFree && !FMerged::bAnyRound) Round.GiveSticker(Becomes.Name, Becomes.DisplayName); // not for trying things out
		return true;
	}

	ATowerActor* Merge(ARoundGame& Round, ATowerActor& One, ATowerActor& Two, bool bRestoring)
	{
		const TOptional<FMergeInfo> M = One.Info && Two.Info ? Of(One.Info->Name, Two.Info->Name) : TOptional<FMergeInfo>();
		if (!M || !One.Site || !Two.Site || Whole(Round, One) || Whole(Round, Two)) return nullptr;
		if (!FGameData::Get().Tower(M->Name)) { UE_LOG(LogTemp, Error, TEXT("Merged towers: GameData.cpp doesn't call MergedTowers::AddTo yet, see docs/merged-towers.md")); return nullptr; }

		// Keep a pair the player already bought, even if today's building rules would refuse it.
		if (!bRestoring && !HasRoom(One, Two, M->Name)) return nullptr;
		FRoundArt::Merging(Round, M->Name);
		// In the middle of the two, in line with them, and its face to the closest road.
		const FVector Where = (One.GetActorLocation() + Two.GetActorLocation()) * 0.5, Line = (Two.GetActorLocation() - One.GetActorLocation()).GetSafeNormal2D();
		FVector Front(-Line.Y, Line.X, 0);
		float Closest = TNumericLimits<float>::Max();
		FVector2f Beside = FVector2f::ZeroVector;
		for (int32 r = 0; r < One.Site->Near.Num(); ++r) if (One.Site->Near[r].X < Closest) { Closest = One.Site->Near[r].X; Beside = Round.Map().Roads[r].At(One.Site->Near[r].Y); }
		if (((FVector(Beside.X, Beside.Y, 0) - Where) | Front) < 0.) Front = -Front;
		const float Floor = Round.Crowd()->Ground(FVector2f(Where.X, Where.Y), FMath::Max(One.GetActorLocation().Z, Two.GetActorLocation().Z) + 100.);
		// A little too deep looks better than floating. But squares on a slope have blocks under them, and it stands on those.
		const bool bBlocks = One.Site->Base > 0.f || Two.Site->Base > 0.f;
		const float Lower = FMath::Min((float)One.GetActorLocation().Z, (float)Two.GetActorLocation().Z);
		const FRotator Facing(0, FMath::RadiansToDegrees(FMath::Atan2(Front.Y, Front.X)) - 90., 0); // the front is +Y
		// Where it's steeper, one wide base goes under the whole model instead. Not with Kicker, because nobody could reach her ramp up there.
		float Top = 0.f, Drop = 0.f;
		const bool bWide = bBlocks && FMergedArt::Has(M->Name) && One.Info->Name != "RampTower" && Two.Info->Name != "RampTower" && FTowerBase::Needs(Round, M->Name, FVector2f(Where.X, Where.Y), Facing.Yaw, Top, Drop);
		const FVector Stand(Where.X, Where.Y, bWide ? Top : bBlocks ? Lower : FMath::Min(Lower, Floor));

		ATowerActor* Tower = Round.GetWorld()->SpawnActor<ATowerActor>(ATowerActor::StaticClass(), FTransform(Facing, Stand));
		if (!Tower) return nullptr;
		Tower->WideDrop = bWide ? Drop : 0.f;
		// The square of the first one. It comes later in the list, so whoever asks for that square still gets the tower itself.
		Tower->Build(&Round, M->Name, One.Site, Round.AllTowers().Num());
		if (!Tower->Character()) { UE_LOG(LogTemp, Error, TEXT("Merged towers: FTowerAct::For() doesn't call MakeMerged yet, see docs/merged-towers.md")); Tower->Destroy(); return nullptr; }
		// Finished, so it never asks for upgrades. The two inside still can.
		Tower->Tier[0] = 6; Tower->Tier[1] = 2;
		Tower->Cooldown = FirstWait;
		List(Round).Add(Tower);
		const bool bTurned = One.Info->Name != M->From[0];
		static_cast<FMergedAct*>(Tower->Character())->Join(bTurned ? Two : One, bTurned ? One : Two);
		Round.LinkTowers();
		Round.Fx()->Confetti(Stand + FVector(0, 0, 1800), 90);
		Round.Fx()->Ring(Stand + FVector(0, 0, 30), 2200.f, Shine, 0.8f);
		Round.Noise2D("TowersMerge");
		FFrameBlackBox::NoteEvent(EBlackBoxEvent::Merge);
		return Tower;
	}

	void Split(ARoundGame& Round, ATowerActor& Merged)
	{
		Round.RemoveTower(Merged);
		Round.LinkTowers();
	}
}

// ---------------------------------------------------------------- two become one

void FMergedAct::Join(ATowerActor& One, ATowerActor& Two)
{
	Halves[0] = &One; Halves[1] = &Two;
	for (int32 i = 0; i < 2; ++i) Home[i] = Halves[i]->GetActorTransform();
	bArt = FMergedArt::Has(Merge.Name);
	Girth = 900.f;
	Play.Clip = "Idle";
	SyncedHealth = -1.f;
	ShareHealth();
	if (!bArt) return; // the two stay as they are, and the power works anyway

	const FTransform Here(T.GetActorRotation(), T.GetActorLocation());
	Art.Setup(&T);
	Hide(true);
	for (int32 i = 0; i < 2; ++i)
	{
		// They think from where they stand in the model. The wind tunnel goes to the way through the middle.
		// Max Volume stays where he was, so he still reaches everybody he reached before.
		if (Halves[i]->Stat("PepRadius") > 0.f) continue;
		const bool bTunnel = Halves[i]->Stat("LaunchSpeed") > 0.f && Merge.Gate > 0.f;
		const FVector Stand = Here.TransformPosition(FVector(bTunnel ? 0. : Merge.Place[i], 0, 0));
		Halves[i]->SetActorLocationAndRotation(Stand, T.GetActorRotation());
	}
	if (UStaticMeshComponent* S = Art.MakeSolid(Merge.Name, Here)) { S->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); T.Keep(S); Solid = S; }
	Settle();
	// Nobody gets built into the car.
	if (ABuggyPawn* Car = R.Car())
	{
		const FVector In = Here.InverseTransformPosition(Car->GetActorLocation());
		if (FMath::Abs(In.X) < (T.WideDrop > 0.f ? 2100. : 1700.) && FMath::Abs(In.Y) < 900. && (T.WideDrop > 0.f || Merge.Ramp > 1.f || FMath::Abs(In.X) > Merge.Gate * 0.5 - 250.))
		{
			FVector To = Here.TransformPosition(FVector(0, 2400, 200));
			// On a slope the ground there is somewhere else.
			if (T.WideDrop > 0.f) To.Z = C->Grid.HeightAt(FVector2f(To.X, To.Y)) + 200.f;
			Car->PlaceAt(To, Here.GetRotation().GetRightVector());
		}
	}
	// The world may stand still while the player builds, so it has to be there at once.
	Art.Begin(bHasViewEye ? &ViewEye : nullptr); Art.Put(Merge.Name, Here, Play, &Memo); Art.End();
	if (FFirstLook::bMerged) FFirstLook::Wear(T);
}

void FMergedAct::Hide(bool bOn)
{
	for (const TWeakObjectPtr<ATowerActor>& Half : Halves)
	{
		ATowerActor* Tower = Half.Get();
		if (!Tower || Tower->IsActorBeingDestroyed()) continue;
		Tower->HideBase(bOn && T.WideDrop > 0.f); // one wide base for both
		Tower->SetVisualHidden(bOn);
		if (Tower->Pieces.Num()) continue;
		// Max Volume is made of plain shapes until his model is imported. What stands still by itself is the block on a slope.
		TInlineComponentArray<UPrimitiveComponent*> Plain(Tower);
		for (UPrimitiveComponent* P : Plain) if (!P->IsUsingAbsoluteLocation()) P->SetHiddenInGame(bOn);
	}
}

/** The shapes that stop the car: only those of the model count. The ramp is the exception, because it is still hers. */
void FMergedAct::Settle()
{
	if (!Solid.IsValid()) return;
	// Only an upgrade brings the shapes of the two back.
	int32 Tiers = 0;
	for (const TWeakObjectPtr<ATowerActor>& Half : Halves) if (const ATowerActor* Tower = Half.Get()) Tiers = Tiers * 100 + Tower->Tier[0] * 10 + Tower->Tier[1];
	if (Tiers == SettledAt) return;
	SettledAt = Tiers;
	for (const TWeakObjectPtr<ATowerActor>& Half : Halves)
	{
		ATowerActor* Tower = Half.Get();
		if (!Tower) continue;
		Tower->SetBlock(0.f);
		const bool bRamp = Tower->Info->Name == "RampTower";
		TInlineComponentArray<UStaticMeshComponent*> Meshes(Tower);
		for (UStaticMeshComponent* M : Meshes)
		{
			const FString Name = M->GetStaticMesh() ? M->GetStaticMesh()->GetName() : FString();
			if (!Name.Contains(TEXT("_Col_"))) continue;
			if (!bRamp) { Tower->SetSolid(FName(*Name), false); continue; }
			const FTransform To(Tower->GetActorRotation(), Tower->GetActorLocation(), FVector(Merge.Ramp));
			if (!M->GetComponentTransform().Equals(To, 0.01))
			{
				const bool bWasStatic = M->Mobility == EComponentMobility::Static;
				if (bWasStatic) M->SetMobility(EComponentMobility::Movable);
				M->SetWorldTransform(To, false, nullptr, ETeleportType::TeleportPhysics);
				if (bWasStatic) M->SetMobility(EComponentMobility::Static);
			}
			// The model has the plain ramp, whatever she had before. Coaches' heads never stop the car.
			if (Name == TEXT("KK_Col_Ramp")) Tower->SetSolid("KK_Col_Ramp", true);
			else if (Name == TEXT("S1_Col_Ramp") || (Merge.Ramp > 1.f && Name == TEXT("KK_Col_Body"))) Tower->SetSolid(FName(*Name), false);
		}
	}
}

void FMergedAct::End()
{
	FPhony::MergedStop(*this);
	const UWorld* World = T.GetWorld();
	if (!World || World->bIsTearingDown || !IsValid(C)) return;
	DropRiders();
	Stopped();
	if (Attraction) C->StopAttracting(Attraction);
	Attraction = 0;
	if (!bArt) return;
	// Whoever is still there stands on its own square again, and has its own shapes back.
	Hide(false);
	for (int32 i = 0; i < 2; ++i)
	{
		ATowerActor* Tower = Halves[i].Get();
		if (!Tower || Tower->IsActorBeingDestroyed()) continue;
		Tower->SetActorTransform(Home[i], false, nullptr, ETeleportType::TeleportPhysics);
		TInlineComponentArray<UStaticMeshComponent*> Meshes(Tower);
		for (UStaticMeshComponent* M : Meshes) if (M->GetStaticMesh() && M->GetStaticMesh()->GetName().Contains(TEXT("_Col_")))
		{
			const bool bWasStatic = M->Mobility == EComponentMobility::Static;
			if (bWasStatic) M->SetMobility(EComponentMobility::Movable);
			M->SetWorldTransform(FTransform(Home[i].GetRotation(), Home[i].GetLocation()), false, nullptr, ETeleportType::TeleportPhysics);
			if (bWasStatic) M->SetMobility(EComponentMobility::Static);
		}
		const FIntPoint Look = AEndless::LookOf(&R, *Tower); // there are no shapes for two long paths
		Tower->ShowTiers(Look.X, Look.Y);
	}
}

/** False once one of the two is gone, for example because the F1 menu put something else on its square. */
bool FMergedAct::Together()
{
	if (Halves[0].IsValid() && Halves[1].IsValid()) return true;
	if (!bLeaving)
	{
		// Not now: the round is going through its towers.
		bLeaving = true;
		TWeakObjectPtr<ARoundGame> Round = &R;
		R.GetWorldTimerManager().SetTimerForNextTick(FTimerDelegate::CreateWeakLambda(&T, [Round, Me = &T] { if (ARoundGame* G = Round.Get()) if (G->AllTowers().Contains(Me)) MergedTowers::Split(*G, *Me); }));
	}
	return false;
}

/** One health for both: a hit on one is a hit on the whole. When one is out, everything is. */
void FMergedAct::ShareHealth()
{
	ATowerActor* One = Halves[0].Get(), * Two = Halves[1].Get();
	if (!One || !Two) return;
	T.MaxHealth = One->MaxHealth + Two->MaxHealth;
	if (T.IsKnockedOut()) return;
	if (One->IsKnockedOut() || Two->IsKnockedOut())
	{
		const int32 Before = R.News.KnockedOut;
		for (ATowerActor* Tower : { One, Two, &T }) if (!Tower->IsKnockedOut()) { Tower->Health = 0.f; Tower->HurtTower(1.f); }
		R.News.KnockedOut = Before; // it already counted
		return;
	}
	const float Sum = One->Health + Two->Health;
	float Total = Sum;
	if (SyncedHealth >= 0.f)
	{
		// A hit on the whole counts even while a half is being healed, and the other way round.
		// A boss's blow or a cure for everything around reaches the two halves and the whole, so the same thing must not count twice.
		const float Parts = Sum - SyncedHealth, Whole = T.Health - SyncedHealth;
		Total = SyncedHealth + (Parts * Whole < 0.f ? Parts + Whole : FMath::Abs(Parts) > FMath::Abs(Whole) ? Parts : Whole);
	}
	Total = FMath::Clamp(Total, 0.f, T.MaxHealth);
	const float Share = Total / FMath::Max(T.MaxHealth, 1.f);
	One->Health = One->MaxHealth * Share; Two->Health = Two->MaxHealth * Share; T.Health = T.MaxHealth * Share;
	SyncedHealth = T.Health;
}

void FMergedAct::KnockedOut(bool bOut)
{
	if (bOut)
	{
		// The two go down with it, or Shape() would take one that still stands for a repaired one and get the whole up again.
		const int32 Before = R.News.KnockedOut;
		for (const TWeakObjectPtr<ATowerActor>& Half : Halves) if (ATowerActor* Tower = Half.Get(); Tower && !Tower->IsKnockedOut()) { Tower->Health = 0.f; Tower->HurtTower(1.f); }
		R.News.KnockedOut = Before;
		AttackAt = -1.f; WantAim = 0.f; Due.Reset(); Hurts.Reset(); Placed.Reset(); DropRiders(); bHushed = false;
		if (Attraction) { C->StopAttracting(Attraction); Attraction = 0; }
		Stopped();
		FPhony::MergedStop(*this, false);
		PlayClip("KnockedOut");
		Say(TEXT("Knocked"), T.GetActorLocation() + FVector(0, 0, 1000));
		return;
	}
	// Up again. Some have their own way of doing that, the others fall over backwards in time.
	Say(TEXT("Revive"), T.GetActorLocation() + FVector(0, 0, 1000));
	if (FMergedArt::Seconds(Merge.Name, "Revive") > 0.f) PlayClip("Revive"); else PlayClip("KnockedOut", -1.6f, FMergedArt::Seconds(Merge.Name, "KnockedOut"));
	for (const TWeakObjectPtr<ATowerActor>& Half : Halves) if (ATowerActor* Tower = Half.Get(); Tower && Tower->IsKnockedOut()) Tower->Repair();
	SyncedHealth = -1.f;
	T.Cooldown = FMath::Max(T.Cooldown, FirstWait);
}

void FMergedAct::MeetCar(float Dt, ABuggyPawn& Car)
{
	if (!bArt || Merge.Gate <= 0.f) return;
	// Everything above the way through is at least 5.4 m up. The camera follows below it instead of through it.
	const FVector Eye = T.GetActorQuat().UnrotateVector(Car.CameraSpot() - T.GetActorLocation());
	if (FMath::Abs(Eye.X) < Merge.Gate * 0.5 && FMath::Abs(Eye.Y) < 1400.) Car.KeepCameraBelow(T.GetActorLocation().Z + 480.f + FMath::Max(FMath::Abs(float(Eye.Y)) - 500.f, 0.f) * 1.1f);
}

void FMergedAct::TryClip(FName Clip) { if (!T.IsKnockedOut()) PlayClip(Clip); }

bool FMergedAct::Way(FVector& Start, FVector& Heading) const
{
	if (Merge.Gate <= 0.f || !bArt || T.WideDrop > 0.f) return false; // on a wide base the way through is up in the air
	Heading = -T.GetActorRightVector();
	Start = T.GetActorLocation() + T.GetActorRightVector() * 3000. + FVector(0, 0, 200);
	return true;
}

// ---------------------------------------------------------------- the attack

const TArray<FSurfer*>& FMergedAct::FillTargets()
{
	TargetScratch.Reset();
	if (Merge.bWholeRoad)
	{
		if (AttackAt < 0.f)
		{
			// It stays with this road until the attack is over.
			Road = T.BusiestRoad(RoadWithin);
			RoadAt = R.Map().Roads[Road].Closest(Flat());
		}
		if (T.Site->Near[Road].X > RoadWithin) return TargetScratch;
		// Everybody on that road, and whoever walks past close by without one.
		for (FSurfer& S : C->Surfers) if (ACrowd::IsFoe(S) && (C->IsOffRoad(S) ? FVector2f::Distance(S.Flat(), Flat()) < CloseBy * 100.f : S.Road == Road)) TargetScratch.Add(&S);
	}
	else if (Merge.bOnlyWet) { for (FSurfer& S : C->Surfers) if (ACrowd::IsFoe(S) && C->Clock() < S.WetUntil) TargetScratch.Add(&S); }
	else C->Gather(Flat(), Merge.Radius * T.Reach, TargetScratch);
	// Whoever is hidden or rides on the car
	int32 Write = 0;
	for (FSurfer* S : TargetScratch) if (!C->Special.Hides(*S)) TargetScratch[Write++] = S;
	TargetScratch.SetNum(Write, EAllowShrinking::No);
	return TargetScratch;
}

TArray<FSurfer*> FMergedAct::Targets()
{
	return FillTargets();
}

void FMergedAct::Attack()
{
	if (T.IsKnockedOut()) return;
	DropRiders();
	const TArray<FSurfer*>& Them = FillTargets();
	++Attacks;
	AttackAt = 0.f; bFlushed = false; bAimFree = true;
	T.Cooldown = Merge.Every * FMerged::Pause / 100.f;
	PlayClip("Attack");
	Say(TEXT("Attack"), T.GetActorLocation() + FVector(0, 0, 1000));
	if (Merge.Turn > 0.f && Them.Num())
	{
		// At the road, or towards the middle of whoever is close.
		FVector2f Sum = FVector2f::ZeroVector; int32 N = 0;
		if (Merge.bWholeRoad) { Sum = R.Map().Roads[Road].At(RoadAt); N = 1; }
		else for (const FSurfer* S : Them) if (FVector2f::Distance(S->Flat(), Flat()) < 6000.f) { Sum += S->Flat(); ++N; }
		if (N)
		{
			const FVector To = T.GetActorQuat().UnrotateVector(FVector(Sum.X / N, Sum.Y / N, 0) - FVector(T.GetActorLocation().X, T.GetActorLocation().Y, 0));
			WantAim = FMath::Clamp(float(FMath::RadiansToDegrees(FMath::Atan2(-To.X, FMath::Max(To.Y, 1.)))), -Merge.Turn, Merge.Turn);
		}
	}
	Started(Them);
}

void FMergedAct::Think(float Dt, TArray<FSurfer*>& InRange)
{
	if (!Together()) return;
	ShareHealth();
	if (T.IsKnockedOut()) return;
	Settle();
	StrikeDue();
	MovePlaced();
	if (AttackAt >= 0.f)
	{
		const float Before = AttackAt;
		AttackAt += Dt;
		if (!bFlushed && AttackAt >= Merge.HitSecond)
		{
			bFlushed = true;
			if (Attraction) { C->StopAttracting(Attraction); Attraction = 0; }
			Blow(FillTargets());
		}
		Step(Before, AttackAt, Dt);
		MoveRides(AttackAt, Dt);
		if (AttackAt > FMath::Max(FMergedArt::Seconds(Merge.Name, "Attack"), Merge.HitSecond + 0.5f) && Rides.IsEmpty()) { AttackAt = -1.f; WantAim = 0.f; bAimFree = true; }
	}
	else if (T.Cooldown <= 0.f)
	{
		// A boss is worth it even when it comes alone.
		const TArray<FSurfer*>& Them = FillTargets();
		if (Them.Num() >= FMerged::Least || Them.ContainsByPredicate([](const FSurfer* S) { return S->Info->bBoss; })) Attack();
		else T.Cooldown = 0.25f; // look again soon
	}
	Always(Dt);
	FPhony::MergedTick(*this, Dt);
}

bool FMergedAct::MergedBagSpot(FTransform& Out) const
{
	if (!bArt || !FMergedArt::Spot(Merge.Name, "bag", Play.Clip, Play.Time, Out, Aim)) return false;
	Out = Out * T.GetActorTransform();
	return true;
}

void FMergedAct::Blow(const TArray<FSurfer*>& Them)
{
	const float Fast = Merge.Speed * FMerged::Speed / 100.f;
	for (const FSurfer* S : Them)
	{
		const float Far = Merge.bWholeRoad && !C->IsOffRoad(*S) ? FMath::Abs(S->Along - RoadAt) * 100.f : FVector2f::Distance(S->Flat(), Flat());
		HitLater(*S, Fast > 1.f ? Far / Fast : 0.f);
	}
}

void FMergedAct::StrikeDue()
{
	if (Due.IsEmpty() && Hurts.IsEmpty()) return;
	const double Now = C->Clock();
	for (int32 i = 0; i < C->Surfers.Num(); ++i)
	{
		FSurfer& S = C->Surfers[i];
		if (!ACrowd::IsFoe(S)) continue;
		if (const double* When = Due.Find(S.Id); When && Now >= *When) { Due.Remove(S.Id); Strike(S); }
		if (const double* When = S.bDead ? nullptr : Hurts.Find(S.Id); When && Now >= *When) { Hurts.Remove(S.Id); Harm(S); }
	}
	// Somebody else was faster with a few of them.
	for (TMap<int32, double>* All : { &Due, &Hurts }) for (auto It = All->CreateIterator(); It; ++It) if (Now > It.Value() + 1.) It.RemoveCurrent();
}

void FMergedAct::Strike(FSurfer& S)
{
	if (Near(S.Pos) && FMath::FRand() < 0.3f) Say(TEXT("Caught"), S.Pos);
	Hit(S);
}

FDamageFrom FMergedAct::Either()
{
	const ATowerActor* Tower = Halves[T.Dice.FRand() < 0.5f ? 0 : 1].Get();
	return { Tower ? Tower->Index : T.Index, NAME_None };
}

void FMergedAct::Hit(FSurfer& S, float Share)
{
	const FDamageFrom By = Either();
	if (Merge.bWet) S.WetUntil = FMath::Max(S.WetUntil, C->Clock() + WetFor);
	if (S.Info->bFlies) C->Ground(S, DownFor);
	bool bJoins = false;
	if (S.Info->bBoss && FMerged::Bosses > 0 && BossClip() != ESurferClip::Num && Own(S, BossClip()) && (FMerged::Bosses > 1 || !Joined.Contains(S.Id)) && C->Show(S, BossClip(), By.Tower)) { Joined.Add(S.Id); bJoins = true; }
	if (HoldFor() > 0.f && S.Mood != ESurferMood::Held && !bJoins)
	{
		C->Stop(S, HoldFor(), Merge.bFrozen, By.Tower, !S.Info->bBoss);
		if (!S.Info->bBoss) S.StopClip = ClipFor(S);
	}
	// If this beats him he flies the same way he would have flown.
	float Far = 0.f;
	const bool bBack = Merge.PushBack > 0.f && !S.Info->bBoss && !S.Info->bFlies;
	if (bBack) S.Kick = BackSpeed(S, FMath::Min(Merge.PushBack, 45.f), Far);
	if (Merge.HurtAfter > 0.f && Share >= 1.f && !S.Info->bBoss) Hurts.Add(S.Id, C->Clock() + Merge.HurtAfter); else Harm(S, Share);
	if (S.bDead) return;
	if (bBack) { S.Kick = FVector::ZeroVector; ThrowBack(S, Merge.PushBack); }
}

void FMergedAct::Place(FSurfer& S, const FVector2f& To, float Yaw)
{
	if (S.bDead || !Stands(S)) return;
	const int32 Id = S.Id;
	Placed.RemoveAll([Id](const FPlaced& P) { return P.Id == Id; });
	Placed.Add({ Id, S.Flat(), To, S.Yaw, Yaw, S.Lift, C->Clock() });
}

void FMergedAct::MovePlaced()
{
	const double Now = C->Clock();
	for (FPlaced& P : Placed)
	{
		FSurfer* S = Someone(P.Id);
		if (!S || Now >= S->StopUntil || !Stands(*S)) { P.Id = INDEX_NONE; continue; }
		const float In = FMath::SmoothStep(0.f, 0.25f, float(Now - P.Began));
		const FVector2f At = FMath::Lerp(P.From, P.To, In);
		S->Lift = P.Lift * (1.f - In);
		S->Pos = FVector(At.X, At.Y, C->Ground(At, S->Pos.Z) + S->Lift);
		S->Yaw = P.YawFrom + FMath::FindDeltaAngleDegrees(P.YawFrom, P.Yaw) * In;
		if (In < 1.f) continue;
		P.Id = INDEX_NONE;
		// Off its way now, so it walks back later instead of jumping there.
		if (S->Mood == ESurferMood::Walk && !S->Info->bFlies) C->WalkOn(*S, 40.f);
	}
	Placed.RemoveAll([](const FPlaced& P) { return P.Id == INDEX_NONE; });
}

FVector FMergedAct::BackSpeed(const FSurfer& S, float Metres, float& Back) const
{
	Back = Metres * FMath::Max(S.Info->PushTaken, 0.f);
	if (!C->IsOffRoad(S)) Back = FMath::Min(Back, S.Along);
	const FVector2f To = C->BackFrom(S, Back);
	const float Air = FMath::Clamp(0.6f + Back * 0.012f, 0.65f, 2.3f);
	// Up exactly so fast that he is down again when he gets there, also from the top of a tower. 1500 is how fast surfers fall.
	const float Above = S.Pos.Z - C->Ground(To, S.Pos.Z);
	return FVector((To.X - S.Pos.X) / Air, (To.Y - S.Pos.Y) / Air, FMath::Max(0.5f * 1500.f * Air - Above / Air, 250.f));
}

void FMergedAct::ThrowBack(FSurfer& S, float Metres)
{
	if (S.bDead || S.Info->bBoss || S.Info->bFlies || S.Info->PushTaken <= 0.05f) return;
	const float Taken = FMath::Max(S.Info->PushTaken, .05f);
	float Back;
	const FVector Speed = BackSpeed(S, C->RoomBack(S, Metres * Taken) / Taken, Back);
	C->SetBack(S, Back);
	if (S.Mood == ESurferMood::Held) C->LetGo(S, Speed, FlyClip(S)); else C->KnockDown(S, Speed);
	S.HeldBy = Either().Tower; S.HeldUntil = C->Clock() + 3.0;
}

// ---------------------------------------------------------------- riding along

void FMergedAct::PickRiders(TArray<FSurfer*>& Them, const TCHAR* Spots, int32 Most, TFunctionRef<void(int32, FRide&)> When)
{
	if (!bArt) return;
	const FVector2f Here = Flat();
	Them.Sort([Here](const FSurfer& X, const FSurfer& Y) { return FVector2f::DistSquared(X.Flat(), Here) < FVector2f::DistSquared(Y.Flat(), Here); });
	for (int32 i = 0, N = 0; i < Them.Num() && N < Most;)
	{
		if (!CanRide(*Them[i]) || Them[i]->Mood == ESurferMood::Held) { ++i; continue; }
		FRide& Ride = Rides.AddDefaulted_GetRef();
		Ride.Id = Them[i]->Id; Ride.Spot = FName(*FString::Printf(TEXT("%s%d"), Spots, ++N));
		When(N - 1, Ride);
		Them.RemoveAt(i);
	}
}

void FMergedAct::MoveRides(float Is, float Dt)
{
	for (FRide& Ride : Rides)
	{
		FSurfer* S = Someone(Ride.Id);
		if (!S) { Ride.Id = INDEX_NONE; continue; }
		if (Is < Ride.From) continue;
		if (!Ride.bOn)
		{
			Ride.bOn = true; Ride.Start = S->Pos;
			if (!C->Hold(*S, Ride.Until - Is + 0.5f, RideClip(*S), true)) { Ride.Id = INDEX_NONE; Strike(*S); continue; }
		}
		if (S->Mood != ESurferMood::Held) { Ride.Id = INDEX_NONE; continue; }
		FTransform Seat;
		if (!FMergedArt::Spot(Merge.Name, Ride.Spot, "Attack", Is, Seat, Aim)) { Ride.Id = INDEX_NONE; continue; }
		// The place on the model is the middle of the body.
		const float In = FMath::SmoothStep(0.f, 0.4f, Is - Ride.From);
		const FVector To = FMath::Lerp(Ride.Start, T.GetActorTransform().TransformPositionNoScale(Seat.GetLocation()) - FVector(0, 0, 85), In);
		S->Vel = ((To - S->Pos) / FMath::Max(Dt, 0.005f)).GetClampedToMaxSize(4500.);
		if (S->Vel.SizeSquared2D() > 10000.) S->Yaw = FMath::RadiansToDegrees(FMath::Atan2(S->Vel.Y, S->Vel.X));
		S->Pos = To;
		if (Is >= Ride.Until) { Ride.Id = INDEX_NONE; RideEnds(*S, S->Vel); }
	}
	Rides.RemoveAll([](const FRide& Ride) { return Ride.Id == INDEX_NONE; });
}

void FMergedAct::DropRiders()
{
	for (const FRide& Ride : Rides) if (FSurfer* S = Ride.bOn ? Someone(Ride.Id) : nullptr) C->LetGo(*S, S->Vel);
	Rides.Reset();
}

void FMergedAct::RideEnds(FSurfer& S, const FVector& Speed)
{
	S.Kick = Speed;
	if (Merge.bWet) S.WetUntil = FMath::Max(S.WetUntil, C->Clock() + WetFor);
	Harm(S);
	if (S.bDead) return;
	S.Kick = FVector::ZeroVector;
	if (Merge.PushBack > 0.f) ThrowBack(S, Merge.PushBack); else C->LetGo(S, Speed, FlyClip(S));
}

void FMergedAct::Lure(const FVector& To, float Seconds, float Ring, TFunction<float(const FSurfer&)> Own, ESurferClip OwnClip, ESurferClip There, ESurferClip Go, float GoStride)
{
	if (Attraction) C->StopAttracting(Attraction);
	FAttraction Pretty;
	Pretty.Kind = Merge.Name; Pretty.At = To;
	Pretty.Reach = Merge.Radius * T.Reach / 100.f; Pretty.Ring = Ring; Pretty.Holds = 80;
	// In the short time before the hit they come about as much closer as the 12 m of the simulator.
	Pretty.Speed = 1.8f; Pretty.Stay = Seconds; Pretty.Walk = Seconds; Pretty.Rest = 1.f; Pretty.Seconds = Seconds + 0.5f;
	Pretty.Own = MoveTemp(Own); Pretty.OwnClip = OwnClip;
	if (FMerged::bOwnMoves) { Pretty.Clip = There; Pretty.GoClip = Go; Pretty.GoStride = GoStride; }
	if (const ATowerActor* Tower = Halves[1].Get()) Pretty.Tower = Tower->Index;
	Attraction = C->Attract(MoveTemp(Pretty));
}

void FMergedAct::Enchant(const TArray<FSurfer*>& Them, const FVector& By, float Seconds, ESurferClip Clip)
{
	if (Attraction) C->StopAttracting(Attraction);
	FAttraction Pretty;
	Pretty.Kind = Merge.Name; Pretty.At = By; Pretty.bPulls = false; Pretty.Holds = Them.Num();
	Pretty.Stay = Seconds; Pretty.Walk = Seconds; Pretty.Rest = 1.f; Pretty.Seconds = Seconds + 0.5f;
	// Wherever they are is close enough.
	const FVector2f Here(By.X, By.Y);
	Pretty.Own = [Here](const FSurfer& S) { return FVector2f::Distance(S.Flat(), Here) + 0.5f; };
	Pretty.OwnClip = Clip;
	if (const ATowerActor* Tower = Halves[1].Get()) Pretty.Tower = Tower->Index;
	Attraction = C->Attract(MoveTemp(Pretty));
	for (FSurfer* S : Them)
	{
		// Whoever is busy with one of its own two towers turns around.
		const int32 OldLure = S->Lure;
		const bool bWasThere = S->bLureThere;
		const FAttraction* Busy = C->Attraction(OldLure);
		const ATowerActor* With = Busy ? R.Tower(Busy->Tower) : nullptr;
		if (With && HasPart(*With)) { S->Lure = 0; S->bLureThere = false; }
		if (!C->Lure(*S, Attraction) && With && HasPart(*With)) { S->Lure = OldLure; S->bLureThere = bWasThere; }
	}
}

void FMergedAct::LureDoes(ESurferClip OwnClip) { if (FAttraction* Pretty = C->Attraction(Attraction)) Pretty->OwnClip = OwnClip; }

// ---------------------------------------------------------------- looks

bool FMergedAct::Near(const FVector& That, float Within) const { return R.Car() && FVector::DistSquared2D(That, R.Car()->GetActorLocation()) < FMath::Square((double)Within); }

FVector FMergedAct::Where(FName Name) const
{
	FTransform Is;
	return FMergedArt::Spot(Merge.Name, Name, Play.Clip, Play.Time, Is, Aim) ? T.GetActorTransform().TransformPosition(Is.GetLocation()) : T.GetActorLocation() + FVector(0, 0, 1500);
}

FVector2f FMergedAct::Flat() const { return FVector2f(T.GetActorLocation().X, T.GetActorLocation().Y); }

void FMergedAct::Say(const TCHAR* What, const FVector& From, float Volume, float Pitch) { R.Noise(FName(*(Merge.Sound + What)), From, Volume, Pitch); }

void FMergedAct::Hum(FName Sound, const FVector& From, float Volume)
{
	if (!R.Arms() || !R.Car()) return;
	float& Level = R.Arms()->Loops.FindOrAdd(Sound);
	Level = FMath::Max(Level, Volume * FMath::Clamp(1.3f - float(FVector::Dist(From, R.Car()->GetActorLocation())) / 7000.f, 0.f, 1.f));
}

void FMergedAct::SyncMergedStatus()
{
	// Think stops while it's knocked out, so a repaired half is noticed here.
	if (T.IsKnockedOut()) for (const TWeakObjectPtr<ATowerActor>& Half : Halves) if (Half.IsValid() && !Half->IsKnockedOut()) { T.Repair(); R.LinkTowers(); break; }
	// Boss pack-up, boss silence and lullabies skip Think() too: drop riders and keep shared health synced while hushed.
	if (!T.IsKnockedOut())
	{
		const bool bQuietNow = C->Special.Sleeps(T);
		if (bQuietNow)
		{
			ShareHealth();
			if (!bHushed)
			{
				AttackAt = -1.f; WantAim = 0.f; Due.Reset(); Hurts.Reset(); Placed.Reset(); DropRiders();
				if (Attraction) { C->StopAttracting(Attraction); Attraction = 0; }
				Stopped();
				FPhony::MergedStop(*this, false);
			}
		}
		bHushed = bQuietNow;
	}
}

void FMergedAct::OffscreenShape(float Dt)
{
	SyncMergedStatus();
	if (!bArt) return;
	const bool bOut = T.IsKnockedOut();
	const float Length = FMergedArt::Seconds(Merge.Name, Play.Clip);
	Play.Advance(Dt);
	PlayAdvanced += Dt;
	if (Play.Rate < 0.f ? Play.Time <= 0.f : Play.Time >= Length && Play.Clip != "Idle" && !bOut && !bGoesRound) PlayClip("Idle");
	if (bAimFree) Aim = FMath::FInterpTo(Aim, bOut ? 0.f : WantAim, Dt, 6.f);
}

bool FMergedAct::InWay(const FVector& From, const FVector& To, float Thick) const
{
	FBox Box;
	if (!bArt || !FMergedArt::Box(Merge.Name, Box)) return false;
	const FTransform At = T.GetActorTransform();
	const FVector Start = At.InverseTransformPosition(From), Stop = At.InverseTransformPosition(To);
	Box = Box.ExpandBy(Thick);
	if (!Box.IsInsideOrOn(Start) && !FMath::LineBoxIntersection(Box, Start, Stop, Stop - Start)) return false;
	// The box also holds the way through the middle and the air beside a sign. The shape that stops the car is close to what you see.
	UStaticMeshComponent* Body = Solid.Get();
	if (!Body || Body->GetCollisionEnabled() == ECollisionEnabled::NoCollision) return true;
	FHitResult Hit;
	return Body->SweepComponent(Hit, From, To, FQuat::Identity, FCollisionShape::MakeSphere(Thick));
}

void FMergedAct::Shape(float Dt)
{
	SyncMergedStatus();
	if (!bArt) return;
	const float PlayDt = FMath::Max(Dt - PlayAdvanced, 0.f);
	PlayAdvanced = 0.f;
	const bool bOut = T.IsKnockedOut();
	const float Length = FMergedArt::Seconds(Merge.Name, Play.Clip);
	Play.Advance(PlayDt);
	if (Play.Rate < 0.f ? Play.Time <= 0.f : Play.Time >= Length && Play.Clip != "Idle" && !bOut && !bGoesRound) PlayClip("Idle");
	if (Play.Clip == "Idle" && Length > 0.f)
	{
		// Once per round of the idle, two seconds in, they may have something to say.
		const float Into = FMath::Fmod(Play.Time, Length);
		if (Passed(2.f, IdleWas, Into) && Near(T.GetActorLocation(), 7000.f) && FMath::FRand() < 0.4f) Say(TEXT("Idle"), T.GetActorLocation() + FVector(0, 0, 1000));
		IdleWas = Into;
	}
	if (bAimFree) Aim = FMath::FInterpTo(Aim, bOut ? 0.f : WantAim, PlayDt, 6.f);
	Art.Begin(bHasViewEye ? &ViewEye : nullptr);
	Art.Put(Merge.Name, T.GetActorTransform(), Play, &Memo, Aim, 0.f, TowerSeen);
	Show(Dt);
	Art.End();
}

// ---------------------------------------------------------------- all of them

TSharedPtr<FTowerAct> MakeMergedShow(ATowerActor& Tower, const FMergeInfo& Merge);
TSharedPtr<FTowerAct> MakeMergedCrowd(ATowerActor& Tower, const FMergeInfo& Merge);
TSharedPtr<FTowerAct> MakeMergedMax(ATowerActor& Tower, const FMergeInfo& Merge);

TSharedPtr<FTowerAct> MakeMerged(ATowerActor& Tower)
{
	const TOptional<FMergeInfo> M = MergedTowers::Info(Tower.Info->Name);
	if (!M) return nullptr;
	if (TSharedPtr<FTowerAct> Own = MakeMergedShow(Tower, *M)) return Own;
	if (TSharedPtr<FTowerAct> Own = MakeMergedCrowd(Tower, *M)) return Own;
	if (TSharedPtr<FTowerAct> Own = MakeMergedMax(Tower, *M)) return Own;
	return MakeShared<FMergedAct>(Tower, *M);
}
