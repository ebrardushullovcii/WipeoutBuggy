// Persistent integration tests exercising the real FTideBoard (TideBoard.cpp, TideCard.cpp,
// TideClub.cpp, TideShelf.cpp, TideBook.cpp, TideSchool.cpp, TideWheel.cpp, TidePaint.cpp)
// natively with an in-memory FSafeFile store (no Unreal editor or Emscripten required).
//
// Covers:
//   1. Career save & load (Best, Farthest, Medals, JobsDone, Shop, Gifted, Learned, Beaten/Toll,
//      Glued, Met, Crew, Driver, bDrove, bGnorman, Daily streak, Shells, corrupt JSON resilience)
//   2. Prizes through FTideBoard::TakePrize (Dealt guard, Undone clear, Keep/Resume persistence)
//   3. Undo through FTideBoard (Place, Buy, Sell, Merge, Seat, Strive auto-buy, Launch clear, 12-cap)
//   4. Merging with saved goals through FTideBoard::SaveUp + Place(merge) + Keep/Resume + Update(Strive)
//   7. The workbench for drawn islands, with a monkey on it (board_maker.inc)
//   5. Leaving and coming back mid-wave through FTideBoard::Keep + Back + destroy + Resume + TryAgain
//   6. The boss of the week and the time trials: start, keep, records, shells, and every page painted
//   7. The journey: all seven islands, leaving and coming back on each of them, both answers to every event
//   8. Puzzles: the best answer built by hand, and the stars kept
#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
#include "GameModes.h"
#include "MenuKit.h"
#include "MenuScreens.h"
#include "TideBoard.h"
#include "TideCareer.h"
#include "TideMakerShow.h"
#include "TunePanel.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <string>
#include <unordered_map>

// ---------------------------------------------------------------- in-memory storage & minimal menu stubs
namespace
{
	std::unordered_map<std::string, std::string> Storage;
	std::string Utf(const FString& S) { return std::string(reinterpret_cast<const char*>(TCHAR_TO_UTF8(*S))); }
}

namespace Sign
{
	FLinearColor Hex(uint32 Rgb, float Alpha) { FLinearColor C = FLinearColor::FromSRGBColor(FColor((Rgb >> 16) & 255, (Rgb >> 8) & 255, Rgb & 255)); C.A = Alpha; return C; }
	FSlateFontInfo Font(EFont Face, float Px, float OutlinePx) { FSlateFontInfo F; F.Size = Px; F.TypefaceFontName = FName(*FString::FromInt(int32(Face))); F.OutlineSettings.OutlineSize = FMath::RoundToInt(OutlinePx); return F; }
	FVector2f Measure(const FString& Text, const FSlateFontInfo& F) { return { float(Text.Len()) * F.Size * .55f, F.Size * 1.2f }; }
	FVector2f PictureStart(const FString&) { return FVector2f::ZeroVector; }
	FVector2f PictureSize(const FString&) { return { 64.f, 64.f }; }
	bool HasPicture(const FString&) { return true; }
	FString Number(int32 N) { return FString::FromInt(N); }
	float EaseOut(float T) { T = FMath::Clamp(T, 0.f, 1.f); return 1.f - FMath::Pow(1.f - T, 3.f); }
	float Pop(float T) { return EaseOut(T); }

	FPainter FPainter::Group(FVector2f, FVector2f, float, float, FVector2f) const { return *this; }
	void FPainter::Fill(FVector2f, FVector2f, const FLinearColor&, float) const { ++Layer; }
	void FPainter::FillSame(FVector2f, FVector2f, const FLinearColor&, float) const {}
	void FPainter::Outlined(FVector2f, FVector2f, const FLinearColor&, float, float, const FLinearColor&) const { ++Layer; }
	void FPainter::Plate(EPlate, FVector2f, FVector2f) const { ++Layer; }
	void FPainter::FocusRing(FVector2f, FVector2f, float, const FLinearColor&) const {}
	void FPainter::Image(const FString&, FVector2f, FVector2f, const FLinearColor&, float) const { ++Layer; }
	void FPainter::Piece(const FString&, FVector2f, FVector2f, const FLinearColor&, float) const { ++Layer; }
	void FPainter::Rope(float, float) const { ++Layer; }
	void Drop(float, float& Y, float& Angle) { Y = Angle = 0; }
	void FPainter::Standing(const FString&, FVector2f, FVector2f, const FLinearColor&) const { ++Layer; }
	float FPainter::Text(const FString& S, FVector2f, EFont, float Px, const FLinearColor&, EAlign, float, float) const { Layer += 2; return float(S.Len()) * Px * .55f; }
	float FPainter::TextSame(const FString& S, FVector2f, EFont, float Px, const FLinearColor&, EAlign, float, float) const { return float(S.Len()) * Px * .55f; }
	int32 LineCount(const FString&, float, const FSlateFontInfo&) { return 1; }
	float FPainter::Wrapped(const FString&, FVector2f, float, EFont, float Px, const FLinearColor&, float LineHeight, EAlign) const { return Px * LineHeight; }
	float FPainter::KeyWidth(FKeyName, bool, float Scale) { return 42.f * Scale; }
	float FPainter::Key(FKeyName, FVector2f, float Scale) const { return 42.f * Scale; }
	void FPainter::Bar(FVector2f, FVector2f, float, const FLinearColor&, float, bool) const {}
	void FPainter::Line(TConstArrayView<FVector2f>, const FLinearColor&, float) const { ++Layer; }
	void FPainter::LineSame(TConstArrayView<FVector2f>, const FLinearColor&, float) const {}
	void FPainter::Shape(TConstArrayView<FVector2f>, const FLinearColor&) const { ++Layer; }
	void FPainter::Star(FVector2f, float, const FLinearColor&, float) const {}
	void FPainter::Fan(FVector2f, float, int32, float, const FLinearColor&, float) const {}
	void FPainter::Circle(FVector2f, float, const FLinearColor&, float, const FLinearColor&) const {}
	void FPainter::Discs(TConstArrayView<FVector3f>, const FLinearColor&, float, const FLinearColor&, int32) const {}

	void FSpots::End() { All = MoveTemp(Next); if (All.Num() && !Get()) Current = All[0].Id; }
	void FSpots::Step(FVector2f) {}
	bool FSpots::Hover(FVector2f) { return false; }
	void FSpots::Act() { if (const FSpot* S = Get()) if (const TFunction<void()> Do = S->Act) Do(); }
}

// What MenuKitPhoto.cpp does with Slate.
namespace MenuKit
{
	void Photo(const Sign::FPainter& P, const FString&, FVector2f, FVector2f, float, FVector2f, const FLinearColor&) { ++P.Layer; }
	void Blur(const Sign::FPainter& P, FVector2f) { ++P.Layer; }
}

using namespace Sign;
/** Whatever can be clicked in the last picture, for the monkey. */
struct FClick { FName Id; FVector2f At, Size; };
static TArray<FClick> Clicks;
void SMenuScreens::Add(FName Id, FVector2f At, FVector2f Size, TFunction<void()> Act, bool bNoDuck, float Perch) { if (bUnder) return; Clicks.Add({ Id, At, Size }); Spots.Add({ Id, At, Size, MoveTemp(Act), bNoDuck, {}, Perch }); }
void SMenuScreens::Button(FPainter&, FName Id, EPlate, FVector2f At, FVector2f Size, const FString&, float, TFunction<void()> Act, const FKeyName*, bool bNoDuck, bool) { Add(Id, At, Size, MoveTemp(Act), bNoDuck); }
void SMenuScreens::Backdrop(FPainter&, const TCHAR*, bool, float) const {}
void SMenuScreens::Question(FPainter&) {}
void SMenuScreens::Answer(bool bYes) { if (!bAsking) return; bAsking = false; Spots.Focus(Before); const TFunction<void()> Do = bYes ? Asked.OnYes : Asked.OnNo; if (Do) Do(); }
void SMenuScreens::Confetti(FVector2f, int32) {}
void SMenuScreens::Bits(const FPainter&) {}
void SMenuScreens::Sound(const TCHAR*, int32, int32) {}
void SMenuScreens::Step(FVector2f) {}
bool SMenuScreens::Press(const FKey&) { return false; }

FTideBoard::~FTideBoard() { if (Live == this) Live = nullptr; }
void Ribbon(const Sign::FPainter&, const TArray<FVector2f>&, float, const FLinearColor&) {}
void FTideBoard::Band() {}
void FTideBoard::Play(SMenuScreens&, const TCHAR*, int32, float) {}
void FTideSound::Hum(const TCHAR*, float, float) {}
float FTideSound::Talk() { return 1; }

TSharedRef<FJsonObject> FSafeFile::Load(EFound& Found)
{
	Found = EFound::Nothing;
	const auto It = Storage.find(Utf(Name));
	if (It == Storage.end() || It->second.empty()) return MakeShared<FJsonObject>();
	const FString Text = UTF8_TO_TCHAR(It->second.c_str());
	TSharedPtr<FJsonObject> Root;
	if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root)
	{
		Found = EFound::Good;
		return Root.ToSharedRef();
	}
	Found = EFound::Lost;
	return MakeShared<FJsonObject>();
}

bool FSafeFile::Save(const TSharedRef<FJsonObject>& Root)
{
	FString Text;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Text));
	Storage[Utf(Name)] = Utf(Text);
	return true;
}

FGameModes::FStarter::FStarter(FName, FStart) {}
TArray<const FModeInfo*> FGameModes::Shown() { return {}; }
bool FGameModes::Start(UWorld*, FName) { return false; }

FTuneLine& FTunePage::Number(const TCHAR* InName, const TCHAR*, FName Key, double, double, double, int32, TFunction<double()> Get, TFunction<void(double)> Set) { FTuneLine L; L.Name = InName; L.Key = Key; L.Get = Get; L.Set = Set; return Lines.Add_GetRef(MoveTemp(L)); }
FTuneLine& FTunePage::Switch(const TCHAR* InName, FName Key, TFunction<bool()> Get, TFunction<void(bool)> Set) { FTuneLine L; L.Name = InName; L.Key = Key; L.bSwitch = true; L.Get = [Get] { return Get() ? 1. : 0.; }; L.Set = [Set](double V) { Set(V > .5); }; return Lines.Add_GetRef(MoveTemp(L)); }
FTuneLine& FTunePage::Choice(const TCHAR* InName, FName Key, TFunction<TArray<FString>()>, TFunction<int32()> Get, TFunction<void(int32)> Set) { FTuneLine L; L.Name = InName; L.Key = Key; L.Get = [Get] { return double(Get()); }; L.Set = [Set](double V) { Set(int32(V)); }; return Lines.Add_GetRef(MoveTemp(L)); }
FTuneLine& FTunePage::Action(const TCHAR* InName, TFunction<void()> Do, TFunction<FString()> Text) { FTuneLine L; L.Name = InName; L.Press = MoveTemp(Do); L.Text = MoveTemp(Text); return Lines.Add_GetRef(MoveTemp(L)); }

void HarnessFail(const char* What, const char* File, int Line) { std::fprintf(stderr, "HARNESS_FAIL: %s (%s:%d)\n", What, File, Line); std::abort(); }
void FillProps_(UClass*) {}
bool HasAsset_(const FString&) { return false; }

// ---------------------------------------------------------------- tests
namespace
{
	int Passed = 0;
	int Failed = 0;
	int Findings = 0;

	void Want(bool Ok, const std::string& What)
	{
		if (Ok) { ++Passed; }
		else { ++Failed; std::fprintf(stderr, "FAILED: %s\n", What.c_str()); }
	}

	void NoteFinding(bool BugPresent, const std::string& Label, const std::string& Detail)
	{
		if (BugPresent)
		{
			++Findings;
			std::printf("FINDING [%s]: %s\n", Label.c_str(), Detail.c_str());
		}
	}

	std::vector<Tide::Point> FindSpots(const Tide::Match& G, int Count, float MaxPairDist = 0.f)
	{
		std::vector<Tide::Point> Out;
		for (float Y = 220.f; Y <= 860.f && int(Out.size()) < Count; Y += 25.f)
			for (float X = 190.f; X <= 1280.f && int(Out.size()) < Count; X += 25.f)
			{
				const Tide::Point P{ X, Y };
				if (G.Ground(P) != Tide::Site::Clear) continue;
				if (G.Square(G.Snap(P)) >= 0) continue;
				bool bOk = true;
				for (const Tide::Point& Q : Out) if (Tide::Distance(P, Q) < 125.f) { bOk = false; break; }
				if (bOk && MaxPairDist > 0.f && !Out.empty() && Tide::Distance(P, Out[0]) > MaxPairDist) bOk = false;
				if (bOk) Out.push_back(P);
			}
		return Out;
	}

	void StepUntilReady(FTideBoard& B, SMenuScreens& M, float MaxSec = 180.f)
	{
		for (float T = 0; T < MaxSec && B.Game.State == Tide::Phase::Running; T += 0.05f)
			B.Update(M, 0.05f);
	}

	// =========================================================================
	// 1. CAREER SAVE AND LOAD (real FTideBoard JSON serialization)
	// =========================================================================
	void TestBoardCareerSaveLoad()
	{
		Storage.clear();
		SMenuScreens M;
		{
			FTideBoard B;
			Want(B.AllStars() == 0 && B.Wins() == 0 && B.ShellsEarned() == 0, "board_career: fresh profile starts empty");
			Want(B.Crew == 1, "board_career: fresh profile starts knowing 1 tower");
			Want(B.Unlocked(0) && !B.Unlocked(7) && !B.Dares(0, 3), "board_career: initial island & Storm locks");

			// Win island 0 Easy with 3 stars, island 0 Hard with 2 stars, island 1 Medium with 1 star (helped).
			B.Begin(0, 0, 0, 101);
			B.Game.Wave = B.Game.Last(); B.Game.Life = B.Game.Full; B.Game.State = Tide::Phase::Won;
			B.Save();
			Want(B.Best[0][0] == 3 && B.Farthest[0][0] == B.Game.Last() && B.Newest == 0,
				"board_career: 3-star win saves Best, Farthest, and earns first souvenir (2 stars)");

			// Pretend win from F1 must NOT save anything.
			B.Begin(2, 0, 0, 102);
			B.bPretend = true;
			B.Game.Wave = B.Game.Last(); B.Game.Life = B.Game.Full; B.Game.State = Tide::Phase::Won;
			B.Save();
			Want(B.Best[2][0] == 0 && B.Farthest[2][0] == 0, "board_career: bPretend win does not save");

			// Hard win unlocks Storm on island 0.
			B.Begin(0, 2, 0, 103);
			B.Game.Wave = B.Game.Last(); B.Game.Life = B.Game.Full / 2; B.Game.State = Tide::Phase::Won;
			B.Save();
			Want(B.Best[0][2] == 2 && B.Dares(0, 3), "board_career: Hard win earns 2 stars and unlocks Storm");

			// Helped win caps stars at 1 even at full lives.
			B.Begin(1, 1, 0, 104);
			B.bHelped = true;
			B.Game.Wave = B.Game.Last(); B.Game.Life = B.Game.Full; B.Game.State = Tide::Phase::Won;
			B.Save();
			Want(B.Best[1][1] == 1 && B.Wins() == 2 && B.Unlocked(7),
				"board_career: helped win caps at 1 star; 2 island wins unlock tier-2 islands");

			// Special rule win grants a medal without overwriting normal Best stars.
			B.Begin(0, 0, 2, 105);
			B.Game.Wave = B.Game.Last(); B.Game.Life = 1; B.Game.State = Tide::Phase::Won;
			B.Save();
			Want((B.Medals[0] & (1u << 2)) != 0 && B.Best[0][0] == 3,
				"board_career: special rule win records medal and keeps normal Best stars");

			// Jobs, workshop, shells, book tolls, glued, met, crew, driver, drove, gnorman, daily streak.
			B.JobsDone[0] = 0b0101;
			B.JobsDone[3] = 0b1010;
			B.Gifted = 40;
			B.Shop = Tide::With(Tide::With(0, Tide::Cannon, 3), Tide::TankBench, 2);
			B.Learned = 7;
			B.Glued = (1u << 0) | (1u << 5) | (1u << (Tide::Merges - 1));
			B.Met = 0x155u;
			B.Crew = 9;
			B.Driver = 4;
			B.bDrove = true;
			B.bGnorman = true;
			B.Toll[Tide::Surfer] = 42;
			B.Toll[Tide::Van] = 3;
			B.Toll[Tide::King] = 1;
			B.Day = FTideBoard::Today() - 1; B.WinDay();
			B.Day = FTideBoard::Today(); B.WinDay();
			B.Write();
			Want(B.Streak == 2 && B.Longest == 2 && B.DaysWon == 2, "board_career: consecutive WinDay increments streak");
		}

		// Reconstruct brand-new FTideBoard from saved JSON and verify every career field survived!
		{
			FTideBoard Loaded;
			Want(Loaded.Best[0][0] == 3 && Loaded.Best[0][2] == 2 && Loaded.Best[1][1] == 1 && Loaded.Best[2][0] == 0,
				"board_career: Best stars round-trip via JSON");
			Want(Loaded.Farthest[0][0] == 20 && Loaded.Farthest[0][2] == 40 && Loaded.Farthest[1][1] == 30,
				"board_career: Farthest waves round-trip via JSON");
			Want(Loaded.Medals[0] == (1u << 2), "board_career: Medals round-trip");
			Want(Loaded.JobsDone[0] == 0b0101u && Loaded.JobsDone[3] == 0b1010u, "board_career: JobsDone round-trip");
			Want(Loaded.Shop == Tide::With(Tide::With(0, Tide::Cannon, 3), Tide::TankBench, 2),
				"board_career: Workshop Shop bitmask round-trip");
			Want(Loaded.Gifted == 40 && Loaded.Learned == 7, "board_career: Gifted and Learned round-trip");
			Want(Loaded.Glued == ((1u << 0) | (1u << 5) | (1u << (Tide::Merges - 1))), "board_career: Glued merges round-trip");
			Want(Loaded.Met == 0x155u && Loaded.Crew == 9, "board_career: Met and Crew round-trip");
			Want(Loaded.Driver == 4 && Loaded.bDrove && Loaded.bGnorman, "board_career: Driver, bDrove, bGnorman round-trip");
			Want(Loaded.Toll[Tide::Surfer] == 42 && Loaded.Toll[Tide::Van] == 3 && Loaded.Toll[Tide::King] == 1,
				"board_career: Beaten Toll counts round-trip");
			Want(Loaded.Streak == 2 && Loaded.Longest == 2 && Loaded.DaysWon == 2 && Loaded.InRow() == 2,
				"board_career: Daily streak round-trip");

			// Shells math: 6 stars (6) + 1 medal (1) + 4 jobs (8) + 2 days (2) + 40 gifted = 57; Shop spent = (2+4+8)+(2+4)=20 -> 37 left.
			Want(Loaded.ShellsEarned() == 57 && Loaded.ShellsLeft() == 37,
				"board_career: ShellsEarned and ShellsLeft match after reload");

			// Refund workshop ("Take it all back") and verify after another reload.
			Loaded.Shop = 0; Loaded.Write();
		}
		{
			FTideBoard Refunded;
			Want(Refunded.Shop == 0 && Refunded.ShellsLeft() == 57, "board_career: workshop refund persists across reload");
		}

		// Corrupt & out-of-range JSON resilience.
		Storage["Tide"] = "{ broken json !!!";
		{
			FTideBoard Bad;
			Want(Bad.AllStars() == 0 && Bad.Crew == 1 && Bad.Driver == 0, "board_career: corrupt JSON falls back cleanly");
		}
		Storage["Tide"] = R"({"SunscreenBay_0_stars":99,"SunscreenBay_0_wave":-5,"Driver":999,"Crew":999,"Shop":-10,"DayRow":-3})";
		{
			FTideBoard Clamped;
			Want(Clamped.Best[0][0] == 3 && Clamped.Farthest[0][0] == 0, "board_career: out-of-range stars/wave clamped");
			Want(Clamped.Driver == Tide::Heroes - 1 && Clamped.Crew == Tide::Kinds && Clamped.Streak == 0,
				"board_career: out-of-range Driver/Crew/Streak clamped");
		}
	}

	// =========================================================================
	// 2. PRIZES THROUGH FTideBoard::TakePrize
	// =========================================================================
	void TestBoardPrizes()
	{
		Storage.clear();
		SMenuScreens M;
		FTideBoard B;
		B.Begin(0, 1, 0, 777);
		B.Game.Coins = 5000;
		const auto Spots = FindSpots(B.Game, 2);
		B.Tool = Tide::Cannon; B.Cursor = Spots[0]; B.Place(M);
		Want(B.Undone.Num() == 1, "board_prizes: build pushed undo entry");

		B.Game.Skip(6); // Skip(N) prepares wave N -> Wave == 5
		Want(B.Game.Deal(false) && B.Game.Choosing(), "board_prizes: wave 5 deals three prizes");
		const int Offer0 = B.Game.Three[0];

		// Guard: accidental press while Dealt < 0.35f must be ignored!
		B.Dealt = 0.2f;
		B.TakePrize(M, 0);
		Want(B.Game.Choosing() && !B.Game.Won(Tide::Prize(Offer0)), "board_prizes: Dealt < 0.35f rejects premature click");

		// Once Dealt >= 0.35f, TakePrize takes it, clears Undone, and calls Keep().
		B.Dealt = 0.5f;
		B.TakePrize(M, 0);
		Want(!B.Game.Choosing() && B.Game.Won(Tide::Prize(Offer0)), "board_prizes: TakePrize activates chosen prize");
		Want(B.Undone.IsEmpty(), "board_prizes: TakePrize clears Undone stack");
		Want(!B.Kept.IsEmpty(), "board_prizes: TakePrize saves game via Keep()");

		// Destroy and reload -> prize is preserved on Resume()!
		{
			FTideBoard Reloaded;
			Want(Reloaded.Resume() && Reloaded.Game.Won(Tide::Prize(Offer0)),
				"board_prizes: taken prize survives Keep() and Resume()");
		}
	}

	// After the last wave: a bargain, its curse, and the same game again after a break.
	void TestBoardBargains()
	{
		Storage.clear();
		SMenuScreens M;
		FTideBoard B;
		B.Begin(0, 1, 0, 4711);
		B.Game.Skip(B.Game.Last() + 1);
		B.Game.State = Tide::Phase::Won;
		B.GoOn(M);
		Want(B.Asks() == FTideBoard::EAsk::Bargain && B.Game.Endless, "bargains: going on deals the first one");
		const int Curse = B.Game.More.Offered[2], Prize = B.Game.Three[2];
		{
			// Left while choosing: the same three lie there again.
			B.Keep();
			FTideBoard Again;
			Want(Again.Resume() && Again.Asks() == FTideBoard::EAsk::Bargain && Again.Game.More.Offered[2] == Curse && Again.Game.Three[2] == Prize, "bargains: the same three after a break");
		}
		B.Dealt = .1f; B.TakePrize(M, 2);
		Want(B.Game.Bargaining(), "bargains: no accident with a key still held");
		B.Dealt = 1.f; B.TakePrize(M, 2);
		Want(!B.Game.Bargaining() && B.Game.More.Ranks[Curse] == 1 && B.Game.Won(Tide::Prize(Prize)) && B.Game.More.bNoBag, "bargains: the prize and the curse are there, and the bag stays shut");
		B.Game.More.Carried = 7; B.Game.Wave += 3; B.Keep();
		const int Score = B.Game.Score();
		FTideBoard Back;
		Want(Back.Resume() && Back.Game.More.Ranks[Curse] == 1 && Back.Game.More.Bargains == 1 && Back.Game.More.bNoBag && Back.Game.Score() == Score && Score > 300, "bargains: curse and score survive a break");
		Want(Back.Asks() == FTideBoard::EAsk::Nothing, "bargains: no second one before its wave");
		++Back.Game.Wave; Back.Game.State = Tide::Phase::Lost; Back.Save(); // the wave that was lost counts for nothing
		Want(Back.bNewScore && Back.HighScore[0] == Score, "bargains: the best score is written down");
		FTideBoard Later;
		Want(Later.HighScore[0] == Score, "bargains: and read again");
	}

	// =========================================================================
	// 3. UNDO AFTER EACH ACTION THROUGH FTideBoard
	// =========================================================================
	void TestBoardUndo()
	{
		Storage.clear();
		SMenuScreens M;
		FTideBoard B;
		B.bGnorman = true;
		B.Begin(0, 1, 0, 888);
		B.Game.Coins = 10000;
		const auto Spots = FindSpots(B.Game, 3, 240.f);

		// 3a. Undo Build
		const int Coins0 = B.Game.Coins;
		B.Tool = Tide::Cannon; B.Cursor = Spots[0]; B.Place(M);
		Want(B.Game.Built() == 1 && B.Game.Coins < Coins0 && B.Undone.Num() == 1, "board_undo: Place built tower");
		B.Undo(M);
		Want(B.Game.Built() == 0 && B.Game.Coins == Coins0 && B.Undone.IsEmpty(), "board_undo: Undo reverses Place");

		// 3b. Undo Buy (upgrade)
		B.Tool = Tide::Cannon; B.Cursor = Spots[0]; B.Place(M);
		const int CoinsAfterBuild = B.Game.Coins;
		B.Selected = 0; B.Buy(M, 0);
		Want(B.Game.Towers[0].A == 1 && B.Game.Coins < CoinsAfterBuild, "board_undo: Buy upgraded tower");
		B.Undo(M);
		Want(B.Game.Towers[0].A == 0 && B.Game.Coins == CoinsAfterBuild, "board_undo: Undo reverses Buy");

		// 3c. Undo Sell
		B.Selected = 0; B.Sell();
		Want(B.Game.Built() == 0 && B.Game.Coins > CoinsAfterBuild, "board_undo: Sell removed tower");
		B.Undo(M);
		Want(B.Game.Built() == 1 && B.Game.Coins == CoinsAfterBuild, "board_undo: Undo restores sold tower");

		// 3d. Undo Merge
		B.Tool = Tide::Ice; B.Cursor = Spots[1]; B.Place(M);
		for (int K = 0; K < Tide::MergeNeeds; ++K) { B.Selected = 0; B.Buy(M, 0); B.Selected = 1; B.Buy(M, 0); }
		const int CoinsBeforeMerge = B.Game.Coins;
		B.Selected = 0; B.Merge();
		Want(B.bMerge, "board_undo: Merge mode entered");
		B.Cursor = Spots[1]; B.Place(M);
		Want(B.Game.Built() == 1 && B.Game.Towers[0].Merge >= 0 && B.Game.Coins < CoinsBeforeMerge,
			"board_undo: Place fused both towers");
		B.Undo(M);
		Want(B.Game.Built() == 2 && B.Game.Towers[0].Merge < 0 && B.Game.Coins == CoinsBeforeMerge,
			"board_undo: Undo restores both pre-merge towers");

		// 3e. Undo Seat Gnorman
		B.Game.Gnome.Is = Tide::Angler::InHand;
		B.Cursor = B.Game.Nook(); B.Place(M);
		Want(B.Game.Gnome.Is == Tide::Angler::Sitting, "board_undo: Place seated Gnorman");
		B.Undo(M);
		Want(B.Game.Gnome.Is == Tide::Angler::Nowhere, "board_undo: Undo resets Gnorman back to Nowhere");

		// 3f. Undo auto-Strive in Update(): goals MUST be cleared on undo snapshot so Update() does not re-buy!
		B.Game.Plan(0, 0, 5);
		const int TierBeforeStrive = B.Game.Towers[0].A;
		B.Update(M, 0.05f);
		Want(B.Game.Towers[0].A == TierBeforeStrive + 1, "board_undo: Update() auto-bought saved goal via Strive()");
		B.Undo(M);
		Want(B.Game.Towers[0].A == TierBeforeStrive && B.Game.Towers[0].Goal[0] == 0,
			"board_undo: Undo after Strive restores tier and clears goal");
		B.Update(M, 0.05f);
		Want(B.Game.Towers[0].A == TierBeforeStrive, "board_undo: next Update() does NOT immediately re-buy undone goal");

		// 3g. Stack cap at 12 and Launch clearing Undone
		B.Undone.Reset();
		B.Game.Coins = 50000;
		for (int K = 0; K < 15; ++K)
		{
			B.Selected = 0; B.Buy(M, 0);
			if (B.Game.Towers[0].A >= 6) { B.Selected = 0; B.Sell(); B.Tool = Tide::Cannon; B.Cursor = Spots[0]; B.Place(M); }
		}
		Want(B.Undone.Num() == 12, "board_undo: Remember caps Undone stack at 12");
		B.Launch(M);
		Want(B.Game.State == Tide::Phase::Running && B.Undone.IsEmpty(), "board_undo: Launch clears Undone stack");
		const int CoinsRunning = B.Game.Coins;
		B.Undo(M);
		Want(B.Game.Coins == CoinsRunning, "board_undo: Undo mid-wave is rejected");
	}

	// =========================================================================
	// 4. MERGING WITH SAVED GOALS THROUGH FTideBoard
	// =========================================================================
	void TestBoardMergeGoals()
	{
		Storage.clear();
		SMenuScreens M;
		FTideBoard B;
		B.Begin(0, 1, 0, 999);
		B.Game.Coins = 20000;
		const auto Spots = FindSpots(B.Game, 2, 240.f);
		B.Tool = Tide::Cannon; B.Cursor = Spots[0]; B.Place(M);
		B.Tool = Tide::Ice; B.Cursor = Spots[1]; B.Place(M);
		for (int K = 0; K < Tide::MergeNeeds; ++K) { B.Selected = 0; B.Buy(M, 0); B.Selected = 1; B.Buy(M, 1); }

		// Set saved goals via SaveUp() on BOTH towers before merging!
		B.Selected = 0; B.SaveUp(M);
		B.Selected = 1; B.SaveUp(M);
		Want(B.Game.Towers[0].Goal[0] == 4 && B.Game.Towers[1].Goal[1] == 4,
			"board_merge_goals: SaveUp set step-4 goals on both towers");

		// Merge via FTideBoard::Merge + Place
		B.Selected = 0; B.Merge(); B.Cursor = Spots[1]; B.Place(M);
		Want(B.Game.Built() == 1 && B.Game.Towers[0].Merge == 0, "board_merge_goals: Slushie cannon merged");
		Want((B.Glued & (1u << 0)) != 0, "board_merge_goals: Glued book bit recorded");
		Want(B.Game.Towers[0].Goal[0] == 0 && B.Game.Towers[0].Goal[1] == 0,
			"board_merge_goals: pre-merge goals cleared on merged tower");

		// Set goals on BOTH halves of merged tower, Keep(), destroy, Resume(), verify goals survive!
		B.Game.Plan(0, 0, 5);
		B.Game.Plan(0, 1, 6);
		B.Keep();
		{
			FTideBoard Reloaded;
			Want(Reloaded.Resume(), "board_merge_goals: Resume loads merged tower with saved goals");
			Want(Reloaded.Game.Built() == 1 && Reloaded.Game.Towers[0].Merge == 0,
				"board_merge_goals: merged tower type and recipe preserved");
			Want(Reloaded.Game.Towers[0].Goal[0] == 5 && Reloaded.Game.Towers[0].Goal[1] == 6,
				"board_merge_goals: Goal[0]=5 and Goal[1]=6 survived Keep/Resume");
			// Update() auto-buys the saved merged goals!
			for (int K = 0; K < 5; ++K) Reloaded.Update(M, 0.05f);
			Want(Reloaded.Game.Towers[0].A == 5 && Reloaded.Game.Towers[0].Mate.B == 6,
				"board_merge_goals: resumed merged tower automatically completes both saved goals via Strive");
		}
	}

	// =========================================================================
	// 5. LEAVING AND COMING BACK MID-WAVE THROUGH FTideBoard
	// =========================================================================
	void TestBoardLeaveAndResumeMidWave()
	{
		Storage.clear();
		SMenuScreens M;
		int SavedCoins = 0, SavedLife = 0, SavedWave = 0, SavedCharge = 0;
		unsigned SavedTaken = 0;
		Tide::Point SavedGnomePos{};
		{
			FTideBoard B;
			B.bGnorman = true;
			B.Begin(0, 1, 0, 4242);
			B.Game.Coins = 6000;
			const auto Spots = FindSpots(B.Game, 3, 240.f);
			B.Tool = Tide::Cannon; B.Cursor = Spots[0]; B.Place(M);
			B.Tool = Tide::Ice; B.Cursor = Spots[1]; B.Place(M);
			for (int K = 0; K < 3; ++K) { B.Selected = 0; B.Buy(M, 0); B.Selected = 1; B.Buy(M, 0); }
			B.Selected = 0; B.Merge(); B.Cursor = Spots[1]; B.Place(M);
			B.Game.Gnome.Is = Tide::Angler::InHand; B.Cursor = B.Game.Nook(); B.Place(M);
			B.Game.Plan(0, 0, 5); B.Keep();

			// Play wave 1 cleanly to wave 2, and pick a prize on wave 5.
			B.Launch(M);
			StepUntilReady(B, M);
			Want(B.Game.State == Tide::Phase::Ready && B.Game.Wave == 1, "board_midwave: wave 1 finished and saved");
			Want(!B.Waiting().IsEmpty(), "board_midwave: Waiting() shows resumable game");

			B.Game.Skip(6); // Skip(N) prepares wave N -> Wave == 5
			B.Game.Deal(false);
			B.Dealt = 1.f; B.TakePrize(M, 0);

			SavedWave = B.Game.Wave;
			SavedCoins = B.Game.Coins;
			SavedLife = B.Game.Life;
			SavedCharge = B.Game.Charge;
			SavedTaken = B.Game.Taken;
			SavedGnomePos = B.Game.Gnome.Pos;

			// Launch wave 6, advance mid-wave, mutate state (spend XP, lose life), then press Back -> Leave!
			B.Launch(M);
			for (int K = 0; K < 120; ++K) B.Update(M, 0.05f);
			Want(B.Game.State == Tide::Phase::Running && !B.Game.Pack.empty(), "board_midwave: wave 6 active mid-wave");
			B.Game.Life = std::max(1, B.Game.Life - 5);
			B.Game.Coins = 0;

			// Trigger Back() confirmation dialog and confirm Leave.
			B.Selected = B.Tool = -1; B.bMerge = false;
			B.Back(M);
			Want(M.bAsking && !M.Asked.Text.IsEmpty(), "board_midwave: Back() opens Leave confirmation mid-wave");
			M.Answer(true);
			Want(B.bSetup, "board_midwave: confirming Leave returns to island setup screen");
		}

		// Reconstruct brand-new FTideBoard and Resume()!
		{
			FTideBoard Resumed;
			Want(!Resumed.Waiting().IsEmpty(), "board_midwave: fresh FTideBoard sees Waiting() saved game");
			Want(Resumed.Resume(), "board_midwave: Resume() succeeds after leaving mid-wave");
			Want(Resumed.Game.State == Tide::Phase::Ready && Resumed.Game.Wave == SavedWave,
				"board_midwave: resumes at start of wave 6 (Wave==5 Ready)");
			Want(Resumed.Game.Coins == SavedCoins && Resumed.Game.Life == SavedLife && Resumed.Game.Charge == SavedCharge,
				"board_midwave: Coins, Life, Charge match pre-wave-6 save (mid-wave losses discarded)");
			Want(Resumed.Game.Taken == SavedTaken, "board_midwave: Taken prizes restored");
			Want(Resumed.Game.Built() == 1 && Resumed.Game.Towers[0].Merge == 0, "board_midwave: merged tower restored");
			Want(Resumed.Game.Gnome.Is == Tide::Angler::Sitting &&
			     int(Resumed.Game.Gnome.Pos.X) == int(SavedGnomePos.X) &&
			     int(Resumed.Game.Gnome.Pos.Y) == int(SavedGnomePos.Y),
				"board_midwave: Gnorman sitting spot restored");

			// Lose the wave -> verify TryAgain restores pre-wave save with bHelped=true and Life >= min(10, Full)!
			Resumed.Launch(M);
			Resumed.Game.Life = 0;
			Resumed.Update(M, 0.05f);
			Want(Resumed.Game.State == Tide::Phase::Lost && !Resumed.Lost.IsEmpty(),
				"board_midwave: defeat preserves pre-wave Lost snapshot for TryAgain");
			Resumed.TryAgain(M);
			Want(Resumed.bHelped && Resumed.Game.State == Tide::Phase::Ready && Resumed.Game.Life >= std::min(10, Resumed.Game.Full),
				"board_midwave: TryAgain restores wave with bHelped=true and at least 10 lives");
		}

		// Corrupt Kept string must fail cleanly and Forget().
		Storage["TideGame"] = R"({"Game":"NoSuchIsland|0|5|20|500|0|0|0|0|77"})";
		{
			FTideBoard BadGame;
			Want(!BadGame.Resume() && BadGame.Kept.IsEmpty(), "board_midwave: corrupt Kept string fails cleanly and forgets");
		}

		// Probe the 3 real TideBoard.cpp::Resume() edge cases (read-only file -> documented findings!).
		{
			// Finding A: Hero parked near beach (8 <= Inland < 20) fails Game.Hire() in Resume().
			Storage.clear();
			Tide::Point BeachCar{};
			{
				FTideBoard B;
				B.Begin(0, 1, 0, 505);
				B.Game.Coins = 1000;
				const auto Spots = FindSpots(B.Game, 1);
				B.Tool = Tide::Cannon; B.Cursor = Spots[0]; B.Place(M);
				const int H = B.Game.Hired();
				B.Game.Towers[size_t(H)].Level = 9;
				for (float Y = 120.f; Y < 960.f && BeachCar.X == 0.f; Y += 4.f)
					for (float X = 60.f; X < 1420.f && BeachCar.X == 0.f; X += 4.f)
					{
						const Tide::Point P{ X, Y };
						const float In = Tide::Inland(0, P);
						if (In >= 9.f && In < 19.f && B.Game.Rolls(P)) BeachCar = P;
					}
				B.Game.Towers[size_t(H)].Pos = BeachCar;
				B.Keep();
			}
			{
				FTideBoard R;
				R.Resume();
				const int H = R.Game.Hired();
				const bool LostHeroLevel = H < 0 || R.Game.Towers[size_t(H)].Level != 9;
				NoteFinding(LostHeroLevel, "TideBoard.cpp:212 Resume hero Inland<20",
					"Hero at beach (Inland=" + std::to_string(Tide::Inland(0, BeachCar)) +
					", Rolls=1) failed Game.Hire() on Resume() -> Level reset to " +
					std::to_string(H >= 0 ? R.Game.Towers[size_t(H)].Level : -1) + " instead of 9");
			}

			// Verify Game.Support() runs after Resume() restores hero Level/Role/Under and tower fields.
			Storage.clear();
			float StrongBefore = 0.f, StrongAfter = 0.f;
			{
				FTideBoard B;
				B.Driver = 0; // Nana Nitro (Role=0): nearby towers gain Strong *= 1 + (0.08 + 0.01*Level)
				B.Begin(0, 1, 0, 506);
				B.Game.Coins = 10000;
				const int H = B.Game.Hired();
				B.Game.Towers[size_t(H)].Level = 12;
				const Tide::Point HeroP = B.Game.Towers[size_t(H)].Pos;
				Tide::Point NearP{};
				for (float DX = -140.f; DX <= 140.f && NearP.X == 0.f; DX += 20.f)
					for (float DY = -140.f; DY <= 140.f && NearP.X == 0.f; DY += 20.f)
					{
						const Tide::Point P{ HeroP.X + DX, HeroP.Y + DY };
						if (Tide::Distance(P, HeroP) >= 85.f && Tide::Distance(P, HeroP) <= 150.f &&
						    B.Game.Ground(P) == Tide::Site::Clear) NearP = P;
					}
				B.Tool = Tide::Cannon; B.Cursor = NearP; B.Place(M);
				StrongBefore = B.Game.Towers[0].Strong;
				B.Keep();
			}
			{
				FTideBoard R;
				R.Resume();
				StrongAfter = R.Game.Towers[0].Strong;
				Want(std::fabs(StrongAfter - StrongBefore) <= 0.01f,
					"board_midwave: Resume() recomputes hero/tower Support() buffs immediately");
			}

			// Finding C: Merged tower (120px clearance) saved before a 102px neighbour causes neighbour
			// to be shifted by Snap() or dropped on Resume().
			Storage.clear();
			int BuiltBefore = 0, BuiltAfter = 0;
			Tide::Point ZapBefore{}, ZapAfter{};
			{
				FTideBoard B;
				B.Begin(0, 1, 0, 507);
				B.Game.Coins = 20000;
				Tide::Point P0{}, P1{}, P2{};
				for (float Y = 260.f; Y < 800.f && P0.X == 0.f; Y += 20.f)
					for (float X = 320.f; X < 1100.f && P0.X == 0.f; X += 20.f)
					{
						const Tide::Point A{ X, Y }, C{ X - 160.f, Y }, D{ X + 102.f, Y };
						if (B.Game.Ground(A) == Tide::Site::Clear && B.Game.Ground(C) == Tide::Site::Clear && B.Game.Ground(D) == Tide::Site::Clear &&
						    B.Game.Square(B.Game.Snap(A)) < 0 && B.Game.Square(B.Game.Snap(C)) < 0 && B.Game.Square(B.Game.Snap(D)) < 0)
						{ P0 = A; P1 = C; P2 = D; }
					}
				if (P0.X != 0.f)
				{
					B.Tool = Tide::Cannon; B.Cursor = P0; B.Place(M);
					B.Tool = Tide::Ice; B.Cursor = P1; B.Place(M);
					B.Tool = Tide::Zap; B.Cursor = P2; B.Place(M); // 102px from P0 (valid: >=97px before merge!)
					for (int K = 0; K < 3; ++K) { B.Selected = 0; B.Buy(M, 0); B.Selected = 1; B.Buy(M, 0); }
					B.Selected = 0; B.Merge(); B.Cursor = P1; B.Place(M); // Tower 0 is now merged (120px!), Tower 1 is Zap at 102px!
					BuiltBefore = B.Game.Built();
					ZapBefore = B.Game.Towers[1].Pos;
					B.Keep();
				}
			}
			if (BuiltBefore == 2)
			{
				FTideBoard R;
				R.Resume();
				BuiltAfter = R.Game.Built();
				if (BuiltAfter >= 2) ZapAfter = R.Game.Towers[1].Pos;
				const bool ShiftedOrDropped = BuiltAfter < BuiltBefore || Tide::Distance(ZapBefore, ZapAfter) > 2.f;
				NoteFinding(ShiftedOrDropped, "TideBoard.cpp:221-226 Resume shifts/drops neighbour of merged tower",
					"Built=" + std::to_string(BuiltBefore) + "->" + std::to_string(BuiltAfter) +
					", Zap moved " + std::to_string(BuiltAfter >= 2 ? Tide::Distance(ZapBefore, ZapAfter) : -1.f) +
					"px because T.Merge is set before building subsequent neighbours");
			}
		}
	}

	// =========================================================================
	// 6. THE BOSS OF THE WEEK AND THE TIME TRIALS
	// =========================================================================
	void TestBoardEvents()
	{
		SMenuScreens M;
		FSlateWindowElementList Out; FWebGeo Geo;
		Sign::FPainter P(Out, Geo, 0, false);
		const auto Ends = [&M](FTideBoard& B, bool bWon) { B.Game.State = bWon ? Tide::Phase::Won : Tide::Phase::Lost; B.Save(); B.Ended = 3; };
		const int Week = FTideBoard::ThisWeek(), Trial = FTideBoard::ThisTrial();
		FString Waits;
		Storage.clear();
		{
			FTideBoard B;
			Want(!B.Festive(), "events: closed before the first win");
			B.View = FTideBoard::EView::Today; B.Paint(M, P);
			B.Best[0][1] = 2; B.Gifted = 5;
			Want(B.Festive(), "events: open after the first win");
			B.Paint(M, P);
			B.StartShow(M, Tide::GiantOn(Week));
			Want(B.Game.Fair.Giant() && B.Game.Life == Tide::GiantLives && B.Shared() && !B.Gifts && !B.Improved() && !B.bOnlyTry, "events: the giant's game is fair for all");
			B.Paint(M, P);
			B.Game.Coins = 9000;
			const auto Spots = FindSpots(B.Game, 3);
			for (const Tide::Point& At : Spots) { B.Tool = Tide::Cannon; B.Cursor = At; B.Place(M); }
			Want(B.Game.Built() == 3, "events: towers stand");
			B.Game.Wave = 12; B.Game.Fair.Beaten = 2; B.Game.Fair.Clock = 321.5f; B.Game.Life = 17;
			B.Keep(); Waits = B.Kept;
			Want(B.Waiting().Contains(TEXT("Boss of the week")), "events: the waiting game says what it is");
		}
		{
			FTideBoard B;
			Want(B.Resume() && B.Game.Fair.Giant() && B.Game.Fair.Number == Week && B.Game.Fair.Beaten == 2 && B.Game.Wave == 12 && B.Game.Life == 17 && B.Game.Built() == 3, "events: a giant's game goes on where it was");
			Want(std::fabs(B.Game.Fair.Clock - 321.5f) < .1f && B.Game.Last() == Tide::GiantWaves, "events: with its clock and its waves");
			// The third tier comes with wave 18. He shows up, loses a ring, drinks, and everything about it can be painted.
			for (int I = 0; I < 9 && B.Asks() != FTideBoard::EAsk::Nothing; ++I) { B.Dealt = 1; B.TakePrize(M, 0); }
			B.Game.Wave = 17; B.Launch(M);
			for (int I = 0; I < 200; ++I) B.Update(M, .05f);
			Tide::Unit* U = nullptr; for (auto& One : B.Game.Pack) if (One.Titan) U = &One;
			Want(U && U->Titan == 3 && B.Game.Fair.Id == U->Id, "events: tier three walks in");
			if (U) { U->Health = U->Max * .74f; B.Paint(M, P); B.Update(M, .05f); B.Paint(M, P); Want(B.Game.Fair.Burst < 1, "events: a ring bursts"); }
			for (auto& One : B.Game.Pack) if (One.Titan) One.Along = B.Game.Roads[size_t(One.Way)].Length + 5;
			B.Update(M, .05f); B.Paint(M, P);
			Want(B.Game.Finished() || B.Game.Fair.Laps == 1, "events: he drinks and comes round");
			B.Game.Fair.Left = .4f;
			Ends(B, false); B.Paint(M, P);
			const auto* R = B.RecordOf(FTideBoard::Regular, Week);
			Want(R && std::fabs(R->Mark - 2.6f) < .01f && B.EventShells == Tide::GiantShells[0] + Tide::GiantShells[1], "events: two tiers and a bit are on record, and pay");
			Want(B.Farthest[B.Island][1] == 0 && B.Best[B.Island][1] == (B.Island == 0 ? 2 : 0) && B.Lost.IsEmpty(), "events: nothing of it counts for the island");
		}
		{
			FTideBoard B;
			const auto* R = B.RecordOf(FTideBoard::Regular, Week);
			Want(R && std::fabs(R->Mark - 2.6f) < .01f && B.EventShells == 2 && B.Felled[0][Tide::GiantOn(Week).Boss - Tide::Van] == 2, "events: records come back from the disk");
			B.Best[0][1] = 2;
			// Less than before changes nothing, all five add what was missing.
			B.StartShow(M, Tide::GiantOn(Week)); B.Game.Fair.Beaten = 1; Ends(B, false);
			Want(B.EventShells == 2 && B.RecordOf(FTideBoard::Regular, Week)->Mark > 2.5f, "events: a worse game keeps the record");
			B.StartShow(M, Tide::GiantOn(Week)); B.Game.Fair.Beaten = 5; B.Game.Fair.Clock = 900; Ends(B, true); B.Paint(M, P);
			Want(B.EventShells == 9 && B.RecordOf(FTideBoard::Regular, Week)->Time == 900, "events: all five tiers pay nine shells in all");
			B.StartShow(M, Tide::GiantOn(Week, true)); B.Game.Fair.Beaten = 1; Ends(B, false);
			Want(B.EventShells == 10 && B.RecordOf(FTideBoard::Large, Week) && B.Felled[1][Tide::GiantOn(Week).Boss - Tide::Van] == 1, "events: extra large has a record of its own");
			B.bSetup = true; B.View = FTideBoard::EView::Today; B.Paint(M, P);
			// Next week's from F1 is only a try.
			B.StartShow(M, Tide::GiantOn(Week + 1)); B.Game.Fair.Beaten = 5; Ends(B, true);
			Want(B.EventShells == 10 && !B.RecordOf(FTideBoard::Regular, Week + 1), "events: a week ahead of its time doesn't count");
			FTideBoard::TierFrom = 4; B.StartShow(M, Tide::GiantOn(Week)); FTideBoard::TierFrom = 1;
			Want(B.Game.Fair.Tier() == 4 && B.Game.Wave == 18 && B.bOnlyTry, "events: F1 begins with a later tier");

			B.StartShow(M, Tide::TrialOn(Trial));
			const Tide::Contest& C = B.Game.Fair;
			Want(C.Trial() && B.Game.Hired() >= 0 && B.Game.Towers[size_t(B.Game.Hired())].Star == C.Driver && B.Game.Coins == Tide::TrialCoins, "events: the trial brings its driver and its XP");
			int Can = 0; for (int K = 0; K < Tide::Kinds; ++K) { B.Tool = -1; B.Pick(K); Can += B.Tool == K; }
			Want(Can <= Tide::TrialKinds && Can > 3, "events: only the trial's towers can be picked");
			B.Tool = -1; B.Pick(Tide::Kinds + (C.Driver + 1) % 3);
			Want(B.Game.Towers[size_t(B.Game.Hired())].Star == C.Driver, "events: nobody else may drive");
			B.Launch(M); B.Paint(M, P);
			for (int I = 0; I < 4000 && !B.Game.CanHurry(); ++I) B.Update(M, .05f);
			B.Paint(M, P);
			Want(B.Game.CanHurry(), "events: the next wave can be called"); B.Launch(M); B.Update(M, .05f);
			Want(B.Game.Wave == 2 && !B.bPaused, "events: and comes at once");
			B.Game.Fair.Clock = Tide::MedalTime(C, Tide::Medal::Silver) - 1; B.Game.Book.Leaked = 0; Ends(B, true); B.Paint(M, P);
			const auto* R2 = B.RecordOf(FTideBoard::Trials, Trial);
			Want(R2 && R2->Medal == 2 && R2->Splits.Num() == 2 && B.EventShells == 12, "events: silver pays two shells");
			B.StartShow(M, Tide::TrialOn(Trial)); B.Game.Fair.Clock = 100; Ends(B, true);
			Want(B.RecordOf(FTideBoard::Trials, Trial)->Medal == 3 && B.EventShells == 13, "events: gold adds the third");
			B.bSetup = true; B.View = FTideBoard::EView::Today; B.Paint(M, P);
			B.View = FTideBoard::EView::Islands; B.Paint(M, P);
			B.Day = -1; B.Begin(0, 1);
			Want(!B.Game.Fair.On() && !B.Event.On() && !B.Shared(), "events: the next usual game is a usual one");
		}
	}
	/** Paints the page, then presses a button on it. False if there is no such button. */
	bool Tap(FTideBoard& B, SMenuScreens& M, const Sign::FPainter& P, const char* Id)
	{
		Sign::FPainter Q = P;
		M.Spots.Begin(); B.Paint(M, Q); M.Spots.End(); M.Spots.Focus(Id);
		const Sign::FSpot* S = M.Spots.Get();
		if (!S || S->Id != FName(Id)) return false;
		M.Spots.Act(); return true;
	}

	// =========================================================================
	// 7. THE JOURNEY: seven islands with everything in between, left and taken up again on every one of them
	// =========================================================================
	void TestBoardJourney()
	{
		using FStage = Tide::Journey::Stage;
		SMenuScreens M;
		FSlateWindowElementList Out; FWebGeo Geo;
		Sign::FPainter P(Out, Geo, 0, false);
		Storage.clear();
		FString Usually;
		{
			FTideBoard B; B.Best[0][1] = 2;
			// A usual game waits, and has to be there afterwards.
			B.Begin(0, 1, 0, 700); B.Game.Wave = 4; B.Keep(); Usually = B.Kept; B.bSetup = true;
			Want(Tap(B, M, P, "Journey") && B.View == FTideBoard::EView::Journey, "journey: a plank leads there");
			Want(!Tap(B, M, P, "TourDriver8") || B.Driver != 8, "journey: nobody drives who isn't known yet");
			Want(Tap(B, M, P, "TourDriver1") && B.Driver == 1, "journey: a driver is chosen");
			Want(Tap(B, M, P, "StepUp") && B.TourStep == 0, "journey: nothing harder before the first win");
			Want(Tap(B, M, P, "SetOut") && B.bOnTour && B.Tour.Driver == 1, "journey: off it goes");
		}
		int Shops = 0, Repairs = 0, Events = 0;
		for (int Island_ = 0, Guard = 0; Island_ < Tide::Stops && Guard < 20; ++Guard)
		{
			// Every island with a board that was just loaded from the disk.
			FTideBoard B; B.View = FTideBoard::EView::Journey;
			Want(B.bOnTour && B.Tour.Done == Island_ && B.Tour.Now == FStage::Map, "journey: the map is still there after island " + std::to_string(Island_));
			int Lane = -1; for (int L = 0; L < Tide::Lanes; ++L) { if (B.Tour.Open() >> L & 1) Lane = L; }
			const std::string Id = "Stop" + std::to_string(Island_) + "_" + std::to_string(Lane);
			Tap(B, M, P, Id.c_str()); if (B.Tour.Now == FStage::Map) Tap(B, M, P, "TourGo");
			if (B.Tour.Now == FStage::Map) { Want(false, "journey: no way on from island " + std::to_string(Island_)); return; }
			if (B.Tour.Now == FStage::Visit)
			{
				const Tide::Way W = B.Tour.Here().Before;
				(W == Tide::Way::Shop ? Shops : W == Tide::Way::Repair ? Repairs : Events)++;
				if (W == Tide::Way::Shop) B.Tour.Cash = FMath::Max(B.Tour.Cash, 120);
				else { Tap(B, M, P, "TourGo"); Want(B.Tour.Now == FStage::Visit, "journey: something has to be chosen first"); }
				Want(Tap(B, M, P, "Way0") || Tap(B, M, P, "Way1"), "journey: there is something to choose");
				if (W == Tide::Way::Event && B.Tour.Answered < 0) Tap(B, M, P, "Way1");
				if (W == Tide::Way::Shop) Want(B.Tour.Gone == 1, "journey: the first thing is bought");
				Want(Tap(B, M, P, "TourGo"), "journey: and on");
			}
			Want(!B.bSetup && B.bTouring && B.Shared() && B.Game.Map == B.Tour.Here().Map && B.Game.Last() == B.Tour.Here().Waves && B.Game.Life == B.Tour.Lives, "journey: ashore with everything that came along");
			Want(B.Game.Hired() >= 0 && B.Game.Towers[size_t(B.Game.Hired())].Star == 1 && !B.Game.Tune.Gifts && !B.Game.Tune.Shop, "journey: the driver is there, souvenirs and the workshop are not");
			B.Pick(Tide::Kinds); Want(B.Game.Towers[size_t(B.Game.Hired())].Star == 1, "journey: and stays for the whole journey");
			B.Tool = -1; B.Selected = -1;
			{
				const auto At = FindSpots(B.Game, 1);
				if (At.size()) { B.Tool = Tide::Cannon; B.Cursor = At[0]; B.Place(M); }
				B.Game.Wave = 3; B.Game.Life = FMath::Max(B.Tour.Lives - 1, 1); B.Game.Coins = 777; B.Keep();
				const int Stood = B.Game.Built(), Life = B.Game.Life, Full = B.Game.Full;
				FTideBoard R; R.View = FTideBoard::EView::Journey;
				Want(R.Kept == Usually, "journey: the usual game that waits is still the same");
				Want(Tap(R, M, P, "TourGo") && R.bTouring && R.Game.Wave == 3 && R.Game.Coins == 777 && R.Game.Built() == Stood && R.Game.Life == Life && R.Game.Full == Full && R.Game.Taken == R.Tour.Taken, "journey: the island goes on where it was left");
				Want(R.Game.Last() == R.Tour.Here().Waves, "journey: with its own waves");
				R.bSetup = true; R.Update(M, .05f);
				Want(!R.bTouring && R.Kept == Usually && R.View == FTideBoard::EView::Journey, "journey: leaving goes back to the map");
			}
			{ Sign::FPainter Q = P; B.Paint(M, Q); }
			if (Island_ == 0) { B.bPretend = false; }
			B.Game.Skip(B.Game.Last() + 1); B.Game.Wave = B.Game.Last(); B.Game.State = Tide::Phase::Won;
			B.EndStop(M); B.Ended = 3;
			Want(B.Best[B.Game.Map][1] == (B.Game.Map == 0 ? 2 : 0), "journey: no stars for it");
			Want(Tap(B, M, P, "TourOn") && B.bSetup, "journey: the last page leads on");
			B.Update(M, .05f); { Sign::FPainter Q = P; B.Paint(M, Q); }
			++Island_;
			if (Island_ < Tide::Stops) Want(M.Spots.Current.ToString().StartsWith(*FString::Printf(TEXT("Stop%d_"), Island_)), "journey: the map opens on the next island");
			if (Island_ == Tide::Stops)
			{
				Want(B.Tour.Now == FStage::Won && B.ToursWon == 1, "journey: won, and the next step is open");
				Want(Tap(B, M, P, "TourAgain") && !B.bOnTour && B.TourStep == 1, "journey: the next one is harder");
				Want(Tap(B, M, P, "SetOut") && B.Tour.Step == 1, "journey: and can be set out on");
			}
		}
		Want(Shops + Repairs + Events == 6, "journey: something lies before every island but the first");
		{
			FTideBoard B; B.View = FTideBoard::EView::Journey;
			Want(B.ToursWon == 1 && B.bOnTour && B.Tour.Step == 1 && B.Kept == Usually, "journey: all of it comes back from the disk");
			for (int L = 0; L < Tide::Lanes; ++L) if (B.Tour.Now == FStage::Map && (B.Tour.Open() >> L & 1)) B.GoTo(M, L);
			Want(B.bTouring, "journey: the first island has nothing before it");
			B.Game.Life = 0; B.Game.State = Tide::Phase::Lost; B.EndStop(M); B.Ended = 3;
			Want(B.Tour.Now == FStage::Lost && B.Lost.IsEmpty(), "journey: a lost island is the end of it");
			Tap(B, M, P, "TourOn"); B.Update(M, .05f);
			B.Back(M); Want(!B.bOnTour && B.View == FTideBoard::EView::Islands && B.ToursWon == 1, "journey: and back to the islands");
			Want(B.Resume() && !B.bTouring && B.Game.Wave == 4 && B.Driver == 1, "journey: where the usual game still waits");
		}
		// Every event, and both answers on a page.
		{
			FTideBoard B; B.View = FTideBoard::EView::Journey; B.SetOut(M); B.GoTo(M, 1); B.bSetup = true; B.Update(M, .05f);
			for (int E = 0; E < Tide::Meetings; ++E) for (int A = 0; A < 2; ++A)
			{
				B.Tour.Try = E; B.Tour.Now = FStage::Visit; B.Tour.Answered = -1; B.Tour.Cash = 90; B.Tour.Taken = 7; B.Tour.Lives = 9;
				Want(Tap(B, M, P, A ? "Way1" : "Way0") && B.Tour.Answered == A && B.Tour.Lives > 0, std::string("journey: ") + Tide::Encounters[E].Name);
				Sign::FPainter Q = P; B.Paint(M, Q);
			}
		}
	}

	// =========================================================================
	// 8. PUZZLES: the best answer solves it, nothing else of the game gets in, and the stars are kept
	// =========================================================================
	void TestBoardPuzzles()
	{
		SMenuScreens M;
		FSlateWindowElementList Out; FWebGeo Geo;
		Sign::FPainter P(Out, Geo, 0, false);
		Storage.clear();
		const int All = int(Tide::Puzzles.size());
		Want(All == 60, "puzzles: there are sixty");
		FTideBoard B; B.Best[0][1] = 1; B.Shop = Tide::Everything; B.Begin(0, 1, 0, 800); B.Game.Wave = 2; B.Keep(); B.bSetup = true;
		const FString Usually = B.Kept;
		if (!All) return;
		Want(Tap(B, M, P, "Puzzles") && B.View == FTideBoard::EView::Puzzles, "puzzles: a plank leads there");
		Want(B.PuzzleOpen(0) && B.PuzzleOpen(4) && !B.PuzzleOpen(5), "puzzles: five are open at first");
		for (int I = 0; I < All; I += 7)
		{
			FTideBoard::bAll = true;
			B.StartPuzzle(M, I);
			Want(B.Riddle == I && B.Shared() && !B.Game.Built() && B.Game.Hired() < 0, "puzzles: an empty board");
			{ Sign::FPainter Q = P; B.Paint(M, Q); }
			Want(!B.SendPuzzle(M), "puzzles: nobody there, nobody comes");
			for (const Tide::Post& Of : Tide::Puzzles[I].Best)
			{
				if (Of.Merge >= 0) continue;
				B.Tool = Of.Type; B.Cursor = Tide::Puzzles[I].Pads[size_t(Of.Pad)]; B.Place(M);
				B.Tool = -1; B.Selected = int(B.Game.Towers.size())-1;
				for (int K = 0; K < Of.A; ++K) B.Buy(M, 0);
				for (int K = 0; K < Of.B; ++K) B.Buy(M, 1);
			}
			bool bMerged = false; for (const Tide::Post& Of : Tide::Puzzles[I].Best) bMerged |= Of.Merge >= 0;
			if (bMerged) { B.Tried = Tide::Puzzles[I].Best; B.PlanPuzzle(); }
			B.Selected = -1;
			Want(B.Game.Built() == int(Tide::Puzzles[I].Best.size()), "puzzles: the answer to " + std::to_string(I + 1) + " can be built by hand");
			B.Launch(M);
			for (int F = 0; F < 12000 && !B.Game.Finished(); ++F) B.Update(M, 1.f / 30.f);
			Want(B.Game.State == Tide::Phase::Won && B.Solved.IsValidIndex(I) && B.Solved[I] > 0, "puzzles: and solves number " + std::to_string(I + 1));
			B.Ended = 3; { Sign::FPainter Q = P; B.Paint(M, Q); }
			B.Back(M); Want(B.bSetup && B.View == FTideBoard::EView::Puzzles, "puzzles: back to the list");
		}
		FTideBoard::bAll = false;
		Want(B.FreshPuzzle() == 1 && B.Puzzling == 1, "puzzles: after a solved one the list stands at the first that isn't");
		B.Puzzling = 30; B.View = FTideBoard::EView::Islands;
		Want(Tap(B, M, P, "Puzzles") && B.Puzzling == 1, "puzzles: and so it does when the page opens");
		{
			const Tide::Puzzle& Z = Tide::Puzzles[17];
			int Kind = 0; while (!(Z.Kinds >> Kind & 1)) ++Kind;
			FTideBoard::bAll = true; B.StartPuzzle(M, 17);
			B.Tool = -1; while (!B.Game.Towers.empty()) { B.Selected = 0; B.Sell(); }
			Want(B.Game.Coins == Z.Purse && !B.Plans.count(17), "puzzles: selling everything gives everything back");
			B.Tool = Kind; B.Cursor = Z.Pads[1]; B.Place(M); B.Tool = -1; B.Selected = 0; B.Buy(M, 1); B.Buy(M, 1);
			const int Left = B.Game.Coins; B.Selected = -1;
			B.Back(M); Want(B.bSetup && B.Riddle < 0, "puzzles: leaving while planning");
			FTideBoard Later; Later.StartPuzzle(M, 17);
			Want(Later.Game.Towers.size() == 1 && Later.Game.Towers[0].B == 2 && Later.Game.Coins == Left && Left < Z.Purse, "puzzles: the plan stands there again, even after a restart");
			Later.Selected = 0; Later.Sell(); Want(Later.Game.Coins == Z.Purse, "puzzles: and it can be sold in full");
			FTideBoard::bAll = false;
		}
		Want(B.Kept == Usually, "puzzles: the usual game that waits is left alone");
		const int Had = B.PuzzlesWon();
		FTideBoard R; Want(R.PuzzlesWon() == Had && Had > 5, "puzzles: the stars come back from the disk");
	}
}

#include "board_maker.inc"

int main()
{
	TestBoardCareerSaveLoad();
	TestBoardPrizes();
	TestBoardBargains();
	TestBoardUndo();
	TestBoardMergeGoals();
	TestBoardLeaveAndResumeMidWave();
	for (unsigned Seed = 1; Seed <= 4; ++Seed) TestBoardMaker(Seed, 1500);
	TestBoardEvents();
	TestBoardJourney();
	TestBoardPuzzles();
	std::printf("board_stay summary: %d checks passed, %d failed (%d read-only TideBoard findings logged)\n",
		Passed, Failed, Findings);
	return Failed == 0 ? 0 : 1;
}
