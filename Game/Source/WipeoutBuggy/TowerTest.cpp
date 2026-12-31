#include "TowerTest.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Crowd.h"
#include "DamFinale.h"
#include "Endless.h"
#include "EngineUtils.h"
#include "HAL/CriticalSection.h"
#include "Handbag.h"
#include "PhonyAct.h"
#include "KickerAct.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "MergedArt.h"
#include "MergedTowers.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/OutputDevice.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Misc/ScopeLock.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "FreshBosses.h"
#include "NewerEnemies.h"
#include "SpecialEnemies.h"
#include "SubletAct.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "UnrealClient.h"
#include "WhistlerAct.h"

namespace
{
	double R2(double V) { return FMath::RoundToDouble(V * 100) / 100; }
	TArray<FString> Split(const TCHAR* Key, const TCHAR* Or) { FString S = Or; FParse::Value(FCommandLine::Get(), Key, S); TArray<FString> L; S.ParseIntoArray(L, TEXT("+")); return L; }

	/** Captures errors (and merged-tower asset warnings) logged while each merged tower runs. */
	class FMergedLogCatcher : public FOutputDevice
	{
	public:
		virtual bool CanBeUsedOnAnyThread() const override { return true; }
		virtual void Serialize(const TCHAR* InText, ELogVerbosity::Type Verbosity, const FName& Category) override
		{
			if (!InText) return;
			if (Verbosity == ELogVerbosity::Error || Verbosity == ELogVerbosity::Fatal)
			{
				FScopeLock Guard(&Lock);
				++ErrorCount;
				if (Errors.Num() < 20) Errors.AddUnique(FString::Printf(TEXT("[%s] %s"), *Category.ToString(), InText));
			}
			else if (Verbosity == ELogVerbosity::Warning
				&& (FCString::Stristr(InText, TEXT("Merged")) || FCString::Stristr(InText, TEXT("Screens: no picture")) || FCString::Stristr(InText, TEXT("Ensure"))))
			{
				FScopeLock Guard(&Lock);
				if (Warnings.Num() < 20) Warnings.AddUnique(FString::Printf(TEXT("[%s] %s"), *Category.ToString(), InText));
			}
		}

		void ResetCase()
		{
			FScopeLock Guard(&Lock);
			ErrorCount = 0;
			Errors.Reset();
			Warnings.Reset();
		}

		void Snapshot(int32& OutCount, TArray<FString>& OutErrors, TArray<FString>& OutWarnings)
		{
			FScopeLock Guard(&Lock);
			OutCount = ErrorCount;
			OutErrors = Errors;
			OutWarnings = Warnings;
		}

	private:
		FCriticalSection Lock;
		int32 ErrorCount = 0;
		TArray<FString> Errors, Warnings;
	};
}

ATowerTest::ATowerTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

void ATowerTest::Begin(const FString& What)
{
	const TCHAR* L = FCommandLine::Get();
	What.ParseIntoArray(Parts, TEXT("+"));
	FString Text, FFmpeg;
	if (FParse::Value(L, TEXT("Tower="), Text)) Wanted = FName(*Text);
	FParse::Value(L, TEXT("TowerTag="), Tag); FParse::Value(L, TEXT("Site="), SiteId);
	if (FParse::Value(L, TEXT("TowerVideo="), Text) && FParse::Value(L, TEXT("FFmpeg="), FFmpeg)) Tape.Start(Text, FFmpeg);
	Dice.Initialize(5);
}

ARoundController* ATowerTest::Player() const { return Cast<ARoundController>(GetWorld()->GetFirstPlayerController()); }
void ATowerTest::Shot(const FString& Name)
{
	if (!FApp::CanEverRender()) return; // no picture would ever come, and the test waits until none is asked for
	FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("TowerTests/%s/%s.png"), *Tag, *Name), true, false);
}

void ATowerTest::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Round) if (const ARoundController* P = Player()) Round = P->GetRound();
	if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Round || !Car || !Round->Crowd()) return;
	if (Part.IsEmpty() || Wait > 0.f) { Wait -= Dt; if (Wait <= 0.f && Part.IsEmpty()) NextPart(); return; }
	Clock += Dt;
	if (Tape.IsOn() && Part == TEXT("film")) Tape.Frame(GetWorld());
	if (Part == TEXT("ramps")) Ramps(Dt);
	else if (Part == TEXT("tiers")) Tiers(Dt);
	else if (Part == TEXT("film")) Film(Dt);
	else if (Part == TEXT("tank")) AtTank(Dt);
	else if (Part == TEXT("smash")) Smash(Dt);
	else if (Part == TEXT("throws")) Throws(Dt);
	else if (Part == TEXT("merged")) Merged(Dt);
	else if (Part == TEXT("crowd_endplay")) CrowdEndPlay(Dt);
	else { if (Part == TEXT("sites")) Sites(); NextPart(); }
}

void ATowerTest::EndPlay(const EEndPlayReason::Type Reason)
{
	if (LogCatcher.IsValid())
	{
		if (GLog) GLog->RemoveOutputDevice(LogCatcher.Get());
		LogCatcher.Reset();
		FMerged::bAnyRound = Merge.bWasAnyRound;
		FMerged::bFree = Merge.bWasFree;
	}
	Super::EndPlay(Reason);
}

void ATowerTest::NextPart()
{
	if (++PartAt >= Parts.Num()) { Finish(); return; }
	Part = Parts[PartAt]; At = -1; Step = 0; Clock = 0.f; Wait = 0.f;
	Round->Restart();
	Round->bEndlessHealth = true;
	Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
	Healths.Reset(); Hurt.Reset(); Lost = 0.f;
	if (Part == TEXT("crowd_endplay"))
	{
		StartCrowdEndPlay();
		return;
	}
	if (Part == TEXT("merged"))
	{
		Merge.bWasAnyRound = FMerged::bAnyRound; Merge.bWasFree = FMerged::bFree;
		Merge.Queue.Reset(); Merge.Report.Reset(); Merge.Csv.Reset();
		const TArray<FString> WantedMerges = Split(TEXT("Merged="), TEXT("all"));
		if (WantedMerges.IsEmpty() || WantedMerges.ContainsByPredicate([](const FString& Item) { return Item.Equals(TEXT("all"), ESearchCase::IgnoreCase); }))
			Merge.Queue = MergedTowers::Names();
		else
			for (const FString& Item : WantedMerges)
			{
				const FName Key(*Item.TrimStartAndEnd());
				if (MergedTowers::Info(Key).IsSet()) Merge.Queue.Add(Key);
				else UE_LOG(LogTemp, Error, TEXT("TowerTest merged: unknown merged tower '%s'"), *Item);
			}
		Merge.Csv.Add(TEXT("name,display,merged,model,attacks,own_hits,unique_hit,wet,stopped,held,frozen,knocked,lured,killed,own_damage,total_damage,avg_ms,p99_ms,max_ms,split_or_sell,left_after_restart,log_errors"));
		if (!LogCatcher.IsValid()) { LogCatcher = MakeShared<FMergedLogCatcher>(); if (GLog) GLog->AddOutputDevice(LogCatcher.Get()); }
		UE_LOG(LogTemp, Display, TEXT("TowerTest: merged (%d tower%s)"), Merge.Queue.Num(), Merge.Queue.Num() == 1 ? TEXT("") : TEXT("s"));
		StartMerged();
		return;
	}
	Type = Part == TEXT("tank") ? FName("WaterCannon") : Part == TEXT("smash") ? FName("Freezer") : Part == TEXT("throws") ? FName("Decoy") : Wanted;
	// A square where it fits, with room on both sides
	Site = INDEX_NONE;
	float Best = -1.f;
	for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
	{
		if (SiteId ? Round->Map().Sites[i].Id != SiteId : !Round->Fits(i, Type)) continue;
		int32 Front = 0, Back = 0;
		TowerFit::Room(*Round, i, Type, Front, Back);
		if (FMath::Min(Front, Back) * 10 + Front + Back > Best) { Best = FMath::Min(Front, Back) * 10 + Front + Back; Site = i; }
	}
	if (Part == TEXT("tank") && !SiteId) for (int32 i = 0; i < Round->Map().Sites.Num(); ++i) if (Site == INDEX_NONE || FVector2f::Distance(FVector2f(Round->Map().Sites[i].Where.X, Round->Map().Sites[i].Where.Y), Round->Map().Tank) < FVector2f::Distance(FVector2f(Round->Map().Sites[Site].Where.X, Round->Map().Sites[Site].Where.Y), Round->Map().Tank)) Site = i;
	UE_LOG(LogTemp, Display, TEXT("TowerTest: %s with %s on square %d"), *Part, *Type.ToString(), Site == INDEX_NONE ? 0 : Round->Map().Sites[Site].Id);
	if (Site == INDEX_NONE) { Finish(); return; }
	if (Part == TEXT("ramps"))
	{
		if (!Car->OnLanded.IsBoundToObject(this)) Car->OnLanded.AddWeakLambda(this, [this](const FBuggyLanding& X, float) { if (bUp && !bLanded) { bLanded = true; Landing = X; } });
		Cases.Reset(); Sums.Reset(); Lines.Reset(); Lines.Add(TEXT("car,tier,kmh,off,turn,side,result,air,high,flips,clean,kept,touched_before,touched_last"));
		TArray<FString> Cars = Split(TEXT("Cars="), TEXT(""));
		if (Cars.IsEmpty()) for (const FName N : FCarModel::Ready()) Cars.Add(N.ToString());
		for (const FString& N : Cars) for (const FString& Tier : Split(TEXT("Stunt="), TEXT("0+1+6"))) for (const FString& V : Split(TEXT("Speeds="), TEXT("60+75+95")))
			for (const float Off : { 0.f, 1.f, -1.f, 2.f, -2.f, 3.f, -3.f }) for (const float Turn : { 0.f, 10.f, -10.f, 20.f, -20.f }) for (const int32 Side : { -1, 1 })
				Cases.Add({ FName(*N), FCString::Atoi(*Tier), FCString::Atof(*V) / 3.6f, Off, Turn, Side });
		StartCase();
	}
	if (Part == TEXT("tiers")) { Mixes.Reset(); for (int32 i = 0; i <= 6; ++i) Mixes.Add({ i, 0 }); for (int32 i = 1; i <= 6; ++i) Mixes.Add({ 0, i }); Mixes.Append({ { 6, 2 }, { 2, 6 } }); }
	if (Part == TEXT("throws")) { Mixes.Reset(); for (const FString& M : Split(TEXT("Mixes="), TEXT("00+40+62"))) Mixes.Add({ FCString::Atoi(*M.Left(1)), FCString::Atoi(*M.Mid(1)) }); }
	if (Part == TEXT("film")) { Mixes.Reset(); for (const FString& M : Split(TEXT("Mixes="), TEXT("00+32+62"))) Mixes.Add({ FCString::Atoi(*M.Left(1)), FCString::Atoi(*M.Mid(1)) }); }
}

ATowerActor* ATowerTest::Put(int32 A, int32 B)
{
	const FTowerSite& S = Round->Map().Sites[Site];
	if (Round->AllTowers().Num()) { const int32 Was = SiteId; Round->Restart(); Round->bEndlessHealth = true; SiteId = Was; }
	Round->Xp = 100000;
	Tower = Round->Build(Site, Type);
	if (!Tower) { UE_LOG(LogTemp, Error, TEXT("TowerTest: cannot build on square %d"), S.Id); return nullptr; }
	const int32 First = A <= B ? 0 : 1, Want[2] = { A, B };
	for (const int32 P : { First, 1 - First }) while (Tower->Tier[P] < Want[P] && Tower->CanUpgrade(P)) Tower->Upgrade(P);
	Round->LinkTowers();
	return Tower;
}

void ATowerTest::KeepCrowd(int32 Count)
{
	const FTowerSite& S = Round->Map().Sites[Site];
	int32 Road = 0; for (int32 r = 1; r < S.Near.Num(); ++r) if (S.Near[r].X < S.Near[Road].X) Road = r;
	const FRoad& R = Round->Map().Roads[Road];
	static const FName Who[] = { "Surfer", "Surfer", "Surfer", "Surfer", "SmallSurfer", "Surfer", "TowerBreaker" };
	for (int32 i = Round->Crowd()->Alive(); i < Count; ++i)
		Round->Crowd()->Spawn(Who[Dice.RandHelper(UE_ARRAY_COUNT(Who))], Road, FMath::Clamp(S.Near[Road].Y + Dice.FRandRange(-38.f, 6.f), 2.f, R.Length() - 20.f), Dice.FRandRange(-420.f, 420.f), 4.f, 1.f);
}

// ---------------------------------------------------------------- squares

void ATowerTest::Sites()
{
	int32 Good = 0;
	for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
	{
		const FTowerSite& S = Round->Map().Sites[i];
		int32 Front = 0, Back = 0;
		TowerFit::Room(*Round, i, Type, Front, Back);
		const FTransform T = Round->Stand(i, Type);
		const bool bFits = Round->Fits(i, Type); Good += bFits;
		UE_LOG(LogTemp, Display, TEXT("TowerTest square %02d: %s, turned %.0f, %.2f m lower, free %d m in front, %d m behind"), S.Id, bFits ? TEXT("fits") : TEXT("too uneven"), FMath::UnwindDegrees(T.Rotator().Yaw - S.Yaw), (S.Where.Z - T.GetLocation().Z) / 100., Front * 3 + 7, Back * 3 + 7);
	}
	UE_LOG(LogTemp, Display, TEXT("TowerTest: %s fits on %d of %d squares"), *Type.ToString(), Good, Round->Map().Sites.Num());
}

// ---------------------------------------------------------------- the ramp

void ATowerTest::StartCase()
{
	if (++At >= Cases.Num())
	{
		FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / FString::Printf(TEXT("TowerTests/%s_tries.csv"), *Tag)));
		Lines.Reset();
		for (const TPair<FString, FSum>& S : Sums)
		{
			const float N = FMath::Max(S.Value.Flew, 1);
			Lines.Add(FString::Printf(TEXT("%-28s flew %d of %d, stopped %d, clean landing %d, touched something %d, %.2f s in the air, %.1f m high, %.0f m far, %.1f flips, kept at least %.0f%% of its speed%s%s"), *S.Key, S.Value.Flew, S.Value.Tries, S.Value.Stopped, S.Value.Clean, S.Value.Scraped, S.Value.Air / N, S.Value.High / N, S.Value.Far / N, S.Value.Flips / N, S.Value.Keeps * 100.f, S.Value.Bad.Num() ? TEXT("  BAD ") : TEXT(""), *FString::Join(S.Value.Bad, TEXT(" "))));
			UE_LOG(LogTemp, Display, TEXT("TowerTest ramp: %s"), *Lines.Last());
		}
		FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / FString::Printf(TEXT("TowerTests/%s_ramps.txt"), *Tag)));
		NextPart();
		return;
	}
	const FCase& K = Cases[At];
	if (Car->Model().Name != K.Car) Car->DriveThis(K.Car);
	if (!Tower || Tower->IsActorBeingDestroyed() || Tower->Tier[0] != K.Tier) Put(K.Tier, 0);
	if (!Tower) { Finish(); return; }
	Round->Crowd()->Clear();
	// Crosses the front of the ramp so far beside the middle, coming in crooked.
	const FTransform T = Tower->GetActorTransform();
	const FVector Way = FRotator(0, K.Turn, 0).RotateVector(FVector(0, -K.Side, 0)), Start = FVector(K.Off * 100., K.Side * 700., 0) - Way * 1500.;
	const FTransform Flat(T.GetRotation(), T.GetLocation());
	Car->PlaceAt(Flat.TransformPosition(Start) + FVector(0, 0, 100), Flat.TransformVector(Way), K.Speed);
	Car->AddBoost(-1.f); Car->AddBoost(1.f);
	Landing = FBuggyLanding(); bTouched = false;
	Clock = 0.f; bUp = bLanded = false; Slowest = 1e9f; Highest = 0.f; Resting = 0.f;
	Car->Touched.Reset();
}

void ATowerTest::Ramps(float Dt)
{
	const FCase& K = Cases[At];
	const FBuggyState& S = Car->GetState();
	const FVector Me = Tower->GetActorQuat().UnrotateVector(Car->GetActorLocation() - Tower->GetActorLocation());
	FBuggyInput In; In.Throttle = 1.f; In.bBoost = K.Speed > 23.f && !bUp;
	Car->AutoInput = In;
	const float Speed = S.Velocity.Size2D() / 100.f;
	if (Clock < 0.1f) return;
	if (!bUp)
	{
		if (Me.Y * K.Side < 950.) Slowest = FMath::Min(Slowest, Speed);
		if (S.GroundedWheels == 0 && FMath::Abs(Me.X) < 600. && FMath::Abs(Me.Y) < 800. && S.Velocity.Z > 100.) { bUp = true; bTouched = Car->Touched.Len() > 0; From = Car->GetActorLocation(); }
		else if (Speed < 1.2f && (Resting += Dt) > 0.35f) { EndCase(TEXT("stopped")); return; }
		else if (Me.Y * K.Side < -1100.) { EndCase(TEXT("no jump")); return; }
	}
	else
	{
		Highest = FMath::Max(Highest, float(Me.Z) / 100.f - 0.8f);
		if (bLanded) { EndCase(TEXT("flew")); return; }
	}
	if (Clock > 9.f) EndCase(TEXT("took too long"));
}

void ATowerTest::EndCase(const TCHAR* Why)
{
	const FCase& K = Cases[At];
	const bool bFlew = bUp && bLanded, bInside = FMath::Abs(K.Off) <= 2.f;
	FSum& S = Sums.FindOrAdd(FString::Printf(TEXT("%s, tier %d, %.0f km/h, %s"), *K.Car.ToString(), K.Tier, K.Speed * 3.6f, bInside ? TEXT("up to 2 m") : TEXT("3 m off")));
	++S.Tries; S.Flew += bFlew; S.Stopped += FCString::Strcmp(Why, TEXT("stopped")) == 0; S.Scraped += bUp ? bTouched : Car->Touched.Len() > 0;
	if (bFlew)
	{
		S.Air += Landing.AirTime; S.High += Highest; S.Far += FVector::Dist2D(From, Car->GetActorLocation()) / 100.f; S.Clean += Landing.bClean; S.Flips += FMath::FloorToInt(FMath::Abs(Landing.Flips) + 0.3f);
		S.Keeps = FMath::Min(S.Keeps, Slowest / K.Speed);
	}
	Lines.Add(FString::Printf(TEXT("%s,%d,%.0f,%.0f,%.0f,%d,%s,%.2f,%.1f,%.2f,%d,%.2f,%s,%s"), *K.Car.ToString(), K.Tier, K.Speed * 3.6f, K.Off, K.Turn, K.Side, Why, Landing.AirTime, Highest, Landing.Flips, Landing.bClean, Slowest / K.Speed, bTouched ? TEXT("ramp") : TEXT("-"), *Car->Touched));
	if (!bFlew) S.Bad.Add(FString::Printf(TEXT("[%s %+.0f m %+.0f deg %s %s]"), Why, K.Off, K.Turn, K.Side > 0 ? TEXT("front") : TEXT("back"), *Car->Touched));
	StartCase();
}

// ---------------------------------------------------------------- pictures and film

void ATowerTest::Look(float Yaw, float Back, float Up, float High)
{
	if (!Tower || !Player()) return;
	const FVector Mid = Tower->GetActorLocation() + FVector(0, 0, High), Eye = Tower->GetActorLocation() + FRotator(0, Tower->GetActorRotation().Yaw + 90.f + Yaw, 0).Vector() * Back + FVector(0, 0, Up);
	Player()->Watch = FTransform((Mid - Eye).Rotation(), Eye);
}

void ATowerTest::Tiers(float Dt)
{
	if (Player() && Player()->Screens()) Player()->Screens()->SetVisibility(EVisibility::Hidden);
	if (At < 0 || Clock > 5.2f)
	{
		if (++At >= Mixes.Num()) { if (Player()) Player()->Watch.Reset(); NextPart(); return; }
		Put(Mixes[At].X, Mixes[At].Y); Clock = 0.f; Step = 0;
		if (Tower) Car->PlaceAt(Tower->GetActorLocation() + Tower->GetActorRightVector() * 4200. + FVector(0, 0, 200), -Tower->GetActorRightVector());
		return;
	}
	KeepCrowd(45);
	const float Tall = (Type == "Decoy" && Mixes[At].X >= 4) || Mixes[At].X >= 6 || Mixes[At].Y >= 6 ? 1.35f : 1.f;
	static const float When[] = { 1.6f, 3.4f, 4.6f };
	Look(Step == 0 ? 28.f : Step == 1 ? -38.f : 152.f, 2700.f * Tall, 1250.f, 950.f * Tall);
	if (Step < 3 && Clock > When[Step]) { Shot(FString::Printf(TEXT("%s_%d%d_%c"), *Type.ToString(), Mixes[At].X, Mixes[At].Y, TCHAR('a' + Step))); ++Step; }
}

void ATowerTest::Throws(float Dt)
{
	if (Player() && Player()->Screens()) Player()->Screens()->SetVisibility(EVisibility::Hidden);
	const auto Name = [this](const TCHAR* What) { return FString::Printf(TEXT("%s_%d%d_%02d"), What, Mixes[At].X, Mixes[At].Y, Shots++); };
	float Age = 0.f; FVector Where = FVector::ZeroVector; int32 Id = 0;
	const bool bLies = Tower && FHandbags::GroundBagOf(*Round, Tower, Age, Where, Id);
	const auto Count = [this, bLies](const TCHAR* When)
	{
		int32 Lured = 0, There = 0, Close = 0, All = 0;
		for (const FSurfer& S : Round->Crowd()->Surfers) { if (S.bDead) continue; ++All; Lured += S.Lure != 0; There += S.Lure && S.bLureThere; Close += FVector::Dist2D(S.Pos, Bag) < 600.; }
		UE_LOG(LogTemp, Display, TEXT("THROWS %d%d %s: %d surfers, %d on their way or there, %d tugging, %d within 6 m"), Mixes[At].X, Mixes[At].Y, When, All, Lured, There, Close);
		// Whoever still makes the move without a bag, and what they're busy with instead
		if (!bLies) for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead && S.Clip == ESurferClip::Tug)
			UE_LOG(LogTemp, Display, TEXT("THROWS still tugging: surfer %d, mood %d for %.1f s, lure %d, there %d, stopped for %.1f s, frozen for %.1f s, clip speed %.2f, %.1f m from the bag"),
				S.Id, (int32)S.Mood, S.MoodTime, S.Lure, S.bLureThere ? 1 : 0, float(S.StopUntil - Round->Crowd()->Clock()), float(S.FrozenUntil - Round->Crowd()->Clock()), S.ClipRate, FVector::Dist2D(S.Pos, Bag) / 100.);
	};
	if (At < 0 || Step > 4)
	{
		if (++At >= Mixes.Num()) { if (Player()) Player()->Watch.Reset(); NextPart(); return; }
		Put(Mixes[At].X, Mixes[At].Y); Clock = Next = 0.f; Step = Shots = 0;
		if (Tower) Car->PlaceAt(Tower->GetActorLocation() - Tower->GetActorRightVector() * 6000. + FVector(0, 0, 200), Tower->GetActorRightVector());
		return;
	}
	if (Step <= 1)
	{
		KeepCrowd(40); Look(62.f, 2000.f, 1300.f, 900.f);
		if (Step == 0 && Clock > 2.5f) { const FString Why = FPhony::Ask(*Round, "Throw"); UE_LOG(LogTemp, Display, TEXT("THROWS %d%d ask: %s"), Mixes[At].X, Mixes[At].Y, *Why); Step = 1; Clock = Next = 0.f; }
		if (Step == 1 && Clock >= Next) { Next = Clock + .1f; Shot(Name(TEXT("throw"))); }
		if (Step == 1 && bLies) { Bag = Where; Count(TEXT("landed")); Step = 2; Clock = Next = 0.f; }
		else if (Step == 1 && Clock > 9.f) { UE_LOG(LogTemp, Display, TEXT("THROWS %d%d: no bag landed"), Mixes[At].X, Mixes[At].Y); Step = 3; Clock = Next = 0.f; }
		return;
	}
	if (Step == 2 || Step == 3)
	{
		// Close to the bag, from the side of the tower.
		if (bLies) Bag = Where;
		const FVector Out = (Tower->GetActorLocation() - Bag).GetSafeNormal2D(), Eye = Bag + (Out * .75 + FVector(-Out.Y, Out.X, 0) * .65) * 1500. + FVector(0, 0, 620);
		if (Player()) Player()->Watch = FTransform((Bag + FVector(0, 0, 130) - Eye).Rotation(), Eye);
		if (Clock >= Next) { Next = Clock + 1.f; Count(Step == 2 ? *FString::Printf(TEXT("after %.0f s"), Age) : TEXT("bag gone")); Shot(Name(Step == 2 ? TEXT("tug") : TEXT("gone"))); }
		if (Step == 2 && !bLies) { Step = 3; Clock = Next = 0.f; }
		if (Step == 3 && Clock > 4.f) { const FString Why = FPhony::Ask(*Round, "Topple"); UE_LOG(LogTemp, Display, TEXT("THROWS %d%d topple: %s"), Mixes[At].X, Mixes[At].Y, *Why); Step = 4; Clock = Next = 0.f; }
		return;
	}
	// Seen along the road, so it shows which way he falls.
	KeepCrowd(40); Look(82.f, 3000.f, 1200.f, 800.f);
	if (Clock >= Next) { Next = Clock + .3f; Shot(Name(TEXT("topple"))); }
	if (Clock > 3.6f) Step = 5;
}

void ATowerTest::Film(float Dt)
{
	if (At < 0 || Clock > 9.5f)
	{
		if (++At >= Mixes.Num()) { NextPart(); return; }
		Put(Mixes[At].X, Mixes[At].Y); Clock = 0.f; Step = 0;
		if (!Tower) return;
		int32 Front = 0, Back = 0;
		TowerFit::Room(*Round, Site, Type, Front, Back);
		// From behind, so the car flies out over the road.
		const FVector Way = Tower->GetActorRightVector();
		Car->PlaceAt(Tower->GetActorLocation() - Way * (900. + FMath::Min(Back, 9) * 300.) + FVector(0, 0, 200), Way, 12.f);
		Car->AddBoost(1.f);
		return;
	}
	KeepCrowd(70);
	const FBuggyState& S = Car->GetState();
	FBuggyInput In; In.Throttle = Clock > 7.f ? 0.f : 1.f; In.bBoost = Clock < 3.f;
	if (S.GroundedWheels && Step == 0 && Tower)
	{
		const FVector To = Tower->GetActorLocation() + Tower->GetActorRightVector() * 600. - Car->GetActorLocation();
		In.Steer = FMath::Clamp(FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, (float)To.Rotation().Yaw) / 20.f, -1.f, 1.f);
	}
	else if (!S.GroundedWheels) Step = 1;
	Car->AutoInput = In;
}

void ATowerTest::AtTank(float Dt)
{
	// Everybody walks up to the tank first. Only then the cannon is built, and only hits on those who stand there count.
	ACrowd* C = Round->Crowd();
	if (Step == 0)
	{
		Step = 1;
		for (int32 r = 0; r < Round->Map().Roads.Num(); ++r) for (int32 i = 0; i < 14; ++i) C->Spawn(i % 7 == 6 ? "KiteSurfer" : "Surfer", r, Round->Map().Roads[r].Length() - 26.f + i * 0.5f, Dice.FRandRange(-350.f, 350.f), 5000.f, 1.f);
	}
	int32 There = 0;
	for (const FSurfer& S : C->Surfers) There += !S.bDead && S.Mood == ESurferMood::HitTank;
	if (Step == 1 && Clock > 9.f)
	{
		const FString Tiers = Split(TEXT("Flood="), TEXT("4"))[0];
		Put(FCString::Atoi(*Tiers), 0); Step = 2; Clock = 0.f;
		UE_LOG(LogTemp, Display, TEXT("TowerTest tank: %d of %d stand at the tank, now the cannon with flood %s"), There, C->Alive(), *Tiers);
	}
	if (Step == 2) for (const FSurfer& S : C->Surfers)
	{
		float& Was = Healths.FindOrAdd(S.Id, S.Health);
		if (S.Health < Was - 0.01f && S.Along > Round->Map().Roads[S.Road].Length() - 4.5f) { Lost += Was - S.Health; Hurt.Add(S.Id); }
		Was = S.Health;
	}
	if (Step == 2 && Clock > 15.f)
	{
		UE_LOG(LogTemp, Display, TEXT("TowerTest tank: in 15 s %d different surfers at the tank were hit for %.0f damage"), Hurt.Num(), Lost);
		NextPart();
	}
}

void ATowerTest::Smash(float Dt)
{
	ACrowd* C = Round->Crowd();
	if (Step == 0)
	{
		Put(0, 6); Step = 1; Clock = 0.f;
		if (!Tower) { NextPart(); return; }
		const FTowerSite& S = Round->Map().Sites[Site];
		int32 Road = 0; for (int32 r = 1; r < S.Near.Num(); ++r) if (S.Near[r].X < S.Near[Road].X) Road = r;
		C->Spawn("BoardGiant", Road, FMath::Max(S.Near[Road].Y - 8.f, 4.f), 0.f, 20.f, 1.f);
	}
	const FSurfer* Boss = C->Boss();
	if (!Boss || Clock > 45.f) { UE_LOG(LogTemp, Display, TEXT("TowerTest smash: %s"), Boss ? TEXT("FAILED, never frozen or never hit") : TEXT("the boss is gone")); NextPart(); return; }
	if (Step == 1 && Boss->Smash > 0.f && C->Clock() < Boss->FrozenUntil)
	{
		Step = 2; Lost = Boss->Health;
		const FVector2f F = Round->Map().Roads[Boss->Road].Forward(Boss->Along);
		Car->PlaceAt(Boss->Pos - FVector(F.X, F.Y, 0) * 1800. + FVector(0, 0, 200), FVector(F.X, F.Y, 0), 20.f);
		Clock = 0.f;
		if (Parts.Contains(TEXT("tiers"))) Shot(TEXT("Smash_before"));
	}
	Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = Step == 2 ? 1.f : 0.f;
	if (Step == 2 && FMath::FloorToInt(Clock * 5.f) != FMath::FloorToInt((Clock - Dt) * 5.f))
	{
		// Five times a second: if it misses, this says why.
		const FVector D = Car->GetActorLocation() - Boss->Pos;
		const FBuggyState& B = Car->GetState();
		UE_LOG(LogTemp, Display, TEXT("TowerTest smash: after %.1f s the car is %.1f m away and %.1f m higher, %.1f m/s, %d wheels down, %d rescues, boss frozen for %.1f s, rammed again in %.1f s"),
			Clock, D.Size2D() / 100., D.Z / 100., B.Velocity.Size2D() / 100., B.GroundedWheels, Car->Recoveries, Boss->FrozenUntil - C->Clock(), Boss->RammedUntil - C->Clock());
	}
	if (Step == 2 && Boss->Smash <= 0.f)
	{
		UE_LOG(LogTemp, Display, TEXT("TowerTest smash: rammed after %.1f s, the boss went from %.0f to %.0f health"), Clock, Lost, Boss->Health);
		NextPart();
	}
	else if (Step == 2 && Clock > 4.f) { UE_LOG(LogTemp, Display, TEXT("TowerTest smash: FAILED, the car missed")); NextPart(); }
}

void ATowerTest::LookMerged(float Yaw, float Back, float Up, float High, float ForwardShift)
{
	if (!Tower || !Player()) return;
	const FVector Mid = Tower->GetActorLocation() + Tower->GetActorRightVector() * ForwardShift + FVector(0, 0, High);
	const FVector Eye = Tower->GetActorLocation() + FRotator(0, Tower->GetActorRotation().Yaw + 90.f + Yaw, 0).Vector() * Back + FVector(0, 0, Up);
	Player()->Watch = FTransform((Mid - Eye).Rotation(), Eye);
}

void ATowerTest::KeepMergedCrowd(int32 Count)
{
	if (!Round->Map().Sites.IsValidIndex(Merge.SiteA) || !Round->Map().Roads.IsValidIndex(Merge.Road)) return;
	const FTowerSite& BaseSite = Round->Map().Sites[Merge.SiteA];
	const FRoad& Way = Round->Map().Roads[Merge.Road];
	const float CenterAlong = BaseSite.Near[Merge.Road].Y;
	static const FName MixWho[] = { "Surfer", "Surfer", "Surfer", "Surfer", "Surfer", "Surfer", "SmallSurfer", "TowerBreaker", "KiteSurfer", "CrowdCarrier", "CarHunter", "Surfer" };
	for (int32 i = Round->Crowd()->Alive(); i < Count; ++i)
	{
		const FName KindName = MixWho[Dice.RandHelper(UE_ARRAY_COUNT(MixWho))];
		const float HpScale = (KindName == "Surfer" || KindName == "SmallSurfer") ? 700.f : 120.f;
		Round->Crowd()->Spawn(KindName, Merge.Road, FMath::Clamp(CenterAlong + Dice.FRandRange(-28.f, 10.f), 2.f, Way.Length() - 20.f), Dice.FRandRange(-400.f, 400.f), HpScale, 1.f);
	}
}

void ATowerTest::StartMerged()
{
	if (++At >= Merge.Queue.Num()) { FinishMerged(); NextPart(); return; }
	Merge.Current = Merge.Queue[At];
	const TOptional<FMergeInfo> InfoOpt = MergedTowers::Info(Merge.Current);
	Merge.DisplayName = InfoOpt ? InfoOpt->DisplayName : Merge.Current.ToString();
	Merge.SiteA = Merge.SiteB = INDEX_NONE; Merge.Road = 0;
	Merge.Phase = 1; Merge.ShotIdx = 0; Merge.PauseFrames = 0;
	Merge.AttackCount = 0; Merge.OwnHits = 0;
	Merge.PhaseTime = 0.f; Merge.ShotTimer = 0.f; Merge.DamageBefore = 0.f; Merge.OwnDamage = 0.f; Merge.TotalDamage = 0.f;
	Merge.bMergedOk = Merge.bModelOk = Merge.bAttackShotA = Merge.bAttackShotB = false;
	Merge.SplitNote = TEXT("not attempted");
	Healths.Reset();
	Merge.HitIds.Reset(); Merge.WetIds.Reset(); Merge.StoppedIds.Reset(); Merge.HeldIds.Reset();
	Merge.FrozenIds.Reset(); Merge.KnockedIds.Reset(); Merge.LuredIds.Reset(); Merge.KilledIds.Reset();
	Merge.FramesMs.Reset();
	Tower = nullptr;
	if (LogCatcher.IsValid()) static_cast<FMergedLogCatcher*>(LogCatcher.Get())->ResetCase();

	Round->Restart();
	Round->bEndlessHealth = true;
	Round->bQuiet = true;
	ALootField::StaySeconds = 0.1f; ALootField::ChestScale = 0.f;
	Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
	if (Player() && Player()->Screens()) Player()->Screens()->SetVisibility(EVisibility::Hidden);
	// Clear the last wave right away so KeepGoing() enters real endless mode (enabling player-style Sell).
	Round->SkipTo(Round->WaveCount());
	Round->StartWave();
	Round->SkipQueue();
	Round->Crowd()->Clear();
}

void ATowerTest::Merged(float Dt)
{
	if (Player() && Player()->Screens()) Player()->Screens()->SetVisibility(EVisibility::Hidden);
	Merge.PhaseTime += Dt;

	if (Merge.Phase == 1)
	{
		if (Round->GetPhase() != ERoundPhase::Won && Merge.PhaseTime < 1.5f) return;
		if (Round->GetPhase() == ERoundPhase::Won) Round->KeepGoing();
		const TOptional<FMergeInfo> InfoOpt = MergedTowers::Info(Merge.Current);
		if (!InfoOpt) { RecordMerged(0, 0, 0); StartMerged(); return; }

		// Pick the best pair of dry linked squares where both halves fit and can reach a road.
		const TArray<FTowerSite>& MapSites = Round->Map().Sites;
		int32 PickA = Merge.SiteA, PickB = Merge.SiteB; // chosen already while the two towers wait, see MergeWait
		const bool bChosen = PickA != INDEX_NONE;
		float BestScore = -1e9f;
		const auto TryPair = [&](int32 FirstIdx, int32 SecondIdx)
		{
			if (!Round->Fits(FirstIdx, InfoOpt->From[0]) || !Round->Fits(SecondIdx, InfoOpt->From[1])) return;
			float NearRoad = 1e9f;
			for (int32 r = 0; r < MapSites[FirstIdx].Near.Num(); ++r) NearRoad = FMath::Min(NearRoad, MapSites[FirstIdx].Near[r].X);
			int32 FrontA = 0, BackA = 0, FrontB = 0, BackB = 0;
			TowerFit::Room(*Round, FirstIdx, InfoOpt->From[0], FrontA, BackA);
			TowerFit::Room(*Round, SecondIdx, InfoOpt->From[1], FrontB, BackB);
			const float Score = (NearRoad < 38.f ? 500.f : 0.f) - NearRoad * 4.f + float(FMath::Min(FrontA, BackA) + FMath::Min(FrontB, BackB)) * 6.f + float(FrontA + BackA + FrontB + BackB);
			if (Score > BestScore) { BestScore = Score; PickA = FirstIdx; PickB = SecondIdx; }
		};
		for (int32 i = 0; i < MapSites.Num() && !bChosen; ++i)
		{
			if (!MapSites[i].Group || !ADamFinale::IsDry(*Round, i)) continue;
			for (int32 k = i + 1; k < MapSites.Num(); ++k)
			{
				if (MapSites[k].Group != MapSites[i].Group || !ADamFinale::IsDry(*Round, k)) continue;
				if (FVector::Dist2D(MapSites[i].Where, MapSites[k].Where) > 2236.) continue;
				if (SiteId && MapSites[i].Id != SiteId && MapSites[k].Id != SiteId) continue;
				TryPair(i, k);
				TryPair(k, i);
			}
		}

		Merge.SiteA = PickA; Merge.SiteB = PickB;
		Merge.bModelOk = FMergedArt::Has(Merge.Current);
		if (PickA == INDEX_NONE || PickB == INDEX_NONE)
		{
			UE_LOG(LogTemp, Error, TEXT("TowerTest merged: no dry linked pair fits %s"), *Merge.Current.ToString());
			Merge.Phase = 5; Merge.PauseFrames = 0;
			return;
		}

		Round->Xp = 100000;
		ATowerActor* HalfA = bChosen ? Round->TowerAt(PickA) : Round->Build(PickA, InfoOpt->From[0]);
		ATowerActor* HalfB = bChosen ? Round->TowerAt(PickB) : Round->Build(PickB, InfoOpt->From[1]);
		if (HalfA) while (HalfA->Tier[0] < 6 && Round->PayUpgrade(*HalfA, 0)) {}
		if (HalfB) while (HalfB->Tier[0] < 6 && Round->PayUpgrade(*HalfB, 0)) {}
		// Ready is still False while judging, so allow the merge offer while keeping the real MergeXp price.
		FMerged::bAnyRound = true; FMerged::bFree = false;
		// A player sees the offer before taking it. -MergeWait=3 waits as long, in seconds.
		static const float MergeWait = [] { float V = 0.f; FParse::Value(FCommandLine::Get(), TEXT("MergeWait="), V); return V; }();
		if (MergeWait > 0.f && Merge.PhaseTime < 1.5f + MergeWait) return;
		const int32 XpWas = Round->Xp;
		const int32 Cost = MergedTowers::Price(*Round);
		const bool bBought = HalfA && HalfB && MergedTowers::Buy(*Round, *HalfA);
		Tower = HalfA ? MergedTowers::Whole(*Round, *HalfA) : nullptr;
		Merge.bMergedOk = bBought && Tower != nullptr && Round->Xp == XpWas - Cost;
		if (!Merge.bMergedOk || !Tower)
		{
			UE_LOG(LogTemp, Error, TEXT("TowerTest merged: %s failed to merge on squares %d and %d"), *Merge.Current.ToString(), MapSites[PickA].Id, MapSites[PickB].Id);
			Merge.Phase = 5; Merge.PauseFrames = 0;
			return;
		}

		Merge.Road = 0;
		for (int32 r = 1; r < MapSites[PickA].Near.Num(); ++r) if (MapSites[PickA].Near[r].X < MapSites[PickA].Near[Merge.Road].X) Merge.Road = r;
		// Park behind the tower: out of front shots, close enough for Near() visual details.
		const FVector CarPos = Tower->GetActorLocation() - Tower->GetActorRightVector() * 3200. + FVector(0, 0, 200);
		Car->PlaceAt(CarPos, -Tower->GetActorRightVector());
		Car->AutoInput = FBuggyInput(); Car->AutoInput.bDrift = true; // the handbrake
		Merge.Phase = 2; Merge.PhaseTime = 0.f; Merge.ShotIdx = 0; Merge.ShotTimer = 0.f;
		return;
	}

	const float Scale = Merge.Current == "WackyWalter" ? 1.25f : 1.f;

	if (Merge.Phase == 2)
	{
		// Three standing views before the crowd arrives.
		static const float StandYaws[3] = { 24.f, -40.f, 154.f };
		static const TCHAR* const StandNames[3] = { TEXT("stand_front"), TEXT("stand_side"), TEXT("stand_back") };
		const int32 ClampIdx = FMath::Min(Merge.ShotIdx, 2);
		const float DistBack = ClampIdx == 2 ? 4600.f : 4400.f;
		const float DistUp = ClampIdx == 2 ? 1900.f : 1750.f;
		LookMerged(StandYaws[ClampIdx], DistBack * Scale, DistUp * Scale, 1200.f * Scale);
		Merge.ShotTimer += Dt;
		if (Merge.ShotIdx < 3 && Merge.ShotTimer >= 0.45f && !FScreenshotRequest::IsScreenshotRequested())
		{
			Shot(FString::Printf(TEXT("%s_%s"), *Merge.Current.ToString(), StandNames[Merge.ShotIdx]));
			++Merge.ShotIdx;
			Merge.ShotTimer = 0.f;
		}
		else if (Merge.ShotIdx >= 3 && Merge.ShotTimer >= 0.35f && !FScreenshotRequest::IsScreenshotRequested())
		{
			Merge.DamageBefore = Round->News.TowerDamage;
			Healths.Reset();
			KeepMergedCrowd(55);
			LookMerged(20.f, 5000.f * Scale, 2300.f * Scale, 950.f * Scale, 650.f);
			Merge.Phase = 3; Merge.PhaseTime = 0.f; Merge.ShotTimer = 0.f;
		}
		return;
	}

	if (Merge.Phase == 3)
	{
		Merge.FramesMs.Add(FApp::GetDeltaTime() * 1000.f);
		KeepMergedCrowd(55);
		const double NowClock = Round->Crowd()->Clock();
		for (const FSurfer& Surf : Round->Crowd()->Surfers)
		{
			float& PrevHp = Healths.FindOrAdd(Surf.Id, Surf.Health);
			if (Surf.Health < PrevHp - 0.01f) { Merge.HitIds.Add(Surf.Id); PrevHp = Surf.Health; }
			if (Surf.bDead) { Merge.KilledIds.Add(Surf.Id); continue; }
			if (NowClock < Surf.WetUntil) Merge.WetIds.Add(Surf.Id);
			if (NowClock < Surf.StopUntil) Merge.StoppedIds.Add(Surf.Id);
			if (Surf.Mood == ESurferMood::Held) Merge.HeldIds.Add(Surf.Id);
			if (NowClock < Surf.FrozenUntil) Merge.FrozenIds.Add(Surf.Id);
			if (Surf.Mood == ESurferMood::Fly || Surf.Mood == ESurferMood::Slide) Merge.KnockedIds.Add(Surf.Id);
			if (Surf.Lure != 0) Merge.LuredIds.Add(Surf.Id);
		}

		FMergedAct* Act = Tower && Tower->Character() ? static_cast<FMergedAct*>(Tower->Character()) : nullptr;
		if (!Merge.bAttackShotA) LookMerged(20.f, 5000.f * Scale, 2300.f * Scale, 950.f * Scale, 650.f);
		else LookMerged(-30.f, 5200.f * Scale, 2500.f * Scale, 850.f * Scale, 650.f);

		if (Merge.bAttackShotA) Merge.ShotTimer += Dt;
		if (Act && !Merge.bAttackShotA && Act->IsAttacking() && Act->AttackTime() >= Act->Merge.HitSecond + 0.05f && !FScreenshotRequest::IsScreenshotRequested())
		{
			Shot(FString::Printf(TEXT("%s_attack_a"), *Merge.Current.ToString()));
			Merge.bAttackShotA = true;
			Merge.ShotTimer = 0.f;
		}
		else if (Act && Merge.bAttackShotA && !Merge.bAttackShotB
			&& ((Act->IsAttacking() && Act->AttackTime() >= Act->Merge.HitSecond + 1.15f) || Merge.ShotTimer >= 1.15f)
			&& !FScreenshotRequest::IsScreenshotRequested())
		{
			Shot(FString::Printf(TEXT("%s_attack_b"), *Merge.Current.ToString()));
			Merge.bAttackShotB = true;
		}

		const int32 DoneAttacks = Act ? Act->AttackCount() : 0;
		const bool bEnough = Merge.PhaseTime >= 11.5f && Merge.bAttackShotA && Merge.bAttackShotB && DoneAttacks >= 2;
		if ((bEnough || Merge.PhaseTime >= 16.f) && !FScreenshotRequest::IsScreenshotRequested())
		{
			if (Act) { Merge.AttackCount = Act->AttackCount(); Merge.OwnHits = Act->OwnHits(); Merge.OwnDamage = Act->OwnDamage(); }
			Merge.TotalDamage = Round->News.TowerDamage - Merge.DamageBefore;
			Merge.Phase = 4; Merge.PhaseTime = 0.f; Merge.PauseFrames = 0;
		}
		return;
	}

	if (Merge.Phase == 4)
	{
		// The crowd is still there, so whoever rides or is stuck has to get free now.
		FMergedAct* Act = Tower && Tower->Character() ? static_cast<FMergedAct*>(Tower->Character()) : nullptr;
		ATowerActor* HalfA = Act ? Act->Part(0) : nullptr;
		ATowerActor* HalfB = Act ? Act->Part(1) : nullptr;
		AEndless* Endless = AEndless::Of(Round);
		if (Endless && HalfA && Endless->Sell(*HalfA))
		{
			const int32 LeftCount = Round->AllTowers().Num();
			const bool bPartnerBack = HalfB && Round->AllTowers().Contains(HalfB) && !MergedTowers::Whole(*Round, *HalfB);
			Merge.SplitNote = FString::Printf(TEXT("sold half (%d left, partner back: %s)"), LeftCount, bPartnerBack ? TEXT("yes") : TEXT("no"));
		}
		else if (Tower)
		{
			MergedTowers::Split(*Round, *Tower);
			Merge.SplitNote = FString::Printf(TEXT("split (%d halves left)"), Round->AllTowers().Num());
		}
		else Merge.SplitNote = TEXT("nothing to split");
		Tower = nullptr;
		Merge.Phase = 7; Merge.PhaseTime = 0.f; Merge.PauseFrames = 0;
		return;
	}

	if (Merge.Phase == 7)
	{
		// What's left after the split: a picture from the same place, and whether anybody is still held.
		if (Merge.PhaseTime < 1.5f || FScreenshotRequest::IsScreenshotRequested()) return;
		if (++Merge.PauseFrames == 1)
		{
			int32 Held = 0;
			for (const FSurfer& Surf : Round->Crowd()->Surfers) if (!Surf.bDead && Surf.Mood == ESurferMood::Held) ++Held;
			Merge.SplitNote += FString::Printf(TEXT(", %d still held after 1.5 s"), Held);
			Shot(FString::Printf(TEXT("%s_after_split"), *Merge.Current.ToString()));
			return;
		}
		if (Merge.PauseFrames < 4) return;
		Round->Crowd()->Clear();
		Merge.Phase = 5; Merge.PauseFrames = 0;
		return;
	}

	if (Merge.Phase == 5)
	{
		if (++Merge.PauseFrames < 2) return;
		Round->Restart();
		Merge.Phase = 6; Merge.PauseFrames = 0;
		return;
	}

	if (Merge.Phase == 6)
	{
		if (++Merge.PauseFrames < 2) return;
		const int32 LeftTowers = Round->AllTowers().Num();
		int32 LeftActors = 0;
		for (TActorIterator<ATowerActor> It(GetWorld()); It; ++It) if (IsValid(*It) && !It->IsActorBeingDestroyed()) ++LeftActors;
		const int32 LeftSurfers = Round->Crowd()->Alive();
		RecordMerged(LeftTowers, LeftActors, LeftSurfers);
		StartMerged();
	}
}

void ATowerTest::RecordMerged(int32 LeftTowers, int32 LeftActors, int32 LeftSurfers)
{
	float AvgMs = 0.f, P99Ms = 0.f, MaxMs = 0.f;
	if (Merge.FramesMs.Num())
	{
		double SumMs = 0.0;
		for (const float Sample : Merge.FramesMs) SumMs += Sample;
		TArray<float> SortedMs = Merge.FramesMs;
		SortedMs.Sort();
		AvgMs = float(SumMs / SortedMs.Num());
		P99Ms = SortedMs[FMath::Clamp(FMath::FloorToInt(SortedMs.Num() * 0.99f), 0, SortedMs.Num() - 1)];
		MaxMs = SortedMs.Last();
	}
	int32 ErrCount = 0;
	TArray<FString> ErrLines, WarnLines;
	if (LogCatcher.IsValid()) static_cast<FMergedLogCatcher*>(LogCatcher.Get())->Snapshot(ErrCount, ErrLines, WarnLines);

	const FString How = FString::Printf(TEXT("wet %d, stopped %d, held %d, frozen %d, knocked %d, lured %d, wiped out %d"),
		Merge.WetIds.Num(), Merge.StoppedIds.Num(), Merge.HeldIds.Num(), Merge.FrozenIds.Num(), Merge.KnockedIds.Num(), Merge.LuredIds.Num(), Merge.KilledIds.Num());
	const int32 LeftTotal = LeftTowers + LeftActors + LeftSurfers;
	const FString RestartNote = LeftTotal == 0 ? TEXT("clean (0 left)") : FString::Printf(TEXT("LEFT STANDING: %d in list, %d actors, %d surfers"), LeftTowers, LeftActors, LeftSurfers);
	const FString Summary = FString::Printf(TEXT("%-18s merge=%s model=%s | attacks=%d | hit=%d (merged hits=%d; %s) | dmg=%.0f (merged=%.0f) | frame avg=%.1f p99=%.1f max=%.1f ms | %s | restart=%s | errors=%d"),
		*Merge.Current.ToString(), Merge.bMergedOk ? TEXT("OK") : TEXT("FAIL"), Merge.bModelOk ? TEXT("yes") : TEXT("no"),
		Merge.AttackCount, Merge.HitIds.Num(), Merge.OwnHits, *How, Merge.TotalDamage, Merge.OwnDamage,
		AvgMs, P99Ms, MaxMs, *Merge.SplitNote, *RestartNote, ErrCount);
	Merge.Report.Add(Summary);
	for (const FString& E : ErrLines) Merge.Report.Add(TEXT("  ERROR: ") + E);
	for (const FString& W : WarnLines) Merge.Report.Add(TEXT("  WARN:  ") + W);
	UE_LOG(LogTemp, Display, TEXT("TowerTest merged: %s"), *Summary);

	const FString EscDisplay = Merge.DisplayName.Replace(TEXT("\""), TEXT("\"\""));
	const FString EscSplit = Merge.SplitNote.Replace(TEXT("\""), TEXT("\"\""));
	Merge.Csv.Add(FString::Printf(TEXT("%s,\"%s\",%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%.0f,%.0f,%.2f,%.2f,%.2f,\"%s\",%d,%d"),
		*Merge.Current.ToString(), *EscDisplay, Merge.bMergedOk ? 1 : 0, Merge.bModelOk ? 1 : 0,
		Merge.AttackCount, Merge.OwnHits, Merge.HitIds.Num(),
		Merge.WetIds.Num(), Merge.StoppedIds.Num(), Merge.HeldIds.Num(), Merge.FrozenIds.Num(), Merge.KnockedIds.Num(), Merge.LuredIds.Num(), Merge.KilledIds.Num(),
		Merge.OwnDamage, Merge.TotalDamage, R2(AvgMs), R2(P99Ms), R2(MaxMs), *EscSplit, LeftTotal, ErrCount));
}

void ATowerTest::FinishMerged()
{
	if (Player()) Player()->Watch.Reset();
	if (Round) Round->bQuiet = false;
	if (LogCatcher.IsValid())
	{
		if (GLog) GLog->RemoveOutputDevice(LogCatcher.Get());
		LogCatcher.Reset();
	}
	FMerged::bAnyRound = Merge.bWasAnyRound;
	FMerged::bFree = Merge.bWasFree;
	const FString TxtPath = FPaths::ProjectSavedDir() / FString::Printf(TEXT("TowerTests/%s_merged.txt"), *Tag);
	const FString CsvPath = FPaths::ProjectSavedDir() / FString::Printf(TEXT("TowerTests/%s_merged.csv"), *Tag);
	FFileHelper::SaveStringArrayToFile(Merge.Report, *TxtPath);
	FFileHelper::SaveStringArrayToFile(Merge.Csv, *CsvPath);
	UE_LOG(LogTemp, Display, TEXT("TowerTest merged: report saved to %s (%d towers)"), *TxtPath, Merge.Queue.Num());
}

void ATowerTest::StartCrowdEndPlay()
{
	CrowdEnd = FCrowdEndRun();
	const TArray<FTowerSite>& AllSites = Round->Map().Sites;
	for (int32 i = 0; i < AllSites.Num(); ++i)
	{
		if (CrowdEnd.SubletSite == INDEX_NONE && Round->Fits(i, "HermitCrab")) { CrowdEnd.SubletSite = i; continue; }
		if (CrowdEnd.WhistlerSite == INDEX_NONE && i != CrowdEnd.SubletSite && Round->Fits(i, "LifeguardPost")) CrowdEnd.WhistlerSite = i;
	}
	if (CrowdEnd.SubletSite == INDEX_NONE || CrowdEnd.WhistlerSite == INDEX_NONE)
	{
		UE_LOG(LogTemp, Error, TEXT("TowerTest crowd_endplay: FAIL (missing sites: sublet=%d whistler=%d)"), CrowdEnd.SubletSite, CrowdEnd.WhistlerSite);
		SetActorTickEnabled(false);
		FPlatformMisc::RequestExitWithStatus(false, 1);
		return;
	}
	Round->Xp = 100000;
	ATowerActor* Sublet = Round->Build(CrowdEnd.SubletSite, "HermitCrab");
	ATowerActor* Whistler = Round->Build(CrowdEnd.WhistlerSite, "LifeguardPost");
	if (!Sublet || !Whistler)
	{
		UE_LOG(LogTemp, Error, TEXT("TowerTest crowd_endplay: FAIL (could not build Sublet or Whistler)"));
		SetActorTickEnabled(false);
		FPlatformMisc::RequestExitWithStatus(false, 1);
		return;
	}
	while (Sublet->Tier[0] < 6 && Sublet->CanUpgrade(0)) Sublet->Upgrade(0);
	Round->LinkTowers();
	Round->StartWave();
	Round->SkipQueue();
	FSublet::Guests = 0;
	FWhistler::bNow = true;
	CrowdEnd.Sublet = Sublet;
	CrowdEnd.Whistler = Whistler;
	UE_LOG(LogTemp, Display, TEXT("TowerTest crowd_endplay: built Sublet Hotel (site %d) and Whistler (site %d)"), AllSites[CrowdEnd.SubletSite].Id, AllSites[CrowdEnd.WhistlerSite].Id);
}

void ATowerTest::CrowdEndPlay(float Dt)
{
	ACrowd* C = Round->Crowd();
	ATowerActor* Sublet = CrowdEnd.Sublet.Get();
	ATowerActor* Whistler = CrowdEnd.Whistler.Get();
	if (!C || !Sublet || !Whistler)
	{
		UE_LOG(LogTemp, Error, TEXT("TowerTest crowd_endplay: FAIL (missing actor before teardown)"));
		SetActorTickEnabled(false);
		FPlatformMisc::RequestExitWithStatus(false, 1);
		return;
	}
	const auto SpawnNearSite = [&](int32 SiteIdx, int32 Want)
	{
		const FTowerSite& S = Round->Map().Sites[SiteIdx];
		int32 Road = 0;
		for (int32 r = 1; r < S.Near.Num(); ++r) if (S.Near[r].X < S.Near[Road].X) Road = r;
		const FRoad& R = Round->Map().Roads[Road];
		int32 NearCount = 0;
		const FVector2f Spot = R.At(S.Near[Road].Y);
		for (const FSurfer& X : C->Surfers) if (!X.bDead && FVector2f::Distance(X.Flat(), Spot) < 2500.f) ++NearCount;
		for (int32 i = NearCount; i < Want; ++i)
		{
			const float Along = FMath::Clamp(S.Near[Road].Y + Dice.FRandRange(-14.f, 4.f), 2.f, R.Length() - 20.f);
			C->Spawn("Surfer", Road, Along, Dice.FRandRange(-260.f, 260.f), 20.f, 1.f);
		}
	};
	SpawnNearSite(CrowdEnd.SubletSite, 18);
	SpawnNearSite(CrowdEnd.WhistlerSite, 18);

	const double Now = C->Clock();
	int32 Held = 0, Fooled = 0;
	for (const FSurfer& X : C->Surfers)
	{
		if (X.bDead) continue;
		if (X.Mood == ESurferMood::Held) ++Held;
		else if (X.FooledRest > Now + 25.0) ++Fooled;
	}
	if (FSublet::Guests > 0 && Held > 0 && Fooled > 0)
	{
		const bool bBeforeOk = FNewerEnemies::Get() != nullptr && FSpecialEnemies::Get() != nullptr && FFreshBosses::Get() != nullptr;
		// Stop the round ticking for the rest of this frame, then end ACrowd before towers (unordered level teardown).
		Round->SetActorTickEnabled(false);
		C->EndPlay(EEndPlayReason::LevelTransition);
		const bool bDetachedOk = FNewerEnemies::Get() == nullptr && FSpecialEnemies::Get() == nullptr && FFreshBosses::Get() == nullptr;
		Sublet->EndPlay(EEndPlayReason::LevelTransition);
		Whistler->EndPlay(EEndPlayReason::LevelTransition);
		int32 HeldAfter = 0, FooledAfter = 0;
		for (const FSurfer& X : C->Surfers)
		{
			if (X.bDead) continue;
			if (X.Mood == ESurferMood::Held) ++HeldAfter;
			else if (X.FooledRest > Now + 25.0) ++FooledAfter;
		}
		if (!bBeforeOk || !bDetachedOk || HeldAfter != 0 || FooledAfter != 0)
		{
			UE_LOG(LogTemp, Error, TEXT("TowerTest crowd_endplay: FAIL (before=%d detached=%d held=%d->%d fooled=%d->%d)"),
				bBeforeOk, bDetachedOk, Held, HeldAfter, Fooled, FooledAfter);
			SetActorTickEnabled(false);
			FPlatformMisc::RequestExitWithStatus(false, 1);
			return;
		}
		UE_LOG(LogTemp, Display, TEXT("TowerTest crowd_endplay: PASS (held=%d->0 fooled=%d->0 detached=1)"), Held, Fooled);
		NextPart();
		return;
	}
	if (Clock > 25.f)
	{
		UE_LOG(LogTemp, Error, TEXT("TowerTest crowd_endplay: FAIL (timeout: guests=%d held=%d fooled=%d)"), FSublet::Guests, Held, Fooled);
		SetActorTickEnabled(false);
		FPlatformMisc::RequestExitWithStatus(false, 1);
	}
}

void ATowerTest::Finish()
{
	if (LogCatcher.IsValid())
	{
		if (GLog) GLog->RemoveOutputDevice(LogCatcher.Get());
		LogCatcher.Reset();
		FMerged::bAnyRound = Merge.bWasAnyRound;
		FMerged::bFree = Merge.bWasFree;
	}
	Tape.Stop();
	UE_LOG(LogTemp, Display, TEXT("TowerTest: done"));
	SetActorTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
