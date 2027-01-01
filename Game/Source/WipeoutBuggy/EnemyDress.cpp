// Water wings, noodles, pots and grates on top of the surfers, and the movements that the crowd's own list doesn't know.
#include "EnemyDress.h"
#include "Crowd.h"
#include "CrowdClothes.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

namespace
{
	const FName NoodlesName("SurferNoodles"), KitchenName("SurferKitchen"), RubberName("RubberSurfer"), RunName("Run"), BoingA("Rubber_Boing_A"), BoingB("Rubber_Boing_B");
	constexpr double BoingSeconds = 0.4;
}

float FOwnMove::Frame(double Seconds) const
{
	const float Last = FMath::Max(Count - 1.f, 0.f), T = FMath::Max((float)Seconds, 0.f) * Fps;
	return Start + (bLoop ? FMath::Fmod(T, FMath::Max(Last, 1.f)) : FMath::Min(T, Last));
}

void FEnemyDress::Load(FGear& G, ACrowd& Crowd, const FString& Name, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Keep) const
{
	const FString Dressed = FCrowdClothes::For(Name);
	for (int32 L = 0; L < 4; ++L)
	{
		const FString AssetName = FString::Printf(TEXT("%s_%d"), *Dressed, L);
		const FString Pkg = TEXT("/Game/Art/Crowd/") + AssetName;
		if (!FPackageName::DoesPackageExist(Pkg)) continue;
		UStaticMesh* M = Cast<UStaticMesh>(FSoftObjectPath(Pkg + TEXT(".") + AssetName).TryLoad());
		if (!M) continue;
		// The same settings as the surfers', or the gear would be hidden at other moments than its owner.
		// Gear sits atop an already-shadowed surfer, so redundant gear shadows follow ACrowd::bTrimExtraShadows.
		const bool bHadShadow = L < 3;
		UInstancedStaticMeshComponent* C = FInstancePool::Make(&Crowd, M, 9, bHadShadow && !ACrowd::bTrimExtraShadows, L < 2);
		C->SetWorldPositionOffsetDisableDistance(0);
		C->BoundsScale = 2.5f;
		Keep.Add(C);
		FCrowdClothes::Keep(C, Name, L);
		if (bHadShadow) Crowd.TrackExtraShadow(C);
		G.Pools[L].Mesh = C;
	}
}

void FEnemyDress::Setup(ACrowd& Crowd, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Keep)
{
	Moves.Reset(); Kitchen.Reset(); Noodles = FGear();
	Load(Noodles, Crowd, TEXT("Gear1"), Keep);
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* All = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/crowd.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("kinds"), All)) return;
	for (const auto& Pair : (*All)->Values)
	{
		const FString Called(Pair.Key);
		const TSharedPtr<FJsonObject> From = Pair.Value->AsObject();
		TMap<FName, FOwnMove>& Mine = Moves.Add(FName(*Called));
		for (const auto& Clip : From->GetObjectField(TEXT("clips"))->Values)
		{
			const FString Name(Clip.Key);
			const TSharedPtr<FJsonObject> C = Clip.Value->AsObject();
			FOwnMove M;
			M.Start = (float)C->GetNumberField(TEXT("start")); M.Count = (float)C->GetNumberField(TEXT("count")); M.Fps = (float)C->GetNumberField(TEXT("fps")); M.bLoop = C->GetBoolField(TEXT("loop"));
			Mine.Add(FName(*Name), M);
		}
		// In the order of the crowd's looks, so a surfer's look also finds the pot that fits.
		if (Called == TEXT("Surfer"))
			for (const TSharedPtr<FJsonValue>& V : From->GetArrayField(TEXT("looks"))) Load(Kitchen.AddDefaulted_GetRef(), Crowd, TEXT("Gear2_") + V->AsObject()->GetStringField(TEXT("name")), Keep);
	}
}

const FOwnMove* FEnemyDress::Move(FName Kind, FName Name) const
{
	const TMap<FName, FOwnMove>* Of = Moves.Find(Kind);
	return Of ? Of->Find(Name) : nullptr;
}

TArray<FName> FEnemyDress::Names(FName Kind) const
{
	TArray<FName> Out;
	// What the weapons do to everybody isn't theirs, and starts with who it was made for.
	if (const TMap<FName, FOwnMove>* Of = Moves.Find(Kind)) for (const TPair<FName, FOwnMove>& M : *Of)
	{
		const FString Name = M.Key.ToString();
		if (Name.Contains(TEXT("_")) && !Name.StartsWith(TEXT("Plain_")) && !Name.StartsWith(TEXT("Surfer_")) && !Name.StartsWith(TEXT("Breaker_"))) Out.Add(M.Key);
	}
	return Out;
}

bool FEnemyDress::Boing(const FSurfer& S, double Now)
{
	double& Since = Boings.FindOrAdd(S.Id, -100.0);
	if (Now < Since + BoingSeconds) return false;
	Since = Now;
	return true;
}

void FEnemyDress::Tidy(double Now)
{
	for (auto It = Boings.CreateIterator(); It; ++It) if (Now > It->Value + BoingSeconds) It.RemoveCurrent();
}

void FEnemyDress::Jiggle(const FSurfer& S, double Now, float& Frame) const
{
	if (S.Info->Name != RubberName || !S.Kind || S.Clip != ESurferClip::Run) return;
	const double* Since = Boings.Find(S.Id);
	if (!Since || Now > *Since + BoingSeconds) return;
	const FOwnMove* Run = Move(RubberName, RunName);
	const FOwnMove* A = Move(RubberName, BoingA);
	const FOwnMove* B = Move(RubberName, BoingB);
	if (!Run || !A || !B) return;
	// He keeps running: A is the first half of his run with jiggling rings, B the second.
	const float Step = Frame - Run->Start, Half = A->Count - 1.f;
	Frame = Step < Half ? A->Start + FMath::Max(Step, 0.f) : B->Start + FMath::Min(Step - Half, B->Count - 1.f);
}

void FEnemyDress::Begin()
{
	for (FInstancePool& P : Noodles.Pools) P.Begin();
	for (FGear& G : Kitchen) for (FInstancePool& P : G.Pools) P.Begin();
}

int32 FEnemyDress::Worn(const FSurfer& S) const
{
	return S.Info->Name == NoodlesName ? 1 : S.Info->Name == KitchenName ? (S.bWashed && bWashOff ? 0 : 2) : Outfits.IsEmpty() ? 0 : Outfits.FindRef(S.Id);
}

UStaticMesh* FEnemyDress::GearMesh(int32 Which, int32 Model) const
{
	const FGear* G = Which == 1 ? &Noodles : Which > 1 && Kitchen.IsValidIndex(Model) ? &Kitchen[Model] : nullptr;
	if (G) for (const int32 L : { 2, 1, 0 }) if (G->Pools[L].Mesh) return G->Pools[L].Mesh->GetStaticMesh();
	return nullptr;
}

void FEnemyDress::Add(const FSurfer& S, int32 Lod, const FTransform& At, const FTransform& Was, TConstArrayView<float> Numbers)
{
	// Only on the crowd's own bodies: on any other skeleton the gear would fly apart.
	if (!bGear || S.Kind) return;
	const int32 Step = Worn(S);
	FGear* G = Step == 1 ? &Noodles : Step > 1 && Kitchen.IsValidIndex(S.Model) ? &Kitchen[S.Model] : nullptr;
	if (!G) return;
	int32 L = FMath::Clamp(Lod, 0, 3);
	while (L > 0 && !G->Pools[L].Mesh) --L;
	G->Pools[L].Add(At, Was, Numbers);
}

void FEnemyDress::End()
{
	for (FInstancePool& P : Noodles.Pools) P.End();
	for (FGear& G : Kitchen) for (FInstancePool& P : G.Pools) P.End();
}

void FEnemyDress::ForEachPool(TFunctionRef<void(FInstancePool&)> Fn)
{
	for (FInstancePool& GearPool : Noodles.Pools) Fn(GearPool);
	for (FGear& GearItem : Kitchen) for (FInstancePool& GearPool : GearItem.Pools) Fn(GearPool);
}
