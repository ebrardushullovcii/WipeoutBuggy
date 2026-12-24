#include "MergedArt.h"
#include "SpeedSwitches.h"
#include "Camera/PlayerCameraManager.h"
#include "PhysicalMaterials/PhysicalMaterial.h"

namespace
{
	constexpr float Fps = 30.f;
	/** Where the lighter versions take over, in cm. The towers are 30 m tall, so this is further away than for the car. */
	constexpr double Nearer[2] = { 5000., 11500. };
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
				for (int32 i = 0; i + 6 < N.Num(); i += 7)
				{
					const auto V = [&](int32 k) { return N[i + k]->AsNumber(); };
					Track.Emplace(FQuat(V(3), V(4), V(5), V(6)).GetNormalized(), FVector(V(0), V(1), V(2)));
				}
			}
	}
	return Out;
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

void FMergedArt::Need(FName Model)
{
	const FModel* M = Find(Model);
	if (!M || !Owner || Shown.Contains(Model)) return;
	FShown& S = Shown.Add(Model);
	for (const FModel::FPart& Part : M->Parts)
	{
		FInstancePool& Pool = S.Pools.AddDefaulted_GetRef();
		UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(Part.Mesh).TryLoad());
		if (!Mesh) { UE_LOG(LogTemp, Warning, TEXT("Merged towers: no mesh %s"), *Part.Mesh); continue; }
		Pool.Mesh = FInstancePool::Make(Owner, Mesh, 6, M->bShadow);
		// The graphics card moves the points far away from where the mesh thinks they are.
		Pool.Mesh->SetWorldPositionOffsetDisableDistance(0);
		Pool.Mesh->BoundsScale = 3.f;
	}
}

void FMergedArt::Begin()
{
	if (const APlayerCameraManager* Cam = Owner ? UGameplayStatics::GetPlayerCameraManager(Owner, 0) : nullptr) Eye = Cam->GetCameraLocation();
	for (TPair<FName, FShown>& S : Shown) for (FInstancePool& P : S.Value.Pools) P.Begin();
}

void FMergedArt::End() { for (TPair<FName, FShown>& S : Shown) for (FInstancePool& P : S.Value.Pools) P.End(); }

void FMergedArt::Put(FName Model, const FTransform& At, const FMergedPlay& Play, FMergedMemo* Memo, float Aim, float Flash, float Fade)
{
	const FModel* M = Find(Model);
	if (!M || Fade <= 0.f) return;
	Need(Model);
	const float F = Frame(*M, Play.Clip, Play.Time), From = Play.Blend < 1.f ? Frame(*M, Play.Was, Play.WasTime) : F;
	const bool bKnown = Memo && Memo->Seen + 1 >= GFrameCounter;
	const FTransform Was = bKnown ? Memo->At : At;
	const float Data[] = { F, bKnown ? Memo->Frame : F, From, Play.Blend, Flash, Fade };
	const double Far = FVector::Dist(Eye, At.GetLocation());
	const double ScaleNear = FMath::Max(double(FSpeedSwitches::MergedNear), 0.1);
	const int32 Lod = FMath::Min(Far > Nearer[1] * ScaleNear ? 2 : Far > Nearer[0] * ScaleNear ? 1 : 0, M->Lods - 1);
	FTransform Turned = FTransform::Identity;
	if (FTransform Middle; Aim != 0.f && !M->Aim.IsNone() && Spot(Model, M->Aim, Play.Clip, Play.Time, Middle))
	{
		const FQuat Turn(FRotator(0, Aim, 0));
		Turned = FTransform(Turn, Middle.GetLocation() - Turn.RotateVector(Middle.GetLocation()));
	}
	FShown& S = Shown[Model];
	for (int32 i = 0; i < M->Parts.Num(); ++i)
	{
		const FModel::FPart& Part = M->Parts[i];
		if (Part.Lod != Lod) continue;
		if (Part.bAim) S.Pools[i].Add(Turned * At, Turned * Was, Data);
		else S.Pools[i].Add(At, Was, Data);
	}
	if (Memo) { Memo->At = At; Memo->Frame = F; Memo->Seen = GFrameCounter; }
}

void FMergedArt::Glow(FName Model, const TCHAR* Material, float Value)
{
	FShown* S = Shown.Find(Model);
	if (!S) return;
	TArray<UMaterialInstanceDynamic*>* Lamps = S->Lamps.Find(Material);
	if (!Lamps)
	{
		Lamps = &S->Lamps.Add(Material);
		// The components that wear them keep them alive.
		for (const FInstancePool& P : S->Pools)
			for (int32 i = 0; P.Mesh && i < P.Mesh->GetNumMaterials(); ++i)
				if (const UMaterialInterface* Now = P.Mesh->GetMaterial(i); Now && Now->GetName().Contains(Material)) Lamps->Add(P.Mesh->CreateDynamicMaterialInstance(i));
	}
	for (UMaterialInstanceDynamic* L : *Lamps) if (L) L->SetScalarParameterValue("Glow", Value);
}

UStaticMeshComponent* FMergedArt::MakeSolid(FName Model, const FTransform& At) const
{
	const FModel* M = Find(Model);
	if (!M || !M->bSolid || !Owner) return nullptr;
	UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/Merged/%s_Solid.%s_Solid"), *Model.ToString(), *Model.ToString())).TryLoad());
	if (!Mesh) return nullptr;
	// Like the shapes in ATowerActor::LoadPieces: only the car feels it.
	UStaticMeshComponent* S = NewObject<UStaticMeshComponent>(Owner);
	S->SetStaticMesh(Mesh);
	S->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	S->SetCollisionObjectType(ECC_WorldDynamic);
	S->SetCollisionResponseToAllChannels(ECR_Ignore);
	S->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	S->SetPhysMaterialOverride(Cast<UPhysicalMaterial>(FSoftObjectPath(TEXT("/Game/Art/Materials/PM_Wood.PM_Wood")).TryLoad()));
	S->SetUsingAbsoluteLocation(true); S->SetUsingAbsoluteRotation(true); S->SetUsingAbsoluteScale(true);
	S->SetupAttachment(Owner->GetRootComponent());
	S->SetWorldTransform(FTransform(At.GetRotation(), At.GetLocation()));
	S->SetVisibility(false);
	S->RegisterComponent();
	return S;
}
