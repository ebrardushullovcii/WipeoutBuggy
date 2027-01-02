// Plays Road Trip many times over and says how the runs went: play trips <repo> <bot> <seeds> <seconds> [the game's own switches, or Name=value for a line of the F1 page], with TRIP_LEVEL, TRIP_ROUTE and TRIP_SHOP in the environment
// Each run is a process of its own and prints one line of JSON.
#include "Stage.h"
#include "TripBot.h"
#include "TripPerson.h"
#include "TripBook.h"
#include "EndlessLand.h"
#include "TripDares.h"
#include "TripFreight.h"
#include "TripHabits.h"
#include "TripDares.h"
#include "TripDeals.h"
#include "TripTables.h"
#include "TripLadders.h"
#include "TripLaps.h"
#include "TripSettings.h"
#include <cstdio>
#include <map>
#include <sys/wait.h>
#include <unistd.h>

bool SetTripLine(const std::string& Name, float V);

namespace
{
	bool SetLine(const std::string& Name, float V)
	{
		using namespace TripSettings;
		static const std::map<std::string, TFunction<void(float)>> All = {
			{ "Density", [](float X) { Density = X; } }, { "Refill", [](float X) { Refill = X; } }, { "Speed", [](float X) { TripSettings::Speed = X; } }, { "Xp", [](float X) { XpRate = X; } }, { "LevelGrowth", [](float X) { LevelGrowth = X; } }, { "CardLuck", [](float X) { CardLuck = X; } }, { "Rows", [](float X) { RowTime = X; } }, { "Tricks", [](float X) { Tricks = X; } },
			{ "Boss", [](float X) { BossPeriod = X; } }, { "Powers", [](float X) { bPowers = X > 0; } }, { "Chases", [](float X) { bChases = X > 0; } }, { "Tough", [](float X) { Tough = X; } }, { "Spare", [](float X) { bFirstSpare = X > 0; } }, { "Bite", [](float X) { Bite = X; } }, { "Fix", [](float X) { Fix = X; } }, { "Thick", [](float X) { Thick = X; } }, { "BossTough", [](float X) { BossTough = X; } }, { "Limit", [](float X) { Limit = int32(X); } }, { "Goal", [](float X) { GoalSeconds = X; } },
			{ "BossLean", [](float X) { BossLean = X; } }, { "LevelHeal", [](float X) { LevelHeal = X; } }, { "Contact", [](float X) { Contact = X; } }, { "BossLasts", [](float X) { BossLasts = X; } }, { "BossOpen", [](float X) { BossOpen = X; } }, { "BossRam", [](float X) { BossRam = X; } }, { "BossLength", [](float X) { BossLength = X; } }, { "KingCourt", [](float X) { KingCourt = X; } }, { "BossAhead", [](float X) { BossAhead = X; } }, { "Groups", [](float X) { bGroups = X > 0; } }, { "GroupSize", [](float X) { GroupSize = X; } }, { "GroupHold", [](float X) { GroupHold = X; } }, { "GroupGap", [](float X) { GroupGap = X; } }, { "Front", [](float X) { Front = X; } }, { "FrontGrows", [](float X) { FrontGrows = X; } }, { "Keep", [](float X) { Keep = X; } }, { "Jumpers", [](float X) { Jumpers = X; } }, { "JumpHits", [](float X) { JumpHits = X; } }, { "JumpWarning", [](float X) { JumpWarning = X; } }, { "Surrounded", [](float X) { Surrounded = X; } }, { "BossAhead", [](float X) { BossAhead = X; } }, { "MostNew", [](float X) { MostNew = X; } }, { "Overtime", [](float X) { Overtime = X; } }, { "Danger", [](float X) { Danger = X; } }, { "Warning", [](float X) { Warning = X; } }, { "BossRest", [](float X) { BossRest = X; } }, { "Themes", [](float X) { bThemes = X > 0; } }, { "Jobs", [](float X) { bJobs = X > 0; } }, { "Elites", [](float X) { bElites = X > 0; } },
			{ "Deals", [](float X) { TripDeals::bOn = X > 0; } }, { "DealFirst", [](float X) { TripDeals::First = X; } }, { "DealGap", [](float X) { TripDeals::Gap = X; } }, { "DealReward", [](float X) { TripDeals::RewardScale = X; } }, { "DealRisk", [](float X) { TripDeals::RiskScale = X; } },
			{ "CarStep", [](float X) { TripLadders::ForcedCar = int32(X); } }, { "DriverStep", [](float X) { TripLadders::ForcedDriver = int32(X); } }, { "RulePower", [](float X) { TripLadders::RulePower = X; } }, { "MileRate", [](float X) { TripLadders::MileRate = X; } },
			{ "LapsOn", [](float X) { TripLaps::bEnabled = X > 0; } }, { "LapMinutes", [](float X) { TripLaps::LapMinutes = X; } }, { "LateHeat", [](float X) { TripLaps::LateHeat = X; } }, { "LapBite", [](float X) { TripLaps::LapBite = X; } },
			{ "Challenges", [](float X) { bChallenges = X > 0; } }, { "RamPower", [](float X) { RamPower = X; } }, { "RamDents", [](float X) { RamDents = X; } }, { "StuntPower", [](float X) { StuntPower = X; } }, { "StuntShare", [](float X) { StuntShare = X; } }, { "Rolls", [](float X) { Rolls = int32(X); } }, { "Prizes", [](float X) { Prizes = int32(X); } },
			{ "SecondHalf", [](float X) { bBossSecondHalf = X > 0; } }, { "SecondHalfWarn", [](float X) { SecondHalfWarn = X; } }, { "SecondHalfPower", [](float X) { SecondHalfPower = X; } } };
		const auto It = All.find(Name); if (It == All.end()) return false; It->second(V); return true;
	}

	int One(const std::string& Repo, const std::string& Who, int Seed, double Seconds, const std::string& Switches)
	{
		FHarnessFiles::Saved = "/tmp/trips/" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
		FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str()))); // the shop is asked before the level opens
		TripFreight::bMeter = true; if (const char* Carries = std::getenv("TRIP_FREIGHT")) TripFreight::Try = FName(Carries);
		if (std::getenv("TRIP_SHOP")) FTripBook::Get().BuyAll();
		if (std::getenv("TRIP_ROUTE")) for (const FName L : TripTables::Lands()) FTripBook::Get().Totals.FindOrAdd(FName(*(TEXT("Land@") + L.ToString()))) += 1.f; // any route, also the locked ones
		if (std::getenv("TRIP_CAR")) TripSettings::bChallenges = false; // every car is open
		// TRIP_HABIT=LeadFoot,@Buggy: bad habits, and the other version of a car. TRIP_TURN=1: the wrong turn of the route.
		if (const char* Bad = std::getenv("TRIP_HABIT"))
		{
			TArray<FString> Each; FString(Bad).ParseIntoArray(Each, TEXT(",")); FTripBook& Book = FTripBook::Get();
			for (const FString& E : Each)
			{
				if (E.StartsWith(TEXT("@"))) { for (int i = 0; i < TripHabits::Deeds; ++i) Book.SetNote(FName(*(TEXT("Deed.") + E.RightChop(1) + FString::Printf(TEXT(".%d"), i))), 1.f); TripHabits::SetVersion(FName(*E.RightChop(1)), true); }
				else { Book.SetNote(FName(*(TEXT("Habit.Has.") + E)), 1.f); Book.SetNote(FName(*(TEXT("Habit.On.") + E)), 1.f); if (!TripHabits::Find(FName(*E))) { std::fprintf(stderr, "no habit %s\n", ToUtf8(*E).c_str()); return 1; } }
			}
		}
		// TRIP_OPEN=Weapon,Effect,Stunt,Souvenir,Rule,Feature or all: a book that earned all of these and nothing else, without any steps of the car.
		if (const char* Open = std::getenv("TRIP_OPEN"))
		{
			TripSettings::bChallenges = true; FTripBook& Book = FTripBook::Get(); const std::string Want = "," + std::string(Open) + ",";
			TSet<FName> Guns, Helps; int Opened = 0; for (const FDataRow& R : FGameData::Get().TripTable(TEXT("weapons")).Rows) Guns.Add(FName(*R.Cells[0])); for (const FDataRow& R : FGameData::Get().TripTable(TEXT("effects")).Rows) Helps.Add(FName(*R.Cells[0]));
			for (const TCHAR* File : { TEXT("trip_challenges.csv"), TEXT("trip_goals.csv") }) TripTables::Read(File, [&](const FDataRow& R)
			{
				const FName Opens = R.Name("Opens"); const FTripPart* P = TripCards::Find(Opens); const std::string Kind = ToUtf8(*R.Name("OpensKind").ToString());
				const std::string Is = Kind != "Card" ? Kind : P ? ToUtf8(*FString(TripCards::KindName(P->Kind))) : Helps.Contains(Opens) ? "Effect" : "Weapon";
				if (Want == ",all," || Want.find("," + Is + ",") != std::string::npos) { Book.Done.Add(FName(*R.Cells[0])); ++Opened; }
			});
			std::fprintf(stderr, "opened %d, %d weapons and %d effects known\n", Opened, Guns.Num(), Helps.Num());
		}
		for (const auto& [Kind, Env] : { std::pair{ "Level", "TRIP_LEVEL" }, { "Route", "TRIP_ROUTE" }, { "Car", "TRIP_CAR" } }) if (const char* Is = std::getenv(Env)) if (!FTripBook::Get().Pick(FName(Kind), FName(Is))) { std::printf("No %s called %s\n", Kind, Is); return 1; }
		const char* Dare = std::getenv("TRIP_DARE"); if (Dare) TripDares::Want(FName(Dare));
		if (const char* OnlyDeal = std::getenv("TRIP_DEAL_ONLY")) TripDeals::OnlyKind = FName(OnlyDeal);
		UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d%s"), Seed, *FString(Switches.c_str())), Seed); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
		FTripBot Bot; Bot.Who = FName(FString(Who.c_str())); Bot.Dice.Initialize(Seed);
		const bool bPerson = FTripPerson::IsPerson(Bot.Who); FTripPerson Person; if (bPerson) Person.Reset(Bot.Who, Seed);
		if (const char* DealPlan = std::getenv("TRIP_DEALS")) Bot.DealPlan = FName(DealPlan);
		if (TripDares::FOver Is; Dare && TripDares::Is(Is)) // a step of a detour is an ordinary trip
		{
			while (TripDares::Is(Is) && !Is.bMet && !Is.bLate && !T->IsOver() && W->RealTimeSeconds < 1500.)
			{
				if (bPerson) Person.Drive(*T, 1.f / 60.f); else Bot.Drive(*T, 1.f / 60.f);
				// A driver who turns circles or drifts now and then, for the dares that ask for it: TRIP_STYLE=circle or drift.
				static const std::string Style = std::getenv("TRIP_STYLE") ? std::getenv("TRIP_STYLE") : ""; FBuggyInput& In = T->Car()->AutoInput; const double Clock = W->RealTimeSeconds;
				if (Style == "circle" && std::fmod(Clock, 9.) < 5.) { In.Steer = 1.f; In.bBoost = false; In.Throttle = T->Car()->GetState().Velocity.Size2D() > 1600.f ? .3f : 1.f; }
				if (Style == "drift" && std::fmod(Clock, 2.4) < 1.3) { In.bDrift = true; if (FMath::Abs(In.Steer) < .5f) In.Steer = In.Steer < 0.f ? -.8f : .8f; }
				W->Step(1.f / 60.f);
			}
			FName Count; float Need = 1.f; TripTables::Read(TEXT("trip_dares.csv"), [&](const FDataRow& R) { if (R.Cells[0] == Dare) { Count = R.Name("Count"); Need = R.Num("Amount"); } });
			std::printf("{\"dare\":\"%s\",\"title\":\"%s\",\"car\":\"%s\",\"medal\":%d,\"bosses\":%d,\"met\":%d,\"late\":%d,\"wrecked\":%d,\"seconds\":%.0f,\"has\":%.2f}\n", Dare, TCHAR_TO_UTF8(*Is.Title), TCHAR_TO_UTF8(*T->Setup.Car.ToString()), Is.Medal, T->BossCount, Is.bMet, Is.bLate, T->IsOver(), T->News.RoundSeconds, T->Meta.Counts().FindRef(Count) / Need);
			std::fflush(stdout); return 0;
		}
		double BossTime = 0, BossSeen = 0, Metres = 0, Fast = 0, Quiet = 0, Close = 0, Air = 0, Worst = 0; FVector Last = T->Car()->GetActorLocation(); double CrowdSum = 0; int CrowdSteps = 0; int Minute = 0, First = 0, Frames = 0, Rank = 1, Early = 0; float FirstAt = -1, Lost = 0, Was = T->Health, BossAt = 0; int32 BossId = 0; std::string Minutes, Bosses; std::map<int, std::string> Fights; std::map<std::string, float> Hurt; std::vector<TMap<FString, float>> Past;
		// Where the trip goes: one letter for every ten seconds, and how long the longest stay in one piece of land was.
		std::string Lands; FIntPoint Patch(99999, 99999); double Stay = 0, Longest = 0;
		static const bool bStopsAtWin = std::getenv("TRIP_UNTIL_WIN") != nullptr; // the endless part after it takes the longest to play
		std::string Work; int Worked = 0, DoneWas = 0;
		while (T->News.RoundSeconds < Seconds && !T->IsOver() && !(T->bWonTrip && bStopsAtWin) && W->RealTimeSeconds < Seconds * 4)
		{
			const float Dt = 1.f / 60.f; const float Before = T->News.RoundSeconds; if (bPerson) Person.Drive(*T, Dt); else Bot.Drive(*T, Dt); W->Step(Dt); const float D = T->News.RoundSeconds - Before; if (D <= 0.f) continue; ++Frames;
			const FVector At = T->Car()->GetActorLocation(); Metres += FVector::Dist2D(At, Last) * .01; Last = At; Fast += T->Car()->GetState().Velocity.Size2D() * .01 * D; Air += T->Car()->GetState().GroundedWheels ? 0 : D; Worst = FMath::Max(Worst, double(T->FloorAt(FVector2f(At.X, At.Y))) - At.Z);
			if (const FSurfer* Boss = T->BossId ? T->Crowd()->Find(T->BossId) : nullptr) { const FVector To = Boss->Pos - At, V = T->Car()->GetState().Velocity; BossTime += D; if (!Boss->bUnder && InPicture(*T, Boss->Pos)) BossSeen += D; }
			if (T->Jobs.Done + T->Jobs.Failed > Worked) { Worked = T->Jobs.Done + T->Jobs.Failed; if (const FTripJobInfo* J = T->Jobs.Info()) Work += (Work.empty() ? "\"" : ",\"") + ToUtf8(*J->Name.ToString()) + (T->Jobs.Done > DoneWas ? " +\"" : " -" + std::to_string(int(T->Jobs.Did)) + "\""); DoneWas = T->Jobs.Done; }
			int32 N = 0; T->Crowd()->Near(FVector2f(At.X, At.Y), 1200.f, [&N](const FSurfer&) { ++N; }); Close += N * D; if (!N) Quiet += D;
			if (int(T->News.RoundSeconds) > int(Before)) Past.push_back(T->News.CarBy);
			if (const FLandMix Mix = T->Land->MixAt(FVector2D(At)); Mix.Patch == Patch) Longest = FMath::Max(Longest, Stay += D); else { Patch = Mix.Patch; Stay = 0; }
			if (int(T->News.RoundSeconds / 10) > int(Before / 10)) Lands += "BMRDSCAPLHN"[FMath::Clamp(T->ZoneIndex, 0, 10)];
			if (T->Health < Was) Lost += Was - T->Health; Was = T->Health;
			if (T->Rank > 1 && FirstAt < 0) FirstAt = T->News.RoundSeconds; if (T->News.RoundSeconds < 60) First = T->Rank - 1;
			for (const FTripBoss& B : T->Enemies().BossesHere()) if (const FSurfer* X = B.Id == T->BossId ? T->Crowd()->Find(B.Id) : nullptr) { const float Full = FMath::Max(X->MaxHealth, 1.f); char Line[200]; std::snprintf(Line, sizeof Line, "[\"%s\",%.0f,%d,%.2f,%.2f,%.2f,%.2f]", ToUtf8(*X->Info->Name.ToString()).c_str(), B.Fought, B.Rams, B.ByRam / Full, B.Dealt / Full, X->Health / Full, B.FitMost > 0.f ? Full / B.FitMost : 0.f); Fights[B.Id] = Line; }
			if (T->BossId != BossId) { if (BossId) Bosses += (Bosses.empty() ? "" : ",") + std::to_string(int(T->News.RoundSeconds - BossAt)); BossId = T->BossId; BossAt = T->News.RoundSeconds; }
			CrowdSum += T->Crowd()->Alive(); ++CrowdSteps; // the last seconds of every minute are a breather, so "alive" is its quietest moment
			if (int(T->News.RoundSeconds / 60) > Minute) { ++Minute; char B[300]; std::snprintf(B, sizeof B, "%s{\"level\":%d,\"kills\":%d,\"alive\":%d,\"crowd\":%d,\"health\":%d,\"what\":\"%s\"}", Minutes.empty() ? "" : ",", T->Rank, T->News.Kills, T->Crowd()->Alive(), int(CrowdSum / CrowdSteps), int(100 * T->Health / T->MaxHealth), T->Enemies().Minute() ? ToUtf8(*T->Enemies().Minute()->Name.ToString()).c_str() : ""); Minutes += B; CrowdSum = 0; CrowdSteps = 0; }
		}
		if (T->IsOver()) { const TMap<FString, float> Old = Past.size() > 20 ? Past[Past.size() - 20] : TMap<FString, float>(); for (const auto& P : T->News.CarBy) { const float* O = Old.Find(P.Key); if (const float D = P.Value - (O ? *O : 0.f); D > 2) Hurt[ToUtf8(*P.Key)] = D; } }
		std::string Final; for (const auto& [K, V] : Hurt) Final += (Final.empty() ? "\"" : ",\"") + K + "\":" + std::to_string(int(V));
		std::string By; { TArray<TPair<FName, float>> All; for (const auto& P : T->News.CarBy) All.Emplace(FName(P.Key), P.Value); All.Sort([](const auto& A, const auto& B) { return A.Value > B.Value; }); for (int32 i = 0; i < FMath::Min(All.Num(), 9); ++i) By += (i ? ",\"" : "\"") + ToUtf8(*All[i].Key.ToString()) + "\":" + std::to_string(int(All[i].Value)); }
		std::string Done; { TArray<TPair<FName, float>> All; float Sum = 1.f; for (const auto& P : T->Arms()->Dealt) { All.Emplace(P.Key, P.Value); Sum += P.Value; } All.Sort([](const auto& A, const auto& B) { return A.Value > B.Value; }); for (int32 i = 0; i < FMath::Min(All.Num(), 9); ++i) Done += (i ? ",\"" : "\"") + ToUtf8(*All[i].Key.ToString()) + "\":" + std::to_string(int(All[i].Value / Sum * 100.f + .5f)); } // percent of all damage
		std::string Load; for (const FCarried& C : T->Arms()->Load.Weapons) Load += (Load.empty() ? "\"" : ",\"") + ToUtf8(*C.Name.ToString()) + " " + std::to_string(C.Level) + "\"";
		const double S = FMath::Max(T->News.RoundSeconds, .1f);
		// Every fight: who, seconds, rams, what the rams took, what the weapons took, what was left at the last look, and how close his health was to its limit.
		std::string Each; for (const auto& F : Fights) Each += (Each.empty() ? "" : ",") + F.second;
		std::string Went; for (const auto& P : TheTripCarRules().Went) Went += (Went.empty() ? "\"" : ",\"") + ToUtf8(*P.Key.ToString()) + "\":" + std::to_string(P.Value); // how often the car's own rules did something
		std::string PersonJson;
		if (bPerson)
		{
			const FPersonStats& PS = Person.Stats;
			char PBuf[320];
			std::snprintf(PBuf, sizeof PBuf, ",\"person\":{\"offscreen\":%d,\"late\":%d,\"tunnel\":%d,\"mistakes\":%d,\"switches\":%d,\"keyChanges\":%d,\"specials\":%d,\"specialIdle\":%.0f,\"cards\":%d,\"funCards\":%d,\"rerolls\":%d}",
				PS.OffscreenDangers, PS.LateDangers, PS.TunnelMisses, PS.Mistakes, PS.FocusSwitches, PS.KeySteerChanges, PS.SpecialsUsed, PS.SpecialReadySeconds, PS.CardsPicked, PS.FunCardsPicked, PS.RerollsUsed);
			PersonJson = PBuf;
		}
		TripDeals::FOfferState DealSum; TripDeals::State(DealSum);
		{ std::string Left; for (const auto& [Of, Share] : TripFreight::Meter) Left += (Left.empty() ? "\"" : ",\"") + std::string(TCHAR_TO_UTF8(*Of.ToString())) + "\":" + std::to_string(Share).substr(0, 5); std::printf("FREIGHT {\"bosses\":%d,\"left\":{%s},\"whole\":%.2f,\"paid\":%d}\n", T->BossCount, Left.c_str(), TripFreight::Now().Whole, TripFreight::Now().Paid); }
		std::printf("{\"went\":{%s},\"lands\":\"%s\",\"stay\":%.0f,\"seed\":%d,\"seconds\":%.0f,\"wrecked\":%s,\"won\":%s,\"lap\":%d,\"lapDone\":%d,\"level\":%d,\"kills\":%d,\"first\":%.1f,\"minuteOne\":%d,\"speed\":%.1f,\"metres\":%.0f,\"near\":%.1f,\"alone\":%.3f,\"air\":%.3f,\"lost\":%.0f,\"peak\":%d,\"below\":%.0f,\"put back\":%d,\"bosses\":%d,\"jobs\":%d,\"jobsFailed\":%d,\"dealsTaken\":%d,\"dealsSkipped\":%d,\"bossSeconds\":[%s],\"bossSeen\":%.2f,\"fights\":[%s],\"by\":{%s},\"dealt\":{%s},\"work\":[%s],\"last\":{%s},\"weapons\":[%s],\"minutes\":[%s]%s}\n",
			Went.c_str(), Lands.c_str(), Longest, Seed, S, T->IsOver() ? "true" : "false", T->bWonTrip ? "true" : "false", TripLaps::LapNow(), TripLaps::CompletedNow(), T->Rank, T->News.Kills, FirstAt, First, Fast / S, Metres, Close / S, Quiet / S, Air / S, Lost, T->News.Peak, Worst, T->Car()->Recoveries, T->BossCount, T->Jobs.Done, T->Jobs.Failed, DealSum.Taken, DealSum.Skipped, Bosses.c_str(), BossTime > 0 ? BossSeen / BossTime : 0., Each.c_str(), By.c_str(), Done.c_str(), Work.c_str(), Final.c_str(), Load.c_str(), Minutes.c_str(), PersonJson.c_str());
		std::fflush(stdout); return 0;
	}
}

bool SetTripLine(const std::string& Name, float V) { return SetLine(Name, V); }

int PlayTrips(const std::string& Repo, const std::string& Who, int Seeds, double Seconds, const std::vector<std::string>& More)
{
	std::string Switches; for (const std::string& M : More) { const size_t E = M.find('='); if (M[0] == '-') Switches += " " + M; else if (E == std::string::npos || !SetTripLine(M.substr(0, E), float(std::atof(M.c_str() + E + 1)))) { std::printf("don't know %s\n", M.c_str()); return 1; } }
	int Live = 0; const int AtOnce = std::max(1, std::getenv("HARNESS_AT_ONCE") ? std::atoi(std::getenv("HARNESS_AT_ONCE")) : 4);
	const int From = std::max(1, std::atoi(std::getenv("TRIP_SEED_FROM") ? std::getenv("TRIP_SEED_FROM") : std::getenv("TRIP_FIRST_SEED") ? std::getenv("TRIP_FIRST_SEED") : "1"));
	std::fflush(stdout);
	for (int S = From; S < From + Seeds; ++S) { if (Live >= AtOnce) { wait(nullptr); --Live; } const pid_t P = fork(); if (!P) _exit(One(Repo, Who, S, Seconds, Switches)); if (P > 0) ++Live; }
	int Bad = 0, St = 0; while (wait(&St) > 0) Bad += St != 0; return Bad ? 1 : 0;
}
