#include "DriveTest.h"
#include "InTheWay.h"
#include "BuggyPawn.h"
#include "Finds.h"
#include "BuildRules.h"
#include "Arsenal.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "PutBack.h"
#include "EngineSound.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "Sea.h"
#include "TunePanel.h"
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
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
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
	FString CarName;
	if (FParse::Value(FCommandLine::Get(), TEXT("Car="), CarName))
	{
		UTunePanel* P = GetGameInstance()->GetSubsystem<UTunePanel>();
		UE_LOG(LogTemp, Display, TEXT("DriveTest: switching cars and back %s"), P->CheckCars() ? TEXT("gives exactly the old numbers") : TEXT("FAILED"));
		P->PickCar(CarName == TEXT("new") ? 0 : CarName == TEXT("full") ? 2 : 1);
		UE_LOG(LogTemp, Display, TEXT("DriveTest: car %s, top speed %.1f"), *CarName, UBuggyTuning::Get().TopSpeed);
	}
	// -Tune=RollGuard=0+BoostTopSpeed=30 tries other driving numbers for this session only
	FString Tune;
	if (FParse::Value(FCommandLine::Get(), TEXT("Tune="), Tune))
	{
		TArray<FString> List; Tune.ParseIntoArray(List, TEXT("+"));
		UBuggyTuning* T = GetMutableDefault<UBuggyTuning>();
		for (const FString& One : List)
		{
			FString Key, Value; One.Split(TEXT("="), &Key, &Value);
			const FProperty* P = T->GetClass()->FindPropertyByName(*Key);
			if (P) P->ImportText_InContainer(*Value, T, T, PPF_None);
			UE_LOG(LogTemp, Display, TEXT("DriveTest: %s %s = %s"), P ? TEXT("trying") : TEXT("UNKNOWN"), *Key, *Value);
		}
	}
	if (Names == TEXT("buttons")) { bButtons = true; return; }
	// -DriveWater=-50 puts the water at this height in metres, for example to drive over the dry floor of the giant dam's lake
	float Water = 0.f;
	if (FParse::Value(FCommandLine::Get(), TEXT("DriveWater="), Water))
	{
		for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) It->WaterLevel = Water * 100.f;
		if (ASea* Sea = ASea::Get(GetWorld())) Sea->SetLevel(Water * 100.f);
	}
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
		{ TEXT("Space alone brakes"), { { EKeys::SpaceBar, 1 } }, 1.4f, false, [&] { return FMath::Abs(Speed()) < 4; } },
		{ TEXT("Shift boosts"), { { EKeys::W, 1 }, { EKeys::LeftShift, 1 } }, 0.6f, true, [&] { return Car->GetState().bBoosting; } },
		{ TEXT("S brakes and reverses"), { { EKeys::S, 1 } }, 3.f, false, [&] { return Speed() < -3; } },
		{ TEXT("R puts the car back"), { { EKeys::R, 1 } }, 0.3f, false, [&] { return Car->Recoveries > 0; } },
		{ TEXT("Right trigger drives"), { { EKeys::Gamepad_RightTriggerAxis, 1 } }, 2.f, true, [&] { return Speed() > 8; } },
		{ TEXT("Left stick turns right"), { { EKeys::Gamepad_RightTriggerAxis, 1 }, { EKeys::Gamepad_LeftX, 1 } }, 0.9f, false, [&] { return Turned() > 25; } },
		{ TEXT("B drifts"), { { EKeys::Gamepad_RightTriggerAxis, 1 }, { EKeys::Gamepad_LeftX, -1 }, { EKeys::Gamepad_FaceButton_Right, 1 } }, 0.9f, false, [&] { return Car->GetState().bDrifting; } },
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

// "props": [kind, metres along the first leg, side (-1 left, 1 right), degrees turned]
void ADriveTest::PlaceProps(const TArray<TSharedPtr<FJsonValue>>& List)
{
	const FVector Along = (Path[1] - Path[0]).GetSafeNormal2D(), Right(-Along.Y, Along.X, 0);
	for (const TSharedPtr<FJsonValue>& V : List)
	{
		const TArray<TSharedPtr<FJsonValue>>& P = V->AsArray();
		// A level test track above the map. Optionally put a kerb or a
		// short ramp across it, independent of the terrain beneath.
		if (P[0]->AsString() == TEXT("plate"))
		{
			const FVector Origin = Path[0] + FVector(0, 0, 15000);
			const auto Box = [&](const FVector& At, const FVector& Size, float Pitch)
			{
				AStaticMeshActor* A = GetWorld()->SpawnActor<AStaticMeshActor>(At, FRotator(Pitch, Along.Rotation().Yaw, 0));
				A->SetMobility(EComponentMobility::Movable);
				A->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
				A->SetActorScale3D(Size);
				A->GetStaticMeshComponent()->SetCollisionProfileName(TEXT("BlockAll"));
				Props.Add(A);
			};
			Box(Origin + Along * 8000. - FVector(0, 0, 50), FVector(200, 20, 1), 0);
			const double Height = P[1]->AsNumber();
			if (Height > 0.) Box(Origin + Along * 1300. + FVector(0, 0, Height - 50.), FVector(10, 18, 1), P[2]->AsNumber());
			continue;
		}
		const bool bBank = P[0]->AsString() == TEXT("bank");
		const float Side = P[2]->AsNumber(), Turn = P[3]->AsNumber();
		FVector At = Path[0] + Along * P[1]->AsNumber() * 100. + Right * Side * (bBank ? 215. : 105.);
		FHitResult Hit;
		if (GetWorld()->LineTraceSingleByChannel(Hit, At + FVector(0, 0, 5000), At - FVector(0, 0, 5000), ECC_Vehicle)) At.Z = Hit.ImpactPoint.Z;
		// The bank climbs forward and outward like the edge of a road. The bump is a log across the wheels of one side.
		const FRotator Yaw(0, Along.Rotation().Yaw + Turn, 0);
		const FQuat Rot = bBank ? Yaw.Quaternion() * FQuat(FRotator(5, 0, 0)) * FQuat(FVector::ForwardVector, FMath::DegreesToRadians(Side * 27.f)) : Yaw.Quaternion() * FQuat(FRotator(0, 0, 90));
		AStaticMeshActor* A = GetWorld()->SpawnActor<AStaticMeshActor>(At + FVector(0, 0, bBank ? 20 : -78), Rot.Rotator());
		A->SetMobility(EComponentMobility::Movable);
		A->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, bBank ? TEXT("/Engine/BasicShapes/Cube.Cube") : TEXT("/Engine/BasicShapes/Cylinder.Cylinder")));
		A->SetActorScale3D(bBank ? FVector(13, 4, .6) : FVector(2.4, 2.4, 1.5));
		A->GetStaticMeshComponent()->SetCollisionProfileName(TEXT("BlockAll"));
		Props.Add(A);
	}
}

void ADriveTest::StartRun()
{
	// -DrivePanel opens the F1 menu and turns a page with every run
	if (FParse::Param(FCommandLine::Get(), TEXT("DrivePanel")))
	{
		UTunePanel* P = GetGameInstance()->GetSubsystem<UTunePanel>();
		P->Key(Index == 0 ? EKeys::F1 : EKeys::Tab);
		for (int32 i = 0; i < Index; ++i) P->Key(EKeys::Down);
	}
	const TSharedPtr<FJsonObject>& Run = Runs[Index];
	Path.Reset(); Speeds.Reset(); Jumps.Reset(); Pending.Reset();
	if (ARoundController* PC = Cast<ARoundController>(GetWorld()->GetFirstPlayerController()))
	{
		ARoundGame* Round = PC->GetRound();
		// Optional round fixtures, set once. [kind, x, y, path, tier]
		// or [kind, site number, path, tier] for a marked square.
		const TArray<TSharedPtr<FJsonValue>>* List;
		if (Round && Index == 0 && Run->TryGetArrayField(TEXT("towers"), List))
		{
			const int32 Was = Round->Xp;
			Round->Xp = 100000;
			for (const TSharedPtr<FJsonValue>& Value : *List)
			{
				const auto& Row = Value->AsArray();
				if (Row.Num() != 4 && Row.Num() != 5) continue;
				const FName Kind(*Row[0]->AsString());
				const int32 Branch = int32(Row[Row.Num() - 2]->AsNumber());
				const int32 Tier = int32(Row.Last()->AsNumber());
				if (Branch < 0 || Branch > 1 || Tier < 0 || Tier > 6) continue;
				ATowerActor* T = Row.Num() == 4 ? Round->Build(int32(Row[1]->AsNumber()) - 1, Kind)
					: Round->BuildAt(FBuildRules::Check(*Round, ToGame(Row[1]->AsNumber(), Row[2]->AsNumber()), Kind), Kind);
				if (T) for (int32 k = 0; k < Tier; ++k) Round->PayUpgrade(*T, Branch);
				if (!T || T->Tier[Branch] != Tier) UE_LOG(LogTemp, Error, TEXT("DriveTest: missing tower %s"), *Kind.ToString());
			}
			Round->Xp = Was;
		}
		if (Round && Run->TryGetArrayField(TEXT("give"), List))
		{
			for (const TSharedPtr<FJsonValue>& Value : *List)
			{
				const auto& Row = Value->AsArray();
				if (Row.Num() == 2) Round->Arms()->Load.Give(FName(*Row[0]->AsString()), int32(Row[1]->AsNumber()));
			}
			Round->Arms()->Refresh();
		}
		if (Run->HasField(TEXT("fit")))
		{
			AFinds::bFitGround = Flag(Run, TEXT("fit"));
			if (AFinds* F = AFinds::Of(Round)) F->FitGround();
		}
	}
	if (Run->HasField(TEXT("car")) && Car->Model().Name != FName(*Run->GetStringField(TEXT("car"))))
		Car->DriveThis(FName(*Run->GetStringField(TEXT("car"))));
	if (Run->HasField(TEXT("size"))) Car->SetSize(Num(Run, TEXT("size"), 1));
	if (Run->HasField(TEXT("calm")))
	{
		FBuggySim::CalmLanding = Num(Run, TEXT("calm"), 1);
		ABuggyPawn::bUprightWaits = FBuggySim::CalmLanding > 0.f;
		FBuggyLanding::BigAirMetres = Num(Run, TEXT("big_air_metres"), FBuggySim::CalmLanding > 0.f ? 15. : 0.);
	}
	Car->Touched.Reset();
	for (const TSharedPtr<FJsonValue>& V : Run->GetArrayField(TEXT("path")))
	{
		const TArray<TSharedPtr<FJsonValue>>& P = V->AsArray();
		Path.Add(ToWorld(P[0]->AsNumber(), P[1]->AsNumber()));
		Speeds.Add(P.Num() > 2 ? P[2]->AsNumber() : Num(Run, TEXT("speed"), 20));
	}
	Rollovers = 0; bOver = false;
	const TArray<TSharedPtr<FJsonValue>>* Things;
	if (Run->TryGetArrayField(TEXT("props"), Things)) PlaceProps(*Things);
	StandTime = 0.f; Stands = 0; StartHops = Car->TotalHops; GasAtTakeoff = 1.f;
	Loose.Reset(); LooseClock = LooseStep = LooseFar = LooseWas = 0.f; LooseNear = 1e9f; LooseThrown = 0;
	CamJumps = CamInside = 0; CamWorst = 0.f; CamNear = 1e9f; CamNearBy.Reset(); CamSpots.Reset(); LastCam = FVector::ZeroVector; CamRecoveries = Car->Recoveries;
	WeaveSide = 1.f; WeaveClock = Num(Run, TEXT("weave"), 0) * 0.5f; WeaveWorst = WeaveSum = 0.f; SlowestWeave = 1000.f; Weaves = 0; bWeaveDone = bWeaveStraight = true; WeaveStraight = 0.f;
	Leg = 1; DriftHold = 0.f; Clock = 0.f; NextShot = 0.4f; bAir = false; TrickClock = -1.f; bBoostNow = false;
	Limit = Num(Run, TEXT("time"), 20);
	SwapNote.Reset(); SwapSince = -1.f; SwapFrames = 0; SwapAt = -1.f;
	if (const TSharedPtr<FJsonObject>* Change; Run->TryGetObjectField(TEXT("swap"), Change)) SwapAt = Num(*Change, TEXT("at"), 3);
	MaxSpeed = MaxSlip = DriftTime = BoostTime = SlowTime = Travelled = MaxDepth = MaxSide = 0.f; MinUp = 1.f;
	FVector Start = Path[0];
	Start.Z = Num(Run, TEXT("z"), 30) * 100;
	if (!Flag(Run, TEXT("continue")))
	{
		Car->PlaceAt(Start, Path[1] - Path[0], Num(Run, TEXT("v0"), 0));
		if (Run->HasField(TEXT("gas")))
		{
			Car->AutoInput = FBuggyInput();
			Car->AutoInput.Throttle = Num(Run, TEXT("gas"), 0);
			Car->LatchAutoInput();
		}
		Car->AddBoost(-1.f);
		Car->AddBoost(Num(Run, TEXT("boost"), 0));
	}
	// -DriveSize=1.8 is the car in Giant mode at its last level.
	if (float Big = 1.f; FParse::Value(FCommandLine::Get(), TEXT("DriveSize="), Big)) Car->SetSize(Big);
	if (const double Up = Num(Run, TEXT("toss"), 0)) GasAtTakeoff = 0.f, Car->Toss((Path[1] - Path[0]).GetSafeNormal2D() * Num(Run, TEXT("v0"), 0) * 100. + FVector(0, 0, Up * 100.));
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
		J->SetBoolField(TEXT("big_air"), L.bClean && L.BigAir());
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

	double Gas;
	if (Run->TryGetNumberField(TEXT("gas"), Gas))
	{
		Car->AutoInput = FBuggyInput();
		Car->AutoInput.Throttle = Gas;
		return;
	}

	double Seed;
	if (Run->TryGetNumberField(TEXT("random"), Seed))
	{
		// A careless driver: mostly flat out, turning, boosting and doing tricks at random. Finds places that trap the car.
		if (Clock < Dt * 1.5f) { Dice.Initialize((int32)Seed); DiceClock = StillClock = 0.f; StillAt = At; }
		DiceClock -= Dt;
		if (DiceClock <= 0.f)
		{
			DiceClock = Dice.FRandRange(0.4f, 2.2f);
			Rolled = FBuggyInput();
			Rolled.Throttle = Dice.FRand() < 0.88f ? 1.f : -1.f;
			Rolled.Steer = Dice.FRand() < 0.35f ? 0.f : Dice.FRandRange(-1.f, 1.f);
			Rolled.bBoost = Dice.FRand() < 0.3f;
			Rolled.bDrift = Dice.FRand() < 0.3f;
		}
		// Two seconds on the same spot, for example with the nose against a house: he goes the other way for a moment, like a person would.
		// The dice stay as they are, so a run that never gets stuck is exactly the same as before.
		if (FVector::Dist2D(At, StillAt) > 150.f) { StillAt = At; StillClock = 0.f; }
		else if ((StillClock += Dt) > 2.f)
		{
			const float Was = Rolled.Throttle, Turned = Rolled.Steer;
			Rolled = FBuggyInput(); Rolled.Throttle = Was < 0.f ? 1.f : -1.f; Rolled.Steer = -Turned;
			DiceClock = 1.5f; StillClock = 0.f;
		}
		Car->AutoInput = Rolled;
		return;
	}

	const TArray<TSharedPtr<FJsonValue>>* Held;
	if (Run->TryGetArrayField(TEXT("hold"), Held))
	{
		// Space held from half a second in, with fixed gas and steering.
		FBuggyInput H;
		H.bDrift = Clock > 0.5f;
		H.Throttle = H.bDrift ? (*Held)[0]->AsNumber() : 1.f;
		H.Steer = H.bDrift ? (*Held)[1]->AsNumber() : 0.f;
		Car->AutoInput = H;
		return;
	}

	double Weave;
	if (Run->TryGetNumberField(TEXT("weave"), Weave))
	{
		// Drift held all the way while the steering flips from side to side.
		FBuggyInput W;
		W.Throttle = 1.f; W.bDrift = true;
		WeaveClock += Dt;
		const float Over = -S.SlipAngle * WeaveSide;
		if (!bWeaveStraight && Over >= 0.f) { bWeaveStraight = true; WeaveStraight += WeaveClock; }
		if (!bWeaveDone && Over > 30.f) { bWeaveDone = true; ++Weaves; WeaveSum += WeaveClock; WeaveWorst = FMath::Max(WeaveWorst, WeaveClock); }
		if (Clock > 2.f && S.GroundedWheels) SlowestWeave = FMath::Min(SlowestWeave, S.Velocity.Size() / 100.f);
		if (WeaveClock >= Weave) { WeaveSide = -WeaveSide; WeaveClock = 0.f; bWeaveDone = bWeaveStraight = false; }
		W.Steer = WeaveSide * Num(Run, TEXT("stick"), 1);
		Car->AutoInput = W;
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

	// "do": list of { leg, boost, drift, air_boost: [from, until], trick: [pitch, steer, delay, hold] }
	const TArray<TSharedPtr<FJsonValue>>* Acts;
	bool bTrick = false, bPlanned = false;
	if (Run->TryGetArrayField(TEXT("do"), Acts)) for (const TSharedPtr<FJsonValue>& V : *Acts)
	{
		const TSharedPtr<FJsonObject> Act = V->AsObject();
		const int32 On = Num(Act, TEXT("leg"), -1);
		if (On >= 0 && On != Leg) continue;
		if (Flag(Act, TEXT("boost"))) In.bBoost = true;
		// "air_boost": [from, until] boosts between these times in the air.
		const TArray<TSharedPtr<FJsonValue>>* AirBoost;
		if (Act->TryGetArrayField(TEXT("air_boost"), AirBoost) && S.GroundedWheels == 0 && S.AirTime > (*AirBoost)[0]->AsNumber() && S.AirTime < (*AirBoost)[1]->AsNumber()) In.bBoost = true;
		if (Flag(Act, TEXT("drift")) && S.GroundedWheels)
		{
			In.bDrift = true;
			double Fixed; if (Act->TryGetNumberField(TEXT("steer"), Fixed)) In.Steer = Fixed;
			In.Throttle = 1.f;
		}
		const TArray<TSharedPtr<FJsonValue>>* Trick;
		bPlanned |= Act->HasField(TEXT("trick"));
		if (Act->TryGetArrayField(TEXT("trick"), Trick) && S.GroundedWheels == 0 && S.AirTime > (*Trick)[2]->AsNumber() && S.AirTime < (*Trick)[2]->AsNumber() + (*Trick)[3]->AsNumber())
		{
			bTrick = true;
			In.Throttle = (*Trick)[0]->AsNumber(); In.Steer = (*Trick)[1]->AsNumber();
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
	if (S.GroundedWheels == 0 && !bTrick)
	{
		// In the air the gas stays down, as with a real player. Runs with a planned trick let go first.
		In.bDrift = false; In.Steer = 0.f;
		In.Throttle = bPlanned || Flag(Run, TEXT("let_go")) || GasAtTakeoff <= 0.05f ? 0.f : 1.f;
	}
	else if (S.GroundedWheels) GasAtTakeoff = In.Throttle;
	Car->AutoInput = In;
}

void ADriveTest::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Car) Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Car || (Runs.IsEmpty() && !bButtons)) { if (Runs.IsEmpty() && GetGameTimeSinceCreation() > 2) Finish(); return; }
	if (bButtons) { PressButtons(Dt); return; }
	// -DriveAir=0.4 gives this share of gravity in the air, and -DriveFlip=4 starts flips only on jumps this long, like the trick of the moon, which only runs in a round.
	FMapForces Place;
	if (FParse::Value(FCommandLine::Get(), TEXT("DriveAir="), Place.AirGravity) | FParse::Value(FCommandLine::Get(), TEXT("DriveFlip="), Place.FlipMinAir)) Car->SetPlace(Place);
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
	// Every full second of giving gas without getting anywhere is written down with its place.
	StandTime = FMath::Abs(Car->AutoInput.Throttle) > 0.5f && (!Car->AutoInput.bDrift || FMath::Abs(Car->AutoInput.Steer) > 0.25f) && Speed < 1.f && Clock > 0.8f ? StandTime + Dt : 0.f;
	if (StandTime >= 1.f) { StandTime = 0.f; ++Stands; if (CamSpots.Num() < 12) CamSpots.Add(FString::Printf(TEXT("stood still for a second at %.0f, %.0f"), At.X / 100, -At.Y / 100)); }
	// Tipped over sideways: the side axis points far up or down. Flips keep it level, so they don't count.
	const float OnSide = FMath::Abs(Car->GetActorRightVector().Z);
	if (!bOver && OnSide > 0.8f) { bOver = true; ++Rollovers; if (CamSpots.Num() < 12) CamSpots.Add(FString::Printf(TEXT("rolled over at %.0f, %.0f after %.1f s at %.0f m/s, touched %s"), At.X / 100, -At.Y / 100, Clock, Speed, *Car->Touched)); }
	else if (OnSide < 0.35f && Car->GetActorUpVector().Z > 0.f) bOver = false;
	MaxSide = FMath::Max(MaxSide, OnSide);
	MinUp = FMath::Min(MinUp, (float)Car->GetActorUpVector().Z);
	MaxDepth = FMath::Max(MaxDepth, S.WaterDepth);
	// A car change in the middle of a run, the way the F1 menu does it: a slide goes on, the car doesn't brake, and one that stands or drives straight neither hops nor begins to slide.
	// How far the nose points off the way the car really goes, in degrees. Not the driving model's own number, which starts again with the new car.
	const FVector SwapNose = Car->GetActorForwardVector();
	const float SwapOff = S.Velocity.Size2D() < 100.f ? 0.f : float(FMath::Abs(FMath::RadiansToDegrees(FMath::Atan2(SwapNose.X * S.Velocity.Y - SwapNose.Y * S.Velocity.X, SwapNose.X * S.Velocity.X + SwapNose.Y * S.Velocity.Y))));
	if (SwapAt >= 0.f && SwapSince < 0.f && Clock >= SwapAt && S.GroundedWheels > 0)
	{
		const FString To = Runs[Index]->GetObjectField(TEXT("swap"))->GetStringField(TEXT("car"));
		SwapBack = Car->Model().Name;
		SwapNote = MakeShared<FJsonObject>();
		SwapNote->SetStringField(TEXT("from"), SwapBack.ToString()); SwapNote->SetStringField(TEXT("to"), To);
		SwapNote->SetNumberField(TEXT("at"), R2(Clock));
		SwapNote->SetNumberField(TEXT("speed_before"), R2(Speed)); SwapNote->SetNumberField(TEXT("slip_before"), R2(S.SlipAngle)); SwapNote->SetNumberField(TEXT("slide_before"), R2(SwapOff));
		SwapSpeed = SwapSlowest = SwapFastest = Speed; SwapSlip = SwapLeastSlip = SwapMostSlip = SwapOff; SwapSlid = SwapRise = SwapWorldRise = 0.f; bSwapSawRoad = true; SwapSince = 0.f; SwapFrames = 0;
		SwapNote->SetBoolField(TEXT("sliding_before"), S.bDrifting);
		Car->DriveThis(FName(*To));
	}
	else if (SwapNote && SwapSince >= 0.f && SwapSince < 1.f)
	{
		if (SwapFrames++ == 0)
		{
			SwapNote->SetStringField(TEXT("car_after"), Car->Model().Name.ToString());
			SwapNote->SetNumberField(TEXT("speed_next"), R2(Speed)); SwapNote->SetNumberField(TEXT("slip_next"), R2(S.SlipAngle)); SwapNote->SetNumberField(TEXT("slide_next"), R2(SwapOff)); SwapNote->SetBoolField(TEXT("sliding_next"), S.bDrifting);
			SwapFloor = float(At.Z); // Keep the old world-space reading alongside the clearance above the road.
		}
		SwapSince += Dt; SwapSlowest = FMath::Min(SwapSlowest, Speed); SwapFastest = FMath::Max(SwapFastest, Speed);
		SwapLeastSlip = FMath::Min(SwapLeastSlip, SwapOff); SwapMostSlip = FMath::Max(SwapMostSlip, SwapOff); SwapWorldRise = FMath::Max(SwapWorldRise, float(At.Z) - SwapFloor);
		// The drift test climbs the beach during this second. A car following the road has not hopped.
		FVector Road, Up;
		const FCarModel& Model = Car->Model();
		const FCollisionQueryParams Query(SCENE_QUERY_STAT(SwapGround), true, Car.Get());
		if (PutBack::Floor(*GetWorld(), At, 20000.f, Model.HullHeight + Model.Roof.Z + Model.RoofSize.X, Query, Road, Up))
			SwapRise = FMath::Max(SwapRise, PutBack::AboveRest(At, Road, Up, Model.HullHeight));
		else bSwapSawRoad = false;
		if (S.bDrifting) SwapSlid += Dt;
		if (SwapSince >= 1.f)
		{
			SwapNote->SetNumberField(TEXT("slowest_in_1s"), R2(SwapSlowest)); SwapNote->SetNumberField(TEXT("fastest_in_1s"), R2(SwapFastest)); SwapNote->SetNumberField(TEXT("least_slide_in_1s"), R2(SwapLeastSlip)); SwapNote->SetNumberField(TEXT("most_slide_in_1s"), R2(SwapMostSlip)); SwapNote->SetNumberField(TEXT("rose_cm"), R2(SwapRise)); SwapNote->SetNumberField(TEXT("slid_in_1s"), R2(SwapSlid)); SwapNote->SetNumberField(TEXT("speed_after_1s"), R2(Speed));
			SwapNote->SetNumberField(TEXT("world_rise_cm"), R2(SwapWorldRise));
			SwapNote->SetBoolField(TEXT("road_found"), bSwapSawRoad);
			const bool bChanged = SwapNote->GetStringField(TEXT("car_after")) == SwapNote->GetStringField(TEXT("to"));
			// Keeps sliding: in the second after, the car never points less than half as far off its way as before. Doesn't brake: it never loses more than a tenth of its speed.
			// A change that turns the car's speed into the way its nose points fails both: the slide is gone for a moment, and the sideways part of the speed with it.
			// A car that wasn't sliding doesn't begin to: under 10 degrees. One that stood still stays there. And none hops: it never rises more than a hand above its ride height.
			const bool bCalm = SwapSlip >= 5.f || SwapMostSlip < 10.f, bStays = SwapSpeed >= 0.5f || SwapFastest < 1.f, bDown = bSwapSawRoad && SwapRise < 25.f;
			const bool bSlidesOn = SwapSlip < 5.f || SwapLeastSlip >= SwapSlip * 0.5f;
			const bool bGood = bChanged && bSlidesOn && SwapSlowest >= SwapSpeed * 0.9f && bCalm && bStays && bDown;
			SwapNote->SetBoolField(TEXT("ok"), bGood);
			UE_LOG(LogTemp, Display, TEXT("DriveTest: car change %s (%s): %s to %s after %.1f s. Speed %.1f m/s, then %.1f to %.1f in the second after. Slide %.0f degrees, then %.0f to %.0f. Rose %.0f cm above ride height"),
				bGood ? TEXT("ok") : TEXT("FAILED"), *Runs[Index]->GetStringField(TEXT("name")), *SwapNote->GetStringField(TEXT("from")), *SwapNote->GetStringField(TEXT("car_after")), SwapNote->GetNumberField(TEXT("at")), SwapSpeed, SwapSlowest, SwapFastest, SwapSlip, SwapLeastSlip, SwapMostSlip, SwapRise);
		}
	}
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
	// The camera may swing and zoom, but next to the car it must never jump, and it must never end up inside something.
	const FVector Cam = Car->CameraSpot() - At;
	if (!LastCam.IsZero() && CamRecoveries == Car->Recoveries && Clock > 0.3f)
	{
		const float Moved = FVector::Dist(Cam, LastCam) / FMath::Max(Dt * 60.f, 0.5f);
		CamWorst = FMath::Max(CamWorst, Moved);
		if (const float Near = Cam.Size(); Near < CamNear) { CamNear = Near; CamNearBy = FString::Printf(TEXT("%.1f m at %.0f, %.0f after %.1f s, because of %s"), Near / 100, At.X / 100, -At.Y / 100, Clock, *Car->CamBlock); }
		const bool bJump = Moved > 75.f;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(CameraCheck), false, Car);
		Q.AddIgnoredComponents(Car->SeenThrough()); // looking through a house on purpose
		UInTheWay::LookPast(GetWorld(), Q); // and through a plane's tail
		const bool bInside = GetWorld()->OverlapBlockingTestByChannel(Car->CameraSpot(), FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(6.f), Q);
		CamJumps += bJump; CamInside += bInside;
		if ((bJump || bInside) && CamSpots.Num() < 6) CamSpots.Add(FString::Printf(TEXT("camera %s at %.0f, %.0f after %.1f s (%.0f cm, %s)"), bJump ? TEXT("jumped") : TEXT("inside something"), At.X / 100, -At.Y / 100, Clock, Moved, *Car->CamBlock));
	}
	ThrowLoose(Dt);
	LastCam = Cam; CamRecoveries = Car->Recoveries;
	if (!Video.IsEmpty()) Film();
	if (ShotEvery > 0.f && Clock >= NextShot)
	{
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("DriveTests/shots/%s_%05.2f.png"), *Runs[Index]->GetStringField(TEXT("name")), Clock), true, false);
		NextShot = Clock + ShotEvery;
	}
	Steer(Dt);
	if (bRunning && Clock > Limit) EndRun(TEXT("out of time"));
}

void ADriveTest::ThrowLoose(float Dt)
{
	static const bool bOn = FCString::Stristr(FCommandLine::Get(), TEXT("-DriveLoose")) != nullptr, bWalls = FCString::Stristr(FCommandLine::Get(), TEXT("-DriveLoose=Walls")) != nullptr;
	if (!bOn || Clock < 1.f) return;
	if (!Loose.Num())
		for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
			if (UStaticMeshComponent* M = It->GetStaticMeshComponent(); M && M->IsSimulatingPhysics())
			{
				if (bWalls) M->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
				Loose.Add(M);
			}
	const FVector At = Car->GetActorLocation(), Cam = Car->CameraSpot() - At;
	const float Away = float(Cam.Size());
	if (LooseWas > 0.f && CamRecoveries == Car->Recoveries) LooseStep = FMath::Max(LooseStep, FMath::Abs(Away - LooseWas) / FMath::Max(Dt * 60.f, 0.5f));
	LooseWas = Away; LooseNear = FMath::Min(LooseNear, Away); LooseFar = FMath::Max(LooseFar, Away);
	if (!Loose.Num() || (LooseClock += Dt) < .5f) return;
	LooseClock = 0.f;
	if (UStaticMeshComponent* M = Loose[LooseThrown++ % Loose.Num()].Get())
	{
		M->SetWorldLocation(At + Cam * .5, false, nullptr, ETeleportType::TeleportPhysics);
		M->WakeAllRigidBodies();
		M->SetPhysicsLinearVelocity(Car->GetState().Velocity + FVector(0, 0, 250));
	}
}

void ADriveTest::EndRun(const TCHAR* Why)
{
	if (LooseFar > 0.f) UE_LOG(LogTemp, Display, TEXT("DriveTest: loose things, %s: %d throws of %d loose things between it and the car, it was %.1f to %.1f m away, biggest step %.0f cm in a 60th"),
		*Runs[Index]->GetStringField(TEXT("name")), LooseThrown, Loose.Num(), LooseNear / 100.f, LooseFar / 100.f, LooseStep);
	TSharedPtr<FJsonObject> R = MakeShared<FJsonObject>();
	R->SetStringField(TEXT("contact"), Car->Touched);
	R->SetNumberField(TEXT("size"), R2(Car->GetSize()));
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
	for (AActor* A : Props) if (A) A->Destroy();
	Props.Reset();
	R->SetNumberField(TEXT("rollovers"), Rollovers);
	R->SetNumberField(TEXT("most_lean"), FMath::RoundToDouble(FMath::RadiansToDegrees(FMath::Asin(MaxSide))));
	R->SetNumberField(TEXT("stands"), Stands);
	R->SetNumberField(TEXT("hops"), Car->TotalHops - StartHops);
	R->SetNumberField(TEXT("camera_jumps"), CamJumps);
	R->SetNumberField(TEXT("camera_inside"), CamInside);
	R->SetNumberField(TEXT("camera_worst_cm"), R2(CamWorst)); R->SetStringField(TEXT("camera_nearest"), CamNearBy);
	for (const FString& C : CamSpots) Where.Add(MakeShared<FJsonValueString>(C));
	R->SetArrayField(TEXT("troubles"), Where);
	if (Weaves) { R->SetNumberField(TEXT("weaves"), Weaves); R->SetNumberField(TEXT("weave_straight"), R2(WeaveStraight / Weaves)); R->SetNumberField(TEXT("weave_seconds"), R2(WeaveSum / Weaves)); R->SetNumberField(TEXT("weave_worst"), R2(WeaveWorst)); R->SetNumberField(TEXT("weave_slowest"), R2(SlowestWeave)); }
	R->SetNumberField(TEXT("most_tilted"), R2(MinUp));
	R->SetNumberField(TEXT("water_depth"), R2(MaxDepth / 100));
	R->SetArrayField(TEXT("jumps"), Jumps);
	if (SwapAt >= 0.f)
	{
		if (!SwapNote) { SwapNote = MakeShared<FJsonObject>(); SwapNote->SetBoolField(TEXT("ok"), false); SwapNote->SetStringField(TEXT("why"), TEXT("the car was never on the ground after the time given, so nothing was changed")); UE_LOG(LogTemp, Display, TEXT("DriveTest: car change FAILED: the car was never on the ground after %.1f s"), SwapAt); }
		else if (!SwapNote->HasField(TEXT("ok"))) { SwapNote->SetBoolField(TEXT("ok"), false); SwapNote->SetStringField(TEXT("why"), TEXT("the run ended less than a second after the change")); UE_LOG(LogTemp, Display, TEXT("DriveTest: car change FAILED: the run ended less than a second after it")); }
		R->SetObjectField(TEXT("swap"), SwapNote);
		// The next run gets the car this one started with.
		if (!SwapBack.IsNone()) { Car->DriveThis(SwapBack); SwapBack = NAME_None; }
		SwapNote.Reset(); SwapAt = -1.f; SwapSince = -1.f;
	}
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
