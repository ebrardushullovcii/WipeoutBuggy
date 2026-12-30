// Included by Saves.cpp. Each case has a new folder and runs on both writers.
static void TestRewardRestart(const std::string& Repo)
{
	const auto Dir = TempDir("reward_restart");
	auto* P = NewProfile(Repo, Dir);
	for (int32 Seed : { 42, 200000001, MAX_int32, -41, MIN_int32 })
	{
		const int32 Before = P->Points();
		Expect(P->PayChests(Seed, 16) == 16, "first two chests pay");
		P = NewProfile(Repo, Dir);
		Expect(P->PayChests(Seed, 8) == 0 && P->PayChests(Seed, 16) == 0, "loading an older checkpoint cannot repay chests for seed " + std::to_string(Seed));
		Expect(P->PayChests(Seed, 24) == 8 && P->Points() == Before + 24, "only the next chest pays");
	}
	FRoundResult R;
	R.bWon = R.bMidBoss = R.bEndBoss = true;
	R.Cleared = R.Waves = 30;
	R.Seconds = 1300.75f;
	Expect(P->FinishRound(R).bBestTime, "first win is a record");
	P = NewProfile(Repo, Dir);
	R.Seconds = 1300.875f;
	Expect(!P->FinishRound(R).bBestTime, "a slower time cannot beat a rounded-up record");
	R.Seconds = 1300.25f;
	Expect(P->FinishRound(R).bBestTime, "faster win counts");
	P = NewProfile(Repo, Dir);
	Expect(P->BestSeconds(R.Map, R.Difficulty) == R.Seconds, "the exact record survives a restart");
	R.Seconds = 1300.125f;
	Expect(P->FinishRound(R).bBestTime, "a real improvement still beats a rounded-down record");
}

// Drive the challenge watcher from the car, the crowd and end-of-wave events.
// No direct calls to Count, SetChallenge, WelcomeDriver or Unlock.
static void TestDriverGoals(const std::string& Repo)
{
	const auto Dir = TempDir("driver_goals");
	UProfile* P = nullptr;
	auto* R = OpenCoastNormal(Dir, P);
	if (!R || !P || !R->Car()) { Expect(false, "round and driver"); return; }
	TActorIterator<ADriveMap> Map(R->GetWorld());
	if (!Map) { Expect(false, "map"); return; }
	FChallenges G;
	auto& Car = *R->Car();
	auto& State = Car.State;
	auto Tick = [&](float Dt = .125f) { G.Watch(*R, *P, Dt); };
	auto Before = [&](FName Name)
	{
		Expect(!P->Owns("Driver", Name) && !P->NewDrivers().Contains(Name), "still locked: " + ToUtf8(*Name.ToString()));
	};
	auto Earned = [&](FName Name)
	{
		const auto Label = ToUtf8(*Name.ToString());
		Expect(P->CanUse("Driver", Name) && P->NewDrivers().Contains(Name), "ready to meet: " + Label);
		Expect(G.Notes.ContainsByPredicate([Name](const auto& N) { return N.bNew && N.Driver == Name; }), "on screen: " + Label);
		Tick();
		Expect(NewProfile(Repo, Dir)->NewDrivers().Contains(Name), "ready to meet after restart: " + Label);
	};
	FRoundResult Win;
	Win.Difficulty = "Easy"; Win.Cleared = Win.Waves = 30;
	Win.bWon = Win.bMidBoss = Win.bEndBoss = true;
	auto Arrive = [&](FName Next)
	{
		Win.Map = R->MapName();
		P->FinishRound(Win);
		const FName Track = SMenuScreens::NextRace(*P, Win.Map);
		Expect(!Track.IsNone() && FRaceData::Get().Track(Track).OpensMap == Next, "one race to the next map");
		P->FinishRace(Track, Next, true, 0);
		Map->MapName = Next;
		R->Restart();
		Tick();
	};
	auto Land = [&](float Seconds)
	{
		FBuggyLanding L; L.AirTime = Seconds; L.bClean = true;
		R->CarLanded(L, 0.f); Tick();
	};
	auto Defeat = [&](FName Kind, FName Weapon)
	{
		auto& S = R->Crowd()->Spawn(Kind, 0, 20.f, 0.f, 1.f, 1.f);
		R->Crowd()->Hurt(S, S.MaxHealth * 10.f, { INDEX_NONE, Weapon });
	};
	Tick();
	R->TakeStars(500, 500); Tick();
	Before("CaptainCrumbs");
	for (int i = 0; i < 10; ++i)
	{
		Before("ProfessorPuddle");
		++Car.Dips; Tick(); Tick();
		State.GroundedWheels = 4; State.WaterDepth = 0;
		for (int j = 0; j < 13; ++j) Tick();
	}
	Earned("ProfessorPuddle");
	State.bDrifting = true;
	for (int i = 0; i < 4799; ++i) Tick();
	Before("Pinchy"); Tick(); State.bDrifting = false; Earned("Pinchy");
	for (int Wave = 5; Wave <= 7; ++Wave)
	{
		R->WaveNow = Wave - 1; R->StartWave(); Tick();
		if (Wave == 6) { ++R->News.Paid; Tick(); }
		R->SkipQueue(); R->CheckEnd(); Tick();
		if (Wave < 7) Before("Kevin");
	}
	Earned("Kevin");
	Arrive("Redwater");
	for (int i = 0; i < 49; ++i) Defeat("CarHunter", "Ram");
	Tick(); Before("SirFloats"); Defeat("CarHunter", "SquirtGun"); Tick(); Earned("SirFloats");
	Land(.5f); Tick(4.f);
	for (int i = 0; i < 5; ++i) Land(.45f);
	Land(.44f); Before("DJCoconut"); Land(.45f); Earned("DJCoconut");
	const auto& Sites = R->Loot()->AllPlaces();
	Expect(Sites.Num() >= 8, "eight reachable chest sites");
	for (const auto& Where : Sites)
	{
		if (P->Owns("Driver", "LuckyLou")) break;
		Car.SetActorLocation(Where.GetLocation()); Tick(); Tick();
		if (R->News.VisitedChestSites.Num() < 8) Before("LuckyLou");
	}
	Earned("LuckyLou");
	Arrive("Dam");
	R->TakeStars(499, 499); Tick(); Before("CaptainCrumbs");
	R->TakeStars(1, 1); Tick(); Earned("CaptainCrumbs");
	auto& Boss = R->Crowd()->Spawn("SurfVan", 0, 20.f, 0.f, 1.f, 1.f);
	Car.SetActorLocation(Boss.Pos + FVector(0, 0, 400));
	State.GroundedWheels = 0; State.AirTime = .8f; State.Velocity.Z = -500.;
	R->Crowd()->BossMeetsCar(Boss); Tick(); Earned("BigTuna");
	R->News.Repairs = 2; R->Phase = ERoundPhase::Won; Tick(); Before("TinaTorque");
	R->Restart(); R->PlayedMode = FFirstHour::Waves(); R->Phase = ERoundPhase::Won; Tick(); Before("TinaTorque");
	R->Restart(); R->News.Repairs = 1; R->Phase = ERoundPhase::Won; Tick(); Earned("TinaTorque");
	Arrive("Ship");
	State.bDrifting = true;
	for (int i = 0; i < 959; ++i) Tick();
	Before("BellaForte"); Tick(); State.bDrifting = false; Earned("BellaForte");
	Arrive("Corn");
	for (int i = 0; i < 199; ++i) Defeat("SmallSurfer", "Ram");
	Tick(); Before("ScaredyCrow"); Defeat("SmallSurfer", "Ram"); Tick(); Earned("ScaredyCrow");
	Arrive("Airport");
	State.GroundedWheels = 0;
	for (int i = 0; i < 100; ++i)
	{
		for (int j = 1; j <= 7; ++j) { State.AirTime = .125f * j; Tick(); }
		State.GroundedWheels = 4; Tick(); State.GroundedWheels = 0;
	}
	Before("CaptainJetlag");
	Expect(FMath::IsNearlyEqual(P->Challenge("CaptainJetlag"), 57.5f, .001f), "exclude the first 0.3 seconds even between frames");
	for (int j = 1; j <= 23; ++j) { State.AirTime = .125f * j; Tick(); }
	Earned("CaptainJetlag");
	Arrive("Ski");
	State.GroundedWheels = 4; State.ForwardSpeed = 1000.f;
	for (int i = 0; i < 3999; ++i) Tick();
	Before("Brrnard"); Tick(); Earned("Brrnard");
	Arrive("Moon");
	Land(3.9995f); Before("AuntieGravity"); Land(4.f); Earned("AuntieGravity");
	P = NewProfile(Repo, Dir);
	Expect(P->NewDrivers().Num() == FGameData::Get().Table("drivers").Rows.Num() - 1, "one welcome per earned driver");
	for (const auto& Row : FGameData::Get().Table("drivers").Rows)
	{
		const FName N = Row.Name("Name");
		Expect(P->CanUse("Driver", N), "available after restart: " + ToUtf8(*N.ToString()));
		P->Met(N);
	}
	Expect(NewProfile(Repo, Dir)->NewDrivers().IsEmpty(), "nobody is introduced twice");
}

static void TestLastFrameDrivers(const std::string& Repo)
{
	const auto Dir = TempDir("last_frame_drivers");
	UProfile* P = nullptr;
	auto* R = OpenCoastNormal(Dir, P);
	if (!R || !P) { Expect(false, "round"); return; }
	auto* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
	PC->Menus = MakeShared<SMenuScreens>();
	PC->Menus->Construct(SMenuScreens::FArguments(), PC);
	auto* M = PC->Menu();
	M->Round = R;
	P->Unlock("Map", "Dam");
	R->WaveNow = R->WaveCount() - 1; R->StartWave();
	R->TakeStars(499, 499); M->Watch(.016f);
	R->TakeStars(1, 1); R->SkipQueue(); R->CheckEnd();
	M->SaveUnfinished();
	auto* Loaded = NewProfile(Repo, Dir);
	Expect(Loaded->Payouts() == 1 && Loaded->NewDrivers().Contains("CaptainCrumbs") && Loaded->NewDrivers().Contains("TinaTorque"), "closing on the winning frame keeps both drivers and the payout");
}

// A working garage, with the same purchases and levels the menu uses. Pay
// for it with rounds and races only, keeping the optional bonuses separate.
static void TestWholeGarage(const std::string& Repo)
{
	const auto Dir = TempDir("whole_garage");
	auto* P = NewProfile(Repo, Dir);
	const auto& D = FGameData::Get();
	P->SkipTutorial();
	FRoundResult R;
	R.Difficulty = "Medium"; R.Waves = 30; R.bMidBoss = true;
	auto Pair = [&]
	{
		R.Cleared = 20; R.bWon = R.bEndBoss = false;
		Expect(P->FinishRound(R).Points == 300, "20 waves and the mid boss");
		const bool First = !P->HasWon(R.Map, R.Difficulty);
		R.Cleared = R.Waves; R.bWon = R.bEndBoss = true;
		Expect(P->FinishRound(R).Points == (First ? 915 : 690), "Medium round income");
	};
	for (const auto& M : D.Table("maps").Rows)
	{
		R.Map = M.Name("Name");
		Expect(P->CanUse("Map", R.Map), "garage route is open");
		Pair();
		const FName Race = SMenuScreens::NextRace(*P, R.Map);
		if (Race.IsNone()) continue;
		const FName To = FRaceData::Get().Track(Race).OpensMap;
		Expect(P->FinishRace(Race, To, false, 3).Points == 22 && P->FinishRace(Race, To, true, 3).Points == 292, "race income");
	}
	Expect(P->Stars() == 16 && P->Points() == 12118, "eight Medium wins, eight losses, fourteen races and the tutorial");
	// The last car has no price. Its parts are separate from the starting car.
	for (int i = 1; i <= 4; ++i) P->Unlock("Car", FName(*FString::Printf(TEXT("CartWheel_%02d"), i)));
	int32 Spend = 0, Levels = 0;
	auto Afford = [&](int32 Cost)
	{
		for (int i = 0; i < 6 && P->Points() < Cost; ++i) Pair();
		Spend += Cost;
	};
	const auto& Cars = D.Table("cars").Rows;
	for (const auto& Row : Cars)
	{
		const FName Name = Row.Name("Name");
		const int32 Cost = Row.Int("UnlockCost");
		if (!Cost) { Expect(P->CanUse("Car", Name) && !P->BuyCar(Name), "earned without a price"); continue; }
		Afford(Cost);
		const int32 Bank = P->Points();
		Expect(P->BuyCar(Name) && !P->BuyCar(Name) && P->Points() == Bank - Cost, "car charged once");
	}
	Expect(Spend == 36600 && P->Rounds() == 66, "cost of all cars in pairs of rounds");
	for (const auto& Row : Cars)
	{
		const FName Name = Row.Name("Name");
		Expect(P->CanUse("Car", Name), "car usable");
		for (const FName Part : UProfile::Parts())
		{
			for (int32 Level = 1; Level <= UProfile::MostLevels; ++Level)
			{
				const FGarageOffer O = P->Offer(Name, Part);
				const std::string What = ToUtf8(*Name.ToString()) + " " + ToUtf8(*Part.ToString()) + " " + std::to_string(Level);
				Expect(O.Level == Level && O.Cost > 0 && !O.What.IsEmpty(), "offer and description: " + What);
				const auto Old = D.Car(Name, P->Levels(Name));
				if (P->Points() < O.Cost) Expect(!P->Buy(Name, Part), "cannot overdraw");
				Afford(O.Cost);
				const int32 Bank = P->Points();
				Expect(P->Buy(Name, Part) && P->Level(Name, Part) == Level && P->Points() == Bank - O.Cost, "purchase: " + What);
				bool Changed = false;
				for (const auto& Stat : D.Car(Name, P->Levels(Name)).Stats)
					Changed |= Stat.Value != Old.Stats.FindRef(Stat.Key);
				Expect(Changed, "a level must change a car stat: " + What);
				++Levels;
			}
			Expect(!P->Offer(Name, Part).Level && !P->Buy(Name, Part), "cannot buy an eleventh level");
		}
		P = NewProfile(Repo, Dir);
		Expect(!P->Cheapest(Name).Level && !P->CanAfford(Name), "fully upgraded after restart");
	}
	Expect(Cars.Num() == 16 && Levels == 640 && Spend == 203640, "full collection");
	Expect(P->Rounds() == 404 && P->Points() == 538, "balance after 202 pairs of rounds");
	for (const auto& Row : Cars) for (const FName Part : UProfile::Parts())
		Expect(P->Level(Row.Name("Name"), Part) == 10, "every purchased level survived");
}

// Run each goal up to the last event. Map-specific counters come from the
// same fields as their producers. The map event tests exercise the producers.
static void EarnHats(const std::string& Dir)
{
	UProfile* P = nullptr;
	auto* R = OpenCoastNormal(Dir, P);
	if (!R || !P) { Expect(false, "real round for hats"); return; }
	TActorIterator<ADriveMap> Map(R->GetWorld());
	auto* Odd = ASurprises::Of(R);
	if (!Map || !Odd) { Expect(false, "hat watcher"); return; }
	auto& Box = Odd->Hats;
	const auto Hats = FTankHats::All(); // NewRound refreshes the table
	for (const auto& H : Hats)
	{
		const auto Label = ToUtf8(*H.Name.ToString());
		Expect(H.bReady && !H.Icon.IsEmpty() && !H.What.IsEmpty(), "visible lock with hint: " + Label);
		Map->MapName = H.Map;
		R->Restart(); Odd->NewRound();
		R->Phase = ERoundPhase::Fighting; R->WaveNow = R->WaveCount();
		const bool Win = !H.Foe.IsNone() || H.Goal == "CactusHug" || H.Goal == "CleanTank";
		const auto Reach = [&](int N)
		{
			if (H.Goal == "Flips")
			{
				FBuggyLanding L; L.Flips = 1.f; L.bClean = true;
				while (R->News.TricksLanded < N) R->CarLanded(L, .5f);
			}
			else if (H.Goal == "Tumbleweeds") Box.Bumped = N;
			else if (H.Goal == "Plughole") Box.Spat = N;
			else if (H.Goal == "Queue") Box.Queued = N;
			else if (H.Goal == "CheesePoints") Box.Cheese = N;
			else if (H.Goal == "CactusHug") R->Arms()->Load.Give("CactusHug", N);
			else if (H.Goal != "CleanTank") FTankHats::Best(H.Goal, N);
		};
		if (!H.Foe.IsNone())
		{
			bool Present = false;
			for (const auto& W : R->AllWaves()) for (const auto& Group : W.Groups) Present |= Group.Enemy == H.Foe;
			Expect(Present, "boss appears on this map: " + Label);
			R->Phase = ERoundPhase::Won;
			Expect(!Box.IsDone(*R, H), "win alone is insufficient: " + Label);
			R->Phase = ERoundPhase::Fighting;
			if (H.Map == "Moon") FTankHats::Best(H.Goal, 1);
			else Odd->BossBeaten(H.Foe);
		}
		else if (H.Goal == "CleanTank")
		{
			R->WaveNow = H.Amount - 1; R->News.TankLost = 1.f; Box.Advance(*R);
			R->Phase = ERoundPhase::Won;
			Expect(!Box.IsDone(*R, H), "early damage disqualifies");
			Box.Reset(); R->WaveNow = H.Amount; R->Phase = ERoundPhase::Fighting;
		}
		else
		{
			Reach(H.Amount - 1);
			if (Win) R->Phase = ERoundPhase::Won;
			Expect(!Box.IsDone(*R, H), "one short: " + Label);
			R->Phase = ERoundPhase::Fighting;
			Reach(H.Amount);
		}
		if (Win)
		{
			Box.Advance(*R);
			Expect(!Box.Owns(H.Name), "still needs victory: " + Label);
			R->Phase = ERoundPhase::Won;
		}
		const bool Block = H.Name == "SleepyPenguin";
		FSafeFile::bPretendFull = Block;
		Box.Advance(*R);
		Expect(Box.Owns(H.Name) && Box.NewLines().ContainsByPredicate([&](const auto& Line) { return Line.Contains(H.DisplayName); }), "earned and announced: " + Label);
		const int32 Count = Box.NewLines().Num();
		Box.Advance(*R);
		Expect(Box.NewLines().Num() == Count, "one announcement: " + Label);
		if (Block)
		{
			Expect(P->HasUnwrittenProgress(), "hat write failure reaches the menu");
			FSafeFile::bPretendFull = false;
			P->TryAgain(6.f);
			Expect(!P->HasUnwrittenProgress(), "retry without another frame of the round");
		}
	}
	Expect(FTankHats::Owned() == Hats.Num(), "all hats earned");
}

static void TestAllHats(const std::string& Repo)
{
	// The hat box is process-wide. Only the child has seen the earning run.
	const auto Dir = TempDir("all_hats");
	const pid_t Child = fork();
	if (!Child)
	{
		EarnHats(Dir);
		FSaveWriter::Get().Wait();
		for (const auto& Error : Failures) std::fprintf(stderr, "%s\n", Error.c_str());
		_exit(Failures.empty() ? 0 : 1);
	}
	int Status = 0;
	if (Child < 0 || waitpid(Child, &Status, 0) != Child || Status) { Expect(false, "hat earning run"); return; }
	SetCmd(Repo, Dir);
	Expect(FTankHats::Owned() == 24 && FTankHats::Worn() == "SunHat", "collection and first choice survive a restart");
	for (const auto& H : FTankHats::All())
	{
		FTankHats::Wear(H.Name);
		Expect(FTankHats::Worn() == H.Name, "can equip " + ToUtf8(*H.Name.ToString()));
	}
}
