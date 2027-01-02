// After the last wave: three prizes, each with a curse, the curses this game carries, and what it was all worth.
#include "TideBoard.h"
#include "TideCurses.h"
#include "GameSettings.h"
#include "TunePanel.h"
#include "TuneMenu.h"

using namespace Sign;

namespace TideCurseShowLocal
{
	FString Name(int Curse, int Rank) { return FString::Printf(TEXT("%s %s"),UTF8_TO_TCHAR(Tide::Hexes[Curse].Name),UTF8_TO_TCHAR(Tide::Roman(Rank))); }
	void Snug(const FPainter& P, const FString& Words, FVector2f At, float Wide, EFont Face, float Px, const FLinearColor& Color, EAlign Align)
	{
		const float Long = Measure(Words,Font(Face,Px)).X;
		P.Text(Words,At,Face,Long > Wide ? Px*Wide/Long : Px,Color,Align);
	}
}

void FTideBoard::Bargains(SMenuScreens& M, FPainter& P)
{
	namespace L = TideCurseShowLocal;
	const float Mid = M.W*.5f, Age = Dealt;
	const FVector2f Size(470,640);
	const float Apart = Size.X+34, Left = Mid-(Apart*3-34)*.5f;
	P.Fill({0,0},{M.W,M.H},Hex(0x0A1E33,.68f*FMath::Min(1.f,Age*4)));
	P.Text(Game.Wave <= Game.Last() ? FString(TEXT("Now it never ends")) : FString::Printf(TEXT("%d waves held!"),Game.Wave),{Mid,92},EFont::Black,80,Mustard,EAlign::Center,9);
	const bool bFirst = Game.Wave <= Game.Last(); // whoever is here for the first time has to hear what it is all for
	if (bFirst) P.Text(TEXT("From now on every wave you hold counts for your best score on this island."),{Mid,184},EFont::ExtraBold,32,Cream,EAlign::Center,5);
	P.Text(TEXT("Every prize brings a curse along. Which one can you live with?"),{Mid,bFirst ? 224.f : 196.f},EFont::ExtraBold,bFirst ? 30.f : 34.f,Cream,EAlign::Center,5);
	const EAct Slots[] = { EAct::Slot1, EAct::Slot2, EAct::Slot3 };
	for (int I = 0; I < 3; ++I)
	{
		const float U = FMath::Clamp((Age-.1f*float(I))*3.6f,0.f,1.f), Up = 1-FMath::Pow(1-U,3.f)*(1+2.2f*U);
		if (U <= 0) continue;
		const int Won = Game.Three[I], Curse = FMath::Clamp(Game.More.Offered[I],0,Tide::Curses-1), Rank = FMath::Min(Game.More.Ranks[Curse]+1,Tide::CurseTop);
		const bool bPrize = Won < Tide::Prizes;
		const FVector2f At(Left+float(I)*Apart,272+440*(1-Up));
		M.Button(P,FName(*FString::Printf(TEXT("Prize%d"),I)),EPlate::Navy,At,Size,FString(),30,[this,&M,I] { TakePrize(M,I); },nullptr,true);
		const float Middle = At.X+Size.X*.5f;
		const FVector2f C(Middle,At.Y+98);
		P.Circle(C,76,Teal,6,Ink);
		P.Image(bPrize ? UTF8_TO_TCHAR(Tide::Rewards[Won].Art) : TEXT("xp-star"),C-FVector2f(62,62+4*FMath::Sin(Age*2.4f+float(I))),{124,124});
		L::Snug(P,bPrize ? UTF8_TO_TCHAR(Tide::Rewards[Won].Name) : TEXT("A bag of XP"),{Middle,At.Y+184},Size.X-50,EFont::Sign,40,Mustard,EAlign::Center);
		P.Wrapped(bPrize ? FString(UTF8_TO_TCHAR(Tide::Rewards[Won].Line)) : FString::Printf(TEXT("%s XP, right now."),*Number(int(Tide::BagOfXp*FMath::Max(.2f,Game.Pay())))),{At.X+30,At.Y+238},Size.X-60,EFont::Bold,27,Cream,1.08f,EAlign::Center);
		// The other half of it.
		const FVector2f Low(At.X+14,At.Y+338);
		P.Plate(EPlate::Red,Low,{Size.X-28,286});
		P.Circle(Low+FVector2f(64,58),44,Ink,4,Cream);
		P.Image(UTF8_TO_TCHAR(Tide::Hexes[Curse].Art),Low+FVector2f(28,22),{72,72});
		L::Snug(P,L::Name(Curse,Rank),Low+FVector2f(124,34),Size.X-28-144,EFont::Sign,36,Cream,EAlign::Left);
		P.Wrapped(UTF8_TO_TCHAR(Tide::Hexes[Curse].Line[Rank-1]),Low+FVector2f(22,116),Size.X-72,EFont::Bold,27,Cream,1.08f,EAlign::Center);
		L::Snug(P,FString(TEXT("What helps:  ")) + UTF8_TO_TCHAR(Tide::Hexes[Curse].Help),{Middle,Low.Y+230},Size.X-68,EFont::ExtraBold,26,Cream,EAlign::Center);
		if (!bTouch && !P.bPad) P.Text(FGameSettings::Get().Hint(Slots[I]).Key,At+FVector2f(30,18),EFont::Black,38,Cream);
	}
	P.Text(FString::Printf(TEXT("Score  %s        Best here  %s"),*Number(Game.Score()),*Number(FMath::Max(HighScore[Island],Game.Score()))),{Mid,952},EFont::Sign,36,Cream,EAlign::Center,5);
}

void FTideBoard::TakeBargain(SMenuScreens& M, int Which)
{
	const int Won = Game.Three[Which], Curse = Game.More.Offered[Which];
	if (!Game.Take(Which)) return;
	Dealt = 0;
	Undone.Reset();
	M.Sound(TEXT("tide_curse"),Tide::Curses,Curse+1); // each says what it is
	Tell(FString::Printf(TEXT("%s is yours, and so is %s"),Won < Tide::Prizes ? UTF8_TO_TCHAR(Tide::Rewards[Won].Name) : TEXT("The XP"),*TideCurseShowLocal::Name(Curse,Game.More.Ranks[Curse])));
	Delay = FMath::Max(Delay,2.f);
	Keep();
}

/** Below the prizes, one for each curse. Pointing at one says what it does. */
void FTideBoard::CurseHud(SMenuScreens& M, FPainter& P, float X)
{
	if (bWheel || (!Game.More.bCursed && !Game.Endless)) return;
	const float Start = Below() ? 22.f : X+28, Top = Game.Taken ? 244.f : 182.f;
	int N = 0;
	for (int I = 0; I < Tide::Curses; ++I)
	{
		const int Rank = Game.More.Ranks[I];
		if (!Rank) continue;
		const FVector2f At(Start+float(N++)*58,Top);
		P.Circle(At+FVector2f(26,26),26,Red,3,Cream);
		P.Image(UTF8_TO_TCHAR(Tide::Hexes[I].Art),At+FVector2f(6,4),{40,40});
		P.Text(UTF8_TO_TCHAR(Tide::Roman(Rank)),At+FVector2f(26,32),EFont::Black,21,Cream,EAlign::Center,5);
		if (M.MouseAt.X < At.X || M.MouseAt.X >= At.X+52 || M.MouseAt.Y < At.Y || M.MouseAt.Y >= At.Y+52) continue;
		const FString Line = FString::Printf(TEXT("%s:  %s"),*TideCurseShowLocal::Name(I,Rank),UTF8_TO_TCHAR(Tide::Hexes[I].Line[Rank-1]));
		P.Plate(EPlate::Navy,{Start,At.Y+60},{Measure(Line,Font(EFont::Bold,25)).X+44,58});
		P.Text(Line,{Start+22,At.Y+74},EFont::Bold,25,Cream);
	}
	if (Game.Endless && !bPlayful) P.Text(FString::Printf(TEXT("Score  %s"),*Number(Game.Score())),{Start+4+float(N)*58,Top+8},EFont::Sign,29,Mustard,EAlign::Left,5);
}

/** What an endless game was worth, and everything it had to carry by then. */
void FTideBoard::EndScore(const FPainter& P, FVector2f At, float Wide) const
{
	const float Mid = At.X+Wide*.5f;
	P.Plate(EPlate::Navy,At,{Wide,498});
	P.Text(TEXT("Your score"),{Mid,At.Y+34},EFont::Sign,36,Cream,EAlign::Center);
	P.Text(Number(Game.Score()),{Mid,At.Y+84},EFont::Black,112,Mustard,EAlign::Center);
	P.Text(bNewScore ? FString(TEXT("The best score on this island!")) : FString::Printf(TEXT("The best one here is %s"),*Number(FMath::Max(HighScore[Island],Game.Score()))),{Mid,At.Y+222},EFont::ExtraBold,32,bNewScore ? Green : Cream,EAlign::Center);
	P.Fill({At.X+40,At.Y+286},{Wide-80,4},Hex(0x0E1B28,.6f));
	int Has = 0, N = 0;
	for (const int Rank : Game.More.Ranks) Has += Rank > 0;
	P.Text(Has ? TEXT("In spite of all this") : TEXT("And no curse yet"),{Mid,At.Y+308},EFont::ExtraBold,28,Cream,EAlign::Center);
	const float Apart = FMath::Min(104.f,(Wide-80)/FMath::Max(Has,1)), R = FMath::Min(42.f,Apart*.44f);
	for (int I = 0; I < Tide::Curses; ++I)
	{
		const int Rank = Game.More.Ranks[I];
		if (!Rank) continue;
		const FVector2f C(Mid+(float(N++)-float(Has-1)*.5f)*Apart,At.Y+402);
		P.Circle(C,R,Red,3,Cream);
		P.Image(UTF8_TO_TCHAR(Tide::Hexes[I].Art),C-FVector2f(R,R)*.78f,FVector2f(R,R)*1.56f);
		P.Text(UTF8_TO_TCHAR(Tide::Roman(Rank)),C+FVector2f(0,R*.55f),EFont::Black,R*.72f,Cream,EAlign::Center,5);
	}
}

void FTideBoard::KeepCurses()
{
	const Tide::Extras& E = Game.More;
	if (E.bCursed || E.Bargains || E.Carried) Also(TEXT("curses"),FString::Printf(TEXT("%s,%d,%d"),UTF8_TO_TCHAR(Tide::Hexline(E).c_str()),E.Bargains,E.Carried));
}

void FTideBoard::ResumeCurses()
{
	TArray<FString> Bits;
	Also(TEXT("curses")).ParseIntoArray(Bits,TEXT(","));
	if (Bits.Num() != 3) return;
	for (int I = 0; I < Tide::Curses && I < Bits[0].Len(); ++I) Game.Hex(Tide::Curse(I),int(Bits[0][I]-TEXT('0')));
	Game.More.Bargains = FMath::Max(FCString::Atoi(*Bits[1]),0);
	Game.More.Carried = FMath::Max(FCString::Atoi(*Bits[2]),0);
	Game.More.bNoBag = Game.More.Bargains > 0;
}

static FTunePageMaker CursePage(TEXT("Tower Defense: curses"), 73, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Modes;
	P.Action(TEXT("Go on after the last wave, right now"),[]
	{
		// Only to look at, so it doesn't count.
		if (auto* B = FTideBoard::Live; B && !B->bSetup && !B->Game.Finished()) { B->bPretend = true; B->Game.Skip(B->Game.Last()+1); B->Game.Wave = B->Game.Last(); B->Game.State = Tide::Phase::Won; B->Game.GoOn(); B->bPaused = false; }
	});
	P.Action(TEXT("Three bargains now"),[] { if (auto* B = FTideBoard::Live; B && B->Game.Endless && !B->Game.Finished()) { B->bPretend = true; B->Game.More.Bargains = 0; B->Game.Deal(); } });
	for (int I = 0; I < Tide::Curses; ++I)
		P.Number(UTF8_TO_TCHAR(Tide::Hexes[I].Name),TEXT(""),NAME_None,1,0,Tide::CurseTop,0,
			[I] { return FTideBoard::Live ? double(FTideBoard::Live->Game.More.Ranks[I]) : 0.; },
			[I](double V) { if (auto* B = FTideBoard::Live; B && !B->bSetup) { B->bPretend = true; B->Game.Hex(Tide::Curse(I),int(V)); } }).Starts(0).Live();
});
