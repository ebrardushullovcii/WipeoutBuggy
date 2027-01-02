// Long drives along the roads of every land, looked at instead of driven: no bare stretch, not the same thing over and over, nothing solid on a road, nothing that floats. play tripmore <repo> scene
#include "TripMore.h"
#include "EndlessLand.h"
#include "TripGround.h"
#include "TripScenery.h"

static FTripMore Scene("scene", [](FTripCheck& Say)
{
	ARoadTrip* T = Say.Open(9); if (!T) { Say(false, "a trip opens"); return; }
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	for (int32 Zone = 0; Zone < T->Land->AllZones().Num(); ++Zone)
	{
		T->Visit(Zone); const FEndlessLand& Land = *T->Land; const FLandScenery& Things = T->Ground->Scenery(); const auto& Models = Things.Models(); const std::string Name = Str(Land.AllZones()[Zone].DisplayName);
		TMap<FIntPoint, TArray<FLandThing>> Tiles;
		const auto Around = [&](const FVector2D& P, double Far, TFunctionRef<void(const FLandThing&, double)> Do)
		{
			const FIntPoint K(FMath::FloorToInt32(P.X / FLandScenery::Tile), FMath::FloorToInt32(P.Y / FLandScenery::Tile));
			for (int32 Y = -1; Y <= 1; ++Y) for (int32 X = -1; X <= 1; ++X) { const FIntPoint Q = K + FIntPoint(X, Y); TArray<FLandThing>* Of = Tiles.Find(Q); if (!Of) { Things.OnTile(Q, 1.f, Tiles.Add(Q)); Of = Tiles.Find(Q); } for (const FLandThing& One : *Of) { const double D = (FVector2D(One.At) - P).Size(); if (D < Far) Do(One, D); } }
		};
		int32 Spots = 0, Bare = 0, Same = 0, Run = 0, Worst = 0; double Sum = 0., Kinds = 0.; FVector2D P(Land.Start().GetLocation()); float Yaw = 0.f; FVector2D WorstAt = P;
		TSet<int32> Blocks; std::string Blocking; FVector2D Go(0., 1.);
		for (int i = 0; i < 400; ++i)
		{
			P += Go * 2500.; FVector2D Q = P; if (Land.ToRoad(Q, 0., Yaw)) { P = Q; const FVector2D Along = FVector2D(1., 0.).GetRotated(Yaw); Go = (Along | Go) > 0. ? Along : Along * -1.; }
			if (Land.ZoneAt(P).Name != Land.AllZones()[Zone].Name) continue;
			int32 Many = 0; TMap<int32, int32> Of; ++Spots;
			Around(P, 6500., [&](const FLandThing& One, double D)
			{
				const FLandModel& M = Models[One.Model]; if (M.Kind == FLandModel::EKind::Tuft || M.Kind == FLandModel::EKind::Field) return;
				++Many; ++Of.FindOrAdd(One.Model);
				if (M.Solid > 0.f && M.PostX == 0.f && M.PostY == 0.f && FMath::Abs(Land.RoadAt(FVector2D(One.At))) < M.Solid + 4.) { if (!Blocks.Contains(One.Model)) { Blocks.Add(One.Model); char B[120]; std::snprintf(B, sizeof B, " %s (%.0f m wide, %.0f m from the middle)", Str(M.Name.ToString()).c_str(), M.Solid * 2, FMath::Abs(Land.RoadAt(FVector2D(One.At)))); Blocking += B; } }
			});
			Sum += Many; Kinds += Of.Num(); if (Many < 6) { ++Bare; if (++Run > Worst) { Worst = Run; WorstAt = P; } } else Run = 0;
			int32 Top = 0; for (const auto& Pair : Of) Top = FMath::Max(Top, Pair.Value); Same += Many > 8 && Top > Many * .7;
		}
		int32 Floating = 0, Checked = 0; double High = 0.; FName Who;
		for (const auto& Pair : Tiles) for (const FLandThing& One : Pair.Value)
		{
			const FLandModel& M = Models[One.Model]; if (M.Solid <= 0.f) continue; ++Checked; const double R = M.Solid * 70.; double Low = 1e9; for (int a = 0; a < 8; ++a) Low = FMath::Min(Low, double(Land.Height(FVector2D(One.At) + FVector2D(R, 0.).GetRotated(a * 45.))));
			const double Gap = One.At.Z - M.Sink * 100. - Low; if (Gap > 130.) { ++Floating; if (Gap > High) { High = Gap; Who = M.Name; } }
		}
		char B[500]; std::snprintf(B, sizeof B, "%s: %d spots of 25 m, %.0f things of %.1f kinds around each, %d bare (at most %d in a row, near %.0f, %.0f), %d with one kind nearly alone", Name.c_str(), Spots, Sum / FMath::Max(Spots, 1), Kinds / FMath::Max(Spots, 1), Bare, Worst, WorstAt.X / 100., WorstAt.Y / 100., Same);
		Say(Spots > 100 && Worst <= 4 && Bare < Spots * .12 && Same < Spots * .1, B);
		std::snprintf(B, sizeof B, "%s: %s%s", Name.c_str(), Blocks.IsEmpty() ? "nothing solid stands on a road" : "these stand on a road:", Blocking.c_str()); Say(Blocks.IsEmpty(), B);
		std::snprintf(B, sizeof B, "%s: %d of %d solid things float on one side%s%s%s", Name.c_str(), Floating, Checked, Floating ? ", the worst is " : "", Floating ? Str(Who.ToString()).c_str() : "", Floating ? (" by " + std::to_string(int(High)) + " cm").c_str() : ""); Say(Floating <= Checked / 50, B);
	}
});
