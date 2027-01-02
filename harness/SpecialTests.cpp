// Tests for single special enemies, where a round of the robot can't show what matters.
// The lullaby singer: he puts a tower to sleep, but not one the car stands beside, because that one would wake in the same moment.
// Excess Baggage: as the small suitcase it bites a car that stands beside it and hangs on its bumper. The robot never drives that close.
// Run with: python3 harness/harness.py specials
#include "Stage.h"
#include "Arsenal.h"
#include "CarModels.h"
#include "FlopCrater.h"
#include "SoundBoard.h"
#include "MapMusic.h"
#include "Trucks.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "FreshBosses.h"
#include "GameData.h"
#include "Misc/CommandLine.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "PutBack.h"
#include "SpecialEnemies.h"
#include "TowerActor.h"
#include "TowerAct.h"
#include <algorithm>
#include <cctype>
#include <cstdio>
#include <functional>
#include <set>
#include <string>
#include <vector>

namespace
{
	std::vector<std::string> Failed;
	void Expect(bool bCond, const std::string& Msg) { if (!bCond) Failed.push_back(Msg); }
	constexpr float Dt = 1.f / 30.f;

	struct FSong
	{
		UWorld* W = nullptr; ARoundGame* R = nullptr; ATowerActor* Tower = nullptr;
		FSpecialEnemies& Special() const { return R->Crowd()->Special; }
		/** Asleep right now. */
		bool Naps() const { return Special().Naps.ContainsByPredicate([](const FSpecialEnemies::FNap& N) { return !N.bAwake; }); }
		/** Somebody is in the middle of his song. */
		const FSpecialEnemies::FJob* Sings() const { for (const TPair<int32, FSpecialEnemies::FJob>& J : Special().Jobs) if (J.Value.Is == ESpecialJob::Singer && J.Value.Phase == 1) return &J.Value; return nullptr; }
		void CarBeside() const { R->Car()->SetActorLocation(Tower->GetActorLocation() + FVector(500, 0, 120)); }
	};

	/** One water cannon on this site of the coast, a wave that is only singers along the first road, and the car where it starts. */
	FSong Open(int32 Site)
	{
		FSong S;
		S.W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), 11);
		for (TActorIterator<AActor> It(S.W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(S.W->GetFirstPlayerController());
		S.R = PC ? PC->GetRound() : nullptr;
		if (!S.R) return S;
		FRoundSetup Setup;
		Setup.Difficulty = "Medium"; Setup.Towers = { "WaterCannon" };
		S.R->UseSetup(Setup);
		S.R->Restart();
		S.R->SkipTo(9);
		if (Site >= S.R->Map().Sites.Num() || !TowerFit::Fits(*S.R, S.R->Map().Sites[Site], "WaterCannon")) return S;
		S.R->Xp = 100000;
		S.R->Build(Site, "WaterCannon");
		S.Tower = S.R->TowerAt(Site);
		S.R->StartWave();
		S.R->SkipQueue();
		const float Long = S.R->Map().Roads[0].Length();
		for (float Along = 30.f; Along < Long - 30.f; Along += 25.f) S.R->Crowd()->Spawn("Lullaby", 0, Along, 0.f, 200.f, 0.f);
		return S;
	}

	void Plurals()
	{
		Expect(SRoundScreens::Many("SurferKitchen") == TEXT("Surfers in kitchen armor"), "plural goes before in");
		Expect(SRoundScreens::Many("SurferNoodles") == TEXT("Surfers with pool noodles"), "noodles are already plural, the surfer isn't");
		Expect(SRoundScreens::Many("SurferLeader") == TEXT("Surfer leaders"), "plural goes after leader");
		Expect(SRoundScreens::Many("Twins") == TEXT("Get-along twins"), "the twins are already plural");
		Expect(SRoundScreens::Many("SurferKing") == TEXT("Surfer king"), "one boss");
	}

	void GroundContact(bool bHaveMap)
	{
		const float Height = FCarModel::Of("BumperCar").HullHeight;
		Expect(PutBack::PlacementHeight(Height, true) == Height && PutBack::PlacementHeight(Height, false) == Height + 14.f, "only grounded swaps start at rest");
		const FVector Normal = FVector(-.1, 0., 1.).GetSafeNormal();
		const FVector Uphill(610, 0, 61);
		Expect(FMath::Abs(PutBack::AboveRest(Uphill + Normal * Height, Uphill, Normal, Height)) < .01f, "61 cm of road rise is not a hop");
		Expect(PutBack::AboveRest(Uphill + Normal * (Height + 26.f), Uphill, Normal, Height) > 25.f, "a real hop on the same slope still fails");
		if (!bHaveMap) return;
		FSong Scene = Open(0);
		if (!Scene.R || !Scene.R->Arms()) { Expect(false, "coast and ground available"); return; }
		AArsenal& Arms = *Scene.R->Arms();
		// On the beach, the two halves have one metre between their origins and a shared seam.
		const FVector2f XY(-19600.f, -4000.f);
		FQuat Tilt;
		const FVector Foot(XY.X, XY.Y, Arms.FloorAndSlope(XY, 300.f, Tilt));
		FTransform Left(Foot - FVector(50, 0, 0)), Right(Foot + FVector(50, 0, 0));
		Expect(Arms.RestOnSlope(Left, Foot, 5.f) && Arms.RestOnSlope(Right, Foot, 5.f), "both halves on the ground");
		Expect(FVector::Dist(Left.TransformPosition(FVector(50, 0, 0)), Right.TransformPosition(FVector(-50, 0, 0))) < .01, "shirt stays joined on a slope");
		Expect(FMath::Abs(Left.GetLocation().Z - Right.GetLocation().Z) > 1., "the uphill half rises");
		ABuggyPawn* Car = Scene.R->Car();
		if (!Car) { Expect(false, "the starting buggy"); return; }
		Car->PlaceAt(Foot, FVector::ForwardVector, 14.f);
		Car->State.GroundedWheels = 4;
		Car->State.bDrifting = Car->Sim.State.bDrifting = true;
		Car->State.SlipAngle = -40.f;
		const FVector Before = Car->GetActorLocation();
		const FCarModel& Low = FCarModel::Of("BumperCar");
		FVector Road, Up;
		const bool bHit = PutBack::Floor(*Scene.W, Before, 20000.f, Low.HullHeight + Low.Roof.Z + Low.RoofSize.X, FCollisionQueryParams(NAME_None, true, Car), Road, Up);
		Car->DriveThis(Low.Name);
		Expect(bHit && FMath::Abs(PutBack::AboveRest(Car->GetActorLocation(), Road, Up, Height)) < .1f, "the live swap puts the bumper car at its ride height");
		Expect(Car->GetState().bDrifting && Car->GetState().SlipAngle == -40.f, "the swap keeps drift and slip");
		Car->DriveThis("Buggy");
		FTransform Flying(Foot + FVector(0, 0, 200));
		const FVector High = Flying.GetLocation();
		Expect(!Arms.RestOnSlope(Flying, High, 5.f) && FVector::Dist(Flying.GetLocation(), High) < .01, "a raised chest stays above the ground");
	}

	void Singer(bool bHaveMap)
	{
		if (!bHaveMap) { std::puts("        (no coast map here, so nothing was tried)"); return; }
		// The first site where a singer on the first road finds the tower, with the car far away.
		int32 Site = INDEX_NONE;
		float SleptAfter = 0.f;
		for (int32 s = 0; s < 40 && Site == INDEX_NONE; ++s)
		{
			FSong S = Open(s);
			if (!S.R) { Expect(false, "a round on the coast"); return; }
			if (!S.Tower || FVector::Dist2D(S.Tower->GetActorLocation(), S.R->Car()->GetActorLocation()) < 4000.) continue;
			for (float T = 0.f; T < 30.f && Site == INDEX_NONE; T += Dt) { S.W->Step(Dt); if (S.Naps()) { Site = s; SleptAfter = T; } }
		}
		Expect(Site != INDEX_NONE, "with the car far away a singer puts a tower to sleep");
		if (Site == INDEX_NONE) return;
		std::printf("        site %d: asleep after %.1f s with the car far away\n", Site, SleptAfter);
		{
			// The car beside the tower from the start: nobody sings for it, and it never sleeps.
			FSong S = Open(Site);
			bool bSang = false, bSlept = false;
			for (float T = 0.f; T < SleptAfter + 15.f; T += Dt) { S.CarBeside(); S.W->Step(Dt); bSang |= S.Sings() != nullptr; bSlept |= S.Special().Naps.Num() > 0; }
			Expect(!bSang, "nobody sings for a tower the car stands beside");
			Expect(!bSlept, "and that tower never falls asleep");
		}
		{
			// The car comes during the song: the song ends without a nap.
			FSong S = Open(Site);
			bool bCame = false, bSlept = false;
			float Since = 0.f;
			for (float T = 0.f; T < SleptAfter + 15.f; T += Dt)
			{
				if (!bCame && S.Sings() && S.Sings()->Timer > 1.f) bCame = true;
				if (bCame) { S.CarBeside(); Since += Dt; }
				S.W->Step(Dt);
				bSlept |= S.Special().Naps.Num() > 0;
				if (bCame && Since > 6.f) break;
			}
			Expect(bCame, "a song was under way when the car came");
			Expect(!bSlept, "the car comes during the song: the tower stays awake");
			Expect(!S.Sings(), "and the singer walks on");
		}
	}
}

namespace
{
	void Baggage(const std::string& Maps)
	{
		if (Maps.empty() || !FStage::LoadMap(Maps, TEXT("Airport"))) { std::puts("        (no airport map here, so nothing was tried)"); return; }
		UWorld* W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), 11);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		Expect(R != nullptr, "a round on the airport");
		if (!R) return;
		FRoundSetup Setup;
		Setup.Map = "Airport"; Setup.Difficulty = "Medium";
		R->UseSetup(Setup);
		R->Restart();
		R->SkipTo(9);
		R->StartWave();
		R->SkipQueue();
		ACrowd& Crowd = *R->Crowd();
		const int32 Id = Crowd.Spawn("ExcessBaggage", 0, R->Map().Roads[0].Length() * 0.5f, 0.f, 1.f, 1.f).Id;
		const auto Boss = [&]() -> FSurfer* { for (FSurfer& S : Crowd.Surfers) if (S.Id == Id && !S.bDead) return &S; return nullptr; };
		ABuggyPawn* Car = R->Car();
		const FVector Home = Car->GetActorLocation();
		const float Rests = float(Home.Z) - Crowd.Ground(FVector2f(Home.X, Home.Y), Home.Z);
		// Hurt it until it has burst twice and only the small suitcase is left.
		int32 Stage = 0;
		for (float T = 0.f; T < 60.f && Stage < 2; T += Dt)
		{
			FSurfer* S = Boss();
			if (!S) break;
			const FFreshBosses::FMind* M = Crowd.Fresh.Find(*S);
			Stage = M ? M->Stage : 0;
			if (M && M->bArrived && M->Does.IsNone() && Stage < 2) S->Health = FMath::Min(S->Health, S->MaxHealth * (Stage ? 0.17f : 0.49f));
			W->Step(Dt);
		}
		Expect(Stage == 2, "hurt enough, it bursts twice and the small suitcase is left (stage " + std::to_string(Stage) + ")");
		if (Stage != 2) return;
		// The car beside it, on its wheels.
		bool bBit = false, bHung = false;
		float CarWas = R->Health, BiteCost = 0.f, HangCost = 0.f, HungFor = 0.f;
		for (float T = 0.f; T < 40.f; T += Dt)
		{
			FSurfer* S = Boss();
			if (!S) break;
			const FFreshBosses::FMind* M = Crowd.Fresh.Find(*S);
			const FName Does = M ? M->Does : NAME_None;
			if (Does != "Hang" && R->GapToCar(S->Pos) > 200.f)
			{
				const FVector2f At(S->Pos.X + 330., S->Pos.Y);
				Car->SetActorLocation(FVector(At.X, At.Y, Crowd.Ground(At, S->Pos.Z) + Rests));
			}
			W->Step(Dt);
			const float Lost = FMath::Max(CarWas - R->Health, 0.f); CarWas = R->Health;
			bBit |= Does == "Bite"; bHung |= Does == "Hang";
			if (Does == "Bite") BiteCost += Lost;
			if (Does == "Hang") { HangCost += Lost; HungFor += Dt; }
			if (bHung && Does != "Hang" && Does != "Bite") break;
		}
		std::printf("        bite cost the car %.1f, then it hung on for %.1f s and cost %.1f more\n", BiteCost, HungFor, HangCost);
		Expect(bBit, "the small suitcase bites a car that stands beside it");
		Expect(bHung, "and hangs on its bumper");
		Expect(!bHung || (HungFor > 1.f && HungFor < 9.5f), "it lets go by itself after the seconds in the table");
		Expect(!bHung || BiteCost + HangCost > 0.f, "biting and hanging cost the car something");
	}
}

#include "GameplaySounds.inl"

namespace
{
	void NewSongs()
	{
		using M = FMapMusic;
		const auto Plays = [](const char* Map, int32 Wave, bool bLast = false) { return ToUtf8(*M::Layer(M::PieceFor(FName(Map), Wave, bLast), 0).ToString()); };
		const auto Is = [](const std::string& Got, const std::string& Want, const char* When) { Expect(Got == Want, std::string(When) + ": " + Got + " and not " + Want); };
		const bool bOwnWas = M::bOwnSongs;
		M::bOwnSongs = true;
		for (const char* Map : { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" })
		{
			std::string Piece = "music_" + std::string(std::string(Map) == "Coast" ? "battle" : Map);
			std::transform(Piece.begin(), Piece.end(), Piece.begin(), [](unsigned char C) { return char(std::tolower(C)); });
			Is(Plays(Map, 1), Piece + (std::string(Map) == "Moon" ? "_1_groove" : "_own_1_groove"), Map);
			Is(Plays(Map, 2), Piece + "_b_own_1_groove", Map);
			// Without the files the one from Flow Music plays, and without that one the map's first piece.
			const int32 Own = M::PieceFor(FName(Map), 2, false), New = M::Instead(FName(Map), Own);
			Is(ToUtf8(*M::Layer(New, 0).ToString()), Piece + "_b_new_1_groove", "instead of the game's own");
			Is(ToUtf8(*M::Layer(M::Instead(FName(Map), New), 0).ToString()), Piece + "_b_1_groove", "instead of both");
		}
		Expect(M::IsFor("music_ship_own_5_boss", "Ship") && !M::IsFor("music_ship_new_5_boss", "Ship") && !M::IsFor("music_ship_own_5_boss", "Corn"), "only the game's own songs are loaded while they play");
		M::bOwnSongs = false;
		Is(Plays("Ship", 1), "music_ship_new_1_groove", "the ship starts with its new song");
		Is(Plays("Ship", 2), "music_ship_b_new_1_groove", "every second wave plays its second new song");
		Is(Plays("Ship", 10, true), "music_ship_new_1_groove", "the last wave plays the first piece");
		Is(Plays("Coast", 1), "music_battle_new_1_groove", "the coast has its new song too");
		Is(Plays("Coast", 2), "music_battle_b_new_1_groove", "and its second one");
		for (const char* Map : { "Redwater", "Dam", "Corn", "Airport", "Ski" })
		{
			std::string Piece = "music_" + std::string(Map);
			std::transform(Piece.begin(), Piece.end(), Piece.begin(), [](unsigned char C) { return char(std::tolower(C)); });
			Is(Plays(Map, 1), Piece + "_new_1_groove", Map);
			Is(Plays(Map, 2), Piece + "_b_new_1_groove", Map);
		}
		Is(Plays("Moon", 1), "music_moon_1_groove", "the moon keeps its first piece");
		Is(Plays("Moon", 2), "music_moon_b_new_1_groove", "and has a new second one");
		std::set<std::string> Names;
		for (int32 i = 0; i < M::Pieces; ++i) for (int32 k = 0; k < M::Layers; ++k) Names.insert(ToUtf8(*M::Layer(i, k).ToString()));
		Expect(int32(Names.size()) == M::Pieces * M::Layers && !Names.count("None"), "every piece has five layers of its own");
		Expect(M::IsFor("music_ship_new_5_boss", "Ship") && !M::IsFor("music_ship_5_boss", "Ship") && !M::IsFor("music_ship_new_5_boss", "Corn"), "only the pieces that play are loaded");
		const int32 New = M::PieceFor("Ship", 1, false), Old = M::Instead("Ship", New), Older = M::Instead("Ship", Old);
		Is(ToUtf8(*M::Layer(Old, 0).ToString()), "music_ship_1_groove", "without the new files the earlier piece plays");
		Is(ToUtf8(*M::Layer(Older, 0).ToString()), "music_battle_b_1_groove", "without those the borrowed one");
		Is(ToUtf8(*M::Layer(M::Instead("Ship", M::PieceFor("Ship", 2, false)), 0).ToString()), "music_ship_b_1_groove", "the same for the second one");
		Expect(M::Title() == "music_title" && M::IsFor("music_title", "Ship") && !M::IsFor("music_title_new", "Ship"), "the menus keep their music while the new song isn't imported");
		M::bOwnSongs = bOwnWas;
	}
}

int TestSpecials(const std::string& Repo, const std::string& Maps)
{
	FCommandLine::Set(FString(("-DataDir=" + Repo + "/data").c_str()));
	FStage::Wake(Repo);
	FGameData::Reload();
	const bool bHaveMap = !Maps.empty() && FStage::LoadMap(Maps, TEXT("Coast"));
	struct FCase { const char* Name; std::function<void()> Run; };
	const std::vector<FCase> Cases = { { "enemy_plurals", Plurals }, { "new_songs", NewSongs }, { "ground_contact", [&] { GroundContact(bHaveMap); } }, { "gameplay_sounds", [&] { GameplaySounds(bHaveMap); } }, { "lullaby_singer_and_the_car", [&] { Singer(bHaveMap); } }, { "excess_baggage_bites_and_hangs", [&] { Baggage(Maps); } } };
	int32 Bad = 0;
	for (const FCase& C : Cases)
	{
		Failed.clear();
		C.Run();
		std::printf("  %s  %s\n", Failed.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failed) std::printf("        - %s\n", F.c_str());
		Bad += !Failed.empty();
	}
	std::printf("\nSpecial enemy tests: %d passed, %d failed\n", int32(Cases.size()) - Bad, Bad);
	return Bad ? 1 : 0;
}
