// Fuzzes Road Trip on purpose: random keys, menus, cards, exits, jobs, chests, pause, leave and continue, deaths during a boss and several things in the same frame,
// over whole trips on every route. Checks after every step: no NaN, nobody stuck, no card or board that can't be closed, money and XP never negative, clock only forward.
// Usage:
//   play tripfuzz <repo> [trips] [first_seed]   run fuzzed whole trips across all routes (parallel via HARNESS_AT_ONCE)
//   play tripfuzz <repo> --seed=<N>             reproduce one seed in-process with verbose diagnostics
//   play tripfuzz <repo> --regress              run deterministic regression tests for every fixed bug
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EndlessLand.h"
#include "GameSettings.h"
#include "InputKeyEventArgs.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripBot.h"
#include "TripCards.h"
#include "TripFoes.h"
#include "TripGround.h"
#include "TripJobs.h"
#include "TripRoute.h"
#include "TripSave.h"
#include "TripSettings.h"
#include "TripTables.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

TSharedRef<SWidget> TripScreen(ATripHud* Hud);

namespace
{
	bool Finite(double V) { return std::isfinite(V); }
	bool Finite(float V) { return std::isfinite(V); }
	bool Finite(const FVector& V) { return Finite(V.X) && Finite(V.Y) && Finite(V.Z); }
	bool Finite(const FVector2f& V) { return Finite(V.X) && Finite(V.Y); }
	bool Finite(const FRotator& R) { return Finite(R.Pitch) && Finite(R.Yaw) && Finite(R.Roll); }

	const TArray<FKey>& FuzzKeys()
	{
		static const TArray<FKey> Keys = {
			EKeys::W, EKeys::A, EKeys::S, EKeys::D,
			EKeys::LeftShift, EKeys::SpaceBar, EKeys::Enter, EKeys::Escape,
			EKeys::Tab, EKeys::Q, EKeys::E, EKeys::R, EKeys::X, EKeys::P, EKeys::G, EKeys::F, EKeys::C, EKeys::V,
			EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four,
			EKeys::Up, EKeys::Down, EKeys::Left, EKeys::Right,
			EKeys::LeftMouseButton, EKeys::RightMouseButton,
			EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right,
			EKeys::Gamepad_FaceButton_Left, EKeys::Gamepad_FaceButton_Top,
			EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left, EKeys::Gamepad_DPad_Right,
			EKeys::Gamepad_LeftShoulder, EKeys::Gamepad_RightShoulder, EKeys::Gamepad_Special_Right
		};
		return Keys;
	}

	TArray<FName> ReadFirstColumn(const TCHAR* File)
	{
		TArray<FName> Out;
		TripTables::Read(File, [&Out](const FDataRow& R) { if (R.Cells.Num() && !R.Cells[0].IsEmpty()) Out.Add(FName(*R.Cells[0])); });
		return Out;
	}

	struct FTripSession
	{
		UWorld* W = nullptr;
		ARoadTrip* T = nullptr;
		APlayerController* PC = nullptr;
		ATripHud* Hud = nullptr;
		TSharedPtr<SWidget> Screen;
		FGeometry Geo = FGeometry::MakeRoot({ 1920, 1080 }, FSlateLayoutTransform(1.f));
		double PrevExact = 0.;
		float PrevRound = 0.f;
		float StuckClock = 0.f;
		float BetweenTime = 0.f;
		int32 EmptyPickFrames = 0;
		int32 StepCount = 0;
		std::string FailReason;

		bool Open(const FString& Switches, uint64 Seed)
		{
			W = FStage::Open(Switches, Seed);
			T = ARoadTrip::In(W);
			if (!T || !T->Car() || !T->Land) { FailReason = "failed to open RoadTrip world"; return false; }
			PC = W->GetFirstPlayerController();
			Hud = W->SpawnActor<ATripHud>();
			Hud->SetOwner(PC);
			Screen = TripScreen(Hud);
			PrevExact = T->News.ExactSeconds;
			PrevRound = T->News.RoundSeconds;
			StuckClock = 0.f;
			BetweenTime = 0.f;
			EmptyPickFrames = 0;
			StepCount = 0;
			return true;
		}

		void Key(const FKey& K, bool bDown)
		{
			if (!PC) return;
			PC->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f));
		}

		void Tap(const FKey& K) { Key(K, true); Key(K, false); }

		void MoveMouse(float X, float Y)
		{
			if (!T) return;
			T->Pages.MouseMoved(*T, FVector2f(X, Y));
		}

		void ClickAt(float X, float Y)
		{
			MoveMouse(X, Y);
			Tap(EKeys::LeftMouseButton);
		}

		void TearDown()
		{
			if (W) FWorldDelegates::OnWorldBeginTearDown.Broadcast(W);
		}

		bool Step(float Dt, bool bPaint = true)
		{
			W->Step(Dt);
			++StepCount;
			Screen->Tick(Geo, FApp::Now_, Dt);
			if (bPaint || T->Pages.WantsMouse(*T) || T->Journey.IsBetween() || T->Pages.Settings.IsOpen())
			{
				FSlateWindowElementList List;
				Screen->OnPaint(FPaintArgs(), Geo, FSlateRect(0, 0, 1920, 1080), List, 0, FWidgetStyle(), true);
			}
			return Check(Dt);
		}

		bool Fail(const std::string& Why)
		{
			if (FailReason.empty())
			{
				char Buf[512];
				std::snprintf(Buf, sizeof Buf, "%s (t=%.2fs exact=%.4f paused=%d pauseTrip=%d pagesOpen=%d settings=%d picking=%d cards=%d sel=%d between=%d over=%d atFinish=%d stopping=%d boss=%d bosses=%d xp=%d money=%d bookMoney=%d)",
					Why.c_str(), T ? T->News.RoundSeconds : -1.f, T ? T->News.ExactSeconds : -1.,
					W ? int(W->IsPaused()) : -1, T ? int(T->bPauseTrip) : -1, T ? int(T->Pages.IsOpen()) : -1,
					T ? int(T->Pages.Settings.IsOpen()) : -1, T ? int(T->IsPicking()) : -1,
					T ? T->Meta.Cards(*T).Num() : -1, T ? T->SelectedCard : -1,
					T ? int(T->Journey.IsBetween()) : -1, T ? int(T->IsOver()) : -1, T ? int(T->bAtFinish) : -1,
					T ? int(T->bStopping) : -1, T ? T->BossId : -1, T ? T->BossCount : -1,
					T ? T->Xp : -1, T ? T->Meta.MoneyNow() : -1, FTripBook::Get().Money());
				FailReason = Buf;
			}
			return false;
		}

		bool Check(float Dt)
		{
			if (!T || !T->Car() || !T->Land || !T->Crowd() || !T->Loot() || !T->Arms()) return Fail("null RoadTrip subsystem");

			const ABuggyPawn& Car = *T->Car();
			const FVector Pos = Car.GetActorLocation();
			const FRotator Rot = Car.GetActorRotation();
			const FBuggyState& St = Car.GetState();

			// 1. No NaN / Inf in car, trip state, clock, crowd, dangers, drops, coins
			if (!Finite(Pos) || !Finite(Rot) || !Finite(St.Velocity) || !Finite(St.Boost) || !Finite(Car.GetSize()))
				return Fail("NaN/Inf in car state");
			if (!Finite(T->Health) || !Finite(T->MaxHealth) || T->MaxHealth <= 0.f || !Finite(T->TravelXp) ||
				!Finite(T->News.RoundSeconds) || !Finite(T->News.ExactSeconds) || !Finite(T->News.XpEarned) ||
				!Finite(T->Meta.Special.Charge) || !Finite(T->Meta.Special.Left))
				return Fail("NaN/Inf in trip scalars");
			if (!T->Land->AllZones().IsValidIndex(T->ZoneIndex))
				return Fail("ZoneIndex out of range");

			const float Floor = T->FloorAt(FVector2f(float(Pos.X), float(Pos.Y)));
			if (!Finite(Floor) || Pos.Z < Floor - 5000. || Pos.Z > Floor + 50000.)
				return Fail("car fell out of world or bad floor height");

			for (const FSurfer& S : T->Crowd()->Surfers)
			{
				if (!Finite(S.Pos) || !Finite(S.Vel) || !Finite(S.Health) || !Finite(S.MaxHealth) || !Finite(S.Yaw) || !Finite(S.Size))
					return Fail("NaN/Inf in surfer");
			}
			for (const FTripDanger& D : T->Enemies().Dangers)
			{
				if (!Finite(D.At) || !Finite(D.Way) || !Finite(D.Radius) || !Finite(D.Damage))
					return Fail("NaN/Inf in danger");
			}
			for (const FTripCoin& C : T->Meta.Money.Coins)
			{
				if (!Finite(C.At) || !Finite(C.Worth) || C.Worth < 0.f)
					return Fail("NaN/Inf or negative coin");
			}
			for (const FXpDrop& D : T->Drops)
			{
				if (!Finite(D.At) || !Finite(D.Xp) || D.Xp < 0.f)
					return Fail("NaN/Inf or negative XP drop");
			}

			// 2. Money and XP never negative
			if (T->Xp < 0) return Fail("negative Xp");
			if (T->TravelXp < 0.f) return Fail("negative TravelXp");
			if (T->Meta.MoneyNow() < 0) return Fail("negative trip money");
			if (FTripBook::Get().Money() < 0) return Fail("negative book purse money");
			if (FTripBook::Get().Earned() < 0) return Fail("negative book earned money");

			// 3. Clock only goes forward
			if (T->News.ExactSeconds < PrevExact - 1e-9) return Fail("ExactSeconds moved backwards");
			if (T->News.RoundSeconds < PrevRound - 1e-4f) return Fail("RoundSeconds moved backwards");

			// 4. Pause & UI state consistency (unless level is actively leaving/restarting)
			const bool bPicking = T->IsPicking();
			const int32 Cards = T->Meta.Cards(*T).Num();
			if (bPicking)
			{
				if (Cards <= 0)
				{
					if (++EmptyPickFrames > 1) return Fail("IsPicking true with 0 cards");
				}
				else
				{
					EmptyPickFrames = 0;
					if (T->SelectedCard < 0 || T->SelectedCard >= Cards)
						return Fail("SelectedCard out of bounds");
				}
			}
			else
			{
				EmptyPickFrames = 0;
			}

			if (!T->bStopping)
			{
				const bool bModal = T->bPauseTrip || T->Pages.IsOpen() || T->IsOver() || T->bAtFinish || T->Journey.IsBetween() || bPicking;
				if (bModal && !W->IsPaused())
					return Fail("modal or land transition active while world is NOT paused");
				if (!bModal && !T->Pages.Settings.IsOpen() && W->IsPaused())
					return Fail("world stuck paused with no modal, card or transition open");

				if (T->Journey.IsBetween())
				{
					BetweenTime += Dt;
					if (BetweenTime > 12.f) return Fail("Journey.IsBetween stuck > 12s");
				}
				else BetweenTime = 0.f;

				if (!bModal && !T->Pages.Settings.IsOpen())
				{
					if (T->News.ExactSeconds <= PrevExact) StuckClock += Dt;
					else StuckClock = 0.f;
					if (StuckClock > 2.5f) return Fail("trip clock frozen while unpaused and driving");
				}
				else StuckClock = 0.f;
			}

			PrevExact = T->News.ExactSeconds;
			PrevRound = T->News.RoundSeconds;
			return true;
		}

		// Attempts to close any open menus/cards/boards cleanly using ONLY real player keys.
		// Returns true when back to driving (or cleanly stopped/restarting), false if stuck.
		bool CloseAllModals(float MaxRealSeconds = 8.f)
		{
			const float Dt = 1.f / 60.f;
			float Spent = 0.f;
			float ActionWait = 0.f;
			while (Spent < MaxRealSeconds)
			{
				if (T->bStopping) return true;
				const bool bAny = T->Pages.Settings.IsOpen() || T->Pages.IsOpen() || T->bPauseTrip || T->bAtFinish || T->IsOver() || T->IsPicking();
				if (!bAny && !T->Journey.IsBetween()) return true;

				if (!Step(Dt, true)) return false;
				Spent += Dt;
				ActionWait += Dt;
				if (ActionWait < .15f) continue;
				ActionWait = 0.f;

				if (T->Journey.IsBetween()) continue;
				if (T->Pages.Settings.IsOpen())
				{
					Tap(EKeys::Escape);
				}
				else if (T->Pages.IsOpen())
				{
					if (T->Pages.bWaiting)
					{
						// Click "New trip" so we enter the garage, then close or drive
						Tap(EKeys::Right);
						Tap(EKeys::Enter);
					}
					else if (T->News.RoundSeconds > 0.f)
					{
						Tap(EKeys::Escape);
					}
					else
					{
						Tap(EKeys::SpaceBar);
					}
				}
				else if (T->IsOver())
				{
					// Wait out the 0.95s lock-out, then hit Try again
					if (Spent > 1.2f) Tap(EKeys::Enter);
				}
				else if (T->bAtFinish)
				{
					// Wait out the 0.95s lock-out, then pick "Drive on forever"
					if (Spent > 1.2f) Tap(EKeys::One);
				}
				else if (T->bPauseTrip)
				{
					Tap(EKeys::Escape);
				}
				else if (T->IsPicking())
				{
					if (T->Pages.Deck.IsReady()) Tap(EKeys::Enter);
				}
			}
			return Fail("could not close open card/menu/board within 8 real seconds");
		}
	};

	void ResetTripSettings()
	{
		TripSettings::Seed = 0;
		TripSettings::bPair = false;
		TripSettings::GoalSeconds = 1200.f;
		TripSettings::BossPeriod = 180.f;
		TripSettings::BossGoal = 6;
		TripSettings::CardsGoal = 0;
		TripSettings::XpRate = 1.f;
		TripSettings::ShowEvery = 55.f;
		TripSettings::PrizeTime = 48.f;
		TripSettings::Prizes = 1;
		TripSettings::bChallenges = false;
		TripSettings::bSpecials = true;
		TripSettings::bSpecialAuto = false;
		TripSettings::bSets = true;
		TripSettings::bGold = true;
		TripSettings::bShop = true;
		TripSettings::bJobs = true;
		TripSettings::bElites = true;
		TripSettings::bThemes = true;
		TripSettings::bBossShow = true;
		TripSettings::BossLength = 75.f;
		TripSettings::BossLasts = 75.f;
		TripSettings::BossTires = 0.f;
		TripSettings::BossHold = 1.8f;
		TripSettings::BossSlow = 1.2f;
		TripSettings::Density = 1.f;
		FTripPages::bFirst = false;
		FTripSave::bOn = true;
		FTripJourney::bExits = true;
		FTripJourney::OpensAfter = 4.f;
		FTripJourney::CoverLasts = 2.4f;
		FTripJobs::bOn = true;
	}

	// Runs one full fuzzed trip. Returns 0 on pass, 1 on failure (with diagnostics printed).
	int FuzzOneTrip(const std::string& Repo, int Seed, bool bVerbose)
	{
		FHarnessFiles::Saved = "/tmp/tripfuzz/" + std::to_string(getpid()) + "_" + std::to_string(Seed) + "/";
		FStage::Wake(Repo);
		FStage::LoadMap("", TEXT("Blank"));
		FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str())));
		FGameSettings::Get().DefaultKeys();

		ResetTripSettings();
		FTripSave::Forget();
		FTripBook& Book = FTripBook::Get();
		Book.Forget();
		Book.OpenAll();

		const TArray<FTripRoute>& Routes = TripRoutes::All();
		const TArray<FTripLevel>& Levels = TripRoutes::Levels();
		const TArray<FName> Cars = ReadFirstColumn(TEXT("trip_cars.csv"));
		const TArray<FName> Drivers = ReadFirstColumn(TEXT("trip_drivers.csv"));

		FRandomStream Rng(Seed * 7919 + 17);
		const FTripRoute& Route = Routes[(Seed - 1) % Routes.Num()];
		const FTripLevel& Level = Levels[(Seed / Routes.Num()) % Levels.Num()];
		const FName CarName = Cars.Num() ? Cars[Rng.RandHelper(Cars.Num())] : FName("Buggy");
		const FName DriverName = Drivers.Num() ? Drivers[Rng.RandHelper(Drivers.Num())] : FName("NanaNitro");
		const int32 Profile = (Seed - 1) % 6;

		// Vary starting purse & shop state
		Book.Pay(Rng.RandRange(0, 5000));
		if (Seed % 3 == 0) Book.BuyAll();
		else if (Seed % 3 == 1)
		{
			const TArray<FTripWare> Wares = Book.Shop();
			for (int32 i = 0; i < 4 && Wares.Num(); ++i) Book.Buy(Wares[Rng.RandHelper(Wares.Num())].Key);
		}
		Book.Pick("Route", Route.Name);
		Book.Pick("Level", Level.Name);
		Book.Pick("Car", CarName);
		Book.Pick("Driver", DriverName);
		if (Seed % 4 == 0 && FTripSets::All().Num()) Book.Pick("Badge", FTripSets::All()[Rng.RandHelper(FTripSets::All().Num())].Name);

		// Profile 5 tests longer pacing; Profiles 0-4 pack a complete 6-boss + King + endless whole trip (all stretches, exits, jobs, chests, cards, menus) so 1,000 ASan+UBSan trips cover every route thoroughly.
		const bool bLongTrip = (Profile == 5);
		TripSettings::GoalSeconds = bLongTrip ? 78.f : 48.f;
		TripSettings::BossPeriod = bLongTrip ? 11.f : 6.5f;
		TripSettings::BossGoal = 6;
		TripSettings::XpRate = bLongTrip ? 4.f : 8.f;
		TripSettings::ShowEvery = bLongTrip ? 18.f : 10.f;
		TripSettings::PrizeTime = bLongTrip ? 16.f : 9.f;
		TripSettings::BossLength = bLongTrip ? 8.f : 5.f;
		TripSettings::BossLasts = bLongTrip ? 2.5f : 1.5f;
		TripSettings::BossTires = bLongTrip ? 10.f : 6.f;
		TripSettings::Density = (Seed % 3 == 0) ? 1.f : 0.7f;
		FTripJourney::OpensAfter = 0.8f;
		FTripJourney::CoverLasts = 0.4f;

		if (Seed % 5 == 0) FTripPages::bFirst = true;

		FTripSession S;
		const FString Switches = FString::Printf(TEXT("-TripSeed=%d"), Seed);
		if (!S.Open(Switches, uint64(Seed)))
		{
			std::printf("FAIL seed=%d route=%s: %s\n", Seed, ToUtf8(*Route.Name.ToString()).c_str(), S.FailReason.c_str());
			return 1;
		}

		// If started on the garage screen, browse it randomly then press Space to drive.
		if (S.T->Pages.IsOpen())
		{
			for (int32 i = 0; i < 20; ++i)
			{
				const FKey& K = FuzzKeys()[Rng.RandHelper(FuzzKeys().Num())];
				if (K != EKeys::Escape && K != EKeys::Gamepad_FaceButton_Right) S.Tap(K);
				if (!S.Step(1.f / 30.f, true)) goto fail;
				if (S.T->bStopping) break;
			}
			if (S.T->bStopping)
			{
				// Garage chose a different route/car/level and requested reload: honor it like Unreal!
				S.TearDown();
				if (!S.Open(Switches, uint64(Seed))) goto fail;
			}
			else if (!S.CloseAllModals()) goto fail;
		}

		{
			FTripBot Bot;
			Bot.Who = (Profile == 3) ? FName("new") : (Seed % 2 ? FName("good") : FName("worker"));
			Bot.Dice.Initialize(Seed * 13 + 3);

			const TArray<FKey>& Keys = FuzzKeys();
			const float Dt = 1.f / 30.f;
			const float TargetTripSeconds = TripSettings::GoalSeconds + (bLongTrip ? 18.f : 12.f);
			const int32 MaxSteps = bLongTrip ? 6000 : 3800;

			int32 ReloadsDone = 0;
			int32 MaxReloads = (Profile == 2) ? 3 : 1;
			bool bDidBossDeathTest = false;
			bool bDidSameFrameStorm = false;
			bool bDidWonEndless = false;
			float NextChaos = Rng.FRandRange(1.0f, 2.4f);
			float NextJobKick = Rng.FRandRange(2.5f, 6.f);
			float CardWait = 0.f;
			int32 HoldKeyIdx = -1;
			float HoldLeft = 0.f;
			bool bInvincible = (Profile != 3); // Profile 3 intentionally lets/forces death during boss; others stay alive to reach all 6 bosses & king unless specifically testing death

			for (int32 StepNo = 0; StepNo < MaxSteps; ++StepNo)
			{
				ARoadTrip* T = S.T;
				if (T->bStopping)
				{
					// Cleanly exited or restarted via menu/wrecked/won board!
					if (bDidBossDeathTest || bDidWonEndless || StepNo > MaxSteps / 3) break;
					S.TearDown();
					if (!S.Open(Switches, uint64(Seed + StepNo))) goto fail;
					T = S.T;
					continue;
				}

				// Keep car alive in progression profiles so every route reaches all 6 bosses + king + endless
				if (bInvincible && !T->IsOver()) T->HealCar(T->CarMax());

				// Release held key when timer expires
				if (HoldKeyIdx >= 0 && (HoldLeft -= Dt) <= 0.f)
				{
					S.Key(Keys[HoldKeyIdx], false);
					HoldKeyIdx = -1;
				}

				// 1. Handle IsBetween(): Profile 1 & random bursts mash keys DURING land transitions!
				if (T->Journey.IsBetween())
				{
					if (Profile == 1 || Rng.FRand() < .25f)
					{
						static const FKey TransitionKeys[] = { EKeys::Escape, EKeys::G, EKeys::Enter, EKeys::SpaceBar, EKeys::P, EKeys::R, EKeys::X, EKeys::One, EKeys::Two, EKeys::Tab, EKeys::Q, EKeys::E };
						S.Tap(TransitionKeys[Rng.RandHelper(UE_ARRAY_COUNT(TransitionKeys))]);
						if (Rng.FRand() < .3f) S.ClickAt(Rng.FRandRange(0.f, 1920.f), Rng.FRandRange(0.f, 1080.f));
						if (Rng.FRand() < .3f) S.Tap(FGameSettings::Get().KeyOf(EAct::Item1, false));
						if (Rng.FRand() < .3f) S.Tap(FGameSettings::Get().KeyOf(EAct::Trick, false));
					}
					if (!S.Step(Dt, true)) goto fail;
					continue;
				}

				// 2. Handle Won screen (bAtFinish)
				if (T->bAtFinish)
				{
					// Spend a few frames mashing keys during lock-out, test Garage->Esc, then Drive on forever!
					for (int32 i = 0; i < 15; ++i)
					{
						S.Tap(Keys[Rng.RandHelper(Keys.Num())]);
						if (!S.Step(Dt, true)) goto fail;
						if (T->bStopping) break;
					}
					if (!T->bStopping)
					{
						// Wait past 0.95s lock-out
						for (int32 i = 0; i < 70 && T->bAtFinish && !T->bStopping; ++i)
							if (!S.Step(Dt, true)) goto fail;
						if (T->bAtFinish && !T->bStopping)
						{
							// Open garage from Won board, browse, Esc back to Won board, then pick "Drive on forever"
							S.Tap(EKeys::Two);
							for (int32 i = 0; i < 6; ++i) { S.Tap(EKeys::E); if (!S.Step(Dt, true)) goto fail; }
							if (T->Pages.IsOpen()) { S.Tap(EKeys::Escape); if (!S.Step(Dt, true)) goto fail; }
							for (int32 i = 0; i < 65 && T->bAtFinish && !T->bStopping; ++i)
								if (!S.Step(Dt, true)) goto fail;
							if (!S.CloseAllModals()) goto fail;
						}
					}
					bDidWonEndless = true;
					continue;
				}

				// 3. Handle Wrecked screen (IsOver)
				if (T->IsOver())
				{
					// Mash keys during lock-out, open Garage & Challenges and close back to Wrecked, then verify exit works
					for (int32 i = 0; i < 12; ++i)
					{
						S.Tap(Keys[Rng.RandHelper(Keys.Num())]);
						if (!S.Step(Dt, true)) goto fail;
						if (T->bStopping) break;
					}
					for (int32 i = 0; i < 70 && T->IsOver() && !T->bStopping; ++i)
						if (!S.Step(Dt, true)) goto fail;
					if (T->IsOver() && !T->bStopping)
					{
						// Open Garage (Second) and back
						S.Tap(EKeys::Two);
						for (int32 i = 0; i < 5; ++i) if (!S.Step(Dt, true)) goto fail;
						if (T->Pages.IsOpen()) { S.Tap(EKeys::Escape); if (!S.Step(Dt, true)) goto fail; }
						// Wait past 0.95s again and exit via Try again or Main menu
						for (int32 i = 0; i < 65 && T->IsOver() && !T->bStopping; ++i)
							if (!S.Step(Dt, true)) goto fail;
						if (!S.CloseAllModals()) goto fail;
					}
					if (!T->bStopping) { S.Fail("Wrecked screen did not close/restart"); goto fail; }
					break;
				}

				// 4. Handle Cards (IsPicking) with aggressive card fuzzing
				if (T->IsPicking())
				{
					CardWait += Dt;
					// Early presses before ReadyAt
					if (!T->Pages.Deck.IsReady())
					{
						if (Rng.FRand() < .35f) S.Tap(EKeys::One);
						if (Rng.FRand() < .2f) S.Tap(EKeys::P);
						if (Rng.FRand() < .2f) S.Tap(EKeys::R);
						if (Rng.FRand() < .2f) S.Tap(EKeys::X);
						if (Rng.FRand() < .2f) S.Tap(EKeys::Escape);
					}
					else
					{
						// Exercise Left/Right, P (pocket), R (roll), X (throw), mouse hover/click, 1..4, Enter
						const float U = Rng.FRand();
						if (CardWait > 2.2f)
						{
							// Guarantee progress after fuzzing this card screen
							S.Tap(EKeys::Enter);
						}
						else if (U < .15f) S.Tap(EKeys::Right);
						else if (U < .28f) S.Tap(EKeys::Left);
						else if (U < .40f) S.Tap(EKeys::P);
						else if (U < .50f) S.Tap(EKeys::R);
						else if (U < .60f) S.Tap(EKeys::X);
						else if (U < .70f)
						{
							// Hover a card or button, possibly right after R/X changed card count!
							S.MoveMouse(Rng.FRandRange(100.f, 1820.f), Rng.FRandRange(200.f, 1020.f));
							if (Rng.FRand() < .5f) S.Tap(EKeys::P);
							else if (Rng.FRand() < .5f) S.Tap(EKeys::LeftMouseButton);
						}
						else if (U < .85f) S.Tap(EKeys::One);
						else S.Tap(EKeys::Enter);
					}
					if (!S.Step(Dt, true)) goto fail;
					if (!T->IsPicking()) CardWait = 0.f;
					continue;
				}
				CardWait = 0.f;

				// 5. Handle open Pause / Garage / Settings menus
				if (T->bPauseTrip || T->Pages.IsOpen() || T->Pages.Settings.IsOpen())
				{
					// Fuzz inside menus briefly, then verify CloseAllModals returns cleanly to driving
					for (int32 i = 0; i < 8; ++i)
					{
						const FKey& K = Keys[Rng.RandHelper(Keys.Num())];
						if (K != EKeys::Escape) S.Tap(K);
						if (!S.Step(Dt, true)) goto fail;
						if (T->bStopping) break;
					}
					if (!T->bStopping && !S.CloseAllModals()) goto fail;
					continue;
				}

				// 6. Driving normally: steer with FTripBot + inject chaos events!
				Bot.Drive(*T, Dt);

				// Periodically drive straight through open exits and beat long-running bosses so every trip covers all 6 bosses + King + all lands + endless
				if (T->Journey.IsOpen() && T->Journey.OpenFor > 1.5f)
				{
					T->Journey.Take(*T, Rng.RandRange(0, T->Journey.Exits.Num() - 1));
					if (Profile == 1) { S.Tap(EKeys::Escape); T->Xp += T->Need(); }
				}
				if (T->BossId && T->Crowd()->Find(T->BossId))
				{
					const float BossWait = bLongTrip ? 5.f : 3.f;
					if (!(Profile == 3 && !bDidBossDeathTest && T->BossCount >= 1) && T->News.RoundSeconds - T->LastBoss > BossWait)
						T->BeatBoss();
				}

				// Profile 3 (or late endless): test death during a boss!
				if (!bDidBossDeathTest && T->BossId && T->Crowd()->Find(T->BossId))
				{
					if ((Profile == 3 && T->BossCount >= 1) || (bDidWonEndless && T->News.RoundSeconds > TargetTripSeconds - 6.f))
					{
						bDidBossDeathTest = true;
						bInvincible = false;
						// Test lethal damage during boss! Also on half of them kill boss on the EXACT same frame!
						if (Seed % 2 == 0) T->BeatBoss();
						T->HurtCar(1e7f, TEXT("Trip BossFuzz"), T->Crowd()->Find(T->BossId));
						if (!S.Step(Dt, true)) goto fail;
						continue;
					}
				}

				// Profile 4 (and occasional in others): SEVERAL THINGS IN THE SAME FRAME!
				if (!bDidSameFrameStorm && T->News.RoundSeconds > 12.f && (Profile == 4 || Seed % 7 == 0))
				{
					bDidSameFrameStorm = true;
					T->Xp += T->Need() * 2;
					T->Loot()->Incoming += 2;
					T->Meta.RulesOwed += 1;
					T->Meta.Special.Charge = 1.f;
					T->Trick.MakeReady();
					// Fire special + trick + Esc + P + R + X + Enter + mouse move/click on the exact same tick!
					S.Tap(FGameSettings::Get().KeyOf(EAct::Item1, false));
					S.Tap(FGameSettings::Get().KeyOf(EAct::Trick, false));
					S.Tap(EKeys::Escape);
					S.Tap(EKeys::P);
					S.Tap(EKeys::R);
					S.Tap(EKeys::X);
					S.Tap(EKeys::One);
					S.MoveMouse(1400.f, 500.f);
					S.Tap(EKeys::LeftMouseButton);
					if (!S.Step(Dt, true)) goto fail;
					if (!T->bStopping && !S.CloseAllModals()) goto fail;
					continue;
				}

				// Profile 2 (and once in every other trip after 21s): LEAVE AND CONTINUE via FTripSave!
				if (ReloadsDone < MaxReloads && T->News.RoundSeconds > 21.f + ReloadsDone * 12.f && !T->bAtFinish && !T->IsOver())
				{
					// Vary the exact state when saving & leaving: driving, mid-boss, mid-job, exits open, or with chests on ground
					const bool bGoodMoment = (Profile != 2) || (ReloadsDone == 0) || (ReloadsDone == 1 && (T->BossId || T->Journey.IsOpen() || T->Jobs.IsRunning())) || (ReloadsDone == 2 && T->News.RoundSeconds > 40.f);
					if (bGoodMoment && FTripSave::Keep(*T) && FTripSave::Has())
					{
						++ReloadsDone;
						const double SavedExact = T->News.ExactSeconds;
						const int32 SavedRank = T->Rank;
						const int32 SavedMoney = T->Meta.MoneyNow();
						S.TearDown();
						FTripSave::GoOnNext();
						if (!S.Open(FString::Printf(TEXT("-TripSeed=%d"), Seed + ReloadsDone * 10000), uint64(Seed + ReloadsDone * 10000))) goto fail;
						T = S.T;
						// Verify restored clock, rank, XP, money did not go backwards or negative
						if (T->News.ExactSeconds + .05 < SavedExact) { S.Fail("clock went backwards across leave-and-continue"); goto fail; }
						if (T->Rank < SavedRank) { S.Fail("rank dropped across leave-and-continue"); goto fail; }
						if (T->Xp < 0 || T->Meta.MoneyNow() < 0 || FTripBook::Get().Money() < 0) { S.Fail("negative XP or money after leave-and-continue"); goto fail; }
						if (T->Meta.MoneyNow() + 1 < SavedMoney) { S.Fail("trip money lost across leave-and-continue"); goto fail; }
						if (!S.Step(Dt, true)) goto fail;
						continue;
					}
				}

				// Periodically exercise Jobs across all 8 task kinds
				if ((NextJobKick -= Dt) <= 0.f)
				{
					NextJobKick = Rng.FRandRange(8.f, 16.f);
					if (!T->Jobs.IsRunning() && !T->Jobs.IsOffered() && !T->BossId && !T->Journey.IsOpen() && FTripJobs::All().Num())
					{
						const FTripJobInfo& J = FTripJobs::All()[Rng.RandHelper(FTripJobs::All().Num())];
						T->Jobs.Offer(*T, J.Name);
						if (Rng.FRand() < .6f && T->Jobs.IsOffered()) T->Jobs.Start(*T);
					}
				}

				// Periodic chaos bursts while driving: random keys, pause/menus/settings/confirm, chests, specials, tricks
				if ((NextChaos -= Dt) <= 0.f)
				{
					NextChaos = Rng.FRandRange(1.0f, 2.8f);
					const int32 Action = Rng.RandHelper(10);
					if (Action == 0)
					{
						const int32 MenuPick = Rng.RandHelper(6);
						if (MenuPick == 5)
						{
							// Direct mid-trip Garage open (like F1 'Open the garage') then Esc back to driving
							T->Pages.Open(*T);
							if (!S.Step(Dt, true)) goto fail;
							S.Tap(EKeys::E);
							if (!S.Step(Dt, true)) goto fail;
							S.Tap(EKeys::Escape);
							if (!S.Step(Dt, true)) goto fail;
						}
						else
						{
							// Open Pause -> navigate -> open Shop or Goals or Settings -> cancel Ask -> close back to driving
							S.Tap(EKeys::Escape);
							if (!S.Step(Dt, true)) goto fail;
							if (MenuPick == 0)
							{
								// Shop: buy & refund
								S.Tap(EKeys::G);
								for (int32 i = 0; i < 4; ++i) { S.Tap(EKeys::E); if (!S.Step(Dt, true)) goto fail; }
								S.Tap(EKeys::Enter);
								if (Rng.FRand() < .35f) S.Tap(EKeys::F);
							}
							else if (MenuPick == 1)
							{
								// Settings menu from pause: Down x3, Enter, browse, Esc
								for (int32 i = 0; i < 3; ++i) { S.Tap(EKeys::Down); if (!S.Step(Dt, true)) goto fail; }
								S.Tap(EKeys::Enter);
								if (!S.Step(Dt, true)) goto fail;
								S.Tap(EKeys::Down);
								S.Tap(EKeys::Right);
								if (!S.Step(Dt, true)) goto fail;
								S.Tap(EKeys::Escape);
							}
							else if (MenuPick == 2)
							{
								// Start over confirm dialog -> cancel with Esc
								for (int32 i = 0; i < 4; ++i) { S.Tap(EKeys::Down); if (!S.Step(Dt, true)) goto fail; }
								S.Tap(EKeys::Enter);
								if (!S.Step(Dt, true)) goto fail;
								S.Tap(EKeys::Escape);
							}
							else if (MenuPick == 3)
							{
								// Routes tab -> Surprise me / pick level -> Esc back
								S.Tap(EKeys::G);
								if (!S.Step(Dt, true)) goto fail;
								for (int32 i = 0; i < 6; ++i) { S.Tap(EKeys::Right); if (!S.Step(Dt, true)) goto fail; }
								S.Tap(EKeys::Escape);
							}
							else
							{
								// Just pause & resume immediately
								S.Tap(EKeys::Escape);
							}
						}
						if (!T->bStopping && !S.CloseAllModals()) goto fail;
					}
					else if (Action == 1)
					{
						// Hold a random key briefly while driving
						if (HoldKeyIdx >= 0) S.Key(Keys[HoldKeyIdx], false);
						HoldKeyIdx = Rng.RandHelper(Keys.Num());
						if (Keys[HoldKeyIdx] != EKeys::Escape) { S.Key(Keys[HoldKeyIdx], true); HoldLeft = Rng.FRandRange(.05f, .4f); }
						else HoldKeyIdx = -1;
					}
					else if (Action == 2)
					{
						// Trigger driver special + car trick
						T->Meta.Special.Charge = 1.f;
						T->Trick.MakeReady();
						S.Tap(FGameSettings::Get().KeyOf(EAct::Item1, false));
						S.Tap(FGameSettings::Get().KeyOf(EAct::Trick, false));
					}
					else if (Action == 3)
					{
						// Drop a normal or golden chest right in front of the car (or trigger Incoming directly)
						const FVector2f P = T->Ahead(8.f, 0.f);
						const FVector At(P.X, P.Y, T->FloorAt(P));
						if (Rng.FRand() < .5f) T->Loot()->DropGold(At);
						else T->Loot()->Drop(At, false, 0.f, true);
					}
					else if (Action == 4)
					{
						// Burst of 4 random non-Escape keys on one frame
						for (int32 k = 0; k < 4; ++k)
						{
							const FKey& K = Keys[Rng.RandHelper(Keys.Num())];
							if (K != EKeys::Escape) S.Tap(K);
						}
					}
					else if (Action == 5)
					{
						// Grant a level-up or chest right now to stress card/chest cadence
						if (Rng.FRand() < .5f) T->Xp += T->Need();
						else T->Loot()->Incoming += 1;
					}
					else if (Action == 6)
					{
						// Test camera/watch/behind keys + mouse look
						S.Tap(EKeys::C);
						S.Key(EKeys::X, true);
						if (!S.Step(Dt, false)) goto fail;
						S.Key(EKeys::X, false);
					}
					else if (Action == 7)
					{
						// Test empty-chest fallback (Prizes = -9) occasionally, then restore immediately
						TripSettings::Prizes = -9;
						T->Loot()->Incoming += 1;
						if (!S.Step(Dt, true)) { TripSettings::Prizes = 1; goto fail; }
						TripSettings::Prizes = 1;
					}
					else if (Action == 8)
					{
						// Non-lethal damage hit to exercise hurt markers, WhoopeeCushion, SecondSpare, Clean job failure
						T->HurtCar(T->CarMax() * .35f, TEXT("Trip FuzzHit"), nullptr);
					}
					else
					{
						// Random gamepad stick + buttons
						S.PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_LeftX, IE_Axis, Rng.FRandRange(-1.f, 1.f)));
						S.PC->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_LeftY, IE_Axis, Rng.FRandRange(-1.f, 1.f)));
						S.Tap(EKeys::Gamepad_FaceButton_Left);
					}
				}

				const bool bPaintNow = (StepNo % 18 == 0) || T->Pages.WantsMouse(*T) || T->Journey.IsBetween();
				if (!S.Step(Dt, bPaintNow)) goto fail;

				// Stop once the whole trip is won AND we've survived a stretch of endless (or reached target time)
				if (bDidWonEndless && T->News.RoundSeconds >= TargetTripSeconds) break;
				if (T->News.RoundSeconds >= TargetTripSeconds + 35.f) break;
			}

			if (HoldKeyIdx >= 0) S.Key(Keys[HoldKeyIdx], false);
			S.TearDown();
			if (bVerbose)
			{
				std::printf("ok   seed=%d profile=%d route=%s level=%s car=%s driver=%s t=%.1fs bosses=%d won=%d over=%d reloads=%d\n",
					Seed, Profile, ToUtf8(*Route.Name.ToString()).c_str(), ToUtf8(*Level.Name.ToString()).c_str(),
					ToUtf8(*CarName.ToString()).c_str(), ToUtf8(*DriverName.ToString()).c_str(),
					S.T->News.RoundSeconds, S.T->BossCount, int(S.T->bWonTrip), int(S.T->IsOver()), ReloadsDone);
			}
			FTripSave::Forget();
			Book.Forget();
			return 0;
		}

	fail:
		std::printf("FAIL seed=%d profile=%d route=%s level=%s car=%s driver=%s: %s\n",
			Seed, Profile, ToUtf8(*Route.Name.ToString()).c_str(), ToUtf8(*Level.Name.ToString()).c_str(),
			ToUtf8(*CarName.ToString()).c_str(), ToUtf8(*DriverName.ToString()).c_str(), S.FailReason.c_str());
		std::fflush(stdout);
		FTripSave::Forget();
		Book.Forget();
		return 1;
	}

	// Deterministic regression tests for bugs found during fuzzing.
	int RunRegressions(const std::string& Repo)
	{
		int Failed = 0;
		const auto Say = [&](bool bGood, const char* What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What); std::fflush(stdout); };
		FHarnessFiles::Saved = "/tmp/tripfuzz-reg/" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo);
		FStage::LoadMap("", TEXT("Blank"));
		FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str())));
		FGameSettings::Get().DefaultKeys();

		// Baseline sanity check: open a trip and verify clean step + close
		{
			ResetTripSettings();
			FTripSave::Forget();
			FTripBook::Get().Forget();
			FTripBook::Get().OpenAll();
			FTripSession S;
			bool bOk = S.Open(TEXT("-TripSeed=1"), 1);
			for (int32 i = 0; bOk && i < 60; ++i) bOk = S.Step(1.f / 60.f, true);
			Say(bOk, "tripfuzz regression harness baseline");
			S.TearDown();
		}

		// Regression 1: Pause/menus during land transition (Journey.IsBetween) must not unpause mid-transition or behind menus
		{
			ResetTripSettings();
			FTripSave::Forget();
			FTripBook::Get().Forget();
			FTripBook::Get().OpenAll();
			FTripBook::Get().Pick("Route", "WorldTour");
			FTripSession S;
			bool bOk = S.Open(TEXT("-TripSeed=1"), 1);
			for (int32 i = 0; bOk && i < 10; ++i) bOk = S.Step(1.f / 60.f, true);
			if (bOk)
			{
				S.T->Journey.Open(*S.T);
				bOk = S.T->Journey.IsOpen();
			}
			if (bOk)
			{
				S.T->Journey.Take(*S.T, 0);
				bOk = S.T->Journey.IsBetween() && FStage::World->IsPaused();
			}
			// Esc twice during transition must NOT open Pause or unpause the world
			if (bOk)
			{
				S.Tap(EKeys::Escape);
				bOk = S.Step(1.f / 60.f, true) && !S.T->bPauseTrip && S.T->Journey.IsBetween() && FStage::World->IsPaused();
			}
			if (bOk)
			{
				S.Tap(EKeys::Escape);
				bOk = S.Step(1.f / 60.f, true) && !S.T->bPauseTrip && S.T->Journey.IsBetween() && FStage::World->IsPaused();
			}
			// Even if Esc+G is pressed during transition, Pause/Garage must stay closed and transition completes cleanly
			if (bOk)
			{
				S.Tap(EKeys::Escape);
				S.Tap(EKeys::G);
				for (int32 i = 0; bOk && i < 400 && S.T->Journey.IsBetween(); ++i) bOk = S.Step(1.f / 60.f, true);
				bOk = bOk && !S.T->Journey.IsBetween() && !FStage::World->IsPaused() && !S.T->bPauseTrip && !S.T->Pages.IsOpen();
			}
			// If Pause + Garage were somehow open before transition finishes, Between() must NOT unpause behind them
			if (bOk)
			{
				S.T->Journey.Open(*S.T);
				if (S.T->Journey.IsOpen())
				{
					S.T->Journey.Take(*S.T, 0);
					S.T->bPauseTrip = true;
					S.T->Pages.Open(*S.T);
					for (int32 i = 0; bOk && i < 400 && S.T->Journey.IsBetween(); ++i) bOk = S.Step(1.f / 60.f, true);
					bOk = bOk && !S.T->Journey.IsBetween() && S.T->Pages.IsOpen() && FStage::World->IsPaused();
					if (bOk) bOk = S.CloseAllModals() && !FStage::World->IsPaused();
				}
			}
			Say(bOk, "bug1: land transition ignores pause/menus and never unpauses mid-transition or behind open pages");
			S.TearDown();
		}

		// Regression 2: Lethal damage outside TravelStep (or while paused/picking cards/at finish) must pause, save, and clear stale pause/chest states
		{
			ResetTripSettings();
			FTripSave::Forget();
			FTripBook::Get().Forget();
			FTripBook::Get().OpenAll();
			FTripSession S;
			bool bOk = S.Open(TEXT("-TripSeed=4"), 4);
			for (int32 i = 0; bOk && i < 15; ++i) bOk = S.Step(1.f / 60.f, true);
			// Case A: lethal hit right before Tick (outside TravelStep)
			if (bOk)
			{
				S.T->HurtCar(1e7f, TEXT("Trip RegressDeath"), nullptr);
				bOk = S.T->IsOver() && S.Step(1.f / 60.f, true) && FStage::World->IsPaused() && S.T->bSaved && !S.T->bPauseTrip;
			}
			// Pressing Esc on Wrecked must NOT unpause a dead car
			if (bOk)
			{
				S.Tap(EKeys::Escape);
				bOk = S.Step(1.f / 60.f, true) && FStage::World->IsPaused() && S.T->IsOver();
			}
			S.TearDown();

			// Case B: lethal hit while Pause is open and cards are picking and bAtFinish is set
			FTripSession S2;
			if (bOk) bOk = S2.Open(TEXT("-TripSeed=10"), 10);
			for (int32 i = 0; bOk && i < 15; ++i) bOk = S2.Step(1.f / 60.f, true);
			if (bOk)
			{
				S2.T->Xp += S2.T->Need();
				bOk = S2.Step(1.f / 60.f, true) && S2.T->IsPicking();
			}
			if (bOk)
			{
				S2.T->bPauseTrip = true;
				S2.T->bAtFinish = true;
				S2.T->HurtCar(1e7f, TEXT("Trip RegressBoth"), nullptr);
				bOk = S2.Step(1.f / 60.f, true) && FStage::World->IsPaused() && S2.T->bSaved && !S2.T->bPauseTrip && !S2.T->IsPicking();
			}
			Say(bOk, "bug2: lethal damage outside TravelStep pauses, saves, and clears pause/chest pick cleanly");
			S2.TearDown();
		}

		// Regression 3: SelectedCard must never go out of bounds on stale Card hover after Throw/Roll or before P/X/Enter
		{
			ResetTripSettings();
			FTripSave::Forget();
			FTripBook::Get().Forget();
			FTripBook::Get().OpenAll();
			FTripBook::Get().BuyAll();
			FTripSession S;
			bool bOk = S.Open(TEXT("-TripSeed=3"), 3);
			for (int32 i = 0; bOk && i < 15; ++i) bOk = S.Step(1.f / 60.f, true);
			if (bOk)
			{
				S.T->Xp += S.T->Need();
				bOk = S.Step(1.f / 60.f, true) && S.T->IsPicking();
			}
			// Wait until card deck is ready to accept input, painting spots for all cards
			for (int32 i = 0; bOk && i < 30 && !S.T->Pages.Deck.IsReady(); ++i) bOk = S.Step(1.f / 60.f, true);
			if (bOk)
			{
				const int32 WasCount = S.T->Meta.Cards(*S.T).Num();
				bOk = WasCount >= 2;
				if (bOk)
				{
					// Simulate stale out-of-bounds SelectedCard (e.g. from hovering stale Card spot before next paint)
					S.T->SelectedCard = WasCount + 2;
					S.Tap(EKeys::P);
					bOk = S.Step(1.f / 60.f, false) && S.T->Meta.Cards(*S.T).IsValidIndex(S.T->SelectedCard);
				}
				if (bOk)
				{
					// Negative SelectedCard must also be clamped cleanly before P/Left/Right
					S.T->SelectedCard = -3;
					S.Tap(EKeys::P);
					bOk = S.Step(1.f / 60.f, false) && S.T->Meta.Cards(*S.T).IsValidIndex(S.T->SelectedCard);
				}
				if (bOk)
				{
					// Banish a card (X) so card count shrinks, then sweep mouse across stale painted Card spots BEFORE next paint, then press P
					const int32 BeforeThrow = S.T->Meta.Cards(*S.T).Num();
					S.T->SelectedCard = BeforeThrow - 1;
					S.Tap(EKeys::X);
					for (float Mx = 200.f; Mx <= 1720.f; Mx += 80.f) S.MoveMouse(Mx, 560.f);
					S.Tap(EKeys::P);
					bOk = S.Step(1.f / 60.f, true) && (!S.T->IsPicking() || S.T->Meta.Cards(*S.T).IsValidIndex(S.T->SelectedCard));
				}
				if (bOk && S.T->IsPicking()) bOk = S.CloseAllModals();
			}
			Say(bOk, "bug3: SelectedCard stays in bounds on stale hover and P/X after card deck shrinks");
			S.TearDown();
		}

		// Regression 4: Opening Garage directly mid-trip (e.g. from F1) and closing with Esc must unpause back to driving
		{
			ResetTripSettings();
			FTripSave::Forget();
			FTripBook::Get().Forget();
			FTripBook::Get().OpenAll();
			FTripSession S;
			bool bOk = S.Open(TEXT("-TripSeed=7"), 7);
			for (int32 i = 0; bOk && i < 15; ++i) bOk = S.Step(1.f / 60.f, true);
			if (bOk)
			{
				S.T->Pages.Open(*S.T);
				bOk = S.Step(1.f / 60.f, true) && S.T->Pages.IsOpen() && FStage::World->IsPaused();
			}
			if (bOk)
			{
				S.Tap(EKeys::Escape);
				bOk = S.Step(1.f / 60.f, true) && !S.T->Pages.IsOpen() && !FStage::World->IsPaused();
			}
			// Opening Garage from Pause and pressing Esc must return to Pause and stay paused
			if (bOk)
			{
				S.Tap(EKeys::Escape);
				bOk = S.Step(1.f / 60.f, true) && S.T->bPauseTrip && FStage::World->IsPaused();
			}
			if (bOk)
			{
				S.Tap(EKeys::G);
				bOk = S.Step(1.f / 60.f, true) && S.T->Pages.IsOpen() && S.T->bPauseTrip && FStage::World->IsPaused();
			}
			if (bOk)
			{
				S.Tap(EKeys::Escape);
				bOk = S.Step(1.f / 60.f, true) && !S.T->Pages.IsOpen() && S.T->bPauseTrip && FStage::World->IsPaused();
			}
			if (bOk) bOk = S.CloseAllModals() && !FStage::World->IsPaused();
			Say(bOk, "bug4: closing mid-trip Garage with Esc unpauses when no other modal is active, stays paused over Pause");
			S.TearDown();
		}

		// Regression 5: Saving while an open Chest screen is showing must not duplicate the chest, and saving during an open Rule screen must preserve rulesOwed
		{
			ResetTripSettings();
			FTripSave::Forget();
			FTripBook::Get().Forget();
			FTripBook::Get().OpenAll();
			FTripSession S;
			bool bOk = S.Open(TEXT("-TripSeed=5"), 5);
			if (bOk) { S.T->News.ExactSeconds = 25.0; S.T->News.RoundSeconds = 25.f; }
			for (int32 i = 0; bOk && i < 10; ++i) bOk = S.Step(1.f / 60.f, false);
			if (bOk)
			{
				// Open a chest screen (prizes are applied immediately on open)
				S.T->Loot()->Boxes.Reset();
				S.T->Loot()->Incoming = 1;
				for (int32 i = 0; bOk && i < 20 && !S.T->IsPicking(); ++i) bOk = S.Step(1.f / 60.f, true);
				bOk = bOk && S.T->IsPicking() && S.T->Meta.About() == ETripPick::Chest && S.T->Loot()->Incoming == 0;
			}
			if (bOk)
			{
				bOk = FTripSave::Keep(*S.T) && FTripSave::Has();
				S.TearDown();
				FTripSave::GoOnNext();
				if (bOk) bOk = S.Open(TEXT("-TripSeed=5001"), 5001);
				// Reloaded trip must NOT spawn a duplicate chest on the road
				if (bOk) bOk = S.T->Loot()->Boxes.IsEmpty() && S.T->Loot()->Incoming == 0;
			}
			if (bOk)
			{
				// Now open a Rule pick screen and save before picking a rule
				S.T->Meta.RulesOwed = 1;
				for (int32 i = 0; bOk && i < 20 && !S.T->IsPicking(); ++i) bOk = S.Step(1.f / 60.f, true);
				bOk = bOk && S.T->IsPicking() && S.T->Meta.About() == ETripPick::Rule && S.T->Meta.RulesOwed == 0;
			}
			if (bOk)
			{
				bOk = FTripSave::Keep(*S.T) && FTripSave::Has();
				S.TearDown();
				FTripSave::GoOnNext();
				if (bOk) bOk = S.Open(TEXT("-TripSeed=5002"), 5002);
				// Reloaded trip must still owe that rule!
				if (bOk) bOk = S.T->Meta.RulesOwed == 1;
			}
			Say(bOk, "bug5: saving during open chest does not duplicate chest, saving during open rule preserves rulesOwed");
			S.TearDown();
			FTripSave::Forget();
		}

		std::printf("%d failed\n", Failed);
		return Failed ? 1 : 0;
	}
}

int TestTripFuzz(const std::string& Repo, const std::vector<std::string>& Args)
{
	bool bRegress = false;
	int OnlySeed = 0;
	int Trips = 18;
	int FirstSeed = 1;
	int Positional = 0;
	for (const std::string& A : Args)
	{
		if (A == "--regress") bRegress = true;
		else if (A.rfind("--seed=", 0) == 0) OnlySeed = std::atoi(A.c_str() + 7);
		else if (Positional == 0) { Trips = std::max(1, std::atoi(A.c_str())); ++Positional; }
		else if (Positional == 1) { FirstSeed = std::max(1, std::atoi(A.c_str())); ++Positional; }
	}
	if (bRegress) return RunRegressions(Repo);
	if (OnlySeed > 0) return FuzzOneTrip(Repo, OnlySeed, true);

	const int AtOnce = std::max(1, std::getenv("HARNESS_AT_ONCE") ? std::atoi(std::getenv("HARNESS_AT_ONCE")) : 4);
	std::map<pid_t, int> Running;
	int Next = FirstSeed;
	const int Last = FirstSeed + Trips - 1;
	int Done = 0, Failed = 0;
	std::fflush(stdout);
	std::fflush(stderr);

	while (Next <= Last || !Running.empty())
	{
		while (Next <= Last && int(Running.size()) < AtOnce)
		{
			const int Seed = Next++;
			const pid_t P = fork();
			if (P < 0) { std::perror("fork"); return 1; }
			if (P == 0) _exit(FuzzOneTrip(Repo, Seed, false));
			Running[P] = Seed;
		}
		if (Running.empty()) break;
		int St = 0;
		const pid_t P = wait(&St);
		if (P < 0) break;
		const int Seed = Running[P];
		Running.erase(P);
		++Done;
		if (!WIFEXITED(St) || WEXITSTATUS(St) != 0)
		{
			++Failed;
			if (WIFSIGNALED(St)) std::printf("FAIL seed=%d: crashed with signal %d\n", Seed, WTERMSIG(St));
			std::fflush(stdout);
		}
		if (Done % 25 == 0 || Done == Trips)
		{
			std::printf("tripfuzz progress: %d / %d done, %d failed\n", Done, Trips, Failed);
			std::fflush(stdout);
		}
	}
	std::printf("%d trips, %d failed\n", Done, Failed);
	return Failed ? 1 : 0;
}
