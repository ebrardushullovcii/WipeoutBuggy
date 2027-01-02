// The boss of the week and the time trials around the rules in TideWeek.cpp: the page with all three events, what is on the screen in one, records and rewards, and F1.
#include "TideBoard.h"
#include "TideArt.h"
#include "TideTalents.h"
#include "TideCareer.h"
#include "Dom/JsonObject.h"
#include "TunePanel.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "Passport.h"

namespace TideClubLocal { void Shell(const Sign::FPainter& P, FVector2f C, float R); }

using namespace Sign;
using namespace TideArt;

namespace TideShows
{
	const TCHAR* const Grade[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
	const TCHAR* const MedalName[] = { TEXT("No medal"), TEXT("Bronze"), TEXT("Silver"), TEXT("Gold") };
	FLinearColor MedalTint(int M) { return M == 3 ? Mustard : M == 2 ? Hex(0xC9D6E0) : M == 1 ? Hex(0xC77B3B) : Hex(0x33485C); }
	/** 4:07.3, or without the tenth. */
	FString Clock(float Seconds, bool bTenth = true)
	{
		const int Tenths = FMath::Max(0,bTenth ? FMath::RoundToInt(Seconds*10) : FMath::CeilToInt(Seconds)*10);
		return bTenth ? FString::Printf(TEXT("%d:%02d.%d"),Tenths/600,Tenths/10%60,Tenths%10) : FString::Printf(TEXT("%d:%02d"),Tenths/600,Tenths/10%60);
	}
	FString Left(int Days) { return Days == 1 ? FString(TEXT("Last day")) : FString::Printf(TEXT("%d days left"),Days); }
	void MedalAt(const FPainter& P, FVector2f C, float R, int M)
	{
		P.Circle(C,R,MedalTint(M),FMath::Max(3.f,R*.13f),M ? Ink : Hex(0x5B7288));
		P.Star(C,R*.6f,M ? Cream : Hex(0x5B7288));
	}
	/** Five numbered discs: what is beaten is gold, and the next one fills up as far as it got. */
	void Tiers(const FPainter& P, FVector2f Mid, float R, float Mark, float Apart)
	{
		for (int I = 0; I < Tide::GiantTiers; ++I)
		{
			const FVector2f C = Mid+FVector2f((float(I)-2)*Apart,0);
			const bool bHas = Mark >= float(I+1);
			P.Circle(C,R,bHas ? Mustard : Hex(0x0E1B28,.75f),4,bHas ? Ink : Hex(0x5B7288));
			P.Text(FString::FromInt(I+1),C-FVector2f(0,R*.72f),EFont::Black,R*1.05f,bHas ? Ink : Cream,EAlign::Center);
			if (!bHas && Mark > float(I)) P.Bar(C+FVector2f(-R,R+6),{2*R,9},Mark-float(I),Mustard,4);
		}
	}
	const TCHAR* const Names[] = { TEXT("Giants"), TEXT("GiantsLarge"), TEXT("Trials") };
	/** As many as a year brings. Shells and the wall are counted on their own, so nothing is lost with the older ones. */
	constexpr int Keeps = 104;
}

// ---------------------------------------------------------------- records

const FTideBoard::FShowRecord* FTideBoard::RecordOf(EShown Kind, int Number) const
{
	for (const FShowRecord& R : Records[Kind]) if (R.Number == Number) return &R;
	return nullptr;
}

void FTideBoard::NoteShows(FJsonObject& Data) const
{
	for (int K = 0; K < ShowKinds; ++K)
	{
		FString All;
		for (const FShowRecord& R : Records[K])
		{
			All += FString::Printf(TEXT("%s%d:%d:%d:%d"),All.IsEmpty() ? TEXT("") : TEXT(";"),R.Number,R.Medal,int(R.Mark*1000),int(R.Time*10));
			for (const float S : R.Splits) All += FString::Printf(TEXT(":%d"),int(S*10));
		}
		if (All.Len()) Data.SetStringField(TideShows::Names[K],All);
	}
	FString Wall;
	bool bAny = false;
	for (const auto& Row : Felled) for (const int N : Row) { Wall += FString::FromInt(N); bAny |= N > 0; }
	if (bAny) Data.SetStringField(TEXT("Felled"),Wall);
	if (EventShells) Data.SetNumberField(TEXT("EventShells"),EventShells);
}

void FTideBoard::RecallShows(const FJsonObject& Data)
{
	for (int K = 0; K < ShowKinds; ++K)
	{
		FString All;
		if (!Data.TryGetStringField(TideShows::Names[K],All)) continue;
		TArray<FString> Each;
		All.ParseIntoArray(Each,TEXT(";"));
		for (const FString& One : Each)
		{
			TArray<FString> Bits;
			One.ParseIntoArray(Bits,TEXT(":"));
			if (Bits.Num() < 4) continue;
			const auto N = [&Bits](int I) { return FCString::Atoi(*Bits[I]); };
			FShowRecord R;
			R.Number = N(0); R.Medal = FMath::Clamp(N(1),0,3); R.Mark = FMath::Clamp(float(N(2))*.001f,0.f,float(Tide::GiantTiers)); R.Time = FMath::Max(0.f,float(N(3))*.1f);
			for (int I = 4; I < Bits.Num(); ++I) R.Splits.Add(float(N(I))*.1f);
			Records[K].Add(R);
		}
	}
	if (FString Wall; Data.TryGetStringField(TEXT("Felled"),Wall) && Wall.Len() == 2*Tide::Giants)
		for (int I = 0; I < Wall.Len(); ++I) Felled[I/Tide::Giants][I%Tide::Giants] = FMath::Clamp(int(Wall[I])-int(TEXT('0')),0,int(Tide::GiantTiers));
	Data.TryGetNumberField(TEXT("EventShells"),EventShells);
	EventShells = FMath::Max(EventShells,0);
}

void FTideBoard::SaveShow()
{
	using namespace TideShows;
	bOpened = false; bSaved = true;
	if (!Game.Finished()) return;
	const Tide::Contest& C = Game.Fair;
	const bool bWon = Game.State == Tide::Phase::Won;
	const EShown Kind = C.Trial() ? Trials : C.bLarge ? Large : Regular;
	const FShowRecord* Old = RecordOf(Kind,C.Number);
	FShowRecord R = Old ? *Old : FShowRecord();
	R.Number = C.Number;
	int Shells = 0;
	bool bBetter = false;
	if (C.Giant())
	{
		const float Mark = Tide::GiantMark(C);
		for (int T = int(R.Mark); T < C.Beaten; ++T) Shells += Tide::GiantShells[T];
		bBetter = Mark > R.Mark + .0005f;
		const bool bFaster = bWon && (R.Time <= 0 || C.Clock < R.Time);
		if (bWon) EventNews = bFaster ? FString::Printf(TEXT("All five tiers in %s. Your best time!"),*Clock(C.Clock)) : FString::Printf(TEXT("All five tiers in %s. Your best: %s"),*Clock(C.Clock),*Clock(R.Time));
		else
		{
			const FString Far = FString::Printf(TEXT("%d%% of tier %d was gone"),FMath::FloorToInt((1-C.Left)*100),C.Tier());
			EventNews = bBetter ? Far + TEXT(". Your best so far!") : FString::Printf(TEXT("%s. Your best: %d tiers and %d%%"),*Far,int(R.Mark),FMath::FloorToInt((R.Mark-int(R.Mark))*100));
		}
		R.Mark = FMath::Max(R.Mark,Mark);
		if (bFaster) { R.Time = C.Clock; bBetter = true; }
	}
	else if (bWon)
	{
		const float Time = Game.TrialTime();
		const int Medal = int(Tide::MedalFor(C,Time));
		const float Before = R.Time;
		bBetter = Before <= 0 || Time < Before;
		if (Medal > R.Medal) { Shells = Tide::TrialShells[Medal]-Tide::TrialShells[R.Medal]; R.Medal = Medal; }
		if (bBetter) { R.Time = Time; R.Splits.Reset(); for (const float S : C.Splits) R.Splits.Add(S); }
		EventNews = bBetter && Before > 0 ? FString::Printf(TEXT("%s faster than before!"),*FString::Printf(TEXT("%.1f s"),Before-Time)) : bBetter ? FString(TEXT("The first time to beat.")) : FString::Printf(TEXT("Your best: %s"),*Clock(Before));
		if (Medal < 3) EventNews += FString::Printf(TEXT("  %s needs %s."),MedalName[Medal+1],*Clock(Tide::MedalTime(C,Tide::Medal(Medal+1)),false));
	}
	else EventNews = FString::Printf(TEXT("%d of %d waves held."),FMath::Max(Game.Wave-1,0),Game.Last());
	if (bOnlyTry) { EventNews = TEXT("Only a try, so it doesn't count."); return; }
	if (bWon && C.Giant()) Passport::DayDone("TowerDefense");
	if (C.Giant()) { int& Best_ = Felled[C.bLarge ? 1 : 0][C.Boss-Tide::Van]; if (C.Beaten > Best_) { Best_ = C.Beaten; bBetter = true; } }
	if (!bBetter && !Shells) return;
	EventShells += Shells;
	Records[Kind].RemoveAll([&R](const FShowRecord& O) { return O.Number == R.Number; });
	if (Records[Kind].Num() >= Keeps) Records[Kind].RemoveAt(0);
	Records[Kind].Add(R);
	Write();
}

// ---------------------------------------------------------------- a game that waits

FString FTideBoard::KeepShow() const
{
	const Tide::Contest& C = Game.Fair;
	FString Line = FString::Printf(TEXT("%s;%d;%d;%d;%d;%d;%d"),C.Giant() ? TEXT("boss") : TEXT("trial"),C.Number,C.bLarge ? 1 : 0,bOnlyTry ? 1 : 0,C.Beaten,int(C.Left*1000),int(C.Clock*100));
	for (const float S : C.Splits) Line += FString::Printf(TEXT(";%d"),int(S*100));
	return Line;
}

Tide::Contest FTideBoard::TicketOf(const FString& Line)
{
	TArray<FString> Bits;
	Line.ParseIntoArray(Bits,TEXT(";"));
	if (Bits.Num() < 7) return Tide::Contest();
	const int Number = FCString::Atoi(*Bits[1]);
	return Bits[0] == TEXT("boss") ? Tide::GiantOn(Number,FCString::Atoi(*Bits[2]) != 0) : Tide::TrialOn(Number);
}

void FTideBoard::ResumeShow(const FString& Line)
{
	TArray<FString> Bits;
	Line.ParseIntoArray(Bits,TEXT(";"));
	if (Bits.Num() < 7 || !Game.Fair.On()) return;
	const auto N = [&Bits](int I) { return FCString::Atoi(*Bits[I]); };
	bOnlyTry = N(3) != 0;
	Tide::Contest& C = Game.Fair;
	C.Beaten = FMath::Clamp(N(4),0,int(Tide::GiantTiers)); C.Left = FMath::Clamp(float(N(5))*.001f,0.f,1.f); C.Clock = FMath::Max(0.f,float(N(6))*.01f);
	C.Splits.clear();
	for (int I = 7; I < Bits.Num(); ++I) C.Splits.push_back(float(N(I))*.01f);
}

// ---------------------------------------------------------------- in the game

void FTideBoard::StartShow(SMenuScreens& M, Tide::Contest C)
{
	if (!C.On()) return;
	if (Usual < 0) { Usual = Island; UsualLevel = Level; }
	Day = -1;
	const int From = C.Giant() ? FMath::Clamp(TierFrom,1,int(Tide::GiantTiers)) : 1;
	// What F1 reaches for ahead of its time doesn't count.
	bOnlyTry = From > 1 || Ahead > 0 || C.Number > (C.Giant() ? Tide::WeekOf(Today()) : Tide::TrialOf(Today()));
	Ticket = C;
	Begin(C.Map,1,0,C.Seed);
	SawBurst = SawDrink = 1.e6f; SawBeaten = 99;
	if (From > 1) { Game.Skip((From-1)*Tide::GiantEvery+1); Game.Fair.Beaten = From-1; Game.Coins += 2600*(From-1); }
	M.Sound(TEXT("ui_click"),3);
}

FString FTideBoard::Split() const
{
	if (!Event.Trial()) return FString();
	const FShowRecord* R = RecordOf(Trials,Event.Number);
	FString Line = TEXT("    ") + TideShows::Clock(Game.Fair.Clock);
	// The clock when the next wave began, the last time. Where waves overlapped there is nothing to compare.
	if (R && R->Splits.IsValidIndex(Game.Wave)) { const float By = Game.Fair.Clock-R->Splits[Game.Wave]; Line += FString::Printf(TEXT("  (%s%.1f)"),By < 0 ? TEXT("-") : TEXT("+"),FMath::Abs(By)); }
	return Line;
}

void FTideBoard::WatchShow(SMenuScreens& M)
{
	const Tide::Contest& C = Game.Fair;
	if (!C.Giant()) return;
	if (C.Burst < SawBurst) { Play(M,TEXT("tide_ring_bursts"),6,.9f*Loud); }
	if (C.Drank < SawDrink) Play(M,TEXT("tide_giant_drinks"),4,.9f*Loud);
	if (C.Beaten > SawBeaten) M.Sound(TEXT("tide_tier"),Tide::GiantTiers,C.Beaten);
	SawBurst = C.Burst; SawDrink = C.Drank; SawBeaten = C.Beaten;
}

/** Big words in the middle, for what he has just done. */
bool FTideBoard::ShoutShow(const FPainter& P, float Mid, float Floor, float Size) const
{
	const Tide::Contest& C = Game.Fair;
	if (!C.Giant() || !C.Id) return false;
	const bool bDrank = C.Drank < 2.4f && C.Drank < C.Burst;
	const float Age = bDrank ? C.Drank : C.Burst, Lasts_ = bDrank ? 2.4f : 2.8f;
	if (Age >= Lasts_) return false;
	const float In = FMath::Clamp(Age*6,.1f,1.f);
	const FPainter F = P.Faded(FMath::Min(1.f,(Lasts_-Age)*3));
	F.Text(bDrank ? FString::Printf(TEXT("Slurp! %d lives!"),C.Sip) : FString(TEXT("A ring bursts!")),{Mid,Floor-170*Size},EFont::Black,76*Size*In,bDrank ? Red : Mustard,EAlign::Center,9);
	F.Text(bDrank ? FString(TEXT("And off for another lap")) : FString(UTF8_TO_TCHAR(Tide::Colossi[C.Boss-Tide::Van].Trick)),{Mid,Floor-74*Size},EFont::ExtraBold,34*Size,Cream,EAlign::Center,6);
	return true;
}

void FTideBoard::ShowHud(SMenuScreens& M, FPainter& P, float X)
{
	using namespace TideShows;
	const Tide::Contest& C = Game.Fair;
	const bool bLow = Below(), bUndo = Undone.Num() && Game.State == Tide::Phase::Ready;
	const FVector2f At((bLow ? 20.f : X+26)+(bUndo ? 204.f : 0.f),112);
	if (C.Trial())
	{
		// The clock, and the best medal it still allows.
		const float Time = Game.TrialTime();
		const int Medal = FMath::Max(1,int(Tide::MedalFor(C,FMath::Max(Time,.1f))));
		const bool bRuns = Game.State == Tide::Phase::Running && !bPaused;
		P.Plate(EPlate::Navy,At,{400,58});
		P.Text(Clock(Time),At+FVector2f(18,7),EFont::Black,36,bRuns ? Cream : Hex(0x8FA3B5));
		MedalAt(P,At+FVector2f(190,29),20,Medal);
		Fitted(P,Medal > 1 ? FString::Printf(TEXT("until %s"),*Clock(Tide::MedalTime(C,Tide::Medal(Medal)),false)) : FString(TEXT("if you hold out")),At+FVector2f(222,15),164,EFont::ExtraBold,25,Cream,EAlign::Left);
		return;
	}
	const Tide::Unit* U = nullptr;
	for (const Tide::Unit& One : Game.Pack) if (C.Id && One.Id == C.Id && One.Health > 0) U = &One;
	if (!U)
	{
		if (C.Beaten >= Tide::GiantTiers || Game.Finished()) return;
		const int In = (C.Beaten+1)*Tide::GiantEvery-Game.Wave; // none: this very wave, but he isn't out of the sea yet
		P.Plate(EPlate::Navy,At,{450,58});
		P.Image(RiderArt(C.Boss),At+FVector2f(10,4),{50,50});
		Fitted(P,In < 1 ? FString::Printf(TEXT("Tier %d is coming"),C.Tier()) : In == 1 ? FString::Printf(TEXT("Tier %d is next"),C.Tier()) : FString::Printf(TEXT("Tier %d in %d waves"),C.Tier(),In),At+FVector2f(70,13),222,EFont::Sign,27,Mustard,EAlign::Left);
		for (int I = 0; I < Tide::GiantTiers; ++I) P.Circle(At+FVector2f(312+I*29,29),10,I < C.Beaten ? Mustard : Hex(0x0E1B28),3,I < C.Beaten ? Ink : Hex(0x5B7288));
		return;
	}
	// Who he is stands on the sign at the left, so that his bar stays slim: at the far end of the island he walks right below it.
	P.Plate(EPlate::Navy,At,{450,76});
	P.Image(RiderArt(C.Boss),At+FVector2f(10,7),{60,60});
	Fitted(P,UTF8_TO_TCHAR(Tide::Colossi[C.Boss-Tide::Van].Name),At+FVector2f(80,6),354,EFont::Sign,25,Cream,EAlign::Left);
	P.Text(FString::Printf(TEXT("Tier %d of %d"),U->Titan,Tide::GiantTiers),At+FVector2f(80,40),EFont::ExtraBold,22,Mustard);
	P.Text(FString::Printf(TEXT("Drinks %d at the tank"),Game.Thirst(*U)),At+FVector2f(434,40),EFont::ExtraBold,22,Cream,EAlign::Right);
	// His bar, with a swim ring wherever one still holds.
	const float Long = bWheel || !bLow ? 620.f : 760.f, L = FMath::Max((bLow ? M.W*.5f : X+750)-Long*.5f,At.X+474), Share = FMath::Clamp(U->Health/U->Max,0.f,1.f);
	P.Bar({L,126},{Long,26},Share,U->Soft > 0 ? Mustard : Red,10);
	for (int I = 1; I <= Tide::GiantRings; ++I)
	{
		const FVector2f At_(L+Long*(1-.25f*float(I)),139);
		if (U->Stage >= I) { P.Circle(At_,8,Hex(0x0E1B28,.5f)); continue; }
		const float Near = FMath::Clamp(1-(Share-(1-.25f*float(I)))*12,0.f,1.f), R = 21*(1+.12f*Near*FMath::Sin(Game.Time*14));
		P.Circle(At_,R,Cream,4,Ink);
		for (int K = 0; K < 4; ++K) P.Circle(At_+FVector2f(FMath::Cos(K*HALF_PI+.6f),FMath::Sin(K*HALF_PI+.6f))*R*.68f,R*.25f,Red);
		P.Circle(At_,R*.38f,Hex(0x1D3349));
	}
	if (U->Plan > 0 && U->GritFull > 0 && U->GritFull < 1e8f) P.Bar({L+Long*.19f,164},{Long*.62f,12},FMath::Clamp(U->Grit/U->GritFull,0.f,1.f),Mustard,6);
	else
	{
		static const TCHAR* const Kinds_[] = { TEXT("water"), TEXT("cold"), TEXT("wind"), TEXT("lightning"), TEXT("heavy hits"), TEXT("spikes"), TEXT("heat") };
		FString Line;
		for (int B = 0; B < 7; ++B) if (C.Used >> B & 1) Line += (Line.IsEmpty() ? TEXT("Used to ") : TEXT(" and ")) + FString(Kinds_[B]);
		if (!Line.IsEmpty()) P.Text(Line,{L+Long*.5f,164},EFont::ExtraBold,23,Cream,EAlign::Center,5);
	}
}

FString FTideBoard::EndOfShow() const
{
	const bool bWon = Game.State == Tide::Phase::Won;
	if (Event.Trial()) return bWon ? FString(TEXT("Right on time!")) : FString(TEXT("The tank ran out first!"));
	return bWon ? FString(TEXT("The giant gives up!")) : Game.Fair.Beaten ? FString::Printf(TEXT("%d of %d tiers beaten"),Game.Fair.Beaten,Tide::GiantTiers) : FString(TEXT("The giant drank it all!"));
}

/** In the place of the three stars: the tiers, or the medal and the time. */
void FTideBoard::EndShow(const FPainter& P, FVector2f Mid, float Age) const
{
	using namespace TideShows;
	if (Event.Giant()) { Tiers(P,Mid,40,FMath::Min(Tide::GiantMark(Game.Fair),float(Tide::GiantTiers)*FMath::Clamp(Age-.7f,0.f,1.f)),118); return; }
	const int Medal = int(Tide::MedalFor(Game.Fair,Game.TrialTime()));
	const FString Time = Clock(Game.TrialTime());
	const float U = FMath::Clamp((Age-.7f)/.24f,0.f,1.f), Wide = MenuKit::TagWidth(Time,false,46), L = Mid.X-(Wide+130)*.5f;
	MenuKit::Tag(P,{L+112,Mid.Y-40},Time,EPlate::Navy,FString(),false,46);
	if (U > 0) MedalAt(P,{L+54,Mid.Y},58*(1+1.1f*(1-U)),Medal);
}

// ---------------------------------------------------------------- the page

/** The plank on the islands' page: what is on, and how much of it is done. */
FString FTideBoard::EventLine() const
{
	const FShowRecord* Trial = RecordOf(Trials,ThisTrial());
	const int Done = (Beaten(Today()) ? 1 : 0) + (RecordOf(Regular,ThisWeek()) ? 1 : 0) + (Trial && Trial->Medal ? 1 : 0);
	return Done == 3 ? FString(TEXT("All three done")) : FString::Printf(TEXT("%d of 3 done"),Done);
}

bool FTideBoard::GiantDone() const { const FShowRecord* R = RecordOf(Regular,ThisWeek()); return R && R->Mark >= float(Tide::GiantTiers); }
FString FTideBoard::GiantLine() const
{
	const FShowRecord* R = RecordOf(Regular,ThisWeek());
	return !Festive() ? FString(TEXT("Win on one island first")) : GiantDone() ? FString(TEXT("All five tiers beaten!")) : R && R->Mark >= 1 ? FString::Printf(TEXT("%d of %d tiers beaten"),int(R->Mark),int(Tide::GiantTiers)) : FString::Printf(TEXT("Beat all %d tiers"),int(Tide::GiantTiers));
}

/** Today's game, the boss of the week and the time trial as postcards. What the chosen one is like stands on the right, and everybody who was beaten as a giant below. */
void FTideBoard::ShowEvents(SMenuScreens& M, FPainter& P, float X)
{
	using namespace TideShows;
	static MenuKit::FSpring Lift[3];
	static const FName Cards[] = { "EventDay", "EventBoss", "EventTrial" }, Starts[] = { "StartDay", "StartBoss", "StartTrial" };
	const int Now = Today(), Week = ThisWeek();
	const Tide::Dare Dare = Tide::Daily(Now);
	const Tide::Contest Big = Tide::GiantOn(Week), Race = Tide::TrialOn(ThisTrial());
	const Tide::Colossus& Who = Tide::Colossi[Big.Boss-Tide::Van];
	const FShowRecord *Mine = RecordOf(Regular,Week), *Xl = RecordOf(Large,Week), *Mine3 = RecordOf(Trials,Race.Number);
	const bool bOpen = Festive(), bDay = Beaten(Now), bXl = bOpen && (bAll || (Mine && Mine->Mark >= float(Tide::GiantTiers))), bCalm = FGameSettings::Live.bCalm;
	const int Maps[] = { Dare.Map, Big.Map, Race.Map };
	if (!M.bPointing) for (int I = 0; I < 3; ++I) if (M.On(Cards[I])) EventCard = I;
	Frame(M,P,TEXT("Events"),Maps[EventCard]);
	const float Turn = bCalm ? 0.f : float(FMath::Fmod(M.Now,100.));

	// ---- the three postcards
	const float Room = M.W-34-640, Gap = 28, Wide = (Room-2*Gap)/3, Wall = M.H-34-166, Tall = Wall-26-136, Photo_ = Tall-212;
	const FString Until[] = { TEXT("Until midnight"), Left(Tide::GiantDays(Now)), Left(Tide::TrialDays(Now)) };
	const FString Names_[] = { TEXT("Game of the day"), TEXT("Boss of the week"), TEXT("Time trial") };
	const FString Unders[] = { UTF8_TO_TCHAR(Tide::Twists[Dare.Play].Name), UTF8_TO_TCHAR(Who.Name), Mine3 && Mine3->Time > 0 ? TEXT("Your time: ") + Clock(Mine3->Time) : FString(TEXT("Nobody is faster yet")) };
	for (int I = 0; I < 3; ++I)
	{
		const float Up = Lift[I].To(M.On(Cards[I]) ? 1.f : 0.f,M.Dt), Mid = Wide*.5f;
		const FVector2f At(34+float(I)*(Wide+Gap)+M.ShakeOf(Cards[I]),136), Size(Wide,Tall);
		const FPainter Q = P.Group(At-FVector2f(0,8*Up),Size,1+.02f*Up,(I == 1 ? .7f : -.9f)*(1-Up));
		if (M.On(Cards[I])) Q.FocusRing({0,0},Size);
		MenuKit::Postcard(Q,Size,Photo_,Photo(Maps[I]),1.04f+.05f*Up,{.5f,.5f},EventCard == I);
		if (I == 0)
		{
			// The date, stamped on it.
			const FDateTime Date = FDateTime::Now();
			static const TCHAR* const Months[] = { TEXT("January"), TEXT("February"), TEXT("March"), TEXT("April"), TEXT("May"), TEXT("June"), TEXT("July"), TEXT("August"), TEXT("September"), TEXT("October"), TEXT("November"), TEXT("December") };
			const float R = FMath::Min(Wide*.3f,112.f);
			const FPainter S = Q.Group({Mid-R,Photo_*.55f-R},{2*R,2*R},1,-9);
			S.Circle({R,R},R,bDay ? Teal : Cream,7,bDay ? Cream : Red);
			S.Text(bDay ? FString(TEXT("Won!")) : FString::FromInt(Date.GetDay()),{R,bDay ? R-36 : R-80},EFont::Sign,bDay ? 52 : 88,bDay ? Cream : Red,EAlign::Center);
			if (!bDay) MenuKit::Fitted(S,Months[FMath::Clamp(Date.GetMonth()-1,0,11)],{R,R+36},2*R-50,EFont::ExtraBold,32,Red,EAlign::Center);
			Q.Layer = S.Layer;
		}
		else
		{
			const float Hop = EventCard == I ? 5*FMath::Sin(Turn*1.7f) : 0;
			Q.Standing(I == 1 ? RiderArt(Big.Boss) : FString(UTF8_TO_TCHAR(Tide::Cast[Race.Driver].Art)),{26,Photo_*(I == 1 ? .14f : .3f)+Hop},{Wide-52,Photo_*(I == 1 ? .9f : .72f)});
		}
		MenuKit::Tag(Q,{26,28},Until[I],EPlate::Navy,FString(),false,24);
		MenuKit::Fitted(Q,Names_[I],{Mid,Photo_+26},Wide-76,EFont::Sign,38,Ink,EAlign::Center);
		MenuKit::Fitted(Q,Unders[I],{Mid,Photo_+80},Wide-44,EFont::ExtraBold,27,Ink,EAlign::Center);
		const float Y = Photo_+156, Each = (Wide-56)/(I == 0 ? 7 : 5);
		if (I == 0)
		{
			const int Run = DaysWon, Full = Run ? (Run-1)%7+1 : 0;
			for (int K = 0; K < 7; ++K) { const FVector2f C(28+Each*(float(K)+.5f),Y); Q.Circle(C,Each*.42f,K < Full ? Red : Hex(0x0E1B28,.25f)); Q.Star(C,Each*.26f,K < Full ? Cream : Hex(0xFFF3D6,.55f)); }
		}
		else if (I == 1) Tiers(Q,{Mid,Y},Each*.4f,Mine ? Mine->Mark : 0,Each);
		else for (int K = 0; K < 3; ++K) MedalAt(Q,{Mid+float(K-1)*88,Y},31,Mine3 && Mine3->Medal > K ? K+1 : 0);
		P.Layer = Q.Layer;
		M.Add(Cards[I],At,Size,[this,&M,I] { if (EventCard == I && !M.bPointing) M.Spots.Focus(Starts[I]); EventCard = I; M.Sound(TEXT("ui_click"),3); },true);
	}

	// ---- everybody who was a giant once
	P.Plate(EPlate::Navy,{34,Wall},{Room,166});
	P.Wrapped(TEXT("Giants you have beaten"),{62,Wall+30},168,EFont::Sign,29,Mustard,1.1f);
	const float Cell = (Room-226)/Tide::Giants;
	for (int I = 0; I < Tide::Giants; ++I)
	{
		const FVector2f A(246+float(I)*Cell,Wall+12);
		const int Most = FMath::Max(Felled[0][I],Felled[1][I]);
		const float Dot = Cell/5.6f;
		P.Standing(RiderArt(Tide::Van+I),A,{Cell-8,108},Most ? FLinearColor::White : FLinearColor(.07f,.11f,.17f));
		for (int T = 0; T < Tide::GiantTiers; ++T) P.Circle(A+FVector2f((Cell-8)*.5f+float(T-2)*Dot,128),Dot*.36f,T < Felled[1][I] ? Red : T < Felled[0][I] ? Mustard : Hex(0x0E1B28),3,T < Most ? Ink : Hex(0x5B7288));
	}

	// ---- what the chosen one is like
	const FVector2f Box(M.W-590,136);
	const float InX = Box.X+36, Long = 488, Half = Box.X+280;
	const bool bTwo = EventCard == 1 && bXl, bOld = !Waiting().IsEmpty();
	static float High[3] = { 420,620,680 }; // as high as what stood on it in the last picture
	P.Plate(EPlate::Rivets,Box,{560,High[EventCard]});
	float Y = Box.Y+22;
	const auto Small = [&](const FString& Line) { P.Text(Line,{InX,Y},EFont::ExtraBold,26,Foam); Y += 32; };
	const auto Said = [&](const FString& Line, float Px) { Y += P.Wrapped(Line,{InX,Y},Long,EFont::Bold,Px,Cream,1.13f); };
	const auto Facts = [&](int Waves, int Lives, const FString& More_)
	{
		float FX = InX;
		FX += P.Text(FString::FromInt(Waves),{FX,Y},EFont::Black,36)+8; FX += P.Text(TEXT("waves"),{FX,Y+6},EFont::ExtraBold,27)+26;
		FX += P.Text(FString::FromInt(Lives),{FX,Y},EFont::Black,36)+8; FX += P.Text(Lives == 1 ? TEXT("life") : TEXT("lives"),{FX,Y+6},EFont::ExtraBold,27)+26;
		MenuKit::Fitted(P,More_,{FX,Y+6},InX+Long-FX,EFont::ExtraBold,27);
		Y += 58;
	};
	const auto Rule_ = [&] { Y += 14; P.Fill({InX,Y},{Long,4},Hex(0x0E1B28,.5f)); Y += 18; };
	const auto Name = [&](const FString& Line) { MenuKit::Fitted(P,Line,{InX,Y},Long,EFont::Sign,44,Mustard); Y += 62; };
	const auto Percent = [](float Mark) { return FString::Printf(TEXT("%d %s and %d%%"),int(Mark),int(Mark) == 1 ? TEXT("tier") : TEXT("tiers"),FMath::FloorToInt((Mark-float(int(Mark)))*100)); };
	if (EventCard == 0)
	{
		const Tide::Twist& T = Tide::Twists[Dare.Play];
		Small(FString(TEXT("Today on ")) + UTF8_TO_TCHAR(Tide::Islands[Dare.Map].Name)); Name(UTF8_TO_TCHAR(T.Name));
		Facts(Tide::WavesOn(Dare.Map,Dare.Level),T.Lives ? T.Lives : Tide::Grades[Dare.Level].Lives,Grade[Dare.Level]);
		Said(UTF8_TO_TCHAR(T.Line),32);
		Rule_();
		const int Run = DaysWon;
		P.Text(Run ? FString::Printf(TEXT("%d %s won"),Run,Run == 1 ? TEXT("day") : TEXT("days")) : FString(TEXT("Win a day")),{InX,Y},EFont::Sign,34,Mustard); Y += 50;
		Said(TEXT("They add up. Skip as many as you like. A win also brings two things for the beach bag."),28);
	}
	else if (EventCard == 1)
	{
		Small(FString(TEXT("This week on ")) + UTF8_TO_TCHAR(Tide::Islands[Big.Map].Name)); Name(UTF8_TO_TCHAR(Who.Name));
		Facts(Tide::GiantWaves,Tide::GiantLives,TEXT("5 tiers"));
		Said(bXl ? TEXT("More health and more thirst in extra large.") : TEXT("A giant that drinks at the tank and comes round again until it's beaten. Every sixth wave it's back, and tougher."),28);
		Rule_();
		Small(TEXT("Every ring that bursts"));
		P.Text(UTF8_TO_TCHAR(Who.Trick),{InX,Y},EFont::Sign,29,Mustard); Y += 46;
		Said(UTF8_TO_TCHAR(Who.Answer),28);
		Rule_();
		for (int T = 0; T < Tide::GiantTiers; ++T)
		{
			// What each tier brings, until it has brought it.
			const bool bHas = Mine && Mine->Mark >= float(T+1);
			const FVector2f C(Half+float(T-2)*96,Y+26);
			P.Text(bHas ? FString(TEXT("Done")) : FString::Printf(TEXT("+%d"),Tide::GiantShells[T]),C+FVector2f(bHas ? 0.f : 1.f,-28),EFont::Black,bHas ? 24 : 31,bHas ? Green : Cream,bHas ? EAlign::Center : EAlign::Right);
			if (!bHas) TideClubLocal::Shell(P,C+FVector2f(20,-7),14);
			MenuKit::Fitted(P,FString::Printf(TEXT("Tier %d"),T+1),C+FVector2f(0,12),88,EFont::ExtraBold,23,bHas ? Green : Foam,EAlign::Center);
		}
		Y += 76;
		MenuKit::Fitted(P,Xl ? TEXT("Extra large: ") + Percent(Xl->Mark) : Mine && Mine->Time > 0 ? TEXT("All five in ") + Clock(Mine->Time) : Mine ? TEXT("Your best: ") + Percent(Mine->Mark) : FString(TEXT("Beat all five and extra large opens")),{Half,Y},Long,EFont::ExtraBold,28,Mustard,EAlign::Center);
		Y += 40;
	}
	else
	{
		Small(FString(TEXT("This time on ")) + UTF8_TO_TCHAR(Tide::Islands[Race.Map].Name)); Name(TEXT("Eight towers, one clock"));
		Facts(Tide::TrialWaves,Tide::TrialLives,FString::Printf(TEXT("%s drives"),UTF8_TO_TCHAR(Tide::Cast[Race.Driver].Name)));
		Said(FString::Printf(TEXT("Send the next wave as soon as you dare. The clock waits between waves. A lost life costs %d seconds."),Tide::TrialFine),28);
		Rule_();
		int N = 0;
		for (const int K : Tide::Arrives) if (!(Race.Banned >> K & 1))
		{
			const FVector2f C(InX+Long*(float(N%4)+.5f)/4,Y+52+float(N/4)*112);
			P.Circle(C,47,Hex(0x0E1B28,.5f)); P.Standing(Art(K),C-FVector2f(54,60),{108,112});
			++N;
		}
		Y += 222;
		Rule_();
		for (int I = 0; I < 3; ++I)
		{
			// The times to beat, with the shells they bring.
			const bool bHas = Mine3 && Mine3->Medal >= 3-I;
			const FVector2f C(InX+Long*(float(I)+.5f)/3,Y+30);
			MedalAt(P,C-FVector2f(50,0),25,3-I);
			P.Text(I < 2 ? Clock(Tide::MedalTime(Race,Tide::Medal(3-I)),false) : FString(TEXT("Hold")),C+FVector2f(-14,-32),EFont::Black,32,Cream);
			if (bHas) P.Text(TEXT("Done"),C+FVector2f(-14,4),EFont::ExtraBold,24,Green);
			else { P.Text(FString::Printf(TEXT("+%d"),Tide::TrialShells[3-I]-Tide::TrialShells[Mine3 ? FMath::Clamp(Mine3->Medal,0,3) : 0]),C+FVector2f(-14,2),EFont::ExtraBold,26,Foam); TideClubLocal::Shell(P,C+FVector2f(38,19),12); }
		}
		Y += 74;
	}
	High[EventCard] = FMath::Min(Y+30-Box.Y,M.H-Box.Y-(bTwo ? 246.f : 160.f));
	// ---- and go
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	const FVector2f Go(M.W-590,M.H-134), Sized(560,104);
	if (bOld) MenuKit::Tag(P,{Half,Box.Y-22},TEXT("This replaces the game you could continue"),EPlate::Red,FString(),false,22,EAlign::Center);
	if (EventCard == 0) M.Button(P,"StartDay",bDay ? EPlate::Cream : EPlate::Mustard,Go,Sized,bDay ? TEXT("Play it again") : TEXT("Defend the tank"),42,[this,&M] { StartDay(M); },&Key,false);
	else if (!bOpen) M.Button(P,Starts[EventCard],EPlate::Off,Go,Sized,TEXT("Win on one island first"),34,[&M,Id = Starts[EventCard]] { M.Shake(Id); },nullptr,true);
	else if (EventCard == 1)
	{
		if (bXl) M.Button(P,"StartLarge",EPlate::Red,{Go.X,Go.Y-86},{560,72},TEXT("Extra large"),30,[this,&M,Week] { StartShow(M,Tide::GiantOn(Week,true)); },nullptr,true);
		M.Button(P,"StartBoss",EPlate::Mustard,Go,Sized,TEXT("Stop the giant"),42,[this,&M,Week] { StartShow(M,Tide::GiantOn(Week)); },&Key,false);
	}
	else M.Button(P,"StartTrial",Mine3 && Mine3->Medal == 3 ? EPlate::Cream : EPlate::Mustard,Go,Sized,Mine3 && Mine3->Time > 0 ? TEXT("Beat your time") : TEXT("Race the clock"),42,[this,&M] { StartShow(M,Tide::TrialOn(ThisTrial())); },&Key,false);
}

// ---------------------------------------------------------------- F1

void FTideBoard::ShowTuning(FTunePage& P)
{
	P.Number(TEXT("Boss of the week, weeks ahead"),TEXT(""),NAME_None,1,0,60,0,[] { return double(WeeksOn); },[](double V) { WeeksOn = int(V); }).Starts(0);
	P.Choice(TEXT("Or the next week of"),NAME_None,[] { TArray<FString> All; for (const Tide::Colossus& C : Tide::Colossi) All.Add(UTF8_TO_TCHAR(C.Name)); return All; },[] { return Tide::GiantOn(ThisWeek()).Boss-Tide::Van; },[](int32 V) { for (WeeksOn = 0; WeeksOn < Tide::Giants && Tide::GiantOn(ThisWeek()).Boss != Tide::Van+V; ++WeeksOn) {} });
	P.Number(TEXT("Tier the giant begins with"),TEXT(""),NAME_None,1,1,Tide::GiantTiers,0,[] { return double(TierFrom); },[](double V) { TierFrom = int(V); }).Starts(1);
	const auto Percent = [&P](const TCHAR* Title, FName Id, float& Number_) { P.Number(Title,TEXT("%"),Id,5,10,400,0,[&Number_] { return Number_*100.; },[&Number_](double V) { Number_ = float(V*.01); }).Starts(100); };
	Percent(TEXT("How tough the giant is"),"TideGiant",Settings.Giant);
	Percent(TEXT("How much the giant drinks"),"TideThirst",Settings.Thirst);
	P.Action(TEXT("Start the boss of the week now"),[] { if (auto* B = Live) B->Wanted = 1; });
	P.Action(TEXT("Start it in extra large"),[] { if (auto* B = Live) B->Wanted = 2; });
	P.Action(TEXT("Burst the giant's next ring"),[] { if (auto* B = Live) for (Tide::Unit& U : B->Game.Pack) if (U.Titan && U.Stage < Tide::GiantRings) U.Health = FMath::Min(U.Health,U.Max*(1-.25f*float(U.Stage+1))-1); });
	P.Action(TEXT("Put the giant in front of the tank"),[] { if (auto* B = Live) for (Tide::Unit& U : B->Game.Pack) if (U.Titan) U.Along = FMath::Max(U.Along,B->Game.Roads[U.Way].Length-120); });
	P.Number(TEXT("Time trial, trials ahead"),TEXT(""),NAME_None,1,0,104,0,[] { return double(TrialsOn); },[](double V) { TrialsOn = int(V); }).Starts(0);
	P.Action(TEXT("Start the time trial now"),[] { if (auto* B = Live) B->Wanted = 3; });
	P.Action(TEXT("A minute more on the clock"),[] { if (auto* B = Live; B && B->Game.Fair.On()) B->Game.Fair.Clock += 60; });
	P.Action(TEXT("Forget all event records"),[] { if (auto* B = Live) { for (auto& R : B->Records) R.Reset(); FMemory::Memzero(B->Felled); B->EventShells = 0; B->Write(); } });
}
