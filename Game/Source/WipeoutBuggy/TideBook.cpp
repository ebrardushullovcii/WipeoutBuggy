// The book of the islands: everybody who came, every tower with all its steps, and everything two towers can become.
#include "TideBoard.h"
#include "TideArt.h"
#include "TideLegends.h"
#include "TideTalents.h"
#include "TowerSigns.h"

namespace TideBookLocal
{
	const TCHAR* const Harms[] = { TEXT("water"), TEXT("cold"), TEXT("wind"), TEXT("lightning"), TEXT("blows"), TEXT("spines"), TEXT("heat") };
	FString Listed(int Bits)
	{
		TArray<FString> All;
		for (int I = 0; I < 7; ++I) if (Bits >> I & 1) All.Add(Harms[I]);
		if (All.IsEmpty()) return TEXT("nothing");
		const FString Last = All.Pop();
		return All.IsEmpty() ? Last : FString::Join(All, TEXT(", ")) + TEXT(" and ") + Last;
	}
	/** What a path is good for, as on the cards: helpers and XP have no sign in the rounds, so theirs are drawn here. */
	void PathSign(const Sign::FPainter& P, int Kind, FVector2f C, float R)
	{
		if (Kind < 0) return;
		if (Kind < TowerSigns::Count) { TowerSigns::Draw(P, Kind, C, R); return; }
		P.Circle(C, R, Kind == Tide::ForXp ? Sign::Mustard : Sign::Hex(0xF08FB6), R * .15f, Sign::Hex(0x0E1B28));
		if (Kind == Tide::ForXp) { P.Star(C, R * .68f, Sign::Ink); return; }
		P.Fill(C - FVector2f(R * .58f, R * .19f), { R * 1.16f, R * .38f }, Sign::Ink, 2);
		P.Fill(C - FVector2f(R * .19f, R * .58f), { R * .38f, R * 1.16f }, Sign::Ink, 2);
	}
	/** Everyone who walks by themselves. What others leave on the road is no page of its own. */
	const TArray<int>& Folk()
	{
		static const TArray<int> All = [] { TArray<int> A; for (int I = 0; I < Tide::Riders; ++I) if (!Tide::Visitors[I].Is(Tide::Stays)) A.Add(I); return A; }();
		return All;
	}
}

void FTideBoard::ShowBook(SMenuScreens& M, Sign::FPainter& P, float X)
{
	using namespace Sign;
	using namespace TideArt;
	static const TCHAR* const Names[] = { TEXT("Surfers"), TEXT("Towers"), TEXT("Merged"), TEXT("Legends"), TEXT("Drivers") };
	// An album: the stickers on a cream page at the left, and what there is to know about the chosen one at the right.
	Frame(M, P, TEXT("The book"), Island);
	X = (M.W - 1920) * .5f;
	P.Plate(EPlate::Cream, { X + 34, 190 }, { 932, 858 });
	for (int I = 0; I < 5; ++I)
		M.Button(P, FName(*FString::Printf(TEXT("Chapter%d"), I)), I == Chapter ? EPlate::Mustard : EPlate::Navy, { X + 46 + I * 183, 122 }, { 176, 66 }, Names[I], 25, [this, I, &M] { Chapter = I; Entry = 0; M.Sound(TEXT("ui_click"), 3); }, nullptr, true);
	const TArray<int>& All = TideBookLocal::Folk();
	const int Many = Chapter == 0 ? All.Num() : Chapter == 1 ? int(Tide::Kinds) + 1 : Chapter == 2 ? int(Tide::Merges) : Chapter == 3 ? int(Tide::Kinds) : int(Tide::Heroes), Row = Chapter == 0 ? 6 : Chapter == 4 ? 3 : 4;
	const float Cell = 880.f / Row, Tall = FMath::Min(Cell, 760.f / ((Many + Row - 1) / Row));
	const auto Knows = [&](int I) { return bAll || (Chapter == 0 ? Toll[All[I]] > 0 || (Met >> All[I] & 1) : Chapter == 1 ? (I == Tide::Kinds ? bGnorman : Open(I)) : Chapter == 4 ? Known(I) : ((Chapter == 2 ? Glued : Crowned) >> I & 1) != 0); };
	const auto Picture = [&](int I) { return Chapter == 0 ? RiderArt(All[I]) : Chapter == 1 ? (I == Tide::Kinds ? FString(TEXT("tower-gnorman")) : Art(I, 3)) : Chapter == 2 ? Art(0, 0, 0, I) : Chapter == 3 ? Art(I, 6) : FString(UTF8_TO_TCHAR(Tide::Cast[I].Art)); };
	int Found = 0;
	for (int I = 0; I < Many; ++I)
	{
		const FVector2f At(X + 64 + (I % Row) * Cell, 216 + (I / Row) * Tall), Size(Cell - 10, Tall - 10);
		const FName Id(*FString::Printf(TEXT("Page%d"), I));
		const bool bKnown = Knows(I);
		Found += bKnown;
		if (M.On(Id)) { Entry = I; P.FocusRing(At, Size); }
		// A place in the album: a sticker once it's known, and until then an empty frame with its number.
		const bool bHere = I == Entry;
		P.Fill(At, Size, bHere ? Mustard : bKnown ? Sign::Hex(0xC9DCD3) : Sign::Hex(0x0E1B28, .12f), 14);
		if (bKnown)
		{
			const float Big = M.On(Id) ? 1.1f : bHere ? 1.05f : 1.f;
			const FPainter Q = P.Group(At, Size, Big, float((I * 7) % 5 - 2) * 1.1f);
			const float Air = (Chapter == 1 && I < Tide::Kinds) || Chapter == 3 ? 1.24f : 1.f; // the towers' pictures have room around them
			const FVector2f Box = (Size - FVector2f(18, 14)) * Air;
			Q.Standing(Picture(I), { (Size.X - Box.X) * .5f, Size.Y - 7 - Box.Y }, Box);
			P.Layer = Q.Layer;
		}
		else
		{
			P.Standing(Picture(I), At + FVector2f(16, 14), Size - FVector2f(32, 28), FLinearColor(.05f, .09f, .15f, .3f));
			P.Text(FString::FromInt(I + 1), At + FVector2f(14, 6), EFont::ExtraBold, 25, Sign::Hex(0x0E1B28, .6f));
		}
		M.Add(Id, At, Size, [this, I, &M] { Entry = I; M.Sound(TEXT("ui_click"), 3); }, true);
	}
	P.Text(FString::Printf(TEXT("%d of %d in the album"), Found, Many), { X + 500, 998 }, EFont::ExtraBold, 29, Ink, EAlign::Center);
	Entry = FMath::Clamp(Entry, 0, Many - 1);
	const FVector2f At(X + 992, 190), Size(894, 858);
	P.Plate(EPlate::Rivets, At, Size);
	const float Left = At.X + 34, Mid = At.X + Size.X * .5f;
	if (!Knows(Entry))
	{
		P.Standing(Picture(Entry), { Mid - 150, At.Y + 120 }, { 300, 300 }, FLinearColor(.02f, .04f, .07f));
		P.Text(Chapter == 0 ? TEXT("Hasn't come to your islands yet") : Chapter == 1 ? Entry == Tide::Kinds ? TEXT("Somebody hides on one of the islands") : TEXT("You'll meet this one soon") : Chapter == 4 ? TEXT("Comes along when you have won more islands") : TEXT("You haven't built this one yet"), { Mid, At.Y + 470 }, EFont::Sign, 38, Mustard, EAlign::Center);
		if (Chapter == 2)
		{
			const auto Named = [](int KindIdx)
			{
				const FString TowerName(UTF8_TO_TCHAR(Tide::Kits[KindIdx].Name));
				const bool bPerson = KindIdx >= Tide::Volume;
				return bPerson ? TowerName : FString(TEXT("a ")) + TowerName;
			};
			P.Text(FString::Printf(TEXT("Put %s beside %s"), *Named(Tide::Recipes[Entry].A), *Named(Tide::Recipes[Entry].B)), { Mid, At.Y + 530 }, EFont::ExtraBold, 29, Cream, EAlign::Center);
		}
		if (Chapter == 3) P.Wrapped(TEXT("Late in a game, one tower of each kind can become a legend. It takes a tower with six steps on one path, and two more of its kind with five steps on the other. Those two are gone then."), { Left, At.Y + 540 }, Size.X - 68, EFont::Bold, 29, Cream, 1.15f, EAlign::Center);
		return;
	}
	if (Chapter == 4)
	{
		const Tide::Hero& H = Tide::Cast[Entry];
		P.Standing(UTF8_TO_TCHAR(H.Art), { Left - 10, At.Y + 20 }, { 180, 190 });
		Fitted(P, UTF8_TO_TCHAR(H.Name), { Left + 190, At.Y + 26 }, 630, EFont::Sign, 48, Mustard, EAlign::Left);
		P.Wrapped(UTF8_TO_TCHAR(H.Line), { Left + 190, At.Y + 92 }, 630, EFont::Bold, 30, Cream, 1.1f);
		for (int Slot = 0; Slot < 2; ++Slot)
		{
			const Tide::Rung& Trick = Slot ? H.Second : H.First;
			const float Sx = Left - 12 + Slot * 424;
			P.Fill({ Sx, At.Y + 226 }, { 410, 136 }, Sign::Hex(0x0E1B28, .5f), 16);
			Fitted(P, UTF8_TO_TCHAR(Trick.Name), { Sx + 18, At.Y + 238 }, 270, EFont::Sign, 28, Mustard, EAlign::Left);
			P.Text(FString::Printf(TEXT("Level %d"), Slot ? Tide::SecondTrick : Tide::FirstTrick), { Sx + 394, At.Y + 242 }, EFont::ExtraBold, 22, Foam, EAlign::Right);
			P.Wrapped(UTF8_TO_TCHAR(Trick.Line), { Sx + 18, At.Y + 280 }, 376, EFont::Bold, 24, Cream, 1.06f);
		}
		for (int Tier = 0; Tier < Tide::TalentTiers; ++Tier)
		{
			const float Y = At.Y + 376 + Tier * 146;
			P.Text(FString::Printf(TEXT("Level %d, one of these"), Tide::TalentTierLevel(Tier)), { Mid, Y }, EFont::ExtraBold, 23, Foam, EAlign::Center);
			for (int I = 0; I < Tide::TalentChoices; ++I)
			{
				const Tide::TalentInfo& A = Tide::TalentOf(Entry, Tier, I);
				const float Sx = Left - 12 + I * 424;
				P.Fill({ Sx, Y + 30 }, { 410, 106 }, Sign::Hex(0x0E1B28, .5f), 16);
				P.Image(UTF8_TO_TCHAR(A.Art), { Sx + 10, Y + 44 }, { 76, 76 });
				Fitted(P, UTF8_TO_TCHAR(A.Name), { Sx + 96, Y + 37 }, 304, EFont::Sign, 24, Mustard, EAlign::Left);
				P.Wrapped(UTF8_TO_TCHAR(A.Line), { Sx + 96, Y + 68 }, 304, EFont::Bold, 21, Cream, 1.04f);
			}
		}
		return;
	}
	if (Chapter == 3)
	{
		const Tide::LegendInfo& L = Tide::LegendTable[Entry];
		P.Circle({ Mid, At.Y + 226 }, 186, Mustard.CopyWithNewOpacity(.22f));
		P.Standing(Art(Entry, 6), { Mid - 190, At.Y + 30 }, { 380, 380 });
		Fitted(P, UTF8_TO_TCHAR(L.Name), { Mid, At.Y + 424 }, 800, EFont::Sign, 58, Mustard);
		P.Text(FString::Printf(TEXT("What a %s can become"), UTF8_TO_TCHAR(Tide::Kits[Entry].Name)), { Mid, At.Y + 498 }, EFont::ExtraBold, 27, Foam, EAlign::Center);
		P.Wrapped(UTF8_TO_TCHAR(L.Line), { Left, At.Y + 556 }, Size.X - 68, EFont::Bold, 35, Cream, 1.15f, EAlign::Center);
		P.Text(FString::Printf(TEXT("%d XP and two helpers"), L.Cost), { Mid, At.Y + 690 }, EFont::Black, 33, Cream, EAlign::Center);
		return;
	}
	if (Chapter == 0)
	{
		const int Who = All[Entry];
		const Tide::Visitor& V = Tide::Visitors[Who];
		P.Standing(RiderArt(Who), { Left, At.Y + 30 }, { 330, 350 });
		const float R = At.X + 400;
		Fitted(P, UTF8_TO_TCHAR(V.Name), { R, At.Y + 36 }, 460, EFont::Sign, 50, Mustard, EAlign::Left);
		P.Text(V.Is(Tide::Chief) ? TEXT("Boss") : V.Is(Tide::Flies) ? TEXT("Flyer") : V.Is(Tide::Large) ? TEXT("Big one") : TEXT("Surfer"), { R, At.Y + 102 }, EFont::ExtraBold, 29, Foam);
		const auto Bar = [&](const TCHAR* Word, float Share, float Y) { P.Text(Word, { R, Y }, EFont::ExtraBold, 27, Cream); P.Bar({ R + 130, Y + 6 }, { 320, 22 }, FMath::Clamp(Share, .03f, 1.f), Teal); };
		Bar(TEXT("Health"), V.Is(Tide::Chief) ? V.Health / 2200 : V.Health / 170, At.Y + 156);
		Bar(TEXT("Pace"), V.Pace / 168, At.Y + 200);
		P.Text(FString::Printf(TEXT("Costs %s%d %s, brings %d XP"), V.Is(Tide::Chief) ? TEXT("up to ") : TEXT(""), V.Leak, V.Leak == 1 ? TEXT("life") : TEXT("lives"), V.Bounty), { R, At.Y + 250 }, EFont::ExtraBold, 27, Cream);
		P.Text(FString::Printf(TEXT("Beaten so far: %s"), *FText::AsNumber(Toll[Who]).ToString()), { R, At.Y + 296 }, EFont::Black, 29, Mustard);
		P.Fill({ Left, At.Y + 400 }, { Size.X - 68, 4 }, Sign::Hex(0x0E1B28, .6f));
		P.Wrapped(UTF8_TO_TCHAR(V.Tip), { Left, At.Y + 428 }, Size.X - 68, EFont::Bold, 35, Cream, 1.15f);
		P.Text(TEXT("Weak against"), { Left, At.Y + 620 }, EFont::ExtraBold, 29, Green);
		P.Text(TideBookLocal::Listed(V.Weak), { Left + 230, At.Y + 620 }, EFont::Bold, 31, Cream);
		P.Text(TEXT("Shrugs off"), { Left, At.Y + 672 }, EFont::ExtraBold, 29, Sign::Hex(0xFF8A70));
		P.Text(V.Tough ? TideBookLocal::Listed(V.Tough) + (V.Armour > 0 ? TEXT(", and armour stops small hits") : TEXT("")) : V.Armour > 0 ? FString(TEXT("armour stops small hits")) : FString(TEXT("nothing")), { Left + 230, At.Y + 672 }, EFont::Bold, 31, Cream);
		return;
	}
	if (Chapter == 1 && Entry == Tide::Kinds)
	{
		P.Standing(TEXT("tower-gnorman"), { Mid - 190, At.Y + 24 }, { 380, 380 });
		Fitted(P, TEXT("Gnorman"), { Mid, At.Y + 416 }, 800, EFont::Sign, 54, Mustard);
		P.Wrapped(TEXT("Fishes in a bucket and does nothing at all. Nothing whatsoever."), { Left, At.Y + 494 }, Size.X - 68, EFont::Bold, 35, Cream, 1.15f, EAlign::Center);
		P.Wrapped(TEXT("Unless a boss walks past. Those are too small, so he throws them back into the sea: the whole way once more, with a third less health. Then he needs three waves of rest. He's free, and sits down once in a game."), { Left, At.Y + 594 }, Size.X - 68, EFont::Bold, 29, Foam, 1.15f, EAlign::Center);
		return;
	}
	if (Chapter == 1)
	{
		const Tide::Kit& K = Tide::Kits[Entry];
		const Tide::Guide& G = Tide::Guides[Entry];
		P.Standing(Art(Entry), { Left - 10, At.Y + 20 }, { 130, 150 });
		Fitted(P, UTF8_TO_TCHAR(K.Name), { Left + 140, At.Y + 26 }, 480, EFont::Sign, 46, Mustard, EAlign::Left);
		P.Text(FString::Printf(TEXT("%d XP"), K.Cost), { At.X + Size.X - 34, At.Y + 34 }, EFont::Black, 33, Cream, EAlign::Right);
		P.Wrapped(UTF8_TO_TCHAR(G.Does), { Left + 140, At.Y + 88 }, 680, EFont::Bold, 29, Cream, 1.1f);
		for (int Side = 0; Side < 2; ++Side)
		{
			const float Sx = Left - 12 + Side * 424;
			P.Fill({ Sx, At.Y + 186 }, { 410, 616 }, Sign::Hex(0x0E1B28, .5f), 16);
			P.Standing(Side ? Art(Entry, 0, 6) : Art(Entry, 6), { Sx + 286, At.Y + 192 }, { 116, 126 });
			TideBookLocal::PathSign(P, G.Sign[Side], { Sx + 34, At.Y + 222 }, 17);
			Fitted(P, UTF8_TO_TCHAR((Side ? K.Right : K.Left)), { Sx + 62, At.Y + 204 }, 216, EFont::Sign, 30, Mustard, EAlign::Left);
			P.Wrapped(UTF8_TO_TCHAR(G.Side[Side]), { Sx + 20, At.Y + 248 }, 262, EFont::Bold, 23, Cream, 1.05f);
			for (int I = 0; I < Tide::Steps; ++I)
			{
				const Tide::Rung& R = Tide::Rungs[Entry][Side][I];
				const FVector2f A(Sx + 14, At.Y + 326 + I * 78);
				P.Circle(A + FVector2f(19, 24), 18, I == Tide::Steps - 1 ? Mustard : Teal, 3, Ink);
				P.Text(FString::FromInt(I + 1), A + FVector2f(19, 9), EFont::Black, 24, I == Tide::Steps - 1 ? Ink : Cream, EAlign::Center);
				Fitted(P, UTF8_TO_TCHAR(R.Name), A + FVector2f(48, 0), 340, EFont::ExtraBold, 25, I == Tide::Steps - 1 ? Mustard : Cream, EAlign::Left);
				P.Wrapped(UTF8_TO_TCHAR(R.Line), A + FVector2f(48, 29), 340, EFont::Bold, 20, Foam, 1.02f);
			}
		}
		return;
	}
	const Tide::Recipe& R = Tide::Recipes[Entry];
	P.Standing(Art(0, 0, 0, Entry), { Mid - 190, At.Y + 24 }, { 380, 380 });
	Fitted(P, UTF8_TO_TCHAR(R.Name), { Mid, At.Y + 416 }, 800, EFont::Sign, 54, Mustard);
	P.Wrapped(UTF8_TO_TCHAR(R.Line), { Left, At.Y + 494 }, Size.X - 68, EFont::Bold, 33, Cream, 1.12f, EAlign::Center);
	for (int Side = 0; Side < 2; ++Side)
	{
		const int K = Side ? R.B : R.A;
		const FVector2f C(Mid + (Side ? 190.f : -190.f), At.Y + 610);
		P.Standing(Art(K, 3), C - FVector2f(65, 0), { 130, 140 });
		Fitted(P, UTF8_TO_TCHAR(Tide::Kits[K].Name), C + FVector2f(0, 148), 300, EFont::ExtraBold, 28, Cream);
	}
	P.Text(TEXT("+"), { Mid, At.Y + 636 }, EFont::Black, 80, Mustard, EAlign::Center);
}

/** Everybody beaten goes into the book. Written down with the next save. */
void FTideBoard::Note(const Tide::Effect& E)
{
	if (!Drawn() && !bPretend && E.What == Tide::Cue::Pop && E.Type >= 0 && E.Type < Tide::Riders) { ++Toll[E.Type]; bTolled = true; }
}

FString FTideBoard::Tolls() const
{
	FString S;
	for (const int N : Toll) S += FString::Printf(TEXT("%s%d"), S.IsEmpty() ? TEXT("") : TEXT(","), N);
	return S;
}

void FTideBoard::Recall(const FString& Line)
{
	TArray<FString> Bits;
	Line.ParseIntoArray(Bits, TEXT(","));
	for (int I = 0; I < Bits.Num() && I < Tide::Riders; ++I) Toll[I] = FMath::Max(FCString::Atoi(*Bits[I]), 0);
}
