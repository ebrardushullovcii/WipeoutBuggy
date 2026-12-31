// Run by exchange_round.py. The two builds only exchange files they generated in a fresh temporary directory.
static void ExchangeRound(const std::string&)
{
	const char* Folder = std::getenv("HARNESS_EXCHANGE_TEMP");
	const char* Action = std::getenv("HARNESS_EXCHANGE_STEP");
	if (!Folder || !Action) { Expect(false, "use exchange_round.py"); return; }
	const std::string Root(Folder), Step(Action);
	const bool Endless = std::getenv("HARNESS_EXCHANGE_ENDLESS") != nullptr;
	UProfile* P = nullptr;
	const std::string Local = TempDir("exchange_round");
	ARoundGame* R = OpenCoastNormal(Local, P);
	if (!R || !P) { Expect(false, "Coast opens"); return; }
	const std::string File = Root + "/checkpoint.json";
	if (Step == "write")
	{
		R->SkipTo(9);
		if (Endless)
		{
			R->WaveNow = R->WaveCount(); R->Phase = ERoundPhase::Won; R->KeepGoing();
			R->WaveNow += 3; R->AddExtraWave();
		}
		R->Xp = 10000;
		ATowerActor* T = R->Build(0, "WaterCannon");
		if (!T) { Expect(false, "test tower"); return; }
		T->Upgrade(0); T->Bar = 123.f;
		R->Xp = 4321; R->News.Kills = 73;
		R->Arms()->Load.Give("WhaleDrop", 3); R->Arms()->Refresh();
		R->Loot()->Decide = nullptr;
		R->Loot()->Open(true);
		Expect(R->IsPicking() && R->Loot()->Offers().Num(), "checkpoint has a golden choice");
	}
	else
	{
		WriteRaw(Local + "/Round.json", ReadRaw(File));
		ResetRoundSaveSingleton();
		if (!FRoundSave::Get().Load(*R, *P)) { Expect(false, "the other build's checkpoint did not load"); return; }
		Expect(!R->FromMoment() && R->IsEndless() == Endless && (Endless ? R->ExtraCleared() == 3 : R->Wave() == 8), "same real round and wave");
		Expect(R->Xp == 4321 && R->News.Kills == 73, "same XP and kills");
		Expect(R->TowerAt(0) && R->TowerAt(0)->Tier[0] == 1 && R->TowerAt(0)->Bar == 123.f, "same tower investment");
		Expect(R->Arms()->Load.WeaponLevel("WhaleDrop") == 3, "same weapon");
		Expect(R->IsPicking() && R->Loot()->bOpenGold && R->Loot()->Offers().Num(), "pending golden choice");
	}
	KeepNow(*R, *P);
	const std::string Bytes = ReadRaw(Local + "/Round.json");
	Expect(!Bytes.empty(), "round written");
	if (Step != "read") WriteRaw(File, Bytes);
}
