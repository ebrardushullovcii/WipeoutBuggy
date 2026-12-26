#include "LookFilm.h"
#include "FrameCost.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "UnrealClient.h"

bool ULookFilm::ShouldCreateSubsystem(UObject* Outer) const
{
	FString Folder;
	return FParse::Value(FCommandLine::Get(), TEXT("LookFilm="), Folder) && Super::ShouldCreateSubsystem(Outer);
}

void ULookFilm::Fly(float Along)
{
	// From far over the towers down between them, and out again. Fast enough to see things change on the way.
	const float In = FMath::Sin(Along * PI);
	const float Far = FMath::Lerp(17000.f, 4200.f, In), High = FMath::Lerp(5500.f, 1500.f, In);
	const FVector2D Side = FVector2D(1, 0).GetRotated(20.f + Along * 210.f);
	FVector At = Middle + FVector(Side * Far, High);
	// Never into a hill or a tower.
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByChannel(Hit, FVector(At.X, At.Y, Middle.Z + 60000.f), FVector(At.X, At.Y, Middle.Z - 20000.f), ECC_WorldStatic)) At.Z = FMath::Max(At.Z, Hit.ImpactPoint.Z + 500.f);
	double Lift = 0;
	for (TActorIterator<ATowerActor> It(GetWorld()); It; ++It)
	{
		const FVector Foot = It->GetActorLocation();
		const double Near = FMath::SmoothStep(0.0, 1.0, 1.6 - FVector::Dist2D(Foot, At) / 2500.0);
		Lift = FMath::Max(Lift, Near * (Foot.Z + 2600.0 - At.Z));
	}
	At.Z += Lift;
	Cam->SetActorLocationAndRotation(At, (Middle + FVector(0, 0, 600.f) - At).Rotation());
}

void ULookFilm::Tick(float Dt)
{
	const FFrameCost::FScope FrameTimer(FFrameCost::WorldSystems);
	UWorld* World = GetWorld();
	if (!World || !World->IsGameWorld()) return;
	TActorIterator<ARoundGame> Found(World);
	ARoundGame* Round = Found ? *Found : nullptr;
	if (!Round || Round->AllTowers().Num() < 10) return;
	float Wait = 12.f, Seconds = 8.f;
	FParse::Value(FCommandLine::Get(), TEXT("LookWait="), Wait);
	FParse::Value(FCommandLine::Get(), TEXT("LookSeconds="), Seconds);
	Clock += Dt;
	if (!Cam)
	{
		// The tower that has the most others around it is the middle of the flight.
		double Best = MAX_dbl;
		for (const TObjectPtr<ATowerActor>& Tower : Round->AllTowers())
		{
			TArray<double> Away;
			for (const TObjectPtr<ATowerActor>& Other : Round->AllTowers()) Away.Add(FVector::Dist2D(Tower->GetActorLocation(), Other->GetActorLocation()));
			Away.Sort();
			if (Away[9] < Best) { Best = Away[9]; Middle = Tower->GetActorLocation(); }
		}
		Cam = World->SpawnActor<ACameraActor>();
		Cam->GetCameraComponent()->SetConstraintAspectRatio(false);
		Cam->GetCameraComponent()->SetFieldOfView(80.f);
	}
	APlayerController* Player = World->GetFirstPlayerController();
	if (Player && Player->GetViewTarget() != Cam) Player->SetViewTarget(Cam);
	const float Along = (Clock - Wait) / FMath::Max(Seconds, 0.1f);
	Fly(FMath::Clamp(Along, 0.f, 1.f));
	if (ARoundController* RC = Cast<ARoundController>(Player)) RC->Watch = Cam->GetActorTransform();
	if (Along < 0.f) return;
	if (Along > 1.f)
	{
		UE_LOG(LogTemp, Display, TEXT("LookFilm: done, %d pictures"), Shot);
		FPlatformMisc::RequestExit(false);
		return;
	}
	FString Folder;
	FParse::Value(FCommandLine::Get(), TEXT("LookFilm="), Folder);
	if (Shot == 0)
	{
		int32 SkinOn = 0;
		for (const TObjectPtr<ATowerActor>& T : Round->AllTowers()) if (T && T->IsUsingSkin()) ++SkinOn;
		UE_LOG(LogTemp, Display, TEXT("LookFilm: start, %d/%d towers using TowerSkins"), SkinOn, Round->AllTowers().Num());
	}
	FScreenshotRequest::RequestScreenshot(FString::Printf(TEXT("%s/%05d.png"), *Folder, Shot++), false, false);
}
