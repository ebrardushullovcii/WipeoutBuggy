// Included by Saves.cpp. Each case has its own profile and runs again on a slow disk.
	static SMenuScreens* EndingAt(const std::string& Dir, ARoundGame*& R, UProfile*& P, ADamFinale*& F)
	{
		R = OpenCoastNormal(Dir, P, "NanaNitro", "Easy", "Dam");
		if (!R || !P) { Expect(false, "opened map"); return nullptr; }
		auto* PC = Cast<ARoundController>(R->GetWorld()->GetFirstPlayerController());
		PC->Menus = MakeShared<SMenuScreens>();
		PC->Menus->Construct(SMenuScreens::FArguments(), PC);
		auto* M = PC->Menu();
		M->Round = R; M->Open(EMenu::None);
		F = ADamFinale::Get(R->GetWorld());
		if (!F || !F->FindAll()) { Expect(false, "ending controller"); return nullptr; }
		F->NewRound();
		return M;
	}

	static void LastFight(ARoundGame& R, ADamFinale& F, bool bInstant = false)
	{
		R.WaveNow = R.WaveCount() - 1; R.StartWave(); FRoundSave::Get().Finish();
		F.Tick(.016f); R.SkipQueue();
		auto& Boss = R.Crowd()->Spawn("SurferKing", 3, 20.f, 0.f, 1.f, 1.f);
		if (!bInstant) F.Tick(.016f);
		R.Crowd()->Hurt(Boss, Boss.MaxHealth * 5, { INDEX_NONE, "PersonalWave" });
		R.CheckEnd(); F.Tick(.016f);
		Expect(F.Act() == EFinaleAct::Win && R.GetPhase() == ERoundPhase::Won, "entered ending");
	}

	static void TestEndSequence(const std::string& Repo)
	{
		const std::string Dir = TempDir("finish");
		if (!FStage::LoadMap(MapsFolder, TEXT("Dam"))) { Expect(false, "loaded map"); return; }
		UProfile* P = nullptr; ARoundGame* R = nullptr; ADamFinale* F = nullptr;
		auto* M = EndingAt(Dir, R, P, F);
		if (!M) return;
		LastFight(*R, *F);
		M->Watch(.016f);
		const int32 Paid = P->Points(), Given = P->GivenNow;
		Expect(Paid == 610 + 200 && P->Payouts() == 1 && P->HasWon("Dam"), "win paid once, with a new save's first points");
		M->SaveUnfinished();
		ResetRoundSaveSingleton();
		M = EndingAt(Dir, R, P, F);
		if (!M) return;
		auto& S = FRoundSave::Get();
		Expect(S.Has(*P) && S.Worth(*P) == 0 && S.Line() == TEXT("after the win"), "continue without a second payment");
		M->Open(EMenu::Title);
		M->Continue();
		M->Watch(.016f);
		Expect(R->GetPhase() == ERoundPhase::Won && F->Act() == EFinaleAct::Win && !M->IsOpen(), "Continue returns to the ending");
		Expect(P->Payouts() == 1 && P->Points() == Paid && P->GivenNow == Given && F->PointsForRound() == Paid, "payment stays put");
		if (F->Act() != EFinaleAct::Win) return;
		R->HurtCar(100000.f);
		Expect(R->GetPhase() == ERoundPhase::Won, "late damage cannot take the win");
		if (F->GotRing.IsEmpty()) { Expect(false, "bonus available"); return; }
		F->GotRing[0] = true;
		F->EndT = F->Clock = FFinalePlan::Get().Rule("ResultsAt") - .01f;
		F->Tick(.05f);
		const int32 Bonus = F->PointsForRide();
		Expect(Bonus > 0 && P->Points() == Paid + Bonus && !S.Has(*P), "bonus and checkpoint retire together");
		M->SaveUnfinished();
		auto* After = NewProfile(Repo, Dir); ResetRoundSaveSingleton();
		Expect(!S.Has(*After) && After->Points() == Paid + Bonus && After->Payouts() == 1, "completed result stays complete");
	}

	static void TestEndFocus(const std::string&)
	{
		if (!FStage::LoadMap(MapsFolder, TEXT("Dam"))) { Expect(false, "loaded map"); return; }
		UProfile* P = nullptr; ARoundGame* R = nullptr; ADamFinale* F = nullptr;
		auto* M = EndingAt(TempDir("focus"), R, P, F);
		if (!M) return;
		LastFight(*R, *F);
		M->Watch(.016f);
		F->Player()->bWatchesWindow = true;
		const float Time = F->EndSeconds();
		ARoundController* PC = F->Player();
		const auto Key = [PC](FKey K, EInputEvent E) { PC->InputKey(FInputKeyEventArgs::CreateSimulated(K, E, E == IE_Pressed ? 1.f : 0.f)); };
		F->bWonBefore = true; // then one press skips, and the one that goes on must not
		{
			const TGuardValue<bool> Slate(FSlateApplication::bInitialized_, true), Away(FSlateApplication::bActive_, false);
			PC->PauseForWindow(TEXT("lost the front"));
			for (int i = 0; i < 20; ++i) F->Tick(.05f);
		}
		Expect(F->EndSeconds() == Time, "waits when the window is away");
		Expect(F->Holds() && R->GetWorld()->IsPaused(), "the whole world waits with it");
		for (int i = 0; i < 20; ++i) F->Tick(.05f);
		Expect(F->Holds() && F->EndSeconds() == Time, "coming back alone doesn't start it");
		Key(EKeys::SpaceBar, IE_Pressed);
		F->Tick(.05f);
		Expect(!F->Holds() && !R->GetWorld()->IsPaused() && F->EndSeconds() == Time, "a press goes on and skips nothing");
		PC->FlushPressedKeys();
		F->bWonBefore = false;
		{
			const TGuardValue<bool> Paused(R->GetWorld()->bPaused_, true);
			F->Tick(.05f);
			Expect(F->EndSeconds() == Time && F->Act() == EFinaleAct::Win, "pausing cannot skip or end it");
		}
		F->Player()->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_FaceButton_Bottom, IE_Pressed, 1.f));
		F->EndT = 8.f;
		for (int i = 0; i < 26; ++i) F->Keys(.05f);
		Expect(F->EndT == 8.f, "holding boost from driving cannot skip the first ending");
		F->Player()->FlushPressedKeys(); F->Keys(.05f);
		F->Player()->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_FaceButton_Bottom, IE_Pressed, 1.f));
		for (int i = 0; i < 26; ++i) F->Keys(.05f);
		Expect(F->EndT > 8.f, "a new deliberate hold still skips");
	}

	static void TestInstantFinish(const std::string&)
	{
		if (!FStage::LoadMap(MapsFolder, TEXT("Dam"))) { Expect(false, "loaded map"); return; }
		UProfile* P = nullptr; ARoundGame* R = nullptr; ADamFinale* F = nullptr;
		auto* M = EndingAt(TempDir("instant"), R, P, F);
		if (!M) return;
		LastFight(*R, *F, true);
		M->Watch(.016f);
		Expect(FTankHats::Owns("Crown"), "an immediate win still earns the hat");
	}

	/** With fingers: a thumb steers the last ride and doesn't skip it, the skip has its own button, and a tap presses what it lies on. */
	static void TestEndFingers(const std::string&)
	{
		if (!FStage::LoadMap(MapsFolder, TEXT("Dam"))) { Expect(false, "loaded map"); return; }
		UProfile* P = nullptr; ARoundGame* R = nullptr; ADamFinale* F = nullptr;
		auto* M = EndingAt(TempDir("end_fingers"), R, P, F);
		if (!M) return;
		LastFight(*R, *F);
		M->Watch(.016f);
		const FVector2f Window(2868.f, 1320.f);
		F->bWonBefore = true; // then any press used to skip at once
		F->EndT = F->Clock = FFinalePlan::Get().Rule("ClearAt") + 1.f;
		F->Tick(.05f);
		const float Before = F->Slide;
		Expect(F->Finger(ETouchType::Began, FVector2f(700.f, 800.f), Window), "the ride takes the finger");
		F->Finger(ETouchType::Moved, FVector2f(900.f, 800.f), Window);
		for (int32 i = 0; i < 10; ++i) F->Tick(.05f);
		Expect(F->Slide > Before + .2f && !F->ShowsCard() && F->CanSkip(), "a thumb to the right slides the board and skips nothing");
		F->Finger(ETouchType::Ended, FVector2f(900.f, 800.f), Window);
		const float Fit = 1320.f / 1080.f, Off = (2868.f - 1920.f * Fit) * .5f;
		F->Finger(ETouchType::Began, FVector2f(Off + 1700.f * Fit, 930.f * Fit), Window);
		F->Tick(.05f);
		Expect(!F->CanSkip(), "the skip button skips");
		F->Finger(ETouchType::Ended, FVector2f(Off + 1700.f * Fit, 930.f * Fit), Window);
		for (int32 i = 0; i < 1000 && F->ResultSeconds() < .6f; ++i) F->Tick(.05f);
		const FVector2f MainMenu(Off + (884.f + 2.f * 334.f + 100.f) * Fit, 975.f * Fit);
		F->Finger(ETouchType::Began, MainMenu, Window);
		F->Finger(ETouchType::Ended, FVector2f(100.f, 100.f), Window);
		Expect(F->Act() == EFinaleAct::Win && F->Choice() == 2, "sliding off a button presses nothing");
		F->Finger(ETouchType::Began, MainMenu, Window);
		F->Finger(ETouchType::Ended, MainMenu, Window);
		Expect(M->Current() == EMenu::Title, "a tap on Main menu goes there");
	}

	static void TestWinTwice(const std::string& Repo)
	{
		const std::string Dir = TempDir("two_wins");
		if (!FStage::LoadMap(MapsFolder, TEXT("Dam"))) { Expect(false, "loaded map"); return; }
		UProfile* P = nullptr; ARoundGame* R = nullptr; ADamFinale* F = nullptr;
		auto* M = EndingAt(Dir, R, P, F);
		if (!M) return;
		auto& S = FRoundSave::Get();
		for (int32 Win = 0; Win < 2; ++Win)
		{
			if (Win)
			{
				R->Restart(); F->NewRound();
				M->bPaidOut = false;
			}
			LastFight(*R, *F);
			if (!Win) WriteRaw(Dir + "/Round.new.json/blocked", "only the round is unwritable");
			M->Watch(.016f);
			Expect(F->CanWaitOnTitle() && F->bWonBefore == (Win > 0), "the first and second win remember the right skip rule");
			const int32 Bank = P->Points();
			const int32 Count = P->Payouts();
			F->WaitOnTitle();
			Expect(M->Current() == EMenu::Title && S.Has(*P), "the title offers Continue");
			if (!Win)
			{
				Expect(S.bUnsaved, "the old checkpoint could not be cleared");
				fs::remove_all(Dir + "/Round.new.json");
				S.Watch(*R, *P, 6.f); S.Finish();
				Expect(!S.bUnsaved && ReadRaw(Dir + "/Round.json").find("finishPayout") == std::string::npos, "retry never detaches a paid checkpoint from its profile");
				ResetRoundSaveSingleton();
			}
			M->Continue(); M->Watch(.016f);
			Expect(F->bWonBefore == (Win > 0) && P->Points() == Bank && P->Payouts() == Count, "resuming preserves skip and pays nothing");
			for (int i = 0; i < 1000 && F->ResultSeconds() < .6f; ++i) F->Tick(.05f);
			Expect(F->ResultSeconds() >= .5f && F->bPaid && !S.Has(*P), "the ending reaches its choices");
			const int32 After = P->Points();
			Expect(After == Bank + F->PointsForRide(), "only the bonus was added");
			F->Press(Win ? 2 : 0);
			Expect(Win ? M->Current() == EMenu::Title : R->IsEndless(), "both exits work");
			Expect(P->Points() == After && P->Payouts() == Count, "no repeat payment at exit");
		}
		auto* Loaded = NewProfile(Repo, Dir);
		Expect(Loaded->Payouts() == 2 && Loaded->Points() == P->Points() && Loaded->StarsOn("Dam") == 1, "two wins and one star survive restart");
	}

	static void TestEndDiskFailure(const std::string& Repo)
	{
		const std::string Dir = TempDir("end_disk");
		if (!FStage::LoadMap(MapsFolder, TEXT("Dam"))) { Expect(false, "loaded map"); return; }
		UProfile* P = nullptr; ARoundGame* R = nullptr; ADamFinale* F = nullptr;
		auto* M = EndingAt(Dir, R, P, F);
		if (!M) return;
		LastFight(*R, *F);
		M->SaveUnfinished(); // before the next menu update
		ResetRoundSaveSingleton();
		auto& S = FRoundSave::Get();
		const int32 Paid = P->Points();
		Expect(Paid == 610 + 200 && S.Has(*P) && S.IsFinish(*P), "a close before the controller tick keeps the ending");
		FSafeFile::bPretendFull = true;
		S.CompleteFinish(*P, 15);
		Expect(P->bUnsaved && P->Points() == Paid + 15, "awarded in memory");
		FSafeFile::bPretendFull = false;
		auto* Reopened = NewProfile(Repo, Dir); ResetRoundSaveSingleton();
		Expect(Reopened->Points() == Paid && S.Has(*Reopened) && S.IsFinish(*Reopened), "no bonus without retiring its checkpoint");
		S.CashIn(*Reopened); S.CashIn(*Reopened);
		auto* After = NewProfile(Repo, Dir); ResetRoundSaveSingleton();
		Expect(!S.Has(*After) && After->Points() == Paid && After->Payouts() == 1, "replacing the ending keeps the win and pays nothing extra");
	}

	static void TestEndingLoss(const std::string& Repo)
	{
		const std::string Dir = TempDir("end_loss");
		if (!FStage::LoadMap(MapsFolder, TEXT("Dam"))) { Expect(false, "loaded map"); return; }
		UProfile* P = nullptr; ARoundGame* R = nullptr; ADamFinale* F = nullptr;
		auto* M = EndingAt(Dir, R, P, F);
		if (!M) return;
		R->WaveNow = R->WaveCount() - 1; R->StartWave(); F->Tick(.016f);
		R->Lose(false);
		F->Tick(.016f); M->Watch(.016f);
		Expect(F->Act() == EFinaleAct::Lose && P->Payouts() == 1, "a defeat pays the cleared waves");
		const int32 Paid = P->Points();
		M->SaveUnfinished(); ResetRoundSaveSingleton();
		auto* After = NewProfile(Repo, Dir);
		Expect(!FRoundSave::Get().Has(*After) && After->Payouts() == 1 && After->Points() == Paid && !After->HasWon("Dam"), "no win or pending ending on a loss");
	}

	static void TestAirChallenge(const std::string&)
	{
		if (!FStage::LoadMap(MapsFolder, TEXT("Airport"))) { Expect(false, "loaded airport"); return; }
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("air_clock"), P, "NanaNitro", "Easy", "Airport");
		if (!R || !P || !R->Car()) { Expect(false, "player car"); return; }
		P->Unlock("Map", "Airport");
		FChallenges Goals;
		auto& State = R->Car()->State;
		State.GroundedWheels = 0;
		for (int32 i = 1; i <= 3; ++i) { State.AirTime = float(i) / 10.f; Goals.Watch(*R, *P, .1f); }
		Expect(P->Challenge("CaptainJetlag") == 0, "first 0.3 seconds of a jump do not count");
		for (int32 i = 4; i <= 10; ++i) { State.AirTime = float(i) / 10.f; Goals.Watch(*R, *P, .1f); }
		Expect(FMath::Abs(P->Challenge("CaptainJetlag") - .7f) < .001f && FChallenges::Text("CaptainJetlag").Contains(TEXT("0.3")), "the lock explains why a one-second jump earns 0.7 seconds");
	}
	static void TestJumpRecord(const std::string& Repo)
	{
		const auto Dir = TempDir("best_jump");
		if (!FStage::LoadMap(MapsFolder, TEXT("Moon"))) { Expect(false, "loaded Moon"); return; }
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(Dir, P, "NanaNitro", "Easy", "Moon");
		if (!R || !P || !R->Car()) { Expect(false, "player car"); return; }
		P->Unlock("Map", "Moon");
		FChallenges Goals;
		auto Land = [&](float Time)
		{
			FBuggyLanding Landing;
			Landing.AirTime = Time; Landing.bClean = true;
			R->CarLanded(Landing, .4f);
			Goals.Watch(*R, *P, .016f);
		};
		Land(1.2f);
		Expect(FChallenges::Progress("AuntieGravity", *P).Contains(TEXT("1.2")), "shorter landings are still personal bests");
		Land(3.98f);
		Expect(!P->Owns("Driver", "AuntieGravity") && Goals.Notes.ContainsByPredicate([](const auto& N) { return N.Driver == "AuntieGravity" && N.Text.Contains(TEXT("3.9")); }), "a near miss cannot be shown as four out of four");
		P->Keep();
		Expect(FChallenges::Progress("AuntieGravity", *NewProfile(Repo, Dir)).Contains(TEXT("3.9")), "the garage displays the same result after restart");
		Land(4.f);
		Expect(P->Owns("Driver", "AuntieGravity"), "four seconds still unlock the driver");
	}

	// Uses the Coast world on CI. Only the map name and boss event matter to the hat rules.
	static void TestBossHats(const std::string&)
	{
		UProfile* P = nullptr;
		auto* R = OpenCoastNormal(TempDir("boss_hats"), P);
		if (!R || !P) { Expect(false, "opened round"); return; }
		TActorIterator<ADriveMap> Map(R->GetWorld());
		auto* Odd = ASurprises::Of(R);
		if (!Map || !Odd) { Expect(false, "map and hats"); return; }
		for (const FName Name : { FName("SharkFin"), FName("HensNest") })
		{
			const auto* Hat = FTankHats::Find(Name);
			if (!Hat) { Expect(false, "hat present"); continue; }
			const TGuardValue<FName> Here(Map->MapName, Hat->Map);
			R->Phase = ERoundPhase::Fighting;
			Odd->BossBeaten(Hat->Foe);
			Expect(!Odd->Hats.IsDone(*R, *Hat) && Hat->What.Contains(TEXT("win")), "the lock explains that the round must also be won");
			R->Phase = ERoundPhase::Won;
			if (Name == "SharkFin")
			{
				const TGuardValue<bool> Rescued(Odd->Hats.bRescued, true);
				Expect(!Odd->Hats.IsDone(*R, *Hat), "a rescue still disqualifies the no-wreck challenge");
			}
			Expect(Odd->Hats.IsDone(*R, *Hat), "defeat and win together meet the goal");
		}
	}
