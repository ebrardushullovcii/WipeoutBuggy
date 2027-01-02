// Around the islands: souvenirs earned with stars, the game of the day, and what the board says about the next wave.
#include "TideBoard.h"
#include "GameSettings.h"
#include "TideTalents.h"
#include "TunePanel.h"

using namespace Sign;

namespace
{
	const TCHAR* const Grade[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
	/** Shorter words in a smaller hand, never out of the box. */
	void Snug(const FPainter& P, const FString& Words, FVector2f At, float Width, EFont Face, float Px, FLinearColor Color, EAlign Align = EAlign::Center)
	{
		const float Fits = FMath::Min(1.f, Width / FMath::Max(Measure(Words, Font(Face, Px)).X, 1.f));
		P.Text(Words, At + FVector2f(0, Px * (1 - Fits) * .6f), Face, Px * Fits, Color, Align);
	}
	FString Days(int N) { return FString::Printf(TEXT("%d %s"), N, N == 1 ? TEXT("day") : TEXT("days")); }
}

int FTideBoard::AllStars() const
{
	int N = 0;
	for (const auto& Row : Best) for (const int S : Row) N += S;
	return N;
}

unsigned FTideBoard::Taken() const
{
	// The game of the day is the same for everybody, and so is an island somebody drew.
	return Day >= 0 || Island == Tide::Homemade || Pockets == 2 ? 0u : Pockets == 1 ? (1u << Tide::Souvenirs) - 1 : Gifts;
}

/** Counts from a Monday, so that the first two days of a week are easy and Sunday is hard. */
int FTideBoard::Today() { return int(FDateTime::Now().GetTicks() / 864000000000LL) - 739004 + Ahead; }

void FTideBoard::StartDay(SMenuScreens& M)
{
	if (Usual < 0) { Usual = Island; UsualLevel = Level; }
	const Tide::Dare D = Tide::Daily(Day = Today());
	Begin(D.Map,D.Level,D.Play,D.Seed);
	M.Sound(TEXT("ui_click"),3);
}

void FTideBoard::WinDay()
{
	// A day tried out with F1 doesn't count, and neither does the same day twice.
	if (Ahead || Beaten(Day)) return;
	Streak = LastDay == Day-1 ? Streak+1 : 1;
	LastDay = Day; ++DaysWon;
	Longest = FMath::Max(Longest,Streak);
	Write();
}

FString FTideBoard::WonLine() const
{
	if (!bSaved) return TEXT("Could not save it");
	if (Drawn()) return TEXT("Now everybody knows that it can be done.");
	if (Day >= 0) return Ahead ? FString(TEXT("Only a try, so it doesn't count.")) : InRow() > 1 ? FString::Printf(TEXT("%s in a row!"),*Days(InRow())) : FString(TEXT("Today's game is won. Another one waits tomorrow."));
	FString Line;
	if (Newest >= 0) Line = FString::Printf(TEXT("New souvenir: %s!"),UTF8_TO_TCHAR(Tide::Shelf[Newest].Name));
	if (bOpened) Line += Line.IsEmpty() ? TEXT("New islands are open!") : TEXT("  New islands are open, too!");
	return Line.IsEmpty() ? FString(TEXT("This beach is safe. For now.")) : Line;
}

/** The two buttons in the corners of the island page. */
void FTideBoard::Doors(SMenuScreens& M, FPainter& P, float X)
{
	const bool bDone = Beaten(Today());
	M.Button(P,"Today",bDone ? EPlate::Teal : EPlate::Mustard,{X+250,28},{350,71},bDone ? TEXT("Won today's game") : TEXT("Game of the day"),29,[this,&M] { View = EView::Today; M.Sound(TEXT("ui_click"),3); M.Spots.Focus("StartDay"); },nullptr,true);
	ShopDoor(M,P,X);
	M.Button(P,"Souvenirs",EPlate::Navy,{X+1610,28},{280,71},TEXT("Souvenirs"),29,[this,&M] { View = EView::Souvenirs; M.Sound(TEXT("ui_click"),3); M.Spots.Focus("Back"); },nullptr,true);
}

void FTideBoard::ShowShelf(SMenuScreens& M, FPainter& P, float X)
{
	const int Have = AllStars();
	const unsigned Mine = Tide::Earned(Have);
	P.Text(TEXT("Souvenirs"),{X+960,24},EFont::Sign,72,Mustard,EAlign::Center,6,5);
	P.Text(FString::Printf(TEXT("You have %d of %d stars. Each souvenir helps a little in every game."),Have,Tide::Maps*Tide::Levels*3),{X+960,122},EFont::ExtraBold,31,Cream,EAlign::Center,4);
	for (int I = 0; I < Tide::Souvenirs; ++I)
	{
		const Tide::Souvenir& S = Tide::Shelf[I];
		const bool bMine = Mine >> I & 1;
		const FVector2f At(X+114+572*(I%3),188+212*(I/3)), Size(544,194);
		P.Plate(bMine ? EPlate::Navy : EPlate::Off,At,Size);
		P.Standing(UTF8_TO_TCHAR(S.Art),At+FVector2f(18,22),{150,150},bMine ? FLinearColor::White : FLinearColor(.34f,.4f,.48f));
		Snug(P,UTF8_TO_TCHAR(S.Name),At+FVector2f(186,24),336,EFont::Sign,33,bMine ? Mustard : Cream,EAlign::Left);
		P.Wrapped(UTF8_TO_TCHAR(S.Line),At+FVector2f(186,72),336,EFont::Bold,26,Cream,1.08f);
		if (bMine) continue;
		P.Star(At+FVector2f(200,164),14,Mustard);
		P.Text(FString::Printf(TEXT("%d more"),S.Stars-Have),At+FVector2f(224,147),EFont::ExtraBold,26,Mustard);
	}
	M.Button(P,"Back",EPlate::Cream,{X+33,28},{200,71},TEXT("Back"),30,[this,&M] { Back(M); },nullptr,true);
}

void FTideBoard::ShowDay(SMenuScreens& M, FPainter& P, float X)
{
	const int Now = Today();
	const Tide::Dare D = Tide::Daily(Now);
	const Tide::Island& Isle = Tide::Islands[D.Map];
	const Tide::Twist& Rule = Tide::Twists[D.Play];
	P.Text(TEXT("Game of the day"),{X+960,24},EFont::Sign,72,Mustard,EAlign::Center,6,5);
	P.Text(TEXT("The same for everybody, without souvenirs or the workshop. Tomorrow brings another."),{X+960,122},EFont::ExtraBold,31,Cream,EAlign::Center,4);
	P.Plate(EPlate::Navy,{X+194,196},{748,560});
	Little(P,D.Map,{X+218,220},2.2f);
	P.Plate(EPlate::Navy,{X+970,196},{756,560});
	const float Mid = X+1348;
	Snug(P,UTF8_TO_TCHAR(Isle.Name),{Mid,226},690,EFont::Sign,52,Mustard);
	P.Text(FString::Printf(TEXT("%s: %d waves, %d %s"),Grade[D.Level],Tide::WavesOn(D.Map,D.Level),Rule.Lives ? Rule.Lives : Tide::Grades[D.Level].Lives,Rule.Lives == 1 ? TEXT("life") : TEXT("lives")),{Mid,304},EFont::ExtraBold,31,Cream,EAlign::Center);
	P.Fill({X+1010,364},{676,4},Hex(0x0E1B28,.6f));
	Snug(P,UTF8_TO_TCHAR(Rule.Name),{Mid,390},690,EFont::Sign,40,Cream);
	P.Wrapped(UTF8_TO_TCHAR(Rule.Line),{X+1010,452},676,EFont::Bold,31,Cream,1.1f,EAlign::Center);
	// The last seven days in a row, as far as they are won.
	P.Fill({X+1010,560},{676,4},Hex(0x0E1B28,.6f));
	const int Run = InRow();
	for (int I = 0; I < 7; ++I)
	{
		const bool bHas = I < (Run ? (Run-1)%7+1 : 0);
		const FVector2f C(Mid+float(I-3)*84,620);
		P.Circle(C,33,bHas ? Mustard : Hex(0x0E1B28,.7f),4,bHas ? Ink : Hex(0x5B7288));
		P.Star(C,20,bHas ? Cream : Hex(0x5B7288));
	}
	P.Text(Longest ? FString::Printf(TEXT("%s in a row. Your best: %d"),*Days(Run),Longest) : FString(TEXT("Win every day and count how far you get.")),{Mid,680},EFont::ExtraBold,28,Cream,EAlign::Center);
	if (Beaten(Now)) P.Text(TEXT("You've won today's game."),{X+960,800},EFont::ExtraBold,31,Mustard,EAlign::Center,4);
	else if (!Waiting().IsEmpty()) P.Text(TEXT("This replaces the game you could continue."),{X+960,800},EFont::ExtraBold,31,Cream,EAlign::Center,4);
	M.Button(P,"StartDay",EPlate::Mustard,{X+674,880},{572,111},Beaten(Now) ? TEXT("Play it again") : TEXT("Defend the tank"),42,[this,&M] { StartDay(M); },nullptr,true);
	M.Button(P,"Back",EPlate::Cream,{X+33,28},{200,71},TEXT("Back"),30,[this,&M] { Back(M); },nullptr,true);
}

void FTideBoard::Bosses(SMenuScreens& M, float Dt)
{
	// The van honks by itself.
	static const TCHAR* const Entrances[] = { nullptr, TEXT("kite_captain_entrance"), TEXT("shark_rider_entrance"), TEXT("tiny_entrance"), TEXT("thermidor_entrance"), TEXT("brenda_entrance"), TEXT("baggage_entrance"), TEXT("klaus_entrance"), TEXT("gouda_entrance"), TEXT("king_entrance") };
	Entering = FMath::Max(Entering-Dt,0.f); Falling = FMath::Max(Falling-Dt,0.f);
	unsigned Latest = Newcomer;
	for (const Tide::Unit& U : Game.Pack)
	{
		if (!U.Boss() || !U.Ashore || U.Health <= 0) continue;
		if (Entering > 0 && U.Type == Guest) Spotlit = U.Pos;
		if (U.Id <= Newcomer) continue;
		Latest = FMath::Max(Latest,U.Id);
		const int Which = U.Type-Tide::Van;
		if (Entrances[Which]) Play(M,Entrances[Which],1,.8f*Loud);
		// The camera only leans in for the first of a kind. Later ones are old friends.
		bStares = !(Greeted >> Which & 1); Greeted |= 1u << Which;
		Guest = U.Type; Spotlit = U.Pos; Entering = Enters; Falling = 0;
	}
	Newcomer = Latest;
	for (const Tide::Effect& E : Game.Effects)
		if (E.What == Tide::Cue::Pop && E.Type >= Tide::Van && E.Type < Tide::Riders && Falling <= 0) { Fallen = E.Type; Spotlit = E.To; Falling = 2.4f; Entering = 0; bStares = true; }
}

float FTideBoard::Stare(Tide::Point& To) const
{
	To = Spotlit;
	if (bWheel || Tool >= 0 || Selected >= 0 || bMerge || bPaused || !bStares || Game.Finished()) return 0;
	const float In = Entering > 0 ? FMath::Min((Enters-Entering)/.8f,Entering/.6f) : Falling > 0 ? FMath::Min((2.4f-Falling)/.3f,Falling/.8f)*.7f : 0.f;
	return FMath::InterpEaseInOut(0.f,1.f,FMath::Clamp(In,0.f,1.f),2.f)*.75f*Leans;
}

double FTideBoard::Slowed() const
{
	if (!bSlows || !bStares || bWheel) return 1;
	return Falling > 1.7f ? .25 : Entering > .8f && Entering < Enters-.4f && Tool < 0 && Selected < 0 ? .4/FMath::Max(Speed,1) : 1;
}

void FTideBoard::Billboard(const FPainter& P, float Mid, float Floor) const
{
	// Low, because they come from the top, and never over the towers' cards. A big sign with their name while they come out of the sea, and big words when they fall.
	// With a low tower's card in the way it is smaller and stands next to the card. While somebody reads about a tower in the tray it is smaller too, and above that.
	const bool bTray = bCovered && !bWheel;
	if (bTray) Floor -= 334;
	const bool bBeside = !bWheel && Selected >= 0 && CardEnd.Y > Floor-170 && CardEnd.X > Mid-410 && CardEnd.X-575 < Mid+410;
	const bool bAside = bBeside || bTray;
	if (bBeside) Mid = CardEnd.X-287 < Mid ? FMath::Max(Mid,CardEnd.X+255) : FMath::Min(Mid,CardEnd.X-575-255);
	if (Entering > 0)
	{
		const Tide::Visitor& V = Tide::Visitors[Guest];
		const float In = FMath::Min(1.f,(Enters-Entering)*5), Out = FMath::Min(1.f,Entering*2.5f), Pop = 1 + .12f*FMath::Sin(In*PI);
		// At the wheel it hangs small under the top, because the car is where it stands otherwise.
		const FPainter F = (bWheel ? P.Group({Mid-400,212},{800,150},.6f,0,{.5f,0}) : bAside ? P.Group({Mid-400,Floor-166},{800,150},.6f,0,{.5f,1}) : P).Faded(Out);
		const FVector2f Size(800*Pop,150*Pop), At = bWheel ? FVector2f(400-Size.X*.5f,-50*(1-In)) : bAside ? FVector2f(400-Size.X*.5f,70*(1-In)-(Pop-1)*82) : FVector2f(Mid-Size.X*.5f, Floor-166+70*(1-In)-(Pop-1)*82);
		F.Plate(EPlate::Red,At,Size);
		F.Standing(FString(TEXT("enemy-")) + UTF8_TO_TCHAR(V.Art),At+FVector2f(20,4),{144,138});
		F.Text(UTF8_TO_TCHAR(V.Name),At+FVector2f(190,15),EFont::Sign,50,Cream);
		F.Wrapped(UTF8_TO_TCHAR(V.Tip),At+FVector2f(192,78),585,EFont::ExtraBold,24,Cream);
	}
	else if (Falling > 0)
	{
		const float In = FMath::Clamp((2.4f-Falling)*4,0.f,1.f);
		P.Faded(FMath::Min(1.f,Falling*3)).Text(FString::Printf(TEXT("%s is out!"),UTF8_TO_TCHAR(Tide::Visitors[Fallen].Name)),{Mid,Floor-160+50*(1-In)},EFont::Black,92*(In < 1 ? FMath::Max(In*1.15f,.1f) : 1.f),Mustard,EAlign::Center,10);
	}
	else
	{
		// What a boss is up to and what helps, for as long as it can still be stopped. Then whether it worked.
		const float Size = bWheel || bAside ? .72f : 1.f;
		// With two of them at it, the one who can be stopped, and of those the one who is nearly done.
		const Tide::Unit* Urgent = nullptr;
		const auto Stops = [](const Tide::Unit& U) { return U.GritFull < 1.e8f; };
		for (const auto& U : Game.Pack) if (U.Boss() && U.Health > 0 && U.Plan > 0 && U.Wind > 0)
			if (!Urgent || (Stops(U) != Stops(*Urgent) ? Stops(U) : U.Wind < Urgent->Wind)) Urgent = &U;
		if (Urgent)
		{
			const Tide::Unit& U = *Urgent;
			const Tide::Stunt& S = Tide::Stunts[U.Plan];
			const float In = FMath::Min(1.f,(U.WindFull-U.Wind)*7);
			const FVector2f Box(FVector2f(620,92)*Size), At(Mid-Box.X*.5f,Floor-Box.Y-12+40*(1-In));
			const FPainter F = P.Faded(In);
			F.Plate(EPlate::Red,At,Box);
			F.Text(FString(UTF8_TO_TCHAR(S.Name)) + TEXT("!"),{Mid,At.Y+8*Size},EFont::Sign,36*Size,Cream,EAlign::Center);
			F.Text(UTF8_TO_TCHAR(S.Answer),{Mid,At.Y+52*Size},EFont::ExtraBold,24*Size,Cream,EAlign::Center);
			return;
		}
		if (Game.Gnome.Time > Tide::Angler::LetsGo)
		{
			P.Faded(FMath::Min(1.f,(Tide::Angler::Over-Game.Gnome.Time)*3)).Text(TEXT("Too small."),{Mid,Floor-190*Size},EFont::Black,80*Size,Mustard,EAlign::Center,9);
			return;
		}
		for (const auto& E : Game.Effects) if (E.What == Tide::Cue::Broke)
		{
			const float In = FMath::Min(1.f,(E.Total-E.Life)*6);
			P.Faded(FMath::Min(1.f,E.Life*4)).Text(TEXT("Interrupted!"),{Mid,Floor-100*Size},EFont::Black,70*Size*FMath::Max(In,.1f),Mustard,EAlign::Center,9);
			return;
		}
	}
}

void FTideBoard::TakePrize(SMenuScreens& M, int Which)
{
	if (Dealt < .35f) return; // no accident with a key still held from the fight
	if (Asks() == EAsk::Talent)
	{
		const int Tier = Game.TalentWaiting(), Star = Game.Towers[Game.Hired()].Star;
		if (!Game.PickTalent(Tier,Which)) return;
		Dealt = 0;
		Undone.Reset();
		Play(M,TEXT("loot_choose"),3,.8f);
		Say(M,Star,TEXT("boost"));
		Tell(FString::Printf(TEXT("%s learned: %s"),UTF8_TO_TCHAR(Tide::Cast[Star].Name),UTF8_TO_TCHAR(Tide::TalentOf(Star,Tier,Which).Name)));
		Delay = FMath::Max(Delay,2.f);
		Keep();
		return;
	}
	if (!Game.Choosing() || Which < 0 || Which > 2) return;
	const Tide::Reward& R = Tide::Rewards[Game.Three[Which]];
	if (!Game.Take(Which)) return;
	Dealt = 0;
	Undone.Reset();
	Play(M,TEXT("loot_choose"),3,.8f);
	Tell(FString::Printf(TEXT("%s is yours!"),UTF8_TO_TCHAR(R.Name)));
	Delay = FMath::Max(Delay,2.f);
	Keep();
}

/** Five waves held: one of three things that stay for the rest of the game. */
void FTideBoard::Prizes(SMenuScreens& M, FPainter& P)
{
	TArray<FOffer> Offers;
	for (int I = 0; I < 3; ++I) { const Tide::Reward& R = Tide::Rewards[Game.Three[I]]; Offers.Add({ UTF8_TO_TCHAR(R.Art), UTF8_TO_TCHAR(R.Name), UTF8_TO_TCHAR(R.Line), FString() }); }
	Hand(M,P,FString::Printf(TEXT("%d waves held!"),Game.State == Tide::Phase::Running ? Game.Wave-1 : Game.Wave),TEXT("Pick a prize. It stays with you for the rest of this game."),Offers,Dealt,[this,&M](int I) { TakePrize(M,I); });
}

/** The driver has reached level 3, 6 or 9: one of two ways to go on. */
void FTideBoard::Talents(SMenuScreens& M, FPainter& P)
{
	const Tide::Structure& T = Game.Towers[Game.Hired()];
	const int Tier = Game.TalentWaiting();
	TArray<FOffer> Offers;
	for (int I = 0; I < Tide::TalentChoices; ++I) { const Tide::TalentInfo& A = Tide::TalentOf(T.Star,Tier,I); Offers.Add({ UTF8_TO_TCHAR(A.Art), UTF8_TO_TCHAR(A.Name), UTF8_TO_TCHAR(A.Line), FString() }); }
	Hand(M,P,FString::Printf(TEXT("%s is level %d!"),UTF8_TO_TCHAR(Tide::Cast[T.Star].Name),Tide::TalentTierLevel(Tier)),TEXT("Pick a talent. The other one is gone for this game."),Offers,Dealt,[this,&M](int I) { TakePrize(M,I); });
	// Whoever is learning stands beside the cards.
	const float In = FMath::Clamp(Dealt*3,0.f,1.f), Tall = 430;
	P.Standing(UTF8_TO_TCHAR(Tide::Cast[T.Star].Art),{M.W*.5f-910-260*(1-In),500+6*FMath::Sin(Dealt*2.2f)},{Tall,Tall});
}

void FTideBoard::Hand(SMenuScreens& M, FPainter& P, const FString& Head, const FString& Under, const TArray<FOffer>& Offers, float Age, TFunction<void(int)> Take)
{
	const float Mid = M.W*.5f;
	const int Many = Offers.Num();
	const FVector2f Size(Many > 3 ? 400.f : 440.f,520);
	const float Apart = Size.X+30, Left = Mid-(Apart*float(Many)-30)*.5f;
	P.Fill({0,0},{M.W,M.H},Hex(0x0A1E33,.62f*FMath::Min(1.f,Age*4)));
	P.Text(Head,{Mid,150},EFont::Black,86,Mustard,EAlign::Center,9);
	P.Text(Under,{Mid,262},EFont::ExtraBold,34,Cream,EAlign::Center,5);
	const EAct Slots[] = { EAct::Slot1, EAct::Slot2, EAct::Slot3, EAct::Slot4 };
	for (int I = 0; I < Many; ++I)
	{
		// They come up one after the other, a little too far first.
		const float U = FMath::Clamp((Age-.1f*float(I))*3.6f,0.f,1.f), Up = 1-FMath::Pow(1-U,3.f)*(1+2.2f*U);
		if (U <= 0) continue;
		const FOffer& Offer = Offers[I];
		const FName Id(*FString::Printf(TEXT("Prize%d"),I));
		const FVector2f At(Left+float(I)*Apart,350+420*(1-Up));
		M.Button(P,Id,EPlate::Navy,At,Size,FString(),30,[Take,I] { Take(I); },nullptr,true);
		const FPainter F = Offer.bCan ? P : P.Faded(.45f);
		const FVector2f C = At+FVector2f(Size.X*.5f,150);
		F.Circle(C,104,Teal,6,Ink);
		F.Image(Offer.Art,C-FVector2f(88,88+5*FMath::Sin(Age*2.4f+float(I))),{176,176});
		Snug(F,Offer.Name,At+FVector2f(Size.X*.5f,276),Size.X-50,EFont::Sign,46,Mustard,EAlign::Center);
		F.Wrapped(Offer.Line,At+FVector2f(36,350),Size.X-72,EFont::Bold,31,Cream,1.1f,EAlign::Center);
		if (!Offer.Tag.IsEmpty())
		{
			P.Plate(EPlate::Red,At+FVector2f(Size.X*.5f-110,Size.Y-40),{220,66});
			Snug(P,Offer.Tag,At+FVector2f(Size.X*.5f,Size.Y-27),196,EFont::Black,32,Cream,EAlign::Center);
		}
		if (!bTouch && !P.bPad && I < 4) P.Text(FGameSettings::Get().Hint(Slots[I]).Key,At+FVector2f(34,22),EFont::Black,38,Cream);
	}
}

/** Below the start button: somebody comes whom nothing here can hit, and what to build. A tap picks that tower. */
void FTideBoard::Warn(SMenuScreens& M, FPainter& P, float X)
{
	if (Game.State == Tide::Phase::Running && Ringed <= 0) Billboard(P,Below() ? M.W*.5f : X+750,Below() ? Rim : 860.f);
	if (Game.State != Tide::Phase::Ready || Tool >= 0 || Ringed > 0) return;
	const int Who = Game.Blind();
	if (Who < 0) return;
	const bool bFlies = Tide::Visitors[Who].Is(Tide::Flies);
	int Help = -1;
	for (const int K : { bFlies ? int(Tide::Fan) : int(Tide::Light), bFlies ? int(Tide::Zap) : int(Tide::Urchin), bFlies ? int(Tide::Light) : -1 })
		if (Help < 0 && K >= 0 && Game.Allows(K) && Open(K)) Help = K;
	const FVector2f At(Below() ? M.W-449.f : X+1030,Below() ? 122.f : 106.f), Size(419,92);
	if (M.On("Warning")) P.FocusRing(At,Size);
	P.Plate(EPlate::Red,At,Size);
	P.Standing(FString(TEXT("enemy-")) + UTF8_TO_TCHAR(Tide::Visitors[Who].Art),At+FVector2f(12,8),{76,76});
	Snug(P,bFlies ? TEXT("Nobody here can hit flyers") : TEXT("Nobody sees into the boxes"),At+FVector2f(98,13),305,EFont::Sign,27,Cream,EAlign::Left);
	Snug(P,Help < 0 ? FString(TEXT("Hit the others close to them")) : FString::Printf(TEXT("Build this: %s"),UTF8_TO_TCHAR(Tide::Kits[Help].Name)),At+FVector2f(98,49),305,EFont::ExtraBold,26,Cream,EAlign::Left);
	M.Add("Warning",At,Size,[this,&M,Help]
	{
		if (Help < 0) return;
		M.Sound(TEXT("ui_click"),3);
		Pick(Help);
		if (Tool == Help) Page = Help/8;
	},true);
}

void FTideBoard::ShowRing(const FPainter& P, float X) const
{
	if (Ringed <= 0) return;
	const float In = FMath::Min(1.f,(3.2f-Ringed)*5), Out = FMath::Min(1.f,Ringed*2);
	const FPainter F = P.Faded(Out);
	const FVector2f At(X+330,380-40*(1-In)), Size(820,230);
	F.Plate(EPlate::Rivets,At,Size);
	F.Standing(TEXT("last-stand"),At+FVector2f(34,28),{180,176});
	F.Text(TEXT("The life ring!"),At+FVector2f(240,46),EFont::Sign,58,Mustard);
	F.Text(TEXT("The sea came back to save the tank."),At+FVector2f(240,134),EFont::ExtraBold,32,Cream);
}

void FTideBoard::ShelfTuning(FTunePage& P)
{
	P.Choice(TEXT("Souvenirs that help"),"TideGifts",[] { return TArray<FString>{ TEXT("The ones you've earned"), TEXT("All of them"), TEXT("None") }; },[] { return Pockets; },[](int32 V) { Pockets = FMath::Clamp(V,0,2); }).Starts(0);
	P.Number(TEXT("Game of the day, days ahead"),TEXT(""),NAME_None,1,0,60,0,[] { return double(Ahead); },[](double V) { Ahead = int(V); }).Starts(0);
	P.Action(TEXT("Throw the life ring"),[] { if (auto* B = Live; B && !B->bSetup && !B->Game.Finished()) { B->Ringed = 3.2f; B->Game.Charge = 30; B->Game.Ring(); } });
}
