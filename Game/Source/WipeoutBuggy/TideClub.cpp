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
	// The game of the day is the same for everybody.
	return Day >= 0 || Benchful == 2 ? 0ull : Benchful == 1 ? Tide::Everything : Shop;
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
	if (Day < 0 && !Game.Play && !bWheel)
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

void FTideBoard::ClubTuning(FTunePage& P)
{
	P.Choice(TEXT("The workshop"), "TideShop", [] { return TArray<FString>{ TEXT("What I bought"), TEXT("Everything"), TEXT("Nothing") }; }, [] { return Benchful; }, [](int32 V) { Benchful = V; });
	P.Action(TEXT("20 more shells"), [] { if (auto* B = Live) { B->Gifted += 20; B->Write(); } });
	P.Action(TEXT("All jobs here are open again"), [] { if (auto* B = Live) { B->JobsDone[B->Island] = 0; B->Write(); } });
}
