#include "RaceDirector.h"
#include "Barefoot.h"
#include "RaceClub.h"
#include "GameSettings.h"
#include "RaceCartWheel.h"
#include "RaceMarks.h"
#include "RaceNet.h"
#include "RaceMoment.h"
#include "EdgeGuide.h"
#include "DrainFlood.h"
#include "LooseThings.h"
#include "FrameCost.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Animation/AnimSequence.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "GameFramework/PlayerController.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "InputCoreTypes.h"
#include "InstancePool.h"
#include "LensClear.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "Materials/MaterialInterface.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PhoneHeat.h"
#include "PlayLog.h"
#include "PadRumble.h"
#include "RaceController.h"
#include "Profile.h"
#include "PuffField.h"
#include "RaceBelts.h"
#include "RaceController.h"
#include "RacePlane.h"
#include "CarStart.h"
#include "RaceRival.h"
#include "RaceRunUp.h"
#include "RaceSound.h"
#include "SafeFile.h"
#include "Trophies.h"
#include "ShaderPrep.h"
#include "TunePanel.h"

namespace
{
	const FLinearColor Water(0.35f, 0.82f, 1.f), Foam(0.85f, 0.98f, 1.f), Plank(0.62f, 0.27f, 0.10f), Mustard(1.f, 0.48f, 0.03f), Red(0.9f, 0.07f, 0.02f), Dust(0.86f, 0.55f, 0.24f);
	const FQuat Art(FRotator(0, -90, 0));
	template <class T> T* Load(const TCHAR* Path) { return Cast<T>(FSoftObjectPath(Path).TryLoad()); }
	float R(FName Name) { return FRaceData::Get().Rule(Name); }
	/** What races pay, from the same table as rounds. */
	float Pay(FName Name) { return FGameData::Get().Table("garage_points").Get(Name).Num("Points"); }
	/** Won races and best times. Kept outside the game's folder, so a new version never loses them. */
	FString RecordFile(FName Track, const TCHAR* Extra = TEXT("")) { return FSafeFile::Folder() / Track.ToString() + Extra + TEXT(".txt"); }
}

ARaceDirector::ARaceDirector()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	Puffs = CreateDefaultSubobject<UPuffField>("Puffs");
	Puffs->SetupAttachment(RootComponent);
	auto Many = [this](const TCHAR* Name)
	{
		auto* C = CreateDefaultSubobject<UInstancedStaticMeshComponent>(Name);
		C->bDisableCollision = true;
		C->SetupAttachment(RootComponent);
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
		return C;
	};
	BoxFrames = Many(TEXT("BoxFrames"));
	BoxPanels = Many(TEXT("BoxPanels"));
	BoxPanels->SetCastShadow(false);
	BoxMarks = Many(TEXT("BoxMarks"));
	BoxMarks->SetCastShadow(false);
}

void ARaceDirector::BeginPlay()
{
	Super::BeginPlay();
	for (TActorIterator<ARaceTrack> It(GetWorld()); It; ++It) Track = *It;
	if (!Track) { UE_LOG(LogTemp, Error, TEXT("Race: this level has no track")); SetActorTickEnabled(false); return; }
	SeaZ = ADriveMap::WaterAt(GetWorld());

	for (const TCHAR* Name : { TEXT("ItemBox_Frame"), TEXT("ItemBox_Panels"), TEXT("ItemBox_Question"), TEXT("ItemBox_Corner"), TEXT("WaterBalloon"), TEXT("BananaBoard"), TEXT("MiniWave") })
		Meshes.Add(Name, Load<UStaticMesh>(*FString::Printf(TEXT("/Game/Art/Race/Items/%s.%s"), Name, Name)));
	Puffs->SetStaticMesh(Load<UStaticMesh>(TEXT("/Engine/BasicShapes/Sphere.Sphere")));
	if (auto* M = Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Puff.M_Puff"))) Puffs->SetMaterial(0, M);
	Puffs->Prewarm();
	BoxFrames->SetStaticMesh(Meshes["ItemBox_Frame"]);
	BoxPanels->SetStaticMesh(Meshes["ItemBox_Panels"]);
	BoxMarks->SetStaticMesh(Meshes["ItemBox_Question"]);
	// Before anything is put onto the road, because the rules decide what.
	Net = FRaceNet::Now();
	if (Net) { Give(Net->GetSetup()); Net->Enter(*this); }
	if (!bSetup || Setup.Rules().Items != "None") for (const FVector& P : Track->Boxes)
	{
		const FTrackSpot Spot = Track->Find(P);
		Boxes.Add({ Track->At(Spot.S, Spot.U) + FVector(0, 0, 105), Spot.S, Spot.U, 0.f });
		// The roofs in the flood are ramps above the driving line. Leave the
		// pickup and the rivals' target alone. Only the spinning model rises.
		if (Track->TrackName == "DownTheDrain" && Track->BuiltLength <= 0.f)
		{
			FItemBox& Box = Boxes.Last();
			FHitResult Hit;
			if (GetWorld()->LineTraceSingleByObjectType(Hit, Box.Pos + FVector(0, 0, 65), Box.Pos - FVector(0, 0, 80),
				FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(BoxRoof), true)))
				Box.DrawLift = float(Hit.ImpactPoint.Z - Box.Pos.Z) + 125.f;
		}
		for (UInstancedStaticMeshComponent* C : { BoxFrames.Get(), BoxPanels.Get(), BoxMarks.Get() }) C->AddInstance(FTransform(P), true);
	}
	for (int32 i = 0; i < Track->Bridges.Num(); ++i)
	{
		FRaceBridge B;
		if (Track->Spans.IsValidIndex(i) && Track->Spans[i]) B.Home = Track->Spans[i]->GetActorTransform();
		Bridges.Add(B);
		UStaticMeshComponent* P = NewObject<UStaticMeshComponent>(this);
		P->SetupAttachment(RootComponent);
		P->RegisterComponent();
		P->SetStaticMesh(Track->Plate);
		P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		FVector Dir;
		const FVector At = Track->At(Track->Bridges[i] - 6.f, PlateLane(i), -1, &Dir);
		P->SetWorldLocationAndRotation(At, FRotationMatrix::MakeFromXZ(Dir, FVector::UpVector).ToQuat() * Art);
		Plates.Add(P);
	}

	// Signs that only one lap needs
	for (int32 L = 1; L <= Track->Laps(); ++L)
		for (TActorIterator<AActor> It(GetWorld()); It; ++It) if (It->ActorHasTag(*FString::Printf(TEXT("Lap%d"), L))) LapSigns.Add({ *It, L });

	LoadCorn();
	FRaceMarks::Lay(*this, *Track);

	// ---- Everyone
	const FRaceData& Data = FRaceData::Get();
	const int32 OnGrid = Net ? Net->RivalsNow() : bSetup ? Setup.Rivals : FRaceMoment::GridRivals(Track->TrackName, RivalCount);
	for (const FRaceRivalRow& Row : Data.Rivals)
	{
		if (Racers.Num() >= OnGrid) break;
		if (bSetup && !Setup.Rival.IsNone() && Row.Name != Setup.Rival) continue;
		FActorSpawnParameters Spawn;
		Spawn.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
		const FTransform At = Track->Grid.IsValidIndex(Row.Grid - 1) ? Track->Grid[Row.Grid - 1] : FTransform::Identity;
		ARaceRival* A = GetWorld()->SpawnActor<ARaceRival>(ARaceRival::StaticClass(), At.GetLocation() + FVector(0, 0, 120), At.Rotator(), Spawn);
		const FRaceType& Type = Data.Types.FindChecked(Row.Type);
		A->Setup(Row, Type);
		Rivals.Add(A);
		FRacer& X = Racers.AddDefaulted_GetRef();
		X.Id = Racers.Num() - 1;
		X.Rival = A;
		X.Row = Row;
		X.Type = Type;
		A->OnTouch.BindUObject(this, &ARaceDirector::Touch);
		A->OnLand.BindWeakLambda(this, [this](ARaceRival* Who, const FBuggyLanding& L) { if (FRacer* F = ByActor(Who)) Landed(*F, L); });
	}
	if (Net) Net->FillGrid(*this); else AddPlayer(8);
	for (FRacer& X : Racers)
	{
		TArray<const AActor*> Rest;
		for (const FRacer& Y : Racers) if (Y.Id != X.Id) Rest.Add(Y.Actor());
		if (X.bPlayer) X.Car->SetOthers(Rest); else X.Rival->SetOthers(Rest);
	}
	if (PlayerId >= 0) Racers[PlayerId].Car->SoundScale = 0.4f; // 8 dB down, as the sound guide asks
	const UProfile* Profile = UProfile::Get(this);
	BestTime = Profile ? Profile->RaceTime(FRaceFeel::RecordNow(Track->TrackName)) : BestOn(FRaceFeel::RecordNow(Track->TrackName));
	Sound = NewObject<URaceSound>(this);
	Sound->Begin(this);
	Restart();
	// Track and player are ready here, even if BeginPlay was deferred past StartPlay.
	ARaceCartWheel::Begin(this);
}

FRacer* ARaceDirector::AddPlayer(int32 Grid)
{
	ABuggyPawn* Car = bBenched ? nullptr : Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Car) return nullptr;
	const FRaceData& Data = FRaceData::Get();
	FRacer& X = Racers.AddDefaulted_GetRef();
	X.Id = PlayerId = Racers.Num() - 1;
	X.bPlayer = true;
	X.Car = Car;
	X.Row = BotRow;
	X.Row.Title = TEXT("You");
	X.Row.Grid = Grid;
	X.Type.Name = "Buggy"; X.Type.Mass = 900; X.Type.RamPower = 1.f; X.Type.RamDamage = 10.f; X.Type.Toughness = Data.Rule("CarHealth");
	Car->OnLanded.AddWeakLambda(this, [this](const FBuggyLanding& L, float) { if (PlayerId >= 0) Landed(Racers[PlayerId], L); });
	Car->OnRecover = [this](const TCHAR* Why)
	{
		FRacer& P = Racers[PlayerId];
		if (Phase == ERacePhase::Race) StartFall(P, Why, FCString::Strcmp(Why, TEXT("asked")) == 0 ? ERaceRecovery::Asked : ERaceRecovery::Fall);
		return true;
	};
	return &X;
}

void ARaceDirector::SetBot(const FRaceRivalRow* Who, float Human) { bBot = Who != nullptr; if (Who) BotRow = *Who; BotHuman = Human; }
void ARaceDirector::BenchPlayer() { bBenched = true; }

FRacer* ARaceDirector::ByActor(const AActor* A) { return Racers.FindByPredicate([A](const FRacer& X) { return X.Actor() == A; }); }
FString ARaceDirector::NameOf(int32 Id) const { return Racers.IsValidIndex(Id) ? Racers[Id].Row.Title : FString(); }

const UBuggyTuning& ARaceDirector::PlayerTuning() const { return PlayerId >= 0 ? Racers[PlayerId].Car->Tuning() : UBuggyTuning::Get(); }
void ARaceDirector::TellTop(FRacer& X) const { X.CarTop = X.Rival->OwnTop(); X.CarBoost = X.Rival->OwnBoost(); }

void ARaceDirector::Begin(FRacer& X)
{
	if (X.bGone && X.Rival) X.Rival->SetActorHiddenInGame(false);
	X.bGone = false;
	// Few cars start in the front row, the player behind the rival.
	const int32 FrontRow = bSetup && !Net && Racers.Num() < 8 ? Racers.Num() : 0;
	if (FrontRow && X.Rival) X.Row.Grid = X.Id + 1;
	const FTransform& At = Track->Grid[FMath::Clamp(X.Row.Grid - 1, 0, Track->Grid.Num() - 1)];
	if (X.Rival) { X.Rival->ClimbBackOn(); X.Rival->ResetState(); X.Rival->TuneTo(X.Type, PlayerTuning()); X.Rival->SetGhost(false); TellTop(X); X.Want = 0.f; X.Keeps = 0.93f; X.Rival->SetSpeed(X.CarTop, X.CarBoost); X.Rival->Input = FBuggyInput(); X.Rival->bHold = true; X.Rival->bManualLatch = true; X.Rival->LatchInput(); }
	else { X.Car->ForgetKeys(); X.Car->ResetState(); X.Car->bHold = true; X.Car->bAutoDrive = bBot; X.Car->bRaceAutoLatch = true; X.Car->AutoInput = FBuggyInput(); if (X.Car->bAutoDrive) X.Car->LatchAutoInput(); const int32 Spot = X.Row.Grid; X.Row = BotRow; X.Row.Title = TEXT("You"); X.Row.Grid = FrontRow ? FrontRow : Spot; }
	X.AddBoost(-1.f);
	X.AddBoost(X.bPlayer ? 0.35f : 0.3f);
	X.PutAt(At.GetLocation(), At.GetRotation().GetForwardVector(), 0.f);
	X.MostHealth = X.Type.Toughness * (bSetup ? Setup.Rules().Health : 1.f);
	X.Health = X.MostHealth;
	X.Item = ERaceItem::None; X.ItemAge = 0.f;
	X.Mercy = X.Down = X.Fall = X.Ghost = X.Stuck = X.Away = X.Time = X.MarkAge = X.RoamAge = 0.f; X.Roam = FVector::ZeroVector;
	X.BackS = X.BackU = X.BackSpeed = X.OffCutS = X.OffUntil = 0.f; X.BackCut = -1;
	X.HitBy = X.WasCut = X.OffCut = -1; X.HitAge = 100.f; X.Shaken = 0.f;
	X.bFinished = false;
	X.Overtakes = X.Falls = X.StuckCount = X.Wipeouts = X.Hits = X.HitsTaken = X.Rammed = X.Cuts = 0;
	X.Troubles.Reset();
	X.Pos = At.GetLocation();
	X.Vel = FVector::ZeroVector;
	X.Spot = Track->Find(X.Pos);
	X.Mark = X.Spot.S;
	X.Place = X.Row.Grid;
	X.Brain = FRaceBrain();
	X.Brain.Dice.Initialize(Dice.GetUnsignedInt() & 0x7fffffff);
	X.Brain.Lane = X.Spot.U;
	X.Brain.Human = X.bPlayer ? BotHuman : 0.f;
	X.Brain.FightRest = X.Brain.Dice.FRandRange(5.f, 9.f);
	X.Brain.ItemWait = X.Row.ItemWait;
}

void ARaceDirector::SetDriver(FName Who)
{
	if (Who.IsNone()) return;
	Driver = Who;
	bDressed = true;
	// A test dresses the player from its own car and driver. Without this the choice was undone at once, or did nothing but change the face.
	if (IsTest()) TestDriver = Who;
	if (PlayerId >= 0 && Racers[PlayerId].Car) Racers[PlayerId].Car->SetDriver(Who);
	DressPlayer();
}

float ARaceDirector::Upgraded() const
{
	int32 Has = 0, Most = 0;
	for (const TPair<FName, int32>& Part : FCarModel::Levels(2)) { Has += FMath::Clamp(RaceLevels.FindRef(Part.Key), 0, Part.Value); Most += Part.Value; }
	return Most > 0 ? float(Has) / Most : 0.f;
}

void ARaceDirector::DressPlayer()
{
	// The car from the garage, with everything the player bought for it. Tests and the F1 menu's own cars stay as they are.
	if (PlayerId < 0) return;
	FRacer& Me = Racers[PlayerId];
	if (IsTest())
	{
		GarageTop = 0.f;
		if (TestCar.IsNone() && TestDriver.IsNone()) { Bonuses = FRaceBonuses(); return; }
		const FName CarName = TestCar.IsNone() ? Me.Car->Model().Name : TestCar;
		RaceLevels = FCarModel::Levels(TestStage);
		if (TestPoints >= 0)
		{
			RaceLevels.Reset();
			for (int32 Left = TestPoints; ; )
			{
				const FDataRow* Next = nullptr;
				for (const FDataRow& U : FGameData::Get().Table("garage_upgrades").Rows)
					if (U.Name("Car") == CarName && U.Int("Level") == RaceLevels.FindRef(U.Name("Part")) + 1 && (!Next || U.Int("Cost") < Next->Int("Cost"))) Next = &U;
				if (!Next || Next->Int("Cost") > Left) break;
				Left -= Next->Int("Cost");
				RaceLevels.Add(Next->Name("Part"), Next->Int("Level"));
			}
		}
		const FDataRow* DriverRow = TestDriver.IsNone() ? nullptr : FGameData::Get().Table("drivers").Find(TestDriver);
		if (DriverRow)
		{
			Driver = TestDriver;
			Me.Car->SetDriver(Driver);
		}
		if (!TestCar.IsNone()) Me.Car->DriveThis(TestCar);
		ApplyRaceCar(TestDriver);
		return;
	}
	const UProfile* Mine = UProfile::Get(this);
	const UTunePanel* Panel = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	SeenTuning = Panel ? Panel->Version : 0;
	// It starts in the car picked in the menu. After that the F1 menu may put the player into any other one.
	if (!bDressed)
	{
		bDressed = true;
		if (Mine) { Driver = Mine->Loadout().Driver; Me.Car->SetDriver(Driver); Me.Car->DriveThis(bSetup && !Setup.FixedCar.IsNone() ? Setup.FixedCar : Mine->Loadout().Car); }
		Me.Car->OnCarChanged.AddWeakLambda(this, [this] { SeenTuning = -1; });
	}
	const FName Which = Me.Car->Model().Name;
	// A new or a finished car from the F1 menu wins over the garage.
	const int32 Stage = bSetup && Setup.bFullCar ? 2 : Panel ? Panel->PickedCar() : 1;
	const bool bGarage = Mine && Stage == 1;
	const TMap<FName, int32> Bought = bGarage && !(Barefoot::bOn && FRaceClub::Now.For == ERaceFor::Cup) ? Mine->Levels(Which) : TMap<FName, int32>();
	FRaceClub::bShoes = Stage > 1; // a finished car from F1
	for (const TPair<FName, int32>& L : Bought) FRaceClub::bShoes |= L.Value > 0;
	RaceLevels = Net ? Net->MyLevels() : bGarage ? FCarStart::Levels(Bought) : FCarModel::Levels(Stage);
	// Online the car is the one that everybody else calculates with, without changes from F1.
	ApplyRaceCar(Driver, bGarage && !Net ? Panel : nullptr);
}

void ARaceDirector::TuneAgain()
{
	// A restored race keeps its saved levels. Test drives also have their own setup.
	if (PlayerId < 0 || !Racers[PlayerId].Car) return;
	if (IsTest()) ApplyRaceCar(bFromMoment ? Driver : TestDriver);
	else SeenTuning = -1;
}

void ARaceDirector::ApplyRaceCar(FName Who, const UTunePanel* Garage)
{
	FRacer& Me = Racers[PlayerId];
	FCarInfo Info = FGameData::Get().Car(Me.Car->Model().Name, RaceLevels);
	// Every driver is good at something. In a race that counts as far as it is about the car.
	Bonuses = FRaceBonuses::Apply(Info, Who, RacePick, Dice);
	GarageTop = Info.Stats.FindRef("TopSpeed"); // before anything a faster race adds, see FRaceHunt::Farther
	FRaceFeel::Lift(Info);
	Me.Car->SetTuning([&Info, Garage](UBuggyTuning& T)
	{
		Info.Drive(T);
		if (Garage) Garage->AddChanges(T);
		FRaceFeel::MakeFaster(T);
		FRaceData::Get().Steady(T, Info.Name);
	});
	Me.Car->SetBoostTank(0.f, Bonuses.Refill);
	Me.Type.Toughness = Info.Health;
}

void ARaceDirector::Restart()
{
	FRaceData::Get().Load();
	++Runs;
	if (UPlayLog* Trail = UPlayLog::Get(this)) Trail->ResetTrail();
	bool bKeepPractice = bFromMoment;
	if (bFromMoment && PlayerId >= 0)
	{
		// A fresh race uses the owner's car again. The report never changes the garage.
		if (const UProfile* Mine = UProfile::Get(this))
		{
			// Only a course and grid available through the player's own race menu can start paying.
			bKeepPractice = !FRaceClub::IsCourseOpen(*Mine, Course().Name) || Racers.Num() != 1 + FMath::Min(RivalCount, FRaceData::Get().Rivals.Num());
			Driver = Mine->Loadout().Driver;
			Racers[PlayerId].Car->DriveThis(Mine->Loadout().Car);
			Racers[PlayerId].Car->SetDriver(Driver);
		}
	}
	bFromMoment = false;
	KeptPlane.Reset();
	RacePick = NAME_None;
	bFirstHitTaken = false;
	EndAt = 0.f;
	Dice.Initialize(Seed ? Seed + Runs : FMath::Rand());
	Phase = ERacePhase::Count;
	Clock = -R("CountSeconds") - 0.7f;
	BeatLeft = 0.f;
	bBeatStarted = false;
	Score = StyleHits = GaragePoints = 0;
	ScoreAge = CallAge = PlaceAge = HurtAge = UsedAge = 99.f;
	bNewBest = bTried = bMissed = bFoundCart = false;
	bOtherNumbers = Net != nullptr; // a fair online race is driven with another car than the one in the garage, so it sets no records
	Final.Reset();
	if (Sound) Sound->Rewind();
	Wipe = WrongWay = DoneAge = 0.f;
	ShownLap = 0;
	StandCornUp();
	FirstFinish = GasAge = -1.f;
	bFlying = false;
	Feed.Reset(); ResultLines.Reset(); Warnings.Reset(); Bumped.Reset();
	for (FRaceThing& T : Things) if (T.Look) T.Look->SetVisibility(false, true);
	Things.Reset();
	for (FItemBox& B : Boxes) B.Away = 0.f;
	for (int32 i = 0; i < Bridges.Num(); ++i)
	{
		FRaceBridge& B = Bridges[i];
		const FTransform Home = B.Home;
		B = FRaceBridge();
		B.Home = Home;
		if (Track->Spans.IsValidIndex(i) && Track->Spans[i]) { Track->Spans[i]->SetActorTransform(Home); Track->Spans[i]->SetActorHiddenInGame(false); }
		Plates[i]->SetVisibility(true);
	}
	DressPlayer();
	Hunt.Reset(PlayerTuning().TopSpeed, GarageTop > 0.f ? GarageTop : PlayerTuning().TopSpeed, Upgraded());
	if (const UProfile* Mine = UProfile::Get(this)) Hunt.bWonCourse = Mine->HasWonRace(Track->TrackName);
	// Cones and tires that got knocked over stand up again.
	if (Loose.IsEmpty()) for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It) if (It->ActorHasTag("Drum")) Loose.Add({ *It, It->GetActorTransform() });
	for (const TPair<TWeakObjectPtr<AStaticMeshActor>, FTransform>& L : Loose)
	{
		if (!L.Key.IsValid() || L.Key->GetActorTransform().Equals(L.Value, 0.5)) continue;
		L.Key->SetActorTransform(L.Value, false, nullptr, ETeleportType::ResetPhysics);
		if (UStaticMeshComponent* M = L.Key->GetStaticMeshComponent(); M && M->IsSimulatingPhysics()) { M->SetPhysicsLinearVelocity(FVector::ZeroVector); M->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector); }
	}
	ULooseThings::Rest(GetWorld());
	for (FRacer& X : Racers)
	{
		// Numbers may have been edited since the last race.
		if (!X.bPlayer)
		{
			if (const FRaceRivalRow* Row = FRaceData::Get().Rivals.FindByPredicate([&](const FRaceRivalRow& O) { return O.Name == X.Row.Name; })) X.Row = *Row;
			if (const FRaceType* Type = FRaceData::Get().Types.Find(X.Row.Type)) X.Type = *Type;
		}
		Begin(X);
	}
	if (bSetup) BeginRules();
	bFromMoment = bKeepPractice;
}

void ARaceDirector::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Net) Net->Exit(*this);
	Net = nullptr;
	if (Track && Track->TrackName == "DownTheDrain") FDrainFlood::Clear();
	if (UPlayLog* Trail = UPlayLog::Get(this)) Trail->ResetTrail();
	Super::EndPlay(Reason);
}

// ---------------------------------------------------------------- the frame

void ARaceDirector::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ARaceDirector_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Race);
	Super::Tick(Dt);
	FRaceMarks::Tick();
	// The countdown starts once the screen shows the race, and online once everybody's does.
	if (Phase == ERacePhase::Count && (FShaderPrep::HoldsRace() || (Net && Net->Waits())))
	{
		if (!Net) return;
		Net->Before(*this, Dt);
		if (FShaderPrep::HoldsRace() || Net->Waits()) { Net->After(*this); return; }
	}
	else if (Net) Net->Before(*this, Dt);
	Dt = FMath::Min(Dt, 0.05f); // the most the cars themselves move in one picture (MaxPhysicsDeltaTime), so the race never runs ahead of them
	// Use the previous frame's positions, once per frame even when several race beats are due.
	if (Track && Track->TrackName == "DownTheDrain" && !GetWorld()->IsPaused()) FDrainFlood::Tick(*this, Dt);
	ScoreAge += Dt; CallAge += Dt; PlaceAge += Dt; HurtAge += Dt; UsedAge += Dt;
	for (FRaceFeed& F : Feed) F.Age += Dt;
	Feed.RemoveAll([](const FRaceFeed& F) { return F.Age > 3.5f; });
	if (Phase == ERacePhase::Done) DoneAge += Dt;

	if (Phase != ERacePhase::Done && !FRaceFeel::Counts()) bOtherNumbers = true;
	// Driving numbers from the F1 menu count right away, and the rivals keep up with them.
	if (const UTunePanel* Panel = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr; Panel && Panel->Version != SeenTuning && PlayerId >= 0 && !IsTest())
	{
		DressPlayer();
		Hunt.SetCarTop(PlayerTuning().TopSpeed, GarageTop > 0.f ? GarageTop : PlayerTuning().TopSpeed, Upgraded());
		for (FRacer& X : Racers) if (X.Rival) { X.Rival->TuneTo(X.Type, PlayerTuning()); TellTop(X); }
	}

	PlayerKeys(Dt);
	BeatLeft += Dt;
	if (!bBeatStarted) { bBeatStarted = true; BeatLeft = FMath::Max(BeatLeft, RaceBeatStep); }
	while (BeatLeft >= RaceBeatStep - 1e-5f)
	{
		BeatLeft = FMath::Max(BeatLeft - RaceBeatStep, 0.f);
		StepRace(RaceBeatStep);
	}
	if (Net) Net->After(*this);
	DrawItems(BeatLeft);
	DrawBridges(BeatLeft);
	MakeWarnings();
	MakeEffects(Dt);
	Sound->FollowRace(Dt);
}

void ARaceDirector::StepRace(float Step)
{
	for (FRacer& X : Racers)
	{
		if (X.Rival) X.Rival->LatchInput();
		else if (X.Car && X.Car->bAutoDrive) X.Car->LatchAutoInput();
	}
	Clock += Step;
	if (Phase == ERacePhase::Count && Clock >= 0.f)
	{
		Phase = ERacePhase::Race;
		for (FRacer& X : Racers) if (X.Rival) X.Rival->bHold = false; else X.Car->bHold = false;
		if (PlayerId >= 0 && GasAge >= 0.f && GasAge < R("StartWindow"))
		{
			Racers[PlayerId].AddBoost(R("StartBoost"));
			bFlying = true;
			Call = TEXT("FLYING START!"); CallSub = TEXT("Boost for you"); CallAge = 0.f;
		}
	}

	Look();
	NewLap();
	MowCorn(Step);
	Rank(Step);
	Drive(Step);
	FRaceRunUp::Push(*this, Step);
	Watch(Step);
	MoveItems(Step);
	MoveBridges(Step);
	if (bSetup && Live()) StepRules(Step);

	if (EndAt > 0.f && Clock >= EndAt) { EndAt = 0.f; EndRace(); }
	if (Net && Phase == ERacePhase::Done) Final = GetOrder(); // others are still coming in
	if (Phase == ERacePhase::Race && EndAt <= 0.f)
	{
		const bool bAll = !Racers.ContainsByPredicate([](const FRacer& X) { return !X.bFinished; });
		if (bAll || (FirstFinish >= 0.f && Clock - FirstFinish > R("GiveUpSeconds") && (PlayerId < 0 || bBot || Net)) || Clock > MostSeconds) EndRace();
	}
}

void ARaceDirector::Look()
{
	for (FRacer& X : Racers)
	{
		X.Pos = X.Actor()->GetActorLocation();
		X.Vel = X.Actor()->GetVelocity();
		if (X.Fall > 0.f || X.Down > 0.f) continue;
		const FTrackSpot Old = X.Spot;
		Track->Follow(X.Pos, X.Spot);
		if (X.Spot.Cut >= 0 && Old.Cut < 0) ++X.Cuts;
		// Off the side of a pier
		const bool bLeft = Old.Cut >= 0 && X.Spot.Cut < 0 && Old.CutS < Track->Cuts[Old.Cut].Length - 14.f;
		if (bLeft) { X.OffCut = Old.Cut; X.OffCutS = Old.CutS; X.OffUntil = Clock + 2.f; }
		if (X.Spot.Cut >= 0 || Clock > X.OffUntil || (!bLeft && FMath::Abs(X.Spot.U) <= X.Spot.Half + 2.f)) X.OffCut = -1;
		// Whoever flies off fast is still high up at first. Over dry land no water stops them later, so look again until they are down.
		if (X.OffCut >= 0)
		{
			// The nearest stretch of main road can be a hundred metres ahead or behind the pier.
			const FRaceCut& C = Track->Cuts[X.OffCut];
			X.Spot.S = FMath::Lerp(C.Start, C.End, X.OffCutS / C.Length);
			const FVector Pier = Track->At(X.OffCutS, 0.f, X.OffCut, &X.Spot.Dir);
			X.Spot.Right = (FVector::UpVector ^ X.Spot.Dir).GetSafeNormal();
			if (X.Pos.Z < Pier.Z - 150.f) StartFall(X, TEXT("fell off the shortcut"));
		}
		else if (Old.Cut >= 0 && X.Spot.Cut < 0 && Old.CutS > Track->Cuts[Old.Cut].Length - 14.f && X.bPlayer) Award("Shortcut", FString(), TEXT("Clean"));
	}
}

void ARaceDirector::NewLap()
{
	const int32 Lap = PlayerId >= 0 ? Track->LapAt(Racers[PlayerId].Spot.S) : 1;
	if (Lap == ShownLap) return;
	for (const TPair<TWeakObjectPtr<AActor>, int32>& Sign : LapSigns) if (Sign.Key.IsValid()) Sign.Key->SetActorHiddenInGame(Sign.Value != Lap);
	if (Lap > ShownLap && Lap > 1 && Phase == ERacePhase::Race)
	{
		Call = Lap == Track->Laps() ? TEXT("LAST LAP!") : FString::Printf(TEXT("LAP %d!"), Lap);
		CallSub = FString(); CallAge = 0.f;
	}
	ShownLap = Lap;
}

void ARaceDirector::Rank(float Dt)
{
	if (Phase == ERacePhase::Count) return;
	const TArray<int32> Order = GetOrder();
	for (int32 i = 0; i < Order.Num(); ++i)
	{
		FRacer& X = Racers[Order[i]];
		if (i + 1 < X.Place && Clock > 4.f) ++X.Overtakes;
		if (X.bPlayer && X.Place != i + 1) PlaceAge = 0.f;
		X.Place = i + 1;
	}
}

TArray<int32> ARaceDirector::GetOrder() const
{
	TArray<int32> Order;
	for (const FRacer& X : Racers) Order.Add(X.Id);
	Order.Sort([this](int32 A, int32 B)
	{
		const FRacer& X = Racers[A]; const FRacer& Y = Racers[B];
		if (X.bGone != Y.bGone) return Y.bGone;
		if (X.bGone) return X.Time > Y.Time;
		if (X.bFinished != Y.bFinished) return X.bFinished;
		if (X.bFinished) return X.Time < Y.Time;
		return X.Spot.S != Y.Spot.S ? X.Spot.S > Y.Spot.S : A < B;
	});
	return Order;
}

void ARaceDirector::PlayerKeys(float Dt)
{
	if (PlayerId < 0) return;
	FRacer& Me = Racers[PlayerId];
	const APlayerController* PC = Cast<APlayerController>(Me.Car->GetController());
	if (!PC) return;
	const auto Pressed = [PC](EAct A)
	{
		for (int32 D = 0; D < FGameSettings::Devices; ++D)
			if (const FKey K = FGameSettings::Get().KeyOf(A,D); K.IsValid() && PC->WasInputKeyJustPressed(K)) return true;
		return false;
	};
	if (Phase != ERacePhase::Done && Pressed(EAct::RaceAgain) && Clock > -2.f && !Net)
	{
		// Once the race is on, better ask first.
		ARaceController* C = Phase == ERacePhase::Race ? Cast<ARaceController>(Me.Car->GetController()) : nullptr;
		if (C) C->Stop(true, true); else if (ARaceController* Own = bSetup ? Cast<ARaceController>(Me.Car->GetController()) : nullptr) Own->Again(); else Restart();
		return;
	}
	if (Phase == ERacePhase::Count)
	{
		const bool bGas = Me.Car->GetInput().Throttle > 0.5f;
		GasAge = bGas ? (GasAge < 0.f ? 0.f : GasAge + Dt) : -1.f;
	}
	if (Phase == ERacePhase::Race && !Me.bFinished && (Pressed(EAct::RaceItem) || Pressed(EAct::RaceAlt))) UseItem(Me);
}

void ARaceDirector::Drive(float Dt)
{
	// How fast each of them may go next to the player, and who goes after the player
	const int32 Lead = Hunted = Net ? Net->Focus(*this) : PlayerId;
	const float Me = Lead >= 0 ? Racers[Lead].Spot.S : 0.f, Close = R("CatchUpMetres") * 0.1f;
	const FName Model = Lead < 0 ? NAME_None : Racers[Lead].Car ? Racers[Lead].Car->Model().Name : Racers[Lead].Rival->CarName();
	Hunt.CarPace = Model.IsNone() ? 1.f : FRaceData::Get().CarOf(Model);
	Hunt.Help = FRaceData::Get().HelpOf(Course().Name, FRaceFeel::IsFast(), Model);
	if (Phase != ERacePhase::Count && (!Net || Net->IsHost())) Hunt.Step(Racers, *Track, Lead, Clock, Dt, R("Aggression") * RivalFight * (bSetup ? Setup.Rules().Fight * Setup.Speed().Fight : 1.f), R("LevelPace") * FRaceData::Get().PaceOf(Course().Name, FRaceFeel::IsFast()));
	// Nobody waits for the player until the plane has left without them. A rival waits as long as it can afford to and then goes for the door,
	// so it gets there at the last moment: whoever is on board before that is ahead of it as before.
	if (ARacePlane* Plane = Phase == ERacePhase::Race && R("PlaneSpare") >= 0.f ? ARacePlane::Of(GetWorld()) : nullptr)
		for (FRacer& X : Racers)
		{
			if (X.IsHuman() || X.bAway || X.bFinished) continue;
			const float Top = Plane->HurryFor(X, R("PlaneSpare"), R("PlaneHurry")) / FMath::Max(X.Keeps, 0.5f);
			if (Top > X.Top) { X.Top = Top; X.BoostTop = FMath::Max(X.BoostTop, Top); }
		}

	for (FRacer& X : Racers)
	{
		if (X.bAway || (X.bPlayer && !bBot && !X.bFinished && !bMissed)) continue;
		FBuggyInput In;
		if (Phase != ERacePhase::Count && X.Fall <= 0.f && X.Down <= 0.f)
		{
			In = RaceThink(*this, X, Dt);
			if (X.Brain.bUseItem) UseItem(X);
		}
		if (X.bPlayer && bBotStands) { In = FBuggyInput(); In.Throttle = (X.Vel | X.Spot.Dir) > 100.f ? -1.f : 0.f; }
		if (X.bPlayer && bBotBoosts && !In.bDrift && In.Throttle > 0.f) In.bBoost = true;
		if (X.bPlayer) { if (Hands) Hands(In); X.Car->bAutoDrive = true; X.Car->AutoInput = In; continue; }
		X.Rival->Input = In;
		if (X.bFinished) X.Rival->SetSpeed(X.CarTop, X.CarBoost);
		else if (Phase != ERacePhase::Count) X.Rival->SetSpeed(X.Top * RivalSpeed, X.BoostTop * RivalSpeed, FMath::Lerp(1.f, R("ChasePull"), X.Eager));
		const float Gap = Lead >= 0 ? X.Spot.S - Me : 0.f;
		if (Phase == ERacePhase::Race && !X.bFinished && !X.State().bBoosting) X.AddBoost(X.Type.BoostPerSecond * Dt * (Gap < -Close ? 1.6f : Gap > Close ? 0.6f : 1.f));
	}
}

void ARaceDirector::Watch(float Dt)
{
	const float WashSeconds = R("FallSeconds");
	const ARaceBelts* Belts = ARaceBelts::Of(GetWorld());
	for (FRacer& X : Racers)
	{
		X.Mercy -= Dt; X.HitAge += Dt; X.ItemAge += Dt;
		if (X.bAway) continue;
		if (X.Ghost > 0.f)
		{
			X.Ghost -= Dt;
			if (X.Ghost <= 0.f && X.Rival && !X.bFinished) { if (bGhostWaits && !X.Rival->HasRoom()) X.Ghost = 0.05f; else X.Rival->SetGhost(false); }
			else if (X.Ghost <= 0.f && Net && X.bPlayer && !X.bFinished && !Net->EndGhost(*this, X)) X.Ghost = 0.05f;
		}
		if (X.Down > 0.f)
		{
			X.Down -= Dt;
			if (X.Down <= 0.f)
			{
				if (X.Rival) X.Rival->ClimbBackOn();
				X.Health = X.MostHealth * R("ReturnHealth");
				PutBack(X, X.BackSpeed);
			}
			continue;
		}
		if (X.Fall > 0.f)
		{
			X.Fall -= Dt;
			if (X.Fall <= 0.f) PutBack(X, X.BackSpeed);
			continue;
		}
		if (Phase == ERacePhase::Count || X.bFinished) continue;

		// ---- Falls
		const FTrackSpot& P = X.Spot;
		if (P.Cut < 0)
		{
			if (const int32 G = Track->GapAt(P.S, 1.f); G >= 0)
			{
				const float Land = Track->Lips[G] + Track->Gaps[G];
				if (X.Pos.Z < Track->At(Land).Z - 160.f) { StartFall(X, TEXT("missed the jump"), ERaceRecovery::Jump); continue; }
			}
			const bool bOutside = FMath::Abs(P.U) > Track->EdgeAt(P.S) && !Track->BesideCut(X.Pos, P.S, 14.f);
			if (bOutside && X.Away <= 0.f) X.BackS = P.S; // no credit for coasting along outside the level
			X.Away = bOutside ? X.Away + Dt : 0.f;
			const bool bWet = X.State().WaterDepth > 90.f && X.State().GroundedWheels > 0;
			if (P.Above < -7.f || X.Away > 0.7f || bWet || X.Pos.Z < SeaZ - 120.f) { StartFall(X, bWet ? TEXT("in the water") : TEXT("off the course")); continue; }
		}
		else X.Away = 0.f;

		// ---- Going nowhere
		// One rule: a car is stuck when it wants to drive and gets nowhere. What counts is the way it makes by itself.
		// A belt that runs against the race takes way back, so its share is put on top: driving against it is making way.
		const float Back = Belts ? Belts->TakesBack(X) : 0.f;
		X.Mark -= Back * Dt;
		if (P.S > X.Mark + StuckRoom) { X.Mark = P.S; X.MarkAge = 0.f; }
		else if (!X.State().bSpinning) X.MarkAge += Dt;
		if (P.S < X.Mark - 20.f) X.Mark = P.S;
		// From the spot, in any direction: turning round after a hit or backing out of a corner moves a car, hanging somewhere doesn't.
		const FVector Own = X.Vel * 0.01f + P.Dir * Back;
		X.Roam += Own * Dt;
		if (X.Roam.SizeSquared() > FMath::Square(StuckRoom)) { X.Roam = FVector::ZeroVector; X.RoamAge = 0.f; }
		else if (!X.State().bSpinning) X.RoamAge += Dt;
		// On the spot for StuckSeconds and not under way is stuck: under way means it will be that far on within a second.
		// So is no way along the road for three seconds more, whatever the car does there.
		if ((!X.bPlayer || bBot) && ((X.RoamAge > StuckSeconds && Own.SizeSquared() < FMath::Square(StuckRoom)) || X.MarkAge > StuckSeconds + 3.f))
		{
			++X.StuckCount;
			StartFall(X, TEXT("stuck"));
			continue;
		}
		if (X.bPlayer)
		{
			const bool bBack = X.Vel.Size2D() > 400.f && (X.Vel.GetSafeNormal2D() | P.Dir) < -0.4f;
			WrongWay = bBack ? WrongWay + Dt : 0.f;
		}
		if (X.Away <= 0.f && X.OffCut < 0 && P.S >= LineFor(X) && (Phase == ERacePhase::Race || !X.bPlayer)) Finish(X);
	}
	// Keep the wave moving during a long fall. Only cover the whole screen as the car returns.
	const float Left = PlayerId >= 0 ? Racers[PlayerId].Fall : 0.f;
	const float WashSpeed = (1.f - Wipe) / FMath::Max(Left - WashSeconds * 0.3f, Dt);
	Wipe = FMath::FInterpConstantTo(Wipe, Left > 0.f ? 1.f : 0.f, Dt, Left > 0.f ? WashSpeed : 3.5f);
}

void FRacer::PlanRecovery(const ARaceTrack& Road, float TopSpeed, ERaceRecovery Cause)
{
	const bool bAsked = Cause == ERaceRecovery::Asked, bOut = Cause == ERaceRecovery::Wipeout;
	const float Back = R("ReturnBack"), Along = float(Vel | Spot.Dir.GetSafeNormal2D()) * .01f;
	const float Limit = R("ReturnLimit"), Delay = FMath::Min(Limit, bOut ? R("WipeoutSeconds") : R("FallSeconds"));
	const float Pace = FMath::Max(TopSpeed * R("ReturnPace"), 1.f);
	BackSpeed = FMath::Min(R("RespawnSpeed"), FMath::Clamp(Along, 0.f, TopSpeed) * R("ReturnSpeed"));
	BackU = 0.f;
	BackCut = OffCut >= 0 ? OffCut : Spot.Cut;
	const float From = Away > 0.f ? FMath::Min(Spot.S, BackS) : Spot.S;
	BackS = FMath::Max(Road.First, From - Back);
	if (Road.Cuts.IsValidIndex(BackCut))
	{
		// The shortcut has its own metres. Never push a car forward to get it past the fork.
		const FRaceCut& C = Road.Cuts[BackCut];
		const float OnCut = OffCut >= 0 ? OffCutS : Spot.CutS;
		if (OnCut - Back > 6.f) BackS = OnCut - Back; // Follow keeps a car on the shortcut beyond 6 m
		else { BackCut = -1; BackS = FMath::Min(BackS, C.Start); }
	}
	if (BackCut < 0)
	{
		const float RunUp = R("ReturnRunUp"), Clearance = R("ReturnLanding");
		for (int32 i = 0; i < Road.Lips.Num(); ++i)
		{
			const float Lip = Road.Lips[i], Land = Lip + Road.Gaps[i];
			if (BackS >= Land + Clearance || From < Lip - RunUp) continue;
			// Spend a long knockout driving the run-up again. A missed jump always gets a landing.
			const bool bRetry = bOut && From < Land && Land + Clearance - From > (Limit - Delay) * Pace;
			if (From >= Land && bAsked) BackS = FMath::Min(From, Land + Clearance);
			else if (bAsked || bRetry || (From <= Lip && Cause != ERaceRecovery::Jump)) BackS = FMath::Min(BackS, Lip - RunUp);
			else BackS = Land + Clearance;
			break;
		}
	}
	// Only a real fall or hit over a hole can move a car forward. Pay for the missing
	// metres and the landing on top of the same penalty as on solid ground.
	const float Skip = BackCut < 0 ? FMath::Max(0.f, BackS - From) : 0.f;
	const float Crossing = Skip / Pace;
	// On the longest misses give up some momentum instead of leaving the driver waiting.
	if (Crossing > Limit - Delay) BackSpeed *= (Limit - Delay) / Crossing;
	const float Wait = FMath::Min(Limit, Delay + Crossing);
	if (bOut) Down = Wait; else Fall = Wait;
	if (!bAsked) Mercy = FMath::Max(Mercy, Wait + R("ReturnShield"));
}

void ARaceDirector::StartFall(FRacer& X, const TCHAR* Why, ERaceRecovery Cause)
{
	if (X.bAway || X.Fall > 0.f || X.Down > 0.f || X.bFinished) return;
	if (Cause == ERaceRecovery::Asked && X.State().bSpinning) return; // don't cancel a hit with the reset key
	++X.Falls;
	X.Troubles.Add(FString::Printf(TEXT("%s at %.0f m, %.1f m to the side"), Why, X.Spot.S, X.Spot.U));
	X.PlanRecovery(*Track, X.bPlayer ? PlayerTuning().TopSpeed : X.CarTop, Cause);
	if (X.Pos.Z < SeaZ + 250.f) Noise("race_wave_hit", X.Pos);
	else if (X.Rival && X.HitAge < 3.f) Bang(X, TEXT("off"));
	if (X.Pos.Z < SeaZ + 250.f) Splash(FVector(X.Pos.X, X.Pos.Y, SeaZ + 10.f), 1.3f, Foam, 34);
	else Bits(X.Pos, 1.f, Dust, 14, 300.f);
	if (X.bPlayer && Cause != ERaceRecovery::Asked && X.Car)
		if (ARaceController* PC = Cast<ARaceController>(X.Car->GetController()))
			PadRumble::Pulse(PC, PC->UsingGamepad(), PadRumble::EKind::Crash, 0.75f);
	if (X.HitBy == PlayerId && PlayerId >= 0 && !X.bPlayer && X.HitAge < 3.f) { Award("Shove", NameOf(X.Id) + TEXT(" is gone")); X.HitBy = -1; }
}

void ARaceDirector::PutBack(FRacer& X, float Speed)
{
	X.Fall = X.Away = 0.f;
	X.OffCut = -1;
	++X.Puts;
	const float S = X.BackS;
	// The emptiest of three lanes
	float U = X.BackU;
	if (X.BackCut < 0)
	{
		float Best = -1.f;
		for (const float Try : { X.BackU, X.BackU - 4.f, X.BackU + 4.f })
		{
			float Room = 30.f;
			for (const FRacer& O : Racers) if (O.Id != X.Id) Room = FMath::Min(Room, (float)FVector::Dist2D(O.Pos, Track->At(S, Try)) * 0.01f);
			if (Room > Best + 0.5f) { Best = Room; U = Try; }
		}
	}
	FVector Dir;
	const FVector At = Track->At(S, U, X.BackCut, &Dir);
	X.PutAt(At + FVector(0, 0, 20), Dir, Speed);
	X.Vel = X.State().Velocity;
	X.Pos = At;
	X.Spot.S = X.BackCut >= 0 ? FMath::Lerp(Track->Cuts[X.BackCut].Start, Track->Cuts[X.BackCut].End, S / Track->Cuts[X.BackCut].Length) : S;
	X.Spot.Cut = X.BackCut;
	X.Spot.CutS = X.BackCut >= 0 ? S : 0.f;
	Track->Follow(At + FVector(0, 0, 80), X.Spot);
	X.MarkAge = X.RoamAge = 0.f; X.Mark = X.Spot.S; X.Roam = FVector::ZeroVector;
	X.Brain.Lane = U; X.Brain.DriftSide = 0.f; X.Brain.Slip = FRaceBrain::ESlip::None; X.Brain.bTakeCut = X.BackCut >= 0;
	X.Brain.BlockTime = X.Brain.BackTime = X.Brain.BackRest = X.Brain.BackStall = 0.f; X.Brain.BackTries = 0; X.Brain.BlockFrom = FVector::ZeroVector;
	if (X.BackCut >= 0) X.Brain.CutAsked = X.BackCut;
	if (X.Rival) { X.Rival->SetGhost(true); X.Ghost = R("ReturnGhost"); }
	else if (Net) { Net->Ghost(X, true); X.Ghost = R("ReturnGhost"); }
	Splash(At + FVector(0, 0, 40), 0.7f, HasSea() ? Foam : Dust, 16);
}

float ARaceDirector::LineFor(const FRacer& X) const
{
	const ARacePlane* Plane = ARacePlane::Of(GetWorld());
	return Plane ? Plane->LineFor(*this, X, Track->Length) : Track->Length;
}

void ARaceDirector::Finish(FRacer& X)
{
	X.bFinished = true;
	// Two in the same frame: whoever is further past the line was there first.
	X.Time = Clock - FMath::Clamp((X.Spot.S - LineFor(X)) / FMath::Max((float)X.Vel.Size() * 0.01f, 1.f), 0.f, 0.05f);
	if (FirstFinish < 0.f) FirstFinish = Clock;
	if (X.Rival) X.Rival->SetGhost(true); // finished racers never block the line
	if (Net) { Net->TellFinish(X); if (X.bPlayer) { Net->Ghost(X, true); EndAt = Clock + 0.5f; } }
	else if (X.bPlayer) EndRace();
}

void ARaceDirector::EndRace()
{
	if (Phase == ERacePhase::Done) return;
	Phase = ERacePhase::Done;
	DoneAge = 0.f;
	Warnings.Reset();
	if (PlayerId < 0) return;
	const FRacer& Me = Racers[PlayerId];
	Rank(0.f);
	// The others drive on, and this car isn't in their way.
	if (Net && !Me.bFinished) { Net->Ghost(Racers[PlayerId], true); if (Me.Car) Me.Car->bHold = true; }
	const int32 Place = Me.Place;
	Final = GetOrder();
	Sound->Finish(Place == 1 && Me.bFinished);
	int32 Total = 0;
	const auto Line = [&](const FString& Text, int32 Points) { ResultLines.Add({ Text, Points }); Total += Points; };
	const auto Clock2 = [](float T) { T = FMath::RoundToFloat(T * 10.f) / 10.f; return FString::Printf(TEXT("%d:%04.1f"), (int32)T / 60, FMath::Fmod(T, 60.f)); };
	if (bFromMoment) { ResultLines.Add({ TEXT("Practice from a report"), 0, TEXT("-") }); return; }
	if (bSetup && !Net) { EndSetup(); return; }
	if (bFoundCart) ResultLines.Add({ TEXT("Shopping cart, beside your buggy"), 0, TEXT("Unlocked!") });
	if (bTried) { ResultLines.Add({ TEXT("Started midway, so it doesn't count"), 0, TEXT("-") }); return; }
	if (!Me.bFinished && !bMissed) return;
	UProfile* Mine = IsTest() ? nullptr : UProfile::Get(this);
	if (bMissed) { ResultLines.Add({ TEXT("You weren't on it"), 0, TEXT("-") }); return; } // like running out of time: no finish, no points
	else
	{
		bNewBest = !bOtherNumbers && FRaceFeel::Counts() && (BestTime <= 0.f || Me.Time < BestTime);
		ResultLines.Add({ bNewBest && BestTime > 0.f ? TEXT("Your time, a new record!") : BestTime > 0.f && !bNewBest ? FString::Printf(TEXT("Your time. Best: %s"), *Clock2(BestTime)) : FString(TEXT("Your time")), 0, Clock2(Me.Time) });
		if (bNewBest) BestTime = Me.Time;
	}
	const bool bWon = Place == 1 && !bMissed;
	if (Mine && !Net) FTrophyWatch::RaceEnds(*this, bOtherNumbers);
	const FPay Paid = Mine ? Mine->FinishRace(Net ? FName("Online") : Track->TrackName, bWon, StyleHits,
		bNewBest ? FRaceFeel::RecordNow(Track->TrackName) : NAME_None, BestTime) : FPay();
	if (Mine && !Net) FTrophyWatch::RaceEnded(Track->TrackName, Me.Car ? Me.Car->Model().Name : NAME_None, bWon, Place == Racers.Num(), StyleHits, Me.Time, bNewBest);
	if (Paid.bFirstWin) Line(TEXT("First win here"), Pay("RaceFirstWin"));
	if (bWon) Line(TEXT("Winning and finishing"), Pay("RaceWin") + Pay("RaceFinish")); else Line(TEXT("Finishing at all"), Pay("RaceFinish"));
	Line(FString::Printf(TEXT("Style hits: %d of %d"), FMath::Min(StyleHits, FMath::RoundToInt(Pay("RaceMostStyleHits"))), FMath::RoundToInt(Pay("RaceMostStyleHits"))), Score);
	GaragePoints = Total;
}

const FRaceTrackRow& ARaceDirector::Course() const { return FRaceData::Get().Track(Track ? Track->TrackName : NAME_None); }

float ARaceDirector::BestOn(FName Course)
{
	for (const TCHAR* Extra : { TEXT(""), TEXT(".new"), TEXT(".copy") })
	{
		FString Text;
		if (!FFileHelper::LoadFileToString(Text, *RecordFile(Course, Extra))) continue;
		Text.TrimStartAndEndInline();
		if (Text.IsEmpty() || !Text.IsNumeric()) continue;
		const double V = FCString::Atod(*Text);
		if (FMath::IsFinite(V) && V > 0.0 && V <= 86400.0) return float(V);
	}
	return 0.f;
}

bool ARaceDirector::WriteBest(FName Course, float SecondsTaken)
{
	if (FSafeFile::bPretendFull || Course.IsNone() || !FMath::IsFinite(SecondsTaken) || SecondsTaken <= 0.f || SecondsTaken > 86400.f) return false;
	const FString Text = FString::SanitizeFloat(SecondsTaken), Main = RecordFile(Course), New = RecordFile(Course, TEXT(".new"));
	FString Back;
	IFileManager& Files = IFileManager::Get();
	if (!FFileHelper::SaveStringToFile(Text, *New, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) || !FFileHelper::LoadFileToString(Back, *New) || Back != Text)
	{
		Files.Delete(*New);
		return false;
	}
	if (!Files.Move(*Main, *New)) return false;
	Files.Copy(*RecordFile(Course, TEXT(".copy")), *Main);
	return true;
}

void ARaceDirector::Noise(FName What, const FVector& Where, float Volume, float Pitch)
{
	if (PlayerId >= 0 && Sound) Sound->Say(What, &Where, Volume, Pitch);
}

void ARaceDirector::Bang(const FRacer& Rival, const TCHAR* How) { Noise(*FString::Printf(TEXT("ram_%s_%s"), URaceSound::Kind(Rival.Type.Name), How), Rival.Pos); }

int32 ARaceDirector::StyleMost() const { return FMath::RoundToInt(Pay("RaceStyleHit") * Pay("RaceMostStyleHits")); }

void ARaceDirector::GiveItem(ERaceItem Item) { if (PlayerId >= 0) { Racers[PlayerId].Item = Item; Racers[PlayerId].ItemAge = 0.f; } }
void ARaceDirector::WipeOutPlayer() { if (PlayerId >= 0 && Phase == ERacePhase::Race && Racers[PlayerId].Down <= 0.f && Racers[PlayerId].Fall <= 0.f) WipeOut(Racers[PlayerId], FVector(0, 0, 300)); }

void ARaceDirector::StartFrom(float S)
{
	Restart();
	if (S < 1.f) return; // from the grid it is a race like any other
	bTried = true; // a shorter one sets no records
	Phase = ERacePhase::Race;
	Clock = S / 19.f;
	static const float Ahead[7] = { 8, 14, 20, 26, -8, -14, -20 };
	int32 k = 0;
	for (FRacer& X : Racers)
	{
		const int32 i = X.bPlayer ? -1 : k++;
		const float At = FMath::Clamp(S + (i < 0 ? 0.f : Ahead[i % 7]), 1.f, Track->Length - 30.f), U = i < 0 ? 0.f : i % 2 ? 4.f : -4.f;
		FVector Dir;
		const FVector P = Track->At(At, U, -1, &Dir);
		X.PutAt(P + FVector(0, 0, 20), Dir, 17.f);
		X.Pos = P; X.Vel = Dir * 1700.f;
		X.Spot = FTrackSpot(); X.Spot.S = At;
		Track->Follow(P + FVector(0, 0, 80), X.Spot);
		X.Mark = X.Spot.S; X.Brain.Lane = U;
		if (X.Rival) X.Rival->bHold = false; else X.Car->bHold = false;
	}
	const TArray<int32> Order = GetOrder();
	for (int32 i = 0; i < Order.Num(); ++i) Racers[Order[i]].Place = i + 1;
}

void ARaceDirector::StartOnCut(int32 Cut, float CutS, const FVector& Near)
{
	if (!Track->Cuts.IsValidIndex(Cut)) { StartFrom(FMath::Max(Track->Find(Near).S - 60.f, 1.f)); return; }
	StartFrom(FMath::Max(Track->Cuts[Cut].Start, 1.f));
	if (PlayerId < 0) return;
	FRacer& Me = Racers[PlayerId];
	Me.BackCut = Cut; Me.BackS = FMath::Clamp(CutS, 20.f, Track->Cuts[Cut].Length - 20.f); Me.BackU = 0.f;
	PutBack(Me, 14.f);
	Me.Mark = Me.Spot.S;
}

void ARaceDirector::CheerFind(const FVector& At, bool bLast)
{
	for (const FLinearColor& C : { FLinearColor(1.f, .55f, .05f), FLinearColor(.05f, .6f, .55f), FLinearColor(.9f, .15f, .1f), FLinearColor(1.f, .85f, .5f) }) Bits(At, .8f, C, 12, 700.f);
	Noise("cart_wheel", At);
	if (!bLast) return;
	bFoundCart = true;
	// After the last wheel's own sound, as in a round.
	FTimerHandle T;
	GetWorldTimerManager().SetTimer(T, FTimerDelegate::CreateWeakLambda(this, [this, PickedIn = Runs] { if (Runs == PickedIn && Sound) Sound->Say("unlock_new"); }), 1.2f, false);
}

// ---------------------------------------------------------------- hits

void ARaceDirector::Touch(ARaceRival* Rival, AActor* Other, const FVector& Point, const FVector& Normal)
{
	FRacer* A = ByActor(Rival);
	FRacer* B = ByActor(Other);
	if (!A || !B || !Live() || A->Down > 0.f || B->Down > 0.f || A->Fall > 0.f || B->Fall > 0.f || A->bFinished || B->bFinished) return;
	const uint32 Pair = FMath::Min(A->Id, B->Id) * 16 + FMath::Max(A->Id, B->Id);
	if (const float* Last = Bumped.Find(Pair); Last && Clock - *Last < 0.45f) return;

	// ---- Coming down on someone
	FRacer* Over = A->Pos.Z > B->Pos.Z ? A : B;
	FRacer* Under = Over == A ? B : A;
	if (FMath::Abs(Normal.Z) > 0.55f && Over->State().AirTime > 0.3f && Over->Vel.Z < -150.f && Over->Pos.Z - Under->Pos.Z > 55.f)
	{
		Bumped.Add(Pair, Clock);
		int32 Count = 0;
		if (Over->bAway) return; // their game says so
		if (Under->bAway)
		{
			Net->TellStomp(*this, *Over, *Under);
			Over->Knock(FVector(0, 0, 520.f - Over->Vel.Z * 0.6f), 0.f, 1.f);
			Splash(Point, 1.1f, Foam);
			return;
		}
		if (Hit(*Under, Over->Id, Under->bPlayer ? 20.f : 200.f, FVector(0, 0, 50), 1.1f, "Stomp", Count))
		{
			Over->Knock(FVector(0, 0, 520.f - Over->Vel.Z * 0.6f), 0.f, 1.f);
			Bang(A->bPlayer || (!Under->bPlayer && Under == B) ? *B : *A, TEXT("hit"));
			Splash(Point, 1.1f, Foam);
		}
		return;
	}

	FVector N = Normal.GetSafeNormal2D();
	if (N.IsNearlyZero()) N = (B->Pos - A->Pos).GetSafeNormal2D();
	const float PushA = (A->Vel | N) * 0.01f, PushB = -(B->Vel | N) * 0.01f;
	const float Closing = PushA + PushB;
	if (Closing < R("RamMinSpeed")) return;
	Bumped.Add(Pair, Clock);

	// Whoever drives into the other one did it. A rival in the middle of an attack always did, also when it swings in from a little ahead.
	const auto Struck = [](const FRacer& X) { return X.Brain.Hunt.IsOn() && !X.Brain.Hunt.IsWarning() && (X.Brain.Hunt.Move == EHuntMove::Ram || X.Brain.Hunt.Move == EHuntMove::Tail); };
	const bool bByA = A->bPlayer && Struck(*B) ? false : B->bPlayer && Struck(*A) ? true : PushA >= PushB;
	FRacer& By = bByA ? *A : *B;
	FRacer& To = bByA ? *B : *A;
	if (By.bAway) return; // whether that was a ram is for the one who drove into the other to say
	const FVector Way = bByA ? N : -N;
	const float Weight = 2.f * By.Mass() / (By.Mass() + To.Mass());
	const float Power = Closing * R("RamPush") * Weight * By.Type.RamPower * (By.State().bBoosting ? R("BoostRam") : 1.f) * (To.IsHuman() && By.Brain.Hunt.IsOn() ? R("HuntPower") : 1.f);
	const FVector Side = To.Spot.Right * ((Way | To.Spot.Right) != 0.f ? FMath::Sign(Way | To.Spot.Right) : 1.f);
	// A hit from behind would only help the victim along, so most of it goes sideways.
	const float Along = FMath::Abs(Way | To.Spot.Dir);
	const FVector Shove = (FMath::Lerp(Way, Side, Along * 0.75f)).GetSafeNormal2D();
	const float SpinS = Power > R("RamSpin") ? FMath::Clamp(Power / 7.f, 0.8f, 1.4f) : 0.f;
	int32 Count = 0;
	Bang(By.bPlayer ? To : By, Closing > 12.f ? TEXT("off") : Closing > 5.f ? TEXT("hit") : TEXT("light"));
	if (Power <= 1.2f) return;
	const float Damage = Bonuses.RamHit(By.bPlayer, To.bPlayer, By.Type.RamDamage) * FMath::Clamp(Power / 5.f, 0.35f, 1.8f);
	const FVector Push = Shove * FMath::Min(Power, 11.f) * 100.f + FVector(0, 0, FMath::Min(Power, 8.f) * 28.f);
	const FName Points = Power > 3.f ? FName("Ram") : NAME_None;
	if (To.bAway) { if (To.Mercy <= 0.f) { Net->TellRam(*this, By, To, Damage, Push, SpinS, Points, Point); RamSparks(By, To, Point, Power); } }
	else if (Hit(To, By.Id, Damage, Push, SpinS, Points, Count)) { ++To.Rammed; RamSparks(By, To, Point, Power); }
}

bool ARaceDirector::Hit(FRacer& V, int32 By, float Damage, const FVector& Push, float SpinSeconds, FName Points, int32& Victims)
{
	if (!Live() || V.bAway || V.Down > 0.f || V.Fall > 0.f || V.bFinished) return false;
	if (V.Mercy > 0.f) return false;
	if (V.bPlayer && !Bonuses.TakeHit(Damage, bFirstHitTaken))
	{
		V.Mercy = R("MercySeconds");
		Call = TEXT("BLOCKED!"); CallSub = TEXT("First hit ignored"); CallAge = 0.f;
		return false;
	}
	if (!V.bPlayer || !bEndlessHealth || IsTest()) V.Health -= Damage;
	if (V.bPlayer) { HurtAge = 0.f; if (Damage > 5.f) Noise("car_hit", V.Pos); }
	V.HitBy = By; V.HitAge = 0.f;
	++V.HitsTaken;
	if (SpinSeconds > 0.f || Damage > 8.f) V.Mercy = V.bPlayer ? R("MercySeconds") + SpinSeconds : 0.7f + SpinSeconds;
	const float Side = (Push | V.Spot.Right) >= 0.f ? 1.f : -1.f;
	V.Brain.Anger = 0.f; V.Brain.DriftSide = 0.f;
	if (Racers.IsValidIndex(By) && By != V.Id)
	{
		if (Racers[By].bAway) ++Racers[By].Hits;
		// Whoever was hit remembers it.
		if (!V.IsHuman() && Racers[By].IsHuman()) { V.Brain.Hunt.Grudge = 12.f; V.Shaken = R("HitLasts"); }
		else if (!V.bPlayer && V.Brain.Dice.FRand() < V.Row.Fight) { V.Brain.Target = By; V.Brain.Anger = 1.4f + SpinSeconds; }
	}
	++Victims;
	const bool bOut = V.Health <= 0.f;
	if (bOut) WipeOut(V, Push);
	else
	{
		V.Knock(Push, SpinSeconds, Side);
		if (V.bPlayer && V.Car)
			if (ARaceController* PC = Cast<ARaceController>(V.Car->GetController()))
			{
				const bool bItem = Points == "Balloon" || Points == "Banana" || Points == "Wave" || Points == "Bridge";
				PadRumble::Pulse(PC, PC->UsingGamepad(), bItem ? PadRumble::EKind::ItemHit : PadRumble::EKind::Hit);
			}
	}
	if (By == PlayerId && PlayerId >= 0 && !V.bPlayer && Racers[PlayerId].Car)
		if (ARaceController* PC = Cast<ARaceController>(Racers[PlayerId].Car->GetController()))
			PadRumble::Pulse(PC, PC->UsingGamepad(), PadRumble::EKind::Hit, bOut ? 0.9f : 0.75f);
	if (Racers.IsValidIndex(By) && By != V.Id && !Racers[By].bAway) Scored(Racers[By], V, Points, bOut, Victims);
	if (Net) Net->TellHurt(V, By, Points, bOut, Clock);
	return true;
}

void ARaceDirector::Scored(FRacer& By, const FRacer& V, FName Points, bool bOut, int32 Victims)
{
	++By.Hits;
	if (Points != NAME_None) By.AddBoost(R("HitBoost"));
	if (!By.bPlayer || V.bPlayer) return;
	if (Points == "Ram") By.AddBoost(R("RamBoost")); // swinging out for a ram costs time, and this brings it back
	if (Points == NAME_None) return;
	Award(Points, bOut ? NameOf(V.Id) + TEXT(" wiped out") : NameOf(V.Id));
	if (Points == "Ram" && bOut) { Call = TEXT("WIPEOUT!"); CallSub = NameOf(V.Id) + TEXT(" went flying"); CallAge = 0.f; }
	if (Points == "Bridge") CallSub = Victims == 1 ? TEXT("1 racer flattened") : FString::Printf(TEXT("%d racers flattened"), Victims);
}

void ARaceDirector::RamSparks(const FRacer& By, const FRacer& To, const FVector& Point, float Power)
{
	Bits(Point, 0.5f + Power * 0.08f, FMath::RandBool() ? Mustard : Dust, 8 + FMath::Min(Power, 10.f), 240.f);
}

void ARaceDirector::WipeOut(FRacer& X, const FVector& Push)
{
	++X.Wipeouts;
	X.PlanRecovery(*Track, X.bPlayer ? PlayerTuning().TopSpeed : X.CarTop, ERaceRecovery::Wipeout);
	if (X.Rival) Bang(X, TEXT("off")); else Noise("car_wrecked", X.Pos);
	if (X.Spot.S < 90.f || X.Spot.S > Track->Length - 90.f) Noise("race_crowd_ooh", X.Pos);
	if (X.Rival) X.Rival->Wipeout(Push, Dice.FRand() < 0.5f ? 1.f : -1.f);
	else
	{
		X.Knock(Push * 0.5f + FVector(0, 0, 560), 1.6f, 1.f);
		if (X.Car) if (ARaceController* PC = Cast<ARaceController>(X.Car->GetController())) PadRumble::Pulse(PC, PC->UsingGamepad(), PadRumble::EKind::Crash);
		Call = TEXT("WIPEOUT!"); CallSub = TEXT("Shake it off"); CallAge = 0.f;
	}
	Splash(X.Pos, 1.2f, HasSea() ? Foam : Dust, 30);
}

void ARaceDirector::Award(FName Key, const FString& Sub, const FString& Worth)
{
	const FRacePointRow* Row = FRaceData::Get().Points.Find(Key);
	if (!Row) return;
	if (!Row->Call.IsEmpty()) { Call = Row->Call; CallSub = Sub; CallAge = 0.f; }
	int32 Won = 0;
	if (Row->Hits > 0)
	{
		const int32 Before = Score;
		StyleHits += Row->Hits;
		Score = FMath::Min(FMath::RoundToInt(StyleHits * Pay("RaceStyleHit")), StyleMost());
		Won = Score - Before;
		ScoreAge = 0.f;
	}
	// Several victims of the same thing share a line.
	if (Row->Hits > 0 && Feed.Num() && Feed[0].Key == Key && Feed[0].Age < 0.7f)
	{
		FRaceFeed& F = Feed[0];
		++F.Count; F.Age = 0.f;
		F.Text = FString::Printf(TEXT("%s, %d hits"), *Row->Title, F.Count);
		if (Won) F.Worth = FString::Printf(TEXT("+%d"), FCString::Atoi(*F.Worth) + Won);
		return;
	}
	Feed.Insert({ Row->Title, Row->Hits <= 0 ? Worth : Won ? FString::Printf(TEXT("+%d"), Won) : FString(TEXT("Full!")), 0.f, Key }, 0);
	if (Feed.Num() > 3) Feed.SetNum(3);
}

void ARaceDirector::Landed(FRacer& X, const FBuggyLanding& L)
{
	if (!Live() || X.bFinished || X.bAway) return;
	const int32 Tricks = FMath::FloorToInt(FMath::Abs(L.Flips) + 0.3f) + FMath::FloorToInt(FMath::Abs(L.Spins) + 0.3f);
	if (!L.bClean || !Tricks) return;
	if (X.bPlayer) Award("Trick", FString(), TEXT("Boost"));
	else X.AddBoost(0.25f * Tricks);
}

// ---------------------------------------------------------------- items

int32 ARaceDirector::BoxAhead(float From, float To, float Lane, float& OutS) const
{
	int32 Best = -1;
	float Near = 1e9f;
	for (int32 i = 0; i < Boxes.Num(); ++i)
	{
		const FItemBox& B = Boxes[i];
		if (B.Away > 0.f) continue;
		const float At = Track->SameSpot(B.S, From);
		if (At < From || At > To) continue;
		const float Far = FMath::Abs(B.U - Lane) + (At - From) * 0.5f;
		if (Far < Near) { Near = Far; Best = i; OutS = At; }
	}
	return Best;
}

int32 ARaceDirector::PlateAhead(float S, float Reach) const
{
	for (int32 i = 0; i < Bridges.Num(); ++i)
		if (const float To = Track->SameSpot(Track->Bridges[i], S) - 6.f - S; Bridges[i].Stage == FRaceBridge::EStage::Ready && To > 0.f && To < Reach) return i;
	return -1;
}

int32 ARaceDirector::CountBehind(const FRacer& Me, float Near, float Far, bool& bPlayer) const
{
	int32 N = 0;
	for (const FRacer& O : Racers)
	{
		const float D = Me.Spot.S - O.Spot.S;
		if (O.Id == Me.Id || D < Near || D > Far || O.Down > 0.f || O.Fall > 0.f) continue;
		++N;
		bPlayer |= O.bPlayer;
	}
	return N;
}

float ARaceDirector::BananaAhead(const FRacer& Me, float Near, float Far) const
{
	for (const FRaceThing& T : Things)
	{
		if (T.Kind != ERaceItem::Banana || T.S - Me.Spot.S < Near || T.S - Me.Spot.S > Far || FMath::Abs(T.U - Me.Spot.U) > 2.2f) continue;
		// Some see it, some don't. The same racer always makes the same call about the same banana.
		if (FMath::Frac(FMath::Sin(Me.Id * 12.9f + T.S * 7.7f) * 4375.5f) < 0.45f) continue;
		return T.U + (T.U > 0.f ? -3.2f : 3.2f);
	}
	return 0.f;
}

bool ARaceDirector::WorthUsing(const FRacer& Me) const
{
	bool bP = false;
	const auto Ahead = [&](float Reach) { return Racers.ContainsByPredicate([&](const FRacer& O) { const float D = O.Spot.S - Me.Spot.S; return O.Id != Me.Id && !O.bFinished && O.Down <= 0.f && O.Mercy <= 0.f && D > 8.f && D < Reach; }); };
	switch (Me.Item)
	{
	case ERaceItem::Balloon: return Ahead(FRaceData::Get().Items[1].Reach * 0.75f);
	case ERaceItem::Banana: return CountBehind(Me, 5.f, 30.f, bP) > 0;
	case ERaceItem::Wave: return Ahead(38.f);
	case ERaceItem::Gull: return Me.Place > 2;
	default: return false;
	}
}

UStaticMeshComponent* ARaceDirector::TakeProp(UStaticMesh* Mesh)
{
	UStaticMeshComponent* C = nullptr;
	// Rather one that already wears this model, because then nothing about it is new.
	for (UStaticMeshComponent* P : Props) if (!P->IsVisible() && (!C || P->GetStaticMesh() == Mesh)) { C = P; if (P->GetStaticMesh() == Mesh) break; }
	if (!C)
	{
		C = NewObject<UStaticMeshComponent>(this);
		C->SetupAttachment(RootComponent);
		C->RegisterComponent();
		C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		C->SetGenerateOverlapEvents(false);
		C->SetCanEverAffectNavigation(false);
		Props.Add(C);
	}
	C->SetStaticMesh(Mesh);
	C->SetWorldScale3D(FVector::OneVector);
	C->SetVisibility(true);
	return C;
}

USkeletalMeshComponent* ARaceDirector::TakeGull()
{
	for (USkeletalMeshComponent* P : Gulls) if (!P->IsVisible()) { P->SetVisibility(true); return P; }
	USkeletalMeshComponent* G = NewObject<USkeletalMeshComponent>(this);
	G->SetupAttachment(RootComponent);
	G->RegisterComponent();
	G->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	G->SetGenerateOverlapEvents(false);
	G->SetCanEverAffectNavigation(false);
	G->SetSkeletalMeshAsset(Load<USkeletalMesh>(TEXT("/Game/Art/Race/Seagull/Gull.Gull")));
	Gulls.Add(G);
	return G;
}

void ARaceDirector::ReadyItems()
{
	if (Meshes.IsEmpty()) return;
	// All of them first and hidden after that, or each would take the one before it.
	TArray<UStaticMeshComponent*> Made;
	for (const TCHAR* Name : { TEXT("WaterBalloon"), TEXT("BananaBoard"), TEXT("MiniWave") }) Made.Add(TakeProp(Meshes[Name]));
	for (UStaticMeshComponent* C : Made) C->SetVisibility(false);
	TakeGull()->SetVisibility(false);
}

void ARaceDirector::Drop(FRaceThing& T) { if (T.Look) T.Look->SetVisibility(false, true); T.Look = nullptr; T.Kind = ERaceItem::None; }

void ARaceDirector::ShowItem(FRaceThing& T)
{
	if (T.Kind == ERaceItem::Gull)
	{
		USkeletalMeshComponent* G = TakeGull();
		if (UAnimSequence* Fly = Load<UAnimSequence>(TEXT("/Game/Art/Race/Seagull/Gull_Fly.Gull_Fly"))) G->PlayAnimation(Fly, true);
		T.Look = G;
	}
	else if (T.Kind == ERaceItem::Balloon) T.Look = TakeProp(Meshes["WaterBalloon"]);
	else if (T.Kind == ERaceItem::Banana) T.Look = TakeProp(Meshes["BananaBoard"]);
	else if (T.Kind == ERaceItem::Wave) T.Look = TakeProp(Meshes["MiniWave"]);
	if (T.Look) T.Look->SetWorldLocation(T.Pos);
}

void ARaceDirector::UseItem(FRacer& X)
{
	if (X.Item == ERaceItem::None || X.ItemAge < 0.f || X.Down > 0.f || X.Fall > 0.f) return;
	const FRaceItemRow& Row = FRaceData::Get().Items[(int32)X.Item];
	FRaceThing T;
	T.Kind = X.Item;
	T.Owner = X.Id;
	T.From = T.Pos = X.Pos + FVector(0, 0, 130);
	T.S = X.Spot.S; T.U = X.Spot.U; T.Cut = X.Spot.Cut;
	X.Item = ERaceItem::None;
	switch (T.Kind)
	{
	case ERaceItem::Balloon:
	{
		// The closest one roughly ahead. Nobody there: it just flies forward.
		float Best = 1e9f;
		// A player who looks behind throws behind.
		const float Way = X.bPlayer && X.Car->View.LooksBack() ? -1.f : 1.f;
		const FVector Fwd = (X.Vel.Size2D() > 300.f ? X.Vel.GetSafeNormal2D() : X.Actor()->GetActorForwardVector()) * Way;
		for (const FRacer& O : Racers)
		{
			const FVector To = O.Pos - X.Pos;
			const float D = To.Size2D() * 0.01f;
			if (O.Id == X.Id || O.bFinished || O.Fall > 0.f || O.Down > 0.f || D > Row.Reach || (To.GetSafeNormal2D() | Fwd) < 0.75f) continue;
			// Rivals would rather hit the player than each other.
			const float Far = D * (O.Mercy > 0.f ? 3.f : 1.f) * (O.bPlayer ? 0.5f : 1.f);
			if (Far < Best) { Best = Far; T.Target = O.Id; }
		}
		const float Dist = T.Target >= 0 ? FVector::Dist2D(Racers[T.Target].Pos, X.Pos) * 0.01f : 38.f;
		T.Life = FMath::Clamp(Dist / Row.Speed + 0.35f, 0.5f, 1.7f);
		T.To = T.Target >= 0 ? Racers[T.Target].Pos : Track->At(FMath::Max(X.Spot.S + Way * 38.f + X.Vel.Size2D() * 0.006f, 0.f), X.Spot.U * 0.8f);
		break;
	}
	case ERaceItem::Banana:
	{
		const FVector Back = X.Pos - X.Actor()->GetActorForwardVector().GetSafeNormal2D() * 330.f;
		FTrackSpot Spot = X.Spot;
		Track->Follow(Back, Spot);
		T.S = Spot.S; T.U = Spot.U; T.Cut = Spot.Cut;
		T.Pos = Spot.Cut >= 0 ? Track->At(Spot.CutS, Spot.U, Spot.Cut) : Track->At(Spot.S, Spot.U);
		T.Life = Row.Seconds;

		if (Track->GapAt(T.S, 2.f) >= 0) T.Life = 0.f;
		break;
	}
	case ERaceItem::Wave:
		T.Life = Row.Seconds;
		T.S += 4.5f;
		T.Cut = -1; // waves keep to the road
		break;
	case ERaceItem::Gull:
	{
		// The nearest racer ahead who carries something, otherwise whoever leads.
		float Best = 1e9f;
		for (const FRacer& O : Racers)
		{
			if (O.Id == X.Id || O.bFinished) continue;
			const float D = O.Spot.S - X.Spot.S;
			const float Far = (D < 0.f ? 1000.f - D : D) + (O.Item == ERaceItem::None ? 300.f : 0.f);
			if (Far < Best) { Best = Far; T.Target = O.Id; }
		}
		if (T.Target < 0) { X.Item = ERaceItem::Gull; return; } // nobody left to steal from, so keep it
		T.Life = 9.f;
		break;
	}
	default: return;
	}
	if (Net) { T.Id = Net->NextThing(); Net->TellItem(T, Clock); }
	ThrowIn(T);
	if (X.bPlayer) UsedAge = 0.f;
}

void ARaceDirector::ThrowIn(FRaceThing T)
{
	const FRacer& X = Racers[T.Owner];
	ShowItem(T);
	Noise(T.Kind == ERaceItem::Gull ? "race_gull_call" : T.Kind == ERaceItem::Wave ? "race_wave_roll" : T.Kind == ERaceItem::Banana ? "race_banana_drop" : "race_balloon_throw", X.Pos);
	Things.Add(T);
}

void ARaceDirector::MoveItems(float Dt)
{
	const FRaceData& Data = FRaceData::Get();
	BounceClock += Dt;

	// ---- Boxes
	for (int32 i = 0; i < Boxes.Num(); ++i)
	{
		FItemBox& B = Boxes[i];
		B.Away -= Dt;
		if (B.Away <= 0.f && Live()) for (FRacer& X : Racers)
		{
			if (X.bAway || X.bFinished || X.Fall > 0.f || X.Down > 0.f || FVector::DistSquared2D(X.Pos, B.Pos) > FMath::Square(X.bPlayer ? Bonuses.BoxReach : 210.f) || FMath::Abs(X.Pos.Z - B.Pos.Z) > 220.f) continue;
			if (Net) Net->TellBox(i, X.Id, Clock);
			B.Away = R("BoxSeconds") * BoxWait;
			X.AddBoost(R("BoxBoost"));
			Noise("race_item_box", B.Pos, X.bPlayer ? 1.f : 0.35f);
			Bits(B.Pos, 0.8f, Mustard, 10, 420.f); Bits(B.Pos, 0.7f, Red, 8, 420.f);
			if (X.Item == ERaceItem::None)
			{
				static const FName ItemNames[5] = { NAME_None, "Balloon", "Banana", "Wave", "Gull" };
				const float Back = Racers.Num() > 1 ? (X.Place - 1.f) / (Racers.Num() - 1.f) : 0.f;
				float Weights[5] = {}, Sum = 0.f;
				for (int32 k = 1; k < 5; ++k) { const FRaceItemRow& W = Data.Items[k]; Weights[k] = Back < 0.25f ? W.Front : Back < 0.65f ? W.Middle : W.Back; if (bSetup && Setup.Rules().Items != "All" && Setup.Rules().Items != ItemNames[k]) Weights[k] = 0.f; Sum += Weights[k]; }
				float Roll = Dice.FRand() * Sum;
				for (int32 k = 1; k < 5; ++k) { Roll -= Weights[k]; if (Roll <= 0.f) { X.Item = (ERaceItem)k; break; } }
				if (X.Item == ERaceItem::None) X.Item = ERaceItem::Banana;
				X.ItemAge = -0.35f;
				X.Brain.ItemWait = X.Row.ItemWait * X.Brain.Dice.FRandRange(0.6f, 1.6f);
			}
			break;
		}
	}

	// ---- What is flying and lying around
	for (FRaceThing& T : Things)
	{
		const FRaceItemRow& Row = Data.Items[(int32)T.Kind];
		T.Age += Dt;
		switch (T.Kind)
		{
		case ERaceItem::Balloon:
		{
			const float K = FMath::Min(T.Age / T.Life, 1.f);
			// Follows its target for most of the way, then commits, so a sharp swerve still saves you.
			if (T.Target >= 0 && K < (Racers[T.Target].IsHuman() ? 0.6f : 0.85f)) T.To = Racers[T.Target].Pos + Racers[T.Target].Vel * (T.Life - T.Age);
			T.Pos = FMath::Lerp(T.From, T.To, K) + FVector(0, 0, 4.f * K * (1.f - K) * (260.f + FVector::Dist2D(T.From, T.To) * 0.10f));
			if (K >= 1.f)
			{
				Splash(T.Pos, 1.5f, Water, 44);
				Noise("race_balloon_burst", T.Pos);
				for (FRacer& X : Racers)
					if (X.Id != T.Owner && FVector::Dist(X.Pos, T.Pos) < Row.Radius * 100.f)
						Hit(X, T.Owner, Row.Damage, (X.Pos - T.Pos).GetSafeNormal2D() * 260.f + FVector(0, 0, 240), Row.SpinSeconds, "Balloon", T.Victims);
				Drop(T);
			}
			break;
		}
		case ERaceItem::Banana:
		{
			for (FRacer& X : Racers)
			{
				if (X.bAway || X.Fall > 0.f || X.Down > 0.f || X.bFinished || (X.Id == T.Owner && T.Age < 1.5f)) continue;
				if (FVector::Dist2D(X.Pos, T.Pos) > Row.Radius * 100.f || FMath::Abs(X.Pos.Z - T.Pos.Z) > 190.f) continue;
				Bits(T.Pos, 0.8f, Mustard, 12, 380.f);
				Noise("race_banana_slip", T.Pos);
				Hit(X, X.Id == T.Owner ? -1 : T.Owner, Row.Damage, X.Spot.Right * (X.Spot.U > 0 ? -120.f : 120.f), Row.SpinSeconds, "Banana", T.Victims);
				if (Net) Net->TellGone(T.Id);
				Drop(T);
				break;
			}
			if (T.Kind != ERaceItem::None && T.Age > T.Life) Drop(T);
			break;
		}
		case ERaceItem::Wave:
		{
			T.S += Row.Speed * Dt;
			for (const FRacer& X : Racers) if (X.Id != T.Owner && !T.Hit.Contains(X.Id) && X.Spot.S - T.S > 0.f && X.Spot.S - T.S < 25.f && X.Spot.Cut < 0) { T.U = FMath::FInterpConstantTo(T.U, X.Spot.U, Dt, 1.6f); break; }
			FVector Dir;
			T.Pos = Track->At(T.S, T.U, -1, &Dir);
			Bits(T.Pos + Dir * -60.f + FVector(FMath::FRandRange(-180.f, 180.f), FMath::FRandRange(-180.f, 180.f), 60), 0.6f, Foam, 1, 260.f);
			for (FRacer& X : Racers)
			{
				if (X.Id == T.Owner || T.Hit.Contains(X.Id) || X.Spot.Cut >= 0 || FMath::Abs(X.Spot.S - T.S) > 2.6f || FMath::Abs(X.Spot.U - T.U) > Row.Radius || X.Spot.Above > 2.6f) continue;
				T.Hit.Add(X.Id);
				const float Side = X.Spot.U >= T.U ? 1.f : -1.f;
				if (Hit(X, T.Owner, Row.Damage, X.Spot.Right * Side * 420.f + FVector(0, 0, 520), Row.SpinSeconds, "Wave", T.Victims)) { Splash(X.Pos, 1.f, Water, 24); Noise("race_wave_hit", X.Pos); }
			}
			if (T.Age > T.Life || T.S > Track->Length + 10.f) { Splash(T.Pos, 0.9f, Foam, 18); Drop(T); }
			break;
		}
		case ERaceItem::Gull:
		{
			// Stage 0: out to the target. Stage 1: back with the loot.
			FRacer& Goal = Racers[T.Stage == 0 ? T.Target : T.Owner];
			const FVector To = Goal.Pos + FVector(0, 0, 210.f) - T.Pos;
			const float Reach = To.Size(), StepLen = (Row.Speed * 100.f + Goal.Vel.Size() * 0.5f) * Dt;
			T.Pos += To.GetSafeNormal() * FMath::Min(StepLen, Reach);
			if (Reach < 200.f)
			{
				FRacer& Me = Racers[T.Owner];
				if (T.Stage == 0)
				{
					T.Stage = 1;
					Noise("race_gull_grab", Goal.Pos);
					Bits(Goal.Pos + FVector(0, 0, 150), 0.6f, FLinearColor::White, 14, 220.f);
					if (Goal.bAway) { T.Victims = 0; break; } // their game says what it got
					if (Goal.Item != ERaceItem::None) { T.Victims = (int32)Goal.Item; Goal.Item = ERaceItem::None; }
					else { T.Victims = 0; Goal.AddBoost(-0.45f); }
					++Me.Hits; ++Goal.HitsTaken;
					if (Net) Net->TellLoot(T.Id, T.Owner, T.Victims);
					if (Me.bPlayer) Award("Gull", T.Victims ? FString::Printf(TEXT("%s's %s"), *NameOf(Goal.Id), *Data.Items[T.Victims].Title.ToLower()) : NameOf(Goal.Id) + TEXT("'s boost"));
					if (Goal.bPlayer) { Call = TEXT("THIEF!"); CallSub = T.Victims ? TEXT("There goes your item") : TEXT("There goes your boost"); CallAge = 0.f; }
				}
				else
				{
					if (Me.bAway) { Drop(T); break; }
					if (T.Victims && Me.Item == ERaceItem::None) { Me.Item = (ERaceItem)T.Victims; Me.ItemAge = 0.f; }
					else Me.AddBoost(0.45f);
					if (Me.bPlayer) Noise("race_gull_laugh", Me.Pos);
					Drop(T);
				}
			}
			else if (T.Age > T.Life) Drop(T);
			break;
		}
		default: break;
		}
	}
	Things.RemoveAll([](const FRaceThing& T) { return T.Kind == ERaceItem::None; });
}

void ARaceDirector::DrawItems(float Extra)
{
	const FRaceData& Data = FRaceData::Get();
	const float ShowClock = BounceClock + Extra;

	// ---- Boxes
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	const FVector Eye = Cam ? Cam->GetCameraLocation() : FVector::ZeroVector;
	for (int32 i = 0; i < Boxes.Num(); ++i)
	{
		const FItemBox& B = Boxes[i];
		const bool bThere = B.Away <= 0.f;
		const float Pop = bThere ? FMath::Min(1.f, -(B.Away - Extra) * 4.f + 0.05f) : 0.0001f;
		const float Spin = ShowClock * 1.1f + i * 0.7f;
		const FVector At = B.Pos + FVector(0, 0, (bBoxesAboveRoofs ? B.DrawLift : 0.f) + 8.f * FMath::Sin(ShowClock * 2.2f + i));
		const FQuat Turn = FQuat(FVector::UpVector, Spin) * FQuat(FVector::RightVector, 0.22f * FMath::Sin(Spin)) * FQuat(FVector::ForwardVector, 0.18f * FMath::Cos(Spin));
		const bool bLast = i == Boxes.Num() - 1;
		BoxFrames->UpdateInstanceTransform(i, FTransform(Turn, At, FVector(Pop * 1.15f)), true, bLast && FInstancePool::bRebuild, true);
		BoxPanels->UpdateInstanceTransform(i, FTransform(Turn, At, FVector(Pop * 1.15f)), true, bLast && FInstancePool::bRebuild, true);
		BoxMarks->UpdateInstanceTransform(i, FTransform(FRotationMatrix::MakeFromXZ((Eye - At).GetSafeNormal2D(), FVector::UpVector).ToQuat() * Art, At, FVector(Pop * 1.15f)), true, bLast && FInstancePool::bRebuild, true);
	}

	// ---- What is flying and lying around
	for (const FRaceThing& T : Things)
	{
		if (!T.Look) continue;
		const FRaceItemRow& Row = Data.Items[(int32)T.Kind];
		const float Age = T.Age + Extra;
		switch (T.Kind)
		{
		case ERaceItem::Balloon:
		{
			const float K = FMath::Min(Age / T.Life, 1.f);
			const FVector Pos = FMath::Lerp(T.From, T.To, K) + FVector(0, 0, 4.f * K * (1.f - K) * (260.f + FVector::Dist2D(T.From, T.To) * 0.10f));
			T.Look->SetWorldLocationAndRotation(Pos, FQuat(FVector(0.3f, 1.f, 0.f).GetSafeNormal(), Age * 9.f));
			T.Look->SetWorldScale3D(FVector(1.5f + 0.12f * FMath::Sin(Age * 30.f), 1.5f, 1.5f - 0.12f * FMath::Sin(Age * 30.f)));
			break;
		}
		case ERaceItem::Banana:
		{
			T.Look->SetWorldLocationAndRotation(T.Pos, FQuat(FVector::UpVector, T.S) * Art);
			T.Look->SetWorldScale3D(FVector(1.35f * FMath::Min(Age * 5.f, 1.f)));
			break;
		}
		case ERaceItem::Wave:
		{
			const float ShowS = T.S + Row.Speed * Extra;
			float ShowU = T.U;
			for (const FRacer& X : Racers) if (X.Id != T.Owner && !T.Hit.Contains(X.Id) && X.Spot.S - T.S > 0.f && X.Spot.S - T.S < 25.f && X.Spot.Cut < 0) { ShowU = FMath::FInterpConstantTo(T.U, X.Spot.U, Extra, 1.6f); break; }
			FVector Dir;
			const FVector Pos = Track->At(ShowS, ShowU, -1, &Dir);
			const float Grow = FMath::Min(Age * 3.f, 1.f) * FMath::Clamp((T.Life - Age) * 3.f, 0.05f, 1.f);
			T.Look->SetWorldLocationAndRotation(Pos, FRotationMatrix::MakeFromXZ(Dir, FVector::UpVector).ToQuat() * Art);
			T.Look->SetWorldScale3D(FVector(2.1f, 1.9f, 1.8f + 0.15f * FMath::Sin(Age * 14.f)) * Grow);
			break;
		}
		case ERaceItem::Gull:
		{
			const FRacer& Goal = Racers[T.Stage == 0 ? T.Target : T.Owner];
			const FVector GoalPos = Goal.Actor() ? Goal.Actor()->GetActorLocation() : Goal.Pos;
			const FVector To = GoalPos + FVector(0, 0, 210.f) - T.Pos;
			const float Reach = To.Size(), StepLen = (Row.Speed * 100.f + Goal.Vel.Size() * 0.5f) * Extra;
			FVector Show = T.Pos + To.GetSafeNormal() * FMath::Min(StepLen, Reach);
			Show.Z += FMath::Min(FMath::Max(Reach - StepLen, 0.f) * 0.12f, 700.f);
			T.Look->SetWorldLocationAndRotation(Show, FRotationMatrix::MakeFromXZ(To.GetSafeNormal2D().IsNearlyZero() ? Goal.Spot.Dir : To.GetSafeNormal2D(), FVector::UpVector).ToQuat() * Art);
			T.Look->SetWorldScale3D(FVector(1.25f));
			break;
		}
		default: break;
		}
	}
}

// ---------------------------------------------------------------- bridges

void ARaceDirector::MoveBridges(float Dt)
{
	const bool bOn = bDropBridges || IsTest();
	for (int32 i = 0; i < Bridges.Num(); ++i) Plates[i]->SetVisibility(bOn && Bridges[i].Stage == FRaceBridge::EStage::Ready);
	const float Creak = R("BridgeWarn"), FallS = R("BridgeFall"), Reach = R("BridgeReach");
	for (int32 i = 0; i < Bridges.Num(); ++i)
	{
		FRaceBridge& B = Bridges[i];
		AStaticMeshActor* Span = Track->Spans.IsValidIndex(i) ? Track->Spans[i].Get() : nullptr;
		if (!Span) continue;
		const float At = Track->Bridges[i];
		B.Time += Dt;
		if (B.Stage == FRaceBridge::EStage::Ready)
		{
			if (!Live() || !bOn) continue;
			for (const FRacer& X : Racers)
			{
				if (X.bAway || FMath::Abs(X.Spot.S - (Track->SameSpot(At, X.Spot.S) - 6.f)) > 2.f || FMath::Abs(X.Spot.U - PlateLane(i)) > 2.7f || X.Spot.Above > 1.8f || X.Down > 0.f || X.Fall > 0.f) continue;
				if (Net) Net->TellBridge(i, X.Id, Clock);
				CutBridge(i, X.Id, 0.f);
				break;
			}
			continue;
		}
		// Shakes, tips to one side like in the picture, then smashes flat on the road.
		if (B.Stage == FRaceBridge::EStage::Creak)
		{
			if (B.Time > Creak) { B.Stage = FRaceBridge::EStage::Fall; B.Time -= Creak; Sound->Hush("bridge_creak", 0.15f); Noise("bridge_fall", B.Home.GetLocation()); }
		}
		else if (B.Stage == FRaceBridge::EStage::Fall)
		{
			if (B.Time >= FallS)
			{
				B.Stage = FRaceBridge::EStage::Gone;
				B.Time -= FallS;
				Sound->Hush("bridge_fall", 0.05f);
				Noise("bridge_crash", B.Home.GetLocation());
				for (int32 k = -3; k <= 3; ++k)
				{
					const FVector Spot = Track->At(At, k * 2.3f) + FVector(0, 0, 60);
					Bits(Spot, 1.5f, Plank, 9, 620.f);
					Bits(Spot, 1.2f, Mustard, 3, 560.f);
					Splash(Spot, 0.6f, Dust, 5);
				}
				if (PlayerId >= 0) if (const float D = FVector::Dist(Racers[PlayerId].Pos, B.Home.GetLocation()) * 0.01f; D < 45.f) Racers[PlayerId].Car->Jolt(FMath::Clamp(1.1f - D / 45.f, 0.2f, 1.f));
			}
		}
		// Anyone under it when it lands, or driving into the wreck right after
		if (B.Stage == FRaceBridge::EStage::Gone && B.Time < 0.4f)
		{
			// It lies across the road, but not always all the way: whoever squeezes past its end is fine.
			const float Side = Span->GetStaticMeshComponent()->GetStaticMesh()->GetBoundingBox().GetExtent().X * 0.01f + 0.8f;
			for (FRacer& X : Racers)
			{
				if (X.Id == B.By || B.Hit.Contains(X.Id) || FMath::Abs(X.Spot.S - Track->SameSpot(At, X.Spot.S)) > Reach || FMath::Abs(X.Spot.U) > Side || X.Spot.Above > 4.f) continue;
				B.Hit.Add(X.Id);
				if (Hit(X, B.By, X.bPlayer ? R("BridgeDamage") : 200.f, X.Spot.Right * Dice.FRandRange(-250.f, 250.f) - X.Vel * 0.6f, 1.3f, "Bridge", B.Victims)) { Bits(X.Pos, 1.f, Plank, 12, 400.f); Noise("bridge_flat", X.Pos); }
			}
			if (const float Past = PlayerId >= 0 ? Racers[PlayerId].Spot.S - Track->SameSpot(At, Racers[PlayerId].Spot.S) : 0.f; !B.bEscaped && B.By != PlayerId && Past > Reach && Past < 16.f) { B.bEscaped = true; Award("Escape", FString(), TEXT("Phew")); }
		}
	}
}

void ARaceDirector::CutBridge(int32 i, int32 By, float Ago)
{
	FRaceBridge& B = Bridges[i];
	const AStaticMeshActor* Span = Track->Spans.IsValidIndex(i) ? Track->Spans[i].Get() : nullptr;
	if (!Span || B.Stage != FRaceBridge::EStage::Ready) return;
	B.Stage = FRaceBridge::EStage::Creak;
	B.Time = Ago;
	B.By = By;
	Plates[i]->SetVisibility(false);
	Noise("bridge_creak", Span->GetActorLocation());
	Bits(Plates[i]->GetComponentLocation(), 0.8f, Red, 12, 300.f);
	Bits(Span->GetActorLocation(), 0.8f, Plank, 10, 60.f);
}

// ---------------------------------------------------------------- what other games of an online race have decided

bool ARaceDirector::Live() const { return Phase == ERacePhase::Race || (Net && Phase == ERacePhase::Done && Net->AnyoneDriving(*this)); }

void ARaceDirector::EmptyBox(int32 i, float Ago)
{
	FItemBox& B = Boxes[i];
	if (B.Away > 0.f) return;
	B.Away = R("BoxSeconds") * BoxWait - Ago;
	Noise("race_item_box", B.Pos, 0.35f);
	Bits(B.Pos, 0.8f, Mustard, 10, 420.f); Bits(B.Pos, 0.7f, Red, 8, 420.f);
}

void ARaceDirector::Slipped(FRaceThing& T)
{
	Bits(T.Pos, 0.8f, Mustard, 12, 380.f);
	Noise("race_banana_slip", T.Pos);
	Drop(T);
}

void ARaceDirector::Looted(FRaceThing& T, int32 Loot)
{
	FRacer& Me = Racers[T.Owner];
	const FRacer& Goal = Racers[T.Target];
	T.Victims = Loot;
	T.Stage = 1;
	T.bLooted = true;
	if (Me.bAway) return;
	++Me.Hits;
	if (Me.bPlayer) Award("Gull", Loot ? FString::Printf(TEXT("%s's %s"), *NameOf(Goal.Id), *FRaceData::Get().Items[Loot].Title.ToLower()) : NameOf(Goal.Id) + TEXT("'s boost"));
}

void ARaceDirector::FellAway(FRacer& X)
{
	if (X.Pos.Z < SeaZ + 250.f) { Noise("race_wave_hit", X.Pos); Splash(FVector(X.Pos.X, X.Pos.Y, SeaZ + 10.f), 1.3f, Foam, 34); } else Bits(X.Pos, 1.f, Dust, 14, 300.f);
	if (X.HitBy == PlayerId && PlayerId >= 0 && X.HitAge < 3.f) { Award("Shove", NameOf(X.Id) + TEXT(" is gone")); X.HitBy = -1; }
}

void ARaceDirector::DrawBridges(float Extra)
{
	const float FallS = R("BridgeFall");
	for (int32 i = 0; i < Bridges.Num(); ++i)
	{
		const FRaceBridge& B = Bridges[i];
		AStaticMeshActor* Span = Track->Spans.IsValidIndex(i) ? Track->Spans[i].Get() : nullptr;
		if (!Span || B.Stage == FRaceBridge::EStage::Ready) continue;
		if (B.Stage == FRaceBridge::EStage::Gone && B.Time > .45f)
		{
			if (!Span->IsHidden()) Span->SetActorHiddenInGame(true);
			continue;
		}
		const float At = Track->Bridges[i];
		const float ShowTime = B.Time + Extra;
		if (B.Stage == FRaceBridge::EStage::Creak)
		{
			const float Shake = FMath::Sin(ShowTime * 90.f) * 6.f;
			Span->SetActorLocation(B.Home.GetLocation() + FVector(Shake, -Shake, Shake * 0.5f));
		}
		else if (B.Stage == FRaceBridge::EStage::Fall)
		{
			const float K = FMath::Min(ShowTime / FallS, 1.f);
			const float Drop2 = K * K;
			const FQuat Tip(B.Home.GetUnitAxis(EAxis::Y), 0.34f * FMath::Sin(FMath::Min(K * 1.25f, 1.f) * PI));
			Span->SetActorLocationAndRotation(B.Home.GetLocation() - FVector(0, 0, FMath::Max(B.Home.GetLocation().Z - Track->At(At).Z - 15.f, 0.0) * Drop2), Tip * B.Home.GetRotation());
		}
		else if (B.Stage == FRaceBridge::EStage::Gone)
		{
			Span->SetActorLocationAndRotation(B.Home.GetLocation() - FVector(0, 0, FMath::Max(B.Home.GetLocation().Z - Track->At(At).Z - 15.f, 0.0)), B.Home.GetRotation());
		}
		// A hidden load still falls. Test its new position or a stationary camera can keep it hidden until it disappears.
		const FRacer* Me = GetPlayer();
		const bool bInside = FLensClear::bOn && Me && Me->Car && Span->GetComponentsBoundingBox(true).ExpandBy(80.).IsInside(Me->Car->CameraSpot());
		if (bInside != Span->IsHidden()) Span->SetActorHiddenInGame(bInside);
	}
}

// ---------------------------------------------------------------- warnings and looks

void ARaceDirector::MakeWarnings()
{
	Warnings.Reset();
	if (PlayerId < 0 || Phase != ERacePhase::Race) return;
	const FRacer& Me = Racers[PlayerId];
	if (Me.Down > 0.f || Me.Fall > 0.f || Me.bFinished) return;
	// The arrows point the way things are in the picture, also when the view is turned.
	const FVector Fwd = (Me.Vel.Size2D() > 300.f ? Me.Vel.GetSafeNormal2D() : Me.Car->GetActorForwardVector()).RotateAngleAxis(Me.Car->View.Turned(), FVector::UpVector);
	const auto AngleTo = [&](const FVector& P) { return FMath::FindDeltaAngleDegrees(Fwd.Rotation().Yaw, (P - Me.Pos).Rotation().Yaw); };
	for (const FRaceThing& T : Things)
	{
		if (T.Owner == PlayerId) continue;
		const TCHAR* Tag = nullptr;
		if (T.Kind == ERaceItem::Balloon && T.Target == PlayerId) Tag = TEXT("Look out!");
		if (T.Kind == ERaceItem::Wave && !T.Hit.Contains(PlayerId) && Me.Spot.S - T.S > 0.f && Me.Spot.S - T.S < 45.f && FMath::Abs(T.U - Me.Spot.U) < 5.f) Tag = TEXT("Wave!");
		if (T.Kind == ERaceItem::Gull && T.Target == PlayerId && T.Stage == 0) Tag = TEXT("Thief!");
		// DrawItems has already placed this frame's model. The gull flies up to seven metres above its simulation point.
		if (Tag) Warnings.Add({ (float)AngleTo(T.Pos), T.Kind, -1, true, Tag, T.Look ? T.Look->GetComponentLocation() : T.Pos, T.Owner });
	}
	for (const FRacer& X : Racers)
	{
		const FRaceAttack& H = X.Brain.Hunt;
		if (X.bPlayer || !H.IsOn() || X.Down > 0.f) continue;
		const float Angle = AngleTo(X.Pos);
		Warnings.Add({ Angle, ERaceItem::None, X.Id, true, H.Move == EHuntMove::Squeeze ? TEXT("Pushing you off") : H.Move == EHuntMove::Block ? TEXT("Cutting you off") : H.Move == EHuntMove::Brake ? TEXT("About to brake") : TEXT("About to ram you"), X.Pos, X.Id });
	}
}

void ARaceDirector::Splash(const FVector& At, float Size, const FLinearColor& Color, int32 Count)
{
	for (int32 i = 0; i < Count; ++i)
	{
		FPuff P;
		const FVector Out = FMath::VRand().GetSafeNormal2D();
		P.Pos = At + Out * 40.f * Size;
		P.Vel = Out * FMath::FRandRange(150.f, 620.f) * Size + FVector(0, 0, FMath::FRandRange(200.f, 950.f) * Size);
		P.Size = FMath::FRandRange(12.f, 46.f) * Size * (FPhoneLook::bSolidDust ? 0.5f : 1.f); // up close on a phone they were big balls
		P.Grow = 0.6f;
		P.Life = FMath::FRandRange(0.5f, 1.1f);
		P.Gravity = 1300.f;
		P.Drag = 0.6f;
		P.Color = Color * FMath::FRandRange(0.85f, 1.1f);
		P.Glow = 0.25f;
		Puffs->Add(P);
	}
}

void ARaceDirector::Bits(const FVector& At, float Size, const FLinearColor& Color, int32 Count, float Up)
{
	for (int32 i = 0; i < Count; ++i)
	{
		FPuff P;
		P.Pos = At + FMath::VRand() * 50.f * Size;
		P.Vel = FMath::VRand() * FMath::FRandRange(200.f, 650.f) * Size + FVector(0, 0, FMath::FRandRange(0.4f, 1.3f) * Up);
		P.Size = FMath::FRandRange(8.f, 26.f) * Size * (FPhoneLook::bSolidDust ? 0.5f : 1.f);
		P.Grow = 0.8f;
		P.Life = FMath::FRandRange(0.5f, 1.2f);
		P.Gravity = 1100.f;
		P.Drag = 0.5f;
		P.Color = Color * FMath::FRandRange(0.7f, 1.2f);
		P.Glow = 0.08f;
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
		Puffs->Add(P);
	}
}

void ARaceDirector::MakeEffects(float Dt)
{
	const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
	const FVector Eye = Cam ? Cam->GetCameraLocation() : FVector::ZeroVector;
	for (const FRacer& X : Racers)
	{
		if (!X.Rival || X.Down > 0.f || FVector::DistSquared(Eye, X.Pos) > FMath::Square(9000.f)) continue;
		const FBuggyState& S = X.State();
		const float Speed = S.Velocity.Size() * 0.01f;
		const FTransform& T = X.Rival->GetActorTransform();
		const FTransform Seen = X.Rival->Drawn(); // as it leans and dives. The dust stays on the ground
		if (S.GroundedWheels && Speed > 6.f && FMath::FRand() < Dt * (S.bDrifting ? 60.f : 16.f))
		{
			FPuff P;
			P.Pos = T.TransformPosition(FVector(-90, FMath::RandBool() ? 60 : -60, -66));
			P.Vel = S.Velocity * 0.2f + FMath::VRand() * 90.f + FVector(0, 0, 90);
			P.Size = FMath::FRandRange(14.f, 30.f); P.Grow = 3.4f; P.Solid = 0.5f; P.Life = FMath::FRandRange(0.35f, 0.8f); P.Gravity = -50.f; P.Drag = 2.4f;
			P.Color = S.Ground == EBuggyGround::Grass ? FLinearColor(0.3f, 0.45f, 0.1f) : Dust;
			if (FPhoneLook::bSolidDust) { P.Size *= 1.8f; FPhoneDust::Crumbs(*Puffs, P); } // on snow they were orange
			else Puffs->Add(P);
		}
		// About to go for the player: sparks fly in front, or the brakes glow at the back.
		if (X.Brain.Hunt.IsWarning() && FMath::FRand() < Dt * 70.f)
		{
			FPuff P;
			const bool bBack = X.Brain.Hunt.Move == EHuntMove::Block || X.Brain.Hunt.Move == EHuntMove::Brake;
			P.Pos = Seen.TransformPosition(bBack ? FVector(-165, FMath::RandBool() ? 55 : -55, 5) : FVector(140, FMath::RandBool() ? 65 : -65, -25));
			P.Vel = S.Velocity * 0.95f + FMath::VRand() * 160.f + FVector(0, 0, bBack ? 20 : 180);
			P.Size = FMath::FRandRange(9.f, 19.f); P.Grow = 0.4f; P.Life = FMath::FRandRange(0.12f, 0.3f); P.Gravity = bBack ? 0.f : 700.f;
			P.Color = bBack ? FLinearColor(1.f, 0.02f, 0.01f) : FLinearColor(1.f, 0.55f, 0.08f); P.Glow = 7.f;
			Puffs->Add(P);
		}
		const bool bBoard = X.Type.Name == "Board";
		if ((bBoard || S.bBoosting) && FMath::FRand() < Dt * (S.bBoosting ? 80.f : 22.f))
		{
			FPuff P;
			const float Side = FMath::RandBool() ? 1.f : -1.f;
			P.Pos = Seen.TransformPosition(ARaceRival::PipeAt(bBoard ? 0 : X.Type.Name == "Boat" ? 2 : 1, Side));
			P.Vel = S.Velocity * 0.9f - Seen.GetUnitAxis(EAxis::X) * FMath::FRandRange(400.f, 800.f);
			P.Size = FMath::FRandRange(12.f, 26.f) * (S.bBoosting ? 1.2f : 0.7f); P.Grow = 0.35f; P.Life = FMath::FRandRange(0.08f, 0.2f);
			P.Color = S.bBoosting ? FLinearColor(1.f, 0.3f, 0.03f) : FLinearColor(0.15f, 0.8f, 1.f); P.Glow = 5.f;
			if (S.bBoosting && ABuggyPawn::KickShown > 0.f) { P.Pos -= Seen.GetUnitAxis(EAxis::X) * FMath::FRandRange(60.f, 130.f); P.Size *= 0.3f; P.Glow = 1.6f; } // only sparks beside the jet
			Puffs->Add(P);
		}
	}
	Puffs->Advance(Dt);
}
