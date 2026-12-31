#include "MergedArt.h"
#include "InstancePool.h"
#include "MergedTowers.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "SpeedSwitches.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "PooledMesh.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "SpeedSwitches.h"

namespace
{
	constexpr float Fps = 30.f;

	FAutoConsoleVariableRef CVarMergedOne(TEXT("wb.MergedOne"), FMergedArt::OnePaint, TEXT("Merged towers with one paint each, and lighter ones from 40, 75, 140 and 230 m on. 0 draws them as they were imported."), ECVF_Default);

	/** Where the lighter versions take over, in cm (with hysteresis). The towers are 30 m tall, so this is further away than for the car. */
	int32 PickMergedLod(double Far, int32 CurrentLod, int32 MaxLod)
	{
		if (MaxLod <= 0) return 0;
		if (CurrentLod <= 0) return FMath::Min(Far > 11800.0 ? 2 : Far > 5200.0 ? 1 : 0, MaxLod);
		if (CurrentLod == 1) return FMath::Min(Far > 11800.0 ? 2 : Far < 4800.0 ? 0 : 1, MaxLod);
		return FMath::Min(Far < 4800.0 ? 0 : Far < 11200.0 ? 1 : 2, MaxLod);
	}

	/** The same for towers with one paint, which say themselves from how far on each version shows. Going back to a finer one takes a bit less than that, so nothing flickers. */
	int32 PickOneLod(double Dist, int32 CurrentLod, const TArray<double>& From)
	{
		// Fast mode brings the lighter versions closer. The two lightest only come to 60% of the way, because they are meant to be small.
		const double Near = FMath::Max(double(FSpeedSwitches::MergedNear), 0.1), Least = FMath::Max(Near, 0.6);
		int32 Lod = 0;
		for (int32 Idx = 1; Idx < From.Num(); ++Idx)
			if (Dist > From[Idx] * (Idx > 2 ? Least : Near) * (CurrentLod >= Idx ? 0.93 : 1.0)) Lod = Idx;
		return Lod;
	}

	UStaticMesh* LoadMergedMesh(const FString& Path)
	{
		static TMap<FString, TWeakObjectPtr<UStaticMesh>> Cache;
		if (const TWeakObjectPtr<UStaticMesh>* Found = Cache.Find(Path))
		{
			if (UStaticMesh* Existing = Found->Get()) return Existing;
		}
		UStaticMesh* Loaded = Cast<UStaticMesh>(FSoftObjectPath(Path).TryLoad());
		if (Loaded) Cache.Add(Path, Loaded);
		return Loaded;
	}
}

bool FMergedArt::Box(FName Model, FBox& Out)
{
	Out = FBox(ForceInit);
	const FModel* M = Find(Model);
	if (!M) return false;
	const FIntPoint Drawn = M->Drawn();
	for (int32 i = Drawn.X; i < Drawn.Y; ++i) if (const UStaticMesh* Mesh = LoadMergedMesh(M->Parts[i].Mesh)) Out += Mesh->GetBoundingBox();
	// Jets of water and lightning are part of the drawn model and reach far to the sides. The solid shape is the tower's body alone.
	if (const UStaticMesh* Solid = M->bSolid && Out.IsValid ? LoadMergedMesh(FString::Printf(TEXT("/Game/Art/Merged/%s_Solid.%s_Solid"), *Model.ToString(), *Model.ToString())) : nullptr)
	{
		const FBox Body = Solid->GetBoundingBox();
		Out.Min.X = Body.Min.X; Out.Max.X = Body.Max.X; Out.Min.Y = Body.Min.Y; Out.Max.Y = Body.Max.Y;
	}
	return Out.IsValid != 0;
}

const TMap<FName, FMergedArt::FModel>& FMergedArt::All()
{
	static TMap<FName, FModel> Out;
	static bool bRead = false;
	if (bRead) return Out;
	bRead = true;
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* Models = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/merged.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("models"), Models))
	{
		UE_LOG(LogTemp, Warning, TEXT("Merged towers: no merged.json, so they work but look like two towers. Run Tools/Import-Merged.ps1"));
		return Out;
	}
	for (const auto& P : (*Models)->Values)
	{
		const TSharedPtr<FJsonObject>& J = P.Value->AsObject();
		FModel& M = Out.Add(FName(*P.Key));
		for (const TSharedPtr<FJsonValue>& V : J->GetArrayField(TEXT("pieces")))
		{
			const TSharedPtr<FJsonObject>& O = V->AsObject();
			FModel::FPart& Part = M.Parts.AddDefaulted_GetRef();
			Part.Mesh = O->GetStringField(TEXT("mesh")); Part.Lod = FMath::RoundToInt(O->GetNumberField(TEXT("lod"))); Part.bAim = O->GetBoolField(TEXT("aim"));
			M.Lods = FMath::Max(M.Lods, Part.Lod + 1);
		}
		for (const auto& C : J->GetObjectField(TEXT("clips"))->Values)
		{
			const TArray<TSharedPtr<FJsonValue>>& N = C.Value->AsArray();
			const FName Name(*C.Key);
			M.Clips.Add(Name, { (float)N[0]->AsNumber(), (float)N[1]->AsNumber(), N[2]->AsBool() });
			if (M.First.IsNone() || Name == "Idle") M.First = Name;
		}
		FString Aim;
		if (J->TryGetStringField(TEXT("aim"), Aim) && !Aim.IsEmpty()) M.Aim = FName(*Aim);
		const TArray<TSharedPtr<FJsonValue>>* List;
		if (J->TryGetArrayField(TEXT("aimed"), List)) for (const TSharedPtr<FJsonValue>& V : *List) M.Aimed.Add(FName(*V->AsString()));
		M.bShadow = J->GetBoolField(TEXT("shadow"));
		M.bSolid = J->TryGetArrayField(TEXT("solid"), List) && List->Num() > 0;
		for (const auto& S : J->GetObjectField(TEXT("spots"))->Values)
			for (const auto& C : S.Value->AsObject()->Values)
			{
				const TArray<TSharedPtr<FJsonValue>>& N = C.Value->AsArray();
				TArray<FTransform>& Track = M.Spots.FindOrAdd(FName(*S.Key)).Add(FName(*C.Key));
				Track.Reserve(N.Num() / 7);
				for (int32 i = 0; i + 6 < N.Num(); i += 7)
				{
					const auto V = [&](int32 k) { return N[i + k]->AsNumber(); };
					Track.Emplace(FQuat(V(3), V(4), V(5), V(6)).GetNormalized(), FVector(V(0), V(1), V(2)));
				}
			}
	}
	for (auto& P : Out) P.Value.FirstOne = P.Value.Parts.Num();

	// Don't hold both JSON trees while reading the alternate materials.
	Root.Reset();
	// The same towers with one paint. They share everything else.
	TSharedPtr<FJsonObject> One;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/merged_one.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), One) || !One)
	{
		UE_LOG(LogTemp, Display, TEXT("Merged towers: no merged_one.json, so they are drawn with all their paints. Run Tools/Import-Merged.ps1 -Step one"));
		return Out;
	}
	for (const auto& P : One->Values)
	{
		FModel* M = Out.Find(FName(*P.Key));
		if (!M) continue;
		const TSharedPtr<FJsonObject>& J = P.Value->AsObject();
		for (const TSharedPtr<FJsonValue>& V : J->GetArrayField(TEXT("pieces")))
		{
			const TSharedPtr<FJsonObject>& O = V->AsObject();
			FModel::FPart& Part = M->Parts.AddDefaulted_GetRef();
			Part.Mesh = O->GetStringField(TEXT("mesh")); Part.Lod = FMath::RoundToInt(O->GetNumberField(TEXT("lod"))); Part.bAim = O->GetBoolField(TEXT("aim"));
		}
		for (const TSharedPtr<FJsonValue>& V : J->GetArrayField(TEXT("from"))) M->From.Add(V->AsNumber());
		for (const auto& L : J->GetObjectField(TEXT("lamps"))->Values)
		{
			const TArray<TSharedPtr<FJsonValue>>& N = L.Value->AsArray();
			M->Paints.Add(FString(*L.Key), FVector4f(float(N[0]->AsNumber()), float(N[1]->AsNumber()), float(N[2]->AsNumber()), float(N[3]->AsNumber())));
		}
	}
	return Out;
}

void FMergedArt::ArtOf(const TArray<FName>& Towers, TArray<FString>& Out)
{
	const TArray<FName> Whole = MergedTowers::Names();
	for (const TPair<FName, FModel>& M : All())
	{
		if (Whole.Contains(M.Key) && !Towers.Contains(M.Key)) continue;
		const FIntPoint Drawn = M.Value.Drawn();
		for (int32 Idx = Drawn.X; Idx < Drawn.Y; ++Idx) Out.Add(M.Value.Parts[Idx].Mesh);
		if (M.Value.bSolid) Out.Add(FString::Printf(TEXT("/Game/Art/Merged/%s_Solid.%s_Solid"), *M.Key.ToString(), *M.Key.ToString()));
	}
}

float FMergedArt::Frame(const FModel& M, FName Clip, float Time)
{
	const FClip* C = M.Clips.Find(Clip.IsNone() ? M.First : Clip);
	if (!C) C = M.Clips.Find(M.First);
	if (!C) return 0.f;
	const float Last = FMath::Max(C->Count - 1.f, 0.f), T = FMath::Max(Time, 0.f) * Fps;
	return C->Start + (C->bLoop && Last > 0.f ? FMath::Fmod(T, Last) : FMath::Min(T, Last));
}

float FMergedArt::Seconds(FName Model, FName Clip)
{
	const FModel* M = Find(Model);
	const FClip* C = M ? M->Clips.Find(Clip) : nullptr;
	return C ? FMath::Max(C->Count - 1.f, 0.f) / Fps : 0.f;
}

TArray<FName> FMergedArt::Clips(FName Model)
{
	TArray<FName> Out;
	if (const FModel* M = Find(Model)) M->Clips.GetKeys(Out);
	Out.Sort(FNameLexicalLess());
	return Out;
}

bool FMergedArt::Spot(FName Model, FName Name, FName Clip, float Time, FTransform& Out, float Aim)
{
	const FModel* M = Find(Model);
	const TMap<FName, TArray<FTransform>>* Spots = M ? M->Spots.Find(Name) : nullptr;
	const FName Which = M && !M->Clips.Contains(Clip) ? M->First : Clip;
	const TArray<FTransform>* Track = Spots ? Spots->Find(Which) : nullptr;
	if (!Track || Track->IsEmpty()) return false;
	const float At = Frame(*M, Which, Time) - M->Clips[Which].Start;
	const int32 i = FMath::Clamp(FMath::FloorToInt(At), 0, Track->Num() - 1), k = FMath::Min(i + 1, Track->Num() - 1);
	Out.Blend((*Track)[i], (*Track)[k], FMath::Clamp(At - i, 0.f, 1.f));
	if (Aim != 0.f && M->Aimed.Contains(Name) && Name != M->Aim)
	{
		FTransform Middle;
		if (Spot(Model, M->Aim, Clip, Time, Middle))
		{
			const FQuat Turn(FRotator(0, Aim, 0));
			Out = Out * FTransform(Turn, Middle.GetLocation() - Turn.RotateVector(Middle.GetLocation()));
		}
	}
	return true;
}

void FMergedArt::FPool::End(int32 Index)
{
	UInstancedStaticMeshComponent* Comp = Mesh.Get();
	if (!Comp) return;
	const int32 Used = Now.Num();
	if (Used == 0)
	{
		if (Shown > 0 || Comp->IsVisible()) Comp->SetVisibility(false);
		if (FInstancePool::bUnregEmpty && Comp->IsRegistered()) Comp->UnregisterComponent();
		Shown = 0;
		bHadMotion = false;
		LastNow.Reset();
		LastData.Reset();
		return;
	}
	if (!Comp->IsRegistered() && Comp->GetOwner() && !Comp->GetOwner()->IsActorBeingDestroyed()) Comp->RegisterComponent();
	if (!Comp->IsVisible()) Comp->SetVisibility(true);
	const bool bCast = bShadow && !(bFinest && FTowerShadows::bLightMerged);
	if (bool(Comp->CastShadow) != bCast) Comp->SetCastShadow(bCast);
	if (const bool bWant = FTowerShadows::Rate > 0.f; bTimed != bWant)
	{
		bTimed = bWant;
		Comp->ShadowCacheInvalidationBehavior = bTimed ? EShadowCacheInvalidationBehavior::Rigid : EShadowCacheInvalidationBehavior::Auto;
		Comp->MarkRenderStateDirty();
	}

	const int32 Have = Comp->GetInstanceCount();
	const bool bCountChanged = (Used != Shown || Used != Have);
	bool bTransformChanged = bCountChanged || LastNow.Num() != Used;
	bool bMoving = false;
	for (int32 Idx = 0; Idx < Used; ++Idx)
	{
		if (!Now[Idx].Equals(Before[Idx], 0.01)) { bMoving = true; bTransformChanged = true; }
		if (!bTransformChanged && !Now[Idx].Equals(LastNow[Idx], 0.01)) bTransformChanged = true;
	}
	bool bDataChanged = bCountChanged || LastData.Num() != Data.Num();
	if (!bDataChanged)
	{
		for (int32 Idx = 0; Idx < Data.Num(); ++Idx)
		{
			if (FMath::Abs(Data[Idx] - LastData[Idx]) > 0.0005f) { bDataChanged = true; break; }
		}
	}
	if (bTimed && bCast)
	{
		// The material moves the points, which the engine doesn't see. Saying that the tower moved, even to where it already is, redraws its shadow.
		bStale |= bTransformChanged || bDataChanged;
		if (bStale && Clock.Due(Index)) { bStale = false; bTransformChanged = true; }
	}
	if (!bTransformChanged && !bDataChanged && !bHadMotion) return;

	if (bMoving && !bHasPrev)
	{
		bHasPrev = true;
		Comp->SetHasPerInstancePrevTransforms(true);
		Comp->MarkRenderStateDirty();
	}

	if (Used > Have)
	{
		TArray<FTransform> Grow;
		Grow.Append(Now.GetData() + Have, Used - Have);
		Comp->AddInstances(Grow, false, false, false);
	}
	else if (Used < Have)
	{
		TArray<int32> Trim;
		Trim.Reserve(Have - Used);
		for (int32 Idx = Have - 1; Idx >= Used; --Idx) Trim.Add(Idx);
		Comp->RemoveInstances(Trim, true);
	}

	if (bDataChanged && Comp->NumCustomDataFloats > 0) Comp->SetCustomData(0, Used - 1, Data, false);
	if (bTransformChanged)
	{
		// Identity-rooted component: local == world, and bMarkRenderStateDirty=false updates GPU Scene incrementally without proxy teardown.
		if (bHasPrev) Comp->BatchUpdateInstancesTransforms(0, Now, Before, false, false, true);
		else Comp->BatchUpdateInstancesTransforms(0, MakeArrayView(Now), false, false, true);
		++FSpeedLab::CurPoolsChanged;
		LastNow = Now;
	}
	else if (bHasPrev && bHadMotion)
	{
		// Settle previous transforms once after moving instances come to rest.
		Comp->BatchUpdateInstancesTransforms(0, Now, Now, false, false, true);
		++FSpeedLab::CurPoolsChanged;
	}
	bHadMotion = bMoving;
	Shown = Used;
	if (bDataChanged) LastData = Data;
}

UInstancedStaticMeshComponent* FMergedArt::EnsurePool(FName Model, FShown& InShown, FPool& InPool)
{
	if (UInstancedStaticMeshComponent* Existing = InPool.Mesh.Get()) return Existing;
	if (InPool.bTried || !Owner || !Owner->GetRootComponent()) return nullptr;
	InPool.bTried = true;
	UStaticMesh* StaticMesh = LoadMergedMesh(InPool.MeshPath);
	if (!StaticMesh) { UE_LOG(LogTemp, Warning, TEXT("Merged towers: no mesh %s"), *InPool.MeshPath); return nullptr; }

	UInstancedStaticMeshComponent* Comp = NewObject<UPooledMeshComponent>(Owner, NAME_None, RF_Transient);
	Comp->bDisableCollision = true;
	Comp->bReceivesDecals = false;
	Comp->SetMobility(EComponentMobility::Movable);
	Comp->SetStaticMesh(StaticMesh);
	Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Comp->SetGenerateOverlapEvents(false);
	Comp->SetCanEverAffectNavigation(false);
	Comp->SetCastShadow(InPool.bShadow);
	Comp->SetCastFarShadow(false);
	if (InPool.bShadeOnly) { Comp->SetRenderInMainPass(false); Comp->SetRenderInDepthPass(false); }
	Comp->bCastContactShadow = false;
	Comp->bAffectDistanceFieldLighting = false;
	Comp->bAffectDynamicIndirectLighting = false;
	if (InPool.bHasPrev) Comp->SetHasPerInstancePrevTransforms(true);
	Comp->NumCustomDataFloats = 6;
	// The graphics card moves the points far away from where the mesh thinks they are.
	Comp->SetWorldPositionOffsetDisableDistance(0);
	Comp->BoundsScale = 3.f;
	Comp->SetUsingAbsoluteLocation(true);
	Comp->SetUsingAbsoluteRotation(true);
	Comp->SetUsingAbsoluteScale(true);
	Comp->SetupAttachment(Owner->GetRootComponent());
	Comp->SetWorldTransform(FTransform::Identity);
	Comp->RegisterComponent();
	Comp->PrecachePSOs();
	Comp->SetVisibility(false);
	InPool.Mesh = Comp;

	// Apply any active Glow() material overrides to this lazily-created LOD pool too.
	for (const TPair<FString, float>& Entry : InShown.GlowValues) Light(Model, Comp, Entry.Key, Entry.Value);
	return Comp;
}

void FMergedArt::Light(FName Model, UInstancedStaticMeshComponent* Comp, const FString& Key, float Value)
{
	const FModel* M = Find(Model);
	for (int32 MatIdx = 0; MatIdx < Comp->GetNumMaterials(); ++MatIdx)
	{
		const UMaterialInterface* Now = Comp->GetMaterial(MatIdx);
		if (!Now) continue;
		// The component that wears it keeps it alive, and gives back the same one the next time.
		if (Now->GetName().Contains(Key))
		{
			if (UMaterialInstanceDynamic* Dyn = Comp->CreateDynamicMaterialInstance(MatIdx)) Dyn->SetScalarParameterValue("Glow", Value);
		}
		else if (M && Now->GetName().Contains(TEXT("MI_One_")))
		{
			for (const auto& Paint : M->Paints)
				if (Paint.Key.Contains(Key))
					if (UMaterialInstanceDynamic* Dyn = Comp->CreateDynamicMaterialInstance(MatIdx))
						Dyn->SetVectorParameterValue(FName(FString::Printf(TEXT("Paint%d"), FMath::RoundToInt(Paint.Value.X))), FLinearColor(Paint.Value.Y, Paint.Value.Z, Value, Paint.Value.W));
		}
	}
}

void FMergedArt::Need(FName Model)
{
	const FModel* M = Find(Model);
	if (!M || !Owner || Shown.Contains(Model)) return;
	FShown& S = Shown.Add(Model);
	S.Pools.Reserve(M->Parts.Num());
	S.Shades.Reserve(M->Parts.Num());
	for (const FModel::FPart& Part : M->Parts)
	{
		FPool& Pool = S.Pools.AddDefaulted_GetRef();
		Pool.MeshPath = Part.Mesh;
		Pool.bShadow = M->bShadow;
		Pool.bFinest = Part.Lod == 0 && M->Lods > 1;
		FPool& Shade = S.Shades.AddDefaulted_GetRef();
		Shade.MeshPath = Part.Mesh;
		Shade.bShadeOnly = true;
	}
	const FIntPoint Drawn = M->Drawn();
	for (int32 Idx = Drawn.X; Idx < Drawn.Y; ++Idx) EnsurePool(Model, S, S.Pools[Idx]);
}

void FMergedArt::Begin(const FVector* InEye)
{
	if (InEye) Eye = *InEye;
	else if (const APlayerCameraManager* Cam = Owner ? UGameplayStatics::GetPlayerCameraManager(Owner, 0) : nullptr) Eye = Cam->GetCameraLocation();
	for (TPair<FName, FShown>& S : Shown) { for (FPool& P : S.Value.Pools) P.Begin(); for (FPool& P : S.Value.Shades) P.Begin(); }
}

void FMergedArt::End()
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_MergedArt_End);
	int32 Index = 0;
	for (TPair<FName, FShown>& S : Shown) { ++Index; for (FPool& P : S.Value.Pools) P.End(Index); for (FPool& P : S.Value.Shades) P.End(Index); }
}

void FMergedArt::Put(FName Model, const FTransform& At, const FMergedPlay& Play, FMergedMemo* Memo, float Aim, float Flash, float Fade)
{
	const FModel* M = Find(Model);
	if (!M || Fade <= 0.f) return;
	Need(Model);
	const float F = Frame(*M, Play.Clip, Play.Time), From = Play.Blend < 1.f ? Frame(*M, Play.Was, Play.WasTime) : F;
	const bool bKnown = Memo && Memo->Seen + 1 >= GFrameCounter;
	const FTransform Was = bKnown ? Memo->At : At;
	const float CustomData[6] = { F, bKnown ? Memo->Frame : F, From, Play.Blend, Flash, Fade };
	const double Dist = FVector::Dist(Eye, At.GetLocation());
	const int32 Last = Memo ? Memo->LastLod : -1;
	const int32 Lod = M->IsOne() ? PickOneLod(Dist, Last, M->From) : PickMergedLod(Dist / FMath::Max(double(FSpeedSwitches::MergedNear), 0.1), Last, M->Lods - 1);
	if (Memo) Memo->LastLod = Lod;
	FTransform Turned = FTransform::Identity;
	if (FTransform Middle; Aim != 0.f && !M->Aim.IsNone() && Spot(Model, M->Aim, Play.Clip, Play.Time, Middle))
	{
		const FQuat Turn(FRotator(0, Aim, 0));
		Turned = FTransform(Turn, Middle.GetLocation() - Turn.RotateVector(Middle.GetLocation()));
	}
	FShown& S = Shown[Model];
	const FIntPoint Drawn = M->Drawn();
	for (int32 i = Drawn.X; i < Drawn.Y; ++i)
	{
		const FModel::FPart& Part = M->Parts[i];
		const bool bShade = FTowerShadows::bLightMerged && M->bShadow && Lod == 0 && Part.Lod == 1;
		if (Part.Lod != Lod && !bShade) continue;
		FPool& Pool = bShade ? S.Shades[i] : S.Pools[i];
		if (!EnsurePool(Model, S, Pool)) continue;
		Pool.Now.Add(Part.bAim ? (Turned * At) : At);
		Pool.Before.Add(bShade ? Pool.Now.Last() : Part.bAim ? (Turned * Was) : Was);
		Pool.Data.Append(CustomData, 6);
	}
	if (Memo) { Memo->At = At; Memo->Frame = F; Memo->Seen = GFrameCounter; }
}

void FMergedArt::Glow(FName Model, const TCHAR* Material, float Value)
{
	FShown* S = Shown.Find(Model);
	if (!S) return;
	const FString Key(Material);
	const float* PrevVal = S->GlowValues.Find(Key);
	if (PrevVal && FMath::IsNearlyEqual(*PrevVal, Value, 0.001f)) return;
	S->GlowValues.Add(Key, Value);

	for (const FPool& P : S->Pools)
		if (UInstancedStaticMeshComponent* Comp = P.Mesh.Get()) Light(Model, Comp, Key, Value);
}

UStaticMeshComponent* FMergedArt::MakeSolid(FName Model, const FTransform& At) const
{
	const FModel* M = Find(Model);
	if (!M || !M->bSolid || !Owner) return nullptr;
	UStaticMesh* Mesh = LoadMergedMesh(FString::Printf(TEXT("/Game/Art/Merged/%s_Solid.%s_Solid"), *Model.ToString(), *Model.ToString()));
	if (!Mesh) return nullptr;
	static TWeakObjectPtr<UPhysicalMaterial> CachedWood;
	if (!CachedWood.IsValid()) CachedWood = Cast<UPhysicalMaterial>(FSoftObjectPath(TEXT("/Game/Art/Materials/PM_Wood.PM_Wood")).TryLoad());
	// Like the shapes in ATowerActor::LoadPieces: only the car feels it.
	UStaticMeshComponent* S = NewObject<UStaticMeshComponent>(Owner);
	S->SetStaticMesh(Mesh);
	S->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	S->SetCollisionObjectType(ECC_WorldDynamic);
	S->SetCollisionResponseToAllChannels(ECR_Ignore);
	S->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	S->SetGenerateOverlapEvents(false);
	S->SetCanEverAffectNavigation(false);
	S->SetCastShadow(false);
	S->SetPhysMaterialOverride(CachedWood.Get());
	S->SetUsingAbsoluteLocation(true); S->SetUsingAbsoluteRotation(true); S->SetUsingAbsoluteScale(true);
	S->SetupAttachment(Owner->GetRootComponent());
	S->SetWorldTransform(FTransform(At.GetRotation(), At.GetLocation()));
	S->SetVisibility(false);
	S->SetHiddenInGame(true);
	S->RegisterComponent();
	return S;
}
