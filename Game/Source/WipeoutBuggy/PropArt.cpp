#include "PropArt.h"
#include "Dom/JsonObject.h"
#include "Engine/AssetManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/StreamableManager.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "ViewCull.h"

void FPropArt::Setup(AActor* InOwner, const TCHAR* File)
{
	Owner = InOwner;
	Pieces.Reset();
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
		for (const auto& C : J->GetObjectField(TEXT("clips"))->Values)
		{
			const TArray<TSharedPtr<FJsonValue>>& N = C.Value->AsArray();
			Piece.Clips.Add(FName(*C.Key), { (float)N[0]->AsNumber(), (float)N[1]->AsNumber(), (float)N[2]->AsNumber(), N[3]->AsBool() });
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
	for (const TPair<FName, FPiece>& P : Pieces) Paths.Add(FSoftObjectPath(P.Value.Mesh));
	if (Paths.Num()) Loading = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths));
}

void FPropArt::Need(FName Name)
{
	FPiece* P = Pieces.Find(Name);
	if (!P || P->bAsked || !Owner) return;
	P->bAsked = true;
	UStaticMesh* M = Cast<UStaticMesh>(FSoftObjectPath(P->Mesh).TryLoad());
	if (!M) { UE_LOG(LogTemp, Warning, TEXT("Weapons: no model for %s"), *Name.ToString()); return; }
	P->Pool.Mesh = FInstancePool::Make(Owner, M, 4, P->bShadow && (bAllowShadows || Name == "LootBox"));
	P->Pool.Mesh->SetWorldPositionOffsetDisableDistance(0);
	P->Pool.Mesh->BoundsScale = 3.f;
}

void FPropArt::SetShadows(bool bAllow)
{
	bAllowShadows = bAllow;
	for (TPair<FName, FPiece>& P : Pieces)
		if (P.Value.Pool.Mesh)
			P.Value.Pool.Mesh->SetCastShadow(P.Value.bShadow && (bAllow || P.Key == "LootBox"));
}

void FPropArt::Begin() { for (TPair<FName, FPiece>& P : Pieces) P.Value.Pool.Begin(); }
void FPropArt::End() { for (TPair<FName, FPiece>& P : Pieces) P.Value.Pool.End(); }

float FPropArt::Frame(const FPiece& P, FName Clip, float Time) const
{
	const FClip* C = P.Clips.Find(Clip.IsNone() ? P.First : Clip);
	if (!C) return 0.f;
	const float Last = FMath::Max(C->Count - 1.f, 0.f), T = FMath::Max(Time, 0.f) * C->Fps;
	return C->Start + (C->bLoop && Last > 0.f ? FMath::Fmod(T, Last) : FMath::Min(T, Last));
}

float FPropArt::Seconds(FName Piece, FName Clip) const
{
	const FPiece* P = Pieces.Find(Piece);
	const FClip* C = P ? P->Clips.Find(Clip) : nullptr;
	return C ? FMath::Max(C->Count - 1.f, 1.f) / C->Fps : 1.f;
}

FTransform FPropArt::Spot(FName Piece, FName Name, FName Clip, float Time) const
{
	const FPiece* P = Pieces.Find(Piece);
	const TMap<FName, TArray<FTransform>>* Spots = P ? P->Spots.Find(Name) : nullptr;
	const FName Which = P && Clip.IsNone() ? P->First : Clip;
	const TArray<FTransform>* Track = Spots ? Spots->Find(Which) : nullptr;
	if (!Track || Track->IsEmpty()) return FTransform::Identity;
	const FClip* C = P->Clips.Find(Which);
	const float F = C ? Frame(*P, Which, Time) - C->Start : 0.f;
	return (*Track)[FMath::Clamp(FMath::RoundToInt(F), 0, Track->Num() - 1)];
}

void FPropArt::Put(FName Name, const FTransform& At, FName Clip, float Time, FPropMemo* Memo, float Fade, float Flash)
{
	FPiece* P = Pieces.Find(Name);
	if (!P || Fade <= 0.f) return;
	if (!P->bAsked) Need(Name);
	if (!P->Pool.Mesh) return;
	if (FViewCull::bPropCull && Owner)
	{
		float BoundR = 250.f;
		if (const UStaticMesh* ModelMesh = P->Pool.Mesh->GetStaticMesh())
			BoundR = FMath::Max(float((ModelMesh->GetBoundingBox().GetExtent() * At.GetScale3D().GetAbs()).Size()), 180.f);
		if (!FViewCull::Current(Owner->GetWorld()).InViewOrShadow(At.GetLocation(), BoundR, P->Pool.Mesh->CastShadow ? BoundR * 2.f : 0.f)) return;
	}
	if (Veil) if (const UStaticMesh* Model = P->Pool.Mesh->GetStaticMesh()) Fade = Veil(Name, Model->GetBoundingBox(), At, Fade);
	if (Fade <= 0.f) return;
	const float F = Frame(*P, Clip, Time);
	const bool bKnown = Memo && Memo->Seen + 1 >= GFrameCounter;
	P->Pool.Add(At, bKnown ? Memo->At : At, { F, bKnown ? Memo->Frame : F, Fade, Flash });
	if (Memo) { Memo->At = At; Memo->Frame = F; Memo->Seen = GFrameCounter; }
}
