#include "RaceCartWheel.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Finds.h"
#include "GameData.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RaceDirector.h"
#include "RaceFeel.h"
#include "RaceSound.h"
#include "RaceTrack.h"
#include "RoadMap.h"

static const FName LostWheel("Find_Lost_wheel"), Slip("Find_Receipt"), Cart("ShoppingCart");

ARaceCartWheel::ARaceCartWheel()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>(TEXT("Root"));
}

ARaceCartWheel* ARaceCartWheel::Get(const UWorld* World)
{
	if (World) for (TActorIterator<ARaceCartWheel> It(World); It; ++It) if (It->Number) return *It;
	return nullptr;
}

void ARaceCartWheel::Begin(ARaceDirector* Race)
{
	if (!Race || !Race->GetTrack()) return;
	ARaceCartWheel* W = Race->GetWorld()->SpawnActor<ARaceCartWheel>();
	W->Race = Race;
	W->AddTickPrerequisiteActor(Race);
	W->Art.Setup(W);
	for (const FDataRow& R : FGameData::Get().Table("find_spots").Rows)
		if (R.Name("Map") == Race->GetTrack()->TrackName && R.Name("Kind") == "CartWheel") { W->Number = R.Int("Number"); W->Place(FVector2f(FVector2D(FRaceFeel::Place(FVector(FVector2D(ToGame(R.Num("X"), R.Num("Y"))), 0.)))), -R.Num("Heading")); break; }
	// Both are small. They are made before the start, so nothing has to load while somebody drives.
	if (W->Number) W->Art.Prewarm(LostWheel);
	if (const FRacer* Me = Race->GetPlayer(); Me && Me->Car && Me->Car->Model().Name == Cart) W->Art.Prewarm(Slip);
	W->bGoThere = FParse::Param(FCommandLine::Get(), TEXT("RaceCartWheel"));
}

void ARaceCartWheel::Place(const FVector2f& Map, float Turn)
{
	// The table has no height, and a shortcut can run above other roads. So it's the height of the closest shortcut, or else of the road.
	const ARaceTrack& T = *Race->GetTrack();
	At = FVector(Map.X, Map.Y, 0); Yaw = Turn;
	float Best = 25.f * 100.f;
	for (int32 c = 0; c < T.Cuts.Num(); ++c)
		for (float S = 0.f; S < T.Cuts[c].Length; S += 1.f)
			if (const FVector P = T.At(S, 0.f, c); FVector::Dist2D(P, At) < Best) { Best = FVector::Dist2D(P, At); Cut = c; CutS = S; At.Z = P.Z; }
	if (Cut < 0) At.Z = T.At(T.Find(At).S).Z;
	// What you can see there may lie a little above or below the driving line.
	FHitResult Hit;
	if (GetWorld()->LineTraceSingleByObjectType(Hit, At + FVector(0, 0, 250), At - FVector(0, 0, 250), FCollisionObjectQueryParams(ECC_WorldStatic))) At.Z = Hit.ImpactPoint.Z;
	UE_LOG(LogTemp, Display, TEXT("Find: CartWheel %d at %.1f, %.1f, height %.2f, on shortcut %d at %.0f m"), Number, At.X / 100., -At.Y / 100., At.Z / 100., Cut, CutS);
}

bool ARaceCartWheel::IsFound() const { return AFinds::HasWheel(this, Number); }
void ARaceCartWheel::SetFound(bool bFound) { AFinds::SetWheel(Number, bFound); Going = 100.f; }

void ARaceCartWheel::GoThere() { if (Race && Number) Race->StartOnCut(Cut, CutS - 60.f, At); }

void ARaceCartWheel::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Race) return;
	Clock += Dt; Going += Dt;
	if (bGoThere && Clock > 1.f) { bGoThere = false; GoThere(); }
	const FRacer* Me = Race->GetPlayer();
	if (Number && Race->GetPhase() == ERacePhase::Race && Me && Me->Car && !Me->bFinished && Me->Down <= 0.f && Me->Fall <= 0.f && !IsFound())
	{
		// As in a round: measured from the car's sides, not from its middle.
		const FVector C = Me->Car->GetActorLocation(), L = FRotator(0, Me->Car->GetActorRotation().Yaw, 0).UnrotateVector(At - C);
		const FVector2f Box = Me->Car->Model().Box;
		const float Gap = FVector2f(FMath::Max(FMath::Abs(L.X) - Box.X, 0.f), FMath::Max(FMath::Abs(L.Y) - Box.Y, 0.f)).Size();
		if (Gap < AFinds::Num("CartWheelPickUp") * 100.f && FMath::Abs(C.Z - At.Z) < 350.) PickUp();
	}
	Draw(Dt);
}

void ARaceCartWheel::PickUp()
{
	// Even an unsaved find hides the wheel and can open the cart for the rest of this session.
	if (Race->FromMoment()) return;
	Going = 0.f;
	const int32 Many = AFinds::FoundWheel(this, Number, !Race->IsTest());
	Race->CheerFind(At + FVector(0, 0, 100), Many == 4);
	if (Many == 4) Race->Shout(TEXT("SHOPPING CART UNLOCKED!"), TEXT("It's beside the buggy, where you pick your car"), true);
	else Race->Shout(TEXT("A SHOPPING CART WHEEL!"), FString::Printf(TEXT("%d of 4"), Many));
	UE_LOG(LogTemp, Display, TEXT("Find: CartWheel %d picked up in the race, %d of 4"), Number, Many);
}

void ARaceCartWheel::Draw(float Dt)
{
	Art.Begin();
	const FTransform T(FPropArt::Facing(Yaw), At);
	if (Number)
	{
		if (Going < Art.Seconds(LostWheel, "Found")) Art.Put(LostWheel, T, "Found", Going, &Wheel);
		else if (!IsFound()) Art.Put(LostWheel, T, "Wait", FMath::Fmod(Clock, FMath::Max(Art.Seconds(LostWheel, "Wait"), .1f)), &Wheel);
	}
	if (const FRacer* Me = Race->GetPlayer(); Me && Me->Car && Me->Car->Model().Name == Cart && Me->Car->GetBody())
	{
		// The bad wheel squeaks once per turn, as in a round, and more when it bends to the right.
		const FBuggyState& State = Me->Car->GetState();
		if (Race->GetPhase() == ERacePhase::Race && Me->Down <= 0.f && Me->Fall <= 0.f && State.GroundedWheels)
		{
			Rolled += FMath::Abs(State.ForwardSpeed) * Dt / (2.f * PI * 46.f);
			if (Rolled >= 1.f)
			{
				Rolled = FMath::Frac(Rolled);
				const FVector Where = Me->Car->GetActorLocation();
				if (URaceSound* Audio = Race->GetSound()) Audio->Say("shopping_cart_squeak", &Where, AFinds::Num("CartSqueak") * (State.SteerAngle > 4.f ? 1.f : .45f),
					FMath::GetMappedRangeValueClamped(FVector2f(200.f, 2000.f), FVector2f(.9f, 1.2f), FMath::Abs(State.ForwardSpeed)));
			}
		}
		// The faster it goes, the wilder it flutters.
		Flutter += Dt * FMath::Clamp(float(Me->Car->GetState().Velocity.Size()) / 900.f, 0.f, 2.5f);
		Art.Put(Slip, FTransform(AFinds::ReceiptAt()) * Me->Car->GetBody()->GetComponentTransform(), "Flutter", FMath::Fmod(Flutter, FMath::Max(Art.Seconds(Slip, "Flutter"), .1f)), &Receipt);
	}
	Art.End();
}
