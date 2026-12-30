#include "TripScreens.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Challenges.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "LootScreen.h"
#include "RoadTrip.h"
#include "SignKit.h"
#include "TripBook.h"
#include "TripSettings.h"

using namespace Sign;

namespace
{
	const TCHAR* PageNames[] = { TEXT("Cars"), TEXT("Drivers"), TEXT("First weapon"), TEXT("Shop"), TEXT("Challenges"), TEXT("Records") };

	FString Watch(float Seconds)
	{
		const int32 N = FMath::Max(0, int32(Seconds));
		return FString::Printf(TEXT("%d:%02d"), N / 60, N % 60);
	}

	FLinearColor KindColor(ETripCard Kind)
	{
		switch (Kind)
		{
		case ETripCard::Weapon: return Red;
		case ETripCard::Effect: return Teal;
		case ETripCard::Stunt: return Hex(0xD9620F);
		case ETripCard::Souvenir: return Hex(0x7A3FC0);
		case ETripCard::Rule: return DarkRed;
		case ETripCard::TuneUp: return NavyLight;
		case ETripCard::Merge: return Hex(0x7A3FC0);
		case ETripCard::Keep: return NavyLight;
		}
		return Navy;
	}

	/** As large as it fits, and never larger than Px. */
	float Fit(const FString& S, EFont Face, float Px, float Width) { return FMath::Min(Px, Px * Width / FMath::Max(1.f, Measure(S, Font(Face, Px)).X)); }

	/** Wrapped text that gets smaller before it runs out of its box. */
	void Block(const FPainter& P, const FString& S, FVector2f At, FVector2f Box, EFont Face, float Px, const FLinearColor& Color, EAlign Align)
	{
		while (Px > 15.f && LineCount(S, Box.X, Font(Face, Px)) * Px * 1.2f > Box.Y) Px -= 1.f;
		P.Wrapped(S, At, Box.X, Face, Px, Color, 1.2f, Align);
	}

	/** Its picture, or a badge in the colour of its kind until it has one. */
	void Badge(const FPainter& P, FName Name, ETripCard Kind, FVector2f Mid, float Size)
	{
		if (const FString Icon = FLootScreen::Icon(Name); !Name.IsNone() && HasPicture(Icon)) { P.Image(Icon, Mid - FVector2f(Size, Size) * .5f, { Size, Size }); return; }
		P.Circle(Mid, Size * .46f, KindColor(Kind), Size * .035f, Ink);
		P.Star(Mid, Size * .28f, Kind == ETripCard::Keep ? Cream : Mustard);
	}

	/** Small round lights: this many of so many. */
	void Dots(const FPainter& P, FVector2f At, int32 On, int32 Of) { for (int32 i = 0; i < Of; ++i) P.Circle(At + FVector2f(i * 19.f, 0.f), 6.5f, i < On ? Mustard : Empty, 2.f, Ink); }

	/** 1.6 seconds, but 12,000 metres. */
	FString Tally(float V, bool bSmall) { return bSmall ? FString::Printf(TEXT("%.1f"), V) : Number(FMath::FloorToInt(V)); }

	void Hints(const FPainter& P, const FString& Line, float W, float Y) { P.Text(Line, { W * .5f, Y }, EFont::ExtraBold, 26, Cream, EAlign::Center, 4); }
}

// ---------------------------------------------------------------- the cards

void FTripPages::Cards(const FPainter& P, const ARoadTrip& R, float W, float H)
{
	const FTripMeta& Meta = R.Meta;
	const TArray<FTripCard>& Deck = Meta.Cards(R);
	const int32 N = Deck.Num();
	if (!N) return;
	const bool bAll = Meta.TakesAll();
	const float Gap = N > 4 ? 36.f : 30.f, Width = FMath::Min(N > 3 ? 403.f : 464.f, (W - 90.f - Gap * (N - 1)) / N), High = 520.f;
	const float Mid = W * .5f, Y = H * .5f - 266.f;
	P.Fill({ 0, 0 }, { W, H }, Ink.CopyWithNewOpacity(.74f));
	P.Text(Meta.Heading().ToUpper(), { Mid, Y - 130 }, EFont::Sign, Fit(Meta.Heading().ToUpper(), EFont::Sign, 81, W - 120.f), Mustard, EAlign::Center, 7, 5);
	for (int32 i = 0; i < N; ++i)
	{
		const FTripCard& C = Deck[i];
		const float Left = Mid + (i - (N - 1) * .5f) * (Width + Gap) - Width * .5f, X = Left + Width * .5f, In = Width - 48.f;
		const bool bHot = bAll || i == R.SelectedCard;
		P.Plate(EPlate::Cream, { Left, Y }, { Width, High });
		if (bHot) P.FocusRing({ Left, Y }, { Width, High }, 22, C.Rarity > 1 ? Purple : C.Rarity ? WaterLight : Mustard);
		const FString Detail = C.Detail.ToUpper();
		P.Fill({ Left + 20.f, Y + 20.f }, { Width - 40.f, 42.f }, C.bEvolves ? Purple : KindColor(C.Kind), 12.f);
		P.Text(Detail, { X, Y + 27.f }, EFont::Black, Fit(Detail, EFont::Black, 23, In - 12.f), Cream, EAlign::Center);
		Badge(P, C.Name, C.Kind, { X, Y + 146.f }, 148.f);
		P.Text(C.Title, { X, Y + 230.f }, EFont::Sign, Fit(C.Title, EFont::Sign, 38, In), Navy, EAlign::Center);
		Block(P, C.What, { Left + 24.f, Y + 290.f }, { In, 116.f }, EFont::Bold, 23, Ink, EAlign::Center);
		if (!C.GoesWith.IsEmpty()) Block(P, C.GoesWith, { Left + 24.f, Y + 412.f }, { In, 52.f }, EFont::ExtraBold, 20, C.bEvolves ? Purple : Teal, EAlign::Center);
		if (!R.Pocket.IsNone() && R.Pocket == C.Name) { P.Outlined({ X - 58.f, Y - 24.f }, { 116.f, 40.f }, DarkRed, 12.f); P.Text(TEXT("HELD"), { X, Y - 18.f }, EFont::Black, 23, Cream, EAlign::Center); }
		if (bAll) { P.Piece(TEXT("check"), { X - 28.f, Y + High - 34.f }, { 56, 56 }); continue; }
		P.Circle({ X, Y + High - 4.f }, 34, bHot ? Mustard : Navy, 5, Ink);
		P.Text(FString::FromInt(i + 1), { X, Y + High - 26.f }, EFont::Black, 33, bHot ? Ink : Cream, EAlign::Center);
	}
	FString Line = bAll ? FString(P.bPad ? TEXT("A   All yours, drive on") : TEXT("Enter   All yours, drive on")) : (P.bPad ? FString(TEXT("D-pad  Browse      A  Take")) : FString::Printf(TEXT("1 to %d  Take      Arrows  Browse"), N));
	if (Meta.About() == ETripPick::Level) Line += P.bPad ? TEXT("      X  Hold for next time") : TEXT("      P  Hold for next time");
	Hints(P, Line, W, Y + High + 56.f);
	if (Meta.About() == ETripPick::Level && (Meta.RollsLeft() || Meta.ThrowsLeft()))
	{
		const FString More = FString::Printf(TEXT("%s  New cards, %d left      %s  Never again, %d left"), P.bPad ? TEXT("Y") : TEXT("R"), Meta.RollsLeft(), P.bPad ? TEXT("LB") : TEXT("X"), Meta.ThrowsLeft());
		P.Text(More, { Mid, Y + High + 100.f }, EFont::ExtraBold, 24, Mustard, EAlign::Center, 4);
	}
}

// ---------------------------------------------------------------- what the car carries

void FTripPages::Carried(const FPainter& P, const ARoadTrip& R, float W, float H, bool bAll)
{
	const FTripMeta& Meta = R.Meta;
	const FLoadout& Load = R.Arms()->Load;
	float Y = 164.f;
	for (const FTripHas& S : Meta.Stunted)
	{
		const FString Title = TripCards::Title(Load, S.Name);
		P.Fill({ 28, Y }, { 300, 46 }, Navy.CopyWithNewOpacity(.86f), 12.f);
		P.Text(Title, { 44, Y + 8 }, EFont::ExtraBold, Fit(Title, EFont::ExtraBold, 22, 196.f), Cream);
		Dots(P, { 268, Y + 23 }, S.Count, FTripMeta::StuntLevels);
		// How close it is to going off.
		const float Share = S.Name == "CloseShave" ? float(Meta.Stunts.Shaves) / FMath::Max(Meta.Stunts.ShavesNeeded, 1) : S.Name == "Doughnut" ? Meta.Stunts.Circle : S.Name == "Snowball" ? Meta.Stunts.Snow : S.Name == "BunnyHop" ? FMath::Min(Meta.Stunts.Damage() / 2.2f, 1.f) : -1.f;
		if (Share > .01f) P.Fill({ 32, Y + 39 }, { 292.f * FMath::Min(Share, 1.f), 5 }, Mustard, 2.f);
		Y += 53.f;
	}
	for (const FTripHas& S : Meta.Rules)
	{
		P.Text(TripCards::Title(Load, S.Name), { 44, Y + 2 }, EFont::ExtraBold, 21, Mustard, EAlign::Left, 4);
		Y += 30.f;
	}
	if (!bAll || Meta.Souvenirs.IsEmpty()) return;
	const FLinearColor Dark = Navy.CopyWithNewOpacity(.92f);
	const int32 N = FMath::Min(Meta.Souvenirs.Num(), 24);
	const float X = W - 390.f, Top = 226.f;
	P.Fill({ X, Top }, { 362, 56.f + N * 28.f }, Dark, 14.f);
	P.Text(TEXT("Souvenirs"), { X + 22, Top + 10 }, EFont::Sign, 28, Mustard);
	for (int32 i = 0; i < N; ++i)
	{
		const FTripHas& S = Meta.Souvenirs[i];
		P.Text(TripCards::Title(Load, S.Name), { X + 22, Top + 48.f + i * 28.f }, EFont::Bold, 21, Cream);
		if (S.Count > 1) P.Text(FString::Printf(TEXT("x%d"), S.Count), { X + 340, Top + 48.f + i * 28.f }, EFont::Black, 21, Mustard, EAlign::Right);
	}
}

// ---------------------------------------------------------------- the pause and the end

void FTripPages::Stop(const FPainter& P, const ARoadTrip& R, float W, float H)
{
	const float Mid = W * .5f;
	const FTripBook& Book = FTripBook::Get();
	const TArray<FTripGoal> Fresh = Book.Fresh();
	FTripGoal Next;
	const bool bEnd = !R.bPauseTrip, bNext = Book.Closest(Next);
	const int32 Lines = FMath::Min(Fresh.Num(), 4);
	const float High = 446.f + (Lines ? 46.f + Lines * 38.f : 0.f) + (bNext ? 104.f : 0.f), Y = (H - High) * .5f;
	P.Fill({ 0, 0 }, { W, H }, Ink.CopyWithNewOpacity(.62f));
	P.Plate(EPlate::Rivets, { Mid - 540, Y }, { 1080, High });
	P.Text(R.bPauseTrip ? TEXT("PIT STOP") : R.bAtFinish ? TEXT("ROAD TRIP COMPLETE!") : TEXT("WIPED OUT!"), { Mid, Y + 34 }, EFont::Sign, 73, Mustard, EAlign::Center, 5);
	P.Text(FString::Printf(TEXT("%s    /    %d KOs    /    Level %d"), *Watch(R.News.RoundSeconds), R.News.Kills, R.Rank), { Mid, Y + 150 }, EFont::Black, 37, Cream, EAlign::Center);
	P.Text(FString::Printf(TEXT("%d bosses    /    %d postcards    /    Best %d KOs"), R.BossCount, int32(FMath::CountBits(uint32(R.SeenZones))), FMath::Max(R.Record, R.News.Kills)), { Mid, Y + 212 }, EFont::Bold, 28, Foam, EAlign::Center);
	P.Text(FString::Printf(TEXT("+%s gas money    /    %s to spend"), *Number(R.Meta.MoneyNow()), *Number(Book.Money())), { Mid, Y + 258 }, EFont::ExtraBold, 28, Mustard, EAlign::Center);
	float At = Y + 316.f;
	if (Lines)
	{
		P.Text(Fresh.Num() == 1 ? TEXT("Challenge done") : TEXT("Challenges done"), { Mid, At }, EFont::Sign, 30, Mustard, EAlign::Center);
		At += 44.f;
		for (int32 i = 0; i < Lines; ++i)
		{
			const FString Line = Fresh[i].Title + (TripSettings::bChallenges ? TEXT("   /   ") + Fresh[i].Opens : TEXT("   /   ") + Fresh[i].What);
			P.Text(Line, { Mid, At }, EFont::ExtraBold, Fit(Line, EFont::ExtraBold, 25, 980.f), Cream, EAlign::Center);
			At += 38.f;
		}
	}
	if (bNext)
	{
		const FString Line = TEXT("Almost:  ") + Next.Title + TEXT("   /   ") + Next.What;
		P.Text(Line, { Mid, At + 10.f }, EFont::Bold, Fit(Line, EFont::Bold, 26, 980.f), Cream, EAlign::Center);
		P.Bar({ Mid - 300, At + 54.f }, { 600, 24 }, Next.Now / FMath::Max(Next.Need, .001f), Mustard, 8, true);
	}
	const FString Go = R.IsOver() ? TEXT("New trip") : R.bAtFinish ? TEXT("Drive forever") : TEXT("Resume");
	const FString Keys = P.bPad ? TEXT("A  ") + Go + (bEnd && R.IsOver() ? TEXT("") : TEXT("       Y  New trip")) + TEXT("       X  Garage       B  Title") : TEXT("Enter  ") + Go + (bEnd && R.IsOver() ? TEXT("") : TEXT("       R  New trip")) + TEXT("       G  Garage       Esc  Title");
	P.Text(Keys, { Mid, Y + High - 76.f }, EFont::ExtraBold, 28, Cream, EAlign::Center);
}

// ---------------------------------------------------------------- the garage

void FTripPages::Open(ARoadTrip& Trip, EPage At)
{
	bOpen = true; Page = At; Selected = 0;
	Turn(0);
	UGameplayStatics::SetGamePaused(&Trip, true);
}

int32 FTripPages::Many() const
{
	const FTripBook& Book = FTripBook::Get();
	switch (Page)
	{
	case Cars: return Book.Cars().Num();
	case Drivers: return Book.Drivers().Num();
	case Weapons: return Book.Weapons().Num();
	case Shop: return Book.Shop().Num();
	case Goals: return Book.Goals().Num();
	case Records: case Count: break;
	}
	return 0;
}

int32 FTripPages::Columns() const { return Page == Goals ? 2 : Page == Shop ? 3 : Page == Weapons ? 7 : 5; }

void FTripPages::Turn(int32 Way)
{
	Page = EPage((int32(Page) + Way + int32(Count)) % int32(Count));
	Selected = 0;
	const FTripBook& Book = FTripBook::Get();
	const TArray<FTripChoice> All = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Page == Weapons ? Book.Weapons() : TArray<FTripChoice>();
	for (int32 i = 0; i < All.Num(); ++i) if (All[i].bPicked) Selected = i;
}

void FTripPages::Drive(ARoadTrip& Trip)
{
	const FTripBook& Book = FTripBook::Get();
	bOpen = false;
	const FName Gun = Book.Weapon();
	// The trip behind the garage hasn't begun and is the right one already.
	if (Trip.News.RoundSeconds <= 0.f && Trip.Setup.Car == Book.Car() && Trip.Setup.Driver == Book.Driver() && Gun == Trip.Meta.FirstGun()) { UGameplayStatics::SetGamePaused(&Trip, false); return; }
	Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());
}

bool FTripPages::Press(ARoadTrip& Trip, const FKey& Key)
{
	if (!bOpen) return false;
	const int32 N = Many(), Wide = Columns(), WasPage = Page, WasSelected = Selected;
	if (Key == EKeys::Q || Key == EKeys::Gamepad_LeftShoulder) Turn(-1);
	else if (Key == EKeys::E || Key == EKeys::Tab || Key == EKeys::Gamepad_RightShoulder) Turn(1);
	else if (Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left) Selected = N ? (Selected + N - 1) % N : 0;
	else if (Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right) Selected = N ? (Selected + 1) % N : 0;
	else if (Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up) { if (Selected >= Wide) Selected -= Wide; }
	else if (Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down) { if (Selected + Wide < N) Selected += Wide; else if (N && Selected / Wide < (N - 1) / Wide) Selected = N - 1; }
	else if (Page == Shop && (Key == EKeys::F || Key == EKeys::Gamepad_FaceButton_Left)) { if (FTripBook::Get().Refund()) Trip.Noise2D("XpPickup"); }
	else if (Key == EKeys::Enter || Key == EKeys::Gamepad_FaceButton_Bottom)
	{
		FTripBook& Book = FTripBook::Get();
		if (Page == Shop)
		{
			const TArray<FTripWare> Wares = Book.Shop();
			if (Wares.IsValidIndex(Selected) && Book.Buy(Wares[Selected].Key)) Trip.Noise2D("XpLarge");
			else Trip.Noise2D("Denied");
			Selected = FMath::Clamp(Selected, 0, FMath::Max(Many() - 1, 0));
			return true;
		}
		const TArray<FTripChoice> All = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Page == Weapons ? Book.Weapons() : TArray<FTripChoice>();
		if (All.IsValidIndex(Selected) && !All[Selected].bPicked)
		{
			// A locked car that can be paid for is bought first.
			if (Page == Cars && !All[Selected].bOpen && !Book.Buy(FName(*(TEXT("Car.") + All[Selected].Name.ToString())))) { Trip.Noise2D("Denied"); return true; }
			if (Book.Pick(Page == Cars ? "Car" : Page == Drivers ? "Driver" : "Weapon", All[Selected].Name)) Trip.Noise2D("Trick");
		}
		else Drive(Trip);
	}
	else if (Key == EKeys::SpaceBar || Key == EKeys::Gamepad_Special_Right || Key == EKeys::Gamepad_FaceButton_Top) Drive(Trip);
	else if (Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right)
	{
		bOpen = false;
		// Back to the page it came from. In front of a new trip there is none, so that's the title.
		if (Trip.News.RoundSeconds > 0.f) return true;
		Trip.bStopping = true;
		UGameplayStatics::SetGamePaused(&Trip, false);
		UGameplayStatics::OpenLevel(&Trip, TEXT("/Game/Maps/Coast"));
	}
	else return false;
	if (Page != WasPage || Selected != WasSelected) Trip.Noise2D("Click");
	return true;
}

void FTripPages::Paint(const FPainter& P, const ARoadTrip& Trip, float W, float H) const
{
	const FTripBook& Book = FTripBook::Get();
	const float Mid = W * .5f, Left = Mid - 900.f, Top = 218.f;
	P.Fill({ 0, 0 }, { W, H }, Ink.CopyWithNewOpacity(.9f));
	P.Text(TEXT("PACK FOR THE ROAD TRIP"), { Mid, 22 }, EFont::Sign, 62, Mustard, EAlign::Center, 6, 4);
	for (int32 i = 0; i < Count; ++i)
	{
		const FVector2f At(Mid + (i - Count * .5f) * 262.f + 8.f, 118.f);
		P.Plate(i == Page ? EPlate::Mustard : EPlate::Navy, At, { 246, 66 });
		P.Text(PageNames[i], At + FVector2f(123, 16), EFont::Sign, 26, i == Page ? Ink : Cream, EAlign::Center);
	}
	P.Text(P.bPad ? TEXT("LB") : TEXT("Q"), { Mid - Count * 131.f - 34.f, 134 }, EFont::Black, 30, Cream, EAlign::Center);
	P.Text(P.bPad ? TEXT("RB") : TEXT("E"), { Mid + Count * 131.f + 34.f, 134 }, EFont::Black, 30, Cream, EAlign::Center);

	P.Text(Number(Book.Money()) + TEXT(" gas money"), { Left + 1800.f, 40 }, EFont::Sign, 32, Mustard, EAlign::Right, 4);
	const int32 Wide = Columns();
	if (Page == Shop)
	{
		const TArray<FTripWare> All = Book.Shop();
		const int32 Rows = 6, First = FMath::Clamp(Selected / Wide - Rows / 2, 0, FMath::Max(0, (All.Num() + Wide - 1) / Wide - Rows));
		for (int32 i = First * Wide; i < FMath::Min(All.Num(), (First + Rows) * Wide); ++i)
		{
			const FTripWare& G = All[i];
			const FVector2f At(Left + (i % Wide) * 607.f, Top + (i / Wide - First) * 122.f), Size(586, 110);
			P.Plate(G.IsFull() ? EPlate::Teal : EPlate::Navy, At, Size);
			if (i == Selected) P.FocusRing(At, Size);
			// Cars have their picture from the garage, and everything else one of its own.
			const FString Key = G.Key.ToString(), Icon = G.Kind == "Car" ? TEXT("car-") + FLootScreen::Icon(FName(*Key.RightChop(4))) : TEXT("shop-") + FLootScreen::Icon(G.Kind == "Tuning" ? FName("Tuning") : G.Key);
			const float In = HasPicture(Icon) ? 112.f : 24.f, Wide1 = G.Kind == "Car" ? 430.f - In : 440.f - In;
			if (In > 24.f) { if (G.Kind == "Car") P.Standing(Icon, At + FVector2f(12, 14), { 92, 82 }, FLinearColor::White); else P.Image(Icon, At + FVector2f(14, 11), { 88, 88 }); }
			P.Text(G.Title, At + FVector2f(In, 12), EFont::Sign, Fit(G.Title, EFont::Sign, 26, Wide1), Mustard);
			Block(P, G.What, At + FVector2f(In, 48), { Wide1, 56 }, EFont::Bold, 20, Cream, EAlign::Left);
			if (G.Kind != "Car") Dots(P, At + FVector2f(562.f - (G.Most - 1) * 19.f - 8.f, 30), G.Level, G.Most);
			P.Text(G.IsFull() ? FString(TEXT("Full")) : Number(G.Price), At + FVector2f(562, 56), EFont::Sign, 30, G.IsFull() ? Cream : G.bCanBuy ? Green : Foam.CopyWithNewOpacity(.55f), EAlign::Right);
		}
		Hints(P, P.bPad ? TEXT("A  Buy      X  Give all upgrades back      Y  Drive      B  Back") : TEXT("Enter  Buy      F  Give all upgrades back      Space  Drive      Esc  Back"), W, H - 72.f);
		return;
	}
	if (Page == Goals)
	{
		const TArray<FTripGoal> All = Book.Goals();
		int32 Done = 0;
		for (const FTripGoal& G : All) Done += G.bDone;
		const int32 Rows = 6, First = FMath::Clamp(Selected / Wide - Rows / 2, 0, FMath::Max(0, (All.Num() + Wide - 1) / Wide - Rows));
		for (int32 i = First * Wide; i < FMath::Min(All.Num(), (First + Rows) * Wide); ++i)
		{
			const FTripGoal& G = All[i];
			const FVector2f At(Left + (i % Wide) * 910.f, Top + (i / Wide - First) * 122.f), Size(890, 110);
			P.Plate(G.bDone ? EPlate::Teal : EPlate::Navy, At, Size);
			if (i == Selected) P.FocusRing(At, Size);
			P.Text(G.Title, At + FVector2f(26, 12), EFont::Sign, Fit(G.Title, EFont::Sign, 29, 380.f), Mustard);
			P.Text(G.Opens, At + FVector2f(864, 16), EFont::ExtraBold, Fit(G.Opens, EFont::ExtraBold, 22, 430.f), Foam, EAlign::Right);
			P.Text(G.What, At + FVector2f(26, 56), EFont::Bold, Fit(G.What, EFont::Bold, 23, G.bDone ? 760.f : 560.f), Cream);
			if (G.bDone) P.Piece(TEXT("check"), At + FVector2f(806, 50), { 44, 44 });
			else
			{
				P.Bar(At + FVector2f(620, 62), { 244, 22 }, G.Now / FMath::Max(G.Need, .001f), Mustard, 8, true);
				P.Text(FString::Printf(TEXT("%s / %s"), *Tally(G.Now, FMath::Frac(G.Need) > .01f), *Tally(G.Need, FMath::Frac(G.Need) > .01f)), At + FVector2f(742, 84), EFont::Bold, 17, Cream, EAlign::Center);
			}
		}
		P.Text(FString::Printf(TEXT("%d of %d done"), Done, All.Num()), { Mid, H - 118.f }, EFont::Sign, 30, Mustard, EAlign::Center, 4);
		Hints(P, P.bPad ? TEXT("D-pad  Browse      A  Drive      B  Back") : TEXT("Arrows  Browse      Enter  Drive      Esc  Back"), W, H - 64.f);
		return;
	}
	if (Page == Records)
	{
		const TArray<FTripRecord> All = Book.Records();
		for (int32 i = 0; i < All.Num(); ++i)
		{
			const FVector2f At(Left + (i % 2) * 910.f, Top + (i / 2) * 84.f);
			P.Plate(EPlate::Navy, At, { 890, 74 });
			P.Text(All[i].Title, At + FVector2f(28, 19), EFont::Bold, Fit(All[i].Title, EFont::Bold, 28, 500.f), Cream);
			P.Text(All[i].Value, At + FVector2f(862, 17), EFont::Sign, Fit(All[i].Value, EFont::Sign, 32, 320.f), All[i].bNew ? Green : Mustard, EAlign::Right);
		}
		Hints(P, P.bPad ? TEXT("A  Drive      B  Back") : TEXT("Enter  Drive      Esc  Back"), W, H - 64.f);
		return;
	}

	const TArray<FTripChoice> All = Page == Cars ? Book.Cars() : Page == Drivers ? Book.Drivers() : Book.Weapons();
	const float Grid = 1260.f, Space = 14.f, Tile = (Grid - Space * (Wide - 1)) / Wide, High = Page == Weapons ? 162.f : 226.f;
	const int32 Rows = FMath::FloorToInt((H - Top - 130.f) / (High + Space)), First = FMath::Clamp(Selected / Wide - Rows / 2, 0, FMath::Max(0, (All.Num() + Wide - 1) / Wide - Rows));
	const auto Face = [this](const FPainter& Q, const FTripChoice& C, FVector2f At, FVector2f Box)
	{
		const FLinearColor Tint = C.bOpen ? FLinearColor::White : FLinearColor(.16f, .18f, .2f, .8f);
		if (Page == Cars) { Q.Standing(C.Name == "Buggy" ? FString(TEXT("buggy")) : TEXT("car-") + FLootScreen::Icon(C.Name), At, Box, Tint); return; }
		const float S = FMath::Min(Box.X, Box.Y);
		const FVector2f Corner = At + (Box - FVector2f(S, S)) * .5f;
		if (C.Name.IsNone()) Q.Star(Corner + FVector2f(S, S) * .5f, S * .4f, Mustard);
		else Q.Image(Page == Drivers ? FChallenges::Icon(C.Name) : FLootScreen::Icon(C.Name), Corner, { S, S }, Tint);
	};
	for (int32 i = First * Wide; i < FMath::Min(All.Num(), (First + Rows) * Wide); ++i)
	{
		const FTripChoice& C = All[i];
		const FVector2f At(Left + (i % Wide) * (Tile + Space), Top + (i / Wide - First) * (High + Space)), Size(Tile, High);
		P.Plate(C.bPicked ? EPlate::Teal : EPlate::Navy, At, Size);
		if (i == Selected) P.FocusRing(At, Size);
		Face(P, C, At + FVector2f(16, 12), { Tile - 32, High - 62 });
		P.Text(C.Title, At + FVector2f(Tile * .5f, High - 42), EFont::ExtraBold, Fit(C.Title, EFont::ExtraBold, 22, Tile - 24), C.bOpen ? Cream : Foam.CopyWithNewOpacity(.6f), EAlign::Center);
		if (!C.bOpen) P.Image(TEXT("lock"), At + FVector2f(Tile * .5f - 36, High * .5f - 60), { 72, 72 });
		if (C.bPicked) P.Piece(TEXT("check"), At + FVector2f(Tile - 46, 8), { 38, 38 });
	}
	if (!All.IsValidIndex(Selected)) return;
	const FTripChoice& C = All[Selected];
	const FVector2f Side(Left + Grid + 24.f, Top);
	const float Room = 1800.f - Grid - 24.f, Tall = H - Top - 130.f;
	P.Plate(EPlate::Cream, Side, { Room, Tall });
	Face(P, C, Side + FVector2f(30, 28), { Room - 60, 250 });
	P.Text(C.Title, Side + FVector2f(Room * .5f, 292), EFont::Sign, Fit(C.Title, EFont::Sign, 44, Room - 60), Navy, EAlign::Center);
	Block(P, C.What, Side + FVector2f(34, 362), { Room - 68, C.bOpen ? Tall - 400.f : 150.f }, EFont::Bold, 26, Ink, EAlign::Center);
	if (!C.bOpen)
	{
		P.Text(TEXT("Locked"), Side + FVector2f(Room * .5f, 524), EFont::Sign, 30, DarkRed, EAlign::Center);
		Block(P, C.How, Side + FVector2f(34, 566), { Room - 68, 62.f }, EFont::ExtraBold, 24, Ink, EAlign::Center);
		if (Page == Cars)
		{
			const TArray<FTripWare> Wares = Book.Shop();
			const FName Key(*(TEXT("Car.") + C.Name.ToString()));
			if (const FTripWare* Ware = Wares.FindByPredicate([Key](const FTripWare& X) { return X.Key == Key; }))
				P.Text(FString::Printf(TEXT("or buy it for %s"), *Number(Ware->Price)), Side + FVector2f(Room * .5f, 628), EFont::ExtraBold, 24, Ware->bCanBuy ? Teal : DarkRed, EAlign::Center);
		}
		P.Bar(Side + FVector2f(50, Tall - 60), { Room - 100, 26 }, C.Now / FMath::Max(C.Need, .001f), Mustard, 8, true);
	}
	Hints(P, C.bPicked ? (P.bPad ? TEXT("A  Drive      D-pad  Browse      B  Back") : TEXT("Enter  Drive      Arrows  Browse      Esc  Back")) : C.bOpen ? (P.bPad ? TEXT("A  Pick      Y  Drive      B  Back") : TEXT("Enter  Pick      Space  Drive      Esc  Back")) : (P.bPad ? TEXT("Y  Drive      B  Back") : TEXT("Space  Drive      Esc  Back")), W, H - 72.f);
}
