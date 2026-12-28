#include "DriveLog.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "GameData.h"
#include "LootField.h"
#include "Misc/FileHelper.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TowerActor.h"

namespace
{
	double NumOf(const TSharedPtr<FJsonObject>& O, const TCHAR* Field) { double V = 0.; return O && O->TryGetNumberField(Field, V) ? V : 0.; }
	/** The log has metres with north up, the game centimetres with south up. */
	FVector2f PlaceOf(double X, double Y) { return FVector2f(float(X * 100.), float(Y * -100.)); }
}

bool FDriveLog::Load(const FString& File)
{
	TArray<FString> Lines;
	if (!FFileHelper::LoadFileToStringArray(Lines, *File)) return false;
	TMap<int32, float> Began;
	TArray<TSharedPtr<FJsonObject>> All;
	for (const FString& Text : Lines)
	{
		TSharedPtr<FJsonObject> O;
		const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
		if (!FJsonSerializer::Deserialize(Reader, O) || !O) continue;
		All.Add(O);
		const TArray<TSharedPtr<FJsonValue>>* Path = nullptr;
		if (!O->TryGetArrayField(TEXT("path"), Path) || !Path || Path->IsEmpty()) continue;
		const int32 Wave = FMath::RoundToInt32(NumOf(O, TEXT("wave")));
		TArray<FVector2f>& Way = Waves.FindOrAdd(Wave);
		for (const TSharedPtr<FJsonValue>& One : *Path)
		{
			const TArray<TSharedPtr<FJsonValue>>& P = One->AsArray();
			if (P.Num() < 3) continue;
			if (Way.IsEmpty()) Began.Add(Wave, float(P[0]->AsNumber()));
			Way.Add(PlaceOf(P[1]->AsNumber(), P[2]->AsNumber()));
		}
	}
	for (const TSharedPtr<FJsonObject>& O : All)
	{
		FString What, Tower;
		if (!O->TryGetStringField(TEXT("what"), What) || (What != TEXT("built") && What != TEXT("upgraded") && What != TEXT("chest"))) continue;
		FEvent E;
		E.Wave = FMath::RoundToInt32(NumOf(O, TEXT("wave")));
		E.Second = Began.Contains(E.Wave) ? FMath::Max(float(NumOf(O, TEXT("t"))) - Began[E.Wave], 0.f) : 0.f;
		if (What == TEXT("chest")) { if (!O->TryGetStringField(TEXT("took"), E.Took)) continue; }
		else
		{
			// "WaterCannon 0/3"
			if (!O->TryGetStringField(TEXT("tower"), Tower)) continue;
			FString Kind, Tiers, A, B;
			if (!Tower.Split(TEXT(" "), &Kind, &Tiers) || !Tiers.Split(TEXT("/"), &A, &B)) continue;
			E.Tower = FName(*Kind); E.A = FCString::Atoi(*A); E.B = FCString::Atoi(*B); E.bBuilt = What == TEXT("built");
			E.At = PlaceOf(NumOf(O, TEXT("tower_x")), NumOf(O, TEXT("tower_y")));
		}
		Events.Add(E);
	}
	UE_LOG(LogTemp, Display, TEXT("DriveLog: %d waves and %d things to build and carry"), Waves.Num(), Events.Num());
	return IsOn();
}

FVector2f FDriveLog::Way(int32 Wave, float Second) const
{
	const TArray<FVector2f>* W = Waves.Find(Wave);
	if (!W || W->IsEmpty()) return Here;
	const int32 Last = W->Num() - 1;
	if (!Last) return (*W)[0];
	float S = FMath::Fmod(FMath::Max(Second, 0.f), 2.f * Last);
	if (S > Last) S = 2.f * Last - S;
	const int32 i = FMath::Min(FMath::FloorToInt32(S), Last - 1);
	const float T = S - i;
	// A smooth curve through the seconds.
	const auto P = [W, Last](int32 k) { return (*W)[FMath::Clamp(k, 0, Last)]; };
	const FVector2f A = P(i - 1), B = P(i), C = P(i + 1), D = P(i + 2);
	return (B * 2.f + (C - A) * T + (A * 2.f - B * 5.f + C * 4.f - D) * (T * T) + (B * 3.f - A - C * 3.f + D) * (T * T * T)) * .5f;
}

void FDriveLog::Do(ARoundGame& Game, const FEvent& E) const
{
	if (!E.Took.IsEmpty())
	{
		FLoadout& Load = Game.Arms()->Load;
		TArray<FString> W;
		E.Took.ParseIntoArray(W, TEXT(" "));
		if (W.Num() >= 3 && W[1] == TEXT("merged")) { if (!Load.Merge(FName(*W[2]))) { UE_LOG(LogTemp, Warning, TEXT("DriveLog: %s didn't work"), *E.Took); } }
		else if (W.Num() >= 3 && W[2].IsNumeric()) Load.Give(FName(*W[1]), FCString::Atoi(*W[2]));
		else return; // new cards, or one thrown out
		Game.Arms()->Refresh();
		return;
	}
	const int32 Had = Game.Xp;
	Game.Xp = 1000000;
	ATowerActor* T = nullptr;
	for (ATowerActor* One : Game.AllTowers()) if (One && FVector2f::Distance(FVector2f(One->GetActorLocation().X, One->GetActorLocation().Y), E.At) < 300.f) T = One;
	if (!T && E.bBuilt)
	{
		const TArray<FTowerSite>& Sites = Game.Map().Sites;
		const int32 Site = Sites.IndexOfByPredicate([&E](const FTowerSite& X) { return FVector2f::Distance(FVector2f(X.Where.X, X.Where.Y), E.At) < 300.f; });
		if (Site != INDEX_NONE) T = Game.Build(Site, E.Tower);
		else if (const FBuildSpot Spot = FBuildRules::Check(Game, E.At, E.Tower); Spot.bOk) T = Game.BuildAt(Spot, E.Tower);
	}
	if (!T) { UE_LOG(LogTemp, Warning, TEXT("DriveLog: no %s at %.0f, %.0f"), *E.Tower.ToString(), E.At.X / 100, -E.At.Y / 100); }
	else for (const int32 P : { 0, 1 }) for (int32 i = 0; i < 6 && T->Tier[P] < (P ? E.B : E.A) && T->CanUpgrade(P); ++i) T->Upgrade(P);
	Game.Xp = Had;
}

void FDriveLog::Step(ARoundGame& Game, ABuggyPawn& Car, float Dt)
{
	Game.bEndlessHealth = true;
	Game.Loot()->Clear(); // the car carries what his chests brought, and nothing else
	const bool bFights = Game.GetPhase() == ERoundPhase::Fighting;
	const int32 Wave = Game.Wave();
	const float Second = bFights ? float(Game.Crowd()->Clock() - Game.News.WaveStarted) : 0.f;
	if (First < 0) First = Wave;
	for (FEvent& E : Events)
	{
		if (E.bDone || E.Wave > Wave || (E.Wave == Wave && Wave && bFights && Second < E.Second)) continue;
		E.bDone = true;
		if (E.Wave >= First) Do(Game, E); // the ones before are in the saved round it began with
	}
	const FVector2f Goal = bFights ? Way(Wave, Second) : Way(Wave + 1, 0.f);
	if (!bPlaced) { bPlaced = true; Here = Goal; Heading = (Way(FMath::Max(Wave, 1), 1.f) - Goal).GetSafeNormal(); }
	const FVector2f To = Goal - Here;
	const float Step = FMath::Min(To.Size(), 2400.f * Dt);
	const FVector2f Is = To.GetSafeNormal();
	if (Step > 1.f) Heading = (Heading + (Is - Heading) * FMath::Min(Dt * 6.f, 1.f)).GetSafeNormal();
	if (Heading.IsNearlyZero()) Heading = FVector2f(1.f, 0.f);
	Here += Is * Step;
	const FVector Now = Car.GetActorLocation();
	const FVector At(Here.X, Here.Y, Game.Arms()->Floor(Here, FVector2f::Distance(Here, FVector2f(Now.X, Now.Y)) < 1500.f ? Now.Z + 400.f : 9000.f, true) + 100.f);
	Car.PlaceAt(At, FVector(Heading.X, Heading.Y, 0.f), Step / FMath::Max(Dt, .001f) / 100.f, false, true);
	Played += Dt;
	if (bFights && Played >= NextCount) { NextCount = Played + 1.f; Count(Game, Car); }
}

void FDriveLog::Count(const ARoundGame& Game, const ABuggyPawn& Car)
{
	const FVector C = Car.GetActorLocation(), F(Heading.X, Heading.Y, 0.f), Eye = C - F * 1320. + FVector(0, 0, 840.);
	const double Now = Game.Crowd()->Clock();
	int32 All = 0, Near = 0, Ahead = 0, Seen = 0, Shore = 0, Low = 0, Tank = 0, Rides = 0, Held = 0, Thrown = 0;
	for (const FSurfer& S : Game.Crowd()->Surfers)
	{
		if (S.bDead || S.bOurs) continue;
		++All;
		const FVector2f P = S.Flat();
		float Land = 1e9f;
		for (const FRoad& R : Game.Map().Roads) Land = FMath::Min(Land, FVector2f::Distance(R.At(0.f), P));
		Shore += Land < 2500.f; Low += Land < 7500.f; Tank += FVector2f::Distance(P, Game.Map().Tank) < 3000.f;
		Rides += S.bRidesIn; Held += Now < S.StopUntil || Now < S.HeldUntil;
		Thrown += S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Slide || S.Mood == ESurferMood::GetUp || S.Mood == ESurferMood::Held;
		const FVector2f To = P - FVector2f(C.X, C.Y);
		const float Far = To.Size();
		Near += Far < 4000.f;
		if (Far > 9000.f || FVector2f::DotProduct(To, Heading) < .7f * Far) continue;
		++Ahead;
		FHitResult Hit;
		Seen += !Game.GetWorld()->LineTraceSingleByObjectType(Hit, Eye, S.Pos + FVector(0, 0, 60.), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(DriveLog), false));
	}
	Rows.Add({ float(Game.Wave()), float(Now - Game.News.WaveStarted), float(C.X / 100.), float(-C.Y / 100.), float(All), float(Near), float(Ahead), float(Seen), float(Shore), float(Low), float(Tank), float(Rides), float(Held), float(Thrown) });
}

void FDriveLog::Save(const FString& File) const
{
	FString Text = TEXT("{\"columns\":[\"wave\",\"second\",\"x\",\"y\",\"alive\",\"within 40 m\",\"ahead 90 m\",\"seen ahead\",\"landing 25 m\",\"landing 75 m\",\"at tank\",\"riding\",\"held\",\"thrown\"],\"rows\":[");
	for (int32 i = 0; i < Rows.Num(); ++i)
	{
		Text += i ? TEXT(",\n[") : TEXT("\n[");
		for (int32 k = 0; k < Rows[i].Num(); ++k) Text += (k ? TEXT(",") : TEXT("")) + FString::SanitizeFloat(FMath::RoundToFloat(Rows[i][k] * 10.f) / 10.f, 0);
		Text += TEXT("]");
	}
	FFileHelper::SaveStringToFile(Text + TEXT("\n]}\n"), *File);
}
