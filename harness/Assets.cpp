// Models the rules ask about. The harness has no pictures or sounds: whatever isn't here is missing, and the game already copes with art that isn't imported.
#include "CoreMinimal.h"
#include <map>

/** What the car bumps into, from tower_parts.json. */
static void Bump(const FString& Path, UStaticMesh* M)
{
	static std::map<std::string, std::shared_ptr<FSolid>> All;
	if (All.empty())
	{
		All[""] = nullptr; FString Text; TSharedPtr<FJsonObject> Root;
		if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/tower_parts.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root)
			for (const auto& T : Root->Values) for (const auto& V : T.Value->AsArray())
			{
				const TSharedPtr<FJsonObject> O = V->AsObject(); if (!O->HasField(TEXT("solid"))) continue;
				auto S = std::make_shared<FSolid>(); const auto At = [](const TSharedPtr<FJsonValue>& P) { const auto& A = P->AsArray(); return FVector(A[0]->AsNumber(), A[1]->AsNumber(), A[2]->AsNumber()); };
				if (const TArray<TSharedPtr<FJsonValue>>* Tri; O->TryGetArrayField(TEXT("triangles"), Tri))
				{
					// The axis that was turned around also turned every triangle around.
					S->Mesh = std::make_shared<FTriMesh>(); for (int32 i = 0; i + 2 < Tri->Num(); i += 3) { S->Mesh->Tris.push_back(FTri{ FVector3f(At((*Tri)[i])), FVector3f(At((*Tri)[i + 2])), FVector3f(At((*Tri)[i + 1])) }); S->Mesh->Piece.push_back(0); S->Mesh->Surface.push_back(0); }
				}
				else { TArray<FVector> L; for (const auto& P : O->GetArrayField(TEXT("solid"))) L.Add(At(P)); if (L.Num() > 3) S->AddHull(L); }
				All[ToUtf8(*(FString(T.Key) + TEXT("/") + O->GetStringField(TEXT("name"))))] = S;
			}
	}
	FString Tower = FPaths::GetPath(Path); Tower = Tower.RightChop(Tower.Find(TEXT("/Towers/")) + 8);
	const auto It = All.find(ToUtf8(*(Tower + TEXT("/") + FPaths::GetExtension(Path)))); if (It != All.end()) M->Solid_ = It->second;
}

UObject* FindAsset_(const FString& Path, UClass* Want)
{
	// Pictures of the screens, while somebody wants to see them. See SlateTape.cpp. A name may come in the spelling somebody else gave it first, so only its letters count. What was asked for before that isn't gone for good.
	if (Path.StartsWith(TEXT("/Game/Art/Screens/")))
	{
		static std::map<std::string, UObject*> Shown; const std::string Name = ToUtf8(*FPaths::GetExtension(Path).ToLower()); if (const auto It = Shown.find(Name); It != Shown.end()) return It->second;
		const auto Is = FSlateTape::Pictures.find(Name); if (Is == FSlateTape::Pictures.end()) return nullptr;
		UTexture2D* T = NewObject<UTexture2D>(nullptr, FName(*FPaths::GetExtension(Path))); T->Data_.SizeX = Is->second.X; T->Data_.SizeY = Is->second.Y; return Shown[Name] = T;
	}
	static std::map<std::string, UObject*> Known; const std::string P = ToUtf8(*Path); if (const auto It = Known.find(P); It != Known.end()) return It->second;
	UObject*& Out = Known[P];
	if (Path.StartsWith(TEXT("/Game/Art/Towers/"))) { UStaticMesh* M = NewObject<UStaticMesh>(nullptr, FName(*FPaths::GetExtension(Path))); Bump(Path, M); return Out = M; }
	if (Path.StartsWith(TEXT("/Game/Art/Crowd/")) && Path.EndsWith(TEXT("_0"))) { UStaticMesh* M = NewObject<UStaticMesh>(nullptr, FName(*FPaths::GetExtension(Path))); return Out = M; }
#if defined(WB_PLAYABLE)
	// The page in web/ draws what the game shows. It only needs the names: a model without a shape stops nobody.
	if ((Want == UStaticMesh::StaticClass() && Path.StartsWith(TEXT("/Game/Art/"))) || Path.StartsWith(TEXT("/Game/Art/Props/"))) return Out = NewObject<UStaticMesh>(nullptr, FName(*FPaths::GetExtension(Path)));
#endif
	if (!Path.StartsWith(TEXT("/Engine/BasicShapes/")) || Path.Contains(TEXT("Material"))) return nullptr;
	UStaticMesh* M = NewObject<UStaticMesh>(nullptr, FName(*FPaths::GetExtension(Path))); M->Solid_ = std::make_shared<FSolid>();
	if (Path.Contains(TEXT("Sphere"))) M->Solid_->AddCapsule(FVector(), FVector(), 50); else if (Path.Contains(TEXT("Cylinder")) || Path.Contains(TEXT("Cone"))) { TArray<FVector> L; for (int32 i = 0; i < 16; ++i) { const double A = i * UE_DOUBLE_PI / 8; L.Add(FVector(50 * std::cos(A), 50 * std::sin(A), -50)); if (Path.Contains(TEXT("Cylinder"))) L.Add(FVector(50 * std::cos(A), 50 * std::sin(A), 50)); } if (Path.Contains(TEXT("Cone"))) L.Add(FVector(0, 0, 50)); M->Solid_->AddHull(L); }
	else if (Path.Contains(TEXT("Plane"))) { M->Box_ = FBox(FVector(-50, -50, 0), FVector(50, 50, 0)); M->Solid_ = nullptr; } else M->Solid_->AddBox(FVector(), FVector(50, 50, 50));
	return Out = M;
}

/** A test that listens: the sounds count as imported. Nobody else needs them, and without them a round is quicker. */
bool bSoundsThere_ = false;

bool HasAsset_(const FString& Path)
{
	if (bSoundsThere_ && Path.StartsWith(TEXT("/Game/Art/Sound/"))) return true;
	// Cars, drivers, maps, tower parts, and crowd LOD0 meshes exist in the harness even without imported .uasset files so
	// FCarModel::Ready(), UProfile::InGame("Driver", ...), ADriveMap::Exists(), Bump() solids, FTowerAct::Copy(), and ACrowd::Setup() (Kinds) match the real game.
	if (Path.StartsWith(TEXT("/Game/Art/Towers/")) && !Path.StartsWith(TEXT("/Game/Art/Towers/Bases/"))) return true;
	if (Path.StartsWith(TEXT("/Game/Art/Crowd/")) && Path.EndsWith(TEXT("_0"))) return true;
	// A longer version of a race is a level of its own, and only some tracks have one: those that the game packs.
	if (Path.StartsWith(TEXT("/Game/Maps/")) && Path.EndsWith(TEXT("Long")))
	{
		static const std::string Packed = [] { std::string B; FHarnessFiles::Read(FHarnessFiles::Project + "/Config/DefaultGame.ini", B); return B; }();
		return Packed.find("\"" + ToUtf8(*Path) + "\"") != std::string::npos;
	}
#if defined(WB_PLAYABLE)
	if (Path.StartsWith(TEXT("/Game/Art/Props/")) || Path.StartsWith(TEXT("/Game/Art/Items/")) || Path.StartsWith(TEXT("/Game/Art/Sound/"))) return true;
#endif
	if (Path.StartsWith(TEXT("/Game/Maps/"))) return true;
	if (Path == TEXT("/Game/Art/Driver/Driver") || (Path.StartsWith(TEXT("/Game/Art/Drivers/")) && Path.EndsWith(TEXT("/Driver")))) return true;
	if (Path == TEXT("/Game/Art/Car/Body") || (Path.StartsWith(TEXT("/Game/Art/Cars/")) && Path.EndsWith(TEXT("/Body")))) return true;
	if (Path.StartsWith(TEXT("/Game/Art/Screens/"))) return FSlateTape::Pictures.count(ToUtf8(*FPaths::GetCleanFilename(Path))) > 0;
	return false;
}

