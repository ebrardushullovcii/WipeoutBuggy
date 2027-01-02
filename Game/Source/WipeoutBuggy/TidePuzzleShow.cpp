// Puzzles: the page with all of them, what stands beside the board while one is open, and what comes after it.
#include "TideArt.h"
#include "TideCurses.h"
#include "TidePuzzles.h"
#include "TideShape.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "TunePanel.h"
#include "TuneMenu.h"

using namespace Sign;
using TideArt::Fitted;

namespace TidePuzzleShowLocal
{
	static MenuKit::FSpring Lift[64];
	int All() { return int(Tide::Puzzles.size()); }
	/** How far the last try of a puzzle came, because that tells more than that it failed. */
	static int TriedOn = -1, TriedOut = 0;
	int Crowded(const Tide::Puzzle& Z) { int N = 0; for (const auto& W : Z.Waves) for (const Tide::Group& G : W) N += G.Count; return N; }
	void Stars(const FPainter& P, FVector2f Middle, int Have, float Radius, const FLinearColor& Dark)
	{
		for (int S = 0; S < 3; ++S) P.Star(Middle+FVector2f(float(S-1)*Radius*2.3f,0),Radius,S < Have ? Mustard : Dark);
	}
	/** How much more the surfers of this puzzle take than usual ones. Empty when they are as always. */
	FString Tough(const Tide::Puzzle& Z)
	{
		static const TCHAR* Times[] = { TEXT("three"), TEXT("four"), TEXT("five"), TEXT("six"), TEXT("seven"), TEXT("eight"), TEXT("nine"), TEXT("ten"), TEXT("eleven"), TEXT("twelve") };
		const float H = Z.Health;
		if (H >= 2.5f) { const int N = FMath::RoundToInt(H); return FString::Printf(TEXT("%s times as tough"),N <= 12 ? Times[N-3] : *FString::FromInt(N)); }
		return H >= 1.75f ? TEXT("twice as tough") : H >= 1.25f ? TEXT("half as tough again") : H >= .85f ? TEXT("") : H >= .6f ? TEXT("a bit softer than usual") : H >= .42f ? TEXT("half as tough") : H >= .29f ? TEXT("a third as tough") : H >= .22f ? TEXT("a quarter as tough") : TEXT("a fifth as tough");
	}
	/** Where a place on the board lies on the postcard of its island, from 0 to 1. The same camera as "card" in TideLandTest.cpp, and how the card was cut out of it. */
	FVector2f OnCard(const Tide::Shape& Land, Tide::Point At)
	{
		constexpr float Down = 52*UE_PI/180, Far = 432;
		const float S = FMath::Sin(Down), C = FMath::Cos(Down), Wide = FMath::Tan(15*UE_PI/180);
		const float North = (535-At.Y)*Tide::Shape::Metre+C*Far, East = (At.X-742)*Tide::Shape::Metre, Up = Land.Land(At)-S*Far, Deep = North*C-Up*S;
		return { .475f+.5547f*East/Deep/Wide, .477f-.5547f*560/352*(North*S+Up*C)/Deep/Wide };
	}
	/** Who comes, wave by wave. */
	float Crowd(const FPainter& P, const Tide::Puzzle& Z, FVector2f At, bool bBeside = false, float Wide = 480)
	{
		for (size_t W = 0; W < Z.Waves.size(); ++W)
		{
			float X = At.X;
			if (Z.Waves.size() > 1) { P.Text(FString::Printf(TEXT("%d."),int(W)+1),{X,At.Y+14},EFont::Black,26,Mustard); X += 40; }
			for (const Tide::Group& G : Z.Waves[W])
			{
				P.Image(TideArt::RiderArt(G.Type),{X,At.Y},{52,52});
				P.Text(FString::FromInt(G.Count),{X+56,At.Y+12},EFont::Black,27,Cream);
				X += 62+Measure(FString::FromInt(G.Count),Font(EFont::Black,27)).X+12;
			}
			if (bBeside) MenuKit::Fitted(P,Tough(Z),{X,At.Y+12},Wide-X+At.X,EFont::Bold,27,Mustard);
			At.Y += 56;
		}
		return At.Y;
	}
	float Curses(const FPainter& P, const Tide::Puzzle& Z, FVector2f At, float Wide)
	{
		for (const auto& [C, Rank] : Z.Hexes)
		{
			P.Circle(At+FVector2f(24,24),24,Red,3,Cream);
			P.Image(UTF8_TO_TCHAR(Tide::Hexes[int(C)].Art),At+FVector2f(6,5),{36,36});
			P.Wrapped(UTF8_TO_TCHAR(Tide::Hexes[int(C)].Line[Rank-1]),At+FVector2f(60,2),Wide-60,EFont::Bold,22,Cream,1.05f);
			At.Y += 58;
		}
		return At.Y;
	}
}

int FTideBoard::PuzzlesWon() const { int N = 0; for (const uint8 S : Solved) N += S > 0; return N; }

/** There are always five to choose from, so one hard one never holds anybody up. */
bool FTideBoard::PuzzleOpen(int Which) const
{
	if (bAll || (Solved.IsValidIndex(Which) && Solved[Which])) return true;
	int Unsolved = 0;
	for (int I = 0; I < Which; ++I) Unsolved += !Solved.IsValidIndex(I) || !Solved[I];
	return Unsolved < 5;
}

int FTideBoard::FreshPuzzle() const
{
	for (int I = 0; I < TidePuzzleShowLocal::All(); ++I) if (!Solved.IsValidIndex(I) || !Solved[I]) return I;
	return Puzzling;
}

void FTideBoard::StartPuzzle(SMenuScreens& M, int Which)
{
	if (Which < 0 || Which >= TidePuzzleShowLocal::All()) return;
	Day = -1;
	if (Usual < 0) { Usual = Island; UsualLevel = Level; }
	Begin(Tide::Puzzles[Which].Map,1,0,77,0);
	Riddle = Puzzling = Which;
	Tide::Lay(Game,Tide::Puzzles[Which]);
	Greets = -1; Tried.clear(); Fails = 0; bHint = false; Spare = 0;
	// It stands there again as it was left.
	if (const auto Had = Plans.find(Which); Had != Plans.end()) { Tried = Had->second; PlanPuzzle(); }
	M.Sound(TEXT("ui_select"),3);
}

void FTideBoard::KeepPlan()
{
	if (bPretend || Game.Wave || Game.State != Tide::Phase::Ready) return;
	Tide::Answer Now = Tide::Built(Game,Tide::Puzzles[Riddle]);
	if (Now.empty()) Plans.erase(Riddle); else Plans[Riddle] = std::move(Now);
	Write();
}

FString FTideBoard::PlansLine() const
{
	FString Line;
	for (const auto& [Which, Plan] : Plans) for (const Tide::Post& O : Plan)
		Line += FString::Printf(TEXT("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d;"),Which,O.Pad,O.Type,O.A,O.B,O.Merge,O.MateType,O.MateA,O.MateB,O.Look);
	return Line;
}

/** A plan that doesn't fit its puzzle any more is left out. */
void FTideBoard::RecallPlans(const FString& Line)
{
	Plans.clear();
	TArray<FString> All; Line.ParseIntoArray(All,TEXT(";"));
	for (const FString& One : All)
	{
		TArray<FString> N; One.ParseIntoArray(N,TEXT(","));
		if (N.Num() != 10) continue;
		int V[10]; for (int I = 0; I < 10; ++I) V[I] = FCString::Atoi(*N[I]);
		if (V[0] >= 0 && V[0] < int(Tide::Puzzles.size())) Plans[V[0]].push_back({ V[1],V[2],V[3],V[4],V[5],V[6],V[7],V[8],V[9] });
	}
	std::erase_if(Plans,[](const auto& Kept_)
	{
		const Tide::Puzzle& Z = Tide::Puzzles[Kept_.first];
		const auto Fits = [&Z](int Type, int A, int B) { return Type >= 0 && Type < Tide::Kinds && (Z.Kinds >> Type & 1) && A >= 0 && B >= 0 && A <= Z.Roof && B <= Z.Roof; };
		for (const Tide::Post& O : Kept_.second)
			if (O.Pad < 0 || O.Pad >= int(Z.Pads.size()) || !Fits(O.Type,O.A,O.B) || O.Merge < -1 || O.Merge >= Tide::Merges || O.Look < -1 || O.Look > 3 || (O.Merge >= 0 && !Fits(O.MateType,O.MateA,O.MateB))) return true;
		return Tide::CostOf(Kept_.second) > Z.Purse;
	});
}

bool FTideBoard::SendPuzzle(SMenuScreens& M)
{
	const Tide::Puzzle& Z = Tide::Puzzles[Riddle];
	const Tide::Answer Now = Tide::Built(Game,Z);
	if (Now.empty()) { Tell(TEXT("Nobody is standing there yet")); M.Sound(TEXT("ui_denied"),2); return false; }
	Tried = Now;
	Tide::Raise(Game,Z,Now);
	++Games;
	Spare = Game.Coins;
	Game.More.bFixed = true;
	Undone.Reset(); Selected = Tool = -1; bMerge = bPaused = false; Toast = Delay = 0;
	if (!Game.Send()) return false;
	Play(M,TEXT("wave_start"),1,.6f);
	return true;
}

void FTideBoard::PlanPuzzle()
{
	Tide::Raise(Game,Tide::Puzzles[Riddle],Tried);
	++Games;
	Undone.Reset(); Selected = Tool = -1; bMerge = bPaused = false; Toast = Delay = Ended = 0;
}

bool FTideBoard::FollowPuzzle(SMenuScreens& M, float Dt)
{
	// The next wave comes by itself: there is nothing to do in between.
	if (Game.State == Tide::Phase::Ready && Game.Wave > 0) { if (Game.Send()) Play(M,TEXT("wave_start"),1,.6f); return true; }
	if (Game.State == Tide::Phase::Lost) { ++Fails; Play(M,TEXT("tank_burst"),1,.5f); return true; }
	if (Game.State != Tide::Phase::Won) return true;
	M.Sound(TEXT("unlock_new"));
	if (bPretend || bPlayful) return true; // helped along with F1
	if (Solved.Num() <= Riddle) Solved.SetNumZeroed(Riddle+1);
	Solved[Riddle] = FMath::Max<uint8>(Solved[Riddle],uint8(Tide::StarsFor(Tide::Puzzles[Riddle],Spare)));
	Write();
	return true;
}

void FTideBoard::ShowPads(const FPainter& P) const
{
	for (const Tide::Point A : Game.More.Pads)
	{
		if (!PadFree(A)) continue;
		const FVector2f At(A.X,A.Y);
		P.Circle(At,40,Mustard.CopyWithNewOpacity(Tool >= 0 ? .6f : .3f),6,Mustard);
		P.Fill(At-FVector2f(18,4),{36,8},Mustard,3); P.Fill(At-FVector2f(4,18),{8,36},Mustard,3);
	}
}

FString FTideBoard::PlacesLeft() const
{
	int Free = 0;
	for (const Tide::Point A : Game.More.Pads) Free += Game.Ground(A) == Tide::Site::Clear;
	return Free ? FString::Printf(TEXT("%d of %d places free"),Free,int(Game.More.Pads.size())) : FString(TEXT("Every place is taken"));
}

void FTideBoard::ShowPuzzles(SMenuScreens& M, FPainter& P, float X)
{
	namespace L = TidePuzzleShowLocal;
	if (!L::All()) return;
	Puzzling = FMath::Clamp(Puzzling,0,L::All()-1);
	if (!M.bPointing) for (int I = 0; I < L::All(); ++I) if (M.On(FName(*FString::Printf(TEXT("Puzzle%d"),I)))) Puzzling = I;
	const Tide::Puzzle& Z = Tide::Puzzles[Puzzling];
	Frame(M,P,TEXT("Puzzles"),Z.Map);
	int Have = 0;
	for (const uint8 S : Solved) Have += S;
	MenuKit::Purse(P,M.W-30,22,FString(),Number(Have),TEXT("stars"),FString::Printf(TEXT("of %d"),L::All()*3),[](const FPainter& Q, FVector2f C, float R) { Q.Star(C,R,Mustard); });

	// ---- all of them, from easy to mean
	const float Room = M.W-34-624;
	const int Across = Room > 1150 ? 10 : 8, Rows = (L::All()+Across-1)/Across;
	const float Gap = 10, Wide = (Room-(Across-1)*Gap)/Across, Tall = (M.H-130-40-(Rows-1)*Gap)/Rows;
	for (int I = 0; I < L::All(); ++I)
	{
		const FName Id(*FString::Printf(TEXT("Puzzle%d"),I));
		const bool bOpen = PuzzleOpen(I), bHere = Puzzling == I;
		const int Got = Solved.IsValidIndex(I) ? Solved[I] : 0;
		const float Up = L::Lift[I%64].To(M.On(Id) ? 1.f : 0.f,M.Dt);
		const FVector2f At(34+float(I%Across)*(Wide+Gap)+M.ShakeOf(Id),130+float(I/Across)*(Tall+Gap)), Size(Wide,Tall);
		const FPainter Q = P.Group(At,Size,1+.05f*Up);
		if (M.On(Id)) Q.FocusRing({0,0},Size);
		Q.Plate(bHere ? EPlate::Mustard : Got ? EPlate::Teal : bOpen ? EPlate::Cream : EPlate::Navy,{0,0},Size);
		if (bOpen)
		{
			Q.Text(FString::FromInt(I+1),{Wide*.5f,Tall*.5f-46},EFont::Black,54,Got && !bHere ? Cream : Ink,EAlign::Center);
			MenuKit::Stars(Q,{Wide*.5f,Tall*.5f+32},11,Got,3,Got && !bHere);
		}
		else
		{
			Q.Text(FString::FromInt(I+1),{Wide*.5f,Tall*.5f-54},EFont::Black,42,Hex(0x8FA3B5),EAlign::Center);
			M.Lock(Q,{Wide*.5f,Tall*.5f+26},24);
		}
		P.Layer = Q.Layer;
		// The first press shows what it is, the second one starts it. With keys it shows as soon as one is there.
		M.Add(Id,At,Size,[this,&M,I,bOpen,Id]
		{
			if (!bOpen) { Puzzling = I; M.Shake(Id); return; }
			if (Puzzling == I) { StartPuzzle(M,I); return; }
			Puzzling = I; M.Sound(TEXT("ui_click"),3);
		},true);
	}

	// ---- the one that is chosen
	const bool bOpen = PuzzleOpen(Puzzling);
	const FVector2f Box(M.W-590,130), In = Box+FVector2f(34,20);
	const float Mid = Box.X+280;
	P.Plate(EPlate::Rivets,Box,{560,M.H-130-150});
	MenuKit::Fitted(P,UTF8_TO_TCHAR(Z.Name),{Mid,In.Y},492,EFont::Sign,48,Mustard,EAlign::Center);
	const FVector2f Shot(492,492*352/560.f), ShotAt(In.X,In.Y+70);
	MenuKit::Photo(P,Photo(Z.Map),ShotAt,Shot);
	static Tide::Shape Land; static int LandOf = -1;
	if (LandOf != Z.Map) { Land = Tide::Shape(); Land.Lay(Z.Map); LandOf = Z.Map; }
	++P.Layer;
	for (const Tide::Point A : Z.Pads)
	{
		const FVector2f C = ShotAt+L::OnCard(Land,A)*Shot;
		P.Circle(C,15,Mustard,4,Ink); P.Fill(C-FVector2f(7,2),{14,4},Ink,1); P.Fill(C-FVector2f(2,7),{4,14},Ink,1);
	}
	float Y = ShotAt.Y+Shot.Y+14;
	if (!bOpen) { P.Wrapped(TEXT("Solve one of the earlier ones first."),{In.X,Y+40},492,EFont::Bold,32,Cream,1.15f,EAlign::Center); return; }
	Y += P.Wrapped(UTF8_TO_TCHAR(Z.Ask),{In.X,Y},492,EFont::Bold,30,Cream,1.12f,EAlign::Center)+14;
	// How tough they are stands beside them, or below when there are several kinds.
	const bool bAlone = Z.Waves.size() == 1 && Z.Waves[0].size() == 1;
	Y = L::Crowd(P,Z,{In.X+10,Y},bAlone);
	if (const FString How = L::Tough(Z); !bAlone && How.Len()) { MenuKit::Fitted(P,TEXT("Each one is ")+How,{In.X+10,Y},480,EFont::Bold,27,Mustard); Y += 36; }
	// What it lends you.
	const float Shelf = M.H-150-58-92;
	if (Y+float(Z.Hexes.size())*58 < Shelf) L::Curses(P,Z,{In.X+10,Y+4},480);
	int Lent = 0, Nth = 0;
	for (int T = 0; T < Tide::Kinds; ++T) Lent += Z.Kinds >> T & 1;
	for (int T = 0; T < Tide::Kinds; ++T) if (Z.Kinds >> T & 1) P.Standing(TideArt::Art(T),{Mid-45+(float(Nth++)-float(Lent-1)*.5f)*94,Shelf},{90,84});
	for (int S = 3; S > 1; --S)
	{
		const FVector2f Row(In.X+6+float(3-S)*256,M.H-150-58);
		for (int N = 0; N < S; ++N) P.Star(Row+FVector2f(12+float(N)*25,14),11,Mustard);
		P.Text(FString::Printf(TEXT("%s XP left"),*Number(S == 3 ? Z.Three : Z.Two)),Row+FVector2f(14+float(S)*25,-2),EFont::ExtraBold,27,Cream);
	}
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	M.Button(P,"StartPuzzle",EPlate::Mustard,{M.W-590,M.H-134},{560,104},TEXT("Solve it"),44,[this,&M] { StartPuzzle(M,Puzzling); },&Key,false);
}

void FTideBoard::PuzzleHud(SMenuScreens& M, FPainter& P, float X)
{
	namespace L = TidePuzzleShowLocal;
	if (Riddle < 0 || Game.Finished() || Game.State != Tide::Phase::Ready || Game.Wave) return;
	// The card of a tower would lie over it.
	if (Selected >= 0) return;
	const Tide::Puzzle& Z = Tide::Puzzles[Riddle];
	const float Wide = 430;
	const FVector2f At(Below() ? 20.f : X+30,182);
	const FString Ask = UTF8_TO_TCHAR(Z.Ask), Hint = UTF8_TO_TCHAR(Z.Hint);
	const auto High = [Wide](const FString& Words) { return 27.f*FMath::CeilToFloat(Measure(Words,Font(EFont::Bold,25)).X*1.08f/(Wide-44)); };
	const float Lines = High(Ask), More = bHint ? High(Hint)+14 : 0, Waves = Z.Waves.size() > 1 ? float(Z.Waves.size())*56 : 0, Bad = float(Z.Hexes.size())*58, Hard = L::Tough(Z).Len() ? 34.f : 0.f, Last = L::TriedOn == Riddle ? 34 : 0;
	P.Plate(EPlate::Navy,At,{Wide,64+Lines+More+Waves+Bad+Hard+Last+132});
	Fitted(P,FString::Printf(TEXT("%d. %s"),Riddle+1,UTF8_TO_TCHAR(Z.Name)),At+FVector2f(22,14),Wide-44,EFont::Sign,33,Mustard,EAlign::Left);
	float Y = At.Y+60;
	P.Wrapped(Ask,{At.X+22,Y},Wide-44,EFont::Bold,25,Cream,1.06f);
	Y += Lines+8;
	if (Waves > 0) Y = L::Crowd(P,Z,{At.X+22,Y});
	if (Bad > 0) Y = L::Curses(P,Z,{At.X+22,Y+2},Wide-44);
	if (Hard > 0) { Fitted(P,TEXT("Each one is ")+L::Tough(Z),{At.X+22,Y},Wide-44,EFont::ExtraBold,24,Mustard,EAlign::Left); Y += Hard; }
	if (bHint) { P.Wrapped(Hint,{At.X+22,Y},Wide-44,EFont::Bold,25,Mustard,1.06f); Y += More; }
	if (Last > 0) { Fitted(P,FString::Printf(TEXT("Last try: %d of %d were out"),L::TriedOut,L::Crowded(Z)),{At.X+22,Y},Wide-44,EFont::ExtraBold,25,Hex(0xFF9C7A),EAlign::Left); Y += Last; }
	// What it takes, and what it would be now.
	for (int S = 3; S > 1; --S)
	{
		const FVector2f Row(At.X+22+float(3-S)*210,Y+6);
		const bool bYet = Game.Coins >= (S == 3 ? Z.Three : Z.Two);
		for (int N = 0; N < S; ++N) P.Star(Row+FVector2f(10+float(N)*22,13),10,bYet ? Mustard : Hex(0x5B7288));
		P.Text(FString::Printf(TEXT("%s XP left"),*Number(S == 3 ? Z.Three : Z.Two)),Row+FVector2f(8+float(S)*22,1),EFont::ExtraBold,22,bYet ? Cream : Hex(0x8FA3B5));
	}
	M.Button(P,"Hint",bHint ? EPlate::Navy : Fails > 2 ? EPlate::Mustard : EPlate::Teal,{At.X+20,Y+42},{Wide-40,54},bHint ? TEXT("Hide the hint") : TEXT("Give me a hint"),25,[this] { bHint = !bHint; },nullptr,true);
}

void FTideBoard::PuzzleEnd(SMenuScreens& M, FPainter& P, float X)
{
	namespace L = TidePuzzleShowLocal;
	const Tide::Puzzle& Z = Tide::Puzzles[Riddle];
	const float Mid = X+960;
	if (Game.State != Tide::Phase::Won)
	{
		P.Text(TEXT("One got through!"),{Mid,400},EFont::Black,96,Red,EAlign::Center,10);
		// Surfers who split or hide can make it more than came.
		L::TriedOn = Riddle; L::TriedOut = FMath::Min(Game.Popped,L::Crowded(Z)-1);
		P.Text(FString::Printf(TEXT("%d of %d were out. Your towers are still there, change something."),L::TriedOut,L::Crowded(Z)),{Mid,530},EFont::ExtraBold,36,Cream,EAlign::Center,5);
		M.Add("Again",{0,0},{M.W,1080},[this] { PlanPuzzle(); },true);
		return;
	}
	const int Got = Tide::StarsFor(Z,Spare);
	const float Top = (M.H-1080)*.5f;
	float Fall = 0, Sway = 0;
	if (!FGameSettings::Live.bCalm) Drop(Ended/.75f,Fall,Sway);
	const FPainter S = P.Group({Mid-500,Top-14+Fall},{1000,196},1,Sway,{.5f,-1.1f});
	S.Rope(120,0); S.Rope(862,0); S.Plate(EPlate::Rivets,{0,0},{1000,196});
	MenuKit::Fitted(S,TEXT("SOLVED!"),{500,22},910,EFont::Sign,86,Mustard,EAlign::Center);
	MenuKit::Fitted(S,FString::Printf(TEXT("%d. %s"),Riddle+1,UTF8_TO_TCHAR(Z.Name)),{500,130},910,EFont::Bold,34,Cream,EAlign::Center);
	P.Layer = S.Layer;
	const float Age = Ended, In = EaseOut(FMath::Clamp((Age-.45f)/.35f,0.f,1.f));
	const FVector2f A(Mid-420,Top+330+(1-In)*60);
	if (In > 0)
	{
		const FPainter Q = P.Faded(In);
		Q.Plate(EPlate::Navy,A,{840,366});
		Q.Text(Number(Spare),{Mid,A.Y+84},EFont::Black,108,Mustard,EAlign::Center);
		Q.Text(TEXT("XP left over"),{Mid,A.Y+210},EFont::ExtraBold,34,Cream,EAlign::Center);
		Q.Text(Got == 3 ? FString(TEXT("It hardly gets cheaper than that.")) : FString::Printf(TEXT("%s XP would be %s stars."),*Number(Got == 2 ? Z.Three : Z.Two),Got == 2 ? TEXT("three") : TEXT("two")),{Mid,A.Y+282},EFont::ExtraBold,32,Cream,EAlign::Center);
		P.Layer = Q.Layer;
		for (int I = 0; I < 3; ++I)
		{
			const float U = FMath::Clamp((Age-.8f-float(I)*.32f)/.24f,0.f,1.f), Full = I == 1 ? 70.f : 56.f;
			const FVector2f C(Mid+float(I-1)*142,A.Y-(I == 1 ? 12.f : -2.f));
			P.Star(C,Full+9,Ink); P.Star(C,Full,Hex(0x24384C));
			if (I < Got && U > 0) { P.Star(C,(Full+9)*(1+1.1f*(1-U)),Ink,(1-U)*70); P.Star(C,Full*(1+1.1f*(1-U)),Mustard,(1-U)*70); }
		}
	}
	// Not at once, or a key still held from building would choose.
	if (Age < 1.f) return;
	// The next one that isn't solved yet, or the one after this.
	int Next = -1;
	for (int I = 1; I < L::All() && Next < 0; ++I) { const int N = (Riddle+I)%L::All(); if (PuzzleOpen(N) && !(Solved.IsValidIndex(N) && Solved[N])) Next = N; }
	if (Next < 0) Next = (Riddle+1)%L::All();
	const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
	M.Button(P,"NextPuzzle",EPlate::Mustard,{Mid-420,Top+730},{840,108},FString::Printf(TEXT("Next:  %s"),UTF8_TO_TCHAR(Tide::Puzzles[Next].Name)),42,[this,&M,Next] { StartPuzzle(M,Next); },&Key,false);
	M.Button(P,"Again",EPlate::Cream,{Mid-420,Top+856},{410,84},Got < 3 ? TEXT("Do it cheaper") : TEXT("Try another way"),30,[this] { PlanPuzzle(); },nullptr,true);
	M.Button(P,"PuzzleList",EPlate::Cream,{Mid+10,Top+856},{410,84},TEXT("All puzzles"),30,[this,&M] { Back(M); },nullptr,true);
}

static FTunePageMaker PuzzlePage(TEXT("Tower Defense: puzzles"), 74, [](FTunePage& P, UTunePanel&)
{
	using namespace TidePuzzleShowLocal;
	P.Group = ETuneGroup::Modes;
	P.Number(TEXT("Which puzzle"),TEXT(""),NAME_None,1,1,FMath::Max(All(),1),0,[] { return FTideBoard::Live ? double(FTideBoard::Live->Puzzling+1) : 1.; },[](double V) { if (auto* B = FTideBoard::Live; B && B->Riddle < 0) B->Puzzling = int(V)-1; }).Starts(1).Live();
	P.Action(TEXT("Build a crew that solves it"),[]
	{
		auto* B = FTideBoard::Live;
		if (!B || B->Riddle < 0 || B->Game.Finished()) return;
		B->bPretend = true; B->Tried = Tide::Puzzles[B->Riddle].Best; B->PlanPuzzle();
	});
	P.Number(TEXT("Health of the surfers"),TEXT("%"),NAME_None,5,5,1500,0,
		[] { return FTideBoard::Live && FTideBoard::Live->Riddle >= 0 ? double(FTideBoard::Live->Game.More.Health*100) : 100.; },
		[](double V) { if (auto* B = FTideBoard::Live; B && B->Riddle >= 0) { B->bPretend = true; B->Game.More.Health = float(V*.01); } }).Starts(100).Live();
	P.Number(TEXT("How brightly the places to build shine"),TEXT("%"),"TidePlaces",10,0,100,0,[] { return double(FTideBoard::PadGlow); },[](double V) { FTideBoard::PadGlow = float(V); }).Starts(100);
	P.Action(TEXT("Forget all puzzle stars and plans"),[] { if (auto* B = FTideBoard::Live) { B->Solved.Reset(); B->Plans.clear(); B->Write(); } });
}, [](UWorld*) { return !Tide::Puzzles.empty(); });
