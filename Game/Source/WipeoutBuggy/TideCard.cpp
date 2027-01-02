// What a tower does and what an upgrade changes: the tray, the card over it, the card beside a tower and the wave board.
// Made like build mode in today's rounds (BuildBoard.cpp, BuildCompare.cpp), with the same signs, so whoever knows those knows these.
#include "TideArt.h"
#include "TideLegends.h"
#include "TideTalents.h"
#include "GameSettings.h"
#include "TowerSigns.h"
#include "TunePanel.h"

using namespace Sign;
using namespace TideArt;

namespace
{
	const TCHAR* Rows[] = { TEXT("Crowds"), TEXT("Strong"), TEXT("Flyers"), TEXT("Reach") };
	const int RowSign[] = { TowerSigns::Crowds, TowerSigns::Strong, TowerSigns::Flyers, TowerSigns::Far };

	const TCHAR* Job(int Kind)
	{
		static const TCHAR* Names[] = { TEXT("Crowds"), TEXT("Strong"), TEXT("Slow"), TEXT("Flyers"), TEXT("Far"), TEXT("Helper"), TEXT("XP") };
		return Kind >= 0 && Kind < 7 ? Names[Kind] : TEXT("");
	}
	int Beats(int Rider)
	{
		const Tide::Visitor& V = Tide::Visitors[Rider];
		return V.Is(Tide::Flies) ? TowerSigns::Flyers : V.Is(Tide::Large|Tide::Chief|Tide::Armoured) ? TowerSigns::Strong : V.Pace > 120 ? TowerSigns::Slow : TowerSigns::Crowds;
	}
	/** Ten steps like in the rounds: what it has now, in gold what comes on top and in red what gets lost. */
	void Meter(const FPainter& P, FVector2f At, float Width, int Row, float Was, float Then)
	{
		Mark(P,RowSign[Row],At+FVector2f(9,10),9);
		Fitted(P,Rows[Row],At+FVector2f(23,-2),60,EFont::ExtraBold,18,Cream,EAlign::Left);
		const float From = 88, Step = (Width-From)/10;
		for (int K = 0; K < 10; ++K)
		{
			const FVector2f A = At+FVector2f(From+Step*K,3);
			const float Wide = Step-3, Low = FMath::Clamp(FMath::Min(Was,Then)-K,0.f,1.f), High = FMath::Clamp(FMath::Max(Was,Then)-K,0.f,1.f);
			P.Fill(A,{Wide,14},Ink,3);
			if (High > .04f) P.Fill(A,{FMath::Max(Wide*High,3.f),14},Then >= Was ? Mustard : Red,3);
			if (Low > .04f) P.Fill(A,{FMath::Max(Wide*Low,3.f),14},Cream,3);
		}
	}
	FString Short(FString Line)
	{
		if (!Line.StartsWith(TEXT("Ability: "))) return Line;
		Line = Line.Mid(9);
		return TEXT("You set it off: ") + Line;
	}
	FName Tile(int Path, int Step) { return FName(*FString::Printf(TEXT("Step%d"),Path*10+Step)); }
}

bool FTideBoard::Open(int Type) const
{
	if (Riddle >= 0 && Type < Tide::Kinds) return Game.Allows(Type); // a puzzle shows only what it lends
	if (bAll || bPlayful || Game.Play || Shared() || Type >= Tide::Kinds) return true;
	for (int I = 0; I < Tide::Kinds; ++I) if (Tide::Arrives[I] == Type) return I < Crew;
	return true;
}

void FTideBoard::Meet()
{
	if (bAll || bPlayful || Game.Play || Shared() || Crew >= Tide::Kinds) return;
	Fresh = Tide::Arrives[Crew++]; FreshFor = 14;
	Write();
}

void FTideBoard::Remember(const Tide::Match& Was)
{
	if (Was.State != Tide::Phase::Ready) return;
	if (Undone.Num() >= 12) Undone.RemoveAt(0);
	Undone.Add(Was);
}

void FTideBoard::Undo(SMenuScreens& M)
{
	if (Undone.IsEmpty() || Game.State != Tide::Phase::Ready) { Refuse(TEXT("Nothing to undo")); return; }
	Game = Undone.Pop();
	Game.Effects.clear();
	Selected = Tool = -1; bMerge = false;
	Tell(TEXT("Undone")); M.Sound(TEXT("ui_click"),3); Keep();
}

/** Over a tower in the tray, or while it is in the hand: what it does, how good it is at what, and what it can become. */
void FTideBoard::Explain(const FPainter& P, int Type, FVector2f Foot, bool bLeft) const
{
	const bool bHero = Type >= Tide::Kinds;
	const float Wide = 520, High = bHero ? 168 : 322;
	const FVector2f At = bLeft ? FVector2f(Foot.X-Wide,FMath::Clamp(Foot.Y-High*.5f,112.f,955-High)) : FVector2f(Foot.X-Wide*.5f,Foot.Y-High);
	P.Plate(EPlate::Navy,At,{Wide,High});
	Fitted(P,Called(Type),At+FVector2f(22,13),330,EFont::Sign,31,Mustard,EAlign::Left);
	if (!bHero) P.Text(FString::Printf(TEXT("%d XP"),Price(Type)),At+FVector2f(Wide-22,15),EFont::Black,28,Game.Afford(Price(Type)) ? Mustard : Red,EAlign::Right);
	if (bHero) { P.Wrapped(UTF8_TO_TCHAR(Tide::Cast[Type-Tide::Kinds].Line),At+FVector2f(22,60),Wide-44,EFont::Bold,25,Cream,1.12f); return; }
	const Tide::Guide& G = Tide::Guides[Type];
	P.Wrapped(UTF8_TO_TCHAR(G.Does),At+FVector2f(22,55),Wide-44,EFont::Bold,25,Cream,1.1f);
	const Tide::Arm Plain{ Type };
	const bool bFights = Type != Tide::Volume && Type != Tide::Bank;
	for (int Row = 0; Row < 4; ++Row)
	{
		const float V = Tide::Rate(Plain,Row);
		const FVector2f A = At+FVector2f(22+Row%2*244,126+Row/2*28);
		if (bFights || Row == Tide::BarReach) Meter(P,A,232,Row,V,V);
	}
	if (!bFights) Fitted(P,Type == Tide::Bank ? TEXT("Doesn't attack at first. Build her early.") : TEXT("Never attacks. Put him between strong towers."),At+FVector2f(22,125),470,EFont::ExtraBold,22,Mustard,EAlign::Left);
	else if (Tide::Rate(Plain,Tide::BarFlyers) <= 0) Fitted(P,TEXT("Can't hit flyers"),At+FVector2f(112,153),144,EFont::ExtraBold,18,Hex(0xFF9C86),EAlign::Left);
	P.Fill(At+FVector2f(20,190),{Wide-40,3},NavyLight);
	P.Text(TEXT("Later you pick a path"),At+FVector2f(22,198),EFont::ExtraBold,20,Foam);
	for (int Side = 0; Side < 2; ++Side)
	{
		const FVector2f A = At+FVector2f(22,228+Side*42);
		Mark(P,G.Sign[Side],A+FVector2f(17,17),17);
		if (G.Also[Side] >= 0) Mark(P,G.Also[Side],A+FVector2f(49,20),13);
		Fitted(P,UTF8_TO_TCHAR((Side ? Tide::Kits[Type].Right : Tide::Kits[Type].Left)),A+FVector2f(72,3),118,EFont::Sign,21,Mustard,EAlign::Left);
		Fitted(P,UTF8_TO_TCHAR(G.Side[Side]),A+FVector2f(200,5),276,EFont::Bold,21,Cream,EAlign::Left);
	}
}

/** Along the bottom, like in the rounds. The island gets everything above. */
void FTideBoard::Tray(SMenuScreens& M, FPainter& P)
{
	TArray<int> Kinds;
	if (Page == 2) for (int I = 0; I < Tide::Heroes; ++I) Kinds.Add(Tide::Kinds+I);
	else for (const int K : Tide::Arrives) if (Open(K)) Kinds.Add(K);
	const bool bMore = Page != 2 && Kinds.Num() < Tide::Kinds && Riddle < 0, bHeroes = Page == 2 || (Kinds.Num() > 4 && Riddle < 0);
	const bool bGnome = bGnorman && Page != 2 && Riddle < 0;
	const int Cells = Kinds.Num()+(bGnome ? 1 : 0)+(bMore ? 1 : 0)+(bHeroes ? 1 : 0), Lines = (M.W-40)/Cells < 92 ? 2 : 1, Across = FMath::DivideAndRoundUp(Cells,Lines);
	// Most islands know all towers, and then they stand side by side in one row: picture, name and price below each other.
	const float Gap = 7, High = 120, Wide = FMath::Min(250.f,(M.W-40+Gap)/Across-Gap), Left = (M.W-Across*(Wide+Gap)+Gap)*.5f;
	const auto Cell = [&](int I) { return FVector2f(Left+I%Across*(Wide+Gap),1070-(Lines-I/Across)*(High+7)); };
	const FVector2f Size(Wide,High);
	const bool bSlim = Wide < 170;
	int Shown = -1;
	for (int I = 0; I < Kinds.Num(); ++I)
	{
		const int Type = Kinds[I];
		const FVector2f At = Cell(I);
		const bool bHero = Type >= Tide::Kinds, bHere = bHero && Game.Hired() >= 0 && Game.Towers[Game.Hired()].Star == Type-Tide::Kinds, bKnown = !bHero || Known(Type-Tide::Kinds), bAllowed = bKnown && (bHero ? bHere || Game.Fresh() : Game.Allows(Type));
		const bool Can = bAllowed && (bHero || (!Game.Crowded() && Game.Afford(Price(Type)))), bHeld = bHero ? bHere : Tool == Type;
		const FName Id(bHero ? *FString::Printf(TEXT("Hero%d"),Type-Tide::Kinds) : *FString::Printf(TEXT("TideKit%d"),Type));
		if (M.On(Id)) { P.FocusRing(At,Size); Shown = I; }
		else if (Type == Fresh && FreshFor > 0) { const float Beat = 4*float(FMath::Sin(M.Now*6)); P.FocusRing(At-FVector2f(Beat,Beat),Size+FVector2f(2*Beat,2*Beat)); if (Shown < 0 && Tool < 0) Shown = I; }
		P.Plate(bHeld ? EPlate::Mustard : Can ? EPlate::Navy : EPlate::Off,At,Size);
		const FLinearColor C = bHeld ? Ink : Cream;
		const float Pic = bSlim ? Wide-34 : Wide*.36f;
		P.Standing(bHero ? FString(UTF8_TO_TCHAR(Tide::Cast[Type-Tide::Kinds].Art)) : Art(Type),At+FVector2f(bSlim ? 17 : 5,bSlim ? -12 : 2),{Pic,bSlim ? 84.f : 110.f},bAllowed ? FLinearColor::White : FLinearColor(.25f,.27f,.33f));
		const float X = bSlim ? 9 : Pic+9, Room = bSlim ? Wide-18 : Wide-X-14;
		Fitted(P,Called(Type),At+FVector2f(bSlim ? Wide*.5f : X,bSlim ? 67 : 15),Room*.96f,bSlim ? EFont::ExtraBold : EFont::Sign,bSlim ? 20 : 22,C,bSlim ? EAlign::Center : EAlign::Left);
		const FString Cost = !bKnown ? FString::Printf(TEXT("Win %d more"),Type-Tide::Kinds-2-Wins()) : bHero ? FString(bHere ? TEXT("Drives today") : Game.Fresh() ? TEXT("Free") : TEXT("Next game")) : !bAllowed ? FString(TEXT("Day off")) :
			Can || Game.Crowded() ? FString::Printf(TEXT("%d XP"),Price(Type)) : FString::Printf(TEXT("%d more"),Price(Type)-Game.Coins-Game.Credit());
		P.Fill(At+FVector2f(X,bSlim ? 91 : 45),{Room,bSlim ? 23.f : 29.f},Can ? Mustard : Ink,7);
		Fitted(P,Cost,At+FVector2f(X+Room*.5f,bSlim ? 90 : 46),Room-10,EFont::Black,bSlim ? 19 : 21,Can ? Ink : Cream);
		if (!bHero && bAllowed && Game.Halved(Type)) { P.Fill(At+FVector2f(Wide*.5f-32,3),{64,27},Red,8); P.Text(TEXT("-50%"),At+FVector2f(Wide*.5f,3),EFont::Black,20,Cream,EAlign::Center); } // Bargain Bay
		if (!bHero)
		{
			for (int Side = 0; Side < 2; ++Side) if (!Side || Tide::Guides[Type].Sign[1] != Tide::Guides[Type].Sign[0]) Mark(P,Tide::Guides[Type].Sign[Side],At+(bSlim ? FVector2f(Wide-17,18+Side*27) : FVector2f(X+13+Side*30,95)),12.f);
			if (I < 10 && !P.bPad && !bTouch) { const FVector2f K = bSlim ? FVector2f(8,8) : FVector2f(Wide-36,84); P.Fill(At+K,{22,24},Ink,6); Fitted(P,FGameSettings::Get().Hint(EAct(int(EAct::Slot1)+I)).Key,At+K+FVector2f(11,0),20,EFont::Black,19,Cream,EAlign::Center); }
		}
		M.Add(Id,At,Size,[this,&M,Type] { Pick(Type); if (Type == Fresh) FreshFor = 0; Grabbed = M.MouseAt; },true);
	}
	int Next = Kinds.Num();
	if (bGnome)
	{
		const FVector2f At = Cell(Next++);
		const bool bSits = Game.Gnome.Is == Tide::Angler::Sitting, bHand = Game.Gnome.Is == Tide::Angler::InHand;
		if (M.On("TideGnorman")) P.FocusRing(At,Size);
		P.Plate(bHand ? EPlate::Mustard : bSits ? EPlate::Off : EPlate::Navy,At,Size);
		const float Pic = bSlim ? Wide-34 : Wide*.36f, X = bSlim ? 9 : Pic+9, Room = bSlim ? Wide-18 : Wide-X-14;
		P.Standing(TEXT("tower-gnorman"),At+FVector2f(bSlim ? 17 : 5,bSlim ? -12 : 2),{Pic,bSlim ? 84.f : 110.f});
		Fitted(P,TEXT("Gnorman"),At+FVector2f(bSlim ? Wide*.5f : X,bSlim ? 69 : 15),Room*.96f,EFont::Sign,bSlim ? 18 : 22,bHand ? Ink : Cream,bSlim ? EAlign::Center : EAlign::Left);
		P.Fill(At+FVector2f(X,bSlim ? 91 : 45),{Room,bSlim ? 23.f : 29.f},bSits ? Ink : Mustard,7);
		Fitted(P,Game.Gnome.Time >= 0 ? TEXT("Busy") : bSits ? Game.Wave+1 < Game.Gnome.Again ? TEXT("Resting") : TEXT("Sits there") : TEXT("Free"),At+FVector2f(X+Room*.5f,bSlim ? 90 : 46),Room-10,EFont::Black,bSlim ? 19 : 21,bSits ? Cream : Ink);
		M.Add("TideGnorman",At,Size,[this,&M]
		{
			Tool = Selected = -1; bMerge = false; M.Sound(TEXT("ui_click"),3);
			if (Game.Gnome.Is == Tide::Angler::Sitting) { Refuse(TEXT("He only sits down once in a game")); return; }
			const bool bPut = Game.Gnome.Is == Tide::Angler::InHand;
			Game.Gnome = Tide::Angler();
			if (bPut) return;
			Game.Gnome.Is = Tide::Angler::InHand; Game.Gnome.Pos = Cursor;
			Tell(TEXT("Put him beside the road. He does nothing at all"));
		},true);
	}
	if (bMore)
	{
		const FVector2f At = Cell(Next++);
		P.Plate(EPlate::Off,At,Size);
		P.Standing(Art(Tide::Arrives[Crew]),At+FVector2f(bSlim ? 12 : 5,bSlim ? 2 : 4),{bSlim ? Wide-24 : Wide*.36f,bSlim ? 62.f : 106.f},FLinearColor(.05f,.09f,.15f));
		// The wave that is on or comes next, if that brings one.
		int When = FMath::Max(Game.Wave+(Game.State == Tide::Phase::Running ? 0 : 1),1);
		while (!NewAfter(When)) ++When;
		if (bSlim) { Fitted(P,TEXT("New after"),At+FVector2f(Wide*.5f,62),Wide-14,EFont::ExtraBold,20,Cream); Fitted(P,FString::Printf(TEXT("wave %d"),When),At+FVector2f(Wide*.5f,84),Wide-14,EFont::ExtraBold,22,Mustard); }
		else P.Wrapped(FString::Printf(TEXT("A new one after wave %d"),When),At+FVector2f(Wide*.36f+9,16),Wide*.64f-22,EFont::ExtraBold,21,Cream,1.05f);
	}
	if (bHeroes)
	{
		const FVector2f At = Cell(Next);
		if (M.On("More")) P.FocusRing(At,Size);
		P.Plate(EPlate::Teal,At,Size);
		if (Page != 2) P.Standing(UTF8_TO_TCHAR(Tide::Cast[Game.Hired() >= 0 ? Game.Towers[Game.Hired()].Star : 0].Art),At+FVector2f(bSlim ? 12 : 8,bSlim ? 2 : 10),{bSlim ? Wide-24 : Wide*.36f,bSlim ? 76.f : 98.f});
		Fitted(P,Page == 2 ? TEXT("Towers") : TEXT("Heroes"),At+FVector2f(Page == 2 || bSlim ? Wide*.5f : Wide*.68f,bSlim && Page != 2 ? 82 : 30),bSlim ? Wide-22 : Wide*.56f,EFont::Sign,bSlim ? 22 : 28,Cream);
		if (Wide > 210 || Page == 2) Fitted(P,Page == 2 ? TEXT("back to them") : Game.Hired() >= 0 ? TEXT("yours is here") : TEXT("one for each game"),At+FVector2f(Page == 2 ? Wide*.5f : Wide*.68f,67),Wide*.56f,EFont::Bold,20,Cream);
		M.Add("More",At,Size,[this] { Page = Page == 2 ? 0 : 2; Tool = -1; },true);
	}
	Rim = 1070-Lines*(High+7);
	// In the hand it keeps its card until it is over the island, where the ground is what counts.
	const bool bAim = Tool >= 0 && Cursor.X > 60 && Cursor.Y < 975 && Shown < 0;
	if (Shown >= 0)
	{
		const float Most = M.W-(Below() ? 592.f : 280.f); // left of the buttons for driving and the Backwash
		float Mid = FMath::Clamp(Cell(Shown).X+Wide*.5f,280.f,Most);
		// Next to the chosen tower's card, never half behind it, so that the two can be compared.
		if (Selected >= 0 && CardEnd.Y > Rim-334 && Mid+260 > CardEnd.X-575 && Mid-260 < CardEnd.X) Mid = CardEnd.X+272 < Most ? CardEnd.X+272 : CardEnd.X-575-272;
		Explain(P,Kinds[Shown],{Mid,Rim-12},false); bCovered = true;
	}
	else if (bAim) Traffic(P);
}

FString FTideBoard::Gives(int Kind)
{
	const int N = FMath::RoundToInt(Tide::Bonus[Kind]*Settings.Squares*100);
	switch (Kind)
	{
	case Tide::ForCrowds: return FString::Printf(TEXT("%d%% more damage to crowds"),N);
	case Tide::ForStrong: return FString::Printf(TEXT("%d%% more damage to the strong"),N);
	case Tide::ForSlow: return TEXT("Everybody it hits slows down");
	case Tide::ForFlyers: return FString::Printf(TEXT("%d%% more damage to flyers"),N);
	case Tide::ForFar: return FString::Printf(TEXT("%d%% more reach"),N);
	default: return FString::Printf(TEXT("%d%% more XP from its surfers"),N);
	}
}

FLinearColor FTideBoard::Tint(int Kind) { return Kind < TowerSigns::Count ? TowerSigns::Color(Kind) : Kind == Tide::ForXp ? Mustard : Hex(0xF08FB6); }

bool FTideBoard::Helps(int Kind, int Type)
{
	if (Kind == Tide::ForFar || Type >= Tide::Kinds) return true;
	if (Type == Tide::Volume) return false; // he hurts nobody. Clamantha does, on her second path
	return Kind != Tide::ForFlyers || Tide::Kits[Type].Air;
}

/** The signs on the free special squares. The disc below is part of the ground. */
void FTideBoard::Squares(const FPainter& P) const
{
	if (!Eye || bSetup || Game.Finished()) return;
	const auto& All = Tide::Islands[Game.Map].Squares;
	const Tide::Point Now = Aimed();
	for (int I = 0; I < int(All.size()); ++I)
	{
		if (!Game.Free(I)) continue;
		const int Kind = All[I].Kind;
		const bool bHeld = Tool >= 0, bGood = bHeld && Helps(Kind,Tool), bHere = Tide::Distance(bHeld ? Now : Cursor,All[I].At) < (bHeld ? 1 : 42);
		const FVector2f At = Eye->Spot(All[I].At);
		if (bHeld && !bGood && !bHere) continue;
		Mark(P,Kind,At,bGood ? 19+1.5f*FMath::Sin(float(Game.Time)*5) : 16);
		if (!bHere || Selected >= 0) continue;
		const FString Words = bHeld && !bGood ? FString(TEXT("No help for this tower")) : Gives(Kind);
		const float Wide = Measure(Words,Font(EFont::ExtraBold,22)).X+30;
		const FVector2f Box = At-FVector2f(Wide*.5f,bHeld ? 172 : 66);
		P.Outlined(Box,{Wide,38},Navy,11,3,Cream);
		P.Text(Words,Box+FVector2f(Wide*.5f,6),EFont::ExtraBold,22,Cream,EAlign::Center);
	}
}

/** How much of the road the tower in the hand would reach from here. */
void FTideBoard::Traffic(const FPainter& P) const
{
	if (!Eye || Game.Ground(Aimed()) != Tide::Site::Clear) return;
	const Tide::Point To = Aimed();
	const float Reach = (Tool < Tide::Kinds ? Tide::Kits[Tool].Reach : Tide::Cast[Tool-Tide::Kinds].Reach)*Game.View(Aimed());
	float In = 0, Bend = 1;
	for (const Tide::Trail& R : Game.Roads) for (float S = 0; S < R.Length; S += 20) In += Tide::Distance(To,R.At(S)) <= Reach ? 20 : 0;
	Bend = Reach*3.2f; // about what a bend gives
	const float Share = FMath::Clamp(In/Bend,0.f,1.f);
	// While the first tower is being taught, the arrow and its ring stand below the tower, so this goes beside it.
	const FVector2f C = Eye->Spot(To), At = C+(Lesson == 0 ? FVector2f(66,-60) : FVector2f(-118,46));
	const FLinearColor Color = Share > .62f ? Hex(0x215D36) : Share > .3f ? Hex(0x956012) : Hex(0x913A29);
	P.Outlined(At,{236,46},Color,13,4,Cream);
	Fitted(P,Share > .62f ? TEXT("Great spot, lots of road") : Share > .3f ? TEXT("Good spot") : In > 0 ? TEXT("Reaches little road") : TEXT("Reaches no road"),At+FVector2f(118,9),214,EFont::ExtraBold,23,Cream);
}

/** Beside the chosen tower: both next steps with their pictures, and how much better each makes it. */
/** What merging makes of two towers, before anybody pays for it. One row for each kind of partner, so nobody has to find it on the island. */
void FTideBoard::MergeSheet(SMenuScreens& M, FPainter& P, float Low, float Right)
{
	const TArray<int> With = Partners();
	if (With.IsEmpty()) { bMerge = false; return; }
	const Tide::Structure& T = Game.Towers[Selected];
	const int Shown = FMath::Min(With.Num(),3);
	const float Row = 196;
	const FVector2f Size(1090,72+Shown*(Row+10)+10);
	const float Foot = Eye ? Eye->Spot(T.Pos).Y : T.Pos.Y;
	const FVector2f At(FMath::Max(14.f,(Right-Size.X)*.5f),Foot > Low*.6f ? 192.f : Low-Size.Y-8);
	CardEnd = At+Size;
	P.Plate(EPlate::Navy,At,Size);
	M.Add("CardBack",At,Size,[] {},true);
	P.Text(TEXT("Merge two into one"),At+FVector2f(26,14),EFont::Sign,33,Mustard);
	P.Text(TEXT("It keeps the steps of both"),At+FVector2f(Size.X-90,22),EFont::ExtraBold,24,Cream,EAlign::Right);
	const FVector2f Shut = At+FVector2f(Size.X-70,14);
	if (M.On("Clear")) P.FocusRing(Shut,{46,44},11);
	P.Outlined(Shut,{46,44},Cream,10,3); P.Text(TEXT("X"),Shut+FVector2f(23,7),EFont::Black,27,Ink,EAlign::Center);
	M.Add("Clear",Shut,{46,44},[this] { bMerge = false; },true);
	const bool bPays = Game.Afford(Game.Glue());
	for (int I = 0; I < Shown; ++I)
	{
		const Tide::Structure& O = Game.Towers[With[I]];
		const int Kind = Game.RecipeFor(Selected,With[I]);
		Tide::Structure Both = T;
		Both.Mate = O; Both.Merge = Kind;
		if (Both.Type != Tide::Recipes[Kind].A) std::swap(static_cast<Tide::Arm&>(Both),Both.Mate);
		const FVector2f A = At+FVector2f(18,70+I*(Row+10)), Box(Size.X-36,Row);
		const FName Id(*FString::Printf(TEXT("Glue%d"),I));
		P.Outlined(A,Box,NavyLight,14,3,M.On(Id) ? Mustard : Ink);
		const auto One = [&](const Tide::Structure& S, float X)
		{
			P.Standing(ArtOf(S),A+FVector2f(X,18),{112,122});
			Fitted(P,NameOf(S),A+FVector2f(X+56,150),124,EFont::ExtraBold,20,Cream);
		};
		One(T,14); P.Text(TEXT("+"),A+FVector2f(145,58),EFont::Black,46,Mustard,EAlign::Center);
		One(O,164); P.Text(TEXT("="),A+FVector2f(296,58),EFont::Black,46,Mustard,EAlign::Center);
		P.Circle(A+FVector2f(402,98),82,Shade(Kind).CopyWithNewOpacity(.45f));
		P.Standing(ArtOf(Both),A+FVector2f(322,10),{160,176});
		Fitted(P,UTF8_TO_TCHAR(Tide::Recipes[Kind].Name),A+FVector2f(498,20),270,EFont::Sign,30,Mustard,EAlign::Left);
		P.Wrapped(UTF8_TO_TCHAR(Tide::Recipes[Kind].Line),A+FVector2f(498,66),270,EFont::Bold,23,Cream,1.08f);
		for (int N = 0; N < 4; ++N) Meter(P,A+FVector2f(788,16+N*25),250,N,Tide::Rate(T,N),FMath::Max(Tide::Rate(T,N),Tide::Rate(O,N)));
		const FVector2f Pay = A+FVector2f(788,126), Wide(250,56);
		if (M.On(Id)) P.FocusRing(Pay,Wide);
		P.Plate(bPays ? EPlate::Mustard : EPlate::Off,Pay,Wide);
		Fitted(P,bPays ? FString::Printf(TEXT("Merge  %d XP"),Game.Glue()) : FString::Printf(TEXT("%d XP more"),Game.Glue()-Game.Coins-Game.Credit()),Pay+FVector2f(125,12),230,EFont::Sign,26,bPays ? Ink : Cream);
		M.Add(Id,A,Box,[this,Mate = With[I]] { FuseWith(Mate); },true);
	}
}

void FTideBoard::Compare(SMenuScreens& M, FPainter& P, float Low, float Right)
{
	if (bMerge) { MergeSheet(M,P,Low,Right); return; }
	const Tide::Structure& T = Game.Towers[Selected];
	const bool bBoth = T.Merge >= 0, bHero = T.Star >= 0;
	const Tide::Rung* Power = bHero ? nullptr : Game.Ability(Selected);
	TArray<int> With;
	bool bNow = false;
	if (!bBoth && !bHero && !T.bLegend)
	{
		for (int I = 0; I < int(Game.Towers.size()); ++I) bNow |= Game.RecipeFor(Selected,I) >= 0;
		for (const Tide::Recipe& R : Tide::Recipes) if (R.A == T.Type || R.B == T.Type) if (const int Mate = R.A == T.Type ? R.B : R.A; Open(Mate)) With.AddUnique(Mate);
	}
	const bool bLegend = T.bLegend, bMay = !bBoth && !bHero && !bLegend && T.Top() >= Tide::Steps && !(Game.Legends >> T.Type & 1);
	bGives = bMay && M.On("Ascend");
	const FVector2f Size(575,(bHero ? 514.f : bLegend ? 452.f : 553.f)+(Power ? 62.f : 0.f)+(bMay ? 82.f : With.IsEmpty() ? 0.f : 62.f));
	const float X = Eye && !bThrough ? 0.f : (M.W-1920)*.5f;
	const FVector2f Foot = Eye ? Eye->Spot(T.Pos) : FVector2f(T.Pos.X+X,T.Pos.Y);
	bool bBoss = false;
	for (const auto& U : Game.Pack) bBoss |= U.Boss() && U.Health > 0;
	const float Top = Eye && bBoss ? FMath::Min(192.f,FMath::Max(112.f,Low-Size.Y-8)) : 112.f; // his health stays in view
	// It stays on the side it opened on, unless there is no room.
	const float L = Foot.X-Size.X-105, R = Foot.X+105;
	if (CardOf != T.Id) { CardOf = T.Id; bCardLeft = Foot.X > Right*.5f; Peek = -1; }
	if (bCardLeft ? L < 14 : R+Size.X > Right-14) bCardLeft = !bCardLeft;
	const FVector2f At(FMath::Clamp(bCardLeft ? L : R,14.f,FMath::Max(14.f,Right-Size.X-14)),FMath::Clamp(Foot.Y-Size.Y*.6f,Top,FMath::Max(Top,Low-Size.Y-8)));
	CardEnd = At+Size;
	const float Edge = bCardLeft ? At.X+Size.X : At.X, Dir = bCardLeft ? 1.f : -1.f, Tip = FMath::Clamp(Foot.Y-40,At.Y+50,At.Y+Size.Y-50);
	if (FMath::Abs(Foot.X-Edge) > 60) { P.Shape({ {Edge-Dir*8,Tip-26}, {Edge+Dir*38,Tip}, {Edge-Dir*8,Tip+26} },Ink); P.Shape({ {Edge-Dir*12,Tip-19}, {Edge+Dir*28,Tip}, {Edge-Dir*12,Tip+19} },Navy); }
	if (bLegend) P.Fill(At-FVector2f(5,5),Size+FVector2f(10,10),Mustard,24);
	P.Plate(EPlate::Navy,At,Size);
	M.Add("CardBack",At,Size,[] {},true);
	Fitted(P,NameOf(T),At+FVector2f(24,15),268,EFont::Sign,29,Mustard,EAlign::Left);
	int Rank = 1, Many = 0;
	for (const auto& O : Game.Towers) { ++Many; Rank += O.Dealt > T.Dealt; }
	if (T.Dealt > 0) Fitted(P,FString::Printf(TEXT("#%d of %d   %s out"),Rank,Many,*Number(T.Kills)),At+FVector2f(494,20),190,EFont::Black,21,Foam,EAlign::Right);
	const FVector2f Shut = At+FVector2f(508,14);
	if (M.On("Clear")) P.FocusRing(Shut,{46,44},11);
	P.Outlined(Shut,{46,44},Cream,10,3); P.Text(TEXT("X"),Shut+FVector2f(23,7),EFont::Black,27,Ink,EAlign::Center);
	M.Add("Clear",Shut,{46,44},[this] { Selected = -1; bMerge = false; },true);
	float Down = 66;
	if (bHero)
	{
		const Tide::Hero& H = Tide::Cast[T.Star];
		FString Told = DoesOf(T);
		for (int Tier = 0; Tier < Tide::TalentTiers; ++Tier) if (T.Talent[Tier] >= 0 && M.On(*FString::Printf(TEXT("Talent%d"),Tier))) Told = UTF8_TO_TCHAR(Tide::TalentOf(T.Star,Tier,T.Talent[Tier]).Line);
		P.Standing(UTF8_TO_TCHAR(H.Art),At+FVector2f(16,Down),{120,112});
		P.Text(T.Needs() ? FString::Printf(TEXT("Level %d"),T.Level) : FString::Printf(TEXT("Level %d, the top"),T.Level),At+FVector2f(148,Down),EFont::ExtraBold,25,Cream);
		if (T.Needs()) P.Bar(At+FVector2f(300,Down+7),{250,18},float(T.Learned)/T.Needs(),Mustard);
		P.Wrapped(Told,At+FVector2f(148,Down+36),402,EFont::Bold,23,Cream,1.08f);
		for (int Slot = 0; Slot < 2; ++Slot)
		{
			const Tide::Rung& Trick = Slot ? Tide::Cast[T.Role].Second : Tide::Cast[T.Role].First;
			const float Wait = Slot ? T.Again : T.Ready;
			const bool bHas = Game.Ability(Selected,Slot) != nullptr;
			const FVector2f Pos = At+FVector2f(22+Slot*270,Down+126), Box(261,178);
			const FName Id(Slot ? "TrickB" : "TrickA");
			if (M.On(Id)) P.FocusRing(Pos,Box);
			P.Plate(!bHas ? EPlate::Off : Wait <= 0 ? EPlate::Mustard : EPlate::Teal,Pos,Box);
			const FLinearColor C = bHas && Wait <= 0 ? Ink : Cream;
			Fitted(P,UTF8_TO_TCHAR(Trick.Name),Pos+FVector2f(130,12),220,EFont::Sign,25,C);
			P.Wrapped(UTF8_TO_TCHAR(Trick.Line),Pos+FVector2f(14,48),233,EFont::Bold,21,C,1.04f,EAlign::Center);
			Fitted(P,!bHas ? FString::Printf(TEXT("From level %d"),Slot ? Tide::SecondTrick : Tide::FirstTrick) : Wait > 0 ? FString::Printf(TEXT("%d s"),FMath::CeilToInt(Wait)) : FString(TEXT("Ready")),Pos+FVector2f(130,142),230,EFont::Black,23,bHas && Wait <= 0 ? Ink : Mustard);
			M.Add(Id,Pos,Box,[this,&M,Slot,bHas,Id] { if (bHas) Unleash(M,Selected,Slot); else M.Shake(Id); },true);
		}
		// Three talents, one at level 3, 6 and 9 each. Pointing at one says what it does.
		for (int Tier = 0; Tier < Tide::TalentTiers; ++Tier)
		{
			const int Had = T.Talent[Tier];
			const FVector2f Pos = At+FVector2f(22+float(Tier)*180,Down+314), Box(171,50);
			const FName Id(*FString::Printf(TEXT("Talent%d"),Tier));
			P.Outlined(Pos,Box,Had >= 0 ? Teal : Ink,10,2,M.On(Id) ? Mustard : Ink);
			if (Had >= 0)
			{
				const Tide::TalentInfo& A = Tide::TalentOf(T.Star,Tier,Had);
				P.Image(UTF8_TO_TCHAR(A.Art),Pos+FVector2f(5,5),{40,40});
				Fitted(P,UTF8_TO_TCHAR(A.Name),Pos+FVector2f(50,13),114,EFont::ExtraBold,19,Cream,EAlign::Left);
			}
			else Fitted(P,FString::Printf(TEXT("Talent at %d"),Tide::TalentTierLevel(Tier)),Pos+FVector2f(86,13),158,EFont::ExtraBold,19,Hex(0x8FA8BC));
			M.Add(Id,Pos,Box,[] {},true);
		}
		Down += 380;
	}
	else if (bLegend) { Legend(P,At,Size); Down += 318; }
	else
	{
		Fitted(P,bGives ? FString(UTF8_TO_TCHAR(Tide::LegendTable[T.Type].Line)) : DoesOf(T),At+FVector2f(24,55),512,EFont::Bold,21,Cream,EAlign::Left);
		Down = 86;
		for (int Path = 0; Path < 2; ++Path)
		{
			// Half of a merged tower goes on along the side it had gone farthest on.
			const Tide::Arm& W = bBoth && Path ? T.Mate : T;
			const int Way = bBoth ? W.Lead() : Path, Now = Way ? W.B : W.A;
			const Tide::Offer O = T.Next(Path);
			const FVector2f A = At+FVector2f(22+Path*270,Down), Box(261,336);
			const FName Id(Path ? "BuyB" : "BuyA");
			int Step = FMath::Min(Now+1,int(Tide::Steps));
			for (int N = 1; N <= Tide::Steps; ++N) if (M.On(Tile(Path,N))) { Step = N; Peek = Path; }
			const bool bNext = Step == Now+1 && O.Price > 0, Can = bNext && Game.Afford(O.Price);
			if (M.On(Id)) P.Outlined(A-FVector2f(5,5),Box+FVector2f(10,10),Mustard,17,3);
			P.Outlined(A,Box,NavyLight,13,3);
			P.Fill(A+FVector2f(3,3),{255,72},Hex(0xA9D3EE),11);
			P.Fill(A+FVector2f(3,55),{255,27},Hex(0xECD9AD));
			Tide::Arm Then = W;
			if (!(O.Locked && Step > Now)) (Way ? Then.B : Then.A) = Step;
			P.Standing(Art(W.Type,Way ? 0 : Step,Way ? Step : 0),A+FVector2f(66,-14),{128,102});
			if (!bTouch) P.Key(FGameSettings::Get().Hint(Path ? EAct::Path2 : EAct::Path1),A+FVector2f(9,8),.85f);
			const Tide::Guide& G = Tide::Guides[W.Type];
			Mark(P,G.Sign[Way],A+FVector2f(232,27),19);
			if (G.Also[Way] >= 0) Mark(P,G.Also[Way],A+FVector2f(241,62),12);
			P.Fill(A+FVector2f(3,82),{255,27},Ink);
			Fitted(P,O.Locked ? FString(TEXT("Only one path goes past 2")) : FString::Printf(TEXT("%s  %d of %d"),UTF8_TO_TCHAR((Way ? Tide::Kits[W.Type].Right : Tide::Kits[W.Type].Left)),Step,Tide::Steps),A+FVector2f(130,85),240,EFont::Black,18,O.Locked ? Hex(0xFF9C86) : Foam);
			const Tide::Rung& Rung = Tide::Rungs[W.Type][Way][Step-1];
			Fitted(P,UTF8_TO_TCHAR(Rung.Name),A+FVector2f(12,112),238,EFont::Sign,24,Mustard,EAlign::Left);
			const FString What = Short(UTF8_TO_TCHAR(Rung.Line));
			float Px = 20;
			while (Px > 14 && P.Faded(0).Wrapped(What,{0,0},238,EFont::Bold,Px,Cream,1.02f) > 2.2f*Px) --Px;
			P.Wrapped(What,A+FVector2f(12,142),238,EFont::Bold,Px,Cream,1.02f);
			if (W.Type == Tide::Bank && !Way)
			{
				P.Text(TEXT("After every wave"),A+FVector2f(130,200),EFont::ExtraBold,21,Foam,EAlign::Center);
				P.Text(FString::Printf(TEXT("%d XP  >  %d XP"),Tide::Rent(W.A),Tide::Rent(Then.A)),A+FVector2f(130,228),EFont::Black,27,Mustard,EAlign::Center);
			}
			else for (int Row = 0; Row < 4; ++Row) Meter(P,A+FVector2f(11,190+Row*23),240,Row,Tide::Rate(W,Row),Tide::Rate(Then,Row));
			const FVector2f Pay = A+FVector2f(10,287);
			const FString Cost = Step <= Now ? FString(TEXT("You have it")) : O.Locked ? FString(TEXT("Closed")) : !O.Price ? FString(TEXT("All the way up!")) : T.Goal[Path] >= Step ? FString::Printf(TEXT("Buys itself up to %d"),T.Goal[Path]) : !bNext ? FString::Printf(TEXT("Save up for %d"),Step) : Can ? FString::Printf(TEXT("%d XP"),O.Price) : FString::Printf(TEXT("%d XP more"),O.Price-Game.Coins-Game.Credit());
			P.Outlined(Pay,{241,41},Can ? Mustard : Ink,10,2);
			Fitted(P,Cost,Pay+FVector2f(120,4),220,EFont::Black,26,Can ? Ink : Cream);
			M.Add(Id,A,Box,[this,&M,Path] { Buy(M,Path); },true);
			// Every step ahead, to look at. Point at one and its picture, its words and its bars are up there.
			for (int N = 1; N <= Tide::Steps; ++N)
			{
				const FVector2f Dot = A+FVector2f(5+(N-1)*42,344);
				const bool bHad = N <= Now, bShut = O.Locked && !bHad;
				const bool bPlanned = !bHad && N <= T.Goal[Path];
				P.Outlined(Dot,{38,33},bHad ? Teal : bShut ? Ink : bPlanned ? Hex(0x956012) : NavyLight,7,M.On(Tile(Path,N)) ? 4.f : 2.f,M.On(Tile(Path,N)) || N == Step ? Mustard : Ink);
				P.Text(FString::FromInt(N),Dot+FVector2f(19,4),EFont::Black,20,bShut ? Hex(0x5B7288) : Cream,EAlign::Center);
				if (bPlanned && N == T.Goal[Path]) P.Star(Dot+FVector2f(35,2),11,Mustard);
				if (P.bPad && N == Tide::Steps && T.Next(Path).Price && Path == (T.Goal[1] > T.Goal[0] ? 1 : T.Goal[0] ? 0 : T.Lead())) P.Key(FGameSettings::Get().Hint(EAct::Goal),Dot+FVector2f(18,-30),.7f);
				M.Add(Tile(Path,N),Dot,{38,33},[this,&M,Path,N,Now] { if (N <= Now) return; if (!Game.Plan(Selected,Path,N)) Refuse(TEXT("Only one path goes past 2")); else { M.Sound(TEXT("ui_click"),3); Keep(); } },true);
			}
		}
		Down += 392;
	}
	if (Power)
	{
		const FVector2f Pos = At+FVector2f(22,Down), Box(531,54);
		if (M.On("Power")) P.FocusRing(Pos,Box);
		const bool bGo = T.Ready <= 0;
		P.Plate(bGo ? EPlate::Mustard : EPlate::Teal,Pos,Box);
		Fitted(P,UTF8_TO_TCHAR(Power->Name),Pos+FVector2f(16,12),170,EFont::Sign,24,bGo ? Ink : Cream,EAlign::Left);
		FString Does = FString(UTF8_TO_TCHAR(Power->Line)); Does = Does.Mid(FMath::Max(0,Does.Find(TEXT("Ability: "))+9)); if (Does.Len()) Does = Does.Left(1).ToUpper()+Does.Mid(1);
		Fitted(P,bGo ? Does : FString::Printf(TEXT("%d s"),FMath::CeilToInt(T.Ready)),Pos+FVector2f(196,15),320,EFont::Bold,21,bGo ? Ink : Cream,EAlign::Left);
		M.Add("Power",Pos,Box,[this,&M] { Unleash(M,Selected); },true);
		Down += 62;
	}
	if (bMay)
	{
		// The last thing a tower can become. What it takes stands on the button, and pointing at it marks the two that would go.
		const Tide::LegendInfo& Crown = Tide::LegendTable[T.Type];
		int Ready = 0;
		const bool bOther = T.A >= Tide::Steps;
		for (int I = 0; I < int(Game.Towers.size()); ++I) if (const auto& O = Game.Towers[I]; I != Selected && O.Type == T.Type && O.Star < 0 && O.Merge < 0 && !O.bLegend && (bOther ? O.B : O.A) >= Tide::LegendSacrificeStep) ++Ready;
		const bool bCan = Game.CanLegend(Selected), bWide = With.IsEmpty();
		const FVector2f Pos = At+FVector2f(bWide ? 22 : 222,Down), Box(bWide ? 531 : 331,74);
		if (M.On("Ascend")) P.FocusRing(Pos,Box);
		P.Plate(bCan ? EPlate::Mustard : EPlate::Off,Pos,Box);
		const FLinearColor C = bCan ? Ink : Cream;
		P.Star(Pos+FVector2f(27,26),14,bCan ? Cream : Mustard);
		Fitted(P,UTF8_TO_TCHAR(Crown.Name),Pos+FVector2f(48,9),Box.X-160,EFont::Sign,25,C,EAlign::Left);
		P.Text(FString::Printf(TEXT("%d XP"),Crown.Cost),Pos+FVector2f(Box.X-14,10),EFont::Black,23,C,EAlign::Right);
		Fitted(P,Ready >= Tide::LegendSacrificeCount ? FString(TEXT("Takes two of its kind with it")) : FString::Printf(TEXT("%d of 2 more with %s at %d"),Ready,UTF8_TO_TCHAR((bOther ? Tide::Kits[T.Type].Right : Tide::Kits[T.Type].Left)),Tide::LegendSacrificeStep),Pos+FVector2f(16,42),Box.X-30,EFont::ExtraBold,20,C,EAlign::Left);
		M.Add("Ascend",Pos,Box,[this,&M] { Ascend(M); },true);
		if (!With.IsEmpty())
		{
			const FVector2f Side = At+FVector2f(22,Down), Half(190,74);
			if (M.On("Fuse")) P.FocusRing(Side,Half);
			const bool bGold = bNow;
			P.Plate(bGold ? EPlate::Mustard : EPlate::Off,Side,Half);
			Fitted(P,FString::Printf(TEXT("Merge  %d XP"),Game.Glue()),Side+FVector2f(95,9),166,EFont::Sign,23,bGold ? Ink : Cream);
			Fitted(P,bNow ? TEXT("Partner is ready") : TEXT("No partner near"),Side+FVector2f(95,42),166,EFont::ExtraBold,20,bGold ? Ink : Cream);
			M.Add("Fuse",Side,Half,[this] { Merge(); },true);
		}
		Down += 82;
	}
	else if (!With.IsEmpty())
	{
		const FVector2f Pos = At+FVector2f(22,Down), Box(531,54);
		if (M.On("Fuse")) P.FocusRing(Pos,Box);
		const bool bGold = bNow;
		P.Plate(bGold ? EPlate::Mustard : EPlate::Off,Pos,Box);
		Fitted(P,FString::Printf(TEXT("Merge  %d XP"),Game.Glue()),Pos+FVector2f(16,13),178,EFont::Sign,22,bGold ? Ink : Cream,EAlign::Left);
		if (bNow) Fitted(P,TEXT("See what they become"),Pos+FVector2f(204,15),313,EFont::Bold,21,bGold ? Ink : Cream,EAlign::Left);
		else
		{
			// Who it merges with, as faces. A list of names would be too small to read.
			const float Each = FMath::Min(46.f,190.f/With.Num());
			for (int I = 0; I < With.Num(); ++I) P.Standing(Art(With[I]),Pos+FVector2f(200+I*Each,5),{Each-4,43});
			Fitted(P,FString::Printf(TEXT("%d steps each"),Tide::MergeNeeds),Pos+FVector2f(509,15),509-206-With.Num()*Each,EFont::ExtraBold,21,Cream,EAlign::Right);
		}
		M.Add("Fuse",Pos,Box,[this] { Merge(); },true);
		Down += 62;
	}
	static const TCHAR* Aims[] = { TEXT("Aim: first"), TEXT("Aim: last"), TEXT("Aim: strongest"), TEXT("Aim: closest") };
	const FKeyName AimKey{ TEXT("T"), TEXT("RS") };
	const bool bAims = T.Star >= 0 || T.Merge >= 0 || (T.Type != Tide::Volume && (T.Type != Tide::Bank || T.B > 0)); // nobody to aim at otherwise
	if (bAims) M.Button(P,"Aim",EPlate::Teal,At+FVector2f(22,Down+2),{294,54},Aims[int(T.Prefer)],20,[this] { Aim(); },bTouch ? nullptr : &AimKey,true);
	if (bHero) Fitted(P,bTouch ? TEXT("Tap the ground: drive there") : TEXT("Right click: drive there"),At+FVector2f(433,Down+16),236,EFont::ExtraBold,20,Cream);
	else if (!Game.Rule().Pure && !Game.More.bNoSelling) M.Button(P,"Sell",EPlate::Red,At+FVector2f(322,Down+2),{231,54},FString::Printf(TEXT("Sell  +%d XP"),Game.Worth(Selected)),23,[this] { Sell(); },nullptr,true);
}

FString FTideBoard::NameOf(const Tide::Structure& T)
{
	return UTF8_TO_TCHAR((T.Star >= 0 ? Tide::Cast[T.Star].Name : T.Merge >= 0 ? Tide::Recipes[T.Merge].Name : T.bLegend ? Tide::LegendTable[T.Type].Name : Tide::Kits[T.Type].Name));
}

FString FTideBoard::DoesOf(const Tide::Structure& T)
{
	// The intern says who he is today.
	if (T.Star >= 0 && T.Role >= 0 && T.Role != T.Star) return FString::Printf(TEXT("Today: %s. %s"),UTF8_TO_TCHAR(Tide::Cast[T.Role].Name),UTF8_TO_TCHAR(Tide::Cast[T.Role].Line));
	return UTF8_TO_TCHAR((T.Star >= 0 ? Tide::Cast[T.Star].Line : T.Merge >= 0 ? Tide::Recipes[T.Merge].Line : T.bLegend ? Tide::LegendTable[T.Type].Line : Tide::Guides[T.Type].Does));
}

/** The card of a legend. Nothing is left to buy, so it shows what it does, when it does it again and what it has done. */
void FTideBoard::Legend(const FPainter& P, FVector2f At, FVector2f Size) const
{
	const Tide::Structure& T = Game.Towers[Selected];
	const Tide::LegendInfo& L = Tide::LegendTable[T.Type];
	const FVector2f C = At+FVector2f(132,204);
	P.Circle(C,104,Mustard.CopyWithNewOpacity(.2f));
	for (int I = 0; I < 6; ++I) { const float A = float(Game.Time)*.5f+I*PI/3; P.Star(C+FVector2f(FMath::Cos(A),FMath::Sin(A))*108,11,Mustard,float(Game.Time)*40); }
	P.Standing(Art(T.Type,T.A,T.B),C-FVector2f(98,110),{196,210});
	const FVector2f R = At+FVector2f(262,70);
	Fitted(P,FString::Printf(TEXT("Legendary %s"),UTF8_TO_TCHAR(Tide::Kits[T.Type].Name)),R,288,EFont::ExtraBold,22,Foam,EAlign::Left);
	P.Wrapped(UTF8_TO_TCHAR(L.Line),R+FVector2f(0,36),288,EFont::Bold,24,Cream,1.1f);
	P.Text(TEXT("Its great trick"),R+FVector2f(0,158),EFont::ExtraBold,21,Mustard);
	P.Bar(R+FVector2f(0,188),{288,20},1-FMath::Clamp(T.Special/L.Every,0.f,1.f),Mustard);
	P.Text(FString::Printf(TEXT("Every %d seconds, by itself"),FMath::RoundToInt(L.Every)),R+FVector2f(0,214),EFont::Bold,20,Cream);
	P.Text(FString::Printf(TEXT("%s damage so far"),*Number(int32(FMath::Min(T.Dealt,2.e9)))),At+FVector2f(Size.X*.5f,340),EFont::Black,26,Cream,EAlign::Center);
}

/** Who comes next, how many, and which kind of tower beats them. The signs are the ones on the towers. */
void FTideBoard::Wave(SMenuScreens& M, FPainter& P, FVector2f At, FVector2f Size)
{
	const auto& Set = Game.Next();
	const bool bReady = Game.State == Tide::Phase::Ready;
	P.Plate(EPlate::Navy,At,Size);
	Fitted(P,bReady ? FString::Printf(TEXT("Wave %d brings"),Game.Wave+1) : Game.Wave > Game.Last() ? FString::Printf(TEXT("Wave %d"),Game.Wave) : FString::Printf(TEXT("Wave %d of %d"),Game.Wave,Game.Last()),At+FVector2f(18,11),170,EFont::Sign,24,Mustard,EAlign::Left);
	Fitted(P,UTF8_TO_TCHAR(Set.Name),At+FVector2f(18,46),170,EFont::ExtraBold,20,Cream,EAlign::Left);
	const int N = FMath::Min(int(Set.Coming.size()),5);
	const int Big = Game.Ahead();
	const float Room = Big ? 138.f : 0.f;
	const float Gap = FMath::Min(116.f,(Size.X-218-Room)/FMath::Max(N,1));
	if (Big)
	{
		// What is worth preparing for, a few waves before it's there.
		const auto& Then = Game.Ordered(Big);
		const int Who = Then.Boss >= 0 ? Then.Boss : Then.Lead, In = Big-Game.Wave;
		const FVector2f A = At+FVector2f(Size.X-Room,8);
		P.Fill(A-FVector2f(6,-4),{3,Size.Y-24},Cream.CopyWithNewOpacity(.35f),1);
		if (M.On("Soon")) P.Fill(A,{Room-10,Size.Y-12},NavyLight,10);
		P.Image(RiderArt(Who),A+FVector2f(2,4),{54,54});
		P.Text(FString::Printf(TEXT("In %d"),In),A+FVector2f(64,8),EFont::Black,25,Mustard);
		P.Text(In == 1 ? TEXT("wave") : TEXT("waves"),A+FVector2f(64,38),EFont::ExtraBold,19,Cream);
		Mark(P,Beats(Who),A+FVector2f(12,54),12);
		M.Add("Soon",A,{Room-10,Size.Y-10},[this,Who] { const bool bUp = Card == Who; Seen(); if (!bUp) { Card = Who; CardLeft = 9; } },false);
	}
	for (int I = 0; I < N; ++I)
	{
		const int Who = Set.Coming[I].Type;
		const FVector2f A = At+FVector2f(212+I*Gap,8);
		const FName Id(*FString::Printf(TEXT("Who%d"),I));
		if (M.On(Id)) P.Fill(A-FVector2f(3,2),{Gap-4,Size.Y-12},NavyLight,10);
		P.Image(RiderArt(Who),A,{62,62});
		Fitted(P,FString::FromInt(Set.Coming[I].Count),A+FVector2f(61,2),Gap-64,EFont::Black,27,Cream,EAlign::Left);
		Mark(P,Beats(Who),A+FVector2f(75,50),13);
		M.Add(Id,A-FVector2f(3,4),{Gap-4,Size.Y-10},[this,Who] { const bool bUp = Card == Who; Seen(); if (!bUp) { Card = Who; CardLeft = 9; } },false);
	}
}

/** The colour a merged tower is known by, on its stand and its name. */
FLinearColor FTideBoard::Shade(int Merge)
{
	static const uint32 Colors[Tide::Merges] = { 0x3FA9F5, 0xF05F8D, 0x35C46A, 0xE8472B, 0x9BE3F7, 0x8D6BE8, 0xFFB3C6, 0xC95BD6, 0xF58A1C, 0xF5D01C, 0x17A7B8, 0x4466DD, 0x7C5CFF, 0x2E9E5B };
	return Hex(Colors[FMath::Clamp(Merge,0,Tide::Merges-1)]);
}

/** Over every tower: what it is for and how far it is. A merged one says its name. After a wave, what each of them did. */
int FTideBoard::Towering(FVector2f Mouse) const
{
	// A tower is tall, so all of it counts, and the one in front wins.
	int Hit = Labelled(Mouse);
	if (Hit >= 0) return Hit;
	for (int I = 0; I < int(Game.Towers.size()); ++I)
	{
		const Tide::Point Foot = Game.Towers[I].Pos;
		const FVector2f A = Eye->Spot(Foot), Way = Eye->Spot(Foot,Game.Towers[I].Star >= 0 ? 450.f : 1500.f)-A;
		const float Along = FMath::Clamp(FVector2f::DotProduct(Mouse-A,Way)/FMath::Max(Way.SizeSquared(),1.f),0.f,1.f);
		if (FVector2f::Distance(Mouse,A+Way*Along) < 34 && (Hit < 0 || Foot.Y > Game.Towers[Hit].Pos.Y)) Hit = I;
	}
	return Hit;
}

void FTideBoard::Tags(const FPainter& P) const
{
	if (!Eye || bWheel) return; // down there they'd only be in the way
	Squares(P);
	// A crate may lie behind a tower, so a sign hangs over it, which gets smaller towards the end.
	for (const Tide::Parcel& X : Game.Parcels) if (X.Landed())
	{
		const float Size = 25*FMath::Clamp(.55f+X.Left/60,.55f,1.2f)*(X.Left < 8 ? 1+.16f*FMath::Sin(X.Age*14) : 1.f);
		const FVector2f Over = Eye->Spot(X.Pos)-FVector2f(0,84+7*FMath::Sin(X.Age*4));
		P.Shape({ Over+FVector2f(-Size*.5f,Size*.8f), Over+FVector2f(Size*.5f,Size*.8f), Over+FVector2f(0,Size*1.7f) },Mustard);
		P.Circle(Over,Size,Mustard,5,Ink);
		P.Star(Over,Size*.68f,Cream,X.Age*40);
	}
	TArray<FBox2f> Taken;
	TArray<int> Order;
	Labels.Reset();
	for (int I = 0; I < int(Game.Towers.size()); ++I) Order.Add(I);
	// Names first, and the tower in front before the one behind.
	Order.StableSort([this](int A, int B) { const auto& L = Game.Towers[A]; const auto& R = Game.Towers[B]; const bool bLeft = L.Merge >= 0 || L.bLegend, bRight = R.Merge >= 0 || R.bLegend; return bLeft != bRight ? bLeft : L.Pos.Y > R.Pos.Y; });
	TArray<int> Goes; // the two a legend would take
	if (bGives && Game.Valid(Selected)) for (const int I : Game.LegendSacrifices(Selected)) Goes.Add(I);
	const bool bCrowd = Game.State == Tide::Phase::Running && int(Game.Towers.size()) > MostTags;
	for (const int N : Order)
	{
		const Tide::Structure& A = Game.Towers[N];
		const FVector2f At = Eye->Spot(A.Pos);
		if (bMerge && Game.RecipeFor(Selected,N) >= 0) P.Star(At-FVector2f(0,92+5*FMath::Sin(float(Game.Time)*6)),21,Mustard,float(Game.Time)*50);
		else if (A.Asleep <= 0 && ((Game.Ability(N) && A.Ready <= 0) || (Game.Ability(N,1) && A.Again <= 0))) P.Star(At+FVector2f(34,-76),13+2*FMath::Sin(float(Game.Time)*7),Mustard,float(Game.Time)*60);
		if (A.Asleep > 0) for (int J = 0; J < 3; ++J)
		{
			const float Up = FMath::Frac(float(Game.Time)*.6f+J*.333f);
			P.Text(TEXT("z"),At+FVector2f(16+22*Up+6*FMath::Sin(Up*9),-62-62*Up),EFont::Sign,24+17*Up,Cream.CopyWithNewOpacity(1-Up),EAlign::Center,4);
		}
		const bool bNamed = A.Merge >= 0 || A.bLegend;
		const FString Words = bNamed ? NameOf(A) : FMath::Max(A.Goal[0],A.Goal[1]) > 0 ? FString::Printf(TEXT("%d > %d"),A.A+A.B,FMath::Max(A.Goal[0],A.A)+FMath::Max(A.Goal[1],A.B)) : FString::FromInt(A.Star >= 0 ? A.Level : A.A+A.B);
		// Once the island is full, the small signs would hide the road. During a wave only what matters right now keeps one.
		if (bCrowd && N != Selected && N != Over3D && !(bMerge && Game.RecipeFor(Selected,N) >= 0)) continue;
		const float Px = bNamed ? 20 : 19, Text = Measure(Words,Font(bNamed ? EFont::Sign : EFont::Black,Px)).X, Wide = Text+(bNamed ? 24 : 42);
		FVector2f Tag = At+FVector2f(-Wide*.5f,24);
		// Side by side they would cover each other, so the later one steps down.
		for (int Try = 0; Try < 4; ++Try) for (const FBox2f& B : Taken) if (Tag.X < B.Max.X && Tag.X+Wide > B.Min.X && Tag.Y < B.Max.Y && Tag.Y+28 > B.Min.Y) Tag.Y = B.Max.Y+2;
		Taken.Add(FBox2f(Tag,Tag+FVector2f(Wide,28)));
		Labels.Add(N,Taken.Last());
		const float Hem = A.bLegend ? 4.f : 2.f;
		P.Fill(Tag-FVector2f(Hem,Hem),{Wide+2*Hem,28+2*Hem},A.bLegend ? Mustard : Ink,12);
		P.Fill(Tag,{Wide,28},A.bLegend ? Hex(0x8A5A08) : bNamed ? Shade(A.Merge) : N == Selected ? Teal : Navy,10);
		if (bNamed) P.Text(Words,Tag+FVector2f(Wide*.5f,-1),EFont::Sign,Px,Cream,EAlign::Center,3);
		else
		{
			if (A.Star >= 0) P.Standing(ArtOf(A),Tag-FVector2f(11,8),{38,38});
			else Mark(P,Tide::Guides[A.Type].Sign[A.Lead()],Tag+FVector2f(14,14),11);
			P.Text(Words,Tag+FVector2f(29,2),EFont::Black,Px,A.Star >= 0 ? Mustard : Cream);
		}
		if (Goes.Contains(N)) { const FVector2f Over = At-FVector2f(0,70+6*FMath::Sin(float(Game.Time)*7)); P.Circle(Over,21,Hex(0xF24A22),4,Ink); P.Text(TEXT("X"),Over-FVector2f(0,16),EFont::Black,27,Cream,EAlign::Center); }
		if (Tally > 0 && Game.State == Tide::Phase::Ready)
		{
			const int* Had = Began.Find(A.Id);
			const int Did = A.Kills-(Had ? *Had : 0);
			if (Did > 0) P.Text(FString::Printf(TEXT("%d out"),Did),At-FVector2f(0,118+10*(4-Tally)),EFont::Black,27,Mustard.CopyWithNewOpacity(FMath::Min(1.f,Tally)),EAlign::Center,4);
		}
	}
	if (!Game.Valid(Over3D) || Over3D == Selected) return;
	const Tide::Structure& T = Game.Towers[Over3D];
	const FString Name = NameOf(T), Does = DoesOf(T);
	const FString Out = T.Kills ? FString::Printf(TEXT("%d out"),T.Kills) : FString();
	const float Wide = FMath::Clamp(FMath::Max(Measure(Does,Font(EFont::Bold,23)).X,Measure(Name,Font(EFont::Sign,29)).X+(Out.Len() ? 130.f : 0.f))+44,260.f,720.f);
	const FVector2f Foot = Eye->Spot(T.Pos);
	const float First = Below() ? 14.f : (SheetWide-1920)*.5f+14, Final = Below() ? SheetWide-14 : (SheetWide-1920)*.5f+1470; // the browser has the towers' panel on the right
	const FVector2f At(FMath::Clamp(Foot.X-Wide*.5f,First,FMath::Max(First,Final-Wide)),Foot.Y+62 > Rim-200 ? Foot.Y-250 : Foot.Y+62);
	P.Plate(EPlate::Navy,At,{Wide,92});
	Fitted(P,Name,At+FVector2f(22,12),Wide-(Out.Len() ? 160 : 44),EFont::Sign,29,Mustard,EAlign::Left);
	if (Out.Len()) P.Text(Out,At+FVector2f(Wide-22,15),EFont::Black,25,Foam,EAlign::Right);
	Fitted(P,Does,At+FVector2f(22,50),Wide-44,EFont::Bold,23,Cream,EAlign::Left);
}
