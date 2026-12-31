#include "RaceBelts.h"
#include "BuggyPawn.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FadingAir.h"
#include "GameData.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceLean.h"
#include "RaceRival.h"
#include "RaceFeel.h"
#include "RaceTrack.h"
#include "Serialization/Csv/CsvParser.h"
#include "TunePanel.h"

namespace RaceBeltFacts
{
	/** Metres from one arrow to the next. */
	static constexpr float ArrowEvery = 6.f;
	/** Cars often hop over a belt, so a little above it counts too. */
	static constexpr float Reach = 2.6f;
	/** Rivals start to change lanes this far before a belt. */
	static constexpr float See = 26.f;
	/** From this top speed on, in m/s, belts run against you at full speed. It's the buggy with two thirds of its upgrades. */
	static constexpr float FullFrom = 21.f;
	/** The slowest car still gets this share. */
	static constexpr float Least = .5f;
	/** Slower than this along the road, in cm/s, is standing still: a belt runs many times faster. */
	static constexpr float Still = 50.f;
	static const FLinearColor Along(.95f, .75f, .1f), Against(.95f, .2f, .12f);

	static ARaceDirector* DirectorOf(const UWorld* W)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		return M ? M->GetDirector() : nullptr;
	}
}

void URaceBeltStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	for (TActorIterator<ARaceTrack> It(&World); It; ++It) if (ARaceBelts::Read(It->TrackName).Num()) { World.SpawnActor<ARaceBelts>(); return; }
}

ARaceBelts::ARaceBelts()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
}

ARaceBelts* ARaceBelts::Of(const UWorld* World)
{
	if (!World) return nullptr;
	TActorIterator<ARaceBelts> It(World);
	return It ? *It : nullptr;
}

TArray<FRaceBelt> ARaceBelts::Read(FName Track)
{
	TArray<FRaceBelt> Out;
	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *(FGameData::Folder() / TEXT("race_belts.csv")))) { UE_LOG(LogTemp, Error, TEXT("Race: race_belts.csv is missing")); return Out; }
	const FCsvParser Csv(MoveTemp(Text));
	const FCsvParser::FRows& Rows = Csv.GetRows();
	for (int32 i = 1; i < Rows.Num(); ++i)
	{
		const auto Cell = [&](const TCHAR* Column)
		{
			const int32 C = Rows[0].IndexOfByPredicate([Column](const TCHAR* Head) { return FCString::Stricmp(Head, Column) == 0; });
			return Rows[i].IsValidIndex(C) ? FString(Rows[i][C]).TrimStartAndEnd() : FString();
		};
		if (Rows[i].Num() < 2 || FName(*Cell(TEXT("Track"))) != Track) continue;
		if (FCString::Atoi(*Cell(TEXT("OnlyLonger"))) && !FRaceFeel::IsFast()) continue; // it fills a stretch that only the longer track has
		FRaceBelt& B = Out.AddDefaulted_GetRef();
		B.Title = Cell(TEXT("DisplayName"));
		B.From = FCString::Atof(*Cell(TEXT("FromM"))); B.Until = FCString::Atof(*Cell(TEXT("ToM")));
		B.Side = FCString::Atof(*Cell(TEXT("SideM"))); B.Half = FCString::Atof(*Cell(TEXT("WidthM"))) * .5f;
		B.From = FRaceFeel::Station(B.From); B.Until = FRaceFeel::Station(B.Until); // the table counts on the track as it was built
		B.Speed = FCString::Atof(*Cell(TEXT("Speed")));
	}
	return Out;
}

void ARaceBelts::BeginPlay()
{
	Super::BeginPlay();
	for (TActorIterator<ARaceTrack> It(GetWorld()); It; ++It) Belts = Read(It->TrackName);
	if (UStaticMesh* Cube = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cube.Cube")).TryLoad()))
	{
		UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
		Look = FInstancePool::Make(this, Cube, 5, false, false, 16, Paint);
		Arrows.Mesh = Look;
	}
}

float ARaceBelts::Runs(const FRaceBelt& B) const
{
	const float Speed = B.Speed * Share;
	if (!bEasy || Speed >= 0.f) return Speed;
	const FRacer* You = Race ? Race->GetPlayer() : nullptr;
	return You && You->Car ? Speed * FMath::Clamp(You->Car->Tuning().TopSpeed / RaceBeltFacts::FullFrom, RaceBeltFacts::Least, 1.f) : Speed;
}

FVector ARaceBelts::Under(const FRacer& X) const
{
	if (!bOn || X.Spot.Cut >= 0 || X.Spot.Above > RaceBeltFacts::Reach || X.Fall > 0.f || X.Down > 0.f) return FVector::ZeroVector;
	for (const FRaceBelt& B : Belts)
		if (X.Spot.S > B.From && X.Spot.S < B.Until && FMath::Abs(X.Spot.U - B.Side) < B.Half) return X.Spot.Dir * (Runs(B) * 100.f);
	return FVector::ZeroVector;
}

float ARaceBelts::TakesBack(const FRacer& X) const
{
	if (!bNotStuck) return 0.f;
	const float Along = Under(X) | X.Spot.Dir;
	return Along < 0.f && FMath::Abs(X.Vel | X.Spot.Dir) > RaceBeltFacts::Still ? -Along * 0.01f : 0.f;
}

float ARaceBelts::LaneFor(const FRacer& X, float Lane, float Edge) const
{
	if (!bOn || !bRivalsKnow || Share <= 0.f || X.Spot.Cut >= 0) return Lane;
	constexpr float Room = 1.3f; // half a car
	const auto Near = [&X](const FRaceBelt& B) { return X.Spot.S > B.From - RaceBeltFacts::See && X.Spot.S < B.Until - 4.f; };
	for (const FRaceBelt& B : Belts)
	{
		if (B.Speed >= 0.f || !Near(B)) continue;
		if (FMath::Abs(Lane - B.Side) >= B.Half + Room) continue;
		// To the nearer side of it, if there is road left beside it.
		const float Right = B.Side + B.Half + Room, Left = B.Side - B.Half - Room;
		const bool bRight = Right < Edge, bLeft = Left > -Edge;
		if (bRight && (Lane >= B.Side || !bLeft)) Lane = Right;
		else if (bLeft) Lane = Left;
	}
	// The one that helps. Not everybody thinks of it, and it's always the same ones for the same belt.
	for (int32 i = 0; i < Belts.Num(); ++i)
	{
		const FRaceBelt& B = Belts[i];
		if (B.Speed <= 0.f || !Near(B) || (X.Id + i) % 4 == 0) continue;
		const float Most = FMath::Max(B.Half - Room, 0.f);
		Lane = FMath::Clamp(Lane, B.Side - Most, B.Side + Most);
	}
	return Lane;
}

void ARaceBelts::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Race) Race = RaceBeltFacts::DirectorOf(GetWorld());
	if (!Race || !Race->GetTrack()) return;
	Dt = FMath::Min(Dt, .05f); // as the race itself
#if defined(WB_MAP_TRICKS) && defined(WB_RIVAL_PLACE)
	const ARaceLean* Lean = ARaceLean::Of(GetWorld());
	const bool bFading = AFadingAir::IsHere(GetWorld());
	for (const FRacer& X : Race->GetRacers())
	{
		while (Ride.Num() <= X.Id) Ride.Add(FVector::ZeroVector);
		FVector& Mine = Ride[X.Id];
		const FVector Want = Under(X);
		if (Want.IsZero() && Mine.IsZero()) continue; // somebody else may have a say about this car
		if (Race->GetPhase() == ERacePhase::Count) Mine = FVector::ZeroVector; // nobody slides over the grid after a restart
		// It takes on the belt's speed in about a third of a second. In the air it simply keeps what it has.
		Mine += (Want - Mine) * (1.f - FMath::Exp(-9.7511f * Dt));
		if (Want.IsZero() && Mine.Size() < 5.) Mine = FVector::ZeroVector;
		FMapForces Place;
		if (Lean) Lean->AddTo(X.Spot.S, Place);
		Place.Carry += Mine;
		if (bFading) Place.AirGravity = AFadingAir::ShareAt(X.Spot.S);
		if (X.Rival) X.Rival->SetPlace(Place); else if (X.Car) X.Car->SetPlace(Place);
	}
#endif
	Draw(Dt);
}

void ARaceBelts::Draw(float Dt)
{
	// Arrows that run along with it. Red ones come towards you.
	using namespace RaceBeltFacts;
	const ARaceTrack& T = *Race->GetTrack();
	Arrows.Begin();
	for (FRaceBelt& B : Belts)
	{
		const float Moves = bOn ? Runs(B) : 0.f, Way = B.Speed < 0.f ? -1.f : 1.f;
		B.Phase = FMath::Fmod(FMath::Fmod(B.Phase + Moves * Dt, ArrowEvery) + ArrowEvery, ArrowEvery); // never below 0, however fast it runs backwards
		const FLinearColor Color = Way < 0.f ? Against : Along;
		const float Paint[5] = { Color.R, Color.G, Color.B, .25f, 1.f };
		for (float S = B.From + B.Phase; S < B.Until; S += ArrowEvery)
		{
			const FVector At = T.At(S, B.Side);
			const FVector Ahead = (T.At(S + 1.f, B.Side) - T.At(S - 1.f, B.Side)).GetSafeNormal() * Way, Beside = (T.At(S, B.Side + 1.f) - T.At(S, B.Side - 1.f)).GetSafeNormal() * Way;
			const FQuat Lies = FRotationMatrix::MakeFromXY(Ahead, Beside).ToQuat();
			for (const float K : { -1.f, 1.f })
				Arrows.Add(FTransform(Lies * FQuat(FRotator(0, K * 35.f, 0)), At + Beside * K * 85.f + FVector(0, 0, 6.f), FVector(.32f, 2.2f, .06f)), Paint);
		}
	}
	Arrows.End();
}

static FTunePageMaker RaceBeltPage(TEXT("Race belts"), 38, [](FTunePage& P, UTunePanel& Panel)
{
	static int32 Before = 0;
	UTunePanel* Me = &Panel;
	const auto Belts = [Me]() -> TArray<FRaceBelt> { const ARaceBelts* B = ARaceBelts::Of(Me->World()); return B ? B->All() : TArray<FRaceBelt>(); };
	P.Switch(TEXT("Belts carry cars along"), "RaceBelts", [] { return ARaceBelts::bOn; }, [](bool b) { ARaceBelts::bOn = b; }).Starts(1).EveryCar();
	P.Number(TEXT("How fast they run"), TEXT("%"), "RaceBeltSpeed", 10, 0, 300, 0, [] { return ARaceBelts::Share * 100.0; }, [](double V) { ARaceBelts::Share = float(V / 100.0); }).Starts(100).EveryCar();
	P.Switch(TEXT("Belts against you are slower for slow cars"), "RaceBeltEasy", [] { return ARaceBelts::bEasy; }, [](bool b) { ARaceBelts::bEasy = b; }).Starts(1).EveryCar();
	P.Switch(TEXT("Driving against a belt isn't being stuck"), "RaceBeltNotStuck", [] { return ARaceBelts::bNotStuck; }, [](bool b) { ARaceBelts::bNotStuck = b; }).Starts(1).EveryCar();
	P.Switch(TEXT("Rivals look for the better belt"), "RaceBeltRivals", [] { return ARaceBelts::bRivalsKnow; }, [](bool b) { ARaceBelts::bRivalsKnow = b; }).Starts(1).EveryCar();
	P.Choice(TEXT("Race from just before (Enter)"), NAME_None, [Belts] { TArray<FString> L; for (const FRaceBelt& B : Belts()) L.Add(B.Title); return L; }, [] { return Before; }, [](int32 I) { Before = I; })
		.OnEnter([Me, Belts] { const TArray<FRaceBelt> All = Belts(); if (ARaceDirector* R = RaceBeltFacts::DirectorOf(Me->World()); R && All.IsValidIndex(Before)) R->StartFrom(All[Before].From - 40.f); });
}, [](UWorld* W) { return ARaceBelts::Of(W) != nullptr; });
