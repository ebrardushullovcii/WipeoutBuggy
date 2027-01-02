// The pages behind the signs of Tower Defense's island page: the workshop, the souvenirs and the special rules. And how a game ends.
// All of them are laid out like TideIslesPage.cpp: the island behind everything, what one looks at on the right, and what to press below it.
#include "TideBoard.h"
#include "Fingers.h"
#include "TideArt.h"
#include "GameSettings.h"
#include "TideCareer.h"
#include "MenuKit.h"
#include "TideMakerShow.h"

namespace TideClubLocal { void Shell(const Sign::FPainter& P, FVector2f C, float R); FString Words(const std::string& S); FString BenchName(int B); FString BenchArt(int B); }

namespace TidePagesLocal
{
	using namespace Sign;
	const TCHAR* const Grades[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
	/** The souvenir and the rule the plate on the right talks about. */
	static int Souvenir = 0, Rule = 1;
	static MenuKit::FSpring Lift[24];

	float Ease(float Age, float After, float Long) { return EaseOut(FMath::Clamp((Age-After)/Long,0.f,1.f)); }
	/** Something nobody has yet: only its dark shape. */
	const FLinearColor Shape(.05f,.09f,.15f);

	/** A medal on a ribbon. */
	void Medal(const FPainter& P, FVector2f C, float R, bool bHas)
	{
		const FLinearColor Band = bHas ? Red : Hex(0x3B5268);
		for (const float S : { -1.f, 1.f })
		{
			const FPainter Q = P.Group({ C.X+S*R*.34f-R*.24f,C.Y-R*1.75f },{ R*.48f,R*1.3f },1.f,S*-14.f,{ .5f,1.f });
			Q.Fill({-3,-3},{R*.48f+6,R*1.3f+6},Ink,3); Q.Fill({0,0},{R*.48f,R*1.3f},Band,2); Q.Fill({R*.17f,0},{R*.14f,R*1.3f},bHas ? Cream : Hex(0x5B7288));
			P.Layer = Q.Layer;
		}
		P.Circle(C,R,bHas ? Mustard : Hex(0x24384C),R*.12f,bHas ? Ink : Hex(0x5B7288));
		P.Star(C,R*.58f,bHas ? Cream : Hex(0x5B7288));
	}
}

/** What every page behind a sign has: the island behind it, its name in the middle, and the way back. */
void FTideBoard::Frame(SMenuScreens& M, Sign::FPainter& P, const FString& Title, int Which)
{
	using namespace Sign;
	Scenery(M,P,Which,true,.34f);
	MenuKit::ShadeDown(P,{0,0},{M.W,150},.5f,0);
	// The whole page comes up a little as it opens.
	const float Come = MenuKit::Come(float(M.Now-M.PageAt),0,.28f,FGameSettings::Live.bCalm);
	if (Come < 1) P.Geo = P.Group({0,46*(1-Come)},{M.W,M.H}).Geo;
	P.Text(Title,{M.W*.5f,22},EFont::Sign,52,Mustard,EAlign::Center,6);
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Back);
	M.Button(P,"Back",EPlate::Cream,{30,30},{240,66},TEXT("Back"),26,[this,&M] { Back(M); },&Key,true,true);
}

void FTideBoard::ShellPurse(const Sign::FPainter& P, float Right) const
{
	MenuKit::Purse(P,Right,22,FString(),Sign::Number(ShellsLeft()),TEXT("shells"),TEXT("to spend"),[](const Sign::FPainter& Q, FVector2f C, float R) { TideClubLocal::Shell(Q,C,R); });
}

// ---------------------------------------------------------------- the workshop
void FTideBoard::BuyBench(SMenuScreens& M, int B, FName Id)
{
	const int Had = Tide::Bought(Shop,B);
	if (Had >= Tide::BenchSteps || ShellsLeft() < Tide::BenchCost[Had]) { M.Shake(Id); return; }
	Shop = Tide::With(Shop,B,Had+1);
	TidePagesLocal::Lift[B].Speed = 7;
	Play(M,TEXT("tower_upgrade"),3,.7f);
	Write();
}

void FTideBoard::ShowShop(SMenuScreens& M, Sign::FPainter& P, float X)
{
	using namespace Sign;
	using namespace TidePagesLocal;
	Frame(M,P,TEXT("Workshop"),Island);
	ShellPurse(P,M.W-30);
	const int Left = ShellsLeft();
	const float Room = M.W-34-624;
	const int Across = FMath::Clamp(int(Room/210),6,9), Rows = (Tide::Benches+Across-1)/Across;
	const float Wide = (Room-(Across-1)*12)/Across, Tall = FMath::Min((M.H-130-150-(Rows-1)*14)/Rows,300.f);
	for (int B = 0; B < Tide::Benches; ++B) if (M.On(FName(*FString::Printf(TEXT("Bench%d"),B)))) Bench = B;
	for (int B = 0; B < Tide::Benches; ++B)
	{
		const int Has = Tide::Bought(Shop,B);
		const bool bFull = Has >= Tide::BenchSteps, bCan = !bFull && Left >= Tide::BenchCost[Has], bHere = B == Bench;
		const FName Id(*FString::Printf(TEXT("Bench%d"),B));
		const float Up = Lift[B].To(M.On(Id) ? 1.f : 0.f,M.Dt);
		const FVector2f At(34+(B%Across)*(Wide+12)+M.ShakeOf(Id),130+(B/Across)*(Tall+14)), Size(Wide,Tall);
		const FPainter Q = P.Group(At,Size,1+.03f*Up);
		if (M.On(Id)) Q.FocusRing({0,0},Size);
		Q.Plate(bHere ? EPlate::Mustard : bFull ? EPlate::Teal : EPlate::Cream,{0,0},Size);
		// Its steps as a ribbon at the top, and the picture as large as the card.
		const FLinearColor Dark = bFull && !bHere ? Cream : Ink;
		Q.Circle({Wide*.5f,Tall*.47f},Tall*.27f,bHere ? Hex(0xE08A12,.55f) : bFull ? Hex(0x0A6E72) : Hex(0xC9DCD3));
		const float Air = B < Tide::Kinds ? 1.18f : 1.f; // the towers' pictures have room around them
		Q.Standing(TideClubLocal::BenchArt(B),{Wide*.5f-(Wide*.5f-14)*Air,Tall-72-(Tall-118)*Air-4*Up},FVector2f(Wide-28,Tall-118)*Air);
		MenuKit::Fitted(Q,TideClubLocal::BenchName(B),{Wide*.5f,14},Wide-30,EFont::Sign,24,Dark,EAlign::Center);
		for (int I = 0; I < Tide::BenchSteps; ++I) Q.Star({26.f+I*27,Tall-35},12,I < Has ? (bHere ? Cream : bFull ? Mustard : Red) : Hex(0x0E1B28,.28f));
		if (bFull) Q.Text(TEXT("Done"),{Wide-22,Tall-51},EFont::ExtraBold,26,Dark,EAlign::Right);
		else
		{
			Q.Text(FString::FromInt(Tide::BenchCost[Has]),{Wide-58,Tall-56},EFont::Black,33,bCan ? Ink : Hex(0x8B2A1A),EAlign::Right);
			TideClubLocal::Shell(Q,{Wide-36,Tall-35},15);
		}
		P.Layer = Q.Layer;
		M.Add(Id,At,Size,[this,&M,B,Id] { if (bTouch) Bench = B; else BuyBench(M,B,Id); },true); // a finger has to be able to read first, and buys with the sign
	}

	// ---- the one that is chosen
	const int Has = Tide::Bought(Shop,Bench);
	const bool bFull = Has >= Tide::BenchSteps, bCan = !bFull && Left >= Tide::BenchCost[Has];
	const FVector2f Box(M.W-590,130), In = Box+FVector2f(34,20);
	P.Plate(EPlate::Rivets,Box,{560,M.H-130-150});
	MenuKit::Fitted(P,TideClubLocal::BenchName(Bench),{Box.X+280,In.Y},492,EFont::Sign,50,Mustard,EAlign::Center);
	const float High = M.H-130-150-430;
	P.Circle({Box.X+280,In.Y+84+High*.5f},High*.5f,Teal,6,Ink);
	P.Standing(TideClubLocal::BenchArt(Bench),{In.X+66,In.Y+74},{360,High+8});
	for (int I = 0; I < Tide::BenchSteps; ++I)
	{
		const FVector2f A(In.X,In.Y+104+High+I*94);
		const bool bHas = I < Has, bNext = I == Has;
		if (bNext) P.Fill(A-FVector2f(12,8),{516,84},Hex(0x0E1B28,.55f),14);
		P.Circle(A+FVector2f(24,34),22,bHas ? Mustard : bNext ? Teal : Ink,4,bHas ? Ink : bNext ? Cream : Hex(0x5B7288));
		if (bHas) P.Star(A+FVector2f(24,34),13,Cream); else P.Text(FString::FromInt(I+1),A+FVector2f(24,18),EFont::Black,27,bNext ? Cream : Hex(0x8FA3B5),EAlign::Center);
		const FString Gives = UTF8_TO_TCHAR(Tide::Gives(Tide::Bench[Bench][I]));
		const float Long = bHas ? 430.f : 330.f;
		const bool bTwo = Measure(Gives,Font(EFont::Bold,28)).X > Long;
		P.Wrapped(Gives,A+FVector2f(62,bTwo ? 2.f : 17.f),Long,EFont::Bold,28,bHas ? Mustard : bNext ? Cream : Hex(0x8FA3B5),1.1f);
		if (bHas) continue;
		P.Text(FString::FromInt(Tide::BenchCost[I]),A+FVector2f(446,14),EFont::Black,34,bNext ? Mustard : Hex(0x8FA3B5),EAlign::Right);
		TideClubLocal::Shell(P,A+FVector2f(470,35),16);
	}
	// The same as a press on its card, in the place where every page has its big sign.
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	const FVector2f Go(M.W-590+M.ShakeOf("ShopBuy"),M.H-134), Large(560,104);
	M.Add("ShopBuy",Go,Large,[this,&M] { BuyBench(M,Bench,"ShopBuy"); },true);
	if (M.On("ShopBuy")) P.FocusRing(Go,Large);
	P.Plate(bCan ? EPlate::Mustard : bFull ? EPlate::Teal : EPlate::Off,Go,Large);
	const float KW = bCan && !Fingers::Used() ? FPainter::KeyWidth(Key,P.bPad)+18 : 0;
	MenuKit::Fitted(P,bFull ? FString(TEXT("All three done")) : bCan ? FString::Printf(TEXT("Build for %d shells"),Tide::BenchCost[Has]) : FString::Printf(TEXT("%d more shell%s"),Tide::BenchCost[Has]-Left,Tide::BenchCost[Has]-Left == 1 ? TEXT("") : TEXT("s")),Go+FVector2f((560-KW)*.5f,28),500-KW,EFont::Sign,36,bCan ? Ink : Cream,EAlign::Center);
	if (KW > 0) P.Key(Key,Go+FVector2f(560-KW-12,31));

	M.Button(P,"ShopReset",Shop ? EPlate::Cream : EPlate::Off,{34,M.H-116},{330,76},TEXT("Take it all back"),26,[this,&M]
	{
		if (!Shop) { M.Shake("ShopReset"); return; }
		Shop = 0; M.Sound(TEXT("ui_click"),3); Write();
	},nullptr,true);
	P.Text(TEXT("You get every shell back. Stars, jobs, medals and daily wins bring more."),{388,M.H-96},EFont::ExtraBold,27,Cream,EAlign::Left,4);
}

// ---------------------------------------------------------------- the souvenirs
void FTideBoard::ShowShelf(SMenuScreens& M, Sign::FPainter& P, float X)
{
	using namespace Sign;
	using namespace TidePagesLocal;
	Frame(M,P,TEXT("Souvenirs"),Island);
	const int Have = AllStars(), All = Tide::Maps*Tide::Levels*3;
	const unsigned Mine = Tide::Earned(Have);
	MenuKit::Purse(P,M.W-30,22,FString(),Number(Have),TEXT("stars"),FString::Printf(TEXT("of %d"),All),[](const FPainter& Q, FVector2f C, float R) { Q.Star(C,R,Mustard); });
	// Three boards on the wall with four on each.
	const float Room = M.W-34-624, Cell = Room/4, Deep = (M.H-120-40)/3;
	for (int I = 0; I < Tide::Souvenirs; ++I) if (M.On(FName(*FString::Printf(TEXT("Souvenir%d"),I)))) Souvenir = I;
	for (int Row = 0; Row < 3; ++Row)
	{
		const float Y = 120+(Row+1)*Deep-62;
		for (const float Rope : { 82.f,Room-10 }) MenuKit::Ropes(P,Rope,Rope,Row ? Y-Deep+30 : Rope < 100 ? 98.f : -10.f,Y+2);
		P.Fill({30,Y-3},{Room+8,38},Ink,7); P.Fill({34,Y},{Room,30},Hex(0xA8702F),5); P.Fill({34,Y},{Room,9},Hex(0xD19A4E),5); P.Fill({34,Y+20},{Room,2},Hex(0x7C4F1E));
	}
	for (int I = 0; I < Tide::Souvenirs; ++I)
	{
		const Tide::Souvenir& S = Tide::Shelf[I];
		const bool bMine = Mine >> I & 1;
		const FName Id(*FString::Printf(TEXT("Souvenir%d"),I));
		const float Up = Lift[I].To(M.On(Id) ? 1.f : 0.f,M.Dt), Floor = 120+(I/4+1)*Deep-62;
		const FVector2f At(34+(I%4)*Cell+10+M.ShakeOf(Id),Floor-Deep+74), Size(Cell-20,Deep-36);
		if (I == Souvenir) P.Circle({At.X+Size.X*.5f,Floor-92},96+6*Up,Mustard.CopyWithNewOpacity(.38f));
		const FPainter Q = P.Group(At,{Size.X,Floor-At.Y},1+.09f*Up,0,{.5f,1.f});
		Q.Standing(UTF8_TO_TCHAR(S.Art),{Size.X*.5f-90,Floor-At.Y-178},{180,180},bMine ? FLinearColor::White : Shape);
		P.Layer = Q.Layer;
		// Its name on a brass plate on the edge of the board, or how many stars it still takes.
		if (bMine) MenuKit::Tag(P,{At.X+Size.X*.5f,Floor+2},UTF8_TO_TCHAR(S.Name),I == Souvenir ? EPlate::Mustard : EPlate::Cream,FString(),false,23,EAlign::Center);
		else MenuKit::Tag(P,{At.X+Size.X*.5f,Floor+2},FString::Printf(TEXT("%d more"),S.Stars-Have),I == Souvenir ? EPlate::Mustard : EPlate::Navy,FString(),true,23,EAlign::Center);
		M.Add(Id,At,Size,[this,I,&M] { Souvenir = I; M.Sound(TEXT("ui_click"),3); },true);
	}
	const Tide::Souvenir& S = Tide::Shelf[Souvenir];
	const bool bMine = Mine >> Souvenir & 1;
	const FVector2f Box(M.W-590,130), Size(560,700);
	P.Plate(EPlate::Rivets,Box,Size);
	const float R = 160, Y = Box.Y+38+R;
	P.Circle({Box.X+280,Y},R,bMine ? Teal : Hex(0x24384C),6,Ink);
	P.Standing(UTF8_TO_TCHAR(S.Art),{Box.X+280-135,Y-140+4*FMath::Sin(float(FMath::Fmod(M.Now,100.))*2)},{270,270},bMine ? FLinearColor::White : Shape);
	MenuKit::Fitted(P,bMine ? FString(UTF8_TO_TCHAR(S.Name)) : FString(TEXT("Not found yet")),{Box.X+280,Y+R+28},492,EFont::Sign,46,Mustard,EAlign::Center);
	const float Said = P.Wrapped(UTF8_TO_TCHAR(S.Line),{Box.X+40,Y+R+100},480,EFont::Bold,34,Cream,1.15f,EAlign::Center);
	float Z = Y+R+130+Said;
	if (!bMine)
	{
		P.Bar({Box.X+50,Z},{460,30},float(Have)/FMath::Max(S.Stars,1),Mustard);
		P.Text(FString::Printf(TEXT("%d of %d stars"),Have,S.Stars),{Box.X+280,Z+42},EFont::ExtraBold,29,Cream,EAlign::Center);
	}
	else P.Text(TEXT("Helps in every usual game"),{Box.X+280,Z},EFont::ExtraBold,28,Foam,EAlign::Center);
	P.Wrapped(TEXT("Stars come from winning: three for an island and level without losing a life."),{Box.X+40,Box.Y+Size.Y-100},480,EFont::Bold,26,Cream,1.15f,EAlign::Center);
}

// ---------------------------------------------------------------- the special rules
void FTideBoard::Rules(SMenuScreens& M, Sign::FPainter& P, float X)
{
	using namespace Sign;
	using namespace TidePagesLocal;
	Frame(M,P,TEXT("Special rules"),Island);
	constexpr int Many = Tide::Twisted-1, Across = 4;
	constexpr int Rows = (Many+Across-1)/Across;
	const float Room = M.W-34-624, Wide = (Room-(Across-1)*14)/Across, Tall = (M.H-130-40-(Rows-1)*16)/Rows;
	int Has = 0;
	for (int I = 1; I < Tide::Twisted; ++I) { Has += Medals[Island] >> I & 1; if (M.On(FName(*FString::Printf(TEXT("Rule%d"),I)))) Rule = I; }
	if (M.On("Rule0") && Twist) Rule = Twist;
	const auto Take = [this,&M](int I) { Twist = I; bRules = false; M.Sound(TEXT("ui_click"),3); M.Spots.Focus("StartTide"); };
	for (int I = 1; I < Tide::Twisted; ++I)
	{
		const int K = I-1;
		const bool bHas = Medals[Island] >> I & 1, bHere = I == Rule;
		const FName Id(*FString::Printf(TEXT("Rule%d"),I));
		const float Up = Lift[K].To(M.On(Id) ? 1.f : 0.f,M.Dt);
		const FVector2f At(34+(K%Across)*(Wide+14),130+(K/Across)*(Tall+16)), Size(Wide,Tall);
		const FPainter Q = P.Group(At,Size,1+.03f*Up,(K%2 ? .7f : -.7f)*(1-Up));
		if (M.On(Id)) Q.FocusRing({0,0},Size);
		Q.Plate(bHere ? EPlate::Mustard : EPlate::Navy,{0,0},Size);
		Medal(Q,{Wide*.5f,Tall*.5f},FMath::Min(Tall*.24f,62.f),bHas);
		MenuKit::Fitted(Q,UTF8_TO_TCHAR(Tide::Twists[I].Name),{Wide*.5f,Tall-62},Wide-40,EFont::Sign,30,bHere ? Ink : Cream,EAlign::Center);
		if (I == Twist) MenuKit::Tag(Q,{Wide-8,-10},TEXT("On"),EPlate::Teal,FString(),false,24,EAlign::Right);
		P.Layer = Q.Layer;
		M.Add(Id,At,Size,[Take,I] { Take(I); },true);
	}
	const Tide::Twist& T = Tide::Twists[Rule];
	const bool bHas = Medals[Island] >> Rule & 1;
	const FVector2f Box(M.W-590,130);
	P.Plate(EPlate::Rivets,Box,{560,M.H-130-252});
	Medal(P,{Box.X+280,Box.Y+220},96,bHas);
	MenuKit::Fitted(P,UTF8_TO_TCHAR(T.Name),{Box.X+280,Box.Y+340},492,EFont::Sign,46,Mustard,EAlign::Center);
	const float Said = P.Wrapped(UTF8_TO_TCHAR(T.Line),{Box.X+40,Box.Y+412},480,EFont::Bold,34,Cream,1.15f,EAlign::Center);
	P.Text(bHas ? TEXT("You have this medal") : TEXT("Win like this for its medal"),{Box.X+280,Box.Y+430+Said},EFont::ExtraBold,28,bHas ? Green : Foam,EAlign::Center);
	P.Text(FString::Printf(TEXT("%s:  %d of %d medals"),UTF8_TO_TCHAR(Tide::Islands[Island].Name),Has,Many),{Box.X+280,M.H-130-252+130-58},EFont::ExtraBold,27,Cream,EAlign::Center);
	M.Button(P,"Rule0",Twist ? EPlate::Cream : EPlate::Mustard,{M.W-590,M.H-218},{560,72},TEXT("The usual game"),30,[Take] { Take(0); },nullptr,true);
	M.Button(P,"FreePlay",EPlate::Teal,{M.W-590,M.H-122},{560,72},TEXT("Free play: try anything"),30,[this,&M] { bRules = false; StartFree(); M.Sound(TEXT("ui_click"),3); },nullptr,true);
}

// ---------------------------------------------------------------- how it ended
void FTideBoard::ShowEnd(SMenuScreens& M, Sign::FPainter& P, float X)
{
	using namespace Sign;
	using namespace TideArt;
	using namespace TidePagesLocal;
	static int Rang = 0;
	const bool bWon = Game.State == Tide::Phase::Won;
	const float Age = Ended, Mid = M.W*.5f, Top = (M.H-1080)*.5f;
	const bool bProud = bWon || (Event.Giant() && Game.Fair.Beaten > 0);
	const int After = bWon ? Following() : -1;
	if (Age < .2f) Rang = 0;

	// ---- the big sign drops in on its ropes
	float Y = 0, Turn = 0;
	if (!FGameSettings::Live.bCalm) Drop(Age/.75f,Y,Turn);
	const FPainter S = P.Group({Mid-500,Top-14+Y},{1000,196},1,Turn,{.5f,-1.1f});
	S.Rope(120,0); S.Rope(862,0); S.Plate(bProud ? EPlate::Rivets : EPlate::Red,{0,0},{1000,196});
	MenuKit::Fitted(S,Event.On() ? *EndOfShow().ToUpper() : bWon ? (Island == Tide::Throne ? TEXT("THE KING BOWS OUT!") : TEXT("TANK YOU VERY MUCH!")) : TEXT("THE TANK WENT SURFING!"),{500,26},910,EFont::Sign,80,bProud ? Mustard : Cream,EAlign::Center);
	// A drawn island may begin at a later wave, and only the ones played count.
	const int Skipped = Drawn() ? Tide::OwnFirst-1 : 0, Lasted = FMath::Max(Game.Wave-1-Skipped,0);
	MenuKit::Fitted(S,Event.On() ? EventNews : bWon ? WonLine() : Game.Endless ? FString::Printf(TEXT("%s held for %d waves"),UTF8_TO_TCHAR(Tide::Islands[Island].Name),Lasted) : FString::Printf(TEXT("%s held for %d of %d waves"),UTF8_TO_TCHAR(Tide::Islands[Island].Name),Lasted,Tide::WavesOn(Island,Level)-Skipped),{500,130},910,EFont::Bold,33,Cream,EAlign::Center);
	P.Layer = S.Layer;

	// ---- what happened, on the left
	const float L = Ease(Age,.45f,.35f), R = Ease(Age,.6f,.35f);
	const bool bTop = bWon || Event.Giant(); // something stands on its upper edge
	const FVector2f A(Mid-880,Top+(bTop ? 292.f : 222.f)+(1-L)*60), Large(840,bTop ? 428.f : 498.f);
	if (L > 0)
	{
		const FPainter Q = P.Faded(L);
		Q.Plate(EPlate::Navy,A,Large);
		float Line = A.Y+(bTop ? 76.f : 30.f);
		const TPair<FString,FString> Numbers[] = { { FString::FromInt(Event.On() ? Game.Wave : bWon ? Game.Wave-Skipped : Lasted), TEXT("waves") }, { Number(Game.Popped), Game.Popped == 1 ? TEXT("wipeout") : TEXT("wipeouts") }, { FString::FromInt(Game.Life), Game.Life == 1 ? TEXT("life left") : TEXT("lives left") } };
		for (int I = 0; I < 3; ++I)
		{
			const float C = A.X+Large.X*(.5f+(I-1)*.32f);
			Q.Text(Numbers[I].Key,{C,Line},EFont::Black,62,I == 1 ? Mustard : Cream,EAlign::Center);
			Q.Text(Numbers[I].Value,{C,Line+68},EFont::ExtraBold,28,Cream,EAlign::Center);
		}
		Line += 124;
		// The three who did the most, the best one in the middle.
		TArray<int> Best_;
		for (int I = 0; I < int(Game.Towers.size()); ++I) if (Game.Towers[I].Kills > 0) Best_.Add(I);
		Best_.StableSort([this](int One, int Two) { return Game.Towers[One].Kills > Game.Towers[Two].Kills; });
		if (Best_.Num())
		{
			Q.Fill({A.X+40,Line},{Large.X-80,4},Hex(0x0E1B28,.6f));
			for (int I = 0; I < Best_.Num() && I < 3; ++I)
			{
				const auto& T = Game.Towers[Best_[I]];
				const float Grow = I ? 1.f : 1.2f;
				const FVector2f C(A.X+Large.X*.5f+(I == 0 ? 0.f : I == 1 ? -250.f : 250.f),Line+88);
				Q.Circle(C+FVector2f(0,10),56*Grow,I ? Teal : Mustard,5,Ink);
				Q.Standing(ArtOf(T),C-FVector2f(66,78)*Grow,FVector2f(132,136)*Grow);
				Q.Text(FString::Printf(TEXT("%s wipeout%s"),*Number(T.Kills),T.Kills == 1 ? TEXT("") : TEXT("s")),C+FVector2f(0,78),EFont::ExtraBold,26,Cream,EAlign::Center);
			}
		}
		else
		{
			Q.Fill({A.X+40,Line},{Large.X-80,4},Hex(0x0E1B28,.6f));
			Q.Text(TEXT("No tower got anybody"),{A.X+Large.X*.5f,Line+74},EFont::Sign,32,Cream,EAlign::Center);
		}
		// Jobs that were done on the way, each on its own small sign.
		float JX = A.X+30;
		for (int I = 0; I < Tide::JobsEach; ++I) if (NewJobs >> I & 1) JX += MenuKit::Tag(Q,{JX,A.Y+Large.Y-22},UTF8_TO_TCHAR(Tide::Jobs[Island][I].Name),EPlate::Teal,TEXT("check"),false,25)+14;
		P.Layer = Q.Layer;
	}
	if (Event.On()) { if (bTop && L > 0) EndShow(P.Faded(L),{A.X+Large.X*.5f,A.Y-10},Age); }
	else if (bWon)
	{
		if (Drawn())
		{
			const FVector2f C(A.X+Large.X*.5f,A.Y-12);
			const float U = FMath::Clamp((Age-.8f)/.24f,0.f,1.f);
			if (U > 0) { P.Star(C,79*(1+1.1f*(1-U)),Ink,(1-U)*70); P.Star(C,70*(1+1.1f*(1-U)),Mustard,(1-U)*70); }
			if (U >= 1 && !Rang) { Rang = 1; M.Sound(TEXT("pick_difficulty"),3,1); }
		}
		else if (Game.Play)
		{
			if (const float U = FMath::Clamp((Age-.7f)/.3f,0.f,1.f); U > 0)
			{
				Medal(P.Group({A.X+Large.X*.5f-70,A.Y-76},{140,140},Pop(U)),{70,70},60,true);
				P.Layer += 12;
				MenuKit::Tag(P,{A.X+Large.X*.5f+84,A.Y-22},UTF8_TO_TCHAR(Game.Rule().Name),EPlate::Mustard,FString(),false,28);
			}
		}
		else for (int I = 0; I < 3; ++I)
		{
			// One after another they slam down, the middle one a little larger.
			const float U = FMath::Clamp((Age-.8f-I*.32f)/.24f,0.f,1.f), Full = I == 1 ? 70.f : 56.f;
			const FVector2f C(A.X+Large.X*.5f+(I-1)*142,A.Y-(I == 1 ? 12.f : -2.f));
			P.Star(C,Full+9,Ink); P.Star(C,Full,Hex(0x24384C));
			if (I >= StarsNow() || U <= 0) continue;
			P.Star(C,(Full+9)*(1+1.1f*(1-U)),Ink,(1-U)*70); P.Star(C,Full*(1+1.1f*(1-U)),Mustard,(1-U)*70);
			if (U >= 1 && Rang <= I) { Rang = I+1; M.Sound(TEXT("pick_difficulty"),3,I+1); }
		}
	}

	// ---- what comes next, on the right
	const FVector2f B(Mid+4,Top+222+(1-R)*60);
	const float Right = 876;
	if (R > 0 && bWon)
	{
		const int Shown = After >= 0 ? After : Island;
		const FPainter Q = P.Group(B+FVector2f(30,0),{Right-60,498},1,1.5f).Faded(R);
		MenuKit::Postcard(Q,{Right-60,498},378,Photo(Shown),1.04f,{.5f,.5f},false);
		MenuKit::Tag(Q,{30,30},After >= 0 ? TEXT("Next stop") : Event.Giant() ? TEXT("Nobody is thirsty now") : TEXT("Safe and dry"),EPlate::Teal,FString(),false,28);
		MenuKit::Fitted(Q,UTF8_TO_TCHAR(Tide::Islands[Shown].Name),{30,412},Right-360,EFont::Sign,46,Ink);
		if (Event.Giant()) Q.Standing(RiderArt(Event.Boss),{Right-60-330,60},{300,330}); // he had to stay for the picture
		if (Drawn()) { if (Maker) Maker->OnCard(Q,{Right-60,498},378); }
		else if (!Event.On()) MenuKit::Stars(Q,{Right-60-110,444},24,Best[Shown][Level],3,false);
		else if (Event.Trial() && Game.Book.Leaked > 0) MenuKit::Fitted(Q,FString::Printf(TEXT("%d seconds of it for lost lives"),Game.Book.Leaked*Tide::TrialFine),{Right-90,428},370,EFont::ExtraBold,27,Ink,EAlign::Right);
		P.Layer = Q.Layer;
	}
	else if (R > 0 && Game.Endless) EndScore(P.Faded(R),B,Right);
	else if (R > 0)
	{
		// Whoever is still there laughs about it.
		int Count[Tide::Riders] = {}, Who = 0;
		for (const auto& U : Game.Pack) if (U.Health > 0) ++Count[U.Type];
		for (int I = 0; I < Tide::Riders; ++I) if (Count[I] > Count[Who] || (Count[I] && Tide::Visitors[I].Is(Tide::Chief))) Who = I;
		if (Event.Giant()) Who = Event.Boss;
		const FPainter Q = P.Faded(R);
		Q.Plate(EPlate::Navy,B,{Right,498});
		const float Hop = FGameSettings::Live.bCalm ? 0.f : FMath::Abs(FMath::Sin(Age*4))*12;
		Q.Circle(B+FVector2f(196,262),142,Hex(0x24384C),5,Ink);
		Q.Standing(RiderArt(Who),B+FVector2f(56,102-Hop),{280,310});
		Q.Text(TEXT("For next time"),B+FVector2f(376,54),EFont::Sign,38,Mustard);
		Q.Wrapped(Event.Giant() ? FString(UTF8_TO_TCHAR(Tide::Colossi[Event.Boss-Tide::Van].Answer)) : Advice(),B+FVector2f(376,118),456,EFont::Bold,34,Cream,1.2f);
		P.Layer = Q.Layer;
	}
	if (R > 0)
	{
		// What came into the beach bag. It lies on the photo or on the sheet, above the big button.
		const FPainter Q = P.Faded(R);
		const float BY = B.Y+(bWon ? 322 : 446);
		float BX = B.X+54;
		for (const int I : Brought) BX += MenuKit::Tag(Q,{BX,BY},FString::Printf(TEXT("In your bag: %s"),UTF8_TO_TCHAR(Tide::Bag[I].Name)),EPlate::Mustard,UTF8_TO_TCHAR(Tide::Bag[I].Art),false,25)+14;
		P.Layer = Q.Layer;
	}
	const int New = ShellsEarned()-ShellsBefore, Left = ShellsLeft();
	if (New > 0 && R > 0)
	{
		const float U = FMath::Clamp((Age-1.5f)/.35f,0.f,1.f);
		const FPainter Q = P.Group({Mid+Right-176,Top+186},{180,84},U > 0 ? Pop(U) : .01f,5).Faded(FMath::Min(U*4,1.f));
		Q.Plate(EPlate::Teal,{0,0},{180,84});
		Q.Text(FString::Printf(TEXT("+%d"),New),{104,13},EFont::Black,46,Cream,EAlign::Right);
		TideClubLocal::Shell(Q,{136,42},24);
		P.Layer = Q.Layer;
	}

	// ---- and what to press. Not at once, or a key still held from the fight would choose.
	if (Age < (bWon ? 1.2f : .8f)) return;
	const auto Islands_ = [this,&M] { bSetup = true; if (Event.On()) { View = EView::Today; EventCard = Event.Giant() ? 1 : 2; M.PageAt = M.Now; M.Spots.Focus(EventCard == 1 ? "EventBoss" : "EventTrial"); return; } M.Spots.Focus("StartTide"); };
	const auto Repeat = [this,&M] { if (Event.On()) StartShow(M,Event); else if (Day >= 0) StartDay(M); else Begin(Island,Level,Game.Play); };
	const float GoY = Top+750, RowY = Top+876;
	if (Drawn() && Maker) { Maker->Ending(M,P,Mid,GoY); return; }
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	if (After >= 0) M.Button(P,"Onward",EPlate::Mustard,{Mid+34,GoY},{Right-60,108},FString::Printf(TEXT("On to %s"),UTF8_TO_TCHAR(Tide::Islands[After].Name)),42,[this,&M,After] { Island = After; bSetup = true; M.Spots.Focus("StartTide"); },&Key,false);
	else M.Button(P,"Again",EPlate::Mustard,{Mid+34,GoY},{Right-60,108},bWon ? TEXT("Play again") : TEXT("Try again"),46,Repeat,&Key,false);
	bool bCan = false;
	for (int I = 0; I < Tide::Benches; ++I) bCan |= Tide::Bought(Shop,I) < Tide::BenchSteps && Left >= Tide::BenchCost[Tide::Bought(Shop,I)];
	if (Event.On()) M.Button(P,"Islands",EPlate::Cream,{Mid-880,GoY},{840,108},TEXT("All events"),34,Islands_,nullptr,true);
	else if (bWon) M.Button(P,"Endless",EPlate::Cream,{Mid-880,GoY},{840,108},TEXT("Keep going for a high score"),34,[this,&M] { GoOn(M); },nullptr,true);
	else if (Lost.Len()) M.Button(P,"Retry",EPlate::Cream,{Mid-880,GoY},{840,108},TEXT("Only that wave again, for one star"),34,[this,&M] { TryAgain(M); },nullptr,true);
	if (bCan)
	{
		M.Button(P,"ToShop",EPlate::Teal,{Mid-880,RowY},{540,84},FString::Printf(TEXT("Workshop:  %d     "),Left),31,[this,&M] { bSetup = true; View = EView::Workshop; M.PageAt = M.Now; M.Sound(TEXT("ui_click"),3); M.Spots.Focus("Bench0"); },nullptr,true);
		TideClubLocal::Shell(P,{Mid-880+440,RowY+40},20);
	}
	if (After >= 0) M.Button(P,"Again",EPlate::Cream,{Mid+34,RowY},{396,84},TEXT("Play again"),30,Repeat,nullptr,true);
	if (!Event.On()) M.Button(P,"Islands",EPlate::Cream,{After >= 0 ? Mid+454 : Mid+34,RowY},{After >= 0 ? 396.f : Right-60,84},TEXT("Pick an island"),30,Islands_,nullptr,true);
}
