// What lasts between games: the jobs of each island, the shells they bring, and the workshop.
#include "TideBoard.h"
#include "TideArt.h"
#include "TideCareer.h"
#include "TunePanel.h"

namespace TideClubLocal
{
	/** A scallop, the money of the islands. */
	void Shell(const Sign::FPainter& P, FVector2f C, float R)
	{
		P.Circle(C, R, Sign::Hex(0xF05F8D), FMath::Max(2.f, R * .16f), Sign::Ink);
		for (int I = -2; I <= 2; ++I)
		{
			const float A = -HALF_PI + I * .5f;
			const FVector2f Way(FMath::Cos(A), FMath::Sin(A)), From = C + FVector2f(0, R * .72f);
			for (int K = 2; K < 9; ++K) P.Circle(From + Way * (R * .19f * K), R * (.035f + .012f * K), Sign::Hex(0xFFE3D6));
		}
		P.Fill(C + FVector2f(-R * .34f, R * .56f), { R * .68f, R * .28f }, Sign::Hex(0xFFE3D6), R * .12f);
	}
	FString Words(const std::string& S) { return UTF8_TO_TCHAR(S.c_str()); }
	/** What a bench is for, and its picture. */
	FString BenchName(int B) { return B == Tide::CarBench ? FString(TEXT("Driver's car")) : B == Tide::TankBench ? FString(TEXT("Water tank")) : FString(UTF8_TO_TCHAR(Tide::Kits[B].Name)); }
	FString BenchArt(int B) { return B == Tide::CarBench ? FString(FString(UTF8_TO_TCHAR(Tide::Cast[0].Art))) : B == Tide::TankBench ? FString(TEXT("tank-3")) : TideArt::Art(B, B < Tide::Kinds ? 3 : 0); }
}

int FTideBoard::ShellsEarned() const
{
	int N = AllStars() * Tide::ShellsStar + DaysWon * Tide::ShellsDay;
	for (int I = 0; I < Tide::Maps; ++I) N += FMath::CountBits64(uint64(Medals[I])) * Tide::ShellsMedal + FMath::CountBits64(uint64(JobsDone[I])) * Tide::ShellsJob;
	return N + Gifted;
}

int FTideBoard::ShellsLeft() const { return ShellsEarned() - Tide::Spent(Shop); }

unsigned long long FTideBoard::Improved() const
{
	// The game of the day is the same for everybody, and so is an island somebody drew.
	return Day >= 0 || Island == Tide::Homemade || Benchful == 2 ? 0ull : Benchful == 1 ? Tide::Everything : Shop;
}

void FTideBoard::CheckJobs(SMenuScreens& M)
{
	if (bSetup || Day >= 0 || bHelped || bPretend || Game.Play) return;
	for (int I = 0; I < Tide::JobsEach; ++I)
	{
		if (JobsDone[Island] >> I & 1) continue;
		const Tide::Job& J = Tide::Jobs[Island][I];
		if (!Tide::Judge(J,Game).Done) continue;
		JobsDone[Island] |= 1u << I;
		NewJobs |= 1u << I;
		JobWords = UTF8_TO_TCHAR(J.Name); JobFor = 4.5f;
		Play(M,TEXT("unlock_new"),1,.8f);
		Write();
	}
}

/** The four jobs of an island. In a game with how far each one is. */
void FTideBoard::ShowJobs(SMenuScreens& M, const Sign::FPainter& P, FVector2f At, bool bLive) const
{
	using namespace Sign;
	using namespace TideArt;
	const float Wide = 560, High = 62 + Tide::JobsEach * 74;
	P.Plate(EPlate::Navy, At, { Wide, High });
	P.Text(TEXT("Jobs on this island"), At + FVector2f(24, 14), EFont::Sign, 29, Mustard);
	for (int I = 0; I < Tide::JobsEach; ++I)
	{
		const Tide::Job& J = Tide::Jobs[Island][I];
		const bool bDone = (JobsDone[Island] >> I & 1) != 0;
		const Tide::Progress Far = bLive ? Tide::Judge(J, Game) : Tide::Progress();
		const bool bGone = bLive && !bDone && (Far.Fails || bHelped || Day >= 0);
		const FVector2f A = At + FVector2f(22, 58 + I * 74);
		P.Circle(A + FVector2f(22, 30), 20, bDone ? Green : Ink, 3, bGone ? Sign::Hex(0x5B7288) : Cream);
		if (bDone) P.Piece(TEXT("check"), A + FVector2f(5, 13), { 34, 34 });
		else if (bGone) P.Text(TEXT("x"), A + FVector2f(22, 8), EFont::Black, 30, Sign::Hex(0x8FA3B5), EAlign::Center);
		const FLinearColor C = bGone ? Sign::Hex(0x8FA3B5) : Cream;
		FString Count;
		if (bLive && !bDone && !bGone && Far.Needs > 1) Count = J.What == Tide::Task::Quick ? FString::Printf(TEXT("%d:%02d left"), FMath::Max(Far.Needs - Far.Has, 0) / 60, FMath::Max(Far.Needs - Far.Has, 0) % 60) : FString::Printf(TEXT("%d / %d"), Far.Has, Far.Needs);
		Fitted(P, UTF8_TO_TCHAR(J.Name), A + FVector2f(56, 2), 300, EFont::Sign, 25, bDone ? Green : C, EAlign::Left);
		if (Count.Len()) P.Text(Count, A + FVector2f(Wide - 46, 2), EFont::Black, 25, Mustard, EAlign::Right);
		else if (!bDone && !bGone) { P.Text(FString::Printf(TEXT("%d"), Tide::ShellsJob), A + FVector2f(Wide - 78, 2), EFont::Black, 25, Mustard, EAlign::Right); TideClubLocal::Shell(P, A + FVector2f(Wide - 60, 17), 13); }
		Fitted(P, TideClubLocal::Words(Tide::Asks(J)), A + FVector2f(56, 34), Wide - 102, EFont::Bold, 22, C, EAlign::Left);
	}
}

/** In a game: the button that shows the jobs, and the good news when one is done. */
void FTideBoard::JobHud(SMenuScreens& M, Sign::FPainter& P)
{
	using namespace Sign;
	if (Day < 0 && !Game.Play && !bWheel && !bPlayful)
	{
		const int Done = FMath::CountBits64(uint64(JobsDone[Island]));
		const FVector2f At(Undone.Num() && Game.State == Tide::Phase::Ready ? 224.f : 20.f, 112);
		M.Button(P, "Jobs", bJobs ? EPlate::Mustard : EPlate::Navy, At, { 176, 58 }, FString::Printf(TEXT("Jobs  %d/%d"), Done, Tide::JobsEach), 24, [this] { bJobs = !bJobs; }, nullptr, true);
		// Before the first wave they are there without being asked, until something is in the hand.
		if (bJobs || (!Game.Wave && Tool < 0 && Selected < 0 && Game.Built() == 0 && Crew >= Tide::Kinds)) ShowJobs(M, P, { 20, 246 }, true);
	}
	if (JobFor <= 0) return;
	const float In = FMath::Min(1.f, (4.5f - JobFor) * 4), Out = FMath::Min(1.f, JobFor * 2);
	const float Wide = FMath::Max(Measure(JobWords, Font(EFont::Sign, 44)).X + 190, 480.f);
	const FPainter F = P.Faded(Out);
	const FVector2f At(M.W * .5f - Wide * .5f, 196 - 40 * (1 - In));
	F.Plate(EPlate::Teal, At, { Wide, 116 });
	F.Text(TEXT("Job done"), At + FVector2f(Wide * .5f - 40, 12), EFont::ExtraBold, 26, Cream, EAlign::Center);
	F.Text(JobWords, At + FVector2f(Wide * .5f - 40, 46), EFont::Sign, 44, Mustard, EAlign::Center);
	F.Text(FString::Printf(TEXT("+%d"), Tide::ShellsJob), At + FVector2f(Wide - 92, 36), EFont::Black, 36, Cream, EAlign::Center);
	TideClubLocal::Shell(F, At + FVector2f(Wide - 48, 58), 21);
}

void FTideBoard::FillBag(bool bFirst)
{
	// A win brings one helper, a new win or the game of the day two, and so does nobody who gave up early: past the middle even a lost game brings one.
	const bool bWon = Game.State == Tide::Phase::Won;
	const int Many = bFirst || (bWon && Day >= 0) ? 2 : bWon || Game.Wave * 2 > Game.Last() ? 1 : 0;
	for (int I = 0; I < Many; ++I)
	{
		const int Which = int(Tide::Found(Seed, I));
		if (Bag[Which] >= Tide::MostInBag) continue;
		++Bag[Which];
		Brought.Add(Which);
	}
	if (Brought.Num()) Write();
}

void FTideBoard::UseHelper(SMenuScreens& M, int Which)
{
	const FName Id(*FString::Printf(TEXT("Helper%d"), Which));
	if (Day >= 0 || Bag[Which] <= 0 || !Game.Help(Tide::Helper(Which))) { M.Shake(Id); return; }
	--Bag[Which];
	bBag = false;
	Undone.Reset(); // or the last step back would bring what it gave, and not the helper
	FTideSound::Helps(M, Which);
	Tell(FString::Printf(TEXT("%s!  %s"), UTF8_TO_TCHAR(Tide::Bag[Which].Name), UTF8_TO_TCHAR(Tide::Bag[Which].Line)));
	Write(); Keep();
}

void FTideBoard::OpenBag(SMenuScreens& M, bool bOpen)
{
	if (bOpen && (Day >= 0 || Game.Play || Game.More.bNoBag || bWheel || bPlayful || (!InBag() && !Game.Helped))) return;
	bBag = bOpen; bJobs = false;
	if (bOpen) { Selected = Tool = -1; bMerge = false; M.Spots.Focus("Helper0"); }
}

/** In a game: the button that opens the beach bag, and the six helpers in it. */
void FTideBoard::BagHud(SMenuScreens& M, Sign::FPainter& P)
{
	using namespace Sign;
	using namespace TideArt;
	if (Day >= 0 || Game.Play || Game.More.bNoBag || bWheel || bPlayful || (!InBag() && !Game.Helped)) { bBag = false; return; }
	const FVector2f At(Undone.Num() && Game.State == Tide::Phase::Ready ? 408.f : 204.f, 112);
	const int Left = Tide::MostHelp - Game.Helped;
	static const FKeyName BagKey{ TEXT("V"), TEXT("D-pad") };
	M.Button(P, "Bag", bBag ? EPlate::Mustard : Left > 0 ? EPlate::Navy : EPlate::Off, At, { 196, 58 }, FString::Printf(TEXT("Bag  %d"), InBag()), 24, [this, &M] { OpenBag(M, !bBag); }, bTouch ? nullptr : &BagKey, true);
	if (!bBag) return;
	if (bJobs) { bBag = false; return; }
	const FVector2f Box(20, 246), Tile(262, 196);
	P.Plate(EPlate::Navy, Box, { 3 * Tile.X + 40, 2 * Tile.Y + 92 });
	P.Text(TEXT("Beach bag"), Box + FVector2f(24, 14), EFont::Sign, 29, Mustard);
	P.Text(Left > 0 ? FString::Printf(TEXT("%d more in this game"), Left) : FString(TEXT("No more in this game")), Box + FVector2f(3 * Tile.X + 14, 18), EFont::ExtraBold, 25, Cream, EAlign::Right);
	for (int I = 0; I < Tide::Helpers; ++I)
	{
		const Tide::HelperInfo& H = Tide::Bag[I];
		const FVector2f A = Box + FVector2f(20 + I % 3 * Tile.X, 64 + I / 3 * Tile.Y), Size(Tile.X - 10, Tile.Y - 10);
		const FName Id(*FString::Printf(TEXT("Helper%d"), I));
		const bool bCan = Bag[I] > 0 && Game.CanHelp(Tide::Helper(I));
		if (M.On(Id)) P.FocusRing(A, Size);
		P.Plate(bCan ? EPlate::Mustard : EPlate::Off, A, Size);
		const FLinearColor C = bCan ? Ink : Cream;
		P.Image(UTF8_TO_TCHAR(H.Art), A + FVector2f(14, 12), { 72, 72 }, bCan ? FLinearColor::White : FLinearColor(.5f, .5f, .6f));
		Fitted(P, UTF8_TO_TCHAR(H.Name), A + FVector2f(96, 16), Size.X - 108, EFont::Sign, 26, C, EAlign::Left);
		P.Text(FString::Printf(TEXT("x%d"), Bag[I]), A + FVector2f(96, 48), EFont::Black, 28, C);
		const FString Line = Tide::Helper(I) == Tide::Helper::Picnic ? FString::Printf(TEXT("+%d XP, right now."), Game.Lunch()) : FString(UTF8_TO_TCHAR(H.Line));
		P.Wrapped(Line, A + FVector2f(16, 92), Size.X - 30, EFont::Bold, 22, C, 1.05f);
		M.Add(Id, A, Size, [this, &M, I] { UseHelper(M, I); }, true);
	}
}

void FTideBoard::StartFree()
{
	Day = -1;
	Begin(Island, Level);
	bPlayful = bPretend = true;
	Game.Endless = true;
	Tell(TEXT("Try what you like. Nothing counts here"));
}

/** In free play, where the jobs are otherwise: the next wave, and ten of any surfer. */
void FTideBoard::FreeHud(SMenuScreens& M, Sign::FPainter& P)
{
	using namespace Sign;
	using namespace TideArt;
	if (!bPlayful || bWheel) return;
	const FVector2f Box(20, 182);
	if (Game.State == Tide::Phase::Running)
	{
		M.Button(P, "FreeStop", EPlate::Navy, Box, { 232, 58 }, TEXT("End the wave"), 24, [this] { Game.Skip(Game.Wave); bPaused = false; }, nullptr, true);
		return;
	}
	P.Plate(EPlate::Navy, Box, { 400, 236 });
	P.Text(FString::Printf(TEXT("Wave %d"), Game.Wave + 1), Box + FVector2f(200, 16), EFont::Sign, 29, Mustard, EAlign::Center);
	static const int Hops[] = { -10, -1, 1, 10 };
	for (int I = 0; I < 4; ++I)
		M.Button(P, FName(*FString::Printf(TEXT("FreeWave%d"), I)), EPlate::Cream, Box + FVector2f(16 + I * 93, 58), { 88, 56 }, FString::Printf(TEXT("%+d"), Hops[I]), 25, [this, I] { Game.Skip(FMath::Clamp(Game.Wave + 1 + Hops[I], 1, 99)); }, nullptr, true);
	M.Button(P, "FreeLess", EPlate::Cream, Box + FVector2f(16, 140), { 66, 76 }, TEXT("<"), 40, [this] { Guinea = (Guinea + Tide::Riders - 1) % Tide::Riders; }, nullptr, true);
	P.Image(RiderArt(Guinea), Box + FVector2f(86, 140), { 76, 76 });
	M.Button(P, "FreeMore", EPlate::Cream, Box + FVector2f(166, 140), { 66, 76 }, TEXT(">"), 40, [this] { Guinea = (Guinea + 1) % Tide::Riders; }, nullptr, true);
	M.Button(P, "FreeSend", EPlate::Mustard, Box + FVector2f(240, 140), { 146, 76 }, Tide::Visitors[Guinea].Is(Tide::Chief) ? TEXT("Send one") : TEXT("Send ten"), 24, [this] { Game.Only(Guinea, Tide::Visitors[Guinea].Is(Tide::Chief) ? 1 : 10); bPaused = false; }, nullptr, true);
}

/** The workshop: a bench for every tower, one for the car and one for the tank, three steps each. */
void FTideBoard::ShowShop(SMenuScreens& M, Sign::FPainter& P, float X)
{
	using namespace Sign;
	using namespace TideArt;
	const int Left = ShellsLeft();
	P.Text(TEXT("Workshop"), { X + 960, 24 }, EFont::Sign, 72, Mustard, EAlign::Center, 6, 5);
	P.Text(TEXT("Stays in every usual game. Stars, jobs, medals and daily wins bring shells."), { X + 960, 122 }, EFont::ExtraBold, 31, Cream, EAlign::Center, 4);
	P.Plate(EPlate::Navy, { X + 1640, 28 }, { 250, 71 });
	TideClubLocal::Shell(P, { X + 1690, 63 }, 21);
	P.Text(FString::FromInt(Left), { X + 1728, 38 }, EFont::Black, 42, Mustard);
	constexpr int Across = 6;
	int Shown = Bench;
	for (int B = 0; B < Tide::Benches; ++B)
	{
		const int Has = Tide::Bought(Shop, B);
		const bool bFull = Has >= Tide::BenchSteps, bCan = !bFull && Left >= Tide::BenchCost[Has];
		const FVector2f At(X + 60 + (B % Across) * 302, 184 + (B / Across) * 208), Size(290, 196);
		const FName Id(*FString::Printf(TEXT("Bench%d"), B));
		if (M.On(Id)) { P.FocusRing(At, Size); Shown = Bench = B; }
		P.Plate(bFull ? EPlate::Teal : bCan ? EPlate::Navy : EPlate::Off, At, Size);
		P.Standing(TideClubLocal::BenchArt(B), At + FVector2f(10, 44), { 124, 140 });
		Fitted(P, TideClubLocal::BenchName(B), At + FVector2f(145, 12), 262, EFont::Sign, 27, bFull ? Cream : Mustard);
		for (int I = 0; I < Tide::BenchSteps; ++I)
		{
			const FVector2f C = At + FVector2f(164 + I * 44, 82);
			P.Circle(C, 15, I < Has ? Mustard : Ink, 3, I < Has ? Ink : Sign::Hex(0x5B7288));
			if (I < Has) P.Star(C, 9, Cream);
		}
		if (bFull) P.Text(TEXT("Finished"), At + FVector2f(208, 128), EFont::ExtraBold, 25, Cream, EAlign::Center);
		else
		{
			P.Fill(At + FVector2f(150, 120), { 120, 46 }, bCan ? Mustard : Ink, 10);
			P.Text(FString::FromInt(Tide::BenchCost[Has]), At + FVector2f(196, 124), EFont::Black, 32, bCan ? Ink : Cream, EAlign::Center);
			TideClubLocal::Shell(P, At + FVector2f(238, 143), 15);
		}
		M.Add(Id, At, Size, [this, &M, B, Id]
		{
			const int Had = Tide::Bought(Shop, B);
			if (Had >= Tide::BenchSteps || ShellsLeft() < Tide::BenchCost[Had]) { M.Shake(Id); return; }
			Shop = Tide::With(Shop, B, Had + 1);
			Play(M, TEXT("tower_upgrade"), 3, .7f);
			Write();
		}, true);
	}
	// The seventeen benches leave one place free, and the last row holds what the chosen one does.
	const FVector2f At(X + 60, 814), Size(1400, 216);
	P.Plate(EPlate::Navy, At, Size);
	P.Standing(TideClubLocal::BenchArt(Shown), At + FVector2f(20, 18), { 180, 180 });
	P.Text(TideClubLocal::BenchName(Shown), At + FVector2f(226, 18), EFont::Sign, 38, Mustard);
	const int Has = Tide::Bought(Shop, Shown);
	for (int I = 0; I < Tide::BenchSteps; ++I)
	{
		const FVector2f A = At + FVector2f(226, 76 + I * 43);
		P.Circle(A + FVector2f(14, 16), 13, I < Has ? Mustard : Ink, 3, I < Has ? Ink : Sign::Hex(0x5B7288));
		if (I < Has) P.Star(A + FVector2f(14, 16), 8, Cream);
		P.Text(UTF8_TO_TCHAR(Tide::Gives(Tide::Bench[Shown][I])), A + FVector2f(44, -2), EFont::Bold, 28, I < Has ? Mustard : I == Has ? Cream : Sign::Hex(0x8FA3B5));
	}
	M.Button(P, "ShopReset", Shop ? EPlate::Cream : EPlate::Off, { X + 1490, 860 }, { 370, 90 }, TEXT("Take it all back"), 29, [this, &M]
	{
		if (!Shop) { M.Shake("ShopReset"); return; }
		Shop = 0; M.Sound(TEXT("ui_click"), 3); Write();
	}, nullptr, true);
	P.Text(TEXT("You get every shell back"), { X + 1675, 966 }, EFont::Bold, 24, Cream, EAlign::Center);
	M.Button(P, "Back", EPlate::Cream, { X + 33, 28 }, { 200, 71 }, TEXT("Back"), 30, [this, &M] { Back(M); }, nullptr, true);
}

/** The last page: what this game brought, and the way to spend it. */
void FTideBoard::EndShells(SMenuScreens& M, Sign::FPainter& P, float X)
{
	using namespace Sign;
	const int New = ShellsEarned() - ShellsBefore, Left = ShellsLeft();
	if (New > 0)
	{
		P.Plate(EPlate::Teal, { X + 1350, 76 }, { 190, 84 });
		P.Text(FString::Printf(TEXT("+%d"), New), { X + 1434, 89 }, EFont::Black, 46, Cream, EAlign::Right);
		TideClubLocal::Shell(P, { X + 1478, 118 }, 24);
	}
	for (int I = 0; I < Brought.Num(); ++I)
	{
		// What came into the bag, beside the page.
		const Tide::HelperInfo& H = Tide::Bag[Brought[I]];
		const FVector2f A(X + 1500, 300 + I * 190.f);
		P.Plate(EPlate::Navy, A, { 300, 170 });
		P.Text(TEXT("In your bag"), A + FVector2f(150, 12), EFont::ExtraBold, 23, Cream, EAlign::Center);
		P.Image(UTF8_TO_TCHAR(H.Art), A + FVector2f(106, 38), { 88, 88 });
		TideArt::Fitted(P, UTF8_TO_TCHAR(H.Name), A + FVector2f(150, 126), 270, EFont::Sign, 27, Mustard, EAlign::Center);
	}
	FString Done;
	for (int I = 0; I < Tide::JobsEach; ++I) if (NewJobs >> I & 1) Done += (Done.IsEmpty() ? TEXT("Jobs done:  ") : TEXT(",  ")) + FString(UTF8_TO_TCHAR(Tide::Jobs[Island][I].Name));
	if (Done.Len()) P.Text(Done, { X + 960, 852 }, EFont::ExtraBold, 31, Mustard, EAlign::Center, 5);
	bool bCan = false;
	for (int B = 0; B < Tide::Benches; ++B) bCan |= Tide::Bought(Shop, B) < Tide::BenchSteps && Left >= Tide::BenchCost[Tide::Bought(Shop, B)];
	if (!bCan) return;
	M.Button(P, "ToShop", EPlate::Cream, { X + 740, 906 }, { 440, 80 }, FString::Printf(TEXT("Workshop   %d      "), Left), 31, [this, &M] { bSetup = true; View = EView::Workshop; M.Sound(TEXT("ui_click"), 3); M.Spots.Focus("Bench0"); }, nullptr, true);
	TideClubLocal::Shell(P, { X + 1120, 944 }, 18);
}

/** On the island page: how many shells wait to be spent. */
void FTideBoard::ShopDoor(SMenuScreens& M, Sign::FPainter& P, float X)
{
	const int Left = ShellsLeft();
	bool bCan = false;
	for (int B = 0; B < Tide::Benches; ++B) bCan |= Tide::Bought(Shop, B) < Tide::BenchSteps && Left >= Tide::BenchCost[Tide::Bought(Shop, B)];
	M.Button(P, "Workshop", bCan ? Sign::EPlate::Mustard : Sign::EPlate::Navy, { X + 1318, 28 }, { 276, 71 }, FString::Printf(TEXT("Workshop  %d      "), Left), 27, [this, &M] { View = EView::Workshop; M.Sound(TEXT("ui_click"), 3); M.Spots.Focus("Bench0"); }, nullptr, true);
	TideClubLocal::Shell(P, { X + 1561, 62 }, 15);
}

void FTideBoard::ClubTuning(FTunePage& P)
{
	P.Choice(TEXT("The workshop"), "TideShop", [] { return TArray<FString>{ TEXT("What I bought"), TEXT("Everything"), TEXT("Nothing") }; }, [] { return Benchful; }, [](int32 V) { Benchful = V; });
	P.Action(TEXT("20 more shells"), [] { if (auto* B = Live) { B->Gifted += 20; B->Write(); } });
	P.Action(TEXT("Fill the beach bag"), [] { if (auto* B = Live) { for (int& Has : B->Bag) Has = Tide::MostInBag; B->Game.Helped = 0; B->Write(); } });
	P.Action(TEXT("All jobs here are open again"), [] { if (auto* B = Live) { B->JobsDone[B->Island] = 0; B->Write(); } });
}
