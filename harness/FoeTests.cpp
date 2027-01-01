// Does everything you fight in Road Trip still work? play foes <repo>: sends every event, elite, boss and theme once at a driving car that can't break, then drives through a stretch of the endless part.
// Prints one line for each check and returns 1 if one failed.
#include "Stage.h"
#include "BuggyPawn.h"
#include "RoadTrip.h"
#include "TripBot.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include <cstdio>
#include <unistd.h>

int TestFoes(const std::string& Repo)
{
	int Failed = 0;
	const auto Say = [&](bool bGood, const std::string& What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What.c_str()); std::fflush(stdout); };
	FHarnessFiles::Saved = "/tmp/foes/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
	UWorld* W = FStage::Open(TEXT("-TripSeed=1"), 1); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
	FTripBot Bot; Bot.Who = "good"; Bot.Dice.Initialize(1);
	FTripFoes& Foes = T->Enemies();
	bool bSound = true;
	const auto Drive = [&](float Seconds)
	{
		for (const float End = T->News.RoundSeconds + Seconds; T->News.RoundSeconds < End && !T->IsOver();)
		{
			T->HealCar(T->CarMax()); Bot.Drive(*T, 1.f / 60.f); W->Step(1.f / 60.f);
			const FVector At = T->Car()->GetActorLocation();
			bSound &= !At.ContainsNaN() && FMath::IsFinite(T->CarHealth()) && T->Crowd()->Alive() <= TripSettings::Limit + 400;
		}
		return !T->IsOver() && bSound;
	};
	const auto Name = [](FName N) { return ToUtf8(*N.ToString()); };
	Drive(5.f);
	for (const FName Each : FTripFoes::Events()) { for (int32 i = 0; i < 20 && T->BossId; ++i) { T->BeatBoss(); Drive(1.f); } const bool bKnown = Foes.Event(*T, Each); const TMap<FString, float> Old = T->News.CarBy; const bool bFine = Drive(10.f); const FString Key = TEXT("Trip ") + Each.ToString(); const float Cost = T->News.CarBy.FindRef(Key) - Old.FindRef(Key); Say(bKnown && bFine, "event " + Name(Each) + (Cost > 0.f ? ", cost " + std::to_string(int(100.f * Cost / T->CarMax())) + "% of a car" : std::string())); }
	for (int32 i = 1; i < int32(ETripTwist::Num); ++i) { Foes.SendElite(*T, ETripTwist(i)); Say(Drive(6.f), "elite " + ToUtf8(FTripFoes::TwistName(ETripTwist(i)))); }
	for (int32 i = 0; i < Foes.Minutes.Num(); ++i)
	{
		bool bKnown = true;
		for (const auto& E : Foes.Minutes[i].Events) bKnown &= FTripFoes::Events().Contains(E.Key);
		for (const auto& M : Foes.Minutes[i].Mix) bKnown &= FGameData::Get().Enemies.Contains(M.Key);
		Foes.SetTheme(*T, i); Say(bKnown && Drive(4.f), "theme " + Name(Foes.Minutes[i].Name));
	}
	for (int32 i = 0; i < Foes.Bosses.Num(); ++i)
	{
		const FName Who = Foes.Bosses[i].Name;
		const int32 Before = Foes.BossesAlive();
		T->CallBoss(Who);
		const bool bCame = Foes.BossesAlive() == Before + 1;
		Say(bCame && Drive(14.f), "boss " + Name(Who));
	}
	Foes.GoEndless(*T);
	for (int32 i = 1; i <= 7; ++i) { const bool bFine = Drive(60.f); int32 Many = 0; for (const auto& C : Foes.Curses) Many += C.Value; Say(bFine && Many >= i, "endless minute " + std::to_string(i) + ", dangers so far " + std::to_string(Many)); }
	std::printf("%d failed\n", Failed);
	return Failed ? 1 : 0;
}
