#include "LootScreen.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "LootField.h"
#include "RoundGame.h"
#include "Surprises.h"
#include "WeaponAct.h"

using namespace Sign;

namespace
{
	constexpr float BurstAt = 0.48f;  // the lid flies open and the signs come out
	constexpr float ReadyAt = 0.95f;  // earliest moment to choose, so a pressed boost button can't do it by accident
	constexpr float CardW = 462.f, CardH = 556.f, CardGap = 52.f, CardTop = 186.f;

	/** What a weapon has more of, in words people use. */
	FString Many(FName Weapon)
	{
		static const TMap<FName, FString> Words = { { "SharkPack", TEXT("Sharks") }, { "BeachBall", TEXT("Balls") }, { "CoconutMortar", TEXT("Coconuts") }, { "RubberDuckArmy", TEXT("Ducks") }, { "BoomerangSurfboard", TEXT("Boards") }, { "BubbleBlower", TEXT("Bubbles") },
			{ "TornadoDrift", TEXT("Tornadoes") }, { "HarpoonChain", TEXT("Dogs") }, { "GiantOctopus", TEXT("Arms") }, { "InflatableFlamingo", TEXT("Flamingos") }, { "MeteorLanding", TEXT("Meteors") }, { "PersonalWave", TEXT("Waves") } };
		if (const FWeaponActMaker* M = FWeaponActMaker::Find(Weapon)) return M->Many;
		const FString* W = Words.Find(Weapon);
		return W ? *W : TEXT("Shots");
	}
	FString MorePercent(float Share) { return FString::Printf(TEXT("%s%d%%"), Share < 0.f ? TEXT("−") : TEXT("+"), FMath::RoundToInt(FMath::Abs(Share) * 100.f)); }
	const FLinearColor BitColors[5] = { Mustard, Red, Teal, Cream, Hex(0x6FC6FF) };
}

FString FLootScreen::Icon(FName Name)
{
	FString Out;
	const FString In = Name.ToString();
	for (int32 i = 0; i < In.Len(); ++i) { if (i && FChar::IsUpper(In[i]) && !FChar::IsUpper(In[i - 1])) Out += TEXT('-'); Out += FChar::ToLower(In[i]); }
	return Out;
}

bool FLootScreen::Change(const FLoadout& Load, const FOffer& O, FString& What, FString& By)
{
	if (O.bEffect)
	{
		const FEffectInfo* E = Load.Effect(O.Name);
		if (!E) return false;
		const float D = E->Level[FMath::Clamp(O.To - 1, 0, 2)] - (O.From ? E->Level[FMath::Clamp(O.From - 1, 0, 2)] : 0.f);
		struct FWord { const TCHAR* Effect; const TCHAR* What; int32 Kind; }; // 0 percent, 1 a number, 2 metres, 3 seconds
		static const FWord Words[] = { { TEXT("MoreAtOnce"), TEXT("Shots"), 1 }, { TEXT("BiggerArea"), TEXT("Size"), 0 }, { TEXT("FasterFiring"), TEXT("Speed"), 0 }, { TEXT("LongerLasting"), TEXT("Time"), 0 }, { TEXT("Bounce"), TEXT("Extra hits"), 1 }, { TEXT("CriticalHits"), TEXT("Chance"), 0 },
			{ TEXT("SpeedIsPower"), TEXT("Damage"), 0 }, { TEXT("AirTime"), TEXT("Damage"), 0 }, { TEXT("GiantMode"), TEXT("Crushing"), 1 }, { TEXT("Lucky"), TEXT("Luck"), 0 }, { TEXT("Magnet"), TEXT("Reach"), 2 }, { TEXT("BigTank"), TEXT("Boost"), 3 }, { TEXT("Armor"), TEXT("Damage taken"), 0 },
			{ TEXT("ChainReaction"), TEXT("Chance"), 0 }, { TEXT("LastStand"), TEXT("Damage"), 0 },
			{ TEXT("WetSocks"), TEXT("Slowdown"), 0 }, { TEXT("Grudge"), TEXT("Damage per hit"), 0 }, { TEXT("ShowOff"), TEXT("Weapons reloaded"), 1 }, { TEXT("Snacks"), TEXT("Chance"), 0 }, { TEXT("CactusHug"), TEXT("Hurts them"), 0 } };
		for (const FWord& W : Words) if (O.Name == W.Effect)
		{
			What = W.What;
			By = W.Kind == 0 ? MorePercent(D) : W.Kind == 1 ? FString::Printf(TEXT("+%d"), FMath::RoundToInt(D)) : W.Kind == 2 ? FString::Printf(TEXT("+%d m"), FMath::RoundToInt(D)) : FString::Printf(TEXT("+%.1f s"), D);
			return true;
		}
		return false;
	}
	if (!O.From) return false;
	const FWeaponLevelInfo& A = FGameData::Get().Weapon(O.Name, O.From);
	const FWeaponLevelInfo& B = FGameData::Get().Weapon(O.Name, O.To);
	if (B.Count > A.Count) { What = Many(O.Name); By = FString::Printf(TEXT("+%d"), B.Count - A.Count); return true; }
	// Otherwise whatever grows the most
	const auto Grown = [](float X, float Y) { return X > 0.01f ? Y / X - 1.f : 0.f; };
	const TPair<const TCHAR*, float> All[] = { { TEXT("Damage"), Grown(A.Damage, B.Damage) }, { TEXT("Size"), FMath::Max(Grown(A.Radius, B.Radius), Grown(A.Arc, B.Arc)) }, { TEXT("Reach"), Grown(A.Reach, B.Reach) }, { TEXT("Time"), FMath::Max(Grown(A.Seconds, B.Seconds), Grown(A.StopSeconds, B.StopSeconds)) },
		{ TEXT("Speed"), Grown(B.Interval, A.Interval) }, { TEXT("Bounces"), Grown((float)A.Bounces, (float)B.Bounces) } };
	int32 Best = 0;
	for (int32 i = 1; i < UE_ARRAY_COUNT(All); ++i) if (All[i].Value > All[Best].Value) Best = i;
	if (All[Best].Value < 0.02f) return false;
	What = All[Best].Key; By = MorePercent(All[Best].Value);
	return true;
}

// ---------------------------------------------------------------- the slots

FVector2f FLootScreen::SlotMiddle(const FLoadout& Load, const FOffer& O, float InW, float InH, float& Size)
{
	const TArray<FCarried>& In = O.bEffect ? Load.Effects : Load.Weapons;
	int32 i = In.IndexOfByPredicate([&](const FCarried& C) { return C.Name == O.Name; });
	if (i == INDEX_NONE) i = FMath::Min(In.Num(), 5);
	const FVector2f At(InW - 28.f - 516.f, InH - 28.f - 178.f);
	Size = O.bEffect ? 58.f : 72.f;
	return O.bEffect ? At + FVector2f(100.f + i * 68.f + 29.f, 128.f) : At + FVector2f(16.f + i * 82.f + 36.f, 50.f);
}

void FLootScreen::Slots(const FPainter& P, const ARoundGame& Round, float InW, float InH, double InNow, const FOffer* Hot)
{
	const FLoadout& Load = Round.Arms()->Load;
	const FVector2f At(InW - 28.f - 516.f, InH - 28.f - 178.f);
	P.Plate(EPlate::Navy, At, { 516, 178 });
	const double Clock = Round.Crowd()->Clock();
	const int32 MostWeapon = FMath::RoundToInt(Round.Rule("WeaponMaxLevel")), MostEffect = FMath::RoundToInt(Round.Rule("EffectMaxLevel"));
	for (int32 Row = 0; Row < 2; ++Row)
	{
		const TArray<FCarried>& In = Row ? Load.Effects : Load.Weapons;
		const float Size = Row ? 58.f : 72.f;
		int32 Glow = INDEX_NONE;
		if (Hot && Hot->bEffect == (Row == 1)) { Glow = In.IndexOfByPredicate([&](const FCarried& C) { return C.Name == Hot->Name; }); if (Glow == INDEX_NONE) Glow = In.Num(); }
		for (int32 i = 0; i < 6; ++i)
		{
			const FVector2f Mid = Row ? At + FVector2f(100.f + i * 68.f + 29.f, 128.f) : At + FVector2f(16.f + i * 82.f + 36.f, 50.f);
			if (i == Glow) { const float R = Size * .5f + 6.f + 2.f * FMath::Sin(InNow * 9.0); P.Circle(Mid, R + 4.f, Ink); P.Circle(Mid, R, Mustard); }
			if (!In.IsValidIndex(i))
			{
				if (i != Glow) { P.Circle(Mid, Size * .5f, Hex(0x0E1B28, .55f)); P.Circle(Mid, Size * .5f, Hex(0xFBF0D0, .16f)); P.Circle(Mid, Size * .5f - 3.f, Hex(0x14222F)); }
				continue;
			}
			// A slot jumps when its weapon fires.
			const float Shot = Row ? 9.f : float(Clock - Round.Arms()->FiredAt(In[i].Name)), Kick = 1.f + .2f * FMath::Exp(-Shot * 9.f), S = Size * Kick;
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

void FLootScreen::Card(const FPainter& P, const ARoundGame& Round, const FOffer& O, int32 Number, bool bFocus, bool bIcon) const
{
	const FLoadout& Load = Round.Arms()->Load;
	const FWeaponInfo* W1 = O.bEffect ? nullptr : Load.Weapon(O.Name);
	const FEffectInfo* E1 = O.bEffect ? Load.Effect(O.Name) : nullptr;
	const FVector2f Size(CardW, CardH);
	P.Rope(70, 10); P.Rope(CardW - 88, 10);
	if (bFocus) P.FocusRing({ 0, 0 }, Size, 18);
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

	const FString Name = W1 ? W1->DisplayName : E1 ? E1->DisplayName : O.Name.ToString();
	const bool bTwo = Measure(Name, Font(EFont::Sign, 41)).X > CardW - 60.f;
	P.Wrapped(Name, { 30, bTwo ? 112.f : 132.f }, CardW - 60.f, EFont::Sign, 41, Cream, 1.05f, EAlign::Center);
	// What a new thing is, or what the next level adds
	FString Text = W1 ? O.From ? FGameData::Get().Weapon(O.Name, O.To).New : W1->What : E1 ? E1->What : FString();
	if (Text.Len() && !Text.EndsWith(TEXT("."))) Text += TEXT(".");
	const float Th = P.Wrapped(Text, { 34, 208 }, CardW - 68.f, EFont::Bold, 29, Cream, 1.17f, EAlign::Center);

	// The dark chip: levels, and the one number that matters
	FString What, By;
	const bool bChange = Change(Load, O, What, By);
	const auto Bold = [](const FString& S) { return Measure(S, Font(EFont::ExtraBold, 28)).X; };
	const FString From = FString::Printf(TEXT("Level %d"), O.From), To = FString::FromInt(O.To), Slot = O.From ? FString() : O.To > 1 ? FString::Printf(TEXT("Starts at level %d"), O.To) : FString(TEXT("Fills an empty slot"));
	const float Left = O.From ? Bold(From) + 50.f + Bold(To) : bChange && O.To == 1 ? 0.f : Bold(Slot), Right = bChange ? Bold(What) + 10.f + Measure(By, Font(EFont::Black, 28)).X : 0.f, Bar = Left > 0.f && Right > 0.f ? 28.f : 0.f;
	const float Wide = Left + Bar + Right + 36.f, ChipY = 208.f + FMath::Max(Th, 68.f) + 10.f;
	float X = CardW * .5f - Wide * .5f;
	P.Fill({ X, ChipY }, { Wide, 50 }, Ink, 10);
	X += 18.f;
	if (O.From)
	{
		P.Text(From, { X, ChipY + 7 }, EFont::ExtraBold, 28); X += Bold(From) + 12.f;
		P.Line(TArray<FVector2f>{ { X, ChipY + 26 }, { X + 24, ChipY + 26 } }, Cream, 3.f); P.Line(TArray<FVector2f>{ { X + 16, ChipY + 18 }, { X + 25, ChipY + 26 }, { X + 16, ChipY + 34 } }, Cream, 3.f); X += 38.f;
		P.Text(To, { X, ChipY + 7 }, EFont::ExtraBold, 28); X += Bold(To);
	}
	else if (Left > 0.f) { P.Text(Slot, { X, ChipY + 7 }, EFont::ExtraBold, 28); X += Left; }
	if (Bar > 0.f) { P.Fill({ X + 12, ChipY + 12 }, { 4, 26 }, Hex(0xFBF0D0, .35f)); X += Bar; }
	if (bChange) { P.Text(What, { X, ChipY + 7 }, EFont::ExtraBold, 28); P.Text(By, { X + Bold(What) + 10.f, ChipY + 7 }, EFont::Black, 28, Mustard); }

	// Leads to a super weapon
	if (const FRecipe* R = O.LeadsTo.IsNone() ? nullptr : Load.Recipe(O.LeadsTo))
	{
		const FVector2f At(18, CardH - 20 - 158), Box(CardW - 36, 158);
		if (O.bCompletes) { const float G = 5.f + 2.f * FMath::Sin(Now * 7.8); P.Fill(At - FVector2f(G, G), Box + FVector2f(G, G) * 2.f, Mustard, 12 + G); }
		P.Fill(At, Box, Ink, 12);
		P.Hazard(At + FVector2f(6, 0), { Box.X - 12, 13 });
		const FWeaponInfo* Super = Load.Weapon(R->Name);
		const FString Title = O.bCompletes ? FString::Printf(TEXT("Pick this for %s!"), *Super->DisplayName) : FString::Printf(TEXT("Leads to: %s"), *Super->DisplayName);
		P.Text(Title, At + FVector2f(Box.X * .5f, 16), O.bCompletes ? EFont::Sign : EFont::ExtraBold, O.bCompletes ? 27 : 26, Mustard, EAlign::Center);
		const int32 Max = FMath::RoundToInt(Round.Rule("WeaponMaxLevel"));
		const FName Parts[3] = { R->Weapon1, R->Weapon2, Load.KeyOf(*R, O.Name) };
		constexpr float Cell = 78.f, Gap = 27.f;
		float Px = At.X + Box.X * .5f - (Cell * 4 + 8 + Gap * 3) * .5f; const float Py = At.Y + 58;
		for (int32 i = 0; i < 3; ++i)
		{
			const bool bEffect = i == 2;
			const int32 Level = O.Name == Parts[i] ? O.To : bEffect ? Load.KeyLevel(*R) : Load.WeaponLevel(Parts[i]), Need = bEffect ? R->EffectLevel : Max;
			if (!Level) { P.Circle({ Px + Cell * .5f, Py + Cell * .5f }, Cell * .5f, Hex(0xFBF0D0, .45f)); P.Circle({ Px + Cell * .5f, Py + Cell * .5f }, Cell * .5f - 4.f, Ink); }
			if (bEffect && !Level && R->HasTwoKeys())
			{
				// Either of the two will do.
				const float Half = Cell * .54f;
				P.Image(Icon(R->Effect), { Px + 2, Py + 2 }, { Half, Half }, FLinearColor(.16f, .18f, .2f, .75f));
				P.Image(Icon(R->Effect2), { Px + Cell - Half - 2, Py + Cell - Half - 2 }, { Half, Half }, FLinearColor(.16f, .18f, .2f, .75f));
				P.Text(TEXT("or"), { Px + Cell * .5f, Py + Cell * .5f - 13 }, EFont::Black, 20, Cream, EAlign::Center, 3);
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
	if (!P.bPad || bFocus)
	{
		const FString N = FString::FromInt(Number);
		const FKeyName K{ *N, TEXT("A") };
		P.Key(K, { CardW * .5f - FPainter::KeyWidth(K, P.bPad, 1.24f) * .5f, CardH - 25 }, 1.24f);
	}
}

// ---------------------------------------------------------------- the whole screen

void FLootScreen::Paint(FPainter& P, ARoundGame& Round, FSpots& Spots, float InW, float InH, double InNow, float Dt)
{
	W = InW; H = InH; Now = InNow;
	ALootField* Loot = Round.Loot();
	const TArray<FOffer>& Offers = Loot->Offers();
	if (Step == EStep::Closed) { Step = EStep::Signs; Since = Now; Chosen = INDEX_NONE; bTaken = bTold = false; Made = NAME_None; Bits.Reset(); Spots.Focus(Offers.Num() > 1 ? "Loot1" : "Loot0"); for (int32 i = 0; i < Offers.Num(); ++i) if (Offers[i].bCompletes) Spots.Focus(FName(*FString::Printf(TEXT("Loot%d"), i))); }
	const float T = Now - Since;
	if (Step == EStep::Merge) { Merge(P, Round); DrawConfetti(P, Dt); return; }

	// The world behind it goes soft.
	const float In = Step == EStep::Signs ? FMath::Clamp(T / .18f, 0.f, 1.f) : 1.f, Out = Step == EStep::Chosen ? FMath::Clamp((T - .8f) / .22f, 0.f, 1.f) : 0.f, Soft = In * (1.f - Out);
	// The chest that ran away lies there itself, so it stays easy to see and no other one looks up from below.
	const TCHAR* Caught = ASurprises::Header(Round);
	if (Round.Car()) Round.Car()->SetBlur(Caught ? Soft * .3f : Soft);
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, (Caught ? .2f : .38f) * Soft));
	const FPainter S = P.Faded(Soft);
	const float Lid = Step == EStep::Signs ? FMath::Clamp((T - BurstAt) / .25f, 0.f, 1.f) : 1.f;
	if (Lid > 0.f && !Caught)
	{
		const FVector2f C(W * .5f, H - 330.f);
		S.Fan(C, 1150.f * Lid, 14, Now * 7.0, FLinearColor(1.f, .75f, .3f, .55f * Lid), 0.f);
	}
	// The chest looks up from below: rises, shakes, and jumps when the lid opens.
	if (!Caught)
	{
		const float Rise = Step == EStep::Signs ? Pop(T / .3f) : 1.f, Rattle = T > .2f && T < BurstAt && Step == EStep::Signs ? FMath::Sin(Now * 75.0) * 5.f : 0.f;
		const float Jump = Step == EStep::Signs && T > BurstAt ? FMath::Exp(-(T - BurstAt) * 9.f) : 0.f, Breath = .015f * FMath::Sin(Now * 3.9);
		const FVector2f Pic = PictureSize(TEXT("chest-big"));
		const float Wd = 430.f, Ht = Wd * Pic.Y / FMath::Max(Pic.X, 1.f);
		const FPainter G = S.Group({ W * .5f - Wd * .5f, H + 104.f - Ht * Rise - 60.f * Jump }, { Wd, Ht }, 1.f + .12f * Jump + Breath, Rattle, { .5f, 1.f });
		G.Image(TEXT("chest-big"), { 0, 0 }, { Wd, Ht });
		S.Layer = G.Layer;
	}
	if (!bTold && Step == EStep::Signs && T >= BurstAt)
	{
		bTold = true;
		Confetti({ W * .5f, H - 220.f }, 34);
		int32 Best = 0; for (const FOffer& O : Offers) Best = FMath::Max(Best, O.Rarity);
		if (Best == 2) Round.Noise2D("LootEpic"); else if (Best == 1) Round.Noise2D("LootRare");
	}
	const TCHAR* Head = Caught ? Caught : Loot->IsGold() ? TEXT("WHAT A JUMP! PICK ONE!") : TEXT("PICK ONE!");
	const float HeadW = Measure(Head, Font(EFont::Sign, 50)).X + 108.f;
	S.Plate(EPlate::Navy, { W * .5f - HeadW * .5f, -26.f - 120.f * (1.f - In) }, { HeadW, 122 });
	S.Text(Head, { W * .5f, 12.f - 120.f * (1.f - In) }, EFont::Sign, 50, Mustard, EAlign::Center);

	const int32 N = Offers.Num();
	const float X0 = W * .5f - (N * CardW + (N - 1) * CardGap) * .5f;
	const FOffer* Hot = nullptr;
	int32 Last = S.Layer;
	for (int32 i = 0; i < N; ++i)
	{
		const FName Id(*FString::Printf(TEXT("Loot%d"), i));
		FVector2f At(X0 + i * (CardW + CardGap), CardTop);
		float Size = 1.f, Turn = i == 0 && N == 3 ? -1.2f : i == 2 ? 1.2f : 0.f, Fade = 1.f;
		const bool bFocus = Spots.Is(Id) && Step == EStep::Signs && T > ReadyAt - .2f;
		if (Step == EStep::Signs)
		{
			const float U = (T - BurstAt - .08f * i) / .5f;
			if (U <= 0.f) continue;
			const float A = Pop(U);
			At = FMath::Lerp(FVector2f(W * .5f - CardW * .5f, CardTop + 620.f), At, A);
			Size = FMath::Lerp(.15f, 1.f, A); Turn = FMath::Lerp(20.f, Turn, A); Fade = FMath::Clamp(U * 4.f, 0.f, 1.f);
			if (bFocus) { At.Y -= 8.f; Size *= 1.035f; Turn = 0.f; }
			if (T > ReadyAt - .25f) Spots.Add({ Id, { X0 + i * (CardW + CardGap), CardTop }, { CardW, CardH }, [this, i, &Round] { Choose(i, Round); }, true });
			if (bFocus) Hot = &Offers[i];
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
		FPainter C = P.Group(At, { CardW, CardH }, Size, Turn, { .5f, .2f }).Faded(Fade);
		C.Layer = Last;
		Card(C, Round, Offers[i], i + 1, bFocus, !(Step == EStep::Chosen && i == Chosen));
		Last = C.Layer;
	}
	P.Layer = FMath::Max(Last, S.Layer);
	if (Step == EStep::Chosen && !bTaken && Offers.IsValidIndex(Chosen)) Hot = &Offers[Chosen];
	const FLoadout& Load = Round.Arms()->Load;
	if (Load.IsFull() && Step == EStep::Signs && T > ReadyAt)
	{
		P.Plate(EPlate::Navy, { 30, H - 30 - 172 }, { 430, 172 });
		P.Text(TEXT("All 12 slots are full."), { 56, H - 30 - 154 }, EFont::ExtraBold, 28, Mustard);
		P.Wrapped(TEXT("You will only find upgrades until a super weapon frees a slot."), { 56, H - 30 - 118 }, 378, EFont::Bold, 28);
	}
	Slots(P, Round, W, H, Now, Hot);

	if (Step == EStep::Chosen && Offers.IsValidIndex(Chosen))
	{
		const FOffer O = Offers[Chosen];
		if (T < .78f)
		{
			// The sticker grows, then dives into its slot.
			float SlotSize; const FVector2f To = SlotMiddle(Load, O, W, H, SlotSize), From(X0 + Chosen * (CardW + CardGap) + CardW * .5f, CardTop + 8.f);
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
			Made = Loot->Take(Chosen);
		}
		if (bTaken && !Made.IsNone() && T > 1.15f) { Step = EStep::Merge; Since = Now; bTold = false; Round.Noise2D("LootMerge"); }
		else if (bTaken && Made.IsNone() && T > 1.02f) { Step = EStep::Closed; if (Round.Car()) Round.Car()->SetBlur(0.f); Loot->Close(); }
	}
	DrawConfetti(P, Dt);
}

void FLootScreen::Choose(int32 Sign, ARoundGame& Round)
{
	if (Step != EStep::Signs || Now - Since < ReadyAt || !Round.Loot()->Offers().IsValidIndex(Sign)) return;
	Step = EStep::Chosen; Since = Now; Chosen = Sign; bTaken = false;
	Round.Noise2D("LootChoose");
}

void FLootScreen::Act(ARoundGame& Round, FSpots& Spots)
{
	if (Step == EStep::Merge) { if (Now - Since > 1.7) { Step = EStep::Closed; if (Round.Car()) Round.Car()->SetBlur(0.f); Round.Loot()->Close(); } return; }
	if (Step == EStep::Signs) Spots.Act();
}

bool FLootScreen::Press(const FKey& K, ARoundGame& Round, FSpots& Spots)
{
	if (Step == EStep::Merge) { Act(Round, Spots); return true; }
	const int32 i = K == EKeys::One || K == EKeys::NumPadOne ? 0 : K == EKeys::Two || K == EKeys::NumPadTwo ? 1 : K == EKeys::Three || K == EKeys::NumPadThree ? 2 : INDEX_NONE;
	if (i != INDEX_NONE) { Choose(i, Round); return true; }
	if (K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom) { Act(Round, Spots); return true; }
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
		const FKeyName K{ TEXT("Enter"), TEXT("A") };
		const float KW = FPainter::KeyWidth(K, P.bPad), TW = Measure(TEXT("Try it out"), Font(EFont::Sign, 30)).X;
		P.Key(K, { W * .5f - (KW + 16 + TW) * .5f, 978 }); P.Text(TEXT("Try it out"), { W * .5f - (KW + 16 + TW) * .5f + KW + 16, 978 }, EFont::Sign, 30, Cream, EAlign::Left, 5);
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
