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
		P.Switch(TEXT("Tower window: the camera steps back for big towers"), "TowerWindowFits", [] { return FTowerSize::bFit; }, [](bool b) { FTowerSize::bFit = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Tower window: how much of the picture a big tower may fill"), TEXT("%"), "TowerWindowFill", 5, 30, 100, 0, [] { return double(FTowerSize::Fill); }, [](double V) { FTowerSize::Fill = float(FMath::Clamp(V, 30.0, 100.0)); }).Starts(85).EveryCar();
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

void FTowerSize::View(FVector& Focus, float& Distance) const
{
	Focus = Foot + FVector(0, 0, OldUp);
	Distance = float(OldFar);
	if (!bFit || Height <= 0.) return;
	// The middle of a tall tower, and never lower than it was.
	const double Up = FMath::Max(OldUp, Height * .5);
	Focus.Z = Foot.Z + Up;
	// The picture is 50 degrees wide and 16:9. The tower's middle stands 30 % of the width beside the picture's middle, which leaves 20 % of the width up to the edge.
	const double Tan = FMath::Tan(FMath::DegreesToRadians(25.)), Part = FMath::Clamp(Fill, 30.f, 100.f) / 100.;
	double Far = OldFar;
	for (int32 Try = 0; Try < 100; ++Try) // in small steps, so it stops at the first distance that fits
	{
		// How steeply the camera looks down from this far, the same as ARoundController does it. The menu test for the tower window checks the two against each other.
		const double Close = FMath::Clamp((11500. - Far) / 7300., 0., 1.);
		const double Pitch = FMath::DegreesToRadians(FMath::Lerp(FMath::GetMappedRangeValueClamped(FVector2D(11500., 30000.), FVector2D(58., 64.), Far), 24., Close));
		const double Sin = FMath::Sin(Pitch), Cos = FMath::Cos(Pitch);
		// The eight corners of the room the tower takes up, seen from the camera: how far in front of it, and how far up and sideways in the picture.
		double Most = 0.;
		for (const double Along : { -Reach, Reach }) for (const double High : { -Up, Height - Up })
		{
			const double Depth = FMath::Max(Far + Along * Cos - High * Sin, 1.);
			Most = FMath::Max(Most, FMath::Abs(High * Cos + Along * Sin) / (Depth * Tan * 9. / 16. * Part));
			Most = FMath::Max(Most, Reach / (Depth * Tan * .4 * Part));
			// The top of a tall tower is nearer to the camera, and what is nearer also lies farther out. It stays a little off the edge.
			Most = FMath::Max(Most, Reach / FMath::Max((Depth * .97 - Far * .6) * Tan, 1.));
		}
		if (Most <= 1.001) break;
		Far *= FMath::Min(Most, 1.03);
	}
	Distance = float(Far);
}
