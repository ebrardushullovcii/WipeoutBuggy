#include "RaceFlight.h"
#include "Fingers.h"
#include "InTheWay.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BuggyPawn.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "InputCoreTypes.h"
#include "PhoneHeat.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceSettings.h"
#include "RaceSound.h"
#include "RaceTrack.h"
#include "ShaderPrep.h"
#include "SignKit.h"
#include "TunePanel.h"
#include "ViewCull.h"

namespace
{
	bool bKeepWinnerInView = true;
	/** When the winner's flight begins, and when the result sign falls in on the right. Seconds after the finish. */
	constexpr float WinnerFrom = 0.9f, SignFrom = 1.2f;
	/** What the result sign takes up on the right, in design pixels. */
	constexpr float SignWide = 930.f;
	constexpr float Fov = 60.f;
}

ARaceFlight::ARaceFlight()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics; // after the cars have moved, before the picture is taken
}

void ARaceFlight::Begin(ARaceDirector* InRace)
{
	if (!InRace || !InRace->GetTrack() || !InRace->GetPlayer() || Of(InRace->GetWorld())) return;
	UWorld* World = InRace->GetWorld();
	ARaceFlight* F = World->SpawnActor<ARaceFlight>();
	F->Race = InRace;
	F->AddTickPrerequisiteActor(InRace->GetPlayer()->Actor());
	F->Eyes = World->SpawnActor<ACameraActor>();
	F->Eyes->GetCameraComponent()->bConstrainAspectRatio = false;
	if (bGrid) F->StartGrid();
}

ARaceFlight* ARaceFlight::Of(const UWorld* World)
{
	if (World) if (TActorIterator<ARaceFlight> It(World); It) return *It;
	return nullptr;
}

APlayerController* ARaceFlight::Player() const
{
	const FRacer* Me = Race ? Race->GetPlayer() : nullptr;
	const APawn* Car = Me ? Cast<APawn>(Me->Actor()) : nullptr;
	return Car ? Cast<APlayerController>(Car->GetController()) : nullptr;
}

void ARaceFlight::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_ARaceFlight_Tick);
	Super::Tick(Dt);
	if (!Race || !Race->GetPlayer() || !Player()) return;
	if (FShaderPrep::HoldsRace()) return; // nobody sees it yet
	Dt = FMath::Min(Dt, 0.05f); // the first frames of a level take long, and nobody should miss half the flight
	Age += Dt;
	const ERacePhase Phase = Race->GetPhase();
	if (Phase != ERacePhase::Done) bCircled = false;
	if ((Flight == EFlight::Grid && Phase != ERacePhase::Count) || (Flight == EFlight::Winner && Phase != ERacePhase::Done)) Stop();
	if (bWinner && !bCircled && Phase == ERacePhase::Done && Race->GetDoneAge() > WinnerFrom && Race->GetFinal().Num())
	{
		bCircled = true;
		StartCircle(EFlight::Winner, Race->GetFinal()[0]);
	}
	if (Flight == EFlight::Grid) FlyGrid(Dt);
	else if (Flight != EFlight::None) FlyAround(Dt);
}

// ---------------------------------------------------------------- over the grid

void ARaceFlight::Again()
{
	if (!Race) return;
	Stop();
	Race->Restart();
	StartGrid();
}

void ARaceFlight::StartGrid()
{
	if (!Race->GetTrack()->Grid.Num() || Race->GetPhase() != ERacePhase::Count) return;
	Flight = EFlight::Grid;
	Age = 0.f;
	// The countdown waits. Everyone already stands still on the grid, so nothing else needs the director now.
	Race->SetActorTickEnabled(false);
}

bool ARaceFlight::Skipped() const
{
	const APlayerController* PC = Player();
	if (Age < 0.3f) return false; // a key from the menu before
	const FGameSettings& Set = FGameSettings::Get();
	for (const FKey& K : { EKeys::SpaceBar, EKeys::Enter, EKeys::W, EKeys::Up, EKeys::LeftShift, EKeys::BackSpace, EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_RightTrigger, EKeys::Gamepad_Special_Left,
		Set.KeyOf(EAct::Accept, false), Set.KeyOf(EAct::Accept, true), Set.KeyOf(EAct::Go, false), Set.KeyOf(EAct::Go, true), Set.KeyOf(EAct::Boost, false), Set.KeyOf(EAct::Boost, true) })
		if (K.IsValid() && PC->WasInputKeyJustPressed(K)) return true;
	return false;
}

void ARaceFlight::FlyGrid(float Dt)
{
	const ABuggyPawn* Car = Cast<ABuggyPawn>(Race->GetPlayer()->Actor());
	const float T = Age / FMath::Max(GridSeconds, 0.5f);
	if (!Car || T >= 1.f || Skipped()) { Stop(); return; }
	// The crowd, the sea and seven motors, which the director would play otherwise.
	if (URaceSound* S = Race->GetSound()) S->FollowRace(Dt);

	// Where the grid begins, ends and has its middle, seen along the road.
	const TArray<FTransform>& Grid = Race->GetTrack()->Grid;
	const FVector Ahead = Grid[0].GetRotation().GetForwardVector().GetSafeNormal2D(), Right = FVector::CrossProduct(FVector::UpVector, Ahead);
	FVector Middle = FVector::ZeroVector;
	for (const FTransform& G : Grid) Middle += G.GetLocation() / Grid.Num();
	float Front = 0.f, Back = 0.f;
	for (const FTransform& G : Grid) { const float X = (G.GetLocation() - Middle) | Ahead; Front = FMath::Max(Front, X); Back = FMath::Min(Back, X); }
	const auto At = [&](float X, float Y, float Z) { return Middle + Ahead * X + Right * Y + FVector(0, 0, Z); };

	// Around the pack in one even turn: from the faces in the first row, past everyone's side, to the camera behind the player's own car.
	const float K = (T + FMath::SmoothStep(0.f, 1.f, T)) * 0.5f, Yaw = FMath::Lerp(165.f, 360.f, K), Up = FMath::Lerp(170.f, 500.f, K), Long = FMath::Max(Front, -Back) + 900.f;
	const FVector Look = At(0.f, 0.f, 110.f);
	FVector Eye = Free(At(-FMath::Cos(FMath::DegreesToRadians(Yaw)) * Long, -FMath::Sin(FMath::DegreesToRadians(Yaw)) * 820.f, Up), Look);
	const float Down = FMath::RadiansToDegrees(FMath::Atan2((float)(Eye.Z - Look.Z), (float)FVector::Dist2D(Eye, Look)));
	const FTransform Home = Car->CameraPlace();
	const float In = FMath::Pow(K, 5.f);
	Eye = FMath::Lerp(Eye, Home.GetLocation(), In);
	Place(Eye, FQuat::Slerp(FRotator(-Down, Ahead.Rotation().Yaw + Yaw, 0).Quaternion(), Home.GetRotation(), In), FMath::Lerp(Fov, Car->CameraFov(), In));
}

// ---------------------------------------------------------------- around somebody

void ARaceFlight::CircleLeader()
{
	if (!Race || !Race->GetPlayer()) return;
	if (Flight == EFlight::Leader) { Stop(); return; }
	if (Flight != EFlight::None || Race->GetPhase() == ERacePhase::Done) return;
	const TArray<int32> Order = Race->GetOrder();
	StartCircle(EFlight::Leader, Order[0]);
}

void ARaceFlight::StartCircle(EFlight Kind, int32 Who)
{
	if (!Race->GetRacers().IsValidIndex(Who)) return;
	const FRacer& X = Race->GetRacers()[Who];
	const ABuggyPawn* Car = Cast<ABuggyPawn>(Race->GetPlayer()->Actor());
	FVector Center, Size;
	X.Actor()->GetActorBounds(true, Center, Size);
	Stop();
	Flight = Kind;
	Star = Who;
	Age = Aside = 0.f;
	Reach = FMath::Max(Distance * 100.f, (float)Size.Size() * 2.2f); // a monster truck needs more room
	// The player's own car is right there, so the camera swings around it from behind. A rival may be far down the road, so that one is a cut.
	bFromCar = X.bPlayer && Car;
	Angle = X.Actor()->GetActorForwardVector().Rotation().Yaw + (bFromCar ? 150.f : 40.f);
	if (!bFromCar)
	{
		FViewCull::NotifyCameraCut(GetWorld(), 2, true);
		if (const APlayerController* PC = Player(); PC && PC->PlayerCameraManager) PC->PlayerCameraManager->SetGameCameraCutThisFrame();
	}
}

void ARaceFlight::MakeRoom(const AActor& Who)
{
	if (!bRoom) return;
	const FVector Ahead = Who.GetActorForwardVector().GetSafeNormal2D(), Side = FVector::CrossProduct(FVector::UpVector, Ahead);
	for (const FRacer& X : Race->GetRacers())
	{
		AActor* Other = X.Actor();
		if (!Other || Other == &Who || Other->IsHidden()) continue;
		const FVector To = Other->GetActorLocation() - Who.GetActorLocation();
		if (FMath::Abs(To | Ahead) > 440. || FMath::Abs(To | Side) > 260. || FMath::Abs(To.Z) > 300.) continue; // about one car's length and width
		Other->SetActorHiddenInGame(true);
		Away.Add(Other);
	}
}

void ARaceFlight::FlyAround(float Dt)
{
	const APlayerController* PC = Player();
	if (!Race->GetRacers().IsValidIndex(Star) || !PC) { Stop(); return; }
	const AActor* Who = Race->GetRacers()[Star].Actor();
	if (Flight == EFlight::Winner) MakeRoom(*Who);
	const FVector Look = Who->GetActorLocation() + FVector(0, 0, 50);
	Angle -= Turn * Dt;
	FVector Eye = Free(Look + FRotator(0, Angle, 0).Vector() * Reach + FVector(0, 0, FMath::Max(Height * 100.f - 50.f, 0.f)), Look);
	FQuat Turned = (Look - Eye).ToOrientationQuat();

	// The result sign covers the right side, so the winner moves to the middle of what's left.
	int32 X = 0, Y = 0;
	PC->GetViewportSize(X, Y);
	const float W = Y > 0 ? 1080.f * X / Y : 1920.f;
	const bool bSign = Flight == EFlight::Winner && Race->GetDoneAge() > SignFrom;
	Aside = FMath::FInterpTo(Aside, bSign ? SignWide * 0.5f / W : 0.f, Dt, bFromCar ? 2.5f : 100.f);
	const FVector Shifted = Eye + Turned.GetRightVector() * (Aside * 2.f * FVector::Dist(Eye, Look) * FMath::Tan(FMath::DegreesToRadians(Fov * 0.5f)));
	// Making room for the result sign can take the camera past the edge of the plane ramp.
	// Check the final line of sight from the winner, even if both legs of the move are clear.
	Eye = Free(Shifted, bKeepWinnerInView && bSign ? Look : Eye);

	float Wide = Fov;
	const ABuggyPawn* Car = Cast<ABuggyPawn>(Race->GetPlayer()->Actor());
	if (bFromCar && Car && Age < 1.4f)
	{
		const float K = FMath::SmoothStep(0.f, 1.4f, Age);
		const FTransform Home = Car->CameraPlace();
		Eye = FMath::Lerp(Home.GetLocation(), Eye, K);
		Turned = FQuat::Slerp(Home.GetRotation(), Turned, K);
		Wide = FMath::Lerp(Car->CameraFov(), Fov, K);
	}
	Place(Eye, Turned, Wide);
}

// ---------------------------------------------------------------- both

FVector ARaceFlight::Free(const FVector& Eye, const FVector& Look) const
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(RaceFlight), true);
	for (const FRacer& X : Race->GetRacers()) Q.AddIgnoredActor(X.Actor());
	UInTheWay::LookPast(GetWorld(), Q);
	FVector To = Eye;
	FHitResult Hit;
	if (GetWorld()->SweepSingleByChannel(Hit, Look, Eye, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(25.f), Q) && !Hit.bStartPenetrating) To = Hit.Location;
	if (GetWorld()->LineTraceSingleByChannel(Hit, To + FVector(0, 0, 300), To - FVector(0, 0, 100), ECC_Camera, Q) && !Hit.bStartPenetrating && Hit.ImpactNormal.Z > 0.3f) To.Z = FMath::Max(To.Z, Hit.ImpactPoint.Z + 70.0);
	To.Z = FMath::Max(To.Z, 90.0); // the sea lies at 0
	return To;
}

void ARaceFlight::Place(const FVector& Eye, const FQuat& Turned, float Wide)
{
	APlayerController* PC = Player();
	if (!PC || !Eyes) return;
	Eyes->SetActorLocationAndRotation(Eye, Turned);
	Eyes->GetCameraComponent()->SetFieldOfView(Wide);
	if (PC->GetViewTarget() != Eyes) PC->SetViewTarget(Eyes);
}

void ARaceFlight::Stop()
{
	if (Flight == EFlight::None) return;
	if (Flight == EFlight::Grid) Race->SetActorTickEnabled(true);
	Flight = EFlight::None;
	for (const TWeakObjectPtr<AActor>& Other : Away) if (Other.IsValid()) Other->SetActorHiddenInGame(false);
	Away.Reset();
	APlayerController* PC = Player();
	if (!PC) return;
	PC->SetViewTarget(PC->GetPawn());
	FViewCull::NotifyCameraCut(GetWorld(), 2, true);
	if (PC->PlayerCameraManager) PC->PlayerCameraManager->SetGameCameraCutThisFrame();
}

bool ARaceFlight::Paint(const Sign::FPainter& P, const UWorld* World, float W, float H)
{
	using namespace Sign;
	const ARaceFlight* F = Of(World);
	if (!F || !F->Race || F->Flight == EFlight::None) return false;
	const FRacer* Me = F->Race->GetPlayer();
	if (F->Flight == EFlight::Grid)
	{
		const float T = F->Age - 0.35f;
		if (T <= 0.f) return true;
		float An = 0.f;
		const float Big = FGameSettings::Live.bCalm ? 1.f : Slam(T / .32f, An);
		const FPainter C = P.Group({ 64, H - 250 }, { 900, 120 }, Big, An, { 0, 1 }).Faded(FMath::Clamp(T * 6.f, 0.f, 1.f));
		C.Text(F->Race->Course().Title, { 0, 0 }, EFont::Sign, 92, Mustard, EAlign::Left, 9, 6);
		const FKeyName Skip = FGameSettings::Get().Hint(EAct::Accept);
		const float X = 70.f + P.Key(Skip, { 70, H - 106 }) + 16.f;
		const bool bTap = Fingers::Used();
		P.Text(bTap ? TEXT("Tap to skip") : TEXT("Straight to the start"), { X, H - (bTap ? 116 : 104) }, EFont::Bold, bTap ? 50 : 32, Cream, EAlign::Left, 4);
		P.Layer = FMath::Max(P.Layer, C.Layer) + 1;
		return true;
	}
	// The result sign only says how the player did. Somebody else's win gets a line under their car.
	if (F->Flight == EFlight::Winner && Me && F->Star != Me->Id && F->Race->GetRacers().IsValidIndex(F->Star))
	{
		const float T = F->Age - 0.5f;
		if (T > 0.f) P.Faded(FMath::Clamp(T * 5.f, 0.f, 1.f)).Text(F->Race->GetRacers()[F->Star].Row.Title + TEXT(" wins!"), { (W - SignWide) * .5f, H - 190 }, EFont::Sign, 72, Mustard, EAlign::Center, 8, 6);
	}
	return F->Flight == EFlight::Leader;
}

// ---------------------------------------------------------------- the F1 menu

static FTunePageMaker RaceExtras(TEXT("Race extras"), 39, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	P.Switch(TEXT("Fly over the grid before the first start"), "RaceGridFlight", [] { return ARaceFlight::bGrid; }, [](bool b) { ARaceFlight::bGrid = b; });
	P.Number(TEXT("How long that takes"), TEXT("s"), "RaceGridSeconds", 0.5, 2, 12, 1, [] { return (double)ARaceFlight::GridSeconds; }, [](double V) { ARaceFlight::GridSeconds = V; }).Starts(4).EveryCar();
	P.Action(TEXT("Fly over the grid now"), [Me] { if (ARaceFlight* F = ARaceFlight::Of(Me->World())) F->Again(); });
	P.Switch(TEXT("Fly around the winner"), "RaceWinnerFlight", [] { return ARaceFlight::bWinner; }, [](bool b) { ARaceFlight::bWinner = b; });
	P.Switch(TEXT("Check the view from the winner after moving the camera for the sign"), "RaceWinnerSight", [] { return bKeepWinnerInView; }, [](bool b) { bKeepWinnerInView = b; }).Starts(1).EveryCar();
	P.Switch(TEXT("Cars that stand in the winner leave the picture"), "RaceWinnerRoom", [] { return ARaceFlight::bRoom; }, [](bool b) { ARaceFlight::bRoom = b; }).Starts(1).EveryCar();
	P.Number(TEXT("How fast it circles"), TEXT("°/s"), "RaceCircleTurn", 2, -60, 60, 0, [] { return (double)ARaceFlight::Turn; }, [](double V) { ARaceFlight::Turn = V; }).Starts(16).EveryCar();
	P.Number(TEXT("How far away"), TEXT("m"), "RaceCircleFar", 0.5, 3, 25, 1, [] { return (double)ARaceFlight::Distance; }, [](double V) { ARaceFlight::Distance = V; }).Starts(6.5).EveryCar();
	P.Number(TEXT("How high"), TEXT("m"), "RaceCircleHigh", 0.2, 0.6, 15, 1, [] { return (double)ARaceFlight::Height; }, [](double V) { ARaceFlight::Height = V; }).Starts(2.2).EveryCar();
	P.Action(TEXT("Circle whoever leads, and back"), [Me] { if (ARaceFlight* F = ARaceFlight::Of(Me->World())) F->CircleLeader(); });
	P.Action(TEXT("Pause and open the settings"), [Me] { if (UWorld* W = Me->World()) FRaceSettings::OpenNow(Cast<ARaceController>(W->GetFirstPlayerController())); });
	if (FPhoneHeat::On()) P.Action(TEXT("Pause and open the picture page"), [Me] { if (UWorld* W = Me->World()) FRaceSettings::OpenNow(Cast<ARaceController>(W->GetFirstPlayerController()), FFingerSettings::PicturePage); });
}, [](UWorld* W) { return ARaceFlight::Of(W) != nullptr; });
