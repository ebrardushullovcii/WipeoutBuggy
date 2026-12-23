#include "BuggyPawn.h"
#include "GameSettings.h"
#include "RoundController.h"
#include "Animation/AnimSequence.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DriveHud.h"
#include "EngineSound.h"
#include "EngineUtils.h"
#include "EnhancedInputComponent.h"
#include "EnhancedInputSubsystems.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "InputAction.h"
#include "InputMappingContext.h"
#include "InputModifiers.h"
#include "MapActors.h"
#include "Materials/MaterialInterface.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "PuffField.h"
#include "Sea.h"

namespace
{
	// The body box sits this far above the ground when the car is at rest, in cm.
	constexpr float HullHeight = 82.f;
	const TCHAR* CarPath = TEXT("/Game/Art/Car/");
	const TCHAR* WheelNames[4] = { TEXT("FR"), TEXT("FL"), TEXT("RR"), TEXT("RL") }; // the art names sides as seen from the front

	FString NameOf(const FHitResult& Hit)
	{
		const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(Hit.GetComponent());
		return C && C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : GetNameSafe(Hit.GetComponent());
	}
	template <class T> T* Load(const FString& Path) { return Cast<T>(FSoftObjectPath(Path).TryLoad()); }
}

ABuggyPawn::ABuggyPawn()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	bAsyncPhysicsTickEnabled = true;
	AutoPossessPlayer = EAutoReceiveInput::Disabled;

	Hull = CreateDefaultSubobject<UBoxComponent>("Hull");
	RootComponent = Hull;
	Hull->SetBoxExtent(FVector(158, 78, 26));
	Hull->SetCollisionProfileName("Vehicle");
	Hull->SetSimulatePhysics(true);
	Hull->BodyInstance.InertiaTensorScale = FVector(1.5f, 1.25f, 1.15f);
	Hull->BodyInstance.bUseCCD = true;
	Hull->SetNotifyRigidBodyCollision(true);

	Roof = CreateDefaultSubobject<UCapsuleComponent>("Roof");
	Roof->SetupAttachment(Hull);
	Roof->SetCapsuleSize(48, 78);
	Roof->SetRelativeLocationAndRotation(FVector(-25, 0, 62), FRotator(0, 0, 90));
	Roof->SetCollisionProfileName("Vehicle");

	const FRotator ArtTurn(0, -90, 0); // the art faces the other way round
	Body = CreateDefaultSubobject<UStaticMeshComponent>("Body");
	Body->SetupAttachment(Hull);
	Body->SetRelativeLocationAndRotation(FVector(0, 0, -HullHeight), ArtTurn);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Board = CreateDefaultSubobject<UStaticMeshComponent>("Board");
	Board->SetupAttachment(Body);
	Board->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Driver = CreateDefaultSubobject<USkeletalMeshComponent>("Driver");
	Driver->SetupAttachment(Body);
	Driver->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Driver->SetAnimationMode(EAnimationMode::AnimationSingleNode);

	for (int32 i = 0; i < 4; ++i)
	{
		Wheels[i] = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Wheel%d"), i));
		Wheels[i]->SetupAttachment(Hull);
		Wheels[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Calipers[i] = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Caliper%d"), i));
		Calipers[i]->SetupAttachment(Hull);
		Calipers[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	}
	// Rest positions from the art: front axle 1.045 m ahead, rear 1.04 m behind, 0.988 m to each side.
	Sim.Mounts[0] = FVector(104.5, -98.8, 49.3 - HullHeight);
	Sim.Mounts[1] = FVector(104.5, 98.8, 49.3 - HullHeight);
	Sim.Mounts[2] = FVector(-104.0, -98.8, 56.9 - HullHeight);
	Sim.Mounts[3] = FVector(-104.0, 98.8, 56.9 - HullHeight);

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
}

void ABuggyPawn::BeginPlay()
{
	Super::BeginPlay();

	UPhysicalMaterial* Slick = NewObject<UPhysicalMaterial>(this);
	Slick->Friction = 0.12f;
	Slick->bOverrideFrictionCombineMode = true;
	Slick->FrictionCombineMode = EFrictionCombineMode::Min;
	Slick->Restitution = 0.15f;
	Hull->SetPhysMaterialOverride(Slick);
	// These need a running world, so they can't be set in the constructor.
	Hull->SetMassOverrideInKg(NAME_None, 900.f);
	Hull->SetLinearDamping(0.f);
	Hull->SetAngularDamping(0.05f);
	Hull->SetCenterOfMass(FVector(0, 0, -16));
	Hull->BodyInstance.SetMaxAngularVelocityInRadians(14.f, false);
	Hull->OnComponentHit.AddDynamic(this, &ABuggyPawn::HitBody);

	const FString Car(CarPath);
	Body->SetStaticMesh(Load<UStaticMesh>(Car + TEXT("Body.Body")));
	Board->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, *(Car + TEXT("Surfboard.Surfboard")), nullptr, LOAD_NoWarn | LOAD_Quiet));
	for (int32 i = 0; i < 4; ++i)
	{
		const FString Name(WheelNames[i]);
		Wheels[i]->SetStaticMesh(Load<UStaticMesh>(FString::Printf(TEXT("%sWheel_%s.Wheel_%s"), CarPath, *Name, *Name)));
		Calipers[i]->SetStaticMesh(Load<UStaticMesh>(FString::Printf(TEXT("%sCaliper_%s.Caliper_%s"), CarPath, *Name, *Name)));
	}
	SetDriver("NanaNitro");
	Puffs->SetStaticMesh(Load<UStaticMesh>(TEXT("/Engine/BasicShapes/Sphere.Sphere")));
	if (UMaterialInterface* PuffLook = Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Puff.M_Puff"))) Puffs->SetMaterial(0, PuffLook);
	Dust->SetStaticMesh(Puffs->GetStaticMesh());
	if (UMaterialInterface* DustLook = Load<UMaterialInterface>(TEXT("/Game/Art/Materials/M_Mist.M_Mist"))) Dust->SetMaterial(0, DustLook);

	for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) Map = *It;
	Sea = ASea::Get(GetWorld());

	FScopeLock Lock(&Guard);
	Sim.World = GetWorld();
	Sim.Self = this;
	Sim.WaterLevel = Map ? Map->WaterLevel : -100000.f;
	Sim.State.Boost = Tuning().StartBoost;
	bReady = true;
	CamDir = GetActorForwardVector().GetSafeNormal2D();
}

void ABuggyPawn::AsyncPhysicsTickActor(float Dt, float SimTime)
{
	Super::AsyncPhysicsTickActor(Dt, SimTime);
	FScopeLock Lock(&Guard);
	if (!bReady) return;
	if (FBodyInstanceAsyncPhysicsTickHandle Handle = Hull->GetBodyInstanceAsyncPhysicsTickHandle())
	{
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
	const auto Main = [&](UInputAction* A, EAct What, bool bNegate = false)
	{
		Map1(A, S.KeyOf(What, false), bNegate);
		FKey Pad = S.KeyOf(What, true);
		// Triggers give more or less gas, not just on or off.
		if (A == GasAction) Pad = Pad == EKeys::Gamepad_RightTrigger ? EKeys::Gamepad_RightTriggerAxis : Pad == EKeys::Gamepad_LeftTrigger ? EKeys::Gamepad_LeftTriggerAxis : Pad;
		if (A != SteerAction) Map1(A, Pad, bNegate);
	};
	const auto Also = [&](UInputAction* A, FKey Key, bool bNegate = false) { if (S.Holder(Key, Key.IsGamepadKey()) == EAct::Count) Map1(A, Key, bNegate); };
	Main(GasAction, EAct::Go); Also(GasAction, EKeys::Up);
	Main(GasAction, EAct::Brake, true); Also(GasAction, EKeys::Down, true);
	Main(SteerAction, EAct::Right); Also(SteerAction, EKeys::Right);
	Main(SteerAction, EAct::Left, true); Also(SteerAction, EKeys::Left, true);
	Map1(SteerAction, EKeys::Gamepad_LeftX);
	Main(BoostAction, EAct::Boost); Also(BoostAction, EKeys::RightShift);
	Main(DriftAction, EAct::Drift); Also(DriftAction, EKeys::Gamepad_FaceButton_Left); Also(DriftAction, EKeys::Gamepad_RightShoulder);
	Main(ResetAction, EAct::Reset);
	if (!Cast<ARoundController>(GetController())) Also(ResetAction, EKeys::Gamepad_FaceButton_Top);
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
	E->BindActionValueLambda(ResetAction, ETriggerEvent::Started, [this](const FInputActionValue&) { Recover(); });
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
	FBuggyInput Now = bAutoDrive ? AutoInput : Wanted;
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
	if (bWrecked || bHeld) { Now = FBuggyInput(); Now.bDrift = true; }
	if (FMath::Abs(Now.Throttle) > 0.1f) bHasDriven = true;
	if (const APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (PC->WasInputKeyJustPressed(EKeys::AnyKey)) bGamepad = false;
		for (const FKey& K : { EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_RightTrigger, EKeys::Gamepad_LeftTrigger })
			if (PC->IsInputKeyDown(K)) bGamepad = true;
	}
	FScopeLock Lock(&Guard);
	SharedInput = Now;
}

// ---------------------------------------------------------------- frame

void ABuggyPawn::Tick(float Dt)
{
	Super::Tick(Dt);
	ReadInput(Dt);
	TArray<FBuggyLanding> Landed;
	{
		FScopeLock Lock(&Guard);
		State = Sim.State;
		for (FBuggyLanding L; Sim.TakeLanding(L);) Landed.Add(L);
	}
	for (const FBuggyLanding& L : Landed) HandleLanding(L);
	if (bHeld)
	{
		const FVector To = (HoldSpot - GetActorLocation()) * FVector(1, 1, 0);
		FVector V = To.GetClampedToMaxSize(420.f) * 2.2f;
		V.Z = Hull->GetPhysicsLinearVelocity().Z;
		Hull->SetPhysicsLinearVelocity(V);
	}
	WatchForTrouble(Dt);
	MoveParts(Dt);
	MakeEffects(Dt);
	MoveCamera(Dt);
	MakeNoise(Dt);
}

FVector ABuggyPawn::CameraSpot() const { return Camera->GetComponentLocation(); }
FTransform ABuggyPawn::CameraPlace() const { return FTransform(Camera->GetComponentQuat(), Camera->GetComponentLocation()); }
float ABuggyPawn::CameraFov() const { return Camera->FieldOfView; }

void ABuggyPawn::SetAir(float Gravity, bool bFly)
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
	Sim.FlyZ = Floor + 780.f;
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

FString ABuggyPawn::DriverFolder(FName Name) { return Name == "NanaNitro" ? FString(TEXT("/Game/Art/Driver/")) : FString::Printf(TEXT("/Game/Art/Drivers/%s/"), *Name.ToString()); }

void ABuggyPawn::SetDriver(FName Name)
{
	if (Name == DriverNow) return;
	const FString Folder = DriverFolder(Name), Drive = Name == "NanaNitro" ? TEXT("Nitro_Drive") : TEXT("Drive");
	USkeletalMesh* Who = Load<USkeletalMesh>(*(Folder + TEXT("Driver.Driver")));
	if (!Who) return; // not imported yet: whoever sits there stays
	DriverNow = Name;
	Driver->SetSkeletalMeshAsset(Who);
	if (UAnimSequence* A = Load<UAnimSequence>(*(Folder + Drive + TEXT(".") + Drive))) Driver->PlayAnimation(A, true);
}

const UBuggyTuning& ABuggyPawn::Tuning() const { return Own ? *Own : UBuggyTuning::Get(); }

void ABuggyPawn::SetTuning(TFunctionRef<void(UBuggyTuning&)> Change)
{
	UBuggyTuning* T = DuplicateObject(&UBuggyTuning::Get(), this);
	Change(*T);
	FScopeLock Lock(&Guard);
	Own = T;
}

void ABuggyPawn::SetWrecked(bool bOn)
{
	bWrecked = bOn;
	if (!bOn) return;
	Hull->AddImpulse(FVector(0, 0, 620.f), NAME_None, true);
	CamKick = 1.f;
	Sound->Thump = 1.f;
	for (int32 i = 0; i < 4; ++i) Burst(GetActorLocation(), EBuggyGround::Mud, 14, 1.f);
}

void ABuggyPawn::BackToStart()
{
	bHeld = false; bHasDriven = false;
	Safe.Reset();
	const FTransform At = Map ? Map->Start : GetActorTransform();
	PlaceAt(At.GetLocation(), At.GetRotation().GetForwardVector());
	AddBoost(-1.f);
	AddBoost(Tuning().StartBoost);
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
	{ FScopeLock Lock(&Guard); Earned *= Sim.BoostGain; }
	if (Earned > 0.f) AddBoost(Earned);

	if (L.Impact > 1.5f)
	{
		const float Power = FMath::Clamp(L.Impact / 14.f, 0.f, 1.f);
		CamKick = FMath::Max(CamKick, Power);
		Sound->Thump = 0.25f + Power * 0.75f;
		for (const FBuggyWheelState& W : State.Wheels) if (W.bGrounded) Burst(W.Contact, W.Ground, 5 + Power * 14, Power);
	}

	if (const APlayerController* PC = Cast<APlayerController>(GetController()))
	{
		if (ADriveHud* H = PC->GetHUD<ADriveHud>(); H && L.bClean && (Tricks || L.AirTime > 1.4f))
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

void ABuggyPawn::PlaceAt(const FVector& Where, const FVector& Heading, float Speed, bool bCut)
{
	const FVector Flat = Heading.GetSafeNormal2D();
	FHitResult Hit;
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BuggyPlace), true, this);
	FVector Ground = Where, Up = FVector::UpVector;
	if (GetWorld()->LineTraceSingleByChannel(Hit, Where + FVector(0, 0, 250), Where - FVector(0, 0, 20000), ECC_Vehicle, Q))
	{
		Ground = Hit.ImpactPoint;
		Up = Hit.ImpactNormal;
	}
	const FQuat Turn = FRotationMatrix::MakeFromZX(Up, Flat).ToQuat();
	FScopeLock Lock(&Guard);
	SetActorLocationAndRotation(Ground + Up * (HullHeight + 14.f), Turn, false, nullptr, ETeleportType::ResetPhysics);
	Hull->SetPhysicsLinearVelocity(Turn.GetForwardVector() * Speed * 100.f);
	Hull->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
	Sim.ClearAir();
	if (bCut) { bCutCamera = true; CamDir = Flat; }
	StuckTime = LyingTime = HardTime = 0.f;
}

void ABuggyPawn::Toss(const FVector& Speed)
{
	SetActorLocation(GetActorLocation() + FVector(0, 0, 40), false, nullptr, ETeleportType::TeleportPhysics);
	Hull->SetPhysicsLinearVelocity(Speed);
}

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
	for (int32 i = 0; i < 3; ++i) Burst(From + FVector(0, 0, 40.f * i), EBuggyGround::Water, 22, 1.f);
}

void ABuggyPawn::HitBody(UPrimitiveComponent*, AActor*, UPrimitiveComponent*, FVector, const FHitResult& Hit)
{
	const FVector Away = ((GetActorLocation() - Hit.ImpactPoint) | Hit.ImpactNormal) >= 0 ? FVector(Hit.ImpactNormal) : -FVector(Hit.ImpactNormal);
	Touched = NameOf(Hit);
	FScopeLock Lock(&Guard);
	Sim.Scrape(Away);
}

void ABuggyPawn::Recover(const TCHAR* Why)
{
	++Recoveries;
	const FVector Here = GetActorLocation() / 100.;
	Troubles.Add(FString::Printf(TEXT("%s at %.0f, %.0f (height %.1f, touched %s)"), Why, Here.X, -Here.Y, Here.Z, *Touched));
	const float Now = GetWorld()->GetTimeSeconds();
	// Skip the newest spot: it may be the very edge the car just drove off.
	while (Safe.Num() > 1 && Now - Safe.Last().Time < 1.f) Safe.Pop();
	const bool bAgain = Now - LastRecovery < 5.f;
	LastRecovery = Now;
	if (Safe.Num() && !bAgain)
	{
		const FSafeSpot Spot = Safe.Pop();
		PlaceAt(Spot.Where, Spot.Heading, 5.f);
	}
	else if (Map)
	{
		// Nothing good nearby, or that spot didn't help: use the closest marked one.
		const FTransform* Best = &Map->Start;
		double Near = Map->Recovery.IsEmpty() ? 0 : TNumericLimits<double>::Max();
		for (const FTransform& T : Map->Recovery)
			if (const double D = FVector::DistSquared(T.GetLocation(), GetActorLocation()); D < Near) { Near = D; Best = &T; }
		Safe.Reset();
		PlaceAt(Best->GetLocation(), Best->GetRotation().GetForwardVector());
	}
}

void ABuggyPawn::WatchForTrouble(float Dt)
{
	const FVector At = GetActorLocation();
	const float Speed = State.Velocity.Size();
	const FVector Up = GetActorUpVector();

	SafeTimer -= Dt;
	if (SafeTimer <= 0.f && State.GroundedWheels == 4 && State.GroundNormal.Z > 0.88f && Up.Z > 0.85f && Speed > 300.f && State.WaterDepth < 5.f && !State.bDrifting)
	{
		SafeTimer = 0.45f;
		Safe.Add({ At, GetActorForwardVector(), (float)GetWorld()->GetTimeSeconds() });
		if (Safe.Num() > 12) Safe.RemoveAt(0);
	}

	if (Map)
	{
		const bool bOut = At.X < Map->PlayMin.X || At.Y < Map->PlayMin.Y || At.X > Map->PlayMax.X || At.Y > Map->PlayMax.Y || At.Z < Map->PlayMin.Z;
		if (bOut || State.WaterDepth > Map->MaxWaterDepth) { Recover(bOut ? TEXT("left the map") : TEXT("deep water")); return; }
	}

	// On its roof or side: hop, and the car rights itself in the air.
	const bool bLying = State.GroundedWheels < 2 && Speed < 350.f;
	LyingTime = bLying ? LyingTime + Dt : 0.f;
	if (LyingTime > 0.55f)
	{
		LyingTime = -0.6f;
		Hull->AddImpulse(FVector(0, 0, 520.f), NAME_None, true);
		{ FScopeLock Lock(&Guard); Sim.ClearAir(); }
	}
	HardTime = (Up.Z < 0.4f || State.GroundedWheels == 0) && Speed < 500.f ? HardTime + Dt : 0.f;

	const FBuggyInput& In = bAutoDrive ? AutoInput : Wanted;
	StuckTime = FMath::Abs(In.Throttle) > 0.5f && Speed < 90.f && (!In.bDrift || FMath::Abs(In.Steer) > 0.25f) ? StuckTime + Dt : 0.f; // holding the brake is not being stuck
	HopRest -= Dt;
	if (StuckTime > 0.9f && Hops < 2)
	{
		// Going nowhere: a small hop the way the player wants to go, before anyone thinks of pressing R. The second one tries the side.
		StuckTime = 0.f;
		++Hops; ++TotalHops; HopRest = 4.f;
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

void ABuggyPawn::MoveParts(float Dt)
{
	const UBuggyTuning& T = Tuning();
	const FQuat Art(FRotator(0, -90, 0));
	Size = FMath::FInterpTo(Size, WantSize, Dt, 5.f);
	if (FMath::Abs(Size - Body->GetRelativeScale3D().X) > 0.0005f) Body->SetRelativeScale3D(FVector(Size));
	// Crowd surfing: the car goes up, and the board flies over the hood and slides in under the wheels.
	Surfed = FMath::FInterpConstantTo(Surfed, bSurfing ? 1.f : 0.f, Dt, 3.2f);
	Swing = Surfed > 0.f ? Swing + Dt : 0.f;
	const float Eased = Surfed * Surfed * (3.f - 2.f * Surfed), Lift = 128.f * Eased + 7.f * Eased * FMath::Sin(Swing * 5.3f);
	Body->SetRelativeLocationAndRotation(FVector(0, 0, -HullHeight + Lift), FRotator(1.6f * Eased * FMath::Sin(Swing * 3.1f), 0, 2.6f * Eased * FMath::Sin(Swing * 4.1f)).Quaternion() * Art);
	{
		// On the roof the piece sits where the art has it. Its middle is there, in cm.
		static const FVector Roof(0, -47.5, 211.5), Under(0, 0, -9);
		const float Grow = FMath::Lerp(1.f, 1.7f, Eased);
		const FQuat Flip(FVector::ForwardVector, Eased * 2.f * PI);
		const FVector Middle = FMath::Lerp(Roof, Under, Eased) + FVector(0, -330.f, 60.f) * FMath::Sin(Eased * PI);
		Board->SetRelativeTransform(FTransform(Flip, Middle - Flip.RotateVector(Roof * Grow), FVector(Grow)));
	}
	for (int32 i = 0; i < 4; ++i)
	{
		const FBuggyWheelState& W = State.Wheels[i];
		WheelTurn[i] = FMath::Fmod(WheelTurn[i] + W.SpinSpeed * Dt, 2.f * PI);
		const FQuat Steer(FVector::UpVector, i < 2 ? FMath::DegreesToRadians(State.SteerAngle) : 0.f);
		const FVector At = Sim.Mounts[i] + FVector(0, 0, FMath::Clamp(W.Lift, 0.f, (T.TravelDown + T.TravelUp) * 100.f + 4.f) - T.TravelDown * 100.f);
		// Everything grows from the ground up.
		const FVector Big(At.X * Size, At.Y * Size, (At.Z + HullHeight) * Size - HullHeight + Lift);
		Wheels[i]->SetRelativeTransform(FTransform(Steer * FQuat(FVector::RightVector, WheelTurn[i]) * Art, Big, FVector(Size)));
		Calipers[i]->SetRelativeTransform(FTransform(Steer * Art, Big, FVector(Size)));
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
		P.Color = GroundColor(Ground) * FMath::FRandRange(0.85f, 1.15f);
		P.Glow = bWet ? 0.25f : 0.05f;
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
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
		const FBuggyWheelState& W = State.Wheels[2 + (FMath::RandBool() ? 1 : 0)];
		if (!W.bGrounded) continue;
		const bool bWet = W.Ground == EBuggyGround::Water;
		const bool bClod = W.Ground == EBuggyGround::Mud || (W.Ground == EBuggyGround::Grass && FMath::FRand() < 0.75f);
		FPuff P;
		P.Pos = W.Contact + FMath::VRand() * 14.f + FVector(0, 0, 8);
		P.Vel = Back * FMath::FRandRange(60.f, 260.f) + State.Velocity * 0.22f + FMath::VRand() * 90.f + FVector(0, 0, bWet ? FMath::FRandRange(180.f, 480.f) : bClod ? 260.f : 90.f);
		P.Size = bWet ? FMath::FRandRange(5.f, 18.f) : bClod ? FMath::FRandRange(4.f, 10.f) : FMath::FRandRange(34.f, 66.f);
		P.Grow = bWet || bClod ? 0.8f : 3.6f;
		P.Solid = bWet || bClod ? 1.f : 0.5f;
		P.Life = FMath::FRandRange(0.35f, 0.85f);
		P.Gravity = bWet || bClod ? 980.f : -50.f;
		P.Drag = bWet || bClod ? 0.4f : 2.4f;
		P.Color = GroundColor(W.Ground) * FMath::FRandRange(0.85f, 1.2f);
		P.Glow = bWet ? 0.25f : 0.05f;
		P.Rot = FRotator(FMath::FRandRange(0.f, 360.f), FMath::FRandRange(0.f, 360.f), 0);
		(P.Solid < 1.f ? Dust : Puffs)->Add(P);
	}

	// Flames from the two exhausts
	FlameDebt = State.bBoosting ? FlameDebt + Dt * 110.f : 0.f;
	for (; FlameDebt >= 1.f; FlameDebt -= 1.f)
	{
		const float Side = FMath::RandBool() ? 58.f : -58.f;
		FPuff P;
		P.Pos = GetActorTransform().TransformPosition(FVector(-182, Side, -14)) + FMath::VRand() * 5.f;
		P.Vel = State.Velocity * 0.9f + Back * FMath::FRandRange(500.f, 950.f) + FMath::VRand() * 60.f;
		P.Size = FMath::FRandRange(16.f, 34.f);
		P.Grow = 0.35f;
		P.Life = FMath::FRandRange(0.10f, 0.24f);
		P.Drag = 1.f;
		P.Color = FMath::RandBool() ? FLinearColor(1.f, 0.30f, 0.03f) : FLinearColor(0.15f, 0.8f, 1.f);
		P.Glow = 5.f;
		(P.Solid < 1.f ? Dust : Puffs)->Add(P);
	}

	SmokeDebt = bWrecked ? SmokeDebt + Dt * 26.f : 0.f;
	for (; SmokeDebt >= 1.f; SmokeDebt -= 1.f)
	{
		FPuff P;
		P.Pos = GetActorTransform().TransformPosition(FVector(-120, FMath::FRandRange(-50.f, 50.f), 20));
		P.Vel = FVector(FMath::FRandRange(-60.f, 60.f), FMath::FRandRange(-60.f, 60.f), FMath::FRandRange(180.f, 340.f));
		P.Size = FMath::FRandRange(26.f, 48.f); P.Grow = 2.6f; P.Life = FMath::FRandRange(0.8f, 1.7f); P.Gravity = -60.f; P.Drag = 0.8f; P.Solid = 0.75f;
		P.Color = FLinearColor(0.05f, 0.055f, 0.07f) * FMath::FRandRange(0.8f, 1.6f);
		(P.Solid < 1.f ? Dust : Puffs)->Add(P);
	}

	// Wheels in the water push up waves and spray
	if (Sea) for (int32 i = 0; i < 4; ++i)
	{
		const FBuggyWheelState& W = State.Wheels[i];
		if (!W.bGrounded || W.Ground != EBuggyGround::Water) continue;
		const FVector At(W.Contact.X, W.Contact.Y, Sea->GetActorLocation().Z);
		Sea->Disturb(At, State.Velocity, 48.f, 1.f);
		Sea->Spray(At, State.Velocity, i < 2 ? 0.8f : State.bDrifting || State.bBoosting ? 2.2f : 1.4f, Dt);
	}

	const bool bWet = State.Ground == EBuggyGround::Water;
	if (Sea && bWet && !bWasWet && Speed > 5.f)
	{
		Sea->Splash(GetActorLocation() - FVector(0, 0, 60), State.Velocity, FMath::Clamp(Speed / 17.f, 0.5f, 1.35f), 70);
		Sound->Splash = 1.f;
	}
	else if (bWet && !bWasWet && Speed > 5.f)
	{
		for (const FBuggyWheelState& W : State.Wheels) if (W.bGrounded) Burst(W.Contact, EBuggyGround::Water, 9, 0.7f);
		Sound->Splash = 1.f;
	}
	bWasWet = bWet;
	Puffs->Advance(Dt);
	Dust->Advance(Dt);
}

void ABuggyPawn::MakeNoise(float Dt)
{
	const UBuggyTuning& T = Tuning();
	const FBuggyInput& In = bAutoDrive ? AutoInput : Wanted;
	const float Speed = State.Velocity.Size() * 0.01f;
	// Three fake gears, so the note climbs and drops as you speed up.
	const float Gear = FMath::Fmod(FMath::Min(Speed, T.TopSpeed * 0.999f) / T.TopSpeed * 3.f, 1.f);
	const bool bAir = State.GroundedWheels == 0;
	const float Revs = bAir ? 0.55f + 0.45f * FMath::Abs(In.Throttle) : 0.18f + 0.5f * Gear + 0.32f * Speed / T.TopSpeed;
	Sound->Rpm = FMath::FInterpTo(Sound->Rpm.load(), FMath::Clamp(Revs, 0.f, 1.35f), Dt, 7.f);
	Sound->Load = FMath::Abs(In.Throttle) * (bAir ? 0.4f : 1.f);
	Sound->Boost = State.bBoosting ? 1.f : 0.f;
	Sound->Skid = State.GroundedWheels && State.Ground != EBuggyGround::Water ? FMath::Clamp((FMath::Abs(State.SlipAngle) - 8.f) / 26.f, 0.f, 1.f) * FMath::Min(Speed / 10.f, 1.f) : 0.f;
	Sound->Wind = FMath::Square(FMath::Clamp(Speed / 30.f, 0.f, 1.f)) + (bAir ? 0.12f : 0.f);
	const float Wet = State.Ground == EBuggyGround::Water ? FMath::Min(Speed / 14.f, 1.f) * 0.7f : 0.f;
	Sound->Splash = FMath::Max(Wet, Sound->Splash.load() - Dt * 2.2f);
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
	CamClock += Dt;

	const float Fast = FMath::Clamp(Speed / T.TopSpeed, 0.f, 1.f);
	const float Dist = (T.CamDistance + 0.7f * Fast + 1.5f * CamAir + (State.bBoosting ? 0.5f : 0.f)) * 100.f * FMath::Lerp(1.f, Size, 0.7f);
	const float Tilt = FMath::DegreesToRadians(CamSlope);
	const FVector Aim = CamFocus + FVector(0, 0, 70.f);
	const FVector BackDir = -(CamDir * FMath::Cos(Tilt) + FVector::UpVector * FMath::Sin(Tilt));
	FVector Eye = CamFocus + BackDir * Dist + FVector(0, 0, T.CamHeight * 100.f * FMath::Lerp(1.f, Size, 0.7f));

	// Never let a hill or a rock come between the camera and the car.
	FCollisionQueryParams Q(SCENE_QUERY_STAT(BuggyCamera), true, this);
	FHitResult Hit;
	float Pull = 1.f;
	if (GetWorld()->SweepSingleByChannel(Hit, Aim, Eye, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(35.f), Q)) { Pull = FMath::Max(Hit.Time, 0.2f); CamBlock = NameOf(Hit); }
	// Look a quarter of a second ahead too, and start moving in gently before a wall forces it.
	const FVector Next = Vel * 0.25f;
	float Soon = 1.f;
	if (!bCutCamera && !GetWorld()->LineTraceTestByChannel(Aim, Aim + Next, ECC_Camera, Q)
		&& GetWorld()->SweepSingleByChannel(Hit, Aim + Next, Eye + Next, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(60.f), Q)) Soon = FMath::Max(Hit.Time, 0.3f);
	CamPull = Pull < CamPull ? FMath::FInterpTo(CamPull, Pull, Dt, 18.f) : Soon < CamPull ? FMath::FInterpTo(CamPull, Soon, Dt, 6.f) : FMath::FInterpTo(CamPull, FMath::Min(Pull, Soon), Dt, 2.5f);
	Eye = FMath::Lerp(Aim, Eye, CamPull);
	// Keep a little height above the ground. Look for it from just above the camera only: anything higher is a roof, a beam
	// or a bridge, and the camera belongs under that. The lift is eased, so even a step in the ground can't make it jump.
	float Lift = 0.f;
	if (GetWorld()->LineTraceSingleByChannel(Hit, Eye + FVector(0, 0, 45), Eye - FVector(0, 0, 90), ECC_Camera, Q) && !Hit.bStartPenetrating && Hit.ImpactNormal.Z > 0.3f) Lift = FMath::Max(Hit.ImpactPoint.Z + 90.f - Eye.Z, 0.f);
	CamLift = bCutCamera ? Lift : FMath::FInterpTo(CamLift, Lift, Dt, Lift > CamLift ? 14.f : 4.f);
	if (CamLift > 1.f)
	{
		const FVector Up(0, 0, CamLift);
		Eye += GetWorld()->SweepSingleByChannel(Hit, Eye, Eye + Up, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(20.f), Q) && !Hit.bStartPenetrating ? Up * Hit.Time : Up;
	}

	const float Shake = T.CamShake * FGameSettings::Live.Shake * (CamKick * CamKick * 22.f + (State.bBoosting ? 1.6f : 0.f));
	Eye += FVector(0, 0, FMath::PerlinNoise1D(CamClock * 17.f)) * Shake + (CamDir ^ FVector::UpVector) * FMath::PerlinNoise1D(CamClock * 14.f + 31.f) * Shake * 0.7f;
	const FVector Look = Aim + CamDir * (180.f + 160.f * Fast) + FVector(0, 0, (Car.Z - CamFocus.Z) * 0.55f);
	Camera->SetWorldLocationAndRotation(Eye, (Look - Eye).Rotation());

	const float Fov = State.bBoosting ? FMath::Clamp(T.CamFov + (T.CamFovBoost - T.CamFov) * T.CamWiden, 40.f, 150.f) : FMath::Lerp(T.CamFov, FMath::Clamp(T.CamFov + (T.CamFovFast - T.CamFov) * T.CamWiden, 40.f, 150.f), FMath::Pow(FMath::Clamp(Speed / T.BoostTopSpeed, 0.f, 1.f), 1.3f));
	const float Wide = Fov + FGameSettings::Live.Fov;
	Camera->SetFieldOfView(bCutCamera ? Wide : FMath::FInterpTo(Camera->FieldOfView, Wide, Dt, State.bBoosting ? 5.f : 2.6f));
	bCutCamera = false;
}
