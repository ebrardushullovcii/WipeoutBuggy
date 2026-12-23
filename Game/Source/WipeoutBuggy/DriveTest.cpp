#include "DriveTest.h"
#include "BuggyPawn.h"
#include "EngineSound.h"
#include "Dom/JsonObject.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"
#include "Audio.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/App.h"
#include "GameFramework/PlayerController.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "Widgets/SViewport.h"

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
	FParse::Value(FCommandLine::Get(), TEXT("DriveVideo="), Video);
	FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), FFmpeg);
	if (Names == TEXT("buttons")) { bButtons = true; return; }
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

void ADriveTest::EndPlay(const EEndPlayReason::Type Reason)
{
#if PLATFORM_WINDOWS
	if (Pipe) { _pclose(Pipe); Pipe = nullptr; }
#endif
	Super::EndPlay(Reason);
}

void ADriveTest::Film()
{
#if PLATFORM_WINDOWS
	UGameViewportClient* View = GetWorld()->GetGameViewport();
	const TSharedPtr<SViewport> Screen = View ? View->GetGameViewportWidget() : nullptr;
	if (!Screen) return;
	TArray<FColor> Pixels;
	FIntVector Size;
	if (!FSlateApplication::Get().TakeScreenshot(Screen.ToSharedRef(), Pixels, Size) || Pixels.IsEmpty()) return;
	const int32 Rate = FMath::RoundToInt(1.0 / FApp::GetFixedDeltaTime());
	if (!Pipe)
	{
		const FString Command = FString::Printf(TEXT("\"\"%s\" -y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r %d -i - -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p \"%s\"\""), *FFmpeg, Size.X, Size.Y, Rate, *Video);
		Pipe = _wpopen(*Command, L"wb");
		if (!Pipe) { UE_LOG(LogTemp, Error, TEXT("DriveTest: cannot start %s"), *FFmpeg); Video.Reset(); return; }
	}
	fwrite(Pixels.GetData(), sizeof(FColor), Pixels.Num(), Pipe);
	Car->GetSound()->Render(Track, 48000 / Rate, 48000);
	++Frames;
#endif
}

// -DriveTest=buttons presses the real keys and gamepad buttons one by one and checks that the car answers.
void ADriveTest::PressButtons(float Dt)
{
	struct FStep { const TCHAR* Name; TArray<TPair<FKey, float>> Keys; float Time; bool bReset; TFunction<bool()> Passed; };
	const FBuggyState& S = Car->GetState();
	const auto Turned = [this] { return FMath::FindDeltaAngleDegrees(ButtonYaw, (float)Car->GetActorRotation().Yaw); };
	const auto Speed = [this] { return Car->GetState().ForwardSpeed / 100.f; };
	const TArray<FStep> Steps = {
		{ TEXT("W drives"), { { EKeys::W, 1 } }, 2.f, true, [&] { return Speed() > 8; } },
		{ TEXT("W + D turns right"), { { EKeys::W, 1 }, { EKeys::D, 1 } }, 0.9f, false, [&] { return Turned() > 25; } },
		{ TEXT("W + A turns left"), { { EKeys::W, 1 }, { EKeys::A, 1 } }, 0.9f, false, [&] { return Turned() < -15; } },
		{ TEXT("Space + A drifts"), { { EKeys::W, 1 }, { EKeys::A, 1 }, { EKeys::SpaceBar, 1 } }, 0.7f, false, [&] { return Car->GetState().bDrifting; } },
		{ TEXT("Shift boosts"), { { EKeys::W, 1 }, { EKeys::LeftShift, 1 } }, 0.6f, true, [&] { return Car->GetState().bBoosting; } },
		{ TEXT("S brakes and reverses"), { { EKeys::S, 1 } }, 3.f, false, [&] { return Speed() < -3; } },
		{ TEXT("R puts the car back"), { { EKeys::R, 1 } }, 0.3f, false, [&] { return Car->Recoveries > 0; } },
		{ TEXT("Right trigger drives"), { { EKeys::Gamepad_RightTriggerAxis, 1 } }, 2.f, true, [&] { return Speed() > 8; } },
		{ TEXT("Left stick turns right"), { { EKeys::Gamepad_RightTriggerAxis, 1 }, { EKeys::Gamepad_LeftX, 1 } }, 0.9f, false, [&] { return Turned() > 25; } },
		{ TEXT("X drifts"), { { EKeys::Gamepad_RightTriggerAxis, 1 }, { EKeys::Gamepad_LeftX, -1 }, { EKeys::Gamepad_FaceButton_Left, 1 } }, 0.9f, false, [&] { return Car->GetState().bDrifting; } },
		{ TEXT("A boosts"), { { EKeys::Gamepad_RightTriggerAxis, 1 }, { EKeys::Gamepad_FaceButton_Bottom, 1 } }, 0.6f, true, [&] { return Car->GetState().bBoosting; } },
		{ TEXT("Left trigger brakes and reverses"), { { EKeys::Gamepad_LeftTriggerAxis, 1 } }, 3.f, false, [&] { return Speed() < -3; } },
	};
	APlayerController* PC = UGameplayStatics::GetPlayerController(this, 0);
	const auto Send = [&](const FStep& Step, bool bDown)
	{
		for (const TPair<FKey, float>& K : Step.Keys)
			PC->InputKey(FInputKeyEventArgs::CreateSimulated(K.Key, K.Key.IsAxis1D() ? IE_Axis : bDown ? IE_Pressed : IE_Released, bDown ? K.Value : 0.f));
	};
	ButtonClock -= Dt;
	const bool bAxis = ButtonStep >= 0 && ButtonStep < Steps.Num();
	if (bAxis) for (const TPair<FKey, float>& K : Steps[ButtonStep].Keys) if (K.Key.IsAxis1D()) PC->InputKey(FInputKeyEventArgs::CreateSimulated(K.Key, IE_Axis, K.Value));
	if (ButtonStep < 0 ? GetGameTimeSinceCreation() < 1.5f : ButtonClock > 0.f) return;
	if (bAxis)
	{
		UE_LOG(LogTemp, Display, TEXT("DriveTest button: %s: %s (%.1f m/s, turned %.0f)"), Steps[ButtonStep].Passed() ? TEXT("ok") : TEXT("FAILED"), Steps[ButtonStep].Name, Speed(), Turned());
		Send(Steps[ButtonStep], false);
	}
	if (++ButtonStep >= Steps.Num()) { bButtons = false; Finish(); return; }
	if (Steps[ButtonStep].bReset) { Car->PlaceAt(ToWorld(-196, 40), FVector(0, 1, 0)); Car->AddBoost(1.f); }
	ButtonYaw = Car->GetActorRotation().Yaw;
	ButtonClock = Steps[ButtonStep].Time;
	Send(Steps[ButtonStep], true);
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
	Leg = 1; DriftHold = 0.f; Clock = 0.f; NextShot = 0.4f; bAir = false; TrickClock = -1.f; bBoostNow = false;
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
	StartTroubles = Car->Troubles.Num();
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
	if (Leg >= Path.Num() && (S.GroundedWheels < 3 || Pending)) { Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = 0.3f; return; }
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
	// "drift": true slides through every real corner on the route
	if (Flag(Run, TEXT("drift")) && S.GroundedWheels)
	{
		float Left = 2100.f;
		FVector Far = At;
		for (int32 i = Leg; i < Path.Num() && Left > 0.f; ++i)
		{
			const double Step = FVector::Dist2D(Far, Path[i]);
			Far = Step > Left ? Far + (Path[i] - Far).GetSafeNormal2D() * Left : Path[i];
			Left -= Step;
		}
		const float Bend = FMath::FindDeltaAngleDegrees(S.Velocity.Rotation().Yaw, (Far - At).Rotation().Yaw);
		if (FMath::Abs(Bend) > 8.f) DriftHold = FMath::Sign(Bend);
		else if (FMath::Abs(Bend) < 3.f || Bend * DriftHold < 0) DriftHold = 0.f;
		if (DriftHold != 0.f)
		{
			In.bDrift = true;
			In.Throttle = 1.f;
			In.Steer = FMath::Clamp(Bend / 14.f, -1.f, 1.f);
			if (!S.bDrifting) In.Steer = DriftHold;
		}
	}
	if (S.GroundedWheels == 0 && !bTrick) { In.bDrift = false; In.Steer = 0.f; }
	Car->AutoInput = In;
}

void ADriveTest::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Car || (Runs.IsEmpty() && !bButtons)) { if (Runs.IsEmpty() && GetGameTimeSinceCreation() > 2) Finish(); return; }
	if (bButtons) { PressButtons(Dt); return; }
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
	if (!Video.IsEmpty()) Film();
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
	TArray<TSharedPtr<FJsonValue>> Where;
	for (int32 i = StartTroubles; i < Car->Troubles.Num(); ++i) Where.Add(MakeShared<FJsonValueString>(Car->Troubles[i]));
	R->SetArrayField(TEXT("troubles"), Where);
	R->SetNumberField(TEXT("most_tilted"), R2(MinUp));
	R->SetNumberField(TEXT("water_depth"), R2(MaxDepth / 100));
	R->SetArrayField(TEXT("jumps"), Jumps);
	Report.Add(MakeShared<FJsonValueObject>(R));
	bRunning = false;
	Wait = Video.IsEmpty() ? 0.1f : 0.f;
	Car->AutoInput = FBuggyInput();
}

void ADriveTest::Finish()
{
	if (Track.Num())
	{
		// A plain 16-bit mono WAV next to the video, joined afterwards by Record-Drive.ps1.
		TArray<int16> Pcm;
		for (float S : Track) Pcm.Add((int16)(FMath::Clamp(S, -1.f, 1.f) * 32000));
		TArray<uint8> Wav;
		SerializeWaveFile(Wav, (const uint8*)Pcm.GetData(), Pcm.Num() * 2, 1, 48000);
		FFileHelper::SaveArrayToFile(Wav, *(FPaths::ChangeExtension(Video, TEXT("wav"))));
	}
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
