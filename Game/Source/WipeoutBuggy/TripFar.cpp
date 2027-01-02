#include "TripFar.h"

#include "Async/Async.h"
#include "ProceduralMeshComponent.h"
#include "TripSettings.h"

namespace
{
	/** Half a tile from point to point, in cm, and so many to each side: a little over a kilometre and a half. */
	constexpr double GridStep = 4800.;
	constexpr int32 GridSide = 33, GridRow = 2 * GridSide + 1;
	/** From here on it bends down, in cm from the middle, so its edge never stands against the sky. */
	constexpr double BendFar = 115000., EndFar = 155000.;
}

FTripFar::FSheet FTripFar::Make(const FEndlessLand& Land, const FVector2D& Middle, int32 Hole)
{
	FSheet S;
	S.Middle = Middle;
	// Points lie on the edges and in the middle of tiles. The first ring inside the real land is there too, lower, so no gap opens between the two.
	const int32 Free = Hole * 2 + 1;
	TArray<float> High;
	High.SetNumUninitialized((GridRow + 2) * (GridRow + 2));
	const auto At = [&](int32 X, int32 Y) { return Middle + FVector2D((X - GridSide) * GridStep, (Y - GridSide) * GridStep); };
	const auto Inside = [&](int32 X, int32 Y, int32 By) { return FMath::Max(FMath::Abs(X - GridSide), FMath::Abs(Y - GridSide)) < Free - By; };
	for (int32 Y = -1; Y <= GridRow; ++Y) for (int32 X = -1; X <= GridRow; ++X) High[(Y + 1) * (GridRow + 2) + X + 1] = Inside(X, Y, 3) ? 0.f : Land.Height(At(X, Y));
	const auto H = [&](int32 X, int32 Y) { return High[(Y + 1) * (GridRow + 2) + X + 1]; };
	TArray<int32> Number;
	Number.Init(INDEX_NONE, GridRow * GridRow);
	for (int32 Y = 0; Y < GridRow; ++Y) for (int32 X = 0; X < GridRow; ++X)
	{
		if (Inside(X, Y, 2)) continue;
		const FVector2D P = At(X, Y), Off = P - Middle;
		const FLandMix Mix = Land.MixAt(P);
		const FLandZone& Z = Land.AllZones()[Mix.Main];
		float Z0 = H(X, Y);
		const FVector Up = FVector(H(X - 1, Y) - H(X + 1, Y), H(X, Y - 1) - H(X, Y + 1), GridStep * 2.).GetSafeNormal();
		FLandLook L = Land.LookAt(Mix, P, Z0, Up);
		FLinearColor C = Land.Paint(Mix, P, Z0, Up, true);
		// Roads are narrower than these triangles. Lakes and the sea lie on top as plain colour.
		L.Piste.X = 90.;
		if (const float Pool = Land.PoolShare(P, Mix, Z0); Pool > .25f)
		{
			C = FMath::Lerp(C, Z.Water * .8f, FMath::Min(Pool * 1.5f, 1.f));
			Z0 = FMath::Max(Z0, Land.WaterAt(P, Mix, Z0)); L.Own = 0.f;
		}
		FColor Dye = C.ToFColorSRGB();
		Dye.A = uint8(FMath::Clamp(L.Own * 255.f, 0.f, 255.f));
		const double Far = Off.Size(), Down = FMath::Clamp((Far - BendFar) / (EndFar - BendFar), 0., 1.);
		const int32 Ring = FMath::Max(FMath::Abs(X - GridSide), FMath::Abs(Y - GridSide)) - Free;
		Z0 -= (Ring < 0 ? 900.f : Ring == 0 ? 220.f : 60.f) + float(4500. * Down * Down);
		Number[Y * GridRow + X] = S.Points.Num();
		S.Points.Add(FVector(Off.X, Off.Y, Z0)); S.Normals.Add(Up); S.Paint.Add(Dye);
		S.Look[0].Add(L.Piste); S.Look[1].Add(L.DesertMoon); S.Look[2].Add(L.SnowDeck); S.Look[3].Add(L.PoolAirport);
	}
	for (int32 Y = 0; Y + 1 < GridRow; ++Y) for (int32 X = 0; X + 1 < GridRow; ++X)
	{
		const int32 A = Number[Y * GridRow + X], B = Number[Y * GridRow + X + 1], C = Number[(Y + 1) * GridRow + X], D = Number[(Y + 1) * GridRow + X + 1];
		if (A == INDEX_NONE || B == INDEX_NONE || C == INDEX_NONE || D == INDEX_NONE) continue;
		if (FVector2D(X + .5 - GridSide, Y + .5 - GridSide).Size() * GridStep > EndFar) continue;
		S.Triangles.Append({ A, C, B, B, C, D });
	}
	return S;
}

void FTripFar::Follow(TSharedPtr<const FEndlessLand> Land, const FVector2D& Middle, int32 Hole, UMaterialInterface* Paint)
{
	UProceduralMeshComponent* C = Mesh.Get();
	if (!TripSettings::bHorizon) { if (C) C->SetVisibility(false); return; }
	Wanted = Middle;
	if (!C)
	{
		C = NewObject<UProceduralMeshComponent>(&Owner);
		C->SetMobility(EComponentMobility::Movable);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(false);
		C->RegisterComponent();
		Mesh = C;
	}
	if (C->GetMaterial(0) != Paint) C->SetMaterial(0, Paint);
	if (Job.IsValid() && Job.IsReady())
	{
		FSheet S = Job.Get();
		Job = TFuture<FSheet>();
		if (S.Middle == Making)
		{
			C->SetWorldLocation(FVector(S.Middle.X, S.Middle.Y, 0.));
			C->CreateMeshSection(0, S.Points, S.Triangles, S.Normals, S.Look[0], S.Look[1], S.Look[2], S.Look[3], S.Paint, {}, false);
			Shown = S.Middle;
		}
	}
	C->SetVisibility(Shown.X < 1e11);
	if (!Job.IsValid() && Shown != Wanted)
	{
		Making = Wanted;
		Job = Async(EAsyncExecution::ThreadPool, [Land, Middle, Hole] { return Make(*Land, Middle, Hole); });
	}
}

void FTripFar::Drop()
{
	// What the worker still makes of the old land is thrown away.
	Making = Shown = FVector2D(1e12, 1e12);
	Job = TFuture<FSheet>();
	if (UProceduralMeshComponent* C = Mesh.Get()) { C->ClearAllMeshSections(); C->SetVisibility(false); }
}
