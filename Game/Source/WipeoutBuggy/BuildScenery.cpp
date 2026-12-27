// Scenery that looks right from the road but ends beyond the playing surface.
#include "RoundScreens.h"
#include "Components/StaticMeshComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "Framework/Application/SlateApplication.h"
#include "MapActors.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Crowd.h"
#include "TuneMenu.h"

namespace
{
	// The Moon's four landings stand 14 to 18 m up. Using the low outer plain
	// projects the north edge down across the start of Forehead Road.
	float MoonHazeHeight = 15.f;
	FTunePageMaker MoonEdge(TEXT("Build view"), 42, [](FTunePage& P, UTunePanel&)
	{
		P.Number(TEXT("Height of the haze around Moon Beach"), TEXT("m"), "MoonBuildHaze", 1, -8, 30, 0,
			[] { return MoonHazeHeight; }, [](double V) { MoonHazeHeight = V; }).Starts(15);
	});
}

void SRoundScreens::BuildSky(bool bOpen)
{
	for (auto& Weak : HiddenSky) if (UStaticMeshComponent* Mesh = Weak.Get()) Mesh->SetHiddenInGame(false);
	HiddenSky.Reset();
	for (auto& Weak : BuildHaze) if (auto* Fog = Weak.Get()) Fog->SetVisibility(true);
	BuildHaze.Reset();
	if (!bOpen || !Round) return;
	// The sea haze starts 90 m away on Coast. From the build camera almost the whole
	// island is behind it. Leave every map's density, color and weather settings alone.
	if (bClearHaze) for (TActorIterator<AExponentialHeightFog> It(Round->GetWorld()); It; ++It)
	{
		if (auto* Fog = It->GetComponent(); Fog && Fog->IsVisible())
		{
			BuildHaze.Add(Fog);
			Fog->SetVisibility(false);
		}
	}
	if (!bClearSky) return;
	// The map batches the distant clouds as instances. Use HiddenInGame so visibility
	// changes by a map's own F1 page and the finale's wave survive the pause.
	for (TActorIterator<AActor> It(Round->GetWorld()); It; ++It)
	{
		It->ForEachComponent<UStaticMeshComponent>(false, [this](UStaticMeshComponent* Mesh)
		{
			if (!Mesh->GetStaticMesh() || !Mesh->IsVisible() || Mesh->bHiddenInGame) return;
			const FString Name = Mesh->GetStaticMesh()->GetName();
			if (Name.StartsWith(TEXT("Cumulus_")) || Name.StartsWith(TEXT("Cloud_")) ||
				Name.StartsWith(TEXT("Evening_cloud_")) || Name.StartsWith(TEXT("Winter_cloud_")) ||
				Name == TEXT("Fin_GreatWave") || Name.StartsWith(TEXT("Ultimate_wave")))
			{
				HiddenSky.Add(Mesh);
				Mesh->SetHiddenInGame(true);
			}
		});
	}
}

void SRoundScreens::MapEdge(const Sign::FPainter& P) const
{
	if (EdgeStrength <= 0.f || !Owner.IsValid() || !Owner->PlayerCameraManager) return;
	const FName Map = Round->Map().Name;
	// On the islands the sea already carries on to the edge of the picture.
	if (Map == "Coast" || Map == "Ship") return;
	const FWalkGrid& Grid = Round->Crowd()->Grid;
	if (!Grid.IsLoaded()) return;
	const float High = Owner->PlayerCameraManager->GetCameraLocation().Z;
	const float Fade = FMath::Clamp((High - 35000.f) / 24000.f, 0.f, 1.f) * EdgeStrength * .01f;
	if (Fade <= 0.f) return;

	// One strip of mist follows the ground in world space. Its uneven inner edge
	// feathers into the map, the outside replaces the stretched horizon scenery.
	const FVector2f Half(Grid.Width() * Grid.CellSize() * .5f, Grid.Height() * Grid.CellSize() * .5f);
	const FVector2f Centre(Grid.OriginX() + Half.X, -Grid.OriginY() - Half.Y);
	const float Height = Map == "Dam" ? 2000.f : Map == "Ski" ? 3000.f : Map == "Moon" ? MoonHazeHeight * 100.f : 800.f;
	FVector2f Middle;
	if (!Project(FVector(Centre.X, Centre.Y, Height), Middle)) return;
	const FLinearColor Light = Sign::Hex(Map == "Dam" ? 0x8AC3C4 : Map == "Ski" ? 0xD8EFF8 : Map == "Moon" ? 0x696897 :
		Map == "Redwater" ? 0xDFA77E : Map == "Corn" ? 0xB7C887 : 0xA8C6C4);
	const FLinearColor Deep = Sign::Hex(Map == "Dam" ? 0x295978 : Map == "Ski" ? 0x668CB4 : Map == "Moon" ? 0x161934 :
		Map == "Redwater" ? 0x884F4C : Map == "Corn" ? 0x496D64 : 0x42738B);
	const FSlateRenderTransform& Transform = P.Geo.GetAccumulatedRenderTransform();
	const FSlateResourceHandle White = FSlateApplication::Get().GetRenderer()->GetResourceHandle(*FCoreStyle::Get().GetBrush("WhiteBrush"));
	TArray<FSlateVertex> Vertices;
	TArray<SlateIndex> Indices;
	struct FBand { float Radius, Opacity, Shade; };
	constexpr FBand Bands[] = { { .74f, 0.f, 0.f }, { .84f, .12f, 0.f }, { .91f, .54f, .03f },
		{ .96f, 1.f, .12f }, { 1.06f, 1.f, .28f }, { 1.24f, 1.f, .53f }, { 1.65f, 1.f, .79f }, { 2.3f, 1.f, .96f }, { 12.f, 1.f, 1.f } };
	constexpr int32 N = 128, Stride = UE_ARRAY_COUNT(Bands);
	Vertices.Reserve(N * Stride);
	Indices.Reserve(N * (Stride - 1) * 6);
	for (int32 I = 0; I < N; ++I)
	{
		const float A = I * 2.f * PI / N, X = FMath::Cos(A), Y = FMath::Sin(A);
		const float R = FMath::Pow(FMath::Pow(FMath::Abs(X), 6.f) + FMath::Pow(FMath::Abs(Y), 6.f), -1.f / 6.f);
		const float Wave = .017f * FMath::Sin(7.f * A) + .011f * FMath::Cos(13.f * A) + .006f * FMath::Sin(29.f * A);
		const FVector2f Point = Centre + FVector2f(X * Half.X, Y * Half.Y) * (R * (1.f + Wave));
		FVector2f Rim;
		if (!Project(FVector(Point.X, Point.Y, Height), Rim)) return;
		for (int32 J = 0; J < Stride; ++J)
		{
			const FBand& Band = Bands[J];
			const float Tone = FMath::Clamp(Band.Shade + .08f * Y + Wave, 0.f, 1.f);
			const FColor Color = FMath::Lerp(Light, Deep, Tone).CopyWithNewOpacity(Band.Opacity * Fade).ToFColor(true);
			const FVector2f At = Middle + (Rim - Middle) * Band.Radius;
			Vertices.Add(FSlateVertex::Make<ESlateVertexRounding::Disabled>(Transform, At, FVector2f(.5f, .5f), Color));
			if (J == 0) continue;
			const int32 L = I * Stride + J, Next = ((I + 1) % N) * Stride + J;
			Indices.Append({ SlateIndex(L - 1), SlateIndex(L), SlateIndex(Next), SlateIndex(L - 1), SlateIndex(Next), SlateIndex(Next - 1) });
		}
	}
	FSlateDrawElement::MakeCustomVerts(P.Out, ++P.Layer, White, Vertices, Indices, nullptr, 0, 0);
}
