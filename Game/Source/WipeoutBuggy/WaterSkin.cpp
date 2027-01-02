#include "WaterSkin.h"
#include "PhonePace.h"
#include "SpeedSwitches.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "BuggyPawn.h"
#include "Components/BoxComponent.h"
#include "FinalePlan.h"
#include "FrameCost.h"
#include "MapActors.h"
#include "NewCarLooks.h"
#include "NewCars.h"
#include "PhoneCpu.h"
#include "PhoneRealCpu.h"
#include "Sea.h"
#include "TunePanel.h"

namespace { constexpr float Thick = 100.f, Wide = 6000.f, Hidden = -1e6f; }

AWaterSkin::AWaterSkin()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	Floor = CreateDefaultSubobject<UBoxComponent>("Floor");
	RootComponent = Floor;
	Floor->SetMobility(EComponentMobility::Movable);
	Floor->SetBoxExtent(FVector(Wide, Wide, Thick));
	// Wheels look for the ground on this channel. Nothing can bump into it.
	Floor->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Floor->SetCollisionObjectType(ECC_WorldDynamic);
	Floor->SetCollisionResponseToAllChannels(ECR_Ignore);
	Floor->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
	Floor->SetGenerateOverlapEvents(false);
	Floor->SetCanEverAffectNavigation(false);
	Floor->SetHiddenInGame(true);
}

void AWaterSkin::BeginPlay()
{
	Super::BeginPlay();
	if (!bArt) { bArt = true; Art.Setup(this, TEXT("finale.json")); }
}

AWaterSkin* AWaterSkin::Get(const UWorld* World)
{
	if (TActorIterator<AWaterSkin> It(World); It) return *It;
	return nullptr;
}

void AWaterSkin::Ready()
{
	const ABuggyPawn* Buggy = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0));
	const ADriveMap* Place = nullptr;
	if (TActorIterator<ADriveMap> It(GetWorld()); It) Place = *It;
	if (!bArt || !Buggy || !Place || Place->WaterLevel < -5000.f || Mode == 0 || !bBoards || Buggy->Model().bFloats) return;
	for (const TCHAR* What : { TEXT("Board_"), TEXT("Wake_") }) Art.Prewarm(FName(*(What + Buggy->Model().Name.ToString())));
}

float AWaterSkin::LevelFor(const ADriveMap& Map) { return Map.WaterLevel + Raised; }

void AWaterSkin::Tick(float Dt)
{
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_AWaterSkin_Tick);
	const FFrameCost::FScope Cost(FFrameCost::Water);
	Super::Tick(Dt);
	if (FSpeedLab::bNoWater) return;
	if (FPhonePace::SkipBetweenWorld()) return;
	if (FPhonePace::IsPacing()) Dt = FPhonePace::StepDt();
	if (!Car) { Car = Cast<ABuggyPawn>(UGameplayStatics::GetPlayerPawn(this, 0)); if (Car) AddTickPrerequisiteActor(Car); }
	if (!Map) if (TActorIterator<ADriveMap> It(GetWorld()); It) { Map = *It; }
	if (!Sea) Sea = ASea::Get(GetWorld());
	if (!Car || !Map) return;

	const FFinalePlan& Plan = FFinalePlan::Get();
	// The art says how high the wheels stand above the water on this car's board.
	const bool bBoat = Car->Model().bFloats && !FNewCarTry::bLilyPad;
	const float Level = Map->WaterLevel, Deep = Plan.IsReady() ? Plan.Rule(WB_HOT_NAME("SurfDeep")) * 100.f : 6.f, Deck = Level + (bBoat ? -Car->Model().Draft : bBoards ? Plan.Car(Car->Model().Name).OverWater * 100.f : 0.f);
	const FVector At = Car->GetActorLocation();
	const float Foot = At.Z - Car->Model().HullHeight, Pace = Car->GetState().Velocity.Size() * .01f;
	const bool bWas = bUp;
	if (Mode == 0 || Level < -5000.f || !Car->IsFree()) bUp = false;
	else if (bFlood) bUp = true;
	// A boat floats at any speed, and comes up again from as deep as it can get.
	else if (bBoat) bUp = Foot > Level - 150.f;
	else if (Mode < 2) bUp = false;
	else if (bUp) bUp = Pace > Until;
	// Somebody who is already down in the water doesn't shoot up out of it.
	else bUp = Pace > From && Foot > Level - 30.f;

	if (bUp && !bWas) Top = FMath::Min(Deck, Foot - 5.f);
	if (bUp) Top = Top > Deck ? Deck : FMath::FInterpConstantTo(Top, Deck, Dt, 700.f);
	else Top = Hidden;
	Raised = bUp ? Deck + Deep - Level : 0.f;
	if (bUp != bWas) Floor->SetCollisionEnabled(bUp ? ECollisionEnabled::QueryOnly : ECollisionEnabled::NoCollision);
	if (bUp || bWas)
	{
		const FVector Want(At.X, At.Y, Top - Thick);
		if (!FPhoneCpu::Physics() || bUp != bWas)
		{
			SetActorLocation(Want);
		}
		else
		{
			// Floor is 120 m wide (60 m half-extent): only re-center in Chaos when the car moves > 25 m from its center or height changes.
			const FVector Cur = GetActorLocation();
			if (FVector::DistSquared2D(Cur, Want) > FMath::Square(2500.0) || FMath::Abs(Cur.Z - Want.Z) > 1.0)
				SetActorLocation(Want);
		}
	}
	Draw(Dt, Level, Deck);
}

void AWaterSkin::Draw(float Dt, float Level, float Deck)
{
	const FVector At = Car->GetActorLocation();
	const float Foot = At.Z - Car->Model().HullHeight;
	// On the board only where the car really is on water, and not on wet sand.
	const bool bNow = (FNewCarTry::bBoard && FNewCars::Is(Car->Model().Name)) || (bUp && bBoards && (!Car->Model().bFloats || FNewCarTry::bLilyPad) && Foot < Deck + 40.f && (!Sea || Sea->GroundAt(At) < -40.f));
	if (bNow != bSurfs) { bSurfs = bNow; Since = 0.f; }
	Since += Dt;
	if (!bArt) { if (!bNow) return; bArt = true; Art.Setup(this, TEXT("finale.json")); }
	Art.Begin();
	const FName Name = Car->Model().Name;
	FName Piece, Foam;
	if (FPhoneRealCpu::HotNames())
	{
		static FName LastCarName = NAME_None;
		static FName CachedPiece = NAME_None, CachedFoam = NAME_None;
		if (LastCarName != Name)
		{
			LastCarName = Name;
			CachedPiece = FName(*(TEXT("Board_") + Name.ToString()));
			CachedFoam = FName(*(TEXT("Wake_") + Name.ToString()));
		}
		Piece = CachedPiece;
		Foam = CachedFoam;
	}
	else
	{
		Piece = FName(*(TEXT("Board_") + Name.ToString()));
		Foam = FName(*(TEXT("Wake_") + Name.ToString()));
	}
	const FName Move = bSurfs ? (Since < Art.Seconds(Piece, WB_HOT_NAME("Board_Flip_Out")) ? WB_HOT_NAME("Board_Flip_Out") : WB_HOT_NAME("Board_Surf")) : WB_HOT_NAME("Board_Fold_In");
	if (bSurfs || Since < Art.Seconds(Piece, WB_HOT_NAME("Board_Fold_In")))
	{
		const FQuat Turn = FPropArt::Facing(Car->GetActorRotation().Yaw);
		const FTransform T(Turn, FVector(At.X, At.Y, FMath::Max(Foot, Deck)));
		Art.Put(Piece, T, Move, Since, &Board);
		Art.Put(Foam, T, Move, Since, &Wake, FMath::Clamp(Car->GetState().Velocity.Size() / 1200.f, 0.f, 1.f));
	}
	Art.End();
}

// ---------------------------------------------------------------- the F1 menu

static FTunePageMaker Page(TEXT("Surfing"), 36, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	P.Choice(TEXT("Cars surf on water"), "SurfMode", [] { return TArray<FString>{ TEXT("Never"), TEXT("When the lake floods back"), TEXT("Everywhere") }; }, [] { return AWaterSkin::Mode; }, [](int32 To) { AWaterSkin::Mode = To; }).Starts(2).EveryCar();
	P.Number(TEXT("From this speed on"), TEXT("m/s"), "SurfFrom", .5, 2, 30, 1, [] { return AWaterSkin::From; }, [](double V) { AWaterSkin::From = V; AWaterSkin::Until = FMath::Min(AWaterSkin::Until, AWaterSkin::From); }).Starts(9).EveryCar();
	P.Number(TEXT("Sinks below"), TEXT("m/s"), "SurfUntil", .5, 0, 30, 1, [] { return AWaterSkin::Until; }, [](double V) { AWaterSkin::Until = V; AWaterSkin::From = FMath::Max(AWaterSkin::From, AWaterSkin::Until); }).Starts(7).EveryCar();
	P.Switch(TEXT("Boards under the wheels"), "SurfBoards", [] { return AWaterSkin::bBoards; }, [](bool b) { AWaterSkin::bBoards = b; }).Starts(1).EveryCar();
	P.Action(TEXT("Right now"), [] {}, [Me] { const AWaterSkin* S = AWaterSkin::Get(Me->World()); return FString(S && S->IsUp() ? TEXT("The water carries you") : TEXT("The car drives")); });
}, [](UWorld* W) { return AWaterSkin::Get(W) != nullptr; });
