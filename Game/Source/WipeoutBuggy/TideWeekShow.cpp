// The boss of the week and the time trials around the rules in TideWeek.cpp: the page with all three events, what is on the screen in one, records and rewards, and F1.
#include "TideBoard.h"
#include "TideArt.h"
#include "TideTalents.h"
#include "TideCareer.h"
#include "Dom/JsonObject.h"
#include "TunePanel.h"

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
	bOnlyTry = From > 1 || C.Number > (C.Giant() ? Tide::WeekOf(Today()) : Tide::TrialOf(Today()));
	Ticket = C;
	Begin(C.Map,1,0,C.Seed);
	SawBurst = SawDrink = 1.e6f;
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
	if (C.Burst < SawBurst) { Play(M,TEXT("balloon_pops"),8,.9f*Loud); Play(M,TEXT("strike_sign"),4,.5f*Loud); }
	if (C.Drank < SawDrink) Play(M,TEXT("whirlpool_gulp"),3,.9f*Loud);
	SawBurst = C.Burst; SawDrink = C.Drank;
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
	F.Text(bDrank ? FString::Printf(TEXT("He drinks %d!"),C.Sip) : FString(TEXT("A ring bursts!")),{Mid,Floor-170*Size},EFont::Black,76*Size*In,bDrank ? Red : Mustard,EAlign::Center,9);
	F.Text(bDrank ? FString(TEXT("And off he goes again, just as he is")) : FString(UTF8_TO_TCHAR(Tide::Colossi[C.Boss-Tide::Van].Trick)),{Mid,Floor-74*Size},EFont::ExtraBold,34*Size,Cream,EAlign::Center,6);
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
	P.Plate(EPlate::Navy,At,{450,58});
	P.Image(RiderArt(C.Boss),At+FVector2f(10,4),{50,50});
	Fitted(P,UTF8_TO_TCHAR(Tide::Colossi[C.Boss-Tide::Van].Name),At+FVector2f(70,6),366,EFont::Sign,25,Cream,EAlign::Left);
	P.Text(FString::Printf(TEXT("Tier %d of %d"),U->Titan,Tide::GiantTiers),At+FVector2f(70,31),EFont::ExtraBold,20,Mustard);
	P.Text(FString::Printf(TEXT("Drinks %d at the tank"),Game.Thirst(*U)),At+FVector2f(434,31),EFont::ExtraBold,20,Cream,EAlign::Right);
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
		for (int B = 0; B < 7; ++B) if (C.Used >> B & 1) Line += (Line.IsEmpty() ? TEXT("He's used to ") : TEXT(" and ")) + FString(Kinds_[B]);
		if (!Line.IsEmpty()) P.Text(Line,{L+Long*.5f,164},EFont::ExtraBold,23,Cream,EAlign::Center,5);
	}
}

FString FTideBoard::EndOfShow() const
{
	const bool bWon = Game.State == Tide::Phase::Won;
	if (Event.Trial()) return bWon ? FString(TEXT("Right on time!")) : FString(TEXT("The tank ran out first!"));
	return bWon ? FString(TEXT("The giant gives up!")) : Game.Fair.Beaten ? FString::Printf(TEXT("%d of %d tiers beaten"),Game.Fair.Beaten,Tide::GiantTiers) : FString(TEXT("The giant drank it all!"));
}

void FTideBoard::EndShow(const FPainter& P, float X) const
{
	using namespace TideShows;
	const bool bWon = Game.State == Tide::Phase::Won;
	if (Event.Giant()) Tiers(P,{X+960,520},28,FMath::Min(Tide::GiantMark(Game.Fair),float(Tide::GiantTiers)*FMath::Clamp(Ended,0.f,1.f)),92);
	else if (bWon)
	{
		const int Medal = int(Tide::MedalFor(Game.Fair,Game.TrialTime()));
		const float U = FMath::Clamp((Ended-.3f)/.35f,0.f,1.f);
		if (U > 0) MedalAt(P,{X+800,514},40*(U < .6f ? U/.6f*1.3f : 1.3f-.3f*(U-.6f)/.4f),Medal);
		P.Text(Clock(Game.TrialTime()),{X+864,480},EFont::Black,58,Cream);
	}
	Fitted(P,EventNews,{X+960,bWon || Event.Giant() ? 568.f : 496.f},900,EFont::ExtraBold,30,Mustard,EAlign::Center);
	if (Event.Trial() && bWon && Game.Book.Leaked > 0) P.Text(FString::Printf(TEXT("%d seconds of it for lost lives"),Game.Book.Leaked*Tide::TrialFine),{X+960,622},EFont::Bold,27,Cream,EAlign::Center);
	else if (!bWon) P.Wrapped(Event.Giant() ? FString(UTF8_TO_TCHAR(Tide::Colossi[Event.Boss-Tide::Van].Answer)) : Advice(),{X+530,Event.Giant() ? 618.f : 560.f},860,EFont::Bold,28,Cream,1.1f,EAlign::Center);
}

// ---------------------------------------------------------------- the page

void FTideBoard::EventDoor(SMenuScreens& M, FPainter& P, float X)
{
	const int Now = Today(), Week = ThisWeek();
	const Tide::Contest Big = Tide::GiantOn(Week);
	const FShowRecord* Trial = RecordOf(Trials,ThisTrial());
	const int Done = (Beaten(Now) ? 1 : 0) + (RecordOf(Regular,Week) ? 1 : 0) + (Trial && Trial->Medal ? 1 : 0);
	M.Button(P,"Today",Done == 3 ? EPlate::Teal : EPlate::Mustard,{X+250,28},{350,71},FString::Printf(TEXT("     Events  %d/3"),Done),29,[this,&M] { View = EView::Today; M.Sound(TEXT("ui_click"),3); M.Spots.Focus("StartDay"); },nullptr,true);
	// Whoever is the giant this week looks over the sign.
	P.Standing(RiderArt(Big.Boss),{X+256,10},{92,92});
}

/** All three side by side: today's game, the boss of the week and the time trial. Below them everybody who was beaten as a giant. */
void FTideBoard::ShowEvents(SMenuScreens& M, FPainter& P, float X)
{
	using namespace TideShows;
	const int Now = Today();
	const bool bOpen = Festive();
	P.Text(TEXT("Events"),{X+960,20},EFont::Sign,72,Mustard,EAlign::Center,6,5);
	P.Text(TEXT("The same for everybody, without souvenirs or the workshop."),{X+960,114},EFont::ExtraBold,30,Cream,EAlign::Center,4);
	constexpr float Wide = 586, High = 706;
	const auto Card_ = [&P,X](int I, const TCHAR* Title, const FString& Until)
	{
		const FVector2f At(X+60+float(I)*607,172);
		P.Plate(EPlate::Navy,At,{Wide,High});
		P.Text(Title,At+FVector2f(26,16),EFont::Sign,35,Mustard);
		P.Text(Until,At+FVector2f(Wide-26,22),EFont::ExtraBold,25,Cream,EAlign::Right);
		return At;
	};
	/** The island on the left, its name and three lines on the right. */
	const auto Place_ = [&P](FVector2f At, int Map, const FString& A, const FString& B, const FString& C)
	{
		Little(P,Map,At+FVector2f(26,72),.9f);
		const FVector2f R = At+FVector2f(330,74);
		P.Wrapped(UTF8_TO_TCHAR(Tide::Islands[Map].Name),R,236,EFont::Sign,31,Cream,1.05f);
		P.Text(A,R+FVector2f(0,86),EFont::ExtraBold,26,Cream); P.Text(B,R+FVector2f(0,120),EFont::ExtraBold,26,Cream); P.Text(C,R+FVector2f(0,154),EFont::ExtraBold,26,Cream);
	};
	const auto Head = [&P](FVector2f At, const FString& Name, const FString& Line)
	{
		P.Fill(At+FVector2f(26,290),{Wide-52,4},Hex(0x0E1B28,.6f));
		Fitted(P,Name,At+FVector2f(Wide*.5f,304),Wide-52,EFont::Sign,37,Cream);
		P.Wrapped(Line,At+FVector2f(30,354),Wide-60,EFont::Bold,26,Cream,1.08f,EAlign::Center);
	};
	const auto Under = [&P](FVector2f At, const FString& Line) { Fitted(P,Line,At+FVector2f(Wide*.5f,534),Wide-40,EFont::ExtraBold,26,Mustard); };
	const auto Shut = [&M,&P](FVector2f At, FName Id)
	{
		M.Button(P,Id,EPlate::Off,At+FVector2f(26,594),{Wide-52,88},TEXT("Win on one island first"),30,[&M,Id] { M.Shake(Id); },nullptr,true);
	};

	// Today's game.
	{
		const FVector2f At = Card_(0,TEXT("Game of the day"),TEXT("Until midnight"));
		const Tide::Dare D = Tide::Daily(Now);
		const Tide::Twist& Rule = Tide::Twists[D.Play];
		const int Lives = Rule.Lives ? Rule.Lives : Tide::Grades[D.Level].Lives, Run = InRow();
		Place_(At,D.Map,Grade[D.Level],FString::Printf(TEXT("%d waves"),Tide::WavesOn(D.Map,D.Level)),FString::Printf(TEXT("%d %s"),Lives,Lives == 1 ? TEXT("life") : TEXT("lives")));
		Head(At,UTF8_TO_TCHAR(Rule.Name),UTF8_TO_TCHAR(Rule.Line));
		for (int I = 0; I < 7; ++I)
		{
			const bool bHas = I < (Run ? (Run-1)%7+1 : 0);
			const FVector2f C = At+FVector2f(Wide*.5f+float(I-3)*70,486);
			P.Circle(C,27,bHas ? Mustard : Hex(0x0E1B28,.7f),4,bHas ? Ink : Hex(0x5B7288));
			P.Star(C,16,bHas ? Cream : Hex(0x5B7288));
		}
		Under(At,Longest ? FString::Printf(TEXT("%d %s in a row. Your best: %d"),Run,Run == 1 ? TEXT("day") : TEXT("days"),Longest) : FString(TEXT("Win every day and count how far you get.")));
		M.Button(P,"StartDay",Beaten(Now) ? EPlate::Teal : EPlate::Mustard,At+FVector2f(26,594),{Wide-52,88},Beaten(Now) ? TEXT("Won! Play it again") : TEXT("Defend the tank"),36,[this,&M] { StartDay(M); },nullptr,true);
	}
	// The boss of the week.
	{
		const int Week = ThisWeek();
		const Tide::Contest C = Tide::GiantOn(Week);
		const Tide::Colossus& Who = Tide::Colossi[C.Boss-Tide::Van];
		const FShowRecord* R = RecordOf(Regular,Week);
		const FShowRecord* Xl = RecordOf(Large,Week);
		const bool bXl = bAll || (R && R->Mark >= float(Tide::GiantTiers));
		const FVector2f At = Card_(1,TEXT("Boss of the week"),Left(Tide::GiantDays(Now)));
		Place_(At,C.Map,TEXT("Five tiers"),FString::Printf(TEXT("%d waves"),Tide::GiantWaves),FString::Printf(TEXT("%d lives"),Tide::GiantLives));
		P.Standing(RiderArt(C.Boss),At+FVector2f(44,62+4*FMath::Sin(M.Now*1.7)),{246,226});
		Head(At,UTF8_TO_TCHAR(Who.Name),FString::Printf(TEXT("He drinks at the tank and comes round again until he's beaten. Every ring that bursts: %s."),*FString(UTF8_TO_TCHAR(Who.Trick)).ToLower()));
		Tiers(P,At+FVector2f(Wide*.5f,482),27,R ? R->Mark : 0,78);
		Under(At,!R ? FString(TEXT("Every tier brings shells.")) : Xl ? FString::Printf(TEXT("Extra large: %d %s and %d%%"),int(Xl->Mark),int(Xl->Mark) == 1 ? TEXT("tier") : TEXT("tiers"),FMath::FloorToInt((Xl->Mark-int(Xl->Mark))*100)) : R->Time > 0 ? FString::Printf(TEXT("All five in %s"),*Clock(R->Time)) : FString::Printf(TEXT("Your best: %d %s and %d%%"),int(R->Mark),int(R->Mark) == 1 ? TEXT("tier") : TEXT("tiers"),FMath::FloorToInt((R->Mark-int(R->Mark))*100)));
		if (!bOpen) Shut(At,"StartBoss");
		else
		{
			M.Button(P,"StartBoss",EPlate::Mustard,At+FVector2f(26,594),{bXl ? 300.f : Wide-52,88},TEXT("Stop the giant"),bXl ? 30 : 36,[this,&M,Week] { StartShow(M,Tide::GiantOn(Week)); },nullptr,true);
			if (bXl) M.Button(P,"StartLarge",EPlate::Red,At+FVector2f(338,594),{222,88},TEXT("Extra large"),29,[this,&M,Week] { StartShow(M,Tide::GiantOn(Week,true)); },nullptr,true);
		}
	}
	// The time trial.
	{
		const int Number = ThisTrial();
		const Tide::Contest C = Tide::TrialOn(Number);
		const FShowRecord* R = RecordOf(Trials,Number);
		const FVector2f At = Card_(2,TEXT("Time trial"),Left(Tide::TrialDays(Now)));
		Place_(At,C.Map,FString::Printf(TEXT("%d waves"),Tide::TrialWaves),FString::Printf(TEXT("%d lives"),Tide::TrialLives),FString::Printf(TEXT("%s drives"),UTF8_TO_TCHAR(Tide::Cast[C.Driver].Name)));
		P.Standing(UTF8_TO_TCHAR(Tide::Cast[C.Driver].Art),At+FVector2f(84,92),{170,180});
		Head(At,TEXT("Eight towers and a clock"),FString::Printf(TEXT("Send the next wave as soon as you dare. The clock waits between waves. A lost life costs %d seconds."),Tide::TrialFine));
		int N = 0;
		for (const int K : Tide::Arrives) if (!(C.Banned >> K & 1)) P.Standing(Art(K),At+FVector2f(29+float(N++)*66.5f,440),{62,68});
		// The times to beat, and one's own.
		for (int I = 0; I < 3; ++I)
		{
			const FVector2f A = At+FVector2f(36+float(I)*126,532);
			MedalAt(P,A+FVector2f(0,16),15,3-I);
			P.Text(I < 2 ? Clock(Tide::MedalTime(C,Tide::Medal(3-I)),false) : FString(TEXT("Hold")),A+FVector2f(22,0),EFont::ExtraBold,26,Cream);
		}
		P.Text(R && R->Time > 0 ? TEXT("You: ") + Clock(R->Time) : FString(TEXT("You: none yet")),At+FVector2f(Wide-26,532),EFont::ExtraBold,26,R ? MedalTint(R->Medal) : Mustard,EAlign::Right);
		if (!bOpen) Shut(At,"StartTrial");
		else M.Button(P,"StartTrial",R && R->Medal == 3 ? EPlate::Teal : EPlate::Mustard,At+FVector2f(26,594),{Wide-52,88},R && R->Time > 0 ? TEXT("Beat your time") : TEXT("Race the clock"),36,[this,&M,Number] { StartShow(M,Tide::TrialOn(Number)); },nullptr,true);
	}
	// Everybody who was a giant once.
	P.Plate(EPlate::Navy,{X+60,896},{1800,164});
	P.Wrapped(TEXT("Giants you have beaten"),{X+86,930},210,EFont::Sign,30,Mustard,1.1f);
	for (int I = 0; I < Tide::Giants; ++I)
	{
		const FVector2f A(X+312+float(I)*153,900);
		const int Most = FMath::Max(Felled[0][I],Felled[1][I]);
		P.Standing(RiderArt(Tide::Van+I),A,{136,112},Most ? FLinearColor::White : FLinearColor(.07f,.11f,.17f));
		for (int T = 0; T < Tide::GiantTiers; ++T) P.Circle(A+FVector2f(16+float(T)*26,128),9,T < Felled[1][I] ? Red : T < Felled[0][I] ? Mustard : Hex(0x0E1B28),3,T < Most ? Ink : Hex(0x5B7288));
	}
	if (!Waiting().IsEmpty()) P.Text(TEXT("A new game replaces the one you could continue."),{M.W-40-(M.W-1920)*.5f,60},EFont::Bold,22,Cream,EAlign::Right,3);
	M.Button(P,"Back",EPlate::Cream,{X+33,28},{200,71},TEXT("Back"),30,[this,&M] { Back(M); },nullptr,true);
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
