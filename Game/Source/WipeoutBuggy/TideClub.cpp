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
	int N = AllStars() * Tide::ShellsStar + DaysWon * Tide::ShellsDay + EventShells;
	for (int I = 0; I < Tide::Maps; ++I) N += FMath::CountBits64(uint64(Medals[I])) * Tide::ShellsMedal + FMath::CountBits64(uint64(JobsDone[I])) * Tide::ShellsJob;
	return N + Gifted;
}

int FTideBoard::ShellsLeft() const { return ShellsEarned() - Tide::Spent(Shop); }

unsigned long long FTideBoard::Improved() const
{
	// The game of the day is the same for everybody, and so is an island somebody drew.
	return Shared() || Benchful == 2 ? 0ull : Benchful == 1 ? Tide::Everything : Shop;
}

void FTideBoard::CheckJobs(SMenuScreens& M)
{
	if (bSetup || Shared() || bHelped || bPretend || Game.Play) return;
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
		const bool bGone = bLive && !bDone && (Far.Fails || bHelped || Shared());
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
	if (!Shared() && !Game.Play && !bWheel && !bPlayful)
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
	if (Shared() || Bag[Which] <= 0 || !Game.Help(Tide::Helper(Which))) { M.Shake(Id); return; }
	--Bag[Which];
	if (Game.State == Tide::Phase::Running) ++BagNow[Which];
	bBag = false;
	Undone.Reset(); // or the last step back would bring what it gave, and not the helper
	FTideSound::Helps(M, Which);
	Tell(FString::Printf(TEXT("%s!  %s"), UTF8_TO_TCHAR(Tide::Bag[Which].Name), UTF8_TO_TCHAR(Tide::Bag[Which].Line)));
	Write(); Keep();
}

void FTideBoard::BagBack() { for (int I = 0; I < Tide::Helpers; ++I) { Bag[I] = FMath::Min(Bag[I] + BagNow[I],int(Tide::MostInBag)); BagNow[I] = 0; } }

void FTideBoard::BagUsed()
{
	bool bUsed = false;
	for (int& Used : BagNow) { bUsed |= Used > 0; Used = 0; }
	if (bUsed) Write();
}

void FTideBoard::OpenBag(SMenuScreens& M, bool bOpen)
{
	if (bOpen && (Shared() || Game.Play || Game.More.bNoBag || bWheel || bPlayful || (!InBag() && !Game.Helped))) return;
	bBag = bOpen; bJobs = false;
	if (bOpen) { Selected = Tool = -1; bMerge = false; M.Spots.Focus("Helper0"); for (const Tide::HelperInfo& H : Tide::Bag) Sign::PictureStart(UTF8_TO_TCHAR(H.Art)); }
}

/** In a game: the button that opens the beach bag, and the six helpers in it. */
void FTideBoard::BagHud(SMenuScreens& M, Sign::FPainter& P)
{
	using namespace Sign;
	using namespace TideArt;
	if (Shared() || Game.Play || Game.More.bNoBag || bWheel || bPlayful || (!InBag() && !Game.Helped)) { bBag = false; return; }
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

void FTideBoard::ClubTuning(FTunePage& P)
{
	P.Choice(TEXT("The workshop"), "TideShop", [] { return TArray<FString>{ TEXT("What I bought"), TEXT("Everything"), TEXT("Nothing") }; }, [] { return Benchful; }, [](int32 V) { Benchful = V; });
	P.Action(TEXT("20 more shells"), [] { if (auto* B = Live) { B->Gifted += 20; B->Write(); } });
	P.Action(TEXT("Fill the beach bag"), [] { if (auto* B = Live) { for (int& Has : B->Bag) Has = Tide::MostInBag; B->Game.Helped = 0; B->Write(); } });
	P.Action(TEXT("All jobs here are open again"), [] { if (auto* B = Live) { B->JobsDone[B->Island] = 0; B->Write(); } });
}
