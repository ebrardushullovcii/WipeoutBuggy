#include "MenuTest.h"
#include "Items.h"
#include "TimerManager.h"
#include "CardSigns.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Challenges.h"
#include "Components/AudioComponent.h"
#include "Crowd.h"
#include "RoundClock.h"
#include "FirstHour.h"
#include "FlyerFacts.h"
#include "Sound/SoundBase.h"
#include "TunePanel.h"
#include "UObject/UObjectIterator.h"
#include "DamFinale.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Finds.h"
#include "Framework/Application/SlateApplication.h"
#include "GameData.h"
#include "GameSettings.h"
#include "HAL/FileManager.h"
#include "InputKeyEventArgs.h"
#include "Arsenal.h"
#include "LookOne.h"
#include "LootField.h"
#include "MovingWater.h"
#include "Newcomers.h"
#include "MergedTowers.h"
#include "RoundSave.h"
#include "TimerManager.h"
#include "MapActors.h"
#include "MenuScreens.h"
#include "OnePaint.h"
#include "PathLines.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "ProblemZip.h"
#include "Problems.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerCount.h"
#include "RoundTest.h"
#include "SignKit.h"
#include "SmallShapes.h"
#include "Surprises.h"
#include "TowTower.h"
#include "TowerSquares.h"
#include "Tutorial.h"
#include "TowerActor.h"
#include "Trucks.h"
#include "UnrealClient.h"
#include "WeaponMerge.h"

AMenuTest::AMenuTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bTickEvenWhenPaused = true;
}

UProfile& AMenuTest::Me() const { return *UProfile::Get(this); }

void AMenuTest::Begin(const FString& InName)
{
	Name = InName;
	FNonstop::bByHand = true; // every step here starts its own wave
	// These save files start empty, and Play would ask each of them about the tutorial. Only the tests about somebody new want that.
	if (Name != TEXT("firsthour") && Name != TEXT("newcomer") && Name != TEXT("first")) FFirstHour::AskedOn = 0;
	FParse::Value(FCommandLine::Get(), TEXT("MenuTag="), Tag);
	FString Video, FFmpeg;
	// The riders' film starts with its wave, not with the title.
	if (Name != TEXT("riders") && FParse::Value(FCommandLine::Get(), TEXT("MenuVideo="), Video) && FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), FFmpeg)) { Tape.Start(Video, FFmpeg); Sign::FilmTime = 0; }
}

void AMenuTest::Press(const FKey& K)
{
	if (!Player.IsValid()) return;
	Then([this, K] { for (const EInputEvent E : { IE_Pressed, IE_Released }) Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, E, E == IE_Pressed ? 1.f : 0.f)); });
}

void AMenuTest::Point(FName Spot) { Then([this, Spot] { Menu->Spots.Focus(Spot); }); }

void AMenuTest::Fill()
{
	const auto Is = [this](EMenu P) { return TFunction<bool()>([this, P] { return Menu->Current() == P; }); };
	const auto Keys = [this](TArray<FKey> K) { return TFunction<void()>([this, K] { for (const FKey& One : K) Press(One); }); };
	if (Name == TEXT("departure") || Name == TEXT("departurefilm") || Name == TEXT("departurecopy") || Name == TEXT("garagepairs")) { FillDeparture(); return; }
	if (Name == TEXT("controlcheck") || Name == TEXT("control137")) { FillControlCheck(); return; }
	if (Name == TEXT("buttons") || Name == TEXT("buttonsload")) { FillButtons(); return; }
	if (Name == TEXT("screenwalk")) { FillScreenWalk(); return; }
	if (Name == TEXT("book")) { FillBook(); return; }
	if (Name == TEXT("cartricks")) { FillTricks(); return; }
	if (Name == TEXT("f3twice")) { FillFriends(); return; }
	if (Name == TEXT("presses")) { FillPresses(); return; }
	if (Name == TEXT("newcomer")) { FillNewcomer(); return; }
	if (Name == TEXT("gate")) { FillGate(); return; }
	if (Name == TEXT("auto")) { FillAuto(); return; }
	if (Name == TEXT("picture")) { FillPicture(); return; }
	if (Name == TEXT("phonedrive")) { FillPhoneDrive(); return; }
	if (Name == TEXT("phonetexts")) { FillPhoneTexts(); return; }
	if (Name == TEXT("phoneedges")) { FillPhoneEdges(); return; }
	if (Name == TEXT("views")) { FillViews(); return; }
	if (Name == TEXT("boost")) { FillBoost(); return; }
	if (Name == TEXT("fire")) { FillFire(); return; }
	if (Name == TEXT("wavesigns")) { FillWaveSigns(); return; }
	if (Name == TEXT("crowded")) { FillCrowded(); return; }
	if (Name == TEXT("bossway")) { FillBossWay(); return; }
	if (Name == TEXT("towerwindow")) { FillTowerWindow(); return; }
	if (Name == TEXT("flashes")) { FillFlashes(); return; }
	if (Name == TEXT("finishtip")) { FillFinishTip(); return; }
	if (Name == TEXT("mergeonce")) { FillMergeOnce(); return; }
	if (Name == TEXT("clothes")) { FillClothes(); return; }
	if (Name == TEXT("icecube")) { FillIceCube(); return; }
	if (Name == TEXT("shipcompany")) { FillShipCompany(); return; }
	if (Name == TEXT("f1")) { FillTune(); return; }
	if (Name == TEXT("mappage")) { FillMapPage(); return; }
	if (Name == TEXT("runaway")) { FillRunaway(); return; }
	if (Name == TEXT("drivers"))
	{
		const auto Mine = [this](FName Who) { return TFunction<bool()>([this, Who] { return Me().Owns("Driver", Who); }); };
		const auto Go = [this](float Throttle, float Steer, bool bSlide) { ABuggyPawn* Car = Round->Car(); Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = Throttle; Car->AutoInput.Steer = Steer; Car->AutoInput.bDrift = bSlide; };
		const int32 KevinsWave = FGameData::Get().Table("unlocks").Get("Driver_Kevin").Int("Amount");
		Stops = {
			{ TEXT("ride_locked"), 1.2f, [this] { Menu->Open(EMenu::Ride); Point("Driver2"); }, [this] { return !Me().CanUse("Driver", "BigTuna") && Menu->ShownDriver == 2; } },
			// The dam brings Big Tuna, and nobody hears of him before.
			{ TEXT("not_yet"), 1.2f, [this] { Menu->StartRound(); Then([this] { Round->News.bOnBoss = true; }); }, [this] { return !Me().Owns("Driver", "BigTuna") && !FChallenges::IsKnown("BigTuna", Me()); }, false },
			{ TEXT("start"), 1.5f, [this] { ARoundGame::Mode = "Normal"; /* the short test is over before Kevin's wave comes */ Me().Unlock("Map", "Redwater"); Me().Unlock("Map", "Dam"); Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); } },
			{ TEXT("note"), .8f, [this] { Round->News.KnightsBeaten = 5; }, [this] { return FMath::IsNearlyEqual(Me().Challenge("SirFloats"), 5.f) && Menu->Goals.Notes.Num() == 1; } },
			{ TEXT("knights"), 1.f, [this] { Round->News.KnightsBeaten = 50; }, Mine("SirFloats") },
			{ TEXT("snacks"), .6f, [this] { Round->News.DropsTaken = 499; }, [this] { return !Me().Owns("Driver", "CaptainCrumbs"); }, false },
			{ TEXT("snack_500"), .6f, [this] { Round->News.DropsTaken = 500; }, Mine("CaptainCrumbs"), false },
			{ TEXT("boss"), .6f, [this] { Round->News.bOnBoss = true; }, Mine("BigTuna"), false },
			// Six jumps with a breath in between. Five aren't enough, and small hops don't count.
			{ TEXT("jumps_5"), 1.5f, [this] { for (int32 i = 0; i < 5; ++i) Then([this] { ++Round->News.Landings; Round->News.LastAir = .8f; }); Then([this] { ++Round->News.Landings; Round->News.LastAir = .2f; }); }, [this] { return !Me().Owns("Driver", "DJCoconut") && Me().Challenge("DJCoconut") == 5.f; }, false },
			{ TEXT("jumps_late"), 5.5f, [] {}, [this] { return !Me().Owns("Driver", "DJCoconut"); }, false },
			{ TEXT("jumps_6"), 1.2f, [this] { for (int32 i = 0; i < 6; ++i) Then([this] { ++Round->News.Landings; Round->News.LastAir = .8f; }); }, Mine("DJCoconut"), false },
			// Really sideways, for the last three seconds of ten minutes.
			{ TEXT("sideways"), 9.f, [this, Go] { Me().SetChallenge("Pinchy", FChallenges::Need("Pinchy") - 1.f); Go(1.f, 0.f, false); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [this, Go] { Go(1.f, 1.f, true); KillsWas = Me().Changes; }, 2.2f, false); }, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: saved %d times while drifting between two waves"), Me().Changes - KillsWas); return Me().Owns("Driver", "Pinchy") && Me().Changes - KillsWas < 8; }, false },
			{ TEXT("places"), 1.6f, [this, Go] { Go(0.f, 0.f, false); const TArray<FTransform> All = Round->Loot()->AllPlaces(); for (int32 i = 0; i < All.Num(); ++i) Then([this, Place = All[i].GetLocation()] { Round->Car()->PlaceAt(Place + FVector(0, 0, 140), FVector::ForwardVector); }); }, Mine("LuckyLou") },
			// Into the sea, for real, for the tenth time.
			{ TEXT("sea"), 3.f, [this] { Me().SetChallenge("ProfessorPuddle", 9.f); const FVector T(Round->Map().Tank.X, Round->Map().Tank.Y, 0); Round->Car()->PlaceAt(FVector(30000., T.Y, 60.), FVector::ForwardVector, 5.f); }, Mine("ProfessorPuddle"), false },
			// Touching the wheel in Kevin's first wave spoils it. In the next one nobody moves.
			{ TEXT("wave_moved"), 1.5f, [this, Go, KevinsWave] { Round->Car()->BackToStart(); Round->SkipTo(KevinsWave); Round->StartWave(); Go(1.f, 0.f, false); }, nullptr, false },
			{ TEXT("wave_moved_over"), 1.5f, [this, Go] { Go(0.f, 0.f, false); Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return !Me().Owns("Driver", "Kevin") && Round->GetPhase() == ERoundPhase::Ready; }, false },
			{ TEXT("wave_still"), 1.5f, [this] { Round->StartWave(); }, [this, KevinsWave] { return Round->Wave() == KevinsWave + 1; }, false },
			{ TEXT("wave_still_over"), 1.5f, [this] { Round->SkipQueue(); Round->Crowd()->Clear(); }, Mine("Kevin") },
			{ TEXT("won"), .4f, [this] { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); }, nullptr, false },
			{ TEXT("who_is_it"), 2.f, [] { ARoundGame::Mode = "Playtest"; }, [this] { return Me().Owns("Driver", "TinaTorque") && Menu->Current() == EMenu::Meet && Me().NewDrivers().Num() == 9; } },
			{ TEXT("meet"), 2.4f, [] {}, Is(EMenu::Meet) },
			{ TEXT("later"), .5f, Keys({ EKeys::Escape }), [this] { return Menu->Current() == EMenu::Meet && Me().NewDrivers().Num() == 8; }, false },
			{ TEXT("meet_2"), 2.6f, [] {}, Is(EMenu::Meet) },
			{ TEXT("take"), .5f, Keys({ EKeys::Enter }), [this] { return Menu->Pick.Driver != "NanaNitro" && Me().NewDrivers().Num() == 7; }, false },
			{ TEXT("rest"), 1.6f, [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); }, nullptr, false },
			{ TEXT("result"), 3.f, [this] { Menu->Greeted(Me().NewDrivers()[0]); }, Is(EMenu::Result) },
			{ TEXT("ride"), 1.2f, [this] { Menu->Pick.Driver = "BigTuna"; Me().Choose(Menu->Pick); Menu->ShownDriver = 2; Menu->Open(EMenu::Ride); }, [this] { return Me().Loadout().Driver == "BigTuna"; } },
			{ TEXT("tuna_drives"), 2.f, [this] { Menu->StartRound(); }, [this] { return Round->DriverName() == "BigTuna" && FMath::IsNearlyEqual(Round->Arms()->Load.Power.Area, .1f, .001f); } },
			{ TEXT("floats"), 1.f, [this] { Round->SwapDriver("SirFloats"); Round->StartWave(); const float Was = Round->CarHealth(); Round->HurtCar(20.f); ChestTime = Was - Round->CarHealth(); Round->HurtCar(20.f); Left2 = Was - Round->CarHealth(); }, [this] { return ChestTime == 0.f && Left2 > 10.f; } },
			{ TEXT("kevin"), 1.f, [this] { Menu->Pick.Driver = "Kevin"; Menu->StartRound(); }, [this] { return Round->DriverName() == "Kevin" && Round->ActingDriver() != "Kevin" && Menu->Goals.Notes.Num() == 1; } } };
		// Everybody once, in the seat.
		for (const FName Who : FChallenges::Everyone()) Stops.Add({ TEXT("seat_") + Who.ToString(), .5f, [this, Who] { Round->SwapDriver(Who); }, [this, Who] { return Round->DriverName() == Who && UProfile::InGame("Driver", Who); } });
		return;
	}
	if (Name == TEXT("lying"))
	{
		// The hop for a car on its roof or side, see ABuggyPawn::WatchForTrouble. A car that lies or hangs gets it at once.
		// A car at the top of a jump gets none, and keeps the air time its tricks are paid for.
		struct FSeen { double Since = 0, Hop = -1, Flown = 0; float Air = 0.f, Before = 0.f; int32 Kicks = 0; FVector Start = FVector::ZeroVector; FQuat Turn = FQuat::Identity; TArray<UBoxComponent*> Walls; };
		const TSharedRef<FSeen> Seen = MakeShared<FSeen>();
		const auto Begin = [this, Seen] { ABuggyPawn* Car = Round->Car(); Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Seen->Since = GetWorld()->GetTimeSeconds(); Seen->Hop = -1; Seen->Flown = 0; Seen->Air = 0.f; Seen->Kicks = 0; Seen->Before = Car->GetState().Velocity.Z; };
		// A hop is a kick upwards from one frame to the next, with no ground to push off from.
		const auto Kicked = [this, Seen]
		{
			const FBuggyState& B = Round->Car()->GetState();
			const bool bKick = B.Velocity.Z - Seen->Before > 350.f && B.Velocity.Z > 250.f && B.GroundedWheels < 2;
			Seen->Before = B.Velocity.Z;
			return bKick;
		};
		const auto Below = [this]
		{
			FCollisionQueryParams Q(SCENE_QUERY_STAT(MenuTestLying), true, Round->Car());
			FHitResult Hit;
			const FVector At = Round->Car()->GetActorLocation();
			return GetWorld()->LineTraceSingleByChannel(Hit, At, At - FVector(0, 0, 10000), ECC_Vehicle, Q) ? Hit.Distance / 100.f : 100.f;
		};
		const auto Hops = [this, Seen, Kicked, Below](const TCHAR* How)
		{
			return [this, Seen, Kicked, Below, How]
			{
				if (Seen->Hop < 0 && Kicked()) { Seen->Hop = GetWorld()->GetTimeSeconds() - Seen->Since; UE_LOG(LogTemp, Display, TEXT("MENU: %s, %d wheels down, %.1f m of air below its middle: the hop came after %.2f s"), How, Round->Car()->GetState().GroundedWheels, Below(), Seen->Hop); }
				return Seen->Hop >= 0;
			};
		};
		Stops = {
			{ TEXT("start"), 2.f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this, Seen] { if (!Round->Car()) return false; Seen->Start = Round->Car()->GetActorLocation(); Seen->Turn = Round->Car()->GetActorQuat(); return !Menu->IsOpen(); } },
			{ TEXT("roof"), 3.f, [this, Seen, Begin] { Round->bEndlessHealth = true; Round->Car()->SetActorLocationAndRotation(Seen->Start + FVector(0, 0, 90), Seen->Turn * FQuat(FVector::ForwardVector, PI), false, nullptr, ETeleportType::ResetPhysics); Begin(); }, [this, Seen]
			{
				const double Now = GetWorld()->GetTimeSeconds() - Seen->Since;
				if (Seen->Hop < 0 && Now > .2 && Round->Car()->GetState().GroundedWheels > 2 && Round->Car()->GetActorUpVector().Z > .8) { Seen->Hop = Now; UE_LOG(LogTemp, Display, TEXT("MENU: on its roof: back on its wheels after %.2f s"), Now); }
				return Seen->Hop >= 0;
			}, true, true },
			// Two rails along the car, under its belly and between its wheels. No wheel reaches anything, and under the middle of the car it goes down four metres.
			{ TEXT("edge"), 3.f, [this, Seen, Begin]
			{
				const FVector F = Seen->Turn.GetForwardVector().GetSafeNormal2D(), Right(-F.Y, F.X, 0);
				const FVector Ground(Seen->Start.X, Seen->Start.Y, Round->Crowd()->Ground(FVector2f(Seen->Start.X, Seen->Start.Y), Seen->Start.Z));
				for (const double Side : { -40., 40. })
				{
					UBoxComponent* Rail = NewObject<UBoxComponent>(this);
					Rail->SetBoxExtent(FVector(170, 10, 200));
					Rail->SetWorldLocationAndRotation(Ground + Right * Side + FVector(0, 0, 200), F.Rotation());
					Rail->SetCollisionObjectType(ECC_WorldStatic);
					Rail->SetCollisionResponseToAllChannels(ECR_Ignore);
					Rail->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
					Rail->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
					Rail->RegisterComponent();
					Seen->Walls.Add(Rail);
				}
				Round->Car()->SetActorLocationAndRotation(Ground + FVector(0, 0, 445), Seen->Turn, false, nullptr, ETeleportType::ResetPhysics);
				Begin();
			}, Hops(TEXT("hanging on two rails")), true, true },
			// Straight up, three seconds in the air, and slower than a lying car for most of a second at the top.
			{ TEXT("jump"), 7.f, [this, Seen, Begin] { for (UBoxComponent* Wall : Seen->Walls) Wall->DestroyComponent(); Seen->Walls.Reset(); Round->Car()->BackToStart(); Begin(); Round->Car()->Toss(FVector(0, 0, 1500)); Seen->Before = 1500.f; }, [this, Seen, Kicked]
			{
				const FBuggyState& B = Round->Car()->GetState();
				const double Now = GetWorld()->GetTimeSeconds() - Seen->Since;
				if (Seen->Flown > 0) return true;
				Seen->Air = FMath::Max(Seen->Air, B.AirTime);
				// The toss itself is a kick, and takes a frame to show.
				const bool bKick = Kicked();
				Seen->Kicks += bKick && Now > .3;
				if (B.GroundedWheels < 3 || Now < 1.) return false;
				Seen->Flown = Now;
				UE_LOG(LogTemp, Display, TEXT("MENU: a jump straight up: %.2f s in the air, %.2f s of them counted, %d kicks on the way"), Seen->Flown, Seen->Air, Seen->Kicks);
				return true;
			}, true, true },
			{ TEXT("counted"), .3f, [] {}, [Seen] { return Seen->Flown > 2. && Seen->Air > Seen->Flown - .5 && Seen->Kicks == 0; }, false } };
		return;
	}
	if (Name == TEXT("tricks"))
	{
		const auto Go = [this](float Throttle) { ABuggyPawn* Car = Round->Car(); Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = Throttle; };
		// A crowd in front of the hood, close enough to be there in a second.
		// The car on the first road, and forty people on it who walk towards the tank and the hood
		const auto OnRoad = [this]
		{
			const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f; const FVector2f P = R.At(From), F = -R.Forward(From);
			Round->Crowd()->Clear();
			Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
			for (int32 i = 0; i < 40; ++i) Round->Crowd()->Spawn("Surfer", 0, From - 12.f - i / 5 * 1.6f, (i % 5 - 2) * 95.f, 1.f, 0.f);
		};
		// They are held there. A walking surfer is pulled back to its place on the road, and would be gone before the car comes down.
		const auto Crowd = [this] { const FVector C = Round->Car()->GetActorLocation(), F = Round->Car()->GetActorForwardVector(); int32 i = 0; for (FSurfer& S : Round->Crowd()->Surfers) { const FVector To = C + F * (900. + 110. * (i / 5)) + FVector(-F.Y, F.X, 0) * (i % 5 - 2) * 95.; S.Pos = FVector(To.X, To.Y, Round->Crowd()->Ground(FVector2f(To.X, To.Y), C.Z)); Round->Crowd()->Stop(S, 4.f, false, INDEX_NONE, true); ++i; } };
		Stops = {
			{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Round->Trick.Exists() && Round->Trick.Charge() >= 1.f; } },
			{ TEXT("on_the_road"), .5f, [this, Go, OnRoad] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); OnRoad(); Go(0.f); }, [this] { return Round->SurfersLeft() >= 40; }, false },
			{ TEXT("board_out"), .22f, [this, Go, OnRoad] { OnRoad(); Go(1.f); Press(EKeys::F); KillsWas = Round->News.Kills; ChestTime = Round->CarHealth(); }, [this] { return Round->Trick.IsOn(); } },
			{ TEXT("surfing"), 1.1f, [] {}, [this] { return Round->Trick.IsOn(); } },
			{ TEXT("surfed"), 1.2f, [] {}, [this] { int32 Carried = 0; for (const FSurfer& S : Round->Crowd()->Surfers) Carried += S.TrickUse == Round->Trick.Used; UE_LOG(LogTemp, Display, TEXT("MENU: %d carried the car, %d beaten, %.0f km/h"), Carried, Round->News.Kills - KillsWas, Round->Car()->GetState().Velocity.Size2D() * .036); return Carried + Round->News.Kills - KillsWas >= 5 && Round->CarHealth() >= ChestTime; } },
			{ TEXT("board_back"), 3.2f, [Go] { Go(0.f); }, [this] { return !Round->Trick.IsOn() && Round->Trick.Charge() < .5f; } },
			{ TEXT("too_early"), .3f, [this] { KillsWas = Round->Trick.Refused; Press(EKeys::F); }, [this] { return !Round->Trick.IsOn() && Round->Trick.Refused == KillsWas + 1; } },
			{ TEXT("gamepad"), .4f, [this] { Round->Trick.MakeReady(); Press(EKeys::Gamepad_RightThumbstick); }, [this] { return Round->Trick.IsOn(); }, false },
			{ TEXT("flat_ground"), 1.6f, [this, Go] { Go(0.f); Round->Crowd()->Clear(); Round->Car()->BackToStart(); }, [this] { return Round->Car()->GetState().GroundedWheels > 2; }, false },
			{ TEXT("flop_ground"), .4f, [this] { FCarTrick::Forced = "BellyFlop"; Round->ResetTrick(); KillsWas = Round->Trick.Refused; Press(EKeys::F); }, [this] { return !Round->Trick.IsOn() && Round->Trick.Refused == KillsWas + 1; }, false },
			{ TEXT("flop_air"), .75f, [this, Crowd] { Round->SkipQueue(); Round->DropSurfers(40); Crowd(); const FVector F = Round->Car()->GetActorForwardVector(); KillsWas = Round->News.Kills; Round->Car()->Toss(FVector(F.X * 1100., F.Y * 1100., 1250.)); }, [this] { return Round->Car()->GetState().GroundedWheels == 0; }, false },
			{ TEXT("flop"), .45f, [this] { Press(EKeys::F); }, [this] { return Round->Trick.Used > 0 && !Round->Trick.IsOn(); } },
			// The truck bounces after a flop, for two seconds and more. So this waits for the wheels instead of looking at a fixed moment.
			{ TEXT("flop_done"), 6.f, [Go] { Go(0.f); }, [this, bSaid = false]() mutable { const bool bDown = Round->Car()->GetState().GroundedWheels > 2; if (bDown && !bSaid) { bSaid = true; UE_LOG(LogTemp, Display, TEXT("MENU: %d beaten by the flop"), Round->News.Kills - KillsWas); } return bDown && Round->News.Kills > KillsWas; }, true, true },
			{ TEXT("own_again"), .3f, [this] { FCarTrick::Forced = NAME_None; Round->ResetTrick(); }, [this] { return FString(Round->Trick.Title()) == TEXT("Crowd surf"); }, false } };
		return;
	}
	if (Name == TEXT("danger"))
	{
		// Signs for people away from the roads: lines and numbers while building, and arrows by side.
		const auto Free = [this] { int32 N = 0; for (const ACrowd::FTrail& T : Round->Crowd()->Trails()) N += T.bFree; return N; };
		Stops = {
			{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; ACrowd::FreeShare = 0.75f; ACrowd::bCalmStart = false; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("lines"), 1.2f, [this] { Round->SetBuilding(true); }, [this, Free]
			{
				// Everybody has to arrive at the tank, and nobody takes a second to work out.
				const double T0 = FPlatformTime::Seconds(); ACrowd::Detour += .001f; const TArray<ACrowd::FTrail>& All = Round->Crowd()->Trails();
				const double Ms = (FPlatformTime::Seconds() - T0) * 1000.; int32 Lost = 0;
				for (const ACrowd::FTrail& T : All) if (T.bFree) Lost += !T.Points.Num() || FVector2f::Distance(FVector2f(T.Points.Last().X, T.Points.Last().Y), Round->Map().Tank) > 2000.f;
				UE_LOG(LogTemp, Display, TEXT("MENU: %d of %d walk freely, %d never arrive, %.1f ms"), Free(), All.Num(), Lost, Ms);
				return All.Num() == 100 && Free() >= 70 && Free() <= 80 && Lost == 0 && Ms < 100.;
			} },
			{ TEXT("sees"), .8f, Keys({ EKeys::Enter }), [this] { return Round->IsBuilding(); } },
			{ TEXT("sees_next"), .8f, Keys({ EKeys::Right }), [this] { return Round->IsBuilding(); } },
			{ TEXT("no_one_free"), .8f, [] { ACrowd::FreeShare = 0.f; }, [this, Free] { return Round->IsBuilding() && Free() == 0; } },
			{ TEXT("landed"), 4.f, [this] { ACrowd::FreeShare = 1.f; Then([this] { Round->SetBuilding(false); Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); Round->LandSurfers(100); }); }, [this] { return Round->Crowd()->Alive() >= 90; } },
			{ TEXT("on_the_way"), 22.f, [] {}, [this] { int32 N = 0; for (const FSurfer& S : Round->Crowd()->Surfers) N += !S.bDead && S.Mood == ESurferMood::Roam; UE_LOG(LogTemp, Display, TEXT("MENU: %d are off the road"), N); return N > 20; } },
			{ TEXT("counts"), 1.2f, [this] { Round->SetBuilding(true); }, [this] { return Round->IsBuilding(); } },
			{ TEXT("over"), .5f, [this] { ACrowd::FreeShare = -1.f; ACrowd::bCalmStart = true; ACrowd::Detour = 1.7f; Round->SetBuilding(false); }, nullptr, false } };
		return;
	}
	if (Name == TEXT("items"))
	{
		// Throwing: tap, hold, both buttons, on mouse, keys and gamepad, and everything that has to put the item back.
		const auto Send = [this](const FKey& K, bool bDown) { if (Player.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); };
		const auto Drive = [this](float Throttle) { ABuggyPawn* Car = Round->Car(); Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = Throttle; };
		const auto Far = [this] { return FVector::Dist2D(Round->Items()->Spot(), Round->Car()->GetActorLocation()) / 100.; };
		// The car on the first road, looking along it, and people some way ahead.
		const auto Place = [this](float Ahead, int32 People)
		{
			const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f;
			const FVector2f P = R.At(From), F = -R.Forward(From);
			Round->Crowd()->Clear();
			Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
			for (int32 i = 0; i < People; ++i) Round->Crowd()->Spawn("Surfer", 0, From - Ahead - i % 6 * .9f, (i / 6 - People / 12) * 110.f, 1.f, 0.f);
		};
		Stops = {
			{ TEXT("start"), 1.5f, [this] { AItemThrower::bReal = false; AItemThrower::bAgain = false; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Round->Items()->Left(0) == 1 && Round->Items()->Left(1) == 1; } },
			// A tap is shorter than ItemTapSeconds, and two stops are at least 0.27 s apart. So the finger lets go here, a few frames after it pressed.
			{ TEXT("tap"), .15f, [this, Send, Place, Drive] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); Place(14.f, 30); Send(EKeys::LeftMouseButton, true); Then([Send] { Send(EKeys::LeftMouseButton, false); }); }, [this] { return !Round->Items()->IsHeld() && Round->Items()->Thrown == 1; }, false },
			{ TEXT("dropped"), 1.f, [] {}, [this] { const auto& H = Round->Items()->Hits; const FVector To = H.Num() ? H[0].At - Round->Car()->GetActorLocation() : FVector::ZeroVector; return Round->Items()->Thrown == 1 && Round->Items()->Left(0) == 0 && H.Num() == 1 && (To | Round->Car()->GetActorForwardVector()) < 0. && To.Size2D() < 900.; } },
			{ TEXT("empty"), .2f, [this, Send] { KillsWas = Round->Items()->Refused; Send(EKeys::Q, true); Send(EKeys::Q, false); }, [this] { return Round->Items()->Refused == KillsWas + 1 && Round->Items()->Thrown == 1; } },
			{ TEXT("aim_wide"), .8f, [this, Send, Place] { Round->Items()->Fill(); Place(17.f, 40); Send(EKeys::LeftMouseButton, true); }, [this, Far] { UE_LOG(LogTemp, Display, TEXT("MENU: aiming %d, the ring is %.2f m away, the reach is %.2f"), Round->Items()->IsAiming(), Far(), AItemThrower::ReachOf(0)); return Round->Items()->IsAiming() && Far() <= AItemThrower::ReachOf(0) + .1 && Far() > 2.5; } },
			// The plan says: holding and letting go, without moving the ring, is already a good throw.
			{ TEXT("wide_lands"), 1.35f, [this, Send] { ChestTime = Round->Items()->Spot().X; Left2 = Round->Items()->Spot().Y; Send(EKeys::LeftMouseButton, false); }, [this] { const auto& H = Round->Items()->Hits; UE_LOG(LogTemp, Display, TEXT("MENU: Grandpa, %d people inside, %.2f m beside the ring"), H.Num() ? H[0].People : -1, H.Num() ? FVector2D::Distance(FVector2D(H[0].At), FVector2D(ChestTime, Left2)) / 100. : -1.); return H.Num() == 1 && H[0].People >= 25 && FVector2D::Distance(FVector2D(H[0].At), FVector2D(ChestTime, Left2)) < 1.; } },
			{ TEXT("aim_fast"), 1.5f, [this, Send, Place, Drive] { Place(42.f, 40); Drive(1.f); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [Send] { Send(EKeys::RightMouseButton, true); }, .8f, false); }, [this, Far] { UE_LOG(LogTemp, Display, TEXT("MENU: aiming at %.0f km/h, the ring is %.1f m away"), Round->Car()->GetVelocity().Size() * .036, Far()); return Round->Items()->IsAiming() && Round->Items()->HeldSlot() == 1 && Far() <= 30.1; } },
			{ TEXT("fast_lands"), 1.6f, [this, Send] { ChestTime = Round->Items()->Spot().X; Left2 = Round->Items()->Spot().Y; Send(EKeys::RightMouseButton, false); }, [this, Drive] { Drive(0.f); const auto& H = Round->Items()->Hits; UE_LOG(LogTemp, Display, TEXT("MENU: the goat, %d people inside, %.2f m beside the ring"), H.Num() ? H.Last().People : -1, H.Num() ? FVector2D::Distance(FVector2D(H.Last().At), FVector2D(ChestTime, Left2)) / 100. : -1.); int32 Close = 0; if (H.Num()) Round->Crowd()->Near(FVector2f(H.Last().At.X, H.Last().At.Y), AItemThrower::GoatStays * 100.f, [&Close](const FSurfer&) { ++Close; }); /* he runs after them, so nobody has to stand right where he lands */ return H.Num() && Close >= 10 && FVector2D::Distance(FVector2D(H.Last().At), FVector2D(ChestTime, Left2)) < 1.; } },
			{ TEXT("nobody_there"), .8f, [this, Send, Place] { Round->Items()->Fill(); Place(0.f, 0); Send(EKeys::E, true); }, [this, Far] { return Round->Items()->IsAiming() && FMath::Abs(Far() - 15.) < 1.5; } },
			{ TEXT("other_button"), .3f, [Send] { Send(EKeys::Q, true); Send(EKeys::Q, false); Send(EKeys::E, false); }, [this] { return !Round->Items()->IsHeld() && Round->Items()->Left(0) == 1 && Round->Items()->Left(1) == 1; }, false },
			{ TEXT("pad_lb"), .6f, [Send] { Send(EKeys::Gamepad_LeftShoulder, true); }, [this] { return Round->Items()->IsAiming() && Round->Items()->HeldSlot() == 0; } },
			{ TEXT("pause"), .8f, [this] { Press(EKeys::Gamepad_Special_Right); }, [this] { return Menu->Current() == EMenu::Pause && !Round->Items()->IsHeld(); }, false },
			{ TEXT("resume"), 2.6f, [this, Send] { Send(EKeys::Gamepad_LeftShoulder, false); Then([this] { Press(EKeys::Escape); }); }, [this] { return !Menu->IsOpen() && Round->Items()->Left(0) == 1; }, false },
			{ TEXT("pad_rb"), .6f, [this, Send] { Round->Car()->bAutoDrive = false; Send(EKeys::Gamepad_RightShoulder, true); }, [this] { return Round->Items()->IsAiming() && Round->Items()->HeldSlot() == 1 && !Round->Car()->IsTouched(); } },
			{ TEXT("build"), .6f, [this] { Round->SetBuilding(true); }, [this] { return !Round->Items()->IsHeld() && Round->Items()->Left(1) == 1; }, false },
			// The F1 line gives RB back to the drift, and the D-pad throws.
			{ TEXT("rb_drifts"), 1.5f, [this, Send] { Send(EKeys::Gamepad_RightShoulder, false); Round->SetBuilding(false); FGameSettings::Get().Bind(EAct::Item2, true, EKeys::Gamepad_DPad_Right); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [Send] { Send(EKeys::Gamepad_RightShoulder, true); }, .9f, false); }, [this] { return Round->Car()->IsTouched() && !Round->Items()->IsHeld(); }, false },
			{ TEXT("dpad_throws"), .6f, [Send] { Send(EKeys::Gamepad_RightShoulder, false); Send(EKeys::Gamepad_DPad_Right, true); }, [this] { return Round->Items()->IsAiming() && Round->Items()->HeldSlot() == 1; }, false },
			{ TEXT("rb_again"), .5f, [Send] { Send(EKeys::Gamepad_DPad_Right, false); FGameSettings::Get().Bind(EAct::Item2, true, EKeys::Gamepad_RightShoulder); }, [] { return FGameSettings::Get().KeyOf(EAct::Item2, true) == EKeys::Gamepad_RightShoulder; }, false },
			// At the landing place, looking out to the sea: the ring turns red and stays where something can stand.
			{ TEXT("sea"), 1.f, [this, Send] { Round->Items()->Fill(); const FRoad& R = Round->Map().Roads[0]; const FVector2f P = R.At(12.f), F = -R.Forward(12.f); Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0)); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [Send] { Send(EKeys::RightMouseButton, true); }, .3f, false); }, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: at the sea, blocked %d, height %.0f"), Round->Items()->IsBlocked(), Round->Items()->Spot().Z); return Round->Items()->IsAiming(); } },
			// Grandpa in the middle of forty: they fly back and sit there, and nobody blames the car.
			{ TEXT("grandpa"), 4.4f, [this, Send, Place, Drive] { Send(EKeys::RightMouseButton, false); Drive(0.f); AItemThrower::bReal = true; if (Round->GetPhase() == ERoundPhase::Ready) { Round->StartWave(); Round->SkipQueue(); } Round->Items()->Reset(); Place(15.f, 40); Send(EKeys::LeftMouseButton, true); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [Send] { Send(EKeys::LeftMouseButton, false); }, .5f, false); }, [this]
			{
				int32 Angry = 0; float Back = 0.f; const double Now = Round->Crowd()->Clock();
				for (const FSurfer& S : Round->Crowd()->Surfers) { Angry += S.AngryUntil > Now; Back += FVector2f::Distance(S.Flat(), Round->Items()->LastAt(0)) / 100.f; }
				UE_LOG(LogTemp, Display, TEXT("MENU: Grandpa hit %d, they are %.1f m away on average, %d are angry at the car"), Round->Items()->Beaten[0], Back / FMath::Max(Round->Crowd()->Surfers.Num(), 1), Angry);
				return Round->Items()->Beaten[0] >= 25 && Angry == 0;
			} },
			// Two people aren't worth waking up for.
			{ TEXT("sleeps_on"), 3.4f, [this, Send, Place] { if (Round->GetPhase() == ERoundPhase::Ready) { Round->StartWave(); Round->SkipQueue(); } Round->Items()->Reset(); Place(12.f, 2); Send(EKeys::LeftMouseButton, true); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [Send] { Send(EKeys::LeftMouseButton, false); }, .5f, false); }, [this] { return Round->Items()->Beaten[0] == 0; } },
			{ TEXT("goat"), 9.f, [this, Send, Place] { if (Round->GetPhase() == ERoundPhase::Ready) { Round->StartWave(); Round->SkipQueue(); } Round->Items()->Reset(); Place(22.f, 30); Send(EKeys::RightMouseButton, true); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [Send] { Send(EKeys::RightMouseButton, false); }, .5f, false); }, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: the goat butted %d in about 7 seconds"), Round->Items()->Beaten[1]); return Round->Items()->Beaten[1] >= 4; } },
			{ TEXT("new_wave"), .8f, [this, Send] { Send(EKeys::RightMouseButton, false); KillsWas = Round->Wave(); Round->Crowd()->Clear(); FTimerHandle T; GetWorld()->GetTimerManager().SetTimer(T, [this] { Round->StartWave(); }, .4f, false); }, [this] { return Round->Wave() == KillsWas + 1 && Round->Items()->Left(1) == 1; }, false },
			{ TEXT("over"), .5f, [this] { Round->Restart(); }, [this] { return Round->Items()->Thrown == 0 && Round->Items()->Left(0) == 1; }, false } };
		return;
	}
	if (Name == TEXT("cameras")) { FillCameras(); return; }
	if (Name == TEXT("calm"))
	{
		// What the owner asked for, as pictures: few signs, all of them with Tab, and six weapons from level 1 to mini evolutions, first at the start of a round and then late in one with a boss in front.
		const auto Send = [this](const FKey& K, bool bDown) { if (Player.IsValid()) Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, bDown ? IE_Pressed : IE_Released, bDown ? 1.f : 0.f)); };
		const auto Place = [this](FName Boss)
		{
			const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .45f;
			const FVector2f P = R.At(From), F = R.Forward(From);
			Round->Crowd()->Clear();
			Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(-F.X, -F.Y, 0));
			for (int32 i = 0; i < 90; ++i) Round->Crowd()->Spawn("Surfer", 0, From - 14.f - i / 6 * 2.f, (i % 6 - 2.5f) * 130.f, 30.f, 0.f);
			if (!Boss.IsNone()) Round->Crowd()->Spawn(Boss, 0, From - 26.f, 0.f, 30.f, 0.f);
			Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput(); Round->Car()->AutoInput.Throttle = .35f;
		};
		const auto Arm = [this](int32 Level)
		{
			for (const FName W : { FName("SharkPack"), FName("BeachBall"), FName("RubberDuckArmy"), FName("LightningLink"), FName("CoconutMortar"), FName("BubbleBlower") }) Round->Arms()->Load.Give(W, Level);
			Round->Arms()->Refresh();
		};
		const auto Fights = [this] { return !Menu->IsOpen() && Round->GetPhase() == ERoundPhase::Fighting; };
		const auto Bosses = [this, Fights] { return Fights() && Round->Crowd()->Boss(); };
		Stops = {
			{ TEXT("start"), 1.5f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen(); } },
			{ TEXT("wave_starts"), 1.5f, [this, Place] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); Place(NAME_None); }, Fights },
			{ TEXT("few_signs"), 7.f, [Place] { Place(NAME_None); }, Fights },
			{ TEXT("tab"), 1.f, [Place, Send] { Place(NAME_None); Send(EKeys::Tab, true); }, [this] { return Player->IsInputKeyDown(EKeys::Tab); } },
			{ TEXT("tab_let_go"), 1.5f, [Send] { Send(EKeys::Tab, false); }, [this] { return !Player->IsInputKeyDown(EKeys::Tab); } },
			{ TEXT("early_level_1"), 3.f, [Place, Arm] { Arm(1); Place(NAME_None); }, Fights },
			{ TEXT("late_level_5"), 3.f, [this, Place, Arm] { Round->SkipTo(Round->WaveCount() - 1); Round->StartWave(); Round->SkipQueue(); Arm(5); Place(NAME_None); }, Fights } };
		for (const int32 Level : { 5, 6 }) for (int32 i = 0; i < 3; ++i)
			Stops.Add({ FString::Printf(TEXT("boss_level_%d_%d"), Level, i + 1), 1.5f, [Place, Arm, Level, i] { if (!i) { Arm(Level); Place("BoardGiant"); } }, Bosses });
		return;
	}
	if (Name == TEXT("newcars"))
	{
		// Every car from the table: its garage as its owner sees it, and the page that picks it as somebody sees it who hasn't bought it yet.
		for (const FDataRow& R : FGameData::Get().Table("cars").Rows)
		{
			const FName Car(*R.Cells[0]);
			// A secret car (the shopping cart) that isn't ready has no model and no tile on the page that picks a car. Asked for anyway, these two pages show the buggy without a name.
			// Once secret_cars.csv says Ready, it is back in this test by itself.
			if (const FDataRow* Extra = FGameData::Get().Table("car_extras").Find(Car); FGameData::Get().Table("secret_cars").Find(Car) && !(Extra && Extra->Flag("Ready"))) continue;
			Stops.Add({ Car.ToString() + TEXT("_garage"), 1.4f, [this, Car] { for (const FDataRow& C : FGameData::Get().Table("cars").Rows) UProfile::Pretend.Add(FName(*C.Cells[0])); Me().SetPoints(5000); Me().Unlock("Car", Car); Menu->Pick.Car = Car; Menu->Open(EMenu::Garage); }, [this, Car] { return Menu->Current() == EMenu::Garage && Menu->Pick.Car == Car; } });
			Stops.Add({ Car.ToString() + TEXT("_ride"), 1.4f, [this, Car, At = &R - FGameData::Get().Table("cars").Rows.GetData()] { Me().ReturnCars(); Menu->Pick.Car = Car; Menu->Open(EMenu::Ride); Then([this, At] { Point(*FString::Printf(TEXT("Car%d"), int32(At))); }); }, [this, Car] { return Menu->Current() == EMenu::Ride && (Car == "Buggy" || !Me().Owns("Car", Car)) && Menu->Pick.Car == "Buggy"; } });
		}
		// What the picking page says about a car in every other case, and the way through its tiles with a gamepad.
		Stops.Append(TArray<FStop>{
			// The first time anybody sees this page: no points, only the buggy.
			{ TEXT("state_new"), 1.2f, [this] { UProfile::Pretend.Reset(); Me().ReturnCars(); Me().SetPoints(0); Menu->Open(EMenu::Ride); }, [this] { return !Menu->bCarInfo && Menu->Pick.Car == "Buggy" && Me().Points() == 0; } },
			{ TEXT("state_new_car"), 1.f, [this] { Point("Car1"); }, [this] { return Menu->ShownCar == 1 && !Me().Owns("Car", "Motorcycle"); } },
			{ TEXT("state_new_enter"), .6f, Keys({ EKeys::Enter }), [this] { return !Menu->bAsking && Menu->Pick.Car == "Buggy"; }, false },
			{ TEXT("state_new_garage"), 1.4f, [this] { Menu->Open(EMenu::Garage); }, Is(EMenu::Garage) },
			{ TEXT("state_short"), 1.2f, [this] { Me().SetPoints(1250); Menu->Open(EMenu::Ride); Point("Car11"); }, [this] { return Menu->ShownCar == 11 && !Me().Owns("Car", "PopcornHarvester") && Me().Points() == 1250; } },
			{ TEXT("state_short_enter"), .6f, Keys({ EKeys::Enter }), [this] { return !Menu->bAsking && Me().Points() == 1250; }, false },
			{ TEXT("state_ask"), .8f, [this] { Me().SetPoints(5000); Press(EKeys::Enter); }, [this] { return Menu->bAsking; } },
			{ TEXT("state_no"), .4f, Keys({ EKeys::Escape }), [this] { return !Menu->bAsking && Me().Points() == 5000 && !Me().Owns("Car", "PopcornHarvester"); }, false },
			{ TEXT("state_yours"), 1.f, [this] { Me().Unlock("Car", "PopcornHarvester"); Me().Unlock("Car", "Motorcycle"); Point("Car11"); }, [this] { return Menu->Pick.Car == "Buggy" && Menu->ShownCar == 11; } },
			{ TEXT("state_taken"), .8f, Keys({ EKeys::Enter }), [this] { return Menu->Pick.Car == "PopcornHarvester" && Me().Points() == 5000; } },
			{ TEXT("state_driver"), 1.f, [this] { Point("Driver0"); }, [this] { return !Menu->bCarInfo && Menu->ShownDriver == 0; } },
			// The tow truck as the tables have it: for sale since 26 December. "Coming soon" is on the F1 page Car pages, for any car.
			{ TEXT("state_truck"), 1.f, [this] { UProfile::Pretend.Reset(); Point("Car3"); }, [this] { return Menu->ShownCar == 3 && UProfile::InGame("Car", "TowTruck") && !Me().Owns("Car", "TowTruck"); } },
			// From the first tile: right, down, down, left. The tiles stand by price, and the pad goes by where they stand.
			{ TEXT("state_pad"), 1.2f, [this] { Point("Car0"); for (const FKey& K : { EKeys::Gamepad_DPad_Right, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Left }) Press(K); }, [this] { return Menu->bCarInfo && Menu->ShownCar == 4; } },
			{ TEXT("state_pad_buy"), .8f, [this] { Point("Car9"); Press(EKeys::Gamepad_DPad_Up); Press(EKeys::Gamepad_DPad_Up); }, [this] { return Menu->Spots.Is("Car6"); } },
			{ TEXT("state_pad_garage"), 1.4f, Keys({ EKeys::Gamepad_RightShoulder }), [this] { return Menu->Current() == EMenu::Garage && Menu->Pick.Car == "PopcornHarvester"; } } });
		return;
	}
	if (Name == TEXT("homecars") || Name == TEXT("trucks"))
	{
		// The five cars that are at home somewhere and the shopping cart, or the two trucks: each with its driver and six weapons on it, and then its trick in the middle of a crowd.
		Stops = { { TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("crowd"), .5f, [this] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); }, nullptr, false } };
		const auto OnRoad = [this](float Ahead, bool bPlace = true)
		{
			const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f; const FVector2f P = R.At(From), F = -R.Forward(From);
			RoundClock::SendHome(*Round->Crowd()); FTrucks::Reset(); // not Clear() alone: the weapons would wait until the surfers' clock has caught up
			if (bPlace) Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
			for (int32 i = 0; i < 30; ++i) Round->Crowd()->Spawn("Surfer", 0, From - Ahead - i / 5 * 1.3f, (i % 5 - 2) * 95.f, 1.f, 0.f);
		};
		const TArray<TPair<FName, FName>> Pairs = Name == TEXT("trucks") ? TArray<TPair<FName, FName>>{ { "TowTruck", "TinaTorque" }, { "IceCreamTruck", "DJCoconut" } } : TArray<TPair<FName, FName>>{ { "SnowCat", "Brrnard" }, { "PopcornHarvester", "ScaredyCrow" }, { "RunawayPiano", "BellaForte" }, { "LostLuggage", "CaptainJetlag" }, { "FlyingSaucer", "AuntieGravity" }, { "ShoppingCart", "NanaNitro" } };
		const auto Weapons = [this](TArray<FName> All) { FLoadout& L = Round->Arms()->Load; L.Clear(); for (const FName W : All) L.Give(W, 5); Round->Arms()->Refresh(); };
		FString Only; FParse::Value(FCommandLine::Get(), TEXT("HomeCar="), Only);
		for (const auto& Pair : Pairs)
		{
			const FName Car = Pair.Key, Who = Pair.Value; const FString N = Car.ToString();
			if (!Only.IsEmpty() && N != Only) continue;
			Stops.Add({ N + TEXT("_seat"), 1.6f, [this, Car, Who, OnRoad, Weapons] { Round->Car()->DriveThis(Car); Round->SwapDriver(Who); Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput(); OnRoad(60.f); Weapons({ "SharkPack", "CoconutMortar", "GiantOctopus", "DiscoBall", "BeachBall", "LoudSpeakers" }); },
				[this, Car, Who] { return Round->Car()->Model().Name == Car && Round->DriverName() == Who && Round->Arms()->Load.Weapons.Num() == 6; } });
			// What the six weapons still had in the air comes down first, or it beats the crowd before the trick does.
			// The car gets to its place now, too: a hop that starts before it stands on its wheels lasts longer, the more so the faster the pictures come.
			Stops.Add({ N + TEXT("_calm"), 3.f, [Weapons, OnRoad] { Weapons({}); OnRoad(60.f); }, nullptr, false });
			Stops.Add({ N + TEXT("_trick"), 2.f, [this, Car, OnRoad] { Round->ResetTrick(); Round->Trick.MakeReady(); if (Car == "ShoppingCart") Round->Car()->AutoInput.Throttle = .6f; /* it surfs over them */ OnRoad(Car == "SnowCat" ? 9.f : 3.f, false); KillsWas = Round->News.Kills; Then([this] { Press(EKeys::F); }); }, [this] { return Round->Trick.IsOn(); }, true, true });
			Stops.Add({ N + TEXT("_trick_on"), .8f, [] {}, nullptr });
			// Until the trick is over, because the tea lies there for eight seconds. Hits are counted along the way: whoever is beaten is gone at the end.
			const TSharedRef<TSet<int32>> Hit = MakeShared<TSet<int32>>();
			Stops.Add({ N + TEXT("_done"), 15.f, [] {}, [this, N, Hit]
				{
					// The two older tricks don't mark whom they hit, but nobody else is there to hurt them.
					for (const FSurfer& S : Round->Crowd()->Surfers) if (S.TrickUse == Round->Trick.Used || (FTrucks::Is(Round->Car()->Model().Name) && (S.bDead || S.Health < S.MaxHealth))) Hit->Add(S.Id);
					if (Round->Trick.IsOn() || Hit->Num() < 8) return false;
					UE_LOG(LogTemp, Display, TEXT("MENU: %s's trick hit %d of 30, %d are beaten"), *N, Hit->Num(), Round->News.Kills - KillsWas);
					return true;
				}, true, true });
			// What only the trucks do all the time: a chain that picks up more on the way than the dogs can hook, and a queue for ice cream.
			// The last level ties its catch into a parcel, so both ways get their turn.
			for (int32 Level = 4; Level <= 5 && Car == FTrucks::Tow; ++Level)
				Stops.Add({ N + (Level == 4 ? TEXT("_chain") : TEXT("_parcel")), 14.f, [this, OnRoad, Level] { Round->Car()->AutoInput = FBuggyInput(); Round->Car()->AutoInput.Throttle = .35f; FTruckMoves::Get().Towed = 0; FTrucks::ChainMost = 3.f; FTrucks::ChainGrab = 1.5f; OnRoad(9.f);
						// Two long rows with a gap the truck fits through, or it runs all of them over before anybody can grab hold.
						RoundClock::SendHome(*Round->Crowd());
						const float From = Round->Map().Roads[0].Length() * .55f;
						for (int32 i = 0; i < 40; ++i) Round->Crowd()->Spawn("Surfer", 0, From - 4.f - i / 2 * 1.5f, i % 2 ? 230.f : -230.f, 1.f, 0.f);
						FLoadout& L = Round->Arms()->Load; L.Clear(); L.Give("HarpoonChain", Level); if (Level == 5) L.Give("Grudge", 1); /* without it the dog ties no parcels */ Round->Arms()->Refresh(); }, [this, Level]
					{
						// Everybody on the chain or in a parcel counts. Three times as many as without upgrades, and from as far as the best chain in the garage: about what a full one does. The four dogs alone never have more than four.
						if (FTruckMoves::Get().Towed < 8) return false;
						UE_LOG(LogTemp, Display, TEXT("MENU: on the chain: %s, %d so far"), *FTrucks::SayChain(Round), FTruckMoves::Get().Towed);
						return true;
					}, true, true });
			if (Car == FTrucks::IceCream)
				Stops.Add({ N + TEXT("_queue"), 12.f, [this, OnRoad, Weapons] { FTruckMoves::Get().Served = 0; OnRoad(12.f); Weapons({}); }, [this]
					{
						if (FTruckMoves::Get().Served < 8) return false;
						UE_LOG(LogTemp, Display, TEXT("MENU: at the truck: %s, %d served so far"), *FTrucks::Say(Round), FTruckMoves::Get().Served);
						return true;
					}, true, true });
		}
		return;
	}
	if (Name == TEXT("towing"))
	{
		// The tow truck takes a tower from square to square: with the button, over the end of a wave, through a saved round, and with everything that could get in its way.
		const auto Here = [this](int32 Site) { return Round->TowerAt(Site); };
		// Beside a square, with so many metres to its middle, and standing still.
		const auto Beside = [this](int32 Site, float Metres)
		{
			const FVector P = Round->Map().Sites[Site].Where; const FVector2f Way = (Round->Map().Tank - FVector2f(float(P.X), float(P.Y))).GetSafeNormal(), To = FVector2f(float(P.X), float(P.Y)) + Way * Metres * 100.f;
			Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
			Round->Car()->PlaceAt(FVector(To.X, To.Y, Round->Crowd()->Ground(To, float(P.Z)) + 90.f), FVector(-Way.Y, Way.X, 0)); // sideways, or signs and the tower itself stand in the picture
		};
		// Its first place, a special square with a road beside it, and two more for a second tower. The old squares are ordinary ground, so only a special one draws the tower to its middle.
		const TSharedRef<TArray<int32>> At = MakeShared<TArray<int32>>();
		const auto Same = [](const ATowerActor* T) { return T && T->Info->Name == "LightningTower" && T->Tier[0] == 4 && T->Tier[1] == 2 && FMath::IsNearlyEqual(T->Bar, 123.f, .5f) && FMath::IsNearlyEqual(T->Health, T->MaxHealth * .5f, 1.f); };
		const auto Sign = [this](const TCHAR* Says) { bool b; return FTow::Sign(*Round, b).StartsWith(Says); };
		const TSharedRef<FBuildSpot> Spot = MakeShared<FBuildSpot>();
		Stops = { { TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("build"), 1.5f, [this, At]
				{
					Round->bEndlessHealth = false; Round->Xp = 100000; Round->Car()->DriveThis("TowTruck"); Round->SwapDriver("TinaTorque");
					for (int32 i = 0; i < Round->Map().OwnSites && At->Num() < 4; ++i) if (Round->CanBuild(i, "LightningTower") && TowerSquares::IsQuiet(Round->Map().Sites[i])) At->Add(i);
					if (At->Num() == 4)
					{
						float Least = 1e9f;
						for (int32 i = 0; i < Round->Map().OwnSites; ++i)
						{
							const FVector P = Round->Map().Sites[i].Where; const FVector2f Flat{ float(P.X), float(P.Y) };
							if (TowerSquares::Of(Round->Map().Sites[i]) == TowerSquares::None || !Round->CanBuild(i, "LightningTower") || FVector::Dist2D(P, Round->Map().Sites[(*At)[0]].Where) < 3500. || FVector::Dist2D(P, Round->Map().Sites[(*At)[2]].Where) < 3500.) continue;
							for (const FRoad& Road : Round->Map().Roads) if (const float Far = FVector2f::Distance(Road.At(Road.Closest(Flat)), Flat); Far < Least) { Least = Far; (*At)[1] = i; }
						}
					}
					ATowerActor* T = Round->Build((*At)[0], "LightningTower");
					for (int32 i = 0; i < 4; ++i) { if (i < 2) T->Upgrade(1); T->Upgrade(0); }
					T->Bar = 123.f; T->Health = T->MaxHealth * .5f; T->Every("towed", 1000.f);
					Round->Build((*At)[2], "Freezer");
				}, [this, Same, Here, At] { return At->Num() == 4 && Same(Here((*At)[0])) && Here((*At)[2]); }, false },
			{ TEXT("sign"), 1.f, [Beside, At] { Beside((*At)[0], 9.f); }, [Sign] { return Sign(TEXT("Hook up")); } },
			{ TEXT("hooked"), 1.5f, [this] { Press(EKeys::F); }, [this, Here, At, Sign]
				{
					const ATowerActor* T = Here((*At)[0]);
					return T && FTow::Load() == T && T->IsKnockedOut() && !T->IsBroken() && T->IsHidden() && !T->GetActorEnableCollision() && Round->Trick.Used == 0;
				} },
			// Nobody hurts it, nobody fixes or upgrades it, and its square isn't free for another one.
			{ TEXT("off"), .3f, [this] { ATowerActor* T = FTow::Load(); T->HurtTower(1000.f); }, [this, Same, At]
				{
					ATowerActor* T = FTow::Load();
					return Same(T) && !Round->PayUpgrade(*T, 0) && !Round->PayRepair(*T) && !Round->CanBuild((*At)[0], "Freezer") && !FTow::CanHook(*Round, *T);
				}, false },
			{ TEXT("map"), 1.2f, [this] { Press(EKeys::B); }, [this] { return Round->IsBuilding(); } },
			{ TEXT("map_shut"), .5f, [this] { Round->SetBuilding(false); }, [this] { return !Round->IsBuilding() && FTow::Load(); }, false },
			// The end of a wave changes nothing.
			{ TEXT("wave"), 1.f, [this] { Round->StartWave(); Round->SkipQueue(); Round->DropSurfers(5); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting && FTow::Load(); }, false },
			{ TEXT("wave_over"), 6.f, [this] { Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return Round->GetPhase() == ERoundPhase::Ready && FTow::Load(); }, true, true },
			{ TEXT("taken"), 1.f, [this, Beside, At] { Beside((*At)[2], 12.f); }, [this, At] { return !FTow::SetDown(*Round, (*At)[2]) && FTow::Load(); }, false },
			// Right on the special square first: it waits until the truck has left it.
			{ TEXT("waits"), 1.f, [this, Beside, At] { Beside((*At)[1], 3.f); Press(EKeys::F); }, [this, Here, At, Sign] { return FTow::Load() && Sign(TEXT("Drive on")) && !Here((*At)[1]); } },
			{ TEXT("down"), 1.5f, [Beside, At] { Beside((*At)[1], 12.f); }, [this, Here, Same, At]
				{
					ATowerActor* T = Here((*At)[1]);
					return !FTow::Load() && !Here((*At)[0]) && Same(T) && T->Squares != 0 && !T->Every("towed", 1000.f) && !T->IsKnockedOut() && !T->IsHidden() && T->GetActorEnableCollision() && Round->AllTowers().Num() == 2 && Round->Tower(T->Index) == T;
				} },
			{ TEXT("shoots"), 8.f, [this, At]
				{
					Round->Tower(0)->Earned = 0.f; Round->StartWave(); Round->SkipQueue();
					// A surfer's place always follows from the road, so they start where a road comes closest to the tower.
					const FVector P = Round->Map().Sites[(*At)[1]].Where;
					int32 Road = 0; float Along = 0.f, Least = 1e9f;
					for (int32 r = 0; r < Round->Map().Roads.Num(); ++r) for (int32 a = 0; a < Round->Map().Roads[r].Points.Num(); ++a)
						if (const float Far = FVector2f::Distance(Round->Map().Roads[r].At(a, 0.f), FVector2f(P.X, P.Y)); Far < Least) { Least = Far; Road = r; Along = a; }
					for (int32 i = 0; i < 12; ++i) Round->Crowd()->Spawn("Surfer", Road, FMath::Max(Along - i, 0.f), 0.f, 1.f, 0.f);
				}, [this] { return Round->Tower(0)->Earned > 0.f; }, false, true },
			// Another car can't tow, so the tower goes home.
			{ TEXT("again"), 1.f, [this, Beside, At] { Round->Crowd()->Clear(); Round->SkipQueue(); Beside((*At)[1], 9.f); Press(EKeys::F); }, [this] { return FTow::Load() != nullptr; }, false },
			{ TEXT("other_car"), 1.f, [this] { Round->Car()->DriveThis("Buggy"); Round->TakeCar(); }, [this, Here, At] { const ATowerActor* T = Here((*At)[1]); return !FTow::Load() && T && !T->IsKnockedOut() && !T->IsHidden(); }, false },
			// A round that is saved with one on the hook has it at home, and is the same when it comes back.
			{ TEXT("back_in"), 1.f, [this, Beside, At] { Round->Car()->DriveThis("TowTruck"); Round->TakeCar(); Beside((*At)[1], 9.f); }, [Sign] { return Sign(TEXT("Hook up")); }, false },
			{ TEXT("saved"), 2.f, [this] { FTow::Hook(*Round, *Round->Tower(0)); Differs = FTow::Load() ? FRoundSave::Get().Compare(*Round, Me()) : TEXT("not on the hook"); }, [this, Here, At]
				{
					const ATowerActor* T = Here((*At)[1]);
					if (!Differs.IsEmpty()) UE_LOG(LogTemp, Display, TEXT("MENU: saved: %s"), *Differs);
					return Differs.IsEmpty() && !FTow::Load() && T && !T->IsKnockedOut() && T->Tier[0] == 4;
				}, false },
			// Any other ground: the button, and simply driving on. It comes down where the light stood, not at the next square.
			{ TEXT("ground"), .5f, [this, Spot]
				{
					*Spot = FBuildSpot();
					Round->Car()->DriveThis("TowTruck"); Round->TakeCar();
					for (int32 x = -90; x <= 90 && !Spot->bOk; x += 6) for (int32 y = -90; y <= 90 && !Spot->bOk; y += 6)
					{
						const FBuildSpot Try = FBuildRules::Check(*Round, Round->Map().Tank + FVector2f(x, y) * 100.f, "LightningTower");
						bool bAlone = Try.bOk && Try.Square == INDEX_NONE;
						for (int32 i = 0; bAlone && i < Round->Map().OwnSites; ++i) bAlone = FVector::Dist2D(Round->Map().Sites[i].Where, Try.Where) > 2500.;
						if (bAlone) *Spot = Try;
					}
					if (!Spot->bOk || !FTow::Hook(*Round, *Round->Tower(0))) return;
					// Away from the tank, so nothing stands in its way.
					const FVector2f Way = (FVector2f(float(Spot->Where.X), float(Spot->Where.Y)) - Round->Map().Tank).GetSafeNormal();
					Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
					Round->Car()->PlaceAt(Spot->Where + FVector(0, 0, 90), FVector(Way.X, Way.Y, 0));
					Press(EKeys::F);
				}, [Spot, Sign] { return Spot->bOk && FTow::Load() && Sign(TEXT("Drive on")); } },
			{ TEXT("drives_on"), 3.f, [this] { Round->Car()->AutoInput.Throttle = 1.f; }, [this, Spot]
				{
					const ATowerActor* T = Round->Tower(0);
					return !FTow::Load() && T && T->Site->bAdded && FVector::Dist2D(T->GetActorLocation(), Spot->Where) < 150. && T->Tier[0] == 4 && !T->IsKnockedOut() && !T->IsHidden();
				}, true, true },
			// Every kind there is, one after the other: up on the hook, a few pictures there, and down on another square.
			{ TEXT("kinds"), 60.f, [this, Beside, At] { Round->Car()->DriveThis("TowTruck"); Round->TakeCar(); Beside((*At)[1], 9.f); KillsWas = 0; ChestTime = 0.f; Differs.Reset(); }, [this]
				{
					const TArray<FName>& All = FGameData::Get().TowerOrder;
					if (KillsWas >= All.Num()) { if (!Differs.IsEmpty()) UE_LOG(LogTemp, Display, TEXT("MENU: not towed: %s"), *Differs); return Differs.IsEmpty() && KillsWas > 10; }
					if (++ChestTime == 1.f)
					{
						ATowerActor* T = Round->FreeTower(All[KillsWas], 4, 2);
						if (!T || !FTow::Hook(*Round, *T)) { Differs += All[KillsWas].ToString() + TEXT(" "); ++KillsWas; ChestTime = 0.f; }
					}
					else if (ChestTime > 8.f)
					{
						const ATowerActor* T = FTow::Load(); const int32 Index = T ? T->Index : INDEX_NONE; const FTowerSite* Home = T ? T->Site : nullptr;
						int32 To = INDEX_NONE;
						for (int32 i = 0; T && i < Round->Map().OwnSites && To == INDEX_NONE; ++i) if (T->Site != &Round->Map().Sites[i] && FTow::SetDown(*Round, i)) To = i;
						const ATowerActor* Now = Round->Tower(Index);
						if (To == INDEX_NONE || !Now || Now->Site == Home || Now->Tier[0] != 4 || Now->Tier[1] != 2 || Now->IsKnockedOut() || FTow::Load()) { Differs += All[KillsWas].ToString() + TEXT(" "); FTow::PutBack(*Round); }
						++KillsWas; ChestTime = 0.f;
					}
					return false;
				}, false, true },
			// Merged towers stay where they are, and one that is on the hook isn't offered for a merge.
			{ TEXT("merged"), 1.5f, [this] { FRoundSave::Tricky(*Round); }, [this]
				{
					int32 Whole = 0, Halves = 0;
					for (ATowerActor* T : Round->AllTowers()) { if (MergedTowers::IsMerged(*T)) ++Whole; else if (MergedTowers::Whole(*Round, *T)) ++Halves; else continue; if (FTow::CanHook(*Round, *T) || FTow::Hook(*Round, *T)) return false; }
					return Whole > 0 && Halves == Whole * 2;
				}, false },
			// The round is lost with one on the hook.
			{ TEXT("lost"), 1.5f, [this] { Round->Car()->DriveThis("TowTruck"); Round->TakeCar(); for (ATowerActor* T : Round->AllTowers()) if (FTow::Hook(*Round, *T)) break; Differs = FTow::Load() ? TEXT("") : TEXT("no"); if (Round->CanStartWave()) Round->StartWave(); Round->HurtTank(1e9f, FVector::ZeroVector); },
				[this] { return Differs.IsEmpty() && Round->IsOver() && !FTow::Load() && !Round->AllTowers().ContainsByPredicate([](const ATowerActor* T) { return T->bTowed; }); }, false } };
		return;
	}
	if (Name == TEXT("smallnew"))
	{
		// The two small surprises of this new map, each started the way the F1 menu starts it: seen from where the car was, from close by, and with the car driving to where the arrow points.
		// -Small=Mice+Cow picks them, also on a map that isn't their own. -SmallBoth shows each with its models and then as plain shapes, -SmallPlain only as shapes.
		struct FShown { const TCHAR* Key; ESmall Which; const TCHAR* Map; };
		static const FShown Ten[] = { { TEXT("Mice"), ESmall::Mice, TEXT("Moon") }, { TEXT("Floss"), ESmall::Floss, TEXT("Moon") }, { TEXT("Cow"), ESmall::Cow, TEXT("Corn") }, { TEXT("Butter"), ESmall::Butter, TEXT("Corn") },
			{ TEXT("Soup"), ESmall::Soup, TEXT("Ski") }, { TEXT("Lift"), ESmall::Lift, TEXT("Ski") }, { TEXT("Goose"), ESmall::Goose, TEXT("Airport") }, { TEXT("Boards"), ESmall::Boards, TEXT("Airport") },
			{ TEXT("Towels"), ESmall::Towels, TEXT("Ship") }, { TEXT("Ducks"), ESmall::Ducks, TEXT("Ship") } };
		FString Asked; FParse::Value(FCommandLine::Get(), TEXT("Small="), Asked);
		// The level's name with its folders, like /Game/Maps/Moon.
		const FString Level = GetWorld()->GetMapName();
		// The one whose turn it is.
		const TSharedRef<ESmall> Turn = MakeShared<ESmall>(ESmall::Mice);
		const auto Small = [this]() -> FSmallSurprises* { ASurprises* S = ASurprises::Of(Round); return S ? &S->Small : nullptr; };
		const auto Runs = [this, Small] { const FSmallSurprises* S = Small(); return S && S->Told(*Round).EndsWith(TEXT(" runs")); };
		// A wave that nobody wins while the pictures are taken: a car without weapons on the first road, and thirty surfers who come towards it.
		const auto Crowded = [this](bool bCarToo)
		{
			const FRoad& R = Round->Map().Roads[0]; const float From = R.Length() * .55f; const FVector2f P = R.At(From), F = -R.Forward(From);
			if (bCarToo) Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
			// With the car, the crowd is new as well: whoever was beaten or went on to the tank in the one before is missing in this one.
			if (bCarToo) Round->Crowd()->Clear();
			if (Round->SurfersLeft() >= 15) return;
			for (int32 i = 0; i < 30; ++i) Round->Crowd()->Spawn("Surfer", 0, FMath::Max(From - 34.f - i / 5 * 1.6f, 4.f), (i % 5 - 2) * 95.f, 1.f, 0.f);
		};
		const auto Near = [this, Small, Crowded] { Crowded(false); if (FSmallSurprises* S = Small()) S->GoToRunning(*Round); };
		// The corn map's own saucer with its light and its cow: how many of those pieces show, and where it hangs.
		const auto MapSaucer = [this](FVector& At)
		{
			int32 Shown = 0;
			for (TActorIterator<AArtInstances> It(GetWorld()); It; ++It)
			{
				TInlineComponentArray<UStaticMeshComponent*> Pieces(*It);
				for (const UStaticMeshComponent* C : Pieces)
				{
					const FString Mesh = C->GetStaticMesh() ? C->GetStaticMesh()->GetName() : FString();
					if (Mesh != TEXT("UFO") && Mesh != TEXT("UFO_light") && Mesh != TEXT("Cow")) continue;
					if (Mesh == TEXT("UFO")) At = C->Bounds.Origin;
					Shown += C->IsVisible() ? 1 : 0;
				}
			}
			return Shown;
		};
		// Puts the car where it sees that saucer, 55 m from it on the tank's side.
		const auto SeeSaucer = [this, MapSaucer]
		{
			FVector At = FVector::ZeroVector;
			MapSaucer(At);
			const FVector2f Tank((float)Round->Map().Tank.X, (float)Round->Map().Tank.Y), Ufo((float)At.X, (float)At.Y), Off = (Tank - Ufo).GetSafeNormal(), From = Ufo + Off * 5500.f;
			Round->Car()->PlaceAt(FVector(From.X, From.Y, Round->Arms()->Floor(From, 5000.f) + 20.f), FVector(-Off.X, -Off.Y, 0.));
		};
		// Drives to where the arrow points. Stops there for the cow, and passes the goose on his side, under a wand.
		const auto Chase = [this, Small, Turn]
		{
			ABuggyPawn* Car = Round->Car(); const FSmallSurprises* S = Small(); FVector To = FVector::ZeroVector;
			if (!Car) return;
			Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
			if (!S || !S->Points(To)) return;
			const FVector Here = Car->GetActorLocation();
			if (*Turn == ESmall::Goose) { const FVector Dir = (To - Here).GetSafeNormal2D(); To += FVector(-Dir.Y, Dir.X, 0.) * 220.; }
			const float Off = FMath::FindDeltaAngleDegrees((float)Car->GetActorRotation().Yaw, (float)(To - Here).Rotation().Yaw);
			const bool bThere = *Turn == ESmall::Cow && FVector::Dist2D(To, Here) < 350.;
			Car->AutoInput.Steer = FMath::Clamp(Off / 25.f, -1.f, 1.f);
			Car->AutoInput.Throttle = bThere ? (Car->GetState().Velocity.Size2D() > 300. ? -1.f : 0.f) : FMath::Abs(Off) > 70.f ? .5f : 1.f;
		};
		// The car has got to where the arrow points, or the arrow is gone because the surprise is won.
		const auto There = [this, Small]
		{
			const ABuggyPawn* Car = Round->Car(); const FSmallSurprises* S = Small(); FVector To = FVector::ZeroVector;
			return !Car || !S || !S->Points(To) || FVector::Dist2D(To, Car->GetActorLocation()) < 800.;
		};
		const auto Launch = [this, Small, Turn] { if (FSmallSurprises* S = Small()) { const FString Said = S->StartNow(*Round, *Turn); UE_LOG(LogTemp, Display, TEXT("MENU: %s (%s)"), *Said, S->IsStandIn(*Turn) ? TEXT("plain shapes") : TEXT("models")); } };
		// What it did, for the log: XP and health it paid, and how many surfers were off their feet at once, were hurt or beaten.
		struct FTally { float Xp = 0.f, Health = 0.f; int32 Kills = 0, Down = 0, Held = 0; };
		const TSharedRef<FTally> Tally = MakeShared<FTally>();
		const auto Count = [this, Tally]
		{
			int32 Down = 0, Held = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers)
			{
				if (S.bDead) continue;
				Down += S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::GetUp || S.Mood == ESurferMood::Slide ? 1 : 0;
				Held += S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Gather ? 1 : 0;
			}
			Tally->Down = FMath::Max(Tally->Down, Down); Tally->Held = FMath::Max(Tally->Held, Held);
		};
		const auto Say = [this, Tally](const FString& Who)
		{
			int32 Hurt = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers) Hurt += !S.bDead && S.Health < S.MaxHealth ? 1 : 0;
			UE_LOG(LogTemp, Display, TEXT("MENU: %s: XP %+.0f, car health %+.0f, at most %d surfers off their feet at once and %d held or called, %d hurt now, %d beaten"), *Who, Round->News.XpEarned - Tally->Xp, Round->CarHealth() - Tally->Health, Tally->Down, Tally->Held, Hurt, Round->News.Kills - Tally->Kills);
		};
		Stops = { { TEXT("start"), 1.5f, [this] { const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false } }; // on the map it was started on, not on the one a new player begins with
		const bool bBoth = FParse::Param(FCommandLine::Get(), TEXT("SmallBoth")), bPlainOnly = FParse::Param(FCommandLine::Get(), TEXT("SmallPlain"));
		for (const FShown& One : Ten)
		{
			if (Asked.IsEmpty() ? !Level.EndsWith(FString(TEXT("/")) + One.Map) : !(TEXT("+") + Asked + TEXT("+")).Contains(FString::Printf(TEXT("+%s+"), One.Key))) continue;
			for (int32 Pass = 0; Pass < (bBoth ? 2 : 1); ++Pass)
			{
				const bool bShapes = Pass == 1 || bPlainOnly;
				const FString Pre = FString(One.Key) + (bShapes ? TEXT("_plain_") : TEXT("_"));
				const auto Ready = [this, Crowded, Count, Tally, bShapes, Turn, Which = One.Which]
				{
					*Turn = Which;
					FSmallShapes::bAlways = bShapes;
					if (Round->GetPhase() != ERoundPhase::Fighting) { Round->StartWave(); Round->SkipQueue(); }
					Round->Arms()->Load.Clear(); Round->Arms()->Refresh();
					if (FSmallSurprises* S = ASurprises::Of(Round) ? &ASurprises::Of(Round)->Small : nullptr) S->StopNow(*Round);
					Always = Count;
					Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
					// Half its health is gone, so the soup has something to bring back.
					Round->bEndlessHealth = false; if (Round->CarHealth() > Round->CarMax() * .6f) Round->HurtCar(Round->CarMax() * .5f); Round->bEndlessHealth = true;
					Crowded(true);
					*Tally = FTally(); Tally->Xp = Round->News.XpEarned; Tally->Health = Round->CarHealth(); Tally->Kills = Round->News.Kills;
				};
				const auto Fights = [this] { return Round->GetPhase() == ERoundPhase::Fighting; };
				// First played: the car sets out for the arrow a second after it starts, with a picture every 0.7 seconds and three more once it is there. That is where a tap, a catch or a mug shows.
				Stops.Add({ Pre + TEXT("wave"), 2.5f, Ready, Fights, false });
				Stops.Add({ Pre + TEXT("comes"), 1.f, Launch, Runs });
				for (int32 i = 1; i <= 8; ++i) Stops.Add({ Pre + FString::Printf(TEXT("drive_%d"), i), .7f, [this, Chase, Count, Crowded] { Crowded(false); Always = [Chase, Count] { Count(); Chase(); }; }, nullptr });
				Stops.Add({ Pre + TEXT("there"), 14.f, nullptr, There, true, true });
				for (int32 i = 1; i <= 3; ++i) Stops.Add({ Pre + FString::Printf(TEXT("there_%d"), i), .6f, nullptr, nullptr });
				Stops.Add({ Pre + TEXT("end"), 25.f, nullptr, [Runs] { return !Runs(); }, true, true });
				Stops.Add({ Pre + TEXT("gone"), 1.f, [this, Say, Key = FString(One.Key) + (bShapes ? TEXT(" as shapes") : TEXT(""))] { Say(Key); Always = nullptr; Round->Car()->AutoInput = FBuggyInput(); }, [Runs] { return !Runs(); } });
				// Then looked at: started once more, and the car stands close by and watches.
				Stops.Add({ Pre + TEXT("again"), 2.5f, Ready, Fights, false });
				Stops.Add({ Pre + TEXT("look_from_the_car"), 1.6f, Launch, Runs });
				Stops.Add({ Pre + TEXT("look_near"), .9f, Near, Runs });
				Stops.Add({ Pre + TEXT("look_near_2"), 1.2f, Near, Runs });
				Stops.Add({ Pre + TEXT("look_near_3"), 1.5f, Near, Runs });
				Stops.Add({ Pre + TEXT("look_over"), .5f, [this, Small] { if (FSmallSurprises* S = Small()) S->StopNow(*Round); }, nullptr, false });
			}
		}
		// Return to Sender hides the map's own saucer while it runs, and shows it again afterwards, also when the wave ends under it.
		if (FParse::Param(FCommandLine::Get(), TEXT("SmallSaucer")))
		{
			const auto Shows = [MapSaucer](bool bWanted) { return TFunction<bool()>([MapSaucer, bWanted] { FVector At = FVector::ZeroVector; const int32 N = MapSaucer(At); UE_LOG(LogTemp, Display, TEXT("MENU: %d pieces of the map's saucer show"), N); return (N > 0) == bWanted; }); };
			Stops.Append({
				{ TEXT("saucer_before"), 1.5f, SeeSaucer, Shows(true) },
				{ TEXT("saucer_while_it_runs"), 2.5f, [Launch, SeeSaucer, Crowded, Turn] { *Turn = ESmall::Cow; FSmallShapes::bAlways = false; Crowded(false); Launch(); SeeSaucer(); }, Shows(false) },
				{ TEXT("saucer_wave_over"), 2.f, [this] { Round->SkipQueue(); Round->Crowd()->Clear(); }, Shows(true) } });
		}
		return;
	}
	if (Name == TEXT("riders"))
	{
		// A film of the surfers who ride to the car late in a round: the car drives a path with a normal set of weapons, and the player's own camera films it.
		// -RidePath=-150:120/-100:120/-100:60 in metres, driven round and round. -RideWave=20, -RideSeconds=30, -RideThrottle=0.7. -MenuVideo= and -FFmpeg= with -benchmark -UseFixedTimeStep -FPS=60.
		const TSharedRef<TArray<FVector2D>> Path = MakeShared<TArray<FVector2D>>();
		FString Asked; FParse::Value(FCommandLine::Get(), TEXT("RidePath="), Asked, false);
		TArray<FString> Points; Asked.ParseIntoArray(Points, TEXT("/"));
		for (const FString& One : Points) { FString X, Y; if (One.Split(TEXT(":"), &X, &Y)) Path->Add(FVector2D(FCString::Atod(*X), FCString::Atod(*Y)) * 100.); }
		const bool bRideBuild = FParse::Param(FCommandLine::Get(), TEXT("RideBuild"));
		int32 Wave = 20; float Seconds = 30.f, Throttle = .7f;
		FParse::Value(FCommandLine::Get(), TEXT("RideWave="), Wave); FParse::Value(FCommandLine::Get(), TEXT("RideSeconds="), Seconds); FParse::Value(FCommandLine::Get(), TEXT("RideThrottle="), Throttle);
		const TSharedRef<int32> Next = MakeShared<int32>(1);
		const TSharedRef<double> Told = MakeShared<double>(-1.);
		// -RideWaterUp=5 lets the map's water come that many seconds into the ride and -RideWaterDown=60 lets it go, like "Storm tide now" and "It's over" on the F1 pages of the water shows.
		// A ride never beats its wave, so without this the end of a show (the moon's card, the slurp) never comes.
		float WaterUp = -1.f, WaterDown = -1.f;
		FParse::Value(FCommandLine::Get(), TEXT("RideWaterUp="), WaterUp); FParse::Value(FCommandLine::Get(), TEXT("RideWaterDown="), WaterDown);
		const TSharedRef<double> RideBegan = MakeShared<double>(-1.);
		const TSharedRef<int32> WaterSteps = MakeShared<int32>(0);
		// Follow exactly the announced IDs. Passing unrelated walkers never counts as an interception.
		struct FPasses
		{
			TArray<int32> Ids;
			double Sent = -100.;
			int32 Calls = 0, Met = 0;
			bool bInCall = false, bMet = false;
		};
		const TSharedRef<FPasses> Passes = MakeShared<FPasses>();
		const bool bRideCheck = FParse::Param(FCommandLine::Get(), TEXT("RideCheck"));
		const auto Follow = [this, Path, Next, Told, Throttle, WaterUp, WaterDown, RideBegan, WaterSteps, Passes, bRideCheck]
		{
			if (WaterUp >= 0.f || WaterDown >= 0.f)
			{
				const double RideNow = GetWorld()->GetTimeSeconds();
				if (*RideBegan < 0.) *RideBegan = RideNow;
				AMovingWater* Water = AMovingWater::Get(GetWorld());
				if (Water && WaterUp >= 0.f && !(*WaterSteps & 1) && RideNow - *RideBegan >= WaterUp) { *WaterSteps |= 1; Water->Try(true); UE_LOG(LogTemp, Display, TEXT("MENU: the water comes, %.0f s into the ride"), RideNow - *RideBegan); }
				if (Water && WaterDown >= 0.f && !(*WaterSteps & 2) && RideNow - *RideBegan >= WaterDown) { *WaterSteps |= 2; Water->Try(false); UE_LOG(LogTemp, Display, TEXT("MENU: the water goes, %.0f s into the ride"), RideNow - *RideBegan); }
			}
			// A chest or a new level stops the world until somebody picks a card. Nobody is there, so after a look at the three the test presses Enter, as the film's own driving does.
			// With a film that driving runs anyway and presses it itself.
			if (!Tape.IsOn()) { Picking = Round->IsPicking() ? Picking + FApp::GetDeltaTime() : 0.; if (Picking > 2.2) { Picking = 0.; Press(EKeys::Enter); } }
			ABuggyPawn* Car = Round->Car();
			if (!Car) return;
			Car->bAutoDrive = true; Car->AutoInput = FBuggyInput();
			const FVector Here = Car->GetActorLocation();
			if (Path->Num() >= 2)
			{
				if (FVector2D::Distance(FVector2D(Here), (*Path)[*Next % Path->Num()]) < 900.) ++*Next;
				const FVector2D To = (*Path)[*Next % Path->Num()];
				const float Turn = FMath::FindDeltaAngleDegrees((float)Car->GetActorRotation().Yaw, (float)FMath::RadiansToDegrees(FMath::Atan2(To.Y - Here.Y, To.X - Here.X)));
				Car->AutoInput.Steer = FMath::Clamp(Turn / 25.f, -1.f, 1.f);
				Car->AutoInput.Throttle = FMath::Abs(Turn) > 60.f ? FMath::Min(Throttle, .45f) : Throttle;
			}
			if (bRideCheck)
			{
				const ACrowd& Crowd = *Round->Crowd();
				const double T = Crowd.Clock(), Speed = Car->GetState().Velocity.Size2D() / 100.;
				const bool bCall = Round->Nonstop.Warning(T) > 0;
				if (bCall && !Passes->bInCall)
				{
					Passes->Ids.Reset();
					Passes->Sent = T;
					Passes->bMet = false;
					for (const FSurfer& S : Crowd.Surfers)
						if (S.bSurfsToCar && S.bRodeToCar && !S.bDead && S.MoodTime < .5f) Passes->Ids.Add(S.Id);
					++Passes->Calls;
					UE_LOG(LogTemp, Display, TEXT("MENU: rider call %d at film %.2f s, %d boards, car %.1f m/s"), Passes->Calls, Film, Passes->Ids.Num(), Speed);
				}
				Passes->bInCall = bCall;
				if (!Passes->bMet && T - Passes->Sent <= 8.5 && Speed >= 6.)
				{
					for (int32 Id : Passes->Ids)
						if (const FSurfer* S = Crowd.Find(Id); S && FVector::Dist(S->Pos, Here) < 1500.)
						{
							Passes->bMet = true;
							++Passes->Met;
							UE_LOG(LogTemp, Display, TEXT("MENU: met group %d at film %.2f s after %.2f s, car %.1f m/s"), Passes->Calls, Film, T - Passes->Sent, Speed);
							break;
						}
				}
			}
			// Once a second: how many are on their boards, how many have ridden, and how many of all are within 40 m.
			// Report once per second of the ride. The frame rate below still uses real time.
			const double Clock = Film;
			if (Clock - *Told < 1.) return;
			*Told = Clock;
			int32 OnBoards = 0, Rode = 0, Close = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers)
			{
				if (S.bDead) continue;
				OnBoards += S.bSurfsToCar && S.bRodeToCar ? 1 : 0; Rode += S.bRodeToCar ? 1 : 0; Close += FVector::DistSquared2D(S.Pos, Here) < FMath::Square(4000.) ? 1 : 0;
			}
			// How many pictures the last second really took. Only says something without -benchmark -UseFixedTimeStep.
			static double CountedAt = 0.; static uint64 CountedFrame = 0;
			const double RealNow = FPlatformTime::Seconds();
			if (CountedAt > 0. && RealNow - CountedAt < 5.) UE_LOG(LogTemp, Display, TEXT("MENU: film %.0f s, %.0f pictures a second, %d alive"), Film, double(GFrameCounter - CountedFrame) / FMath::Max(RealNow - CountedAt, .001), Round->Crowd()->Alive());
			CountedAt = RealNow; CountedFrame = GFrameCounter;
			UE_LOG(LogTemp, Display, TEXT("MENU: film %.0f s, car at %.0f, %.0f m, %.0f m/s, %d on boards, %d have ridden, %d within 40 m, %d in all"), Film, Here.X / 100., Here.Y / 100., Car->GetState().Velocity.Size2D() / 100., OnBoards, Rode, Close, Round->SurfersLeft());
		};
		Stops = {
			{ TEXT("start"), 1.5f, [this] { const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("wave"), bRideBuild ? .25f : 1.f, [this, Path, Wave, Follow, bRideBuild, bRideCheck]
				{
					Round->bEndlessHealth = true;
					FLoadout& L = Round->Arms()->Load; L.Clear();
					// Leave the car unarmed in the return test so the first group can reach it.
					if (bRideCheck) L.Give("SquirtGun", 1);
					else if (!bRideBuild) for (const FName W : { FName("SharkPack"), FName("CoconutMortar"), FName("BeachBall"), FName("LoudSpeakers") }) L.Give(W, 3);
					// -RideCar=TowTruck films another car, with the weapon it starts with on top of the four.
					FString RideCar;
					if (FParse::Value(FCommandLine::Get(), TEXT("RideCar="), RideCar))
					{
						Round->Car()->DriveThis(FName(*RideCar)); Round->TakeCar();
						if (const FDataRow* Row = FGameData::Get().Table("cars").Find(FName(*RideCar)); Row && !Row->Name("StartingWeapon").IsNone()) L.Give(Row->Name("StartingWeapon"), 3);
						UE_LOG(LogTemp, Display, TEXT("MENU: the car is the %s"), *Round->Car()->Model().Name.ToString());
					}
					Round->Arms()->Refresh();
					// -RideTank=5 leaves the tank that many percent of its water, so its burst posts and torn lifebuoys show. It stays there: nothing hurts it after that.
					float TankLeft = -1.f;
					if (FParse::Value(FCommandLine::Get(), TEXT("RideTank="), TankLeft) && TankLeft >= 0.f)
					{
						const float Full = Round->TankNow() / FMath::Max(Round->TankShare(), .001f);
						Round->bEndlessHealth = false; Round->HurtTank(FMath::Max(Round->TankNow() - Full * TankLeft / 100.f, 0.f), FVector::ZeroVector); Round->bEndlessHealth = true;
						UE_LOG(LogTemp, Display, TEXT("MENU: the tank is at %.0f %%"), Round->TankShare() * 100.f);
					}
					// -RideSet=SurfSpeed:7/SurfQuiet:8 tries other numbers of the F1 page Crowd.
					FString Set; FParse::Value(FCommandLine::Get(), TEXT("RideSet="), Set, false);
					TArray<FString> Pairs; Set.ParseIntoArray(Pairs, TEXT("/"));
					for (const FString& Pair : Pairs) { FString Key, To; if (Pair.Split(TEXT(":"), &Key, &To)) { FNonstop::SetNum(FName(*Key), FCString::Atof(*To)); UE_LOG(LogTemp, Display, TEXT("MENU: %s is %s"), *Key, *To); } }
					Round->SkipTo(Wave); Round->StartWave();
					if (Path->Num() >= 2)
					{
						const FVector2D A = (*Path)[0], B = (*Path)[1], Dir = (B - A).GetSafeNormal();
						Round->Car()->PlaceAt(FVector(A.X, A.Y, Round->Arms()->Floor(FVector2f((float)A.X, (float)A.Y), 5000.f) + 40.f), FVector(Dir.X, Dir.Y, 0.));
					}
					Always = Follow;
					// The same route should last the same number of game seconds with or without a recording.
					Film = Since = 0.;
					FString Video, FFmpeg;
					if (FParse::Value(FCommandLine::Get(), TEXT("MenuVideo="), Video) && FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), FFmpeg)) { Tape.Start(Video, FFmpeg); Sign::FilmTime = 0; }
				}, [this, Wave] { return Round->GetPhase() == ERoundPhase::Fighting && Round->Wave() == Wave; }, false } };
		// Optional stationary return from building. The clock starts again after the resume countdown.
		if (bRideBuild)
		{
			Stops.Add({ TEXT("build_in_wave"), .5f, [this] { Round->SetBuilding(true); }, [this] { return Round->IsBuilding(); } });
			Stops.Add({ TEXT("back_driving"), 4.f, [this] { Round->SetBuilding(false); }, [this]
			{
				return Round->CountDown() <= 0.f && !Round->IsBuilding() && !Round->Nonstop.CanSendRiders(Round->Crowd()->Clock());
			}, true, true });
			Stops.Add({ TEXT("still_quiet"), 4.f, nullptr, [this, Wave]
			{
				return Round->Wave() == Wave && !Round->Nonstop.CanSendRiders(Round->Crowd()->Clock()) && !Round->Nonstop.Warning(Round->Crowd()->Clock());
			} });
			Stops.Add({ TEXT("riders_announced"), 60.f, nullptr, [this]
			{
				const int32 N = Round->Nonstop.Warning(Round->Crowd()->Clock());
				return N == 8 && Round->Crowd()->Surfers.ContainsByPredicate([](const FSurfer& S) { return !S.bDead && S.bSurfsToCar && S.bRodeToCar; });
			}, true, true });
		}
		// A real screenshot every five seconds, to judge the film against.
		for (float At = 5.f; At <= Seconds + .01f; At += 5.f) Stops.Add({ FString::Printf(TEXT("ride_%02d"), FMath::RoundToInt(At)), 5.f, nullptr, nullptr });
		// Don't count a last-second warning as a miss just because the recording ended.
		if (bRideCheck) Stops.Add({ TEXT("rider_meetings"), 20.f, nullptr, [Passes]
		{
			UE_LOG(LogTemp, Display, TEXT("MENU: %d meetings in %d rider warnings"), Passes->Met, Passes->Calls);
			return Passes->Calls > 0 && Passes->Met * 3 >= Passes->Calls * 2;
		}, false, false, [this, Passes] { return Passes->bMet || Round->Crowd()->Clock() - Passes->Sent > 8.5; } });
		return;
	}
	if (Name == TEXT("buycar"))
	{
		// Buys one car on the page that picks a car, as a player does: its tile, the question, yes, and its garage. -BuyCar=TowTruck, on a copy of a save with enough points
		// (-ProfileDir=<the copy>). A second start with -BuyCheck only looks whether the car is still owned and the points are still gone.
		FString Asked = TEXT("TowTruck"); FParse::Value(FCommandLine::Get(), TEXT("BuyCar="), Asked);
		const FName Car(*Asked);
		const TArray<FDataRow>& Rows = FGameData::Get().Table("cars").Rows;
		const int32 At = Rows.IndexOfByPredicate([Car](const FDataRow& R) { return FName(*R.Cells[0]) == Car; });
		const FName Tile(*FString::Printf(TEXT("Car%d"), At));
		const auto Says = [this, Car](const TCHAR* When) { UE_LOG(LogTemp, Display, TEXT("MENU: %s: %d garage points, the %s costs %d, owned: %s, in the game: %s"), When, Me().Points(), *Car.ToString(), UProfile::PriceOf(Car), Me().Owns("Car", Car) ? TEXT("yes") : TEXT("no"), UProfile::InGame("Car", Car) ? TEXT("yes") : TEXT("no")); };
		if (FParse::Param(FCommandLine::Get(), TEXT("BuyCheck")))
		{
			Stops = {
				{ TEXT("still_there"), 1.5f, [this, Tile, Says] { Says(TEXT("after the new start")); Menu->Open(EMenu::Ride); Point(Tile); }, [this, Car] { return Me().Owns("Car", Car); } },
				{ TEXT("its_garage"), 1.5f, [this, Car] { Menu->Pick.Car = Car; Menu->Open(EMenu::Garage); }, Is(EMenu::Garage) } };
			return;
		}
		const TSharedRef<int32> Had = MakeShared<int32>(0);
		Stops = {
			{ TEXT("tile"), 1.5f, [this, Tile, Says, Had] { *Had = Me().Points(); Says(TEXT("before")); Menu->Open(EMenu::Ride); Point(Tile); }, [this, At, Car] { return At != INDEX_NONE && Menu->ShownCar == At && !Me().Owns("Car", Car) && Me().Points() >= UProfile::PriceOf(Car); } },
			{ TEXT("asks"), .8f, Keys({ EKeys::Enter }), [this] { return Menu->bAsking; } },
			// The question waits on "Not yet", so Enter alone would say no. The test goes over to "Buy it" as a player does.
			{ TEXT("bought"), 1.2f, [this] { Menu->Spots.Focus("Yes"); Press(EKeys::Enter); }, [this, Car, Had] { return !Menu->bAsking && Me().Owns("Car", Car) && Me().Points() == *Had - UProfile::PriceOf(Car); } },
			{ TEXT("its_garage"), 1.5f, [this, Car, Says] { Says(TEXT("it is paid")); Menu->Pick.Car = Car; Menu->Open(EMenu::Garage); }, Is(EMenu::Garage) },
			{ TEXT("rest"), 10.f, nullptr, nullptr, false } };
		return;
	}
	if (Name == TEXT("savepoint"))
	{
		// A round from the menu with the player's own choices, played to where it is written down: the first wave is won, the second one waits. Then it leaves.
		// For a copy of a real save: -ProfileDir=<the copy> -Waves=Normal, and a second start without a test has to find everything as it was.
		Stops = {
			{ TEXT("start"), 2.f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("wave"), 1.5f, [this] { Round->StartWave(); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
			{ TEXT("won"), 3.f, [this] { Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return Round->GetPhase() == ERoundPhase::Ready; } },
			{ TEXT("saved"), 7.f, nullptr, [this] { return FRoundSave::Get().Has(Me()); } } };
		return;
	}
	if (Name == TEXT("goeson"))
	{
		// An unfinished round from the save, which another version may have written, goes on from the title, and the log says where it stands: wave, XP, towers, weapons and effects.
		// For -ProfileDir on a copy of a real save, with -Waves=Normal.
		const auto Tell = [this]
		{
			FString Towers, Weapons, Effects;
			for (const ATowerActor* T : Round->AllTowers()) Towers += FString::Printf(TEXT("%s%s %d/%d"), Towers.IsEmpty() ? TEXT("") : TEXT(", "), T->Info ? *T->Info->Name.ToString() : TEXT("?"), T->Tier[0], T->Tier[1]);
			for (const FCarried& C : Round->Arms()->Load.Weapons) Weapons += FString::Printf(TEXT("%s%s %d"), Weapons.IsEmpty() ? TEXT("") : TEXT(", "), *C.Name.ToString(), C.Level);
			for (const FCarried& C : Round->Arms()->Load.Effects) Effects += FString::Printf(TEXT("%s%s %d"), Effects.IsEmpty() ? TEXT("") : TEXT(", "), *C.Name.ToString(), C.Level);
			UE_LOG(LogTemp, Display, TEXT("MENU: goes on: map %s, wave %d, xp %d, towers [%s], weapons [%s], effects [%s]"), *Round->MapName().ToString(), Round->Wave(), (int32)Round->Xp, *Towers, *Weapons, *Effects);
			Differs = FRoundSave::Get().Compare(*Round, Me());
			if (!Differs.IsEmpty()) UE_LOG(LogTemp, Display, TEXT("MENU: the round differs from its file in %s"), *Differs);
		};
		Stops = {
			{ TEXT("title"), 2.f, nullptr, [this] { return Menu->Current() == EMenu::Title && FRoundSave::Get().Has(Me()); } },
			{ TEXT("continued"), 4.f, [this] { Press(EKeys::Enter); }, [this] { return !Menu->IsOpen() && Round->HasSetup() && Round->GetPhase() == ERoundPhase::Ready; } },
			{ TEXT("as_saved"), 1.f, Tell, [this] { return Differs.IsEmpty(); } },
			{ TEXT("next_wave"), 3.f, [this] { Round->bEndlessHealth = true; Round->StartWave(); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; } } };
		return;
	}
	if (Name == TEXT("throwfilm")) { FillThrows(); return; }
	if (Name == TEXT("mergefilm"))
	{
		// A film of a merged weapon's round effect with a big crowd, from the player's own camera: the Tsunami's Big One or the Pinball's Jackpot, asked for as F1 > Merge effects asks.
		// -Merge=Tsunami or Pinball, -MergeWave=16, -MergeAlong=0.45 where on the first road the car stands (0 is the landing), -MergeLooks=tank or beach, -MergeBoss=SurfVan for a boss on that road,
		// -MergeLead=6 seconds before it is asked for, -MergeSeconds=14 after. With -Waves=Normal, -MenuVideo and -FFmpeg as for the riders.
		FString Which = TEXT("Tsunami"), Looks = TEXT("tank"), Boss;
		int32 Wave = 16; float Along = .45f, Lead = 6.f, Seconds = 14.f, Drop = 0.f, Side = 0.f;
		FParse::Value(FCommandLine::Get(), TEXT("MergeSide="), Side);
		FParse::Value(FCommandLine::Get(), TEXT("MergeDrop="), Drop);
		FParse::Value(FCommandLine::Get(), TEXT("Merge="), Which); FParse::Value(FCommandLine::Get(), TEXT("MergeLooks="), Looks); FParse::Value(FCommandLine::Get(), TEXT("MergeBoss="), Boss);
		FParse::Value(FCommandLine::Get(), TEXT("MergeWave="), Wave); FParse::Value(FCommandLine::Get(), TEXT("MergeAlong="), Along); FParse::Value(FCommandLine::Get(), TEXT("MergeLead="), Lead); FParse::Value(FCommandLine::Get(), TEXT("MergeSeconds="), Seconds);
		Stops = {
			{ TEXT("start"), 1.5f, [this] { const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("wave"), Lead, [this, Which, Looks, Boss, Wave, Along, Side]
				{
					Round->bEndlessHealth = true;
					FLoadout& L = Round->Arms()->Load; L.Clear(); L.Give(FName(*Which), 1); Round->Arms()->Refresh();
					Round->SkipTo(Wave); Round->StartWave();
					// The car stands on the first road and looks up or down it, with a crowd of its own on both sides of it, so the film doesn't depend on who has landed yet.
					const FRoad& R = Round->Map().Roads[0]; const float At = R.Length() * FMath::Clamp(Along, .05f, .95f); const FVector2f P = R.At(At), F = R.Forward(At) * (Looks == TEXT("beach") ? -1.f : 1.f);
					Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
					Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
					for (int32 i = 0; i < 150; ++i) Round->Crowd()->Spawn("Surfer", 0, FMath::Clamp(At - 55.f + i / 6 * 4.2f, 4.f, R.Length() - 4.f), (i % 6 - 2.5f) * 110.f, 1.f, 0.f);
					if (!Boss.IsEmpty()) Round->Crowd()->Spawn(FName(*Boss), 0, FMath::Clamp(At + (Looks == TEXT("beach") ? -22.f : 22.f), 4.f, R.Length() - 4.f), 0.f, 1.f, 0.f);
					if (Side != 0.f)
					{
						// -MergeSide=40: not the player's camera but one that many metres to the right of the road (left with a minus), a little above it, looking across at where the wave passes the car.
						const FVector Middle = Round->Car()->GetActorLocation(), Ahead(F.X, F.Y, 0), Aside(-F.Y, F.X, 0);
						const FVector Seen = Middle + Ahead * 1200., From = Middle + Aside * Side * 100. + FVector(0, 0, FMath::Abs(Side) * 30.);
						if (!Eye) { Eye = GetWorld()->SpawnActor<ACameraActor>(); Eye->GetCameraComponent()->SetConstraintAspectRatio(false); }
						Eye->GetCameraComponent()->SetFieldOfView(Player->PlayerCameraManager ? Player->PlayerCameraManager->GetFOVAngle() : 90.f);
						Eye->SetActorLocationAndRotation(From, (Seen - From).Rotation());
						Player->SetViewTarget(Eye); Player->Watch = Eye->GetActorTransform();
					}
					FString Video, FFmpeg;
					if (FParse::Value(FCommandLine::Get(), TEXT("MenuVideo="), Video) && FParse::Value(FCommandLine::Get(), TEXT("FFmpeg="), FFmpeg)) { Tape.Start(Video, FFmpeg); Film = 0.; Since = 0.; Sign::FilmTime = 0; }
				}, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
			{ TEXT("asked"), Drop > 0.f ? Drop : .5f, [this] { ++FMergeNumbers::Asked; UE_LOG(LogTemp, Display, TEXT("MENU: asked for the effect at film second %.1f, %d surfers, %d chests"), Film, Round->SurfersLeft(), Round->Loot() ? Round->Loot()->Chests().Num() : 0); }, nullptr } };
		// -MergeDrop=1.2: the weapon is dropped that many seconds after its effect was asked for, in the middle of the wind-up. Nothing of the effect may come after that.
		if (Drop > 0.f) Stops.Add({ TEXT("dropped"), .5f, [this, Which]
			{
				const FName Gone(*Which); FLoadout& L = Round->Arms()->Load;
				L.Weapons.RemoveAll([Gone](const FCarried& Arm) { return Arm.Name == Gone; }); L.Effects.RemoveAll([Gone](const FCarried& Arm) { return Arm.Name == Gone; }); L.Recount(); Round->Arms()->Refresh();
				UE_LOG(LogTemp, Display, TEXT("MENU: dropped %s at film second %.1f"), *Which, Film);
			}, nullptr });
		// Where every boss is on its road, in metres from the landing, so a boss the wave carried back shows in the log also when it is out of the picture. And how many chests lie around.
		const auto Bosses = [this]
		{
			UE_LOG(LogTemp, Display, TEXT("MENU: film second %.1f, %d chests"), Film, Round->Loot() ? Round->Loot()->Chests().Num() : 0);
			for (const FSurfer& S : Round->Crowd()->Surfers)
				if (!S.bDead && S.Info && S.Info->bBoss) UE_LOG(LogTemp, Display, TEXT("MENU: film second %.1f, %s on road %d at %.1f m, %.0f m from the car"), Film, *S.Info->Name.ToString(), S.Road, S.Along, FVector::Dist2D(S.Pos, Round->Car()->GetActorLocation()) / 100.);
		};
		// A real screenshot every second and a half, to send before the film.
		for (float At = 1.5f; At <= Seconds + .01f; At += 1.5f) Stops.Add({ FString::Printf(TEXT("show_%04.1f"), At), 1.5f, Bosses, nullptr });
		return;
	}
	if (Name == TEXT("restart"))
	{
		// A round that is started again one frame after it was started, before any of its music is loaded: does the music come all the same?
		// Run it with sound, and with a settings file in -ProfileDir that turns the volume down. Without a foreground window the game is silent anyway.
		const auto Music = [this](const TCHAR* When)
		{
			int32 Playing = 0, Others = 0; FString Text;
			for (TObjectIterator<UAudioComponent> It; It; ++It)
			{
				if (It->GetWorld() != GetWorld() || !It->Sound || !It->IsPlaying()) continue;
				if (!It->Sound->GetName().StartsWith(TEXT("music"))) { ++Others; continue; }
				++Playing; Text += FString::Printf(TEXT(" %s at %.4f,"), *It->Sound->GetName(), It->VolumeMultiplier);
			}
			UE_LOG(LogTemp, Display, TEXT("MENU: music %s: %d pieces playing,%s and %d other sounds"), When, Playing, *Text, Others);
			return Playing;
		};
		const auto Again = [this] { const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); };
		Stops = {
			{ TEXT("twice"), 5.f, [this, Again] { Again(); Then([Again] { Again(); }); }, [this, Music] { return Music(TEXT("five seconds after the second start, before the first wave")) > 0 && !Menu->IsOpen() && Round->Wave() == 0; } },
			{ TEXT("wave"), 6.f, [this] { Round->bEndlessHealth = true; Round->StartWave(); }, [this, Music] { return Music(TEXT("six seconds into the first wave")) > 0 && Round->GetPhase() == ERoundPhase::Fighting; } },
			// And once more in the middle of a fight, when everything is loaded.
			{ TEXT("twice_more"), 5.f, [this, Again] { Again(); Then([Again] { Again(); }); }, [this, Music] { return Music(TEXT("five seconds after starting again in the fight")) > 0 && !Menu->IsOpen() && Round->Wave() == 0; } },
			{ TEXT("wave_more"), 6.f, [this] { Round->bEndlessHealth = true; Round->StartWave(); }, [this, Music] { return Music(TEXT("six seconds into the wave after that")) > 0 && Round->GetPhase() == ERoundPhase::Fighting; } } };
		return;
	}
	if (Name == TEXT("firsthour"))
	{
		// The gentler first hour as somebody new gets it. Start it with -ProfileDir=<empty folder>, -Waves=Normal and a -TuneFile in which the F1 switch "FirstHour" is on, or with -FirstHourOn, which switches it on here.
		// Pictures of the tutorial on the title, of the tutorial's tips, pause page and result, of the map after it, and of the F1 page.
		const auto Says = [this](const TCHAR* When)
		{
			UE_LOG(LogTemp, Display, TEXT("MENU: %s: the switch is %s, this save is %s, its first points are %s, tutorial %s, the coast has %d waves, %d points"), When, FFirstHour::On() ? TEXT("on") : TEXT("off"),
				Me().IsNewStart() ? TEXT("a new start") : TEXT("as always"), Me().OwesStart() ? TEXT("still to come") : TEXT("there"), Me().OffersTutorial() ? TEXT("highlighted") : TEXT("available"), FGameData::Get().Waves(ARoundGame::WaveList("Coast"), "Coast").Num(), Me().Points());
		};
		const auto Panel = [this] { return GetGameInstance()->GetSubsystem<UTunePanel>(); };
		Stops = {
			{ TEXT("save"), 1.f, [] { if (FParse::Param(FCommandLine::Get(), TEXT("FirstHourOn"))) FFirstHour::AskedOn = 1; }, [Says] { Says(TEXT("at the start")); return FFirstHour::On(); }, false },
			{ TEXT("title"), 1.5f, [this] { Menu->Open(EMenu::Title); }, Is(EMenu::Title) },
			{ TEXT("offer"), 1.f, Keys({ EKeys::Enter }), [this, Says] { Says(TEXT("at the question")); return Menu->bAsking && Me().OffersTutorial(); } },
			{ TEXT("offer_pad"), .8f, Keys({ EKeys::Gamepad_DPad_Right }), [this] { return Menu->bAsking && Menu->Spots.Is("Yes"); } },
			{ TEXT("offer_back"), .6f, Keys({ EKeys::Gamepad_FaceButton_Right }), [this] { return !Menu->bAsking && Menu->Current() == EMenu::Title && Me().OffersTutorial(); }, false },
			{ TEXT("map_card"), 1.5f, [this] { Menu->Open(EMenu::Map); Menu->ShowMap("Coast"); }, Is(EMenu::Map) },
			{ TEXT("title_again"), .8f, [this] { Menu->Open(EMenu::Title); }, Is(EMenu::Title), false },
			{ TEXT("start"), 3.f, [this] { Press(EKeys::Enter); Then([this] { Press(EKeys::Enter); }); }, [this]
				{
					UE_LOG(LogTemp, Display, TEXT("MENU: the round has the list %s with %d waves"), *Round->PlayedList().ToString(), Round->WaveCount());
					return !Menu->IsOpen() && FTutorial::Is(Round) && Round->WaveCount() == 5 && Round->CanStartWave();
				} },
			{ TEXT("pause"), .9f, Keys({ EKeys::Escape }), Is(EMenu::Pause) },
			{ TEXT("pause_skip"), .8f, [this] { Point("LeaveRound"); Press(EKeys::Enter); }, [this] { return Menu->bAsking; } },
			{ TEXT("pause_back"), .8f, Keys({ EKeys::Escape, EKeys::Escape }), [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("first_ram"), 1.5f, [this] { Press(FGameSettings::Get().KeyOf(EAct::Wave, true)); }, [this] { return Round->Wave() == 1 && Round->GetPhase() == ERoundPhase::Fighting; } },
			// Every tip once, at the bottom of the screen.
			{ TEXT("tip_1"), 1.f, [] { FTutorial::ShowNext(); }, {} }, { TEXT("tip_2"), 1.f, [] { FTutorial::ShowNext(); }, {} }, { TEXT("tip_3"), 1.f, [] { FTutorial::ShowNext(); }, {} }, { TEXT("tip_4"), 1.f, [] { FTutorial::ShowNext(); }, {} },
			{ TEXT("tip_5"), 1.f, [] { FTutorial::ShowNext(); }, {} }, { TEXT("tip_6"), 1.f, [] { FTutorial::ShowNext(); }, {} }, { TEXT("tip_7"), 1.f, [] { FTutorial::ShowNext(); }, {} }, { TEXT("tip_8"), 1.f, [] { FTutorial::ShowNext(); }, {} },
			{ TEXT("tip_9"), 1.f, [] { FTutorial::ShowNext(); }, {} }, { TEXT("tip_10"), 1.f, [] { FTutorial::ShowNext(); }, {} },
			// Somebody plays it, and the tank can't fall, because the pictures after a win are what this is for.
			{ TEXT("played"), 900.f, [this] { Round->bEndlessHealth = true; ARoundTest* Driver = GetWorld()->SpawnActor<ARoundTest>(); Driver->bGuest = true; Driver->Begin(TEXT("mixed")); }, [this] { return Round->IsOver(); }, true, true },
			{ TEXT("end"), 6.f, [] {}, [this] { return Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet; } },
			{ TEXT("two_cards"), 6.f, [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); if (Me().NewDrivers().Num()) Menu->Greeted(Me().NewDrivers()[0]); },
				[this, Says] { Says(TEXT("after the tutorial")); return Menu->Current() == EMenu::Result && Round->GetPhase() == ERoundPhase::Won && !Me().OwesStart(); } },
			{ TEXT("two_cards_later"), 3.f, nullptr, Is(EMenu::Result) },
			// The map after it is proposed on Medium. The third key leads to the other difficulties, and the second card to the garage.
			{ TEXT("other_level"), 1.5f, Keys({ EKeys::Three }), [this] { return Menu->Current() == EMenu::Map && Menu->Spots.Is("Hard1") && Menu->Pick.Difficulty == "Medium"; } },
			{ TEXT("two_cards_again"), 3.f, [this] { Menu->Open(EMenu::Result); }, Is(EMenu::Result), false },
			{ TEXT("card_garage"), 1.5f, Keys({ EKeys::Two }), Is(EMenu::Garage) },
			{ TEXT("title_after"), 1.f, [this] { Menu->Open(EMenu::Title); }, Is(EMenu::Title) },
			// The whole map, won right away, and the page that says what stays in endless.
			{ TEXT("whole_map"), 2.f, [this] { Menu->Open(EMenu::Towers); Then([this] { Menu->StartRound(); }); }, [this] { return !Menu->IsOpen() && Round->WaveCount() == 30; } },
			{ TEXT("whole_won"), 4.f, [this] { Round->bEndlessHealth = false; Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return Round->GetPhase() == ERoundPhase::Won; }, false },
			{ TEXT("whole_page"), 5.f, [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); if (Me().NewDrivers().Num()) Menu->Greeted(Me().NewDrivers()[0]); }, Is(EMenu::Result) },
			{ TEXT("endless"), 1.5f, Keys({ EKeys::Two }), [this] { return !Menu->IsOpen() && Round->IsEndless(); } },
			{ TEXT("f1_page"), 1.5f, [Panel] { for (int32 i = 0; i < 200; ++i) if (const FString Shown = Panel()->ShowPage(i); Shown.IsEmpty() || Shown == TEXT("First hour")) break; }, [Panel] { return Panel()->IsOpen(); } },
			{ TEXT("f1_shut"), .5f, [Panel] { Panel()->ShowPage(100000); }, [Panel] { return !Panel()->IsOpen(); }, false } };
		// -FirstHourTip: what the F1 line "The next lost round shows the tip about Easy" does. A round on Medium is lost in its first wave, and the page after it offers Easy.
		if (FParse::Param(FCommandLine::Get(), TEXT("FirstHourTip"))) Stops.Append({
			{ TEXT("medium"), 3.f, [this] { FFirstHour::bTipNext = true; Menu->Pick.Map = "Coast"; Menu->Pick.Difficulty = "Medium"; Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Round->DifficultyName() == "Medium"; }, false },
			{ TEXT("medium_wave"), 4.f, [this] { Round->bEndlessHealth = false; Round->StartWave(); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
			{ TEXT("tank_falls"), 1.f, [this] { Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Round->GetPhase() == ERoundPhase::Lost; }, false },
			{ TEXT("lost"), 40.f, nullptr, [this] { return Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet; }, false, true },
			{ TEXT("easy_tip"), 5.f, [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); if (Me().NewDrivers().Num()) Menu->Greeted(Me().NewDrivers()[0]); },
				[this, Says] { Says(TEXT("after the lost round on Medium")); UE_LOG(LogTemp, Display, TEXT("MENU: the save has seen the tip about Easy %d times"), Me().EasyTipsSeen()); return Menu->Current() == EMenu::Result; } },
			{ TEXT("f1_page_tip"), 1.5f, [Panel] { for (int32 i = 0; i < 200; ++i) if (const FString Shown = Panel()->ShowPage(i); Shown.IsEmpty() || Shown == TEXT("First hour")) break; }, [Panel] { return Panel()->IsOpen(); } },
			{ TEXT("f1_shut_again"), .5f, [Panel] { Panel()->ShowPage(100000); }, [Panel] { return !Panel()->IsOpen(); }, false } });
		return;
	}
	if (Name == TEXT("tutorialmap"))
	{
		// From a tutorial win through the garage and the actual difficulty and tower buttons, then a replay.
		const auto Win = [this] { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); };
		const auto Greet = [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); if (Me().NewDrivers().Num()) Menu->Greeted(Me().NewDrivers()[0]); };
		const auto Choose = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
		Stops = {
			{ TEXT("tutorial"), 3.f, [this] { FFirstHour::AskedOn = 1; Menu->StartTutorial(); }, [this] { return FTutorial::Is(Round) && Me().OwesStart(); }, false },
			{ TEXT("finish"), 6.f, Win, [this] { return Round->GetPhase() == ERoundPhase::Won; }, false },
			{ TEXT("win"), 2.f, Greet, [this] { return Menu->Current() == EMenu::Result && Me().Owns("Tower", "Decoy") && Me().Points() == FFirstHour::StartPoints(); } },
			{ TEXT("map_choice"), 1.f, Keys({ EKeys::Gamepad_FaceButton_Top }), [this] { return Menu->Current() == EMenu::Map && Menu->Spots.Is("Hard1"); } },
			{ TEXT("again"), 2.f, [this] { Menu->Open(EMenu::Result); }, Is(EMenu::Result), false },
			{ TEXT("garage"), 1.5f, Keys({ EKeys::Two }), [this] { return Menu->Current() == EMenu::Garage && Menu->GarageFrom == EMenu::Map; } },
			{ TEXT("engine"), 1.f, Choose("Engine"), [this] { return Me().Level("Buggy", "Engine") == 1; } },
			{ TEXT("maps"), 1.f, Choose("Go"), Is(EMenu::Map) },
			{ TEXT("easy"), 1.f, Choose("Hard0"), [this] { return Menu->Current() == EMenu::Towers && Menu->Pick.Difficulty == "Easy"; } },
			{ TEXT("make_room"), .5f, Choose("Tower0"), [this] { return Menu->Pick.Towers.Num() == 3; }, false },
			{ TEXT("decoy"), 1.f, Choose("Tower4"), [this] { return Menu->Pick.Towers.Contains("Decoy"); } },
			{ TEXT("round"), 3.f, Choose("Go"), [this] { return !Menu->IsOpen() && Round->WaveCount() == 30 && Round->DifficultyName() == "Easy" && Me().Loadout().Towers.Contains("Decoy"); } },
			{ TEXT("back"), .8f, [this] { Menu->LeaveRound(); Menu->Open(EMenu::Title); }, Is(EMenu::Title), false },
			{ TEXT("replay"), 2.f, [this] { Menu->StartTutorial(); }, [this] { return FTutorial::Is(Round) && !Me().OwesStart(); }, false },
			{ TEXT("finish_again"), 6.f, Win, [this] { return Round->GetPhase() == ERoundPhase::Won; }, false },
			{ TEXT("replay_win"), 2.f, Greet, Is(EMenu::Result) },
			{ TEXT("replay_garage"), 1.f, Keys({ EKeys::Two }), [this] { return Menu->Current() == EMenu::Garage && Menu->GarageFrom == EMenu::Title && Me().Loadout().Difficulty == "Easy"; } }
		};
		return;
	}
	if (Name == TEXT("onebolt"))
	{
		// The Lightning Tower's "One huge bolt" together with two upgrades of the other path, bought after it and before it: it has to stay one bolt.
		// The numbers of both towers are in the log, and the pictures show them firing at a wave that walks past.
		const TSharedRef<TArray<TWeakObjectPtr<ATowerActor>>> Two = MakeShared<TArray<TWeakObjectPtr<ATowerActor>>>();
		const auto Tells = [Two](const TCHAR* When)
		{
			bool bOne = Two->Num() == 2;
			for (int32 i = 0; i < Two->Num(); ++i)
			{
				const ATowerActor* T = (*Two)[i].Get();
				if (!T) { bOne = false; continue; }
				UE_LOG(LogTemp, Display, TEXT("MENU: %s: Lightning Tower %d, Storm %d, Overcharge %d, extra jumps %.0f, every %.2f s, damage %.1f"), When, i + 1, T->Tier[0], T->Tier[1], T->Stat("Jumps", -1.f), T->Stat("Interval"), T->Stat("Damage"));
				bOne &= T->Tier[0] == 2 && T->Tier[1] == 3 && T->Stat("Jumps", -1.f) == 0.f;
			}
			return bOne;
		};
		const auto Near = [this, Two]
		{
			int32 N = 0;
			for (const FSurfer& S : Round->Crowd()->Surfers) for (const TWeakObjectPtr<ATowerActor>& T : *Two) N += !S.bDead && T.IsValid() && FVector::DistSquared2D(S.Pos, T->GetActorLocation()) < FMath::Square(2800.);
			return N;
		};
		Stops = {
			{ TEXT("start"), 2.f, [this] { for (const FName T : FGameData::Get().TowerOrder) UProfile::Pretend.Add(T); const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->Pick.Towers = { "LightningTower" }; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("built"), 2.f, [this, Two]
				{
					Round->bEndlessHealth = true; Round->Xp += 100000;
					const TArray<FTowerSite>& Sites = Round->Map().Sites;
					// The two free squares that lie closest together, so both towers are big in one picture. Only squares beside the middle of a road count
					// (30 to 60 % of its way): there a wave passes within a minute. At the end of a road stands the tank, and nobody is there yet when the test looks.
					const auto ToRoad = [this](const FVector& At)
					{
						double Least = 1e18;
						for (const FRoad& Rd : Round->Map().Roads) for (int32 p = Rd.Points.Num() * 3 / 10; p < Rd.Points.Num() * 6 / 10; ++p) Least = FMath::Min(Least, double(FVector2f::DistSquared(Rd.Points[p], FVector2f(float(At.X), float(At.Y)))));
						return Least;
					};
					TArray<int32> Free, Beside;
					for (int32 i = 0; i < Sites.Num(); ++i) if (!Round->TowerAt(i) && Round->Fits(i, "LightningTower")) { Free.Add(i); if (ToRoad(Sites[i].Where) < FMath::Square(1500.)) Beside.Add(i); }
					if (Beside.Num() >= 2) Free = Beside;
					int32 First = INDEX_NONE, Second = INDEX_NONE; double Closest = 1e18;
					for (const int32 i : Free) for (const int32 j : Free) if (const double D = FVector::DistSquared2D(Sites[i].Where, Sites[j].Where); i < j && D > FMath::Square(500.) && D < Closest) { Closest = D; First = i; Second = j; }
					if (First == INDEX_NONE) return;
					const int32 Order[2][2] = { { 1, 0 }, { 0, 1 } }; // which path first
					for (int32 k = 0; k < 2; ++k)
					{
						ATowerActor* T = Round->Build(k == 0 ? First : Second, "LightningTower");
						if (!T) continue;
						for (const int32 Path : Order[k]) while (T->Tier[Path] < (Path == 1 ? 3 : 2) && T->CanUpgrade(Path)) T->Upgrade(Path);
						Two->Add(T);
					}
					if (Two->Num() < 2) return;
					// The car stands back from the middle between them. A camera of its own looks at both from closer by and a little above, so a bolt is as big as the towers.
					const FVector A = (*Two)[0]->GetActorLocation(), B = (*Two)[1]->GetActorLocation(), Mid = (A + B) * .5;
					const FVector Across = FVector(-(B - A).Y, (B - A).X, 0).GetSafeNormal(), Stand = Mid - Across * (FVector::Dist2D(A, B) * .8 + 1400.);
					const FVector Seen = Mid + FVector(0, 0, 300.), From = Mid - Across * (FVector::Dist2D(A, B) * .75 + 900.) + FVector(0, 0, 750.);
					if (!Eye) { Eye = GetWorld()->SpawnActor<ACameraActor>(); Eye->GetCameraComponent()->SetConstraintAspectRatio(false); }
					Eye->GetCameraComponent()->SetFieldOfView(Player->PlayerCameraManager ? Player->PlayerCameraManager->GetFOVAngle() : 90.f);
					Eye->SetActorLocationAndRotation(From, (Seen - From).Rotation());
					Player->SetViewTarget(Eye); Player->Watch = Eye->GetActorTransform();
					Round->Car()->PlaceAt(FVector(Stand.X, Stand.Y, Round->Crowd()->GroundHere(FVector2f(float(Stand.X), float(Stand.Y))) + 90.f), Across);
					Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput();
				}, [Tells] { return Tells(TEXT("built")); } },
			{ TEXT("wave"), 90.f, [this] { Round->SkipTo(12); Round->StartWave(); }, [Near] { return Near() >= 3; }, false, true } };
		for (int32 i = 1; i <= 8; ++i) Stops.Add({ FString::Printf(TEXT("fires_%02d"), i), .45f, nullptr, [Near, i] { if (i == 1 || i == 8) UE_LOG(LogTemp, Display, TEXT("MENU: %d surfers within 28 m of the two towers"), Near()); return true; } });
		Stops.Add({ TEXT("still_one"), .3f, nullptr, [Tells] { return Tells(TEXT("after firing")); }, false });
		return;
	}
	if (Name == TEXT("lookone"))
	{
		// Look 1, the cheaper picture the owner chose: what the game and F1 say at every quality, switched off and on while driving, and pictures from the car on this map.
		// -LookOnly: just the pictures from the car, for the other maps.
		const auto Says = [](const TCHAR* When) { const FString Now = FLookOne::Summary(); UE_LOG(LogTemp, Display, TEXT("MENU: look 1 %s: %s"), When, *Now); return Now; };
		const auto Quality = [this](int32 Level) { for (const TCHAR* Group : { TEXT("sg.ShadowQuality"), TEXT("sg.PostProcessQuality") }) GEngine->Exec(GetWorld(), *FString::Printf(TEXT("%s %d"), Group, Level)); };
		const TSharedRef<TPair<double, uint64>> Counted = MakeShared<TPair<double, uint64>>(0., 0);
		const auto Drive = [this](float Throttle) { ABuggyPawn* Car = Round->Car(); Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = Throttle; };
		const auto Panel = [this] { return GetGameInstance()->GetSubsystem<UTunePanel>(); };
		Stops = {
			{ TEXT("start"), 3.f, [this] { const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("from_the_car"), 4.f, [this, Drive] { Round->bEndlessHealth = true; Drive(.35f); }, [Says] { return Says(TEXT("as the game comes")).StartsWith(TEXT("On")); } },
			// How many pictures a second it made on the way, for places that are compared with and without a light: rough, the PC does other things too.
			{ TEXT("further_on"), 4.f, [Counted] { Counted->Key = FPlatformTime::Seconds(); Counted->Value = GFrameCounter; }, [Counted]
				{
					const double Took = FPlatformTime::Seconds() - Counted->Key;
					UE_LOG(LogTemp, Display, TEXT("MENU: %.0f pictures a second over the last %.1f s, on the way from the first picture to the second"), Took > 0. ? double(GFrameCounter - Counted->Value) / Took : 0., Took);
					return true;
				} } };
		if (FParse::Param(FCommandLine::Get(), TEXT("LookOnly"))) return;
		Stops.Append({
			{ TEXT("high"), 2.5f, [Quality, Drive] { Drive(0.f); Quality(2); }, [Says] { return Says(TEXT("at High")).StartsWith(TEXT("On")); } },
			{ TEXT("medium"), 2.5f, [Quality] { Quality(1); }, [Says] { return Says(TEXT("at Medium")).StartsWith(TEXT("On")); } },
			{ TEXT("low"), 2.5f, [Quality] { Quality(0); }, [Says] { return Says(TEXT("at Low")).StartsWith(TEXT("On")); } },
			{ TEXT("ultra"), 2.5f, [Quality] { Quality(3); }, [Says] { return Says(TEXT("at Ultra again")).StartsWith(TEXT("On")); } },
			{ TEXT("switched_off"), 2.5f, [Drive] { Drive(.3f); FLookOne::Set(FLookOne::EWay::Off); }, [Says] { return Says(TEXT("switched off in F1 while driving")).StartsWith(TEXT("Off")); } },
			{ TEXT("switched_on"), 2.5f, [] { FLookOne::Set(FLookOne::EWay::AsItComes); }, [Says] { return Says(TEXT("switched back while driving")).StartsWith(TEXT("On")); } },
			{ TEXT("f1_page"), 1.5f, [Panel, Drive] { Drive(0.f); for (int32 i = 0; i < 200; ++i) if (const FString Shown = Panel()->ShowPage(i); Shown.IsEmpty() || Shown == TEXT("Light & shadows")) break; }, [Panel] { return Panel()->IsOpen(); } },
			{ TEXT("f1_shut"), .5f, [Panel] { Panel()->ShowPage(100000); }, nullptr, false } });
		return;
	}
	if (Name == TEXT("kite"))
	{
		// The small kite on towers that hit flyers: on the menu's tower page and in the building view, and the tip before the first flyers, asked for the way F1 > Flyers > "Show that tip now" does.
		Stops = {
			{ TEXT("tower_page"), 1.5f, [this] { for (const FName T : FGameData::Get().TowerOrder) UProfile::Pretend.Add(T); Me().UnlockEverything(); Menu->Open(EMenu::Towers); }, Is(EMenu::Towers) },
			{ TEXT("start"), 3.f, [this] { Menu->Pick.Towers = { "WaterCannon", "LifeguardPost", "Whirlpool", "LightningTower" }; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("building"), 2.f, [this] { Round->bEndlessHealth = true; Round->Xp += 100000; Press(EKeys::B); }, [this] { return Round->IsBuilding(); } },
			{ TEXT("tip"), 1.5f, [this] { Round->SetBuilding(false); FFlyerFacts::bShowNow = true; }, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: the tip says: %s"), *FFlyerFacts::TipText(*Round)); return !Round->IsBuilding(); } },
			{ TEXT("tip_later"), 2.f, nullptr, nullptr } };
		return;
	}
	if (Name == TEXT("carrier"))
	{
		Stops = {
			{ TEXT("starter"), 1.f, [this] { Menu->Pick.Car = "Buggy"; Menu->StartRound(); }, [this] { return Round->Arms()->Load.WeaponLevel("SquirtGun") == 1 && Round->Car()->GetBoostGain() >= 2.f; } },
			{ TEXT("crowd"), 3.5f, [this]
				{
					Round->StartWave();
					Round->SkipQueue();
					const FRoad& Road = Round->Map().Roads[0];
					const float Along = Road.Length() * .65f;
					const FVector2f Here = Road.At(Along), Toward = Road.At(Along - 80.f) - Here;
					Round->Car()->PlaceAt(FVector(Here.X, Here.Y, Round->Crowd()->GroundHere(Here) + 90.f), FVector(Toward.X, Toward.Y, 0).GetSafeNormal());
					for (int32 i = 0; i < 250; ++i)
						Round->Crowd()->Spawn("Surfer", 0, Along - 105.f + (i / 10) * 2.f, (i % 10 - 4.5f) * 100.f, 1.f, 0.f);
					Round->Crowd()->Spawn("SurferKitchen", 0, Along - 80.f, 0.f, 1.f, 0.f).bChestCarrier = true;
				},
				[this] { return Round->Crowd()->Surfers.ContainsByPredicate([](const FSurfer& S) { return S.bChestCarrier && !S.bDead; }); } },
			{ TEXT("overhead"), 1.5f, [this] { Round->SetBuilding(true); }, [this] { return Round->IsBuilding(); } },
			{ TEXT("prize"), 1.5f, [this]
				{
					Round->SetBuilding(false);
					for (FSurfer& S : Round->Crowd()->Surfers) if (S.bChestCarrier && !S.bDead)
					{
						Round->Crowd()->Hurt(S, S.MaxHealth * 100.f, { INDEX_NONE, "SquirtGun" });
						break;
					}
				}, [this] { return Round->Loot()->Chests().ContainsByPredicate([](const FChest& C) { return C.Stay >= ALootField::CarrierSeconds(); }); } }
		};
		return;
	}
	if (Name == TEXT("firstcards"))
	{
		// A real card choice, followed by a ready Sharknado recipe. No wait for random drops.
		const bool bGold = FParse::Param(FCommandLine::Get(), TEXT("FirstGold"));
		const auto Open = [this, bGold] { ++Round->Loot()->Opened; FNewcomers::OpenedChest(); Round->Loot()->Open(bGold && Round->Loot()->Opened == 1); };
		const auto Pair = [this, Open]
		{
			FLoadout& L = Round->Arms()->Load;
			L.Give("SharkPack", 5); L.Give("TornadoDrift", 5); L.Give("MoreAtOnce", 3);
			L.Clock += FLoadout::WaitForMerge() + 1.;
			Round->Arms()->Refresh(); Open();
		};
		Stops = {
			{ TEXT("new_driver"), 3.f, [this] { FFirstHour::AskedOn = 1; Me().SkipTutorial(); Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Me().BeforeFirstMapResult(); }, false },
			{ TEXT("first_pick"), 2.f, Open, [this, bGold] { return Round->IsPicking() && Round->Loot()->IsGold() == bGold && FNewcomers::FirstPick(*Round); } },
			{ TEXT("take"), 1.6f, Keys({ EKeys::One }), [this] { return !Round->IsPicking(); }, false },
			{ TEXT("first_merge"), 2.f, Pair, [this] { return Round->Loot()->Asks().Contains("Sharknado") && FNewcomers::FirstMerge(*Round) && !FNewcomers::FirstPick(*Round); } },
			{ TEXT("keep_both"), 2.f, Keys({ EKeys::Two }), [this] { return Round->Loot()->Asks().IsEmpty() && !FNewcomers::FirstMerge(*Round); } },
			{ TEXT("after_keep"), 1.6f, Keys({ EKeys::One }), [this] { return !Round->IsPicking(); }, false },
			// Restart clears the recipe cooldown. Only the save's history can keep the tip away now.
			{ TEXT("clean_round"), 1.f, [this] { Round->Restart(); }, [this] { return Me().BeforeFirstMapResult(); }, false },
			{ TEXT("second_merge"), 2.f, Pair, [this] { return Round->Loot()->Asks().Contains("Sharknado") && !FNewcomers::FirstMerge(*Round); } },
			{ TEXT("merged"), 2.f, Keys({ EKeys::Gamepad_FaceButton_Bottom }), [this]
				{
					const FLoadout& L = Round->Arms()->Load;
					return L.WeaponLevel("Sharknado") && !L.WeaponLevel("SharkPack") && !L.WeaponLevel("TornadoDrift") && L.EffectLevel("MoreAtOnce") == 3 && !FNewcomers::FirstMerge(*Round);
				} },
			{ TEXT("next_pick"), 2.f, Keys({ EKeys::Enter }), [this] { return Round->IsPicking() && Round->Loot()->Offers().Num() && !FNewcomers::FirstPick(*Round); } }
		};
		return;
	}
	if (Name == TEXT("cards"))
	{
		// The chest's screen with its two buttons and the small signs, with the keyboard, the mouse and a gamepad: new cards once per wave, one thing out per round,
		// and what both look like once they're used. Then twelve full slots, the longest texts, and the signs switched off.
		const auto Names = [this] { FString Out; for (const FOffer& O : Round->Loot()->Offers()) Out += O.Name.ToString() + TEXT(" "); return Out; };
		const TSharedRef<FString> Was = MakeShared<FString>();
		const auto Click = [this](FName Id) { return TFunction<void()>([this, Id] { Then([this, Id]
		{
			Player->Screens()->MouseMoved(Player->Screens()->TestSpot(Id) * Player->ViewScale());
			for (const EInputEvent E : { IE_Pressed, IE_Released }) Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftMouseButton, E, E == IE_Pressed ? 1.f : 0.f));
		}); }); };
		const auto Changed = [Was, Names] { UE_LOG(LogTemp, Display, TEXT("MENU: cards were %sand are %s"), **Was, *Names()); return *Was != Names(); };
		const auto Loot = [this] { return Round->Loot(); };
		Stops = {
			{ TEXT("start"), 3.f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("open"), 2.2f, [this, Loot] { Round->bEndlessHealth = true; Round->SkipTo(3); Round->StartWave(); FLoadout& L = Round->Arms()->Load; L.Give("SharkPack", 4); L.Give("TornadoDrift", 2); L.Give("MoreAtOnce", 1); Round->Arms()->Refresh(); Loot()->Open(); }, [this, Loot] { return Round->IsPicking() && Loot()->CanRoll() && Loot()->CanThrow(0); } },
			{ TEXT("rolling"), .25f, [this, Was, Names] { *Was = Names(); Press(EKeys::R); }, Changed },
			{ TEXT("rolled"), 1.8f, nullptr, [Loot] { return Loot()->RollsLeft() == 0 && Loot()->Offers().Num() == 3; } },
			{ TEXT("rolled_twice"), .6f, [this, Was, Names] { *Was = Names(); Press(EKeys::R); }, [Changed] { return !Changed(); }, false },
			{ TEXT("which_one"), .7f, Keys({ EKeys::X }), [Loot] { return Loot()->ThrowsLeft() == 1; } },
			{ TEXT("never_mind"), .7f, Keys({ EKeys::RightMouseButton }), [this, Loot, Changed] { return Round->IsPicking() && Loot()->ThrowsLeft() == 1 && !Changed(); } },
			// Esc keeps all three as well, and only a second one opens the menu.
			{ TEXT("which_one_esc"), .7f, Keys({ EKeys::X }), [this, Loot] { return Player->Screens()->IsThrowingLoot() && Loot()->ThrowsLeft() == 1; }, false },
			{ TEXT("esc"), .7f, Keys({ EKeys::Escape }), [this, Loot, Changed] { return Round->IsPicking() && !Player->Screens()->IsThrowingLoot() && !Menu->IsOpen() && Loot()->ThrowsLeft() == 1 && !Changed(); } },
			{ TEXT("esc_menu"), 1.f, Keys({ EKeys::Escape }), [this] { return Menu->IsOpen(); }, false },
			{ TEXT("esc_back"), 1.f, Keys({ EKeys::Escape }), [this, Loot, Changed] { return !Menu->IsOpen() && Round->IsPicking() && !Player->Screens()->IsThrowingLoot() && Loot()->ThrowsLeft() == 1 && !Changed(); }, false },
			{ TEXT("which_one_mouse"), .7f, Click("LootThrow"), [Loot] { return Loot()->ThrowsLeft() == 1; } },
			// A second click on the same place, without moving the mouse, costs nothing.
			{ TEXT("clicked_twice"), .7f, [this] { for (const EInputEvent E : { IE_Pressed, IE_Released }) Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftMouseButton, E, E == IE_Pressed ? 1.f : 0.f)); }, [this, Loot, Changed] { return Round->IsPicking() && Loot()->ThrowsLeft() == 1 && !Changed(); }, false },
			{ TEXT("back_again"), .7f, Keys({ EKeys::RightMouseButton }), [this, Loot, Changed] { return Round->IsPicking() && Loot()->ThrowsLeft() == 1 && !Changed(); }, false },
			{ TEXT("which_one_again"), .7f, Click("LootThrow"), [Loot] { return Loot()->ThrowsLeft() == 1; }, false },
			{ TEXT("flying"), .3f, Click("Loot0"), [Loot, Changed] { return Loot()->ThrowsLeft() == 0 && Changed(); } },
			{ TEXT("thrown"), 1.5f, nullptr, [Loot] { return Loot()->Offers().Num() == 3; } },
			{ TEXT("taken"), 1.8f, Keys({ EKeys::Two }), [this] { return !Round->IsPicking() && !GetWorld()->IsPaused(); }, false },
			{ TEXT("next_chest"), 2.2f, [Loot] { Loot()->Open(true); }, [Loot] { return !Loot()->CanRoll() && !Loot()->CanThrow(0); } },
			{ TEXT("next_taken"), 1.8f, Click("Loot2"), [this] { return !Round->IsPicking(); }, false },
			{ TEXT("next_wave"), 2.2f, [this, Loot] { Round->SkipTo(5); Round->StartWave(); Loot()->Open(); }, [this, Loot] { UE_LOG(LogTemp, Display, TEXT("MENU: wave %d, %d new rolls left, %d to throw out"), Round->Wave(), Loot()->RollsLeft(), Loot()->ThrowsLeft()); return Loot()->RollsLeft() == 1 && Loot()->ThrowsLeft() == 0; }, false },
			// The same with a gamepad. F1 gives the one for the round back.
			{ TEXT("pad"), .6f, [this, Loot] { Loot()->GiveBack(); Press(EKeys::Gamepad_DPad_Right); }, [Loot] { return Loot()->CanThrow(0); } },
			{ TEXT("pad_rolled"), 2.f, [this, Was, Names] { *Was = Names(); Press(EKeys::Gamepad_FaceButton_Left); }, [Loot, Changed] { return Loot()->RollsLeft() == 0 && Changed(); } },
			{ TEXT("pad_which"), .7f, Keys({ EKeys::Gamepad_FaceButton_Top }), [Loot] { return Loot()->ThrowsLeft() == 1; } },
			{ TEXT("pad_no"), .5f, Keys({ EKeys::Gamepad_FaceButton_Right }), [this, Loot] { return Round->IsPicking() && Loot()->ThrowsLeft() == 1; }, false },
			// Down from the cards to the buttons, and A on one of them.
			{ TEXT("pad_button"), .7f, [this] { Player->Screens()->TestFocus("Loot0"); Press(EKeys::Gamepad_DPad_Down); }, nullptr },
			{ TEXT("pad_asks"), .7f, Keys({ EKeys::Gamepad_FaceButton_Bottom }), nullptr },
			{ TEXT("pad_thrown"), 1.6f, [this, Was, Names] { *Was = Names(); Player->Screens()->TestFocus("Loot1"); Press(EKeys::Gamepad_FaceButton_Bottom); }, [this, Loot, Changed] { return Round->IsPicking() && Loot()->ThrowsLeft() == 0 && Changed(); } },
			{ TEXT("pad_taken"), 1.8f, Keys({ EKeys::Gamepad_FaceButton_Bottom }), [this] { return !Round->IsPicking(); }, false },
			{ TEXT("full"), 2.4f, [this, Loot] { FLoadout& L = Round->Arms()->Load; L.Clear(); for (const TCHAR* W : { TEXT("InflatableFlamingo"), TEXT("LightningLink"), TEXT("CoconutMortar"), TEXT("MeteorLanding"), TEXT("SunscreenSlick"), TEXT("FrostExhaust") }) L.Give(W, 4); for (const TCHAR* E : { TEXT("ShowOff"), TEXT("AirTime"), TEXT("GiantMode"), TEXT("BigTank"), TEXT("ChainReaction"), TEXT("SpeedIsPower") }) L.Give(E, 2); Round->Arms()->Refresh(); Loot()->GiveBack(); Loot()->Open(); }, [this] { return Round->IsPicking() && Round->Arms()->Load.IsFull(); } },
			{ TEXT("full_rolled"), 2.f, Keys({ EKeys::R }), [Loot] { return Loot()->RollsLeft() == 0; } },
			{ TEXT("no_signs"), .4f, [] { FCardSigns::bShow = false; }, nullptr },
			{ TEXT("end"), 1.8f, [this] { FCardSigns::bShow = true; Press(EKeys::One); }, [this] { return !Round->IsPicking(); }, false },
			// Nothing left to improve: the three other cards, one of them for the rest of the round, and the pause page that changes it.
			{ TEXT("maxed"), 2.4f, [this, Loot] { FLoadout& L = Round->Arms()->Load; for (const FCarried& C : TArray<FCarried>(L.Weapons)) L.Give(C.Name, 5); for (const FCarried& C : TArray<FCarried>(L.Effects)) L.Give(C.Name, 3); Round->Arms()->Refresh(); Loot()->Open(); if (Loot()->Asks().Num()) Loot()->Answer(NAME_None); }, [Loot] { return Loot()->IsFullChest(); } },
			{ TEXT("maxed_always"), .8f, Keys({ EKeys::R }), [Loot] { return Loot()->IsFullChest(); } },
			{ TEXT("maxed_taken"), 1.6f, Keys({ EKeys::Two }), [this, Loot] { return !Round->IsPicking() && Loot()->Always == EFullPrize::Points; } },
			{ TEXT("maxed_silent"), 1.f, [Loot] { Loot()->Open(); }, [this, Loot] { return !Round->IsPicking() && Loot()->FullOnes >= 2; } },
			{ TEXT("maxed_pause"), 1.f, Keys({ EKeys::Escape }), Is(EMenu::Pause) },
			{ TEXT("maxed_changed"), .6f, [this] { Point("FullChests"); Press(EKeys::Enter); }, [Loot] { return Loot()->Always == EFullPrize::Repair; } },
			{ TEXT("maxed_back"), .6f, Keys({ EKeys::Escape }), [this] { return !Menu->IsOpen(); }, false } };
		return;
	}
	if (Name == TEXT("forsale"))
	{
		// The six older cars as a save without them sees them: the page with the cars, and each of them in the garage.
		Stops = { { TEXT("cars"), 1.5f, [this] { Me().SetPoints(5000); Menu->Open(EMenu::Ride); }, Is(EMenu::Ride) } };
		for (const FName Car : { FName("Motorcycle"), FName("Lawnmower"), FName("BumperCar"), FName("SwanBoat"), FName("Dragster"), FName("StretchLimo") })
			Stops.Add({ Car.ToString() + TEXT("_garage"), 1.4f, [this, Car] { Menu->Pick.Car = Car; Menu->Open(EMenu::Garage); },
				[this, Car] { UE_LOG(LogTemp, Display, TEXT("MENU: %s: %s, the save %s it"), *Car.ToString(), Me().CanUse("Car", Car) ? TEXT("can be driven") : TEXT("can't be driven yet"), Me().Owns("Car", Car) ? TEXT("owns") : TEXT("doesn't own")); return Menu->Current() == EMenu::Garage; } });
		return;
	}
	if (Name == TEXT("sell")) { FillSale(); return; }
	if (Name == TEXT("squares") || Name == TEXT("squarefilm")) { FillSquares(); return; }
	if (Name == TEXT("island") || Name == TEXT("anchors") || Name == TEXT("board") || Name == TEXT("guides") || Name == TEXT("prices") || Name == TEXT("buildrange")) { FillIsland(); return; }
	FillRest();
}

void AMenuTest::FillRest()
{
	const auto Is = [this](EMenu P) { return TFunction<bool()>([this, P] { return Menu->Current() == P; }); };
	const auto Keys = [this](TArray<FKey> K) { return TFunction<void()>([this, K] { for (const FKey& One : K) Press(One); }); };
	const auto Finish = [this](bool bWin, bool bCar = false)
	{
		return TFunction<void()>([this, bWin, bCar]
		{
			if (bWin) { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); }
			else { Round->SkipTo(4); Round->StartWave(); if (bCar) Round->HurtCar(100000.f); else Round->HurtTank(1000000.f, FVector::ZeroVector); }
		});
	};
	if (Name == TEXT("buildview"))
	{
		// Start on any round map. The first pair on the coast can become a Slushie Machine.
		const auto Click = [this](FName Id)
		{
			SRoundScreens* UI = Player->Screens();
			UI->MouseMoved(UI->TestSpot(Id) * Player->ViewScale());
			UI->Click();
		};
		const auto Fits = [this] { return Player->Screens()->TestFraming(); };
		Stops = {
			{ TEXT("start"), 2.f, [this]
			{
				Me().UnlockEverything();
				Menu->Pick.Map = Round->MapName();
				Menu->Pick.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
				Menu->StartRound();
			}, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("overview"), 20.f, [this]
			{
				SRoundScreens::bStartWide = SRoundScreens::bGain = true;
				FMerged::bAnyRound = true;
				Round->Xp = 100000;
				const FName Kinds[] = { "WaterCannon", "Freezer", "GiantFan", "LightningTower", "MaxVolume", "Lighthouse", "Whirlpool" };
				for (int32 I = 0; I < Round->Map().OwnSites && Round->AllTowers().Num() < 25; ++I)
					if (ATowerActor* T = Round->Build(I, Kinds[I % 7]))
					{
						for (int32 N = 0; N < I % 6; ++N) Round->PayUpgrade(*T, 0);
						T->Bar = T->BarSize() * (I % 5) * .19f;
						if (I > 1 && I % 4 == 0) Round->ToggleGoal(*T, 0, 6);
					}
				Round->SetBuilding(true);
				// Put the carrier directly under the first tower's usual tag.
				if (ATowerActor* T = Round->TowerAt(0))
				{
					FSurfer& Carrier = Round->Crowd()->Spawn("SurferKitchen", 0, 20.f, 0.f, 1.f, 0.f);
					Carrier.bChestCarrier = true;
					Carrier.Pos = T->GetActorLocation();
				}
			}, [this, Fits] { return Round->AllTowers().Num() == 25 && Fits(); }, true, true },
			{ TEXT("hover"), .6f, [this] { Player->Screens()->MouseMoved(Player->Screens()->TestSpot("Tower0") * Player->ViewScale()); }, Fits },
			{ TEXT("gain"), 1.5f, [this]
			{
				SRoundScreens* UI = Player->Screens();
				UI->MouseMoved(UI->TestTowerBody("Tower0") * Player->ViewScale());
				UI->Click();
				Then([this] { Player->Screens()->TestFocus("Tier11"); });
			},
				[this, Fits] { return Player->Screens()->IsBoardOpen() && Fits(); } },
			{ TEXT("preview_only"), .3f, [this, Click] { KillsWas = Round->Xp; Click("Tier11"); },
				[this] { return Round->TowerAt(0) && !Round->TowerAt(0)->Tier[1] && Round->Xp == KillsWas && Player->Screens()->TestPreview(1, 1); }, false },
			{ TEXT("bought"), .9f, [this, Click] { KillsWas = FMath::RoundToInt32(Player->PlayerCameraManager->GetCameraLocation().Z); Click("QuickB"); }, [this, Fits] { return Round->TowerAt(0) && Round->TowerAt(0)->Tier[1] == 1 && Fits(); } },
			{ TEXT("goal"), 1.5f, [this]
			{
				if (ATowerActor* T = Round->TowerAt(0)) T->Bar = 17.f;
				SRoundScreens* UI = Player->Screens();
				UI->MouseMoved(UI->TestSpot("Tier15") * Player->ViewScale());
				// Before the next paint. The tile under the mouse wins over the previously highlighted one.
				UI->Press(EKeys::RightMouseButton);
			}, [this]
			{
				const ATowerActor* T = Round->TowerAt(0);
				return T && T->Goals[1] == 5 && T->Tier[1] == 1 && Player->Screens()->TestFraming(72.8f)
					&& FMath::Abs(Player->PlayerCameraManager->GetCameraLocation().Z - KillsWas) < 10.;
			} },
			{ TEXT("back"), 1.5f, [this]
			{
				Player->Screens()->MouseMoved(FVector2f(2, 2));
				Player->Screens()->Press(EKeys::RightMouseButton);
			}, [this, Fits] { return Player->Screens()->IsMapOpen() && Round->TowerAt(0) && Round->TowerAt(0)->HasGoal() && Fits(); } },
			{ TEXT("goal_tag"), .6f, [this] { Player->Screens()->MouseMoved(Player->Screens()->TestSpot("Tower0") * Player->ViewScale()); }, Fits },
			{ TEXT("goal_again"), 1.5f, [Click] { Click("Tower0"); }, [this] { return Player->Screens()->IsBoardOpen() && Player->Screens()->TestFraming(72.8f); } },
			{ TEXT("goal_removed"), .5f, [this]
			{
				SRoundScreens* UI = Player->Screens();
				UI->MouseMoved(UI->TestSpot("Tier15") * Player->ViewScale());
				UI->Press(EKeys::RightMouseButton);
			}, [this] { return Player->Screens()->IsBoardOpen() && Round->TowerAt(0) && !Round->TowerAt(0)->HasGoal(); } },
			{ TEXT("map_again"), 1.5f, Keys({ EKeys::Escape }), [this, Fits] { return Player->Screens()->IsMapOpen() && Fits(); } },
			{ TEXT("near"), 1.5f, [this] { Player->Screens()->ZoomBy(.05f); }, nullptr },
			{ TEXT("fullring"), 1.8f, [this] { Player->Screens()->Select(Round->TowerAt(0), 1); Player->Screens()->TestFocus("Tier15"); },
				[this, Fits] { return Player->Screens()->IsBoardOpen() && Fits(); } },
			{ TEXT("wide"), 1.8f, [this] { Player->Screens()->Press(EKeys::Escape); Player->Screens()->ZoomBy(100.f); }, Fits } };
		if (Round->MapName() == "Coast")
		{
			Stops.Add({ TEXT("place"), 1.f, [this, Click] { Click("CardWaterCannon"); Then([Click] { Click("Pad27"); }); },
				[this, Fits] { return Round->TowerAt(27) && Round->TowerAt(27)->Info->Name == "WaterCannon" && Fits(); } });
			Stops.Add({ TEXT("free_ground"), 1.f, [this, Click]
			{
				Click("CardWaterCannon");
				Then([this]
				{
					// Look for open land away from the 26 towers. Send the projected point through the real pointer ray.
					for (int32 Y = -100; Y <= 300; Y += 12) for (int32 X = -240; X <= 240; X += 12)
					{
						const FBuildSpot Spot = FBuildRules::Check(*Round, ToGame(X, Y), "WaterCannon");
						FVector2D Pixel;
						if (!Spot.bOk || Spot.Square != INDEX_NONE || !Player->ProjectWorldLocationToScreen(Spot.Where, Pixel)) continue;
						// On an ultrawide screen the first buildable point may project under the tray.
						// Pick exposed land, not another card or a special square. Still make just one click.
						const FVector2f Point = FVector2f(Pixel) / Player->ViewScale();
						if (Point.X < 40 || Point.X > Menu->W - 40 || Point.Y < 200 || Point.Y > 820) continue;
						bool bNearPad = false;
						for (int32 I = 0; I < Round->Map().OwnSites; ++I)
						{
							const FVector2f PadAt = Player->Screens()->TestSpot(FName(*FString::Printf(TEXT("Pad%d"), I)));
							if (PadAt.X > 0 && FVector2f::Distance(Point, PadAt) < 56.f) { bNearPad = true; break; }
						}
						if (bNearPad) continue;
						Player->Screens()->MouseMoved(FVector2f(Pixel));
						if (!Player->Screens()->CardUnderMouse().IsNone()) continue;
						Player->Screens()->Click();
						return; // one click, with no retry on a miss
					}
				});
			}, [this, Fits] { return Round->AllTowers().Num() == 27 && Round->AllTowers().Last()->Site->bAdded && Fits(); } });
			Stops.Add({ TEXT("repair"), 1.5f, [this, Click] { if (ATowerActor* T = Round->TowerAt(27)) T->HurtTower(1.e6f); Then([Click] { Click("Tower27"); }); },
				[this, Fits]
				{
					const SRoundScreens* UI = Player->Screens();
					const FVector2f Fix = UI->TestSpot("Fix"), Undo = UI->TestSpot("Undo");
					return UI->IsBoardOpen() && Round->TowerAt(27) && Round->TowerAt(27)->IsBroken() && Fits()
						&& Undo.Y > 0 && Undo.Y + 22 < 129 && Fix.Y > 0 && Fix.Y + 24 < UI->TestSpot("Tier1").Y;
				} });
			Stops.Add({ TEXT("fixed"), 1.5f, [this, Click] { Click("Fix"); Then([this] { Player->Screens()->Press(EKeys::Escape); }); },
				[this, Fits] { return Player->Screens()->IsMapOpen() && Round->TowerAt(27) && !Round->TowerAt(27)->IsBroken() && Fits(); } });
			Stops.Add({ TEXT("merge"), 1.5f, [this, Click]
			{
				for (int32 I : { 0, 1 }) if (ATowerActor* T = Round->TowerAt(I)) while (T->Tier[0] < 6 && Round->PayUpgrade(*T, 0)) {}
				Then([Click] { Click("Tower0"); });
			}, [this, Fits] { return Player->Screens()->IsBoardOpen() && Player->Screens()->TestSpot("Merge").X > 0 && Fits(); } });
			Stops.Add({ TEXT("merged"), 1.5f, [Click] { Click("Merge"); }, [this] { return Round->TowerAt(0) && MergedTowers::Whole(*Round, *Round->TowerAt(0)); } });
		}
		return;
	}
	if (Name == TEXT("pathlines"))
	{
		// The line under each upgrade path's name (data/path_lines.csv): the upgrade view of the Lighthouse and of Max Volume, whose line is the longest,
		// each with its first and its second path chosen, and the first of them once more with the lines switched off. -PathTowers=Lighthouse+MaxVolume+GiantFan picks others.
		FString Asked = TEXT("Lighthouse+MaxVolume"); FParse::Value(FCommandLine::Get(), TEXT("PathTowers="), Asked);
		TArray<FString> Kinds; Asked.ParseIntoArray(Kinds, TEXT("+"));
		const TSharedRef<TArray<TWeakObjectPtr<ATowerActor>>> Built = MakeShared<TArray<TWeakObjectPtr<ATowerActor>>>();
		const auto Shows = [this, Built](int32 Which, int32 Path, bool bLines)
		{
			return TFunction<void()>([this, Built, Which, Path, bLines]
			{
				FPathLines::bOn = bLines; Round->SetBuilding(true);
				if (ATowerActor* T = Built->IsValidIndex(Which) ? (*Built)[Which].Get() : nullptr)
				{
					Player->Screens()->Select(T, Path);
					UE_LOG(LogTemp, Display, TEXT("MENU: %s, path %s, lines %s: \"%s\""), *T->Info->Name.ToString(), *T->Info->Paths[Path].ToString(), bLines ? TEXT("on") : TEXT("off"), *FPathLines::Of(T->Info->Name, T->Info->Paths[Path]));
				}
			});
		};
		Stops = {
			{ TEXT("start"), 2.f, [this, Kinds]
				{
					for (const FName T : FGameData::Get().TowerOrder) UProfile::Pretend.Add(T);
					Me().UnlockEverything();
					const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->Pick.Towers.Reset();
					for (const FString& K : Kinds) Menu->Pick.Towers.Add(FName(*K));
					Menu->StartRound();
				}, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("built"), 1.5f, [this, Kinds, Built]
				{
					Round->bEndlessHealth = true; Round->Xp += 100000;
					for (const FString& K : Kinds)
						for (int32 i = 0; i < Round->Map().Sites.Num(); ++i)
							if (ATowerActor* T = !Round->TowerAt(i) && Round->Fits(i, FName(*K)) ? Round->Build(i, FName(*K)) : nullptr) { Built->Add(T); break; }
				}, [Built, Kinds] { return Built->Num() == Kinds.Num(); }, false } };
		for (int32 i = 0; i < Kinds.Num(); ++i) for (int32 Path = 0; Path < 2; ++Path)
			Stops.Add({ Kinds[i] + (Path ? TEXT("_second_path") : TEXT("_first_path")), 1.2f, Shows(i, Path, true), [this] { return Round->IsBuilding(); } });
		Stops.Add({ Kinds[0] + TEXT("_without_lines"), 1.2f, Shows(0, 0, false), [this] { return Round->IsBuilding(); } });
		Stops.Add({ TEXT("lines_back"), .3f, [] { FPathLines::bOn = true; }, nullptr, false });
		return;
	}
	if (Name == TEXT("paidonce") || Name == TEXT("paidendless") || Name == TEXT("bought") || Name == TEXT("paidcheck"))
	{
		// What the profile holds right after something was paid or bought, for a game that is killed a moment later. All of them need -ProfileDir.
		//   -MenuTest=paidonce     loses a round in its first wave: the garage points before and after it was paid
		//   -MenuTest=paidendless  wins the map the quick way, clears one extra wave and loses the endless round: the same for the extra waves
		//   -MenuTest=bought       buys the first garage part of the picked car that the points are enough for
		//   -MenuTest=paidcheck    in a new start on the same folder: what is there now, and whether a round waits to be continued
		const auto Says = [this](const TCHAR* When)
		{
			const FName Car = Me().Loadout().Car; FString Levels;
			for (const FName Part : UProfile::Parts()) Levels += FString::Printf(TEXT("%s%d"), Levels.IsEmpty() ? TEXT("") : TEXT("/"), Me().Level(Car, Part));
			UE_LOG(LogTemp, Display, TEXT("MENU: %s: %d garage points, %d rounds played, a round waits: %s, %s at %s"), When, Me().Points(), Me().Rounds(), FRoundSave::Get().Has(Me()) ? TEXT("yes") : TEXT("no"), *Car.ToString(), *Levels);
		};
		// Long enough for a slow disk to finish everything that is waiting, before the test ends and the game closes.
		const FStop Lasts{ TEXT("rest"), 14.f, nullptr, nullptr, false };
		if (Name == TEXT("paidcheck")) { Stops = { { TEXT("title"), 2.f, nullptr, [Says] { Says(TEXT("after the new start")); return true; }, false } }; return; }
		Stops = { { TEXT("before"), 1.f, nullptr, [Says] { Says(TEXT("before")); return true; }, false } };
		if (Name == TEXT("bought"))
		{
			Stops.Add({ TEXT("buy"), .5f, [this, Says]
				{
					const FName Car = Me().Loadout().Car; FName Got;
					for (const FName Part : UProfile::Parts()) if (Got.IsNone() && Me().Buy(Car, Part)) Got = Part;
					UE_LOG(LogTemp, Display, TEXT("MENU: bought for the %s: %s"), *Car.ToString(), Got.IsNone() ? TEXT("nothing, no part it has the points for") : *Got.ToString());
					Says(TEXT("it is paid"));
				}, nullptr, false });
			Stops.Add(Lasts);
			return;
		}
		Stops.Add({ TEXT("start"), 3.f, [this] { const FName Map = Round->MapName(); Me().Unlock("Map", Map); Menu->Pick.Map = Map; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false });
		if (Name == TEXT("paidendless"))
		{
			Stops.Add({ TEXT("to_endless"), 5.f, [this] { Round->bEndlessHealth = true; Menu->SkipToEndless(); }, [this, Says] { Says(TEXT("the win is paid, the endless part begins")); return Round->IsEndless(); }, false });
			Stops.Add({ TEXT("extra_wave"), 30.f, [this] { Round->StartWave(); Round->SkipQueue(); Then([this] { Round->Crowd()->Clear(); }); }, [this] { return Round->ExtraCleared() >= 1; }, false, true });
		}
		Stops.Add({ TEXT("wave"), 4.f, [this] { Round->bEndlessHealth = false; Round->StartWave(); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false });
		Stops.Add({ TEXT("tank_falls"), .2f, [this] { Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Round->GetPhase() == ERoundPhase::Lost; }, false });
		Stops.Add({ TEXT("paid"), 60.f, nullptr, [this, Says] { if (Menu->Current() != EMenu::Result && Menu->Current() != EMenu::Meet) return false; Says(TEXT("it is paid")); return true; }, false, true });
		Stops.Add(Lasts);
		return;
	}
	if (Name == TEXT("carlook"))
	{
		// Each car from behind with its full model and with the lighter one: as the player's own camera sees it, and from 15 and 30 m, where a rival is. -LookCars=Buggy+StretchLimo
		FString Asked = TEXT("Buggy"); FParse::Value(FCommandLine::Get(), TEXT("LookCars="), Asked);
		TArray<FString> Cars; Asked.ParseIntoArray(Cars, TEXT("+"));
		// 0 is the player's own camera. Otherwise one that many metres behind the car, a little above it, with the same angle of view.
		const auto From = [this](float Metres)
		{
			ABuggyPawn* Car = Round->Car();
			if (Metres <= 0.f) { Player->SetViewTarget(Car); Player->Watch.Reset(); return; }
			const float Wide = Player->PlayerCameraManager ? Player->PlayerCameraManager->GetFOVAngle() : 90.f;
			if (!Eye) { Eye = GetWorld()->SpawnActor<ACameraActor>(); Eye->GetCameraComponent()->SetConstraintAspectRatio(false); }
			Eye->GetCameraComponent()->SetFieldOfView(Wide);
			const FVector Middle = Car->GetActorLocation() + FVector(0, 0, 90), At = Middle - Car->GetActorForwardVector() * Metres * 100. + FVector(0, 0, Metres * 28.);
			Eye->SetActorLocationAndRotation(At, (Middle - At).Rotation());
			Player->SetViewTarget(Eye);
			Player->Watch = Eye->GetActorTransform();
		};
		Stops = { { TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false } };
		for (const FString& One : Cars)
			for (const float Metres : { 0.f, 15.f, 30.f })
				for (const int32 Full : { 1, 0 })
					Stops.Add({ FString::Printf(TEXT("%s_%s_%s"), *One, Metres <= 0.f ? TEXT("own_camera") : *FString::Printf(TEXT("%.0fm"), Metres), Full ? TEXT("full") : TEXT("lighter")), Metres <= 0.f && Full ? 3.f : 1.2f,
						[this, From, Car = FName(*One), Metres, Full]
						{
							if (Round->Car()->Model().Name != Car) { Round->Car()->DriveThis(Car); Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput(); }
							FOnePaint::SetOnlyCar(Full);
							From(Metres);
						}, [this, Car = FName(*One)] { return Round->Car()->Model().Name == Car; } });
		Stops.Add({ TEXT("back"), .3f, [From] { FOnePaint::SetOnlyCar(0); From(0.f); }, nullptr, false });
		return;
	}
	if (Name == TEXT("nonstop"))
	{
		// Waves that come by themselves, the sign that counts down, and Dustin from landing to flying off.
		const auto Dustin = [this]() -> FDustin* { ASurprises* S = ASurprises::Of(Round); return S ? &S->Dustin : nullptr; };
		const auto Straight = [this](float Throttle) { Round->Car()->bAutoDrive = true; Round->Car()->AutoInput = FBuggyInput(); Round->Car()->AutoInput.Throttle = Throttle; };
		const auto Counts = [this] { return FNonstop::Runs(*Round) && Round->CanStartWave() && Round->Nonstop.Left() > 0.f; };
		const auto Fights = [this] { return Round->GetPhase() == ERoundPhase::Fighting; };
		Stops = {
			{ TEXT("towers_locked"), 1.6f, [this] { FNonstop::bByHand = false; Menu->Open(EMenu::Towers); }, Is(EMenu::Towers) },
			{ TEXT("towers_new"), 1.f, [this] { for (const FName T : FGameData::Get().TowerOrder) UProfile::Pretend.Add(T); Menu->Pick.Towers = { "HermitCrab", "ShirtCannon", "Signpost" }; }, Is(EMenu::Towers) },
			{ TEXT("towers"), 1.f, [this] { Menu->Pick.Towers = { "MaxVolume", "UrchinNursery", "Signpost", "Bank" }; }, Is(EMenu::Towers) },
			{ TEXT("start"), 3.f, [this] { Menu->StartRound(); }, Counts },
			{ TEXT("build"), 2.f, [this] { Round->bEndlessHealth = true; Press(EKeys::B); Then([this] { ChestTime = Round->Nonstop.Left(); }); }, [this] { return Round->IsBuilding(); } } };
		Stops.Append({
			// Building stops the countdown.
			{ TEXT("clock_stood"), .3f, [this] { Then([this] { Round->SetBuilding(false); }); }, [this] { return !Round->IsBuilding() && FMath::Abs(Round->Nonstop.Left() - ChestTime) < 1.f; }, false },
			{ TEXT("last_seconds"), 25.f, nullptr, [this] { return Round->Nonstop.Left() < 1.f; }, true, true },
			{ TEXT("late_build"), .5f, [this] { Round->SetBuilding(true); }, [this] { return Round->IsBuilding(); }, false },
			{ TEXT("time_to_drive"), .3f, [this] { Round->SetBuilding(false); }, [this, Counts] { return Counts() && Round->Nonstop.Left() > 2.f; } },
			{ TEXT("wave_1"), 5.f, nullptr, Fights, true, true },
			{ TEXT("wave_1_later"), 2.5f, nullptr, Fights },
			{ TEXT("dustin_falls"), .35f, [this, Dustin] { FDustin::Scatter(*Round, 100); if (FDustin* D = Dustin()) D->PutAhead(*Round); }, [Dustin] { return Dustin() && Dustin()->IsWaiting(); } },
			{ TEXT("dustin_lands"), .7f, nullptr, [Dustin] { return Dustin() && Dustin()->IsWaiting(); } },
			{ TEXT("dustin_waits"), 2.f, nullptr, [Dustin] { return Dustin() && Dustin()->IsWaiting(); } },
			{ TEXT("dustin_touched"), 8.f, [Straight] { Straight(.6f); }, [Dustin] { return Dustin() && Dustin()->IsSucking(); }, true, true },
			{ TEXT("dustin_sucks"), 1.f, [Straight] { Straight(.25f); }, [Dustin] { return Dustin() && Dustin()->IsSucking(); } },
			{ TEXT("dustin_sucks_later"), 1.2f, nullptr, [Dustin] { return Dustin() && Dustin()->IsSucking(); } } });
		for (int32 i = 1; i <= 5; ++i) Stops.Add({ FString::Printf(TEXT("dustin_leaves_%d"), i), .6f, nullptr, nullptr });
		Stops.Append({
			{ TEXT("wave_done"), 6.f, [this, Straight] { Straight(0.f); Round->SkipQueue(); Then([this] { Round->Crowd()->Clear(); }); }, Counts, true, true },
			{ TEXT("sign_next"), 2.2f, nullptr, Counts },
			{ TEXT("wave_2"), 8.f, nullptr, [this, Fights] { return Fights() && Round->Wave() == 2; }, true, true } });
		return;
	}
	if (Name == TEXT("finale"))
	{
		// The giant dam's last wave and both endings, with a picture every few seconds. Start it on the dam: /Game/Maps/Dam -MenuTest=finale
		const auto Dam = [this] { return ADamFinale::Get(GetWorld()); };
		const auto Say = [Dam](const TCHAR* What, TFunction<bool(ADamFinale&)> Good)
		{
			return TFunction<bool()>([Dam, What, Good] { ADamFinale* F = Dam(); UE_LOG(LogTemp, Display, TEXT("MENU: %s: %s"), What, F ? *F->Where() : TEXT("no finale here")); return F && Good(*F); });
		};
		const auto Watch = [this, Say](const TCHAR* What, int32 Count, float Every, TFunction<bool(ADamFinale&)> Good) { for (int32 i = 1; i <= Count; ++i) Stops.Add({ FString::Printf(TEXT("%s_%02d"), What, i), Every, nullptr, Say(What, Good) }); };
		const auto Any = [](ADamFinale&) { return true; };
		// A driver won on the way would come first on every screen after the round, so they count as met.
		const auto Known = [this] { while (Me().NewDrivers().Num()) Me().Met(Me().NewDrivers()[0]); };
		Stops.Add({ TEXT("start"), 3.f, [this] { ARoundGame::Mode = "Normal"; /* the short test list has no king in its last wave */ Me().Unlock("Map", "Dam"); Menu->Pick.Map = "Dam"; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this, Dam] { return Dam() && !Menu->IsOpen() && Round->HasSetup() && Round->MapName() == "Dam"; } });
		// With -FinaleLose only his victory: a round that is lost right away. Pictures of him, and of the dam from below before his postcard comes.
		if (FParse::Param(FCommandLine::Get(), TEXT("FinaleLose")))
		{
			const auto After = [Say](float Second) { return Say(TEXT("he wins"), [Second](ADamFinale& F) { return F.Act() == EFinaleAct::Lose && !F.ShowsCard() && F.EndSeconds() > Second; }); };
			Stops.Add({ TEXT("lose"), .1f, [Dam] { if (Dam()) Dam()->TryLose(0.f); }, nullptr, false });
			for (const float Second : { 3.5f, 7.7f, 8.5f }) Stops.Add({ FString::Printf(TEXT("lose_%.0f"), Second * 10.f), 60.f, nullptr, After(Second), true, true });
			Stops.Add({ TEXT("his_card"), 60.f, Known, Say(TEXT("his postcard"), [](ADamFinale& F) { return F.ShowsCard(); }), true, true });
			return;
		}
		Stops.Add({ TEXT("fall"), 1.f, [this, Dam] { Round->bEndlessHealth = true; if (Dam()) Dam()->TryFall(3); }, nullptr, false });
		Watch(TEXT("fall"), 4, 4.f, Any);
		Stops.Add({ TEXT("last"), 1.f, [Dam] { if (Dam()) Dam()->TryLastWave(); }, nullptr, false });
		Watch(TEXT("king"), 8, 3.f, Any);
		Stops.Add({ TEXT("dry"), 2.f, nullptr, Say(TEXT("the lake is empty"), [](ADamFinale& F) { return F.LakeMetres() < 0.f; }) });
		// With -FinaleHard the king is beaten while a chest is being picked, and afterwards a round is lost in the middle of the last wave.
		const bool bHard = FParse::Param(FCommandLine::Get(), TEXT("FinaleHard"));
		Stops.Add({ TEXT("win"), .5f, [this, Dam, bHard]
			{
				if (bHard) { Round->Loot()->Open(); UE_LOG(LogTemp, Display, TEXT("MENU: a chest is being picked: %s"), Round->IsPicking() ? TEXT("yes") : TEXT("no")); }
				if (Dam()) Dam()->TryWin(0.f);
			}, Say(TEXT("the ending begins"), [](ADamFinale& F) { return F.Act() == EFinaleAct::Win; }) });
		Watch(TEXT("win"), 15, 3.f, Any);
		Stops.Add({ TEXT("card"), 60.f, nullptr, Say(TEXT("the postcard"), [](ADamFinale& F) { return F.ShowsCard(); }), true, true });
		Stops.Add({ TEXT("results"), 30.f, nullptr, [Dam] { return Dam() && Dam()->ResultSeconds() > 2.f; }, true, true });
		Stops.Add({ TEXT("garage"), 2.f, [Dam, Known] { Known(); if (Dam()) Dam()->Press(1); }, Is(EMenu::Garage) });
		Stops.Add({ TEXT("again"), 3.f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false });
		Stops.Add({ TEXT("lose"), .5f, [Dam] { if (Dam()) Dam()->TryLose(0.f); }, Say(TEXT("he wins"), [](ADamFinale& F) { return F.Act() == EFinaleAct::Lose; }) });
		Watch(TEXT("lose"), 4, 2.f, Any); // his postcard is there from second 9 to 15, so the next step has to be waiting by then
		Stops.Add({ TEXT("his_card"), 40.f, Known, Say(TEXT("his postcard"), [](ADamFinale& F) { return F.ShowsCard(); }), true, true });
		Stops.Add({ TEXT("lost"), 40.f, nullptr, Is(EMenu::Result), true, true });
		if (bHard)
		{
			Stops.Add({ TEXT("hard_again"), 3.f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false });
			Stops.Add({ TEXT("hard_fall"), 1.f, [this, Dam] { Round->bEndlessHealth = true; if (Dam()) Dam()->TryFall(3); }, nullptr, false });
			Watch(TEXT("hard_fall"), 2, 4.f, Any);
			Stops.Add({ TEXT("hard_last"), 1.f, [Dam] { if (Dam()) Dam()->TryLastWave(); }, nullptr, false });
			Watch(TEXT("hard_king"), 3, 3.f, Any);
			Stops.Add({ TEXT("hard_tank_falls"), .5f, [this] { Round->bEndlessHealth = false; Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Round->IsOver(); } });
			Watch(TEXT("hard_lost"), 6, 2.f, Any);
			Stops.Add({ TEXT("hard_result"), 60.f, nullptr, Is(EMenu::Result), true, true });
		}
		return;
	}
	if (Name == TEXT("travel"))
	{
		// From Sunbreak Cay to Redwater and into a round there, without anybody pressing a key. The new level starts this test again, on the other side.
		const auto Here = [this] { return ADriveMap::NameOf(GetWorld()); };
		if (Here() == "Coast") Stops = {
			{ TEXT("map"), 1.2f, [this] { Me().Unlock("Map", "Redwater"); Menu->ShowMap("Redwater"); Menu->Open(EMenu::Map); }, [this] { return Me().CanUse("Map", "Redwater") && Menu->ShownMap == 1; } },
			{ TEXT("under_water"), .6f, [this] { Menu->Next(); Then([this] { Menu->Pick.Difficulty = "Easy"; Menu->Pick.Driver = "NanaNitro"; Menu->StartRound(); }); }, [this] { return Menu->LeaveTo == "Redwater" && Menu->Washed() > .9f; } },
			{ TEXT("too_long"), 30.f, [] {}, [] { return false; } } };
		else Stops = {
			// As soon as the loading screen has gone. On a slow computer the first pictures behind it take seconds.
			{ TEXT("arrived"), 12.f, [] {}, [this, Here] { return Here() == "Redwater" && Round->MapName() == "Redwater" && !Menu->IsOpen() && Menu->Washed() == 0.f && Round->HasSetup() && Round->DifficultyName() == "Easy" && Round->CanStartWave(); }, true, true },
			{ TEXT("wave"), 6.f, [this] { Press(EKeys::Enter); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting && Round->Crowd()->Alive() > 0; } },
			{ TEXT("won"), 6.f, [this] { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return (Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet) && Me().HasWon("Redwater", "Easy") && !Me().HasWon("Coast", "Easy"); } },
			{ TEXT("title"), 1.f, [this] { Menu->Open(EMenu::Title); }, [this] { return Menu->Pick.Map == "Redwater"; } } };
		return;
	}
	if (Name == TEXT("slopes"))
	{
		// Towers on steep ground, what stands under them, and people who walk around them.
		const auto Steepest = [this](FName Type)
		{
			FBuildSpot Best;
			for (int32 X = -120; X <= 120; X += 4) for (int32 Y = -120; Y <= 120; Y += 4) if (const FBuildSpot S = FBuildRules::Check(*Round, Round->Map().Tank + FVector2f(X, Y) * 100.f, Type); S.bOk && S.Base > Best.Base) Best = S;
			return Best;
		};
		// The car stands downhill and looks at it. That's where most of the base is above the ground.
		const auto LookUp = [this](const FVector& At, float Metres)
		{
			const FWalkGrid& Grid = Round->Crowd()->Grid;
			FVector2f Best = FVector2f::ZeroVector; float Low = MAX_flt;
			for (int32 k = 0; k < 24; ++k) if (const FVector2f P = FVector2f(FVector2D(At)) + FVector2f(FMath::Cos(k * PI / 12.f), FMath::Sin(k * PI / 12.f)) * Metres * 100.f; Grid.CanWalk(P) && Grid.HeightAt(P) < Low) { Low = Grid.HeightAt(P); Best = P; }
			if (Low < MAX_flt) Round->Car()->PlaceAt(FVector(Best.X, Best.Y, Low + 90.), FVector(At.X - Best.X, At.Y - Best.Y, 0).GetSafeNormal());
		};
		const auto Newest = [this]() -> const ATowerActor* { return Round->AllTowers().Num() ? Round->AllTowers().Last() : nullptr; };
		const auto Merged = [this]() -> const ATowerActor* { for (const ATowerActor* T : Round->AllTowers()) if (T && MergedTowers::IsMerged(*T)) return T; return nullptr; };
		// How far the lowest part of what it stands on is below its feet, in metres, and whether that's a model of its own
		const auto Under = [](const ATowerActor* T, bool& bModel)
		{
			float Deep = 0.f; bModel = false;
			// The bases are drawn in shared groups, see ATowerActor::SyncBaseVisual. Then the tower's own one is there but hidden.
			if (T) for (const UActorComponent* C : T->GetComponents()) if (const UStaticMeshComponent* M = Cast<UStaticMeshComponent>(C); M && M->GetStaticMesh() && (M->IsVisible() || M->GetStaticMesh()->GetName().StartsWith(TEXT("TowerBase_"))))
			{
				const FString Mesh = M->GetStaticMesh()->GetName();
				if (!Mesh.StartsWith(TEXT("TowerBase_")) && Mesh != TEXT("Cube")) continue;
				bModel = Mesh.StartsWith(TEXT("TowerBase_"));
				Deep = FMath::Max(Deep, float(T->GetActorLocation().Z - M->Bounds.GetBox().Min.Z) / 100.f);
			}
			return Deep;
		};
		// A hundred people outside of the ring of towers, on their way to the tank. Counts how often one of them is inside a base.
		const auto Walk = [this](bool bAround)
		{
			ACrowd::bAroundTowers = bAround;
			Round->Crowd()->Clear(); Round->LandSurfers(100);
			const FWalkGrid& Grid = Round->Crowd()->Grid; int32 k = 0;
			for (FSurfer& S : Round->Crowd()->Surfers) for (int32 Try = 0; Try < 40; ++Try, ++k)
			{
				const FVector2f P = Round->Map().Tank + FVector2f(FMath::Cos(k * 2.4f), FMath::Sin(k * 2.4f)) * (8800.f + k % 7 * 200.f);
				if (!Grid.CanWalk(P) || Grid.Left(P) <= 0.f) continue;
				S.Pos = FVector(P.X, P.Y, Grid.HeightAt(P)); S.bFree = true; S.LeaveAt = 0.f; S.Gate = INDEX_NONE; S.Mood = ESurferMood::Roam; S.StuckAt = P; S.StuckTime = 0.f; S.Health = S.MaxHealth = 1e6f;
				++k; break;
			}
			KillsWas = 0; Left2 = 0.f;
			TSharedRef<FTimerHandle> T = MakeShared<FTimerHandle>(); TSharedRef<int32> Looks = MakeShared<int32>(0);
			GetWorld()->GetTimerManager().SetTimer(*T, [this, T, Looks]
			{
				for (const FSurfer& S : Round->Crowd()->Surfers)
				{
					if (S.bDead || S.Mood != ESurferMood::Roam) continue;
					Left2 += 1.f;
					for (const ATowerActor* W : Round->AllTowers()) if (W && !MergedTowers::IsMerged(*W) && FVector2f::Distance(S.Flat(), FVector2f(FVector2D(W->GetActorLocation()))) < 420.f) { ++KillsWas; break; }
				}
				if (++*Looks >= 80) GetWorld()->GetTimerManager().ClearTimer(*T);
			}, .2f, true);
		};
		Stops = {
			{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); Round->Xp = 100000; }, [this] { return !Menu->IsOpen() && FBuildRules::Knows(*Round); }, false },
			{ TEXT("points"), 1.f, [this, Steepest] { Round->Xp = 100000; Round->SetBuilding(true); const FBuildSpot S = Steepest("Freezer"); ChestTime = S.Base / 100.f; Player->Screens()->TestPick("Freezer", FVector2f(FVector2D(S.Where))); Player->Screens()->ZoomBy(.35f); }, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: the steepest place needs a base of %.1f m"), ChestTime); return Round->IsBuilding() && ChestTime > 2.6f && ChestTime < 5.3f; } },
			{ TEXT("built"), 1.f, [this, Steepest, Newest] { if (const FBuildSpot S = Steepest("Freezer"); S.bOk) Round->BuildAt(S, "Freezer"); if (const ATowerActor* T = Newest()) Player->Screens()->TestPick(NAME_None, FVector2f(FVector2D(T->GetActorLocation()))); }, [this, Under, Newest]
			{
				bool bModel = false; const float Deep = Under(Newest(), bModel);
				UE_LOG(LogTemp, Display, TEXT("MENU: it stands on %s, %.1f m deep"), bModel ? TEXT("this map's base") : TEXT("a plain block"), Deep);
				return Newest() && Newest()->Info->Name == "Freezer" && Deep >= ChestTime;
			} },
			{ TEXT("from_below"), 2.f, [this, LookUp, Newest] { Round->SetBuilding(false); if (const ATowerActor* T = Newest()) LookUp(T->GetActorLocation(), 24.f); }, [this] { return !Round->IsBuilding(); } },
			{ TEXT("merged"), 2.5f, [this, LookUp, Merged] { UE_LOG(LogTemp, Display, TEXT("MENU: %s"), *FRoundSave::Tricky(*Round)); if (const ATowerActor* T = Merged()) LookUp(T->GetActorLocation(), 34.f); }, [this, Merged, Under]
			{
				bool bModel = false; const ATowerActor* T = Merged(); const float Deep = Under(T, bModel);
				UE_LOG(LogTemp, Display, TEXT("MENU: %s stands on %s, %.1f m deep"), T ? *T->Info->Name.ToString() : TEXT("nothing merged"), bModel ? TEXT("a wide base") : TEXT("a plain block"), Deep);
				return T && Deep > 1.f;
			} },
			{ TEXT("merged_side"), 1.5f, [this, Merged] { if (const ATowerActor* T = Merged()) { const FVector Side = T->GetActorForwardVector().GetSafeNormal2D(), P = T->GetActorLocation() + Side * 3800.; Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->Grid.HeightAt(FVector2f(P.X, P.Y)) + 90.), -Side); } } },
			// All of it, without the signs in front: from below and from the hill.
			{ TEXT("merged_whole"), 1.5f, [this, Merged] { if (const ATowerActor* T = Merged()) { Player->Screens()->SetVisibility(EVisibility::Hidden); const FVector Mid = T->GetActorLocation() + FVector(0, 0, 500), From = T->GetActorLocation() + FRotator(0, T->GetActorRotation().Yaw + 60.f, 0).Vector() * 5200. + FVector(0, 0, 900); Player->Watch = FTransform((Mid - From).Rotation(), From); } }, [Merged] { return Merged() != nullptr; } },
			{ TEXT("merged_behind"), 1.5f, [this, Merged] { if (const ATowerActor* T = Merged()) { const FVector Mid = T->GetActorLocation() + FVector(0, 0, 500), From = T->GetActorLocation() + FRotator(0, T->GetActorRotation().Yaw - 120.f, 0).Vector() * 5200. + FVector(0, 0, 900); Player->Watch = FTransform((Mid - From).Rotation(), From); } }, [Merged] { return Merged() != nullptr; } },
			{ TEXT("signs_back"), .3f, [this] { Player->Watch.Reset(); Player->Screens()->SetVisibility(EVisibility::HitTestInvisible); }, nullptr, false },
			// A ring of towers that do nothing, and people who have to get past it. First around them, then straight through as before.
			{ TEXT("walk_around"), 17.5f, [this, Walk]
			{
				Round->Xp = 100000; Round->bEndlessHealth = true;
				for (const float R : { 55.f, 72.f }) for (int32 k = 0; k < 48; ++k) if (const FBuildSpot S = FBuildRules::Check(*Round, Round->Map().Tank + FVector2f(FMath::Cos(k * PI / 24.f), FMath::Sin(k * PI / 24.f)) * R * 100.f, "Freezer"); S.bOk) Round->BuildAt(S, "Freezer");
				Round->StartWave(); Round->SkipQueue();
				for (int32 i = 0; i < Round->AllTowers().Num(); ++i) Round->HurtTower(i, 1e7f);
				Round->Car()->BackToStart(); Walk(true);
			}, [this] { ChestTime = 100.f * KillsWas / FMath::Max(Left2, 1.f); UE_LOG(LogTemp, Display, TEXT("MENU: %d towers, around them: %.2f%% of the time inside a base (%.0f looks)"), Round->AllTowers().Num(), ChestTime, Left2); return Left2 > 1000.f && ChestTime < 1.5f; } },
			{ TEXT("walk_through"), 17.5f, [Walk] { Walk(false); }, [this] { const float Now = 100.f * KillsWas / FMath::Max(Left2, 1.f); UE_LOG(LogTemp, Display, TEXT("MENU: straight through: %.2f%% of the time inside a base (%.0f looks)"), Now, Left2); return Left2 > 1000.f && Now > ChestTime * 2.f; }, false },
			{ TEXT("over"), .5f, [this] { ACrowd::bAroundTowers = true; Round->Restart(); }, nullptr, false } };
		return;
	}
	if (Name == TEXT("kept"))
	{
		// F3 with real keys, back to that moment, and every chest on the map.
		const auto Tap = [](const FKey& K, uint32 Letter = 0) { const FKeyEvent E(K, FModifierKeysState(), 0, false, Letter, 0); FSlateApplication::Get().ProcessKeyDownEvent(E); FSlateApplication::Get().ProcessKeyUpEvent(E); };
		struct FThen { FVector Car = FVector::ZeroVector; int32 Xp = 0, Alive = 0, Towers = 0, Wave = 0, Before = 0; TArray<FVector> Chests; };
		const TSharedRef<FThen> Was = MakeShared<FThen>();
		const auto Folder = [] { return FProblems::Moments().Num() ? FPaths::GetPath(FProblems::Moments()[0].Key) : FString(); };
		// With -ReportTo=<empty folder> it also wants the zip for friends there.
		FString ZipTo;
		if (FParse::Value(FCommandLine::Get(), TEXT("ReportTo="), ZipTo)) FProblemZip::On() = true;
		Stops = {
			{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); Round->bEndlessHealth = true; }, [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("playing"), 4.f, [this]
			{
				Round->Xp = 5000;
				for (float R = 40.f; R < 120.f; R += 6.f) if (const FBuildSpot S = FBuildRules::Check(*Round, Round->Map().Tank + FVector2f(R, R) * 70.f, "Freezer"); S.bOk) { Round->BuildAt(S, "Freezer"); break; }
				Round->StartWave(); Round->SkipQueue(); Round->LandSurfers(25);
				// PlaceAt leans the car the way the ground leans. The middle of the coast's road is on the causeway, whose kerb leans 45 degrees, and a car set down on that is thrown off. So: the first place where it stands straight.
				const FRoad& R = Round->Map().Roads[0];
				for (float Part = .5f; Part > .3f; Part -= .01f)
				{
					const FVector2f P = R.At(R.Length() * Part), F = R.Forward(R.Length() * Part);
					Round->Car()->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->GroundHere(P) + 90.f), FVector(F.X, F.Y, 0));
					if (Round->Car()->GetActorUpVector().Z > .97) break;
				}
			}, [this] { return Round->Crowd()->Alive() > 15; }, false },
			{ TEXT("f3"), 1.2f, [this, Tap, Was]
			{
				FProblems::LookAgain(); Was->Before = FProblems::Moments().Num();
				Was->Car = Round->Car()->GetActorLocation(); Was->Xp = Round->Xp; Was->Alive = Round->Crowd()->Alive(); Was->Towers = Round->AllTowers().Num(); Was->Wave = Round->Wave();
				Tap(EKeys::F3);
			}, [this, Was, Folder]
			{
				const int64 Picture = IFileManager::Get().FileSize(*(Folder() / TEXT("picture.png"))), Moment = IFileManager::Get().FileSize(*(Folder() / TEXT("moment.json")));
				UE_LOG(LogTemp, Display, TEXT("MENU: F3 kept a picture of %lld KB and a moment of %lld KB. The world stands still: %d"), Picture / 1024, Moment / 1024, GetWorld()->IsPaused());
				UE_LOG(LogTemp, Display, TEXT("MENU: a crash file would say: %s"), FProblems::Where);
				return FProblems::Moments().Num() == Was->Before + 1 && FCString::Strstr(FProblems::Where, TEXT("wave 1")) && Picture > 50000 && Moment > 1000 && GetWorld()->IsPaused();
			} },
			{ TEXT("words"), .8f, [this, Tap] { for (const TCHAR L : FString(TEXT("test"))) Then([Tap, L] { Tap(FKey(*FString::Chr(FChar::ToUpper(L))), L); }); Then([Tap] { Tap(EKeys::Enter); }); }, [this, Folder, ZipTo]
			{
				FString Text; FFileHelper::LoadFileToString(Text, *(Folder() / TEXT("problem.json")));
				TArray<FString> Zips;
				if (!ZipTo.IsEmpty()) IFileManager::Get().FindFiles(Zips, *(ZipTo / TEXT("*.zip")), true, false);
				if (Zips.Num()) UE_LOG(LogTemp, Display, TEXT("MENU: %s has %lld KB"), *Zips[0], IFileManager::Get().FileSize(*(ZipTo / Zips[0])) / 1024);
				return Text.Contains(TEXT("\"test\"")) && !GetWorld()->IsPaused() && (ZipTo.IsEmpty() || (Zips.Num() == 1 && IFileManager::Get().FileSize(*(ZipTo / Zips[0])) > 50000));
			} },
			{ TEXT("later"), 2.f, [this] { Round->Crowd()->Clear(); Round->LandSurfers(3); Round->Xp += 777; Round->Car()->BackToStart(); }, [this, Was] { return Round->Crowd()->Alive() < Was->Alive && Round->Xp != Was->Xp && FVector::Dist(Round->Car()->GetActorLocation(), Was->Car) > 2000.; }, false },
			{ TEXT("back"), .7f, [this] { FString Why; if (!FProblems::Moments().Num() || !FProblems::GoTo(GetWorld(), FProblems::Moments()[0].Key, Why)) UE_LOG(LogTemp, Display, TEXT("MENU: can't go back: %s"), *Why); }, [this, Was]
			{
				const float Off = FVector::Dist(Round->Car()->GetActorLocation(), Was->Car) / 100.f;
				UE_LOG(LogTemp, Display, TEXT("MENU: back again: car %.1f m off, %d of %d surfers, %d of %d XP, %d of %d towers, wave %d of %d"), Off, Round->Crowd()->Alive(), Was->Alive, Round->Xp, Was->Xp, Round->AllTowers().Num(), Was->Towers, Round->Wave(), Was->Wave);
				return Off < 5.f && FMath::Abs(Round->Crowd()->Alive() - Was->Alive) <= 2 && FMath::Abs(Round->Xp - Was->Xp) < 200 && Round->AllTowers().Num() == Was->Towers && Round->Wave() == Was->Wave;
			} },
			// ---- chests
			{ TEXT("goes_on"), 3.f, [] {}, [this] { return !GetWorld()->IsPaused(); }, false },
			{ TEXT("every_spot"), 2.5f, [this, Was] { Round->bEndlessHealth = true; Round->Crowd()->Clear(); Round->LandSurfers(5); Round->Loot()->Clear(); Round->Loot()->Decide = [](const TArray<FOffer>&) { return 0; }; Round->Loot()->DropEverywhere(); Round->Loot()->DropEverywhere(); }, [this, Was]
			{
				for (const FChest& C : Round->Loot()->Chests()) Was->Chests.Add(C.At);
				UE_LOG(LogTemp, Display, TEXT("MENU: %d chests on %d spots, twice on each, the closest two are %.1f m apart"), Was->Chests.Num(), Round->Loot()->Spots(), Round->Loot()->Closest());
				return Was->Chests.Num() >= Round->Loot()->Spots() && Round->Loot()->Closest() >= 3.f;
			} },
			// To each of them in turn, right in front of it.
			{ TEXT("open_all"), 22.f, [this, Was]
			{
				const TSharedRef<FTimerHandle> T = MakeShared<FTimerHandle>(); const TSharedRef<int32> Next = MakeShared<int32>(0);
				KillsWas = 0;
				GetWorld()->GetTimerManager().SetTimer(*T, [this, Was, T, Next]
				{
					// The one before had its time.
					if (*Next > 0) if (const FVector Old = Was->Chests[*Next - 1]; Round->Loot()->Chests().ContainsByPredicate([&Old](const FChest& C) { return !C.bLeaving && FVector::Dist2D(C.At, Old) < 20.; })) { ++KillsWas; UE_LOG(LogTemp, Display, TEXT("MENU: the chest at %.0f, %.0f stays shut"), Old.X / 100., Old.Y / 100.); }
					if (*Next >= Was->Chests.Num()) { GetWorld()->GetTimerManager().ClearTimer(*T); return; }
					const FVector To = Was->Chests[(*Next)++];
					Round->Car()->PlaceAt(To + FVector(150, 0, 80), FVector::ForwardVector);
					// PlaceAt sets the car on the ground. A chest over a jump hangs up to 13 m above it, so the car goes up beside it, where a jump would take it.
					if (To.Z - Round->Car()->GetActorLocation().Z > 300.) Round->Car()->SetActorLocation(To + FVector(150, 0, 80), false, nullptr, ETeleportType::ResetPhysics);
				}, .2f, true);
			}, [this, Was] { UE_LOG(LogTemp, Display, TEXT("MENU: %d opened, %d stayed shut, %d still there"), Round->Loot()->Opened, KillsWas, Round->Loot()->Chests().Num()); return KillsWas == 0 && Round->Loot()->Opened >= Was->Chests.Num(); }, false },
			{ TEXT("three"), 2.6f, [this] { Round->Loot()->Clear(); Round->Car()->BackToStart(); Then([this] { Round->Loot()->DropTogether(); }); }, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: %d on one spot, the closest two are %.1f m apart"), Round->Loot()->Chests().Num(), Round->Loot()->Closest()); return Round->Loot()->Chests().Num() == 3 && Round->Loot()->Closest() >= 3.f; } },
			// They lie where a car gets to easily, which can be a little beside the straight way. So it looks at the closest one first.
			{ TEXT("drive_in"), 3.5f, [this]
			{
				ABuggyPawn* Car = Round->Car();
				const FVector From = Car->GetActorLocation();
				const FChest* To = nullptr;
				for (const FChest& C : Round->Loot()->Chests()) if (!To || FVector::DistSquared2D(C.At, From) < FVector::DistSquared2D(To->At, From)) To = &C;
				if (To) Car->PlaceAt(From, (To->At - From).GetSafeNormal2D(), 0.f);
				Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = .6f;
			}, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: driving straight at them opened %d"), Round->Loot()->Opened); return Round->Loot()->Opened >= 1; } },
			{ TEXT("over"), .5f, [this] { Round->Car()->AutoInput = FBuggyInput(); Round->Car()->bAutoDrive = false; Round->Loot()->Decide = nullptr; Round->Restart(); }, nullptr, false } };
		if (FParse::Param(FCommandLine::Get(), TEXT("DesktopCheck")))
		{
			UTunePanel* Tune = GetGameInstance()->GetSubsystem<UTunePanel>();
			const int32 SetupBefore = Tune ? Tune->PickedSetup() : -1;
			Stops.Add({ TEXT("open_f1"), .3f, [Tap] { Tap(EKeys::F1); }, [Tune] { return Tune && Tune->IsOpen(); }, false });
			Stops.Add({ TEXT("close_f1"), .3f, [Tap] { Tap(EKeys::F1); }, [Tune] { return Tune && !Tune->IsOpen(); }, false });
			Stops.Add({ TEXT("change_f2"), .3f, [Tap] { Tap(EKeys::F2); }, [Tune, SetupBefore] { return Tune && Tune->PickedSetup() == (SetupBefore + 1) % 3; }, false });
		}
		return;
	}
	if (Name == TEXT("anywhere"))
	{
		// Towers away from the squares: the rules, a click on the ground, the stick, and a clean list afterwards.
		const auto Why = [this](FVector2f Place) { return FBuildRules::Check(*Round, Place, "WaterCannon").Why; };
		const auto Count = [this] { return Round->Map().Sites.Num() - Round->Map().OwnSites; };
		// The first good place on a spiral around the tank, at least this far from it.
		const auto Good = [this](float From) { for (float R = From; R < 160.f; R += 3.f) for (int32 k = 0; k < 24; ++k) { const FVector2f P = Round->Map().Tank + FVector2f(FMath::Cos(k * PI / 12.f), FMath::Sin(k * PI / 12.f)) * R * 100.f; if (FBuildRules::Check(*Round, P, "WaterCannon").bOk) return P; } return FVector2f::ZeroVector; };
		// Where a place on the ground is on the screen, as the mouse sees it.
		const auto Hand = [this](const FVector& Place) { FVector2D S; Player->ProjectWorldLocationToScreen(Place, S, false); Player->Screens()->MouseMoved(FVector2f(S)); };
		const auto Click = [this] { for (const EInputEvent E : { IE_Pressed, IE_Released }) Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftMouseButton, E, E == IE_Pressed ? 1.f : 0.f)); };
		Stops = {
			{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); Round->Xp = 20000; }, [this] { return !Menu->IsOpen() && FBuildRules::Knows(*Round); }, false },
			{ TEXT("rules"), .4f, [this] { Round->Xp = 20000; Round->SetBuilding(true); }, [this, Why]
			{
				const FRoad& R = Round->Map().Roads[0];
				const FString Road = Why(R.At(R.Length() * .5f)), Tank = Why(Round->Map().Tank + FVector2f(1500.f, 300.f)), Ship = Why(R.At(3.f, 1600.f));
				// How much of the island is free, and what one look costs
				int32 Yes = 0, All = 0; TMap<FString, int32> No; const double T0 = FPlatformTime::Seconds();
				for (float x = -160; x <= 160; x += 8) for (float y = -160; y <= 160; y += 8) { const FBuildSpot S = FBuildRules::Check(*Round, Round->Map().Tank + FVector2f(x, y) * 100.f, "WaterCannon"); ++All; Yes += S.bOk; if (!S.bOk) ++No.FindOrAdd(S.Why); }
				const double Ms = (FPlatformTime::Seconds() - T0) * 1000. / All;
				FString List; for (const auto& N : No) List += FString::Printf(TEXT(", %s %d"), *N.Key, N.Value);
				UE_LOG(LogTemp, Display, TEXT("MENU: %d of %d places are fine, %.3f ms each%s. Road: %s. Tank: %s. Ship: %s"), Yes, All, Ms, *List, *Road, *Tank, *Ship);
				return Yes > 60 && Ms < 1. && Road == TEXT("Too close to the road") && Tank == TEXT("Too close to the tank") && !Ship.IsEmpty() && No.Contains(TEXT("Not in the water"));
			}, false },
			// Green has to be right: nothing of the world may stick out of the ground where a tower would stand.
			{ TEXT("green_is_right"), .3f, [] {}, [this, Why]
			{
				const FWalkGrid& Grid = Round->Crowd()->Grid; const FVector2f Tank = Round->Map().Tank;
				int32 Green = 0, Wrong = 0, Slopes = 0, Wet = 0, WetGreen = 0, Beside = 0, BesideGreen = 0, RoadGreen = 0; TMap<FString, int32> In;
				for (float x = -170; x <= 170; x += 5) for (float y = -170; y <= 170; y += 5)
				{
					const FVector2f P = Tank + FVector2f(x, y) * 100.f;
					const FBuildSpot S = FBuildRules::Check(*Round, P, "WaterCannon");
					if (Grid.IsInside(P) && Grid.HeightAt(P) < Grid.Water()) { ++Wet; WetGreen += S.bOk; }
					// Free ground with a wall, a rock or a cliff within three metres
					bool bWall = false; for (int32 k = 0; k < 8; ++k) bWall |= !Grid.CanWalk(P + FVector2f(FMath::Cos(k * PI / 4.f), FMath::Sin(k * PI / 4.f)) * 300.f);
					if (Grid.CanWalk(P) && bWall) { ++Beside; BesideGreen += S.bOk; }
					if (!S.bOk) continue;
					++Green; Slopes += S.Base > 80.f;
					bool bBad = false;
					for (int32 i = -1; i <= 1; ++i) for (int32 j = -1; j <= 1; ++j)
					{
						const FVector2f Q = P + FVector2f(i, j).GetRotated(S.Yaw) * 380.f; FHitResult Hit;
						if (!GetWorld()->LineTraceSingleByObjectType(Hit, FVector(Q.X, Q.Y, S.Where.Z + 1500.f), FVector(Q.X, Q.Y, S.Where.Z - 1500.f), FCollisionObjectQueryParams(ECC_WorldStatic)) || Hit.ImpactPoint.Z < S.Where.Z + 120.f) continue;
						bBad = true; ++In.FindOrAdd(GetNameSafe(Hit.GetActor()) + TEXT(" ") + GetNameSafe(Hit.GetComponent()));
					}
					Wrong += bBad;
				}
				for (const FRoad& R : Round->Map().Roads) for (float M = 0; M < R.Length(); M += 4.f) for (const float Side : { -500.f, 0.f, 500.f }) RoadGreen += FBuildRules::Check(*Round, R.At(M, Side), "WaterCannon").bOk;
				In.ValueSort([](int32 A, int32 B) { return A > B; }); FString List; int32 n = 0; for (const auto& One : In) if (n++ < 6) List += FString::Printf(TEXT(", %s %d"), *One.Key, One.Value);
				UE_LOG(LogTemp, Display, TEXT("MENU: %d green, %d of them on slopes, %d with something in them%s"), Green, Slopes, Wrong, *List);
				UE_LOG(LogTemp, Display, TEXT("MENU: in the water %d of %d green, beside walls %d of %d green, on roads %d green"), WetGreen, Wet, BesideGreen, Beside, RoadGreen);
				return Green > 100 && Slopes > 0 && Wrong * 50 <= Green && WetGreen == 0 && BesideGreen == 0 && RoadGreen == 0;
			}, false },
			// Somebody builds as many as allowed, as close to the tank as allowed. The car, two metres to each side, must still get everywhere it could before.
			{ TEXT("nobody_locked_in"), .3f, [] {}, [this]
			{
				const FWalkGrid& Grid = Round->Crowd()->Grid; const FVector2f Tank = Round->Map().Tank;
				constexpr int32 N = 190; const auto Spot = [&](int32 i) { return Tank + FVector2f(i % N - N / 2, i / N - N / 2) * 200.f; };
				const auto Reached = [&](const TArray<const ATowerActor*>& Towers)
				{
					TArray<uint8> Free; Free.SetNumZeroed(N * N);
					for (int32 i = 0; i < N * N; ++i) { const FVector2f P = Spot(i); bool b = Grid.CanWalk(P); for (const ATowerActor* T : Towers) { const FVector2f D = (P - FVector2f(FVector2D(T->GetActorLocation()))).GetRotated(-T->GetActorRotation().Yaw); b &= FMath::Max(FMath::Abs(D.X), FMath::Abs(D.Y)) > 600.f; } Free[i] = b; }
					TArray<int32> Todo; const FRoad& R = Round->Map().Roads[0]; const FVector2f From = (R.At(R.Length() * .5f) - Tank) / 200.f; const int32 First = (FMath::RoundToInt(From.Y) + N / 2) * N + FMath::RoundToInt(From.X) + N / 2;
					if (Free.IsValidIndex(First) && Free[First]) { Free[First] = 2; Todo.Add(First); }
					for (int32 t = 0; t < Todo.Num(); ++t) for (const int32 Step : { -1, 1, -N, N }) { const int32 To = Todo[t] + Step; if (Free.IsValidIndex(To) && Free[To] == 1) { Free[To] = 2; Todo.Add(To); } }
					return Free;
				};
				const TArray<uint8> Before = Reached({});
				Round->Xp = 1000000;
				for (float r = 26.f; r < 150.f && Round->AllTowers().Num() < FBuildRules::Most(*Round); r += 2.f) for (int32 k = 0; k < 72; ++k) { const FBuildSpot S = FBuildRules::Check(*Round, Tank + FVector2f(FMath::Cos(k * PI / 36.f), FMath::Sin(k * PI / 36.f)) * r * 100.f, "Freezer"); if (S.bOk) Round->BuildAt(S, "Freezer"); }
				TArray<const ATowerActor*> All; for (const ATowerActor* T : Round->AllTowers()) All.Add(T);
				const TArray<uint8> After = Reached(All);
				int32 Had = 0, Lost = 0; for (int32 i = 0; i < N * N; ++i) { Had += Before[i] == 2; Lost += Before[i] == 2 && After[i] == 1; }
				UE_LOG(LogTemp, Display, TEXT("MENU: %d towers in a tight ring. The car reached %d places before, %d of them are cut off now"), All.Num(), Had, Lost);
				const bool bGood = All.Num() >= 30 && Had > 3000 && Lost * 200 <= Had;
				Round->Restart(); Round->Xp = 20000; Round->SetBuilding(true);
				return bGood;
			}, false },
			// First the card, then the place, like in Bloons
			{ TEXT("look"), 1.8f, [this, Good] { Player->Screens()->TestPick("WaterCannon", Good(45.f)); }, nullptr, false },
			{ TEXT("ghost"), .8f, [this, Good, Hand] { const FVector2f P = Good(45.f); Hand(FBuildRules::Check(*Round, P, "WaterCannon").Where); }, [this] { return Player->Screens()->TestAim().bOk; } },
			{ TEXT("built"), 1.f, [Click] { Click(); }, [this, Count, Why] { return Round->AllTowers().Num() == 1 && Count() == 1 && Round->TowerAt(Round->Map().OwnSites) == Round->AllTowers()[0] && Why(FVector2f(FVector2D(Round->AllTowers()[0]->GetActorLocation()))) == TEXT("Too close to another tower"); } },
			// Right on top of it nothing is built, and the sign says why
			{ TEXT("red_look"), 1.5f, [this] { if (Round->AllTowers().Num()) { const FVector Place = Round->AllTowers()[0]->GetActorLocation(); Player->Screens()->TestPick("Freezer", FVector2f(Place.X, Place.Y)); } }, nullptr, false },
			{ TEXT("red"), .8f, [this, Hand, Click] { if (Round->AllTowers().IsEmpty()) return; const FVector Place = Round->AllTowers()[0]->GetActorLocation() + FVector(900, 0, 0); Hand(Place); Then([Click] { Click(); }); }, [this, Count] { return Round->AllTowers().Num() == 1 && Count() == 1 && !Player->Screens()->TestAim().bOk; } },
			// First the place, then the card
			{ TEXT("held_look"), 1.8f, [this, Good] { Player->Screens()->TestPick(NAME_None, Good(70.f)); }, nullptr, false },
			{ TEXT("held"), .8f, [this, Good, Hand, Click] { Then([this, Good, Hand] { const FVector2f P = Good(70.f); Hand(FVector(P.X, P.Y, FBuildRules::Check(*Round, P, "WaterCannon").Where.Z)); }); Then([Click] { Click(); }); }, [this] { return Player->Screens()->HasSomethingOpen() && Round->AllTowers().Num() == 1; } },
			{ TEXT("held_built"), .8f, [this] { Player->Screens()->Step(FVector2f(0, 0)); Press(EKeys::Enter); }, [this, Count] { return Round->AllTowers().Num() == 2 && Count() == 2; } },
			// The stick moves the view, and its middle builds
			{ TEXT("stick"), .8f, [this, Good] { Player->Screens()->Step(FVector2f(0, 0)); Player->Screens()->TestPick("GiantFan", Good(90.f)); Player->Screens()->Pan(FVector2f(.01f, 0)); }, [this] { return Player->Screens()->TestAim().bOk; } },
			{ TEXT("stick_built"), .8f, [this] { Player->Screens()->Pan(FVector2f(.01f, 0)); Press(EKeys::Gamepad_FaceButton_Bottom); }, [this, Count] { return Round->AllTowers().Num() == 3 && Count() == 3; } },
			// Beside an empty square: afterwards that square is gone, so no tower ends up inside another.
			{ TEXT("beside_square"), .5f, [this]
			{
				KillsWas = INDEX_NONE; const FRoadMap& M = Round->Map();
				for (int32 i = 1; i < M.OwnSites && KillsWas == INDEX_NONE; ++i) for (int32 k = 0; k < 16 && !Round->TowerAt(i) && !Round->IsCrowded(i); ++k)
				{
					const FBuildSpot S = FBuildRules::Check(*Round, FVector2f(FVector2D(M.Sites[i].Where)) + FVector2f(FMath::Cos(k * PI / 8.f), FMath::Sin(k * PI / 8.f)) * 600.f, "Freezer");
					if (S.bOk && Round->BuildAt(S, "Freezer")) { KillsWas = i; break; }
				}
			}, [this, Count] { return KillsWas != INDEX_NONE && Count() == 4 && !Round->CanBuild(KillsWas, "Freezer") && !Round->Build(KillsWas, "Freezer"); } },
			// On a slope it stands level on a block
			{ TEXT("slope"), 1.2f, [this] { const FVector2f Tank = Round->Map().Tank; float Most = 0; FBuildSpot Best; for (float x = -120; x <= 120; x += 4) for (float y = -120; y <= 120; y += 4) if (const FBuildSpot S = FBuildRules::Check(*Round, Tank + FVector2f(x, y) * 100.f, "Freezer"); S.bOk && S.Base > Most) { Most = S.Base; Best = S; } ChestTime = Most; if (Best.bOk) { Round->BuildAt(Best, "Freezer"); Player->Screens()->TestPick(NAME_None, FVector2f(Best.Where.X, Best.Where.Y)); Player->Screens()->ZoomBy(.35f); } }, [this, Count] { UE_LOG(LogTemp, Display, TEXT("MENU: the steepest place is %.1f m uneven"), ChestTime / 100.f); return ChestTime > 80.f && Count() == 5; } },
			{ TEXT("squares"), .5f, [this] { Round->Build(0, "LightningTower"); }, [this, Count] { return Round->AllTowers().Num() == 6 && Count() == 5 && Round->TowerAt(0); }, false },
			{ TEXT("fight"), 5.f, [this] { Round->SetBuilding(false); Round->bEndlessHealth = true; Round->StartWave(); Round->DropSurfers(40); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; } },
			{ TEXT("again"), .5f, [this] { Round->bEndlessHealth = false; Round->Restart(); }, [this, Count] { return Round->AllTowers().IsEmpty() && Count() == 0; }, false } };
		return;
	}
	if (Name == TEXT("mapteams"))
	{
		const TArray<FName> Beach = { "GiantFan", "Freezer" }, Canyon = { "LightningTower", "WaterCannon" };
		const auto Team = [this](FName Map, const TArray<FName>& Want)
		{
			return Menu->Current() == EMenu::Towers && Menu->Pick.Map == Map && Menu->Pick.Towers == Want;
		};
		const auto MapPage = [this](FName Map) { Menu->ShowMap(Map); Menu->Open(EMenu::Map); };
		if (FParse::Param(FCommandLine::Get(), TEXT("CheckTeams")))
		{
			Stops = {
				{ TEXT("title"), 1.f, [] {}, [this, Beach] { return Menu->Pick.Map == "Coast" && Menu->Pick.Towers == Beach && Me().Notice.IsEmpty(); } },
				{ TEXT("remembered"), .7f, [this, MapPage] { MapPage("Redwater"); Menu->ChooseLevel(2); },
					[Team, Canyon] { return Team("Redwater", Canyon); } }
			};
			return;
		}
		Stops = {
			{ TEXT("coast"), 1.f, [this, MapPage, Beach]
			{
				Me().Unlock("Map", "Redwater");
				MapPage("Coast"); Menu->ChooseLevel(2); Menu->Pick.Towers = Beach;
			}, [Team, Beach] { return Team("Coast", Beach); } },
			{ TEXT("new_map"), .7f, [this] { Menu->BackOne(); Point("Map1"); Press(EKeys::Enter); Point("Hard2"); Press(EKeys::Enter); },
				[Team, Beach] { return Team("Redwater", Beach); } },
			{ TEXT("changed"), .7f, [this]
			{
				for (FName Id : { FName("Tower2"), FName("Tower1"), FName("Tower3"), FName("Tower0") }) { Point(Id); Press(EKeys::Enter); }
			}, [Team, Canyon] { return Team("Redwater", Canyon); } },
			{ TEXT("last_map"), .6f, [this] { Menu->BackOne(); Menu->BackOne(); },
				[this, Canyon] { return Menu->Current() == EMenu::Title && Menu->ShownMap == 1 && Menu->Pick.Towers == Canyon; }, false },
			{ TEXT("compare"), .6f, [MapPage, this] { MapPage("Coast"); Point("Compare"); Press(EKeys::Enter); }, Is(EMenu::Hard), false },
			{ TEXT("return"), .6f, [this] { Menu->ChooseLevel(2); }, [Team, Beach] { return Team("Coast", Beach); } },
			{ TEXT("start"), 1.5f, [this] { Menu->Next(); }, [this, Beach] { return !Menu->IsOpen() && Round->TowerKinds() == Beach; }, false },
			{ TEXT("play_again"), 1.f, [this] { Menu->StartRound(); }, [this, Beach] { return Round->TowerKinds() == Beach; }, false },
			{ TEXT("first_key"), 1.f, [this] { Round->Xp = 5000; Press(EKeys::B); Press(EKeys::One); },
				[this] { return Player->Screens()->InHand() == "GiantFan"; } }
		};
		return;
	}
	if (Name == TEXT("spots"))
	{
		// More kinds of towers in a round: four spots at the start, more with stars, eight at most. Whoever saved four keeps them, fewer is allowed, and the build menu holds them all.
		const auto First = [](int32 Many) { TArray<FName> L; for (const FName T : FGameData::Get().TowerOrder) if (L.Num() < Many) L.Add(T); return L; };
		const auto InHand = [this] { return Player->Screens()->InHand(); };
		const auto Kind = [this](int32 i) { return Round->TowerKinds().IsValidIndex(i) ? Round->TowerKinds()[i] : FName(); };
		Stops = {
			{ TEXT("spots_new"), 1.2f, [this] { Me().SetStars(0); Menu->Open(EMenu::Title); Then([this] { Menu->Open(EMenu::Towers); }); }, [this] { return Me().TowerSpots() == 4 && UProfile::MostTowerSpots() == 8 && UProfile::StarsForSpot(4) == 0 && UProfile::StarsForSpot(5) > 0 && Menu->Pick.Towers.Num() == 4; } },
			// A new spot is empty, and the four from before stay where they were.
			{ TEXT("spots_five"), 1.2f, [this] { Me().SetStars(UProfile::StarsForSpot(5)); }, [this] { return Me().TowerSpots() == 5 && Menu->Pick.Towers.Num() == 4 && Me().Loadout().Towers.Num() == 4; } },
			{ TEXT("spots_fewer"), 1.5f, [this] { Menu->Next(); }, [this] { return !Menu->IsOpen() && Round->HasSetup() && Round->TowerKinds().Num() == 4; }, false },
			{ TEXT("spots_eight"), 1.2f, [this, First] { for (const FName T : FGameData::Get().TowerOrder) UProfile::Pretend.Add(T); Me().UnlockEverything(); Menu->Open(EMenu::Towers); Then([this, First] { Menu->Pick.Towers = First(8); }); }, [this] { return Me().TowerSpots() == 8 && Menu->Pick.Towers.Num() == 8; } },
			{ TEXT("spots_full"), .6f, [this] { Point("Tower9"); Press(EKeys::Enter); }, [this] { return Menu->Pick.Towers.Num() == 8; }, false },
			{ TEXT("spots_swap"), .8f, [this] { Point("Tower0"); Press(EKeys::Enter); Point("Tower9"); Press(EKeys::Enter); }, [this] { return Menu->Pick.Towers.Num() == 8 && Menu->Pick.Towers.Last() == FGameData::Get().TowerOrder[9] && !Menu->Pick.Towers.Contains(FGameData::Get().TowerOrder[0]); } },
			// With none at all nothing starts, and the last good ones are what's remembered.
			{ TEXT("spots_none"), .8f, [this] { Menu->Keep(); Menu->Pick.Towers.Reset(); Then([this] { Menu->Next(); }); }, [this] { return Menu->Current() == EMenu::Towers; } },
			{ TEXT("spots_kept"), .6f, [this] { Menu->BackOne(); }, [this] { return Menu->Current() == EMenu::Map && Me().Loadout().Towers.Num() == 8; }, false },
			// The F1 menu's number counts at once, in both directions.
			{ TEXT("spots_six"), 1.f, [this, First] { UProfile::SpotsAsked = 6; Menu->Open(EMenu::Towers); Then([this, First] { Menu->Pick.Towers = First(8); }); }, [this] { return UProfile::MostTowerSpots() == 6 && Me().TowerSpots() == 6 && Menu->Pick.Towers.Num() == 6; } },
			{ TEXT("spots_four"), 1.f, [this] { UProfile::SpotsAsked = 4; }, [this] { return Me().TowerSpots() == 4 && Menu->Pick.Towers.Num() == 4; } },
			{ TEXT("spots_all"), .6f, [this] { UProfile::SpotsAsked = 0; Me().StartFresh(); UProfile::bAllSpots = true; }, [this] { return Me().Stars() == 0 && Me().TowerSpots() == 8; }, false },
			{ TEXT("start"), 2.f, [this, First] { UProfile::bAllSpots = false; Me().UnlockEverything(); Menu->Pick = Me().Loadout(); Menu->Pick.Towers = First(8); Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Round->TowerKinds().Num() == 8; }, false },
			{ TEXT("build_eight"), 2.f, [this] { Round->bEndlessHealth = true; Round->Xp = 52; Press(EKeys::B); }, [this] { return Round->IsBuilding(); } },
			// The third key takes the third card, and the right shoulder button goes on to the next one you can pay for.
			{ TEXT("build_key"), 1.f, [this] { Press(EKeys::Three); }, [InHand, Kind] { return InHand() == Kind(2); } },
			{ TEXT("build_shoulder"), 1.f, [this] { Press(EKeys::Gamepad_RightShoulder); }, [this, InHand] { const FTowerInfo* I = FGameData::Get().Tower(InHand()); return !InHand().IsNone() && InHand() != Round->TowerKinds()[2] && I && I->BuildXp <= Round->Xp; } },
			{ TEXT("build_back"), .6f, [this] { Press(EKeys::Gamepad_LeftShoulder); }, [InHand, Kind] { return InHand() == Kind(2); }, false },
			{ TEXT("build_rich"), 1.f, [this] { Round->Xp = 5000; Press(EKeys::Eight); }, [InHand, Kind] { return InHand() == Kind(7); } },
			// Endless brings every kind you own, in two rows.
			{ TEXT("endless"), 3.f, [this] { Menu->SkipToEndless(); }, [this] { return Round->IsEndless() && Round->TowerKinds().Num() >= FGameData::Get().TowerOrder.Num(); }, false },
			{ TEXT("build_endless"), 2.f, [this] { Round->Xp = 5000; Press(EKeys::B); }, [this] { return Round->IsBuilding(); } },
			{ TEXT("build_endless_key"), 1.f, [this] { Press(EKeys::Zero); }, [InHand, Kind] { return InHand() == Kind(9); } },
			// A saved round remembers the eight that were picked and every kind it had, and comes back with them.
			{ TEXT("saved"), 1.5f, [this] { Then([this] { Round->SetBuilding(false); }); Then([this]
				{
					const TSharedRef<FJsonObject> O = FRoundSave::Snap(*Round, Me());
					const TArray<TSharedPtr<FJsonValue>>* Picked = nullptr;
					const int32 Had = Round->TowerKinds().Num();
					KillsWas = O->TryGetArrayField(TEXT("picked"), Picked) && Picked->Num() == 8 && FRoundSave::Get().LoadOther(*Round, Me(), O) && Round->TowerKinds().Num() == Had ? Had : -1;
				}); }, [this] { return KillsWas >= FGameData::Get().TowerOrder.Num(); }, false },
			{ TEXT("saved_over"), .5f, [this] { Round->SetBuilding(false); }, [this] { return !Round->IsBuilding(); }, false } };
		// What more kinds cost the graphics card: a full map before its last wave, 30 towers with half of them finished, with the four lightest kinds, four heavy ones, the first eight and the eight heaviest.
		struct FTeam { const TCHAR* Key; TArray<FName> Value; };
		static const FTeam Teams[] = {
			{ TEXT("first four"), { "WaterCannon", "Freezer", "GiantFan", "LightningTower" } }, { TEXT("four heavy ones"), { "MaxVolume", "Bank", "HermitCrab", "Whirlpool" } },
			{ TEXT("first eight"), { "WaterCannon", "Freezer", "GiantFan", "LightningTower", "Decoy", "Whirlpool", "RampTower", "Lighthouse" } },
			{ TEXT("eight heavy ones"), { "MaxVolume", "Bank", "HermitCrab", "Whirlpool", "Signpost", "RampTower", "ShirtCannon", "UrchinNursery" } } };
		for (const FTeam& Team : Teams)
			Stops.Add({ FString(TEXT("count_")) + FString(Team.Key).Replace(TEXT(" "), TEXT("_")), 2.5f, [this, &Team]
			{
				Menu->Open(EMenu::Towers);
				Then([this, &Team] { Menu->Pick.Towers = Team.Value; Menu->StartRound(); });
				Then([this, &Team]
				{
					// The same full map as "Try the end of a map" on the F1 page Balance.
					const TArray<FName> Kinds = Round->TowerKinds();
					const int32 Sites = Round->Map().Sites.Num();
					for (int32 i = 0; i < Sites && Round->AllTowers().Num() < 30 && Kinds.Num(); ++i)
					{
						const int32 Site = i * 11 % Sites, N = Round->AllTowers().Num();
						const FName TowerKind = Kinds[N % Kinds.Num()];
						if (Round->TowerAt(Site)) continue;
						Round->Xp += 100000;
						ATowerActor* T = Round->Build(Site, TowerKind);
						if (!T) continue;
						const int32 Main = N / Kinds.Num() % 2, Tiers = N % 2 ? 3 : 6, Side = N % 2 ? 1 : 2;
						while (T->Tier[1 - Main] < Side && T->CanUpgrade(1 - Main)) T->Upgrade(1 - Main);
						while (T->Tier[Main] < Tiers && T->CanUpgrade(Main)) T->Upgrade(Main);
					}
					UE_LOG(LogTemp, Display, TEXT("MENU: TowerCount, %s: %s"), Team.Key, *FTowerCount::Of(*Round).Text());
				});
			}, [this, &Team] { const FTowerCount C = FTowerCount::Of(*Round); return C.Towers == 30 && C.Kinds == Team.Value.Num() && C.Different > 0; }, false });
		Stops.Add({ TEXT("over"), .5f, [this] { UProfile::Pretend.Reset(); }, nullptr, false });
		return;
	}
	if (Name == TEXT("stars"))
	{
		const auto Wave = [this] { return TFunction<void()>([this] { Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); }); };
		Stops = {
			{ TEXT("map_none"), 1.2f, [this] { Me().Unlock("Driver", "Kevin"); /* nobody drives in here, which is just what he waits for */ Me().SetStars(0); Menu->Open(EMenu::Map); }, [this] { return Me().Stars() == 0 && !Me().IsRaceOpen("Redwater") && !Me().Owns("Tower", "Decoy") && Me().Owns("Tower", "Freezer"); } },
			{ TEXT("start"), 1.f, [this] { Menu->Pick.Difficulty = "Medium"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
			// A win on medium is worth the easy star too. It opens a race and every tower that needs one or two stars.
			{ TEXT("won"), 6.f, [this, Finish] { Finish(true)(); }, [this] { return Menu->Current() == EMenu::Result && Menu->Pay.Stars == 3 && Menu->Pay.StarsBefore == 0 && Menu->Pay.Opened.Num() == 1 + FGameData::Get().Table("unlocks").Rows.FilterByPredicate([](const FDataRow& R) { return R.Name("Kind") == "Tower" && R.Name("Needs") == "Stars" && R.Int("Amount") <= 2; }).Num() && Me().IsRaceOpen("Redwater") && !Me().IsRaceOpen("Dam") && Me().Owns("Tower", "Decoy") && !Me().Owns("Tower", "Lighthouse"); } },
			{ TEXT("stay"), 1.6f, [this] { KillsWas = Me().Points(); Press(EKeys::Two); }, [this] { return !Menu->IsOpen() && Round->IsEndless() && Round->GetPhase() == ERoundPhase::Ready && Me().Points() == KillsWas; } },
			{ TEXT("extra_1"), 2.f, [this] { Round->StartWave(); }, [this] { const FWaveInfo* W = Round->WaveInfo(); return W && W->Number == Round->WaveCount() + 1 && W->HealthMultiplier > Round->AllWaves()[Round->WaveCount() - 1].HealthMultiplier * 1.15f; } },
			{ TEXT("extra_1_done"), 1.5f, [this] { Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return Round->ExtraCleared() == 1 && Round->CanStartWave(); } },
			{ TEXT("extra_2"), .5f, Wave(), nullptr, false }, { TEXT("extra_3"), .5f, Wave(), nullptr, false }, { TEXT("extra_4"), 1.5f, Wave(), [this] { return Round->ExtraCleared() == 4; } }, { TEXT("extra_5"), .5f, Wave(), [this] { return Round->ExtraCleared() == 5; }, false },
			{ TEXT("pause"), .8f, Keys({ EKeys::Escape }), Is(EMenu::Pause) },
			{ TEXT("extra_6"), 1.f, [this] { Press(EKeys::Escape); Then([this] { Round->StartWave(); }); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
			{ TEXT("end"), 6.f, [this] { Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Menu->Current() == EMenu::Result && Me().Points() == KillsWas + UProfile::PointsForExtra(5, "Medium") && Me().StarsOn("Coast") == 11 && Me().BestExtra("Coast") == 5 && Me().HasWon("Coast", "Medium"); } },
			{ TEXT("map_three"), 1.2f, [this] { Menu->Open(EMenu::Map); }, [this] { return Me().Stars() == 3; } },
			{ TEXT("map_dam"), .8f, Keys({ EKeys::Right, EKeys::Right }), [this] { return Menu->ShownMap == 2; } },
			// One rule for all races: with three stars the coast is still enough, with four it isn't.
			// The full list of waves: who waits there, on the map page and on the sign before every wave.
			{ TEXT("bosses_map"), 1.f, [this] { ARoundGame::Mode = "Normal"; Menu->Open(EMenu::Map); Then([this] { Menu->Spots.Focus("Map0"); }); }, [this] { return SRoundScreens::BossesIn(FGameData::Get().Waves("Normal", "Coast")).Num() == 2; } },
			{ TEXT("bosses_sign"), 1.4f, [this] { Menu->StartRound(); }, [this] { return Round->WaveCount() > 5; } },
			{ TEXT("bosses_now"), 1.4f, [this] { Round->SkipTo(8); }, [this] { return Round->WaveInfo() && Round->WaveInfo()->Number == 8; } },
			{ TEXT("bosses_out"), .5f, [this] { ARoundGame::Mode = "Playtest"; Menu->Open(EMenu::Map); }, Is(EMenu::Map), false },
			{ TEXT("race_4"), .8f, [this] { UProfile::RaceStars = 4; Menu->Open(EMenu::Map); Press(EKeys::Right); }, [this] { return !Me().IsRaceOpen("Redwater") && Me().StarsToRace("Redwater") == 1; } },
			{ TEXT("race_3"), .3f, [this] { UProfile::RaceStars = 3; }, [this] { return Me().IsRaceOpen("Redwater"); }, false },
			{ TEXT("race_data"), .3f, [this] { UProfile::RaceStars = 0; }, [this] { return Me().IsRaceOpen("Redwater") && UProfile::StarsForRace() == 1; }, false },
			{ TEXT("towers"), 1.f, [this] { Menu->Open(EMenu::Towers); }, Is(EMenu::Towers) },
			{ TEXT("all_stars"), 1.f, [this] { Me().SetStars(14); Menu->Open(EMenu::Map); }, [this] { return Me().Stars() == 14 && !Me().NextForStars() && Me().Owns("Tower", "Lighthouse") && Me().TowerSpots() == UProfile::MostTowerSpots(); } },
			// What F1 takes away has to stay away after a restart, so it has to be gone from the file as well.
			{ TEXT("no_stars"), .5f, [this] { Me().SetChallenge("Pinchy", 100.f); Me().Keep(); KillsWas = Me().InFile(TEXT("challenges")) * 10 + Me().InFile(TEXT("endless")); Me().SetStars(0); Me().LockDrivers(); }, [this] { return KillsWas >= 11 && Me().Stars() == 0 && Me().InFile(TEXT("endless")) == 0 && Me().InFile(TEXT("challenges")) == 0; }, false },
			{ TEXT("lost_first"), 6.f, [this] { Menu->Pick.Map = "Coast"; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); Then([this] { Round->StartWave(); Round->HurtTank(1000000.f, FVector::ZeroVector); }); }, [this] { return Menu->Current() == EMenu::Result && !Me().HasWon("Coast", "Easy"); }, false },
			{ TEXT("won_after"), 1.5f, [this] { Menu->SkipToEndless(); }, [this] { return Round->IsEndless() && !Menu->IsOpen() && Me().HasWon("Coast", "Easy"); }, false },
			{ TEXT("won_building"), 1.5f, [this] { Me().SetStars(0); Menu->LeaveRound(); Menu->StartRound(); Then([this] { Round->SetBuilding(true); }); Then([this] { Menu->SkipToEndless(); }); }, [this] { return Round->IsEndless() && !Round->IsBuilding() && Me().HasWon("Coast", "Easy"); }, false } };
		return;
	}
	if (Name == TEXT("first"))
	{
		// Pictures of what somebody new gets to see, with waves that come by themselves. It only presses the keys the signs ask for.
		FNonstop::bByHand = false;
		const auto Wait = [] { return TFunction<void()>([] {}); };
		Stops = {
			{ TEXT("title"), 3.f, [this] { Me().StartFresh(); Menu->Open(EMenu::Title); }, Is(EMenu::Title) },
			{ TEXT("offer"), 1.5f, Keys({ EKeys::Enter }), [this] { return Menu->bAsking; } },
			{ TEXT("map"), 1.8f, Keys({ EKeys::Right, EKeys::Enter }), [this] { return Menu->Current() == EMenu::Map && !Me().OwesStart(); } },
			{ TEXT("how_hard"), 1.2f, Keys({ EKeys::Enter }), [this] { return Menu->Current() == EMenu::Map && Menu->Spots.Is(Menu->LastLevel()); } },
			{ TEXT("towers"), 1.2f, Keys({ EKeys::Enter }), Is(EMenu::Towers) },
			{ TEXT("start"), .8f, Keys({ EKeys::Enter }), [this] { return !Menu->IsOpen() && Round->HasSetup(); } },
			{ TEXT("start_3s"), 2.2f, Wait(), {} },
			{ TEXT("start_8s"), 5.f, Wait(), {} },
			{ TEXT("build"), 1.8f, Keys({ EKeys::B }), [this] { return Round->IsBuilding(); } },
			{ TEXT("build_square"), 1.2f, Keys({ EKeys::Enter }), [this] { return Round->IsBuilding(); } },
			{ TEXT("build_done"), 1.2f, Keys({ EKeys::Enter }), [this] { return Round->AllTowers().Num() == 1; } },
			{ TEXT("build_left"), 1.5f, Keys({ EKeys::B }), [this] { return !Round->IsBuilding(); } },
			{ TEXT("first_wave"), 90.f, Wait(), [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, true, true } };
		for (int32 i = 1; i <= 10; ++i) Stops.Add({ FString::Printf(TEXT("drive_%02ds"), i * 6), 6.f, [this] { bDrive = true; }, {} });
		Stops.Append({
			{ TEXT("chest"), 1.8f, [this]
			{
				bDrive = false;
				// A pickup in the last seconds of the drive can already have the cards open.
				// Keep those cards and give this stop its full look before the driver auto-picks.
				Picking = 0.;
				if (!Round->IsPicking()) Round->Loot()->Open();
			}, [this] { return Round->IsPicking(); } },
			{ TEXT("chest_taken"), 2.6f, Keys({ EKeys::Enter }), [this] { return !Round->IsPicking(); } },
			{ TEXT("wave_over"), 2.f, [this] { Round->SkipQueue(); Round->Crowd()->Clear(); }, {} },
			{ TEXT("wave_over_6s"), 4.f, Wait(), {} },
			{ TEXT("upgrade"), 1.8f, [this] { Round->Xp = 400; Press(EKeys::B); }, [this] { return Round->IsBuilding(); } },
			{ TEXT("upgrade_tower"), 1.2f, Keys({ EKeys::Enter }), {} },
			{ TEXT("upgrade_paid"), 1.2f, Keys({ EKeys::Enter }), {} },
			{ TEXT("upgrade_left"), 1.2f, [this] { Then([this] { Round->SetBuilding(false); }); }, [this] { return !Round->IsBuilding(); } },
			{ TEXT("keys"), 1.f, Keys({ EKeys::H }), {} },
			{ TEXT("pause"), 1.f, Keys({ EKeys::H, EKeys::Escape }), [this] { return Menu->Current() == EMenu::Pause; } },
			{ TEXT("boss"), 8.f, [this] { Press(EKeys::Escape); Then([this] { for (const FWaveInfo& W : Round->AllWaves()) if (W.Groups.ContainsByPredicate([](const FWaveGroup& G) { return FGameData::Get().Enemy(G.Enemy).bBoss; })) { Round->SkipTo(W.Number); break; } Round->StartWave(); bDrive = true; }); }, {} },
			{ TEXT("boss_later"), 12.f, Wait(), {} },
			{ TEXT("lost"), 2.5f, [this] { bDrive = false; Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Round->IsOver(); } },
			{ TEXT("result"), 4.f, Wait(), Is(EMenu::Result) },
			{ TEXT("garage"), 1.5f, Keys({ EKeys::Three }), Is(EMenu::Garage) },
			{ TEXT("garage_bought"), 1.2f, Keys({ EKeys::Enter }), Is(EMenu::Garage) },
			{ TEXT("won"), 5.f, [this, Finish] { Then([this] { Menu->Open(EMenu::Towers); Menu->StartRound(); }); Then(Finish(true)); Then([this] { Round->Crowd()->Clear(); }); }, [this] { return Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet; } },
			{ TEXT("won_result"), 4.f, [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); if (Me().NewDrivers().Num()) Menu->Greeted(Me().NewDrivers()[0]); }, Is(EMenu::Result) },
			{ TEXT("title_again"), 1.2f, [this] { Menu->Open(EMenu::Title); }, Is(EMenu::Title) } });
		// Every map and the race behind it, first as somebody who has only won the coast, then with all of them open
		for (int32 Turn = 0; Turn < 2; ++Turn)
			for (int32 i = 0, All = FGameData::Get().Table("maps").Rows.Num(); i < All; ++i)
				for (const bool bRace : { false, true })
					Stops.Add({ FString::Printf(TEXT("%s_%d%s"), Turn ? TEXT("open") : TEXT("shut"), i, bRace ? TEXT("_race") : TEXT("")), .9f, [this, Turn, i, bRace]
					{
						UProfile::bAllRaces = Turn > 0;
						if (i == 0 && !bRace) { if (Turn) Me().SetPoints(100000); Menu->Open(EMenu::Map); for (int32 k = 0; k < 12; ++k) Press(EKeys::Left); }
						else if (bRace) Press(EKeys::Down);
						else { Press(EKeys::Up); Press(EKeys::Right); }
					}, {} });
		return;
	}
	if (Name == TEXT("races"))
	{
		const auto Up = [this](FName Race) { return Menu->Current() == EMenu::Map && Menu->ShownRace == Race; };
		Stops = {
			// Somebody new sees that there are races, and what opens the first one.
			{ TEXT("new"), 1.2f, [this] { Me().SetStars(0); Menu->Open(EMenu::Map); }, [this, Up] { return Up(NAME_None) && Menu->ShownMap == 0 && Menu->MapRow.Num() >= 3; } },
			{ TEXT("shut"), .8f, Keys({ EKeys::Down }), [this, Up] { return Up("SaltRush") && !Me().CanRace("Redwater"); } },
			{ TEXT("stays_shut"), .5f, Keys({ EKeys::Enter }), [this, Up] { return Up("SaltRush") && Menu->Racing.IsNone(); }, false },
			{ TEXT("second_shut"), .8f, Keys({ EKeys::Right }), [this, Up] { return Up("PipeDream") && !Me().CanRace("Dam"); } },
			// One win opens it. A race needs a driver and a car, but no difficulty and no towers.
			{ TEXT("open"), .8f, [this] { Me().WinMap("Coast", "Medium"); Press(EKeys::Left); }, [this, Up] { return Up("SaltRush") && Me().CanRace("Redwater") && !Me().Owns("Map", "Redwater"); } },
			{ TEXT("car"), 1.f, Keys({ EKeys::Enter }), [this] { return Menu->Current() == EMenu::Ride && Menu->Racing == "SaltRush"; } },
			{ TEXT("garage"), .8f, Keys({ EKeys::E }), [this] { return Menu->Current() == EMenu::Garage && Menu->Racing == "SaltRush"; } },
			{ TEXT("car_again"), .5f, Keys({ EKeys::Q }), Is(EMenu::Ride), false },
			{ TEXT("back"), .5f, Keys({ EKeys::Escape }), [this, Up] { return Up("SaltRush") && Menu->Racing.IsNone(); }, false },
			{ TEXT("a_map"), .5f, Keys({ EKeys::Up, EKeys::Enter }), [this] { return Menu->Current() == EMenu::Map && Menu->Spots.Is(Menu->LastLevel()) && Menu->Racing.IsNone() && Menu->Pick.Map == "Coast"; }, false },
			// The locked map's own button leads to the same race.
			{ TEXT("from_map"), .8f, [this] { Menu->Open(EMenu::Map); Press(EKeys::Right); Point("Go"); Press(EKeys::Enter); }, [this] { return Menu->Current() == EMenu::Ride && Menu->Racing == "SaltRush"; }, false },
			// After the map is open the race stays, however the map was opened.
			{ TEXT("for_good"), .8f, [this] { Me().Unlock("Map", "Redwater"); Me().SetStars(0); Menu->Open(EMenu::Map); }, [this, Up] { return Up("SaltRush") && Me().CanRace("Redwater") && !Me().CanRace("Dam"); } },
			{ TEXT("all_open"), .8f, [this] { UProfile::bAllRaces = true; Press(EKeys::Right); }, [this, Up] { return Up("PipeDream") && Me().CanRace("Dam"); } },
			{ TEXT("not_all"), .4f, [this] { UProfile::bAllRaces = false; }, [this] { return !Me().CanRace("Dam"); }, false },
			{ TEXT("mouse"), .8f, [this] { Then([this] { Menu->MouseMoved(Menu->Spots.MiddleOf("Race_SaltRush") * Player->ViewScale() * Menu->Fit); Menu->Click(); }); }, [this] { return Menu->Current() == EMenu::Ride && Menu->Racing == "SaltRush"; }, false },
			// Play says which map comes next, also right after looking at a race, and that map is up behind it.
			{ TEXT("next_map"), 1.f, [this] { Me().SetPoints(100); Menu->Open(EMenu::Map); Menu->ShownRace = NAME_None; Menu->ShowMap("Redwater"); Menu->Next(); Menu->ChooseLevel(2); Menu->Open(EMenu::Map); Press(EKeys::Down); Then([this] { Press(EKeys::Escape); }); }, [this] { return Menu->Current() == EMenu::Title && Menu->UpNext() == TEXT("Last: Redwater, Hard"); } },
			{ TEXT("next_opens"), 1.8f, [this] { Point("Play"); Press(EKeys::Enter); }, [this, Up] { return Up(NAME_None) && Menu->ShownMap == 1; }, false },
			{ TEXT("next_long"), 1.f, [this] { Menu->Open(EMenu::Title); Menu->Pick.Map = "Airport"; }, [this] { return Menu->UpNext() == TEXT("Last: Lost Luggage International, Hard"); } } };
		return;
	}
	if (Name == TEXT("real"))
	{
		Stops = {
			{ TEXT("start"), 2.f, [this] { Menu->Open(EMenu::Towers); Then([this] { Menu->StartRound(); }); }, [this] { return !Menu->IsOpen() && Round->HasSetup(); } },
			{ TEXT("played"), 900.f, [this] { ARoundTest* Driver = GetWorld()->SpawnActor<ARoundTest>(); Driver->bGuest = true; Driver->Begin(TEXT("mixed")); }, [this] { return Round->IsOver(); }, true, true },
			{ TEXT("end"), 6.f, [] {}, [this] { return Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet; } },
			{ TEXT("result"), 5.f, [this] { while (Me().NewDrivers().Num() > 1) Me().Met(Me().NewDrivers()[0]); if (Me().NewDrivers().Num()) Menu->Greeted(Me().NewDrivers()[0]); }, [this] { return Menu->Current() == EMenu::Result && Me().Points() == UProfile::PointsFor(UProfile::Read(*Round, "Coast"), Round->GetPhase() == ERoundPhase::Won) && Round->News.Kills > 100; } },
			{ TEXT("garage"), 1.5f, [this] { Menu->Open(EMenu::Garage); }, Is(EMenu::Garage) } };
		return;
	}
	if (Name == TEXT("continue"))
	{
		const auto Leave = [this] { return TFunction<void()>([this] { Press(EKeys::Escape); Point("LeaveRound"); Press(EKeys::Enter); Then([this] { Menu->Answer(true); }); }); };
		const auto Saved = [this] { return FRoundSave::Get().Has(Me()); };
		const auto Compare = [this] { Differs = FRoundSave::Get().Compare(*Round, Me()); };
		const auto Same = [this] { if (!Differs.IsEmpty()) UE_LOG(LogTemp, Display, TEXT("MENU: differs in %s"), *Differs); return Differs.IsEmpty(); };
		const auto Back = [this] { return !Menu->IsOpen() && Round->GetPhase() == ERoundPhase::Ready && Round->Wave() == 3 && Round->AllTowers().Num() == 4 && Round->Xp == 777; };
		Stops = {
			{ TEXT("start"), 1.5f, [this] { Menu->StartRound(); }, [this, Saved] { return !Menu->IsOpen() && Round->HasSetup() && !Saved(); }, false },
			{ TEXT("example"), 1.5f, [this] { FRoundSave::Example(*Round); }, [Back, Saved] { return Back() && Saved(); } },
			{ TEXT("compare"), 1.f, Compare, [Same, Back] { return Same() && Back(); } },
			{ TEXT("left"), 1.5f, Leave(), [this, Saved] { return Menu->Current() == EMenu::Title && Saved() && Round->Wave() == 0 && Me().Rounds() == 0; } },
			{ TEXT("continued"), 1.5f, [this] { Press(EKeys::Enter); }, Back },
			// Leaving in the middle of a wave goes back to before it.
			{ TEXT("fight"), 1.f, [this] { Round->StartWave(); Round->Xp = 5; }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
			{ TEXT("fight_left"), 1.5f, Leave(), [this, Saved] { return Menu->Current() == EMenu::Title && Saved(); } },
			{ TEXT("fight_again"), 1.5f, [this] { Press(EKeys::Enter); }, Back },
			// There is room for one. A new round asks, and pays the old one.
			{ TEXT("left_again"), 1.f, Leave(), [Saved] { return Saved(); }, false },
			{ TEXT("new_asks"), 1.f, [this] { Menu->Open(EMenu::Towers); Press(EKeys::Enter); }, [this] { return Menu->bAsking; } },
			{ TEXT("new_starts"), 1.f, [this] { KillsWas = Me().Points() + FRoundSave::Get().Worth(Me()); Menu->Answer(true); }, [this, Saved] { return !Menu->IsOpen() && !Saved() && Round->Wave() == 0 && Me().Points() == KillsWas && Me().Rounds() == 1; } },
			// A lost round stays lost. Three saves in a row are waited for here, so with -SlowSaves it takes longer.
			{ TEXT("saved"), 1.f, [this] { FRoundSave::Example(*Round); }, [Saved] { return Saved(); }, false },
			{ TEXT("lost"), 4.f + 16.f * FSafeFile::PretendSlow(), [this] { Round->StartWave(); Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this, Saved] { return Menu->Current() == EMenu::Result && !Saved() && Me().Rounds() == 2; } },
			{ TEXT("title"), 1.f, [this] { Menu->Open(EMenu::Title); }, [this] { return Menu->Spots.Is("Play"); } },
			// Merged on a slope, a ramp, and in endless both paths to the end
			{ TEXT("tricky_start"), 1.5f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Round->Wave() == 0; }, false },
			{ TEXT("tricky"), 1.5f, [this] { Differs = FRoundSave::Tricky(*Round); }, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: %s"), *Differs); return Differs.Contains(TEXT("slope")) && Differs.Contains(TEXT("merged")) && Differs.Contains(TEXT("ramp")); } },
			{ TEXT("tricky_compare"), 1.5f, Compare, Same },
			{ TEXT("tricky_won"), 4.f, [this] { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { return Round->GetPhase() == ERoundPhase::Won; }, false },
			{ TEXT("tricky_stay"), 1.6f, [this] { Round->KeepGoing(); Menu->Open(EMenu::None); }, [this] { return !Menu->IsOpen() && Round->IsEndless(); }, false },
			{ TEXT("tricky_endless"), 1.5f, [this] { Differs = FRoundSave::Tricky(*Round); }, [this] { UE_LOG(LogTemp, Display, TEXT("MENU: %s"), *Differs); return Differs.Contains(TEXT("long paths")); } },
			{ TEXT("tricky_endless_compare"), 1.5f, Compare, Same } };
		return;
	}
	if (Name == TEXT("film"))
	{
		const FKey Go = EKeys::Enter;
		const auto Wait = [] {};
		Stops = {
			{ TEXT("title"), 3.f, Wait, nullptr, false }, { TEXT("honk"), 1.4f, Keys({ EKeys::H }), nullptr, false },
			{ TEXT("map"), 2.8f, Keys({ Go }), Is(EMenu::Map), false }, { TEXT("how_hard"), 1.8f, Keys({ Go }), Is(EMenu::Map), false },
			{ TEXT("towers"), 1.8f, Keys({ Go }), Is(EMenu::Towers), false }, { TEXT("start"), 1.6f, Keys({ Go }), [this] { return !Menu->IsOpen(); }, false },
			{ TEXT("build"), 1.6f, Keys({ EKeys::B }), [this] { return Round->IsBuilding(); }, false }, { TEXT("pick"), 1.f, Keys({ Go }), nullptr, false }, { TEXT("place"), 1.6f, Keys({ Go }), nullptr, false },
			{ TEXT("back"), 1.2f, [this] { Then([this] { Round->SetBuilding(false); }); }, [this] { return !Round->IsBuilding(); }, false },
			{ TEXT("wave"), 11.f, [this] { Press(EKeys::Enter); bDrive = true; }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
			{ TEXT("won"), 7.f, [this] { Round->SkipTo(Round->WaveCount()); Round->StartWave(); Round->SkipQueue(); }, Is(EMenu::Result), false },
			{ TEXT("garage"), 1.8f, [this] { bDrive = false; Press(EKeys::Three); }, Is(EMenu::Garage), false },
			{ TEXT("buy"), 1.6f, Keys({ Go }), nullptr, false }, { TEXT("more"), 1.6f, [this] { Point("Engine"); Press(EKeys::Enter); }, nullptr, false }, { TEXT("end"), 1.6f, [this] { Point("Tires"); Press(EKeys::Enter); }, [this] { return Me().Level("Buggy", "Tires") > 0; }, false } };
		return;
	}
	const FKey Down = EKeys::Down, Left = EKeys::Left, Right = EKeys::Right, Enter = EKeys::Enter, Esc = EKeys::Escape;

	// The normal pointer: there in every menu, gone while driving.
	const auto Pointer = [this] { return Player->bShowMouseCursor && Player->CurrentMouseCursor == EMouseCursor::Default; };
	// In the middle of a settings row sits its left arrow, so those get clicked on their name.
	const auto Aside = [](FName Id) { return Id.ToString().StartsWith(TEXT("Row_")) ? FVector2f(330.f, 0.f) : FVector2f::ZeroVector; };
	if (Name == TEXT("mouse"))
	{
		// From the title into a round, through the settings and back, with nothing but clicks.
		const auto ClickOn = [this, Aside](FName Id) { return TFunction<void()>([this, Aside, Id] { Then([this, Aside, Id]
		{
			const FVector2f M = Menu->Spots.MiddleOf(Id) - Aside(Id);
			Menu->MouseMoved(M * Player->ViewScale() * Menu->Fit);
			for (const EInputEvent E : { IE_Pressed, IE_Released }) Player->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftMouseButton, E, E == IE_Pressed ? 1.f : 0.f));
		}); }); };
		const auto Num = [](FName Key) { return FGameSettings::Get().Num(Key); };
		Stops = {
			{ TEXT("title"), 1.5f, [] {}, [this, Pointer] { return Pointer() && Menu->Current() == EMenu::Title; } },
			{ TEXT("play"), 1.4f, ClickOn("Play"), [this, Pointer] { return Pointer() && Menu->Current() == EMenu::Map; } },
			{ TEXT("a_map"), .8f, ClickOn("Map0"), [this, Pointer] { return Pointer() && Menu->Current() == EMenu::Map && Menu->Spots.Is(Menu->LastLevel()); } },
			{ TEXT("hard"), .8f, ClickOn("Hard2"), [this, Pointer] { return Pointer() && Menu->Current() == EMenu::Towers && Menu->Pick.Difficulty == "Hard"; } },
			{ TEXT("back"), .8f, ClickOn("Home"), [this] { return Menu->Current() == EMenu::Map && Menu->LastLevel() == "Hard2"; } },
			{ TEXT("towers"), .8f, ClickOn("Hard0"), [this, Pointer] { return Pointer() && Menu->Current() == EMenu::Towers && Menu->Pick.Difficulty == "Easy"; } },
			{ TEXT("driving"), 1.f, ClickOn("Go"), [this] { return !Menu->IsOpen() && !Player->bShowMouseCursor && Round->DifficultyName() == "Easy"; } },
			{ TEXT("building"), 1.2f, [this] { Round->SetBuilding(true); }, [this, Pointer] { return Pointer() && Round->IsBuilding(); } },
			{ TEXT("loot"), 1.6f, [this] { Round->SetBuilding(false); Round->StartWave(); Round->Loot()->Open(); }, [this, Pointer] { return Pointer() && Round->IsPicking(); } },
			{ TEXT("pause"), .8f, Keys({ Esc }), [this, Pointer] { return Pointer() && Menu->Current() == EMenu::Pause; } },
			{ TEXT("settings"), .6f, ClickOn("Settings"), [this, Pointer] { return Pointer() && Menu->Current() == EMenu::Settings; } },
			{ TEXT("picture"), .6f, ClickOn("Page3"), [this] { return Menu->Tabs == 3; } },
			{ TEXT("res_list"), .6f, ClickOn("Row_res"), [this] { return Menu->ListOf == "res"; } },
			// Picking one changes nothing yet. In borderless it also means full screen.
			{ TEXT("res_picked"), .6f, [this, ClickOn, Num] { KillsWas = Num("res"); Left2 = Num("mode"); const FSettingRow* R = FGameSettings::Get().Row("res"); const int32 V = Menu->Wanted("res"); const int32 i = R->Options.IndexOfByPredicate([V](const auto& O) { return O.Key != V; }); ClickOn(FName(*FString::Printf(TEXT("Opt_%d"), i)))(); }, [this, Num] { return Menu->ListOf.IsNone() && !Menu->bAsking && Menu->Draft.Num() > 0 && Menu->Wanted("mode") != 1 && Num("res") == KillsWas && Num("mode") == (int32)Left2; } },
			{ TEXT("mode_list"), .6f, ClickOn("Row_mode"), [this] { return Menu->ListOf == "mode"; } },
			{ TEXT("mode_picked"), .6f, ClickOn("Opt_2"), [this, Num] { return Menu->Wanted("mode") == 2 && !Menu->bAsking && Num("mode") == (int32)Left2; } },
			{ TEXT("used"), .8f, ClickOn("Use"), [this, Num] { return Menu->bAsking && Menu->Draft.IsEmpty() && Num("mode") == 2; } },
			{ TEXT("went_back"), 10.5f, [] {}, [this, Num] { return !Menu->bAsking && Num("res") == KillsWas && Num("mode") == (int32)Left2; } },
			{ TEXT("leave"), .6f, ClickOn("Leave"), Is(EMenu::Pause), false },
			{ TEXT("resume"), .8f, ClickOn("Resume"), [this, Pointer] { return !Menu->IsOpen() && Pointer(); /* the chest is still open */ }, false },
			{ TEXT("end"), 6.f, [this, Finish] { Menu->StartRound(); /* closes the chest */ Finish(true)(); }, [this, Pointer] { return Pointer() && (Menu->Current() == EMenu::Result || Menu->Current() == EMenu::Meet); } },
			{ TEXT("gamepad"), .5f, Keys({ EKeys::Gamepad_LeftThumbstick }), [this] { return !Player->bShowMouseCursor; }, false } };
		return;
	}
	if (Name == TEXT("merge"))
	{
		// What a player sees around a merge: the sign over the two towers, the offer, the big sign afterwards, and what the menu says from then on.  -Merges=CarWash+SpeedTrap
		FString Given = TEXT("CarWash+SpeedTrap+GoodCoachBadCoach");
		FParse::Value(FCommandLine::Get(), TEXT("Merges="), Given);
		TArray<FString> Wanted;
		Given.ParseIntoArray(Wanted, TEXT("+"));
		const auto Half = [this]() -> ATowerActor* { for (ATowerActor* T : Round->AllTowers()) if (T && !MergedTowers::IsMerged(*T)) return T; return nullptr; };
		Stops = { { TEXT("start"), 1.5f, [this] { FMerged::bAnyRound = true; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false } };
		for (const FString& One : Wanted)
		{
			const FName Which(*One);
			Stops.Add({ One + TEXT("_sign"), 2.5f, [this, Which, Half]
			{
				Round->Restart(); Round->Xp = 100000;
				const TOptional<FMergeInfo> M = MergedTowers::Info(Which);
				if (!M) return;
				const TArray<FTowerSite>& Sites = Round->Map().Sites;
				for (int32 a = 0; a < Sites.Num() && !Half(); ++a) for (int32 b = 0; b < Sites.Num(); ++b)
				{
					if (a == b || !Sites[a].Group || Sites[a].Group != Sites[b].Group || FVector::Dist2D(Sites[a].Where, Sites[b].Where) > 2200. || !Round->Fits(a, M->From[0]) || !Round->Fits(b, M->From[1])) continue;
					for (ATowerActor* T : { Round->Build(a, M->From[0]), Round->Build(b, M->From[1]) }) if (T) while (T->Tier[0] < 6 && Round->PayUpgrade(*T, 0)) {}
					break;
				}
				Round->SetBuilding(true);
				Then([this, Half] { if (const ATowerActor* T = Half()) Player->Screens()->TestPick(NAME_None, FVector2f(FVector2D(T->GetActorLocation()))); });
			}, [this, Half] { ATowerActor* Other = nullptr; FMergeInfo Becomes; const ATowerActor* T = Half(); return T && MergedTowers::Offered(*Round, *T, Other, Becomes); } });
			Stops.Add({ One + TEXT("_offer"), 1.5f, [this, Half] { if (ATowerActor* T = Half()) { Player->Screens()->Select(T, 0); Player->Screens()->TestFocus("Merge"); } }, [this] { return Player->Screens()->IsBoardOpen(); } });
			Stops.Add({ One + TEXT("_merged"), 1.6f, Keys({ EKeys::Enter }), [this, Half] { const ATowerActor* T = Half(); return T && MergedTowers::Whole(*Round, *T); } });
			Stops.Add({ One + TEXT("_after"), 1.5f, [this, Half] { Press(EKeys::Enter); Then([this, Half] { if (ATowerActor* T = Half()) Player->Screens()->Select(T, 0); }); }, [this] { return Player->Screens()->IsBoardOpen(); } });
		}
		Stops.Add({ TEXT("over"), .5f, [this] { FMerged::bAnyRound = false; Round->SetBuilding(false); Round->Restart(); }, [this] { return Round->AllTowers().IsEmpty(); }, false });
		return;
	}
	if (Name == TEXT("pointer"))
	{
		// For Tools/Test-Pointer.ps1, which reads these lines and moves the real mouse of Windows: look here, click there, or make sure it's gone.
		const auto Tell = [this, Aside](const TCHAR* What, FName Id) { return TFunction<void()>([this, Aside, What, Id]
		{
			for (int32 i = 0; i < 12; ++i) Then([] {}); // the page has to be on the screen first
			Then([this, Aside, What, Id] { const FVector2f M = Id.IsNone() ? FVector2f(Menu->W, Menu->H) * .5f : Menu->Spots.MiddleOf(Id) - Aside(Id); UE_LOG(LogTemp, Display, TEXT("POINTER: %s %.4f %.4f"), What, M.X / Menu->W, M.Y / Menu->H); });
		}); };
		Stops = {
			{ TEXT("title"), 3.f, Tell(TEXT("look"), NAME_None), Pointer, false },
			{ TEXT("play"), 8.f, Tell(TEXT("click"), "Play"), Is(EMenu::Map), false, true }, { TEXT("map"), 3.f, Tell(TEXT("look"), NAME_None), Pointer, false },
			{ TEXT("a_map"), 8.f, Tell(TEXT("click"), "Map0"), [this] { return Menu->Spots.Is(Menu->LastLevel()); }, false, true }, { TEXT("how_hard"), 3.f, Tell(TEXT("look"), NAME_None), Pointer, false },
			{ TEXT("hard"), 8.f, Tell(TEXT("click"), "Hard2"), Is(EMenu::Towers), false, true }, { TEXT("towers"), 3.f, Tell(TEXT("look"), NAME_None), Pointer, false },
			{ TEXT("start"), 8.f, Tell(TEXT("click"), "Go"), [this] { return !Menu->IsOpen(); }, false, true }, { TEXT("driving"), 3.f, Tell(TEXT("gone"), NAME_None), [this] { return !Player->bShowMouseCursor; }, false },
			{ TEXT("building"), 4.f, [this, Tell] { Round->SetBuilding(true); Tell(TEXT("look"), NAME_None)(); }, Pointer, false },
			{ TEXT("loot"), 4.f, [this, Tell] { Round->SetBuilding(false); Round->StartWave(); Round->Loot()->Open(); Tell(TEXT("look"), NAME_None)(); }, Pointer, false },
			{ TEXT("pause"), 3.f, [this, Tell] { Press(EKeys::Escape); Tell(TEXT("look"), NAME_None)(); }, Pointer, false },
			{ TEXT("settings"), 8.f, Tell(TEXT("click"), "Settings"), Is(EMenu::Settings), false, true }, { TEXT("picture"), 8.f, Tell(TEXT("click"), "Page3"), [this] { return Menu->Tabs == 3; }, false, true },
			{ TEXT("res_list"), 8.f, Tell(TEXT("click"), "Row_res"), [this] { return Menu->ListOf == "res"; }, false, true }, { TEXT("list"), 3.f, Tell(TEXT("look"), NAME_None), Pointer, false },
			{ TEXT("end"), 8.f, [this, Tell, Finish] { Menu->StartRound(); Finish(true)(); for (int32 i = 0; i < 40; ++i) Then([] {}); Tell(TEXT("look"), NAME_None)(); }, Pointer, false } };
		return;
	}
	if (Name == TEXT("hurry") || Name == TEXT("pad"))
	{
		const bool bPad = Name == TEXT("pad");
		const FKey Go = bPad ? EKeys::Gamepad_FaceButton_Bottom : Enter;
		Stops = {
			{ TEXT("title"), 1.5f, [] {}, Is(EMenu::Title) },
			{ TEXT("play"), .9f, [this, Go] { Began = FPlatformTime::Seconds(); Press(Go); }, Is(EMenu::Map) },
			{ TEXT("map"), .2f, Keys({ Go }), [this] { return Menu->Current() == EMenu::Map && Menu->Spots.Is(Menu->LastLevel()); } },
			{ TEXT("towers"), .2f, Keys({ Go }), Is(EMenu::Towers) },
			{ TEXT("driving"), .5f, Keys({ Go }), [this] { UE_LOG(LogTemp, Display, TEXT("MENU: from the title to driving in %.1f s"), FPlatformTime::Seconds() - Began); return !Menu->IsOpen() && !GetWorld()->IsPaused(); } } };
		if (bPad) Stops.Append({
			{ TEXT("build"), 1.f, Keys({ EKeys::Gamepad_FaceButton_Top }), [this] { return Round->IsBuilding(); } },
			{ TEXT("back"), .8f, Keys({ EKeys::Gamepad_FaceButton_Top }), [this] { return !Round->IsBuilding(); } },
			{ TEXT("pause"), .8f, Keys({ EKeys::Gamepad_Special_Right }), Is(EMenu::Pause) },
			{ TEXT("settings"), .8f, Keys({ EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_DPad_Down, Go }), Is(EMenu::Settings) },
			{ TEXT("settings_buttons"), .6f, Keys({ EKeys::Gamepad_RightShoulder, EKeys::Gamepad_RightShoulder }), Is(EMenu::Settings) },
			{ TEXT("out"), .6f, Keys({ EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_FaceButton_Right }), [this] { return !Menu->IsOpen(); } } });
		return;
	}
	if (Name == TEXT("load") || Name == TEXT("damaged"))
	{
		const bool bBroken = Name == TEXT("damaged");
		Stops = {
			{ TEXT("title"), 2.f, [] {}, [this, bBroken] { return Me().Points() == 777 && Me().Level("Buggy", "Engine") == 2 && Me().HasWon("Coast", "Hard") && Me().Rounds() == 2 && Me().Loadout().Difficulty == "Hard" && Me().Notice.IsEmpty() != bBroken; } },
			{ TEXT("settings"), .5f, [] {}, [] { const FGameSettings& S = FGameSettings::Get(); return S.Num("shake") == 40 && S.KeyOf(EAct::Boost, false) == EKeys::F; } } };
		return;
	}
	if (Name == TEXT("cart"))
	{
		// A save that somebody put into -ProfileDir. -CartWheels says how many of the shopping cart's wheels it has, and -NoCart that it doesn't own the cart.
		int32 Wheels = 0;
		FParse::Value(FCommandLine::Get(), TEXT("CartWheels="), Wheels);
		const bool bOwned = !FParse::Param(FCommandLine::Get(), TEXT("NoCart"));
		Stops = {
			{ TEXT("opens"), 2.f, [] {}, [this, Wheels, bOwned] { return Me().Notice.IsEmpty() && Me().Points() == 777 && Me().Owns("Car", "ShoppingCart") == bOwned && AFinds::WheelsFound(Round) == Wheels; } },
			{ TEXT("driver"), 1.4f, [this] { Menu->Open(EMenu::Ride); Point("Driver0"); }, [this] { return !Menu->bCarInfo; } },
			{ TEXT("tile"), 1.4f, [this] { Point("Car15"); }, [this, bOwned] { return bOwned == (Menu->bCarInfo && Menu->ShownCar == 15); } },
			{ TEXT("book"), 1.4f, [this] { Menu->OpenBook(5); }, Is(EMenu::Book) } };
		if (!bOwned) return;
		Stops.Append(TArray<FStop>{
			{ TEXT("picked"), .8f, [this] { Menu->Pick.Car = "Buggy"; Menu->Open(EMenu::Ride); Point("Car15"); Press(EKeys::Enter); }, [this] { return Menu->Pick.Car == "ShoppingCart" && Me().Points() == 777; } },
			{ TEXT("garage"), 1.4f, [this] { Menu->Open(EMenu::Garage); }, Is(EMenu::Garage) },
			{ TEXT("round"), 2.5f, [this] { Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Round->Car() && Round->Car()->Model().Name == "ShoppingCart"; } },
			{ TEXT("kept"), .5f, [] {}, [this, Wheels] { return Me().Loadout().Car == "ShoppingCart" && AFinds::WheelsFound(Round) == Wheels; }, false } });
		return;
	}
	if (Name == TEXT("save"))
	{
		Stops = {
			{ TEXT("start"), 1.5f, [this] { Me().StartFresh(); Menu->Open(EMenu::Title); }, [this] { return Me().Points() == 0 && Menu->Current() == EMenu::Title; } },
			{ TEXT("hard"), 1.f, [this] { Menu->Open(EMenu::Map); Menu->Pick.Difficulty = "Hard"; Menu->StartRound(); }, [this] { return !Menu->IsOpen() && Round->DifficultyName() == "Hard"; } },
			// For playing, for every wave, for winning, for the first time and for bosses, all times the difficulty.
			{ TEXT("won"), 3.5f, Finish(true), [this] { const auto Pays = [](const TCHAR* What) { return FGameData::Get().Table("garage_points").Get(What).Int("Points"); }; int32 Boss = 0; for (const FWaveInfo& W : Round->AllWaves()) for (const FWaveGroup& G : W.Groups) if (FGameData::Get().Enemy(G.Enemy).bBoss) Boss += Pays(W.Number < Round->WaveCount() ? TEXT("MidBoss") : TEXT("EndBoss")); const int32 Want = FMath::RoundToInt((Pays(TEXT("RoundPlayed")) + Pays(TEXT("WaveCleared")) * Round->WaveCount() + Boss + Pays(TEXT("Win")) + Pays(TEXT("FirstWinOnMap"))) * FGameData::Get().Table("difficulties").Get("Hard").Num("GaragePoints")); if (Me().Points() != Want) UE_LOG(LogTemp, Warning, TEXT("MENU: %d points, expected %d"), Me().Points(), Want); return Menu->Current() == EMenu::Result && Me().Points() == Want; } },
			{ TEXT("bought"), .6f, [this] { const auto Costs = [](FName Level) { return FGameData::Get().Table("garage_upgrades").Get(Level).Int("Cost"); }; Menu->Open(EMenu::Garage); Me().SetPoints(777 + Costs("Buggy_Engine_1") + Costs("Buggy_Engine_2")); Menu->BuyPart("Engine", FVector2f(900, 500)); Menu->BuyPart("Engine", FVector2f(900, 500)); }, [this] { return Me().Points() == 777 && Me().Level("Buggy", "Engine") == 2; } },
			// A full disk: the points stay, a sign says so, and it's saved as soon as there is room.
			{ TEXT("disk_full"), .8f, [this] { FSafeFile::bPretendFull = true; Me().SetPoints(778); }, [this] { return Me().bUnsaved && Me().Points() == 778; } },
			{ TEXT("disk_again"), 6.f, [this] { FSafeFile::bPretendFull = false; }, [this] { return !Me().bUnsaved; }, false },
			{ TEXT("points_again"), .3f, [this] { Me().SetPoints(777); }, [this] { return !Me().bUnsaved; }, false },
			// Won in the air and in the middle of a repair: nobody keeps flying, and nobody stays parked.
			{ TEXT("fly_end"), 1.f, [this] { Menu->StartRound(); Round->StartWave(); Round->SkipQueue(); Round->HurtCar(30.f); Round->Car()->HoldAt(Round->Car()->GetActorLocation()); Round->Car()->SetAir(.5f, true); Round->HurtTank(1000000.f, FVector::ZeroVector); }, [this] { return Round->IsOver() && Round->Car()->IsFree(); }, false },
			{ TEXT("garage_again"), .6f, [this] { Menu->Open(EMenu::Garage); }, Is(EMenu::Garage), false },
			{ TEXT("settings"), .5f, [this] { FGameSettings::Get().Set("shake", 40, GetWorld()); FGameSettings::Get().Bind(EAct::Boost, false, EKeys::F); }, [] { return FGameSettings::Get().KeyOf(EAct::Boost, false) == EKeys::F; } } };
		return;
	}

	Stops = {
		{ TEXT("title_first"), 3.f, [] {}, Is(EMenu::Title) },
		{ TEXT("title_honk"), .35f, Keys({ EKeys::H }), Is(EMenu::Title) },
		{ TEXT("title_quit"), .8f, Keys({ Esc }), [this] { return Menu->bAsking; } },
		{ TEXT("title_credits"), .8f, [this] { Press(EKeys::Escape); Point("Credits"); Press(EKeys::Enter); }, [this] { return Menu->bCredits && !Menu->bAsking; } },
		{ TEXT("map"), 1.4f, [this] { Press(EKeys::Escape); Point("Play"); Press(EKeys::Enter); }, Is(EMenu::Map) },
		{ TEXT("map_locked"), .6f, Keys({ Right }), [this] { return Menu->ShownMap == 1; } },
		{ TEXT("how_hard"), .8f, Keys({ Left, Enter }), [this] { return Menu->Current() == EMenu::Map && Menu->Spots.Is("Hard1"); } },
		{ TEXT("compare"), .8f, [this] { Point("Compare"); Press(EKeys::Enter); }, Is(EMenu::Hard) },
		{ TEXT("hard_easy"), .5f, Keys({ Left, Left, EKeys::Up, Down }), [this] { return Menu->Spots.Is("Hard0") && Menu->Pick.Difficulty == "Medium"; }, false },
		{ TEXT("hard_hard"), .6f, Keys({ Right, Right, Right, Right }), [this] { return Menu->Spots.Is("Hard2") && Menu->Pick.Difficulty == "Medium"; } },
		{ TEXT("hard_back"), .4f, Keys({ Esc }), Is(EMenu::Map), false },
		{ TEXT("picked_hard"), .6f, Keys({ Enter, Down, Enter }), [this] { return Menu->Current() == EMenu::Towers && Menu->Pick.Difficulty == "Hard"; } },
		{ TEXT("ride"), .8f, [this] { Point("Garage"); Press(EKeys::Enter); Press(EKeys::Q); }, [this] { return Menu->Current() == EMenu::Ride && Menu->Pick.Difficulty == "Hard"; } },
		{ TEXT("ride_locked"), .6f, [this] { for (int32 i = 0; i < 6; ++i) Press(EKeys::Right); Press(EKeys::Enter); }, [this] { return Menu->Pick.Driver == "NanaNitro"; } },
		{ TEXT("ride_car"), .6f, [this] { Point("Car1"); }, [this] { return Menu->bCarInfo; } },
		// The shop, with a truck that counts as finished for the moment.
		{ TEXT("car_poor"), .7f, [this] { UProfile::Pretend = { "MonsterTruck", "Motorcycle" }; Me().SetPoints(1250); Point("Car2"); Press(EKeys::Enter); }, [this] { return !Menu->bAsking && !Me().Owns("Car", "MonsterTruck") && Me().Points() == 1250; } },
		{ TEXT("car_ask"), .7f, [this] { Me().SetPoints(3640); Press(EKeys::Enter); }, [this] { return Menu->bAsking; } },
		{ TEXT("car_no"), .3f, Keys({ Esc }), [this] { return !Menu->bAsking && Me().Points() == 3640; }, false },
		{ TEXT("car_bought"), .5f, [this] { Point("Car2"); Press(EKeys::Enter); Then([this] { Menu->Answer(true); }); }, [this] { return Me().Points() == 3640 - FGameData::Get().Table("cars").Get("MonsterTruck").Int("UnlockCost") && Me().CanUse("Car", "MonsterTruck") && Menu->Pick.Car == "MonsterTruck"; } },
		{ TEXT("car_garage"), 1.f, [this] { Menu->Open(EMenu::Garage); }, [this] { return Me().Level("MonsterTruck", "Engine") == 0; } },
		{ TEXT("car_garage_2"), 1.f, [this] { Me().Unlock("Car", "Motorcycle"); Menu->Pick.Car = "Motorcycle"; Menu->Open(EMenu::Garage); }, [this] { return Menu->Current() == EMenu::Garage && Menu->Pick.Car == "Motorcycle"; } },
		{ TEXT("car_back"), .5f, [this] { UProfile::Pretend.Reset(); Me().ReturnCars(); Me().SetPoints(0); Menu->Pick.Car = "Buggy"; Menu->Open(EMenu::Ride); }, [this] { return !Me().Owns("Car", "MonsterTruck"); }, false },
		{ TEXT("towers"), 1.f, Keys({ Esc, Esc }), Is(EMenu::Towers) },
		{ TEXT("towers_three"), .6f, [this] { Point("Tower2"); Press(EKeys::Enter); }, [this] { return Menu->Pick.Towers.Num() == 3; } },
		{ TEXT("garage_poor"), 1.f, [this] { Press(EKeys::Enter); Point("Garage"); Press(EKeys::Enter); }, [this] { return Menu->Current() == EMenu::Garage && Menu->Pick.Towers.Num() == 4; } },
		{ TEXT("garage"), 1.2f, [this] { Me().SetPoints(640); }, [this] { return Me().CanAfford("Buggy") == 4; } },
		{ TEXT("garage_bought"), .3f, [this] { Point("Engine"); Press(EKeys::Enter); }, [this] { return Me().Level("Buggy", "Engine") == 1 && Me().Points() == 640 - FGameData::Get().Table("garage_upgrades").Get("Buggy_Engine_1").Int("Cost"); } },
		{ TEXT("garage_full"), 1.6f, [this] { Me().SetPoints(100000); for (int32 i = 0; i < 12; ++i) Menu->BuyPart("Tires", FVector2f(1500, 700)); Me().SetPoints(2550); }, [this] { return Me().Level("Buggy", "Tires") == 10; } },
		{ TEXT("settings_comfort"), .8f, [this] { Menu->Open(EMenu::Title); Menu->OpenSettings(); }, Is(EMenu::Settings) },
		{ TEXT("settings_slider"), .6f, Keys({ Left, Left, Left }), [] { return FGameSettings::Get().Num("shake") == 70; } },
		{ TEXT("settings_driving"), .6f, Keys({ EKeys::E }), [this] { return Menu->Tabs == 1; } },
		{ TEXT("settings_buttons"), .6f, Keys({ EKeys::E }), [this] { return Menu->Tabs == 2; } },
		// E uses the item in a race, so boost can't have it. Neither may drifting end up there because somebody swaps.
		{ TEXT("settings_race"), .6f, [this] { Menu->Listen(EAct::Boost, false); Press(EKeys::E); }, [this] { return Menu->bListening && !Menu->ListenNote.IsEmpty() && FGameSettings::Get().KeyOf(EAct::Boost, false) == EKeys::LeftShift; } },
		{ TEXT("settings_swap"), .6f, [this] { Press(EKeys::Escape); Then([this] { Menu->Listen(EAct::Item2, false); }); Press(EKeys::SpaceBar); }, [this] { return Menu->bListening && !Menu->bAsking && !Menu->ListenNote.IsEmpty() && FGameSettings::Get().KeyOf(EAct::Item2, false) == EKeys::E; }, false },
		{ TEXT("settings_listen"), .6f, [this] { Press(EKeys::Escape); Point("Key_4_0"); Press(EKeys::Enter); }, [this] { return Menu->bListening; } },
		{ TEXT("settings_taken"), .8f, Keys({ EKeys::SpaceBar }), [this] { return Menu->bAsking && !Menu->bListening; } },
		{ TEXT("settings_swapped"), .5f, [this] { Menu->Answer(true); }, [] { const FGameSettings& S = FGameSettings::Get(); return S.KeyOf(EAct::Boost, false) == EKeys::SpaceBar && S.KeyOf(EAct::Drift, false) == EKeys::LeftShift; } },
		{ TEXT("settings_reset"), .8f, Keys({ EKeys::R }), [this] { return !Menu->bAsking && FGameSettings::Get().KeyOf(EAct::Boost,false) == EKeys::LeftShift; } },
		{ TEXT("settings_picture"), .6f, [this] { Press(EKeys::E); }, [this] { return Menu->Tabs == 3 && FGameSettings::Get().KeyOf(EAct::Boost, false) == EKeys::LeftShift; } },
		{ TEXT("settings_sound"), .6f, Keys({ EKeys::E }), [this] { return Menu->Tabs == 4; } },
		{ TEXT("drive"), 2.f, [this] { Press(EKeys::Escape); Then([this] { Menu->Open(EMenu::Towers); }); Press(EKeys::Enter); }, [this] { return !Menu->IsOpen() && !GetWorld()->IsPaused() && Round->HasSetup(); } },
		{ TEXT("drive_fight"), 6.f, [this] { Round->bEndlessHealth = true; /* nobody fights them, and the tank has to be there until the wave ends */ Round->StartWave(); Round->DropSurfers(50); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; } },
		// A chest is open: pausing leaves the pick alone, and nobody builds in the middle of it.
		{ TEXT("loot"), 1.6f, [this] { Round->Loot()->Open(); }, [this] { return Round->IsPicking() && GetWorld()->IsPaused(); } },
		{ TEXT("loot_pause"), .8f, Keys({ Esc, EKeys::B }), [this] { return Menu->Current() == EMenu::Pause && Round->IsPicking() && !Round->IsBuilding(); } },
		{ TEXT("loot_back"), .8f, Keys({ Esc }), [this] { return !Menu->IsOpen() && Round->IsPicking() && GetWorld()->IsPaused(); } },
		{ TEXT("loot_taken"), 2.6f, Keys({ Enter }), [this] { return !Round->IsPicking() && !GetWorld()->IsPaused(); } },
		// A chest waits while you build.
		{ TEXT("chest"), 1.6f, [this] { Round->Loot()->DropAhead(); }, [this] { if (Round->Loot()->Chests().Num()) ChestTime = Round->Loot()->SecondsLeft(Round->Loot()->Chests().Last()); return ChestTime > 5.f; } },
		{ TEXT("chest_build"), 3.f, Keys({ EKeys::B }), [this] { return Round->IsBuilding() && Round->Loot()->Chests().Num() && FMath::Abs(Round->Loot()->SecondsLeft(Round->Loot()->Chests().Last()) - ChestTime) < .9f; } },
		{ TEXT("chest_back"), 2.4f, Keys({ EKeys::B }), [this] { return !Round->IsBuilding(); } },
		// The piece of road for a square, and how it changes from tower to tower.
		{ TEXT("reach"), 1.2f, [this] { Round->SetBuilding(true); }, [this] { return Round->IsBuilding(); } },
		{ TEXT("reach_card"), .8f, Keys({ Enter }), [this] { return Round->IsBuilding(); } },
		{ TEXT("reach_next"), .8f, Keys({ Right }), [this] { return Round->IsBuilding(); } },
		{ TEXT("reach_out"), 2.6f, [this] { Then([this] { Round->SetBuilding(false); }); }, [this] { return !Round->IsBuilding(); }, false },
		// The wave ends: who got through, and what helped.
		{ TEXT("story"), 2.4f, [this] { Round->HurtTank(1000000.f, FVector::ZeroVector, TEXT("KiteSurfer")); Round->bEndlessHealth = false; for (FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead) Round->Crowd()->Hurt(S, S.MaxHealth * .5f, { INDEX_NONE, "PersonalWave" }); Round->SkipQueue(); Round->Crowd()->Clear(); }, [this] { const FWaveStory& S = Round->LastWave(); return Round->GetPhase() == ERoundPhase::Ready && S.Worst == "KiteSurfer" && S.WorstShare > .5f && S.Best == "PersonalWave"; } },
		{ TEXT("next_wave"), 1.f, [this] { Round->StartWave(); }, [this] { return Round->GetPhase() == ERoundPhase::Fighting; }, false },
		{ TEXT("pause"), .9f, Keys({ Esc }), [this] { return Menu->Current() == EMenu::Pause && GetWorld()->IsPaused(); } },
		{ TEXT("pause_settings"), .6f, Keys({ Down, Down, Down, Enter }), Is(EMenu::Settings) },
		{ TEXT("pause_leave"), .8f, [this] { Press(EKeys::Escape); Point("LeaveRound"); Press(EKeys::Enter); }, [this] { return Menu->bAsking; } },
		{ TEXT("count"), .5f, Keys({ Esc, Esc }), [this] { return Round->CountDown() > 0.f && !Menu->IsOpen(); } },
		{ TEXT("after_count"), 3.f, [] {}, [this] { return Round->CountDown() <= 0.f && !GetWorld()->IsPaused(); } },
		// Leaving in the middle of a pick, and the next chest is a fresh one.
		{ TEXT("loot_left"), 1.8f, [this] { Round->Loot()->Open(); Then([this] { Press(EKeys::Escape); Point("LeaveRound"); Press(EKeys::Enter); Then([this] { Menu->Answer(true); }); }); }, [this] { return Menu->Current() == EMenu::Title && !Round->IsPicking(); } },
		{ TEXT("loot_next"), 1.8f, [this] { Menu->StartRound(); if (Menu->bAsking) Menu->Answer(true); Round->StartWave(); Round->Loot()->Open(); }, [this] { return !Menu->IsOpen() && Round->IsPicking() && Round->Loot()->Offers().Num() > 0; } },
		{ TEXT("loot_next_taken"), 2.6f, Keys({ Enter }), [this] { return !Round->IsPicking() && !GetWorld()->IsPaused(); } },
		{ TEXT("lost_tank"), 4.f, Finish(false), Is(EMenu::Result) },
		{ TEXT("again"), 1.f, Keys({ Enter }), [this] { return !Menu->IsOpen() && Round->Wave() == 0; } },
		{ TEXT("lost_car"), 4.f, Finish(false, true), Is(EMenu::Result) },
		{ TEXT("won"), 5.f, [this, Finish] { Press(EKeys::Enter); Then(Finish(true)); }, [this] { return Menu->Current() == EMenu::Result && Me().HasWon("Coast", "Hard"); } },
		{ TEXT("won_garage"), 1.f, Keys({ EKeys::Three }), Is(EMenu::Garage) },
		{ TEXT("map_won"), 1.3f, [this] { Press(EKeys::Escape); Point("Play"); Press(EKeys::Enter); }, Is(EMenu::Map) },
		{ TEXT("map_race"), .6f, Keys({ Right }), [this] { return Menu->ShownMap == 1; } },
		{ TEXT("title_back"), 1.f, Keys({ Esc }), Is(EMenu::Title) } };
}

/** Toward the closest surfer, and through the crowd. */
void AMenuTest::Drive()
{
	ABuggyPawn* Car = Player.IsValid() ? Cast<ABuggyPawn>(Player->GetPawn()) : nullptr;
	if (!Car || !Round) return;
	FBuggyInput In;
	if (bDrive && Round->Crowd())
	{
		const FVector Me2 = Car->GetActorLocation();
		const FSurfer* Best = nullptr;
		for (const FSurfer& S : Round->Crowd()->Surfers) if (!S.bDead && (!Best || FVector::DistSquared2D(S.Pos, Me2) < FVector::DistSquared2D(Best->Pos, Me2))) Best = &S;
		const float Turn = Best ? FMath::FindDeltaAngleDegrees(Car->GetActorRotation().Yaw, (Best->Pos - Me2).Rotation().Yaw) : 0.f;
		In.Steer = FMath::Clamp(Turn / 25.f, -1.f, 1.f);
		In.Throttle = FMath::Abs(Turn) > 70.f ? .5f : 1.f;
		In.bBoost = Best && FMath::Abs(Turn) < 10.f && FVector::Dist2D(Best->Pos, Me2) > 4000.f;
	}
	Car->bAutoDrive = true;
	Car->AutoInput = In;
	// Drove into a chest: a look at the three signs, and then the first one.
	Picking = Round->IsPicking() ? Picking + FApp::GetDeltaTime() : 0.;
	if (Picking > 2.2) { Picking = 0.; Press(EKeys::Enter); }
}

void AMenuTest::FillRunaway()
{
	const auto Sup = [this] { return ASurprises::Of(Round); };
	Stops = {
		{ TEXT("start"), 1.5f, [this] { ARoundGame::Mode = "Normal"; Menu->Pick.Map = "Coast"; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("runaway_arrow"), 4.f, [this, Sup]
		{
			Round->SkipTo(12);
			// WakeNow spawns the runaway chest directly without PutAhead dropping an unrelated normal chest whose arrow would confound ArrowsDrawn.
			if (ASurprises* S = Sup()) S->Chest.WakeNow(*Round);
			if (ABuggyPawn* Car = Round->Car()) Car->PlaceAt(Car->GetActorLocation(), -Car->GetActorForwardVector(), 0.f);
		}, [this, Sup] { FVector At; const ASurprises* S = Sup(); return S && S->Chest.IsRunning() && ASurprises::Arrow(Round, At) && SRoundScreens::ArrowsDrawn > 0; }, true, true },
		{ TEXT("runaway_caught"), 3.f, [this, Sup] { if (ASurprises* S = Sup()) S->Chest.CatchNow(*Round); },
			[this, Sup] { FVector At; const ASurprises* S = Sup(); return S && !S->Chest.IsRunning() && !ASurprises::Arrow(Round, At); }, true, true },
		{ TEXT("runaway_gone"), 8.f, [this, Sup]
		{
			Round->Restart(); Round->SkipTo(12);
			if (ASurprises* S = Sup()) { S->Chest.WakeNow(*Round); S->Chest.DigNow(*Round); }
		}, [this, Sup] { FVector At; const ASurprises* S = Sup(); return S && !S->Chest.IsRunning() && !S->Chest.IsSpilled() && !ASurprises::Arrow(Round, At) && SRoundScreens::ArrowsDrawn == 0; }, true, true },
	};
}

void AMenuTest::Tick(float)
{
	// A film has a clock of its own, so it plays at the right speed however long a frame took.
	if (Tape.IsOn()) { if (Menu) Tape.Frame(GetWorld()); Film += FApp::GetDeltaTime(); Sign::FilmTime = Film; Drive(); }
	// So do the pictures for somebody new, because a picture can take longer than a sign stays.
	const bool bWalk = (Name == TEXT("first") || Name == TEXT("newcomer")) && !Tape.IsOn();
	if (bWalk) { Film = Film > 0. ? Film + FApp::GetDeltaTime() : FSlateApplication::Get().GetCurrentTime(); Sign::FilmTime = Film; if (Menu) Drive(); }
	// A fixed-step ride can play several seconds during one real second, including the quiet time after building.
	const bool bRide = Name == TEXT("riders") && !Tape.IsOn();
	if (bRide) Film += FApp::GetDeltaTime();
	// What a test does in every picture, like steering. After the film's own driving, which would undo it.
	if (Always && Round) Always();
	const double Now = Tape.IsOn() || bWalk || bRide ? Film : FPlatformTime::Seconds();
	if (!Menu)
	{
		Player = Cast<ARoundController>(GetWorld()->GetFirstPlayerController());
		Menu = Player.IsValid() ? Player->Menu() : nullptr;
		Round = Player.IsValid() ? Player->GetRound() : nullptr;
		if (!Menu || !Menu->bPainted) { Menu = nullptr; return; }
		if (Name == TEXT("arrows")) FillArrows(); else Fill();
	}
	if (Typing.Num())
	{
		if (++Rest % 3 == 0) { const TFunction<void()> Do = Typing[0]; Typing.RemoveAt(0); Do(); }
		Since = Now;
		return;
	}
	if (NowAt >= 0)
	{
		FStop& S = Stops[NowAt];
		if (Now - Since < S.Seconds && !(S.bUntil && S.Check && S.Check()) && !(S.When && S.When())) return;
		if (!bShotTaken)
		{
			const bool bGood = !S.Check || S.Check();
			Failed += !bGood;
			if (!bGood && FirstFailure.IsEmpty()) FirstFailure = S.Name;
			UE_LOG(LogTemp, Display, TEXT("MENU: %-20s %s"), *S.Name, bGood ? TEXT("ok") : TEXT("FAILED"));
			if (S.bShot && FApp::CanEverRender()) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("MenuTests/%s_%02d_%s.png"), *Tag, NowAt, *S.Name), true, false);
			bShotTaken = true;
			Since = Now - S.Seconds + .12; // the picture is taken at the end of this frame
			return;
		}
	}
	if (++NowAt >= Stops.Num())
	{
		UE_LOG(LogTemp, Display, TEXT("MENU: %s, %d of %d stops ok"), Failed ? TEXT("FAILED") : TEXT("ALL GOOD"), Stops.Num() - Failed, Stops.Num());
		// A caller can check the exact run even when Shipping has no engine log.
		FString ResultFile;
		if (FParse::Value(FCommandLine::Get(), TEXT("MenuResult="), ResultFile) && !ResultFile.IsEmpty())
		{
			const bool Controls = Name == TEXT("controlcheck") || Name == TEXT("control137");
			const FString Result = Controls
				? FString::Printf(TEXT("{\"stops\":%d,\"failed\":%d,\"test\":\"%s\",\"firstFailure\":\"%s\"}\n"), Stops.Num(), Failed, *Name, *FirstFailure)
				: FString::Printf(TEXT("{\"stops\":%d,\"failed\":%d}\n"), Stops.Num(), Failed);
			if (!FFileHelper::SaveStringToFile(Result, *ResultFile, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)) ++Failed;
		}
		Tape.Stop();
		FPlatformMisc::RequestExitWithStatus(false, Failed ? 1 : 0);
		SetActorTickEnabled(false);
		return;
	}
	bShotTaken = false; Since = Now;
	if (Stops[NowAt].Do) Stops[NowAt].Do();
}
