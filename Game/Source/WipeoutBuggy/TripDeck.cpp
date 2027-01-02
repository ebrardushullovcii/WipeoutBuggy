#include "TripDeck.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CardSigns.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripLaps.h"
#include "TripSettings.h"
#include "TripSigns.h"

using namespace TripSigns;

namespace
{
	// The measures of LootScreen.cpp.
	constexpr float CardW = 462.f, CardH = 556.f, CardGap = 52.f, CardTop = 186.f;

	/** How much smaller the cards get, so that all of them fit. */
	float Shrink(int32 N, float W) { return FMath::Min(1.f, (W - 48.f) / FMath::Max(N * CardW + (N - 1) * CardGap, 1.f)); }
	FVector2f Place(int32 i, int32 N, float W) { const float K = Shrink(N, W); return { W * .5f - (N * CardW + (N - 1) * CardGap) * .5f * K + i * (CardW + CardGap) * K, CardTop }; }
	void Ropes(const FPainter& P) { P.Rope(70, 10); P.Rope(CardW - 88, 10); }
	EPlate PlateOf(ETripCard Kind) { return Kind == ETripCard::Stunt ? EPlate::Mustard : Kind == ETripCard::Souvenir ? EPlate::Cream : Kind == ETripCard::Rule || Kind == ETripCard::Lap ? EPlate::Rivets : Kind == ETripCard::Gold ? EPlate::Mustard : EPlate::Navy; }
	bool IsRounds(ETripCard Kind) { return Kind == ETripCard::Weapon || Kind == ETripCard::Effect || Kind == ETripCard::Merge; }
}

float FTripDeck::High() const { return CardH + (FCardSigns::bShow ? FCardSigns::High + 8.f : 0.f); }

void FTripDeck::Watch(ARoadTrip& Trip, double InNow)
{
	Now = InNow;
	const FTripMeta& Meta = Trip.Meta;
	const bool bPicks = Trip.Loot()->IsPicking() && Meta.Cards(Trip).Num() > 0;
	Gone.RemoveAll([this](const FGone& G) { return Now - G.Since > .8 || Now < G.Since; });
	if (bPicks == bUp && (!bPicks || Meta.Dealt == Seen)) return;
	const bool bSame = bUp && bPicks && Meta.Took == INDEX_NONE; // rolled again, or one of them thrown out
	if (bUp)
		for (int32 i = 0; i < Shown.Num(); ++i)
			if (!bSame || Meta.Threw == INDEX_NONE || Meta.Threw == i) Gone.Add({ Shown[i], i, Shown.Num(), Now, !bSame && (bChest || Meta.Took == i), bSame && Meta.Threw == i });
	if (!bPicks)
	{
		bUp = false;
		if (Trip.Car()) Trip.Car()->SetBlur(0.f);
		return;
	}
	Newest = bSame && Meta.Threw != INDEX_NONE && Shown.Num() == Meta.Cards(Trip).Num() ? Meta.Threw : INDEX_NONE;
	const bool bFirst = !bUp;
	bUp = true; Seen = Meta.Dealt; Shown = Meta.Cards(Trip);
	// A chest rises, rattles and bursts like in a round, only a little quicker. New cards for old ones come at once.
	bChest = Meta.TakesAll();
	BurstAt = bChest ? .4f : bFirst ? .06f : .12f;
	ReadyAt = bChest ? .75f : .4f;
	bBurst = false;
	Since = Now;
}

void FTripDeck::Paint(const FPainter& P, ARoadTrip& Trip, FSpots& Spots, float W, float H, float Dt)
{
	if (!bUp) return;
	const FTripMeta& Meta = Trip.Meta;
	Look.W = W; Look.H = H; Look.Now = Now;
	const float T = Now - Since, In = bChest || !Gone.Num() ? FMath::Clamp(T / .18f, 0.f, 1.f) : 1.f;
	if (Trip.Car()) Trip.Car()->SetBlur(In);
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .38f * In));
	const FPainter S = P.Faded(In);
	const float Lid = FMath::Clamp((T - BurstAt) / .25f, 0.f, 1.f);
	int32 Best = 0; for (const FTripCard& C : Shown) Best = FMath::Max(Best, C.Rarity);
	S.Fan({ W * .5f, H - 330.f }, 1150.f * Lid, 14, Now * 7.0, Meta.About() == ETripPick::Merge || Best == 2 ? FLinearColor(.66f, .36f, .95f, .6f * Lid) : FLinearColor(1.f, .75f, .3f, .55f * Lid), 0.f);
	if (bChest)
	{
		// The chest looks up from below: rises, shakes, and jumps when the lid opens.
		const float Rise = Pop(T / .26f), Rattle = T > .17f && T < BurstAt ? FMath::Sin(Now * 75.0) * 5.f : 0.f, Jump = T > BurstAt ? FMath::Exp(-(T - BurstAt) * 9.f) : 0.f;
		const FVector2f Pic = PictureSize(TEXT("chest-big"));
		const float Wd = 430.f, Ht = Wd * Pic.Y / FMath::Max(Pic.X, 1.f);
		const FPainter G = S.Group({ W * .5f - Wd * .5f, H + 104.f - Ht * Rise - 60.f * Jump }, { Wd, Ht }, 1.f + .12f * Jump + .015f * FMath::Sin(Now * 3.9), Rattle, { .5f, 1.f });
		G.Image(TEXT("chest-big"), { 0, 0 }, { Wd, Ht });
		S.Layer = G.Layer;
	}
	if (!bBurst && T >= BurstAt)
	{
		bBurst = true;
		if (bChest || Best || Meta.About() == ETripPick::Rule) Look.Confetti({ W * .5f, bChest ? H - 220.f : 90.f }, bChest ? 34 : 22);
		if (Best == 2) Trip.Noise2D("trip_card_gold"); else if (Best == 1) Trip.Noise2D("trip_card_rare");
	}
	PaintGone(S, Trip, W, H, 0.f);

	const int32 N = Shown.Num();
	const float K = Shrink(N, W), Tall = High();
	const bool bReady = IsReady();
	struct FHung { int32 i; FPainter C; bool bFocus; };
	TArray<FHung, TInlineAllocator<5>> Hung;
	for (int32 i = 0; i < N; ++i)
	{
		const FVector2f Home = Place(i, N, W);
		const bool bFocus = !bChest && i == Trip.SelectedCard;
		const float U = Newest != INDEX_NONE && i != Newest ? 1.f : (T - BurstAt - (Newest != INDEX_NONE ? 0.f : .06f * i)) / (bChest ? .5f : .38f);
		if (U <= 0.f) continue;
		const float A = Pop(U), Side = N > 1 ? 2.f * i / (N - 1) - 1.f : 0.f;
		// Out of the chest, or down from above on their ropes.
		FVector2f At = bChest ? FMath::Lerp(FVector2f(W * .5f - CardW * K * .5f, CardTop + 620.f), Home, A) : FVector2f(Home.X, FMath::Lerp(-Tall * K - 40.f, Home.Y, A));
		float Size = bChest ? FMath::Lerp(.15f, 1.f, A) : 1.f, Turn = FMath::Lerp(bChest ? 20.f : 5.f * Side, 1.2f * Side, A);
		if (bFocus && U >= 1.f) { At.Y -= 8.f; Size *= 1.035f; Turn = 0.f; }
		const FPainter C = P.Group(At, FVector2f(CardW, Tall) * K, Size, Turn, { .5f, .2f }).Group({ 0, 0 }, { CardW, Tall }, K, 0.f, { 0.f, 0.f }).Faded(bChest ? FMath::Clamp(U * 4.f, 0.f, 1.f) : 1.f);
		Hung.Add({ i, C, bFocus });
		if (bReady) Spots.Add({ FName(*FString::Printf(TEXT("Card%d"), i)), Home, FVector2f(CardW, Tall) * K, [&Trip, i] { Trip.Choose(i); }, true });
	}
	// The ropes go behind the header, however wide it is, and the cards hang in front of it.
	int32 Last = S.Layer;
	for (const FHung& One : Hung) { One.C.Layer = Last; Ropes(One.C); Last = One.C.Layer; }
	S.Layer = FMath::Max(Last, S.Layer);
	const FString Head = Meta.Heading().ToUpper();
	const float HeadW = Measure(Head, Font(EFont::Sign, 50)).X + 108.f;
	S.Plate(EPlate::Navy, { W * .5f - HeadW * .5f, -26.f - 120.f * (1.f - In) }, { HeadW, 122 });
	S.Text(Head, { W * .5f, 12.f - 120.f * (1.f - In) }, EFont::Sign, 50, Mustard, EAlign::Center);
	Last = S.Layer;
	for (const FHung& One : Hung)
	{
		One.C.Layer = Last;
		Card(One.C, Trip, Shown[One.i], One.i + 1, One.bFocus, true, bChest);
		Last = One.C.Layer;
	}
	P.Layer = FMath::Max(Last, S.Layer);
	if (Meta.About() == ETripPick::Lap) TripLaps::PaintBoard(P, Trip, W, H);
	Buttons(P, Trip, Spots, W, H);
	FLootScreen::Slots(P, Trip, W, H, Now, bChest ? nullptr : Meta.OfferAt(Trip.SelectedCard));
	// The tabs of the last card reach down to the row of weapons, so they lie on top of it.
	Last = P.Layer;
	for (const FHung& One : Hung) { One.C.Layer = Last; SetTabs(One.C, Trip, Shown[One.i], Shown[One.i].Kind == ETripCard::Merge ? CardH : Tall); Last = One.C.Layer; }
	P.Layer = Last;
	Look.DrawConfetti(P, Dt);
}

void FTripDeck::PaintGone(const FPainter& P, ARoadTrip& Trip, float W, float H, float Dt)
{
	Look.W = W; Look.H = H; Look.Now = Now;
	int32 Last = P.Layer;
	for (const FGone& G : Gone)
	{
		const float T = Now - G.Since, K = Shrink(G.Of, W);
		FVector2f At = Place(G.Place, G.Of, W);
		const float Way = G.Of > 1 ? 2.f * G.Place / (G.Of - 1) - 1.f : 0.f;
		float Size = 1.f, Turn = 0.f;
		if (G.bTaken) { const float U = FMath::Clamp(T / .45f, 0.f, 1.f); At.Y -= 900.f * U * U; Size = 1.06f; if (U >= 1.f) continue; }
		else if (G.bThrown) { const float U = T / .7f; if (U >= 1.f) continue; At += FVector2f((Way == 0.f ? 1.f : Way) * 900.f * U, -260.f * FMath::Sin(U * PI) + 900.f * U * U * U); Turn = (Way == 0.f ? 1.f : Way) * 300.f * U; Size = 1.f - .45f * U; }
		else { const float U = T / .42f; if (U >= 1.f) continue; At.Y += 1100.f * U * U; Turn = Way * 34.f * U; }
		const FPainter C = P.Group(At, FVector2f(CardW, High()) * K, Size, Turn, G.bThrown ? FVector2f(.5f, .5f) : FVector2f(.5f, .2f)).Group({ 0, 0 }, { CardW, High() }, K, 0.f, { 0.f, 0.f });
		C.Layer = Last;
		Ropes(C);
		Card(C, Trip, G.Card, G.Place + 1, false, !G.bTaken, false);
		Last = C.Layer;
	}
	P.Layer = Last;
	// The sticker grows, then dives to where the car carries it.
	for (const FGone& G : Gone)
	{
		if (!G.bTaken || G.Card.Name.IsNone()) continue;
		const float U = float(Now - G.Since) / .6f;
		if (U >= 1.f) continue;
		const float D = FMath::Clamp((U - .3f) / .7f, 0.f, 1.f), A = D * D * D, K = Shrink(G.Of, W);
		const FVector2f From = Place(G.Place, G.Of, W) + FVector2f(CardW * .5f, 8.f) * K, To(W - 120.f - 60.f * G.Place, H - (G.Card.Kind == ETripCard::Stunt ? 105.f : 45.f));
		const float Px = FMath::Lerp(FMath::Lerp(212.f, 270.f, EaseOut(U / .3f)) * K, 40.f, A);
		Badge(P, G.Card.Name, G.Card.Kind, FMath::Lerp(From, To, A), Px);
	}
	if (Dt > 0.f) Look.DrawConfetti(P, Dt);
}

void FTripDeck::Card(const FPainter& P, const ARoadTrip& Trip, const FTripCard& C, int32 Number, bool bFocus, bool bIcon, bool bAll) const
{
	const float Tall = High(), Mid = CardW * .5f;
	const FVector2f Size(CardW, Tall);
	if (C.Kind == ETripCard::Merge) Look.AskCard(P, Trip, C.Name, Number, bFocus);
	else if (IsRounds(C.Kind)) Look.Card(P, Trip, C.Offer, Number, bFocus, bIcon);
	else
	{
		const EPlate Kind = PlateOf(C.Kind);
		const bool bLight = Kind == EPlate::Mustard || Kind == EPlate::Cream;
		const FLinearColor Words = bLight ? Ink : Cream;
		if (bFocus) P.FocusRing({ 0, 0 }, Size, 18, bLight ? Red : Mustard);
		P.Plate(Kind, { 0, 0 }, Size);
		P.Text(FString(TripCards::KindName(C.Kind)).ToUpper(), { 26, 24 }, EFont::ExtraBold, 25, Words);
		if (!C.From && (C.Kind == ETripCard::Stunt || C.Kind == ETripCard::Souvenir))
		{
			P.Outlined({ CardW - 100, 22 }, { 74, 38 }, bLight ? Red : Mustard, 8, 3);
			P.Text(TEXT("NEW"), { CardW - 63, 26 }, EFont::ExtraBold, 25, bLight ? Cream : Ink, EAlign::Center);
		}
		if (C.Rarity)
		{
			const FPainter R = P.Group({ 20, 62 }, { 110, 42 }, 1.f + .03f * FMath::Sin(Now * 7.0), -5.f);
			R.Outlined({ 0, 0 }, { C.Rarity == 2 ? 104.f : 96.f, 40 }, C.Rarity == 2 ? Purple : Water, 8, 4, Cream);
			R.Text(C.Rarity == 2 ? TEXT("EPIC!") : TEXT("RARE!"), { C.Rarity == 2 ? 52.f : 48.f, 2 }, EFont::Sign, 25, Cream, EAlign::Center);
			P.Layer = R.Layer;
		}
		if (bIcon)
		{
			const float IconPx = 240.f * (bFocus ? 1.f + .04f * FMath::Sin(Now * 8.0) : 1.f);
			if (C.Kind == ETripCard::Lap) { const FString Pic = TripLaps::IconOf(C.Name); if (HasPicture(Pic)) P.Image(Pic, FVector2f(Mid, 58) - FVector2f(IconPx, IconPx) * .5f, { IconPx, IconPx }); else Badge(P, C.Name, C.Kind, { Mid, 58 }, IconPx); }
			else Badge(P, C.Name, C.Kind, { Mid, 58 }, IconPx);
		}
		const bool bTwo = Measure(C.Title, Font(EFont::Sign, 44)).X > CardW - 60.f;
		P.Wrapped(C.Title, { 30, bTwo ? 178.f : 204.f }, CardW - 60.f, EFont::Sign, 44, bLight ? Ink : Mustard, 1.05f, EAlign::Center);
		FString Text = C.What;
		if (Text.Len() && !Text.EndsWith(TEXT(".")) && !Text.EndsWith(TEXT("!"))) Text += TEXT(".");
		Block(P, Text, { 34, 288 }, { CardW - 68.f, Tall - 288.f - 128.f }, EFont::Bold, 31, Words, EAlign::Center);
		// The dark chip: what this makes of what's there already.
		FString Chip;
		if (C.Kind == ETripCard::Stunt) Chip = C.From ? FString::Printf(TEXT("Level %d to %d"), C.From, C.Level) : C.Level > 1 ? FString::Printf(TEXT("Starts at level %d"), C.Level) : FString::Printf(TEXT("Stunt %d of %d"), FMath::Min(Trip.Meta.Stunted.Num() + 1, Trip.Meta.StuntPlaces()), Trip.Meta.StuntPlaces());
		else if (C.Kind == ETripCard::Souvenir) Chip = C.From ? FString::Printf(TEXT("You have %d"), C.From) : FString(TEXT("Works by itself"));
		else if (C.Kind == ETripCard::Gold) Chip = FString::Printf(TEXT("Gold %d"), C.Level);
		else if (C.Kind == ETripCard::Rule) Chip = TEXT("For the rest of the trip");
		else if (C.Kind == ETripCard::Lap) Chip = TEXT("Only in endless laps");
		else if (C.Kind == ETripCard::Keep) Chip = TEXT("They ask again later");
		else Chip = TEXT("Every one counts");
		const FVector2f At(18, Tall - 20 - 74), Box(CardW - 36, 60);
		P.Fill(At, Box, Ink, 12);
		const bool bLights = C.Kind == ETripCard::Stunt || C.Kind == ETripCard::Gold;
		const float Px = Fit(Chip, EFont::ExtraBold, 28, Box.X - 30.f - (bLights ? 90.f : 0.f)), Wd = Measure(Chip, Font(EFont::ExtraBold, Px)).X, X = At.X + (Box.X - Wd - (bLights ? C.Kind == ETripCard::Gold ? 148.f : 92.f : 0.f)) * .5f;
		P.Text(Chip, { X, At.Y + 30 - Px * .62f }, EFont::ExtraBold, Px);
		if (bLights) Dots(P, { X + Wd + 28.f, At.Y + 30 }, C.Level, C.Kind == ETripCard::Gold ? FTripMeta::GoldLevels : FTripMeta::StuntLevels, 9.f);
		if (!bAll && (!P.bPad || bFocus))
		{
			const FKeyName Key = FGameSettings::Get().PickHint(Number - 1);
			P.Key(Key, { Mid - FPainter::KeyWidth(Key, P.bPad, 1.24f) * .5f, Tall - 25 }, 1.24f);
		}
	}
	if (bAll) P.Piece(TEXT("check"), { Mid - 32.f, (C.Kind == ETripCard::Merge ? CardH : Tall) - 34.f }, { 64, 64 });
	if (!Trip.Pocket.IsNone() && Trip.Pocket == C.Name)
	{
		const FPainter R = P.Group({ Mid - 75, -40 }, { 150, 52 }, 1.f, -3.f);
		R.Outlined({ 0, 0 }, { 150, 52 }, DarkRed, 10, 4, Cream);
		R.Text(TEXT("ON HOLD"), { 75, 8 }, EFont::ExtraBold, 29, Cream, EAlign::Center);
		P.Layer = R.Layer;
	}
}

/** The sets this card belongs to, on small tabs at its foot: what it would make of them, and in color when that wakes up something new. */
void FTripDeck::SetTabs(const FPainter& P, const ARoadTrip& Trip, const FTripCard& C, float Foot) const
{
	if (!TripSettings::bSets || C.Kind == ETripCard::Keep || C.Kind == ETripCard::TuneUp || C.Kind == ETripCard::Gold || C.Kind == ETripCard::Lap) return;
	const FTripMeta& Meta = Trip.Meta;
	const bool bNew = C.Kind != ETripCard::Merge && Meta.Sets.IsNew(Trip, Meta, C.Name);
	// Side by side in one row, so they stay clear of the weapons below the last card.
	struct FTab { const FTripSet* Set; FString Text; bool bWakes; float Wide; };
	TArray<FTab, TInlineAllocator<4>> Tabs;
	const float Gap = 8.f, Pad = 54.f, Px = 25.f;
	float All = -Gap;
	for (const int32 i : FTripSets::Of(C.Name))
	{
		const FTripSet& S = FTripSets::All()[i];
		const int32 Has = Meta.Sets.Has(i), Then = FMath::Min(Has + bNew, FTripSets::Needs[2]), Tier = FTripSets::TierOf(Then);
		const bool bWakes = Tier > FTripSets::TierOf(Has);
		const int32 Of = Tier >= 3 ? FTripSets::Needs[2] : Tier && !bWakes ? FTripSets::Needs[Tier] : FTripSets::Needs[FMath::Max(Tier - bWakes, 0)];
		FTab T{ &S, FString::Printf(TEXT("%s %d/%d"), *S.Title, Then, Of), bWakes, 0.f };
		T.Wide = Measure(T.Text, Font(EFont::ExtraBold, Px)).X + Pad;
		All += T.Wide + Gap;
		Tabs.Add(MoveTemp(T));
	}
	if (Tabs.IsEmpty()) return;
	const float K = FMath::Min(1.f, (CardW + 24.f) / All);
	const FPainter Q = P.Group({ (CardW - All * K) * .5f, Foot + 26.f }, FVector2f(All, 40.f) * K, 1.f, 0.f, { 0.f, 0.f }).Group({ 0, 0 }, { All, 40.f }, K, 0.f, { 0.f, 0.f });
	float X = 0.f;
	for (const FTab& T : Tabs)
	{
		Q.Outlined({ X, 0 }, { T.Wide, 40 }, T.bWakes ? T.Set->Color : Navy, 12, 4, T.bWakes ? Cream : Ink);
		Q.Circle({ X + 22.f, 20 }, 9.f, T.Set->Color, 2.5f, Cream);
		Q.Text(T.Text, { X + 39.f, 20.f - Px * .62f }, EFont::ExtraBold, Px, Cream);
		X += T.Wide + Gap;
	}
	P.Layer = Q.Layer;
}

/** Bottom left, as in a round: the same two, and the one for putting a card aside. An opened chest only has the way on. */
void FTripDeck::Buttons(const FPainter& P, ARoadTrip& Trip, FSpots& Spots, float W, float H) const
{
	const FTripMeta& Meta = Trip.Meta;
	struct FButton { FName Id; FKeyName Key; FString Text, More; bool bOn; EPlate Kind; TFunction<void()> Act; };
	TArray<FButton, TInlineAllocator<3>> All;
	const FGameSettings& Set = FGameSettings::Get();
	ARoadTrip* T = &Trip;
	const FString Hold = FGameSettings::PadLabel(TEXT("LB"));
	if (bChest) All.Add({ "Go", Set.Hint(EAct::Accept), TEXT("Drive on"), Shown.Num() > 1 ? TEXT("All of it is yours") : TEXT("It's yours"), true, EPlate::Mustard, [T] { T->Choose(0); } });
	else if (Meta.About() == ETripPick::Level)
	{
		const bool bHeld = !Trip.Pocket.IsNone() && Shown.IsValidIndex(Trip.SelectedCard) && Shown[Trip.SelectedCard].Name == Trip.Pocket;
		if (Meta.RollsLeft() > 0) All.Add({ "Roll", Set.Hint(EAct::Reroll), TEXT("New cards"), FString::Printf(TEXT("%d left this trip"), Meta.RollsLeft()), Meta.CanRoll(), EPlate::Teal, [T] { T->Press(EKeys::R); } });
		if (Meta.ThrowsLeft() > 0) All.Add({ "Throw", Set.Hint(EAct::Banish), TEXT("Never again"), FString::Printf(TEXT("%d left this trip"), Meta.ThrowsLeft()), Meta.CanThrow(Trip.SelectedCard), EPlate::Teal, [T] { T->Press(EKeys::X); } });
		const ETripCard Kind = Shown.IsValidIndex(Trip.SelectedCard) ? Shown[Trip.SelectedCard].Kind : ETripCard::TuneUp;
		All.Add({ "Hold", { TEXT("P"), *Hold }, bHeld ? TEXT("Let it go") : TEXT("Hold it"), bHeld ? TEXT("It waits for you") : TEXT("Comes back next time"), Kind != ETripCard::TuneUp && Kind != ETripCard::Souvenir && Kind != ETripCard::Gold, EPlate::Teal, [T] { T->Press(EKeys::P); } });
	}
	constexpr float Wide = 344.f, Gap = 14.f;
	const bool bRow = 30.f + All.Num() * (Wide + Gap) < W - 560.f;
	const float Tall = bRow ? 92.f : 84.f, Low = H - 30.f;
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FButton& B = All[i];
		const FVector2f At = bRow ? FVector2f(30.f + i * (Wide + Gap), Low - Tall) : FVector2f(30.f, Low - Tall - (All.Num() - 1 - i) * (Tall + 10.f)), Size(Wide, Tall);
		if (B.bOn && IsReady() && Spots.Is(B.Id)) P.FocusRing(At, Size, 18);
		P.Plate(B.bOn ? B.Kind : EPlate::Off, At, Size);
		const FPainter Q = B.bOn ? P : P.Faded(.6f);
		const FKeyName K = B.Key;
		const float X = At.X + 22.f + FPainter::KeyWidth(K, P.bPad) + 16.f, Room = At.X + Wide - 32.f - X;
		const FLinearColor Words = B.Kind == EPlate::Mustard ? Ink : Cream;
		Q.Layer = P.Layer;
		Q.Key(K, { At.X + 22.f, At.Y + Tall * .5f - 21.f });
		Q.Text(B.Text, { X, At.Y + Tall * .5f - 37.f }, EFont::Sign, Fit(B.Text, EFont::Sign, 31, Room), Words);
		Q.Text(B.More, { X, At.Y + Tall * .5f + 3.f }, EFont::Bold, Fit(B.More, EFont::Bold, 25, Room), Words);
		P.Layer = Q.Layer;
		if (B.bOn && IsReady()) Spots.Add({ B.Id, At, Size, B.Act, true });
	}
}
