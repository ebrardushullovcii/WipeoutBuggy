#include "TideRaceWorld.h"
#include "BuggyPawn.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "CarModels.h"
#include "Components/CapsuleComponent.h"
#include "FxField.h"
#include "GameData.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TideBoard.h"
#include "TideCrew.h"
#include "TideIslands.h"
#include "TideLand.h"
#include "TideWorld.h"
#include "TowerActor.h"
#include "TuneMenu.h"
#include "Engine/GameViewportClient.h"
#include "Engine/OverlapResult.h"
#include "EngineUtils.h"
#include "UnrealClient.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

namespace TideRaceLocal
{
	/** Every driver's car with the same upgrades for everybody, or the medals would mean something else for each player. */
	FCarInfo CarOf(int32 Star) { return FGameData::Get().Car(ATideCrew::CarOf(Star), FCarModel::Levels(1)); }
	/** A direction of the board in the world, and back. */
	FVector Way(float Heading) { return FVector(-FMath::Sin(Heading), FMath::Cos(Heading), 0); }
	float Heading(const FVector& Way) { return float(FMath::Atan2(-Way.X, Way.Y)); }
	Tide::Wheels Real(int Star) { return Tide::RealWheels(CarOf(Star).Stats.FindRef("TopSpeed")); }
}
using namespace TideRaceLocal;

static FTunePageMaker TideRacePage(TEXT("Tower Defense: races"), 74, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Modes;
	for (int32 I = 0; I < Tide::CoursesEach; ++I)
	{
		static const TCHAR* const Names[] = { TEXT("Start the first race of this island now"), TEXT("Start the second race of this island now"), TEXT("Start the third race of this island now") };
		P.Action(Names[I], [I]
		{
			FTideBoard* B = FTideBoard::Live;
			if (!B || B->bSetup || B->Game.Finished()) return;
			if (B->Game.State != Tide::Phase::Ready) { B->Tell(TEXT("Races start between two waves")); return; }
			if (B->Game.Hired() < 0) { B->Tell(TEXT("Put your driver on the island first")); return; }
			B->Game.Kindle(true); B->StartRace(I);
		});
	}
	P.Action(TEXT("Offer the races now"), [] { if (FTideBoard* B = FTideBoard::Live; B && !B->bSetup) B->Game.Kindle(true); });
	P.Number(TEXT("A race comes after this many waves, 0 is never"), TEXT("waves"), "TideRaces", 1, 0, 20, 0, [] { return double(FTideBoard::Settings.Races); }, [](double V) { FTideBoard::Settings.Races = int(V); }).Starts(Tide::Derby::Every);
	P.Number(TEXT("How much time the medals give you"), TEXT("%"), "TideRaceTime", 5, 50, 300, 0, [] { return FTideBoard::Settings.Parole * 100.; }, [](double V) { FTideBoard::Settings.Parole = float(V * .01); }).Starts(100);
	P.Switch(TEXT("The real car drives, with its own physics"), "TideRaceReal", [] { return ATideRace::bRealCar; }, [](bool b) { ATideRace::bRealCar = b; FTideBoard::RealCar = b ? &Real : nullptr; }).Starts(1);
	P.Switch(TEXT("The car slides along the towers' stages"), "TideRaceFenders", [] { return ATideRace::bFenders; }, [](bool b) { ATideRace::bFenders = b; }).Starts(1);
	P.Switch(TEXT("A robot drives the races"), "TideRaceRobot", [] { return FTideBoard::bRobot; }, [](bool b) { FTideBoard::bRobot = b; }).Starts(0);
	P.Number(TEXT("How long the camera takes down to the car"), TEXT("s"), "TideRaceFly", .1, .1, 5, 1, [] { return double(ATideRace::FlySeconds); }, [](double V) { ATideRace::FlySeconds = float(V); }).Starts(1.5);
	P.Number(TEXT("How long it stays after the last gate"), TEXT("s"), "TideRaceLinger", .1, 0, 6, 1, [] { return double(ATideRace::Lingers); }, [](double V) { ATideRace::Lingers = float(V); }).Starts(1.8);
	P.Number(TEXT("How high the gates are"), TEXT("m"), "TideGateHigh", .5, 3, 20, 1, [] { return double(ATideRace::ArchHigh); }, [](double V) { ATideRace::ArchHigh = float(V); }).Starts(7.5);
	P.Number(TEXT("How fat the gates are"), TEXT("%"), "TideGateFat", 5, 20, 300, 0, [] { return ATideRace::Thick / .62 * 100.; }, [](double V) { ATideRace::Thick = float(V * .0062); }).Starts(100);
	P.Number(TEXT("How often rings for the driver come in a wave, 0 is never"), TEXT("%"), "TideCheers", 25, 0, 500, 0, [] { return FTideBoard::Settings.Rings * 100.; }, [](double V) { FTideBoard::Settings.Rings = float(V * .01); }).Starts(100);
	P.Number(TEXT("At the wheel: each surfer in a row gets hit harder by"), TEXT("%"), "TideSkittles", 5, 0, 100, 0, [] { return FTideBoard::Settings.Skittles * 100.; }, [](double V) { FTideBoard::Settings.Skittles = float(V * .01); }).Starts(10);
	P.Switch(TEXT("At the wheel: driving past a dazed tower wakes it"), "TideHonks", [] { return FTideBoard::Settings.bHonks; }, [](bool b) { FTideBoard::Settings.bHonks = b; }).Starts(1);
	P.Action(TEXT("Put three towers to sleep now"), [] { if (FTideBoard* B = FTideBoard::Live; B && !B->bSetup) { int32 N = 3; for (Tide::Structure& T : B->Game.Towers) if (T.Star < 0 && T.Asleep <= 0 && N-- > 0) T.Asleep = 30; } });
	P.Action(TEXT("Put a ring on the road now"), [] { if (FTideBoard* B = FTideBoard::Live; B && !B->bSetup && B->Game.State == Tide::Phase::Running) { B->Game.Hoop.Left = 0; B->Game.Hoop.Wait = 0; } });
	P.Number(TEXT("How fast a gate is gone once the car is through"), TEXT("s"), "TideGatePop", .05, 0, 3, 2, [] { return double(ATideRace::PopSeconds); }, [](double V) { ATideRace::PopSeconds = float(V); }).Starts(.2);
	P.Switch(TEXT("A light stands over the next gate"), "TideGateLight", [] { return ATideRace::bColumn; }, [](bool b) { ATideRace::bColumn = b; }).Starts(1);
});

ATideRace::ATideRace()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ATideRace::BeginPlay()
{
	Super::BeginPlay();
	FTideBoard::RealCar = bRealCar ? &Real : nullptr;
#if !UE_BUILD_SHIPPING
	FString Which;
	if (FParse::Value(FCommandLine::Get(), TEXT("TideRace="), Which))
	{
		Try.bOn = true;
		Try.Island = Which == TEXT("all") ? 0 : FCString::Atoi(*Which); Try.Last = Which == TEXT("all") ? Tide::Maps - 1 : Try.Island;
		if (FString From, To; Which.Split(TEXT("-"), &From, &To)) { Try.Island = FCString::Atoi(*From); Try.Last = FCString::Atoi(*To); }
		Try.Tag = TEXT("race"); FParse::Value(FCommandLine::Get(), TEXT("TideTag="), Try.Tag);
		FParse::Value(FCommandLine::Get(), TEXT("TideCourse="), Try.Course);
		FTideBoard::bRobot = true;
	}
#endif
}

void ATideRace::EndPlay(const EEndPlayReason::Type Reason)
{
	FTideBoard::RealCar = nullptr; ATideCrew::bHeroAway = FTideBoard::bAtCar = false;
	Super::EndPlay(Reason);
}

FVector ATideRace::Ground(Tide::Point At, double Up) const
{
	const ATideWorld* W = ATideWorld::Get(GetWorld());
	const FVector Stands = Tide::Place(At, W ? W->Height(At) : 0.);
	// Beside a bank a thing stands at the bank's upper edge. A car would drop from there.
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByObjectType(Hit, Stands + FVector(0, 0, 80), Stands - FVector(0, 0, 900), ECC_WorldStatic)) return Hit.ImpactPoint + FVector(0, 0, Up);
	return Stands + FVector(0, 0, Up);
}

void ATideRace::Arrive(FTideBoard& B)
{
	const int32 H = B.Game.Hired();
	if (H < 0) return;
	const Tide::Structure& T = B.Game.Towers[H];
	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	for (TActorIterator<ATideLand> Land(GetWorld()); Land; ++Land) Land->Firm();
	if (!Buggy)
	{
		Buggy = GetWorld()->SpawnActor<ABuggyPawn>(Ground(T.Pos, 150), Way(T.Heading).Rotation(), Params);
		if (!Buggy) return;
		const FCarInfo Info = CarOf(T.Star);
		Buggy->DriveThis(Info.Name);
		Buggy->SetDriver(ATideCrew::DriverOf(T.Star));
		Buggy->SetTuning([&Info](UBuggyTuning& U) { Info.Drive(U); });
		Buggy->bAutoDrive = true;
		Buggy->OnRecover = [this](const TCHAR* Why)
		{
			FTideBoard* Live = FTideBoard::Live;
			UE_LOG(LogTemp, Display, TEXT("Tide race: put back, %s at %s"), Why, *(Buggy ? Buggy->GetActorLocation() : FVector::ZeroVector).ToCompactString());
			if (Live) PutBack(*Live);
			return true;
		};
		AddTickPrerequisiteActor(Buggy);
	}
	if (ATideWorld* W = ATideWorld::Get(GetWorld())) W->Sweep(B.Game.Race.Track.Line);
	Fence(&B);
	Buggy->AddBoost(1.f);
	Popped = 0;
	Buggy->PlaceAt(Ground(T.Pos, 60), Way(T.Heading));
	After = 0.f;
	ATideCrew::bHeroAway = true;
}

void ATideRace::Fence(const FTideBoard* B)
{
	int32 N = 0;
	if (B && bFenders) for (const Tide::Structure& T : B->Game.Towers)
	{
		if (T.Star >= 0) continue;
		if (!Fenders.IsValidIndex(N))
		{
			UCapsuleComponent* F = NewObject<UCapsuleComponent>(this);
			F->SetMobility(EComponentMobility::Movable);
			F->SetCollisionObjectType(ECC_WorldDynamic);
			F->SetCollisionResponseToAllChannels(ECR_Ignore);
			F->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
			F->SetGenerateOverlapEvents(false);
			F->SetCanEverAffectNavigation(false);
			F->RegisterComponent();
			Fenders.Add(F);
		}
		// As wide as what FTideMarks::Stage draws. Its round ends stay far above and below the car.
		const float Wide = T.Merge >= 0 ? 660.f : T.bLegend ? 725.f : 555.f;
		UCapsuleComponent* F = Fenders[N++];
		F->SetCapsuleSize(Wide, Wide + 500.f);
		F->SetWorldLocation(Ground(T.Pos, 100));
		F->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	}
	// Ramps and lanes of some towers reach out over the road, and a car at its real size gets caught under them. While it drives only the round walls count.
	for (TActorIterator<ATowerActor> It(GetWorld()); It; ++It)
	{
#if !UE_BUILD_SHIPPING
		if (B && Try.bOn)
		{
			double Far = 0.;
			for (const UActorComponent* C : It->GetComponents()) if (const UStaticMeshComponent* M = Cast<UStaticMeshComponent>(C); M && M->IsCollisionEnabled()) { const FBox Box = M->Bounds.GetBox(); Far = FMath::Max(Far, FVector2D(FMath::Max(FMath::Abs(Box.Min.X - It->GetActorLocation().X), FMath::Abs(Box.Max.X - It->GetActorLocation().X)), FMath::Max(FMath::Abs(Box.Min.Y - It->GetActorLocation().Y), FMath::Abs(Box.Max.Y - It->GetActorLocation().Y))).GetMax()); }
			if (Far > 0.) UE_LOG(LogTemp, Display, TEXT("Tide solid: %s reaches %.0f"), It->Info ? *It->Info->Name.ToString() : TEXT("-"), Far);
		}
#endif
		It->SetActorEnableCollision(!N);
	}
	for (; N < Fenders.Num(); ++N) Fenders[N]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ATideRace::PutBack(const FTideBoard& B)
{
	const Tide::Derby& R = B.Game.Race;
	const auto& G = R.Track.Gates;
	if (!Buggy || G.empty()) return;
	// At the last gate it went through, looking the way the course goes on from there.
	const int32 Last = FMath::Clamp(R.Next - 1, 0, int32(G.size()) - 1), Door = R.Track.Doors[Last];
	const Tide::Point Here = R.Track.Line[Door], On = R.Track.Line[FMath::Min(Door + 3, int32(R.Track.Line.size()) - 1)];
	Buggy->PlaceAt(Ground(Here, 60), Way(FMath::Atan2(On.Y - Here.Y, On.X - Here.X)), 5.f);
}

void ATideRace::Report(FTideBoard& B)
{
	const FVector At = Buggy->GetActorLocation(), Nose = Buggy->GetActorForwardVector();
	B.Game.Tow(Tide::Board(At), Heading(Nose), Buggy->GetState().ForwardSpeed / Tide::Cm);
}

void ATideRace::Leave(FTideBoard& B)
{
	if (!Buggy) return;
	// The driver is where the car was, in the car from the board again.
	if (!B.bSetup && !B.bWheel) { Report(B); B.Game.GoHome(); }
	Buggy->Destroy(); Buggy = nullptr;
	if (ATideWorld* W = ATideWorld::Get(GetWorld())) W->Sweep({});
	Fence(nullptr);
	ATideCrew::bHeroAway = false;
}

void ATideRace::Tick(float Dt)
{
	Super::Tick(Dt);
	Clock += Dt;
	FTideBoard* B = FTideBoard::Live;
	if (!B) return;
#if !UE_BUILD_SHIPPING
	if (Try.bOn) Test(*B, Dt);
#endif
	const Tide::Derby& R = B->Game.Race;
	const bool bDrives = !B->bSetup && R.Driving() && R.bTowed;
	if (bDrives && (!Buggy || (R.Now == Tide::Derby::Stage::Ready && After > 0.f))) Arrive(*B);
	if (Buggy)
	{
		if (bDrives)
		{
			After = 0.f;
			Buggy->bWaits = R.Now == Tide::Derby::Stage::Ready || B->bPaused;
			FBuggyInput In;
			In.Throttle = B->Held.Gas; In.Steer = B->Held.Turn; In.bBoost = B->Held.bBoost; In.bDrift = B->Held.bDrift;
			Buggy->AutoInput = In;
			if (B->bPutBack) { B->bPutBack = false; PutBack(*B); }
			const FVector At = Buggy->GetActorLocation();
			// In the sea or deep in a pool.
			if (At.Z < -170. || Tide::Inland(B->Game.Map, Tide::Board(At)) < -120.f) PutBack(*B);
			Report(*B);
		}
		else
		{
			// Over the line it rolls out, and then the camera goes up again. A wave that begins needs the driver at once.
			After += Dt;
			Buggy->AutoInput = FBuggyInput(); Buggy->AutoInput.bDrift = true;
			if (B->bSetup || B->Game.State == Tide::Phase::Running) Leave(*B);
			else { Report(*B); if (After > Lingers && Near <= 0.f) Leave(*B); }
		}
	}
	Gates(*B);
}

void ATideRace::See(ACameraActor& Eye, float Dt)
{
	const bool bWant = Buggy && After < Lingers;
	Near = FMath::FInterpConstantTo(Near, bWant ? 1.f : 0.f, Dt, 1.f / FMath::Max(FlySeconds, .1f));
	FTideBoard::bAtCar = Near > .02f;
	if (Near <= 0.f) return;
	if (Buggy) { Lens = Buggy->CameraPlace(); LensFov = Buggy->CameraFov(); Focus = Buggy->GetActorLocation(); }
	// Nearer by the same share in every moment, so neither end of the way is a jolt. In between it looks at the car.
	const double S = FMath::InterpEaseInOut(0., 1., double(Near), 2.2);
	const FVector High = Eye.GetActorLocation() - Focus, Low = Lens.GetLocation() - Focus;
	const double Far = FMath::Exp(FMath::Lerp(FMath::Loge(FMath::Max(High.Size(), 1.)), FMath::Loge(FMath::Max(Low.Size(), 1.)), S));
	const FQuat Round = FQuat::Slerp(FQuat::Identity, FQuat::FindBetweenVectors(High, Low), FMath::SmoothStep(.35, 1., S));
	const FVector At = Focus + Round.RotateVector(High.GetSafeNormal()) * Far;
	const FQuat Look = FRotationMatrix::MakeFromXZ(Focus - At, FVector::UpVector).ToQuat();
	const FQuat Turn = FQuat::Slerp(FQuat::Slerp(Eye.GetActorQuat(), Look, FMath::SmoothStep(0., .45, S)), Lens.GetRotation(), FMath::SmoothStep(.6, 1., S));
	UCameraComponent* C = Eye.GetCameraComponent();
	C->SetFieldOfView(FMath::Lerp(C->FieldOfView, LensFov, float(FMath::SmoothStep(.1, 1., S))));
	Eye.SetActorLocationAndRotation(At, Turn);
}

void ATideRace::Gates(const FTideBoard& B)
{
	if (!bPools)
	{
		bPools = true;
		UStaticMesh* Ball = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere")), *Tube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"));
		UMaterialInterface* Atlas = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_Atlas.M_Atlas"));
		static const struct { FLinearColor Color; float Glow; } Paints[Colors] = { { FLinearColor(1.f, .56f, .05f), 0.f }, { FLinearColor(1.f, .6f, .08f), 1.6f }, { FLinearColor(.95f, .93f, .86f), .15f }, { FLinearColor(.02f, .5f, .5f), .1f }, { FLinearColor(.1f, .75f, .2f), .5f }, { FLinearColor(.02f, .02f, .03f), 0.f } };
		for (int32 I = 0; I < Colors; ++I)
		{
			UMaterialInstanceDynamic* M = Atlas ? UMaterialInstanceDynamic::Create(Atlas, this) : nullptr;
			if (M)
			{
				M->SetVectorParameterValue("Tint", Paints[I].Color * .8f); M->SetScalarParameterValue("Rough", .4f);
				if (Paints[I].Glow > 0.f) { M->SetVectorParameterValue("GlowColor", Paints[I].Color); M->SetScalarParameterValue("Glow", Paints[I].Glow); }
			}
			Balls[I].Mesh = FInstancePool::Make(this, Ball, 0, true, true, 64, M);
			Tubes[I].Mesh = FInstancePool::Make(this, Tube, 0, true, true, 64, M);
		}
	}
	for (int32 I = 0; I < Colors; ++I) { Balls[I].Begin(); Tubes[I].Begin(); }
	const Tide::Derby& R = B.Game.Race;
	const bool bRace = !B.bSetup && R.Driving(), bToll = !B.bSetup && B.Game.State == Tide::Phase::Running && R.Power == Tide::Spoils::Gates;
	const Tide::Course* C = bRace || bToll || (Busy() && R.Lit() && !R.Track.Gates.empty()) ? &R.Track : B.bSetup ? nullptr : B.Shown();
	if (C)
	{
		ATideCrew* Hands = Crew.Get();
		for (int32 N = 0; N < int32(C->Gates.size()); ++N)
		{
			const Tide::Gate& G = C->Gates[N];
			if (bToll && G.Way < 0) continue;
			// Whoever is through a gate sees it burst and sink, before the camera behind the car gets there.
			float Gone = 0.f;
			if (Buggy && !bToll && (!bRace || N < R.Next))
			{
				const bool bFinish = N + 1 == int32(C->Gates.size());
				const float Since = bRace ? R.Clock - (N < int32(R.Splits.size()) ? R.Splits[N] : 0.f) : bFinish ? After : PopSeconds;
				Gone = FMath::Clamp(Since / FMath::Max(PopSeconds, .01f), 0.f, 1.f);
				if (N > 0 && N > Popped && Hands && Hands->Glitter() && (bRace || bFinish) && PopSeconds > 0.f) { Popped = N; Hands->Glitter()->Confetti(Ground(G.At, ArchHigh * 70.), 28); }
			}
			else if (!Buggy && Near > 0.f && !bToll && !bRace) Gone = 1.f; // and on the way up none of them comes back
			if (Gone >= 1.f) continue;
			const bool bNext = bRace && N == R.Next, bDone = bRace && N < R.Next, bLast = N + 1 == int32(C->Gates.size());
			// An arch full of air, like the ones at real races: up one side, across and down again. It breathes, and the next one most.
			const int32 One = bToll ? Teal : bNext ? Glowing : bDone ? Green : bLast ? Black : Mustard, Two = bDone ? Green : White;
			const FVector A = Ground(G.Post(0)), Z = Ground(G.Post(1)), Across = (Z - A) * .5, Mid = (A + Z) * .5;
			const double Air = 1. + (bNext ? .07 : .02) * FMath::Sin(Clock * (bNext ? 6.f : 2.f) + N), Wide = Thick * 100. * Air * (bRace || Buggy ? 1. : 1.7) * (1. + .6 * Gone - 1.3 * Gone * Gone), High = ArchHigh * 100. * (1. - Gone * Gone);
			constexpr int32 Bits = 26;
			FVector Was;
			for (int32 I = 0; I <= Bits; ++I)
			{
				const double U = PI * I / Bits, Cos = FMath::Cos(U), Sin = FMath::Sin(U);
				const FVector P = Mid - Across * (FMath::Sign(Cos) * FMath::Pow(FMath::Abs(Cos), .42)) + FVector(0, 0, High * FMath::Pow(FMath::Max(Sin, 0.), .55) - (I == 0 || I == Bits ? 60. : 0.));
				const int32 Paint = (I / 2) % 2 ? One : Two;
				Balls[Paint].Add(FTransform(FQuat::Identity, P, FVector(Wide * .02)));
				if (I) Tubes[((I - 1) / 2) % 2 ? One : Two].Add(FTransform(FRotationMatrix::MakeFromZ(P - Was).ToQuat(), (P + Was) * .5, FVector(Wide * .02, Wide * .02, FVector::Dist(P, Was) * .01)));
				Was = P;
			}
			if (bColumn && bNext && Hands && Hands->Glitter())
			{
				AFxField& Fx = *Hands->Glitter();
				Fx.Disc(Mid + FVector(0, 0, 40), Across.Size(), FLinearColor(1.f, .62f, .08f), .35f + .15f * FMath::Sin(Clock * 6.f));
				Fx.LightBeam(Mid + FVector(0, 0, High), Mid + FVector(0, 0, 6000), 260.f, FLinearColor(1.f, .7f, .2f), .5f, .3f);
			}
		}
	}
	// While a wave is on: a ring that turns on the road, for whoever wants to drive.
	if (const Tide::Cheer& O = B.Game.Hoop; !B.bSetup && B.Game.State == Tide::Phase::Running && O.Lit())
	{
		const float In = FMath::Clamp((Tide::Cheer::Stays - O.Left) * 3.f, 0.f, 1.f), Hasty = O.Left < 4.f && FMath::Frac(O.Left * 3.f) > .6f ? .55f : 1.f;
		const double Big = Tide::Cheer::Wide * Tide::Cm * .8 * FMath::InterpEaseOut(0.f, 1.f, In, 3.f);
		const FVector Mid = Ground(O.Pos, Big + 120.), Side = FVector(FMath::Cos(Clock * 1.4f), FMath::Sin(Clock * 1.4f), 0);
		constexpr int32 Bits = 24;
		FVector Was;
		for (int32 I = 0; I <= Bits; ++I)
		{
			const double U = 2. * PI * I / Bits;
			const FVector P = Mid + (Side * FMath::Cos(U) + FVector::UpVector * FMath::Sin(U)) * Big;
			const int32 Paint = (I / 3) % 2 ? Teal : White;
			Balls[Paint].Add(FTransform(FQuat::Identity, P, FVector(1.5)));
			if (I) Tubes[((I - 1) / 3) % 2 ? Teal : White].Add(FTransform(FRotationMatrix::MakeFromZ(P - Was).ToQuat(), (P + Was) * .5, FVector(1.5, 1.5, FVector::Dist(P, Was) * .01)));
			Was = P;
		}
		if (ATideCrew* Hands = Crew.Get(); Hands && Hands->Glitter())
		{
			const FLinearColor Light(.05f, .8f, .8f);
			// This far away towers hear it.
			Hands->Glitter()->Disc(Ground(O.Pos, 30.), Tide::Cheer::Reach * Tide::Cm, Light, .16f * Hasty);
			Hands->Glitter()->Disc(Ground(O.Pos, 45.), Big, Light, .5f * Hasty);
			if (bColumn) Hands->Glitter()->LightBeam(Mid + FVector(0, 0, Big), Mid + FVector(0, 0, Big + 3000), 200.f * Hasty, Light, 1.2f, .3f);
		}
	}
	for (int32 I = 0; I < Colors; ++I) { Balls[I].End(); Tubes[I].End(); }
}

#if !UE_BUILD_SHIPPING
/**
 * -TideRace=3, -TideRace=3-6 or -TideRace=all: a robot drives the real car over every course of that island, and the log says how long it took. With -TideShots=2 a picture every two seconds, in Saved/TideRace.
 *   <Tide> -game -TideRace=all -nullrhi -benchmark -FPS=60
 */
void ATideRace::Test(FTideBoard& B, float Dt)
{
	Try.Time += Dt;
	float Every = 0.f; FParse::Value(FCommandLine::Get(), TEXT("TideShots="), Every);
	const auto Shoot = [this](const TCHAR* Name) { FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("TideRace") / FString::Printf(TEXT("%s_%03d_%s.png"), *Try.Tag, Try.Shot++, Name), true, false); };
	Tide::Derby& R = B.Game.Race;
	static int32 Stage = 0;
	// Without a picture nobody draws the menus, and then the board stands still.
	if (!FApp::CanEverRender()) if (const ARoundController* Hand = Cast<ARoundController>(GetWorld()->GetFirstPlayerController()); Hand && Hand->Menu() && Stage != 0) B.Update(*Hand->Menu(), Dt);
	// The world is drawn only for the last moments before a picture, or a race takes a computer without a graphics card an hour.
	if (UGameViewportClient* View = GetWorld()->GetGameViewport(); View && Every > 0.f)
	{
		View->bDisableWorldRendering = Stage == 4 ? Try.Time < 2.6f : Stage == 2 ? Try.NextShot - Try.Time > .2f : Stage == 0 || Try.Time < 2.6f;
#if WITH_EDITOR
		if (!View->bDisableWorldRendering && GShaderCompilingManager) GShaderCompilingManager->FinishAllCompilation(); // no checkers in the picture
#endif
	}
	switch (Stage)
	{
	case 0:
		if (Try.Time < 2.f) return;
		{
			int32 Who = 0; FParse::Value(FCommandLine::Get(), TEXT("TideDriver="), Who);
			FTideBoard::bAll = true; B.Driver = FMath::Clamp(Who, 0, Tide::Heroes - 1);
			B.Begin(Try.Island, 1, 0, 77); B.Game.Coins = 100000;
			int32 Towers = 0; FParse::Value(FCommandLine::Get(), TEXT("TideTowers="), Towers);
			unsigned Dice = 5;
			for (int32 I = 0; I < 900 && B.Game.Built() < Towers; ++I) { Dice = Dice * 1664525u + 1013904223u; const Tide::Point P{ float(60 + (Dice >> 8) % 1380), float(130 + (Dice >> 20) % 840) }; if (B.Game.Ground(P) == Tide::Site::Clear) B.Game.Build(int((Dice >> 4) % Tide::Kinds), P); }
			Stage = 1; Try.Time = 0.f;
		}
		return;
	case 1:
		// -TideGround: how high the ground really is on every square of Tide::Terrain, next to what the courses are made for.
		if (FParse::Param(FCommandLine::Get(), TEXT("TideGround")))
		{
			if (Try.Time < .5f) return;
			const Tide::Terrain& T = Tide::TerrainOn(Try.Island);
			FString Out;
			for (int32 I = 0; I < T.W * T.H; ++I)
			{
				const Tide::Point P = T.Mid(I);
				const FVector High = Tide::Place(P, 9000.);
				FHitResult Hit; FCollisionQueryParams Ask; Ask.AddIgnoredActor(Buggy);
				const bool bHit = GetWorld()->LineTraceSingleByChannel(Hit, High, High - FVector(0, 0, 12000), ECC_Visibility, Ask);
				Out += FString::Printf(TEXT("%.0f,%.0f,%.2f,%.2f,%.2f,%d\n"), P.X, P.Y, T.High[I], Ground(P).Z * .01, bHit ? Hit.ImpactPoint.Z * .01 : -99., int32(T.Open[I]));
			}
			FFileHelper::SaveStringToFile(Out, *(FPaths::ProjectSavedDir() / TEXT("TideRace") / FString::Printf(TEXT("ground%d.csv"), Try.Island)));
			Stage = 0; Try.Time = 0.f;
			if (++Try.Island > Try.Last) { FPlatformMisc::RequestExit(false); Stage = 3; }
			return;
		}
		if (Try.Time < (Every > 0.f ? 3.f : 1.f)) return;
		if (Every > 0.f)
		{
			// The island, the sign that offers a race, and the three courses to choose from.
			static int32 Shown = 0;
			if (Shown == 0) { Shoot(TEXT("before")); B.Game.Kindle(true); Shown = 1; Try.Time = 2.4f; return; }
			if (Shown == 1) { Shoot(TEXT("sign")); B.bCourses = true; B.CoursesFor = 0; Shown = 2; Try.Time = 1.8f; return; }
			if (Shown == 2) { Shoot(TEXT("cards")); Shown = 3; Try.Time = 2.8f; return; }
			B.bCourses = false; Shown = 0;
		}
		else B.Game.Kindle(true);
		Stage = 2; Try.Time = Try.NextShot = 0.f;
		B.StartRace(Try.Course);
		return;
	case 2:
		if (Every > 0.f && Try.Time >= Try.NextShot) { Try.NextShot += Try.Time < 2.f || !R.Driving() ? Every * .15f : Every; Shoot(R.Now == Tide::Derby::Stage::Ready ? TEXT("down") : R.Driving() ? TEXT("drive") : TEXT("up")); }
		if (FParse::Param(FCommandLine::Get(), TEXT("TideTrace")) && Buggy && R.Driving())
		{
			FHitResult Hit; FCollisionQueryParams Not; Not.AddIgnoredActor(Buggy);
			FCollisionObjectQueryParams All(FCollisionObjectQueryParams::AllObjects);
			GetWorld()->LineTraceSingleByObjectType(Hit, Buggy->GetActorLocation(), Buggy->GetActorLocation() - FVector(0, 0, 900), All, Not);
			const UStaticMeshComponent* On = Cast<UStaticMeshComponent>(Hit.GetComponent());
			// What it has run into, when it suddenly stands.
			if (static float Said = 0.f; R.Clock > .8f && FMath::Abs(Buggy->GetState().ForwardSpeed) < 150.f && FMath::Abs(Said - Try.Time) > 1.f)
			{
				Said = Try.Time;
				TArray<FOverlapResult> Near_;
				GetWorld()->OverlapMultiByObjectType(Near_, Buggy->GetActorLocation() + FVector(0, 0, 40), FQuat::Identity, All, FCollisionShape::MakeSphere(230.f), Not);
				for (const FOverlapResult& O : Near_) if (const UPrimitiveComponent* C = O.GetComponent())
				{
					const UStaticMeshComponent* Mesh = Cast<UStaticMeshComponent>(C);
					UE_LOG(LogTemp, Display, TEXT("Tide stop: %s %d at %.0f %.0f: %s %s %s %d"), UTF8_TO_TCHAR(Tide::Islands[Try.Island].Name), Try.Course, B.Game.Race.Was.X, B.Game.Race.Was.Y, O.GetActor() ? *O.GetActor()->GetClass()->GetName() : TEXT("-"), *C->GetName(), Mesh && Mesh->GetStaticMesh() ? *Mesh->GetStaticMesh()->GetName() : TEXT("-"), int32(C->GetCollisionResponseToChannel(ECC_Pawn)));
				}
			}
			UE_LOG(LogTemp, Display, TEXT("Tide trace: %.2f gate %d at %.0f %.0f high %.0f speed %.1f gas %.1f turn %.2f over %.1f %s"), R.Clock, R.Next, B.Game.Race.Was.X, B.Game.Race.Was.Y, Buggy->GetActorLocation().Z, Buggy->GetState().ForwardSpeed * .01f, B.Held.Gas, B.Held.Turn, Hit.Distance * .01f, On && On->GetStaticMesh() ? *On->GetStaticMesh()->GetName() : TEXT("-"));
		}
		if (R.Driving() || Busy()) return;
		UE_LOG(LogTemp, Display, TEXT("Tide race: %s, %s: %.2f s, gold %.2f, x%.2f, %d gates, %.0f m, %s"), UTF8_TO_TCHAR(Tide::Islands[Try.Island].Name), UTF8_TO_TCHAR(R.Track.Name), R.Took, R.Par[0], R.Took / (R.Par[0] / Tide::Derby::Pars[0]), int32(R.Track.Gates.size()), R.Track.Length * .12f, R.Last == Tide::Medal::None ? TEXT("NO MEDAL") : R.Last == Tide::Medal::Gold ? TEXT("gold") : R.Last == Tide::Medal::Silver ? TEXT("silver") : TEXT("bronze"));
		Try.Time = 0.f; Stage = 1;
		// -TideRing: a wave begins, and a ring for the driver lights up in it.
		if (FParse::Param(FCommandLine::Get(), TEXT("TideRing")) && B.Game.Send()) { B.Game.Hoop.Wait = 0.f; Stage = 4; return; }
		if (FParse::Param(FCommandLine::Get(), TEXT("TideOne"))) { FPlatformMisc::RequestExit(false); Stage = 3; return; }
		if (++Try.Course >= Tide::CoursesEach) { Try.Course = 0; Stage = 0; if (++Try.Island > Try.Last) { FPlatformMisc::RequestExit(false); Stage = 3; } }
		return;
	case 4:
		if (Try.Time < 3.f) return;
		if (Try.Wait++ == 0) Shoot(TEXT("ring"));
		else if (Try.Wait > 20) { FPlatformMisc::RequestExit(false); Stage = 3; }
		return;
	}
}
#endif
