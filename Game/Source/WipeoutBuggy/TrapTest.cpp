#include "TrapTest.h"
#include "BuggyPawn.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MapTables.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PutBack.h"
#include "RaceDirector.h"
#include "RaceTrack.h"
#include "UnrealClient.h"
#if !defined(WB_HARNESS)
#include "Camera/CameraActor.h"
#endif

namespace
{
	constexpr int32 Angles = 3;
	constexpr int32 Fleet = 24;
	// How long a car may try before it counts as stuck, and whether it only holds the gas. -TrapSeconds=8 -TrapGasOnly is the comparison for a map where
	// the usual back and forth is too short, such as the Moon with its long time in the air: what stays stuck then is stuck for a player too.
	float TrapTrySeconds = 4.2f;
	bool bTrapGasOnly = false;
	const FVector Vertical(0, 0, 1);
}

ATrapTest::ATrapTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
}

bool ATrapTest::Prepare()
{
	UWorld* W = GetWorld();
	for (TActorIterator<ADriveMap> It(W); It; ++It) Field = *It;
	for (TActorIterator<ARaceTrack> It(W); It; ++It) Track = *It;
	ABuggyPawn* Player = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	if (!Field || !Player) return false;
	Level = (Track ? Track->TrackName : Field->MapName).ToString();
	FString Tag;
	if (!FParse::Value(FCommandLine::Get(), TEXT("TrapTest="), Tag) || Tag.IsEmpty() || !Tag.IsNumeric()) return false;
	Folder = FPaths::ProjectSavedDir() / TEXT("TrapTests") / Tag / Level;
	bPhotos = FParse::Param(FCommandLine::Get(), TEXT("TrapPhotos"));
	FParse::Value(FCommandLine::Get(), TEXT("TrapSeconds="), TrapTrySeconds);
	TrapTrySeconds = FMath::Clamp(TrapTrySeconds, 1.f, 30.f);
	bTrapGasOnly = FParse::Param(FCommandLine::Get(), TEXT("TrapGasOnly"));
	// -PutBackAhead=0 is the put-back as it was before it looked for open ground, to compare the two.
	if (FParse::Value(FCommandLine::Get(), TEXT("PutBackAhead="), PutBack::Ahead)) PutBack::Ahead = FMath::Clamp(PutBack::Ahead, 0.f, 20.f);
	if (bPhotos)
	{
		Cars.Add(Player);
		Player->SetActorTickEnabled(false);
		Player->Hull->SetSimulatePhysics(false);
		return FFileHelper::LoadFileToStringArray(Pictures, *(Folder / TEXT("photos.txt"))) && !Pictures.IsEmpty();
	}

	if (Track)
	{
		// Use the director's real fall and lane selection, with an empty road and no countdown.
		const int32 Count = ARaceDirector::RivalCount;
		ARaceDirector::RivalCount = 0;
		Director = W->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		if (!Director) { ARaceDirector::RivalCount = Count; return false; }
		Director->BenchPlayer();
		Director->FinishSpawning(FTransform::Identity);
		Director->SetActorTickEnabled(false);
		ARaceDirector::RivalCount = Count;
	}

	Ignore.Add(Player);
	Survey();
	if (Sites.IsEmpty()) return false;
	// Every invisible wall for cars, whichever actor it belongs to: the map's edge, the tank, the town, the creek and whatever comes next.
	// They are physics-only parts that block vehicles, so no trace finds them, and a car that started inside one would count as stuck.
	for (TActorIterator<AActor> It(W); It; ++It)
	{
		if (Cast<ABuggyPawn>(*It)) continue;
		TArray<UPrimitiveComponent*> Shapes;
		It->GetComponents(Shapes);
		for (UPrimitiveComponent* C : Shapes)
			if (C->GetCollisionEnabled() == ECollisionEnabled::PhysicsOnly && C->GetCollisionResponseToChannel(ECC_Vehicle) == ECR_Block) Walls.Add(C);
	}
	UE_LOG(LogTemp, Display, TEXT("TrapTest: %d invisible walls for cars"), Walls.Num());

	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Trials.SetNum(Fleet);
	for (int32 i = 0; i < Fleet; ++i)
	{
		ABuggyPawn* C = i ? W->SpawnActor<ABuggyPawn>(ABuggyPawn::StaticClass(), Field->Start.GetLocation(), FRotator::ZeroRotator, Params) : Player;
		if (!C) return false;
		Cars.Add(C);
		if (i) Ignore.Add(C);
		Trials[i].Car = C;
		// Chaos registers AsyncPhysicsTickActor separately. Skip camera, sound and drawing for the fleet.
		C->SetActorTickEnabled(false);
		C->Hull->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
		C->Roof->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Ignore);
		C->Hull->OnComponentHit.AddDynamic(this, &ATrapTest::Contact);
		C->bAutoDrive = true;
		// Allow the normal hops, but keep an automatic teleport from scoring as an escape.
		C->OnRecover = [this, i](const TCHAR* Why)
		{
			if (Trials[i].bResetting) return false;
			if (!FCString::Strcmp(Why, TEXT("left the map")) || !FCString::Strcmp(Why, TEXT("deep water"))) Trials[i].bLeft = true;
			return true;
		};
	}
	for (FAttempt& T : Trials) T.Car->SetOthers(Ignore);
	UE_LOG(LogTemp, Display, TEXT("TrapTest: %s, %d sites, %d approaches"), *Level, Sites.Num(), Sites.Num() * Angles);
	Rows = TEXT("site\tangle\tx\ty\tz\tpitch\tyaw\troll\ttouched\tfirst_m\tsecond_m\tresult\n");
	return true;
}

// Look along the ground at bumper height. The extra points are on the car side of actual faces,
// including instanced rocks, not the often very distant centre of the mesh.
void ATrapTest::Sample(const FVector& Point, const FVector& Direction, bool bLookAround)
{
	if (Point.X < Field->PlayMin.X || Point.Y < Field->PlayMin.Y || Point.X > Field->PlayMax.X || Point.Y > Field->PlayMax.Y ||
		Point.Z < Field->PlayMin.Z || Point.Z < Field->WaterLevel - 30.) return;
	const FIntVector Key(FMath::RoundToInt(Point.X / 175.), FMath::RoundToInt(Point.Y / 175.), FMath::RoundToInt(Point.Z / 175.));
	if (Seen.Contains(Key)) return;
	Seen.Add(Key);
	Sites.Add({ Point, Direction.GetSafeNormal2D() });
	if (!bLookAround) return;

	FCollisionQueryParams Q(SCENE_QUERY_STAT(TrapSides), true);
	Q.AddIgnoredActors(Ignore);
	const FVector From = Point + Vertical * 95.;
	for (int32 i = 0; i < 8; ++i)
	{
		const FVector Way = FRotator(0, i * 45., 0).Vector();
		FHitResult Hit;
		if (!GetWorld()->LineTraceSingleByChannel(Hit, From, From + Way * 880., ECC_Vehicle, Q) ||
			Hit.bStartPenetrating || FMath::Abs(Hit.ImpactNormal.Z) > .68) continue;
		const FVector Beside = Hit.ImpactPoint + Hit.ImpactNormal.GetSafeNormal2D() * 185.;
		FHitResult FloorHit;
		if (GetWorld()->LineTraceSingleByChannel(FloorHit, Beside + Vertical * 100., Beside - Vertical * 350., ECC_Vehicle, Q) &&
			!FloorHit.bStartPenetrating && FloorHit.ImpactNormal.Z > .64) Sample(FloorHit.ImpactPoint, Way, false);
	}
}

void ATrapTest::Survey()
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(TrapGround), true);
	Q.AddIgnoredActors(Ignore);
	if (Track)
	{
		for (int32 Cut = -1; Cut < Track->Cuts.Num(); ++Cut)
		{
			const float End = Cut < 0 ? Track->Length : Track->Cuts[Cut].Length;
			for (float S = Cut < 0 ? Track->First : 0.f; S < End; S += 14.f)
			{
				if (Cut < 0 && Track->GapAt(S) >= 0) continue;
				const float Half = Track->HalfAt(S, Cut);
				const float Edge = Cut < 0 ? Track->EdgeAt(S) : Half;
				for (const float U : { 0.f, Half - 1.f, 1.f - Half, (Half + Edge) * .5f, -(Half + Edge) * .5f, Edge - 1.f, 1.f - Edge })
				{
					if (Cut >= 0 && FMath::Abs(U) >= Half) continue;
					FVector Way, Ground, Up;
					const FVector Near = Track->At(S, U, Cut, &Way);
					if (PutBack::Floor(*GetWorld(), Near, 600.f, 200.f, Q, Ground, Up) && Up.Z > .64)
						Sample(Ground, Way, true);
				}
			}
		}
		return;
	}

	// Regression witness in art coordinates (-47, 95). Still sweep every map independently.
	if (Field->MapName == "Dam")
	{
		for (int32 i = -1; i <= 1; ++i) for (int32 j = -1; j <= 1; ++j)
		{
			FVector Ground, Up;
			if (PutBack::Floor(*GetWorld(), FVector(-4700 + i * 200, -9500 + j * 200, 2240), 400.f, 200.f, Q, Ground, Up))
				Sample(Ground, FVector::ForwardVector, true);
		}
	}
	const FVector Min = Field->PlayMin, Max = Field->PlayMax;
	for (double X = Min.X + 500.; X < Max.X; X += 1000.)
		for (double Y = Min.Y + 500.; Y < Max.Y; Y += 1000.)
		{
			// Like PutBack::Floor, continue below each hit to include roads under bridges.
			FVector From(X, Y, Max.Z + 1000.);
			const FVector End(X, Y, Min.Z);
			for (int32 Layer = 0; Layer < 8 && From.Z > End.Z; ++Layer)
			{
				FHitResult Hit;
				if (!GetWorld()->LineTraceSingleByChannel(Hit, From, End, ECC_Vehicle, Q)) break;
				if (Hit.bStartPenetrating) { From.Z -= 60.; continue; }
				if (Hit.ImpactNormal.Z > .64) Sample(Hit.ImpactPoint, FRotator(0, Sites.Num() * 137.5, 0).Vector(), true);
				From.Z = Hit.ImpactPoint.Z - 3.;
			}
		}
}

bool ATrapTest::Clear(const FVector& At, const FQuat& Turn, const ABuggyPawn& Car) const
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(TrapFit), true);
	Q.AddIgnoredActors(Ignore);
	const auto Fits = [&](const FVector& P, const FQuat& R, const FCollisionShape& Shape)
	{
		if (GetWorld()->OverlapBlockingTestByChannel(P, R, ECC_Vehicle, Shape, Q)) return false;
#if !defined(WB_HARNESS)
		// Physics-only guards are deliberately invisible to scene queries.
		for (const UPrimitiveComponent* Wall : Walls)
			if (Wall->Bounds.GetBox().ComputeSquaredDistanceToPoint(P) < 40000. && Wall->OverlapComponent(P, R, Shape)) return false;
#endif
		return true;
	};
	const FCarModel& M = Car.Model();
	return Fits(At, Turn, FCollisionShape::MakeBox(M.Hull)) &&
		Fits(At + Turn.RotateVector(M.Roof), Turn * FRotator(0, 0, 90).Quaternion(), FCollisionShape::MakeCapsule(M.RoofSize.X, M.RoofSize.Y));
}

void ATrapTest::Start(FAttempt& Trial)
{
	ABuggyPawn& C = *Trial.Car;
	while (Next < Sites.Num() * Angles)
	{
		// Do each heading across the map before repeating a site.
		const int32 Index = Next % Sites.Num(), Angle = Next / Sites.Num();
		++Next;
		const FSite& Site = Sites[Index];
		const FVector Way = Site.Heading.RotateAngleAxis(Angle == 0 ? 0.f : Angle == 1 ? 38.f : -105.f, Vertical);
		const float Speed = Angle == 0 ? 15.f : Angle == 1 ? 10.f : 0.f;
		const FVector Near = Site.Floor - Way * (Speed * 50.f);
		FVector Ground, Up;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(TrapStart), true);
		Q.AddIgnoredActors(Ignore);
		if (!PutBack::Floor(*GetWorld(), Near, 360.f, 200.f, Q, Ground, Up) || Up.Z < .64 ||
			Ground.Z < Field->WaterLevel - 30. || Ground.X < Field->PlayMin.X || Ground.Y < Field->PlayMin.Y ||
			Ground.X > Field->PlayMax.X || Ground.Y > Field->PlayMax.Y) { ++Skipped; continue; }

		const FQuat Turn = FRotationMatrix::MakeFromZX(Up, Way).ToQuat();
		const FVector At = Ground + Up * (C.Model().HullHeight + (Speed ? 14.f : 85.f));
		if (!Clear(At, Turn, C)) { ++Skipped; continue; }

		// Only independent trials forget their history. A rescue keeps everything the approach taught it.
		Trial = FAttempt();
		Trial.Car = &C;
		Trial.Site = Index;
		Trial.Angle = Angle;
		Trial.Approach = Speed ? .5f : .42f;
		C.Safe.Reset();
		// The car also remembers where it was put back from, to land farther away the next time there. A new trial must not inherit that from the last one,
		// or its first put-back would already be a second one. Within one trial it stays, because that is what the game does.
		C.Caught = PutBack::FTroubles();
		C.GotNowhere.Reset();
		C.SafeTimer = C.StuckTime = C.LyingTime = C.HardTime = C.HopRest = 0.f;
		C.LastRecovery = -100.f;
		C.Hops = C.TotalHops = 0;
		C.Touched.Reset();
		C.Recoveries = 0;
		C.Troubles.Reset();
		C.SetActorLocationAndRotation(At, Turn, false, nullptr, ETeleportType::ResetPhysics);
		C.Hull->SetPhysicsLinearVelocity(Turn.GetForwardVector() * Speed * 100.);
		C.Hull->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector);
		{
			FScopeLock Lock(&C.Guard);
			FBuggySim Fresh;
			for (int32 Wheel = 0; Wheel < 4; ++Wheel)
			{
				Fresh.Mounts[Wheel] = C.Sim.Mounts[Wheel];
				Fresh.Radii[Wheel] = C.Sim.Radii[Wheel];
			}
			Fresh.World = GetWorld();
			Fresh.Self = &C;
			Fresh.Others = Ignore;
			Fresh.WaterLevel = Field->WaterLevel;
			Fresh.State.Boost = 1.f;
			if (!Track && Field->MapName == "Moon")
			{
				Fresh.Place.AirGravity = FMapValue(TEXT("Moon"), TEXT("AirGravity"));
				Fresh.Place.GroundGravity = FMapValue(TEXT("Moon"), TEXT("GroundGravity"));
				Fresh.Place.FlipMinAir = FMapValue(TEXT("Moon"), TEXT("FlipAfter"));
			}
			C.Sim = MoveTemp(Fresh);
			C.State = C.Sim.State;
		}
		C.AutoInput = FBuggyInput();
		C.AutoInput.Throttle = Speed ? 1.f : 0.f;
		C.LatchAutoInput();
		return;
	}
	Trial.Site = -1;
	C.AutoInput = FBuggyInput();
	C.LatchAutoInput();
}

void ATrapTest::Contact(UPrimitiveComponent* Mine, AActor* Other, UPrimitiveComponent* Theirs, FVector Push, const FHitResult& Hit)
{
	for (FAttempt& T : Trials) if (T.Car && T.Car->Hull.Get() == Mine && T.Site >= 0 && !T.Resets)
	{
		const UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(Theirs);
		const FString Label = Mesh && Mesh->GetStaticMesh() ? Mesh->GetStaticMesh()->GetName() :
			GetNameSafe(Other) + TEXT("/") + GetNameSafe(Theirs);
		T.Contacts.AddUnique(Label);
		break;
	}
}

void ATrapTest::ResetCar(FAttempt& Trial)
{
	ABuggyPawn& C = *Trial.Car;
	const FVector Before = C.GetActorLocation();
	if (!Trial.Resets)
	{
		Trial.Stuck = Before;
		Trial.Pose = C.GetActorRotation();
		++Traps;
	}
	if (Director)
	{
		FRacer Driver;
		Driver.Car = &C;
		Driver.bPlayer = true;
		Driver.Pos = Before;
		Driver.Spot = Track->Find(Before);
		const FTrackSpot& P = Driver.Spot;
		Director->StartFall(Driver, P.Cut >= 0 ? P.CutS : P.S, 0.f, P.Cut, TEXT("stuck"));
		Director->PutBack(Driver, FRaceData::Get().Rule("RespawnSpeed"));
	}
	else
	{
		Trial.bResetting = true;
		C.Recover(TEXT("stuck"));
		Trial.bResetting = false;
	}
	Trial.Anchor = C.GetActorLocation();
	Trial.ResetDistance[Trial.Resets++] = FVector::Dist2D(Trial.Anchor, Trial.Stuck) * .01;
	Trial.Time = Trial.Approach = 0.f;
	Trial.bLeft = false;
	C.AutoInput = FBuggyInput();
	C.AutoInput.Throttle = 1.f;
	C.LatchAutoInput();
}

void ATrapTest::Drive(FAttempt& Trial, float Dt)
{
	ABuggyPawn& C = *Trial.Car;
	{
		FScopeLock Lock(&C.Guard);
		C.State = C.Sim.State;
	}
	Trial.Steps = C.State.Steps;
	C.WatchForTrouble(Dt);
	const FVector Here = C.GetActorLocation();
	if (Trial.bLeft)
	{
		if (!Trial.Resets) { ++Lost; Record(Trial, TEXT("out")); }
		else if (Trial.Resets == 1) ResetCar(Trial);
		else Record(Trial, TEXT("failed"));
		return;
	}
	Trial.Time += Dt;
	if (Trial.Approach > 0.f)
	{
		if (Trial.Time < Trial.Approach) return;
		Trial.Anchor = Here;
		Trial.Time = Trial.Approach = 0.f;
	}

	// Count driving on real ground. A hop, falling into a pit or the teleport itself proves nothing.
	if (FVector::Dist2D(Here, Trial.Anchor) >= 300. && C.State.GroundedWheels >= 2 &&
		(!Trial.Resets || FVector::Dist2D(Here, Trial.Stuck) >= 300.))
	{
		Record(Trial, Trial.Resets == 0 ? TEXT("free") : Trial.Resets == 1 ? TEXT("first") : TEXT("second"));
		return;
	}
	const float T = Trial.Time;
	if (T >= TrapTrySeconds)
	{
		if (Trial.Resets < 2) ResetCar(Trial);
		else Record(Trial, TEXT("failed"));
		return;
	}
	const float Side = Trial.Angle == 1 ? -1.f : 1.f;
	FBuggyInput In;
	In.Throttle = T < .75f || (T >= 1.65f && T < 2.55f) || T >= 3.35f ? 1.f : -1.f;
	In.Steer = T < 1.15f ? 0.f : T < 2.55f ? Side : -Side;
	In.bBoost = T >= 1.65f && In.Throttle > 0.f;
	if (bTrapGasOnly) { In.Throttle = 1.f; In.Steer = 0.f; In.bBoost = false; }
	else if (T >= 3.35f && T - Dt < 3.35f && C.TotalHops == 0) C.Hop(520.f);
	C.AutoInput = In;
	C.LatchAutoInput();
}

void ATrapTest::Record(FAttempt& Trial, const TCHAR* Result)
{
	const FVector P = (Trial.Resets ? Trial.Stuck : Trial.Car->GetActorLocation()) * .01;
	const FRotator R = Trial.Pose;
	Rows += FString::Printf(TEXT("%d\t%d\t%.3f\t%.3f\t%.3f\t%.2f\t%.2f\t%.2f\t%s\t%.2f\t%.2f\t%s\n"),
		Trial.Site, Trial.Angle, P.X, -P.Y, P.Z, R.Pitch, R.Yaw, R.Roll, *FString::Join(Trial.Contacts, TEXT(" + ")),
		Trial.ResetDistance[0], Trial.ResetDistance[1], Result);
	++Completed;
	if (Completed % 1000 == 0) UE_LOG(LogTemp, Display, TEXT("TrapTest: %d complete, %d stuck"), Completed, Traps);
	Trial.Site = -1;
}

void ATrapTest::Finish(bool bValid)
{
	SetActorTickEnabled(false);
	if (bValid && !bPhotos)
	{
		bValid = Completed > Lost && Completed + Skipped == Sites.Num() * Angles &&
			FFileHelper::SaveStringToFile(Rows, *(Folder / TEXT("attempts.tsv")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
		UE_LOG(LogTemp, Display, TEXT("TrapTest: %s, %d completed, %d blocked starts, %d water or out, %d trapped"), *Level, Completed, Skipped, Lost, Traps);
		if (bValid)
		{
			const FString Counts = FString::Printf(TEXT("%d %d %d %d %d"), Sites.Num(), Completed, Skipped, Lost, Traps);
			bValid = FFileHelper::SaveStringToFile(Counts, *(Folder / TEXT("counts.txt")));
		}
	}
	if (!bValid) UE_LOG(LogTemp, Error, TEXT("TrapTest: incomplete on %s"), *Level);
	FPlatformMisc::RequestExitWithStatus(false, bValid ? 0 : 2);
}

void ATrapTest::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!bStarted)
	{
		bStarted = true;
		if (!Prepare()) { Finish(false); return; }
	}
	if (bPhotos) { Photograph(); return; }
	bool bBusy = false;
	for (FAttempt& Trial : Trials)
	{
		if (!IsValid(Trial.Car)) { Finish(false); return; }
		if (Trial.Site >= 0)
		{
			Drive(Trial, FMath::Min(Dt, .05f));
			if (Trial.Time > .25f && !Trial.Steps) { Finish(false); return; }
		}
		if (Trial.Site < 0) Start(Trial);
		bBusy |= Trial.Site >= 0;
	}
	if (!bBusy) Finish(true);
}

void ATrapTest::Photograph()
{
#if !defined(WB_HARNESS)
	if (!Pictures.IsValidIndex(Picture)) { Finish(true); return; }
	const FString Path = FPaths::ConvertRelativePathToFull(Folder / FString::Printf(TEXT("place-%02d.png"), Picture + 1));
	if (Frames == 0)
	{
		TArray<FString> Values;
		Pictures[Picture].ParseIntoArray(Values, TEXT(" "));
		// Six numbers, and after them "behind" or "above" for a picture from there. Without it the camera goes where it has the most room.
		if (Values.Num() != 6 && Values.Num() != 7) { Finish(false); return; }
		const FString From = Values.Num() == 7 ? Values[6] : FString();
		const auto N = [&](int32 i) { return FCString::Atod(*Values[i]); };
		const FVector At(N(0) * 100., -N(1) * 100., N(2) * 100.);
		const FRotator Pose(N(3), N(4), N(5));
		ABuggyPawn* C = Cars[0];
		C->SetActorLocationAndRotation(At, Pose, false, nullptr, ETeleportType::TeleportPhysics);
		C->MoveParts(.016f);
		const FVector Aim = At + Vertical * 35.;
		FVector Eye = Aim;
		double Best = -1.;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(TrapPhoto), true, C);
		if (!From.IsEmpty())
		{
			const bool bAbove = From == TEXT("above");
			const FVector Back = -FRotator(0, Pose.Yaw, 0).Vector();
			const FVector Ray = (bAbove ? Vertical + Back * .08 : Back * .93 + Vertical * .37).GetSafeNormal();
			const double Far = bAbove ? 1300. : 750.;
			FHitResult Hit;
			const double Room = GetWorld()->SweepSingleByChannel(Hit, Aim, Aim + Ray * Far, FQuat::Identity,
				ECC_Camera, FCollisionShape::MakeSphere(24.f), Q) ? Hit.Distance : Far;
			Eye = Aim + Ray * FMath::Max(50., Room - 30.);
		}
		else for (int32 i = 0; i < 12; ++i)
		{
			const FVector Ray = FRotator(i < 8 ? 36. : 68., Pose.Yaw + 135. + i * 45., 0).Vector();
			FHitResult Hit;
			const double Room = GetWorld()->SweepSingleByChannel(Hit, Aim, Aim + Ray * 1050., FQuat::Identity,
				ECC_Camera, FCollisionShape::MakeSphere(24.f), Q) ? Hit.Distance : 1050.;
			if (Room > Best) { Best = Room; Eye = Aim + Ray * FMath::Max(50., Room - 30.); }
		}
		ACameraActor* View = GetWorld()->SpawnActor<ACameraActor>();
		if (!View || !GetWorld()->GetFirstPlayerController()) { Finish(false); return; }
		View->SetActorLocationAndRotation(Eye, (Aim - Eye).Rotation());
		GetWorld()->GetFirstPlayerController()->SetViewTarget(View);
	}
	++Frames;
	if (Frames == 40) FScreenshotRequest::RequestScreenshot(Path, false, false);
	if (Frames > 40 && FPaths::FileExists(Path)) { ++Picture; Frames = 0; }
	if (Frames > 400) Finish(false);
#else
	Finish(false);
#endif
}
