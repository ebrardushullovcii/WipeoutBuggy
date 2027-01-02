// Included by the specials suite. It already has access to the game's internal state.
// Observe Play before asset lookup, and the two selected loops before the audio device.
namespace
{
	void GameplaySounds(bool bHaveMap)
	{
		if (!bHaveMap) { std::puts("        (no coast map here, so nothing was tried)"); return; }
		UWorld* W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), 11);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* Game = PC ? PC->GetRound() : nullptr;
		if (!Game) { Expect(false, "open a round for sound tests"); return; }
		ARoundGame& R = *Game;
		FRoundSetup Setup;
		Setup.Difficulty = "Medium"; Setup.Towers = { "WaterCannon", "GiantFan", "LightningTower" };
		R.UseSetup(Setup); R.Restart(); R.SkipTo(9); R.StartWave(); R.SkipQueue();
		ABuggyPawn& Car = *R.Car();
		ACrowd& C = *R.Crowd();
		USoundBoard& Board = *R.GetSounds();
		TMap<FName, int32> Calls;
		Board.Requested = [&](FName Name) { ++Calls.FindOrAdd(Name); };
		const auto Once = [&](const char* Family)
		{
			const int32 Count = Calls.FindRef(FName(Family));
			Expect(Count == 1, std::string(Family) + " expected once, requested " + std::to_string(Count) + " times");
		};
		const auto Clear = [&]
		{
			C.Clear(); C.PassTime(1.f);
			Board.EndRunAudio(); Calls.Reset();
		};
		const auto Add = [&](FName Name, double X = 600.) -> FSurfer&
		{
			FSurfer& S = C.Spawn(Name, 0, 30.f, 0.f, 100.f, 0.f);
			S.Pos = Car.GetActorLocation() + FVector(X, 0, 0);
			S.Clip = ESurferClip::Run; S.ClipRate = 1.f; S.Boss.Act = EBossAct::None;
			return S;
		};
		const auto Listen = [&]
		{
			C.PassTime(.26f);
			C.Newer.Advance(.26f);
			Board.FollowNearby(.26f, true);
		};
		const auto Loop = [&](const char* Family, int32 Slot = 0)
		{
			Listen();
			Expect(Board.PlayingNear[Slot] == FName(Family), std::string("expected nearby ") + Family);
		};
		Clear();
		Add("KiteSurfer"); Loop("kite_fly_loop"); Once("kite_voice");
		C.Surfers[0].DownUntil = 10.; Listen();
		Expect(Board.PlayingNear[0].IsNone(), "grounding a kite stops the flutter");
		Clear(); Add("CarHunter"); Loop("goose_run_loop");
		Clear(); Add("CrowdCarrier"); Loop("carrier_walk_loop");
		Clear(); Add("SmallSurfer"); Add("SmallSurfer"); Listen();
		Expect(Board.PlayingNear[0].IsNone(), "two kids do not make a crowd");
		Add("SmallSurfer"); Loop("small_run_loop");
		Clear(); Add("SurfVan").Boss.Act = EBossAct::Charge; Loop("van_drive_loop");
		Clear(); Add("BoardGiant").StopUntil = 4.; Loop("tiny_stunned_loop");
		Clear(); Add("SurferLeader"); Loop("leader_loop");
		C.Beat(C.Surfers[0], FDamageFrom()); Once("leader_beaten"); Once("leader_chest");
		Clear(); Add("Sneak"); Loop("sneak_loop");
		C.Special.Jobs.FindChecked(C.Surfers[0].Id).bFound = true; Listen();
		Expect(Board.PlayingNear[0].IsNone(), "losing the disguise stops the tiptoeing");
		Clear(); Add("BalloonSeller"); Loop("balloon_loop");
		Clear(); Add("TireRoller"); Loop("tire_loop");
		Clear(); Add("Beachcomber"); Loop("comber_loop");
		C.Special.Jobs.FindChecked(C.Surfers[0].Id).Phase = 2; Loop("comber_flees_loop");
		Clear(); Add("Hitchhiker").Mood = ESurferMood::Held;
		C.Special.Jobs.FindChecked(C.Surfers[0].Id).Phase = 2; Loop("hitch_ride_loop");
		Clear(); Add("Twins"); C.Special.PairUp(); Loop("twins_loop");
		C.Swing(C.Surfers[0], Dt, false); Once("twins_attack");
		C.Beat(C.Surfers[0], FDamageFrom()); Once("twins_hug");
		Clear(); Add("Builder");
		C.Special.Enter(C.Special.Jobs.FindChecked(C.Surfers[0].Id), 1, "Build_Dig");
		Loop("builder_loop");
		C.Swing(C.Surfers[0], Dt, false); Once("builder_swats");
		C.Beat(C.Surfers[0], FDamageFrom()); Once("builder_down");
		Clear(); C.Swing(Add("Lullaby"), Dt, false); Once("lullaby_bonk");
		Clear();
		{
			FSurfer& Dad = Add("MelonDad");
			Dad.Pos = FVector(R.Map().Tank.X, R.Map().Tank.Y, Car.GetActorLocation().Z);
			Car.SetActorLocation(Dad.Pos + FVector(1500, 0, 0));
			auto& Job = C.Special.Jobs.FindChecked(Dad.Id);
			C.Special.Enter(Job, 1, "Dad_Take"); Job.ShownAt = -100.; Job.Next = 10.;
			C.Special.MoveThrower(Dad, Job, Dt, FVector2f::ZeroVector);
			Once("melon_aims");
		}
		Clear();
		FSurfer& Wearing = Add("Surfer");
		C.Newer.Dress.Outfits.Add(Wearing.Id, 1);
		R.SurferHurt(Wearing, Wearing.MaxHealth * .1f, FDamageFrom());
		Wearing.bWashed = true; C.Special.TakeOffWashed();
		Once("tough_hit"); Once("tough_off_small");

		Clear();
		Car.State.GroundedWheels = 4; Car.State.AirTime = 0.f;
		R.Trick.Reset("Buggy"); R.Trick.Press(R); Once("crowdsurf_up"); Loop("crowdsurf_loop", 1);
		R.Trick.Stop(R); Once("crowdsurf_down");
		R.Trick.Rest = .01f; R.Trick.Advance(R, Dt); R.Trick.Advance(R, Dt); Once("trick_ready");
		Car.State.Boost = .4f; Listen(); Car.State.Boost = 1.f; Listen();
		C.PassTime(5.f); Car.State.Boost = .8f; Listen(); Car.State.Boost = 1.f; Listen(); Once("boost_full");
		Clear();
		R.Trick.Reset("MonsterTruck"); Car.State.GroundedWheels = 0; Car.State.AirTime = .5f;
		R.Trick.Press(R); Once("flop_falls"); R.Trick.Landed(R, FBuggyLanding{}); Once("flop_lands");
		R.Trick.Advance(R, .1f); Expect(!Calls.Contains("flop_judges"), "wait for the crabs");
		R.Trick.Advance(R, .2f); Once("flop_judges");
		R.Trick.Advance(R, FFlopCrater::Stays); Once("flop_judges_leave");

		// Drive the chain through its real phase changes with the car in the air, then break a second ring.
		Clear();
		for (int i = 0; i < 10; ++i) Add("ChainSurfer", 200.);
		auto& Chain = C.Newer.Chains;
		Car.State.Velocity = FVector::ZeroVector;
		Expect(Chain.Hurry(), "chain starts");
		C.PassTime(Chain.Gait()); Chain.Advance(Dt); Once("chain_link");
		C.PassTime(Chain.Gait()); Chain.Advance(Dt); Once("chain_close"); Once("chain_weak");
		C.PassTime(Chain.Gait()); Chain.Advance(Dt); Once("chain_look_up");
		Chain.End();
		Chain.Hurry(); Chain.Break(Chain.Of(Chain.Active)); Once("chain_torn");
		Chain.Hurry(); Chain.Catch(); Loop("chain_cancan_loop"); Chain.End();

		Clear();
		Car.State.GroundedWheels = 4; Car.State.AirTime = 0.f;
		ATowerActor* T = R.FreeTower("WaterCannon", 0, 6);
		if (T)
		{
			Car.SetActorLocation(T->GetActorLocation());
			Expect(T->Stat("BeamRampPerSecond") > 0.f, "Pressure 6 gives the cannon its Boss Melter beam");
			FSurfer& Target = Add("Surfer");
			C.FillCells(); T->Think(Dt); T->Think(Dt);
			Expect(T->bBeamOn && Target.Health < Target.MaxHealth, "the beam is hitting the nearby surfer");
			Once("cannon_beam_start"); Loop("cannon_beam_loop", 1);

			Target.Pos = T->GetActorLocation() + FVector(T->Range() + 1000.f, 0, 0);
			C.FillCells(); T->Think(Dt); T->Think(Dt); Listen();
			Expect(!T->bBeamOn && Board.PlayingNear[1] != "cannon_beam_loop", "losing the only target stops the beam and its loop");
			Once("cannon_beam_end");
			T->bOut = true; Loop("tower_down_loop", 1); T->bOut = false;
			auto& Nap = C.Special.Naps.AddDefaulted_GetRef(); Nap.Who = T; Nap.Until = 10.;
			Loop("lullaby_snore_loop", 1);
		}
		else Expect(false, "place a cannon");

		Clear();
		T = R.FreeTower("GiantFan", 0, 2);
		if (T)
		{
			Car.SetActorLocation(T->GetActorLocation()); Loop("fan_blades_loop", 1);
			R.TowersHelpCar(Dt); Car.State.GroundedWheels = 0; Car.State.Velocity.Z = 500.;
			R.TowersHelpCar(Dt); R.TowersHelpCar(Dt); Once("fan_jump");
			auto& Wind = R.Tornadoes.AddDefaulted_GetRef();
			Wind.At = FVector2f(Car.GetActorLocation().X, Car.GetActorLocation().Y); Wind.Until = 10.;
			Loop("fan_tornado_loop", 1); R.Tornadoes.Reset();
			R.FlyUntil = 10.; R.FlyDamage = 1.f; Loop("fan_circus_loop", 1); R.FlyUntil = 0.;
		}
		else Expect(false, "place a fan");

		Clear();
		T = R.FreeTower("LightningTower", 0, 2);
		if (T)
		{
			Car.SetActorLocation(T->GetActorLocation()); Loop("bolt_idle_loop", 1);
			T->Stats.Add("ShockRadius", 3.f); T->Stats.Add("ShockShare", .2f); T->Stats.Add("Jumps", 2.f);
			Add("Surfer").WetUntil = 10.; Add("Surfer", 700.).WetUntil = 10.; C.FillCells();
			TArray<FSurfer*> Two = { &C.Surfers[0], &C.Surfers[1] };
			T->Cooldown = 0.f; T->ThinkLightning(Dt, Two);
			Once("bolt_jump"); Once("bolt_wet"); Once("bolt_stun");
			T->RainUntil = 10.; T->RainAt = T->GetActorLocation(); Loop("bolt_cloud_loop", 1);
			T->RainUntil = 0.; T->Stats.Add("BatteryPerSecond", 10.f); T->Charge = 100.f; Loop("bolt_battery_loop", 1);
			Clear();
			// A full wave at 144 frames per second. One growl per five seconds and no step per extra breaker.
			for (int i = 0; i < 700; ++i)
			{
				FSurfer& S = Add("TowerBreaker", 300. + i); S.Tower = T->Index; S.Mood = ESurferMood::HitTower;
			}
			// One opening sound even when 35 towers acquire targets on the same beat.
			for (int i = 0; i < 35; ++i) R.Detail("cannon_beam_start", Car.GetActorLocation() + FVector(i * 80., 0., 0.), .7f);
			Once("cannon_beam_start");
			for (int Frame = 0; Frame < 1440; ++Frame)
			{
				C.PassTime(1.f / 144.f); C.Newer.Advance(1.f / 144.f);
				Board.FollowNearby(1.f / 144.f, true);
			}
			Expect(Calls.FindRef("breaker_growl") == 2, "at most two growls in ten seconds");
			Expect(Calls.FindRef("breaker_step") >= 18 && Calls.FindRef("breaker_step") <= 21, "one set of footsteps for 700 breakers");
			for (FSurfer& S : C.Surfers) S.Info = &FGameData::Get().Enemy("CarHunter");
			Loop("goose_run_loop");
			Expect(Board.WantedNear[0].At.Equals(C.Surfers[0].Pos, 1.), "only the closest goose");
			Calls.Reset(); C.PassTime(1.f);
			for (FSurfer& S : C.Surfers)
			{
				S.Info = &FGameData::Get().Enemy("SurferNoodles");
				R.SurferHurt(S, S.MaxHealth * .1f, FDamageFrom());
			}
			Once("tough_hit");
			USoundBoard::bDetails = false; Listen(); R.Detail2D("boost_full", 3.f);
			Expect(Board.PlayingNear[0].IsNone() && Board.PlayingNear[1].IsNone() && !Calls.Contains("boost_full"), "F1 silences both loops and one-shots");
			USoundBoard::bDetails = true;
		}
		else Expect(false, "place a lightning tower");

		Clear();
		const FVector2f Beach = R.Map().Roads[0].At(4.f);
		Car.SetActorLocation(FVector(Beach.X, Beach.Y, C.RoadGround(0, 4.f) + 100.f));
		R.Queue.Add({ 0., "Surfer", 6, 1, 0.f, 0 }); R.Fight(.05f); Once("bouncer_no");
		Clear();
		Car.State.GroundedWheels = 4;
		R.Arms()->Load.Give("InflatableFlamingo", 1); R.Arms()->Refresh();
		for (int i = 0; i < 6; ++i) Add("Surfer", 0.);
		C.FillCells(); R.Arms()->MoveBirds(0.f);
		Once("flamingo_peck"); Once("flamingo_pump");
		Clear();
		Car.Shape = &FCarModel::Of("IceCreamTruck");
		R.CarInfo.Stats.Add("LureRadius", 15.f); R.CarInfo.Stats.Add("LureSeconds", 4.f);
		FTrucks::Advance(R, Car, Dt);
		if (!C.Attractions.IsEmpty())
		{
			const int32 Id = C.Attractions.Last().Id;
			for (int i = 0; i < 60; ++i) C.Lure(Add("Surfer"), Id, 4.f);
		}
		Once("surfer_voice_icecream");

		// Pausing a round must silence car critical, tank alarm and crowd loops, without re-firing car_critical on resume.
		Clear();
		const auto Seed = [&](FName Name, bool bLoop)
		{
			USoundBoard::FSound& S = Board.All.FindOrAdd(Name);
			if (S.Files.IsEmpty()) S.Files.Emplace(FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *Name.ToString(), *Name.ToString()));
			S.bLoop = bLoop; S.Most = 3; S.Seconds = 3.f; S.Level = 0.f; S.Started = -100.0;
		};
		Seed("crowd_far", true); Seed("crowd_big", true); Seed("car_critical", false); Seed("car_critical_loop", true); Seed("tank_alarm_loop", true);
		int32 CritShots = 0;
		const auto OldHeard = USoundBoard::Heard;
		USoundBoard::Heard = [&](const FString& File, const FVector*, float, float) { if (File == TEXT("car_critical")) ++CritShots; };
		const float OldHealth = R.Health, OldTank = R.TankHealth;
		R.Phase = ERoundPhase::Fighting;
		R.bBuilding = false;
		R.Health = R.CarMax() * .2f;
		R.TankHealth = R.TankMax * .2f;
		Board.bCrit = false;
		for (int32 i = 0; i < 60; ++i) Add("Surfer", 300. + i);
		Board.CrowdScanTimer = 0.f;
		for (int32 i = 0; i < 6; ++i) Board.Follow(.25f);
		Expect(Board.All["car_critical_loop"].Level > .5f && Board.All["tank_alarm_loop"].Level > .5f && Board.All["crowd_far"].Level > .5f, "critical alarms and crowd loops rise while fighting");
		Expect(CritShots == 1, "car_critical one-shot fires once when health is low");
		UGameplayStatics::SetGamePaused(W, true);
		for (int32 i = 0; i < 8; ++i) Board.Follow(.25f);
		Expect(Board.All["car_critical_loop"].Level == 0.f && Board.All["tank_alarm_loop"].Level == 0.f && Board.All["crowd_far"].Level == 0.f && Board.All["crowd_big"].Level == 0.f, "pausing silences car critical, tank alarm and crowd loops");
		UGameplayStatics::SetGamePaused(W, false);
		for (int32 i = 0; i < 6; ++i) Board.Follow(.25f);
		Expect(Board.All["car_critical_loop"].Level > .5f && CritShots == 1, "resuming restores loop without re-firing car_critical one-shot");
		R.Health = OldHealth; R.TankHealth = OldTank;
		USoundBoard::Heard = OldHeard;
		Board.Requested.Reset();
	}
}
