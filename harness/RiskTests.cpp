// Effect-asserting integration tests for the top riskiest untested gameplay areas:
// rewards & unlocks (Profile), garage & stat scaling (Profile + CarStart),
// mid-round save fidelity & CashIn (RoundSave), evolutions/merges/2-min decline cooldown
// (Loadout + LootField), tank 60s cap + Lifeguard rescue + EndBossEndsRound (RoundGame),
// classic & fresh boss stages/attacks (Bosses + BossMoves + FreshBosses + FreshFights),
// merged tower combat effect (MergedTowers + MergedCrowds), TowTruck towing (TowTower),
// and Finds (Wheel blessings/curses, 4-wheel ShoppingCart unlock, Gnorman secret tower).
// Since the second reading (docs/findings/second-reader.md) also three mistakes it found: chests right after the round's
// clock started again (LootField), the Dance Floor's Drop after its effect went off, and Gnorman on the Tow Truck's hook.
// Every test asserts the real gameplay effect (never merely absence of crash).
// Each test runs in a forked child process after loading Coast once.
#include "Stage.h"
#include "Arsenal.h"
#include "Birds.h"
#include "BossMoves.h"
#include "AttackMarks.h"
#include "CornCritics.h"
#include "CornField.h"
#include "InstancePool.h"
#include "MapTables.h"
#include <array>
#include "BuggyPawn.h"
#include "CarStart.h"
#include "Components/PointLightComponent.h"
#include "Crowd.h"
#include "CrowdFast.h"
#include "Endless.h"
#include "EndlessScreen.h"
#include "FastMode.h"
#include "LowVramPool.h"
#include "TankHats.h"
#include "GameSettings.h"
#include "BuggySim.h"
#include "CalmScreen.h"
#include "Engine/GameInstance.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Finds.h"
#include "FirstHour.h"
#include "FlyerFacts.h"
#include "FreshBosses.h"
#include "GameData.h"
#include "GarageDoors.h"
#include "GarageLight.h"
#include "GuestQueue.h"
#include "Loadout.h"
#include "LootField.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "Moments.h"
#include "MoveBoxes.h"
#include "Misc/CommandLine.h"
#include "Problems.h"
#include "OneGame.h"
#include "PhoneHeat.h"
#include "PhonePicture.h"
#include "Profile.h"
#include "PuffField.h"
#include "Problems.h"
#include "Sea.h"
#include "DrainFlood.h"
#include "DriveCamera.h"
#include "EngineSound.h"
#include "FadingAir.h"
#include "HomeCars.h"
#include "NewCarLooks.h"
#include "PipeDreamShows.h"
#include "PuffField.h"
#include "RaceBelts.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceLean.h"
#include "RaceRival.h"
#include "RaceRunUp.h"
#include "RaceScreens.h"
#include "RaceSound.h"
#include "RaceTrack.h"
#include "Trucks.h"
#include "PropArt.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "RoundRules.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundScreens.h"
#include "SharedSettings.h"
#include "SharpUpscalePage.h"
#include "ShoreKit.h"
#include "SignRoom.h"
#include "SunShadows.h"
#include "SpeedSwitches.h"
#include "TankActor.h"
#include "WeaponLightningLink.h"
#include "Newcomers.h"
#include "TowTower.h"
#include "MaxAct.h"
#include "NewCars.h"
#include "PathLines.h"
#include "TowerShadows.h"
#include "TowerSquares.h"
#include "TowerActor.h"
#include "TowerSale.h"
#include "TowerSigns.h"
#include "BuildUndo.h"
#include "TowerAct.h"
#include "FxField.h"
#include "GlareAct.h"
#include "WeaponStormGrid.h"
#include "WeaponTells.h"
#include "ViewCull.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "DamFinale.h"
#include "Items.h"
#include "PuffField.h"
#include "RoundClock.h"
#include "Surprises.h"
#include "TunePanel.h"
#include "WhistlerAct.h"
#include <set>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <functional>
#include <map>
#include <string>
#include <signal.h>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace
{
	static std::vector<std::string> Failures;

	static void Expect(bool bCond, const std::string& Msg)
	{
		if (!bCond) Failures.push_back(Msg);
	}

	static bool Finite3(const FVector& V)
	{
		return std::isfinite(V.X) && std::isfinite(V.Y) && std::isfinite(V.Z);
	}

	static ARoundGame* FindRound(UWorld* World)
	{
		for (TActorIterator<ARoundGame> It(World); It; ++It) return *It;
		return nullptr;
	}

	static void StepWorld(UWorld* World, float Seconds, float Dt = 1.f / 60.f)
	{
		const int32 Steps = FMath::Max(1, FMath::RoundToInt(Seconds / Dt));
		for (int32 i = 0; i < Steps && !FStage::bQuit; ++i) World->Step(Dt);
	}

	static std::string FreshDir(const char* Tag)
	{
		const std::string Dir = "/tmp/wb-risk-" + std::to_string(getpid()) + "-" + Tag;
		std::error_code Ec;
		std::filesystem::remove_all(Dir, Ec);
		std::filesystem::create_directories(Dir, Ec);
		return Dir;
	}

	static UProfile* MakeFreshProfile(const std::string& Repo, const std::string& Dir)
	{
		const std::string Cmd = "-DataDir=" + Repo + "/data -ProfileDir=" + Dir;
		FCommandLine::Set(FString(Cmd.c_str()));
		(void)FGameData::Get();
		UGameInstance* GI = NewObject<UGameInstance>();
		UProfile* Prof = NewObject<UProfile>(GI);
		FSubsystemCollectionBase Dummy;
		Prof->Initialize(Dummy);
		return Prof;
	}

	static UWorld* OpenCleanCoast(ARoundGame*& OutRound, ABuggyPawn*& OutCar, int32 Seed, const char* Tag)
	{
		const std::string Dir = FreshDir(Tag);
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* World = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=%d -ProfileDir=%s"), Seed, UTF8_TO_TCHAR(Dir.c_str())), Seed);
		OutRound = FindRound(World);
		Expect(OutRound != nullptr, std::string(Tag) + ": RoundGame not found");
		if (!OutRound) return World;
		OutCar = OutRound->Car();
		Expect(OutCar != nullptr, std::string(Tag) + ": BuggyPawn not found");
		if (!OutCar) return World;
		if (OutRound->Arms())
		{
			OutRound->Arms()->Load.Weapons.Reset();
			OutRound->Arms()->Load.Effects.Reset();
			OutRound->Arms()->Load.AddUp();
			OutRound->Arms()->Refresh();
		}
		OutRound->Xp = 50000;
		OutRound->Health = OutRound->MaxHealth = 5000.f;
		OutRound->TankHealth = OutRound->TankMax = 5000.f;
		StepWorld(World, 0.1f);
		return World;
	}

	static void TestRaceItemWarnings()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 51, "race_item_arrows");
		if (!Round || !Car) return;
		auto* D = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		D->Phase = ERacePhase::Race;
		D->PlayerId = 0;
		D->Racers.SetNum(2);
		D->Racers[1].Id = 1;
		FRacer& Me = D->Racers[0];
		Me.Id = 0; Me.Car = Car; Me.bPlayer = true; Me.Pos = Car->GetActorLocation(); Me.Spot.S = 100.f;
		FRaceThing& T = D->Things.AddDefaulted_GetRef();
		T.Kind = ERaceItem::Gull; T.Target = 0; T.Owner = 1;
		T.Look = NewObject<USceneComponent>(D);
		T.Pos = Me.Pos + FVector(7500, 0, 210);
		D->DrawItems(.01f);
		D->MakeWarnings();
		const FVector Shown = T.Look->GetComponentLocation();
		Expect(Shown.Z > T.Pos.Z + 650. && D->GetWarnings().Num() == 1 && D->GetWarnings()[0].At == Shown,
			"camera visibility is tested at the flying gull, not below it");
		T.Kind = ERaceItem::Wave; T.S = Me.Spot.S - 2.f; T.U = Me.Spot.U; T.Look = nullptr;
		D->MakeWarnings();
		Expect(D->GetWarnings().Num() == 1, "an incoming wave gives a warning");
		T.Hit.Add(D->PlayerId);
		D->MakeWarnings();
		Expect(D->GetWarnings().IsEmpty(), "the same wave cannot hit twice and no longer takes a warning slot");
	}

	static void TestDrivingMinute()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 1, "driving_minute");
		if (!Round || !Car) return;
		const auto Frame = [World](float Seconds) { FApp::Now_ += Seconds; FProblems::Tick(World, Seconds); };
		Round->Mood = 0;
		Round->bSettling = true;
		const FString Before = FProblems::LastMinute();
		Frame(.5f); Frame(.5f);
		Round->bSettling = false;
		Frame(.5f);
		Expect(FProblems::LastMinute() == Before, "F3 counted loading time or the first frame after it");
		Frame(.02f); Frame(.02f);
		const FString Played = FProblems::LastMinute();
		Expect(Played != Before, "F3 did not count frames while driving");
		Round->Lose(false);
		for (int32 i = 0; i < 65; ++i) Frame(1.f);
		Expect(FProblems::LastMinute() == Played, "reading the result replaced the last minute of driving");
	}

	static std::string RepoRoot;
	static std::string MapsRoot;

	// ================================================================ 1. Profile rewards, star cascade & star unlocks

	/** Two starts of the game: only the first may go on to the save, and the second may again once the first is gone, however it went. */
	static void TestSecondStartIsTold()
	{
		const std::string Name = "wb-one-game-test-" + std::to_string(getpid());
		const FString Called(Name.c_str());
		int Ready[2];
		if (pipe(Ready) != 0) { Expect(false, "no pipe"); return; }
		std::fflush(nullptr);
		const pid_t First = fork();
		if (First == 0)
		{
			const char Got = FOneGame::Claim(*Called) ? 1 : 0;
			const ssize_t Ign = write(Ready[1], &Got, 1); (void)Ign;
			for (;;) pause(); // it plays
		}
		char Got = 0; const ssize_t Ign = read(Ready[0], &Got, 1); (void)Ign;
		Expect(Got == 1, "the first start is let in");
		Expect(!FOneGame::Claim(*Called), "a second start while the first one runs is told so");
		Expect(!FOneGame::Claim(*Called), "and a third one too");
		kill(First, SIGKILL); // closed the hard way, like a crash
		waitpid(First, nullptr, 0);
		close(Ready[0]); close(Ready[1]);
		Expect(FOneGame::Claim(*Called), "after the first one is gone, the game starts again");
		Expect(FOneGame::Claim(TEXT("wb-one-game-test-other")), "another name is nobody's business");
		unlink(("/tmp/" + Name + ".lock").c_str()); unlink("/tmp/wb-one-game-test-other.lock");
		// Tests never ask: several of them run side by side on one PC.
		FCommandLine::Set(TEXT("-RoundTest=idle"));
		Expect(!FOneGame::Asks(), "a test doesn't ask");
		FCommandLine::Set(TEXT("-ProfileDir=/tmp/somewhere"));
		Expect(!FOneGame::Asks(), "a run with its own save folder doesn't ask");
	}

	/** Arrows at the edge of the screen and tags over chests: whatever direction, window and HUD size, none lies on another one or on the signs at the top middle. */
	static void TestArrowsKeepApart()
	{
		int Tried = 0, Left = 0, OnArrow = 0, OnSign = 0, OnItems = 0, Out = 0, Lost = 0, LeftBare = 0;
		const auto Hit = [](const FBox2f& A, const FBox2f& B, float Slack) { return A.Min.X < B.Max.X - Slack && B.Min.X < A.Max.X - Slack && A.Min.Y < B.Max.Y - Slack && B.Min.Y < A.Max.Y - Slack; };
		for (const float Hud : { .8f, 1.f, 1.2f }) for (const bool bFew : { false, true }) for (int State = 0; State < 64; ++State)
			for (int A = 0; A < 360; A += 12) for (const int Beside : { 0, 7, 25, 180 }) for (const int Third : { 3, 90 })
			{
				SignRoom::FArrows Room;
				Room.Wide = 1920.f / Hud; Room.High = 1080.f / Hud; Room.bFew = bFew; Room.K = bFew ? .65f : 1.f;
				// Nothing, the boss, the waiting wave with a new enemy, the wave's own sign
				const FVector2f Tops[4] = { { 0.f, 0.f }, { 324.f, 278.f }, { 320.f, 614.f }, { 490.f, 516.f } };
				Room.Top = Tops[State % 4] * Room.K;
				Room.Call = State & 4 ? 1370.f : 0.f; Room.bTold = (State & 8) != 0; Room.Learned = State & 16 ? 560.f : 0.f; Room.Items = State & 32 ? 364.f : 0.f;
				if (State % 8 == 1) { FVector2f T; Room.Tag(FVector2f(Room.Wide * .8f, Room.High * .5f), 70.f, 44.f, 66.f, T); Room.Tag(FVector2f(Room.Wide * .8f + 30.f, Room.High * .5f + 10.f), 70.f, 44.f, 66.f, T); }
				for (const float Degrees : { float(A), float((A + Beside) % 360), float((A + Beside + Third) % 360) })
				{
					++Tried;
					FVector2f At;
					const float Half = 92.f * Room.K, Above = 114.f * Room.K, Below = 104.f * Room.K;
					if (!Room.Put(Degrees, Half, Above, Below, At)) { ++Left; LeftBare += State == 0; continue; }
					const FBox2f Mine(At - FVector2f(Half, Above), At + FVector2f(Half, Below));
					// The things to throw and the loadout below them, as SRoundScreens::ItemSlots and FLootScreen::Slots paint them
					if (Room.Items > 0.f) OnItems += Hit(Mine, FBox2f(FVector2f(Room.Wide - 316.f * Room.K, Room.High - 360.f * Room.K), FVector2f(Room.Wide, Room.High)), .5f) || Hit(Mine, FBox2f(FVector2f(Room.Wide - 544.f * Room.K, Room.High - 206.f * Room.K), FVector2f(Room.Wide, Room.High)), .5f);
					Out += At.X < 100.f * Room.K || At.X > Room.Wide - 100.f * Room.K || At.Y < 100.f * Room.K || At.Y > Room.High - 100.f * Room.K;
					if (Room.Drawn > 1) OnSign += Room.Top.Y > 0.f && Hit(Mine, FBox2f(FVector2f(Room.Wide * .5f - Room.Top.X, 0.f), FVector2f(Room.Wide * .5f + Room.Top.X, Room.Top.Y)), .5f);
				}
				Lost += Room.Drawn == 0;
				for (int i = 0; i < Room.Placed.Num(); ++i) for (int j = 0; j < i; ++j) OnArrow += Hit(Room.Placed[i], Room.Placed[j], 6.5f); // each box has a gap of up to 6 around it
			}
		// Words wider than their arrow, like "Hitting tower" on a phone, with and without round corners: no letter leaves the screen.
		int Words = 0, Cut = 0;
		for (const float Hud : { 1.f, 1.2f }) for (const float K : { .65f, 1.f }) for (const float Half : { 120.f, 165.f }) for (const float Corner : { 0.f, 90.f }) for (const bool bMoves : { false, true }) for (int A = 0; A < 360; A += 5)
		{
			SignRoom::FArrows Room;
			Room.Wide = 2346.f / Hud; Room.High = 1080.f / Hud; Room.bFew = true; Room.K = K; Room.SafeLeft = Corner; Room.SafeRight = Corner * .8f;
			// Something in its place, so it has to look for another one
			if (bMoves) { const FVector2f W = Room.Want(float(A)); Room.Placed.Add(FBox2f(W - FVector2f(60.f, 60.f), W + FVector2f(60.f, 60.f))); }
			FVector2f At;
			if (!Room.Put(float(A), Half * K, 92.f * K, 110.f * K, At, true)) continue;
			++Words; Cut += At.X - Half * K < Room.SafeLeft || At.X + Half * K > Room.Wide - Room.SafeRight;
		}
		std::printf("    words: %d at the edges, %d cut off\n", Words, Cut);
		Expect(Words > 1000 && !Cut, "no word is cut off at the left or right edge");
		std::printf("    arrows: %d tried, %d left out, %d on another, %d on a sign, %d on the things to throw, %d off the screen\n", Tried, Left, OnArrow, OnSign, OnItems, Out);
		Expect(!OnArrow, "no arrow or tag lies on another one");
		Expect(!OnSign, "none lies on the signs at the top middle");
		Expect(!OnItems, "none lies on the things to throw or on the loadout");
		Expect(!Out, "all of them are on the screen");
		Expect(!LeftBare, "without signs in the way, no arrow is left out");
		Expect(!Lost, "the most urgent arrow is always there");
	}

	/** The bars of towers that stand close together, and their "FREE!" and "MERGE!": none covers another one. */
	static void TestTowerTagsKeepApart()
	{
		const FVector2f Size(276.f, 60.f);
		int Bars = 0, Badges = 0, Tried = 0;
		float Farthest = 0.f;
		const auto Look = [&](const TArray<FVector2f>& Want)
		{
			++Tried;
			const TArray<FVector2f> At = SignRoom::Apart(Want, Size, 16.f, 130.f);
			TArray<FBox2f> Taken;
			for (int i = 0; i < At.Num(); ++i) { Farthest = FMath::Max(Farthest, float(FVector2f::Distance(At[i], Want[i]))); Taken.Add(FBox2f(At[i] - FVector2f(5.f, 5.f), At[i] + Size + FVector2f(5.f, 9.f))); }
			for (int i = 0; i < At.Num(); ++i) SignRoom::Badge(At[i], Size, FVector2f(i % 2 ? 140.f : 112.f, 42.f), 1920.f, Taken);
			for (int i = 0; i < Taken.Num(); ++i) for (int j = 0; j < i; ++j) if (SignRoom::Touch(Taken[i], Taken[j])) { if (i < At.Num()) ++Bars; else ++Badges; }
		};
		// As the player saw it
		Look({ FVector2f(972.f, 416.f), FVector2f(838.f, 486.f), FVector2f(922.f, 608.f) });
		Look({ FVector2f(1250.f, 182.f), FVector2f(1134.f, 240.f), FVector2f(1216.f, 348.f) });
		// Four on one group, from near to far away and turned any way. The view is from above and a little tilted.
		for (float Far = 100.f; Far <= 260.f; Far += 8.f) for (int Turn = 0; Turn < 90; Turn += 5)
		{
			TArray<FVector2f> Four;
			for (int i = 0; i < 4; ++i) { const float A = (Turn + i * 90) * 0.0174533f; Four.Add(FVector2f(900.f + FMath::Cos(A) * Far, 500.f + FMath::Sin(A) * Far * .75f)); }
			Look(Four);
		}
		std::printf("    tower tags: %d groups, %d bars on another, %d badges on something, moved %.0f at most\n", Tried, Bars, Badges, Farthest);
		Expect(!Bars, "no bar lies on another one");
		Expect(!Badges, "no badge lies on a bar or another badge");
	}

	/** What a wave says while driving: the wave's own word first, then who is new, and in the break how it went and who comes next, also when the break is short. */
	static void TestWaveNotes()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 112, "wave_notes");
		if (!Round || !Car) return;
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		Expect(PC && PC->Panel, "wave notes: the round has its signs");
		if (!PC || !PC->Panel) return;
		SRoundScreens& Signs = *PC->Panel;
		using ENote = SRoundScreens::ENote;
		Signs.Owner = PC; Signs.Round = Round; Signs.bHelp = false;
		Round->bEndlessHealth = true;
		const auto Kind = [&] { SRoundScreens::FNote N; return Signs.PickNote(N) ? N.Kind : ENote::Count; };
		for (const float Break : { 20.f, 4.f })
		{
			const std::string Who = "wave notes, " + std::to_string(int(Break)) + " s break: ";
			Round->SkipTo(6);
			Round->StartWave();
			StepWorld(World, .5f);
			Expect(Kind() == ENote::Start, Who + "a wave doesn't say its name first");
			StepWorld(World, 9.f);
			const ENote Later = Kind();
			Expect(Later != ENote::Start && Later != ENote::Next && Later != ENote::Story, Who + "a word about the wave stays in the fight");
			Round->SkipQueue(); Round->Crowd()->Clear();
			for (int i = 0; i < 240 && Round->GetPhase() != ERoundPhase::Ready; ++i) StepWorld(World, 1.f / 60.f);
			Expect(Round->GetPhase() == ERoundPhase::Ready, Who + "the wave doesn't end");
			const bool bRobots = FNonstop::bRobots;
			FNonstop::bRobots = true;
			Round->Nonstop.Seconds = Round->Nonstop.Whole = Break;
			std::map<int, float> Seen;
			ENote Last = ENote::Count;
			int Back = 0;
			std::set<int> Gone;
			for (int i = 0; i < int(Break * 60.f) - 5 && Round->GetPhase() == ERoundPhase::Ready; ++i)
			{
				const ENote Is = Kind();
				if (Is != Last) { Back += Gone.count(int(Is)) ? 1 : 0; Gone.insert(int(Last)); Last = Is; }
				Seen[int(Is)] += 1.f / 60.f;
				StepWorld(World, 1.f / 60.f);
			}
			const float Next = Seen[int(ENote::Next)] + Seen[int(ENote::NextBoss)];
			Expect(Next > FMath::Min(Break * .3f, 4.f), Who + "who comes next is only there for " + std::to_string(Next) + " s");
			Expect(Back == 0, Who + "a message comes back after another one");
			FNonstop::bRobots = bRobots;
		}
		FFlyerFacts::ShowUntil = 0.;
		FFlyerFacts::bShowNow = true;
		Expect(Kind() == ENote::Flyers && !FFlyerFacts::bShowNow, "wave notes: F1 Flyers 'Show that tip now' shows the flyers tip");
		FFlyerFacts::ShowUntil = 0.;
	}

	static void TestGateButtons()
	{
		FCommandLine::Set(FString::Printf(TEXT("-ProfileDir=%s"), UTF8_TO_TCHAR(FreshDir("gate_keys").c_str())));
		FGameSettings& Keys = FGameSettings::Get();
		Expect(SMenuScreens::RaceKey(true) == EKeys::Gamepad_FaceButton_Left && SMenuScreens::RaceKey(false) == EKeys::G, "the race sign starts on X and G");
		Keys.Bind(EAct::Build, true, EKeys::Gamepad_FaceButton_Left);
		Keys.Bind(EAct::Build, false, EKeys::G);
		for (const bool Pad : { false, true })
		{
			const FKey K = SMenuScreens::RaceKey(Pad);
			const EAct Has = Keys.Holder(K, Pad);
			Expect(K.IsValid() && (Has == EAct::Count || (Pad && Has == EAct::Behind)) && K != SEndlessScreen::OpenKey(Pad) && K != EKeys::Gamepad_DPad_Left && K != EKeys::Tab, "the gate leaves the HUD, swap and rebound controls alone");
		}
		// Leave no available button among the candidates. Never advertise Build or steal a trigger.
		Keys.Bind(EAct::Trick, true, EKeys::Gamepad_FaceButton_Top);
		Keys.Bind(EAct::Watch, true, EKeys::Gamepad_RightThumbstick);
		Keys.Bind(EAct::Boost, true, EKeys::Gamepad_LeftThumbstick);
		Keys.Bind(EAct::Drift, true, EKeys::Gamepad_DPad_Right);
		Expect(SMenuScreens::RaceKey(true) == Keys.KeyOf(EAct::Behind, true), "with no button left, the one for looking behind takes the race");
	}

	static void TestDriverPromises()
	{
		const std::string Dir = FreshDir("driver_promises");
		UProfile* P = MakeFreshProfile(RepoRoot, Dir);
		P->SetChallenge("AuntieGravity", 3.75f);
		P->Keep();
		Expect(MakeFreshProfile(RepoRoot, Dir)->Challenge("AuntieGravity") == 3.75f, "the best jump keeps the fraction of a second");

		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 42, "shield_flips");
		if (!Round || !Car) return;
		FRoundSetup Setup;
		Setup.Map = "Coast"; Setup.Difficulty = "Easy"; Setup.Car = "Buggy"; Setup.Driver = "SirFloats";
		Setup.Towers = { "WaterCannon" };
		Round->UseSetup(Setup);
		Round->Restart();
		Round->StartWave();
		const float Health = Round->CarHealth();
		Round->HurtCar(0.f);
		Round->HurtCar(.0486f); // ordinary surfer on wave one of Easy
		Expect(!Round->bShield && Round->CarHealth() == Health, "the first small hit uses the shield");
		Round->HurtCar(1.f);
		Expect(Round->CarHealth() == Health - 1.f, "the next hit gets through");
		FTankHats Hats;
		const FHatInfo* Cone = FTankHats::Find("IceCreamCone");
		Expect(Cone != nullptr, "ice cream cone exists");
		if (!Cone) return;
		FBuggyLanding L;
		L.Flips = -2.f; L.AirTime = 3.f; L.bClean = false;
		Round->CarLanded(L, .5f);
		L.bClean = true;
		for (int i = 0; i < 5; ++i) Round->CarLanded(L, .5f);
		Expect(Round->News.Landings == 6 && Round->News.TricksLanded == 10 && Hats.IsDone(*Round, *Cone), "five clean doubles earn the cone, a crash earns nothing and jumps still count once");
	}

	static void TestProfileRewardsAndUnlocks()
	{
		FFirstHour::AskedOn = 0; // what stars open at once. A new start gets it a few at a time, and FirstHourTests.cpp holds that
		const std::string Dir = FreshDir("prof_rewards");
		UProfile* Prof = MakeFreshProfile(RepoRoot, Dir);

		Expect(Prof->Points() == 0, "Fresh profile should start with 0 points");
		Expect(Prof->Stars() == 0, "Fresh profile should start with 0 stars");
		Expect(Prof->Owns("Map", "Coast"), "Fresh profile should own Coast");
		Expect(!Prof->Owns("Map", "Redwater"), "Fresh profile should not own Redwater");
		Expect(!Prof->CanRace("Redwater"), "Redwater race should be locked before winning Coast");
		const int32 SpotsBefore = Prof->TowerSpots();
		Expect(SpotsBefore == 4, "Fresh profile should start with 4 tower spots, got " + std::to_string(SpotsBefore));

		// Losing a round pays wave progress points without awarding win stars or opening Redwater race.
		FRoundResult Loss;
		Loss.Map = "Coast";
		Loss.Difficulty = "Medium";
		Loss.Cleared = 10;
		Loss.Waves = 30;
		Loss.bWon = false;
		Loss.Kills = 200;
		const FPay LossPay = Prof->FinishRound(Loss);
		Expect(LossPay.Points > 0, "Loss after 10 waves should pay positive progress points");
		Expect(Prof->Points() == LossPay.Points, "Bank did not match loss payout");
		Expect(Prof->StarsOn("Coast") == 0, "Loss must not grant Coast stars");
		Expect(!Prof->CanRace("Redwater"), "Loss must not unlock Redwater race");
		Expect(Prof->BestWave("Coast", "Medium") == 10, "BestWave should record 10 cleared waves");

		// Winning Coast on Hard cascades Easy + Medium + Hard stars (bits 0, 1, 2 => 3 stars),
		// pays first-win bonus, unlocks star-gated towers + 5th tower spot, and opens Redwater race.
		FRoundResult HardWin;
		HardWin.Map = "Coast";
		HardWin.Difficulty = "Hard";
		HardWin.Cleared = 30;
		HardWin.Waves = 30;
		HardWin.bWon = true;
		HardWin.bMidBoss = true;
		HardWin.bEndBoss = true;
		HardWin.Kills = 1200;
		HardWin.Seconds = 900.f;
		const int32 BankBeforeWin = Prof->Points();
		const FPay WinPay = Prof->FinishRound(HardWin);
		Expect(WinPay.bFirstWin, "First Hard win should set bFirstWin");
		Expect(WinPay.Points > LossPay.Points, "Hard win should pay more than 10-wave loss");
		Expect(Prof->Points() == BankBeforeWin + WinPay.Points, "Bank did not add Hard win points");
		Expect((Prof->StarsOn("Coast") & 7) == 7, "Hard win must set Easy+Medium+Hard star bits (7), got " + std::to_string(Prof->StarsOn("Coast")));
		Expect(Prof->Stars() == 3, "Hard win on Coast should give 3 total stars, got " + std::to_string(Prof->Stars()));
		Expect(Prof->CanRace("Redwater"), "3 stars on Coast must open Redwater race");
		Expect(Prof->TowerSpots() >= 5, "3 stars must unlock 5th tower spot (TowerSpot_5), got " + std::to_string(Prof->TowerSpots()));
		Expect(Prof->Owns("Tower", "Decoy"), "1+ star must unlock Decoy tower");
		Expect(Prof->Owns("Tower", "RampTower"), "2+ stars must unlock RampTower");
		Expect(Prof->Owns("Tower", "UrchinNursery"), "3+ stars must unlock UrchinNursery");
		Expect(WinPay.Opened.Num() > 0, "FPay.Opened should list newly unlocked rewards");

		// Repeating the same Hard win must NOT re-award the first-win bonus.
		const FPay RepeatPay = Prof->FinishRound(HardWin);
		Expect(!RepeatPay.bFirstWin, "Repeat Hard win must not set bFirstWin");
		Expect(RepeatPay.Points < WinPay.Points, "Repeat Hard win should pay less than first-win payout");
	}

	// ================================================================ 2 & 3. Endless payout, 5-wave star & Sticker Album dedup

	static void TestProfileEndlessAndStickers()
	{
		const std::string Dir = FreshDir("prof_endless");
		UProfile* Prof = MakeFreshProfile(RepoRoot, Dir);

		// 4 extra waves pays points and updates BestExtra, but does NOT award the 4th star bit (requires 5).
		const FPay Pay4 = Prof->FinishEndless("Coast", "Medium", 4);
		Expect(Pay4.Points > 0, "4 endless extra waves should pay positive points");
		Expect(Prof->BestExtra("Coast") == 4, "BestExtra should be 4");
		Expect((Prof->StarsOn("Coast") & 8) == 0, "4 extra waves must not set endless star bit (8)");

		// 5 extra waves sets bit 3 (value 8) and increments total Stars().
		const int32 StarsBefore = Prof->Stars();
		const FPay Pay5 = Prof->FinishEndless("Coast", "Medium", 5);
		Expect(Pay5.Points > Pay4.Points, "5 extra waves should pay more than 4");
		Expect(Prof->BestExtra("Coast") == 5, "BestExtra should update to 5");
		Expect((Prof->StarsOn("Coast") & 8) == 8, "5 extra waves must set endless star bit (8)");
		Expect(Prof->Stars() == StarsBefore + 1, "Endless star should increment Stars() by 1");

		// Sticker album: first time pays positive points and marks owned; second time pays 0.
		const int32 BankBeforeSticker = Prof->Points();
		const int32 StickerPay1 = Prof->GiveSticker("Tsunami");
		Expect(StickerPay1 > 0, "First GiveSticker(Tsunami) should pay positive points");
		Expect(Prof->HasSticker("Tsunami"), "HasSticker(Tsunami) should be true");
		Expect(Prof->Points() == BankBeforeSticker + StickerPay1, "Bank should include sticker reward");
		const int32 StickerPay2 = Prof->GiveSticker("Tsunami");
		Expect(StickerPay2 == 0, "Duplicate GiveSticker(Tsunami) must pay 0");
		Expect(Prof->Points() == BankBeforeSticker + StickerPay1, "Duplicate sticker must not change bank");
	}

	// ================================================================ 4. Race rewards & first-win map unlock

	static void TestProfileRaceUnlocks()
	{
		const std::string Dir = FreshDir("prof_race");
		UProfile* Prof = MakeFreshProfile(RepoRoot, Dir);

		Expect(!Prof->Owns("Map", "Redwater"), "Redwater should start locked");
		Expect(!Prof->HasWonRace("SaltRush"), "SaltRush should start un-won");

		// Losing the race pays style/participation points but must NOT unlock Redwater.
		const FPay RaceLoss = Prof->FinishRace("SaltRush", "Redwater", false, 2);
		Expect(RaceLoss.Points > 0, "Losing race with style hits should pay positive points");
		Expect(!Prof->HasWonRace("SaltRush"), "Race loss must not mark race won");
		Expect(!Prof->Owns("Map", "Redwater"), "Race loss must not unlock Redwater");

		// Winning the race marks it won and unlocks the destination map.
		const int32 BankBeforeWin = Prof->Points();
		const FPay RaceWin = Prof->FinishRace("SaltRush", "Redwater", true, 3);
		Expect(RaceWin.Points > RaceLoss.Points, "Race win should pay more than loss");
		Expect(Prof->Points() == BankBeforeWin + RaceWin.Points, "Bank should add race win points");
		Expect(Prof->HasWonRace("SaltRush"), "Race win must mark SaltRush won");
		Expect(Prof->Owns("Map", "Redwater"), "First win on SaltRush must unlock Redwater");
	}

	// ================================================================ 5. Garage upgrades, car shop & physics stat scaling

	static void TestGarageUpgradesAndScaling()
	{
		const std::string Dir = FreshDir("garage");
		UProfile* Prof = MakeFreshProfile(RepoRoot, Dir);

		const FGarageOffer Offer1 = Prof->Offer("Buggy", "Engine");
		Expect(Offer1.Level == 1 && Offer1.Cost > 0, "Initial Engine offer should be level 1 with positive cost");
		Expect(!Prof->Buy("Buggy", "Engine"), "Buy must fail with 0 points");
		Expect(Prof->Level("Buggy", "Engine") == 0, "Failed Buy must leave Engine at level 0");

		// Fund exact cost and buy level 1.
		Prof->SetPoints(Offer1.Cost);
		Expect(Prof->Buy("Buggy", "Engine"), "Buy should succeed with exact cost");
		Expect(Prof->Points() == 0, "Buy must deduct exact Offer.Cost");
		Expect(Prof->Level("Buggy", "Engine") == 1, "Engine should advance to level 1");

		// Fund generously and max out to MostLevels (10), verifying cap.
		Prof->SetPoints(1000000);
		for (int32 lvl = 2; lvl <= UProfile::MostLevels; ++lvl)
		{
			Expect(Prof->Buy("Buggy", "Engine"), "Buy should succeed up to MostLevels");
			Expect(Prof->Level("Buggy", "Engine") == lvl, "Engine level mismatch during upgrade");
		}
		Expect(!Prof->Buy("Buggy", "Engine"), "Buy must refuse upgrading past MostLevels (10)");
		Expect(Prof->Offer("Buggy", "Engine").Level == 0, "Maxed part Offer.Level must be 0");

		// Car shop purchase: deducts PriceOf, grants ownership, refuses duplicate buy.
		const int32 TruckPrice = UProfile::PriceOf("MonsterTruck");
		Expect(TruckPrice > 0, "MonsterTruck should have positive PriceOf");
		Expect(!Prof->Owns("Car", "MonsterTruck"), "MonsterTruck should start unowned");
		Prof->SetPoints(TruckPrice - 1);
		Expect(!Prof->BuyCar("MonsterTruck"), "BuyCar must fail 1 point short");
		Prof->SetPoints(TruckPrice);
		Expect(Prof->BuyCar("MonsterTruck"), "BuyCar should succeed with exact PriceOf");
		Expect(Prof->Points() == 0, "BuyCar must deduct exact PriceOf");
		Expect(Prof->Owns("Car", "MonsterTruck"), "BuyCar must grant MonsterTruck ownership");
		Prof->SetPoints(TruckPrice);
		Expect(!Prof->BuyCar("MonsterTruck"), "Duplicate BuyCar must fail");
		Expect(Prof->Points() == TruckPrice, "Duplicate BuyCar must not deduct points");

		// Real physics stat scaling: L10 car must beat L0 car on TopSpeed, Acceleration, and Health,
		// and FCarStart::Change must make a stock L0 car weaker when Strength > 1.
		TMap<FName, int32> StockLevels, MaxLevels;
		for (const FName Part : UProfile::Parts())
		{
			StockLevels.Add(Part, 0);
			MaxLevels.Add(Part, UProfile::MostLevels);
		}
		const FCarInfo StockCar = FGameData::Get().Car("Buggy", StockLevels);
		const FCarInfo MaxCar = FGameData::Get().Car("Buggy", MaxLevels);
		Expect(MaxCar.Stats.FindRef("TopSpeed") > StockCar.Stats.FindRef("TopSpeed"), "Garage L10 must raise TopSpeed over L0");
		Expect(MaxCar.Stats.FindRef("Acceleration") > StockCar.Stats.FindRef("Acceleration"), "Garage L10 must raise Acceleration over L0");
		Expect(MaxCar.Health > StockCar.Health, "Garage L10 must raise car Health over L0");

		TMap<FName, float> ScaledStats = StockCar.Stats;
		const float OrigStrength = FCarStart::Strength;
		FCarStart::Strength = 1.5f;
		FCarStart::Change(ScaledStats, StockCar.Stats, MaxCar.Stats);
		FCarStart::Strength = OrigStrength;
		Expect(ScaledStats.FindRef("TopSpeed") < StockCar.Stats.FindRef("TopSpeed"), "FCarStart::Change(Strength=1.5) must weaken stock TopSpeed");
	}

	static bool FindLinkedSites(const ARoundGame& Round, FName AName, FName BName, int32& OutA, int32& OutB)
	{
		OutA = OutB = INDEX_NONE;
		const TArray<FTowerSite>& Sites = Round.Map().Sites;
		for (int32 i = 0; i < Sites.Num(); ++i)
		{
			if (Round.TowerAt(i) || !TowerFit::Fits(Round, Sites[i], AName)) continue;
			for (int32 j = i + 1; j < Sites.Num(); ++j)
			{
				if (Round.TowerAt(j) || !TowerFit::Fits(Round, Sites[j], BName)) continue;
				const bool bLinked = (Sites[i].bAdded || Sites[j].bAdded || (Sites[i].Group && Sites[i].Group == Sites[j].Group))
					&& FVector::Dist2D(Sites[i].Where, Sites[j].Where) <= 2236.0;
				if (bLinked) { OutA = i; OutB = j; return true; }
			}
		}
		return false;
	}

	// ================================================================ 6 & 7. RoundSave fidelity, CanKeep & CashIn

	static void TestRoundSaveFidelityAndCashIn()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 41, "roundsave");
		if (!Round || !Car) return;
		UProfile* Prof = UProfile::Get(Round);
		Expect(Prof != nullptr, "RoundSave: UProfile::Get(Round) is null");
		if (!Prof) return;

		// Configure a normal non-quiet round setup (as in real play, not quiet harness test mode) so CanKeep is eligible.
		Round->bQuiet = false;
		FRoundSetup Setup;
		Setup.Map = "Coast";
		Setup.Difficulty = "Medium";
		Setup.Car = "Buggy";
		Setup.Driver = "NanaNitro";
		Setup.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower", "Bank" };
		Setup.Levels = Prof->Levels("Buggy");
		Round->UseSetup(Setup);
		Round->Restart();
		Round->Xp = 50000;
		StepWorld(World, 0.05f);

		// During Fighting, CanKeep must be false.
		Round->StartWave();
		StepWorld(World, 0.1f);
		Expect(!FRoundSave::CanKeep(*Round), "RoundSave: CanKeep must be false during Fighting");

		// Set up a rich between-wave Endless state: wave 31 Ready, 6/6 tower, merged tower pair,
		// evolved weapon + super weapon + effect, damaged tank, FindsKept.bDuck=true.
		Round->Crowd()->Clear();
		Round->SkipQueue();
		Round->bEndless = true;
		Round->Phase = ERoundPhase::Ready;
		Round->WaveNow = 31;
		Round->UsualWaves = 30;
		Round->Xp = 50000;
		Round->TankHealth = Round->TankMax * 0.72f;
		StepWorld(World, 0.05f);
		Expect(FRoundSave::CanKeep(*Round), "RoundSave: CanKeep must be true in Ready after wave >= 1");

		Round->Arms()->Load.Clear();
		Round->Arms()->Load.Give("SquirtGun", 5);
		Round->Arms()->Load.Give("Tsunami", 1);
		Round->Arms()->Load.Give("BiggerArea", 2);
		Round->Arms()->Refresh();

		// Build a 6/6 dual-path tower and a linked merged pair.
		int32 SiteSolo = INDEX_NONE, SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "WaterCannon", "Freezer", SiteA, SiteB);
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
			if (s != SiteA && s != SiteB && TowerFit::Fits(*Round, Round->Map().Sites[s], "LightningTower"))
			{ SiteSolo = s; break; }

		if (SiteSolo != INDEX_NONE)
		{
			ATowerActor* Solo = Round->Build(SiteSolo, "LightningTower");
			if (Solo)
			{
				while (Solo->Tier[0] < 6 && Solo->CanUpgrade(0)) Solo->Upgrade(0);
				while (Solo->Tier[1] < 6 && Solo->CanUpgrade(1)) Solo->Upgrade(1);
				AEndless::SetLead(Round, *Solo, 1);
			}
		}
		bool bMergedBuilt = false;
		if (SiteA != INDEX_NONE && SiteB != INDEX_NONE)
		{
			ATowerActor* TA = Round->Build(SiteA, "WaterCannon");
			ATowerActor* TB = Round->Build(SiteB, "Freezer");
			if (TA && TB)
			{
				while (TA->Tier[0] < 6 && TA->CanUpgrade(0)) TA->Upgrade(0);
				while (TB->Tier[0] < 6 && TB->CanUpgrade(0)) TB->Upgrade(0);
				Round->LinkTowers();
				bMergedBuilt = MergedTowers::Merge(*Round, *TA, *TB);
			}
		}
		Expect(bMergedBuilt, "RoundSave: failed to build merged tower pair for fidelity test");

		if (AFinds* Finds = AFinds::Of(Round))
		{
			FFindsKept K = Finds->Kept();
			K.bDuck = true;
			Finds->PutBack(K);
		}
		const int32 XpSaved = Round->Xp;

		// FRoundSave::Compare saves, reloads the round, re-saves, and checks every persisted field matches.
		const FString Diff = FRoundSave::Get().Compare(*Round, *Prof);
		Expect(Diff.IsEmpty(), "RoundSave::Compare found mismatch: " + ToUtf8(*Diff));
		Expect(Round->Xp == XpSaved, "RoundSave: XP changed after round-trip Load");
		Expect(Round->Arms()->Load.WeaponLevel("SquirtGun") == 5, "RoundSave: SquirtGun L5 lost on Load");
		Expect(Round->Arms()->Load.WeaponLevel("Tsunami") == 1, "RoundSave: Tsunami lost on Load");
		Expect(Round->Arms()->Load.EffectLevel("BiggerArea") == 2, "RoundSave: BiggerArea L2 lost on Load");
		if (SiteSolo != INDEX_NONE)
		{
			ATowerActor* SoloAfter = Round->TowerAt(SiteSolo);
			Expect(SoloAfter && SoloAfter->Tier[0] == 6 && SoloAfter->Tier[1] == 6, "RoundSave: 6/6 dual-path tower lost upgrades on Load");
			if (SoloAfter) Expect(AEndless::LeadOf(Round, *SoloAfter) == 1, "RoundSave: endless path lead lost on Load");
		}
		if (AFinds* Finds = AFinds::Of(Round))
			Expect(Finds->Kept().bDuck, "RoundSave: FindsKept.bDuck lost on Load");

		// CashIn: pays exact Worth() once and clears Has() so a second CashIn pays 0.
		FRoundSave::Get().Keep(*Round, *Prof);
		Expect(FRoundSave::Get().Has(*Prof), "RoundSave: Has() false after Keep()");
		const int32 Worth = FRoundSave::Get().Worth(*Prof);
		Expect(Worth > 0, "RoundSave: Worth() should be positive for 30+ cleared waves");
		const int32 BankBeforeCashIn = Prof->Points();
		FRoundSave::Get().CashIn(*Prof);
		Expect(Prof->Points() == BankBeforeCashIn + Worth, "RoundSave: CashIn did not pay exact Worth()");
		Expect(!FRoundSave::Get().Has(*Prof), "RoundSave: Has() still true after CashIn()");
		FRoundSave::Get().CashIn(*Prof);
		Expect(Prof->Points() == BankBeforeCashIn + Worth, "RoundSave: second CashIn double-paid");
	}

	// ================================================================ the lightning link: one wire for a merged tower, and its sign

	static void TestLightningLinkWires()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 77, "loadout");
		if (!Round || !Car) return;
		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "WaterCannon", "Freezer", SiteA, SiteB);
		ATowerActor* A = SiteA == INDEX_NONE ? nullptr : Round->Build(SiteA, "WaterCannon"); ATowerActor* B = SiteB == INDEX_NONE ? nullptr : Round->Build(SiteB, "Freezer");
		if (!A || !B) { Expect(false, "link: two towers side by side"); return; }
		while (A->Tier[0] < 6 && A->CanUpgrade(0)) A->Upgrade(0);
		while (B->Tier[0] < 6 && B->CanUpgrade(0)) B->Upgrade(0);
		Round->LinkTowers();
		const FVector Mid = (A->GetActorLocation() + B->GetActorLocation()) * 0.5;
		Round->Arms()->Load.Clear(); Round->Arms()->Load.Give("LightningLink", 5); Round->Arms()->Refresh();
		Round->StartWave();
		const auto Stand = [&](const FVector& At) { Car->PlaceAt(At, FVector(1, 0, 0), 0.f); StepWorld(World, 0.3f); };
		const FVector Side = (B->GetActorLocation() - A->GetActorLocation()).GetSafeNormal2D();
		Stand(Mid + Side * 2600. + FVector(0, 0, 300));
		Expect(FLinkLook::Feet.Num() == 2, "link: two single towers take two wires, not " + std::to_string(FLinkLook::Feet.Num()));

		FNewcomers Signs;
		FNewcomers::ForgetAll();
		Expect(Signs.Weapon(*Round).IsNone(), "link: its sign waits while the wave's own one is up");
		StepWorld(World, 3.5f);
		Stand(Mid + Side * 2600. + FVector(0, 0, 300));
		Expect(Signs.Weapon(*Round) == "LightningLink", "link: the first wire brings its sign");
		StepWorld(World, 5.f); Signs.Weapon(*Round);
		Expect(FNewcomers::KnowsWeapon("LightningLink"), "link: after some seconds the save knows it");
		StepWorld(World, 4.f); Signs.Weapon(*Round);
		Expect(Signs.Weapon(*Round).IsNone(), "link: the sign goes away and doesn't come twice");

		Expect(MergedTowers::Merge(*Round, *A, *B) != nullptr, "link: the two merge");
		const ATowerActor* Whole = MergedTowers::Whole(*Round, *A);
		if (!Whole) return;
		const FVector Axis = Whole->GetActorRotation().RotateVector(FVector(1, 0, 0));
		for (const double Way : { 1., -1. })
		{
			Stand(Whole->GetActorLocation() + Axis * Way * 2600. + FVector(0, 0, 300));
			Expect(FLinkLook::Feet.Num() == 1, "link: a merged tower takes one wire, not " + std::to_string(FLinkLook::Feet.Num()));
			if (FLinkLook::Feet.Num()) Expect(((FLinkLook::Feet[0] - Whole->GetActorLocation()) | Axis) * Way > 400., "link: it holds on to the half on the car's side");
		}
		FLinkLook::bMergedOnce = false;
		StepWorld(World, 0.3f);
		Expect(FLinkLook::Feet.Num() == 3, "link: switched off in F1 it's as before, three wires, not " + std::to_string(FLinkLook::Feet.Num()));
		FLinkLook::bMergedOnce = true;
	}

	// ================================================================ 8. Loadout evolutions, merges & 2-minute "Keep both" cooldown

	static void TestLoadoutEvolutionsMergesCooldown()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 51, "loadout");
		if (!Round || !Car) return;

		FLoadout& Load = Round->Arms()->Load;
		Load.Clear();
		Load.Clock = 10.0;

		// Tsunami recipe: PersonalWave + WhaleDrop + BiggerArea (or WetSocks).
		Load.Give("PersonalWave", 5);
		Expect(!Load.IsEvolved("PersonalWave"), "PersonalWave L5 must not evolve without key effect");

		Load.News.Reset();
		Load.Give("BiggerArea", 1);
		Expect(Load.IsEvolved("PersonalWave"), "PersonalWave L5 + BiggerArea must evolve");
		Expect(Load.News.Contains("PersonalWave"), "Evolving PersonalWave should record it in Load.News");

		// Dropping the key effect revokes the mini-evolution.
		Load.Give("BiggerArea", 0);
		Expect(!Load.IsEvolved("PersonalWave"), "Dropping key effect must revoke mini-evolution");

		// Restore key effect and add second weapon at L5 to unlock Tsunami merge.
		Load.Give("BiggerArea", 1);
		Load.Give("WhaleDrop", 5);
		Expect(Load.IsEvolved("WhaleDrop"), "WhaleDrop L5 + BiggerArea must evolve");

		// MergeWaitSeconds gate: immediately at Clock=10, CanMerge(false) waits while CanMerge(true) allows it.
		const float WaitSecs = FLoadout::WaitForMerge();
		if (WaitSecs > 0.f)
			Expect(!Load.CanMerge(false).Contains("Tsunami"), "CanMerge(false) should wait MergeWaitSeconds before offering merge");
		Expect(Load.CanMerge(true).Contains("Tsunami"), "CanMerge(true) must list Tsunami");

		// Advance clock past MergeWaitSeconds so LootField::Open offers Tsunami.
		Load.Clock = 10.0 + double(WaitSecs) + 5.0;
		Expect(Load.CanMerge(false).Contains("Tsunami"), "CanMerge(false) must list Tsunami once MergeWaitSeconds elapsed");

		// Test LootField "Keep both" cooldown (MergeAskAgainSeconds = 120s).
		ALootField* Loot = Round->Loot();
		Expect(Loot != nullptr, "Loadout: Round->Loot() is null");
		if (Loot)
		{
			Loot->Decide = nullptr;
			Loot->DecideMerge = nullptr;
			Loot->Open(false);
			Expect(Loot->Asks().Contains("Tsunami"), "LootField::Open must offer Tsunami merge");
			// Player clicks "Keep both" (NAME_None) -> records Rested[Tsunami] = Load.Clock.
			Loot->Answer(NAME_None);
			// Dismiss the resulting normal sign roll if open.
			if (Loot->IsPicking() && !Loot->Offers().IsEmpty()) Loot->Take(0);

			// 10 seconds later (< 120s): next chest must NOT nag about Tsunami again.
			Load.Clock += 10.0;
			Loot->Open(false);
			Expect(!Loot->Asks().Contains("Tsunami"), "LootField re-offered declined Tsunami before MergeAskAgainSeconds");
			if (Loot->IsPicking() && !Loot->Offers().IsEmpty()) Loot->Take(0);

			// After MergeAskAgainSeconds + 1s: next chest MUST offer Tsunami again.
			Load.Clock += double(FLoadout::AskAgainAfter()) + 1.0;
			Loot->Open(false);
			Expect(Loot->Asks().Contains("Tsunami"), "LootField did not re-offer Tsunami after MergeAskAgainSeconds elapsed");
			if (Loot->IsPicking() && !Loot->Asks().IsEmpty()) Loot->Answer(NAME_None);
			if (Loot->IsPicking() && !Loot->Offers().IsEmpty()) Loot->Take(0);
		}

		// Perform Merge("Tsunami"): consumes both ingredients, adds Tsunami, frees 1 weapon slot, bans ingredients from Roll().
		const int32 WeaponsBefore = Load.Weapons.Num();
		Expect(Load.Merge("Tsunami"), "Load.Merge(Tsunami) failed");
		Expect(Load.WeaponLevel("Tsunami") == 1, "Merge must add Tsunami L1");
		Expect(Load.WeaponLevel("PersonalWave") == 0 && Load.WeaponLevel("WhaleDrop") == 0, "Merge must remove both ingredient weapons");
		Expect(Load.Weapons.Num() == WeaponsBefore - 1, "Merge must free 1 weapon slot");
		Expect(Load.Merged.Contains("PersonalWave") && Load.Merged.Contains("WhaleDrop"), "Merge must record consumed weapons in Merged set");

		FRandomStream Dice(123);
		for (int32 trial = 0; trial < 30; ++trial)
		{
			for (const FOffer& O : Load.Roll(Dice))
				Expect(O.Name != "PersonalWave" && O.Name != "WhaleDrop", "Roll() re-offered already-merged weapon " + ToUtf8(*O.Name.ToString()));
		}
	}

	// ================================================================ 9 & 10. TankLastsAtLeast 60s cap + Lifeguard rescue

	static void TestTankCapAndLifeguardRescue()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 61, "tank_lg");
		if (!Round || !Car) return;

		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();

		// 1. TankLastsAtLeast (60s): spawn 40 SurferKitchen right at the tank for 5s.
		// Without the cap, 40 high-damage surfers would wipe 1000 HP in <1s; with the 60s cap,
		// damage over 5s is capped near 5/60 * TankMax (~8.3% + 1s grace).
		Round->TankMax = 1000.f;
		Round->TankHealth = 1000.f;
		const FVector2f TankPos = Round->Map().Tank;
		for (int32 i = 0; i < 40; ++i)
		{
			const float Angle = (float(i) / 40.f) * 2.f * PI;
			const FVector2f P = TankPos + FVector2f(FMath::Cos(Angle) * 550.f, FMath::Sin(Angle) * 550.f);
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", 0, Round->Map().Roads[0].Length() - 1.f, 0.f, 5.f, 20.f);
			S.Pos = S.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, 1500.f) + S.Lift);
			++Round->WaveSize;
		}
		StepWorld(World, 5.0f);
		const float CrowdLoss = Round->TankMax - Round->TankHealth;
		Expect(CrowdLoss > 20.f, "TankCap: 40 surfers at tank dealt almost no damage (" + std::to_string(CrowdLoss) + ")");
		Expect(CrowdLoss < Round->TankMax * 0.25f, "TankCap: 40 surfers drained " + std::to_string(CrowdLoss) + " / 1000 HP in 5s, violating TankLastsAtLeast=60s");

		// Bosses bypass the crowd cap: a SurfVan hitting the tank with huge damage multiplier deals far more than 5/60.
		// Keep TankMax high enough that the tank survives for the Lifeguard subtest below.
		Round->Crowd()->Clear();
		Round->TankMax = 20000.f;
		Round->TankHealth = 20000.f;
		{
			const FVector2f P = TankPos + FVector2f(1940.f, 0.f);
			FSurfer& Boss = Round->Crowd()->Spawn("SurfVan", 0, Round->Map().Roads[0].Length() - 1.f, 0.f, 10.f, 20.f);
			Boss.Pos = Boss.Was = FVector(P.X, P.Y, Round->Crowd()->Ground(P, 1500.f) + Boss.Lift);
			Boss.TankSlot = 0;
			Boss.Mood = ESurferMood::HitTank;
			Boss.NextAttack = 0.0;
			++Round->WaveSize;
		}
		StepWorld(World, 5.0f);
		const float BossLoss = Round->TankMax - Round->TankHealth;
		Expect(BossLoss > CrowdLoss * 2.f, "TankCap: Boss damage (" + std::to_string(BossLoss) + ") did not bypass crowd cap (" + std::to_string(CrowdLoss) + ")");

		// 2. LifeguardPost rescue (Rescue path Tier 6 grants RescueWaves=8):
		// lethal hit rescues car once; second lethal hit during wave cooldown loses round.
		Round->Crowd()->Clear();
		Round->TankHealth = 1000.f;
		ATowerActor* LG = nullptr;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
		{
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "LifeguardPost"))
			{
				LG = Round->Build(s, "LifeguardPost");
				if (LG) break;
			}
		}
		Expect(LG != nullptr, "Lifeguard: failed to build LifeguardPost on Coast");
		if (LG)
		{
			while (LG->Tier[1] < 6 && LG->CanUpgrade(1)) LG->Upgrade(1);
			Expect(LG->Tier[1] == 6 && LG->Stat("RescueWaves") > 0.f, "Lifeguard: Rescue Tier 6 did not grant RescueWaves");
			StepWorld(World, 0.1f);
			Round->Health = 10.f;
			Round->HurtCar(500.f, TEXT("TestLethal"));
			Expect(Round->GetPhase() != ERoundPhase::Lost, "Lifeguard: round lost despite Rescue-6 LifeguardPost");
			Expect(Round->Health > 0.f, "Lifeguard: car health not restored after rescue");

			// Second lethal hit immediately while Lifeguard rescue is on cooldown MUST lose the round.
			Round->HurtCar(50000.f, TEXT("TestLethal2"));
			Expect(Round->GetPhase() == ERoundPhase::Lost, "Lifeguard: second lethal hit during cooldown did not end round");
		}
	}

	// ================================================================ 11. EndBossEndsRound (bCrowned)

	static void TestEndBossEndsRound()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 71, "endboss_ends");
		if (!Round || !Car) return;

		// Enable EndBossEndsRound=True on Coast's maps.csv row in-memory (matching Moon & Dam),
		// jump to final wave 30 with living surfers + Coast's EndBoss (BoardGiant), then kill BoardGiant.
		FDataTableFile& MapsTable = const_cast<FGameData&>(FGameData::Get()).Files.FindChecked("maps");
		const int32* ColPtr = MapsTable.Columns.Find("EndBossEndsRound");
		Expect(ColPtr != nullptr, "EndBossEndsRound column missing in maps.csv");
		if (!ColPtr) return;
		const int32 ColIdx = *ColPtr;
		FString OldFlag;
		for (FDataRow& Row : MapsTable.Rows)
			if (Row.Cells.Num() > ColIdx && Row.Cells[0] == TEXT("Coast")) { OldFlag = Row.Cells[ColIdx]; Row.Cells[ColIdx] = TEXT("True"); break; }

		Round->WaveNow = Round->WaveCount() - 1;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		// Spawn 6 ordinary surfers + Coast's EndBoss (BoardGiant).
		for (int32 i = 0; i < 6; ++i)
		{
			Round->Crowd()->Spawn("SurferKitchen", 0, 20.f + i * 5.f, 0.f, 1.f, 0.1f);
			++Round->WaveSize;
		}
		FSurfer& EndBoss = Round->Crowd()->Spawn("BoardGiant", 0, 40.f, 0.f, 1.f, 0.1f);
		++Round->WaveSize;
		const int32 BossId = EndBoss.Id;
		StepWorld(World, 0.1f);

		const int32 XpBeforeKill = Round->Xp;
		FSurfer* BossPtr = Round->Crowd()->Find(BossId);
		Expect(BossPtr != nullptr, "EndBossEndsRound: BoardGiant disappeared before kill");
		if (BossPtr) Round->Crowd()->Hurt(*BossPtr, BossPtr->MaxHealth * 10.f, { INDEX_NONE, "Ram" });

		StepWorld(World, 0.5f);
		Expect(Round->GetPhase() == ERoundPhase::Won, "EndBossEndsRound: beating EndBoss on final wave did not win the round immediately (Phase=" + std::to_string(int(Round->GetPhase())) + ")");
		Expect(Round->Crowd()->Alive() == 0, "EndBossEndsRound: surviving surfers were not sent home");
		// Only the boss's own XP (not the 6 sent-home surfers' XP) should have been awarded.
		const int32 MaxBossOnlyXp = FMath::RoundToInt((FGameData::Get().Enemy("BoardGiant").KillXp + FGameData::Get().Enemy("BoardGiant").DropXp) * 2.f) + 50;
		Expect(Round->Xp - XpBeforeKill <= MaxBossOnlyXp, "EndBossEndsRound: sent-home surfers appear to have awarded XP (" + std::to_string(Round->Xp - XpBeforeKill) + ")");

		// Restore maps table flag cleanly.
		for (FDataRow& Row : MapsTable.Rows)
			if (Row.Cells.Num() > ColIdx && Row.Cells[0] == TEXT("Coast")) { Row.Cells[ColIdx] = OldFlag; break; }
	}

	// ================================================================ 12-14. Classic boss stages & attacks (Bosses.cpp + BossMoves.cpp)

	static void TestClassicBossesCoreMoves()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 81, "boss_classic");
		if (!Round || !Car) return;

		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		const FRoad& Road0 = Round->Map().Roads[0];

		// 1. SurfVan: Unload drops real surfer crew onto the map.
		{
			FSurfer& Van = Round->Crowd()->Spawn("SurfVan", 0, 80.f, 0.f, 5.f, 0.1f);
			++Round->WaveSize;
			const int32 AliveBefore = Round->Crowd()->Alive();
			Expect(Round->Crowd()->StartMove(Van, EBossAct::DoorsOpen), "SurfVan: StartMove(DoorsOpen) failed");
			StepWorld(World, 3.0f);
			Expect(Round->Crowd()->Alive() > AliveBefore, "SurfVan: DoorsOpen/Unload dropped 0 crew surfers");
		}

		// 2. BoardGiant: Frontal shield reduces damage from front compared to damage from behind.
		Round->Crowd()->Clear();
		{
			FSurfer& Giant = Round->Crowd()->Spawn("BoardGiant", 0, 80.f, 0.f, 10.f, 0.1f);
			++Round->WaveSize;
			const int32 GiantId = Giant.Id;
			StepWorld(World, 0.1f);
			FSurfer* G = Round->Crowd()->Find(GiantId);
			Expect(G != nullptr, "BoardGiant: missing after spawn");
			if (G)
			{
				const FVector2f Fwd(FMath::Cos(FMath::DegreesToRadians(G->Yaw)), FMath::Sin(FMath::DegreesToRadians(G->Yaw)));
				// Place car directly in FRONT of BoardGiant -> frontal shield must reduce damage.
				const FVector2f FrontAt = G->Flat() + Fwd * 600.f;
				Car->PlaceAt(FVector(FrontAt.X, FrontAt.Y, Round->Crowd()->Ground(FrontAt, 1500.f)), FVector(-Fwd.X, -Fwd.Y, 0.f), 0.f);
				const float Hp0 = G->Health;
				Round->Crowd()->Hurt(*G, 100.f, { INDEX_NONE, "SquirtGun" });
				const float FrontTaken = Hp0 - G->Health;

				// Place car directly BEHIND BoardGiant -> unshielded full damage.
				const FVector2f BackAt = G->Flat() - Fwd * 600.f;
				Car->PlaceAt(FVector(BackAt.X, BackAt.Y, Round->Crowd()->Ground(BackAt, 1500.f)), FVector(Fwd.X, Fwd.Y, 0.f), 0.f);
				const float Hp1 = G->Health;
				Round->Crowd()->Hurt(*G, 100.f, { INDEX_NONE, "SquirtGun" });
				const float BackTaken = Hp1 - G->Health;
				Expect(FrontTaken < BackTaken * 0.7f, "BoardGiant: frontal shield did not reduce damage (front=" + std::to_string(FrontTaken) + ", back=" + std::to_string(BackTaken) + ")");
			}
		}

		// 3. KiteCaptain: Switch flies across to a different road.
		Round->Crowd()->Clear();
		{
			FSurfer& Cap = Round->Crowd()->Spawn("KiteCaptain", 0, 80.f, 0.f, 5.f, 0.1f);
			++Round->WaveSize;
			const int32 CapId = Cap.Id;
			const int32 StartRoad = Cap.Road;
			Expect(Round->Crowd()->StartMove(Cap, EBossAct::Switch), "KiteCaptain: StartMove(Switch) failed");
			StepWorld(World, 24.0f); // the flight across takes 18.5 s
			FSurfer* C = Round->Crowd()->Find(CapId);
			Expect(C != nullptr && C->Road != StartRoad, "KiteCaptain: Switch did not change road");
		}

		// 4. SurferKing: BigWave spawns a rolling FBossWave that hits a grounded car ahead, and DropCrew spawns surfers.
		Round->Crowd()->Clear();
		{
			const FVector2f P0 = Road0.At(80.f), P1 = Road0.At(95.f);
			const FVector2f Fwd = (P1 - P0).GetSafeNormal();
			FSurfer& King = Round->Crowd()->Spawn("SurferKing", 0, 80.f, 0.f, 10.f, 1.f);
			++Round->WaveSize;
			const int32 KingId = King.Id;
			// Park car 22 m ahead of SurferKing along road 0.
			const FVector2f CarSpot = Road0.At(102.f);
			Car->PlaceAt(FVector(CarSpot.X, CarSpot.Y, Round->Crowd()->Ground(CarSpot, 1500.f)), FVector(Fwd.X, Fwd.Y, 0.f), 0.f);
			StepWorld(World, 0.25f); // settle car wheels on ground
			Round->Health = Round->MaxHealth = 5000.f;

			FSurfer* K = Round->Crowd()->Find(KingId);
			Expect(K != nullptr && Round->Crowd()->StartMove(*K, EBossAct::BigWave), "SurferKing: StartMove(BigWave) failed");
			StepWorld(World, 5.0f);
			Expect(Round->Health < 5000.f, "SurferKing: BigWave did not damage grounded car ahead (Health=" + std::to_string(Round->Health) + ")");

			K = Round->Crowd()->Find(KingId);
			const int32 AliveBeforeDrop = Round->Crowd()->Alive();
			Expect(K != nullptr && Round->Crowd()->StartMove(*K, EBossAct::Drop), "SurferKing: StartMove(Drop) failed");
			StepWorld(World, 2.0f);
			Expect(Round->Crowd()->Alive() > AliveBeforeDrop, "SurferKing: Drop move spawned 0 crew surfers");
		}
	}

	// ================================================================ 12-14b. Boss clip-timing bugs (separate case to verify fix PR!)

	static void TestCrowdedCounters()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 181, "crowded-counters");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, .1f);
		Round->SkipQueue();
		ACrowd& Crowd = *Round->Crowd();

		// Defeating a marked pair must give exactly one chest, in either order.
		for (int First : { 0, 1 })
		{
			Crowd.Clear();
			Crowd.Spawn("Twins", 0, 80.f, 0.f, 1.f, 1.f).bChestCarrier = true;
			Crowd.Special.PairUp();
			Expect(Crowd.Surfers.Num() == 2, "both twins spawned");
			if (Crowd.Surfers.Num() != 2) continue;
			const int Before = Round->Loot()->MarkedDrops;
			Crowd.Hurt(Crowd.Surfers[First], 1000.f, { INDEX_NONE, "Ram" });
			Expect(Crowd.Alive() == 2 && Round->Loot()->MarkedDrops == Before, "one twin still fighting");
			Crowd.Hurt(Crowd.Surfers[1 - First], 1000.f, { INDEX_NONE, "Ram" });
			Expect(Crowd.Alive() == 0 && Round->Loot()->MarkedDrops == Before + 1, "marked twins lost their chest, first hit " + std::to_string(First));
		}

		// The saucer and Gouda remove guests without rolling their loot.
		// Ordinary surfers can go, but a promised chest must stay in play.
		Crowd.Clear();
		Round->WaveSize = 100;
		Crowd.Spawn("SurferKitchen", 0, 80.f, 0.f, 1.f, 1.f).bChestCarrier = true;
		Crowd.Spawn("Surfer", 0, 81.f, 0.f, 1.f, 1.f);
		Crowd.FillCells();
		FCornCritics Critics;
		Critics.Middle = Crowd.Surfers[0].Pos;
		Critics.Loop.Score = 10;
		Critics.Loop.Radius = 20.f;
		Critics.Pick(*Round);
		Expect(Crowd.Surfers[0].Mood != ESurferMood::Held && Crowd.Surfers[1].Mood == ESurferMood::Held, "the saucer must leave the marked guest");
		Critics.Stop(*Round);

		Crowd.Clear();
		Crowd.Spawn("SurferKitchen", 0, 80.f, 0.f, 1.f, 1.f).bChestCarrier = true;
		Crowd.Spawn("SurferLeader", 0, 81.f, 0.f, 1.f, 1.f);
		Crowd.Spawn("Surfer", 0, 82.f, 0.f, 1.f, 1.f);
		FSurfer& Mouse = Crowd.Spawn("PlanetGouda", 0, 83.f, 0.f, 1.f, 1.f);
		Crowd.FillCells();
		auto& Gouda = Crowd.Fresh.Meet(Mouse);
		Gouda.bArrived = true;
		Crowd.Fresh.Do(Mouse, Gouda, "Inhale");
		for (int i = 0; i < 3; ++i) Gouda.Ring[i] = false;
		for (int i = 0; i < 60; ++i) Crowd.Fresh.Move(Mouse, 1.f / 30.f);
		Expect(!Crowd.Surfers[0].bDead && !Crowd.Surfers[1].bDead && Crowd.Surfers[2].bDead, "Gouda must leave the carrier and the leader");

		// A car on a deck directly above the suitcase is near it in plan view
		// only. Move there after the growl, before the teeth close.
		Crowd.Clear();
		FSurfer& Bag = Crowd.Spawn("ExcessBaggage", 0, 80.f, 0.f, 1.f, 1.f);
		auto& Mind = Crowd.Fresh.Meet(Bag);
		Mind.bArrived = true;
		Mind.Stage = 2;
		Bag.Health = .15f * Bag.MaxHealth;
		Crowd.Fresh.Do(Bag, Mind, "Bite");
		Car->State.GroundedWheels = 4;
		Car->SetActorLocation(Bag.Pos + FVector(250, 0, 90));
		Crowd.Fresh.Move(Bag, .2f);
		Car->SetActorLocation(Bag.Pos + FVector(250, 0, 800));
		const float Before = Round->Health;
		for (int i = 0; i < 30; ++i) Crowd.Fresh.Move(Bag, 1.f / 30.f);
		Expect(Round->Health == Before && Mind.Does != "Hang", "the suitcase bit through a deck");

		// The other nine can still close the chain if a tower takes the
		// highlighted one. There must still be a way to break through.
		Crowd.Clear();
		for (int i = 0; i < 10; ++i) Crowd.Spawn("ChainSurfer", 0, 80.f + i, 0.f, 1.f, 1.f);
		Car->SetActorLocation(Crowd.Surfers[0].Pos + FVector(0, 0, 90));
		Car->State.Velocity = FVector::ZeroVector;
		auto& Ring = Crowd.Newer.Chains;
		Expect(Ring.Hurry(), "no chain formed on the road");
		if (!Ring.HasActive()) return;
		FSurfer* Old = Crowd.Find(Ring.Weak);
		Expect(Old != nullptr, "the chain started without a weak link");
		if (!Old) return;
		Crowd.Hurt(*Old, 1000.f, { INDEX_NONE, "Ram" });
		Crowd.Now += Ring.Gait() * .6f;
		Ring.Advance(.01f);
		FSurfer* Next = Crowd.Find(Ring.Weak);
		Expect(Ring.HasActive() && Next, "the chain lost its only weak link");
		if (!Next) return;
		const FVector2f Goal = Ring.Members.FindChecked(Next->Id).Goal;
		Next->Pos = FVector(Goal.X, Goal.Y, Car->GetActorLocation().Z - 90.);
		Car->SetActorLocation(Next->Pos + FVector(-100, 0, 90));
		Car->State.Velocity = FVector(800, 0, 0);
		Ring.Advance(.01f);
		Expect(!Ring.HasActive() && Car->IsFree(), "ramming the replacement link did not free the car");
	}

	static void TestShortEventWaves()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 191, "event-clocks");
		if (!Round || !Car) return;
		for (const char* Map : { "Ship", "Corn", "Airport", "Ski", "Moon" })
		{
			const FMapEventPlan* P = FMapTables::Event(FName(Map));
			Expect(P && P->Start > 1.f, std::string(Map) + " missing scheduled event");
			if (!P) continue;
			for (const bool Endless : { false, true })
			{
				const int Wave = Endless ? 30 + P->EndlessEvery : P->Wave;
				const std::string Label = std::string(Map) + " wave " + std::to_string(Wave);
				FMapEventClock Clock;
				const auto Step = [&](int N, bool Fighting, float Dt) { return Clock.Move(*P, N, 30, Endless, Fighting, Dt); };
				if (Endless) Step(31, true, .1f); // pick up after the regular event
				Expect(Step(Wave - 1, true, .1f) == EMapEventNews::Soon, Label + " gave no advance warning");
				Step(Wave, true, P->Start - .5f);
				Expect(Clock.Stage == EMapEvent::Soon, Label + " started too soon");
				const auto Saved = Clock;
				Step(Wave + 1, false, .6f);
				Expect(Clock.Stage != EMapEvent::Now, Label + " started in the break");
				Clock = Saved;
				Step(Wave + 1, true, .6f);
				Expect(Clock.Stage != EMapEvent::Now, Label + " started in the next wave");
				Clock = Saved;
				Expect(Step(Wave, true, .6f) == EMapEventNews::Began, Label + " failed to start on time");
				Clock.StopNow();
				Expect(Step(Wave + 1, false, .1f) == EMapEventNews::Ended, Label + " failed to end");
				Clock.Reset();
				Clock.StartNow();
				Expect(Step(Wave, true, .1f) == EMapEventNews::Began, Label + " ignored F1");
				Step(Wave, true, P->Seconds);
				Expect(Step(Wave, true, P->Start) != EMapEventNews::Began, Label + " played twice");
			}
		}
	}

	// Isolate the windup from body contact. Put the car on the centre line,
	// drive straight away at 8 m/s after 250 ms, or give it an established jump.
	static void TestAttackMarks()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 87, "attack-marks");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, .1f);
		Round->SkipQueue();
		ACrowd& Crowd = *Round->Crowd();
		// Centres of the actual ground spots, in cm. No gap at either end.
		for (const auto [From, To, Half] : { std::array<int, 3>{ -600, 600, 600 }, { 550, 850, 150 }, { 400, 1000, 250 },
			{ 300, 2100, 200 }, { 0, 1300, 450 }, { 0, 2600, 700 }, { -3000, 3000, 3000 } })
		{
			std::vector<float> Spots;
			AttackMarks::Along(From, To, Half, [&](float X) { Spots.push_back(X); });
			Expect(!Spots.empty(), "attack has no warning spots");
			if (Spots.empty()) continue;
			Expect(Spots.front() - Half == From && Spots.back() + Half == To, "attack mark misses an end");
			for (size_t i = 1; i < Spots.size(); ++i) Expect(Spots[i] - Spots[i - 1] <= 2 * Half, "gap in a warning");
		}

		struct FHit { const char* Boss; const char* Move; float Metres, Seconds, Damage; };
		const FHit Hits[] = {
			{ "BoardGiant", "Smash", 10, 1.533f, 20 }, { "KiteCaptain", "Smash", 7, 1.433f, 12 },
			{ "SharkRider", "Smash", 7, 1.033f, 15 }, { "SurferKing", "Smash", 9, .867f, 10 },
			{ "LordThermidor", "Snip", 8, 1.3f, 16 }, { "BigBrenda", "Peck", 7, 31.f / 30, 8 },
			{ "ExcessBaggage", "Timber", 9, 43.f / 30, 22 }, { "CuckooKlaus", "Door", 19, 26.f / 30, 14 },
			{ "CuckooKlaus", "Boot", 5, 1.1f, 12 }, { "PlanetGouda", "Burp", 26, 34.f / 30, 8 }
		};
		for (const int Hz : { 20, 60, 120 }) for (const FHit& Hit : Hits) for (int Response = 0; Response < 3; ++Response)
		{
			Crowd.Clear();
			FSurfer& S = Crowd.Spawn(FName(Hit.Boss), 0, 80.f, 0.f, 1.f, 1.f);
			S.Yaw = S.WasYaw = 0.f;
			S.Boss.Act = EBossAct::None;
			const bool Fresh = FFreshBosses::Knows(S);
			const std::string Label = std::string(Hit.Boss) + " " + Hit.Move + " at " + std::to_string(Hz) + " Hz";
			if (Fresh)
			{
				auto& Mind = Crowd.Fresh.Meet(S);
				Mind.bArrived = true;
				Crowd.Fresh.Do(S, Mind, FName(Hit.Move));
			}
			else Expect(Crowd.StartMove(S, EBossAct::Smash), Label + " did not start");
			const float Dt = 1.f / Hz;
			const FVector Aim = S.Pos + FVector(Hit.Metres * 100, 0, 100 - S.Lift);
			const float Before = Round->Health;
			float First = -1.f;
			bool Marked = false;
			for (int Step = 1; Step <= FMath::CeilToInt((Hit.Seconds + .14f) * Hz); ++Step)
			{
				const float T = Step * Dt;
				const float Travel = Response == 1 ? FMath::Max(T - .25f, 0.f) * 800.f : 0.f;
				Car->SetActorLocation(Aim + FVector(Travel, 0, 0));
				Car->State.GroundedWheels = Response == 2 ? 0 : 4;
				Car->State.AirTime = Response == 2 ? .4f : 0.f;
				if (Fresh)
				{
					Crowd.Fresh.Move(S, Dt);
					Marked |= Crowd.Fresh.Find(S)->MarkShare > 0.f && T < Hit.Seconds - .25f;
				}
				else Crowd.MoveBoss(S, Dt);
				if (Before > Round->Health) { First = T; break; }
			}
			if (Fresh) Expect(Marked, Label + " never showed a warning");
			if (!Response)
			{
				Expect(FMath::Abs(First - Hit.Seconds) <= 2.1f * Dt, Label + " first hit at " + std::to_string(First));
				Expect(FMath::IsNearlyEqual(Before - Round->Health, Hit.Damage, .01f), Label + " dealt " + std::to_string(Before - Round->Health));
			}
			else Expect(First < 0.f, Label + (Response == 1 ? " caught a car driving away" : " caught a jump"));
		}
	}

	static void TestClassicBossClipTimedAttacks()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 82, "boss_clips");
		if (!Round || !Car) return;

		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		const FRoad& Road0 = Round->Map().Roads[0];

		// Bug 1: SurferKing Tantrum when HP < 66% must update S.Model to 1 and exit Tantrum (not loop forever!).
		{
			FSurfer& King = Round->Crowd()->Spawn("SurferKing", 0, 80.f, 0.f, 10.f, 1.f);
			++Round->WaveSize;
			const int32 KingId = King.Id;
			King.Health = King.MaxHealth * 0.50f; // below 66% Step1 threshold
			StepWorld(World, 8.0f); // with the real clips his entrance takes 4 s and the tantrum 2 s
			FSurfer* K = Round->Crowd()->Find(KingId);
			Expect(K != nullptr, "SurferKing: missing after Tantrum");
			if (K)
			{
				Expect(K->Model >= 1, "SurferKing: Tantrum stuck with S.Model=" + std::to_string(K->Model) + " (ClipSeconds(Tantrum)==0 infinite loop!)");
				Expect(K->Boss.Act != EBossAct::Tantrum, "SurferKing: still locked in EBossAct::Tantrum after 8s");
			}
		}

		// Bug 2: BoardGiant MoveSmash must hit a grounded car directly ahead (not exit on frame 1 when ClipSeconds(Attack)==0!).
		Round->Crowd()->Clear();
		{
			const FVector2f P0 = Road0.At(80.f), P1 = Road0.At(92.f);
			const FVector2f Fwd = (P1 - P0).GetSafeNormal();
			FSurfer& Giant = Round->Crowd()->Spawn("BoardGiant", 0, 80.f, 0.f, 10.f, 1.f);
			++Round->WaveSize;
			const int32 GiantId = Giant.Id;
			const FVector2f CarSpot = P0 + Fwd * 600.f; // 6 m directly ahead
			Car->PlaceAt(FVector(CarSpot.X, CarSpot.Y, Round->Crowd()->Ground(CarSpot, 1500.f)), FVector(Fwd.X, Fwd.Y, 0.f), 0.f);
			StepWorld(World, 0.25f);
			Round->Health = Round->MaxHealth = 5000.f;
			FSurfer* G = Round->Crowd()->Find(GiantId);
			Expect(G != nullptr && Round->Crowd()->StartMove(*G, EBossAct::Smash), "BoardGiant: StartMove(Smash) failed");
			StepWorld(World, 2.5f);
			Expect(Round->Health < 5000.f, "BoardGiant: MoveSmash dealt 0 damage to car ahead (ClipSeconds(Attack)==0!)");
		}

		// Bug 3: SharkRider Dive -> Under -> Pop must set bUnder while underground AND hit nearby tower/car on Pop!
		Round->Crowd()->Clear();
		{
			ATowerActor* TargetTower = nullptr;
			int32 TargetSite = INDEX_NONE;
			for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
			{
				const FVector2f SPos(float(Round->Map().Sites[s].Where.X), float(Round->Map().Sites[s].Where.Y));
				const float AlongS = Road0.Closest(SPos);
				const float DistM = FVector2f::Distance(SPos, Road0.At(AlongS)) / 100.f;
				if (DistM < 25.f && AlongS > 60.f && AlongS < 200.f && TowerFit::Fits(*Round, Round->Map().Sites[s], "WaterCannon"))
				{
					TargetTower = Round->Build(s, "WaterCannon");
					if (TargetTower) { TargetSite = s; break; }
				}
			}
			Expect(TargetTower != nullptr, "SharkRider: failed to build road-0 target tower");
			if (TargetTower)
			{
				const FVector2f By = FShore::Beside(*TargetTower, 0);
				const float SpawnAlong = FMath::Max(By.Y - 18.f, 25.f);
				FSurfer& Shark = Round->Crowd()->Spawn("SharkRider", 0, SpawnAlong, 0.f, 10.f, 1.f);
				++Round->WaveSize;
				const int32 SharkId = Shark.Id;
				const float TowerHpBefore = TargetTower->Health;
				Expect(Round->Crowd()->StartMove(Shark, EBossAct::Dive), "SharkRider: StartMove(Dive) failed");

				bool bSawUnder = false;
				for (int32 step = 0; step < 420; ++step)
				{
					World->Step(1.f / 60.f);
					if (const FSurfer* Sh = Round->Crowd()->Find(SharkId); Sh && Sh->bUnder) bSawUnder = true;
				}
				Expect(bSawUnder, "SharkRider: never set bUnder=true during Dive/Under");
				Expect(TargetTower->Health < TowerHpBefore || TargetTower->IsKnockedOut(),
				       "SharkRider: Pop dealt 0 damage to target tower on site " + std::to_string(TargetSite) + " (ClipSeconds(Pop)==0!)");
			}
		}
	}

	// ================================================================ 15. All 5 fresh bosses sustained combat phases & armor mechanics

	static void TestFreshBossesCombatPhases()
	{
		const FName FreshList[5] = { "LordThermidor", "BigBrenda", "ExcessBaggage", "CuckooKlaus", "PlanetGouda" };
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 91, "boss_fresh");
		if (!Round || !Car) return;

		Round->StartWave();
		StepWorld(World, 0.1f);
		const FRoad& Road0 = Round->Map().Roads[0];
		const FVector2f P0 = Road0.At(110.f), P1 = Road0.At(122.f);
		const FVector2f Fwd = (P1 - P0).GetSafeNormal();

		for (const FName BossName : FreshList)
		{
			Round->Crowd()->Clear();
			const std::string Tag = std::string("FreshBoss:") + ToUtf8(*BossName.ToString());
			FSurfer& Boss = Round->Crowd()->Spawn(BossName, 0, 100.f, 0.f, 2.f, 1.f);
			++Round->WaveSize;
			const int32 BossId = Boss.Id;
			Expect(FFreshBosses::Knows(Boss), Tag + ": FFreshBosses::Knows returned false");

			// Park car near the boss and let Entrance (110-120 frames = 3.7-4.0s) finish so Takes() applies real boss rules.
			Car->PlaceAt(FVector(P0.X, P0.Y, Round->Crowd()->Ground(P0, 1500.f)), FVector(Fwd.X, Fwd.Y, 0.f), 0.f);
			StepWorld(World, 4.3f);

			if (BossName == "ExcessBaggage")
			{
				// ExcessBaggage cannot be one-shot through nested suitcases: Stage 0 caps at 50% (Burst_1),
				// Stage 1 caps at 18% (Burst_2), and Stage 2 allows lethal finish.
				FSurfer* B = Round->Crowd()->Find(BossId);
				Expect(B != nullptr && !B->bDead, Tag + ": missing after Arrive");
				if (B)
				{
					Round->Crowd()->Hurt(*B, B->MaxHealth * 5.f, { INDEX_NONE, "SquirtGun" });
					Expect(!B->bDead && B->Health >= B->MaxHealth * 0.49f, Tag + ": Stage 0 did not cap damage at 50% (hp=" + std::to_string(B->Health / B->MaxHealth) + ")");
					StepWorld(World, 3.0f); // let Burst_1 finish and enter Stage 1

					B = Round->Crowd()->Find(BossId);
					Expect(B != nullptr && !B->bDead, Tag + ": died during Burst_1");
					if (B)
					{
						Round->Crowd()->Hurt(*B, B->MaxHealth * 5.f, { INDEX_NONE, "SquirtGun" });
						Expect(!B->bDead && B->Health >= B->MaxHealth * 0.17f && B->Health < B->MaxHealth * 0.49f,
						       Tag + ": Stage 1 did not cap damage at 18% (hp=" + std::to_string(B->Health / B->MaxHealth) + ")");
						StepWorld(World, 3.0f); // let Burst_2 finish and enter Stage 2
					}
				}
			}
			else
			{
				if (BossName == "BigBrenda")
				{
					// BigBrenda takes 1.3x extra damage from behind compared to the front.
					if (FSurfer* B = Round->Crowd()->Find(BossId); B && !B->bDead)
					{
						const FVector2f BFwd(FMath::Cos(FMath::DegreesToRadians(B->Yaw)), FMath::Sin(FMath::DegreesToRadians(B->Yaw)));
						const FVector2f FrontAt = B->Flat() + BFwd * 500.f;
						Car->PlaceAt(FVector(FrontAt.X, FrontAt.Y, Round->Crowd()->Ground(FrontAt, 1500.f)), FVector(-BFwd.X, -BFwd.Y, 0.f), 0.f);
						const float HpA = B->Health;
						Round->Crowd()->Hurt(*B, 100.f, { INDEX_NONE, "SquirtGun" });
						const float FrontDmg = HpA - B->Health;

						const FVector2f BackAt = B->Flat() - BFwd * 500.f;
						Car->PlaceAt(FVector(BackAt.X, BackAt.Y, Round->Crowd()->Ground(BackAt, 1500.f)), FVector(BFwd.X, BFwd.Y, 0.f), 0.f);
						const float HpB = B->Health;
						Round->Crowd()->Hurt(*B, 100.f, { INDEX_NONE, "SquirtGun" });
						const float BackDmg = HpB - B->Health;
						Expect(BackDmg > FrontDmg * 1.15f, Tag + ": behind bonus did not trigger (front=" + std::to_string(FrontDmg) + ", back=" + std::to_string(BackDmg) + ")");
					}
				}
				else if (BossName == "PlanetGouda")
				{
					// PlanetGouda's intact ring reduces incoming damage to ~40%.
					if (FSurfer* B = Round->Crowd()->Find(BossId); B && !B->bDead)
					{
						const float HpA = B->Health;
						Round->Crowd()->Hurt(*B, 100.f, { INDEX_NONE, "SquirtGun" });
						const float RingDmg = HpA - B->Health;
						Expect(RingDmg > 1.f && RingDmg < 65.f, Tag + ": intact ring did not reduce damage (took=" + std::to_string(RingDmg) + "/100)");
					}
				}

				// Chip boss HP across stages while stepping combat.
				for (const float ChipShare : { 0.25f, 0.35f, 0.25f })
				{
					if (FSurfer* B = Round->Crowd()->Find(BossId); B && !B->bDead)
					{
						const float HpBefore = B->Health;
						Round->Crowd()->Hurt(*B, B->MaxHealth * ChipShare, { INDEX_NONE, "SquirtGun" });
						Expect(B->Health < HpBefore, Tag + ": Hurt() did not reduce HP across stage");
					}
					StepWorld(World, 1.5f);
				}
			}

			// Finish boss cleanly and verify dead & all transforms finite.
			if (FSurfer* B = Round->Crowd()->Find(BossId); B && !B->bDead)
				Round->Crowd()->Hurt(*B, B->MaxHealth * 5.f, { INDEX_NONE, "Ram" });
			StepWorld(World, 0.5f);
			const FSurfer* After = Round->Crowd()->Find(BossId);
			Expect(!After || After->bDead, Tag + ": boss did not die after lethal damage");
			Expect(Finite3(Car->GetActorLocation()), Tag + ": non-finite car location");
		}
	}

	// ================================================================ 16. Merged tower creation, XP cost & combat effect

	static void TestMergedTowerCombatEffect()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 101, "merged_towers");
		if (!Round || !Car) return;

		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "WaterCannon", "Freezer", SiteA, SiteB);
		Expect(SiteA != INDEX_NONE && SiteB != INDEX_NONE, "MergedTowers: no linked Coast sites found");
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) return;

		ATowerActor* TA = Round->Build(SiteA, "WaterCannon");
		ATowerActor* TB = Round->Build(SiteB, "Freezer");
		Expect(TA && TB, "MergedTowers: failed to build pair");
		if (!TA || !TB) return;

		while (TA->Tier[0] < 6 && TA->CanUpgrade(0)) TA->Upgrade(0);
		while (TB->Tier[0] < 6 && TB->CanUpgrade(0)) TB->Upgrade(0);
		Round->LinkTowers();

		ATowerActor* Merged = MergedTowers::Merge(*Round, *TA, *TB);
		Expect(Merged != nullptr, "MergedTowers: Merge(WaterCannon+Freezer) failed");
		Expect(Merged && MergedTowers::IsMerged(*Merged), "MergedTowers: merged actor not flagged IsMerged");
		Expect(Merged && !Merged->CanUpgrade(0), "MergedTowers: merged tower must not allow further upgrades");
		Expect(MergedTowers::Whole(*Round, *TA) == Merged && MergedTowers::Whole(*Round, *TB) == Merged, "MergedTowers: Whole() mismatch after Merge");
		if (!Merged) return;

		// Spawn durable SurferKitchen along the merged tower's closest road FAR from TA and TB (>65 m away,
		// beyond both individual towers' range) so ONLY SlushieMachine's whole-road slush wave can hit them.
		int32 BestRoad = 0;
		float BestDist = 1e9f;
		float BestAlong = 50.f;
		for (int32 r = 0; r < Merged->Site->Near.Num(); ++r)
		{
			if (Merged->Site->Near[r].X < BestDist)
			{
				BestDist = Merged->Site->Near[r].X;
				BestRoad = r;
				BestAlong = Merged->Site->Near[r].Y;
			}
		}
		const FRoad& MergeRoad = Round->Map().Roads[BestRoad];
		const float TargetAlong = BestAlong > 90.f ? 15.f : FMath::Min(BestAlong + 80.f, MergeRoad.Length() - 20.f);
		TArray<int32> Ids;
		for (int32 i = 0; i < 10; ++i)
		{
			const float AlongI = FMath::Clamp(TargetAlong + float(i) * 1.5f, 5.f, MergeRoad.Length() - 10.f);
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", BestRoad, AlongI, 0.f, 5.f, 0.1f);
			Round->Crowd()->Stop(S, 12.f, false);
			Ids.Add(S.Id);
			++Round->WaveSize;
		}
		StepWorld(World, 12.0f);

		int32 DamagedCount = 0;
		for (const int32 Id : Ids)
		{
			const FSurfer* S = Round->Crowd()->Find(Id);
			if (!S || S->bDead || S->Health < S->MaxHealth * 0.99f) ++DamagedCount;
		}
		Expect(DamagedCount >= 5, "MergedTowers: SlushieMachine whole-road power damaged too few distant surfers (" + std::to_string(DamagedCount) + "/10)");
	}

	// ================================================================ 17. TowTruck hooking, moving & PutBack (TowTower.cpp)

	/** One fixed price for each upgrade, savings that stay, and goals a tower works towards by itself. */
	static void TestTowerSavingsAndGoals()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 111, "tower_goals");
		if (!Round || !Car) return;
		TArray<ATowerActor*> Made;
		for (int32 s = 0; s < Round->Map().Sites.Num() && Made.Num() < 3; ++s) if (ATowerActor* T = Round->TowerAt(s) ? nullptr : Round->Build(s, "WaterCannon")) Made.Add(T);
		Expect(Made.Num() == 3, "goals: three water cannons");
		if (Made.Num() < 3) return;
		ATowerActor& T = *Made[0];

		// The price depends on the tier alone, not on what the tower has on the other path.
		const int32 First = T.Price(1);
		int32 Was = 0;
		for (int32 i = 0; i < 6; ++i) { const int32 Costs = T.Info->Upgrades[0][i].XpCost; Expect(Costs > Was, "goals: every tier costs more than the one before"); Was = Costs; }
		T.Upgrade(0); T.Upgrade(0);
		Expect(T.Price(1) == First, "goals: upgrades on one path must not make the other one dearer");

		// Savings pay first, the player pays the rest, and what's left over stays.
		Round->Xp = 1000;
		T.Bar = 40.f;
		const int32 Third = T.Price(0);
		Expect(T.Missing(0) == Third - 40 && Round->PayUpgrade(T, 0), "goals: a part from the savings");
		Expect(T.Tier[0] == 3 && Round->Xp == 1000 - (Third - 40) && T.Bar == 0.f, "goals: the player pays only what is missing");
		T.Bar = First + 25.f;
		Round->Xp = 0;
		Expect(Round->PayUpgrade(T, 1) && Round->Xp == 0 && FMath::IsNearlyEqual(T.Bar, 25.f), "goals: savings alone are enough without any XP, and the rest stays");
		T.Bar = 0.f;
		Expect(!Round->PayUpgrade(T, 1) && T.Tier[1] == 1, "goals: nobody pays with nothing");

		// Without a goal nothing is ever bought, however much there is.
		Round->Xp = 5000; T.Bar = 5000.f;
		StepWorld(World, 3.f);
		Expect(T.Tier[0] == 3 && T.Tier[1] == 1 && Round->Xp == 5000, "goals: without a goal a tower must not spend anything");
		Expect(T.IsReady(), "goals: it says that it has saved enough");

		// Closed and finished upgrades can't be a goal. The same one again takes it away.
		Expect(!Round->ToggleGoal(T, 1, 3) && !Round->ToggleGoal(T, 0, 3) && !T.HasGoal(), "goals: a closed path or an upgrade it has is no goal");
		Expect(Round->ToggleGoal(T, 0, 5) && T.HasGoal() && Round->ToggleGoal(T, 0, 5) && !T.HasGoal(), "goals: the same one again removes it");

		// With savings alone: up to the goal and no further, without a single XP of the player.
		Round->Xp = 0;
		const float Costs = T.Info->Upgrades[0][3].XpCost + T.Info->Upgrades[0][4].XpCost;
		T.Bar = Costs + 10.f;
		Round->ToggleGoal(T, 0, 5);
		StepWorld(World, 3.f);
		Expect(T.Tier[0] == 5 && T.Tier[1] == 1 && !T.HasGoal() && FMath::Abs(T.Bar - 10.f) < 1.f && Round->Xp == 0, "goals: two steps from its savings, then the goal is done");

		// The player's XP fills the gap, unless that is switched off or has to stay.
		ATowerActor& B = *Made[1];
		B.Bar = 0.f; Round->Xp = 100;
		Round->ToggleGoal(B, 0, 6);
		ARoundGame::bGoalsTakeXp = false;
		StepWorld(World, 2.f);
		Expect(B.Tier[0] == 0 && Round->Xp == 100, "goals: switched off, they leave the player's XP alone");
		ARoundGame::bGoalsTakeXp = true; ARoundGame::GoalsLeave = 60.f;
		StepWorld(World, 2.f);
		Expect(B.Tier[0] == 1 && Round->Xp >= 60, "goals: they leave as much as they are told to");
		ARoundGame::GoalsLeave = 0.f;
		Round->Xp = 0; B.Bar = 0.f;

		// Knocked out it waits and keeps both. The other path past tier 2 ends the goal.
		B.HurtTower(100000.f); B.Bar = 500.f;
		StepWorld(World, 1.f);
		Expect(B.Tier[0] == 1 && B.HasGoal(), "goals: a broken tower buys nothing and forgets nothing");
		B.Repair(); B.Bar = 0.f; Round->Xp = 0;
		for (int32 i = 0; i < 3; ++i) B.Upgrade(1);
		Expect(!B.HasGoal(), "goals: the way there is closed, so the goal is gone");

		// A free one is still a free one of any size, and it costs neither savings nor XP.
		ATowerActor& C = *Made[2];
		C.bFree = true; C.Bar = 33.f;
		Expect(!Round->PayUpgrade(C, 0), "goals: nobody pays by mistake while a free one waits");
		Expect(Round->FreeUpgrade(C, 0) && C.Tier[0] == 1 && !C.bFree && C.Bar == 33.f, "goals: the free one leaves the savings alone");

		// The crown's offer stays open while a tower with a goal buys steps, and one tower takes it for all.
		AFinds* Finds = AFinds::Of(Round);
		if (!Finds) return;
		Finds->Gift.Reset();
		for (ATowerActor* X : Made) { X->bFree = true; Finds->Gift.Add(X); }
		C.Bar = C.Price(0); Round->Xp = 0;
		Round->ToggleGoal(C, 0, 2);
		StepWorld(World, 1.5f);
		Expect(C.Tier[0] == 2 && C.bFree && T.bFree, "goals: a step from savings doesn't use up the crown's gift");
		Expect(Round->FreeUpgrade(T, 0), "goals: the crown's gift is taken");
		StepWorld(World, .5f);
		Expect(!T.bFree && !B.bFree && !C.bFree, "goals: and then it's gone for everybody");
	}

	/** The panel's own buttons: right mouse button on an upgrade, G, and X on the gamepad. */
	static void TestGoalButtons()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 111, "goal_buttons");
		if (!Round || !Car) return;
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		Expect(PC && PC->Panel, "goal buttons: the round has its signs");
		if (!PC || !PC->Panel) return;
		SRoundScreens& Signs = *PC->Panel;
		Signs.Owner = PC; Signs.Round = Round;
		ATowerActor* T = nullptr;
		for (int32 s = 0; s < Round->Map().Sites.Num() && !T; ++s) T = Round->TowerAt(s) ? nullptr : Round->Build(s, "WaterCannon");
		if (!T) { Expect(false, "goal buttons: a tower"); return; }
		Round->SetBuilding(true);
		Signs.Chosen = T; Signs.SubPath = 0; Signs.SubTier = 4; Signs.SixAt = -100;
		Sign::FSpot Tile;
		Tile.Id = "Tier4"; Tile.At = { 400, 400 }; Tile.Size = { 100, 100 };
		Signs.Spots.All = { Tile }; Signs.Spots.Current = "Tier4";
		const auto Is = [&] { return T->Goals[0] == 4; };
		Signs.bOver = true;
		Expect(Signs.Press(EKeys::RightMouseButton) && Is() && Signs.Chosen.IsValid(), "goal buttons: the right mouse button on an upgrade makes it the goal");
		Expect(Signs.Press(EKeys::RightMouseButton) && !T->HasGoal() && Signs.Chosen.IsValid(), "goal buttons: once more removes it");
		Expect(Signs.Press(EKeys::Gamepad_FaceButton_Left) && Is(), "goal buttons: X on the gamepad");
		Expect(Signs.Press(EKeys::G) && !T->HasGoal(), "goal buttons: G on the keyboard");
		Signs.bOver = false;
		Expect(Signs.Press(EKeys::RightMouseButton) && !T->HasGoal() && !Signs.Chosen.IsValid(), "goal buttons: beside the upgrades the right mouse button still goes back");
		Round->SetBuilding(false);
	}

	static void TestIslandOrders()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 111, "island_orders");
		if (!Round || !Car) return;
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		if (!PC || !PC->Panel) { Expect(false, "island: no controls"); return; }
		SRoundScreens& UI = *PC->Panel;
		UI.Owner = PC; UI.Round = Round;
		Round->Xp = 10000;
		TArray<ATowerActor*> Cannons;
		for (int32 S = 0; S < Round->Map().OwnSites && Cannons.Num() < 10; ++S)
			if (ATowerActor* T = Round->Build(S, "WaterCannon")) Cannons.Add(T);
		if (Cannons.Num() != 10) { Expect(false, "island: ten cannons"); return; }
		Round->SetBuilding(true);
		const auto Wallet = Round->Xp;
		Cannons[0]->Bar = 17;
		Cannons[1]->Bar = 420;  // more than enough for itself, none of that pays for anyone else
		Cannons[2]->bFree = true;
		Cannons[3]->SetGoal(1, 3);
		for (int32 N = 0; N < 3; ++N) Cannons[4]->Upgrade(0);
		Cannons[4]->SetGoal(0, 6);
		Cannons[5]->HurtTower(1.e6f);
		UI.PickTower(*Cannons[0]);
		UI.BeginGroup("WaterCannon");
		UI.ChooseTier(1, 3);
		Expect(UI.GroupCost() == 0, "island: default uses none of the wallet");
		ARoundGame::bGoalsTakeXp = true;
		Expect(UI.GroupCost() == 8 * (30 + 50 + 100) - 17, "island: maximum uses each tower's own savings only");
		UI.Press(EKeys::Q);
		UI.Press(EKeys::Gamepad_RightShoulder);
		UI.Press(EKeys::Escape);
		Expect(!UI.GroupOpen() && !Cannons[0]->HasGoal() && Round->Xp == Wallet, "island: reviewing and canceling never buys or sets goals");
		UI.BeginGroup("WaterCannon");
		UI.ChooseTier(1, 3);
		UI.ApplyGroup();
		for (int32 J = 0; J < Cannons.Num(); ++J)
		{
			const ATowerActor& T = *Cannons[J];
			Expect(J == 4 ? T.Goals[0] == 6 : T.Goals[1] == 3,
				"island: existing, locked and knocked-out towers keep the correct goal");
		}
		Expect(Cannons[2]->bFree && Round->Xp == Wallet && Cannons[1]->Bar == 420, "island: no spending or taking free upgrades on confirm");
		UI.ChooseTier(0, 1); UI.ChooseTier(1, 1);
		Expect(!Cannons[0]->Tier[0] && !Cannons[0]->Tier[1] && Round->Xp == Wallet, "island: a tier number only previews");
		UI.Press(EKeys::E);
		UI.Press(EKeys::Gamepad_LeftShoulder);
		Expect(Cannons[0]->Tier[0] == 1 && Cannons[0]->Tier[1] == 1 && Round->Xp == Wallet - 43,
			"island: one purchase per button with savings first");
		Round->SetBuilding(false);
	}

	static void CheckLandingCounts(bool bCrossings)
	{
		const TGuardValue<bool> Crossings(ACrowd::bBreakingWaves, bCrossings);
		ARoundGame* R = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(R, Car, 284, "landing_counts");
		if (!R || !Car) return;
		// The harness ships one collision scene. The spawn queue uses each island's road data,
		// schedule and bosses directly, without moving any actors or requiring the other scenes.
		int32 Checked = 0, Shared = 0, Different = 0;
		for (const FName Map : { FName("Coast"), FName("Redwater"), FName("Dam"), FName("Ship"),
			FName("Corn"), FName("Airport"), FName("Ski"), FName("Moon") })
		{
			if (!R->Roads.Load(Map)) { Expect(false, "landing: missing roads"); continue; }
			R->Waves = FGameData::Get().Waves(ARoundGame::WaveList(Map, "Normal"), Map);
			R->HarderEnd(R->Waves);
			R->UsualWaves = R->Waves.Num();
			Expect(R->UsualWaves == 30, "landing: 30 normal waves on each island");
			for (int32 Number = 1; Number <= R->UsualWaves; ++Number)
			{
				R->SkipTo(Number);
				// Reproduce the Ship case where the preselected road gets only a small scripted group.
				if (Map == "Ship" && Number == 21) R->MainRoads.Add(Number, 3);
				TowerSigns::FBoard Forecast;
				Forecast.Read(*R);
				R->StartWave();
				TArray<int32> Counts;
				Counts.Init(0, R->Map().Roads.Num());
				for (const auto& G : R->Queue)
				{
					if (!Counts.IsValidIndex(G.Road)) { Expect(false, "landing: nonexistent road in queue"); continue; }
					Counts[G.Road] += G.Count;
				}
				int32 Possible = 0;
				R->SurfersLeft(&Possible);
				Expect(Forecast.ExtraRiders == Possible, "landing: optional riders match spare places on the actual queue");
				int32 Max = 0;
				for (int32 N : Counts) Max = FMath::Max(Max, N);
				int32 Close = 0, Leader = INDEX_NONE;
				for (int32 I = 0; I < Counts.Num(); ++I)
				{
					if (Counts[I] == Max) Leader = I;
					if (Max - Counts[I] <= Max / 20) ++Close;
				}
				Expect(Max > 0 && R->Wave() == Number && Forecast.Wave == Number, "landing: forecast and real queue are for the same wave");
				const int32 Planned = R->MainRoad();
				if (Counts.IsValidIndex(Planned) && Max - Counts[Planned] > Max / 20) ++Different;
				if (Close > 1)
				{
					++Shared;
					Expect(Forecast.MainRoad == INDEX_NONE && Forecast.LandingCount == 0 && Forecast.RoadName == TEXT("All roads"),
						"landing: a close finish has no individual tint or landing badge");
				}
				else if (Leader != INDEX_NONE)
				{
					Expect(Forecast.MainRoad == Leader && Forecast.LandingCount == Max && Forecast.RoadName == R->Map().Roads[Leader].DisplayName,
						"landing: label, tint, count and range filter follow the busiest real arrival");
				}
				++Checked;
			}
		}
		Expect(Checked == 240 && Shared > 0 && Different > 0, "landing: all waves, including close calls and scripted overrides");
	}

	static void TestLandingCounts()
	{
		CheckLandingCounts(false);
		CheckLandingCounts(true);
	}

	static void CheckTowerSigns(bool bCrossings)
	{
		const TGuardValue<bool> Crossings(ACrowd::bBreakingWaves, bCrossings);
		ARoundGame* R = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(R, Car, 284, "tower_signs");
		if (!R || !Car) return;
		const auto& D = FGameData::Get();
		for (const FName Kind : D.TowerOrder) if (const auto* I = D.Tower(Kind); I && I->bReady)
			for (int32 Path : { 0, 1 }) Expect(TowerSigns::Path(*I, Path) != TowerSigns::None, "board: a symbol on each path");
		ATowerActor* A = R->Build(0, "WaterCannon");
		ATowerActor* B = R->Build(1, "Freezer");
		if (!A || !B) { Expect(false, "board: two towers"); return; }
		A->Upgrade(1); B->Upgrade(0);
		R->SkipTo(21);
		TowerSigns::FBoard Board;
		Board.Read(*R);
		Expect(Board.Wave == 21 && Board.MainRoad != INDEX_NONE, "board: distinct busiest landing on Coast wave 21");
		Expect(Board.Island[TowerSigns::Strong] == 1 && Board.Island[TowerSigns::Far] == 1 && Board.Island[TowerSigns::Slow] == 1,
			"board: both uses of the upgraded cannon count, plus the freezer");
		B->HurtTower(1.e6f);
		Board.Read(*R);
		Expect(!Board.Island[TowerSigns::Slow], "board: a broken tower cannot cover a road");
		R->StartWave();
		int32 Sum = 0;
		for (const auto& X : Board.Coming)
		{
			int32 Queued = 0;
			for (const auto& G : R->Queue) if (G.Enemy == X.Name) Queued += G.Count;
			Expect(Queued == X.Many, "board: counts include actual hunter replacements and specials");
			Sum += X.Many;
		}
		int32 AtLanding = 0;
		int32 Traffic[TowerSigns::Count] = {};
		for (const auto& G : R->Queue)
		{
			if (G.Road == Board.MainRoad) AtLanding += G.Count;
			const int32 Kind = TowerSigns::Enemy(G.Enemy);
			if (Kind != TowerSigns::None) Traffic[Kind] += G.Count;
		}
		for (int32 I = 0; I < TowerSigns::Count; ++I)
			Expect(Traffic[I] == Board.Traffic[I], "board: upgrade comparisons count only scheduled groups");
		Expect(AtLanding > 0 && AtLanding == Board.LandingCount, "board: landing sign matches the real wave 21 on Medium");
		int32 Possible = 0;
		Expect(Sum && Sum == R->SurfersInWave(), "board: enemy rows match the scheduled wave");
		Expect(Sum + Board.ExtraRiders == R->SurfersLeft(&Possible), "board: only the total with extra riders matches the HUD maximum");
		Expect(bCrossings ? Possible > 0 : Possible == 0, "board: only breaking waves reserve rider places");
	}

	static void TestTowerSigns()
	{
		CheckTowerSigns(false);
		CheckTowerSigns(true);
	}

	static void TestUndoAfterDriving()
	{
		ARoundGame* R = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(R, Car, 3372, "undo_after_driving");
		if (!R || !Car) return;
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		if (!PC || !PC->Panel) { Expect(false, "undo: no controller"); return; }
		SRoundScreens& UI = *PC->Panel;
		UI.Owner = PC; UI.Round = R;
		const auto Tap = [PC](FKey Key)
		{
			PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key, IE_Pressed, 1.f));
			PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key, IE_Released, 0.f));
		};
		ATowerActor* A = R->Build(0, "WaterCannon");
		ATowerActor* B = R->Build(1, "Freezer");
		if (!A || !B) { Expect(false, "undo: two towers"); return; }
		Tap(EKeys::B);
		StepWorld(World, .1f);
		UI.Chosen = A; UI.SubPath = 0; UI.SubTier = 1;
		UI.Buy();
		Expect(A->Tier[0] == 1 && UI.Purchases.Available(), "undo: first visit has a purchase");
		ARoundGame::bGoalsTakeXp = true;
		B->SetGoal(0, 1);
		R->SetBuilding(false);
		R->StartWave();
		StepWorld(World, 1.f);
		const int32 Paid = R->Xp;
		Expect(B->Tier[0] == 1 && !R->IsBuilding(), "undo: the goal bought its tier while driving");
		// Both key presses can arrive before the controller's next tick.
		Tap(EKeys::B);
		Tap(EKeys::Z);
		Expect(R->IsBuilding() && A->Tier[0] == 1 && B->Tier[0] == 1 && R->Xp == Paid,
			"undo: reopening the map must not rewind the wallet across a wave");
	}

	/** On a gamepad View stays held while X undoes one step after the other, and Y walks from one tower that needs something to the next. */
	static void TestPadHoldsView()
	{
		ARoundGame* R = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(R, Car, 3373, "pad_holds_view");
		if (!R || !Car) return;
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		if (!PC || !PC->Panel) { Expect(false, "pad: no controller"); return; }
		SRoundScreens& UI = *PC->Panel;
		UI.Owner = PC; UI.Round = R;
		const auto Send = [PC](FKey Key, EInputEvent Event) { PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key, Event, Event == IE_Pressed ? 1.f : 0.f)); };
		const auto Tap = [&Send](FKey Key) { Send(Key, IE_Pressed); Send(Key, IE_Released); };
		ATowerActor* A = R->Build(0, "WaterCannon");
		ATowerActor* B = R->Build(1, "Freezer");
		if (!A || !B) { Expect(false, "pad: two towers"); return; }
		A->bFree = B->bFree = true; // both ask for attention
		Tap(EKeys::Gamepad_FaceButton_Top);
		StepWorld(World, .1f);
		Expect(R->IsBuilding(), "pad: Y opens the build view");
		const int32 Xp = R->Xp;
		for (int32 i = 0; i < 2; ++i) { A->bFree = false; UI.Chosen = A; UI.SubPath = 0; UI.SubTier = i + 1; UI.Buy(); }
		Expect(A->Tier[0] == 2 && R->Xp < Xp, "pad: two purchases");
		Send(EKeys::Gamepad_Special_Left, IE_Pressed);
		Tap(EKeys::Gamepad_FaceButton_Left);
		Expect(A->Tier[0] == 1, "pad: View and X undo the last purchase");
		Tap(EKeys::Gamepad_FaceButton_Left);
		Expect(A->Tier[0] == 0 && R->Xp == Xp && !A->HasGoal(), "pad: with View still held, X undoes the one before and sets no goal");
		Tap(EKeys::Gamepad_FaceButton_Left);
		Expect(A->Tier[0] == 0 && !A->HasGoal() && !B->HasGoal(), "pad: with nothing left to undo, View and X change no goal");
		A->bFree = true;
		Tap(EKeys::Gamepad_FaceButton_Top);
		const ATowerActor* First = UI.Chosen.Get();
		Tap(EKeys::Gamepad_FaceButton_Top);
		Expect(R->IsBuilding() && First && UI.Chosen.IsValid() && UI.Chosen.Get() != First, "pad: with View still held, Y goes on to the next tower and doesn't leave the build view");
		A->bFree = false;
		R->SetBuilding(true); UI.Chosen = A; UI.Offer.Reset();
		const int32 Wallet = R->Xp, Tier = A->Tier[1];
		Tap(EKeys::Gamepad_RightShoulder);
		Expect(A->Tier[1] == Tier && R->Xp == Wallet, "pad: View and RB without a merge buy nothing");
		// Let go: the buttons mean the usual again.
		Send(EKeys::Gamepad_Special_Left, IE_Released);
		UI.Chosen = A;
		Tap(EKeys::Gamepad_RightShoulder);
		Expect(A->Tier[1] == Tier + 1, "pad: RB alone buys path B");
	}

	static void TestBuildUndo()
	{
		ARoundGame* R = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(R, Car, 3371, "build_undo");
		if (!R || !Car) return;
		AEndless* E = AEndless::Of(R);
		FBuildUndo U;
		using Action = FBuildUndo::EAction;
		R->Xp = 20000;
		R->SetBuilding(true);
		ATowerActor* A = R->Build(0, "WaterCannon");
		ATowerActor* B = R->Build(1, "Freezer");
		if (!A || !B || !E) { Expect(false, "undo: first towers"); return; }
		const int32 Start = R->Xp;
		A->Bar = 17.5f;
		A->SetGoal(0, 1); A->SetGoal(1, 2);
		auto Old = U.Before(*R, Action::Upgrade, *A);
		Expect(R->PayUpgrade(*A, 0), "undo: buy with fractional savings");
		U.Done(Old);
		const int32 Paid = R->Xp, Price = E->PaidFor(*A);
		Old = U.Before(*R, Action::Sell, *A);
		Expect(E->SellInBuild(*A, FTowerSale::Quote(*R, *A).Refund), "undo: sale");
		U.Done(Old);
		ATowerActor* Replacement = R->Build(0, "GiantFan");
		if (!Replacement) { Expect(false, "undo: reuse site"); return; }
		U.Placed(*R, *Replacement);
		ATowerActor* Back = nullptr;
		Expect(U.Restore(*R, Back) && !R->TowerAt(0) && !Back, "undo: only the replacement leaves");
		Expect(U.Restore(*R, Back) && R->Xp == Paid && Back && E->PaidFor(*Back) == Price && Back->Tier[0] == 1,
			"undo: original purchase ledger, tiers and post-upgrade wallet");
		Expect(U.Restore(*R, A) && A && A->Tier[0] == 0 && A->Goals[0] == 1 && A->Goals[1] == 2 && A->Bar == 17.5f &&
			E->PaidFor(*A) == 50 && R->Xp == Start, "undo: tier, both goals, savings, cost and wallet");
		if (!A) return;
		Expect(!U.Restore(*R, Back), "undo: no earlier step");
		A->HurtTower(1.e6f);
		Old = U.Before(*R, Action::Fix, *A);
		Expect(R->PayRepair(*A), "undo: repair"); U.Done(Old);
		Expect(U.Restore(*R, Back) && A->IsBroken() && R->Xp == Start, "undo: repair payment and condition");
		A->Repair();
		if (AFinds* Finds = AFinds::Of(R))
		{
			Finds->Gift.Reset(); Finds->Gift.Add(A); Finds->Gift.Add(B); A->bFree = B->bFree = true;
			Old = U.Before(*R, Action::Upgrade, *A);
			Expect(R->FreeUpgrade(*A, 0), "undo: crown"); U.Done(Old); Finds->WatchGift();
			Expect(U.Restore(*R, Back) && Finds->IsGift(*A) && Finds->IsGift(*B) && E->PaidFor(*A) == 50, "undo: one shared crown restored");
			Finds->DropGift();

			// Only A had the crown when it was awarded. Selling it queues a replacement.
			Finds->Gift.Add(A); A->bFree = true;
			Finds->WinDuck(); // an unrelated reward must keep its place
			const auto Due = Finds->Due;
			Old = U.Before(*R, Action::Sell, *A);
			Expect(E->SellInBuild(*A, FTowerSale::Quote(*R, *A).Refund), "undo: sell the last crown recipient");
			U.Done(Old);
			Expect(Finds->Due.Num() == Due.Num() + 1, "undo: a sale alone keeps the reward");
			if (!U.Restore(*R, A) || !A) { Expect(false, "undo: restore the only crown recipient"); return; }
			Expect(Finds->IsGift(*A) && Finds->Due == Due, "undo: return the crown without a second payout");
			Finds->DropGift();
		}
		for (ATowerActor* Part : { A, B }) while (Part->Tier[0] < 6 && R->PayUpgrade(*Part, 0)) {}
		FMerged::bAnyRound = true;
		const int32 PairXp = R->Xp;
		Old = U.Before(*R, Action::Merge, *A, B);
		Expect(MergedTowers::Buy(*R, *A), "undo: merge"); U.Done(Old);
		const int32 After = R->Xp;
		Old = U.Before(*R, Action::Sell, *B);
		Expect(E->SellInBuild(*B, FTowerSale::Quote(*R, *B).Refund), "undo: sell a pair"); U.Done(Old);
		Expect(U.Restore(*R, Back) && R->Xp == After && Back && MergedTowers::Whole(*R, *Back), "undo: pair restored");
		Expect(U.Restore(*R, Back) && R->Xp == PairXp && Back && !MergedTowers::Whole(*R, *Back) && R->AllTowers().Num() == 2,
			"undo: split into the two towers and restore fee once");
		// Merged from either half, a sold pair comes back on the square where it stood.
		for (const bool bFromB : { false, true })
		{
			A = R->TowerAt(0); B = R->TowerAt(1); // a sale and its undo make new ones
			if (!A || !B) { Expect(false, "undo: both halves"); return; }
			R->Xp = 100000;
			Expect(MergedTowers::Buy(*R, bFromB ? *B : *A), "undo: merge from either half");
			const ATowerActor* Whole = MergedTowers::Whole(*R, *A);
			if (!Whole) { Expect(false, "undo: a pair"); return; }
			const FTowerSite* Square = Whole->Site;
			const FVector Stood = Whole->GetActorLocation();
			Old = U.Before(*R, Action::Sell, *A);
			Expect(E->SellInBuild(*A, FTowerSale::Quote(*R, *A).Refund), "undo: sell the pair"); U.Done(Old);
			Expect(U.Restore(*R, Back) && Back, "undo: the pair is back");
			Whole = Back ? MergedTowers::Whole(*R, *Back) : nullptr;
			Expect(Whole && Whole->Site == Square && Whole->GetActorLocation().Equals(Stood, 1.), std::string("undo: the pair stands where it stood, merged from ") + (bFromB ? "the second half" : "the first half"));
			if (!Whole) return;
			MergedTowers::Split(*R, const_cast<ATowerActor&>(*Whole));
		}
		ATowerActor* Bank = R->Build(2, "Bank");
		if (!Bank || !Bank->Character()) { Expect(false, "undo: bank"); return; }
		Bank->Character()->PutBack(20.f);
		const float Vault = Bank->Character()->Savings();
		R->Xp = -5;
		Old = U.Before(*R, Action::Sell, *Bank);
		Expect(E->SellInBuild(*Bank, FTowerSale::Quote(*R, *Bank).Refund), "undo: bank sale"); U.Done(Old);
		Expect(U.Restore(*R, Back) && Back && Back->Character()->Savings() == Vault && R->Xp == -5, "undo: deposits and negative wallet");
		if (!Back || !Back->Character()) return;
		Bank = Back;
		R->Xp = 1000;
		Bank->HurtTower(1.e6f);
		const float Left = Bank->Character()->Savings();
		const int32 Stars = R->Stars().Num();
		Expect(Left > 0.f && Left < Vault && Stars > 0, "undo: the real knockout spills some deposits");
		for (int32 I = 0; I < 2; ++I)
		{
			Old = U.Before(*R, Action::Fix, *Bank);
			Expect(R->PayRepair(*Bank), "undo: repair the bank"); U.Done(Old);
			Expect(U.Restore(*R, Back) && Bank->IsBroken() && Bank->Character()->Savings() == Left && R->Xp == 1000 &&
				R->Stars().Num() == Stars, "undo: restoring a broken bank must not spill the deposits again");
		}
		R->SetBuilding(false);
	}

	static void TestTwoGoalsAndSale()
	{
		ARoundGame* R = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(R, Car, 114, "sell_and_plan");
		if (!R || !Car) return;
		AEndless* E = AEndless::Of(R);
		ATowerActor* A = R->Build(0, "WaterCannon");
		ATowerActor* B = R->Build(1, "Freezer");
		if (!E || !A || !B) { Expect(false, "sell: missing pair or purchase record"); return; }
		Expect(!R->bGoalsTakeXp, "wallet: new games start with tower savings only");
		R->ToggleGoal(*A, 0, 6); R->ToggleGoal(*A, 1, 2);
		const int32 Have = R->Xp;
		R->TowersBuy(1.f);
		Expect(R->Xp == Have && !A->Tier[0] && !A->Tier[1], "wallet: no savings means no purchase");
		A->Bar = 160;
		for (int I = 0; I < 4; ++I) R->TowersBuy(1.f);
		Expect(A->Tier[0] == 2 && A->Tier[1] == 2 && A->Goals[0] == 6 && !A->Goals[1] && A->Bar == 0 && R->Xp == Have,
			"dual goals: buy 30, 30, 50, 50, then keep the main goal");
		R->ToggleGoal(*B, 0, 6); R->ToggleGoal(*B, 1, 5);
		Expect(B->Goals[0] == 2 && B->Goals[1] == 5, "dual goals: a new main path keeps the side reachable");
		R->ToggleGoal(*B, 1, 5);
		Expect(B->Goals[0] == 2 && !B->Goals[1], "dual goals: remove just one");
		// Two tier-six goals remain valid throughout Endless.
		R->bEndless = true;
		B->SetGoal(0, 6); B->SetGoal(1, 6);
		Expect(B->Goals[0] == 6 && B->Goals[1] == 6, "dual goals: both paths reach six in Endless");
		B->DropGoal();
		R->bEndless = false;
		A->Bar = 37;
		Expect(R->PayUpgrade(*A, 0) && E->PaidFor(*A) == 113, "sell: only 63 of the 100 XP tier came from the wallet");
		A->bFree = true;
		Expect(R->FreeUpgrade(*A, 0) && E->PaidFor(*A) == 113, "sell: a free tier adds nothing");
		Expect(!E->SellInBuild(*A, 34), "sell: no sale outside build mode");
		R->SetBuilding(true);
		A->bTowed = true;
		Expect(!FTowerSale::Quote(*R, *A).First && !E->SellInBuild(*A, 34), "sell: put it down first");
		A->bTowed = false;
		A->HurtTower(1.e6f); A->Bar = 777;
		const FTowerSale Offer = FTowerSale::Quote(*R, *A);
		Expect(Offer.Refund == 34 && Offer.bGoal, "sell: broken towers quote the same partial refund and lose their goals");
		Expect(!E->SellInBuild(*A, 33) && R->TowerAt(0) == A, "sell: a stale offer cannot commit");
		FSurfer& S = R->Crowd()->Spawn("SurferKitchen", 0, 25.f, 0.f, 1.f, 1.f);
		S.Tower = A->Index; S.CheckedTower = B->Index; S.BurnBy = B->Index;
		R->News.DamageByTowerIndex.Add(B->Index, 321.f);
		R->Xp = -20;
		Expect(E->SellInBuild(*A, Offer.Refund) && R->Xp == 14 && !R->TowerAt(0), "sell: repay debt, discard savings and release the site");
		Expect(S.Tower == INDEX_NONE && S.CheckedTower == B->Index && S.BurnBy == B->Index && R->News.DamageByTowerIndex.FindRef(B->Index) == 321.f,
			"sell: attacks, burns and damage follow reindexed towers");
		R->Xp = 20000;
		A = R->Build(0, "WaterCannon");
		if (!A) { Expect(false, "sell: immediate rebuild"); return; }
		if (AFinds* Finds = AFinds::Of(R))
		{
			Finds->Gift.Reset(); Finds->Gift.Add(A); Finds->Gift.Add(B);
			A->bFree = B->bFree = true;
			Expect(E->SellInBuild(*A, 15) && Finds->IsGift(*B), "sell: shared crown remains with another recipient");
			Expect(R->FreeUpgrade(*B, 0), "sell: consume the crown once");
			Finds->WatchGift();
			A = R->Build(0, "WaterCannon");
			if (!A) { Expect(false, "sell: rebuild after crown"); return; }
		}
		FMerged::bAnyRound = true;
		for (ATowerActor* X : { A, B })
			while (X->Tier[0] < 3 && R->PayUpgrade(*X, 0)) {}
		Expect(!MergedTowers::GrowingPair(*R, *A, *B), "merge guides: tier 3 is too early");
		R->PayUpgrade(*A, 0); R->PayUpgrade(*B, 0);
		ATowerActor* Neighbour = nullptr;
		FMergeInfo Result;
		Expect(MergedTowers::GrowingPair(*R, *A, *B) && !MergedTowers::Offered(*R, *A, Neighbour, Result),
			"merge guides: the gold line comes before the offer");
		A->bTowed = true;
		Expect(!MergedTowers::GrowingPair(*R, *A, *B), "merge guides: a tower on the hook cannot connect");
		A->bTowed = false;
		for (ATowerActor* X : { A, B })
			while (X->Tier[0] < 6 && R->PayUpgrade(*X, 0)) {}
		const int32 Before = E->PaidFor(*A) + E->PaidFor(*B);
		const int32 Fee = MergedTowers::Price(*R);
		Expect(MergedTowers::Buy(*R, *A), "sell: buy the linked merge");
		const FTowerSale Pair = FTowerSale::Quote(*R, *B);
		Expect(Pair.Whole && Pair.Paid == Before + Fee && Pair.Refund == FMath::RoundToInt((Before + Fee) * .3f),
			"sell: include both halves and the fee exactly once");
		const int32 Wallet = R->Xp;
		Expect(E->SellInBuild(*B, Pair.Refund) && R->Xp == Wallet + Pair.Refund && !R->TowerAt(0) && !R->TowerAt(1) && R->AllTowers().IsEmpty(),
			"sell: remove the whole pair, freeing both slots");
		R->SetBuilding(false);
	}

	static void TestTowTruckHookAndMove()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 111, "tow_truck");
		if (!Round || !Car) return;

		Round->StartWave();
		StepWorld(World, 0.1f);
		Car->DriveThis("TowTruck");
		Round->ResetTrick();
		FTow::Forget();

		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
		{
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "WaterCannon"))
			{
				if (SiteA == INDEX_NONE) SiteA = s;
				else if (SiteB == INDEX_NONE) { SiteB = s; break; }
			}
		}
		Expect(SiteA != INDEX_NONE && SiteB != INDEX_NONE, "TowTower: need two valid Coast sites");
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) return;

		ATowerActor* T = Round->Build(SiteA, "WaterCannon");
		Expect(T != nullptr, "TowTower: Build(WaterCannon) failed");
		if (!T) return;
		while (T->Tier[0] < 3 && T->CanUpgrade(0)) T->Upgrade(0);
		while (T->Tier[1] < 2 && T->CanUpgrade(1)) T->Upgrade(1);
		Expect(T->Tier[0] == 3 && T->Tier[1] == 2, "TowTower: initial upgrades did not reach 3/2");
		Round->Xp = 0; T->Bar = 77.f; T->SetGoal(0, 6);

		// Hook replaces the tower with a fresh towed copy at the same index: Load() returns it,
		// old square stays reserved, upgrades are preserved, and double-hooking is rejected.
		Expect(FTow::CanHook(*Round, *T), "TowTower: CanHook returned false on valid WaterCannon");
		Expect(FTow::Hook(*Round, *T), "TowTower: Hook() failed");
		ATowerActor* Hooked = FTow::Load();
		Expect(Hooked != nullptr, "TowTower: Load() is null after Hook()");
		if (Hooked)
		{
			Expect(Round->TowerAt(SiteA) == Hooked, "TowTower: old square must stay reserved by hooked tower");
			Expect(Hooked->bTowed, "TowTower: bTowed not set on hooked tower");
			Expect(Hooked->Tier[0] == 3 && Hooked->Tier[1] == 2, "TowTower: hooked tower lost 3/2 upgrades");
			Expect(!FTow::CanHook(*Round, *Hooked), "TowTower: CanHook must reject an already-towed tower");
		}

		// PutBack returns the tower cleanly to its original square and clears bTowed.
		FTow::PutBack(*Round);
		Expect(FTow::Load() == nullptr, "TowTower: Load() still non-null after PutBack");
		ATowerActor* Restored = Round->TowerAt(SiteA);
		Expect(Restored != nullptr && !Restored->bTowed && FTow::CanHook(*Round, *Restored), "TowTower: tower not restored cleanly after PutBack");
		if (!Restored) return;

		// Hook again and SetDown on SiteB: old square becomes free and SiteB holds WaterCannon 3/2.
		Expect(FTow::Hook(*Round, *Restored), "TowTower: second Hook() failed");
		Expect(FTow::SetDown(*Round, SiteB), "TowTower: SetDown(SiteB) failed");
		Expect(FTow::Load() == nullptr, "TowTower: Load() still non-null after SetDown");
		Expect(Round->TowerAt(SiteA) == nullptr, "TowTower: old square SiteA still occupied after SetDown");
		ATowerActor* Moved = Round->TowerAt(SiteB);
		Expect(Moved != nullptr, "TowTower: SiteB empty after SetDown");
		if (Moved) Expect(Moved->Tier[0] == 3 && Moved->Tier[1] == 2, "TowTower: moved tower lost 3/2 upgrades");
		if (Moved) Expect(Moved->Bar == 77.f && Moved->Goals[0] == 6, "TowTower: moved tower lost its savings or its goal");
	}

	// ================================================================ 18. Finds: Wheel blessings/curses, 4-wheel Cart unlock, Gnorman

	static void TestFindsWheelCartGnorman()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 121, "finds");
		if (!Round || !Car) return;
		AFinds* Finds = AFinds::Of(Round);
		Expect(Finds != nullptr, "Finds: AFinds::Of(Round) is null");
		if (!Finds) return;

		// 1. Wheel blessing (field 2 = Magnet, PickupRadius +10) actually boosts Loadout.Power.PickupRadius!
		const float PickupBefore = Round->Arms()->Load.Power.PickupRadius;
		Finds->Take(2);
		Round->Arms()->Load.Recount();
		Expect(AFinds::Blessings.FindRef("PickupRadius") > 0.f, "Finds: Take(2 Magnet) did not add PickupRadius blessing");
		Expect(Round->Arms()->Load.Power.PickupRadius > PickupBefore + 5.f, "Finds: Magnet blessing did not raise Loadout.Power.PickupRadius");

		// 2. Wheel curse (field 9 = MirroredSteering) actually flips Steer sign in AFinds::Steer()!
		Finds->Take(9);
		StepWorld(World, 0.05f);
		FBuggyInput SteerCheck;
		SteerCheck.Steer = 0.75f;
		AFinds::Steer(Car, SteerCheck);
		Expect(SteerCheck.Steer < -0.5f, "Finds: MirroredSteering curse did not invert Steer in AFinds::Steer() (got " + std::to_string(SteerCheck.Steer) + ")");
		// It's by far the hardest one, so it's the shortest. The others last as long as the table says, and every one says how long it stays.
		const int32 Mirror = FMath::RoundToInt(FGameData::Get().Table("finds").Find("WheelMirrorWaves")->Num("Value")), Usual = FMath::RoundToInt(FGameData::Get().Table("finds").Find("WheelCurseWaves")->Num("Value"));
		Expect(Mirror < Usual, "Finds: mirrored steering isn't shorter than the other curses");
		Expect(Finds->CurseLeft() == Mirror && Finds->CurseName() == "Mirrored steering" && !Finds->CurseStays().IsEmpty(), "Finds: mirrored steering stays for " + std::to_string(Finds->CurseLeft()) + " waves");
		Finds->Take(1);
		Expect(Finds->CurseLeft() == Usual, "Finds: square wheels stay for " + std::to_string(Finds->CurseLeft()) + " waves");
		// A round that was saved with a curse, also one from before with a longer one, goes on with it and loses it in time.
		FFindsKept Kept = Finds->Kept();
		Kept.CurseEnds += 2;
		Finds->EndWheel();
		Expect(!Finds->CurseLeft() && Finds->CurseName().IsEmpty(), "Finds: the curse is still there after the wheel's end");
		Finds->PutBack(Kept);
		Expect(Finds->CurseLeft() == Usual + 2 && Finds->CurseName() == "Square wheels", "Finds: a saved curse comes back with " + std::to_string(Finds->CurseLeft()) + " waves");
		Finds->EndWheel();

		// 3. Lost wheels 1..4 unlock ShoppingCart only when all 4 are found.
		UProfile* Prof = UProfile::Get(Round);
		Expect(Prof != nullptr, "Finds: UProfile missing");
		if (Prof)
		{
			Expect(!Prof->Owns("Car", "ShoppingCart"), "Finds: ShoppingCart should start locked");
			for (int32 w = 1; w <= 3; ++w)
			{
				const int32 Total = AFinds::FoundWheel(Round, w, true);
				Expect(Total == w, "Finds: FoundWheel(" + std::to_string(w) + ") returned " + std::to_string(Total));
			}
			Expect(!Prof->Owns("Car", "ShoppingCart"), "Finds: ShoppingCart unlocked prematurely at 3 wheels");
			Expect(AFinds::FoundWheel(Round, 4, true) == 4, "Finds: 4th wheel did not bring total to 4");
			Expect(Prof->Owns("Car", "ShoppingCart"), "Finds: 4th wheel did not unlock ShoppingCart");
		}

		// 4. Gnorman secret tower unlock adds Gnorman to AFinds::AddKinds().
		Finds->SetGnorman(false);
		TArray<FName> KindsBefore;
		AFinds::AddKinds(Round, KindsBefore);
		Expect(!KindsBefore.Contains("Gnorman"), "Finds: Gnorman listed before unlocking");
		Finds->SetGnorman(true);
		TArray<FName> KindsAfter;
		AFinds::AddKinds(Round, KindsAfter);
		Expect(KindsAfter.Contains("Gnorman"), "Finds: SetGnorman(true) did not add Gnorman to AddKinds");
		Finds->SetGnorman(false);
	}

	// ================================================================ 19. Chests right after the round's clock started again (LootField.cpp)

	static void TestChestCarriers()
	{
		ARoundGame* R = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(R, Car, 1321, "carriers");
		if (!R || !Car) return;
		R->Restart();
		ALootField& Loot = *R->Loot();
		const UProfile* Me = UProfile::Get(R);
		Expect(Me && R->WaveCount() == 30, "full Coast and a profile");
		if (!Me || R->WaveCount() != 30) return;
		Expect(R->Arms()->Load.WeaponLevel("SquirtGun") == 1 && R->Arms()->Load.Weapons.Num() == 1, "the buggy starts with just the jet");
		Expect(R->Arms()->Load.Possible().ContainsByPredicate([](const FOffer& O) { return O.Name == "PersonalWave"; }), "the wave is still available");
		Expect(FMath::IsNearlyEqual(Car->GetBoostGain(), 2.f), "double the refill from drifting and landing");
		AArsenal::BoostGainOverride = 1.f;
		R->Arms()->RefreshBoost();
		Expect(FMath::IsNearlyEqual(Car->GetBoostGain(), 1.f), "the refill switch works mid-round");
		AArsenal::BoostGainOverride = -1.f;
		R->Arms()->RefreshBoost();
		{
			// Without a trick: a jump that goes somewhere fills the boost, a hop on the spot doesn't, and no jump fills it all.
			Expect(FBuggySim::ForJump(3.f, .02f, .5f) == 0.f && FMath::IsNearlyEqual(FBuggySim::ForJump(18.f, .02f, .5f), .1f, .001f) && FBuggySim::ForJump(200.f, .02f, 1.15f) == FBuggySim::JumpMost, "boost for clean jumps goes by their distance");
			// Two seconds at the same speed: with the refill the bar rises, without it, as in races, it stays.
			const auto Earned = [&](float Speed, float Seconds)
			{
				AArsenal::DriveRefillOverride = Seconds;
				R->Arms()->RefreshBoost();
				const FVector At = Car->GetActorLocation(), Ahead = Car->GetActorForwardVector();
				Car->PlaceAt(At, Ahead, Speed); Car->AddBoost(-1.f);
				for (int32 i = 0; i < 120; ++i) { FBuggyInput In; In.Throttle = Speed > 0.f ? 1.f : 0.f; Car->bAutoDrive = true; Car->AutoInput = In; R->GetWorld()->Step(1.f / 60.f); }
				const float Got = Car->GetState().Boost;
				Car->bAutoDrive = false; Car->PlaceAt(At, Ahead, 0.f); Car->AddBoost(-1.f); Car->AddBoost(.5f);
				return Got;
			};
			const float Fast = Earned(13.f, 10.f), Still = Earned(0.f, 10.f), Off = Earned(13.f, 0.f);
			Expect(Fast > .08f && Fast < .35f && Still < .001f, "driving fast fills the boost, standing doesn't: " + std::to_string(Fast) + " and " + std::to_string(Still));
			Expect(Off < Fast * .5f, "without the refill there's hardly any: " + std::to_string(Off));
			AArsenal::DriveRefillOverride = -1.f;
			R->Arms()->RefreshBoost();
		}
		Expect(FMath::IsNearlyEqual(FGameData::Get().Car("Buggy", {}).Stats.FindRef("BoostSeconds"), 3.f), "larger tank on the stock buggy");
		{
			// The F1 line for comparing brings the old boost back for new cars, and leaves the levels from 5 and 6 on alone.
			const TMap<FName, int32> Half = { { "Engine", 6 } };
			const auto Boost = [](const TMap<FName, int32>& Levels, const char* Stat) { return FGameData::Get().Car("Buggy", Levels).Stats.FindRef(Stat); };
			const float Fast = Boost(Half, "BoostSpeed"), Long = Boost(Half, "BoostSeconds");
			Expect(FMath::IsNearlyEqual(Boost({}, "BoostSpeed"), 20.5f) && FMath::IsNearlyEqual(Boost({}, "BoostAcceleration"), 14.f), "a new buggy's boost can be felt");
			Expect(Fast > Boost({}, "BoostSpeed") && Long > Boost({}, "BoostSeconds"), "upgraded car boosts harder and longer");
		}

		int32 Stops = 0, Hunts = 0, Bosses = 0;
		for (int32 Wave = 1; Wave <= R->WaveCount(); ++Wave)
		{
			R->SkipTo(Wave);
			R->StartWave();
			Stops += Loot.Plan.Num();
			const bool Boss = R->Queue.ContainsByPredicate([](const auto& G) { return FGameData::Get().Enemy(G.Enemy).bBoss; });
			int32 Marked = 0;
			for (const auto& G : R->Queue) if (G.bChest)
			{
				++Marked;
				const FEnemyInfo& E = FGameData::Get().Enemy(G.Enemy);
				if (Boss) { ++Bosses; Expect(E.bBoss, "the boss carries his prize"); }
				else
				{
					const float Scale = R->Waves[Wave - 1].HealthMultiplier * R->DifficultyInfo().EnemyHealth * R->TougherSurfers;
					const auto Health = [&](FName Name) { return FGameData::Get().Enemy(Name).Health * R->Crowd()->Newer.Health(Name, Scale); };
					const int32 Parts = ALootField::Prizes(Wave) - Loot.Plan.Num(), Is = int32(&G - R->Queue.GetData()), Part = ((Is + 1) * Parts - 1) / R->Queue.Num();
					for (int32 i = R->Queue.Num() * Part / Parts; i < R->Queue.Num() * (Part + 1) / Parts; ++i) Expect(Health(G.Enemy) >= Health(R->Queue[i].Enemy), "a tougher surfer was passed over");
				}
			}
			const int32 Want = Boss ? 1 : FMath::Max(ALootField::Prizes(Wave) - Loot.Plan.Num(), 0);
			Expect(Marked == Want, "wave " + std::to_string(Wave) + " has " + std::to_string(Marked) + " marks instead of " + std::to_string(Want));
			if (Wave >= 4 && Wave <= 18 && !Boss) Expect(Marked + Loot.Plan.Num() == 2, "two prizes in wave " + std::to_string(Wave));
			Hunts += Marked;
		}
		Expect(Stops == 8 && Hunts >= 34 && Bosses == 2, "eight map chests, a second hunt in the middle of the round, both bosses marked");

		ALootField::bCarriers = false;
		R->SkipTo(1);
		R->StartWave();
		Expect(Loot.Plan.Num() == 1 && !R->Queue.ContainsByPredicate([](const auto& G) { return G.bChest; }), "the original plan can be restored");
		ALootField::bCarriers = true;
		R->SkipTo(1);
		R->StartWave();
		FString Why;
		const auto Waiting = FRoundSave::Snap(*R, *Me);
		Expect(FMoments::Start(*R, Waiting, Why), "continue before the carrier lands");
		Expect(R->Queue.ContainsByPredicate([](const auto& G) { return G.bChest; }), "a queued carrier survives a snapshot");
		for (auto& G : R->Queue) G.At = 0;
		R->Fight(1.f / 30.f);
		int32 Live = 0;
		for (const FSurfer& S : R->Crowd()->Surfers) Live += S.bChestCarrier && !S.bDead;
		Expect(Live == 1, "only one in the landing group carries a chest");
		const auto Landed = FRoundSave::Snap(*R, *Me);
		Expect(FMoments::Start(*R, Landed, Why), "continue after the carrier lands");
		FSurfer* Target = R->Crowd()->Surfers.FindByPredicate([](const FSurfer& S) { return S.bChestCarrier && !S.bDead; });
		Expect(Target != nullptr, "a live carrier survives a snapshot");
		if (!Target) return;
		const FVector At = Target->Pos;
		ATowerActor* Cannon = R->FreeTower("WaterCannon", 0, 0);
		Expect(Cannon != nullptr, "a cannon for the last hit");
		if (!Cannon) return;
		R->Crowd()->Hurt(*Target, Target->MaxHealth * 100.f, { Cannon->Index, NAME_None });
		Expect(Loot.Chests().Num() == 1 && Loot.EnemyDrops == 1 && FVector::Dist2D(Loot.Chests()[0].At, At) < 1. && Loot.SecondsLeft(Loot.Chests()[0]) >= 105.f, "a tower hit leaves a single long-lived chest where he fell");
		R->DropSurfers(1, "SurferLeader", true);
		FSurfer& Leader = R->Crowd()->Surfers.Last();
		R->Crowd()->Hurt(Leader, Leader.MaxHealth * 100.f, { INDEX_NONE, "SquirtGun" });
		Expect(Loot.EnemyDrops == 2, "the marked leader pays the car once, not twice");

		const auto Fallen = FRoundSave::Snap(*R, *Me);
		Expect(FMoments::Start(*R, Fallen, Why) && Loot.Chests().Num() == 2 && Loot.SecondsLeft(Loot.Chests()[0]) >= 105.f, "the dropped prize and time left survive a snapshot");

		R->CarInfo.StartingWeapon = "PersonalWave";
		R->Arms()->Start("PersonalWave");
		R->SetWeaponLevel(4);
		const auto Old = FRoundSave::Snap(*R, *Me);
		R->Restart();
		Expect(FMoments::Start(*R, Old, Why) && R->CarStats().StartingWeapon == "PersonalWave" && R->WeaponLevel() == 4 && !R->Arms()->Load.WeaponLevel("SquirtGun"), "an old round keeps its level four wave");
	}

	static void TestChestsAfterClockRestart()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 131, "chest_clock");
		if (!Round || !Car) return;
		ALootField* Loot = Round->Loot();
		ACrowd* Crowd = Round->Crowd();
		Expect(Loot && Crowd && Loot->Places.Num() > 0, "Chests: no chest field, no crowd or no chest places on Coast");
		if (!Loot || !Crowd || Loot->Places.IsEmpty()) return;

		// A round that has run for longer than any chest stays, with nothing lying around. The place is the one farthest from the car, so nothing gets opened.
		int32 Far = 0;
		for (int32 i = 1; i < Loot->Places.Num(); ++i)
			if (FVector::Dist2D(Loot->Places[i].GetLocation(), Car->GetActorLocation()) > FVector::Dist2D(Loot->Places[Far].GetLocation(), Car->GetActorLocation())) Far = i;
		Loot->Plan.Reset(); Loot->Boxes.Reset();
		Loot->Seen = Loot->Missed = 0;
		Crowd->Now = 85.0;
		Loot->Advance(0.05f);

		// The clock starts again, and a chest and a wave's plan come before the chests' next frame.
		Crowd->Clear();
		Expect(Crowd->Clock() < 1.0, "Chests: ACrowd::Clear() no longer starts the clock again, so this test checks nothing");
		Loot->Drop(Loot->Places[Far].GetLocation(), true);
		Loot->PlanWave(3);
		const int32 Planned = Loot->Plan.Num();
		Expect(Planned > 0, "Chests: PlanWave(3) planned nothing, so this test checks nothing");
		Loot->Advance(1.f / 60.f);
		Loot->Advance(1.f / 60.f);

		Expect(Loot->Boxes.Num() == 1, "Chests: after the clock started again there are " + std::to_string(Loot->Boxes.Num()) + " chests instead of the one that was dropped. The wave's chests all fell at once");
		Expect(Loot->Plan.Num() == Planned, "Chests: " + std::to_string(Planned - Loot->Plan.Num()) + " of the wave's " + std::to_string(Planned) + " planned chests fell in the first two frames");
		Expect(Loot->Missed == 0, "Chests: the chest dropped right after the clock started again counts as missed");
		if (Loot->Boxes.Num())
		{
			const FChest& C = Loot->Boxes[0];
			Expect(!C.bLeaving && C.Until > Crowd->Clock() + 1.0, "Chests: the chest dropped right after the clock started again leaves at once (born at " + std::to_string(C.Born) + " s, until " + std::to_string(C.Until) + " s)");
		}
	}

	// ================================================================ The harder end grows over some waves and is all there from its wave on (RoundGame.cpp)

	static void TestHarderEndGrows()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 133, "harder_end");
		if (!Round || !Car) return;
		const int32 OverWas = ARoundGame::LateOver;
		const auto Healths = [&](float Times, int32 Over)
		{
			ARoundGame::LateHealthTry = Times; ARoundGame::LateFromTry = 22; ARoundGame::LateOver = Over;
			Round->NumbersChanged();
			std::vector<float> Out;
			for (const FWaveInfo& W : Round->AllWaves()) Out.push_back(W.HealthMultiplier);
			return Out;
		};
		const std::vector<float> Plain = Healths(1.f, 4), Grown = Healths(4.f, 4), AtOnce = Healths(4.f, 1);
		ARoundGame::LateHealthTry = 0.f; ARoundGame::LateFromTry = 0; ARoundGame::LateOver = OverWas;
		Round->NumbersChanged();
		Expect(Plain.size() >= 23 && Grown.size() == Plain.size() && AtOnce.size() == Plain.size(), "Harder end: " + std::to_string(Plain.size()) + " waves on Coast, so this test checks nothing");
		if (Plain.size() < 23 || Grown.size() != Plain.size() || AtOnce.size() != Plain.size()) return;
		const auto Share = [&](const std::vector<float>& Of, size_t Wave) { return Of[Wave - 1] / FMath::Max(Plain[Wave - 1], 0.0001f); };
		Expect(FMath::Abs(Share(Grown, 18) - 1.f) < 0.01f, "Harder end: wave 18 already has " + std::to_string(Share(Grown, 18)) + " times the health");
		Expect(Share(Grown, 19) > 1.2f && Share(Grown, 20) > Share(Grown, 19) + 0.2f && Share(Grown, 21) > Share(Grown, 20) + 0.2f && Share(Grown, 21) < 3.8f, "Harder end: waves 19 to 21 don't lead up to it: " + std::to_string(Share(Grown, 19)) + ", " + std::to_string(Share(Grown, 20)) + ", " + std::to_string(Share(Grown, 21)));
		Expect(FMath::Abs(Share(Grown, 22) - 4.f) < 0.01f && FMath::Abs(Share(Grown, Plain.size()) - 4.f) < 0.01f, "Harder end: it isn't all there from wave 22 to the last one");
		Expect(FMath::Abs(Share(AtOnce, 21) - 1.f) < 0.01f && FMath::Abs(Share(AtOnce, 22) - 4.f) < 0.01f, "Harder end: over one wave it doesn't come all at once");
	}

	// ================================================================ F1's crowd size changes how many plain surfers come, not how strong they are together (RoundGame.cpp)

	static void TestCrowdSizeKeepsStrength()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 135, "crowd_size");
		if (!Round || !Car) return;
		const float Was = ARoundGame::CrowdSize;
		struct FSum { int32 Crowd = 0, Others = 0; float Health = 0, Hits = 0, Xp = 0, OneOther = 0; };
		const auto Wave = [&](float Size)
		{
			ARoundGame::CrowdSize = Size;
			Round->Crowd()->Clear(); Round->SkipQueue();
			Round->SkipTo(12); Round->StartWave();
			FSum Out;
			for (const auto& G : Round->Queue) (FGameData::Get().Enemy(G.Enemy).bCrowd ? Out.Crowd : Out.Others) += G.Count;
			// The first of each kind that lands says what one of them is worth.
			std::map<std::string, std::array<float, 3>> One;
			for (int32 i = 0; i < 400 && One.size() < 2; ++i)
			{
				StepWorld(World, 0.1f);
				for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead && S.Info)
				{
					if (S.Info->Name == "Surfer" || S.Info->Name == "SurferNoodles") One[TCHAR_TO_UTF8(*S.Info->Name.ToString())] = { S.MaxHealth, S.Hits, Round->XpShare(S) };
					else if (!S.Info->bCrowd) Out.OneOther = S.MaxHealth;
				}
			}
			Expect(One.size() == 2, "Crowd size: no plain surfers landed in wave 12, so this test checks nothing");
			for (const auto& X : One) { Out.Health += X.second[0]; Out.Hits += X.second[1]; Out.Xp += X.second[2]; }
			return Out;
		};
		const FSum Usual = Wave(1.f), Twice = Wave(2.f), Half = Wave(.5f);
		ARoundGame::CrowdSize = Was;
		Round->Crowd()->Clear(); Round->SkipQueue();
		for (const auto& X : { std::pair<const FSum*, float>(&Twice, 2.f), { &Half, .5f } })
		{
			const FSum& S = *X.first;
			const std::string At = "Crowd size " + std::to_string(X.second) + ": ";
			Expect(Usual.Crowd > 100 && FMath::Abs(S.Crowd - Usual.Crowd * X.second) <= 4.f, At + std::to_string(S.Crowd) + " plain surfers instead of " + std::to_string(Usual.Crowd * X.second));
			Expect(S.Others == Usual.Others, At + std::to_string(S.Others) + " special ones instead of " + std::to_string(Usual.Others));
			for (const auto& Y : { std::pair<float, float>(S.Health, Usual.Health), { S.Hits, Usual.Hits }, { S.Xp, Usual.Xp } })
				Expect(FMath::Abs(Y.first * X.second - Y.second) < 0.01f * Y.second, At + "one of them has " + std::to_string(Y.first) + " where the usual one has " + std::to_string(Y.second));
		}
	}

	// ================================================================ A crowd can't empty the car at once, and a group only lands where there is room (RoundGame.cpp)

	static void TestCarLasts()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 139, "car_lasts");
		if (!Round || !Car) return;
		Round->SkipTo(12); Round->StartWave();
		Round->Queue.Reset(); Round->Crowd()->Clear();
		const float Lasts = Round->CarLasts(), Full = Round->CarMax();
		Expect(Lasts >= 6.f && Lasts <= 12.f, "Car lasts: Medium's limit is " + std::to_string(Lasts) + " s");
		// A hundred hits in every tenth of a second, as from a crowd without end.
		const double Began = Round->Crowd()->Clock();
		float Lowest = Full;
		while (!Round->IsOver() && Round->Crowd()->Clock() - Began < Lasts * .5f)
		{
			for (int32 i = 0; i < 100 && !Round->IsOver(); ++i) Round->HurtCar(5.f, i % 2 ? TEXT("SurferKitchen") : TEXT("CrowdCarrier rammed"));
			StepWorld(World, 0.1f);
			Lowest = Round->CarHealth();
		}
		Expect(!Round->IsOver() && Lowest > Full * .2f && Lowest < Full * .65f, "Car lasts: after half the time " + std::to_string(Lowest) + " of " + std::to_string(Full) + " is left");
		const float Was = Round->CarHealth();
		Round->HurtCar(Was * .5f, TEXT("SurfVan"));
		Expect(FMath::Abs(Round->CarHealth() - Was * .5f) < .01f, "Car lasts: a boss isn't held back");
		const float Then = Round->CarHealth();
		Round->HurtCar(Full * 3.f, TEXT("Flight 9"));
		Expect(!Round->IsOver() && Then - Round->CarHealth() <= Full / Lasts + .01f, "Car lasts: the plane took " + std::to_string(Then - Round->CarHealth()) + " at once");
	}

	static void TestBossOnTime()
	{
		ARoundGame* R = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* W = OpenCleanCoast(R, Car, 145, "boss-on-time");
		if (!R || !Car) return;
		R->SkipTo(30);
		R->StartWave();
		R->SkipQueue();
		ACrowd& C = *R->Crowd();
		C.Clear();
		const int32 Full = C.MostAtOnce();
		for (int i = 0; i < Full; ++i) C.Spawn("SurferKitchen", i % 4, 10.f + i % 150, 0.f, 10.f, 0.f);
		for (int i = 0; i < 64; ++i) R->Queue.Add({ 0., "Surfer", 1, 0 });
		R->Queue.Add({ .2, "BoardGiant", 1, 0 });
		R->Queue.Last().bChest = true;
		R->Queue.Add({ 2., "KiteCaptain", 1, 1 });
		StepWorld(W, .1f);
		Expect(!C.Boss(), "the boss arrived early");
		FBossMoves::bOnTime = false;
		StepWorld(W, .2f);
		Expect(!C.Boss() && R->Queue.Num() == 66, "the old queue should still delay him");
		FBossMoves::bOnTime = true;
		StepWorld(W, .1f);
		Expect(C.Boss() && C.Boss()->Info->Name == "BoardGiant" && C.Boss()->bChestCarrier, "the due boss or his badge went missing");
		Expect(R->Queue.Num() == 65 && R->Queue.Last().Enemy == "KiteCaptain", "other surfers skipped the queue");
	}

	static void TestLandingRoom()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 140, "landing_room");
		if (!Round || !Car) return;
		Round->SkipTo(26); Round->StartWave();
		// Nobody shoots here, so the island fills up as far as the landings let it.
		const int32 Room = FMath::RoundToInt(FGameData::Get().Rule("LandingRoom"));
		int32 Top = 0, Most = 0;
		for (int32 i = 0; i < 500; ++i)
		{
			StepWorld(World, 0.1f);
			if (Round->IsOver()) break;
			TArray<int32> Full; Round->Crowd()->FullestAtLandings(Full);
			for (const int32 N : Full) Top = FMath::Max(Top, N);
			Most = FMath::Max(Most, Round->Crowd()->Alive());
		}
		Expect(Most > 300, "Landing room: only " + std::to_string(Most) + " came ashore");
		// A flood down every whole road, as from a finished water cannon, doesn't sweep them all into one heap at the sea.
		for (FSurfer& S : Round->Crowd()->Surfers) if (ACrowd::IsFoe(S)) { S.PushRest = 0.; Round->Crowd()->Push(S, 25.f, FVector2f::ZeroVector, INDEX_NONE); }
		for (int32 i = 0; i < 30; ++i) StepWorld(World, 0.1f);
		const auto Heap = [&]
		{
			std::map<std::pair<int32, int32>, int32> Heaps;
			int32 Is = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers) if (ACrowd::IsFoe(S) && !S.Info->bFlies && S.Mood != ESurferMood::Ride) Is = FMath::Max(Is, ++Heaps[{ FMath::FloorToInt(S.Pos.X / 1000.f), FMath::FloorToInt(S.Pos.Y / 1000.f) }]);
			return Is;
		};
		const int32 Swept = Heap();
		Expect(Swept <= Room * 2, "Landing room: a flood swept " + std::to_string(Swept) + " into 10 m, with room for " + std::to_string(Room));
		// Nor does a finished giant fan, which blows a whole road back at once.
		std::map<int32, int32> OnRoad;
		for (const FSurfer& S : Round->Crowd()->Surfers) OnRoad[S.Road] += ACrowd::IsFoe(S);
		for (FSurfer& S : Round->Crowd()->Surfers) if (ACrowd::IsFoe(S)) Round->Crowd()->BlowToSea(S, Round->Crowd()->PlaceAtSea(S, OnRoad[S.Road]));
		for (int32 i = 0; i < 20; ++i) StepWorld(World, 0.1f);
		const int32 Blown = Heap();
		Expect(Blown <= Room * 2, "Landing room: the wind blew " + std::to_string(Blown) + " into 10 m, with room for " + std::to_string(Room));
		Expect(Top <= Room * 2, "Landing room: " + std::to_string(Top) + " stood in 10 m of a road, with room for " + std::to_string(Room));
	}

	// ================================================================ A finished giant fan blows 300 back at once and doesn't make one heap of them (StormTowers.cpp)

	static void TestHurricaneLeavesNoHeap()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 141, "hurricane_heap");
		if (!Round || !Car) return;
		Round->SkipTo(26); Round->StartWave();
		Round->SkipQueue(); Round->Crowd()->Clear();
		int32 A = INDEX_NONE, B = INDEX_NONE;
		FindLinkedSites(*Round, "GiantFan", "Freezer", A, B);
		ATowerActor* Fan = A != INDEX_NONE ? Round->Build(A, "GiantFan") : nullptr;
		Expect(Fan != nullptr, "Hurricane: no fan");
		if (!Fan) return;
		while (Fan->Tier[0] < 6 && Fan->CanUpgrade(0)) Fan->Upgrade(0);
		Expect(Fan->Stat("HurricaneEvery") > 0.f, "Hurricane: the fan has none");
		// 300 along one road, tough enough to live through it.
		int32 Road = 0; float Closest = 1e9f;
		for (int32 r = 0; r < Fan->Site->Near.Num(); ++r) if (Fan->Site->Near[r].X < Closest) { Closest = Fan->Site->Near[r].X; Road = r; }
		const float Long = Round->Map().Roads[Road].Length();
		for (int32 i = 0; i < 300; ++i) Round->Crowd()->Spawn("SurferKitchen", Road, 15.f + (Long * .75f - 15.f) * i / 300.f, (i % 9 - 4) * 90.f, 100000.f, 0.f);
		int32 Heap = 0, Thrown = 0, Longest = 0;
		for (int32 t = 0; t < 400; ++t)
		{
			StepWorld(World, 0.05f);
			int32 Up = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers) Up += !S.bDead && S.HeldBy == Fan->Index && S.Mood == ESurferMood::Fly;
			Longest = FMath::Max(Longest, Up);
			if (Up > 150) Thrown = t;
			if (!Thrown || t > Thrown + 60) continue;
			std::map<std::pair<int32, int32>, int32> Heaps;
			for (const FSurfer& S : Round->Crowd()->Surfers) if (ACrowd::IsFoe(S)) Heap = FMath::Max(Heap, ++Heaps[{ FMath::FloorToInt(S.Pos.X / 1000.f), FMath::FloorToInt(S.Pos.Y / 1000.f) }]);
		}
		Expect(Longest > 150, "Hurricane: only " + std::to_string(Longest) + " were blown back at once");
		Expect(Heap <= 85, "Hurricane: " + std::to_string(Heap) + " in 10 m afterwards");
		// Who survives a Tsunami lies in one heap at the sea, and scatters within a few seconds.
		Round->Crowd()->Clear();
		for (int32 i = 0; i < 300; ++i) Round->Crowd()->Spawn("SurferKitchen", Road, 14.f * i / 300.f, (i % 9 - 4) * 90.f, 100000.f, 0.f);
		const auto Fullest = [&]
		{
			std::map<std::pair<int32, int32>, int32> Heaps;
			int32 Is = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers) if (ACrowd::IsFoe(S)) Is = FMath::Max(Is, ++Heaps[{ FMath::FloorToInt(S.Pos.X / 1000.f), FMath::FloorToInt(S.Pos.Y / 1000.f) }]);
			return Is;
		};
		const int32 AtFirst = Fullest();
		for (FSurfer& S : Round->Crowd()->Surfers) Round->Crowd()->Scatter(S, 6.f);
		for (int32 t = 0; t < 100; ++t) StepWorld(World, 0.1f);
		const int32 AtLast = Fullest();
		Expect(AtFirst > 100 && AtLast <= 85, "Tsunami: " + std::to_string(AtLast) + " of a heap of " + std::to_string(AtFirst) + " are still together after ten seconds");
	}

	// ================================================================ A boss in the last wave hits the tank softer, everybody else and every other wave don't (RoundGame.cpp)

	static void TestLastBossAtTank()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 137, "last_boss");
		if (!Round || !Car) return;
		const auto Lost = [&](int32 Wave, const TCHAR* By)
		{
			Round->SkipTo(Wave); Round->StartWave();
			const float Was = Round->TankNow();
			Round->HurtTank(20.f, FVector::ZeroVector, By);
			return Was - Round->TankNow();
		};
		const float Share = FGameData::Get().Rule("LastBossTankHits");
		Expect(FMath::Abs(Lost(16, TEXT("SurfVan")) - 20.f) < .01f, "Last boss: a boss in wave 16 hits as always");
		Expect(FMath::Abs(Lost(Round->WaveCount(), TEXT("BoardGiant")) - 20.f * Share) < .01f, "Last boss: the last wave's boss doesn't hit softer");
		Expect(FMath::Abs(Lost(Round->WaveCount(), TEXT("CrowdCarrier")) - 20.f) < .01f, "Last boss: the crowd of the last wave hits as always");
		Expect(ARoundGame::CrowdTimes(5) == 1.f && ARoundGame::CrowdTimes(7) == FGameData::Get().Rule("CrowdTimes"), "the flood starts after wave 5 and is all there in wave 7");
	}

	// ================================================================ One of a flood costs the car less when rammed, is saved as one of a flood, and is a whole surfer again as a rider (RoundGame.cpp, RoundSave.cpp, Crowd.cpp)

	static void TestOneOfFlood()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 138, "one_of_flood");
		if (!Round || !Car) return;
		const UProfile* Me = UProfile::Get(Round);
		Round->SkipTo(12); Round->StartWave();
		const auto Plain = [&] { return Round->Crowd()->Surfers.FindByPredicate([](const FSurfer& S) { return !S.bDead && S.Info && S.Info->Name == "SurferNoodles"; }); };
		for (int32 i = 0; i < 400 && !Plain(); ++i) StepWorld(World, 0.1f);
		const FSurfer* S = Plain();
		Expect(S != nullptr, "One of a flood: nobody with noodles landed in wave 12");
		if (!S || !Me) return;
		const float Want = 1.f / ARoundGame::CrowdTimes(12);
		Expect(FMath::Abs(S->Part - Want) < .001f, "One of a flood: he is " + std::to_string(S->Part) + " of a surfer instead of " + std::to_string(Want));
		for (const FSurfer& X : Round->Crowd()->Surfers) if (X.Info && !X.Info->bCrowd) Expect(X.Part == 1.f, "One of a flood: a special surfer is only a part of one");
		FString Why;
		const auto Saved = FRoundSave::Snap(*Round, *Me);
		Expect(FMoments::Start(*Round, Saved, Why), "One of a flood: can't go on from the save");
		S = Plain();
		Expect(S && FMath::Abs(S->Part - Want) < .001f, "One of a flood: after going on he is a whole surfer");
		// A whole island of them gets through a file.
		Round->SkipQueue();
		const auto Many = [&] { int32 N = 0; for (const FSurfer& X : Round->Crowd()->Surfers) N += !X.bDead; return N; };
		while (Many() < 1100) Round->Crowd()->Spawn("Surfer", 0, 20.f + Many() % 60, 0.f, 1.f, 1.f);
		const int32 Had = Many();
		const auto Full = FRoundSave::Snap(*Round, *Me);
		Expect(FMoments::Start(*Round, Full, Why) && Many() == Had, "One of a flood: " + std::to_string(Many()) + " of " + std::to_string(Had) + " surfers come back from a save");
	}

	// ================================================================ A later map is tougher for everybody, once (RoundGame.cpp, NewerEnemies.cpp)

	static void TestTougherMap()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 136, "tougher_map");
		if (!Round || !Car) return;
		Expect(Round->MapTougher() == 1.f, "Tougher map: the first map is the measure, so it has to be 1");
		for (const FDataRow& R : FGameData::Get().Table("maps").Rows) Expect(R.Num("Tougher") >= 1.f && R.Num("Tougher") <= 3.f, "Tougher map: " + std::string(TCHAR_TO_UTF8(*R.Cells[0])) + " has no sensible number in maps.csv");
		const auto Numbers = [&](float Try)
		{
			ARoundGame::MapTougherTry = Try;
			Round->NumbersChanged();
			const FWaveInfo& W = Round->AllWaves()[19];
			const FNewerEnemies& Newer = Round->Crowd()->Newer;
			return std::array<float, 4>{ W.HealthMultiplier, W.DamageMultiplier, Newer.Health("SurferKitchen", W.HealthMultiplier), Newer.Health("CrowdCarrier", W.HealthMultiplier) };
		};
		const auto Usual = Numbers(0.f), Twice = Numbers(2.f), Back = Numbers(0.f);
		const float Want[] = { 2.f, FMath::Sqrt(2.f), 2.f, 2.f };
		for (int32 i = 0; i < 4; ++i)
		{
			Expect(FMath::Abs(Twice[i] / Usual[i] - Want[i]) < 0.001f, "Tougher map: number " + std::to_string(i) + " is " + std::to_string(Twice[i] / Usual[i]) + " times as much instead of " + std::to_string(Want[i]));
			Expect(Back[i] == Usual[i], "Tougher map: switched off again, number " + std::to_string(i) + " isn't what it was");
		}
	}

	// ================================================================ The early rise grows in by equal steps, leaves the waves before it alone, and multiplies with the harder end (RoundGame.cpp)

	static void TestEarlyRiseGrowsIn()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 134, "early_rise");
		if (!Round || !Car) return;
		const int32 OverWas = ARoundGame::LateOver;
		struct FNumbers { std::vector<float> Health, Damage; };
		// Late 1 switches the harder end off, whatever the difficulty's table says.
		const auto Numbers = [&](float H, float D, int32 From, int32 Full, float Late, int32 Over)
		{
			ARoundGame::GrowHealthTry = H; ARoundGame::GrowDamageTry = D; ARoundGame::GrowFromTry = From; ARoundGame::GrowFullTry = Full;
			ARoundGame::LateHealthTry = Late; ARoundGame::LateFromTry = 22; ARoundGame::LateOver = Over;
			Round->NumbersChanged();
			FNumbers Out;
			for (const FWaveInfo& W : Round->AllWaves()) { Out.Health.push_back(W.HealthMultiplier); Out.Damage.push_back(W.DamageMultiplier); }
			return Out;
		};
		const auto Back = [&] { ARoundGame::GrowHealthTry = ARoundGame::GrowDamageTry = 0.f; ARoundGame::GrowFromTry = ARoundGame::GrowFullTry = 0; ARoundGame::LateHealthTry = 0.f; ARoundGame::LateFromTry = 0; ARoundGame::LateOver = OverWas; Round->NumbersChanged(); };
		const float H = 1.43f, D = 1.6f;
		const FNumbers Plain = Numbers(1.f, 1.f, 6, 10, 1.f, 4), Grown = Numbers(H, D, 6, 10, 1.f, 4), Both = Numbers(H, D, 6, 10, 4.f, 4), BothAtOnce = Numbers(H, D, 6, 10, 4.f, 1), LateOnly = Numbers(1.f, 1.f, 6, 10, 4.f, 4);
		const FNumbers AtOnce = Numbers(H, D, 6, 6, 1.f, 4), FullFirst = Numbers(H, D, 6, 3, 1.f, 4), HealthOnly = Numbers(H, 1.f, 6, 10, 1.f, 4);
		const size_t N = Plain.Health.size();
		Expect(N >= 23, "Early rise: " + std::to_string(N) + " waves on Coast, so this test checks nothing");
		if (N < 23) { Back(); return; }
		const auto Share = [&](const std::vector<float>& Of, const std::vector<float>& Was, size_t Wave) { return Of[Wave - 1] / FMath::Max(Was[Wave - 1], 0.0001f); };
		const auto Near = [](float A, float B) { return FMath::Abs(A - B) < 0.0005f * FMath::Max(B, 1.f); };

		// Waves 1 to 5 to the last digit, with the rise on and with both rises on.
		for (size_t W = 1; W <= 5; ++W)
			Expect(Grown.Health[W - 1] == Plain.Health[W - 1] && Grown.Damage[W - 1] == Plain.Damage[W - 1] && Both.Health[W - 1] == Plain.Health[W - 1] && Both.Damage[W - 1] == Plain.Damage[W - 1],
				"Early rise: wave " + std::to_string(W) + " changed: health " + std::to_string(Plain.Health[W - 1]) + " became " + std::to_string(Grown.Health[W - 1]) + ", damage " + std::to_string(Plain.Damage[W - 1]) + " became " + std::to_string(Grown.Damage[W - 1]));
		// Waves 6 to 9 have a fifth more of it each, and from wave 10 to the last one it is all there.
		for (size_t W = 6; W <= N; ++W)
		{
			const float Part = FMath::Min(float(W - 5) / 5.f, 1.f), WantH = 1.f + (H - 1.f) * Part, WantD = 1.f + (D - 1.f) * Part;
			Expect(Near(Share(Grown.Health, Plain.Health, W), WantH) && Near(Share(Grown.Damage, Plain.Damage, W), WantD),
				"Early rise: wave " + std::to_string(W) + " has health times " + std::to_string(Share(Grown.Health, Plain.Health, W)) + " and damage times " + std::to_string(Share(Grown.Damage, Plain.Damage, W)) + " instead of " + std::to_string(WantH) + " and " + std::to_string(WantD));
		}
		// With the harder end: the two multiply, in the waves that lead up to it too, and the harder end never touches damage.
		for (size_t W = 1; W <= N; ++W)
			Expect(Near(Both.Health[W - 1], Grown.Health[W - 1] * Share(LateOnly.Health, Plain.Health, W)) && Both.Damage[W - 1] == Grown.Damage[W - 1],
				"Early rise: in wave " + std::to_string(W) + " the two rises don't multiply: health " + std::to_string(Both.Health[W - 1]) + " instead of " + std::to_string(Grown.Health[W - 1] * Share(LateOnly.Health, Plain.Health, W)) + ", damage " + std::to_string(Both.Damage[W - 1]) + " instead of " + std::to_string(Grown.Damage[W - 1]));
		Expect(Near(Share(Both.Health, Plain.Health, 22), 4.f * H) && Near(Share(Both.Health, Plain.Health, N), 4.f * H), "Early rise: from wave 22 on, health isn't the early rise times the harder end: times " + std::to_string(Share(Both.Health, Plain.Health, 22)) + " instead of " + std::to_string(4.f * H));
		Expect(Share(Both.Health, Plain.Health, 19) > H * 1.2f && Share(Both.Health, Plain.Health, 21) < H * 3.8f, "Early rise: the waves that lead up to the harder end lost their steps");
		// However many waves lead up to the harder end, the early rise is the same.
		Expect(Near(Share(BothAtOnce.Health, Plain.Health, 21), H) && Near(Share(BothAtOnce.Health, Plain.Health, 22), 4.f * H), "Early rise: with the harder end all at once, wave 21 has times " + std::to_string(Share(BothAtOnce.Health, Plain.Health, 21)) + " and wave 22 times " + std::to_string(Share(BothAtOnce.Health, Plain.Health, 22)));
		// The same wave first and last, or a last wave before the first: all at once from the first.
		for (const FNumbers* Of : { &AtOnce, &FullFirst })
			Expect(Of->Health[4] == Plain.Health[4] && Near(Share(Of->Health, Plain.Health, 6), H) && Near(Share(Of->Damage, Plain.Damage, 6), D), "Early rise: with no waves to grow over it isn't all there in its first wave: times " + std::to_string(Share(Of->Health, Plain.Health, 6)));
		// One of the two numbers at 1 leaves that one alone.
		Expect(Near(Share(HealthOnly.Health, Plain.Health, 10), H) && HealthOnly.Damage == Plain.Damage, "Early rise: with damage times 1, damage changed");

		// Endless waves start from the last wave's numbers, so they carry both rises along.
		const auto Extra = [&](float GrowH, float GrowD, float Late)
		{
			Numbers(GrowH, GrowD, 6, 10, Late, 4);
			Round->Crowd()->Clear(); Round->SkipQueue();
			Round->bEndless = true; Round->Phase = ERoundPhase::Ready; Round->WaveNow = Round->UsualWaves + 2; Round->Waves.SetNum(Round->UsualWaves);
			Round->AddExtraWave();
			const std::pair<float, float> Third(Round->Waves.Last().HealthMultiplier, Round->Waves.Last().DamageMultiplier);
			// And a change of the numbers in the middle of endless gives the same wave again.
			Round->NumbersChanged();
			Expect(Round->Waves.Num() == Round->UsualWaves + 3 && Round->Waves.Last().HealthMultiplier == Third.first && Round->Waves.Last().DamageMultiplier == Third.second, "Early rise: an endless wave changes when the numbers are taken again");
			Round->Waves.SetNum(Round->UsualWaves); Round->WaveNow = 0; Round->bEndless = false;
			return Third;
		};
		const std::pair<float, float> EndPlain = Extra(1.f, 1.f, 1.f), EndBoth = Extra(H, D, 4.f);
		Expect(Near(EndBoth.first / FMath::Max(EndPlain.first, 0.0001f), 4.f * H) && Near(EndBoth.second / FMath::Max(EndPlain.second, 0.0001f), D),
			"Early rise: the third endless wave has health times " + std::to_string(EndBoth.first / FMath::Max(EndPlain.first, 0.0001f)) + " and damage times " + std::to_string(EndBoth.second / FMath::Max(EndPlain.second, 0.0001f)) + " instead of " + std::to_string(4.f * H) + " and " + std::to_string(D));

		// A boss takes the wave's health number and the bosses' own share of the difficulty. Wave 16 has the Coast's first boss.
		const auto Boss = [&](float GrowH, float GrowD)
		{
			Numbers(GrowH, GrowD, 6, 10, 1.f, 4);
			Round->Crowd()->Clear(); Round->SkipQueue();
			Round->SkipTo(16); Round->StartWave();
			std::pair<float, float> Out(0.f, 0.f);
			for (int32 i = 0; i < 240 && Out.first <= 0.f; ++i)
			{
				StepWorld(World, 0.5f);
				for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead && S.Info && S.Info->bBoss) { Out = { S.MaxHealth, S.Hits }; break; }
			}
			Round->Crowd()->Clear(); Round->SkipQueue();
			return Out;
		};
		const std::pair<float, float> BossPlain = Boss(1.f, 1.f), BossGrown = Boss(H, D);
		Expect(BossPlain.first > 0.f && BossGrown.first > 0.f, "Early rise: no boss came in wave 16 on Coast, so bosses aren't checked");
		if (BossPlain.first > 0.f && BossGrown.first > 0.f)
			Expect(Near(BossGrown.first / BossPlain.first, H) && Near(BossGrown.second / FMath::Max(BossPlain.second, 0.0001f), D), "Early rise: wave 16's boss has health times " + std::to_string(BossGrown.first / BossPlain.first) + " and hits times " + std::to_string(BossGrown.second / FMath::Max(BossPlain.second, 0.0001f)) + " instead of " + std::to_string(H) + " and " + std::to_string(D));

		// The same numbers from the difficulty's row instead of the F1 menu give the same waves to the last digit, and a row with 1, 1, 0, 0 gives the waves without a rise.
		Back();
		{
			FDifficultyInfo& Row = const_cast<FDifficultyInfo&>(Round->DifficultyInfo());
			const FDifficultyInfo Was = Row;
			const auto Now = [&] { Round->NumbersChanged(); FNumbers Out; for (const FWaveInfo& W : Round->AllWaves()) { Out.Health.push_back(W.HealthMultiplier); Out.Damage.push_back(W.DamageMultiplier); } return Out; };
			Row.LateHealth = 1.f;
			Row.GrowHealth = Row.GrowDamage = 1.f; Row.GrowFromWave = Row.GrowFullWave = 0;
			const FNumbers RowOff = Now();
			Row.GrowHealth = H; Row.GrowDamage = D; Row.GrowFromWave = 6; Row.GrowFullWave = 10;
			const FNumbers RowOn = Now();
			Row = Was;
			Round->NumbersChanged();
			Expect(RowOff.Health == Plain.Health && RowOff.Damage == Plain.Damage, "Early rise: a row with 1, 1, 0, 0 changes a wave");
			Expect(RowOn.Health == Grown.Health && RowOn.Damage == Grown.Damage, "Early rise: the numbers from the difficulty's row give other waves than the same numbers from the F1 menu");
		}

		// No row of the table has half a rise.
		for (const auto& Row : FGameData::Get().Difficulties)
		{
			const FDifficultyInfo& I = Row.Value;
			Expect(I.GrowHealth > 0.f && I.GrowDamage > 0.f && I.GrowFromWave >= 0 && (I.GrowFromWave > 0 || (I.GrowHealth == 1.f && I.GrowDamage == 1.f)), "Early rise: " + std::string(TCHAR_TO_UTF8(*Row.Key.ToString())) + " has numbers for an early rise and no wave to start it in");
		}
		Expect(FDifficultyInfo::GrowShare(5, 6, 10) == 0.f && Near(FDifficultyInfo::GrowShare(6, 6, 10), 0.2f) && Near(FDifficultyInfo::GrowShare(9, 6, 10), 0.8f) && FDifficultyInfo::GrowShare(10, 6, 10) == 1.f && FDifficultyInfo::GrowShare(30, 6, 10) == 1.f && FDifficultyInfo::GrowShare(30, 0, 10) == 0.f, "Early rise: the steps aren't 0.2, 0.4, 0.6, 0.8 and 1");
	}

	// ================================================================ Several freezers take turns with the same surfer (Crowd.h, TowerActor.cpp)

	static void TestFreezersTakeTurns()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 140, "freezers_take_turns");
		if (!Round || !Car) return;
		Round->StartWave(); StepWorld(World, 0.1f); Round->Crowd()->Clear(); Round->SkipQueue();
		ACrowd* C = Round->Crowd();
		const TGuardValue<float> Mine(ARoundGame::IceHoldTry, 10.f);
		FSurfer& S = C->Spawn("Surfer", 0, 60.f, 0.f, 1.f, 0.1f);
		const double Now = C->Clock();
		Expect(C->CanIce(S, 3), "Freezers take turns: a surfer nobody held yet is already safe");
		C->Iced(S, 4.f, 3);
		Expect(C->CanIce(S, 3), "Freezers take turns: the freezer that held a surfer may not hold it again");
		Expect(!C->CanIce(S, 4), "Freezers take turns: another freezer may hold the same surfer right away");
		Expect(FMath::Abs(S.IceRest - (Now + 14.0)) < 0.01, "Freezers take turns: 4 seconds held and 10 of rest end after " + std::to_string(S.IceRest - Now));
		S.IceRest = Now - 0.1;
		Expect(C->CanIce(S, 4), "Freezers take turns: the rest never ends");
		ARoundGame::IceHoldTry = 0.f;
		C->Iced(S, 4.f, 3);
		Expect(C->CanIce(S, 4), "Freezers take turns: 0 doesn't switch the rest off");
	}

	// ================================================================ The giant's back-kick never shortens a longer stop, and never replays an old wrestle (Bosses.cpp)

	static void TestGiantKickKeepsLongerStop()
	{
		for (int32 How = 0; How < 2; ++How)
		{
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* World = OpenCleanCoast(Round, Car, 140, "giant_kick");
			if (!Round || !Car) return;
			Round->StartWave(); StepWorld(World, 0.1f); Round->Crowd()->Clear(); Round->SkipQueue();
			const int32 Id = Round->Crowd()->Spawn("BoardGiant", 0, 60.f, 0.f, 1.f, 0.1f).Id; ++Round->WaveSize;
			StepWorld(World, 8.f);
			FSurfer* G = Round->Crowd()->Find(Id);
			Expect(G && !G->bDead && G->Boss.Act == EBossAct::None, "Giant's kick: no giant walks on the Coast after eight seconds");
			if (!G || G->bDead) return;
			const double Now = Round->Crowd()->Clock();
			// 0: something holds him for six more seconds, with the wrestled clip. 1: that was long ago, and only its clip is left.
			G->StopUntil = How == 0 ? Now + 6.0 : Now - 20.0; G->StopClip = ESurferClip::Wrestled; G->StopRest = 0; G->RammedUntil = 0;
			const float Yaw = FMath::DegreesToRadians(G->Yaw);
			const FVector Ahead(FMath::Cos(Yaw), FMath::Sin(Yaw), 0);
			Car->SetActorLocation(G->Pos - Ahead * 250.f + FVector(0, 0, 60));
			FBuggyState& Its = const_cast<FBuggyState&>(Car->GetState());
			Its.Velocity = Ahead * 2500.f; Its.GroundedWheels = 4;
			Round->Crowd()->BossMeetsCar(*G);
			Expect(G->StopRest > Now + 8.0, "Giant's kick: the kick in his back didn't count, so this test checks nothing");
			if (How == 0)
			{
				Expect(G->StopUntil >= Now + 5.9, "Giant's kick: a stop of 6 seconds was cut to " + std::to_string(G->StopUntil - Now) + " by a kick in the back");
				Expect(G->StopClip == ESurferClip::Wrestled, "Giant's kick: what still holds him lost its clip");
			}
			else
			{
				Expect(FMath::Abs(G->StopUntil - (Now + 2.0)) < 0.01, "Giant's kick: it stops him for " + std::to_string(G->StopUntil - Now) + " seconds instead of 2");
				StepWorld(World, 0.5f);
				G = Round->Crowd()->Find(Id);
				Expect(G && G->Clip != ESurferClip::Wrestled, "Giant's kick: he plays being wrestled again, by somebody who left long ago");
			}
		}
	}

	// ================================================================ Play has dice of its own: the random numbers of looks and sound decide nothing (SpecialJobs.cpp, ChainRings.cpp)

	static void TestPlayHasItsOwnDice()
	{
		// The same seeded round twice. Only the global random numbers, which looks and sound use, start somewhere else.
		std::string Was[2];
		for (int32 Run = 0; Run < 2; ++Run)
		{
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* World = OpenCleanCoast(Round, Car, 150, "own_dice");
			if (!Round || !Car) return;
			Round->StartWave(); StepWorld(World, 0.1f); Round->Crowd()->Clear(); Round->SkipQueue();
			// Melon dads choose between the car and the tank, and a worried mum decides when to spit.
			const float Long = Round->Map().Roads[0].Length();
			for (int32 i = 0; i < 10; ++i) Round->Crowd()->Spawn(i % 5 == 4 ? "WorriedMum" : "MelonDad", 0, Long - 60.f - i * 6.f, 0.f, 50.f, 1.f);
			Round->WaveSize = 10;
			const FVector2f By = Round->Map().Roads[0].At(Long - 75.f, 500.f);
			Car->SetActorLocation(FVector(By.X, By.Y, Round->Crowd()->Ground(By, 5000.f) + 100.f));
			FMath::RandInit(Run ? 7001 : 11); FMath::SRandInit(Run ? 7002 : 12);
			std::string Out;
			for (int32 Step = 0; Step < 45; ++Step)
			{
				StepWorld(World, 1.f);
				double Sum = 0.;
				for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead) Sum += S.Along * 3. + S.Health + S.Pos.X * 0.01 + S.Pos.Y * 0.013;
				char Line[160];
				snprintf(Line, sizeof Line, "%d: surfers %.4f tank %.4f car %.4f xp %d\n", Step, Sum, Round->TankHealth, Round->CarHealth(), Round->Xp);
				Out += Line;
			}
			Was[Run] = Out;
		}
		if (Was[0] == Was[1]) return;
		size_t At = 0; while (At < Was[0].size() && At < Was[1].size() && Was[0][At] == Was[1][At]) ++At;
		const size_t From = Was[0].rfind('\n', At) == std::string::npos ? 0 : Was[0].rfind('\n', At) + 1;
		Expect(false, "Own dice: the same seeded round came out differently when only the random numbers of looks and sound changed. First difference: " + Was[0].substr(From, Was[0].find('\n', From) - From) + " | " + Was[1].substr(From, Was[1].find('\n', From) - From));
	}

	// ================================================================ A hitchhiker isn't thrown off by what the car did before she got on (SpecialStunts.cpp)

	static void TestHitchhikerGetsOnADriftingCar()
	{
		// 0: the car has been drifting slowly for a while. 1: it lands from a long jump right beside her.
		for (int32 How = 0; How < 2; ++How)
		{
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* World = OpenCleanCoast(Round, Car, 160, "hitchhiker_drift");
			if (!Round || !Car) return;
			Round->StartWave(); StepWorld(World, 0.1f); Round->Crowd()->Clear(); Round->SkipQueue();
			const int32 Id = Round->Crowd()->Spawn("Hitchhiker", 0, 60.f, 0.f, 50.f, 1.f).Id; Round->WaveSize = 10;
			StepWorld(World, 0.2f);
			FSpecialEnemies& Special = Round->Crowd()->Special;
			FSurfer* S = Round->Crowd()->Find(Id);
			FSpecialEnemies::FJob* J = S ? Special.Find(*S) : nullptr;
			Expect(J && J->Is == ESpecialJob::Hitcher && !J->Phase, "Hitchhiker: none stands on the Coast's first road");
			if (!J) return;
			FBuggyState& Its = const_cast<FBuggyState&>(Car->GetState());
			const float Tick = 1.f / 60.f;
			const auto Drive = [&](bool bDrifts, int32 Wheels) { Its.bDrifting = bDrifts; Its.GroundedWheels = Wheels; Its.AirFlips = 0.f; Its.Velocity = FVector(300, 0, 0); };
			// What the car does before she is on it, for one and a half seconds.
			for (int32 i = 0; i < 90; ++i) { Drive(How == 0, How == 0 ? 4 : 0); Special.RunRiders(Tick); }
			// She gets on, in the tick in which the car lands or still drifts. Her own move comes first in a tick, the riders after it.
			Drive(How == 0, 4);
			Expect(Special.GetOn(*S, *J), "Hitchhiker: she can't get on, so this test checks nothing");
			Special.RunRiders(Tick);
			const char* What = How == 0 ? "a car that was already drifting" : "a car that just landed";
			Expect(J->Phase == 1 && S->Health >= S->MaxHealth, std::string("Hitchhiker: she was thrown off in the tick she got on ") + What);
			// The rule itself stays: a drift with her on it throws her off, after its usual time.
			float Held = 0.f;
			for (int32 i = 0; i < 120 && J->Phase; ++i) { Drive(true, 4); Special.RunRiders(Tick); Held += Tick; }
			Expect(!J->Phase && Held > 0.75f && Held < 0.95f, "Hitchhiker: a drift with her on the car threw her off after " + std::to_string(Held) + " seconds instead of 0.8");
		}
	}

	// ================================================================ A lost round ends whatever move a boss was in (Crowd.cpp, Celebrate)

	static void TestLostRoundEndsBossMoves()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 170, "lost_round_boss");
		if (!Round || !Car) return;
		Round->StartWave(); StepWorld(World, 0.1f); Round->Crowd()->Clear(); Round->SkipQueue();
		const int32 Id = Round->Crowd()->Spawn("SharkRider", 0, 60.f, 0.f, 1.f, 0.1f).Id; Round->WaveSize = 10;
		StepWorld(World, 8.f);
		FSurfer* G = Round->Crowd()->Find(Id);
		Expect(G && !G->bDead && G->Boss.Act == EBossAct::None, "Lost round: no shark rider rides on the Coast after eight seconds");
		if (!G || G->bDead) return;
		Expect(Round->Crowd()->StartMove(*G, EBossAct::Dive), "Lost round: the shark rider can't dive here, so this test checks nothing");
		for (int32 i = 0; i < 100; ++i) { StepWorld(World, 0.1f); G = Round->Crowd()->Find(Id); if (!G || G->Boss.Act == EBossAct::Under) break; }
		Expect(G && G->Boss.Act == EBossAct::Under && G->bUnder, "Lost round: the shark rider never got under the sand, so this test checks nothing");
		if (!G) return;
		Round->Lose(false);
		StepWorld(World, 3.f);
		G = Round->Crowd()->Find(Id);
		if (!G) return;
		Expect(G->Mood == ESurferMood::Cheer && !G->bUnder, "Lost round: the shark rider doesn't come up and cheer");
		// While his move is still Under, his fin and the wake in the sand are drawn beside him.
		Expect(G->Boss.Act == EBossAct::None, "Lost round: the shark rider cheers, and his fin still swims beside him (his move is still number " + std::to_string((int32)G->Boss.Act) + ")");
	}

	// ================================================================ Somebody who stands for their job isn't reported as stuck (RoundRules.cpp)

	static void TestStandingForAJobIsNotStuck()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 171, "not_stuck");
		if (!Round || !Car) return;
		Round->StartWave(); StepWorld(World, 0.1f); Round->Crowd()->Clear(); Round->SkipQueue();
		const float Long = Round->Map().Roads[0].Length();
		// A melon dad close enough to the tank stands there and throws.
		const int32 Dad = Round->Crowd()->Spawn("MelonDad", 0, Long - 60.f, 0.f, 500.f, 0.f).Id;
		Round->WaveSize = 2;
		const auto Stuck = [](const TArray<FString>& Said, const TCHAR* Who) { for (const FString& B : Said) if (B.Contains(TEXT("standing")) && B.Contains(Who)) return true; return false; };
		{
			FRoundRules Rules;
			bool bStood = false, bStuck = false;
			FVector Was = FVector::ZeroVector;
			for (int32 i = 0; i < 40; ++i)
			{
				StepWorld(World, 1.f);
				const FSurfer* D = Round->Crowd()->Find(Dad);
				if (!D) break;
				if (i > 20) bStood |= FVector::Dist2D(D->Pos, Was) < 50.;
				Was = D->Pos;
				bStuck |= Stuck(Rules.Check(*Round, *Car, 1.f), TEXT("MelonDad"));
			}
			Expect(bStood, "Not stuck: the melon dad never stood still to throw, so this test checks nothing");
			Expect(!bStuck, "Not stuck: a melon dad who stands and throws at the tank is reported as stuck");
		}
		{
			// The rule itself stays: a plain surfer whom the test holds in his place really is stuck. Each rule speaks once, so this is a check of its own.
			const int32 Plain = Round->Crowd()->Spawn("Surfer", 0, 80.f, 0.f, 500.f, 0.f).Id;
			FRoundRules Rules;
			bool bStuck = false;
			FVector Home = FVector::ZeroVector;
			for (int32 i = 0; i < 20; ++i)
			{
				StepWorld(World, 1.f);
				FSurfer* P = Round->Crowd()->Find(Plain);
				if (!P) break;
				if (i == 0) Home = P->Pos;
				P->Pos = P->Was = Home; P->Vel = FVector::ZeroVector;
				bStuck |= Stuck(Rules.Check(*Round, *Car, 1.f), TEXT("A Surfer "));
			}
			Expect(bStuck, "Not stuck: a plain surfer who can't move for 20 seconds isn't reported any more");
		}
	}

	// ================================================================ 20. Dance floor: no Drop once its effect is off (WeaponDanceFloor.cpp)

	static void TestDanceFloorDropCalledOff()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 132, "dance_drop");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);

		FLoadout& Load = Round->Arms()->Load;
		const float BuildUp = FMath::Max(FMergeNumbers::Get("DanceFloor", "BuildUpSeconds"), 1.f);
		const auto Give = [&] { Load.Give("DanceFloor", 1); Load.AddUp(); Round->Arms()->Refresh(); };
		const auto Ask = [] { FTheDrop::Clear(); ++FMergeNumbers::Asked; };
		const auto Dropped = [] { return FTheDrop::At > -50.0; };
		FMergeNumbers::bAll = true;

		// Left alone, everything fires when the build-up is over.
		Give();
		StepWorld(World, 0.2f);
		Ask();
		StepWorld(World, BuildUp + 0.3f);
		Expect(Dropped(), "DanceFloor: the Drop never came " + std::to_string(BuildUp + 0.3f) + " s after it was asked for, so this test checks nothing");
		StepWorld(World, 4.f);

		// The big fish starts to fall half a second before the end. In that half second the F1 menu switches all merge effects off.
		Ask();
		StepWorld(World, BuildUp - 0.25f);
		FMergeNumbers::bAll = false;
		StepWorld(World, 1.f);
		Expect(!Dropped(), "DanceFloor: everything still fired after 'All merge effects' went off while the big fish was falling");
		FMergeNumbers::bAll = true;
		StepWorld(World, 4.f);

		// In the same half second the weapon leaves the car.
		Ask();
		StepWorld(World, BuildUp - 0.25f);
		Load.Weapons.RemoveAll([](const FCarried& C) { return C.Name == "DanceFloor"; });
		Load.Effects.RemoveAll([](const FCarried& C) { return C.Name == "DanceFloor"; });
		Load.AddUp();
		Round->Arms()->Refresh();
		StepWorld(World, 1.f);
		Expect(!Dropped(), "DanceFloor: everything still fired after the weapon left the car while the big fish was falling");

		// And it is not switched off for good.
		Give();
		StepWorld(World, 0.2f);
		Ask();
		StepWorld(World, BuildUp + 0.3f);
		Expect(Dropped(), "DanceFloor: no Drop any more after one was called off");
	}

	// ================================================================ 21. Gnorman stays in the picture on the Tow Truck's hook (FindsGnorman.cpp)

	/**
	 * Sun shadows that keep what stands still look for the level's sun. In a level without one they used to apply everything again in
	 * every frame, which goes over all that casts a shadow. Now they look again once a second, and a switch still counts at once.
	 */
	static void TestNoSunIsLookedForOnceASecond()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 135, "no_sun");
		if (!Round || !Car) return;
		USunShadowsSubsystem* Sun = NewObject<USunShadowsSubsystem>(World);
		Expect(Sun->GetWorld() == World && Sun->FindSunComponent() == nullptr, "no sun: the test needs a level without a directional light");
		const bool bKeptWas = FSunShadows::bKeepStill;
		FSunShadows::bKeepStill = true;
		// Applying starts the wait for the next look for a sun at one second. Every other frame takes one frame off.
		const float Frame = 1.f / 60.f;
		const auto AppliesIn = [Sun, Frame](int32 Frames)
		{
			int32 N = 0;
			for (int32 f = 0; f < Frames; ++f)
			{
				Sun->Tick(Frame);
				N += FMath::IsNearlyEqual(Sun->SunLookWait, 1.f, 0.001f);
			}
			return N;
		};
		Expect(AppliesIn(1) == 1, "no sun: kept shadows are applied in the first frame");
		const int32 Again = AppliesIn(240);
		Expect(Again >= 3 && Again <= 5, "no sun: in four seconds everything is applied again about four times, not in each of the 240 frames. It was " + std::to_string(Again) + " times");
		// Switching off and on again doesn't wait for the second.
		FSunShadows::bKeepStill = false;
		Sun->Tick(Frame);
		Expect(!Sun->bAppliedKeepState, "no sun: switched off counts in the next frame");
		FSunShadows::bKeepStill = true;
		Expect(AppliesIn(1) == 1 && Sun->bAppliedKeepState, "no sun: switched on again counts in the next frame");
		FSunShadows::bKeepStill = false;
		Sun->Tick(Frame);
		FSunShadows::bKeepStill = bKeptWas;
	}

	/** The lamps in the tank's garage: on the moon and nowhere else, as bright as F1 says, without shadows, ending inside the building, and gone at 0. */
	static void TestGarageLampsOnlyOnTheMoon()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 136, "garage_lamps");
		if (!Round || !Car) return;
		ADriveMap* Map = nullptr;
		for (TActorIterator<ADriveMap> It(World); It; ++It) Map = *It;
		ATankActor* Tank = nullptr;
		for (TActorIterator<ATankActor> It(World); It; ++It) Tank = *It;
		Expect(Map && Tank, "garage lamps: the level has its map and its tank");
		if (!Map || !Tank) return;
		const float Was = FGarageLight::Share;
		const FName NameWas = Map->MapName;
		const auto Count = [World] { return FGarageLight::Lamps(World).Num(); };

		FGarageLight::Share = 1.f;
		FGarageLight::Fit(World);
		Expect(Count() == 0 && !FGarageLight::IsFor(World), "garage lamps: the coast has none, but found " + std::to_string(Count()));

		Map->MapName = "Moon";
		Expect(FGarageLight::IsFor(World), "garage lamps: the moon is the map that gets them");
		FGarageLight::Fit(World);
		FGarageLight::Fit(World); // asking twice hangs no second pair
		Expect(Count() == 2, "garage lamps: the moon has two, but found " + std::to_string(Count()));
		const FVector At = Tank->GetActorLocation();
		for (const UPointLightComponent* L : FGarageLight::Lamps(World))
		{
			const FVector P = L->GetComponentLocation() - At;
			Expect(!L->CastShadows, "garage lamps: they cast no shadows, because that is what a light costs");
			Expect(!L->bUseInverseSquaredFalloff && L->AttenuationRadius > 300.f, "garage lamps: they end at a fixed distance");
			Expect(L->MaxDrawDistance > 5000.f && L->MaxDrawDistance < 30000.f, "garage lamps: from far away they are off");
			// The bay is 6.2 m high under a building 12.7 m high and at least 8 m wide to each side of its middle line, and its mouths are 12 m from the middle.
			Expect(FMath::Abs(P.X) < 1.f && P.Z > 250.f && P.Z < 600.f, "garage lamps: they hang on the bay's middle line, below its ceiling");
			Expect(P.Z + L->AttenuationRadius < 1270.f, "garage lamps: their light ends below the tank's water");
			Expect(L->AttenuationRadius < 800.f && FMath::Abs(P.Y) + L->AttenuationRadius < 1325.f, "garage lamps: their light ends inside the building");
			Expect(FMath::IsNearlyEqual(L->Intensity, 12.f, 0.01f), "garage lamps: at 100 % they are as bright as planned, but are " + std::to_string(L->Intensity));
		}

		FGarageLight::Share = 0.5f;
		FGarageLight::Fit(World);
		Expect(Count() == 2, "garage lamps: at 50 % there are still two");
		for (const UPointLightComponent* L : FGarageLight::Lamps(World)) Expect(FMath::IsNearlyEqual(L->Intensity, 6.f, 0.01f), "garage lamps: at 50 % they are half as bright, but are " + std::to_string(L->Intensity));

		FGarageLight::Share = 0.f;
		FGarageLight::Fit(World);
		Expect(Count() == 0, "garage lamps: at 0 they are gone, not just dark, but found " + std::to_string(Count()));
		FGarageLight::Share = 1.f;
		FGarageLight::Fit(World);
		Expect(Count() == 2, "garage lamps: and back again above 0");

		Map->MapName = NameWas;
		FGarageLight::Fit(World);
		Expect(Count() == 0, "garage lamps: another map takes them away again");
		FGarageLight::Share = Was;
	}

	/**
	 * The garage's doors stop no camera, so none may hang between it and the car during a repair. Drives in from both sides, with the usual camera and with one as far away as
	 * in a thick crowd, and looks in every step. With the F1 line off the same drives have to show the mistake, or this checks nothing.
	 */
	static void TestGarageDoorWaitsForTheCamera()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 137, "garage_doors");
		if (!Round || !Car) return;
		const bool bWas = FGarageDoors::bWait;
		const FVector2f T = Round->Map().Tank;
		int32 Hidden[2] = { 0, 0 }, Repairs = 0, ShutBehind = 0;
		for (const bool bWait : { false, true }) for (const float Side : { 1.f, -1.f }) for (const float Farther : { 0.f, 400.f })
		{
			FGarageDoors::bWait = bWait;
			Round->Crowd()->Clear();
			Round->Health = Round->MaxHealth * .4f; Round->RepairReady = 0.;
			const FVector2f From = T + FVector2f(0.f, Side * 2400.f);
			Car->PlaceAt(FVector(From.X, From.Y, Round->Crowd()->Ground(From, Car->GetActorLocation().Z + 1500.f) + 100.f), FVector(0, -Side, 0), 9.f);
			FGarageDoors Doors;
			bool bWorked = false, bShut = false;
			for (int32 i = 0; i < 60 * 14; ++i)
			{
				Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = .6f;
				StepWorld(World, 1.f / 60.f);
				const bool bWorking = Round->RepairProgress() > 0.f;
				if (bWorked && !bWorking) break;
				bWorked |= bWorking;
				const double CarY = Car->GetActorLocation().Y - T.Y, EyeY = Car->CameraSpot().Y - T.Y;
				const double Eye = EyeY + FMath::Sign(EyeY - CarY) * Farther;
				Doors.Step(1.f / 60.f, bWorking, Eye);
				// From 11.05 to 11.93 m, and a door that is less than half way down still leaves the car in the picture.
				for (int32 k = 0; k < 2; ++k)
				{
					const double Way = k ? -1. : 1.;
					if (bWorking && Doors.Now[k] < .5f && Eye * Way > 1090. && CarY * Way < 1105.) ++Hidden[bWait];
					bShut |= Doors.Now[k] < .01f;
				}
			}
			Expect(bWorked, "garage doors: the car drove in and was repaired");
			Repairs += bWorked; if (bWait) ShutBehind += bShut;
		}
		FGarageDoors::bWait = bWas;
		Expect(Repairs == 8, "garage doors: " + std::to_string(Repairs) + " of 8 repairs");
		Expect(Hidden[0] > 0, "garage doors: without waiting no door ever hid the car, so this test checks nothing");
		Expect(Hidden[1] == 0, "garage doors: a door hid the car for " + std::to_string(Hidden[1]) + " steps");
		Expect(ShutBehind == 4, "garage doors: at least the one ahead still shuts, but only did in " + std::to_string(ShutBehind) + " of 4 repairs");
	}

	/** The guests in the ship's buffet queue never stand inside each other, wherever the car is, and still make room for it. */
	static void TestBuffetQueueStaysApart()
	{
		float Closest = 1e9f, ToCar = 1e9f;
		for (const int32 Guests : { 2, 8, 12 }) for (int32 x = -6; x <= 6; ++x) for (int32 y = -4; y <= 28; ++y)
		{
			TArray<FVector2f> At;
			for (int32 i = 0; i < Guests; ++i) At.Add(FVector2f(50.f * FMath::Sin(i * 1.9f), 210.f * i));
			const FVector2f Car(x * 100.f, y * 100.f);
			FGuestQueue::MakeRoom(At, &Car, 12);
			FGuestQueue::MakeRoom(At, nullptr, 6);
			for (int32 i = 0; i < Guests; ++i)
			{
				ToCar = FMath::Min(ToCar, FVector2f::Distance(At[i], Car));
				for (int32 k = 0; k < i; ++k) Closest = FMath::Min(Closest, FVector2f::Distance(At[i], At[k]));
			}
		}
		Expect(Closest > 150.f, "buffet queue: two guests stand " + std::to_string(Closest) + " cm apart");
		Expect(ToCar > 200.f, "buffet queue: a guest stands " + std::to_string(ToCar) + " cm from the car's middle");
	}

	static void TestTowedGnormanIsDrawn()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 133, "tow_gnorman");
		if (!Round || !Car) return;
		AFinds* Finds = AFinds::Of(Round);
		Expect(Finds != nullptr, "Gnorman: AFinds::Of(Round) is null");
		if (!Finds) return;

		Round->StartWave();
		StepWorld(World, 0.1f);
		Car->DriveThis("TowTruck");
		Round->ResetTrick();
		FTow::Forget();
		Finds->SetGnorman(true);

		int32 Site = INDEX_NONE;
		for (int32 s = 0; s < Round->Map().Sites.Num() && Site == INDEX_NONE; ++s)
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "Gnorman")) Site = s;
		ATowerActor* T = Site == INDEX_NONE ? nullptr : Round->Build(Site, "Gnorman");
		Expect(T != nullptr, "Gnorman: could not build him on Coast");
		if (!T) { Finds->SetGnorman(false); return; }

		// The car stands beside him, so he is close enough to be drawn at all.
		const FVector Beside = T->GetActorLocation() + FVector(700, 0, 0);
		Car->PlaceAt(FVector(Beside.X, Beside.Y, Round->Crowd()->Ground(FVector2f(Beside.X, Beside.Y), Beside.Z + 1500.f)), FVector(1, 0, 0), 0.f);
		StepWorld(World, 0.05f);

		// He has no meshes of his own. Whenever he is drawn, the drawing leaves a note under its number: 100 + the tower's number on a square, 11 for one that isn't the round's.
		FPropArt& Art = Round->Arms()->Art();
		const auto Drawn = [&](int32 Memo) { Finds->Memos.Remove(Memo); Finds->Draw(Art, 1.f / 60.f); return Finds->Memos.Contains(Memo); };
		Expect(!Round->IsBuilding(), "Gnorman: the round is in build view, where he was never missing");
		Expect(Drawn(100 + T->Index), "Gnorman: not drawn on his own square, so this test checks nothing");

		const int32 Index = T->Index;
		Expect(FTow::Hook(*Round, *T), "Gnorman: the Tow Truck could not hook him");
		Expect(FTow::Load() != nullptr && FTow::Picture() != nullptr, "Gnorman: nothing hangs on the hook after Hook()");
		if (FTow::Picture())
		{
			Expect(!Round->AllTowers().Contains(FTow::Picture()), "Gnorman: the picture on the hook is one of the round's towers now, so this test checks nothing");
			Expect(Drawn(11), "Gnorman: he is gone while he hangs on the Tow Truck's hook");
			Expect(!Drawn(100 + Index), "Gnorman: he is still drawn on his square while he hangs on the hook");
		}

		FTow::PutBack(*Round);
		Expect(FTow::Picture() == nullptr, "Gnorman: the picture still hangs on the hook after PutBack()");
		Expect(!Drawn(11), "Gnorman: he is still drawn on the hook after he was put back");
		if (const ATowerActor* Back = Round->TowerAt(Site)) Expect(Drawn(100 + Back->Index), "Gnorman: not drawn on his square after he was put back");
		else Expect(false, "Gnorman: his square is empty after PutBack()");
		Finds->SetGnorman(false);
	}

	// ================================================================ The crowd's two ways of drawing

	static void TestCrowdWorkers()
	{
		FSpeedSwitch* Move = nullptr;
		FSpeedSwitch* Draw = nullptr;
		for (FSpeedSwitch& Item : FSpeedSwitches::All())
		{
			if (Item.Key == "CrowdStepWorkers") Move = &Item;
			if (Item.Key == "CrowdDrawWorkers") Draw = &Item;
		}
		Expect(Move && Draw, "both crowd helper settings are available");
		if (!Move || !Draw) return;
		Expect(!Move->Now && !Draw->Now && !Move->bPrice && !Draw->bPrice &&
			FCrowdWorkers::Step == INDEX_NONE && FCrowdWorkers::Draw == INDEX_NONE, "usual schedule at startup");

		FCrowdWorkers Plan;
		constexpr float Fast = 1.f / 144.f;
		Plan.BeginFrame(true, Fast, Fast);
		Expect(Plan.Minimum(700, 3) == 1, "first frame uses the usual schedule");
		Plan.BeginFrame(true, Fast, Fast);
		const int32 Limits[] = { INDEX_NONE, 3, 1, 0 };
		for (int32 Mode = 0; Mode < 4; ++Mode)
		{
			FSpeedSwitches::Set(*Move, Mode);
			FSpeedSwitches::Set(*Draw, 3 - Mode);
			Expect(FCrowdWorkers::Step == Limits[Mode] && FCrowdWorkers::Draw == Limits[3 - Mode], "independent limits");
			for (int32 N : { 0, 1, 63, 64, 65, 700, 747, 1500 })
			{
				const int32 Helpers = Limits[Mode];
				const int32 Batch = Plan.Minimum(N, Helpers);
				if (N < 64 || Helpers == 0) Expect(Batch == 0, "local loop");
				else if (Helpers == INDEX_NONE) Expect(Batch == 1, "default loop");
				else Expect((N + Batch / 2) / Batch == Helpers, "UE 5.9 worker count before scheduler limits");
				TArray<int32> Visits;
				Visits.SetNumZeroed(N);
				Plan.Run(TEXT("Worker test"), N, Helpers, [&](int32 i) { ++Visits[i]; });
				for (int32 VisitsHere : Visits) Expect(VisitsHere == 1, "each surfer visited once");
			}
		}
		FSpeedSwitches::Set(*Move, 0);
		Expect(FCrowdWorkers::Step == INDEX_NONE && FCrowdWorkers::Draw == INDEX_NONE, "both limits reset");
		for (int32 Break = 0; Break < 3; ++Break)
		{
			Plan.BeginFrame(Break != 0, Break == 1 ? 1.f / 60.f : Fast, Break == 2 ? .05 : Fast);
			Expect(Plan.Minimum(700, 0) == 1, "normal schedule in a menu, slow frame or hitch");
			Plan.BeginFrame(true, Fast, Fast);
			Expect(Plan.Minimum(700, 0) == 1, "normal schedule immediately after a break");
			Plan.BeginFrame(true, Fast, Fast);
			Expect(Plan.Minimum(700, 0) == 0, "choice resumes after a clean frame");
		}
	}

	/**
	 * The crowd is drawn in two ways: ACrowd::Draw, and FCrowdFast::DrawCrowd, which the game uses. The surfers' faces went into the first one only, and the second
	 * kept sending a random number, so half the crowd wore the frozen face all day (pull request 596). This draws the same crowd both ways and compares where
	 * everybody stands and all the numbers each of them sends to the graphics card.
	 */
	static void TestCrowdDrawsTheSameBothWays()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 77, "crowd_both_ways");
		if (!Round || !Car || !Round->Crowd() || Round->Map().Roads.IsEmpty()) return;
		ACrowd* Crowd = Round->Crowd();
		Round->StartWave();
		StepWorld(World, 0.1f);

		// A crowd of several kinds near the car, so most of it is drawn with its real models, and something happens to every third one.
		// In front of the camera, so the drawing doesn't leave them out as unseen.
		const FViewCull& View = FViewCull::Current(World);
		const FVector Here = View.bValid || View.bHasCamera ? View.Eye + View.Forward * 2500. : Car->GetActorLocation();
		int32 Road = 0; float Along = 0.f, Best = BIG_NUMBER;
		for (int32 r = 0; r < Round->Map().Roads.Num(); ++r) for (float A = 5.f; A < Round->Map().Roads[r].Length() - 5.f; A += 5.f)
		{
			const float D = FVector2f::Distance(Round->Map().Roads[r].At(A), FVector2f(Here.X, Here.Y));
			if (D < Best) { Best = D; Road = r; Along = A; }
		}
		static const char* Kinds[] = { "Surfer", "SurferNoodles", "SurferKitchen", "SmallSurfer", "TowerBreaker", "KiteSurfer", "RubberSurfer", "Beachcomber" };
		TArray<int32> Ids;
		for (int32 i = 0; i < 96; ++i)
		{
			FSurfer& S = Crowd->Spawn(Kinds[i % UE_ARRAY_COUNT(Kinds)], Road, FMath::Clamp(Along + float(i % 12) * 1.5f - 9.f, 5.f, Round->Map().Roads[Road].Length() - 5.f), float(i / 12 - 4) * 90.f, 5000.f, 0.1f);
			Ids.Add(S.Id);
		}
		StepWorld(World, 0.5f);

		struct FOne { FVector At; FVector Size; TArray<float> Numbers; };
		const auto Compare = [&](const char* When)
		{
			TMap<int32, TArray<FOne>> Seen[2];
			int32 Drawn[2] = { 0, 0 };
			Crowd->DrawBothWays(1.f / 60.f, [&](bool bFast, int32 PoolIndex, const FInstancePool& Pool)
			{
				if (!Pool.Mesh) return;
				const UInstancedStaticMeshComponent& M = *Pool.Mesh;
				const int32 N = M.NumCustomDataFloats;
				TArray<FOne>& List = Seen[bFast].FindOrAdd(PoolIndex);
				for (int32 i = 0; i < M.Where_.Num(); ++i)
				{
					if (M.Where_[i].GetLocation().Z < -90000.) continue; // parked, not drawn
					FOne One; One.At = M.Where_[i].GetLocation(); One.Size = M.Where_[i].GetScale3D();
					for (int32 n = 0; n < N; ++n) One.Numbers.Add(M.PerInstanceSMCustomData.IsValidIndex(i * N + n) ? M.PerInstanceSMCustomData[i * N + n] : -12345.f);
					List.Add(MoveTemp(One)); ++Drawn[bFast];
				}
			});
			Expect(Drawn[0] >= 60, std::string("crowd both ways, ") + When + ": the slow way drew only " + std::to_string(Drawn[0]) + " models, so this test checks nothing");
			Expect(Drawn[0] == Drawn[1], std::string("crowd both ways, ") + When + ": the slow way drew " + std::to_string(Drawn[0]) + " models and the fast way " + std::to_string(Drawn[1]));
			int32 Told = 0;
			for (const TPair<int32, TArray<FOne>>& Slow : Seen[0])
			{
				TArray<FOne> Fast = Seen[1].FindRef(Slow.Key);
				if (Fast.Num() != Slow.Value.Num() && Told++ < 6) Expect(false, std::string("crowd both ways, ") + When + ": pool " + std::to_string(Slow.Key) + " holds " + std::to_string(Slow.Value.Num()) + " the slow way and " + std::to_string(Fast.Num()) + " the fast way");
				for (const FOne& One : Slow.Value)
				{
					// The same surfer is the one at the same place. Among several at one place, the one whose numbers fit best.
					int32 Pick = INDEX_NONE, Number = INDEX_NONE; float Off = BIG_NUMBER;
					for (int32 f = 0; f < Fast.Num(); ++f)
					{
						if (FVector::DistSquared(Fast[f].At, One.At) > 1. || !Fast[f].Size.Equals(One.Size, 0.001) || Fast[f].Numbers.Num() != One.Numbers.Num()) continue;
						float Worst = 0.f; int32 Which = INDEX_NONE;
						for (int32 n = 0; n < One.Numbers.Num(); ++n) if (const float D = FMath::Abs(Fast[f].Numbers[n] - One.Numbers[n]); D > Worst) { Worst = D; Which = n; }
						if (Worst < Off) { Off = Worst; Pick = f; Number = Which; }
					}
					if (Pick == INDEX_NONE) { if (Told++ < 6) Expect(false, std::string("crowd both ways, ") + When + ": pool " + std::to_string(Slow.Key) + " has a model the slow way that the fast way draws elsewhere, in another size or not at all"); continue; }
					if (Off > 0.002f && Told++ < 6)
						Expect(false, std::string("crowd both ways, ") + When + ": pool " + std::to_string(Slow.Key) + ", number " + std::to_string(Number + 1) + " of " + std::to_string(One.Numbers.Num())
							+ " is " + std::to_string(One.Numbers[Number]) + " the slow way and " + std::to_string(Fast[Pick].Numbers[Number]) + " the fast way");
					Fast.RemoveAtSwap(Pick);
				}
			}
		};

		Compare("walking");
		// Draw the same poses through each dispatch path. The harness runs workers synchronously.
		{
			const TGuardValue<FCrowdWorkers> RestorePlan(Crowd->Workers, FCrowdWorkers{});
			Crowd->Workers.BeginFrame(true, .007f, .007);
			Crowd->Workers.BeginFrame(true, .007f, .007);
			for (const int32 Helpers : { 3, 1, 0 })
			{
				const TGuardValue<int32> RestoreDraw(FCrowdWorkers::Draw, Helpers);
				Compare("walking with a worker limit");
			}
		}
		// Frozen, soaked, hit, knocked over and held: every number gets a value that isn't its usual one.
		int32 i = 0;
		Crowd->Near(FVector2f(Here.X, Here.Y), 100000.f, [&](FSurfer& S)
		{
			if (!Ids.Contains(S.Id)) return;
			switch (i++ % 6)
			{
			case 0: Crowd->Stop(S, 3.f, true, INDEX_NONE, true); break;
			case 1: Crowd->Chill(S, 0.5f, 3.f); S.WetUntil = 1.e9; break;
			case 2: Crowd->Hurt(S, 1.f, { INDEX_NONE, "SquirtGun" }); break;
			case 3: Crowd->KnockDown(S, FVector(300, 0, 600)); break;
			case 4: Crowd->Hold(S, 3.f, ESurferClip::Stuffed, true); break;
			default: break;
			}
		});
		Compare("right after they were frozen, soaked, hit, knocked over and stuffed");
		StepWorld(World, 0.4f);
		Compare("0.4 s later");
		StepWorld(World, 1.5f);
		Compare("1.9 s later");

		// Agreement alone would let both paths paint eyes on the shirt. Isolate one frozen
		// teammate and inspect the numbers copied into the body and accessory meshes.
		Crowd->Clear();
		FSurfer& Team = Crowd->Spawn("Surfer", Road, Along, 0.f, 1.f, 1.f);
		const FViewCull& Camera = FViewCull::Current(World);
		Team.Pos = Team.Was = Camera.Eye + Camera.Forward * 800.;
		Team.Kit = 1;
		Team.FrozenUntil = Crowd->Clock() + 3.;
		Team.Clip = ESurferClip::Stuffed;
		const auto& Basic = Crowd->Kinds[0];
		if (!Basic.Looks.IsValidIndex(Team.Model)) { Expect(false, "the frozen teammate has no model"); return; }
		const auto& Body = Basic.Looks[Team.Model].Pools;
		bool SawBody[2] = {}, SawShirt[2] = {};
		Crowd->DrawBothWays(1.f / 60.f, [&](bool bFast, int32, const FInstancePool& Pool)
		{
			if (!Pool.Mesh || Pool.Mesh->NumCustomDataFloats != 9) return;
			const auto& Mesh = *Pool.Mesh;
			for (int32 j = 0; j < Mesh.Where_.Num(); ++j)
			{
				if (Mesh.Where_[j].GetLocation().Z < -90000.) continue;
				const bool bBody = &Pool == &Body[0] || &Pool == &Body[1];
				const int32 Slot = j * 9 + 7;
				Expect(Mesh.PerInstanceSMCustomData.IsValidIndex(Slot) && Mesh.PerInstanceSMCustomData[Slot] == (bBody ? 1.f : 0.f),
					std::string(bFast ? "fast" : "slow") + (bBody ? " frozen body needs face 1" : " gear must receive face 0"));
				SawBody[bFast] |= bBody;
				if (&Pool == &Basic.Kit[0] || &Pool == &Basic.Kit[1]) SawShirt[bFast] = true;
			}
		});
		Expect(SawBody[0] && SawBody[1] && SawShirt[0] && SawShirt[1], "both draws must include the frozen body and its team shirt");
	}

	static void TestMovingPropAtEdge()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 78, "moving_prop_edge");
		if (!Round) { Expect(false, "opened Coast for the moving prop"); return; }
		const TGuardValue<bool> Cull(FViewCull::bPropCull, true), Fast(FPropArt::bFastPath, true);
		const TGuardValue<bool> Boxes(FMoveBoxes::bOn, false);
		UStaticMesh* Model = NewObject<UStaticMesh>(nullptr, FName("TestFallingProp"));
		FMoveBoxes::Rows().Add(Model->GetFName(), FMoveBoxes::FRow{ Model->GetBoundingBox(), FBox(FVector(-50.), FVector(50., 50., 4500.)) });
		FViewCull View;
		View.bValid = true;
		FPropArt Art;
		Art.Owner = Round;
		Art.FrameView = &View;
		auto& Piece = Art.Pieces.FindOrAdd("Falling");
		Piece.bAsked = true;
		Piece.Pool.Mesh = FInstancePool::Make(Round, Model, 4, false);
		Piece.Pool.Begin();
		// The landing point is 40 metres below the camera. The falling model crosses its view.
		const FTransform At(FVector(1000., 0., -4000.));
		Art.Put("Falling", At);
		Expect(Piece.Pool.Num() == 0, "the resting model is outside the picture");
		FMoveBoxes::bOn = true;
		Art.Put("Falling", At);
		Expect(Piece.Pool.Num() == 1, "the animated prop reaches the renderer even with its pivot off screen");
		FMoveBoxes::Rows().Remove(Model->GetFName());
		Art.End();
	}

	// ================================================================ "Your gamepad is gone": any button

	/**
	 * The message says: plug it back in and press any button. Only A and B did anything, and whoever pressed another one
	 * sat in front of a game that didn't answer.
	 */
	static void TestAnyButtonAfterTheGamepadWasGone()
	{
		const std::string Dir = FreshDir("pad_gone");
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* World = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Seed=1 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 1);
		for (TActorIterator<AActor> It(World); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		Expect(PC && PC->GetRound(), "gamepad gone: the level has no controller with a round");
		if (!PC || !PC->GetRound()) return;
		ARoundGame* Round = PC->GetRound();
		// What BeginPlay does for a person. A test's round comes without the menus.
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menus = PC->Menu();
		Menus->Round = Round;
		FSlateApplication::bInitialized_ = true;
		FSlateApplication::bActive_ = true;
		FRoundSetup S;
		S.Map = "Coast"; S.Difficulty = "Easy"; S.Car = "Buggy"; S.Driver = "NanaNitro";
		S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		Round->UseSetup(S);
		Round->Mood = 0;
		Round->Restart();
		Menus->Open(EMenu::None);
		StepWorld(World, 0.5f);

		FInputKeyEventArgs Gas = FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightTrigger, IE_Pressed, 1.f);
		Gas.InputDevice = FInputDeviceId{ 1 };
		PC->InputKey(Gas);
		FInputKeyEventArgs Spare = FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_LeftX, IE_Axis, .08f);
		Spare.InputDevice = FInputDeviceId{ 2 };
		PC->InputKey(Spare);
		Expect(PC->UsingGamepad() && PC->Held.UsingPad(Gas.InputDevice) && !PC->Held.UsingPad(Spare.InputDevice), "gamepad gone: drift from a spare pad stole the driver's place");
		Expect(PC->Held.Down.Contains(Gas.Key), "gamepad gone: gas must be down before the disconnect");
		PC->PauseForPad();
		Expect(PC->Held.Down.IsEmpty(), "gamepad gone: a trigger with no release would drive after resuming");
		Expect(Menus->Current() == EMenu::Pause && Menus->bAsking, "gamepad gone: the message didn't come");
		// The keyboard's other keys stay what they were: only Enter, Space and Esc answer.
		Menus->Press(EKeys::K, false);
		Expect(Menus->bAsking, "gamepad gone: a key that means nothing answered the message");
		// X is neither yes nor back, and it is a button.
		Menus->Press(EKeys::Gamepad_FaceButton_Left, false);
		Expect(!Menus->bAsking && !Menus->IsOpen(), "gamepad gone: the message says any button, and X did nothing");

		for (const FKey& Direction : { EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right })
		{
			Menus->PauseGame(true);
			Menus->Press(Direction, true);
			Expect(Menus->bAsking, "gamepad gone: a held direction resumed play");
			Menus->Press(Direction, false);
			Expect(!Menus->bAsking && !Menus->IsOpen(), "gamepad gone: a D-pad press did not resume play");
		}

		// Every other question still wants a real answer.
		Menus->PauseGame();
		SMenuScreens::FAsk Q;
		Q.Title = TEXT("Sure?"); Q.Yes = TEXT("Yes"); Q.No = TEXT("No");
		Menus->Ask(MoveTemp(Q));
		Menus->Press(EKeys::Gamepad_FaceButton_Left, false);
		Expect(Menus->bAsking, "gamepad gone: X answered a question that has nothing to do with it");
	}

	// ================================================================ what is still held from driving when a page opens

	/**
	 * The result opens by itself, 1.6 seconds after the round, and a chest or the pause can come in the middle of a bend. Whoever still steers then
	 * walked the duck off "Try again" with the stick or a held key, and B, which is drifting, led from a result nobody had seen yet to the main menu.
	 */
	static void TestHeldFromDrivingLeavesTheDuck()
	{
		const std::string Dir = FreshDir("held_keys");
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* World = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Seed=1 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 1);
		for (TActorIterator<AActor> It(World); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		Expect(PC && PC->GetRound(), "held keys: the level has no controller with a round");
		if (!PC || !PC->GetRound()) return;
		ARoundGame* Round = PC->GetRound();
		// What BeginPlay does for a person. A test's round comes without the menus.
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menus = PC->Menu();
		Menus->Round = Round;
		FSlateApplication::bInitialized_ = true;
		FSlateApplication::bActive_ = true;
		FRoundSetup S;
		S.Map = "Coast"; S.Difficulty = "Easy"; S.Car = "Buggy"; S.Driver = "NanaNitro";
		S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		Round->UseSetup(S);
		Round->Mood = 0;
		Round->Restart();
		Menus->Open(EMenu::None);
		StepWorld(World, 0.5f);
		Expect(!Menus->IsOpen(), "held keys: the round doesn't run");

		// Nobody paints here, so the test puts up the two buttons itself: the duck on the left one.
		const auto TwoButtons = [&]
		{
			Sign::FSpot A, B;
			A.Id = "First"; A.At = { 100, 500 }; A.Size = { 200, 90 };
			B.Id = "Second"; B.At = { 400, 500 }; B.Size = { 200, 90 };
			Menus->Spots.All = { A, B };
			Menus->Spots.Current = "First";
		};
		const auto DuckOn = [&](const char* Id) { return Menus->Spots.Current == FName(Id); };

		// The stick is still over to the right when the page opens.
		Menus->PauseGame();
		Expect(Menus->Current() == EMenu::Pause, "held keys: the pause page didn't open");
		TwoButtons();
		PC->Down_.Add(EKeys::Gamepad_LeftX, 1.f);
		StepWorld(World, 1.f);
		Expect(DuckOn("First"), "held keys: the stick was held since driving, and it walked the duck");
		// Let go and push again: that is meant.
		PC->Down_.Add(EKeys::Gamepad_LeftX, 0.f);
		StepWorld(World, 0.1f);
		PC->Down_.Add(EKeys::Gamepad_LeftX, 1.f);
		StepWorld(World, 0.1f);
		Expect(DuckOn("Second"), "held keys: after letting go, the stick must move the duck");
		PC->Down_.Add(EKeys::Gamepad_LeftX, 0.f);
		StepWorld(World, 0.1f);

		// The same with a key: D was down since the round, and the keyboard repeats it.
		Menus->Open(EMenu::Pause);
		TwoButtons();
		Menus->Press(EKeys::D, true);
		Expect(DuckOn("First"), "held keys: a steering key held since driving repeated, and it walked the duck");
		Menus->Press(EKeys::D, false);
		Expect(DuckOn("Second"), "held keys: a fresh press must move the duck");
		Menus->Spots.Current = "First";
		Menus->Press(EKeys::D, true);
		Expect(DuckOn("Second"), "held keys: a key pressed on this page must still repeat");

		// The result, before its buttons are there: B is still drifting.
		Menus->Open(EMenu::Result);
		Menus->Page = EMenu::Result; // a fresh profile would meet a new driver first
		Menus->PageAt = Menus->Now;
		Menus->Press(EKeys::Gamepad_FaceButton_Right, false);
		Expect(Menus->Current() == EMenu::Result, "held keys: B led away from a result that had no buttons yet");
		// They're there after half a second. Somebody still boosting, or throwing with the mouse, must not skip a result they haven't seen.
		int32 Pressed = 0;
		TwoButtons();
		for (Sign::FSpot& Spot : Menus->Spots.All) Spot.Act = [&Pressed] { ++Pressed; };
		Menus->MouseAt = { 200, 545 };
		Menus->Now += 0.9;
		for (const FKey& K : { EKeys::Gamepad_FaceButton_Bottom, EKeys::Enter, EKeys::SpaceBar, EKeys::One, EKeys::Two, EKeys::LeftMouseButton, EKeys::Gamepad_FaceButton_Right, EKeys::Escape }) Menus->Press(K, false);
		Expect(Pressed == 0 && Menus->Current() == EMenu::Result, "held keys: the result took a press before its 0.95 seconds were over");
		Menus->Now += 0.1;
		for (const FKey& K : { EKeys::Gamepad_FaceButton_Bottom, EKeys::LeftMouseButton }) Menus->Press(K, false);
		Expect(Pressed == 2, "held keys: after its 0.95 seconds the result must take a press");
		Menus->Press(EKeys::Gamepad_FaceButton_Right, false);
		Expect(Menus->Current() == EMenu::Title, "held keys: with its buttons there, B must lead from the result to the main menu");
	}

	// ================================================================ forked runner

	static void TestReportDuringRacePause()
	{
		const std::string Dir = FreshDir("race_report");
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* World = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 1);
		// Only the race controller and a viewport are needed. The risk tests share Coast, so supply the countdown directly.
		ARaceController* PC = World->SpawnActor<ARaceController>();
		World->Player_ = PC;
		World->GameViewport_ = NewObject<UGameViewportClient>(World);
		PC->SetPause(false);
		const auto Report = [World]
		{
			FProblems::Press(World);
			FProblems::Tick(World, .3f);
			Expect(World->IsPaused(), "race report: F3 did not pause play");
		};

		Report();
		PC->PauseForWindow(TEXT("lost the front"));
		FProblems::Finish(World, false);
		Expect(PC->IsStopped() && World->IsPaused(), "race report: the race ran behind its pause menu");
		PC->Stop(false);

		PC->Resume = 1.f;
		PC->SetPause(true);
		Report();
		FProblems::Finish(World, false);
		Expect(World->IsPaused(), "race report: finishing the report skipped the countdown");

		Report();
		PC->Resume = 0.f;
		PC->SetPause(false);
		FProblems::Tick(World, .1f);
		Expect(World->IsPaused(), "race report: the countdown let the race run while typing");
		FProblems::Finish(World, false);
		Expect(!World->IsPaused(), "race report: the race stayed frozen after the countdown and report ended");
	}

	// ================================================================ a window that was away before the level began

	/**
	 * Somebody picks a map and looks at another program while it loads. The window only tells when it goes away, and that was before this level
	 * and its controller were there, so nobody heard of it: the round began, and the waves came by themselves, with nobody at the wheel.
	 */
	static void TestWindowAwayBeforeTheLevel()
	{
		// What the game writes into its log while something runs. The PC's tests of Alt+Tab only have that.
		const auto LogOf = [](const std::function<void()>& Do)
		{
			std::FILE* Into = std::tmpfile();
			std::fflush(stderr);
			const int Was = dup(2);
			dup2(fileno(Into), 2);
			const ELogVerbosity::Type Level = GLogLevel;
			GLogLevel = ELogVerbosity::Display;
			Do();
			GLogLevel = Level;
			std::fflush(stderr);
			dup2(Was, 2); close(Was);
			std::rewind(Into);
			std::string Text; char Part[4096];
			for (size_t N; (N = std::fread(Part, 1, sizeof Part, Into)) > 0;) Text.append(Part, N);
			std::fclose(Into);
			return Text;
		};
		const std::string Dir = FreshDir("window_away");
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* World = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Seed=1 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 1);
		for (TActorIterator<AActor> It(World); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		Expect(PC && PC->GetRound(), "window away: the level has no controller with a round");
		if (!PC || !PC->GetRound()) return;
		ARoundGame* Round = PC->GetRound();
		// What BeginPlay does for a person: the menus, and listening to the window. A test's round comes without both, and the harness plays unattended.
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menus = PC->Menu();
		Menus->Round = Round; // the menus look this up when Slate ticks them, and nobody does that here
		PC->bWatchesWindow = true;
		FSlateApplication::bInitialized_ = true;

		const auto Start = [&]
		{
			FRoundSetup S;
			S.Map = "Coast"; S.Difficulty = "Easy"; S.Car = "Buggy"; S.Driver = "NanaNitro";
			S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
			Round->UseSetup(S);
			Round->Mood = 0;
			Round->Restart();
			Menus->Open(EMenu::None);
		};

		// Somebody is looking: the round runs.
		FSlateApplication::bActive_ = true;
		Start();
		StepWorld(World, 0.5f);
		Expect(!Menus->IsOpen() && !World->IsPaused(), "window away: with the window in front, the round must run");

		// The window was gone before this round began, and no message about it ever comes.
		FSlateApplication::bActive_ = false;
		const std::string Loading = LogOf([&] { Start(); StepWorld(World, 0.5f); });
		const size_t Told = Loading.find("Round paused: the window was away while loading");
		Expect(Told != std::string::npos && Loading.find("Round paused", Told + 1) == std::string::npos, "window away: the log has to say once why the round paused");
		Expect(Menus->Current() == EMenu::Pause, "window away: the round started without anybody looking, and nothing paused it");
		Expect(World->IsPaused(), "window away: the world keeps running behind the pause page");
		const int32 WaveThen = Round->Wave();
		StepWorld(World, 40.f);
		Expect(Round->Wave() == WaveThen && Round->GetPhase() != ERoundPhase::Fighting, "window away: a wave came while nobody was there");

		// Back again: the page stays until the player says so, and then the round goes on.
		FSlateApplication::bActive_ = true;
		StepWorld(World, 0.5f);
		Expect(Menus->Current() == EMenu::Pause, "window away: coming back must not close the pause page by itself");
		Menus->Resume();
		StepWorld(World, 0.5f);
		Expect(!Menus->IsOpen() && !World->IsPaused(), "window away: the round doesn't go on after Keep driving");

		// The window goes away in the middle of the round, which the game hears of. A second message on the pause page isn't another pause.
		Expect(!PC->Held.CheckSleep(50000) && !PC->Held.CheckSleep(50015) && PC->Held.CheckSleep(56000) && !PC->Held.CheckSleep(56000), "sleep: only a new sleep interval should pause");
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W, IE_Pressed, 1.f));
		Expect(PC->Held.Down.Contains(EKeys::W), "window away: gas was not held before switching apps");
		const std::string Front = LogOf([&] { PC->PauseForWindow(TEXT("lost the front")); PC->PauseForWindow(TEXT("lost the front")); });
		Expect(PC->Held.Down.IsEmpty(), "window away: losing focus did not release the gas");
		FSlateApplication::bActive_ = false;
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::W, IE_Pressed, 1.f));
		PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Escape, IE_Pressed, 1.f));
		Expect(PC->Held.Down.IsEmpty() && Menus->Current() == EMenu::Pause, "window away: background keys drove or resumed play");
		FSlateApplication::bActive_ = true;
		const size_t Once = Front.find("Round paused: the window lost the front");
		Expect(Menus->Current() == EMenu::Pause && Once != std::string::npos && Front.find("Round paused", Once + 1) == std::string::npos, "window away: the log has to say once that the window lost the front");
	}


	// ================================================================ a driving key the player moved to H

	/**
	 * H shows and hides the controls in a round. Somebody who gives H to boost, or to anything else, pressed it for that:
	 * the round kept the key for the controls and the car never heard of it.
	 */
	/**
	 * Every action on every key that also means something on a page. A page only ever sees its own meaning, Esc or B leads out, and no press counts twice.
	 * Nobody paints here, so the test puts up the things to choose itself.
	 */
	static void TestPageKeysWin()
	{
		const std::string Dir = FreshDir("page_keys");
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* World = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Seed=1 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 1);
		for (TActorIterator<AActor> It(World); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		ARoundGame* Round = PC ? PC->GetRound() : nullptr;
		Expect(Round && PC->Panel, "page keys: the level has no controller with a round and its signs");
		if (!Round || !PC->Panel) return;
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens& Menus = *PC->Menus;
		Menus.Round = Round;
		SRoundScreens& Signs = *PC->Panel;
		Signs.Owner = PC; Signs.Round = Round;
		FSlateApplication::bInitialized_ = true;
		FSlateApplication::bActive_ = true;
		FRoundSetup Setup;
		Setup.Map = "Coast"; Setup.Difficulty = "Easy"; Setup.Car = "Buggy"; Setup.Driver = "NanaNitro";
		Setup.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		Round->UseSetup(Setup);
		Round->Mood = 0;
		Round->Restart();
		Menus.Open(EMenu::None);
		StepWorld(World, .5f);
		FGameSettings& Set = FGameSettings::Get();
		Set.Set("count", 0, World, false); // no countdown after a pause, so the next press counts right away

		int Chosen = 0;
		const auto Send = [&](const FKey& K, EInputEvent What) { PC->InputKey(FInputKeyEventArgs::CreateSimulated(K, What, What == IE_Released ? 0.f : 1.f)); };
		const auto Tap = [&](const FKey& K) { Send(K, IE_Pressed); Send(K, IE_Released); };
		const auto Things = [&](Sign::FSpots& Spots, TFunction<void()> Act)
		{
			Sign::FSpot A, B;
			A.Id = "First"; A.At = { 400, 400 }; A.Size = { 100, 100 }; A.Act = [&Chosen, Act] { ++Chosen; if (Act) Act(); };
			B = A; B.Id = "Second"; B.At = { 700, 400 };
			Spots.All = { A, B }; Spots.Current = "First";
		};
		const auto Drives = [&] { return !Round->IsBuilding() && !Menus.IsOpen(); };
		int Tried = 0;
		const TArray<FKey> Pc = { EKeys::Enter, EKeys::SpaceBar, EKeys::Escape, EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right, EKeys::Tab, EKeys::One, EKeys::W, EKeys::B };
		const TArray<FKey> Pad = { EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Top, EKeys::Gamepad_Special_Right, EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder,
			EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right };
		for (const bool bPad : { false, true }) for (int32 a = 0; a < (int32)EAct::NavUp; ++a) for (const FKey& K : bPad ? Pad : Pc)
		{
			const EAct A = (EAct)a;
			// What the settings page refuses can't happen: the pause key belongs to pausing, and a race has buttons of its own.
			const EAct Had = Set.Holder(K, bPad);
			if (FGameSettings::IsFixed(A, bPad) || (Had != EAct::Count && FGameSettings::IsFixed(Had, bPad))) continue;
			Set.Reset(TEXT("Buttons"), World);
			Set.Bind(A, bPad, K);
			if (Set.KeyOf(A, bPad) != K) continue;
			++Tried;
			const std::string Who = std::string(TCHAR_TO_UTF8(FGameSettings::NameOf(A))) + " on " + TCHAR_TO_UTF8(*K.ToString()) + ": ";
			const FKey Go = bPad ? EKeys::Gamepad_FaceButton_Bottom : EKeys::Enter, Back = bPad ? EKeys::Gamepad_FaceButton_Right : EKeys::Escape, Stop = bPad ? EKeys::Gamepad_Special_Right : EKeys::Escape, Build = Set.KeyOf(EAct::Build, bPad);
			Expect(Drives(), Who + "the car doesn't drive at the start");
			const float Xp = Round->Xp; const int32 Towers = Round->AllTowers().Num(), Wave = Round->Wave();
			const ERoundPhase Phase = Round->GetPhase();

			// The building view: in, choose once, step, one step back and out.
			const auto Enter = [&]
			{
				Tap(Build);
				Expect(Round->IsBuilding(), Who + "the build key doesn't open the building view");
				Signs.Pick = NAME_None; Signs.Pad = INDEX_NONE; Signs.Chosen = nullptr; Signs.bHeld = Signs.bCentre = Signs.bMouse = false;
				Things(Signs.Spots, nullptr); Chosen = 0;
			};
			Enter();
			Tap(Go);
			Expect(Chosen == 1 && Round->IsBuilding() && !Menus.IsOpen(), Who + "choosing in the building view does something else or happens twice");
			if (FGameSettings::IsPageKey(K) && K != Go && K != Back && K != Stop)
			{
				Things(Signs.Spots, nullptr); Chosen = 0;
				Tap(K);
				Expect(Round->IsBuilding() && !Menus.IsOpen(), Who + "a key of the page leads out of the building view");
			}
			const Sign::FKeyName Out = Set.HintOnPage(EAct::Build, { TEXT("Esc"), TEXT("B") });
			Expect(FString(Out.Key) != TEXT("Enter") && FString(Out.Pad) != TEXT("A"), Who + "the way out has the same key as choosing");
			Signs.Pick = NAME_None; Signs.Pad = INDEX_NONE; Signs.bHeld = false; // a number may have picked a tower
			Tap(Back);
			Expect(Drives(), Who + "going back doesn't lead from the building view to driving");
			// The way out that the sign names
			Enter();
			Tap(!bPad && FGameSettings::IsPageKey(Build) ? Back : bPad ? Back : Build);
			Expect(Drives(), Who + "the key on the sign doesn't lead out");

			// Pausing, and driving on with the choosing key held down.
			Tap(Stop);
			Expect(Menus.Current() == EMenu::Pause, Who + "the pause page doesn't open");
			Things(Menus.Spots, [&Menus] { Menus.Resume(); }); Chosen = 0;
			Send(Go, IE_Pressed);
			Expect(Chosen == 1 && Drives(), Who + "driving on from the pause page leads somewhere else");
			Expect(!PC->IsInputKeyDown(Go), Who + "the press that closed the page counts while driving before it repeats");
			// Held for longer, it drives if driving is what it does. Anything that happens once waits for a fresh press.
			const EAct Does = Set.Holder(Go, bPad);
			const bool bGoDrives = Does == EAct::Go || Does == EAct::Brake || Does == EAct::Left || Does == EAct::Right || Does == EAct::Boost || Does == EAct::Drift;
			Send(Go, IE_Repeat);
			Expect(Drives() && PC->IsInputKeyDown(Go) == bGoDrives, Who + (bGoDrives ? "held after choosing, the key doesn't drive" : "the press that closed the page counts again while driving"));
			Send(Go, IE_Released);

			// Any key of the page on the pause page: it may choose or step, and never builds.
			if (FGameSettings::IsPageKey(K) && K != Stop && K != Back)
			{
				Tap(Stop);
				Things(Menus.Spots, nullptr); Chosen = 0;
				Tap(K);
				Expect(!Round->IsBuilding() && Menus.Current() == EMenu::Pause && Chosen <= 1, Who + "on the pause page the key does its driving action");
				Tap(Back);
				Expect(Drives(), Who + "going back doesn't lead from the pause page to driving");
			}

			// Leaving: the question takes one press, no leads back to the page, and yes happens once.
			Tap(Stop);
			int Left = 0;
			const auto Question = [&]
			{
				SMenuScreens::FAsk Q;
				Q.Title = TEXT("Leave?"); Q.Yes = TEXT("Yes"); Q.No = TEXT("No"); Q.OnYes = [&Left] { ++Left; };
				Menus.Ask(MoveTemp(Q));
				Things(Menus.Spots, [&Menus] { Menus.Answer(true); });
			};
			Question();
			Tap(Back);
			Expect(!Menus.bAsking && Menus.Current() == EMenu::Pause && !Left, Who + "back in a question doesn't lead to the page behind it");
			Question(); Chosen = 0;
			Tap(Go);
			Expect(Left == 1 && Chosen == 1 && !Menus.bAsking && Menus.Current() == EMenu::Pause && !Round->IsBuilding(), Who + "yes in a question does something else or happens twice");
			Tap(Back);
			Expect(Drives(), Who + "after the question there is no way back to driving");
			Expect(Round->Xp == Xp && Round->AllTowers().Num() == Towers && Round->Wave() == Wave && Round->GetPhase() == Phase, Who + "a press on a page cost XP, built something or started a wave");
			// One mistake would only repeat itself from here on.
			if (!Failures.empty()) break;
		}
		// What is still held when a page closes: driving goes on at once, and whatever happens only once waits until the key was let go.
		const auto Frame = [&] { StepWorld(World, 1.f / 60.f); };
		struct FHold { FKey K; bool bDrives; const char* What; };
		for (const bool bBuildView : { false, true }) for (const FHold& Hold : { FHold{ EKeys::W, true, "gas" }, FHold{ EKeys::D, true, "steering" }, FHold{ EKeys::LeftShift, true, "boost" }, FHold{ EKeys::Up, true, "gas on the arrow" }, FHold{ EKeys::Gamepad_FaceButton_Left, true, "drifting on X" },
			FHold{ EKeys::R, false, "back on track" }, FHold{ EKeys::F, false, "the trick" }, FHold{ EKeys::Q, false, "a throw" } }) for (const bool bBefore : { false, true })
		{
			if (!Failures.empty()) break;
			Set.Reset(TEXT("Buttons"), World);
			if (Hold.K == EKeys::Gamepad_FaceButton_Left) Set.Bind(EAct::Behind, true, EKeys::Gamepad_DPad_Right); // X drifts once nothing else has it
			const std::string Who = std::string(Hold.What) + (bBefore ? " held since before " : " pressed on ") + (bBuildView ? "the building view: " : "the pause page: ");
			if (bBefore && !Hold.bDrives) continue; // pressing those while driving does something, as it should
			if (bBefore) Send(Hold.K, IE_Pressed);
			if (bBuildView) Round->SetBuilding(true); else Menus.PauseGame();
			Frame();
			Expect(!Drives(), Who + "the page doesn't open");
			if (!bBefore) Send(Hold.K, IE_Pressed);
			Signs.Chosen = nullptr; Signs.Pick = NAME_None; Signs.Pad = INDEX_NONE; Signs.bHeld = false;
			if (bBuildView) Round->SetBuilding(false); else Menus.Resume(); // a click with the mouse
			Frame();
			Expect(Drives(), Who + "the page doesn't close");
			// What the car is asked for counts, and not what the engine calls down: in Unreal a flush may come a frame after the page has gone.
			const auto Asks = [&] { const FBuggyInput In = Round->Car()->GetInput(); return Hold.K == EKeys::W || Hold.K == EKeys::Up ? In.Throttle > .9f : Hold.K == EKeys::D ? In.Steer > .9f : Hold.K == EKeys::LeftShift ? In.bBoost : Hold.K == EKeys::Gamepad_FaceButton_Left ? In.bDrift : false; };
			const auto Idle = [&] { const FBuggyInput In = Round->Car()->GetInput(); return In.Throttle == 0.f && In.Steer == 0.f && !In.bBoost && !In.bDrift; };
			Expect(Hold.bDrives ? Asks() : Idle(), Who + (Hold.bDrives ? "the car doesn't get it at once" : "it counts although it was never let go"));
			PC->FlushPressedKeys();
			for (int i = 0; i < 10; ++i) Frame();
			Expect(Hold.bDrives ? Asks() : Idle(), Who + "a few frames and a late flush change that");
			if (Hold.K == EKeys::D)
			{
				// A stick or another key goes first and is never added to it.
				Round->Car()->Wanted.Steer = -.4f;
				Expect(Round->Car()->GetInput().Steer == -.4f, Who + "it adds to the stick");
				Round->Car()->Wanted.Steer = 0.f;
				// Nobody says it any more, like after a change of cars.
				GFrameCounter += 5;
				Expect(Idle(), Who + "it goes on although nobody says so any more");
				Frame();
				Expect(Asks(), Who + "it doesn't come back");
			}
			if (Hold.K == EKeys::LeftShift)
			{
				FGameSettings::Live.bBoostToggle = true;
				Frame();
				Expect(Idle(), Who + "boost with \"press once\" gets a press that nobody made");
				FGameSettings::Live.bBoostToggle = false;
				Frame();
			}
			Send(Hold.K, IE_Repeat);
			Frame();
			Expect(Hold.bDrives ? Asks() : Idle() && !PC->IsInputKeyDown(Hold.K), Who + "a repeat changes that");
			Send(Hold.K, IE_Released);
			Frame();
			Expect(Idle() && !PC->IsInputKeyDown(Hold.K), Who + "the key gets stuck");
		}
		// Enter boosts here. The tap that closes a page doesn't, and holding on to it does.
		if (Failures.empty())
		{
			Set.Reset(TEXT("Buttons"), World);
			Set.Bind(EAct::Boost, false, EKeys::Enter);
			Menus.PauseGame();
			Frame();
			Things(Menus.Spots, [&Menus] { Menus.Resume(); });
			Send(EKeys::Enter, IE_Pressed);
			Frame();
			Expect(Drives() && !Round->Car()->GetInput().bBoost, "page keys: the tap that closes the page boosts");
			Send(EKeys::Enter, IE_Repeat);
			Frame();
			Expect(Round->Car()->GetInput().bBoost, "page keys: boost on Enter doesn't come although it is held");
			Send(EKeys::Enter, IE_Released);
			Frame();
			Expect(!Round->Car()->GetInput().bBoost, "page keys: boost on Enter gets stuck");
		}
		// Enter chooses and stays down. Whether it builds or sends the wave while driving, it does neither before it was let go.
		for (const EAct A : { EAct::Build, EAct::Wave })
		{
			if (!Failures.empty()) break;
			Set.Reset(TEXT("Buttons"), World);
			Set.Bind(A, false, EKeys::Enter);
			const ERoundPhase Phase = Round->GetPhase(); const int32 Wave = Round->Wave();
			Menus.PauseGame();
			Frame();
			Things(Menus.Spots, [&Menus] { Menus.Resume(); });
			Send(EKeys::Enter, IE_Pressed);
			for (int i = 0; i < 5; ++i) { Frame(); Send(EKeys::Enter, IE_Repeat); }
			Expect(Drives() && Round->GetPhase() == Phase && Round->Wave() == Wave, "page keys: Enter still held after choosing builds or starts a wave");
			Send(EKeys::Enter, IE_Released);
			Send(EKeys::Enter, IE_Pressed); Send(EKeys::Enter, IE_Released);
			Expect(A == EAct::Build ? Round->IsBuilding() : Round->GetPhase() != Phase || Round->Wave() != Wave || !Round->CanStartWave(), "page keys: a fresh press on Enter does nothing");
			if (Round->IsBuilding()) Round->SetBuilding(false);
			Frame();
		}
		std::printf("    page keys: %d actions on keys tried\n", Tried);
		Expect(Tried > 150, "page keys: too few were tried");
		Set.Reset(TEXT("Buttons"), World);
	}

	static void TestKeyMovedToHStillDrives()
	{
		const std::string Dir = FreshDir("h_key");
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* World = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Seed=1 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 1);
		for (TActorIterator<AActor> It(World); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		Expect(PC && PC->GetRound() && PC->Panel, "H key: the level has no controller with a round and its signs");
		if (!PC || !PC->GetRound() || !PC->Panel) return;
		StepWorld(World, 0.5f);
		// A press that reaches the engine is down there afterwards. One the round keeps for itself never gets that far.
		const auto ReachesTheCar = [&](const FKey& K)
		{
			PC->FlushPressedKeys();
			PC->InputKey(FInputKeyEventArgs::CreateSimulated(K, IE_Pressed, 1.f));
			return PC->IsInputKeyDown(K);
		};

		// As the game comes: H belongs to the controls.
		Expect(FGameSettings::Get().Holder(EKeys::H, false) == EAct::Help, "H key: controls should own H by default");
		SRoundScreens& Signs = *PC->Panel;
		Signs.Owner = PC; // the small engine makes the signs without their Construct. Without an owner their Tick finds no round and does nothing
		const auto Press = [&] { return !ReachesTheCar(EKeys::H); };
		const auto Fresh = [&](int32 AllSigns) { FGameSettings::Get().Set("signs", AllSigns, World, false); Signs.bHelp = true; Signs.bHelpAsked = false; Signs.HelpFade = 1.f; };
		// Few signs start with the first keys only. H brings all of them, the next H hides them, and the one after that brings them back.
		Fresh(0);
		Expect(FCalmScreen::IsOn(), "H key: few signs are on");
		Expect(Press() && Signs.bHelp && Signs.bHelpAsked, "H key: with few signs, the first H must show all keys");
		Expect(Press() && !Signs.bHelp, "H key: with few signs, the second H must hide the controls");
		Expect(Press() && Signs.bHelp && Signs.bHelpAsked, "H key: with few signs, the third H must show all keys again");
		// With all signs every key is there from the start, so the first H hides them.
		Fresh(1);
		Expect(!FCalmScreen::IsOn(), "H key: all signs are on");
		Expect(Press() && !Signs.bHelp, "H key: with all signs, the first H must hide the controls");
		Expect(Press() && Signs.bHelp && Signs.bHelpAsked, "H key: with all signs, the second H must show them again");
		// Nobody asked: a few seconds of driving and the controls go by themselves. Whoever asked for them keeps them.
		ABuggyPawn* Car = PC->GetRound()->Car();
		Expect(Car != nullptr, "H key: there is a car");
		if (!Car) return;
		Car->bAutoDrive = true;
		Car->AutoInput = FBuggyInput();
		Car->AutoInput.Throttle = .7f; Car->AutoInput.Steer = .25f; // round in circles, so nothing stops it for long
		StepWorld(World, 1.5f);
		for (const bool bAsked : { false, true })
		{
			Fresh(0);
			if (bAsked) Press();
			float Fast = 0.f;
			for (int i = 0; i < (bAsked ? 100 : 300) && (bAsked || Signs.bHelp); ++i)
			{
				StepWorld(World, .1f);
				Fast = FMath::Max(Fast, float(Car->GetState().Velocity.Size()));
				Car->State.Velocity = FVector(600., 0., 0.); // a wall may stop it, and this is about the signs
				Signs.Tick(FGeometry(), World->GetTimeSeconds(), .1f);
			}
			Expect(bAsked || Fast > 200.f, "H key: the car drives");
			if (PC->GetRound()->GetPhase() == ERoundPhase::Ready) Expect(Signs.bHelp == bAsked, bAsked ? "H key: controls somebody asked for must stay while driving" : "H key: the first controls must go by themselves while driving");
		}
		Car->bAutoDrive = false;
		Fresh(0);

		// Boost moved to H: now it is the car's.
		FGameSettings::Get().Bind(EAct::Boost, false, EKeys::H);
		const bool bShown = Signs.bHelp, bAll = Signs.bHelpAsked;
		Expect(ReachesTheCar(EKeys::H), "H key: boost was moved to H, and the round kept the press for itself");
		Expect(Signs.bHelp == bShown && Signs.bHelpAsked == bAll, "H key: boost on H also showed or hid the controls");
	}

	// ================================================================ special squares

	/** The first free square of a kind on this map. */
	static int32 SquareOf(const ARoundGame& Round, int32 Kind)
	{
		for (int32 i = 0; i < Round.Map().OwnSites; ++i) if (TowerSquares::Of(Round.Map().Sites[i]) == Kind && !Round.TowerAt(i)) return i;
		return INDEX_NONE;
	}

	/** An old square that is only ground now, as far as possible from every special one. */
	static int32 QuietSquare(const ARoundGame& Round, FName Type)
	{
		int32 Best = INDEX_NONE; double Most = 0.;
		for (int32 i = 0; i < Round.Map().OwnSites; ++i)
		{
			const FTowerSite& S = Round.Map().Sites[i];
			if (!TowerSquares::IsQuiet(S) || Round.TowerAt(i) || !Round.CanBuild(i, Type)) continue;
			double Least = 1e12;
			for (int32 k = 0; k < Round.Map().OwnSites; ++k) if (!TowerSquares::IsQuiet(Round.Map().Sites[k])) Least = FMath::Min(Least, FVector::Dist2D(Round.Map().Sites[k].Where, S.Where));
			if (Least > Most) { Most = Least; Best = i; }
		}
		return Best;
	}

	static FSurfer* Somebody(ARoundGame& Round, FName Name)
	{
		for (FSurfer& S : Round.Crowd()->Surfers) if (!S.bDead && S.Info->Name == Name) return &S;
		return nullptr;
	}

	/** What each kind does to a tower and to whom, and that it ends with the switch. */
	static void TestSpecialSquaresGiveSomething()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 501, "squares");
		if (!Round || !Car) return;
		for (int32 Kind = 0; Kind < TowerSquares::Kinds; ++Kind)
		{
			const std::string Name = TCHAR_TO_UTF8(TowerSquares::Name(Kind));
			const int32 At = SquareOf(*Round, Kind), Quiet = QuietSquare(*Round, "WaterCannon");
			Expect(At != INDEX_NONE && Quiet != INDEX_NONE, "squares: the Coast has one for " + Name + " and quiet ground");
			if (At == INDEX_NONE || Quiet == INDEX_NONE) continue;
			ATowerActor* On = Round->Build(At, "WaterCannon"); ATowerActor* Off = Round->Build(Quiet, "WaterCannon");
			Expect(On && Off && On->Squares == 1 << Kind && !Off->Squares, "squares: a tower knows it stands on " + Name);
			if (!On || !Off) continue;
			On->Feed(10.f); Off->Feed(10.f);
			// The buggy helps towers close to it, so that is taken out.
			const float Farther = On->Range() / Off->Range(), Saved = On->Bar / FNewCars::BarSpeed(*Round, *On) / (Off->Bar / FNewCars::BarSpeed(*Round, *Off));
			Expect(FMath::IsNearlyEqual(Farther, Kind == TowerSigns::Far ? 1.25f : 1.f, .001f), "squares: range on " + Name + " is " + std::to_string(Farther));
			Expect(FMath::IsNearlyEqual(Saved, Kind == TowerSquares::Xp ? 1.4f : 1.f, .001f), "squares: XP on " + Name + " is " + std::to_string(Saved));
			FSurfer Who;
			for (const FName Enemy : { FName("Surfer"), FName("TowerBreaker"), FName("KiteSurfer"), FName("BoardGiant") })
			{
				Who.Info = &FGameData::Get().Enemy(Enemy);
				const bool bStrong = Enemy == "TowerBreaker" || Enemy == "BoardGiant", bFlies = Enemy == "KiteSurfer";
				const float Want = Kind == TowerSigns::Strong && bStrong ? 1.35f : Kind == TowerSigns::Flyers && bFlies ? 1.5f : Kind == TowerSigns::Crowds && !bStrong && !bFlies ? 1.25f : 1.f;
				FDamageFrom From; From.Tower = On->Index;
				Expect(FMath::IsNearlyEqual(TowerSquares::Hits(*Round, Who, From), Want, .001f), "squares: " + Name + " against " + TCHAR_TO_UTF8(*Enemy.ToString()));
				From.Tower = Off->Index;
				Expect(TowerSquares::Hits(*Round, Who, From) == 1.f, "squares: quiet ground gives nothing");
			}
			TowerSquares::bOn = false; Round->LinkTowers();
			Expect(!On->Squares && On->Range() == Off->Range(), "squares: the F1 switch ends " + Name);
			TowerSquares::bOn = true; Round->LinkTowers();
			Expect(On->Squares == 1 << Kind, "squares: and brings it back");
			Round->RemoveTower(*On); Round->RemoveTower(*Off); Round->LinkTowers();
		}
	}

	/** The snowflake: whoever a tower on it hits walks slower, and a stronger slow stays. */
	static void TestSlowSquareSlows()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 502, "slow_square");
		if (!Round || !Car) return;
		const int32 At = SquareOf(*Round, TowerSigns::Slow);
		ATowerActor* T = At == INDEX_NONE ? nullptr : Round->Build(At, "LightningTower");
		Expect(T != nullptr, "slow square: a tower stands on it");
		if (!T) return;
		Round->StartWave();
		FSurfer* S = nullptr;
		for (int32 i = 0; i < 300 && !(S = Somebody(*Round, "Surfer")); ++i) StepWorld(World, 0.1f);
		Expect(S != nullptr, "slow square: somebody came");
		if (!S) return;
		S->Health = S->MaxHealth = 1000.f; S->SlowUntil = 0; S->Slow = 0.f;
		const double Clock = Round->Crowd()->Clock();
		FDamageFrom From; From.Tower = T->Index;
		Round->Crowd()->Hurt(*S, 1.f, From);
		Expect(S->Slowed(Clock) > .2f && S->IsSlowed(Clock + 1.4) && !S->IsSlowed(Clock + 1.6), "slow square: a hit slows for 1.5 seconds");
		S->Slow = .5f; S->SlowUntil = Clock + 5.;
		Round->Crowd()->Hurt(*S, 1.f, From);
		Expect(S->Slowed(Clock) == .5f && S->Slowed(Clock + 4.) == .5f, "slow square: a stronger one counts as long as it lasts");
	}

	/** Pointing close to a special square builds on it, nothing else gets in its way, and undo and selling free it again. */
	static void TestSpecialSquareBuildUndoSell()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 503, "square_build");
		if (!Round || !Car) return;
		const int32 At = SquareOf(*Round, TowerSigns::Crowds);
		if (At == INDEX_NONE) { Expect(false, "square build: the Coast has one for crowds"); return; }
		const FVector Mid = Round->Map().Sites[At].Where;
		const FBuildSpot Close = FBuildRules::Check(*Round, FVector2f(Mid.X + 500., Mid.Y), "WaterCannon"), Beside = FBuildRules::Check(*Round, FVector2f(Mid.X, Mid.Y + 1100.), "WaterCannon");
		Expect(Close.bOk && Close.Square == At && Close.Where.Equals(Mid), "square build: five metres beside it is on it");
		Expect(!Beside.bOk, "square build: eleven metres beside it would block it");
		Round->SetBuilding(true);
		FBuildUndo Undo;
		ATowerActor* T = Round->BuildAt(Close, "WaterCannon");
		Expect(T && T->Site == &Round->Map().Sites[At] && TowerSquares::Has(*T, TowerSigns::Crowds), "square build: the tower stands on the square itself");
		if (!T) return;
		Undo.Placed(*Round, *T);
		ATowerActor* Select = nullptr;
		Expect(Undo.Restore(*Round, Select) && !Round->TowerAt(At), "square build: undo frees it");
		T = Round->BuildAt(FBuildRules::Check(*Round, FVector2f(Mid.X, Mid.Y), "WaterCannon"), "WaterCannon");
		if (!T) { Expect(false, "square build: it can be used again"); return; }
		FBuildUndo::FBefore Was = Undo.Before(*Round, FBuildUndo::EAction::Sell, *T);
		AEndless::Of(Round)->RemoveSold(*T); Round->LinkTowers(); Undo.Done(Was);
		Expect(!Round->TowerAt(At), "square build: selling frees it");
		Expect(Undo.Restore(*Round, Select) && Round->TowerAt(At) && TowerSquares::Has(*Round->TowerAt(At), TowerSigns::Crowds), "square build: undoing the sale brings the tower and its square back");
		// Every map's special squares take every kind of tower that fits on level ground.
		Round->SetBuilding(false);
	}

	/** A merged pair has the square of either half, and splitting gives it back to that half alone. */
	static void TestSpecialSquareMerges()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 504, "square_merge");
		if (!Round || !Car) return;
		bool bTried = false;
		for (int32 At = 0; At < Round->Map().OwnSites && !bTried; ++At)
		{
			const int32 Kind = TowerSquares::Of(Round->Map().Sites[At]);
			if (Kind == TowerSquares::None) continue;
			const FVector Mid = Round->Map().Sites[At].Where;
			ATowerActor* A = Round->Build(At, "WaterCannon"); ATowerActor* B = nullptr;
			for (int32 k = 0; k < 32 && A && !B; ++k)
			{
				const float Way = k * PI / 16.f;
				const FBuildSpot Spot = FBuildRules::Check(*Round, FVector2f(Mid.X + FMath::Cos(Way) * 1800.f, Mid.Y + FMath::Sin(Way) * 1800.f), "Freezer");
				if (Spot.bOk && Spot.Square == INDEX_NONE) B = Round->BuildAt(Spot, "Freezer");
			}
			if (!A || !B) { if (A) { Round->RemoveTower(*A); Round->LinkTowers(); } continue; }
			bTried = true;
			while (A->Tier[0] < 6 && A->CanUpgrade(0)) A->Upgrade(0);
			while (B->Tier[0] < 6 && B->CanUpgrade(0)) B->Upgrade(0);
			Round->LinkTowers();
			Expect(A->Squares == 1 << Kind && !B->Squares, "square merge: only one half stands on it");
			ATowerActor* Whole = MergedTowers::Merge(*Round, *B, *A);
			Expect(Whole && Whole->Squares == 1 << Kind && A->Squares == 1 << Kind && B->Squares == 1 << Kind, "square merge: the pair has it, whichever half came first");
			if (!Whole) return;
			MergedTowers::Split(*Round, *Whole);
			Expect(A->Squares == 1 << Kind && !B->Squares, "square merge: split, it belongs to that half again");
		}
		Expect(bTried, "square merge: a second tower fits beside at least one special square");
	}

	/** A round between two waves with a full setup, so it can be saved, and a tower on every old square of the Coast. Two of them are merged. */
	static bool FillOldSquares(ARoundGame& Round, UProfile& Prof)
	{
		Round.bQuiet = false;
		FRoundSetup Setup;
		Setup.Map = "Coast"; Setup.Difficulty = "Medium"; Setup.Car = "Buggy"; Setup.Driver = "NanaNitro";
		Setup.Towers = { "WaterCannon", "Freezer", "RampTower", "LightningTower" };
		Setup.Levels = Prof.Levels("Buggy");
		Round.UseSetup(Setup); Round.Restart();
		Round.Phase = ERoundPhase::Ready; Round.WaveNow = 12; Round.Xp = 500000;
		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(Round, "WaterCannon", "Freezer", SiteA, SiteB);
		ATowerActor* A = Round.Build(SiteA, "WaterCannon"); ATowerActor* B = Round.Build(SiteB, "Freezer");
		if (!A || !B) return false;
		while (A->Tier[0] < 6 && A->CanUpgrade(0)) A->Upgrade(0);
		while (B->Tier[0] < 6 && B->CanUpgrade(0)) B->Upgrade(0);
		if (!MergedTowers::Merge(Round, *A, *B)) return false;
		for (int32 i = 0; i < Round.Map().OwnSites; ++i) if (!Round.TowerAt(i) && !(i % 3 == 0 && Round.Build(i, "RampTower"))) Round.Build(i, "WaterCannon");
		for (ATowerActor* T : Round.AllTowers()) if (!MergedTowers::Whole(Round, *T) && !MergedTowers::IsMerged(*T)) { T->Upgrade(0); T->SetGoal(0, 5); T->Bar = 40.f; }
		Round.LinkTowers();
		return true;
	}

	/** Every tower stands where it stood, looks where it looked and kept what it had. */
	static void ExpectSameTowers(const ARoundGame& Round, const TMap<FString, FTransform>& Before, const std::string& What)
	{
		int32 Same = 0;
		for (const ATowerActor* T : Round.AllTowers())
		{
			const FTransform* Was = Before.Find(FString::Printf(TEXT("%s %d"), *T->Info->Name.ToString(), T->Site->Id));
			const FTransform Now = T->GetActorTransform();
			const bool bSame = Was && Was->GetLocation().Equals(Now.GetLocation(), 1.) && FMath::Abs(FRotator::NormalizeAxis(Was->Rotator().Yaw - Now.Rotator().Yaw)) < 1.;
			Same += bSame;
			Expect(bSame, What + ": this one moved: " + TCHAR_TO_UTF8(*T->Info->Name.ToString()) + " on " + std::to_string(T->Site->Id));
			if (!MergedTowers::IsMerged(*T) && !MergedTowers::Whole(Round, *T)) Expect(T->Tier[0] == 1 && T->Goals[0] == 5 && T->Bar == 40.f && T->Squares == (TowerSquares::Of(*T->Site) == TowerSquares::None ? 0 : 1 << TowerSquares::Of(*T->Site)), What + ": one lost its upgrade, goal, savings or square");
		}
		Expect(Same == Before.Num(), What + ": " + std::to_string(Same) + " of " + std::to_string(Before.Num()) + " towers came back");
	}
	static TMap<FString, FTransform> Standing(const ARoundGame& Round)
	{
		TMap<FString, FTransform> Out;
		for (const ATowerActor* T : Round.AllTowers()) Out.Add(FString::Printf(TEXT("%s %d"), *T->Info->Name.ToString(), T->Site->Id), T->GetActorTransform());
		return Out;
	}

	/** The Coast has two squares side by side. A pair on both keeps both, its own attack and both halves. */
	static void TestMergedPairKeepsBothSquares()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 507, "square_both");
		if (!Round || !Car) return;
		int32 One = INDEX_NONE, Two = INDEX_NONE;
		const TArray<FTowerSite>& Sites = Round->Map().Sites;
		for (int32 i = 0; i < Round->Map().OwnSites; ++i) for (int32 k = i + 1; k < Round->Map().OwnSites; ++k)
			if (!TowerSquares::IsQuiet(Sites[i]) && !TowerSquares::IsQuiet(Sites[k]) && FVector::Dist2D(Sites[i].Where, Sites[k].Where) < 2200.) { One = i; Two = k; }
		if (One == INDEX_NONE) { Expect(false, "square both: the Coast has two side by side"); return; }
		ATowerActor* A = Round->Build(One, "WaterCannon"); ATowerActor* B = Round->Build(Two, "Freezer");
		if (!A || !B) { Expect(false, "square both: both can be built on"); return; }
		while (A->Tier[0] < 6 && A->CanUpgrade(0)) A->Upgrade(0);
		while (B->Tier[0] < 6 && B->CanUpgrade(0)) B->Upgrade(0);
		Round->LinkTowers();
		const float Before = A->Range();
		const int32 Both = A->Squares | B->Squares;
		ATowerActor* Whole = MergedTowers::Merge(*Round, *A, *B);
		Expect(Whole && A->Squares != 0 && Whole->Squares == Both && A->Squares == Both && B->Squares == Both, "square both: the pair and both halves have both");
		Expect(Both == ((1 << TowerSigns::Far) | (1 << TowerSigns::Crowds)), "square both: on the Coast they are Far and Crowds");
		Expect(A->Range() >= Before, "square both: nobody loses range by merging");
	}

	/** Towers that push, hold, slow or cheer get something from a square for crowds or strong ones too. */
	static void TestSquaresHelpTheHelpers()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 508, "square_helpers");
		if (!Round || !Car) return;
		const int32 At = SquareOf(*Round, TowerSigns::Crowds);
		ATowerActor* Fan = At == INDEX_NONE ? nullptr : Round->Build(At, "GiantFan");
		if (!Fan) { Expect(false, "square helpers: a fan on the square for crowds"); return; }
		Round->StartWave();
		FSurfer* S = nullptr;
		for (int32 i = 0; i < 300 && !(S = Somebody(*Round, "Surfer")); ++i) StepWorld(World, 0.1f);
		if (!S) { Expect(false, "square helpers: somebody came"); return; }
		ACrowd& Crowd = *Round->Crowd();
		const auto Slowed = [&](int32 By) { S->SlowUntil = 0; S->Slow = 0.f; Crowd.Chill(*S, .3f, 2.f, By); return S->Slow; };
		const auto Stopped = [&](int32 By) { S->StopUntil = S->StopRest = 0; Crowd.Stop(*S, 2.f, false, By, true); return float(S->StopUntil - Crowd.Clock()); };
		const auto Pushed = [&](int32 By) { S->PushRest = 0; S->Vel = FVector::ZeroVector; Crowd.SetMood(*S, ESurferMood::Walk); Crowd.Push(*S, 6.f, FVector2f(1, 0), By, true); return float(S->Vel.SizeSquared()); };
		Expect(FMath::IsNearlyEqual(Slowed(Fan->Index) / Slowed(INDEX_NONE), 1.25f, .01f), "square helpers: slows ordinary surfers a quarter more");
		Expect(FMath::IsNearlyEqual(Stopped(Fan->Index) / Stopped(INDEX_NONE), 1.25f, .01f), "square helpers: stops them a quarter longer");
		Expect(FMath::IsNearlyEqual(Pushed(Fan->Index) / Pushed(INDEX_NONE), 1.25f, .02f), "square helpers: pushes them a quarter farther");

		// Max Volume there: whoever he cheers hits crowds even harder, and nobody else.
		Round->RemoveTower(*Fan); Round->LinkTowers();
		ATowerActor* Max = Round->Build(At, "MaxVolume"); ATowerActor* Near = nullptr;
		const FVector Mid = Round->Map().Sites[At].Where;
		for (int32 k = 0; k < 32 && Max && !Near; ++k)
			if (const FBuildSpot Spot = FBuildRules::Check(*Round, FVector2f(Mid.X + FMath::Cos(k * PI / 16.f) * 1700.f, Mid.Y + FMath::Sin(k * PI / 16.f) * 1700.f), "WaterCannon"); Spot.bOk) Near = Round->BuildAt(Spot, "WaterCannon");
		if (!Max || !Near) { Expect(false, "square helpers: Max Volume and a cannon beside him"); return; }
		FDamageFrom From; From.Tower = Near->Index;
		FSurfer Plain, Strong;
		Plain.Info = &FGameData::Get().Enemy("Surfer"); Strong.Info = &FGameData::Get().Enemy("TowerBreaker");
		const float Usual = FMax::Boost(*Round, From) - 1.f;
		Expect(Usual > 0.f && FMath::IsNearlyEqual((FMax::Boost(*Round, From, &Plain) - 1.f) / Usual, 1.25f, .001f), "square helpers: Max Volume's cheer is a quarter stronger against crowds");
		Expect(FMath::IsNearlyEqual(FMax::Boost(*Round, From, &Strong) - 1.f, Usual, .0001f), "square helpers: and as usual against strong ones");
		Expect(!TowerSquares::Helps(TowerSigns::Slow, "MaxVolume") && !TowerSquares::Helps(TowerSigns::Flyers, "UrchinNursery") && TowerSquares::Helps(TowerSigns::Strong, "Decoy") && TowerSquares::Says(TowerSigns::Slow, "MaxVolume").StartsWith(TEXT("No help")), "square helpers: the sign says where a square can't help");
	}

	/** On every map that is here: on the Endless screen the middle of each special square's sign picks that square and no neighbor. */
	static void TestEndlessPicksTheSquareYouClick()
	{
		for (const char* Map : { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" })
		{
			if (!std::filesystem::exists(MapsRoot + "/" + Map + ".json") || !FStage::LoadMap(MapsRoot, Map)) continue;
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* World = OpenCleanCoast(Round, Car, 509, "endless_click");
			ARoundController* PC = World ? Cast<ARoundController>(World->GetFirstPlayerController()) : nullptr;
			if (!Round || !Car || !PC) return;
			Round->bEndless = true; Round->Phase = ERoundPhase::Ready;
			ATowerActor* T = Round->Build(QuietSquare(*Round, "WaterCannon"), "WaterCannon");
			if (!T) { Expect(false, "endless click: a tower to move"); return; }
			SEndlessScreen UI;
			UI.Owner = PC; UI.Round = Round; UI.bOpen = UI.bTowers = UI.bMoving = true; UI.Chosen = T;
			FSlateWindowElementList Out;
			FGeometry Geo;
			Sign::FPainter P(Out, Geo, 0, false);
			UI.Spots.Begin(); UI.PaintTowers(P); UI.Spots.End();
			int32 Seen = 0;
			for (int32 i = 0; i < Round->Map().OwnSites; ++i)
			{
				if (TowerSquares::IsQuiet(Round->Map().Sites[i])) continue;
				const FName Id(*FString::Printf(TEXT("Free%d"), i));
				const FVector2f Mid = UI.Spots.MiddleOf(Id);
				if (Mid.X < 0.f) continue; // it may not go there, like under water
				++Seen;
				Expect(UI.Spots.Hover(Mid) && UI.Spots.Is(Id), std::string("endless click: ") + Map + " square " + std::to_string(Round->Map().Sites[i].Id) + " picks " + TCHAR_TO_UTF8(*UI.Spots.Current.ToString()));
			}
			Expect(Seen >= 6, std::string("endless click: ") + Map + " offers " + std::to_string(Seen) + " special squares");
		}
	}

	/** With as many lifeguard posts as the map allows, the Endless screen still offers places to move one to. */
	static void TestEndlessMovesAPostAtTheLimit()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 513, "endless_posts");
		ARoundController* PC = World ? Cast<ARoundController>(World->GetFirstPlayerController()) : nullptr;
		if (!Round || !Car || !PC) return;
		Round->bEndless = true; Round->Phase = ERoundPhase::Ready;
		ATowerActor* Post = nullptr;
		for (int32 i = 0; i < Round->Map().OwnSites; ++i) if (Round->CanBuild(i, "LifeguardPost")) Post = Round->Build(i, "LifeguardPost");
		if (!Post) { Expect(false, "endless posts: one can be built"); return; }
		Expect(!FWhistler::Room(*Round, "LifeguardPost"), "endless posts: the map has as many as it allows");
		SEndlessScreen UI;
		UI.Owner = PC; UI.Round = Round; UI.bOpen = UI.bTowers = UI.bMoving = true; UI.Chosen = Post;
		FSlateWindowElementList Out;
		FGeometry Geo;
		Sign::FPainter P(Out, Geo, 0, false);
		UI.Spots.Begin(); UI.PaintTowers(P); UI.Spots.End();
		int32 Offered = INDEX_NONE;
		for (int32 i = 0; i < Round->Map().OwnSites && Offered == INDEX_NONE; ++i) if (UI.Spots.MiddleOf(FName(*FString::Printf(TEXT("Free%d"), i))).X >= 0.f) Offered = i;
		Expect(Offered != INDEX_NONE, "endless posts: there is a place to move one to");
		if (Offered != INDEX_NONE) Expect(AEndless::Of(Round)->Move(*Post, Offered) && Round->TowerAt(Offered), "endless posts: and it goes there");
	}

	/** Whoever was built first, the strongest cheer counts: each Max Volume with his own square. */
	static void TestTwoMaxesInAnyOrder()
	{
		float Got[2] = {};
		for (const bool bSquareFirst : { true, false })
		{
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			OpenCleanCoast(Round, Car, 510, "two_maxes");
			if (!Round || !Car) return;
			const int32 At = SquareOf(*Round, TowerSigns::Crowds);
			const FVector Mid = Round->Map().Sites[At].Where;
			const auto Beside = [&](FName Type, float Far) -> ATowerActor*
			{
				for (int32 k = 0; k < 48; ++k) if (const FBuildSpot S = FBuildRules::Check(*Round, FVector2f(Mid.X + FMath::Cos(k * PI / 24.f) * Far, Mid.Y + FMath::Sin(k * PI / 24.f) * Far), Type); S.bOk && S.Square == INDEX_NONE) return Round->BuildAt(S, Type);
				return nullptr;
			};
			ATowerActor* Max[2] = {};
			if (bSquareFirst) { Max[0] = Round->Build(At, "MaxVolume"); Max[1] = Beside("MaxVolume", 1700.f); }
			else { Max[1] = Beside("MaxVolume", 1700.f); Max[0] = Round->Build(At, "MaxVolume"); }
			ATowerActor* Near = Beside("WaterCannon", 1800.f);
			if (!Max[0] || !Max[1] || !Near) { Expect(false, "two maxes: all three stand"); return; }
			FSurfer Plain; Plain.Info = &FGameData::Get().Enemy("Surfer");
			FDamageFrom From; From.Tower = Near->Index;
			Got[bSquareFirst] = FMax::Boost(*Round, From, &Plain) - 1.f;
			Expect(FMath::IsNearlyEqual(Got[bSquareFirst], (FMax::Boost(*Round, From) - 1.f) * 1.25f, .001f), "two maxes: the one on the square counts, got " + std::to_string(Got[bSquareFirst]));
		}
		Expect(FMath::IsNearlyEqual(Got[0], Got[1], .0001f), "two maxes: the order they were built in makes no difference");
	}

	/** Two slows at once: each keeps its own time, and the stronger one counts. Nothing comes from a tower that is out or on the hook. */
	static void TestSquareSlowKeepsItsOwnTime()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 511, "slow_time");
		if (!Round || !Car) return;
		const int32 At = SquareOf(*Round, TowerSigns::Slow);
		ATowerActor* T = At == INDEX_NONE ? nullptr : Round->Build(At, "LightningTower");
		if (!T) { Expect(false, "slow time: a tower on the square"); return; }
		Round->StartWave();
		FSurfer* S = nullptr;
		for (int32 i = 0; i < 300 && !(S = Somebody(*Round, "Surfer")); ++i) StepWorld(World, 0.1f);
		if (!S) { Expect(false, "slow time: somebody came"); return; }
		ACrowd& Crowd = *Round->Crowd();
		S->Health = S->MaxHealth = 1000.f;
		const double Now = Crowd.Clock();
		FDamageFrom From; From.Tower = T->Index;
		S->Slow = .1f; S->SlowUntil = Now + 5.; Crowd.Hurt(*S, 1.f, From);
		Expect(FMath::IsNearlyEqual(S->Slowed(Now + 1.), .25f, .001f) && FMath::IsNearlyEqual(S->Slowed(Now + 2.), .1f, .001f) && S->Slowed(Now + 5.1) == 0.f, "slow time: a weak long one goes on as it was afterwards");
		S->Slow = .5f; S->SlowUntil = Now + .01; S->SquareSlowUntil = 0; Crowd.Hurt(*S, 1.f, From);
		Expect(S->Slowed(Now) == .5f && FMath::IsNearlyEqual(S->Slowed(Now + 1.), .25f, .001f), "slow time: a strong one that is about to end doesn't swallow it");
		S->SquareSlowUntil = 0; T->HurtTower(1.e6f); Crowd.Hurt(*S, 1.f, From);
		Expect(T->IsKnockedOut() && S->SquareSlowUntil == 0, "slow time: knocked out, its square gives nothing");
		T->Repair(); Round->LinkTowers(); Crowd.Hurt(*S, 1.f, From);
		Expect(S->SquareSlowUntil > Now, "slow time: repaired, it does again");
		Car->DriveThis("TowTruck"); Round->ResetTrick(); FTow::Forget();
		Round->RemoveTower(*T); Round->LinkTowers();
		ATowerActor* Fan = Round->Build(SquareOf(*Round, TowerSigns::Crowds), "GiantFan");
		if (!Fan || !FTow::Hook(*Round, *Fan)) { Expect(false, "slow time: a fan on the hook"); return; }
		From.Tower = FTow::Load()->Index;
		Expect(TowerSquares::Hits(*Round, *S, From) == 1.f, "slow time: on the hook, what still flies hits as usual");
		FTow::PutBack(*Round);
		Expect(TowerSquares::Hits(*Round, *S, From) > 1.2f, "slow time: back on its square it has the bonus");
	}

	/** The parked car, a ramp's room, and what the signs say. */
	static void TestSpecialSquareRoomAndSigns()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 512, "square_room");
		if (!Round || !Car) return;
		const int32 At = SquareOf(*Round, TowerSigns::Far);
		const FVector Mid = Round->Map().Sites[At].Where;
		const FVector2f Flat(Mid.X, Mid.Y);
		Car->PlaceAt(Mid + FVector(0, 0, 150), FVector(1, 0, 0), 0.f);
		const FBuildSpot Under = FBuildRules::Check(*Round, Flat, "WaterCannon");
		Expect(!Under.bOk && Under.Why == TEXT("Your car is in the way") && !Round->BuildAt(Under, "WaterCannon"), "square room: not over the parked car");
		Car->PlaceAt(Mid + FVector(6000, 0, 300), FVector(1, 0, 0), 0.f);
		Expect(FBuildRules::Check(*Round, Flat, "WaterCannon").bOk, "square room: and as soon as it is gone");
		for (int32 k = 0; k < 48; ++k)
		{
			const FBuildSpot S = FBuildRules::Check(*Round, Flat + FVector2f(FMath::Cos(k * PI / 24.f), FMath::Sin(k * PI / 24.f)) * 1500.f, "WaterCannon");
			Expect(!S.bOk || FVector::Dist2D(S.Where, Mid) >= 1598., "square room: nothing goes where a ramp on the square needs room");
		}
		Expect(TowerSquares::Says(TowerSigns::Flyers, "LifeguardPost").Contains(TEXT("doesn't aim at flyers")), "square signs: the lifeguards don't aim at flyers, though their ring may touch one");
		const FString Pool = TowerSquares::Says(TowerSigns::Flyers, "Whirlpool");
		Expect(Pool.Contains(TEXT("from tier 4 of ")) && Pool.Contains(FPathLines::DisplayName("Plughole")), "square signs: the whirlpool needs its path, it says " + std::string(TCHAR_TO_UTF8(*Pool)));
		Expect(TowerSquares::Says(TowerSquares::Xp).Contains(TEXT("tower earns 40% more XP")), "square signs: XP belongs to this tower");
		Expect(TowerSquares::Says(TowerSigns::Slow).Contains(TEXT("Surfers it hits are 25% slower for 1.5 s")), "square signs: targets and duration of the slow");
		Expect(TowerSquares::Short(TowerSigns::Strong) == TEXT("+35%") && TowerSquares::Short(TowerSquares::Xp) == TEXT("+40% XP") && TowerSquares::Short(TowerSigns::Slow).Contains(TEXT("1.5s")), "square signs: the short numbers");
	}

	/** Towers on old squares that are only ground now come back from a file where they stood. The second file was written by the version before special squares. */
	static void TestSavedTowersStayOnOldSquares()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 505, "square_save");
		UProfile* Prof = World ? UProfile::Get(World) : nullptr;
		if (!Round || !Car || !Prof || !FillOldSquares(*Round, *Prof)) { Expect(false, "square save: the round is ready"); return; }
		const TMap<FString, FTransform> Before = Standing(*Round);
		Expect(Before.Num() > 30, "square save: every old square has a tower, got " + std::to_string(Before.Num()));
		FRoundSave::Get().Keep(*Round, *Prof);
		Expect(FRoundSave::Get().Load(*Round, *Prof), "square save: the round loads");
		ExpectSameTowers(*Round, Before, "square save");

		FString Old;
		Expect(FFileHelper::LoadFileToString(Old, *(FString(RepoRoot.c_str()) / TEXT("harness/saves/round-13-1-coast.json"))), "square save: the older file is there");
		TSharedPtr<FJsonObject> Root;
		const TSharedPtr<FJsonObject>* Of = nullptr;
		if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Old), Root) || !Root || !Root->TryGetObjectField(TEXT("round"), Of)) { Expect(false, "square save: the older file can be read"); return; }
		FRoundSave::Get().Held = *Of;
		FRoundSave::Get().Rounds = Prof->Payouts();
		Expect(FRoundSave::Get().Load(*Round, *Prof), "square save: a round of version 13.1 loads");
		ExpectSameTowers(*Round, Before, "square save, version 13.1");
	}

	/** The tow truck sets a tower down on any allowed ground, and onto a special square close to it. */
	static void TestTowTruckSetsDownAnywhere()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 506, "tow_anywhere");
		if (!Round || !Car) return;
		Car->DriveThis("TowTruck"); Round->ResetTrick(); FTow::Forget();
		const int32 Quiet = QuietSquare(*Round, "WaterCannon"), Special = SquareOf(*Round, TowerSigns::Crowds);
		ATowerActor* T = Quiet == INDEX_NONE ? nullptr : Round->Build(Quiet, "WaterCannon");
		if (!T || Special == INDEX_NONE) { Expect(false, "tow anywhere: a tower and a special square"); return; }
		T->Upgrade(0); T->Upgrade(0);
		FVector Free = FVector::ZeroVector;
		for (int32 x = -80; x <= 80 && Free.IsZero(); x += 6) for (int32 y = -80; y <= 80 && Free.IsZero(); y += 6)
		{
			const FVector2f At(float(Round->Map().Sites[Special].Where.X) + x * 100.f, float(Round->Map().Sites[Special].Where.Y) + y * 100.f);
			bool bAlone = true;
			for (int32 i = 0; i < Round->Map().OwnSites; ++i) bAlone &= FVector::Dist2D(Round->Map().Sites[i].Where, FVector(At.X, At.Y, 0)) > 3500.;
			if (!bAlone) continue;
			if (const FBuildSpot S = FBuildRules::Check(*Round, At, "WaterCannon"); S.bOk) Free = S.Where;
		}
		Expect(!Free.IsZero(), "tow anywhere: there is free ground");
		const auto Carry = [&](const FVector& To)
		{
			Expect(FTow::Hook(*Round, *Round->AllTowers()[0]), "tow anywhere: hooked");
			Car->PlaceAt(To + FVector(0, 0, 150), FVector(1, 0, 0), 0.f);
			bool bReady = false;
			const FString Sign = FTow::Sign(*Round, bReady);
			Expect(bReady, "tow anywhere: the sign says it can stand there, not: " + std::string(TCHAR_TO_UTF8(*Sign)));
			Expect(FTow::Press(*Round), "tow anywhere: pressed");
			FTow::Advance(*Round);
			Expect(FTow::Load() != nullptr, "tow anywhere: it waits until the truck is out of the way");
			Car->PlaceAt(To + FVector(1500, 0, 300), FVector(1, 0, 0), 0.f);
			FTow::Advance(*Round);
			Expect(FTow::Load() == nullptr, "tow anywhere: it came down");
			return Round->AllTowers()[0].Get();
		};
		T = Carry(Free);
		Expect(T->Site->bAdded && FVector::Dist2D(T->GetActorLocation(), Free) < 200. && T->Tier[0] == 2 && !Round->TowerAt(Quiet), "tow anywhere: it stands on open ground with its upgrades");
		T = Carry(Round->Map().Sites[Special].Where + FVector(300, 0, 0));
		Expect(T->Site == &Round->Map().Sites[Special] && TowerSquares::Has(*T, TowerSigns::Crowds), "tow anywhere: onto the special square");
		(void)World;
	}

	/** What a player does: presses the button wherever a tower may stand and simply drives on. It comes down where the light stands, on open ground and on special squares, alone and in the middle of the flood. */
	static void TestTowTruckDrivesOn()
	{
		for (const bool bFlood : { false, true })
		{
			FTow::Forget(); // the harness never closes the round before this one
			ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
			UWorld* World = OpenCleanCoast(Round, Car, bFlood ? 508 : 507, "tow_drives_on");
			if (!Round || !Car) return;
			const std::string Where = bFlood ? "tow drives on, in the flood: " : "tow drives on: ";
			Car->DriveThis("TowTruck"); Round->ResetTrick();
			Round->bEndlessHealth = true;
			const int32 Quiet = QuietSquare(*Round, "WaterCannon");
			if (Quiet == INDEX_NONE || !Round->Build(Quiet, "WaterCannon")) { Expect(false, Where + "a tower"); return; }
			if (bFlood)
			{
				Round->SkipTo(24); Round->StartWave(); StepWorld(World, 14.f);
				Expect(ACrowd::bBreakingWaves && Round->Crowd()->Alive() > 300, Where + "the flood is there, " + std::to_string(Round->Crowd()->Alive()) + " surfers");
			}
			FRandomStream D(31);
			int32 Ground = 0, Special = 0;
			for (int32 Go = 0; Go < 400 && (Ground < 6 || Special < 6); ++Go)
			{
				if (Round->IsPicking()) Round->Loot()->Close();
				Round->Trick = FCarTrick();
				const bool bSquare = Ground >= 6 || (Go % 2 && Special < 6);
				if (!FTow::Load() && !FTow::Hook(*Round, *Round->AllTowers()[0])) { Expect(false, Where + "hooked"); return; }
				FVector2f At = Round->Map().Tank + FVector2f(D.FRandRange(-14000, 14000), D.FRandRange(-14000, 14000));
				if (bSquare)
				{
					const FTowerSite& S = Round->Map().Sites[D.RandRange(0, Round->Map().OwnSites - 1)];
					if (TowerSquares::Of(S) == TowerSquares::None) continue;
					At = FVector2f(S.Where.X + D.FRandRange(-700, 700), S.Where.Y + D.FRandRange(-700, 700));
				}
				if (!Round->Crowd()->Grid.CanWalk(At)) continue;
				const float Angle = D.FRandRange(0.f, 2.f * PI), Speed = Go % 3 ? 1500.f : 0.f;
				Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = Speed > 0.f ? 1.f : 0.f;
				Car->PlaceAt(FVector(At.X, At.Y, Round->Crowd()->Grid.HeightAt(At) + 100.f), FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0), Speed);
				StepWorld(World, Speed > 0.f ? .1f : .5f);
				// Where the sign's promise is: a square close by, or else the ground under the truck.
				bool bReady = false; float Far = 0.f;
				const FString Says = FTow::Sign(*Round, bReady);
				const int32 Site = FTow::Square(*Round, Far);
				const FVector Truck = Car->GetActorLocation();
				const bool bNear = Site != INDEX_NONE && Far <= 1600.f;
				const FBuildSpot Spot = FBuildRules::Check(*Round, FVector2f(Truck.X, Truck.Y), "WaterCannon", FTow::Load());
				Expect(bReady == (bNear || Spot.bOk), Where + "the sign knows whether it can stand here: " + ToUtf8(*Says));
				if (!bReady) { Expect(Says == Spot.Why && !Says.IsEmpty(), Where + "and says why not"); continue; }
				const FVector Goal = bNear ? Round->Map().Sites[Site].Where : Spot.Where;
				Expect(FTow::Press(*Round) && FTow::Sign(*Round, bReady) == TEXT("Drive on, it lands here"), Where + "the button takes it");
				Car->AutoInput.Throttle = 1.f;
				float Took = 0.f;
				while (FTow::Load() && Took < 10.f) { World->Step(1.f / 60.f); Took += 1.f / 60.f; }
				const ATowerActor* T = Round->AllTowers()[0];
				Expect(!FTow::Load() && T && !T->bTowed && !T->IsHidden(), Where + "it comes down while driving on, after " + std::to_string(Took) + " s");
				if (FTow::Load() || !T) return;
				Expect(FVector::Dist2D(T->GetActorLocation(), Goal) < 1., Where + "exactly where the light stood");
				const bool bOnSpecial = TowerSquares::Of(*T->Site) != TowerSquares::None;
				Expect(!bOnSpecial || T->Squares != 0, Where + "a special square gives its bonus at once");
				(bOnSpecial ? Special : Ground) += T->Site->bAdded || bOnSpecial;
			}
			Expect(Ground >= 6 && Special >= 6, Where + "both kinds of places, " + std::to_string(Ground) + " and " + std::to_string(Special));
			// Starting over with one on the hook leaves nothing hanging.
			Expect(FTow::Load() || FTow::Hook(*Round, *Round->AllTowers()[0]), Where + "hooked once more");
			Round->Restart();
			World->Step(1.f / 60.f);
			Expect(!FTow::Load() && !FTow::Picture() && Round->AllTowers().IsEmpty(), Where + "a new round starts with an empty hook");
		}
	}

	/** Borrowing from Clamantha and then selling her leaves negative XP debt, which is normal and must not trigger an F3 rule report. */
	static void TestSellingClamanthaInDebtKeepsRulesHappy()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 611, "clam_debt_sell");
		if (!Round || !Car) return;
		UProfile* Profile = UProfile::Get(World);
		if (!Profile) { Expect(false, "clam debt: profile missing"); return; }

		// A real negative XP bug without Clamantha must still fire FRoundRules.
		{
			FRoundRules Rules;
			Round->Xp = -25;
			const TArray<FString> RealBug = Rules.Check(*Round, *Car, 1.f);
			Expect(RealBug.Num() == 1, "clam debt: negative XP without credit must still trip FRoundRules");
			// Paying more than there is, without her, stays a bug as well: only a sale of hers explains a debt.
			Round->Xp = 50000;
			ATowerActor* Plain = Round->Build(QuietSquare(*Round, "WaterCannon"), "WaterCannon");
			Expect(Plain != nullptr, "clam debt: built a tower that gives no credit");
			Round->Xp = -25;
			if (Plain) Round->RemoveTower(*Plain);
			Expect(!Round->bUsedCredit, "clam debt: another tower's sale must not hide a real bug");
			Round->Xp = 50000;
		}

		// Build Clamantha, upgrade LoanShark to tier 2 (150 XP credit), then borrow into debt.
		FRoundSetup S;
		S.Map = "Coast"; S.Difficulty = "Medium"; S.Car = "Buggy"; S.Driver = "NanaNitro";
		S.Towers = { "Bank", "WaterCannon", "Freezer", "GiantFan" };
		Round->UseSetup(S);
		Round->Restart();
		Round->Xp = 50000;
		const int32 BankSite = QuietSquare(*Round, "Bank");
		ATowerActor* Bank = Round->Build(BankSite, "Bank");
		const int32 OtherSite = QuietSquare(*Round, "WaterCannon");
		ATowerActor* Other = Round->Build(OtherSite, "WaterCannon");
		Expect(Bank && Other, "clam debt: built Bank and companion tower");
		if (!Bank || !Other) return;
		Expect(Round->PayUpgrade(*Bank, 1) && Round->PayUpgrade(*Bank, 1), "clam debt: upgraded Clamantha LoanShark to tier 2");
		// Spend into Clamantha's credit so even after selling her (30% refund) XP remains negative.
		Expect(Round->PayUpgrade(*Other, 0) && Round->PayUpgrade(*Other, 0), "clam debt: upgraded companion tower to tier 2");
		const int32 Need = Other->Missing(0);
		Round->Xp = FMath::Max(Need - 140, 0);
		Expect(Round->PayUpgrade(*Other, 0), "clam debt: upgraded companion tower on Clamantha credit");
		Expect(Round->Xp < -80, "clam debt: wallet is in credit debt (" + std::to_string(Round->Xp) + ")");

		// Sell Clamantha in Build mode.
		Round->SetBuilding(true);
		const FTowerSale Sale = FTowerSale::Quote(*Round, *Bank);
		Expect(Sale.First == Bank && AEndless::Of(Round)->SellInBuild(*Bank, Sale.Refund), "clam debt: sold Clamantha in build mode");
		Round->SetBuilding(false);
		Expect(Round->Xp < 0, "clam debt: XP stays negative after selling Clamantha (" + std::to_string(Round->Xp) + ")");

		FRoundRules Rules;
		const TArray<FString> AfterSell = Rules.Check(*Round, *Car, 1.f);
		Expect(AfterSell.IsEmpty(), "clam debt: selling Clamantha while in debt must not trip FRoundRules");

		// Save and continue the round while still in debt without a Bank tower.
		Round->SkipTo(1);
		Round->WaveNow = 1;
		Round->Phase = ERoundPhase::Ready;
		FRoundSave& Save = FRoundSave::Get();
		Save.Keep(*Round, *Profile);
		Save.Finish();
		Expect(Save.Load(*Round, *Profile), "clam debt: continued saved round in debt");
		Expect(Round->Xp < 0, "clam debt: negative XP survived continue");
		FRoundRules RulesAfterContinue;
		const TArray<FString> AfterContinue = RulesAfterContinue.Check(*Round, *Car, 1.f);
		Expect(AfterContinue.IsEmpty(), "clam debt: continuing a round in Clamantha debt must not trip FRoundRules");
	}

	/** Opening or closing a popup in SMenuScreens (choice list, Credits, or a retry prompt) must clear stale buttons so a second click in the same step cannot hit the screen underneath or fire Retry twice. */
	static void TestMenuModalsForgetStaleButtons()
	{
		const std::string Dir = FreshDir("menu_modals");
		FHarnessFiles::Saved = Dir + "/saved/";
		UWorld* World = FStage::Open(FString::Printf(TEXT("-RoundTest=idle -Waves=Normal -Seed=1 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str())), 1);
		for (TActorIterator<AActor> It(World); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		Expect(PC && PC->GetRound(), "menu modals: the level has no controller with a round");
		if (!PC || !PC->GetRound()) return;
		ARoundGame* Round = PC->GetRound();
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menus = PC->Menu();
		Menus->Round = Round;
		FSlateApplication::bInitialized_ = true;
		FSlateApplication::bActive_ = true;

		const auto PaintMenu = [&]
		{
			Menus->W = 1920.f; Menus->H = 1080.f; Menus->Fit = 1.f;
			Menus->Now = 10.0; Menus->PageAt = 0.0; Menus->bArriving = false;
			FSlateWindowElementList Out;
			FGeometry Geo;
			Menus->OnPaint(FPaintArgs(), Geo, FSlateRect(), Out, 0, FWidgetStyle(), true);
		};
		const auto ClickAt = [&](FVector2f At)
		{
			Menus->MouseAt = At;
			Menus->Press(EKeys::LeftMouseButton, false);
		};

		// 1. Settings choice list: opening a list must not leave underlying Leave button clickable; closing must not leave options clickable.
		Menus->Open(EMenu::Title);
		Menus->OpenSettings(3); // Picture tab (has "qual" choice list and "Leave" button)
		PaintMenu();
		const FVector2f LeavePos = Menus->Spots.MiddleOf("Leave");
		const FVector2f QualPos = Menus->Spots.MiddleOf("Row_qual");
		Expect(LeavePos.X >= 0.f && QualPos.X >= 0.f, "menu modals: Settings Picture tab painted Leave and Row_qual");
		if (LeavePos.X >= 0.f && QualPos.X >= 0.f)
		{
			ClickAt(QualPos - FVector2f(200.f, 0.f)); // click the row label (not the left/right stepper arrows)
			Expect(Menus->ListOf == "qual", "menu modals: clicking Row_qual opened its choice list");
			// Second click in the same step at Leave must NOT leave Settings through the open choice list.
			ClickAt(LeavePos);
			Expect(Menus->Current() == EMenu::Settings, "menu modals: same-step click after OpenList hit Leave underneath");

			// Paint the open list, close it via Esc, then click where an option was in the same step.
			Menus->OpenSettings(3);
			if (const FSettingRow* QualRow = FGameSettings::Get().Row("qual")) Menus->OpenList(*QualRow);
			PaintMenu();
			const FVector2f Opt0 = Menus->Spots.MiddleOf("Opt_0");
			const FVector2f Opt1 = Menus->Spots.MiddleOf("Opt_1");
			const int32 WantedBefore = Menus->Wanted("qual");
			const FSettingRow* QualRow = FGameSettings::Get().Row("qual");
			const FVector2f PickOther = (QualRow && QualRow->Options.Num() >= 2 && QualRow->Options[0].Key == WantedBefore) ? Opt1 : Opt0;
			Expect(PickOther.X >= 0.f, "menu modals: choice list painted options");
			Menus->Press(EKeys::Escape, false);
			Expect(Menus->ListOf.IsNone(), "menu modals: Escape closed the choice list");
			ClickAt(PickOther);
			Expect(Menus->Wanted("qual") == WantedBefore, "menu modals: same-step click after CloseList fired stale option");
		}

		// 2. Title -> Credits modal: opening Credits must not leave Title planks (like Settings) clickable behind it.
		Menus->Open(EMenu::Title);
		PaintMenu();
		const FVector2f CreditsPos = Menus->Spots.MiddleOf("Credits");
		const FVector2f SettingsPos = Menus->Spots.MiddleOf("Settings");
		Expect(CreditsPos.X >= 0.f && SettingsPos.X >= 0.f, "menu modals: Title painted Credits and Settings");
		if (CreditsPos.X >= 0.f && SettingsPos.X >= 0.f)
		{
			ClickAt(CreditsPos);
			Expect(Menus->bCredits, "menu modals: clicking Credits opened Credits");
			ClickAt(SettingsPos);
			Expect(Menus->Current() == EMenu::Title && Menus->bCredits, "menu modals: same-step click after opening Credits hit Settings underneath");

			PaintMenu();
			const FVector2f CloseCreditsPos = Menus->Spots.MiddleOf("CloseCredits");
			Expect(CloseCreditsPos.X >= 0.f, "menu modals: Credits painted CloseCredits");
			ClickAt(CloseCreditsPos);
			Expect(!Menus->bCredits, "menu modals: clicking CloseCredits closed Credits");
			Expect(!Menus->Spots.Hover(CloseCreditsPos), "menu modals: closing Credits left stale CloseCredits button active");
		}

		// 3. 3-button Retry dialog: clicking No (or Esc) then Retry in the same step must not fire OnRetry, and double-clicking Retry must fire it only once.
		Menus->Open(EMenu::Pause);
		int32 Nos = 0, Retries = 0, Yess = 0;
		const auto OpenRetryAsk = [&]
		{
			SMenuScreens::FAsk Q;
			Q.Title = TEXT("Couldn't save your progress");
			Q.Text = TEXT("Test prompt");
			Q.No = TEXT("Stay");
			Q.Yes = TEXT("Leave anyway");
			Q.OnNo = [&] { ++Nos; };
			Q.OnRetry = [&] { ++Retries; };
			Q.OnYes = [&] { ++Yess; };
			Menus->Ask(MoveTemp(Q));
			PaintMenu();
		};
		OpenRetryAsk();
		const FVector2f NoPos = Menus->Spots.MiddleOf("No");
		const FVector2f RetryPos = Menus->Spots.MiddleOf("Retry");
		Expect(NoPos.X >= 0.f && RetryPos.X >= 0.f, "menu modals: Retry dialog painted No and Retry");
		if (NoPos.X >= 0.f && RetryPos.X >= 0.f)
		{
			ClickAt(NoPos);
			ClickAt(RetryPos);
			Expect(Nos == 1 && Retries == 0 && Yess == 0, "menu modals: same-step click on Retry after No fired OnRetry (" + std::to_string(Retries) + ")");
		}

		Nos = Retries = Yess = 0;
		OpenRetryAsk();
		const FVector2f RetryPos2 = Menus->Spots.MiddleOf("Retry");
		if (RetryPos2.X >= 0.f)
		{
			ClickAt(RetryPos2);
			ClickAt(RetryPos2);
			Expect(Retries == 1, "menu modals: double-clicking Retry in one step fired OnRetry " + std::to_string(Retries) + " times");
		}

		// bEscCloses dialog: pressing Esc then clicking Yes in the same step must not hit stale dialog buttons.
		{
			SMenuScreens::FAsk Q;
			Q.Title = TEXT("Pick"); Q.Text = TEXT("Test"); Q.No = TEXT("A"); Q.Yes = TEXT("B"); Q.bEscCloses = true;
			Q.OnYes = [&] { ++Yess; };
			Menus->Ask(MoveTemp(Q));
			PaintMenu();
			const FVector2f YesPos = Menus->Spots.MiddleOf("Yes");
			Expect(YesPos.X >= 0.f, "menu modals: bEscCloses dialog painted Yes");
			Menus->Press(EKeys::Escape, false);
			Expect(!Menus->bAsking, "menu modals: Escape closed bEscCloses dialog");
			Expect(!Menus->Spots.Hover(YesPos), "menu modals: Escape on bEscCloses dialog left stale Yes button active");
		}
	}

	/** Switching tabs, entering Move mode, or reopening the Endless swap screen must clear stale buttons so same-step clicks cannot swap weapons or sell towers from the previous view. */
	static void TestEndlessScreenForgetsStaleButtons()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 613, "endless_stale");
		ARoundController* PC = World ? Cast<ARoundController>(World->GetFirstPlayerController()) : nullptr;
		if (!Round || !Car || !PC) return;
		Round->bEndless = true;
		Round->Phase = ERoundPhase::Ready;
		Round->Xp = 50000;

		ATowerActor* Tower = Round->Build(QuietSquare(*Round, "WaterCannon"), "WaterCannon");
		Expect(Tower != nullptr, "endless stale: built tower");
		if (!Tower) return;
		Round->Arms()->Load.Give("PersonalWave", 3);

		SEndlessScreen UI;
		UI.Owner = PC;
		UI.Round = Round;
		UI.W = 1920.f; UI.H = 1080.f;

		const auto PaintSwap = [&]
		{
			UI.Now = 10.0; UI.OpenedAt = 9.0;
			FSlateWindowElementList Out;
			FGeometry Geo;
			Sign::FPainter P(Out, Geo, 0, false);
			UI.Spots.Begin();
			UI.PaintSwap(P);
			UI.Spots.End();
		};
		const auto ClickAt = [&](FVector2f At)
		{
			// Mirrors SEndlessScreen::Click (harness FGeometry::AbsoluteToLocal returns {0,0}).
			if (UI.Listens() && UI.Spots.Hover(At)) UI.Spots.Act();
		};

		// 1. Car tab -> Towers tab: a same-step click at a Car Put* button must NOT replace a weapon.
		UI.Open(true);
		Expect(UI.IsOpen() && !UI.bTowers, "endless stale: opened on Car tab");
		PaintSwap();
		const TArray<FName> Choices = AEndless::Of(Round)->Choices(false);
		Expect(!Choices.IsEmpty(), "endless stale: Car tab has replacement choices");
		if (!Choices.IsEmpty())
		{
			const FName PickedBefore = UI.Picked;
			const FName Choice = Choices[0];
			const FName PutId(*FString::Printf(TEXT("Put%s"), *Choice.ToString()));
			const FVector2f PutPos = UI.Spots.MiddleOf(PutId);
			Expect(PutPos.X >= 0.f, "endless stale: Car tab painted first Put choice");
			UI.Press(EKeys::E, false); // switches to Towers tab
			Expect(UI.bTowers, "endless stale: E switched to Towers tab");
			ClickAt(PutPos);
			Expect(Round->Arms()->Load.WeaponLevel(PickedBefore) > 0 && Round->Arms()->Load.WeaponLevel(Choice) == 0,
				"endless stale: same-step click after switching to Towers replaced a weapon from Car tab");
		}

		// 2. Towers tab -> Move mode: arming Sell, clicking Move, then clicking Sell in the same step must NOT sell the tower.
		PaintSwap();
		const FVector2f MovePos = UI.Spots.MiddleOf("Move");
		const FVector2f SellPos = UI.Spots.MiddleOf("Sell");
		Expect(MovePos.X >= 0.f && SellPos.X >= 0.f, "endless stale: Towers tab painted Move and Sell");
		if (MovePos.X >= 0.f && SellPos.X >= 0.f)
		{
			ClickAt(SellPos); // arms bSure
			ClickAt(MovePos); // enters Move mode
			Expect(UI.bMoving, "endless stale: clicking Move entered Move mode");
			ClickAt(SellPos); // same-step click where Sell used to be
			Expect(Round->AllTowers().Num() == 1, "endless stale: same-step click after entering Move mode sold the tower");
		}

		// 3. Reopen from Towers tab: closing and reopening opens on Car tab and must not leave Towers buttons clickable.
		if (Round->AllTowers().IsEmpty()) Tower = Round->Build(QuietSquare(*Round, "WaterCannon"), "WaterCannon");
		UI.bTowers = true; UI.bMoving = false; UI.Chosen = Tower;
		PaintSwap();
		const FVector2f MovePosAgain = UI.Spots.MiddleOf("Move");
		UI.Open(false);
		UI.Open(true);
		Expect(UI.IsOpen() && !UI.bTowers && !UI.bMoving, "endless stale: reopened on Car tab");
		ClickAt(MovePosAgain);
		Expect(!UI.bMoving, "endless stale: same-step click after reopening hit stale Towers Move button");
	}

	static void TestForgetTowerRemapsIceAndSpecials()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 7702, "forget_tower");
		if (!World || !Round) return;
		Round->StartWave();

		// Build three towers at indices 0, 1, 2.
		ATowerActor* T0 = Round->Build(0, "WaterCannon");
		ATowerActor* T1 = Round->Build(1, "Freezer");
		ATowerActor* T2 = Round->Build(2, "Freezer");
		Expect(T0 && T1 && T2 && T0->Index == 0 && T1->Index == 1 && T2->Index == 2, "three towers built at 0, 1, 2");
		if (!T0 || !T1 || !T2) return;

		ACrowd* Crowd = Round->Crowd();
		Expect(Crowd != nullptr, "crowd exists");
		if (!Crowd) return;

		// 1. Tower T1 (index 1) beats a BalloonSeller in the air; a bystander stands underneath.
		FSurfer& Balloon = Crowd->Spawn("BalloonSeller", 0, 80.f, 0.f, 1.f, 1.f);
		const int32 BalloonId = Balloon.Id;
		const FVector2f DropAt = Balloon.Flat();
		FSurfer& Below = Crowd->Spawn("Surfer", 0, 80.f, 0.f, 1.f, 1.f);
		Below.Pos.X = DropAt.X; Below.Pos.Y = DropAt.Y;
		Below.Health = Below.MaxHealth = 5000.f;
		const int32 BelowId = Below.Id;
		// Put the BalloonSeller in the air and pop its balloons via T1 (index 1) so J.bLandsOn = true, J.ByTower = 1.
		for (int32 Pop = 0; Pop < 20; ++Pop)
		{
			StepWorld(World, 0.6f);
			FSurfer* B = Crowd->Find(BalloonId, true);
			if (!B || B->bDead) break;
			B->Pos.X = DropAt.X; B->Pos.Y = DropAt.Y; B->Pos.Z = Crowd->Ground(DropAt, B->Pos.Z) + 600.f;
			Crowd->Hurt(*B, B->MaxHealth * 10.f, { T1->Index, NAME_None });
			if (B->bDead) break;
		}
		if (FSurfer* BelowNow = Crowd->Find(BelowId, true))
		{
			BelowNow->Pos.X = DropAt.X; BelowNow->Pos.Y = DropAt.Y;
			BelowNow->Health = BelowNow->MaxHealth;
			BelowNow->StopUntil = Crowd->Clock() + 10.0;
		}
		{
			const FSurfer* B = Crowd->Find(BalloonId, true);
			Expect(B && B->bDead, "BalloonSeller defeated by T1");
		}

		// 2. Freezer T1 (index 1) ices a surfer right before T0 (index 0) is removed so T1 shifts to 0 and T2 shifts to 1.
		FSurfer& Victim = Crowd->Spawn("Surfer", 0, 40.f, 0.f, 1.f, 1.f);
		const int32 VictimId = Victim.Id;
		Crowd->Iced(Victim, 2.f, T1->Index);
		Expect(Crowd->CanIce(Victim, T1->Index), "T1 can re-ice its own target before removal");
		Expect(!Crowd->CanIce(Victim, T2->Index), "T2 is blocked by IceRest before removal");

		// Record damage before removing T0, then remove T0 so T1 -> index 0 and T2 -> index 1.
		Round->RemoveTower(*T0);
		Expect(T1->Index == 0 && T2->Index == 1, "remaining towers shifted to 0 and 1");
		// Freeze both towers from firing so only the falling BalloonSeller landing causes damage.
		T1->Health = 0.f; T2->Health = 0.f;
		const float T1DmgBefore = Round->News.DamageByTowerIndex.FindRef(T1->Index);
		const float T2DmgBefore = Round->News.DamageByTowerIndex.FindRef(T2->Index);

		if (const FSurfer* V = Crowd->Find(VictimId))
		{
			Expect(Crowd->CanIce(*V, T1->Index), "T1 (now index 0) must still be allowed to re-ice its target after T0 removal");
			Expect(!Crowd->CanIce(*V, T2->Index), "T2 (now index 1) must still be blocked by IceRest after T0 removal");
		}

		// Step until the BalloonSeller lands on the bystander below.
		StepWorld(World, 2.5f);
		const FSurfer* BNow = Crowd->Find(BelowId, true);
		Expect(BNow && BNow->Health < BNow->MaxHealth, "bystander took damage from BalloonSeller landing");
		const float T1DmgAfter = Round->News.DamageByTowerIndex.FindRef(T1->Index);
		const float T2DmgAfter = Round->News.DamageByTowerIndex.FindRef(T2->Index);
		Expect(T1DmgAfter > T1DmgBefore + 1.f, "BalloonSeller landing damage must be credited to T1 (shifted to index 0)");
		Expect(T2DmgAfter <= T2DmgBefore + 0.1f, "BalloonSeller landing damage must NOT be miscredited to T2 (shifted to index 1)");
	}

	static void TestHeldOrWreckedCarDoesNotRecover()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 7703, "held_recover");
		if (!World || !Round || !Car || !Car->Map) return;

		StepWorld(World, 0.2f);
		const FVector StartAt = Car->GetActorLocation();
		const FVector Oob(Car->Map->PlayMin.X - 500.f, StartAt.Y, StartAt.Z);

		// 1. A held car placed out of bounds (or in deep water) must not trigger Recover() while held.
		Car->PlaceAt(Oob, FVector::ForwardVector, 0.f);
		Car->HoldAt(Oob);
		const int32 RecBeforeHeld = Car->Recoveries;
		const int32 DipsBeforeHeld = Car->Dips;
		StepWorld(World, 0.2f);
		Expect(Car->Recoveries == RecBeforeHeld, "held car out of bounds must not trigger Recover()");
		Expect(Car->Dips == DipsBeforeHeld, "held car must not increment Dips");
		Expect(FVector::Dist2D(Car->GetActorLocation(), Oob) < 100.f, "held car must stay at HoldSpot");
		Car->LetGo();

		// 2. A wrecked car out of bounds / in deep water must not trigger Recover() or increment Dips.
		Car->PlaceAt(Oob, FVector::ForwardVector, 0.f);
		Car->SetWrecked(true);
		const int32 RecBeforeWreck = Car->Recoveries;
		const int32 DipsBeforeWreck = Car->Dips;
		StepWorld(World, 0.2f);
		Expect(Car->Recoveries == RecBeforeWreck, "wrecked car out of bounds must not trigger Recover()");
		Expect(Car->Dips == DipsBeforeWreck, "wrecked car must not increment Dips");
		Car->SetWrecked(false);

		// 3. A free floating (Moon) car that drifts out of bounds must STILL recover.
		FMapForces FloatPlace;
		FloatPlace.bFloat = true;
		Car->SetPlace(FloatPlace);
		Car->PlaceAt(Oob, FVector::ForwardVector, 0.f);
		const int32 RecBeforeFloat = Car->Recoveries;
		StepWorld(World, 0.2f);
		Expect(Car->Recoveries > RecBeforeFloat, "free floating car out of bounds must still recover");
	}

	static void TestWhistlerRescueAndGarageHold()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 7704, "whistler_garage");
		if (!World || !Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();

		// Build a LifeguardPost upgraded to Rescue Tier 6 so Whistler can rescue the car once.
		ATowerActor* LG = nullptr;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
		{
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "LifeguardPost"))
			{
				LG = Round->Build(s, "LifeguardPost");
				if (LG) break;
			}
		}
		Expect(LG != nullptr, "built LifeguardPost for rescue test");
		if (!LG) return;
		while (LG->Tier[1] < 6 && LG->CanUpgrade(1)) LG->Upgrade(1);
		Expect(LG->Tier[1] == 6, "LifeguardPost upgraded to Rescue Tier 6");

		// 1. Place damaged car inside the tank garage so Garage() starts holding it.
		const FVector2f Tank = Round->Map().Tank;
		const double Floor = Round->WaterTank ? Round->WaterTank->GetActorLocation().Z : Car->GetActorLocation().Z;
		const FVector GaragePos(Tank.X, Tank.Y, Floor + 80.0);
		Round->Health = Round->MaxHealth * 0.4f;
		Round->RepairReady = -100.0;
		Car->PlaceAt(GaragePos, FVector::ForwardVector, 0.f);
		StepWorld(World, 0.1f);
		Expect(Round->bInGarage && Car->bHeld, "car entered garage repair and is held");

		// Deal fatal damage while in the garage -> Whistler rescues the car.
		// Rescue must release the garage hold so the car is not dragged back to HoldSpot.
		Round->HurtCar(50000.f, TEXT("BossHit"));
		Expect(Round->GetPhase() != ERoundPhase::Lost && Round->Health > 0.f, "Whistler rescued the car");
		Expect(!Round->bInGarage, "Whistler rescue must cancel active garage repair");
		Expect(!Car->bHeld, "Whistler rescue must release held car");

		// 2. Garage() must not grab a car that is already held by another system (e.g. bale/boss grab).
		Round->Health = Round->MaxHealth * 0.4f;
		Round->RepairReady = -100.0;
		Car->PlaceAt(GaragePos, FVector::ForwardVector, 0.f);
		Car->HoldAt(GaragePos);
		StepWorld(World, 0.1f);
		Expect(!Round->bInGarage, "garage must not grab a car that is already held");
		Car->LetGo();

		// 3. Garage() must not grab a flying car (GiantFan circus flight).
		Car->PlaceAt(GaragePos, FVector::ForwardVector, 0.f);
		Round->FlyUntil = Round->Crowd()->Clock() + 5.0;
		Car->SetAir(1.f, true);
		StepWorld(World, 0.1f);
		Expect(!Round->bInGarage && !Car->bHeld, "garage must not grab a flying car");

		// 4. A rescue on the open road lets go of nothing, because nothing holds the car.
		Round->FlyUntil = 0; Car->SetAir(1.f, false);
		FWhistler::RescueAgain(*Round);
		Round->LaunchedBy = LG->Index;
		Round->HurtCar(50000.f, TEXT("BossHit"));
		Expect(Round->GetPhase() != ERoundPhase::Lost && Round->Health > 0.f, "Whistler rescued the free car");
		Expect(Round->LaunchedBy == LG->Index, "a rescue on the open road must not end what the car was doing");
	}

	static void TestHeldCarBlocksTrickAndGeyserAndShortHopClearsLaunch()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 7705, "trick_geyser_launch");
		if (!World || !Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.2f);
		Round->Crowd()->Clear();

		// 1. Pressing a car trick while the car is held must be refused (must not start CrowdSurf / ParasolBrake / etc.).
		const FVector At = Car->GetActorLocation();
		Car->HoldAt(At);
		StepWorld(World, 0.05f);
		Expect(!Round->Trick.Press(*Round) && !Round->Trick.IsOn(), "car trick must not activate while car is held");

		// 2. An AGeyser under a held car must not launch it.
		AGeyser* Geyser = World->SpawnActor<AGeyser>();
		Geyser->SetActorLocation(At);
		Geyser->Cooldown = 0.f;
		StepWorld(World, 0.1f);
		Expect(Geyser->Cooldown <= 0.f, "geyser must not launch a held car");
		Geyser->Destroy();
		Car->LetGo();

		// 3. A short hop (AirTime <= 0.8s) after a GiantFan wind-tunnel launch must clear LaunchedBy,
		// so an unrelated later jump does not detonate LaunchBlastDamage.
		ATowerActor* Fan = Round->Build(0, "GiantFan");
		Expect(Fan != nullptr, "built GiantFan");
		if (!Fan) return;
		while (Fan->Tier[1] < 4 && Fan->CanUpgrade(1)) Fan->Upgrade(1);
		Expect(Fan->Stat("LaunchBlastDamage") > 0.f, "GiantFan upgraded to Tailwind 4 (LaunchBlastDamage > 0)");
		Round->LaunchedBy = Fan->Index;

		FBuggyLanding ShortHop;
		ShortHop.AirTime = 0.4f;
		Round->CarLanded(ShortHop, 0.f);
		Expect(Round->LaunchedBy == INDEX_NONE, "short hop after wind-tunnel launch must clear LaunchedBy");

		// Spawn a surfer right next to the car and simulate an unrelated later big jump.
		FSurfer& Near = Round->Crowd()->Spawn("Surfer", 0, 10.f, 0.f, 1.f, 1.f);
		Near.Pos = Near.Was = At;
		Near.Health = Near.MaxHealth = 5000.f;
		const int32 NearId = Near.Id;
		FBuggyLanding LaterJump;
		LaterJump.AirTime = 1.5f;
		Round->CarLanded(LaterJump, 0.f);
		const FSurfer* After = Round->Crowd()->Find(NearId, true);
		Expect(After && FMath::IsNearlyEqual(After->Health, After->MaxHealth, 0.01f),
			"unrelated later jump must not trigger stale GiantFan LaunchBlastDamage");
	}

	static void TestCrowdFastRoamMatchesSerialSafeWay()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 7706, "crowdfast_safeway");
		if (!World || !Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		ACrowd* Crowd = Round->Crowd();
		Crowd->Clear();
		const FWalkGrid& Grid = Crowd->Grid;

		// Find a real walkable cell on Coast where smoothed Grid.Way points across an unwalkable step/wall
		// (where CrowdWalk::Heading falls back to Grid.Escape via Safe(Way)).
		FVector2f EdgeSpot = FVector2f::ZeroVector;
		bool bFound = false;
		const FVector2f Tank = Round->Map().Tank;
		const FVector CarPos = Car->GetActorLocation();
		const FVector2f CarFlat((float)CarPos.X, (float)CarPos.Y);
		for (int32 gx = 2; gx < Grid.Width() - 2 && !bFound; ++gx)
		{
			for (int32 gy = 2; gy < Grid.Height() - 2 && !bFound; ++gy)
			{
				const FVector2f P = Grid.Fine.Middle(gx + gy * Grid.Width());
				if (!Grid.CanWalk(P)) continue;
				if (FVector2f::Distance(P, Tank) < 4000.f || FVector2f::Distance(P, CarFlat) < 3500.f) continue;
				const FVector2f Way = Grid.Way(INDEX_NONE, P);
				if (Way.IsNearlyZero()) continue;
				if (Grid.CanWalk(P + Way * 50.f) && Grid.CanWalk(P + Way * 100.f)) continue;
				const FVector2f Esc = Grid.Escape(INDEX_NONE, P);
				if (Esc.IsNearlyZero() || !Grid.CanWalk(P + Esc * 50.f) || !Grid.CanWalk(P + Esc * 100.f)) continue;
				if ((Way | Esc) < 0.7f)
				{
					EdgeSpot = P;
					bFound = true;
				}
			}
		}
		Expect(bFound, "Coast WalkGrid has a walkable boundary cell where smoothed Way cuts across an unwalkable cell");
		if (!bFound) return;

		const auto RunOne = [&](bool bFast) -> FVector2f
		{
			Crowd->Clear();
			const bool bWasFast = FCrowdFast::bEnabled;
			FCrowdFast::bEnabled = bFast;
			FSurfer& S = Crowd->Spawn("Surfer", 0, 10.f, 0.f, 1.f, 1.f);
			const int32 Id = S.Id;
			S.bFree = true;
			S.Gate = INDEX_NONE;
			S.Mood = ESurferMood::Roam;
			S.Pos = S.Was = FVector(EdgeSpot.X, EdgeSpot.Y, Crowd->Ground(EdgeSpot, Grid.HeightAt(EdgeSpot) + 100.f) + S.Lift);
			S.StuckAt = EdgeSpot;
			S.StuckTime = 0.f;
			S.Look = 0.5f;
			S.Left = 50.f;
			StepWorld(World, 0.25f);
			const FSurfer* After = Crowd->Find(Id, true);
			const FVector2f End = After ? After->Flat() : EdgeSpot;
			FCrowdFast::bEnabled = bWasFast;
			return End;
		};

		const FVector2f SerialEnd = RunOne(false);
		const FVector2f FastEnd = RunOne(true);
		const float Diff = FVector2f::Distance(SerialEnd, FastEnd);
		Expect(Grid.CanWalk(FastEnd), "CrowdFast Roam must stay on walkable ground like serial CrowdWalk");
		Expect(Diff < 25.f, "CrowdFast Roam must match serial Safe(Way) fallback (diff=" + std::to_string(Diff) + " cm)");
	}

	static void TestRacePlaceForcesCombine()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 7707, "race_place_combine");
		if (!World || !Car) return;

		const bool bWasFast = FRaceFeel::bFast;
		const float WasLonger = FRaceFeel::LongerNow;
		FRaceFeel::bFast = true;
		FRaceFeel::LongerNow = FRaceFeel::UsualLonger;

		ARaceGameMode* GM = World->SpawnActor<ARaceGameMode>();
		World->Mode_ = GM;
		ARaceTrack* Track = World->SpawnActor<ARaceTrack>();
		ARaceDirector* Director = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		GM->Director = Director;
		Director->Track = Track;
		Director->Phase = ERacePhase::Race;
		Director->PlayerId = 0;

		ARaceRival* Rival = World->SpawnActorDeferred<ARaceRival>(ARaceRival::StaticClass(), FTransform::Identity);
		Director->Racers.SetNum(2);
		FRacer& Me = Director->Racers[0];
		Me.Id = 0; Me.Car = Car; Me.bPlayer = true; Me.Spot.Cut = -1; Me.Spot.Above = 0.f; Me.Spot.Dir = FVector::ForwardVector;
		FRacer& Bot = Director->Racers[1];
		Bot.Id = 1; Bot.Rival = Rival; Bot.bPlayer = false; Bot.Spot.Cut = -1; Bot.Spot.Above = 0.f; Bot.Spot.Dir = FVector::ForwardVector;

		// 1. AbandonShip: ShipDishes belt (130..235 m) lies inside the leaning ship (66..1875 m).
		// Both tick orders must preserve belt Carry.X AND ship lean Pull.Y + Carry.Y on player and rival.
		Track->TrackName = "AbandonShip";
		ARaceBelts* ShipBelts = World->SpawnActor<ARaceBelts>();
		ShipBelts->Belts = ARaceBelts::Read("AbandonShip");
		Expect(ShipBelts->Belts.Num() > 0, "AbandonShip loaded ShipDishes belt");
		ARaceLean* Lean = World->SpawnActor<ARaceLean>();
		Lean->Clock = 6.f; // quarter period of 24s = peak lean angle
		Me.Spot.S = Bot.Spot.S = FRaceFeel::Station(180.f);
		Me.Spot.U = Bot.Spot.U = -5.5f;

		const auto CheckAbandonShip = [&](const char* OrderLabel, bool bBeltsFirst)
		{
			for (int32 i = 0; i < 20; ++i)
			{
				Lean->Clock = 6.f;
				if (bBeltsFirst) { ShipBelts->Tick(1.f / 60.f); Lean->Tick(1.f / 60.f); }
				else { Lean->Tick(1.f / 60.f); ShipBelts->Tick(1.f / 60.f); }
			}
			const FMapForces& CarF = Car->GetMapForces();
			const FMapForces& BotF = Rival->Sim.Place;
			Expect(CarF.Carry.X > 200.f, std::string("AbandonShip ") + OrderLabel + ": player lost belt Carry.X (" + std::to_string(CarF.Carry.X) + ")");
			Expect(FMath::Abs(CarF.Pull.Y) > 40.f, std::string("AbandonShip ") + OrderLabel + ": player lost lean Pull.Y (" + std::to_string(CarF.Pull.Y) + ")");
			Expect(FMath::Abs(CarF.Carry.Y) > 20.f, std::string("AbandonShip ") + OrderLabel + ": player lost lean Carry.Y (" + std::to_string(CarF.Carry.Y) + ")");
			Expect(BotF.Carry.X > 200.f, std::string("AbandonShip ") + OrderLabel + ": rival lost belt Carry.X (" + std::to_string(BotF.Carry.X) + ")");
			Expect(FMath::Abs(BotF.Pull.Y) > 40.f, std::string("AbandonShip ") + OrderLabel + ": rival lost lean Pull.Y (" + std::to_string(BotF.Pull.Y) + ")");
			Expect(FMath::Abs(BotF.Carry.Y) > 20.f, std::string("AbandonShip ") + OrderLabel + ": rival lost lean Carry.Y (" + std::to_string(BotF.Carry.Y) + ")");
		};
		CheckAbandonShip("Belts->Lean", true);
		CheckAbandonShip("Lean->Belts", false);
		ShipBelts->Destroy();
		Lean->Destroy();

		// 2. BlackRun: RunCarpetA (740..868 m) shares the track with AFadingAir.
		// AFadingAir must not wipe out belt Carry.X, and belts must not wipe out AirGravity.
		Track->TrackName = "BlackRun";
		ARaceBelts* RunBelts = World->SpawnActor<ARaceBelts>();
		RunBelts->Belts = ARaceBelts::Read("BlackRun");
		Expect(RunBelts->Belts.Num() > 0, "BlackRun loaded Magic Carpet belts");
		AFadingAir* Air = World->SpawnActor<AFadingAir>();
		const float SavedFadeFrom = AFadingAir::Num("FadeFrom");
		AFadingAir::SetNum("FadeFrom", 700.f); // also test overlap where both fade and carpet are active
		Me.Spot.S = Bot.Spot.S = FRaceFeel::Station(800.f);
		Me.Spot.U = Bot.Spot.U = 6.f;

		const auto CheckBlackRun = [&](const char* OrderLabel, bool bBeltsFirst)
		{
			for (int32 i = 0; i < 20; ++i)
			{
				if (bBeltsFirst) { RunBelts->Tick(1.f / 60.f); Air->Tick(1.f / 60.f); }
				else { Air->Tick(1.f / 60.f); RunBelts->Tick(1.f / 60.f); }
			}
			const FMapForces& CarF = Car->GetMapForces();
			const FMapForces& BotF = Rival->Sim.Place;
			Expect(CarF.Carry.X > 200.f, std::string("BlackRun ") + OrderLabel + ": player lost carpet Carry.X (" + std::to_string(CarF.Carry.X) + ")");
			Expect(CarF.AirGravity < 0.99f, std::string("BlackRun ") + OrderLabel + ": player lost AirGravity (" + std::to_string(CarF.AirGravity) + ")");
			Expect(BotF.Carry.X > 200.f, std::string("BlackRun ") + OrderLabel + ": rival lost carpet Carry.X (" + std::to_string(BotF.Carry.X) + ")");
			Expect(BotF.AirGravity < 0.99f, std::string("BlackRun ") + OrderLabel + ": rival lost AirGravity (" + std::to_string(BotF.AirGravity) + ")");
		};
		CheckBlackRun("Belts->Air", true);
		CheckBlackRun("Air->Belts", false);

		AFadingAir::SetNum("FadeFrom", SavedFadeFrom);
		FRaceFeel::LongerNow = WasLonger;
		FRaceFeel::bFast = bWasFast;
	}

	static void TestTowHookForgetsInFlightShots()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 601, "tow_uaf");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();
		Car->DriveThis("TowTruck");
		Round->ResetTrick();
		FTow::Forget();

		int32 Site = INDEX_NONE, BestRoad = 0; float BestAlong = 20.f;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
		{
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "WaterCannon"))
			{
				const FTowerSite& St = Round->Map().Sites[s];
				for (int32 r = 0; r < St.Near.Num(); ++r)
					if (St.Near[r].X < 25.f) { Site = s; BestRoad = r; BestAlong = St.Near[r].Y; break; }
				if (Site != INDEX_NONE) break;
			}
		}
		Expect(Site != INDEX_NONE, "tow_uaf: found water cannon site near road");
		if (Site == INDEX_NONE) return;
		ATowerActor* Cannon = Round->Build(Site, "WaterCannon");
		if (!Cannon) { Expect(false, "tow_uaf: built water cannon"); return; }

		FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", BestRoad, BestAlong, 0.f, 10.f, 0.1f);
		Round->Crowd()->Stop(S, 10.f, false);
		++Round->WaveSize;

		bool bHasShot = false;
		for (int32 i = 0; i < 180 && !bHasShot; ++i)
		{
			World->Step(1.f / 60.f);
			for (const FFxShot& Shot : Round->Fx()->Shots) if (Shot.FiredBy == Cannon) { bHasShot = true; break; }
		}
		Expect(bHasShot, "tow_uaf: water cannon fired an in-flight shot");
		if (!bHasShot) return;

		Expect(FTow::Hook(*Round, *Cannon), "tow_uaf: tow truck hooked water cannon");
		bool bDangling = false;
		for (const FFxShot& Shot : Round->Fx()->Shots) if (Shot.FiredBy == Cannon) { bDangling = true; break; }
		Expect(!bDangling, "tow_uaf: FxField::Shots still holds in-flight shot referencing destroyed tower after FTow::Hook");
		StepWorld(World, 0.6f);
	}

	static void TestMergedTowerKeepsDirectDamage()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 602, "merged_dmg");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "WaterCannon", "Decoy", SiteA, SiteB);
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) { Expect(false, "merged_dmg: linked sites"); return; }
		ATowerActor* Cannon = Round->Build(SiteA, "WaterCannon");
		ATowerActor* Decoy = Round->Build(SiteB, "Decoy");
		if (!Cannon || !Decoy) { Expect(false, "merged_dmg: build failed"); return; }
		while (Cannon->Tier[0] < 6 && Cannon->CanUpgrade(0)) Cannon->Upgrade(0);
		while (Decoy->Tier[0] < 6 && Decoy->CanUpgrade(0)) Decoy->Upgrade(0);
		Round->LinkTowers();
		ATowerActor* Merged = MergedTowers::Merge(*Round, *Cannon, *Decoy);
		if (!Merged) { Expect(false, "merged_dmg: merge DunkTank failed"); return; }

		World->Step(1.f / 60.f);
		Merged->HurtTower(100.f);
		World->Step(1.f / 60.f);
		const float Before = Merged->Health;
		// Direct hit on the merged tower while Decoy self-repairs in the same frame.
		Merged->HurtTower(250.f);
		World->Step(1.f / 60.f);
		Expect(Merged->Health < Before - 200.f, "merged_dmg: direct hit on DunkTank was erased by Decoy self-repair (before=" + std::to_string(Before) + " after=" + std::to_string(Merged->Health) + ")");

		// A boss's blow around it reaches both halves and the whole. That is two towers' worth, not three.
		Merged->Repair(); Cannon->Repair(); Decoy->Repair();
		World->Step(1.f / 60.f);
		const float Full = Merged->Health;
		for (ATowerActor* X : { Cannon, Decoy, Merged }) X->Health -= 60.f;
		World->Step(1.f / 60.f);
		Expect(FMath::IsNearlyEqual(Full - Merged->Health, 120.f, 15.f), "merged_dmg: a blow around it counts for two towers (" + std::to_string(Full - Merged->Health) + ")");
		// A cure for everything around gives a share of the health once.
		for (ATowerActor* X : { Cannon, Decoy, Merged }) X->Health = X->MaxHealth * .4f;
		static_cast<FMergedAct*>(Merged->Character())->SyncedHealth = Merged->Health;
		for (ATowerActor* X : { Cannon, Decoy, Merged }) X->Health += X->MaxHealth * .3f;
		World->Step(1.f / 60.f);
		Expect(FMath::IsNearlyEqual(Merged->Health / Merged->MaxHealth, .7f, .02f), "merged_dmg: a cure for everything heals it once (" + std::to_string(Merged->Health / Merged->MaxHealth) + ")");
		Merged->HurtTower(Merged->MaxHealth * 2.f);
		World->Step(1.f / 60.f);
		Expect(Merged->IsBroken() && Cannon->IsBroken() && Decoy->IsBroken(), "merged_dmg: a deadly hit on the whole knocks out all three");
	}

	static void TestMergedTowerWhistlerHealAndRepair()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 603, "merged_whistler");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "WaterCannon", "Freezer", SiteA, SiteB);
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) { Expect(false, "merged_whistler: no sites"); return; }
		ATowerActor* TA = Round->Build(SiteA, "WaterCannon");
		ATowerActor* TB = Round->Build(SiteB, "Freezer");
		if (!TA || !TB) { Expect(false, "merged_whistler: build failed"); return; }
		while (TA->Tier[0] < 6 && TA->CanUpgrade(0)) TA->Upgrade(0);
		while (TB->Tier[0] < 6 && TB->CanUpgrade(0)) TB->Upgrade(0);
		Round->LinkTowers();
		ATowerActor* Merged = MergedTowers::Merge(*Round, *TA, *TB);
		if (!Merged) { Expect(false, "merged_whistler: merge failed"); return; }

		const FVector Mid = Merged->GetActorLocation();
		ATowerActor* Whistler = nullptr;
		for (int32 s = 0; s < Round->Map().Sites.Num() && !Whistler; ++s)
		{
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "LifeguardPost") &&
				FVector::Dist2D(Round->Map().Sites[s].Where, Mid) < 2500.f)
				Whistler = Round->Build(s, "LifeguardPost");
		}
		for (float Rad = 1600.f; Rad <= 2600.f && !Whistler; Rad += 250.f)
			for (int32 k = 0; k < 48 && !Whistler; ++k)
			{
				const FBuildSpot Sp = FBuildRules::Check(*Round, FVector2f(Mid.X + FMath::Cos(k * PI / 24.f) * Rad, Mid.Y + FMath::Sin(k * PI / 24.f) * Rad), "LifeguardPost");
				if (Sp.bOk && Sp.Square == INDEX_NONE) Whistler = Round->BuildAt(Sp, "LifeguardPost");
			}
		if (!Whistler) { Expect(false, "merged_whistler: built Whistler beside merged tower"); return; }
		Whistler->Upgrade(1); // Rescue 1 -> HealPerSecond = 2
		const float HealRate = Whistler->Stat("HealPerSecond");
		Expect(HealRate > 0.f && FVector::Dist2D(Whistler->GetActorLocation(), Mid) <= Whistler->Stat("RepairRadius") * 100.f,
			"merged_whistler: Whistler within RepairRadius");

		World->Step(1.f / 60.f);
		Merged->HurtTower(120.f);
		World->Step(1.f / 60.f);
		const float StartHp = Merged->Health;
		StepWorld(World, 2.0f);
		const float Gained = Merged->Health - StartHp;
		Expect(Gained > HealRate * 1.5f && Gained <= HealRate * 2.0f * 1.25f,
			"merged_whistler: Whistler heal rate on merged tower wrong (expected ~" + std::to_string(HealRate * 2.f) + ", got " + std::to_string(Gained) + ")");

		const float BeforeHit = Merged->Health;
		Merged->HurtTower(80.f);
		World->Step(1.f / 60.f);
		Expect(Merged->Health < BeforeHit - 60.f, "merged_whistler: direct hit erased while Whistler heals");

		Merged->HurtTower(Merged->MaxHealth + 100.f);
		Expect(Merged->IsBroken() && TA->IsBroken() && TB->IsBroken(), "merged_whistler: all three knocked out");
		TA->Repair();
		Expect(!Merged->IsBroken() && !TB->IsBroken(), "merged_whistler: repairing hidden half must repair Whole and other half");

		while (Whistler->Tier[1] < 6 && Whistler->CanUpgrade(1)) Whistler->Upgrade(1);
		Car->DriveThis("TowTruck"); Round->ResetTrick(); FTow::Forget();
		int32 TowSite = INDEX_NONE;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "WaterCannon")) { TowSite = s; break; }
		ATowerActor* Towed = TowSite != INDEX_NONE ? Round->Build(TowSite, "WaterCannon") : nullptr;
		if (Towed && FTow::Hook(*Round, *Towed))
		{
			const int32 RepairsBefore = FWhistler::Repairs;
			Round->HurtCar(Round->Health + 1000.f); // triggers Rescue 6 BringBack
			StepWorld(World, 0.2f);
			Expect(FWhistler::Repairs == RepairsBefore, "merged_whistler: Whistler BringBack repaired a healthy towed tower");
		}
	}

	static void TestMaxVolumeTapesSurviveSell()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 605, "max_sell");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "WaterCannon", "MaxVolume", SiteA, SiteB);
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) { Expect(false, "max_sell: linked sites"); return; }
		ATowerActor* Cannon = Round->Build(SiteA, "WaterCannon");
		ATowerActor* Max = Round->Build(SiteB, "MaxVolume");
		if (!Cannon || !Max) { Expect(false, "max_sell: build failed"); return; }
		while (Max->Tier[1] < 5 && Max->CanUpgrade(1)) Max->Upgrade(1); // Podcast
		Round->LinkTowers();

		int32 BestRoad = 0; float BestAlong = 20.f; float BestD = 1e9f;
		for (int32 r = 0; r < Cannon->Site->Near.Num(); ++r)
			if (Cannon->Site->Near[r].X < BestD) { BestD = Cannon->Site->Near[r].X; BestRoad = r; BestAlong = Cannon->Site->Near[r].Y; }
		for (int32 i = 0; i < 6; ++i)
		{
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", BestRoad, BestAlong + float(i) * 0.5f, 0.f, 50.f, 0.1f);
			Round->Crowd()->Stop(S, 15.f, false);
		}
		Round->WaveSize += 6;
		StepWorld(World, 2.0f);

		const float RateBefore = Cannon->Rate;
		const float BoostBefore = FMax::Boost(*Round, { Cannon->Index, NAME_None });
		Expect(RateBefore > 1.05f && BoostBefore > 1.05f, "max_sell: Cannon received a tape before selling Max");
		if (RateBefore <= 1.05f || BoostBefore <= 1.05f) return;

		Round->RemoveTower(*Max);
		Round->LinkTowers();
		StepWorld(World, 0.1f);
		const float BoostAfter = FMax::Boost(*Round, { Cannon->Index, NAME_None });
		Expect(Cannon->Rate > 1.05f && BoostAfter > 1.05f, "max_sell: selling Max Volume wiped Cannon's active tape");
	}

	static void TestClamDividendAndAffordableSkipMergedHalves()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 606, "clam_merged");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "WaterCannon", "Freezer", SiteA, SiteB);
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) { Expect(false, "clam_merged: linked sites"); return; }
		ATowerActor* TA = Round->Build(SiteA, "WaterCannon");
		ATowerActor* TB = Round->Build(SiteB, "Freezer");
		if (!TA || !TB) { Expect(false, "clam_merged: build pair"); return; }
		while (TA->Tier[0] < 6 && TA->CanUpgrade(0)) TA->Upgrade(0);
		while (TB->Tier[0] < 6 && TB->CanUpgrade(0)) TB->Upgrade(0);
		Round->LinkTowers();
		ATowerActor* Merged = MergedTowers::Merge(*Round, *TA, *TB);
		if (!Merged) { Expect(false, "clam_merged: merge failed"); return; }

		// 30 XP is below the cheapest new tower (45) but equals a hidden half's tier-1 upgrade (30).
		Round->Xp = 30;
		Expect(!Round->HasAffordable(), "clam_merged: HasAffordable returned true for an un-upgradeable hidden merged half");

		Round->Xp = 50000;
		int32 SiteC = INDEX_NONE;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "Bank")) { SiteC = s; break; }
		ATowerActor* Clam = SiteC != INDEX_NONE ? Round->Build(SiteC, "Bank") : nullptr;
		if (!Clam) { Expect(false, "clam_merged: built Clamantha"); return; }
		while (Clam->Tier[0] < 6 && Clam->CanUpgrade(0)) Clam->Upgrade(0);
		while (Clam->Tier[1] < 2 && Clam->CanUpgrade(1)) Clam->Upgrade(1);
		Round->LinkTowers();
		StepWorld(World, 0.5f);
		Expect(!TA->bFree && !TB->bFree, "clam_merged: Clamantha Dividend put bFree on hidden merged half");
	}

	static void TestKickerDoesNotFireWhileKnockedOut()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 607, "kicker_ko");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 Site = INDEX_NONE, BestRoad = 0; float BestAlong = 20.f;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
		{
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "RampTower"))
			{
				const FTowerSite& St = Round->Map().Sites[s];
				for (int32 r = 0; r < St.Near.Num(); ++r)
					if (St.Near[r].X < 25.f) { Site = s; BestRoad = r; BestAlong = St.Near[r].Y; break; }
				if (Site != INDEX_NONE) break;
			}
		}
		ATowerActor* Kicker = Site != INDEX_NONE ? Round->Build(Site, "RampTower") : nullptr;
		if (!Kicker) { Expect(false, "kicker_ko: built Kicker"); return; }
		while (Kicker->Tier[1] < 3 && Kicker->CanUpgrade(1)) Kicker->Upgrade(1); // Kickboxer 3 -> KickEvery
		FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", BestRoad, BestAlong, 0.f, 20.f, 0.1f);
		Round->Crowd()->Stop(S, 10.f, false);
		++Round->WaveSize;

		bool bKicking = false;
		for (int32 i = 0; i < 120 && !bKicking; ++i)
		{
			World->Step(1.f / 60.f);
			if (Kicker->Character() && Kicker->Character()->Playing("kick") >= 0.f) bKicking = true;
		}
		Expect(bKicking, "kicker_ko: Kicker started kick animation");
		Kicker->HurtTower(Kicker->MaxHealth + 100.f);
		Expect(Kicker->IsBroken(), "kicker_ko: Kicker is knocked out");
		const float HpAtKo = S.Health;
		for (int32 i = 0; i < 90; ++i)
		{
			Kicker->Animate(1.f / 60.f, false);
			World->Step(1.f / 60.f);
		}
		Expect(S.Health >= HpAtKo - 0.01f, "kicker_ko: knocked-out Kicker still kicked/dealt damage");
	}

	static void TestGlareFoghornFiresWithoutVisualShape()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 608, "glare_horn");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "Lighthouse", "WaterCannon", SiteA, SiteB);
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) { Expect(false, "glare_horn: linked sites"); return; }
		ATowerActor* Glare = Round->Build(SiteA, "Lighthouse");
		ATowerActor* Cannon = Round->Build(SiteB, "WaterCannon");
		if (!Glare || !Cannon) { Expect(false, "glare_horn: build failed"); return; }
		while (Glare->Tier[1] < 5 && Glare->CanUpgrade(1)) Glare->Upgrade(1); // Lookout 5 -> HornEvery
		Expect(Glare->Stat("HornEvery") > 0.f, "glare_horn: HornEvery > 0");

		int32 BestRoad = 0; float BestAlong = 20.f; float BestD = 1e9f;
		for (int32 r = 0; r < Glare->Site->Near.Num(); ++r)
			if (Glare->Site->Near[r].X < BestD) { BestD = Glare->Site->Near[r].X; BestRoad = r; BestAlong = Glare->Site->Near[r].Y; }
		FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", BestRoad, BestAlong, 0.f, 100.f, 0.1f);
		Round->Crowd()->Stop(S, 15.f, false);
		++Round->WaveSize;

		const int32 HonksBefore = FGlare::Honks;
		const bool bWasNoParts = FSpeedLab::bNoTowerParts;
		FSpeedLab::bNoTowerParts = true;
		StepWorld(World, 2.0f);
		FSpeedLab::bNoTowerParts = bWasNoParts;
		Expect(FGlare::Honks > HonksBefore, "glare_horn: foghorn never fired when visual Shape() was skipped");
	}

	static void TestStormGridSkipsMergedHalves()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 609, "storm_grid");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 SiteA = INDEX_NONE, SiteB = INDEX_NONE;
		FindLinkedSites(*Round, "WaterCannon", "Freezer", SiteA, SiteB);
		if (SiteA == INDEX_NONE || SiteB == INDEX_NONE) { Expect(false, "storm_grid: linked sites"); return; }
		ATowerActor* TA = Round->Build(SiteA, "WaterCannon");
		ATowerActor* TB = Round->Build(SiteB, "Freezer");
		if (!TA || !TB) { Expect(false, "storm_grid: build failed"); return; }
		while (TA->Tier[0] < 6 && TA->CanUpgrade(0)) TA->Upgrade(0);
		while (TB->Tier[0] < 6 && TB->CanUpgrade(0)) TB->Upgrade(0);
		Round->LinkTowers();
		ATowerActor* Merged = MergedTowers::Merge(*Round, *TA, *TB);
		if (!Merged) { Expect(false, "storm_grid: merge failed"); return; }

		// Build an idle tower far away, and spawn surfers near Merged so Far plugs into Merged (not TA or TB).
		int32 FarSite = INDEX_NONE; float BestDist = 0.f;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
		{
			if (Round->TowerAt(s) || !TowerFit::Fits(*Round, Round->Map().Sites[s], "WaterCannon")) continue;
			const float D = float(FVector::Dist2D(Round->Map().Sites[s].Where, Merged->GetActorLocation()));
			if (D > BestDist) { BestDist = D; FarSite = s; }
		}
		ATowerActor* Far = FarSite != INDEX_NONE ? Round->Build(FarSite, "WaterCannon") : nullptr;
		if (!Far) { Expect(false, "storm_grid: built far tower"); return; }

		int32 MergeRoad = 0; float MergeAlong = 20.f; float MinR = 1e9f;
		for (int32 r = 0; r < Merged->Site->Near.Num(); ++r)
			if (Merged->Site->Near[r].X < MinR) { MinR = Merged->Site->Near[r].X; MergeRoad = r; MergeAlong = Merged->Site->Near[r].Y; }
		FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", MergeRoad, MergeAlong, 0.f, 50.f, 0.1f);
		Round->Crowd()->Stop(S, 15.f, false);
		++Round->WaveSize;

		Round->Arms()->Load.Give("StormGrid", 1);
		Round->Arms()->Refresh();
		Car->PlaceAt(Merged->GetActorLocation() + FVector(300, 0, 100), FVector(1, 0, 0));
		StepWorld(World, 3.0f);

		const int32* FarExit = FPluggedIn::Exits.Find(Far->Index);
		Expect(FarExit && *FarExit == Merged->Index, "storm_grid: idle far tower must plug into Merged, not hidden half");
		bool bHalfExit = false;
		for (const auto& P : FPluggedIn::Exits) if (P.Value == TA->Index || P.Value == TB->Index) bHalfExit = true;
		Expect(!bHalfExit, "storm_grid: FPluggedIn used hidden merged half as exit tower");
	}

	static void TestFlamingoKeepsCooldownInDenseCrowd()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 610, "flamingo_dense");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		Round->Arms()->Load.Give("InflatableFlamingo", 1); // 1 bird so any repeat hit within RestFor is the same bird
		Round->Arms()->Refresh();
		const FVector C = Car->GetActorLocation();
		const int32 Road = 0;
		const float Along = Round->Map().Roads[Road].Closest(FVector2f(C.X, C.Y));
		const FVector2f RoadPt = Round->Map().Roads[Road].At(Along);
		Car->PlaceAt(FVector(RoadPt.X, RoadPt.Y, Round->Crowd()->Ground(RoadPt, C.Z + 200.f) + 80.f), FVector(1, 0, 0));
		StepWorld(World, 2.0f);
		const FVector CarPos = Car->GetActorLocation();
		const float OrbitR = Round->Arms()->MakeShot("InflatableFlamingo").Reach;
		const float StartDeg = Round->Arms()->BirdTurn;

		// Pack 240 surfers into the 60-degree arc right ahead of the single bird so >200 are hit within 0.5s (< RestFor = 1.2s).
		TArray<int32> Ids;
		for (int32 i = 0; i < 240; ++i)
		{
			const float Ang = FMath::DegreesToRadians(StartDeg + 5.f + float(i) * (50.f / 240.f));
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", Road, Along, 0.f, 500.f, 0.f);
			S.Pos = CarPos + FVector(FMath::Cos(Ang) * OrbitR, FMath::Sin(Ang) * OrbitR, 0.f);
			S.Pos.Z = Round->Crowd()->Ground(S.Flat(), CarPos.Z + 200.f);
			S.Health = S.MaxHealth = 100000.f;
			Round->Crowd()->Stop(S, 10.f, false);
			Ids.Add(S.Id);
		}
		Round->WaveSize += 240;

		TMap<int32, float> PrevHp;
		TMap<int32, int32> HitCounts;
		for (int32 Id : Ids) if (const FSurfer* S = Round->Crowd()->Find(Id)) PrevHp.Add(Id, S->Health);
		for (int32 step = 0; step < 36; ++step) // 0.6s < RestFor (1.2s)
		{
			World->Step(1.f / 60.f);
			for (int32 Id : Ids)
				if (const FSurfer* S = Round->Crowd()->Find(Id); S && S->Health < PrevHp[Id] - 0.1f) { ++HitCounts.FindOrAdd(Id); PrevHp[Id] = S->Health; }
		}
		int32 MaxHits = 0;
		for (const auto& P : HitCounts) MaxHits = FMath::Max(MaxHits, P.Value);
		Expect(HitCounts.Num() > 210 && MaxHits <= 1, "flamingo_dense: surfer hit " + std::to_string(MaxHits) + " times within 0.6s (hit " + std::to_string(HitCounts.Num()) + ")");
	}

	static void TestSlipAndSlideKeepsCooldownInDenseCrowd()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 614, "slip_dense");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		Round->Arms()->Load.Give("SlipAndSlide", 1);
		Round->Arms()->Refresh();
		const FRoad& Rd = Round->Map().Roads[0];
		const float StartAlong = 20.f;
		const FVector2f P0 = Rd.At(StartAlong), Fwd = Rd.Forward(StartAlong);
		Car->PlaceAt(FVector(P0.X, P0.Y, Round->Crowd()->Ground(P0, 500.f) + 80.f), FVector(Fwd.X, Fwd.Y, 0));
		for (int32 s = 0; s < 12; ++s)
		{
			const FVector2f Pi = Rd.At(StartAlong + float(s) * 2.f);
			Car->PlaceAt(FVector(Pi.X, Pi.Y, Round->Crowd()->Ground(Pi, 500.f) + 80.f), FVector(Fwd.X, Fwd.Y, 0));
			World->Step(1.f / 60.f);
		}
		TArray<int32> Ids;
		for (int32 i = 0; i < 320; ++i)
		{
			const float A = StartAlong + 2.f + float(i % 20) * 0.9f;
			const float Off = float(i / 20 - 8) * 0.15f;
			const FVector2f Pt = Rd.At(A, Off);
			FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", 0, A, Off, 500.f, 0.f);
			S.Pos = FVector(Pt.X, Pt.Y, Round->Crowd()->Ground(Pt, 500.f));
			S.Health = S.MaxHealth = 100000.f;
			Round->Crowd()->Stop(S, 10.f, false);
			Ids.Add(S.Id);
		}
		Round->WaveSize += 320;

		TMap<int32, float> PrevHp;
		TMap<int32, int32> HitCounts;
		for (int32 Id : Ids) if (const FSurfer* S = Round->Crowd()->Find(Id)) PrevHp.Add(Id, S->Health);
		for (int32 step = 0; step < 21; ++step) // 0.35s < Portion (0.5s)
		{
			World->Step(1.f / 60.f);
			for (int32 Id : Ids)
				if (const FSurfer* S = Round->Crowd()->Find(Id); S && S->Health < PrevHp[Id] - 0.1f) { ++HitCounts.FindOrAdd(Id); PrevHp[Id] = S->Health; }
		}
		int32 MaxHits = 0;
		for (const auto& P : HitCounts) MaxHits = FMath::Max(MaxHits, P.Value);
		Expect(HitCounts.Num() > 300 && MaxHits <= 1, "slip_dense: surfer hit " + std::to_string(MaxHits) + " times within 0.35s");
	}

	static void TestWhistlerThrowReleasesSurvivingTwin()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 611, "whistler_twin");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		int32 Site = INDEX_NONE, BestRoad = 0; float BestAlong = 20.f;
		for (int32 s = 0; s < Round->Map().Sites.Num(); ++s)
		{
			if (!Round->TowerAt(s) && TowerFit::Fits(*Round, Round->Map().Sites[s], "LifeguardPost"))
			{
				const FTowerSite& St = Round->Map().Sites[s];
				for (int32 r = 0; r < St.Near.Num(); ++r)
					if (St.Near[r].X < 18.f) { Site = s; BestRoad = r; BestAlong = St.Near[r].Y; break; }
				if (Site != INDEX_NONE) break;
			}
		}
		ATowerActor* Whistler = Site != INDEX_NONE ? Round->Build(Site, "LifeguardPost") : nullptr;
		if (!Whistler) { Expect(false, "whistler_twin: built Whistler"); return; }
		Whistler->Upgrade(0); // BeachPatrol 1 -> CarryEvery = 5

		Round->Crowd()->Spawn("Twins", BestRoad, BestAlong, 0.f, 1.f, 0.1f);
		Round->WaveSize += 2;

		bool bSawSaved = false, bSawStuck = false;
		for (int32 step = 0; step < 720; ++step)
		{
			World->Step(1.f / 60.f);
			for (const FSurfer& S : Round->Crowd()->Surfers)
			{
				if (!S.bDead && S.Health < S.MaxHealth * 0.05f)
				{
					bSawSaved = true;
					if (S.Mood == ESurferMood::Held || S.bWhole) bSawStuck = true;
				}
			}
			if (bSawSaved) break;
		}
		Expect(bSawSaved, "whistler_twin: Whistler threw a Twin and Special.Saves kept it alive");
		Expect(!bSawStuck, "whistler_twin: surviving Twin stayed Held or kept stale bWhole after Whistler Throw");
	}

	static void TestFireSharksSkipsTargetKilledByPreviousBite()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 615, "shark_bite");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		Round->Arms()->Load.Give("SharkPack", 1);
		Round->Arms()->Refresh();
		StepWorld(World, 0.1f);
		const FVector C = Car->GetActorLocation();
		const float Along = Round->Map().Roads[0].Closest(FVector2f(C.X, C.Y));
		FSurfer& Fragile = Round->Crowd()->Spawn("Surfer", 0, Along, 0.f, 0.05f, 0.f);
		Fragile.Pos = C + FVector(300, 0, 0);
		Fragile.Pos.Z = Round->Crowd()->Ground(Fragile.Flat(), C.Z + 200.f);
		Fragile.Health = Fragile.MaxHealth = 1.f;
		Round->Crowd()->Stop(Fragile, 10.f, false);
		++Round->WaveSize;

		const FShot W = Round->Arms()->MakeShot("SharkPack");
		Expect(Round->Arms()->Sharks.Num() >= 1, "shark_bite: SharkPack spawned a shark");
		if (Round->Arms()->Sharks.IsEmpty()) return;
		AArsenal::FShark& K = Round->Arms()->Sharks[0];
		K.W = W; K.bBit = false; K.Target = Fragile.Id; K.Aim = Fragile.Pos;

		Round->Arms()->FireSharks(W);
		Expect(Fragile.bDead, "shark_bite: BiteNow killed fragile surfer");
		Expect(K.bBit || K.Target != Fragile.Id, "shark_bite: shark 0 was launched at a surfer just killed by its own BiteNow");
	}

	static void TestForgetTowerFixesIcedBy()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 604, "iced_by");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		ATowerActor* T0 = nullptr; ATowerActor* T1 = nullptr;
		for (int32 s = 0; s < Round->Map().Sites.Num() && (!T0 || !T1); ++s)
		{
			if (Round->TowerAt(s)) continue;
			if (!T0 && TowerFit::Fits(*Round, Round->Map().Sites[s], "WaterCannon")) T0 = Round->Build(s, "WaterCannon");
			else if (T0 && !T1 && TowerFit::Fits(*Round, Round->Map().Sites[s], "Freezer")) T1 = Round->Build(s, "Freezer");
		}
		if (!T0 || !T1) { Expect(false, "iced_by: built two towers"); return; }
		FSurfer& S = Round->Crowd()->Spawn("SurferKitchen", 0, 30.f, 0.f, 5.f, 0.1f);
		Round->Crowd()->Iced(S, 5.f, T1->Index);
		Expect(Round->Crowd()->CanIce(S, T1->Index) && !Round->Crowd()->CanIce(S, T0->Index), "iced_by: CanIce allows T1 and blocks T0 before removal");
		Round->RemoveTower(*T0);
		Expect(T1->Index == 0, "iced_by: T1 shifted to index 0");
		Expect(S.IcedBy == T1->Index && Round->Crowd()->CanIce(S, T1->Index), "iced_by: S.IcedBy shifted with T1");
	}

	static void TestFireBrigadeDoesNotHealWreckedCar()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 612, "brigade_wrecked");
		if (!Round || !Car) return;
		Round->StartWave();
		StepWorld(World, 0.1f);
		Round->Crowd()->Clear();
		Round->SkipQueue();

		Round->Arms()->Load.Give("FireBrigade", 1);
		Round->Arms()->Refresh();
		Round->Health = Round->MaxHealth * 0.5f;
		++FMergeNumbers::Asked;
		World->Step(1.f / 60.f);
		// Wreck the car while the bucket is in flight.
		Round->HurtCar(Round->Health + 1000.f);
		Expect(Round->IsOver() && Round->Health <= 0.f, "brigade_wrecked: car is wrecked and round is over");
		StepWorld(World, 2.0f);
		Expect(Round->Health <= 0.f, "brigade_wrecked: FireBrigade healed wrecked car after round ended");
	}

	static void TestRaceAutoGasRunUpAndEngine()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 901, "race_autogas");
		if (!Round || !Car) return;
		const bool bWasAutoGas = FGameSettings::Live.bAutoGas;
		FGameSettings::Live.bAutoGas = true;
		Car->bAutoDrive = false;
		Car->bHold = Car->bHeld = Car->bWrecked = Car->bWaits = false;
		Car->Wanted = FBuggyInput();
		Car->StillHeld = FBuggyInput();
		Car->ReadInput(1.f / 60.f);
		Car->MakeNoise(1.f / 60.f);
		Expect(Car->Sound && Car->Sound->Load.load() > 0.5f, "AutoGas must drive engine Load above 0.5, got " + std::to_string(Car->Sound ? Car->Sound->Load.load() : -1.f));

		ARaceTrack* Track = World->SpawnActorDeferred<ARaceTrack>(ARaceTrack::StaticClass(), FTransform::Identity);
		Track->TrackName = "SaltRush"; Track->First = 0.f; Track->Step = 2.f; Track->Length = 400.f;
		Track->Lips.Add(200.f); Track->Gaps.Add(24.f);
		for (int32 i = 0; i <= 200; ++i)
		{
			Track->Points.Add(FVector(200.f * i, 0.f, 4000.f));
			Track->Half.Add(9.f); Track->Shoulder.Add(10.f); Track->Bank.Add(0.f);
		}
		Track->FinishSpawning(FTransform::Identity);

		ARaceDirector* D = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		D->Track = Track;
		D->Phase = ERacePhase::Race;
		D->PlayerId = 0;
		D->Racers.SetNum(1);
		FRacer& Me = D->Racers[0];
		Me.Id = 0; Me.bPlayer = true; Me.Car = Car;
		Me.Spot.S = 180.f; Me.Spot.Cut = -1;
		Me.Vel = FVector(800.0, 0.0, 0.0);
		Car->State.GroundedWheels = 4;
		Car->State.bSpinning = false;
		Car->Hull->SetPhysicsLinearVelocity(FVector(800.0, 0.0, 0.0));
		FRaceRunUp::Push(*D, 1.f / 60.f);
		const double AfterX = Car->Hull->Rigid ? Car->Hull->Rigid->V.X : Car->Hull->GetPhysicsLinearVelocity().X;
		FGameSettings::Live.bAutoGas = bWasAutoGas;
		Expect(AfterX > 805.0, "AutoGas must still receive RaceRunUp jump push, got Vx=" + std::to_string(AfterX));
	}

	static void TestRaceModalEatsKeysAndBlocksRestart()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 902, "race_modal_keys");
		if (!Round || !Car) return;
		ARaceController* PC = World->SpawnActor<ARaceController>();
		World->Player_ = PC;
		World->GameViewport_ = NewObject<UGameViewportClient>(World);
		PC->Possess(Car);

		ARaceTrack* Track = World->SpawnActorDeferred<ARaceTrack>(ARaceTrack::StaticClass(), FTransform::Identity);
		Track->TrackName = "SaltRush"; Track->First = 0.f; Track->Step = 2.f; Track->Length = 400.f;
		for (int32 i = 0; i <= 200; ++i)
		{
			Track->Points.Add(FVector(200.f * i, 0.f, 4000.f));
			Track->Half.Add(9.f); Track->Shoulder.Add(10.f); Track->Bank.Add(0.f);
		}
		for (int32 i = 0; i < 8; ++i) Track->Grid.Add(FTransform(FQuat::Identity, FVector(1000.f * i, 0.f, 4000.f)));
		Track->FinishSpawning(FTransform::Identity);

		ARaceGameMode* GM = World->SpawnActor<ARaceGameMode>();
		World->Mode_ = GM;
		ARaceDirector* D = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		GM->Director = D;
		D->Track = Track;
		D->PlayerId = 0;
		D->Racers.SetNum(1);
		D->Racers[0].Id = 0; D->Racers[0].bPlayer = true; D->Racers[0].Car = Car;
		D->Racers[0].Row.Grid = 8;
		D->Phase = ERacePhase::Done;
		D->Clock = 100.f;
		D->DoneAge = 1.0f;
		D->Runs = 1;
		PC->Panel->Owner = PC;
		PC->Panel->Race = D;
		PC->Panel->Me = &D->Racers[0];

		const auto PressKey = [PC](FKey K) { PC->InputKey(FInputKeyEventArgs::CreateSimulated(K, IE_Pressed, 1.f)); };

		// 1. During the 2.3 s result lockout, BackSpace (RaceAgain) must not restart over the result screen, and C must not switch camera.
		const int32 CamBefore = FGameSettings::Get().Num("cam");
		PressKey(EKeys::BackSpace);
		D->PlayerKeys(1.f / 60.f);
		Expect(D->Phase == ERacePhase::Done && D->Runs == 1, "BackSpace during result lockout restarted the race");
		PressKey(EKeys::C);
		Expect(FGameSettings::Get().Num("cam") == CamBefore, "Camera key changed camera setting after race finished");

		// 2. Once result screen is modal (> 2.3 s), unhandled keys like BackSpace / R must be consumed and not leak to PlayerInput or PlayerKeys.
		D->Phase = ERacePhase::Done;
		D->DoneAge = 3.0f;
		const int32 RunsBeforeModal = D->Runs;
		PC->Fresh_.Reset(); PC->Down_.Reset();
		Expect(PC->Panel->IsModal(), "Result screen should be modal at DoneAge=3.0s");
		PressKey(EKeys::BackSpace);
		Expect(!PC->WasInputKeyJustPressed(EKeys::BackSpace), "Modal result screen leaked BackSpace to Super::InputKey");
		D->PlayerKeys(1.f / 60.f);
		Expect(D->Phase == ERacePhase::Done && D->Runs == RunsBeforeModal, "BackSpace on modal result screen restarted the race");

		// 3. While paused (modal pause menu), unhandled driving keys must not leak to Super::InputKey.
		D->Phase = ERacePhase::Race;
		PC->Stop(true);
		PC->Fresh_.Reset(); PC->Down_.Reset();
		Expect(PC->Panel->IsModal(), "Pause menu should be modal");
		PressKey(EKeys::R);
		PressKey(EKeys::E);
		Expect(!PC->WasInputKeyJustPressed(EKeys::R) && !PC->WasInputKeyJustPressed(EKeys::E), "Modal pause screen leaked driving keys to Super::InputKey");
	}

	static void TestRaceFinalMusicHighFps()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 903, "race_final_fps");
		if (!Round || !Car) return;
		ARaceTrack* Track = World->SpawnActorDeferred<ARaceTrack>(ARaceTrack::StaticClass(), FTransform::Identity);
		Track->TrackName = "SaltRush"; Track->First = 0.f; Track->Step = 2.f; Track->Length = 2500.f;
		for (int32 i = 0; i <= 10; ++i)
		{
			Track->Points.Add(FVector(25000.f * i, 0.f, 4000.f));
			Track->Half.Add(9.f); Track->Shoulder.Add(10.f); Track->Bank.Add(0.f);
		}
		Track->FinishSpawning(FTransform::Identity);

		ARaceDirector* D = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		D->Track = Track;
		D->PlayerId = 0;
		D->Racers.SetNum(1);
		D->Racers[0].Id = 0; D->Racers[0].bPlayer = true; D->Racers[0].Car = Car;
		D->Racers[0].Spot.S = 2300.f; // 200 m from finish (inside final 300 m)
		D->Phase = ERacePhase::Race;

		const auto RunAtFps = [&](int32 Fps, int32 WarmupSeconds)
		{
			URaceSound* Sound = NewObject<URaceSound>(D);
			Sound->Begin(D);
			if (Sound->All.IsEmpty()) Sound->All.Add("race_final");
			Sound->Rewind();
			// Advance the 60 Hz race clock the exact same way ARaceDirector::StepRace does from -3.7 s.
			D->Clock = -3.7f;
			for (int32 i = 0; i < (WarmupSeconds + 4) * 60; ++i) D->Clock += 1.f / 60.f;
			// Prime LastClock before entering the final 300 m, then cross into it and step 5 seconds (3+ bars) at target FPS.
			const float Dt = 1.f / float(Fps);
			float BeatLeft = 0.f;
			D->Racers[0].Spot.S = 2000.f;
			Sound->FollowRace(Dt);
			D->Racers[0].Spot.S = 2300.f;
			for (int32 f = 0; f < Fps * 5; ++f)
			{
				BeatLeft += Dt;
				while (BeatLeft >= (1.f / 60.f) - 1e-5f)
				{
					BeatLeft = FMath::Max(BeatLeft - (1.f / 60.f), 0.f);
					D->Clock += 1.f / 60.f;
				}
				Sound->FollowRace(Dt);
			}
			Expect(Sound->Final >= 0.f, "race_final failed to trigger at " + std::to_string(Fps) + " FPS after " + std::to_string(WarmupSeconds) + " s (Clock=" + std::to_string(D->Clock) + ")");
		};
		RunAtFps(240, 120);
		RunAtFps(144, 120);
		RunAtFps(120, 124);
	}

	static void TestPipeDreamShowsSurviveHitch()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 904, "pipedream_hitch");
		if (!Round || !Car) return;
		ARaceTrack* Track = World->SpawnActorDeferred<ARaceTrack>(ARaceTrack::StaticClass(), FTransform::Identity);
		Track->TrackName = "PipeDream"; Track->First = 0.f; Track->Step = 2.f; Track->Length = 2400.f;
		for (int32 i = 0; i <= 10; ++i)
		{
			Track->Points.Add(FVector(24000.f * i, 0.f, 4000.f));
			Track->Half.Add(9.f); Track->Shoulder.Add(10.f); Track->Bank.Add(0.f);
		}
		Track->FinishSpawning(FTransform::Identity);
		ARaceGameMode* GM = World->SpawnActor<ARaceGameMode>();
		World->Mode_ = GM;
		ARaceDirector* D = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		GM->Director = D;
		D->Track = Track;
		D->Phase = ERacePhase::Race;
		D->Runs = 1;
		D->Clock = 40.f;
		D->PlayerId = 0;
		D->Racers.SetNum(1);
		D->Racers[0].Id = 0; D->Racers[0].bPlayer = true; D->Racers[0].Car = Car;
		D->Racers[0].Spot.S = 2000.f;

		APipeDreamShows* Show = World->SpawnActor<APipeDreamShows>();
		Show->Race = D; Show->Track = Track;
		Show->Clock = Show->Was = 40.f;
		// Establish one normal frame first so RunWas matches D->Runs.
		D->Clock += 1.f / 60.f;
		Show->Tick(1.f / 60.f);
		Show->TubAt = 30.f; Show->SneakAt = 25.f; Show->TornAt = 35.f; Show->bPlayerTore = true;

		// Single 0.7 s frame hitch: ARaceDirector clamps its clock step to 0.05 s, while Tick receives 0.7 s.
		D->Clock += 0.05f;
		Show->Tick(0.7f);
		Expect(Show->TubAt == 30.f && Show->SneakAt == 25.f && Show->TornAt == 35.f && Show->bPlayerTore,
			"PipeDreamShows falsely reset mid-race after a 0.7 s frame hitch");

		// A genuine race restart must still reset all shows.
		++D->Runs;
		D->Clock = -3.7f;
		Show->Tick(1.f / 60.f);
		Expect(Show->TubAt <= APipeDreamShows::Never && Show->TornAt <= APipeDreamShows::Never && !Show->bPlayerTore,
			"PipeDreamShows failed to reset after a real race restart");
	}

	static void TestDrainFloodClampsHitchDt()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 905, "drain_hitch");
		if (!Round || !Car) return;
		ARaceTrack* Track = World->SpawnActorDeferred<ARaceTrack>(ARaceTrack::StaticClass(), FTransform::Identity);
		Track->TrackName = "DownTheDrain"; Track->First = 0.f; Track->Step = 2.f; Track->Length = 400.f;
		for (int32 i = 0; i <= 200; ++i)
		{
			Track->Points.Add(FVector(200.f * i, 0.f, 4000.f));
			Track->Half.Add(9.f); Track->Shoulder.Add(10.f); Track->Bank.Add(0.f);
		}
		AStaticMeshActor* ArchActor = World->SpawnActor<AStaticMeshActor>(FVector(10000.f, 0.f, 4000.f), FRotator::ZeroRotator);
		Track->Spans.Add(ArchActor);
		Track->FinishSpawning(FTransform::Identity);

		ARaceDirector* D = World->SpawnActorDeferred<ARaceDirector>(ARaceDirector::StaticClass(), FTransform::Identity);
		D->Track = Track;
		D->Phase = ERacePhase::Race;
		D->Clock = 10.f;
		D->PlayerId = 0;
		D->Sound = NewObject<URaceSound>(D);
		D->Puffs = NewObject<UPuffField>(D);
		D->Racers.SetNum(1);
		D->Racers[0].Id = 0; D->Racers[0].bPlayer = true; D->Racers[0].Car = Car;
		Car->SetActorLocation(FVector(10000.f, 0.f, 4000.f));
		D->Racers[0].Pos = FVector(10000.f, 0.f, 4000.f);
		D->Racers[0].Spot.S = 100.f;
		D->Racers[0].Spot.Dir = FVector::ForwardVector;

		FDrainFlood::Clear();
		FDrainFlood::Tick(*D, 0.01f); // moor ArchActor at S=100 m
		FDrainFlood::bLoose = true;
		const double Before = FDrainFlood::At;
		D->Tick(1.0f);
		const double Moved = FDrainFlood::At - Before;
		FDrainFlood::Clear();
		Expect(Moved < 3.0, "DownTheDrain floating finish arch jumped " + std::to_string(Moved) + " m on a 1.0 s frame hitch");
	}

	static void TestRivalUsesMapWaterLevel()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 906, "rival_water");
		if (!Round || !Car) return;
		ADriveMap* Map = nullptr;
		for (TActorIterator<ADriveMap> It(World); It; ++It) { Map = *It; break; }
		Expect(Map != nullptr, "Coast has ADriveMap");
		if (!Map) return;

		const FRaceData& Data = FRaceData::Get();
		const FRaceRivalRow& Row = Data.Rivals[0];
		const FRaceType& Type = Data.Types.FindChecked(Row.Type);

		Map->WaterLevel = -5000.f;
		ARaceRival* DryRival = World->SpawnActor<ARaceRival>();
		DryRival->Setup(Row, Type);
		Expect(FMath::IsNearlyEqual(DryRival->Sim.WaterLevel, -5000.f, 0.1f),
			"Dry-track rival hardcoded Sim.WaterLevel=" + std::to_string(DryRival->Sim.WaterLevel) + " instead of -5000");

		Map->WaterLevel = 350.f;
		ARaceRival* HighRival = World->SpawnActor<ARaceRival>();
		HighRival->Setup(Row, Type);
		Expect(FMath::IsNearlyEqual(HighRival->Sim.WaterLevel, 350.f, 0.1f),
			"High-water rival ignored Map->WaterLevel=350, got " + std::to_string(HighRival->Sim.WaterLevel));
	}

	static void TestFreeLookClampsPitchBeforeGlide()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 907, "freelook_pitch");
		if (!Round || !Car) return;
		const int32 WasCam = FGameSettings::Live.Camera;
		const double WasDelta = FApp::Delta_;
		FGameSettings::Live.Camera = (int32)EDriveCamera::Look;
		FApp::Delta_ = 1.0 / 60.0;

		FDriveCamera::FUsual Usual;
		const float Usually = FMath::RadiansToDegrees(FMath::Atan2(Usual.Height - 70.f, FMath::Max(Usual.Distance, 1.f)));
		const float MinUp = FMath::Min(4.f - Usually, 0.f), MaxUp = FMath::Max(70.f - Usually, 0.f);
		float WorstLow = 0.f, WorstHigh = 0.f;
		Car->View.Move(*Car, Usual, true, 1.f / 60.f, [](float) { return 1.f; });

		for (int32 i = 0; i < 90; ++i)
		{
			Car->View.Stick = FVector2f(0.f, 1.f);
			Car->View.Mouse = i == 45 ? FVector2f(0.f, 500.f) : FVector2f::ZeroVector;
			Car->View.Move(*Car, Usual, false, 1.f / 60.f, [](float) { return 1.f; });
			WorstLow = FMath::Min(WorstLow, Car->View.Tilted());
		}
		for (int32 i = 0; i < 120; ++i)
		{
			Car->View.Stick = FVector2f(0.f, -1.f);
			Car->View.Mouse = i == 60 ? FVector2f(0.f, -500.f) : FVector2f::ZeroVector;
			Car->View.Move(*Car, Usual, false, 1.f / 60.f, [](float) { return 1.f; });
			WorstHigh = FMath::Max(WorstHigh, Car->View.Tilted());
		}
		FGameSettings::Live.Camera = WasCam;
		FApp::Delta_ = WasDelta;
		Expect(WorstLow >= MinUp - 0.01f, "Free look dipped below MinUp (" + std::to_string(WorstLow) + " < " + std::to_string(MinUp) + ")");
		Expect(WorstHigh <= MaxUp + 0.01f, "Free look rose above MaxUp (" + std::to_string(WorstHigh) + " > " + std::to_string(MaxUp) + ")");
	}

	static void TestCarLooksResetHomeAndTruckMoves()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 908, "car_moves_reset");
		if (!Round || !Car) return;
		FHomeMoves::Get().Act = 1.f;
		FTruckMoves::Get().Hammer = 0.5f;
		FTruckMoves::Get().Scoop = 0.15f;
		Car->DriveThis("LostLuggage");
		Expect(FHomeMoves::Get().Act == 0.f && FTruckMoves::Get().Hammer < 0.f && FTruckMoves::Get().Scoop >= 99.f,
			"Switching to a race/car left stale round trick state in FHomeMoves or FTruckMoves");
	}

	static void TestBuggyResetStateClearsNowhereAndBoostKick()
	{
		ARoundGame* Round = nullptr; ABuggyPawn* Car = nullptr;
		OpenCleanCoast(Round, Car, 909, "buggy_reset_state");
		if (!Round || !Car) return;
		const FVector At = Car->GetActorLocation();
		Car->GotNowhere.Reset();
		for (int32 i = 0; i < 22; ++i) Car->GotNowhere.Tick(At, 0.1f, true, 10.f);
		Car->BoostKick = 1.f;
		Car->KickLeft = 0.4f;
		Car->BoostRest = 0.f;
		Car->ResetState();
		const bool bImmediateNowhere = Car->GotNowhere.Tick(At, 0.4f, true, 10.f);
		Expect(!bImmediateNowhere, "ResetState did not clear GotNowhere timer");
		Expect(Car->BoostKick == 0.f && Car->KickLeft == 0.f && Car->BoostRest >= 3.f,
			"ResetState left stale BoostKick/KickLeft/BoostRest values");
	}

	static void TestSharpUpscaleSwitches()
	{
		Expect(FSharpUpscale::Method() == 0, "sharp_upscale: method must default OFF (0)");
		Expect(FMath::IsNearlyEqual(FSharpUpscale::Strength(), 0.45f), "sharp_upscale: strength must default to 0.45");

		FSharpUpscale::SetMethod(1); // SGSR 1
		Expect(FSharpUpscale::Method() == 1, "sharp_upscale: SGSR 1 did not stick");
		FSharpUpscale::SetMethod(2); // FSR 1
		FSharpUpscale::SetStrength(0.65f);
		Expect(FSharpUpscale::Method() == 2 && FMath::IsNearlyEqual(FSharpUpscale::Strength(), 0.65f),
			"sharp_upscale: FSR 1 + strength did not stick");

		// Clamping & clean reset back to OFF.
		FSharpUpscale::SetMethod(99);
		FSharpUpscale::SetStrength(2.5f);
		Expect(FSharpUpscale::Method() == 2 && FMath::IsNearlyEqual(FSharpUpscale::Strength(), 1.f),
			"sharp_upscale: out-of-range values must clamp");
		FSharpUpscale::SetMethod(-5);
		FSharpUpscale::SetStrength(-1.f);
		Expect(FSharpUpscale::Method() == 0 && FMath::IsNearlyEqual(FSharpUpscale::Strength(), 0.f),
			"sharp_upscale: negative values must clamp to 0");
		FSharpUpscale::SetStrength(0.45f);
	}

	static void TestLowVramPoolPolicyAndFastSmooth()
	{
		using EMode = FLowVramPool::EMode;
		using FMem = FLowVramPool::FCardMemory;
		using FPol = FLowVramPool::FPolicy;

		// 6 GB and 8 GB discrete cards must stay completely untouched.
		{
			const FPol P6 = FLowVramPool::ComputePolicy(FMem{ 6000, 8192, 16384 }, EMode::Auto);
			const FPol P8 = FLowVramPool::ComputePolicy(FMem{ 7956, 8140, 16384 }, EMode::Auto);
			const FPol P55 = FLowVramPool::ComputePolicy(FMem{ 5500, 8192, 16384 }, EMode::Auto);
			Expect(!P6.bCap && P6.PoolMB == 0, "low_vram: 6 GB card must not be capped");
			Expect(!P8.bCap && P8.PoolMB == 0, "low_vram: 8 GB card must not be capped");
			Expect(!P55.bCap && P55.PoolMB == 0, "low_vram: 6 GB card with OS reserve (5.5 GB) must not be capped");
		}
		// 4 GB discrete card (e.g. GTX 1650 / RTX 3050 4 GB) gets 600 MB pool, no forced MipBias.
		{
			const FPol P4 = FLowVramPool::ComputePolicy(FMem{ 3950, 8192, 16384 }, EMode::Auto);
			Expect(P4.bCap && P4.PoolMB == 600 && P4.MipBias == 0, "low_vram: 4 GB card must cap to 600 MB, MipBias 0");
		}
		// 3 GB discrete card gets 500 MB pool + MipBias 1.
		{
			const FPol P3 = FLowVramPool::ComputePolicy(FMem{ 3000, 8192, 16384 }, EMode::Auto);
			Expect(P3.bCap && P3.PoolMB == 500 && P3.MipBias == 1 && P3.bAmortize, "low_vram: 3 GB card must cap to 500 MB, MipBias 1");
		}
		// Shared-memory laptop (Iris Xe / Vega iGPU): 8 GB RAM -> 500 MB + MipBias 1; 16 GB RAM -> 800 MB + MipBias 0.
		{
			const FPol L8 = FLowVramPool::ComputePolicy(FMem{ 128, 4096, 8192 }, EMode::Auto);
			Expect(L8.bCap && L8.PoolMB == 500 && L8.MipBias == 1 && L8.bAmortize, "low_vram: 8 GB shared laptop must cap to 500 MB, MipBias 1");
			const FPol L16 = FLowVramPool::ComputePolicy(FMem{ 128, 8192, 16384 }, EMode::Auto);
			Expect(L16.bCap && L16.PoolMB == 800 && L16.MipBias == 0, "low_vram: 16 GB shared laptop must cap to 800 MB, MipBias 0");
			const FPol Deck = FLowVramPool::ComputePolicy(FMem{ 1024, 7168, 16384 }, EMode::Auto);
			Expect(Deck.bCap && Deck.PoolMB == 800 && Deck.MipBias == 0, "low_vram: 16 GB UMA device (1 GB carve-out) must cap to 800 MB, MipBias 0");
		}
		// Unknown / headless card memory must not cap; Off mode never caps; override clamps cleanly.
		{
			const FPol Unk = FLowVramPool::ComputePolicy(FMem{ 0, 0, 16384 }, EMode::Auto);
			Expect(!Unk.bCap, "low_vram: unknown card memory must not cap");
			const FPol Off4 = FLowVramPool::ComputePolicy(FMem{ 4096, 8192, 16384 }, EMode::Off);
			Expect(!Off4.bCap, "low_vram: Off mode must disable cap");
			const FPol OvrLow = FLowVramPool::ComputePolicy(FMem{ 4096, 8192, 16384 }, EMode::Auto, 100);
			const FPol OvrHigh = FLowVramPool::ComputePolicy(FMem{ 4096, 8192, 16384 }, EMode::Auto, 5000);
			Expect(OvrLow.bCap && OvrLow.PoolMB == 300, "low_vram: pool override must clamp low to 300 MB");
			Expect(OvrHigh.bCap && OvrHigh.PoolMB == 1400, "low_vram: pool override must clamp high to 1400 MB");
			const FPol Pret4 = FLowVramPool::ComputePolicy(FMem{ 7956, 8140, 16384 }, EMode::Pretend4GB);
			Expect(Pret4.bCap && Pret4.PoolMB == 600, "low_vram: Pretend4GB must cap even on 8 GB host");
		}
		// FastMode FXAA+SGSR (5) and FXAA+FSR (6) presets toggle cleanly and restore off.
		{
			const int32 PrevSmooth = FFastMode::SmoothPreset;
			FFastMode::SmoothPreset = 5;
			FFastMode::SetEnabledWithScale(true, 75);
			Expect(FFastMode::IsEnabled() && FFastMode::SmoothPreset == 5, "fast_smooth: SGSR preset must enable cleanly");
			FFastMode::SmoothPreset = 6;
			FFastMode::Refresh();
			Expect(FFastMode::IsEnabled() && FFastMode::SmoothPreset == 6, "fast_smooth: FSR preset must refresh cleanly");
			FFastMode::SetEnabled(false);
			FFastMode::SmoothPreset = PrevSmooth;
			Expect(!FFastMode::IsEnabled(), "fast_smooth: disabling FastMode must leave it off");
		}
	}

	static void TestMenuSpotStep()
	{
		struct FBox { const char* Id; float X, Y, W, H; };
		const auto Make = [](std::initializer_list<FBox> Boxes)
		{
			Sign::FSpots Spots;
			Spots.Begin();
			for (const FBox& B : Boxes) Spots.Add({ FName(B.Id), { B.X, B.Y }, { B.W, B.H }, nullptr });
			Spots.End();
			return Spots;
		};
		const auto Go = [](Sign::FSpots& Spots, const char* From, FVector2f Dir)
		{
			Spots.Focus(FName(From));
			Spots.Step(Dir);
			return Spots.Current;
		};
		const auto CheckAllReachable = [](const Sign::FSpots& In, const char* Label)
		{
			Sign::FSpots Copy = In;
			TArray<FName> Seen;
			if (!Copy.Current.IsNone()) Seen.Add(Copy.Current);
			for (int32 i = 0; i < Seen.Num(); ++i)
				for (const FVector2f Dir : { FVector2f(1, 0), FVector2f(-1, 0), FVector2f(0, 1), FVector2f(0, -1) })
				{
					Copy.Focus(Seen[i]);
					Copy.Step(Dir);
					Seen.AddUnique(Copy.Current);
				}
			Expect(Seen.Num() == In.All.Num(), std::string(Label) + ": every spot must stay reachable");
		};
		const FVector2f R(1, 0), L(-1, 0), D(0, 1), U(0, -1);
		constexpr float W = 1920.f, H = 1080.f, Wide = 520.f;

		// Title menu (first-time layout): Down from "All upgrades" (Book) must hit Settings, then Credits.
		{
			Sign::FSpots Title = Make({
				{ "Play", 58, 452, Wide, 130 },
				{ "Tutorial", 58, 602, Wide, 82 },
				{ "Garage", 58, 704, Wide, 82 },
				{ "Book", 58, 806, Wide, 82 },
				{ "Settings", 58, 908, Wide - 172, 82 },
				{ "Quit", 58 + Wide - 152, 908, 152, 82 },
				{ "Crew", W - 616, 58, 558, 158 },
				{ "Credits", 206, H - 72, 150, 50 },
			});
			Expect(Go(Title, "Play", D) == "Tutorial", "title first: Play -> Down -> Tutorial");
			Expect(Go(Title, "Tutorial", D) == "Garage", "title first: Tutorial -> Down -> Garage");
			Expect(Go(Title, "Garage", D) == "Book", "title first: Garage -> Down -> Book");
			Expect(Go(Title, "Book", D) == "Settings", "title first: Book -> Down -> Settings (not Credits)");
			Expect(Go(Title, "Settings", D) == "Credits", "title first: Settings -> Down -> Credits");
			Expect(Go(Title, "Credits", U) == "Settings", "title first: Credits -> Up -> Settings");
			Expect(Go(Title, "Settings", U) == "Book", "title first: Settings -> Up -> Book");
			Expect(Go(Title, "Settings", R) == "Quit", "title first: Settings -> Right -> Quit");
			Expect(Go(Title, "Quit", L) == "Settings", "title first: Quit -> Left -> Settings");
			CheckAllReachable(Title, "title first");
		}
		// Title menu with a wide Honk key cap that places Credits centered directly under Book.
		{
			Sign::FSpots Title = Make({
				{ "Play", 58, 452, Wide, 130 },
				{ "Tutorial", 58, 602, Wide, 82 },
				{ "Garage", 58, 704, Wide, 82 },
				{ "Book", 58, 806, Wide, 82 },
				{ "Settings", 58, 908, Wide - 172, 82 },
				{ "Quit", 58 + Wide - 152, 908, 152, 82 },
				{ "Crew", W - 616, 58, 558, 158 },
				{ "Credits", 243, H - 72, 150, 50 },
			});
			Expect(Go(Title, "Book", D) == "Settings", "title wide honk: Book -> Down -> Settings");
			Expect(Go(Title, "Settings", D) == "Credits", "title wide honk: Settings -> Down -> Credits");
			Expect(Go(Title, "Credits", U) == "Settings", "title wide honk: Credits -> Up -> Settings");
			Expect(Go(Title, "Settings", R) == "Quit", "title wide honk: Settings -> Right -> Quit");
			CheckAllReachable(Title, "title wide honk");
		}
		// Title menu (returning without saved round): Tutorial sits directly above Settings.
		{
			Sign::FSpots Title = Make({
				{ "Play", 58, 452, Wide, 130 },
				{ "Garage", 58, 602, Wide, 82 },
				{ "Book", 58, 704, Wide, 82 },
				{ "Tutorial", 58, 806, Wide, 82 },
				{ "Settings", 58, 908, Wide - 172, 82 },
				{ "Quit", 58 + Wide - 152, 908, 152, 82 },
				{ "Crew", W - 616, 58, 558, 158 },
				{ "Credits", 206, H - 72, 150, 50 },
			});
			Expect(Go(Title, "Book", D) == "Tutorial", "title normal: Book -> Down -> Tutorial");
			Expect(Go(Title, "Tutorial", D) == "Settings", "title normal: Tutorial -> Down -> Settings");
			Expect(Go(Title, "Settings", D) == "Credits", "title normal: Settings -> Down -> Credits");
			CheckAllReachable(Title, "title normal");
		}
		// Title menu (saved round waiting): Book shares its row with Tutorial above Settings/Quit.
		{
			Sign::FSpots Title = Make({
				{ "Continue", 58, 452, Wide, 130 },
				{ "Play", 58, 602, Wide, 82 },
				{ "Garage", 58, 704, Wide, 82 },
				{ "Book", 58, 806, Wide - 230, 82 },
				{ "Tutorial", 58 + Wide - 210, 806, 210, 82 },
				{ "Settings", 58, 908, Wide - 172, 82 },
				{ "Quit", 58 + Wide - 152, 908, 152, 82 },
				{ "Crew", W - 616, 58, 558, 158 },
				{ "Credits", 206, H - 72, 150, 50 },
			});
			Expect(Go(Title, "Garage", D) == "Book", "title waits: Garage -> Down -> Book");
			Expect(Go(Title, "Book", D) == "Settings", "title waits: Book -> Down -> Settings");
			Expect(Go(Title, "Book", R) == "Tutorial", "title waits: Book -> Right -> Tutorial");
			Expect(Go(Title, "Tutorial", D) == "Quit", "title waits: Tutorial -> Down -> Quit");
			Expect(Go(Title, "Quit", L) == "Settings", "title waits: Quit -> Left -> Settings");
			CheckAllReachable(Title, "title waits");
		}
		// Garage screen: left/right across the car, up/down along each side, and bottom row.
		{
			Sign::FSpots Garage = Make({
				{ "Home", 30, 30, 270, 66 },
				{ "Armor", 28, 160, 424, 272 },
				{ "Engine", 1468, 160, 424, 272 },
				{ "Suspension", 28, 560, 424, 272 },
				{ "Tires", 1468, 560, 424, 272 },
				{ "TankHat", 28, 858, 424, 180 },
				{ "Crew", W * .5f - 388, H - 132, 550, 102 },
				{ "Go", W * .5f - 388 + 578, H - 132, 342, 102 },
			});
			Expect(Go(Garage, "Armor", R) == "Engine", "garage: Armor -> Right -> Engine");
			Expect(Go(Garage, "Engine", L) == "Armor", "garage: Engine -> Left -> Armor");
			Expect(Go(Garage, "Armor", D) == "Suspension", "garage: Armor -> Down -> Suspension");
			Expect(Go(Garage, "Suspension", D) == "TankHat", "garage: Suspension -> Down -> TankHat");
			Expect(Go(Garage, "Engine", D) == "Tires", "garage: Engine -> Down -> Tires");
			Expect(Go(Garage, "Tires", L) == "Go", "garage: Tires -> Left -> Go");
			Expect(Go(Garage, "Crew", U) == "TankHat", "garage: Crew -> Up -> TankHat");
			Expect(Go(Garage, "Crew", R) == "Go", "garage: Crew -> Right -> Go");
			Expect(Go(Garage, "Go", L) == "Crew", "garage: Go -> Left -> Crew");
			CheckAllReachable(Garage, "garage");
		}
		// Overlapping adjacent boxes must not be skipped for farther buttons (Loot, BuildCompare, ResultLost).
		{
			const float CW = 480.f, CH = 580.f, GapX = 34.f, SX = (W - (3.f * CW + 2.f * GapX)) * .5f, SY = (H - CH) * .5f - 20.f;
			Sign::FSpots Loot = Make({
				{ "Card0", SX, SY, CW, CH },
				{ "Card1", SX + CW + GapX, SY, CW, CH },
				{ "Card2", SX + 2.f * (CW + GapX), SY, CW, CH },
				{ "LootRoll", 30, H - 122, 344, 92 },
				{ "LootThrow", 388, H - 122, 344, 92 },
			});
			Expect(Go(Loot, "LootThrow", R) == "Card1", "loot: LootThrow -> Right -> Card1 (not skipping over Card1 to Card2)");
			CheckAllReachable(Loot, "loot");
		}
		{
			Sign::FSpots Compare = Make({
				{ "Close", 525, 117, 46, 45 },
				{ "QuickA", 43, 174, 259, 373 },
				{ "QuickB", 310, 174, 259, 373 },
			});
			Expect(Go(Compare, "Close", L) == "QuickB", "build compare: Close -> Left -> QuickB (not skipping to QuickA)");
			CheckAllReachable(Compare, "build compare");
		}
		{
			Sign::FSpots Lost = Make({
				{ "First", W - 870, 726, 246, 92 },
				{ "Second", W - 590, 726, 270, 92 },
				{ "Third", W - 302, 726, 192, 92 },
				{ "Easy", W - 374, 558, 252, 88 },
			});
			Expect(Go(Lost, "Easy", L) == "Second", "result lost: Easy -> Left -> Second (not skipping to First)");
			CheckAllReachable(Lost, "result lost");
		}
		// Map screen: map/race rows, difficulty stack, and full reachability.
		{
			Sign::FSpots Map;
			Map.Begin();
			Map.Add({ "Home", { 30, 30 }, { 270, 66 }, nullptr });
			Map.Add({ "Garage", { W - 300, 30 }, { 270, 66 }, nullptr });
			const float RaceY = H - 236, MapY = RaceY - 268;
			for (int32 n = 0; n < 5; ++n)
			{
				Map.Add({ FName(*FString::Printf(TEXT("Map%d"), n)), { 30.f + n * 260, MapY }, { 240, 206 }, nullptr });
				Map.Add({ FName(*FString::Printf(TEXT("Race%d"), n)), { 30.f + n * 260, RaceY }, { 240, 206 }, nullptr });
			}
			Map.Add({ "MapsLeft", { 1156, MapY - 80 }, { 64, 64 }, nullptr });
			Map.Add({ "MapsRight", { 1236, MapY - 80 }, { 64, 64 }, nullptr });
			const float AtX = W - 590, AtY = H - 496;
			Map.Add({ "Compare", { AtX + 320, AtY + 16 }, { 218, 58 }, nullptr });
			for (int32 i = 0; i < 3; ++i)
				Map.Add({ FName(*FString::Printf(TEXT("Hard%d"), i)), { AtX + 24, AtY + 86 + i * 84.f }, { 512, 74 }, nullptr });
			Map.Add({ "Go", { W - 590, H - 128 }, { 560, 98 }, nullptr });
			Map.End();
			Expect(Go(Map, "Map0", D) == "Race0", "map: Map0 -> Down -> Race0");
			Expect(Go(Map, "Race0", U) == "Map0", "map: Race0 -> Up -> Map0");
			Expect(Go(Map, "Map0", R) == "Map1", "map: Map0 -> Right -> Map1");
			Expect(Go(Map, "Hard0", D) == "Hard1", "map: Hard0 -> Down -> Hard1");
			Expect(Go(Map, "Hard1", D) == "Hard2", "map: Hard1 -> Down -> Hard2");
			Expect(Go(Map, "Hard2", D) == "Go", "map: Hard2 -> Down -> Go");
			Expect(Go(Map, "Go", U) == "Hard2", "map: Go -> Up -> Hard2");
			CheckAllReachable(Map, "map");
		}
		// Ride screen: driver grid, car grid, Go button, and full reachability.
		{
			Sign::FSpots Ride;
			Ride.Begin();
			Ride.Add({ "Home", { 30, 30 }, { 270, 66 }, nullptr });
			Ride.Add({ "Parts", { 322, 30 }, { 318, 66 }, nullptr });
			for (int32 i = 0; i < 15; ++i)
				Ride.Add({ FName(*FString::Printf(TEXT("Driver%d"), i)), { 54.f + (i % 8) * 140, H - 290.f + (i / 8) * 124 }, { 132, 116 }, nullptr });
			for (int32 t = 0; t < 15; ++t)
				Ride.Add({ FName(*FString::Printf(TEXT("Car%d"), t)), { 1236.f + (t % 5) * 128, H - 274.f - (2 - t / 5) * 120 }, { 116, 104 }, nullptr });
			Ride.Add({ "Go", { 1216, H - 126 }, { 674, 96 }, nullptr });
			Ride.Add({ "BuyCar", { 1242, 460 }, { 622, 56 }, nullptr });
			Ride.End();
			Expect(Go(Ride, "Driver0", R) == "Driver1", "ride: Driver0 -> Right -> Driver1");
			Expect(Go(Ride, "Driver0", D) == "Driver8", "ride: Driver0 -> Down -> Driver8");
			Expect(Go(Ride, "Car0", D) == "Car5", "ride: Car0 -> Down -> Car5");
			Expect(Go(Ride, "Car12", D) == "Go", "ride: Car12 -> Down -> Go");
			Expect(Go(Ride, "Go", U) == "Car12", "ride: Go -> Up -> Car12");
			CheckAllReachable(Ride, "ride");
		}
		// Settings screen: tabs, rows, Reset/Use, and full reachability.
		{
			Sign::FSpots Set;
			Set.Begin();
			Set.Add({ "Leave", { W - 244, 28 }, { 214, 70 }, nullptr });
			float X = 86.f;
			for (int32 i = 0; i < 5; ++i) { Set.Add({ FName(*FString::Printf(TEXT("Page%d"), i)), { X, 26 }, { 160, 74 }, nullptr }); X += 174.f; }
			for (int32 i = 0; i < 8; ++i) Set.Add({ FName(*FString::Printf(TEXT("Row%d"), i)), { 124, 164.f + i * 78 }, { 964, 72 }, nullptr });
			Set.Add({ "Reset", { 124, 956 }, { 358, 64 }, nullptr });
			Set.Add({ "Use", { 804, 952 }, { 284, 72 }, nullptr });
			Set.End();
			Expect(Go(Set, "Page0", R) == "Page1", "settings: Page0 -> Right -> Page1");
			Expect(Go(Set, "Row0", D) == "Row1", "settings: Row0 -> Down -> Row1");
			Expect(Go(Set, "Row7", D) == "Reset", "settings: Row7 -> Down -> Reset");
			Expect(Go(Set, "Reset", R) == "Use", "settings: Reset -> Right -> Use");
			Expect(Go(Set, "Use", L) == "Reset", "settings: Use -> Left -> Reset");
			Expect(Go(Set, "Use", U) == "Row7", "settings: Use -> Up -> Row7");
			CheckAllReachable(Set, "settings");
		}
		// Virtual point spots (tower pads in the build view) keep the original 2.6x sideways weight.
		{
			Sign::FSpots Pads;
			Pads.Begin();
			Sign::FSpot A{ "A", { 0, 0 }, { 1, 1 }, nullptr }; A.Virtual = FVector2f(500, 500);
			Sign::FSpot NearSide{ "NearSide", { 0, 0 }, { 1, 1 }, nullptr }; NearSide.Virtual = FVector2f(580, 600);
			Sign::FSpot Aligned{ "Aligned", { 0, 0 }, { 1, 1 }, nullptr }; Aligned.Virtual = FVector2f(500, 750);
			Pads.Add(A); Pads.Add(NearSide); Pads.Add(Aligned);
			Pads.End();
			Expect(Go(Pads, "A", D) == "Aligned", "virtual spots: aligned spot still beats close sideways spot");
		}
	}

	static void CheckBirdsMode(bool bPhone)
	{
		const char* Tag = bPhone ? "birds_phone" : "birds_pc";
		const std::string Dir = FreshDir(Tag);
		FHarnessFiles::Saved = Dir + "/saved/";
		const FString Switches = FString::Printf(TEXT("%s-RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=73 -ProfileDir=%s"),
			bPhone ? TEXT("-PhoneHeat ") : TEXT(""), UTF8_TO_TCHAR(Dir.c_str()));
		UWorld* World = FStage::Open(Switches, 73);
		ARoundGame* Round = FindRound(World);
		Expect(Round != nullptr && Round->Car() != nullptr, std::string(Tag) + ": RoundGame/Car missing");
		if (!Round || !Round->Car()) return;
		Expect(FPhoneHeat::On() == bPhone, std::string(Tag) + ": FPhoneHeat::On() mismatch");

		// 0-perch map (like Ship): both ISMCs stay empty & hidden, and phone drops shadows.
		ABirds* EmptyBirds = World->SpawnActor<ABirds>();
		Expect(EmptyBirds && EmptyBirds->Flying && EmptyBirds->Sitting, std::string(Tag) + ": EmptyBirds missing components");
		if (EmptyBirds && EmptyBirds->Flying && EmptyBirds->Sitting)
		{
			Expect(EmptyBirds->Flying->GetInstanceCount() == 0 && !EmptyBirds->Flying->IsVisible(), std::string(Tag) + ": 0-perch Flying must be empty and hidden");
			Expect(EmptyBirds->Sitting->GetInstanceCount() == 0 && !EmptyBirds->Sitting->IsVisible(), std::string(Tag) + ": 0-perch Sitting must be empty and hidden");
			Expect((EmptyBirds->Flying->CastShadow != 0) == !bPhone, std::string(Tag) + ": 0-perch Flying CastShadow wrong");
			Expect((EmptyBirds->Sitting->CastShadow != 0) == !bPhone, std::string(Tag) + ": 0-perch Sitting CastShadow wrong");
		}

		StepWorld(World, 0.1f);
		const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(World, 0);
		const FVector Eye = Cam ? Cam->GetCameraLocation() : Round->Car()->GetActorLocation();
		const FVector Fwd = Cam ? Cam->GetCameraRotation().Vector() : Round->Car()->GetActorForwardVector();
		const FVector Right = FVector::CrossProduct(FVector::UpVector, Fwd).GetSafeNormal();

		// Spawn perches in front of and behind the camera so some gulls are visible and some culled.
		AArtInstances* PerchHost = World->SpawnActor<AArtInstances>();
		UStaticMesh* DrumMesh = NewObject<UStaticMesh>(PerchHost, FName("Drum_test"));
		DrumMesh->Box_ = FBox(FVector(-40, -40, 0), FVector(40, 40, 80));
		UInstancedStaticMeshComponent* PerchIsm = NewObject<UInstancedStaticMeshComponent>(PerchHost);
		PerchIsm->SetStaticMesh(DrumMesh);
		PerchIsm->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		PerchIsm->SetupAttachment(PerchHost->GetRootComponent());
		PerchIsm->RegisterComponent();
		for (int32 i = 0; i < 60; ++i)
		{
			const FVector At = Eye + Fwd * (1600.0 + (i % 6) * 140.0) + Right * ((i % 10 - 4.5) * 130.0);
			PerchIsm->AddInstance(FTransform(At), true);
		}
		for (int32 i = 0; i < 30; ++i)
		{
			const FVector At = Eye - Fwd * (5000.0 + (i % 5) * 200.0) + Right * ((i % 6 - 2.5) * 200.0);
			PerchIsm->AddInstance(FTransform(At), true);
		}

		ABirds* Birds = World->SpawnActor<ABirds>();
		Expect(Birds && Birds->Flying && Birds->Sitting, std::string(Tag) + ": Birds missing components");
		if (!Birds || !Birds->Flying || !Birds->Sitting) return;
		Expect((Birds->Flying->CastShadow != 0) == !bPhone, std::string(Tag) + ": Flying CastShadow wrong");
		Expect((Birds->Sitting->CastShadow != 0) == !bPhone, std::string(Tag) + ": Sitting CastShadow wrong");
		Expect(Birds->Flying->GetInstanceCount() == 0 && !Birds->Flying->IsVisible(), std::string(Tag) + ": Flying must start empty and hidden");
		Expect(Birds->Sitting->GetInstanceCount() == 0 && !Birds->Sitting->IsVisible(), std::string(Tag) + ": Sitting must start empty and hidden");

		StepWorld(World, 0.35f);
		const auto CheckPoolSlots = [&](const UInstancedStaticMeshComponent* C, const char* Group, int32& OutLive)
		{
			OutLive = 0;
			const int32 N = C->GetInstanceCount();
			for (int32 i = 0; i < N; ++i)
			{
				FTransform T;
				Expect(C->GetInstanceTransform(i, T, true), std::string(Tag) + ": missing transform in " + Group);
				const double Sc = T.GetScale3D().GetAbsMax();
				if (Sc == 0.0)
				{
					Expect(T.GetLocation().Z < -50000.0, std::string(Tag) + ": zero-scale slot must be parked under map in " + Group);
				}
				else
				{
					Expect(T.GetLocation().Z > -50000.0 && Sc > 0.01, std::string(Tag) + ": non-zero parked/tiny gull found in " + Group);
					++OutLive;
				}
			}
			if (OutLive > 0) Expect(C->IsVisible(), std::string(Tag) + ": populated " + Group + " must be visible");
		};
		int32 LiveFly = 0, LiveSit = 0;
		CheckPoolSlots(Birds->Flying, "Flying", LiveFly);
		CheckPoolSlots(Birds->Sitting, "Sitting", LiveSit);
		Expect(LiveFly + LiveSit > 0, std::string(Tag) + ": expected visible gulls after ticking");
		Expect(LiveFly + LiveSit <= Birds->Count, std::string(Tag) + ": total live gulls must never exceed Count");
		Expect(Birds->Flying->GetInstanceCount() <= Birds->Count && Birds->Sitting->GetInstanceCount() <= Birds->Count,
			std::string(Tag) + ": pool capacity must never exceed Count");

		// Scaring every gull zeros Sitting slots immediately without resizing, then hides and shrinks to 0 after quiet seconds.
		const int32 SitCapBeforeScare = Birds->Sitting->GetInstanceCount();
		Birds->Scare(FVector::ZeroVector, 1e7f);
		StepWorld(World, 0.2f);
		int32 LiveSitAfterScare = 0, LiveFlyAfterScare = 0;
		CheckPoolSlots(Birds->Sitting, "Sitting-after-scare", LiveSitAfterScare);
		CheckPoolSlots(Birds->Flying, "Flying-after-scare", LiveFlyAfterScare);
		Expect(LiveSitAfterScare == 0, std::string(Tag) + ": Sitting must have 0 live gulls immediately after Scare");
		Expect(Birds->Sitting->GetInstanceCount() == SitCapBeforeScare, std::string(Tag) + ": Sitting must not resize immediately when emptied");

		// Keep scaring every 0.05 s through two 5 s windows (first window saw pre-scare Peak > 0, second window has Peak == 0).
		for (int32 k = 0; k < 210; ++k) { Birds->Scare(FVector::ZeroVector, 1e7f); StepWorld(World, 0.05f); }
		Expect(!Birds->Sitting->IsVisible(), std::string(Tag) + ": Sitting must hide after idle window");
		Expect(Birds->Sitting->GetInstanceCount() == 0, std::string(Tag) + ": Sitting must shrink to 0 after quiet window");

		// Zeroing gull count clears and hides both groups immediately.
		Birds->SetCount(0);
		Expect(Birds->Flying->GetInstanceCount() == 0 && !Birds->Flying->IsVisible(), std::string(Tag) + ": Flying must be empty and hidden after SetCount(0)");
		Expect(Birds->Sitting->GetInstanceCount() == 0 && !Birds->Sitting->IsVisible(), std::string(Tag) + ": Sitting must be empty and hidden after SetCount(0)");
	}

	static void TestBirdsPcShadowsAndNoParked() { CheckBirdsMode(false); }
	static void TestBirdsPhoneNoShadowAndNoParked() { CheckBirdsMode(true); }

	static void TestPhoneShadowsSurviveChanges()
	{
		const std::string Dir = FreshDir("phone_shadows");
		FHarnessFiles::Saved = Dir + "/saved/";
		const FString Switches = FString::Printf(TEXT("-PhoneHeat -RoundTest=idle -Waves=Normal -Difficulty=Medium -Seed=79 -ProfileDir=%s"), UTF8_TO_TCHAR(Dir.c_str()));
		UWorld* World = FStage::Open(Switches, 79);
		Expect(World != nullptr && FPhoneHeat::On(), "phone_shadows: expected -PhoneHeat active");
		FPhoneHeat::ApplyTowerShadowDefaultOnce();
		Expect(FTowerShadows::Version == 3, "phone_shadows: TowerShadowVersion must default to 3 on phones");
		Expect(!ACrowd::bShadowStandIns, "phone_shadows: surfer ShadowStandIns must stay OFF");

		// Survive preset changes (Cool/Balanced/Best), pic_shadows (0/1/2), and map reload.
		for (const FPhoneHeat::EWant Want : { FPhoneHeat::EWant::Cool, FPhoneHeat::EWant::Balanced, FPhoneHeat::EWant::Best })
		{
			FPhoneHeat::Choose(Want, true);
			Expect(FTowerShadows::Version == 3 && !ACrowd::bShadowStandIns, "phone_shadows: tower shadow default must survive preset change");
		}
		for (int32 S = 0; S < 3; ++S)
		{
			FPhonePicture::Set("pic_shadows", S);
			Expect(FTowerShadows::Version == 3 && !ACrowd::bShadowStandIns, "phone_shadows: tower shadow default must survive pic_shadows change");
		}
		UWorld* World2 = FStage::Open(Switches, 80);
		Expect(World2 != nullptr && FTowerShadows::Version == 3 && !ACrowd::bShadowStandIns, "phone_shadows: tower shadow default must survive map reload");
	}

	static void TestBirdsFastTurnAndLateDraws()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 75, "birds_fast_turn");
		if (!Round || !Car) return;

		// Spread 90 perches in a full ring around the car so turning 360 deg sweeps gulls in and out constantly.
		const FVector Center = Car->GetActorLocation();
		AArtInstances* PerchHost = World->SpawnActor<AArtInstances>();
		UStaticMesh* DrumMesh = NewObject<UStaticMesh>(PerchHost, FName("Drum_ring"));
		DrumMesh->Box_ = FBox(FVector(-40, -40, 0), FVector(40, 40, 80));
		UInstancedStaticMeshComponent* PerchIsm = NewObject<UInstancedStaticMeshComponent>(PerchHost);
		PerchIsm->SetStaticMesh(DrumMesh);
		PerchIsm->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		PerchIsm->SetupAttachment(PerchHost->GetRootComponent());
		PerchIsm->RegisterComponent();
		for (int32 i = 0; i < 90; ++i)
		{
			const double Ang = (double(i) / 90.0) * 2.0 * PI;
			const double Rad = 1800.0 + (i % 5) * 450.0;
			PerchIsm->AddInstance(FTransform(Center + FVector(FMath::Cos(Ang) * Rad, FMath::Sin(Ang) * Rad, 120.0)), true);
		}
		ABirds* Birds = World->SpawnActor<ABirds>();
		Expect(Birds && Birds->Flying && Birds->Sitting, "birds_fast_turn: Birds missing");
		if (!Birds || !Birds->Flying || !Birds->Sitting) return;

		// Spin camera at 120 deg/s for 10 seconds and compare visible-count changes vs actual ISMC resizes.
		auto CountLive = [](const UInstancedStaticMeshComponent* C)
		{
			int32 Live = 0;
			for (int32 i = 0, N = C->GetInstanceCount(); i < N; ++i)
			{
				FTransform T;
				if (C->GetInstanceTransform(i, T, true) && T.GetScale3D().GetAbsMax() > 0.01 && T.GetLocation().Z > -50000.0) ++Live;
			}
			return Live;
		};
		int32 PrevFlyCap = Birds->Flying->GetInstanceCount();
		int32 PrevSitCap = Birds->Sitting->GetInstanceCount();
		int32 PrevFlyLive = -1, PrevSitLive = -1;
		int32 VisChanges = 0, ResizesTotal = 0, ResizesAfterWarm = 0;
		const float Dt = 1.f / 60.f;
		ARoundController* RC = World->GetFirstPlayerController<ARoundController>();
		for (int32 s = 0; s < 600; ++s)
		{
			const float YawDeg = FMath::Fmod(float(s) * Dt * 120.f, 360.f);
			const FTransform CamTf(FRotator(-8.f, YawDeg, 0.f), Center + FVector(0, 0, 400.0));
			if (RC) RC->Watch = CamTf;
			if (UCameraComponent* CamComp = Car->FindComponentByClass<UCameraComponent>()) CamComp->SetWorldTransform(CamTf);
			World->Step(Dt);
			const int32 FlyCap = Birds->Flying->GetInstanceCount();
			const int32 SitCap = Birds->Sitting->GetInstanceCount();
			const int32 FlyLive = CountLive(Birds->Flying);
			const int32 SitLive = CountLive(Birds->Sitting);
			if (PrevFlyLive >= 0 && FlyLive != PrevFlyLive) ++VisChanges;
			if (PrevSitLive >= 0 && SitLive != PrevSitLive) ++VisChanges;
			PrevFlyLive = FlyLive; PrevSitLive = SitLive;
			if (FlyCap != PrevFlyCap) { ++ResizesTotal; if (s >= 180) ++ResizesAfterWarm; PrevFlyCap = FlyCap; }
			if (SitCap != PrevSitCap) { ++ResizesTotal; if (s >= 180) ++ResizesAfterWarm; PrevSitCap = SitCap; }
		}
		std::printf("  [birds_fast_turn] 10s @ 120deg/s: vis_changes=%d (%.2f/s) vs pool_resizes=%d (%.2f/s), steady_7s_resizes=%d (%.2f/s), final_cap=%d+%d\n",
			VisChanges, VisChanges / 10.0, ResizesTotal, ResizesTotal / 10.0, ResizesAfterWarm, ResizesAfterWarm / 7.0, PrevFlyCap, PrevSitCap);
		Expect(VisChanges > 20, "birds_fast_turn: expected fast turn to sweep gulls in and out of view");
		Expect(ResizesTotal <= 10, "birds_fast_turn: total resizes over 10s fast turn must stay <= 1/s");
		Expect(ResizesAfterWarm <= 2, "birds_fast_turn: steady fast-turn resizes over 7s must stay near zero");

		// Audit every visible ISMC in the world: zero non-zero-scale parked instances anywhere.
		int32 VisIsmcs = 0, EmptyOrParkedVis = 0, NonZeroParkedInsts = 0;
		for (TActorIterator<AActor> It(World); It; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (const UInstancedStaticMeshComponent* C : All)
			{
				if (!C->IsRegistered() || !C->IsVisible()) continue;
				++VisIsmcs;
				const int32 N = C->GetInstanceCount();
				int32 Live = 0;
				for (int32 i = 0; i < N; ++i)
				{
					FTransform T;
					if (!C->GetInstanceTransform(i, T, true)) continue;
					const double Sc = T.GetScale3D().GetAbsMax();
					if (T.GetLocation().Z < -50000.0 || Sc < 0.001)
					{
						if (Sc > 0.0) ++NonZeroParkedInsts;
					}
					else ++Live;
				}
				if (Live == 0) ++EmptyOrParkedVis;
			}
		}
		std::printf("  [birds_fast_turn] vis_ismcs=%d empty_or_parked_vis=%d nonzero_parked_insts=%d\n",
			VisIsmcs, EmptyOrParkedVis, NonZeroParkedInsts);
		Expect(NonZeroParkedInsts == 0, "birds_fast_turn: all parked ISMC slots must use scale 0 (GPUScene hidden)");
	}

	static void TestEmptyPoolsAndCornStartHidden()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 74, "empty_pools_hidden");
		if (!Round || !Car) return;

		// FInstancePool::Make() hides never-used pools right away so sparse active lists never leave parked meshes visible.
		UStaticMesh* Sphere = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Engine/BasicShapes/Sphere.Sphere")).TryLoad());
		Expect(Sphere != nullptr, "empty_pools: Sphere basic shape missing");
		if (Sphere)
		{
			FInstancePool Pool;
			Pool.Mesh = FInstancePool::Make(Round, Sphere, 0, true, false, 16);
			Expect(Pool.Mesh != nullptr, "empty_pools: Make returned null");
			if (Pool.Mesh)
			{
				Expect(!Pool.Mesh->IsVisible(), "empty_pools: newly made FInstancePool must start hidden");
				Expect(Pool.IsDormant(), "empty_pools: newly made FInstancePool must start dormant");
				Pool.Begin();
				Pool.Add(FTransform(FVector(100, 200, 300)));
				Pool.End();
				Expect(Pool.Mesh->IsVisible(), "empty_pools: populated FInstancePool must become visible");
				Expect(!Pool.IsDormant(), "empty_pools: populated FInstancePool must not be dormant");
				StepWorld(World, 4.5f);
				Pool.Begin();
				Pool.End();
				Expect(!Pool.Mesh->IsVisible(), "empty_pools: idle empty FInstancePool must hide again");
				Expect(Pool.IsDormant(), "empty_pools: idle empty FInstancePool must return to dormant");
			}

			// UPuffField::Prewarm() also hides empty puff fields immediately.
			UPuffField* Field = NewObject<UPuffField>(Round);
			Field->SetupAttachment(Round->GetRootComponent());
			Field->SetStaticMesh(Sphere);
			Field->RegisterComponent();
			Field->Prewarm();
			Expect(!Field->IsVisible(), "empty_pools: prewarmed empty UPuffField must start hidden");
		}

		// Sea's prewarmed Drops and Mist start hidden while no splash has happened.
		if (ASea* Sea = ASea::Get(World))
		{
			TInlineComponentArray<UPuffField*> SeaFields(Sea);
			Expect(SeaFields.Num() == 2, "empty_pools: expected Sea Drops and Mist puff fields");
			for (const UPuffField* F : SeaFields) Expect(F && !F->IsVisible(), "empty_pools: idle Sea puff field must be hidden");
		}

		// FCornField never shows a 0-instance block component.
		FCornField Corn;
		Corn.Cols = 4; Corn.Rows = 4; Corn.X0 = 0.f; Corn.Y0 = 0.f;
		Corn.Stands.Init(1, 16);
		Corn.Lanes.Lay(4, 4, 0.f, 0.f);
		const TArray<UInstancedStaticMeshComponent*> CornComps = Corn.Plant(*Round, [](const FVector2f&) { return 100.f; });
		Expect(!CornComps.IsEmpty(), "empty_pools: CornField::Plant produced no components");
		if (!CornComps.IsEmpty())
		{
			Expect(!CornComps[0]->IsVisible(), "empty_pools: CornField block must start hidden before Show");
			Corn.Show(FVector::ZeroVector);
			Expect(CornComps[0]->IsVisible() && CornComps[0]->GetInstanceCount() == 16, "empty_pools: populated CornField block must be visible");
			CornComps[0]->ClearInstances();
			Corn.Show(FVector::ZeroVector);
			Expect(!CornComps[0]->IsVisible(), "empty_pools: 0-instance CornField block must stay hidden");
		}
	}

	/** Deep endless waves must not overflow multipliers/counts into Inf/NaN/negative or flood Queue, and NaN/Inf damage must never make surfers immortal. */
	static void TestEndlessDeepWaveOverflowAndNaN()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 701, "endless_deep_wave");
		if (!Round || !Car) return;
		const FGameData& D = FGameData::Get();
		const TArray<FWaveInfo> Usual = D.Waves("Normal", "Coast");
		const FWaveInfo Deep = D.EndlessWave(Usual, 600, "Coast");
		Expect(FMath::IsFinite(Deep.HealthMultiplier) && Deep.HealthMultiplier > 0.f, "EndlessWave(600) HealthMultiplier must stay finite and positive");
		Expect(FMath::IsFinite(Deep.DamageMultiplier) && Deep.DamageMultiplier > 0.f, "EndlessWave(600) DamageMultiplier must stay finite and positive");
		for (const FWaveGroup& G : Deep.Groups)
		{
			Expect(G.Count >= 1 && G.Count <= 1000000, "EndlessWave(600) group Count must stay positive and capped");
		}
		// FNewerEnemies::Health also computes pow(EndlessHealthGrowth, Extra).
		Round->bEndless = true;
		Round->WaveNow = Round->WaveCount() + 600;
		const float LeaderHp = Round->Crowd()->Newer.Health("SurferLeader", 1.f);
		Expect(FMath::IsFinite(LeaderHp) && LeaderHp > 0.f, "FNewerEnemies::Health must stay finite in deep endless");

		// Crowd::Spawn with Inf HealthScale and Hurt with NaN/Inf must keep surfer health finite.
		FSurfer& S = Round->Crowd()->Spawn("Surfer", 0, 10.f, 0.f, std::numeric_limits<float>::infinity(), std::numeric_limits<float>::infinity());
		Expect(FMath::IsFinite(S.Health) && FMath::IsFinite(S.MaxHealth) && S.Health > 0.f, "Crowd::Spawn must clamp non-finite health");
		Expect(FMath::IsFinite(S.Hits), "Crowd::Spawn must clamp non-finite Hits");
		const float BeforeHp = S.Health;
		Round->Crowd()->Hurt(S, std::numeric_limits<float>::quiet_NaN(), FDamageFrom{});
		Expect(FMath::IsFinite(S.Health) && S.Health == BeforeHp, "Crowd::Hurt(NaN) must not corrupt surfer health");
		Round->Crowd()->Hurt(S, std::numeric_limits<float>::infinity(), FDamageFrom{});
		Expect(FMath::IsFinite(S.Health) && S.Health == BeforeHp, "Crowd::Hurt(Inf) must not corrupt surfer health");

		// Huge group count in StartWave must not create hundreds of thousands of FGroup entries or overflow WaveSize.
		Round->Restart();
		Round->bEndless = true;
		FWaveInfo Huge = Usual.Last();
		Huge.Number = Usual.Num() + 1;
		Huge.Groups.Reset();
		Huge.Groups.Add({ "Surfer", 500000, 1, 1, 0.f, 10.f });
		Round->Waves.Reset();
		Round->Waves.Add(Huge);
		Round->WaveNow = 0;
		Round->StartWave();
		Expect(Round->Queue.Num() > 0 && Round->Queue.Num() <= 512, "StartWave must cap FGroup entries for huge endless waves");
		Expect(Round->WaveSize >= 500000, "StartWave WaveSize must stay positive without overflow");
		(void)World;
	}

	/** FFightBeat must track real wall-clock frame rate, not time-dilated Dt: 60 fps slow-mo stays unglided (every frame), and 120 fps fast-forward stays gliding (60 Hz). */
	static void TestFightBeatSlowMoAt60Hz()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 702, "fight_beat_slowmo");
		if (!Round || !Car) return;
		Round->StartWave();
		Round->Beat.Reset();
		const double SavedDelta = FApp::Delta_;

		// 60 fps real display, 0.25x aiming slow-mo -> Dt = 1/240s, RealDt = 1/60s.
		FApp::Delta_ = 1.0 / 60.0;
		const uint32 Before60 = Round->Beat.StepCount();
		for (int32 i = 0; i < 30; ++i) Round->Tick((1.f / 60.f) * 0.25f);
		const uint32 Steps60 = Round->Beat.StepCount() - Before60;
		Expect(!Round->Beat.IsGliding(), "60 fps during 0.25x slow-mo must not trip FightBeat gliding");
		Expect(Steps60 == 30, "60 fps during 0.25x slow-mo must step every frame, not skip 3 of 4 frames");

		// 120 fps real display, 2.0x game speed -> Dt = 1/60s, RealDt = 1/120s.
		Round->Beat.Reset();
		FApp::Delta_ = 1.0 / 120.0;
		for (int32 i = 0; i < 20; ++i) Round->Tick((1.f / 120.f) * 2.f); // warm up EMA
		const uint32 Before120 = Round->Beat.StepCount();
		for (int32 i = 0; i < 30; ++i) Round->Tick((1.f / 120.f) * 2.f);
		const uint32 Steps120 = Round->Beat.StepCount() - Before120;
		Expect(Round->Beat.IsGliding(), "120 fps at 2x speed must still glide at 60 Hz");
		Expect(Steps120 <= 18, "120 fps at 2x speed must step ~15 times in 30 frames, not 30 times");

		FApp::Delta_ = SavedDelta;
		(void)World;
	}

	/** Closing a loot picker after round end must never let RunawayChest re-open pick #2, and winning on the same frame a chest opens must leave loot closed and unpaused. */
	static void TestSameFrameWinAndRunawayChestCleanup()
	{
		// Part A: RunawayChest with Owed > 0 must not re-open when Close() runs after round is over.
		{
			ARoundGame* Round = nullptr;
			ABuggyPawn* Car = nullptr;
			UWorld* World = OpenCleanCoast(Round, Car, 703, "runaway_after_end");
			if (!Round || !Car) return;
			ASurprises* Surp = ASurprises::Of(Round);
			Expect(Surp != nullptr, "ASurprises missing");
			if (!Surp) return;
			Round->StartWave();
			Round->Loot()->Decide = nullptr;
			Surp->Chest.State = FRunawayChest::EState::Lies;
			Surp->Chest.Owed = 2;
			Surp->Chest.OpenNext(*Round);
			Expect(Round->Loot()->IsPicking() && Surp->Chest.Owed == 1, "RunawayChest pick #1 should be open with 1 owed");
			Round->Lose(false);
			Round->Loot()->Close();
			Expect(!Round->Loot()->IsPicking(), "Loot picker must stay closed after round ends even when RunawayChest owed another pick");
			Expect(Surp->Chest.Owed == 0, "RunawayChest must clear Owed picks once round is over");
			Expect(!World->IsPaused(), "World must not be re-paused by RunawayChest after round ends");
		}
		// Part B: Same-frame chest touch + last surfer dead (Win) must close the chest picker cleanly.
		{
			ARoundGame* Round = nullptr;
			ABuggyPawn* Car = nullptr;
			UWorld* World = OpenCleanCoast(Round, Car, 704, "same_frame_win_chest");
			if (!Round || !Car) return;
			Round->Waves.SetNum(1);
			Round->WaveNow = 0;
			Round->StartWave();
			Round->Queue.Reset();
			Round->Crowd()->Clear();
			Round->Loot()->Decide = nullptr;
			// Place a landed chest directly on the car so Chests->Advance() opens it in the same Fight() tick that CheckEnd() wins.
			Round->Loot()->Drop(Car->GetActorLocation(), false);
			Expect(Round->Loot()->Boxes.Num() == 1, "Chest should have spawned");
			if (Round->Loot()->Boxes.Num() == 1)
			{
				Round->Loot()->Boxes[0].bLanded = true;
				Round->Loot()->Boxes[0].Born = Round->Crowd()->Clock() - 2.0;
				Round->Loot()->Boxes[0].At = Car->GetActorLocation();
				Round->Loot()->Boxes[0].Floor = Car->GetActorLocation().Z;
			}
			Round->Fight(1.f / 60.f);
			Expect(Round->GetPhase() == ERoundPhase::Won, "Round should win when queue and crowd are empty");
			Expect(!Round->Loot()->IsPicking() && !Round->bLooting, "Same-frame Win + chest touch must not leave loot picker or bLooting stuck open");
			Expect(!World->IsPaused(), "Same-frame Win + chest touch must not leave world paused");
		}
	}

	/** If tank dies inside Surfers->Advance during Fight(), stale bRunning must not let Garage() grab/repair the car on that same dead frame. */
	static void TestStaleRunningAfterMidFightLoss()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 705, "stale_running_loss");
		if (!Round || !Car) return;
		Round->StartWave();
		Round->Queue.Reset();
		// Put damaged car directly inside the tank garage.
		const FVector2f TankAt = Round->Map().Tank;
		const double TankZ = Round->Tank() ? Round->Tank()->GetActorLocation().Z : double(Round->Crowd()->Ground(TankAt, 0.f));
		Car->SetActorLocation(FVector(TankAt.X, TankAt.Y, TankZ + 20.0));
		Car->ResetState(false);
		Round->Health = Round->MaxHealth * 0.4f;
		Round->RepairReady = -1.0;
		Round->TankHealth = 1.f;
		// Spawn a surfer already swinging at the tank, one frame before impact.
		FSurfer& S = Round->Crowd()->Spawn("Surfer", 0, Round->Map().Roads[0].Length() - 1.f, 0.f, 1.f, 10.f);
		S.Pos = FVector(TankAt.X, TankAt.Y + 400.f, TankZ);
		Round->Crowd()->SetMood(S, ESurferMood::HitTank);
		S.bSwinging = true;
		S.bSwingAtCar = false;
		const float Lands = FMath::Min(Round->Crowd()->Kind(S).Lands, S.Info->AttackSeconds * 0.6f);
		S.SwingTime = Lands - 0.005f;
		Round->Beat.Reset();
		Round->Fight(1.f / 60.f);
		Expect(Round->GetPhase() == ERoundPhase::Lost, "Tank-killing blow inside Surfers->Advance must lose the round");
		Expect(!Round->bInGarage && Car->IsFree(), "Stale bRunning after mid-Fight Lose() must not let Garage() hold the car");
		(void)World;
	}

	/** Restart resets bCrowned; CarLanded after IsOver() is ignored; Haunt does not drift while paused. */
	static void TestRoundRestartCarLandedAndPausedHaunt()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 706, "restart_land_haunt");
		if (!Round || !Car) return;
		Round->bCrowned = true;
		Round->Restart();
		Expect(!Round->bCrowned, "ARoundGame::Restart must reset bCrowned");

		// CarLanded after round is over must not increment Landings or keep LaunchedBy.
		Round->Lose(false);
		Round->LaunchedBy = 0;
		const int32 LandingsBefore = Round->News.Landings;
		FBuggyLanding Landing;
		Landing.AirTime = 1.5f;
		Round->CarLanded(Landing, 10.f);
		Expect(Round->News.Landings == LandingsBefore && Round->LaunchedBy == INDEX_NONE, "CarLanded after IsOver() must not mutate News or trigger launch blast");

		// Tick while paused must not drift Haunt toward a moved car.
		Round->Restart();
		Round->Tick(1.f / 60.f);
		const FVector2f HauntBefore = Round->Haunt;
		UGameplayStatics::SetGamePaused(World, true);
		Car->SetActorLocation(Car->GetActorLocation() + FVector(15000.0, 15000.0, 0.0));
		Round->Tick(1.f);
		Expect(FVector2f::Distance(Round->Haunt, HauntBefore) < 0.01f, "Haunt must not drift while the world is paused");
		UGameplayStatics::SetGamePaused(World, false);
	}

	/** Opening a non-Pause menu while paused during ADamFinale must call Finish(false) instead of trapping Round->bQuiet forever, and AimItem cancel must not wipe finale slow-mo. */
	static void TestDamFinaleExitsOnMenuWhilePaused()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 707, "dam_finale_menu_pause");
		if (!Round || !Car) return;
		ARoundController* PC = Cast<ARoundController>(World->GetFirstPlayerController());
		Expect(PC != nullptr, "RoundController missing");
		if (!PC) return;
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		SMenuScreens* Menus = PC->Menu();
		ADamFinale* Finale = World->SpawnActor<ADamFinale>();
		Expect(Finale != nullptr && Menus != nullptr, "ADamFinale or SMenuScreens missing");
		if (!Finale || !Menus) return;
		Finale->FindAll();
		Finale->Serial = Round->Serial;
		Finale->Begin(EFinaleAct::Win);
		Round->bQuiet = true;
		Expect(Finale->Now == EFinaleAct::Win, "Finale should be active in Win");

		// Pause menu keeps finale paused without cancelling it.
		Menus->Open(EMenu::Pause);
		UGameplayStatics::SetGamePaused(World, true);
		Finale->Tick(1.f / 60.f);
		Expect(Finale->Now == EFinaleAct::Win, "Pause menu should hold DamFinale paused, not cancel it");

		// Leaving to Title/Garage while paused must exit the finale cleanly and clear bQuiet.
		Menus->Open(EMenu::Title);
		UGameplayStatics::SetGamePaused(World, true);
		Finale->Tick(1.f / 60.f);
		Expect(Finale->Now == EFinaleAct::None && !Round->bQuiet, "Opening Title while paused must finish DamFinale and clear Round->bQuiet");
		UGameplayStatics::SetGamePaused(World, false);

		// Speed(1.f) must restore live FGameSettings::Live.Speed * TimeScale, not stale UsualSpeed.
		const float SavedLive = FGameSettings::Live.Speed;
		FGameSettings::Live.Speed = 1.f;
		Finale->Begin(EFinaleAct::Win);
		FGameSettings::Live.Speed = 1.5f;
		Finale->Speed(1.f);
		Expect(FMath::Abs(UGameplayStatics::GetGlobalTimeDilation(World) - 1.5f * UTunePanel::TimeScale) < 0.01f, "ADamFinale::Speed(1.f) must restore current Live.Speed");
		Finale->Finish(false);
		FGameSettings::Live.Speed = SavedLive;
	}

	/** Long-session double clocks (RoundClock::SendHome, ATankActor::Clock), positive XP star scale near pickup, and dead boss/leader map pruning. */
	static void TestLongSessionClocksAndCleanup()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 708, "long_session_clocks");
		if (!Round || !Car) return;
		// 1. RoundClock::SendHome must preserve double clock precision past 2^23 seconds.
		Round->Crowd()->Now = 10000000.25;
		RoundClock::SendHome(*Round->Crowd());
		Expect(FMath::Abs(Round->Crowd()->Clock() - 10000000.25) < 0.01, "RoundClock::SendHome must not truncate double clock through float");

		// 2. ATankActor::Clock must stay double precision and reset in Reset().
		ATankActor* Tank = Round->Tank();
		Expect(Tank != nullptr, "WaterTank missing");
		if (Tank)
		{
			Tank->Clock = 10000000.0;
			Tank->Clock += 0.016f;
			Expect(Tank->Clock > 10000000.005, "ATankActor::Clock must keep double precision in long sessions");
			Tank->Reset();
			Expect(Tank->Clock == 0.0, "ATankActor::Reset must reset Clock");
		}

		// 3. XP star scale must stay positive when D.Fly is near 1.0 (before fix: 1.6 - 0.95*2 = -0.3).
		Round->Drops.Reset();
		FXpDrop Drop;
		Drop.At = Car->GetActorLocation() + FVector(0, 0, 100);
		Drop.Xp = 5.f;
		Drop.Fly = 0.95f;
		Round->Drops.Add(Drop);
		if (!Round->Fx()->StarsSmall.Mesh) Round->Fx()->StarsSmall.Mesh = NewObject<UInstancedStaticMeshComponent>(Round->Fx());
		Round->Fx()->StarsSmall.Begin();
		const bool bSavedCull = FViewCull::bFxCull;
		FViewCull::bFxCull = false;
		Round->DrawWater();
		FViewCull::bFxCull = bSavedCull;
		Expect(Round->Fx()->StarsSmall.Now.Num() > 0, "DrawWater should emit XP star");
		if (Round->Fx()->StarsSmall.Now.Num() > 0)
		{
			const FVector Scale = Round->Fx()->StarsSmall.Now[0].GetScale3D();
			Expect(Scale.X > 0.f && Scale.Y > 0.f && Scale.Z > 0.f, "Flying XP star scale must stay positive near pickup");
		}

		// 4. Dead boss removed from Surfers must also be pruned from ACrowd::Pieces.
		Round->Crowd()->Clear();
		FSurfer& Boss = Round->Crowd()->Spawn("SharkRider", 0, 10.f, 0.f, 1.f, 1.f);
		const int32 BossId = Boss.Id;
		Round->Crowd()->Pieces.FindOrAdd(BossId);
		Expect(Round->Crowd()->Pieces.Contains(BossId), "Boss entry should exist in Pieces");
		Round->Crowd()->Hurt(Boss, Boss.MaxHealth * 10.f, FDamageFrom{});
		Round->Crowd()->PassTime(30.0);
		Round->Crowd()->Advance(0.05f);
		Expect(!Round->Crowd()->Pieces.Contains(BossId), "Removed dead boss must be pruned from ACrowd::Pieces");

		// 5. FNewerEnemies::Robbed must prune dead surfer IDs on its periodic sweep.
		Round->Crowd()->Newer.Robbed.Add(999999);
		Round->Crowd()->Newer.NextLook = 0.0;
		Round->Crowd()->Newer.Advance(0.05f);
		Expect(!Round->Crowd()->Newer.Robbed.Contains(999999), "FNewerEnemies::Robbed must prune dead surfer IDs");
		(void)World;
	}

	/** Two Lord Thermidors ringing their bell on the same step or sequentially must both spawn waiters without cancelling each other's waiter lure. */
	static void TestTwoThermidorsKeepBothWaiterCalls()
	{
		ARoundGame* Round = nullptr;
		ABuggyPawn* Car = nullptr;
		UWorld* World = OpenCleanCoast(Round, Car, 709, "two_thermidors");
		if (!Round || !Car) return;
		Round->StartWave();
		Round->Queue.Reset();
		Round->Crowd()->Clear();
		FSurfer& A = Round->Crowd()->Spawn("LordThermidor", 0, 15.f, 0.f, 1.f, 1.f);
		const int32 IdA = A.Id;
		FSurfer& B = Round->Crowd()->Spawn("LordThermidor", 0, 35.f, 0.f, 1.f, 1.f);
		const int32 IdB = B.Id;
		FFreshBosses& Fresh = Round->Crowd()->Fresh;
		FFreshBosses::FMind& MA = Fresh.Meet(*Round->Crowd()->Find(IdA, true));
		FFreshBosses::FMind& MB = Fresh.Meet(*Round->Crowd()->Find(IdB, true));
		MA.bArrived = MB.bArrived = true;
		MA.Stage = MB.Stage = 1;
		// Put both into Ring right before frame 45 (44 / 30 = 1.4666s).
		Fresh.Do(*Round->Crowd()->Find(IdA, true), MA, "Ring");
		Fresh.Do(*Round->Crowd()->Find(IdB, true), MB, "Ring");
		MA.Was = MB.Was = 43.f / 30.f;
		MA.Time = MB.Time = 43.5f / 30.f;
		Round->Crowd()->Advance(0.05f);
		Round->Crowd()->Advance(0.05f);
		int32 LuredWaiters = 0;
		TSet<int32> DistinctLures;
		for (const FSurfer& S : Round->Crowd()->Surfers)
		{
			if (!S.bDead && !S.Info->bBoss && S.Lure != 0) { ++LuredWaiters; DistinctLures.Add(S.Lure); }
		}
		Expect(LuredWaiters >= 10 && DistinctLures.Num() == 2, "Two Lord Thermidors ringing together must both spawn waiters with independent lures");
		(void)World;
	}

	/** Thundercloud reaction puff emission must be time-based, not frame-count-based (same rate at 60 fps and 240 fps). */
	static void TestThundercloudPuffCadenceFpsIndependent()
	{
		const auto RunAtFps = [](int32 Fps, const char* Tag) -> int32
		{
			ARoundGame* Round = nullptr;
			ABuggyPawn* Car = nullptr;
			UWorld* World = OpenCleanCoast(Round, Car, 710, Tag);
			if (!Round || !Car) return -1;
			AEndless* End = AEndless::Of(Round);
			if (!End || !Round->Fx() || !Round->Fx()->Puffs) return -1;
			Round->StartWave();
			Round->Queue.Reset();
			Round->Crowd()->Clear();
			Round->Fx()->Puffs->Puffs.Reset();
			AEndless::FShow Show;
			Show.Kind = EReaction::Thundercloud;
			Show.At = Car->GetActorLocation();
			Show.Life = 2.f;
			Show.Next = 10.f; // no lightning strikes, only cloud puffs
			End->Shows.Add(Show);
			const float Dt = 1.f / float(Fps);
			int32 Added = 0;
			for (int32 i = 0; i < Fps; ++i)
			{
				Round->Fx()->Puffs->Puffs.Reset();
				End->Advance(Dt);
				Added += Round->Fx()->Puffs->Puffs.Num();
			}
			(void)World;
			return Added;
		};
		const int32 Puffs60 = RunAtFps(60, "thunder_60");
		const int32 Puffs240 = RunAtFps(240, "thunder_240");
		Expect(Puffs60 > 0 && Puffs240 > 0 && Puffs240 <= Puffs60 + 5,
			"Thundercloud puff count over 1s at 240 fps must match 60 fps (got " + std::to_string(Puffs60) + " vs " + std::to_string(Puffs240) + ")");
	}

	struct FCase { const char* Name; std::function<void()> Fn; };

#if defined(__clang__)
	extern "C" int __llvm_profile_write_file(void) __attribute__((weak));
#endif

	static bool RunInChild(const FCase& C)
	{
		std::fflush(stdout);
		std::fflush(stderr);
		const pid_t Pid = fork();
		if (Pid == 0)
		{
			Failures.clear();
			C.Fn();
			std::error_code Ec;
			const std::string Prefix = "wb-risk-" + std::to_string(getpid()) + "-";
			for (const auto& Entry : std::filesystem::directory_iterator("/tmp", Ec))
			{
				const std::string Name = Entry.path().filename().string();
				if (Name.rfind(Prefix, 0) == 0) std::filesystem::remove_all(Entry.path(), Ec);
			}
#if defined(__clang__)
			if (__llvm_profile_write_file) __llvm_profile_write_file();
#endif
			if (Failures.empty()) _exit(0);
			for (const std::string& M : Failures) std::fprintf(stderr, "  FAIL [%s]: %s\n", C.Name, M.c_str());
			std::fflush(stderr);
			_exit(1);
		}
		int Status = 0;
		waitpid(Pid, &Status, 0);
		if (WIFEXITED(Status) && WEXITSTATUS(Status) == 0)
		{
			std::printf("PASS %s\n", C.Name);
			return true;
		}
		if (WIFSIGNALED(Status))
			std::fprintf(stderr, "CRASH %s (signal %d)\n", C.Name, WTERMSIG(Status));
		else
			std::fprintf(stderr, "FAIL %s (exit %d)\n", C.Name, WEXITSTATUS(Status));
		return false;
	}
}

int TestRisk(const std::string& Repo, const std::string& Maps, bool bIncludeKnownBugs, const std::string& OnlyCase)
{
	GLogLevel = ELogVerbosity::Error;
	RepoRoot = Repo;
	MapsRoot = Maps;
	FStage::Wake(Repo);
	if (!FStage::LoadMap(Maps, "Coast"))
	{
		std::fprintf(stderr, "risk: Coast map missing in %s\n", Maps.c_str());
		return 1;
	}

	std::vector<FCase> Cases = {
		{ "race_item_warnings", TestRaceItemWarnings },
		{ "driving_minute", TestDrivingMinute },
		{ "harder_end_grows", TestHarderEndGrows },
		{ "lost_round_ends_boss_moves", TestLostRoundEndsBossMoves },
		{ "standing_for_a_job_is_not_stuck", TestStandingForAJobIsNotStuck },
		{ "hitchhiker_gets_on_a_drifting_car", TestHitchhikerGetsOnADriftingCar },
		{ "play_has_its_own_dice", TestPlayHasItsOwnDice },
		{ "giant_kick_keeps_longer_stop", TestGiantKickKeepsLongerStop },
		{ "freezers_take_turns", TestFreezersTakeTurns },
		{ "early_rise_grows_in", TestEarlyRiseGrowsIn },
		{ "crowd_size_keeps_strength", TestCrowdSizeKeepsStrength },
		{ "tougher_map", TestTougherMap },
		{ "last_boss_at_tank", TestLastBossAtTank },
		{ "one_of_flood", TestOneOfFlood },
		{ "car_lasts", TestCarLasts },
		{ "boss_on_time", TestBossOnTime },
		{ "landing_room", TestLandingRoom },
		{ "hurricane_leaves_no_heap", TestHurricaneLeavesNoHeap },
		{ "second_start_is_told", TestSecondStartIsTold },
		{ "any_button_after_the_gamepad_was_gone", TestAnyButtonAfterTheGamepadWasGone },
		{ "gate_buttons", TestGateButtons },
		{ "arrows_keep_apart", TestArrowsKeepApart },
		{ "tower_tags_keep_apart", TestTowerTagsKeepApart },
		{ "driver_promises", TestDriverPromises },
		{ "profile_rewards_and_unlocks", TestProfileRewardsAndUnlocks },
		{ "profile_endless_and_stickers", TestProfileEndlessAndStickers },
		{ "profile_race_unlocks", TestProfileRaceUnlocks },
		{ "garage_upgrades_and_scaling", TestGarageUpgradesAndScaling },
		{ "roundsave_fidelity_and_cashin", TestRoundSaveFidelityAndCashIn },
		{ "loadout_evolutions_merges_cooldown", TestLoadoutEvolutionsMergesCooldown },
		{ "lightning_link_wires", TestLightningLinkWires },
		{ "round_tank_cap_and_lifeguard", TestTankCapAndLifeguardRescue },
		{ "round_endboss_ends_round", TestEndBossEndsRound },
		{ "boss_fresh_5_combat_phases", TestFreshBossesCombatPhases },
		{ "merged_towers_effect", TestMergedTowerCombatEffect },
		{ "tower_savings_and_goals", TestTowerSavingsAndGoals },
		{ "goal_buttons", TestGoalButtons },
		{ "island_orders", TestIslandOrders },
		{ "sell_and_plan", TestTwoGoalsAndSale },
		{ "tower_signs", TestTowerSigns },
		{ "landing_counts", TestLandingCounts },
		{ "build_undo", TestBuildUndo },
		{ "undo_after_driving", TestUndoAfterDriving },
		{ "pad_holds_view", TestPadHoldsView },
		{ "tow_truck_hook_and_move", TestTowTruckHookAndMove },
		{ "finds_wheel_cart_gnorman", TestFindsWheelCartGnorman },
		{ "marked_chest_carrier", TestChestCarriers },
		{ "chests_after_clock_restart", TestChestsAfterClockRestart },
		{ "dance_floor_drop_called_off", TestDanceFloorDropCalledOff },
		{ "tow_truck_gnorman_is_drawn", TestTowedGnormanIsDrawn },
		{ "crowd_worker_limits", TestCrowdWorkers },
		{ "crowd_draws_the_same_both_ways", TestCrowdDrawsTheSameBothWays },
		{ "moving_prop_at_edge", TestMovingPropAtEdge },
		{ "no_sun_is_looked_for_once_a_second", TestNoSunIsLookedForOnceASecond },
		{ "garage_lamps_only_on_the_moon", TestGarageLampsOnlyOnTheMoon },
		{ "garage_door_waits_for_the_camera", TestGarageDoorWaitsForTheCamera },
		{ "buffet_queue_stays_apart", TestBuffetQueueStaysApart },
		{ "held_from_driving_leaves_the_duck", TestHeldFromDrivingLeavesTheDuck },
		// The classic bosses were known failures while the harness had no model data. Since it plays with the real crowd.json
		// (pull request 434) they have their kinds and clip lengths, and both cases pass.
		{ "crowded_counters", TestCrowdedCounters },
		{ "short_event_waves", TestShortEventWaves },
		{ "boss_attack_marks", TestAttackMarks },
		{ "boss_classic_core_moves", TestClassicBossesCoreMoves },
		{ "boss_classic_clip_timed_attacks", TestClassicBossClipTimedAttacks },
		{ "window_away_before_the_level", TestWindowAwayBeforeTheLevel },
		{ "report_during_race_pause", TestReportDuringRacePause },
		{ "key_moved_to_h_still_drives", TestKeyMovedToHStillDrives },
		{ "page_keys_win", TestPageKeysWin },
		{ "wave_notes", TestWaveNotes },
		{ "special_squares_give_something", TestSpecialSquaresGiveSomething },
		{ "slow_square_slows", TestSlowSquareSlows },
		{ "special_square_build_undo_sell", TestSpecialSquareBuildUndoSell },
		{ "special_square_merges", TestSpecialSquareMerges },
		{ "merged_pair_keeps_both_squares", TestMergedPairKeepsBothSquares },
		{ "squares_help_the_helpers", TestSquaresHelpTheHelpers },
		{ "endless_picks_the_square_you_click", TestEndlessPicksTheSquareYouClick },
		{ "endless_moves_a_post_at_the_limit", TestEndlessMovesAPostAtTheLimit },
		{ "two_maxes_in_any_order", TestTwoMaxesInAnyOrder },
		{ "square_slow_keeps_its_own_time", TestSquareSlowKeepsItsOwnTime },
		{ "special_square_room_and_signs", TestSpecialSquareRoomAndSigns },
		{ "saved_towers_stay_on_old_squares", TestSavedTowersStayOnOldSquares },
		{ "tow_truck_sets_down_anywhere", TestTowTruckSetsDownAnywhere },
		{ "tow_truck_drives_on", TestTowTruckDrivesOn },
		{ "selling_clamantha_in_debt_keeps_rules_happy", TestSellingClamanthaInDebtKeepsRulesHappy },
		{ "menu_modals_forget_stale_buttons", TestMenuModalsForgetStaleButtons },
		{ "endless_screen_forgets_stale_buttons", TestEndlessScreenForgetsStaleButtons },
		{ "forget_tower_remaps_ice_and_specials", TestForgetTowerRemapsIceAndSpecials },
		{ "held_or_wrecked_car_no_recover", TestHeldOrWreckedCarDoesNotRecover },
		{ "whistler_rescue_and_garage_hold", TestWhistlerRescueAndGarageHold },
		{ "held_car_trick_geyser_and_short_hop", TestHeldCarBlocksTrickAndGeyserAndShortHopClearsLaunch },
		{ "crowdfast_roam_safe_way", TestCrowdFastRoamMatchesSerialSafeWay },
		{ "race_place_forces_combine", TestRacePlaceForcesCombine },
		{ "tow_hook_forgets_in_flight_shots", TestTowHookForgetsInFlightShots },
		{ "merged_tower_keeps_direct_damage", TestMergedTowerKeepsDirectDamage },
		{ "merged_tower_whistler_heal_and_repair", TestMergedTowerWhistlerHealAndRepair },
		{ "max_volume_tapes_survive_sell", TestMaxVolumeTapesSurviveSell },
		{ "clam_dividend_and_affordable_skip_merged_halves", TestClamDividendAndAffordableSkipMergedHalves },
		{ "kicker_does_not_fire_while_knocked_out", TestKickerDoesNotFireWhileKnockedOut },
		{ "glare_foghorn_fires_without_visual_shape", TestGlareFoghornFiresWithoutVisualShape },
		{ "storm_grid_skips_merged_halves", TestStormGridSkipsMergedHalves },
		{ "flamingo_keeps_cooldown_in_dense_crowd", TestFlamingoKeepsCooldownInDenseCrowd },
		{ "slip_and_slide_keeps_cooldown_in_dense_crowd", TestSlipAndSlideKeepsCooldownInDenseCrowd },
		{ "whistler_throw_releases_surviving_twin", TestWhistlerThrowReleasesSurvivingTwin },
		{ "fire_sharks_skips_target_killed_by_previous_bite", TestFireSharksSkipsTargetKilledByPreviousBite },
		{ "forget_tower_fixes_iced_by", TestForgetTowerFixesIcedBy },
		{ "fire_brigade_does_not_heal_wrecked_car", TestFireBrigadeDoesNotHealWreckedCar },
		{ "menu_spot_step", TestMenuSpotStep },
		{ "birds_pc_shadows_and_no_parked", TestBirdsPcShadowsAndNoParked },
		{ "birds_phone_no_shadow_and_no_parked", TestBirdsPhoneNoShadowAndNoParked },
		{ "birds_fast_turn_and_late_draws", TestBirdsFastTurnAndLateDraws },
		{ "phone_shadows_survive_changes", TestPhoneShadowsSurviveChanges },
		{ "empty_pools_and_corn_start_hidden", TestEmptyPoolsAndCornStartHidden },
		{ "endless_deep_wave_overflow_and_nan", TestEndlessDeepWaveOverflowAndNaN },
		{ "fight_beat_slowmo_at_60hz", TestFightBeatSlowMoAt60Hz },
		{ "same_frame_win_and_runaway_chest_cleanup", TestSameFrameWinAndRunawayChestCleanup },
		{ "stale_running_after_mid_fight_loss", TestStaleRunningAfterMidFightLoss },
		{ "round_restart_carlanded_and_paused_haunt", TestRoundRestartCarLandedAndPausedHaunt },
		{ "dam_finale_exits_on_menu_while_paused", TestDamFinaleExitsOnMenuWhilePaused },
		{ "long_session_clocks_and_cleanup", TestLongSessionClocksAndCleanup },
		{ "two_thermidors_keep_both_waiter_calls", TestTwoThermidorsKeepBothWaiterCalls },
		{ "thundercloud_puff_cadence_fps_independent", TestThundercloudPuffCadenceFpsIndependent },
		{ "race_autogas_runup_and_engine", TestRaceAutoGasRunUpAndEngine },
		{ "race_modal_eats_keys_and_blocks_restart", TestRaceModalEatsKeysAndBlocksRestart },
		{ "race_final_music_high_fps", TestRaceFinalMusicHighFps },
		{ "pipedream_shows_survive_hitch", TestPipeDreamShowsSurviveHitch },
		{ "drain_flood_clamps_hitch_dt", TestDrainFloodClampsHitchDt },
		{ "rival_uses_map_water_level", TestRivalUsesMapWaterLevel },
		{ "free_look_clamps_pitch_before_glide", TestFreeLookClampsPitchBeforeGlide },
		{ "car_looks_reset_home_and_truck_moves", TestCarLooksResetHomeAndTruckMoves },
		{ "buggy_reset_state_clears_nowhere_and_boost_kick", TestBuggyResetStateClearsNowhereAndBoostKick },
		{ "sharp_upscale_switches", TestSharpUpscaleSwitches },
		{ "low_vram_pool_and_fast_smooth", TestLowVramPoolPolicyAndFastSmooth },
	};
	(void)bIncludeKnownBugs; // --all is still accepted. Nothing is held back at the moment.

	int Ran = 0, Passed = 0;
	for (const FCase& C : Cases)
	{
		if (!OnlyCase.empty() && OnlyCase != C.Name) continue;
		++Ran;
		if (RunInChild(C)) ++Passed;
	}
	if (!OnlyCase.empty() && Ran == 0)
	{
		std::fprintf(stderr, "risk: unknown case '%s'\n", OnlyCase.c_str());
		return 1;
	}

	std::printf("\nRisk tests: %d/%d passed\n", Passed, Ran);
	return Passed == Ran ? 0 : 1;
}
