// Included by Saves.cpp. Take a real between-wave checkpoint, not a picture of an
// empty crowd before the next wave's spawns. These worlds and files are synthetic.
namespace CheckpointWork
{
	static ARoundGame* Open(const std::string& Dir, UProfile*& P)
	{
		FHarnessThreads::bReal = true;
		auto* R = OpenCoastNormal(Dir, P);
		if (!R || !P) { Expect(false, "Coast opens"); return nullptr; }
		FNonstop::bOn = true; FNonstop::bByHand = false;
		R->SkipTo(26);
		R->Crowd()->PassTime(600.f);
		FRoundSave::Get().Finish();
		return R;
	}

	static void Populate(ACrowd& C, int32 Count)
	{
		for (int32 i = C.Alive(); i < Count; ++i)
			C.Spawn(i % 3 ? "SurferNoodles" : "Surfer", i % 4, 10.f + i % 150, 0.f, 1.f, 1.f);
		Expect(C.Alive() == Count, "the crowd is alive at capture");
	}

	// Reports still expand immediately. The queued checkpoint must produce exactly
	// this text, including object order, in addition to passing the gameplay tests.
	static std::string Expected(ARoundGame& R, UProfile& P)
	{
		const auto Root = MakeShared<FJsonObject>();
		Root->SetNumberField(TEXT("version"), 1);
		Root->SetNumberField(TEXT("rounds"), P.Payouts());
		Root->SetObjectField(TEXT("round"), FRoundSave::Picture(R, P));
		return ToUtf8(*FSafeFile::MakeText(Root));
	}

	static void Measure(bool Report)
	{
		const auto Dir = TempDir("checkpoint_work");
		UProfile* P = nullptr;
		auto* R = Open(Dir, P);
		if (!R) return;
		auto& Save = FRoundSave::Get();
		uint64 Empty = 0;
		for (int32 Count : { 0, 300, 950, 1000 })
		{
			if (!Report && Count && Count != 1000) continue;
			Populate(*R->Crowd(), Count);
			const auto Reference = Expected(*R, *P);
			std::vector<double> Samples;
			uint64 Nodes = 0;
			for (int32 i = 0; i < (Report ? 6 : 2); ++i)
			{
				const uint64 Before = FJsonValue::Created, Text = FJsonValue::Written;
				const double Start = Clock();
				Save.Keep(*R, *P);
				const double Ms = (Clock() - Start) * 1000.;
				Nodes = FJsonValue::Created - Before;
				Expect(FJsonValue::Written == Text, "no checkpoint JSON serialization on the game thread");
				if (!Count) Empty = Nodes;
				// A few fields for crowd-wide state are fine. A row per survivor is not.
				Expect(Nodes < 1000 && Nodes <= Empty + 64, "game thread constructed " + std::to_string(Nodes) + " JSON values, empty round " + std::to_string(Empty));
				Save.Finish();
				Expect(ReadRaw(Dir + "/Round.json") == Reference, "exact checkpoint bytes at " + std::to_string(Count));
				if (i) Samples.push_back(Ms);
			}
			if (Report) if (const char* Dump = std::getenv("HARNESS_RESUME_DUMP"))
				WriteRaw(std::string(Dump) + "/generated-" + std::to_string(Count) + ".json", ReadRaw(Dir + "/Round.json"));
			std::sort(Samples.begin(), Samples.end());
			if (Report) std::fprintf(stderr, "%4d live: %.3f ms median Keep, %llu caller JSON values, %zu bytes\n",
				Count, Samples[Samples.size()/2], (unsigned long long)Nodes, Reference.size());
		}
	}

	static void InFlight(const std::string&)
	{
		const auto Dir = TempDir("checkpoint_in_flight");
		UProfile* P = nullptr;
		auto* R = Open(Dir, P);
		if (!R) return;
		auto& Save = FRoundSave::Get();
		auto& Writer = FSaveWriter::Get();
		auto& C = *R->Crowd();
		Populate(C, 1000);
		C.Surfers[0].Tired.Add({ FName("Flight9"), C.Clock() + 8. });
		C.Surfers[1].bChestCarrier = true;
		R->Xp = 837;
		const auto Before = Expected(*R, *P);
		// Stop the queue before it can read a single captured row. No timing race
		// with the next wave, and no profile write may overtake the checkpoint.
		FSafeFile Gate(TEXT("gate"), true);
		std::promise<void> Release;
		auto Hold = Release.get_future().share();
		Writer.Prepare(Gate, [Hold] { Hold.wait_for(std::chrono::seconds(10)); return FString(TEXT("{}")); });
		Save.Keep(*R, *P);
		// Lock this capture in the queue before StartWave takes its own checkpoint.
		std::string First;
		Writer.Prepare(Gate, [&First, Dir] { First = ReadRaw(Dir + "/Round.json"); return FString(TEXT("{}")); });
		R->Xp = 912;
		C.Surfers[0].Tired.Reset();
		C.Surfers[1].bChestCarrier = false;
		R->StartWave();
		Expect(R->GetPhase() == ERoundPhase::Fighting, "the next wave starts before the checkpoint is prepared");
		C.Clear();
		R->Xp = 2345;
		Release.set_value();
		FCoreDelegates::OnPreExit.Broadcast();
		FSaveWriter::FDone Done;
		Expect(Writer.Take(Gate, Done) && Done.bGood, "the normal exit hook drains preparation and disk writes");
		Expect(First == Before, "the first queued save owns its original survivors and nested arrays");
		ResetRoundSaveSingleton();
		Expect(Save.Load(*R, *P) && R->Xp == 912 && C.Alive() == 1000, "leaving drains the newer pre-wave save too");
	}

	static void Interrupted(const std::string&)
	{
		const auto Dir = TempDir("checkpoint_interrupted");
		UProfile* P = nullptr;
		auto* R = Open(Dir, P);
		if (!R) return;
		auto& Save = FRoundSave::Get();
		auto& C = *R->Crowd();
		Populate(C, 1000);
		R->Xp = 71;
		Save.Keep(*R, *P);
		FCoreDelegates::OnHandleSystemError.Broadcast();
		const auto Good = ReadRaw(Dir + "/Round.json");
		Expect(Good == Expected(*R, *P), "the crash hook waits for crowd preparation and writing");
		Save.Finish();

		// Kill a fresh process with a new checkpoint waiting for preparation.
		// The existing interrupted-write tests cover later cuts during .new and rename.
		int Ready[2];
		if (pipe(Ready) != 0) { Expect(false, "could not set up the interruption"); return; }
		std::fflush(nullptr);
		const pid_t Child = fork();
		if (Child == 0)
		{
			close(Ready[0]);
			alarm(15); // a broken synchronous handoff must fail rather than hang the parent
			FSafeFile Blocked(TEXT("blocked"), true);
			FSaveWriter::Get().Prepare(Blocked, []() -> FString { for (;;) pause(); });
			R->Xp = 95;
			Save.Keep(*R, *P);
			FSaveWriter::Get().WaitAtMost(.001);
			const char Queued = 1;
			if (write(Ready[1], &Queued, 1) != 1) _exit(1);
			for (;;) pause();
		}
		close(Ready[1]);
		if (Child < 0) { close(Ready[0]); Expect(false, "could not fork"); return; }
		char Queued = 0;
		const ssize_t N = read(Ready[0], &Queued, 1);
		close(Ready[0]);
		kill(Child, SIGKILL);
		waitpid(Child, nullptr, 0);
		Expect(N == 1 && Queued == 1 && ReadRaw(Dir + "/Round.json") == Good, "a forced close before publication preserves the complete older file");
		ResetRoundSaveSingleton();
		Expect(Save.Load(*R, *P) && R->Xp == 71 && C.Alive() == 1000, "the recovered checkpoint can be played");
	}

}
