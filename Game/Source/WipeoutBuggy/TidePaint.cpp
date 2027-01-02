#include "TideArt.h"
#include "GameSettings.h"
#include "TowerSigns.h"

using namespace Sign;
using namespace TideArt;
namespace
{
	/** The board lies flat, or it is seen through the camera of the browser version. */
	FVector2f V(Tide::Point P) { return FTideBoard::bThrough && FTideBoard::Eye ? FTideBoard::Eye->Spot(P) : FVector2f(P.X, P.Y); }
	FLinearColor Tint(int Type)
	{
		static const FLinearColor Palette[] = { Water, Foam, Green, Mustard, Red, Teal, Orange, Mustard, Red, Purple, Purple, Orange, WaterLight, Green, Mustard, Red };
		return Palette[FMath::Clamp(Type,0,int(Tide::Kinds))];
	}
	void Ring(const FPainter& P, FVector2f C, float R, FLinearColor Color, float Thick)
	{
		TArray<FVector2f> Rim;
		for (int I = 0; I <= 64; ++I) Rim.Add(C + FVector2f(FMath::Cos(I*PI/32),FMath::Sin(I*PI/32))*R);
		P.Line(Rim, Color, Thick);
	}
	/** One half of a striped swim ring around somebody's waist: the far half goes behind them, the near one in front. */
	void Float(const FPainter& P, FVector2f C, float Wide, bool bNear)
	{
		const float From = bNear ? 0.f : PI, Thick = Wide*.26f;
		const auto Bow = [&](float A, float B, FLinearColor Color, float Width)
		{
			TArray<FVector2f> Rim;
			for (int I = 0; I <= 8; ++I) { const float T = From + A + (B-A)*I/8; Rim.Add(C + FVector2f(FMath::Cos(T)*Wide,FMath::Sin(T)*Wide*.42f)); }
			P.Line(Rim,Color,Width);
		};
		Bow(0,PI,Ink,Thick+7);
		Bow(0,PI,Cream,Thick);
		for (int I = 0; I < 3; ++I) Bow(PI*(I*.36f+.06f),PI*(I*.36f+.22f),Red,Thick);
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
		case Tide::Kinds: P.Star(Arc(Go,45),21,Mustard,U*720); P.Star(Arc(FMath::Max(0.f,Go-.12f),45),13,Cream,U*500); Splash(Cream,46); break;
		default: P.Line({ From, FMath::Lerp(From,To,Go) },Color,6); P.Circle(FMath::Lerp(From,To,Go),10,Color,3,Cream);
		}
	}
	/** The ground of an island's roads. */
	void Ways(const FPainter& P, const std::vector<Tide::Trail>& Roads, float Thick, TFunctionRef<FLinearColor(int)> Color, float Scale = 1, FVector2f Move = FVector2f::ZeroVector)
	{
		for (int N = 0; N < int(Roads.size()); ++N)
		{
			TArray<FVector2f> Path;
			for (auto Node : Roads[N].Nodes) Path.Add(Move+V(Node)*Scale);
			Ribbon(P,Path,Thick,Color(N));
		}
	}
	/** An island's land, wider by Grow on every side. */
	void Ground(const FPainter& P, const Tide::Island& Isle, float Grow, FLinearColor Color, float Scale = 1, FVector2f Move = FVector2f::ZeroVector)
	{
		if (Isle.Land.empty()) P.Fill(Move+FVector2f(79-Grow,118-Grow)*Scale,FVector2f(1323+2*Grow,852+2*Grow)*Scale,Color,(132+Grow)*Scale);
		for (const Tide::Strip& S : Isle.Land)
			Ribbon(P,{ Move+V(S.A)*Scale, Move+V(S.B)*Scale },2*(S.Radius+Grow)*Scale,Color);
	}
	/** What people leave on a beach, from above: umbrella, towel, ball, castle or rocks. */
	void Litter(const FPainter& P, FVector2f C, int Which, int Nr)
	{
		const float Turn = C.X*.7f + C.Y;
		const auto To = [C](float A, float R) { return C + FVector2f(FMath::Cos(A),FMath::Sin(A))*R; };
		static const uint32 Cloth[] = { 0xE8472B, 0x0C939B, 0xF5A81C, 0xF05F8D };
		const FLinearColor Dye = Hex(Cloth[Nr%4]);
		if (Which == 0)
		{
			P.Circle(C+FVector2f(9,13),38,Hex(0x422701,.22f));
			P.Circle(C,39,Ink);
			for (int I = 0; I < 8; ++I)
			{
				const float A = Turn+I*PI/4;
				P.Shape({ C, To(A,36), To(A+PI/8,37), To(A+PI/4,36) },I%2 ? Foam : Dye);
			}
			P.Circle(C,6,Mustard,3,Ink);
		}
		else if (Which == 1)
		{
			const FVector2f F(FMath::Cos(Turn),FMath::Sin(Turn)), N(-F.Y,F.X);
			const auto Quad = [&](float From, float Until, float Wide, FLinearColor Color, FVector2f Move) { P.Shape({ C+Move+F*From-N*Wide, C+Move+F*Until-N*Wide, C+Move+F*Until+N*Wide, C+Move+F*From+N*Wide },Color); };
			Quad(-37,37,21,Hex(0x422701,.2f),{4,6}); Quad(-38,38,22,Ink,{0,0}); Quad(-35,35,19,Foam,{0,0});
			for (int I = 0; I < 3; ++I) Quad(-27+I*21.f,-15+I*21.f,19,Dye,{0,0});
		}
		else if (Which == 2)
		{
			P.Circle(C+FVector2f(6,9),21,Hex(0x422701,.22f));
			P.Circle(C,22,Ink);
			for (int I = 0; I < 6; ++I)
			{
				const float A = Turn+I*PI/3;
				P.Shape({ C, To(A,19), To(A+PI/6,20), To(A+PI/3,19) },I%2 ? Foam : I%4 ? Mustard : Dye);
			}
			P.Circle(C+FVector2f(-7,-8),4,Hex(0xFFFFFF,.8f));
		}
		else if (Which == 3)
		{
			P.Circle(C+FVector2f(6,9),31,Hex(0x422701,.2f));
			P.Outlined(C-FVector2f(22,22),{44,44},Hex(0xEFC677),6,3);
			for (int I = 0; I < 4; ++I) P.Circle(C+FVector2f(I%2 ? 20.f : -20.f,I/2 ? 20.f : -20.f),12,Hex(0xF9DD9A),3,Ink);
			P.Circle(C,9,Hex(0xD9A650)); P.Line({ C, C+FVector2f(0,-31) },Ink,4);
			P.Shape({ C+FVector2f(2,-32), C+FVector2f(25,-25), C+FVector2f(2,-17) },Dye);
		}
		else
		{
			P.Circle(C+FVector2f(7,10),28,Hex(0x422701,.22f));
			P.Circle(C+FVector2f(-6,-2),25,Hex(0xA79A8C),3,Ink); P.Circle(C+FVector2f(17,9),15,Hex(0x8C8076),3,Ink);
			P.Circle(C+FVector2f(-13,-10),8,Hex(0xCFC5B8));
		}
	}
	const TCHAR* Tiers[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Expert") };
	const TCHAR* Titles[] = { TEXT("Easy"), TEXT("Medium"), TEXT("Hard"), TEXT("Storm") };
}

void FTideBoard::Board(const FPainter& P) const
{
	const Tide::Island& Isle = Tide::Islands[Game.Map];
	const Tide::Look& Look = Isle.Paint;
	const float T = Game.Time;
	// The sea goes on to both sides, for screens wider than the board.
	P.Fill({-900,0},{3720,1080},Hex(Look.Sea));
	for (int J = 0; J < 150; ++J)
	{
		const float X = FMath::Fmod(J*233.f+T*9,2600.f)-560, Y = 14 + J*197%1066;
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
		if (Tide::Inland(Game.Map,{At.X,At.Y}) <= 40) continue;
		if (J%6 == 1)
		{
			// Flowers, or pebbles where nothing grows.
			const bool bDry = Look.Grows == Tide::Plant::Cactus;
			const FLinearColor C = Hex(bDry ? 0x8A5A3C : J%4 == 1 ? 0xFFF4D8 : 0xFFB3C6,bDry ? .5f : .9f);
			for (int K = 0; K < (bDry ? 2 : 5); ++K) P.Circle(At+FVector2f(FMath::Cos(K*1.257f),FMath::Sin(K*1.257f))*(bDry ? 8.f : 5.f),bDry ? 5.f : 4.f,C);
			if (!bDry) P.Circle(At,3.5f,Mustard);
		}
		else P.Fill(At,{ 10.f + 6*(J%4),5 },Hex(J%3==0 ? 0xFFFFFF : 0x513519,.105f),3);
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
	// A little landing where they come ashore.
	for (const Tide::Trail& R : Game.Roads) { const FVector2f Shore = V(R.Nodes.front()); P.Circle(Shore,62+3*FMath::Sin(T*2),Foam); P.Circle(Shore,53,Hex(Look.Sand)); }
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
	for (int I = 0; I < Plants.Num(); ++I)
	{
		static const int Beach[] = { -1, 0, -1, 1, -1, 2, -1, -1, 3, -1, 4 }, Wild[] = { -1, 4, -1, -1, 0, -1, 4, -1, 1 };
		const int What = Look.Grows == Tide::Plant::Palm ? Beach[(I+Game.Map*3)%UE_ARRAY_COUNT(Beach)] : Wild[(I+Game.Map)%UE_ARRAY_COUNT(Wild)];
		const FVector2f& C = Plants[I];
		if (What < 0) Shrub(P,C,Look.Grows,.72f+FMath::Fmod(C.X,.4f)); else Litter(P,C,What,I+Game.Map);
	}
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
		const float R = Preview ? (Tool < Tide::Kinds ? Tide::Kits[Tool].Reach : Tide::Cast[Tool-Tide::Kinds].Reach) : Game.Towers[Selected].Reach();
		const bool Valid = !Preview || Game.Ground(Game.Snap(Cursor)) == Tide::Site::Clear;
		P.Circle(At,R,Valid ? Hex(0x0C939B,.18f) : Hex(0xE03910,.18f));
		Ring(P,At,R,Valid ? Cream : Red,4);
	}
	for (int N=0; N<int(Game.Towers.size()); ++N)
	{
		const Tide::Structure& A = Game.Towers[N];
		const FVector2f At = V(A.Pos);
		const bool Partner = bMerge && Game.RecipeFor(Selected,N)>=0;
		if (Partner || Selected == N) P.Circle(At,49,Partner ? Mustard : Cream,4,Ink);
		P.Circle(At,39,Ink); P.Circle(At,34,A.Star >= 0 ? Mustard : Hex(0xB57B47));
		const float R = (A.Merge >= 0 ? 127.f : 112.f) + A.Kick*49;
		const bool bOut = A.Asleep > 0;
		if (A.Hurry > 0) Ring(P,At,45+3*FMath::Sin(T*14),Mustard,6);
		if (A.Loud > 0) Ring(P,At,54+3*FMath::Sin(T*11),Purple,5);
		P.Standing(ArtOf(A), At-FVector2f(R*.5f,R-8), {R,R}, bOut ? FLinearColor(.36f,.4f,.56f) : FLinearColor::White);
		if (bOut) for (int J = 0; J < 3; ++J)
		{
			const float Up = FMath::Frac(T*.6f+J*.333f);
			P.Text(TEXT("z"),At+FVector2f(16+22*Up+6*FMath::Sin(Up*9),-62-62*Up),EFont::Sign,24+17*Up,Cream.CopyWithNewOpacity(1-Up),EAlign::Center,4);
		}
		if (((Game.Ability(N) && A.Ready <= 0) || (Game.Ability(N,1) && A.Again <= 0)) && !bOut) P.Star(At+FVector2f(35,-R+27),14+2*FMath::Sin(T*7),Mustard,T*60);
		if (A.Star >= 0)
		{
			P.Fill(At+FVector2f(-32,13),{64,30},Ink,11);
			P.Star(At+FVector2f(-15,28),10,Mustard);
			P.Text(FString::FromInt(A.Level),At+FVector2f(12,14),EFont::Black,22,Mustard,EAlign::Center);
		}
		if (A.A+A.B>0)
		{
			P.Fill(At+FVector2f(-32,13),{64,30},Ink,11);
			P.Text(FString::Printf(TEXT("%d / %d"),A.A,A.B),At+FVector2f(0,14),EFont::Black,20,Cream,EAlign::Center);
		}
	}
	if (Preview) P.Standing(Tool < Tide::Kinds ? Art(Tool) : FString(UTF8_TO_TCHAR(Tide::Cast[Tool-Tide::Kinds].Art)), V(Cursor)-FVector2f(54,100), {108,108}, FLinearColor(1,1,1,.78f));
	if (OnBoard && bStick) Ring(P,V(Cursor),29,Cream,6);
	Things(P);
	Riders(P);
	Flying(P);
}

/** Shots, blasts, prizes and the wave that sweeps the roads. */
void FTideBoard::Flying(const FPainter& P, bool bLow, bool bHigh) const
{
	const float T = Game.Time;
	for (const auto& FX : Game.Effects)
	{
		const float U = 1-FX.Life/FX.Total;
		const FVector2f A = V(FX.From), B = V(FX.To);
		const bool bWords = FX.What == Tide::Cue::Pop || FX.What == Tide::Cue::Leak || FX.What == Tide::Cue::Doze || FX.What == Tide::Cue::Save || FX.What == Tide::Cue::Pay;
		if (bWords ? !bHigh : !bLow) continue;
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
		if (FX.What == Tide::Cue::Blast || (FX.What == Tide::Cue::Horn && FX.Size > 0) || (FX.What == Tide::Cue::Merge && FX.Size > 0))
		{
			// As wide as what it hits. A whole island would only be a flash, so that ring stops growing.
			const float R = FMath::Min(FX.Size,420.f) * (.35f+.65f*FMath::Sqrt(U));
			const FLinearColor C = FX.What == Tide::Cue::Merge ? Mustard : Tint(FX.Type);
			if (FVector2f::Distance(A,B) > 20 && U < .5f) P.Circle(FMath::Lerp(A,B,U*2)-FVector2f(0,240*U*(1-U*2)*2),17,C,4,Ink);
			P.Circle(B,R,C.CopyWithNewOpacity(.34f*(1-U)));
			Ring(P,B,R,C.CopyWithNewOpacity(1-U),9*(1-U)+2);
			for (int J = 0; J < 10; ++J) P.Circle(B+FVector2f(FMath::Cos(J*.628f),FMath::Sin(J*.628f))*R*1.05f,12*(1-U),Hex(0xFFFFFF,.8f*(1-U)));
			continue;
		}
		if (FX.What == Tide::Cue::Doze) { for (int J = 0; J < 3; ++J) P.Text(TEXT("z"),FMath::Lerp(A,B,FMath::Clamp(U*1.5f-J*.17f,0.f,1.f))-FVector2f(0,50+20*FMath::Sin(U*8+J)),EFont::Sign,34,Purple.CopyWithNewOpacity(1-U),EAlign::Center,4); continue; }
		if (FX.What == Tide::Cue::Save) { P.Circle(B-FVector2f(0,95*U),25,Red.CopyWithNewOpacity(1-U*U),4,Cream); P.Text(TEXT("Saved!"),B-FVector2f(0,85+45*U),EFont::Black,29,Cream.CopyWithNewOpacity(1-U),EAlign::Center,4); continue; }
		if (FX.What == Tide::Cue::Leak)
		{
			P.Text(FString::Printf(TEXT("-%d"),int(FX.Size)),B-FVector2f(0,70+40*U),EFont::Black,44,Red.CopyWithNewOpacity(1-U),EAlign::Center,4);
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
	if (bLow && Game.Surge >= 0)
	{
		for (const Tide::Trail& R : Game.Roads) if (Game.Surge <= R.Length)
		{
			const FVector2f At = V(R.At(Game.Surge));
			P.Circle(At,70,Hex(0x46DCF8,.54f),6,Foam);
			P.Image(TEXT("mini-wave"),At-FVector2f(67,67),{134,134});
		}
	}
}

void FTideBoard::Things(const FPainter& P) const
{
	const float T = Game.Time;
	if (const Tide::Course* C = Game.Race.Driving() ? &Game.Race.Track : Shown())
		for (int I = 0; I < int(C->Gates.size()); ++I)
		{
			const FVector2f A = V(C->Gates[I].Post(0)), B = V(C->Gates[I].Post(1));
			const FLinearColor Paint = !Game.Race.Driving() || I > Game.Race.Next ? Cream : I == Game.Race.Next ? Mustard : Green;
			P.Line({ A, B },Ink,13); P.Line({ A, B },Paint,7); P.Circle(A,11,Paint,4,Ink); P.Circle(B,11,Paint,4,Ink);
		}
	if (Game.Hoop.Lit()) P.Circle(V(Game.Hoop.Pos),40+4*FMath::Sin(T*5),Teal.CopyWithNewOpacity(.35f),6,Teal);
	for (const Tide::Parcel& X : Game.Parcels) if (X.Landed()) { P.Circle(V(X.Pos),34+3*FMath::Sin(T*5),Mustard,5,Ink); P.Star(V(X.Pos),20,Cream); }
	for (const Tide::Thing& X : Game.Things)
	{
		const FVector2f At = V(X.Pos);
		const float S = X.Size, Fade = FMath::Clamp(X.Life*3,0.f,1.f), Wob = FMath::Sin(T*9+float(X.Id));
		const FPainter F = P.Faded(Fade);
		if (X.What != Tide::Item::Cloud) F.Circle(At+FVector2f(0,S*.34f),S*.62f,Hex(0x51261A,.28f));
		switch (X.What)
		{
		case Tide::Item::Urchin: case Tide::Item::Sister:
		{
			const bool bBig = X.What == Tide::Item::Sister;
			const float R = S*.52f;
			for (int J = 0; J < 14; ++J)
			{
				const float A = J*.449f + float(X.Id) + (X.Pace > 0 ? T*7 : 0);
				const FVector2f D(FMath::Cos(A),FMath::Sin(A)), N(-D.Y,D.X);
				F.Shape({ At+D*R*1.75f, At+D*R*.6f+N*6, At+D*R*.6f-N*6 },Ink);
			}
			F.Circle(At,R,bBig ? Hex(0xB8408F) : Purple,4,Ink);
			F.Circle(At+FVector2f(-R*.3f,-R*.1f),R*.2f,Cream); F.Circle(At+FVector2f(R*.3f,-R*.1f),R*.2f,Cream);
			F.Line({ At+FVector2f(-R*.42f,-R*.1f), At+FVector2f(-R*.18f,-R*.1f) },Ink,3); F.Line({ At+FVector2f(R*.18f,-R*.1f), At+FVector2f(R*.42f,-R*.1f) },Ink,3);
			break;
		}
		case Tide::Item::Snowman:
			// Round and lit from the left like everything else on the island, and without a drawn outline.
			for (const FVector3f& B : { FVector3f(0,4,.56f), FVector3f(0,-S*.62f,.38f) })
			{
				const FVector2f C = At+FVector2f(B.X,B.Y);
				F.Circle(C,S*B.Z,Hex(0x86A9C4));
				for (int J = 1; J <= 6; ++J) F.Circle(C-FVector2f(S*B.Z*.035f*J,S*B.Z*.05f*J),S*B.Z*(1-J*.1f),FMath::Lerp(Hex(0x9DBDD4),Hex(0xFFFFFF),J/6.f));
			}
			F.Shape({ At+FVector2f(0,-S*.68f), At+FVector2f(0,-S*.52f), At+FVector2f(S*.46f,-S*.58f) },Orange);
			F.Circle(At+FVector2f(-S*.14f,-S*.74f),4,Ink); F.Circle(At+FVector2f(S*.14f,-S*.74f),4,Ink);
			F.Fill(At+FVector2f(-S*.34f,-S*.34f),{S*.68f,10},Red,4); break;
		case Tide::Item::Butter: F.Circle(At,S*.5f,Hex(0xFFD95A,.85f)); break; // on the island itself TideCrew draws these two
		case Tide::Item::Swell: F.Circle(At,S*.5f,Hex(0x3FA9E0,.7f),5,Cream); break;
		case Tide::Item::Fridge: F.Standing(TEXT("tower-frankenfridge"),At+FVector2f(-S,-S*1.5f+Wob*4),{S*2,S*2}); break;
		case Tide::Item::Tornado:
			for (int J = 0; J < 6; ++J)
			{
				const float W = S*(.28f+J*.16f), Sway = 7*FMath::Sin(T*10+J*1.1f);
				F.Fill(At+FVector2f(Sway-W,S*.4f-J*S*.3f),{W*2,S*.24f},J%2 ? Hex(0xD8F3EE,.9f) : Hex(0x8FC9C4,.9f),S*.12f);
			}
			break;
		case Tide::Item::Cloud:
		{
			const FVector2f C = At-FVector2f(0,88);
			F.Circle(At,S*.8f,Hex(0x233047,.2f));
			if (int(T*7+float(X.Id))%3 == 0) F.Line({ C+FVector2f(4,20), C+FVector2f(-14,54), C+FVector2f(9,58), C+FVector2f(-5,92) },Hex(0xFFF6A8),7);
			for (int J = 0; J < 5; ++J) F.Circle(C+FVector2f(-42+J*21.f,J%2 ? -15.f : 5.f+3*Wob),J%2 ? 26.f : 20.f,J%2 ? Hex(0x6D7893,.62f) : Hex(0x59647F,.62f));
			break;
		}
		case Tide::Item::Bus:
		{
			const float H = S*(X.Rank >= 5 ? 1.5f : 1.f);
			F.Fill(At+FVector2f(-S,-H*.8f+Wob*2),{S*2,H*1.15f},Ink,14); F.Fill(At+FVector2f(-S+6,-H*.8f+6+Wob*2),{S*2-12,H*1.15f-12},Red,10);
			for (int R = 0; R < (X.Rank >= 5 ? 2 : 1); ++R) for (int J = 0; J < 4; ++J) F.Fill(At+FVector2f(-S*.84f+J*S*.43f,-H*.62f+R*S*.6f+Wob*2),{S*.34f,S*.32f},WaterLight,5);
			F.Circle(At+FVector2f(-S*.55f,H*.36f),S*.21f,Ink,4,Cream); F.Circle(At+FVector2f(S*.55f,H*.36f),S*.21f,Ink,4,Cream);
			F.Text(TEXT("9"),At+FVector2f(S*.84f,-H*.3f+Wob*2),EFont::Black,S*.4f,Cream,EAlign::Center); break;
		}
		case Tide::Item::Wave: F.Circle(At,S*.8f,Hex(0x46DCF8,.45f),6,Foam); F.Image(TEXT("mini-wave"),At-FVector2f(S,S*1.05f),{S*2,S*2}); break;
		}
	}
}

void FTideBoard::Riders(const FPainter& Sheet) const
{
	const float T = Game.Time;
	// Hands of a chain, under everybody.
	const Tide::Unit* Before = nullptr;
	for (const auto& U : Game.Pack) if (U.Type == Tide::Chain && U.Linked)
	{
		if (Before && Tide::Distance(Before->Pos,U.Pos) < 100) { Sheet.Line({ V(Before->Pos)-FVector2f(0,14), V(U.Pos)-FVector2f(0,14) },Ink,13); Sheet.Line({ V(Before->Pos)-FVector2f(0,14), V(U.Pos)-FVector2f(0,14) },Orange,7); }
		Before = &U;
	}
	for (const auto& U : Game.Pack)
	{
		const float Size = Tide::Width(U.Type) + U.Flash*38*(U.Flash>0);
		const FVector2f At = V(U.Pos) + FVector2f(0,U.Down > 0 || U.Held > 0 || U.Is(Tide::Stays) ? 0.f : FMath::Sin(U.Age*10)*3);
		if (U.Under > 0)
		{
			// Only the fin and its wake.
			Sheet.Circle(At,30,Hex(0x46DCF8,.5f),5,Foam);
			Sheet.Shape({ At+FVector2f(-24,8), At+FVector2f(10,-44), At+FVector2f(24,8) },Ink); Sheet.Shape({ At+FVector2f(-15,4), At+FVector2f(8,-32), At+FVector2f(17,4) },Hex(0x6E8CA6));
			continue;
		}
		const FPainter P = Sheet.Faded(U.Unseen() ? .42f : U.Down > 0 ? .75f : 1.f);
		P.Circle(At+FVector2f(1,8), Size*.38f,Hex(0x51261A,.32f));
		if (U.Side > 0) Ring(P,At,Size*.58f,Hex(0x8BE36B),7);
		else if (U.Held > 0) { P.Circle(At,Size*.54f,Hex(0xBFF2FF,.4f)); Ring(P,At,Size*.54f,Foam,5); }
		else if (U.Hot > 0 || U.Wet > 0) Ring(P,At,Size*.54f,U.Hot > 0 ? Red : WaterLight,5);
		if (U.Soft > 0) Ring(P,At,Size*.66f+4*FMath::Sin(T*16),Mustard,7);
		const float Lift = !U.Is(Tide::Flies) ? 0.f : U.Aloft() ? 27.f+4*FMath::Sin(U.Age*4) : 0.f;
		const FVector2f Low = At-FVector2f(Size*.5f,Size*.61f+Lift);
		const FVector2f Waist = At+FVector2f(0,Size*.12f-Lift);
		if (U.Floats) Float(P,Waist,Size*.46f,false);
		if (U.Type == Tide::Castle)
		{
			P.Fill(At+FVector2f(-34,-26),{68,42},Ink,7); P.Fill(At+FVector2f(-29,-21),{58,32},Hex(0xE9BE6B),4);
			for (int J = 0; J < 3; ++J) { P.Fill(At+FVector2f(-36+J*26.f,-48),{22,29},Ink,4); P.Fill(At+FVector2f(-32+J*26.f,-44),{14,23},Hex(0xF4D48A),3); }
			P.Line({ At+FVector2f(0,-46), At+FVector2f(0,-78) },Ink,4); P.Shape({ At+FVector2f(0,-78), At+FVector2f(24,-69), At+FVector2f(0,-60) },Red);
		}
		else if (U.Type == Tide::Egg) { const FPainter G = P.Group(At-FVector2f(24,38),{48,58},1,9*FMath::Sin(U.Age*8)); G.Fill({0,0},{48,58},Ink,24); G.Fill({5,5},{38,48},Hex(0xFBF3DD),19); G.Circle({17,22},5,Teal); G.Circle({31,34},6,Orange); }
		else P.Image(RiderArt(U.Type),Low,{Size,Size},U.Flash>0 ? FLinearColor(2,1.5f,1.3f) : U.Hot > 0 ? FLinearColor(1,.72f,.62f) : FLinearColor::White, U.Down > 0 ? 90.f : 5*FMath::Sin(U.Age*7));
		if (U.Floats) Float(P,Waist,Size*.46f,true);
		if (U.Side > 0) { P.Fill(At+FVector2f(-17,-9),{34,25},Ink,6); P.Fill(At+FVector2f(-13,-6),{26,19},Hex(0x8BE36B),4); }
		if (U.Unseen()) { P.Fill(At+FVector2f(-33,-36),{66,52},Ink,5); P.Fill(At+FVector2f(-28,-31),{56,42},Hex(0xC98F4E),3); P.Fill(At+FVector2f(-19,-19),{38,9},Ink,4); }
		if (U.Type == Tide::Gouda && U.Ring > 0) for (int J = 0; J < FMath::Min(U.Ring,18); ++J) { const float A = J*6.2832f/FMath::Min(U.Ring,18)+T*1.3f; P.Circle(At+FVector2f(FMath::Cos(A)*96,FMath::Sin(A)*42-20),9,J%3 ? Mustard : Orange,3,Ink); }
		if (U.Held > 0) for (int J = 0; J < 3; ++J) { const float A = T*5+J*2.094f; P.Star(At+FVector2f(FMath::Cos(A)*Size*.3f,-Size*.58f-Lift+FMath::Sin(A)*7),7,Mustard,A*50); }
		// Bosses have theirs on top of the board.
		if (!U.Boss() && U.Health < U.Max && U.Down <= 0) P.Bar(At+FVector2f(-Size*.44f,-Size*.68f-11-Lift),{Size*.88f,9},U.Health/U.Max,U.Slow>0 ? WaterLight : Green,4,false);
	}
}

void FTideBoard::Little(const FPainter& P, int Which, FVector2f At, float Size)
{
	const Tide::Island& Isle = Tide::Islands[Which];
	P.Fill(At,FVector2f(318,226)*Size,Hex(Isle.Paint.Sea),16);
	std::vector<Tide::Trail> Paths(Isle.Roads.size());
	for (int R = 0; R < int(Paths.size()); ++R) Paths[R].Layout(Which,R);
	const float Z = .215f*Size;
	const FVector2f Move = At+FVector2f(7,41-.215f*177)*Size;
	Ground(P,Isle,6,Hex(Isle.Paint.Sand),Z,Move); Ground(P,Isle,-22,Hex(Isle.Paint.Lawn),Z,Move);
	for (const Tide::Pool& W : Isle.Pools) P.Circle(Move+V(W.At)*Z,W.Radius*Z,Hex(Isle.Paint.Shore));
	Ways(P,Paths,18*Size,[](int) { return Ink; },Z,Move);
	Ways(P,Paths,12*Size,[&](int) { return Hex(Isle.Paint.Sand); },Z,Move);
	P.Circle(Move+V(Paths[0].Nodes.back())*Z,13*Size,Teal,3,Ink);
}

void FTideBoard::Choose(SMenuScreens& M, FPainter& P, float X)
{
	// In its own level the island that was picked is right there, behind the names. Other pages lie over it.
	const bool bLive = Eye && !bRules && View == EView::Islands;
	if (!Eye) M.Backdrop(P,TEXT("overview"),true,.42f);
	else if (!bLive) P.Fill({0,0},{M.W,M.H},Hex(0x0E1B28,.72f));
	else { P.Fill({0,0},{M.W,112},Hex(0x0E1B28,.5f)); P.Fill({0,640},{M.W,M.H-640},Hex(0x0E1B28,.62f)); }
	if (bRules) { Rules(M,P,X); return; }
	if (View == EView::Souvenirs) { ShowShelf(M,P,X); return; }
	if (View == EView::Book) { ShowBook(M,P,X); return; }
	if (View == EView::Workshop) { ShowShop(M,P,X); return; }
	if (View == EView::Today) { ShowDay(M,P,X); return; }
	if (Usual >= 0) { Island = Usual; Level = UsualLevel; Usual = -1; }
	if (!Unlocked(Island)) Island = 0;
	P.Text(TEXT("Tower Defense"),{X+960,24},EFont::Sign,72,Mustard,EAlign::Center,6,5);
	const int Won = Wins(), Pages = (Tide::Throne + PerPage - 1) / PerPage; // the king's own island has its own sign
	static const uint32 Badge[] = { 0x6CC24A, 0x2B86DC, 0xF24A22, 0x9B6BEB };
	for (int K = 0; K < PerPage; ++K)
	{
		const int I = Shelf*PerPage + K;
		if (I >= Tide::Throne) break;
		const Tide::Island& Isle = Tide::Islands[I];
		const FVector2f At = bLive ? FVector2f(X+104+286*K,696) : FVector2f(X+114+572*(K%3),150+290*(K/3)), Size = bLive ? FVector2f(274,112) : FVector2f(544,262);
		const FName Id(*FString::Printf(TEXT("Island%d"),I));
		const bool Yes = Unlocked(I), Picked = Island == I;
		if (M.On(Id)) P.FocusRing(At,Size);
		P.Plate(Picked ? EPlate::Mustard : EPlate::Navy,At,Size);
		if (bLive)
		{
			const FLinearColor Text = Picked ? Ink : Cream;
			Fitted(P,UTF8_TO_TCHAR(Isle.Name),{At.X+137,At.Y+13},244,EFont::Sign,28,Text);
			P.Fill({At.X+18,At.Y+62},{108,34},Hex(Badge[int(Isle.Hardness)]),17);
			P.Text(Tiers[int(Isle.Hardness)],{At.X+72,At.Y+64},EFont::ExtraBold,22,Ink,EAlign::Center);
			if (Yes) for (int S = 0; S < 3; ++S) P.Star({At.X+162+S*38,At.Y+79},16,S < Best[I][Level] ? (Picked ? Cream : Mustard) : Hex(0x0E1B28,Picked ? .28f : .75f));
			else { M.Lock(P,{At.X+139,At.Y+79},17); P.Text(FString::Printf(TEXT("Win %d more"),Isle.Opens-Won),{At.X+156,At.Y+65},EFont::Bold,21,Text); }
			M.Add(Id,At,Size,[this,I,&M,Yes,Id] { if (Yes) { Island = I; M.Sound(TEXT("ui_click"),3); } else M.Shake(Id); },true);
			continue;
		}
		const FVector2f Map = At+FVector2f(18,18), Wide(318,226);
		Little(P,I,Map);
		const FLinearColor C = Picked ? Ink : Cream;
		const float Right = At.X+440;
		TArray<FString> Words;
		FString(UTF8_TO_TCHAR(Isle.Name)).ParseIntoArray(Words,TEXT(" "));
		for (int W = 0; W < Words.Num(); ++W) Fitted(P,Words[W],{Right,At.Y+(Words.Num() > 1 ? 26.f : 44.f)+W*34},176,EFont::Sign,30,C);
		P.Fill({Right-70,At.Y+116},{140,36},Hex(Badge[int(Isle.Hardness)]),18);
		P.Text(Tiers[int(Isle.Hardness)],{Right,At.Y+118},EFont::ExtraBold,24,Ink,EAlign::Center);
		if (Yes) for (int S = 0; S < 3; ++S) P.Star({Right-46+S*46,At.Y+202},18,S < Best[I][Level] ? (Picked ? Cream : Mustard) : Hex(0x0E1B28,Picked ? .28f : .75f));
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
		M.Button(P,Way<0?"ShelfBack":"ShelfNext",EPlate::Teal,{Way<0?X+20:X+1826,bLive?710.f:384.f},{74,84},Way<0?TEXT("<"):TEXT(">"),40,[this,To] { Shelf = To; },nullptr,true);
	}
	FString Line = FString(UTF8_TO_TCHAR(Tide::Islands[Island].Name)) + TEXT(":  ") + UTF8_TO_TCHAR(Tide::Islands[Island].Line);
	if (Farthest[Island][Level] > 0) Line += FString::Printf(TEXT("  Farthest: wave %d."),Farthest[Island][Level]);
	P.Text(Line,{X+960,bLive?649.f:732.f},EFont::ExtraBold,bLive?28.f:31.f,Cream,EAlign::Center,4);
	for (int D = 0; D < Tide::Levels; ++D)
	{
		const bool bDares = Dares(Island,D);
		if (!bDares && Level == D) Level = 2;
		const FVector2f At(X+217+D*377,bLive?819.f:790.f), Size(354,92);
		const FName Id(*FString::Printf(TEXT("Level%d"),D));
		if (M.On(Id)) P.FocusRing(At,Size);
		P.Plate(!bDares ? EPlate::Off : D==Level?EPlate::Teal:EPlate::Cream,At,Size);
		const FLinearColor C = D==Level || !bDares ? Cream : Ink;
		P.Text(Titles[D],At+FVector2f(177,8),EFont::Sign,33,C,EAlign::Center);
		P.Text(!bDares ? FString(TEXT("Win here on Hard")) : FString::Printf(TEXT("%d waves, %d lives"),Tide::WavesOn(Island,D),Tide::Grades[D].Lives),At+FVector2f(177,54),EFont::ExtraBold,24,C,EAlign::Center);
		M.Add(Id,At,Size,[this,D,&M,bDares,Id] { if (!bDares) { M.Shake(Id); return; } Level = D; M.Sound(TEXT("ui_click"),3); },true);
	}
	M.Button(P,"StartTide",EPlate::Mustard,{X+674,921},{572,111},TEXT("Defend the tank"),42,[this,&M] { Day = -1; Begin(Island,Level,Twist); M.Sound(TEXT("ui_click"),3); },nullptr,true);
	if (const FString Old = Waiting(); !Old.IsEmpty())
	{
		const FVector2f At(X+114,925), Size(520,103);
		if (M.On("Continue")) P.FocusRing(At,Size);
		P.Plate(EPlate::Teal,At,Size);
		P.Text(TEXT("Continue"),At+FVector2f(260,12),EFont::Sign,35,Cream,EAlign::Center);
		Fitted(P,Old,At+FVector2f(260,58),470,EFont::ExtraBold,26,Cream);
		M.Add("Continue",At,Size,[this,&M] { M.Sound(TEXT("ui_click"),3); if (!Resume()) M.Shake("Continue"); },true);
	}
	{
		const bool bOpen = Bendable(Island);
		if (!bOpen) Twist = 0;
		const FVector2f At(X+1286,925), Size(520,103);
		if (M.On("Rules")) P.FocusRing(At,Size);
		P.Plate(!bOpen ? EPlate::Off : Twist ? EPlate::Mustard : EPlate::Navy,At,Size);
		const FLinearColor C = bOpen && Twist ? Ink : Cream;
		P.Text(bOpen && Twist ? FString(UTF8_TO_TCHAR(Tide::Twists[Twist].Name)) : FString(TEXT("Special rules")),At+FVector2f(260,12),EFont::Sign,35,C,EAlign::Center);
		int Has = 0;
		for (int I = 1; I < Tide::Twisted; ++I) Has += (Medals[Island] >> I) & 1;
		Fitted(P,bOpen ? FString::Printf(TEXT("%d of %d medals here"),Has,Tide::Twisted-1) : FString(TEXT("Win here once to open them")),At+FVector2f(260,58),470,EFont::ExtraBold,26,C);
		M.Add("Rules",At,Size,[this,&M,bOpen] { if (!bOpen) { M.Shake("Rules"); return; } bRules = true; M.Sound(TEXT("ui_click"),3); M.Spots.Focus(FName(*FString::Printf(TEXT("Rule%d"),Twist))); },true);
	}
	if (bLive) ShowJobs(M,P,{X+1330,128},false);
	if (bLive)
	{
		// Where all of this leads: the king waits behind the twelve islands.
		const FVector2f At(X+33,128);
		const int Need = Tide::Throne;
		const bool bKing = Unlocked(Tide::Throne), bHere = Island == Tide::Throne, bBowed = Best[Tide::Throne][0]+Best[Tide::Throne][1]+Best[Tide::Throne][2]+Best[Tide::Throne][3] > 0;
		const FVector2f Size(390,132);
		const FLinearColor C = bHere ? Ink : Cream;
		if (M.On("King")) P.FocusRing(At,Size);
		P.Plate(bHere ? EPlate::Mustard : EPlate::Navy,At,Size);
		P.Standing(TEXT("enemy-boss-surfer-king"),At+FVector2f(12,8),{112,114},bKing ? FLinearColor::White : FLinearColor(.06f,.1f,.16f));
		Fitted(P,bBowed || bHere ? FString(UTF8_TO_TCHAR(Tide::Islands[Tide::Throne].Name)) : FString(bKing ? TEXT("The king is waiting") : TEXT("The king's island")),At+FVector2f(134,16),236,EFont::Sign,24,bHere ? Ink : Mustard,EAlign::Left);
		if (bKing)
		{
			P.Text(bBowed ? TEXT("He bowed out here") : TEXT("All his bosses, one by one"),At+FVector2f(134,52),EFont::ExtraBold,bBowed ? 23 : 19,C);
			for (int S = 0; S < 3; ++S) P.Star(At+FVector2f(152+S*40,102),16,S < Best[Tide::Throne][Level] ? (bHere ? Cream : Mustard) : Hex(0x0E1B28,bHere ? .28f : .75f));
		}
		else
		{
			P.Text(FString::Printf(TEXT("%d of %d islands won"),FMath::Min(Won,Need),Need),At+FVector2f(134,52),EFont::ExtraBold,23,C);
			P.Bar(At+FVector2f(134,90),{234,20},float(FMath::Min(Won,Need))/Need,Teal);
		}
		M.Add("King",At,Size,[this,&M,bKing] { if (!bKing) { M.Shake("King"); return; } Island = Tide::Throne; M.Sound(TEXT("ui_click"),3); },true);
		M.Button(P,"Book",EPlate::Navy,At+FVector2f(0,144),{390,71},TEXT("The book"),29,[this,&M] { View = EView::Book; M.Sound(TEXT("ui_click"),3); M.Spots.Focus("Page0"); },nullptr,true);
	}
	Doors(M,P,X);
	M.Button(P,"Back",EPlate::Cream,{X+33,28},{200,71},TEXT("Back"),30,[this,&M] { Back(M); },nullptr,true);
}

void FTideBoard::Rules(SMenuScreens& M, FPainter& P, float X)
{
	P.Text(TEXT("Special rules"),{X+960,24},EFont::Sign,72,Mustard,EAlign::Center,6,5);
	P.Text(FString::Printf(TEXT("Each one has its own medal on %s"),UTF8_TO_TCHAR(Tide::Islands[Island].Name)),{X+960,122},EFont::ExtraBold,31,Cream,EAlign::Center,4);
	for (int I = 0; I < Tide::Twisted; ++I)
	{
		// The usual game is one wide button below the twelve.
		const int K = I - 1;
		const FVector2f At = I ? FVector2f(X+114+572*(K%3),188+183*(K/3)) : FVector2f(X+674,930), Size = I ? FVector2f(544,166) : FVector2f(572,100);
		const FName Id(*FString::Printf(TEXT("Rule%d"),I));
		if (M.On(Id)) P.FocusRing(At,Size);
		P.Plate(Twist == I ? EPlate::Mustard : I ? EPlate::Navy : EPlate::Cream,At,Size);
		const FLinearColor C = Twist == I || !I ? Ink : Cream;
		if (I)
		{
			const bool bHas = (Medals[Island] >> I) & 1;
			P.Circle(At+FVector2f(70,83),42,bHas ? Mustard : Hex(0x0E1B28,.7f),5,bHas ? Ink : Hex(0x5B7288));
			P.Star(At+FVector2f(70,83),25,bHas ? Cream : Hex(0x5B7288));
			Fitted(P,UTF8_TO_TCHAR(Tide::Twists[I].Name),At+FVector2f(134,22),385,EFont::Sign,33,C,EAlign::Left);
			P.Wrapped(UTF8_TO_TCHAR(Tide::Twists[I].Line),At+FVector2f(134,70),385,EFont::Bold,26,C,1.08f);
		}
		else P.Text(TEXT("The usual game"),At+FVector2f(286,26),EFont::Sign,36,C,EAlign::Center);
		M.Add(Id,At,Size,[this,&M,I] { Twist = I; bRules = false; M.Sound(TEXT("ui_click"),3); M.Spots.Focus("StartTide"); },true);
	}
	M.Button(P,"Back",EPlate::Cream,{X+33,28},{200,71},TEXT("Back"),30,[this,&M] { Back(M); },nullptr,true);
}

void FTideBoard::Panel(SMenuScreens& M, FPainter& P, float X)
{
	const float Left = X+1484;
	P.Plate(EPlate::Navy,{Left,14},{419,1052});
	const auto More = [&]
	{
		static const TCHAR* Next[] = { TEXT("More towers   >"), TEXT("Heroes   >"), TEXT("<   First towers") };
		M.Button(P,"More",EPlate::Teal,{Left+23,935},{373,86},Next[Page],29,[this] { Page = (Page+1)%3; Tool = -1; },nullptr,true);
	};
	if (Page == 2)
	{
		P.Text(TEXT("Heroes"),{Left+210,22},EFont::Sign,45,Mustard,EAlign::Center);
		P.Text(Game.Wave ? TEXT("Yours is out there already") : TEXT("Who drives for you today?"),{Left+210,72},EFont::Bold,22,Cream,EAlign::Center);
		for (int I = 0; I < Tide::Heroes; ++I)
		{
			const Tide::Hero& H = Tide::Cast[I];
			const FVector2f Pos(Left+21,122+I*88), Size(377,80);
			const FName Id(*FString::Printf(TEXT("Hero%d"),I));
			const bool bKnown = Known(I), bHere = Game.Hired() >= 0 && Game.Towers[Game.Hired()].Star == I, Can = bKnown && (bHere || !Game.Wave);
			if (M.On(Id)) P.FocusRing(Pos,Size);
			P.Plate(bHere ? EPlate::Mustard : Can ? EPlate::Cream : EPlate::Off,Pos,Size);
			P.Standing(UTF8_TO_TCHAR(H.Art),Pos+FVector2f(12,6),{84,70},bKnown ? FLinearColor::White : FLinearColor(.12f,.14f,.19f));
			const FLinearColor C = Can ? Ink : Cream;
			Fitted(P,UTF8_TO_TCHAR(H.Name),Pos+FVector2f(108,11),250,EFont::Sign,25,C,EAlign::Left);
			P.Text(bKnown ? FString(bHere ? TEXT("Drives today") : TEXT("Free")) : FString::Printf(TEXT("Win on %d more"),I-2-Wins()),Pos+FVector2f(108,42),EFont::Black,24,C);
			M.Add(Id,Pos,Size,[this,&M,I] { Pick(Tide::Kinds+I); Grabbed = M.MouseAt; },true);
		}
		More();
		return;
	}
	P.Text(Game.Rule().Most ? FString::Printf(TEXT("Crew  %d / %d"),Game.Built(),Game.Rule().Most) : FString(TEXT("Towers")),{Left+210,39},EFont::Sign,45,Mustard,EAlign::Center);
	int Hovered = -1;
	for (int J=0; J<8; ++J)
	{
		const int Type = Page*8 + J;
		if (Type >= Tide::Kinds) break;
		const auto& K = Tide::Kits[Type];
		const FVector2f Pos(Left+21+J%2*195,125+J/2*196), Size(181,182);
		const FName Id(*FString::Printf(TEXT("TideKit%d"),Type));
		const bool Allowed = Game.Allows(Type) && Open(Type), Can = Allowed && !Game.Crowded() && Game.Afford(Game.Cost(Type));
		if (M.On(Id) || (Type == Fresh && FreshFor > 0)) P.FocusRing(Pos,Size);
		P.Plate(Tool==Type ? EPlate::Mustard : Can ? EPlate::Cream : EPlate::Off,Pos,Size);
		P.Standing(Art(Type),Pos+FVector2f(23,8),{135,101},Allowed ? FLinearColor::White : FLinearColor(.2f,.22f,.27f));
		const FLinearColor C = Can ? Ink : Cream;
		Fitted(P,UTF8_TO_TCHAR(K.Name),Pos+FVector2f(90,111),146,EFont::Sign,21,C);
		if (Allowed) for (int Side = 0; Side < 2; ++Side) TowerSigns::Draw(P,Tide::Guides[Type].Sign[Side],Pos+FVector2f(Side ? 161 : 21,24),14);
		if (M.On(Id)) Hovered = Type;
		P.Text(Allowed ? FString::Printf(TEXT("%d XP"),Game.Cost(Type)) : FString(Open(Type) ? TEXT("Day off") : TEXT("Later")),Pos+FVector2f(90,138),EFont::Black,25,C,EAlign::Center);
		M.Add(Id,Pos,Size,[this,&M,Type] { Pick(Type); Grabbed = M.MouseAt; },true);
	}
	More();
	if (Hovered < 0 && Tool < 0 && FreshFor > 0) Hovered = Fresh;
	if (Hovered >= 0) Explain(P,Hovered,{Left-16,150+float(Hovered%8/2)*196+91},true);
}

/** After a loss: what would have helped against those who got through. */
FString FTideBoard::Advice() const
{
	// Whoever has a fortune left doesn't need to hear about the rider first.
	if (Game.Coins >= 300 && !Game.Crowded()) return FString::Printf(TEXT("You still had %s XP to spend. Another tower or a big upgrade could have held them."),*Number(Game.Coins));
	int Most = 0, Who = -1;
	for (int I = 0; I < Tide::Riders; ++I) if (Leaks[I] > Most) { Most = Leaks[I]; Who = I; }
	if (Who == Tide::Surfer || Who == Tide::Kid || Who < 0) return TEXT("Soak them with a water cannon just before a lightning tower. Wet ones take double.");
	return FString::Printf(TEXT("%s:  %s"),UTF8_TO_TCHAR(Tide::Visitors[Who].Name),UTF8_TO_TCHAR(Tide::Visitors[Who].Tip));
}

void FTideBoard::Paint(SMenuScreens& M, FPainter& P)
{
	const float X = (M.W-1920)*.5f;
	if (bSetup) { Choose(M,P,X); return; }
	if (Eye && Game.Finished() && Ended < 0)
	{
		// The end belongs to the tank: nothing but a line of big words, and a click goes on to the page.
		const float In = FMath::Clamp((Ended+3.3f)*3,0.f,1.f), Out = FMath::Clamp(-Ended*4,0.f,1.f);
		if (In > 0) P.Faded(Out).Text(Game.State == Tide::Phase::Won ? (Island == Tide::Throne ? TEXT("All the sea is yours!") : TEXT("The tank is safe!")) : TEXT("There goes the tank!"),{M.W*.5f,870+60*(1-In)},EFont::Black,FMath::Max(8.f,96*(In < 1 ? In*1.12f : 1.f)),Game.State == Tide::Phase::Won ? Mustard : Cream,EAlign::Center,10);
		M.Add("Island",{0,0},{M.W,1080},[this] { if (Ended > -3) Ended = -.01f; },true);
		return;
	}
	SheetWide = M.W;
	Over3D = Eye && !bWheel && Tool < 0 && !bStick && !P.bPad && !Game.Finished() && M.MouseAt.Y > 112 && M.MouseAt.Y < Rim-10 ? Towering(M.MouseAt) : -1;
	const bool bRaces = Game.Race.Driving() || (RaceOver > 0 && Game.State == Tide::Phase::Ready);
	if (Eye && bRaces && !bThrough) {} // the real car is down there, and everything written over the island would be in its way
	else if (Eye) { Eye->Over(*this,P); ++P.Layer; }
	else
	{
		P.Fill({0,0},{M.W,M.H},Navy);
		const FPainter Scene = P.Group({X,0},{1920,1080});
		Board(Scene);
		P.Layer = Scene.Layer;
	}
	if (const EAsk Now = Asks(); Now != EAsk::Nothing) { if (Now == EAsk::Prize) Prizes(M,P); else Talents(M,P); return; }
	if (bRaces) { RaceHud(M,P); return; }
	if (bCourses) { RaceCards(M,P); return; }
	const bool Over = Game.Finished() && Ended >= 0;
	const bool bLow = Below();
	bCovered = false;
	if (!Over) M.Add("Island",bLow ? FVector2f(0,113) : FVector2f(X+35,113),bLow ? FVector2f(M.W,Rim-119) : FVector2f(1410,848),[this,&M] { if (bWheel) return; PointAt(M); Place(M); },true);
	// The real level has everything along the top, from edge to edge.
	const float X0 = bLow ? 0.f : X;
	const auto Bar = [this,&M,&P,X0,Over](FName Id, float Start, float Width, EPlate Kind, const FString& Words, TFunction<void()> Act)
	{
		if (!Over) M.Button(P,Id,Kind,{X0+Start,19},{Width,78},Words,32,MoveTemp(Act),nullptr,true);
	};
	if (!bWheel) Bar("LeaveTide",bLow ? 20 : 26,bLow ? 122 : 158,EPlate::Cream,TEXT("Back"),[this,&M] { Selected=Tool=-1; bMerge=false; Back(M); });
	const FVector2f Purse(bWheel ? 20.f : bLow ? 154.f : X+205,19);
	const float PurseWide = bLow ? 366 : 447;
	P.Plate(EPlate::Navy,Purse,{PurseWide,78});
	P.Image(TEXT("tank-face-calm"),Purse+FVector2f(14,9),{72,58});
	P.Text(FString::FromInt(Game.Life),Purse+FVector2f(92,12),EFont::Black,41,Game.Life*4<=Game.Full?Red:Cream);
	Fitted(P,FString::Printf(TEXT("%s XP"),*Number(Game.Coins)),Purse+FVector2f(PurseWide-20,12),PurseWide-190,EFont::Black,41,Mustard,EAlign::Right);
	const float End = M.W-20;
	if (bLow && !Over && !bWheel) Wave(M,P,{532,15},{FMath::Min(End-650-544,830.f),86});
	if (!bWheel) Bar("Fast",bLow ? End-638 : 671,bLow ? 92 : 125,EPlate::Navy,FString::Printf(TEXT("%dx"),Speed),[this] { Speed=Speed%3+1; });
	if (!bWheel) Bar("Auto",bLow ? End-536 : 814,bLow ? 172 : 197,bAuto?EPlate::Teal:EPlate::Navy,bAuto?TEXT("Auto on"):TEXT("Auto off"),[this] { bAuto=!bAuto; });
	if (!Over && Undone.Num() && Game.State == Tide::Phase::Ready)
	{
		const FKeyName Back_{ FGameSettings::Get().Hint(EAct::Undo).Key, TEXT("LT") };
		M.Button(P,"Undo",EPlate::Navy,{(bLow ? 20.f : X+26),112},{196,58},TEXT("Undo"),25,[this,&M] { Undo(M); },bTouch ? nullptr : &Back_,true);
	}
	const bool Ready = Game.State == Tide::Phase::Ready;
	const FString Go = Ready ? FString::Printf(TEXT("Start wave %d"),Game.Wave+1) : bPaused ? FString(TEXT("Resume")) : Game.Endless || Game.Wave > Game.Last() ? FString::Printf(TEXT("Pause   wave %d"),Game.Wave) : FString::Printf(TEXT("Pause   %d / %d"),Game.Wave,Game.Last());
	// The very first steps come before anything else there is to say, with a ring around what to press.
	const int First = Game.Wave || bWheel || Tool >= 0 || Toast > 0 || Over ? 0 : Bare() ? 1 : Ready && Selected < 0 ? 2 : 0;
	const float Beat = 5*float(FMath::Sin(M.Now*5));
	if (First == 2) P.FocusRing({(bLow ? End-352 : X+1030)-Beat,19-Beat},{(bLow ? 352 : 419)+2*Beat,78+2*Beat});
	if (!bWheel || Ready || bPaused) Bar("Send",bLow ? End-352 : 1030,bLow ? 352 : 419,EPlate::Mustard,Go,[this,&M] { Launch(M); });
	if (bLow && !Over && !bWheel) Tray(M,P);
	if (bWheel && !Over) WheelHud(M,P);
	if (!Over) RaceDoor(M,P);
	// In the real level this line only comes when there is something to say, just above the towers.
	bool bBoss = false;
	for (const auto& U : Game.Pack) bBoss |= U.Boss() && U.Health > 0;
	const float News = bBoss ? 204.f : 134.f; // under the bar of a boss
	// A low tower's card would lie over half of it, so then it goes up there.
	const float LX = bLow ? M.W*.5f-509 : X+25;
	const bool bUnder = bLow && Selected >= 0 && CardEnd.Y > Rim-98 && CardEnd.X > LX && CardEnd.X-575 < LX+1018;
	const float LY = !bLow ? 973.f : bUnder ? News : Rim-98;
	const bool bCardUp = Card >= 0 && !bWheel && !First && Toast <= 0 && Tool < 0 && !Over;
	// At the wheel only the news, up where it hides neither the car nor the crowd.
	if (bWheel && Toast > 0 && Entering <= 0 && !Over)
	{
		const float Wide = FMath::Min(Measure(Message,Font(EFont::Sign,36)).X+70,980.f);
		P.Plate(EPlate::Navy,{M.W*.5f-Wide*.5f,News},{Wide,74});
		Fitted(P,Message,{M.W*.5f,News+18},Wide-50,EFont::Sign,36,Mustard,EAlign::Center);
	}
	const bool bTaught = bLow && !bWheel && !bCovered && !Over && !First && Teach(M,P,{LX,LY});
	const bool bSays = bWheel || bTaught ? false : !bLow || (!bCovered && Entering <= 0 && Falling <= 0 && !Over && (First || Toast > 0 || Tool >= 0 || bCardUp));
	if (bSays) P.Plate(EPlate::Navy,{LX,LY},{1018,88});
	const auto& Set = Game.Next();
	const FString Words = First == 1 ? FString(bLow ? TEXT("Pick a tower below") : TEXT("Pick a tower on the right")) : First == 2 ? FString(TEXT("Now start the wave")) : Toast > 0 ? Message : Tool >= 0 ? FString(TEXT("Place ")) + Called(Tool) :
		FString::Printf(TEXT("%s%s"),Ready?TEXT("Next: "):TEXT(""),UTF8_TO_TCHAR(Set.Name));
	if (!bSays) {}
	else if (bCardUp)
	{
		// Who is new, where it covers nothing. A tap puts it away.
		const Tide::Visitor& W = Tide::Visitors[Card];
		P.Image(RiderArt(Card),{LX+17,LY+6},{76,76});
		const FString Who = FString(Met & (1u << Card) ? TEXT("") : TEXT("New: ")) + UTF8_TO_TCHAR(W.Name);
		Fitted(P,Who,{LX+106,LY+25},236,EFont::Sign,30,Mustard,EAlign::Left);
		const FString Tip = UTF8_TO_TCHAR(W.Tip);
		P.Wrapped(Tip,{LX+359,LY+(Measure(Tip,Font(EFont::Bold,25)).X > 620 ? 12.f : 28.f)},632,EFont::Bold,25,Cream,1.03f);
		M.Add("Card",{LX,LY},{1018,88},[this] { Seen(); },false);
	}
	else
	{
		const float Coming = bLow ? 0.f : FMath::Min(int(Set.Coming.size()),5)*118.f;
		Fitted(P,Words,{LX+23,LY+6},936-Coming,EFont::Sign,30,Mustard,EAlign::Left);
		const auto Said = [&P](EAct A) { return FGameSettings::Get().Caption(A,P.bPad); }; // what the player made of the keys
		const FString Help = First == 1 ? TEXT("Then put it beside the road, where many surfers pass") : First == 2 ? TEXT("Or build one more first, while there is XP left") : Tool >= Tide::Kinds ? FString(UTF8_TO_TCHAR(Tide::Cast[Tool-Tide::Kinds].Line)) : Tool >= 0 ? (bTouch ? TEXT("Beside the road. Tap the card again to put it back") : TEXT("Beside the road. Right click puts it back")) : Game.Dry() >= 0 && Ready ? TEXT("The sea leaves this road dry for the next wave") :
			bTouch ? TEXT("Tap a tower to upgrade it") : P.bPad ? *FString::Printf(TEXT("%s %s Tower or upgrade   %s Place"),*Said(EAct::Path1),*Said(EAct::Path2),*Said(EAct::Accept)) : *FString::Printf(TEXT("%s to %s Tower   %s %s Upgrade   %s Undo   Space Wave"),*Said(EAct::Slot1),*Said(EAct::Slot10),*Said(EAct::Path1),*Said(EAct::Path2),*Said(EAct::Undo));
		Fitted(P,Help,{LX+23,LY+43},936-Coming,EFont::ExtraBold,27,Cream,EAlign::Left);
		for (int I = 0; !bLow && I < int(Set.Coming.size()) && I < 5; ++I)
		{
			const FVector2f At(LX+1005-Coming+I*118,LY+9);
			P.Image(RiderArt(Set.Coming[I].Type),At,{68,68});
			P.Text(FString::Printf(TEXT("%d"),Set.Coming[I].Count),At+FVector2f(66,24),EFont::Black,29,Cream);
			const int Who = Set.Coming[I].Type;
			if (!Over) M.Add(FName(*FString::Printf(TEXT("Who%d"),I)),At-FVector2f(6,6),{112,82},[this,Who] { const bool bUp = Card == Who; Seen(); if (!bUp) { Card = Who; CardLeft = 9; } },false);
		}
	}
	if (!Over)
	{
		// Whoever has an ability: one button for each kind, with how many of them are ready.
		int Shown = 0;
		TArray<const Tide::Rung*> Done;
		for (int N = 0; N < 2*int(Game.Towers.size()) && Shown < 9 && !bWheel; ++N)
		{
			const int I = N/2, Slot = N%2;
			const Tide::Rung* R = Game.Ability(I,Slot);
			if (!R || (Slot && Game.Towers[I].Star < 0) || Done.Contains(R)) continue;
			Done.Add(R);
			const auto Wait = [this,Slot](int J) { return Slot ? Game.Towers[J].Again : Game.Towers[J].Ready; };
			int Can = 0, Pick_ = I;
			for (int J = I; J < int(Game.Towers.size()); ++J) if (Game.Ability(J,Slot) == R)
			{
				Can += Wait(J) <= 0;
				if (Wait(J) < Wait(Pick_)) Pick_ = J;
			}
			const FVector2f At(bLow ? 20.f+Shown/5*104 : X+36+Shown*104,bLow ? Rim-108-Shown%5*100 : 871.f), Size(96,92);
			const FName Id(*FString::Printf(TEXT("Ability%d"),Shown++));
			const auto& A = Game.Towers[Pick_];
			if (M.On(Id)) P.FocusRing(At,Size);
			P.Plate(Can ? EPlate::Mustard : EPlate::Off,At,Size);
			// A hero's second trick has a picture of its own, or there would be the same face twice.
			static const TCHAR* Seconds[] = { TEXT("home-run"), TEXT("loud-speakers"), TEXT("seagull-swarm"), TEXT("personal-wave"), TEXT("crab-crew"), TEXT("snow-globe"), TEXT("ghost-army"), TEXT("tsunami") };
			P.Standing(Slot && A.Star >= 0 && A.Role >= 0 && A.Role < 8 ? FString(Seconds[A.Role]) : FString(ArtOf(A)),At+FVector2f(10,6),{76,74},Can ? FLinearColor::White : FLinearColor(.5f,.5f,.6f));
			if (!Can) P.Text(FString::FromInt(FMath::CeilToInt(Wait(Pick_))),At+FVector2f(48,26),EFont::Black,36,Cream,EAlign::Center,5);
			else if (A.Star >= 0) P.Star(At+FVector2f(80,20),10,Cream);
			else if (Can > 1) P.Text(FString::FromInt(Can),At+FVector2f(82,58),EFont::Black,26,Cream,EAlign::Center,5);
			M.Add(Id,At,Size,[this,&M,Pick_,Slot] { Unleash(M,Pick_,Slot); },true);
		}
		// Several of them share one row, so that they never cover the road.
		int Bosses = 0, Nth = 0;
		for (const auto& U : Game.Pack) Bosses += U.Boss() && U.Health > 0;
		Bosses = FMath::Min(Bosses,3);
		const float Long = Bosses < 2 ? 640.f : Bosses < 3 ? 440.f : 320.f, From = (bLow ? M.W*.5f : X+750) - (Bosses*Long + (Bosses-1)*28)*.5f;
		for (const auto& U : Game.Pack) if (U.Boss() && U.Health > 0 && Nth < Bosses)
		{
			const float L = From + Nth++*(Long+28);
			P.Bar({L,148},{Long,22},U.Health/U.Max,U.Soft > 0 ? Mustard : Red,8);
			P.Text(UTF8_TO_TCHAR(Tide::Visitors[U.Type].Name),{L+Long*.5f,112},EFont::Sign,Bosses < 2 ? 30 : 26,Cream,EAlign::Center,5);
			// Empty this one in time, and the move they are winding up for is off.
			if (U.Plan > 0 && U.GritFull > 0 && U.GritFull < 1e8f) P.Bar({L+Long*.19f,174},{Long*.62f,14},FMath::Clamp(U.Grit/U.GritFull,0.f,1.f),Mustard,6);
		}
		const FVector2f Sea(bLow ? M.W-320.f : X+1060,bLow ? Rim-86.f : 973.f), SeaBox(bLow ? 300.f : 389.f,bLow ? 72.f : 88.f);
		if (Game.Rule().Pure) P.Plate(EPlate::Navy,Sea,SeaBox), P.Text(TEXT("One life!"),Sea+FVector2f(SeaBox.X*.5f,SeaBox.Y*.5f-22),EFont::Sign,32,Red,EAlign::Center);
		else M.Button(P,"Horn",Game.Charge>=Game.SeaAt()?EPlate::Mustard:EPlate::Teal,Sea,SeaBox,Game.Charge>=Game.SeaAt()?TEXT("Backwash!"):FString::Printf(TEXT("Backwash  %d/%d"),Game.Charge,Game.SeaAt()),bLow ? 25 : 29,[this] { if (!Game.Ring()) Tell(FString::Printf(TEXT("Wash out %d surfers, then send the sea back!"),Game.SeaAt())); },nullptr,true);
		if (bLow && Game.Hired() >= 0) WheelButton(M,P,Sea-FVector2f(0,84),SeaBox);
		// What was won so far. Pointing at one says what it does.
		for (int I = 0, N = 0; I < Tide::Prizes; ++I) if (Game.Taken >> I & 1)
		{
			const FVector2f At((bLow ? 22.f : X+28)+N++*58,bWheel ? Rim-46 : 182);
			P.Circle(At+FVector2f(26,26),26,Navy,3,Cream);
			P.Image(UTF8_TO_TCHAR(Tide::Rewards[I].Art),At+FVector2f(5,5),{42,42});
			if (M.MouseAt.X >= At.X && M.MouseAt.X < At.X+52 && M.MouseAt.Y >= At.Y && M.MouseAt.Y < At.Y+52)
			{
				const FString Line = FString::Printf(TEXT("%s:  %s"),UTF8_TO_TCHAR(Tide::Rewards[I].Name),UTF8_TO_TCHAR(Tide::Rewards[I].Line));
				P.Plate(EPlate::Navy,{(bLow ? 22.f : X+28),At.Y+60},{Measure(Line,Font(EFont::Bold,25)).X+44,58});
				P.Text(Line,{(bLow ? 44.f : X+50),At.Y+74},EFont::Bold,25,Cream);
			}
		}
		Warn(M,P,X); ShowRing(P,X);
		if (bLow) { JobHud(M,P); BagHud(M,P); }
		if (!bLow) Panel(M,P,X);
		if (Game.Valid(Selected)) { ++P.Layer; Compare(M,P,bLow ? Rim : 1066,bLow ? M.W : X+1478); }
		return;
	}
	P.Fill({0,0},{M.W,M.H},Hex(0x07192B,.66f));
	const bool Won = Game.State == Tide::Phase::Won;
	if (Won) for (int I = 0; I < 90; ++I)
	{
		// Paper from both sides, thrown up and floating down. It goes on for a while and then thins out.
		static const uint32 Papers[] = { 0xE8472B, 0x0C939B, 0xF5A81C, 0xF05F8D, 0xFFF4D8 };
		const float Age = Ended-I%30*.09f, Side = I%2 ? 1.f : -1.f, Wild = float(I*37%100)/100;
		if (Age < 0 || Age > 6) continue;
		const FVector2f At(M.W*.5f+Side*(M.W*.5f-(260+520*Wild)*(1-FMath::Exp(-1.8f*Age)))+24*FMath::Sin(Age*3+I), 1080-(900+float(I*53%100)*3)*(1-FMath::Exp(-2.4f*Age))+95*Age*Age*(.5f+Wild*.5f));
		P.Group(At,{16,10},1,Age*260*Side+I*40.f,{.5f,.5f}).Fill({0,0},{16,10.f*FMath::Abs(FMath::Cos(Age*5+I))+1},Hex(Papers[I%5],FMath::Clamp(6-Age,0.f,1.f)),2);
	}
	P.Plate(EPlate::Rivets,{X+439,109},{1042,724});
	P.Text(Won ? (Island == Tide::Throne ? TEXT("The king bows out!") : TEXT("Tank you very much!")) : TEXT("The tank went surfing!"),{X+960,146},EFont::Sign,58,Mustard,EAlign::Center);
	P.Text(FString::Printf(TEXT("Wave %d     %s wipeout%s     %d %s left"),Game.Wave,*Number(Game.Popped),Game.Popped == 1 ? TEXT("") : TEXT("s"),Game.Life,Game.Life == 1 ? TEXT("life") : TEXT("lives")),{X+960,238},EFont::ExtraBold,31,Cream,EAlign::Center);
	// The three who did the most, the best one in the middle.
	TArray<int> Top;
	for (int I = 0; I < int(Game.Towers.size()); ++I) if (Game.Towers[I].Kills > 0) Top.Add(I);
	Top.StableSort([this](int A, int B) { return Game.Towers[A].Kills > Game.Towers[B].Kills; });
	for (int I = 0; I < Top.Num() && I < 3; ++I)
	{
		const auto& A = Game.Towers[Top[I]];
		const float Grow = I ? 1.f : 1.14f;
		const FVector2f C(X+960+(I == 0 ? 0.f : I == 1 ? -240.f : 240.f),370);
		P.Circle(C+FVector2f(0,26),46*Grow,I ? Teal : Mustard,4,Ink);
		P.Standing(ArtOf(A),C-FVector2f(62,72)*Grow,FVector2f(124,124)*Grow);
		P.Text(FString::Printf(TEXT("%s wipeout%s"),*Number(A.Kills),A.Kills == 1 ? TEXT("") : TEXT("s")),C+FVector2f(0,74),EFont::ExtraBold,25,Cream,EAlign::Center);
	}
	if (Won)
	{
		if (Game.Play)
		{
			P.Circle({X+960,508},38,Mustard,5,Ink); P.Star({X+960,508},24,Cream);
			P.Text(FString::Printf(TEXT("Medal: %s"),UTF8_TO_TCHAR(Game.Rule().Name)),{X+1012,490},EFont::Sign,31,Mustard);
		}
		else for (int I=0; I<3; ++I)
		{
			// One after another, each a little too big first.
			const float U = FMath::Clamp((Ended-.35f-I*.3f)/.35f,0.f,1.f);
			P.Star({X+864+I*96,515},35,Ink);
			if (I < StarsNow() && U > 0) P.Star({X+864+I*96,515},35*(U < .6f ? U/.6f*1.35f : 1.35f-.35f*(U-.6f)/.4f),Mustard,(1-U)*90);
		}
		P.Text(WonLine(),{X+960,550},EFont::Bold,29,Cream,EAlign::Center);
	}
	else { P.Text(TEXT("For next time"),{X+960,486},EFont::ExtraBold,27,Mustard,EAlign::Center); P.Wrapped(Advice(),{X+530,524},860,EFont::Bold,29,Cream,1.1f,EAlign::Center); }
	if (Ended < (Won ? 1.2f : .8f)) return;
	const int After = Won ? Following() : -1;
	if (After >= 0)
	{
		// A win leads on: to the next island of this difficulty, with its jobs in view before it starts.
		M.Button(P,"Onward",EPlate::Mustard,{X+505,614},{910,82},FString::Printf(TEXT("On to %s"),UTF8_TO_TCHAR(Tide::Islands[After].Name)),38,[this,&M,After] { Island = After; Shelf = After < Tide::Throne ? After/PerPage : Shelf; bSetup = true; M.Spots.Focus("StartTide"); },nullptr,true);
		EndShells(M,P,X);
		M.Button(P,"Endless",EPlate::Cream,{X+505,714},{294,90},TEXT("Keep going"),28,[this,&M] { GoOn(M); },nullptr,true);
		M.Button(P,"Again",EPlate::Cream,{X+813,714},{294,90},TEXT("Play again"),28,[this,&M] { Begin(Island,Level,Game.Play); },nullptr,true);
		M.Button(P,"Islands",EPlate::Teal,{X+1121,714},{294,90},TEXT("Pick an island"),28,[this,&M] { bSetup = true; M.Spots.Focus("StartTide"); },nullptr,true);
		return;
	}
	if (Won) M.Button(P,"Endless",EPlate::Cream,{X+505,612},{910,76},TEXT("Keep going, for as long as it holds"),30,[this,&M] { GoOn(M); },nullptr,true);
	else if (Lost.Len()) M.Button(P,"Retry",EPlate::Cream,{X+505,612},{910,76},TEXT("Try that wave again, for one star at most"),30,[this,&M] { TryAgain(M); },nullptr,true);
	EndShells(M,P,X);
	M.Button(P,"Again",EPlate::Mustard,{X+505,714},{438,90},TEXT("Play again"),36,[this,&M] { if (Day >= 0) StartDay(M); else Begin(Island,Level,Game.Play); },nullptr,true);
	M.Button(P,"Islands",EPlate::Teal,{X+977,714},{438,90},TEXT("Pick an island"),34,[this,&M] { bSetup = true; M.Spots.Focus("StartTide"); },nullptr,true);
}
