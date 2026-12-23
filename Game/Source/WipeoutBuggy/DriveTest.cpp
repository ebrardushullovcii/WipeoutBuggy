#include "DriveTest.h"
#include "BuggyPawn.h"
#include "Dom/JsonObject.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"

namespace
{
	// The map notes use Blender metres with north as +Y; Unreal mirrors that axis.
	FVector ToWorld(double X, double Y) { return FVector(X * 100, -Y * 100, 0); }
	double R2(double V) { return FMath::RoundToDouble(V * 100) / 100; }
	TArray<TSharedPtr<FJsonValue>> Spot(const FVector& P)
	{
		return { MakeShared<FJsonValueNumber>(R2(P.X / 100)), MakeShared<FJsonValueNumber>(R2(-P.Y / 100)), MakeShared<FJsonValueNumber>(R2(P.Z / 100)) };
	}
	double Num(const TSharedPtr<FJsonObject>& O, const TCHAR* K, double Or) { double V; return O->TryGetNumberField(K, V) ? V : Or; }
	bool Flag(const TSharedPtr<FJsonObject>& O, const TCHAR* K) { bool V = false; O->TryGetBoolField(K, V); return V; }
}

ADriveTest::ADriveTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
}

void ADriveTest::Begin(const FString& Names)
{
	FParse::Value(FCommandLine::Get(), TEXT("DriveShots="), ShotEvery);
	bShow = FParse::Param(FCommandLine::Get(), TEXT("DriveShow"));
	FString Text, File = FPaths::ProjectDir() / TEXT("Tests/drives.json");
	FParse::Value(FCommandLine::Get(), TEXT("DriveFile="), File);
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root)
	{
		UE_LOG(LogTemp, Error, TEXT("DriveTest: cannot read %s"), *File);
		FPlatformMisc::RequestExitWithStatus(false, 2);
		return;
	}
	TArray<FString> Wanted;
	Names.ParseIntoArray(Wanted, TEXT("+"));
	for (const TSharedPtr<FJsonValue>& V : Root->GetArrayField(TEXT("runs")))
	{
		const TSharedPtr<FJsonObject> Run = V->AsObject();
		const FString Name = Run->GetStringField(TEXT("name"));
		if (Wanted.Contains(Name) || (Names == TEXT("all") && !Flag(Run, TEXT("show")))) { Runs.Add(Run); continue; }
		for (const FString& W : Wanted) if (W.EndsWith(TEXT("*")) && Name.StartsWith(W.LeftChop(1))) { Runs.Add(Run); break; }
	}
	Trace = TEXT("run,t,x,y,z,speed,vz,up,wheels,air,ground,slip,boost,flips,spins,throttle,steer,lift0,lift1,lift2,lift3\n");
}

void ADriveTest::StartRun()
{
	const TSharedPtr<FJsonObject>& Run = Runs[Index];
	Path.Reset(); Speeds.Reset(); Jumps.Reset(); Pending.Reset();
	for (const TSharedPtr<FJsonValue>& V : Run->GetArrayField(TEXT("path")))
	{
		const TArray<TSharedPtr<FJsonValue>>& P = V->AsArray();
		Path.Add(ToWorld(P[0]->AsNumber(), P[1]->AsNumber()));
		Speeds.Add(P.Num() > 2 ? P[2]->AsNumber() : Num(Run, TEXT("speed"), 20));
	}
	Leg = 1; Clock = 0.f; NextShot = 0.4f; bAir = false; TrickClock = -1.f; bBoostNow = false;
	Limit = Num(Run, TEXT("time"), 20);
	MaxSpeed = MaxSlip = DriftTime = BoostTime = SlowTime = Travelled = MaxDepth = 0.f; MinUp = 1.f;
	FVector Start = Path[0];
	Start.Z = Num(Run, TEXT("z"), 30) * 100;
	if (!Flag(Run, TEXT("continue")))
	{
		Car->PlaceAt(Start, Path[1] - Path[0], Num(Run, TEXT("v0"), 0));
		Car->AddBoost(-1.f);
		Car->AddBoost(Num(Run, TEXT("boost"), 0));
	}
	StartRecoveries = Car->Recoveries;
	LastPos = Car->GetActorLocation();
	Car->bAutoDrive = true;
	bRunning = true;
	if (!Car->OnLanded.IsBoundToObject(this)) Car->OnLanded.AddWeakLambda(this, [this](const FBuggyLanding& L, float Earned)
	{
		if (!bRunning || L.AirTime < 0.25f) return;
		const FVector At = Car->GetActorLocation();
		TSharedPtr<FJsonObject> J = MakeShared<FJsonObject>();
		J->SetArrayField(TEXT("takeoff"), Spot(TakeOff));
		J->SetArrayField(TEXT("landing"), Spot(At));
		J->SetNumberField(TEXT("speed"), R2(TakeOffVel.Size() / 100));
		J->SetNumberField(TEXT("climb"), R2(TakeOffVel.Z / 100));
		J->SetNumberField(TEXT("rise"), R2((Apex - TakeOff.Z) / 100));
		J->SetNumberField(TEXT("distance"), R2(FVector::Dist2D(TakeOff, At) / 100));
		J->SetNumberField(TEXT("air"), R2(L.AirTime));
		J->SetNumberField(TEXT("impact"), R2(L.Impact));
		J->SetNumberField(TEXT("flips"), R2(L.Flips));
		J->SetNumberField(TEXT("spins"), R2(L.Spins));
		J->SetBoolField(TEXT("clean"), L.bClean);
		J->SetNumberField(TEXT("earned"), R2(Earned));
		J->SetNumberField(TEXT("speed_at_landing"), R2(Car->GetState().Velocity.Size() / 100));
		Jumps.Add(MakeShared<FJsonValueObject>(J));
		Pending = J; PendingClock = 0.f;
	});
}

void ADriveTest::Steer(float Dt)
{
	const TSharedPtr<FJsonObject>& Run = Runs[Index];
	const FBuggyState& S = Car->GetState();
	const FVector At = Car->GetActorLocation();
	const float Speed = S.Velocity.Size2D() / 100;

	double Seed;
	if (Run->TryGetNumberField(TEXT("random"), Seed))
	{
		// A careless driver: mostly flat out, turning, boosting and doing tricks at random. Finds places that trap the car.
		if (Clock < Dt * 1.5f) { Dice.Initialize((int32)Seed); DiceClock = 0.f; }
		DiceClock -= Dt;
		if (DiceClock <= 0.f)
		{
			DiceClock = Dice.FRandRange(0.4f, 2.2f);
			Rolled = FBuggyInput();
			Rolled.Throttle = Dice.FRand() < 0.88f ? 1.f : -1.f;
			Rolled.Steer = Dice.FRand() < 0.35f ? 0.f : Dice.FRandRange(-1.f, 1.f);
			Rolled.Pitch = Dice.FRandRange(-1.f, 1.f);
			Rolled.bBoost = Dice.FRand() < 0.3f;
			Rolled.bDrift = Dice.FRand() < 0.3f;
		}
		Car->AutoInput = Rolled;
		return;
	}

	while (Leg < Path.Num())
	{
		const FVector A = Path[Leg - 1], B = Path[Leg];
		const FVector D = (B - A).GetSafeNormal2D();
		if (((At - B) | D) > -250.f || FVector::Dist2D(At, B) < 350.f) ++Leg; else break;
	}
	if (Leg >= Path.Num()) { EndRun(TEXT("finished")); return; }

	// Aim at a point a little ahead on the line
	const FVector A = Path[Leg - 1], B = Path[Leg];
	const FVector D = (B - A).GetSafeNormal2D();
	float Ahead = 400.f + Speed * 38.f, Done = (At - A) | D;
	FVector Aim = A + D * (Done + Ahead);
	const float Len = FVector::Dist2D(A, B);
	if (Done + Ahead > Len) Aim = Leg + 1 < Path.Num() ? B + (Path[Leg + 1] - B).GetSafeNormal2D() * FMath::Min(Done + Ahead - Len, FVector::Dist2D(B, Path[Leg + 1])) : B + D * 500.f;
	const FVector Dir = S.GroundedWheels && Speed > 3 && !S.bDrifting ? Car->GetActorForwardVector() : S.Velocity.GetSafeNormal2D();
	const float Off = FMath::FindDeltaAngleDegrees(Dir.Rotation().Yaw, (Aim - At).Rotation().Yaw);

	FBuggyInput In;
	const float Goal = Speeds[Leg];
	In.Steer = FMath::Clamp(Off / 14.f, -1.f, 1.f);
	In.Throttle = Speed < Goal ? FMath::Clamp((Goal - Speed) * 0.8f, 0.25f, 1.f) : Speed > Goal + 1.5f ? -FMath::Clamp((Speed - Goal) * 0.2f, 0.f, 1.f) : 0.1f;
	In.bBoost = Goal > 21.5f && Speed < Goal;

	// "do": list of { leg, boost, drift, trick: [pitch, steer, delay, hold] }
	const TArray<TSharedPtr<FJsonValue>>* Acts;
	bool bTrick = false;
	if (Run->TryGetArrayField(TEXT("do"), Acts)) for (const TSharedPtr<FJsonValue>& V : *Acts)
	{
		const TSharedPtr<FJsonObject> Act = V->AsObject();
		const int32 On = Num(Act, TEXT("leg"), -1);
		if (On >= 0 && On != Leg) continue;
		if (Flag(Act, TEXT("boost"))) In.bBoost = true;
		if (Flag(Act, TEXT("drift")) && S.GroundedWheels)
		{
			In.bDrift = true;
			double Fixed; if (Act->TryGetNumberField(TEXT("steer"), Fixed)) In.Steer = Fixed;
			In.Throttle = 1.f;
		}
		const TArray<TSharedPtr<FJsonValue>>* Trick;
		if (Act->TryGetArrayField(TEXT("trick"), Trick) && S.GroundedWheels == 0 && S.AirTime > (*Trick)[2]->AsNumber() && S.AirTime < (*Trick)[2]->AsNumber() + (*Trick)[3]->AsNumber())
		{
			In.bDrift = bTrick = true;
			In.Pitch = (*Trick)[0]->AsNumber(); In.Steer = (*Trick)[1]->AsNumber();
		}
	}
	if (S.GroundedWheels == 0 && !bTrick) { In.bDrift = false; In.Steer = 0.f; }
	Car->AutoInput = In;
}

void ADriveTest::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Car || Runs.IsEmpty()) { if (Runs.IsEmpty() && GetGameTimeSinceCreation() > 2) Finish(); return; }
	if (!bRunning)
	{
		Wait -= Dt;
		if (Wait > 0.f) return;
		if (++Index >= Runs.Num()) { Finish(); return; }
		StartRun();
		return;
	}
	Clock += Dt;
	const FBuggyState& S = Car->GetState();
	const FVector At = Car->GetActorLocation();
	const float Speed = S.Velocity.Size() / 100;
	const bool bNowAir = S.GroundedWheels == 0;
	if (bNowAir && !bAir) { TakeOff = At; TakeOffVel = S.Velocity; Apex = At.Z; }
	if (bNowAir) Apex = FMath::Max(Apex, At.Z);
	bAir = bNowAir;
	MaxSpeed = FMath::Max(MaxSpeed, Speed);
	if (S.bDrifting) { DriftTime += Dt; MaxSlip = FMath::Max(MaxSlip, FMath::Abs(S.SlipAngle)); }
	if (S.bBoosting) BoostTime += Dt;
	if (Clock > 1.5f && Speed < 2.f) SlowTime += Dt;
	MinUp = FMath::Min(MinUp, (float)Car->GetActorUpVector().Z);
	MaxDepth = FMath::Max(MaxDepth, S.WaterDepth);
	Travelled += FVector::Dist2D(At, LastPos) / 100;
	LastPos = At;
	if (Pending)
	{
		PendingClock += Dt;
		if (PendingClock > 0.8f)
		{
			Pending->SetNumberField(TEXT("speed_after"), R2(Speed));
			Pending->SetNumberField(TEXT("up_after"), R2(Car->GetActorUpVector().Z));
			Pending.Reset();
		}
	}
	Trace += FString::Printf(TEXT("%s,%.3f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%d,%.2f,%d,%.1f,%.2f,%.2f,%.2f,%.2f,%.2f,%.1f,%.1f,%.1f,%.1f\n"),
		*Runs[Index]->GetStringField(TEXT("name")), Clock, At.X / 100, -At.Y / 100, At.Z / 100, Speed, S.Velocity.Z / 100, Car->GetActorUpVector().Z, S.GroundedWheels, S.AirTime,
		(int32)S.Ground, S.SlipAngle, S.Boost, S.AirFlips, S.AirSpins, Car->AutoInput.Throttle, Car->AutoInput.Steer, S.Wheels[0].Lift, S.Wheels[1].Lift, S.Wheels[2].Lift, S.Wheels[3].Lift);
	if (ShotEvery > 0.f && Clock >= NextShot)
	{
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("DriveTests/shots/%s_%05.2f.png"), *Runs[Index]->GetStringField(TEXT("name")), Clock), true, false);
		NextShot = Clock + ShotEvery;
	}
	Steer(Dt);
	if (bRunning && Clock > Limit) EndRun(TEXT("out of time"));
}

void ADriveTest::EndRun(const TCHAR* Why)
{
	TSharedPtr<FJsonObject> R = MakeShared<FJsonObject>();
	R->SetStringField(TEXT("name"), Runs[Index]->GetStringField(TEXT("name")));
	R->SetStringField(TEXT("result"), Why);
	R->SetNumberField(TEXT("time"), R2(Clock));
	R->SetNumberField(TEXT("travelled"), R2(Travelled));
	R->SetNumberField(TEXT("max_speed"), R2(MaxSpeed));
	R->SetNumberField(TEXT("drift_time"), R2(DriftTime));
	R->SetNumberField(TEXT("max_slip"), R2(MaxSlip));
	R->SetNumberField(TEXT("boost_time"), R2(BoostTime));
	R->SetNumberField(TEXT("boost_left"), R2(Car->GetState().Boost));
	R->SetNumberField(TEXT("slow_time"), R2(SlowTime));
	R->SetNumberField(TEXT("recoveries"), Car->Recoveries - StartRecoveries);
	R->SetNumberField(TEXT("most_tilted"), R2(MinUp));
	R->SetNumberField(TEXT("water_depth"), R2(MaxDepth / 100));
	R->SetArrayField(TEXT("jumps"), Jumps);
	Report.Add(MakeShared<FJsonValueObject>(R));
	bRunning = false;
	Wait = 0.1f;
	Car->AutoInput = FBuggyInput();
}

void ADriveTest::Finish()
{
	const FString Dir = FPaths::ProjectSavedDir() / TEXT("DriveTests");
	FString Tag = TEXT("last"), Json;
	FParse::Value(FCommandLine::Get(), TEXT("DriveTag="), Tag);
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetArrayField(TEXT("runs"), Report);
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Json));
	FFileHelper::SaveStringToFile(Json, *(Dir / Tag + TEXT(".json")));
	FFileHelper::SaveStringToFile(Trace, *(Dir / Tag + TEXT(".csv")));
	UE_LOG(LogTemp, Display, TEXT("DriveTest: done, %d runs"), Report.Num());
	Runs.Reset(); Report.Reset();
	SetActorTickEnabled(false);
	FPlatformMisc::RequestExit(false);
}
