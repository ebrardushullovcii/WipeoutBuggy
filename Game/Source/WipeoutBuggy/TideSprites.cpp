// Takes the pictures for the browser version of Tower Defense: every island from its camera, and everybody on two floors of different colours.
// What both floors have in common is the thing itself, and what differs shows how see-through it is, shadow and all. harness/tideweb/sprites.py puts them together.
//   /Game/Maps/Tide -game -TideSprites=<folder> [-TideOnly=isles+towers+merged+riders+bosses+heroes+tank] [-TideFrom=<first island>]
#include "CoreMinimal.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "HAL/PlatformMisc.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "ShaderCompiler.h"
#include "UnrealClient.h"
#include "TideCrew.h"
#include "TideDefense.h"
#include "TideLand.h"
#include "TideLens.h"
#include "TideWorld.h"

namespace TideSprites
{
	/** Everything in one picture. Cell is the room for each in the menus' units, Low how much of that room lies below the feet. */
	struct FSheet { FString Name; float Wide = 100, High = 100, Low = .3f; TArray<FString> Who; TFunction<void(Tide::Match&, int32, Tide::Point)> Put; int32 Frames = 1; float Clothes = .3f; };
	static FString To;
	static TArray<FSheet> Sheets;
	static TArray<FString> Notes;
	static TWeakObjectPtr<ATideLand> Land;
	static TWeakObjectPtr<ATideCrew> Crew;
	static TWeakObjectPtr<ACameraActor> Cam;
	static TWeakObjectPtr<AStaticMeshActor> Floor;
	static UMaterialInstanceDynamic* Dye = nullptr;
	static Tide::Match Match;
	static bool bIsles = false, bReady = false, bNew = true;
	static int32 Isle = 0, View = 0, At = 0, Frame = 0, Tint = 0, Waited = 0, Page = 0;
	/** More detail than the game's own view of 1080 lines, and the lens is longer, so that things at the rim lean less. */
	static float Zoom = 1.5f, Far = 3.f;

	static void Line(const FString& S) { Notes.AddUnique(S); FFileHelper::SaveStringArrayToFile(Notes, *(To / TEXT("sheets.txt"))); }
	static void Shoot(const FString& Name) { FScreenshotRequest::RequestScreenshot(To / Name + TEXT(".png"), false, false); }
	static FVector2D Size(UWorld* World) { FVector2D S(1920, 1080); if (World->GetGameViewport()) World->GetGameViewport()->GetViewportSize(S); return S; }

	static void Aim(const Tide::Lens& L, double V, double Away, FVector2D Pixels)
	{
		const FRotator Turn(-L.Pitch, 0, 0);
		Cam->SetActorLocationAndRotation(FVector(L.N, L.E, L.U) - Turn.Vector() * Away, Turn);
		Cam->GetCameraComponent()->SetAspectRatio(float(Pixels.X / Pixels.Y)); // the height is kept, and without this it's worked out for 16:9
		Cam->GetCameraComponent()->SetFieldOfView(float(FMath::RadiansToDegrees(2 * FMath::Atan(V * Pixels.X / Pixels.Y))));
	}

	static void Fill(const FString& Only)
	{
		const auto Want = [&](const TCHAR* What) { return Only.IsEmpty() || Only.Contains(What); };
		bIsles = Want(TEXT("isles"));
		static const int Steps[][2] = { { 0, 0 }, { 3, 0 }, { 0, 3 }, { 6, 0 }, { 0, 6 } };
		const auto Tower = [](Tide::Match& M, Tide::Point P) -> Tide::Structure& { Tide::Structure S; S.Pos = P; S.Id = unsigned(M.Towers.size()) + 1; M.Towers.push_back(S); return M.Towers.back(); };
		// All towers, or only kind0 and so on.
		TArray<int32> Kinds; for (int32 K = 0; K < Tide::Kinds; ++K) if (Want(TEXT("towers")) || Only.Contains(FString::Printf(TEXT("kind%d"), K))) Kinds.Add(K);
		if (Kinds.Num())
		{
			FSheet& T = Sheets.AddDefaulted_GetRef(); T.Name = TEXT("towers"); T.Wide = Kinds.Num() < Tide::Kinds ? 310 : 230; T.High = 230; T.Low = .3f;
			for (int32 K : Kinds) for (const auto& S : Steps) T.Who.Add(FString::Printf(TEXT("t%d-%d%d"), K, S[0], S[1]));
			T.Put = [Tower, Kinds](Tide::Match& M, int32 I, Tide::Point P) { Tide::Structure& S = Tower(M, P); S.Type = Kinds[I / 5]; S.A = Steps[I % 5][0]; S.B = Steps[I % 5][1]; };
		}
		if (Want(TEXT("merged")))
		{
			FSheet& F = Sheets.AddDefaulted_GetRef(); F.Name = TEXT("merged"); F.Wide = 300; F.High = 300; F.Low = .3f;
			for (int K = 0; K < Tide::Merges; ++K) F.Who.Add(FString::Printf(TEXT("m%d"), K));
			F.Put = [Tower](Tide::Match& M, int32 I, Tide::Point P) { Tide::Structure& S = Tower(M, P); S.Type = Tide::Recipes[I].A; S.A = 3; S.Mate.Type = Tide::Recipes[I].B; S.Mate.A = 3; S.Merge = I; };
		}
		const auto Rider = [](Tide::Match& M, int Type, int Way, Tide::Point P) { Tide::Unit U; U.Type = Type; U.Way = Way; U.Pos = P; U.Along = 200; U.Id = unsigned(M.Pack.size()) + 1; U.Health = U.Max = 1; U.Ashore = true; U.Shown = 9; M.Pack.push_back(U); };
		// Eight directions of everybody. Prefix tells the clothes apart: a crowd of twins looks odd.
		const auto Riders = [&](const TCHAR* Name, TArray<int> Types, float Cell, int Frames, const TCHAR* Prefix = TEXT("r"), float Clothes = .3f)
		{
			FSheet& S = Sheets.AddDefaulted_GetRef(); S.Name = Name; S.Wide = S.High = Cell; S.Low = .3f; S.Frames = Frames; S.Clothes = Clothes;
			for (int T : Types) for (int W = 0; W < 8; ++W) S.Who.Add(FString::Printf(TEXT("%s%d-%d"), Prefix, T, W));
			S.Put = [Rider, Types](Tide::Match& M, int32 I, Tide::Point P) { Rider(M, Types[I / 8], I % 8, P); };
		};
		if (Want(TEXT("riders")) || Want(TEXT("crowd")))
		{
			Riders(TEXT("riders"), { Tide::Surfer, Tide::Kid, Tide::Rubber, Tide::Leader, Tide::Mum, Tide::Noodles, Tide::Sneak, Tide::Twins, Tide::Lullaby, Tide::Builder, Tide::Melon, Tide::Comber, Tide::Chain }, 120, 4);
			Riders(TEXT("others"), { Tide::Surfer, Tide::Kid }, 120, 4, TEXT("s"), .55f);
			Riders(TEXT("more"), { Tide::Surfer, Tide::Kid }, 120, 4, TEXT("u"), .85f);
			Riders(TEXT("wide"), { Tide::Heavy, Tide::Carrier, Tide::Pans, Tide::Roller, Tide::Egg }, 180, 4);
		}
		if (Want(TEXT("riders")))
		{
			Riders(TEXT("high"), { Tide::Kite, Tide::Balloon }, 330, 1);
			Riders(TEXT("nests"), { Tide::Castle }, 240, 1);
		}
		if (Want(TEXT("bosses"))) Riders(TEXT("bosses"), { Tide::Van, Tide::Captain, Tide::Shark, Tide::Giant, Tide::Thermidor, Tide::Brenda, Tide::Baggage, Tide::Klaus, Tide::Gouda, Tide::King }, 340, 2);
		if (Want(TEXT("heroes")))
		{
			FSheet& S = Sheets.AddDefaulted_GetRef(); S.Name = TEXT("heroes"); S.Wide = S.High = 170; S.Low = .36f;
			for (int K = 0; K < Tide::Heroes; ++K) S.Who.Add(FString::Printf(TEXT("h%d"), K));
			S.Put = [Tower](Tide::Match& M, int32 I, Tide::Point P) { Tide::Structure& T = Tower(M, P); T.Star = I; T.Role = I; };
		}
		if (Want(TEXT("tank"))) for (int K = 0; K < 3; ++K)
		{
			FSheet& S = Sheets.AddDefaulted_GetRef(); S.Name = FString::Printf(TEXT("tank%d"), K); S.Wide = 420; S.High = 400; S.Low = .3f; S.Who.Add(S.Name);
			S.Put = [K](Tide::Match& M, int32, Tide::Point) { M.Life = K == 0 ? 20 : K == 1 ? 10 : 3; };
		}
	}

	/** Straight roads in eight directions, from the right and on clockwise as seen on the board. */
	static void Lay(Tide::Match& M, Tide::Point Tank)
	{
		M = Tide::Match(); M.Full = 20; M.Life = 20; M.Roads.clear();
		for (int W = 0; W < 8; ++W)
		{
			const float A = W * PI / 4; Tide::Trail R;
			const Tide::Point From = Tank - Tide::Point{ FMath::Cos(A) * 2000, FMath::Sin(A) * 2000 };
			R.Nodes = { From, Tank }; R.Lengths = { 0, 2000 }; R.Length = 2000; M.Roads.push_back(R);
		}
		M.Road = M.Roads[0];
	}

	static void Tick(UWorld* World, ELevelTick, float)
	{
		if (!World || !World->IsGameWorld() || !Tide::InLevel(World)) return;
		APlayerController* Player = World->GetFirstPlayerController();
		if (!Player) return;
		if (!bReady)
		{
			if (++Waited < 12) return;
			ATideWorld* Usual = ATideWorld::Get(World);
			if (!Usual) return;
			Usual->SetActorTickEnabled(false);
			for (TActorIterator<ATideCrew> It(World); It; ++It) It->Destroy();
			for (TActorIterator<ATideLand> It(World); It; ++It) Land = *It;
			if (!Land.IsValid()) Land = World->SpawnActor<ATideLand>();
			Cam = World->SpawnActor<ACameraActor>();
			Cam->GetCameraComponent()->bConstrainAspectRatio = false;
			bReady = true; Waited = 0;
		}
		if (Player->GetViewTarget() != Cam.Get()) Player->SetViewTarget(Cam.Get());
		const FVector2D Pixels = Size(World);
		if (bIsles)
		{
			if (bNew) { Land->Show(Isle); bNew = false; Waited = 0; }
			const Tide::Lens L = Tide::Lens::Frame(View == 1);
			Aim(L, L.V, 0, Pixels);
			if (FAssetCompilingManager::Get().GetNumRemainingAssets() > 0) { Waited = 0; return; } // unfinished ones are grey
			if (++Waited < (View ? 12 : 42)) return;
			Waited = 0;
			Shoot(FString::Printf(TEXT("isle%d-%s"), Isle, View ? TEXT("pick") : TEXT("play")));
			if (++View < 2) return;
			View = 0; bNew = true;
			if (++Isle >= Tide::Maps) bIsles = false;
			return;
		}
		const Tide::Lens L = Tide::Lens::Frame(false);
		// The middle of the sheet lies where the play camera looks, and the camera goes back and gets a longer lens.
		const Tide::Point Mid = L.Under(0, 0);
		const double Deep = L.Project(Mid).Deep, V = L.V / Zoom / Far * Pixels.Y / 1080;
		if (!Floor.IsValid())
		{
			if (++Waited < 4) return; // the last picture of an island is still being written
			Land->Show(0); Land->Clear();
			for (TActorIterator<AExponentialHeightFog> It(World); It; ++It) It->GetComponent()->SetVisibility(false);
			for (TActorIterator<ADirectionalLight> It(World); It; ++It) if (auto* Sun = Cast<UDirectionalLightComponent>(It->GetLightComponent())) { Sun->SetDynamicShadowDistanceMovableLight(150000.f); Sun->SetDynamicShadowCascades(3); Sun->SetCascadeDistributionExponent(1.f); }
			Floor = World->SpawnActor<AStaticMeshActor>();
			Floor->SetMobility(EComponentMobility::Movable);
			Floor->GetStaticMeshComponent()->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane")));
			Floor->SetActorScale3D(FVector(1200, 1200, 1));
			float Z = 0; if (FParse::Value(FCommandLine::Get(), TEXT("TideFloor="), Z)) Floor->SetActorLocation(FVector(0, 0, Z));
			Dye = UMaterialInstanceDynamic::Create(LoadObject<UMaterialInterface>(nullptr, TEXT("/Engine/BasicShapes/BasicShapeMaterial.BasicShapeMaterial")), World);
			Dye->AddToRoot(); Floor->GetStaticMeshComponent()->SetMaterial(0, Dye);
			Crew = World->SpawnActor<ATideCrew>();
			bNew = true; Waited = 0;
		}
		Aim(L, V, Deep * (Far - 1), Pixels);
		if (At > Sheets.Num()) { if (++Waited > 6) FPlatformMisc::RequestExit(false); return; }
		// The last sheet is empty: only the two floors.
		const bool bEmpty = At == Sheets.Num();
		const FSheet None, &S = bEmpty ? None : Sheets[At];
		const float PxW = float(S.Wide * Zoom * Pixels.Y / 1080), PxH = float(S.High * Zoom * Pixels.Y / 1080);
		const int32 Cols = FMath::Max(int32(Pixels.X / PxW), 1), Rows = FMath::Max(int32(Pixels.Y / PxH), 1), Each = Cols * Rows;
		if (bNew && !bEmpty && FPaths::FileExists(To / FString::Printf(TEXT("%s-%d-%d-1.png"), *S.Name, Page, S.Frames - 1)))
		{
			// A run that broke off goes on where it was.
			if ((++Page) * Each >= S.Who.Num()) { Page = 0; ++At; }
			return;
		}
		if (bNew)
		{
			bNew = false; Waited = 0;
			// Where a place of the picture is on the floor, through the longer lens.
			const FVector Eye = Cam->GetActorLocation(), Turn = Cam->GetActorRotation().Vector();
			const FVector Up = FRotationMatrix(Cam->GetActorRotation()).GetScaledAxis(EAxis::Z);
			const auto Under = [&](float X, float Y) { const FVector Way = Turn + FVector::RightVector * ((X - Pixels.X * .5) / (Pixels.Y * .5) * V) - Up * ((Y - Pixels.Y * .5) / (Pixels.Y * .5) * V); return Tide::Board(Eye - Way * (Eye.Z / Way.Z)); };
			const bool bTank = S.Name.StartsWith(TEXT("tank"));
			Lay(Match, bTank ? Under((Cols / 2 + .5f) * PxW, (Rows / 2 + 1 - S.Low) * PxH) : Tide::Point{ 740, 9000 });
			FString Note = FString::Printf(TEXT("%s-%d %d %.3f %.1f %.1f %.3f"), *S.Name, Page, S.Frames, Pixels.Y / 1080 * Zoom * L.Scale(Deep) / L.Scale(Deep), PxW, PxH, S.Low);
			for (int32 I = 0; I < Each && Page * Each + I < S.Who.Num(); ++I)
			{
				const float X = bTank ? (Cols / 2 + .5f) * PxW : (I % Cols + .5f) * PxW, Y = bTank ? (Rows / 2 + 1 - S.Low) * PxH : (I / Cols + 1 - S.Low) * PxH;
				S.Put(Match, Page * Each + I, Under(X, Y));
				Note += FString::Printf(TEXT(" %s:%.1f:%.1f"), *S.Who[Page * Each + I], X, Y);
			}
			if (!bEmpty) Line(Note);
			Crew->Setup(&Match, Tide::Cm, [](Tide::Point P) { return Tide::Place(P, 0); });
			// The puff of foam they come with has to pass, and kites have to rise.
			for (int32 I = 0; I < 90; ++I) { for (Tide::Unit& U : Match.Pack) U.Along += Tide::Visitors[U.Type].Pace * .05f; Crew->Show(.05f); }
			Frame = Tint = 0;
		}
		Dye->SetVectorParameterValue("Color", Tint ? FLinearColor(.42f, .16f, .42f) : FLinearColor(.16f, .42f, .16f));
		Crew->Pose(float(Frame) / S.Frames, S.Clothes);
		Crew->Show(0.f);
		if (FAssetCompilingManager::Get().GetNumRemainingAssets() > 0) { Waited = 0; return; } // unfinished ones are grey
		if (++Waited < (Tint || Frame ? 6 : 12)) return;
		Waited = 0;
		Shoot(bEmpty ? FString::Printf(TEXT("floor-%d"), Tint) : FString::Printf(TEXT("%s-%d-%d-%d"), *S.Name, Page, Frame, Tint));
		if (++Tint < 2) return;
		Tint = 0;
		if (++Frame < S.Frames) return;
		Frame = 0; bNew = true;
		if ((++Page) * Each < S.Who.Num()) return;
		Page = 0; ++At;
		if (At > Sheets.Num()) Waited = 0;
	}

	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		if (!FParse::Value(FCommandLine::Get(), TEXT("TideSprites="), To)) return;
		FFileHelper::LoadFileToStringArray(Notes, *(To / TEXT("sheets.txt")));
		FParse::Value(FCommandLine::Get(), TEXT("TideFar="), Far);
		FParse::Value(FCommandLine::Get(), TEXT("TideFrom="), Isle);
		FString Only; FParse::Value(FCommandLine::Get(), TEXT("TideOnly="), Only);
		Fill(Only);
		FWorldDelegates::OnWorldTickStart.AddStatic(&Tick);
	});
}
#endif
