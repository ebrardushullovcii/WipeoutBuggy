// Included by Saves.cpp. Both children start before there is a world, a writer or a physics thread.
// The control never loads a snapshot. The other child takes the same inputs through a real save.
namespace ContinueMinute
{
	constexpr int32 Hz = 30;
	constexpr int32 Samples[] = { 0, -1, 1, 5, 15, 30, 45, 60 };

	// The save itself is not an oracle. Also record live facts that have disappeared from saves before.
	static TSharedRef<FJsonObject> Observe(ARoundGame& R, UProfile& P)
	{
		const auto O = FRoundSave::Snap(R, P);
		const auto Facts = MakeShared<FJsonObject>();
		Facts->SetNumberField(TEXT("phase"), int32(R.GetPhase()));
		Facts->SetNumberField(TEXT("alive"), R.Crowd()->Alive());
		Facts->SetNumberField(TEXT("waveKills"), R.News.WaveKills);
		Facts->SetNumberField(TEXT("opened"), R.Loot()->Opened);
		Facts->SetNumberField(TEXT("missed"), R.Loot()->Missed);
		Facts->SetNumberField(TEXT("marked"), R.Loot()->MarkedDrops);
		Facts->SetNumberField(TEXT("charge"), R.Car()->GetState().Boost);
		Facts->SetNumberField(TEXT("vertical"), R.Car()->GetState().Velocity.Z);
		Facts->SetNumberField(TEXT("air"), R.Car()->GetState().AirTime);
		if (auto* E = AEndless::Of(&R))
		{
			Facts->SetNumberField(TEXT("seen"), E->Seen);
			Facts->SetBoolField(TEXT("undo"), E->CanUndo());
		}
		TArray<TSharedPtr<FJsonValue>> Towers;
		for (const ATowerActor* T : R.AllTowers())
		{
			const auto Row = MakeShared<FJsonObject>();
			Row->SetStringField(TEXT("kind"), T->Info->Name.ToString());
			Row->SetNumberField(TEXT("index"), T->Index);
			Row->SetNumberField(TEXT("squares"), T->Squares);
			Row->SetNumberField(TEXT("cooldown"), T->Cooldown);
			Row->SetNumberField(TEXT("charge"), T->Charge);
			Towers.Add(MakeShared<FJsonValueObject>(Row));
		}
		Facts->SetArrayField(TEXT("order"), Towers);
		TArray<TSharedPtr<FJsonValue>> Live;
		for (const auto& S : R.Crowd()->Surfers) if (!S.bDead)
		{
			const auto Row = MakeShared<FJsonObject>();
			Row->SetNumberField(TEXT("id"), S.Id);
			Row->SetNumberField(TEXT("mood"), int32(S.Mood));
			Row->SetNumberField(TEXT("boss"), int32(S.Boss.Act));
			Row->SetNumberField(TEXT("slow"), S.Slowed(R.Crowd()->Clock()));
			Row->SetBoolField(TEXT("carrier"), S.bChestCarrier);
			Live.Add(MakeShared<FJsonValueObject>(Row));
		}
		Facts->SetArrayField(TEXT("live"), Live);
		O->SetObjectField(TEXT("observed"), Facts);
		return O;
	}

	static int Drive(const std::string& Dir, const char* Map, bool Endless, int32 At, bool Continue)
	{
		if (!FStage::LoadMap(MapsFolder, FString(Map))) return 1;
		UProfile* P = nullptr;
		ARoundGame* R = OpenCoastNormal(Dir, P, "NanaNitro", "Easy", Map);
		if (!R || !R->Car() || !P) return 2;
		R->RoundSeed = Endless ? 701 : 421;
		R->Restart(true);
		R->bEndlessHealth = true;
		if (Endless)
		{
			R->WaveNow = R->WaveCount();
			R->Phase = ERoundPhase::Won;
			R->KeepGoing();
		}
		else R->SkipTo(3);
		R->Xp = 10000;
		for (int32 i = 0; i < R->Roads.Sites.Num(); ++i)
			if (R->Roads.Sites[i].Kind != INDEX_NONE && R->Build(i, "WaterCannon")) break;
		if (!R->Towers.Num()) return 3;
		// Let map actors discover the round and register their tick prerequisites on both sides.
		// A real checkpoint can only be made once the first wave has already played.
		if (auto* House = AMapTricks::Get(R->GetWorld())) House->Tick(0.f);
		if (auto* Water = AMovingWater::Get(R->GetWorld())) Water->Tick(0.f);
		if (auto* Show = AWaterShow::Get(R->GetWorld())) Show->Tick(0.f);
		auto Step = [&]()
		{
			if (R->IsPicking())
			{
				auto* L = R->Loot();
				if (L->Asks().Num()) L->Answer(L->Asks()[0]);
				if (L->IsFullChest()) L->TakeFull(EFullPrize::Xp);
				else if (L->Offers().Num()) L->Take(0);
				L->Close();
			}
			if (R->CanStartWave()) R->StartWave();
			R->GetWorld()->Step(1.f / Hz);
		};
		// A report is practice. Start both sides as practice so the control cannot earn hats either.
		if (At) R->Setup.bFromMoment = true;
		for (int32 i = 0; i < At * Hz; ++i) Step();
		if (Continue)
		{
			if (!At)
			{
				KeepNow(*R, *P);
				ResetRoundSaveSingleton();
				if (!FRoundSave::Get().Load(*R, *P) || R->FromMoment()) return 4;
			}
			else
			{
				const auto M = ThroughText(FRoundSave::Snap(*R, *P));
				if (!M || !FRoundSave::Get().LoadOther(*R, *P, M.ToSharedRef()) || !R->FromMoment()) return 5;
			}
			R->bEndlessHealth = true;
		}
		// A camera cut wakes every off-screen turret. Apply the same visual input on
		// both drives so the renderer samples their barrels on the same frames.
		FViewCull::NotifyCameraCut(R->GetWorld(), 2, false);
		int32 Frame = 0;
		for (int32 Second : Samples)
		{
			while (Frame < (Second < 0 ? 1 : Second * Hz))
			{
				Step(); ++Frame;
			}
			WriteRaw(Dir + "/" + std::to_string(Second) + ".json", ToJsonStr(Observe(*R, *P)));
		}
		FSaveWriter::Get().Wait();
		return R->Crowd()->Clock() > 55. ? 0 : 6;
	}

	static void Compare(const char* Map, bool Endless, int32 At)
	{
		const std::string Label = std::string(Map) + (Endless ? " endless" : " normal") + " at " + std::to_string(At);
		const auto A = TempDir("control"), B = TempDir("continued");
		for (bool Load : { false, true })
		{
			const pid_t Child = fork();
			if (Child == 0) _exit(Drive(Load ? B : A, Map, Endless, At, Load));
			int Status = 0;
			if (Child < 0 || waitpid(Child, &Status, 0) != Child || !WIFEXITED(Status) || WEXITSTATUS(Status))
			{
				Expect(false, Label + (Load ? " continued" : " control") + " could not finish, status " + std::to_string(Status));
				return;
			}
		}
		for (int32 Second : Samples)
		{
			const auto File = "/" + std::to_string(Second) + ".json";
			const auto Control = ParseJson(ReadRaw(A + File)), Loaded = ParseJson(ReadRaw(B + File));
			if (const char* Dump = std::getenv("HARNESS_RESUME_DUMP"))
			{
				const auto To = std::string(Dump) + "/" + Label + "-" + std::to_string(Second);
				WriteRaw(To + "-before.json", ReadRaw(A + File));
				WriteRaw(To + "-after.json", ReadRaw(B + File));
			}
			const auto First = Differs(Control, Loaded);
			if (!First.empty())
			{
				Expect(false, Label + (Second < 0 ? " first frame " : " +" + std::to_string(Second) + "s ") + First);
				break;
			}
		}
	}

	static void Test(const std::string&)
	{
		const char* Only = std::getenv("HARNESS_RESUME_MAP");
		bool Played = false;
		for (const char* Map : { "Coast", "Redwater", "Dam", "Ship", "Corn", "Airport", "Ski", "Moon" })
		{
			if (Only && std::string(Only) != Map) continue;
			Played = true;
			for (bool Endless : { false, true })
			{
				if (const char* Mode = std::getenv("HARNESS_RESUME_MODE"); Mode && Endless != (std::string(Mode) == "endless")) continue;
				if (const char* At = std::getenv("HARNESS_RESUME_AT"))
				{
					Compare(Map, Endless, std::clamp(std::atoi(At), 0, 600));
					continue;
				}
				if (std::getenv("HARNESS_RESUME_FIGHTS"))
				{
					for (int32 At : { 1, 7, 20 }) Compare(Map, Endless, At);
				}
				else Compare(Map, Endless, 0);
			}
		}
		Expect(Played, "HARNESS_RESUME_MAP did not match any defense map");
	}
}
