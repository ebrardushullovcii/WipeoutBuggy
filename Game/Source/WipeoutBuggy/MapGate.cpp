#include "MapGate.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "MapActors.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace MapGate
{
	/** How far it goes up, in cm, and how long that takes. The number is from the coast's README. */
	constexpr double High = 620.;
	constexpr float Seconds = 2.4f;

	static FTunePageMaker Page(TEXT("Race gate"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("The gate to the race opens when you win the map"), "GateOpens", [] { return UMapGate::bOpens; }, [](bool b) { UMapGate::bOpens = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Open or close it now"),
			[Me] { if (UMapGate* G = UMapGate::Get(Me->World())) G->Toggle(); },
			[Me] { const UMapGate* G = UMapGate::Get(Me->World()); return FString(G && G->IsOpen() ? TEXT("open") : TEXT("shut")); });
	}, [](UWorld* W) { return UMapGate::Get(W) != nullptr; });
}

UMapGate* UMapGate::Get(const UWorld* World)
{
	UMapGate* G = World ? World->GetSubsystem<UMapGate>() : nullptr;
	return G && G->Bar.IsValid() ? G : nullptr;
}

void UMapGate::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	// Races arrive through these three. Their barrier hangs open in the map already.
	const auto Name = ADriveMap::NameOf(&World);
	if (Name == "Ship" || Name == "Dam" || Name == "Moon") return;
	for (TActorIterator<AStaticMeshActor> It(&World); It; ++It)
	{
		const UStaticMeshComponent* C = It->GetStaticMeshComponent();
		if (!C || C->Mobility != EComponentMobility::Movable || !C->GetStaticMesh() || !C->GetStaticMesh()->GetName().StartsWith(TEXT("LOCK"))) continue;
		Bar = *It; Shut = It->GetActorLocation(); Up = It->GetActorUpVector();
		return;
	}
}

bool UMapGate::ShouldOpen() const
{
	if (bByHand.IsSet()) return bByHand.GetValue();
	return bOpens && bEarned;
}

void UMapGate::Tick(float Dt)
{
	Super::Tick(Dt);
	const ARoundGame* R = Round.Get();
	AStaticMeshActor* Gate = Bar.Get();
	if (!Gate) return;
	if (!R)
	{
		// The round comes a moment after the map. The free drive has none, so look only now and then.
		if ((Search -= Dt) > 0.f) return;
		Search = 1.f;
		if (TActorIterator<ARoundGame> It(GetWorld()); It) Round = *It;
		return;
	}
	const bool bWon = R->GetPhase() == ERoundPhase::Won || R->IsEndless();
	if (bWon != bEarned) { bEarned = bWon; bByHand.Reset(); }
	if (const bool bTo = ShouldOpen(); bTo != bOpen)
	{
		bOpen = bTo;
		UE_LOG(LogTemp, Display, TEXT("Race gate: %s"), bOpen ? TEXT("up") : TEXT("down"));
		// Nobody bumps into it while it moves, and nobody lands on it once it hangs up there.
		Gate->SetActorEnableCollision(!bOpen);
		if (bOpen && R->Fx()) R->Fx()->Confetti(Gate->GetStaticMeshComponent()->Bounds.Origin, 60);
	}
	const float To = bOpen ? 1.f : 0.f;
	if (Share == To) return;
	Share = FMath::FInterpConstantTo(Share, To, Dt, 1.f / MapGate::Seconds);
	Gate->SetActorLocation(Shut + Up * MapGate::High * FMath::InterpEaseInOut(0.f, 1.f, Share, 2.f));
}
