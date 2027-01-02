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
		Z.Top = Color(R.Text("Top")); Z.TopFrom = R.Num("TopFrom");
		Z.Spot = Color(R.Text("Spot")); Z.SpotShare = R.Num("SpotShare"); Z.Rare = Color(R.Text("Rare")); Z.RareShare = R.Num("RareShare");
		Z.Mesas = R.Num("Mesas"); Z.MesaSize = R.Num("MesaSize");
		Z.Channels = R.Num("Channels"); Z.ChannelSize = R.Num("ChannelSize");
		Z.Kickers = R.Num("Kickers"); Z.KickerSize = R.Num("KickerSize");
		Z.Pool = R.Num("Pool"); Z.PoolGrip = R.Num("PoolGrip"); Z.Water = Color(R.Text("Water"));
		static const FName Patterns[] = { "Plain", "Strata", "Planks", "Airfield", "Fields", "Pistes", "Park", "City", "Nap" };
		for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Patterns)); ++i) if (R.Name("Pattern") == Patterns[i]) Z.Pattern = ELandPattern(i);
		TArray<FString> Fits;
		R.Text("Fits").ParseIntoArray(Fits, TEXT("|"));
		for (const FString& F : Fits) Z.Fits.Add(FName(*F));
		Z.Surface = R.Int("Surface"); Z.AirGravity = R.Num("AirGravity"); Z.Grip = R.Num("Grip");
	});
	TripTables::Read(TEXT("trip_roads.csv"), [&](const FDataRow& R)
	{
		FLandZone* Z = Result.FindByPredicate([&](const FLandZone& Known) { return Known.Name == R.Name("Name"); });
		if (!Z) return;
		Z->RoadPale = R.Num("Pale"); Z->OffRoad = R.Num("OffRoad"); Z->OnRoad = R.Num("OnRoad"); Z->RoadBoost = R.Num("Boost"); Z->Banks = R.Num("Banks");
	});
	static const FName Forms[] = { "Flat", "Hill", "Crater", "Ring", "Jump", "Canyon", "Island", "Dam" };
	TripTables::Read(TEXT("trip_yards.csv"), [&](const FDataRow& R)
	{
		FLandZone* Z = Result.FindByPredicate([&](const FLandZone& Known) { return Known.Name == R.Name("Zone"); });
		if (!Z) return;
		FLandYard& Y = Z->Yards.AddDefaulted_GetRef();
		Y.Sight = R.Name("Sight"); Y.High = R.Num("High");
		for (int32 i = 0; i < int32(UE_ARRAY_COUNT(Forms)); ++i) if (R.Name("Form") == Forms[i]) Y.Form = EYardForm(i);
	});
	return Result;
}
