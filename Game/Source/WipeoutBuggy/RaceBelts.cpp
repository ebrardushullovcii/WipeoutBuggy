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
	// ---- the carpets: a warm deep red that nothing else on the track has, a cream border, gold thread, and dark blue only in the pattern
	static const FLinearColor Red(.4f, .012f, .02f), Bright(.62f, .05f, .035f), Blue(.018f, .03f, .15f), Gold(.8f, .43f, .05f), Cream(.86f, .7f, .46f);
	/** How high its top lies above the road, in cm: high enough for the road's small bumps, too low to look like a step. */
	static constexpr float Pile = 7.f;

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
		B.bCarpet = Cell(TEXT("Name")).Contains(TEXT("Carpet"));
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
		if (Belts.ContainsByPredicate([](const FRaceBelt& B) { return B.bCarpet; }))
		{
			// Woven once and never touched again, so it isn't one of the pools: those are only as big as what was put into them last.
			Cloth = NewObject<UInstancedStaticMeshComponent>(this);
			Cloth->bDisableCollision = true;
			Cloth->SetupAttachment(GetRootComponent());
			Cloth->SetStaticMesh(Cube);
			if (Paint) Cloth->SetMaterial(0, Paint);
			Cloth->SetNumCustomDataFloats(5);
			Cloth->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Cloth->SetGenerateOverlapEvents(false);
			Cloth->SetCanEverAffectNavigation(false);
			Cloth->SetCastShadow(false);
			Cloth->RegisterComponent();
			PatternLook = FInstancePool::Make(this, Cube, 5, false, false, 16, Paint);
			Pattern.Mesh = PatternLook;
		}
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

void ARaceBelts::Weave()
{
	using namespace RaceBeltFacts;
	bWoven = true;
	const ARaceTrack& T = *Race->GetTrack();
	TArray<FTransform> Pieces;
	TArray<float> Paint;
	for (const FRaceBelt& B : Belts)
	{
		if (!B.bCarpet) continue;
		const auto Strip = [&](float From, float To, float Side, float Wide, float Top, const FLinearColor& Color)
		{
			const FVector P = T.At(From, B.Side + Side), Q = T.At(To, B.Side + Side), Mid = T.At((From + To) * .5f, B.Side + Side);
			const FVector Ahead = (Q - P).GetSafeNormal(), Beside = (T.At((From + To) * .5f, B.Side + Side + .5f) - T.At((From + To) * .5f, B.Side + Side - .5f)).GetSafeNormal();
			// A little longer than its share, so bends leave no gaps.
			Pieces.Add(FTransform(FRotationMatrix::MakeFromXY(Ahead, Beside).ToQuat(), Mid + FVector(0, 0, Top - 2.), FVector((Q - P).Size() * .01 + .06, Wide, .04)));
			Paint.Append({ Color.R, Color.G, Color.B, .12f, 1.f });
		};
		const int32 Count = FMath::Max(1, FMath::RoundToInt(B.Until - B.From));
		const float Long = (B.Until - B.From) / Count;
		for (int32 i = 0; i < Count; ++i)
		{
			const float A = B.From + i * Long, Z = A + Long;
			// The field in two halves, because the road can lean.
			for (const float K : { -1.f, 1.f })
			{
				Strip(A, Z, K * B.Half * .5f, B.Half, Pile, Red);
				Strip(A, Z, K * (B.Half - .3f), .6f, Pile + .6f, Cream);
				Strip(A, Z, K * (B.Half - .64f), .1f, Pile + 1.f, Gold);
				Strip(A, Z, K * (B.Half - .05f), .1f, Pile + 1.f, Gold);
			}
		}
		// The border goes across both ends too, with a long fringe beyond it.
		for (const float End : { B.From, B.Until })
		{
			const float In = End == B.From ? 1.f : -1.f;
			const auto Across = [&](float From, float To, float Side, float Wide, float Top, const FLinearColor& Color) { Strip(FMath::Min(End + In * From, End + In * To), FMath::Max(End + In * From, End + In * To), Side, Wide, Top, Color); };
			for (const float K : { -1.f, 1.f }) { Across(0.f, .8f, K * B.Half * .5f, B.Half, Pile + .8f, Cream); Across(.8f, .95f, K * B.Half * .5f, B.Half, Pile + 1.2f, Gold); }
			for (float Side = -B.Half + .12f; Side < B.Half; Side += .3f) Across(-1.1f, 0.f, Side, .15f, Pile - 1.f, Cream);
		}
	}
	Cloth->AddInstances(Pieces, false, true, false);
	Cloth->SetCustomData(0, Pieces.Num() - 1, Paint, true);
}

void ARaceBelts::DrawPattern(const FRaceBelt& B, float Here)
{
	// Between two arrows there's a medallion, with small diamonds beside it, and gold tassels run along both edges. All of it at the carpet's own speed.
	using namespace RaceBeltFacts;
	const ARaceTrack& T = *Race->GetTrack();
	const float First = FMath::Max(B.From, Here - 25.f), Last = FMath::Min(B.Until, Here + 170.f);
	const auto Piece = [&](float S, float Side, float Turn, const FVector2D& Size, float Top, const FLinearColor& Color, float Lift = 0.f)
	{
		const FVector Ahead = (T.At(S + .5f, B.Side + Side) - T.At(S - .5f, B.Side + Side)).GetSafeNormal(), Beside = (T.At(S, B.Side + Side + .5f) - T.At(S, B.Side + Side - .5f)).GetSafeNormal();
		const FQuat Lies = FRotationMatrix::MakeFromXY(Ahead, Beside).ToQuat();
		const float Paint[5] = { Color.R, Color.G, Color.B, .12f, 1.f };
		Pattern.Add(FTransform(Lies * FQuat(FVector::UpVector, FMath::DegreesToRadians(Turn)), T.At(S, B.Side + Side) + FVector(0, 0, Top + Lift - 1.), FVector(Size.X, Size.Y, .02)), Paint);
	};
	const auto Run = [&](float Every, float Shift, float Room, TFunctionRef<void(float)> Do)
	{
		float S = B.From + FMath::Fmod(B.Phase + Shift, Every);
		if (S < First) S += FMath::CeilToFloat((First - S) / Every) * Every;
		for (; S < Last; S += Every) if (S > B.From + Room && S < B.Until - Room) Do(S);
	};
	// Broad lighter bands over the whole width, so the carpet itself is seen running and not only what's on it.
	Run(ArrowEvery * .5f, ArrowEvery * .25f, 1.6f, [&](float S)
	{
		for (const float K : { -1.f, 1.f }) Piece(S, K * (B.Half - .7f) * .5f, 0.f, FVector2D(.9, B.Half - .7), Pile + .5f, Bright);
	});
	Run(ArrowEvery, ArrowEvery * .5f, 1.6f, [&](float S)
	{
		Piece(S, 0.f, 45.f, FVector2D(1.5, 1.5), Pile + 1.f, Gold);
		Piece(S, 0.f, 45.f, FVector2D(1.24, 1.24), Pile + 1.5f, Blue);
		Piece(S, 0.f, 45.f, FVector2D(.7, .7), Pile + 2.f, Cream);
		Piece(S, 0.f, 45.f, FVector2D(.36, .36), Pile + 2.5f, Red);
	});
	const float Inner = B.Half - 1.1f;
	Run(ArrowEvery / 4.f, 0.f, 1.2f, [&](float S)
	{
		for (const float K : { -1.f, 1.f })
		{
			Piece(S, K * Inner, 45.f, FVector2D(.42, .42), Pile + 1.f, Cream);
			Piece(S, K * Inner, 45.f, FVector2D(.2, .2), Pile + 1.5f, Blue);
		}
	});
	Run(ArrowEvery / 12.f, 0.f, .1f, [&](float S)
	{
		// They flutter, so the edges are alive.
		for (const float K : { -1.f, 1.f }) Piece(S, K * (B.Half + .14f), 0.f, FVector2D(.13, .3), Pile, Gold, 1.5f + 2.5f * FMath::Sin(S * 1.7f + B.Phase * 2.1f + K));
	});
}

void ARaceBelts::Draw(float Dt)
{
	// Arrows that run along with it. Red ones come towards you.
	using namespace RaceBeltFacts;
	const ARaceTrack& T = *Race->GetTrack();
	const FRacer* You = Race->GetPlayer();
	const float Here = You ? You->Spot.S : 0.f;
	const bool bLies = bCarpets && Cloth;
	if (bLies && !bWoven) Weave();
	if (Cloth && Cloth->IsVisible() != bLies) Cloth->SetVisibility(bLies);
	if (PatternLook) Pattern.Begin();
	Arrows.Begin();
	for (FRaceBelt& B : Belts)
	{
		const float Moves = bOn ? Runs(B) : 0.f, Way = B.Speed < 0.f ? -1.f : 1.f;
		B.Phase = FMath::Fmod(FMath::Fmod(B.Phase + Moves * Dt, ArrowEvery) + ArrowEvery, ArrowEvery); // never below 0, however fast it runs backwards
		const FLinearColor Color = Way < 0.f ? Against : Along;
		const float Lift = B.bCarpet && bLies ? 6.f : 0.f;
		if (B.bCarpet && bLies) DrawPattern(B, Here);
		const float Paint[5] = { Color.R, Color.G, Color.B, .25f, 1.f };
		for (float S = B.From + B.Phase; S < B.Until; S += ArrowEvery)
		{
			const FVector At = T.At(S, B.Side);
			const FVector Ahead = (T.At(S + 1.f, B.Side) - T.At(S - 1.f, B.Side)).GetSafeNormal() * Way, Beside = (T.At(S, B.Side + 1.f) - T.At(S, B.Side - 1.f)).GetSafeNormal() * Way;
			const FQuat Lies = FRotationMatrix::MakeFromXY(Ahead, Beside).ToQuat();
			for (const float K : { -1.f, 1.f })
				Arrows.Add(FTransform(Lies * FQuat(FRotator(0, K * 35.f, 0)), At + Beside * K * 85.f + FVector(0, 0, 6.f + Lift), FVector(.32f, 2.2f, .06f)), Paint);
		}
	}
	Arrows.End();
	if (PatternLook) Pattern.End();
}

static FTunePageMaker RaceBeltPage(TEXT("Race belts"), 38, [](FTunePage& P, UTunePanel& Panel)
{
	static int32 Before = 0;
	UTunePanel* Me = &Panel;
	const auto Belts = [Me]() -> TArray<FRaceBelt> { const ARaceBelts* B = ARaceBelts::Of(Me->World()); return B ? B->All() : TArray<FRaceBelt>(); };
	P.Switch(TEXT("Belts carry cars along"), "RaceBelts", [] { return ARaceBelts::bOn; }, [](bool b) { ARaceBelts::bOn = b; }).Starts(1).EveryCar();
	P.Number(TEXT("How fast they run"), TEXT("%"), "RaceBeltSpeed", 10, 0, 300, 0, [] { return ARaceBelts::Share * 100.0; }, [](double V) { ARaceBelts::Share = float(V / 100.0); }).Starts(100).EveryCar();
	P.Switch(TEXT("Belts against you are slower for slow cars"), "RaceBeltEasy", [] { return ARaceBelts::bEasy; }, [](bool b) { ARaceBelts::bEasy = b; }).Starts(1).EveryCar();
	P.Switch(TEXT("Magic carpets look like carpets, off is only their arrows"), "RaceBeltCarpets", [] { return ARaceBelts::bCarpets; }, [](bool b) { ARaceBelts::bCarpets = b; }).Starts(1).EveryCar().Looks();
	P.Switch(TEXT("Driving against a belt isn't being stuck"), "RaceBeltNotStuck", [] { return ARaceBelts::bNotStuck; }, [](bool b) { ARaceBelts::bNotStuck = b; }).Starts(1).EveryCar();
	P.Switch(TEXT("Rivals look for the better belt"), "RaceBeltRivals", [] { return ARaceBelts::bRivalsKnow; }, [](bool b) { ARaceBelts::bRivalsKnow = b; }).Starts(1).EveryCar();
	P.Choice(TEXT("Race from just before (Enter)"), NAME_None, [Belts] { TArray<FString> L; for (const FRaceBelt& B : Belts()) L.Add(B.Title); return L; }, [] { return Before; }, [](int32 I) { Before = I; })
		.OnEnter([Me, Belts] { const TArray<FRaceBelt> All = Belts(); if (ARaceDirector* R = RaceBeltFacts::DirectorOf(Me->World()); R && All.IsValidIndex(Before)) R->StartFrom(All[Before].From - 40.f); });
}, [](UWorld* W) { return ARaceBelts::Of(W) != nullptr; });
