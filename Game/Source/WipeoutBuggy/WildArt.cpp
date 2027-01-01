#include "WildArt.h"
#include "PhonePace.h"
#include "WeaponClear.h"
#include "Dom/JsonObject.h"
#include "Engine/AssetManager.h"
#include "Engine/StaticMesh.h"
#include "Engine/StreamableManager.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "RoundArt.h"
#include "RoundPreload.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "ViewCull.h"

void FWildPose::Play(FName New, float BlendSeconds)
{
	if (Clip == New) return;
	LastClip = Clip.IsNone() ? New : Clip;
	LastTime = Clip.IsNone() ? 0.f : Time;
	Blend = Clip.IsNone() || BlendSeconds <= 0.f ? 1.f : 0.f;
	BlendRate = 1.f / FMath::Max(BlendSeconds, 0.01f);
	Clip = New;
	Time = 0.f;
}

FString FWildArt::Path(FName Piece, int32 Level)
{
	const FString Name = FString::Printf(TEXT("Wild_%s_%d"), *Piece.ToString(), Level);
	return TEXT("/Game/Art/Props/") + Name + TEXT(".") + Name;
}

bool FWildArt::Setup(AActor* InOwner)
{
	Owner = InOwner;
	ActivePieces.Reset();
	Pieces.Reset();
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* All = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/wildlife.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("pieces"), All)) return false;
	for (const auto& P : (*All)->Values)
	{
		const TSharedPtr<FJsonObject>& J = P.Value->AsObject();
		FPiece& Piece = Pieces.Add(FName(*P.Key));
		Piece.Levels = FMath::Clamp((int32)J->GetNumberField(TEXT("levels")), 1, 4);
		for (const auto& C : J->GetObjectField(TEXT("clips"))->Values)
		{
			const TArray<TSharedPtr<FJsonValue>>& N = C.Value->AsArray();
			Piece.Clips.Add(FName(*C.Key), { (float)N[0]->AsNumber(), (float)N[1]->AsNumber(), (float)N[2]->AsNumber(), N[3]->AsBool() });
		}
	}
	return Pieces.Num() > 0;
}

void FWildArt::Need(const TArray<FName>& Names)
{
	TArray<FSoftObjectPath> Paths;
	for (const FName N : Names)
	{
		FPiece* P = Pieces.Find(N);
		if (!P || P->bMade || Coming.Contains(N)) continue;
		if (RoundPreload::How != RoundPreload::EHow::Round) { Make(N, *P); continue; }
		Coming.Add(N);
	}
	for (const FName N : Coming) for (int32 L = 0; L < Pieces[N].Levels; ++L)
		if (FString Pkg, Rest; Path(N, L).Split(TEXT("."), &Pkg, &Rest) && FPackageName::DoesPackageExist(Pkg)) Paths.Emplace(Path(N, L));
	if (Paths.IsEmpty()) return;
	Loading = UAssetManager::GetStreamableManager().RequestAsyncLoad(MoveTemp(Paths));
	if (Loading && Owner && FRoundArt::IsOpening(Owner->GetWorld())) Loading->WaitUntilComplete();
}

void FWildArt::Make(FName Name, FPiece& P)
{
	P.bMade = true;
	for (int32 L = 0; L < P.Levels; ++L)
	{
		const FString FullPath = Path(Name, L);
		FString Pkg;
		if (!FullPath.Split(TEXT("."), &Pkg, nullptr)) Pkg = FullPath;
		UStaticMesh* M = FPackageName::DoesPackageExist(Pkg) ? Cast<UStaticMesh>(FSoftObjectPath(FullPath).TryLoad()) : nullptr;
		if (!M) { UE_LOG(LogTemp, Warning, TEXT("Wildlife: no model %s"), *FullPath); continue; }
		// Only the two finest cast a shadow. Farther away nobody can tell.
		UInstancedStaticMeshComponent* C = FInstancePool::Make(Owner, M, 5, L < 2);
		C->SetWorldPositionOffsetDisableDistance(0);
		C->BoundsScale = 3.f;
		P.Pools[L].Mesh = C;
	}
}

void FWildArt::Begin()
{
	if (Coming.Num() && (!Loading || Loading->HasLoadCompleted()))
	{
		for (const FName N : Coming) if (FPiece& P = Pieces[N]; !P.bMade) Make(N, P);
		Coming.Reset(); Loading.Reset();
	}
	for (FPiece* P : ActivePieces)
		for (int32 L = 0; L < P->Levels; ++L) P->Pools[L].Begin();
}
void FWildArt::End()
{
	const bool bHideNow = FViewCull::bHideEmptyPools;
	if (bHideNow != bLastHideEmpty)
	{
		bLastHideEmpty = bHideNow;
		for (TPair<FName, FPiece>& Entry : Pieces)
		{
			if (!Entry.Value.bActive)
				for (int32 L = 0; L < Entry.Value.Levels; ++L)
					if (Entry.Value.Pools[L].Mesh) Entry.Value.Pools[L].End();
		}
	}
	for (int32 i = ActivePieces.Num() - 1; i >= 0; --i)
	{
		FPiece* P = ActivePieces[i];
		bool bAllDormant = true;
		for (int32 L = 0; L < P->Levels; ++L)
		{
			P->Pools[L].End();
			bAllDormant &= P->Pools[L].IsDormant();
		}
		if (bAllDormant)
		{
			P->bActive = false;
			ActivePieces.RemoveAtSwap(i, EAllowShrinking::No);
		}
	}
}

float FWildArt::Frame(const FPiece& P, FName Clip, float Time) const
{
	const FClip* C = P.Clips.Find(Clip);
	if (!C) return 0.f;
	const float Last = FMath::Max(C->Count - 1.f, 0.f), T = FMath::Max(Time, 0.f) * C->Fps;
	return C->Start + (C->bLoop && Last > 0.f ? FMath::Fmod(T, Last) : FMath::Min(T, Last));
}

float FWildArt::Seconds(FName Piece, FName Clip) const
{
	const FPiece* P = Pieces.Find(Piece);
	const FClip* C = P ? P->Clips.Find(Clip) : nullptr;
	return C ? FMath::Max(C->Count - 1.f, 1.f) / C->Fps : 1.f;
}

bool FWildArt::Loops(FName Piece, FName Clip) const
{
	const FPiece* P = Pieces.Find(Piece);
	const FClip* C = P ? P->Clips.Find(Clip) : nullptr;
	return C && C->bLoop;
}

TArray<FName> FWildArt::Clips(FName Piece) const
{
	TArray<FName> Out;
	if (const FPiece* P = Pieces.Find(Piece)) P->Clips.GetKeys(Out);
	return Out;
}

void FWildArt::Put(FName Name, const FTransform& At, int32 Level, const FWildPose& Pose, float Fade)
{
	FPiece* P = Pieces.Find(Name);
	if (!P || Fade <= 0.f) return;
	if (!P->bMade)
	{
		if (Loading && !Loading->HasLoadCompleted()) return; // a moment later is early enough
		Make(Name, *P);
	}
	int32 L = FMath::Clamp(Level, 0, P->Levels - 1);
	while (L > 0 && !P->Pools[L].Mesh) --L;
	if (!P->Pools[L].Mesh) return;
	if (!P->bActive) { P->bActive = true; ActivePieces.Add(P); }
	const float Now = Frame(*P, Pose.Clip, Pose.Time), From = Pose.Blend < 1.f ? Frame(*P, Pose.LastClip, Pose.LastTime) : Now;
	const bool bKnown = Pose.Seen + FPhonePace::FrameGap() >= GFrameCounter && Pose.Seen > 0;
	FTransform Shown = At, Was = bKnown ? Pose.Was : At;
	if (Fade < 1.f && FClearFight::Shrinks()) FClearFight::Shrink(Fade, Shown, &Was);
	P->Pools[L].Add(Shown, Was, { From, Now, Pose.Blend, bKnown ? Pose.WasFrame : Now, Fade });
}

void FWildArt::Remember(FName Name, const FTransform& At, FWildPose& Pose) const
{
	const FPiece* P = Pieces.Find(Name);
	if (!P) return;
	Pose.Was = At;
	Pose.WasFrame = Frame(*P, Pose.Clip, Pose.Time);
	Pose.Seen = GFrameCounter;
}
