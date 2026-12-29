#include "RacePlane.h"
#include "RaceMoment.h"
#include "BuggyPawn.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceRival.h"
#include "RaceFeel.h"
#include "RaceTrack.h"
#include "TunePanel.h"

namespace RacePlaneFacts
{
	/** The race knows about a moving finish, and both the player's car and the rivals can be carried. */
#if defined(WB_RACE_PLANE) && defined(WB_MAP_TRICKS) && defined(WB_RIVAL_PLACE)
	static constexpr bool bCan = true;
#else
	static constexpr bool bCan = false;
#endif
	/** Seconds before the door closes that the screen says so, and after it that a race without you is over. */
	[[maybe_unused]] static constexpr float LastCall = 8.f, OverAfter = 3.f;
	/** The door hangs here, this long, and takes this many seconds. */
	static const FVector Hinge(1380., 0., 1570.);
	static constexpr float DoorLong = 1360.f, DoorSeconds = 1.4f;
	/** Whoever isn't in their seat after this many seconds is flown there. */
	static constexpr float GivesUp = 8.f;
	/** Nobody gets closer than this to where it waits before that is settled. */
	static constexpr float Settled = 40.f;

	/**
	 * With faster races the track is this much longer, and the plane as much bigger. RacePlaneRules.h keeps counting in the metres of the track as it was built.
	 * So a station or a place in the plane goes in through Built, and what comes out is multiplied by Big.
	 */
	static float Big() { return FRaceFeel::LongerNow; }
	static float Built(float Metres) { return Metres / Big(); }

	static ARaceDirector* DirectorOf(const UWorld* W)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		return M ? M->GetDirector() : nullptr;
	}
}

void URacePlaneStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	for (TActorIterator<ARaceTrack> It(&World); It; ++It) if (It->TrackName == "FinalBoardingCall") { World.SpawnActor<ARacePlane>(); return; }
}

ARacePlane* ARacePlane::Of(const UWorld* World)
{
	if (!World) return nullptr;
	TActorIterator<ARacePlane> It(World);
	return It ? *It : nullptr;
}

ARacePlane::ARacePlane()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
	RacePlane::Boxes([this](const RacePlane::FBox& B)
	{
		UBoxComponent* C = CreateDefaultSubobject<UBoxComponent>(*FString::Printf(TEXT("Part%d"), Boxes.Num()));
		C->SetupAttachment(RootComponent);
		C->SetMobility(EComponentMobility::Movable);
		C->SetBoxExtent(FVector(B.HalfX, B.HalfY, B.HalfZ) * 100.);
		C->SetRelativeLocationAndRotation(FVector(B.X, B.Y, B.Z) * 100., FRotator(FMath::RadiansToDegrees(B.Pitch), FMath::RadiansToDegrees(B.Yaw), 0));
		C->SetCollisionProfileName("BlockAll");
		C->SetCanEverAffectNavigation(false);
		if (B.Part == RacePlane::EPart::Unseen)
		{
			C->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
			C->SetCollisionResponseToAllChannels(ECR_Ignore);
			C->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
		}
		Boxes.Add(C);
	});
	Door = CreateDefaultSubobject<UStaticMeshComponent>("Door");
	Door->SetupAttachment(RootComponent);
	Door->SetMobility(EComponentMobility::Movable);
	Door->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

void ARacePlane::BeginPlay()
{
	Super::BeginPlay();
	Race = RacePlaneFacts::DirectorOf(GetWorld());
	if (Race) AddTickPrerequisiteActor(Race); // it decides who has finished, then the plane moves, and then everybody in it
	if (UStaticMesh* Cube = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Cube.Cube")).TryLoad())) Door->SetStaticMesh(Cube);
	if (UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/MI_Marine_enamel.MI_Marine_enamel")).TryLoad())) Door->SetMaterial(0, Paint);
	Door->SetRelativeScale3D(FVector(.2f, 12.f, RacePlaneFacts::DoorLong / 100.f) * RacePlaneFacts::Big());
	for (UBoxComponent* B : Boxes)
	{
		B->SetBoxExtent(B->GetUnscaledBoxExtent() * RacePlaneFacts::Big());
		B->SetRelativeLocation(B->GetRelativeLocation() * RacePlaneFacts::Big());
	}
	Door->SetVisibility(false);
}

// ---------------------------------------------------------------- what the race asks

float ARacePlane::LineFor(const ARaceDirector& Asks, const FRacer& X, float Track) const
{
#if defined(WB_RACE_PLANE)
	if (!bHere || Asks.GetRuns() != Run) return Track;
	// Once the door is shut, nobody else can finish; missed rivals still roll out past the line in RaceBrain.
	if (Now.IsShut()) return 1e9f;
	return Now.Tail * RacePlaneFacts::Big();
#else
	return Track;
#endif
}

bool ARacePlane::Carries(const FRacer& X) const { return FindSeat(X.Id) != nullptr; }

float ARacePlane::LaneFor(const FRacer& X, float Lane) const
{
	if (!bHere || Now.IsShut() || RacePlaneFacts::Built(X.Spot.S) > Now.Tail || Now.Tail - RacePlaneFacts::Built(X.Spot.S) > 70.f) return Lane;
	return FMath::Clamp(Lane * .5f, -5.f, 5.f);
}

float ARacePlane::HurryFor(const FRacer& X, float Spare, float From)
{
	const float Need = bHere && !X.bFinished ? Now.SpeedFor(RacePlaneFacts::Built(X.Spot.S), Spare, Numbers) * RacePlaneFacts::Big() : 0.f, Can = X.CarTop * X.Keeps;
	// Out of reach is out of reach: then it drives on as in any race. A little more than the car can do is worth a try.
	if (Need <= 0.f || Need > Can * 1.15f) Hurries.Remove(X.Id);
	else if (Need >= Can * From) Hurries.Add(X.Id);
	return Hurries.Contains(X.Id) ? FMath::Min(Need, Can * 1.05f) : 0.f;
}

FBuggyInput ARacePlane::Settle(const FRacer& X) const
{
	FBuggyInput In;
	const FSeat* S = FindSeat(X.Id);
	if (!S || S->bFixed || S->Glide >= 0.f) return In;
	const FVector P = Frame.InverseTransformPosition(X.Pos) * (.01 / RacePlaneFacts::Big()), Nose = Frame.InverseTransformVectorNoScale(X.Actor()->GetActorForwardVector());
	const float Left = RacePlane::SeatX(S->Number) - (float)P.X;
	const FVector To(FMath::Clamp(Left, 4.f, 10.f), RacePlane::SeatY(S->Number) - P.Y, 0);
	In.Steer = FMath::Clamp(FMath::FindDeltaAngleDegrees(Nose.Rotation().Yaw, To.Rotation().Yaw) / 20.f, -.6f, .6f);
	// How fast it is counts against the plane, not against the runway.
	const float Along = float((X.Vel - Speed) | Frame.GetUnitAxis(EAxis::X)) * .01f, Most = FMath::Sqrt(FMath::Max(Left, 0.f) * 11.f);
	In.Throttle = Along > Most ? -.8f : Left > 1.f && Along < FMath::Min(Most, 8.f) - .5f ? 1.f : 0.f;
	return In;
}

// ---------------------------------------------------------------- the frame

void ARacePlane::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Race)
	{
		Race = RacePlaneFacts::DirectorOf(GetWorld());
		if (Race) AddTickPrerequisiteActor(Race);
	}
	const ARaceTrack* T = Race ? Race->GetTrack() : nullptr;
	if (!T || !Race->GetRacers().Num()) return;
	Dt = FMath::Min(Dt, .05f); // as the race itself
#if defined(WB_RACE_PLANE)
	if (Run != Race->GetRuns()) { Rewind(); FRaceMoment::RestorePlane(*this); }
#else
	if (Run < 0) Rewind();
#endif
	ChooseEnd();
	SeatNewcomers();

	const ERacePhase Phase = Race->GetPhase();
	if (bHere && !Now.IsRolling() && Phase == ERacePhase::Race && Race->GetRacers().ContainsByPredicate([](const FRacer& X) { return RacePlaneFacts::Built(X.Spot.S) >= RacePlane::Call; })) Now.Rolling = 0.f;
	const bool bWasShut = Now.IsShut();
#if defined(WB_RACE_PLANE)
	const bool bWasRolling = Now.Rolling > 0.f;
#endif
	Now.Step(Dt, Numbers);
#if defined(WB_RACE_PLANE)
	const FRacer* Me = Race->GetPlayer();
	if (Phase == ERacePhase::Race && (!Me || !Me->bFinished))
	{
		if (Me)
		{
			if (!bWasRolling && Now.IsRolling()) Race->Shout(TEXT("FINAL BOARDING CALL!"), TEXT("Your plane is rolling. Catch it"));
			if (!bWarned && Now.IsRolling() && !Now.IsShut() && Numbers.Door - Now.Rolling < RacePlaneFacts::LastCall) { bWarned = true; Race->Shout(TEXT("LAST CALL!"), TEXT("The door closes")); }
			if (!bWasShut && Now.IsShut()) Race->Shout(TEXT("TOO LATE!"), TEXT("There goes your plane"));
		}
		if (Now.Away > RacePlaneFacts::OverAfter) Race->EndMissed();
	}
#endif
	if (!bWasShut && Now.IsShut()) Solid(false);

	const FTransform Next = FrameAt(Now.Tail, Now.High, Now.Climb, Now.Speed);
	const bool bJump = FVector::Dist(Next.GetLocation(), Frame.GetLocation()) > 1000.;
	const bool bMoves = !Next.Equals(Frame, .001);
	Frame = Next;
	const float Cm = 100.f * RacePlaneFacts::Big();
	Speed = (T->At(RacePlane::Call * RacePlaneFacts::Big() + 10.f) - T->At(RacePlane::Call * RacePlaneFacts::Big())).GetSafeNormal2D() * (Now.Speed * Cm) + FVector(0, 0, Now.Climb * Cm);
	if (bMoves)
	{
		const ETeleportType How = bJump ? ETeleportType::TeleportPhysics : ETeleportType::None;
		SetActorTransform(Frame, false, nullptr, How);
		for (const TPair<TWeakObjectPtr<AStaticMeshActor>, FTransform>& L : Look) if (L.Key.IsValid()) L.Key->SetActorTransform(L.Value * Frame, false, nullptr, How);
	}
	if (Now.IsShut() && DoorDown < 1.f)
	{
		DoorDown = FMath::Min(DoorDown + Dt / RacePlaneFacts::DoorSeconds, 1.f);
		const float Open = FMath::Lerp(100.f, 0.f, RacePlane::Smooth(DoorDown)), A = FMath::DegreesToRadians(Open);
		Door->SetRelativeLocationAndRotation((RacePlaneFacts::Hinge - FVector(FMath::Sin(A), 0, FMath::Cos(A)) * (RacePlaneFacts::DoorLong * .5f)) * RacePlaneFacts::Big(), FRotator(-Open, 0, 0));
		Door->SetVisibility(true);
	}
	MovePassengers(Dt);
}

FTransform ARacePlane::FrameAt(float Tail, float High, float Climb, float Fast) const
{
	const ARaceTrack& T = *Race->GetTrack();
	const float Call = RacePlane::Call * RacePlaneFacts::Big(), Cm = 100.f * RacePlaneFacts::Big();
	const FVector From = T.At(Call), Way = (T.At(Call + 10.f) - From).GetSafeNormal2D();
	const float Up = FMath::Min(FMath::RadiansToDegrees(FMath::Atan2(Climb, FMath::Max(Fast, 1.f))), 14.f);
	return FTransform(FRotator(Up, Way.Rotation().Yaw, 0), From + Way * ((Tail - RacePlane::Call) * Cm) + FVector(0, 0, High * Cm));
}

void ARacePlane::Rewind()
{
	const ARaceTrack& T = *Race->GetTrack();
#if defined(WB_RACE_PLANE)
	Run = Race->GetRuns();
#else
	Run = 0;
#endif
	if (Look.IsEmpty())
	{
		// The import puts whatever moves into the list of the dropping bridges, sorted by name. The plane's two halves come after those.
		const FTransform Parked = FrameAt(RacePlane::Length + RacePlane::ParkedAfter, 0.f, 0.f, 0.f);
		for (int32 i = T.Bridges.Num(); i < T.Spans.Num(); ++i) if (AStaticMeshActor* A = T.Spans[i]) Look.Add({ A, A->GetActorTransform().GetRelativeTransform(Parked) });
		if (Look.IsEmpty()) UE_LOG(LogTemp, Warning, TEXT("Race: Flight 10 isn't in the list of things that move, so it stays where it is. Import the race again"));
		for (const FRacer& X : Race->GetRacers()) if (X.Car) X.Car->AddTickPrerequisiteActor(this); // or its camera would be a frame behind the plane
	}
	Now = RacePlane::FState();
	Taken.Reset();
	Hurries.Reset();
	bWarned = false;
	DoorDown = 0.f;
	Door->SetVisibility(false);
	Solid(true);
	bHere = false;
	Now.Tail = -1.f; // not chosen yet
}

void ARacePlane::ChooseEnd()
{
	if (Now.IsRolling()) return;
	float Lead = -1e9f;
	for (const FRacer& X : Race->GetRacers()) Lead = FMath::Max(Lead, RacePlaneFacts::Built(X.Spot.S));
	if (Now.Tail >= 0.f && Lead > RacePlane::Call - RacePlaneFacts::Settled) return; // too late to move it, somebody would notice
	const float Waits = RacePlane::Call + Numbers.Head;
	bHere = bRolls && RacePlaneFacts::bCan && Look.Num() && Lead < Waits;
	Now.Tail = bHere ? Waits : RacePlane::Length + RacePlane::ParkedAfter;
}

void ARacePlane::Solid(bool bOn)
{
	// Once it leaves nobody may hang on to it from outside. The floor of the hold still counts for wheels, so the cars in there don't stretch their legs, and the walls for the camera.
	int32 i = 0;
	RacePlane::Boxes([&](const RacePlane::FBox& B)
	{
		UBoxComponent* C = Boxes[i++];
		if (B.Part == RacePlane::EPart::Unseen) return;
		C->SetCollisionEnabled(bOn ? ECollisionEnabled::QueryAndPhysics : B.Part == RacePlane::EPart::Slope ? ECollisionEnabled::NoCollision : ECollisionEnabled::QueryOnly);
		if (B.Part == RacePlane::EPart::Wall) C->SetCollisionResponseToChannel(ECC_Vehicle, bOn ? ECR_Block : ECR_Ignore);
	});
}

// ---------------------------------------------------------------- who is on board

void ARacePlane::SeatNewcomers()
{
	for (const FRacer& X : Race->GetRacers())
	{
		while (Rest.Num() <= X.Id) { Rest.Add(80.f); Carried.Add(false); }
		if (!X.bFinished)
		{
			// How high it stands on its wheels, for a seat it can't roll to by itself.
			if (X.Spot.Cut < 0 && X.State().GroundedWheels >= 4) Rest[X.Id] = FMath::Clamp(FMath::Lerp(Rest[X.Id], X.Spot.Above * 100.f, .05f), 30.f, 200.f);
			continue;
		}
		if (!bHere || Now.IsShut() || !Now.IsRolling() || FindSeat(X.Id)) continue;
		FSeat& S = Taken.AddDefaulted_GetRef();
		S.Id = X.Id;
		S.Number = Taken.Num() - 1;
	}

	// Seen from the plane as it is before it moves on, because that's where the last step of the physics left everybody.
	for (FSeat& S : Taken)
	{
		if (S.bFixed || S.Glide >= 0.f) continue;
		const FRacer& X = Race->GetRacers()[S.Id];
		const float Dt = FMath::Min(GetWorld()->GetDeltaSeconds(), .05f);
		const FTransform Is = X.Actor()->GetActorTransform().GetRelativeTransform(Frame);
		const FVector P = Is.GetLocation() * (.01 / RacePlaneFacts::Big());
		const float Behind = (float)P.X;
		S.Age += Dt;
		const bool bSits = FVector::Dist2D(P, FVector(RacePlane::SeatX(S.Number), RacePlane::SeatY(S.Number), 0)) < 1.5 && (X.Vel - Speed).Size() < 90.;
		S.Still = bSits ? S.Still + Dt : 0.f;
		if (S.Still > .25f) { S.bFixed = true; S.Place = Is; continue; }
		const bool bBeside = Behind > .8f && (FMath::Abs(P.Y) > RacePlane::HalfAt(Behind) + .7f || P.Z < RacePlane::FloorAt(Behind) + .1f || Behind > RacePlane::Hold);
		S.Lost = bBeside ? S.Lost + Dt : 0.f;
		if (S.Lost > .3f || S.Age > RacePlaneFacts::GivesUp || Now.IsShut()) { S.Glide = 0.f; S.From = Is; }
	}
}

void ARacePlane::MovePassengers(float Dt)
{
	for (FSeat& S : Taken)
	{
		const FRacer& X = Race->GetRacers()[S.Id];
		if (S.Glide >= 0.f && !S.bFixed)
		{
			const FTransform Seat(FQuat::Identity, FVector(RacePlane::SeatX(S.Number), RacePlane::SeatY(S.Number), RacePlane::Floor) * 100. * RacePlaneFacts::Big() + FVector(0, 0, Rest[S.Id]));
			const FVector A = S.From.GetLocation(), B = Seat.GetLocation(), In = A / RacePlaneFacts::Big();
			// From outside it flies in a bow through the door. Somebody who is in already only hops over.
			const bool bInside = In.X > RacePlane::Ramp * 50. && FMath::Abs(In.Y) < RacePlane::Half * 100. && In.X < RacePlane::Hold * 100. && In.Z > RacePlane::Floor * 50.;
			const FVector Bow = bInside ? (A + B) * .5 + FVector(0, 0, 150) : FVector(-600, 0, 800) * RacePlaneFacts::Big();
			S.Glide += Dt / (bInside ? .5f : 1.1f);
			if (S.Glide >= 1.f) { S.bFixed = true; S.Place = Seat; }
			else
			{
				const float K = RacePlane::Smooth(S.Glide);
				S.Place = FTransform(FQuat::Slerp(S.From.GetRotation(), FQuat::Identity, K), A * FMath::Square(1.f - K) + Bow * (2.f * K * (1.f - K)) + B * FMath::Square(K));
			}
		}
		if (!S.bFixed && S.Glide < 0.f) continue;
		const FTransform To = S.Place * Frame;
		AActor* A = X.Actor();
		A->SetActorLocationAndRotation(To.GetLocation(), To.GetRotation(), false, nullptr, ETeleportType::TeleportPhysics);
		if (UPrimitiveComponent* Hull = Cast<UPrimitiveComponent>(A->GetRootComponent())) { Hull->SetPhysicsLinearVelocity(Speed); Hull->SetPhysicsAngularVelocityInRadians(FVector::ZeroVector); }
	}
#if defined(WB_MAP_TRICKS) && defined(WB_RIVAL_PLACE)
	for (const FRacer& X : Race->GetRacers())
	{
		const bool bOn = Carries(X);
		if (!bOn && !Carried[X.Id]) continue;
		FMapForces Is;
		if (bOn) Is.Carry = Speed; // the wheels only know the plane, as on a belt
		Carried[X.Id] = bOn;
		if (X.Rival) X.Rival->SetPlace(Is); else if (X.Car) X.Car->SetPlace(Is);
	}
#endif
}

// ---------------------------------------------------------------- the F1 menu

void ARacePlane::StartNow() { if (bHere && !Now.IsRolling() && Race && Race->GetPhase() == ERacePhase::Race) Now.Rolling = 0.f; }

void ARacePlane::RaceFromHere() { if (Race) Race->StartFrom(RacePlane::Call * RacePlaneFacts::Big() - 27.f); }

FString ARacePlane::Says() const
{
	if (!bHere) return TEXT("stands behind the line");
	if (!Now.IsRolling()) return TEXT("waits");
	return Now.IsShut() ? FString(TEXT("is gone")) : FString::Printf(TEXT("door closes in %.0f s"), FMath::Max(Numbers.Door - Now.Rolling, 0.f));
}

#if defined(WB_RACE_PLANE) && defined(WB_MAP_TRICKS) && defined(WB_RIVAL_PLACE)
static FTunePageMaker RacePlanePage(TEXT("Final Boarding Call"), 38, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const auto Line = [&P](const TCHAR* Text, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits, float& Value)
	{
		float* V = &Value;
		const double Starts = Value;
		P.Number(Text, Unit, Key, Step, Least, Most, Digits, [V] { return double(*V); }, [V](double New) { *V = float(New); }).Starts(Starts).EveryCar();
	};
	RacePlane::FNumbers& N = ARacePlane::Numbers;
	N = RacePlane::FNumbers();
	P.Switch(TEXT("The plane rolls away"), "PlaneRolls", [] { return ARacePlane::bRolls; }, [](bool b) { ARacePlane::bRolls = b; }).Starts(1).EveryCar();
	P.Action(TEXT("Race from just before the runway"), [Me] { if (ARacePlane* A = ARacePlane::Of(Me->World())) A->RaceFromHere(); });
	P.Action(TEXT("Start the plane now"), [Me] { if (ARacePlane* A = ARacePlane::Of(Me->World())) A->StartNow(); }, [Me] { const ARacePlane* A = ARacePlane::Of(Me->World()); return A ? A->Says() : FString(); });
	Line(TEXT("How fast it rolls"), TEXT("m/s"), "PlaneRoll", .5, 0, 20, 1, N.Roll);
	Line(TEXT("How quickly it gets there"), TEXT("m/s²"), "PlaneGo", .5, .5, 10, 1, N.Go);
	Line(TEXT("Its head start"), TEXT("m"), "PlaneHead", 10, 40, 250, 0, N.Head);
	Line(TEXT("Door closes after"), TEXT("s"), "PlaneDoor", 1, 5, 90, 1, N.Door);
	Line(TEXT("How hard it takes off"), TEXT("m/s²"), "PlaneLift", .5, 1, 12, 1, N.Lift);
	const auto Rule = [&P](const TCHAR* Text, const TCHAR* Unit, FName Which, double Step, double Least, double Most, int32 Digits, double Times)
	{
		P.Number(Text, Unit, *(TEXT("Race") + Which.ToString()), Step, Least, Most, Digits, [Which, Times] { return FRaceData::Get().Rule(Which) * Times; }, [Which, Times](double New) { FRaceData::Get().TryRule(Which, float(New / Times)); })
			.Starts(FRaceData::Get().PlainRule(Which) * Times).EveryCar();
	};
	Rule(TEXT("Rivals stop waiting for you and go for the door when that takes this much of their car"), TEXT("%"), "PlaneHurry", 5, 50, 110, 0, 100);
	Rule(TEXT("They get there this long before it closes. Below 0 they never stop waiting"), TEXT("s"), "PlaneSpare", .5, -.5, 10, 1, 1);
}, [](UWorld* W) { return ARacePlane::Of(W) != nullptr; });
#endif
