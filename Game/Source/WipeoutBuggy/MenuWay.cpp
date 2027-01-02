// The page "Where to?": every way to play as a postcard on a rope, and the sign on the title that leads there.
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

	/** What the page remembers while it's open. */
	struct FState
	{
		double Opened = -1;
		MenuKit::FScene Scene;
		TMap<FName, MenuKit::FSpring> Springs;
		TMap<FName, FString> Status, Waits;
		MenuKit::FSpring Plank;
		FName Chosen;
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
		P.Switch(TEXT("The postcards sway on their rope"), "WaySway", [] { return bSway; }, [](bool b) { bSway = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How fast signs and cards arrive, here and on the pages of both modes"), TEXT("x"), "MenuPace", .1, .1, 3, 1, [] { return MenuKit::Pace; }, [](double V) { MenuKit::Pace = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("Let the postcards drop in again"), [] { State().Opened = -1; }, [] { return FString::Printf(TEXT("%d ways to play"), FMenuWay::Doors().Num()); });
	});

	// The usual maps are a way to play like the others.
	static FMenuWay::FMake Maps({ "Maps", 0, TEXT("Save the Tank"), TEXT("Drive, build towers and beat every wave before the tank bursts."), TEXT("late"), TEXT("To the maps"), nullptr,
		nullptr, nullptr, [](SMenuScreens& M) { M.Open(EMenu::Map); return true; } });
}

FMenuWay::FMake::FMake(FMenuDoor Door) { MenuWayLocal::All().Add(MoveTemp(Door)); }

/** A mode of data/modes.csv has its words there. */
static const FString& TitleOf(const FMenuDoor& D) { const FModeInfo* M = D.Title.IsEmpty() ? FGameModes::Find(D.Name) : nullptr; return M ? M->Title : D.Title; }
static const FString& LineOf(const FMenuDoor& D) { const FModeInfo* M = D.Line.IsEmpty() ? FGameModes::Find(D.Name) : nullptr; return M ? M->Line : D.Line; }

FName FMenuWay::LastTaken() { return MenuWayLocal::Taken; }

TArray<const FMenuDoor*> FMenuWay::Doors()
{
	TArray<const FMenuDoor*> Out;
	for (const FMenuDoor& D : MenuWayLocal::All()) if (!D.Shown || D.Shown()) Out.Add(&D);
	Out.Sort([](const FMenuDoor& A, const FMenuDoor& B) { return A.Order < B.Order; });
	return Out;
}

FString FMenuWay::TitleLine()
{
	// Asking what waits reads files, so not in every frame.
	static double Asked = -1;
	static FString Line;
	if (Asked >= 0 && FPlatformTime::Seconds() - Asked < 2.) return Line;
	Asked = FPlatformTime::Seconds();
	Line.Reset();
	for (const FMenuDoor* D : Doors()) if (D->Waits) if (const FString W = D->Waits(); !W.IsEmpty()) return Line = TitleOf(*D) + TEXT(": ") + W;
	for (const FMenuDoor* D : Doors()) if (D->Order > 0) Line += (Line.IsEmpty() ? TEXT("") : TEXT(", ")) + TitleOf(*D);
	return Line;
}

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
	S.Scene.Paint(P, { M.W, M.H }, M.Now, true, .18f, bCalm);
	const FVector2f At = FMath::Lerp(S.From, FVector2f::ZeroVector, T), Size = FMath::Lerp(S.Was, FVector2f(M.W, M.H), T);
	P.Fill(At - FVector2f(10, 10), Size + FVector2f(20, 20), Cream, 18.f * (1.f - T));
	MenuKit::Photo(P, D->Picture, At, Size, 1.f, { .5f, .5f });
	if (Says <= 0.f) return;
	Words(P, D->Name, TitleOf(*D), M.W, M.H, Says);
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
	Words(Q, Door, TitleOf(*D), W, H, 1.f);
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

void FMenuWay::Paint(SMenuScreens& M, FPainter& P)
{
	using namespace MenuWayLocal;
	FState& S = State();
	const TArray<const FMenuDoor*> Cards = Doors();
	const int32 N = Cards.Num();
	const bool bCalm = FGameSettings::Live.bCalm || !bSway;
	if (S.Opened != M.PageAt)
	{
		S.Opened = M.PageAt; S.Leaves = NAME_None; S.Springs.Reset(); S.Plank = {}; S.Status.Reset(); S.Waits.Reset();
		for (const FMenuDoor* D : Cards) { if (D->Status) S.Status.Add(D->Name, D->Status()); if (D->Waits) S.Waits.Add(D->Name, D->Waits()); }
		S.Status.Add("Maps", FString::Printf(TEXT("%d of %d stars"), M.Me().Stars(), UProfile::MostStars()));
		if (FRoundSave::Get().Has(M.Me())) S.Waits.Add("Maps", SMenuScreens::MapTitle(FRoundSave::Get().Word(TEXT("map"))) + TEXT(", ") + FRoundSave::Get().Line());
		S.Chosen = Cards.ContainsByPredicate([](const FMenuDoor* D) { return D->Name == Taken; }) ? Taken : N > 1 ? Cards[1]->Name : N ? Cards[0]->Name : NAME_None;
		M.Spots.Focus(S.Chosen);
	}
	if (!S.Leaves.IsNone()) { OnTheWay(M, P); return; }
	const float Age = float(M.Now - M.PageAt);
	const FName Was = S.Chosen;
	for (const FMenuDoor* D : Cards) if (M.On(D->Name)) S.Chosen = D->Name;
	if (Was != S.Chosen) S.Plank = {};

	const int32 Up = Cards.IndexOfByPredicate([&S](const FMenuDoor* D) { return D->Name == S.Chosen; });
	if (Cards.IsValidIndex(Up)) S.Scene.Show(Cards[Up]->Picture, M.Now);
	S.Scene.Paint(P, { M.W, M.H }, M.Now, true, .18f, bCalm);
	MenuKit::ShadeDown(P, { 0, 0 }, { M.W, 260 }, .6f, 0.f);
	MenuKit::ShadeDown(P, { 0, M.H - 280 }, { M.W, 280 }, 0.f, .6f);

	// The rope the cards hang on. It sags a little more where the chosen one is.
	// A phone has less height, so there the rope hangs higher and the cards are shorter.
	const float RopeY = M.H < 1000.f ? 132.f : 176.f, Gap = 36.f, Wide = FMath::Min(440.f, (M.W - 130.f - Gap * (N - 1)) / FMath::Max(N, 1)), Left = (M.W - Wide * N - Gap * (N - 1)) * .5f, High = FMath::Min(622.f, (M.H - RopeY - 196.f) / 1.045f);
	const auto Sag = [&M](float X) { const float T = X / M.W; return 26.f * 4.f * T * (1.f - T); };
	TArray<FVector2f> Rope;
	for (int32 i = 0; i <= 32; ++i) { const float X = M.W * i / 32.f; Rope.Add({ X, RopeY - 14.f + Sag(X) }); }
	P.Line(Rope, Ink, 13.f);
	P.Line(Rope, Hex(0xC99B55), 7.f);

	for (int32 Pass = 0; Pass < 2; ++Pass)
		for (int32 i = 0; i < N; ++i)
		{
			if ((i == Up) != (Pass == 1)) continue; // the chosen one lies over its neighbours
			const FMenuDoor& D = *Cards[i];
			const bool bUp = i == Up;
			const float Here = bCalm ? (bUp ? 1.f : 0.f) : S.Springs.FindOrAdd(D.Name).To(bUp ? 1.f : 0.f, M.Dt, 260.f, 19.f);
			const FVector2f Size(Wide, High), At(Left + i * (Wide + Gap) + M.ShakeOf(D.Name), RopeY + Sag(Left + i * (Wide + Gap) + Wide * .5f));
			float Fall = 0.f, Angle = 0.f;
			if (!bCalm) Drop(FMath::Clamp((Age * MenuKit::Pace - .05f - .07f * i) / .75f, 0.f, 1.f), Fall, Angle);
			const float Tilt = (i % 2 ? 1.3f : -1.5f) * (1.f - Here) + (bCalm ? 0.f : .55f * FMath::Sin(float(FMath::Fmod(M.Now, 1000.)) * 1.1f + i * 1.9f));
			const FPainter Q = P.Group(At + FVector2f(0.f, Fall * 1.6f), Size, 1.f + .045f * Here, Angle + Tilt, { .5f, 0.f });
			if (bUp) Q.FocusRing({ 0, 0 }, Size);
			const float Photo = High - 224.f;
			MenuKit::Postcard(Q, Size, Photo, D.Picture, 1.04f + .1f * Here, { .5f + (bCalm ? 0.f : .35f * Here * FMath::Sin(float(FMath::Fmod(M.Now, 1000.)) * .5f)), .5f }, bUp);
			for (const float X : { 44.f, Wide - 44.f }) { Q.Fill({ X - 11.f, -30.f }, { 22, 62 }, Ink, 6); Q.Fill({ X - 7.f, -26.f }, { 14, 54 }, i % 2 ? Teal : Red, 4); Q.Fill({ X - 7.f, -6.f }, { 14, 5 }, Ink); }
			if (const FString W = S.Waits.FindRef(D.Name); !W.IsEmpty())
			{
				const float Px = FMath::Min(25.f, 25.f * (Wide - 84.f) / FMath::Max(1.f, MenuKit::TagWidth(W, false, 25.f)));
				const FPainter T = Q.Group({ 26, Photo - 78.f }, { Wide - 52.f, 92 }, 1.f, -2.f);
				T.Plate(EPlate::Teal, { 0, 0 }, { Wide - 52.f, 92 });
				T.Text(TEXT("Waits for you"), { (Wide - 52.f) * .5f, 9 }, EFont::Sign, 25, Cream, EAlign::Center);
				T.Text(W, { (Wide - 52.f) * .5f, 48 }, EFont::ExtraBold, Px, Cream, EAlign::Center);
				Q.Layer = T.Layer;
			}
			MenuKit::Fitted(Q, TitleOf(D), { Wide * .5f, Photo + 26.f }, Wide - 48.f, EFont::Sign, 42, Ink, EAlign::Center);
			Q.Wrapped(LineOf(D), { 26, Photo + 86.f }, Wide - 52.f, EFont::Bold, 27, Ink, 1.1f, EAlign::Center);
			if (const FString Far = S.Status.FindRef(D.Name); !Far.IsEmpty())
			{
				const float TW = MenuKit::TagWidth(Far, true, 25.f);
				MenuKit::Tag(Q, { (Wide - TW) * .5f, High - 24.f }, Far, EPlate::Navy, FString(), true, 25.f);
			}
			P.Layer = Q.Layer;
			const FName Id = D.Name;
			M.Add(Id, At, Size, [&M, &D, At, Size]
			{
				M.Sound(TEXT("ui_click"), 3);
				Taken = D.Name;
				if (D.Hints.Num()) { M.Sound(TEXT("title_honk"), 3, FMath::Clamp(D.Honk, 1, 3)); FState& Is = State(); Is.Leaves = D.Name; Is.LeftAt = M.Now; Is.From = At; Is.Was = Size; Is.bGone = false; ++Is.Hint; return; }
				if (!D.Go || !D.Go(M)) M.Shake(D.Name);
			}, M.H < 1000.f, .5f);
		}

	// What Enter does, on a plank that drops out below the chosen card.
	if (Cards.IsValidIndex(Up) && Age > .5f)
	{
		const FMenuDoor& D = *Cards[Up];
		const float Out = bCalm ? 1.f : S.Plank.To(1.f, M.Dt, 240.f, 17.f);
		const FKeyName Key = FGameSettings::Get().Hint(EAct::Accept);
		const float Mid = Left + Up * (Wide + Gap) + Wide * .5f, Top = RopeY + Sag(Mid) + High * 1.045f, KW = M.bPointing ? 0.f : FPainter::KeyWidth(Key, P.bPad) + 18.f, TW = Measure(D.Verb, Font(EFont::Sign, 40)).X;
		const FVector2f Size(FMath::Max(TW + KW + 84.f, 300.f), 96), At(Mid - Size.X * .5f, Top + 52.f - 90.f * (1.f - Out));
		const FPainter Q = P.Faded(FMath::Clamp(Out * 2.f, 0.f, 1.f)).Group(At, Size, 1.f, bCalm ? 0.f : .7f * FMath::Sin(float(FMath::Fmod(M.Now, 1000.)) * 1.3f), { .5f, -.5f });
		MenuKit::Ropes(Q, 46, Size.X - 46, -30, 10);
		Q.Plate(EPlate::Mustard, { 0, 0 }, Size);
		const float X = (Size.X - TW - KW) * .5f;
		Q.Text(D.Verb, { X, 20 }, EFont::Sign, 40, Ink);
		Q.Key(Key, { X + TW + 18.f, 27 });
		P.Layer = Q.Layer;
		M.Add("Way", At, Size, [&M, Id = D.Name] { M.Spots.Focus(Id); M.Spots.Act(); }, true);
	}

	MenuKit::HangingTitle(P, M.W * .5f, TEXT("Where to?"), FString(), Age, bCalm, 60.f);
	const FKeyName Back = FGameSettings::Get().Hint(EAct::Back);
	M.Button(P, "Back", EPlate::Cream, { 30, 30 }, { 270, 66 }, TEXT("Main menu"), 26, [&M] { M.Sound(TEXT("ui_back"), 2); M.Open(EMenu::Title); M.Spots.Focus("Modes"); }, &Back, true, true);
}

void FMenuWay::Preview(SMenuScreens& M, const FPainter& P)
{
	TArray<const FMenuDoor*> Cards = Doors();
	Cards.RemoveAll([](const FMenuDoor* D) { return D->Order == 0; });
	const float Right = M.W - 70.f;
	for (int32 i = 0; i < Cards.Num(); ++i)
	{
		const FVector2f Size(300, 250), At(Right - 300.f - (Cards.Num() - 1 - i) * 268.f, 92.f + (i % 2 ? 26.f : 0.f));
		const FPainter Q = P.Group(At, Size, 1.f, i % 2 ? 3.5f : -4.f);
		MenuKit::Postcard(Q, Size, 168, Cards[i]->Picture, 1.05f, { .5f, .5f }, false);
		MenuKit::Fitted(Q, TitleOf(*Cards[i]), { 150, 192 }, 252, EFont::Sign, 30, Ink, EAlign::Center);
		P.Layer = Q.Layer;
	}
	const FString Line = TitleLine();
	const float Wide = MenuKit::TagWidth(Line, false, 27.f);
	MenuKit::Tag(P, { Right - Wide, 372 }, Line, EPlate::Navy, FString(), false, 27.f);
}
