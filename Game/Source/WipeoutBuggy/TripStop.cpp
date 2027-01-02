// The pause and the end of a trip. The boards hang where a round's do (MenuResults.cpp), and the mouse, the arrows and the duck choose from them.
#include "TripPacking.h"
#include "TripTabs.h"
#include "TripScreens.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CalmScreen.h"
#include "Crowd.h"
#include "EndlessLand.h"
#include "InputCoreTypes.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "RoundScreens.h"
#include "TripBook.h"
#include "TripDares.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripVacation.h"
#include "TripGarageLook.h"

using namespace TripSigns;

namespace
{
	FString Few(int32 N, const TCHAR* One, const TCHAR* Many) { return FString::Printf(TEXT("%s %s"), *Number(N), N == 1 ? One : Many); }
}

bool FTripPages::IsStopped(const ARoadTrip& R) { return R.IsOver() || R.bAtFinish || R.bPauseTrip; }

bool FTripPages::WantsMouse(const ARoadTrip& R) const { return bOpen || IsStopped(R) || (R.Loot() && R.Loot()->IsPicking()); }

void FTripPages::Tick(ARoadTrip& Trip, double InNow)
{
	Dt = FMath::Clamp(float(InNow - Now), 0.f, .1f); Now = InNow;
	Settings.Tick(Now);
	const uint8 Is = bOpen ? 4 : Trip.IsOver() ? 3 : Trip.bAtFinish ? 2 : Trip.bPauseTrip ? 1 : 0;
	if (Is != Was)
	{
		Was = Is; PageAt = Now;
		if (Is && Is < 4) { Asked = FAsk(); Spots.Focus("First"); }
	}
	Deck.Watch(Trip, Now);
	ShowModel(Trip);
	// Behind a wreck the world goes soft, like in a round. The cards look after their own blur.
	if (Trip.Car() && !(Trip.Loot() && Trip.Loot()->IsPicking())) if (const float To = Is == 3 ? .8f * FMath::Clamp(float(Now - PageAt) / .5f, 0.f, 1.f) : 0.f; To != Soft) { Soft = To; Trip.Car()->SetBlur(Soft); }
}

void FTripPages::GoOn(ARoadTrip& Trip)
{
	Trip.bAtFinish = Trip.bPauseTrip = Trip.bSaved = false;
	if (!Trip.Journey.IsBetween() && !bOpen && !(Trip.Loot() && Trip.Loot()->IsPicking()) && !Trip.IsOver() && !Settings.IsOpen())
		UGameplayStatics::SetGamePaused(&Trip, false);
}

void FTripPages::Again(ARoadTrip& Trip)
{
	const FName Lent = FTripBook::Get().Loan.Dare; // another one may have been picked in the garage
	const bool bSame = Lent.IsNone() || Lent == TripDares::Running();
	if (bSame && TripVacation::IsStop(TripDares::Running())) { Open(Trip, Vacation); return; } // the map says what comes next
	if (bSame) TripDares::SameAgain();
	Trip.bGivesUp = true; Trip.bStopping = ARoadTrip::StartTrip(Trip.GetWorld());
}

void FTripPages::Leave(ARoadTrip& Trip)
{
	Trip.bStopping = true;
	UGameplayStatics::SetGamePaused(&Trip, false);
	UGameplayStatics::OpenLevel(&Trip, TEXT("/Game/Maps/Coast"));
}

void FTripPages::MouseMoved(ARoadTrip& Trip, FVector2f At)
{
	Mouse = At /= FMath::Max(Smaller, .1f);
	if (Settings.IsOpen()) { Settings.MouseMoved(At); return; }
	bKeys = false;
	const FName Last = Spots.Current;
	if (!Spots.Hover(At) || Last == Spots.Current) return;
	Say(&Trip, TEXT("ui_hop"), 6);
	const FString Id = Spots.Current.ToString();
	if (Id.StartsWith(TEXT("Card")))
	{
		const int32 Pick = FCString::Atoi(*Id.RightChop(4));
		if (Trip.Meta.Cards(Trip).IsValidIndex(Pick)) Trip.SelectedCard = Pick;
	}
	// In the garage the picture of whatever is under the mouse stands on the side.
	if (Id.StartsWith(TEXT("Tile"))) Selected = FCString::Atoi(*Id.RightChop(4));
}

void FTripPages::Click(ARoadTrip& Trip)
{
	if (!Spots.Hover(Mouse)) return;
	Say(&Trip, TEXT("ui_click"), 3);
	Spots.Act();
}

bool FTripPages::PressStop(ARoadTrip& Trip, const FKey& Key)
{
	// The end comes by itself. For a moment a press still belongs to the driving, as after a round.
	if (Was > 1 && Was < 4 && Now - PageAt < .95) return true;
	if (HasReveal(Trip)) { if (Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Bottom || Key == EKeys::Gamepad_FaceButton_Right) { Say(&Trip, TEXT("ui_click"), 2); EndReveal(); } return true; }
	const FVector2f Way = Key == EKeys::Up || Key == EKeys::W || Key == EKeys::Gamepad_DPad_Up ? FVector2f(0, -1) : Key == EKeys::Down || Key == EKeys::S || Key == EKeys::Gamepad_DPad_Down ? FVector2f(0, 1)
		: Key == EKeys::Left || Key == EKeys::A || Key == EKeys::Gamepad_DPad_Left ? FVector2f(-1, 0) : Key == EKeys::Right || Key == EKeys::D || Key == EKeys::Gamepad_DPad_Right ? FVector2f(1, 0) : FVector2f::ZeroVector;
	if (!Way.IsZero()) { const FName Last = Spots.Current; Spots.Step(Way); if (Last != Spots.Current) Say(&Trip, TEXT("ui_hop"), 6); return true; }
	const bool bBack = Key == EKeys::Escape || Key == EKeys::Gamepad_FaceButton_Right || Key == EKeys::RightMouseButton, bGo = Key == EKeys::Enter || Key == EKeys::SpaceBar || Key == EKeys::Gamepad_FaceButton_Bottom;
	if (Asked.Yes) { if (bBack) { Asked = FAsk(); Spots.Focus(Before); Say(&Trip, TEXT("ui_back"), 2); } else if (bGo) Spots.Act(); return true; }
	if (bGo) { if (Spots.Get()) Spots.Act(); else if (TripDares::FOver Dare; Trip.IsOver() || (!Trip.bPauseTrip && TripDares::Is(Dare))) Again(Trip); else GoOn(Trip); return true; }
	if (Trip.bPauseTrip) { if (bBack || Key == EKeys::Gamepad_Special_Right) { Say(&Trip, TEXT("ui_back"), 2); GoOn(Trip); return true; } }
	else if (bBack) { Leave(Trip); return true; }
	// As after a round, 1, 2 and 3 are the buttons that are there, from left to right.
	if (!Trip.bPauseTrip)
	{
		const FName Which = Key == EKeys::One ? FName("First") : Key == EKeys::Two || Key == EKeys::Gamepad_FaceButton_Left ? FName("Second") : Key == EKeys::Three || Key == EKeys::Gamepad_FaceButton_Top ? FName("Third") : NAME_None;
		if (!Which.IsNone()) { Spots.Focus(Which); if (Spots.Is(Which)) Spots.Act(); return true; }
	}
	if (Key == EKeys::G || Key == EKeys::Two || Key == EKeys::Gamepad_FaceButton_Left) { Open(Trip, NewOr(Routes)); return true; }
	if (!Trip.bPauseTrip && Key == EKeys::R) { Again(Trip); return true; }
	return false;
}

void FTripPages::Ask(const FString& Title, const FString& Yes, TFunction<void()> Act)
{
	Asked = { Title, Yes, MoveTemp(Act) };
	Before = Spots.Current;
	Spots.Focus("No");
}

void FTripPages::Question(const FPainter& P, const ARoadTrip& R, float W, float H)
{
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .62f));
	const FVector2f Size(920, 470), At((W - Size.X) * .5f, (H - Size.Y) * .5f);
	P.Plate(EPlate::Rivets, At, Size);
	P.Text(Asked.Title, At + FVector2f(460, 36), EFont::Sign, Fit(Asked.Title, EFont::Sign, 60, 816.f), Mustard, EAlign::Center);
	for (int32 i = 0; i < 2; ++i)
	{
		const FVector2f B = At + FVector2f(52 + i * 417, 132);
		P.Fill(B, { 399, 174 }, Ink, 12);
		P.Piece(i ? TEXT("check") : TEXT("cross"), B + FVector2f(20, 16), { 32, 32 });
		P.Text(i ? TEXT("You keep") : TEXT("You lose"), B + FVector2f(62, 12), EFont::Sign, 27);
		P.Wrapped(i ? FString::Printf(TEXT("%s gas money, your records and every challenge."), *Number(R.Meta.MoneyNow())) : FString(TEXT("This trip: your weapons, stunts and souvenirs.")), B + FVector2f(20, 60), 359, EFont::Bold, 29, Cream, 1.2f);
	}
	const FKeyName No = FGameSettings::Get().Hint(EAct::Back);
	Button(P, Spots, "No", EPlate::Mustard, At + FVector2f(52, 336), { 396, 92 }, TEXT("Keep driving"), 32, [this] { Asked = FAsk(); Spots.Focus(Before); }, &No);
	Button(P, Spots, "Yes", EPlate::Red, At + FVector2f(472, 336), { 396, 92 }, Asked.Go, 32, [this] { const TFunction<void()> Do = Asked.Yes; Asked = FAsk(); if (Do) Do(); });
}

void FTripPages::Stop(const FPainter& P, ARoadTrip& R, float W, float H)
{
	const bool bQuestion = bool(Asked.Yes);
	ARoadTrip* T = &R;
	if (HasReveal(R)) { Reveal(P, R, W, H); return; }
	if (R.IsOver()) Wrecked(P, R, W, H); else if (R.bAtFinish) Won(P, R, W, H); else Pause(P, R, W, H);
	// Where the round has it, and not before "Try again" is there.
	const FKeyName Home = FGameSettings::Get().Hint(EAct::Back);
	if (!R.bPauseTrip && Now - PageAt > .95) Button(P, Spots, "Home", EPlate::Cream, { R.IsOver() ? 30.f : W - 326.f, 28 }, { 296, 66 }, TEXT("Main menu"), 26, [this, T] { Say(T, TEXT("ui_back"), 2); Leave(*T); }, &Home, true);
	if (bQuestion) { Spots.Begin(); Question(P, R, W, H); }
}

void FTripPages::Pause(const FPainter& P, ARoadTrip& R, float W, float H)
{
	ARoadTrip* T = &R;
	const FTripMeta& Meta = R.Meta;
	const FTripBook& Book = FTripBook::Get();
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .5f));
	const FString Note = FString::Printf(TEXT("%s on the road in %s. %s waiting politely"), *Watch(R.News.RoundSeconds), *R.Land->AllZones()[R.ZoneIndex].DisplayName, *Few(R.Crowd()->Surfers.Num(), TEXT("surfer is"), TEXT("surfers are")));
	const float TW = FMath::Max(Measure(TEXT("PIT STOP!"), Font(EFont::Sign, 42)).X, Measure(Note, Font(EFont::Bold, 26)).X) + 76;
	P.Plate(EPlate::Navy, { (W - TW) * .5f, -20 }, { TW, 134 });
	P.Text(TEXT("PIT STOP!"), { W * .5f, 8 }, EFont::Sign, 42, Mustard, EAlign::Center);
	P.Text(Note, { W * .5f, 66 }, EFont::Bold, 26, Cream, EAlign::Center);

	float Y = 234;
	Y = Plank(P, Spots, "First", 58, Y, 430, TEXT("Keep driving"), [this, T] { GoOn(*T); }, EPlate::Mustard, 360);
	Y = Plank(P, Spots, "Shop", 58, Y, 430, TEXT("Garage and shop"), [this, T] { Open(*T, Shop); }, EPlate::Teal);
	Y = Plank(P, Spots, "Goals", 58, Y, 430, TEXT("Challenges"), [this, T] { Open(*T, Goals); });
	Y = Plank(P, Spots, "Settings", 58, Y, 430, TEXT("Settings"), [this, T] { Settings.Open(T->GetWorld()->GetFirstPlayerController()); });
	Y = Plank(P, Spots, "Again", 58, Y, 430, TEXT("Start over"), [this, T] { Ask(TEXT("Start a new trip?"), TEXT("Start over"), [this, T] { Again(*T); }); });
	if (FTripSave::bOn && R.News.RoundSeconds >= FTripSave::Shortest) Plank(P, Spots, "Leave", 58, Y, 430, TEXT("Save and leave"), [this, T] { Leave(*T); });
	else Plank(P, Spots, "Leave", 58, Y, 430, TEXT("Leave trip"), [this, T] { Ask(TEXT("Leave this trip?"), TEXT("Leave"), [this, T] { Leave(*T); }); });

	// Beside it: how to drive, with the player's own keys, and what this trip is made of.
	const FVector2f At(548, 186), Size(W - 582, H - 230);
	P.Plate(EPlate::Rivets, At, Size);
	P.Text(TEXT("How to drive this thing"), At + FVector2f(46, 34), EFont::Sign, 34, Mustard);
	const FGameSettings& S = FGameSettings::Get();
	struct FLine { TArray<EAct> Acts; FString What; };
	TArray<FLine, TInlineAllocator<10>> Lines = { { { EAct::Go }, TEXT("Go. Hold it in the air to flip") }, { { EAct::Left, EAct::Right }, TEXT("Steer") }, { { EAct::Brake }, TEXT("Brake and reverse") }, { { EAct::Boost }, TEXT("Boost, and ram them") },
		{ { EAct::Drift }, TEXT("Brake. With steering: drift") }, { { EAct::Trick }, R.Trick.Exists() ? FString(R.Trick.Title()) : FString(TEXT("The car's trick")) },
		{ { EAct::Item1 }, R.Meta.Special.Title.IsEmpty() ? FString(TEXT("Your special")) : R.Meta.Special.Title }, { { EAct::Camera, EAct::Watch }, TEXT("Camera. Hold: watch surfers") }, { { EAct::Reset, EAct::Behind }, TEXT("Back on track. Hold: look behind") } };
	const FKeyName Every = FCalmScreen::Key();
	if (FCalmScreen::IsOn() && *(P.bPad ? Every.Pad : Every.Key)) Lines.Add({ {}, TEXT("Hold: show every sign") });
	const float Col = (Size.X - 132) * .5f, High = 46.f;
	for (int32 i = 0; i < Lines.Num(); ++i)
	{
		const FVector2f L = At + FVector2f(46 + (i % 2) * (Col + 40), 86 + (i / 2) * High);
		float X = Lines[i].Acts.Num() ? 0.f : P.Key(Every, L + FVector2f(0, 1)) + 10;
		for (const EAct A : Lines[i].Acts) { if (P.bPad && A == EAct::Right) continue; X += P.Key(A == EAct::Item1 ? KeyFor(A) : S.Hint(A), L + FVector2f(X, 1)) + 10; }
		X = FMath::Max(X + 8, 176.f);
		P.Text(Lines[i].What, L + FVector2f(X, 3), EFont::Bold, Fit(Lines[i].What, EFont::Bold, 30, Col - X));
		for (float x = 0; x < Col; x += 9) P.Fill(L + FVector2f(x, High - 3), { 4, 4 }, Hex(0xFBF0D0, .25f), 2);
	}

	// Left what the car can do by now, right what comes next and what it has collected.
	const float Top = 330.f, RowHigh = 130.f, Wide = (Size.X - 92 - 20) * .5f;
	const auto Row = [&](int32 Side, int32 i, const TFunctionRef<void(FVector2f)> Picture, const FString& Title, const FString& Text)
	{
		const FVector2f L = At + FVector2f(46 + Side * (Wide + 20), Top + 52.f + i * (RowHigh + 12.f));
		P.Fill(L, { Wide, RowHigh }, NavyLight, 12);
		Picture(L + FVector2f(56, RowHigh * .5f));
		P.Text(Title, L + FVector2f(110, 10), EFont::Sign, Fit(Title, EFont::Sign, 25, Wide - 240.f), Mustard);
		Block(P, Text, L + FVector2f(110, 44), { Wide - 126.f, 56 }, EFont::Bold, 23, Cream, EAlign::Left);
		return L;
	};
	P.Text(TEXT("Your stunts"), At + FVector2f(46, Top), EFont::Sign, 34, Mustard);
	TripDares::FOver Dare;
	const bool bDare = TripDares::Is(Dare);
	P.Text(TEXT("This trip"), At + FVector2f(66 + Wide, Top), EFont::Sign, 34, Mustard);
	if (TripDares::Packed() > 0.f) P.Text(FString::Printf(TEXT("Luggage pays %d%% more"), FMath::RoundToInt(TripDares::Packed() * 100.f)), At + FVector2f(66 + Wide * 2.f, Top + 8), EFont::Bold, 25, Cream, EAlign::Right);
	for (int32 i = 0; i < Meta.StuntPlaces(); ++i)
	{
		if (!Meta.Stunted.IsValidIndex(i))
		{
			Row(0, i, [&](FVector2f Mid) { P.Circle(Mid, 38.f, Hex(0x14222F), 3.f, Hex(0xFBF0D0, .25f)); }, TEXT("Room for a stunt"), TEXT("Stunts come with levels and make your way of driving a weapon."));
			continue;
		}
		const FTripHas& One = Meta.Stunted[i];
		const FVector2f L = Row(0, i, [&](FVector2f Mid) { P.Circle(Mid, 41.f, Ink); P.Circle(Mid, 37.f, Orange, 3.f, Cream); Badge(P, One.Name, ETripCard::Stunt, Mid, 70.f); }, TripCards::Title(R.Arms()->Load, One.Name), TripCards::What(R.Arms()->Load, One.Name));
		Dots(P, L + FVector2f(Wide - 74.f, 26.f), One.Count, FTripMeta::StuntLevels, 8.f);
	}
	const FSurfer* Boss = R.Crowd()->Find(R.BossId);
	const float Wait = R.bWonTrip ? R.LastBoss + 70.f - R.News.RoundSeconds : R.BossTime(R.BossCount) - R.News.RoundSeconds;
	const FString BossIcon = Boss ? FString(SRoundScreens::EnemyIcon(Boss->Info->Name)) : FString(TEXT("enemy-boss"));
	if (bDare) Row(1, 0, [&](FVector2f Mid) { P.Star(Mid, 36.f, Mustard); }, Dare.Title, Dare.Line);
	else Row(1, 0, [&](FVector2f Mid) { P.Image(BossIcon, Mid - FVector2f(39, 39), { 78, 78 }); }, Boss ? Boss->Info->DisplayName + TEXT(" is here") : FString::Printf(TEXT("Next boss in %s"), *Watch(Wait)),
		R.bWonTrip ? FString(TEXT("The trip is won. From here on it only gets harder.")) : FString::Printf(TEXT("%s down so far. %d of them and %d minutes win the trip."), *Few(R.BossCount - (Boss ? 1 : 0), TEXT("boss"), TEXT("bosses")), TripSettings::BossGoal, FMath::RoundToInt(TripSettings::GoalSeconds / 60.f)));
	int32 Next = 1;
	if (FTripGoal Goal; Book.Closest(Goal))
	{
		const FVector2f L = Row(1, Next++, [&](FVector2f Mid) { P.Star(Mid, 36.f, Mustard); }, TEXT("Almost: ") + Goal.Title, Goal.What);
		P.Bar(L + FVector2f(Wide - 124.f, 16), { 104, 18 }, Goal.Now / FMath::Max(Goal.Need, .001f), Mustard, 7, true);
	}
	// Everything that was picked up on the way, as small pictures, with how many of each.
	{
		const FVector2f L = At + FVector2f(66 + Wide, Top + 52.f + Next * (RowHigh + 12.f));
		const float Tall = (3 - Next) * (RowHigh + 12.f) - 12.f;
		P.Fill(L, { Wide, Tall }, NavyLight, 12);
		TArray<const FTripHas*> Has;
		for (const TArray<FTripHas>* From : { &Meta.Rules, &Meta.Souvenirs }) for (const FTripHas& One : *From) Has.Add(&One);
		// At the start there is room to show what came along this time.
		TArray<FName> Trunk;
		if (Has.IsEmpty() && TripPacking::Packed().Num())
			for (const TArray<FName>* From : { &R.Arms()->Load.WeaponNames(), &R.Arms()->Load.EffectNames() }) for (const FName N : *From) if (TripPacking::Packed().Contains(N)) Trunk.Add(N);
		if (Trunk.Num())
		{
			P.Text(TEXT("In the trunk this time"), L + FVector2f(24, 12), EFont::Sign, 25, Mustard);
			const int32 Rows = Tall > 220.f ? 3 : 2, Each = FMath::Max((Trunk.Num() + Rows - 1) / Rows, 1);
			const float Gap = (Wide - 24.f) / Each, Px = FMath::Min(Gap - 8.f, (Tall - 56.f) / Rows - 6.f);
			for (int32 i = 0; i < Trunk.Num(); ++i) P.Image(FLootScreen::Icon(Trunk[i]), L + FVector2f(12.f + (i % Each) * Gap + (Gap - Px) * .5f, 50.f + (i / Each) * (Px + 6.f)), { Px, Px });
		}
		else if (Has.IsEmpty()) Block(P, TEXT("Souvenirs from chests and house rules from bosses show up here."), L + FVector2f(24, 28), { Wide - 48.f, RowHigh - 48.f }, EFont::Bold, 26, Cream, EAlign::Left);
		const int32 Rows = Tall > 150.f ? 2 : 1, Fits = FMath::Max(FMath::FloorToInt((Wide - 24.f) / 78.f), 1), Shows = FMath::Min(Has.Num(), Rows * Fits);
		// The first ones say what they do. Later there are too many, and by then you know them.
		const bool bFew = Has.Num() <= Rows;
		for (int32 i = 0; bFew && i < Has.Num(); ++i)
		{
			const FVector2f One = L + FVector2f(0, i * RowHigh);
			const FString Title = TripCards::Title(R.Arms()->Load, Has[i]->Name);
			Badge(P, Has[i]->Name, i < Meta.Rules.Num() ? ETripCard::Rule : ETripCard::Souvenir, One + FVector2f(56, RowHigh * .5f), 76.f);
			P.Text(Title, One + FVector2f(110, 10), EFont::Sign, Fit(Title, EFont::Sign, 25, Wide - 126.f), Mustard);
			Block(P, TripCards::What(R.Arms()->Load, Has[i]->Name), One + FVector2f(110, 44), { Wide - 126.f, 56 }, EFont::Bold, 23, Cream, EAlign::Left);
		}
		for (int32 i = 0; !bFew && i < Shows; ++i)
		{
			const FVector2f Mid = L + FVector2f(12.f + 39.f + (i % Fits) * 78.f, Rows == 1 ? RowHigh * .5f : 62.f + (i / Fits) * 110.f);
			if (i == Shows - 1 && Has.Num() > Shows) { P.Text(FString::Printf(TEXT("+%d"), Has.Num() - i), Mid - FVector2f(0, 22), EFont::Black, 34, Mustard, EAlign::Center); break; }
			Badge(P, Has[i]->Name, i < Meta.Rules.Num() ? ETripCard::Rule : ETripCard::Souvenir, Mid, 70.f);
			if (Has[i]->Count > 1) { P.Circle(Mid + FVector2f(26, 24), 16.f, Ink, 3.f, Cream); P.Text(FString::FromInt(Has[i]->Count), Mid + FVector2f(26, 8), EFont::Black, 24, Cream, EAlign::Center); }
		}
	}
}

/** The six weapons and effects the trip ended with, and which weapon did the most. */
void FTripPages::Found(const FPainter& P, const ARoadTrip& R, FVector2f At, bool bBelow) const
{
	const AArsenal* Arms = R.Arms();
	if (!Arms) return;
	FLootScreen::Slots(P, R, At.X + 544.f, At.Y + 206.f, Now);
	float Sum = 0.f, Most = 0.f; FName Best;
	for (const TPair<FName, float>& D : Arms->Dealt) if (Arms->Load.Weapon(D.Key)) { Sum += D.Value; if (D.Value > Most) { Most = D.Value; Best = D.Key; } } // rams and sets hit bosses for a share of their health, so they would drown everything else
	const FWeaponInfo* Info = Arms->Load.Weapon(Best);
	if (!Info || Most <= 0.f) return;
	const FVector2f T = bBelow ? At + FVector2f(0, 190) : At - FVector2f(344, 0), Size = bBelow ? FVector2f(516, 116) : FVector2f(332, 178);
	P.Plate(EPlate::Navy, T, Size);
	P.Image(FLootScreen::Icon(Best), T + (bBelow ? FVector2f(20, 16) : FVector2f(20, 14)), { 84, 84 });
	P.Text(TEXT("Did the most"), T + FVector2f(120, 18), EFont::Bold, 26);
	P.Text(Info->DisplayName, T + FVector2f(120, 52), EFont::Sign, Fit(Info->DisplayName, EFont::Sign, 28, Size.X - 140.f), Mustard);
	const FString Share = FString::Printf(TEXT("%d%% of your weapons' damage"), FMath::RoundToInt(Most / Sum * 100.f));
	if (!bBelow) P.Text(Share, T + FVector2f(24, 118), EFont::Bold, Fit(Share, EFont::Bold, 26, Size.X - 48.f));
}

void FTripPages::Won(const FPainter& P, ARoadTrip& R, float W, float H)
{
	ARoadTrip* Trip = &R;
	const FTripBook& Book = FTripBook::Get();
	const float T = Now - PageAt;
	float Y, An; Drop(T / .75f, Y, An);
	const FPainter S = P.Group({ W * .5f - 488, -14 + Y }, { 976, 206 }, 1, An, { .5f, -1.1f });
	S.Rope(120, 0); S.Rope(838, 0); S.Plate(EPlate::Rivets, { 0, 0 }, { 976, 206 });
	TripDares::FOver Dare;
	const bool bDare = TripDares::Is(Dare);
	FString StopHead, StopLine; if (bDare && Dare.bStop) TripVacation::Words(Dare.bMet, StopHead, StopLine);
	const FString Head = !StopHead.IsEmpty() ? StopHead : !bDare ? FString(TEXT("WHAT A ROAD TRIP!")) : Dare.bDay ? FString(TEXT("GOLD MEDAL!")) : Dare.bMet ? FString(TEXT("DARE WON!")) : FString(TEXT("TIME IS UP!"));
	S.Text(Head, { 488, 28 }, EFont::Sign, Fit(Head, EFont::Sign, 92, 880.f), Mustard, EAlign::Center);
	FString Detour, After; const bool bDetour = TripDares::Detour(Detour, After);
	const FString Running = TripDares::Running().ToString();
	const TCHAR* DayTail = Running.StartsWith(TEXT("Week@")) ? TEXT(". There is a new one every week") : Running.StartsWith(TEXT("Mix@")) ? TEXT(". Deal six more whenever you like") : TEXT(". There is a new one every day");
	const FString Line = !StopLine.IsEmpty() ? StopLine : bDetour ? Detour + TEXT(" done. ") + (After.IsEmpty() ? FString(TEXT("There is nothing harder on this route")) : After) : bDare && Dare.bDay ? Dare.Title + DayTail : bDare ? Dare.Title + TEXT(". ") + (Dare.bMet ? Dare.Line : FString(TEXT("So close. Or maybe not"))) : FString::Printf(TEXT("You made it. %s went home soaking wet"), *Few(R.BossCount, TEXT("boss"), TEXT("bosses")));
	S.Text(Line, { 488, 138 }, EFont::Bold, Fit(Line, EFont::Bold, 34, 880.f), Cream, EAlign::Center);
	P.Layer = S.Layer;

	if (const float A = EaseOut((T - .5f) / .35f); A > 0.f)
	{
		const FPainter Q = P.Faded(A); const FVector2f At(40, 232 + (1 - A) * 60);
		Q.Plate(EPlate::Navy, At, { 560, 424.f });
		FVector2f L = At + FVector2f(32, 20);
		L.Y += Dotted(Q, L, 496, TEXT("Surfers wiped out"), Number(R.News.Kills));
		L.Y += Dotted(Q, L, 496, TEXT("Your time"), Watch(R.News.RoundSeconds));
		L.Y += Dotted(Q, L, 496, TEXT("Level"), FString::FromInt(R.Rank));
		L.Y += Dotted(Q, L, 496, TEXT("Lands on a postcard"), FString::FromInt(FMath::CountBits(uint32(R.SeenZones))));
		Q.Text(TEXT("Gas money"), L + FVector2f(0, TripDares::Packed() > 0.f ? 8 : 22), EFont::Sign, 30);
		if (TripDares::Packed() > 0.f) Q.Text(FString::Printf(TEXT("%d%% more for luggage"), FMath::RoundToInt(TripDares::Packed() * 100.f)), L + FVector2f(0, 46), EFont::Bold, 23, Mustard);
		Q.Text(TEXT("+") + Number(FMath::RoundToInt(R.Meta.MoneyNow() * FMath::Clamp((T - .7f) / .9f, 0.f, 1.f))), L + FVector2f(436, 8), EFont::Black, 54, Mustard, EAlign::Right);
		Gas(Q, L + FVector2f(471, 41), 25.f);
		const FPainter F = P.Faded(A);
		Found(F, R, { W - 556, 232 + (1 - A) * 60 }, true);
		float Down = 214;
		for (const FTripGoal& G : Opened())
		{
			if (Down > 580.f) break;
			const FString Text = TripSettings::bChallenges ? G.Opens : G.Title;
			const float Px = Fit(Text, EFont::Sign, 32, W - 1330.f), SW = Measure(Text, Font(EFont::Sign, Px)).X;
			Q.Plate(EPlate::Mustard, { (W - SW) * .5f - 62, Down + (1 - A) * 30 }, { SW + 124, 76 });
			Q.Star({ (W - SW) * .5f - 26, Down + 38 + (1 - A) * 30 }, 21, Cream);
			Q.Text(Text, { (W - SW) * .5f + 14, Down + 38 - Px * .66f + (1 - A) * 30 }, EFont::Sign, Px, Ink);
			Down += 90;
		}
		P.Layer = FMath::Max(Q.Layer, F.Layer);
	}
	if (T > 1.1f)
	{
		const FKeyName KeyAgain = FGameSettings::Get().Hint(EAct::Result3);
		Button(P, Spots, "Third", EPlate::Cream, { W - 556, 560 }, { 516, 92 }, bDare && Dare.bStop ? TEXT("On with the vacation") : bDare ? TEXT("Once more") : !After.IsEmpty() ? TEXT("On to the next detour") : TEXT("Start a new trip"), 32, [this, Trip] { Again(*Trip); }, &KeyAgain);
	}
	struct FCard { EPlate Kind; const TCHAR* Shot; FString Title, What, Go; FKeyName K; TFunction<void()> Act; };
	FCard Cards[2] = {
		{ EPlate::Red, TEXT("drive-open"), TEXT("Drive on forever"), TEXT("Your win is safe. You keep everything on the car, and it gets harder until somebody stops you."), TEXT("Keep going"), FGameSettings::Get().Hint(EAct::Accept), [this, Trip] { GoOn(*Trip); } },
		{ EPlate::Teal, TEXT("buggy-side"), TEXT("Pack for the next one"), TripTabs::Came().Num() ? TripTabs::News() : FString::Printf(TEXT("%s gas money to spend on cars and upgrades."), *Number(Book.Money() + 0)), TEXT("To the garage"), FGameSettings::Get().Hint(EAct::Result2), [this, Trip] { Open(*Trip, NewOr(Shop)); } } };
	if (bDare) { Cards[0].Title = TEXT("More dares"); Cards[0].What = TEXT("Every one has a trophy for the shelf, and each makes all your trips a little easier."); Cards[0].Go = TEXT("I dare"); Cards[0].Act = [this, Trip] { Open(*Trip, Dares); }; }
	if (bDare && Dare.bDay) { Cards[0].Title = TEXT("More of these"); Cards[0].What = TEXT("The last seven days, the long one of the week, and surprise trips without end."); Cards[0].Go = TEXT("Show me"); Cards[0].Act = [this, Trip] { Open(*Trip, Daily); }; }
	if (bDare && Dare.bStop) { Cards[0].Title = TEXT("On with the vacation"); Cards[0].What = TEXT("Look at the map, pick a keepsake and choose where the road goes. The car stays just as it is now."); Cards[0].Go = TEXT("To the map"); Cards[0].Act = [this, Trip] { Open(*Trip, Vacation); }; }
	const float Cw = (W - 80 - 32) * .5f;
	for (int32 i = 0; i < 2; ++i)
	{
		const float B = EaseOut((T - .75f - i * .13f) / .35f);
		if (B <= 0.f) continue;
		const FName Id = i ? FName("Second") : FName("First");
		const FVector2f At(40 + i * (Cw + 32), H - 340 + (1 - B) * 60), Size(Cw, 300);
		const FPainter Q = P.Faded(B);
		if (Spots.Is(Id)) Q.FocusRing(At, Size);
		Q.Plate(Cards[i].Kind, At, Size);
		Q.Fill(At + FVector2f(10, 10), { 348, 280 }, Ink, 11);
		// The pictures are wider than the frame, so only their middle shows.
		static TMap<FString, TSharedPtr<FSlateBrush>> Shots;
		TSharedPtr<FSlateBrush>& Shot = Shots.FindOrAdd(Cards[i].Shot);
		if (!Shot) { Shot = MakeShared<FSlateBrush>(PictureToKeep(Cards[i].Shot)); Shot->SetUVRegion(FBox2f(FVector2f(.11f, 0), FVector2f(.89f, 1))); }
		FSlateDrawElement::MakeBox(Q.Out, ++Q.Layer, Q.Geo.ToPaintGeometry(FVector2f(340, 272), FSlateLayoutTransform(At + FVector2f(14, 14))), Shot.Get(), ESlateDrawEffect::None, FLinearColor(1, 1, 1, Q.Fade));
		Q.Text(Cards[i].Title, At + FVector2f(384, 26), EFont::Sign, Fit(Cards[i].Title, EFont::Sign, 42, Cw - 410));
		Q.Wrapped(Cards[i].What, At + FVector2f(384, 88), Cw - 410, EFont::Bold, 29);
		const float KW = Q.Key(Cards[i].K, At + FVector2f(384, 226)); Q.Text(Cards[i].Go, At + FVector2f(398 + KW, 230), EFont::ExtraBold, 28);
		P.Layer = Q.Layer;
		Spots.Add({ Id, At, Size, Cards[i].Act, false, {}, .8f });
	}
}

void FTripPages::Wrecked(const FPainter& P, ARoadTrip& R, float W, float H)
{
	ARoadTrip* Trip = &R;
	const FTripBook& Book = FTripBook::Get();
	const float T = Now - PageAt;
	P.Fill({ 0, 0 }, { W, H }, Hex(0x0E1B28, .42f * FMath::Min(T * 3.f, 1.f)));
	const float Up = EaseOut(T / .5f);
	for (int32 i = 0; i < 3; ++i) { const float A = FGameSettings::Live.bCalm ? .4f : FMath::Frac(Now / 2.4 + i / 3.); P.Circle({ 330.f + i * 170, H - 480 - A * 420 }, (70 + 25 * i) * (.4f + A * 1.3f), Hex(0x33424F, .8f * (1 - A))); }
	// On its roof, whichever car it was.
	if (const FString Mine = TripGarage::CarPicture(R.Setup.Car); Mine == TEXT("buggy")) P.Image(Mine, { 60, H - 30 - 769 + (1 - Up) * 60 }, { 900, 769 }, FLinearColor::White, 172);
	else { const FPainter Over = P.Group({ 60, H - 700 + (1 - Up) * 60 }, { 900, 640 }, 1, 172); Over.Standing(Mine, { 0, 0 }, { 900, 640 }); P.Layer = Over.Layer; }
	// What the wreck still got you, on the plates of the finish. They come one after the other.
	const TArray<FTripGoal> Got = Opened();
	const int32 New = Got.Num(), Fits = New > 5 ? 4 : New;
	for (int32 i = 0; i < FMath::Min(New, Fits + 1); ++i)
	{
		const float In = EaseOut(FMath::Clamp((T - .5f - .14f * i) / .3f, 0.f, 1.f));
		if (In <= 0.f) break;
		const FTripGoal& G = Got[FMath::Min(i, New - 1)];
		const FString Line = i == Fits ? FString::Printf(TEXT("%d more"), New - Fits) : TripSettings::bChallenges ? G.Opens : G.Title;
		const float Px = Fit(Line, EFont::Sign, 30, 600.f), SW = Measure(Line, Font(EFont::Sign, Px)).X;
		const FVector2f Spot(40.f - (1.f - In) * 260.f, 118.f + i * 78.f);
		const FPainter Q = P.Faded(In);
		Q.Plate(EPlate::Mustard, Spot, { SW + 112, 68 });
		Q.Star(Spot + FVector2f(38, 34), 19, Cream);
		Q.Text(Line, Spot + FVector2f(74, 34 - Px * .66f), EFont::Sign, Px, Ink);
		P.Layer = FMath::Max(P.Layer, Q.Layer);
	}

	float Y, An; Drop(T / .75f, Y, An);
	const FVector2f At(W - 920, 56);
	const FPainter S = P.Group(At + FVector2f(0, Y), { 860, 806 }, 1, An, { .5f, -.25f });
	S.Rope(130, 0); S.Rope(712, 0); S.Plate(EPlate::Navy, { 0, 0 }, { 860, 806 });
	for (const FVector2f& O : { FVector2f(-6, 0), FVector2f(6, 0), FVector2f(0, -6), FVector2f(0, 6), FVector2f(-4, -4), FVector2f(4, 4), FVector2f(-4, 4), FVector2f(4, -4) }) S.Text(TEXT("WIPEOUT!"), FVector2f(50, 30) + O, EFont::Sign, 108, Cream);
	S.Text(TEXT("WIPEOUT!"), { 50, 30 }, EFont::Sign, 108, Red);
	TripDares::FOver Dare; const bool bDare = TripDares::Is(Dare), bDay = bDare && Dare.bDay, bStop = bDare && Dare.bStop;
	FString StopHead, StopLine; if (bStop) TripVacation::Words(Dare.bMet, StopHead, StopLine);
	const FString Why = !StopLine.IsEmpty() ? StopLine : bDay ? FString::Printf(TEXT("You lasted %s and beat %s. "), *Watch(R.News.RoundSeconds), *Few(R.BossCount, TEXT("boss"), TEXT("bosses"))) + (Dare.Medal ? Dare.Line + TEXT("!") : FString(TEXT("No medal yet."))) : R.bWonTrip ? FString::Printf(TEXT("Your win is safe. You lasted %s."), *Watch(R.News.RoundSeconds)) : FString::Printf(TEXT("Your car got wrecked after %s in %s."), *Watch(R.News.RoundSeconds), *R.Land->AllZones()[R.ZoneIndex].DisplayName);
	float L = 168 + S.Wrapped(Why, { 50, 168 }, 764, EFont::Sign, Fit(Why, EFont::Sign, 36, 750.f)) + 14;
	L += Dotted(S, { 50, L }, 760, TEXT("Surfers wiped out"), Number(R.News.Kills) + (R.News.Kills >= R.Record ? TEXT(", your best") : TEXT("")));
	L += Dotted(S, { 50, L }, 760, TEXT("Bosses sent home"), FString::FromInt(R.BossCount));
	L += Dotted(S, { 50, L }, 760, TEXT("Level"), FString::FromInt(R.Rank));
	S.Text(TEXT("You keep"), { 50, L + 18 }, EFont::Sign, 30);
	if (TripDares::Packed() > 0.f) S.Text(FString::Printf(TEXT("%d%% more for luggage"), FMath::RoundToInt(TripDares::Packed() * 100.f)), { 210, L + 24 }, EFont::Bold, 25, Mustard);
	S.Text(TEXT("+") + Number(FMath::RoundToInt(R.Meta.MoneyNow() * FMath::Clamp((T - .7f) / .7f, 0.f, 1.f))), { 750, L + 4 }, EFont::Black, 54, Mustard, EAlign::Right); Gas(S, { 785, L + 37 }, 25.f);
	L += 84;
	// What the money is good for, or what was nearly done, so the next trip starts in your head right here.
	S.Fill({ 50, L }, { 760, 116 }, Ink, 12);
	// A page that is new in the garage is the best reason to go there.
	const int32 Came = TripTabs::Came().Num() ? TripTabs::Came()[0] : INDEX_NONE;
	const TArray<FTripWare> Wares = Book.Shop();
	const FTripWare* Can = nullptr;
	for (const FTripWare& X : Wares) if (X.bCanBuy && !X.IsFull() && (!Can || X.Price > Can->Price)) Can = &X;
	FTripGoal Goal;
	const bool bGoal = !Can && Book.Closest(Goal);
	if (Came != INDEX_NONE) S.Standing(TripTabs::Icon(Came), { 62, L + 14 }, { 96, 88 });
	else if (Can)
	{
		const FString& Icon = Can->Icon;
		if (HasPicture(Icon)) S.Standing(Icon, { 62, L + 14 }, { 96, 88 }); else Gas(S, { 110, L + 58 }, 38.f);
	}
	else S.Star({ 110, L + 58 }, 38, Mustard);
	const TCHAR* GoalSep = Goal.Title.EndsWith(TEXT("!")) || Goal.Title.EndsWith(TEXT("?")) ? TEXT(" ") : TEXT(". ");
	const FString Tip = Came != INDEX_NONE ? TripTabs::News() : Can ? FString::Printf(TEXT("You can afford this in the shop: %s."), *Can->Title) : bGoal ? TEXT("Almost: ") + Goal.Title + GoalSep + Goal.What + TEXT(".") : FString(TEXT("Ram them while you boost. It hurts them more than you."));
	Block(S, Tip, { 170, L + 22 }, { 620, 76 }, EFont::Bold, 28, Cream, EAlign::Left);
	L += 182; // room for the duck
	P.Layer = S.Layer;
	if (T < .5f) return;
	Found(P, R, { W - 576, 884 }, false);
	Button(P, Spots, "First", EPlate::Mustard, At + FVector2f(50, L), { 270, 92 }, bStop ? TEXT("To the map") : TEXT("Try again"), 29, [this, Trip] { Again(*Trip); });
	Button(P, Spots, "Second", Can || Came != INDEX_NONE ? EPlate::Teal : EPlate::Cream, At + FVector2f(340, L), { Exists(Goals) ? 230.f : 470.f, 92 }, TEXT("Garage"), 29, [this, Trip] { Open(*Trip, NewOr(Shop)); });
	if (Exists(Goals)) Button(P, Spots, "Third", EPlate::Cream, At + FVector2f(590, L), { 220, 92 }, TEXT("Challenges"), 27, [this, Trip] { Open(*Trip, Goals); });
}
