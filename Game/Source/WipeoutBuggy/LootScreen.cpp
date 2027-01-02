#include "LootScreen.h"
#include "WorldOff.h"
#include "Fingers.h"
#include "GameSettings.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CardSigns.h"
#include "Crowd.h"
#include "LootField.h"
#include "NameSpelling.h"
#include "Newcomers.h"
#include "RoundGame.h"
#include "Surprises.h"
#include "WeaponAct.h"

using namespace Sign;

namespace
{
	constexpr float BurstAt = 0.48f;  // the lid flies open and the signs come out
	constexpr float ReadyAt = 0.95f;  // earliest moment to choose, so a pressed boost button can't do it by accident
	constexpr float CardW = 462.f, CardH = 556.f, CardGap = 52.f, CardTop = 186.f;

	/** From one new sign to the next choice, for the same reason as ReadyAt. */
	constexpr float NewestReady = 0.6f;

	/** What a weapon has more of, in words people use. */
	FString Many(FName Weapon)
	{
		static const TMap<FName, FString> Words = { { "SharkPack", TEXT("Sharks") }, { "BeachBall", TEXT("Balls") }, { "CoconutMortar", TEXT("Coconuts") }, { "RubberDuckArmy", TEXT("Ducks") }, { "BoomerangSurfboard", TEXT("Boards") }, { "BubbleBlower", TEXT("Bubbles") },
			{ "TornadoDrift", TEXT("Tornadoes") }, { "HarpoonChain", TEXT("Dogs") }, { "GiantOctopus", TEXT("Arms") }, { "InflatableFlamingo", TEXT("Flamingos") }, { "MeteorLanding", TEXT("Meteors") }, { "PersonalWave", TEXT("Waves") } };
		if (const FWeaponActMaker* M = FWeaponActMaker::Find(Weapon)) return M->Many;
		const FString* W = Words.Find(Weapon);
		return W ? *W : TEXT("Shots");
	}
	/** Some names bring their own exclamation mark. */
	FString WithBang(const FString& S) { return S.EndsWith(TEXT("!")) ? S : S + TEXT("!"); }
	/** The middle of a slot, from the corner of the box: weapons above, effects below, both rows in its middle and their badges clear of the frame. */
	FVector2f SlotSpot(bool bEffect, int32 i) { return bEffect ? FVector2f(56.f + i * 68.f + 29.f, 128.f) : FVector2f(22.f + i * 79.f + 36.f, 50.f); }
	/** The box around them: six places, and in a trip sometimes more. */
	float SlotsWide(const FLoadout& Load) { return 516.f + 79.f * FMath::Max(Load.MoreWeapons, Load.MoreEffects); }
	FString MorePercent(float Share) { return FString::Printf(TEXT("%s%d%%"), Share < 0.f ? TEXT("−") : TEXT("+"), FMath::RoundToInt(FMath::Abs(Share) * 100.f)); }
	const FLinearColor BitColors[5] = { Mustard, Red, Teal, Cream, Hex(0x6FC6FF) };
}

FString FLootScreen::Icon(FName Name)
{
	FString Out;
	// Cut at the capital letters, so it has to be the data's spelling.
	const FString In = FSpelled::Of(Name);
	for (int32 i = 0; i < In.Len(); ++i) { if (i && FChar::IsUpper(In[i]) && !FChar::IsUpper(In[i - 1])) Out += TEXT('-'); Out += FChar::ToLower(In[i]); }
	return Out;
}

bool FLootScreen::Change(const FLoadout& Load, const FOffer& O, FString& What, FString& By)
{
	if (O.bEffect)
	{
		const FEffectInfo* E = Load.Effect(O.Name);
		if (!E) return false;
		struct FWord { const TCHAR* Effect; const TCHAR* What; int32 Kind; }; // 0 percent, 1 a number, 2 metres, 3 seconds
		static const FWord Words[] = { { TEXT("MoreAtOnce"), TEXT("Extras"), 1 }, { TEXT("BiggerArea"), TEXT("Size"), 0 }, { TEXT("FasterFiring"), TEXT("Fire rate"), 0 }, { TEXT("LongerLasting"), TEXT("Time"), 0 }, { TEXT("Bounce"), TEXT("Extra hits"), 1 }, { TEXT("CriticalHits"), TEXT("Chance"), 0 },
			{ TEXT("SpeedIsPower"), TEXT("Damage"), 0 }, { TEXT("AirTime"), TEXT("Damage"), 0 }, { TEXT("GiantMode"), TEXT("Crushing"), 1 }, { TEXT("Lucky"), TEXT("Luck"), 0 }, { TEXT("Magnet"), TEXT("Reach"), 2 }, { TEXT("BigTank"), TEXT("Boost"), 3 }, { TEXT("Armor"), TEXT("Damage taken"), 0 },
			{ TEXT("ChainReaction"), TEXT("Chance"), 0 }, { TEXT("LastStand"), TEXT("Damage"), 0 },
			{ TEXT("WetSocks"), TEXT("Slowdown"), 0 }, { TEXT("Grudge"), TEXT("Per step"), 0 }, { TEXT("ShowOff"), TEXT("Reloads"), 1 }, { TEXT("Snacks"), TEXT("Chance"), 0 }, { TEXT("CactusHug"), TEXT("Hurts them"), 0 } };
		for (const FWord& W : Words) if (O.Name == W.Effect)
		{
			What = W.What;
			// The effect replaces its previous bonus. A rise from +38% to +60% isn't 22% faster.
			const auto Bonus = [&](int32 Level)
			{
				const float D = E->Level[FMath::Clamp(Level - 1, 0, 2)];
				if (W.Kind == 0) return MorePercent(D);
				if (W.Kind == 2) return FString::Printf(TEXT("+%d m"), FMath::RoundToInt(D));
				if (W.Kind == 3) return FString::Printf(TEXT("+%.1f s"), D);
				return FString::Printf(TEXT("+%d"), FMath::RoundToInt(D));
			};
			By = Bonus(O.To);
			if (O.From && FCardSigns::bBefore) By = Bonus(O.From) + TEXT(" to ") + By;
			return true;
		}
		return false;
	}
	if (!O.From) return false;
	const FWeaponLevelInfo& A = FGameData::Get().Weapon(O.Name, O.From);
	const FWeaponLevelInfo& B = FGameData::Get().Weapon(O.Name, O.To);
	if (B.Count > A.Count) { What = Many(O.Name); By = FString::Printf(TEXT("+%d"), B.Count - A.Count); return true; }
	// MoveBirds uses a fixed orbit speed at every level. A landing has no reload timer either.
	const FWeaponInfo* Info = Load.Weapon(O.Name);
	const bool bTimed = O.Name != "InflatableFlamingo" && Info && Info->Trigger != "Landing";
	// Otherwise whatever grows the most
	const auto Grown = [](float X, float Y) { return X > 0.01f ? Y / X - 1.f : 0.f; };
	const TPair<const TCHAR*, float> All[] = { { TEXT("Damage"), Grown(A.Damage, B.Damage) }, { TEXT("Size"), FMath::Max(Grown(A.Radius, B.Radius), Grown(A.Arc, B.Arc)) }, { TEXT("Reach"), Grown(A.Reach, B.Reach) }, { TEXT("Time"), FMath::Max(Grown(A.Seconds, B.Seconds), Grown(A.StopSeconds, B.StopSeconds)) },
		{ TEXT("Speed"), bTimed ? Grown(B.Interval, A.Interval) : 0.f }, { TEXT("Bounces"), Grown((float)A.Bounces, (float)B.Bounces) } };
	int32 Best = 0;
	for (int32 i = 1; i < UE_ARRAY_COUNT(All); ++i) if (All[i].Value > All[Best].Value) Best = i;
	if (All[Best].Value < 0.02f) return false;
	What = All[Best].Key; By = MorePercent(All[Best].Value);
	return true;
}

FString FLootScreen::TrickLine(const FLoadout& Load, const FOffer& O)
{
	const FEvolution* E = O.Evolves.IsNone() ? nullptr : FLoadout::Evolution(O.Evolves);
	const FEffectInfo* K = Load.Effect(O.Key);
	const FWeaponInfo* W = Load.Weapon(O.Evolves);
	if (!E || !K || !W) return FString();
	if (O.bEvolves) return TEXT("New trick now: ") + WithBang(E->DisplayName);
	// What is still missing, seen from what is on this sign
	return FString::Printf(TEXT("%s at the last level: %s"), O.bEffect ? *W->DisplayName : *(TEXT("With ") + K->DisplayName), *E->DisplayName);
}

// ---------------------------------------------------------------- the slots

/** Effects are purple, and a weapon that has learned its trick wears their color around it. */
void FLootScreen::TrickRing(const FPainter& P, FVector2f Mid, float Radius) { P.Circle(Mid, Radius + 7.f, Ink); P.Circle(Mid, Radius + 4.f, Purple); }

FVector2f FLootScreen::SlotMiddle(const FLoadout& Load, const FOffer& O, float InW, float InH, float& Size)
{
	const TArray<FCarried>& In = O.bEffect ? Load.Effects : Load.Weapons;
	int32 i = In.IndexOfByPredicate([&](const FCarried& C) { return C.Name == O.Name; });
	if (i == INDEX_NONE) i = FMath::Min(In.Num(), 5 + (O.bEffect ? Load.MoreEffects : Load.MoreWeapons));
	const FVector2f At(InW - 28.f - SlotsWide(Load), InH - 28.f - 178.f);
	Size = O.bEffect ? 58.f : 72.f;
	return At + SlotSpot(O.bEffect, i);
}

void FLootScreen::Slots(const FPainter& P, const ARoundGame& Round, float InW, float InH, double InNow, const FOffer* Hot)
{
	const FLoadout& Load = Round.Arms()->Load;
	const FVector2f At(InW - 28.f - SlotsWide(Load), InH - 28.f - 178.f);
	P.Plate(EPlate::Navy, At, { SlotsWide(Load), 178 });
	const double Clock = Round.Crowd()->Clock();
	const int32 MostWeapon = FMath::RoundToInt(Round.Rule("WeaponMaxLevel")), MostEffect = FMath::RoundToInt(Round.Rule("EffectMaxLevel"));
	if (Sign::bBatch)
	{
		TArray<FVector3f, TInlineAllocator<12>> EmptyOuter, EmptyInner;
		struct FBadge { FVector2f At; float Wide, Px; FString Text; bool bMax; };
		TArray<FBadge, TInlineAllocator<12>> Badges;
		for (int32 Row = 0; Row < 2; ++Row)
		{
			const TArray<FCarried>& In = Row ? Load.Effects : Load.Weapons;
			const float Size = Row ? 58.f : 72.f;
			int32 Glow = INDEX_NONE;
			if (Hot && Hot->bEffect == (Row == 1)) { Glow = In.IndexOfByPredicate([&](const FCarried& C) { return C.Name == Hot->Name; }); if (Glow == INDEX_NONE) Glow = In.Num(); }
			for (int32 i = 0; i < 6 + (Row ? Load.MoreEffects : Load.MoreWeapons); ++i)
			{
				const FVector2f Mid = At + SlotSpot(Row == 1, i);
				if (i == Glow) { const float R = Size * .5f + 6.f + 2.f * FMath::Sin(InNow * 9.0); P.Circle(Mid, R + 4.f, Ink); P.Circle(Mid, R, Mustard); }
				if (!In.IsValidIndex(i))
				{
					if (i != Glow) { EmptyOuter.Emplace(Mid.X, Mid.Y, Size * .5f); EmptyInner.Emplace(Mid.X, Mid.Y, Size * .5f - 3.f); }
					continue;
				}
				const float Shot = Row ? 9.f : float(Clock - Round.Arms()->FiredAt(In[i].Name)), Kick = Shot >= 0.f ? 1.f + .2f * FMath::Exp(-Shot * 9.f) : 1.f, S = Size * Kick;
				if (!Row && i != Glow && Load.HasTrick(In[i].Name)) TrickRing(P, Mid, S * .5f);
				P.Image(Icon(In[i].Name), Mid - FVector2f(S, S) * .5f, { S, S });
				const FWeaponInfo* Info = Row ? nullptr : Load.Weapon(In[i].Name);
				const bool bMax = (Info && Info->bSuper) || In[i].Level >= (Row ? MostEffect : MostWeapon);
				const FString Text = bMax ? TEXT("MAX") : FString::FromInt(In[i].Level);
				const float Px = bMax ? 21.f : 24.f, Wide = bMax ? Measure(Text, Font(EFont::Black, Px)).X + 14.f : 32.f;
				Badges.Add({ Mid + FVector2f(Size * .5f + 6.f - Wide, Size * .5f - 24.f), Wide, Px, Text, bMax });
			}
		}
		if (EmptyOuter.Num())
		{
			P.Discs(EmptyOuter, Hex(0x0E1B28, .55f), 0.f, Cream, 20);
			P.Discs(EmptyOuter, Hex(0xFBF0D0, .16f), 0.f, Cream, 20);
			P.Discs(EmptyInner, Hex(0x14222F), 0.f, Cream, 20);
		}
		if (Badges.Num())
		{
			++P.Layer;
			for (const FBadge& B : Badges) P.FillSame(B.At - FVector2f(3, 3), { B.Wide + 6.f, 36.f }, B.bMax ? Ink : Cream, 18.f);
			++P.Layer;
			for (const FBadge& B : Badges) P.FillSame(B.At, { B.Wide, 30.f }, B.bMax ? Mustard : Ink, 15.f);
			++P.Layer;
			for (const FBadge& B : Badges) P.TextSame(B.Text, B.At + FVector2f(B.Wide * .5f, B.bMax ? 2.f : 0.f), EFont::Black, B.Px, B.bMax ? Ink : Cream, EAlign::Center);
		}
		return;
	}
	for (int32 Row = 0; Row < 2; ++Row)
	{
		const TArray<FCarried>& In = Row ? Load.Effects : Load.Weapons;
		const float Size = Row ? 58.f : 72.f;
		int32 Glow = INDEX_NONE;
		if (Hot && Hot->bEffect == (Row == 1)) { Glow = In.IndexOfByPredicate([&](const FCarried& C) { return C.Name == Hot->Name; }); if (Glow == INDEX_NONE) Glow = In.Num(); }
		for (int32 i = 0; i < 6 + (Row ? Load.MoreEffects : Load.MoreWeapons); ++i)
		{
			const FVector2f Mid = At + SlotSpot(Row == 1, i);
			if (i == Glow) { const float R = Size * .5f + 6.f + 2.f * FMath::Sin(InNow * 9.0); P.Circle(Mid, R + 4.f, Ink); P.Circle(Mid, R, Mustard); }
			if (!In.IsValidIndex(i))
			{
				if (i != Glow) { P.Circle(Mid, Size * .5f, Hex(0x0E1B28, .55f)); P.Circle(Mid, Size * .5f, Hex(0xFBF0D0, .16f)); P.Circle(Mid, Size * .5f - 3.f, Hex(0x14222F)); }
				continue;
			}
			// A slot jumps when its weapon fires.
			const float Shot = Row ? 9.f : float(Clock - Round.Arms()->FiredAt(In[i].Name)), Kick = Shot >= 0.f ? 1.f + .2f * FMath::Exp(-Shot * 9.f) : 1.f, S = Size * Kick;
			if (!Row && i != Glow && Load.HasTrick(In[i].Name)) TrickRing(P, Mid, S * .5f);
			P.Image(Icon(In[i].Name), Mid - FVector2f(S, S) * .5f, { S, S });
			const FWeaponInfo* Info = Row ? nullptr : Load.Weapon(In[i].Name);
			const bool bMax = (Info && Info->bSuper) || In[i].Level >= (Row ? MostEffect : MostWeapon);
			const FString Text = bMax ? TEXT("MAX") : FString::FromInt(In[i].Level);
			const float Px = bMax ? 21.f : 24.f, Wide = bMax ? Measure(Text, Font(EFont::Black, Px)).X + 14.f : 32.f;
			const FVector2f B = Mid + FVector2f(Size * .5f + 6.f - Wide, Size * .5f - 24.f);
			P.Outlined(B, { Wide, 30 }, bMax ? Mustard : Ink, 15, 3, bMax ? Ink : Cream);
			P.Text(Text, B + FVector2f(Wide * .5f, bMax ? 2.f : 0.f), EFont::Black, Px, bMax ? Ink : Cream, EAlign::Center);
		}
	}
}

// ---------------------------------------------------------------- one sign

namespace { void Ropes(const FPainter& P) { P.Rope(70, 10); P.Rope(CardW - 88, 10); } }

namespace
{
	/** One line in the middle that gets smaller instead of longer. */
	void BoxLine(const FPainter& P, const FString& S, FVector2f Mid, float Room, float Px, const FLinearColor& C)
	{
		const float K = FMath::Min(1.f, Room / FMath::Max(Measure(S, Font(EFont::ExtraBold, Px)).X, 1.f));
		P.Text(S, Mid + FVector2f(0, Px * (1.f - K) * .6f), EFont::ExtraBold, Px * K, C, EAlign::Center);
	}
	/** One thing a merge or a trick needs: bright with a check when it's done, "2/5" when it's on its way, gray when it's missing. Either: two effects that would both do. */
	void Part(const FPainter& P, const FLoadout& Load, FName Name, int32 Level, int32 Need, FVector2f At, float Cell, const FRecipe* Either = nullptr)
	{
		const FLinearColor Gray(.16f, .18f, .2f, .75f);
		const FVector2f Mid = At + FVector2f(Cell, Cell) * .5f;
		if (!Level) { P.Circle(Mid, Cell * .5f, Hex(0xFBF0D0, .45f)); P.Circle(Mid, Cell * .5f - 4.f, Ink); }
		if (Either)
		{
			const float Half = Cell * .54f;
			P.Image(FLootScreen::Icon(Either->Effect), At + FVector2f(2, 2), { Half, Half }, Gray);
			P.Image(FLootScreen::Icon(Either->Effect2), At + FVector2f(Cell - Half - 2, Cell - Half - 2), { Half, Half }, Gray);
			P.Text(TEXT("or"), At + FVector2f(Cell * .8f, -2), EFont::Black, 26, Cream, EAlign::Center, 4);
		}
		else P.Image(FLootScreen::Icon(Name), At, { Cell, Cell }, Level ? FLinearColor::White : Gray);
		if (Level >= Need) P.Piece(TEXT("check"), At + FVector2f(Cell - 30, Cell - 32), { 38, 38 });
		else if (Level)
		{
			P.Outlined(At + FVector2f(Cell - 44, Cell - 32), { 54, 34 }, NavyLight, 8, 3, Cream);
			P.Text(FString::Printf(TEXT("%d/%d"), Level, Need), At + FVector2f(Cell - 17, Cell - 33), EFont::Black, 27, Cream, EAlign::Center);
		}
	}
}

void FLootScreen::Card(const FPainter& P, const ARoundGame& Round, const FOffer& O, int32 Number, bool bFocus, bool bIcon) const
{
	const FLoadout& Load = Round.Arms()->Load;
	const FWeaponInfo* W1 = O.bEffect ? nullptr : Load.Weapon(O.Name);
	const FEffectInfo* E1 = O.bEffect ? Load.Effect(O.Name) : nullptr;
	const float High = CardHigh();
	const FVector2f Size(CardW, High);
	if (bFocus) P.FocusRing({ 0, 0 }, Size, 18, bThrowing ? Red : Mustard);
	P.Plate(O.bEffect ? EPlate::Teal : EPlate::Red, { 0, 0 }, Size);
	P.Text(O.bEffect ? TEXT("EFFECT") : TEXT("WEAPON"), { 26, 24 }, EFont::ExtraBold, 25);
	if (!O.From)
	{
		P.Outlined({ CardW - 100, 22 }, { 74, 38 }, Mustard, 8, 3);
		P.Text(TEXT("NEW"), { CardW - 63, 26 }, EFont::ExtraBold, 25, Ink, EAlign::Center);
	}
	if (O.Rarity)
	{
		// Rare finds give more than one level at once.
		const FPainter T = P.Group({ 20, 62 }, { 110, 42 }, 1.f + .03f * FMath::Sin(Now * 7.0), -5.f);
		T.Outlined({ 0, 0 }, { O.Rarity == 2 ? 104.f : 96.f, 40 }, O.Rarity == 2 ? Purple : Water, 8, 4, Cream);
		T.Text(O.Rarity == 2 ? TEXT("EPIC!") : TEXT("RARE!"), { O.Rarity == 2 ? 52.f : 48.f, 2 }, EFont::Sign, 25, Cream, EAlign::Center);
		P.Layer = T.Layer;
	}
	if (bIcon) { const float S = 212.f * (bFocus ? 1.f + .04f * FMath::Sin(Now * 8.0) : 1.f); P.Image(Icon(O.Name), { CardW * .5f - S * .5f, 8.f - S * .5f }, { S, S }); }

	const FString Name = W1 ? W1->DisplayName : E1 ? E1->DisplayName : FSpelled::Of(O.Name);
	const bool bTwo = Measure(Name, Font(EFont::Sign, 41)).X > CardW - 60.f;
	P.Wrapped(Name, { 30, bTwo ? 112.f : 132.f }, CardW - 60.f, EFont::Sign, 41, Cream, 1.05f, EAlign::Center);
	// What a new thing is, or what the next level adds
	FString Text = W1 ? O.From ? FGameData::Get().Weapon(O.Name, O.To).New : W1->What : E1 ? E1->What : FString();
	if (Text.Len() && !Text.EndsWith(TEXT("."))) Text += TEXT(".");
	const bool bShort = IsShort();
	float TextPx = bShort ? 32.f : 29.f;
	if (bShort) while (TextPx > 22.f && LineCount(Text, CardW - 56.f, Font(EFont::Bold, TextPx)) > 2) TextPx -= 1.f;
	const float Th = P.Wrapped(Text, { bShort ? 28.f : 34.f, bShort ? 200.f : 208.f }, CardW - (bShort ? 56.f : 68.f), EFont::Bold, TextPx, Cream, bShort ? 1.12f : 1.17f, EAlign::Center);

	// The dark chip: levels, and the one number that matters
	FString What, By;
	const bool bChange = Change(Load, O, What, By);
	const auto Bold = [](const FString& S) { return Measure(S, Font(EFont::ExtraBold, 28)).X; };
	const FString From = FString::Printf(TEXT("Level %d"), O.From), To = FString::FromInt(O.To), Slot = O.From ? FString() : O.To > 1 ? FString::Printf(TEXT("Starts at level %d"), O.To) : FString(TEXT("Fills an empty slot"));
	const float Left = O.From ? Bold(From) + 50.f + Bold(To) : bChange && O.To == 1 ? 0.f : Bold(Slot), Right = bChange ? Bold(What) + 10.f + Measure(By, Font(EFont::Black, 28)).X : 0.f, Bar = Left > 0.f && Right > 0.f ? 28.f : 0.f;
	const float Wide = Left + Bar + Right + 36.f, ChipY = 208.f + FMath::Max(Th, 68.f) + 10.f;
	if (!bThrowing) // then something bigger hangs here
	{
		// The longest ones get a little smaller, so they stay on the card.
		const FPainter Q = P.Group({ CardW * .5f - Wide * .5f, ChipY }, { Wide, 50 }, FMath::Min(1.f, (CardW - 60.f) / Wide));
		float X = 18.f;
		Q.Fill({ 0, 0 }, { Wide, 50 }, Ink, 10);
		if (O.From)
		{
			Q.Text(From, { X, 7 }, EFont::ExtraBold, 28); X += Bold(From) + 12.f;
			Q.Line(TArray<FVector2f>{ { X, 26 }, { X + 24, 26 } }, Cream, 3.f); Q.Line(TArray<FVector2f>{ { X + 16, 18 }, { X + 25, 26 }, { X + 16, 34 } }, Cream, 3.f); X += 38.f;
			Q.Text(To, { X, 7 }, EFont::ExtraBold, 28); X += Bold(To);
		}
		else if (Left > 0.f) { Q.Text(Slot, { X, 7 }, EFont::ExtraBold, 28); X += Left; }
		if (Bar > 0.f) { Q.Fill({ X + 12, 12 }, { 4, 26 }, Hex(0xFBF0D0, .35f)); X += Bar; }
		if (bChange) { Q.Text(What, { X, 7 }, EFont::ExtraBold, 28); Q.Text(By, { X + Bold(What) + 10.f, 7 }, EFont::Black, 28, Mustard); }
		P.Layer = Q.Layer;
	}

	// How it works, in small signs that hang at the same height on every card
	if (ShowsSigns()) FCardSigns::Paint(P, Load, O, { 18, High - 20 - 158 - 10 - FCardSigns::High }, CardW - 36);

	// Leads to a super weapon
	const FString Trick = TrickLine(Load, O);
	const FLinearColor Lilac = Hex(0xD3AEFF);
	const auto TrickText = [&](FVector2f Mid, float Room) { const float Px = 25.f * FMath::Min(1.f, Room / FMath::Max(Measure(Trick, Font(EFont::ExtraBold, 25)).X, 1.f)); P.Text(Trick, Mid, EFont::ExtraBold, Px, Lilac, EAlign::Center); };
	const FRecipe* R = O.LeadsTo.IsNone() ? nullptr : Load.Recipe(O.LeadsTo);
	if (bShort && !R && Trick.Len())
	{
		// A trick without a merge: its name, and the two things that bring it.
		const FEvolution* E = FLoadout::Evolution(O.Evolves);
		const FWeaponInfo* Who = Load.Weapon(O.Evolves);
		const FVector2f At(18, High - 18 - 186), Box(CardW - 36, 186);
		if (O.bEvolves) { const float G = 5.f + 2.f * FMath::Sin(Now * 7.8); P.Fill(At - FVector2f(G, G), Box + FVector2f(G, G) * 2.f, Purple, 12 + G); }
		P.Fill(At, Box, Ink, 12);
		const int32 Max = FMath::RoundToInt(Round.Rule("WeaponMaxLevel"));
		if (E && Who)
		{
			BoxLine(P, O.bEvolves ? Trick : FString::Printf(TEXT("New trick at level %d:"), Max), At + FVector2f(Box.X * .5f, 14), Box.X - 20.f, 28, Lilac);
			if (!O.bEvolves) BoxLine(P, E->DisplayName, At + FVector2f(Box.X * .5f, 46), Box.X - 20.f, 28, Cream);
			const FVector2f Row = At + FVector2f(Box.X * .5f - 96.f, 90);
			Part(P, Load, O.Evolves, O.Name == O.Evolves ? O.To : Load.WeaponLevel(O.Evolves), Max, Row, 86.f);
			P.Text(TEXT("+"), Row + FVector2f(96, 20), EFont::Black, 34, Cream, EAlign::Center);
			Part(P, Load, O.Key, O.Name == O.Key ? O.To : Load.EffectLevel(O.Key), 1, Row + FVector2f(106, 0), 86.f);
		}
	}
	else if (!R && Trick.Len())
	{
		const FVector2f At(18, High - 20 - 74), Box(CardW - 36, 60);
		if (O.bEvolves) { const float G = 5.f + 2.f * FMath::Sin(Now * 7.8); P.Fill(At - FVector2f(G, G), Box + FVector2f(G, G) * 2.f, Purple, 12 + G); }
		P.Fill(At, Box, Ink, 12);
		TrickText(At + FVector2f(Box.X * .5f, 15), Box.X - 24.f);
	}
	if (R && bShort)
	{
		// The same box as on the PC, made for a phone: what it leads to, and what that needs, with a check for what is there.
		const FVector2f At(18, High - 18 - 186), Box(CardW - 36, 186);
		if (O.bEvolves || O.bCompletes) { const float G = 5.f + 2.f * FMath::Sin(Now * 7.8); P.Fill(At - FVector2f(G, G), Box + FVector2f(G, G) * 2.f, O.bEvolves ? Purple : Mustard, 12 + G); }
		P.Fill(At, Box, Ink, 12);
		const FWeaponInfo* Super = Load.Weapon(R->Name);
		const int32 Max = FMath::RoundToInt(Round.Rule("WeaponMaxLevel"));
		const FEvolution* E = Trick.Len() ? FLoadout::Evolution(O.Evolves) : nullptr;
		if (E) BoxLine(P, O.bEvolves ? Trick : FString::Printf(TEXT("Trick at level %d: %s"), Max, *E->DisplayName), At + FVector2f(Box.X * .5f, 8), Box.X - 20.f, 27, Lilac);
		const FString Soon = TEXT("Soon in a chest: ") + WithBang(Super->DisplayName);
		const FString Title = !O.bCompletes ? TEXT("Leads to: ") + Super->DisplayName : Measure(Soon, Font(EFont::ExtraBold, 29)).X < Box.X - 20.f ? Soon : TEXT("Makes ") + WithBang(Super->DisplayName);
		BoxLine(P, Title, At + FVector2f(Box.X * .5f, E ? 41 : 24), Box.X - 20.f, O.bCompletes ? 31 : 29, Mustard);
		const FName Parts[3] = { R->Weapon1, R->Weapon2, Load.KeyOf(*R, O.Name) };
		constexpr float Cell = 86.f, Gap = 20.f;
		float Px = At.X + Box.X * .5f - (Cell * 4 + 8 + Gap * 3) * .5f; const float Py = At.Y + (E ? 88.f : 80.f);
		for (int32 i = 0; i < 3; ++i)
		{
			const int32 Level = O.Name == Parts[i] ? O.To : i == 2 ? Load.KeyLevel(*R) : Load.WeaponLevel(Parts[i]);
			Part(P, Load, Parts[i], Level, i == 2 ? R->EffectLevel : Max, { Px, Py }, Cell, i == 2 && !Level && Load.EitherKey(*R) ? R : nullptr);
			P.Text(i < 2 ? TEXT("+") : TEXT("="), { Px + Cell + Gap * .5f, Py + 20 }, EFont::Black, 34, Cream, EAlign::Center);
			Px += Cell + Gap;
		}
		P.Image(Icon(R->Name), { Px, Py - 4 }, { Cell + 8, Cell + 8 });
	}
	if (R && !bShort)
	{
		const FVector2f At(18, High - 20 - 158), Box(CardW - 36, 158);
		if (O.bEvolves) { const float G = 5.f + 2.f * FMath::Sin(Now * 7.8); P.Fill(At - FVector2f(G, G), Box + FVector2f(G, G) * 2.f, Purple, 12 + G); }
		else if (O.bCompletes) { const float G = 5.f + 2.f * FMath::Sin(Now * 7.8); P.Fill(At - FVector2f(G, G), Box + FVector2f(G, G) * 2.f, Mustard, 12 + G); }
		P.Fill(At, Box, Ink, 12);
		P.Hazard(At + FVector2f(6, 0), { Box.X - 12, 13 });
		const FWeaponInfo* Super = Load.Weapon(R->Name);
		// The trick comes first and the merge after it, so it's the second line.
		const bool bBoth = Trick.Len() > 0;
		const FString Title = O.bCompletes ? TEXT("Soon in a chest: ") + WithBang(Super->DisplayName) : FString::Printf(TEXT("Leads to: %s"), *Super->DisplayName);
		if (bBoth) TrickText(At + FVector2f(Box.X * .5f, 13), Box.X - 24.f);
		P.Text(Title, At + FVector2f(Box.X * .5f, bBoth ? 43 : 16), EFont::ExtraBold, bBoth ? 24 : 26, Mustard, EAlign::Center);
		const int32 Max = FMath::RoundToInt(Round.Rule("WeaponMaxLevel"));
		const FName Parts[3] = { R->Weapon1, R->Weapon2, Load.KeyOf(*R, O.Name) };
		const float Cell = bBoth ? 70.f : 78.f, Gap = 27.f;
		float Px = At.X + Box.X * .5f - (Cell * 4 + 8 + Gap * 3) * .5f; const float Py = At.Y + (bBoth ? 80.f : 58.f);
		for (int32 i = 0; i < 3; ++i)
		{
			const bool bEffect = i == 2;
			const int32 Level = O.Name == Parts[i] ? O.To : bEffect ? Load.KeyLevel(*R) : Load.WeaponLevel(Parts[i]), Need = bEffect ? R->EffectLevel : Max;
			if (!Level) { P.Circle({ Px + Cell * .5f, Py + Cell * .5f }, Cell * .5f, Hex(0xFBF0D0, .45f)); P.Circle({ Px + Cell * .5f, Py + Cell * .5f }, Cell * .5f - 4.f, Ink); }
			if (bEffect && !Level && Load.EitherKey(*R))
			{
				// Either of the two will do.
				const float Half = Cell * .54f;
				P.Image(Icon(R->Effect), { Px + 2, Py + 2 }, { Half, Half }, FLinearColor(.16f, .18f, .2f, .75f));
				P.Image(Icon(R->Effect2), { Px + Cell - Half - 2, Py + Cell - Half - 2 }, { Half, Half }, FLinearColor(.16f, .18f, .2f, .75f));
				P.Text(TEXT("or"), { Px + Cell * .78f, Py + 2 }, EFont::Black, 20, Cream, EAlign::Center, 3);
			}
			else P.Image(Icon(Parts[i]), { Px, Py }, { Cell, Cell }, Level ? FLinearColor::White : FLinearColor(.16f, .18f, .2f, .75f));
			if (Level >= Need) P.Piece(TEXT("check"), { Px + Cell - 26, Py + Cell - 28 }, { 32, 32 });
			else if (Level)
			{
				const FString S = FString::Printf(TEXT("%d/%d"), Level, Need);
				P.Outlined({ Px + Cell - 36, Py + Cell - 26 }, { 44, 28 }, NavyLight, 8, 3, Cream); P.Text(S, { Px + Cell - 14, Py + Cell - 26 }, EFont::Black, 22, Cream, EAlign::Center);
			}
			P.Text(i < 2 ? TEXT("+") : TEXT("="), { Px + Cell + Gap * .5f, Py + 18 }, EFont::Black, 32, Cream, EAlign::Center);
			Px += Cell + Gap;
		}
		P.Image(Icon(R->Name), { Px, Py - 4 }, { Cell + 8, Cell + 8 });
	}
	if (bThrowing)
	{
		// What it means for something the car already has, right where the levels are.
		const FString Stays = !Round.Loot()->CanThrow(Number - 1) ? FString(TEXT("Only rare card left")) : O.From ? FString::Printf(TEXT("Level %d for this round"), O.From) : FString(TEXT("Never again this round"));
		const float Wd = Bold(Stays) + 44.f;
		P.Outlined({ CardW * .5f - Wd * .5f, ChipY - 3 }, { Wd, 56 }, DarkRed, 10, 4, Cream);
		P.Text(Stays, { CardW * .5f, ChipY + 7 }, EFont::ExtraBold, 28, Cream, EAlign::Center);
		if (bFocus) for (const float D : { -1.f, 1.f }) { P.Line({ FVector2f(CardW * .5f - 78.f * D, -70.f), FVector2f(CardW * .5f + 78.f * D, 86.f) }, Ink, 28.f); P.Line({ FVector2f(CardW * .5f - 74.f * D, -66.f), FVector2f(CardW * .5f + 74.f * D, 82.f) }, Red, 18.f); }
	}
	if (!P.bPad || bFocus)
	{
		const FKeyName K = FGameSettings::Get().PickHint(Number - 1);
		P.Key(K, { CardW * .5f - FPainter::KeyWidth(K, P.bPad, 1.24f) * .5f, High - 25 }, 1.24f);
	}
}

bool FLootScreen::ShowsSigns() const { return FCardSigns::bShow && !IsShort(); }
bool FLootScreen::IsShort() const { return Fingers::Used() && bSmallCards && (Step == EStep::Signs || Step == EStep::Chosen || Step == EStep::Closed); }
float FLootScreen::CardHigh() const { return IsShort() ? 550.f : CardH + (ShowsSigns() ? FCardSigns::High + 8.f : 0.f); }

/** What the car carries. Small on a phone, where the cards need the room. */
void FLootScreen::Carries(const FPainter& P, const ARoundGame& Round, const FOffer* Hot) const
{
	if (!Fingers::Used()) { Slots(P, Round, W, H, Now, Hot); return; }
	const FPainter Q = P.Group({ W * .42f, H * .42f }, { W, H }, .58f, 0.f, { 0, 0 });
	Slots(Q, Round, W, H, Now, Hot);
	P.Layer = Q.Layer;
}

/** Four cards on a phone hang closer together, so their letters can stay bigger. */
float FLootScreen::GapOf(int32 Cards) { return Fingers::Used() && Cards > 3 ? 16.f : CardGap; }
float FLootScreen::Fit(int32 Cards) const { return FMath::Min(1.f, (W - 48.f) / FMath::Max(Cards * CardW + (Cards - 1) * GapOf(Cards), 1.f)); }

// ---------------------------------------------------------------- new signs, and throwing one out

void FLootScreen::Buttons(const FPainter& P, ARoundGame& Round, FSpots& Spots, bool bReady)
{
	const ALootField& Loot = *Round.Loot();
	struct FButton { FName Id; const TCHAR* Key; const TCHAR* Pad; FString Text, More; bool bOn; TFunction<void()> Act; };
	TArray<FButton, TInlineAllocator<2>> All;
	if (bThrowing) All.Add({ "LootThrow", TEXT("X"), TEXT("B"), TEXT("Never mind"), TEXT("Keep them all"), true, [this, &Round, &Spots] { Throwing(false, Round, Spots); } });
	else
	{
		// Somebody who switched one of them off never sees its button.
		if (ALootField::MostRolls() > 0)
		{
			const int32 Left = Loot.RollsLeft();
			const bool bCan = Loot.CanRoll();
			All.Add({ "LootRoll", TEXT("R"), TEXT("X"), TEXT("New cards"), Left <= 0 ? FString(TEXT("Again next wave")) : !bCan ? FString(TEXT("Nothing else left")) : Left > 1 ? FString::Printf(TEXT("%d left this wave"), Left) : FString(TEXT("One roll per wave")), bCan, [this, &Round] { RollAgain(Round); } });
		}
		if (ALootField::MostThrows() > 0)
		{
			const int32 Left = Loot.ThrowsLeft();
			// What went last is worth more than "no": it says what the chests won't bring.
			FString Out = TEXT("Done for this round");
			for (const FName N : Round.Arms()->Load.ThrownOut) { const FWeaponInfo* A = Round.Arms()->Load.Weapon(N); const FEffectInfo* B = Round.Arms()->Load.Effect(N); if (A || B) Out = TEXT("Gone: ") + (A ? A->DisplayName : B->DisplayName); }
			bool bAny = false; for (int32 i = 0; i < Loot.Offers().Num(); ++i) bAny |= Loot.CanThrow(i);
			All.Add({ "LootThrow", TEXT("X"), TEXT("Y"), TEXT("Throw one out"), Left <= 0 ? Out : Left > 1 ? FString::Printf(TEXT("%d left this round"), Left) : FString(TEXT("Once this round")), bAny, [this, &Round, &Spots] { Throwing(true, Round, Spots); } });
		}
	}
	// Side by side left of the chest, or one over the other when the window is too narrow for that.
	const bool bTouch = Fingers::Used();
	const float Wide = bTouch ? 310.f : 344.f, Gap = 14.f;
	const bool bRow = bTouch || 30.f + 2 * Wide + Gap < W * .5f - 215.f;
	const float High = bTouch ? 100.f : bRow ? 92.f : 84.f, Low = H - (bTouch ? 8.f : 30.f);
	float Top = Low;
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FButton& B = All[i];
		const FVector2f At = bRow ? FVector2f(30.f + i * (Wide + Gap), Low - High) : FVector2f(30.f, Low - High - (All.Num() - 1 - i) * (High + 10.f)), Size(Wide, High);
		Top = FMath::Min(Top, At.Y);
		const bool bFocus = B.bOn && bReady && Spots.Is(B.Id);
		if (bFocus) P.FocusRing(At, Size, 18);
		P.Plate(!B.bOn ? EPlate::Off : bThrowing ? EPlate::Navy : EPlate::Teal, At, Size);
		const FPainter Q = B.bOn ? P : P.Faded(.6f);
		const FKeyName K = FGameSettings::Get().Hint(bThrowing ? EAct::Back : B.Id == "LootRoll" ? EAct::Reroll : EAct::Banish);
		const float KW = FPainter::KeyWidth(K, P.bPad), X = At.X + 22.f + KW + 16.f, Room = At.X + Wide - 32.f - X;
		Q.Layer = P.Layer;
		Q.Key(K, { At.X + 22.f, At.Y + High * .5f - 21.f });
		const auto Fits = [Room](const FString& S, EFont Face, float Px) { return Px * FMath::Min(1.f, Room / FMath::Max(Measure(S, Font(Face, Px)).X, 1.f)); };
		Q.Text(B.Text, { X, At.Y + High * .5f - (bRow ? 37.f : 36.f) }, EFont::Sign, Fits(B.Text, EFont::Sign, 31), Cream);
		Q.Text(B.More, { X, At.Y + High * .5f + (bRow ? 3.f : 1.f) }, EFont::Bold, Fits(B.More, EFont::Bold, 25), Cream);
		P.Layer = Q.Layer;
		if (B.bOn && bReady) Spots.Add({ B.Id, At, Size, B.Act, true });
	}
	if (bTouch && !bThrowing)
	{
		// Seen by everybody who looks at the page, so nobody has to find out how to get the other kind.
		const FVector2f Size(206.f, 76.f), At(W - Size.X - 8.f, 6.f);
		P.Plate(EPlate::Navy, At, Size);
		P.Text(bSmallCards ? TEXT("Full cards") : TEXT("Small cards"), At + FVector2f(Size.X * .5f, 20), EFont::ExtraBold, 30, Cream, EAlign::Center);
		Spots.Add({ "CardSize", At, Size, [&Round] { Round.Noise2D("Click"); FGameSettings::Get().Set("cards", bSmallCards ? 0 : 1, Round.GetWorld()); }, true });
	}
	if (Round.Arms()->Load.IsFull() && !bThrowing)
	{
		const FVector2f Size(bTouch ? 560.f : bRow ? 2 * Wide + Gap : 560.f, 76.f), At(bTouch ? 8.f : 30.f, bTouch ? 6.f : Top - 12.f - Size.Y);
		P.Plate(EPlate::Navy, At, Size);
		P.Text(TEXT("All 12 slots are full. Only upgrades come now,"), At + FVector2f(24, 9), EFont::ExtraBold, 24, Mustard);
		P.Text(TEXT("until a super weapon frees a slot."), At + FVector2f(24, 38), EFont::Bold, 24);
	}
}

void FLootScreen::RollAgain(ARoundGame& Round)
{
	ALootField& Loot = *Round.Loot();
	if (Step != EStep::Signs || bThrowing || Now - Since < ReadyAt || Now - NewestSince < NewestReady) return;
	const TArray<FOffer> Old = Loot.Offers();
	if (!Loot.Roll()) { Round.Noise2D("Click", .5f); return; }
	Gone.Reset();
	for (int32 i = 0; i < Old.Num(); ++i) Gone.Add({ Old[i], i, Old.Num(), Now, false });
	// The chest closes, rattles and opens once more, a little quicker than the first time.
	Step = EStep::Closed; bAgain = true;
	Round.Noise2D("LootOpen");
}

void FLootScreen::Throwing(bool bOn, ARoundGame& Round, FSpots& Spots)
{
	if (Step != EStep::Signs || bThrowing == bOn || Now - Since < ReadyAt || Now - NewestSince < NewestReady) return;
	const int32 N = Round.Loot()->Offers().Num();
	bool bAny = false;
	for (int32 i = 0; i < N && !bAny; ++i) bAny = Round.Loot()->CanThrow(i);
	if (bOn && !bAny) { Round.Noise2D("Click", .5f); return; }
	bThrowing = bOn;
	bool bCard = false; for (int32 i = 0; i < N; ++i) bCard |= Spots.Is(FName(*FString::Printf(TEXT("Loot%d"), i)));
	// Whoever got here through the button stays on it: it says "Never mind" now, and a second click or A must not cost a card.
	if (!bCard && !(bOn && Spots.Is("LootThrow"))) Spots.Focus(N > 1 ? "Loot1" : "Loot0");
	Round.Noise2D("Click");
}

void FLootScreen::ThrowOut(int32 Sign, ARoundGame& Round)
{
	ALootField& Loot = *Round.Loot();
	if (Step != EStep::Signs || !bThrowing) return;
	if (!Loot.CanThrow(Sign)) { Round.Noise2D("Click", .5f); return; }
	const FOffer Old = Loot.Offers()[Sign];
	const int32 Were = Loot.Offers().Num();
	if (!Loot.ThrowOut(Sign)) return;
	bThrowing = false;
	Gone.Reset();
	Gone.Add({ Old, Sign, Were, Now, true });
	Newest = Loot.Offers().Num() == Were ? Sign : INDEX_NONE; NewestSince = Now;
	Round.Noise2D("ChestGone");
}

// ---------------------------------------------------------------- the whole screen

void FLootScreen::Paint(FPainter& P, ARoundGame& Round, FSpots& Spots, float InW, float InH, double InNow, float Dt)
{
	W = InW; H = InH; Now = InNow;
	ALootField* Loot = Round.Loot();
	const TArray<FOffer>& Offers = Loot->Offers();
	if (Step == EStep::Closed)
	{
		Step = Loot->Asks().Num() ? EStep::Ask : Loot->IsFullChest() ? EStep::Full : EStep::Signs;
		Since = Now; Chosen = Newest = INDEX_NONE; NewestSince = 0; bTaken = bTold = bThrowing = false; Bits.Reset();
		if (bAgain) Since -= BurstAt - .3f; else Gone.Reset();
		if (Step == EStep::Ask) { Made = NAME_None; Spots.Focus("Merge0"); }
		else if (Step == EStep::Full)
		{
			bAlways = false;
			for (const FFullOffer& O : Loot->FullOffers()) if (O.bBest) Spots.Focus(FName(*FString::Printf(TEXT("Loot%d"), int32(O.Kind) - 1)));
		}
		else
		{
			Spots.Focus(Offers.Num() > 1 ? "Loot1" : "Loot0");
			for (int32 i = 0; i < Offers.Num(); ++i) if (Offers[i].IsBig()) Spots.Focus(FName(*FString::Printf(TEXT("Loot%d"), i)));
		}
	}
	const float T = Now - Since;
	if (Step == EStep::Merge) { Merge(P, Round); DrawConfetti(P, Dt); return; }
	if (Step == EStep::Ask) { Ask(P, Round, Spots); DrawConfetti(P, Dt); return; }
	if (Step == EStep::Full || Step == EStep::FullChosen) { Full(P, Round, Spots); DrawConfetti(P, Dt); return; }

	// The world behind it goes soft.
	const float In = Step == EStep::Signs && !bAgain ? FMath::Clamp(T / .18f, 0.f, 1.f) : 1.f, Out = Step == EStep::Chosen ? FMath::Clamp((T - .8f) / .22f, 0.f, 1.f) : 0.f, Soft = In * (1.f - Out);
	const TCHAR* Caught = ASurprises::Header(Round);
	const FPainter S = Behind(P, Round, Soft, Step == EStep::Signs ? FMath::Clamp((T - BurstAt) / .25f, 0.f, 1.f) : 1.f);
	if (!bTold && Step == EStep::Signs && T >= BurstAt)
	{
		bTold = true;
		Confetti({ W * .5f, H - 220.f }, 34);
		int32 Best = 0; for (const FOffer& O : Offers) Best = FMath::Max(Best, O.Rarity);
		if (Best == 2) Round.Noise2D("LootEpic"); else if (Best == 1) Round.Noise2D("LootRare");
	}
	const bool bFirstPick = FNewcomers::FirstPick(Round);
	const TCHAR* Head = bThrowing ? TEXT("THROW WHICH ONE OUT?") : Caught ? Caught
		: Loot->IsGold() ? (bFirstPick ? TEXT("GOLD! PICK ONE FOR THIS ROUND!") : TEXT("WHAT A JUMP! PICK ONE!"))
		: bFirstPick ? TEXT("PICK ONE FOR THIS ROUND!") : TEXT("PICK ONE!");

	const int32 N = Offers.Num();
	const float Small = Fit(N), High = CardHigh(), CW = CardW * Small, CG = GapOf(N) * Small;
	const float X0 = W * .5f - (N * CW + (N - 1) * CG) * .5f;
	const FOffer* Hot = nullptr;
	int32 Last = S.Layer;
	for (const FGone& G : Gone)
	{
		// Straight down behind the new ones, or over the shoulder when it was thrown out.
		const float U = float(Now - G.Since) / (G.bThrown ? .7f : .5f), OldFit = Fit(G.Of), Way = G.Place == 0 ? -1.f : 1.f;
		if (U >= 1.f) continue;
		FVector2f At(W * .5f - (G.Of * CardW + (G.Of - 1) * GapOf(G.Of)) * .5f * OldFit + G.Place * (CardW + GapOf(G.Of)) * OldFit, CardTop);
		if (G.bThrown) { At.Y += -260.f * FMath::Sin(U * PI) + 900.f * U * U * U; At.X += Way * 900.f * U; }
		else At.Y += 1000.f * U * U;
		FPainter C = P.Group(At, { CardW, High }, OldFit * (G.bThrown ? 1.f - .45f * U : 1.f), G.bThrown ? Way * 300.f * U : (G.Place - 1) * 26.f * U, G.bThrown ? FVector2f(.5f, .5f) : FVector2f(0.f, 0.f));
		C.Layer = Last;
		Ropes(C);
		Card(C, Round, G.Offer, G.Place + 1, false, true);
		Last = C.Layer;
	}
	struct FHung { int32 i; FPainter C; bool bFocus; };
	TArray<FHung, TInlineAllocator<3>> Hung;
	const bool bReady = T > ReadyAt - .25f && Now - NewestSince > NewestReady - .25f;
	for (int32 i = 0; i < N; ++i)
	{
		const FName Id(*FString::Printf(TEXT("Loot%d"), i));
		const FVector2f Home(X0 + i * (CW + CG), CardTop);
		FVector2f At = Home;
		float Size = 1.f, Turn = i == 0 && N == 3 ? -1.2f : i == 2 ? 1.2f : 0.f, Fade = 1.f;
		const bool bFocus = Spots.Is(Id) && Step == EStep::Signs && T > ReadyAt - .2f && (i != Newest || Now - NewestSince > NewestReady - .2f);
		if (Step == EStep::Signs)
		{
			const float U = i == Newest ? (float(Now - NewestSince) - .15f) / .45f : (T - BurstAt - .08f * i) / .5f;
			if (U <= 0.f) continue;
			const float A = Pop(U);
			At = FMath::Lerp(FVector2f(W * .5f - CW * .5f, CardTop + 620.f), At, A);
			Size = FMath::Lerp(.15f, 1.f, A); Turn = FMath::Lerp(20.f, Turn, A); Fade = FMath::Clamp(U * 4.f, 0.f, 1.f);
			if (bFocus) { At.Y -= 8.f; Size *= 1.035f; Turn = 0.f; }
			if (bThrowing && !bFocus) Turn += .8f * FMath::Sin(Now * 11.0 + i * 2.f); // nobody wants to go
			if (bReady) Spots.Add({ Id, Home, { CW, High * Small }, [this, i, &Round] { Choose(i, Round); }, true });
			if (bFocus && !bThrowing) Hot = &Offers[i];
		}
		else if (i == Chosen)
		{
			const float U = FMath::Clamp((T - .12f) / .62f, 0.f, 1.f);
			At.Y -= 900.f * U * U * U; Size = 1.08f + .04f * FMath::Min(U * 2.5f, 1.f); Turn = 0.f;
			if (U >= 1.f) continue;
		}
		else
		{
			const float U = T / .56f, Way = i < Chosen ? -1.f : 1.f;
			if (U >= 1.f) continue;
			At.Y += U < .25f ? 40.f * U * 4.f : 40.f + 1060.f * FMath::Square((U - .25f) / .75f); Turn = Way * (U < .25f ? 56.f * U : 14.f + 46.f * (U - .25f) / .75f);
		}
		// A small card shrinks towards its own corner first, so it still hangs from the same height.
		FPainter C = P.Group(At, { CW, High * Small }, Size, Turn, { .5f, .2f }).Group({ 0, 0 }, { CardW, High }, Small, 0.f, { 0.f, 0.f }).Faded(Fade);
		Hung.Add({ i, C, bFocus });
	}
	// The ropes go behind the header, however wide it is, and the cards hang in front of it.
	for (const FHung& One : Hung) { One.C.Layer = Last; Ropes(One.C); Last = One.C.Layer; }
	S.Layer = FMath::Max(Last, S.Layer);
	const float HeadW = Measure(Head, Font(EFont::Sign, 50)).X + 108.f;
	S.Plate(EPlate::Navy, { W * .5f - HeadW * .5f, -26.f - 120.f * (1.f - In) }, { HeadW, 122 });
	S.Text(Head, { W * .5f, 12.f - 120.f * (1.f - In) }, EFont::Sign, 50, Mustard, EAlign::Center);
	Last = S.Layer;
	for (const FHung& One : Hung)
	{
		One.C.Layer = Last;
		Card(One.C, Round, Offers[One.i], One.i + 1, One.bFocus, !(Step == EStep::Chosen && One.i == Chosen));
		Last = One.C.Layer;
	}
	P.Layer = FMath::Max(Last, S.Layer);
	if (Step == EStep::Chosen && !bTaken && Offers.IsValidIndex(Chosen)) Hot = &Offers[Chosen];
	const FLoadout& Load = Round.Arms()->Load;
	if (Step == EStep::Signs && (T > ReadyAt - .25f || bAgain)) Buttons(P, Round, Spots, bReady);
	Carries(P, Round, Hot);

	if (Step == EStep::Chosen && Offers.IsValidIndex(Chosen))
	{
		const FOffer O = Offers[Chosen];
		if (T < .78f)
		{
			// The sticker grows, then dives into its slot.
			float SlotSize; const FVector2f To = SlotMiddle(Load, O, W, H, SlotSize), From(X0 + Chosen * (CW + CG) + CW * .5f, CardTop + 8.f);
			const float U = T / .78f, D = FMath::Clamp((U - .45f) / .55f, 0.f, 1.f), A = D * D * D;
			const float Px = FMath::Lerp(U < .45f ? FMath::Lerp(212.f, 286.f, EaseOut(U / .45f)) : 286.f, SlotSize, A);
			const FVector2f C = FMath::Lerp(From, To, A);
			P.Image(Icon(O.Name), C - FVector2f(Px, Px) * .5f, { Px, Px }, FLinearColor::White, -8.f * FMath::Min(U / .45f, 1.f) * (1.f - A));
		}
		else if (!bTaken)
		{
			bTaken = true;
			float SlotSize; const FVector2f To = SlotMiddle(Load, O, W, H, SlotSize);
			Confetti(To, 18);
			Loot->Take(Chosen);
		}
		if (bTaken && T > 1.02f) Leave(Round);
	}
	DrawConfetti(P, Dt);
}

FPainter FLootScreen::Behind(const FPainter& P, ARoundGame& Round, float Soft, float Lid) const
{
	const float T = Now - Since;
	const bool bComes = IsChoosing();
	// The chest that ran away lies there itself, so it stays easy to see and no other one looks up from below.
	const bool bCaught = ASurprises::Header(Round) != nullptr;
	if (Round.Car()) Round.Car()->SetBlur(FWorldOff::HasStill() ? 0.f : (bCaught ? Soft * .3f : Soft));
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, (bCaught ? .2f : .38f) * Soft));
	const FPainter S = P.Faded(Soft);
	if (bCaught) return S;
	if (Lid > 0.f)
	{
		const FVector2f C(W * .5f, H - 330.f);
		S.Fan(C, 1150.f * Lid, 14, Now * 7.0, Step == EStep::Ask ? FLinearColor(.66f, .36f, .95f, .6f * Lid) : FLinearColor(1.f, .75f, .3f, .55f * Lid), 0.f);
	}
	// The chest looks up from below: rises, shakes, and jumps when the lid opens.
	const float Rise = bComes && !bAgain ? Pop(T / .3f) : 1.f, Rattle = T > .2f && T < BurstAt && bComes ? FMath::Sin(Now * 75.0) * 5.f : 0.f;
	const float Jump = bComes && T > BurstAt ? FMath::Exp(-(T - BurstAt) * 9.f) : 0.f, Breath = .015f * FMath::Sin(Now * 3.9);
	const FVector2f Pic = PictureSize(TEXT("chest-big"));
	const float Wd = 430.f, Ht = Wd * Pic.Y / FMath::Max(Pic.X, 1.f);
	const FPainter G = S.Group({ W * .5f - Wd * .5f, H + 104.f - Ht * Rise - 60.f * Jump }, { Wd, Ht }, 1.f + .12f * Jump + Breath, Rattle, { .5f, 1.f });
	G.Image(TEXT("chest-big"), { 0, 0 }, { Wd, Ht });
	S.Layer = G.Layer;
	return S;
}

void FLootScreen::Leave(ARoundGame& Round)
{
	Step = EStep::Closed; bAgain = false; Gone.Reset();
	if (Round.Car()) Round.Car()->SetBlur(0.f);
	Round.Loot()->Close();
}

// ---------------------------------------------------------------- merge them, or keep both

void FLootScreen::Ask(FPainter& P, ARoundGame& Round, FSpots& Spots)
{
	const TArray<FName>& Asks = Round.Loot()->Asks();
	const float T = Now - Since, In = FMath::Clamp(T / .18f, 0.f, 1.f);
	const FPainter S = Behind(P, Round, In, FMath::Clamp((T - BurstAt) / .25f, 0.f, 1.f));
	if (!bTold && T >= BurstAt) { bTold = true; Confetti({ W * .5f, H - 220.f }, 34); Round.Noise2D("LootEpic"); }
	struct FHung { int32 i; FPainter C; bool bFocus; };
	TArray<FHung, TInlineAllocator<3>> Hung;
	const int32 N = FMath::Min(Asks.Num(), 3);
	const float X0 = W * .5f - (N * CardW + (N - 1) * CardGap) * .5f;
	const bool bReady = T > ReadyAt - .25f;
	int32 Last = S.Layer;
	for (int32 i = 0; i < N; ++i)
	{
		const FName Id(*FString::Printf(TEXT("Merge%d"), i));
		const float U = (T - BurstAt - .08f * i) / .5f;
		if (U <= 0.f) continue;
		const float A = Pop(U);
		const bool bFocus = Spots.Is(Id) && bReady;
		const FVector2f To(X0 + i * (CardW + CardGap), CardTop);
		const FVector2f At = FMath::Lerp(FVector2f(W * .5f - CardW * .5f, CardTop + 620.f), To, A) - FVector2f(0, bFocus ? 8.f : 0.f);
		if (bReady) Spots.Add({ Id, To, { CardW, CardH }, [this, Super = Asks[i], &Round] { Answer(Super, Round); }, true });
		FPainter C = P.Group(At, { CardW, CardH }, FMath::Lerp(.15f, 1.f, A) * (bFocus ? 1.035f : 1.f), 20.f * (1.f - A), { .5f, .2f }).Faded(FMath::Clamp(U * 4.f, 0.f, 1.f));
		C.Layer = Last;
		Ropes(C);
		Last = C.Layer;
		Hung.Add({ i, C, bFocus });
	}
	// Hang the ropes behind the question just like the ordinary chest cards.
	S.Layer = Last;
	const FString Head = FNewcomers::FirstMerge(Round) ? TEXT("MERGE TWO WEAPONS INTO ONE?") : TEXT("THESE TWO WANT TO MERGE!");
	const float HeadW = Measure(Head, Font(EFont::Sign, 50)).X + 108.f;
	S.Plate(EPlate::Navy, { W * .5f - HeadW * .5f, -26.f - 120.f * (1.f - In) }, { HeadW, 122 });
	S.Text(Head, { W * .5f, 12.f - 120.f * (1.f - In) }, EFont::Sign, 50, Mustard, EAlign::Center);
	Last = S.Layer;
	for (const FHung& One : Hung) { One.C.Layer = Last; AskCard(One.C, Round, Asks[One.i], One.i + 1, One.bFocus); Last = One.C.Layer; }
	P.Layer = Last;
	if (bReady)
	{
		// Nothing is lost by waiting, and the button says so.
		// How long that no holds is a rule: the next chest, or the first one after so many seconds.
		const int32 Rest = FMath::RoundToInt(FLoadout::AskAgainAfter());
		const FString Text = TEXT("Keep both for now"), More = Rest <= 0 ? FString(TEXT("The next chest asks again")) : Rest % 60 ? FString::Printf(TEXT("A chest asks again in %d seconds"), Rest) : Rest == 60 ? FString(TEXT("A chest asks again in a minute")) : FString::Printf(TEXT("A chest asks again in %d minutes"), Rest / 60);
		const FKeyName K = FGameSettings::Get().PickHint(N);
		const bool bFocus = Spots.Is("MergeKeep"), bKey = !P.bPad || bFocus;
		const float KW = bKey ? FPainter::KeyWidth(K, P.bPad) + 16.f : 0.f, Wide = KW + FMath::Max(Measure(Text, Font(EFont::Sign, 34)).X, Measure(More, Font(EFont::Bold, 26)).X) + 64.f;
		const FVector2f At(W * .5f - Wide * .5f, CardTop + CardH + (Fingers::Used() ? 20.f : 46.f)), Size(Wide, 100);
		if (bFocus) P.FocusRing(At, Size, 18);
		P.Plate(EPlate::Teal, At, Size);
		if (bKey) P.Key(K, At + FVector2f(28, 28));
		P.Text(Text, At + FVector2f(32 + KW, 14), EFont::Sign, 34);
		P.Text(More, At + FVector2f(32 + KW, 56), EFont::Bold, 26);
		Spots.Add({ "MergeKeep", At, Size, [this, &Round] { Answer(NAME_None, Round); }, true });
	}
	Carries(P, Round, nullptr);
}

void FLootScreen::AskCard(const FPainter& P, const ARoundGame& Round, FName Super, int32 Number, bool bFocus) const
{
	const FLoadout& Load = Round.Arms()->Load;
	const FRecipe* R = Load.Recipe(Super);
	const FWeaponInfo* Info = Load.Weapon(Super);
	if (!R || !Info) return;
	const FVector2f Size(CardW, CardH);
	if (bFocus) P.FocusRing({ 0, 0 }, Size, 18);
	P.Plate(EPlate::Red, { 0, 0 }, Size);
	// At the top of its pulse the centre sticker must still clear the letters above it.
	const float Big = 224.f * (bFocus ? 1.f + .04f * FMath::Sin(Now * 8.0) : 1.f);
	P.Image(Icon(Super), { CardW * .5f - Big * .5f, 20.f - Big * .5f }, { Big, Big });
	const float Fits = FMath::Min(1.f, (CardW - 56.f) / FMath::Max(Measure(Info->DisplayName, Font(EFont::Sign, 46)).X, 1.f));
	P.Text(Info->DisplayName, { CardW * .5f, 142 }, EFont::Sign, 46 * Fits, Mustard, EAlign::Center);
	P.Wrapped(Info->What + TEXT("."), { 34, 208 }, CardW - 68.f, EFont::Bold, 29, Cream, 1.17f, EAlign::Center);
	P.Text(FNewcomers::FirstMerge(Round) ? TEXT("Keep the effect. Free a slot.") : TEXT("You get a weapon slot back"), { CardW * .5f, 322 }, EFont::ExtraBold, 27, Cream, EAlign::Center);
	const FVector2f At(18, CardH - 20 - 158), Box(CardW - 36, 158);
	P.Fill(At, Box, Ink, 12);
	P.Hazard(At + FVector2f(6, 0), { Box.X - 12, 13 });
	const FName Parts[3] = { R->Weapon1, R->Weapon2, Load.KeyOf(*R) };
	constexpr float Cell = 104.f, Gap = 34.f;
	float Px = At.X + Box.X * .5f - (Cell * 3 + Gap * 2) * .5f;
	for (int32 i = 0; i < 3; ++i)
	{
		const FVector2f Mid(Px + Cell * .5f, At.Y + 84.f);
		if (Load.HasTrick(Parts[i])) TrickRing(P, Mid, Cell * .5f);
		P.Image(Icon(Parts[i]), Mid - FVector2f(Cell, Cell) * .5f, { Cell, Cell });
		if (i < 2) P.Text(TEXT("+"), { Px + Cell + Gap * .5f, At.Y + 58 }, EFont::Black, 36, Cream, EAlign::Center);
		Px += Cell + Gap;
	}
	if (P.bPad && !bFocus) return;
	const FKeyName K = FGameSettings::Get().PickHint(Number - 1);
	P.Key(K, { CardW * .5f - FPainter::KeyWidth(K, P.bPad, 1.24f) * .5f, CardH - 25 }, 1.24f);
}

// ---------------------------------------------------------------- everything is full

void FLootScreen::Full(FPainter& P, ARoundGame& Round, FSpots& Spots)
{
	ALootField& Loot = *Round.Loot();
	const TArray<FFullOffer> All = Loot.FullOffers();
	const float T = Now - Since;
	const bool bGone = Step == EStep::FullChosen;
	const float In = bGone ? 1.f - FMath::Clamp((T - .4f) / .2f, 0.f, 1.f) : FMath::Clamp(T / .18f, 0.f, 1.f);
	const FPainter S = Behind(P, Round, In, bGone ? 1.f : FMath::Clamp((T - BurstAt) / .25f, 0.f, 1.f));
	if (!bTold && T >= BurstAt) { bTold = true; Confetti({ W * .5f, H - 220.f }, 34); }
	const float X0 = W * .5f - (All.Num() * CardW + (All.Num() - 1) * CardGap) * .5f;
	const bool bReady = !bGone && T > ReadyAt - .25f;
	int32 Last = S.Layer;
	struct FHung { int32 i; FPainter C; bool bFocus; };
	TArray<FHung, TInlineAllocator<3>> Hung;
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FName Id(*FString::Printf(TEXT("Loot%d"), i));
		const FVector2f Home(X0 + i * (CardW + CardGap), CardTop);
		const bool bFocus = bReady && Spots.Is(Id);
		FVector2f At = Home; float Size = bFocus ? 1.035f : 1.f, Turn = 0.f, Fade = 1.f;
		if (!bGone)
		{
			const float U = (T - BurstAt - .08f * i) / .5f;
			if (U <= 0.f) continue;
			const float A = Pop(U);
			At = FMath::Lerp(FVector2f(W * .5f - CardW * .5f, CardTop + 620.f), Home, A) - FVector2f(0, bFocus ? 8.f : 0.f);
			Size *= FMath::Lerp(.15f, 1.f, A); Turn = 20.f * (1.f - A); Fade = FMath::Clamp(U * 4.f, 0.f, 1.f);
			if (bReady) Spots.Add({ Id, Home, { CardW, CardH }, [this, i, &Round] { ChooseFull(i, Round); }, true });
		}
		else
		{
			const float U = T / .56f;
			if (U >= 1.f) continue;
			if (i == Chosen) At.Y -= 900.f * U * U * U; else { At.Y += 1000.f * U * U; Turn = (i < Chosen ? -1.f : 1.f) * 46.f * U; }
		}
		FPainter C = P.Group(At, { CardW, CardH }, Size, Turn, { .5f, .2f }).Faded(Fade);
		Hung.Add({ i, C, bFocus });
	}
	// The ropes go behind the headline, and the cards hang in front of it, like with the usual three.
	for (const FHung& One : Hung) { One.C.Layer = Last; Ropes(One.C); Last = One.C.Layer; }
	S.Layer = FMath::Max(Last, S.Layer);
	const FString Head = TEXT("EVERYTHING IS MAXED! PICK ONE!");
	const float HeadW = Measure(Head, Font(EFont::Sign, 50)).X + 108.f;
	S.Plate(EPlate::Navy, { W * .5f - HeadW * .5f, -26.f - 120.f * (1.f - In) }, { HeadW, 122 });
	S.Text(Head, { W * .5f, 12.f - 120.f * (1.f - In) }, EFont::Sign, 50, Mustard, EAlign::Center);
	Last = S.Layer;
	for (const FHung& One : Hung) { One.C.Layer = Last; FullCard(One.C, All[One.i], One.i + 1, One.bFocus); Last = One.C.Layer; }
	P.Layer = Last;
	if (bReady)
	{
		const FString Text = TEXT("Always take this for the rest of the round"), More = bAlways ? TEXT("Such chests won't stop you any more. The pause menu can change it") : TEXT("Turn it on, then pick a card");
		const FKeyName K = FGameSettings::Get().Hint(EAct::Reroll);
		constexpr float Box = 48.f;
		const float KW = FPainter::KeyWidth(K, P.bPad) + 18.f, Wide = KW + Box + 18.f + FMath::Max(Measure(Text, Font(EFont::Sign, 30)).X, Measure(More, Font(EFont::Bold, 24)).X) + 60.f;
		// Between the keys under the cards and the slots in the corner.
		const FVector2f At(W * .5f - Wide * .5f, CardTop + CardH + 36.f), Size(Wide, 90);
		if (Spots.Is("LootAlways")) P.FocusRing(At, Size, 18);
		P.Plate(bAlways ? EPlate::Mustard : EPlate::Teal, At, Size);
		P.Key(K, At + FVector2f(28, 24));
		const FVector2f B = At + FVector2f(28 + KW, 21);
		P.Outlined(B, { Box, Box }, bAlways ? Teal : Ink, 10, 4, Cream);
		if (bAlways) P.Piece(TEXT("check"), B + FVector2f(4, 4), { Box - 8, Box - 8 });
		P.Text(Text, At + FVector2f(46 + KW + Box, 10), EFont::Sign, 30, bAlways ? Ink : Cream);
		P.Text(More, At + FVector2f(46 + KW + Box, 49), EFont::Bold, 24, bAlways ? Ink : Cream);
		Spots.Add({ "LootAlways", At, Size, [this, &Round] { TurnAlways(Round); }, true });
	}
	Carries(P, Round, nullptr);
	if (!bGone) return;
	if (!bTaken && T > .56f && All.IsValidIndex(Chosen)) { bTaken = true; Loot.TakeFull(All[Chosen].Kind, bAlways); }
	if (T > .62f) Leave(Round);
}

void FLootScreen::FullCard(const FPainter& P, const FFullOffer& O, int32 Number, bool bFocus) const
{
	const FVector2f Size(CardW, CardH);
	if (bFocus) P.FocusRing({ 0, 0 }, Size, 18);
	P.Plate(O.Kind == EFullPrize::Repair ? EPlate::Teal : O.Kind == EFullPrize::Points ? EPlate::Navy : EPlate::Red, { 0, 0 }, Size);
	if (O.bBest)
	{
		const FString Tag = TEXT("GOOD NOW");
		const float TW = Measure(Tag, Font(EFont::ExtraBold, 28)).X + 34.f;
		P.Outlined({ (CardW - TW) * .5f, 300 }, { TW, 46 }, Mustard, 8, 3);
		P.Text(Tag, { CardW * .5f, 306 }, EFont::ExtraBold, 28, Ink, EAlign::Center);
	}
	const float Big = 190.f * (bFocus ? 1.f + .04f * FMath::Sin(Now * 8.0) : 1.f);
	const FVector2f Mid(CardW * .5f, 12.f);
	if (O.Kind == EFullPrize::Xp) P.Piece(TEXT("xp-star"), Mid - FVector2f(Big, Big) * .5f, { Big, Big });
	else if (O.Kind == EFullPrize::Points) P.Piece(TEXT("garage-bolt"), Mid - FVector2f(Big, Big) * .5f, { Big, Big });
	else P.Image(TEXT("driver-tina-torque"), Mid - FVector2f(Big, Big) * .5f, { Big, Big });
	P.Text(O.Name, { CardW * .5f, 126 }, EFont::Sign, 44, Mustard, EAlign::Center);
	P.Wrapped(O.What, { 34, 196 }, CardW - 68.f, EFont::Bold, 29, Cream, 1.17f, EAlign::Center);
	// What it does right now, the first line the largest.
	const float High = 24.f + O.Lines.Num() * 50.f;
	const FVector2f At(18, CardH - 30 - High);
	P.Fill(At, { CardW - 36, High }, Ink, 12);
	for (int32 i = 0; i < O.Lines.Num(); ++i)
	{
		const float Px = 34.f, Fits = Px * FMath::Min(1.f, (CardW - 72.f) / FMath::Max(Measure(O.Lines[i], Font(EFont::ExtraBold, Px)).X, 1.f));
		P.Text(O.Lines[i], At + FVector2f((CardW - 36) * .5f, 14.f + i * 50.f + (Px - Fits) * .6f), EFont::ExtraBold, Fits, i ? Cream : Mustard, EAlign::Center);
	}
	if (P.bPad && !bFocus) return;
	const FKeyName K = FGameSettings::Get().PickHint(Number - 1);
	P.Key(K, { CardW * .5f - FPainter::KeyWidth(K, P.bPad, 1.24f) * .5f, CardH - 25 }, 1.24f);
}

void FLootScreen::ChooseFull(int32 Card, ARoundGame& Round)
{
	if (Step != EStep::Full || Now - Since < ReadyAt || !Round.Loot()->FullOffers().IsValidIndex(Card)) return;
	Step = EStep::FullChosen; Since = Now; Chosen = Card; bTaken = false;
	Round.Noise2D("LootChoose");
}

void FLootScreen::TurnAlways(ARoundGame& Round)
{
	if (Step != EStep::Full || Now - Since < ReadyAt) return;
	bAlways = !bAlways;
	Round.Noise2D("Click");
}

void FLootScreen::Answer(FName Super, ARoundGame& Round)
{
	if (Step != EStep::Ask || Now - Since < ReadyAt) return;
	FNewcomers::AnsweredMerge(Round);
	const bool bMore = Round.Loot()->Answer(Super);
	Made = Super;
	if (!Made.IsNone()) { Step = EStep::Merge; Since = Now; bTold = false; Round.Noise2D("LootMerge"); return; }
	Round.Noise2D("LootChoose");
	if (bMore) Step = EStep::Closed; else Leave(Round); // closed opens again with the three signs
}

void FLootScreen::Choose(int32 Sign, ARoundGame& Round)
{
	if (Step != EStep::Signs || Now - Since < ReadyAt || Now - NewestSince < NewestReady || !Round.Loot()->Offers().IsValidIndex(Sign)) return;
	if (bThrowing) { ThrowOut(Sign, Round); return; }
	Step = EStep::Chosen; Since = Now; Chosen = Sign; bTaken = false;
	Round.Noise2D("LootChoose");
}

void FLootScreen::Act(ARoundGame& Round, FSpots& Spots)
{
	if (Step == EStep::Merge)
	{
		if (Now - Since <= 1.7) return;
		// The chest still has its three signs.
		if (Round.Loot()->Offers().Num() || Round.Loot()->IsFullChest()) Step = EStep::Closed; else Leave(Round);
		return;
	}
	if (IsChoosing()) Spots.Act();
}

bool FLootScreen::Press(const FKey& K, ARoundGame& Round, FSpots& Spots)
{
	if (Step == EStep::Merge) { Act(Round, Spots); return true; }
	const int32 i = K == EKeys::One || K == EKeys::NumPadOne ? 0 : K == EKeys::Two || K == EKeys::NumPadTwo ? 1 : K == EKeys::Three || K == EKeys::NumPadThree ? 2 : K == EKeys::Four || K == EKeys::NumPadFour ? 3 : INDEX_NONE;
	if (i != INDEX_NONE && Step == EStep::Ask)
	{
		// Only the first three have a card. The key after the last card is "Keep both for now", also when a fourth merge waits without one.
		const TArray<FName>& Asks = Round.Loot()->Asks();
		const int32 Cards = FMath::Min(Asks.Num(), 3);
		if (i <= Cards) Answer(i < Cards ? Asks[i] : NAME_None, Round);
		return true;
	}
	if (i != INDEX_NONE && Step == EStep::Full) { ChooseFull(i, Round); return true; }
	if (Step == EStep::Full && (K == EKeys::R || K == EKeys::X || K == EKeys::Gamepad_FaceButton_Left || K == EKeys::Gamepad_FaceButton_Top)) { TurnAlways(Round); return true; }
	if (i != INDEX_NONE) { Choose(i, Round); return true; }
	if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) { Act(Round, Spots); return true; }
	if (Step == EStep::Signs)
	{
		if (bThrowing)
		{
			if (K == EKeys::X || K == EKeys::Escape || K == EKeys::RightMouseButton || K == EKeys::Gamepad_FaceButton_Right || K == EKeys::Gamepad_FaceButton_Top) { Throwing(false, Round, Spots); return true; }
		}
		else if (K == EKeys::R || K == EKeys::Gamepad_FaceButton_Left) { RollAgain(Round); return true; }
		else if (K == EKeys::X || K == EKeys::Gamepad_FaceButton_Top) { Throwing(true, Round, Spots); return true; }
	}
	return K == EKeys::Escape; // a chest can't be left alone, but Esc shouldn't do anything else either
}

// ---------------------------------------------------------------- a super weapon is made

void FLootScreen::Merge(FPainter& P, const ARoundGame& Round)
{
	const float T = Now - Since;
	const FLoadout& Load = Round.Arms()->Load;
	const FRecipe* R = Load.Recipe(Made);
	const FWeaponInfo* Info = Load.Weapon(Made);
	if (!R || !Info) return;
	const FVector2f C(W * .5f, H * .44f);
	P.Fill({ 0, 0 }, { W, H }, Red);
	P.Fan(C, 1700.f, 20, Now * 10.0, Mustard);
	P.Circle(C, 330.f, FLinearColor(1.f, .85f, .4f, .35f));
	const FVector2f Mid(W * .5f, 400);
	if (T < .9f)
	{
		const FVector2f From[3] = { { -620, 0 }, { 620, 0 }, { 0, 480 } }, Back[3] = { { 0, -30 }, { 0, -30 }, { 0, 30 } };
		const FName Parts[3] = { R->Weapon1, R->Weapon2, Load.KeyOf(*R) };
		for (int32 i = 0; i < 3; ++i)
		{
			const float U = T / .9f, A = U < .3f ? 0.f : FMath::Pow((U - .3f) / .7f, 2.4f), Px = 300.f * FMath::Lerp(1.f, .3f, A);
			const FVector2f At = Mid + FMath::Lerp(From[i] + Back[i] * FMath::Min(U / .3f, 1.f), FVector2f::ZeroVector, A);
			P.Image(Icon(Parts[i]), At - FVector2f(Px, Px) * .5f, { Px, Px }, FLinearColor::White, i < 2 ? (i ? 9.f : -9.f) * FMath::Min(U / .3f, 1.f) * (1.f - A) : 0.f);
		}
	}
	else
	{
		if (!bTold) { bTold = true; Confetti(Mid, 90); }
		const float A = Pop((T - .85f) / .55f), Px = 500.f * A;
		P.Image(Icon(Made), Mid - FVector2f(Px, Px) * .5f, { Px, Px }, FLinearColor::White, -160.f * (1.f - FMath::Clamp((T - .85f) / .45f, 0.f, 1.f)));
		if (T < 1.1f) P.Fill({ 0, 0 }, { W, H }, FLinearColor(1, 1, 1, FMath::Max(1.f - (T - .9f) * 5.f, 0.f)));
	}
	const float HeadW = Measure(TEXT("SUPER WEAPON!"), Font(EFont::Sign, 40)).X + 76.f;
	P.Plate(EPlate::Navy, { W * .5f - HeadW * .5f, 34 }, { HeadW, 82 });
	P.Text(TEXT("SUPER WEAPON!"), { W * .5f, 48 }, EFont::Sign, 40, Mustard, EAlign::Center);
	if (T > 1.15f)
	{
		float Angle; const float Sc = Slam((T - 1.15f) / .35f, Angle);
		const FPainter G = P.Group({ W * .5f - 800, 640 }, { 1600, 190 }, Sc, Angle);
		G.Text(Info->DisplayName.ToUpper(), { 800, 0 }, EFont::Sign, FMath::Min(150.f, 150.f * 1560.f / FMath::Max(Measure(Info->DisplayName.ToUpper(), Font(EFont::Sign, 150)).X, 1.f)), Cream, EAlign::Center, 13, 8);
		P.Layer = G.Layer;
	}
	if (T > 1.45f)
	{
		const FString Text = Info->What + TEXT(". You get a weapon slot back.");
		const float Wd = Measure(Text, Font(EFont::ExtraBold, 36)).X + 80.f, Up = 30.f * (1.f - EaseOut((T - 1.45f) / .3f));
		P.Plate(EPlate::Navy, { W * .5f - Wd * .5f, 856 + Up }, { Wd, 84 });
		P.Text(Text, { W * .5f, 874 + Up }, EFont::ExtraBold, 36, Cream, EAlign::Center);
	}
	if (T > 1.8f)
	{
		const FKeyName K = FGameSettings::Get().Hint(EAct::Accept);
		const FString Next = Round.Loot()->Offers().Num() || Round.Loot()->IsFullChest() ? TEXT("And now pick one of three") : TEXT("Try it out");
		const float KW = FPainter::KeyWidth(K, P.bPad), TW = Measure(Next, Font(EFont::Sign, 30)).X;
		P.Key(K, { W * .5f - (KW + 16 + TW) * .5f, 978 }); P.Text(Next, { W * .5f - (KW + 16 + TW) * .5f + KW + 16, 978 }, EFont::Sign, 30, Cream, EAlign::Left, 5);
	}
}

void FLootScreen::Confetti(FVector2f At, int32 Count)
{
	for (int32 i = 0; i < Count; ++i)
	{
		const float A = FMath::FRand() * 2.f * PI, V = FMath::FRandRange(260.f, 1150.f);
		Bits.Add({ At, FVector2f(FMath::Cos(A) * V, FMath::Sin(A) * V * .8f - 420.f), FMath::FRandRange(12.f, 30.f), FMath::FRand() * 360.f, 0.f, i % 5 });
	}
}

void FLootScreen::DrawConfetti(const FPainter& P, float Dt)
{
	for (FBit& B : Bits)
	{
		B.Age += Dt; B.Speed.Y += 1500.f * Dt; B.Speed *= FMath::Exp(-.9f * Dt); B.At += B.Speed * Dt; B.Turn += 420.f * Dt;
		const FPainter G = P.Group(B.At, { B.Size, B.Size * .62f }, 1.f, B.Turn).Faded(FMath::Clamp((1.5f - B.Age) * 3.f, 0.f, 1.f));
		G.Fill({ 0, 0 }, { B.Size, B.Size * .62f }, BitColors[B.Color], 3);
		P.Layer = G.Layer;
	}
	Bits.RemoveAll([](const FBit& B) { return B.Age > 1.5f; });
}
