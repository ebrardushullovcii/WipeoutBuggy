// Vacations: the map, a whole journey with the car taken along, wrecks, what people at the roadside give, and the page. play tripmore <repo> vacations
// TRIP_VACATION=LongWeekend play tripmore <repo> vacations drives whole ones with a robot instead, for harness/vacation_count.py.
#include "TripMore.h"
#include "Arsenal.h"
#include "TripBot.h"
#include "TripDares.h"
#include "TripPerson.h"
#include "TripRoute.h"
#include "TripRules.h"
#include "TripSave.h"
#include "TripTables.h"
#include "TripVacation.h"
#include <cstdlib>
#include <map>
#include <set>

using TripVacation::EPhase;

static std::string Std(const FString& S) { return TCHAR_TO_UTF8(*S); }
static ARoadTrip* DriveOn(FTripCheck& Say, float Seconds) { ARoadTrip* T = Say.Open(0); Say.Drive(T, Seconds); return T; }
static void Reach(FTripCheck& Say, ARoadTrip* T)
{
	FTripDare D; TripVacation::Make(TripDares::Running(), D);
	if (D.Count == "King") T->bWonTrip = true; else T->Meta.Count(D.Count, D.Amount + 1.f);
	Say.Drive(T, .1f);
	T->Meta.End(*T);
}

static void RobotVacations(FTripCheck& Say)
{
	const FName Which(std::getenv("TRIP_VACATION")), Who(std::getenv("TRIP_WHO") ? std::getenv("TRIP_WHO") : "player");
	const int Seed = std::getenv("TRIP_FIRST_SEED") ? std::atoi(std::getenv("TRIP_FIRST_SEED")) : 1, Level = std::getenv("TRIP_STAMPS") ? std::atoi(std::getenv("TRIP_STAMPS")) : 0;
	FTripBook& Book = FTripBook::Get(); Book.Forget(); Book.SetNote(FName(*(TEXT("Stamp.") + Which.ToString())), float(Level));
	FRandomStream Dice(Seed * 17);
	TripVacation::Begin(Which, Seed);
	ARoadTrip* T = Say.Open(Seed); T->Meta.Decide = nullptr;
	std::string Stops; int Wrecks = 0; double Seconds = 0.;
	for (int Guard = 0; Guard < 80 && TripVacation::IsOn() && TripVacation::Phase() != EPhase::Done && TripVacation::Phase() != EPhase::Over; ++Guard)
	{
		const EPhase Is = TripVacation::Phase(); const FString Was = TripVacation::State();
		int32 Pick = Dice.RandHelper(FMath::Max(TripVacation::Choices(), 1));
		if (Is == EPhase::Inn) Pick = Was.Contains(TEXT("health 1")) || Was.Contains(TEXT("health 0.9")) || Was.Contains(TEXT("health 0.8")) ? 1 : 0;
		if (Is == EPhase::Shop) { Pick = 0; while (Pick < TripVacation::Choices() && !TripVacation::Choose(*T, Pick)) ++Pick; continue; }
		TripDares::Want(NAME_None);
		if (!TripVacation::Choose(*T, Pick)) { TripVacation::Choose(*T, 1 - Pick); continue; }
		if (Book.Loan.Dare.IsNone()) continue;
		T = Say.Open(0); T->Meta.Decide = nullptr;
		FTripBot Bot; Bot.Who = Who; Bot.Dice.Initialize(Seed * 31 + Guard); const bool bPerson = FTripPerson::IsPerson(Who); FTripPerson Person; if (bPerson) Person.Reset(Who, Seed * 31 + Guard);
		const double From = T->News.RoundSeconds; TripDares::FOver Over; FTripDare D; TripVacation::Make(TripDares::Running(), D);
		if (D.Count == "Jobs" && !bPerson) Bot.Who = "worker"; // who has to do a job looks for one
		if (std::getenv("TRIP_TELL")) std::fprintf(stderr, "%s: %s, %s, starts at %.0f s, health %.2f, level %d, bosses %d\n", Std(Was).c_str(), Std(D.Title).c_str(), Std(D.What).c_str(), From, T->Health / T->CarMax(), T->Rank, T->BossCount);
		while (TripDares::Is(Over) && !Over.bMet && !T->IsOver() && T->News.RoundSeconds < From + 900.) { if (bPerson) Person.Drive(*T, 1.f / 60.f); else Bot.Drive(*T, 1.f / 60.f); Say.World->Step(1.f / 60.f); if (D.Count == "King" && T->bWonTrip) break; }
		const double Took = T->News.RoundSeconds - From; Seconds += Took;
		T->Meta.End(*T);
		const bool bWon = TripVacation::State() != Was && (TripVacation::Phase() == EPhase::Prize || TripVacation::Phase() == EPhase::Done); Wrecks += !bWon;
		char B[120]; std::snprintf(B, sizeof B, "%s[\"%s\",%d,%d]", Stops.empty() ? "" : ",", Std(D.Title).c_str(), int(bWon), int(Took)); Stops += B;
	}
	std::printf("{\"vacation\":\"%s\",\"seed\":%d,\"stamp\":%d,\"done\":%d,\"wrecks\":%d,\"seconds\":%.0f,\"state\":\"%s\",\"stops\":[%s]}\n", Std(Which.ToString()).c_str(), Seed, Level, TripVacation::Phase() == EPhase::Done, Wrecks, Seconds, Std(TripVacation::State()).c_str(), Stops.c_str());
}

static FTripMore Vacations("vacations", [](FTripCheck& Say)
{
	if (std::getenv("TRIP_VACATION")) { RobotVacations(Say); return; }
	FTripBook& Book = FTripBook::Get();
	TArray<FName> All; TripTables::Read(TEXT("trip_vacations.csv"), [&](const FDataRow& R) { All.Add(FName(*R.Cells[0])); });
	std::map<std::string, std::string> KindOf; TripTables::Read(TEXT("trip_stops.csv"), [&](const FDataRow& R) { KindOf[Std(R.Cells[0])] = Std(R.Text("Kind")); });

	// Two hundred maps of each.
	int Maps = 0, Good = 0, Rests = 0; std::set<std::string> Kinds;
	for (const FName V : All) for (int Seed = 1; Seed <= 200; ++Seed)
	{
		const TripVacation::FMap& M = TripVacation::MapOf(V, Seed); ++Maps;
		std::set<int> At = { 0, 2 }; bool bAll = true, bRest = false;
		for (int R = 0; R < TripVacation::Rows; ++R)
		{
			std::set<int> Next;
			for (int L = 0; L < TripVacation::Lanes; ++L)
			{
				const TripVacation::FStop& S = M[R * TripVacation::Lanes + L]; if (!S.IsThere()) continue;
				Kinds.insert(Std(S.Kind.ToString())); bAll &= At.count(L) > 0 && !S.Land.IsNone() && (R == TripVacation::Rows - 1 || S.To.Num() > 0);
				const std::string K = KindOf[Std(S.Kind.ToString())]; if (K == "Inn" || K == "Shop") bRest = true;
				FTripDare D; const bool bMade = TripVacation::Make(FName(*FString::Printf(TEXT("Stop@%s@0@%d@%d@%d"), *V.ToString(), Seed, R, L)), D); bAll &= bMade == (K == "Drive" || K == "King") && (R > 1 || K == "Drive") && !D.What.Contains(TEXT("{"));
				for (const int32 To : S.To) { Next.insert(To); bAll &= M[(R + 1) * TripVacation::Lanes + To].IsThere(); }
			}
			At = Next;
		}
		Good += bAll; Rests += bRest;
	}
	Say(Good == Maps && Rests == Maps, std::to_string(Maps) + " maps: every stop can be reached, leads on, and there is always somewhere to rest");
	Say(Kinds.size() == KindOf.size(), "all " + std::to_string(Kinds.size()) + " kinds of stops turn up");

	// Before six bosses there is nothing to pack.
	Book.Forget(); ARoadTrip* T = Say.Open(3); Say.Drive(T, .2f); FTripTilePage* Page = TheTripVacation().Page(ETripShelf::Vacation);
	Say(Page && Page->Tiles(0).Num() == All.Num() && !Page->Tiles(0)[0].bOpen && !Page->Tiles(0)[0].How.IsEmpty(), "vacations are shut at first, and the page says why");
	Book.Done.Add("PackTheCar"); Say(Page->Tiles(0)[0].bOpen && !Page->Tiles(0)[1].bOpen, "then the first is open, and the next waits for a stamp");
	Say(Page->Take(*T, Page->Tiles(0)[0]) && TripVacation::IsOn() && Page->Filters().Num() == 2 && TripVacation::Choices() == 2, "packing for it shows the map with two ways to go");

	// A whole one, in short. The weapons, the levels and the seconds come along.
	TripVacation::Begin(All[0], 4);
	int Drives = 0, Kept = 0, Fresh = 0, Calm = 0, Held = 0, Paid = 0; int32 Rank = 1, Money = Book.Money();
	for (int i = 0; i < 60 && TripVacation::Phase() != EPhase::Done && TripVacation::Phase() != EPhase::Over; ++i)
	{
		TripDares::Want(NAME_None); const EPhase Was = TripVacation::Phase(); const FString Text = TripVacation::State();
		if (!TripVacation::Choose(*T, Was == EPhase::Shop ? TripVacation::Choices() - 1 : 0) && !TripVacation::Choose(*T, 1)) { Say(false, "nothing can be chosen: " + Std(Text)); break; }
		if (Book.Loan.Dare.IsNone()) continue;
		const int32 Arms = T->Arms()->Load.Weapons.Num();
		T = DriveOn(Say, 2.f); ++Drives;
		TripDares::FOver Is; Kept += TripDares::Is(Is) && Is.bStop && !Is.bMet && !T->IsOver() && T->Rank >= Rank && (Drives == 1 || T->Arms()->Load.Weapons.Num() >= Arms);
		FTripDare D; TripVacation::Make(TripDares::Running(), D); Fresh += T->Journey.Route.Name == D.Route && T->Journey.Level.Name == "Easy" && T->Setup.Car == D.Car;
		Calm += 1; Held += D.Count == "King" || TripVacation::HoldsTheKing();
		T->Rank = FMath::Max(T->Rank, 3 + Drives); Rank = T->Rank; Money = Book.Money(); Reach(Say, T); const int32 Got = Book.Money() - Money; T->Meta.End(*T); Paid += Book.Money() - Money == Got && Got >= 0 && Got < 2500;
		if (!(TripDares::Is(Is) && Is.bMet)) std::printf("      not met: %s\n", Std(TripDares::Running().ToString()).c_str());
	}
	Say(TripVacation::Phase() == EPhase::Done && Drives >= 4, "a whole vacation can be driven, with " + std::to_string(Drives) + " drives (" + Std(TripVacation::State()) + ")");
	Say(Kept == Drives && Fresh == Drives && Held == Drives, "the car keeps its levels and weapons from stop to stop, and each stop is on its own goal");
	Say(Paid == Drives, "what a stop pays is paid once");
	Say(TripVacation::Stamps(All[0]) == 1 && Book.Total("Stamps") == 1.f && Book.Total("Vacations") == 1.f && Book.Total("CleanVacations") == 1.f && Book.Total("Wins") == 0.f && Book.Total("Dares") == 0.f, "a stamp is in the passport, and it's neither a win nor a dare");
	Say(Page->Tiles(1)[1].bOpen, "which opens the next vacation"); { FString Head, Line; TripVacation::Words(true, Head, Line); Say(Head.Contains(TEXT("HOME")), "and the sign says so"); }
	Say(TripVacation::Choose(*T, 0) && !TripVacation::IsOn(), "unpacking ends it");
	TripVacation::Begin(All[0], 4); Say(TripVacation::State().Contains(TEXT("level 1")), "the next time it's harder");

	// Wrecks: three cost a spare day each, or the vacation.
	const auto Crash = [&]() { TripDares::Want(NAME_None); TripVacation::Choose(*T, 0); T = DriveOn(Say, 2.f); T->Meta.End(*T); };
	Crash(); Say(TripVacation::Phase() == EPhase::Way && TripVacation::State().Contains(TEXT("row -1")) && TripVacation::State().Contains(TEXT("spare 1")), "a wreck costs a spare day and the stop is still ahead");
	Crash(); Crash(); Say(TripVacation::Phase() == EPhase::Over && TripVacation::Stamps(All[0]) == 1, "the third one ends the vacation without a stamp");
	// Somebody who walks away in the middle of a stop.
	TripVacation::Begin(All[0], 4); TripDares::Want(NAME_None); TripVacation::Choose(*T, 0); T = DriveOn(Say, 3.f); TripVacation::Choose(*T, 1);
	Say(TripVacation::State().Contains(TEXT("spare 1")), "going somewhere else in the middle of a stop costs one too"); T = DriveOn(Say, 1.f); TripDares::FOver Is; Say(TripDares::Is(Is) && Is.bStop && TripDares::Running().ToString().EndsWith(TEXT("@2")), "and the other stop begins");
	// Left in the middle and gone on with.
	Say.Drive(T, 32.f); Say(FTripSave::Keep(*T), "a stop can be left"); TripDares::Want(NAME_None); FTripSave::GoOnNext(); T = Say.Open(0); Say.Drive(T, .2f); Say(TripDares::Is(Is) && Is.bStop && T->News.RoundSeconds > 30.f, "and gone on with"); Reach(Say, T); Say(TripVacation::Phase() == EPhase::Prize && TripVacation::Choices() == 3, "and then it has its prize");

	// Every meeting, both answers, with money and without.
	int Met = 0, Bad = 0; TripTables::Read(TEXT("trip_meetings.csv"), [&](const FDataRow&) { ++Met; }); TripVacation::Choose(*T, 0);
	std::set<std::string> Seen;
	for (int Seed = 1; Seed < 160 && int(Seen.size()) < 2; ++Seed) for (const int32 Way : { 0, 1 })
	{
		// Every stop that's driven opens a world of its own, so only vacations that soon have somebody at the roadside.
		const TripVacation::FMap& M = TripVacation::MapOf(All[0], Seed); bool bSoon = false;
		for (int R = 0, L = 2; R < 4 && !bSoon; ++R) { const TripVacation::FStop& S = M[R * TripVacation::Lanes + L]; bSoon = KindOf[Std(S.Kind.ToString())] == "Meet"; if (!S.To.Num()) break; L = S.To.Last(); }
		if (!bSoon || Seen.count(std::to_string(Way))) continue;
		TripVacation::Begin(All[0], Seed);
		for (int i = 0; i < 30 && TripVacation::IsOn() && !Seen.count(std::to_string(Way)) && TripVacation::Phase() != EPhase::Done; ++i)
		{
			const EPhase Was = TripVacation::Phase(); TripDares::Want(NAME_None);
			if (Was == EPhase::Meet) { const FTripTile Tile = Page->Tiles(0)[Way]; const bool bTook = TripVacation::Choose(*T, Way); Bad += bTook == Tile.bFaint; Seen.insert(std::to_string(Way)); if (!bTook) TripVacation::Choose(*T, 1 - Way); continue; }
			if (Was != EPhase::Way) { TripVacation::Choose(*T, TripVacation::Choices() - 1); continue; }
			// Takes the stops without a drive when it can, and finishes the others at once.
			TripVacation::Choose(*T, TripVacation::Choices() - 1); if (!Book.Loan.Dare.IsNone()) { T = DriveOn(Say, .1f); Reach(Say, T); }
		}
		if (Seen.size() == 2) break;
	}
	Say(Seen.size() == 2 && !Bad, "people at the roadside take and give, and what can't be paid can't be chosen");

	// Afterwards an ordinary trip is an ordinary one.
	TripVacation::GoHome(); TripDares::Want(NAME_None); Book.Forget(); T = Say.Open(3); Say.Drive(T, .5f); Say(!TripDares::Is(Is) && TripDares::IsOrdinary() && T->Meta.Sum("Crowd") == 0.f, "and the next trip is an ordinary one");
	Book.Done.Add("StampFour"); Book.Done.Add("StampTwentyFour"); T = Say.Open(3); Say.Drive(T, .2f); FJsonObject Own; TheTripVacation().Keep(Own); const TArray<TSharedPtr<FJsonValue>>* Keeps = nullptr; Say(Own.TryGetArrayField(TEXT("vacation"), Keeps) && Keeps->Num() == 2, "two keepsakes come along on it once they're earned");
	Book.Forget();
});
