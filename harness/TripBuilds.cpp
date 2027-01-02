// Plays Road Trip with a plan: play builds <repo> <plan or all> <seeds> [seconds] [Name=value for a line of the F1 page]
// Each plan takes the cards it likes and drives the way they want. The lines of JSON say what won, what did the damage and which cards were taken.
// play builds <repo> career <players> <trips> lets somebody start from nothing, with challenges that open things.
// harness/trip_builds.py runs it and adds everything up.
#include "Stage.h"
#include "TripBook.h"
#include "TripBot.h"
#include "TripPerson.h"
#include "TripDares.h"
#include "TripRecipes.h"
#include "TripScrapbook.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "TripDetours.h"
#include "TripFreight.h"
#include "TripHabits.h"
#include "TripLadders.h"
#include "TripScreens.h"
#include "TripTabs.h"
#include <filesystem>
#include <fstream>
#include <cstdio>
#include <cstring>
#include <sstream>
#include <sys/wait.h>
#include <unistd.h>

bool SetTripLine(const std::string& Name, float V);

namespace
{
	struct FPlan { const char* Name; const char* Car; const char* Bot; const char* Style; const char* Likes; };
	/** Likes: best first. Anything else is taken by chance when none of them is on the table. */
	const FPlan Plans[] = {
		{ "random", "", "player", "", "" },
		{ "worst", "", "player", "", "-" },
		{ "drift", "", "player", "drift", "SidewaysSplash Doughnut SlipperyRoad ShowOff" },
		{ "ram", "", "ram", "", "BatteringRam Snowball GiantMode WideLoad" },
		{ "boost", "", "player", "pulse", "Backfire BatteringRam HotSauce JerryCan" },
		{ "fast", "", "player", "", "Slipstream CloseShave SpeedIsPower NoSpeedLimit SpeedTicket RacingStripes" },
		{ "air", "", "player", "", "FlipBombs BunnyHop AirTime LowGravity Sunroof" },
		{ "circle", "", "player", "circle", "Doughnut SidewaysSplash" },
		{ "weapons", "", "shy", "", "WEAPON EFFECT" },
		{ "nostunts", "", "player", "", "WEAPON EFFECT -STUNT" } };

	struct FRunner
	{
		const FPlan& Plan; FRandomStream Dice; float Clock = 0.f, Held = 0.f; std::vector<std::string> Likes;
		FRunner(const FPlan& P, int Seed) : Plan(P), Dice(Seed * 77 + 5) { std::istringstream In(P.Likes); std::string W; while (In >> W) Likes.push_back(W); }
		static std::string Kind(const FTripCard& C) { return C.Kind == ETripCard::Weapon ? "WEAPON" : C.Kind == ETripCard::Effect ? "EFFECT" : C.Kind == ETripCard::Stunt ? "STUNT" : C.Kind == ETripCard::Rule ? "RULE" : ""; }
		int32 Pick(const TArray<FTripCard>& Cards)
		{
			if (Cards.IsEmpty()) return 0; if (Cards[0].Kind == ETripCard::Merge) return 0;
			if (std::string(Plan.Name) == "worst") return Dice.RandHelper(Cards.Num());
			int32 Best = 0; float Most = -1e9f;
			for (int32 i = 0; i < Cards.Num(); ++i)
			{
				float W = Dice.FRand() * (std::string(Plan.Name) == "random" ? 1.f : .5f); const std::string N = ToUtf8(*Cards[i].Name.ToString()), K = Kind(Cards[i]);
				for (size_t L = 0; L < Likes.size(); ++L) { if (Likes[L] == N || Likes[L] == K) W += 10.f - L * .5f; if (Likes[L] == "-" + K) W -= 20.f; }
				if (!Likes.empty()) { if (Cards[i].bEvolves) W += 4.f; if (Cards[i].From) W += .4f; }
				if (W > Most) { Most = W; Best = i; }
			}
			return Best;
		}
		void Style(ARoadTrip& Trip, float Dt)
		{
			FBuggyInput& In = Trip.Buggy->AutoInput; const FBuggyState& S = Trip.Buggy->GetState(); const std::string Way = Plan.Style; const float Pace = S.Velocity.Size2D() * .01f; Clock += Dt;
			if (Trip.Loot()->IsPicking() || In.Throttle < 0.f) return;
			if ((Way == "drift" || Way == "long") && Pace > 9.f) { if ((Held -= Dt) < -1.1f) Held = Way == "long" ? 2.6f : 1.3f; if (Held > 0.f) { In.bDrift = true; if (FMath::Abs(In.Steer) < .5f) In.Steer = In.Steer < 0.f ? -.8f : .8f; } }
			if (Way == "pulse") In.bBoost = std::fmod(Clock, 2.f) < 1.1f && S.Boost > .02f;
			// A person doesn't only turn: a circle, then on to the next crowd.
			if (Way == "circle" && std::fmod(Clock, 9.f) < 5.f) { In.Steer = 1.f; In.bBoost = false; In.Throttle = Pace > 16.f ? .3f : 1.f; }
		}
	};

	/** With the tables there already, because the book is asked before the level opens. */
	void Wake(const std::string& Repo) { FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank")); FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str()))); }

	/** A trip that was driven before, as Career() writes it down. */
	struct FDriven { std::string Who, Level, Route, Dare; int Trip = 0, Seconds = 0, Bosses = 0; bool bWon = false; TMap<FName, float> Counts; };
	/** All of a folder's. The quick careers take their trips from here, so that the two hundredth trip costs a second and not two minutes. */
	const std::vector<FDriven>& Driven(const std::string& Folder)
	{
		static std::vector<FDriven> All; if (All.size()) return All;
		const auto Text = [](const std::string& L, const char* K) { const size_t At = L.find(std::string("\"") + K + "\":"); if (At == std::string::npos) return std::string(); size_t From = At + strlen(K) + 3; const bool bText = L[From] == '"'; From += bText; return L.substr(From, L.find_first_of(bText ? "\"" : ",}", From) - From); };
		for (const auto& F : std::filesystem::directory_iterator(Folder))
		{
			if (F.path().extension() != ".trips") continue;
			std::ifstream In(F.path()); for (std::string L; std::getline(In, L);)
			{
				FDriven D; D.Who = Text(L, "who"); D.Level = Text(L, "level"); D.Route = Text(L, "route"); D.Dare = Text(L, "dare"); D.Trip = std::atoi(Text(L, "trip").c_str()); D.Seconds = std::atoi(Text(L, "seconds").c_str()); D.Bosses = std::atoi(Text(L, "bosses").c_str()); D.bWon = Text(L, "won") == "true";
				// What the trip's own end works out again isn't taken over.
				static const char* const Own[] = { "Wins", "Route@", "Car@", "Bosses@", "Plates", "Letters", "Ranks", "Full", "CarRules", "Detour", "Dare", "Stamp", "Freight", "Carried", "Won", "Habit", "Deeds", "Ideas", "Bucket", "WrongTurns", "LuggageWin", "Day", "Week" };
				size_t At = L.find("\"counts\":{"); if (At == std::string::npos) continue; At += 10;
				while (L[At] == '"' || L[At] == ',') { At += L[At] == ','; const size_t End = L.find('"', At + 1); const std::string K = L.substr(At + 1, End - At - 1); char* Stop = nullptr; const float V = std::strtof(L.c_str() + End + 2, &Stop); At = Stop - L.c_str(); bool bOwn = false; for (const char* O : Own) bOwn |= K.rfind(O, 0) == 0; if (!bOwn) D.Counts.Add(FName(FString(K.c_str())), V); }
				All.push_back(std::move(D));
			}
		}
		return All;
	}
	/** Somebody like this, on a level like this, after about as many trips. The same route if there is one. */
	const FDriven* LikeThis(const std::string& Folder, const std::string& Who, const std::string& Level, FName Route, FName Dare, int Trip, FRandomStream& Dice)
	{
		const FDriven* Out = nullptr; float Worst = 1e9f;
		for (const FDriven& D : Driven(Folder))
		{
			if (Dare.IsNone() != D.Dare.empty() || D.Dare.find('@') != std::string::npos) continue;
			const float Far = (D.Who != Who) * 30.f + (D.Level != Level) * 60.f + (D.Route != ToUtf8(*Route.ToString())) * 4.f + FMath::Abs(FMath::Min(Trip, 40) - FMath::Min(D.Trip, 40)) * .5f + Dice.FRand() * 14.f;
			if (Far < Worst) { Worst = Far; Out = &D; }
		}
		return Out;
	}

	/** One player from the very first trip on, with challenges that open things: what each trip opened, and how far it got. */
	int Career(const std::string& Repo, int Seed, int Trips)
	{
		FHarnessFiles::Saved = "/tmp/trips/" + std::to_string(getpid()) + "/"; Wake(Repo); TripSettings::bChallenges = true;
		FTripBook& Book = FTripBook::Get(); FRandomStream Dice(Seed); static const int Ways[] = { 2, 3, 4, 5, 6, 7 }; int Step = 0, Wrecks = 0; // the level after the last trip: easy, medium, hard, wipeout as -1 to 2
		// Four kinds of people: a beginner who takes any card, somebody who drives and picks like a person, an average and a good driver who know what they want.
		static const char* const People[] = { "good", "new", "regular", "player" }; const int Kind = Seed % 4; const char* Env = std::getenv("TRIP_WHO"); const bool bAnyCard = Kind == 1 || Kind == 2;
		struct FDareRow { FName Name; int32 Needs; }; TArray<FDareRow> AllDares; TripTables::Read(TEXT("trip_dares.csv"), [&](const FDataRow& R) { AllDares.Add({ FName(*R.Cells[0]), R.Int("Needs") }); });
		// TRIP_KEEP=folder: the book is written down after every trip, and the next call goes on from there. Every trip also leaves a line of JSON in <seed>.trips.
		const std::string Keep = std::getenv("TRIP_KEEP") ? std::string(std::getenv("TRIP_KEEP")) + "/" + std::to_string(Seed) : ""; int First = 1;
		if (std::ifstream In(Keep + ".book"); !Keep.empty() && In) { In >> First >> Step >> Wrecks; In.ignore(); std::stringstream All; All << In.rdbuf(); if (!Book.Read(FString(All.str().c_str()))) return 1; Dice.Initialize(Seed * 1000 + First); }
		if (!Keep.empty()) Trips = FMath::Min(Trips, First - 1 + (std::getenv("TRIP_ATONCE") ? std::atoi(std::getenv("TRIP_ATONCE")) : 12));
		for (int i = First; i <= Trips; ++i)
		{
			// Whoever unlocks a car wants to drive it. Else any that is open.
			TArray<FName> Cars, Drivers; for (const FTripChoice& C : Book.Cars()) if (C.bOpen) Cars.Add(C.Name); for (const FTripChoice& C : Book.Drivers()) if (C.bOpen) Drivers.Add(C.Name);
			Book.Pick("Car", Cars[Dice.RandHelper(Cars.Num())]); Book.Pick("Driver", Drivers[Dice.RandHelper(Drivers.Num())]);
			// A new route as soon as there is one, and hard after a win.
			const TArray<FTripGoal> Goals = Book.Goals(); const auto Did = [&Goals](FName R) { return Goals.ContainsByPredicate([&](const FTripGoal& G) { return G.bDone && G.Name == FName(TEXT("Route@") + R.ToString()); }); };
			TArray<FName> Roads, NewRoads; for (const FTripChoice& C : Book.Routes()) if (C.bOpen) { Roads.Add(C.Name); if (!Did(C.Name)) NewRoads.Add(C.Name); }
			const TArray<FName>& From = NewRoads.Num() ? NewRoads : Roads; const FName Road = From[Dice.RandHelper(From.Num())]; const int Level = NewRoads.Num() ? FMath::Min(Step, 0) : Step; static const char* const Levels[] = { "Easy", "Medium", "Hard", "Wipeout" };
			// Three wrecks in a row and it is easy until the next win.
			if (!Book.Pick("Route", Road) || !Book.Pick("Level", Levels[Level + 1])) { std::fprintf(stderr, "can't pick the route or the level\n"); return 1; }
			// Every fourth trip is a dare, once the garage has them: the first that is open and hasn't been won.
			FName Dare; if (i % 4 == 0 && Book.IsOpen("Feature", "Dares")) { TArray<FName> Can; for (const FDareRow& D : AllDares) if (D.Needs <= Book.Total("Dares") && Book.Total(FName(*(TEXT("Dare@") + D.Name.ToString()))) <= 0.f) Can.Add(D.Name); if (Can.Num()) Dare = Can[Dice.RandHelper(FMath::Min(Can.Num(), 4))]; }
			// Now and then something else the garage has: a step of a detour, the trip of the day, a piece of freight.
			if (!Keep.empty() && Dare.IsNone() && !NewRoads.Num())
			{
				if (i % 8 == 6) { TArray<FName> Can; for (const FName R : Roads) if (TripDetours::IsOpen(R) && TripDetours::Done(R) < TripDetours::Steps()) Can.Add(R); if (Can.Num()) { const FName R = Can[Dice.RandHelper(Can.Num())]; Dare = FName(*FString::Printf(TEXT("Detour@%s@%d"), *R.ToString(), TripDetours::Done(R) + 1)); } }
				else if (i % 12 == 3 && TripTabs::IsHere(FTripPages::Daily)) Dare = FName(*FString::Printf(TEXT("Day@%d"), 20820 + i));
			}
			// A wrong turn now and then, and a bad habit on most trips once there are some.
			if (!Keep.empty() && Dare.IsNone() && !NewRoads.Num() && TripTabs::IsHere(FTripPages::Habits))
			{
				if (i % 5 == 1) { TArray<FName> Can; for (const TripHabits::FHabit& H : TripHabits::All()) if (TripHabits::IsTurnOpen(H) && !TripHabits::IsTurnWon(H)) Can.Add(TripHabits::NameOf(H)); if (Can.Num()) Dare = Can[Dice.RandHelper(Can.Num())]; }
				TArray<const TripHabits::FHabit*> Mine; for (const TripHabits::FHabit& H : TripHabits::All()) { TripHabits::Turn(H, false); if (TripHabits::Has(H)) Mine.Add(&H); }
				TArray<const TripHabits::FIdea*> New; for (const TripHabits::FIdea& I : TripHabits::Ideas()) if (!TripHabits::IsHad(I) && TripHabits::Has(*TripHabits::Find(I.One)) && TripHabits::Has(*TripHabits::Find(I.Two))) New.Add(&I);
				if (New.Num() && TripHabits::Places() > 1 && Dice.FRand() < .4f) { const TripHabits::FIdea* I = New[Dice.RandHelper(New.Num())]; TripHabits::Turn(*TripHabits::Find(I->One), true); TripHabits::Turn(*TripHabits::Find(I->Two), true); }
				else if (Mine.Num() && Dice.FRand() < .5f) TripHabits::Turn(*Mine[Dice.RandHelper(Mine.Num())], true);
				TripHabits::SetVersion(Book.Car(), Dice.FRand() < .5f);
			}
			if (!Keep.empty() && Book.IsOpen("Feature", "Freight")) { const TArray<FName> On = TripFreight::Board(); if (On.Num()) TripFreight::Pick(On[Dice.RandHelper(On.Num())]); }
			TripDares::Want(Dare);
			const int Way = Ways[Dice.RandHelper(6)]; const FPlan& Plan = Plans[bAnyCard ? 0 : Way]; const int Now = Seed * 100 + i; UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Now), Now); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
			FRunner Runner(Plan, Now); FTripBot Bot; Bot.Who = FName(FString(Env ? Env : Kind == 3 ? Plan.Bot : People[Kind])); Bot.Dice.Initialize(Now); const bool bPerson = FTripPerson::IsPerson(Bot.Who); FTripPerson Person; if (bPerson) Person.Reset(Bot.Who, Now); T->Meta.Decide = [&](const TArray<FTripCard>& Cards) { return bPerson ? Person.PickCard(*T) : Runner.Pick(Cards); };
			if (const char* Fast = std::getenv("TRIP_FAST"))
			{
				const FDriven* D = LikeThis(Fast, ToUtf8(*Bot.Who.ToString()), ToUtf8(*T->Journey.Level.Name.ToString()), T->Journey.Route.Name, Dare.ToString().Contains(TEXT("@")) ? FName() : Dare, i, Dice); if (!D) { std::fprintf(stderr, "no trip like this\n"); return 1; }
				const auto Short = [&] { for (int f = 0; f < 80; ++f) { T->Health = T->MaxHealth; W->Step(1.f / 60.f); } }; Short();
				for (const auto& C : D->Counts) T->Meta.Counted.FindOrAdd(C.Key) = C.Value;
				T->News.RoundSeconds = D->Seconds; T->News.ExactSeconds = D->Seconds; T->BossCount = D->Bosses; Short();
				const bool bWhole = Dare.IsNone() || Dare.ToString().Contains(TEXT("@")); if (bWhole) T->bWonTrip = D->bWon; else if (D->bWon) { T->Meta.Counted.FindOrAdd(FName(*(TEXT("Dare@") + Dare.ToString()))) = 1.f; T->Meta.Counted.FindOrAdd("Dares") = 1.f; }
				T->bAtFinish = true;
			}
			while (T->News.RoundSeconds < 1500 && !T->IsOver() && !T->bAtFinish) { if (bPerson) Person.Drive(*T, 1.f / 60.f); else { Bot.Drive(*T, 1.f / 60.f); Runner.Style(*T, 1.f / 60.f); } W->Step(1.f / 60.f); }
			if (!T->IsOver()) T->SaveTrip();
			TripDares::FOver Over; const bool bMet = !Dare.IsNone() && TripDares::Is(Over) && Over.bMet; if (Dare.IsNone()) { Wrecks = T->bWonTrip ? 0 : Wrecks + 1; Step = T->bWonTrip ? FMath::Min(Level + 1, 2) : Level > 0 ? Level - 1 : Wrecks >= 3 ? -1 : Level; }
			std::string Line = std::to_string(Seed) + " trip " + std::to_string(i) + "  " + ToUtf8(*Bot.Who.ToString()) + "-" + Plan.Name + ", " + ToUtf8(*T->Setup.Car.ToString()) + ", " + (Dare.IsNone() ? ToUtf8(*Road.ToString()) + (Level == 2 ? " wipeout" : Level == 1 ? " hard" : Level < 0 ? " easy" : "") : ToUtf8(*Dare.ToString()) + " dare") + "  " + ToUtf8(*FString::Printf(TEXT("%.1f min%s"), T->News.RoundSeconds / 60.f, (Dare.IsNone() ? T->bWonTrip : bMet) ? TEXT(" WON") : TEXT(""))) + ", level " + std::to_string(T->Rank) + ", earned " + std::to_string(Book.Earned()) + ", scrapbook " + std::to_string(TripScrapbook::LettersAnswered()) + "/" + std::to_string(TripScrapbook::PlatesFound()) + "/" + std::to_string(TripRecipes::Found()) + "  opened: ";
			// Every third trip or so somebody saves up for a habit and leaves the rest of the shop alone.
			const TripHabits::FHabit* Wish = nullptr; if (!Keep.empty() && TripTabs::IsHere(FTripPages::Habits)) for (const TripHabits::FHabit& H : TripHabits::All()) if (H.Price > 0 && !TripHabits::Has(H) && (!Wish || H.Price < Wish->Price)) Wish = &H;
			int32 Worth = 0; for (const FTripWare& X : Book.Shop()) Worth += !X.IsFull() && !X.IsEndless(); const bool bSaves = Wish && (Worth < 6 || Dice.FRand() < .35f);
			if (Wish && Book.Money() >= Wish->Price) TripHabits::Buy(*Wish);
			std::string Bags; for (bool bMore = !bSaves; bMore;) { bMore = false; TArray<FTripWare> Can; for (const FTripWare& W : Book.Shop()) if (W.bCanBuy) Can.Add(W); if (Can.Num()) { const FTripWare W = Can[Dice.RandHelper(Can.Num())]; bMore = Book.Buy(W.Key); Bags += ToUtf8(*W.Key.ToString()) + " "; } }
			for (const FTripGoal& G : Book.Fresh()) Line += ToUtf8(*G.Name.ToString()) + " "; Line += " bought: " + Bags + "\n";
			if (!Keep.empty())
			{
				const auto Esc = [](const FString& In) { return ToUtf8(*In.Replace(TEXT("\""), TEXT("'"))); }; std::string J = "{\"trip\":" + std::to_string(i) + ",\"who\":\"" + ToUtf8(*Bot.Who.ToString()) + "\",\"car\":\"" + ToUtf8(*T->Setup.Car.ToString()) + "\",\"driver\":\"" + ToUtf8(*T->DriverName().ToString()) + "\",\"route\":\"" + ToUtf8(*T->Journey.Route.Name.ToString()) + "\",\"level\":\"" + ToUtf8(*T->Journey.Level.Name.ToString()) + "\",\"dare\":\"" + (Dare.IsNone() ? "" : ToUtf8(*Dare.ToString())) + "\",\"won\":" + (T->bWonTrip || bMet ? "true" : "false") + ",\"seconds\":" + std::to_string(int(T->News.RoundSeconds)) + ",\"bosses\":" + std::to_string(T->BossCount) + ",\"earned\":" + std::to_string(Book.Earned()) + ",\"money\":" + std::to_string(Book.Money()) + ",\"spent\":" + std::to_string(Book.Spent()) + ",\"opened\":[";
				bool bMore = false; for (const FTripGoal& G : Book.Fresh()) { J += std::string(bMore ? "," : "") + "[\"" + ToUtf8(*G.Name.ToString()) + "\",\"" + ToUtf8(*G.Kind.ToString()) + "\"]"; bMore = true; } J += "],\"bought\":\"" + Bags + "\",\"next\":["; bMore = false;
				for (const FTripGoal& G : Book.Next(3)) { J += std::string(bMore ? "," : "") + "[\"" + ToUtf8(*G.Name.ToString()) + "\",\"" + Esc(G.What) + "\",\"" + Esc(G.Opens) + "\"," + std::to_string(G.Now / FMath::Max(G.Need, .001f)).substr(0, 5) + "]"; bMore = true; }
				int32 Steps = 0, Top = 0, Detours = 0; for (const TArray<FName>* Of : { &TripLadders::Cars(), &TripLadders::Drivers() }) for (const FName N : *Of) { Steps += TripLadders::Rank(N); Top += TripLadders::Rank(N) >= TripLadders::Most(N); } for (const FTripRoute& R : TripRoutes::All()) Detours += TripDetours::Done(R.Name);
				int32 Wares = 0; for (const FTripWare& X : Book.Shop()) Wares += !X.IsFull() && !X.IsEndless(); J += "],\"steps\":" + std::to_string(Steps) + ",\"full\":" + std::to_string(Top) + ",\"detours\":" + std::to_string(Detours) + ",\"dares\":" + std::to_string(int(Book.Total("Dares"))) + ",\"wares\":" + std::to_string(Wares) + ",\"turns\":" + std::to_string(TripHabits::TurnsWon()) + ",\"deeds\":" + std::to_string(int(Book.Total("Deeds"))) + ",\"lists\":" + std::to_string(int(Book.Total("BucketLists"))) + ",\"ideas\":" + std::to_string(int(Book.Total("Ideas"))) + ",\"habits\":" + std::to_string([] { int N = 0; for (const TripHabits::FHabit& H : TripHabits::All()) N += TripHabits::Has(H); return N; }()) + ",\"letters\":" + std::to_string(TripScrapbook::LettersAnswered()) + ",\"plates\":" + std::to_string(TripScrapbook::PlatesFound()) + ",\"recipes\":" + std::to_string(TripRecipes::Found()) + ",\"counts\":{";
				bMore = false; for (const auto& C : T->Meta.Counts()) { J += std::string(bMore ? ",\"" : "\"") + ToUtf8(*C.Key.ToString()) + "\":" + std::to_string(C.Value); bMore = true; } J += "}}\n";
				{ std::ofstream Out(Keep + ".trips", std::ios::app); Out << J; } { std::ofstream Out(Keep + ".new"); Out << i + 1 << " " << Step << " " << Wrecks << "\n" << ToUtf8(*Book.Text()); } std::rename((Keep + ".new").c_str(), (Keep + ".book").c_str());
			} std::fwrite(Line.data(), 1, Line.size(), stdout); std::fflush(stdout);
		}
		std::string Left = std::to_string(Seed) + " not yet: "; for (const FTripGoal& G : Book.Goals()) if (!G.bDone) Left += ToUtf8(*G.Name.ToString()) + ToUtf8(*FString::Printf(TEXT(" %.0f/%.0f, "), G.Now, G.Need)); std::puts(Left.c_str()); std::fflush(stdout); return 0;
	}

	/** One weapon alone on the car. Lone: against one boss and nobody else, for 30 s. Else in the ordinary crowd of minute 6. Damage per second, and the share of half seconds in which a boss got hit at all. */
	int Weigh(const std::string& Repo, FName Weapon, int32 Level, int Seed)
	{
		FHarnessFiles::Saved = "/tmp/trips/" + std::to_string(getpid()) + "/"; Wake(Repo);
		int32 Seen[5] = {}; float Out[2] = { 0.f, 0.f }, Hits = 0.f, Rams = 0.f; double Him = 0.;
		for (int Lone = 0; Lone < 2; ++Lone)
		{
			TripSettings::Density = Lone ? 0.f : 1.f; TripSettings::XpRate = 0.f; TripSettings::Prizes = 0; TripSettings::Tough = TripSettings::Thick = 1.f; TripSettings::BossTough = 30.f;
			// The boss may not fall to a single hit, or what hits seldom and hard weighs nothing. The crowd is as strong as it really is then, because somebody who is thrown off the road counts with all the health that was left.
			UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
			FTripBot Bot; Bot.Who = "player"; Bot.Dice.Initialize(Seed); T->Meta.Decide = [](const TArray<FTripCard>&) { return 0; };
			const FPlan Way{ "", "", "player", std::getenv("TRIP_STYLE") ? std::getenv("TRIP_STYLE") : "", "" }; FRunner Runner(Way, Seed); // TRIP_STYLE=drift, long (drifts of 2.6 s), pulse or circle, for what only works that way
			while (T->News.RoundSeconds < 3.f && W->RealTimeSeconds < 30) W->Step(1.f / 60.f);
			if (std::getenv("TRIP_PLAIN")) FLoadout::bEvolutions = false; FLoadout& Load = T->Arms()->Load; Load.Weapons.Reset(); Load.Give(Weapon, FMath::Min(Level, FLoadout::MostWeaponLevel(Weapon))); T->Arms()->Refresh();
			T->News.ExactSeconds = T->News.RoundSeconds = 360.f; TripSettings::BossPeriod = 1e6f; /* every boss that counts as beaten gives a card, and those would do most of the work */ if (Lone) { T->CallBoss(Seed % 2 ? "BigBrenda" : "SurferKing"); }
			float Was = 0.f, Half = 0.f; int32 Halves = 0, Got = 0; const auto Mine = [&] { return T->News.DoneBy.FindRef(Weapon); }; // not what sets of weapons, prizes and rammed people do
			float Base = -1.f; double Start = 0.;
			for (int i = 0; i < 60 * 36; ++i)
			{
				T->Health = T->MaxHealth;
				Bot.Drive(*T, 1.f / 60.f); Runner.Style(*T, 1.f / 60.f); W->Step(1.f / 60.f); if (T->Arms()->Load.Weapons.Num() > 1) { Load.Weapons.Reset(); Load.Give(Weapon, Level); T->Arms()->Refresh(); }
				if (FSurfer* S = Lone && T->BossId ? T->Crowd()->Find(T->BossId) : nullptr) { if (i >= 360) Him += S->MaxHealth - S->Health; S->Health = S->MaxHealth; const FVector To = S->Pos - T->Car()->GetActorLocation(); const float L = To.Size2D() * .01f; ++Seen[0]; Seen[1] += L < 48.f; Seen[2] += L < 48.f && (To | T->Car()->GetActorForwardVector()) > .3f * To.Size2D(); Seen[3] += L < 25.f; Seen[4] += T->Crowd()->InAir(*S); }
				if (i < 360) continue; if (Base < 0.f) { Base = Was = Mine(); Start = T->News.RoundSeconds; }
				if ((Half += 1.f / 60.f) > .5f) { Half = 0.f; ++Halves; Got += Mine() > Was; Was = Mine(); }
			}
			Out[Lone] = (Mine() - Base) / FMath::Max(float(T->News.RoundSeconds - Start), 1.f); if (Lone) { Hits = float(Got) / FMath::Max(Halves, 1); Rams = T->News.DoneBy.FindRef(NAME_None) + T->News.DoneBy.FindRef("Car"); }
		}
		char B[200]; std::snprintf(B, sizeof B, "%-20s %d  crowd %7.0f  boss %7.0f  of that on him %7.0f  hits %3.0f%%  (ram %.0f)  <48m %d%% ahead %d%% <25m %d%% air %d%%\n", ToUtf8(*Weapon.ToString()).c_str(), Level, Out[0], Out[1], Him / 30., Hits * 100, Rams / 36.f, 100 * Seen[1] / FMath::Max(Seen[0], 1), 100 * Seen[2] / FMath::Max(Seen[0], 1), 100 * Seen[3] / FMath::Max(Seen[0], 1), 100 * Seen[4] / FMath::Max(Seen[0], 1));
		std::fwrite(B, 1, strlen(B), stdout); std::fflush(stdout); return 0;
	}

	int One(const std::string& Repo, const FPlan& Plan, int Seed, double Seconds)
	{
		FHarnessFiles::Saved = "/tmp/trips/" + std::to_string(getpid()) + "/";
		Wake(Repo);
		const char* Car = std::getenv("TRIP_CAR") ? std::getenv("TRIP_CAR") : Plan.Car;
		if (*Car && !FTripBook::Get().Pick("Car", FName(FString(Car)))) std::fprintf(stderr, "can't pick %s\n", Car);
		if (const char* D = std::getenv("TRIP_DRIVER")) FTripBook::Get().Pick("Driver", FName(FString(D)));
		if (std::getenv("TRIP_SHOP")) FTripBook::Get().BuyAll(); if (const char* L = std::getenv("TRIP_LEVEL")) FTripBook::Get().Pick("Level", FName(FString(L))); // everything the shop has
		if (const char* G = std::getenv("TRIP_WEAPON"); G && !FTripBook::Get().Pick("Weapon", FName(FString(G)))) std::fprintf(stderr, "can't pick %s\n", G);
		UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
		if (const char* R = std::getenv("TRIP_RANK"); R && T->Arms()->Load.Weapons.Num()) { T->Arms()->Load.Weapons[0].Level = std::atoi(R); T->Arms()->Refresh(); } // the first weapon at this level
		FRunner Runner(Plan, Seed); FTripBot Bot; Bot.Who = FName(FString(Plan.Bot)); Bot.Dice.Initialize(Seed);
		TMap<FName, int32> Seen; T->Meta.Decide = [&](const TArray<FTripCard>& Cards) { for (const FTripCard& C : Cards) ++Seen.FindOrAdd(C.Name); return Runner.Pick(Cards); };
		float Lost = 0.f, Was = T->Health; int Minute = 0, Boss = 0; float Full = -1.f, MaxAt = -1.f, BossAt = 0.f, BossLeft = 1.f, BossHurt = 0.f; double DoneWas = 0.; std::string Minutes, Fights, BossName;
		const auto Done = [T] { double Sum = 0.; for (const auto& D : T->News.DoneBy) Sum += D.Value; return Sum; };
		while (T->News.RoundSeconds < Seconds && !T->IsOver() && (!T->bWonTrip || std::getenv("TRIP_ENDLESS")) && W->RealTimeSeconds < Seconds * 3)
		{
			Bot.Drive(*T, 1.f / 60.f); Runner.Style(*T, 1.f / 60.f); W->Step(1.f / 60.f);
			if (T->Health < Was) Lost += Was - T->Health; Was = T->Health;
			if (int(T->News.RoundSeconds / 60) > Minute) { ++Minute; char B[160]; std::snprintf(B, sizeof B, "%s[%d,%d,%d,%.0f,%.1f]", Minutes.empty() ? "" : ",", T->Rank, T->News.Kills, int(100 * T->Health / T->MaxHealth), (Done() - DoneWas) / 60., T->ToughNow()); Minutes += B; DoneWas = Done(); }
			// How long every boss lasted, and how much of him was left when he ran out of breath.
			if (T->BossId != Boss) { if (Boss) { char B[160]; std::snprintf(B, sizeof B, "%s[\"%s\",%.0f,%.0f,%.2f,%.0f]", Fights.empty() ? "" : ",", BossName.c_str(), BossAt, T->News.RoundSeconds - BossAt, BossLeft, BossHurt); Fights += B; } Boss = T->BossId; BossAt = T->News.RoundSeconds; BossLeft = 0.f; if (const FSurfer* S = Boss ? T->Crowd()->Find(Boss) : nullptr) { BossName = ToUtf8(*S->Info->Name.ToString()); BossHurt = S->MaxHealth; } }
			if (const FSurfer* S = Boss ? T->Crowd()->Find(Boss) : nullptr; S && T->News.RoundSeconds - BossAt < TripSettings::BossTires) BossLeft = S->Health / FMath::Max(S->MaxHealth, 1.f); else if (!S) BossLeft = FMath::Min(BossLeft, 1.f);
			if (MaxAt < 0.f) { bool bMax = T->Arms()->Load.Weapons.Num() >= 6; for (const FCarried& C : T->Arms()->Load.Weapons) bMax &= C.Level >= 5; if (bMax) MaxAt = T->News.RoundSeconds; }
			if (Full < 0.f && T->Arms()->Load.Possible().IsEmpty() && T->Meta.CanGold(*T).IsEmpty()) Full = T->News.RoundSeconds;
		}
		std::string Hurt, Took, Load, Counts, Offered;
		for (const auto& D : T->News.DoneBy) if (D.Value > 0) Hurt += (Hurt.empty() ? "\"" : ",\"") + ToUtf8(*D.Key.ToString()) + "\":" + std::to_string(int64(D.Value));
		std::string By; for (const auto& D : T->News.CarBy) if (D.Value > 1.f) By += (By.empty() ? "\"" : ",\"") + ToUtf8(*D.Key) + "\":" + std::to_string(int(D.Value));
		for (const FString& S : T->Meta.Taken) Took += (Took.empty() ? "\"" : ",\"") + ToUtf8(*S) + "\"";
		for (const auto& S : Seen) Offered += (Offered.empty() ? "\"" : ",\"") + ToUtf8(*S.Key.ToString()) + "\":" + std::to_string(S.Value);
		for (const FCarried& C : T->Arms()->Load.Weapons) Load += (Load.empty() ? "\"" : ",\"") + ToUtf8(*C.Name.ToString()) + " " + std::to_string(C.Level) + (C.bEvolved ? "!" : "") + "\"";
		for (const auto& C : T->Meta.Counts()) { char B[96]; std::snprintf(B, sizeof B, "%s\"%s\":%.1f", Counts.empty() ? "" : ",", ToUtf8(*C.Key.ToString()).c_str(), C.Value); Counts += B; }
		char Line[512]; std::snprintf(Line, sizeof Line, "{\"plan\":\"%s\",\"car\":\"%s\",\"seed\":%d,\"seconds\":%.0f,\"wrecked\":%s,\"won\":%s,\"level\":%d,\"kills\":%d,\"first\":%.1f,\"bosses\":%d,\"boss\":%.2f,\"lost\":%.0f,", Plan.Name, ToUtf8(*T->Setup.Car.ToString()).c_str(), Seed, T->News.RoundSeconds, T->IsOver() ? "true" : "false", T->bWonTrip ? "true" : "false", T->Rank, T->News.Kills, T->FirstPick, T->BossCount, [T] { const FSurfer* B = T->BossId ? T->Surfers->Find(T->BossId) : nullptr; return B ? B->Health / B->MaxHealth : 0.f; }(), Lost);
		const std::string All = Line + ("\"maxAt\":" + std::to_string(int(MaxAt)) + ",\"full\":" + std::to_string(int(Full)) + ",\"fights\":[" + Fights + "],\"by\":{" + By + "},\"weapons\":[" + Load + "],\"minutes\":[" + Minutes + "],\"hurt\":{" + Hurt + "},\"counts\":{" + Counts + "},\"offered\":{" + Offered + "},\"money\":" + std::to_string(T->Meta.MoneyNow()) + ",\"taken\":[" + Took + "]}\n");
		std::fwrite(All.data(), 1, All.size(), stdout); std::fflush(stdout); return 0;
	}
}

int PlayBuilds(const std::string& Repo, const std::string& Which, int Seeds, double Seconds, const std::vector<std::string>& More)
{
	for (const std::string& M : More) { const size_t E = M.find('='); if (E == std::string::npos || !SetTripLine(M.substr(0, E), float(std::atof(M.c_str() + E + 1)))) { std::printf("don't know %s\n", M.c_str()); return 1; } }
	TripSettings::bChallenges = false; // the plans play with everything open
	int Live = 0, Bad = 0, St = 0; const int AtOnce = std::max(1, std::getenv("HARNESS_AT_ONCE") ? std::atoi(std::getenv("HARNESS_AT_ONCE")) : 4); std::fflush(stdout);
	if (const char* Only = std::getenv("TRIP_SEED"); Only && Which == "career") return Career(Repo, std::atoi(Only), int(Seconds));
	if (Which == "career") { for (int S = 1; S <= Seeds; ++S) { if (Live >= AtOnce) { wait(&St); Bad += St != 0; --Live; } const pid_t Pid = fork(); if (!Pid) _exit(Career(Repo, S, int(Seconds))); if (Pid > 0) ++Live; } while (wait(&St) > 0) Bad += St != 0; return Bad ? 1 : 0; }
	// play builds <repo> weigh <seeds> [level] weighs every weapon alone; weigh:SharkPack only that one.
	if (Which.rfind("weigh", 0) == 0)
	{
		Wake(Repo); TArray<FName> All; for (const FDataRow& R : FGameData::Get().TripTable("weapons").Rows) { if (R.Name("Kind") == "Weapon" || R.Name("Kind") == "Super") All.Add(FName(*R.Cells[0])); }
		for (const FName N : All) { if (Which.size() > 6 && ToUtf8(*N.ToString()) != Which.substr(6)) continue; for (int S = 1; S <= Seeds; ++S) { if (Live >= AtOnce) { wait(&St); Bad += St != 0; --Live; } const pid_t Pid = fork(); if (!Pid) _exit(Weigh(Repo, N, Seconds > 5 ? 5 : int(Seconds), S)); if (Pid > 0) ++Live; } }
		while (wait(&St) > 0) Bad += St != 0; return Bad ? 1 : 0;
	}
	for (const FPlan& P : Plans)
	{
		if (Which != "all" && ("," + Which + ",").find("," + std::string(P.Name) + ",") == std::string::npos) continue;
		for (int S = 1; S <= Seeds; ++S) { if (Live >= AtOnce) { wait(&St); Bad += St != 0; --Live; } const pid_t Pid = fork(); if (!Pid) _exit(One(Repo, P, S, Seconds)); if (Pid > 0) ++Live; }
	}
	while (wait(&St) > 0) Bad += St != 0;
	if (Bad) std::fprintf(stderr, "%d runs broke\n", Bad); return Bad ? 1 : 0;
}
