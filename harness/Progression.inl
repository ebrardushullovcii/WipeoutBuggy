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
		Expect(P->Owns("Map", Next), "the win opens the next map");
		P->FinishRace(SMenuScreens::RaceTo(Next), true, 0);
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
	Land(.5f); State.GroundedWheels = 4; Tick(4.f);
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
/** The map that a win on this one opens. */
static FName NextOf(FName Map)
{
	for (const auto& Row : FGameData::Get().Table("unlocks").Rows) if (Row.Name("Kind") == "Map" && Row.Name("OpensWith") == Map) return Row.Name("Unlocks");
	return NAME_None;
}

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
		Expect(P->FinishRound(R).Points == (First ? 915 + (NextOf(R.Map).IsNone() ? 0 : 250) : 690), "Medium round income");
	};
	for (const auto& M : D.Table("maps").Rows)
	{
		R.Map = M.Name("Name");
		Expect(P->CanUse("Map", R.Map), "garage route is open");
		Pair();
		const FName Race = SMenuScreens::RaceTo(NextOf(R.Map));
		if (Race.IsNone()) continue;
		Expect(P->FinishRace(Race, false, 3).Points == 32 && P->FinishRace(Race, true, 3).Points == 332, "race income");
	}
	Expect(P->Stars() == 16 && P->Points() == 12118 + 7 * (250 + 50), "eight Medium wins, eight losses, fourteen races and the tutorial");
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
	Expect(Spend == 36600 && P->Rounds() == 62, "cost of all cars in pairs of rounds, got " + std::to_string(P->Rounds()));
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
	Expect(P->Rounds() == 400 && P->Points() == 658, "balance after 200 pairs of rounds, got " + std::to_string(P->Rounds()) + " and " + std::to_string(P->Points()));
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
				for (int i = R->News.TricksLanded; i < N; ++i) R->CarLanded(L, .5f);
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

static void TestAlbum(const std::string& Repo)
{
	const auto Dir = TempDir("album");
	UProfile* P = nullptr;
	auto* R = OpenCoastNormal(Dir, P);
	if (!R || !P) { Expect(false, "round for album"); return; }
	const int32 Price = FGameData::Get().Table("garage_points").Get("NewSticker").Int("Points");
	TSet<FName> Seen;
	auto Check = [&](const FDataRow& Row, int32 Before)
	{
		const FName N = Row.Name("Name");
		bool First = !Seen.Contains(N);
		Seen.Add(N);
		Expect(P->HasSticker(N) && P->Points() == Before + (First ? Price : 0), "sticker paid once: " + ToUtf8(*N.ToString()));
		if (First) Expect(R->News.TrickWorth.Contains(FString::FromInt(Price)), "payment announced");
	};
	for (int Pass = 0; Pass < 2; ++Pass)
	{
		// Restart reloads the tables, invalidating references to all earlier rows.
		for (int iRow = 0; iRow < FGameData::Get().Table("super_weapons").Rows.Num(); ++iRow)
		{
			R->Restart();
			const auto& D = FGameData::Get();
			const auto& Row = D.Table("super_weapons").Rows[iRow];
			const FName N = Row.Name("Name");
			const int32 Before = P->Points();
			auto& L = R->Arms()->Load;
			// Take only levels that can appear on real cards, one at a time.
			for (const FName Part : { Row.Name("Weapon1"), Row.Name("Weapon2"), Row.Name("EffectNeeded") })
			{
				const bool Effect = Part == Row.Name("EffectNeeded");
				const int32 Need = Effect ? Row.Int("EffectLevelNeeded") : D.Rule("WeaponMaxLevel");
				for (int i = 0; i < Need; ++i)
				{
					if ((Effect ? L.EffectLevel(Part) : L.WeaponLevel(Part)) >= Need) break;
					const auto Options = L.Possible();
					const auto* Pick = Options.FindByPredicate([Part](const auto& O) { return O.Name == Part; });
					if (!Pick) { Expect(false, "no card for " + ToUtf8(*Part.ToString())); break; }
					auto Card = *Pick; Card.To = Card.From + 1; L.Take(Card);
				}
			}
			L.Clock += FLoadout::WaitForMerge() + 1.;
			R->Loot()->Open();
			Expect(R->Loot()->Merges.Contains(N), "merge offered: " + ToUtf8(*N.ToString()));
			R->Loot()->Answer(N); R->Loot()->Close();
			Check(Row, Before);
		}
		for (int iRow = 0; iRow < FGameData::Get().Table("merged_towers").Rows.Num(); ++iRow)
		{
			R->Restart();
			const auto& Row = FGameData::Get().Table("merged_towers").Rows[iRow];
			R->WaveNow = R->WaveCount(); R->Phase = ERoundPhase::Won; R->KeepGoing();
			R->TakeStars(100000, 0);
			const int32 Before = P->Points();
			auto* A = R->Build(0, Row.Name("Tower1"));
			auto* B = R->Build(1, Row.Name("Tower2"));
			if (!A || !B) { Expect(false, "linked squares: " + ToUtf8(*Row.Cells[0])); continue; }
			for (int i = 0; i < 6; ++i)
			{
				Expect(!MergedTowers::Buy(*R, *A), "no early merge");
				Expect(R->PayUpgrade(*A, 0) && R->PayUpgrade(*B, 0), "level both halves");
			}
			Expect(MergedTowers::Buy(*R, *A), "buy merge: " + ToUtf8(*Row.Cells[0]));
			Check(Row, Before);
		}
		P = NewProfile(Repo, Dir);
		Expect(Seen.Num() == 30 && P->Stickers() == Seen.Num() && P->Points() == Seen.Num() * Price, "complete album after restart");
		for (const FName N : Seen) Expect(P->HasSticker(N), "kept sticker: " + ToUtf8(*N.ToString()));
		if (!Pass) R = OpenCoastNormal(Dir, P);
	}
}

static void TestBagTiers(const std::string&)
{
	auto Dir = TempDir("bag_tiers");
	UProfile* P = nullptr;
	auto* R = OpenCoastNormal(Dir, P);
	if (!R || !P) { Expect(false, "round for bags"); return; }
	P->SkipTutorial();
	Expect(P->CanUse("Tower", "Decoy"), "tower comes with the tutorial");
	for (int iRow = 0; iRow < FGameData::Get().Table("handbags").Rows.Num(); ++iRow)
	{
		R->Restart();
		const auto& Row = FGameData::Get().Table("handbags").Rows[iRow]; R->SkipTo(10); R->TakeStars(20000, 0);
		ATowerActor* T = R->Build(0, "Decoy");
		if (!T) { Expect(false, "built tower for bag"); return; }
		const int32 Tier = Row.Int("FromTier");
		for (int i = 0; i < Tier; ++i) Expect(R->PayUpgrade(*T, 0), "paid for the next tier");
		FBagSpec Bag; Bag.SizeName = FHandbags::BagForTier(T->Tier[0]);
		Bag.Owner = T; Bag.From = T->GetActorLocation(); Bag.To = Bag.From + FVector(4000, 0, 0);
		Expect(Bag.SizeName == Row.Name("Name") && (!Tier || FHandbags::BagForTier(Tier - 1) != Bag.SizeName), "bag unlocks at its stated tier");
		Expect(FHandbags::Launch(*R, Bag) > 0, "throw the bag");
		KeepNow(*R, *P);
		R->Restart(); ResetRoundSaveSingleton();
		Expect(FRoundSave::Get().Load(*R, *P), "continue the throw");
		const auto Saved = MakeShared<FJsonObject>();
		FHandbags::Save(*R, *Saved, {}, {});
		const TArray<TSharedPtr<FJsonValue>>* Bags = nullptr;
		Expect(Saved->TryGetArrayField(TEXT("handbags"), Bags) && Bags->Num() == 1 && (*Bags)[0]->AsObject()->GetStringField(TEXT("size")) == Bag.SizeName.ToString(), "one bag of the earned size survives");
	}
}

// Play the completion transitions on each actual map. Supply boss defeats
// and fast-forward the remaining crowds, leaving payout and objectives live.
static void CheckMapRewards(ARoundGame& R, UProfile& P, const std::string& Repo, const std::string& Dir)
{
	const FName Here = R.MapName();
	const auto& Map = FGameData::Get().Table("maps").Get(Here);
	R.Car()->bAutoDrive = false;
	if (auto* House = AMapTricks::Get(R.GetWorld())) House->Tick(.016f);
	auto* Odd = ASurprises::Of(&R);
	if (!Odd) { Expect(false, "hat actor"); return; }
	Odd->NewRound();
	for (const FName Column : { FName("MidBoss"), FName("EndBoss") })
	{
		const FName Boss = Map.Name(Column);
		const auto* Wave = R.AllWaves().FindByPredicate([Boss](const auto& W)
		{
			return W.Groups.ContainsByPredicate([Boss](const auto& Group) { return Group.Enemy == Boss; });
		});
		if (!Wave) { Expect(false, "scheduled boss"); return; }
		R.SkipTo(Wave->Number); R.StartWave(); R.SkipQueue();
		auto& S = R.Crowd()->Spawn(Boss, 0, 20.f, 0.f, 1.f, 1.f);
		R.Crowd()->Beat(S, { INDEX_NONE, "SquirtGun" });
		// Some bosses release a second crowd half a second later. Fast-forward
		// those arrivals just like the ordinary wave queue.
		R.Crowd()->DropPending();
		Odd->Hats.Advance(R);
		R.CheckEnd();
	}
	const auto Result = UProfile::Read(R, Here);
	Expect(Result.bWon && Result.bMidBoss && Result.bEndBoss && Result.Cleared == 30, "boss schedule produces a complete result");
	for (const auto& H : FTankHats::All()) if (H.Map == Here && (!H.Foe.IsNone() || H.Goal == "ShipCaptain" || H.Goal == "CleanTank"))
		Expect(FTankHats::Owns(H.Name), "hat earned by the real defeat handler: " + ToUtf8(*H.Name.ToString()));
	const auto Pay = P.FinishRound(Result);
	Expect(Pay.bFirstWin && Pay.Stars == 1 && Pay.Points == 810 + (NextOf(Here).IsNone() || !P.Owns("Map", Here) ? 0 : 250), "Easy win with the first 200 points");
	R.KeepGoing();
	Expect(FTankHats::NewLines().IsEmpty(), "win announcements do not repeat in endless");
	for (int i = 1; i <= 5; ++i)
	{
		R.StartWave(); R.SkipQueue(); R.CheckEnd();
		Expect(R.ExtraCleared() == i && UProfile::EndlessGoal(0, i) == (i == 5 ? 0 : 5), "one more extra wave");
	}
	R.StartWave(); R.Lose(false);
	const auto Extra = P.FinishEndless(Here, R.DifficultyName(), R.ExtraCleared());
	auto* Loaded = NewProfile(Repo, Dir);
	Expect(Extra.Points == 160 && Loaded->StarsOn(Here) == 9 && Loaded->BestExtra(Here) == 5 && Loaded->Points() == Pay.Points + 160, "only five completed extra waves paid and saved");
}

// SPOILERS. Exercise the actual markers, collision checks and round-save
// path. The harness places the car along the route, without F1 or auto-win.
static void TestMapFinds(const std::string& Repo, const char* Name)
{
	if (!FStage::LoadMap(MapsFolder, FString(Name))) { Expect(false, "exported level"); return; }
	const auto Dir = TempDir("map_finds");
	UProfile* P = nullptr;
	auto* R = OpenCoastNormal(Dir, P, "NanaNitro", "Easy", Name);
	auto* F = R ? AFinds::Of(R) : nullptr;
	if (!F || !R->Car() || !P) { Expect(false, "map and finds"); return; }
	R->WaveNow = 8; R->Phase = ERoundPhase::Fighting;
	F->NewRound();
	auto& C = *R->Car();
	auto At = [&](FVector Pos) { C.SetActorLocation(Pos + FVector(0, 0, 70)); };
	auto Wait = [&](float Seconds) { R->Crowd()->Now += Seconds; };
	const int32 Wheel = R->MapName() == "Coast" ? 1 : R->MapName() == "Redwater" ? 2 : R->MapName() == "Dam" ? 3 : 0;
	if (Wheel)
	{
		const auto* S = F->Spot("CartWheel", Wheel);
		if (!S) { Expect(false, "pickup marker"); return; }
		At(S->At + FVector(0, 0, 500)); F->MoveSecrets(.01f);
		Expect(!AFinds::HasWheel(R, Wheel), "cannot collect through a ceiling");
		At(S->At); F->MoveSecrets(.01f); F->MoveSecrets(.01f);
		Expect(AFinds::HasWheel(R, Wheel) && AFinds::WheelsFound(R) == 1 && P->IsSecret("ShoppingCart"), "pickup counts once");
	}
	if (!F->Spots.IsValidIndex(F->GnormanSpot)) { Expect(false, "active garden"); return; }
	At(F->Spots[F->GnormanSpot].At); F->MoveSecrets(.01f);
	Expect(P->Owns("Tower", "Gnorman") && !R->Kinds.Contains("Gnorman"), "joins next round");
	const auto* Nest = F->Spot("GoldenDuck");
	const auto* Pond = F->Spot("DuckPond");
	const auto* Spin = F->Spot("Wheel");
	const auto* Lip = F->Spot("LeapOfShame");
	if (!Nest || !Pond || !Spin || !Lip || !F->Spot("Sandcastle")) { Expect(false, "all four activities have their markers"); return; }
	At(Nest->At); F->MoveDuck(.01f);
	At(Pond->At); F->MoveDuck(.01f); Wait(2.f); F->MoveDuck(.01f);
	Expect(F->Kept().bDuck, "delivery");
	At(Spin->At); C.State.Velocity = FVector::ZeroVector;
	for (int i = 0; i < 6; ++i) { F->MoveWheel(.01f); Wait(10.f); }
	const auto WheelResult = F->Kept();
	Expect(WheelResult.Wheel == 2 && !WheelResult.Blessing.IsNone() && !WheelResult.Curse.IsNone(), "both spins complete");
	At(F->CastleTop());
	for (int i = 0; i < 299; ++i) F->MoveCastle(.1f);
	Expect(!F->Kept().bCastle, "before the full hold");
	F->MoveCastle(.11f);
	Expect(F->Kept().bCastle, "full hold");
	const FVector Way = FRotator(0, Lip->Yaw, 0).Vector();
	C.State.GroundedWheels = 0; C.State.Velocity = Way * 1800.;
	auto Jump = [&]
	{
		At(Lip->At - Way * 100.); F->MoveLeap(.05f);
		At(Lip->At + Way * 50.); F->MoveLeap(.05f);
		for (const auto& H : F->Hoops) { At(H.At.GetLocation() + Way * 5.); F->MoveLeap(.05f); }
	};
	Jump();
	const auto K = F->Kept();
	Expect(K.bLeap && K.Due.Num() == 3, "one prize per activity");
	Jump();
	Expect(F->Kept().Due.Num() == K.Due.Num(), "a second pass cannot pay again");
	R->Phase = ERoundPhase::Ready;
	KeepNow(*R, *P);
	R->Restart(); ResetRoundSaveSingleton();
	Expect(FRoundSave::Get().Load(*R, *P), "load activities");
	const auto Loaded = F->Kept();
	Expect(Loaded.bDuck && Loaded.bCastle && Loaded.bLeap && Loaded.Blessing == K.Blessing && Loaded.Curse == K.Curse && Loaded.Due.Num() == K.Due.Num(), "all prizes preserved on continue");
	P = NewProfile(Repo, Dir);
	Expect(P->Owns("Tower", "Gnorman") && (!Wheel || P->Owns("Car", FName(*FString::Printf(TEXT("CartWheel_%02d"), Wheel)))), "permanent finds saved");
	R->Restart();
	Expect(R->Kinds.Contains("Gnorman") && F->Kept().Due.IsEmpty(), "permanent find in next loadout, no duplicate prizes");
	CheckMapRewards(*R, *UProfile::Get(R), Repo, Dir);
}

static void TestRaceFind(const std::string& Repo)
{
	if (!FStage::LoadMap(MapsFolder, TEXT("SaltRush"))) { Expect(false, "exported course"); return; }
	const auto Dir = TempDir("race_find");
	auto* P = NewProfile(Repo, Dir);
	for (int i = 1; i < 4; ++i) P->Unlock("Car", FName(*FString::Printf(TEXT("CartWheel_%02d"), i)));
	FHarnessFiles::Saved = Dir + "/saved/";
	auto* W = FStage::Open(FString(("-ProfileDir=\"" + Dir + "\"").c_str()), 42);
	auto* Pickup = ARaceCartWheel::Get(W);
	if (!Pickup || Pickup->Cut < 0 || !Pickup->Race->GetPlayer()) { Expect(false, "pickup lies on a shortcut"); return; }
	auto* D = Pickup->Race.Get();
	D->Phase = ERacePhase::Race;
	auto& Player = D->Racers[D->PlayerId];
	for (int i = -20; i <= 20; ++i)
	{
		FVector Along;
		const FVector At = D->GetTrack()->At(Pickup->CutS + i * .5f, 0.f, Pickup->Cut, &Along);
		Player.Car->SetActorLocationAndRotation(At + FVector(0, 0, 70), Along.Rotation());
		Pickup->Tick(.016f);
	}
	Expect(Pickup->IsFound() && D->bFoundCart && !D->Call.IsEmpty(), "collectible from the driving line and announced");
	P = NewProfile(Repo, Dir);
	Expect(P->CanUse("Car", "ShoppingCart") && P->Owns("Car", "CartWheel_04"), "complete even if closed before finishing");
}

// Supply results one star at a time, comparing the reward lines the player
// actually sees with access before and after each payment and restart.
static void TestStarRoute(const std::string& Repo)
{
	const auto Dir = TempDir("star_route");
	UProfile* P = nullptr;
	auto* R = OpenCoastNormal(Dir, P);
	if (!R || !P) { Expect(false, "round for the menus"); return; }
	auto* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
	PC->Menus = MakeShared<SMenuScreens>();
	PC->Menus->Construct(SMenuScreens::FArguments(), PC);
	auto* M = PC->Menu();
	const auto& D = FGameData::Get();
	TSet<FName> Shown;
	auto Check = [&](const FPay& Pay)
	{
		for (const FName N : Pay.Opened)
		{
			const auto Text = M->OpensText(N);
			Expect(!Text.IsEmpty() && !Text.Contains(TEXT("coming soon")) && !Shown.Contains(N), "announced once and available: " + ToUtf8(*N.ToString()));
			Shown.Add(N);
		}
		const auto* Reloaded = NewProfile(Repo, Dir);
		Expect(P->Points() == Reloaded->Points() && P->Stars() == Reloaded->Stars(), "same stars and bank after restart");
		for (const auto& Row : D.Table("unlocks").Rows)
		{
			const auto N = Row.Name("Name"), Kind = Row.Name("Kind"), Item = Row.Name("Unlocks");
			if (Kind == "Driver") continue;
			const bool Owned = Kind == "TowerSpot" ? Reloaded->TowerSpots() >= Row.Int("Unlocks") : Reloaded->CanUse(Kind, Item);
			Expect(Shown.Contains(N) == Owned, "access matches announcement: " + ToUtf8(*N.ToString()));
			if (Owned && N != "Tower_Decoy" && N != "Tower_RampTower")
				Expect(Row.Int("Amount") <= Reloaded->Stars(), "no early stars: " + ToUtf8(*N.ToString()));
		}
	};
	Check(P->SkipTutorial());
	FRoundResult Result;
	Result.bWon = Result.bMidBoss = Result.bEndBoss = true;
	Result.Cleared = Result.Waves = 30; Result.Seconds = 1200.5f;
	for (const auto& Row : D.Table("maps").Rows)
	{
		const FName Map = Row.Name("Name");
		if (Map != "Coast")
		{
			Expect(FRaceClub::IsCourseOpen(*P, M->RaceTo(Map)), "the course there is open too");
		}
		Result.Map = Map;
		Expect(P->CanUse("Map", Map) && !P->StarsOn(Map), "fresh map");
		for (const auto& Race : FRaceData::Get().Tracks)
			if (UProfile::MapBefore(Race.OpensMap) == Map) Expect(!P->Owns("Map", Race.OpensMap), "the next map waits for a win");
		int32 Mask = 0;
		for (const FName Level : { FName("Easy"), FName("Medium"), FName("Hard") })
		{
			Result.Difficulty = Level;
			auto Pay = P->FinishRound(Result);
			Mask = 2 * Mask + 1;
			Expect(Pay.bBestTime && Pay.bFirstWin && Pay.Stars == Mask && P->BestWave(Map, Level) == 30, "one more difficulty star and record");
			Check(Pay);
		}
		Expect(UProfile::EndlessGoal(0, 4) == 5 && P->StarsOn(Map) == 7, "no early endless star");
		auto Extra = P->FinishEndless(Map, "Hard", 5);
		Expect(Extra.Points == 360 && Extra.Stars == 15 && Extra.bBestWave && UProfile::EndlessGoal(P->BestExtra(Map), 0) == 6, "endless star, bonus and next goal");
		Check(Extra);
	}
	Expect(Shown.Num() == 22 && P->Stars() == 32 && !P->NextForStars(), "all seven maps, eleven towers and four additional slots");
}

static void TestGeyserHat(const std::string&)
{
	if (!FStage::LoadMap(MapsFolder, TEXT("Dam"))) { Expect(false, "loaded map"); return; }
	UProfile* P = nullptr;
	auto* R = OpenCoastNormal(TempDir("geyser_hat"), P, "NanaNitro", "Easy", "Dam");
	if (!R || !P) { Expect(false, "round for launches"); return; }
	TActorIterator<AGeyser> Jet(R->GetWorld());
	auto* Odd = ASurprises::Of(R);
	if (!Jet || !Odd || Jet->Seconds > 0.f) { Expect(false, "working jet"); return; }
	R->Phase = ERoundPhase::Fighting;
	auto& C = *R->Car();
	C.SetActorLocation(Jet->GetActorLocation() + FVector(0, 0, 1200));
	Odd->NewRound();
	C.State.Velocity.Z = 1000.f; Odd->Hats.Advance(*R);
	Expect(Odd->Hats.Spat == 0, "unrelated vertical motion above the jet cannot count");
	for (int i = 1; i <= 5; ++i)
	{
		C.SetActorLocation(Jet->GetActorLocation() + FVector(0, 0, 70));
		Jet->Cooldown = 0.f; Jet->Tick(.016f); Jet->Tick(.016f);
		Odd->Hats.Advance(*R);
		Expect(Odd->Hats.Spat == i && FTankHats::Owns("ShowerCap") == (i == 5), "only actual launches count, once each");
	}
}

// Cut power between the profile replacement and the separate clock file.
// Removing the temporary files models the old record still being intact.
static void TestInterruptedRecord(const std::string& Repo)
{
	const auto Dir = TempDir("interrupted_record");
	auto* P = NewProfile(Repo, Dir);
	const FName Record("SaltRushLong");
	P->RememberTime("SaltRush", 71.f);
	P->RememberTime(Record, 160.f);
	const auto Paid = P->FinishRace("SaltRush", true, 3, Record, 150.75f);
	Expect(Paid.Points == 332 && P->RaceTime(Record) == 150.75f, "finish paid and timed");
	WriteRaw(Dir + "/SaltRushLong.txt", "160.0");
	WriteRaw(Dir + "/SaltRushLong.copy.txt", "160.0");
	P = NewProfile(Repo, Dir);
	Expect(P->HasUnwrittenProgress() && P->RaceTime(Record) == 150.75f && P->RaceTime("SaltRush") == 71.f, "loaded finish recovers its own route time");
	P->TryAgain(6.f);
	Expect(!P->HasUnwrittenProgress() && ARaceDirector::BestOn(Record) == 150.75f, "clock file repaired");
	// An older game may have beaten that record since the profile was written.
	WriteRaw(Dir + "/SaltRushLong.txt", "145.0");
	P = NewProfile(Repo, Dir);
	Expect(!P->HasUnwrittenProgress() && P->RaceTime(Record) == 145.f, "older version's improvement wins");
	P->Keep();
	Expect(P->Points() == 332 && !P->FinishRace("SaltRush", true, 0).bFirstWin && P->Points() == 402, "no repeated race bonus");
}
