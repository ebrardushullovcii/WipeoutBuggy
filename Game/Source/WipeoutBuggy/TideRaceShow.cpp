// The races between the waves on the screen: the door to them, the three courses to choose from, and the clock, the next gate and the medal while somebody drives.
// The rules are in TideRace.cpp, and the real car and the gates on the island in TideRaceWorld.cpp.
#include "TideBoard.h"
#include "GameSettings.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "SignKit.h"
#include "TideArt.h"
#include "TideIslands.h"

using namespace Sign;
using namespace TideArt;

namespace TideRaceShowLocal
{
	const FLinearColor Metals[] = { FLinearColor(.35f,.4f,.45f), FLinearColor(.72f,.33f,.1f), FLinearColor(.72f,.77f,.83f), FLinearColor(1.f,.66f,.08f) };
	const TCHAR* const MetalNames[] = { TEXT("No medal"), TEXT("Bronze"), TEXT("Silver"), TEXT("Gold") };
	const TCHAR* const SpoilWords[] = { TEXT("Fills the Backwash"), TEXT("XP right away"), TEXT("The gates stay up for a wave and zap whoever walks through"), TEXT("All towers hurry when the next wave comes"), TEXT("Endless boost and a harder bumper for one wave") };
	FString Seconds(float S) { return S >= 60 ? FString::Printf(TEXT("%d:%05.2f"),int(S/60),FMath::Fmod(S,60.f)) : FString::Printf(TEXT("%.2f"),S); }
	void Medal(const FPainter& P, FVector2f C, float R, int Which)
	{
		P.Shape({ C+FVector2f(-R*.75f,-R*1.75f), C+FVector2f(-R*.1f,-R*1.75f), C+FVector2f(R*.35f,-R*.5f), C+FVector2f(-R*.3f,-R*.5f) },Which ? Red : Hex(0x42566B));
		P.Shape({ C+FVector2f(R*.75f,-R*1.75f), C+FVector2f(R*.1f,-R*1.75f), C+FVector2f(-R*.35f,-R*.5f), C+FVector2f(R*.3f,-R*.5f) },Which ? Teal : Hex(0x33465A));
		P.Circle(C,R,Metals[Which],FMath::Max(2.f,R*.12f),Ink);
		P.Star(C,R*.62f,Which ? Cream.CopyWithNewOpacity(.9f) : Hex(0x33465A));
	}
	/** So long medal and prize stay, in seconds: the car rolls out, the camera goes up, and the prize is still there when it arrives. */
	constexpr float AfterRace = 3.9f;
	/** What there is to win, as short as it gets. */
	const TCHAR* const SpoilShort[] = { TEXT("Backwash"), TEXT("XP"), TEXT("zap gates"), TEXT("faster towers"), TEXT("endless boost") };
	/** What the medal brings, in a few words. */
	FString Won(const Tide::Derby& R)
	{
		if (R.Best == Tide::Medal::None) return TEXT("It costs you nothing");
		switch (R.Prize[FMath::Max(R.Which,0)])
		{
		case Tide::Spoils::Sea: return R.Brought > 0 ? FString::Printf(TEXT("+%d for the Backwash"),R.Brought) : FString(TEXT("The Backwash has it already"));
		case Tide::Spoils::Purse: return R.Brought > 0 ? FString::Printf(TEXT("+%d XP"),R.Brought) : FString(TEXT("The XP is yours already"));
		case Tide::Spoils::Gates: return TEXT("The gates stay up and zap the next wave");
		case Tide::Spoils::Hurry: return FString::Printf(TEXT("Towers hurry for %d seconds"),2+3*R.Much);
		default: return TEXT("Endless boost in the next wave");
		}
	}
}
using namespace TideRaceShowLocal;

const Tide::Course* FTideBoard::Shown() const
{
	if (!bCourses || !Game.Race.Waits()) return nullptr;
	const auto& All = Tide::CoursesOn(Game.Map);
	return Looking >= 0 && Looking < int(All.size()) ? &All[Looking] : nullptr;
}

bool FTideBoard::StartRace(int Which)
{
	const int H = Game.Hired();
	if (H < 0) return false;
	Tide::Wheels Real;
	const bool bReal = RealCar != nullptr;
	if (bReal) Real = RealCar(Game.Towers[H].Star);
	if (!Game.LineUp(Which,bReal ? &Real : nullptr)) { Tell(TEXT("Your towers are in the way of that one")); return false; }
	Game.Race.bTowed = bReal;
	// What was bought before can't be taken back after a race, or the race could be too.
	Undone.Reset();
	bCourses = bPutBack = bMerge = bPaused = false; Selected = Tool = -1; Card = -1; Toast = 0; Pressed.Reset(); Held = FHeld();
	Robot = Tide::Pilot(); RaceHeard = -1; Gone = 1; RaceOver = 0; bRecord = false;
	if (!bReal) bWheel = true;
	return true;
}

void FTideBoard::RaceStep(SMenuScreens& M, float Dt)
{
	Tide::Derby& R = Game.Race;
	CoursesFor = bCourses ? CoursesFor+Dt : 0;
	if (bCourses && !R.Waits()) bCourses = false;
	if (R.Driving())
	{
		// Three, two, one in one sound, and a small one for every gate.
		if (RaceHeard != 0) { Play(M,TEXT("race_countdown"),0,.8f); RaceHeard = 0; }
		if (R.Next > Gone) { Gone = R.Next; Play(M,TEXT("xp_large"),3,.8f); }
		return;
	}
	if (R.Now != Tide::Derby::Stage::Over || RaceHeard == -2) { if (RaceOver > 0) RaceOver -= Dt; if (bAtCar && RaceOver > 0) RaceOver = FMath::Max(RaceOver,.9f); return; }
	if (RaceHeard == -1) return;
	// The moment it's over.
	RaceHeard = -2; RaceOver = AfterRace; Pressed.Reset();
	if (bWheel && !R.bTowed) { bWheel = false; Game.Park(); }
	Play(M,R.Last == Tide::Medal::None ? TEXT("race_finish_lose") : TEXT("race_finish_win"),0,.8f);
	const int Map = Game.Map, K = FMath::Clamp(R.Which,0,Tide::CoursesEach-1);
	if (R.Took > 0 && !bRobot && !bPretend) // in free play nothing counts
	{
		const int Time = FMath::RoundToInt(R.Took*100);
		bRecord = !Fastest[Map][K] || Time < Fastest[Map][K];
		if (bRecord) Fastest[Map][K] = Time;
		Shiny[Map][K] = FMath::Max(Shiny[Map][K],int(R.Last));
		Write();
	}
	Keep();
}

void FTideBoard::RaceDoor(SMenuScreens& M, FPainter& P)
{
	const Tide::Derby& R = Game.Race;
	if (bWheel || Game.State != Tide::Phase::Ready || !R.Lit() || (!R.Waits() && R.Best == Tide::Medal::None)) return;
	const bool bOpen = R.Waits();
	const FVector2f At(M.W*.5f-280,122), Size(560,84);
	if (bOpen) { const float Beat = 4*FMath::Sin(M.Now*4); if (R.Now == Tide::Derby::Stage::Offered) P.FocusRing(At-FVector2f(Beat,Beat),Size+FVector2f(Beat,Beat)*2); }
	if (!bOpen)
	{
		P.Plate(EPlate::Navy,At,Size); Medal(P,At+FVector2f(44,50),19,int(R.Best));
		Fitted(P,Won(R),At+FVector2f(312,27),460,EFont::Sign,28,Mustard);
		return;
	}
	static const FKeyName Key{ TEXT("X"), TEXT("LS") };
	M.Button(P,"Race",EPlate::Red,At,Size,FString(),32,[this,&M] { if (Game.Race.Best != Tide::Medal::None) StartRace(Game.Race.Which); else { bCourses = true; CoursesFor = 0; M.Spots.Focus("Course0"); } },nullptr,true);
	Medal(P,At+FVector2f(44,50),19,int(R.Best));
	// In one look: what there is to win, how long it takes and that it costs nothing.
	const auto& All = Tide::CoursesOn(Game.Map);
	const Tide::Wheels Car = RealCar && Game.Hired() >= 0 ? RealCar(Game.Towers[Game.Hired()].Star) : Tide::OwnWheels();
	const auto Gold = [&](int I) { return Tide::Lap(All[size_t(I)],Car)*Tide::Derby::Pars[0]*Game.Tune.Parole; };
	FString Top, Under;
	if (R.Best == Tide::Medal::None)
	{
		// A drawn island may have room for one or two courses only.
		const int N = int(All.size());
		float Least = 1.e6f, Most = 0;
		Top = TEXT("Race for ");
		for (int I = 0; I < N; ++I) { Top += FString(I == 0 ? TEXT("") : I+1 == N ? TEXT(" or ") : TEXT(", ")) + SpoilShort[int(R.Prize[I])]; Least = FMath::Min(Least,Gold(I)); Most = FMath::Max(Most,Gold(I)); }
		Under = FString::Printf(TEXT("%d to %d seconds, %d free %s"),FMath::FloorToInt(Least),FMath::CeilToInt(Most),R.Left,R.Left == 1 ? TEXT("try") : TEXT("tries"));
	}
	else
	{
		Top = FString::Printf(TEXT("Race again for %s"),R.Best == Tide::Medal::Bronze ? TEXT("silver or gold") : TEXT("gold"));
		Under = FString::Printf(TEXT("Gold is %s s, %d more %s"),*Seconds(R.Par[0] > 0 ? R.Par[0] : Gold(FMath::Clamp(R.Which,0,int(All.size())-1))),R.Left,R.Left == 1 ? TEXT("try") : TEXT("tries"));
	}
	Fitted(P,Top,At+FVector2f(312,12),460,EFont::Sign,32,Cream);
	Fitted(P,Under,At+FVector2f(312,51),460,EFont::Bold,22,Cream);
}

void FTideBoard::RaceCards(SMenuScreens& M, FPainter& P)
{
	const auto& All = Tide::CoursesOn(Game.Map);
	const Tide::Derby& R = Game.Race;
	const float Mid = M.W*.5f, Apart = 470, Age = CoursesFor;
	P.Fill({0,0},{M.W,M.H},Hex(0x0A1E33,.62f*FMath::Min(1.f,Age*4)));
	P.Text(TEXT("Pick a course"),{Mid,92},EFont::Black,80,Mustard,EAlign::Center,9);
	P.Text(FString::Printf(TEXT("Through all gates in time. You have %d %s, and losing costs nothing"),R.Left,R.Left == 1 ? TEXT("try") : TEXT("tries")),{Mid,196},EFont::ExtraBold,32,Cream,EAlign::Center,5);
	Tide::Wheels Car = RealCar && Game.Hired() >= 0 ? RealCar(Game.Towers[Game.Hired()].Star) : Tide::OwnWheels();
	for (int I = 0; I < int(All.size()); ++I)
	{
		const float U = FMath::Clamp((Age-.1f*float(I))*3.6f,0.f,1.f), Up = 1-FMath::Pow(1-U,3.f)*(1+2.2f*U);
		if (U <= 0) continue;
		const Tide::Course& C = All[I];
		const FVector2f Size(440,640), At(Mid+(float(I)-float(All.size()-1)*.5f)*Apart-220,270+420*(1-Up));
		const FName Id(*FString::Printf(TEXT("Course%d"),I));
		M.Button(P,Id,EPlate::Navy,At,Size,FString(),30,[this,I] { StartRace(I); },nullptr,true);
		if (M.On(Id)) Looking = I; // its gates stand on the island already
		// The island from above with the way through all gates.
		const FVector2f Map = At+FVector2f(22,24);
		const float Z = 396.f/318;
		Little(P,Game.Map,Map,Z);
		const auto Spot = [&](Tide::Point Q) { return Map+FVector2f(7+Q.X*.215f,41+(Q.Y-177)*.215f)*Z; };
		TArray<FVector2f> Way;
		for (const Tide::Point& Q : C.Line) Way.Add(Spot(Q));
		P.Line(Way,Ink,9); P.Line(Way,Mustard,5);
		for (int G = 0; G < int(C.Gates.size()); ++G) P.Line({ Spot(C.Gates[G].Post(0)), Spot(C.Gates[G].Post(1)) },G == 0 ? Green : G+1 == int(C.Gates.size()) ? Red : Cream,6);
		Fitted(P,UTF8_TO_TCHAR(C.Name),At+FVector2f(220,322),396,EFont::Sign,42,Mustard);
		const float Gold = Tide::Lap(C,Car)*Tide::Derby::Pars[0]*Game.Tune.Parole;
		Medal(P,At+FVector2f(60,416),17,3);
		P.Text(FString::Printf(TEXT("%s s"),*Seconds(Gold)),At+FVector2f(90,392),EFont::Black,32,Cream);
		if (Fastest[Game.Map][I]) { Medal(P,At+FVector2f(250,416),17,Shiny[Game.Map][I]); P.Text(FString::Printf(TEXT("You %s"),*Seconds(Fastest[Game.Map][I]*.01f)),At+FVector2f(278,396),EFont::ExtraBold,26,Cream); }
		const int Prize = int(R.Prize[I]);
		P.Fill(At+FVector2f(22,452),{396,164},Hex(0x0A1E33,.55f),14);
		Fitted(P,UTF8_TO_TCHAR(Tide::Loot[Prize].Name),At+FVector2f(220,464),372,EFont::Sign,32,Hex(0x4FD6CF));
		P.Wrapped(SpoilWords[Prize],At+FVector2f(40,512),360,EFont::Bold,26,Cream,1.05f,EAlign::Center);
	}
	M.Button(P,"NoRace",EPlate::Cream,{Mid-150,950},{300,74},TEXT("Not now"),32,[this] { bCourses = false; },nullptr,true);
}

void FTideBoard::RaceHud(SMenuScreens& M, FPainter& P)
{
	const Tide::Derby& R = Game.Race;
	const auto& G = R.Track.Gates;
	const float Mid = M.W*.5f;
	if (G.empty()) return;
	const bool bDrives = R.Driving();
	if (bDrives)
	{
		// The clock, and which medal it is still good for.
		const float T = FMath::Max(R.Clock,0.f);
		const int Metal = T <= R.Par[0] ? 3 : T <= R.Par[1] ? 2 : T <= R.Par[2] ? 1 : 0;
		P.Plate(EPlate::Navy,{Mid-210,19},{420,112});
		Medal(P,{Mid-152,88},24,Metal);
		P.Text(Seconds(T),{Mid+28,24},EFont::Black,58,Metal ? Cream : Red,EAlign::Center);
		if (Metal) { const float Before = Metal == 3 ? 0 : R.Par[2-Metal]; P.Bar({Mid-100,98},{286,14},1-(T-Before)/FMath::Max(R.Par[3-Metal]-Before,.1f),Metals[Metal],6); }
		else P.Text(TEXT("Keep going!"),{Mid+28,94},EFont::ExtraBold,21,Cream,EAlign::Center);
		P.Plate(EPlate::Navy,{M.W-250,19},{230,78});
		P.Text(FString::Printf(TEXT("Gate %d/%d"),FMath::Min(R.Next,int(G.size())-1),int(G.size())-1),{M.W-135,36},EFont::Sign,32,Mustard,EAlign::Center);
		// Against the best try so far, for a moment after each gate.
		if (const int N = int(R.Splits.size())-1; N > 0 && N < int(R.Ghost.size()) && R.Clock-R.Splits[N] < 1.6f)
		{
			const float Off = R.Splits[N]-R.Ghost[N];
			P.Text(FString::Printf(TEXT("%+.2f"),Off),{Mid,146},EFont::Black,52,Off <= 0 ? Green : Red,EAlign::Center,6);
		}
		if (bPaused) P.Text(TEXT("Paused. Press any button to drive on"),{Mid,330},EFont::Sign,52,Mustard,EAlign::Center,8);
		else if (R.Now == Tide::Derby::Stage::Ready || R.Clock < .8f)
		{
			const float Part = R.Clock < 0 ? FMath::Frac(-R.Clock) : 1-R.Clock;
			P.Faded(R.Clock < 0 ? 1.f : FMath::Clamp((.8f-R.Clock)*3,0.f,1.f)).Text(R.Clock < 0 ? FString::FromInt(FMath::CeilToInt(-R.Clock)) : FString(TEXT("Go!")),{Mid,330-30*Part},EFont::Black,FMath::Max(120.f,150+70*Part),Mustard,EAlign::Center,12);
		}
		// Where the next gate is: over it, or at the edge of the picture when it's behind or beside the car.
		if (R.Next < int(G.size()))
		{
			const Tide::Gate& Next = G[R.Next];
			const int H = Game.Hired();
			const Tide::Point Car = H >= 0 ? Game.Towers[H].Pos : Next.At;
			const float Far = Tide::Distance(Car,Next.At)*.12f;
			FVector2f On = Eye ? Eye->Spot(Next.At,1150) : FVector2f(-9999,-9999);
			float Turn = H >= 0 ? FMath::Atan2(Next.At.Y-Car.Y,Next.At.X-Car.X)-Game.Towers[H].Heading : 0;
			Turn = FMath::UnwindRadians(Turn);
			if (FMath::Abs(Turn) > .8f || (FMath::Abs(Turn) > .35f && (On.X < 90 || On.X > M.W-90)))
			{
				const float Side = Turn < 0 ? -1.f : 1.f;
				const FVector2f C(Mid+Side*(Mid-120),460+FMath::Sin(M.Now*9)*0);
				const float Push = 10*FMath::Abs(FMath::Sin(M.Now*7));
				P.Shape({ C+FVector2f(Side*(58+Push),0), C+FVector2f(Side*(-18+Push),-58), C+FVector2f(Side*(-18+Push),58) },Ink);
				P.Shape({ C+FVector2f(Side*(46+Push),0), C+FVector2f(Side*(-10+Push),-42), C+FVector2f(Side*(-10+Push),42) },Mustard);
			}
			else
			{
				On = FVector2f(FMath::Clamp(On.X,90.f,M.W-90),FMath::Clamp(On.Y,215.f,700.f));
				P.Shape({ On+FVector2f(-24,-26), On+FVector2f(24,-26), On+FVector2f(0,6) },Ink);
				P.Shape({ On+FVector2f(-17,-22), On+FVector2f(17,-22), On+FVector2f(0,0) },Mustard);
				P.Text(FString::Printf(TEXT("%d m"),FMath::RoundToInt(Far)),On+FVector2f(0,-62),EFont::Black,28,Cream,EAlign::Center,4);
			}
		}
	}
	else
	{
		// How it went, until the camera is back above the island.
		const int Metal = int(R.Last);
		const float In = FMath::Clamp((AfterRace-RaceOver)*3,0.f,1.f), Out = FMath::Clamp(RaceOver*3,0.f,1.f);
		// First how well it went. On the way up that fades, and what it brought is left, big and in the middle.
		const float Up = Metal ? FMath::SmoothStep(0.f,1.f,(AfterRace-1.5f-RaceOver)*2.5f) : 0.f;
		const FPainter F = P.Faded(Out*(1-Up));
		Medal(F,{Mid,300},70*(1+.25f*FMath::Sin(In*PI)),Metal);
		F.Text(Metal ? FString::Printf(TEXT("%s!"),MetalNames[Metal]) : R.Took > 0 ? FString(TEXT("Just too slow")) : FString(TEXT("Out of time")),{Mid,390},EFont::Black,92,Metal ? Mustard : Cream,EAlign::Center,10);
		if (R.Took > 0) F.Text(FString::Printf(TEXT("%s s%s"),*Seconds(R.Took),bRecord ? TEXT("   Your best ever!") : TEXT("")),{Mid,500},EFont::Black,48,Cream,EAlign::Center,7);
		if (R.Took > 0 && Metal < 3) F.Text(FString::Printf(TEXT("%s is %s s away"),MetalNames[Metal+1],*Seconds(R.Took-R.Par[2-Metal])),{Mid,566},EFont::ExtraBold,32,Cream,EAlign::Center,5);
		else if (Metal == 3) F.Text(TEXT("Even the gates are clapping"),{Mid,566},EFont::ExtraBold,32,Cream,EAlign::Center,5);
		if (Metal)
		{
			const FPainter Prize = P.Faded(Out);
			Prize.Text(Won(R),{Mid,620-220*Up},EFont::Sign,48+24*Up,Mustard,EAlign::Center,7);
		}
	}
	// The island from above, the way, and where the car is.
	const FVector2f At(24,1080-250), Size(372,226);
	P.Plate(EPlate::Navy,At,Size);
	const auto Spot = [&At](Tide::Point C) { return At+FVector2f(14+(C.X-40)*.243f,10+(C.Y-105)*.233f); };
	for (const Tide::Trail& Road : Game.Roads) { TArray<FVector2f> Way; for (float S = 0; S <= Road.Length; S += 24) Way.Add(Spot(Road.At(S))); P.Line(Way,Hex(0xC79A5B),9); }
	for (const Tide::Structure& S : Game.Towers) if (S.Star < 0) P.Circle(Spot(S.Pos),5,Hex(0x5C7892));
	TArray<FVector2f> Way; for (const Tide::Point& Q : R.Track.Line) Way.Add(Spot(Q));
	P.Line(Way,Cream.CopyWithNewOpacity(.55f),3);
	for (int I = 0; I < int(G.size()); ++I) P.Line({ Spot(G[I].Post(0)), Spot(G[I].Post(1)) },I < R.Next ? Green : I == R.Next ? Mustard : Cream,I == R.Next ? 7 : 4);
	if (const int H = Game.Hired(); H >= 0)
	{
		const Tide::Structure& T = Game.Towers[H];
		const FVector2f Car = Spot(T.Pos), Nose(FMath::Cos(T.Heading),FMath::Sin(T.Heading)), Side(-Nose.Y,Nose.X);
		P.Shape({ Car+Nose*15, Car-Nose*9+Side*9, Car-Nose*9-Side*9 },Mustard);
	}
	if (!bDrives) return;
	if (bTouch) M.Button(P,"QuitRace",EPlate::Cream,{20,19},{160,78},TEXT("Stop"),30,[this] { Game.Quit(); },nullptr,true);
	else
	{
		const FGameSettings& Set = FGameSettings::Get();
		const auto Name = [&Set,&P](EAct A) { const FKeyName K = Set.Hint(A); return FString(P.bPad ? K.Pad : K.Key); };
		P.Text(FString::Printf(TEXT("%s  Boost     %s  Drift     %s  Last gate     %s  Stop"),*Name(EAct::Boost),*Name(EAct::Drift),*Name(EAct::Reset),*Name(EAct::Menu)),{Mid,1080-60},EFont::ExtraBold,24,Cream,EAlign::Center,4);
	}
}
