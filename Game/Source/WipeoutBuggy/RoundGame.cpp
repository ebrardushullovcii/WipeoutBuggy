#include "RoundGame.h"
#include "Fingers.h"
#include "FirstLook.h"
#include "PhoneHeat.h"
#include "PhonePace.h"
#include "PhoneQuickStart.h"
#include "PhoneSleep.h"
#include "PhoneUnseen.h"
#include "BreakingWaves.h"
#include "BossMoves.h"
#include "TowerSquares.h"
#include "Crowd.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "HAL/IConsoleManager.h"
#include "UnrealClient.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Endless.h"
#include "WhistlerAct.h"
#include "GlareAct.h"
#include "MaxAct.h"
#include "ShoreKit.h"
#include "Handbag.h"
#include "ClamAct.h"
#include "MapActors.h"
#include "NewCars.h"
#include "Arsenal.h"
#include "Birds.h"
#include "BuggyPawn.h"
#include "CarEffects.h"
#include "CarModels.h"
#include "FirstHour.h"
#include "CarStart.h"
#include "DamFinale.h"
#include "BuggyTuning.h"
#include "Engine/GameInstance.h"
#include "Engine/TargetPoint.h"
#include "EngineUtils.h"
#include "Finds.h"
#include "FrameCost.h"
#include "FxField.h"
#include "Kismet/GameplayStatics.h"
#include "Items.h"
#include "LootField.h"
#include "MapTrick.h"
#include "MergedTowers.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundPreload.h"
#include "RoundArt.h"
#include "RoundClock.h"
#include "LoadBook.h"
#include "RoundSave.h"
#include "SoundBoard.h"
#include "SpeedTest.h"
#include "Surprises.h"
#include "TankHats.h"
#include "TankActor.h"
#include "TowTower.h"
#include "TowerActor.h"
#include "TowerAct.h"
#include "TowerArt.h"
#include "ViewCull.h"
#include "Camera/PlayerCameraManager.h"
#include "TunePanel.h"
#include "WeaponKraken.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "WeaponStage.h"
#include "WeaponStormGrid.h"
#include "Wildlife.h"

FName ARoundGame::WaveList(FName Map) { return WaveList(Map, Mode); }

FName ARoundGame::WaveList(FName Map, FName Of)
{
	const FName Own = Of == "Normal" ? FGameData::Get().Table("maps").Get(Map).Name("WaveMode") : NAME_None;
	return Own.IsNone() ? Of : Own;
}

FName ARoundGame::MapName() const { return ADriveMap::NameOf(GetWorld()); }

ARoundGame::ARoundGame()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Static);
}

ARoundGame::~ARoundGame() = default;

void ARoundGame::EndPlay(const EEndPlayReason::Type Reason)
{
	Super::EndPlay(Reason);
}

FTowerArt& ARoundGame::TowerVisuals()
{
	if (!TowerArt)
	{
		TowerArt = MakeShared<FTowerArt>();
		TowerArt->Setup(this);
	}
	return *TowerArt;
}

void ARoundGame::BeginPlay()
{
	const double PrepBegan = FPlatformTime::Seconds();
	Super::BeginPlay();
	if (bStage) return;
	FString Given;
	if (FParse::Value(FCommandLine::Get(), TEXT("Difficulty="), Given)) Difficulty = FName(*Given);
	RoundSeed = FMath::Rand();
	FParse::Value(FCommandLine::Get(), TEXT("Towers="), KindsInPlay);
	// Players get all the waves. Test runs keep the short list, unless they ask for the long one.
	FString Test;
	if (FParse::Value(FCommandLine::Get(), TEXT("RoundTest="), Test) || FParse::Value(FCommandLine::Get(), TEXT("MenuTest="), Test) || FParse::Value(FCommandLine::Get(), TEXT("WeaponTest="), Test)) Mode = "Playtest";
	FParse::Value(FCommandLine::Get(), TEXT("Waves="), Mode);
	FParse::Value(FCommandLine::Get(), TEXT("Seed="), RoundSeed);
	// 0 is a brand new car, 1 has about two thirds of its upgrades, 2 has them all.
	if (int32 Upgraded = 0; FParse::Value(FCommandLine::Get(), TEXT("CarStage="), Upgraded)) SetStage(Upgraded);
	Buggy = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (Buggy) { AddTickPrerequisiteActor(Buggy); TickPrereqBuggy = Buggy; }
	Surfers = GetWorld()->SpawnActor<ACrowd>();
	{ const FLoadBook::FStep Its(TEXT("effects")); Effects = GetWorld()->SpawnActor<AFxField>(); }
	for (TActorIterator<ATankActor> It(GetWorld()); It; ++It) WaterTank = *It;
	Sounds = NewObject<USoundBoard>(this);
	{ const FLoadBook::FStep Its(TEXT("sounds")); Sounds->Setup(this); }
	FGameData::bTripArms = false; // what only Road Trip has stays there, even after a trip that never ended properly
	FGameData::Reload();
	Roads.Load(ADriveMap::NameOf(GetWorld()));
	// Squares can be turned: each has a marker in the level with its name on it.
	TMap<FName, FTransform> Marks;
	for (TActorIterator<ATargetPoint> It(GetWorld()); It; ++It) if (It->Tags.Num() > 1) Marks.Add(It->Tags[1], It->GetActorTransform());
	for (FTowerSite& S : Roads.Sites)
	{
		if (const FTransform* T = Marks.Find(FName(*FString::Printf(TEXT("TowerSquare_%02d"), S.Id)))) { S.Where = T->GetLocation(); S.Yaw = T->Rotator().Yaw; }
		else S.Where.Z = 1200.f;
	}
	if (!WaterTank)
	{
		const FTransform* At = Marks.Find("Tank");
		WaterTank = GetWorld()->SpawnActor<ATankActor>(At ? At->GetLocation() : FVector(Roads.Tank.X, Roads.Tank.Y, 1700.), FRotator::ZeroRotator);
	}
	if (Buggy) Buggy->OnCarChanged.AddWeakLambda(this, [this]
	{
		// Release the old trick's passengers on live swaps, before TakeCar forgets their IDs.
		if (!bNewSetup && Buggy && Trick.CarName() != Buggy->Model().Name) Trick.Drop(*this);
		// In the middle of a round the weapons stay. The new car's own one comes with the next round.
		const FName Had = CarInfo.StartingWeapon;
		TakeCar();
		if (!Had.IsNone()) CarInfo.StartingWeapon = Had;
	});
	{ const FLoadBook::FStep Its(TEXT("surfers")); Surfers->Setup(this, &Roads); }
	TowerSquares::Settle(Roads, Surfers->Grid);
	Weapons = GetWorld()->SpawnActor<AArsenal>();
	{ const FLoadBook::FStep Its(TEXT("weapons")); Weapons->Setup(this); }
	Thrower = GetWorld()->SpawnActor<AItemThrower>();
	{ const FLoadBook::FStep Its(TEXT("items")); Thrower->Setup(this); }
	Chests = GetWorld()->SpawnActor<ALootField>();
	{ const FLoadBook::FStep Its(TEXT("chests")); Chests->Setup(this); }
	{ const FLoadBook::FStep Its(TEXT("finds")); GetWorld()->SpawnActor<AFinds>()->Setup(this); }
	if (Buggy) Buggy->OnLanded.AddUObject(this, &ARoundGame::CarLanded);
	if (Buggy) Buggy->OnBounced.AddWeakLambda(this, [this](float) { FNewCars::Rang(*this); });
	GetWorld()->SpawnActor<AEndless>()->Setup(this);
	{ const FLoadBook::FStep Its(TEXT("surprises")); GetWorld()->SpawnActor<ASurprises>()->Setup(this); }
	{ const FLoadBook::FStep Its(TEXT("everything ahead")); RoundPreload::Warmup(*this); }
	// No gameplay code listens to Unreal overlap events or queries GetOverlappingActors; turn them off on baked map primitives too.
	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
		It->ForEachComponent<UPrimitiveComponent>(false, [](UPrimitiveComponent* Prim) { if (Prim && Prim->GetGenerateOverlapEvents()) Prim->SetGenerateOverlapEvents(false); });
	{ const FLoadBook::FStep Its(TEXT("start of the round")); Restart(); }
	// Otherwise they ask for their models in the first picture.
	const bool bDeferPrep = FPhoneQuickStart::DeferTitle() && Mood >= 2;
	if (!bDeferPrep)
	{
		if (ASurprises* Extra = ASurprises::Of(this); Extra && Weapons && FRoundArt::IsOpening(GetWorld())) { Extra->Prepare(Weapons->Art()); bSurprisesPrepared = true; }
	}
	FPhoneQuickStart::NoteRoundPrepDone((FPlatformTime::Seconds() - PrepBegan) * 1000.0);
}

void ARoundGame::TakeCar()
{
	const FGameData& D = FGameData::Get();
	const float Share = MaxHealth > 0.f ? Health / MaxHealth : 1.f;
	const FName Car = Buggy ? Buggy->Model().Name : FName("Buggy");
	UTunePanel* Panel = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	SeenTuning = Panel ? Panel->Version : 0;
	// New, today's at about two thirds of its upgrades, or everything. With the menus, the middle one is what the garage has.
	const int32 Stage = Panel && bSetup ? Panel->PickedCar() : CarStage;
	const bool bGarage = bSetup && Stage == 1;
	CarInfo = D.Car(Car, bGarage ? FCarStart::Levels(Setup.Levels) : FCarModel::Levels(Stage));
	if (bSetup)
	{
		const FDataRow& Bonus = D.Table("drivers").Get(Acting);
		if (!bDriverBonus) {}
		else if (float* V = CarInfo.Stats.Find(Bonus.Name("Stat"))) { if (Bonus.Text("Op") == TEXT("Multiply")) *V *= Bonus.Num("Value"); }
		if (const float* V = CarInfo.Stats.Find("PickupRadius")) CarInfo.PickupRadius = *V;
	}
	if (Buggy)
	{
		// Today's car without a garage drives with whatever the F1 menu holds. With one, the garage sets the numbers and what F1 changed counts on top.
		if (!bGarage && Stage == 1) Buggy->UseUsualTuning();
		else Buggy->SetTuning([this, Panel, bGarage](UBuggyTuning& T) { CarInfo.Drive(T); if (Panel && bGarage) Panel->AddChanges(T); });
	}
	MaxHealth = CarInfo.Health; Health = MaxHealth * Share;
	if (Trick.CarName() != Car) ResetTrick();
}

void ARoundGame::Restart(bool bKeepSeed)
{
	const bool bMeasureRestart = Mood < 2 && Serial > 0;
	if (bMeasureRestart) FPhoneQuickStart::NoteRestartBegin();
	if (Mood < 2 && Surfers) Surfers->EnsureArtReady();
	if (Mood < 2 && !bSurprisesPrepared)
	{
		if (ASurprises* Extra = ASurprises::Of(this); Extra && Weapons) { Extra->Prepare(Weapons->Art()); bSurprisesPrepared = true; }
	}
	if (Sounds) Sounds->EndRunAudio();
	// First, because merged towers still look at their tables when they go.
	for (ATowerActor* T : Towers) if (T) T->Destroy();
	Towers.Reset();
	if (TowerArt) TowerArt->Clear();
	Beat.Reset();
	TowerClock = 0.0;
	LastTowerMidTick = -1;
	LastTowerFarTick = -1;
	CachedBirds.Reset();
	CachedWildlife.Reset();
	bAmbientCached = false;
	FGameData::Reload(); // so an edited CSV counts from the next round on
	bBuilding = bMenu = bLooting = false; Waiting = 0.f;
	UGameplayStatics::SetGamePaused(this, false);
	const FGameData& D = FGameData::Get();
	PlayedMode = Mode;
	Waves = D.Waves(WaveList(MapName()), MapName()); HarderEnd(Waves);
	UsualWaves = Waves.Num(); bEndless = false;
	Kinds = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
	// The ones picked in the menu, which has counted the spots already: up to eight, or fewer if the player wanted that.
	const bool bPicked = bSetup && Setup.Towers.Num();
	if (bPicked) Kinds = Setup.Towers;
	else for (const FName K : D.TowerOrder) Kinds.AddUnique(K); // the first four keep their numbers, newer ones follow
	Kinds.RemoveAll([&D](FName K) { return !D.Tower(K) || !D.Tower(K)->bReady; });
	if (!bPicked && KindsInPlay < Kinds.Num()) Kinds.SetNum(KindsInPlay);
	AFinds::AddKinds(this, Kinds);
	++Serial;
	if (bSetup && !bKeepSeed) RoundSeed = FMath::Rand(); // a player's rounds are never the same twice
	FRandomStream KevinDice(int32(uint32(RoundSeed) * 29u + 11u));
	Acting = WhoActs(DriverName(), &KevinDice);
	// The menu says which car. Without it, so in tests, it stays the one that's there.
	if (bNewSetup && Buggy) Buggy->DriveThis(Setup.Car);
	// A test that starts straight on a map has no setup and drives the buggy. -RoundCar=Dragster picks another one, for example for -SpeedTest=crowd_1000 -SpeedCompare=BoostJets.
	if (FString Asked; !bSetup && Buggy && FParse::Value(FCommandLine::Get(), TEXT("RoundCar="), Asked)) Buggy->DriveThis(FName(*Asked));
	bNewSetup = false;
	TakeCar();
	Dice.Initialize(RoundSeed);
	Roads.ForgetAdded();
	bFanGrounded = false;
	Tornadoes.Reset(); ChargedUntil = FlyUntil = FlyReady = 0; LaunchedBy = INDEX_NONE; Queue.Reset(); Waters.Reset(); Drops.Reset(); Jets.Reset(); Snow.Reset();
	Surfers->Clear(); Effects->Clear(); Chests->Clear();
	FHandbags::Clear(*this);
	Weapons->Start(CarInfo.StartingWeapon);
	SeatDriver();
	ResetTrick();
	Thrower->Reset();
	News = FRoundNews(); Story = FWaveStory(); TankWas.Reset(); DoneWas.Reset();
	Xp = FMath::RoundToInt(DifficultyInfo().StartXp);
	XpBank = 0;
	bUsedCredit = false;
	TankMax = TankHealth = Rule("TankHealth");
	TankSpare = 0.f; TankSpareAt = 0.; CarSpare = 0.f; CarSpareAt = 0.;
	MaxHealth = Health = CarInfo.Health;
	Phase = ERoundPhase::Ready;
	WaveNow = 0; WaveSize = 0; bWrecked = bInGarage = bCrowned = false;
	RiderCredit = 0.f;
	MainRoads.Reset(); bHaunted = false;
	Nonstop.Wait(true);
	RepairReady = 0; RepairTime = 0; WaveClock = 0; LastIceAge = -1000.;
	FreeCar();
	if (WaterTank) WaterTank->Reset();
	if (Buggy) { Buggy->SoundScale = 0.4f; Buggy->SetWrecked(false); Buggy->ResetState(true); Buggy->BackToStart(); }
	if (Mood < 2) { Noise2D("RoundStart"); News.Began = GetWorld()->GetRealTimeSeconds(); }
	FRoundArt::Start(*this);
	if (Mood < 2 && Buggy && FPhoneQuickStart::FastFirstLook()) FFirstLook::Wear(*Buggy, 12.f);
	if (bMeasureRestart) FPhoneQuickStart::NoteRestartEnd();
}

void ARoundGame::ResetTrick()
{
	if (Buggy) { Buggy->SetSurfing(false); Buggy->SetStunt(0.f, 0.f); }
	FNewCars::Reset(*this);
	Trick.Reset(Buggy ? Buggy->Model().Name : FName("Buggy"));
}

void ARoundGame::SeatDriver()
{
	if (Buggy) Buggy->SetDriver(DriverName());
	const FDataRow& Bonus = FGameData::Get().Table("drivers").Get(Acting);
	const bool bAdds = bSetup && bDriverBonus && Bonus.Text("Op") == TEXT("Add");
	Weapons->Load.SetGift(bAdds ? Bonus.Name("Stat") : FName(), bAdds ? Bonus.Num("Value") : 0.f);
	Weapons->Refresh();
	bShield = bSetup && bDriverBonus && Bonus.Name("Stat") == "IgnoreFirstHit";
}

FName ARoundGame::WhoActs(FName Driver, FRandomStream* Stream)
{
	// Kevin tries out somebody else's bonus every round.
	if (Driver != "Kevin") return Driver;
	TArray<FName> Others;
	for (const FDataRow& R : FGameData::Get().Table("drivers").Rows) if (const FName Who(*R.Cells[0]); Who != "Kevin") Others.Add(Who);
	if (Others.IsEmpty()) return Driver;
	return Others[Stream ? Stream->RandHelper(Others.Num()) : FMath::RandHelper(Others.Num())];
}

void ARoundGame::SwapDriver(FName Name)
{
	Setup.Driver = Name;
	FRandomStream KevinDice(int32(uint32(RoundSeed) * 29u + 11u));
	Acting = WhoActs(Name, &KevinDice);
	if (bSetup) TakeCar();
	SeatDriver();
}

const FDifficultyInfo& ARoundGame::DifficultyInfo() const
{
	static const FDifficultyInfo Plain;
	const FDifficultyInfo* D = FGameData::Get().Difficulties.Find(Difficulty);
	return D ? *D : Plain;
}

const FWaveInfo* ARoundGame::WaveInfo() const
{
	const int32 I = Phase == ERoundPhase::Ready ? WaveNow : WaveNow - 1;
	return Waves.IsValidIndex(I) ? &Waves[I] : nullptr;
}

int32 ARoundGame::RoadsOpen() const { const FWaveInfo* W = WaveInfo(); return W ? W->RoadsOpen : Roads.Roads.Num(); }

int32 ARoundGame::SurfersLeft(int32* Possible) const
{
	int32 N = Surfers ? Surfers->Alive() : 0;
	int32 Spare = 0;
	for (const FGroup& G : Queue)
	{
		N += G.Count;
		if (Possible && ACrowd::bBreakingWaves && G.bRidesIn) Spare += BreakingWaves::Places(G.Enemy, WaveNow, G.Count, Difficulty);
	}
	if (Possible) *Possible = Spare;
	return N + Spare;
}

int32 ARoundGame::TankLook() const
{
	int32 Look = 0;
	for (const TPair<int32, float>& L : FGameData::Get().TankLooks) if (TankShare() <= L.Value) Look = L.Key;
	return Look;
}

// ---------------------------------------------------------------- waves

int32 ARoundGame::MainRoad(int32 OfWave) const
{
	const int32 From = FMath::RoundToInt(Rule("MainRoadFromWave"));
	if (OfWave < From || !Waves.IsValidIndex(OfWave - 1) || MainRoadShare() <= 0.f) return INDEX_NONE;
	if (const int32* Fixed = MainRoads.Find(OfWave)) return *Fixed;
	const int32 Open = FMath::Min(Waves[OfWave - 1].RoadsOpen, Roads.Roads.Num());
	if (Open < 2) return INDEX_NONE;
	// Fixed from the moment it's the next wave, so the lit road before the wave and the wave itself agree.
	const bool bSoon = OfWave <= WaveNow + 1;
	const int32* Before = MainRoads.Find(OfWave - 1);
	const int32 Last = Before ? *Before : OfWave > From && !bSoon ? MainRoad(OfWave - 1) : INDEX_NONE;
	FRandomStream Luck(int32(uint32(RoundSeed) + 77u + uint32(OfWave) * 131u));
	int32 Is = Last == INDEX_NONE || Last >= Open ? Luck.RandRange(0, Open - 1) : (Last + Luck.RandRange(1, Open - 1)) % Open;
	if (bSoon) MainRoads.Add(OfWave, Is);
	return Is;
}

bool ARoundGame::LandingFor(FGroup& G, const TArray<int32>& Full, float Room)
{
	const int32 Open = FMath::Min(Waves[WaveNow - 1].RoadsOpen, Full.Num());
	const auto Fits = [&](int32 r) { return Full[r] + G.Count <= FMath::Max(Room, float(G.Count)); };
	if (!Full.IsValidIndex(G.Road)) return true;
	// Some of the plain ones look for the landing on the side where the car is, once for each group.
	if (!G.bLooked && FGameData::Get().Enemy(G.Enemy).bCrowd && G.TurnedFrom == INDEX_NONE && Open > 1)
	{
		G.bLooked = true;
		if (bHaunted && Dice.FRand() < Try(LandNearTry, "LandNearCar"))
		{
			float Best = MAX_flt;
			int32 Is = INDEX_NONE;
			for (int32 r = 0; r < Open; ++r)
			{
				if (!Fits(r)) continue;
				float Near = MAX_flt;
				for (float M = 0.f; M <= Roads.Roads[r].Length(); M += 10.f) Near = FMath::Min(Near, FVector2f::DistSquared(Roads.Roads[r].At(M), Haunt));
				if (Near < Best) { Best = Near; Is = r; }
			}
			if (Is != INDEX_NONE) { G.Road = Is; return true; }
		}
	}
	if (Fits(G.Road)) return true;
	if (G.TurnedFrom != INDEX_NONE) return false; // the Bouncer said where
	int32 Is = INDEX_NONE;
	for (int32 r = 0; r < Open; ++r) if (Fits(r) && (Is == INDEX_NONE || Full[r] < Full[Is])) Is = r;
	if (Is == INDEX_NONE) return false;
	G.Road = Is;
	return true;
}

float ARoundGame::XpShare(const FSurfer& Who) const { return Who.bExtraRider ? 0.f : (Waves.IsValidIndex(WaveNow - 1) ? Waves[WaveNow - 1].XpMultiplier : 1.f) * Who.Part; }

float ARoundGame::FloodShare(int32 OfWave)
{
	const FGameData& D = FGameData::Get();
	return FDifficultyInfo::GrowShare(OfWave, FMath::RoundToInt(D.Rule("CrowdTimesFrom")), FMath::RoundToInt(D.Rule("CrowdTimesFull")));
}

float ARoundGame::FloodFalls(int32 OfWave)
{
	const FGameData& D = FGameData::Get();
	const float From = D.Rule("CrowdTimesFallFrom"), To = FMath::Max(D.Rule("CrowdTimesFallTo"), From + 1.f);
	return FMath::Clamp((OfWave - From) / (To - From), 0.f, 1.f);
}

float ARoundGame::FloodTough(int32 OfWave) { return FMath::Lerp(1.f, FMath::Lerp(FMath::Max(Try(ToughTry, "CrowdTougher"), .1f), 1.f, FloodFalls(OfWave)), FloodShare(OfWave)); }

float ARoundGame::CrowdTimes(int32 OfWave)
{
	const FGameData& D = FGameData::Get();
	// Late waves have thousands of their own. Many more would only wait on the ship.
	const float Times = FMath::Lerp(D.Rule("CrowdTimes"), D.Rule("CrowdTimesLate"), FloodFalls(OfWave));
	return CrowdSize * (1.f + (FMath::Max(Times, .1f) - 1.f) * FloodShare(OfWave));
}

int32 ARoundGame::HowMany(const FWaveGroup& G, int32 OfWave) const
{
	const FEnemyInfo& Who = FGameData::Get().Enemy(G.Enemy);
	const double Raw = FMath::RoundToDouble(double(G.Count) * double(DifficultyInfo().EnemyCount) * (Who.bBoss ? 1.0 : double(MoreSurfers)) * (Who.bCrowd ? double(CrowdTimes(OfWave)) : 1.0));
	return int32(FMath::Clamp(FMath::IsFinite(Raw) ? Raw : 1000000.0, 1.0, 1000000.0));
}

namespace
{
	// The board and the real spawn queue must agree even on replacement groups and stretched boss waves.
	struct FLandingPlan
	{
		int32 Riders;
		float Stretch, BoardShare;
		FLandingPlan(const ARoundGame& Game, const FWaveInfo& W, int32 Wave)
		{
			Riders = FMath::RoundToInt(FNonstop::Num("SurfPerSecond"));
			BoardShare = FMath::Lerp(ARoundGame::Try(ARoundGame::RideEarlyTry, "RideInEarly"), ARoundGame::Try(ARoundGame::RideInTry, "RideInShare"), ARoundGame::FloodFalls(Wave)) * ARoundGame::FloodShare(Wave);
			const bool bEscort = FNonstop::Num("SurfOn") > 0.f && Riders > 0 && W.Number >= FNonstop::Num("SurfFromWave") && W.Groups.ContainsByPredicate([](const FWaveGroup& Group) { return FGameData::Get().Enemy(Group.Enemy).bBoss; });
			Stretch = bEscort ? FMath::Max(1.f, FNonstop::Num(W.Number == Game.WaveCount() ? "SurfFinale" : "SurfEscort")) : 1.f;
		}
		bool Spread(const FWaveGroup& G) const { return Stretch > 1.f && (G.Enemy == "Surfer" || G.Enemy == "SurferNoodles"); }
		int32 Size(const FWaveGroup& G) const { return FMath::Max(1, Spread(G) ? FMath::Min(G.GroupSize, Riders) : G.GroupSize); }
		static bool Turn(int32 Group, float Share) { return FMath::FloorToInt((Group + 1) * Share + .5f) > FMath::FloorToInt(Group * Share + .5f); }
		bool Boards(int32 Group, bool bSpread, FName Who) const { return BoardShare > 0.f && !bSpread && FGameData::Get().Enemy(Who).bCrowd && Turn(Group, BoardShare); }
		static int32 Landing(const FWaveGroup& G, int32 Main, int32 Open, int32 N, int32 Shift, int32& Others)
		{
			if (G.Road) return G.Road - 1;
			if (Main == INDEX_NONE || FGameData::Get().Enemy(G.Enemy).bBoss) return (N + Shift) % Open;
			return Turn(N, ARoundGame::MainRoadShare()) ? Main : (Main + 1 + Others++ % (Open - 1)) % Open;
		}
	};
}

int32 ARoundGame::PreviewArrivals(const FWaveInfo& W, TFunctionRef<void(FName, int32, int32)> Send) const
{
	int32 Spare = 0;
	const FLandingPlan Plan(*this, W, W.Number);
	FRandomStream PreviewDice = Dice;
	const int32 Main = W.RoadsOpen > 1 ? MainRoad(W.Number) : INDEX_NONE;
	int32 Shut = INDEX_NONE, To = INDEX_NONE;
	const bool Reroute = FBouncer::Pick(*this, W.RoadsOpen, Shut, To, false);
	for (const FWaveGroup& G : Surfers->Special.InWave(W.Groups))
	{
		const int32 Shift = PreviewDice.RandRange(0, FMath::Max(W.RoadsOpen - 1, 0));
		int32 Others = Shift;
		const int32 Total = HowMany(G, W.Number);
		const int32 StepSize = FMath::Max(Plan.Size(G), FMath::DivideAndRoundUp(Total, 256));
		for (int32 N = 0, Left = Total; Left > 0; ++N)
		{
			const int32 Size = FMath::Min(StepSize, Left);
			int32 Road = FLandingPlan::Landing(G, Main, W.RoadsOpen, N, Shift, Others);
			if (Reroute && Road == Shut && !FGameData::Get().Enemy(G.Enemy).bBoss) Road = To;
			Send(G.Enemy, Size, Road);
			if (ACrowd::bBreakingWaves && Plan.Boards(N, Plan.Spread(G), G.Enemy))
				Spare += BreakingWaves::Places(G.Enemy, W.Number, Size, Difficulty);
			Left -= Size;
		}
	}
	return Spare;
}

void ARoundGame::StartWave()
{
	if (!CanStartWave()) return;
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_Round_StartWave);
	FRoundSave::Get().BeforeWave(*this);
	const FWaveInfo& W = Waves[WaveNow++];
	Phase = ERoundPhase::Fighting;
	bCrowned = false;
	TankWas = News.TankBy; DoneWas = News.DoneBy;
	Queue.Reset();
	CrowdNow = CrowdTimes(WaveNow);
	const float Arrive = FMath::Lerp(1.f, ArrivalTry >= 0.f ? ArrivalTry : Rule("CrowdArrival"), FloodShare(WaveNow));
	RiderCredit = 0.f;
	WaveSize = Surfers->Alive(); // whoever is left of the last one, when waves start by themselves
	bShield = bSetup && bDriverBonus && FGameData::Get().Table("drivers").Get(Acting).Name("Stat") == "IgnoreFirstHit";
	const double Now = Surfers->Clock();
	const int32 Main = W.RoadsOpen > 1 ? MainRoad(WaveNow) : INDEX_NONE;
	// Keep fresh groups arriving through a boss fight, without adding anyone or holding back the armor.
	const FLandingPlan Plan(*this, W, WaveNow);
	for (const FWaveGroup& G : Surfers->Special.InWave(W.Groups))
	{
		const int32 Count = HowMany(G, WaveNow);
		const bool bSpread = Plan.Spread(G);
		const int32 LandingSize = FMath::Max(Plan.Size(G), FMath::DivideAndRoundUp(Count, 256));
		const int32 Groups = FMath::Max(FMath::DivideAndRoundUp(Count, LandingSize), 1);
		const int32 Shift = Dice.RandRange(0, FMath::Max(W.RoadsOpen - 1, 0));
		int32 Left = Count, Others = Shift;
		for (int32 g = 0; g < Groups; ++g)
		{
			const int32 K = FMath::Min(LandingSize, Left);
			Left -= K;
			const int32 Road = FLandingPlan::Landing(G, Main, W.RoadsOpen, g, Shift, Others);
			const float Offset = Groups > 1 ? float(g) / (Groups - 1) * G.OverSeconds * (FGameData::Get().Enemy(G.Enemy).bCrowd ? Arrive : 1.f) : 0.f;
			const float Delay = bSpread ? Offset * (Plan.Stretch - 1.f) : 0.f;
			Queue.Add({ Now + G.StartSecond + Offset + Delay, G.Enemy, K, Road, Delay });
			Queue.Last().bRidesIn = Plan.Boards(g, bSpread, G.Enemy);
		}
		WaveSize = int32(FMath::Min<int64>(int64(WaveSize) + Count, MAX_int32));
	}
	// Kraken's bouncer closes the emptiest landing place, and everybody goes to the best defended one.
	if (int32 Shut, To; FBouncer::Pick(*this, W.RoadsOpen, Shut, To))
		for (FGroup& G : Queue) if (G.Road == Shut && !FGameData::Get().Enemy(G.Enemy).bBoss) { G.TurnedFrom = Shut; G.Road = To; G.At += FBouncer::Late(); }
	Queue.Sort([](const FGroup& A, const FGroup& B) { return A.At < B.At; });
	// In a version without loot the first weapon levels up by itself.
	if (W.StartingWeaponLevel > WeaponLevel() && WeaponLevel() > 0) SetWeaponLevel(W.StartingWeaponLevel);
	int32 Previous = 0;
	for (int32 i = 0; i < WaveNow - 1; ++i) Previous += Waves[i].Chests;
	const int32 OnMap = Chests->MapCount(Previous, W.Chests);
	Chests->PlanWave(OnMap);
	// A chest on the map takes the place of one hunt. A boss always carries the prize alone.
	// Pick from the final queue, after substitutions and rerouting. With several hunts each part of the wave has its own, so the next one comes when the first is over. Ties go to the first arrival.
	if (ALootField::bCarriers && !Queue.IsEmpty())
	{
		if (FGroup* Boss = Queue.FindByPredicate([](const FGroup& G) { return FGameData::Get().Enemy(G.Enemy).bBoss; })) Boss->bChest = true;
		else
		{
			const int32 Hunts = FMath::Min(ALootField::Prizes(WaveNow) - OnMap, Queue.Num());
			for (int32 h = 0; h < Hunts; ++h)
			{
				FGroup* Best = nullptr;
				float MostHealth = -1.f;
				const int32 From = int32(int64(Queue.Num()) * h / Hunts), To = int32(int64(Queue.Num()) * (h + 1) / Hunts);
				for (int32 i = From; i < To; ++i)
				{
					FGroup& G = Queue[i];
					const FEnemyInfo& Info = FGameData::Get().Enemy(G.Enemy);
					const float Hp = Info.Health * Surfers->Newer.Health(G.Enemy, W.HealthMultiplier * DifficultyInfo().EnemyHealth * TougherSurfers);
					if (Hp > MostHealth) { Best = &G; MostHealth = Hp; }
				}
				if (Best) Best->bChest = true;
			}
		}
	}
	Thrower->Fill();
	for (ATowerActor* T : Towers) { T->Charge = 0.f; T->bReleased = T->bBeamOn = false; T->RainUntil = 0.; }
	for (ATowerActor* T : Towers) { T->EarnedLastWave = T->Earned - T->EarnedAtWaveStart; T->EarnedAtWaveStart = T->Earned; }
	News.WaveStarted = Now;
	News.WaveKills = 0;
	WaveClock = Now;
	Noise2D("WaveStart");
	if (WaveNow > 1 && W.RoadsOpen > Waves[WaveNow - 2].RoadsOpen) Noise2D("RoadOpen", 0.8f);
	RushAt = W.Rush() && WaveNow == Waves.Num() ? Now + W.Rush()->StartSecond : 0.0;
}

void ARoundGame::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ARoundGame_Tick);
	Super::Tick(Dt);
	if (bStage) return;
	const FFrameCost::FScope Cost(FFrameCost::Rest);
	if (!Buggy) Buggy = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (Buggy && TickPrereqBuggy.Get() != Buggy) { AddTickPrerequisiteActor(Buggy); TickPrereqBuggy = Buggy; }
	if (bSetup) if (const UTunePanel* Panel = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr; Panel && Panel->Version != SeenTuning)
	{
		const FName Had = CarInfo.StartingWeapon; // weapons stay for the rest of the round
		TakeCar();
		if (!Had.IsNone()) CarInfo.StartingWeapon = Had;
	}
	if (Buggy) Buggy->bWaits = bSettling;
	if (Waiting > 0.f && !bSettling)
	{
		Waiting -= FMath::Min(FApp::GetDeltaTime(), 0.05);
		if (Waiting <= 0.f) { Waiting = 0.f; UGameplayStatics::SetGamePaused(this, bBuilding || bMenu || bLooting); if (FPhoneHeat::bBetween120) FPhoneHeat::SyncBetween(); }
	}
	const bool bPaused = GetWorld()->IsPaused() || bFreezeVisuals;
	const bool bPaceBetween = !bPaused && !bSettling && FPhonePace::IsBetween();
	const bool bReprojected = FPhonePace::IsReprojected();
	const float RawSafeDt = FMath::Min(Dt, 0.05f);
	const float SafeDt = (!bPaused && !bSettling && FPhonePace::IsPacing()) ? FPhonePace::StepDt() : RawSafeDt;
	if (Buggy && !bPaused && !bSettling && !bPaceBetween)
	{
		const FVector2f Here(Buggy->GetActorLocation().X, Buggy->GetActorLocation().Y);
		Haunt = bHaunted ? FMath::Lerp(Haunt, Here, 1.f - FMath::Exp(-SafeDt / 30.f)) : Here;
		bHaunted = true;
	}
	const bool bMenuSleep = FPhoneSleep::MenuSleep();
	const bool bWorldCovered = (bMenuSleep && (Mood >= 2 || FPhoneSleep::IsWorldCovered(GetWorld())))
		|| (FPhoneUnseen::IsWorldCovered(GetWorld()) && (bPaused || IsOver() || Mood >= 2));
	// A slow frame can take multiple steps. Never carry work into it or across a menu.
	const bool bInFight = !bPaused && !bSettling && !bBuilding && !bLooting && !bMenu && Phase == ERoundPhase::Fighting;
	const bool bPrepare = FCrowdFast::bPrepareSpacing && FCrowdFast::bEnabled && FFightBeat::PerSecond == 60.f && bInFight
		&& RawSafeDt > 0.f && RawSafeDt < 1.f / 65.f && FApp::GetDeltaTime() < 1.0 / 65.0
		&& !FSpeedLab::bNoSurferWalk && !FSpeedLab::bNoSurferThink;
	if (!bPrepare) Surfers->ForgetStep();
	if (bPaceBetween)
	{
		// 120 Hz in-between frame: rules, crowd, towers, weapons, loot, effects and sound decisions stay on the exact 60 Hz beat.
		// If PrepareCrowd spacing is explicitly enabled, kick off the next step's spacing job here while skipping the fight tick.
		if (bPrepare)
		{
			Surfers->Workers.BeginFrame(bInFight, RawSafeDt, FApp::GetDeltaTime());
			Surfers->PrepareStep();
		}
		// On native drawn frames (not reprojected by WildPicture), smoothly advance active moving instance pools between 60 Hz steps.
		if (!bWorldCovered && FPhonePace::SmoothBetween())
		{
			const float Share = FPhonePace::Alpha();
			if (!FSpeedLab::bNoSurferDraw && Surfers) { const FFrameCost::FScope Its(FFrameCost::DrawCrowd); Surfers->GlideBetween(Share); }
			if (!FSpeedLab::bNoWeaponsDraw && Weapons) { const FFrameCost::FScope Its(FFrameCost::DrawWeapons); Weapons->GlideBetween(Share); }
		}
		return;
	}
	Surfers->Workers.BeginFrame(bInFight, RawSafeDt, FApp::GetDeltaTime());
	const uint32 BeforeFight = Beat.StepCount();
	if (!bPaused && !bSettling)
	{
		// Clamp to MaxPhysicsDeltaTime (0.05 s) so fight simulation stays in lockstep with car physics on hitches/pauses,
		// and cut frames above 34 ms into <= 1/60 s substeps so waves, towers and weapons never take giant leaps.
		const int32 Steps = SafeDt > 0.034f ? FMath::CeilToInt(SafeDt / (1.f / 60.f)) : 1;
		const float SafeReal = FPhonePace::IsPacing() ? FMath::Min(FPhonePace::StepRealDt(), 0.05f) : FMath::Min(float(FApp::GetDeltaTime()), 0.05f);
		for (int32 i = 0; i < Steps && !bLooting; ++i) Fight(SafeDt / Steps, SafeReal / Steps);
	}
	if (bPrepare && Beat.IsGliding() && Beat.StepCount() == BeforeFight
		&& Phase == ERoundPhase::Fighting && !bBuilding && !bLooting && !bMenu)
		Surfers->PrepareStep();
	if (bWorldCovered || bReprojected)
	{
		if (bWorldCovered)
		{
			PausedDrawFrames = 0;
			if (bLooting && Chests) Chests->StepPreload();
		}
		if (Sounds && !FSpeedLab::bNoSounds)
		{
			const FFrameCost::FScope Its(FFrameCost::Sounds);
			Sounds->Follow(bFreezeVisuals ? 0.f : (bPaused ? FMath::Min(float(FApp::GetDeltaTime()), 0.05f) : SafeDt));
		}
		return;
	}
	const bool bQuietPause = bMenuSleep && bPaused && !bFreezeVisuals;
	static TWeakObjectPtr<ARoundGame> LastPausedCamRound;
	static FVector LastPausedCamEye = FVector::ZeroVector, LastPausedCamFwd = FVector::ForwardVector;
	static double LastPausedCamFov = 0.0;
	bool bBuildCamMoved = false;
	if (bQuietPause && bBuilding)
	{
		const FViewCull& BuildCull = FViewCull::Current(GetWorld());
		if (BuildCull.bHasCamera)
		{
			bBuildCamMoved = LastPausedCamRound.Get() != this || BuildCull.bCameraCut
				|| FVector::DistSquared(BuildCull.Eye, LastPausedCamEye) > 1.0
				|| (BuildCull.Forward | LastPausedCamFwd) < 0.99999
				|| FMath::Abs(BuildCull.CamFov - LastPausedCamFov) > 0.01;
			if (bBuildCamMoved)
			{
				LastPausedCamRound = this;
				LastPausedCamEye = BuildCull.Eye;
				LastPausedCamFwd = BuildCull.Forward;
				LastPausedCamFov = BuildCull.CamFov;
			}
		}
	}
	else if (LastPausedCamRound.Get() == this) LastPausedCamRound.Reset();
	const UTunePanel* TunePanel = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr;
	const bool bTuneOpen = TunePanel && TunePanel->IsOpen();
	if (!bQuietPause || bTuneOpen || bBuilding != bLastPausedBuilding || Serial != LastPausedSerial || bBuildCamMoved)
	{
		PausedDrawFrames = 0;
		bLastPausedBuilding = bBuilding;
		LastPausedSerial = Serial;
	}
	// In Build mode, keep crowd/weapons refreshing while the sky camera rises/pans/zooms and for 3 settle frames
	// (covering 3-frame staggered far-surfer updates), then sleep once the camera is still.
	const bool bSkipFrozenWorld = bQuietPause && PausedDrawFrames >= (bBuilding ? 3 : 1);
	if (bQuietPause) ++PausedDrawFrames;
	if (!bSkipFrozenWorld) { const FFrameCost::FScope Its(FFrameCost::DrawCrowd); Beat.Show(*Surfers); }
	if (!FSpeedLab::bNoTowerParts && (!bSkipFrozenWorld || bBuilding))
	{
		const FFrameCost::FScope Its(FFrameCost::TowerParts);
		const float AnimDt = bFreezeVisuals ? 0.f : (bPaused ? FMath::Min(float(FApp::GetDeltaTime()), 0.05f) : SafeDt);
		// Synchronized time-based cadence (20 Hz mid / 10 Hz far) so throttled towers stay smooth at any FPS and don't beat against 60 Hz FightBeat steps.
		// While visuals are frozen (e.g. ProofTest=look camera moves), still step the cadence clock so far LODs settle within a few frames.
		const float CadenceDt = bFreezeVisuals ? FMath::Min(float(FApp::GetDeltaTime()), 0.05f) : AnimDt;
		TowerClock += CadenceDt;
		const int64 MidTick = FMath::FloorToInt64(TowerClock / 0.05 + 1e-6);
		const int64 FarTick = FMath::FloorToInt64(TowerClock / 0.10 + 1e-6);
		FTowerView View;
		View.Frame = FPhonePace::IsPacing() ? FPhonePace::FullFrameCount() : GFrameCounter;
		View.bMidTick = (MidTick != LastTowerMidTick);
		View.bFarTick = (FarTick != LastTowerFarTick);
		LastTowerMidTick = MidTick;
		LastTowerFarTick = FarTick;
		// Share the fresh live camera snapshot with FViewCull so instant cuts wake sleeping towers on frame 0 and never lag a frame behind BuggyPawn.
		const FViewCull& LiveCull = FViewCull::Current(GetWorld());
		if (LiveCull.bHasCamera)
		{
			View.CamLoc = LiveCull.Eye;
			View.CamForward = LiveCull.Forward;
			View.CamRight = LiveCull.Right;
			View.CamUp = LiveCull.Up;
			View.bCameraCut = LiveCull.bCameraCut;
			const double HalfH = FMath::DegreesToRadians(FMath::Clamp(LiveCull.CamFov, 40.0, 140.0) * 0.5);
			const double TanHalfFovH = FMath::Max(FMath::Tan(HalfH), 0.1);
			View.TanHalfH = TanHalfFovH * 1.35;
			View.TanHalfV = View.TanHalfH * 0.80;
			double ViewAspect = 16.0 / 9.0;
			if (GEngine && GEngine->GameViewport && GEngine->GameViewport->Viewport)
			{
				const FIntPoint ViewportSz = GEngine->GameViewport->Viewport->GetSizeXY();
				if (ViewportSz.X > 0 && ViewportSz.Y > 0) ViewAspect = FMath::Max(double(ViewportSz.X) / double(ViewportSz.Y), 1.0);
			}
			// The field of view is the width of a 16:9 picture. A wider screen shows more at the sides, and the towers there are in view too.
			View.TanHalfH *= FMath::Max(ViewAspect / (16.0 / 9.0), 1.0);
			static IConsoleVariable* LodScaleVar = IConsoleManager::Get().FindConsoleVariable(TEXT("r.StaticMeshLODDistanceScale"));
			const double UserLodScale = LodScaleVar ? FMath::Max(double(LodScaleVar->GetFloat()), 0.1) : 1.0;
			const double ProjMult = ViewAspect / TanHalfFovH;
			View.LodDistScale = (ProjMult / 2.19) / UserLodScale;
			View.bHasCam = true;
		}
		CachedTowerView = View;
		{
			TRACE_CPUPROFILER_EVENT_SCOPE(WB_Towers_Animate);
			for (ATowerActor* T : Towers) T->Animate(AnimDt, bPaused, &View);
			FGlare::FlushSharedShorts(*this);
		}
		if (TowerArt) TowerArt->EndFrame();
		if (WaterTank && !bSkipFrozenWorld) WaterTank->Animate(bFreezeVisuals ? 0.f : SafeDt, *this, &View);
	}
	const float DrawDt = bFreezeVisuals ? 0.f : SafeDt;
	if (Sounds && !FSpeedLab::bNoSounds) { const FFrameCost::FScope Its(FFrameCost::Sounds); Sounds->Follow(bFreezeVisuals ? 0.f : (bPaused ? FMath::Min(float(FApp::GetDeltaTime()), 0.05f) : SafeDt)); }
	if (!bSkipFrozenWorld)
	{
		if (!FSpeedLab::bNoSurferDraw) { const FFrameCost::FScope Its(FFrameCost::DrawCrowd); Surfers->Draw(DrawDt); }
		if (!FSpeedLab::bNoWeaponsDraw) { const FFrameCost::FScope Its(FFrameCost::DrawWeapons); DrawWater(); Weapons->Draw(DrawDt); Thrower->Draw(DrawDt); }
	}
	if (!FSpeedLab::bNoShots && (!bSkipFrozenWorld || bBuilding)) { TRACE_CPUPROFILER_EVENT_SCOPE(WB_Effects_Draw); const FFrameCost::FScope Its(FFrameCost::Effects); Effects->Draw(); }
	if (!bSkipFrozenWorld) { const FFrameCost::FScope Its(FFrameCost::DrawCrowd); Beat.Hide(*Surfers); }
}

void ARoundGame::ReleaseEscort()
{
	// Restore the planned times if the boss falls early or F1 stops the riders. Keep any delay from the Bouncer.
	if (!Queue.ContainsByPredicate([](const FGroup& Group) { return Group.EscortDelay > 0.f; })) return;
	for (FGroup& Pending : Queue) { Pending.At -= Pending.EscortDelay; Pending.EscortDelay = 0.f; }
	Queue.Sort([](const FGroup& A, const FGroup& B) { return A.At < B.At; });
}

void ARoundGame::Fight(float Dt, float RealDt)
{
	if (FNonstop::Num("SurfOn") <= 0.f) { RiderCredit = 0.f; ReleaseEscort(); }
	const bool bRunning = !IsOver();
	if (Nonstop.Advance(*this, Dt)) StartWave();
	const double Now = Surfers->Clock();
	if (Phase == ERoundPhase::Fighting)
	{
		News.WaveSeconds = Now - WaveClock;
		if (RushAt > 0.0 && Now >= RushAt) { RushAt = 0.0; Noise2D("LastRush"); }
	}
	// A loaded round and a test bring only the float along, so the clock starts from it then.
	if (float(News.ExactSeconds) != News.RoundSeconds) News.ExactSeconds = News.RoundSeconds;
	News.RoundSeconds = float(News.ExactSeconds += bRunning ? Dt : 0.f);
	Surfers->PassTime(Dt);
	const float Think = Beat.Take(Dt, RealDt); // 0 in most pictures when they come fast
	if (Think > 0.f)
	{
		if (Phase == ERoundPhase::Fighting)
		{
			TRACE_CPUPROFILER_EVENT_SCOPE(WB_Round_Spawn);
			const double SpawnNow = Surfers->Clock();
			const int32 Most = ACrowd::MostAtOnce();
			// Nobody lands where there is no room: the group goes to another open landing, or waits on the ship while the next ones have a look.
			const float Room = Try(LandingTry, "LandingRoom");
			TArray<int32> Full;
			if (Room > 0.f && !Queue.IsEmpty() && Queue[0].At <= SpawnNow && Surfers->Alive() < Most) Surfers->FullestAtLandings(Full);
			for (int32 q = 0, Asked = 0; q < Queue.Num() && Queue[q].At <= SpawnNow;)
			{
				// The entrance plays on the wave clock. Don't leave the real boss
				// waiting behind a full beach, or behind 60 blocked landing groups.
				if (Asked >= 60 || Surfers->Alive() >= Most)
				{
					if (!FBossMoves::bOnTime) break;
					const FGameData& Data = FGameData::Get();
					if (!Waves[WaveNow - 1].Groups.ContainsByPredicate([&Data](const FWaveGroup& Group) { return Data.Enemy(Group.Enemy).bBoss; })) break;
					while (q < Queue.Num() && Queue[q].At <= SpawnNow && !Data.Enemy(Queue[q].Enemy).bBoss) ++q;
					if (q == Queue.Num() || Queue[q].At > SpawnNow) break;
				}
				++Asked;
				const FEnemyInfo& Kin = FGameData::Get().Enemy(Queue[q].Enemy);
				// A waiting group must remember it already looked for the car, even when every landing was full.
				if (Full.Num() && !Kin.bBoss && !Kin.bFlies && !LandingFor(Queue[q], Full, Room)) { ++q; continue; }
				const FGroup G = Queue[q];
				Queue.RemoveAt(q, 1, EAllowShrinking::No);
				const FWaveInfo& W = Waves[WaveNow - 1];
				const FEnemyInfo& Who = FGameData::Get().Enemy(G.Enemy);
				const bool bBoss = Who.bBoss;
				const FVector2f Ship = Roads.Roads[G.Road].At(4.f);
				if (Roads.Roads.IsValidIndex(G.TurnedFrom))
				{
					const FVector2f Door = Roads.Roads[G.TurnedFrom].At(4.f);
					Detail("bouncer_no", FVector(Door.X, Door.Y, 300.), 4.f, true);
				}
				Noise("Arrive", FVector(Ship.X, Ship.Y, 300.));
				const bool bBoarding = Who.bCrowd && G.bRidesIn;
				int32 Extra = bBoarding && ACrowd::bBreakingWaves ? Surfers->ExtraRiders(G.Road, G.Enemy, G.Count) : 0;
				if (Extra && Full.IsValidIndex(G.Road)) Extra = FMath::Min(Extra, FMath::Max(0, FMath::FloorToInt(Room) - Full[G.Road] - G.Count));
				WaveSize = int32(FMath::Min<int64>(int64(WaveSize) + Extra, MAX_int32));
				for (int32 i = 0; i < G.Count + Extra; ++i)
				{
					FSurfer& S = Surfers->Spawn(G.Enemy, G.Road, Dice.FRand() * (Who.bCrowd && Room > 0.f ? FMath::Max(Rule("LandingDeep"), 6.f) : 6.f), Dice.FRandRange(-500.f, 500.f), Surfers->Newer.Health(G.Enemy, W.HealthMultiplier * (bBoss ? DifficultyInfo().BossHealth * TougherBosses : DifficultyInfo().EnemyHealth * TougherSurfers)) * OneOf(Who) * (Who.bCrowd ? FloodTough(WaveNow) : 1.f), W.DamageMultiplier * DifficultyInfo().EnemyDamage * OneOf(Who));
					S.bChestCarrier = G.bChest && i == 0;
					S.bExtraRider = i >= G.Count;
					S.Part = OneOf(Who);
				}
				if (Full.IsValidIndex(G.Road)) Full[G.Road] += G.Count + Extra;
				if (bBoarding) Surfers->RideIn(G.Road, G.Count + Extra, Extra);
			}
		}
		const FFrameCost::FScope Its(FFrameCost::Walk);
		Surfers->Advance(Think);
	}
	News.Peak = FMath::Max(News.Peak, Surfers->Alive());
	if (!IsOver()) TowersBuy(Dt);
	if (Think > 0.f)
	{
		if (!IsOver() && !FSpeedLab::bNoTowerAim)
		{
			TRACE_CPUPROFILER_EVENT_SCOPE(WB_Towers_Think);
			const FFrameCost::FScope Its(FFrameCost::Towers);
			for (int32 i = 0; i < Towers.Num(); ++i) Towers[i]->Think(Think);
		}
		Beat.End(*Surfers);
	}
	if (!IsOver())
	{
		if (Buggy)
		{
			const FFrameCost::FScope Its(FFrameCost::Car);
			if (!FSpeedLab::bNoWorldPhysics) DriveIntoSurfers(Dt);
			if (!IsOver()) { Garage(Dt); ParkAtTowers(Dt); TowersHelpCar(Dt); }
		}
		if (!IsOver() && !FSpeedLab::bNoTowerAim) { FMax::Advance(*this, Dt); FShore::Advance(*this, Dt); }
	}
	if (!FSpeedLab::bNoWeaponsThink)
	{
		{ const FFrameCost::FScope Its(FFrameCost::Weapons); Weapons->Advance(Dt); }
		if (!IsOver()) FHandbags::Advance(*this, Dt);
		Trick.Advance(*this, Dt);
		if (!IsOver()) FNewCars::Advance(*this, Dt);
		Thrower->Advance(Dt);
	}
	// The Dance floor's Drop: everything fires at once and reloads from there.
	if (FTheDrop::Take() && !IsOver()) { for (ATowerActor* T : Towers) if (!T->IsKnockedOut()) T->FireNow(); Weapons->FireNow(); }
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Chests);
		if (!IsOver()) Chests->Advance(Dt);
	}
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Finds_And_Surprises);
		if (AFinds* F = AFinds::Of(this)) F->Advance(Dt);
		if (ASurprises* S = ASurprises::Of(this)) S->Advance(Dt);
	}
	{
		TRACE_CPUPROFILER_EVENT_SCOPE(WB_Waters_Tornadoes_Drops);
		if (!FSpeedLab::bNoTowerFx)
		{
			MoveWaters(Dt);
			if (Think > 0.f) MoveTornadoes(Think);
		}
		MoveDrops(Dt);
	}
	if (!FSpeedLab::bNoTowerFx)
	{
		for (FJet& J : Jets) J.Time += Dt;
		Jets.RemoveAll([](const FJet& J) { return J.Time > 0.3f; });
		for (FSnowRow& S : Snow) S.Time += Dt;
		Snow.RemoveAll([](const FSnowRow& S) { return S.Time > S.Seconds; });
	}
	if (AEndless* E = AEndless::Of(this)) E->Advance(Dt);
	if (!FSpeedLab::bNoShots) { const FFrameCost::FScope Its(FFrameCost::Shots); TRACE_CPUPROFILER_EVENT_SCOPE(WB_Round_EffectsAdvance); Effects->Advance(Dt); }
	if (!IsOver()) CheckEnd();
}

void ARoundGame::CheckEnd()
{
	if (Phase != ERoundPhase::Fighting) return;
	if (bCrowned && !Queue.ContainsByPredicate([](const FGroup& G) { return FGameData::Get().Enemy(G.Enemy).bBoss; }) && !Surfers->Boss())
	{
		// Nobody else comes, and whoever is left goes home, for nobody's XP. The boss stays for its ending.
		SkipQueue();
		Surfers->DropPending();
		for (FSurfer& S : Surfers->Surfers) if (!S.bDead) Surfers->Leave(S, .6f);
	}
	// LastWaveGivesUp in the rules table: once everybody of the last wave has landed and no boss is left, the last few give up and leave, for nobody's XP.
	// Otherwise a round ends with a search for a handful of surfers that the towers keep away and can hardly hurt.
	if (!Queue.Num() && !bEndless && WaveNow >= Waves.Num() && !Surfers->Boss())
		if (const int32 Few = FMath::RoundToInt(FNonstop::Num("LastWaveGivesUp")); Few > 0 && Surfers->Alive() <= Few)
			for (FSurfer& S : Surfers->Surfers) if (!S.bDead) Surfers->Leave(S, .6f);
	if (Queue.Num()) return;
	if ((Surfers->Alive() || Surfers->Special.KeepsWave()) && !FNonstop::IsNearlyOver(*this)) return;
	News.WaveCleared = Surfers->Clock();
	Story = Tell(TankWas, DoneWas);
	if (bEndless) AddExtraWave();
	if (WaveNow >= Waves.Num())
	{
		Phase = ERoundPhase::Won;
		News.Ended = Surfers->Clock();
		if (Chests && Chests->IsPicking()) Chests->Close();
		// A player can leave on this very frame. Pay every earned hat now.
		if (ASurprises* Odd = ASurprises::Of(this)) Odd->FinishHats();
		FreeCar();
		Noise2D("Win");
		if (WaterTank) Effects->Confetti(WaterTank->GetActorLocation() + FVector(0, 0, 3200.f), 140);
		if (bWaveBreakGC && !ASpeedTest::IsRunning() && GEngine) GEngine->ForceGarbageCollection(false);
		return;
	}
	Phase = ERoundPhase::Ready;
	// A small surprise ends with its wave, here and not a frame later: what it still owes lies on the ground before the round is saved, so a round that is continued from here has it too.
	if (ASurprises* Odd = ASurprises::Of(this)) Odd->Small.WaveOver(*this);
	for (ATowerActor* T : Towers) if (T && !T->IsKnockedOut() && !T->IsHidden() && T->Character()) T->Character()->WaveCleared();
	Nonstop.Wait(false);
	Noise2D("WaveClear");
	static double Cleaned = 0.;
	if (const double Seconds = FPlatformTime::Seconds(); bWaveBreakGC && Seconds - Cleaned >= WaveBreakGCEvery && !ASpeedTest::IsRunning() && GEngine) { Cleaned = Seconds; GEngine->ForceGarbageCollection(false); }
}

FWaveStory ARoundGame::Tell(const TMap<FString, float>& Tank, const TMap<FName, float>& Done) const
{
	FWaveStory S;
	S.Wave = WaveNow;
	double Most = 0.0, Sum = 0.0;
	for (const TPair<FString, float>& T : News.TankBy)
	{
		const double D = double(T.Value) - double(Tank.FindRef(T.Key));
		if (!FMath::IsFinite(D) || !FGameData::Get().Table("enemies").Find(FName(*T.Key))) continue; // from the F1 menu or a test
		S.Lost += float(D);
		if (D > Most) { Most = D; S.Worst = FName(*T.Key); }
	}
	// A scratch isn't worth a warning.
	if (S.Lost < TankMax * .01f) S.Worst = NAME_None;
	S.WorstShare = float(Most / FMath::Max(double(S.Lost), 0.01));
	Most = 0.0;
	for (const TPair<FName, float>& T : News.DoneBy)
	{
		const double D = double(T.Value) - double(Done.FindRef(T.Key));
		if (!FMath::IsFinite(D)) continue;
		Sum += D;
		if (D > Most) { Most = D; S.Best = T.Key; }
	}
	S.BestShare = float(Most / FMath::Max(Sum, 0.01));
	S.bTower = FGameData::Get().Tower(S.Best) != nullptr;
	return S;
}

FString ARoundGame::NameOf(const FWaveStory& S) const
{
	if (S.bTower) return FGameData::Get().Tower(S.Best)->DisplayName;
	if (const FWeaponInfo* W = Weapons ? Weapons->Load.Weapon(S.Best) : nullptr) return W->DisplayName;
	if (const FEffectInfo* E = Weapons ? Weapons->Load.Effect(S.Best) : nullptr) return E->DisplayName;
	return S.Best == "Ram" ? TEXT("Ramming") : S.Best == "Trick" ? TEXT("Your trick") : S.Best.ToString();
}

void ARoundGame::FreeCar()
{
	bInGarage = false; RepairTime = 0.f;
	ChargedUntil = FlyUntil = 0; LaunchedBy = INDEX_NONE;
	if (WaterTank) WaterTank->SetGarageBusy(false);
	Trick.Drop(*this);
	FTow::PutBack(*this);
	if (!Buggy) return;
	Buggy->LetGo();
	Buggy->SetAir(1.f, false);
}

void ARoundGame::Lose(bool bCar)
{
	if (IsOver()) return;
	Phase = ERoundPhase::Lost;
	if (Chests && Chests->IsPicking()) Chests->Close();
	if (ASurprises* Odd = ASurprises::Of(this)) Odd->FinishHats();
	bWrecked = bCar;
	News.Ended = Surfers->Clock();
	Surfers->Celebrate();
	Queue.Reset();
	FreeCar();
	if (bCar && Buggy) { Buggy->SetWrecked(true); Effects->Splash(Buggy->GetActorLocation(), 2.f, EFxLook::Heat); }
	Noise2D(bCar ? "CarWrecked" : "TankBurst");
	Noise2D("Lose");
}

// ---------------------------------------------------------------- trying things out

void ARoundGame::AddExtraWave()
{
	const FGameData& D = FGameData::Get();
	const TArray<FWaveInfo> Usual(Waves.GetData(), UsualWaves);
	while (Waves.Num() <= WaveNow) Waves.Add(D.EndlessWave(Usual, Waves.Num() + 1 - UsualWaves, MapName()));
}

void ARoundGame::KeepGoing()
{
	if (Phase != ERoundPhase::Won) return;
	bEndless = true;
	FTankHats::StartEndless();
	AEndless::AddKinds(this, Kinds);
	AddExtraWave();
	Phase = ERoundPhase::Ready;
	News.Ended = -100;
	Nonstop.Wait(true);
	Noise2D("WaveClear");
}

float ARoundGame::MapTougher() const
{
	if (MapTougherTry > 0.f) return MapTougherTry;
	const FDataRow* Place = FGameData::Get().Table("maps").Find(MapName());
	const float Own = Place && Place->Columns->Contains("Tougher") ? Place->Num("Tougher") : 1.f;
	return Own > 0.f ? Own : 1.f;
}

void ARoundGame::HarderEnd(TArray<FWaveInfo>& List) const
{
	const FDifficultyInfo& D = DifficultyInfo();
	if (const float Map = MapTougher(); Map != 1.f) for (FWaveInfo& W : List) { W.HealthMultiplier *= Map; W.DamageMultiplier *= FMath::Sqrt(Map); }
	// The early rise. A wave with none of it isn't touched at all, so it comes out to the last digit as the table has it.
	// The numbers from before the balancing had neither rise.
	const float MoreHealth = GrowHealthTry > 0.f ? GrowHealthTry : D.GrowHealth, MoreDamage = GrowDamageTry > 0.f ? GrowDamageTry : D.GrowDamage;
	const int32 GrowFrom = GrowFromTry > 0 ? GrowFromTry : D.GrowFromWave, GrowFull = GrowFullTry > 0 ? GrowFullTry : D.GrowFullWave;
	if (GrowFrom > 0 && MoreHealth > 0.f && MoreDamage > 0.f && (MoreHealth != 1.f || MoreDamage != 1.f))
		for (FWaveInfo& W : List) if (const float Share = FDifficultyInfo::GrowShare(W.Number, GrowFrom, GrowFull); Share > 0.f)
		{
			W.HealthMultiplier *= 1.f + (MoreHealth - 1.f) * Share;
			W.DamageMultiplier *= 1.f + (MoreDamage - 1.f) * Share;
		}
	// The harder end.
	const float Times = LateHealthTry > 0.f ? LateHealthTry : D.LateHealth; const int32 From = LateFromTry > 0 ? LateFromTry : D.LateFromWave, Over = FMath::Max(LateOver, 1);
	if (From <= 0 || Times <= 0.f || Times == 1.f) return;
	for (FWaveInfo& W : List) if (const int32 Step = FMath::Min(W.Number - From + Over, Over); Step > 0) W.HealthMultiplier *= FMath::Pow(Times, float(Step) / Over);
}

void ARoundGame::NumbersChanged()
{
	const FGameData& D = FGameData::Get();
	TArray<FWaveInfo> Usual = D.Waves(WaveList(MapName(), PlayedMode == FFirstHour::Waves() ? PlayedMode : Mode), MapName());
	if (Usual.Num() != UsualWaves) return;
	HarderEnd(Usual);
	for (int32 i = 0; i < Waves.Num(); ++i) Waves[i] = i < UsualWaves ? Usual[i] : D.EndlessWave(Usual, i + 1 - UsualWaves, MapName());
	for (ATowerActor* T : Towers) if (T) T->TakeNumbers();
	FSpecialEnemies::TakeNumbers();
	if (Weapons) { Weapons->Load.TakeNumbers(); Weapons->Refresh(); }
}

void ARoundGame::SkipTo(int32 WaveNumber)
{
	if (IsOver()) Restart();
	RoundClock::SendHome(*Surfers); Queue.Reset(); Waters.Reset(); // the weapons keep their times, so the clock does too
	WaveNow = FMath::Clamp(WaveNumber - 1, 0, UsualWaves - 1);
	MainRoads.Reset();
	WaveSize = 0; RushAt = 0;
	Phase = ERoundPhase::Ready;
	Nonstop.Wait(true);
}

void ARoundGame::LandSurfers(int32 Count)
{
	if (IsOver()) return;
	const int32 Road = Dice.RandRange(0, Roads.Roads.Num() - 1);
	for (int32 i = 0; i < Count; ++i) Surfers->Spawn("Surfer", Road, Dice.FRand() * 12.f, Dice.FRandRange(-500.f, 500.f), DifficultyInfo().EnemyHealth, DifficultyInfo().EnemyDamage);
}

void ARoundGame::DropSurfers(int32 Count, FName Enemy, bool bChest)
{
	if (!Buggy || IsOver()) return;
	const FVector C = Buggy->GetActorLocation();
	const FVector2f Me(C.X, C.Y);
	int32 Road = 0; float Along = 0, Best = 1e12f;
	for (int32 r = 0; r < Roads.Roads.Num(); ++r)
	{
		const float A = Roads.Roads[r].Closest(Me), D = FVector2f::Distance(Roads.Roads[r].At(A), Me);
		if (D < Best) { Best = D; Road = r; Along = A; }
	}
	// Whichever way the car looks, that's where they land, a little ahead.
	const FVector F = Buggy->GetActorForwardVector();
	const FVector2f W = Roads.Roads[Road].Forward(Along);
	const float Way = F.X * W.X + F.Y * W.Y >= 0.f ? 1.f : -1.f, Long = FMath::Max(Count * 0.28f, 6.f), Length = Roads.Roads[Road].Length();
	for (int32 i = 0; i < Count; ++i)
		Surfers->Spawn(Enemy, Road, FMath::Clamp(Along + Way * (24.f + Dice.FRand() * Long), 1.f, Length - 18.f), Dice.FRandRange(-450.f, 450.f), DifficultyInfo().EnemyHealth, DifficultyInfo().EnemyDamage).bChestCarrier = bChest && i == 0;
}

void ARoundGame::SetWeaponLevel(int32 Level) { Weapons->Load.Give(CarInfo.StartingWeapon, FMath::Clamp(Level, 1, FLoadout::MostWeaponLevel(CarInfo.StartingWeapon))); Weapons->Refresh(); }
int32 ARoundGame::WeaponLevel() const { return Weapons ? Weapons->Load.WeaponLevel(CarInfo.StartingWeapon) : 1; }
float ARoundGame::CarCharge() const { return (Surfers->Clock() < ChargedUntil ? ChargeRate : 0.f) + Trick.FireRate(); }
float ARoundGame::FlyBonus() const { return Surfers->Clock() < FlyUntil ? FlyDamage : 0.f; }
void ARoundGame::DrawLoot(FPropArt& Art, float Dt) { Chests->Draw(Art, Dt); if (AFinds* F = AFinds::Of(this)) F->Draw(Art, Dt); if (ASurprises* S = ASurprises::Of(this)) S->Draw(Art); Trick.Draw(*this, Art); FNewCars::Draw(*this, Art); }

ATowerActor* ARoundGame::FreeTower(FName Type, int32 TierA, int32 TierB)
{
	const FTowerInfo* I = FGameData::Get().Tower(Type);
	if (!Buggy || !I || Roads.Sites.IsEmpty() || IsOver()) return nullptr;
	int32 Best = INDEX_NONE;
	const auto Away = [this](int32 i) { return FVector::DistSquared2D(Roads.Sites[i].Where, Buggy->GetActorLocation()); };
	for (int32 i = 0; i < Roads.Sites.Num(); ++i) if (Fits(i, Type) && !IsCrowded(i, Type) && (Best == INDEX_NONE || Away(i) < Away(Best))) Best = i;
	if (Best == INDEX_NONE) return nullptr;
	if (ATowerActor* Old = TowerAt(Best))
	{
		RemoveTower(*Old);
	}
	Xp += I->BuildXp;
	ATowerActor* T = Build(Best, Type);
	if (!T) { Xp -= I->BuildXp; return nullptr; }
	// The shorter path first, or the longer one would close it.
	const int32 First = TierA <= TierB ? 0 : 1, Want[2] = { TierA, TierB };
	for (const int32 Path : { First, 1 - First }) while (T->Tier[Path] < Want[Path] && T->CanUpgrade(Path)) T->Upgrade(Path);
	// A free placement never earns XP at resale, including its initial tiers.
	if (AEndless* Ledger = AEndless::Of(this)) Ledger->AddWorth(*T, -Ledger->PaidFor(*T));
	LinkTowers();
	return T;
}

// ---------------------------------------------------------------- damage

void ARoundGame::SurferHurt(FSurfer& S, float Real, const FDamageFrom& From)
{
	const bool bThrown = !From.Item.IsNone();
	(bThrown ? News.ItemDamage : From.IsCar() ? News.CarDamage : News.TowerDamage) += Real;
	News.ItemHits += bThrown;
	if (const ATowerActor* T = From.IsCar() ? nullptr : Tower(From.Tower)) News.DoneBy.FindOrAdd(T->Info->Name) += Real; else if (From.IsCar()) News.DoneBy.FindOrAdd(From.Weapon) += Real;
	if (From.IsCar()) Weapons->CountDamage(From.Weapon, Real);
	else if (!bThrown)
	{
		const ATowerActor* By = Tower(From.Tower);
		static TMap<FName, FString> TowerNameCache;
		static const FName N_Other("Other");
		const FName KeyName = By ? By->Info->Name : N_Other;
		FString& KeyStr = TowerNameCache.FindOrAdd(KeyName);
		if (KeyStr.IsEmpty()) KeyStr = KeyName.ToString();
		News.TowerBy.FindOrAdd(KeyStr) += Real;
		if (From.Tower != INDEX_NONE) News.DamageByTowerIndex.FindOrAdd(From.Tower) += Real;
	}
	static const TMap<FName, FName> Ouch = { { "SmallSurfer", "SmallHit" }, { "TowerBreaker", "BreakerHit" }, { "CarHunter", "GooseHit" }, { "KiteSurfer", "KiteHit" }, { "CrowdCarrier", "CarrierHit" } };
	const FName* Cry = Ouch.Find(S.Info->Name);
	if (Real > S.MaxHealth * 0.05f && S.Health > 0.001f && !S.Info->bBoss)
	{
		const bool bWings = S.Info->Name == "SurferNoodles" || Surfers->Newer.Dress.Outfits.FindRef(S.Id) == 1;
		if (!bWings || !Detail("tough_hit", S.Pos, .28f)) Noise(Cry ? *Cry : FName("WaterHit"), S.Pos);
	}
	const float Share = Real / FMath::Max(S.MaxHealth, 0.01f) * S.Info->TowerXp * XpShare(S);
	// When the car beats a rider, pass the unused tower XP to towers still defending the roads this wave.
	if (S.bRodeToCar && From.IsCar()) RiderCredit += Share * FNonstop::Num("SurfTowerShare");
	if (ATowerActor* T = Tower(From.Tower))
	{
		const float Credit = FMath::Min(RiderCredit, Share);
		RiderCredit -= Credit;
		T->Feed(Share + Credit);
	}
	FMax::Paid(*this, From, Share, Real, &S);
	if (S.HeldBy != INDEX_NONE && S.HeldBy != From.Tower && Surfers->Clock() < S.HeldUntil)
		if (ATowerActor* Helper = Tower(S.HeldBy)) Helper->Feed(Share * Rule("TowerAssistShare"));
}

FVector FXpDrop::BirdLanding(const FWalkGrid& Grid, const FVector& Down, float Reach)
{
	if (!bBirdLanding || !Grid.IsLoaded()) return Down;
	const FVector2f Here(Down.X, Down.Y);
	FVector2f Land = Here;
	// The same grid and water stage that lead from a chest back to the tank.
	if (Grid.Left(Here) < 0.f && !Grid.Nearest(Here, 1e7f, Land)) return Down;
	const float Surface = FMath::Max(Grid.HeightAt(Land), Grid.Water());
	if (FVector2f::Distance(Here, Land) < Reach && FMath::Abs(Down.Z - Surface) < PickupHeight) return Down;
	return FVector(Land.X, Land.Y, Surface);
}

void ARoundGame::SurferBeaten(FSurfer& S, const FDamageFrom& From)
{
	Surfers->Special.Beaten(S, From);
	if (bStage) { ShowBeaten(S, 0); return; }
	if (S.Info->bBoss) if (ASurprises* Odd = ASurprises::Of(this)) Odd->BossBeaten(S.Info->Name);
	// EndBossEndsRound in the maps table: the last wave is won when its final boss falls. The dam does that in its own ending.
	if (bBossEndsRound && !bEndless && WaveNow >= Waves.Num() && S.Info->bBoss && !ADamFinale::Get(GetWorld()))
		if (const FDataRow* Place = FGameData::Get().Table("maps").Find(MapName()); Place && Place->Flag("EndBossEndsRound") && S.Info->Name == Place->Name("EndBoss")) bCrowned = true;
	if (S.Info->bBoss && !Surfers->Boss()) ReleaseEscort();
	++News.Kills; ++News.WaveKills;
	const float KillXp = S.Info->KillXp * XpShare(S) * FNewCars::Worth(*this, From);
	XpBank += KillXp;
	News.XpEarned += KillXp;
	FNewCars::Beaten(*this, S, From);
	const int32 Whole = FMath::FloorToInt(XpBank);
	Xp += Whole; XpBank -= Whole;
	// Whoever always drops a star can't drop more than one, so in waves with extra XP that star is worth more.
	const float Chance = S.Info->DropChance * XpShare(S);
	if (Dice.FRand() < Chance)
	{
		// A boss or airborne surfer can be beaten high above the ground (hops, launches, tornadoes, Moon WHY), where no car reaches a star. Never higher than the surfer, so nothing lands on a bridge above them.
		const bool bAirborne = S.Info->bFlies || S.Info->bBoss || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Ride;
		const float StarFloor = bAirborne ? Weapons->Floor(S.Flat(), S.Pos.Z) : (float)S.Pos.Z;
		const FVector Down(S.Pos.X, S.Pos.Y, S.Info->bFlies ? StarFloor : FMath::Min((float)S.Pos.Z, StarFloor));
		// The usual star follows the car that beat its rider, even if it has already driven past.
		const bool bFollow = S.bRodeToCar && From.IsCar() && Buggy && FVector::DistSquared2D(Buggy->GetActorLocation(), Down) < FMath::Square(FNonstop::Num("SurfStars") * 100.f);
		// The gulls fetch a star at the victim's position themselves. Keep that handoff
		// and the rider's automatic pickup intact. Only a stranded loose star may move.
		const bool bBird = From.IsCar() && (From.Weapon == "SeagullSwarm" || From.Weapon == "CrabBombers");
		const float StarReach = (CarInfo.PickupRadius + Weapons->Power().PickupRadius) * 100.f;
		const FVector Star = bBird && !bFollow && FVector::DistSquared(Down, S.Pos) > 1. ? FXpDrop::BirdLanding(Surfers->Grid, Down, StarReach)
			: !bBird && !bFollow ? Chests->StarLanding(Down, StarReach) : Down;
		Drops.Add({ Star, S.Info->DropXp * StarXp() * FMath::Max(Chance, 1.f), 0.f, bFollow ? 0.f : -1.f, Star });
	}
	// A mark guarantees a drop, whoever landed the last hit. A leader or boss never pays twice.
	const float Share = ALootField::bCarriers ? XpShare(S) * ALootField::LooseFraction() : XpShare(S);
	const int32 Usual = S.Info->bBoss ? FMath::RoundToInt(Rule("BossChests")) : Surfers->Newer.Chests(S, Dice.FRand(), Share);
	const int32 Boxes = S.bChestCarrier ? FMath::Max(1, Usual) : Usual;
	Chests->EnemyDrops += Boxes;
	if (S.bChestCarrier) Chests->MarkedDrops += Boxes;
	for (int32 i = 0; i < Boxes; ++i) { const FVector2f P = S.Flat() + FVector2f(i * 350.f, 0); Chests->Drop(FVector(P.X, P.Y, Weapons->Floor(P, S.Pos.Z, true)), false, S.bChestCarrier ? ALootField::CarrierSeconds() : 0.f); }
	Weapons->SurferBeaten(S, From);
	WentDown(S, From);
	if (From.IsCar() && From.Weapon == "Ram") ++News.Rammed;
	if (From.IsCar() && S.Info->Name == "CarHunter") ++News.KnightsBeaten; // rammed or shot, off the goose is off the goose
	ShowBeaten(S, Boxes);
}

void ARoundGame::ShowBeaten(FSurfer& S, int32 Boxes)
{
	Effects->Splash(S.Pos + FVector(0, 0, 60), 0.45f, EFxLook::Water, S.Vel);
	static const TMap<FName, FName> Ends = { { "SmallSurfer", "SmallDown" }, { "TowerBreaker", "BreakerDown" }, { "CarHunter", "GooseDown" }, { "KiteSurfer", "KiteDown" }, { "CrowdCarrier", "CarrierBurst" }, { "SurfVan", "VanDown" }, { "BoardGiant", "TinyDown" }, { "KiteCaptain", "CaptainDown" }, { "SharkRider", "SharkDown" }, { "SurferKing", "KingDown" },
		{ "LordThermidor", "ThermidorBeaten" }, { "BigBrenda", "BrendaBeaten" }, { "ExcessBaggage", "BaggageBeaten" }, { "CuckooKlaus", "KlausBeaten" }, { "PlanetGouda", "GoudaBeaten" }, { "RiggedRita", "RitaBeaten" }, { "RedLightFred", "FredBeaten" }, { "Lefty", "LeftyBeaten" } };
	const FName* End = Ends.Find(S.Info->Name);
	const bool bToldLater = S.Info->Name == "SurferKing" && USoundBoard::bOwnEnd; // the dam's long ending has the king's own sound
	if (S.Info->Name == "SurferLeader")
	{
		const bool bHeard = Detail("leader_beaten", S.Pos, 1.f);
		if (Boxes > 0) Detail("leader_chest", S.Pos, 1.5f);
		if (bHeard) return;
	}
	if (S.Info->Name == "Builder" && Detail("builder_down", S.Pos, 1.f)) return;
	if (S.Info->Name == "Twins" && USoundBoard::bDetails && Sounds && Sounds->IsThere("twins_hug")) return;
	Noise(End && !bToldLater ? *End : FName("Wipeout"), S.Pos);
}

void ARoundGame::Splash(const FVector& At, float Size) { Effects->Splash(At, Size); }

void ARoundGame::FillTank(float By)
{
	if (IsOver() || By <= 0.f) return;
	const int32 Was = TankLook();
	TankHealth = FMath::Min(TankHealth + By, TankMax);
	if (TankLook() == Was) return;
	News.TankLookChanged = Surfers->Clock();
	if (WaterTank) WaterTank->SetLook(TankLook());
}

float ARoundGame::TankLasts() { return TankLastsFor >= 0.f ? TankLastsFor : FGameData::Get().Rule("TankLastsAtLeast"); }

void ARoundGame::HurtTank(float Damage, const FVector& From, const FString& By, bool bCrowd)
{
	if (IsOver()) return;
	if (bCrowd) Damage *= Try(TankHitsTry, "CrowdTankHits");
	if (const float Lasts = bCrowd ? TankLasts() : 0.f; Lasts > 0.f)
	{
		// What they didn't take is kept for two seconds, so the first hits after a quiet while count whole.
		const double Now = Surfers->Clock();
		const float Most = TankMax / Lasts;
		TankSpare = FMath::Min(TankSpare + float(FMath::Max(Now - TankSpareAt, 0.)) * Most, Most * 2.f);
		TankSpareAt = Now;
		Damage = FMath::Min(Damage, TankSpare);
		TankSpare -= Damage;
	}
	// Nobody holds a boss back, so in the last wave one that reaches the tank would empty it by himself in a minute or two.
	if (!bEndless && WaveNow == Waves.Num() && FGameData::Get().Enemy(FName(*By)).bBoss) Damage *= LastBossTry >= 0.f ? LastBossTry : Rule("LastBossTankHits");
	const int32 Was = TankLook();
	if (!bEndlessHealth) TankHealth = FMath::Max(TankHealth - Damage, 0.f);
	News.TankLost += Damage;
	News.TankBy.FindOrAdd(By) += Damage;
	News.TankHit = Surfers->Clock();
	News.TankHitFrom = From;
	Effects->Splash(From + (WaterTank ? (WaterTank->GetActorLocation() - From).GetSafeNormal2D() * 90. : FVector::ZeroVector) + FVector(0, 0, 90), 0.3f);
	Noise("TankHit", From);
	if (TankLook() != Was)
	{
		News.TankLookChanged = Surfers->Clock();
		if (WaterTank) WaterTank->SetLook(TankLook());
		Noise2D(TankLook() >= 2 ? "TankCritical" : "TankCrack");
	}
	if (TankHealth <= 0.f) Lose(false);
}

void ARoundGame::SwingAtTower(int32 Index, float Damage)
{
	if (const ATowerActor* T = Tower(Index)) HurtTower(Index, FMath::Min(Damage, T->MaxHealth * Rule("TowerHitMost")));
}

void ARoundGame::HurtTower(int32 Index, float Damage)
{
	if (ATowerActor* T = Tower(Index)) { if (!bEndlessHealth) T->HurtTower(Damage); News.TowerHit = Surfers->Clock(); News.TowerHitIndex = Index; Noise("TowerHit", T->GetActorLocation()); if (T->Health < T->MaxHealth * 0.6f && !T->IsKnockedOut()) Noise2D("TowerAlarm"); }
}

void ARoundGame::HurtCar(float Damage, const FString& By, const FSurfer* Who)
{
	if (IsOver() || Damage <= 0.f || Surfers->Clock() < FCarSafe::Until) return; // thrown by the Fire tornado
	if (Who) Weapons->Extras().HitTheCar(*Who);
	Damage *= FMath::Max(1.f + Weapons->Power().DamageTaken, 0.2f);
	if (bShield) // Even the smallest positive hit counts, including the first wave on Easy.
	{
		// A knight in pool floats doesn't feel the first one.
		bShield = false;
		News.Shielded = Surfers->Clock();
		if (Buggy) { Effects->Ring(Buggy->GetActorLocation(), 420.f, FLinearColor(1.f, .5f, .7f), .35f); Noise("TinyBlock", Buggy->GetActorLocation(), 1.2f); }
		return;
	}
	// Everybody around the car together can only take so much of it in a second, so there is always time to drive out. What they didn't take is kept for one second.
	static const FString RammedToo(TEXT(" rammed"));
	const FName Kind(*(By.EndsWith(RammedToo) ? By.LeftChop(RammedToo.Len()) : By));
	// The maps' own two that hit the car, the plane and the combine, count too.
	if (const FEnemyInfo* Its = FGameData::Get().Enemies.Find(Kind); Its ? !Its->bBoss : By == TEXT("Flight 9") || By == TEXT("The combine"))
		if (const float Lasts = CarLasts(); Lasts > 0.f)
		{
			const double Now = Surfers->Clock();
			const float Most = MaxHealth / Lasts;
			CarSpare = Now < CarSpareAt ? Most : FMath::Min(CarSpare + float(Now - CarSpareAt) * Most, Most);
			CarSpareAt = Now;
			Damage = FMath::Min(Damage, CarSpare);
			CarSpare -= Damage;
		}
	if (!bEndlessHealth) Health = FMath::Max(Health - Damage, 0.f);
	News.CarLost += Damage;
	News.CarBy.FindOrAdd(By) += Damage;
	if (By != TEXT("Other") && !By.EndsWith(TEXT("rammed"))) Weapons->CarHurt();
	if (Damage > 1.f) { News.CarHit = Surfers->Clock(); News.CarHitBy = Kind; Noise2D("CarHit"); }
	if (Health <= 0.f)
	{
		if (!FWhistler::Rescue(*this)) Lose(true);
		else if (bInGarage || (Buggy && !Buggy->IsFree())) FreeCar(); // only out of a hold: a towed tower or a trick goes on
	}
}

float ARoundGame::GapToCar(const FVector& From) const
{
	if (!Buggy) return 1e9f;
	const FVector L = FRotator(0, Buggy->GetActorRotation().Yaw, 0).UnrotateVector(From - Buggy->GetActorLocation());
	const FVector2f Box = Buggy->Model().Box * Buggy->GetSize();
	return FVector2f(FMath::Max(FMath::Abs(L.X) - Box.X, 0.f), FMath::Max(FMath::Abs(L.Y) - Box.Y, 0.f)).Size();
}

void ARoundGame::SwingAtCar(FSurfer& S)
{
	if (!Buggy) return;
	const FVector D = Buggy->GetActorLocation() - S.Pos;
	const bool bAir = Buggy->GetState().GroundedWheels == 0 && Buggy->GetState().AirTime > 0.15f;
	if (bAir || GapToCar(S.Pos) > S.Info->AttackRange * 100.f + 60.f || FMath::Abs(D.Z) > 260.f) return;
	const bool bShrugs = FGameData::Get().Table("cars").Get(Buggy->Model().Name).Flag("CrowdCrusher") && Buggy->GetState().Velocity.Size2D() >= ACrowd::FastFrom * 100.f;
	static TMap<FName, FString> EnemyNameCache;
	FString& EnemyStr = EnemyNameCache.FindOrAdd(S.Info->Name);
	if (EnemyStr.IsEmpty()) EnemyStr = S.Info->Name.ToString();
	HurtCar(S.Info->CarDamage * Surfers->Force(S) * ACrowd::CarHitPower * (bShrugs ? ACrowd::CrusherHits : 1.f), EnemyStr, &S);
}

FVector2f ARoundGame::SourceOf(const FDamageFrom& From) const
{
	if (!From.Item.IsNone() && Thrower) return Thrower->LastAt(From.Item == "Goat" ? 1 : 0);
	const AActor* A = From.IsCar() ? (const AActor*)Buggy.Get() : (const AActor*)Tower(FPluggedIn::Through(From.Tower));
	return A ? FVector2f(A->GetActorLocation().X, A->GetActorLocation().Y) : FVector2f::ZeroVector;
}

void ARoundGame::TowerReady(ATowerActor& T) { ++News.FreeUpgrades; Effects->Confetti(T.GetActorLocation() + FVector(0, 0, 1500.f), 14); Noise("TowerFree", T.GetActorLocation()); }
void ARoundGame::TowerOut(ATowerActor& T) { LinkTowers(); ++News.KnockedOut; Effects->Foam(T.GetActorLocation() + FVector(0, 0, 500.f), 1.6f); if (!T.Character()) Noise("TowerOut", T.GetActorLocation()); /* the others have a last word of their own */ }

int32 ARoundGame::TowerBeside(int32 Road, float Along) const
{
	return Surfers ? Surfers->TowerBeside(Road, Along) : INDEX_NONE;
}

// ---------------------------------------------------------------- the car

void ARoundGame::DriveIntoSurfers(float Dt)
{
	const FBuggyState& B = Buggy->GetState();
	const FVector At = Buggy->GetActorLocation();
	const FVector2f C(At.X, At.Y);
	const float Speed = B.Velocity.Size2D() / 100.f;
	const FVector2f V(B.Velocity.X, B.Velocity.Y);
	const FTransform Inv = FTransform(FRotator(0, Buggy->GetActorRotation().Yaw, 0), At);
	const double Now = Surfers->Clock();
	const FVector2f Box = Buggy->Model().Box * Buggy->GetSize();
	const FDamageFrom Ram{ INDEX_NONE, "Ram" };
	int32 Bumps = 0, CrestHits = 0;
	const float Spray = B.bBoosting && ACrowd::bBreakingWaves ? 260.f : 0.f;
	for (int32 b = 0; b < Surfers->BossIndices().Num(); ++b)
	{
		const int32 Idx = Surfers->BossIndices()[b];
		if (Surfers->Surfers.IsValidIndex(Idx)) Surfers->BossMeetsCar(Surfers->Surfers[Idx]);
	}
	Surfers->Gather(C, FMath::Max(Box.Size() + 110.f, 340.f * Buggy->GetSize()) + Spray, DriveScratch);
	for (FSurfer* S : DriveScratch)
	{
		if (S->Info->bBoss || Surfers->Newer.InRing(*S)) continue;
		const FVector L = Inv.InverseTransformPosition(S->Pos);
		const bool bBreaking = Now < S->SoftUntil;
		const float Wash = bBreaking && L.X > 0 && Speed > CarInfo.RamMinSpeed ? Spray : 0.f;
		if (S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Ride || S->Mood == ESurferMood::Held || Now < S->FlatUntil || FMath::Abs(L.X) > Box.X + 40.f || FMath::Abs(L.Y) > Box.Y + 40.f + Wash || L.Z < -230.f || L.Z > (S->Info->bFlies ? 230.f : 120.f)) continue;
		if (Trick.Meets(*this, *S)) continue;
		if (Speed > CarInfo.RamMinSpeed * 0.8f && Now >= S->RammedUntil)
		{
			S->RammedUntil = Now + 0.8;
			if (Weapons->Crush(*S)) continue; // giant mode: like driving over bubble wrap
			if (Surfers->Special.Rammed(*S, V)) { ++Bumps; continue; } // a tire only rolls away
			const FVector2f Out = (S->Flat() - C).GetSafeNormal();
			S->Vel = FVector(V.X, V.Y, 0) * 0.8;
			const float Slow = 1.f - S->Info->RamSpeedLoss * CarInfo.RamSlowdown * S->Part; // driving through a flood costs what driving through a crowd did
			if (bBreaking)
			{
				// Split around the bonnet. Give every row a clear way out, even at full boost.
				const FVector2f Aim = V.GetSafeNormal(), Side(-Aim.Y, Aim.X);
				const float Across = FVector2f::DotProduct(Side, Out) < 0.f ? -1.f : 1.f;
				const FVector2f Throw = V * .55f + Side * (Across * (B.bBoosting ? 1180.f : 820.f));
				S->Kick = FVector(Throw.X, Throw.Y, 710.f + 250.f * S->Look);
			}
			const bool bFlat = bBreaking || S->bRodeToCar || (ACrowd::bFlattenSmall && Speed >= ACrowd::FastFrom && S->Info->Name == "SmallSurfer");
			Surfers->Hurt(*S, FMath::Max(CarInfo.RamDamage * Speed / Buggy->Tuning().TopSpeed, bFlat ? S->Health * 1.01f : 0.f), Ram);
			if (bBreaking) CrestHits += int32(S->bDead);
			else
			{
				Buggy->Bump(Slow, CarInfo.RamMinSpeed);
				static TMap<FName, FString> RamNameCache;
				FString& RamStr = RamNameCache.FindOrAdd(S->Info->Name);
				if (RamStr.IsEmpty()) RamStr = S->Info->Name.ToString() + TEXT(" rammed");
				HurtCar(S->Info->RamHurtsCar * CarInfo.RamDamageTaken * S->Part * (S->bRodeToCar ? FNonstop::Num("SurfHitShare") : 1.f), RamStr);
			}
			if (!S->bDead) { Surfers->Anger(*S); Surfers->KnockDown(*S, RamThrow(V, Out)); }
			{ const FWeaponShow::FScope Fall(NAME_None, FWeaponShow::Falls); Effects->Foam(S->Pos + FVector(0, 0, 80), 0.6f); }
			++Bumps;
		}
		else
		{
			// Crawling through a crowd shoves people aside instead of driving over them.
			const float Px = Box.X + 40.f - FMath::Abs(L.X), Py = Box.Y + 40.f - FMath::Abs(L.Y);
			FVector Move = Px < Py ? FVector(FMath::Sign(L.X) * Px, 0, 0) : FVector(0, FMath::Sign(L.Y) * Py, 0);
			Move = Inv.TransformVector(Move) * FMath::Min(Dt * 14.f, 1.f);
			S->Pos.X += Move.X; S->Pos.Y += Move.Y;
		}
	}
	if (Bumps) Noise("Ram", At, FMath::Min(0.6f + Bumps * 0.15f, 1.2f));
	if (CrestHits && Now >= Surfers->NextCrestImpact)
	{
		Surfers->NextCrestImpact = Now + .4;
		Buggy->Shake(B.bBoosting ? .48f : .32f);
		Noise("PersonalWave", At, .8f);
	}
}

void ARoundGame::Garage(float Dt)
{
	const FVector2f T = Roads.Tank;
	const FVector At = Buggy->GetActorLocation();
	// The tank stands at another height on every map: 17 m on the coast, 8 m in Redwater, 26 m on the dam. Whoever is on its roof isn't in the garage.
	const double Floor = WaterTank ? WaterTank->GetActorLocation().Z : At.Z;
	const bool bInside = FMath::Abs(At.X - T.X) < 330.f && FMath::Abs(At.Y - T.Y) < 620.f && At.Z > Floor - 200.f && At.Z < Floor + 400.f;
	const double Now = Surfers->Clock();
	const bool bNeeds = Health < MaxHealth - 0.5f && Now >= RepairReady;
	if (bInside && bNeeds && !bInGarage && Buggy->IsFree())
	{
		bInGarage = true; RepairTime = 0.f;
		Buggy->HoldAt(FVector(T.X, T.Y, At.Z));
		if (WaterTank) WaterTank->SetGarageBusy(true);
		Noise("RepairStart", At);
	}
	if (!bInGarage) return;
	RepairTime += Dt;
	const float Whole = RepairSeconds();
	Health = FMath::Min(Health + MaxHealth * Dt / FMath::Max(Whole, 0.1f), MaxHealth);
	if (FMath::FRand() < Dt * 14.f) Effects->Foam(At + FMath::VRand() * 120., 0.4f);
	if (RepairTime < Whole) return;
	bInGarage = false; RepairTime = 0.f;
	Health = MaxHealth;
	RepairReady = Now + Rule("RepairCooldown");
	++News.Repairs;
	Buggy->LetGo();
	if (WaterTank) WaterTank->SetGarageBusy(false);
	Noise("RepairDone", At);
}

float ARoundGame::RepairWait() const { return FMath::Max((float)(RepairReady - Surfers->Clock()), 0.f); }

void ARoundGame::ParkAtTowers(float Dt)
{
	const float Speed = Buggy->GetState().Velocity.Size() / 100.f;
	for (ATowerActor* T : Towers)
	{
		if (!T->IsBroken()) continue;
		const bool bNear = FVector::Dist2D(T->GetActorLocation(), Buggy->GetActorLocation()) < 950.f && Speed < 6.f;
		if (bNear && T->ParkTime <= 0.f) Noise("TowerPark", T->GetActorLocation());
		T->ParkTime = bNear ? T->ParkTime + Dt : FMath::Max(T->ParkTime - Dt, 0.f);
		if (T->ParkTime >= Rule("DriveRepairSeconds")) { T->Repair(); LinkTowers(); Effects->Confetti(T->GetActorLocation() + FVector(0, 0, 900.f), 24); Noise("TowerRepair", T->GetActorLocation()); }
	}
}

void ARoundGame::CarLanded(const FBuggyLanding& L, float Earned)
{
	if (IsOver()) { LaunchedBy = INDEX_NONE; return; }
	Earned += FNewCars::Landed(*this, L, Earned);
	Weapons->CarLanded(L.AirTime);
	Trick.Landed(*this, L);
	++News.Landings; News.LastAir = L.AirTime;
	if (LaunchedBy != INDEX_NONE)
	{
		if (L.AirTime > 0.8f)
		{
			// Out of the wind tunnel comes a landing nobody forgets.
			if (const ATowerActor* T = Tower(LaunchedBy))
			{
				const FVector At = Buggy->GetActorLocation();
				const float R = T->Stat("LaunchBlastRadius", 10.f) * 100.f;
				for (FSurfer* S : Surfers->Gather(FVector2f(At.X, At.Y), R)) Surfers->Hurt(*S, T->Stat("LaunchBlastDamage"), { LaunchedBy, NAME_None });
				Effects->Ring(At, R, FLinearColor(0.9f, 0.98f, 1.f), 0.45f); Effects->Splash(At, 1.8f); Effects->Foam(At, 1.4f);
				Noise("CannonSplash", At, 1.4f);
			}
		}
		LaunchedBy = INDEX_NONE;
	}
	const int32 Flips = FMath::FloorToInt(FMath::Abs(L.Flips) + 0.3f);
	FString Verdict;
	for (ATowerActor* T : Towers) if (T->Character() && !T->IsKnockedOut()) Verdict += T->Character()->CarLanded(L, Flips);
	if (!L.bClean || (Flips == 0 && !L.BigAir())) return;
	Weapons->Extras().TrickDone(Flips);
	static const TCHAR* Times[] = { TEXT(""), TEXT(""), TEXT("Double "), TEXT("Triple "), TEXT("Quad ") };
	FString Name = Flips ? FString(Times[FMath::Min(Flips, 4)]) + (L.Flips > 0 ? TEXT("front flip") : TEXT("backflip")) : FString(TEXT("Big air"));
	Name[0] = FChar::ToUpper(Name[0]);
	// A jump right after a crop circle doesn't wipe the critics' verdict off the screen.
	if (!News.IsLongTrickOn(Surfers->Clock()))
	{
		News.Trick = Surfers->Clock();
		News.TrickText = Name;
		News.TrickWorth = FString::Printf(TEXT("+%d%% boost"), FMath::RoundToInt(FMath::Min(Earned, 1.f) * 100.f)) + Verdict;
	}
	News.TricksLanded += Flips; // A clean double counts twice. Landings still counts jumps.
	if (Earned > News.BestTrickWorth) { News.BestTrickWorth = Earned; News.BestTrick = Name; }
	Noise2D("Trick");
}

void ARoundGame::RemoveTower(ATowerActor& T)
{
	const int32 Gone = T.Index;
	check(Tower(Gone) == &T);
	if (Xp < 0 && T.Info && T.Info->Name == "Bank") bUsedCredit = true; // whatever it was spent on
	Effects->ForgetTower(T);
	Towers.RemoveAt(Gone);
	T.Destroy();
	News.DamageByTowerIndex.Remove(Gone);
	for (int32 I = Gone; I < Towers.Num(); ++I)
	{
		Towers[I]->Index = I;
		if (const float* Damage = News.DamageByTowerIndex.Find(I + 1))
		{
			const float Value = *Damage;
			News.DamageByTowerIndex.Remove(I + 1);
			News.DamageByTowerIndex.Add(I, Value);
		}
	}
	Tornadoes.RemoveAll([Gone](const FTornado& V) { return V.Tower == Gone; });
	Waters.RemoveAll([Gone](const FRollingWave& V) { return V.Tower == Gone; });
	for (auto& V : Tornadoes) if (V.Tower > Gone) --V.Tower;
	for (auto& V : Waters) if (V.Tower > Gone) --V.Tower;
	if (LaunchedBy == Gone) LaunchedBy = INDEX_NONE;
	else if (LaunchedBy > Gone) --LaunchedBy;
	Surfers->ForgetTower(Gone);
	if (Weapons) Weapons->ForgetTower(Gone);
}

void ARoundGame::LinkTowers()
{
	for (ATowerActor* T : Towers)
	{
		T->Reach = T->Rate = 1.f;
		for (const ATowerActor* H : Towers)
		{
			const float Within = H->Stat("AllyRadius") * 100.f;
			if (H == T || H->IsKnockedOut() || Within <= 0.f || FVector::Dist2D(H->GetActorLocation(), T->GetActorLocation()) > Within) continue;
			T->Reach = FMath::Max(T->Reach, 1.f + H->Stat("AllyRange"));
			T->Rate = FMath::Max(T->Rate, 1.f + H->Stat("AllyFireRate"));
		}
	}
	TowerSquares::Link(*this);
	FMax::Link(*this);
	FNewCars::Link(*this);
	if (Surfers) Surfers->MarkTowersDirty();
}

void ARoundGame::TowersHelpCar(float Dt)
{
	const FVector At = Buggy->GetActorLocation();
	const double Now = Surfers->Clock();
	float Jump = 0.f, Gravity = 1.f, Guide = 0.f;
	bool bSprings = false;
	for (ATowerActor* T : Towers)
	{
		if (T->IsKnockedOut()) continue;
		if (FTowerAct* Act = T->Character()) { Act->MeetCar(Dt, *Buggy); Gravity *= Act->CarGravity(); Guide += Act->Guide; }
		const float Away = FVector::Dist2D(T->GetActorLocation(), At) / 100.f;
		if (Away < T->Stat("HelpRadius"))
		{
			Jump = FMath::Max(Jump, T->Stat("JumpBonus"));
			bSprings |= T->Info->Name == "GiantFan" && T->Tier[1] >= 2;
			if (T->Stat("BoostFill") > 0.f && Buggy->GetState().Boost < 0.95f && T->Every("boost", T->Stat("BoostEvery"))) { Buggy->AddBoost(T->Stat("BoostFill")); Noise("FanBoost", At); Effects->Ring(At, 420.f, FLinearColor(0.3f, 0.95f, 0.85f), 0.4f); }
			if (T->Stat("FlySeconds") > 0.f && Now >= FlyReady && Phase == ERoundPhase::Fighting)
			{
				FlyReady = Now + T->Stat("FlyEvery"); FlyUntil = Now + T->Stat("FlySeconds"); FlyDamage = T->Stat("FlyDamage", 1.f);
				Noise2D("FanCircus");
			}
		}
		if (T->Stat("LaunchSpeed") > 0.f && Away < 4.2f && Buggy->IsFree() && Buggy->GetState().GroundedWheels > 1 && Buggy->GetState().Velocity.Size2D() > 500.f && T->Every("launch", T->Stat("LaunchEvery")))
		{
			// Driving through the tunnel shoots the car out the way it was going.
			const FVector Way = Buggy->GetState().Velocity.GetSafeNormal2D();
			const float V = T->Stat("LaunchSpeed") * 100.f;
			Buggy->LaunchFrom(Way * V * 0.68f + FVector(0, 0, V * 0.44f), At);
			LaunchedBy = T->Index;
			Noise("FanLaunch", At);
		}
		if (T->Stat("CarChargeSeconds") > 0.f && Away < 25.f && T->Every("charge", T->Stat("CarChargeEvery")))
		{
			ChargedUntil = Now + T->Stat("CarChargeSeconds"); ChargeRate = T->Stat("CarChargeFireRate");
			T->Zap(T->GetActorLocation() + FVector(0, 0, 1000.f), At + FVector(0, 0, 90.f), 70.f, FLinearColor(1.f, 0.8f, 0.25f), 0.5f);
			Noise("BoltCharge", At);
		}
	}
	const FBuggyState& Wheels = Buggy->GetState();
	if (bFanGrounded && bSprings && Jump > 0.f && !Wheels.GroundedWheels && Wheels.Velocity.Z > 150. && Now >= FlyUntil)
		Detail2D("fan_jump", 1.f);
	bFanGrounded = Wheels.GroundedWheels > 0;
	const bool bFlying = Now < FlyUntil;
	Buggy->SetAir(FMoonTime::Gravity(Now) * Gravity / (1.f + Jump), bFlying);
	Buggy->SetGuide(Guide);
	if (bFlying && FMath::FRand() < Dt * 40.f) Effects->Confetti(At - Buggy->GetActorForwardVector() * 180., 1);
	if (Now < ChargedUntil && FMath::FRand() < Dt * 16.f) Effects->Bolt(At + FMath::VRand() * 170., At + FMath::VRand() * 170., 14.f, FLinearColor(1.f, 0.85f, 0.35f), FMath::Rand());
}

void ARoundGame::MoveTornadoes(float Dt)
{
	const double Now = Surfers->Clock();
	const float LiftChance = 1.f - FMath::Exp(-3.f * Dt);
	for (FTornado& T : Tornadoes)
	{
		if (T.bChases)
		{
			const FSurfer* To = nullptr; float Best = FMath::Square(3000.f);
			Surfers->Near(T.At, 3000.f, [&](FSurfer& S) { const float D = FVector2f::DistSquared(S.Flat(), T.At); if (D > FMath::Square(300.f) && D < Best) { Best = D; To = &S; } });
			if (To) T.At += (To->Flat() - T.At).GetSafeNormal() * 600.f * Dt;
		}
		else if (T.bAir) T.At += (T.At - Roads.Tank).GetSafeNormal() * 400.f * Dt; // kites come straight for the tank, so it goes to meet them there
		else { T.Along = FMath::Max(T.Along - 4.f * Dt, 0.f); T.At = Roads.Roads[T.Road].At(T.Along); }
		const FDamageFrom From{ T.Tower, NAME_None, NAME_None, Dt };
		for (FSurfer* S : Surfers->Gather(T.At, T.Radius))
		{
			if (!S->bDead && S->Mood != ESurferMood::Fly && S->Info->PushTaken >= 0.8f && Dice.FRand() < LiftChance)
			{
				// Round and round and out
				const FVector2f D = (S->Flat() - T.At).GetSafeNormal();
				Surfers->KnockDown(*S, FVector(-D.Y * 620.f + D.X * 160.f, D.X * 620.f + D.Y * 160.f, 760.f));
			}
			Surfers->Stop(*S, 0.5f, false, T.Tower);
			Surfers->Hurt(*S, T.Dps * Dt, From);
		}
	}
	Tornadoes.RemoveAll([Now](const FTornado& T) { return Now >= T.Until; });
}

// ---------------------------------------------------------------- water, ice and stars

void ARoundGame::MoveWaters(float Dt)
{
	const double Now = Surfers->Clock();
	for (FRollingWave& W : Waters)
	{
		const float Was = W.At;
		W.At = FMath::Max(W.At - W.Speed * Dt, W.To);
		W.Life += Dt;
		const FRoad& R = Roads.Roads[W.Road];
		const FDamageFrom Me{ W.Tower, NAME_None };
		Surfers->OnRoad(W.Road, W.At - 1.f, Was + 1.5f, [&](FSurfer& S)
		{
			if (Surfers->InAir(S) || W.Done.Contains(S.Id)) return;
			// Off chasing the car, gathering somewhere or in the air, they are out of the water's way. At the tank and at towers they aren't, wherever they stand around them.
			if (S.Mood == ESurferMood::Chase || S.Mood == ESurferMood::Gather || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Ride || S.Mood == ESurferMood::Held) return;
			if (S.Mood != ESurferMood::HitTank && S.Mood != ESurferMood::HitTower && FVector2f::Distance(S.Flat(), R.At(S.Along)) > 900.f) return;
			W.Done.Add(S.Id);
			S.WetUntil = FMath::Max(S.WetUntil, Now + W.Wet);
			if (W.Slide > 0.f) Surfers->Stop(S, W.Slide, false, W.Tower);
			if (W.bForce) S.PushRest = 0;
			Surfers->Push(S, W.Push, FVector2f::ZeroVector, W.Tower);
			Surfers->Hurt(S, W.Damage, Me);
		});
		const FVector2f P = R.At(W.At);
		if (FMath::FRand() < Dt * 20.f) Effects->Splash(FVector(P.X, P.Y, Surfers->RoadGround(W.Road, W.At) + 60.f) + FVector(R.Side[FMath::Clamp(FMath::RoundToInt(W.At), 0, R.Side.Num() - 1)].X, R.Side[FMath::Clamp(FMath::RoundToInt(W.At), 0, R.Side.Num() - 1)].Y, 0) * FMath::FRandRange(-450.f, 450.f), 0.6f);
	}
	Waters.RemoveAll([](const FRollingWave& W) { return W.At <= W.To; });
}

void ARoundGame::DrawWater()
{
	if (!FSpeedLab::bNoTowerFx)
	{
		const double Now = Surfers->Clock();
		for (const FTornado& T : Tornadoes)
		{
			const float Fade = FMath::Clamp(float(T.Until - Now) * 2.f, 0.f, 1.f);
			FWeaponStage::Funnel(*Effects, FVector(T.At.X, T.At.Y, Surfers->GroundHere(T.At)), T.Radius * (0.35f + 0.65f * Fade), 1500.f * Fade, float(FMath::Fmod(Now * 7.0, 10.0 * PI)));
		}
	}
	for (const FRollingWave& W : Waters)
	{
		const FRoad& R = Roads.Roads[W.Road];
		const FVector2f P = R.At(W.At), F = -R.Forward(W.At);
		const float Rise = FMath::Clamp(FMath::Min(W.Life * 5.f, (W.At - W.To) / 4.f), 0.f, 1.f);
		Effects->Wave({ FVector(P.X, P.Y, Surfers->RoadGround(W.Road, W.At)), FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)), W.Size * 1.15f, Rise });
	}
	// Draw once for both crowd renderers, at the same interpolated poses as the riders.
	const float Crest = FNonstop::Num("SurfWake");
	if (Crest > 0.f && !FSpeedLab::bNoSurferDraw)
		for (const FSurfer& S : Surfers->Surfers)
			if (S.bSurfsToCar && !S.bDead)
				Effects->Wave({ S.Pos - FVector(0, 0, 65), S.Yaw, Crest, 0.8f });
	for (const FJet& J : Jets)
	{
		const float A = J.Time / 0.3f, W = 90.f * (1.f - A);
		Effects->Beam(J.From, J.To, W, J.bHot ? FLinearColor(1.f, 0.6f, 0.3f) : FLinearColor(0.2f, 0.6f, 1.f), 0.7f);
		Effects->Beam(J.From, J.To, W * 0.5f, FLinearColor(0.92f, 0.99f, 1.f), 1.f);
	}
	for (const FSnowRow& S : Snow)
	{
		const float Pop = FMath::Min(S.Time * 5.f, 1.f) * FMath::Clamp((S.Seconds - S.Time) * 4.f, 0.f, 1.f);
		for (int32 i = -2; i <= 2; ++i)
		{
			FVector P = S.At + S.Side * (i * 210.f);
			P.Z = Surfers->Ground(FVector2f(P.X, P.Y), P.Z);
			Effects->Snowman(P, S.Yaw + 180.f, Pop * (1.f + 0.12f * (i % 2)));
		}
	}
	const double StarNow = Surfers->Clock();
	const float StarPhase = float(FMath::Fmod(StarNow * 3.0, 2.0 * PI)), StarYaw = float(FMath::Fmod(StarNow * 150.0, 360.0)), Lies = Rule("XpDropSeconds");
	for (const FXpDrop& D : Drops)
	{
		const float Left = Lies - D.Age;
		if (Left < 4.f && FMath::Fmod(Left, 0.5f) < 0.2f && D.Fly < 0.f) continue;
		Effects->Star(D.At + FVector(0, 0, 70.f + 14.f * FMath::Sin(StarPhase + D.FlyFrom.X)), StarYaw + D.FlyFrom.Y, D.Fly >= 0.f ? FMath::Max(1.6f * (1.f - D.Fly), 0.05f) : 1.6f, false);
	}
}

void ARoundGame::MoveDrops(float Dt)
{
	const FVector C = Buggy ? Buggy->GetActorLocation() : FVector::ZeroVector;
	const float Reach = (CarInfo.PickupRadius + Weapons->Power().PickupRadius) * 100.f, Life = Rule("XpDropSeconds");
	const double Water = ADriveMap::WaterAt(GetWorld());
	for (int32 i = Drops.Num() - 1; i >= 0; --i)
	{
		FXpDrop& D = Drops[i];
		D.Age += Dt;
		if (D.Fly < 0.f && D.Age > .5f) D.At.Z += FMapTrick::Carry(D.At, Surfers->Grid, Dt);
		if (D.Fly < 0.f && Water > D.At.Z) D.bAfloat = true;
		if (D.Fly < 0.f && D.bAfloat) D.At.Z = FMath::Max(Water, (double)Surfers->Ground(FVector2f(D.At.X, D.At.Y), D.At.Z));
		if (D.Fly < 0.f && Buggy && !IsOver() && FVector::Dist2D(D.At, C) < Reach && FMath::Abs(D.At.Z - C.Z) < FXpDrop::PickupHeight) { D.Fly = 0.f; D.FlyFrom = D.At; }
		if (D.Fly >= 0.f)
		{
			D.Fly += Dt * D.Pace;
			const float A = FMath::Min(D.Fly, 1.f);
			D.At = FMath::Lerp(D.FlyFrom, C, A * A) + FVector(0, 0, 160.f * FMath::Sin(A * PI));
			if (D.Fly >= 1.f)
			{
				TakeStars(D.Xp, 1);
				// Hundreds can arrive together, and nobody hears more than so many.
				if (const double T = Surfers->Clock(); T < PickupHeard || T > PickupHeard + .03) { PickupHeard = T; HearStar(); }
				Drops.RemoveAtSwap(i);
			}
		}
		else if (D.Age > Life) { ASurprises::StarFaded(this, D.At, D.Xp); Drops.RemoveAtSwap(i); }
		else if (D.Age > Life - FClam::Before && FClam::Takes(*this, D.At, D.Xp)) Drops.RemoveAtSwap(i);
	}
}

float ARoundGame::PullStars(const FVector& At, float Reach, int32& Count)
{
	float Worth = 0.f;
	const FVector C = Buggy ? Buggy->GetActorLocation() : At;
	for (FXpDrop& D : Drops)
	{
		if (D.Fly >= 0.f || FVector::DistSquared2D(D.At, At) > FMath::Square((double)Reach)) continue;
		D.Fly = 0.f; D.FlyFrom = D.At;
		D.Pace = 1.f / FMath::Lerp(.35f, 1.4f, FMath::Clamp(float(FVector::Dist2D(D.At, C)) / FMath::Max(Reach, 1.f), 0.f, 1.f));
		Worth += D.Xp; ++Count;
	}
	return Worth;
}

void ARoundGame::TakeStars(float Worth, int32 Count)
{
	XpBank += Worth;
	const int32 Whole = FMath::FloorToInt(XpBank);
	Xp += Whole; XpBank -= Whole;
	News.XpEarned += Worth;
	News.XpGained = Surfers->Clock();
	News.DropsTaken += Count;
}

float ARoundGame::TakeXp(const FVector& At, float Reach, float Room)
{
	float Got = 0.f;
	for (int32 i = Drops.Num() - 1; i >= 0 && Got < Room; --i)
	{
		// What already flies to the car belongs to the player.
		if (Drops[i].Fly >= 0.f || FVector::Dist2D(Drops[i].At, At) > Reach || FMath::Abs(Drops[i].At.Z - At.Z) > 400.f) continue;
		Got += Drops[i].Xp;
		Drops.RemoveAtSwap(i);
	}
	return Got;
}

void ARoundGame::Jet(const FVector& From, const FVector& To, bool bHot) { Jets.Add({ From, To, 0.f, bHot }); Effects->Splash(To, 0.7f, bHot ? EFxLook::Heat : EFxLook::Water); }
void ARoundGame::IceBurst(const FVector& At, float RadiusMetres) { Effects->Splash(At + FVector(0, 0, 80), 1.1f, EFxLook::Ice); Effects->Ring(At, RadiusMetres * 100.f, FLinearColor(0.5f, 0.88f, 1.f), 0.3f); Noise("IceBurst", At); }
float ARoundGame::IceAgeRest() const { return IceAgeApart >= 0.f ? IceAgeApart : Rule("IceAgeRestSeconds"); }
float ARoundGame::IceHoldRest() const { return IceHoldTry >= 0.f ? IceHoldTry : Rule("IceHoldRestSeconds"); }
bool ARoundGame::IceAgeCanCome() const { const double Now = Surfers->Clock(); return Now < LastIceAge || Now >= LastIceAge + IceAgeRest(); }
void ARoundGame::IceAge(const FVector& From) { LastIceAge = Surfers->Clock(); Effects->Ring(From, 26000.f, FLinearColor(0.7f, 0.93f, 1.f), 1.4f); Noise2D("IceAge"); }
void ARoundGame::BossSmashed(const FVector& At)
{
	for (int32 i = 0; i < 5; ++i) Effects->Splash(At + FVector(FMath::FRandRange(-260.f, 260.f), FMath::FRandRange(-260.f, 260.f), 120.f + 160.f * i), 2.6f, EFxLook::Ice);
	Effects->Ring(At, 2200.f, FLinearColor(0.7f, 0.95f, 1.f), 0.6f); Effects->Ring(At, 1200.f, FLinearColor(1, 1, 1), 0.4f);
	if (Buggy) { Buggy->Shake(1.f); Buggy->AddBoost(0.5f); }
	News.Trick = Surfers->Clock(); News.TrickText = TEXT("Smashed!"); News.TrickWorth = TEXT("Right through the ice. +50% boost");
	Noise("IceBurst", At, 1.6f, 0.7f); Noise("WhaleFlop", At, 1.2f);
}

void ARoundGame::FoamPuff(const FVector& At, float Power) { Effects->Foam(At, Power); }

void ARoundGame::PlaceSnowmen(int32 Road, float Along, float Seconds)
{
	const FRoad& R = Roads.Roads[Road];
	const FVector2f P = R.At(Along), F = R.Forward(Along);
	Snow.Add({ FVector(P.X, P.Y, Surfers->RoadGround(Road, Along)), FVector(-F.Y, F.X, 0), 0.f, Seconds, FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X)) });
	Noise("Snowmen", FVector(P.X, P.Y, 1000.f));
}

void ARoundGame::Noise(FName Sound, const FVector& At, float Volume, float Pitch)
{
	const FFrameCost::FScope Cost(FFrameCost::Sounds);
	if (Surfers && FTheDrop::Hushes(Sound, Surfers->Clock())) return;
	if (Sounds) Sounds->Play(Sound, &At, Volume, Pitch);
	// Loud things send the seagulls up. The number is how far they hear it, in metres.
	static const TMap<FName, float> Loud = { { "WhaleFlop", 70.f }, { "flop_lands", 70.f }, { "MeteorLand", 45.f }, { "MortarLand", 35.f }, { "DuckBoom", 26.f }, { "ChainBoom", 26.f }, { "TsunamiWave", 40.f }, { "SpeakerBeat", 30.f }, { "TornadoStart", 40.f }, { "PinballBounce", 20.f },
		{ "PersonalWave", 16.f }, { "PersonalWaveBig", 24.f }, { "CannonShot", 14.f }, { "CannonWave", 24.f }, { "FanGust", 26.f }, { "FanTornado", 40.f }, { "Lightning", 22.f }, { "TowerOut", 45.f }, { "CarrierBurst", 25.f }, { "VanRam", 35.f }, { "VanDown", 60.f }, { "TinyStep", 18.f }, { "TinySmash", 45.f }, { "TinyDown", 60.f },
		{ "CaptainFalls", 40.f }, { "CaptainDown", 60.f }, { "SharkRises", 45.f }, { "SharkRiderBite", 30.f }, { "SharkDown", 60.f }, { "KingWave", 60.f }, { "KingWaveBreaks", 40.f }, { "KingAttack", 45.f }, { "KingTantrum", 60.f }, { "KingDown", 80.f },
		{ "ThermidorBeaten", 60.f }, { "BrendaBeaten", 60.f }, { "BaggageBeaten", 60.f }, { "KlausBeaten", 60.f }, { "GoudaBeaten", 60.f } };
	if (const float* Reach = Loud.Find(Sound))
	{
		if (!bAmbientCached)
		{
			bAmbientCached = true;
			CachedBirds.Reset();
			CachedWildlife.Reset();
			for (TActorIterator<ABirds> B(GetWorld()); B; ++B) CachedBirds.Add(*B);
			for (TActorIterator<AWildlife> A(GetWorld()); A; ++A) CachedWildlife.Add(*A);
		}
		const float ReachCm = *Reach * 100.f;
		for (const TWeakObjectPtr<ABirds>& BirdPtr : CachedBirds) if (ABirds* Bird = BirdPtr.Get()) Bird->Scare(At, ReachCm);
		for (const TWeakObjectPtr<AWildlife>& WildPtr : CachedWildlife) if (AWildlife* Wild = WildPtr.Get()) Wild->Scare(At, ReachCm);
	}
}
USoundBoard* ARoundGame::GetSounds() const { return Sounds; }
void ARoundGame::Noise2D(FName Sound, float Volume) { const FFrameCost::FScope Cost(FFrameCost::Sounds); if (Sounds) Sounds->Play(Sound, nullptr, Volume); }

// ---------------------------------------------------------------- building

void ARoundGame::SetBuilding(bool bOn)
{
	if (bOn && IsOver()) return;
	const bool bWas = bBuilding || bMenu;
	if (bOn != bBuilding) Noise2D(bOn ? "BuildOpen" : "BuildClose");
	if (bOn && !bBuilding) ++BuildVisit;
	if (bBuilding && !bOn && Surfers) Nonstop.Resume(Surfers->Clock(), Phase == ERoundPhase::Ready);
	bBuilding = bOn;
	Hold(bWas);
}

void ARoundGame::SetPaused(bool bOn)
{
	const bool bWas = bBuilding || bMenu;
	if (bOn != bMenu && Mood < 2) Noise2D(bOn ? "BuildOpen" : "BuildClose");
	if (bMenu && !bOn && Surfers) Nonstop.Resume(Surfers->Clock(), false);
	bMenu = bOn;
	Hold(bWas);
}

void ARoundGame::Hold(bool bWas)
{
	const bool bStop = bBuilding || bMenu || bLooting;
	// Coming back into a fight, the world waits for 3, 2, 1, so you can see the crowd before it moves.
	Waiting = !bStop && bWas && bCountDown && Phase == ERoundPhase::Fighting && Surfers && Surfers->Alive() ? 1.8f : 0.f;
	UGameplayStatics::SetGamePaused(this, bStop || Waiting > 0.f);
	if (FPhoneHeat::bBetween120) FPhoneHeat::SyncBetween();
}

void ARoundGame::Freeze(bool bOn)
{
	if (bLooting && !bOn && Surfers) Nonstop.Resume(Surfers->Clock(), false);
	bLooting = bOn;
	const bool bStop = bBuilding || bMenu || bLooting;
	// Just a breath after a chest, not the whole 3, 2, 1: there are many of them.
	Waiting = !bStop && bCountDown && Phase == ERoundPhase::Fighting && Surfers->Alive() ? 0.55f : 0.f;
	UGameplayStatics::SetGamePaused(this, bStop || Waiting > 0.f);
	if (FPhoneHeat::bBetween120) FPhoneHeat::SyncBetween();
}

ATowerActor* ARoundGame::TowerAt(int32 SiteIndex) const
{
	for (ATowerActor* T : Towers) if (T->Site == &Roads.Sites[SiteIndex]) return T;
	return nullptr;
}

bool ARoundGame::IsCrowded(int32 SiteIndex, FName Type, const ATowerActor* Leaving) const
{
	const FTowerSite& S = Roads.Sites[SiteIndex];
	// Two squares are always fine. A free place whose tower was sold may have got a neighbour since.
	for (const ATowerActor* T : Towers) if (T->Site != &S && !(Leaving && T->Site == Leaving->Site) && (T->Site->bAdded || S.bAdded) && FVector::Dist2D(T->Site->Where, S.Where) < FBuildRules::Between(T->Info->Name, Type) * 100.f - 1.f) return true;
	return false;
}

bool ARoundGame::CanBuild(int32 SiteIndex, FName Type) const
{
	const FTowerInfo* I = FGameData::Get().Tower(Type);
	return I && Roads.Sites.IsValidIndex(SiteIndex) && !TowerAt(SiteIndex) && !IsCrowded(SiteIndex, Type) && FBuildRules::Count(*this) < FBuildRules::Most(*this) && FClam::Purse(*this) >= I->BuildXp && !IsOver() && Fits(SiteIndex, Type) && ADamFinale::IsDry(*this, SiteIndex);
}

int32 ARoundGame::FreePlace(const FBuildSpot& Spot)
{
	// Places whose tower was sold get used again first, or the list would run full.
	for (int32 i = Roads.OwnSites; i < Roads.Sites.Num(); ++i) if (!TowerAt(i)) { Roads.ReuseSite(i, Spot.Where, Spot.Yaw, Spot.Base); return i; }
	return Roads.AddSite(Spot.Where, Spot.Yaw, Spot.Base);
}

ATowerActor* ARoundGame::BuildAt(const FBuildSpot& Spot, FName Type)
{
	const FTowerInfo* I = FGameData::Get().Tower(Type);
	if (!I || FClam::Purse(*this) < I->BuildXp || IsOver() || !FBuildRules::bAnywhere || !FBuildRules::Knows(*this)) return nullptr;
	// Things may have moved since somebody pointed there.
	const FBuildSpot Now = FBuildRules::Check(*this, FVector2f(Spot.Where.X, Spot.Where.Y), Type);
	if (!Now.bOk) return nullptr;
	if (Now.Square != INDEX_NONE) return Build(Now.Square, Type);
	const int32 At = FreePlace(Now);
	if (At == INDEX_NONE) return nullptr;
	ATowerActor* T = Build(At, Type);
	// A free place without a tower must never stay in the list.
	if (!T && At == Roads.Sites.Num() - 1) Roads.Sites.SetNum(At, EAllowShrinking::No);
	return T;
}

bool ARoundGame::Fits(int32 SiteIndex, FName Type) const { return FWhistler::Room(*this, Type) && (!Roads.Sites.IsValidIndex(SiteIndex) || TowerFit::Fits(*this, Roads.Sites[SiteIndex], Type)); }
FTransform ARoundGame::Stand(int32 SiteIndex, FName Type) const { return TowerFit::Stand(*this, Roads.Sites[SiteIndex], Type); }

ATowerActor* ARoundGame::Build(int32 SiteIndex, FName Type)
{
	if (!CanBuild(SiteIndex, Type)) return nullptr;
	const FTowerSite& S = Roads.Sites[SiteIndex];
	ATowerActor* T = GetWorld()->SpawnActor<ATowerActor>(ATowerActor::StaticClass(), Stand(SiteIndex, Type));
	T->Build(this, Type, &S, Towers.Num());
	Towers.Add(T);
	LinkTowers();
	Xp -= T->Info->BuildXp;
	Effects->Confetti(S.Where + FVector(0, 0, 500.f), 30);
	Noise2D("Build");
	return T;
}

bool ARoundGame::PayUpgrade(ATowerActor& T, int32 Path, bool bByItself)
{
	// A free one waits for the player, so nobody pays by mistake. A tower with a goal goes on with its savings meanwhile.
	if ((T.bFree && !bByItself) || T.IsKnockedOut() || !T.CanUpgrade(Path)) return false;
	const int32 Pays = T.Missing(Path);
	// By itself a tower never borrows from Clamantha.
	if (Pays > 0 && (bByItself ? Xp : FClam::Purse(*this)) < Pays) return false;
	Xp -= Pays;
	// Only what the player paid comes back when the tower is sold: not its savings, and not what Clamantha's coupon took off.
	if (const int32 Off = T.Info->Upgrades[Path][T.Tier[Path]].XpCost - Pays; Off != 0) if (AEndless* Endless = AEndless::Of(this)) Endless->AddWorth(T, -Off);
	T.Bar = FMath::Max(T.Bar - T.Price(Path), 0.f); // what is left over stays
	T.Upgrade(Path);
	LinkTowers();
	++(Pays > 0 ? News.Paid : News.Free);
	Effects->Confetti(T.GetActorLocation() + FVector(0, 0, 1200.f), 36);
	const FName Sound = T.Tier[Path] == 6 ? "UpgradeTop" : T.Tier[Path] == 3 ? "UpgradeMain" : "Upgrade";
	if (bByItself) Noise(Sound, T.GetActorLocation()); else Noise2D(Sound);
	return true;
}

bool ARoundGame::ToggleGoal(ATowerActor& T, int32 Path, int32 Tier)
{
	if (Path < 0 || Path > 1 || Tier < 1 || Tier > 6 || MergedTowers::Whole(*this, T)) return false;
	if (T.Goals[Path] == Tier) { T.Goals[Path] = 0; return true; }
	if (!T.CanReach(Path, Tier)) return false;
	T.SetGoal(Path, Tier);
	return true;
}

void ARoundGame::TowersBuy(float Dt)
{
	if ((NextBuy -= Dt) > 0.f) return;
	NextBuy = .5f; // several at once would be one big noise
	ATowerActor* Best = nullptr;
	bool bUseFree = false;
	const AFinds* Finds = AFinds::Of(this);
	int32 Least = MAX_int32;
	for (ATowerActor* T : Towers)
	{
		T->CheckGoals();
		T->bSaves = T->NextPath() != INDEX_NONE && !MergedTowers::Whole(*this, *T);
		if (T->IsKnockedOut()) continue;
		if (!T->HasGoal())
		{
			const bool bReady = T->IsReady();
			if (bReady && !T->bToldReady && !T->bFree) TowerReady(*T); // whoever gives a free one says so
			T->bToldReady = bReady;
			continue;
		}
		const int32 Next = T->GoalPath();
		if (!T->bSaves || Next == INDEX_NONE) continue;
		// A local dividend can pay the final possible step even with an empty bar.
		// A shared crown always stays with the player.
		const bool bLastFree = T->bFree && !(Finds && Finds->IsGift(*T)) &&
			!T->CanReach(Next, T->Tier[Next] + 2) && !T->CanUpgrade(1 - Next);
		const int32 Pays = bLastFree ? 0 : T->Missing(Next);
		if (Pays >= Least || (Pays > 0 && (!bGoalsTakeXp || Xp - GoalsLeave < Pays))) continue;
		Best = T; Least = Pays; bUseFree = bLastFree;
	}
	if (!Best) return;
	const int32 Path = Best->GoalPath();
	if (!(bUseFree ? FreeUpgrade(*Best, Path) : PayUpgrade(*Best, Path, true)) || Best->Goals[Path]) return;
	News.Trick = Surfers->Clock(); News.TrickText = Best->Info->Upgrades[Path][Best->Tier[Path] - 1].DisplayName;
	News.TrickWorth = Best->Info->DisplayName + (Fingers::Has() ? TEXT(" finished its auto-upgrade") : TEXT(" reached its goal"));
}

bool ARoundGame::FreeUpgrade(ATowerActor& T, int32 Path)
{
	if (!T.bFree || T.IsKnockedOut() || !T.CanUpgrade(Path)) return false;
	T.bFree = false;
	// Nobody paid for this one, so it isn't paid back when the tower is sold.
	if (AEndless* Endless = AEndless::Of(this)) Endless->AddWorth(T, -T.Info->Upgrades[Path][T.Tier[Path]].XpCost);
	T.Upgrade(Path);
	LinkTowers();
	++News.Free;
	Effects->Confetti(T.GetActorLocation() + FVector(0, 0, 1200.f), 36);
	Noise2D(T.Tier[Path] == 6 ? "UpgradeTop" : T.Tier[Path] == 3 ? "UpgradeMain" : "Upgrade");
	return true;
}

int32 ARoundGame::RepairPrice(const ATowerActor& T) const
{
	const ATowerActor* Whole = MergedTowers::Whole(*this, T);
	return FMath::RoundToInt((Whole ? Whole : &T)->Info->BuildXp * Rule("RepairCostShare"));
}

bool ARoundGame::PayRepair(ATowerActor& T)
{
	if (!T.IsBroken() || FClam::Purse(*this) < RepairPrice(T)) return false;
	Xp -= RepairPrice(T);
	if (ATowerActor* Whole = MergedTowers::Whole(*this, T)) Whole->Repair(); else T.Repair();
	LinkTowers();
	Noise2D("TowerRepairPaid");
	return true;
}

bool ARoundGame::HasAffordable() const
{
	const int32 Have = FClam::Purse(*this);
	ATowerActor* Mate = nullptr; FMergeInfo MergeOut;
	for (const ATowerActor* T : Towers)
	{
		if (MergedTowers::Whole(*this, *T)) continue;
		if (T->IsKnockedOut()) { if (T->IsBroken() && Have >= RepairPrice(*T)) return true; continue; }
		if (MergedTowers::Offered(*this, *T, Mate, MergeOut) && Have >= MergedTowers::Price(*this)) return true;
		for (int32 p = 0; p < 2; ++p) if (T->CanUpgrade(p) && (T->bFree || (!T->HasGoal() && (T->Missing(p) == 0 || Have >= T->Missing(p))))) return true; // one with a goal buys by itself
	}
	if (FBuildRules::Count(*this) < FBuildRules::Most(*this)) for (const FName N : Kinds) if (const FTowerInfo* I = FGameData::Get().Tower(N); I && Have >= I->BuildXp) return true;
	return false;
}

void ARoundGame::GiveSticker(FName What, const FString& Called)
{
	// Rounds without a setup are tests, and somebody else's round pays nothing.
	UProfile* Me = bSetup && !FromMoment() ? UProfile::Get(this) : nullptr;
	const int32 Points = Me ? Me->GiveSticker(What) : 0;
	if (!Points) return;
	News.Trick = Surfers->Clock(); News.TrickText = Called; News.TrickWorth = FString::Printf(TEXT("Your first one: +%d garage points"), Points);
}
