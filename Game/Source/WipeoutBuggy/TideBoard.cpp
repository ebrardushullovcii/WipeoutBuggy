#include "TideBoard.h"
#include "Crossing.h"
#include "Barefoot.h"
#include "GiftShow.h"
#include "ModeTrophies.h"
#include "TideArt.h"
#include "TideLegends.h"
#include "TideTalents.h"
#include "TideCareer.h"
#include "TideMakerShow.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "RoundController.h"
#include "TunePanel.h"

#include "GameModes.h"
static FGameModes::FStarter TideStart("TowerDefense", [](UWorld* World) { return FTideBoard::Start(World); });

using namespace Sign;

namespace
{
	/** By name, so that islands can change places. */
	FString ScoreKey(int Map, int Difficulty, const TCHAR* What = TEXT("stars")) { return FString::Printf(TEXT("%s_%d_%s"), *FString(UTF8_TO_TCHAR(Tide::Islands[Map].Name)).Replace(TEXT(" "), TEXT("")), Difficulty, What); }
	const FKeyName BackKey{ TEXT("Esc"), TEXT("B") };
}

bool FTideBoard::Start(UWorld* World)
{
	const ARoundController* Controller = World ? Cast<ARoundController>(World->GetFirstPlayerController()) : nullptr;
	if (!Controller || !Controller->Menu() || Controller->Menu()->Current() != EMenu::Title) return false;
	if (Away && Away(World)) return true;
	Controller->Menu()->Open(EMenu::Defense);
	return true;
}

FTideBoard::FTideBoard()
{
	Live = this;
	FSafeFile::EFound Found;
	const TSharedRef<FJsonObject> Data = Scores.Load(Found);
	for (int I = 0; I < Tide::Maps; ++I)
		for (int D = 0; D < Tide::Levels; ++D)
		{
			int32 Stars = 0;
			if (Data->TryGetNumberField(ScoreKey(I,D),Stars)) Best[I][D] = FMath::Clamp(Stars,0,3);
			int32 Wave = 0;
			if (Data->TryGetNumberField(ScoreKey(I,D,TEXT("wave")),Wave)) Farthest[I][D] = FMath::Max(Wave,0);
		}
	for (int I = 0; I < Tide::Maps; ++I) if (int32 Had = 0; Data->TryGetNumberField(ScoreKey(I,0,TEXT("endless")),Had)) HighScore[I] = FMath::Max(Had,0);
	for (int I = 0; I < Tide::Maps; ++I) { double Won = 0; if (Data->TryGetNumberField(ScoreKey(I,0,TEXT("medals")),Won)) Medals[I] = uint32(FMath::Max(Won,0.)); }
	for (int I = 0; I < Tide::Maps; ++I) { double Did = 0; if (Data->TryGetNumberField(ScoreKey(I,0,TEXT("jobs")),Did)) JobsDone[I] = uint32(FMath::Clamp(Did,0.,double((1 << Tide::JobsEach)-1))); }
	if (double Had = 0; Data->TryGetNumberField(TEXT("Shop"),Had)) Shop = (unsigned long long)(FMath::Max(Had,0.)) & Tide::Everything;
	for (int I = 0; I < Tide::Maps; ++I) for (int K = 0; K < Tide::CoursesEach; ++K)
	{
		if (int32 Was = 0; Data->TryGetNumberField(ScoreKey(I,K,TEXT("race")),Was)) Fastest[I][K] = FMath::Max(Was,0);
		if (int32 Was = 0; Data->TryGetNumberField(ScoreKey(I,K,TEXT("raced")),Was)) Shiny[I][K] = FMath::Clamp(Was,0,3);
	}
	Data->TryGetNumberField(TEXT("Gifted"),Gifted);
	Data->TryGetNumberField(TEXT("Learned"),Learned);
	for (int I = 0; I < Tide::Helpers; ++I) if (int32 Had = 0; Data->TryGetNumberField(FString::Printf(TEXT("Bag%d"),I),Had)) Bag[I] = FMath::Clamp(Had,0,Tide::MostInBag);
	if (FString Line; Data->TryGetStringField(TEXT("Beaten"),Line)) Recall(Line);
	if (FString Line; Data->TryGetStringField(TEXT("Puzzles"),Line)) for (int I = 0; I < Line.Len() && I < int(Tide::Puzzles.size()); ++I) Solved.Add(uint8(FMath::Clamp(int(Line[I]-TEXT('0')),0,3)));
	if (double Had = 0; Data->TryGetNumberField(TEXT("Glued"),Had)) Glued = uint32(FMath::Clamp(Had,0.,double((1 << Tide::Merges)-1)));
	if (double Had = 0; Data->TryGetNumberField(TEXT("Crowned"),Had)) Crowned = uint32(FMath::Clamp(Had,0.,double((1 << Tide::Kinds)-1)));
	double Known = 0;
	if (Data->TryGetNumberField(TEXT("Met"),Known)) Met = uint32(FMath::Clamp(Known,0.,4294967295.));
	int32 Some = 0;
	Data->TryGetBoolField(TEXT("Drove"),bDrove);
	Data->TryGetBoolField(TEXT("Gnorman"),bGnorman);
	bGnorman |= Crossing::Owns("Tower","Gnorman");
	if (Data->TryGetNumberField(TEXT("Driver"),Some)) Driver = FMath::Clamp(Some,0,Tide::Heroes-1);
	if (Data->TryGetNumberField(TEXT("DayLast"),Some)) LastDay = Some;
	if (Data->TryGetNumberField(TEXT("DayRow"),Some)) Streak = FMath::Max(Some,0);
	if (Data->TryGetNumberField(TEXT("DayLongest"),Some)) Longest = FMath::Max(Some,0);
	if (Data->TryGetNumberField(TEXT("DayWins"),Some)) DaysWon = FMath::Max(Some,0);
	RecallShows(*Data); RecallTour(*Data);
	Shelved.Load(Found)->TryGetStringField(TEXT("Game"),Kept);
	// Whoever has played before knows them all. Tests want them all as well.
	bool bPlayed = FSafeFile::IsTest();
	for (const auto& Row : Farthest) for (const int W : Row) bPlayed |= W > 0;
	Crew = bPlayed ? int(Tide::Kinds) : 1;
	if (Data->TryGetNumberField(TEXT("Crew"),Some)) Crew = FMath::Clamp(Some,1,int(Tide::Kinds));
}

void FTideBoard::Save()
{
	Brought.Reset();
	if (bPretend) { Newest = -1; bOpened = false; bSaved = true; return; }
	if (Drawn()) { Newest = -1; bOpened = false; bSaved = true; if (Maker && Game.State == Tide::Phase::Won) Maker->Won(); return; }
	const bool bWon = Game.State == Tide::Phase::Won;
	if (Event.On()) { SaveShow(); return; }
	FillBag(bWon && !Game.Play && Day < 0 && Best[Island][Level] == 0);
	Newest = -1;
	if (bWon && Day >= 0) WinDay();
	if (bWon && !Shared() && !Game.Play && Level >= 2 && !Taken() && !Improved()) Barefoot::Win("TowerDefense",FName(*FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name)).Replace(TEXT(" "),TEXT(""))));
	if (Game.Play)
	{
		// A game with a special rule earns its medal. Stars are for the usual game.
		bOpened = false; bSaved = true;
		if (bWon && !(Medals[Island] & (1u << Game.Play))) { Medals[Island] |= 1u << Game.Play; Write(); }
		return;
	}
	const int Stars = StarsNow();
	bNewScore = Game.Score() > HighScore[Island];
	HighScore[Island] = FMath::Max(HighScore[Island],Game.Score());
	if (!bNewScore && Best[Island][Level] >= Stars && Farthest[Island][Level] >= Game.Wave && bSaved) return;
	const int Before = Wins();
	const unsigned Had = Tide::Earned(AllStars());
	Best[Island][Level] = FMath::Max(Best[Island][Level],Stars);
	Farthest[Island][Level] = FMath::Max(Farthest[Island][Level],Game.Wave);
	for (int I = 0; I < Tide::Souvenirs; ++I) if ((Tide::Earned(AllStars()) & ~Had) >> I & 1) Newest = I;
	bOpened = false;
	for (const Tide::Island& I : Tide::Islands) bOpened |= I.Opens > Before && I.Opens <= Wins();
	Write();
}

void FTideBoard::Write()
{
	const TSharedRef<FJsonObject> Data = MakeShared<FJsonObject>();
	Data->SetNumberField(TEXT("Met"),double(Met));
	Data->SetNumberField(TEXT("Crew"),Crew);
	Data->SetNumberField(TEXT("Shop"),double(Shop));
	Data->SetNumberField(TEXT("Learned"),Learned);
	Data->SetStringField(TEXT("Beaten"),Tolls());
	if (Solved.Num()) { FString Line; for (const uint8 N : Solved) Line += FString::FromInt(N); Data->SetStringField(TEXT("Puzzles"),Line); }
	Data->SetNumberField(TEXT("Glued"),double(Glued));
	if (Crowned) Data->SetNumberField(TEXT("Crowned"),double(Crowned));
	if (Gifted) Data->SetNumberField(TEXT("Gifted"),Gifted);
	for (int I = 0; I < Tide::Helpers; ++I) if (Bag[I]) Data->SetNumberField(FString::Printf(TEXT("Bag%d"),I),Bag[I]);
	for (int I = 0; I < Tide::Maps; ++I) if (JobsDone[I]) Data->SetNumberField(ScoreKey(I,0,TEXT("jobs")),double(JobsDone[I]));
	Data->SetNumberField(TEXT("Driver"),Driver);
	Data->SetBoolField(TEXT("Drove"),bDrove);
	if (bGnorman) Data->SetBoolField(TEXT("Gnorman"),true);
	if (DaysWon) { Data->SetNumberField(TEXT("DayLast"),LastDay); Data->SetNumberField(TEXT("DayRow"),Streak); Data->SetNumberField(TEXT("DayLongest"),Longest); Data->SetNumberField(TEXT("DayWins"),DaysWon); }
	for (int I = 0; I < Tide::Maps; ++I) for (int K = 0; K < Tide::CoursesEach; ++K) if (Fastest[I][K]) { Data->SetNumberField(ScoreKey(I,K,TEXT("race")),Fastest[I][K]); Data->SetNumberField(ScoreKey(I,K,TEXT("raced")),Shiny[I][K]); }
	for (int I = 0; I < Tide::Maps; ++I) if (HighScore[I]) Data->SetNumberField(ScoreKey(I,0,TEXT("endless")),double(HighScore[I]));
	for (int I = 0; I < Tide::Maps; ++I) if (Medals[I]) Data->SetNumberField(ScoreKey(I,0,TEXT("medals")),double(Medals[I]));
	for (int I = 0; I < Tide::Maps; ++I)
		for (int D = 0; D < Tide::Levels; ++D)
		{
			if (Best[I][D]) Data->SetNumberField(ScoreKey(I,D),Best[I][D]);
			if (Farthest[I][D]) Data->SetNumberField(ScoreKey(I,D,TEXT("wave")),Farthest[I][D]);
		}
	NoteShows(*Data); NoteTour(*Data);
	bSaved = Scores.Save(Data);
	bTolled = false;
	FModeTrophies::Saved();
}

void FTideBoard::Keep()
{
	// Only between waves: whoever comes back starts the wave they left.
	if (bSetup || Friends || Riddle >= 0 || Game.State != Tide::Phase::Ready || (!Game.Wave && Bare())) return;
	Kept = FString::Printf(TEXT("%s%s|%d|%d|%d|%d|%d|%d|%d|%d|%d"),Drawn() ? TEXT("*") : TEXT(""),*FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name)).Replace(TEXT("|"),TEXT("")).Replace(TEXT("#"),TEXT("")),Level,Game.Wave,Game.Life,Game.Coins,Game.Popped,Game.Charge,Game.Endless ? 1 : 0,Game.Play,int(Seed));
	for (const Tide::Structure& T : Game.Towers)
		Kept += FString::Printf(TEXT("|%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%lld,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d"),T.Type,T.A,T.B,int(T.Pos.X),int(T.Pos.Y),T.Paid,T.Merge,T.Mate.Type,T.Mate.A,T.Mate.B,int(T.Prefer),T.Kills,(long long)(T.Dealt),T.Star,T.Role,T.Level,T.Learned,int(T.Under),T.Goal[0],T.Goal[1],T.bLegend ? 1 : 0,T.Talent[0],T.Talent[1],T.Talent[2]);
	// Last the day it belongs to, the souvenirs and whether the life ring is gone.
	const bool bSits = Game.Gnome.Is == Tide::Angler::Sitting;
	Kept += FString::Printf(TEXT("|%d,%d,%d,%d,%d,%d,%d,%d,%d"),Day,int(Gifts),Game.Spent ? 1 : 0,bHelped ? 1 : 0,int(Game.Taken),bSits ? int(Game.Gnome.Pos.X) : -1,int(Game.Gnome.Pos.Y),Game.Gnome.Again,int(Game.Legends));
	// And what the jobs count.
	const Tide::Ledger& L = Game.Book;
	Kept += FString::Printf(TEXT("|%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%u,%d"),L.Leaked,L.Most,L.Seas,L.Tallest,L.Rammed,L.Toppled,L.Crates,L.Merged,L.Richest,L.Bosses,L.Used,int(L.Clock));
	KeepMore();
	const TSharedRef<FJsonObject> Data = MakeShared<FJsonObject>();
	Data->SetStringField(TEXT("Game"),Kept);
	(bTouring ? Camp : Shelved).Save(Data);
	bKeptMine = true;
	NoteTolls();
}

void FTideBoard::NoteTolls() { if (bTolled && !bPretend) Write(); }

// Everything newer has a name, so that nobody counts on a place in the line: "#bag=3,0". A value may hold anything but # and |.
void FTideBoard::Also(const TCHAR* Key, const FString& Value) { Kept += FString::Printf(TEXT("#%s=%s"),Key,*Value); }

FString FTideBoard::Also(const TCHAR* Key) const
{
	TArray<FString> Bits;
	Kept.ParseIntoArray(Bits,TEXT("#"));
	const FString Head = FString(Key) + TEXT("=");
	for (int I = 1; I < Bits.Num(); ++I) if (Bits[I].StartsWith(Head)) return Bits[I].RightChop(Head.Len());
	return FString();
}

/** What other files want to find again in a game that waits. One line each, and its twin in ResumeMore. */
void FTideBoard::KeepMore()
{
	// The race of this break: the tries that are left, the course, the medal, and what it has won for the next wave.
	if (const Tide::Derby& R = Game.Race; R.Lit() || R.Much) Also(TEXT("race"),FString::Printf(TEXT("%d,%d,%d,%d,%d"),R.Left,R.Which,int(R.Best),int(R.Power),R.Much));
	if (Drawn()) Also(TEXT("island"),FString(UTF8_TO_TCHAR(Tide::WriteCode(Tide::Installed()).c_str())));
	if (Event.On()) Also(TEXT("show"),KeepShow());
	if (bPlayful) Also(TEXT("free"),TEXT("1"));
	if (bBare) Also(TEXT("bare"),TEXT("1"));
	if (Game.Helped || Game.Bags) Also(TEXT("bag"),FString::Printf(TEXT("%d,%d"),Game.Helped,Game.Bags));
	if (bTouring) Also(TEXT("journey"),UTF8_TO_TCHAR(Tour.Write().c_str()));
	if (Game.Tanks() > 1) Also(TEXT("tanks"),FString::Printf(TEXT("%.1f,%d"),Game.Odd.Tilt,Game.Odd.Next));
	if (Game.Odd.Angle > 0 || Game.Odd.Owes > 0 || Game.Odd.Tidy || Game.Odd.Broken) Also(TEXT("odd"),FString::Printf(TEXT("%.4f,%.4f,%u,%d"),Game.Odd.Angle,Game.Odd.Owes,Game.Odd.Tidy,Game.Odd.Broken));
	KeepCurses();
}

void FTideBoard::ResumeMore()
{
	TArray<FString> Gates;
	Also(TEXT("race")).ParseIntoArray(Gates,TEXT(","));
	if (Gates.Num() == 5)
	{
		Game.Kindle(true); // the same prizes as before, they come from the game's own luck
		Tide::Derby& R = Game.Race;
		R.Which = FMath::Clamp(FCString::Atoi(*Gates[1]),-1,Tide::CoursesEach-1);
		R.Left = R.Lit() ? FMath::Clamp(FCString::Atoi(*Gates[0]),0,Tide::Derby::Tries) : 0;
		R.Best = Tide::Medal(FMath::Clamp(FCString::Atoi(*Gates[2]),0,3));
		R.Power = Tide::Spoils(FMath::Clamp(FCString::Atoi(*Gates[3]),0,int(Tide::Spoils::Count)));
		R.Much = FMath::Clamp(FCString::Atoi(*Gates[4]),0,3);
		if (const auto& All = Tide::CoursesOn(Game.Map); R.Which >= 0 && R.Which < int(All.size())) R.Track = All[R.Which];
	}
	ResumeShow(Also(TEXT("show")));
	bPlayful = bPretend = Also(TEXT("free")).Len() > 0;
	bBare = Also(TEXT("bare")).Len() > 0;
	TArray<FString> Sand;
	Also(TEXT("bag")).ParseIntoArray(Sand,TEXT(","));
	if (Sand.Num() == 2) { Game.Helped = FMath::Clamp(FCString::Atoi(*Sand[0]),0,Tide::MostHelp); Game.Bags = FMath::Clamp(FCString::Atoi(*Sand[1]),0,Tide::Sandbags); }
	TArray<FString> Turn;
	Also(TEXT("odd")).ParseIntoArray(Turn,TEXT(","));
	if (Turn.Num() == 4) { Game.Odd.Tidy = unsigned(FCString::Atoi(*Turn[2])) & 255u; Game.Odd.Broken = FMath::Clamp(FCString::Atoi(*Turn[3]),0,8); Game.Odd.Angle = FMath::Clamp(FCString::Atof(*Turn[0]),0.f,7.f); Game.Odd.Owes = FMath::Clamp(FCString::Atof(*Turn[1]),0.f,14.f); }
	TArray<FString> Two;
	Also(TEXT("tanks")).ParseIntoArray(Two,TEXT(","));
	if (Two.Num() == 2) { Game.Odd.Tilt = FMath::Clamp(FCString::Atof(*Two[0]),-float(Game.Life),float(Game.Life)); Game.Odd.Next = FCString::Atoi(*Two[1]) & 1; }
	Game.Odd.Had = Game.Life;
	Game.Odd.bTrust = false;
	ResumeCurses();
}

void FTideBoard::Forget()
{
	if (Kept.IsEmpty() || Riddle >= 0) return;
	Kept.Reset();
	(bTouring ? Camp : Shelved).Save(MakeShared<FJsonObject>());
}

FString FTideBoard::Waiting() const
{
	TArray<FString> Bits;
	Kept.ParseIntoArray(Bits,TEXT("|"));
	return Bits.Num() < 10 ? FString() : FString::Printf(TEXT("%s, wave %d"),*(Also(TEXT("show")).IsEmpty() ? Bits[0].Replace(TEXT("*"),TEXT("")) : TicketOf(Also(TEXT("show"))).Giant() ? FString(TEXT("Boss of the week")) : FString(TEXT("Time trial"))),FCString::Atoi(*Bits[2])+1);
}

FString FTideBoard::DayWaits() const
{
	const int Now = Today();
	return FirstTime() || Beaten(Now) ? FString() : FString(UTF8_TO_TCHAR(Tide::Islands[Tide::Daily(Now).Map].Name));
}

bool FTideBoard::Resume()
{
	TArray<FString> Bits;
	const int Named = Kept.Find(TEXT("#"));
	(Named == INDEX_NONE ? Kept : Kept.Left(Named)).ParseIntoArray(Bits,TEXT("|"));
	if (Bits.Num() < 10) return false;
	int Which = -1;
	for (int I = 0; I < Tide::Maps; ++I) if (Bits[0] == UTF8_TO_TCHAR(Tide::Islands[I].Name)) Which = I;
	// An island somebody drew comes along as its code, and a code is checked like any other.
	if (Tide::Draft Own; Bits[0].StartsWith(TEXT("*")) && Tide::ReadCode(TCHAR_TO_UTF8(*Also(TEXT("island"))),Own) == Tide::Reading::Good) { if (!(Own == Tide::Installed()) || !Tide::Drawings) Tide::Install(Own); Which = Tide::Homemade; }
	if (Which < 0) { Forget(); return false; }
	const auto N = [&Bits](int I) { return FCString::Atoi(*Bits[I]); };
	TArray<FString> Extra;
	TArray<FString> Count;
	Bits.Last().ParseIntoArray(Count,TEXT(","));
	if (Count.Num() == 12 && Bits.Num() > 10) Bits.Pop();
	Bits.Last().ParseIntoArray(Extra,TEXT(","));
	const bool bExtra = Extra.Num() == 9;
	Day = bExtra ? FCString::Atoi(*Extra[0]) : -1;
	Ticket = TicketOf(Also(TEXT("show")));
	// It goes on as it began, whatever the switch says now: Begin packs the souvenirs and the workshop.
	const TGuardValue<bool> Shoes(Barefoot::bOn,Also(TEXT("bare")).Len() > 0);
	Begin(Which,FMath::Clamp(N(1),0,Tide::Levels-1),FMath::Clamp(N(8),0,Tide::Twisted-1),unsigned(N(9)),bExtra ? FCString::Atoi(*Extra[1]) : 0);
	bKeptMine = true;
	Game.Odd.bTrust = true; // whoever stood there may stand there again, until ResumeMore
	bHelped = bExtra && FCString::Atoi(*Extra[3]) != 0;
	Game.Spent = bExtra && FCString::Atoi(*Extra[2]) != 0;
	Game.Taken = bExtra ? unsigned(FCString::Atoi(*Extra[4])) & ((1u << Tide::Prizes)-1) : 0;
	if (Game.Won(Tide::Prize::Lives)) Game.Full += 6;
	// Two that merged need more room than one, so they become one only when everybody has their place.
	TArray<TPair<int, Tide::Arm>> Pairs;
	TArray<int> Merges;
	for (int I = 10; I < Bits.Num(); ++I)
	{
		TArray<FString> Of;
		Bits[I].ParseIntoArray(Of,TEXT(","));
		if (Of.Num() < 13) continue;
		const auto K = [&Of](int J) { return FCString::Atoi(*Of[J]); };
		if (Of.Num() >= 17 && K(13) >= 0 && K(13) < Tide::Heroes)
		{
			Game.Coins = 100000;
			// The car may stand on the beach, where nobody begins.
			const Tide::Point Spot{ float(K(3)), float(K(4)) };
			int H = Game.Hire(K(13),Spot);
			if (H < 0) H = Game.Hire(K(13),Game.Door());
			if (H >= 0)
			{
				Tide::Structure& T = Game.Towers[H];
				if (Game.Rolls(Spot)) T.Pos = T.Goto = Spot;
				T.Role = FMath::Clamp(K(14),0,Tide::Heroes-1); T.Level = FMath::Clamp(K(15),1,Tide::TopLevel); T.Learned = K(16); if (Of.Num() > 17) T.Under = unsigned(K(17)); T.Kills = K(11); T.Dealt = double(FCString::Atoi64(*Of[12]));
				if (Of.Num() > 23) for (int Tier = 0; Tier < Tide::TalentTiers; ++Tier) Game.PickTalent(Tier,K(21+Tier));
			}
			continue;
		}
		if (K(0) < 0 || K(0) >= Tide::Kinds || K(6) >= Tide::Merges || K(7) >= Tide::Kinds) continue;
		Game.Coins = 100000;
		const int At = Game.Build(K(0),{ float(K(3)), float(K(4)) });
		if (At < 0) continue;
		Tide::Structure& T = Game.Towers[At];
		const auto Step = [](int V) { return FMath::Clamp(V,0,Tide::Steps); };
		T.A = Step(K(1)); T.B = Step(K(2)); T.Paid = K(5);
		if (K(6) >= 0 && K(7) >= 0) { Tide::Arm Mate; Mate.Type = K(7); Mate.A = Step(K(8)); Mate.B = Step(K(9)); Pairs.Add({ At, Mate }); Merges.Add(K(6)); }
		if (Of.Num() > 17) T.Under = unsigned(K(17));
		if (Of.Num() > 19) { T.Goal[0] = Step(K(18)); T.Goal[1] = Step(K(19)); }
		T.bLegend = Of.Num() > 20 && K(20) != 0;
		T.Prefer = Tide::Aim(FMath::Clamp(K(10),0,3)); T.Kills = K(11); T.Dealt = double(FCString::Atoi64(*Of[12]));
	}
	for (int I = 0; I < Pairs.Num(); ++I) { Tide::Structure& T = Game.Towers[Pairs[I].Key]; T.Merge = Merges[I]; T.Mate = Pairs[I].Value; }
	Game.Legends = bExtra ? unsigned(FCString::Atoi(*Extra[8])) & ((1u << Tide::Kinds)-1) : 0;
	if (bExtra && FCString::Atoi(*Extra[5]) >= 0 && Game.Seat({ float(FCString::Atoi(*Extra[5])), float(FCString::Atoi(*Extra[6])) })) Game.Gnome.Again = FCString::Atoi(*Extra[7]);
	Game.Wave = FMath::Max(N(2),0); Game.Life = FMath::Clamp(N(3),1,Game.Full); Game.Coins = N(4); Game.Popped = N(5); Game.Charge = N(6); Game.Endless = N(7) != 0;
	Game.Effects.clear();
	if (Count.Num() == 12)
	{
		const auto L = [&Count](int I) { return FCString::Atoi(*Count[I]); };
		Game.Book = { L(0),L(1),L(2),L(3),L(4),L(5),L(6),L(7),L(8),L(9),unsigned(FCString::Atoi64(*Count[10])),float(L(11)) };
	}
	ResumeMore(); ResumeTour(N(3));
	Game.Support(); // coupons and sight of the towers that came back
	Game.Deal(); // left while choosing
	return true;
}

void FTideBoard::Seen()
{
	if (Card >= 0 && !(Met & (1u << Card))) { Met |= 1u << Card; Write(); }
	Card = -1;
}

void FTideBoard::Introduce(float Dt)
{
	// A card about everybody new, one after another.
	if (Card >= 0 && Toast <= 0 && Tool < 0 && (CardLeft -= Dt) <= 0) Seen();
	if (Card >= 0) return;
	for (const auto& Some : Game.Next().Coming) if (!(Met & (1u << Some.Type))) { Card = Some.Type; CardLeft = 7; return; }
}

void FTideBoard::Unleash(SMenuScreens& M, int Index, int Slot)
{
	if (Index < 0) for (int I = 0; I < int(Game.Towers.size()) && Index < 0; ++I) if (!IsTheirs(Game.Towers[I]) && Game.Ability(I) && Game.Towers[I].Ready <= 0 && Game.Towers[I].Asleep <= 0) Index = I;
	if (Index < 0) if (const int H = Own(); H >= 0 && Game.Ability(H,1) && Game.Towers[H].Again <= 0) { Index = H; Slot = 1; }
	const Tide::Rung* R = Game.Ability(Index,Slot);
	if (!R || IsTheirs(Game.Towers[Index])) { Refuse(TEXT("No ability is ready")); return; }
	if (Do(Tide::Order::Use,Slot,Game.Towers[Index].Star >= 0,Game.Towers[Index].Pos) < 0) { Tell(Game.State != Tide::Phase::Running ? TEXT("Save it for the wave") : (Slot ? Game.Towers[Index].Again : Game.Towers[Index].Ready) <= 0 && Game.Towers[Index].Asleep <= 0 ? TEXT("Nobody to hit yet") : TEXT("Not ready yet")); M.Sound(TEXT("ui_denied"),2); return; }
	const Tide::Structure& Who = Game.Towers[Index];
	const int At = int(R - &Tide::Rungs[0][0][0]) / Tide::Steps;
	if (Who.Star >= 0) FTideSound::HeroAbility(M,Who,Slot); else FTideSound::Ability(M,At);
	Tell(UTF8_TO_TCHAR(R->Name));
}

void FTideBoard::Score(float (&Want)[Parts]) const
{
	for (float& W : Want) W = 0;
	if (bSetup || Game.Finished()) return;
	if (Game.State == Tide::Phase::Ready || bPaused) { Want[0] = 1; return; }
	bool bBoss = false;
	for (const auto& U : Game.Pack) bBoss |= U.Boss();
	const float From[] = { 0, .06f, .2f, .5f };
	for (int I = 0; I < 4; ++I) Want[I+1] = Heat >= From[I] || (bBoss && I < 3) ? 1.f : 0.f;
	Want[5] = bBoss ? 1.f : 0.f;
}

void FTideBoard::Mix(float Dt)
{
	// Full of riders, or riders close to the tank: then it gets wild. It cools down slowly, so the parts don't come and go.
	float Now = 0;
	for (const auto& U : Game.Pack) Now += (U.Boss() ? .2f : .022f) * (1 + 1.5f*FMath::Max(0.f,U.Along/FMath::Max(Game.Roads[U.Way].Length,1.f)-.6f));
	Heat = Now > Heat ? FMath::Min(Now,Heat+Dt*.5f) : FMath::Max(Now,Heat-Dt*.05f);
	float Want[Parts];
	Score(Want);
	for (int I = 0; I < Parts; ++I) Mixed[I] = FMath::FInterpConstantTo(Mixed[I],Want[I],Dt,I ? 1.3f : .9f);
	Band();
}

void FTideBoard::LetGo(SMenuScreens& M)
{
	if (bSetup && View == EView::Maker && Maker) { Maker->LetGo(M); return; }
	const bool bFar = Grabbed.X >= 0 && FVector2f::Distance(Grabbed,M.MouseAt) > 60;
	Grabbed = FVector2f(-1,-1);
	if (!bFar || Tool < 0 || bSetup || Game.Finished()) return;
	PointAt(M);
	if (Cursor.X > 35 && Cursor.X < 1445 && Cursor.Y > 113 && Cursor.Y < 961) Place(M);
}

void FTideBoard::SaveUp(SMenuScreens& M)
{
	if (!Game.Valid(Selected) || Game.Towers[Selected].Star >= 0) return;
	Tide::Structure& T = Game.Towers[Selected];
	int Path = T.Goal[1] > T.Goal[0] ? 1 : T.Goal[0] ? 0 : T.Lead();
	if (!T.Next(Path).Price) Path = 1 - Path;
	const int Step = FMath::Max(T.Goal[Path],T.Next(Path).Tier) + 1;
	if (!T.Next(Path).Price || Do(Tide::Order::Plan,Path,Step,T.Pos) < 0) return;
	if (T.Goal[Path]) Tell(FString::Printf(TEXT("Saves up for step %d"),T.Goal[Path])); else Tell(TEXT("No longer saving up"));
	M.Sound(TEXT("ui_click"),3); Keep();
}

void FTideBoard::Aim()
{
	if (Game.Valid(Selected) && !IsTheirs(Game.Towers[Selected])) Do(Tide::Order::Aim,(int(Game.Towers[Selected].Prefer)+1)%4,Game.Towers[Selected].Star >= 0,Game.Towers[Selected].Pos);
}

int FTideBoard::Wins() const
{
	int N = 0;
	for (const auto& Row : Best) N += Row[0] || Row[1] || Row[2];
	return N;
}

int FTideBoard::Following() const
{
	if (Friends && Game.State == Tide::Phase::Won) { for (int I = 1; I < Tide::Maps; ++I) if (Unlocked((Island+I)%Tide::Maps)) return (Island+I)%Tide::Maps; return -1; } // nothing counts, so simply the next one
	if (Shared() || Game.State != Tide::Phase::Won) return -1;
	for (int I = 1; I < Tide::Maps; ++I)
	{
		const int To = (Island + I) % Tide::Maps;
		if (Unlocked(To) && !Best[To][Level] && (Level < 3 || Dares(To,Level))) return To;
	}
	return -1;
}
bool FTideBoard::Unlocked(int Which) const { return bAll || Wins() >= Tide::Islands[Which].Opens; }

void FTideBoard::GoOn(SMenuScreens& M)
{
	if (Do(Tide::Order::Endless) < 0) return;
	Delay = 2.8f; M.Sound(TEXT("ui_click"),3);
	Tell(TEXT("Now it never ends"));
}

void FTideBoard::TryAgain(SMenuScreens& M)
{
	Kept = Lost;
	if (!Resume()) return;
	bHelped = true;
	// With a little air, or the same wave would only end the same way.
	Game.Life = FMath::Max(Game.Life,FMath::Min(10,Game.Full));
	Keep();
	M.Sound(TEXT("ui_click"),3);
	Tell(TEXT("Change something this time"));
}

void FTideBoard::Listen(SMenuScreens& M, float Seconds)
{
	if ((BowledFor -= Seconds) <= 0 && Bowled) { if (Bowled >= 5) { Tell(FString::Printf(TEXT("%s%d in one go!"),Bowled >= 12 ? TEXT("Strike!   ") : TEXT(""),Bowled)); Play(M,TEXT("strike_sign"),4,.6f*Loud); } Bowled = 0; }
	Breaking();
	// A legend is heard when it does its trick, but not every time.
	for (const Tide::Structure& T : Game.Towers) if (T.bLegend)
	{
		FVector2f& Had = Acts.FindOrAdd(T.Id,FVector2f::ZeroVector); // what was left until its trick, and how long it stays quiet
		Had.Y -= Seconds;
		if (T.Special > Had.X + 1.f && Had.Y <= 0 && FTideSound::Legend(M,T.Type)) Had.Y = FTideSound::Again;
		Had.X = T.Special;
	}
	for (Tide::Effect& E : Game.Effects)
	{
		if (E.bHeard) continue;
		E.bHeard = true;
		if (!Friends) Note(E);
		if (E.What == Tide::Cue::Ram && E.Type >= 0) { ++Bowled; BowledFor = .9f; }
		else if (E.What == Tide::Cue::Parcel) { if (!bUnpacked) Tell(bWheel ? TEXT("A crate fell from the sky. Go and get it!") : TEXT("A crate! Click it, and your driver gets it")); }
		else if (E.What == Tide::Cue::Opened)
		{
			bUnpacked = true;
			Tell(E.Type == int(Tide::Treat::Coins) ? FString::Printf(TEXT("In the crate: %d XP"),int(E.Size)) : E.Type == int(Tide::Treat::Hurry) ? FString::Printf(TEXT("In the crate: every tower is twice as fast for %d seconds"),int(E.Size)) : FString::Printf(TEXT("In the crate: +%d for the Backwash"),int(E.Size)));
		}
		else if (E.What == Tide::Cue::Cheered)
		{
			Play(M,TEXT("xp_large"),3,.7f*FTideSound::Alerts); if (E.Type >= 3) Play(M,TEXT("surfer_voice_cheer"),6,.5f*FTideSound::Alerts);
			Tell(E.Type > 1 ? FString::Printf(TEXT("%d rings in a row! Towers here hurry for %.0f seconds"),E.Type,FMath::CeilToFloat(E.Size)) : FString(TEXT("The towers here hurry now. Get the next ring too!")));
		}
		else if (E.What == Tide::Cue::Leak && E.Type >= 0 && E.Type < Tide::Riders) Leaks[E.Type] += int(E.Size);
		FTideSound::Hear(*this,M,E);
	}
}

void FTideBoard::Fetch() const
{
	Sign::PictureStart(TEXT("tank-face-calm"));
	if (const int H = Own(); H >= 0) Sign::PictureStart(TideArt::ArtOf(Game.Towers[H]));
	for (int I = 0; I < Tide::Kinds; ++I) if (Open(I) || Tide::Arrives[FMath::Min(Crew,int(Tide::Kinds)-1)] == I) Sign::PictureStart(TideArt::Art(I));
	for (int Number = 1; Number <= 3; ++Number) for (const auto& G : Tide::WaveAt(Number,Game.Map).Coming) Sign::PictureStart(TideArt::RiderArt(G.Type));
	if (const int Big = Game.Ahead()) { const auto& Then = Tide::WaveAt(Big,Game.Map); Sign::PictureStart(TideArt::RiderArt(Then.Boss >= 0 ? Then.Boss : Then.Lead)); }
}

void FTideBoard::Begin(int Which, int Difficulty, int Rule, unsigned Luck, int Carry)
{
	if (bTouring && !bNextStop) StepOff();
	bTouring = bNextStop; bNextStop = bFinishNow = false;
	// An event is only for the game that was started for it.
	Event = MoveTemp(Ticket); Ticket = Tide::Contest(); EventNews.Reset();
	Seed = Luck ? Luck : unsigned(FMath::RandRange(1,1000000));
	// An island somebody drew is the same for everybody: its own level, and no souvenirs or workshop.
	if (Which == Tide::Homemade && !Maker) Maker = MakeShared<FTideMaker>(*this);
	if (Which == Tide::Homemade) { Difficulty = Tide::Installed().Get(Tide::Dial::Hard); Carry = 0; Day = -1; }
	Island = Which; Level = Difficulty; ++Games;
	Gifts = Carry >= 0 ? unsigned(Carry) : Shared() ? 0u : Tide::Earned(AllStars());
	View = EView::Islands; Ringed = 0; Newest = -1; Riddle = -1;
	bBare = Barefoot::bOn && !Shared();
	Game.Tune = Settings; Game.Tune.Gifts = Taken(); Game.Tune.Shop = Improved();
	bUnpacked = false; bJobs = bBag = false; Brought.Reset(); NewJobs = 0; JobFor = 0; ShellsBefore = ShellsEarned();
	Guest = Fallen = -1; Newcomer = Greeted = 0; Entering = Falling = 0;
	if (bTouring) Tour.Begin(Game);
	else
	{
		Game.Begin(Which,Difficulty,Rule,Seed);
		Game.Enter(Event);
		Hide();
		Game.Hire(Event.Driver >= 0 ? Event.Driver : Known(Driver) ? Driver : 0,Game.Door());
	}
	Fetch();
	Bowled = 0; BowledFor = Spoke = 0; Greets = Game.Towers.empty() ? -1 : Game.Towers[0].Star;
	bKeptMine = false; // what is still on the shelf is another game
	Lost.Reset(); bHelped = bPretend = bPlayful = false; Undone.Reset(); Began.Reset(); Tally = FreshFor = 0; Fresh = -1; CardOf = 0;
	FMemory::Memzero(Leaks);
	Plants.Reset();
	for (int J = 0; J < 900 && Plants.Num() < 13; ++J)
	{
		const FVector2f C(90 + J*379%1300, 165 + J*211%790);
		const float In = Tide::Inland(Which,{C.X,C.Y});
		bool bFree = In > 14 && In < 44 && Game.From({C.X,C.Y}) > 92 && !Game.NearTank({C.X,C.Y},130);
		for (const Tide::Pool& W : Tide::Islands[Which].Pools) bFree &= Tide::Distance({C.X,C.Y},W.At) > W.Radius+40;
		for (const FVector2f& O : Plants) bFree &= FVector2f::Distance(O,C) > 95;
		if (bFree) Plants.Add(C);
	}
	bCourses = bPutBack = false; RaceHeard = -1; RaceOver = 0;
	// Finding the courses takes a blink, and here nobody notices. Best times on a drawn island would be from another drawing.
	if (Game.Races()) Tide::CoursesOn(Which);
	if (Which == Tide::Homemade) for (int K = 0; K < Tide::CoursesEach; ++K) Fastest[Which][K] = Shiny[Which][K] = 0;
	bSetup = bMerge = bPaused = bRules = bWheel = false; Pressed.Reset();
	Speed = 1; Tool = Selected = -1; Page = 0;
	Toast = Delay = 0;
	Cursor = { 544, 348 };
	Card = -1;
}

/** What is heard while the camera is with the tank: fireworks and a song, or the surfers' party. */
void FTideBoard::Cheer(SMenuScreens& M, float From, float To)
{
	const auto Now = [From,To](float At) { return From < At && To >= At; };
	if (Game.State == Tide::Phase::Won)
	{
		if (Now(-4.f)) Play(M,TEXT("music_tide_win"),1,.8f*Tunes);
		for (int I = 0; I < 7; ++I) if (Now(-3.4f+I*.42f)) Play(M,TEXT("decoy_fireworks"),4,.55f*Loud);
		if (Now(-3.3f)) Play(M,TEXT("race_crowd_cheer"),3,.6f*Loud);
		if (Game.Fair.Trial() && Now(-.8f)) if (const int Medal = int(Tide::MedalFor(Game.Fair,Game.TrialTime())); Medal > 0) M.Sound(TEXT("tide_medal"),3,Medal);
		if (const int H = Own(); H >= 0 && Now(-2.4f)) FTideSound::Say(M,Game.Towers[H].Star,TEXT("win"));
	}
	else
	{
		for (int I = 0; I < 4; ++I) if (Now(-3.4f+I*.55f)) Play(M,TEXT("surfer_voice_cheer"),6,.6f*Loud);
		if (Now(-1.6f)) Play(M,TEXT("music_tide_lose"),1,.8f*Tunes);
		if (const int H = Own(); H >= 0 && Now(-.6f)) FTideSound::Say(M,Game.Towers[H].Star,TEXT("lose"));
	}
}

void FTideBoard::Update(SMenuScreens& M, float Dt)
{
	if (Friends) Meanwhile(M,Dt);
	FTideSound::Follow(*this,M,Dt);
	Mix(Dt);
	if (const int What = Wanted; What) { Wanted = 0; StartShow(M,What == 3 ? Tide::TrialOn(ThisTrial()) : Tide::GiantOn(ThisWeek(),What == 2)); }
	if (bSetup && bTouring) { StepOff(); View = EView::Journey; M.PageAt = M.Now; M.Spots.Focus(Tour.Over() ? "TourAgain" : "TourGo"); }
	if (bSetup) { if (View == EView::Maker && Maker) Maker->Update(M,Dt); return; }
	// Alone everything stands while F1 is open. A friend would have to wait.
	if (M.Owner.IsValid() && !Friends)
		if (const UTunePanel* F1 = M.Owner->GetGameInstance()->GetSubsystem<UTunePanel>(); F1 && F1->IsOpen()) return;
	if (!Friends) { Game.Tune = Settings; Game.Tune.Gifts = Taken(); Game.Tune.Shop = Improved(); }
	if (Riddle >= 0) Game.Tune = Tide::Rules(); // the same for everybody
	if (bPlayful) { Game.Tune.Invincible = true; Game.Coins = 99999; }
	if (Greets >= 0) { FTideSound::Say(M,Greets,TEXT("start")); Greets = -1; Spoke = 5; }
	if (!Friends) { CheckJobs(M); Learn(Dt); }
	JobFor -= Dt;
	Spoke -= Dt; if ((Entering <= 0 && Falling <= 0) || !Below()) Toast -= Dt; Ringed -= Dt; Tally -= Dt; FreshFor -= Dt;
	if (Riddle >= 0 && Game.State == Tide::Phase::Lost && Ended > 1.8f) { PlanPuzzle(); return; }
	// In the real world the last one falls before the page comes, so it begins below zero.
	const float Before = Ended;
	Ended = Game.Finished() ? Ended + Dt : Eye && !bThrough && Riddle < 0 ? -4.2f : 0.f;
	if (Game.Finished() && Ended < .5f) Cheer(M,Before,Ended);
	if (Game.Finished() && Ended >= 0 && Ended < Dt) M.Spots.Focus(Riddle >= 0 ? "NextPuzzle" : bTouring ? "TourOn" : Lost.Len() ? "Retry" : Following() >= 0 ? "Onward" : "Again"); // the page is there now
	Stick = M.Owner.IsValid() ? FVector2f(M.Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftX), -M.Owner->GetInputAnalogKeyState(EKeys::Gamepad_LeftY)) : FVector2f::ZeroVector;
	if (Stick.Size() > .2f && !Game.Finished() && !bWheel) Shift(Stick * Stick.Size() * 900.f * Dt);
	if (const EAsk Now = Asks(); Now == EAsk::Nothing || Now != Asked) { Dealt = 0; Asked = Now; }
	if (Asked == EAsk::Nothing) {}
	else if ((Dealt += Dt) <= Dt) { if (Asks() == EAsk::Bargain) Play(M,TEXT("tide_bargain"),4,.9f); else Play(M,TEXT("loot_open"),2,.8f); M.Spots.Focus("Prize1"); Selected = Tool = -1; bMerge = false; Pressed.Reset(); }
	if (bFinishNow) { bFinishNow = false; EndStop(M); }
	if (Game.Finished() || bPaused || (Asks() != EAsk::Nothing && !Friends)) return;
	Introduce(Dt);
	bool bSaves = false;
	if (!Friends) for (const auto& T : Game.Towers) bSaves |= T.Goal[0] || T.Goal[1];
	if (Tide::Match Old = bSaves ? Game : Tide::Match(); bSaves)
		if (const int Got = Game.Strive(); Got >= 0)
	{
		// Taking it back takes the goals back too, or it would be bought again at once.
		for (auto& T : Old.Towers) T.Goal[0] = T.Goal[1] = 0;
		FTideSound::Better(M,Old.Towers[Got],Game.Towers[Got]);
		Remember(Old); Keep();
	}
	const Tide::Phase Was = Game.State;
	const int Number = Game.Wave;
	const bool bSpent = Game.Spent;
	// At the wheel time runs as it is.
	const bool bRaces = Game.Race.Driving();
	const int Pace = bWheel || bRaces ? 1 : Speed;
	if (bWheel || bRaces) Drive(M,Dt);
	const double Pacing = Friends ? 1. : Slowed();
	const bool bTries = Game.Tries();
	const unsigned Picked_ = Game.Valid(Selected) ? Game.Towers[Selected].Id : 0;
	if (Friends) AdvanceTogether(Dt); else Game.Advance(double(Dt)*Pace*Pacing);
	// An ice floe takes its towers along, and then the others have another place in the list.
	if (Picked_ && (!Game.Valid(Selected) || Game.Towers[Selected].Id != Picked_))
	{
		Selected = -1;
		for (int I = 0; I < int(Game.Towers.size()); ++I) if (Game.Towers[I].Id == Picked_) Selected = I;
		if (Selected < 0) bMerge = false;
	}
	RaceStep(M,Dt);
	if (bPlayful && bTries && Game.State == Tide::Phase::Ready) --Game.Wave; // only surfers to try, so it is still the same wave
	Bosses(M,Dt); if (Event.On()) WatchShow(M);
	if (Game.Spent && !bSpent) { Ringed = 3.2f; Play(M,TEXT("lifeguard_rescue"),1,.9f); }
	Listen(M,float(Dt*Pace*Pacing));
	if (Riddle >= 0 && FollowPuzzle(M,Dt)) return;
	if (bTouring && Game.Finished()) { EndStop(M); return; }
	if (Game.Finished()) AtWheel(M,false);
	if (Game.State == Tide::Phase::Won)
	{
		if (!Friends) { Save(); NoteTolls(); if (bKeptMine) Forget(); } M.Sound(TEXT("unlock_new")); M.Spots.Focus(Following() >= 0 ? "Onward" : "Again");
	}
	else if (Game.State == Tide::Phase::Lost)
	{
		// The usual game may try the wave again. Special rules, the game of the day and an endless one are over.
		// Who loses before anything was kept leaves the other game on the shelf alone.
		Lost = !bKeptMine || Game.Endless || Game.Play || Shared() ? FString() : Kept;
		if (!Friends) { Save(); NoteTolls(); if (bKeptMine) Forget(); } Play(M,TEXT("tank_burst"),1,.8f); M.Spots.Focus(Lost.Len() ? "Retry" : "Again");
	}
	else if (Was == Tide::Phase::Running && Game.Wave != Number) Tell(FString::Printf(TEXT("Wave %d joins in!"),Game.Wave));
	else if (Was == Tide::Phase::Running && Game.State == Tide::Phase::Ready)
	{
		Delay = Game.Race.Waits() ? 5.f : 2.8f; // time to see that there is a race
		Tell(Game.Saved < 0 ? FString::Printf(TEXT("Wave %d clear!    The rent took %d XP"),Game.Wave,-Game.Saved) : FString::Printf(TEXT("Wave %d clear!    +%d XP"),Game.Wave,Game.Saved) + Split());
		Play(M,TEXT("tide_wave_done"),7,.9f*FTideSound::Alerts);
		Tally = 4; Meet();
		Keep();
	}
	else if (bAuto && !bCourses && !Game.Race.Driving() && RaceOver <= 0 && Game.State == Tide::Phase::Ready && Game.Wave > 0 && (Delay -= Dt) <= 0) Launch(M);
}

void FTideBoard::PointAt(SMenuScreens& M)
{
	if (bSetup && View == EView::Maker && Maker) { Maker->Moved(M); return; }
	bStick = false;
	Cursor = Eye ? Eye->Under(M.MouseAt) : Tide::Point{ M.MouseAt.X - (M.W-1920)*.5f, M.MouseAt.Y };
	if (Game.Gnome.Is == Tide::Angler::InHand) Game.Gnome.Pos = Cursor;
	if (!Eye || Tool >= 0 || Game.Gnome.Is == Tide::Angler::InHand) return;
	// Real towers are tall, and a mouse on one's head points at the ground far behind it. So the whole tower counts, and the one in front wins.
	// Where several overlap, another click takes the next one behind it, and after the last the one in front again.
	if (const int On = Labelled(M.MouseAt); On >= 0) { Cursor = Game.Towers[On].Pos; return; }
	constexpr float Head = 1500.f, Reach = 34.f;
	int Hit = -1, Behind = -1;
	bool bOnChosen = false;
	for (int I = 0; I < int(Game.Towers.size()); ++I)
	{
		const Tide::Point At = Game.Towers[I].Pos;
		const FVector2f A = Eye->Spot(At), B = Eye->Spot(At, Game.Towers[I].Star >= 0 ? Head*.3f : Head), Way = B - A;
		const float Along = FMath::Clamp(FVector2f::DotProduct(M.MouseAt - A, Way) / FMath::Max(Way.SizeSquared(), 1.f), 0.f, 1.f);
		if (FVector2f::Distance(M.MouseAt, A + Way * Along) >= Reach) continue;
		if (Hit < 0 || At.Y > Game.Towers[Hit].Pos.Y) Hit = I;
		if (I == Selected) bOnChosen = true;
		else if (Selected >= 0 && Selected < int(Game.Towers.size()) && At.Y <= Game.Towers[Selected].Pos.Y && (Behind < 0 || At.Y > Game.Towers[Behind].Pos.Y)) Behind = I;
	}
	if (bOnChosen && Behind >= 0) Hit = Behind;
	if (Hit >= 0) Cursor = Game.Towers[Hit].Pos;
}

void FTideBoard::Step(FVector2f D)
{
	// The menus turn the stick into single steps. Here it glides instead, in Update, and only arrow keys and the D-pad step.
	if (Stick.Size() < .45f && !bWheel) Shift(D * 32);
}

void FTideBoard::Shift(FVector2f By)
{
	bStick = true;
	Cursor.X = FMath::Clamp(Cursor.X+By.X,112.f,1376.f);
	Cursor.Y = FMath::Clamp(Cursor.Y+By.Y,165.f,928.f);
}

void FTideBoard::Pick(int Type)
{
	if (Game.Gnome.Is == Tide::Angler::InHand) Game.Gnome = Tide::Angler();
	if (Type >= Tide::Kinds)
	{
		if (Event.Driver >= 0) { Refuse(TEXT("This trial has a driver of its own")); return; }
		if (bTouring) { Refuse(TEXT("Your driver stays for the whole journey")); return; }
		if (!Known(Type-Tide::Kinds)) { Refuse(TEXT("Win on another island first")); return; }
		if (Game.Wave > 0) { Refuse(TEXT("You can change drivers before the first wave")); return; }
		// They swap seats right where the car stands.
		if (const int I = Do(Tide::Order::Hire,Type-Tide::Kinds); I >= 0)
		{
			Driver = Type-Tide::Kinds; Write();
			Tool = -1; bMerge = false; Selected = I;
			Greets = Driver;
		}
		else if (Friends) Refuse(TEXT("Your friend drives with them"));
		return;
	}
	else if (!Open(Type)) { Refuse(TEXT("This one comes after a later wave")); return; }
	else if (!Game.Allows(Type)) { Refuse(TEXT("Not in this game")); return; }
	if (Game.Crowded()) { Refuse(TEXT("The crew is full. Merge or sell one")); return; }
	if (!Game.Afford(Price(Type))) { Refuse(TEXT("Need more XP")); return; }
	Tool = Tool == Type ? -1 : Type;
	bMerge = false; Selected = -1;
}

void FTideBoard::Hide()
{
	if (bGnorman || Friends || Game.Map != Tide::Angler::Nest) return;
	const Tide::Point Corner = Game.Nook();
	Game.Gnome = Tide::Angler(); Game.Gnome.Is = Tide::Angler::Hiding; Game.Gnome.Pos = Corner;
}

void FTideBoard::Meet(SMenuScreens& M)
{
	bGnorman = true; Write();
	Game.Gnome = Tide::Angler();
	Tell(TEXT("You found Gnorman! He sits with your towers now"));
	M.Sound(TEXT("unlock_new"));
}

void FTideBoard::Place(SMenuScreens& M)
{
	const int Here = Game.Find(Cursor);
	if (Game.Gnome.Is == Tide::Angler::Hiding && Tool < 0 && !bMerge && Tide::Distance(Cursor,{ Game.Gnome.Pos.X, Game.Gnome.Pos.Y - 14 }) < 48) { Meet(M); return; }
	if (Game.Gnome.Is == Tide::Angler::InHand)
	{
		const Tide::Match Was = Game;
		if (!Game.Seat(Cursor)) { Refuse(TEXT("Pick open ground beside the road")); return; }
		Remember(Was); Undone.Last().Gnome = Tide::Angler();
		Play(M,TEXT("tower_build"),3,.7f); Tell(TEXT("He sits. He does nothing. Nothing whatsoever")); Keep();
		return;
	}
	if (bMerge)
	{
		FuseWith(Here);
	}
	// A crate beside a tower: whoever is closer to the click gets it.
	else if (const Tide::Parcel* Box = Crate(Cursor); Box && Tool < 0 && (Here < 0 || Tide::Distance(Box->Pos,Cursor) < Tide::Distance(Game.Towers[Here].Pos,Cursor))) Send(M,Box->Pos);
	else if (Here >= 0 && !(Tool >= 0 && Game.Towers[Here].Star >= 0)) { Selected = Here; Tool = -1; M.Sound(TEXT("ui_click"),3); }
	else if (Tool >= 0)
	{
		const Tide::Match Was = Game;
		const int I = Do(Tide::Order::Build,Tool,0,Cursor);
		if (I < 0) { Refuse(!Game.Afford(Price(Tool)) ? TEXT("Need more XP") : Game.Ground(Game.Snap(Cursor)) == Tide::Site::Junk ? TEXT("Junk! Park your driver next to it during a wave") : Game.Ground(Game.Snap(Cursor)) == Tide::Site::Loose ? TEXT("No cable gets there. Build near a socket or another tower") : Game.More.Pads.size() ? TEXT("Only on the rings") : TEXT("Pick open ground beside the road")); return; }
		Remember(Was);
		FTideSound::Built(M,Tool); Tool = -1; Keep();
	}
	// With the driver chosen, a place on the ground is where to drive.
	else if (Game.Valid(Selected) && Game.Towers[Selected].Star >= 0) Send(M,Cursor);
	else Selected = -1;
}

const Tide::Parcel* FTideBoard::Crate(Tide::Point P) const
{
	for (const Tide::Parcel& X : Game.Parcels) if (Tide::Distance(X.Pos,P) < 58) return &X;
	return nullptr;
}

void FTideBoard::Send(SMenuScreens& M, Tide::Point To)
{
	const int H = Own();
	if (H < 0 || Game.Finished()) return;
	const Tide::Point From = Game.Towers[H].Pos;
	bool bGoes = false;
	for (int I = 0; I <= 24 && !bGoes; ++I) bGoes = Do(Tide::Order::Go,0,0,To + (From-To)*(I/24.f)) >= 0;
	if (!bGoes) return;
	M.Sound(TEXT("ui_click"),3);
	if (Spoke <= 0) { Spoke = 14; FTideSound::Say(M,Game.Towers[H].Star,TEXT("boost")); }
}

void FTideBoard::Buy(SMenuScreens& M, int Path)
{
	const Tide::Match Was = Game;
	if (Game.Valid(Selected) && Do(Tide::Order::Upgrade,Path,0,Game.Towers[Selected].Pos) >= 0) { Remember(Was); FTideSound::Better(M,Was.Towers[Selected],Game.Towers[Selected]); Keep(); return; }
	if (!Game.Valid(Selected)) return;
	const Tide::Offer O = Game.Towers[Selected].Next(Path);
	Refuse(O.Locked ? TEXT("Only one path goes past 2") : O.Price ? TEXT("Need more XP") : TEXT("Fully upgraded"));
}

void FTideBoard::Breaking()
{
	if (Game.State != Tide::Phase::Running || Riddle >= 0) { LifeWas = Game.Life; Breached = 0; return; }
	LifeWas = FMath::Max(LifeWas,Game.Life);
	if (Breached == Game.Wave || BreachAt <= 0 || Game.Life <= 0 || float(LifeWas-Game.Life) < BreachAt*float(Game.Full)) return;
	// Most defeats come from one crowd within ten seconds, and the way out is often still there. So it says which one.
	Breached = Game.Wave;
	bool bTrick = false;
	int Cheapest = MAX_int32;
	for (int I = 0; I < int(Game.Towers.size()); ++I) for (int Slot = 0; Slot < 2; ++Slot)
		bTrick |= !IsTheirs(Game.Towers[I]) && Game.Ability(I,Slot) && (Slot ? Game.Towers[I].Again : Game.Towers[I].Ready) <= 0;
	for (int I = 0; I < Tide::Kinds; ++I) if (Open(I)) Cheapest = FMath::Min(Cheapest,Game.Cost(I));
	const TCHAR* Way = !Game.Rule().Pure && Game.Charge >= Game.SeaAt() ? TEXT("Send the Backwash now!") : bTrick ? TEXT("A trick is ready. Use it now!") : Game.Coins >= Cheapest*2 ? TEXT("You still have XP. Build close to the tank!")
		: Game.Hired() >= 0 && !bWheel ? TEXT("Drive there and ram them!") : TEXT("Slow them down close to the tank!");
	Tell(FString(TEXT("They're breaking through!  ")) + Way);
	Toast = 4;
}

void FTideBoard::Backwash()
{
	if (Riddle >= 0) { Refuse(TEXT("Only your towers count here")); return; }
	if (Do(Tide::Order::Backwash) >= 0) return;
	if (Game.Rule().Pure) Refuse(TEXT("One life, and no Backwash")); else if (Game.State != Tide::Phase::Running) Refuse(TEXT("Save it for the wave"));
	else Refuse(FString::Printf(TEXT("Wash out %d surfers, then send the sea back!"),Game.SeaAt()));
}

TArray<int> FTideBoard::Partners() const
{
	TArray<int> All;
	if (!Game.Valid(Selected)) return All;
	const auto Far = [this](int I) { return Tide::Distance(Game.Towers[I].Pos,Game.Towers[Selected].Pos); };
	for (int I = 0; I < int(Game.Towers.size()); ++I)
	{
		const int Recipe = Game.RecipeFor(Selected,I);
		if (Recipe < 0) continue;
		const int Same = All.IndexOfByPredicate([this,Recipe](int J) { return Game.RecipeFor(Selected,J) == Recipe; });
		if (Same == INDEX_NONE) All.Add(I); else if (Far(I) < Far(All[Same])) All[Same] = I;
	}
	return All;
}

/** New in the book, and written down at once: whoever stops in the middle of a game keeps it. In free play nothing counts. */
void FTideBoard::Discover(unsigned& Of, int Which)
{
	if (bPretend || (Of >> Which & 1)) return;
	Of |= 1u << Which;
	Write();
}

void FTideBoard::FuseWith(int Partner)
{
	const Tide::Match Was = Game;
	const int I = Game.Valid(Selected) && Game.Valid(Partner) ? Do(Tide::Order::Fuse,0,0,Game.Towers[Selected].Pos,Game.Towers[Partner].Pos) : -1;
	if (I < 0) { Refuse(!Game.Afford(Game.Glue()) ? FString::Printf(TEXT("Merging costs %d XP"),Game.Glue()) : FString(TEXT("Pick one of its partners"))); return; }
	Remember(Was); Selected = I; bMerge = false; Discover(Glued,Game.Towers[I].Merge);
	Tell(UTF8_TO_TCHAR(Tide::Recipes[Game.Towers[I].Merge].Name)); Keep();
}

void FTideBoard::Merge()
{
	if (bCourses) { bCourses = false; return; }
	if (bMerge) { bMerge = false; return; }
	if (!Game.Valid(Selected)) return;
	for (int I = 0; I < int(Game.Towers.size()); ++I) if (Game.RecipeFor(Selected,I) >= 0)
	{
		bMerge = true; Tell(TEXT("Together they become something new"));
		Sign::PictureStart(TideArt::ArtOf(Game.Towers[Selected]));
		for (const int J : Partners())
		{
			Tide::Structure Both = Game.Towers[Selected];
			Both.Merge = Game.RecipeFor(Selected,J);
			Sign::PictureStart(TideArt::ArtOf(Game.Towers[J])); Sign::PictureStart(TideArt::ArtOf(Both));
		}
		return;
	}
	Refuse(FString::Printf(TEXT("Both towers need %d upgrades and to stand close together"),Tide::MergeNeeds));
}

void FTideBoard::Ascend(SMenuScreens& M)
{
	if (!Game.Valid(Selected)) return;
	const int Kind = Game.Towers[Selected].Type;
	const Tide::Match Was = Game;
	const int I = Do(Tide::Order::Ascend,0,0,Game.Towers[Selected].Pos);
	if (I < 0)
	{
		const int Ready = int(Game.LegendSacrifices(Selected).size());
		Tell(Ready >= Tide::LegendSacrificeCount ? FString::Printf(TEXT("A legend costs %d XP"),Game.LegendCost(Kind)) : FString(TEXT("It needs two helpers first")));
		M.Sound(TEXT("ui_denied"),2);
		return;
	}
	Remember(Was); Selected = I; bMerge = bGives = false; Discover(Crowned,Kind);
	Tell(FString::Printf(TEXT("A legend: %s!"),UTF8_TO_TCHAR(Tide::LegendTable[Kind].Name)));
	FTideSound::Crowned(M,Kind); Keep();
}

void FTideBoard::Sell()
{
	if (Game.Rule().Pure) { Refuse(TEXT("No selling in this game")); return; }
	const Tide::Match Was = Game;
	if (Game.Valid(Selected) && Do(Tide::Order::Sell,0,0,Game.Towers[Selected].Pos) >= 0) { FTideSound::Did = FTideSound::EDid::Sold; Remember(Was); Selected = -1; bMerge = false; Keep(); }
}

void FTideBoard::Launch(SMenuScreens& M)
{
	// In a time trial nobody has to wait for the last ones.
	if (!bPaused && Game.Hurry()) { Play(M,TEXT("tide_wave_go"),7,.7f); Delay = 0; return; }
	// A second tap right after sending a wave is a slip, not a pause.
	if (Game.State == Tide::Phase::Running) { if (bPaused || Game.WaveAge > .4f) { bPaused = !bPaused; if (Friends) Do(Tide::Order::Pause,bPaused); } }
	else if (Riddle >= 0 && !Game.Wave) SendPuzzle(M);
	else if (Do(Tide::Order::Send) >= 0) { if (!Friends) Sent(M); } // for two it is noticed wherever it comes from, see Meanwhile
	else if (Friends) Refuse(TEXT("Your friend is still choosing"));
}

void FTideBoard::Sent(SMenuScreens& M)
{
	Undone.Reset(); Began.Reset(); for (const auto& T : Game.Towers) Began.Add(T.Id,T.Kills); Tally = 0; bPaused = false; Delay = 0; Toast = 0; Play(M,Game.Next().Boss >= 0 && bThrough ? TEXT("van_entrance") : TEXT("tide_wave_go"),Game.Next().Boss >= 0 && bThrough ? 1 : 7,.65f); // in the real world each boss brings a sound of their own
}

void FTideBoard::Faster()
{
	Speed = Speed%3+1;
	if (Friends) Do(Tide::Order::Speed,Speed);
}

void FTideBoard::Back(SMenuScreens& M)
{
	if (bRules) { bRules = false; M.PageAt = M.Now; M.Spots.Focus("Rules"); return; }
	if (bSetup && View == EView::Journey && bOnTour && Tour.Over()) { bOnTour = false; if (Tour.Now == Tide::Journey::Stage::Won) TourStep = FMath::Min(ToursWon,Tide::HardSteps); Write(); }
	if (bSetup && View != EView::Islands)
	{
		if (View == EView::Friend) LeaveFriend();
		M.Spots.Focus(View == EView::Puzzles ? "Puzzles" : View == EView::Journey ? "Journey" : View == EView::Today ? "Today" : View == EView::Workshop ? "Workshop" : View == EView::Book ? "Book" : View == EView::Friend ? "Friend" : "Souvenirs");
		View = EView::Islands; M.PageAt = M.Now; return;
	}
	if (bSetup) { if (Home && M.Owner.IsValid() && Home(M.Owner->GetWorld())) return; M.Open(EMenu::Title); M.Spots.Focus("TowerDefense"); return; }
	if (bMerge) { bMerge = false; return; }
	if (Game.Gnome.Is == Tide::Angler::InHand) { Game.Gnome = Tide::Angler(); return; }
	if (Selected >= 0 || Tool >= 0) { Selected = Tool = -1; return; }
	if (Riddle >= 0)
	{
		// From a wave back to building, and from there to the list.
		if (Game.Wave && !Game.Finished()) { PlanPuzzle(); return; }
		M.Spots.Focus(FName(*FString::Printf(TEXT("Puzzle%d"),Riddle))); Riddle = -1; bSetup = true; View = EView::Puzzles; return;
	}
	const FName Next = Drawn() ? "MakerPlay" : "StartTide";
	if (!Friends && (Game.Finished() || (!Game.Wave && Bare()))) { bSetup = true; M.Spots.Focus(Next); return; }
	SMenuScreens::FAsk Ask;
	Ask.Title = TEXT("Leave now?");
	Ask.Text = Game.State == Tide::Phase::Ready ? TEXT("You can continue this game later.") : TEXT("You can continue later, from the start of this wave.");
	if (Friends) { Ask.Title = TEXT("Leave this game?"); Ask.Text = TEXT("It isn't kept. A friend who is here can go on without you."); }
	Ask.Yes = TEXT("Leave"); Ask.No = TEXT("Keep playing");
	Ask.OnYes = [this,&M,Next] { LeaveFriend(); bSetup = true; M.Spots.Focus(Next); };
	M.Ask(MoveTemp(Ask));
}

bool FTideBoard::Press(SMenuScreens& M, FKey Key)
{
	if (Entering > .6f && Entering < 3.f) Entering = .6f; // whoever is busy wants the island back
	if (Asks() != EAsk::Nothing && Key != EKeys::Escape)
	{
		static const FKey Three[] = { EKeys::One, EKeys::Two, EKeys::Three };
		for (int I = 0; I < 3; ++I) if (Key == Three[I]) { TakePrize(M,I); return true; }
		return false; // the menu goes through the cards
	}
	if (!bSetup && WheelKey(M,Key)) return true;
	if (bCourses && !bSetup && Key != EKeys::Escape && Key != EKeys::RightMouseButton && Key != EKeys::Gamepad_FaceButton_Right && Key != EKeys::SpaceBar && Key != EKeys::Gamepad_Special_Right)
	{
		const FKey Three[] = { EKeys::One, EKeys::Two, EKeys::Three };
		for (int I = 0; I < 3; ++I) if (Key == Three[I]) { StartRace(I); return true; }
		return false; // the menu goes through the courses
	}
	if (!bSetup && !Game.Finished() && (Key == EKeys::V || Key == EKeys::Gamepad_DPad_Up) && !bBag) { OpenBag(M,true); return true; }
	if (bBag && !bSetup)
	{
		// While it is open the keys belong to it, and the menu goes through the six.
		if (Key == EKeys::V || Key == EKeys::Escape || Key == EKeys::RightMouseButton || Key == EKeys::Gamepad_FaceButton_Right) { bBag = false; return true; }
		static const FKey Six[] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six };
		for (int I = 0; I < Tide::Helpers; ++I) if (Key == Six[I]) { UseHelper(M,I); return true; }
		if (Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom || Key == EKeys::Up || Key == EKeys::Down || Key == EKeys::Left || Key == EKeys::Right || Key == EKeys::Gamepad_DPad_Up || Key == EKeys::Gamepad_DPad_Down || Key == EKeys::Gamepad_DPad_Left || Key == EKeys::Gamepad_DPad_Right) return false;
	}
	// The right button sends the driver, unless there is something to put away first.
	if (Key == EKeys::RightMouseButton && Eye && !bSetup && !bRules && !Game.Finished() && Tool < 0 && !bMerge && Own() >= 0) { Send(M,Eye->Under(M.MouseAt)); return true; }
	if (Key == EKeys::Gamepad_FaceButton_Left && !bSetup && !Game.Finished() && Tool < 0 && (Selected < 0 || (Game.Valid(Selected) && Game.Towers[Selected].Star >= 0))) { Send(M,Cursor); return true; }
	if (Key == EKeys::Escape || Key == EKeys::RightMouseButton || Key == EKeys::Gamepad_FaceButton_Right) { Back(M); return true; }
	if (bSetup || Game.Finished()) return false;
	if (Key == EKeys::MouseScrollUp || Key == EKeys::MouseScrollDown) { Wheel += Key == EKeys::MouseScrollUp ? 1 : -1; WheelAt = M.MouseAt; return true; }
	if (Key == EKeys::SpaceBar || Key == EKeys::Gamepad_Special_Right) Launch(M);
	else if (Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom)
	{
		// With the merge open it takes the one that is shown first, or the partner the cursor is on.
		const TArray<int> With = bMerge ? Partners() : TArray<int>();
		if (With.Num() && Game.RecipeFor(Selected,Game.Find(Cursor)) < 0) { FuseWith(With[0]); return true; }
		bStick = true; Place(M);
	}
	// Like in today's rounds: with a tower chosen they buy its next step, else they go through the tray.
	else if (Selected >= 0 && (Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder)) Buy(M,0);
	else if (Selected >= 0 && (Key == EKeys::E || Key == EKeys::Gamepad_RightShoulder)) Buy(M,1);
	else if (Key == EKeys::Z || Key == EKeys::Gamepad_LeftTrigger) Undo(M);
	else if (Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder || Key == EKeys::E || Key == EKeys::Gamepad_RightShoulder)
	{
		const int Way = Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder ? -1 : 1;
		int I = Tool < 0 || Tool >= Tide::Kinds ? (Way > 0 ? -1 : 0) : Tool;
		for (int J = 0; J < Tide::Kinds; ++J)
		{
			I = (I + Way + Tide::Kinds) % Tide::Kinds;
			if (Game.Allows(I) && Open(I) && !Game.Crowded() && Game.Afford(Game.Cost(I))) { Tool = I; Page = I/8; bMerge = false; Selected = -1; bStick = true; break; }
		}
	}
	else if (Key == EKeys::Gamepad_FaceButton_Left) SaveUp(M);
	else if (Key == EKeys::G || Key == EKeys::Gamepad_RightStick_Up) Unleash(M);
	else if (Key == EKeys::H && Riddle < 0) { Page = 2; Selected = Tool = -1; }
	else if (Key == EKeys::T || Key == EKeys::Gamepad_RightStick_Down) Aim();
	else if (Key == EKeys::N) AGiftShow::Honk(M.World());
	else if (Key == EKeys::M || Key == EKeys::Gamepad_FaceButton_Top) Merge();
	else if (Key == EKeys::Delete || Key == EKeys::Gamepad_RightThumbstick) Sell();
	else if (Key == EKeys::F || Key == EKeys::Gamepad_RightTrigger) Backwash();
	else if (Key == EKeys::Tab || Key == EKeys::Gamepad_LeftThumbstick) Faster();
	else if (Key == EKeys::R || Key == EKeys::Gamepad_Special_Left) bAuto = !bAuto;
	else
	{
		static const FKey Digits[] = { EKeys::One, EKeys::Two, EKeys::Three, EKeys::Four, EKeys::Five, EKeys::Six, EKeys::Seven, EKeys::Eight, EKeys::Nine, EKeys::Zero };
		TArray<int> Have;
		for (const int K : Tide::Arrives) if (Open(K)) Have.Add(K);
		for (int I = 0; I < 10 && I < Have.Num(); ++I) if (Key == Digits[I]) { Page = Below() ? 0 : Have[I]/8; Pick(Have[I]); }
	}
	return true;
}

void FTideBoard::Tuning(FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Modes;
	P.Switch(TEXT("Open every island"), "TideAll", [] { return bAll; }, [](bool V) { bAll = V; }).Starts(0);
	P.Switch(TEXT("Gnorman is yours"), "TideGnorman", [] { return Live && Live->bGnorman; }, [](bool V) { if (auto* B = Live; B && B->bGnorman != V) { B->bGnorman = V; B->Game.Gnome = Tide::Angler(); if (!B->bSetup) B->Hide(); B->Write(); } });
	P.Switch(TEXT("Tank never loses life"), "TideSafe", [] { return Settings.Invincible; }, [](bool V) { Settings.Invincible = V; }).Starts(0);
	const auto Percent = [&P](const TCHAR* Title, FName Id, float& Number)
	{
		P.Number(Title,TEXT("%"),Id,5,25,300,0,[&Number] { return Number*100.; },[&Number](double V) { Number = float(V*.01); }).Starts(100);
	};
	Percent(TEXT("Surfer speed"),"TidePace",Settings.Speed);
	Percent(TEXT("New surfer health"),"TideHealth",Settings.Health);
	P.Number(TEXT("How fast the first three waves come to the first tower"),TEXT("%"),"TideEager",10,50,400,0,[] { return Settings.Eager*100.; },[](double V) { Settings.Eager = float(V*.01); }).Starts(200);
	P.Number(TEXT("Hits that get through a swim ring"),TEXT("%"),"TideThrough",5,0,100,0,[] { return Settings.Through*100.; },[](double V) { Settings.Through = float(V*.01); }).Starts(25);
	P.Number(TEXT("Swim rings slip off after this much of the road"),TEXT("%"),"TideSlips",5,0,100,0,[] { return Settings.Slips*100.; },[](double V) { Settings.Slips = float(V*.01); }).Starts(30);
	Percent(TEXT("Tower damage"),"TideDamage",Settings.Damage);
	Percent(TEXT("How much the special squares give"),"TideSquares",Settings.Squares);
	Percent(TEXT("How hard the driver's car hits"),"TideRam",Settings.Ram);
	P.Number(TEXT("The way out is shown once a wave took this much life"),TEXT("%"),"TideBreachAt",5,0,100,0,[] { return BreachAt*100.; },[](double V) { BreachAt = float(V*.01); }).Starts(20);
	Percent(TEXT("How often bosses do their moves"),"TideBoldness",Settings.Boldness);
	Percent(TEXT("How much the crates from the sky hold"),"TideParcels",Settings.Parcels);
	Percent(TEXT("XP earned"),"TideIncome",Settings.Income);
	P.Number(TEXT("Wave to try"),TEXT(""),NAME_None,1,1,60,0,[] { return double(Jump); },[](double V) { Jump = int(V); }).Starts(1);
	Percent(TEXT("Loudness of towers and surfers"),"TideLoud",Loud);
	Percent(TEXT("Loudness of the music here"),"TideTunes",Tunes);
	Percent(TEXT("Loudness of the sea around the island"),"TideSurf",Surf);
	P.Action(TEXT("Go to that wave on the board"),[] { if (auto* B = Live; B && !B->bSetup) { B->Game.Skip(Jump); B->bPaused = false; } });
	P.Choice(TEXT("Surfer to try"),NAME_None,[] { TArray<FString> Names; for (const Tide::Visitor& V : Tide::Visitors) Names.Add(UTF8_TO_TCHAR(V.Name)); return Names; },[] { return Whom; },[](int32 V) { Whom = V; });
	P.Number(TEXT("How many of them"),TEXT(""),NAME_None,1,1,120,0,[] { return double(Crowd); },[](double V) { Crowd = int(V); }).Starts(20);
	P.Action(TEXT("Send only that surfer"),[] { if (auto* B = Live; B && !B->bSetup && !B->Game.Finished()) { B->Game.Only(Whom,Crowd); B->bPaused = false; } });
	P.Action(TEXT("Every ability is ready"),[] { if (auto* B = Live) for (auto& T : B->Game.Towers) T.Ready = T.Again = 0; });
	P.Action(TEXT("Make the chosen tower a legend"),[] { if (auto* B = Live; B && B->Game.Valid(B->Selected)) if (auto& T = B->Game.Towers[B->Selected]; T.Star < 0 && T.Merge < 0 && !T.bLegend) { T.A = T.Lead() ? T.A : Tide::Steps; T.B = T.A == Tide::Steps ? T.B : Tide::Steps; T.bLegend = true; B->Game.Legends |= 1u << T.Type; B->Game.Support(); } });
	P.Action(TEXT("Pick the hero's talents again"),[] { if (auto* B = Live) if (const int H = B->Game.Hired(); H >= 0) for (int& One : B->Game.Towers[H].Talent) One = -1; });
	P.Action(TEXT("Hero up three levels"),[] { if (auto* B = Live) if (const int H = B->Game.Hired(); H >= 0) B->Game.Towers[H].Level = FMath::Min(B->Game.Towers[H].Level+3,Tide::TopLevel); });
	P.Action(TEXT("Meet the towers one at a time again"),[] { bAll = false; if (auto* B = Live) { B->Crew = 1; B->Fresh = -1; B->Page = 0; B->Write(); } });
	P.Action(TEXT("Explain every surfer again"),[] { if (auto* B = Live) { B->Met = 0; B->Write(); } });
	P.Action(TEXT("Add 500 XP to this defense"),[] { if (auto* B = Live) B->Game.Coins += 500; });
	P.Action(TEXT("Drop a crate from the sky"),[] { if (auto* B = Live; B && !B->bSetup) B->Game.Drop(); });
	P.Action(TEXT("Fill the Backwash meter"),[] { if (auto* B = Live) B->Game.Charge = B->Game.SeaAt(); });
	Percent(TEXT("How near the camera goes when a boss comes or falls"),"TideLeans",Leans);
	P.Switch(TEXT("Slow motion when a boss comes or falls"),"TideSlows",[] { return bSlows; },[](bool V) { bSlows = V; }).Starts(1);
	P.Action(TEXT("Let the next boss in"),[] { if (auto* B = Live; B && !B->bSetup && !B->Game.Finished()) { static int Next = Tide::Van; B->Greeted = 0; B->Game.Only(Next,1); if (++Next >= Tide::Riders) Next = Tide::Van; } });
	ClubTuning(P); SchoolTuning(P); FTideMaker::Tuning(P);
	P.Action(TEXT("Pick a prize now"),[] { if (auto* B = Live; B && !B->bSetup) B->Game.Deal(true); });
	P.Action(TEXT("Give all prizes back"),[] { if (auto* B = Live) { auto& G = B->Game; if (G.Won(Tide::Prize::Lives)) { G.Full = FMath::Max(1, G.Full - 6); G.Life = FMath::Min(G.Life, G.Full); } G.Taken = 0; for (int& I : G.Three) I = -1; G.Support(); } });
	// Only to look at, so neither of them counts.
	const auto Finish = [](bool bWon) { if (auto* B = Live; B && !B->bSetup && !B->Game.Finished()) { B->bPretend = true; B->Game.Life = bWon ? B->Game.Full : 0; B->Game.State = bWon ? Tide::Phase::Won : Tide::Phase::Lost; } };
	P.Action(TEXT("See how a win ends"),[Finish] { Finish(true); });
	P.Action(TEXT("See how a defeat ends"),[Finish] { Finish(false); });
	ShelfTuning(P); ShowTuning(P);
}
static FTunePageMaker TidePage(TEXT("Tower Defense"), 72, FTideBoard::Tuning);
