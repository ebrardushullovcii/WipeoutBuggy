// Models the rules ask about. The harness has no pictures or sounds: whatever isn't here is missing, and the game already copes with art that isn't imported.
#include "CoreMinimal.h"
#include <map>

UObject* FindAsset_(const FString& Path, UClass* Want)
{
	static std::map<std::string, UObject*> Known; const std::string P = ToUtf8(*Path); if (const auto It = Known.find(P); It != Known.end()) return It->second;
	UObject*& Out = Known[P]; if (!Path.StartsWith(TEXT("/Engine/BasicShapes/")) || Path.Contains(TEXT("Material"))) return nullptr;
	UStaticMesh* M = NewObject<UStaticMesh>(nullptr, FName(*FPaths::GetExtension(Path))); M->Solid_ = std::make_shared<FSolid>();
	if (Path.Contains(TEXT("Sphere"))) M->Solid_->AddCapsule(FVector(), FVector(), 50); else if (Path.Contains(TEXT("Cylinder")) || Path.Contains(TEXT("Cone"))) { TArray<FVector> L; for (int32 i = 0; i < 16; ++i) { const double A = i * UE_DOUBLE_PI / 8; L.Add(FVector(50 * std::cos(A), 50 * std::sin(A), -50)); if (Path.Contains(TEXT("Cylinder"))) L.Add(FVector(50 * std::cos(A), 50 * std::sin(A), 50)); } if (Path.Contains(TEXT("Cone"))) L.Add(FVector(0, 0, 50)); M->Solid_->AddHull(L); }
	else if (Path.Contains(TEXT("Plane"))) { M->Box_ = FBox(FVector(-50, -50, 0), FVector(50, 50, 0)); M->Solid_ = nullptr; } else M->Solid_->AddBox(FVector(), FVector(50, 50, 50));
	return Out = M;
}
