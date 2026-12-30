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
