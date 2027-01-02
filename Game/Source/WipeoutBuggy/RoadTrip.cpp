#include "RoadTrip.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Dom/JsonObject.h"
#include "DriverVoice.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "GameModes.h"
#include "GameSettings.h"
#include "Items.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "NewCars.h"
#include "RoundArt.h"
#include "RoundPreload.h"
#include "SafeFile.h"
#include "SoundBoard.h"
#include "TripGround.h"
#include "TripSquads.h"
#include "WeaponShow.h"
#include "MapMusic.h"
#include "ModeMusic.h"
#include "TripSettings.h"
#include "TripSound.h"
#include "TripFilm.h"
#include "TripSave.h"
#include "TripVacation.h"
#include "TripTables.h"
#include "TripBook.h"
#include "TripCurios2.h"
#include "TripDares.h"
#include "TripLaps.h"
#include "TripTest.h"
#include "TripExtras.h"
#include "TripTrims.h"
#include "TripWalk.h"
#include "TunePanel.h"

namespace
{
	FGameModes::FStarter RegisterTrip("RoadTrip", [](UWorld* World) { TripDares::Want(NAME_None); return FTripPages::bFirst = ARoadTrip::StartTrip(World); });
}

ARoadTrip* ARoadTrip::In(UWorld* World)
{
	if (!World) return nullptr;
	TActorIterator<ARoadTrip> It(World);
	return It ? *It : nullptr;
}

bool ARoadTrip::StartTrip(UWorld* World)
{
	const FModeInfo* ModeInfo = FGameModes::Find("RoadTrip");
	if (!World || !ModeInfo || ModeInfo->Level.IsNone() || FEndlessLand::ReadZones(false).IsEmpty()) return false;
	const FString Path = TEXT("/Game/Maps/") + ModeInfo->Level.ToString();
	if (!FPackageName::DoesPackageExist(Path)) return false;
	UGameplayStatics::SetGamePaused(World, false);
	if (APlayerController* PC = World->GetFirstPlayerController()) PC->FlushPressedKeys();
	UGameplayStatics::OpenLevel(World, FName(*Path));
	return true;
}

void ATripGameMode::InitGame(const FString& MapName, const FString& Options, FString& Error)
{
	AGameModeBase::InitGame(MapName, Options, Error);
	PlayerControllerClass = ATripController::StaticClass();
	HUDClass = ATripHud::StaticClass();
}

void ATripGameMode::StartPlay()
{
	Super::StartPlay();
	FGameSettings::Get().Start(GetWorld());
	GetWorld()->SpawnActor<ARoadTrip>();
}

void ARoadTrip::BeginPlay()
{
	AActor::BeginPlay();
	Buggy = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	auto Zones = FEndlessLand::ReadZones(TripSettings::bPair || FParse::Param(FCommandLine::Get(), TEXT("TripPair")));
	if (!Buggy || Zones.IsEmpty())
	{
		UE_LOG(LogTemp, Error, TEXT("Road Trip needs a car and trip_zones.csv"));
		SetActorTickEnabled(false);
		UGameplayStatics::OpenLevel(this, TEXT("/Game/Maps/Coast"));
		return;
	}
	UGameplayStatics::SetGamePaused(this, false);
	if (APlayerController* PC = GetWorld()->GetFirstPlayerController())
	{
		PC->SetInputMode(FInputModeGameOnly());
		PC->bShowMouseCursor = false;
		PC->FlushPressedKeys();
	}
	if (UGameViewportClient* Viewport = GetWorld()->GetGameViewport()) Viewport->bDisableWorldRendering = false;
	AddTickPrerequisiteActor(Buggy);
	FGameData::bTripArms = true; // before the arsenal reads its list
	FGameData::Reload(); TripTables::Forget();
	RoundSeed = TripSettings::Seed ? TripSettings::Seed : FTripBook::Get().Loan.Seed ? FTripBook::Get().Loan.Seed : FMath::Rand();
	FParse::Value(FCommandLine::Get(), TEXT("TripSeed="), RoundSeed);
	Dice.Initialize(RoundSeed);
	Journey.Pick();
	int32 First = FMath::Max(0, Zones.IndexOfByPredicate([this](const FLandZone& Z) { return Z.Name == Journey.Route.Start; }));
	if (const int32 At = Zones.IndexOfByPredicate([](const FLandZone& Z) { return Z.Name == FTripBook::Get().Loan.Land; }); At != INDEX_NONE) First = At;
	FParse::Value(FCommandLine::Get(), TEXT("TripLand="), First);
	Setup.Car = FTripMeta::Car();
	Setup.Driver = FTripMeta::Driver();
	const TSharedPtr<FJsonObject> Going = FTripSave::Take();
	if (Going) FTripSave::Before(*this, *Going, First);
	Land = MakeShared<FEndlessLand>(Moves ? RoundSeed * 31 + Moves : RoundSeed, MoveTemp(Zones), First);
	ZoneIndex = Land->MainLand();
	Ground = FTripGround::Make(*this, Land);
	const FTransform Begin = Land->Start();
	Buggy->PlaceAt(Begin.GetLocation(), Begin.GetRotation().GetForwardVector());
	// Take the player's car and driver. A fresh engine and no garage bonuses on every trip.
	bSetup = true;
	Acting = WhoActs(DriverName(), &Dice);
	Buggy->DriveThis(Setup.Car);
	// Legacy weapon helpers expect a valid road index even for loose targets.
	// Only the spawn routine sees this two-metre segment. No one follows it.
	Roads.Name = "Blank";
	FRoad& Stub = Roads.Roads.AddDefaulted_GetRef();
	Stub.Points = {{0,0}, {100,0}, {200,0}}; Stub.Side = {{0,1},{0,1},{0,1}}; Stub.ForwardDir = {{1,0},{1,0},{1,0}};
	Surfers = GetWorld()->SpawnActor<ACrowd>();
	Effects = GetWorld()->SpawnActor<AFxField>();
	Sounds = NewObject<USoundBoard>(this);
	Sounds->Setup(this);
	TripSound::Setup(*this);
	Surfers->Setup(this, &Roads);
	Dress();
	Weapons = GetWorld()->SpawnActor<AArsenal>();
	Weapons->Setup(this);
	Thrower = GetWorld()->SpawnActor<AItemThrower>();
	Thrower->Setup(this);
	Chests = GetWorld()->SpawnActor<ALootField>();
	Chests->Setup(this);
	Beat.Reset();
	Surfers->Clear(); Effects->Clear(); Chests->Clear();
	Surfers->Surfers.Reserve(1500);
	TakeCar();
	Health = MaxHealth;
	Weapons->Start(CarInfo.StartingWeapon);
	SeatDriver(); ResetTrick(); Thrower->Reset();
	Buggy->OnCarChanged.AddWeakLambda(this, [this] { TakeCar(); });
	Buggy->OnLanded.AddUObject(this, &ARoadTrip::Landed);
	Buggy->OnRecover = [this](const TCHAR*)
	{
		FVector P = Buggy->GetActorLocation();
		P.Z = FloorAt(FVector2f(P.X, P.Y)) + 140.f;
		Buggy->PlaceAt(P, Buggy->GetActorForwardVector().GetSafeNormal2D());
		++Buggy->Recoveries;
		return true;
	};
	Phase = ERoundPhase::Fighting;
	bEndless = true;
	WaveNow = 1;
	++Serial;
	RoundPreload::Warmup(*this);
	FRoundArt::Start(*this);
	FSafeFile Book(TEXT("RoadTrip"), FSafeFile::IsTest());
	FSafeFile::EFound Found;
	const auto SavedTrip = Book.Load(Found);
	SavedTrip->TryGetNumberField(TEXT("Postcards"), Collected);
	SavedTrip->TryGetNumberField(TEXT("Best"), Record);
	Foes.Start(*this);
	Shows.Start(*this);
	Toys.Start(*this);
	Meta.Start(*this);
	Journey.Begin(*this);
	if (Going) FTripSave::Put(*this, *Going);
	Closing = FWorldDelegates::OnWorldBeginTearDown.AddWeakLambda(this, [this](UWorld* World) { if (World == GetWorld()) Close(); });
	Test = FTripTest::Begin(*this);
	Walk = FTripWalk::Begin(*this);
	Film = FTripFilm::Begin(*this);
	if (Going) Say(Land->AllZones()[ZoneIndex].DisplayName + TEXT("   /   On we go"));
	else Say(Record > 0 ? FString::Printf(TEXT("%s   /   Your best: %d knocked out"), *Land->AllZones()[ZoneIndex].DisplayName, Record) : Land->AllZones()[ZoneIndex].DisplayName + TEXT("   /   Drive right through them"));
	Noise2D("RoundStart");
	News.Began = GetWorld()->GetRealTimeSeconds(); // the driver's first words wait for this
}

void ARoadTrip::EndPlay(const EEndPlayReason::Type Reason)
{
	if (Buggy) Buggy->OnRecover = {};
	FWorldDelegates::OnWorldBeginTearDown.Remove(Closing);
	Close(); // only when the trip goes alone, otherwise it is done
	Test.Reset();
	Walk.Reset();
	Film.Reset();
	Ground.Reset();
	Meta.Leave();
	FWeaponShow::CalmWithin = FWeaponShow::MostOfView = 0.f; // a race and Tower Defense never set them
	FGameData::bTripArms = false;
	Super::EndPlay(Reason);
}

void ARoadTrip::Close()
{
	USoundBoard::CrowdEase = 0.f;
	if (!Land || bSaved) return;
	// Nobody has driven the trip behind the garage.
	if (!bBegan || (!bGivesUp && FTripSave::Keep(*this))) { bSaved = true; return; }
	SaveTrip();
}

void ARoadTrip::SaveTrip()
{
	if (bSaved) return;
	if (bBegan) FTripSave::Forget();
	Meta.End(*this);
	if (Test || Film || FSafeFile::IsTest()) { bSaved = true; return; }
	FSafeFile Book(TEXT("RoadTrip"), false);
	FSafeFile::EFound Found;
	auto SavedTrip = Book.Load(Found);
	Collected |= SeenZones;
	Record = FMath::Max(Record, News.Kills);
	SavedTrip->SetNumberField(TEXT("Postcards"), Collected);
	SavedTrip->SetNumberField(TEXT("Best"), Record);
	if (bWonTrip) SavedTrip->SetBoolField(TEXT("Cleared"), true);
	bSaved = Book.Save(SavedTrip);
}

void ARoadTrip::HurtCar(float Damage, const FString& By, const FSurfer* Who)
{
	if ((Moment.HoldLeft > 0.f || (Surfers && Surfers->Clock() < Feel.SafeUntil)) && Damage < 1e6f) return; // nobody loses a trip in the moment they beat a boss, or right after the cards
	const float Was = Health;
	if (Damage < 1e6f) Damage *= Journey.Level.Hits;
	const FVector From = Who ? Who->Pos : FVector(Foes.HitFrom.X, Foes.HitFrom.Y, 0.); // he may be gone after it
	const bool bFrom = Who || !Foes.HitFrom.IsZero();
	// Boost is the way out of a crowd, so it has to be worth it.
	if (Buggy && Buggy->GetState().bBoosting) { if (By.EndsWith(TEXT(" rammed"))) Damage *= .25f; else if (Who && Who->bSwinging) Damage *= .2f; }
	// A goose never comes alone.
	if (TripSettings::bGroups && By == TEXT("CarHunter")) Damage *= .45f;
	// A boss who simply stands on the car counts like his big moves.
	if (Who && Who->Info->bBoss && !By.StartsWith(TEXT("Trip "))) Damage = Foes.Spare(*this, Damage);
	// The second spare tire helps whoever is nearly gone, also if one hit would take it all. It goes on by itself in the next moment.
	if (Damage < 1e6f && Meta.Souvenir("SecondSpare")) Damage = FMath::Min(Damage, Health * .95f / FMath::Max(1.f + Weapons->Power().DamageTaken, .2f));
	Super::HurtCar(Damage, By, Who);
	const float Share = (Was - Health) / FMath::Max(MaxHealth, 1.f);
	if (Share <= 0.f || !Surfers) return;
	const double Now = Surfers->Clock();
	Hurts.RemoveAll([Now](const FCarHurt& H) { return Now - H.At > HurtLasts || H.At > Now; });
	for (FCarHurt& H : Hurts)
		if (Now - H.At < .25 && H.bFrom == bFrom && (!bFrom || FVector::Dist2D(H.From, From) < 300.)) { H.Share += Share; return; }
	Hurts.Add({ Now, Share, From, bFrom });
	if (Buggy) Buggy->Shake(FMath::Min((.12f + Share * 5.f) * TripSettings::HitShows, .8f));
}

void ARoadTrip::Tick(float Dt)
{
	AActor::Tick(Dt);
	if (!Ground || bStopping) return;

	const auto FinishNow = [&]
	{
		bPauseTrip = false;
		if (Chests && Chests->IsPicking()) { Meta.Close(); Chests->Close(); bLevelPick = false; SelectedCard = 0; Wanted = ETripPick::None; }
		SaveTrip();
		UGameplayStatics::SetGamePaused(this, true);
		LastWords = !IsOver() && bAtFinish ? 1.5f : 3.3f; // after the first bar of the winning tune, or the sad one
	};

	const float Safe = FMath::Clamp(Dt, 0.f, .05f);
	const FTripTest::FTimed Whole(FTripTest::All);
	{ const FTripTest::FTimed Timed(FTripTest::Ground); Ground->Follow(Buggy->GetActorLocation()); }
	if (Test) Test->Drive(*this);
	else if (Film) Film->Step(*this, Dt);
	else if (FTripPages::bFirst) { FTripPages::bFirst = false; Pages.Open(*this); }
	Buggy->bWaits = bSettling;
	if (Walk) Walk->Step(*this, Dt);
	if (Journey.IsBetween()) { Journey.Between(*this, FMath::Min(float(FApp::GetDeltaTime()), .05f)); Quiet(0.f); return; }
	if ((IsOver() || bAtFinish) && (!bSaved || !GetWorld()->IsPaused() || bPauseTrip || (Chests && Chests->IsPicking()))) FinishNow();
	if (GetWorld()->IsPaused() || IsOver()) { Quiet(FMath::Min(float(FApp::GetDeltaTime()), .05f)); return; }
	// Like a round: only a slow picture is cut up. At 60 pictures a second every one used to be one step or two by chance, and the crowd trembled.
	// Behind the loading screen everything is drawn, but nothing moves yet.
	const int32 Steps = bSettling ? 0 : Safe > .034f ? FMath::CeilToInt(Safe * 60.f) : 1;
	for (int32 i = 0; i < Steps && !bLooting && !IsOver() && !bAtFinish && !Journey.IsBetween(); ++i) TravelStep(Safe / Steps);
	Beat.Show(*Surfers);
	Surfers->Draw(Safe);
	{ const FTripTest::FTimed Timed(FTripTest::Arms); Weapons->Draw(Safe); Thrower->Draw(Safe); }
	Meta.Money.Draw(*this);
	Meta.Sets.Draw(*this);
	Meta.Special.Draw(*this);
	TripExtras::Draw(*this, Safe);
	{ const FTripTest::FTimed Timed(FTripTest::Shows); Shows.Draw(*this, Dt); }
	Jobs.Draw(*this);
	MomentDraw();
	CarLightDraw(Safe);
	{ const FTripTest::FTimed Timed(FTripTest::Rest); Effects->Draw(); Sounds->bRests = false; Sounds->Follow(Safe); }
	FaceBoss(Safe);
	Beat.Hide(*Surfers);
	if (IsOver() || bAtFinish) FinishNow();
}

/** While the world stands still. Weapons stop humming and the music steps back, as in a round, and at the end the driver has the last word. */
void ARoadTrip::Quiet(float RealDt)
{
	if (Sounds) { Sounds->bRests = Pages.IsOpen(); Sounds->Follow(RealDt); }
	if (LastWords <= 0.f || (LastWords -= RealDt) > 0.f || !FGameSettings::Live.bTalk) return;
	if (UDriverVoice* Voice = GetWorld()->GetSubsystem<UDriverVoice>()) Voice->Now(!IsOver() && bAtFinish ? EDriverLine::Win : EDriverLine::Lose);
}

int32 ARoadTrip::Song() const
{
	if (!TripSettings::bLandMusic || FMapMusic::OnlyPiece > 0) return INDEX_NONE;
	const FSurfer* Boss = BossId && Surfers ? Surfers->Find(BossId) : nullptr;
	return FModeMusic::TripPiece(SoundPlace(), SongTurn(), Boss && Boss->Info->Name == "SurferKing");
}

FName ARoadTrip::CalmTune() const { return FModeMusic::Tune(FModeMusic::ETune::TripGarage); }

FName ARoadTrip::SoundPlace() const
{
	if (!Land || !TripSettings::bLandMusic) return NAME_None;
	return Land->AllZones()[FMath::Clamp(SongZone, 0, Land->AllZones().Num() - 1)].Name;
}

void ARoadTrip::TravelStep(float Dt)
{
	News.RoundSeconds = float(News.ExactSeconds += Dt);
	WaveNow = 1 + int32(News.RoundSeconds / 60.f);
	if (!bBegan && News.RoundSeconds > 1.f) { bBegan = true; TripVacation::LeaveWaiting(*this); FTripSave::PayOut(); }
	FTripSave::KeepIfSoon(*this);
	NoticeLeft -= Dt;
	Surfers->PassTime(Dt);
	ChangeLand(Dt);
	MomentStep(Dt);
	Hunt(Dt);
	Journey.Step(*this, Dt);
	if (Journey.IsBetween()) return;
	Jobs.Step(*this, Dt);
	{ const FTripTest::FTimed Timed(FTripTest::People); Foes.Step(*this, Dt); }
	{ const FTripTest::FTimed Timed(FTripTest::Shows); Shows.Step(*this, Dt); }
	Toys.Step(*this, Dt);
	Exits.Step(*this, Dt);
	PlainForBoss();
	{ const FWeaponShow::FScope Mine("Stunt", 1.f); Meta.Step(*this, Dt); }
	const float Think = Beat.Take(Dt);
	if (Think > 0.f)
	{
		const FTripTest::FTimed Timed(FTripTest::People);
		CrowdStep(Think);
		Beat.End(*Surfers);
	}
	News.Peak = FMath::Max(News.Peak, Surfers->Alive());
	DriveIntoSurfers(Dt);
	{ const FTripTest::FTimed Timed(FTripTest::Arms); Weapons->Advance(Dt); }
	Trick.Advance(*this, Dt);
	FNewCars::Advance(*this, Dt);
	Thrower->Advance(Dt);
	MoveDrops(Dt);
	Effects->Advance(Dt);
	if (IsOver() || bAtFinish) return;
	const FBuggyState& State = Buggy->GetState();
	if (State.bDrifting)
	{
		DriftTime += Dt;
		if (DriftTime >= .65f) { DriftTime = 0; ++Chain; ChainLeft = 4.f; }
	}
	else DriftTime = 0.f;
	const int32 Rams = News.Rammed - WasRammed;
	if (Rams > 0) { Chain += Rams; WasRammed = News.Rammed; ChainLeft = 4.f; }
	FeelRams(Rams, Dt);
	TravelXp += FMath::Min(float(State.Velocity.Size2D()), 2500.f) * Dt / 2400.f;
	if (TravelXp >= 1.f) { TakeStars(1.f, 0); TravelXp -= 1.f; }
	if (State.GroundedWheels == 0) return; // even a chest under a jump waits for the landing
	if ((ChainLeft -= Dt) <= 0.f) Chain = 0;
	if (Moment.HoldLeft > 0.f || (BossId && TripSettings::bBossShow && !Surfers->Find(BossId))) return; // the cards wait until the boss is really gone
	Chests->Advance(Dt);
	if (Chests->IsPicking()) Show(ETripPick::Chest);
	if (!Chests->IsPicking() && TripLaps::OwesPrize()) { Chests->Open(); Show(ETripPick::Lap); }
	if (!Chests->IsPicking() && Meta.OwesRule()) OfferRule();
	if (!Chests->IsPicking() && Xp >= Need()) OfferLevel();
}

float ARoadTrip::FloorAt(const FVector2f& At) const { return Ground->Floor(At); }
void ARoadTrip::Say(const FString& Line, bool bCantWait) { if (!bCantWait && BossId && Surfers->Find(BossId)) return; Notice = Line; NoticeLeft = 3.5f; }

float ARoadTrip::CalmAround() const { return TripSettings::CalmNear * 100.f; }
float ARoadTrip::CalmLeast() const { return TripSettings::CalmLeft; }
float ARoadTrip::MostOfView() const { return TripSettings::OneThing * .01f; }

// ---------------------------------------------------------------- weapons in a trip

namespace
{
	struct FWorth { FVector2f Times = FVector2f(1.f, 1.f); bool bPlain = false; float Start = 0.f, Beside = 0.f; };
	const TMap<FName, FWorth>& Worths()
	{
		static TMap<FName, FWorth> All;
		if (All.IsEmpty()) TripTables::Read(TEXT("trip_weapons.csv"), [](const FDataRow& R) { All.Add(FName(*R.Cells[0]), { FVector2f(R.Num("Damage"), R.Num("Boss")), R.Flag("Plain"), R.Num("Start"), R.Num("Beside") }); });
		return All;
	}
}

FVector2f ARoadTrip::Worth(FName Weapon)
{
	const FWorth* Found = TripSettings::bWeaponTable ? Worths().Find(Weapon) : nullptr;
	return Found ? Found->Times : FVector2f(1.f, 1.f);
}

/** What bites one at a time is lost in a crowd of hundreds, so those who stand right beside him feel it, too. */
void ARoadTrip::WeaponHit(FSurfer& S, FName Weapon, float Damage)
{
	const FWorth* Found = TripSettings::bWeaponTable ? Worths().Find(Weapon) : nullptr;
	if (Found && Found->Beside > 0.f)
	{
		const FVector At = S.Pos;
		for (FSurfer* O : Surfers->Gather(S.Flat(), Found->Beside * 100.f))
		{
			if (O->bDead || O->Id == S.Id || O->Info->bBoss || Surfers->InAir(*O)) continue;
			const FVector Out = (O->Pos - At).GetSafeNormal2D();
			O->Kick = Out * 260. + FVector(0, 0, 380);
			Surfers->Hurt(*O, Damage * .6f, { INDEX_NONE, Weapon });
			O->Kick = FVector::ZeroVector;
		}
		Effects->Ring(At + FVector(0, 0, 20), Found->Beside * 100.f, FLinearColor(1.f, .95f, .75f), .25f);
	}
	Meta.Sets.Hit(*this, S, Weapon, Damage);
}

float ARoadTrip::FirstHelp(FName Weapon, int32 Level)
{
	const FWorth* Found = TripSettings::bWeaponTable ? Worths().Find(Weapon) : nullptr;
	return Found ? Found->Start * TripSettings::FirstHelp * FMath::Clamp((5 - Level) / 4.f, 0.f, 1.f) : 0.f;
}

void ARoadTrip::PlainForBoss()
{
	FLoadout& Load = Weapons->Load;
	const FSurfer* Boss = BossId && TripSettings::bWeaponTable ? Surfers->Find(BossId) : nullptr;
	const bool bNear = Boss && !Boss->bDead && FVector::Dist2D(Boss->Pos, Buggy->GetActorLocation()) < TripSettings::BossSight * (Load.Plain.Num() ? 130. : 100.);
	if (!bNear) { Load.Plain.Reset(); return; }
	if (Load.Plain.IsEmpty()) for (const TPair<FName, FWorth>& W : Worths()) if (W.Value.bPlain) Load.Plain.Add(W.Key);
}

float ARoadTrip::WeaponMore(const FSurfer& S, FName Weapon) const
{
	const FVector2f W = Worth(Weapon);
	return (S.Info->bBoss ? W.Y : W.X) * Meta.WeaponMore(*this, S, Weapon) * (Meta.Rule("OneWayStreet") ? TripCurios2::WeaponMore(*this, S) : 1.f) * TripSquads::WeaponScale(*this, S, Weapon);
}

void ARoadTrip::WentDown(const FSurfer& S, const FDamageFrom& From)
{
	Meta.Sets.Beaten(*this, S);
	Meta.WentDown(*this, S, From);
	TripSquads::WentDown(*this, S, From);
}

float ARoadTrip::ReachOf(FName Pattern, float Reach) const
{
	// Rings, trails and storms hit where they are. Everything else goes for somebody, and that can be him.
	static const TSet<FName> Picks = { "Pick", "Bomb", "Ball", "Line", "Link", "Spray", "Jet", "Chain" };
	const FSurfer* Boss = BossId && Picks.Contains(Pattern) && Buggy ? Surfers->Find(BossId) : nullptr;
	if (!Boss || Boss->bDead) return Reach;
	const FVector To = Boss->Pos - Buggy->GetActorLocation();
	const float Far = float(To.Size2D());
	return Far > TripSettings::BossSight * 100.f || (To | Buggy->GetActorForwardVector()) < .3f * Far ? Reach : FMath::Max(Reach, Far + 300.f);
}
