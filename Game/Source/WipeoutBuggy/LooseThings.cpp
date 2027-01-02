#include "LooseThings.h"
#include "PhonePace.h"
#include "PhoneRealCpu.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "HAL/IConsoleManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

namespace
{
	/** In seconds and centimetres. */
	constexpr float LookEvery = 0.25f, RollsFor = 6.f, HitBy = 150.f, StandsBelow = 15.f, TurnsBelow = 20.f, HangsFrom = 5.f;
}

void ULooseThings::FThing::Slow(UStaticMeshComponent& M, bool bSlow)
{
	if (bSlow == bSlowed) return;
	bSlowed = bSlow;
	M.SetLinearDamping(bSlow ? 1.5f : Linear);
	M.SetAngularDamping(bSlow ? 4.f : Angular);
}

void ULooseThings::FThing::Sleep(UStaticMeshComponent& M)
{
	Slow(M, false);
	M.PutAllRigidBodiesToSleep();
	Since = Speed = 0.f; Calm = 0;
}

bool ULooseThings::Stands(UStaticMeshComponent& M)
{
	// Its own shape, a little lower: what stands on the ground, in it or on something else touches at once.
	TArray<FHitResult> Hits;
	const FVector At = M.GetComponentLocation();
	return M.GetWorld()->ComponentSweepMulti(Hits, &M, At, At - FVector(0., 0., HangsFrom), M.GetComponentQuat(), FComponentQueryParams(SCENE_QUERY_STAT(LooseStands), M.GetOwner()));
}

void ULooseThings::Settle(FThing& T, UStaticMeshComponent& M)
{
	// What hangs in the air falls first, and Tick lets it rest once it lies.
	if (bFall && !Stands(M)) M.WakeAllRigidBodies(); else T.Sleep(M);
}

void ULooseThings::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	static const bool bAsked = FParse::Bool(FCommandLine::Get(), TEXT("LooseRest="), bRest) | FParse::Bool(FCommandLine::Get(), TEXT("LooseFall="), bFall) | FParse::Bool(FCommandLine::Get(), TEXT("PhysicsNoWait="), bNoWait); // for tests that compare
	Refresh();
	Things.Reset();
	for (TActorIterator<AStaticMeshActor> It(&World); It; ++It)
		if (UStaticMeshComponent* M = It->GetStaticMeshComponent(); M && M->IsSimulatingPhysics())
		{
			FThing& T = Things.AddDefaulted_GetRef();
			T.Mesh = M; T.Linear = M->GetLinearDamping(); T.Angular = M->GetAngularDamping();
			if (bRest) Settle(T, *M);
		}
}

void ULooseThings::Tick(float Dt)
{
	Super::Tick(Dt);
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	Clock += Dt;
	if (!bRest || Clock < LookEvery) return;
	const float Passed = Clock;
	Clock = 0.f;
	const bool bLeanSleep = FPhoneRealCpu::RaceLooseSleep();
	const APawn* Car = bLeanSleep ? UGameplayStatics::GetPlayerPawn(GetWorld(), 0) : nullptr;
	const FVector CarAt = Car ? Car->GetActorLocation() : FVector::ZeroVector;
	const double SleepFarSq = FMath::Square(5500.0);
	const float RollLimit = bLeanSleep ? 2.0f : RollsFor;
	for (FThing& T : Things)
	{
		UStaticMeshComponent* M = T.Mesh.Get();
		if (!M || !M->IsSimulatingPhysics()) continue;
		if (!M->IsAnyRigidBodyAwake()) { T.Slow(*M, false); T.Since = T.Speed = 0.f; T.Calm = 0; continue; }
		const FVector Vel = M->GetPhysicsLinearVelocity();
		const float Speed = Vel.Size();
		if (bLeanSleep && Car && FVector::DistSquared(CarAt, M->GetComponentLocation()) > SleepFarSq)
		{
			// Never freeze a flying prop in mid-air: only sleep once it stands on the ground and isn't dropping fast.
			if (Stands(*M))
			{
				if (FMath::Abs(Vel.Z) < StandsBelow) { T.Sleep(*M); continue; }
				T.Slow(*M, true);
			}
			continue;
		}
		if (Speed > T.Speed + HitBy) { T.Since = 0.f; T.Slow(*M, false); }
		T.Speed = Speed;
		T.Since += Passed;
		// Twice in a row, or it could be the top of a flight. Under bLeanSleep, one calm check is enough only if standing on ground.
		T.Calm = Speed < StandsBelow && M->GetPhysicsAngularVelocityInDegrees().Size() < TurnsBelow ? T.Calm + 1 : 0;
		if (T.Calm >= 2 || (bLeanSleep && T.Calm >= 1 && Stands(*M))) T.Sleep(*M);
		else if (T.Since > RollLimit) T.Slow(*M, true); // a barrel on a slope would never stop
	}
}

int32 ULooseThings::Awake() const
{
	int32 N = 0;
	for (const FThing& T : Things) if (const UStaticMeshComponent* M = T.Mesh.Get()) N += M->IsSimulatingPhysics() && const_cast<UStaticMeshComponent*>(M)->IsAnyRigidBodyAwake();
	return N;
}

void ULooseThings::Rest(UWorld* World)
{
	if (ULooseThings* Me = World && bRest ? World->GetSubsystem<ULooseThings>() : nullptr)
		for (FThing& T : Me->Things) if (UStaticMeshComponent* M = T.Mesh.Get(); M && M->IsSimulatingPhysics()) Settle(T, *M);
}

void ULooseThings::Refresh()
{
	// Tests with a fixed step run faster than real time and have to come out the same every time, so they wait unless they ask not to.
	static bool bForce = false;
	static const bool bAsked = FParse::Bool(FCommandLine::Get(), TEXT("PhysicsNoWait="), bForce);
	const bool bWait = !bNoWait || (FApp::UseFixedTimeStep() && !bForce);
	if (IConsoleVariable* Mode = IConsoleManager::Get().FindConsoleVariable(TEXT("p.AsyncPhysicsBlockMode"))) Mode->Set(bWait ? 0 : 2, ECVF_SetByCode);
	// Without waiting, the engine drops steps when more than this are still to do. A picture of 50 ms needs six, so the car keeps its speed.
	if (IConsoleVariable* Most = IConsoleManager::Get().FindConsoleVariable(TEXT("p.MaxPhysicsStepsPerGameTick"))) Most->Set(10, ECVF_SetByCode);
}
