// A trip that was left goes on where it was. Part of: play tripkeys <repo>
#include "Stage.h"
#include "TripBot.h"
#include "Arsenal.h"
#include "Dom/JsonObject.h"
#include "EndlessLand.h"
#include "LootField.h"
#include "SafeFile.h"
#include "TripBook.h"
#include "TripSave.h"
#include "TripSettings.h"
#include <cstdio>

int TestTripSaves()
{
	int Failed = 0;
	const auto Say = [&](bool bGood, const char* What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What); std::fflush(stdout); };
	const auto Text = [](const ARoadTrip& T) { TSharedRef<FJsonObject> O = FTripSave::Picture(T); for (const TCHAR* Not : { TEXT("special"), TEXT("chests"), TEXT("goldChests") }) O->RemoveField(Not); return FSafeFile::MakeText(O); };
	FTripSave::Forget(); FTripBook::Get().Pick("Route", "CoastRoad");
	UWorld* W = FStage::Open(TEXT("-TripSeed=31"), 31); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
	Say(!FTripSave::Keep(*T) && !FTripSave::Has(), "a trip that has hardly begun isn't kept");
	FTripBot Bot; Bot.Who = "player"; Bot.Dice.Initialize(31);
	for (float S = 0.f; S < 900.f && T->News.RoundSeconds < 260.f && !T->IsOver(); S += 1.f / 60.f) { T->HealCar(T->CarMax()); Bot.Drive(*T, 1.f / 60.f); W->Step(1.f / 60.f); }
	T->Meta.GiveGold(*T, T->Arms()->Load.Weapons[0].Name); T->Health = T->MaxHealth * .5f;
	Say(T->BossCount > 0 && T->Rank > 5, "somebody drives past the first boss");
	Say(FTripSave::Keep(*T) && FTripSave::Has(), "now it is kept");
	const FString Was = Text(*T); const float Power = T->Arms()->Load.Power.Area, Most = T->MaxHealth; const int32 Rank = T->Rank, Xp = T->Xp;
	FTripSave::GoOnNext();
	UWorld* V = FStage::Open(TEXT("-TripSeed=32"), 32); ARoadTrip* R = ARoadTrip::In(V); if (!R) return 1;
	const FString Is = Text(*R); Say(Is == Was, "everything is the same again");
	if (Is != Was) { int32 i = 0; while (i < Is.Len() && i < Was.Len() && Is[i] == Was[i]) ++i; std::printf("      was ..%s\n      is  ..%s\n", ToUtf8(*Was.Mid(FMath::Max(i - 60, 0), 160)).c_str(), ToUtf8(*Is.Mid(FMath::Max(i - 60, 0), 160)).c_str()); }
	Say(FMath::IsNearlyEqual(R->Arms()->Load.Power.Area, Power, .001f) && FMath::IsNearlyEqual(R->MaxHealth, Most, .5f) && R->Rank == Rank && R->Xp == Xp && FMath::IsNearlyEqual(R->Health, Most * .5f, 1.f), "and the car is as strong and as broken as it was");
	const TMap<FName, float> Counts = R->Meta.Counts(); const int32 Chests = int32(Counts.FindRef("Chests")), Bosses = int32(Counts.FindRef("Bosses"));
	FTripBot Next; Next.Who = "player"; Next.Dice.Initialize(7);
	for (float S = 0.f; S < 2.f; S += 1.f / 60.f) { R->HealCar(R->CarMax()); V->Step(1.f / 60.f); }
	Say(int32(R->Meta.Counts().FindRef("Bosses")) == Bosses && int32(R->Meta.Counts().FindRef("Chests")) <= Chests + 1 && R->BossCount == T->BossCount, "nothing counts twice");
	const float From = R->News.RoundSeconds; for (float S = 0.f; S < 90.f && R->News.RoundSeconds < From + 40.f; S += 1.f / 60.f) { R->HealCar(R->CarMax()); Next.Drive(*R, 1.f / 60.f); V->Step(1.f / 60.f); }
	Say(R->News.RoundSeconds >= From + 39.f && R->News.Kills > 0, "and it drives on");
	// Another trip ends it, and pays it out.
	FTripSave::Keep(*R); const float Money = float(R->Meta.MoneyNow()); const int32 Purse = FTripBook::Get().Money();
	UWorld* U = FStage::Open(TEXT("-TripSeed=33"), 33); ARoadTrip* N = ARoadTrip::In(U); if (!N) return 1;
	Say(FTripSave::Has() && N->BossCount == 0, "a new trip begins from nothing, and the old one still waits");
	N->Meta.Decide = [](const TArray<FTripCard>&) { return 0; }; for (float S = 0.f; S < 2.f; S += 1.f / 60.f) U->Step(1.f / 60.f);
	Say(!FTripSave::Has() && FTripBook::Get().Money() >= Purse + int32(Money) - 1, "until the new one is on the road, and then it is paid out");
	FTripSave::Forget(); FTripBook::Get().Forget();
	return Failed;
}
