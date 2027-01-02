// The journey on the screen: who drives, the map with its forks, the shop, the repair and what happens on the way, and how it ended.
#include "TideArt.h"
#include "TideCurses.h"
#include "Dom/JsonObject.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "TunePanel.h"
#include "TuneMenu.h"

using namespace Sign;
using TideArt::RiderArt;

namespace TideClubLocal { void Shell(const Sign::FPainter& P, FVector2f C, float R); }
namespace TideJourneyLocal
{
	using FStage = Tide::Journey::Stage;
	static MenuKit::FSpring Lift[Tide::Stops*Tide::Lanes];
	/** What the page on the right talks about. */
	static int Column = 0, Lane = 0, Turn = -1; // what the page is about, and for how far along the way it was opened
	FString Said(const char* Words) { return UTF8_TO_TCHAR(Words); }
	FName Spot(int C, int L) { return FName(*FString::Printf(TEXT("Stop%d_%d"),C,L)); }

	const TCHAR* ArtOf(const Tide::Outcome& E)
	{
		switch (E.What)
		{
		case Tide::Deed::Cash: return TEXT("shop-piggy-bank");
		case Tide::Deed::Lives: return TEXT("life-ring-0");
		case Tide::Deed::Room: return TEXT("shop-fuel-pump");
		case Tide::Deed::Lesson: return TEXT("shop-stunt-school");
		case Tide::Deed::Hex: return TEXT("giant-mode");
		case Tide::Deed::Start: return TEXT("shop-head-start");
		case Tide::Deed::Calm: return TEXT("check");
		default: return TEXT("lucky-penny");
		}
	}
	/** What somebody gets or loses, in a few words. Once it has happened, a prize and a curse have names. */
	FString Words(const Tide::Outcome& E, bool bHappened)
	{
		const int N = E.Much, Abs = FMath::Abs(N);
		const TCHAR* Sign = N < 0 ? TEXT("-") : TEXT("+");
		switch (E.What)
		{
		case Tide::Deed::Cash: return FString::Printf(TEXT("%s%d dollars"),Sign,Abs);
		case Tide::Deed::Lives: return bHappened && !N ? FString(TEXT("The tank is full")) : FString::Printf(TEXT("%s%d %s"),Sign,Abs,Abs == 1 ? TEXT("life") : TEXT("lives"));
		case Tide::Deed::Room: return FString::Printf(TEXT("Tank holds %d more"),N);
		case Tide::Deed::Lesson: return bHappened && !N ? FString(TEXT("Your driver knows it all")) : FString::Printf(TEXT("+%d driver level%s"),N,N == 1 ? TEXT("") : TEXT("s"));
		case Tide::Deed::Prize: return bHappened ? Said(Tide::Rewards[N].Name) : FString(TEXT("A prize"));
		case Tide::Deed::Lose: return bHappened ? FString::Printf(TEXT("%s is gone"),UTF8_TO_TCHAR(Tide::Rewards[N].Name)) : FString(TEXT("One of your prizes goes"));
		case Tide::Deed::Hex: return bHappened ? FString::Printf(TEXT("Next island: %s"),UTF8_TO_TCHAR(Tide::Hexes[N].Name)) : FString(N > 1 ? TEXT("A bad curse next") : TEXT("A curse next"));
		case Tide::Deed::Start: return FString::Printf(TEXT("%s%d%% XP next"),Sign,Abs);
		case Tide::Deed::Calm: return TEXT("No tricks next");
		default: return FString();
		}
	}
	FString Words(const Tide::Outcome (&E)[2])
	{
		FString All = Words(E[0],false);
		if (E[1].What != Tide::Deed::None) All += TEXT(", ") + Words(E[1],false);
		return All.IsEmpty() ? FString(TEXT("Nothing")) : All;
	}
	FString SignArt(const Tide::Stop& S) { const Tide::StopRule& R = Tide::Signs[S.Sign]; return Said(R.Hex >= 0 ? Tide::Hexes[R.Hex].Art : R.Art); }
	FString LootArt(const Tide::Stop& S)
	{
		switch (S.Gets)
		{
		case Tide::Bounty::Prize: return Said(Tide::Rewards[S.Much].Art);
		case Tide::Bounty::Cash: return ArtOf({ Tide::Deed::Cash, 1 });
		case Tide::Bounty::Lives: return ArtOf({ Tide::Deed::Lives, 1 });
		default: return ArtOf({ Tide::Deed::Lesson, 1 });
		}
	}
	FString LootWords(const Tide::Stop& S)
	{
		switch (S.Gets)
		{
		case Tide::Bounty::Prize: return Said(Tide::Rewards[S.Much].Name);
		case Tide::Bounty::Cash: return FString::Printf(TEXT("%d dollars"),S.Much);
		case Tide::Bounty::Lives: return FString::Printf(TEXT("%d lives"),S.Much);
		default: return FString::Printf(TEXT("%d driver levels"),S.Much);
		}
	}
	/** A round badge. Without a picture it is a question mark. */
	void Badge(const FPainter& P, FVector2f C, float R, const FString& Art, const FLinearColor& Color)
	{
		P.Circle(C,R,Color,3,Cream);
		if (Art.IsEmpty()) P.Text(TEXT("?"),C-FVector2f(0,R*.98f),EFont::Black,R*1.45f,Cream,EAlign::Center);
		else P.Standing(Art,C-FVector2f(R*.72f,R*.72f),FVector2f(R*1.44f,R*1.44f));
	}
	void WayBadge(const FPainter& P, FVector2f C, float R, Tide::Way W)
	{
		if (W == Tide::Way::Straight) return;
		Badge(P,C,R,W == Tide::Way::Shop ? FString(TEXT("car-shopping-cart")) : W == Tide::Way::Repair ? FString(TEXT("shop-toolbox")) : FString(),W == Tide::Way::Shop ? Teal : W == Tide::Way::Repair ? Hex(0x1F6FB8) : Hex(0xB0458A));
	}
	/** A road drawn by hand: short strokes with gaps. */
	void Road(const FPainter& P, FVector2f A, FVector2f B, const FLinearColor& Color, float Thick)
	{
		const float Long = FVector2f::Distance(A,B);
		const int N = FMath::Max(int(Long/20),1);
		for (int I = 0; I < N; ++I)
		{
			const FVector2f C = FMath::Lerp(A,B,(float(I)+.2f)/float(N)), D = FMath::Lerp(A,B,(float(I)+.8f)/float(N));
			const FVector2f Both[] = { C, D };
			P.Line(Both,Color,Thick);
		}
	}
	/** Small signs in a row with everything that just came. */
	void Came(const FPainter& P, const Tide::Journey& J, FVector2f At, float Wide, bool bMiddle = false)
	{
		// One row stands in the middle, like the words above it.
		float All = -14;
		for (const Tide::Outcome& E : J.Brought) All += MenuKit::TagWidth(Words(E,true),true,28)+14;
		FVector2f A = At;
		if (bMiddle && All < Wide) A.X += (Wide-All)*.5f;
		for (const Tide::Outcome& E : J.Brought)
		{
			const FString W = Words(E,true), Icon = E.What == Tide::Deed::Prize || E.What == Tide::Deed::Lose ? Said(Tide::Rewards[E.Much].Art) : E.What == Tide::Deed::Hex ? Said(Tide::Hexes[E.Much].Art) : FString(ArtOf(E));
			const float Long = MenuKit::TagWidth(W,true,28);
			if (A.X > At.X && A.X+Long > At.X+Wide) { A.X = At.X; A.Y += 62; }
			const bool bBad = E.What == Tide::Deed::Hex || E.What == Tide::Deed::Lose || E.Much < 0;
			MenuKit::Tag(P,A,W,bBad ? EPlate::Red : EPlate::Teal,Icon,false,28);
			A.X += Long+14;
		}
	}
}

FString FTideBoard::TourLine() const
{
	if (!bOnTour) return ToursWon ? FString::Printf(TEXT("%d of %d won"),FMath::Min(ToursWon,Tide::HardSteps+1),Tide::HardSteps+1) : FString(TEXT("Seven islands, one king"));
	return Tour.Over() ? FString(TEXT("You are back home")) : FString::Printf(TEXT("%d of %d islands held"),Tour.Done,Tide::Stops);
}

void FTideBoard::NoteTour(FJsonObject& Data) const
{
	if (ToursWon) Data.SetNumberField(TEXT("ToursWon"),ToursWon);
	if (bOnTour) Data.SetStringField(bTourHelped ? TEXT("TourHelped") : TEXT("Tour"),UTF8_TO_TCHAR(Tour.Write().c_str()));
}

void FTideBoard::RecallTour(const FJsonObject& Data)
{
	if (int32 Had = 0; Data.TryGetNumberField(TEXT("ToursWon"),Had)) ToursWon = TourStep = FMath::Clamp(Had,0,Tide::HardSteps+1);
	TourStep = FMath::Min(TourStep,Tide::HardSteps);
	FString Line;
	bTourHelped = Data.TryGetStringField(TEXT("TourHelped"),Line);
	if (!bTourHelped && !Data.TryGetStringField(TEXT("Tour"),Line)) return;
	bOnTour = Tour.Read(TCHAR_TO_UTF8(*Line));
	FSafeFile::EFound Found;
	if (bOnTour) Camp.Load(Found)->TryGetStringField(TEXT("Game"),Camped);
}

void FTideBoard::SetOut(SMenuScreens& M)
{
	Tour = Tide::SetOut(unsigned(FMath::RandRange(1,2000000000)),TourStep,Known(Driver) ? Driver : 0);
	bOnTour = true; bTourHelped = false; Camped.Reset();
	TideJourneyLocal::Column = 0; TideJourneyLocal::Lane = 1;
	M.PageAt = M.Now; FTideSound::Travels(M,FTideSound::EStep::SetsOut); M.Spots.Focus(TideJourneyLocal::Spot(0,1));
	Write();
}

/** Ashore: the island begins, or goes on where it was left. The usual game that waits stays as it is meanwhile. */
void FTideBoard::Land(SMenuScreens& M)
{
	if (!bOnTour || Tour.Now != TideJourneyLocal::FStage::Island) return;
	if (bTouring) StepOff();
	if (Usual < 0) { Usual = Island; UsualLevel = Level; }
	Aside = Kept; Kept = Camped; Day = -1;
	const bool bBack = Also(TEXT("journey")) == UTF8_TO_TCHAR(Tour.Write().c_str());
	bNextStop = true;
	if (!bBack || !Resume()) { Kept.Reset(); bNextStop = true; Begin(Tour.Here().Map,1); }
	FTideSound::Travels(M,FTideSound::EStep::Ashore);
}

/** Back on the map. What was built so far is kept. */
void FTideBoard::StepOff()
{
	Camped = Kept; Kept = Aside; Aside.Reset(); bTouring = false;
}

void FTideBoard::ResumeTour(int Lives)
{
	if (!bTouring) return;
	Game.Full = Tour.Full; Game.Life = FMath::Clamp(Lives,1,Game.Full);
}

void FTideBoard::EndStop(SMenuScreens& M)
{
	AtWheel(M,false); Forget();
	if (bPretend) bTourHelped = true;
	Tour.Finish(Game);
	if (Game.State == Tide::Phase::Won && !bTourHelped) ++EventShells; // every island that was held leaves something for the workshop, also on a lost journey
	if (Tour.Now == TideJourneyLocal::FStage::Won && !bTourHelped) ToursWon = FMath::Max(ToursWon,Tour.Step+1);
	Write();
	if (Game.State == Tide::Phase::Won) M.Sound(TEXT("unlock_new")); else Play(M,TEXT("tank_burst"),1,.8f);
}

void FTideBoard::TourEnd(SMenuScreens& M, FPainter& P, float X)
{
	using namespace TideJourneyLocal;
	const bool bWon = Game.State == Tide::Phase::Won;
	const float Mid = M.W*.5f, Top = (M.H-1080)*.5f, Age = Ended;
	float Fall = 0, Sway = 0;
	if (!FGameSettings::Live.bCalm) Drop(Age/.75f,Fall,Sway);
	const FPainter S = P.Group({Mid-500,Top-14+Fall},{1000,196},1,Sway,{.5f,-1.1f});
	S.Rope(120,0); S.Rope(862,0); S.Plate(bWon ? EPlate::Rivets : EPlate::Red,{0,0},{1000,196});
	MenuKit::Fitted(S,Tour.Now == FStage::Won ? TEXT("THE KING BOWS OUT!") : bWon ? TEXT("ONE ISLAND FURTHER!") : TEXT("THE TANK WENT SURFING!"),{500,26},910,EFont::Sign,80,bWon ? Mustard : Cream,EAlign::Center);
	MenuKit::Fitted(S,bWon ? FString::Printf(TEXT("%s held. That makes %d of %d."),UTF8_TO_TCHAR(Tide::Islands[Island].Name),Tour.Done,Tide::Stops) : FString::Printf(TEXT("The journey ends on %s, in wave %d of %d."),UTF8_TO_TCHAR(Tide::Islands[Island].Name),Game.Wave,Game.Last()),{500,130},910,EFont::Bold,33,Cream,EAlign::Center);
	P.Layer = S.Layer;
	const float In = EaseOut(FMath::Clamp((Age-.45f)/.35f,0.f,1.f));
	if (In <= 0) return;
	const FVector2f A(Mid-560,Top+250+(1-In)*60);
	const FPainter Q = P.Faded(In);
	const bool bMore = bWon && !Tour.Over();
	Q.Plate(EPlate::Navy,A,{1120,bMore ? 440.f : 240.f});
	const TPair<FString,FString> Numbers[] = { { FString::FromInt(Game.Wave), TEXT("waves") }, { Number(Game.Popped), TEXT("wipeouts") }, { FString::Printf(TEXT("%d / %d"),Game.Life,Game.Full), TEXT("lives left") } };
	for (int I = 0; I < 3; ++I)
	{
		const float C = Mid+float(I-1)*340;
		Q.Text(Numbers[I].Key,{C,A.Y+50},EFont::Black,76,I == 2 ? Mustard : Cream,EAlign::Center);
		Q.Text(Numbers[I].Value,{C,A.Y+138},EFont::ExtraBold,31,Cream,EAlign::Center);
	}
	if (bMore)
	{
		Q.Fill({A.X+40,A.Y+212},{1040,4},Hex(0x0E1B28,.6f));
		Q.Text(TEXT("The island thanks you with"),{A.X+44,A.Y+236},EFont::Sign,30,Mustard);
		Came(Q,Tour,{A.X+44,A.Y+292},1030);
	}
	P.Layer = Q.Layer;
	if (Age < 1.f) return;
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	M.Button(P,"TourOn",EPlate::Mustard,{Mid-420,Top+770},{840,112},Tour.Over() ? TEXT("How the journey went") : TEXT("Back to the map"),44,[this,&M] { if (Tour.Now == FStage::Won) FTideSound::Travels(M,FTideSound::EStep::Won); else M.Sound(TEXT("ui_click"),3); bSetup = true; },&Key,false);
}

void FTideBoard::ShowJourney(SMenuScreens& M, FPainter& P, float X)
{
	using namespace TideJourneyLocal;
	if (!bOnTour) { TourStart(M,P); return; }
	if (Tour.Over()) { TourResult(M,P); return; }
	const int At = int(Tour.Path.size()); // the column that comes next
	const bool bMap = Tour.Now == FStage::Map;
	// A step further, and it is about the next island.
	if (const int Now_ = At*2+(bMap ? 1 : 0); Turn != Now_)
	{
		Turn = Now_;
		if (bMap && At < Tide::Stops) { Column = At; for (int L = Tide::Lanes-1; L >= 0; --L) if (Tour.Open() >> L & 1) Lane = L; M.Spots.Focus(Spot(Column,Lane)); }
	}
	// With keys the page talks about whatever they are on.
	if (!M.bPointing) for (int C = 0; C < Tide::Stops; ++C) for (int L = 0; L < Tide::Lanes; ++L) if (M.On(Spot(C,L))) { Column = C; Lane = L; }
	if (!bMap) { Column = At-1; Lane = Tour.Path.back(); }
	if (!Tour.At(Column,Lane).On()) { Column = FMath::Min(At,Tide::Stops-1); for (int L = 0; L < Tide::Lanes; ++L) if (Tour.Open() >> L & 1) Lane = L; }
	const Tide::Stop S = Tour.At(Column,Lane);
	Frame(M,P,Tour.Step ? FString::Printf(TEXT("The journey  +%d"),Tour.Step) : FString(TEXT("The journey")),S.Map);
	MenuKit::Purse(P,M.W-30,22,TEXT("shop-piggy-bank"),Number(Tour.Cash),TEXT("dollars"),TEXT("to spend"));
	const float Left = 34, Room = M.W-34-624, Floor = M.H-158;
	if (Tour.Now == FStage::Visit) TourVisit(M,P,{Left,130},{Room,Floor-150});
	else
	{
		// ---- the map, on paper
		const FVector2f Sheet(Left,126), Size(Room,Floor-142);
		P.Plate(EPlate::Cream,Sheet,Size);
		const float Pitch = (Size.X-40)/Tide::Stops, Card_ = FMath::Min(Pitch-42,156.f), Tall = Card_*.9f; // room for the roads between two columns
		const auto Where = [&](int C, int L) { const float Wave_ = C == Tide::Stops-1 ? 0.f : float((C*37+L*53)%3-1)*20; return Sheet+FVector2f(20+Pitch*(float(C)+.5f),Size.Y*(C == Tide::Stops-1 ? .5f : .18f+.32f*float(L))+Wave_); };
		// The roads on from the one being looked at stand out, and are drawn last. That's what makes the choice.
		for (int Pass = 0; Pass < 2; ++Pass) for (int C = 0; C+1 < Tide::Stops; ++C) for (int L = 0; L < Tide::Lanes; ++L) for (int N = 0; N < Tide::Lanes; ++N) if (Tour.At(C,L).Roads >> N & 1)
		{
			const bool bOn = C == Column && L == Lane && C >= At;
			if (bOn != (Pass == 1)) continue;
			const bool bWent = C+1 < At && Tour.Path[C] == L && Tour.Path[C+1] == N, bCan = C+1 == At && Tour.Path[C] == L && bMap, bLost = C+1 < At || (C+1 == At && Tour.Path[C] != L);
			const FVector2f Out(Card_*.5f,0);
			Road(P,Where(C,L)+Out,Where(C+1,N)-Out,bWent ? Teal : bCan ? Red : bOn ? Hex(0xB0458A) : Hex(0x6B5A44,bLost ? .2f : .5f),bWent || bCan || bOn ? 9.f : 5.f);
		}
		for (int C = 0; C < Tide::Stops; ++C) for (int L = 0; L < Tide::Lanes; ++L)
		{
			const Tide::Stop O = Tour.At(C,L);
			if (!O.On()) continue;
			const FName Id = Spot(C,L);
			const bool bBeen = C < At && Tour.Path[C] == L, bHeld = bBeen && C < Tour.Done, bOpen = bMap && C == At && (Tour.Open() >> L & 1), bPast = C < At && !bBeen, bHere = C == Column && L == Lane;
			const float Up = Lift[C*Tide::Lanes+L].To(M.On(Id) || bHere ? 1.f : 0.f,M.Dt), Big = C == Tide::Stops-1 ? 1.14f : 1.f;
			const FVector2f Box(Card_*Big,Tall*Big), Mid = Where(C,L)+FVector2f(M.ShakeOf(Id),bOpen && !FGameSettings::Live.bCalm ? 3*FMath::Sin(float(FMath::Fmod(M.Now,100.))*3+float(L)) : 0.f);
			const FPainter Q = P.Group(Mid-Box*.5f,Box,1+.07f*Up,(C*5+L*3)%2 ? 1.2f : -1.2f);
			if (bHere) Q.FocusRing({0,0},Box,14,bOpen || bBeen ? Mustard : Cream);
			Q.Outlined({0,0},Box,bHeld ? Teal : bOpen ? Mustard : Cream,12,4);
			MenuKit::Photo(Q,Photo(O.Map),{8,8},{Box.X-16,Box.Y-40},1.05f,{.5f,.5f},bPast ? FLinearColor(.45f,.45f,.48f) : FLinearColor::White);
			MenuKit::Fitted(Q,Said(Tide::Islands[O.Map].Name),{Box.X*.5f,Box.Y-31},Box.X-16,EFont::Sign,20,bHeld ? Cream : Ink,EAlign::Center);
			if (bHeld) Q.Piece(TEXT("check"),{Box.X*.5f-26,Box.Y*.5f-44},{52,52});
			else if (!bPast)
			{
				// What comes before it, its rule, and what it gives.
				if (!bBeen) WayBadge(Q,{15,18},20,O.Before);
				if (O.Sign) Badge(Q,{Box.X-15,18},20,SignArt(O),Red);
				if (C+1 < Tide::Stops) Badge(Q,{Box.X-15,Box.Y-50},20,LootArt(O),Green);
				else Q.Standing(RiderArt(O.Boss),{Box.X*.5f-46,-46},{92,104});
			}
			P.Layer = Q.Layer;
			M.Add(Id,Mid-Box*.5f,Box,[this,&M,C,L,bOpen,Id]
			{
				if (Column == C && Lane == L) { if (bOpen) GoTo(M,L); else if (Tour.Now == FStage::Map) M.Shake(Id); return; }
				Column = C; Lane = L; M.Sound(TEXT("ui_click"),3);
			},true);
		}
	}

	// ---- what travels along
	{
		const FVector2f Bar(Left,Floor), Size(Room,124);
		P.Plate(EPlate::Navy,Bar,Size);
		P.Standing(Said(Tide::Cast[Tour.Driver].Art),Bar+FVector2f(18,10),{104,104});
		P.Text(FString::Printf(TEXT("Level %d"),Tour.Level),Bar+FVector2f(134,24),EFont::Sign,30,Mustard);
		P.Text(Tour.Level >= Tide::TopLevel ? TEXT("knows it all") : TEXT("your driver"),Bar+FVector2f(134,64),EFont::ExtraBold,25,Cream);
		P.Image(Tour.Lives*3 > Tour.Full ? TEXT("tank-face-calm") : TEXT("tank-face-worried"),Bar+FVector2f(318,26),{92,74});
		P.Text(FString::Printf(TEXT("%d / %d"),Tour.Lives,Tour.Full),Bar+FVector2f(424,20),EFont::Black,40,Tour.Lives*3 > Tour.Full ? Cream : Red);
		P.Text(TEXT("lives"),Bar+FVector2f(424,68),EFont::ExtraBold,25,Cream);
		TArray<int> Has;
		for (int I = 0; I < Tide::Prizes; ++I) if (Tour.Taken >> I & 1) Has.Add(I);
		const float Space = Size.X-590-260, Each = Has.Num() ? FMath::Min(70.f,Space/float(Has.Num())) : 0;
		if (!Has.Num()) P.Wrapped(TEXT("No prizes yet. Islands and shops have them."),Bar+FVector2f(590,32),Space-20,EFont::Bold,25,Cream,1.1f);
		for (int I = 0; I < Has.Num(); ++I)
		{
			const FVector2f C = Bar+FVector2f(622+float(I)*Each,62);
			Badge(P,C,FMath::Min(31.f,Each*.5f+8),Said(Tide::Rewards[Has[I]].Art),Teal);
			if (FVector2f::Distance(M.MouseAt,C) < 31)
			{
				const FString Line = FString::Printf(TEXT("%s:  %s"),UTF8_TO_TCHAR(Tide::Rewards[Has[I]].Name),UTF8_TO_TCHAR(Tide::Rewards[Has[I]].Line));
				const float Wide = FMath::Min(Measure(Line,Font(EFont::Bold,25)).X+44,Room);
				const float From = FMath::Min(C.X-40,Left+Room-Wide);
				P.Plate(EPlate::Navy,{From,Bar.Y-64},{Wide,58});
				MenuKit::Fitted(P,Line,{From+22,Bar.Y-51},Wide-44,EFont::Bold,25);
			}
		}
		M.Button(P,"TourQuit",EPlate::Cream,Bar+FVector2f(Size.X-232,32),{206,60},TEXT("Give up"),26,[this,&M]
		{
			SMenuScreens::FAsk Ask;
			Ask.Title = TEXT("Give up this journey?"); Ask.Text = TEXT("Prizes, dollars and levels stay on the map.");
			Ask.Yes = TEXT("Give up"); Ask.No = TEXT("Go on");
			Ask.OnYes = [this,&M] { bOnTour = false; Camped.Reset(); Camp.Save(MakeShared<FJsonObject>()); Write(); M.PageAt = M.Now; M.Spots.Focus("SetOut"); };
			M.Ask(MoveTemp(Ask));
		},nullptr,true);
	}

	// ---- the island it is about
	const FVector2f Box(M.W-590,126), In = Box+FVector2f(34,20);
	P.Plate(EPlate::Rivets,Box,{560,M.H-126-150});
	MenuKit::Fitted(P,Said(Tide::Islands[S.Map].Name),{Box.X+280,In.Y},492,EFont::Sign,46,Mustard,EAlign::Center);
	MenuKit::Photo(P,Photo(S.Map),{In.X,In.Y+68},{492,168},1.05f);
	float Y = In.Y+254;
	const auto Fact = [&](const FString& Art, const FLinearColor& Back_, const FString& Head, const FString& Text_)
	{
		Badge(P,{In.X+34,Y+36},34,Art,Back_);
		MenuKit::Fitted(P,Head,{In.X+86,Y},406,EFont::Sign,28,Mustard);
		const int32 Lines = LineCount(Text_,406,Font(EFont::Bold,24));
		P.Wrapped(Text_,{In.X+86,Y+36},406,EFont::Bold,24,Cream,1.06f);
		Y += FMath::Max(48+26.f*float(Lines),84.f);
	};
	Fact(RiderArt(S.Boss),Navy,FString::Printf(TEXT("%d waves"),S.Waves),FString::Printf(TEXT("%s comes with the last one"),UTF8_TO_TCHAR(Tide::Visitors[S.Boss].Name)));
	const bool bCalmed = Tour.bCalm && Column == FMath::Max(At-(bMap ? 0 : 1),0);
	Fact(bCalmed ? FString(TEXT("check")) : SignArt(S),S.Sign && !bCalmed ? Red : Teal,bCalmed ? FString(TEXT("No tricks")) : Said(Tide::NameOf(S).c_str()),bCalmed ? FString(TEXT("You made sure of that.")) : Said(Tide::LineOf(S)));
	if (Column+1 < Tide::Stops) Fact(LootArt(S),Green,FString::Printf(TEXT("Prize: %s"),*LootWords(S)),S.Gets == Tide::Bounty::Prize ? Said(Tide::Rewards[S.Much].Line) : S.Gets == Tide::Bounty::Cash ? FString(TEXT("For the next shop on the way")) : S.Gets == Tide::Bounty::Lives ? FString(TEXT("As far as the tank can hold them")) : FString(TEXT("Your driver gets better at once")));
	else Fact(TEXT("paper-crown"),Green,TEXT("The end of the journey"),TEXT("Hold this one and you have won."));
	if (bMap && S.Before != Tide::Way::Straight && Column >= At)
	{
		const float Was = Y;
		Fact(FString(),Hex(0xB0458A),S.Before == Tide::Way::Shop ? TEXT("First: a shop") : S.Before == Tide::Way::Repair ? TEXT("First: a repair") : TEXT("First: who knows?"),S.Before == Tide::Way::Shop ? TEXT("Three things to buy") : S.Before == Tide::Way::Repair ? TEXT("Mend the tank or train your driver") : TEXT("Something happens on the way"));
		WayBadge(P,{In.X+34,Was+36},34,S.Before);
	}
	int Bad = 0;
	for (int I = 0; I < Tide::Curses; ++I) if (Tour.Hexes[I] && Column == FMath::Max(At-(bMap ? 0 : 1),0)) { MenuKit::Tag(P,{In.X+float(Bad%2)*246,Y+8+float(Bad/2)*54},Said(Tide::Hexes[I].Name),EPlate::Red,Said(Tide::Hexes[I].Art),false,24); ++Bad; }

	// ---- go
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	const FVector2f GoAt(M.W-590,M.H-134), GoSize(560,104);
	if (bMap)
	{
		const bool bOpen = Column == At && (Tour.Open() >> Lane & 1);
		const int To = Lane;
		M.Button(P,"TourGo",bOpen ? EPlate::Mustard : EPlate::Off,GoAt,GoSize,bOpen ? FString(TEXT("Go there")) : FString(Column < At ? TEXT("That's behind you") : Column == At ? TEXT("No road from here") : TEXT("Not there yet")),40,[this,&M,bOpen,To] { if (bOpen) GoTo(M,To); else M.Shake("TourGo"); },bOpen ? &Key : nullptr,false);
	}
	else if (Tour.Now == FStage::Visit)
	{
		const bool bCan = Tour.Here().Before == Tide::Way::Shop || Tour.Answered >= 0;
		M.Button(P,"TourGo",bCan ? EPlate::Mustard : EPlate::Off,GoAt,GoSize,bCan ? TEXT("On to the island") : TEXT("Choose first"),40,[this,&M] { if (!Tour.Leave()) { M.Shake("TourGo"); return; } Write(); Land(M); },bCan ? &Key : nullptr,false);
	}
	else M.Button(P,"TourGo",EPlate::Mustard,GoAt,GoSize,Camped.IsEmpty() ? FString(TEXT("Defend the tank")) : FString(TEXT("Continue")),42,[this,&M] { Land(M); },&Key,false);
}

void FTideBoard::GoTo(SMenuScreens& M, int Lane_)
{
	if (!Tour.Go(Lane_)) return;
	Write();
	M.PageAt = M.Now;
	if (Tour.Now == TideJourneyLocal::FStage::Island) { Land(M); return; }
	FTideSound::Travels(M,Tour.Here().Before == Tide::Way::Shop ? FTideSound::EStep::Shop : Tour.Here().Before == Tide::Way::Repair ? FTideSound::EStep::Garage : FTideSound::EStep::Event);
	M.Spots.Focus("Way0");
}

/** One thing to take: a picture, a name, what it does, and a label at the bottom. */
void FTideBoard::TourCard(SMenuScreens& M, FPainter& P, FName Id, FVector2f At, FVector2f Size, const FString& Art, const FString& Name, const FString& Line, const FString& Tag, bool bCan, bool bDone, TFunction<void()> Take) const
{
	const FVector2f A = At+FVector2f(M.ShakeOf(Id),0);
	const FPainter Q = P.Group(A,Size,M.On(Id) ? 1.02f : 1.f);
	if (M.On(Id)) Q.FocusRing({0,0},Size);
	Q.Plate(bDone ? EPlate::Teal : EPlate::Navy,{0,0},Size);
	const FPainter F = bCan || bDone ? Q : Q.Faded(.5f);
	const float R = FMath::Min(86.f,Size.Y*.18f);
	F.Circle({Size.X*.5f,30+R},R,bDone ? Navy : Teal,5,Ink);
	F.Standing(Art,{Size.X*.5f-R*.78f,30+R*.22f},{R*1.56f,R*1.56f});
	MenuKit::Fitted(F,Name,{Size.X*.5f,2*R+46},Size.X-44,EFont::Sign,38,Mustard,EAlign::Center);
	F.Wrapped(Line,{28,2*R+104},Size.X-56,EFont::Bold,27,Cream,1.1f,EAlign::Center);
	if (!Tag.IsEmpty())
	{
		const float Wide = FMath::Min(Measure(Tag,Font(EFont::Black,29)).X+56,Size.X-40);
		Q.Plate(bDone ? EPlate::Navy : bCan ? EPlate::Mustard : EPlate::Off,{(Size.X-Wide)*.5f,Size.Y-74},{Wide,54});
		MenuKit::Fitted(Q,Tag,{Size.X*.5f,Size.Y-66},Wide-30,EFont::Black,29,bCan && !bDone ? Ink : Cream,EAlign::Center);
	}
	P.Layer = Q.Layer;
	M.Add(Id,At,Size,[&M,Id,bCan,bDone,Do = MoveTemp(Take)] { if (!bCan || bDone) { M.Shake(Id); return; } Do(); },true);
}

/** Between two islands. */
void FTideBoard::TourVisit(SMenuScreens& M, FPainter& P, FVector2f At, FVector2f Size)
{
	using namespace TideJourneyLocal;
	const Tide::Way W = Tour.Here().Before;
	const bool bDone = Tour.Answered >= 0;
	const auto Header = [&](const FString& Art, const FString& Title, const FString& Line, float High)
	{
		P.Plate(EPlate::Navy,At,{Size.X,High});
		P.Standing(Art,At+FVector2f(40,20),{High*1.05f,High-40});
		const float Left = High*1.05f+84;
		MenuKit::Fitted(P,Title,At+FVector2f(Left,28),Size.X-Left-40,EFont::Sign,50,Mustard);
		P.Wrapped(Line,At+FVector2f(Left,98),Size.X-Left-40,EFont::Bold,33,Cream,1.14f);
	};
	const auto Id = [](int I) { return FName(*FString::Printf(TEXT("Way%d"),I)); };
	if (W == Tide::Way::Shop)
	{
		Header(TEXT("car-shopping-cart"),TEXT("The corner shop"),TEXT("Everything fell off a surfboard. No returns."),200);
		const float Gap = 24, Wide = (Size.X-2*Gap)/3;
		for (int I = 0; I < Tide::Offers; ++I)
		{
			const Tide::Ware O = Tour.Offer(I);
			const bool bGone = Tour.Gone >> I & 1;
			FString Art, Name, Line;
			switch (O.Kind)
			{
			case Tide::Ware::APrize: Art = Said(Tide::Rewards[O.Much].Art); Name = Said(Tide::Rewards[O.Much].Name); Line = Said(Tide::Rewards[O.Much].Line); break;
			case Tide::Ware::ALesson: Art = TEXT("shop-stunt-school"); Name = TEXT("Driving lesson"); Line = FString::Printf(TEXT("Your driver goes up %d level%s"),O.Much,O.Much == 1 ? TEXT("") : TEXT("s")); break;
			case Tide::Ware::SomeLives: Art = TEXT("life-ring-0"); Name = TEXT("A bucket of water"); Line = FString::Printf(TEXT("The tank gets %d lives back"),O.Much); break;
			case Tide::Ware::MoreRoom: Art = TEXT("shop-fuel-pump"); Name = TEXT("Spare canister"); Line = FString::Printf(TEXT("The tank holds %d lives more, and they're full"),O.Much); break;
			case Tide::Ware::EarlyStart: Art = TEXT("shop-head-start"); Name = TEXT("Express ferry"); Line = FString::Printf(TEXT("You land on the next island with %d%% more XP"),O.Much); break;
			case Tide::Ware::QuietDay: Art = TEXT("no-speed-limit"); Name = TEXT("A word with the mayor"); Line = TEXT("The next island has no tricks"); break;
			}
			TourCard(M,P,Id(I),At+FVector2f(float(I)*(Wide+Gap),224),{Wide,Size.Y-224},Art,Name,Line,bGone ? FString(TEXT("Yours")) : FString::Printf(TEXT("%d dollars"),O.Price),Tour.Cash >= O.Price,bGone,[this,&M,I] { if (Tour.Buy(I)) { FTideSound::Travels(M,FTideSound::EStep::Buys); Write(); M.Spots.Focus("TourGo"); } });
		}
		return;
	}
	const float Gap = 24, Wide = (Size.X-Gap)*.5f;
	if (W == Tide::Way::Repair)
	{
		Header(TEXT("shop-toolbox"),TEXT("The garage"),bDone ? (Tour.Answered ? TEXT("The mechanic used to race. You don't want to know how it ended.") : TEXT("Good as new. Well. Good as old.")) : TEXT("There's time for one thing before the ferry leaves."),200);
		const int Gets = FMath::Min(Tour.Mends(),Tour.Full-Tour.Lives);
		TourCard(M,P,Id(0),At+FVector2f(0,224),{Wide,Size.Y-224},TEXT("duct-tape"),TEXT("Mend the tank"),!bDone && !Gets ? FString(TEXT("It's full already")) : FString::Printf(TEXT("Up to %d lives come back. Now you have %d of %d."),Tour.Mends(),Tour.Lives,Tour.Full),Tour.Answered == 0 ? TEXT("Done") : TEXT("Free"),!bDone,Tour.Answered == 0,[this,&M] { if (Tour.Mend(0)) { M.Sound(TEXT("tide_mends"),2,1); Write(); M.Spots.Focus("TourGo"); } });
		TourCard(M,P,Id(1),At+FVector2f(Wide+Gap,224),{Wide,Size.Y-224},TEXT("shop-stunt-school"),TEXT("Train your driver"),FString::Printf(TEXT("Two levels more. Now it's level %d of %d."),Tour.Level,Tide::TopLevel),Tour.Answered == 1 ? TEXT("Done") : TEXT("Free"),!bDone,Tour.Answered == 1,[this,&M] { if (Tour.Mend(1)) { M.Sound(TEXT("tide_mends"),2,2); Write(); M.Spots.Focus("TourGo"); } });
		return;
	}
	const Tide::Encounter& E = Tide::Encounters[Tour.Event()];
	const Tide::Reply* R = bDone ? &E.Answers[Tour.Answered] : nullptr;
	Header(Said(E.Art),Said(E.Name),Said(E.Line),270);
	if (R)
	{
		// What came of it.
		const FVector2f A = At+FVector2f(0,294);
		P.Plate(Tour.bWell ? EPlate::Teal : EPlate::Red,A,{Size.X,Size.Y-294});
		MenuKit::Fitted(P,Tour.bWell ? TEXT("That went well") : TEXT("Oh dear"),A+FVector2f(Size.X*.5f,44),Size.X-100,EFont::Sign,54,Tour.bWell ? Mustard : Cream,EAlign::Center);
		P.Wrapped(Said(Tour.bWell ? R->Well : R->Oops),A+FVector2f(70,128),Size.X-140,EFont::Bold,36,Cream,1.15f,EAlign::Center);
		Came(P,Tour,A+FVector2f(70,148+42.f*float(LineCount(Said(Tour.bWell ? R->Well : R->Oops),Size.X-140,Font(EFont::Bold,36)))),Size.X-140,true);
		return;
	}
	for (int I = 0; I < 2; ++I)
	{
		const Tide::Reply& O = E.Answers[I];
		const FName Here_ = Id(I);
		const int Odds = Tour.LuckOf(I);
		const bool bCan = Tour.Can(I);
		const FVector2f A = At+FVector2f(float(I)*(Wide+Gap),294), B(Wide,Size.Y-294);
		const FPainter Q = P.Group(A+FVector2f(M.ShakeOf(Here_),0),B,M.On(Here_) ? 1.02f : 1.f);
		if (M.On(Here_)) Q.FocusRing({0,0},B);
		Q.Plate(bCan ? EPlate::Mustard : EPlate::Off,{0,0},B);
		const FLinearColor C = bCan ? Ink : Cream;
		MenuKit::Fitted(Q,Said(O.Label),{Wide*.5f,26},Wide-60,EFont::Sign,42,C,EAlign::Center);
		// Ten dots: as many of them are green as it goes well out of ten.
		for (int N = 0; N < 10; ++N) Q.Circle({Wide*.5f+(float(N)-4.5f)*34,112},13,N < Odds ? Green : Red,3,Ink);
		MenuKit::Fitted(Q,Odds >= 10 ? FString(TEXT("Nothing can go wrong")) : FString::Printf(TEXT("Goes well %d times out of 10"),Odds),{Wide*.5f,138},Wide-60,EFont::ExtraBold,28,C,EAlign::Center);
		const float Half = (B.Y-196-22);
		Q.Plate(EPlate::Navy,{22,190},{Wide-44,Half});
		const float Each = Odds >= 10 ? Half : Half*.5f;
		Q.Text(TEXT("Well"),{Wide*.5f,190+Each*.5f-44},EFont::Sign,27,Green,EAlign::Center);
		MenuKit::Fitted(Q,Words(O.Good),{Wide*.5f,190+Each*.5f-8},Wide-84,EFont::Black,31,Cream,EAlign::Center);
		if (Odds < 10)
		{
			Q.Text(TEXT("Badly"),{Wide*.5f,190+Each*1.5f-44},EFont::Sign,27,Hex(0xFF8A70),EAlign::Center);
			MenuKit::Fitted(Q,Words(O.Bad),{Wide*.5f,190+Each*1.5f-8},Wide-84,EFont::Black,31,Cream,EAlign::Center);
		}
		P.Layer = Q.Layer;
		M.Add(Here_,A,B,[this,&M,I,Here_] { if (!Tour.Answer(I)) { M.Shake(Here_); return; } FTideSound::Travels(M,Tour.bWell ? FTideSound::EStep::Well : FTideSound::EStep::Badly); Write(); M.Spots.Focus("TourGo"); },true);
	}
}

/** Before it: who drives, and how hard. */
void FTideBoard::TourStart(SMenuScreens& M, FPainter& P)
{
	using namespace TideJourneyLocal;
	Frame(M,P,TEXT("The journey"),Tide::Throne);
	const int Top = bAll ? Tide::HardSteps : FMath::Min(ToursWon,Tide::HardSteps);
	TourStep = FMath::Clamp(TourStep,0,Top);
	if (!Known(Driver)) Driver = 0;
	if (ToursWon) MenuKit::Purse(P,M.W-30,22,FString(),FString::FromInt(ToursWon),TEXT("journeys"),FString::Printf(TEXT("of %d"),Tide::HardSteps+1),[](const FPainter& Q, FVector2f C, float R) { Q.Star(C,R,Mustard); });
	const float Room = M.W-34-624, Gap = 18;
	const int Across = 3, Rows = (Tide::Heroes+Across-1)/Across;
	P.Text(TEXT("Who drives the whole way?"),{34,122},EFont::Sign,34,Cream,EAlign::Left,5);
	const FVector2f Size((Room-float(Across-1)*Gap)/Across,(M.H-182-30-float(Rows-1)*Gap)/float(Rows));
	for (int I = 0; I < Tide::Heroes; ++I)
	{
		const Tide::Hero& H = Tide::Cast[I];
		const FName Id(*FString::Printf(TEXT("TourDriver%d"),I));
		const bool bKnown = Known(I), bHere = Driver == I;
		const FVector2f At(34+float(I%Across)*(Size.X+Gap),182+float(I/Across)*(Size.Y+Gap));
		const FPainter Q = P.Group(At+FVector2f(M.ShakeOf(Id),0),Size,M.On(Id) ? 1.025f : 1.f);
		if (M.On(Id)) Q.FocusRing({0,0},Size);
		Q.Plate(bHere ? EPlate::Mustard : bKnown ? EPlate::Cream : EPlate::Navy,{0,0},Size);
		Q.Standing(Said(H.Art),{16,16},{150,Size.Y-32},bKnown ? FLinearColor::White : FLinearColor(.12f,.14f,.19f));
		const FLinearColor C = bKnown ? Ink : Cream;
		MenuKit::Fitted(Q,Said(H.Name),{180,24},Size.X-200,EFont::Sign,31,C);
		Q.Wrapped(bKnown ? Said(H.Line) : FString::Printf(TEXT("Win on %d more islands"),I-2-Wins()),{180,70},Size.X-200,EFont::Bold,25,C,1.08f);
		P.Layer = Q.Layer;
		M.Add(Id,At,Size,[this,&M,I,bKnown,Id] { if (!bKnown) { M.Shake(Id); return; } if (Driver == I && !M.bPointing) M.Spots.Focus("SetOut"); Driver = I; M.Sound(TEXT("ui_click"),3); },true);
	}
	const FVector2f Box(M.W-590,126), In = Box+FVector2f(34,20);
	P.Plate(EPlate::Rivets,Box,{560,M.H-126-150});
	MenuKit::Fitted(P,TEXT("Seven islands"),{Box.X+280,In.Y},492,EFont::Sign,50,Mustard,EAlign::Center);
	float Y = In.Y+84;
	const TPair<const TCHAR*,const TCHAR*> Tips[] = {
		{ TEXT("secret-map"), TEXT("Choose your way on the map. The king waits at the end.") },
		{ TEXT("tower-cannon-0"), TEXT("Towers stay behind. You build new ones on every island.") },
		{ TEXT("cool-box"), TEXT("Lives, prizes, dollars and your driver's level come along.") },
		{ TEXT("tank-face-crying"), TEXT("When the tank is empty, the journey is over.") } };
	for (const auto& T : Tips)
	{
		const FString Art = FString(T.Key) == TEXT("tower-cannon-0") ? TideArt::Art(0) : FString(T.Key);
		Badge(P,{In.X+38,Y+38},38,Art,Teal);
		P.Wrapped(T.Value,{In.X+96,Y+(LineCount(T.Value,396,Font(EFont::Bold,27)) > 2 ? -6.f : 8.f)},396,EFont::Bold,27,Cream,1.1f);
		Y += 104;
	}
	Y += 8;
	// One harder journey opens with each one that was won.
	P.Plate(EPlate::Navy,{In.X-8,Y},{508,212});
	const Tide::Harder& H = Tide::Hards[TourStep];
	MenuKit::Fitted(P,FString::Printf(TEXT("%d. %s"),TourStep+1,UTF8_TO_TCHAR(H.Name)),{Box.X+280,Y+20},330,EFont::Sign,33,Mustard,EAlign::Center);
	P.Wrapped(Said(H.Line),{In.X+20,Y+78},452,EFont::Bold,27,Cream,1.1f,EAlign::Center);
	MenuKit::Fitted(P,TourStep > 1 ? (TourStep == 2 ? FString(TEXT("And the rule before it")) : FString::Printf(TEXT("And the %d rules before it"),TourStep-1)) : Top >= Tide::HardSteps ? FString() : FString(TEXT("Win it to open a harder one")),{Box.X+280,Y+164},452,EFont::ExtraBold,24,Cream,EAlign::Center);
	for (int Way = -1; Way <= 1; Way += 2)
	{
		const bool bCan = Way < 0 ? TourStep > 0 : TourStep < Top;
		M.Button(P,Way < 0 ? "StepDown" : "StepUp",bCan ? EPlate::Teal : EPlate::Off,{Way < 0 ? In.X+8 : In.X+424,Y+14},{60,54},Way < 0 ? TEXT("<") : TEXT(">"),30,[this,&M,Way,bCan] { if (!bCan) { M.Shake(Way < 0 ? "StepDown" : "StepUp"); return; } TourStep += Way; M.Sound(TEXT("ui_click"),3); },nullptr,true);
	}
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	M.Button(P,"SetOut",EPlate::Mustard,{M.W-590,M.H-134},{560,104},TEXT("Set out"),46,[this,&M] { SetOut(M); },&Key,false);
}

/** After it. */
void FTideBoard::TourResult(SMenuScreens& M, FPainter& P)
{
	using namespace TideJourneyLocal;
	const bool bWon = Tour.Now == FStage::Won;
	const Tide::Stop Last = Tour.Here();
	Frame(M,P,bWon ? TEXT("You did it!") : TEXT("End of the journey"),Last.Map);
	// Every island on the way as a postcard, in one long row.
	const float Room = M.W-68, Gap = 16, Wide = (Room-6*Gap)/7;
	for (int C = 0; C < Tide::Stops; ++C)
	{
		const bool bBeen = C < int(Tour.Path.size()), bHeld = C < Tour.Done;
		const FVector2f At(34+float(C)*(Wide+Gap),150+float(C%2)*14), Size(Wide,Wide*.86f);
		const float In = MenuKit::Come(float(M.Now-M.PageAt),.06f*float(C),.3f,FGameSettings::Live.bCalm);
		const FPainter Q = P.Group(At-FVector2f(0,60*(1-In)),Size,1,C%2 ? 1.4f : -1.2f).Faded(In);
		if (bBeen)
		{
			const Tide::Stop S = Tour.At(C,Tour.Path[C]);
			MenuKit::Postcard(Q,Size,Size.Y-66,Photo(S.Map),1.04f,{.5f,.5f},false);
			MenuKit::Fitted(Q,Said(Tide::Islands[S.Map].Name),{Size.X*.5f,Size.Y-50},Size.X-30,EFont::Sign,26,Ink,EAlign::Center);
			Q.Circle({Size.X-26,24},28,bHeld ? Green : Red,4,Cream);
			if (bHeld) Q.Piece(TEXT("check"),{Size.X-44,7},{36,36}); else Q.Text(TEXT("!"),{Size.X-26,-4},EFont::Black,44,Cream,EAlign::Center);
		}
		else { Q.Plate(EPlate::Navy,{0,0},Size); Q.Text(TEXT("?"),{Size.X*.5f,Size.Y*.5f-60},EFont::Black,92,Hex(0x5B7288),EAlign::Center); }
		P.Layer = Q.Layer;
	}
	const float Y = 150+Wide*.86f+50;
	const FVector2f A(34,Y), Large(M.W-34-624,M.H-Y-30);
	P.Plate(EPlate::Navy,A,Large);
	const TPair<FString,FString> Numbers[] = { { FString::Printf(TEXT("%d / %d"),Tour.Done,Tide::Stops), TEXT("islands") }, { FString::FromInt(Tour.Waves), TEXT("waves") }, { Number(Tour.Popped), TEXT("wipeouts") }, { FString::FromInt(Tour.Lost), TEXT("lives lost") } };
	for (int I = 0; I < 4; ++I)
	{
		const float C = A.X+Large.X*(.125f+.25f*float(I));
		P.Text(Numbers[I].Key,{C,A.Y+34},EFont::Black,64,I ? Cream : Mustard,EAlign::Center);
		P.Text(Numbers[I].Value,{C,A.Y+106},EFont::ExtraBold,29,Cream,EAlign::Center);
	}
	P.Fill({A.X+40,A.Y+162},{Large.X-80,4},Hex(0x0E1B28,.6f));
	// Who drove, as big as there's room for, and everything that was won on the way.
	const float Head = FMath::Min(Large.Y-196,300.f);
	P.Standing(Said(Tide::Cast[Tour.Driver].Art),{A.X+36,A.Y+178+(Large.Y-196-Head)*.5f},{Head,Head});
	const float From = A.X+Head+70, Until = A.X+Large.X-30;
	P.Text(FString::Printf(TEXT("%s, level %d"),UTF8_TO_TCHAR(Tide::Cast[Tour.Driver].Name),Tour.Level),{From,A.Y+188},EFont::Sign,36,Mustard);
	int N = 0;
	for (int I = 0; I < Tide::Prizes; ++I) N += Tour.Taken >> I & 1;
	const float Px = N > 15 ? 22.f : 27.f;
	FVector2f Peg(From,A.Y+248);
	for (int I = 0; I < Tide::Prizes; ++I) if (Tour.Taken >> I & 1)
	{
		const float Long = MenuKit::TagWidth(Said(Tide::Rewards[I].Name),true,Px);
		if (Peg.X > From && Peg.X+Long > Until) Peg = { From, Peg.Y+Px*2.3f };
		MenuKit::Tag(P,Peg,Said(Tide::Rewards[I].Name),EPlate::Teal,Said(Tide::Rewards[I].Art),false,Px);
		Peg.X += Long+16;
	}
	if (!N) P.Text(TEXT("Not one prize. That's hard."),{From,A.Y+250},EFont::Bold,28,Cream);

	const FVector2f Box(M.W-590,Y);
	P.Plate(EPlate::Rivets,Box,{560,M.H-Y-150});
	const bool bNew = bWon && !bTourHelped && Tour.Step < Tide::HardSteps;
	const int Next = bWon ? FMath::Min(Tour.Step+1,Tide::HardSteps) : Tour.Step;
	MenuKit::Fitted(P,bNew ? TEXT("A harder journey opens") : bWon ? TEXT("The king waves goodbye") : TEXT("So close to the king?"),{Box.X+280,Box.Y+28},492,EFont::Sign,36,Mustard,EAlign::Center);
	P.Wrapped(bNew ? FString::Printf(TEXT("%s. %s"),UTF8_TO_TCHAR(Tide::Hards[Next].Name),UTF8_TO_TCHAR(Tide::Hards[Next].Line)) : bWon ? FString(bTourHelped ? TEXT("With a little help from F1, so it doesn't count.") : TEXT("There's nothing harder than this. Well done.")) : TourAdvice(),{Box.X+34,Box.Y+92},492,EFont::Bold,29,Cream,1.14f,EAlign::Center);
	if (const int Brought_ = bTourHelped ? 0 : Tour.Done; Brought_ > 0 && M.H-Y-150 > 330)
	{
		const float Low = Box.Y+M.H-Y-150;
		P.Fill({Box.X+40,Low-146},{480,4},Hex(0x0E1B28,.6f));
		TideClubLocal::Shell(P,{Box.X+104,Low-82},38);
		MenuKit::Fitted(P,Brought_ == 1 ? FString(TEXT("1 shell for the workshop")) : FString::Printf(TEXT("%d shells for the workshop"),Brought_),{Box.X+164,Low-116},360,EFont::Sign,32,Mustard);
		MenuKit::Fitted(P,TEXT("One for each island you held"),{Box.X+164,Low-72},360,EFont::Bold,26,Cream);
	}
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	M.Button(P,"TourAgain",EPlate::Mustard,{M.W-590,M.H-134},{560,104},TEXT("Another journey"),42,[this,&M,Next,bNew,bWon] { bOnTour = false; if (!bWon || bNew) TourStep = Next; Write(); M.PageAt = M.Now; M.Sound(TEXT("ui_click"),3); M.Spots.Focus("SetOut"); },&Key,false);
}

/** One thing to do better next time. */
FString FTideBoard::TourAdvice() const
{
	int Prizes_ = 0;
	for (int I = 0; I < Tide::Prizes; ++I) Prizes_ += Tour.Taken >> I & 1;
	if (Tour.Cash >= 60) return FString::Printf(TEXT("You still had %d dollars. Roads with a shop turn them into prizes."),Tour.Cash);
	if (Tour.Lost > Tour.Full) return TEXT("The tank leaked a lot on the way. A repair in time is worth more than a prize too late.");
	if (Prizes_ < Tour.Done) return TEXT("Prizes add up. Take the islands that give one, and the strong towers do the rest.");
	return TEXT("Look at the last boss before you go, and pick islands whose rule doesn't hurt your favourite towers.");
}

static FTunePageMaker JourneyPage(TEXT("Tower Defense: journey"), 75, [](FTunePage& P, UTunePanel&)
{
	using namespace TideJourneyLocal;
	P.Group = ETuneGroup::Modes;
	static const auto On = [] { auto* B = FTideBoard::Live; return B && B->bOnTour && !B->Tour.Over() ? B : nullptr; };
	static const auto Changed = [](FTideBoard* B) { B->bTourHelped = true; B->Write(); };
	P.Number(TEXT("Lives of the tank"),TEXT(""),NAME_None,1,1,60,0,[] { auto* B = On(); return B ? double(B->bTouring ? B->Game.Life : B->Tour.Lives) : 20.; },[](double V) { if (auto* B = On()) { int& L = B->bTouring ? B->Game.Life : B->Tour.Lives; L = FMath::Clamp(int(V),1,B->Tour.Full); Changed(B); } }).Starts(20).Live();
	P.Number(TEXT("Dollars"),TEXT(""),NAME_None,10,0,990,0,[] { auto* B = On(); return B ? double(B->Tour.Cash) : 20.; },[](double V) { if (auto* B = On()) { B->Tour.Cash = int(V); Changed(B); } }).Starts(20).Live();
	P.Number(TEXT("How hard, from 0 to 10"),TEXT(""),NAME_None,1,0,Tide::HardSteps,0,[] { auto* B = On(); return B ? double(B->Tour.Step) : 0.; },[](double V) { if (auto* B = On(); B && !B->bTouring) { B->Tour.Step = int(V); Changed(B); } }).Starts(0).Live();
	P.Number(TEXT("What happens on the way, 0 is whatever comes"),TEXT(""),NAME_None,1,0,Tide::Meetings,0,[] { auto* B = On(); return B ? double(B->Tour.Try+1) : 0.; },[](double V) { if (auto* B = On(); B && !B->bTouring && !B->Tour.Path.empty()) { Tide::Journey& J = B->Tour; J.Try = int(V)-1; if (J.Try >= 0) { J.Now = FStage::Visit; J.Answered = -1; J.Brought.clear(); } Changed(B); } }).Starts(0).Live();
	P.Action(TEXT("Hold this island right now"),[]
	{
		auto* B = On();
		if (!B || !B->bTouring || B->bSetup || B->Game.Finished()) return;
		B->bPretend = true; B->Game.Skip(B->Game.Last()+1); B->Game.Wave = B->Game.Last(); B->Game.State = Tide::Phase::Won; B->bFinishNow = true;
	});
	P.Action(TEXT("Draw a new map"),[] { if (auto* B = On(); B && !B->bTouring) { B->Tour = Tide::SetOut(unsigned(FMath::RandRange(1,2000000000)),B->Tour.Step,B->Tour.Driver); B->Camped.Reset(); Changed(B); } });
	P.Number(TEXT("Journeys won"),TEXT(""),NAME_None,1,0,Tide::HardSteps+1,0,[] { return FTideBoard::Live ? double(FTideBoard::Live->ToursWon) : 0.; },[](double V) { if (auto* B = FTideBoard::Live) { B->ToursWon = int(V); B->Write(); } }).Starts(0).Live();
});
