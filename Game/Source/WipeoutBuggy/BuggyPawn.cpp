#include "BuggyPawn.h"
#include "PhoneHeat.h"
#include "PhonePace.h"
#include "PhoneUnseen.h"
#include "SeeCar.h"
#include "PutBack.h"
#include "SpeedSwitches.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "GameSettings.h"
#include "PadRumble.h"
#include "RoadTrip.h"
#include "RaceController.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SoundBoard.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DrainFlood.h"
#include "DriveHud.h"
#include "EngineSound.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/OverlapResult.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Finds.h"
#include "FirstLook.h"
#include "InTheWay.h"
#include "LensClear.h"
#include "TreeFade.h"
#include "FrameCost.h"
#include "FxStrips.h"
#include "InputAction.h"
#include "Fingers.h"
#include "TouchControls.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "MapActors.h"
#include "OnePaint.h"
#include "MapTrick.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "MovingWater.h"
#include "NewCarLooks.h"
#include "PuffField.h"
#include "RaceTape.h"
#include "Sea.h"
#include "ShutIn.h"
#include "SnowLook.h"
#include "TankGuards.h"
#include "TunePanel.h"
#include "ViewCull.h"
#include "WaterSkin.h"

namespace
{
	const FRotator ArtTurn(0, -90, 0); // the art faces the other way round

	FString NameOf(const FHitResult& Hit)
	{
		const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(Hit.GetComponent());
		return C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : GetNameSafe(Hit.GetComponent());
	}
	template <class T> T* Load(const FString& Path) { return Cast<T>(FSoftObjectPath(Path).TryLoad()); }
}

namespace PuffLocal
{
	/** Solid crumbs show their colour far more than see-through dust did. Where a level's ground is nothing like earth or sand, they get the colour of that ground, and with an alpha of 0 none. Grass keeps its own. */
	static const FLinearColor* GroundOf(const UWorld* World)
	{
		static const TPair<const TCHAR*, FLinearColor> Known[] = {
			{ TEXT("BlackRun"), FLinearColor(.80f, .90f, 1.f) }, { TEXT("Ski"), FLinearColor(.86f, .92f, 1.f) }, { TEXT("ShortCut"), FLinearColor(.34f, .09f, .05f) },
			// Carpet, tiles and decks: nothing comes off those, so there are no crumbs at all
			{ TEXT("AbandonShip"), FLinearColor(0, 0, 0, 0) }, { TEXT("Ship"), FLinearColor(0, 0, 0, 0) }, { TEXT("FinalBoardingCall"), FLinearColor(0, 0, 0, 0) } };
		static TWeakObjectPtr<const UWorld> Asked;
		static const FLinearColor* Is = nullptr;
		if (Asked != World)
		{
			Asked = World; Is = nullptr;
			const FString Name = World ? UWorld::RemovePIEPrefix(World->GetMapName()) : FString();
			for (const TPair<const TCHAR*, FLinearColor>& One : Known) if (Name.StartsWith(One.Key)) { Is = &One.Value; break; }
		}
		return Is;
	}

	/** A handful of crumbs in place of one soft cloud of dust, see FPhoneLook::bSolidDust. */
	static void Crumbs(UPuffField& To, const FPuff& Cloud)
	{
		const FLinearColor* Ground = GroundOf(To.GetWorld());
		const bool bGrass = Cloud.Color.G > Cloud.Color.R * 1.2f && Cloud.Color.B < Cloud.Color.G * 0.5f;
		if (Ground && !bGrass && Ground->A <= 0.f) return;
		for (int32 i = 0; i < 4; ++i)
		{
			FPuff P = Cloud;
			P.Solid = 1.f;
			P.Size = Cloud.Size * FMath::FRandRange(0.08f, 0.21f);
			P.Grow = 1.5f;
			P.Pos += FMath::VRand() * Cloud.Size * 0.5f;
			P.Vel += FMath::VRand() * 110.f + FVector(0, 0, FMath::FRandRange(40.f, 200.f));
			P.Gravity = 420.f;
			P.Life *= FMath::FRandRange(0.6f, 1.f);
			P.Color = (Ground && !bGrass ? *Ground : Cloud.Color) * FMath::FRandRange(0.85f, 1.1f);
			P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
			To.Add(P);
		}
	}
}

void FPhoneDust::Crumbs(UPuffField& To, const FPuff& Cloud) { PuffLocal::Crumbs(To, Cloud); }

ABuggyPawn::ABuggyPawn()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	bAsyncPhysicsTickEnabled = true;
	AutoPossessPlayer = EAutoReceiveInput::Disabled;

	Hull = CreateDefaultSubobject<UBoxComponent>("Hull");
	RootComponent = Hull;
	Hull->SetCollisionProfileName("Vehicle");
	Hull->SetSimulatePhysics(true);
	Hull->BodyInstance.bUseCCD = true;
	Hull->SetNotifyRigidBodyCollision(true);

	Roof = CreateDefaultSubobject<UCapsuleComponent>("Roof");
	Roof->SetupAttachment(Hull);
	Roof->SetCollisionProfileName("Vehicle");

	Body = CreateDefaultSubobject<UStaticMeshComponent>("Body");
	Body->SetupAttachment(Hull);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Board = CreateDefaultSubobject<UStaticMeshComponent>("Board");
	Board->SetupAttachment(Body);
	Board->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Driver = CreateDefaultSubobject<USkeletalMeshComponent>("Driver");
	Driver->SetupAttachment(Body);
	Driver->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Driver->bUseAttachParentBound = true;
	Driver->SetAnimationMode(EAnimationMode::AnimationSingleNode);

	for (int32 i = 0; i < 4; ++i)
	{
		Wheels[i] = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Wheel%d"), i));
		Wheels[i]->SetupAttachment(Hull);
		Wheels[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Calipers[i] = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Caliper%d"), i));
		Calipers[i]->SetupAttachment(Hull);
		Calipers[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Calipers[i]->bUseAttachParentBound = true;
	}
	Camera = CreateDefaultSubobject<UCameraComponent>("Camera");
	Camera->SetupAttachment(Hull);
	Camera->SetUsingAbsoluteLocation(true);
	Camera->SetUsingAbsoluteRotation(true);
	Camera->bConstrainAspectRatio = false;

	Puffs = CreateDefaultSubobject<UPuffField>("Puffs");
	Puffs->SetupAttachment(Hull);
	Dust = CreateDefaultSubobject<UPuffField>("Dust");
	Dust->SetupAttachment(Hull);
	Sound = CreateDefaultSubobject<UEngineSound>("Sound");
	Sound->SetupAttachment(Hull);
	Sound->bAutoActivate = true;

	Shape = &FCarModel::Of("Buggy");
	Hull->SetBoxExtent(Shape->Hull);
	Hull->BodyInstance.InertiaTensorScale = Shape->Inertia;
	Roof->SetCapsuleSize(Shape->RoofSize.X, Shape->RoofSize.Y);
	Roof->SetRelativeLocationAndRotation(Shape->Roof, FRotator(0, 0, 90));
	Body->SetRelativeLocationAndRotation(FVector(0, 0, -Shape->HullHeight), ArtTurn);
}

void ABuggyPawn::BeginPlay()
{
	Super::BeginPlay();
	if (bPortrait) return; // only the meshes, no driving, tuning, effects or contacts

	UPhysicalMaterial* Slick = NewObject<UPhysicalMaterial>(this);
	Slick->Friction = 0.12f;
	Slick->bOverrideFrictionCombineMode = true;
	Slick->FrictionCombineMode = EFrictionCombineMode::Min;
	Slick->Restitution = 0.15f;
	Hull->SetPhysMaterialOverride(Slick);
	// These need a running world, so they can't be set in the constructor.
	Hull->SetLinearDamping(0.f);
	Hull->SetAngularDamping(0.05f);
	Hull->BodyInstance.SetMaxAngularVelocityInRadians(14.f, false);
	Hull->OnComponentHit.AddDynamic(this, &ABuggyPawn::HitBody);

	FName First = "Buggy";
	FParse::Value(FCommandLine::Get(), TEXT("Vehicle="), First); // for tests
	Shape = &FCarModel::Of(First);
	WearShape();
	if (UGameInstance* Game = GetGameInstance()) if (UTunePanel* Panel = Game->GetSubsystem<UTunePanel>()) Panel->ShowVehicle(Shape->Name); // and its numbers
	OnCarChanged.Broadcast(); // with -Vehicle, a round that began first still has the buggy's places for weapons
	Puffs->SetStaticMesh(Load<UStaticMesh>(TEXT("/Engine/BasicShapes/Sphere.Sphere")));
	if (UMaterialInterface* PuffLook = Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Puff.M_Puff"))) Puffs->SetMaterial(0, PuffLook);
	Puffs->Prewarm();
	Dust->SetStaticMesh(Puffs->GetStaticMesh());
	ThinPaint = Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Thin.M_Thin"));
	if (UMaterialInterface* DustLook = Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Mist.M_Mist"))) Dust->SetMaterial(0, DustLook);
	Dust->Prewarm();

	for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) Map = *It;
	Sea = ASea::Get(GetWorld());
	AFxStrips::Get(this); // loads its pictures now and not in the middle of a drive

	FScopeLock Lock(&Guard);
	Sim.World = GetWorld();
	Sim.Self = this;
	Sim.WaterLevel = Map ? Map->WaterLevel : -100000.f;
	Sim.State.Boost = Tuning().StartBoost;
	bReady = true;
	CamDir = GetActorForwardVector().GetSafeNormal2D();
}

void ABuggyPawn::EndPlay(const EEndPlayReason::Type Reason)
{
	if (RaceNow.bOn) { RaceNow = FRaceFeel::FNow(); FRaceFeel::GiveBack(); }
	{
		FScopeLock Lock(&Guard);
		bReady = false;
		Sim.World = nullptr;
		Sim.Self = nullptr;
		Sim.Others.Reset();
	}
	Super::EndPlay(Reason);
}

void ABuggyPawn::AsyncPhysicsTickActor(float Dt, float SimTime)
{
	Super::AsyncPhysicsTickActor(Dt, SimTime);
	if (FSpeedLab::bNoCarPhysics) return;
	FScopeLock Lock(&Guard);
	if (!bReady) return;
	if (FBodyInstanceAsyncPhysicsTickHandle Handle = Hull->GetBodyInstanceAsyncPhysicsTickHandle())
	{
		if (Tape) Tape->Record(SimTime, *Handle.operator->());
		Sim.Step(Dt, *Handle.operator->(), SharedInput, Tuning());
	}
}

// ---------------------------------------------------------------- input

void ABuggyPawn::Bind()
{
	if (Keys) return;
	Keys = NewObject<UInputMappingContext>(this);
	auto Make = [this](const TCHAR* Name, EInputActionValueType Type)
	{
		UInputAction* A = NewObject<UInputAction>(this, Name);
		A->ValueType = Type;
		return A;
	};
	GasAction = Make(TEXT("Gas"), EInputActionValueType::Axis1D);
	SteerAction = Make(TEXT("Steer"), EInputActionValueType::Axis1D);
	BoostAction = Make(TEXT("Boost"), EInputActionValueType::Boolean);
	DriftAction = Make(TEXT("Drift"), EInputActionValueType::Boolean);
	ResetAction = Make(TEXT("Reset"), EInputActionValueType::Boolean);
	HelpAction = Make(TEXT("Help"), EInputActionValueType::Boolean);
	MapKeys();
}

/** The player's own buttons, plus the second ones that always work unless something else took them. */
void ABuggyPawn::MapKeys()
{
	const FGameSettings& S = FGameSettings::Get();
	SeenKeys = S.KeyChanges;
	Keys->UnmapAll();
	auto Map1 = [this](UInputAction* A, FKey Key, bool bNegate = false)
	{
		FEnhancedActionKeyMapping& Row = Keys->MapKey(A, Key);
		if (Key.IsAxis1D() && Key != EKeys::Gamepad_LeftTriggerAxis && Key != EKeys::Gamepad_RightTriggerAxis)
		{
			UInputModifierDeadZone* Dead = NewObject<UInputModifierDeadZone>(Keys);
			Dead->LowerThreshold = FGameSettings::Live.Dead;
			Dead->UpperThreshold = 0.95f;
			Row.Modifiers.Add(Dead);
		}
		if (bNegate) Row.Modifiers.Add(NewObject<UInputModifierNegate>(Keys));
	};
	const bool bRace = Cast<ARaceController>(GetController()) != nullptr;
	const auto Main = [&](UInputAction* A, EAct What, bool bNegate = false)
	{
		Map1(A, S.KeyOf(What, false), bNegate);
		FKey Pad = S.KeyOf(What, true);
		// Triggers give more or less gas, not just on or off.
		if (A == GasAction) Pad = Pad == EKeys::Gamepad_RightTrigger ? EKeys::Gamepad_RightTriggerAxis : Pad == EKeys::Gamepad_LeftTrigger ? EKeys::Gamepad_LeftTriggerAxis : Pad;
		if (const FKey Mouse = S.KeyOf(What, FGameSettings::Mouse); Mouse.IsValid()) Map1(A, Mouse, bNegate);
		if (Pad == EKeys::Gamepad_LeftX || Pad == EKeys::Gamepad_RightX)
		{
			if (What == EAct::Right || S.KeyOf(EAct::Right,true) != Pad) Map1(A, Pad);
		}
		else Map1(A, Pad, bNegate);
	};
	const auto Also = [&](UInputAction* A, FKey Key, bool bNegate = false) { if (S.Holder(Key, Key.IsGamepadKey(), bRace) == EAct::Count) Map1(A, Key, bNegate); };
	Main(GasAction, EAct::Go); Also(GasAction, EKeys::Up);
	Main(GasAction, EAct::Brake, true); Also(GasAction, EKeys::Down, true);
	Main(SteerAction, EAct::Right); Also(SteerAction, EKeys::Right);
	Main(SteerAction, EAct::Left, true); Also(SteerAction, EKeys::Left, true);
	Main(BoostAction, EAct::Boost); Also(BoostAction, EKeys::RightShift);
	Main(DriftAction, EAct::Drift); Also(DriftAction, EKeys::Gamepad_FaceButton_Left);
	// RB throws in a round. Where nobody throws, like in a race, it still drifts.
	Also(DriftAction, EKeys::Gamepad_RightShoulder);
	Main(ResetAction, EAct::Reset);
	if (!Cast<ARoundController>(GetController()) && !Cast<ARaceController>(GetController())) Also(ResetAction, EKeys::Gamepad_FaceButton_Top); // Y builds in a round and throws in a race
	Map1(HelpAction, EKeys::H); Map1(HelpAction, EKeys::Gamepad_Special_Right);
}

void ABuggyPawn::PawnClientRestart()
{
	Super::PawnClientRestart();
	Bind();
	if (const APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (auto* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer()))
		{
			Sub->ClearAllMappings();
			Sub->AddMappingContext(Keys, 0);
		}
	}
}

void ABuggyPawn::SetupPlayerInputComponent(UInputComponent* Input)
{
	Super::SetupPlayerInputComponent(Input);
	Bind();
	UEnhancedInputComponent* E = CastChecked<UEnhancedInputComponent>(Input);
	auto Axis = [E, this](UInputAction* A, float FBuggyInput::* Field)
	{
		E->BindActionValueLambda(A, ETriggerEvent::Triggered, [this, Field](const FInputActionValue& V) { Wanted.*Field = FMath::Clamp(V.Get<float>(), -1.f, 1.f); });
		E->BindActionValueLambda(A, ETriggerEvent::Completed, [this, Field](const FInputActionValue&) { Wanted.*Field = 0.f; });
	};
	Axis(GasAction, &FBuggyInput::Throttle);
	Axis(SteerAction, &FBuggyInput::Steer);
	auto Hold = [E, this](UInputAction* A, bool FBuggyInput::* Field)
	{
		// Every frame while it is down, so a key held through a pause still counts afterwards.
		E->BindActionValueLambda(A, ETriggerEvent::Triggered, [this, Field](const FInputActionValue&) { Wanted.*Field = true; });
		E->BindActionValueLambda(A, ETriggerEvent::Completed, [this, Field](const FInputActionValue&) { Wanted.*Field = false; });
	};
	Hold(BoostAction, &FBuggyInput::bBoost);
	Hold(DriftAction, &FBuggyInput::bDrift);
	E->BindActionValueLambda(ResetAction, ETriggerEvent::Started, [this](const FInputActionValue&) { if (!bHeld && !bWrecked && !bWaits) Recover(); });
	E->BindActionValueLambda(HelpAction, ETriggerEvent::Started, [this](const FInputActionValue&)
	{
		if (const APlayerController* PC = Cast<APlayerController>(GetController())) if (ADriveHud* H = PC->GetHUD<ADriveHud>()) H->ToggleHelp();
	});
}

void ABuggyPawn::ReadInput(float Dt)
{
	if (Keys && SeenKeys != FGameSettings::Get().KeyChanges)
	{
		MapKeys();
		if (const APlayerController* PC = Cast<APlayerController>(GetController())) if (auto* Sub = ULocalPlayer::GetSubsystem<UEnhancedInputLocalPlayerSubsystem>(PC->GetLocalPlayer())) Sub->RequestRebuildControlMappings();
	}
	FBuggyInput Now = GetInput();
	if (!bAutoDrive)
	{
		if (FGameSettings::Live.bAutoGas && FMath::Abs(Now.Throttle) < 0.1f) Now.Throttle = 1.f;
		if (FGameSettings::Live.bBoostToggle)
		{
			// One press starts it. The next one, or an empty board, ends it.
			if (Now.bBoost && !bBoostHeld) bBoostOn = !bBoostOn;
			bBoostHeld = Now.bBoost;
			if (State.Boost <= 0.01f) bBoostOn = false;
			Now.bBoost = bBoostOn;
		}
	}
	if (bWrecked || bHeld || bWaits) { Now = FBuggyInput(); Now.bDrift = true; }
	if (FMath::Abs(Now.Throttle) > 0.1f) bHasDriven = true;
	if (const APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (PC->WasInputKeyJustPressed(EKeys::AnyKey)) bGamepad = false;
		for (const FKey& K : { EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_RightTrigger, EKeys::Gamepad_LeftTrigger })
			if (PC->IsInputKeyDown(K)) bGamepad = true;
	}
	AFinds::Steer(this, Now);
	Used = Now;
	if (bAutoDrive && bRaceAutoLatch) return;
	if (bAutoDrive && bPaceAutoHold && FPhonePace::IsBetween()) return;
	bPaceAutoHold = false;
	FScopeLock Lock(&Guard);
	Sim.FlipLate = Fingers::Used() && !bAutoDrive ? STouchControls::FlipLate : 0.f;
	SharedInput = Now;
	if (bHold) { SharedInput = FBuggyInput(); SharedInput.Steer = Now.Steer; }
}

void ABuggyPawn::LatchAutoInput()
{
	FBuggyInput Now = AutoInput;
	if (bWrecked || bHeld || bWaits) { Now = FBuggyInput(); Now.bDrift = true; }
	AFinds::Steer(this, Now);
	Used = Now;
	FScopeLock Lock(&Guard);
	SharedInput = Now;
	if (bHold) { SharedInput = FBuggyInput(); SharedInput.Steer = Now.Steer; }
}

// ---------------------------------------------------------------- frame

void ABuggyPawn::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ABuggyPawn_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Buggy);
	Super::Tick(Dt);
	// As far as the physics came (MaxPhysicsDeltaTime). After a long picture the clocks for a car on its roof or stuck would run ahead of it, and the jaw would swing wildly.
	Dt = FMath::Min(Dt, 0.05f);
	if (FSpeedLab::bNoCarPhysics) return;
	const bool bPaceBetween = FPhonePace::IsBetween();
	const bool bPacedRobot = bAutoDrive && bPaceAutoHold;
	const bool bPaceHold = bPaceBetween && bPacedRobot;
	const float SimDt = FPhonePace::IsPacing() ? FPhonePace::StepDt() : Dt;
	ReadInput(Dt);
	TArray<FBuggyLanding> Landed;
	{
		FScopeLock Lock(&Guard);
		if (!bPaceBetween && bPendingPaceScrape)
		{
			bPendingPaceScrape = false;
			Sim.Scrape(PendingPaceScrapeAway);
		}
		State = Sim.State;
		if (Map) Sim.WaterLevel = AWaterSkin::LevelFor(*Map); // the lake falls, and a surfing car needs water under its wheels
		if (!bPaceHold) for (FBuggyLanding L; Sim.TakeLanding(L);) Landed.Add(L);
	}
	for (const FBuggyLanding& L : Landed) HandleLanding(L);
	if (bHeld && !bPaceBetween)
	{
		const FVector To = (HoldSpot - GetActorLocation()) * FVector(1, 1, 0);
		FVector V = To.GetClampedToMaxSize(420.f) * 2.2f;
		V.Z = Hull->GetPhysicsLinearVelocity().Z;
		Hull->SetPhysicsLinearVelocity(V);
	}
	if (!bPaceHold) WatchForTrouble(bPacedRobot ? SimDt : Dt);
	const bool bCovered = FPhoneUnseen::IsWorldCovered(GetWorld());
	if (!bCovered) MoveParts(Dt);
	MoveCamera(Dt);
	if (!bPaceBetween)
	{
		if (!bCovered) MakeEffects(SimDt);
		MakeNoise(SimDt);
	}
}

FVector ABuggyPawn::CameraSpot() const { return Camera->GetComponentLocation(); }
FTransform ABuggyPawn::CameraPlace() const { return FTransform(Camera->GetComponentQuat(), Camera->GetComponentLocation()); }
float ABuggyPawn::CameraFov() const { return Camera->FieldOfView; }

void ABuggyPawn::SetAir(float Gravity, bool bFly, float High)
{
	float Floor = 0.f;
	if (bFly)
	{
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(BuggyFly), true, this);
		const FVector At = GetActorLocation(), Ahead = At + GetVelocity().GetSafeNormal2D() * 900.;
		for (const FVector& P : { At, Ahead }) if (GetWorld()->LineTraceSingleByChannel(Hit, P + FVector(0, 0, 200), P - FVector(0, 0, 8000), ECC_Vehicle, Q)) Floor = FMath::Max(Floor, (float)Hit.ImpactPoint.Z);
	}
	FScopeLock Lock(&Guard);
	Sim.AirGravity = Gravity;
	Sim.bFly = bFly;
	Sim.FlyZ = Floor + High;
}

void ABuggyPawn::Wear(const TCHAR* Mesh, const FVector& At)
{
	UStaticMesh* M = Load<UStaticMesh>(Mesh);
	if (!M) return;
	UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
	C->SetStaticMesh(M);
	C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	C->SetupAttachment(Body);
	C->SetRelativeLocation(At);
	C->RegisterComponent();
	Worn.Add(C);
}

void ABuggyPawn::SetBlur(float Power)
{
	FPostProcessSettings& P = Camera->PostProcessSettings;
	const bool bOn = Power > 0.02f;
	P.bOverride_DepthOfFieldFocalDistance = P.bOverride_DepthOfFieldFstop = P.bOverride_DepthOfFieldSensorWidth = bOn;
	// Focused on the tip of your nose
	P.DepthOfFieldFocalDistance = 60.f; P.DepthOfFieldSensorWidth = 60.f; P.DepthOfFieldFstop = FMath::Lerp(16.f, 1.6f, FMath::Clamp(Power, 0.f, 1.f));
}

USceneComponent* ABuggyPawn::GetBody() const { return Body; }

FTransform ABuggyPawn::Drawn(FName MovingPart) const
{
	// A point measured on the parked car can ride a moving part, like the dragster's engine.
	const FTransform& Base = Body->GetComponentTransform();
	const FTransform Seen = !MovingPart.IsNone() && NewLooks ? NewLooks->OnPart(MovingPart, Base) : Base;
	return FTransform(ArtTurn, FVector(0, 0, -Shape->HullHeight)).Inverse() * Seen;
}

FTransform ABuggyPawn::HeadlightBody() const
{
	if (Shape->bBike && bSteerLamps)
		for (const FPart& P : Parts) if (P.Is.Kind == ECarPart::Fork)
		{
			// The lamp positions are measured from the ground, the Steer mesh from its stem.
			const FVector Pivot = P.Is.At * FVector(100, -100, 100);
			return FTransform(-Pivot) * P.Mesh->GetComponentTransform();
		}
	return Body->GetComponentTransform();
}

FTransform ABuggyPawn::SawHub(int32 Wheel, float Out, float Spread, float Scale) const
{
	const bool bRight = Wheel % 2 == 1, bFront = Wheel < 2;
	const float Across = bRight ? -Out : Out;
	const float Yaw = (bRight ? 180.f : 0.f) + (bFront == bRight ? -Spread : Spread);
	const int32 Rim = bFront ? 0 : 2; // both sides share one wheel on the bike
	if (Shape->bBike && bRideHubs && Wheels[Rim]->GetStaticMesh())
	{
		// In wheel art +X is left. Undo the roll about -X, keeping the slanted steering axis and the fork slide or swingarm arc.
		const FQuat Unroll(FVector::ForwardVector, WheelTurn[Rim]);
		return FTransform(Unroll * FQuat(FRotator(0, Yaw, 0)), FVector(Across, 0, 0), FVector(Scale)) * Wheels[Rim]->GetComponentTransform();
	}
	const UBuggyTuning& T = Tuning();
	const auto Lift = [&](int32 i) { return FMath::Clamp(State.Wheels[i].Lift, 0.f, (T.TravelDown + T.TravelUp) * 100.f + 4.f) - T.TravelDown * 100.f; };
	const float Up = Shape->bBike ? (Lift(Rim) + Lift(Rim + 1)) * .5f : Lift(Wheel);
	const FVector& W = Shape->Wheels[Wheel];
	return FTransform(FRotator(0, Yaw + (bFront ? State.SteerAngle : 0.f), 0), FVector(Across, W.X, W.Z + Up), FVector(Scale)) * Body->GetComponentTransform();
}

FVector ABuggyPawn::WheelFoot(int32 Wheel) const
{
	const FVector& W = Shape->Wheels[Wheel];
	// Down from its middle as far as the tire goes. A wheel is round: in a wheelie the car turns about the rear axle, and the lowest point of the tire stays under it.
	const FVector Middle = OnDrawn(FVector(W.X, Shape->bBike ? 0. : W.Y, W.Z - Shape->HullHeight)), Axle = DrawnWay(FVector::RightVector), Up = GetActorUpVector();
	return Middle + (Axle * (Axle | Up) - Up).GetSafeNormal() * (Shape->Radius[Wheel] * Size);
}

FVector ABuggyPawn::WheelGround(int32 Wheel) const
{
	const FVector Here = State.Wheels[Wheel].Contact;
	const bool bUnder = State.Wheels[Wheel].bGrounded;
	if (!Shape->bBike && Size == 1.f && !bUnder) return Here;
	const FTransform Hull0(GetActorQuat(), GetActorLocation());
	FVector In = Hull0.InverseTransformPosition(Here);
	// The contact is from the last physics step, and the car has driven on since. Only its height counts: the wheel itself stands where the car has it.
	if (bUnder) { In.X = Shape->Wheels[Wheel].X; In.Y = Shape->Wheels[Wheel].Y; }
	In.X *= Size; In.Y = Shape->bBike ? 0. : In.Y * Size;
	return Hull0.TransformPosition(In);
}

float ABuggyPawn::RoomForJet(const FJetSeen& J, float Far) const
{
	// One that points up never gets there.
	if (Far < 1.f || J.Way.Z > 0.35) return 1.f;
	// In a wheelie the tail of a long car dips into the ground, and its pipes with it. From down there no ray finds the ground.
	if (State.Wheels[2].bGrounded && ((J.At - WheelGround(2)) | GetActorUpVector()) < 15.) return 0.3f;
	double Free = Far;
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByObjectType(Hit, J.At, J.At + J.Way * Far, FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(JetRoom), false, this))) Free = Hit.Distance;
	if (Sea && J.Way.Z < -0.01) if (const double Over = J.At.Z - Sea->GetActorLocation().Z; Over > 0.) Free = FMath::Min(Free, Over / -J.Way.Z);
	// Its tip is thin and see-through, so a little of it may reach in. And something always comes out of the pipe.
	return FMath::Clamp(float(Free / Far) * 1.1f, 0.3f, 1.f);
}

FString ABuggyPawn::DriverFolder(FName Name) { return Name == "NanaNitro" ? FString(TEXT("/Game/Art/Driver/")) : FString::Printf(TEXT("/Game/Art/Drivers/%s/"), *Name.ToString()); }

void ABuggyPawn::SetDriver(FName Name)
{
	if (Name == DriverNow) return;
	DriverNow = Name;
	if (Shape) LoadDriver();
}

void ABuggyPawn::LoadDriver()
{
	const FCarModel& C = *Shape;
	USkeletalMesh* Who = nullptr;
	UAnimSequence* Move = nullptr;
	if (DriverNow != "NanaNitro")
	{
		// Everybody but Nana has one model with a loop for the wheel and one for the handlebar.
		const FString Folder = DriverFolder(DriverNow), Loop = C.bBike ? TEXT("Ride") : TEXT("Drive");
		Who = LoadObject<USkeletalMesh>(nullptr, *(Folder + TEXT("Driver.Driver")), nullptr, LOAD_NoWarn | LOAD_Quiet);
		Move = LoadObject<UAnimSequence>(nullptr, *(Folder + Loop + TEXT(".") + Loop), nullptr, LOAD_NoWarn | LOAD_Quiet);
	}
	// Nana, or somebody who isn't imported yet: then she drives for them.
	if (!Who || !Move) { Who = Load<USkeletalMesh>(C.Driver); Move = Load<UAnimSequence>(C.DriverMove); }
	if (!Who) return;
	if (Who != Driver->GetSkeletalMeshAsset()) Driver->SetSkeletalMeshAsset(Who);
	if (Move) Driver->PlayAnimation(Move, true);
}

const UBuggyTuning& ABuggyPawn::Tuning() const { return Own ? *Own : UBuggyTuning::Get(); }

void ABuggyPawn::SetTuning(TFunctionRef<void(UBuggyTuning&)> Change)
{
	UBuggyTuning* T = DuplicateObject(&UBuggyTuning::Plain(), this);
	Change(*T);
	// Whatever the player changed about the view counts for every stage of the car.
	const UBuggyTuning& Now = UBuggyTuning::Get();
	T->CamDistance = Now.CamDistance; T->CamHeight = Now.CamHeight; T->CamTurn = Now.CamTurn; T->CamFov = Now.CamFov; T->CamWiden = Now.CamWiden; T->CamShake = Now.CamShake;
	T->CamWallSeen = Now.CamWallSeen; T->CamNearest = Now.CamNearest;
	FScopeLock Lock(&Guard);
	Own = T;
}

void ABuggyPawn::SetWrecked(bool bOn)
{
	bWrecked = bOn;
	if (!bOn) return;
	bBoostOn = bBoostHeld = false;
	Hull->AddImpulse(FVector(0, 0, 620.f), NAME_None, true);
	CamKick = 1.f;
	Sound->Thump = 1.f;
	for (int32 i = 0; i < 4; ++i) Burst(GetActorLocation(), EBuggyGround::Mud, 14, 1.f);
}

void ABuggyPawn::ResetState(bool bForRound)
{
	bHeld = false; bHasDriven = false; bBoostOn = bBoostHeld = false;
	Safe.Reset();
	BounceRest = 0.f;
	SafeTimer = StuckTime = LyingTime = HardTime = HopRest = 0.f; GotNowhere.Reset(); Wedged.Reset();
	LastRecovery = -100.f;
	Hops = 0;
	Recoveries = Dips = TotalHops = 0;
	Touched.Reset(); CamBlock.Reset(); Troubles.Reset(); Caught = PutBack::FTroubles();
	CamKick = CamDuck = 0.f; CamCeiling = 1e9f;
	BoostKick = KickLeft = 0.f; BoostRest = 9.f;
	Size = WantSize;
	bFlopSound = false;
	bSurfing = false; Surfed = Swing = SurfLift = 0.f;
	WantNose = NoseUp = StuntTurn = Rears = 0.f;
	SmokeDebt = DustDebt = FlameDebt = 0.f;
	FullGas = 0.f; bBoostWas = false;
	BikeLean = WeightUp = WeightSpeed = JawOpen = JawSpeed = FlapOpen = 0.f;
	for (float& WT : WheelTurn) WT = 0.f;
	bWasWet = false;
	CornSays = 1.f; MapSays = FMapForces();
	Wanted = StillHeld = Used = FBuggyInput();
	bPaceAutoHold = bPendingPaceScrape = false;
	FScopeLock Lock(&Guard);
	Sim.ResetAll(bForRound);
	SharedInput = FBuggyInput();
	State = Sim.State;
}

void ABuggyPawn::BackToStart()
{
	// The Dam also returns here when the player stays for endless.
	bHeld = false; bHasDriven = false; bBoostOn = bBoostHeld = false;
	Safe.Reset();
	const FTransform At = Map ? Map->Start : GetActorTransform();
	AddBoost(-1.f);
	AddBoost(Tuning().StartBoost);
	PlaceAt(At.GetLocation(), At.GetRotation().GetForwardVector());
}

void ABuggyPawn::AddBoost(float Amount)
{
	FScopeLock Lock(&Guard);
	Sim.AddBoost(Amount);
}

void ABuggyPawn::HandleLanding(const FBuggyLanding& L)
{
	const UBuggyTuning& T = Tuning();
	// The last bit of a turn is forgiven, since the car levels itself for the landing.
	const int32 Flips = FMath::FloorToInt(FMath::Abs(L.Flips) + 0.3f);
	const int32 Spins = FMath::FloorToInt(FMath::Abs(L.Spins) + 0.3f);
	const int32 Tricks = Flips + Spins;
	float Earned = 0.f;
	if (L.bClean)
	{
		if (L.AirTime > 0.7f) Earned += T.AirReward * L.AirTime;
		if (Tricks) Earned += (Flips * T.FlipReward + Spins * T.SpinReward) * FMath::Pow((float)Tricks, T.ComboPower - 1.f);
	}
	{
		FScopeLock Lock(&Guard);
		Earned *= Sim.BoostGain;
		if (L.bClean) Earned += FBuggySim::ForJump(L.Distance, Sim.JumpRefill, T.AirReward / 0.03f);
	}
	if (Earned > 0.f) AddBoost(Earned);

	if (L.Impact > 1.5f)
	{
		const float Power = FMath::Clamp(L.Impact / 14.f, 0.f, 1.f);
		CamKick = FMath::Max(CamKick, Power);
		if (L.Impact > 6.f) JawSpeed = 60.f + 260.f * Power; // the truck's bumper drops open
		const ARoundController* Player = Cast<ARoundController>(GetController());
		const ARoundGame* Match = Player ? Player->GetRound() : ARoadTrip::In(GetWorld());
		bFlopSound = USoundBoard::bDetails && Match && Match->Trick.Flopping() && Match->GetSounds() && Match->GetSounds()->IsThere("flop_lands");
		if (!bFlopSound)
		{
			if (Sound->HasVoice()) Sound->Cue(FCarVoice::Land, 0.25f + Power * 0.75f); else Sound->Thump = 0.25f + Power * 0.75f;
		}
		for (int32 i = 0; i < 4; ++i) if (const FBuggyWheelState& W = State.Wheels[i]; W.bGrounded) Burst(WheelGround(i), W.Ground, 5 + Power * 14, Power);
	}

	if (const APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (ADriveHud* H = PC->GetHUD<ADriveHud>(); H && L.bClean && (Tricks || L.BigAir()))
		{
			static const TCHAR* Times[] = { TEXT(""), TEXT(""), TEXT("DOUBLE "), TEXT("TRIPLE "), TEXT("QUAD ") };
			FString Name;
			if (Flips) Name = FString(Times[FMath::Min(Flips, 4)]) + (L.Flips > 0 ? TEXT("FRONT FLIP") : TEXT("BACKFLIP"));
			if (Spins) Name += (Name.IsEmpty() ? TEXT("") : TEXT(" + ")) + FString::Printf(TEXT("%d SPIN"), Spins * 360);
			if (Name.IsEmpty()) Name = TEXT("BIG AIR");
			H->Popup(Name + TEXT("!"), FString::Printf(TEXT("+%d%% boost   %.1f s in the air"), FMath::RoundToInt(FMath::Min(Earned, 1.f) * 100), L.AirTime),
				Tricks >= 2 ? FLinearColor(1.f, .22f, .06f) : Tricks ? FLinearColor(1.f, .55f, .05f) : FLinearColor(.1f, .85f, .75f));
			Sound->Chime = 1.f + 0.19f * FMath::Min(Tricks, 4);
		}
	}
	OnLanded.Broadcast(L, Earned);
}

void ABuggyPawn::PlaceAt(const FVector& Where, const FVector& Heading, float Speed, bool bCut, bool bKeepSteering)
{
	const FVector Flat = Heading.GetSafeNormal2D();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BuggyPlace), true, this);
	Q.AddIgnoredActors(RacersNearby);
	FVector Ground = Where, Up = FVector::UpVector;
	PutBack::Floor(*GetWorld(), Where, 20000.f, Shape->HullHeight + Shape->Roof.Z + Shape->RoofSize.X, Q, Ground, Up); // the road, not a shortcut that crosses over it
	const FQuat Turn = FRotationMatrix::MakeFromZX(Up, Flat).ToQuat();
	const FVector Vel = Turn.GetForwardVector() * Speed * 100.f;
	// The bumper car's wheels only reach 13 cm below rest. The usual 14 cm drop would break a live drift.
	SetActorLocationAndRotation(Ground + Up * PutBack::PlacementHeight(Shape->HullHeight, bKeepSteering), Turn, false, nullptr, ETeleportType::ResetPhysics);
	Hull->SetPhysicsLinearVelocity(Vel);
	Hull->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	{
		FScopeLock Lock(&Guard);
		Sim.ResetMotion(Vel, Speed * 100.f, bKeepSteering);
		State = Sim.State;
	}
	if (bCut)
	{
		bCutCamera = true;
		CamDir = Flat;
		FViewCull::NotifyCameraCut(GetWorld(), 2, false);
	}
	StuckTime = LyingTime = HardTime = 0.f; Wedged.Reset();
}

void ABuggyPawn::Toss(const FVector& Speed)
{
	SetActorLocation(GetActorLocation() + FVector(0, 0, 40), false, nullptr, ETeleportType::TeleportPhysics);
	Hull->SetPhysicsLinearVelocity(Speed);
}

void ABuggyPawn::Shift(const FVector& By)
{
	const FVector Fast = Hull->GetPhysicsLinearVelocity(), Turning = Hull->GetPhysicsAngularVelocityInRadians();
	SetActorLocation(GetActorLocation() + By, false, nullptr, ETeleportType::TeleportPhysics);
	Hull->SetPhysicsLinearVelocity(Fast);
	Hull->SetPhysicsAngularVelocityInRadians(Turning);
	CamFocus += By;
	Safe.Reset();
}

void ABuggyPawn::Hop(float Speed) { Hull->AddImpulse(FVector(0, 0, Speed), NAME_None, true); }

void ABuggyPawn::Bump(float Keep, float Least)
{
	FScopeLock Lock(&Guard);
	Sim.ScaleSpeed(Keep, Least);
}

void ABuggyPawn::LaunchFrom(const FVector& Speed, const FVector& From)
{
	Hull->SetPhysicsLinearVelocity(Speed);
	Hull->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	CamKick = 0.7f;
	Sound->Splash = 1.f;
	Sound->Thump = 0.8f;
	for (int32 i = 0; i < 3; ++i) Burst(From + FVector(0, 0, 40.f * i), ADriveMap::IsDesert(GetWorld()) ? EBuggyGround::Sand : EBuggyGround::Water, 22, 1.f);
}

void ABuggyPawn::Knock(const FVector& Push, float SpinSeconds, float Side)
{
	Hull->AddImpulse(Push, NAME_None, true);
	CamKick = FMath::Max(CamKick, FMath::Clamp((float)Push.Size() / 900.f + (SpinSeconds > 0.f ? 0.35f : 0.f), 0.f, 1.f));
	FScopeLock Lock(&Guard);
	if (SpinSeconds > 0.f) Sim.SpinOut(SpinSeconds, FMath::Max(1, FMath::RoundToInt(SpinSeconds * 1.6f)), Side);
}

void ABuggyPawn::SetOthers(const TArray<const AActor*>& Racers)
{
	RacersNearby = Racers;
	FScopeLock Lock(&Guard);
	Sim.Others = Racers;
}

void ABuggyPawn::HitBody(UPrimitiveComponent*, AActor* Other, UPrimitiveComponent*, FVector, const FHitResult& Hit)
{
	const FVector Away = ((GetActorLocation() - Hit.ImpactPoint) | Hit.ImpactNormal) >= 0 ? FVector(Hit.ImpactNormal) : -FVector(Hit.ImpactNormal);
	Touched = NameOf(Hit);
	// Hard wall or barrier crash: pulse Crash rumble (skip gentle scrapes and rivals, which RaceDirector handles).
	const float IntoWall = -(State.Velocity | Away);
	const bool bRival = Other && Other->GetClass()->GetName().Contains(TEXT("Rival"));
	const float NowSec = GetWorld() ? GetWorld()->GetTimeSeconds() : 0.f;
	if (!bRival && IntoWall > 650.f && FMath::Abs(Away.Z) < 0.65f && NowSec - WallRumbleAt >= 0.35f)
	{
		WallRumbleAt = NowSec;
		const float Scale = FMath::Clamp((IntoWall - 500.f) / 1000.f, 0.35f, 1.f);
		if (ARaceController* RC = Cast<ARaceController>(GetController())) PadRumble::Pulse(RC, RC->UsingGamepad(), PadRumble::EKind::Crash, Scale);
		else if (ARoundController* PC = Cast<ARoundController>(GetController())) PadRumble::Pulse(PC, PC->UsingGamepad(), PadRumble::EKind::Crash, Scale);
		else if (ATripController* TC = Cast<ATripController>(GetController())) PadRumble::Pulse(TC, TC->UsingGamepad(), PadRumble::EKind::Crash, Scale);
	}
	if (Bounce(Away, Other)) return;
	if (bAutoDrive && bPaceAutoHold && FPhonePace::IsBetween())
	{
		bPendingPaceScrape = true;
		PendingPaceScrapeAway = Away;
		return;
	}
	bPendingPaceScrape = false;
	FScopeLock Lock(&Guard);
	Sim.Scrape(Away);
}

void ABuggyPawn::Recover(const TCHAR* Why)
{
	if (OnRecover && OnRecover(Why)) return;
	++Recoveries;
	const FVector Here = GetActorLocation() / 100.;
	Troubles.Add(FString::Printf(TEXT("%s at %.0f, %.0f (height %.1f, touched %s)"), Why, Here.X, -Here.Y, Here.Z, *Touched));
	const float Now = GetWorld()->GetTimeSeconds();
	// Skip the newest spot: it may be the very edge the car just drove off.
	while (Safe.Num() > 1 && Now - Safe.Last().Time < 1.f) Safe.Pop();
	const bool bAgain = Now - LastRecovery < 5.f;
	LastRecovery = Now;
	// A lane, a falling cube or another moving obstacle may now occupy a
	// remembered spot. Repeats, flips and the marked fallback skip OpenGround.
	const FMapTrick* Trick = FMapTrick::Get();
	const float Clearance = float(Shape->Hull.Size2D());
	const auto Allowed = [Trick, Clearance](const FVector& P) { return !Trick || Trick->CanPutBack(P, Clearance); };
	Safe.RemoveAll([&](const FSafeSpot& S) { return S.Where.Z - Shape->HullHeight < AMovingWater::DryZ || !Allowed(S.Where); });
	// Stuck at the same place again: the good spot from a moment ago leads straight back into it, so the car lands farther away each time.
	const bool bStuck = !FCString::Strcmp(Why, TEXT("stuck"));
	const bool bCaught = bStuck || !FCString::Strcmp(Why, TEXT("on its roof"));
	const double Away = bCaught ? Caught.Away(GetActorLocation(), Now) : 0.;
	if (Away > 0.) Safe.RemoveAll([&](const FSafeSpot& S) { return FVector::Dist(S.Where, GetActorLocation()) < Away; });
	if (Safe.Num() && !bAgain)
	{
		FSafeSpot Spot = Safe.Pop();
		// Looking behind a repeat spot could undo the minimum distance just enforced.
		if (!bStuck || Away > 0. || !(PutBack::Ahead > 0.f) || OpenGround(Spot))
		{
			PlaceAt(Spot.Where, Spot.Heading, 5.f);
			return;
		}
	}
	if (Map)
	{
		// Nothing good nearby, or that spot didn't help: use the closest marked one. After being stuck here before, the closest that is far enough away, or else the farthest there is.
		const FTransform* Best = &Map->Start;
		const FTransform* Farthest = nullptr;
		double Near = Map->Recovery.IsEmpty() ? 0 : TNumericLimits<double>::Max(), Far = -1.;
		for (const FTransform& T : Map->Recovery)
		{
			if (!Allowed(T.GetLocation())) continue;
			const double D = FVector::DistSquared(T.GetLocation(), GetActorLocation());
			if (D > Far) { Far = D; Farthest = &T; }
			if (D < Near && D >= Away * Away) { Near = D; Best = &T; }
		}
		if (Farthest && Near == TNumericLimits<double>::Max()) Best = Farthest;
		Safe.Reset();
		PlaceAt(Best->GetLocation(), Best->GetRotation().GetForwardVector());
	}
}

bool ABuggyPawn::OpenGround(FSafeSpot& Spot)
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BuggyOpenGround), true, this);
	Q.AddIgnoredActors(RacersNearby);
	PutBack::FSearch Search(*GetWorld(), *Shape, Q);
	const float Metres = FMath::Min(PutBack::Ahead, 20.f);
	const float Water = Map ? AWaterSkin::LevelFor(*Map) : Sim.WaterLevel;
	const FMapTrick* Trick = FMapTrick::Get();
	const float Radius = Shape->Hull.Size2D();
	const auto Good = [&](const FVector& P)
	{
		// Recheck the floor we actually found, including old spots saved before the water or scenery moved.
		const double Z = P.Z - Shape->HullHeight;
		if (Z < AMovingWater::DryZ || Z <= Water || ShutIn::At(GetWorld(), P)) return false;
		if (Trick && !Trick->CanPutBack(P, Radius)) return false;
		return !Map || (P.X > Map->PlayMin.X && P.Y > Map->PlayMin.Y && P.X < Map->PlayMax.X && P.Y < Map->PlayMax.Y && P.Z >= Map->PlayMin.Z);
	};
	// Prefer the latest safe spot, then a short move back, then an older spot. Only use a marked start if no checked landing is safe.
	const PutBack::ERoom First = Search.Find(Spot.Where, Spot.Heading, Metres, PutBack::Back, Good);
	if (First == PutBack::ERoom::Open) return true;
	int32 ShortSpot = INDEX_NONE;
	for (int32 i = Safe.Num() - 1; i >= 0 && Search.Left > 0; --i)
	{
		const PutBack::ERoom Room = Search.Find(Safe[i].Where, Safe[i].Heading, Metres, 0.f, Good);
		if (Room == PutBack::ERoom::Open)
		{
			Spot = Safe[i];
			Safe.SetNum(i);
			return true;
		}
		if (Room == PutBack::ERoom::Short && ShortSpot == INDEX_NONE) ShortSpot = i;
	}
	if (First == PutBack::ERoom::Short) return true;
	if (ShortSpot == INDEX_NONE) return false;
	Spot = Safe[ShortSpot];
	Safe.SetNum(ShortSpot);
	return true;
}

void ABuggyPawn::WatchForTrouble(float Dt)
{
	const FVector At = GetActorLocation();
	const float Speed = State.Velocity.Size();
	const FVector Up = GetActorUpVector();

	SafeTimer -= Dt;
	// Not where no car can drive out, see ShutIn.h: a good spot in there would put the car straight back.
	if (SafeTimer <= 0.f && State.GroundedWheels == 4 && State.GroundNormal.Z > 0.88f && Up.Z > 0.85f && Speed > 300.f && State.WaterDepth < 5.f && !State.bDrifting
		&& !ShutIn::At(GetWorld(), At))
	{
		SafeTimer = 0.45f;
		Safe.Add({ At, GetActorForwardVector(), GetWorld()->GetTimeSeconds() });
		if (Safe.Num() > 12) Safe.RemoveAt(0);
	}

	// Held in the garage, a bale, a boss's grip or wrecked, it stays where it is put.
	if (bHeld || bWrecked) { StuckTime = LyingTime = HardTime = 0.f; GotNowhere.Reset(); Wedged.Reset(); return; }

	if (Map)
	{
		const bool bOut = At.X < Map->PlayMin.X || At.Y < Map->PlayMin.Y || At.X > Map->PlayMax.X || At.Y > Map->PlayMax.Y || At.Z < Map->PlayMin.Z;
		if (bOut || State.WaterDepth > Map->MaxWaterDepth) { Dips += !bOut; Recover(bOut ? TEXT("left the map") : TEXT("deep water")); return; }
	}

	if (Sim.Place.bFloat) { StuckTime = LyingTime = HardTime = 0.f; GotNowhere.Reset(); Wedged.Reset(); return; }

	// On its roof or side: hop, and the car rights itself in the air.
	// Where things fall slowly, a car hangs in the air for a moment at the top of a jump. That isn't lying around, unless it's upside down and doesn't move.
	// The same goes for a jump straight up anywhere: at the top the car is slow for longer than the hop waits, and it got the hop metres above the ground.
	// A car that hangs on an edge with the ground far below doesn't move, and that one does get its hop.
	const bool bHangs = State.AirTime > 0.3f && (Sim.Place.AirGravity < 0.9f ? Up.Z >= 0.4f || Speed > 50.f : State.HighUp > LyingHigh && Speed > 50.f);
	const bool bLying = State.GroundedWheels < 2 && Speed < 350.f && !bHangs && !InBounce(State, Up.Z);
	LyingTime = bLying ? LyingTime + Dt : 0.f;
	const bool bHops = LyingTime > 0.55f;
	if (bHops)
	{
		LyingTime = -0.6f;
		Hull->AddImpulse(FVector(0, 0, 520.f), NAME_None, true);
		{ FScopeLock Lock(&Guard); Sim.ClearAir(); }
	}
	// Under a low ceiling the hop gets it nowhere, and its speed for a moment looks to the clocks below as if the car were moving.
	if (Wedged.Tick(At, Dt, bHops, State.GroundedWheels >= 3 && Up.Z > 0.8f)) { Recover(TEXT("stuck")); Hops = 0; return; }
	HardTime = (Up.Z < 0.4f || State.GroundedWheels == 0) && Speed < 500.f && !bHangs ? HardTime + Dt : 0.f;

	const FBuggyInput& In = Used;
	const bool bTries = !bHold && FMath::Abs(In.Throttle) > PutBack::Gas && (!In.bDrift || FMath::Abs(In.Steer) > 0.25f); // holding the brake is not being stuck
	StuckTime = bTries && Speed < 90.f ? StuckTime + Dt : 0.f;
	// A car that rocks against a wall or rubs along a rock is faster than that every moment or two and stays where it is. Where it got to tells.
	const bool bNowhere = GotNowhere.Tick(At, Dt, bTries, Speed);
	if (bNowhere) StuckTime = 1.f;
	HopRest -= Dt;
	if (StuckTime > 0.9f && Hops < 2)
	{
		// Going nowhere: a small hop the way the player wants to go, before anyone thinks of pressing R. The second one tries the side.
		StuckTime = 0.f;
		++Hops; ++TotalHops; HopRest = bNowhere ? 4.f + PutBack::NowhereSeconds : 4.f; // such a car needs the seconds again before it counts once more, and the put-back comes after two hops in a row
		const FVector Go = GetActorForwardVector().GetSafeNormal2D() * FMath::Sign(In.Throttle);
		const FVector Side(-Go.Y, Go.X, 0);
		const float Lean = FMath::Abs(In.Steer) > 0.2f ? FMath::Sign(In.Steer) : Hops % 2 ? 0.35f : -1.f;
		Hull->SetPhysicsLinearVelocity(FVector(0, 0, 430.f + 90.f * Hops) + Go * (Hops == 1 ? 330.f : 120.f) + Side * (Lean * (Hops == 1 ? 120.f : 330.f)));
		FScopeLock Lock(&Guard);
		Sim.ClearAir();
	}
	else if (HopRest <= 0.f) Hops = 0;
	if (StuckTime > 0.9f || HardTime > 2.6f) { Recover(StuckTime > 0.9f ? TEXT("stuck") : TEXT("on its roof")); Hops = 0; }
}

// ---------------------------------------------------------------- looks

void ABuggyPawn::DriveThis(FName Car)
{
	const FCarModel& To = FCarModel::Of(Car);
	const bool bNew = &To != Shape;
	if (bNew)
	{
		const FVector At = GetActorLocation(), Nose = GetActorForwardVector();
		const FVector Fast = Hull->GetPhysicsLinearVelocity(), Turning = Hull->GetPhysicsAngularVelocityInRadians();
		const float Speed = State.ForwardSpeed / 100.f, Taller = To.HullHeight - Shape->HullHeight, Slide = State.SlipAngle;
		Shape = &To;
		WearShape();
		if (State.GroundedWheels > 0)
		{
			PlaceAt(At, Nose, Speed, false, true);
			// The new car stands on the road, and goes on exactly as the old one went: sideways too when it slides, and turning as it turned.
			// PlaceAt alone would turn the whole speed into the way the nose points, which ends a slide and takes its sideways part away.
			Hull->SetPhysicsLinearVelocity(Fast);
			Hull->SetPhysicsAngularVelocityInRadians(Turning);
			FScopeLock Lock(&Guard);
			Sim.State.Velocity = Fast; Sim.State.SlipAngle = Slide;
			State.Velocity = Fast; State.SlipAngle = Slide;
		}
		else
		{
			// In the middle of a jump the new car simply flies on.
			SetActorLocation(At + GetActorUpVector() * Taller, false, nullptr, ETeleportType::TeleportPhysics);
			Hull->SetPhysicsLinearVelocity(Fast);
			Hull->SetPhysicsAngularVelocityInRadians(Turning);
		}
	}
	// The F1 menu holds the numbers of today's car, so it has to know which one that is.
	if (UGameInstance* Game = GetGameInstance()) if (UTunePanel* Panel = Game->GetSubsystem<UTunePanel>()) Panel->ShowVehicle(Shape->Name);
	if (bNew) OnCarChanged.Broadcast();
}

void ABuggyPawn::Dress()
{
	const FCarModel& C = *Shape;
	const auto Mesh = [&C](const TCHAR* Name) -> UStaticMesh* { return Name ? Load<UStaticMesh>(FString::Printf(TEXT("%s%s.%s"), C.Folder, Name, Name)) : nullptr; };
	Body->SetStaticMesh(Mesh(TEXT("Body")));
	// Only the buggy has a board that comes off its roof (lives in /Game/Art/Car/ even when OneCar loads the body from /Game/Art/One/car/).
	Board->SetStaticMesh(C.Name == "Buggy" ? LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Art/Car/Surfboard.Surfboard"), nullptr, LOAD_NoWarn | LOAD_Quiet) : nullptr);
	for (int32 i = 0; i < 4; ++i)
	{
		Wheels[i]->SetStaticMesh(Mesh(C.WheelMesh[i]));
		Calipers[i]->SetStaticMesh(Mesh(C.CaliperMesh[i]));
	}
	for (UStaticMeshComponent* P : PartMeshes) if (P) P->DestroyComponent();
	PartMeshes.Reset(); Parts.Reset();
	for (const FCarPart& Is : C.Parts)
	{
		UStaticMesh* M = Mesh(Is.Mesh);
		if (!M) { UE_LOG(LogTemp, Warning, TEXT("%s has no part called %s"), *C.Name.ToString(), Is.Mesh); continue; }
		UStaticMeshComponent* P = NewObject<UStaticMeshComponent>(this);
		P->SetStaticMesh(M);
		P->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		P->SetupAttachment(Hull);
		P->RegisterComponent();
		PartMeshes.Add(P); Parts.Add({ P, Is });
	}
	LoadDriver();
	Driver->SetRelativeLocation(ArtTurn.UnrotateVector(C.Seat));
}

void ABuggyPawn::WearShape()
{
	const FCarModel& C = *Shape;
	{
		// The physics thread reads the wheels, so it waits a moment.
		FScopeLock Lock(&Guard);
		for (int32 i = 0; i < 4; ++i) { Sim.Mounts[i] = C.Wheels[i] - FVector(0, 0, C.HullHeight); Sim.Radii[i] = C.Radius[i]; }
	}
	Hull->SetBoxExtent(C.Hull);
	Roof->SetCapsuleSize(C.RoofSize.X, C.RoofSize.Y);
	Roof->SetRelativeLocation(C.Roof);
	Hull->BodyInstance.InertiaTensorScale = C.Inertia;
	Hull->SetMassOverrideInKg(NAME_None, C.Mass);
	Hull->SetCenterOfMass(FVector(0, 0, C.CentreOfMass));
	Dress();
	Sound->UseVoice(FCarVoice::Of(C.Name));
	// The taps of the personal wave were made for the buggy's sides.
	for (UStaticMeshComponent* W : Worn) if (W) W->SetVisibility(C.Name == "Buggy");
	// A car that was just put together is grey until its pictures have grown. Ask for them now.
	FFirstLook::Wear(*this);
	BikeLean = WeightUp = WeightSpeed = JawOpen = JawSpeed = FlapOpen = 0.f;
	FNewCarLooks::Wear(NewLooks, *this);
	SyncCleanBuggy();
	FOnePaint::Refresh(GetWorld());
	FeelHome();
}

void ABuggyPawn::SyncCleanBuggy()
{
	const bool bOverlap = !bCleanBuggy;
	if (Hull) Hull->SetGenerateOverlapEvents(bOverlap);
	if (Roof) Roof->SetGenerateOverlapEvents(bOverlap);
	if (Body) Body->SetGenerateOverlapEvents(bOverlap);
	if (Board) Board->SetGenerateOverlapEvents(bOverlap);
	for (int32 i = 0; i < 4; ++i)
	{
		if (Wheels[i]) Wheels[i]->SetGenerateOverlapEvents(bOverlap);
		if (Calipers[i]) Calipers[i]->SetGenerateOverlapEvents(bOverlap);
	}
	for (UStaticMeshComponent* P : PartMeshes) if (P) P->SetGenerateOverlapEvents(bOverlap);
	for (UStaticMeshComponent* W : Worn) if (W) W->SetGenerateOverlapEvents(bOverlap);
	if (Driver)
	{
		Driver->SetGenerateOverlapEvents(bOverlap);
		Driver->bEnableUpdateRateOptimizations = bCleanBuggy;
		Driver->VisibilityBasedAnimTickOption = bCleanBuggy
			? EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered
			: EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
		Driver->SetComponentTickInterval(bCleanBuggy ? (1.f / 30.f) : 0.f);
	}
}

void ABuggyPawn::ShowRacks(const TArray<FString>& Names) { if (NewLooks) NewLooks->ShowRacks(Names); }
bool ABuggyPawn::HasPlainLooks() const { return NewLooks && NewLooks->IsPlain(); }

void ABuggyPawn::Pose(USceneComponent* Part, FVector At, FQuat Turn, const FVector& Scale) const
{
	const FVector Foot(0, 0, -Shape->HullHeight);
	if (NoseUp != 0.f)
	{
		// The rear wheel stays on the road. Flat on its back the seat would be in the ground, so all of it comes up a little.
		const FVector Axle(Shape->Wheels[2].X, 0, Shape->Wheels[2].Z - Shape->HullHeight);
		const FQuat Rear(FRotator(NoseUp, 0, 0));
		At = Axle + Rear.RotateVector(At - Axle) + FVector(0, 0, 25.f * FMath::Clamp((NoseUp - 60.f) / 40.f, 0.f, 1.f));
		Turn = Rear * Turn;
	}
	if (BikeLean != 0.f)
	{
		const FQuat Lean(FVector::ForwardVector, -FMath::DegreesToRadians(BikeLean));
		At = Foot + Lean.RotateVector(At - Foot);
		Turn = Lean * Turn;
	}
	if (StuntTurn != 0.f)
	{
		const FQuat Spin(FVector::UpVector, FMath::DegreesToRadians(StuntTurn));
		At = Spin.RotateVector(At);
		Turn = Spin * Turn;
	}
	// Giant mode: everything grows from the ground up. And a crowd carries all of it.
	Part->SetRelativeTransform(FTransform(Turn, Foot + (At - Foot) * Size + FVector(0, 0, SurfLift), Scale * Size));
}

void ABuggyPawn::MoveParts(float Dt)
{
	const UBuggyTuning& T = Tuning();
	const FCarModel& C = *Shape;
	const FQuat Art(ArtTurn);
	const bool bAir = State.GroundedWheels == 0 && State.AirTime > 0.08f;
	Size = FMath::FInterpTo(Size, WantSize, Dt, 5.f);
	// Crowd surfing: the car goes up, and the board flies over the hood and slides in under the wheels.
	Surfed = FMath::FInterpConstantTo(Surfed, bSurfing ? 1.f : 0.f, Dt, 3.2f);
	Swing = Surfed > 0.f ? Swing + Dt : 0.f;
	const float Eased = Surfed * Surfed * (3.f - 2.f * Surfed);
	SurfLift = 128.f * Eased + 7.f * Eased * FMath::Sin(Swing * 5.3f);
	NoseUp = FMath::FInterpTo(NoseUp, FMath::Max(WantNose, Rears), Dt, 8.f);
	Rears = 0.f;
	if (Board->GetStaticMesh())
	{
		// On the roof the piece sits where the art has it. Its middle is there, in cm.
		static const FVector Rooftop(0, -47.5, 211.5), Under(0, 0, -9);
		const float Grow = FMath::Lerp(1.f, 1.7f, Eased);
		const FQuat Flip(FVector::ForwardVector, Eased * 2.f * PI);
		const FVector Middle = FMath::Lerp(Rooftop, Under, Eased) + FVector(0, -330.f, 60.f) * FMath::Sin(Eased * PI);
		Board->SetRelativeTransform(FTransform(Flip, Middle - Flip.RotateVector(Rooftop * Grow), FVector(Grow)));
	}
	float Up[4]; // how far each wheel is above its place at rest, in cm
	for (int32 i = 0; i < 4; ++i) Up[i] = FMath::Clamp(State.Wheels[i].Lift, 0.f, (T.TravelDown + T.TravelUp) * 100.f + 4.f) - T.TravelDown * 100.f;

	if (C.bBike)
	{
		// As far over as it takes to balance the turn, a bit more in a slide. In the air the player leans it.
		const float Pull = State.ForwardSpeed * float(State.AngularVelocity | GetActorUpVector());
		const float Want = bAir ? State.SteerAngle * 0.6f : FMath::RadiansToDegrees(FMath::Atan(Pull / 981.f)) * (State.bDrifting ? 1.15f : 1.f);
		BikeLean = FMath::FInterpTo(BikeLean, FMath::Clamp(Want, -C.MostLean, C.MostLean), Dt, bAir ? 4.f : 7.f);
		Up[0] = Up[1] = (Up[0] + Up[1]) * 0.5f;
		Up[2] = Up[3] = (Up[2] + Up[3]) * 0.5f;
	}
	Pose(Body, FVector(0, 0, -C.HullHeight), FQuat(FRotator(1.6f * Eased * FMath::Sin(Swing * 3.1f), 0, 2.6f * Eased * FMath::Sin(Swing * 4.1f))) * Art);

	const FQuat Steer(FVector::UpVector, FMath::DegreesToRadians(State.SteerAngle));
	// A bike's fork: turns about its slanted stem, and the front wheel slides along it.
	const FCarPart* Fork = C.Parts.FindByPredicate([](const FCarPart& P) { return P.Kind == ECarPart::Fork; });
	const FCarPart* Arm = C.Parts.FindByPredicate([](const FCarPart& P) { return P.Kind == ECarPart::Swingarm; });
	const FVector Stem = Fork ? FVector(-Fork->To.Y, -Fork->To.X, Fork->To.Z).GetSafeNormal() : FVector::UpVector, StemAt = Fork ? C.FromArt(Fork->At) : FVector::ZeroVector;
	const FQuat ForkTurn(Stem, FMath::DegreesToRadians(State.SteerAngle));
	const auto OnFork = [&](const FVector& Rest) { return StemAt + ForkTurn.RotateVector(Rest - StemAt) + Stem * (Up[0] / FMath::Max(Stem.Z, 0.3)); };
	// And its swingarm: long enough to carry the rear wheel up and down.
	FVector ArmAt = FVector::ZeroVector, ArmRest = FVector::BackwardVector, ArmNow = ArmRest; FQuat ArmTurn = FQuat::Identity;
	if (Arm)
	{
		ArmAt = C.FromArt(Arm->At); ArmRest = C.FromArt(Arm->To) - ArmAt;
		const double Long = ArmRest.Size(), Z = FMath::Clamp(ArmRest.Z + Up[2], -Long * 0.9, Long * 0.9);
		ArmNow = FVector(-FMath::Sqrt(Long * Long - Z * Z), ArmRest.Y, Z);
		ArmTurn = FQuat::FindBetweenVectors(ArmRest, ArmNow);
	}

	for (int32 i = 0; i < 4; ++i)
	{
		const FBuggyWheelState& W = State.Wheels[i];
		WheelTurn[i] = FMath::Fmod(WheelTurn[i] + W.SpinSpeed * Dt, 2.f * PI);
		if (!Wheels[i]->GetStaticMesh()) continue;
		const FQuat Roll(FVector::RightVector, WheelTurn[i]);
		FVector At = Sim.Mounts[i] + FVector(0, 0, Up[i]);
		FQuat Way = i < 2 ? Steer : FQuat::Identity;
		if (C.bBike) { At.Y = 0; if (i < 2) { At = OnFork(FVector(Sim.Mounts[i].X, 0, Sim.Mounts[i].Z)); Way = ForkTurn; } else At = ArmAt + ArmNow; }
		Pose(Wheels[i], At, Way * Roll * Art);
		if (Calipers[i]->GetStaticMesh()) Pose(Calipers[i], At, Way * Art);
	}
	if (NewLooks && !bPortrait) NewLooks->Move(*this, Dt, Up, WheelTurn);
	if (Parts.IsEmpty()) return;

	// The weight in the bed floats up in the air and comes down just after the wheels: a second thud.
	if (bAir) { WeightSpeed = 0.f; WeightUp = FMath::FInterpTo(WeightUp, 12.f, Dt, 3.5f); }
	else if (WeightUp > 0.f)
	{
		WeightSpeed += 1100.f * Dt; WeightUp -= WeightSpeed * Dt;
		if (WeightUp <= 0.f)
		{
			WeightUp = 0.f;
			if (WeightSpeed > 90.f && State.AirTime <= 0.f)
			{
				if (!bFlopSound)
				{
					if (Sound->HasVoice()) Sound->Cue(FCarVoice::Weight, FMath::Clamp(WeightSpeed / 160.f, 0.25f, 1.f)); else Sound->Thump = 0.55f;
				}
				CamKick = FMath::Max(CamKick, 0.35f);
			}
			bFlopSound = false;
		}
	}
	JawSpeed += (-JawOpen * 190.f - JawSpeed * 9.f) * Dt;
	JawOpen = FMath::Clamp(JawOpen + JawSpeed * Dt, 0.f, 16.f);
	if (JawOpen <= 0.f) JawSpeed = FMath::Max(JawSpeed, 0.f);
	const float Puff = State.bBoosting ? 55.f : FMath::Abs(Used.Throttle) * (16.f + 9.f * FMath::Sin(float(FMath::Fmod(CamClock * 31.0, UE_DOUBLE_TWO_PI))));
	FlapOpen = FMath::FInterpTo(FlapOpen, Puff, Dt, 14.f);

	for (const FPart& P : Parts)
	{
		const FVector From = C.FromArt(P.Is.At), To = C.FromArt(P.Is.To);
		const float Left = Up[P.Is.Axle * 2], Right = Up[P.Is.Axle * 2 + 1];
		const FVector AxleRest(C.Wheels[P.Is.Axle * 2].X, 0, C.Wheels[P.Is.Axle * 2].Z - C.HullHeight), AxleNow = AxleRest + FVector(0, 0, (Left + Right) * 0.5f);
		const FQuat Tilt = FQuat::FindBetweenVectors(FVector::RightVector, FVector(0, 2.0 * FMath::Abs(C.Wheels[P.Is.Axle * 2].Y), Right - Left));
		switch (P.Is.Kind)
		{
		case ECarPart::Axle: Pose(P.Mesh, AxleNow, Tilt * Art); break;
		case ECarPart::Stretch: case ECarPart::Aim: case ECarPart::AimLow:
		{
			const FVector End = Arm ? ArmAt + ArmTurn.RotateVector(To - ArmAt) : AxleNow + Tilt.RotateVector(To - AxleRest);
			const FVector Line = End - From;
			const FQuat Aim = FQuat::FindBetweenVectors(C.bHangDown ? FVector::DownVector : To - From, Line);
			Pose(P.Mesh, P.Is.Kind == ECarPart::AimLow ? End : From, Aim * Art, P.Is.Kind == ECarPart::Stretch ? FVector(1, 1, Line.Size() / FMath::Max((To - From).Size(), 1.0)) : FVector::OneVector);
			break;
		}
		case ECarPart::Weight: Pose(P.Mesh, From + FVector(0, 0, WeightUp), Art); break;
		case ECarPart::Jaw: Pose(P.Mesh, From, FQuat(FRotator(-JawOpen, 0, 0)) * Art); break;
		case ECarPart::Flap: Pose(P.Mesh, From, FQuat(FRotator(FlapOpen, 0, 0)) * Art); break;
		case ECarPart::Fork: Pose(P.Mesh, From, ForkTurn * Art); break;
		case ECarPart::Slider: Pose(P.Mesh, OnFork(From), ForkTurn * Art); break;
		case ECarPart::Swingarm: Pose(P.Mesh, ArmAt, ArmTurn * Art); break;
		}
	}
}

FLinearColor ABuggyPawn::GroundColor(EBuggyGround Ground)
{
	switch (Ground)
	{
	case EBuggyGround::Grass: return FLinearColor(0.22f, 0.38f, 0.07f);
	case EBuggyGround::Sand: return FLinearColor(0.86f, 0.55f, 0.24f);
	case EBuggyGround::Mud: return FLinearColor(0.20f, 0.075f, 0.03f);
	case EBuggyGround::Water: return FLinearColor(0.75f, 0.97f, 1.0f);
	case EBuggyGround::Wood: return FLinearColor(0.75f, 0.45f, 0.22f);
	default: return FLinearColor(0.66f, 0.28f, 0.10f);
	}
}

void ABuggyPawn::Burst(const FVector& At, EBuggyGround Ground, int32 Count, float Power)
{
	const bool bWet = Ground == EBuggyGround::Water;
	for (int32 i = 0; i < Count; ++i)
	{
		FPuff P;
		const FVector Out = FMath::VRand().GetSafeNormal2D();
		P.Pos = At + Out * 20.f;
		P.Vel = Out * FMath::FRandRange(120.f, 380.f) * (0.5f + Power) + FVector(0, 0, FMath::FRandRange(80.f, bWet ? 760.f : 260.f) * (0.4f + Power)) + State.Velocity * 0.25f;
		P.Size = FMath::FRandRange(bWet ? 6.f : 34.f, bWet ? 22.f : 78.f);
		P.Grow = bWet ? 0.7f : 3.2f;
		P.Solid = bWet ? 1.f : 0.6f;
		P.Life = FMath::FRandRange(0.4f, 0.95f);
		P.Gravity = bWet ? 980.f : -40.f;
		P.Drag = bWet ? 0.5f : 3.f;
		P.Color = (bWet ? GroundColor(Ground) : SnowLook::Dust(GetWorld(), GroundColor(Ground))) * FMath::FRandRange(0.85f, 1.15f);
		P.Glow = bWet ? 0.25f : 0.05f;
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
		if (P.Solid < 1.f && FPhoneLook::bSolidDust) { PuffLocal::Crumbs(*Puffs, P); continue; }
		(P.Solid < 1.f ? Dust : Puffs)->Add(P);
	}
}

void ABuggyPawn::MakeEffects(float Dt)
{
	const float Speed = State.Velocity.Size() * 0.01f;
	const FVector Back = -GetActorForwardVector();

	// Dust and spray from the wheels
	float Amount = 0.f;
	if (State.GroundedWheels)
	{
		Amount = FMath::Clamp((Speed - 5.f) / 18.f, 0.f, 1.f) * 34.f;
		if (State.bDrifting) Amount += 90.f;
		if (State.bBoosting) Amount += 16.f;
		if (State.Ground == EBuggyGround::Water) Amount = Sea ? 0.f : Amount * 1.8f + FMath::Min(Speed * 3.f, 40.f);
		if (State.Ground == EBuggyGround::Sand) Amount *= 1.5f;
		if (State.Ground == EBuggyGround::Wood) Amount *= 0.2f;
	}
	DustDebt += Amount * Dt;
	for (; DustDebt >= 1.f; DustDebt -= 1.f)
	{
		const int32 Rear = 2 + (FMath::RandBool() ? 1 : 0);
		const FBuggyWheelState& W = State.Wheels[Rear];
		if (!W.bGrounded || FWheelStrips::Covers(this, W.Ground)) continue;
		const EBuggyGround Under = FDrainFlood::Wets(this) ? EBuggyGround::Water : W.Ground; // the flood in "Down the Drain" lies on a dirt road
		const bool bWet = Under == EBuggyGround::Water;
		const bool bClod = W.Ground == EBuggyGround::Mud || (W.Ground == EBuggyGround::Grass && FMath::FRand() < 0.75f);
		FPuff P;
		P.Pos = WheelGround(Rear) + FMath::VRand() * 14.f + FVector(0, 0, 8);
		P.Vel = Back * FMath::FRandRange(60.f, 260.f) + State.Velocity * 0.22f + FMath::VRand() * 90.f + FVector(0, 0, bWet ? FMath::FRandRange(180.f, 480.f) : bClod ? 260.f : 90.f);
		P.Size = bWet ? FMath::FRandRange(5.f, 18.f) : bClod ? FMath::FRandRange(4.f, 10.f) * Shape->DustSize : FMath::FRandRange(34.f, 66.f) * Shape->DustSize;
		P.Grow = bWet || bClod ? 0.8f : 3.6f;
		P.Solid = bWet || bClod ? 1.f : 0.5f;
		P.Life = FMath::FRandRange(0.35f, 0.85f);
		P.Gravity = bWet || bClod ? 980.f : -50.f;
		P.Drag = bWet || bClod ? 0.4f : 2.4f;
		P.Color = (bWet ? GroundColor(Under) : SnowLook::Dust(GetWorld(), GroundColor(Under))) * FMath::FRandRange(0.85f, 1.2f);
		P.Glow = bWet ? 0.25f : 0.05f;
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
		if (P.Solid < 1.f && FPhoneLook::bSolidDust) { PuffLocal::Crumbs(*Puffs, P); continue; }
		(P.Solid < 1.f ? Dust : Puffs)->Add(P);
	}

	for (FJetSeen& J : Jets) J.bBurns = false;
	// Resolve the moving part once, even when eight pipes and a handful of sparks share it.
	const bool bJet = (State.bBoosting || bJetsAlways || bShowMyJets) && KickShown > 0.f;
	const FTransform Seen = bJet || State.bBoosting ? Drawn(Shape->ExhaustPart) : FTransform::Identity;
	if (bJet)
	{
		// A better engine burns longer: 14 m/s² is what a new buggy has, 21 a full one.
		const float Engine = FMath::Clamp(Tuning().BoostAccel / 14.f, 0.8f, 1.6f);
		const float Long = FMath::Min(KickShown, 2.f) * Size * Shape->FlameSize * Engine * FMath::Clamp(Tuning().CamDistance / 8.4f, 1.f, 1.6f) * (1.f + 0.6f * BoostKick);
		const float Blue = FMath::SmoothStep(0.1f, 0.6f, BoostKick);
		for (int32 i = 0; i < Shape->JetCount(); ++i)
		{
			Jets[i] = { Seen.TransformPosition(Shape->PipeAt(i)), Seen.GetRotation().RotateVector(Shape->FlameWay * Shape->PipeSide(i)).GetSafeNormal(), true };
			// Shorter at once, so it never sticks in the ground, and longer again softly.
			const float Room = RoomForJet(Jets[i], StripFx::JetLength * Long);
			JetRoom[i] = Room < JetRoom[i] ? Room : FMath::FInterpTo(JetRoom[i], Room, Dt, 12.f);
			Jets[i].Long = StripFx::JetLength * Long * JetRoom[i];
			// Shorter doesn't mean slimmer.
			Jet(this, Jets[i].At, Jets[i].Way, float(FMath::Fmod(CamClock, 10000.0)) + i * 0.13f, Blue, Long * JetRoom[i], (Shape->Pipes > 1 ? BankWidth : 1.f) / JetRoom[i]);
		}
	}
	// Beside a jet they are only sparks that tear off its tail: small, orange and dim enough to keep their color. As big and bright as they were, they lay on the pipe like white balls.
	const bool bSparks = KickShown > 0.f;
	FlameDebt = State.bBoosting ? FlameDebt + Dt * (bSparks ? 45.f : 110.f) * FMath::Sqrt(float(Shape->Pipes)) : 0.f;
	for (; FlameDebt >= 1.f; FlameDebt -= 1.f)
	{
		const int32 i = FMath::RandRange(0, Shape->JetCount() - 1);
		const FVector Way = Seen.GetRotation().RotateVector(Shape->FlameWay * Shape->PipeSide(i));
		FPuff P;
		P.Pos = Seen.TransformPosition(Shape->PipeAt(i)) + FMath::VRand() * 5.f;
		if (bSparks) P.Pos += Way * (FMath::FRandRange(70.f, 150.f) * Size * Shape->FlameSize);
		P.Vel = State.Velocity * 0.9f + Way * FMath::FRandRange(500.f, 950.f) * (1.f + 0.9f * BoostKick * KickShown) * Size + FMath::VRand() * 60.f;
		// Seen from farther away they are as big on the picture as they were from 8.4 m.
		P.Size = FMath::FRandRange(16.f, 34.f) * Size * Shape->FlameSize * FMath::Lerp(1.f, FMath::Clamp(Tuning().CamDistance / 8.4f, 1.f, 1.6f) * (1.f + 0.35f * BoostKick), FMath::Min(KickShown, 1.f));
		P.Grow = 0.35f;
		P.Life = FMath::FRandRange(0.10f, 0.24f);
		P.Drag = 1.f;
		P.Color = bSparks || FMath::RandBool() ? FLinearColor(1.f, 0.30f, 0.03f) : FLinearColor(0.15f, 0.8f, 1.f);
		P.Glow = 5.f;
		if (bSparks) { P.Size *= 0.28f; P.Glow = 1.6f; }
		(P.Solid < 1.f ? Dust : Puffs)->Add(P);
	}

	// Specks in the air on both sides of the road. They stand still, and the car drives past them: the eye reads its speed from what is close.
	// They stay low and there are no new ones during a jump, because in front of the sky they look like snow.
	if (RaceNow.bOn && !FGameSettings::Live.bCalm && !bWrecked && State.GroundedWheels > 0)
	{
		const float Pace = float(State.Velocity.Size2D()) * 0.01f;
		RaceNow.DebtOfSpecks = FMath::Min(RaceNow.DebtOfSpecks + Dt * Pace * 2.2f * FRaceFeel::Specks * FRaceFeel::Strength, 12.f);
		const FVector Ahead = State.Velocity.GetSafeNormal2D(), Right(-Ahead.Y, Ahead.X, 0.);
		for (; RaceNow.DebtOfSpecks >= 1.f; RaceNow.DebtOfSpecks -= 1.f)
		{
			FPuff Speck;
			Speck.Pos = GetActorLocation() + Ahead * RaceNow.Dice.FRandRange(1800.f, 3600.f) + Right * (RaceNow.Dice.FRandRange(260.f, 900.f) * (RaceNow.Dice.FRand() < 0.5f ? 1.f : -1.f)) + FVector(0, 0, RaceNow.Dice.FRandRange(-20.f, 110.f));
			Speck.Vel = RaceNow.Dice.GetUnitVector() * 40.f; Speck.Size = RaceNow.Dice.FRandRange(3.f, 8.f); Speck.Grow = 1.f; Speck.Life = FMath::Clamp(60.f / FMath::Max(Pace, 6.f), 1.f, 4.f); Speck.Gravity = 0.f; Speck.Drag = 0.2f;
			Speck.Color = FLinearColor(0.85f, 0.7f, 0.46f); Speck.Glow = 0.2f;
			Speck.Rot = FRotator(RaceNow.Dice.FRandRange(0.f, 360.f), RaceNow.Dice.FRandRange(0.f, 360.f), 0);
			Puffs->Add(Speck);
		}
	}

	SmokeDebt = bWrecked ? SmokeDebt + Dt * 26.f : 0.f;
	for (; SmokeDebt >= 1.f; SmokeDebt -= 1.f)
	{
		FPuff P;
		P.Pos = OnDrawn(FVector(-120, FMath::FRandRange(-50.f, 50.f), 20));
		P.Vel = FVector(FMath::FRandRange(-60.f, 60.f), FMath::FRandRange(-60.f, 60.f), FMath::FRandRange(180.f, 340.f));
		P.Size = FMath::FRandRange(26.f, 48.f); P.Grow = 2.6f; P.Life = FMath::FRandRange(0.8f, 1.7f); P.Gravity = -60.f; P.Drag = 0.8f; P.Solid = 0.75f;
		P.Color = FLinearColor(0.05f, 0.055f, 0.07f) * FMath::FRandRange(0.8f, 1.6f);
		(P.Solid < 1.f ? Dust : Puffs)->Add(P);
	}

	WheelStrips.Advance(this, Sea, Dt);
	// Wheels in the water push up waves and spray
	if (Sea) for (int32 i = 0; i < 4; ++i)
	{
		const FBuggyWheelState& W = State.Wheels[i];
		if (!W.bGrounded || W.Ground != EBuggyGround::Water || IsWheelUp(i)) continue;
		const FVector Under = WheelGround(i), At(Under.X, Under.Y, Sea->GetActorLocation().Z);
		Sea->Disturb(At, State.Velocity, 48.f, 1.f, Dt * 60.f);
		if (!FWheelStrips::Covers(this, W.Ground)) Sea->Spray(At, State.Velocity, i < 2 ? 0.8f : State.bDrifting || State.bBoosting ? 2.2f : 1.4f, Dt);
	}

	const bool bWet = State.Ground == EBuggyGround::Water;
	if (bWet && !bWasWet && Speed > 5.f)
	{
		const float Power = FMath::Clamp(Speed / 17.f, 0.5f, 1.35f);
		FVector At = GetActorLocation() - FVector(0, 0, 60);
		if (Sea) At.Z = Sea->GetActorLocation().Z;
		const bool bStrips = StripFx::CarHitsWater(this, At, State.Velocity, Power);
		if (Sea && bStrips) Sea->Disturb(At, FVector(1400.f * Power, 0, 0), 70.f + 70.f * Power, FMath::Min(Power * 1.6f, 2.5f)); // the ripples that come with Sea->Splash
		else if (Sea) Sea->Splash(GetActorLocation() - FVector(0, 0, 60), State.Velocity, Power, 70);
		else if (!bStrips) for (int32 i = 0; i < 4; ++i) if (State.Wheels[i].bGrounded) Burst(WheelGround(i), EBuggyGround::Water, 9, 0.7f);
		Sound->Splash = 1.f;
	}
	bWasWet = bWet;
	Puffs->Advance(Dt);
	Dust->Advance(Dt);
}

void ABuggyPawn::MakeNoise(float Dt)
{
	const UBuggyTuning& T = Tuning();
	const FBuggyInput& In = Used;
	const float Speed = State.Velocity.Size() * 0.01f;
	// Three fake gears, so the note climbs and drops as you speed up.
	// Electricity, pedals and a very polite automatic have no gears you could hear.
	const float Gears = FCarVoice::Gears(Shape->Name), Fast = FMath::Min(Speed, T.TopSpeed * 0.999f) / T.TopSpeed;
	const float Gear = Gears < 1.f ? Fast : FMath::Fmod(Fast * Gears, 1.f);
	const bool bAir = State.GroundedWheels == 0;
	const float Revs = bAir ? 0.55f + 0.45f * FMath::Abs(In.Throttle) : 0.18f + 0.5f * Gear + 0.32f * Speed / T.TopSpeed;
	Sound->Rpm = FMath::FInterpTo(Sound->Rpm.load(), FMath::Clamp(Revs, 0.f, 1.35f), Dt, 7.f);
	Sound->Pitch = Shape->EnginePitch;
	if (Sound->HasVoice())
	{
		// The truck's lids clap whenever you let go of the gas. The bike pops after a while of full gas, and when a boost ends.
		const bool bLetGo = FullGas > (Shape->bBike ? 1.f : 0.15f) && In.Throttle < 0.2f;
		if (bLetGo || (Shape->bBike && bBoostWas && !State.bBoosting)) Sound->Cue(FCarVoice::Lid, 1.f);
		FullGas = In.Throttle > 0.8f ? FullGas + Dt : 0.f;
		bBoostWas = State.bBoosting;
	}
	Sound->Load = FMath::Abs(In.Throttle) * (bAir ? 0.4f : 1.f);
	Sound->Boost = State.bBoosting ? 1.f : 0.f;
	if (Dt > 0.f)
	{
		NoisePush = FMath::FInterpTo(NoisePush, (Speed - NoiseSpeed) / Dt, Dt, 4.f);
		NoiseSpeed = Speed;
		// Quickly back when something happens, slowly away again. Below a third of the top speed the engine is quiet anyway.
		const float Calm = State.bBoosting || bAir || Speed < T.TopSpeed * .35f ? 0.f : 1.f - FMath::Min(FMath::Abs(NoisePush) / 2.5f, 1.f);
		NoiseSteady = FMath::FInterpTo(NoiseSteady, Calm, Dt, Calm < NoiseSteady ? 5.f : .8f);
		Sound->Steady = NoiseSteady;
	}
	Sound->Skid = State.GroundedWheels && State.Ground != EBuggyGround::Water ? FMath::Clamp((FMath::Abs(State.SlipAngle) - 8.f) / 26.f, 0.f, 1.f) * FMath::Min(Speed / 10.f, 1.f) : 0.f;
	Sound->Wind = FMath::Square(FMath::Clamp(Speed / 30.f, 0.f, 1.f)) + (bAir ? 0.12f : 0.f) + 0.3f * BoostKick * KickShown + RaceNow.Air;
	const float Wet = State.Ground == EBuggyGround::Water ? FMath::Min(Speed / 14.f, 1.f) * 0.7f : 0.f;
	Sound->Splash = FMath::Max(Wet, Sound->Splash.load() - Dt * 2.2f);
}

bool ABuggyPawn::MayFade(const UPrimitiveComponent* C) const
{
	return ThinPaint && Tuning().CamWallSeen < 0.99f && C && C->ComponentHasTag("Fades") && C->IsA<UStaticMeshComponent>();
}

TArray<UPrimitiveComponent*> ABuggyPawn::SeenThrough() const
{
	TArray<UPrimitiveComponent*> L;
	for (const FThinWall& W : Thin) if (W.Is.IsValid()) L.Add(W.Is.Get());
	return L;
}

void ABuggyPawn::FadeWalls(float Dt, const FVector& Aim, const FVector& Eye, const FVector& Way)
{
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	// Everything that hides the middle or a side of the car, and whatever the camera itself is touching.
	FadeInTheWay.Reset();
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BuggyCameraWalls), true, this);
	const FVector Side = (Way ^ FVector::UpVector) * 90.f * Size;
	for (const float S : { 0.f, -1.f, 1.f })
	{
		Q.ClearIgnoredComponents();
		FHitResult Hit;
		for (int32 i = 0; i < 6 && GetWorld()->LineTraceSingleByChannel(Hit, Eye, Aim + Side * S, ECC_Camera, Q); ++i)
		{
			if (MayFade(Hit.GetComponent())) FadeInTheWay.Add(Cast<UStaticMeshComponent>(Hit.GetComponent()));
			Q.AddIgnoredComponent(Hit.GetComponent());
		}
	}
	Q.ClearIgnoredComponents();
	static TArray<FOverlapResult> Touching;
	Touching.Reset();
	GetWorld()->OverlapMultiByChannel(Touching, Eye, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(45.f), Q);
	for (const FOverlapResult& O : Touching) if (MayFade(O.GetComponent())) FadeInTheWay.Add(Cast<UStaticMeshComponent>(O.GetComponent()));
	Touching.Reset();
	if (ThinPaint && Tuning().CamWallSeen < 0.99f) UInTheWay::Signs(GetWorld(), Eye, Aim, 90.f * Size, FadeInTheWay);

	for (UStaticMeshComponent* C : FadeInTheWay)
	{
		FThinWall* W = Thin.FindByPredicate([C](const FThinWall& T) { return T.Is == C; });
		if (!W)
		{
			for (int32 i = 0; i < C->GetNumMaterials(); ++i)
			{
				UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(ThinPaint, C);
				M->CopyMaterialUniformParameters(C->GetMaterial(i));
				M->SetScalarParameterValue("Seen", 1.f);
				C->SetMaterial(i, M);
			}
			W = &Thin.AddDefaulted_GetRef(); W->Is = C;
		}
		W->Hold = 0.3f; // a wall that comes and goes at the edge of the view shouldn't flicker
	}
	for (int32 i = Thin.Num() - 1; i >= 0; --i)
	{
		FThinWall& W = Thin[i];
		UStaticMeshComponent* C = W.Is.Get();
		if (!C) { Thin.RemoveAtSwap(i); continue; }
		W.Hold -= Dt;
		const float To = W.Hold > 0.f ? Tuning().CamWallSeen : 1.f;
		W.Seen = bCutCamera ? To : FMath::FInterpTo(W.Seen, To, Dt, To < W.Seen ? 11.f : 5.f);
		if (To >= 1.f && W.Seen > 0.98f) { C->EmptyOverrideMaterials(); Thin.RemoveAtSwap(i); continue; }
		for (int32 m = 0; m < C->GetNumMaterials(); ++m) if (auto* M = Cast<UMaterialInstanceDynamic>(C->GetMaterial(m))) M->SetScalarParameterValue("Seen", W.Seen);
	}
}

void ABuggyPawn::MoveCamera(float Dt)
{
	const UBuggyTuning& T = Tuning();
	const FVector Car = GetActorLocation();
	const FVector Vel = State.Velocity;
	const float Speed = Vel.Size2D() * 0.01f;
	const bool bAir = State.GroundedWheels == 0 && State.AirTime > 0.12f;

	// Follow where the car is going more than where it points, so drifts show its side and tricks don't spin the view.
	const FVector Nose = GetActorForwardVector().GetSafeNormal2D();
	const FVector Going = Vel.GetSafeNormal2D();
	CamBack = State.ForwardSpeed < -150.f && !bAir ? CamBack + Dt : 0.f;
	FVector Want = CamDir;
	if (bAir) { if (Speed > 3.f && (Going | CamDir) > -0.3f) Want = Going; } // bounced off something: don't whip round
	else if (CamBack > 1.1f) Want = Nose * -1.f;
	else if (Speed > 4.f && (Going | Nose) > 0.f) Want = (Going * 0.62f + Nose * 0.38f).GetSafeNormal2D();
	else if (CamBack <= 0.f) Want = Nose;
	const float TurnRate = T.CamTurn * (bAir ? 0.55f : FMath::Clamp(Speed / 9.f, 0.35f, 1.f));
	const float Yaw = FMath::FindDeltaAngleDegrees(CamDir.Rotation().Yaw, Want.Rotation().Yaw);
	CamDir = CamDir.RotateAngleAxis(FMath::Clamp(Yaw * (1.f - FMath::Exp(-TurnRate * Dt)), -230.f * Dt, 230.f * Dt), FVector::UpVector);

	if (bCutCamera) { CamFocus = Car; CamPull = 1.f; CamAir = CamSlope = 0.f; }
	// Sideways and forward the view sticks to the car; up and down it lags, which is what makes jumps feel high.
	CamFocus.X = Car.X; CamFocus.Y = Car.Y;
	const float ZGap = Car.Z - CamFocus.Z;
	CamFocus.Z += ZGap * (1.f - FMath::Exp(-(bAir ? 5.5f : 9.f) * Dt));
	CamFocus.Z = FMath::Clamp(CamFocus.Z, Car.Z - 190.f, Car.Z + 190.f);

	const float Slope = bAir ? FMath::Clamp(Vel.Z / 1400.f, -1.f, 1.f) * 10.f : FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(FVector::VectorPlaneProject(CamDir, State.GroundNormal).GetSafeNormal().Z, -1.f, 1.f))) * 0.55f;
	CamSlope = FMath::FInterpTo(CamSlope, FGameSettings::Live.bLevel ? 0.f : Slope, Dt, 2.6f);
	CamAir = FMath::FInterpTo(CamAir, bAir ? 1.f : 0.f, Dt, bAir ? 2.2f : 3.5f);
	CamKick = FMath::Max(CamKick - Dt * 2.6f, 0.f);
	CamClock += double(Dt);
	AdvanceKick(Dt);
	FRaceFeel::Update(*this, RaceNow, Dt);
	const float KickNow = BoostKick * KickShown * FMath::Min(FGameSettings::Live.Shake, 1.f);

	const float Fast = FMath::Clamp(Speed / T.TopSpeed, 0.f, 1.f);
	// The bike is small on the picture from where a car is watched, so for it alone everything comes closer by the same share. The player's own distance and height are multiplied, not replaced.
	const float BikeNear = Model().bBike ? BikeCamera : 1.f;
	const float Dist = (T.CamDistance * FDriveCamera::TestFar * FPhoneLook::Camera + 0.7f * Fast + 1.5f * CamAir + (State.bBoosting ? 0.5f : 0.f) + 2.4f * KickNow + FMapTrick::BackFor()) * 100.f * FMath::Lerp(1.f, Size, 0.7f) * BikeNear * RaceNow.Near;
	const float High = T.CamHeight * FDriveCamera::TestHigh * FPhoneLook::Camera * 100.f * FMath::Lerp(1.f, Size, 0.7f) * BikeNear * RaceNow.Low;
	const FVector Aim = CamFocus + FVector(0, 0, 70.f);
	// Where the camera looks when it's turned around the car by so many degrees, and where it sits then. 0 is right behind the car.
	const auto WayFor = [&](float Turn) { return Turn == 0.f ? CamDir : CamDir.RotateAngleAxis(Turn, FVector::UpVector); };
	const auto EyeFor = [&](float Turn)
	{
		const float Tilt = FMath::DegreesToRadians(Turn == 0.f ? CamSlope : CamSlope * FMath::Cos(FMath::DegreesToRadians(Turn)));
		const FVector BackDir = -(WayFor(Turn) * FMath::Cos(Tilt) + FVector::UpVector * FMath::Sin(Tilt));
		FVector To = CamFocus + BackDir * (Dist * View.Away()) + FVector(0, 0, High * View.High());
		if (const float Lifted = View.Lifted(); Lifted != 0.f)
		{
			// Over the car or down to the ground, always as far away as before.
			const FVector Off = To - Aim;
			const double Far = Off.Size(), Steep = FMath::Clamp(FMath::Asin(FMath::Clamp(Off.Z / FMath::Max(Far, 1.), -1., 1.)) + FMath::DegreesToRadians(double(Lifted)), 0.05, 1.3);
			To = Aim + Off.GetSafeNormal2D() * (Far * FMath::Cos(Steep)) + FVector(0, 0, Far * FMath::Sin(Steep));
		}
		return To + View.Ahead();
	};

	// Never let a hill or a rock come between the camera and the car. A house only pushes the camera part of the way in, and slowly:
	// it turns see-through for as long as it's in the way.
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BuggyCamera), true, this);
	Q.AddIgnoredActors(RacersNearby);
	FHitResult Hit;
	// The first thing between the car and the camera, except for a sign at the tank. Hit.Time counts along the whole way.
	const auto FirstWall = [&](const FVector& From, const FVector& To, float Ball, const FCollisionQueryParams& Past)
	{
		float Done = 0.f;
		for (int32 i = 0; i < 3 && GetWorld()->SweepSingleByChannel(Hit, FMath::Lerp(From, To, Done), To, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(Ball), Past); ++i)
		{
			Hit.Time = Done + (1.f - Done) * Hit.Time;
			const float Beyond = ATankGuards::PastSign(Hit, From, To);
			if (Beyond < 0.f) return true;
			if (Beyond >= 1.f) return false;
			Done = FMath::Max(Done, Beyond);
		}
		return false;
	};
	FDriveCamera::FUsual Usual;
	Usual.Way = CamDir; Usual.Distance = Dist; Usual.Height = High; Usual.Fov = Camera->FieldOfView;
	View.Move(*this, Usual, bCutCamera, Dt, [&](float Turn)
	{
		FCollisionQueryParams Past = Q;
		const FVector To = EyeFor(Turn);
		for (int32 i = 0; i < 6 && FirstWall(Aim, To, 35.f, Past); ++i)
		{
			if (!MayFade(Hit.GetComponent())) return Hit.Time;
			Past.AddIgnoredComponent(Hit.GetComponent());
		}
		return 1.f;
	});
	View.MakeWay(*this, Aim, bCutCamera, [&] { return EyeFor(View.Turned() + View.BossAside()); });
	if (View.IsBehind())
	{
		// Straight back, over the car's tail: whoever hangs on its bumper is in the picture, and the car with everything on its roof is behind the lens.
		// While it drives backwards, "behind" is where its tail doesn't go.
		const FVector Goes = CamBack > 1.1f ? Nose : CamDir;
		if (View.IsCut() || bCutCamera) CamBehind = Goes;
		else CamBehind = CamBehind.RotateAngleAxis(FMath::Clamp(float(FMath::FindDeltaAngleDegrees(CamBehind.Rotation().Yaw, Goes.Rotation().Yaw)) * (1.f - FMath::Exp(-2.f * T.CamTurn * Dt)), -230.f * Dt, 230.f * Dt), FVector::UpVector);
		const FVector Back = -CamBehind;
		const float Tilt = FMath::DegreesToRadians(CamSlope);
		// Up first and then back, each only as far as there's room. A house on the way turns see-through instead.
		const auto Reach = [&](const FVector& From, const FVector& To)
		{
			FCollisionQueryParams Past = Q;
			for (int32 i = 0; i < 6 && FirstWall(From, To, 30.f, Past); ++i)
			{
				if (!MayFade(Hit.GetComponent())) return FMath::Lerp(From, To, double(Hit.Time));
				Past.AddIgnoredComponent(Hit.GetComponent());
			}
			return To;
		};
		const FVector Top = Reach(Aim, CamFocus + FVector(0, 0, FDriveCamera::BehindHigh * 100.f * FMath::Lerp(1.f, Size, 0.7f)));
		const FVector Eye = Reach(Top, Top + Back * (Shape->Hull.X * Size + FDriveCamera::BehindBack * 100.f));
		if (View.IsCut()) bCutCamera = true;
		FadeWalls(Dt, Aim, Eye, Back);
		PlaceCamera(Dt, Eye, Back, Eye + (Back * FMath::Cos(Tilt) - FVector::UpVector * (FMath::Sin(Tilt) + FMath::Tan(FMath::DegreesToRadians(FDriveCamera::BehindDown)))) * 1000.f);
		return;
	}
	const FVector ViewDir = WayFor(View.Turned() + View.BossAside());
	FVector Eye = EyeFor(View.Turned() + View.BossAside());
	const float Nearest = FMath::Clamp(T.CamNearest, 0.2f, 1.f);
	const auto Room = [&](const FVector& Shift, float Ball, float Least, float& House)
	{
		FCollisionQueryParams Past = Q;
		for (int32 i = 0; i < 6 && FirstWall(Aim + Shift, Eye + Shift, Ball, Past); ++i)
		{
			if (Shift.IsZero()) CamBlock = NameOf(Hit);
			if (!MayFade(Hit.GetComponent())) return FMath::Max(Hit.Time, Least);
			if (!UInTheWay::IsLight(Hit.GetComponent())) House = FMath::Min(House, FMath::Max(Hit.Time, Nearest)); // a plane's tail is looked through and pushes nothing
			Past.AddIgnoredComponent(Hit.GetComponent());
		}
		return 1.f;
	};
	float House = 1.f;
	const float Closest = FMath::Max(0.2f, 0.2f + 0.0035f * (Shape->Hull.X - 158.f)); // a long truck needs more, or the camera ends up in its bed
	const float Pull = Room(FVector::ZeroVector, 35.f, Closest, House);
	// Look a quarter of a second ahead too, and start moving in gently before a wall forces it.
	const FVector Next = Vel * 0.25f;
	float Soon = 1.f;
	if (!bCutCamera && !GetWorld()->LineTraceTestByChannel(Aim, Aim + Next, ECC_Camera, Q)) Soon = Room(Next, 60.f, FMath::Max(0.3f, Closest), House);
	Soon = FMath::Min3(Soon, House, View.BossRoom());
	// Back from looking behind everything is where it belongs at once, like after a cut.
	if (View.IsCut()) { CamPull = FMath::Min(Pull, House); bCutCamera = true; }
	// These speeds were made for 8.4 m. From farther away the same share of the way is more metres, so it takes a little longer and moves as calmly as from there.
	const float Calm = FMath::Min(8.4f / FMath::Max(T.CamDistance * FDriveCamera::TestFar, 1.f), 1.f);
	if (!View.IsCut()) CamPull = Pull < CamPull ? FMath::FInterpTo(CamPull, Pull, Dt, 18.f * Calm) : Soon < CamPull ? FMath::FInterpTo(CamPull, Soon, Dt, 6.f * Calm) : FMath::FInterpTo(CamPull, FMath::Min(Pull, Soon), Dt, 2.5f);
	Eye = FMath::Lerp(Aim, Eye, CamPull);
	FadeWalls(Dt, Aim, Eye, ViewDir);
	// Keep a little height above the ground. Look for it from just above the camera only: anything higher is a roof, a beam
	// or a bridge, and the camera belongs under that. The lift is eased, so even a step in the ground can't make it jump.
	float Lift = 0.f;
	Q.AddIgnoredComponents(SeenThrough());
	UInTheWay::LookPast(GetWorld(), Q); // and nobody stands on a line of pennants
	if (GetWorld()->LineTraceSingleByChannel(Hit, Eye + FVector(0, 0, 45), Eye - FVector(0, 0, 90), ECC_Camera, Q) && !Hit.bStartPenetrating && Hit.ImpactNormal.Z > 0.3f) Lift = FMath::Max(Hit.ImpactPoint.Z + 90.f - Eye.Z, 0.f);
	CamLift = bCutCamera ? Lift : FMath::FInterpTo(CamLift, Lift, Dt, Lift > CamLift ? 14.f : 4.f);
	if (CamLift > 1.f)
	{
		const FVector Up(0, 0, CamLift);
		Eye += GetWorld()->SweepSingleByChannel(Hit, Eye, Eye + Up, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(20.f), Q) && !Hit.bStartPenetrating ? Up * Hit.Time : Up;
	}

	FVector Look = Aim + View.Ahead() * CamPull + STouchControls::LooksAhead(*this, bCutCamera, Dt) + ViewDir * (180.f + 160.f * Fast) + FVector(0, 0, (Car.Z - CamFocus.Z) * 0.55f);
	if (const float Risen = View.BossRisen(); Risen > 0.01f)
	{
		// It rose over a boss: it doesn't look down as much more, so the road ahead and the horizon stay. The car only sinks a little in the picture.
		const auto Down = [&Eye](const FVector& To) { const FVector D = To - Eye; return FMath::RadiansToDegrees(FMath::Atan2(-D.Z, D.Size2D())); };
		const double Was = Down(Look), Least = Down(Aim) - FSeeCar::BossLow, Tilted = FMath::Min(Was, FMath::Max(Was - Risen, Least));
		Look.Z = Eye.Z - (Look - Eye).Size2D() * FMath::Tan(FMath::DegreesToRadians(Tilted));
	}
	if (FMath::Abs(LookAside) > .01f) Look = Eye + (Look - Eye).RotateAngleAxis(LookAside, FVector::UpVector);
	if (LookUp > .01f)
	{
		const double Far = (Look - Eye).Size2D();
		Look.Z = Eye.Z + Far * FMath::Tan(FMath::Atan2(Look.Z - Eye.Z, Far) + FMath::DegreesToRadians(double(LookUp)));
	}
	PlaceCamera(Dt, Eye, ViewDir, Look);
}

void ABuggyPawn::Jet(const UObject* Where, const FVector& Pipe, const FVector& Way, float Clock, float Blue, float Long, float Width)
{
	StripFx::Boost(Where, Pipe, Way, Clock, Blue, Long, Width);
}

// Worst case for the jets: all eight cars of a race burn all the time. -SpeedTest=race_saltrush -SpeedCompare=BoostJets
static FDelayedAutoRegisterHelper BoostJetsSwitch(EDelayedRegisterRunPhase::ObjectSystemReady, []
{
	FCoreDelegates::GetOnPostEngineInit().AddLambda([]
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = "BoostJets"; Sw.Category = TEXT("Cars"); Sw.Title = TEXT("Every car's boost jets burn all the time");
		Sw.bOffFirst = true;
		Sw.bPrice = true;
		Sw.Choices = { { TEXT("Off"), 0.f }, { TEXT("On"), 1.f } };
		Sw.Apply = [](float V) { ABuggyPawn::bJetsAlways = V > 0.5f; };
	});
});

void ABuggyPawn::AdvanceKick(float Dt)
{
	// Tapping the button doesn't kick again and again.
	if (State.bBoosting && BoostRest > 1.5f)
	{
		KickLeft = 1.f;
		// And the back wheels throw up the ground.
		if (KickShown > 0.f) for (int32 i = 2; i < 4; ++i) if (State.Wheels[i].bGrounded) Burst(WheelGround(i), State.Wheels[i].Ground, 14, 0.8f);
	}
	BoostRest = State.bBoosting ? 0.f : BoostRest + Dt;
	KickLeft = FMath::Max(KickLeft - Dt * 1.6f, 0.f);
	// In within a sixth of a second, never in one picture: that would be a jump of the camera.
	BoostKick = bCutCamera ? KickLeft : FMath::FInterpConstantTo(BoostKick, KickLeft, Dt, 6.f);
}

// Inspect a coordinate from check_places.py without moving the buggy or changing collision.
namespace SceneryView
{
	static bool bInspect = false;
	static double X = 192, Y = -314, Z = 17, Distance = 10, Bearing = 150, Down = 6;
	static FTunePageMaker Page(TEXT("Inspect scenery"), 24, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Maps;
		P.Switch(TEXT("Look at this spot while F1 is open"), "InspectSpot", [] { return bInspect; }, [](bool b) { bInspect = b; }).Looks();
		const auto Field = [&P](const TCHAR* Label, FName Key, double& Value, double Low, double High, bool bAngle = false)
		{
			P.Number(Label, bAngle ? TEXT("deg") : TEXT("m"), Key, bAngle ? 1. : .5, Low, High, 1,
				[&Value] { return Value; }, [&Value](double V) { Value = V; }).Looks();
		};
		Field(TEXT("East (X)"), "InspectEast", X, -3000, 3000);
		Field(TEXT("North (Y)"), "InspectNorth", Y, -3000, 3000);
		Field(TEXT("Height (Z)"), "InspectUp", Z, -100, 400);
		Field(TEXT("Distance"), "InspectDistance", Distance, 1, 150);
		Field(TEXT("Around the spot"), "InspectBearing", Bearing, -180, 180, true);
		Field(TEXT("Look down"), "InspectDown", Down, -45, 90, true);
	});
}

void ABuggyPawn::PlaceCamera(float Dt, FVector Eye, const FVector& ViewDir, const FVector& Look)
{
	const UBuggyTuning& T = Tuning();
	CamDuck = FMath::FInterpTo(CamDuck, FMath::Max(float(Eye.Z) - CamCeiling, 0.f), Dt, 16.f); CamCeiling = 1e9f;
	Eye.Z -= CamDuck;

	const float Shake = T.CamShake * FGameSettings::Live.Shake * (CamKick * CamKick * 22.f + (State.bBoosting ? 1.6f + 5.f * BoostKick * KickShown : 0.f));
	const float ShakeT = float(FMath::Fmod(CamClock, 10000.0));
	Eye += FVector(0, 0, FMath::PerlinNoise1D(ShakeT * 17.f)) * Shake + (ViewDir ^ FVector::UpVector) * FMath::PerlinNoise1D(ShakeT * 14.f + 31.f) * Shake * 0.7f;
	if (RaceNow.Rumble > 0.f) Eye.Z += FMath::PerlinNoise1D(ShakeT * 23.f) * 5.f * RaceNow.Rumble;
	FRotator Turned = (Look - Eye).Rotation();
	Turned.Roll += FMapTrick::RollFor(ViewDir) + RaceNow.Lean;
	if (SceneryView::bInspect)
	{
		const UGameInstance* Game = GetGameInstance();
		const UTunePanel* Panel = Game ? Game->GetSubsystem<UTunePanel>() : nullptr;
		if (Panel && Panel->IsOpen())
		{
			const FVector Target(SceneryView::X, -SceneryView::Y, SceneryView::Z);
			Turned = FRotator(-SceneryView::Down, 180. - SceneryView::Bearing, 0.);
			Eye = Target * 100. - Turned.Vector() * (100. * SceneryView::Distance);
		}
	}
	Camera->SetWorldLocationAndRotation(Eye, Turned);
	if (RaceNow.bOn) FLensClear::Look(GetWorld(), Eye, State.Velocity); else FLensClear::GiveBack();
	FTreeFade::Update(GetWorld(), Eye, GetActorLocation() + FVector(0., 0., 75. * Size), Dt, !RaceNow.bOn && !SceneryView::bInspect, bCutCamera);

	const float Fov = State.bBoosting ? FMath::Clamp(T.CamFov + (T.CamFovBoost - T.CamFov) * T.CamWiden, 40.f, 150.f) : FMath::Lerp(T.CamFov, FMath::Clamp(T.CamFov + (T.CamFovFast - T.CamFov) * T.CamWiden, 40.f, 150.f), FMath::Pow(FMath::Clamp(float(State.Velocity.Size2D()) * 0.01f / T.BoostTopSpeed, 0.f, 1.f), 1.3f));
	const float Wide = Fov + FGameSettings::Live.Fov + View.Wide() + 15.f * T.CamWiden * BoostKick * KickShown * FMath::Min(FGameSettings::Live.Shake, 1.f) + RaceNow.Wide;
	const float WideNow = RaceNow.bOn ? FMath::Min(Wide, FMath::Max(FRaceFeel::Widest, Wide - RaceNow.Wide)) : Wide;
	Camera->SetFieldOfView(bCutCamera ? WideNow : FMath::FInterpTo(Camera->FieldOfView, WideNow, Dt, State.bBoosting ? (RaceNow.bOn ? 9.f : 5.f) + 4.f * BoostKick * KickShown : RaceNow.bOn ? 5.f : 2.6f));
	FPostProcessSettings& Lens = Camera->PostProcessSettings;
	Lens.bOverride_MotionBlurAmount = Lens.bOverride_MotionBlurMax = Lens.bOverride_MotionBlurTargetFPS = RaceNow.bOn;
	// As long as at 30 pictures a second, however many there are. At 170 a second it would hardly be there otherwise.
	Lens.MotionBlurAmount = bCutCamera ? 0.f : RaceNow.Blur; Lens.MotionBlurMax = 7.f; Lens.MotionBlurTargetFPS = 30;
	if (bCutCamera) FViewCull::NotifyCameraCut(GetWorld(), 1, true);
	bCutCamera = false;
}
