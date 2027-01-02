// The page in front of Tower Defense: the real island behind everything, its cards along the bottom, and what waits there on the right. It is laid out like the main game's map page.
#include "TideBoard.h"
#include "Barefoot.h"
#include "TideArt.h"
#include "GameSettings.h"
#include "TideCareer.h"
#include "SafeFile.h"
#include "MenuKit.h"
#include "TideMakerShow.h"

namespace TideClubLocal { void Shell(const Sign::FPainter& P, FVector2f C, float R); FString Words(const std::string& S); }

namespace TideIslesLocal
{
	/** The first card in the row, and the island the row has followed last. */
	static int First = 0, Followed = -1;
	/** A closed island whose card the keys are on. */
	static int Peeked = -1;
	static MenuKit::FScene Scene;
	static MenuKit::FSpring Lift[Tide::Maps];
	const TCHAR* const Grades[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
}

FString FTideBoard::Photo(int Which)
{
	if (Which == Tide::Homemade) Which = Tide::DressOf(Tide::Installed().Look); // it looks like that one
	return TEXT("place-") + FString(UTF8_TO_TCHAR(Tide::Islands[Which].Name)).ToLower().Replace(TEXT(" "),TEXT("-")).Replace(TEXT("'"),TEXT(""));
}

/** Nobody has played here yet, so the page shows the islands and how to start, and nothing else. */
bool FTideBoard::FirstTime() const
{
	for (const auto& Row : Farthest) for (const int W : Row) if (W > 0) return false;
	return !bAll && Kept.IsEmpty();
}

/** The picture of an island that fills the page, when the real one isn't there. */
void FTideBoard::Scenery(SMenuScreens& M, Sign::FPainter& P, int Which, bool bBlurred, float Dim) const
{
	if (Eye) { if (bBlurred) MenuKit::Blur(P,{M.W,M.H}); P.Fill({0,0},{M.W,M.H},Sign::Hex(0x0E1B28,Dim)); return; }
	TideIslesLocal::Scene.Show(Photo(Which),M.Now);
	TideIslesLocal::Scene.Paint(P,{M.W,M.H},M.Now,bBlurred,Dim,FGameSettings::Live.bCalm);
}

void FTideBoard::ShowIslands(SMenuScreens& M, Sign::FPainter& P)
{
	using namespace Sign;
	using namespace TideIslesLocal;
	const bool bNew = FirstTime();
	const float W = M.W, H = M.H;
	Scenery(M,P,Island,false,0);
	MenuKit::ShadeDown(P,{0,0},{W,150},.55f,0);
	MenuKit::ShadeDown(P,{0,H-330},{W,330},0,.6f);
	P.Text(TEXT("Tower Defense"),{W*.5f,22},EFont::Sign,52,Mustard,EAlign::Center,6);

	// Everything arrives from its own side: cards from below, the plate from the right, planks from above.
	const float Age = float(M.Now-M.PageAt);
	const auto Come = [Age](float After, float Long) { return MenuKit::Come(Age,After,Long,FGameSettings::Live.bCalm); };

	// ---- the cards, easy ones first and the king's island at the end
	const float Pitch = 252, CardY = H-244, Shelves = W-656;
	const int Fit = FMath::Clamp(int(Shelves/Pitch),2,8), Last = FMath::Max(Tide::Maps-Fit,0);
	if (Followed != Island) { Followed = Island; First = FMath::Clamp(First,Island-Fit+1,Island); }
	First = FMath::Clamp(First,0,Last);
	if (!M.bPointing) { Peeked = -1; for (int I = 0; I < Tide::Maps; ++I) if (M.On(CardId(I))) { if (Unlocked(I)) { if (Island != I) PickedOver = Kept; Island = Followed = I; } else Peeked = I; } }
	const int Won = Wins();
	P.Text(TEXT("Islands"),{34,CardY-70},EFont::Sign,32,Cream,EAlign::Left,5);
	P.Text(FString::Printf(TEXT("%d of %d stars"),AllStars(),Tide::Maps*Tide::Levels*3),{284,CardY-62},EFont::ExtraBold,27,Cream,EAlign::Left,4);
	for (int K = 0; K < Fit && First+K < Tide::Maps; ++K)
	{
		const int I = First+K;
		const bool bOpen = Unlocked(I), bHere = I == Island;
		const FName Id = CardId(I);
		const float Up = Lift[I].To(M.On(Id) ? 1.f : 0.f,M.Dt);
		const FVector2f At(34+K*Pitch+M.ShakeOf(Id),CardY), Size(236,212);
		const FPainter Q = P.Group(At+FVector2f(0,300*(1-Come(.035f*K,.34f))-8*Up),Size,1+.03f*Up,bHere ? 0.f : K%2 ? 1.f : -1.2f);
		if (M.On(Id)) Q.FocusRing({0,0},Size);
		MenuKit::Postcard(Q,Size,126,Photo(I),1.02f+.06f*Up,{.5f,.5f},bHere,bOpen);
		if (!bOpen) M.Lock(Q,{118,76},60);
		MenuKit::Fitted(Q,UTF8_TO_TCHAR(Tide::Islands[I].Name),{118,145},198,EFont::Sign,24,Ink,EAlign::Center);
		if (bOpen) MenuKit::Stars(Q,{118,192},10,Best[I][Level],3,false);
		else MenuKit::Fitted(Q,FString::Printf(TEXT("Win %d more"),FMath::Max(Tide::Islands[I].Opens-Won,1)),{118,177},198,EFont::ExtraBold,22,Ink,EAlign::Center);
		P.Layer = Q.Layer;
		M.Add(Id,At,Size,[this,I,&M,bOpen,Id] { if (!bOpen) { Peeked = I; M.Shake(Id); return; } Peeked = -1; if (Island == I && !M.bPointing) M.Spots.Focus("StartTide"); PickedOver = Kept; Island = Followed = I; M.Sound(TEXT("ui_click"),3); },false,.8f);
	}
	for (int Way = -1; Way <= 1; Way += 2) if (Last > 0)
	{
		const bool bMore = Way < 0 ? First > 0 : First < Last;
		M.Button(P,Way < 0 ? "ShelfBack" : "ShelfNext",bMore ? EPlate::Teal : EPlate::Off,{34+Fit*Pitch-(Way < 0 ? 148.f : 78.f),CardY-74},{62,58},Way < 0 ? TEXT("<") : TEXT(">"),32,[&M,Way,Fit] { First += Way*Fit; M.Hop(); },nullptr,true);
	}

	// ---- what waits there
	FPainter R = P.Group({660*(1-Come(.04f,.36f)),0},{W,H});
	const int Shown = Peeked >= 0 ? Peeked : Island;
	const Tide::Island& Isle = Tide::Islands[Shown];
	const bool bOpen = Unlocked(Shown);
	const FVector2f Box(W-590,118), In = Box+FVector2f(34,22);
	const FString Line = UTF8_TO_TCHAR(Isle.Line);
	const FString Law = UTF8_TO_TCHAR(Tide::CustomOf(Shown).Line); // some islands have a rule of their own
	const float Joke = LineCount(Line,492,Font(EFont::Bold,28))*33.f, Says = Joke+(Law.IsEmpty() ? 0.f : LineCount(Law,492,Font(EFont::ExtraBold,28))*33.f+8);
	const bool bRule = bOpen && !bNew;
	R.Plate(EPlate::Rivets,Box,{560,96+Says+(bOpen ? 232.f : 78.f)+(bRule ? 78.f : 0.f)});
	MenuKit::Fitted(R,UTF8_TO_TCHAR(Isle.Name),In,492,EFont::Sign,54,Mustard);
	R.Wrapped(Line,In+FVector2f(0,74),492,EFont::Bold,28,Cream,1.18f);
	if (!Law.IsEmpty()) R.Wrapped(Law,In+FVector2f(0,82+Joke),492,EFont::ExtraBold,28,Foam,1.18f);
	float Y = In.Y+80+Says;
	if (!bOpen)
	{
		M.Lock(R,{In.X+27,Y+30},50);
		R.Text(FString::Printf(TEXT("Win on %d more island%s"),FMath::Max(Isle.Opens-Won,1),Isle.Opens-Won > 1 ? TEXT("s") : TEXT("")),{In.X+66,Y+12},EFont::ExtraBold,29,Mustard);
	}
	else
	{
		for (int D = 0; D < Tide::Levels; ++D) if (!Dares(Island,D) && Level == D) Level = 2;
		const TPair<FString,FString> Facts[] = { { FString::FromInt(Tide::WavesOn(Island,Level)), TEXT("waves") }, { FString::FromInt(Tide::Grades[Level].Lives), TEXT("lives") }, HighScore[Island] > 0 ? TPair<FString,FString>{ Number(HighScore[Island]), TEXT("best score") } : TPair<FString,FString>{ Farthest[Island][Level] > 0 ? FString::FromInt(Farthest[Island][Level]) : FString(), TEXT("waves at best") } };
		float X = In.X;
		for (const auto& F : Facts) if (!F.Key.IsEmpty()) { X += R.Text(F.Key,{X,Y},EFont::Black,36)+8; X += R.Text(F.Value,{X,Y+6},EFont::ExtraBold,27)+28; }
		Y += 56;
		for (int D = 0; D < Tide::Levels; ++D)
		{
			const bool bDares = Dares(Island,D), bHere = D == Level;
			const FName Id(*FString::Printf(TEXT("Level%d"),D));
			const FVector2f At(In.X-4+D*126+M.ShakeOf(Id),Y), Size(118,132);
			if (M.On(Id)) R.FocusRing(At,Size);
			R.Plate(!bDares ? EPlate::Off : bHere ? EPlate::Mustard : EPlate::Navy,At,Size);
			const FLinearColor C = bHere ? Ink : Cream;
			// As many waves as it is wild.
			for (int N = 0; N <= D; ++N)
			{
				TArray<FVector2f> Crest;
				for (int S = 0; S <= 12; ++S) Crest.Add(At+FVector2f(33+S*52.f/12,24+(D ? 34.f/D : 0.f)*N+(D ? 0.f : 15.f)-5*FMath::Sin(S*PI/3)));
				R.Line(Crest,bHere ? Hex(0x1F6FB8) : WaterLight,5);
			}
			MenuKit::Fitted(R,Grades[D],{At.X+59,At.Y+68},88,EFont::Sign,22,C,EAlign::Center);
			if (bDares) MenuKit::Stars(R,{At.X+59,At.Y+109},11,Best[Island][D],3,!bHere);
			else M.Lock(R,{At.X+59,At.Y+108},26);
			M.Add(Id,At,Size,[this,D,&M,bDares,Id] { if (!bDares) { M.Shake(Id); Tell(TEXT("Win here on Hard first")); return; } Level = D; M.Sound(TEXT("pick_difficulty"),3,FMath::Min(D+1,3)); },true);
		}
		Y += 150;
		if (bRule)
		{
			const bool bBend = Bendable(Island);
			if (!bBend) Twist = 0;
			int Has = 0;
			for (int I = 1; I < Tide::Twisted; ++I) Has += (Medals[Island] >> I) & 1;
			M.Button(R,"Rules",!bBend ? EPlate::Off : Twist ? EPlate::Mustard : EPlate::Navy,{In.X-4,Y},{500,64},!bBend ? FString(TEXT("Win here for special rules")) : Twist ? FString(TEXT("Rule:  ")) + UTF8_TO_TCHAR(Tide::Twists[Twist].Name) : FString::Printf(TEXT("Special rules   %d / %d"),Has,Tide::Twisted-1),27,
				[this,&M,bBend] { if (!bBend) { M.Shake("Rules"); return; } bRules = true; M.PageAt = M.Now; M.Sound(TEXT("ui_click"),3); M.Spots.Focus(FName(*FString::Printf(TEXT("Rule%d"),Twist))); },nullptr,true);
			Y += 78;
		}
	}

	if (!bNew) Barefoot::Button(M,R,{W-330,30},{300,66},"TowerDefense",FName(*FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name)).Replace(TEXT(" "),TEXT(""))));

	// ---- go
	const FString Old = Waiting();
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	const auto Start = [this,&M] { Day = -1; Begin(Island,Level,Twist); M.Sound(TEXT("ui_click"),3); };
	float GoY = Old.IsEmpty() ? H-146 : H-226;
	if (Old.IsEmpty()) { M.Button(R,"StartTide",EPlate::Mustard,{W-590,H-134},{560,104},TEXT("Defend the tank"),42,Start,&Key,false); M.Spots.Perch(.94f); }
	else
	{
		// Continue is the big one, until somebody picks another island. Then the big sign is for that one, and says what it costs.
		const bool bElsewhere = PickedOver == Kept && !(Kept.StartsWith(FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name))+TEXT("|")) && Also(TEXT("show")).IsEmpty());
		const FVector2f Low(W-590,H-134), High(W-590,H-216), Big(560,106), Small(560,72);
		const auto Sign_ = [&](FName Id, bool bBig, const TCHAR* Words_, const FString& Under)
		{
			const FVector2f Size = bBig ? Big : Small;
			const FPainter Q = R.Group((bBig ? Low : High)+FVector2f(M.ShakeOf(Id),0),Size,M.On(Id) ? 1.04f : 1.f);
			if (M.On(Id)) Q.FocusRing({0,0},Size);
			Q.Plate(bBig ? EPlate::Mustard : EPlate::Cream,{0,0},Size);
			if (bBig) { Q.Text(Words_,{280,8},EFont::Sign,42,Ink,EAlign::Center); MenuKit::Fitted(Q,Under,{280,64},480,EFont::ExtraBold,26,Ink,EAlign::Center); }
			else MenuKit::Fitted(Q,Words_,{280,19},500,EFont::Sign,29,Ink,EAlign::Center);
			R.Layer = Q.Layer;
		};
		if (bElsewhere) { Sign_("Continue",false,*FString::Printf(TEXT("Continue %s"),*Old),FString()); Sign_("StartTide",true,TEXT("Start here"),FString::Printf(TEXT("ends your game: %s"),*Old)); }
		else { Sign_("StartTide",false,TEXT("Start a new game here"),FString()); Sign_("Continue",true,TEXT("Continue"),Old); }
		M.Add("StartTide",bElsewhere ? Low : High,bElsewhere ? Big : Small,Start,true);
		const FVector2f At = bElsewhere ? High : Low, Size = bElsewhere ? Small : Big;
		M.Add("Continue",At,Size,[this,&M] { M.Sound(TEXT("ui_click"),3); if (!Resume()) M.Shake("Continue"); },true);
	}

	// Every tower, as much money as it takes, and nothing that counts: between what there is to do here and the big sign.
	if (bRule && Old.IsEmpty() && GoY-Y > 260)
	{
		GoY -= 78;
		M.Button(R,"FreePlay",EPlate::Teal,{W-590,GoY},{560,62},TEXT("Free play: try anything"),28,[this,&M] { StartFree(); M.Sound(TEXT("ui_click"),3); },nullptr,true);
	}

	// ---- the jobs here, as far as there is room between the two
	if (bRule)
	{
		const float Top = Y+30, Room = GoY-Top-14, Each = FMath::Min((Room-68)/Tide::JobsEach,50.f);
		if (Each >= 30)
		{
			R.Plate(EPlate::Navy,{W-590,Top},{560,68+Each*Tide::JobsEach+4});
			R.Text(TEXT("Jobs here"),{In.X,Top+12},EFont::Sign,28,Mustard);
			for (int I = 0; I < Tide::JobsEach; ++I)
			{
				const Tide::Job& J = Tide::Jobs[Island][I];
				const bool bDone = (JobsDone[Island] >> I & 1) != 0;
				const FVector2f A(In.X,Top+56+I*Each);
				R.Circle(A+FVector2f(14,Each*.5f),14,bDone ? Green : Ink,3,Cream);
				if (bDone) R.Piece(TEXT("check"),A+FVector2f(3,Each*.5f-11),{22,22});
				// What to do in one line, and below it how hard it has to be: a sentence over two lines runs into the next job.
				Tide::Job What = J; What.Level = 0;
				const float Wide = bDone ? 456 : 392;
				const bool bTwo = J.Level > 0 && Each >= 40;
				MenuKit::Fitted(R,TideClubLocal::Words(Tide::Asks(bTwo ? What : J)),A+FVector2f(40,Each*.5f-(bTwo ? 22 : 16)),Wide,EFont::Bold,25,bDone ? Green : Cream);
				if (bTwo) R.Text(J.Level == 1 ? TEXT("Medium or up") : J.Level == 2 ? TEXT("Hard or Storm") : TEXT("Only in a Storm"),A+FVector2f(40,Each*.5f+4),EFont::Bold,19,Hex(0x9FB2C0));
				if (!bDone) { R.Text(FString::FromInt(Tide::ShellsJob),A+FVector2f(462,Each*.5f-17),EFont::Black,26,Mustard,EAlign::Right); TideClubLocal::Shell(R,A+FVector2f(479,Each*.5f),12); }
			}
		}
	}
	P.Layer = R.Layer;

	// ---- everything else there is, on planks at the left. A new player has enough to look at without them.
	const FKeyName Back_ = FGameSettings::Get().Hint(EAct::Back);
	M.Button(P,"Back",EPlate::Cream,{30,30},{240,66},TEXT("Back"),26,[this,&M] { Back(M); },&Back_,true,true);
	bool bCan = false;
	for (int B = 0; B < Tide::Benches; ++B) bCan |= Tide::Bought(Shop,B) < Tide::BenchSteps && ShellsLeft() >= Tide::BenchCost[Tide::Bought(Shop,B)];
	// Two doors after the first game, three more with the first win and two with the second. Whatever somebody has used already stays.
	const bool bTests = FSafeFile::IsTest() && !bFew; // tests go through every door
	const int Won_ = bAll || bTests ? 99 : Wins();
	struct FPlace { const TCHAR* Id; FString Title, Under, Art; EView To; FName First; bool bCalls; bool bOpen = true; };
	const FString Solved_ = FString::Printf(TEXT("%d of %d solved"),PuzzlesWon(),int(Tide::Puzzles.size()));
	const FPlace Places[] =
	{
		{ TEXT("Today"), TEXT("Events"), EventLine(), FString(), EView::Today, "EventDay", !Beaten(Today()), Won_ > 1 || LastDay > 0 || DaysWon > 0 },
		{ TEXT("Journey"), TEXT("The journey"), TourLine(), TEXT("secret-map"), EView::Journey, bOnTour ? FName(Tour.Over() ? "TourAgain" : "TourGo") : FName("SetOut"), bOnTour && !Tour.Over(), Won_ > 0 || bOnTour || ToursWon > 0 },
		{ TEXT("Puzzles"), TEXT("Puzzles"), Solved_, TEXT("dominoes"), EView::Puzzles, FName(*FString::Printf(TEXT("Puzzle%d"),Puzzling)), false, !Tide::Puzzles.empty() && (Won_ > 0 || PuzzlesWon() > 0) },
		{ TEXT("Workshop"), TEXT("Workshop"), FString::Printf(TEXT("%d shell%s to spend"),ShellsLeft(),ShellsLeft() == 1 ? TEXT("") : TEXT("s")), FString(), EView::Workshop, "Bench0", bCan },
		{ TEXT("Souvenirs"), TEXT("Souvenirs"), FString::Printf(TEXT("%d of %d found"),FMath::CountBits64(uint64(Tide::Earned(AllStars()))),Tide::Souvenirs), UTF8_TO_TCHAR(Tide::Shelf[0].Art), EView::Souvenirs, "Back", false, Won_ > 0 },
		{ TEXT("Book"), TEXT("The book"), TEXT("Surfers, towers, legends"), TEXT("enemy-surfer"), EView::Book, "Page0", false },
		{ TEXT("Maker"), TEXT("Your islands"), TEXT("Draw one, or paste one"), FString(), EView::Maker, "Maker", false, Won_ > 1 || Drawn() },
		// A browser page can't reach another one. Somebody new may have come only to play with a friend, so it's there from the start.
		{ TEXT("Friend"), TEXT("With a friend"), TEXT("Two cars, one island"), TEXT("tank-face-calm"), EView::Friend, "OpenTide", false, !bThrough },
	};
	// As many as fit between the title and the islands, and a little closer together when there are many.
	int Row = 0;
	const auto Shows = [bNew](const FPlace& Of) { return Of.bOpen && (!bNew || Of.To == EView::Friend); };
	int Rows = 0;
	for (const FPlace& Of : Places) Rows += Shows(Of);
	const float Apart = FMath::Min(103.f,(M.H-436)/float(FMath::Max(Rows,1))), Less = (103-Apart)*.5f;
	for (const FPlace& Of : Places)
	{
		if (!Shows(Of)) continue;
		const int I = Row++;
		const FName Id(Of.Id);
		const FVector2f At(34,126+float(I)*Apart), Size(344,Apart-15);
		const bool bOn = M.On(Id);
		const FPainter Q = P.Group(At-FVector2f(0,620*(1-Come(.03f*(4-I),.4f))),Size,bOn ? 1.04f : 1.f,I%2 ? .7f : -.8f);
		MenuKit::Ropes(Q,50,294,I ? -21.f : -34.f,6);
		if (bOn) Q.FocusRing({0,0},Size);
		Q.Plate(EPlate::Navy,{0,0},Size);
		if (Of.To == EView::Today) Q.Standing(TideArt::RiderArt(Tide::GiantOn(ThisWeek()).Boss),{6,-22-Less},{92,104}); // this week's giant looks over the plank
		else if (Of.To == EView::Maker) { Q.Circle({52,45-Less},31,WaterLight,4,Ink); Q.Circle({52,45-Less},22,Hex(0xF2D08A)); Q.Circle({52,45-Less},15,Green); }
		else if (Of.Art.IsEmpty()) TideClubLocal::Shell(Q,{52,45-Less},24); else Q.Standing(Of.Art,{20,13-Less},{64,62});
		MenuKit::Fitted(Q,Of.Title,{100,11-Less*.75f},222,EFont::Sign,29-Less*.35f,Mustard);
		MenuKit::Fitted(Q,Of.Under,{100,51-Less*1.75f},222,EFont::ExtraBold,23-Less*.25f,Cream);
		if (Of.bCalls) { Q.Circle({Size.X-8,8},15+1.5f*FMath::Sin(float(FMath::Fmod(M.Now,100.))*4),Red,3,Cream); Q.Text(TEXT("!"),{Size.X-8,-9},EFont::Black,26,Cream,EAlign::Center); }
		P.Layer = Q.Layer;
		M.Add(Id,At,Size,[this,&M,To = Of.To,Sits = Of.First] { if (To == EView::Maker) { M.PageAt = M.Now; OpenMaker(M); return; } View = To; M.PageAt = M.Now; M.Sound(TEXT("ui_click"),3); M.Spots.Focus(Sits); },true);
	}
	if (Rows < int(UE_ARRAY_COUNT(Places))) P.Text(Won_ > 0 ? TEXT("More with your next win") : TEXT("Win an island, and the journey opens"),{206,130+float(Rows)*Apart},EFont::ExtraBold,24,Cream,EAlign::Center,4);
}
