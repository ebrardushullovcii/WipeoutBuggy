#include "ModeTrophies.h"
#include "CloudSaves.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "GameData.h"
#include "SafeFile.h"
#include "TideBoard.h"
#include "TideCareer.h"
#include "TripAlbum.h"
#include "TripBook.h"
#include "TripLadders.h"
#include "TripRoute.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "Trophies.h"

namespace ModeTrophiesLocal
{
	using FObj = TSharedPtr<FJsonObject>;
	double Num(const FJsonObject& Of, const FString& Name)
	{
		double V = 0.;
		return Of.TryGetNumberField(Name, V) && FMath::IsFinite(V) ? FMath::Clamp(V, 0., 1.e15) : 0.;
	}
	FObj At(const FJsonObject& Of, const FString& Name) { const FObj* Is = nullptr; return Of.TryGetObjectField(Name, Is) ? *Is : nullptr; }
	TSharedRef<FJsonObject> Open(FJsonObject& Of, const FString& Name)
	{
		if (const FObj Is = At(Of, Name)) return Is.ToSharedRef();
		const TSharedRef<FJsonObject> New = MakeShared<FJsonObject>();
		Of.SetObjectField(Name, New);
		return New;
	}
	TArray<FString> Keys(const FJsonObject& Of) { TArray<FString> Out; for (const auto& One : Of.Values) Out.Add(FString(One.Key)); Out.Sort(); return Out; }
	bool Put(FJsonObject& Mine, const FString& Name, double Was, double Now) { if (Now == Was) return false; Mine.SetNumberField(Name, Now); return true; }
	bool Most(FJsonObject& Mine, const FJsonObject& Theirs, const FString& Name) { const double A = Num(Mine, Name); return Put(Mine, Name, A, FMath::Max(A, Num(Theirs, Name))); }
	/** Every bit that either has. */
	bool Bits(FJsonObject& Mine, const FJsonObject& Theirs, const FString& Name) { const double A = Num(Mine, Name); return Put(Mine, Name, A, double(uint64(A) | uint64(Num(Theirs, Name)))); }
	bool Either(FJsonObject& Mine, const FJsonObject& Theirs, const FString& Name)
	{
		bool a = false, b = false;
		Mine.TryGetBoolField(Name, a); Theirs.TryGetBoolField(Name, b);
		if (a || !b) return false;
		Mine.SetBoolField(Name, true);
		return true;
	}
	int32 Count(double Of) { return int32(FMath::CountBits(uint64(Of))); }
	FObj FileOf(const TCHAR* Name) { FSafeFile File(Name, FSafeFile::IsTest()); FSafeFile::EFound Found; return File.Load(Found); }

	// ---------------------------------------------------------------- Tower Defense

	FString Of(int32 Map, int32 Level, const TCHAR* What) { return FString::Printf(TEXT("%s_%d_%s"), *FString(UTF8_TO_TCHAR(Tide::Islands[Map].Name)).Replace(TEXT(" "), TEXT("")), Level, What); }
	/** Shells from stars, jobs, medals and days, without those that were given. As FTideBoard::ShellsEarned. */
	double Shells(const FJsonObject& T)
	{
		double N = Num(T, TEXT("DayWins")) * Tide::ShellsDay;
		for (int32 I = 0; I < Tide::Maps; ++I)
		{
			for (int32 D = 0; D < Tide::Levels; ++D) N += FMath::Min(Num(T, Of(I, D, TEXT("stars"))), 3.) * Tide::ShellsStar;
			N += Count(Num(T, Of(I, 0, TEXT("jobs")))) * Tide::ShellsJob + Count(Num(T, Of(I, 0, TEXT("medals")))) * Tide::ShellsMedal;
		}
		return N;
	}
	FObj TideFile;
	const FJsonObject& TideNow() { if (!TideFile) TideFile = FileOf(TEXT("Tide")); return *TideFile; }

	void TideNumbers(FTrophyNumbers& N)
	{
		const FJsonObject& T = TideNow();
		double Won = 0, Storm = 0, Stars = 0, Jobs = 0, Medals = 0;
		for (int32 I = 0; I < Tide::Maps; ++I)
		{
			double Best = 0;
			for (int32 D = 0; D < Tide::Levels; ++D)
			{
				const double S = FMath::Min(Num(T, Of(I, D, TEXT("stars"))), 3.);
				Stars += S; Best = FMath::Max(Best, S);
				if (D == Tide::Levels - 1) Storm += S > 0.;
			}
			Won += Best > 0.;
			Jobs += Count(Num(T, Of(I, 0, TEXT("jobs")))); Medals += Count(Num(T, Of(I, 0, TEXT("medals"))));
		}
		bool bGnome = false;
		T.TryGetBoolField(TEXT("Gnorman"), bGnome);
		N.Put("TideIslands", Won, Tide::Maps); N.Put("TideStorms", Storm, Tide::Maps); N.Put("TideStars", Stars, Tide::Maps * Tide::Levels * 3);
		N.Put("TideJobs", Jobs, Tide::Maps * Tide::JobsEach); N.Put("TideMedals", Medals);
		N.Put("TideDays", Num(T, TEXT("DayWins"))); N.Put("TideDayStreak", Num(T, TEXT("DayLongest")));
		N.Put("TideMerges", Count(Num(T, TEXT("Glued"))), Tide::Merges); N.Put("TideLegends", Count(Num(T, TEXT("Crowned"))), Tide::Kinds);
		N.Put("TideGnorman", bGnome);
	}

	// ---------------------------------------------------------------- Road Trip

	void BookNumbers(FTrophyNumbers& N)
	{
		const FTripBook& Book = FTripBook::Get();
		for (const TCHAR* What : { TEXT("Trips"), TEXT("Wins"), TEXT("Bosses"), TEXT("Kills"), TEXT("Thieves") }) N.Put(FName(*(FString(TEXT("Trip")) + What)), Book.Total(What));
		N.Put("TripKilometres", Book.Total("Metres") / 1000.);
		N.Put("TripMinutes", Book.Best("Minutes"));
		double Done = 0, Hardest = 0, Goals = 0, Dares = 0, AllDares = 0;
		const auto& Routes = TripRoutes::All(); const auto& Levels = TripRoutes::Levels();
		for (const auto& R : Routes)
		{
			bool bAny = false;
			for (const auto& L : Levels) bAny |= Book.Finished(R.Name, L.Name);
			Done += bAny;
			Hardest += Levels.Num() && Book.Finished(R.Name, Levels.Last().Name);
		}
		const TArray<FTripGoal> All = Book.Goals();
		for (const FTripGoal& G : All) { Goals += G.bDone; if (G.Kind == "Trophy") { ++AllDares; Dares += G.bDone; } }
		N.Put("TripRoutes", Done, Routes.Num()); N.Put("TripHardest", Hardest, Routes.Num());
		N.Put("TripChallenges", Goals, All.Num()); N.Put("TripDares", Dares, AllDares);
		int32 Found = 0, Of_ = 0;
		TripAlbum::Count(Found, Of_);
		N.Put("TripAlbum", Found, Of_);
	}

	/** All gas money ever earned: what is left, and what the shop has got. */
	const TCHAR* const Earned = TEXT("money");
	double Spent(const FJsonObject& B)
	{
		double Sum = 0.;
		if (const FObj Paid = At(B, TEXT("Paid"))) for (const FString& K : Keys(*Paid)) Sum += Num(*Paid, K);
		// The shop writes down what upgrades have cost, but not cars.
		if (const FObj Bought = At(B, TEXT("Bought")))
			TripTables::Read(TEXT("trip_cars.csv"), [&](const FDataRow& R) { if (Num(*Bought, TEXT("Car.") + R.Cells[0]) > 0.) Sum += R.Num("Price"); }); // the table's own price: with F1's the sum would change along with the switch
		return Sum;
	}
	void EachSum(const FJsonObject& B, TFunctionRef<void(const FString&, double)> Do)
	{
		Do(Earned, Num(B, TEXT("Money")) + Spent(B));
		for (const TCHAR* Part : { TEXT("Totals"), TEXT("CarWins") }) if (const FObj All = At(B, Part)) for (const FString& K : Keys(*All)) Do(FString(Part) + TEXT(".") + K, Num(*All, K));
	}
	double Shared(const FJsonObject& B, const FString& Name, const FString& NotOf)
	{
		double Sum = 0.;
		if (const FObj Cloud = At(B, TEXT("Cloud"))) if (const FObj Shares = At(*Cloud, TEXT("Shares")))
			for (const FString& Who : Keys(*Shares)) if (const FObj One = At(*Shares, Who); One && Who != NotOf) Sum += Num(*One, Name);
		return Sum;
	}

	/** Takes in a letter. The file first, because the book keeps what it doesn't know, such as the shares, only from there. */
	void ReadBook(const FJsonObject& Theirs)
	{
		if (FSafeFile::IsTest()) return;
		FTripBook& Book = FTripBook::Get();
		FSafeFile File(TEXT("RoadTripBook"), false);
		FSafeFile::EFound Found;
		const TSharedRef<FJsonObject> Mine = File.Load(Found);
		if (!FModeTrophies::MergeBook(*Mine, Theirs, FCloudSaves::Get().Device())) return;
		if (File.Save(Mine)) { Book.Read(FSafeFile::MakeText(Mine)); TripLadders::Settle(); }
	}
	/** The board writes its file anew every time. So how often the workshop was taken back stands in a small file beside it. */
	void StampTide(FJsonObject& Mine, bool bAsItIs = false)
	{
		FSafeFile File(TEXT("TideCloud"), false);
		FSafeFile::EFound Found;
		const TSharedRef<FJsonObject> Mark = File.Load(Found);
		const double Before = Num(*Mark, TEXT("Shop")), Now = Num(Mine, TEXT("Shop"));
		if (bAsItIs) Mark->SetNumberField(TEXT("ShopRound"), Num(Mine, TEXT("ShopRound")));
		else
		{
			bool bBack = false;
			for (int32 I = 0; I < Tide::Benches; ++I) bBack |= Tide::Bought(Tide::Work(Now), I) < Tide::Bought(Tide::Work(Before), I);
			if (bBack) Mark->SetNumberField(TEXT("ShopRound"), Num(*Mark, TEXT("ShopRound")) + 1.);
			Mine.SetNumberField(TEXT("ShopRound"), Num(*Mark, TEXT("ShopRound")));
			if (Before == Now) return;
		}
		Mark->SetNumberField(TEXT("Shop"), Now);
		File.Save(Mark);
	}
	void ReadTide(const FJsonObject& Theirs)
	{
		// Somebody is playing. The board would write over it, and the letter is still there when they come back to the title.
		if (FSafeFile::IsTest() || FTideBoard::Live) return;
		FSafeFile File(TEXT("Tide"), false);
		FSafeFile::EFound Found;
		const TSharedRef<FJsonObject> Mine = File.Load(Found);
		StampTide(*Mine);
		if (!FModeTrophies::MergeTide(*Mine, Theirs) || !File.Save(Mine)) return;
		StampTide(*Mine, true);
		TideFile.Reset();
	}

	struct FJoins
	{
		FJoins()
		{
			FTrophies::Provide("TowerDefense", TideNumbers);
			FTrophies::Provide("RoadTrip", BookNumbers);
			FCloudSaves::Provide("TowerDefense", []() -> FObj
			{
				if (FSafeFile::IsTest() || TideNow().Values.Num() < 2) return nullptr;
				StampTide(*TideFile);
				return TideFile;
			}, ReadTide);
			FCloudSaves::Provide("RoadTrip", []() -> FObj
			{
				if (FSafeFile::IsTest()) return nullptr;
				FSafeFile File(TEXT("RoadTripBook"), false);
				FSafeFile::EFound Found;
				const TSharedRef<FJsonObject> B = File.Load(Found);
				if (!At(*B, TEXT("Totals"))) return nullptr;
				// What was paid is remembered, or nobody would notice later that it was taken back.
				if (FModeTrophies::StampBook(*B, FCloudSaves::Get().Device())) File.Save(B);
				return B;
			}, ReadBook);
		}
	};
	static FJoins Joins;
}

using namespace ModeTrophiesLocal;

void FModeTrophies::Saved()
{
	TideFile.Reset();
	FTrophies::Get().Look();
}

bool FModeTrophies::MergeTide(FJsonObject& Mine, const FJsonObject& Theirs)
{
	bool bAny = false;
	const auto Did = [&bAny](bool b) { bAny |= b; };
	for (const TCHAR* N : { TEXT("Met"), TEXT("Glued"), TEXT("Crowned"), TEXT("Learned") }) Did(Bits(Mine, Theirs, N));
	for (const TCHAR* N : { TEXT("Crew"), TEXT("Gifted"), TEXT("DayLongest"), TEXT("DayWins") }) Did(Most(Mine, Theirs, N));
	for (const TCHAR* N : { TEXT("Drove"), TEXT("Gnorman") }) Did(Either(Mine, Theirs, N));
	for (int32 I = 0; I < Tide::Maps; ++I)
	{
		for (const TCHAR* N : { TEXT("jobs"), TEXT("medals") }) Did(Bits(Mine, Theirs, Of(I, 0, N)));
		for (int32 D = 0; D < Tide::Levels; ++D) for (const TCHAR* N : { TEXT("stars"), TEXT("wave") }) Did(Most(Mine, Theirs, Of(I, D, N)));
	}
	// The days in a row belong to the last day that was won.
	const double Day = Num(Mine, TEXT("DayLast")), DayThere = Num(Theirs, TEXT("DayLast"));
	if (DayThere > Day) { Mine.SetNumberField(TEXT("DayLast"), DayThere); Mine.SetNumberField(TEXT("DayRow"), Num(Theirs, TEXT("DayRow"))); Did(true); }
	else if (DayThere == Day) Did(Most(Mine, Theirs, TEXT("DayRow")));
	// How many of each rider were beaten, in one line.
	FString A, B;
	Mine.TryGetStringField(TEXT("Beaten"), A); Theirs.TryGetStringField(TEXT("Beaten"), B);
	TArray<FString> Left, Right;
	A.ParseIntoArray(Left, TEXT(",")); B.ParseIntoArray(Right, TEXT(","));
	FString Both;
	for (int32 I = 0; I < FMath::Min(FMath::Max(Left.Num(), Right.Num()), 200); ++I)
		Both += FString::Printf(TEXT("%s%d"), I ? TEXT(",") : TEXT(""), FMath::Max3(Left.IsValidIndex(I) ? FCString::Atoi(*Left[I]) : 0, Right.IsValidIndex(I) ? FCString::Atoi(*Right[I]) : 0, 0));
	if (Right.Num() && Both != A) { Mine.SetStringField(TEXT("Beaten"), Both); Did(true); }
	// The workshop: the further step of every bench. All of it can be taken back, and then the other one's steps are from before that.
	const double Round = Num(Mine, TEXT("ShopRound")), RoundThere = Num(Theirs, TEXT("ShopRound"));
	const Tide::Work Was = Tide::Work(Num(Mine, TEXT("Shop"))) & Tide::Everything, There = Tide::Work(Num(Theirs, TEXT("Shop"))) & Tide::Everything;
	Tide::Work Now = RoundThere > Round ? There : Was;
	if (RoundThere > Round) { Mine.SetNumberField(TEXT("ShopRound"), RoundThere); Did(true); }
	else if (RoundThere == Round) for (int32 I = 0; I < Tide::Benches; ++I) Now = Tide::With(Now, I, FMath::Max(Tide::Bought(Was, I), Tide::Bought(There, I)));
	if (Now != Was) { Mine.SetNumberField(TEXT("Shop"), double(Now)); Did(true); }
	// Both may have spent the same shells on different things. Then they're given those that are missing, instead of taking a step away.
	const double Owes = Tide::Spent(Now) - Shells(Mine) - Num(Mine, TEXT("Gifted"));
	if (Owes > 0.) { Mine.SetNumberField(TEXT("Gifted"), Num(Mine, TEXT("Gifted")) + Owes); Did(true); }
	return bAny;
}

bool FModeTrophies::StampBook(FJsonObject& Mine, const FString& Me)
{
	const TSharedRef<FJsonObject> Cloud = Open(Mine, TEXT("Cloud"));
	// A save that was copied here from another computer brings its name along. That part stays the other one's.
	FString Was;
	if (!Cloud->TryGetStringField(TEXT("Me"), Was) || Was.IsEmpty()) Was = Me;
	const TSharedRef<FJsonObject> Shares = Open(*Cloud, TEXT("Shares"));
	for (const FString& Who : { Was, Me })
	{
		const TSharedRef<FJsonObject> Own = Open(*Shares, Who);
		TMap<FString, double> New;
		EachSum(Mine, [&](const FString& Name, double V) { New.Add(Name, FMath::Max(V - Shared(Mine, Name, Who), 0.)); });
		for (const auto& One : New) if (One.Value > 0. || Own->HasField(One.Key)) Own->SetNumberField(One.Key, One.Value);
		if (Was == Me) break;
	}
	Cloud->SetStringField(TEXT("Me"), Me);
	// The shop can take all upgrades back. Another computer still has them, and would bring them along again. So every time counts as a new round of buying.
	const TSharedRef<FJsonObject> Before = Open(*Cloud, TEXT("Paid")), Paid = Open(Mine, TEXT("Paid")), Now = MakeShared<FJsonObject>();
	bool bBack = false, bNew = false;
	for (const FString& K : Keys(*Before)) bBack |= Num(*Paid, K) < Num(*Before, K);
	for (const FString& K : Keys(*Paid)) { bNew |= Num(*Paid, K) != Num(*Before, K); Now->SetNumberField(K, Num(*Paid, K)); }
	if (bBack) Cloud->SetNumberField(TEXT("Round"), Num(*Cloud, TEXT("Round")) + 1.);
	Cloud->SetObjectField(TEXT("Paid"), Now);
	return bBack || bNew;
}

bool FModeTrophies::MergeBook(FJsonObject& Mine, const FJsonObject& Theirs, const FString& Me)
{
	const bool bEmpty = !At(Mine, TEXT("Totals"));
	StampBook(Mine, Me);
	bool bAny = false;
	const auto Did = [&bAny](bool b) { bAny |= b; };
	const TSharedRef<FJsonObject> Shares = Open(*Open(Mine, TEXT("Cloud")), TEXT("Shares"));
	if (const FObj Cloud = At(Theirs, TEXT("Cloud"))) if (const FObj There = At(*Cloud, TEXT("Shares")))
		for (const FString& Who : Keys(*There)) if (const FObj From = At(*There, Who)) { const TSharedRef<FJsonObject> Into = Open(*Shares, Who); for (const FString& N : Keys(*From)) Did(Most(*Into, *From, N)); }

	const TSharedRef<FJsonObject> Ours = Open(Mine, TEXT("Cloud"));
	const FObj TheirCloud = At(Theirs, TEXT("Cloud")), TheirPaid = At(Theirs, TEXT("Paid"));
	const double Round = Num(*Ours, TEXT("Round")), RoundThere = TheirCloud ? Num(*TheirCloud, TEXT("Round")) : 0.;
	if (RoundThere > Round)
	{
		const TSharedRef<FJsonObject> Bought = Open(Mine, TEXT("Bought"));
		for (const FString& K : Keys(*Open(Mine, TEXT("Paid")))) Bought->RemoveField(K);
		Mine.SetObjectField(TEXT("Paid"), MakeShared<FJsonObject>());
		Ours->SetNumberField(TEXT("Round"), RoundThere);
		Did(true);
	}
	if (const FObj From = At(Theirs, TEXT("Bought")))
	{
		const TSharedRef<FJsonObject> Into = Open(Mine, TEXT("Bought"));
		for (const FString& N : Keys(*From)) if (RoundThere >= Round || !TheirPaid || !TheirPaid->HasField(N)) Did(Most(*Into, *From, N));
	}
	if (TheirPaid && RoundThere >= Round) { const TSharedRef<FJsonObject> Into = Open(Mine, TEXT("Paid")); for (const FString& N : Keys(*TheirPaid)) Did(Most(*Into, *TheirPaid, N)); }
	for (const TCHAR* Part : { TEXT("Bests"), TEXT("CarBest") })
		if (const FObj From = At(Theirs, Part)) { const TSharedRef<FJsonObject> Into = Open(Mine, Part); for (const FString& N : Keys(*From)) Did(Most(*Into, *From, N)); }
	// Everything that was reached and found. What is packed, worn or only counts for the next letter stays as it is on each computer.
	static const TCHAR* const Reached[] = { TEXT("Ladder."), TEXT("Recipe."), TEXT("Detour."), TEXT("Stamp."), TEXT("Day@"), TEXT("Week@"), TEXT("Mix@"), TEXT("LapBest."), TEXT("LapRoute."), TEXT("Secret.Done."), TEXT("Secret.Seen."), TEXT("Plate.Given."), TEXT("Letter.Done.") };
	const auto IsReached = [](const FString& N) { for (const TCHAR* Front : Reached) if (N.StartsWith(Front)) return true; return false; };
	if (const FObj From = At(Theirs, TEXT("Notes"))) { const TSharedRef<FJsonObject> Into = Open(Mine, TEXT("Notes")); for (const FString& N : Keys(*From)) if (bEmpty || IsReached(N)) Did(Most(*Into, *From, N)); }
	for (const TCHAR* Part : { TEXT("Done"), TEXT("Tricks") })
	{
		// The book writes both as { "Name": 1 }.
		if (const FObj From = At(Theirs, Part)) { const TSharedRef<FJsonObject> Into = Open(Mine, Part); for (const FString& N : Keys(*From)) Did(Most(*Into, *From, N)); }
	}
	// 1: this book is from before most cards had to be found, and keeps them all.
	if (const double Hand = Num(Theirs, TEXT("Hand")); Hand > 0. && (bEmpty || (Hand == 1. && Num(Mine, TEXT("Hand")) != 1.))) { Mine.SetNumberField(TEXT("Hand"), Hand); Did(true); }
	if (bEmpty) for (const TCHAR* N : { TEXT("Car"), TEXT("Driver"), TEXT("Weapon"), TEXT("Badge"), TEXT("Route"), TEXT("Level") }) if (FString S; Theirs.TryGetStringField(N, S)) Mine.SetStringField(N, S);

	// The sums, now that everything is there that money was spent on.
	TSet<FString> Names;
	for (const FString& Who : Keys(*Shares)) if (const FObj One = At(*Shares, Who)) for (const FString& N : Keys(*One)) Names.Add(N);
	for (const FString& N : Names)
		for (const TCHAR* Part : { TEXT("Totals"), TEXT("CarWins") }) if (FString K = N; K.RemoveFromStart(FString(Part) + TEXT("."))) Open(Mine, Part)->SetNumberField(K, Shared(Mine, N, FString()));
	Mine.SetNumberField(TEXT("Money"), FMath::Max(Shared(Mine, Earned, FString()) - Spent(Mine), 0.));
	Ours->SetObjectField(TEXT("Paid"), MakeShared<FJsonObject>());
	StampBook(Mine, Me);
	return bAny;
}
