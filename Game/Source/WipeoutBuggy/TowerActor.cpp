#include "TowerActor.h"
#include "PhoneCpu.h"
#include "PhoneSleep.h"
#include "TowerFlight.h"
#include "TowerSquares.h"
#include "Camera/PlayerCameraManager.h"
#include "ClamAct.h"
#include "Kismet/GameplayStatics.h"
#include "SpeedSwitches.h"
#include "Endless.h"
#include "MergedTowers.h"
#include "NewCars.h"
#include "WhistlerAct.h"
#include "TowerAct.h"
#include "TowerArt.h"
#include "TowerFade.h"
#include "TowerBase.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "DrivingEffects.h"
#include "GameData.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "RoadMap.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "WeaponStormGrid.h"

namespace
{
	const FName WaterCannon("WaterCannon"), Freezer("Freezer"), GiantFan("GiantFan"), LightningTower("LightningTower");
	const FName N_DamageTaken("DamageTaken"), N_Flood("Flood"), N_RoadFloodEvery("RoadFloodEvery"), N_RoadFloodDamage("RoadFloodDamage"), N_RoadFloodPush("RoadFloodPush");
	const FName N_WetSeconds("WetSeconds"), N_CannonFlood("CannonFlood"), N_BeamRampPerSecond("BeamRampPerSecond"), N_Damage("Damage"), N_BeamMostRamp("BeamMostRamp");
	const FName N_Interval("Interval"), N_LineLength("LineLength"), N_LineWidth("LineWidth"), N_StrongestDamage("StrongestDamage"), N_Push("Push"), N_SlideSeconds("SlideSeconds");
	const FName N_BurnShare("BurnShare"), N_BurnSeconds("BurnSeconds"), N_Shots("Shots"), N_TargetStrongest("TargetStrongest"), N_SplashRadius("SplashRadius");
	const FName N_WaveLength("WaveLength"), N_CannonSplash("CannonSplash"), N_CannonWave("CannonWave"), N_CannonJet("CannonJet"), N_CannonShot("CannonShot");
	const FName N_FrozenDamageTaken("FrozenDamageTaken"), N_ShatterShare("ShatterShare"), N_ShatterRadius("ShatterRadius"), N_IceAgeEvery("IceAgeEvery"), N_Age("Age");
	const FName N_IceAgeSeconds("IceAgeSeconds"), N_Boss("Boss"), N_BossFreezeEvery("BossFreezeEvery"), N_BossFreezeSeconds("BossFreezeSeconds"), N_BossSmashDamage("BossSmashDamage");
	const FName N_IceAge("IceAge"), N_IceRoadSlow("IceRoadSlow"), N_StormDps("StormDps"), N_SnowmanEvery("SnowmanEvery"), N_Man("Man"), N_SnowmanHolds("SnowmanHolds");
	const FName N_SnowmanSeconds("SnowmanSeconds"), N_BeamDps("BeamDps"), N_Slow("Slow"), N_SlowSeconds("SlowSeconds"), N_FreezeSeconds("FreezeSeconds");
	const FName N_SnowballHit("SnowballHit"), N_FreezeHit("FreezeHit");

	UMaterialInterface* CachedGhostMaterial(bool bAllowed)
	{
		static TWeakObjectPtr<UMaterialInterface> CachedYes, CachedNo;
		TWeakObjectPtr<UMaterialInterface>& Slot = bAllowed ? CachedYes : CachedNo;
		if (!Slot.IsValid())
			Slot = Cast<UMaterialInterface>(FSoftObjectPath(bAllowed ? TEXT("/Game/Art/Materials/MI_GhostYes.MI_GhostYes") : TEXT("/Game/Art/Materials/MI_GhostNo.MI_GhostNo")).TryLoad());
		return Slot.Get();
	}

	/** Which parts of the model are visible, from the art's own tables. */
	TSet<FName> CannonModules(int32 F, int32 P)
	{
		TSet<FName> On = { "01", "02", "RT", "03" };
		const auto Swap = [&](std::initializer_list<const TCHAR*> Show, std::initializer_list<const TCHAR*> Hide) { for (const TCHAR* S : Show) On.Add(S); for (const TCHAR* H : Hide) On.Remove(H); };
		const auto Flood = [&](int32 T)
		{
			if (T >= 1) Swap({ TEXT("F1") }, {}); if (T >= 2) Swap({ TEXT("F2") }, {}); if (T >= 3) Swap({ TEXT("F3"), TEXT("F35") }, { TEXT("03"), TEXT("F1") });
			if (T >= 4) Swap({ TEXT("F4") }, {}); if (T >= 5) Swap({ TEXT("F5"), TEXT("FW") }, {}); if (T >= 6) Swap({ TEXT("F6") }, { TEXT("F4"), TEXT("FW"), TEXT("F35") });
		};
		const auto Pressure = [&](int32 T)
		{
			if (T >= 1) Swap({ TEXT("P1") }, {}); if (T >= 2) Swap({ TEXT("P2") }, {}); if (T >= 3) Swap({ TEXT("P3"), TEXT("PF"), TEXT("P35") }, { TEXT("03"), TEXT("P1") });
			if (T >= 4) Swap({ TEXT("PH"), TEXT("P4") }, {}); if (T >= 5) Swap({ TEXT("P5") }, { TEXT("PF") }); if (T >= 6) Swap({ TEXT("P6") }, { TEXT("P35"), TEXT("P4"), TEXT("P5") });
		};
		if (F >= P) Flood(F); else Pressure(P);
		if (F >= 2) On.Add("F2");
		if (P >= 2) On.Add("P2");
		if (F && P)
		{
			if (F <= 2 && P <= 2) Swap({ TEXT("FP") }, { TEXT("F1"), TEXT("P1") });
			else if (F >= 3) Swap({ TEXT("PR") }, { TEXT("P1"), TEXT("FP") });
			else if (P >= 6) Swap({ TEXT("FR6") }, { TEXT("F1"), TEXT("FP"), TEXT("FR") });
			else Swap({ TEXT("FR") }, { TEXT("F1"), TEXT("FP") });
		}
		return On;
	}

	TSet<FName> FreezerModules(int32 B, int32 E)
	{
		TSet<FName> On = { "Core", "Cap", "Bill" };
		if (B >= 1) { On.Add("B1"); On.Add("Gust"); }
		if (B >= 2) On.Add("B2");
		if (B >= 3) { On.Add("B3"); On.Add("Load"); }
		if (B >= 4) On.Add("B4");
		if (B >= 5) { On.Add("B5"); On.Remove("Gust"); }
		if (B >= 6) { On.Add("B6"); On.Remove("B3"); On.Remove("Load"); On.Remove("Cap"); }
		if (E >= 1) On.Add("E1");
		if (E >= 2) On.Add("E2");
		if (E >= 3) { On.Add("E3"); On.Remove("Bill"); }
		if (E >= 4) On.Add("E4");
		if (E >= 5) On.Add("E5");
		if (E >= 6) { On.Add("E6"); On.Remove("E3"); }
		return On;
	}

	/** Parsed once from Content/Data/tower_parts.json so building 45 towers never re-parses JSON or re-probes missing meshes. */
	struct FTowerSchemaEntry
	{
		FName Name, Module;
		int32 Parent = INDEX_NONE;
		FVector Pivot = FVector::ZeroVector;
		FVector SpinAxis = FVector::ZeroVector, Size = FVector::OneVector;
		FQuat Rest = FQuat::Identity;
		float SpinSpeed = 0.f;
		uint64 WhenMask = 0;
		uint8 Role = 0; // 1=yaw, 2=pitch, 3=heave
		bool bUsesWhen = false, bSolid = false, bNoMesh = false;
		FSoftObjectPath MeshPath;
		TWeakObjectPtr<UStaticMesh> CachedMesh;
	};

	struct FTowerSchema
	{
		TArray<FTowerSchemaEntry> Entries;
		int32 YawPiece = INDEX_NONE, PitchPiece = INDEX_NONE, HeavePiece = INDEX_NONE;
	};

	const FTowerSchema* SchemaOf(FName TowerName)
	{
		static TMap<FName, FTowerSchema> Cache;
		static TSharedPtr<FJsonObject> AllJson;
		static bool bLoadedJson = false;
		if (!bLoadedJson)
		{
			bLoadedJson = true;
			FString Text;
			if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/tower_parts.json"))))
				FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), AllJson);
		}
		if (const FTowerSchema* Found = Cache.Find(TowerName)) return Found;
		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		if (!AllJson || !AllJson->TryGetArrayField(TowerName.ToString(), List)) return nullptr;

		FTowerSchema& Schema = Cache.Add(TowerName);
		const auto Vec = [](const TSharedPtr<FJsonObject>& Obj, const TCHAR* Key)
		{
			const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
			return Obj->TryGetArrayField(Key, Arr) && Arr->Num() == 3 ? FVector((*Arr)[0]->AsNumber(), (*Arr)[1]->AsNumber(), (*Arr)[2]->AsNumber()) : FVector::ZeroVector;
		};
		TMap<FString, int32> ByName;
		int32 VisualCount = 0;
		for (const TSharedPtr<FJsonValue>& Val : *List)
		{
			const TSharedPtr<FJsonObject> Obj = Val->AsObject();
			FTowerSchemaEntry Entry;
			const FString PieceName = Obj->GetStringField(TEXT("name"));
			Entry.Name = FName(*PieceName);
			Entry.Module = FName(*Obj->GetStringField(TEXT("module")));
			Entry.MeshPath = FSoftObjectPath(FString::Printf(TEXT("/Game/Art/Towers/%s/%s.%s"), *TowerName.ToString(), *PieceName, *PieceName));
			if (Obj->HasField(TEXT("solid")))
			{
				Entry.bSolid = true;
				Schema.Entries.Add(MoveTemp(Entry));
				continue;
			}
			Entry.Pivot = Vec(Obj, TEXT("pivot"));
			const TArray<TSharedPtr<FJsonValue>>* Tiers = nullptr;
			if (Obj->TryGetArrayField(TEXT("when"), Tiers))
			{
				Entry.bUsesWhen = true;
				for (const TSharedPtr<FJsonValue>& TierVal : *Tiers)
				{
					const int32 Mix = FCString::Atoi(*TierVal->AsString());
					const int32 PathA = Mix / 10, PathB = Mix % 10;
					if (PathA >= 0 && PathA <= 6 && PathB >= 0 && PathB <= 6) Entry.WhenMask |= (1ULL << (PathA * 7 + PathB));
				}
			}
			Entry.SpinAxis = Vec(Obj, TEXT("spin"));
			const TArray<TSharedPtr<FJsonValue>>* QuatArr = nullptr;
			if (Obj->TryGetArrayField(TEXT("rest"), QuatArr) && QuatArr->Num() == 4)
				Entry.Rest = FQuat((*QuatArr)[0]->AsNumber(), (*QuatArr)[1]->AsNumber(), (*QuatArr)[2]->AsNumber(), (*QuatArr)[3]->AsNumber());
			if (Obj->HasField(TEXT("scale"))) Entry.Size = Vec(Obj, TEXT("scale"));
			double SpeedVal = 0;
			Obj->TryGetNumberField(TEXT("speed"), SpeedVal);
			Entry.SpinSpeed = float(SpeedVal);
			FString ParentName, RoleName;
			if (Obj->TryGetStringField(TEXT("parent"), ParentName))
				if (const int32* ParentIdx = ByName.Find(ParentName)) Entry.Parent = *ParentIdx;
			const int32 PieceIdx = VisualCount++;
			ByName.Add(PieceName, PieceIdx);
			if (Obj->TryGetStringField(TEXT("role"), RoleName))
			{
				if (RoleName == TEXT("yaw")) { Entry.Role = 1; Schema.YawPiece = PieceIdx; }
				else if (RoleName == TEXT("pitch")) { Entry.Role = 2; Schema.PitchPiece = PieceIdx; }
				else if (RoleName == TEXT("heave")) { Entry.Role = 3; Schema.HeavePiece = PieceIdx; }
			}
			Schema.Entries.Add(MoveTemp(Entry));
		}
		return &Schema;
	}

	UStaticMesh* ResolveMesh(FTowerSchemaEntry& Entry)
	{
		if (Entry.bNoMesh) return nullptr;
		if (UStaticMesh* Existing = Entry.CachedMesh.Get()) return Existing;
		if (!FPackageName::DoesPackageExist(Entry.MeshPath.GetLongPackageName())) { Entry.bNoMesh = true; return nullptr; }
		UStaticMesh* Loaded = Cast<UStaticMesh>(Entry.MeshPath.TryLoad());
		if (Loaded) Entry.CachedMesh = Loaded;
		else Entry.bNoMesh = true;
		return Loaded;
	}
}

ATowerActor::ATowerActor()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	// Only the car bumps into towers. The camera and the surfers don't care.
	Block = CreateDefaultSubobject<UCapsuleComponent>("Block");
	Block->SetupAttachment(RootComponent);
	Block->SetCapsuleSize(270.f, 700.f);
	Block->SetRelativeLocation(FVector(0, 0, 690.f));
	Block->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Block->SetCollisionObjectType(ECC_WorldDynamic);
	Block->SetCollisionResponseToAllChannels(ECR_Ignore);
	Block->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	Block->SetGenerateOverlapEvents(false);
	Block->SetCanEverAffectNavigation(false);
}

void ATowerActor::Build(ARoundGame* InRound, FName Type, const FTowerSite* InSite, int32 InIndex)
{
	Round = InRound;
	PlacedIn = InRound->Wave();
	Site = InSite;
	Index = InIndex;
	bInstanced = (InIndex != INDEX_NONE) && FTowerArt::bEnabled;
	bIsMerged = MergedTowers::Info(Type).IsSet();
	CoreSkipped = 0.f;
	bWasCulled = false;
	Info = FGameData::Get().Tower(Type);
	Health = MaxHealth = Info->Health;
	Dice.Initialize(int32(uint32(InRound->Seed()) + uint32(InIndex) * 31u + 7u));
	Stats = FGameData::Get().TowerStats(Type, 0, 0);
	CacheStats();
	Squash = 0.2f;
	{
		const float Pop = FMath::Exp(-Squash * 4.5f) * FMath::Cos(Squash * 17.f);
		CurrentScale = FVector(1.f + Pop * 0.16f, 1.f + Pop * 0.16f, 1.f - Pop * 0.2f);
	}
	LoadPieces();
	Foot = FTransform(FRotator(0, GetActorRotation().Yaw, 0), GetActorLocation());
	if (FPhoneCpu::Physics())
	{
		Block->SetUsingAbsoluteRotation(true);
		Block->SetUsingAbsoluteScale(true);
		if (Index != INDEX_NONE && Info && Info->Name != "HermitCrab")
		{
			Block->DetachFromComponent(FDetachmentTransformRules::KeepWorldTransform);
			Block->SetMobility(EComponentMobility::Static);
		}
	}
	SetBase();
	Act = FTowerAct::For(*this);
	ShowTiers(0, 0);
	if (Act && Index != INDEX_NONE) Act->Begin();
}

void ATowerActor::EndPlay(const EEndPlayReason::Type Reason)
{
	ReleaseArtHandles();
	ReleaseBaseHandle();
	if (Act && Index != INDEX_NONE) Act->End();
	Act.Reset();
	Super::EndPlay(Reason);
}

void ATowerActor::ReleaseBaseHandle()
{
	if (BaseArtHandle == FTowerArt::InvalidHandle) return;
	if (FTowerArt* Art = Round ? Round->TowerVisualsOrNull() : nullptr) Art->Remove(BaseArtHandle);
	else BaseArtHandle = FTowerArt::InvalidHandle;
}

void ATowerActor::ReleaseArtHandles()
{
	FTowerArt* Art = Round ? Round->TowerVisualsOrNull() : nullptr;
	if (!bInstanced) return;
	for (FPiece& P : Pieces)
	{
		if (P.ArtHandle != FTowerArt::InvalidHandle)
		{
			if (Art) Art->Remove(P.ArtHandle);
			else P.ArtHandle = FTowerArt::InvalidHandle;
		}
	}
	if (Art) Art->Skin.Close(SkinRow);
	SkinRow = INDEX_NONE;
}

void ATowerActor::PickSkin(FTowerArt& Art)
{
	uint64 Seen[2] = { 0, 0 };
	for (int32 Idx = 0; Idx < FMath::Min(Pieces.Num(), FTowerSkin::MaxParts); ++Idx)
		if (Pieces[Idx].bTierSeen && Pieces[Idx].Mesh) Seen[Idx >> 6] |= 1ULL << (Idx & 63);
	const FTowerSkin::FLook* Want = Info ? FTowerSkin::Best(Info->Name, Seen) : nullptr;
	if (Want == Art.Skin.LookOf(SkinRow)) return;
	ReleaseArtHandles();
	SkinRow = Art.Skin.Open(Want, SkinLod, GetActorLocation());
	SkinWaits = SkinRow == INDEX_NONE ? Want : nullptr;
}

int32 ATowerActor::AddArt(FTowerArt& Art, int32 PieceIdx, const FTransform& At)
{
	if (SkinRow != INDEX_NONE)
	{
		const int32 Handle = Art.Skin.Show(SkinRow, PieceIdx, At);
		if (Handle != INDEX_NONE) return Handle;
	}
	return Art.Add(Pieces[PieceIdx].Mesh, CurrentLod, At, false);
}

void ATowerActor::SyncBaseVisual()
{
	if (!Under) { ReleaseBaseHandle(); return; }
	UStaticMesh* BaseMesh = Under->GetStaticMesh();
	const bool bCanInstBase = bInstanced && FTowerArt::bInstanceBases && Index != INDEX_NONE && Round && BaseMesh
		&& BaseMesh->GetName().StartsWith(TEXT("TowerBase_"));
	if (bCanInstBase)
	{
		if (Under->IsVisible()) Under->SetVisibility(false);
		if (!Under->bHiddenInGame) Under->SetHiddenInGame(true);
		if (Under->CastShadow) Under->SetCastShadow(false);
		// Half of a merged tower is hidden, but the merged tower may stand on its base. HideBase takes away the ones nobody needs.
		const FTransform BaseTf = Under->GetComponentTransform();
		if (BaseArtHandle == FTowerArt::InvalidHandle) BaseArtHandle = Round->TowerVisuals().Add(BaseMesh, 0, BaseTf, false);
		else Round->TowerVisuals().Update(BaseArtHandle, BaseTf, false);
	}
	else
	{
		ReleaseBaseHandle();
		if (Under->bHiddenInGame) Under->SetHiddenInGame(false);
		if (!Under->IsVisible()) Under->SetVisibility(true);
		if (!Under->CastShadow) Under->SetCastShadow(true);
	}
}

void ATowerActor::SetBase()
{
	ReleaseBaseHandle();
	if (Under) { Parts.RemoveAll([this](const TObjectPtr<USceneComponent>& P) { return P.Get() == Under.Get(); }); Under->DestroyComponent(); Under = nullptr; }
	if (!Site || !Info || bBaseHidden) return;
	// A merged tower gets a wide one, or it stands on what its two halves have.
	if (MergedTowers::Info(Info->Name).IsSet()) { if (WideDrop > 0.f) Under = FTowerBase::Make(*this, Foot, WideDrop, true); }
	// The top is at its feet, so nobody floats on a slope. One with a way through may stand a little lower than its place. The ramp only goes where it's level.
	else if (Site->Base > 0.f && Info->Name != "RampTower") Under = FTowerBase::Make(*this, Foot, Site->Base - (Site->Where.Z - Foot.GetLocation().Z));
	if (Under)
	{
		Keep(Under);
		SyncBaseVisual();
	}
}

bool ATowerActor::MoveTo(const FTransform& To)
{
	SetActorLocationAndRotation(To.GetLocation(), To.GetRotation());
	if (Block && Block->GetAttachParent() != RootComponent)
	{
		const bool bWasStatic = Block->Mobility == EComponentMobility::Static;
		if (bWasStatic) Block->SetMobility(EComponentMobility::Movable);
		Block->SetWorldLocation(To.GetLocation() + FVector(0, 0, 690.f));
		if (bWasStatic) Block->SetMobility(EComponentMobility::Static);
	}
	for (const TPair<FName, TObjectPtr<UStaticMeshComponent>>& Pair : Solids)
	{
		UStaticMeshComponent* SolidComp = Pair.Value.Get();
		if (!SolidComp || SolidComp->GetAttachParent() == RootComponent) continue;
		const bool bWasStatic = SolidComp->Mobility == EComponentMobility::Static;
		if (bWasStatic) SolidComp->SetMobility(EComponentMobility::Movable);
		SolidComp->SetWorldLocationAndRotation(To.GetLocation(), To.GetRotation(), false, nullptr, ETeleportType::TeleportPhysics);
		if (bWasStatic) SolidComp->SetMobility(EComponentMobility::Static);
	}
	Foot = FTransform(FRotator(0, To.Rotator().Yaw, 0), To.GetLocation());
	const bool bNeeds = Site && Info && Site->Base > 0.f && Info->Name != "RampTower";
	if (Under) Under->SetVisibility(bNeeds);
	if (!bNeeds) return false;
	if (!Under) { SetBase(); return Under != nullptr; }
	FTowerBase::Settle(*Under, *this, Foot, Site->Base - (Site->Where.Z - To.GetLocation().Z));
	return false;
}

float ATowerActor::Girth() const { return Act ? Act->Girth : 520.f; }

void ATowerActor::SetBlock(float Radius)
{
	if (Radius > 0.f) Block->SetCapsuleRadius(Radius);
	Block->SetCollisionEnabled(Radius > 0.f && Index != INDEX_NONE ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
}

void ATowerActor::SetSolid(FName Name, bool bOn, float Up)
{
	// A preview stops nobody.
	const TObjectPtr<UStaticMeshComponent>* S = Solids.Find(Name);
	if (!S || !(*S)) return;
	const FVector TargetLoc = GetActorLocation() + FVector(0, 0, Up);
	const FQuat TargetRot = GetActorQuat();
	if (!(*S)->GetComponentLocation().Equals(TargetLoc, 0.1) || !(*S)->GetComponentQuat().Equals(TargetRot, 1e-4))
	{
		const bool bWasStatic = (*S)->Mobility == EComponentMobility::Static;
		if (bWasStatic) (*S)->SetMobility(EComponentMobility::Movable);
		(*S)->SetWorldLocationAndRotation(TargetLoc, TargetRot, false, nullptr, ETeleportType::TeleportPhysics);
		if (bWasStatic) (*S)->SetMobility(EComponentMobility::Static);
	}
	const ECollisionEnabled::Type WantCol = bOn && Index != INDEX_NONE ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision;
	if ((*S)->GetCollisionEnabled() != WantCol) (*S)->SetCollisionEnabled(WantCol);
}

void ATowerActor::ArtOf(FName Tower, TArray<FString>& Out)
{
	if (const FTowerSchema* Schema = SchemaOf(Tower)) for (const FTowerSchemaEntry& Entry : Schema->Entries) if (!Entry.bNoMesh) Out.Add(Entry.MeshPath.ToString());
	Out.Append(FTowerSkin::MeshesOf(Tower));
}

void ATowerActor::LoadPieces()
{
	FTowerSchema* Schema = const_cast<FTowerSchema*>(SchemaOf(Info->Name));
	if (!Schema) return;
	static TWeakObjectPtr<UPhysicalMaterial> CachedWood;
	if (!CachedWood.IsValid()) CachedWood = Cast<UPhysicalMaterial>(FSoftObjectPath(TEXT("/Game/Art/Materials/PM_Wood.PM_Wood")).TryLoad());
	CachedGhostMaterial(true);
	CachedGhostMaterial(false);

	YawPiece = Schema->YawPiece;
	PitchPiece = Schema->PitchPiece;
	HeavePiece = Schema->HeavePiece;
	Pieces.Reserve(Schema->Entries.Num());

	const FTransform RootTf = VisualRootTransform();
	for (FTowerSchemaEntry& Entry : Schema->Entries)
	{
		UStaticMesh* MeshPtr = ResolveMesh(Entry);
		if (Entry.bSolid)
		{
			// A shape that only the car feels. It stays put while the tower squashes and stretches.
			UStaticMeshComponent* SolidComp = NewObject<UStaticMeshComponent>(this);
			SolidComp->SetStaticMesh(MeshPtr);
			SolidComp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			SolidComp->SetCollisionObjectType(ECC_WorldDynamic);
			SolidComp->SetCollisionResponseToAllChannels(ECR_Ignore);
			SolidComp->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
			SolidComp->SetGenerateOverlapEvents(false);
			SolidComp->SetCanEverAffectNavigation(false);
			SolidComp->SetCastShadow(false);
			SolidComp->SetPhysMaterialOverride(CachedWood.Get());
			SolidComp->SetUsingAbsoluteLocation(true); SolidComp->SetUsingAbsoluteRotation(true); SolidComp->SetUsingAbsoluteScale(true);
			const bool bStaticSolid = FPhoneCpu::Physics() && Index != INDEX_NONE && Info && Info->Name != "HermitCrab";
			if (bStaticSolid) SolidComp->SetMobility(EComponentMobility::Static);
			else SolidComp->SetupAttachment(RootComponent);
			SolidComp->SetWorldTransform(FTransform(GetActorRotation(), GetActorLocation()));
			SolidComp->SetVisibility(false);
			SolidComp->SetHiddenInGame(true);
			SolidComp->RegisterComponent();
			Solids.Add(Entry.Name, SolidComp);
			continue;
		}
		FPiece P;
		P.Name = Entry.Name;
		P.Module = Entry.Module;
		P.Parent = Entry.Parent;
		P.Pivot = Entry.Pivot;
		P.SpinAxis = Entry.SpinAxis;
		P.Size = Entry.Size;
		P.Rest = Entry.Rest;
		P.SpinSpeed = Entry.SpinSpeed;
		P.WhenMask = Entry.WhenMask;
		P.bUsesWhen = Entry.bUsesWhen;
		P.Mesh = MeshPtr;
		P.LocalPose = FTransform(P.Rest, P.Pivot, P.Size);
		P.WorldPose = (P.Parent == INDEX_NONE) ? (P.LocalPose * RootTf) : (P.LocalPose * Pieces[P.Parent].WorldPose);
		if (MeshPtr) PieceMeshes.AddUnique(MeshPtr);

		if (!bInstanced)
		{
			USceneComponent* Comp;
			if (MeshPtr)
			{
				UStaticMeshComponent* MeshComp = NewObject<UStaticMeshComponent>(this);
				MeshComp->SetStaticMesh(MeshPtr);
				MeshComp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				MeshComp->SetGenerateOverlapEvents(false);
				MeshComp->SetCanEverAffectNavigation(false);
				Comp = MeshComp;
			}
			else Comp = NewObject<USceneComponent>(this);
			Comp->SetMobility(EComponentMobility::Movable);
			Comp->SetupAttachment(P.Parent == INDEX_NONE ? RootComponent.Get() : Pieces[P.Parent].Part.Get());
			Comp->SetRelativeTransform(P.LocalPose);
			Comp->RegisterComponent();
			P.Part = Comp;
			Parts.Add(Comp);
		}
		Pieces.Add(MoveTemp(P));
	}
}

FTransform ATowerActor::VisualRootTransform() const
{
	return FTransform(GetActorRotation(), GetActorLocation(), CurrentScale * ViewSize);
}

bool ATowerActor::IsVisualCulled() const
{
	return Act ? Act->IsVisualCulled() : bWasCulled;
}

FTransform ATowerActor::PieceWorldTransform(int32 PieceIdx) const
{
	if (!Pieces.IsValidIndex(PieceIdx)) return GetActorTransform();
	if (!bInstanced && Pieces[PieceIdx].Part) return Pieces[PieceIdx].Part->GetComponentTransform();
	return Pieces[PieceIdx].WorldPose;
}

FVector ATowerActor::PieceLocalLocation(int32 PieceIdx) const
{
	if (!Pieces.IsValidIndex(PieceIdx)) return FVector::ZeroVector;
	if (!bInstanced && Pieces[PieceIdx].Part) return Pieces[PieceIdx].Part->GetRelativeLocation();
	return Pieces[PieceIdx].LocalPose.GetLocation();
}

bool ATowerActor::IsPieceVisible(int32 PieceIdx) const
{
	if (bVisualHidden || !Pieces.IsValidIndex(PieceIdx)) return false;
	if (!bInstanced && Pieces[PieceIdx].Part) return Pieces[PieceIdx].Part->GetVisibleFlag();
	return Pieces[PieceIdx].bSeen;
}

void ATowerActor::SetPieceBase(int32 PieceIdx, const FVector& InLoc, const FVector& InScale)
{
	if (!Pieces.IsValidIndex(PieceIdx)) return;
	Pieces[PieceIdx].LocalPose.SetLocation(InLoc);
	Pieces[PieceIdx].LocalPose.SetScale3D(InScale);
	if (!bInstanced && Pieces[PieceIdx].Part)
	{
		Pieces[PieceIdx].Part->SetRelativeLocation(InLoc);
		Pieces[PieceIdx].Part->SetRelativeScale3D(InScale);
	}
	bVisualDirty = true;
	bTopZValid = false;
}

void ATowerActor::SetVisualHidden(bool bHide)
{
	if (bVisualHidden == bHide) return;
	bVisualHidden = bHide;
	bTopZValid = false;
	if (bInstanced)
	{
		if (bHide) ReleaseArtHandles();
		else { bVisualDirty = true; SyncTierVisuals(); }
		SyncBaseVisual();
		return;
	}
	for (const FPiece& P : Pieces) if (P.Part) P.Part->SetHiddenInGame(bHide);
	SyncBaseVisual();
}

double ATowerActor::VisibleTopZ() const
{
	if (Pieces.IsEmpty())
	{
		double Top = 0.0;
		ForEachComponent<UStaticMeshComponent>(false, [&Top](const UStaticMeshComponent* M) { if (M->IsVisible()) Top = FMath::Max(Top, M->Bounds.Origin.Z + M->Bounds.BoxExtent.Z); });
		return Top;
	}
	if (bTopZValid && Info && Info->Name != "HermitCrab") return CachedTopZ;
	double Top = 0.0;
	for (int32 PieceIdx = 0; PieceIdx < Pieces.Num(); ++PieceIdx)
	{
		const FPiece& P = Pieces[PieceIdx];
		if (!IsPieceVisible(PieceIdx) || !P.Mesh) continue;
		const FBox WorldBox = P.Mesh->GetBoundingBox().TransformBy(PieceWorldTransform(PieceIdx));
		Top = FMath::Max(Top, WorldBox.Max.Z);
	}
	CachedTopZ = Top;
	bTopZValid = true;
	return Top;
}

void ATowerActor::UpdateLodFromDistance(double DistCm, double LodDistScale)
{
	if (!bInstanced || bVisualHidden || !Round) return;
	const int32 NewLod = FTowerArt::PickLod(DistCm, CurrentLod, LodDistScale);
	if (SkinWaits && Round->TowerVisuals().Skin.Ready(static_cast<const FTowerSkin::FLook*>(SkinWaits), SkinLod)) { SkinWaits = nullptr; RefreshSkin(); }
	if (SkinRow != INDEX_NONE)
	{
		SkinLod = FTowerSkin::PickLod(DistCm, SkinLod, LodDistScale * FMath::Max(FTowerSkin::Reach, 0.1f));
		Round->TowerVisuals().Skin.SetLod(SkinRow, SkinLod);
	}
	if (NewLod == CurrentLod) return;
	CurrentLod = NewLod;
	FTowerArt& Art = Round->TowerVisuals();
	for (FPiece& P : Pieces) if (P.ArtHandle != FTowerArt::InvalidHandle) Art.SetLod(P.ArtHandle, CurrentLod);
}

bool ATowerActor::CanFade() const { return bInstanced && Round && FTowerFade::IsHere(); }

bool ATowerActor::ShowSeen(float Seen)
{
	if (!CanFade()) return true;
	FTowerArt& Art = Round->TowerVisuals();
	bool bAll = SkinRow == INDEX_NONE || Art.Skin.SetSeen(SkinRow, Seen);
	for (const FPiece& P : Pieces) if (P.ArtHandle != FTowerArt::InvalidHandle) bAll &= Art.SetSeen(P.ArtHandle, Seen);
	if (BaseArtHandle != FTowerArt::InvalidHandle) bAll &= Art.SetSeen(BaseArtHandle, Seen);
	if (Act) Act->SetSeen(Seen);
	ViewSeen = Seen;
	return bAll;
}

bool ATowerActor::WarmSeen(int32& Next)
{
	if (!CanFade()) return true;
	FTowerArt& Art = Round->TowerVisuals();
	if (Next == 0) { if (SkinRow != INDEX_NONE) Art.Skin.WarmSeen(SkinRow); if (BaseArtHandle != FTowerArt::InvalidHandle) Art.WarmSeen(BaseArtHandle); }
	for (int32 Some = 0; Next < Pieces.Num() && Some < 4; ++Next)
		if (const int32 Handle = Pieces[Next].ArtHandle; Handle != FTowerArt::InvalidHandle && !FTowerSkin::IsSkin(Handle)) { Art.WarmSeen(Handle); ++Some; }
	return Next >= Pieces.Num();
}

void ATowerActor::SetGrouped(bool bGroup)
{
	if (Index == INDEX_NONE || Pieces.IsEmpty() || bInstanced == bGroup) return;
	if (!bGroup)
	{
		ReleaseArtHandles();
		bInstanced = false;
		RootComponent->SetRelativeScale3D(CurrentScale);
		for (FPiece& P : Pieces)
		{
			USceneComponent* Comp;
			if (P.Mesh)
			{
				UStaticMeshComponent* MeshComp = NewObject<UStaticMeshComponent>(this);
				MeshComp->SetStaticMesh(P.Mesh.Get());
				MeshComp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				MeshComp->SetGenerateOverlapEvents(false);
				MeshComp->SetCanEverAffectNavigation(false);
				Comp = MeshComp;
			}
			else Comp = NewObject<USceneComponent>(this);
			Comp->SetMobility(EComponentMobility::Movable);
			Comp->SetupAttachment(P.Parent == INDEX_NONE ? RootComponent.Get() : Pieces[P.Parent].Part.Get());
			Comp->SetRelativeTransform(P.LocalPose);
			Comp->SetVisibility(P.bSeen, false);
			Comp->SetHiddenInGame(bVisualHidden);
			Comp->RegisterComponent();
			P.Part = Comp;
			Parts.Add(Comp);
		}
		SyncBaseVisual();
		return;
	}
	for (FPiece& P : Pieces)
	{
		if (USceneComponent* Comp = P.Part.Get())
		{
			Parts.RemoveAll([Comp](const TObjectPtr<USceneComponent>& Item) { return Item.Get() == Comp; });
			Comp->DestroyComponent();
		}
		P.Part = nullptr;
	}
	RootComponent->SetRelativeScale3D(FVector::OneVector);
	bInstanced = true;
	bVisualDirty = true;
	if (Round)
	{
		const FTowerView& CurView = Round->LastTowerView();
		if (CurView.bHasCam)
		{
			const double CurDistCm = FVector::Dist(CurView.CamLoc, GetActorLocation() + FVector(0.0, 0.0, 900.0));
			CurrentLod = FTowerArt::PickLod(CurDistCm, 0, CurView.LodDistScale);
		}
	}
	SyncTierVisuals();
	SyncBaseVisual();
}

void ATowerActor::SyncTierVisuals()
{
	bTopZValid = false;
	AimBranch.Reset();
	SpinBranch.Reset();
	SpinOnlyBranch.Reset();
	if (Pieces.IsEmpty()) return;

	// Propagate Needed upward (parents always precede children).
	for (FPiece& P : Pieces) P.bNeeded = P.bSeen;
	for (int32 Idx = Pieces.Num() - 1; Idx >= 0; --Idx)
		if (Pieces[Idx].bNeeded && Pieces[Idx].Parent != INDEX_NONE) Pieces[Pieces[Idx].Parent].bNeeded = true;

	// Build fast lists of aiming subtrees and spinning subtrees (including descendants like LightningTower S5_FX_Bolts under S5_Clouds).
	TArray<uint8, TInlineAllocator<128>> IsAim, IsSpin;
	IsAim.SetNumZeroed(Pieces.Num());
	IsSpin.SetNumZeroed(Pieces.Num());
	for (int32 Idx = 0; Idx < Pieces.Num(); ++Idx)
	{
		if (!Pieces[Idx].bNeeded) continue;
		const int32 Par = Pieces[Idx].Parent;
		if (Idx == YawPiece || Idx == PitchPiece || Idx == HeavePiece || (Par != INDEX_NONE && IsAim[Par]))
		{
			IsAim[Idx] = 1;
			AimBranch.Add(Idx);
		}
		if (Pieces[Idx].SpinSpeed != 0.f || (Par != INDEX_NONE && IsSpin[Par]))
		{
			IsSpin[Idx] = 1;
			SpinBranch.Add(Idx);
			if (!IsAim[Idx]) SpinOnlyBranch.Add(Idx);
		}
	}

	if (!bInstanced) return;
	if (bVisualHidden || !Round) { ReleaseArtHandles(); return; }

	FTowerArt& Art = Round->TowerVisuals();
	PickSkin(Art);
	const FTransform RootTf = VisualRootTransform();
	LastRootTf = RootTf;
	for (int32 Idx = 0; Idx < Pieces.Num(); ++Idx)
	{
		FPiece& P = Pieces[Idx];
		P.bWasNeeded = P.bNeeded;
		if (!P.bNeeded)
		{
			if (P.ArtHandle != FTowerArt::InvalidHandle) Art.Remove(P.ArtHandle);
			continue;
		}
		P.WorldPose = (P.Parent == INDEX_NONE) ? (P.LocalPose * RootTf) : (P.LocalPose * Pieces[P.Parent].WorldPose);
		if (P.bSeen && P.Mesh)
		{
			if (P.ArtHandle == FTowerArt::InvalidHandle) P.ArtHandle = AddArt(Art, Idx, P.WorldPose);
			else Art.Update(P.ArtHandle, P.WorldPose, false);
		}
		else if (P.ArtHandle != FTowerArt::InvalidHandle) Art.Remove(P.ArtHandle);
	}
	bVisualDirty = false;
}

void ATowerActor::ApplyActPoses(const TArray<FTransform>& InPoses, const TArray<bool>& InShown, TArray<bool>& InOutNeeded, bool bEmitVelocity)
{
	const int32 Count = FMath::Min(Pieces.Num(), FMath::Min(InPoses.Num(), InShown.Num()));
	InOutNeeded.SetNumUninitialized(Count, EAllowShrinking::No);
	for (int32 Idx = 0; Idx < Count; ++Idx) InOutNeeded[Idx] = InShown[Idx];
	for (int32 Idx = Count - 1; Idx >= 0; --Idx)
		if (InOutNeeded[Idx] && Pieces[Idx].Parent != INDEX_NONE) InOutNeeded[Pieces[Idx].Parent] = true;

	const FTransform RootTf = VisualRootTransform();
	const bool bRootChanged = bVisualDirty || !RootTf.Equals(LastRootTf, 0.001);
	if (bRootChanged) bTopZValid = false;
	LastRootTf = RootTf;
	FTowerArt* Art = (!bVisualHidden && Round) ? &Round->TowerVisuals() : nullptr;
	const bool bAllowPrev = bEmitVelocity && Squash >= 1.f;

	TArray<uint8, TInlineAllocator<128>> PieceMoved;
	PieceMoved.SetNumZeroed(Count);

	for (int32 Idx = 0; Idx < Count; ++Idx)
	{
		FPiece& P = Pieces[Idx];
		const bool bWasNeed = P.bWasNeeded;
		P.bNeeded = InOutNeeded[Idx];
		P.bWasNeeded = P.bNeeded;
		if (!P.bNeeded)
		{
			P.bSeen = false;
			if (P.ArtHandle != FTowerArt::InvalidHandle && Art) Art->Remove(P.ArtHandle);
			continue;
		}
		const bool bParentMoved = (P.Parent != INDEX_NONE) ? (PieceMoved[P.Parent] != 0) : bRootChanged;
		const bool bLocalChanged = !bWasNeed || !P.LocalPose.Equals(InPoses[Idx], 0.0005);
		const bool bMovedNow = bParentMoved || bLocalChanged;
		if (bMovedNow)
		{
			PieceMoved[Idx] = 1;
			P.LocalPose = InPoses[Idx];
			P.WorldPose = (P.Parent == INDEX_NONE) ? (P.LocalPose * RootTf) : (P.LocalPose * Pieces[P.Parent].WorldPose);
		}
		const bool bShowNow = InShown[Idx] && !bVisualHidden;
		P.bSeen = InShown[Idx];
		if (!Art) continue;
		if (bShowNow && P.Mesh)
		{
			if (P.ArtHandle == FTowerArt::InvalidHandle) P.ArtHandle = AddArt(*Art, Idx, P.WorldPose);
			else if (bMovedNow) Art->Update(P.ArtHandle, P.WorldPose, bAllowPrev);
		}
		else if (P.ArtHandle != FTowerArt::InvalidHandle) Art->Remove(P.ArtHandle);
	}
	bVisualDirty = false;
}

void ATowerActor::ShowTiers(int32 A, int32 B)
{
	bTopZValid = false;
	if (Act) { Act->SetTiers(A, B); return; }
	const TSet<FName> On = Info->Name == WaterCannon ? CannonModules(A, B) : Info->Name == Freezer ? FreezerModules(A, B) : TSet<FName>();
	const uint64 TierBit = (A >= 0 && A <= 6 && B >= 0 && B <= 6) ? (1ULL << (A * 7 + B)) : 0ULL;
	for (FPiece& P : Pieces)
	{
		P.bTierSeen = P.bUsesWhen ? ((P.WhenMask & TierBit) != 0ULL) : On.Contains(P.Module);
		P.bSeen = P.bTierSeen;
		if (!bInstanced && P.Part) P.Part->SetVisibility(P.bSeen, false);
	}
	// The wind tunnel is there to drive through.
	Block->SetCollisionEnabled(Index != INDEX_NONE && !(Info->Name == GiantFan && B >= 4) ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision);
	// From Tailwind 2 on, the fan's neck is a spring and lifts his head.
	if (Info->Name == GiantFan && YawPiece != INDEX_NONE) SetPieceBase(YawPiece, Pieces[YawPiece].Pivot + FVector(0, 0, B >= 2 ? 190.f : 0.f), Pieces[YawPiece].Size);
	SyncTierVisuals();
}

void ATowerActor::SetGhost(bool bGhost, bool bAllowed)
{
	bGhostLook = bGhost;
	UMaterialInterface* M = bGhost ? CachedGhostMaterial(bAllowed) : nullptr;
	for (USceneComponent* C : Parts) if (UStaticMeshComponent* S = Cast<UStaticMeshComponent>(C)) { S->SetOverlayMaterial(M); S->SetCastShadow(!bGhost); }
}

// ---------------------------------------------------------------- upgrades

int32 ATowerActor::Price(int32 Path) const
{
	if (Tier[Path] >= 6) return 0;
	const float Try = TierPrice[Tier[Path]];
	return FClam::Price(*this, Try >= 0.f ? FMath::RoundToInt(Try) : Info->Upgrades[Path][Tier[Path]].XpCost);
}

int32 ATowerActor::Missing(int32 Path) const { return FMath::CeilToInt(FMath::Max(Price(Path) - Bar, 0.f)); }

bool ATowerActor::CanReach(int32 Path, int32 Goal) const
{
	if (Goal <= Tier[Path] || Goal > 6 || Info->Name == "Gnorman" || MergedTowers::IsMerged(*this)) return false;
	// Going past the side limit makes this the main path, and only one path can be that.
	const int32 Side = AEndless::SideTiers(Round, FMath::RoundToInt(FGameData::Get().Rule("OffPathTiers")));
	return Goal <= Side || Tier[1 - Path] <= Side;
}

void ATowerActor::SetGoal(int32 Path, int32 Goal)
{
	if (Path < 0 || Path > 1 || !CanReach(Path, Goal)) return;
	Goals[Path] = Goal;
	const int32 Side = AEndless::SideTiers(Round, FMath::RoundToInt(FGameData::Get().Rule("OffPathTiers")));
	if (Goal > Side && Goals[1 - Path] > Side)
		Goals[1 - Path] = Tier[1 - Path] < Side ? Side : 0;
}

void ATowerActor::CheckGoals()
{
	for (int32 P : { 0, 1 }) if (Goals[P] && !CanReach(P, Goals[P])) Goals[P] = 0;
}

int32 ATowerActor::GoalPath() const
{
	const bool A = Goals[0] && CanReach(0, Goals[0]), B = Goals[1] && CanReach(1, Goals[1]);
	if (!A || !B) return A ? 0 : B ? 1 : INDEX_NONE;
	const int32 Difference = Price(0) - Price(1);
	return Difference ? int32(Difference > 0) : int32(Tier[1] < Tier[0]);
}

int32 ATowerActor::NextPath() const
{
	if (const int32 Path = GoalPath(); Path != INDEX_NONE) return Path;
	const int32 Main = Tier[1] > Tier[0] ? 1 : 0;
	return CanUpgrade(Main) ? Main : CanUpgrade(1 - Main) ? 1 - Main : INDEX_NONE;
}

float ATowerActor::BarSize() const { const int32 Path = NextPath(); return Path == INDEX_NONE ? 0.f : float(Price(Path)); }

bool ATowerActor::IsReady() const
{
	if (bFree) return true;
	const int32 Path = HasGoal() || !bSaves ? INDEX_NONE : NextPath();
	return Path != INDEX_NONE && Missing(Path) == 0;
}

TMap<FName, float> ATowerActor::StatsWith(int32 Path) const
{
	return FGameData::Get().TowerStats(Info->Name, Tier[0] + (Path == 0 ? 1 : 0), Tier[1] + (Path == 1 ? 1 : 0));
}

void ATowerActor::Upgrade(int32 Path)
{
	if (!CanUpgrade(Path)) return;
	++Tier[Path];
	CheckGoals();
	bSaves = NextPath() != INDEX_NONE;
	Stats = FGameData::Get().TowerStats(Info->Name, Tier[0], Tier[1]);
	CacheStats();
	const FIntPoint Look = AEndless::LookOf(Round, *this);
	ShowTiers(Look.X, Look.Y);
	Squash = 0.f;
	LockId = INDEX_NONE;
	bRangeSleeping = false;
	CachedTargetIds.Reset();
}

void ATowerActor::TakeNumbers()
{
	if (Info && !MergedTowers::IsMerged(*this)) { Stats = FGameData::Get().TowerStats(Info->Name, Tier[0], Tier[1]); CacheStats(); }
}

void ATowerActor::CacheStats()
{
	CachedRangeBase = Stat("Range") * 100.f;
	bHasContinuousRange = Stat("BeamRampPerSecond") > 0.f || Stat("BeamDps") > 0.f || Stat("IceRoadSlow") > 0.f || Stat("StormDps") > 0.f;
	bHasBossFreeze = Stat("BossFreezeSeconds") > 0.f;
	bHasFlood = Stat("RoadFloodEvery") > 0.f;
	bHasSnowman = Stat("SnowmanEvery") > 0.f;
	bHasTornado = Stat("TornadoEvery") > 0.f;
	bHasIceAge = Stat(N_IceAgeEvery) > 0.f;
}

bool ATowerActor::TimerDue(FName Key) const
{
	const double* Next = Timers.Find(Key);
	return !Next || Round->Crowd()->Clock() >= *Next;
}

void ATowerActor::Feed(float Xp)
{
	if (IsKnockedOut() || !bSaves) return;
	Xp *= FNewCars::BarSpeed(*Round, *this) * (TowerSquares::Has(*this, TowerSquares::Xp) ? 1.f + TowerSquares::Amount(TowerSquares::Xp) : 1.f);
	Bar += Xp; Earned += Xp;
}

void ATowerActor::HurtTower(float Damage)
{
	if (IsKnockedOut()) return;
	Health -= Damage * Stat(N_DamageTaken, 1.f) * FWhistler::Jackets(*this) * FNewCars::Guarded(*Round, *this);
	Kick = FMath::Max(Kick, 0.5f);
	if (Health <= 0.f) { Health = 0.f; bOut = true; OutTime = 0.f; ParkTime = 0.f; if (Act) Act->KnockedOut(true); Round->TowerOut(*this); }
}

void ATowerActor::Tow()
{
	bTowed = true;
	SetVisualHidden(true);
	HideBase(true);
	SetActorHiddenInGame(true);
	SetActorEnableCollision(false);
}

void ATowerActor::Repair()
{
	if (Round) if (ATowerActor* Whole = MergedTowers::Whole(*Round, *this); Whole && Whole->IsBroken()) { Whole->Repair(); return; }
	const bool bHadOut = bOut;
	bOut = false; Health = MaxHealth; ParkTime = 0.f; Squash = 0.3f;
	bRangeSleeping = false;
	CachedTargetIds.Reset();
	if (Act && bHadOut) Act->KnockedOut(false);
}

// ---------------------------------------------------------------- fighting

bool ATowerActor::Every(FName Key, float Seconds)
{
	double& Next = Timers.FindOrAdd(Key, 0.0);
	const double Now = Round->Crowd()->Clock();
	if (Now < Next) return false;
	Next = Now + Seconds;
	return true;
}

FSurfer* ATowerActor::First(const TArray<FSurfer*>& From) const
{
	FSurfer* Best = nullptr;
	float Least = TNumericLimits<float>::Max();
	for (FSurfer* S : From) if (!S->bDead) if (S->Left < Least) { Least = S->Left; Best = S; }
	return Best;
}

FSurfer* ATowerActor::Strongest(const TArray<FSurfer*>& From) const
{
	FSurfer* Best = nullptr;
	for (FSurfer* S : From) if (!S->bDead && (!Best || S->Health > Best->Health)) Best = S;
	return Best;
}

FSurfer* ATowerActor::Locked() const
{
	if (LockId == INDEX_NONE) return nullptr;
	FSurfer* S = Round->Crowd()->Find(LockId);
	if (!S || !ACrowd::IsFoe(*S) || S->bSurfsToCar || Round->Crowd()->Special.Hides(*S)) return nullptr;
	const FVector2f Me(Stand().X, Stand().Y);
	return FVector2f::Distance(S->Flat(), Me) <= Range() ? S : nullptr;
}

void ATowerActor::Line(const FSurfer& To, float Length, float Width, TArray<FSurfer*>& Out) const
{
	Out.Reset();
	const FVector2f Me(Stand().X, Stand().Y);
	const FVector2f D = To.Flat() - Me;
	const float RawL = float(D.Size());
	if (RawL < 1e-4f) return;
	const float L = FMath::Max(RawL, 1.f), Far = FMath::Max(L + 300.f, Length), HalfW = Width * 0.5f + 60.f;
	if (RawL >= 1.f)
	{
		Round->Crowd()->Along(Me, D / L, Far, HalfW, Out);
		return;
	}
	const FVector2f U = D / L;
	for (FSurfer& S : Round->Crowd()->Surfers)
	{
		if (!ACrowd::IsFoe(S)) continue;
		const FVector2f V = S.Flat() - Me;
		const float A = FVector2f::DotProduct(V, U);
		if (A > 0.f && A < Far && FMath::Abs(V.X * U.Y - V.Y * U.X) < HalfW) Out.Add(&S);
	}
}

int32 ATowerActor::BusiestRoad(float Within) const
{
	ScratchRoadSums.SetNumZeroed(Round->Map().Roads.Num(), EAllowShrinking::No);
	for (const FSurfer& S : Round->Crowd()->Surfers) if (ACrowd::IsFoe(S) && (Exit ? Exit : this)->Site->Near[S.Road].X < Within) ScratchRoadSums[S.Road] += S.Health;
	int32 Best = 0;
	for (int32 i = 1; i < ScratchRoadSums.Num(); ++i) if (ScratchRoadSums[i] > ScratchRoadSums[Best]) Best = i;
	return Best;
}

FVector ATowerActor::Muzzle() const
{
	if (Exit) return Exit->Muzzle();
	const bool bCannon = Info->Name == WaterCannon;
	if (Info->Name == LightningTower) return GetActorTransform().TransformPosition(FVector(0, 0, Tier[0] >= 6 ? 2145.f : Tier[1] >= 3 ? 1650.f : 1450.f));
	const FTransform Tf = PitchPiece != INDEX_NONE ? PieceWorldTransform(PitchPiece) : GetActorTransform();
	// The models face +Y in Unreal.
	return Tf.TransformPosition(FVector(0, bCannon ? 640.f : 230.f, bCannon ? 40.f : 0.f));
}

void ATowerActor::AimAt(const FVector& P) { AimPoint = P; }

void ATowerActor::Think(float Dt)
{
	if (bBeamOn && (bTowed || bOut || Round->Crowd()->Special.Sleeps(*this)))
	{
		bBeamOn = false;
		Round->Detail("cannon_beam_end", GetActorLocation(), .7f);
	}
	if (bTowed) return;
	if (bOut)
	{
		OutTime += Dt;
		return;
	}
	if (Info->Name == "Gnorman") return; // he does nothing at all, see FindsGnorman.cpp
	const FSpecialEnemies& Special = Round->Crowd()->Special;
	if (Special.Sleeps(*this)) return; // somebody sang to it
	Cooldown -= Dt * Rate;
	const bool bPhoneSleep = FPhoneSleep::SleepIdle();
	const bool bPhoneRhythm = FPhoneSleep::SlowRhythms();
	if (bPhoneSleep && Round->Crowd()->Alive() == 0)
	{
		bRangeSleeping = true;
		CachedTargetIds.Reset();
		if (!Act && !bBeamOn && LockId == INDEX_NONE && Lump < 0.f) return;
	}
	bool bNeedGather = Act ? Act->NeedsRange() : true;
	const int32 PhoneStride = (bPhoneSleep || bPhoneRhythm) ? FPhoneSleep::TowerTargetStride() : 1;
	const bool bPhoneTurn = (PhoneStride <= 1) || (((uint64(Round->Beat.StepCount()) + uint64(Index)) % uint64(PhoneStride)) == 0);
	const bool bPlugged = !Act && FPluggedIn::ExitOf(Index) != INDEX_NONE;
	if (!Act)
	{
		const bool bCoreGameplay = Cooldown <= 0.f || bPlugged || bHasContinuousRange
			|| (bHasBossFreeze && Round->Crowd()->Boss() != nullptr)
			|| (bHasFlood && TimerDue("flood"))
			|| (bHasSnowman && TimerDue("man"))
			|| (bHasTornado && TimerDue("nado"));
		if (!bCoreGameplay)
		{
			if (Info->Name == Freezer) bNeedGather = false;
			else if (bPhoneRhythm)
			{
				bNeedGather = !bWasCulled && bPhoneTurn;
			}
			else if (FTowerArt::bThrottleFar)
			{
				// Visual turret aim between shots: sleep off-screen, refresh every 4th think step (~15 Hz at 60 Hz FightBeat, smooth in Animate).
				bNeedGather = !bWasCulled && (((uint64(Round->Beat.StepCount()) + uint64(Index)) & 3) == 0);
			}
		}
	}
	const bool bWantTargets = bNeedGather;
	if (bPlugged) bRangeSleeping = false;
	if (bNeedGather && bPhoneSleep && Round->Crowd()->Alive() == 0)
	{
		bNeedGather = false;
		Targets.Reset();
	}
	else if (bNeedGather && (bPhoneSleep || bPhoneRhythm))
	{
		const FVector2f Me(GetActorLocation().X, GetActorLocation().Y);
		const float RangeCm = Range();
		const float RangeSq = RangeCm * RangeCm;
		const bool bSpecial = Special.HasJobs();
		const bool bCanFastExit = !Act && !bBeamOn && LockId == INDEX_NONE && !bPlugged && !(bHasIceAge && TimerDue(N_Age));
		if (bPhoneSleep && bRangeSleeping)
		{
			if (!bPhoneTurn)
			{
				bNeedGather = false;
				Targets.Reset();
				if (bCanFastExit) { Lump = -1.f; return; }
			}
			else
			{
				// Fast O(1) grid early-out probe: wake immediately on first surfer in range without filling Targets.
				const bool bAnyInRange = Round->Crowd()->AnyNear(Me, RangeCm, [&Special, bSpecial](const FSurfer& S)
				{
					return !S.bSurfsToCar && (!bSpecial || !Special.Hides(S));
				});
				if (!bAnyInRange)
				{
					bNeedGather = false;
					Targets.Reset();
					if (bCanFastExit) { Lump = -1.f; return; }
				}
				else
				{
					bRangeSleeping = false;
				}
			}
		}
		else if (bPhoneRhythm && !bPhoneTurn && PhoneStride > 1)
		{
			// Between staggered 10 Hz grid refreshes, reuse cached target IDs without rescanning grid cells.
			Targets.Reset();
			for (const int32 Tid : CachedTargetIds)
			{
				FSurfer* S = Round->Crowd()->Find(Tid);
				if (S && ACrowd::IsFoe(*S) && !S->bSurfsToCar && (!bSpecial || !Special.Hides(*S)) && FVector2f::DistSquared(S->Flat(), Me) <= RangeSq)
					Targets.Add(S);
			}
			bNeedGather = false;
		}
		if (bNeedGather)
		{
			Round->Crowd()->Gather(Me, RangeCm, Targets);
			int32 Write = 0;
			for (FSurfer* S : Targets) if (!S->bSurfsToCar && (!bSpecial || !Special.Hides(*S))) Targets[Write++] = S;
			Targets.SetNum(Write, EAllowShrinking::No);
			CachedTargetIds.Reset();
			for (const FSurfer* S : Targets) CachedTargetIds.Add(S->Id);
			if (bPhoneSleep) bRangeSleeping = Targets.IsEmpty() && (Act || (!bBeamOn && !bPlugged));
		}
	}
	else if (bNeedGather)
	{
		const FVector2f Me(GetActorLocation().X, GetActorLocation().Y);
		Round->Crowd()->Gather(Me, Range(), Targets);
		// Defend the tank first. A rider can still be hit by a stray shot or by blasts.
		int32 Write = 0;
		const bool bSpecial = Special.HasJobs();
		for (FSurfer* S : Targets) if (!S->bSurfsToCar && (!bSpecial || !Special.Hides(*S))) Targets[Write++] = S;
		Targets.SetNum(Write, EAllowShrinking::No);
	}
	else Targets.Reset();
	const float Before = Cooldown;
	if (!Act)
	{
		if (!bWantTargets || !bPlugged || Round->Crowd()->Alive() == 0) Lump = -1.f;
		else if (Targets.IsEmpty()) PlugIn(Dt, Targets);
		else Lump = -1.f; // the Storm grid only knows the four towers from the start
	}
	if (Act) Act->Think(Dt, Targets);
	else if (Info->Name == WaterCannon)
	{
		const bool bWasOn = bBeamOn;
		bBeamOn = false;
		ThinkCannon(Dt, Targets);
		if (bWasOn != bBeamOn) Round->Detail(bBeamOn ? "cannon_beam_start" : "cannon_beam_end", Stand(), .7f);
	}
	else if (Info->Name == Freezer) ThinkFreezer(Dt, Targets);
	else if (Info->Name == GiantFan) ThinkFan(Dt, Targets);
	else ThinkLightning(Dt, Targets);
	Targets.Reset();
	if (Cooldown > Before) Lump = -1.f; // that shot is out, and the next one goes in as a new lump
	Exit = nullptr;
}

/** The Storm grid: with nobody around, the shot goes through the wool and comes out of a tower that has somebody. */
void ATowerActor::PlugIn(float Dt, TArray<FSurfer*>& InRange)
{
	const ATowerActor* There = Round->Tower(FPluggedIn::ExitOf(Index));
	if (!There || There == this || There->IsKnockedOut()) { Lump = -1.f; return; }
	const FVector P = There->GetActorLocation();
	const FSpecialEnemies& Special = Round->Crowd()->Special;
	Round->Crowd()->Gather(FVector2f(P.X, P.Y), Range(), InRange);
	int32 Write = 0;
	for (FSurfer* S : InRange) if (!S->bSurfsToCar && !Special.Hides(*S)) InRange[Write++] = S;
	InRange.SetNum(Write, EAllowShrinking::No);
	if (InRange.IsEmpty()) { Lump = -1.f; return; }
	// It goes in early enough to come out when the tower has reloaded. Beams send a new one every second.
	if ((Lump < 0.f && Cooldown <= FPluggedIn::Travel * Rate) || Lump > FPluggedIn::Travel + 1.f)
	{
		Lump = Lump < 0.f ? 0.f : FPluggedIn::Travel;
		FPluggedIn::Sent.Add({ Index, There->Index });
	}
	if (Lump < 0.f) { InRange.Reset(); return; }
	Lump += Dt;
	if (Lump < FPluggedIn::Travel) { InRange.Reset(); return; }
	Exit = There;
}

void FTowerFlight::Strike(ATowerActor& Tower, FSurfer& S, bool bMain, const FVector2f& Dir) const
{
	ACrowd* K = Tower.Game()->Crowd();
	const double HitNow = K->Clock();
	S.WetUntil = FMath::Max(S.WetUntil, HitNow + Wet);
	const float D = Damage * (bMain ? Strong : 1.f);
	if (Slide > 0.f) K->Stop(S, Slide, false, Tower.Index);
	K->Push(S, Push, Dir, Tower.Index);
	if (Burn > 0.f)
	{
		const float Hot = D * Burn;
		if (HitNow >= S.BurnUntil || Hot >= S.Burn) { S.Burn = Hot; S.BurnUntil = HitNow + BurnFor; S.BurnBy = Tower.Index; }
	}
	K->Hurt(S, D, { Tower.Index, NAME_None });
}

void FTowerFlight::ApplyFreezeStats(FSurfer& S, bool bWasFrozen, double FreezeNow) const
{
	if (FreezeNow >= S.FrozenUntil) return;
	if (bWasFrozen)
	{
		S.Brittle = FMath::Max(S.Brittle, FrozenTaken);
		if (ShatterShare > S.ShatterShare || (ShatterShare == S.ShatterShare && ShatterRad > S.ShatterRadius)) { S.ShatterShare = ShatterShare; S.ShatterRadius = ShatterRad; }
	}
	else
	{
		S.Brittle = FrozenTaken; S.ShatterShare = ShatterShare; S.ShatterRadius = ShatterRad;
	}
}

void FTowerFlight::LandWater(ATowerActor& Tower, const FVector& At) const
{
	ACrowd* K = Tower.Game()->Crowd();
	Tower.Game()->Fx()->Splash(At, 0.8f + Radius / 900.f);
	Tower.Game()->Noise(N_CannonSplash, At);
	const FVector2f Spot(At.X, At.Y);
	// Whoever stands where it lands is hit right away, also at the tank, at a tower or in the air. The wave takes the rest.
	const FSurfer* Main = K->Find(Target);
	const bool bWave = WaveLength > 0.f && !(Main && K->InAir(*Main));
	TArray<FSurfer*>& HitList = Tower.ScratchSurfers;
	K->Gather(Spot, Radius, HitList);
	if (bWave)
	{
		FRollingWave W;
		W.Road = Road; W.From = W.At = FMath::Min(Along + 3.f, Tower.Game()->Map().Roads[Road].Length()); W.To = FMath::Max(Along - WaveLength, 0.f); W.Speed = 26.f; W.Size = WaveLength > 25.f ? 1.25f : 0.8f;
		W.Damage = Damage; W.Push = Push; W.Wet = Wet; W.Slide = Slide; W.Tower = Tower.Index;
		W.Done.Reserve(HitList.Num());
		for (int32 i = 0; i < HitList.Num(); ++i) { FSurfer* S = HitList[i]; W.Done.Add(S->Id); Strike(Tower, *S, S->Id == Target, FVector2f::ZeroVector); }
		Tower.Game()->Roll(W);
		Tower.Game()->Noise(N_CannonWave, At);
	}
	else
	{
		for (int32 i = 0; i < HitList.Num(); ++i) { FSurfer* S = HitList[i]; Strike(Tower, *S, S->Id == Target, FVector2f::ZeroVector); }
	}
}

void FTowerFlight::LandSnow(ATowerActor& Tower, const FVector& At) const
{
	ACrowd* K = Tower.Game()->Crowd();
	Tower.Game()->Fx()->Splash(At, bGiant ? 1.6f : 0.6f, EFxLook::Snow);
	Tower.Game()->Fx()->Ring(At, Radius, FLinearColor(0.6f, 0.9f, 1.f), 0.35f);
	Tower.Game()->Noise(bGiant ? N_SnowballHit : N_FreezeHit, At);
	TArray<FSurfer*>& HitList = Tower.ScratchSurfers;
	K->Gather(FVector2f(At.X, At.Y), Radius, HitList);
	for (int32 i = 0; i < HitList.Num(); ++i)
	{
		FSurfer* S = HitList[i];
		if (S->Id == Target)
		{
			const double HitNow = K->Clock();
			const bool bWasFrozen = HitNow < S->FrozenUntil;
			K->Stop(*S, FreezeFor, true, Tower.Index);
			ApplyFreezeStats(*S, bWasFrozen, HitNow);
		}
		K->Chill(*S, Slow, SlowFor, Tower.Index);
		if (Push > 0.f) K->Push(*S, Push, FVector2f::ZeroVector, Tower.Index);
		K->Hurt(*S, Damage, { Tower.Index, NAME_None });
	}
}

void FTowerFlight::Follow(ATowerActor& Tower, bool bSnow, FVector& InOutTo) const
{
	if (const FSurfer* S = Tower.Game()->Crowd()->Find(Target)) InOutTo = S->Pos + FVector(0, 0, bSnow ? 50 : 60);
}

void FTowerFlight::Land(ATowerActor& Tower, bool bSnow, const FVector& At) const
{
	if (bSnow) LandSnow(Tower, At);
	else LandWater(Tower, At);
}

void FTowerFlight::Bind(ATowerActor& Tower, FFxShot& Shot)
{
	Shot.FiredBy = &Tower;
	Shot.bHasTowerFlight = true;
}

void ATowerActor::ThinkCannon(float Dt, TArray<FSurfer*>& InRange)
{
	ACrowd* C = Round->Crowd();
	const double Now = C->Clock();

	if (bHasFlood && InRange.Num() && Every(N_Flood, Stat(N_RoadFloodEvery) / Rate))
	{
		FRollingWave W;
		W.Road = BusiestRoad(40.f); W.From = W.At = Round->Map().Roads[W.Road].Length(); W.To = 0.f; W.Speed = 48.f; W.Size = 2.1f;
		W.Damage = Stat(N_RoadFloodDamage); W.Push = Stat(N_RoadFloodPush); W.Wet = Stat(N_WetSeconds); W.Tower = Index; W.bForce = true;
		Round->Roll(W);
		Round->Noise2D(N_CannonFlood);
	}
	if (InRange.IsEmpty()) { LockId = INDEX_NONE; Ramp = 1.f; return; }

	if (const float BeamRamp = Stat(N_BeamRampPerSecond); BeamRamp > 0.f)
	{
		const float Wet = Stat(N_WetSeconds), Damage = Stat(N_Damage), Burn = Stat(N_BurnShare), BurnSec = Burn > 0.f ? Stat(N_BurnSeconds) : 0.f, Strong = Stat(N_StrongestDamage, 1.f);
		FSurfer* T = Locked();
		if (!T) { T = Strongest(InRange); if (!T) return; LockId = T->Id; Ramp = 1.f; }
		AimAt(T->Pos + FVector(0, 0, 80));
		bBeamOn = true;
		Ramp = FMath::Min(Stat(N_BeamMostRamp), Ramp + BeamRamp * Dt);
		const float D = Damage / Stat(N_Interval, 1.5f) * Rate * Ramp * Dt;
		const FVector End = T->Pos + FVector(0, 0, 70);
		const FVector Start = Muzzle();
		const float Width = 55.f + 30.f * Ramp;
		const float Scale = FDrivingEffects::TowerBeam(GetWorld(), Round->IsBuilding(), Start, End, Width);
		Round->Fx()->Beam(Start, End, Width * Scale, FLinearColor(1.f, 0.42f, 0.08f), 2.f + Ramp);
		Round->Fx()->Beam(Start, End, (26.f + 12.f * Ramp) * Scale, FLinearColor(1.f, 0.95f, 0.7f), 5.f);
		if (FMath::FRand() < Dt * 24.f) Round->Fx()->Splash(End, 0.35f, EFxLook::Heat);
		const FDamageFrom Beam{ Index, NAME_None, NAME_None, Dt };
		const auto Scald = [&](FSurfer& S, float Hot)
		{
			S.WetUntil = FMath::Max(S.WetUntil, Now + Wet);
			if (Burn > 0.f && (Now >= S.BurnUntil || Hot >= S.Burn)) { S.Burn = Hot; S.BurnUntil = Now + BurnSec; S.BurnBy = Index; }
		};
		Line(*T, Stat(N_LineLength) * 100.f, Stat(N_LineWidth) * 100.f, BeamHits);
		for (FSurfer* S : BeamHits) if (S != T) { Scald(*S, Damage * Burn); C->Hurt(*S, D * 0.5f, Beam); }
		BeamHits.Reset();
		Scald(*T, Damage * Strong * Burn);
		C->Hurt(*T, D * Strong, Beam);
		return;
	}
	if (Cooldown > 0.f)
	{
		if (const FSurfer* S = First(InRange)) AimAt(S->Pos);
		return;
	}
	Cooldown = Stat(N_Interval, 1.5f);
	FTowerFlight Hit;
	Hit.Wet = Stat(N_WetSeconds); Hit.Damage = Stat(N_Damage); Hit.Push = Stat(N_Push);
	Hit.Slide = Stat(N_SlideSeconds); Hit.Burn = Stat(N_BurnShare);
	Hit.BurnFor = Hit.Burn > 0.f ? Stat(N_BurnSeconds) : 0.f;
	Hit.Strong = Stat(N_StrongestDamage, 1.f);
	ScratchPts.Reset();
	TArray<FVector2f>& Used = ScratchPts;
	const int32 Shots = FMath::Max(FMath::RoundToInt(Stat(N_Shots, 1.f)), 1);
	const bool bStrongest = Stat(N_TargetStrongest) > 0.f;
	const float LineLen = Stat(N_LineLength);
	const float LineWid = LineLen > 0.f ? Stat(N_LineWidth) : 0.f;
	for (int32 i = 0; i < Shots; ++i)
	{
		FSurfer* T = nullptr;
		float BestLeft = TNumericLimits<float>::Max();
		for (FSurfer* S : InRange)
		{
			if (S->bDead) continue;
			bool bTooClose = false;
			for (const FVector2f& U : Used) if (FVector2f::Distance(U, S->Flat()) < 800.f) { bTooClose = true; break; }
			if (bTooClose) continue;
			if (bStrongest) { if (!T || S->Health > T->Health) T = S; }
			else if (S->Left < BestLeft) { BestLeft = S->Left; T = S; }
		}
		if (!T) break;
		Used.Add(T->Flat());
		AimAt(T->Pos);
		Kick = 1.f;
		const int32 Id = T->Id;
		const FVector From = Muzzle();
		const FVector Origin = Stand() + FVector(0, 0, 1200.f);
		const float Flight = FMath::Clamp(FVector::Dist(Origin, T->Pos) / 6500.f, 0.12f, 0.55f);
		if (LineLen > 0.f)
		{
			// The cutting jet is instant and goes through everyone in line.
			Line(*T, LineLen * 100.f, LineWid * 100.f, BeamHits);
			const FVector2f Dir = (T->Flat() - FVector2f(Origin.X, Origin.Y)).GetSafeNormal();
			const FVector End = T->Pos + FVector(Dir.X, Dir.Y, 0) * FMath::Max(LineLen * 100.f - FVector::Dist2D(Origin, T->Pos), 300.f);
			Round->Jet(From, FVector(End.X, End.Y, C->Ground(FVector2f(End.X, End.Y), T->Pos.Z) + 60.f), Hit.Burn > 0.f);
			for (FSurfer* S : BeamHits) Hit.Strike(*this, *S, S == T, Dir);
			BeamHits.Reset();
			continue;
		}
		FFxShot Shot;
		Shot.From = From; Shot.To = T->Pos; Shot.Flight = Flight; Shot.Arch = 160.f; Shot.Size = 95.f; Shot.Trail = 9;
		Hit.Target = Id; Hit.Road = T->Road; Hit.Along = T->Along;
		Hit.Radius = Stat(N_SplashRadius, 4.f) * 100.f; Hit.WaveLength = Stat(N_WaveLength);
		Shot.TowerFlight = Hit;
		FTowerFlight::Bind(*this, Shot);
		Round->Fx()->Throw(MoveTemp(Shot));
	}
	Round->Noise(LineLen > 0.f ? N_CannonJet : N_CannonShot, Stand());
}

void ATowerActor::ThinkFreezer(float Dt, TArray<FSurfer*>& InRange)
{
	ACrowd* C = Round->Crowd();
	FTowerFlight Hit;
	Hit.FrozenTaken = Stat(N_FrozenDamageTaken, 1.f);
	Hit.ShatterShare = Stat(N_ShatterShare); Hit.ShatterRad = Stat(N_ShatterRadius);
	const auto Freeze = [&](FSurfer& S, float Seconds, bool bForce)
	{
		const double FreezeNow = C->Clock();
		const bool bWasFrozen = FreezeNow < S.FrozenUntil;
		C->Stop(S, Seconds, true, Index, bForce);
		Hit.ApplyFreezeStats(S, bWasFrozen, FreezeNow);
	};

	// They take turns: the whole map never freezes again right after it has thawed, however many freezers can do it.
	if (const float IceAgeEvery = Stat(N_IceAgeEvery); IceAgeEvery > 0.f && C->Alive() > 8 && Round->IceAgeCanCome() && Every(N_Age, IceAgeEvery / Rate))
	{
		const float IceAgeSec = ARoundGame::IceAgeLastsTry >= 0.f ? ARoundGame::IceAgeLastsTry : Stat(N_IceAgeSeconds);
		for (FSurfer& S : C->Surfers) if (ACrowd::IsFoe(S) && C->CanIce(S, Index)) { Freeze(S, IceAgeSec, !S.Info->bBoss); C->Iced(S, IceAgeSec, Index); }
		Round->IceAge(GetActorLocation());
	}
	if (bHasBossFreeze && C->Boss())
		for (FSurfer* S : InRange)
		{
			// Absolute Zero: a boss turns to ice, and the ring on the ground says "ram me".
			if (S->bDead || !S->Info->bBoss) continue;
			if (Every(N_Boss, Stat(N_BossFreezeEvery, 12.f)))
			{
				Freeze(*S, Stat(N_BossFreezeSeconds), true);
				S->Smash = Stat(N_BossSmashDamage);
				AimAt(S->Pos + FVector(0, 0, 400));
				const FVector Start = Muzzle(), End = S->Pos + FVector(0, 0, 400);
				const float Scale = FDrivingEffects::TowerBeam(GetWorld(), Round->IsBuilding(), Start, End, 200.f);
				Round->Fx()->Beam(Start, End, 200.f * Scale, FLinearColor(0.6f, 0.9f, 1.f), 6.f);
				Round->Fx()->Ring(S->Pos, 1600.f, FLinearColor(0.6f, 0.92f, 1.f), 0.7f); Round->Fx()->Splash(S->Pos + FVector(0, 0, 300), 2.5f, EFxLook::Ice);
				Round->Noise2D(N_IceAge);
			}
			if (S->Smash > 0.f && C->Clock() < S->FrozenUntil) Round->Fx()->Disc(S->Pos, 620.f + 90.f * FMath::Sin(C->Clock() * 9.0), FLinearColor(0.35f, 0.85f, 1.f), 0.55f);
		}
	const float IceRoadSlow = Stat(N_IceRoadSlow), StormDps = Stat(N_StormDps);
	if (IceRoadSlow > 0.f || StormDps > 0.f)
	{
		const float StormDmg = StormDps * Dt * Rate;
		const FDamageFrom Storm{ Index, NAME_None, NAME_None, Dt };
		for (FSurfer* S : InRange)
		{
			if (IceRoadSlow > 0.f) C->Chill(*S, IceRoadSlow, 0.5f, Index);
			if (StormDps > 0.f) C->Hurt(*S, StormDmg, Storm);
		}
	}
	if (const float SnowmanEvery = Stat(N_SnowmanEvery); SnowmanEvery > 0.f && InRange.Num() > 3 && Every(N_Man, SnowmanEvery / Rate))
	{
		int32 Left = FMath::RoundToInt(ARoundGame::SnowmenHoldTry >= 0.f ? ARoundGame::SnowmenHoldTry : Stat(N_SnowmanHolds));
		const float SnowmanSec = Stat(N_SnowmanSeconds);
		ScratchSurfers = InRange;
		TArray<FSurfer*>& Row = ScratchSurfers;
		Row.Sort([](const FSurfer& A, const FSurfer& B) { return A.Along > B.Along; });
		if (Row.Num()) Round->PlaceSnowmen(Row[0]->Road, Row[0]->Along + 1.5f, SnowmanSec);
		for (FSurfer* S : Row) if (Left > 0 && !S->bDead && !S->Info->bFlies && C->CanIce(*S, Index)) { --Left; C->Stop(*S, SnowmanSec, false, Index, !S->Info->bBoss); C->Iced(*S, SnowmanSec, Index); }
	}
	if (InRange.IsEmpty()) { LockId = INDEX_NONE; return; }
	const float BeamDps = Stat(N_BeamDps);
	if (BeamDps > 0.f)
	{
		FSurfer* T = Locked();
		if (!T) { T = Strongest(InRange); if (T) LockId = T->Id; }
		if (T)
		{
			AimAt(T->Pos + FVector(0, 0, 80));
			const FVector End = T->Pos + FVector(0, 0, 90);
			const FVector Start = Muzzle();
			const float Scale = FDrivingEffects::TowerBeam(GetWorld(), Round->IsBuilding(), Start, End, 60.f);
			Round->Fx()->Beam(Start, End, 60.f * Scale, FLinearColor(0.25f, 0.75f, 1.f), 2.f);
			Round->Fx()->Beam(Start, End, 26.f * Scale, FLinearColor(0.9f, 0.98f, 1.f), 5.f);
			Freeze(*T, 0.4f, !T->Info->bBoss);
			C->Hurt(*T, BeamDps * Dt * Rate, { Index, NAME_None, NAME_None, Dt });
		}
	}
	if (Cooldown > 0.f) return;
	const double Now = C->Clock();
	FSurfer* BestRested = nullptr;
	FSurfer* BestAny = nullptr;
	float RestedLeft = TNumericLimits<float>::Max();
	float AnyLeft = TNumericLimits<float>::Max();
	for (FSurfer* S : InRange)
	{
		if (S->bDead) continue;
		if (S->Left < AnyLeft) { AnyLeft = S->Left; BestAny = S; }
		if (C->CanStop(*S) && S->Left < RestedLeft) { RestedLeft = S->Left; BestRested = S; }
	}
	FSurfer* T = BestRested ? BestRested : BestAny;
	if (!T) return;
	Cooldown = Stat(N_Interval, 1.4f);
	Kick = 1.f;
	if (BeamDps <= 0.f) AimAt(T->Pos);
	const bool bGiant = Tier[0] >= 3;
	const int32 Id = T->Id;
	FFxShot Shot;
	Shot.From = bGiant ? Stand() + FVector(0, 0, 1750.f) : Muzzle();
	Shot.To = T->Pos; Shot.Look = EFxLook::Snow;
	Shot.Flight = bGiant ? 0.55f : FMath::Clamp(FVector::Dist(Stand() + FVector(0, 0, 1200.f), T->Pos) / 5500.f, 0.12f, 0.5f);
	Shot.Arch = bGiant ? 700.f : 120.f; Shot.Size = bGiant ? 330.f : 70.f; Shot.Trail = bGiant ? 2 : 5;
	Hit.Target = Id; Hit.bGiant = bGiant;
	Hit.Radius = Stat(N_SplashRadius, 4.5f) * 100.f; Hit.Damage = Stat(N_Damage);
	Hit.Slow = Stat(N_Slow); Hit.SlowFor = Stat(N_SlowSeconds); Hit.Push = Stat(N_Push); Hit.FreezeFor = Stat(N_FreezeSeconds);
	Shot.TowerFlight = Hit;
	FTowerFlight::Bind(*this, Shot);
	Round->Fx()->Throw(MoveTemp(Shot));
	Round->Noise("FreezerShot", Stand());
}

// ---------------------------------------------------------------- looks

void ATowerActor::Animate(float Dt, bool bPaused, const FTowerView* View)
{
	if (FSpeedLab::bNoTowerParts || bTowed) return;
	if (FSpeedLab::bSkipHiddenWork && (IsHidden() || !RootComponent || !RootComponent->IsVisible())) return;
	if (FSpeedLab::bCullBehindCam || FSpeedLab::bCullFarAway)
	{
		if (const APlayerCameraManager* CamMgr = UGameplayStatics::GetPlayerCameraManager(this, 0))
		{
			const FVector CamPos = CamMgr->GetCameraLocation();
			const FVector MyLoc = GetActorLocation();
			if (FSpeedLab::bCullBehindCam && !FSpeedLab::IsInFrontOfCamera(CamPos, CamMgr->GetCameraRotation().Vector(), MyLoc, 1200.f, 0.20f)) return;
			if (FSpeedLab::bCullFarAway && FVector::DistSquared(CamPos, MyLoc) > FMath::Square(FSpeedLab::FarCutoffCm)) return;
		}
	}
	const bool bWasSquashing = Squash < 1.f;
	Squash = FMath::Min(Squash + Dt * 2.3f, 1.f);
	const bool bPopChanged = bWasSquashing || Squash < 1.f;
	if (bPopChanged)
	{
		const float Pop = Squash >= 1.f ? 0.f : FMath::Exp(-Squash * 4.5f) * FMath::Cos(Squash * 17.f);
		const float Shrink = Squash < 0.12f ? Squash / 0.12f : 1.f;
		CurrentScale = FVector((1.f + Pop * 0.16f) * Shrink, (1.f + Pop * 0.16f) * Shrink, (1.f - Pop * 0.2f) * Shrink);
		bVisualDirty = true;
		if (!bInstanced || Pieces.IsEmpty()) RootComponent->SetRelativeScale3D(CurrentScale);
	}
	if (bPaused)
	{
		if (bInstanced && !bVisualHidden && (bPopChanged || bVisualDirty)) SyncTierVisuals();
		return;
	}
	if (!FSpeedLab::bNoTowerFx) DrawGusts(Dt);
	Clock += Dt;
	Kick = FMath::Max(Kick - Dt * 4.f, 0.f);

	if (Act) { Act->Animate(Dt, View); return; }

	if (bOut || bWasOut)
	{
		const FRotator Home(bOut ? FMath::Min(OutTime * 40.f, 9.f) : 0.f, GetActorRotation().Yaw, bOut ? 6.f : 0.f);
		if (!GetActorRotation().Equals(Home, 0.01)) { SetActorRotation(Home); bVisualDirty = true; }
		bWasOut = bOut;
	}
	if (bVisualHidden) return;

	CoreSkipped += Dt;
	double DistCm = 0.0;
	ETowerStep StepMode = ETowerStep::StepNear;
	const bool bPrevCulled = bWasCulled;
	if (View && View->bHasCam)
	{
		StepMode = View->Evaluate(GetActorLocation() + FVector(0.0, 0.0, 900.0), 2200.0, FTowerArt::bThrottleFar, bPopChanged || bVisualDirty, bWasCulled, DistCm, uint32(FMath::Max(Index, 0)));
		if (StepMode == ETowerStep::Skip) return;
		if (bInstanced) UpdateLodFromDistance(DistCm, View->LodDistScale);
	}
	const float StepDt = CoreSkipped;
	CoreSkipped = 0.f;

	// If a core turret just woke up from off-screen sleep, refresh its visual AimPoint immediately on frame 0 so it never snaps later.
	if (bPrevCulled && !bWasCulled && !bOut && YawPiece != INDEX_NONE && Round && Info && Info->Name != Freezer)
	{
		const FVector2f WakeMe(GetActorLocation().X, GetActorLocation().Y);
		Round->Crowd()->Gather(WakeMe, Range(), ScratchSurfers);
		const FSpecialEnemies& WakeSpecial = Round->Crowd()->Special;
		const FSurfer* WakeBest = nullptr;
		float WakeBestLeft = TNumericLimits<float>::Max();
		const FSurfer* WakeFlyer = nullptr;
		float WakeFlyerLeft = TNumericLimits<float>::Max();
		const bool bFanTower = (Info->Name == GiantFan);
		for (const FSurfer* S : ScratchSurfers)
		{
			if (!S || S->bDead || (WakeSpecial.HasJobs() && WakeSpecial.Hides(*S))) continue;
			if (bFanTower && S->Info->bFlies)
			{
				if (S->Left < WakeFlyerLeft) { WakeFlyerLeft = S->Left; WakeFlyer = S; }
			}
			else if (S->Left < WakeBestLeft) { WakeBestLeft = S->Left; WakeBest = S; }
		}
		if (const FSurfer* WakeMain = WakeFlyer ? WakeFlyer : WakeBest) AimAt(WakeMain->Pos);
	}

	bool bRootDirty = bPopChanged || bVisualDirty;
	bool bAimChanged = false;
	if (YawPiece != INDEX_NONE)
	{
		float WantYaw = Yaw, WantPitch = bOut ? 24.f : 0.f;
		if (!AimPoint.IsZero() && !bOut)
		{
			const FVector D = GetActorTransform().InverseTransformPositionNoScale(AimPoint) - FVector(0, 0, 1100.f);
			WantYaw = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)) - 90.f;
			WantPitch = FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(-D.Z, FVector2D(D.X, D.Y).Size())), -10.f, 26.f);
		}
		Yaw += FMath::FindDeltaAngleDegrees(Yaw, WantYaw) * FMath::Min(StepDt * 8.f, 1.f);
		Pitch += (WantPitch - Pitch) * FMath::Min(StepDt * 8.f, 1.f);
		const float AimEps = (View && View->bHasCam && FTowerArt::bThrottleFar) ? (DistCm > 12000.0 ? 0.35f : DistCm > 6000.0 ? 0.15f : 0.05f) : 0.01f;
		if (FMath::Abs(Yaw - LastAimYaw) > AimEps || FMath::Abs(Pitch - LastAimPitch) > AimEps || FMath::Abs(Kick - LastKick) > 0.002f)
		{
			bAimChanged = true;
			LastAimYaw = Yaw;
			LastAimPitch = Pitch;
			LastKick = Kick;
			Pieces[YawPiece].LocalPose.SetRotation(FRotator(0, Yaw, 0).Quaternion());
			// Nose down turns about the model's side axis, which is X once it faces +Y.
			if (PitchPiece != INDEX_NONE) Pieces[PitchPiece].LocalPose.SetRotation(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(-(Pitch - Kick * 6.f))));
			if (HeavePiece != INDEX_NONE) Pieces[HeavePiece].LocalPose.SetRotation(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(FMath::Lerp(20.f, -28.f, FMath::Clamp(Kick, 0.f, 1.f)))));
			if (!bInstanced)
			{
				Pieces[YawPiece].Part->SetRelativeRotation(Pieces[YawPiece].LocalPose.GetRotation());
				if (PitchPiece != INDEX_NONE) Pieces[PitchPiece].Part->SetRelativeRotation(Pieces[PitchPiece].LocalPose.GetRotation());
				if (HeavePiece != INDEX_NONE) Pieces[HeavePiece].Part->SetRelativeRotation(Pieces[HeavePiece].LocalPose.GetRotation());
			}
		}
	}

	if (!bInstanced)
	{
		if (!bOut) for (const int32 PieceIdx : SpinBranch) if (Pieces[PieceIdx].SpinSpeed != 0.f)
		{
			Pieces[PieceIdx].LocalPose.SetRotation(Pieces[PieceIdx].Rest * FQuat(Pieces[PieceIdx].SpinAxis, FMath::DegreesToRadians(FMath::Fmod(Clock * Pieces[PieceIdx].SpinSpeed, 360.f))));
			Pieces[PieceIdx].Part->SetRelativeRotation(Pieces[PieceIdx].LocalPose.GetRotation());
		}
		return;
	}

	const FTransform RootTf = VisualRootTransform();
	if (!RootTf.Equals(LastRootTf, 0.001)) bRootDirty = true;
	if (!bOut)
	{
		for (const int32 PieceIdx : SpinBranch)
		{
			FPiece& P = Pieces[PieceIdx];
			if (P.SpinSpeed != 0.f) P.LocalPose.SetRotation(P.Rest * FQuat(P.SpinAxis, FMath::DegreesToRadians(FMath::Fmod(Clock * P.SpinSpeed, 360.f))));
		}
	}
	if (!Round) return;
	FTowerArt& Art = Round->TowerVisuals();
	const bool bAllowPrev = (StepMode == ETowerStep::StepNear) && !bPopChanged && Squash >= 1.f;
	if (bRootDirty)
	{
		bTopZValid = false;
		LastRootTf = RootTf;
		for (int32 PieceIdx = 0; PieceIdx < Pieces.Num(); ++PieceIdx)
		{
			FPiece& P = Pieces[PieceIdx];
			if (!P.bNeeded) continue;
			P.WorldPose = (P.Parent == INDEX_NONE) ? (P.LocalPose * RootTf) : (P.LocalPose * Pieces[P.Parent].WorldPose);
			if (P.bSeen && P.ArtHandle != FTowerArt::InvalidHandle) Art.Update(P.ArtHandle, P.WorldPose, bAllowPrev);
		}
		bVisualDirty = false;
	}
	else if (bAimChanged)
	{
		for (const int32 PieceIdx : AimBranch)
		{
			FPiece& P = Pieces[PieceIdx];
			P.WorldPose = (P.Parent == INDEX_NONE) ? (P.LocalPose * RootTf) : (P.LocalPose * Pieces[P.Parent].WorldPose);
			if (P.bSeen && P.ArtHandle != FTowerArt::InvalidHandle) Art.Update(P.ArtHandle, P.WorldPose, bAllowPrev);
		}
		if (!bOut) for (const int32 PieceIdx : SpinOnlyBranch)
		{
			FPiece& P = Pieces[PieceIdx];
			P.WorldPose = (P.Parent == INDEX_NONE) ? (P.LocalPose * RootTf) : (P.LocalPose * Pieces[P.Parent].WorldPose);
			if (P.bSeen && P.ArtHandle != FTowerArt::InvalidHandle) Art.Update(P.ArtHandle, P.WorldPose, bAllowPrev);
		}
	}
	else if (!bOut && SpinBranch.Num())
	{
		for (const int32 PieceIdx : SpinBranch)
		{
			FPiece& P = Pieces[PieceIdx];
			P.WorldPose = (P.Parent == INDEX_NONE) ? (P.LocalPose * RootTf) : (P.LocalPose * Pieces[P.Parent].WorldPose);
			if (P.bSeen && P.ArtHandle != FTowerArt::InvalidHandle) Art.Update(P.ArtHandle, P.WorldPose, bAllowPrev);
		}
	}
}
