#include "TideBoard.h"

using namespace Sign;
namespace
{
	FVector2f V(Tide::Point P) { return { P.X, P.Y }; }
	FString Art(int Type, int A = 0, int B = 0, int Merge = -1)
	{
		if (Merge >= 0) return FString(TEXT("tower-")) + UTF8_TO_TCHAR(Tide::Recipes[Merge].Art);
		return FString(UTF8_TO_TCHAR(Tide::Kits[Type].Art)) + (A+B == 0 ? TEXT("-0") : FString::Printf(TEXT("-%s%d"), A>=B ? TEXT("a") : TEXT("b"), FMath::Max(A,B)));
	}
	FString RiderArt(int Type) { return FString(TEXT("enemy-")) + UTF8_TO_TCHAR(Tide::Visitors[Type].Art); }
	FLinearColor Tint(int Type)
	{
		static const FLinearColor Palette[] = { Water, Foam, Green, Mustard, Red, Teal, Orange, Mustard, Red, Purple, Purple, Orange, WaterLight, Green, Mustard };
		return Palette[Type];
	}
	void Ring(const FPainter& P, FVector2f C, float R, FLinearColor Color, float Thick)
	{
		TArray<FVector2f> Rim;
		for (int I = 0; I <= 64; ++I) Rim.Add(C + FVector2f(FMath::Cos(I*PI/32),FMath::Sin(I*PI/32))*R);
		P.Line(Rim, Color, Thick);
	}
	void Shrub(const FPainter& P, FVector2f C, int Map, float Z)
	{
		P.Circle(C + FVector2f(7,10), 29*Z, Hex(0x422701,.21f));
		if (Map == 1)
		{
			const FVector2f Limbs[][3] = { { { 0, 22 }, { 0, -8 }, { 0, -40 } }, { { 0, 0 }, { -20, -4 }, { -20, -22 } }, { { 0, -10 }, { 19, -14 }, { 19, -31 } } };
			for (const bool bRim : { true, false }) for (const auto& Limb : Limbs)
			{
				const float Thick = (&Limb == &Limbs[0] ? 21.f : 14.f) * Z + (bRim ? 7.f : 0.f);
				TArray<FVector2f> Path;
				for (const FVector2f& Corner : Limb) { Path.Add(C + Corner * Z); P.Circle(Path.Last(), Thick * .5f, bRim ? Ink : Hex(0x4F9A4A)); }
				P.Line(Path, bRim ? Ink : Hex(0x4F9A4A), Thick);
			}
			P.Line({ C + FVector2f(-4, 16) * Z, C + FVector2f(-4, -36) * Z }, Hex(0x8CCB62), 4 * Z);
			P.Circle(C + FVector2f(0, -48) * Z, 7 * Z, Hex(0xF05F8D), 3, Ink);
			return;
		}
		const auto Leaf = [Map](bool Lit) { return Map == 0 ? (Lit ? Hex(0xA5D644) : Hex(0x389659)) : (Lit ? Foam : Hex(0x3D9596)); };
		for (int I = 0; I < 7; ++I)
		{
			const float Angle = I * .898f + C.X;
			const FVector2f F(FMath::Cos(Angle)*Z,FMath::Sin(Angle)*Z), N(-F.Y,F.X);
			const FVector2f Tip = C + F*(40 + I%3*6);
			P.Shape({C, C + F*25 - N*14, Tip, C + F*22 + N*13},Leaf(false));
			P.Shape({C, C + F*23 + N*13, Tip},Leaf(true));
		}
		P.Circle(C,7*Z,Mustard,2,Ink);
	}
	const TCHAR* Titles[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard") };
}

void FTideBoard::Board(const FPainter& P) const
{
	const int I = Game.Map;
	const float T = Game.Time;
	const uint32 Sea[] = { 0x078FAE, 0xDB6946, 0x338AC9 }, Shore[] = { 0x63DCD5, 0xEB9650, 0x82C7EB };
	const uint32 Sand[] = { 0xF6D795, 0xF6C47E, 0xF1F8FA }, Lawn[] = { 0xA3CF60, 0xE29B55, 0xC3E3F0 };
	const uint32 Dirt[] = { 0xD9974D, 0xB66348, 0x799EC4 };
	P.Fill({0,0},{1920,1080},Hex(Sea[I]));
	for (int J = 0; J < 84; ++J)
	{
		const float X = FMath::Fmod(J*233.f+T*9,1510.f), Y = 14 + J*197%1066;
		P.Fill({X,Y},{32.f+J%4*13,5},Hex(0xFFFFFF,.21f),3);
	}
	for (int L = 0; L < 4; ++L)
	{
		const float D = L == 0 ? 31+4*FMath::Sin(T*2) : L == 1 ? 13 : L == 2 ? 6 : -22;
		const FLinearColor C = L==0 ? Hex(Shore[I]) : L==1 ? Foam : L==2 ? Hex(Sand[I]) : Hex(Lawn[I]);
		P.Fill({79-D,118-D},{1323+2*D,852+2*D},C,132+D);
		for (int J=0; J<9; ++J)
		{
			P.Circle({232.f + 127*J,206.f + 12*(J%2)},95+D,C);
			P.Circle({248.f + 125*J,876.f + 14*(J%2)},95+D,C);
		}
	}
	for (int J=0; J<143; ++J)
	{
		const FVector2f At(164+J*73%1174,186+J*113%712);
		P.Fill(At,{ 10.f + 6*(J%4),5 },Hex(J%3==0 ? 0xFFFFFF : 0x513519,.105f),3);
	}
	for (const FVector2f C : { FVector2f(142,189), FVector2f(216,149), FVector2f(1315,178), FVector2f(1380,707), FVector2f(123,795), FVector2f(159,887), FVector2f(245,941), FVector2f(872,943), FVector2f(1294,924) })
		if (Game.Road.From({C.X,C.Y})>86) Shrub(P,C,I,.8f+FMath::Fmod(C.X,.45f));
	TArray<FVector2f> Road;
	for (auto Node : Game.Road.Nodes) Road.Add(V(Node));
	P.Line(Road,Hex(0x784325,.42f),106);
	P.Line(Road,Hex(Sand[I]),96);
	P.Line(Road,Hex(Dirt[I]),74);
	for (float S=80; S<Game.Road.Length-60; S+=143)
	{
		const FVector2f C = V(Game.Road.At(S));
		const FVector2f F = (V(Game.Road.At(S+4))-C).GetSafeNormal(), N(-F.Y,F.X);
		P.Line({C-F*7-N*11,C+F*6,C-F*7+N*11}, Hex(0xFFFFFF,.51f),5);
	}
	const FVector2f End = Road.Last();
	P.Circle(End,69,Ink); P.Circle(End,62,Teal);
	P.Standing(TEXT("tank-3"),End-FVector2f(83,122),{166,164});
	P.Image(Game.Life > 10 ? TEXT("tank-face-calm") : TEXT("tank-face-worried"), End-FVector2f(38,50),{76,62});
	P.Bar(End+FVector2f(-59,64),{118,18},Game.Life/float(Tide::TankLife),Green);
	const bool Building = Tool >= 0 && !bSetup;
	const bool OnBoard = Cursor.X >= 64 && Cursor.X < 1430 && Cursor.Y > 116 && Cursor.Y < 969;
	const bool Preview = OnBoard && Building;
	if (Preview || Game.Valid(Selected))
	{
		const FVector2f At = Preview ? V(Cursor) : V(Game.Towers[Selected].Pos);
		const float R = Preview ? Tide::Kits[Tool].Reach : Game.Towers[Selected].Reach();
		const bool Valid = !Preview || Game.Ground(Cursor) == Tide::Site::Clear;
		P.Circle(At,R,Valid ? Hex(0x0C939B,.18f) : Hex(0xE03910,.18f));
		Ring(P,At,R,Valid ? Cream : Red,4);
	}
	for (int N=0; N<int(Game.Towers.size()); ++N)
	{
		const Tide::Structure& A = Game.Towers[N];
		const FVector2f At = V(A.Pos);
		const bool Partner = bMerge && Game.RecipeFor(Selected,N)>=0;
		if (Partner || Selected == N) P.Circle(At,49,Partner ? Mustard : Cream,4,Ink);
		P.Circle(At,39,Ink); P.Circle(At,34,Hex(0xB57B47));
		const float R = (A.Merge >= 0 ? 127.f : 112.f) + A.Kick*49;
		P.Standing(Art(A.Type,A.A,A.B,A.Merge), At-FVector2f(R*.5f,R-8), {R,R});
		if (A.A+A.B>0)
		{
			P.Fill(At+FVector2f(-32,13),{64,30},Ink,11);
			P.Text(FString::Printf(TEXT("%d / %d"),A.A,A.B),At+FVector2f(0,14),EFont::Black,20,Cream,EAlign::Center);
		}
	}
	if (Preview) P.Standing(Art(Tool), V(Cursor)-FVector2f(54,100), {108,108}, FLinearColor(1,1,1,.78f));
	if (OnBoard && bStick) Ring(P,V(Cursor),29,Cream,6);
	for (const auto& U : Game.Pack)
	{
		const float Size = (U.Boss() ? 127 : U.Type == Tide::Heavy ? 77 : U.Type == Tide::Kid ? 48 : 63) + U.Flash*38*(U.Flash>0);
		const FVector2f At = V(U.Pos) + FVector2f(0,FMath::Sin(U.Age*10)*3);
		P.Circle(At+FVector2f(1,8), Size*.38f,Hex(0x51261A,.32f));
		if (U.Wet > 0 || U.Hot > 0 || U.Held > 0) Ring(P,At,Size*.54f,U.Held>0 ? Foam : U.Hot > 0 ? Red : WaterLight,5);
		const float Lift = U.Type == Tide::Kite ? 24.f : 0.f;
		P.Image(RiderArt(U.Type),At-FVector2f(Size*.5f,Size*.61f+Lift),{Size,Size},U.Flash>0 ? FLinearColor(2,1.5f,1.3f) : FLinearColor::White, 5*FMath::Sin(U.Age*7));
		if (U.Boss() || U.Health < U.Max) P.Bar(At+FVector2f(-Size*.44f,-Size*.68f-11-Lift),{Size*.88f,U.Boss()?14.f:9.f},U.Health/U.Max,U.Slow>0 ? WaterLight : U.Boss()?Red:Green,4,false);
	}
	for (const auto& FX : Game.Effects)
	{
		const float U = 1-FX.Life/FX.Total;
		const FVector2f A = V(FX.From), B = V(FX.To);
		if (FX.What == Tide::Cue::Shot)
		{
			const FVector2f Start = A-FVector2f(0,56);
			const FVector2f To = FMath::Lerp(Start,B,FMath::Min(1.f,U*1.45f));
			const FVector2f Mid = (Start+To)*.5f+FVector2f(0,-12);
			const FLinearColor Color = Tint(FX.Type);
			P.Line({FMath::Lerp(Start,Mid,U), Mid, To}, Color,FX.Type==Tide::Zap?10:6);
			P.Circle(To,10,Color,3,Cream);
		}
		else
		{
			const float R = FX.What==Tide::Cue::Merge ? 132 : 51;
			FLinearColor C = FX.What == Tide::Cue::Leak ? Red : FX.What==Tide::Cue::Pop ? Foam : Mustard;
			C.A = 1-U;
			Ring(P,B,12+U*R,C,6);
			for (int J = 0; J < 6; ++J) P.Circle(B+FVector2f(FMath::Cos(J*1.047f),FMath::Sin(J*1.047f))*R*U,6*(1-U),C);
		}
	}
	if (Game.Surge >= 0)
	{
		const FVector2f At = V(Game.Road.At(Game.Surge));
		P.Circle(At,70,Hex(0x46DCF8,.54f),6,Foam);
		P.Image(TEXT("mini-wave"),At-FVector2f(67,67),{134,134});
	}
}

void FTideBoard::Choose(SMenuScreens& M, FPainter& P, float X)
{
	M.Backdrop(P,TEXT("overview"),true,.42f);
	P.Text(TEXT("Tower Defense"),{X+960,73},EFont::Sign,78,Mustard,EAlign::Center,6,5);
	P.Text(TEXT("Defend the tank for 12 waves. Build even while they march!"),{X+960,190},EFont::ExtraBold,32,Cream,EAlign::Center,4);
	for (int I = 0; I < Tide::Maps; ++I)
	{
		const FVector2f At(X+114+572*I,286), Size(544,387);
		const FName Id(*FString::Printf(TEXT("Island%d"),I));
		if (M.On(Id)) P.FocusRing(At,Size);
		P.Plate(Island == I ? EPlate::Mustard : EPlate::Navy,At,Size);
		const bool Yes = Unlocked(I);
		P.Fill(At+FVector2f(20,20),{504,205},I == 0 ? Hex(0x90C955) : I == 1 ? Hex(0xED9E5B) : Hex(0xA6D8EB),18);
		Tide::Trail Path; Path.Layout(I);
		TArray<FVector2f> Mini;
		for (auto Node : Path.Nodes) Mini.Add(At+FVector2f(41+Node.X*.335f,-3+Node.Y*.25f));
		P.Line(Mini,Ink,24); P.Line(Mini,Cream,17);
		P.Standing(TEXT("cannon-0"),At + FVector2f(25,47),{133,167});
		P.Standing(RiderArt(Tide::Van+I),At+FVector2f(333,53),{158,158});
		const FLinearColor C = Island == I ? Ink : Cream;
		P.Text(UTF8_TO_TCHAR(Tide::Islands[I].Name),At+FVector2f(272,229),EFont::Sign,40,C,EAlign::Center);
		P.Wrapped(Yes ? FString(UTF8_TO_TCHAR(Tide::Islands[I].Line)) : TEXT("Win on the previous island first."),At+FVector2f(24,286),496,EFont::Bold,24,C,1.1f,EAlign::Center);
		for (int K = 0; K < 3; ++K) P.Star(At+FVector2f(229+K*43,354),16,K < Best[I][Level] ? Cream : Ink);
		M.Add(Id,At,Size,[this,I,&M,Yes,Id] { if (Yes) { Island = I; M.Spots.Focus("StartTide"); } else M.Shake(Id); },true);
	}
	for (int D = 0; D < Tide::Levels; ++D)
		M.Button(P,FName(*FString::Printf(TEXT("Level%d"),D)),D==Level?EPlate::Teal:EPlate::Cream,{X+404+D*377,738},{354,88},Titles[D],35,[this,D] { Level = D; },nullptr,true);
	M.Button(P,"StartTide",EPlate::Mustard,{X+674,889},{572,111},TEXT("Defend the tank"),42,[this,&M] { Begin(Island,Level); M.Sound(TEXT("ui_click"),3); },nullptr,true);
	M.Button(P,"Back",EPlate::Cream,{X+33,28},{200,71},TEXT("Back"),30,[this,&M] { Back(M); },nullptr,true);
}

void FTideBoard::Panel(SMenuScreens& M, FPainter& P, float X)
{
	const float Left = X+1484;
	P.Plate(EPlate::Navy,{Left,14},{419,1052});
	if (Game.Valid(Selected))
	{
		const auto& A = Game.Towers[Selected];
		const auto& K = Tide::Kits[A.Type];
		M.Button(P,"Clear",EPlate::Cream,{Left+22,36},{375,68},TEXT("All towers"),31,[this] { Selected = -1; bMerge = false; },nullptr,true);
		P.Standing(Art(A.Type,A.A,A.B,A.Merge),{Left+90,123},{239,202});
		const FString Name = A.Merge < 0 ? FString(UTF8_TO_TCHAR(K.Name)) : FString(UTF8_TO_TCHAR(Tide::Recipes[A.Merge].Name));
		P.Text(Name,{Left+210,342},EFont::Sign,Name.Len()>15?24:34,Mustard,EAlign::Center);
		P.Wrapped(A.Merge<0 ? FString(UTF8_TO_TCHAR(K.Hint)) : TEXT("Both towers fire. A big splash every 6 seconds."),{Left+31,398},356,EFont::Bold,25,Cream,1.13f,EAlign::Center);
		for (int Path=0; Path<2; ++Path)
		{
			const int Now = Path ? A.B : A.A, Cost = A.Price(Path);
			const FVector2f Pos(Left+23,509+Path*153), Size(373,135);
			const FName Id(Path ? "BuyB" : "BuyA");
			const bool Can = Cost && Game.Coins >= Cost;
			if (M.On(Id)) P.FocusRing(Pos,Size);
			P.Plate(Can?EPlate::Mustard:EPlate::Teal,Pos,Size);
			const FLinearColor C = Can ? Ink : Cream;
			P.Text(FString::Printf(TEXT("%s  %d/6"),UTF8_TO_TCHAR((Path?K.Right:K.Left)),Now),Pos+FVector2f(21,12),EFont::Sign,26,C);
			P.Text(Path ? TEXT("Harder hits") : TEXT("Range + speed"),Pos+FVector2f(21,51),EFont::Bold,23,C);
			P.Text(Cost?FString::Printf(TEXT("%d XP"),Cost):FString(TEXT("Max")),Pos+FVector2f(352,76),EFont::Black,32,C,EAlign::Right);
			P.Key({Path?TEXT("2"):TEXT("1"),Path?TEXT("Y"):TEXT("X")},Pos+FVector2f(24,83),.83f);
			M.Add(Id,Pos,Size,[this,&M,Path] { Buy(M,Path); },true);
		}
		M.Button(P,"Fuse",bMerge?EPlate::Mustard:EPlate::Teal,{Left+23,830},{373,83},bMerge?TEXT("Cancel merge"):TEXT("Merge   60 XP"),30,[this] { Merge(); },nullptr,true);
		M.Button(P,"Sell",EPlate::Red,{Left+23,939},{373,86},FString::Printf(TEXT("Sell   +%d XP"),A.Paid*3/4),30,[this] { Sell(); },nullptr,true);
		return;
	}
	P.Text(TEXT("Towers"),{Left+210,39},EFont::Sign,45,Mustard,EAlign::Center);
	for (int J=0; J<8; ++J)
	{
		const int Type = Page*8 + J;
		if (Type >= Tide::Kinds) break;
		const auto& K = Tide::Kits[Type];
		const FVector2f Pos(Left+21+J%2*195,125+J/2*196), Size(181,182);
		const FName Id(*FString::Printf(TEXT("TideKit%d"),Type));
		const bool Can = Game.Coins >= K.Cost;
		if (M.On(Id)) P.FocusRing(Pos,Size);
		P.Plate(Tool==Type ? EPlate::Mustard : Can ? EPlate::Cream : EPlate::Off,Pos,Size);
		P.Standing(Art(Type),Pos+FVector2f(23,8),{135,101});
		const FLinearColor C = Can ? Ink : Cream;
		P.Text(UTF8_TO_TCHAR(K.Name),Pos+FVector2f(90,111),EFont::Sign,21,C,EAlign::Center);
		P.Text(FString::Printf(TEXT("%d XP"),K.Cost),Pos+FVector2f(90,138),EFont::Black,25,C,EAlign::Center);
		M.Add(Id,Pos,Size,[this,Type] { Pick(Type); },true);
	}
	M.Button(P,"More",EPlate::Teal,{Left+23,935},{373,86},Page?TEXT("<   First towers"):TEXT("More towers   >"),29,[this] { Page = 1-Page; Tool = -1; },nullptr,true);
}

void FTideBoard::Paint(SMenuScreens& M, FPainter& P)
{
	const float X = (M.W-1920)*.5f;
	if (bSetup) { Choose(M,P,X); return; }
	P.Fill({0,0},{M.W,M.H},Navy);
	const FPainter Scene = P.Group({X,0},{1920,1080});
	Board(Scene);
	P.Layer = Scene.Layer;
	const bool Over = Game.Finished();
	if (!Over) M.Add("Island",{X+35,113},{1410,848},[this,&M] { PointAt(M); Place(M); },true);
	const auto Bar = [this,&M,&P,X,Over](FName Id, float Start, float Width, EPlate Kind, const FString& Words, TFunction<void()> Act)
	{
		if (!Over) M.Button(P,Id,Kind,{X+Start,19},{Width,78},Words,32,MoveTemp(Act),nullptr,true);
	};
	Bar("LeaveTide",26,158,EPlate::Cream,TEXT("Back"),[this,&M] { Selected=Tool=-1; bMerge=false; Back(M); });
	P.Plate(EPlate::Navy,{X+205,19},{447,78});
	P.Text(FString::Printf(TEXT("%d / 20"),Game.Life),{X+236,35},EFont::Black,34,Game.Life<6?Red:Cream);
	P.Text(FString::Printf(TEXT("%d XP"),Game.Coins),{X+620,33},EFont::Black,38,Mustard,EAlign::Right);
	Bar("Fast",671,125,EPlate::Navy,FString::Printf(TEXT("%dx"),Speed),[this] { Speed=Speed%3+1; });
	Bar("Auto",814,197,bAuto?EPlate::Teal:EPlate::Navy,bAuto?TEXT("Auto on"):TEXT("Auto off"),[this] { bAuto=!bAuto; });
	const bool Ready = Game.State == Tide::Phase::Ready;
	const FString Go = Ready ? FString::Printf(TEXT("Start wave %d"),Game.Wave+1) : bPaused ? FString(TEXT("Resume")) : FString::Printf(TEXT("Pause   %d / 12"),Game.Wave);
	Bar("Send",1030,419,EPlate::Mustard,Go,[this] { Launch(); });
	P.Plate(EPlate::Navy,{X+25,973},{1018,88});
	const auto& Set = Game.Next();
	const int Show = Set.Boss>=0 ? Set.Boss : Set.Lead;
	P.Image(RiderArt(Show),{X+38,973},{85,85});
	const FString Words = Toast > 0 ? Message : Tool >= 0 ? FString(TEXT("Place ")) + UTF8_TO_TCHAR(Tide::Kits[Tool].Name) + TEXT(" beside the path") :
		FString::Printf(TEXT("%s   %s"),Ready?TEXT("Next up"):TEXT("Wave"),UTF8_TO_TCHAR(Set.Name));
	P.Text(Words,{X+138,980},EFont::Sign,Words.Len()>42?23:28,Mustard);
	P.Text(P.bPad ? TEXT("LB RB  Tower    A  Place    X Y  Upgrade    Menu  Wave    RT  Backwash") : TEXT("Q E  Tower     Click  Place     1 2  Upgrade     Space  Wave     F  Backwash"),{X+138,1022},EFont::ExtraBold,20,Cream);
	if (!Over)
	{
		M.Button(P,"Horn",Game.Charge>=30?EPlate::Mustard:EPlate::Teal,{X+1060,973},{389,88},Game.Charge>=30?TEXT("Backwash!"):FString::Printf(TEXT("Backwash  %d/30"),Game.Charge),29,[this] { if (!Game.Ring()) Tell(TEXT("Pop 30 riders, then send the sea back!")); },nullptr,true);
		Panel(M,P,X);
		return;
	}
	P.Fill({0,0},{M.W,M.H},Hex(0x07192B,.66f));
	P.Plate(EPlate::Rivets,{X+439,239},{1042,594});
	const bool Won = Game.State == Tide::Phase::Won;
	P.Text(Won?TEXT("Tank you very much!"):TEXT("The tank went surfing!"),{X+960,286},EFont::Sign,58,Mustard,EAlign::Center);
	P.Text(FString::Printf(TEXT("Wave %d of 12     %d wipeouts     %d lives left"),Game.Wave,Game.Popped,Game.Life),{X+960,401},EFont::ExtraBold,31,Cream,EAlign::Center);
	if (Won)
	{
		for (int I=0; I<3; ++I) P.Star({X+840+I*120,535},47,I<Best[Island][Level]?Mustard:Ink);
		P.Text(!bSaved ? TEXT("Could not save stars") : Island+1<Tide::Maps?TEXT("The next island is open!"):TEXT("The whole coast is safe!"),{X+960,598},EFont::Bold,29,Cream,EAlign::Center);
	}
	else P.Text(TEXT("Try a water cannon just before a lightning tower."),{X+960,533},EFont::Bold,30,Cream,EAlign::Center);
	M.Button(P,"Again",EPlate::Mustard,{X+505,696},{438,90},TEXT("Play again"),36,[this] { Begin(Island,Level); },nullptr,true);
	M.Button(P,"Islands",EPlate::Teal,{X+977,696},{438,90},TEXT("Pick an island"),34,[this,&M] { bSetup = true; M.Spots.Focus("StartTide"); },nullptr,true);
}
