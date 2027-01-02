#include "MapGate.h"
#include "PhoneSleep.h"
#include "GameSettings.h"
#include "MenuScreens.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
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
	/** The race is on offer this close to the gate, in cm, and this many seconds longer, so nobody has to stop there to read the sign. */
	constexpr double Near = 3000.;
	constexpr float Lasts = 7.f;

	static FTunePageMaker Page(TEXT("Race gate"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("The gate to the race opens when you win the map"), "GateOpens", [] { return UMapGate::bOpens; }, [](bool b) { UMapGate::bOpens = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Open or close it now"),
			[Me] { if (UMapGate* G = UMapGate::Get(Me->World())) G->Toggle(); },
			[Me] { const UMapGate* G = UMapGate::Get(Me->World()); return FString(G && !G->Moves() ? TEXT("always open here") : G && G->IsOpen() ? TEXT("open") : TEXT("shut")); });
		P.Switch(TEXT("A sign at the open gate offers the race, between waves"), "GateOffers", [] { return UMapGate::bOffers; }, [](bool b) { UMapGate::bOffers = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Show that sign now"), [Me]
		{
			UMapGate* G = UMapGate::Get(Me->World());
			if (!G) return;
			G->OfferNow();
			if (!G->Offers()) Me->Say(UMapGate::bOffers ? TEXT("Only between waves") : TEXT("The sign is switched off"));
		}, []
		{
			const auto Key = [](FKey K) { return K.IsValid() ? FGameSettings::Label(K) : FString(TEXT("no free button")); };
			return Key(SMenuScreens::RaceKey(false)) + TEXT(" / ") + Key(SMenuScreens::RaceKey(true));
		});
		P.Switch(TEXT("Arrows at the screen's edge make room for that sign"), "GateArrows", [] { return UMapGate::bArrowsMakeRoom; }, [](bool b) { UMapGate::bArrowsMakeRoom = b; }).Starts(1).EveryCar();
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
	const FName Name = ADriveMap::NameOf(&World);
	bMoves = Name != "Ship" && Name != "Dam" && Name != "Moon";
	for (TActorIterator<AStaticMeshActor> It(&World); It; ++It)
	{
		const UStaticMeshComponent* C = It->GetStaticMeshComponent();
		if (!C || C->Mobility != EComponentMobility::Movable || !C->GetStaticMesh() || !C->GetStaticMesh()->GetName().StartsWith(TEXT("LOCK"))) continue;
		Bar = *It; Shut = It->GetActorLocation(); Up = It->GetActorUpVector();
		// Some maps have built its place into the model, so the model's middle says where the gate is.
		Middle = C->GetComponentTransform().TransformPosition(C->GetStaticMesh()->GetBoundingBox().GetCenter());
		return;
	}
}

void UMapGate::OfferNow() { Left = MapGate::Lasts; }

bool UMapGate::Offers() const
{
	// Never in a wave: whoever comes by here then is fighting.
	const ARoundGame* R = Round.Get();
	return bOffers && Left > 0.f && R && R->GetPhase() == ERoundPhase::Ready && !R->IsBuilding() && !R->IsPicking() && !R->bQuiet;
}

bool UMapGate::ShouldOpen() const
{
	if (!bMoves) return false;
	if (bByHand.IsSet()) return bByHand.GetValue();
	return bOpens && bEarned;
}

void UMapGate::Tick(float Dt)
{
	Super::Tick(Dt);
	const ARoundGame* R = Round.Get();
	AStaticMeshActor* Gate = Bar.Get();
	if (!Gate) return;
	if (FPhoneSleep::SleepIdle() && R && !bEarned && !bOpen && !bByHand.IsSet() && Share == 0.f && Left <= 0.f && SignIn <= 0.f)
	{
		SleepAccum += Dt;
		if (SleepAccum < 0.5f) return; // 2 Hz until the map is won or opened by hand
		Dt = SleepAccum;
		SleepAccum = 0.f;
	}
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
		if (R->Crowd()) R->Crowd()->MarkWorldStaticDirty();
		if (bOpen && R->Fx()) R->Fx()->Confetti(Gate->GetStaticMeshComponent()->Bounds.Origin, 60);
	}
	// A gate that was opened by hand counts too, so it can be tried without a win.
	const FVector Off = R->Car() && (bMoves ? bOpen : bEarned) ? R->Car()->GetActorLocation() - Middle : FVector(UE_BIG_NUMBER);
	// Where the barrier hangs open, it is up to 18 m above the road.
	if (Off.SizeSquared2D() < FMath::Square(MapGate::Near) && FMath::Abs(Off.Z) < 2500.) Left = MapGate::Lasts;
	else Left = FMath::Max(Left - Dt, 0.f);
	SignIn = FMath::FInterpConstantTo(SignIn, Offers() ? 1.f : 0.f, Dt, 5.f);
	const float To = bOpen ? 1.f : 0.f;
	if (Share == To) return;
	Share = FMath::FInterpConstantTo(Share, To, Dt, 1.f / MapGate::Seconds);
	Gate->SetActorLocation(Shut + Up * MapGate::High * FMath::InterpEaseInOut(0.f, 1.f, Share, 2.f));
}
