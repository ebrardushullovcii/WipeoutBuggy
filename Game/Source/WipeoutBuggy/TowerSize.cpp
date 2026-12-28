#include "TowerSize.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameData.h"
#include "MergedArt.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TuneMenu.h"

namespace
{
	static FTunePageMaker Window(TEXT("Round"), 40, [](FTunePage& P, UTunePanel&)
	{
		P.Switch(TEXT("Tower window: the camera steps back for big towers"), "TowerWindowFits", [] { return FTowerSize::bFit; }, [](bool b) { FTowerSize::bFit = b; }).Starts(1).EveryCar().Looks();
		P.Number(TEXT("Tower window: how much of the picture a big tower may fill"), TEXT("%"), "TowerWindowFill", 5, 30, 100, 0, [] { return double(FTowerSize::Fill); }, [](double V) { FTowerSize::Fill = float(FMath::Clamp(V, 30.0, 100.0)); }).Starts(85).EveryCar().Looks();
	});
}

FTowerSize FTowerSize::Of(const ARoundGame& Round, const ATowerActor& Tower)
{
	const ATowerActor* Seen = &Tower;
	FBox Box(ForceInit);
	// A merged tower is one model over both of its towers.
	if (const ATowerActor* Whole = MergedTowers::Whole(Round, Tower); Whole && Whole->Info && FMergedArt::Box(Whole->Info->Name, Box))
	{
		Seen = Whole;
		// Measured before it is turned, because a box around a turned box is too big. A tower only turns around its foot, so that changes nothing else.
		Box = Box.ShiftBy(Whole->GetActorLocation());
	}
	else if (Tower.Pieces.Num())
	{
		for (int32 i = 0; i < Tower.Pieces.Num(); ++i) if (Tower.IsPieceVisible(i) && Tower.Pieces[i].Mesh) Box += Tower.Pieces[i].Mesh->GetBoundingBox().TransformBy(Tower.PieceWorldTransform(i));
	}
	else Tower.ForEachComponent<UStaticMeshComponent>(false, [&Box](const UStaticMeshComponent* M) { if (M->IsVisible() && M->GetStaticMesh()) Box += M->Bounds.GetBox(); });
	FTowerSize Size;
	Size.Foot = Seen->GetActorLocation();
	if (!Box.IsValid) return Size;
	Size.Height = FMath::Max(Box.Max.Z - Size.Foot.Z, 0.);
	// Its farthest corner, so the number stays the same while the tower turns to aim.
	for (const double X : { Box.Min.X, Box.Max.X }) for (const double Y : { Box.Min.Y, Box.Max.Y }) Size.Reach = FMath::Max(Size.Reach, FVector2D(X - Size.Foot.X, Y - Size.Foot.Y).Size());
	return Size;
}
