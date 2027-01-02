// Every way to play: its sign on the title, its postcard beside it, and the way from there into its level.
#include "MenuWay.h"
#include "ShaderPrep.h"
#include "Engine/World.h"
#include "GameModes.h"
#include "GameSettings.h"
#include "MenuKit.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundSave.h"
#include "TunePanel.h"

using namespace Sign;

namespace MenuWayLocal
{
	static TArray<FMenuDoor>& All() { static TArray<FMenuDoor> Doors; return Doors; }

	/** What the title remembers while it's open. */
	struct FState
	{
		double Opened = -1;
		TMap<FName, FString> Status, Waits, Today;
		/** The postcard drops in again for each one that gets chosen. Where it hangs. */
		FName Chosen;
		double ChosenAt = 0;
		FVector2f CardAt = FVector2f::ZeroVector, CardSize = FVector2f::ZeroVector;
		/** On the way to it, since when, from where on the screen, and what is said on the way. */
		FName Leaves;
		double LeftAt = 0;
		FVector2f From = FVector2f::ZeroVector, Was = FVector2f::ZeroVector;
		int32 Hint = 0;
		bool bGone = false;
	};
	static FState& State() { static FState S; return S; }
	static FName Taken;
	static bool bSway = true;

	static FTunePageMaker Page(TEXT("Ways to play"), 44, [](FTunePage& P, UTunePanel&)
	{
		P.Group = ETuneGroup::Rounds;
		P.Switch(TEXT("The postcard of a way to play sways on its rope"), "WaySway", [] { return bSway; }, [](bool b) { bSway = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How fast signs and cards arrive, here and on the pages of both modes"), TEXT("x"), "MenuPace", .1, .1, 3, 1, [] { return MenuKit::Pace; }, [](double V) { MenuKit::Pace = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("Let the postcard drop in again"), [] { State().Chosen = NAME_None; }, [] { return FString::Printf(TEXT("%d ways to play"), FMenuWay::Doors().Num()); });
	});

	// The usual game is a way to play like the others. Its sign is the big one, which MenuScreens.cpp paints.
	static FMenuWay::FMake Maps({ "Maps", 0, TEXT("late") });
}

FMenuWay::FMake::FMake(FMenuDoor Door) { MenuWayLocal::All().Add(MoveTemp(Door)); }

FName FMenuWay::LastTaken() { return MenuWayLocal::Taken; }

TArray<const FMenuDoor*> FMenuWay::Doors()
{
	TArray<const FMenuDoor*> Out;
	for (const FMenuDoor& D : MenuWayLocal::All()) if (!D.Shown || D.Shown()) Out.Add(&D);
	Out.Sort([](const FMenuDoor& A, const FMenuDoor& B) { return A.Order < B.Order; });
	return Out;
}

void FMenuWay::Forget() { MenuWayLocal::Taken = NAME_None; }
FString FMenuWay::NameOf(FName Door) { const FModeInfo* M = FGameModes::Find(Door); return M ? M->Title : Door.ToString(); }

namespace MenuWayLocal
{
	/** How long the postcard grows, and when the page really leaves. */
	static constexpr float Grows = .45f, Leaves = .95f;

	static const FMenuDoor* DoorOf(FName Name) { return All().FindByPredicate([Name](const FMenuDoor& D) { return D.Name == Name; }); }
}

/** The chosen postcard over the whole screen, with where it goes and something worth knowing. It stays there while the level loads. */
void FMenuWay::OnTheWay(SMenuScreens& M, FPainter& P)
{
	using namespace MenuWayLocal;
	FState& S = State();
	const FMenuDoor* D = DoorOf(S.Leaves);
	if (!D) return;
	const bool bCalm = FGameSettings::Live.bCalm;
	const float Age = float(M.Now - S.LeftAt), T = MenuKit::Come(Age, 0.f, MenuWayLocal::Grows, bCalm), Says = MenuKit::Come(Age, .25f, .35f, bCalm);
	P.Fill({ 0, 0 }, { M.W, M.H }, Ink.CopyWithNewOpacity(.6f * T));
	const FVector2f At = FMath::Lerp(S.From, FVector2f::ZeroVector, T), Size = FMath::Lerp(S.Was, FVector2f(M.W, M.H), T);
	P.Fill(At - FVector2f(10, 10), Size + FVector2f(20, 20), Cream, 18.f * (1.f - T));
	MenuKit::Photo(P, D->Picture, At, Size, 1.f, { .5f, .5f });
	if (Says <= 0.f) return;
	Words(P, D->Name, NameOf(D->Name), M.W, M.H, Says);
}

void FMenuWay::Words(const FPainter& P, FName Door, const FString& Title, float W, float H, float Says)
{
	const FMenuDoor* D = MenuWayLocal::DoorOf(Door);
	MenuKit::ShadeDown(P, { 0, H - 420 }, { W, 420 }, 0.f, .8f * Says);
	const FPainter Q = P.Faded(Says).Group({ 0, 60.f * (1.f - Says) }, { W, H });
	Q.Text(TEXT("Next stop"), { 72, H - 280 }, EFont::Bold, 38, Cream, EAlign::Left, 4);
	Q.Text(Title, { 72, H - 250 }, EFont::Sign, 104, Mustard, EAlign::Left, 9, 7);
	if (D && D->Hints.Num()) MenuKit::Fitted(Q, D->Hints[MenuWayLocal::State().Hint % D->Hints.Num()], { 76, H - 108 }, W - 152, EFont::ExtraBold, 36, Cream, EAlign::Left, 4);
	P.Layer = Q.Layer;
}

bool FMenuWay::Arrives(const FPainter& P, FName Door, float W, float H, float Shown)
{
	FName& Came = MenuWayLocal::State().Leaves;
	const FMenuDoor* D = Came == Door ? MenuWayLocal::DoorOf(Door) : nullptr;
	if (!D) return false;
	if (Shown <= 0.f) { Came = NAME_None; return true; }
	const FPainter Q = P.Faded(Shown);
	MenuKit::Photo(Q, D->Picture, { 0, 0 }, { W, H }, 1.f, { .5f, .5f });
	Words(Q, Door, NameOf(D->Name), W, H, 1.f);
	FShaderPrep::Paint(Q, { W * .5f, H * .5f - 60.f });
	P.Layer = Q.Layer;
	return true;
}

bool FMenuWay::Leaving() { return !MenuWayLocal::State().Leaves.IsNone(); }

void FMenuWay::Tick(SMenuScreens& M)
{
	using namespace MenuWayLocal;
	FState& S = State();
	if (S.Leaves.IsNone() || S.bGone || S.Opened != M.PageAt || M.Now - S.LeftAt < (FGameSettings::Live.bCalm ? .3f : MenuWayLocal::Leaves)) return;
	const FMenuDoor* D = DoorOf(S.Leaves);
	S.bGone = true;
	if (D && D->Go && D->Go(M)) return;
	S.Leaves = NAME_None;
	if (D) M.Shake(D->Name);
}

namespace MenuWayLocal
{
	/** Asking how far somebody is reads files, so once each time the title opens. */
	static FState& Fresh(const SMenuScreens& M, double Opened)
	{
		FState& S = State();
		if (S.Opened == Opened) return S;
		S.Opened = Opened; S.Leaves = S.Chosen = NAME_None; S.Status.Reset(); S.Waits.Reset(); S.Today.Reset();
		for (const FMenuDoor* D : FMenuWay::Doors()) { if (D->Status) S.Status.Add(D->Name, D->Status()); if (D->Waits) S.Waits.Add(D->Name, D->Waits()); if (D->Today) S.Today.Add(D->Name, D->Today()); }
		return S;
	}
}

float FMenuWay::Signs(SMenuScreens& M, FPainter& P, float X, float Y, float Wide, float Step)
{
	using namespace MenuWayLocal;
	FState& S = Fresh(M, M.PageAt);
	const float High = Step - 14.f;
	for (const FMenuDoor* D : Doors())
	{
		Sign::Picture(D->Picture); // it comes in the background while the title is up
		if (D->Order == 0) continue;
		const FName Id = D->Name;
		const FVector2f At(X, Y), Size(Wide, High);
		const bool bOn = M.On(Id) || S.Leaves == Id;
		const FPainter B = P.Group(At, Size, bOn ? 1.04f : 1.f, FMath::RoundToInt(Y / 40.f) % 2 ? .6f : -.6f);
		for (const float Rx : { 46.f, Wide - 55.f }) { B.Fill({ Rx - 2.5f, -24.f }, { 14, 26 }, Ink); B.Fill({ Rx, -24.f }, { 9, 26 }, Hex(0xC99B55)); }
		if (bOn) B.FocusRing({ 0, 0 }, Size);
		B.Plate(EPlate::Navy, { 0, 0 }, Size);
		const FVector2f Photo(112, High - 24.f);
		B.Fill({ 14, 10 }, Photo + FVector2f(4, 4), Cream, 6);
		MenuKit::Photo(B, D->Picture, { 16, 12 }, Photo, bOn ? 1.15f : 1.3f, { .5f, .5f });
		const FString Waits = S.Waits.FindRef(Id), Line = Waits.IsEmpty() ? S.Status.FindRef(Id) : Waits;
		MenuKit::Fitted(B, NameOf(Id), { 146, Line.IsEmpty() ? High * .5f - 24.f : High * .5f - 34.f }, Wide - 172.f, EFont::Sign, 34, Cream);
		if (!Line.IsEmpty()) MenuKit::Fitted(B, Line, { 147, High * .5f + 7.f }, Wide - 172.f, EFont::ExtraBold, 23, Waits.IsEmpty() ? Hex(0xC9D2D6) : Mustard);
		if (!S.Today.FindRef(Id).IsEmpty()) { B.Circle({ Wide - 12.f, 12.f }, 17, Red, 4, Ink); B.Text(TEXT("!"), { Wide - 12.f, -4.f }, EFont::Sign, 24, Cream, EAlign::Center); }
		P.Layer = B.Layer;
		FSpot Spot{ Id, At, Size, [&M, D] { Leave(M, *D); }, X > 100.f };
		Spot.DuckAt = FVector2f(-56.f, High * .5f - 19.f); Spot.DuckSize = .54f;
		if (!M.bUnder) M.Spots.Add(MoveTemp(Spot));
		Y += Step;
	}
	return Y;
}

void FMenuWay::Leave(SMenuScreens& M, const FMenuDoor& D)
{
	using namespace MenuWayLocal;
	FState& S = Fresh(M, M.PageAt);
	if (Leaving()) return;
	Taken = D.Name;
	// Without tips there is nothing to load, only another page.
	if (D.Hints.IsEmpty()) { M.Sound(TEXT("ui_click"), 3); if (!D.Go || !D.Go(M)) M.Shake(D.Name); return; }
	M.Sound(TEXT("title_honk"), 3, FMath::Clamp(D.Honk, 1, 3));
	const bool bCard = S.Chosen == D.Name && S.CardSize.X > 0.f;
	S.Leaves = D.Name; S.LeftAt = M.Now; S.bGone = false; ++S.Hint;
	S.Was = bCard ? S.CardSize : FVector2f(440, 320);
	S.From = bCard ? S.CardAt : (FVector2f(M.W, M.H) - S.Was) * .5f;
}

bool FMenuWay::Card(SMenuScreens& M, const FPainter& P)
{
	using namespace MenuWayLocal;
	FState& S = Fresh(M, M.PageAt);
	const TArray<const FMenuDoor*> All = Doors();
	const FMenuDoor* const* Up = All.FindByPredicate([&](const FMenuDoor* D) { return D->Order > 0 && M.On(D->Name); });
	if (!Up) { S.Chosen = NAME_None; return false; }
	const FMenuDoor& D = **Up;
	if (S.Chosen != D.Name) { S.Chosen = D.Name; S.ChosenAt = M.Now; }
	const bool bCalm = FGameSettings::Live.bCalm || !bSway;
	const FVector2f Size(470, 590);
	S.CardSize = Size; S.CardAt = FVector2f(M.W - 64.f - Size.X, 62.f);
	float Fall = 0.f, Angle = 0.f;
	if (!bCalm) Drop(FMath::Clamp(float(M.Now - S.ChosenAt) * MenuKit::Pace / .5f, 0.f, 1.f), Fall, Angle);
	const float Sway = bCalm ? 0.f : .6f * FMath::Sin(float(FMath::Fmod(M.Now, 1000.)) * 1.1f);
	const FPainter Q = P.Group(S.CardAt + FVector2f(0.f, Fall * 1.5f), Size, 1.f, 1.6f + Angle + Sway, { .5f, -.2f });
	for (const float X : { 52.f, Size.X - 52.f }) { Q.Fill({ X - 7.f, -420.f }, { 14, 430 }, Ink); Q.Fill({ X - 4.5f, -420.f }, { 9, 430 }, Hex(0xC99B55)); }
	const float Photo = 356.f;
	MenuKit::Postcard(Q, Size, Photo, D.Picture, 1.1f, { .5f + (bCalm ? 0.f : .35f * FMath::Sin(float(FMath::Fmod(M.Now, 1000.)) * .5f)), .5f }, false);
	for (const float X : { 52.f, Size.X - 52.f }) { Q.Fill({ X - 11.f, -26.f }, { 22, 58 }, Ink, 6); Q.Fill({ X - 7.f, -22.f }, { 14, 50 }, D.Order / 10 % 2 ? Teal : Red, 4); Q.Fill({ X - 7.f, -3.f }, { 14, 5 }, Ink); }
	MenuKit::Fitted(Q, NameOf(D.Name), { Size.X * .5f, Photo + 24.f }, Size.X - 84.f, EFont::Sign, 48, Ink, EAlign::Center);
	const FModeInfo* Mode = FGameModes::Find(D.Name);
	if (Mode) Q.Wrapped(Mode->Line, { 30, Photo + 94.f }, Size.X - 60.f, EFont::Bold, 30, Ink, 1.12f, EAlign::Center);
	// What is there for today only, on a ribbon across the lower edge.
	if (const FString Day = S.Today.FindRef(D.Name); !Day.IsEmpty())
	{
		Q.Plate(EPlate::Red, { 22, Size.Y - 62.f }, { Size.X - 44.f, 58 });
		MenuKit::Fitted(Q, TEXT("Today: ") + Day, { Size.X * .5f, Size.Y - 50.f }, Size.X - 90.f, EFont::ExtraBold, 27, Cream, EAlign::Center);
	}
	P.Layer = Q.Layer;
	return true;
}
