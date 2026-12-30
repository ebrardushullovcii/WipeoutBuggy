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
	void Shrub(const FPainter& P, FVector2f C, Tide::Plant Kind, float Z)
	{
		P.Circle(C + FVector2f(7,10), 29*Z, Hex(0x422701,.21f));
		if (Kind == Tide::Plant::Cactus)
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
		const auto Leaf = [Kind](bool Lit) { return Kind == Tide::Plant::Palm ? (Lit ? Hex(0xA5D644) : Hex(0x389659)) : (Lit ? Foam : Hex(0x3D9596)); };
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
	/** One shot on its way, U from 0 to 1. Every tower throws something of its own. */
	void Shot(const FPainter& P, int Type, FVector2f From, FVector2f To, float U, float Time)
	{
		const FLinearColor Color = Tint(Type);
		const FVector2f Way = To-From, Ahead = Way.GetSafeNormal(), Side(-Ahead.Y,Ahead.X);
		const float Go = FMath::Min(1.f,U*1.6f), End = FMath::Max(0.f,(U-.5f)*2);
		const auto Arc = [&](float T, float High) { return FMath::Lerp(From,To,T)-FVector2f(0,High*4*T*(1-T)); };
		const auto Splash = [&](FLinearColor C, float R) { C.A = .8f*(1-End); if (End > 0) for (int J = 0; J < 7; ++J) P.Circle(To+FVector2f(FMath::Cos(J*.9f),FMath::Sin(J*.9f)*.7f)*R*End,9*(1-End),C); };
		switch (Type)
		{
		case Tide::Cannon:
			for (int J = 0; J < 9; ++J) { const float T = Go-J*.055f; if (T > 0 && T < 1) P.Circle(Arc(T,38),11-J*.9f,J%3 ? Water : Foam); }
			Splash(WaterLight,58); break;
		case Tide::Ice:
			for (int J = 0; J < 7; ++J) { const float T = Go*(1-J*.09f); FLinearColor C = J%2 ? Foam : Hex(0xFFFFFF); C.A = .75f*(1-U*.7f); P.Circle(FMath::Lerp(From,To,T)+Side*FMath::Sin(J*2.3f)*22*T,8+16*T,C); }
			break;
		case Tide::Fan:
			for (int J = -1; J <= 1; ++J)
			{
				TArray<FVector2f> Gust;
				for (int K = 0; K <= 8; ++K) { const float T = FMath::Clamp(Go-.4f+K*.05f,0.f,1.f); Gust.Add(FMath::Lerp(From,To,T)+Side*(J*20.f+7*FMath::Sin(K*1.1f+Time*20))); }
				P.Line(Gust,Hex(0xE9FFF0,.85f*(1-U)),6);
			}
			break;
		case Tide::Zap:
		{
			TArray<FVector2f> Bolt;
			const int Kinks = 7, Seed = int(U*7)*13;
			for (int K = 0; K <= Kinks; ++K) Bolt.Add(FMath::Lerp(From,To,float(K)/Kinks)+Side*(K%Kinks ? float((K*37+Seed*29)%41-20) : 0.f));
			P.Line(Bolt,Purple.CopyWithNewOpacity(1-U*.6f),13); P.Line(Bolt,Hex(0xFFF6A8,1-U*.4f),5);
			P.Circle(To,20*(1-U),Hex(0xFFF6A8,.7f)); break;
		}
		case Tide::Whirlpool:
			for (int Arm = 0; Arm < 3; ++Arm)
			{
				TArray<FVector2f> Curl;
				for (int K = 0; K <= 9; ++K) { const float Turn = Arm*2.094f+K*.36f-U*9, R = (8+K*7)*(1-U*.5f); Curl.Add(To+FVector2f(FMath::Cos(Turn)*R,FMath::Sin(Turn)*R*.72f)); }
				P.Line(Curl,Arm ? WaterLight.CopyWithNewOpacity(1-U) : Foam.CopyWithNewOpacity(1-U),8);
			}
			break;
		case Tide::Light:
			P.Shape({ From-Side*7, From+Side*7, To+Side*36, To-Side*36 },Hex(0xFFE36E,.5f*(1-U))); P.Circle(To,38,Hex(0xFFB02E,.55f*(1-U))); break;
		case Tide::Guard: { const FVector2f C = Arc(Go,60); P.Circle(C,19,Red,3,Ink); P.Circle(C,8,Cream,3,Ink); Splash(Foam,44); break; }
		case Tide::Decoy: case Tide::Shirt: case Tide::Signpost:
		{
			const FPainter G = P.Group(Arc(Go,70)-FVector2f(24,24),{48,48},1,U*540);
			if (Type == Tide::Decoy) { G.Fill({4,12},{40,30},Ink,9); G.Fill({7,15},{34,24},Red,7); G.Fill({15,3},{18,12},Ink,6); G.Fill({20,24},{8,8},Mustard,3); }
			else if (Type == Tide::Shirt) { G.Shape({{0,14},{14,4},{34,4},{48,14},{40,24},{8,24}},Ink); G.Fill({11,6},{26,38},Ink,4); G.Fill({14,9},{20,32},WaterLight,3); G.Shape({{4,14},{14,8},{34,8},{44,14},{39,20},{9,20}},WaterLight); }
			else { G.Shape({{0,12},{34,12},{48,24},{34,36},{0,36}},Ink); G.Shape({{4,16},{32,16},{42,24},{32,32},{4,32}},Green); }
			Splash(Cream,40); break;
		}
		case Tide::Urchin:
			for (int J = -2; J <= 2; ++J) { const FVector2f D = (To+Side*J*15-From)*Go+From; P.Line({ D-Ahead*22, D },Ink,8); P.Line({ D-Ahead*20, D },Purple,4); }
			break;
		case Tide::Crab: { const float Snap = FMath::Abs(FMath::Sin(U*9))*22+6; for (const float J : { -1.f, 1.f }) { P.Line({ To-Ahead*46, To-Ahead*20+Side*J*(Snap+12), To+Ahead*12+Side*J*Snap*.4f },Ink,17); P.Line({ To-Ahead*46, To-Ahead*20+Side*J*(Snap+12), To+Ahead*12+Side*J*Snap*.4f },Orange,10); } break; }
		case Tide::Ramp: P.Star(To-FVector2f(0,20*U),34*(1-U*.6f),Mustard,U*160); Ring(P,To,18+40*U,Cream.CopyWithNewOpacity(1-U),6); break;
		default: P.Line({ From, FMath::Lerp(From,To,Go) },Color,6); P.Circle(FMath::Lerp(From,To,Go),10,Color,3,Cream);
		}
	}
	/** One line that never runs out of its box. */
	void Fitted(const FPainter& P, const FString& Words, FVector2f At, float Width, EFont Face, float Px, FLinearColor Color, EAlign Align = EAlign::Center)
	{
		const float Fits = FMath::Min(1.f, Width / FMath::Max(Measure(Words, Font(Face, Px)).X, 1.f));
		P.Text(Words, At + FVector2f(0, Px * (1 - Fits) * .6f), Face, Px * Fits, Color, Align);
	}
	/** The ground of an island's roads. Discs in the bends close what thick lines leave open there. */
	void Ways(const FPainter& P, const std::vector<Tide::Trail>& Roads, float Thick, TFunctionRef<FLinearColor(int)> Color, float Scale = 1, FVector2f Move = FVector2f::ZeroVector)
	{
		for (int N = 0; N < int(Roads.size()); ++N)
		{
			const Tide::Trail& R = Roads[N];
			TArray<FVector2f> Line;
			for (auto Node : R.Nodes) Line.Add(Move + V(Node) * Scale);
			for (int I = 1; I + 1 < Line.Num(); I += 2)
			{
				const FVector2f A = (Line[I] - Line[I-1]).GetSafeNormal(), B = (Line[I+1] - Line[I]).GetSafeNormal();
				if (FVector2f::DotProduct(A, B) < .9995f) P.Circle(Line[I], Thick * .5f, Color(N));
			}
			P.Line(Line, Color(N), Thick);
		}
	}
	/** An island's land, wider by Grow on every side. */
	void Ground(const FPainter& P, const Tide::Island& Isle, float Grow, FLinearColor Color, float Scale = 1, FVector2f Move = FVector2f::ZeroVector)
	{
		if (Isle.Land.empty()) P.Fill(Move+FVector2f(79-Grow,118-Grow)*Scale,FVector2f(1323+2*Grow,852+2*Grow)*Scale,Color,(132+Grow)*Scale);
		for (const Tide::Strip& S : Isle.Land)
		{
			const float R = (S.Radius+Grow)*Scale;
			P.Circle(Move+V(S.A)*Scale,R,Color); P.Circle(Move+V(S.B)*Scale,R,Color);
			if (Tide::Distance(S.A,S.B) > 1) P.Line({ Move+V(S.A)*Scale, Move+V(S.B)*Scale },Color,2*R);
		}
	}
	const TCHAR* Tiers[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Expert") };
	const TCHAR* Titles[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard") };
}

void FTideBoard::Board(const FPainter& P) const
{
	const Tide::Island& Isle = Tide::Islands[Game.Map];
	const Tide::Look& Look = Isle.Paint;
	const float T = Game.Time;
	P.Fill({0,0},{1920,1080},Hex(Look.Sea));
	for (int J = 0; J < 84; ++J)
	{
		const float X = FMath::Fmod(J*233.f+T*9,1510.f), Y = 14 + J*197%1066;
		P.Fill({X,Y},{32.f+J%4*13,5},Hex(0xFFFFFF,.21f),3);
	}
	for (int L = 0; L < 4; ++L)
	{
		const float D = L == 0 ? 31+4*FMath::Sin(T*2) : L == 1 ? 13 : L == 2 ? 6 : -22;
		const FLinearColor C = L==0 ? Hex(Look.Shore) : L==1 ? Foam : L==2 ? Hex(Look.Sand) : Hex(Look.Lawn);
		Ground(P,Isle,D,C);
	}
	for (int J=0; J<143; ++J)
	{
		const FVector2f At(164+J*73%1174,186+J*113%712);
		if (Tide::Inland(Game.Map,{At.X,At.Y}) > 40) P.Fill(At,{ 10.f + 6*(J%4),5 },Hex(J%3==0 ? 0xFFFFFF : 0x513519,.105f),3);
	}
	// Pools that touch are one lake: first every shore, then all the water.
	for (int L = 0; L < 3; ++L)
		for (const Tide::Pool& W : Isle.Pools) P.Circle(V(W.At), W.Radius + (L==0 ? 13.f : L==1 ? 3+2*FMath::Sin(T*2) : -7.f), L==0 ? Hex(Look.Sand) : L==1 ? Foam : Hex(Look.Shore));
	for (const Tide::Pool& W : Isle.Pools)
		for (int J = 0; J < 3; ++J) P.Fill(V(W.At)+FVector2f(-.5f+.2f*J,-.45f+.38f*J)*W.Radius+FVector2f(6*FMath::Sin(T+J),0),{W.Radius*.42f,5},Hex(0xFFFFFF,.45f),3);
	// With a tide, only one road is dry. The sea stands on the others.
	const int Dry = Game.Dry();
	const auto Wet = [Dry](int N) { return Dry >= 0 && N != Dry; };
	Ways(P,Game.Roads,108,[&](int) { return FMath::Lerp(Hex(Look.Lawn),Hex(0x5A3216),.42f); });
	Ways(P,Game.Roads,96,[&](int) { return Hex(Look.Sand); });
	if (Dry >= 0) for (int N = 0; N < int(Game.Roads.size()); ++N) if (Wet(N)) Ways(P,{ Game.Roads[N] },78,[&](int) { return Hex(Look.Shore); });
	Ways(P,Dry < 0 ? Game.Roads : std::vector<Tide::Trail>{ Game.Roads[Dry] },74,[&](int) { return Hex(Look.Dirt); });
	for (int N = 0; N < int(Game.Roads.size()); ++N) for (float S=80; S<Game.Roads[N].Length-60; S+=143)
	{
		const Tide::Trail& R = Game.Roads[N];
		const FVector2f C = V(R.At(S));
		if (Wet(N)) { P.Fill(C+FVector2f(-22+8*FMath::Sin(T*1.4f+S),-3),{44,6},Hex(0xFFFFFF,.5f),3); continue; }
		const FVector2f F = (V(R.At(S+4))-C).GetSafeNormal(), M(-F.Y,F.X);
		P.Line({C-F*7-M*11,C+F*6,C-F*7+M*11}, Hex(0xFFFFFF,.51f),5);
	}
	// Plants stand along the rim, where nobody can build.
	for (const FVector2f& C : Plants) Shrub(P,C,Look.Grows,.72f+FMath::Fmod(C.X,.4f));
	const FVector2f End = V(Game.Road.Nodes.back());
	P.Circle(End,69,Ink); P.Circle(End,62,Teal);
	P.Standing(TEXT("tank-3"),End-FVector2f(83,122),{166,164});
	P.Image(Game.Life*2 > Game.Full ? TEXT("tank-face-calm") : TEXT("tank-face-worried"), End-FVector2f(38,50),{76,62});
	P.Bar(End+FVector2f(-59,64),{118,18},Game.Life/float(Game.Full),Green);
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
		const float Size = Tide::Width(U.Type) + U.Flash*38*(U.Flash>0);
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
		if (FX.What == Tide::Cue::Shot) { Shot(P,FX.Type,A-FVector2f(0,56),B,U,T); continue; }
		if (FX.What == Tide::Cue::Pop)
		{
			// Off they go, head over heels.
			const float Size = Tide::Width(FX.Type)*(1-U*.55f), Way = FX.Type%2 ? 1.f : -1.f;
			const FVector2f C = B+FVector2f(Way*70*U,-150*U+130*U*U);
			for (int J = 0; J < 6; ++J) P.Circle(B+FVector2f(FMath::Cos(J*1.047f),FMath::Sin(J*1.047f))*(14+46*U),13*(1-U),Hex(0xFFFFFF,.75f*(1-U)));
			P.Image(RiderArt(FX.Type),C-FVector2f(Size,Size)*.5f,{Size,Size},FLinearColor(1,1,1,1-U*U),Way*420*U);
			P.Text(FString::Printf(TEXT("+%d"),Tide::Visitors[FX.Type].Bounty),B-FVector2f(0,46+44*U),EFont::Black,27,Mustard.CopyWithNewOpacity(1-U*U),EAlign::Center,3);
			continue;
		}
		if (FX.What == Tide::Cue::Leak)
		{
			P.Text(FString::Printf(TEXT("-%d"),Tide::Visitors[FX.Type].Leak),B-FVector2f(0,70+40*U),EFont::Black,44,Red.CopyWithNewOpacity(1-U),EAlign::Center,4);
			for (int J = 0; J < 9; ++J) P.Circle(B+FVector2f(FMath::Cos(J*.698f)*90*U,FMath::Sin(J*.698f)*60*U+90*U*U-40*U),11*(1-U),Foam);
		}
		const float R = FX.What==Tide::Cue::Merge ? 132 : 51;
		FLinearColor C = FX.What == Tide::Cue::Leak ? Red : Mustard;
		C.A = 1-U;
		Ring(P,B,12+U*R,C,6);
		for (int J = 0; J < 6; ++J)
		{
			const FVector2f Dot = B+FVector2f(FMath::Cos(J*1.047f+U),FMath::Sin(J*1.047f+U))*R*U;
			if (FX.What == Tide::Cue::Merge) P.Star(Dot,17*(1-U),C,U*200); else P.Circle(Dot,6*(1-U),C);
		}
	}
	if (Game.Surge >= 0)
	{
		for (const Tide::Trail& R : Game.Roads) if (Game.Surge <= R.Length)
		{
			const FVector2f At = V(R.At(Game.Surge));
			P.Circle(At,70,Hex(0x46DCF8,.54f),6,Foam);
			P.Image(TEXT("mini-wave"),At-FVector2f(67,67),{134,134});
		}
	}
}

void FTideBoard::Choose(SMenuScreens& M, FPainter& P, float X)
{
	M.Backdrop(P,TEXT("overview"),true,.42f);
	P.Text(TEXT("Tower Defense"),{X+960,24},EFont::Sign,72,Mustard,EAlign::Center,6,5);
	const int Won = Wins(), Pages = (Tide::Maps + PerPage - 1) / PerPage;
	static const uint32 Badge[] = { 0x6CC24A, 0x2B86DC, 0xF24A22, 0x9B6BEB };
	for (int K = 0; K < PerPage; ++K)
	{
		const int I = Shelf*PerPage + K;
		if (I >= Tide::Maps) break;
		const Tide::Island& Isle = Tide::Islands[I];
		const FVector2f At(X+114+572*(K%3),150+290*(K/3)), Size(544,262);
		const FName Id(*FString::Printf(TEXT("Island%d"),I));
		const bool Yes = Unlocked(I), Picked = Island == I;
		if (M.On(Id)) P.FocusRing(At,Size);
		P.Plate(Picked ? EPlate::Mustard : EPlate::Navy,At,Size);
		const FVector2f Map = At+FVector2f(18,18), Wide(318,226);
		P.Fill(Map,Wide,Hex(Isle.Paint.Sea),16);
		std::vector<Tide::Trail> Roads(Isle.Roads.size());
		for (int R = 0; R < int(Roads.size()); ++R) Roads[R].Layout(I,R);
		const float Z = .215f;
		const FVector2f Move = Map+FVector2f(7,41-.215f*177);
		Ground(P,Isle,6,Hex(Isle.Paint.Sand),Z,Move); Ground(P,Isle,-22,Hex(Isle.Paint.Lawn),Z,Move);
		for (const Tide::Pool& W : Isle.Pools) P.Circle(Move+V(W.At)*Z,W.Radius*Z,Hex(Isle.Paint.Shore));
		Ways(P,Roads,18,[](int) { return Ink; },Z,Move);
		Ways(P,Roads,12,[&](int) { return Hex(Isle.Paint.Sand); },Z,Move);
		P.Circle(Move+V(Roads[0].Nodes.back())*Z,13,Teal,3,Ink);
		const FLinearColor C = Picked ? Ink : Cream;
		const float Right = At.X+440;
		TArray<FString> Words;
		FString(UTF8_TO_TCHAR(Isle.Name)).ParseIntoArray(Words,TEXT(" "));
		for (int W = 0; W < Words.Num(); ++W) Fitted(P,Words[W],{Right,At.Y+(Words.Num() > 1 ? 26.f : 44.f)+W*34},176,EFont::Sign,30,C);
		P.Fill({Right-70,At.Y+116},{140,36},Hex(Badge[int(Isle.Hardness)]),18);
		P.Text(Tiers[int(Isle.Hardness)],{Right,At.Y+118},EFont::ExtraBold,24,Ink,EAlign::Center);
		if (Yes) for (int S = 0; S < 3; ++S) P.Star({Right-46+S*46,At.Y+202},18,S < Best[I][Level] ? (Picked ? Cream : Mustard) : Hex(0x0E1B28,.75f));
		else
		{
			P.Fill(Map,Wide,Hex(0x0E1B28,.6f),16);
			M.Lock(P,Map+Wide*.5f,52);
			P.Wrapped(FString::Printf(TEXT("Win on %d more"),Isle.Opens-Won),{At.X+346,At.Y+166},188,EFont::Bold,24,C,1.1f,EAlign::Center);
		}
		M.Add(Id,At,Size,[this,I,&M,Yes,Id] { if (Yes) { Island = I; M.Sound(TEXT("ui_click"),3); } else M.Shake(Id); },true);
	}
	for (int Way = -1; Way <= 1; Way += 2)
	{
		const int To = Shelf + Way;
		if (To < 0 || To >= Pages) continue;
		M.Button(P,Way<0?"ShelfBack":"ShelfNext",EPlate::Teal,{Way<0?X+22:X+1824,384},{74,84},Way<0?TEXT("<"):TEXT(">"),40,[this,To] { Shelf = To; },nullptr,true);
	}
	const FString Line = FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name)) + TEXT(":  ") + UTF8_TO_TCHAR(Tide::Islands[Island].Line);
	P.Text(Line,{X+960,732},EFont::ExtraBold,31,Cream,EAlign::Center,4);
	for (int D = 0; D < Tide::Levels; ++D)
	{
		const FVector2f At(X+404+D*377,790), Size(354,96);
		const FName Id(*FString::Printf(TEXT("Level%d"),D));
		if (M.On(Id)) P.FocusRing(At,Size);
		P.Plate(D==Level?EPlate::Teal:EPlate::Cream,At,Size);
		const FLinearColor C = D==Level ? Cream : Ink;
		P.Text(Titles[D],At+FVector2f(177,8),EFont::Sign,33,C,EAlign::Center);
		P.Text(FString::Printf(TEXT("%d waves, %d lives"),Tide::Grades[D].Waves,Tide::Grades[D].Lives),At+FVector2f(177,54),EFont::ExtraBold,24,C,EAlign::Center);
		M.Add(Id,At,Size,[this,D,&M] { Level = D; M.Sound(TEXT("ui_click"),3); },true);
	}
	M.Button(P,"StartTide",EPlate::Mustard,{X+674,921},{572,111},TEXT("Defend the tank"),42,[this,&M] { Begin(Island,Level); M.Sound(TEXT("ui_click"),3); },nullptr,true);
	if (Farthest[Island][Level] > 0) P.Text(FString::Printf(TEXT("Farthest: wave %d"),Farthest[Island][Level]),{X+1290,958},EFont::ExtraBold,28,Cream,EAlign::Left,4);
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
		Fitted(P,Name,{Left+210,342},360,EFont::Sign,34,Mustard);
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
		Fitted(P,UTF8_TO_TCHAR(K.Name),Pos+FVector2f(90,111),156,EFont::Sign,21,C);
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
	P.Image(TEXT("tank-face-calm"),{X+222,28},{72,58});
	P.Text(FString::FromInt(Game.Life),{X+304,31},EFont::Black,41,Game.Life*4<=Game.Full?Red:Cream);
	P.Text(FString::Printf(TEXT("%s XP"),*Number(Game.Coins)),{X+626,31},EFont::Black,41,Mustard,EAlign::Right);
	Bar("Fast",671,125,EPlate::Navy,FString::Printf(TEXT("%dx"),Speed),[this] { Speed=Speed%3+1; });
	Bar("Auto",814,197,bAuto?EPlate::Teal:EPlate::Navy,bAuto?TEXT("Auto on"):TEXT("Auto off"),[this] { bAuto=!bAuto; });
	const bool Ready = Game.State == Tide::Phase::Ready;
	const FString Go = Ready ? FString::Printf(TEXT("Start wave %d"),Game.Wave+1) : bPaused ? FString(TEXT("Resume")) : Game.Endless ? FString::Printf(TEXT("Pause   wave %d"),Game.Wave) : FString::Printf(TEXT("Pause   %d / %d"),Game.Wave,Game.Last());
	Bar("Send",1030,419,EPlate::Mustard,Go,[this,&M] { Launch(M); });
	P.Plate(EPlate::Navy,{X+25,973},{1018,88});
	const auto& Set = Game.Next();
	const FString Words = Toast > 0 ? Message : Tool >= 0 ? FString(TEXT("Place ")) + UTF8_TO_TCHAR(Tide::Kits[Tool].Name) :
		FString::Printf(TEXT("%s%s"),Ready?TEXT("Next: "):TEXT(""),UTF8_TO_TCHAR(Set.Name));
	const float Coming = FMath::Min(int(Set.Coming.size()),5)*118.f;
	Fitted(P,Words,{X+48,983},936-Coming,EFont::Sign,30,Mustard,EAlign::Left);
	const TCHAR* Help = Tool >= 0 ? (bTouch ? TEXT("Tap open ground beside the path") : TEXT("Click open ground beside the path")) : Game.Dry() >= 0 && Ready ? TEXT("The sea leaves this road dry for the next wave") :
		bTouch ? TEXT("Tap a tower to upgrade it") : P.bPad ? TEXT("LB RB Tower   A Place   X Y Upgrade   Menu Wave") : TEXT("Q E Tower   1 2 Upgrade   Space Wave   F Backwash");
	Fitted(P,Help,{X+48,1024},936-Coming,EFont::ExtraBold,23,Cream,EAlign::Left);
	for (int I = 0; I < int(Set.Coming.size()) && I < 5; ++I)
	{
		const FVector2f At(X+1030-Coming+I*118,982);
		P.Image(RiderArt(Set.Coming[I].Type),At,{68,68});
		P.Text(FString::Printf(TEXT("%d"),Set.Coming[I].Count),At+FVector2f(66,24),EFont::Black,29,Cream);
	}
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
	P.Text(FString::Printf(TEXT("Wave %d     %s wipeouts     %d lives left"),Game.Wave,*Number(Game.Popped),Game.Life),{X+960,401},EFont::ExtraBold,31,Cream,EAlign::Center);
	if (Won)
	{
		for (int I=0; I<3; ++I) P.Star({X+840+I*120,500},42,I<Best[Island][Level]?Mustard:Ink);
		P.Text(!bSaved ? TEXT("Could not save stars") : bOpened?TEXT("New islands are open!"):TEXT("This beach is safe. For now."),{X+960,566},EFont::Bold,29,Cream,EAlign::Center);
	}
	else P.Text(TEXT("Try a water cannon just before a lightning tower."),{X+960,533},EFont::Bold,30,Cream,EAlign::Center);
	if (Won) M.Button(P,"Endless",EPlate::Cream,{X+505,612},{910,76},TEXT("Keep going, for as long as it holds"),30,[this,&M] { GoOn(M); },nullptr,true);
	M.Button(P,"Again",EPlate::Mustard,{X+505,714},{438,90},TEXT("Play again"),36,[this] { Begin(Island,Level); },nullptr,true);
	M.Button(P,"Islands",EPlate::Teal,{X+977,714},{438,90},TEXT("Pick an island"),34,[this,&M] { bSetup = true; M.Spots.Focus("StartTide"); },nullptr,true);
}
