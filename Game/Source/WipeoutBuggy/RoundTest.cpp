#include "RoundTest.h"
#include "PhonePace.h"
#include "SoundFile.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "DynamicRHI.h"
#include "EngineUtils.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "FreshBosses.h"
#include "MapActors.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Moments.h"
#include "RenderTimer.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "MergedTowers.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Surprises.h"
#include "KickerAct.h"
#include "MaxAct.h"
#include "ClamAct.h"
#include "ToppsAct.h"
#include "TowerActor.h"
#include "TunePanel.h"
#include "Engine/GameInstance.h"
#include "UnrealClient.h"

namespace
{
	const FName Types[4] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
	/** The first four keep their numbers, newer ones follow. */
	int32 KindOf(FName Name) { for (int32 i = 0; i < 4; ++i) if (Types[i] == Name) return i; return FMath::Clamp(FGameData::Get().TowerOrder.Find(Name), 0, 14); }
	double R1(double V) { return FMath::RoundToDouble(V * 10) / 10; }
	/** What was added to each since the last look. */
	TSharedPtr<FJsonObject> Since(const TMap<FString, float>& Is, TMap<FString, float> Was)
	{
		TSharedPtr<FJsonObject> Out = MakeShared<FJsonObject>();
		for (const TPair<FString, float>& X : Is) if (const float More = X.Value - Was.FindRef(X.Key); More > 0.05f) Out->SetNumberField(X.Key, R1(More));
		return Out;
	}

	/** What stays when a test goes on to a moment on another map, because that opens another level. */
	struct FRoundTrip { TArray<FString> Files; int32 Next = 0; TArray<TSharedPtr<FJsonValue>> Report, Moments; };
	FRoundTrip Trip;
}

ARoundTest::ARoundTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ARoundTest::Begin(const FString& Names)
{
	int32 Times = 1;
	FParse::Value(FCommandLine::Get(), TEXT("Rounds="), Times);
	FParse::Value(FCommandLine::Get(), TEXT("RoundTag="), Tag);
	FParse::Value(FCommandLine::Get(), TEXT("Surfers="), Surfers);
	FParse::Value(FCommandLine::Get(), TEXT("CrowdTowers="), CrowdTowers);
	FParse::Value(FCommandLine::Get(), TEXT("CrowdArms="), CrowdArms, false);
	FParse::Value(FCommandLine::Get(), TEXT("RoundShots="), ShotEvery);
	bMoments = FParse::Param(FCommandLine::Get(), TEXT("RoundMoments"));
	FParse::Value(FCommandLine::Get(), TEXT("Skill="), Skill);
	int32 Seed = 1;
	FParse::Value(FCommandLine::Get(), TEXT("Seed="), Seed);
	Dice.Initialize(int32(uint32(Seed) * 7919u));
	FParse::Value(FCommandLine::Get(), TEXT("FromWave="), FromWave);
	FParse::Value(FCommandLine::Get(), TEXT("Xp="), StartXp);
	FParse::Value(FCommandLine::Get(), TEXT("RoundSeconds="), MostSeconds);
	FString Video, FFmpeg;
	if (FParse::Value(FCommandLine::Get(), TEXT("RoundVideo="), Video) && FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), FFmpeg)) Tape.Start(Video, FFmpeg);
	TArray<FString> List;
	Names.ParseIntoArray(List, TEXT("+"));
	bPlaysOn = bMoments;
	if (FString Where; FParse::Value(FCommandLine::Get(), TEXT("RoundFrom="), Where) && List.Num())
	{
		if (Trip.Files.IsEmpty())
		{
			// One map after the other, and the one that's open first.
			TMap<FString, FString> MapOf;
			for (const FString& F : FMoments::Find(Where)) { const TSharedPtr<FJsonObject> Is = FMoments::Read(F); Trip.Files.Add(F); MapOf.Add(F, Is ? FMoments::MapOf(*Is).ToString() : FString()); }
			const FString Here = ADriveMap::NameOf(GetWorld()).ToString();
			Trip.Files.StableSort([&MapOf, &Here](const FString& A, const FString& B) { const FString& X = MapOf[A]; const FString& Y = MapOf[B]; return X != Y && (X == Here || (Y != Here && X < Y)); });
		}
		Files = Trip.Files; Report = Trip.Report; MomentRows = Trip.Moments;
		Index = Trip.Next - 1;
		for (int32 i = 0; i < Files.Num(); ++i) Plan.Add(List[0]);
		bMoments = true;
		FString View;
		FParse::Value(FCommandLine::Get(), TEXT("MomentView="), View);
		bFromCar = View != TEXT("above"); bFromAbove = View != TEXT("car");
	}
	else for (int32 i = 0; i < Times; ++i) Plan.Append(List);
	Rest = 1.5f;
}

void ARoundTest::StartRound()
{
	Now = Plan[Index];
	FNonstop::bRobots = false;
	Style = Now == TEXT("car") ? FStyle{ 12, 0.8f, 0.35f, 1.f, 7.f, 1.f } : Now == TEXT("tower") ? FStyle{ 35, 2.5f, 1.2f, 0.25f, 10.f, 0.22f } : FStyle{ 30, 2.f, 0.8f, 0.7f, 7.f };
	FParse::Value(FCommandLine::Get(), TEXT("ToCrowd="), Style.Crowd); // the harness has its own way to set it
	for (int32 i = 0; i < 4; ++i) { MainPath[i] = Dice.RandRange(0, 1); Like[i] = 0.5f + Dice.FRand(); }
	FRandomStream More(Dice.GetCurrentSeed() ^ 77); // so rounds with only the first four go on as they always did
	for (int32 i = 4; i < 15; ++i) { MainPath[i] = More.RandRange(0, 1); Like[i] = 0.5f + More.FRand(); }
	FString Given;
	if (Allowed.IsEmpty() && FParse::Value(FCommandLine::Get(), TEXT("Build="), Given)) { TArray<FString> L; Given.ParseIntoArray(L, TEXT("+")); for (const FString& S : L) Allowed.Add(FName(*S)); }
	if (Allowed.Num() && FParse::Value(FCommandLine::Get(), TEXT("Path="), Given)) MainPath[KindOf(Allowed[0])] = Given == TEXT("b");
	if (Allowed.Num()) Like[KindOf(Allowed[0])] = 2.f;
	NextRamp = 0.f; RampTower = INDEX_NONE; RampSide = 0; RampLeg = 0; RampTime = 0.f; FKicker::Jumps = 0; FTopps::Told = FToppsTold();
	Clock = NextShop = NextDecision = NextShot = StandTime = 0.f;
	Goal = RouteTo = FVector2f::ZeroVector; Angle = Orbit = HealthWas = StageAt = 0.f;
	SavedSite = INDEX_NONE; SavedType = NAME_None;
	SeenWave = Stands = KillsWas = WavePeak = ChestsWas = 0; Around.Reset(); AroundRest = 0.f; ToCrowd = FVector2f::ZeroVector;
	MiddleAt = BossAt = NextLeak = NextStuck = LeakSince = 0.f; LeakFrom = 1.f;
	MomentWave = StandsSeen = 0; ResetsSeen = Car->Recoveries; bBossSeen = bResultNext = false;
	Drove = Flew = Boosted = Drifted = Metres = 0.f;
	TankByWas.Reset(); CarByWas.Reset();
	TankTrail.Reset();
	WaveTankWas = 1.f;
	bGoal = bRepair = bCrowdOut = bDrifting = bBoosting = false;
	WaveRows.Reset(); Frames.Reset();
	// Cheats from somebody's F1 file make rounds that can't be compared with others, so robots play without them. The file stays as it is: a test never writes it.
	F1Lines.Reset();
	if (UTunePanel* F1 = GetGameInstance() ? GetGameInstance()->GetSubsystem<UTunePanel>() : nullptr)
	{
		for (const FName Key : { FName("EndlessHealth"), FName("EndlessBoost") })
			if (const FString Was = F1->PutBack(Key); !Was.IsEmpty()) { CheatsOff.AddUnique(Was); UE_LOG(LogTemp, Display, TEXT("RoundTest: the F1 file has '%s'. Off while robots play, the file stays as it is"), *Was); }
		for (const FTuneDifference& D : F1->Differences()) F1Lines.Add(D.Page + TEXT(": ") + D.Name + TEXT(" = ") + D.Text);
		if (F1Lines.Num()) UE_LOG(LogTemp, Display, TEXT("RoundTest: %d lines of the F1 menu differ from the game's own: %s"), F1Lines.Num(), *FString::Join(F1Lines, TEXT("; ")));
	}
	Round->bEndlessHealth = false;
	PhotoAt.Reset(); NextPhoto = Above = 0; Brought.Reset();
	if (Files.IsValidIndex(Index)) { if (!Bring(Files[Index])) return; }
	else
	{
		if (Index > 0) Round->Restart();
		if (FromWave > 1) Round->SkipTo(FromWave);
		if (StartXp > 0) Round->Xp = StartXp;
	}
	Taste.Reset(); Missed.Reset(); Headed.Reset(); Judged.Reset(); Misses = LostJump = LostTime = LostNever = 0; Supers.Reset(); CardLog.Reset(); GoalChest = -1;
	TWeakObjectPtr<ARoundTest> Self(this);
	Round->Loot()->Decide = [Self](const TArray<FOffer>& Offers) { return Self.IsValid() ? Self->PickLoot(Offers) : 0; };
	Round->Loot()->DecideMerge = [Self](const TArray<FName>& Asks)
	{
		if (ARoundTest* Me = Self.Get(); Me && Me->Round) Me->Supers.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s in wave %d"), *Asks[0].ToString(), Me->Round->Wave())));
		return Asks[0];
	};
	if (!Finder.IsReady()) for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) Finder.Measure(GetWorld(), It->PlayMin, It->PlayMax, It->WaterLevel, It->MaxWaterDepth);
	Route.Reset(); NextRoute = 0.f; FilmStop = 0;
	Car->bAutoDrive = true;
	bPlaying = true;
}

void ARoundTest::Tick(float Dt)
{
	Super::Tick(Dt);
	const bool bPaceBetween = FPhonePace::IsBetween();
	if (FPhonePace::IsPacing())
	{
		// Run in TG_PrePhysics on the first 120 Hz frame of each 60 Hz pair (before substep 1) so
		// robot sensing and input timing match 60 fps step-for-step, and hold AutoInput until the full frame latches it.
		if (bPaceBetween)
		{
			if (Car && Now != TEXT("idle")) Car->bPaceAutoHold = true;
			// If Finish() is due on this step, let the full frame trigger it so both physics substeps and the final fight tick match 60 fps before quit.
			if (!bPlaying && Rest <= 1.f / 60.f && Index + 1 >= Plan.Num()) return;
			if (bPaceStepped) return;
			bPaceStepped = true;
			Dt = 1.f / 60.f;
		}
		else
		{
			if (bPaceStepped) { bPaceStepped = false; return; }
			Dt = FPhonePace::StepDt();
		}
	}
	else
	{
		bPaceStepped = false;
	}
	if (!Round) if (const ARoundController* C = Cast<ARoundController>(GetWorld()->GetFirstPlayerController())) Round = C->GetRound();
	if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Round || !Car || !Round->Crowd()) return;
	// One picture per frame: a second request would replace the first.
	if (PicturesWaiting.Num() && !FScreenshotRequest::IsScreenshotRequested())
	{
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("RoundTests/shots") / PicturesWaiting[0], true, false);
		PicturesWaiting.RemoveAt(0);
	}
	if (!bPlaying)
	{
		Rest -= Dt;
		if (bResultNext && Rest < 3.f) { bResultNext = false; Moment(TEXT("result")); }
		if (Rest > 0.f) return;
		if (++Index >= Plan.Num()) { Finish(); return; }
		StartRound();
	}
	Clock += Dt;
	if (!Brought.IsEmpty())
	{
		// The world stands still while a chest is open, and pictures of that are fine too.
		if (!PhotosDone()) TakePhotos(GetWorld()->IsPaused() ? (float)FApp::GetDeltaTime() : Dt);
		else if (!bPlaysOn) { EndRound(TEXT("photographed")); return; }
		else if (Round->IsPicking())
		{
			ALootField* Loot = Round->Loot();
			if (Loot->Asks().IsEmpty() || Loot->Answer(Loot->Asks()[0])) { if (Loot->IsFullChest()) Loot->TakeFull(Loot->BestFull()); else Loot->Take(PickLoot(Loot->Offers())); }
		}
	}
	if (Tape.IsOn()) Tape.Frame(GetWorld());
	if (MostSeconds > 0.f && Clock > MostSeconds) { EndRound(TEXT("time is up")); return; }
	if (ShotEvery > 0.f && Clock >= NextShot)
	{
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("RoundTests/shots/%s_%d_%s_%06.1f.png"), *Tag, Index, *Now, Clock), true, false);
		// What a picture can't say by itself: how many are really around the car.
		const FVector C = Car->GetActorLocation();
		int32 Near = 0;
		for (const FSurfer& S : Round->Crowd()->Surfers) Near += !S.bDead && FVector2f::DistSquared(S.Flat(), FVector2f(C.X, C.Y)) < FMath::Square(4000.f);
		FString Carries;
		for (const FCarried& X : Round->Arms()->Load.Weapons) Carries += FString::Printf(TEXT(" %s-%d"), *X.Name.ToString(), X.Level);
		UE_LOG(LogTemp, Display, TEXT("RoundTest picture %s_%d_%s_%06.1f: wave %d, %d within 40 m, %d on the map, car %.0f, tank %.0f%%, carries%s"), *Tag, Index, *Now, Clock, Round->Wave(), Near, Round->Crowd()->Alive(), Round->CarHealth(), Round->TankShare() * 100, *Carries);
		NextShot = Clock + ShotEvery;
	}
	if (Now == TEXT("crowd")) { Crowd(Dt); return; }
	if (Now == TEXT("crowdhit")) { InTheCrowd(Dt); return; }
	if (Now == TEXT("f1")) { ClickMenu(Dt); return; }
	if (Now == TEXT("tour") || Now == TEXT("newbosses") || Now == TEXT("enemies") || Now == TEXT("cars") || Now == TEXT("drivers")) { Tour(Dt); return; }

	// From here on somebody really plays, with the same waves as a player gets. With -OwnWaves the next one still waits for the last surfer.
	static const bool bOwnWaves = FParse::Param(FCommandLine::Get(), TEXT("OwnWaves"));
	FNonstop::bRobots = !bOwnWaves; FNonstop::bByHand = bOwnWaves;
	if (GoalChest >= 0.) Headed.Add(GoalChest);
	for (const FChest& B : Round->Loot()->Chests())
	{
		if (!B.bLeaving || Judged.Contains(B.Born)) continue;
		Judged.Add(B.Born);
		++(Missed.Contains(B.Born) ? LostJump : Headed.Contains(B.Born) ? LostTime : LostNever);
	}
	const bool bFights = Round->GetPhase() == ERoundPhase::Fighting;
	if (bFights)
	{
		SeenWave = Round->Wave(); WavePeak = FMath::Max(WavePeak, Round->Crowd()->Alive());
		const FBuggyState& B = Car->GetState();
		if ((AroundRest += Dt) >= 0.5f)
		{
			TankTrail.Add(FVector2f(Clock, Round->TankShare()));
			const FVector C = Car->GetActorLocation();
			int32 N = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers) N += !S.bDead && FVector2f::DistSquared(S.Flat(), FVector2f(C.X, C.Y)) < FMath::Square(4000.f);
			FAround& A = Around.FindOrAdd(SeenWave);
			A.Seconds += AroundRest; A.Near += N * AroundRest; A.All += Round->Crowd()->Alive() * AroundRest; A.Peak = FMath::Max(A.Peak, N);
			A.Quiet = N < 10 ? A.Quiet + AroundRest : 0.f;
			A.Longest = FMath::Max(A.Longest, A.Quiet);
			if (N < 10) A.Empty += AroundRest;
			TMap<FIntPoint, int32> Cells; // 20 m each
			for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead) ++Cells.FindOrAdd(FIntPoint(FMath::FloorToInt(S.Flat().X / 2000.f), FMath::FloorToInt(S.Flat().Y / 2000.f)));
			int32 Most = 0; FIntPoint Where(0, 0);
			for (const TPair<FIntPoint, int32>& Cell : Cells)
			{
				int32 Sum = 0;
				for (int32 x = -1; x <= 1; ++x) for (int32 y = -1; y <= 1; ++y) if (const int32* More = Cells.Find(Cell.Key + FIntPoint(x, y))) Sum += *More;
				if (Sum > Most) { Most = Sum; Where = Cell.Key; }
			}
			A.Most += Most * AroundRest;
			if (Most) A.Away += FVector2f::Distance(FVector2f(C.X, C.Y), FVector2f(Where.X + 0.5f, Where.Y + 0.5f) * 2000.f) / 100.f * AroundRest;
			AroundRest = 0.f;
		}
		Drove += Dt; Metres += B.Velocity.Size2D() / 100.f * Dt;
		if (B.GroundedWheels == 0) Flew += Dt;
		if (B.bBoosting) Boosted += Dt;
		if (B.bDrifting) Drifted += Dt;
	}
	else if (SeenWave)
	{
		// A wave just ended: write down how it went.
		TSharedPtr<FJsonObject> W = MakeShared<FJsonObject>();
		W->SetNumberField(TEXT("wave"), SeenWave);
		W->SetNumberField(TEXT("seconds"), R1(Round->News.WaveSeconds));
		W->SetNumberField(TEXT("tank"), R1(Round->TankShare() * 100));
		W->SetNumberField(TEXT("car"), R1(Round->CarHealth()));
		W->SetNumberField(TEXT("xp"), Round->Xp);
		W->SetNumberField(TEXT("towers"), Round->AllTowers().Num());
		if (FParse::Param(FCommandLine::Get(), TEXT("CountIdle")) && Round->GetPhase() != ERoundPhase::Lost)
		{
			int32 Shown = 0, Idle = 0;
			for (const ATowerActor* T : Round->AllTowers()) if (T && !MergedTowers::Whole(*Round, *T))
			{
				++Shown;
				ATowerActor* Partner = nullptr; FMergeInfo Recipe;
				if (!MergedTowers::IsMerged(*T) && SRoundScreens::IdleAfterWave(*Round, *T) && !T->IsReady()
					&& !MergedTowers::Offered(*Round, *T, Partner, Recipe)) ++Idle;
			}
			W->SetNumberField(TEXT("figures"), Shown);
			W->SetNumberField(TEXT("idle"), Idle);
			UE_LOG(LogTemp, Display, TEXT("RoundTest: wave %d, %d of %d towers idle"), SeenWave, Idle, Shown);
		}
		W->SetNumberField(TEXT("kills"), Round->News.Kills - KillsWas);
		KillsWas = Round->News.Kills;
		W->SetNumberField(TEXT("peak"), WavePeak); WavePeak = 0;
		W->SetNumberField(TEXT("chests"), Round->Loot()->Opened - ChestsWas); ChestsWas = Round->Loot()->Opened;
		W->SetNumberField(TEXT("xp_earned"), R1(Round->News.XpEarned));
		W->SetObjectField(TEXT("tank_lost_by"), Since(Round->News.TankBy, TankByWas)); TankByWas = Round->News.TankBy;
		W->SetObjectField(TEXT("car_lost_by"), Since(Round->News.CarBy, CarByWas)); CarByWas = Round->News.CarBy;
		WaveRows.Add(MakeShared<FJsonValueObject>(W));
		SeenWave = 0;
	}
	if (bPlaysOn) WatchMoments();
	if (Round->IsOver() && PhotosDone()) { EndRound(Round->GetPhase() == ERoundPhase::Won ? TEXT("won") : Round->LostByCar() ? TEXT("car wrecked") : TEXT("tank burst")); return; }
	if (Clock > 200.f * FMath::Max(Round->WaveCount(), 15)) { EndRound(TEXT("took too long")); return; }

	const bool bPlays = Now != TEXT("idle"), bShops = bPlays && Now != TEXT("film") && PhotosDone();
	if (Round->GetPhase() == ERoundPhase::Ready)
	{
		if (bShops) Shop();
		// A breath between waves, as a player would take to look around and collect stars.
		if (!FNonstop::Runs(*Round) && Round->Crowd()->Clock() - Round->News.WaveCleared > 6.0 && Clock > 2.f) Round->StartWave();
	}
	else if (bShops && Clock >= NextShop) { NextShop = Clock + 14.f - 6.f * Skill; Shop(); }
	if (bPlays) Drive(Dt);
}

// ---------------------------------------------------------------- pictures of the moments worth looking at

/** Wants a picture of right now. Its name says where and when, the list in the report says the rest. */
void ARoundTest::Moment(const FString& What)
{
	if (!bMoments) return;
	const FVector At = Car->GetActorLocation();
	const FString File = FString::Printf(TEXT("%s_%d_%s_w%02d_%04ds_x%.0f_y%.0f_%s.png"), *Tag, Index, *Now, Round->Wave(), FMath::RoundToInt(Clock), At.X / 100, -At.Y / 100, *What);
	PicturesWaiting.Add(File);
	TSharedPtr<FJsonObject> M = MakeShared<FJsonObject>();
	M->SetStringField(TEXT("picture"), File); M->SetStringField(TEXT("what"), What); M->SetStringField(TEXT("map"), UGameplayStatics::GetCurrentLevelName(this)); M->SetNumberField(TEXT("round"), Index);
	M->SetNumberField(TEXT("wave"), Round->Wave()); M->SetNumberField(TEXT("seconds"), R1(Clock)); M->SetNumberField(TEXT("x"), R1(At.X / 100)); M->SetNumberField(TEXT("y"), R1(-At.Y / 100)); M->SetNumberField(TEXT("z"), R1(At.Z / 100));
	M->SetNumberField(TEXT("tank"), R1(Round->TankShare() * 100)); M->SetNumberField(TEXT("car"), R1(Round->CarHealth())); M->SetNumberField(TEXT("xp"), Round->Xp); M->SetNumberField(TEXT("surfers"), Round->Crowd()->Alive());
	TArray<TSharedPtr<FJsonValue>> Stand, Own;
	for (const ATowerActor* A : Round->AllTowers()) Stand.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d/%d"), *A->Info->Name.ToString(), A->Tier[0], A->Tier[1])));
	for (const FCarried& X : Round->Arms()->Load.Weapons) Own.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d"), *X.Name.ToString(), X.Level)));
	for (const FCarried& X : Round->Arms()->Load.Effects) Own.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d"), *X.Name.ToString(), X.Level)));
	M->SetArrayField(TEXT("towers"), Stand); M->SetArrayField(TEXT("carries"), Own);
	if (!Brought.IsEmpty()) M->SetStringField(TEXT("from"), FPaths::GetCleanFilename(Brought));
	// The same moment as a file beside the picture, so that anybody can go on from there.
	if (const TSharedPtr<FJsonObject> All = FMoments::Take(*Round, What); All && FMoments::Write(FPaths::ProjectSavedDir() / TEXT("RoundTests/shots") / FPaths::ChangeExtension(File, TEXT("json")), All.ToSharedRef())) M->SetStringField(TEXT("moment"), FPaths::ChangeExtension(File, TEXT("json")));
	MomentRows.Add(MakeShared<FJsonValueObject>(M));
}

bool ARoundTest::Bring(const FString& File)
{
	const auto Failed = [this, &File](const FString& Why)
	{
		TSharedPtr<FJsonObject> R = MakeShared<FJsonObject>();
		R->SetStringField(TEXT("from"), FPaths::GetCleanFilename(File)); R->SetStringField(TEXT("result"), TEXT("can't start: ") + Why);
		Report.Add(MakeShared<FJsonValueObject>(R));
		UE_LOG(LogTemp, Warning, TEXT("RoundTest: can't start %s, %s"), *File, *Why);
		Rest = 0.1f;
		return false;
	};
	const TSharedPtr<FJsonObject> Is = FMoments::Read(File);
	if (!Is) return Failed(TEXT("the file is missing or broken"));
	const FName Map = FMoments::MapOf(*Is);
	if (Map != Round->MapName())
	{
		if (!ADriveMap::Exists(Map)) return Failed(FString::Printf(TEXT("the map %s isn't in this version"), *Map.ToString()));
		// The test starts anew over there, with this file.
		Trip.Next = Index; Trip.Report = Report; Trip.Moments = MomentRows;
		if (!ADriveMap::Travel(GetWorld(), Map)) return Failed(FString::Printf(TEXT("the map %s doesn't open"), *Map.ToString()));
		Rest = 1000.f;
		return false;
	}
	if (FString Why; !FMoments::Start(*Round, Is.ToSharedRef(), Why)) return Failed(Why);
	Brought = File; PhotoOf = TEXT("moment"); PhotoClock = 0.f;
	// Somebody on the road already: look right away. A wave from its start needs a while until there is something to see.
	const TSharedPtr<FJsonObject>* M = nullptr;
	const TArray<TSharedPtr<FJsonValue>>* Who = nullptr;
	const bool bHas = Is->TryGetObjectField(TEXT("moment"), M) && M && *M;
	double After = bHas && (*M)->TryGetArrayField(TEXT("surfers"), Who) && Who && Who->Num() ? 1.5 : 25.0;
	if (bHas) { (*M)->TryGetNumberField(TEXT("after"), After); (*M)->TryGetStringField(TEXT("what"), PhotoOf); }
	for (TCHAR& C : PhotoOf.GetCharArray()) if (C && !FChar::IsAlnum(C)) C = TEXT('-'); // it becomes part of the file's name
	PhotoOf = PhotoOf.Left(40);
	if (FString Given; FParse::Value(FCommandLine::Get(), TEXT("MomentAfter="), Given)) { TArray<FString> L; Given.ParseIntoArray(L, TEXT("+")); for (const FString& S : L) PhotoAt.Add(FCString::Atof(*S)); PhotoAt.Sort(); }
	if (PhotoAt.IsEmpty()) PhotoAt.Add((float)After);
	return true;
}

void ARoundTest::TakePhotos(float Dt)
{
	PhotoClock += Dt;
	// First from behind the car. Then the camera needs a moment to get up there, and the picture is taken one frame after it was asked for.
	if (Above == 1 && PhotoClock >= AboveAt) { LookFromAbove(true); Above = 2; AboveAt = PhotoClock + 0.4f; }
	else if (Above == 2 && PhotoClock >= AboveAt) { Moment(PhotoOf + TEXT("-above")); Above = 3; AboveAt = PhotoClock + 0.3f; }
	else if (Above == 3 && PhotoClock >= AboveAt) { LookFromAbove(false); Above = 0; }
	if (Above || !PhotoAt.IsValidIndex(NextPhoto) || PhotoClock < PhotoAt[NextPhoto]) return;
	++NextPhoto;
	if (bFromCar) Moment(PhotoOf);
	if (bFromAbove) { Above = 1; AboveAt = PhotoClock + (bFromCar ? 0.3f : 0.f); }
}

void ARoundTest::LookFromAbove(bool bOn)
{
	ARoundController* C = Cast<ARoundController>(GetWorld()->GetFirstPlayerController());
	if (!C) return;
	if (!bOn) { C->Watch.Reset(); return; }
	// From the far side, so the tank is in the picture as well.
	const FVector At = Car->GetActorLocation(), Tank(Round->Map().Tank.X, Round->Map().Tank.Y, At.Z);
	const FVector Way = FVector::Dist2D(At, Tank) > 1500. ? (Tank - At).GetSafeNormal2D() : Car->GetActorForwardVector().GetSafeNormal2D();
	const FVector Eye = At - Way * 4200. + FVector(0, 0, 5200.);
	C->Watch = FTransform((At + Way * 1200. - Eye).Rotation(), Eye);
}

void ARoundTest::WatchMoments()
{
	const bool bFights = Round->GetPhase() == ERoundPhase::Fighting;
	if (bFights && Round->Wave() != MomentWave) { MomentWave = Round->Wave(); MiddleAt = Clock + 20.f; Moment(TEXT("wave")); }
	// The start of a wave shows what stands there, and the middle how it goes.
	if (MiddleAt > 0.f && Clock >= MiddleAt) { MiddleAt = 0.f; if (bFights) Moment(TEXT("middle")); }
	const bool bBoss = Round->Crowd()->Boss() != nullptr;
	if (bBoss && !bBossSeen) BossAt = Clock + 3.f;
	bBossSeen = bBoss;
	if (BossAt > 0.f && Clock >= BossAt) { BossAt = 0.f; Moment(TEXT("boss")); }
	// A lot of water gone within five seconds.
	const float Tank = Round->TankShare();
	if (Tank > LeakFrom || Clock >= LeakSince + 5.f) { LeakFrom = Tank; LeakSince = Clock; }
	if (LeakFrom - Tank > 0.08f && Clock >= NextLeak) { NextLeak = Clock + 15.f; LeakFrom = Tank; LeakSince = Clock; Moment(TEXT("leak")); }
	if (Stands != StandsSeen && Clock >= NextStuck) { NextStuck = Clock + 10.f; Moment(TEXT("stuck")); }
	StandsSeen = Stands;
	if (Car->Recoveries > ResetsSeen) Moment(TEXT("reset"));
	ResetsSeen = Car->Recoveries;
}

// ---------------------------------------------------------------- buying

bool ARoundTest::Waits(const ATowerActor& T) const
{
	// Let it save when it can pay the next step alone within about a wave, otherwise help it.
	const int32 Path = NextPath(T, false);
	return Path != INDEX_NONE && T.Missing(Path) > 0 && T.Missing(Path) <= FMath::Max(T.EarnedLastWave, T.Earned - T.EarnedAtWaveStart);
}

int32 ARoundTest::NextPath(const ATowerActor& T, bool bFree) const
{
	const int32 Main = MainPath[KindOf(T.Info->Name)], Other = 1 - Main;
	if (!bFree && T.Tier[Main] >= 3 && T.Tier[Other] < 2) return Other;
	if (T.CanUpgrade(Main)) return Main;
	return T.Tier[Other] < 2 && T.CanUpgrade(Other) ? Other : INDEX_NONE;
}

int32 ARoundTest::PickSite(FName Type)
{
	const TMap<FName, float> Stats = FGameData::Get().TowerStats(Type, 0, 0);
	const float Range = Stats.FindRef("Range");
	const TArray<FRoad>& Ways = Round->Map().Roads;
	const int32 Open = FMath::Min(Round->RoadsOpen(), Ways.Num());
	TArray<int32> Have; Have.Init(0, Ways.Num());
	for (const ATowerActor* T : Round->AllTowers()) for (int32 r = 0; r < Ways.Num(); ++r) Have[r] += T->Site->Near[r].X < 25.f;
	int32 Best = INDEX_NONE; float Top = 0.f;
	for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
	{
		if (Round->TowerAt(i) || !Round->Fits(i, Type)) continue;
		const FTowerSite& S = Round->Map().Sites[i];
		float V = 0.f;
		for (int32 r = 0; r < Open; ++r)
		{
			const FVector2f N = S.Near[r];
			if (N.X < Range) V += FMath::Sqrt(Range * Range - N.X * N.X) / Range * (0.5f + N.Y / Ways[r].Length()) / (0.6f + Have[r]);
		}
		if (Stats.Contains("PepRadius")) V = FMax::Worth(*Round, Round->Map().Sites[i].Where, Type); // he wants towers around him, not roads
		V *= 0.85f + 0.3f * Dice.FRand();
		if (V > Top) { Top = V; Best = i; }
	}
	return Best;
}

bool ARoundTest::Wants(int32& Site, FName& Type, ATowerActor*& Tower, int32& Path, int32& Cost)
{
	Site = INDEX_NONE; Tower = nullptr;
	const TArray<TObjectPtr<ATowerActor>>& All = Round->AllTowers();
	const float Pace = FMath::Min(1.f, 15.f / FMath::Max(Round->WaveCount(), 1)); // the plans are made for 15 waves, so with more of them each one counts less
	const float Goal2 = FMath::Min((float)Style.Towers, 1.f + (Round->Wave() + 1) * Style.PerWave * Pace);
	bool bBare = false;
	for (int32 r = 0; r < FMath::Min(Round->RoadsOpen(), Round->Map().Roads.Num()); ++r) bBare |= !All.ContainsByPredicate([r](const ATowerActor* T) { return T->Site->Near[r].X < 25.f; });
	if (All.Num() < Style.Towers && (All.Num() < Goal2 || bBare))
	{
		if (SavedSite == INDEX_NONE || Round->TowerAt(SavedSite))
		{
			// What this player likes best and doesn't have too many of yet. A giant fan is nobody's first tower.
			int32 N[15] = {}; for (const ATowerActor* T : All) ++N[KindOf(T->Info->Name)];
			TArray<TPair<float, FName>> Order;
			for (const FName K : Allowed.Num() ? Allowed : Round->TowerKinds()) { const int32 i = KindOf(K); Order.Emplace(Like[i] / (1 + N[i]) * (All.IsEmpty() && i == 2 ? 0.2f : 1.f), K); }
			Order.StableSort([](const TPair<float, FName>& A, const TPair<float, FName>& B) { return A.Key > B.Key; });
			// Max Volume is no use before others stand around him, so then it's the next one's turn. Otherwise nothing would ever get built.
			for (const TPair<float, FName>& One : Order) { SavedType = One.Value; SavedSite = PickSite(SavedType); if (SavedSite != INDEX_NONE) break; }
		}
		if (SavedSite != INDEX_NONE) { Site = SavedSite; Type = SavedType; Cost = FGameData::Get().Tower(Type)->BuildXp; return true; }
	}
	float Top = 0.f;
	for (ATowerActor* T : All)
	{
		if (T->IsKnockedOut() || T->bFree || Waits(*T)) continue;
		const int32 P = NextPath(*T, false);
		if (P == INDEX_NONE) continue;
		const float V = (0.4f + T->Earned / 400.f) * (1.f + 0.5f * T->Tier[P]) / FMath::Sqrt((float)T->Price(P)) * (0.7f + 0.6f * Dice.FRand());
		if (V > Top) { Top = V; Tower = T; Path = P; Cost = T->Missing(P); }
	}
	return Tower != nullptr;
}

void ARoundTest::Shop()
{
	for (int32 i = 0; i < 40; ++i)
	{
		for (ATowerActor* T : Round->AllTowers())
		{
			if (T->bFree) if (const int32 P = NextPath(*T, true); P != INDEX_NONE) Round->FreeUpgrade(*T, P);
			// What it saved is only good for its own upgrades, so there's nothing to think about.
			for (int32 P = NextPath(*T, false); P != INDEX_NONE && T->Missing(P) == 0 && Round->PayUpgrade(*T, P);) P = NextPath(*T, false);
			if (T->IsBroken()) Round->PayRepair(*T);
		}
		int32 Site, Path = 0, Cost = 0; FName Type; ATowerActor* T;
		if (!Wants(Site, Type, T, Path, Cost) || FClam::Purse(*Round) < Cost) return;
		if (Site != INDEX_NONE) { if (!Round->Build(Site, Type)) { SavedSite = INDEX_NONE; return; } SavedSite = INDEX_NONE; }
		else if (!Round->PayUpgrade(*T, Path)) return;
	}
}

// ---------------------------------------------------------------- driving

void ARoundTest::Decide()
{
	const FVector C = Car->GetActorLocation();
	const FVector2f Me(C.X, C.Y), Tank = Round->Map().Tank;
	const float V = 15.f, Hp = Round->CarHealth() / FMath::Max(Round->CarMax(), 1.f);
	if (Hp < 0.4f && FVector2f::Distance(Me, Tank) / 100.f / V >= Round->RepairWait() - 2.f) { bRepair = true; return; }
	const bool bHurt = Hp < 0.35f;
	const TArray<FSurfer>& All = Round->Crowd()->Surfers;
	bGoal = false; Orbit = 0.f; GoalChest = -1;
	if (Now == TEXT("film"))
	{
		// Down the road to the ship, then up and down again, right through everybody. Nothing here depends on the crowd.
		static const float Stops[] = { 0.55f, 0.1f, 0.4f, 0.12f, 0.5f, 0.2f, 0.6f, 0.3f, 0.7f, 0.4f };
		const FRoad& R = Round->Map().Roads[0];
		if (FVector2f::Distance(Me, R.At(Stops[FilmStop % UE_ARRAY_COUNT(Stops)] * R.Length())) < 900.f) ++FilmStop;
		const float Here = R.Closest(Me), Stop = Stops[FilmStop % UE_ARRAY_COUNT(Stops)] * R.Length();
		Goal = R.At(FMath::Clamp(Stop, Here - 28.f, Here + 28.f)); bGoal = true;
		return;
	}
	if (bHurt && Dice.FRand() < 0.4f + 0.6f * Skill)
	{
		// Nearly wrecked and the garage isn't ready: keep a distance until it is.
		float Far = -1.f;
		for (int32 i = 0; i < 6; ++i)
		{
			const float A = Dice.FRand() * 2.f * PI, Q = (30.f + 45.f * Dice.FRand()) * 100.f;
			const FVector2f P = Tank + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Q;
			float Near = 1e12f; for (const FSurfer& S : All) if (!S.bDead) Near = FMath::Min(Near, (float)FVector2f::DistSquared(S.Flat(), P));
			if (Near > Far) { Far = Near; Goal = P; bGoal = true; }
		}
		return;
	}
	float Top = 0.f, Danger = 0.f;
	const auto Offer = [&](float Score, const FVector2f& To, float Round2) { if (Score > Top) { Top = Score; Goal = To; Orbit = Round2; bGoal = true; GoalChest = -1; } };
	for (const FChest& B : Round->Loot()->Chests())
	{
		const float Eta = FVector::Dist2D(B.At, C) / 100.f / V;
		if (B.bLeaving || Missed.FindRef(B.Born) > Clock || Eta > Round->Loot()->SecondsLeft(B)) continue;
		const float Was = Top;
		Offer(Style.Chest * 3.f / (1.f + Eta / 8.f), FVector2f(B.At.X, B.At.Y), 0.f);
		if (Top > Was) GoalChest = B.Born;
	}
	// Dustin brings all XP at once, so he is worth a trip like a chest.
	if (const ASurprises* S = ASurprises::Of(Round); S && S->Dustin.IsWaiting())
		if (const float Eta = FVector::Dist2D(S->Dustin.Where(), C) / 100.f / V; Eta < S->Dustin.SecondsLeft()) Offer((Style.Chest + Style.Xp) * 2.f / (1.f + Eta / 10.f), FVector2f(S->Dustin.Where().X, S->Dustin.Where().Y), 0.f);
	if (const ASurprises* S = ASurprises::Of(Round); S)
		S->Little.Each([&](const FLittleDustins::FOne& O)
		{
			const float Eta = FVector::Dist2D(O.At, C) / 100.f / V;
			if (Eta < O.Left && FLittleDustins::Around(*Round, O.At) >= 8) Offer((Style.Chest + Style.Xp) * 1.3f / (1.f + Eta / 8.f), FVector2f(O.At.X, O.At.Y), 0.f);
		});
	// The front on every road, and of those who left the roads the front on each of eight sides of the tank.
	const int32 Lanes = Round->Map().Roads.Num();
	const auto Lane = [&](const FSurfer& S) { if (S.Mood != ESurferMood::Roam) return S.Road; const FVector2f D = S.Flat() - Tank; return Lanes + FMath::Clamp(FMath::FloorToInt((FMath::Atan2(D.Y, D.X) / PI + 1.f) * 4.f), 0, 7); };
	for (int32 r = 0; r < Lanes + 8; ++r)
	{
		// Metres done on a road, metres still to go without one.
		const bool bRoad = r < Lanes;
		float Front = bRoad ? -1.f : MAX_flt; for (const FSurfer& S : All) if (!S.bDead && Lane(S) == r) Front = bRoad ? FMath::Max(Front, S.Along) : FMath::Min(Front, S.Left);
		if (Front < 0.f || Front == MAX_flt) continue;
		FVector2f Sum = FVector2f::ZeroVector; int32 N = 0;
		for (const FSurfer& S : All) if (!S.bDead && Lane(S) == r && (bRoad ? S.Along > Front - 30.f : S.Left < Front + 30.f) && S.Mood != ESurferMood::Chase) { Sum += S.Flat(); ++N; }
		if (!N) continue;
		const FVector2f Mid = Sum / N;
		const float P = bRoad ? Front / Round->Map().Roads[r].Length() : 1.f - Front / 250.f, Late = P > 0.8f ? 3.f : P > 0.6f ? 1.6f : 1.f, Eta = FVector2f::Distance(Mid, Me) / 100.f / V;
		Danger = FMath::Max(Danger, Late * N / 20.f);
		const bool bBacked = Round->AllTowers().ContainsByPredicate([&](const ATowerActor* T) { return !T->IsKnockedOut() && FVector2f::Distance(FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y), Mid) < 3000.f; });
		const float Want = Style.Fight + (1.f - Style.Fight) * (P > 0.72f ? 1.3f : bBacked ? 0.7f : 0.05f);
		Offer(Want * Late * FMath::Min(3.f, 0.6f + N / 12.f) / (1.f + Eta / 12.f) * (bHurt ? 0.5f : 1.f), Mid, bHurt ? 13.f : Style.KeepAway);
	}
	// The biggest crowd, wherever it is, like a player who follows the arrow. The fronts above are only where somebody is about to arrive.
	if (Style.Crowd > 0.f && !bHurt)
	{
		FVector2f Next = FVector2f::ZeroVector;
		TMap<FIntPoint, TPair<FVector2f, int32>> Cells; // 40 m each
		for (const FSurfer& S : All) if (!S.bDead && S.Mood != ESurferMood::Chase) { TPair<FVector2f, int32>& Cell = Cells.FindOrAdd(FIntPoint(FMath::FloorToInt(S.Flat().X / 4000.f), FMath::FloorToInt(S.Flat().Y / 4000.f))); Cell.Key += S.Flat(); ++Cell.Value; }
		for (const TPair<FIntPoint, TPair<FVector2f, int32>>& Cell : Cells)
		{
			const int32 N = Cell.Value.Value;
			if (N < 20) continue;
			const FVector2f Mid = Cell.Value.Key / N;
			// Once on the way he goes through with it. Otherwise he'd turn around between two crowds until both are gone.
			const float Same = ToCrowd != FVector2f::ZeroVector && FVector2f::Distance(Mid, ToCrowd) < 7000.f ? 2.5f : 1.f, Was = Top;
			Offer(Same * Style.Crowd * Style.Fight * FMath::Min(4.f, N / 15.f) / (1.f + FVector2f::Distance(Mid, Me) / 100.f / V / 60.f), Mid, Style.KeepAway);
			if (Top > Was) Next = Mid;
		}
		ToCrowd = Next;
	}
	for (const FXpDrop& D : Round->Stars())
	{
		if (D.Fly >= 0.f || Dice.FRand() > 0.4f) continue;
		float Sum = 0.f; for (const FXpDrop& O : Round->Stars()) if (FVector::Dist2D(O.At, D.At) < 1500.f) Sum += O.Xp;
		const float Eta = FVector::Dist2D(D.At, C) / 100.f / V;
		Offer(Style.Xp * FMath::Min(3.f, Sum / 25.f) / (1.f + Eta / 6.f) / (1.f + Danger * 0.3f), FVector2f(D.At.X, D.At.Y), 0.f);
	}
	for (const ATowerActor* T : Round->AllTowers()) if (T->IsBroken() && FClam::Purse(*Round) < Round->RepairPrice(*T)) Offer(1.f, FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y) , 0.f);
}

FVector2f ARoundTest::Steer(const FVector2f& To, bool& bCorner, bool& bEnds)
{
	const FVector C = Car->GetActorLocation();
	bCorner = bEnds = false;
	// Under the tank the way out is one of its two doors. The nearest open spot can lie behind a wall of the garage, and a car sent there pushes against that wall.
	if (const FVector2f Tank = Round->Map().Tank, Off(C.X - Tank.X, C.Y - Tank.Y); FMath::Abs(Off.X) < 700.f && FMath::Abs(Off.Y) < 1500.f && Finder.Roofed(C))
	{
		const float Ahead = Car->GetActorForwardVector().Y, Door = FMath::Abs(Ahead) > 0.3f ? FMath::Sign(Ahead) : Off.Y >= 0.f ? 1.f : -1.f;
		Route.Reset();
		return FMath::Abs(Off.X) > 120.f ? FVector2f(Tank.X, C.Y + Door * 500.f) : Tank + FVector2f(0, Door * 2600.f);
	}
	if (FVector2f Out; Finder.Under(C, Out)) { Route.Reset(); return Out; }
	if (!Finder.IsReady() || Finder.Straight(C, FVector(To.X, To.Y, C.Z))) { Route.Reset(); return To; }
	if (Route.IsEmpty() || Clock >= NextRoute || FVector2f::Distance(To, RouteTo) > 800.f)
	{
		TArray<FVector2f> Towers;
		for (const ATowerActor* T : Round->AllTowers()) Towers.Add(FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y));
		Route = Finder.Find(C, To, Towers); RouteTo = To; NextRoute = Clock + 1.5f;
	}
	if (Route.IsEmpty()) return To;
	int32 Here = 0;
	for (int32 i = 1; i < Route.Num(); ++i) if (FVector::DistSquared2D(Route[i], C) < FVector::DistSquared2D(Route[Here], C)) Here = i;
	// The furthest point ahead that a straight line leads to.
	int32 Look = FMath::Min(Here + 2, Route.Num() - 1);
	for (int32 i = Look + 1; i < Route.Num() && i < Here + 18; ++i) if (Finder.Straight(C, Route[i])) Look = i;
	bCorner = Look + 1 < Route.Num();
	bEnds = FVector2f::Distance(FVector2f(Route.Last().X, Route.Last().Y), To) > 700.f && FVector::Dist2D(Route.Last(), C) < 900.f;
	if (bEnds && Route.Num() < 3) return To; // nothing leads out of here, so just try
	return FVector2f(Route[Look].X, Route[Look].Y);
}

void ARoundTest::Drive(float Dt)
{
	const FBuggyState& S = Car->GetState();
	const FVector C = Car->GetActorLocation();
	const FVector2f Me(C.X, C.Y), Tank = Round->Map().Tank;
	const float Speed = S.Velocity.Size2D() / 100.f;
	Angle += Dt * 1.6f;
	if (Clock >= NextDecision) { NextDecision = Clock + 1.1f - 0.7f * Skill; if (!bRepair) Decide(); }
	FBuggyInput In;
	FVector2f To = Goal; float Most = 21.f;
	bool bCorner = false, bEnds = false, bLined = false;
	const bool bDriftGun = Round->Arms() && Round->Arms()->Load.WeaponLevel("TornadoDrift") > 0;
	const bool bBoostGun = Round->Arms() && Round->Arms()->Load.WeaponLevel("FireTrail") > 0;
	const bool bPan = bBoostGun && Round->Arms()->Load.IsEvolved("FireTrail");
	const bool bOrbit = Orbit > 0.f && !bRepair && FVector2f::Distance(Goal, Me) < (Orbit + 16.f) * 100.f;
	if (bRepair)
	{
		if (Round->CarHealth() >= Round->CarMax() * 0.99f || (Round->RepairWait() > 3.f && Round->RepairProgress() <= 0.f)) bRepair = false;
		// Line up in front of the closer door first, then drive through.
		const float Door = Me.Y > Tank.Y ? 1.f : -1.f;
		bLined = FMath::Abs(Me.X - Tank.X) < 260.f && FMath::Abs(Me.Y - Tank.Y) < 3600.f;
		To = bLined ? Tank + FVector2f(0, -Door * 600.f) : Tank + FVector2f(0, Door * 2600.f);
		Most = bLined ? 9.f : FVector2f::Distance(Me, To) < 2500.f ? 8.f : 21.f;
	}
	else if (TakeRamp(In, Dt)) { bDrifting = bBoosting = false; Car->AutoInput = In; return; }
	else if (!bGoal) { bDrifting = bBoosting = false; Car->AutoInput = In; return; }
	else if (bOrbit)
	{
		// Circle smoothly around the crowd at a steady lead angle, so power-slides hold without cutting through the middle.
		const float R = FMath::Max(Orbit, (bDriftGun || bBoostGun) ? 8.5f : Orbit) * 100.f;
		const float Here = FMath::Atan2(Me.Y - Goal.Y, Me.X - Goal.X);
		To = Goal + FVector2f(FMath::Cos(Here + 1.05f), FMath::Sin(Here + 1.05f)) * R;
	}
	else if (Orbit > 0.f) To += FVector2f(FMath::Cos(Angle), FMath::Sin(Angle)) * Orbit * 100.f;
	const float Left = FVector2f::Distance(To, Me);
	if (!bLined) To = Steer(To, bCorner, bEnds);
	const FVector2f D = To - Me;
	if (bCorner) Most = FMath::Min(Most, 9.f + D.Size() * 0.006f);
	if (GoalChest >= 0. && !bRepair && (Left < 2400.f || bEnds))
	{
		// Roofs, cliffs and islands need a jump this driver can't do. As in the simulation it makes some of them and gives up on the others.
		const FChest* B = Round->Loot()->Chests().FindByPredicate([this](const FChest& X) { return X.Born == GoalChest; });
		if (!B) { GoalChest = -1; NextDecision = 0.f; }
		else if (bEnds || (B->bJump && FMath::Abs(B->At.Z - C.Z) > 260.f))
		{
			if (Dice.FRand() < 0.45f + 0.5f * Skill) Car->PlaceAt(B->At, FVector(D.X, D.Y, 0), 8.f, false); else { Missed.Add(GoalChest, Clock + 5.f); ++Misses; NextDecision = 0.f; }
			GoalChest = -1;
		}
	}
	const float Turn = FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)));
	if (Left < 250.f && Orbit <= 0.f && !bRepair) { bDrifting = bBoosting = false; Car->AutoInput = In; Car->AutoInput.Throttle = Speed > 3.f ? -0.5f : 0.f; return; }
	In.Steer = FMath::Clamp(Turn / 20.f, -1.f, 1.f);
	// Hold drifts through bends and crowd orbits to build boost (and trigger drift weapons), and burn boost cleanly with hysteresis.
	const bool bCanDrift = S.GroundedWheels > 2 && !bRepair && !bCorner;
	const bool bWantOrbitDrift = bOrbit && (bDriftGun || bBoostGun || S.Boost < 0.85f);
	if (bDrifting) bDrifting = bCanDrift && Speed > 6.5f && (FMath::Abs(Turn) > 12.f || bWantOrbitDrift);
	else bDrifting = bCanDrift && Speed > 8.5f && (FMath::Abs(Turn) > 35.f || (bWantOrbitDrift && FMath::Abs(Turn) > 14.f));
	const bool bCanBoost = !bRepair && !bCorner && S.GroundedWheels > 0 && S.Boost > 0.02f;
	if (!bCanBoost) bBoosting = false;
	else if (bBoosting) bBoosting = FMath::Abs(Turn) < (bBoostGun || bOrbit ? 75.f : 32.f);
	else if (bPan) bBoosting = S.Boost >= 0.65f && (bOrbit || (D.Size() > 1200.f && FMath::Abs(Turn) < 40.f));
	else if (bBoostGun) bBoosting = S.Boost >= 0.30f && (bOrbit || (D.Size() > 1200.f && FMath::Abs(Turn) < 40.f));
	else bBoosting = (S.Boost >= 0.35f && D.Size() > 1800.f && FMath::Abs(Turn) < 22.f) || (S.Boost >= 0.80f && !bOrbit && D.Size() > 1200.f && FMath::Abs(Turn) < 30.f);
	In.bDrift = bDrifting;
	In.bBoost = bBoosting;
	In.Throttle = (bDrifting || bBoosting) && FMath::Abs(Turn) < 115.f ? 1.f : Speed > Most + 1.f ? -0.6f : FMath::Abs(Turn) > 80.f && Speed > 13.f ? 0.1f : Speed < Most ? 1.f : 0.2f;
	if (S.GroundedWheels == 0) { In.Throttle = 0.f; In.bDrift = false; }
	StandTime = FMath::Abs(In.Throttle) > 0.5f && Speed < 1.f && Round->RepairProgress() <= 0.f ? StandTime + Dt : 0.f;
	if (StandTime > 1.f) { StandTime = 0.f; ++Stands; StandPlaces.Add(FString::Printf(TEXT("stood at %.0f, %.0f, touched %s, going to %.0f, %.0f"), C.X / 100, -C.Y / 100, *Car->Touched, To.X / 100, -To.Y / 100)); }
	Car->AutoInput = In;
}

/** A player who has Kicker uses her: when a ramp is close and there is somebody to land on, line up, drive over it and hold the gas for a flip. */
bool ARoundTest::TakeRamp(FBuggyInput& In, float Dt)
{
	const FVector C = Car->GetActorLocation();
	const FBuggyState& S = Car->GetState();
	if (!RampSide)
	{
		if (Clock < NextRamp || S.GroundedWheels < 3) return false;
		NextRamp = Clock + 1.f;
		RampTower = INDEX_NONE;
		for (int32 i = 0; i < Round->AllTowers().Num(); ++i)
		{
			const ATowerActor* T = Round->AllTowers()[i];
			if (T->Info->Name == "RampTower" && !T->IsKnockedOut() && FVector::Dist2D(T->GetActorLocation(), C) < 5500. && Round->Crowd()->Gather(FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y), 5000.f).Num() > 5) RampTower = i;
		}
		if (RampTower == INDEX_NONE || Dice.FRand() > 0.35f + 0.5f * Skill) return false;
		const FTransform At = Round->AllTowers()[RampTower]->GetActorTransform();
		RampSide = At.InverseTransformPositionNoScale(C).Y > 0. ? 1 : -1; RampLeg = 0; RampTime = 0.f;
	}
	const ATowerActor* T = Round->Tower(RampTower);
	RampTime += Dt;
	if (!T || T->IsKnockedOut() || RampTime > 16.f) { RampSide = 0; NextRamp = Clock + 8.f; return false; }
	const FTransform At(T->GetActorRotation(), T->GetActorLocation());
	const FVector L = At.InverseTransformPositionNoScale(C);
	In = FBuggyInput(); In.Throttle = 1.f;
	if (S.GroundedWheels == 0) { RampLeg = L.Y * RampSide < 300. ? 2 : RampLeg; return true; } // gas in the air is a front flip
	if (RampLeg == 2 || L.Y * RampSide < -900.) { RampSide = 0; NextRamp = Clock + 9.f; return false; }
	if (RampLeg == 0 && (FMath::Abs(L.X) < 500. && L.Y * RampSide > 1300. && L.Y * RampSide < 3400.)) RampLeg = 1;
	const FVector To = At.TransformPositionNoScale(RampLeg ? FVector(0, 0, 0) : FVector(0, RampSide * 2500., 0));
	bool bCorner = false, bEnds = false;
	const FVector2f Aim = RampLeg ? FVector2f(To.X, To.Y) : Steer(FVector2f(To.X, To.Y), bCorner, bEnds);
	const float Turn = FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(Aim.Y - C.Y, Aim.X - C.X))), Speed = S.Velocity.Size2D() / 100.f;
	In.Steer = FMath::Clamp(Turn / 20.f, -1.f, 1.f);
	if (FMath::Abs(Turn) > 40.f && Speed > 8.f) In.Throttle = -0.4f;
	In.bBoost = RampLeg == 1 && FMath::Abs(Turn) < 12.f;
	return true;
}

int32 ARoundTest::PickLoot(const TArray<FOffer>& Offers)
{
	// The taste of the player in sim/players.mjs: some things are more useful, everyone likes something else, and more levels at once are better.
	static const TMap<FName, float> Useful = { { "MoreAtOnce", 1.2f }, { "BiggerArea", 1.15f }, { "FasterFiring", 1.15f }, { "LongerLasting", 0.8f }, { "Bounce", 1.f }, { "CriticalHits", 1.f }, { "SpeedIsPower", 1.f }, { "AirTime", 0.85f }, { "GiantMode", 0.9f }, { "Lucky", 0.8f }, { "Magnet", 0.7f }, { "BigTank", 0.6f }, { "Armor", 0.75f }, { "ChainReaction", 1.f }, { "LastStand", 0.6f }, { "WetSocks", 0.9f }, { "Grudge", 1.f }, { "ShowOff", 0.9f }, { "Snacks", 0.8f }, { "CactusHug", 0.75f } };
	const FLoadout& L = Round->Arms()->Load;
	int32 Best = 0; float Top = -1.f;
	for (int32 i = 0; i < Offers.Num(); ++i)
	{
		const FOffer& O = Offers[i];
		float* Liked = Taste.Find(O.Name);
		if (!Liked) Liked = &Taste.Add(O.Name, 0.7f + 0.6f * Dice.FRand());
		const float Base = O.bEffect ? Useful.FindRef(O.Name) * (Now == TEXT("tower") && (O.Name == "Magnet" || O.Name == "Lucky" || O.Name == "Armor") ? 1.3f : 1.f) : O.From ? 1.1f + 0.08f * O.From : L.Weapons.Num() < 3 ? 1.25f : 0.8f;
		// Skilled players follow the hint on the sign.
		const float Hint = O.IsBig() ? 6.f : !O.LeadsTo.IsNone() && Skill > 0.6f ? 1.6f : 1.f;
		const float Score = Base * *Liked * (1.f + 0.45f * (O.To - O.From - 1)) * (0.85f + 0.3f * Dice.FRand()) * Hint;
		if (Score > Top) { Top = Score; Best = i; }
	}
	FString Cards;
	for (const FOffer& O : Offers) Cards += FString::Printf(TEXT("%s%s %d%s"), Cards.IsEmpty() ? TEXT("") : TEXT(", "), *O.Name.ToString(), O.To, *(FString(O.bEvolves ? TEXT(" evolves ") + O.Evolves.ToString() : FString()) + (O.bCompletes ? TEXT(" opens ") + O.LeadsTo.ToString() : FString())));
	CardLog.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("wave %d: %s | took %s"), Round->Wave(), *Cards, *Offers[Best].Name.ToString())));
	return Best;
}

// ---------------------------------------------------------------- the biggest crowd

void ARoundTest::Crowd(float Dt)
{
	if (!bCrowdOut)
	{
		bCrowdOut = true;
		Round->bEndlessHealth = true;
		Round->Xp = 100000;
		for (const int32 Odd : { 0, 1 }) for (int32 i = Odd; i < Round->Map().Sites.Num() && Round->AllTowers().Num() < CrowdTowers; i += 2)
			if (ATowerActor* T = Round->Build(i, Types[(i / 2) % 4])) for (int32 k = 0; k < 6; ++k) Round->PayUpgrade(*T, (i / 4) % 2);
		// For example PersonalWave+SharkPack+Seagulls, all at their highest level.
		TArray<FString> Arms;
		CrowdArms.ParseIntoArray(Arms, TEXT("+"));
		for (const FString& A : Arms) Round->Arms()->Load.Give(FName(*A), FLoadout::MostWeaponLevel(FName(*A)));
		if (Arms.Num()) Round->Arms()->Refresh();
	}
	// The last rush at its worst: everybody on the island at once, a third of them close to the camera. Whoever is beaten is replaced.
	const TArray<FRoad>& Ways = Round->Map().Roads;
	for (int32 i = Round->Crowd()->Alive(); i < Surfers; ++i)
	{
		const int32 r = i % Ways.Num();
		Round->Crowd()->Spawn("Surfer", r, Ways[r].Length() * (i % 3 ? Dice.FRandRange(0.2f, 0.9f) : Dice.FRandRange(0.72f, 0.95f)), Dice.FRandRange(-450.f, 450.f), 1.f, 1.f);
	}
	// Circle in the middle of the closest group, so the crowd fills the screen.
	bGoal = true;
	float Near = 1e12f;
	for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead) if (const float D = FVector2f::DistSquared(S.Flat(), Round->Map().Tank); D < Near) { Near = D; Goal = S.Flat(); }
	Orbit = 9.f; NextDecision = Clock + 10.f;
	Drive(Dt);
	if (Clock > 3.f) { Frames.Add(FApp::GetDeltaTime() * 1000.f); MoveMs += Round->Crowd()->MoveMs; DrawMs += Round->Crowd()->DrawMs;
		GameMs += FPlatformTime::ToMilliseconds(GGameThreadTime); RenderMs += FPlatformTime::ToMilliseconds(GRenderThreadTime); GpuMs += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
	}
	Round->Crowd()->MoveMs = Round->Crowd()->DrawMs = 0;
	if (Clock < 28.f) return;
	const double Each = 1.0 / FMath::Max(Frames.Num(), 1);
	UE_LOG(LogTemp, Display, TEXT("RoundTest crowd: per frame, moving everyone took %.2f ms and drawing them %.2f ms. Game thread %.2f ms, render thread %.2f ms, graphics card %.2f ms. %d weapons"), MoveMs * Each, DrawMs * Each, GameMs * Each, RenderMs * Each, GpuMs * Each, Round->Arms()->Load.Weapons.Num());
	MoveMs = DrawMs = GameMs = RenderMs = GpuMs = 0;
	Frames.Sort();
	const auto At = [&](float Q) { return Frames[FMath::Clamp(FMath::FloorToInt(Frames.Num() * Q), 0, Frames.Num() - 1)]; };
	UE_LOG(LogTemp, Display, TEXT("RoundTest crowd: %d alive, %d towers, median %.1f fps, slowest 1%% %.1f fps, worst frame %.1f ms"), Round->Crowd()->Alive(), Round->AllTowers().Num(), 1000.f / At(0.5f), 1000.f / At(0.99f), Frames.Last());
	TSharedPtr<FJsonObject> R = MakeShared<FJsonObject>();
	R->SetStringField(TEXT("style"), Now); R->SetNumberField(TEXT("alive"), Round->Crowd()->Alive());
	R->SetNumberField(TEXT("median_fps"), R1(1000.f / At(0.5f))); R->SetNumberField(TEXT("low_1_fps"), R1(1000.f / At(0.99f))); R->SetNumberField(TEXT("worst_ms"), R1(Frames.Last()));
	Report.Add(MakeShared<FJsonValueObject>(R));
	bPlaying = false; Rest = 1.f;
}

// ---------------------------------------------------------------- what a crowd does to the car

void ARoundTest::InTheCrowd(float Dt)
{
	const FRoad& R = Round->Map().Roads[1];
	const FVector C = Car->GetActorLocation();
	const float Along = R.Closest(FVector2f(C.X, C.Y)), Speed = Car->GetState().Velocity.Size2D() / 100.f;
	const auto Start = [&](float Share, int32 Many)
	{
		const float From = R.Length() * Share;
		const FVector2f P = R.At(From), F = R.Forward(From) * -1.f; // towards the ship, against the stream
		Car->PlaceAt(FVector(P.X, P.Y, C.Z + 300.f), FVector(F.X, F.Y, 0));
		HealthWas = Round->CarHealth(); StageAt = Clock;
		++TourStep; Stands = Many;
	};
	const auto Told = [&](const TCHAR* What) { UE_LOG(LogTemp, Display, TEXT("RoundTest crowdhit: %s cost %.0f of %.0f health in %.1f s"), What, HealthWas - Round->CarHealth(), Round->CarMax(), Clock - StageAt); };
	const FVector2f To = R.At(FMath::Max(Along - 16.f, 0.f)) - FVector2f(C.X, C.Y);
	FBuggyInput In;
	In.Steer = FMath::Clamp(FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))) / 20.f, -1.f, 1.f);
	In.Throttle = 1.f;
	const float Since = Clock - StageAt;
	switch (TourStep)
	{
	case 0: Round->StartWave(); Start(0.85f, 60); break; // with a wave running, the sign at the top stays small
	case 1: if (Since > 0.4f) { Round->DropSurfers(Stands); ++TourStep; } break;
	case 2: if (Since > 6.f || Along < R.Length() * 0.5f) { Told(TEXT("driving fast through 60 surfers")); Round->Crowd()->Clear(); Start(0.85f, 120); } break;
	case 3: if (Since > 0.4f) { Round->DropSurfers(Stands); ++TourStep; } break;
	case 4: if (Since > 3.6f) { ++TourStep; StageAt = Clock; HealthWas = Round->CarHealth(); } break;
	default:
		In = FBuggyInput(); In.bDrift = Speed > 0.5f; // the brake, and then nothing
		if (Since > 16.f || Round->IsOver()) { if (TourStep == 5) { Told(TEXT("standing in the middle of 120 surfers")); ++TourStep; StageAt = Clock - 16.f; } else if (Since > 18.5f) { bPlaying = false; Rest = 1.f; TourStep = 0; return; } }
	}
	Car->bAutoDrive = true;
	Car->AutoInput = In;
}

// ---------------------------------------------------------------- the F1 menu with the mouse

void ARoundTest::ClickMenu(float Dt)
{
	UTunePanel* F1 = GetGameInstance()->GetSubsystem<UTunePanel>();
	Car->bAutoDrive = true;
	Car->AutoInput = FBuggyInput();
	Car->AutoInput.Throttle = 0.5f; Car->AutoInput.Steer = 0.6f; // the game goes on behind it
	Round->bEndlessHealth = true;
	NextDecision += FApp::GetDeltaTime();
	if (NextDecision < 0.5f) return;
	NextDecision = 0.f;
	if (TourStep == 0) for (int32 i = 0; i < 3; ++i) { F1->PickSetup(i); UE_LOG(LogTemp, Display, TEXT("RoundTest f1 setup %d: distance %.2f, height %.2f, turn %.2f, view %.1f, widen %.2f"), i + 1, F1->Field("CamDistance"), F1->Field("CamHeight"), F1->Field("CamTurn"), F1->Field("CamFov"), F1->Field("CamWiden")); }
	const auto Take = [this](const FString& Name) { FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("RoundTests/shots/%s_%02d_%s.png"), *Tag, TourStep, *Name), true, false); };
	// Three beats per page: open it, click through it, take the picture.
	const int32 Which = TourStep / 3, Beat = TourStep % 3;
	if (Beat == 0 && F1->ShowPage(Which).IsEmpty()) { UE_LOG(LogTemp, Display, TEXT("RoundTest f1: %d pages, the car drove on at %.1f m/s"), Which, Car->GetState().Velocity.Size() / 100.f); bPlaying = false; Rest = 1.f; TourStep = 0; return; }
	if (Beat == 1) { FString Said; const bool bGood = F1->CheckMouse(Said); UE_LOG(LogTemp, Display, TEXT("RoundTest f1 %s: %s"), bGood ? TEXT("OK") : TEXT("WRONG"), *Said); }
	if (Beat == 2) Take(TEXT("f1"));
	++TourStep;
}

// ---------------------------------------------------------------- a look at every screen

void ARoundTest::Tour(float Dt)
{
	const ARoundController* C = Cast<ARoundController>(GetWorld()->GetFirstPlayerController());
	SRoundScreens* S = C ? C->Screens() : nullptr;
	if (!S) return;
	struct FStop { const TCHAR* Name; float Seconds; TFunction<void()> Do; };
	const auto Press = [S](const FKey& K) { S->Press(K); };
	const auto First = [this] { return Round->AllTowers().Num() ? Round->AllTowers()[0].Get() : nullptr; };
	// A tower on the closest square, the car a little back from it, and a crowd in between
	const auto Show = [this, C](int32 Kind, int32 A, int32 B)
	{
		Round->bEndlessHealth = true;
		if (const ATowerActor* T = Round->FreeTower(Types[Kind], A, B))
		{
			const FVector At = T->GetActorLocation(), Side = FRotator(0, 200, 0).Vector();
			Car->PlaceAt(At + Side * 3000., -Side);
			// Stand across from it, with its road in between
			const FVector Eye = At + FRotator(0, 160, 0).Vector() * 3300. + FVector(0, 0, 1700);
			const_cast<ARoundController*>(C)->Watch = FTransform((At + FVector(0, 0, 600) - Eye).Rotation(), Eye);
		}
		Round->DropSurfers(60);
	};
	TArray<FStop> Stops = {
		{ TEXT("ready"), 2.f, [] {} },
		{ TEXT("build_map"), 1.4f, [this] { Round->Xp = 4000; Round->SetBuilding(true); } },
		{ TEXT("build_pick"), 0.8f, [S] { S->Step({ 0, 1 }); } },
		{ TEXT("build_place"), 1.0f, [Press] { Press(EKeys::Enter); } },
		{ TEXT("built"), 1.0f, [Press] { Press(EKeys::Enter); } },
		{ TEXT("board"), 1.4f, [Press] { Press(EKeys::Enter); } },
		{ TEXT("board_step"), 0.7f, [S] { S->Step({ 0, 1 }); } },
		{ TEXT("board_bought"), 0.9f, [Press] { for (int32 i = 0; i < 3; ++i) Press(EKeys::Enter); } },
		{ TEXT("board_goal"), 0.9f, [Press, First] { if (ATowerActor* T = First()) T->Feed(40.f); Press(EKeys::G); } },
		{ TEXT("board_free"), 0.9f, [First] { if (ATowerActor* T = First()) T->bFree = true; } },
		{ TEXT("tier6"), 1.6f, [Press, First] { if (ATowerActor* T = First()) T->bFree = false; for (int32 i = 0; i < 3; ++i) Press(EKeys::Enter); } },
		{ TEXT("map_again"), 1.2f, [Press] { Press(EKeys::Escape); Press(EKeys::Escape); } },
		{ TEXT("wave_start"), 1.2f, [this] { Round->SetBuilding(false); Round->StartWave(); } },
		{ TEXT("surfers"), 0.4f, [this, C]
			{
				// Face to face with the first ones on their way
				const TArray<FSurfer>& All = Round->Crowd()->Surfers;
				if (All.IsEmpty()) return;
				const FSurfer& Surfer = All[0];
				const FVector F = FRotator(0, Surfer.Yaw, 0).Vector(), Eye = Surfer.Pos + F * 620. + FVector(-F.Y, F.X, 0) * 160. + FVector(0, 0, 190);
				const_cast<ARoundController*>(C)->Watch = FTransform((Surfer.Pos + FVector(0, 0, 90) - Eye).Rotation(), Eye);
			} },
		{ TEXT("fight"), 4.f, [this, C] { const_cast<ARoundController*>(C)->Watch.Reset(); Round->DropSurfers(50); } },
		{ TEXT("fight_wave_level3"), 1.0f, [this] { Round->SetWeaponLevel(3); Round->DropSurfers(50); } },
		{ TEXT("freezer"), 3.f, [Show] { Show(1, 5, 2); } },
		{ TEXT("cannon_flood"), 2.2f, [Show] { Show(0, 5, 2); } },
		{ TEXT("cannon_beam"), 2.2f, [Show] { Show(0, 2, 6); } },
		{ TEXT("fan"), 2.2f, [Show] { Show(2, 2, 0); } },
		{ TEXT("fan_tornado"), 4.f, [Show] { Show(2, 5, 2); } },
		{ TEXT("fan_circus"), 4.f, [Show] { Show(2, 2, 6); } },
		{ TEXT("lightning"), 2.1f, [Show] { Show(3, 2, 1); } },
		{ TEXT("lightning_storm"), 3.f, [Show] { Show(3, 6, 2); } },
		{ TEXT("lightning_battery"), 2.1f, [Show] { Show(3, 0, 6); } },
		{ TEXT("tank_worried"), 1.0f, [this, C] { const_cast<ARoundController*>(C)->Watch.Reset(); Round->bEndlessHealth = false; Round->HurtTank(Round->Rule("TankHealth") * 0.45f, Car->GetActorLocation()); } },
		{ TEXT("tank_crying"), 1.0f, [this] { Round->HurtTank(Round->Rule("TankHealth") * 0.3f, Car->GetActorLocation()); } },
		{ TEXT("lost_tank"), 4.f, [this] { Round->HurtTank(100000.f, Car->GetActorLocation()); } },
		{ TEXT("pause"), 1.f, [this] { Round->Restart(); Round->SetPaused(true); } },
		{ TEXT("won"), 5.5f, [this] { Round->Restart(); Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); } },
	};
	if (Now == TEXT("enemies"))
	{
		// One kind at a time, close by: on the way, when beaten, and a moment later.
		S->SetVisibility(EVisibility::Hidden);
		if (TourStep == 0)
		{
			// Out on the open road, looking at the ships, so everyone comes towards the camera and nothing big is in the way
			const FRoad& Way = Round->Map().Roads[0]; const float Half = Way.Length() * 0.36f;
			const FVector2f G = Way.At(Half), D = Way.Forward(Half);
			Car->PlaceAt(FVector(G.X, G.Y, Round->Crowd()->GroundHere(G) + 90.f), FVector(-D.X, -D.Y, 0));
		}
		Stops.Reset();
		const auto Look = [this, C](float Back, float Height)
		{
			// The one in front, from the front, so nobody stands in the way of the face
			const FSurfer* Lead = nullptr;
			for (const FSurfer& E : Round->Crowd()->Surfers) if (!E.bDead && (!Lead || E.Info->bBoss || (E.Along > Lead->Along && !Lead->Info->bBoss))) Lead = &E;
			if (Lead)
			{
				const FSurfer& E = *Lead;
				const FVector F = FRotator(0, E.Yaw + 28.f, 0).Vector(), Mid = E.Pos + FVector(0, 0, Height), Eye = Mid + F * Back + FVector(0, 0, Height * 0.4f);
				const_cast<ARoundController*>(C)->Watch = FTransform((Mid - Eye).Rotation(), Eye);
				return;
			}
		};
		struct FLook { const TCHAR* Name; FName Enemy; int32 Count; float Back, Height; };
		static const FLook Kinds[] = { { TEXT("small"), "SmallSurfer", 9, 650, 70 }, { TEXT("breaker"), "TowerBreaker", 3, 850, 130 }, { TEXT("hunter"), "CarHunter", 3, 900, 150 }, { TEXT("kite"), "KiteSurfer", 3, 1350, 190 }, { TEXT("carrier"), "CrowdCarrier", 2, 1100, 190 } };
		// -RoundKinds=WorriedMum+Sneak+Twins:1:2500:700 looks at these kinds instead: three of each, or the number after the name, then how far back and how high the camera is, in cm.
		// For a look at enemies whose models or movements changed. The older bosses' moves and the chase are left out then.
		static TArray<FString> KindNames; static TArray<FLook> KindsAsked;
		if (FString KindsText; KindsAsked.IsEmpty() && FParse::Value(FCommandLine::Get(), TEXT("RoundKinds="), KindsText))
		{
			TArray<FString> KindParts; KindsText.ParseIntoArray(KindParts, TEXT("+"));
			KindNames.Reserve(KindParts.Num()); // the looks point into these names, so they must never move
			for (const FString& KindPart : KindParts)
			{
				TArray<FString> KindBits; KindPart.ParseIntoArray(KindBits, TEXT(":"));
				if (KindBits.IsEmpty()) continue;
				const FString& KindName = KindNames.Add_GetRef(KindBits[0]);
				KindsAsked.Add({ *KindName, FName(*KindName), KindBits.Num() > 1 ? FCString::Atoi(*KindBits[1]) : 3, KindBits.Num() > 2 ? FCString::Atof(*KindBits[2]) : 900.f, KindBits.Num() > 3 ? FCString::Atof(*KindBits[3]) : 150.f });
			}
		}
		const FLook* KindsFirst = KindsAsked.Num() ? KindsAsked.GetData() : Kinds;
		const int32 KindsCount = KindsAsked.Num() ? KindsAsked.Num() : int32(UE_ARRAY_COUNT(Kinds));
		for (const FLook& K : MakeArrayView(KindsFirst, KindsCount))
		{
			Stops.Add({ K.Name, 1.3f, [this, K] { Round->bEndlessHealth = true; Round->Crowd()->Clear(); Round->DropSurfers(K.Count, K.Enemy); } });
			Stops.Add({ TEXT("close"), 0.35f, [Look, K] { Look(K.Back, K.Height); } });
			Stops.Add({ TEXT("attack"), 0.5f, [this, Look, K] { for (FSurfer& E : Round->Crowd()->Surfers) { E.StopUntil = Round->Crowd()->Clock() + 0.6; E.MoodTime = 0; } Look(K.Back, K.Height); } });
			Stops.Add({ TEXT("beaten"), 0.55f, [this, Look, K] { Look(K.Back * 1.25f, K.Height); for (FSurfer& E : Round->Crowd()->Surfers) Round->Crowd()->Hurt(E, 1e6f, FDamageFrom()); } });
			Stops.Add({ TEXT("after"), 0.75f, [] {} });
		}
		// The bosses: arriving, each big move, worn down, and beaten.
		const auto Move = [this, Look](EBossAct Act, float Back, float Height) { for (FSurfer& E : Round->Crowd()->Surfers) if (E.Info->bBoss && !E.bDead) { if (Act != EBossAct::None) Round->Crowd()->StartMove(E, Act); else { E.Boss.Act = Act; E.Boss.Time = 0.f; E.Boss.Count = 0; } } Look(Back, Height); };
		const auto Worn = [this, Look](float Share, float Back, float Height) { for (FSurfer& E : Round->Crowd()->Surfers) if (E.Info->bBoss && !E.bDead) { E.Health = E.MaxHealth * Share; E.Flash = 0.f; } Look(Back, Height); };
		struct FBossLook { const TCHAR* Names[7]; FName Enemy; float Back, Height; EBossAct First, Second; float FirstAt, SecondAt; };
		static const FBossLook All[] = { { { TEXT("van_arrives"), TEXT("van_drives"), TEXT("van_doors"), TEXT("van_ram"), TEXT("van_worn"), TEXT("van_beaten"), TEXT("van_after") }, "SurfVan", 2350, 520, EBossAct::DoorsOpen, EBossAct::Warn, 1.9f, 1.1f },
			{ { TEXT("tiny_arrives"), TEXT("tiny_walks"), TEXT("tiny_shield"), TEXT("tiny_smash"), TEXT("tiny_worn"), TEXT("tiny_beaten"), TEXT("tiny_after") }, "BoardGiant", 2700, 720, EBossAct::Shield, EBossAct::Smash, 1.9f, 1.56f },
			{ { TEXT("captain_arrives"), TEXT("captain_flies"), TEXT("captain_down"), TEXT("captain_swoop"), TEXT("captain_worn"), TEXT("captain_beaten"), TEXT("captain_after") }, "KiteCaptain", 2500, 800, EBossAct::Fall, EBossAct::Smash, 3.4f, 1.45f },
			{ { TEXT("shark_arrives"), TEXT("shark_swims"), TEXT("shark_dives"), TEXT("shark_bites"), TEXT("shark_worn"), TEXT("shark_beaten"), TEXT("shark_after") }, "SharkRider", 2500, 720, EBossAct::Dive, EBossAct::Smash, 1.9f, 1.05f },
			{ { TEXT("king_arrives"), TEXT("king_rides"), TEXT("king_wave"), TEXT("king_hits"), TEXT("king_worn"), TEXT("king_beaten"), TEXT("king_after") }, "SurferKing", 3400, 1100, EBossAct::BigWave, EBossAct::Smash, 2.7f, 0.9f } };
		if (KindsAsked.IsEmpty()) for (const FBossLook& B : All)
		{
			Stops.Add({ B.Names[0], 0.7f, [this, B] { const_cast<ARoundController*>(Cast<ARoundController>(GetWorld()->GetFirstPlayerController()))->Watch.Reset(); Round->bEndlessHealth = true; Round->Crowd()->Clear(); Round->DropSurfers(1, B.Enemy); } });
			Stops.Add({ B.Names[1], 0.5f, [Move, B] { Move(EBossAct::None, B.Back, B.Height); } });
			Stops.Add({ B.Names[2], B.FirstAt, [Move, B] { Move(B.First, B.Back, B.Height); } });
			Stops.Add({ B.Names[3], B.SecondAt, [Move, B] { Move(B.Second, B.Back, B.Height); } });
			Stops.Add({ B.Names[4], 0.5f, [Move, Worn, B] { Move(EBossAct::None, B.Back, B.Height); Worn(0.2f, B.Back, B.Height); } });
			Stops.Add({ B.Names[5], 1.6f, [this, Look, B] { Look(B.Back, B.Height); for (FSurfer& E : Round->Crowd()->Surfers) if (E.Info->bBoss) Round->Crowd()->Hurt(E, 1e7f, FDamageFrom()); } });
			Stops.Add({ B.Names[6], 1.8f, [] {} });
		}
		if (KindsAsked.IsEmpty()) Stops.Add({ TEXT("chase"), 3.2f, [this, C] { const_cast<ARoundController*>(C)->Watch.Reset(); Round->Crowd()->Clear(); Round->DropSurfers(6, "CarHunter"); Round->DropSurfers(8, "KiteSurfer"); Round->DropSurfers(3, "TowerBreaker"); Round->DropSurfers(3, "CrowdCarrier"); Round->DropSurfers(40); } });
		if (KindsAsked.IsEmpty()) Stops.Add({ TEXT("chase_later"), 2.5f, [] {} });
	}
#if defined(WB_FRESH_BOSSES)
	if (Now == TEXT("newbosses"))
	{
		// The five of the new maps, one after the other: arriving, every move of theirs, worn down, and beaten.
		S->SetVisibility(EVisibility::Hidden);
		if (TourStep == 0)
		{
			const FRoad& Way = Round->Map().Roads[0]; const float Half = Way.Length() * 0.36f;
			const FVector2f G = Way.At(Half), D = Way.Forward(Half);
			Car->PlaceAt(FVector(G.X, G.Y, Round->Crowd()->GroundHere(G) + 90.f), FVector(-D.X, -D.Y, 0));
		}
		Stops.Reset();
		struct FFresh { const TCHAR* Short; EFreshBoss Who; float Back, Height; TArray<TPair<const TCHAR*, float>> Moves; };
		static const TArray<FFresh> Five = {
			{ TEXT("thermidor"), EFreshBoss::Lobster, 3000, 650, { { TEXT("Snip"), 1.1f }, { TEXT("Butter"), 1.6f }, { TEXT("Ring"), 1.6f }, { TEXT("Tip"), 1.6f } } }, { TEXT("brenda"), EFreshBoss::Hen, 3000, 700, { { TEXT("Lay"), 1.4f }, { TEXT("Peck"), 1.0f }, { TEXT("Flap"), 1.2f }, { TEXT("Stare_In"), 1.6f }, { TEXT("Lifted"), 2.0f } } },
			{ TEXT("baggage"), EFreshBoss::Baggage, 2900, 600, { { TEXT("Check_In"), 1.6f }, { TEXT("Timber"), 1.8f } } }, { TEXT("klaus"), EFreshBoss::Clock, 3300, 800, { { TEXT("Door"), 1.8f }, { TEXT("Boot"), 1.1f }, { TEXT("Backfire"), 1.4f }, { TEXT("Midnight"), 2.2f } } }, { TEXT("gouda"), EFreshBoss::Mouse, 3700, 800, { { TEXT("Inhale"), 2.2f }, { TEXT("Flat"), 1.4f }, { TEXT("Belly_In"), 1.8f } } } };
		static TArray<FString> Said; // the stops only keep a pointer
		Said.Reset(); Said.Reserve(100);
		const auto Say = [](const TCHAR* Short, const TCHAR* What) { Said.Add(FString(Short) + TEXT("_") + What); return *Said.Last(); };
		for (const FFresh& B : Five)
		{
			const auto Look = [this, C, Back = B.Back, Height = B.Height]
			{
				for (const FSurfer& E : Round->Crowd()->Surfers) if (E.Info->bBoss && !E.bDead)
				{
					const FVector F = FRotator(0, E.Yaw + 28.f, 0).Vector(), Mid = E.Pos + FVector(0, 0, Height), Eye = Mid + F * Back + FVector(0, 0, Height * 0.4f);
					const_cast<ARoundController*>(C)->Watch = FTransform((Mid - Eye).Rotation(), Eye);
					return;
				}
			};
			const auto Down = [this, Look, Who = B.Who](float Share) { if (FFreshBosses* F = FFreshBosses::Get()) F->WearDown(Who, Share); Look(); };
			Stops.Add({ Say(B.Short, TEXT("arrives")), 1.2f, [this, Look, Who = B.Who] { Round->bEndlessHealth = true; Round->Crowd()->Clear(); Round->DropSurfers(1, FFreshBosses::NameOf(Who)); Look(); } });
			Stops.Add({ Say(B.Short, TEXT("walks")), 2.6f, [Look] { Look(); } });
			for (const TPair<const TCHAR*, float>& M : B.Moves)
			{
				Stops.Add({ Say(B.Short, M.Key), M.Value, [Look, Who = B.Who, Move = FName(M.Key)] { if (FFreshBosses* F = FFreshBosses::Get()) F->Ask(Who, Move); Look(); } });
				Stops.Add({ Say(B.Short, *(FString(M.Key) + TEXT("_later"))), 1.6f, [Look] { Look(); } });
			}
			Stops.Add({ Say(B.Short, TEXT("worn")), 3.f, [Down] { Down(.45f); } });
			Stops.Add({ Say(B.Short, TEXT("nearly_beaten")), 3.f, [Down] { Down(.15f); } });
			Stops.Add({ Say(B.Short, TEXT("beaten")), 1.6f, [this, Look] { Look(); for (FSurfer& E : Round->Crowd()->Surfers) if (E.Info->bBoss) Round->Crowd()->Hurt(E, 1e7f, FDamageFrom()); } });
			Stops.Add({ Say(B.Short, TEXT("after")), 2.4f, [] {} });
		}
	}
#endif
	if (Now == TEXT("cars") || Now == TEXT("drivers"))
	{
		Stops.Reset();
		S->SetVisibility(EVisibility::Hidden);
		Round->bEndlessHealth = true;
		const auto Put = [this]
		{
			const FRoad& Way = Round->Map().Roads[0]; const float Half = Way.Length() * 0.36f;
			const FVector2f G = Way.At(Half), D = Way.Forward(Half);
			Car->PlaceAt(FVector(G.X, G.Y, Round->Crowd()->GroundHere(G) + 90.f), FVector(D.X, D.Y, 0));
		};
		const auto Keys = [this](float Gas, float Steer, bool bDrift = false) { TourKeys = FBuggyInput(); TourKeys.Throttle = Gas; TourKeys.Steer = Steer; TourKeys.bDrift = bDrift; };
		static TArray<FString> Names; Names.Reset(); // the stops only keep a pointer
		const TArray<FName> List = FCarModel::Ready();
		Names.Reserve(List.Num() * 7);
		if (Now == TEXT("drivers"))
		{
			// Everybody in every car, from close to the front.
			Names.Reserve(List.Num() * FGameData::Get().Table("drivers").Rows.Num());
			for (const FName C1 : List) for (const FDataRow& D : FGameData::Get().Table("drivers").Rows)
			{
				const FName Who(*D.Cells[0]);
				Names.Add(C1.ToString() + TEXT("_") + Who.ToString());
				const float Far = FMath::Max(FCarModel::Of(C1).Box.X * 1.35f, 230.f);
				Stops.Add({ *Names.Last(), 0.9f, [this, Put, Keys, C1, Who, Far] { Car->DriveThis(C1); Car->SetDriver(Who); Put(); Keys(0, 0); Beside = FVector(Far * 0.75f, Far * 0.62f, Far * 0.62f); } });
			}
		}
		else for (const FName C1 : List)
		{
			const float Far = FCarModel::Of(C1).Box.X * 2.9f;
			const auto Add = [&](const TCHAR* What, float Seconds, TFunction<void()> Do) { Names.Add(C1.ToString() + TEXT("_") + What); Stops.Add({ *Names.Last(), Seconds, MoveTemp(Do) }); };
			Add(TEXT("side"), 1.6f, [this, Put, Keys, C1, Far] { Car->DriveThis(C1); Put(); Keys(0, 0); Beside = FVector(Far * 0.12f, -Far, Far * 0.22f); });
			Add(TEXT("front"), 0.3f, [this, Far] { Beside = FVector(Far * 0.85f, Far * 0.55f, Far * 0.3f); });
			Add(TEXT("turn"), 2.6f, [this, Keys, Far] { Keys(1, 0.8f); Beside = FVector(-Far * 0.95f, -Far * 0.25f, Far * 0.42f); });
			Add(TEXT("jump"), 0.75f, [this, Put, Keys, Far] { Put(); Keys(0.2f, 0); Car->Toss(Car->GetActorForwardVector() * 1500.0 + FVector(0, 0, 900)); Beside = FVector(Far * 0.1f, -Far, Far * 0.05f); });
			Add(TEXT("landing"), 1.12f, [] {});
			Add(TEXT("driver"), 2.2f, [this, Put, Keys, C] { Put(); Keys(1, 0); Beside = FVector::ZeroVector; const_cast<ARoundController*>(C)->Watch.Reset(); });
			Add(TEXT("drift"), 1.6f, [Keys] { Keys(1, -1, true); });
		}
		if (!Beside.IsZero())
		{
			const FVector At = Car->GetActorLocation(), Eye = At + FRotator(0, Car->GetActorRotation().Yaw, 0).RotateVector(Beside);
			const_cast<ARoundController*>(C)->Watch = FTransform((At - Eye).Rotation(), Eye);
		}
	}
	Car->bAutoDrive = true;
	Car->AutoInput = Now == TEXT("cars") || Now == TEXT("drivers") ? TourKeys : FBuggyInput();
	if (TourStep >= Stops.Num() * 2) { bPlaying = false; Rest = 1.f; TourStep = 0; return; }
	// Two beats per stop: do it, and after its time take the picture.
	const FStop& Stop = Stops[TourStep / 2];
	if (TourStep % 2 == 0) { Stop.Do(); ++TourStep; NextDecision = 0.f; return; }
	NextDecision += FApp::GetDeltaTime();
	if (NextDecision < Stop.Seconds) return;
	FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("RoundTests/shots/%s_%02d_%s.png"), *Tag, TourStep / 2, Stop.Name), true, false);
	++TourStep;
}

// ---------------------------------------------------------------- results

void ARoundTest::EndRound(const TCHAR* Why)
{
	const FRoundNews& N = Round->News;
	TSharedPtr<FJsonObject> R = MakeShared<FJsonObject>();
	R->SetStringField(TEXT("style"), Now);
	if (!Brought.IsEmpty()) R->SetStringField(TEXT("from"), FPaths::GetCleanFilename(Brought));
	R->SetStringField(TEXT("map"), Round->MapName().ToString());
	R->SetStringField(TEXT("difficulty"), Round->DifficultyInfo().DisplayName);
	R->SetNumberField(TEXT("car_stage"), Round->Stage()); R->SetNumberField(TEXT("car_max"), Round->CarMax());
	R->SetStringField(TEXT("result"), Why);
	R->SetNumberField(TEXT("wave"), Round->Wave());
	R->SetNumberField(TEXT("seconds"), R1(N.RoundSeconds));
	R->SetNumberField(TEXT("tank"), R1(Round->TankShare() * 100));
	R->SetNumberField(TEXT("car"), R1(Round->CarHealth()));
	R->SetNumberField(TEXT("kills"), N.Kills);
	R->SetNumberField(TEXT("peak"), N.Peak);
	// Every line of the F1 menu that differed from the game's own value while this round ran, and the cheats this run switched off before it.
	const auto Texts = [](const TArray<FString>& L) { TArray<TSharedPtr<FJsonValue>> Out; for (const FString& S : L) Out.Add(MakeShared<FJsonValueString>(S)); return Out; };
	R->SetArrayField(TEXT("f1"), Texts(F1Lines)); R->SetArrayField(TEXT("f1_off"), Texts(CheatsOff));
	TArray<TSharedPtr<FJsonValue>> Crowded; // wave, seconds, surfers within 40 m, share of the time with fewer than 10 of them, everybody on the map, the biggest crowd in a square of 60 m, how far away it is, the most within 40 m at one moment and longest spell below 10 in seconds
	for (const TPair<int32, FAround>& A : Around)
	{
		TArray<TSharedPtr<FJsonValue>> Line;
		const float S = FMath::Max(A.Value.Seconds, 0.1f);
		for (const double V : { (double)A.Key, R1(A.Value.Seconds), R1(A.Value.Near / S), R1(A.Value.Empty / S * 100.f), R1(A.Value.All / S), R1(A.Value.Most / S), R1(A.Value.Away / S), (double)A.Value.Peak, R1(A.Value.Longest) }) Line.Add(MakeShared<FJsonValueNumber>(V));
		Crowded.Add(MakeShared<FJsonValueArray>(Line));
	}
	R->SetArrayField(TEXT("around"), Crowded);
	R->SetNumberField(TEXT("car_damage"), R1(N.CarDamage));
	R->SetNumberField(TEXT("tower_damage"), R1(N.TowerDamage));
	R->SetNumberField(TEXT("item_damage"), R1(N.ItemDamage));
	R->SetNumberField(TEXT("car_lost"), R1(N.CarLost));
	R->SetNumberField(TEXT("tank_lost"), R1(N.TankLost));
	// The quickest that half a full tank went: whether there was time to drive back. 0 if it never lost that much.
	TankTrail.Add(FVector2f(Clock, Round->TankShare()));
	float Half = 0.f;
	for (int32 i = 0, j = 0; j < TankTrail.Num(); ++j)
	{
		while (i + 1 < j && TankTrail[i + 1].Y - TankTrail[j].Y >= 0.5f) ++i;
		if (const float Took = TankTrail[j].X - TankTrail[i].X; TankTrail[i].Y - TankTrail[j].Y >= 0.5f && (Half <= 0.f || Took < Half)) Half = Took;
	}
	R->SetNumberField(TEXT("tank_half_seconds"), R1(Half));
	R->SetObjectField(TEXT("tank_lost_by"), Since(N.TankBy, {})); R->SetObjectField(TEXT("car_lost_by"), Since(N.CarBy, {}));
	const float Share = 100.f / FMath::Max(Drove, 1.f);
	R->SetNumberField(TEXT("speed"), R1(Metres / FMath::Max(Drove, 1.f))); R->SetNumberField(TEXT("air_percent"), R1(Flew * Share)); R->SetNumberField(TEXT("boost_percent"), R1(Boosted * Share)); R->SetNumberField(TEXT("drift_percent"), R1(Drifted * Share));
	R->SetNumberField(TEXT("xp_earned"), R1(N.XpEarned));
	R->SetNumberField(TEXT("repairs"), N.Repairs);
	R->SetNumberField(TEXT("paid"), N.Paid);
	R->SetNumberField(TEXT("free"), N.Free);
	R->SetNumberField(TEXT("knocked_out"), N.KnockedOut);
	R->SetNumberField(TEXT("stood_still"), Stands);
	R->SetNumberField(TEXT("resets"), Car->Recoveries);
	TArray<TSharedPtr<FJsonValue>> T;
	for (const ATowerActor* A : Round->AllTowers()) T.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d/%d"), *A->Info->Name.ToString(), A->Tier[0], A->Tier[1])));
	R->SetArrayField(TEXT("towers"), T);
	R->SetNumberField(TEXT("ramp_jumps"), FKicker::Jumps); R->SetNumberField(TEXT("flips_landed"), N.TricksLanded);
	R->SetNumberField(TEXT("chests"), Round->Loot()->Opened); R->SetNumberField(TEXT("chests_seen"), Round->Loot()->Seen); R->SetNumberField(TEXT("missed_jumps"), Misses);
	R->SetNumberField(TEXT("chests_lost_to_jumps"), LostJump); R->SetNumberField(TEXT("chests_lost_to_time"), LostTime); R->SetNumberField(TEXT("chests_never_tried"), LostNever);
	TArray<TSharedPtr<FJsonValue>> Picks, Own;
	for (const FString& P : Round->Loot()->Picks) Picks.Add(MakeShared<FJsonValueString>(P));
	for (const FCarried& X : Round->Arms()->Load.Weapons) Own.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d"), *X.Name.ToString(), X.Level)));
	for (const FCarried& X : Round->Arms()->Load.Effects) Own.Add(MakeShared<FJsonValueString>(FString::Printf(TEXT("%s %d"), *X.Name.ToString(), X.Level)));
	TSharedPtr<FJsonObject> By = MakeShared<FJsonObject>();
	for (const TPair<FName, float>& X : Round->Arms()->Dealt) By->SetNumberField(X.Key.ToString(), FMath::RoundToInt(X.Value));
	R->SetArrayField(TEXT("picks"), Picks); R->SetArrayField(TEXT("carries"), Own); R->SetArrayField(TEXT("supers"), Supers); R->SetArrayField(TEXT("cards"), CardLog); R->SetObjectField(TEXT("damage_by"), By);
	TSharedPtr<FJsonObject> Fired = MakeShared<FJsonObject>(), Landed = MakeShared<FJsonObject>();
	for (const TPair<FName, int32>& X : Round->Arms()->Shots) Fired->SetNumberField(X.Key.ToString(), X.Value);
	for (const TPair<FName, int32>& X : Round->Arms()->Hits) Landed->SetNumberField(X.Key.ToString(), X.Value);
	R->SetObjectField(TEXT("shots"), Fired); R->SetObjectField(TEXT("hits"), Landed); R->SetObjectField(TEXT("tower_damage_by"), Since(N.TowerBy, {}));
	if (const FToppsTold& Did = FTopps::Told; Did.Shirts)
	{
		// Tank Topps' team, so the real game and the harness can say where they part: the shirts, or how often the team gets to somebody.
		TSharedPtr<FJsonObject> Team = MakeShared<FJsonObject>();
		Team->SetNumberField(TEXT("shirts"), Did.Shirts); Team->SetNumberField(TEXT("hits"), Did.Hits); Team->SetNumberField(TEXT("beaten"), Did.Beaten);
		Team->SetNumberField(TEXT("reach_seconds"), R1(Did.Reach)); Team->SetNumberField(TEXT("after_seconds"), R1(Did.After)); Team->SetNumberField(TEXT("steps_refused"), Did.Refused);
		R->SetObjectField(TEXT("topps"), Team);
	}
	TArray<TSharedPtr<FJsonValue>> Where;
	for (const FString& P : StandPlaces) Where.Add(MakeShared<FJsonValueString>(P));
	for (const FString& P : Car->Troubles) Where.Add(MakeShared<FJsonValueString>(P));
	Car->Troubles.Reset(); Car->Recoveries = 0; StandPlaces.Reset();
	R->SetArrayField(TEXT("troubles"), Where);
	R->SetArrayField(TEXT("waves"), WaveRows);
	Report.Add(MakeShared<FJsonValueObject>(R));
	UE_LOG(LogTemp, Display, TEXT("RoundTest: %s %s on wave %d after %.0f s, tank %.0f%%"), *Now, Why, Round->Wave(), N.RoundSeconds, Round->TankShare() * 100);
	if (bPlaysOn) Moment(FString(Why).Replace(TEXT(" "), TEXT("-")));
	bResultNext = bPlaysOn;
	LookFromAbove(false);
	Car->AutoInput = FBuggyInput();
	bPlaying = false;
	// The longest win cue runs for eight seconds after the last hit and its short delay.
	Rest = FSoundFile::IsCapturing() && Round->IsOver() ? 12.f : ShotEvery > 0.f || bPlaysOn ? 6.f : 0.5f;
}

void ARoundTest::Finish()
{
	Tape.Stop();
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetArrayField(TEXT("rounds"), Report);
	if (bMoments) Root->SetArrayField(TEXT("moments"), MomentRows);
	FString Json;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Json));
	FFileHelper::SaveStringToFile(Json, *(FPaths::ProjectSavedDir() / TEXT("RoundTests") / Tag + TEXT(".json")));
	UE_LOG(LogTemp, Display, TEXT("RoundTest: done, %d rounds"), Report.Num());
	SetActorTickEnabled(false);
	if (!bGuest) FPlatformMisc::RequestExit(false);
}
