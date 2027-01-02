// "Achievements": the page for what somebody has earned and what is still to do, with the leaderboards on its last page and a line about cloud saves below. From the title.
// Every line comes from data/trophies.csv and data/boards.csv. A new group or another mode gets its own tab by itself.
#include "MenuScreens.h"
#include "CloudSaves.h"
#include "Fingers.h"
#include "RoundGame.h"
#include "Stores.h"
#include "Trophies.h"

using namespace Sign;

namespace
{
	constexpr float Gap = 14.f, Top = 176.f, TitleSize = 27.f;
	/** How much fits. A phone's page has fewer units, so that everything is bigger there, and then it's two beside each other. */
	struct FRoom
	{
		float Wide, Bottom; int32 Across, Down;
		FRoom(float W, float H) : Wide(FMath::Min(W - 60.f, 1860.f)), Bottom(H - 84.f), Across(Wide < 1640.f ? 2 : 3), Down(FMath::Clamp(FMath::FloorToInt32((Bottom - Top + Gap) / 138.f), 2, 5)) {}
		int32 Parts(int32 Num) const { return FMath::Max(FMath::DivideAndRoundUp(Num, Across * Down), 1); }
	};
	const FLinearColor Quiet = Hex(0xFBF0D0, .72f);

	struct FGroupName { const TCHAR* Group; const TCHAR* Title; const TCHAR* Hint; };
	const FGroupName GroupNames[] = {
		{ TEXT("Start"), TEXT("First steps"), TEXT("Everybody starts somewhere. Most of us start upside down.") },
		{ TEXT("MapWins"), TEXT("Maps"), TEXT("Places to go, people to splash.") },
		{ TEXT("Skill"), TEXT("Skill"), TEXT("For when winning alone is too easy.") },
		{ TEXT("Collection"), TEXT("Collection"), TEXT("Have it all. Dust it yourself.") },
		{ TEXT("LongHaul"), TEXT("Long haul"), TEXT("These take a while. Bring snacks.") },
		{ TEXT("TowerDefense"), TEXT("Tower Defense"), TEXT("Small islands. Large problems.") },
		{ TEXT("RoadTrip"), TEXT("Survival"), TEXT("The trip is the goal. So is surviving it.") },
		{ TEXT("Races"), TEXT("Races"), TEXT("Somebody has to be first. Might as well be you.") },
		{ TEXT("All"), TEXT("Everywhere"), TEXT("It counts wherever you do it.") },
		{ TEXT("Secret"), TEXT("Secret"), TEXT("Nobody tells you how. Something silly usually helps.") },
	};

	struct FTrophyTab { FString Title, Hint; TArray<const FTrophy*> List; bool bBoards = false; };
	TArray<FTrophyTab> Tabs_()
	{
		TArray<FTrophyTab> Out;
		TArray<FName> Seen;
		for (const FTrophy& T : FTrophies::All())
		{
			// The main game by its groups, and every other mode on a tab of its own.
			const FName Id = T.Mode == "Main" ? T.Group : T.Mode;
			int32 At = Seen.Find(Id);
			if (At == INDEX_NONE)
			{
				At = Seen.Add(Id);
				FTrophyTab New;
				New.Title = Id.ToString();
				for (const FGroupName& G : GroupNames) if (Id == G.Group) { New.Title = G.Title; New.Hint = G.Hint; }
				Out.Add(MoveTemp(New));
			}
			Out[At].List.Add(&T);
		}
		FTrophyTab Boards;
		Boards.Title = TEXT("Leaderboards"); Boards.bBoards = true;
		Out.Add(MoveTemp(Boards));
		return Out;
	}
	/** One line that gets smaller instead of longer. */
	float Fitted(const FPainter& P, const FString& S, FVector2f At, float Room, EFont Face, float Px, const FLinearColor& C = Cream, EAlign Align = EAlign::Left)
	{
		const float K = FMath::Min(1.f, Room / FMath::Max(Measure(S, Font(Face, Px)).X, 1.f));
		return P.Text(S, At + FVector2f(0, Px * (1.f - K) * .7f), Face, Px * K, C, Align);
	}
}

void SMenuScreens::OpenTrophies()
{
	Sound(TEXT("ui_click"), 3);
	Open(EMenu::Trophies);
	From = EMenu::Title;
	ShowTrophies(TrophyTab);
}

void SMenuScreens::LeaveTrophies()
{
	Sound(TEXT("ui_back"), 2);
	Open(From);
	Spots.Focus("Trophies");
}

void SMenuScreens::ShowTrophies(int32 Tab, int32 Part)
{
	const TArray<FTrophyTab> Tabs_All = Tabs_();
	TrophyTab = FMath::Clamp(Tab, 0, Tabs_All.Num() - 1);
	TrophyPart = Part;
	RowScroll = 0.f;
	if (Tabs_All[TrophyTab].bBoards)
	{
		if (!FTrophies::Board(BoardShown) && FTrophies::Boards().Num()) BoardShown = FTrophies::Boards()[0].Name;
		Spots.Focus(BoardShown);
		BoardAsked = NAME_None;
	}
	else Spots.Focus("Home");
}

void SMenuScreens::TurnTrophies(int32 Way)
{
	const TArray<FTrophyTab> All = Tabs_();
	Sound(TEXT("ui_click"), 3);
	const auto Parts = [&](int32 Tab) { return Fingers::Used() ? 1 : FRoom(W, H).Parts(All[Tab].List.Num()); };
	// A long list has more than one page, and the same buttons turn those.
	if (const int32 To = TrophyPart + Way; To >= 0 && To < Parts(TrophyTab)) { ShowTrophies(TrophyTab, To); return; }
	const int32 Tab = (TrophyTab + Way + All.Num()) % All.Num();
	ShowTrophies(Tab, Way < 0 ? Parts(Tab) - 1 : 0);
}

/** One achievement: its picture, its name, what to do for it and how far it is. */
void SMenuScreens::TrophyCard(FPainter& P, const FTrophy& T, FVector2f At, FVector2f Size)
{
	const FTrophies& Mine = FTrophies::Get();
	const float Width = Size.X, High = Size.Y;
	const bool bHas = Mine.Has(T.Name), bSecret = T.bHidden && !bHas;
	const FPainter Q = P.Group(At, Size);
	Q.Plate(bHas ? EPlate::Teal : EPlate::Navy, { 0, 0 }, { Width, High });
	const float Face = FMath::Min(High - 34.f, 118.f), X = Face + 42.f, Room = Width - X - 22.f;
	const FVector2f Mid(20.f + Face * .5f, High * .5f);
	Q.Circle(Mid, Face * .5f, bHas ? Mustard : Empty, 5.f, bHas ? Cream : Ink);
	const FVector2f Pic(Face * .74f, Face * .74f);
	if (bSecret) Q.Text(TEXT("?"), Mid - FVector2f(0, Face * .42f), EFont::Sign, Face * .6f, Quiet, EAlign::Center);
	// Not yet: the same picture as a shadow of itself.
	else Q.Standing(T.Icon, Mid - Pic * .5f, Pic, bHas ? FLinearColor::White : FLinearColor(.30f, .34f, .40f, .9f));
	const FString Progress = bHas ? FString() : Mine.Progress(T);
	const FString What = bSecret ? FString(TEXT("A secret")) : T.What;
	const int32 Rows = FMath::Min(LineCount(What, Room, Font(EFont::Bold, 24)), 2);
	// On a phone a long name takes two lines, because smaller letters couldn't be read there.
	const FString Title = bSecret ? FString(TEXT("???")) : T.Title;
	const bool bTwo = Fingers::Used() && Measure(Title, Font(EFont::Sign, 25)).X > Room;
	const float Head = bTwo ? 66.f : 40.f;
	const float Tall = Head + Rows * 29.f + (Progress.IsEmpty() ? 0.f : 32.f);
	float Y = FMath::Max((High - Tall) * .5f - 2.f, 10.f);
	if (bTwo) Q.Wrapped(Title, { X, Y }, Room, EFont::Sign, 25, bHas ? Mustard : Cream, 1.15f);
	else Fitted(Q, Title, { X, Y }, Room, EFont::Sign, TitleSize, bHas ? Mustard : Cream);
	Y += Head;
	Q.Wrapped(What, { X, Y }, Room, EFont::Bold, 24, bHas ? Cream : Quiet, 1.2f);
	Y += Rows * 29.f + 5.f;
	if (!Progress.IsEmpty())
	{
		const float Words = Q.Text(Progress, { Width - 22.f, Y - 1.f }, EFont::Black, Fingers::Used() ? 25 : 21, Mustard, EAlign::Right) + 14.f;
		Q.Bar({ X, Y + 5.f }, { FMath::Max(Room - Words, 40.f), 17 }, float(Mine.Now(T) / FMath::Max(Mine.Need(T), 1.)), Mustard);
	}
	if (bHas) Q.Piece(TEXT("check"), { Width - 46.f, 10 }, { 34, 34 });
	P.Layer = FMath::Max(P.Layer, Q.Layer);
}

/** On a phone: the tabs under each other on the left, and everything else is one long list under the finger. Nothing is smaller than 11 points. */
void SMenuScreens::PhoneTrophies(FPainter& P)
{
	const FTrophies& Mine = FTrophies::Get();
	Backdrop(P, TEXT("drive-jump"), true, .45f);
	const TArray<FTrophyTab> All = Tabs_();
	TrophyTab = FMath::Clamp(TrophyTab, 0, All.Num() - 1);
	const FTrophyTab& Here = All[TrophyTab];
	const float Side = 300.f, X0 = Side + 38.f, Wide = W - X0 - 14.f, Head = 104.f;

	// The list runs out of the picture at the top and the bottom.
	const FVector2f SignAt(X0 + Wide * .48f, 14.f), SignSize(Wide * .52f, H - 28.f);
	const float ListWide = Here.bBoards ? Wide * .48f - 16.f : Wide, StepY = Here.bBoards ? 100.f : 178.f;
	const int32 Across = Here.bBoards ? 1 : 2, Count = Here.bBoards ? FTrophies::Boards().Num() : Here.List.Num();
	const float CardW = (ListWide - (Across - 1) * Gap) / Across;
	const float Most = FMath::Max(Head + FMath::DivideAndRoundUp(Count, Across) * StepY + 92.f - H, 0.f);
	RowScroll = FMath::Clamp(RowScroll, 0.f, Most);
	const float Y0 = Head - RowScroll;
	Fitted(P, Here.bBoards ? FString(TEXT("How fast you are, and how long you last.")) : Here.Hint, { X0 + 4, Y0 - 90 }, ListWide - 8, EFont::ExtraBold, 29);
	const float Many = P.Text(FString::Printf(TEXT("%d of %d achievements"), Mine.HowMany(), FTrophies::All().Num()), { X0 + 4, Y0 - 48 }, EFont::ExtraBold, 27, Mustard, EAlign::Left, 4);
	if (!Here.bBoards) Fitted(P, FCloudSaves::Get().Says(), { X0 + Many + 40.f, Y0 - 46 }, FMath::Max(ListWide - Many - 44.f, 40.f), EFont::Bold, 25, Cream);
	for (int32 i = 0; i < Count; ++i)
	{
		const FVector2f At(X0 + i % Across * (CardW + Gap), Y0 + i / Across * StepY), Size(CardW, StepY - Gap);
		if (At.Y > H + SheetRim.Bottom || At.Y + Size.Y < -SheetRim.Top) continue;
		if (Here.bBoards) BoardLine(P, FTrophies::Boards()[i], At, Size); else TrophyCard(P, *Here.List[i], At, Size);
	}
	if (Here.bBoards) BoardSign(P, SignAt, SignSize);
	if (RowScroll < Most - 20.f) PhoneMore(P, "MoreDown", { X0 + ListWide * .5f - 110, H - 82 }, { 220, 74 }, 1, RowScroll, StepY * 2.f);

	Button(P, "Home", EPlate::Cream, { 14, 14 }, { Side, 84 }, TEXT("Back"), 30, [this] { LeaveTrophies(); }, nullptr, true);
	const float TabStep = FMath::Min((H - 112.f) / All.Num(), 98.f);
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FName Id(*FString::Printf(TEXT("TrophyTab%d"), i));
		const FVector2f At(14, 112.f + i * TabStep), Size(Side, TabStep - 8.f);
		if (On(Id)) P.FocusRing(At, Size);
		P.Plate(i == TrophyTab ? EPlate::Mustard : EPlate::Navy, At, Size);
		Fitted(P, All[i].Title, At + FVector2f(22, Size.Y * .5f - 21), Side - 44, EFont::Sign, 30, i == TrophyTab ? Ink : Cream);
		if (i != TrophyTab) Add(Id, At, Size, [this, i] { Sound(TEXT("ui_click"), 3); ShowTrophies(i); }, true);
	}
}

void SMenuScreens::Trophies(FPainter& P)
{
	if (Fingers::Used()) { PhoneTrophies(P); return; }
	const FTrophies& Mine = FTrophies::Get();
	const FKeyName BackKey = FGameSettings::Get().Hint(EAct::Back), LeftKey = FGameSettings::Get().Hint(EAct::Previous), RightKey = FGameSettings::Get().Hint(EAct::Next);
	const FRoom Fits(W, H);
	const float Wide = Fits.Wide, Bottom = Fits.Bottom, X0 = (W - Wide) * .5f;
	const int32 Across = Fits.Across, Down = Fits.Down;
	Backdrop(P, TEXT("drive-jump"), true, .45f);
	const TArray<FTrophyTab> All = Tabs_();
	TrophyTab = FMath::Clamp(TrophyTab, 0, All.Num() - 1);
	const FTrophyTab& Here = All[TrophyTab];

	if (Here.bBoards) Boards(P, X0, Bottom);
	else
	{
		P.Text(Here.Hint, { X0 + 4, 122 }, EFont::ExtraBold, 29, Cream, EAlign::Left, 4);
		const int32 Parts = Fits.Parts(Here.List.Num());
		TrophyPart = FMath::Clamp(TrophyPart, 0, Parts - 1);
		const float Width = (Wide - (Across - 1) * Gap) / Across, StepY = (Bottom - Top + Gap) / Down, High = StepY - Gap;
		for (int32 i = 0; i < Across * Down && TrophyPart * Across * Down + i < Here.List.Num(); ++i)
		{
			TrophyCard(P, *Here.List[TrophyPart * Across * Down + i], { X0 + i % Across * (Width + Gap), Top + i / Across * StepY }, { Width, High });
		}
		if (Parts > 1) Button(P, "TrophyPart", EPlate::Teal, { X0 + Wide - 240, 110 }, { 240, 56 }, FString::Printf(TEXT("Page %d of %d"), TrophyPart + 1, Parts), 23, [this, Parts] { Sound(TEXT("ui_click"), 3); TrophyPart = (TrophyPart + 1) % Parts; }, nullptr, true);
	}

	// Along the bottom: how many, and what the cloud is doing.
	const FString Many = FString::Printf(TEXT("%d of %d achievements"), Mine.HowMany(), FTrophies::All().Num());
	const float ManyWide = P.Text(Many, { X0 + 4, H - 60 }, EFont::ExtraBold, 27, Mustard, EAlign::Left, 4);
	FString Cloud = FCloudSaves::Get().Says();
	if (FStores::Get().HasCloud() || !Cloud.IsEmpty()) Fitted(P, Cloud, { X0 + Wide, H - 60 }, Wide - ManyWide - 60.f, EFont::Bold, 25, Cream, EAlign::Right);

	// The same tabs as on the other pages
	Button(P, "Home", EPlate::Cream, { X0, 30 }, { 176, 66 }, TEXT("Back"), 26, [this] { LeaveTrophies(); }, &BackKey, true, true);
	float X = X0 + 194, Words = 0;
	if (P.bPad) X += P.Key(LeftKey, { X, 42 }) + 12;
	for (const FTrophyTab& T : All) Words += Measure(T.Title, Font(EFont::Sign, 27)).X;
	const float TabRoom = X0 + Wide - X - All.Num() * 12 - (P.bPad ? 70 : 0), Small = FMath::Min(1.f, (TabRoom - All.Num() * 18.f) / FMath::Max(Words, 1.f));
	const float Edge = FMath::Clamp((TabRoom - Words * Small) / (All.Num() * 2), 9.f, 28.f);
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FName Id(*FString::Printf(TEXT("TrophyTab%d"), i));
		const float TabW = Measure(All[i].Title, Font(EFont::Sign, 27)).X * Small + Edge * 2;
		if (On(Id)) P.FocusRing({ X, 26 }, { TabW, 74 });
		P.Plate(i == TrophyTab ? EPlate::Mustard : EPlate::Navy, { X, 26 }, { TabW, 74 });
		P.Text(All[i].Title, { X + Edge, 44 + (1.f - Small) * 19.f }, EFont::Sign, 27 * Small, i == TrophyTab ? Ink : Cream);
		if (i != TrophyTab) Add(Id, { X, 26 }, { TabW, 74 }, [this, i] { Sound(TEXT("ui_click"), 3); ShowTrophies(i); }, true);
		X += TabW + 12;
	}
	if (P.bPad) P.Key(RightKey, { X, 42 });
}

void SMenuScreens::Boards(FPainter& P, float X0, float Bottom)
{
	const TArray<FBoard>& All = FTrophies::Boards();
	P.Text(TEXT("How fast you are, and how long you last."), { X0 + 4, 122 }, EFont::ExtraBold, 29, Cream, EAlign::Left, 4);

	const float Wide = FRoom(W, H).Wide, SignWide = Wide * .41f;
	const int32 Rows = FMath::Max(FMath::DivideAndRoundUp(All.Num(), 2), 6);
	const float Width = (Wide - SignWide - 26.f - Gap) * .5f, StepY = FMath::Min((Bottom - Top + Gap) / Rows, 130.f), High = StepY - Gap;
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FBoard& B = All[i];
		const FVector2f At(X0 + i / Rows * (Width + Gap), Top + i % Rows * StepY);
		BoardLine(P, B, At, { Width, High });
	}
	BoardSign(P, { X0 + Wide - SignWide, Top }, { SignWide, Bottom - Top });
}

/** One leaderboard in the list, with your own best. */
void SMenuScreens::BoardLine(FPainter& P, const FBoard& B, FVector2f At, FVector2f Size)
{
	if (On(B.Name)) BoardShown = B.Name;
	const bool bHere = BoardShown == B.Name;
	if (bHere) P.FocusRing(At, Size);
	P.Plate(bHere ? EPlate::Teal : EPlate::Navy, At, Size);
	const int32 Best = FTrophies::Get().BestScore(B.Name);
	const float Right = P.Text(Best ? B.Say(Best) : FString(TEXT("Nothing yet")), At + FVector2f(Size.X - 20, Size.Y * .5f - 17), EFont::Black, 25, Best ? Mustard : Quiet, EAlign::Right) + 16.f;
	P.Image(B.bTime ? TEXT("boost-full") : TEXT("longer-lasting"), At + FVector2f(16, Size.Y * .5f - 26), { 52, 52 });
	Fitted(P, B.Title, At + FVector2f(80, Size.Y * .5f - 18), Size.X - 100.f - Right, EFont::ExtraBold, 27);
	Add(B.Name, At, Size, [this, Name = B.Name] { Hop(); BoardShown = Name; }, true);
}

/** The leaderboard that is picked. */
void SMenuScreens::BoardSign(FPainter& P, FVector2f At, FVector2f Size)
{
	FTrophies& Mine = FTrophies::Get();
	IGameStore& Store = FStores::Get();
	const FBoard* B = FTrophies::Board(BoardShown);
	if (!B) return;
	const float SignWide = Size.X, Bottom = At.Y + Size.Y;
	P.Plate(EPlate::Rivets, At, Size);
	const FVector2f In = At + FVector2f(34, 26);
	const float Room = SignWide - 68.f;
	Fitted(P, B->Title, In, Room, EFont::Sign, 42, Mustard);
	P.Text(B->bTime ? TEXT("Fastest time") : TEXT("Most extra waves in Endless"), In + FVector2f(0, 60), EFont::Bold, 27, Cream);
	float Y = In.Y + 112.f;
	const int32 Best = Mine.BestScore(B->Name);
	P.Fill({ In.X, Y }, { Room, 66 }, NavyLight, 12);
	P.Text(TEXT("Your best"), { In.X + 20, Y + 14 }, EFont::ExtraBold, 29, Cream);
	P.Text(Best ? B->Say(Best) : FString(TEXT("Nothing yet")), { In.X + Room - 20, Y + 12 }, EFont::Black, 31, Mustard, EAlign::Right);
	Y += 88.f;
	if (!Store.IsReady())
	{
		P.Wrapped(Store.Name().IsEmpty() ? TEXT("This copy of the game has no online leaderboards. Your own records are safe here.")
			: TEXT("Nobody is signed in right now. Your records wait here, and go up as soon as somebody is."), { In.X, Y }, Room, EFont::Bold, 28, Quiet);
		return;
	}
	Button(P, "BoardFriends", EPlate::Teal, { In.X, Y }, { Room, 62 }, bBoardFriends ? TEXT("Your friends") : TEXT("The whole world"), 25, [this] { Sound(TEXT("ui_click"), 3); bBoardFriends = !bBoardFriends; BoardAsked = NAME_None; }, nullptr, true);
	Y += 84.f;

	// Somebody walking down the list mustn't ask for every one of them.
	if (BoardLooked != B->Name) { BoardLooked = B->Name; BoardLookedAt = Now; }
	if (BoardAsked != B->Name && Now - BoardLookedAt > .35 && Now > BoardAgain)
	{
		const FName Which = B->Name;
		const bool bFriends = bBoardFriends;
		const TWeakPtr<SMenuScreens> Self = StaticCastSharedRef<SMenuScreens>(AsShared());
		BoardAsked = Which; BoardState = 1; BoardRows.Reset(); // the answer may be there at once
		const bool bWent = Store.Ask(Which, B->bTime, bFriends, [Self, Which, bFriends](bool bGood, const TArray<FStoreRow>& Got)
		{
			const TSharedPtr<SMenuScreens> M = Self.Pin();
			if (!M || M->BoardAsked != Which || M->bBoardFriends != bFriends) return;
			M->BoardRows = Got; M->BoardState = bGood ? 2 : 3;
		});
		if (!bWent) { BoardAsked = NAME_None; BoardAgain = Now + 1.; } // it's busy with a score. Once more in a second
	}
	const bool bAnswered = BoardAsked == B->Name && BoardState == 2;
	if (!bAnswered) { P.Text(BoardAsked == B->Name && BoardState == 3 ? TEXT("No answer. The internet may be at the beach.") : TEXT("Asking around..."), { In.X, Y }, EFont::Bold, 28, Quiet); return; }
	if (BoardRows.IsEmpty()) { P.Text(TEXT("Nobody yet. Now would be a good time."), { In.X, Y }, EFont::Bold, 28, Quiet); return; }
	// As many as can be read. Whoever is further down takes the last line.
	const int32 Lines = FMath::Clamp(FMath::FloorToInt32((Bottom - 20.f - Y) / 36.f), 1, BoardRows.Num()), Own = BoardRows.IndexOfByPredicate([](const FStoreRow& R) { return R.bMe; });
	const float Row = FMath::Min((Bottom - 20.f - Y) / Lines, 50.f);
	for (int32 i = 0; i < Lines; ++i)
	{
		const FStoreRow& R = BoardRows[i == Lines - 1 && Own >= Lines ? Own : i];
		if (R.bMe) P.Fill({ In.X - 10, Y - 4 }, { Room + 20, Row }, Teal, 8);
		P.Text(FString::FromInt(R.Rank), { In.X + 46, Y }, EFont::Black, 27, Mustard, EAlign::Right);
		const float Right = P.Text(B->Say(R.Score), { In.X + Room, Y }, EFont::Black, 27, Cream, EAlign::Right) + 20.f;
		Fitted(P, R.Who, { In.X + 66, Y }, Room - 66.f - Right, EFont::Bold, 27);
		Y += Row;
	}
}

/** Every frame on the title: what the cloud has brought, and what only the player can decide. */
void SMenuScreens::WatchCloud()
{
	if (Page != EMenu::Title || bAsking || bCredits || bGoing) return;
	FCloudSaves& Cloud = FCloudSaves::Get();
	if (Cloud.HasNews() && Me().TakeInCloud()) { Pick = Me().Loadout(); ShowMap(Pick.Map); }
	// Esc leaves it open until the game starts the next time.
	static int32 AskedToday = 0;
	if (Cloud.Asks() <= AskedToday) return;
	AskedToday = Cloud.Asks();
	FAsk Q;
	Q.Title = TEXT("Start fresh here too?");
	Q.Text = TEXT("You started over on another device. This one still has your old save.");
	Q.Lose = TEXT("The old save on this device. A copy stays in the save folder.");
	Q.Keep = TEXT("Your achievements.");
	Q.Yes = TEXT("Start fresh"); Q.No = TEXT("Keep this one");
	Q.bEscCloses = true;
	Q.OnYes = [this] { FCloudSaves::Get().Accept(true); Me().StartFresh(); Me().TakeInCloud(); Pick = Me().Loadout(); ShowMap(Pick.Map); Open(EMenu::Title); };
	Q.OnNo = [] { FCloudSaves::Get().Accept(false); };
	Ask(MoveTemp(Q));
}
