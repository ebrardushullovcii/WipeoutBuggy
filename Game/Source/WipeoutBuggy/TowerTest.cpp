#include "TowerTest.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Crowd.h"
#include "KickerAct.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "UnrealClient.h"

namespace
{
	double R2(double V) { return FMath::RoundToDouble(V * 100) / 100; }
	TArray<FString> Split(const TCHAR* Key, const TCHAR* Or) { FString S = Or; FParse::Value(FCommandLine::Get(), Key, S); TArray<FString> L; S.ParseIntoArray(L, TEXT("+")); return L; }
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
void ATowerTest::Shot(const FString& Name) { FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("TowerTests/%s/%s.png"), *Tag, *Name), true, false); }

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
	else { if (Part == TEXT("sites")) Sites(); NextPart(); }
}

void ATowerTest::NextPart()
{
	if (++PartAt >= Parts.Num()) { Finish(); return; }
	Part = Parts[PartAt]; At = -1; Step = 0; Clock = 0.f; Wait = 0.f;
	Round->Restart();
	Round->bEndlessHealth = true;
	Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
	Healths.Reset(); Hurt.Reset(); Lost = 0.f;
	Type = Part == TEXT("tank") ? FName("WaterCannon") : Part == TEXT("smash") ? FName("Freezer") : Wanted;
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

void ATowerTest::Finish()
{
	Tape.Stop();
	UE_LOG(LogTemp, Display, TEXT("TowerTest: done"));
	SetActorTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
