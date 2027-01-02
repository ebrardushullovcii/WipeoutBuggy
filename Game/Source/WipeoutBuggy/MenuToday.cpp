// "Today": everything that is new today or this week, in all four modes. From the title. The first one somebody finishes on a day brings two stamps.
#include "Today.h"
#include "Fingers.h"
#include "GameData.h"
#include "GameModes.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "MenuRaceClub.h"
#include "MenuScreens.h"
#include "MenuWay.h"
#include "Misc/DateTime.h"
#include "Passport.h"
#include "RoundOfWeek.h"
#include "TideBoard.h"
#include "TripDares.h"
#include "TripGarageLook.h"
#include "TripRules.h"
#include "RaceData.h"
#include "TripDaily.h"
#include "TripRoute.h"
#include "TripSave.h"
#include "TripScreens.h"

using namespace Sign;

namespace TodayList { static TArray<FTodayGame>& Games() { static TArray<FTodayGame> All; return All; } }
Today::FMake::FMake(FTodayGame Game) { TodayList::Games().Add(MoveTemp(Game)); }

TArray<const FTodayGame*> Today::List()
{
	TArray<const FTodayGame*> Out;
	for (const FTodayGame& G : TodayList::Games()) if (!G.Shown || G.Shown()) Out.Add(&G);
	Out.Sort([](const FTodayGame& A, const FTodayGame& B) { return A.Order < B.Order; });
	return Out;
}

/** The ones that are there from the start. */
struct FTodayGames
{
	static bool There(FName Mode) { return FGameModes::Shown().ContainsByPredicate([Mode](const FModeInfo* M) { return M->Name == Mode; }); }
	static FString NameIn(const TCHAR* Table, FName Row) { const FDataRow* R = FGameData::Get().Table(Table).Find(Row); return R ? R->Text("DisplayName") : Row.ToString(); }

	static FTripDare Trip(const TCHAR* Kind) { FTripDare D; TripDaily::Make(TripOf(Kind), D); return D; }
	static FName TripOf(const TCHAR* Kind) { return TripDaily::NameOf(Kind, FCString::Strcmp(Kind, TEXT("Week")) ? TripDaily::Day() : TripDaily::Week()); }
	static FTodayGame TripGame(const TCHAR* Kind, int32 Order, bool bWeek)
	{
		FTodayGame G;
		G.Mode = "RoadTrip"; G.Order = Order; G.bWeek = bWeek;
		G.Shown = [Kind] { FTripDare D; return There("RoadTrip") && TripDaily::Make(TripOf(Kind), D); };
		G.Picture = [Kind] { return TripGarage::PictureOf(TripRoutes::Route(Trip(Kind).Route).Start); };
		G.Title = [Kind] { return Trip(Kind).Title; };
		G.What = [Kind] { const FTripDare D = Trip(Kind); return D.What + TEXT(". ") + TripRoutes::Route(D.Route).Title + TEXT("."); };
		G.Status = [Kind, bWeek] { const int32 M = TripDaily::BestMedal(TripOf(Kind)); return M ? TripDaily::MedalTitle(M) + TEXT(" medal") : FString(bWeek ? TEXT("2 bosses for bronze") : TEXT("4 minutes for bronze")); };
		G.Done = [Kind] { return TripDaily::BestMedal(TripOf(Kind)) > 0; };
		G.Go = [Kind](SMenuScreens& M)
		{
			const auto Leave = [&M, Kind]
			{
				M.Open(EMenu::Title);
				if (!FGameModes::Start(M.World(), "RoadTrip")) return;
				// Straight onto the road: what to drive is settled.
				TripDares::Want(TripOf(Kind));
				FTripPages::bFirst = false;
			};
			if (!FTripSave::Has()) { Leave(); return; }
			SMenuScreens::FAsk Q;
			Q.Title = TEXT("A trip is still waiting for you"); Q.Lose = TEXT("It ends when this one begins."); Q.Keep = TEXT("It pays what it has earned so far.");
			Q.Yes = TEXT("Start this one"); Q.No = TEXT("Not now"); Q.OnYes = Leave;
			M.Ask(MoveTemp(Q));
		};
		return G;
	}

	static FTodayGame Week()
	{
		FTodayGame G;
		G.Mode = "Maps"; G.Order = 10; G.bWeek = true;
		G.Picture = [] { return FString(SMenuScreens::MapPicture(RoundOfWeek::Pick().Map)); };
		G.Title = [] { return SMenuScreens::MapTitle(RoundOfWeek::Pick().Map); };
		G.What = [] { const FMenuPick P = RoundOfWeek::Pick(); return NameIn(TEXT("drivers"), P.Driver) + TEXT(" in the ") + NameIn(TEXT("cars"), P.Car).ToLower() + TEXT(", on Medium. Everything is lent out, and nothing you bought comes along."); };
		G.Status = [] { return RoundOfWeek::Done() ? FString(TEXT("Won!")) : RoundOfWeek::BestWave() ? FString::Printf(TEXT("%d waves held so far"), RoundOfWeek::BestWave()) : FString(TEXT("Win it once this week")); };
		G.Done = [] { return RoundOfWeek::Done(); };
		G.Go = [](SMenuScreens& M) { M.StartWeek(); };
		return G;
	}

	static FTodayGame Island()
	{
		FTodayGame G;
		G.Mode = "TowerDefense"; G.Order = 30;
		G.Shown = [] { return There("TowerDefense"); };
		G.Picture = [] { return FTideBoard::Photo(Tide::Daily(FTideBoard::Today()).Map); };
		G.Title = [] { return FString(UTF8_TO_TCHAR(Tide::Islands[Tide::Daily(FTideBoard::Today()).Map].Name)); };
		G.What = [] { const Tide::Twist& T = Tide::Twists[Tide::Daily(FTideBoard::Today()).Play]; return FString(UTF8_TO_TCHAR(T.Name)) + TEXT(": ") + UTF8_TO_TCHAR(T.Line); };
		G.Status = [] { return BoardDone() ? FString(TEXT("Won!")) : FString(TEXT("Defend the tank")); };
		G.Done = [] { return BoardDone(); };
		G.Go = [](SMenuScreens& M) { M.Open(EMenu::Title); FTideBoard::bOpensDay = true; if (!FGameModes::Start(M.World(), "TowerDefense")) FTideBoard::bOpensDay = false; };
		return G;
	}
	static FTodayGame Giant()
	{
		FTodayGame G;
		G.Mode = "TowerDefense"; G.Order = 31; G.bWeek = true;
		G.Shown = [] { return There("TowerDefense"); };
		G.Picture = [] { return FTideBoard::Photo(Tide::GiantOn(FTideBoard::ThisWeek()).Map); };
		G.Title = [] { return FString(UTF8_TO_TCHAR(Who().Name)); };
		G.What = [] { return FString(TEXT("The boss of the week is a giant on ")) + UTF8_TO_TCHAR(Tide::Islands[Tide::GiantOn(FTideBoard::ThisWeek()).Map].Name) + TEXT(". It drinks at the tank and comes back tougher every sixth wave."); };
		G.Status = [] { AskBoard(); return GiantSays; };
		G.Done = [] { AskBoard(); return bGiant; };
		G.Go = [](SMenuScreens& M) { M.Open(EMenu::Title); FTideBoard::bOpensDay = FTideBoard::bOpensBoss = true; if (!FGameModes::Start(M.World(), "TowerDefense")) FTideBoard::bOpensDay = FTideBoard::bOpensBoss = false; };
		return G;
	}
	static const Tide::Colossus& Who() { return Tide::Colossi[Tide::GiantOn(FTideBoard::ThisWeek()).Boss - Tide::Van]; }

	/** The board reads a file, so it's only asked once for every look at the page. */
	static inline double AskedAt = -1.;
	static inline bool bIsland = false, bGiant = false;
	static inline FString GiantSays;
	static void AskBoard()
	{
		if (const double T = FPlatformTime::Seconds(); FMath::Abs(T - AskedAt) > 5.) { AskedAt = T; const FTideBoard Board; bIsland = Board.Beaten(FTideBoard::Today()); bGiant = Board.GiantDone(); GiantSays = Board.GiantLine(); }
	}
	static bool BoardDone() { AskBoard(); return bIsland; }

	static FTodayGame Race()
	{
		FTodayGame G;
		G.Mode = "Races"; G.Order = 40;
		G.Picture = [] { return FString(TEXT("race-start")); };
		G.Title = [] { const FName Course = Daily().Setup.Course; const FRaceTrackRow* T = FRaceData::Get().Tracks.FindByPredicate([Course](const FRaceTrackRow& R) { return R.Name == Course; }); return T ? T->Title : Daily().Setup.Course.ToString(); };
		G.What = [] { const FRaceSetup S = Daily().Setup; return S.Rules().Title + (S.FixedCar.IsNone() ? FString() : TEXT(", in the ") + NameIn(TEXT("cars"), S.FixedCar).ToLower()) + TEXT(". ") + S.Rules().Line; };
		G.Status = [] { const UProfile* P = SMenuScreens::ClubPlayer(); return P && FRaceClub::DroveToday(*P) ? FString::Printf(TEXT("Your best: place %d"), FRaceClub::Mark(*P, TEXT("daily.place"))) : FString(TEXT("Cross the finish line")); };
		G.Done = [] { const UProfile* P = SMenuScreens::ClubPlayer(); return P && FRaceClub::DroveToday(*P); };
		G.Go = [](SMenuScreens& M) { if (!M.ClubPage) M.ClubPage = MakeShared<FRaceClubPage>(M); M.ClubPage->Tab = FRaceClubPage::Daily; M.Open(EMenu::Races); }; // the club may have somebody to introduce first
		return G;
	}
	static FRaceStart Daily() { return FRaceClub::DailyRace(FRaceClub::Today() + FRaceClub::DayOff); }
};

static Today::FMake TodayWeek(FTodayGames::Week());
static Today::FMake TodayTrip(FTodayGames::TripGame(TEXT("Day"), 20, false));
static Today::FMake TodayTripWeek(FTodayGames::TripGame(TEXT("Week"), 21, true));
static Today::FMake TodayIsland(FTodayGames::Island());
static Today::FMake TodayGiant(FTodayGames::Giant());
static Today::FMake TodayRace(FTodayGames::Race());

void SMenuScreens::OpenToday()
{
	Sound(TEXT("ui_click"), 3);
	FTodayGames::AskedAt = -1.;
	Open(EMenu::Today);
	// The first one that is still to do.
	int32 Sits = 0;
	const TArray<const FTodayGame*> All = ::Today::List();
	for (int32 i = All.Num() - 1; i >= 0; --i) if (!All[i]->bWeek && !All[i]->Done()) Sits = i;
	Spots.Focus(FName(*FString::Printf(TEXT("TodayGame%d"), Sits)));
}

void SMenuScreens::Today(FPainter& P)
{
	const bool bPhone = Fingers::Used();
	const float Wide = FMath::Min(W - 60.f, 1800.f), X0 = (W - Wide) * .5f, Gap = 24.f, Head = bPhone ? 112.f : 124.f, Foot = bPhone ? 74.f : 108.f;
	Backdrop(P, TEXT("drive-jump"), true, .45f);
	const FKeyName BackKey = FGameSettings::Get().Hint(EAct::Back);
	Button(P, "Home", EPlate::Cream, { X0, bPhone ? 14.f : 30.f }, { bPhone ? 210.f : 176.f, bPhone ? 84.f : 66.f }, TEXT("Back"), bPhone ? 30 : 26, [this] { LeavePassport("Today"); }, &BackKey, true, true);

	const TArray<const FTodayGame*> All = ::Today::List();
	const float Width = (Wide - Gap) * .5f;
	int32 Most = 1;
	for (const bool bWeek : { false, true }) { int32 N = 0; for (const FTodayGame* G : All) N += G->bWeek == bWeek; Most = FMath::Max(Most, N); }
	const float Top = Head + (bPhone ? 12.f : 72.f), StepY = FMath::Min((H - Foot - Top + 16.f) / Most, bPhone ? 210.f : 262.f), High = StepY - 16.f;
	const int64 Secs = FDateTime::Now().ToUnixTimestamp();
	const int32 Left = 86400 - int32(Secs % 86400), Days = 6 - int32((Secs / 86400 + 3) % 7);
	for (const bool bWeek : { false, true })
	{
		const float X = bWeek ? X0 + Width + Gap : X0;
		const FString When = bWeek ? (Days ? FString::Printf(TEXT("until Sunday, %d %s to go"), Days, Days == 1 ? TEXT("day") : TEXT("days")) : FString(TEXT("until tonight"))) : FString::Printf(TEXT("new ones in %d h %d min"), Left / 3600, Left / 60 % 60);
		// On a phone the two heads stand beside the button.
		const float HeadX = bPhone && !bWeek ? X + 230.f : X + 6.f, HeadY = bPhone ? 24.f : Head;
		const float Is = P.Text(bWeek ? TEXT("This week") : TEXT("Today"), { HeadX, HeadY }, EFont::Sign, 44, Mustard, EAlign::Left, 5);
		MenuKit::Fitted(P, When, { HeadX + Is + 18, HeadY + 15 }, X + Width - HeadX - Is - 24, EFont::ExtraBold, 27, Cream);
		int32 Row = 0;
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const FTodayGame& G = *All[i];
			if (G.bWeek != bWeek) continue;
			const FName Id(*FString::Printf(TEXT("TodayGame%d"), i));
			const FVector2f At(X, Top + Row++ * StepY), Size(Width, High);
			const bool bOn = On(Id), bDone = G.Done();
			const FPainter Q = P.Group(At, Size, bOn ? 1.015f : 1.f);
			if (bOn) Q.FocusRing({ 0, 0 }, Size);
			Q.Plate(bDone ? EPlate::Teal : EPlate::Navy, { 0, 0 }, Size);
			const float Shot = FMath::Min((High - 32.f) * 1.35f, Width * .34f), Tx = Shot + 40.f, Room = Width - Tx - 24.f;
			Q.Fill({ 16, 16 }, { Shot, High - 32.f }, Ink, 12);
			MenuKit::Photo(Q, G.Picture(), { 20, 20 }, { Shot - 8.f, High - 40.f });
			MenuKit::Fitted(Q, FMenuWay::NameOf(G.Mode), { Tx, 16 }, Room - (bDone ? 54.f : 0.f), EFont::ExtraBold, 25, bDone ? Cream : Foam);
			MenuKit::Fitted(Q, G.Title(), { Tx, 45 }, Room, EFont::Sign, 36, Mustard);
			// A phone's cards are lower, so there how far somebody is stands beside the mode's name.
			const float Words = High - 94.f - (bPhone ? 12.f : 42.f);
			const int32 Rows = FMath::Max(FMath::FloorToInt32(Words / 29.f), 1);
			FString What = G.What();
			// Whole sentences only, as many as there is room for.
			while (LineCount(What, Room, Font(EFont::Bold, 25)) > Rows) { int32 Dot; if (!What.LeftChop(1).FindLastChar(TEXT('.'), Dot)) break; What = What.Left(Dot + 1); }
			Q.Wrapped(What, { Tx, 94 }, Room, EFont::Bold, 25, Cream, 1.16f);
			if (bPhone) { const float Name = Measure(FMenuWay::NameOf(G.Mode), Font(EFont::ExtraBold, 25)).X + 24.f; MenuKit::Fitted(Q, G.Status(), { Width - 24.f - (bDone ? 54.f : 0.f), 16 }, Room - Name - (bDone ? 54.f : 0.f), EFont::ExtraBold, 25, bDone ? Cream : Mustard, EAlign::Right); }
			else MenuKit::Fitted(Q, G.Status(), { Tx, High - 46.f }, Room, EFont::ExtraBold, 27, bDone ? Cream : Mustard);
			if (bDone) Q.Piece(TEXT("check"), { Width - 62.f, 16 }, { 42, 42 });
			P.Layer = FMath::Max(P.Layer, Q.Layer);
			Add(Id, At, Size, [this, Game = &G] { Sound(TEXT("ui_click"), 3); Game->Go(*this); }, true);
		}
	}
	const int32 Did = FMath::RoundToInt(FTrophies::Get().Counted("PassportDays")), Two = FMath::RoundToInt(::Passport::Number("TodayStamps"));
	const FString Says = ::Passport::DidToday() ? FString::Printf(TEXT("Today's %d stamps are in your passport. That was day %d, and you can skip as many as you like."), Two, Did)
		: FString::Printf(TEXT("Finish any one of these and your passport gets %d stamps today.%s"), Two, Did ? *FString::Printf(TEXT(" You have done that on %d %s."), Did, Did == 1 ? TEXT("day") : TEXT("days")) : TEXT(""));
	MenuKit::Fitted(P, Says, { W * .5f, H - (bPhone ? 54.f : 76.f) }, Wide - 20.f, EFont::ExtraBold, 30, Cream, EAlign::Center);
}
