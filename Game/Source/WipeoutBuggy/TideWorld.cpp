#include "TideWorld.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "Materials/MaterialInterface.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TideBoard.h"
#include "TunePanel.h"
#include "UObject/ConstructorHelpers.h"
#if __has_include("TideLand.h")
#include "TideLand.h"
#define TIDE_LAND 1
#else
#define TIDE_LAND 0
#endif
#if __has_include("TideCrew.h")
#include "TideCrew.h"
#define TIDE_CREW 1
#else
#define TIDE_CREW 0
#endif

using namespace Sign;

bool Tide::InLevel(const UWorld* World) { return World && ADriveMap::NameOf(World) == Level; }

namespace
{
	/** Where somebody was before, so that leaving leads back there. */
	FName CameFrom;

	bool GoThere(UWorld* World)
	{
		if (Tide::InLevel(World)) return false;
		const FName Here = ADriveMap::NameOf(World);
		if (!ADriveMap::Travel(World, Tide::Level)) return false;
		CameFrom = Here;
		SMenuScreens::FirstPage = EMenu::Defense;
		return true;
	}

	bool GoBack(UWorld* World)
	{
		if (!Tide::InLevel(World) || !ADriveMap::Travel(World, CameFrom.IsNone() ? FName("Coast") : CameFrom)) return false;
		SMenuScreens::FirstPage = EMenu::Modes;
		return true;
	}

	const bool bWays = [] { FTideBoard::Away = GoThere; FTideBoard::Home = GoBack; return true; }();
}

bool SMenuScreens::ShowsIsland() const { return Page == EMenu::Defense && Owner.IsValid() && Tide::InLevel(Owner->GetWorld()); }

// ---------------------------------------------------------------- what lies over the island

/** The way from the board to the screen and back, through the camera. */
struct FTideSight : FTideEye
{
	const ATideWorld& World;
	explicit FTideSight(const ATideWorld& In) : World(In) {}

	static ARoundController* Hand(const AActor& A) { return Cast<ARoundController>(A.GetWorld()->GetFirstPlayerController()); }
	/** Screen pixels for one of the menus' units. */
	float Px() const { const ARoundController* C = Hand(World); return C ? C->ViewScale() * (C->Menu() ? FTideBoard::Shrunk(*C->Menu()) : 1.f) : 1.f; }

	virtual FVector2f Spot(Tide::Point At, float Up) const override
	{
		FVector2D S;
		const ARoundController* C = Hand(World);
		if (!C || !C->ProjectWorldLocationToScreen(Tide::Place(At, World.Height(At) + Up), S)) return { -9999, -9999 };
		return FVector2f(S) / FMath::Max(Px(), .01f);
	}

	virtual Tide::Point Under(FVector2f At) const override
	{
		FVector From, Way;
		const ARoundController* C = Hand(World);
		const FVector2f S = At * Px();
		if (!C || !C->DeprojectScreenPositionToWorld(S.X, S.Y, From, Way) || Way.Z > -.05) return { -999, -999 };
		// The ground is nearly flat, so two looks at its height are enough.
		double Z = 0;
		Tide::Point P{};
		for (int I = 0; I < 3; ++I) { P = Tide::Board(From + Way * ((Z - From.Z) / Way.Z)); Z = World.Height(P); }
		return P;
	}

	virtual void Over(const FTideBoard& B, const FPainter& P) const override
	{
		const Tide::Match& G = B.Game;
		// The tank's lives, right where they are lost.
		const Tide::Point End = G.Road.Nodes.back();
		const FVector2f Tank = Spot(End, 0);
		P.Bar(Tank + FVector2f(-59, 30), { 118, 18 }, G.Life / float(G.Full), Green);
		for (int N = 0; N < int(G.Towers.size()); ++N)
		{
			const Tide::Structure& A = G.Towers[N];
			const FVector2f At = Spot(A.Pos, 0);
			const bool bPartner = B.bMerge && G.RecipeFor(B.Selected, N) >= 0;
			if (bPartner) P.Star(At - FVector2f(0, 92 + 5 * FMath::Sin(G.Time * 6)), 21, Mustard, G.Time * 50);
			else if (A.Asleep <= 0 && ((G.Ability(N) && A.Ready <= 0) || (G.Ability(N, 1) && A.Again <= 0))) P.Star(At + FVector2f(34, -76), 13 + 2 * FMath::Sin(G.Time * 7), Mustard, G.Time * 60);
			if (A.Asleep > 0) for (int J = 0; J < 3; ++J)
			{
				const float Up = FMath::Frac(G.Time * .6f + J * .333f);
				P.Text(TEXT("z"), At + FVector2f(16 + 22 * Up + 6 * FMath::Sin(Up * 9), -62 - 62 * Up), EFont::Sign, 24 + 17 * Up, Cream.CopyWithNewOpacity(1 - Up), EAlign::Center, 4);
			}
			if (A.Star >= 0 || A.A + A.B > 0)
			{
				P.Fill(At + FVector2f(-29, 25), { 58, 26 }, Ink.CopyWithNewOpacity(.82f), 10);
				P.Text(A.Star >= 0 ? FString::FromInt(A.Level) : FString::Printf(TEXT("%d / %d"), A.A, A.B), At + FVector2f(0, 25), EFont::Black, 18, A.Star >= 0 ? Mustard : Cream, EAlign::Center);
			}
		}
		// In a thick wave the bars would hide everybody, so only the toughest keep theirs.
		TArray<const Tide::Unit*, TInlineAllocator<128>> Hurt;
		for (const auto& U : G.Pack) if (!U.Boss() && U.Under <= 0 && U.Down <= 0 && U.Health > 0 && U.Health < U.Max) Hurt.Add(&U);
		if (Hurt.Num() > ATideWorld::MostBars)
		{
			Hurt.Sort([](const Tide::Unit& L, const Tide::Unit& R) { return L.Max != R.Max ? L.Max > R.Max : L.Along != R.Along ? L.Along > R.Along : L.Id < R.Id; });
			Hurt.SetNum(FMath::Max(ATideWorld::MostBars, 0));
		}
		for (const Tide::Unit* Who : Hurt)
		{
			const Tide::Unit& U = *Who;
			const FVector2f At = Spot(U.Pos, U.Is(Tide::Large) ? 900 : 620);
			const float Wide = U.Is(Tide::Large) ? 40 : 28;
			P.Bar(At - FVector2f(Wide * .5f, 3), { Wide, 6 }, U.Health / U.Max, U.Slow > 0 ? WaterLight : Green, 3, false);
		}
		for (const auto& X : G.Effects)
		{
			const float U = 1 - X.Life / X.Total;
			const FVector2f At = Spot(X.To, 300);
			if (X.What == Tide::Cue::Pop) P.Text(FString::Printf(TEXT("+%d"), Tide::Visitors[X.Type].Bounty), At - FVector2f(0, 44 * U), EFont::Black, 25, Mustard.CopyWithNewOpacity(1 - U * U), EAlign::Center, 3);
			else if (X.What == Tide::Cue::Leak) P.Text(FString::Printf(TEXT("-%d"), Tide::Visitors[X.Type].Leak), At - FVector2f(0, 60 + 40 * U), EFont::Black, 44, Red.CopyWithNewOpacity(1 - U), EAlign::Center, 4);
			else if (X.What == Tide::Cue::Save) P.Text(TEXT("Saved!"), At - FVector2f(0, 60 + 45 * U), EFont::Black, 29, Cream.CopyWithNewOpacity(1 - U), EAlign::Center, 4);
		}
	}
};

// ---------------------------------------------------------------- the level

void ATideGameMode::InitGame(const FString& MapName, const FString& Options, FString& Error)
{
	Super::InitGame(MapName, Options, Error);
	PlayerControllerClass = ARoundController::StaticClass();
	DefaultPawnClass = nullptr;
	HUDClass = nullptr;
	// Opened on its own, for a test, it begins with its page as well.
	if (SMenuScreens::FirstPage == EMenu::Title) SMenuScreens::FirstPage = EMenu::Defense;
}

void ATideGameMode::StartPlay()
{
	GetWorld()->SpawnActor<ATideWorld>();
	Super::StartPlay();
}

ATideWorld::ATideWorld()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	Discs = CreateDefaultSubobject<UInstancedStaticMeshComponent>("Discs");
	Discs->SetupAttachment(RootComponent);
	Discs->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Discs->SetCastShadow(false);
	Discs->NumCustomDataFloats = 5;
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Plane(TEXT("/Engine/BasicShapes/Plane"));
	if (Plane.Succeeded()) Discs->SetStaticMesh(Plane.Object);
}

ATideWorld* ATideWorld::Get(const UWorld* World)
{
	TActorIterator<ATideWorld> It(World);
	return It ? *It : nullptr;
}

void ATideWorld::BeginPlay()
{
	Super::BeginPlay();
	if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_Disc.M_Disc"), nullptr, LOAD_NoWarn | LOAD_Quiet)) Discs->SetMaterial(0, M);
	// On computers with the plain kind of shadows, those end long before an island begins, seen from up here.
	for (TActorIterator<ADirectionalLight> It(GetWorld()); It; ++It) if (UDirectionalLightComponent* Sun = Cast<UDirectionalLightComponent>(It->GetLightComponent()))
	{
		Sun->SetDynamicShadowDistanceMovableLight(65000.f);
		Sun->SetDynamicShadowCascades(3);
		Sun->SetCascadeDistributionExponent(1.f);
	}
	Eye = GetWorld()->SpawnActor<ACameraActor>();
	Eye->GetCameraComponent()->bConstrainAspectRatio = false;
	Sight = MakeShared<FTideSight>(*this);
	FTideBoard::Eye = Sight.Get();
#if TIDE_LAND
	Land = GetWorld()->SpawnActor<ATideLand>();
#endif
}

void ATideWorld::EndPlay(const EEndPlayReason::Type Reason)
{
	if (FTideBoard::Eye == Sight.Get()) FTideBoard::Eye = nullptr;
	Super::EndPlay(Reason);
}

double ATideWorld::Height(Tide::Point At) const
{
#if TIDE_LAND
	if (const ATideLand* L = Cast<ATideLand>(Land)) return L->Height(FVector2D(At.X, At.Y));
#endif
	return 0;
}

void ATideWorld::Tick(float Dt)
{
	Super::Tick(Dt);
	FTideBoard* B = FTideBoard::Live;
	if (!B) return;
	const int32 Which = B->bSetup ? B->Island : B->Game.Map;
	if (Which != Shown)
	{
		Shown = Which; Stood.Reset();
#if TIDE_LAND
		if (ATideLand* L = Cast<ATideLand>(Land)) L->Show(Which);
#endif
	}
#if TIDE_CREW
	if (!Crew) if (const ARoundController* C = FTideSight::Hand(*this); C && C->GetRound()) Crew = GetWorld()->SpawnActor<ATideCrew>();
	if (ATideCrew* C = Cast<ATideCrew>(Crew))
	{
		if (ShownGame != FTideBoard::Games) { ShownGame = FTideBoard::Games; ShownTime = B->Game.Time; C->Clear(); C->Setup(&B->Game, Tide::Cm, [this](Tide::Point P) { return Tide::Place(P, Height(P)); }); }
		// After the last hit the game stands still, but whoever flies through the air has to land.
		C->Show(B->Game.Finished() && B->Ended < 0 ? FMath::Min(Dt, .1f) : B->Game.Time - ShownTime);
		ShownTime = B->Game.Time;
		const Tide::Point At = B->Cursor;
		const bool bShows = !B->bSetup && B->Tool >= 0 && !B->Game.Finished() && At.X >= 64 && At.X < 1430 && At.Y > 116 && At.Y < 969;
		C->Ghost(bShows ? B->Tool : -1, At, bShows && B->Game.Ground(At) == Tide::Site::Clear);
	}
#endif
#if TIDE_LAND
	if (ATideLand* L = Cast<ATideLand>(Land))
	{
		// Nothing grows through a tower.
		TMap<unsigned, FVector2D> Now;
		if (!B->bSetup) for (const auto& T : B->Game.Towers) Now.Add(T.Id, FVector2D(T.Pos.X, T.Pos.Y));
		for (const auto& Was : Stood) if (!Now.Contains(Was.Key)) L->MakeRoom(Was.Value, 500, false);
		for (const auto& Is : Now) if (!Stood.Contains(Is.Key)) L->MakeRoom(Is.Value, 500, true);
		Stood = MoveTemp(Now);
	}
#endif
	const ARoundController* C = FTideSight::Hand(*this);
	Look(C && C->Menu() ? FTideBoard::Wide(*C->Menu()) : 1920.f, C && C->Menu() ? FTideBoard::Tall(*C->Menu()) : 1080.f, B->bSetup, FMath::Min(Dt, .05f));
	Rings(*B);
}

void ATideWorld::Look(float Wide, float Tall, bool bPicking, float Dt)
{
	APlayerController* C = GetWorld()->GetFirstPlayerController();
	if (!C) return;
	const FVector4f Want(Wide, Pitch, Fov, Near);
	const bool bFirst = Framed.X <= 0;
	if (Want != Framed || Tall != FramedTall || bPicking != bPicked)
	{
		Framed = Want; FramedTall = Tall; bPicked = bPicking;
		// The room between the bar at the top, the one at the bottom and the towers on the right, as parts of half a screen.
		// While somebody picks an island, it has the whole width above their names.
		// On a screen narrower than 16:9 the panels keep to the upper 1080, and more sea shows below them.
		const float X0 = (Wide - 1920) * .5f + 20, X1 = X0 + (bPicking ? 1880 : 1430), Y0 = 104, Y1 = bPicking ? 640 : 968;
		const FVector2D Low(X0 / Wide * 2 - 1, 1 - Y1 / Tall * 2), High(X1 / Wide * 2 - 1, 1 - Y0 / Tall * 2);
		const double V = FMath::Tan(FMath::DegreesToRadians(Fov * .5)) * Tall / 1080, H = V * Wide / Tall;
		const FRotator Turn(-Pitch, 0, 0);
		const FVector Ahead = Turn.Vector(), Right = FRotationMatrix(Turn).GetScaledAxis(EAxis::Y), Up = FRotationMatrix(Turn).GetScaledAxis(EAxis::Z);
		FVector At = -Ahead * 45000;
		for (int I = 0; I < 40; ++I)
		{
			FVector2D Min(1e9, 1e9), Max(-1e9, -1e9);
			double Deep = 0;
			for (const float X : { 40.f, 1420.f }) for (const float Y : { 102.f, 987.f })
			{
				const FVector D = Tide::Place({ X, Y }) - At;
				const FVector2D S((D | Right) / (D | Ahead) / H, (D | Up) / (D | Ahead) / V);
				Min = FVector2D::Min(Min, S); Max = FVector2D::Max(Max, S);
				Deep += (D | Ahead) * .25;
			}
			// First sideways and up until it sits in the middle of the room, then nearer or farther until it fills it.
			const FVector2D Off = (Min + Max) * .5 - (Low + High) * .5;
			At += Right * Off.X * H * Deep + Up * Off.Y * V * Deep;
			const double Full = FMath::Max((Max.X - Min.X) / (High.X - Low.X), (Max.Y - Min.Y) / (High.Y - Low.Y));
			At += Ahead * Deep * (1 - Full / Near) * .8;
		}
		Stand = At;
		if (bFirst) Eye->SetActorLocation(Stand);
		Eye->SetActorRotation(Turn);
		Eye->GetCameraComponent()->SetAspectRatio(Wide / Tall); // the height is kept, and without this it's worked out for 16:9
		Eye->GetCameraComponent()->SetFieldOfView(FMath::RadiansToDegrees(2 * FMath::Atan(H)));
	}
	Steady = FMath::VInterpTo(bFirst ? Stand : Steady, Stand, Dt, 5.f);
	FVector Off = FVector::ZeroVector;
#if TIDE_CREW
	// Big things shake the ground: a boss who comes or falls, and the strongest abilities.
	if (const ATideCrew* Hands = Cast<ATideCrew>(Crew); Hands && Hands->Rumble > 0.f && !bPicking)
	{
		const float T = float(GetWorld()->GetTimeSeconds()), R = Hands->Rumble * Hands->Rumble * Shakes * 190.f;
		Off = Eye->GetActorRightVector() * (FMath::Sin(T * 47.f) * R) + Eye->GetActorUpVector() * (FMath::Sin(T * 61.f + 1.f) * R);
	}
#endif
	Eye->SetActorLocation(Steady + Off);
	if (C->GetViewTarget() != Eye) C->SetViewTarget(Eye);
}

void ATideWorld::Rings(const FTideBoard& B)
{
	struct FDisc { Tide::Point At; float Radius; FLinearColor Color; float Alpha; };
	TArray<FDisc, TInlineAllocator<8>> Want;
	const Tide::Match& G = B.Game;
	if (bRings && !B.bSetup && !G.Finished())
	{
		const Tide::Point C = B.Cursor;
		if (B.Tool >= 0 && C.X >= 64 && C.X < 1430 && C.Y > 116 && C.Y < 969)
		{
			const bool bYes = G.Ground(C) == Tide::Site::Clear;
			const FLinearColor Color = bYes ? FLinearColor(.05f, .8f, .75f) : FLinearColor(1, .1f, .03f);
			Want.Add({ C, B.Tool < Tide::Kinds ? Tide::Kits[B.Tool].Reach : Tide::Cast[B.Tool - Tide::Kinds].Reach, Color, .24f });
			Want.Add({ C, 44, Color, .5f });
		}
		else if (G.Valid(B.Selected)) Want.Add({ G.Towers[B.Selected].Pos, G.Towers[B.Selected].Reach(), FLinearColor(1, .8f, .35f), .2f });
		if (B.bStick && B.Tool < 0) Want.Add({ C, 34, FLinearColor(1, .95f, .8f), .5f });
	}
	while (Discs->GetInstanceCount() > Want.Num()) Discs->RemoveInstance(Discs->GetInstanceCount() - 1);
	for (int32 I = 0; I < Want.Num(); ++I)
	{
		const FDisc& D = Want[I];
		const FTransform T(FQuat::Identity, Tide::Place(D.At, Height(D.At) + 30 + I * 6), FVector(D.Radius * Tide::Cm / 50, D.Radius * Tide::Cm / 50, 1));
		if (I < Discs->GetInstanceCount()) Discs->UpdateInstanceTransform(I, T, true, true, true); else Discs->AddInstance(T, true);
		const float Data[] = { D.Color.R, D.Color.G, D.Color.B, 0, D.Alpha };
		Discs->SetCustomData(I, MakeArrayView(Data), true);
	}
}

static FTunePageMaker TideWorldPage(TEXT("Tower Defense: view"), 73, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Rounds;
	P.Number(TEXT("How steeply the camera looks down"), TEXT("degrees"), "TidePitch", 1, 30, 85, 0, [] { return double(ATideWorld::Pitch); }, [](double V) { ATideWorld::Pitch = float(V); }).Starts(56);
	P.Number(TEXT("How wide the camera sees"), TEXT("degrees"), "TideFov", 1, 8, 70, 0, [] { return double(ATideWorld::Fov); }, [](double V) { ATideWorld::Fov = float(V); }).Starts(24);
	P.Number(TEXT("How near the island is"), TEXT("%"), "TideNear", 5, 40, 250, 0, [] { return ATideWorld::Near * 100.; }, [](double V) { ATideWorld::Near = float(V * .01); }).Starts(100);
	P.Switch(TEXT("Rings show how far a tower reaches"), "TideRings", [] { return ATideWorld::bRings; }, [](bool b) { ATideWorld::bRings = b; }).Starts(1);
	P.Number(TEXT("Health bars at once, the toughest first"), TEXT(""), "TideBars", 1, 0, 100, 0, [] { return double(ATideWorld::MostBars); }, [](double V) { ATideWorld::MostBars = int32(V); }).Starts(8);
	P.Number(TEXT("The ground shakes"), TEXT("%"), "TideShake", 10, 0, 300, 0, [] { return ATideWorld::Shakes * 100.; }, [](double V) { ATideWorld::Shakes = float(V * .01); }).Starts(100);
#if TIDE_CREW
	ATideCrew::Tuning(P);
#endif
});
