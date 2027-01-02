#include "PropArt.h"
#include "LensRoom.h"
#include "PhonePace.h"
#include "GhostReplay.h"
#include "WeaponShow.h"
#include "Dom/JsonObject.h"
#include "Engine/AssetManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/StreamableManager.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "RaceArt.h"
#include "WaveFoot.h"
#include "WeaponClear.h"
#include "RoundArt.h"
#include "ViewCull.h"
#include "MoveBoxes.h"

namespace
{
	TArray<FPropArt*>& LivePropArts()
	{
		static TArray<FPropArt*> All;
		return All;
	}
}

FPropArt::~FPropArt()
{
	if (bRegistered)
	{
		LivePropArts().RemoveSwap(this);
		bRegistered = false;
	}
}

void FPropArt::PrewarmAllRegistered()
{
	for (FPropArt* Art : LivePropArts())
	{
		if (Art && Art->OwnerAlive.IsValid()) Art->PrewarmAll();
	}
}

void FPropArt::SyncAllLazyVelocity()
{
	for (FPropArt* Art : LivePropArts())
	{
		if (Art && Art->OwnerAlive.IsValid()) Art->SyncLazyVelocity();
	}
}

void FPropArt::SyncLazyVelocity()
{
	for (TPair<FName, FPiece>& Entry : Pieces)
	{
		FPiece& PieceRef = Entry.Value;
		if (!PieceRef.Pool.Mesh) continue;
		if (bLazyVelocity)
		{
			if (!PieceRef.bEverMoved) PieceRef.Pool.DisablePrevTransforms();
			if (PieceRef.bAllClipsStatic && PieceRef.Pool.Mesh->bEvaluateWorldPositionOffset)
			{
				PieceRef.Pool.Mesh->SetEvaluateWorldPositionOffset(false);
			}
		}
		else
		{
			if (!PieceRef.Pool.TracksPrevTransforms()) PieceRef.Pool.EnablePrevTransforms();
			if (!PieceRef.Pool.Mesh->bEvaluateWorldPositionOffset)
			{
				PieceRef.Pool.Mesh->SetEvaluateWorldPositionOffset(true);
			}
		}
	}
}

bool FPropArt::Exists(const FString& File) { return FPaths::FileExists(FPaths::ProjectContentDir() / TEXT("Data") / File); }

void FPropArt::Setup(AActor* InOwner, const TCHAR* File, bool bInWhenAsked)
{
	bWhenAsked = bInWhenAsked;
	Owner = InOwner;
	OwnerAlive = InOwner;
	if (!bRegistered)
	{
		LivePropArts().Add(this);
		bRegistered = true;
	}
	ActivePieces.Reset();
	Pieces.Reset();
	LastPieceName = NAME_None;
	LastPiecePtr = nullptr;
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* All = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data") / File)) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("pieces"), All))
	{
		UE_LOG(LogTemp, Warning, TEXT("Models: no %s, so they work but can't be seen"), File);
		return;
	}
	for (const auto& P : (*All)->Values)
	{
		const TSharedPtr<FJsonObject>& J = P.Value->AsObject();
		FPiece& Piece = Pieces.Add(FName(*P.Key));
		Piece.Mesh = J->GetStringField(TEXT("mesh"));
		Piece.bShadow = J->GetBoolField(TEXT("shadow"));
		Piece.bAllClipsStatic = true;
		for (const auto& C : J->GetObjectField(TEXT("clips"))->Values)
		{
			const TArray<TSharedPtr<FJsonValue>>& N = C.Value->AsArray();
			const float ClipCount = (float)N[1]->AsNumber();
			if (ClipCount > 1.01f) Piece.bAllClipsStatic = false;
			Piece.Clips.Add(FName(*C.Key), { (float)N[0]->AsNumber(), ClipCount, (float)N[2]->AsNumber(), N[3]->AsBool() });
		}
		Piece.First = FName(J->GetStringField(TEXT("first")));
		for (const auto& S : J->GetObjectField(TEXT("spots"))->Values)
			for (const auto& C : S.Value->AsObject()->Values)
			{
				const TArray<TSharedPtr<FJsonValue>>& N = C.Value->AsArray();
				TArray<FTransform>& Out = Piece.Spots.FindOrAdd(FName(*S.Key)).Add(FName(*C.Key));
				for (int32 i = 0; i + 6 < N.Num(); i += 7)
				{
					const auto V = [&](int32 k) { return N[i + k]->AsNumber(); };
					Out.Emplace(FQuat(V(3), V(4), V(5), V(6)).GetNormalized(), FVector(V(0), V(1), V(2)));
				}
			}
	}
	TArray<FSoftObjectPath> Paths;
	for (TPair<FName, FPiece>& Entry : Pieces)
	{
		Entry.Value.FirstClip = Entry.Value.Clips.Find(Entry.Value.First);
		FString Pkg;
		if (!Entry.Value.Mesh.Split(TEXT("."), &Pkg, nullptr)) Pkg = Entry.Value.Mesh;
		// A race gets only the pieces that a race can show. See RaceArt.h.
		Entry.Value.bPackaged = FPackageName::DoesPackageExist(Pkg);
		if (!bWhenAsked && Entry.Value.bPackaged && RaceArt::Brings(Owner->GetWorld(), File, Entry.Key)) Paths.Add(FSoftObjectPath(Entry.Value.Mesh));
	}
	// A round asks for the pieces that it can show, once it knows its map and car. See RoundArt.h.
	if (Paths.IsEmpty()) return;
	if (FRoundArt::Brings(Owner->GetWorld())) FRoundArt::Join(*this, Owner->GetWorld());
	else Loading = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths));
}

FPropArt::FPiece* FPropArt::FindPiece(FName Piece)
{
	if (LastPiecePtr && LastPieceName == Piece) return LastPiecePtr;
	FPiece* Found = Pieces.Find(Piece);
	if (Found) { LastPieceName = Piece; LastPiecePtr = Found; }
	return Found;
}

const FPropArt::FPiece* FPropArt::FindPiece(FName Piece) const
{
	if (LastPiecePtr && LastPieceName == Piece) return LastPiecePtr;
	return Pieces.Find(Piece);
}

void FPropArt::Need(FName Name)
{
	const FPiece* P = FindPiece(Name);
	if (!P || P->bAsked || !Owner) return;
	if (!FSoftObjectPath(P->Mesh).ResolveObject() && FRoundArt::Soon(*this, Name, P->Mesh, Owner->GetWorld())) return;
	Make(Name);
}

void FPropArt::Make(FName Name)
{
	FPiece* P = FindPiece(Name);
	if (!P || P->bAsked || !Owner) return;
	P->bAsked = true;
	FString Pkg;
	if (!P->Mesh.Split(TEXT("."), &Pkg, nullptr)) Pkg = P->Mesh;
	const FSoftObjectPath Path(P->Mesh);
	UStaticMesh* M = Cast<UStaticMesh>(Path.ResolveObject());
	if (M && M->HasAnyFlags(RF_NeedLoad | RF_NeedPostLoad)) M = nullptr;
	if (!M && FPackageName::DoesPackageExist(Pkg)) M = Cast<UStaticMesh>(Path.TryLoad());
	if (!M) { UE_LOG(LogTemp, Warning, TEXT("Weapons: no model for %s"), *Name.ToString()); return; }
	P->Pool.Mesh = FInstancePool::Make(Owner, M, 4, P->bShadow && (bAllowShadows || Name == "LootBox"), !bLazyVelocity);
	P->Pool.Mesh->SetWorldPositionOffsetDisableDistance(0);
	if (bLazyVelocity && P->bAllClipsStatic) P->Pool.Mesh->SetEvaluateWorldPositionOffset(false);
	P->Pool.Mesh->BoundsScale = 3.f;
	// Only the ring's waves move by a memo, so only they need to know where they were.
	P->Foot.Mesh = FWaveFoot::Make(Owner, Name, M, !bLazyVelocity || Name == "FloWave");
	P->Foot.bWildIgnore = true;
	const FString PieceName = Name.ToString();
	if (PieceName.Contains(TEXT("Beam")) || Name == "GrabbyWater" || Name == "FloWave" || Name == "BigFoam")
		P->Pool.bWildIgnore = true;
	P->CacheBounds(P->Pool.Mesh->GetStaticMesh());
}

void FPropArt::FPiece::CacheBounds(const UStaticMesh* Model)
{
	CachedMesh = Model;
	if (!Model) return;
	CachedBox = Model->GetBoundingBox(); // camera fade still uses the original box
	FBox Moving(ForceInit);
	bMeasured = !bAllClipsStatic && FMoveBoxes::Find(Model, Moving);
	const FBox& Visible = bMeasured ? Moving : CachedBox;
	CachedCenter = Visible.GetCenter();
	CachedExtent = Visible.GetExtent();
}

void FPropArt::SetShadows(bool bAllow)
{
	bAllowShadows = bAllow;
	for (TPair<FName, FPiece>& P : Pieces)
		if (P.Value.Pool.Mesh)
			P.Value.Pool.Mesh->SetCastShadow(P.Value.bShadow && (bAllow || P.Key == "LootBox"));
}

void FPropArt::PrewarmAll()
{
	if (bWhenAsked) return;
	for (TPair<FName, FPiece>& Entry : Pieces)
	{
		Make(Entry.Key);
		Entry.Value.Pool.End();
		Entry.Value.Foot.End();
	}
}

void FPropArt::Prewarm(FName Piece)
{
	Make(Piece);
	if (FPiece* P = FindPiece(Piece); P && !P->bActive) { P->Pool.End(); P->Foot.End(); }
}

void FPropArt::Each(TFunctionRef<void(FName Piece, const FString& Mesh)> Do) const
{
	for (const TPair<FName, FPiece>& P : Pieces) Do(P.Key, P.Value.Mesh);
}

TArray<FPropArt*> FPropArt::LiveIn(const UWorld* World)
{
	return LivePropArts().FilterByPredicate([World](const FPropArt* Art) { return !Art->bWhenAsked && Art->OwnerAlive.IsValid() && Art->Owner->GetWorld() == World; });
}

bool FPropArt::IsLive(const FPropArt* Art) { return LivePropArts().Contains(Art) && Art->OwnerAlive.IsValid(); }

void FPropArt::Begin()
{
	FrameView = (bFastPath && Owner) ? &FViewCull::Current(Owner->GetWorld()) : nullptr;
	for (FPiece* P : ActivePieces) { P->Pool.Begin(); P->Foot.Begin(); }
}
void FPropArt::End()
{
	FrameView = nullptr;
	const bool bHideNow = FViewCull::bHideEmptyPools;
	if (bHideNow != bLastHideEmpty)
	{
		bLastHideEmpty = bHideNow;
		for (TPair<FName, FPiece>& Entry : Pieces)
		{
			if (!Entry.Value.bActive && Entry.Value.Pool.Mesh) { Entry.Value.Pool.End(); Entry.Value.Foot.End(); }
		}
	}
	for (int32 i = ActivePieces.Num() - 1; i >= 0; --i)
	{
		FPiece* P = ActivePieces[i];
		P->Pool.End();
		P->Foot.End();
		if (P->Pool.IsDormant() && P->Foot.IsDormant())
		{
			P->bActive = false;
			ActivePieces.RemoveAtSwap(i, EAllowShrinking::No);
		}
	}
}

void FPropArt::GlideBetween(float Share)
{
	for (FPiece* P : ActivePieces)
	{
		P->Pool.GlideBetween(Share);
		P->Foot.GlideBetween(Share);
	}
}

float FPropArt::Frame(const FPiece& P, FName Clip, float Time) const
{
	const FClip* C = nullptr;
	if (Clip.IsNone() || Clip == P.First) C = P.FirstClip;
	else if (P.LastClipPtr && P.LastClipName == Clip) C = P.LastClipPtr;
	else
	{
		C = P.Clips.Find(Clip);
		if (C) { P.LastClipName = Clip; P.LastClipPtr = C; }
	}
	if (!C) return 0.f;
	const float Last = FMath::Max(C->Count - 1.f, 0.f), T = FMath::Max(Time, 0.f) * C->Fps;
	return C->Start + (C->bLoop && Last > 0.f ? FMath::Fmod(T, Last) : FMath::Min(T, Last));
}

float FPropArt::Seconds(FName Piece, FName Clip) const
{
	const FPiece* P = FindPiece(Piece);
	const FClip* C = nullptr;
	if (P)
	{
		if (!Clip.IsNone() && Clip == P->First) C = P->FirstClip;
		else if (P->LastClipPtr && P->LastClipName == Clip) C = P->LastClipPtr;
		else C = P->Clips.Find(Clip);
	}
	return C ? FMath::Max(C->Count - 1.f, 1.f) / C->Fps : 1.f;
}

FTransform FPropArt::Spot(FName Piece, FName Name, FName Clip, float Time) const
{
	const FPiece* P = FindPiece(Piece);
	const TMap<FName, TArray<FTransform>>* Spots = P ? P->Spots.Find(Name) : nullptr;
	const FName Which = P && Clip.IsNone() ? P->First : Clip;
	const TArray<FTransform>* Track = Spots ? Spots->Find(Which) : nullptr;
	if (!Track || Track->IsEmpty()) return FTransform::Identity;
	const FClip* C = (Which == P->First) ? P->FirstClip : P->Clips.Find(Which);
	const float F = C ? Frame(*P, Which, Time) - C->Start : 0.f;
	return (*Track)[FMath::Clamp(FMath::RoundToInt(F), 0, Track->Num() - 1)];
}

bool FPropArt::IsGlass(const FPiece& P)
{
	const UMaterialInterface* Look = P.Pool.Mesh->GetMaterial(0);
	return Look && Look->GetBlendMode() == BLEND_Translucent;
}

/** Glass really is see-through, and what lies flat on the ground shows how far something hits. */
bool FPropArt::CanShrink(const FPiece& P)
{
	if (IsGlass(P)) return false;
	const UStaticMesh* Model = P.Pool.Mesh->GetStaticMesh();
	const FVector Half = Model ? Model->GetBoundingBox().GetExtent() : FVector::OneVector;
	return Half.Z >= 0.12 * FMath::Min(Half.X, Half.Y);
}

/** The rings on the ground can't shrink, because they show how far something hits. They get the look of glass, with their own paint, so they fade without dots. */
void FPropArt::Blend(FName Name, FPiece& P)
{
	static const TSet<FName> Rings = { "Warning_Ring", "Shark_Ripple" };
	if (P.bBlends == FClearFight::Whole() || !Rings.Contains(Name)) return;
	P.bBlends = !P.bBlends;
	const UStaticMesh* Model = P.Pool.Mesh->GetStaticMesh();
	for (int32 i = 0; i < P.Pool.Mesh->GetNumMaterials(); ++i)
	{
		UMaterialInterface* Paint = Model->GetMaterial(i);
		if (!P.bBlends || !Paint || Paint->GetBlendMode() == BLEND_Translucent) { P.Pool.Mesh->SetMaterial(i, Paint); continue; }
		UMaterialInterface* Glass = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_PropGlass.M_PropGlass"));
		if (!Glass) continue;
		UMaterialInstanceDynamic* Look = UMaterialInstanceDynamic::Create(Glass, P.Pool.Mesh);
		Look->K2_CopyMaterialInstanceParameters(Paint);
		Look->SetScalarParameterValue(TEXT("Alpha"), 1.f);
		Look->SetScalarParameterValue(TEXT("AlphaPainted"), 0.f);
		P.Pool.Mesh->SetMaterial(i, Look);
	}
}

void FPropArt::Put(FName Name, const FTransform& At, FName Clip, float Time, FPropMemo* Memo, float Fade, float Flash)
{
	FPiece* P = FindPiece(Name);
	if (!P || Fade <= 0.f) return;
	if (Recording) Recording->Add(FWeaponShow::Of, Name, Clip, At, Time, Fade);
	if (!P->bAsked) Make(Name);
	if (!P->Pool.Mesh) return;
	const UStaticMesh* ModelMesh = P->Pool.Mesh->GetStaticMesh();
	if (ModelMesh && P->CachedMesh != ModelMesh) P->CacheBounds(ModelMesh);
	const bool bMoving = FMoveBoxes::bOn && !P->bAllClipsStatic;
	// If the animated extent is unknown, let the renderer decide.
	if (FViewCull::bPropCull && Owner && (!bMoving || P->bMeasured))
	{
		// Around the middle of the model, not around its pivot. The big wheel's disc and the flags have theirs far from the middle, and went missing while still in the picture.
		float BoundR = 250.f;
		FVector Middle = At.GetLocation();
		if (ModelMesh)
		{
			const bool bUseCache = bMoving || (bFastPath && !P->bMeasured);
			const FVector Ext = bUseCache ? P->CachedExtent : ModelMesh->GetBoundingBox().GetExtent();
			const FVector Cen = bUseCache ? P->CachedCenter : ModelMesh->GetBoundingBox().GetCenter();
			BoundR = FMath::Max(float((Ext * At.GetScale3D().GetAbs()).Size()), 180.f);
			Middle = At.TransformPosition(Cen);
		}
		const FViewCull& View = (bFastPath && FrameView) ? *FrameView : FViewCull::Current(Owner->GetWorld());
		if (!View.InViewOrShadow(Middle, BoundR, P->Pool.Mesh->CastShadow ? BoundR * 2.f : 0.f)) return;
	}
	if (Veil && ModelMesh) Fade = Veil(Name, bFastPath ? P->CachedBox : ModelMesh->GetBoundingBox(), At, Fade);
	if (Fade <= 0.f) return;
	Blend(Name, *P);
	FTransform Shown = At;
	if (Veil && Fade < 1.f && FClearFight::Whole() && CanShrink(*P))
	{
		const float Size = FClearFight::Smaller(Fade);
		if (Size <= 0.f) return;
		Shown.SetScale3D(At.GetScale3D() * Size);
		Fade = 1.f;
	}
	// Everybody else only fades what comes and goes. Glass can stay see-through.
	else if (!Veil && Fade < 1.f && FClearFight::Shrinks() && !IsGlass(*P)) FClearFight::Shrink(Fade, Shown);
	if (Veil && ModelMesh)
		if (const float Fits = FLensRoom::Fit(Name, bFastPath ? P->CachedBox : ModelMesh->GetBoundingBox(), Shown); Fits < 1.f) Shown.SetScale3D(Shown.GetScale3D() * Fits);
	if (!P->bActive) { P->bActive = true; ActivePieces.Add(P); }
	const float F = Frame(*P, Clip, Time);
	const bool bKnown = Memo && Memo->Seen + FPhonePace::FrameGap() >= GFrameCounter;
	const FTransform& WasTf = bKnown ? Memo->At : Shown;
	if (bKnown
		&& (!Shown.GetTranslation().Equals(WasTf.GetTranslation(), 0.1)
			|| !Shown.GetRotation().Equals(WasTf.GetRotation(), 0.002)
			|| !Shown.GetScale3D().Equals(WasTf.GetScale3D(), 0.002)))
	{
		P->bEverMoved = true;
		if (bLazyVelocity && !P->Pool.TracksPrevTransforms()) P->Pool.EnablePrevTransforms();
	}
	P->Pool.Add(Shown, WasTf, { F, bKnown ? Memo->Frame : F, Fade, Flash });
	if (P->Foot.Mesh) P->Foot.Add(Shown, WasTf);
	if (Memo) { Memo->At = Shown; Memo->Frame = F; Memo->Seen = GFrameCounter; }
}
