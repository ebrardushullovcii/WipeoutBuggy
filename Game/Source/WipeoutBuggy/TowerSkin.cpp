#include "TowerSkin.h"
#include "PhoneCpu.h"
#include "TowerFade.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/Actor.h"
#include "HAL/IConsoleManager.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "RHITypes.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UObject/Package.h"

namespace
{
	/** The picture: three points per part side by side, two lines per tower, now and one frame before. */
	constexpr int32 SkinWide = FTowerSkin::MaxParts * 3, SkinTall = 256;

	const TMap<FName, TArray<FTowerSkin::FLook>>& SkinLooks()
	{
		static TMap<FName, TArray<FTowerSkin::FLook>> Out;
		static bool bRead = false;
		if (bRead) return Out;
		bRead = true;
		FString Text;
		TSharedPtr<FJsonObject> Root;
		if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/tower_skins.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root)
		{
			UE_LOG(LogTemp, Display, TEXT("Tower skins: no tower_skins.json, so towers are drawn part by part. Run Tools/build_tower_skins.py"));
			return Out;
		}
		for (const auto& Tower : Root->Values)
			for (const TSharedPtr<FJsonValue>& Item : Tower.Value->AsArray())
			{
				const TSharedPtr<FJsonObject>& Obj = Item->AsObject();
				FTowerSkin::FLook& Look = Out.FindOrAdd(FName(*Tower.Key)).AddDefaulted_GetRef();
				Look.MeshPath = Obj->GetStringField(TEXT("mesh"));
				for (const TSharedPtr<FJsonValue>& Part : Obj->GetArrayField(TEXT("parts")))
				{
					const int32 Idx = FMath::RoundToInt(Part->AsNumber());
					if (Idx < 0 || Idx >= FTowerSkin::MaxParts) continue;
					Look.Has[Idx >> 6] |= 1ULL << (Idx & 63);
					Look.Num = FMath::Max(Look.Num, Idx + 1);
				}
			}
		return Out;
	}
}

const FTowerSkin::FLook* FTowerSkin::Best(FName Tower, const uint64 (&Seen)[2])
{
	const TArray<FLook>* All = bEnabled ? SkinLooks().Find(Tower) : nullptr;
	if (!All) return nullptr;
	const FLook* Out = nullptr;
	const int32 Shown = FMath::CountBits64(Seen[0]) + FMath::CountBits64(Seen[1]);
	int32 Most = Shown * Least / 100;
	for (const FLook& Look : *All)
	{
		const int32 Both = FMath::CountBits64(Look.Has[0] & Seen[0]) + FMath::CountBits64(Look.Has[1] & Seen[1]);
		const int32 Extra = FMath::CountBits64(Look.Has[0] & ~Seen[0]) + FMath::CountBits64(Look.Has[1] & ~Seen[1]);
		if (Both - Extra / 3 > Most) { Most = Both - Extra / 3; Out = &Look; }
	}
	return Out;
}

TArray<FString> FTowerSkin::MeshesOf(FName Tower)
{
	TArray<FString> Out;
	for (const auto& Kind : SkinLooks()) if (Tower.IsNone() || Kind.Key == Tower) for (const FLook& Look : Kind.Value) Out.Add(Look.MeshPath);
	return Out;
}

FTowerSkin::FPlace FTowerSkin::From(const FTransform& T)
{
	const FMatrix M = T.ToMatrixWithScale();
	FPlace P;
	P.X = FVector3f(float(M.M[0][0]), float(M.M[1][0]), float(M.M[2][0]));
	P.Y = FVector3f(float(M.M[0][1]), float(M.M[1][1]), float(M.M[2][1]));
	P.Z = FVector3f(float(M.M[0][2]), float(M.M[1][2]), float(M.M[2][2]));
	P.At = T.GetTranslation();
	return P;
}

void FTowerSkin::Clear()
{
	Rows.Reset();
	for (FShown& S : Meshes) if (UInstancedStaticMeshComponent* Comp = S.Mesh.Get()) if (Comp->GetInstanceCount() > 0) Comp->ClearInstances();
}

UTexture2D* FTowerSkin::Picture()
{
	if (Poses.IsValid()) return Poses.Get();
	UTexture2D* Tex = UTexture2D::CreateTransient(SkinWide, SkinTall, PF_A32B32G32R32F, TEXT("TowerPoses"));
	if (!Tex) return nullptr;
	Tex->SRGB = false;
	Tex->Filter = TF_Nearest;
	Tex->CompressionSettings = TC_HDR_F32;
	Tex->NeverStream = true;
	Tex->UpdateResource();
	Poses.Reset(Tex);
	return Tex;
}

UMaterialInterface* FTowerSkin::Wired(UMaterialInterface* Paint, bool bThin)
{
	if (!Paint) return nullptr;
	auto& Known = bThin ? ThinPaints : Paints;
	if (const TStrongObjectPtr<UMaterialInstanceDynamic>* Found = Known.Find(Paint)) return Found->Get();
	UMaterialInstanceDynamic* Dyn = bThin ? FTowerFade::Thin(Paint) : UMaterialInstanceDynamic::Create(Paint, GetTransientPackage());
	if (!Dyn) return nullptr;
	Dyn->SetTextureParameterValue(TEXT("Poses"), Picture());
	Known.Add(Paint, TStrongObjectPtr<UMaterialInstanceDynamic>(Dyn));
	return Dyn;
}

int32 FTowerSkin::PickLod(double DistCm, int32 Now, double Scale)
{
	static constexpr double From[] = { 2500, 6500, 12000, 20000 };
	int32 Lod = 0;
	while (Lod < FMath::Min(Lightest, int32(UE_ARRAY_COUNT(From))) && DistCm > From[Lod] * FMath::Max(Scale, 0.1) * (Lod < Now ? 0.96 : 1.04)) ++Lod;
	return Lod;
}

int32 FTowerSkin::FindShown(const FLook* Look, int32 Lod, bool bShade, bool bThin)
{
	for (int32 Idx = 0; Idx < Meshes.Num(); ++Idx) if (Meshes[Idx].Look == Look && Meshes[Idx].Lod == Lod && Meshes[Idx].bShade == bShade && Meshes[Idx].bThin == bThin && Meshes[Idx].Mesh.IsValid()) return Idx;
	AActor* On = Owner.Get();
	UStaticMesh* Model = Cast<UStaticMesh>(FSoftObjectPath(Look->MeshPath).TryLoad());
	if (!On || !On->GetRootComponent() || !Model || !On->GetWorld() || On->GetWorld()->bIsTearingDown) return INDEX_NONE;
	// Without its see-through paint the tower stays solid.
	if (bThin) for (int32 Idx = 0; Idx < Model->GetStaticMaterials().Num(); ++Idx) if (!Wired(Model->GetMaterial(Idx), true)) return INDEX_NONE;
	UInstancedStaticMeshComponent* Comp = NewObject<UInstancedStaticMeshComponent>(On);
	Comp->bDisableCollision = true;
	Comp->SetMobility(EComponentMobility::Movable);
	Comp->SetStaticMesh(Model);
	for (int32 Idx = 0; Idx < Comp->GetNumMaterials(); ++Idx) Comp->SetMaterial(Idx, Wired(Model->GetMaterial(Idx), bThin));
	Comp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Comp->SetGenerateOverlapEvents(false);
	Comp->SetCanEverAffectNavigation(false);
	Comp->SetCastFarShadow(false);
	if (bShade) { Comp->SetRenderInMainPass(false); Comp->SetRenderInDepthPass(false); }
	else Comp->SetCastShadow(Lod >= ShadeVersion);
	Comp->bCastContactShadow = false;
	Comp->bReceivesDecals = false;
	Comp->bAffectDistanceFieldLighting = false;
	Comp->bAffectDynamicIndirectLighting = false;
	Comp->ShadowCacheInvalidationBehavior = ShadowStep >= 0 ? EShadowCacheInvalidationBehavior::Rigid : EShadowCacheInvalidationBehavior::Always;
	Comp->NumCustomDataFloats = bThin ? 2 : 1; // its row in the picture, and how much of it is seen
	// Without the picture all parts would lie in one heap, so it may never switch itself off.
	Comp->SetWorldPositionOffsetDisableDistance(0);
	Comp->ForcedLodModel = FMath::Clamp(Lod, 0, Model->GetNumLODs() - 1) + 1;
	Comp->SetUsingAbsoluteLocation(true);
	Comp->SetUsingAbsoluteRotation(true);
	Comp->SetUsingAbsoluteScale(true);
	Comp->SetupAttachment(On->GetRootComponent());
	Comp->SetWorldTransform(FTransform::Identity);
	Comp->SetVisibility(false);
	Comp->RegisterComponent();
	Comp->PrecachePSOs();
	return Meshes.Add({ Look, Lod, bShade, bThin, Comp });
}

bool FTowerSkin::Ready(const FLook* Look, int32 Lod)
{
	// All its versions wear the same materials, so when the graphics card is ready for one, it is for all.
	const int32 Idx = Look ? FindShown(Look, Lod) : INDEX_NONE;
	return Idx != INDEX_NONE && !Meshes[Idx].Mesh->IsPSOPrecaching();
}

void FTowerSkin::TakeOut(FRow& Row)
{
	TakeFrom(Row.Comp, Row.Id);
	TakeFrom(Row.ShadeComp, Row.ShadeId);
}

void FTowerSkin::TakeFrom(int32 In, FPrimitiveInstanceId& Id)
{
	UInstancedStaticMeshComponent* Comp = Meshes.IsValidIndex(In) ? Meshes[In].Mesh.Get() : nullptr;
	if (Comp && Comp->IsValidId(Id)) Comp->RemoveInstanceById(Id);
	if (Comp && Comp->GetInstanceCount() == 0) Comp->SetVisibility(false);
	Id = FPrimitiveInstanceId();
}

void FTowerSkin::Place(FRow& Row, int32 Index)
{
	int32 Want = Row.Seen < 1.f ? FindShown(Row.Look, Row.Lod, false, true) : INDEX_NONE;
	const bool bThin = Want != INDEX_NONE;
	if (!bThin) Want = FindShown(Row.Look, Row.Lod);
	PlaceIn(Want, Row.Comp, Row.Id, Row.Anchor, Index);
	if (bThin) Meshes[Want].Mesh->SetCustomDataValueById(Row.Id, 1, Row.Seen);
	PlaceIn(Row.Lod < ShadeVersion ? FindShown(Row.Look, ShadeVersion, true) : INDEX_NONE, Row.ShadeComp, Row.ShadeId, Row.Anchor, Index);
}

void FTowerSkin::PlaceIn(int32 Want, int32& In, FPrimitiveInstanceId& Id, const FVector& Anchor, int32 Index)
{
	if (In != INDEX_NONE && In != Want) TakeFrom(In, Id);
	In = Want;
	if (Want == INDEX_NONE) return;
	UInstancedStaticMeshComponent* Comp = Meshes[Want].Mesh.Get();
	if (Comp->IsValidId(Id)) { Comp->UpdateInstanceTransformById(Id, FTransform(Anchor), false, true); return; }
	if (!Comp->IsVisible()) Comp->SetVisibility(true);
	Id = Comp->AddInstanceById(FTransform(Anchor), false);
	Comp->SetCustomDataValueById(Id, 0, float(Index));
}

int32 FTowerSkin::Open(const FLook* Look, int32 Lod, const FVector& Where)
{
	if (!Ready(Look, Lod)) return INDEX_NONE;
	int32 Index = Rows.IndexOfByPredicate([](const FRow& R) { return !R.Look; });
	if (Index == INDEX_NONE)
	{
		if (Rows.Num() * 2 >= SkinTall) return INDEX_NONE;
		Index = Rows.AddDefaulted();
	}
	FRow& Row = Rows[Index];
	Row = FRow();
	Row.Look = Look;
	Row.Lod = Lod;
	Row.Anchor = Where;
	Row.Now.SetNum(Look->Num);
	Row.Before.SetNum(Look->Num);
	Row.bSend = true;
	Place(Row, Index);
	if (Row.Comp == INDEX_NONE) { Row = FRow(); return INDEX_NONE; }
	return Index;
}

void FTowerSkin::Close(int32& Index)
{
	if (Rows.IsValidIndex(Index) && Rows[Index].Look)
	{
		FRow& Row = Rows[Index];
		TakeOut(Row);
		Row = FRow();
	}
	Index = INDEX_NONE;
}

void FTowerSkin::SetLod(int32 Index, int32 Lod)
{
	if (!Rows.IsValidIndex(Index) || !Rows[Index].Look || Rows[Index].Lod == Lod) return;
	Rows[Index].Lod = Lod;
	Place(Rows[Index], Index);
}

bool FTowerSkin::SetSeen(int32 Index, float Seen)
{
	if (!Rows.IsValidIndex(Index) || !Rows[Index].Look || Rows[Index].Seen == Seen) return true;
	FRow& Row = Rows[Index];
	const bool bThin = Seen < 1.f;
	if (bThin == (Row.Seen < 1.f))
	{
		Row.Seen = Seen;
		if (UInstancedStaticMeshComponent* Comp = Meshes.IsValidIndex(Row.Comp) && Meshes[Row.Comp].bThin ? Meshes[Row.Comp].Mesh.Get() : nullptr) if (Comp->IsValidId(Row.Id)) Comp->SetCustomDataValueById(Row.Id, 1, Seen);
		return true;
	}
	if (bThin)
	{
		const int32 Twin = FindShown(Row.Look, Row.Lod, false, true);
		if (Twin == INDEX_NONE || Meshes[Twin].Mesh->IsPSOPrecaching()) return false;
	}
	Row.Seen = Seen;
	Place(Row, Index);
	return true;
}

void FTowerSkin::Touch(FRow& Row)
{
	if (Row.Touched == GFrameCounter) return;
	Row.Touched = GFrameCounter;
	Row.bSend = true;
	Row.Before = Row.Now;
}

int32 FTowerSkin::Show(int32 Index, int32 Part, const FTransform& At)
{
	if (!Rows.IsValidIndex(Index) || !Rows[Index].Look || !Rows[Index].Look->Contains(Part)) return INDEX_NONE;
	FRow& Row = Rows[Index];
	Touch(Row);
	Row.Before[Part] = Row.Now[Part] = From(At);
	Row.bOther = true;
	return SkinBase + Index * MaxParts + Part;
}

void FTowerSkin::Update(int32 Handle, const FTransform& At, bool bEmitVelocity)
{
	const int32 Index = (Handle - SkinBase) / MaxParts, Part = (Handle - SkinBase) % MaxParts;
	if (!Rows.IsValidIndex(Index) || !Rows[Index].Now.IsValidIndex(Part)) return;
	FRow& Row = Rows[Index];
	const FPlace NewPlace = From(At);
	const FPlace& OldPlace = Row.Now[Part];
	const bool bPhoneInst = FPhoneCpu::Instances();
	const double PosEps = bPhoneInst ? 0.1 : 0.02;
	const float AxisEps = bPhoneInst ? 0.0015f : 0.0005f;
	if (OldPlace.At.Equals(NewPlace.At, PosEps)
		&& OldPlace.X.Equals(NewPlace.X, AxisEps)
		&& OldPlace.Y.Equals(NewPlace.Y, AxisEps)
		&& OldPlace.Z.Equals(NewPlace.Z, AxisEps))
	{
		return;
	}
	Touch(Row);
	Row.Now[Part] = NewPlace;
	if (bEmitVelocity && !FPhoneCpu::SkipPrevTransforms()) Row.bSettle = true;
	else Row.Before[Part] = Row.Now[Part];
}

void FTowerSkin::Hide(int32 Handle)
{
	const int32 Index = (Handle - SkinBase) / MaxParts, Part = (Handle - SkinBase) % MaxParts;
	if (!Rows.IsValidIndex(Index) || !Rows[Index].Now.IsValidIndex(Part)) return;
	FRow& Row = Rows[Index];
	Touch(Row);
	Row.Before[Part] = Row.Now[Part] = FPlace();
	Row.bOther = true;
}

void FTowerSkin::RefreshShadows()
{
	for (FRow& Row : Rows) if (Row.Look) Row.bStale = Row.bOther = true;
}

bool FTowerSkin::MovedSince(const FRow& Row, bool bFar)
{
	if (Row.Shade.Num() != Row.Now.Num()) return true;
	if (bFar)
	{
		// Turning and swinging don't count, only a tower that walks off and parts that grow or shrink.
		const auto Size = [](const FPlace& P) { return P.X.SizeSquared() + P.Y.SizeSquared() + P.Z.SizeSquared(); };
		bool bFirst = true;
		for (int32 Idx = 0; Idx < Row.Now.Num(); ++Idx)
		{
			const FPlace& A = Row.Now[Idx]; const FPlace& B = Row.Shade[Idx];
			const float Is = Size(A), Was = Size(B);
			if (FMath::Abs(Is - Was) > .1f * FMath::Max(Is, Was)) return true;
			if (bFirst && Is > 0 && FVector::DistSquared(A.At, B.At) > FMath::Square(FarStep)) return true;
			bFirst &= Is <= 0;
		}
		return false;
	}
	// Turning moves what is 2 m from a part's middle by that much.
	const float Turn = FMath::Square(ShadowStep / 200.f);
	const double Step = FMath::Square(double(ShadowStep));
	for (int32 Idx = 0; Idx < Row.Now.Num(); ++Idx)
	{
		const FPlace& A = Row.Now[Idx]; const FPlace& B = Row.Shade[Idx];
		if (FVector::DistSquared(A.At, B.At) > Step || FVector3f::DistSquared(A.X, B.X) > Turn || FVector3f::DistSquared(A.Y, B.Y) > Turn || FVector3f::DistSquared(A.Z, B.Z) > Turn) return true;
	}
	return false;
}

void FTowerSkin::SetShadowStep(float Cm)
{
	ShadowStep = Cm;
	for (FShown& S : Meshes)
		if (UInstancedStaticMeshComponent* Comp = S.Mesh.Get())
		{
			Comp->ShadowCacheInvalidationBehavior = Cm >= 0 ? EShadowCacheInvalidationBehavior::Rigid : EShadowCacheInvalidationBehavior::Always;
			Comp->MarkRenderStateDirty();
		}
}

void FTowerSkin::EndFrame()
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_TowerSkin_EndFrame);
	if (const int32 Want = FMath::Clamp(FTowerShadows::Version, 0, 4); ShadeVersion != Want)
	{
		ShadeVersion = Want;
		for (FShown& S : Meshes) if (UInstancedStaticMeshComponent* Comp = S.bShade ? nullptr : S.Mesh.Get()) Comp->SetCastShadow(S.Lod >= Want);
		for (int32 Index = 0; Index < Rows.Num(); ++Index) if (Rows[Index].Look) Place(Rows[Index], Index);
	}
	const bool bSkipVsm = FPhoneCpu::SkipVsmWork();
	const bool bSkipPrev = FPhoneCpu::SkipPrevTransforms();
	int32 Num = 0;
	for (int32 Index = 0; Index < Rows.Num(); ++Index)
	{
		FRow& Row = Rows[Index];
		if (!Row.Look) continue;
		if (!bSkipVsm && ShadowStep >= 0 && (Row.bSend || Row.bStale))
		{
			Row.bStale = Row.bOther || MovedSince(Row, Row.Lod >= StillFrom);
			if (Row.bStale)
			{
				// The engine doesn't see what the material moves. Saying that the tower moved, even to where it already is, redraws its shadow.
				Row.bStale = Row.bOther = false;
				Row.Shade = Row.Now;
				const bool bShade = Row.ShadeComp != INDEX_NONE;
				const int32 In = bShade ? Row.ShadeComp : Row.Comp;
				const FPrimitiveInstanceId Id = bShade ? Row.ShadeId : Row.Id;
				if (Meshes.IsValidIndex(In)) if (UInstancedStaticMeshComponent* Comp = Meshes[In].Mesh.Get()) if (Comp->IsValidId(Id)) Comp->UpdateInstanceTransformById(Id, FTransform(Row.Anchor), false, true);
			}
		}
		// It moved in the last frame and stands still in this one.
		if (Row.bSettle && Row.Touched != GFrameCounter) { Row.Before = Row.Now; Row.bSettle = false; if (!bSkipPrev) Row.bSend = true; }
		Num += Row.bSend;
	}
	UTexture2D* Tex = Num > 0 ? Picture() : nullptr;
	if (!Tex || !Tex->GetResource()) return;

	struct FDirtyRun { int32 First, Last, Wide; };
	TArray<FDirtyRun, TInlineAllocator<8>> Runs;
	for (int32 Index = 0; Index < Rows.Num(); ++Index)
	{
		FRow& Row = Rows[Index];
		if (!Row.Look || !Row.bSend) continue;
		Row.bSend = false;
		// Sublet walks. The mesh follows in steps, and in between the picture does it.
		for (const FPlace& P : Row.Now)
			if (!P.X.IsZero() || !P.Y.IsZero())
			{
				if (FVector::DistSquared(P.At, Row.Anchor) > FMath::Square(4000.0)) { Row.Anchor = P.At; Place(Row, Index); }
				break;
			}
		if (Lines.Num() < (Index + 1) * 2 * SkinWide) Lines.SetNumZeroed((Index + 1) * 2 * SkinWide);
		FVector4f* NowLine = &Lines[(Index * 2) * SkinWide];
		FVector4f* To = NowLine;
		for (const FPlace& P : Row.Now)
		{
			const FVector3f At = (P.X.IsZero() && P.Y.IsZero()) ? FVector3f::ZeroVector : FVector3f(P.At - Row.Anchor);
			*To++ = FVector4f(P.X, At.X); *To++ = FVector4f(P.Y, At.Y); *To++ = FVector4f(P.Z, At.Z);
		}
		const int32 RowWide = Row.Look->Num * 3;
		if (bSkipPrev)
		{
			FMemory::Memcpy(&Lines[(Index * 2 + 1) * SkinWide], NowLine, sizeof(FVector4f) * RowWide);
		}
		else
		{
			FVector4f* PrevTo = &Lines[(Index * 2 + 1) * SkinWide];
			for (const FPlace& P : Row.Before)
			{
				const FVector3f At = (P.X.IsZero() && P.Y.IsZero()) ? FVector3f::ZeroVector : FVector3f(P.At - Row.Anchor);
				*PrevTo++ = FVector4f(P.X, At.X); *PrevTo++ = FVector4f(P.Y, At.Y); *PrevTo++ = FVector4f(P.Z, At.Z);
			}
		}
		// Coalesce adjacent (or 1-row-gap) dirty towers into compact runs instead of uploading untouched towers in between.
		if (!Runs.IsEmpty() && Index <= Runs.Last().Last + 2)
		{
			Runs.Last().Last = Index;
			Runs.Last().Wide = FMath::Max(Runs.Last().Wide, RowWide);
		}
		else
		{
			Runs.Add({ Index, Index, RowWide });
		}
	}
	for (const FDirtyRun& Run : Runs)
	{
		const int32 Tall = (Run.Last - Run.First + 1) * 2;
		FVector4f* Data = static_cast<FVector4f*>(FMemory::Malloc(sizeof(FVector4f) * Run.Wide * Tall));
		for (int32 Line = 0; Line < Tall; ++Line) FMemory::Memcpy(Data + Line * Run.Wide, &Lines[(Run.First * 2 + Line) * SkinWide], sizeof(FVector4f) * Run.Wide);
		Tex->UpdateTextureRegions(0, 1, new FUpdateTextureRegion2D(0, Run.First * 2, 0, 0, Run.Wide, Tall), Run.Wide * sizeof(FVector4f), sizeof(FVector4f), reinterpret_cast<uint8*>(Data),
			[](uint8* Bytes, const FUpdateTextureRegion2D* Area) { FMemory::Free(Bytes); delete Area; });
	}
}
