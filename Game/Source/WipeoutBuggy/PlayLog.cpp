// Writes down the rounds a person plays. See PlayLog.h and docs/play-log.md.
#include "PlayLog.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "FxField.h"
#include "FxStrips.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "LootField.h"
#include "MapActors.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Problems.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RenderTimer.h"
#include "RoundController.h"
#include "RoundSave.h"
#include "SafeFile.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "SpeedSwitches.h"
#include "SpeedTest.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace PlayLines
{
	using FJson = TSharedRef<FJsonObject>;
	static double R1(double V) { return FMath::RoundToDouble(V * 10.0) / 10.0; }
	static TSharedPtr<FJsonValue> N(double V) { return MakeShared<FJsonValueNumber>(V); }
	static ARoundGame* RoundOf(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static FString Text(const FString& S) { return S; }
	static FString Text(FName S) { return S.ToString(); }
	/** What came on top since then, the largest first and nothing small. */
	template <class K> TSharedPtr<FJsonObject> More(const TMap<K, float>& Is, const TMap<K, float>& Was)
	{
		TArray<TPair<FString, float>> List;
		for (const TPair<K, float>& X : Is) if (const float D = X.Value - Was.FindRef(X.Key); D >= 0.5f) List.Add({ Text(X.Key), D });
		List.Sort([](const TPair<FString, float>& A, const TPair<FString, float>& B) { return A.Value > B.Value; });
		const TSharedPtr<FJsonObject> O = MakeShared<FJsonObject>();
		for (const TPair<FString, float>& X : List) O->SetNumberField(X.Key, FMath::RoundToDouble(X.Value));
		return O;
	}
	/** Meters, the way the map tables count them. */
	static void Put(FJsonObject& O, const FVector& At) { O.SetNumberField(TEXT("x"), R1(At.X / 100)); O.SetNumberField(TEXT("y"), R1(-At.Y / 100)); O.SetNumberField(TEXT("z"), R1(At.Z / 100)); }
}

// ---------------------------------------------------------------- start and end

UPlayLog* UPlayLog::Get(const UObject* Anything)
{
	using namespace PlayLines;
	const UWorld* W = Anything ? Anything->GetWorld() : nullptr;
	return W && W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UPlayLog>() : nullptr;
}

FString UPlayLog::Folder(const TCHAR* Part) { return (FSafeFile::IsTest() ? FPaths::ProjectSavedDir() : FSafeFile::Folder()) / Part; }

TSharedPtr<FJsonObject> UPlayLog::Stamp()
{
	// Build.ps1 leaves it beside the packaged game's folder. In the zip for friends it lies in that folder, right next to the game.
	for (const TCHAR* Place : { TEXT("../version.json"), TEXT("../../version.json") })
	{
		FString Text;
		TSharedPtr<FJsonObject> O;
		if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectDir() / Place)) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), O) && O) return O;
	}
	return nullptr;
}

bool UPlayLog::ForFriends()
{
	static const bool bFriends = []
	{
#if PLATFORM_WINDOWS
		// The marker travels beside the real executable, including when it is launched directly.
		if (FPaths::FileExists(FPaths::Combine(FPlatformProcess::BaseDir(), TEXT("WipeoutBuggy.friends")))) return true;
#endif
		bool bYes = false;
		if (const TSharedPtr<FJsonObject> O = Stamp()) O->TryGetBoolField(TEXT("for_friends"), bYes);
		return bYes;
	}();
	return bFriends;
}

FString UPlayLog::GameVersion()
{
	using namespace PlayLines;
	static const FString Name = []
	{
		FString Out;
		if (const TSharedPtr<FJsonObject> O = Stamp()) O->TryGetStringField(TEXT("version"), Out);
		return Out.IsEmpty() ? FString(TEXT("not stamped")) : Out;
	}();
	return Name;
}

void UPlayLog::Initialize(FSubsystemCollectionBase& Collection)
{
	using namespace PlayLines;
	Super::Initialize(Collection);
	bRobot = FSafeFile::IsTest();
	bLogs = !bRobot || FParse::Param(FCommandLine::Get(), TEXT("PlayLog"));
	if (IsRunningCommandlet() || !bLogs) return;
	Last = FPlatformTime::Seconds();
	Ticker = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UPlayLog::Tick));
}

void UPlayLog::Deinitialize()
{
	using namespace PlayLines;
	if (Ticker.IsValid()) FTSTicker::GetCoreTicker().RemoveTicker(Ticker);
	End(TEXT("left"));
	Super::Deinitialize();
}

bool UPlayLog::Tick(float)
{
	using namespace PlayLines;
	const FFrameCost::FScope Cost(FFrameCost::Telemetry);
	const double T = FPlatformTime::Seconds();
	const float Real = FMath::Min(float(T - Last), 1.f);
	Last = T;
	UWorld* W = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	if (!bListens)
	{
		bListens = true;
		if (UTunePanel* Panel = GetGameInstance()->GetSubsystem<UTunePanel>()) Panel->OnUsed = [Me = TWeakObjectPtr<UPlayLog>(this)](const FString& Page, const FString& Name, bool bRules) { if (Me.IsValid()) Me->Used(Page, Name, bRules); };
	}
	FProblems::Tick(W, Real);
	const APlayerController* C = W ? W->GetFirstPlayerController() : nullptr;
	const ABuggyPawn* Car = C ? Cast<ABuggyPawn>(C->GetPawn()) : nullptr;
	const ARoundGame* R = RoundOf(W);
	const bool bPlays = bOn && Car && !ASpeedTest::IsRunning() && R && R->Mood < 2 && R->Crowd() && R->Arms() && R->Loot() && (bRobot || R->HasSetup());

	// Settings and the like cover the world for a while, and the round is still there afterwards. A new one has another number.
	if (bOpen && (!bOn || !R || Game != R || Serial != R->Serial)) End(TEXT("left"));
	if (Car && !W->IsPaused() && T >= NextSpot)
	{
		NextSpot = T + 0.25;
		const ARaceGameMode* RaceMode = R ? nullptr : W->GetAuthGameMode<ARaceGameMode>();
		const ARaceDirector* Race = RaceMode ? RaceMode->GetDirector() : nullptr;
		FSpot S;
		const FBuggyState& State = Car->GetState();
		S.T = R ? R->News.RoundSeconds : Race ? Race->GetClock() : W->GetTimeSeconds(); S.At = Car->GetActorLocation(); S.Speed = State.Velocity.Size() / 100.f;
		S.Car = R ? R->CarHealth() : Race && Race->GetPlayer() ? Race->GetPlayer()->Health : 0.f; S.Tank = R ? R->TankShare() * 100.f : 0.f;
		if (Car->GetInput().Throttle > 0.1f) S.Does += TEXT("G");
		if (State.bBoosting) S.Does += TEXT("B");
		if (State.bDrifting) S.Does += TEXT("D");
		if (!State.GroundedWheels) S.Does += TEXT("A");
		if (Spots.Num() >= 60) Spots.RemoveAt(0);
		Spots.Add(MoveTemp(S));
	}
	if (!bPlays) return true;
	if (!bOpen) { if (R->IsOver()) return true; Begin(*R, *Car); }
	EveryFrame(*R, *Car, Real);
	if (T < NextLook) return true;
	NextLook = T + 0.25;
	Look(*R, *Car);
	if (Now.Phase == ERoundPhase::Fighting && !bInWave) BeginWave();
	WatchChests(*R);
	WatchTowers(*R);
	WatchCar(*R, *Car);
	if (T >= NextRules) { NextRules = T + 1.0; if (!W->IsPaused()) WatchRules(*R, *Car); }
	if (bInWave && (Now.Phase != ERoundPhase::Fighting || Now.Wave != From.Wave)) EndWave();
	if (R->IsOver() && !bEnded)
	{
		bEnded = true;
		Result = R->GetPhase() == ERoundPhase::Won ? TEXT("won") : R->LostByCar() ? TEXT("lost by the car") : TEXT("lost by the tank");
		const FJson O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("line"), TEXT("end")); O->SetStringField(TEXT("result"), Result); O->SetNumberField(TEXT("wave"), Now.Wave); O->SetNumberField(TEXT("seconds"), R1(Now.News.RoundSeconds));
		O->SetObjectField(TEXT("damage_by"), More<FName>(R->Arms()->Dealt, {})); O->SetObjectField(TEXT("tower_damage_by"), More<FString>(Now.News.TowerBy, {}));
		O->SetObjectField(TEXT("tank_lost_by"), More<FString>(Now.News.TankBy, {})); O->SetObjectField(TEXT("car_lost_by"), More<FString>(Now.News.CarBy, {}));
		Standing(*R, *O);
		BlackBox.WriteRoundSummary(*O);
		Line(O);
		Flush();
	}
	else if (!R->IsOver()) bEnded = false; // stayed for endless
	return true;
}

// ---------------------------------------------------------------- one round

void UPlayLog::Standing(const ARoundGame& R, FJsonObject& O)
{
	using namespace PlayLines;
	TArray<TSharedPtr<FJsonValue>> Stand, Own;
	for (const ATowerActor* A : R.AllTowers()) if (A && A->Info) Stand.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d/%d"), *A->Info->Name.ToString(), A->Tier[0], A->Tier[1])));
	if (R.Arms())
	{
		for (const FCarried& X : R.Arms()->Load.Weapons) Own.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d"), *X.Name.ToString(), X.Level)));
		for (const FCarried& X : R.Arms()->Load.Effects) Own.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d"), *X.Name.ToString(), X.Level)));
	}
	O.SetArrayField(TEXT("towers"), Stand); O.SetArrayField(TEXT("carries"), Own);
}

void UPlayLog::Begin(const ARoundGame& R, const ABuggyPawn& Car)
{
	using namespace PlayLines;
	Game = &R; Serial = R.Serial;
	bOpen = true; bEnded = bInWave = bPicking = bStuck = false;
	Result.Reset(); Waiting.Reset(); Path.Reset(); Slowest.Reset(); Towers.Reset(); UsedLines.Reset(); HurtBy.Reset(); LeakBy.Reset();
	NextPath = 0.f; Between = Stood = HurtAt = LeakAt = 0.f;
	Drove = Boosted = Drifted = Flew = Metres = Paused = 0.f; Peak = Frames = SlowFrames = 0; FMemory::Memzero(Taken);
	Rules.Reset();
	BlackBox.Reset();
	bHadBoss = false; SeenWaveEvent = R.Wave(); SeenOpenedEvent = R.Loot()->Opened; SeenSupers = 0;
	NextRules = 0; WaveOver = Last; Settled = Last + 3.0;
	Look(R, Car);
	From = Now;
	HurtFrom = Now.Car; LeakFrom = Now.Tank; PicksSeen = R.Loot()->Picks.Num(); PutBack = Now.Recoveries;

	const FString When = FDateTime::Now().ToString(TEXT("%Y-%m-%d_%H%M%S"));
	File = Folder(TEXT("Runs")) / FString::Printf(TEXT("%s_%s_%s.jsonl"), *When, *R.MapName().ToString(), *R.DifficultyName().ToString());
	const FJson O = MakeShared<FJsonObject>();
	O->SetStringField(TEXT("line"), TEXT("start")); O->SetNumberField(TEXT("format"), 1); O->SetStringField(TEXT("when"), When); O->SetStringField(TEXT("version"), GameVersion());
	O->SetStringField(TEXT("who"), bRobot || Car.bAutoDrive ? TEXT("robot") : TEXT("person"));
	O->SetStringField(TEXT("map"), R.MapName().ToString()); O->SetStringField(TEXT("difficulty"), R.DifficultyName().ToString()); O->SetStringField(TEXT("driver"), R.DriverName().ToString()); O->SetStringField(TEXT("car"), Car.Model().Name.ToString());
	O->SetNumberField(TEXT("seed"), R.Seed()); O->SetNumberField(TEXT("waves"), R.WaveCount()); O->SetNumberField(TEXT("from_wave"), R.Wave() + 1); O->SetNumberField(TEXT("xp"), R.Xp);
	O->SetBoolField(TEXT("from_moment"), FRoundSave::Get().HasGuest());
	TArray<TSharedPtr<FJsonValue>> Kinds, F1, F1Rules;
	for (const FName K : R.TowerKinds()) Kinds.Add(MakeShared<FJsonValueString>(K.ToString()));
	O->SetArrayField(TEXT("tower_kinds"), Kinds);
	bCheats = false;
	if (const UTunePanel* Panel = GetGameInstance()->GetSubsystem<UTunePanel>())
		for (const FTuneDifference& D : Panel->Differences())
		{
			const FString Says = D.Page + TEXT(": ") + D.Name + TEXT(" = ") + D.Text;
			F1.Add(MakeShared<FJsonValueString>(Says));
			if (D.bRules) { bCheats = true; F1Rules.Add(MakeShared<FJsonValueString>(Says)); }
		}
	O->SetArrayField(TEXT("f1"), F1); O->SetArrayField(TEXT("f1_rules"), F1Rules); // the second list: only those that change how a round goes
	Standing(R, *O);
	Line(O);
	Flush();
}

void UPlayLog::Look(const ARoundGame& R, const ABuggyPawn& Car)
{
	using namespace PlayLines;
	Now.News = R.News;
	Now.Tank = R.TankShare(); Now.Car = R.CarHealth(); Now.CarMax = R.CarMax(); Now.Xp = R.Xp; Now.Wave = R.Wave(); Now.Alive = R.Crowd()->Alive();
	Now.Opened = R.Loot()->Opened; Now.Missed = R.Loot()->Missed; Now.Recoveries = Car.Recoveries; Now.Phase = R.GetPhase(); Now.At = Car.GetActorLocation();
	Peak = FMath::Max(Peak, Now.Alive);
	// How many are around the car, for whether a player meets the crowds. Four times a second, only while the world runs.
	if (!bInWave || R.GetWorld()->IsPaused()) { AroundAt = -1.f; return; }
	Around = 0;
	for (const FSurfer& S : R.Crowd()->Surfers) Around += !S.bDead && FVector::DistSquared2D(S.Pos, Now.At) < FMath::Square(4000.);
	const float T = R.News.RoundSeconds, Dt = AroundAt >= 0.f ? FMath::Clamp(T - AroundAt, 0.f, 1.f) : 0.f;
	AroundAt = T;
	AroundTime += Dt; AroundSum += Around * Dt;
	if (Around < 10) { AroundFew += Dt; AroundDry += Dt; AroundDriest = FMath::Max(AroundDriest, AroundDry); }
	else AroundDry = 0.f;
}

void UPlayLog::EveryFrame(const ARoundGame& R, const ABuggyPawn& Car, float Real)
{
	using namespace PlayLines;
	const bool bWorldPaused = R.GetWorld()->IsPaused();
	const bool bFocused = FApp::HasFocus() || bRobot;
	const bool bSettledNow = Last >= Settled && bFocused && !bWorldPaused && bInWave;

	// Build O(1) black-box input every frame (even while paused/menus so the 10s ring sees menu transitions too)
	FBlackBoxInput BoxIn;
	BoxIn.TimeSec = R.News.RoundSeconds;
	BoxIn.Wave = R.Wave();
	BoxIn.Pos = Car.GetActorLocation();
	BoxIn.Alive = R.Crowd() ? R.Crowd()->Alive() : 0;
	BoxIn.Seen = FSpeedLab::LastSurfersSeen;
	BoxIn.Towers = R.AllTowers().Num();
	if (const AFxField* FxPtr = R.Fx())
	{
		BoxIn.Shots = FxPtr->ActiveShots();
		BoxIn.Effects += FxPtr->ActiveRings();
	}
	if (const AFxStrips* StripsPtr = AFxStrips::Get(&R)) BoxIn.Effects += StripsPtr->ActiveCount();
	BoxIn.Instances = FSpeedLab::LastInstancesUploaded;
	BoxIn.Proxies = FSpeedLab::LastProxiesRebuilt;
	BoxIn.bPaused = bWorldPaused || R.IsBuilding() || R.IsPicking();
	BoxIn.bSettled = bSettledNow;

	uint16 EvFlags = 0;
	if (BoxIn.Wave != SeenWaveEvent) { SeenWaveEvent = BoxIn.Wave; EvFlags |= uint16(EBlackBoxEvent::Wave); }
	const bool bBossNow = R.Crowd() && R.Crowd()->Boss() != nullptr;
	if (bBossNow && !bHadBoss) EvFlags |= uint16(EBlackBoxEvent::Boss);
	bHadBoss = bBossNow;
	if (R.Loot() && R.Loot()->Opened != SeenOpenedEvent) { SeenOpenedEvent = R.Loot()->Opened; EvFlags |= uint16(EBlackBoxEvent::Chest); }
	if (R.Arms())
	{
		int32 CurSupers = 0;
		for (const FCarried& Carry : R.Arms()->Load.Weapons)
		{
			if (const FWeaponInfo* WInfo = R.Arms()->Load.Weapon(Carry.Name); WInfo && WInfo->bSuper) ++CurSupers;
		}
		if (CurSupers > SeenSupers) EvFlags |= uint16(EBlackBoxEvent::Merge);
		SeenSupers = CurSupers;
	}
	BoxIn.Events = EvFlags;

	FBlackBoxMoment Spike;
	if (BlackBox.RecordFrame(BoxIn, SlowMs, Spike))
	{
		const FJson SpikeObj = FFrameBlackBox::MomentToJson(Spike);
		SpikeObj->SetStringField(TEXT("line"), TEXT("spike"));
		Line(SpikeObj);
	}

	if (bWorldPaused) { (bInWave ? Paused : Between) += Real; Settled = Last + 1.0; return; }
	if (!bInWave) { Between += Real; return; }
	const FBuggyState& State = Car.GetState();
	Drove += Real; Metres += State.Velocity.Size() / 100.f * Real;
	if (State.bBoosting) Boosted += Real;
	if (State.bDrifting) Drifted += Real;
	if (!State.GroundedWheels) Flew += Real;

	// The first moments after a pause and a window in the background say nothing about the game's speed.
	if (Last < Settled || !bFocused) return;
	const float Ms = float(FApp::GetDeltaTime() * 1000.0);
	++Frames; ++Taken[FMath::Clamp(FMath::FloorToInt32(Ms), 0, 100)];
	if (Ms < SlowMs) return;
	++SlowFrames;
	if (Slowest.Num() >= 8)
	{
		int32 Least = 0;
		for (int32 i = 1; i < Slowest.Num(); ++i) if (Slowest[i].Ms < Slowest[Least].Ms) Least = i;
		if (Slowest[Least].Ms >= Ms) return;
		Slowest.RemoveAtSwap(Least);
	}
	Slowest.Add({ Ms, (float)FPlatformTime::ToMilliseconds(GGameThreadTime), (float)FPlatformTime::ToMilliseconds(GRenderThreadTime), R.News.RoundSeconds, Car.GetActorLocation(), R.Crowd()->Alive() });
}

void UPlayLog::BeginWave()
{
	using namespace PlayLines;
	bInWave = true;
	From = Now;
	Drove = Boosted = Drifted = Flew = Metres = Paused = 0.f;
	Peak = Frames = SlowFrames = 0; FMemory::Memzero(Taken);
	Slowest.Reset(); Path.Reset(); UsedLines.Reset();
	NextPath = 0.f; Settled = Last + 1.0;
	AroundTime = AroundSum = AroundFew = AroundDry = AroundDriest = 0.f; AroundAt = -1.f;
}

void UPlayLog::EndWave()
{
	using namespace PlayLines;
	bInWave = false;
	const FRoundNews& Is = Now.News; const FRoundNews& Was = From.News;
	const FJson O = MakeShared<FJsonObject>();
	const auto Put1 = [&O](const TCHAR* Name, double V) { O->SetNumberField(Name, R1(V)); };
	O->SetStringField(TEXT("line"), TEXT("wave")); O->SetNumberField(TEXT("wave"), From.Wave); O->SetBoolField(TEXT("done"), Now.Phase != ERoundPhase::Fighting && Now.Phase != ERoundPhase::Lost);
	O->SetBoolField(TEXT("counts"), !bCheats);
	Put1(TEXT("before"), Between); Put1(TEXT("seconds"), Is.RoundSeconds - Was.RoundSeconds); Put1(TEXT("paused"), Paused);
	Put1(TEXT("tank_from"), From.Tank * 100); Put1(TEXT("tank_to"), Now.Tank * 100); Put1(TEXT("tank_lost"), Is.TankLost - Was.TankLost); O->SetObjectField(TEXT("tank_lost_by"), More<FString>(Is.TankBy, Was.TankBy));
	Put1(TEXT("car_from"), From.Car); Put1(TEXT("car_to"), Now.Car); Put1(TEXT("car_max"), Now.CarMax); Put1(TEXT("car_lost"), Is.CarLost - Was.CarLost); O->SetObjectField(TEXT("car_lost_by"), More<FString>(Is.CarBy, Was.CarBy));
	O->SetNumberField(TEXT("kills"), Is.Kills - Was.Kills); O->SetNumberField(TEXT("peak"), Peak);
	O->SetNumberField(TEXT("xp_from"), From.Xp); O->SetNumberField(TEXT("xp_to"), Now.Xp); Put1(TEXT("xp_earned"), Is.XpEarned - Was.XpEarned);
	O->SetNumberField(TEXT("repairs"), Is.Repairs - Was.Repairs); O->SetNumberField(TEXT("towers_out"), Is.KnockedOut - Was.KnockedOut); O->SetNumberField(TEXT("flips"), Is.TricksLanded - Was.TricksLanded); O->SetNumberField(TEXT("put_back"), Now.Recoveries - From.Recoveries);
	O->SetNumberField(TEXT("chests"), Now.Opened - From.Opened); O->SetNumberField(TEXT("chests_missed"), Now.Missed - From.Missed); O->SetNumberField(TEXT("item_hits"), Is.ItemHits - Was.ItemHits);
	Put1(TEXT("car_damage"), Is.CarDamage - Was.CarDamage); Put1(TEXT("tower_damage"), Is.TowerDamage - Was.TowerDamage); Put1(TEXT("item_damage"), Is.ItemDamage - Was.ItemDamage);
	O->SetObjectField(TEXT("done_by"), More<FName>(Is.DoneBy, Was.DoneBy));
	const float Time = FMath::Max(Drove, 1.f);
	Put1(TEXT("speed"), Metres / Time); Put1(TEXT("boost_percent"), Boosted / Time * 100); Put1(TEXT("drift_percent"), Drifted / Time * 100); Put1(TEXT("air_percent"), Flew / Time * 100);
	if (Frames > 0)
	{
		// From the slow end: how long the slowest hundredth of the pictures took at least.
		int32 Left = FMath::Max(Frames / 100, 1), Ms = 100;
		while (Ms > 0 && (Left -= Taken[Ms]) > 0) --Ms;
		O->SetNumberField(TEXT("pictures"), Frames); O->SetNumberField(TEXT("slow_pictures"), SlowFrames); O->SetNumberField(TEXT("slowest_1_ms"), Ms);
	}
	TArray<TSharedPtr<FJsonValue>> Slow;
	Slowest.Sort([](const FSlow& A, const FSlow& B) { return A.Ms > B.Ms; });
	for (const FSlow& S : Slowest) Slow.Add(MakeShared<FJsonValueArray>(TArray<TSharedPtr<FJsonValue>>{ N(R1(S.Ms)), N(R1(S.Game)), N(R1(S.Draw)), N(R1(S.T)), N(R1(S.At.X / 100)), N(R1(-S.At.Y / 100)), N(S.Alive) }));
	O->SetArrayField(TEXT("slow"), Slow); // milliseconds, of those the game and the drawing, when, x, y, surfers
	O->SetArrayField(TEXT("path"), Path); // seconds, x, y, speed in m/s, the car's health, the tank in percent, surfers within 40 m
	if (AroundTime > 0.f) O->SetArrayField(TEXT("near"), TArray<TSharedPtr<FJsonValue>>{ N(R1(AroundSum / AroundTime)), N(R1(AroundFew / AroundTime * 100.f)), N(R1(AroundDriest)) }); // within 40 m of the car: on average, percent of the time with fewer than 10, longest dry spell in seconds
	Line(O);
	Flush();
	Between = 0.f;
}

void UPlayLog::End(const TCHAR* Why)
{
	using namespace PlayLines;
	if (!bOpen) return;
	if (bInWave) EndWave();
	if (!bEnded)
	{
		const FJson O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("line"), TEXT("end")); O->SetStringField(TEXT("result"), Why); O->SetNumberField(TEXT("wave"), Now.Wave); O->SetNumberField(TEXT("seconds"), R1(Now.News.RoundSeconds));
		BlackBox.WriteRoundSummary(*O);
		Line(O);
		Result = Why;
	}
	Flush();
	bOpen = false;
	Game.Reset(); Serial = -1;
}

// ---------------------------------------------------------------- what happens on the way

void UPlayLog::Tell(const FString& What, const TSharedRef<FJsonObject>& O)
{
	using namespace PlayLines;
	if (!bOpen) return;
	O->SetStringField(TEXT("line"), TEXT("event")); O->SetStringField(TEXT("what"), What); O->SetNumberField(TEXT("t"), R1(Now.News.RoundSeconds)); O->SetNumberField(TEXT("wave"), Now.Wave);
	Put(*O, Now.At);
	Line(O);
}

void UPlayLog::WatchChests(const ARoundGame& R)
{
	using namespace PlayLines;
	const ALootField& Loot = *R.Loot();
	if (Loot.IsPicking() && Loot.Asks().IsEmpty() && (!bPicking || SignsOf != Loot.SignsChanged))
	{
		if (!bPicking) PickSince = Last;
		bPicking = true; SignsOf = Loot.SignsChanged;
		Signs.Reset();
		for (const FOffer& X : Loot.Offers()) Signs.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d"), *X.Name.ToString(), X.To)));
		if (Loot.IsFullChest()) for (const FFullOffer& X : Loot.FullOffers()) Signs.Add(MakeShared<FJsonValueString>(X.Name + TEXT(": ") + FString::Join(X.Lines, TEXT(", "))));
	}
	if (Loot.IsPicking()) return;
	for (; PicksSeen < Loot.Picks.Num(); ++PicksSeen)
	{
		const FJson O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("took"), Loot.Picks[PicksSeen]);
		// A merge, a new roll and something thrown out have lines too. What was offered belongs to the last one, the card that was taken.
		if (bPicking && PicksSeen == Loot.Picks.Num() - 1) { O->SetArrayField(TEXT("offered"), Signs); O->SetNumberField(TEXT("thought"), R1(Last - PickSince)); }
		Tell(TEXT("chest"), O);
	}
	bPicking = false;
}

void UPlayLog::TowerSold(const ATowerActor& Tower, int32 Paid, int32 Refund, int32 Vault, int32 Left)
{
	if (!bOpen) return;
	const auto Sale = MakeShared<FJsonObject>();
	Sale->SetStringField(TEXT("tower"), Tower.Info->Name.ToString());
	Sale->SetNumberField(TEXT("paid_xp"), Paid);
	Sale->SetNumberField(TEXT("refund_xp"), Refund);
	Sale->SetNumberField(TEXT("vault_xp"), Vault);
	Sale->SetNumberField(TEXT("xp_left"), Left);
	Sale->SetNumberField(TEXT("tower_x"), PlayLines::R1(Tower.GetActorLocation().X / 100.));
	Sale->SetNumberField(TEXT("tower_y"), PlayLines::R1(-Tower.GetActorLocation().Y / 100.));
	Tell(TEXT("sold"), Sale);
	Towers.RemoveAll([&Tower](const FStands& S) { return S.Is.Get() == &Tower; });
}

void UPlayLog::WatchTowers(const ARoundGame& R)
{
	using namespace PlayLines;
	const auto Event = [this, &R](const TCHAR* What, FName Name, int32 A, int32 B, const FVector* At)
	{
		const FJson O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("tower"), FString::Printf(TEXT("%s %d/%d"), *Name.ToString(), A, B)); O->SetNumberField(TEXT("xp_left"), R.Xp);
		if (At) { O->SetNumberField(TEXT("tower_x"), R1(At->X / 100)); O->SetNumberField(TEXT("tower_y"), R1(-At->Y / 100)); }
		Tell(What, O);
	};
	TArray<FStands> Is;
	for (const ATowerActor* T : R.AllTowers()) if (T && T->Info)
	{
		const FStands One{ T, T->Info->Name, T->Tier[0], T->Tier[1] };
		const FVector At = T->GetActorLocation();
		const FStands* Was = Towers.FindByPredicate([T](const FStands& S) { return S.Is == T; });
		if (!Was) Event(TEXT("built"), One.Name, One.A, One.B, &At);
		else if (Was->A != One.A || Was->B != One.B) Event(TEXT("upgraded"), One.Name, One.A, One.B, &At);
		Is.Add(One);
	}
	for (const FStands& S : Towers) if (!Is.ContainsByPredicate([&S](const FStands& X) { return X.Is == S.Is; })) Event(TEXT("tower gone"), S.Name, S.A, S.B, nullptr); // sold, or merged into another one
	Towers = MoveTemp(Is);
}

void UPlayLog::WatchCar(const ARoundGame& R, const ABuggyPawn& Car)
{
	using namespace PlayLines;
	const float T = Now.News.RoundSeconds;
	if (bInWave && T >= NextPath)
	{
		NextPath = T + 1.f;
		Path.Add(MakeShared<FJsonValueArray>(TArray<TSharedPtr<FJsonValue>>{ N(FMath::RoundToInt(T)), N(R1(Now.At.X / 100)), N(R1(-Now.At.Y / 100)), N(FMath::RoundToInt(Car.GetState().Velocity.Size() / 100)), N(FMath::RoundToInt(Now.Car)), N(FMath::RoundToInt(Now.Tank * 100)), N(Around) }));
	}
	if (Car.Troubles.Num() && Now.Recoveries > PutBack) { PutBack = Now.Recoveries; const FJson O = MakeShared<FJsonObject>(); O->SetStringField(TEXT("why"), Car.Troubles.Last()); Tell(TEXT("put back"), O); }
	// Gas or reverse, and still no way out.
	const bool bPushes = FMath::Abs(Car.GetInput().Throttle) > 0.5f && Car.GetState().Velocity.Size() < 100.f && R.RepairProgress() <= 0.f && !R.GetWorld()->IsPaused();
	Stood = bPushes ? Stood + 0.25f : 0.f;
	if (!bPushes) bStuck = false;
	if (Stood >= 2.f && !bStuck) { bStuck = true; const FJson O = MakeShared<FJsonObject>(); O->SetStringField(TEXT("touched"), Car.Touched); Tell(TEXT("stuck"), O); }
	// A lot at once: a fifth of the car within two seconds, or a twentieth of the tank within five.
	if (Now.Car > HurtFrom || T >= HurtAt + 2.f || T < HurtAt) { HurtFrom = Now.Car; HurtAt = T; HurtBy = Now.News.CarBy; }
	if (HurtFrom - Now.Car >= Now.CarMax * 0.2f)
	{
		const FJson O = MakeShared<FJsonObject>(); O->SetNumberField(TEXT("lost"), R1(HurtFrom - Now.Car)); O->SetNumberField(TEXT("left"), R1(Now.Car)); O->SetObjectField(TEXT("by"), More<FString>(Now.News.CarBy, HurtBy));
		Tell(TEXT("hit hard"), O);
		HurtFrom = Now.Car; HurtAt = T; HurtBy = Now.News.CarBy;
	}
	if (Now.Tank > LeakFrom || T >= LeakAt + 5.f || T < LeakAt) { LeakFrom = Now.Tank; LeakAt = T; LeakBy = Now.News.TankBy; }
	if (LeakFrom - Now.Tank >= 0.05f)
	{
		const FJson O = MakeShared<FJsonObject>(); O->SetNumberField(TEXT("lost_percent"), R1((LeakFrom - Now.Tank) * 100)); O->SetNumberField(TEXT("left_percent"), R1(Now.Tank * 100)); O->SetObjectField(TEXT("by"), More<FString>(Now.News.TankBy, LeakBy));
		Tell(TEXT("tank leaks"), O);
		LeakFrom = Now.Tank; LeakAt = T; LeakBy = Now.News.TankBy;
	}
}

void UPlayLog::WatchRules(const ARoundGame& R, const ABuggyPawn& Car)
{
	using namespace PlayLines;
	for (const FString& Broken : Rules.Check(R, Car, 1.f))
	{
		UE_LOG(LogTemp, Warning, TEXT("Rule broken: %s"), *Broken);
		const FJson O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("rule"), Broken); O->SetStringField(TEXT("problem"), FPaths::GetCleanFilename(FProblems::Report(R.GetWorld(), TEXT("Rule"), Broken)));
		Tell(TEXT("rule broken"), O);
	}
}

// ---------------------------------------------------------------- the F1 menu

void UPlayLog::Used(const FString& Page, const FString& Name, bool bRules)
{
	using namespace PlayLines;
	if (!bOpen || UsedLines.Contains(Page + Name)) return;
	UsedLines.Add(Page + Name);
	bCheats |= bRules;
	const FJson O = MakeShared<FJsonObject>();
	O->SetStringField(TEXT("page"), Page); O->SetStringField(TEXT("name"), Name); O->SetBoolField(TEXT("rules"), bRules);
	Tell(TEXT("f1"), O);
}

FString UPlayLog::Told() const
{
	using namespace PlayLines;
	if (!bOn) return TEXT("off");
	if (bOpen) return FString::Printf(TEXT("writing, wave %d%s"), Now.Wave, bCheats ? TEXT(", F1 changed the rules") : TEXT(""));
	return File.IsEmpty() ? FString(TEXT("none yet")) : Result + FString::Printf(TEXT(" in wave %d"), Now.Wave);
}

// ---------------------------------------------------------------- the file

TArray<TSharedPtr<FJsonValue>> UPlayLog::LastSeconds() const
{
	using namespace PlayLines;
	TArray<TSharedPtr<FJsonValue>> Out;
	for (const FSpot& S : Spots) Out.Add(MakeShared<FJsonValueArray>(TArray<TSharedPtr<FJsonValue>>{ N(FMath::RoundToDouble(S.T * 100) / 100), N(R1(S.At.X / 100)), N(R1(-S.At.Y / 100)), N(R1(S.At.Z / 100)), N(R1(S.Speed)), N(R1(S.Car)), N(R1(S.Tank)), MakeShared<FJsonValueString>(S.Does) }));
	return Out;
}

void UPlayLog::Line(const TSharedRef<FJsonObject>& What)
{
	using namespace PlayLines;
	FString Text;
	FJsonSerializer::Serialize(What, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Text));
	Waiting += Text + TEXT("\n");
	// Much too long for a round. Something went wrong, so better no file than a full disk.
	if (Waiting.Len() > 4000000) Waiting.Reset();
}

void UPlayLog::Flush()
{
	using namespace PlayLines;
	if (Waiting.IsEmpty()) return;
	// Only adds to the end, so a crash can't take anything that is already there.
	if (!FFileHelper::SaveStringToFile(Waiting, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &IFileManager::Get(), FILEWRITE_Append)) UE_LOG(LogTemp, Warning, TEXT("The round's log can't be written: %s"), *File);
	Waiting.Reset();
}
