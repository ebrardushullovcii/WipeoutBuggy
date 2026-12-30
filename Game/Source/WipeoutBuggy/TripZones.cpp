#include "EndlessLand.h"
#include "TripTables.h"

TArray<FLandZone> FEndlessLand::ReadZones(bool bPair)
{
	TArray<FLandZone> Result;
	TripTables::Read(TEXT("trip_zones.csv"), [&](const FDataRow& R)
	{
		if (bPair && Result.Num() == 2) return;
		auto Color = [](const FString& Hex)
		{
			return FLinearColor::FromSRGBColor(FColor::FromHex(Hex));
		};
		FLandZone& Z = Result.AddDefaulted_GetRef();
		Z.Name = R.Name("Name"); Z.DisplayName = R.Text("DisplayName");
		Z.Base = R.Num("Base"); Z.Hills = R.Num("Hills"); Z.HillSize = R.Num("HillSize");
		Z.Dunes = R.Num("Dunes"); Z.DuneSize = R.Num("DuneSize");
		Z.Craters = R.Num("Craters"); Z.CraterSize = R.Num("CraterSize");
		Z.Low = Color(R.Text("Low")); Z.High = Color(R.Text("High")); Z.Steep = Color(R.Text("Steep"));
		Z.Surface = R.Int("Surface"); Z.AirGravity = R.Num("AirGravity"); Z.Grip = R.Num("Grip");
		Z.Scenery = R.Text("Scenery"); Z.Size = R.Num("Size");
	});
	return Result;
}
