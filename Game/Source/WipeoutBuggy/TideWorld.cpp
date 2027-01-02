#include "TideWorld.h"
#include "KeptJson.h"
#include "TideRace.h"
#include "Async/Async.h"
#include <atomic>
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/SkyLightComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SkyLight.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "TowerActor.h"
#include "FrameCost.h"
#include "GameSettings.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "Materials/MaterialInterface.h"
#include "PadRumble.h"
#include "RoundArt.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TideArt.h"
#include "TideBoard.h"
#include "TideSound.h"
#include "SoundBoard.h"
#include "TunePanel.h"
#include "UObject/ConstructorHelpers.h"
#if __has_include("TideLand.h")
#include "TideLand.h"
#include "TideMakerShow.h"
#define TIDE_LAND 1
#else
#define TIDE_LAND 0
#endif
#if __has_include("TideCrew.h")
#include "TideCrew.h"
#include "TideRaceWorld.h"
#define TIDE_CREW 1
#else
#define TIDE_CREW 0
#endif

bool Tide::InLevel(const UWorld* World) { return World && ADriveMap::NameOf(World) == Level; }

namespace TideWorldLocal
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
		// Down the ray from above the highest hill until it goes under the ground, then halves of that step.
		constexpr double Top = 6000, Low = -400;
		const auto At3 = [&](double Z) { return From + Way * ((Z - From.Z) / Way.Z); };
		double Above = FMath::Min(Top, From.Z - 1), Below = Low;
		for (double Z = Above; Z > Low; Z -= 200) { if (World.Height(Tide::Board(At3(Z))) >= Z) { Below = Z; break; } Above = Z; }
		for (int I = 0; I < 8; ++I) { const double Z = (Above + Below) * .5; (World.Height(Tide::Board(At3(Z))) >= Z ? Below : Above) = Z; }
		return Tide::Board(At3(Below));
	}

	virtual void Over(const FTideBoard& B, const Sign::FPainter& P) const override
	{
		using namespace Sign;
		const Tide::Match& G = B.Game;
		// The only places to build on: a ring with a plus, and a second ring runs outwards while a tower waits for its place.
		const float Glow = FTideBoard::PadGlow * .01f;
		if (Glow > 0) for (const Tide::Point A : G.More.Pads) if (B.PadFree(A))
		{
			const bool bHeld = B.Tool >= 0;
			const float T = FGameSettings::Live.bCalm ? .5f : float(FMath::Fmod(World.GetWorld()->GetTimeSeconds() * (bHeld ? 1.3 : .8), 1.));
			const float Beat = .5f - .5f * FMath::Cos(T * UE_TWO_PI);
			// Flat at the height of the place, or a cliff beside it would bend the ring.
			const double High = World.Height(A) + 40;
			const auto Round = [&](float R) { TArray<FVector2f> Line; for (int I = 0; I <= 40; ++I) { const float W = I * UE_PI / 20; const Tide::Point At{ A.X + FMath::Cos(W) * R, A.Y + FMath::Sin(W) * R }; Line.Add(Spot(At, float(High - World.Height(At)))); } return Line; };
			const TArray<FVector2f> Rim = Round(44 + 5 * Beat);
			const FLinearColor Bright = FMath::Lerp(Mustard, Cream, bHeld ? .35f + .65f * Beat : .5f * Beat);
			P.Line(Rim, Ink.CopyWithNewOpacity(.9f * Glow), bHeld ? 17 : 14); P.Line(Rim, Bright.CopyWithNewOpacity(Glow), bHeld ? 10 : 7);
			const FVector2f Mid = Spot(A, 40);
			for (const bool bInk : { true, false })
			{
				const float Long = bInk ? 19.f : 15.f, Half = bInk ? 8.f : 4.f;
				const FLinearColor Color = bInk ? Ink.CopyWithNewOpacity(Glow) : Bright.CopyWithNewOpacity(Glow);
				P.Fill(Mid - FVector2f(Long, Half), { 2 * Long, 2 * Half }, Color, 3); P.FillSame(Mid - FVector2f(Half, Long), { 2 * Half, 2 * Long }, Color, 3);
			}
			if (bHeld && !FGameSettings::Live.bCalm) P.Line(Round(52 + 46 * T), Mustard.CopyWithNewOpacity((1 - T) * Glow), 6);
		}
		// How far it reaches, laid over hills and cliffs.
		const Tide::Point C = B.Aimed();
		const bool bHold = B.Tool >= 0 && C.X >= 64 && C.X < 1430 && C.Y > 116 && C.Y < 969;
		if (ATideWorld::bRings && !G.Finished() && (bHold || G.Valid(B.Selected)))
		{
			const Tide::Point Mid = bHold ? C : G.Towers[B.Selected].Pos;
			const float R = !bHold ? G.Towers[B.Selected].Reach() : (B.Tool < Tide::Kinds ? Tide::Kits[B.Tool].Reach : Tide::Cast[B.Tool - Tide::Kinds].Reach) * G.View(C);
			const FLinearColor Color = !bHold ? Mustard : G.Ground(C) == Tide::Site::Clear ? Sign::Hex(0x53FFCE) : Sign::Red;
			TArray<FVector2f> Rim;
			for (int I = 0; I <= 96; ++I) { const float A = I * PI / 48; Rim.Add(Spot({ Mid.X + FMath::Cos(A) * R, Mid.Y + FMath::Sin(A) * R }, 40)); }
			const bool bBad = bHold && G.Ground(C) != Tide::Site::Clear;
			// Where nothing can stand the ring is broken, so that it isn't only the colour that tells.
			if (R < 1500 && !bBad) { P.Line(Rim, Ink.CopyWithNewOpacity(.7f), 8); P.Line(Rim, Color, 4); }
			if (R < 1500 && bBad) for (int I = 0; I + 4 < Rim.Num(); I += 8) { const TArray<FVector2f> Dash(Rim.GetData() + I, 5); P.Line(Dash, Ink.CopyWithNewOpacity(.7f), 8); P.Line(Dash, Color, 4); }
		}
		// The tank's lives, right where they are lost. With two tanks each shows its own.
		for (int I = 0; I < G.Tanks(); ++I)
		{
			const FVector2f Tank = Spot(G.Roads[I].Nodes.back(), 0);
			const float Left = G.Filled(I);
			P.Fill(Tank + FVector2f(-69, 21), { 138, 36 }, Ink, 11);
			P.Fill(Tank + FVector2f(-65, 25), { 130, 28 }, Cream, 8);
			P.Bar(Tank + FVector2f(-61, 29), { 122, 20 }, Left, Left > .5f ? Green : Left > .25f ? Mustard : Hex(0xE8472B), 5);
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
			if (U.Slow > 0) P.Shape({ At + FVector2f(Wide * .5f + 2, 0), At + FVector2f(Wide * .5f + 7, -5), At + FVector2f(Wide * .5f + 12, 0), At + FVector2f(Wide * .5f + 7, 5) }, Cream);
		}
		B.Tags(P);
		// Where a boss is about to hit, over everything: the circle inside grows until it does.
		if (ATideWorld::bFaces) for (const auto& U : G.Pack) if (U.Boss() && U.Plan && U.MarkWide > 0 && U.Health > 0)
		{
			const float Share = 1 - FMath::Clamp(U.Wind / FMath::Max(U.WindFull, .1f), 0.f, 1.f);
			const auto Round = [&](float R) { TArray<FVector2f> Line; for (int I = 0; I <= 48; ++I) { const float A = I * PI / 24; Line.Add(Spot({ U.Mark.X + FMath::Cos(A) * R, U.Mark.Y + FMath::Sin(A) * R }, 40)); } return Line; };
			const TArray<FVector2f> Edge = Round(U.MarkWide);
			P.Shape(Edge, Sign::Red.CopyWithNewOpacity(.16f));
			P.Shape(Round(U.MarkWide * Share), Sign::Red.CopyWithNewOpacity(.3f));
			// Cream around it, because red on grass is hard to see for some.
			P.Line(Edge, Ink.CopyWithNewOpacity(.7f), 15); P.Line(Edge, Cream, 11); P.Line(Edge, Sign::Red, 6);
		}
		// Who to beat first is hard to see in a crowd. One face for several of a kind who walk together.
		if (ATideWorld::bTrouble)
		{
			TArray<TPair<int, FVector2f>, TInlineAllocator<8>> Shown;
			TArray<const Tide::Unit*, TInlineAllocator<32>> First;
			for (const auto& U : G.Pack)
			{
				if (!U.Ashore || U.Under > 0 || U.Health <= 0) continue;
				if (U.Type != Tide::Heavy && U.Type != Tide::Leader && U.Type != Tide::Mum && U.Type != Tide::Lullaby && U.Type != Tide::Builder && U.Type != Tide::Melon && U.Type != Tide::Hunter && U.Type != Tide::Hitcher) continue;
				First.Add(&U);
			}
			First.Sort([](const Tide::Unit& One, const Tide::Unit& Two) { return One.Along > Two.Along; }); // whoever is closest to the tank matters most
			for (const Tide::Unit* One : First)
			{
				if (Shown.Num() >= 5) break;
				const Tide::Unit& U = *One;
				const FVector2f Mid = Spot(U.Pos, 900) - FVector2f(0, 20);
				bool bAlone = Mid.Y > 120;
				for (const auto& O : Shown) bAlone &= FVector2f::Distance(O.Value, Mid) > (O.Key == U.Type ? 220.f : 52.f);
				if (!bAlone) continue;
				Shown.Add({ U.Type, Mid });
				constexpr float R = 23;
				P.Shape({ Mid + FVector2f(-10, R - 3), Mid + FVector2f(10, R - 3), Mid + FVector2f(0, R + 12) }, Sign::Red);
				P.Circle(Mid, R + 1, Navy, 3, Sign::Red);
				P.Image(TideArt::RiderArt(U.Type), Mid - FVector2f(R, R) * .88f, FVector2f(R, R) * 1.76f);
			}
		}
		// A boss may walk behind tall towers. Their face stays on top of everything, and jumps while a move is coming.
		if (ATideWorld::bFaces) for (const auto& U : G.Pack) if (U.Boss() && U.Under <= 0 && U.Health > 0 && !U.bHooked)
		{
			const float Jump = U.Plan ? FMath::Abs(FMath::Sin(U.Age * 9)) : 0.f, R = 27 + 7 * Jump;
			FVector2f Mid = Spot(U.Pos, 2100) - FVector2f(0, 22 + 10 * Jump);
			Mid.Y = FMath::Max(Mid.Y, 162.f); // below the bar at the top
			const FLinearColor Rim = U.Plan ? Sign::Red : U.Soft > 0 ? Mustard : Cream;
			P.Shape({ Mid + FVector2f(-13, R - 4), Mid + FVector2f(13, R - 4), Mid + FVector2f(0, R + 17) }, Rim);
			P.Circle(Mid, R + 2, Navy, 5, Rim);
			P.Image(TideArt::RiderArt(U.Type), Mid - FVector2f(R, R) * .88f, FVector2f(R, R) * 1.76f);
			if (U.Plan) P.Text(TEXT("!"), Mid + FVector2f(R + 9, -R - 16), EFont::Black, 48, Sign::Red, EAlign::Center, 6);
		}
		// The driver's face where a talent of the driver has just worked.
		for (const ATideCrew::FTalentFace& F : ATideCrew::TalentFaces)
		{
			const float In = FMath::Clamp(F.Share * 7, 0.f, 1.f) * FMath::Clamp((1 - F.Share) * 7, 0.f, 1.f), R = 29 * In;
			if (R < 2) continue;
			const FVector2f Mid = Spot(F.Where, 1500) - FVector2f(0, 14 + 10 * F.Share);
			P.Shape({ Mid + FVector2f(-.45f * R, R * .86f), Mid + FVector2f(.45f * R, R * .86f), Mid + FVector2f(0, R * 1.6f) }, F.Color);
			P.Circle(Mid, R + 2, Navy, 5, F.Color);
			P.Standing(UTF8_TO_TCHAR(Tide::Cast[F.Driver].Art), Mid - FVector2f(R, R) * 1.02f, FVector2f(R, R) * 2.04f);
		}
		for (const auto& X : G.Effects)
		{
			const float U = 1 - X.Life / X.Total;
			const FVector2f At = Spot(X.To, 300);
			if (X.What == Tide::Cue::Pop && X.Size <= 0) continue;
			if (X.What == Tide::Cue::Pop) P.Text(FString::Printf(TEXT("+%d"), int(X.Size)), At - FVector2f(0, 44 * U), EFont::Black, 25, Mustard.CopyWithNewOpacity(1 - U * U), EAlign::Center, 3);
			else if (X.What == Tide::Cue::Leak) P.Text(FString::Printf(TEXT("-%d"), int(X.Size)), At - FVector2f(0, 60 + 40 * U), EFont::Black, 44, Sign::Red.CopyWithNewOpacity(1 - U), EAlign::Center, 4);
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
	Ears = NewObject<USoundBoard>(this);
	Ears->OpenFor(this, FTideSound::Used());
	FTideSound::Ears = Ears;
#if TIDE_LAND
	Land = GetWorld()->SpawnActor<ATideLand>();
#endif
#if TIDE_CREW
	Race = GetWorld()->SpawnActor<ATideRace>();
	AddTickPrerequisiteActor(Race);
#endif
}

void ATideWorld::EndPlay(const EEndPlayReason::Type Reason)
{
	if (FTideBoard::Eye == Sight.Get()) FTideBoard::Eye = nullptr;
	if (FTideSound::Ears == Ears) FTideSound::Ears = nullptr;
	Super::EndPlay(Reason);
}

void ATideWorld::Sweep(const std::vector<Tide::Point>& Way)
{
#if TIDE_LAND
	ATideLand* L = Cast<ATideLand>(Land);
	if (!L) return;
	for (const FVector2D& P : Swept) L->MakeRoom(P, 450, false);
	// Around the towers it stays clear, and Tick sees to that once it thinks that none stand there yet.
	if (!Swept.IsEmpty()) Stood.Reset();
	Swept.Reset();
	for (const FAside& A : Cleared) if (UInstancedStaticMeshComponent* C = A.In.Get()) C->UpdateInstanceTransform(A.Index, A.Was, true, true, true);
	Cleared.Reset();
	if (Way.empty()) return;
	TInlineComponentArray<UHierarchicalInstancedStaticMeshComponent*> Kinds(L); // the wood of the bridges is not one of these
	for (const Tide::Point& P : Way)
	{
		const FVector2D At(P.X, P.Y);
		if (!Swept.IsEmpty() && FVector2D::Distance(Swept.Last(), At) < 45.) continue;
		Swept.Add(At); L->MakeRoom(At, 450, true, false);
		const FVector Here = Tide::Place(P, L->Height(At) + 60.);
		for (UHierarchicalInstancedStaticMeshComponent* C : Kinds)
		{
			if (!C->GetStaticMesh() || C->GetCollisionEnabled() == ECollisionEnabled::NoCollision) continue;
			for (const int32 I : C->GetInstancesOverlappingSphere(Here, 260.f))
			{
				FTransform Is; C->GetInstanceTransform(I, Is, true);
				if (Is.GetMaximumAxisScale() < .01f) continue;
				Cleared.Add({ C, I, Is }); Is.SetScale3D(FVector(.001f)); C->UpdateInstanceTransform(I, Is, true, true, true);
			}
		}
	}
#endif
}

double ATideWorld::Height(Tide::Point At) const
{
#if TIDE_LAND
	if (const ATideLand* L = Cast<ATideLand>(Land)) return FMath::Max(L->Stand(FVector2D(At.X, At.Y)), ATideLand::Level); // rings lie on the water, not on the ground below
#endif
	return 0;
}

void ATideWorld::Tick(float Dt)
{
	Super::Tick(Dt);
	const FFrameCost::FScope Cost(FFrameCost::Rest);
	FTideBoard* B = FTideBoard::Live;
	if (!B) return;
	const int32 Which = B->bSetup ? B->Island : B->Game.Map;
	// Whoever leafs through islands or draws one line after the other doesn't wait for each of them.
	const bool bNewGround = Which == Tide::Homemade && ShownGround != Tide::Grounds;
	if (bNewGround && Awaited != Tide::Grounds) { Awaited = Tide::Grounds; Settles = 0; }
	const bool bLater = bNewGround && B->bSetup && (Settles += Dt) < .15f;
	if ((Which != Shown || bNewGround) && !bLater)
	{
		Shown = Which; ShownGround = Tide::Grounds; Stood.Reset();
		// Finding its race courses takes a while, so that happens while the player still looks at it. A drawn one may change any moment.
		static std::atomic<int32> Wanted = -1;
		Wanted = Which;
		if (Which != Tide::Homemade) Async(EAsyncExecution::ThreadPool, [Which] { if (Wanted == Which) Tide::CoursesOn(Which); });
#if TIDE_LAND
		if (ATideLand* L = Cast<ATideLand>(Land)) L->Show(Which);
#endif
		Pass(*B, 0.f, true);
		Shine(true);
	}
	Pass(*B, Dt, false);
	Shine(false);
#if TIDE_CREW
	if (!Crew) if (const ARoundController* C = FTideSight::Hand(*this); C && C->GetRound())
	{
		Crew = GetWorld()->SpawnActor<ATideCrew>();
		TArray<FString> Things;
		ATideCrew::ArtOf(Things);
		FRoundArt::Stage(*C->GetRound(), Things);
		FKeptJson::Ahead({ TEXT("crowd.json"), TEXT("props.json") });
	}
	if (ATideCrew* C = Cast<ATideCrew>(Crew))
	{
		if (B->bSetup)
		{
			const auto Next = [] { FKeptJson::Ahead({ TEXT("crowd.json"), TEXT("props.json") }); }; // the next match or the next road wants them again
			// On the workbench somebody walks along the new road, and the tank waits at its end.
			const Tide::Match* Walk = B->View == FTideBoard::EView::Maker && B->Maker && !bLater ? B->Maker->Walkers() : nullptr;
			if (!Walk) { if (C->Stage()) { C->Clear(); Next(); } ShownWalk = -1; }
			else
			{
				if (ShownWalk != ShownGround || !C->Stage()) { ShownWalk = ShownGround; ShownTime = Walk->Time; C->Clear(); C->Setup(Walk, Tide::Cm, [this](Tide::Point P) { return Tide::Place(P, Height(P)); }); Next(); }
				C->Show(float(Walk->Time - ShownTime));
				ShownTime = Walk->Time;
				C->Ghost(-1, {}, false);
			}
			ShownGame = FTideBoard::Games;
		}
		else
		{
			if (ShownGame != FTideBoard::Games || ShownWalk >= 0 || !C->Stage()) { ShownWalk = -1; ShownGame = FTideBoard::Games; ShownTime = B->Game.Time; C->Clear(); C->Setup(&B->Game, Tide::Cm, [this](Tide::Point P) { return Tide::Place(P, Height(P)); }); }
			// After the last hit the game stands still, but whoever flies through the air has to land.
			C->Show(B->Game.Finished() && B->Ended < 0 ? FMath::Min(Dt, .1f) : float(B->Game.Time - ShownTime));
			ShownTime = B->Game.Time;
			const Tide::Point At = B->Aimed();
			const bool bShows = B->Tool >= 0 && !B->Game.Finished() && At.X >= 64 && At.X < 1430 && At.Y > 116 && At.Y < 969;
			C->Ghost(bShows ? B->Tool : -1, At, bShows && B->Game.Ground(At) == Tide::Site::Clear);
		}
	}
#endif
#if TIDE_LAND
	if (ATideLand* L = Cast<ATideLand>(Land))
	{
		// Nothing grows through a tower.
		int32 Count = 0;
		bool bSame = true;
		if (!B->bSetup) for (const auto& T : B->Game.Towers) if (T.Star < 0) { ++Count; if (const FVector2D* Was = Stood.Find(T.Id); !Was || !Was->Equals(FVector2D(T.Pos.X, T.Pos.Y))) bSame = false; } // a new game counts from the start again
		if (!bSame || Count != Stood.Num())
		{
			TMap<unsigned, FVector2D> Now;
			Now.Reserve(Count);
			if (!B->bSetup) for (const auto& T : B->Game.Towers) if (T.Star < 0) Now.Add(T.Id, FVector2D(T.Pos.X, T.Pos.Y)); // a car needs no foundation
			for (const auto& Was : Stood) if (const FVector2D* Is = Now.Find(Was.Key); !Is || !Is->Equals(Was.Value)) L->MakeRoom(Was.Value, 500, false);
			for (const auto& Is : Now) if (const FVector2D* Was = Stood.Find(Is.Key); !Was || !Was->Equals(Is.Value)) L->MakeRoom(Is.Value, 500, true);
			Stood = MoveTemp(Now);
		}
	}
#endif
	Approach(*B);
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
	// Whoever makes an island has its pages on the right.
	const FTideBoard* Live_ = FTideBoard::Live;
	const TOptional<FBox2f> Room = Live_ && bPicking && Live_->View == FTideBoard::EView::Maker && Live_->Maker ? Live_->Maker->Room() : TOptional<FBox2f>();
	const float Side = Room.IsSet() ? Room->Max.X : 0.f;
	if (Want != Framed || Tall != FramedTall || Side != FramedSide || bPicking != bPicked || FramedFor != Shown || FramedGround != ShownGround)
	{
		Framed = Want; FramedTall = Tall; FramedSide = Side; bPicked = bPicking; FramedFor = Shown; FramedGround = ShownGround;
		// The room between the bar at the top and the towers at the bottom, or the islands' names, as parts of half a screen.
		// On a screen narrower than 16:9 the panels keep to the upper 1080, and more sea shows below them.
		// While choosing, the island stands between the signs on the left and the ones on the right, so that none of its road is behind them.
		const float Edge = (Wide - 1920) * .5f, X0 = Room.IsSet() ? Edge + Room->Min.X : bPicking ? 410 : Edge + 20, X1 = Room.IsSet() ? Edge + Side : bPicking ? FMath::Max(Wide - 620, X0 + 500) : X0 + 1880;
		const float Y0 = Room.IsSet() ? Room->Min.Y : 108, Y1 = Room.IsSet() ? Room->Max.Y : bPicking ? 740 : 950;
		const FVector2D Low(X0 / Wide * 2 - 1, 1 - Y1 / Tall * 2), High(X1 / Wide * 2 - 1, 1 - Y0 / Tall * 2);
		const double V = FMath::Tan(FMath::DegreesToRadians(Fov * .5)) * Tall / 1080, H = V * Wide / Tall;
		const FRotator Turn(-Pitch, 0, 0);
		const FVector Ahead = Turn.Vector(), Right = FRotationMatrix(Turn).GetScaledAxis(EAxis::Y), Up = FRotationMatrix(Turn).GetScaledAxis(EAxis::Z);
		FVector At = -Ahead * 45000;
		// A tower on a hill at the back has to stay below the bar as well.
		TArray<FVector, TInlineAllocator<64>> Tops;
		if (const FTideBoard* Its = FTideBoard::Live; Its && !bPicking)
			for (float Y = 170.f; Y < 500.f; Y += 60.f) for (float X = 130.f; X < 1400.f; X += 90.f)
				if (Its->Game.Ground({ X, Y }) != Tide::Site::Water && Tide::Inland(Its->Game.Map, { X, Y }) > 20.f) Tops.Add(Tide::Place({ X, Y }, FMath::Max(0., Height({ X, Y })) + 1900.));
		for (int I = 0; I < 40; ++I)
		{
			FVector2D Min(1e9, 1e9), Max(-1e9, -1e9);
			double Deep = 0;
			for (const float X : { 40.f, 1420.f }) for (const float Y : { 102.f, 987.f })
			{
				const FVector D = Tide::Place({ X, Y }, FMath::Max(0., Height({ X, FMath::Clamp(Y, 190.f, 900.f) })) + (Y < 500 ? 1700 : 0)) - At; // and a whole tower at the back
				const FVector2D S((D | Right) / (D | Ahead) / H, (D | Up) / (D | Ahead) / V);
				Min = FVector2D::Min(Min, S); Max = FVector2D::Max(Max, S);
				Deep += (D | Ahead) * .25;
			}
			for (const FVector& Top : Tops) { const FVector D = Top - At; Max.Y = FMath::Max(Max.Y, (D | Up) / (D | Ahead) / V); }
			// First sideways and up until it sits in the middle of the room, then nearer or farther until it fills it.
			const FVector2D Off = (Min + Max) * .5 - (Low + High) * .5;
			At += Right * Off.X * H * Deep + Up * Off.Y * V * Deep;
			const double Full = FMath::Max((Max.X - Min.X) / (High.X - Low.X), (Max.Y - Min.Y) / (High.Y - Low.Y));
			At += Ahead * Deep * (1 - Full / Near) * .8;
		}
		// The tank is what everybody looks at, so it never stands behind the buttons at the bottom right.
		if (const FTideBoard* Its = FTideBoard::Live; Its && !bPicking)
		{
			// With two of them it's about the lower one.
			Tide::Point End = Its->Game.Road.Nodes.back();
			for (int I = 1; I < Its->Game.Tanks(); ++I) if (const Tide::Point Next = Its->Game.Roads[I].Nodes.back(); Next.Y > End.Y) End = Next;
			const FVector D = Tide::Place(End, Height(End)) - At;
			const double Far = D | Ahead, PixelX = ((D | Right) / Far / H + 1) * .5 * Wide, PixelY = (1 - (D | Up) / Far / V) * .5 * Tall;
			if (PixelY > 700) At += Right * FMath::Clamp(PixelX + 130 - (X1 - 310), 0., 220.) / Wide * 2 * H * Far;
		}
		Stand = At;
		if (bFirst) Eye->SetActorLocation(Stand);
		Eye->SetActorRotation(Turn);
		Eye->GetCameraComponent()->SetAspectRatio(Wide / Tall); // the height is kept, and without this it's worked out for 16:9
		Eye->GetCameraComponent()->SetFieldOfView(float(FMath::RadiansToDegrees(2 * FMath::Atan(H))));
	}
	Steady = FMath::VInterpTo(bFirst ? Stand : Steady, Stand + Aside, Dt, 7.f);
	// At the end it goes to the tank, watches, and comes back when the page is there.
	const FTideBoard* B = FTideBoard::Live;
	Finale = B && !bPicking && B->Game.Finished() && B->Ended < -.7f ? FMath::Min(Finale + Dt * 1.1f, 1.f) : FMath::Max(Finale - Dt * .9f, 0.f);
	FVector Seen = Steady;
	if (Finale > 0.f && B)
	{
		// Two tanks go on the picture together.
		Tide::Point End = B->Game.Road.Nodes.back();
		if (B->Game.Tanks() > 1) End = (End + B->Game.Roads[1].Nodes.back()) * .5f;
		const FVector Tank = Tide::Place(End, Height(End) + 1500.f);
		Seen = FMath::Lerp(Steady, Tank - FRotator(-Pitch, 0, 0).Vector() * FVector::Dist(Steady, Tank) * (B->Game.Tanks() > 1 ? .62 : .4), double(FMath::InterpEaseInOut(0.f, 1.f, Finale, 2.f)));
	}
	else if (Tide::Point To; B && !bPicking)
		// A boss gets a look from nearer by.
		if (const float Share = B->Stare(To); Share > 0.f)
		{
			const FVector Him = Tide::Place(To, Height(To) + 700.f);
			Seen = FMath::Lerp(Steady, Him - FRotator(-Pitch, 0, 0).Vector() * FVector::Dist(Steady, Him) * .3, double(Share));
		}
	FVector Off = FVector::ZeroVector;
	Drifts = FMath::FInterpTo(Drifts, bPicking && !FGameSettings::Live.bCalm ? 1.f : 0.f, Dt, 1.5f);
	if (Drifts > .001f)
	{
		const double T = FMath::Fmod(GetWorld()->GetTimeSeconds(), 3600.);
		Off = (Eye->GetActorRightVector() * FMath::Sin(T * .23) + Eye->GetActorUpVector() * (.4 * FMath::Sin(T * .17 + 1.))) * (Drift * 100. * Drifts);
	}
#if TIDE_CREW
	// Big things shake the ground: a boss who comes or falls, and the strongest abilities.
	const ATideCrew* Hands = Cast<ATideCrew>(Crew);
	if (!Hands || Hands->Rumble <= 0.f) Felt = 0.f;
	else if (!bPicking)
	{
		const float T = float(GetWorld()->GetTimeSeconds()), R = Hands->Rumble * Hands->Rumble * Shakes * FGameSettings::Live.Shake * 190.f;
		// The pad feels the big ones once, as they begin.
		if (Hands->Rumble > Felt + .05f && Hands->Rumble >= .35f) if (ARoundController* Pad = Cast<ARoundController>(C)) PadRumble::Pulse(Pad, Pad->UsingGamepad(), PadRumble::EKind::Hit, Hands->Rumble * PadShakes);
		Felt = Hands->Rumble;
		Off = Eye->GetActorRightVector() * (FMath::Sin(T * 47.f) * R) + Eye->GetActorUpVector() * (FMath::Sin(T * 61.f + 1.f) * R);
	}
#endif
	Eye->SetActorLocation(Seen + Off);
	Follow(!bPicking && FTideBoard::Live && FTideBoard::Live->bWheel, Dt);
#if TIDE_CREW
	if (Race)
	{
		ATideCrew* Shows = Cast<ATideCrew>(Crew);
		Race->Crew = Shows; Race->See(*Eye, Dt);
		FVector Chase;
		if (Shows && Race->Busy() && Down <= 0.f) Shows->Veil(Race->Sees(Chase) ? &Chase : nullptr, Dt, .6);
	}
	if (ATideCrew* Shows = Cast<ATideCrew>(Crew); Shows && Down <= 0.f && !bPicking && !(Race && Race->Busy())) Shows->LookOver(Eye->GetActorLocation(), Dt);
#endif
	if (C->GetViewTarget() != Eye) C->SetViewTarget(Eye);
}

void ATideWorld::Follow(bool bWheel, float Dt)
{
#if TIDE_CREW
	const float Was = Down;
	Down = FMath::FInterpConstantTo(Down, bWheel ? 1.f : 0.f, Dt, 1.5f);
	if (Down <= 0.f && Was <= 0.f) return;
	ATideCrew* Hands = Cast<ATideCrew>(Crew);
	if (Hands) Hands->Down = FMath::InterpEaseInOut(0.f, 1.f, Down, 2.f);
	FVector Car; float Yaw = 0, Speed = 0;
	if (!Hands || !Hands->Car(Car, Yaw, Speed)) { Down = 0.f; if (Hands) Hands->Down = 0.f; Framed = FVector4f(0, 0, 0, 0); return; }
	if (Was <= 0.f) { Swing = Yaw; Wider = 0; Behind = Car; }
	// It swings round a little later than the car, so that a turn is something to see.
	Swing += FMath::FindDeltaAngleDegrees(Swing, Yaw) * (1.f - FMath::Exp(-4.2f * Dt));
	Behind = FVector(Car.X, Car.Y, FMath::FInterpTo(Behind.Z, Car.Z, Dt, 7.f));
	Wider = FMath::FInterpTo(Wider, FMath::Clamp((Speed - 3600.f) / 2600.f, 0.f, 1.f), Dt, 4.f);
	const FVector Way = FRotator(0, Swing, 0).Vector();
	FVector At = Behind - Way * (BehindBy + 3.f * Wider) * 100.f + FVector(0, 0, AboveBy * 100.f);
	// Never in the hill behind it.
	for (const double Back : { 0., .35, .7 }) { const FVector S = FMath::Lerp(At, Behind, Back); At.Z = FMath::Max(At.Z, Height(Tide::Board(S)) + 380.); }
	// And never in a rock or a house: it comes closer at once and goes back slowly.
	{
		FCollisionQueryParams Skips(SCENE_QUERY_STAT(TideBoom), false, this);
		if (const ARoundGame* Stage = Hands->Stage()) for (const ATowerActor* T : Stage->AllTowers()) if (T) Skips.AddIgnoredActor(T);
		FHitResult Hit;
		const FVector Lens = Behind + FVector(0, 0, 420.);
		const float Open = GetWorld()->SweepSingleByChannel(Hit, Lens, At, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(90.f), Skips) ? FMath::Max(Hit.Time, .22f) : 1.f;
		Boom = Was <= 0.f ? Open : FMath::FInterpTo(Boom, Open, Dt, Open < Boom ? 22.f : 2.5f);
		At = FMath::Lerp(Lens, At, double(Boom));
		// Rocks at the edge of the island would fill the lower half of the picture: it rises until it looks over them.
		const bool bOver = GetWorld()->SweepSingleByChannel(Hit, Behind + FVector(0, 0, 260.), At - FVector(0, 0, 330.), FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(70.f), Skips);
		Rise = Was <= 0.f ? 0.f : FMath::FInterpTo(Rise, bOver ? 1.f : 0.f, Dt, bOver ? 5.f : 1.2f);
		At.Z += 620. * Rise;
	}
	const float Share = FMath::InterpEaseInOut(0.f, 1.f, Down, 2.f);
	const FQuat From = FRotator(-Pitch, 0, 0).Quaternion();
	const FVector Here = FMath::Lerp(Eye->GetActorLocation(), At, double(Share));
	// On the way down it already looks at the car, or that would be out of the picture for a moment.
	const FQuat Look = (Behind + Way * (1500.f * Share) + FVector(0, 0, 160.f) - Here).ToOrientationQuat();
	Eye->SetActorLocationAndRotation(Here, FQuat::Slerp(From, Look, FMath::Min(Share * 2.f, 1.f)));
	const float Aspect = FMath::Max(Framed.X / FMath::Max(FramedTall, 1.f), .5f), Tan = FMath::Tan(FMath::DegreesToRadians(Fov * .5f)) * FramedTall / 1080.f * Aspect;
	const FVector From3 = Eye->GetActorLocation();
	Hands->Veil(Down > .5f ? &From3 : nullptr, Dt);
	Eye->GetCameraComponent()->SetFieldOfView(FMath::Lerp(FMath::RadiansToDegrees(2 * FMath::Atan(Tan)), WheelFov + 12.f * Wider, Share));
#endif
}

void ATideWorld::Approach(FTideBoard& B)
{
	const int32 Turns = B.Wheel;
	B.Wheel = 0;
	if (B.bSetup || B.Game.Finished()) { Closer = 1; Aside = FVector::ZeroVector; return; }
	const ARoundController* C = FTideSight::Hand(*this);
	if (!Turns || !C || !C->Menu() || B.bWheel) return;
	const float Was = Closer;
	Closer = FMath::Clamp(Closer * FMath::Pow(1.18f, float(Turns)), 1.f, 3.f);
	if (Closer <= Was) { Aside *= Was > 1.001f ? (Closer - 1) / (Was - 1) : 0.f; return; }
	FVector From, Way;
	const FVector2f S = B.WheelAt * FTideSight(*this).Px();
	if (!C->DeprojectScreenPositionToWorld(S.X, S.Y, From, Way) || Way.Z > -.05) return;
	const FVector Now = Stand + Aside, On = Now + Way * ((600 - Now.Z) / Way.Z);
	Aside = On - (On - Now) * (Was / Closer) - Stand;
}

void ATideWorld::Pass(const FTideBoard& B, float Dt, bool bNew)
{
	// In a game that never ends the days come and go.
	const float Waves = float(FMath::Max(B.Game.Last(), 2));
	float Want = B.bSetup ? 0.f : (.5f - .5f * FMath::Cos(PI * FMath::Max(B.Game.Wave - 1, 0) / (Waves - 1.f))) * DayPart;
#if TIDE_LAND
	const int Where = B.bSetup ? B.Island : B.Game.Map; Want = FMath::Lerp(ATideLand::Begins(Where), ATideLand::Ends(Where), Want); // some islands begin in the evening
#endif
	if (!bNew && FMath::Abs(Want - Hour) < 1.e-4f) return;
	Hour = bNew ? Want : FMath::FInterpConstantTo(Hour, Want, Dt, FMath::Max(.04f, FMath::Abs(Want - Hour) * 1.2f));
#if TIDE_LAND
	if (ATideLand* L = Cast<ATideLand>(Land)) L->Evening(Hour, bNew || FMath::Abs(Want - Hour) < 1.e-4f);
#endif
	if (!bNew) Shine(true);
}

void ATideWorld::Shine(bool bNew)
{
	const FVector4f Want(SunHigh, SunTurn, SunPart, SkyPart);
	if (!bNew && Want == Lit) return;
	ADirectionalLight* Sun = SunLight.Get();
	if (!Sun) { if (const TActorIterator<ADirectionalLight> It(GetWorld()); It) SunLight = Sun = *It; }
	if (!Sun) return;
	ASkyLight* Sky = SkyLight.Get();
	if (!Sky) { if (const TActorIterator<ASkyLight> It(GetWorld()); It) SkyLight = Sky = *It; }
	if (bNew) { OwnSun = Sun->GetActorRotation(); OwnLight = FVector2f(Sun->GetLightComponent()->Intensity, Sky ? Sky->GetLightComponent()->Intensity : 1.f); }
	Lit = Want;
	Sun->SetActorRotation(FRotator(FMath::Min((SunHigh > 0 ? -SunHigh : OwnSun.Pitch) - DayPart * 12.f + Hour * 22.f, -14.f), OwnSun.Yaw + SunTurn + Hour * 38.f, 0));
	Sun->GetLightComponent()->SetIntensity(OwnLight.X * SunPart);
	if (Sky) Sky->GetLightComponent()->SetIntensity(OwnLight.Y * SkyPart);
}

void ATideWorld::Rings(const FTideBoard& B)
{
	struct FDisc { Tide::Point At; float Radius; FLinearColor Color; float Alpha; };
	TArray<FDisc, TInlineAllocator<8>> Want;
	const Tide::Match& G = B.Game;
	// The only places to build on.
	if (!B.bSetup && !G.Finished()) for (const Tide::Point A : G.More.Pads)
	{
		// The bright ring around it is drawn in Over, where no light of the day dims it.
		if (B.PadFree(A)) Want.Add({ A, 44, FLinearColor(1, .62f, .04f), B.Tool >= 0 ? .85f : .5f });
	}
	if (bRings && !B.bSetup && !G.Finished())
	{
		const Tide::Point C = B.Aimed();
		for (int I = 0; I < int(Tide::Islands[G.Map].Squares.size()); ++I)
		{
			// A special square lies in its colour, fainter once a tower stands on it.
			const auto& Q = Tide::Islands[G.Map].Squares[I];
			if (!G.More.Pads.empty() && std::none_of(G.More.Pads.begin(), G.More.Pads.end(), [&Q](Tide::Point A) { return Tide::Distance(A, Q.At) < 1; })) continue; // in a puzzle nobody can build there, and it would look like a place
			const FLinearColor Color = FTideBoard::Tint(Q.Kind);
			Want.Add({ Q.At, 46, Color, G.Free(I) ? .75f : .4f });
		}
		if ((B.Tool >= 0 || G.Gnome.Is == Tide::Angler::InHand) && C.X >= 64 && C.X < 1430 && C.Y > 116 && C.Y < 969)
		{
			const bool bYes = G.Ground(C) == Tide::Site::Clear;
			const FLinearColor Color = bYes ? FLinearColor(.05f, .8f, .75f) : FLinearColor(1, .1f, .03f);
			Want.Add({ C, 44, Color, .5f });
		}
		// Whoever merged stands on a disc of its own colour, the one its name has.
		for (const auto& T : G.Towers) if (T.Merge >= 0) Want.Add({ T.Pos, 66, FTideBoard::Shade(T.Merge), .55f });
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
	P.Group = ETuneGroup::Modes;
	P.Number(TEXT("How steeply the camera looks down"), TEXT("degrees"), "TidePitch", 1, 30, 85, 0, [] { return double(ATideWorld::Pitch); }, [](double V) { ATideWorld::Pitch = float(V); }).Starts(40);
	P.Number(TEXT("How wide the camera sees"), TEXT("degrees"), "TideFov", 1, 8, 70, 0, [] { return double(ATideWorld::Fov); }, [](double V) { ATideWorld::Fov = float(V); }).Starts(36);
	P.Number(TEXT("How near the island is"), TEXT("%"), "TideNear", 5, 40, 250, 0, [] { return ATideWorld::Near * 100.; }, [](double V) { ATideWorld::Near = float(V * .01); }).Starts(100);
	P.Number(TEXT("How far the camera drifts while you choose an island"), TEXT("m"), "TideDrift", 1, 0, 40, 0, [] { return double(ATideWorld::Drift); }, [](double V) { ATideWorld::Drift = float(V); }).Starts(9);
	P.Number(TEXT("How high the sun stands, 0 is the map's own"), TEXT("degrees"), "TideSunHigh", 2, 0, 85, 0, [] { return double(ATideWorld::SunHigh); }, [](double V) { ATideWorld::SunHigh = float(V); }).Starts(30);
	P.Number(TEXT("How late it gets by the last wave"), TEXT("%"), "TideDayPart", 10, 0, 100, 0, [] { return ATideWorld::DayPart * 100.; }, [](double V) { ATideWorld::DayPart = float(V * .01); }).Starts(100);
	P.Number(TEXT("Turn the sun"), TEXT("degrees"), "TideSunTurn", 10, -180, 180, 0, [] { return double(ATideWorld::SunTurn); }, [](double V) { ATideWorld::SunTurn = float(V); }).Starts(0);
	P.Number(TEXT("How bright the sun is"), TEXT("%"), "TideSunPart", 5, 20, 300, 0, [] { return ATideWorld::SunPart * 100.; }, [](double V) { ATideWorld::SunPart = float(V * .01); }).Starts(125);
	P.Number(TEXT("How bright the shade is"), TEXT("%"), "TideSkyPart", 5, 0, 200, 0, [] { return ATideWorld::SkyPart * 100.; }, [](double V) { ATideWorld::SkyPart = float(V * .01); }).Starts(70);
	P.Switch(TEXT("Rings show how far a tower reaches"), "TideRings", [] { return ATideWorld::bRings; }, [](bool b) { ATideWorld::bRings = b; }).Starts(1);
	P.Number(TEXT("Health bars at once, the toughest first"), TEXT(""), "TideBars", 1, 0, 100, 0, [] { return double(ATideWorld::MostBars); }, [](double V) { ATideWorld::MostBars = int32(V); }).Starts(8);
	P.Number(TEXT("With more towers than this, their small signs hide during a wave"), TEXT(""), "TideTags", 1, 0, 40, 0, [] { return double(FTideBoard::MostTags); }, [](double V) { FTideBoard::MostTags = int(V); }).Starts(10);
	P.Switch(TEXT("Small faces over troublemakers"), "TideTrouble", [] { return ATideWorld::bTrouble; }, [](bool b) { ATideWorld::bTrouble = b; }).Starts(1);
	P.Switch(TEXT("Faces over the bosses"), "TideFaces", [] { return ATideWorld::bFaces; }, [](bool b) { ATideWorld::bFaces = b; }).Starts(1);
	P.Number(TEXT("At the wheel: metres behind the car"), TEXT("m"), "TideBehind", 1, 8, 50, 0, [] { return double(ATideWorld::BehindBy); }, [](double V) { ATideWorld::BehindBy = float(V); }).Starts(29);
	P.Number(TEXT("At the wheel: metres above the car"), TEXT("m"), "TideAbove", 1, 3, 30, 0, [] { return double(ATideWorld::AboveBy); }, [](double V) { ATideWorld::AboveBy = float(V); }).Starts(18);
	P.Number(TEXT("At the wheel: how wide you see"), TEXT("°"), "TideWheelFov", 2, 50, 110, 0, [] { return double(ATideWorld::WheelFov); }, [](double V) { ATideWorld::WheelFov = float(V); }).Starts(74);
	P.Number(TEXT("The gamepad shakes along"), TEXT("%"), "TidePadShake", 10, 0, 100, 0, [] { return ATideWorld::PadShakes * 100.; }, [](double V) { ATideWorld::PadShakes = float(V * .01); }).Starts(100).EveryCar();
	P.Number(TEXT("The ground shakes"), TEXT("%"), "TideShake", 10, 0, 300, 0, [] { return ATideWorld::Shakes * 100.; }, [](double V) { ATideWorld::Shakes = float(V * .01); }).Starts(100);
#if TIDE_CREW
	ATideCrew::Tuning(P);
#endif
});

#undef TIDE_LAND
#undef TIDE_CREW
