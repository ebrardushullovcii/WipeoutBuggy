#include "SpeedPieces.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkinnedMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "FxStrips.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PuffField.h"
#include "Rendering/SkeletalMeshLODRenderData.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "SpeedSwitches.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"
#include "ViewCull.h"
#include "GameFramework/WorldSettings.h"

bool FSpeedPieces::Wanted()
{
	static const bool bWanted = FParse::Param(FCommandLine::Get(), TEXT("SpeedPieces"));
	return bWanted;
}

void FSpeedPieces::Begin() { Rows.Reset(); Frames = Samples = 0; }

void FSpeedPieces::Picture(UWorld* World, const FString& Shot)
{
	FString Keys;
	TArray<FString> List;
	if (FParse::Value(FCommandLine::Get(), TEXT("SpeedPair="), Keys)) Keys.ParseIntoArray(List, TEXT("+"));
	if (List.IsEmpty()) { if (Frames == 20) FScreenshotRequest::RequestScreenshot(Shot + TEXT(".png"), false, false); return; }
	// The world stands still, so nothing but the switch is different.
	constexpr int32 Settle = 4;
	World->GetWorldSettings()->SetTimeDilation(0.0001f);
	const int32 Step = (Frames - 20) / Settle, Key = Step / 2, Choice = Step % 2, Part = (Frames - 20) % Settle;
	if (!List.IsValidIndex(Key)) { FPlatformMisc::RequestExit(false); return; }
	for (FSpeedSwitch& Sw : FSpeedSwitches::All())
		if (Sw.Key == *List[Key])
		{
			if (Part == 0) FSpeedSwitches::Set(Sw, Choice);
			if (Part == Settle - 1) FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s-%s-%d.png"), *Shot, *List[Key], Choice), false, false);
		}
}

void FSpeedPieces::Sample(UWorld* World)
{
	FString Shot;
	if (Frames >= 20 && World && FParse::Value(FCommandLine::Get(), TEXT("SpeedPicture="), Shot)) Picture(World, FPaths::ChangeExtension(Shot, TEXT("")));
	if (Frames++ % 10 || !World) return;
	++Samples;
	const FViewCull& View = FViewCull::Current(World);
	constexpr double High = 1080.0;
	for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
	{
		const UStaticMeshComponent* C = *It;
		const UStaticMesh* M = C->GetStaticMesh();
		if (C->GetWorld() != World || !C->IsRegistered() || !C->IsVisible() || !M || M->HasValidNaniteData()) continue;
		const int32 Levels = FMath::Max(M->GetNumLODs(), 1);
		const FBoxSphereBounds Box = M->GetBounds();
		FRow* Row = nullptr;
		const bool bGroup = C->IsA<UInstancedStaticMeshComponent>();
		const auto One = [&](const FTransform& At)
		{
			const double Scale = At.GetScale3D().GetAbsMax();
			if (Scale < 0.001 || At.GetLocation().Z < -50000.0) return;
			const FVector Middle = At.TransformPosition(Box.Origin);
			const double Radius = Box.SphereRadius * Scale;
			const bool bSeen = View.InFrustum(Middle, float(Radius));
			if (!bSeen && !C->CastShadow) return;
			const double Far = FMath::Max(FVector::Dist(Middle, View.Eye), 1.0);
			// The same rule as Unreal's: a model's size is its share of half the picture's height.
			// In a group the card picks the level for every instance by itself (r.InstancedStaticMeshes.GpuLod), and it takes the corner of the box for the radius.
			const double Size = (bGroup ? Box.BoxExtent.Length() * Scale : Radius) * 2.0 / (Far * FMath::Max(View.TanH, 0.01));
			int32 Lod = 0;
			if (const FStaticMeshRenderData* Data = M->GetRenderData()) while (Lod + 1 < Levels && Size < Data->ScreenSize[Lod + 1].GetValue()) ++Lod;
			if (C->ForcedLodModel > 0) Lod = FMath::Min(C->ForcedLodModel, Levels) - 1; // F1 can say which one
			if (!Row)
			{
				Row = &Rows.FindOrAdd(C->IsA<UPuffField>() && C->GetOwner() ? M->GetName() + TEXT(" ") + C->GetOwner()->GetClass()->GetName() + TEXT(" ") + C->GetName() : M->GetName()); // puffs belong to the car, the sea or a fight
				if (Row->Kind.IsEmpty())
				{
					const FString Path = M->GetPathName();
					Row->Kind = C->IsA<UPuffField>() ? TEXT("puffs") : C->GetOwner() && C->GetOwner()->IsA<AFxStrips>() ? TEXT("strips") : C->GetOwner() && C->GetOwner()->IsA<AFxField>() ? TEXT("effects")
						: Path.Contains(TEXT("/Props/")) || Path.Contains(TEXT("/Items/")) ? TEXT("weapons") : Path.Contains(TEXT("/Crowd/")) ? TEXT("crowd") : Path.Contains(TEXT("Tower")) || Path.Contains(TEXT("/Merged/")) ? TEXT("towers") : TEXT("rest");
					Row->Triangles = M->GetNumTriangles(0);
					Row->Sections = M->GetNumSections(0);
				}
			}
			const double Tris = M->GetNumTriangles(Lod);
			if (C->CastShadow) Row->Shadow += Tris;
			if (!bSeen) return;
			Row->Shown += 1.0;
			Row->Drawn += Tris;
			// The outline of an egg that fills the model's box, seen from the camera
			const FVector Half = Box.BoxExtent * At.GetScale3D().GetAbs(), Way = At.GetRotation().UnrotateVector((Middle - View.Eye) / Far);
			const double Outline = PI * FVector(Half.Y * Half.Z * Way.X, Half.X * Half.Z * Way.Y, Half.X * Half.Y * Way.Z).Size();
			Row->Pixels += FMath::Min(Outline * FMath::Square(High * 0.5 / (Far * FMath::Max(View.TanV, 0.01))), High * High * 16.0 / 9.0);
		};
		if (const UInstancedStaticMeshComponent* Many = Cast<UInstancedStaticMeshComponent>(C))
		{
			FTransform At;
			for (int32 i = 0; i < Many->GetInstanceCount(); ++i) if (Many->GetInstanceTransform(i, At, true)) One(At);
		}
		else One(C->GetComponentTransform());
	}
	// Drivers, riders and whatever else bends
	for (TObjectIterator<USkinnedMeshComponent> It; It; ++It)
	{
		const USkinnedMeshComponent* C = *It;
		const USkinnedAsset* M = C->GetWorld() == World && C->IsRegistered() && C->IsVisible() ? C->GetSkinnedAsset() : nullptr;
		const FSkeletalMeshRenderData* Data = M ? M->GetResourceForRendering() : nullptr;
		if (!Data || Data->LODRenderData.IsEmpty()) continue;
		const FBoxSphereBounds& Box = C->Bounds;
		const bool bSeen = View.InFrustum(Box.Origin, float(Box.SphereRadius));
		if (!bSeen && !C->CastShadow) continue;
		const double Far = FMath::Max(FVector::Dist(Box.Origin, View.Eye), 1.0), Size = Box.SphereRadius * 2.0 / (Far * FMath::Max(View.TanH, 0.01));
		int32 Lod = 0;
		while (Lod + 1 < Data->LODRenderData.Num() && M->GetLODInfo(Lod + 1) && Size < M->GetLODInfo(Lod + 1)->ScreenSize.GetValue()) ++Lod;
		if (C->GetForcedLOD() > 0) Lod = FMath::Min(C->GetForcedLOD(), Data->LODRenderData.Num()) - 1;
		FRow& Row = Rows.FindOrAdd(M->GetOuter()->GetName().Replace(TEXT("/Game/Art/"), TEXT("")));
		if (Row.Kind.IsEmpty()) { Row.Kind = TEXT("people"); Row.Triangles = Data->LODRenderData[0].GetTotalFaces(); Row.Sections = Data->LODRenderData[0].RenderSections.Num(); }
		const double Tris = Data->LODRenderData[Lod].GetTotalFaces();
		if (C->CastShadow) Row.Shadow += Tris;
		if (!bSeen) continue;
		Row.Shown += 1.0;
		Row.Drawn += Tris;
		Row.Pixels += FMath::Min(PI * FMath::Square(Box.SphereRadius * High * 0.5 / (Far * FMath::Max(View.TanV, 0.01))), High * High * 16.0 / 9.0);
	}
}

void FSpeedPieces::End(const FString& Tag, const FString& Scene)
{
	if (!Samples) return;
	TArray<TPair<FString, FRow>> List;
	for (const auto& R : Rows) if (R.Value.Drawn > 0. || R.Value.Shadow > 0.) List.Emplace(R.Key, R.Value);
	List.Sort([](const TPair<FString, FRow>& A, const TPair<FString, FRow>& B) { return A.Value.Drawn > B.Value.Drawn; });
	const double Inv = 1.0 / Samples;
	double Seen = 0., InShadow = 0.;
	TMap<FString, double> Kinds;
	TArray<FString> Lines = { TEXT("Model,Kind,TrianglesEach,Materials,Shown,Triangles,ShadowTriangles,Pixels1080p,PixelsPerTriangle") };
	for (const auto& L : List)
	{
		const FRow& R = L.Value;
		Seen += R.Drawn * Inv; InShadow += R.Shadow * Inv; Kinds.FindOrAdd(R.Kind) += R.Drawn * Inv;
		Lines.Add(FString::Printf(TEXT("%s,%s,%d,%d,%.1f,%.0f,%.0f,%.0f,%.2f"), *L.Key, *R.Kind, R.Triangles, R.Sections, R.Shown * Inv, R.Drawn * Inv, R.Shadow * Inv, R.Pixels * Inv, R.Drawn > 0. ? R.Pixels / R.Drawn : 0.));
	}
	const FString File = FPaths::ProjectSavedDir() / TEXT("SpeedTests") / FString::Printf(TEXT("%s-%s-pieces.csv"), *Tag, *Scene);
	FFileHelper::SaveStringArrayToFile(Lines, *File);
	FString Parts;
	Kinds.ValueSort([](double A, double B) { return A > B; });
	for (const auto& K : Kinds) Parts += FString::Printf(TEXT(", %s %.0f"), *K.Key, K.Value);
	UE_LOG(LogTemp, Display, TEXT("SpeedPieces %s: %.0f triangles seen, %.0f with shadows%s"), *Scene, Seen, InShadow, *Parts);
}
