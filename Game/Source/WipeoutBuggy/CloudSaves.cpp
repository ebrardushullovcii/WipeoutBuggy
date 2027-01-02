#include "CloudSaves.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "GameData.h"
#include "HAL/PlatformProcess.h"
#include "HAL/PlatformTime.h"
#include "Misc/Crc.h"
#include "Misc/Guid.h"
#include "Newcomers.h"
#include "Profile.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "SafeFile.h"
#include "SaveSteps.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Stores.h"
#include "TankHats.h"
#include "Trophies.h"

namespace
{
	/** What a letter looks like. Another number only when older games can't read it any more. */
	constexpr int32 LetterVersion = 1;
	using FObj = TSharedPtr<FJsonObject>;

	FObj At(const FJsonObject& Of, const FString& Name)
	{
		const FObj* Is = nullptr;
		return Of.TryGetObjectField(Name, Is) ? *Is : nullptr;
	}
	TSharedRef<FJsonObject> Open(FJsonObject& Of, const FString& Name)
	{
		if (const FObj Is = At(Of, Name)) return Is.ToSharedRef();
		const TSharedRef<FJsonObject> New = MakeShared<FJsonObject>();
		Of.SetObjectField(Name, New);
		return New;
	}
	double NumIn(const FJsonObject& Of, const FString& Name)
	{
		double V = 0.;
		return Of.TryGetNumberField(Name, V) && FMath::IsFinite(V) ? FMath::Clamp(V, 0., 1.e15) : 0.;
	}
	double Num(const FObj& Of, const FString& Name) { return Of ? NumIn(*Of, Name) : 0.; }
	bool Flag(const FObj& Of, const FString& Name) { bool b = false; return Of && Of->TryGetBoolField(Name, b) && b; }
	TArray<FString> Words(const FObj& Of, const FString& Name)
	{
		TArray<FString> Out;
		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		FString S;
		if (Of && Of->TryGetArrayField(Name, List)) for (const TSharedPtr<FJsonValue>& V : *List) if (V && V->Type == EJson::String && V->TryGetString(S) && !S.IsEmpty() && S.Len() < NAME_SIZE) Out.AddUnique(S);
		return Out;
	}
	TArray<FString> Keys(const FObj& Of) { TArray<FString> Out; if (Of) for (const auto& One : Of->Values) Out.Add(FString(One.Key)); Out.Sort(); return Out; }
	FObj Parsed(const FString& Text) { FObj O; return FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), O) ? O : nullptr; }
	FObj CopyOf(const FJsonObject& O)
	{
		const TSharedRef<FJsonObject> Shallow = MakeShared<FJsonObject>();
		Shallow->Values = O.Values;
		const FObj Copy = Parsed(FSafeFile::MakeText(Shallow));
		// A whole file gets the number of its version written in. A part of one has none.
		if (Copy && !O.HasField(TEXT("version"))) Copy->RemoveField(TEXT("version"));
		return Copy;
	}

	// ---- the four ways two saves become one. Each says whether Mine has changed
	bool Most(FJsonObject& Mine, const FObj& Theirs, const FString& Name)
	{
		const double A = NumIn(Mine, Name), B = Num(Theirs, Name);
		if (B <= A) return false;
		Mine.SetNumberField(Name, B);
		return true;
	}
	bool Either(FJsonObject& Mine, const FObj& Theirs, const FString& Name)
	{
		bool b = false;
		if (!Flag(Theirs, Name) || (Mine.TryGetBoolField(Name, b) && b)) return false;
		Mine.SetBoolField(Name, true);
		return true;
	}
	bool Both(FJsonObject& Mine, const FObj& Theirs, const FString& Name)
	{
		const TArray<FString> New = Words(Theirs, Name);
		if (New.IsEmpty()) return false;
		TArray<TSharedPtr<FJsonValue>> All;
		const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
		if (Mine.TryGetArrayField(Name, List)) All = *List;
		TSet<FString> Has;
		FString S;
		for (const TSharedPtr<FJsonValue>& V : All) if (V && V->TryGetString(S)) Has.Add(S);
		bool bAny = false;
		for (const FString& N : New) if (!Has.Contains(N)) { All.Add(MakeShared<FJsonValueString>(N)); bAny = true; }
		if (bAny) Mine.SetArrayField(Name, All);
		return bAny;
	}

	// ---- what adds up
	const TCHAR* const Totals[] = { TEXT("rounds"), TEXT("wins"), TEXT("surfers"), TEXT("flips"), TEXT("endlessPaid"), TEXT("pointsEarned"), TEXT("seconds") };
	/** Drivers who want a sum over all rounds. The others want one good round, and there the better one counts. */
	const TCHAR* const Sums[] = { TEXT("ProfessorPuddle"), TEXT("SirFloats"), TEXT("Pinchy"), TEXT("ScaredyCrow"), TEXT("BellaForte"), TEXT("CaptainJetlag"), TEXT("Brrnard") };
	bool IsSum(const FString& Driver) { for (const TCHAR* N : Sums) if (Driver == N) return true; return false; }
	/** All points ever earned here: what is in the bank, and what the garage has cost. */
	const TCHAR* const Gross = TEXT("points");

	/** What the Race club counts up. See docs/race-club.md. */
	const TCHAR* const ClubCounts[] = { TEXT("count.races"), TEXT("count.wins"), TEXT("count.cups"), TEXT("count.days") };
	FObj ClubPart(const FJsonObject& P, const TCHAR* Part) { const FObj Club = At(P, TEXT("raceClub")); return Club ? At(*Club, Part) : nullptr; }

	/** Every sum of a save, by the name it has among the shares. */
	void EachSum(const FJsonObject& P, TFunctionRef<void(const FString&, double)> Do)
	{
		Do(Gross, FMath::Max(NumIn(P, TEXT("points")), 0.) + UProfile::CostOf(P));
		const FObj All = At(P, TEXT("totals")), Tried = At(P, TEXT("challenges"));
		for (const TCHAR* N : Totals) Do(FString(TEXT("totals.")) + N, Num(All, N));
		for (const TCHAR* N : Sums) Do(FString(TEXT("challenges.")) + N, Num(Tried, N));
		if (const FObj Marks = ClubPart(P, TEXT("marks"))) for (const TCHAR* N : ClubCounts) Do(FString(TEXT("raceClub.")) + N, Num(Marks, N));
	}

	/** The Race club: the better of every mark and the faster of every trial. A cup that is being driven stays on its own device. */
	bool MergeClub(FJsonObject& Mine, const FJsonObject& Theirs)
	{
		bool bAny = false;
		const auto Lower = [&bAny](FJsonObject& Into, const FObj& From, const FString& Name)
		{
			const double A = NumIn(Into, Name), B = Num(From, Name);
			if (B > 0. && (A <= 0. || B < A)) { Into.SetNumberField(Name, B); bAny = true; }
		};
		if (const FObj From = ClubPart(Theirs, TEXT("trials"))) { const TSharedRef<FJsonObject> Into = Open(*Open(Mine, TEXT("raceClub")), TEXT("trials")); for (const FString& N : Keys(From)) Lower(*Into, From, N); }
		const FObj From = ClubPart(Theirs, TEXT("marks"));
		if (!From) return bAny;
		const TSharedRef<FJsonObject> Into = Open(*Open(Mine, TEXT("raceClub")), TEXT("marks"));
		// Today's race belongs to its day.
		const TCHAR* const Of[] = { TEXT("daily.place"), TEXT("daily.time") };
		const double Day = NumIn(*Into, TEXT("daily.day")), DayThere = Num(From, TEXT("daily.day"));
		if (DayThere > Day) { Into->SetNumberField(TEXT("daily.day"), DayThere); for (const TCHAR* N : Of) Into->SetNumberField(N, Num(From, N)); bAny = true; }
		else if (DayThere == Day) for (const TCHAR* N : Of) Lower(*Into, From, N);
		// Whether somebody drove the cup with upgrades belongs to the cup, and that one stays here.
		for (const FString& N : Keys(From)) if (!N.StartsWith(TEXT("count.")) && N != Of[0] && N != Of[1] && N != TEXT("shoes")) bAny |= Most(*Into, From, N);
		return bAny;
	}
	struct FMode { TFunction<TSharedPtr<FJsonObject>()> Write; TFunction<void(const FJsonObject&)> Read; };
	TMap<FName, FMode>& Modes() { static TMap<FName, FMode> Map; return Map; }

	double ShareOf(const FJsonObject& P, const FString& Name, const FString& NotOf)
	{
		double Sum = 0.;
		if (const FObj Cloud = At(P, TEXT("cloud"))) if (const FObj Shares = At(*Cloud, TEXT("shares")))
			for (const FString& Device : Keys(Shares)) if (Device != NotOf) Sum += Num(At(*Shares, Device), Name);
		return Sum;
	}
}

void FCloudSaves::Provide(FName Mode, TFunction<TSharedPtr<FJsonObject>()> Write, TFunction<void(const FJsonObject&)> Read) { Modes().Add(Mode, { MoveTemp(Write), MoveTemp(Read) }); }

int32 FCloudSaves::EraOf(const FJsonObject& P) { const FObj Cloud = At(P, TEXT("cloud")); return FMath::Max(int32(FMath::Min(Num(Cloud, TEXT("era")), 1000000.)), 1); }

int32 FCloudSaves::PlayedElsewhere(const FJsonObject& P)
{
	const FObj Cloud = At(P, TEXT("cloud"));
	FString Me;
	if (!Cloud || !Cloud->TryGetStringField(TEXT("me"), Me)) return 0;
	return int32(FMath::Min(ShareOf(P, TEXT("totals.rounds"), Me) + ShareOf(P, TEXT("totals.endlessPaid"), Me), 100000000.));
}

bool FCloudSaves::IsEmpty(const FJsonObject& P)
{
	bool bAny = false;
	EachSum(P, [&bAny](const FString&, double V) { bAny |= V > 0.; });
	if (bAny || Keys(At(P, TEXT("records"))).Num()) return false;
	const FObj Owned = At(P, TEXT("unlocked"));
	for (const FString& Kind : Keys(Owned)) if (Words(Owned, Kind).Num()) return false;
	return true;
}

void FCloudSaves::Stamp(FJsonObject& Mine, const FString& Me)
{
	const TSharedRef<FJsonObject> Cloud = Open(Mine, TEXT("cloud"));
	Cloud->SetNumberField(TEXT("era"), EraOf(Mine));
	// A save that was copied here from another computer brings its name along. That part stays the other one's.
	FString Was;
	if (!Cloud->TryGetStringField(TEXT("me"), Was) || Was.IsEmpty()) Was = Me;
	const TSharedRef<FJsonObject> Shares = Open(*Cloud, TEXT("shares"));
	for (const FString& Who : { Was, Me })
	{
		const TSharedRef<FJsonObject> Own = Open(*Shares, Who);
		TMap<FString, double> New;
		EachSum(Mine, [&](const FString& Name, double V) { New.Add(Name, FMath::Max(V - ShareOf(Mine, Name, Who), 0.)); });
		for (const auto& One : New) Own->SetNumberField(One.Key, One.Value);
		if (Was == Me) break;
	}
	Cloud->SetStringField(TEXT("me"), Me);
}

bool FCloudSaves::Merge(FJsonObject& Mine, const FJsonObject& Theirs, const FString& Me)
{
	const bool bEmpty = IsEmpty(Mine);
	Stamp(Mine, Me);
	bool bAny = false;
	const auto Did = [&bAny](bool b) { bAny |= b; };

	// The sums first. Everyone's own part only ever grows, so the larger number is the newer one, also for this computer if it has lost its save.
	const TSharedRef<FJsonObject> Shares = Open(*Open(Mine, TEXT("cloud")), TEXT("shares"));
	if (const FObj Cloud = At(Theirs, TEXT("cloud"))) if (const FObj Others_ = At(*Cloud, TEXT("shares")))
		for (const FString& Device : Keys(Others_))
		{
			const FObj From = At(*Others_, Device);
			const TSharedRef<FJsonObject> Into = Open(*Shares, Device);
			for (const FString& Name : Keys(From)) Did(Most(*Into, From, Name));
		}

	// What somebody has
	const TSharedRef<FJsonObject> Owned = Open(Mine, TEXT("unlocked"));
	const FObj HasThere = At(Theirs, TEXT("unlocked"));
	const FObj There = CopyOf(Theirs);
	// Cars that came along from another mode cost nothing. Where one of the two did pay for it, that's what counts, or the points would come back.
	TSet<FString> Paid;
	const auto Pays = [&Paid](const FObj& Cars, const FObj& Whole)
	{
		const TArray<FString> Free = Words(Whole, TEXT("crossed"));
		for (const FString& N : Words(Cars, TEXT("cars"))) if (!Free.Contains(N)) Paid.Add(N);
	};
	Pays(Owned, CopyOf(Mine)); Pays(HasThere, There);
	for (const FString& Kind : Keys(HasThere)) Did(Both(*Owned, HasThere, Kind));
	for (const TCHAR* N : { TEXT("racesWon"), TEXT("stickers") }) Did(Both(Mine, There, N));
	{
		const TArray<FString> Was = Words(CopyOf(Mine), TEXT("crossed"));
		TArray<FString> Free = Was;
		for (const FString& N : Words(There, TEXT("crossed"))) Free.AddUnique(N);
		Free.RemoveAll([&Paid](const FString& N) { return Paid.Contains(N); });
		if (Free != Was)
		{
			TArray<TSharedPtr<FJsonValue>> All;
			for (const FString& N : Free) All.Add(MakeShared<FJsonValueString>(N));
			Mine.SetArrayField(TEXT("crossed"), All); Did(true);
		}
	}
	if (const FObj Cars = At(Theirs, TEXT("garage")))
		for (const FString& Car : Keys(Cars)) if (const FObj Levels = At(*Cars, Car))
			for (const FString& Part : Keys(Levels)) Did(Most(*Open(*Open(Mine, TEXT("garage")), Car), Levels, Part));
	if (const FObj Extra = At(Theirs, TEXT("endless"))) for (const FString& Map : Keys(Extra)) Did(Most(*Open(Mine, TEXT("endless")), Extra, Map));
	if (const FObj Maps = At(Theirs, TEXT("records")))
		for (const FString& Map : Keys(Maps)) if (const FObj Hard = At(*Maps, Map))
			for (const FString& Level : Keys(Hard)) if (const FObj R = At(*Hard, Level))
			{
				const TSharedRef<FJsonObject> Mine_ = Open(*Open(*Open(Mine, TEXT("records")), Map), Level);
				Did(Either(*Mine_, R, TEXT("won")));
				// The best wave and time belong to how many waves the map had. More waves are the newer rules.
				const double Of = Num(Mine_, TEXT("ofWaves")), OfThere = Num(R, TEXT("ofWaves"));
				if (OfThere > Of) { for (const TCHAR* N : { TEXT("ofWaves"), TEXT("bestWave"), TEXT("bestSeconds") }) Mine_->SetNumberField(N, Num(R, N)); Did(true); }
				else if (OfThere == Of)
				{
					Did(Most(*Mine_, R, TEXT("bestWave")));
					const double T = Num(Mine_, TEXT("bestSeconds")), TThere = Num(R, TEXT("bestSeconds"));
					if (TThere > 0. && (T <= 0. || TThere < T)) { Mine_->SetNumberField(TEXT("bestSeconds"), TThere); Did(true); }
				}
			}
	if (const FObj Tried = At(Theirs, TEXT("challenges"))) for (const FString& Driver : Keys(Tried))
		if (!IsSum(Driver)) Did(Most(*Open(Mine, TEXT("challenges")), Tried, Driver));

	// The gentler first hour. A save from before it plays as always, and two of them have what either has done.
	const FObj Start = At(Mine, TEXT("firstHour")), StartThere = At(Theirs, TEXT("firstHour"));
	if (!IsEmpty(Theirs))
	{
		if (bEmpty) { if (StartThere) Mine.SetObjectField(TEXT("firstHour"), CopyOf(*StartThere)); else Mine.RemoveField(TEXT("firstHour")); }
		else if (Start && !StartThere) { Mine.RemoveField(TEXT("firstHour")); Did(true); }
		else if (Start && StartThere)
		{
			for (const TCHAR* N : { TEXT("shortRoundDone"), TEXT("tutorialOffered"), TEXT("tutorialSkipped") }) Did(Either(*Start, StartThere, N));
			for (const TCHAR* N : { TEXT("shortRounds"), TEXT("easyTips") }) Did(Most(*Start, StartThere, N));
		}
	}
	Did(Either(Mine, There, TEXT("finishTipSeen")));
	const int32 Lessons = int32(NumIn(Mine, TEXT("buildLessons"))), All = Lessons | int32(FMath::Min(Num(There, TEXT("buildLessons")), 255.));
	if (All != Lessons) { Mine.SetNumberField(TEXT("buildLessons"), All); Did(true); }

	// The last choice and the towers for each map are habits of this computer. A new one starts with those of the other.
	if (const FObj Last = At(Theirs, TEXT("lastChoice")); Last && bEmpty) Mine.SetObjectField(TEXT("lastChoice"), CopyOf(*Last));
	if (const FObj Teams = At(Theirs, TEXT("towersByMap")))
		for (const FString& Map : Keys(Teams)) if (const TSharedRef<FJsonObject> Mine_ = Open(Mine, TEXT("towersByMap")); !Mine_->HasField(Map)) { Mine_->SetField(Map, Teams->TryGetField(Map)); Did(true); }

	Did(MergeClub(Mine, Theirs));

	// And the sums again, now that everything is there that points were spent on.
	const TSharedRef<FJsonObject> Sum = Open(Mine, TEXT("totals")), Tried_ = Open(Mine, TEXT("challenges"));
	for (const TCHAR* N : Totals) Sum->SetNumberField(N, ShareOf(Mine, FString(TEXT("totals.")) + N, FString()));
	for (const TCHAR* N : Sums) if (const double V = ShareOf(Mine, FString(TEXT("challenges.")) + N, FString()); V > 0.) Tried_->SetNumberField(N, V);
	if (const FObj Marks = ClubPart(Mine, TEXT("marks")))
	{
		for (const TCHAR* N : ClubCounts) if (const double V = ShareOf(Mine, FString(TEXT("raceClub.")) + N, FString()); V > 0.) Marks->SetNumberField(N, V);
		// The same trophy can be won on two devices.
		int32 Cups = 0;
		for (const FString& N : Keys(Marks)) Cups += N.StartsWith(TEXT("cup.")) && Num(Marks, N) > 0.;
		if (Cups) Marks->SetNumberField(TEXT("count.trophies"), Cups);
	}
	Mine.SetNumberField(TEXT("points"), FMath::Max(ShareOf(Mine, Gross, FString()) - UProfile::CostOf(Mine), 0.));
	return bAny;
}

// ---------------------------------------------------------------- this computer

FCloudSaves& FCloudSaves::Get() { static FCloudSaves One; return One; }
void FCloudSaves::Forget() { *this = FCloudSaves(); }

void FCloudSaves::ReadDevice()
{
	if (!Id.IsEmpty()) return;
	FSafeFile File(TEXT("ThisDevice"), FSafeFile::IsTest());
	FSafeFile::EFound Found;
	const TSharedRef<FJsonObject> O = File.Load(Found);
	// Somebody can copy the whole save folder to a new computer. Two with one name would overwrite each other's letter, so the file also knows where it was written.
	const FString Here(FPlatformProcess::ComputerName());
	Machine = FString::Printf(TEXT("%08x"), FCrc::MemCrc32(*Here, Here.Len() * sizeof(TCHAR)));
	FString Was;
	O->TryGetStringField(TEXT("machine"), Was);
	double E = 0.;
	if (O->TryGetNumberField(TEXT("refusedEra"), E) && FMath::IsFinite(E)) RefusedEra = int32(FMath::Clamp(E, 0., 1000000.));
#if PLATFORM_IOS
	Was = Machine; // a phone's name changes whenever its owner likes, and nobody copies a folder there
#endif
	if (Was == Machine) O->TryGetStringField(TEXT("device"), Id);
	if (Id.IsEmpty() || Id.Len() > 40) { Id = FGuid::NewGuid().ToString(EGuidFormats::Digits).ToLower().Left(16); KeepDevice(); }
}

void FCloudSaves::KeepDevice()
{
	FSafeFile File(TEXT("ThisDevice"), FSafeFile::IsTest());
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	O->SetNumberField(TEXT("version"), FSaveSteps::Now(TEXT("ThisDevice")));
	O->SetStringField(TEXT("device"), Id);
	O->SetStringField(TEXT("machine"), Machine);
	if (RefusedEra) O->SetNumberField(TEXT("refusedEra"), RefusedEra);
	File.Save(O);
}

const FString& FCloudSaves::Device() { ReadDevice(); return Id; }

// ---------------------------------------------------------------- the letters

bool FCloudSaves::IsOn()
{
	if (!bWanted || FSafeFile::IsTest()) return false;
	IGameStore& Store = FStores::Get();
	// Somebody else's account on this computer: their cloud must not get this save.
	return Store.HasCloud() && (!Store.IsPlayersCloud() || FTrophies::Get().BelongsTo(Store.Player()));
}

bool FCloudSaves::HasNews() { return IsOn() && FStores::Get().News() != SeenNews; }

bool FCloudSaves::Join(const TSharedRef<FJsonObject>& Profile)
{
	Notice.Reset();
	if (!IsOn()) return false;
	IGameStore& Store = FStores::Get();
	SeenNews = Store.News();
	const FString Me = Device();
	FTrophies::Get().CallMe(Me);
	TMap<FString, FString> All = Store.Letters();
	TArray<FString> From;
	All.GenerateKeyArray(From);
	From.Sort();
	struct FLetter { FObj Root, Profile; int32 Era = 1; };
	TArray<FLetter> Good;
	Others = 0; AskedEra = NextEra = 0;
	for (const FString& Who : From)
	{
		FLetter L;
		L.Root = Parsed(All[Who]);
		// Half a letter or none of ours: the one who wrote it writes it again.
		if (!L.Root || !(L.Profile = At(*L.Root, TEXT("profile")))) continue;
		if (Who != Me) ++Others;
		if (Num(L.Root, TEXT("version")) > LetterVersion || FSaveSteps::Of(*L.Profile) > FSaveSteps::Now(TEXT("Profile")))
		{
			Notice = TEXT("Your other computer has a newer version of the game. Update this one, and both come together again.");
			continue;
		}
		FSaveSteps::Lift(TEXT("Profile"), *L.Profile);
		L.Era = EraOf(*L.Profile);
		Good.Add(L);
	}
	int32 Era = EraOf(*Profile), Newest = Era;
	for (const FLetter& L : Good) Newest = FMath::Max(Newest, L.Era);
	bool bAny = false;
	if (Newest > Era)
	{
		if (IsEmpty(*Profile))
		{
			// Nothing here that anybody could lose.
			const TSharedRef<FJsonObject> Cloud = MakeShared<FJsonObject>();
			Cloud->SetNumberField(TEXT("era"), Newest);
			Profile->SetObjectField(TEXT("cloud"), Cloud);
			Era = Newest; bAny = true;
		}
		else if (Newest > RefusedEra) AskedEra = Newest;
	}
	for (const FLetter& L : Good)
	{
		const bool bSameEra = L.Era == Era;
		if (bSameEra) bAny |= Merge(*Profile, *L.Profile, Me);
		// The smaller files have no eras of their own. Achievements and race times stay after a fresh start, hats and who was met don't.
		if (bSameEra) for (const FString& H : Words(L.Root, TEXT("hats"))) if (FTankHats::Find(FName(*H))) FTankHats::SetOwned(FName(*H), true);
		if (bSameEra) for (const FString& E : Words(L.Root, TEXT("met"))) FNewcomers::Meet(FName(*E));
		if (const FObj Times = At(*L.Root, TEXT("times")))
			for (const auto& Track : FRaceData::Get().Tracks) for (const TCHAR* Suffix : { TEXT(""), TEXT("Long"), TEXT("Fast") })
			{
				const FString Key = Track.Name.ToString() + Suffix;
				const float Theirs = float(Num(Times, Key)), Best = ARaceDirector::BestOn(FName(*Key));
				if (Theirs > 0.f && Theirs <= 86400.f && (Best <= 0.f || Theirs < Best)) ARaceDirector::WriteBest(FName(*Key), Theirs);
			}
		if (const FObj All_ = At(*L.Root, TEXT("modes"))) for (const auto& M : Modes()) if (const FObj Theirs = At(*All_, M.Key.ToString())) M.Value.Read(*Theirs);
		if (const FObj T = At(*L.Root, TEXT("trophies"))) FTrophies::Get().TakeIn(*T);
	}
	if (bAny) UE_LOG(LogTemp, Display, TEXT("Cloud: took in what %d other computers have done"), Others);
	return bAny;
}

void FCloudSaves::Post(const TSharedRef<FJsonObject>& Profile)
{
	if (!IsOn()) return;
	const FString Me = Device();
	FTrophies::Get().CallMe(Me);
	// The letter is a copy. Only the shares go into the save too, because the next meeting needs them.
	Stamp(*Profile, Me);
	EraNow = EraOf(*Profile);
	const TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetNumberField(TEXT("version"), LetterVersion);
	Root->SetObjectField(TEXT("profile"), Profile);
	const auto List = [&Root](const TCHAR* Name, TArray<FString> L)
	{
		L.Sort();
		TArray<TSharedPtr<FJsonValue>> Out;
		for (const FString& S : L) Out.Add(MakeShared<FJsonValueString>(S));
		Root->SetArrayField(Name, Out);
	};
	TArray<FString> Hats, Met;
	for (const FHatInfo& H : FTankHats::All()) if (FTankHats::Owns(H.Name)) Hats.Add(H.Name.ToString());
	for (const FDataRow& R : FGameData::Get().Table("enemy_tips").Rows) if (FNewcomers::Met(FName(*R.Cells[0]))) Met.Add(R.Cells[0]);
	List(TEXT("hats"), Hats); List(TEXT("met"), Met);
	const TSharedRef<FJsonObject> Times = MakeShared<FJsonObject>();
	for (const auto& Track : FRaceData::Get().Tracks) for (const TCHAR* Suffix : { TEXT(""), TEXT("Long"), TEXT("Fast") })
		if (const FString Key = Track.Name.ToString() + Suffix; const float T = ARaceDirector::BestOn(FName(*Key))) Times->SetNumberField(Key, T);
	Root->SetObjectField(TEXT("times"), Times);
	const TSharedRef<FJsonObject> Trophies = FTrophies::Get().ToJson();
	Trophies->RemoveField(TEXT("owner")); // nobody else needs to know who that is
	Trophies->RemoveField(TEXT("sent")); Trophies->RemoveField(TEXT("given"));
	Root->SetObjectField(TEXT("trophies"), Trophies);
	for (const auto& M : Modes()) if (const FObj Own = M.Value.Write()) Open(*Root, TEXT("modes"))->SetObjectField(M.Key.ToString(), Own);
	FString Text = FSafeFile::MakeText(Root);
	if (Text == LastPosted && !bFailed) return;
	bFailed = !FStores::Get().PutLetter(Me, Text);
	if (bFailed) return;
	LastPosted = MoveTemp(Text);
	PostedAt = FPlatformTime::Seconds();
}

void FCloudSaves::StartOver(const FJsonObject& Old, FJsonObject& New)
{
	if (!IsOn() && !At(Old, TEXT("cloud"))) return;
	const TSharedRef<FJsonObject> Cloud = MakeShared<FJsonObject>();
	// Accept() goes on in the era of the other computer. A start of its own begins a new one.
	Cloud->SetNumberField(TEXT("era"), NextEra > 0 ? NextEra : FMath::Max(EraOf(Old), RefusedEra) + 1);
	NextEra = 0;
	New.SetObjectField(TEXT("cloud"), Cloud);
}

void FCloudSaves::Accept(bool bYes)
{
	if (!AskedEra) return;
	if (bYes) NextEra = AskedEra; // the caller starts fresh now, and takes in the letters
	else { RefusedEra = AskedEra; KeepDevice(); }
	AskedEra = 0;
}

FString FCloudSaves::Says()
{
	IGameStore& Store = FStores::Get();
	if (!bWanted) return TEXT("Cloud saves are off.");
	if (!Store.HasCloud()) return FString();
	if (!IsOn()) return TEXT("This save belongs to another player on this computer, so it isn't in your cloud.");
	if (bFailed) return TEXT("Can't write to the cloud right now. Your save on this computer is fine.");
	return Others ? FString::Printf(TEXT("Cloud saves are on, together with %d other %s."), Others, Others == 1 ? TEXT("device") : TEXT("devices")) : FString(TEXT("Cloud saves are on. Play on another device, and everything is there."));
}
