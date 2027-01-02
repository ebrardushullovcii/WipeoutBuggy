// The weapons and merges only Road Trip has: play tripmore <repo> arms
#include "TripMore.h"
#include "Arsenal.h"
#include "GameData.h"
#include "TripArms.h"
#include "TripBot.h"

static std::string Str(const FString& S) { return std::string(ToUtf8(*S)); }

static FTripMore Mine("arms", [](FTripCheck& Say)
{
	// Rounds and races read the usual tables, and there is nothing new in them.
	FGameData::bTripArms = false;
	FGameData::Get().Reload();
	bool bClean = true;
	for (const TCHAR* N : FTripArms::Names()) { const bool b = !FGameData::Get().Table("weapons").Find(N) && !FGameData::Get().Table("super_weapons").Find(N); if (!b) std::printf("%s %d%d%d%d\n", ToUtf8(N).c_str(), !!FGameData::Get().Table("weapons").Find(N), 0, !!FGameData::Get().Table("super_weapons").Find(N), !!FLoadout::Evolution(N)); bClean &= b; }
	Say(bClean && FTripArms::Names().Num() >= 10, "outside a trip there is none of them");

	const float Xp = TripSettings::XpRate, Period = TripSettings::BossPeriod; const auto Prizes = TripSettings::Prizes;
	TripSettings::XpRate = 0.f; TripSettings::Prizes = 0; TripSettings::BossPeriod = 1e6f; // no cards, or the rest of the car does all the work
	ARoadTrip* T = Say.Open(5);
	Say.Drive(T, 2.f);
	bool bThere = true;
	for (const TCHAR* N : FTripArms::Names()) bThere &= FGameData::Get().Table("weapons").Find(N) != nullptr;
	Say(bThere, "in a trip all of them are there");

	// In the crowd of minute 6, with somebody at the wheel.
	FTripBot Bot; Bot.Who = "player"; Bot.Dice.Initialize(5);
	const auto Drive = [&](float Seconds) { for (; Seconds > 0.f; Seconds -= 1.f / 60.f) { T->HealCar(T->CarMax()); Bot.Drive(*T, 1.f / 60.f); Say.World->Step(1.f / 60.f); } };
	FLoadout& L = T->Arms()->Load;
	L.Clear(); T->Arms()->Refresh();
	T->News.ExactSeconds = T->News.RoundSeconds = 360.f;
	// The trip sends its own people too, but where the car is there should always be somebody.
	const auto Fill = [&] { const FVector C = T->Car()->GetActorLocation(); const FVector2f At(C.X, C.Y); for (int32 i = 0; i < 120; ++i) { const float A = i * 2.4f, R = 700.f + 9.f * i; T->Send(i % 20 == 19 ? "SurferLeader" : "Surfer", At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * R, 1.f); } };
	for (const TCHAR* N : FTripArms::Names())
	{
		const FName Name(N);
		const bool bSuper = FGameData::Get().TripTable("weapons").Get(Name).Text("Kind") == TEXT("Super");
		const std::string Title = Str(FGameData::Get().TripTable("weapons").Get(Name).Text("DisplayName"));
		for (int32 Turn = bSuper ? 1 : 0; Turn < 2; ++Turn)
		{
			L.Clear(); L.Merged.Reset(); L.Give(Name, bSuper ? 1 : 5 + Turn); T->Arms()->Refresh(); T->Arms()->Welcome(Name);
			const bool bRight = L.WeaponLevel(Name) == (bSuper ? 1 : 5) && L.IsEvolved(Name) == (!bSuper && Turn == 1);
			const auto Did = [&] { return T->News.DoneBy.FindRef(Name); };
			const float Was = Did();
			for (int32 k = 0; k < 4; ++k) { Fill(); Drive(3.f); }
			const float Made = Did() - Was;
			Say(bRight && Made > 0.f && FMath::IsFinite(Made) && !T->IsOver(), Title + (Turn && !bSuper ? " with its last trick" : "") + " hits people: " + std::to_string(int(Made / 12.f)) + " a second" + (T->IsOver() ? ", and the trip is over" : "") + (T->IsPicking() ? ", and it waits for a card" : ""));
			// Taken off in the middle of it, nothing of it may go on.
			L.Clear(); T->Arms()->Refresh(); Drive(4.f); // what was already on its way may still arrive
			const float Then = Did();
			Drive(1.5f);
			Say(Did() - Then < 1.f, Title + " stops when it's off the car");
		}
	}
	TripSettings::XpRate = Xp; TripSettings::Prizes = Prizes; TripSettings::BossPeriod = Period;
});
