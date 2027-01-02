// Puts a round away between two waves and brings it back. See RoundSave.h.
#include "RoundSave.h"
#include "BreakingWaves.h"
#include "BossMoves.h"
#include "RoundGame.h"

// Empty until docs/round-save/hooks.patch is in, because the round has to let it look inside.
#if defined(WB_ROUND_SAVE)

#include "Arsenal.h"
#include "BuggyPawn.h"
#include "BuildRules.h"
#include "CarModels.h"
#include "DamFinale.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "Endless.h"
#include "DropShow.h"
#include "FirstHour.h"
#include "Engine/World.h"
#include "Finds.h"
#include "HAL/PlatformTime.h"
#include "Handbag.h"
#include "Items.h"
#include "LootField.h"
#include "MapTrick.h"
#include "MergedTowers.h"
#include "MovingWater.h"
#include "ProfilingDebugging/CpuProfilerTrace.h"
#include "Profile.h"
#include "RaceMoment.h"
#include "SaveWriter.h"
#include "Surprises.h"
#include "StormTide.h"
#include "SurferKeep.h"
#include "TankActor.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TowerFlight.h"
#include "WaterShow.h"
#include "WeaponAct.h"

namespace RoundFile
{
	using FList = TArray<TSharedPtr<FJsonValue>>;

	/** Two digits are plenty for almost everything, and what was read is written back exactly the same. */
	static void Put(const TSharedRef<FJsonObject>& O, const TCHAR* Field, double V)
	{
		if (!FMath::IsFinite(V)) V = 0.0;
		O->SetNumberField(Field, FMath::Abs(V) < 1e13 ? FMath::RoundToDouble(V * 100.0) / 100.0 : V);
	}
	static void Put(const TSharedRef<FJsonObject>& O, const TCHAR* Field, FName V) { O->SetStringField(Field, V.ToString()); }
	static void PutPlace(const TSharedRef<FJsonObject>& O, const FVector& P) { Put(O, TEXT("x"), P.X); Put(O, TEXT("y"), P.Y); Put(O, TEXT("z"), P.Z); }
	static void PutNames(const TSharedRef<FJsonObject>& O, const TCHAR* Field, const TArray<FName>& Given)
	{
		FList L;
		for (const FName N : Given) L.Add(MakeShared<FJsonValueString>(N.ToString()));
		O->SetArrayField(Field, L);
	}
	template <class K> static void PutSums(const TSharedRef<FJsonObject>& O, const TCHAR* Field, const TMap<K, float>& From, TFunctionRef<FString(const K&)> Name)
	{
		const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
		for (const TPair<K, float>& S : From) Put(Out, *Name(S.Key), S.Value);
		O->SetObjectField(Field, Out);
	}

	// Numbers and names from a file can be anything, so everything is checked on the way in.
	static double Num(const TSharedPtr<FJsonObject>& O, const TCHAR* Field, double Least, double Most, double Or = 0.0)
	{
		double V = 0.0;
		return O && O->TryGetNumberField(Field, V) && FMath::IsFinite(V) ? FMath::Clamp(V, Least, Most) : Or;
	}
	// RoundToInt64 avoids x64 SSE RoundToInt32's 2*x overflow for seeds with |x| >= 2^30.
	static int32 Whole(const TSharedPtr<FJsonObject>& O, const TCHAR* Field, int32 Most = 100000000, int32 Least = 0, int32 Or = 0) { return (int32)FMath::RoundToInt64(Num(O, Field, Least, Most, Or)); }
	static bool Yes(const TSharedPtr<FJsonObject>& O, const TCHAR* Field) { bool b = false; return O && O->TryGetBoolField(Field, b) && b; }
	static FString Text(const TSharedPtr<FJsonObject>& O, const TCHAR* Field) { FString S; return O && O->TryGetStringField(Field, S) && S.Len() < NAME_SIZE ? S : FString(); }
	static FName Word(const TSharedPtr<FJsonObject>& O, const TCHAR* Field) { const FString S = Text(O, Field); return S.IsEmpty() ? NAME_None : FName(*S); }
	static FVector Place(const TSharedPtr<FJsonObject>& O) { constexpr double Far = 1000000.0; return FVector(Num(O, TEXT("x"), -Far, Far), Num(O, TEXT("y"), -Far, Far), Num(O, TEXT("z"), -Far, Far)); }
	static TSharedPtr<FJsonObject> Part(const TSharedPtr<FJsonObject>& O, const TCHAR* Field) { const TSharedPtr<FJsonObject>* Is = nullptr; return O && O->TryGetObjectField(Field, Is) ? *Is : nullptr; }
	static TArray<TSharedPtr<FJsonObject>> Parts(const TSharedPtr<FJsonObject>& O, const TCHAR* Field)
	{
		TArray<TSharedPtr<FJsonObject>> Out;
		const FList* L = nullptr;
		const TSharedPtr<FJsonObject>* Is = nullptr;
		if (O && O->TryGetArrayField(Field, L)) for (const TSharedPtr<FJsonValue>& V : *L) if (V && V->TryGetObject(Is)) Out.Add(*Is);
		return Out;
	}
	static TArray<FName> Names(const TSharedPtr<FJsonObject>& O, const TCHAR* Field)
	{
		TArray<FName> Out;
		const FList* L = nullptr;
		FString S;
		if (O && O->TryGetArrayField(Field, L)) for (const TSharedPtr<FJsonValue>& V : *L) if (V && V->TryGetString(S) && !S.IsEmpty() && S.Len() < NAME_SIZE) Out.AddUnique(FName(*S));
		return Out;
	}
	/** Further than anybody gets: by then every enemy has 8,000,000,000,000 times its health. And still safe, because the count only overflows from about wave 360 and the health from about 600. */
	static constexpr int32 MostExtra = 200;
	/** More than a round can hold, so a healthy file never loses anything: F1 allows 100 towers and the speed tests build 160. */
	static constexpr int32 MostTowersRead = 200, MostChestsRead = 200, MostSignsRead = 16, MostQueueRead = 2000;
	/** High enough for long endless rounds where damage and health pass 1e9 around wave 50, while staying finite in float and harmlessly clamped by 13.6/13.7. */
	static constexpr double MostDamage = 1e30;
	static void EachSum(const TSharedPtr<FJsonObject>& O, const TCHAR* Field, TFunctionRef<void(const FString&, float)> Do)
	{
		double V = 0.0;
		if (const TSharedPtr<FJsonObject> From = Part(O, Field)) for (const auto& S : From->Values) if (!S.Key.IsEmpty() && S.Key.Len() < NAME_SIZE && S.Value && S.Value->TryGetNumber(V) && FMath::IsFinite(V)) Do(FString(S.Key), (float)FMath::Clamp(V, 0.0, MostDamage));
	}

	/** The whole numbers of the round's news that go on counting. Knights and landings stay out: the challenges add those up themselves, and would count them twice. */
	struct FCount { const TCHAR* Field; int32 FRoundNews::* Where; };
	static const FCount AllCounts[] = {
		{ TEXT("kills"), &FRoundNews::Kills }, { TEXT("tricks"), &FRoundNews::TricksLanded }, { TEXT("freeUpgrades"), &FRoundNews::FreeUpgrades }, { TEXT("repairs"), &FRoundNews::Repairs }, { TEXT("paid"), &FRoundNews::Paid },
		{ TEXT("free"), &FRoundNews::Free }, { TEXT("knockedOut"), &FRoundNews::KnockedOut }, { TEXT("peak"), &FRoundNews::Peak }, { TEXT("dropsTaken"), &FRoundNews::DropsTaken }, { TEXT("itemHits"), &FRoundNews::ItemHits } };
	struct FSum { const TCHAR* Field; float FRoundNews::* Where; double Most; };
	static const FSum AllSums[] = {
		{ TEXT("seconds"), &FRoundNews::RoundSeconds, 1e9 }, { TEXT("xpEarned"), &FRoundNews::XpEarned, 1e9 }, { TEXT("carDamage"), &FRoundNews::CarDamage, MostDamage }, { TEXT("towerDamage"), &FRoundNews::TowerDamage, MostDamage }, { TEXT("itemDamage"), &FRoundNews::ItemDamage, MostDamage },
		{ TEXT("tankLost"), &FRoundNews::TankLost, 1e9 }, { TEXT("carLost"), &FRoundNews::CarLost, 1e9 }, { TEXT("bestTrickWorth"), &FRoundNews::BestTrickWorth, 1e9 } };

	/** What a tower cost, for when it can't be put back. */
	static int32 CostOf(const FTowerInfo& I, int32 A, int32 B)
	{
		int32 Sum = I.BuildXp;
		for (int32 i = 0; i < 6; ++i) { if (i < A) Sum += I.Upgrades[0][i].XpCost; if (i < B) Sum += I.Upgrades[1][i].XpCost; }
		return Sum;
	}

	static const FMergedAct* MergeOf(const ATowerActor* T) { return T && T->Info && MergedTowers::IsMerged(*T) ? static_cast<const FMergedAct*>(T->Character()) : nullptr; }
}

using namespace RoundFile;

FRoundSave& FRoundSave::Get() { static FRoundSave One; return One; }
FRoundSave::FRoundSave() : File(TEXT("Round"), FSafeFile::IsTest()) {}

// A checkpoint owns these rows until it is superseded. Only the game thread reads the
// world. The writer and an immediate in-memory Continue can expand independently.
struct FRoundCrowdCopy
{
	struct FKind { FString Name; bool bBoss, bKite; };
	struct FRow
	{
		FSurfer State;
		int32 Kind;
		bool bRobbed;
		TArray<FString> RestNames;
		TSharedPtr<FJsonObject> Fresh;
		FRow(const FSurfer& S, int32 InKind, bool bInRobbed) : State(S), Kind(InKind), bRobbed(bInRobbed)
		{
			// The enemy table can be replaced by a restart before this row is written.
			State.Info = nullptr;
			for (const auto& Rest : S.Tired) RestNames.Add(Rest.Key.ToString());
		}
	};
	TArray<FKind> Kinds;
	TArray<FRow> Rows;
	double Now = 0.;
	int32 LastRoad = 0, LastTower = 0;
	void Expand(const TSharedRef<FJsonObject>& M) const;

	// The outer dictionary and the remaining-crowd dictionary get private copies.
	// Other fields are finished values and are only ever read by the writer.
	void Fill(const TSharedRef<FJsonObject>& Round) const
	{
		if (Rows.IsEmpty()) return;
		const auto Original = Part(Round, TEXT("remaining"));
		if (!Original) return;
		const auto Remaining = MakeShared<FJsonObject>();
		Remaining->Values = Original->Values;
		Expand(Remaining);
		Round->SetObjectField(TEXT("remaining"), Remaining);
	}
};

TSharedPtr<FJsonObject> FRoundSave::CompletePicture() const
{
	if (!Held || !Deferred || bLoadsOther || Deferred->Rows.IsEmpty()) return Held;
	const auto Full = MakeShared<FJsonObject>();
	Full->Values = Held->Values;
	Deferred->Fill(Full);
	return Full;
}

// ---------------------------------------------------------------- the file

void FRoundSave::Open()
{
	if (bRead) return;
	bRead = true;
	FSafeFile::EFound Found;
	const TSharedPtr<FJsonObject> Root = File.Load(Found);
	Rounds = Whole(Root, TEXT("rounds"));
	Deferred.Reset();
	Held = Part(Root, TEXT("round"));
}

void FRoundSave::Write(bool bWaits, const UProfile* Me)
{
	// Keep the new state in memory for retry. Neither clearing this round nor saving the next one may
	// replace a playable checkpoint on disk before the profile records its payment.
	if (Me && Me->PayoutPending())
	{
		Finish();
		bUnsaved = true;
		SinceTry = 0.f;
		return;
	}
	TRACE_CPUPROFILER_EVENT_SCOPE(WB_RoundSave_Queue);
	const TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetNumberField(TEXT("version"), 1);
	Root->SetNumberField(TEXT("rounds"), Rounds);
	// A retry of a failed clear may arrive while Continue is showing the profile's
	// ending. That checkpoint belongs only to the profile, never to this file.
	if (Held && (!Me || !IsFinish(*Me)))
	{
		const auto Round = MakeShared<FJsonObject>();
		Round->Values = Held->Values;
		Root->SetObjectField(TEXT("round"), Round);
		FSaveWriter::Get().Prepare(File, [Root, Round, Copy = Deferred]
		{
			if (Copy) Copy->Fill(Round);
			return FSafeFile::MakeText(Root);
		});
	}
	else FSaveWriter::Get().Give(File, FSafeFile::MakeText(Root));
	SinceTry = 0.f;
	if (bWaits || !FSaveWriter::bBeside) Finish();
}

void FRoundSave::Finish()
{
	FSaveWriter::Get().Wait();
	Hear();
}

void FRoundSave::FlushCheckpoint(const UProfile& Me)
{
	Finish();
	if (bUnsaved && !Me.PayoutPending()) Write(true, &Me);
}

void FRoundSave::Hear()
{
	FSaveWriter::FDone Done;
	if (!FSaveWriter::Get().Take(File, Done)) return;
	bUnsaved = !Done.bGood;
	SinceTry = 0.f;
	TextMs = Done.PrepareMs; FilesMs = Done.Ms;
	UE_LOG(LogTemp, Display, TEXT("Round %s: %.2f ms to look at it, %.2f ms for the text (%d characters), %.2f ms for the files%s"), bUnsaved ? TEXT("NOT saved") : TEXT("saved"), LookMs, TextMs, Done.Characters, FilesMs, FSaveWriter::bBeside ? TEXT(" beside the game") : TEXT(""));
}

void FRoundSave::KeepFinish(const ARoundGame& R, UProfile& Me, int32 Paid)
{
	if (R.MapName() != "Dam" || R.IsEndless() || R.FromMoment() || !R.HasSetup() || R.GetPhase() != ERoundPhase::Won) return;
	ADamFinale* End = ADamFinale::Get(R.GetWorld());
	if (!End || !ADamFinale::Wish.bOn || !ADamFinale::Wish.bLongEnd || End->bOver) return;
	// The controller may be shutting down before the next tick of the ending actor.
	if (End->Act() != EFinaleAct::Win && (!End->bKingCame || End->GetRound() != &R || !End->IsLast(R.Wave()))) return;
	End->PaidRound = Paid;
	// The profile and the checkpoint must agree even if the process ends mid-write.
	// The previous wave remains in Round.json until this entire profile reaches disk.
	const auto O = Picture(R, Me);
	O->SetNumberField(TEXT("finishPayout"), Me.Payouts());
	O->SetNumberField(TEXT("finishPoints"), Paid);
	O->SetNumberField(TEXT("givenAtWin"), Me.GivenNow);
	O->SetBoolField(TEXT("seenBefore"), End->bWonBefore);
	PutPlace(O, End->KingAt);
	Put(O, TEXT("finishYaw"), End->KingYaw);
	Me.Raw->SetObjectField(TEXT("pendingFinish"), O);
}

bool FRoundSave::IsFinish(const UProfile& Me) const
{
	return Held && Held == Part(Me.Raw, TEXT("pendingFinish"));
}

void FRoundSave::CompleteFinish(UProfile& Me, int32 Bonus)
{
	const auto Pending = Part(Me.Raw, TEXT("pendingFinish"));
	if (!Pending || Whole(Pending, TEXT("finishPayout")) != Me.Payouts()) return;
	if (Held == Pending) { Held.Reset(); Deferred.Reset(); Of.Reset(); Serial = -1; bLeft = bTravels = false; }
	// Retire the checkpoint and credit the bonus in one transaction.
	Me.Raw->RemoveField(TEXT("pendingFinish"));
	Me.Bank += Bonus; Me.Earned += Bonus;
	Me.Keep();
}

bool FRoundSave::Has(const UProfile& Me)
{
	Open();
	if (Held && Rounds == Me.Payouts()) return true;
	const auto Pending = Part(Me.Raw, TEXT("pendingFinish"));
	if (bLoadsOther || !Pending || !Me.Payouts() || Whole(Pending, TEXT("finishPayout")) != Me.Payouts()
		|| RoundFile::Word(Pending, TEXT("map")) != "Dam" || !Me.HasWon("Dam", RoundFile::Word(Pending, TEXT("difficulty")))) return false;
	Deferred.Reset(); Held = Pending; Rounds = Me.Payouts(); bLeft = true; Of.Reset(); Serial = -1;
	return true;
}
bool FRoundSave::IsOf(const ARoundGame& Round) const { return Held && !bLeft && Of.Get() == &Round && Serial == Round.Serial; }
bool FRoundSave::CanKeep(const ARoundGame& Round) { return Round.HasSetup() && !Round.bQuiet && Round.GetPhase() == ERoundPhase::Ready && Round.Wave() > 0; }

bool FRoundSave::CanWait(const ARoundGame& Round, const UProfile& Me) { return bOn && !Round.IsOver() && (CanKeep(Round) || (IsOf(Round) && Has(Me))); }

void FRoundSave::Keep(const ARoundGame& Round, const UProfile& Me)
{
	if (!bOn || !CanKeep(Round) || Round.FromMoment()) return;
	if (!bStillWhole && Round.GetWorld() && Round.GetWorld()->bIsTearingDown) return; // towers, crowd or car may be gone already
	Open();
	const double From = FPlatformTime::Seconds();
	Deferred = MakeShared<FRoundCrowdCopy>();
	Held = Picture(Round, Me, false, Deferred.Get());
	LookMs = float((FPlatformTime::Seconds() - From) * 1000.0);
	Rounds = Me.Payouts();
	Of = &Round; Serial = Round.Serial; bLeft = false;
	Write(false, &Me);
}

void FRoundSave::BeforeWave(const ARoundGame& Round) { if (const UProfile* Me = UProfile::Get(&Round)) Keep(Round, *Me); }

void FRoundSave::Watch(const ARoundGame& Round, const UProfile& Me, float RealDt)
{
	Hear();
	if (bUnsaved && !Me.PayoutPending() && (SinceTry += RealDt) >= 5.f && !FSaveWriter::Get().IsBusy()) Write(false, &Me);
	// Somebody else's round ended or was left. That counted as one more round, and the player's own one still has to fit.
	if (bOwnWaits && Held && Rounds != Me.Payouts()) { Rounds = Me.Payouts(); Write(true, &Me); }
	if (Round.FromMoment()) return;
	bOwnWaits = false;
	// Won, lost, or started over from the F1 menu.
	if (Held && !bLeft && Of.Get() == &Round && (Round.IsOver() || Serial != Round.Serial)) Forget(&Me);
	const bool bStands = Round.IsPaused() || Round.IsBuilding() || Round.IsPicking(), bTurned = bStands != bStood;
	bStood = bStands;
	if (!bOn || !CanKeep(Round)) return;
	// New signs from the same chest: kept at once, or closing the game would bring the old ones and the roll back.
	const int32 Signs = Round.IsPicking() ? Round.Loot()->SignsChanged : 0;
	// A merge answer, a taken card and the runaway's second choice can all happen without unpausing.
	const bool bNewSigns = Round.IsPicking() && (Signs != SignsSeen || Yes(Held, TEXT("took")) != Round.Loot()->bTook
		|| Yes(Held, TEXT("asks")) != (!Round.Loot()->bTook && !Round.Loot()->Merges.IsEmpty()));
	SignsSeen = Signs;
	// Writing takes a moment, so it happens when a wave is done and whenever the world stops or goes on between waves.
	if (bTurned || bNewSigns || !IsOf(Round) || Whole(Held, TEXT("wave")) != Round.Wave()) Keep(Round, Me);
}

void FRoundSave::Forget(const UProfile* Me)
{
	if (!HasGuest()) ClearWaiting(Me);
}

void FRoundSave::ClearWaiting(const UProfile* Me)
{
	Open();
	bOwnWaits = false;
	const bool bHad = Held.IsValid();
	Held.Reset(); Deferred.Reset(); Of.Reset(); Serial = -1; bLeft = bTravels = false;
	// Emptied and not deleted: a missing file would send us to the copy from before.
	if (bHad) Write(true, Me);
}

// ---------------------------------------------------------------- what's in it

FName FRoundSave::Word(const TCHAR* Field) const { return RoundFile::Word(Held, Field); }
TArray<FName> FRoundSave::Towers() const { return Names(Held, TEXT("picked")); }
bool FRoundSave::IsEndless() const { return Yes(Held, TEXT("endless")); }
int32 FRoundSave::Cleared() const { return IsEndless() ? Whole(Held, TEXT("extra"), MostExtra) : Whole(Held, TEXT("wave"), 100); }

FString FRoundSave::Line() const
{
	if (Held && Held->HasField(TEXT("finishPayout"))) return TEXT("after the win");
	return (IsEndless() ? TEXT("extra wave ") : TEXT("wave ")) + FString::FromInt(Cleared() + 1);
}

namespace
{
	FRoundResult ResultOf(const TSharedPtr<FJsonObject>& Held)
	{
		const TSharedPtr<FJsonObject> O = Part(Held, TEXT("result"));
		FRoundResult R;
		R.Map = Word(Held, TEXT("map")); R.Difficulty = Word(Held, TEXT("difficulty"));
		const FGameData& D = FGameData::Get();
		int32 MaxWaves = 0;
		if (D.Table("maps").Find(R.Map))
		{
			const FName SavedMode = Word(Held, TEXT("mode"));
			TGuardValue<FName> Then(ARoundGame::Mode, SavedMode.IsNone() ? FName("Normal") : SavedMode);
			MaxWaves = D.Waves(ARoundGame::WaveList(R.Map), R.Map).Num();
		}
		if (MaxWaves <= 0) return R;
		const int32 RawWaves = Whole(O, TEXT("waves"), 100000000, -1, -1);
		const int32 RawCleared = Whole(O, TEXT("cleared"), 100000000, -1, -1);
		if (RawWaves <= 0 || RawWaves > MaxWaves || RawCleared <= 0 || RawCleared >= RawWaves) return R;
		R.Waves = RawWaves; R.Cleared = RawCleared;
		R.bMidBoss = Yes(O, TEXT("midBoss")); R.bEndBoss = false;
		R.bShort = Word(Held, TEXT("mode")) == FFirstHour::Waves();
		R.Kills = Whole(O, TEXT("kills")); R.Flips = Whole(O, TEXT("flips")); R.Seconds = (float)Num(O, TEXT("seconds"), 0.0, 1e7);
		return R;
	}
}

int32 FRoundSave::Worth(const UProfile& Me) const
{
	if (!Held || IsFinish(Me)) return 0;
	const FName Map = Word(TEXT("map")), Diff = Word(TEXT("difficulty"));
	const FGameData& D = FGameData::Get();
	if (!D.Table("maps").Find(Map) || !D.Difficulties.Contains(Diff)) return 0;
	if (Yes(Held, TEXT("endless"))) { const int32 Extra = Whole(Held, TEXT("extra"), MostExtra); return Extra > 0 ? UProfile::PointsForExtra(Extra, Diff) : 0; }
	const FRoundResult Res = ResultOf(Held);
	return Res.Waves > 0 && Res.Cleared > 0 ? Me.WouldPay(Res) : 0;
}

void FRoundSave::CashIn(UProfile& Me)
{
	if (Has(Me))
	{
		if (IsFinish(Me)) { CompleteFinish(Me, 0); return; }
		const FName Map = Word(TEXT("map")), Diff = Word(TEXT("difficulty"));
		const FGameData& D = FGameData::Get();
		if (D.Table("maps").Find(Map) && D.Difficulties.Contains(Diff))
		{
			// The same as leaving a round always was: what's cleared pays. The win before an endless round is paid already.
			if (Yes(Held, TEXT("endless")))
			{
				if (const int32 Extra = Whole(Held, TEXT("extra"), MostExtra); Extra > 0)
				{
					RestoreUnlockCount(Me);
					Me.FinishEndless(Map, Diff, Extra);
				}
			}
			else if (const FRoundResult Res = ResultOf(Held); Res.Waves > 0 && Res.Cleared > 0) Me.FinishRound(Res);
		}
	}
	// An explicit replacement also retires a waiting save behind a report, exactly once.
	ClearWaiting(&Me);
}

TSharedRef<FJsonObject> FRoundSave::Picture(const ARoundGame& R, const UProfile& Me, bool bMoment, FRoundCrowdCopy* Defer)
{
	const TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
	// ---- what the menus gave the round, and what it is at
	Put(O, TEXT("map"), R.MapName()); Put(O, TEXT("difficulty"), R.Difficulty);
	Put(O, TEXT("driver"), R.Setup.Driver); Put(O, TEXT("acting"), R.Acting);
	Put(O, TEXT("car"), R.Buggy ? R.Buggy->Model().Name : R.Setup.Car); // the F1 menu may have switched it
	PutNames(O, TEXT("picked"), R.Setup.Towers); PutNames(O, TEXT("kinds"), R.Kinds);
	const TSharedRef<FJsonObject> Levels = MakeShared<FJsonObject>();
	for (const TPair<FName, int32>& L : R.Setup.Levels) Levels->SetNumberField(L.Key.ToString(), L.Value);
	O->SetObjectField(TEXT("levels"), Levels);
	Put(O, TEXT("mode"), R.PlayedMode);
	O->SetNumberField(TEXT("wave"), R.WaveNow);
	// Some movement and weapon cycles use the round clock directly. Rebasing deadlines
	// alone loses the phase of those cycles and can turn a previous shot into a never-fired gun.
	O->SetNumberField(TEXT("playClock"), R.Surfers->Clock());
	O->SetNumberField(TEXT("towerClock"), R.TowerClock);
	// Turrets refresh targets every fourth think. At high frame rates there may
	// also be a fraction of a step waiting for the next frame.
	const auto Beat = MakeShared<FJsonObject>();
	Beat->SetNumberField(TEXT("steps"), R.Beat.Steps);
	Beat->SetNumberField(TEXT("at"), R.Beat.At);
	Beat->SetNumberField(TEXT("left"), R.Beat.Left);
	Beat->SetNumberField(TEXT("usual"), R.Beat.Usual);
	Beat->SetBoolField(TEXT("glides"), R.Beat.bGlides);
	O->SetObjectField(TEXT("fightBeat"), Beat);
	O->SetNumberField(TEXT("roundSeconds"), R.News.RoundSeconds);
	O->SetNumberField(TEXT("exactSeconds"), R.News.ExactSeconds);
	O->SetBoolField(TEXT("endless"), R.bEndless); O->SetNumberField(TEXT("extra"), R.ExtraCleared());
	if (R.bEndless && Me.bGentle) O->SetNumberField(TEXT("givenAtWin"), Me.GivenNow);
	O->SetNumberField(TEXT("seed"), R.RoundSeed); O->SetNumberField(TEXT("dice"), R.Dice.GetCurrentSeed()); O->SetNumberField(TEXT("lootDice"), R.Chests->Dice.GetCurrentSeed());
	O->SetNumberField(TEXT("crowdDice"), R.Surfers->Dice.GetCurrentSeed()); O->SetNumberField(TEXT("arsenalDice"), R.Weapons->Dice.GetCurrentSeed());
	// IDs choose lanes and stagger decisions. The next one can exceed the last survivor's.
	O->SetNumberField(TEXT("nextWaveIn"), R.Nonstop.Seconds); O->SetNumberField(TEXT("nextWaveWhole"), R.Nonstop.Whole);
	O->SetNumberField(TEXT("sinceRide"), R.Surfers->Clock() - R.Nonstop.LastRide);
	O->SetNumberField(TEXT("sinceResume"), R.Surfers->Clock() - R.Nonstop.LastResume);
	O->SetNumberField(TEXT("riders"), R.Nonstop.Riders);
	// Surviving riders still fight during the countdown. Only StartWave renews the shield and clears their credit.
	if (R.Phase == ERoundPhase::Ready)
	{
		O->SetBoolField(TEXT("shield"), R.bShield);
		O->SetNumberField(TEXT("riderCredit"), R.RiderCredit);
	}
	O->SetNumberField(TEXT("carSpare"), R.CarSpare); O->SetNumberField(TEXT("tankSpare"), R.TankSpare);
	O->SetNumberField(TEXT("carSpareAgo"), R.Surfers->Clock() - R.CarSpareAt);
	O->SetNumberField(TEXT("tankSpareAgo"), R.Surfers->Clock() - R.TankSpareAt);
	O->SetNumberField(TEXT("leaderCheck"), FMath::Max(0., R.Surfers->Newer.NextLook - R.Surfers->Clock()));
	O->SetNumberField(TEXT("nextSurfer"), R.Surfers->NextId);
	if (R.Surfers->NextSmallCrest > R.Surfers->Clock()) O->SetNumberField(TEXT("crestWait"), R.Surfers->NextSmallCrest - R.Surfers->Clock());
	O->SetNumberField(TEXT("riderWait"), R.Surfers->RiderWait);
	O->SetNumberField(TEXT("bringBackWait"), R.Surfers->BringBackWait);
	if (R.Surfers->RideGoalLeft > 0 && R.Surfers->RideGoalUntil > R.Surfers->Clock())
	{
		O->SetNumberField(TEXT("rideGoalX"), R.Surfers->RideGoal.X);
		O->SetNumberField(TEXT("rideGoalY"), R.Surfers->RideGoal.Y);
		O->SetNumberField(TEXT("rideGoalLeft"), R.Surfers->RideGoalLeft);
		O->SetNumberField(TEXT("rideGoalFor"), R.Surfers->RideGoalUntil - R.Surfers->Clock());
	}
	O->SetNumberField(TEXT("xp"), R.Xp); O->SetNumberField(TEXT("xpBank"), R.XpBank);
	Put(O, TEXT("tank"), R.TankHealth); Put(O, TEXT("tankMax"), R.TankMax);
	O->SetNumberField(TEXT("carHealth"), R.Health); O->SetNumberField(TEXT("repairWait"), R.RepairWait());
	if (R.Buggy)
	{
		const auto Drive = MakeShared<FJsonObject>();
		FBuggyMoment::Drive(*R.Buggy, *Drive, false, R.bWrecked);
		if (R.bInGarage) Drive->SetNumberField(TEXT("repairTime"), R.RepairTime);
		Drive->SetNumberField(TEXT("chargedUntil"), R.ChargedUntil); Drive->SetNumberField(TEXT("chargeRate"), R.ChargeRate);
		Drive->SetNumberField(TEXT("flyUntil"), R.FlyUntil); Drive->SetNumberField(TEXT("flyReady"), R.FlyReady);
		Drive->SetNumberField(TEXT("flyDamage"), R.FlyDamage); Drive->SetBoolField(TEXT("fanGrounded"), R.bFanGrounded);
		if (R.LaunchedBy != INDEX_NONE) Drive->SetNumberField(TEXT("launchedBy"), R.LaunchedBy);
		Drive->SetNumberField(TEXT("landed"), R.Weapons->Landed); Drive->SetNumberField(TEXT("driftTime"), R.Weapons->DriftTime);
		O->SetObjectField(TEXT("drive"), Drive);
	}
	if (const double IceLeft = R.LastIceAge + R.IceAgeRest() - R.Surfers->Clock(); !R.IceAgeCanCome() && IceLeft > 0.0) Put(O, TEXT("iceAgeLeft"), IceLeft);
	if (!R.MainRoads.IsEmpty())
	{
		const TSharedRef<FJsonObject> Mains = MakeShared<FJsonObject>();
		for (const TPair<int32, int32>& M : R.MainRoads) Mains->SetNumberField(FString::FromInt(M.Key), M.Value);
		O->SetObjectField(TEXT("mainRoads"), Mains);
	}
	if (R.bHaunted)
	{
		const TSharedRef<FJsonObject> Where = MakeShared<FJsonObject>();
		Where->SetNumberField(TEXT("x"), R.Haunt.X); Where->SetNumberField(TEXT("y"), R.Haunt.Y);
		O->SetObjectField(TEXT("haunt"), Where);
	}

	// ---- towers
	const AFinds* Finds = AFinds::Of(&R);
	const double AtSave = R.Surfers->Clock();
	const auto KeepTower = [&R, AtSave](const ATowerActor& T, const TSharedRef<FJsonObject>& Row)
	{
		Row->SetNumberField(TEXT("slot"), T.Index);
		Row->SetNumberField(TEXT("cooldown"), T.Cooldown);
		if (!T.Character())
		{
			const auto Aim = MakeShared<FJsonObject>();
			Aim->SetNumberField(TEXT("x"), T.AimPoint.X); Aim->SetNumberField(TEXT("y"), T.AimPoint.Y); Aim->SetNumberField(TEXT("z"), T.AimPoint.Z);
			Aim->SetNumberField(TEXT("yaw"), T.Yaw); Aim->SetNumberField(TEXT("pitch"), T.Pitch);
			// A distant barrel can still be on an earlier pose than the calculated aim.
			if (T.LastKick >= 0.f)
			{
				Aim->SetNumberField(TEXT("shownYaw"), T.LastAimYaw);
				Aim->SetNumberField(TEXT("shownPitch"), T.LastAimPitch);
				Aim->SetNumberField(TEXT("shownKick"), T.LastKick);
			}
			Aim->SetNumberField(TEXT("kick"), T.Kick); Aim->SetNumberField(TEXT("squash"), T.Squash);
			Aim->SetNumberField(TEXT("clock"), T.Clock); Aim->SetNumberField(TEXT("ramp"), T.Ramp);
			Aim->SetNumberField(TEXT("lock"), T.LockId); Aim->SetNumberField(TEXT("lump"), T.Lump);
			Aim->SetNumberField(TEXT("skipped"), T.CoreSkipped); Aim->SetBoolField(TEXT("culled"), T.bWasCulled);
			Row->SetObjectField(TEXT("aim"), Aim);
		}
		Row->SetNumberField(TEXT("charge"), T.Charge);
		Row->SetBoolField(TEXT("released"), T.bReleased); Row->SetBoolField(TEXT("beam"), T.bBeamOn);
		if (T.RainUntil > AtSave) Row->SetNumberField(TEXT("rain"), T.RainUntil - AtSave);
		if (T.ParkTime > 0.f) Row->SetNumberField(TEXT("park"), T.ParkTime);
		if (T.IsBroken()) Row->SetNumberField(TEXT("outTime"), T.OutTime);
		if (const float* Done = R.News.DamageByTowerIndex.Find(T.Index)) Row->SetNumberField(TEXT("damage"), *Done);
		const auto Timers = MakeShared<FJsonObject>();
		for (const auto& Pair : T.Timers) if (Pair.Value > AtSave) Timers->SetNumberField(Pair.Key.ToString(), Pair.Value - AtSave);
		if (!Timers->Values.IsEmpty()) Row->SetObjectField(TEXT("timers"), Timers);
	};
	FList All, Merges;
	TMap<const ATowerActor*, int32> Places;
	for (const ATowerActor* T : R.Towers)
	{
		if (!T || !T->Info || !T->Site || MergedTowers::IsMerged(*T)) continue; // the two inside are kept, and who belongs together
		Places.Add(T, All.Num());
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		KeepTower(*T, One);
		Put(One, TEXT("kind"), T->Info->Name); PutPlace(One, T->Site->Where);
		if (T->Site->bAdded)
		{
			// Not on one of the map's squares. To the last digit, because a merged tower looks up the ground here again, and a hair further on it may be another step of a slope.
			One->SetBoolField(TEXT("anywhere"), true);
			One->SetNumberField(TEXT("x"), T->Site->Where.X); One->SetNumberField(TEXT("y"), T->Site->Where.Y); One->SetNumberField(TEXT("z"), T->Site->Where.Z);
			One->SetNumberField(TEXT("yaw"), T->Site->Yaw); One->SetNumberField(TEXT("base"), T->Site->Base);
		}
		else One->SetNumberField(TEXT("square"), T->Site->Id);
		if (TowerFit::LooksAround(T->Info->Name))
		{
			// What stands around it may have changed since it was built, so how it stands is kept too. In a merged tower it's somewhere else for now.
			const FMergedAct* In = MergeOf(MergedTowers::Whole(R, *T));
			const FTransform Stand = In ? In->HomeOf(*T) : T->GetActorTransform();
			Put(One, TEXT("turn"), Stand.Rotator().Yaw); Put(One, TEXT("foot"), Stand.GetLocation().Z);
		}
		One->SetNumberField(TEXT("a"), T->Tier[0]); One->SetNumberField(TEXT("b"), T->Tier[1]);
		if (const int32 Lead = AEndless::LeadOf(&R, *T); Lead != INDEX_NONE) One->SetNumberField(TEXT("lead"), Lead);
		const bool bGift = Finds && Finds->IsGift(*T); // the crown's upgrade is kept with the finds, or every tower would get one
		Put(One, TEXT("bar"), T->Bar); One->SetBoolField(TEXT("free"), T->bFree && !bGift);
		if (const int32 Path = T->GoalPath(); Path != INDEX_NONE)
		{
			// Version 13 can still read the next goal, and 13.1 keeps the other path too.
			One->SetNumberField(TEXT("goalPath"), Path);
			One->SetNumberField(TEXT("goalTier"), T->Goals[Path]);
			if (T->Goals[1 - Path]) One->SetNumberField(TEXT("otherGoal"), T->Goals[1 - Path]);
		}
		Put(One, TEXT("placedIn"), T->PlacedIn);
		Put(One, TEXT("earned"), T->Earned); Put(One, TEXT("earnedAtStart"), T->EarnedAtWaveStart); Put(One, TEXT("earnedLast"), T->EarnedLastWave);
		Put(One, TEXT("health"), T->Health); One->SetBoolField(TEXT("out"), T->IsBroken());
		Put(One, TEXT("saved"), T->Character() ? T->Character()->Savings() : 0.f); // what lies in Clamantha's bank, or when Whistler rescues again
		One->SetNumberField(TEXT("dice"), T->Dice.GetCurrentSeed());
		if (const AEndless* E = AEndless::Of(&R))
		{
			One->SetNumberField(TEXT("worth"), E->AddedWorth(*T));
			One->SetNumberField(TEXT("spent"), E->PaidFor(*T)); // keep the original price across balance changes
		}
		All.Add(MakeShared<FJsonValueObject>(One));
	}
	O->SetArrayField(TEXT("towers"), All);
	// A handbag knows its tower by the number it gets again when the round comes back: its place in "towers", and the merged ones after those, in the order of "merges".
	TMap<const ATowerActor*, int32> BagTowers = Places;
	for (const ATowerActor* T : R.Towers) if (const FMergedAct* Act = MergeOf(T))
	{
		// It has the square of the first one, and looks at the road that is closest to that. So who was first is kept as well.
		const int32 First = Act->Part(1) && Act->Part(1)->Site == T->Site ? 1 : 0;
		const int32* One = Places.Find(Act->Part(First)); const int32* Two = Places.Find(Act->Part(1 - First));
		if (!One || !Two) continue;
		const TSharedRef<FJsonObject> Pair = MakeShared<FJsonObject>();
		KeepTower(*T, Pair);
		Pair->SetNumberField(TEXT("one"), *One); Pair->SetNumberField(TEXT("two"), *Two);
		Pair->SetNumberField(TEXT("dice"), T->Dice.GetCurrentSeed());
		BagTowers.Add(T, All.Num() + Merges.Num());
		Merges.Add(MakeShared<FJsonValueObject>(Pair));
	}
	O->SetArrayField(TEXT("merges"), Merges);
	FHandbags::Save(R, *O, BagTowers, {});

	// ---- what was found and won. Each of them only once per round
	if (Finds)
	{
		const FFindsKept K = Finds->Kept();
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		One->SetBoolField(TEXT("duck"), K.bDuck); One->SetBoolField(TEXT("castle"), K.bCastle); One->SetBoolField(TEXT("leap"), K.bLeap); One->SetBoolField(TEXT("fished"), K.bFished);
		One->SetNumberField(TEXT("wheel"), K.Wheel); One->SetNumberField(TEXT("curseEnds"), K.CurseEnds);
		if (!K.Blessing.IsNone()) Put(One, TEXT("blessing"), K.Blessing);
		if (!K.Curse.IsNone()) Put(One, TEXT("curse"), K.Curse);
		FList Due;
		for (const int32 What : K.Due) Due.Add(MakeShared<FJsonValueNumber>(What));
		One->SetArrayField(TEXT("due"), Due);
		O->SetObjectField(TEXT("finds"), One);
	}

	// ---- the car's weapons and effects, in the order of their places
	const FLoadout& Load = R.Weapons->Load;
	const auto Carried = [&O, &Load, &R](const TCHAR* Field, const TArray<FCarried>& List)
	{
		FList L;
		for (const FCarried& C : List)
		{
			const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
			Put(One, TEXT("name"), C.Name); One->SetNumberField(TEXT("level"), C.Level);
			if (C.bEvolved) One->SetNumberField(TEXT("evolvedFor"), Load.Clock - C.Since);
			if (C.bForced) One->SetBoolField(TEXT("forced"), true);
			if (const int32 Born = R.Weapons->BornIn(C.Name); Born >= 0) One->SetNumberField(TEXT("bornWave"), Born);
			if (const auto* Gun = R.Weapons->Guns.Find(C.Name))
			{
				const double Now = R.Surfers->Clock();
				One->SetNumberField(TEXT("nextShot"), Gun->Next - Now);
				One->SetNumberField(TEXT("firedAgo"), Now - Gun->Fired);
				One->SetNumberField(TEXT("bornAgo"), Now - Gun->Born);
				One->SetNumberField(TEXT("interval"), Gun->Every);
				One->SetNumberField(TEXT("shots"), R.Weapons->Shots.FindRef(C.Name));
				One->SetNumberField(TEXT("hits"), R.Weapons->Hits.FindRef(C.Name));
				if (const auto* Act = R.Weapons->Acts.Find(C.Name); Act && *Act)
				{
					const auto Attack = MakeShared<FJsonObject>();
					FMapKeep Write(Attack, false);
					(*Act)->KeepAttack(Write);
					if (Attack->Values.Num()) One->SetObjectField(TEXT("attack"), Attack);
				}
			}
			L.Add(MakeShared<FJsonValueObject>(One));
		}
		O->SetArrayField(Field, L);
	};
	Carried(TEXT("weapons"), Load.Weapons); Carried(TEXT("effects"), Load.Effects);
	PutNames(O, TEXT("merged"), Load.Merged.Array());
	Put(O, TEXT("cameWith"), R.CarInfo.StartingWeapon); O->SetNumberField(TEXT("ballHits"), R.Weapons->BallHits);
	PutSums<FName>(O, TEXT("dealt"), R.Weapons->Dealt, [](const FName& N) { return N.ToString(); });

	// ---- what lies around: chests, stars, and a chest that is open
	O->SetNumberField(TEXT("boxesSeen"), R.Chests->Seen); O->SetNumberField(TEXT("boxesOpened"), R.Chests->Opened);
	O->SetNumberField(TEXT("boxesMissed"), R.Chests->Missed); O->SetNumberField(TEXT("enemyDrops"), R.Chests->EnemyDrops);
	O->SetNumberField(TEXT("markedDrops"), R.Chests->MarkedDrops); O->SetNumberField(TEXT("mapDrops"), R.Chests->MapDrops);
	FList Boxes, Stars, Signs;
	for (const FChest& C : R.Chests->Boxes)
	{
		if (C.bLeaving) continue;
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		// Where it lies without high water: that is gone when the round goes on, and the chest would hang in the air.
		PutPlace(One, FVector(C.At.X, C.At.Y, C.Floor)); One->SetBoolField(TEXT("jump"), C.bJump); One->SetBoolField(TEXT("gold"), C.bGold); Put(One, TEXT("left"), R.Chests->SecondsLeft(C));
		if (!C.bLanded) Put(One, TEXT("falls"), FMath::Max(R.Surfers->Clock() - C.Born, 0.0));
		Boxes.Add(MakeShared<FJsonValueObject>(One));
	}
	// A wave that is beaten quickly still has chests to drop. In the middle of one they are in the part "moment".
	if (R.Phase == ERoundPhase::Ready && !R.Chests->Plan.IsEmpty())
	{
		FList Due;
		for (const ALootField::FPlan& P : R.Chests->Plan)
		{
			const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
			One->SetNumberField(TEXT("in"), P.At - R.Surfers->Clock()); One->SetNumberField(TEXT("place"), P.Place);
			Due.Add(MakeShared<FJsonValueObject>(One));
		}
		O->SetArrayField(TEXT("chestsDue"), Due);
	}
	// Keep the original bounded list for older readers. A dense wave can have far more than 300 stars.
	FList MoreStars;
	for (const FXpDrop& Drop : R.Drops)
	{
		const auto One = MakeShared<FJsonObject>();
		One->SetNumberField(TEXT("x"), Drop.At.X); One->SetNumberField(TEXT("y"), Drop.At.Y); One->SetNumberField(TEXT("z"), Drop.At.Z);
		One->SetNumberField(TEXT("xp"), Drop.Xp); One->SetNumberField(TEXT("age"), Drop.Age);
		if (Drop.bAfloat) One->SetBoolField(TEXT("afloat"), true);
		if (Drop.Fly >= 0.f)
		{
			One->SetNumberField(TEXT("fly"), Drop.Fly); One->SetNumberField(TEXT("pace"), Drop.Pace);
			const auto Start = MakeShared<FJsonObject>();
			PutPlace(Start, Drop.FlyFrom);
			One->SetObjectField(TEXT("from"), Start);
		}
		(Stars.Num() < 300 ? Stars : MoreStars).Add(MakeShared<FJsonValueObject>(One));
	}
	if (MoreStars.Num()) O->SetArrayField(TEXT("moreStars"), MoreStars);
	const bool bOpen = R.Chests->bPicking && !R.Chests->bTook;
	if (bOpen) for (const FOffer& S : R.Chests->Signs)
	{
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		Put(One, TEXT("name"), S.Name); One->SetBoolField(TEXT("effect"), S.bEffect); One->SetNumberField(TEXT("from"), S.From); One->SetNumberField(TEXT("to"), S.To); One->SetNumberField(TEXT("rarity"), S.Rarity);
		Put(One, TEXT("leadsTo"), S.LeadsTo); One->SetBoolField(TEXT("completes"), S.bCompletes);
		if (!S.Evolves.IsNone()) { Put(One, TEXT("evolves"), S.Evolves); Put(One, TEXT("key"), S.Key); One->SetBoolField(TEXT("evolvesNow"), S.bEvolves); }
		Signs.Add(MakeShared<FJsonValueObject>(One));
	}
	O->SetArrayField(TEXT("chests"), Boxes); O->SetArrayField(TEXT("stars"), Stars); O->SetArrayField(TEXT("signs"), Signs);
	O->SetBoolField(TEXT("goldSigns"), bOpen && R.Chests->bOpenGold);
	if (R.Chests->bPicking && R.Chests->bTook) O->SetBoolField(TEXT("took"), true);
	if (bOpen && R.Chests->OpenLuck >= 0.f) O->SetNumberField(TEXT("openLuck"), R.Chests->OpenLuck);
	// The new rolls of this wave, and what was thrown out for the round. Without them, whoever leaves and continues would have both again.
	if (R.Chests->Rolled > 0) { O->SetNumberField(TEXT("rolledIn"), R.Chests->RolledIn); O->SetNumberField(TEXT("rolled"), R.Chests->Rolled); }
	if (R.Chests->ThrownOuts > 0) O->SetNumberField(TEXT("thrownOuts"), R.Chests->ThrownOuts);
	if (!Load.ThrownOut.IsEmpty()) PutNames(O, TEXT("thrownOut"), Load.ThrownOut.Array());
	// What a full car gets: the open cards, what is taken without asking, and the garage points this round has had.
	if (bOpen && R.Chests->bFull) O->SetBoolField(TEXT("fullChest"), true);
	if (R.Chests->Always != EFullPrize::None) O->SetNumberField(TEXT("fullAlways"), int32(R.Chests->Always));
	if (R.Chests->Points > 0) O->SetNumberField(TEXT("chestPoints"), R.Chests->Points);
	if (R.Chests->FullOnes > 0) O->SetNumberField(TEXT("fullChests"), R.Chests->FullOnes);
	// A chest that still waits for an answer about a merge has no signs yet.
	O->SetBoolField(TEXT("asks"), bOpen && R.Chests->Merges.Num() > 0);
	if (!R.Chests->Rested.IsEmpty())
	{
		const TSharedRef<FJsonObject> Rested = MakeShared<FJsonObject>();
		for (const TPair<FName, double>& M : R.Chests->Rested)
			if (const double Ago = Load.Clock - M.Value; Ago >= 0.0 && Ago < FLoadout::AskAgainAfter()) Rested->SetNumberField(*M.Key.ToString(), Ago);
		if (!Rested->Values.IsEmpty()) O->SetObjectField(TEXT("restedMerges"), Rested);
	}

	if (R.bEndless) if (AEndless* E = AEndless::Of(&R))
	{
		const auto Extra = MakeShared<FJsonObject>();
		FMapKeep Write(Extra, false);
		E->Keep(Write, R.Wave());
		O->SetObjectField(TEXT("endlessPlay"), Extra);
	}

	// ---- what the end of the round talks about
	const TSharedRef<FJsonObject> News = MakeShared<FJsonObject>();
	for (const FCount& C : AllCounts) News->SetNumberField(C.Field, R.News.*C.Where);
	for (const FSum& S : AllSums) Put(News, S.Field, R.News.*S.Where);
	News->SetStringField(TEXT("bestTrick"), R.News.BestTrick);
	if (R.News.VisitedChestSites.Num())
	{
		FList Visited;
		for (int32 i = 0; i < R.Chests->AllPlaces().Num(); ++i)
			if (R.News.VisitedChestSites.Contains(i)) Visited.Add(MakeShared<FJsonValueNumber>(i));
		News->SetArrayField(TEXT("visitedChestSites"), Visited);
	}
	PutSums<FString>(News, TEXT("tankBy"), R.News.TankBy, [](const FString& N) { return N; });
	PutSums<FString>(News, TEXT("carBy"), R.News.CarBy, [](const FString& N) { return N; });
	PutSums<FString>(News, TEXT("towerBy"), R.News.TowerBy, [](const FString& N) { return N; });
	PutSums<FName>(News, TEXT("doneBy"), R.News.DoneBy, [](const FName& N) { return N.ToString(); });
	O->SetObjectField(TEXT("news"), News);
	O->SetObjectField(TEXT("surprises"), ASurprises::Picture(R));
	// The tide starts during the break before its wave and ebbs during the break after it.
	if (const AMovingWater* MW = AMovingWater::Get(R.GetWorld()); R.Phase == ERoundPhase::Ready && MW && MW->Rise && MW->InRound(R.Serial) && !MW->bHand && !MW->bTestRise)
	{
		const auto Tide = MakeShared<FJsonObject>();
		Tide->SetBoolField(TEXT("up"), MW->Water.bUp);
		Tide->SetNumberField(TEXT("level"), MW->Water.Level); Tide->SetNumberField(TEXT("from"), MW->Water.From);
		Tide->SetNumberField(TEXT("seconds"), MW->Water.Seconds);
		O->SetObjectField(TEXT("tide"), Tide);
	}
	const TSharedRef<FJsonObject> Show = AWaterShow::Picture(R);
	// A second save while picking must keep the catches still waiting for the screen.
	if (R.Chests->Incoming) Show->SetNumberField(TEXT("incoming"), R.Chests->Incoming + Whole(Show, TEXT("incoming"), 8));
	O->SetObjectField(TEXT("waterShow"), Show);
	// What the map itself keeps, like what still lies around after a wave. In a moment the running event's own things are in here too.
	// Nonstop waves overlap. Keep their survivors outside "moment" so this remains
	// a normal, paying checkpoint even to readers which predate the new field.
	// Even with no survivors, the field still owns its dice, puddles and silenced towers.
	if (!bMoment && R.Phase == ERoundPhase::Ready)
	{
		const auto Remaining = MakeShared<FJsonObject>();
		SaveCrowd(R, O, Remaining, Defer);
		O->SetObjectField(TEXT("remaining"), Remaining);
	}
	else if (AMapTricks* MT = AMapTricks::Get(R.GetWorld())) if (const TSharedRef<FJsonObject> Keeps = MT->Kept(); Keeps->Values.Num()) O->SetObjectField(TEXT("mapKeeps"), Keeps);

	// ---- what it pays if nobody ever comes back to it
	const FRoundResult Pays = UProfile::Read(R, R.MapName());
	const TSharedRef<FJsonObject> Result = MakeShared<FJsonObject>();
	Result->SetNumberField(TEXT("cleared"), Pays.Cleared); Result->SetNumberField(TEXT("waves"), Pays.Waves);
	Result->SetBoolField(TEXT("midBoss"), Pays.bMidBoss); Result->SetBoolField(TEXT("endBoss"), Pays.bEndBoss);
	Result->SetNumberField(TEXT("kills"), Pays.Kills); Result->SetNumberField(TEXT("flips"), Pays.Flips); Put(Result, TEXT("seconds"), Pays.Seconds);
	O->SetObjectField(TEXT("result"), Result);
	return O;
}

// ---------------------------------------------------------------- back into the game

void FRoundSave::RestoreUnlockCount(UProfile& Me) const
{
	// Old checkpoints did not record this. Keep their previous behavior on a fresh launch.
	if (Me.bGentle && (IsEndless() || IsFinish(Me))) Me.GivenNow = Whole(Held, TEXT("givenAtWin"), 20);
}

bool FRoundSave::Load(ARoundGame& R, UProfile& Me)
{
	if (!Restore(R, Me)) return false;
	RestoreUnlockCount(Me);
	return true;
}

// Reports and F1 comparisons can restore the world without changing the player's rewards.
bool FRoundSave::Restore(ARoundGame& R, const UProfile& Me)
{
	if (!Has(Me)) return false;
	const TSharedPtr<FJsonObject> O = CompletePicture();
	const FName Mode = Word(TEXT("mode"));
	const bool bEndless = Yes(O, TEXT("endless"));
	const bool bFinish = !bLoadsOther && IsFinish(Me);
	ADamFinale* End = bFinish ? ADamFinale::Get(R.GetWorld()) : nullptr;
	const int32 Wave = Whole(O, TEXT("wave"), 100000);
	{
		const FGameData& Now = FGameData::Get();
		TGuardValue<FName> Then(ARoundGame::Mode, Mode); // a map can have a list of its own
		const int32 Last = Now.Waves(ARoundGame::WaveList(R.MapName()), R.MapName()).Num();
		if (bFinish && (bEndless || Wave != Last || !End || !End->FindAll() || !FFinalePlan::Get().IsReady())) return false;
		if (Word(TEXT("map")) != R.MapName() || !Now.Difficulties.Contains(Word(TEXT("difficulty"))) || !Now.Table("cars").Find(Word(TEXT("car"))) || !Now.Table("drivers").Find(Word(TEXT("driver"))) || !Last || (!bEndless && !bFinish && (Wave < (bLoadsOther ? 0 : 1) || Wave >= Last))) return false;
	}

	// First a new round like any other, then everything that is different.
	FRoundSetup S;
	S.Map = R.MapName(); S.Difficulty = Word(TEXT("difficulty")); S.Car = Word(TEXT("car")); S.Driver = Word(TEXT("driver")); S.Towers = Towers();
	const TSharedPtr<FJsonObject> Levels = Part(O, TEXT("levels"));
	for (const FName P : UProfile::Parts()) S.Levels.Add(P, Whole(Levels, *P.ToString(), UProfile::MostLevels));
	const FName ModeWas = ARoundGame::Mode;
	ARoundGame::Mode = Mode;
	S.bFromMoment = bLoadsOther;
	R.UseSetup(S);
	const bool bHasSeed = O->HasField(TEXT("seed"));
	if (bHasSeed) R.RoundSeed = Whole(O, TEXT("seed"), MAX_int32, MIN_int32, R.RoundSeed);
	R.Restart(bHasSeed);
	ARoundGame::Mode = ModeWas; // F1 decides about the next round, not this one
	const FGameData& D = FGameData::Get(); // not earlier: a restart reads the tables again
	if (const auto Beat = Part(O, TEXT("fightBeat")))
	{
		R.Beat.Steps = uint32(Num(Beat, TEXT("steps"), 0., 4294967295.));
		R.Beat.At = Num(Beat, TEXT("at"), 0., 1e8);
		R.Beat.Left = Num(Beat, TEXT("left"), 0., .05);
		R.Beat.RealLeft = R.Beat.Left;
		R.Beat.Usual = Num(Beat, TEXT("usual"), 0., .1, 1. / 60.);
		R.Beat.bGlides = Yes(Beat, TEXT("glides"));
	}
	if (O->HasField(TEXT("towerClock")))
	{
		R.TowerClock = Num(O, TEXT("towerClock"), 0., 1e8);
		R.LastTowerMidTick = FMath::FloorToInt64(R.TowerClock / .05 + 1e-6);
		R.LastTowerFarTick = FMath::FloorToInt64(R.TowerClock / .1 + 1e-6);
	}
	if (O->HasField(TEXT("playClock"))) R.Surfers->Now = Num(O, TEXT("playClock"), 0., 1e8);
	const double Now = R.Surfers->Clock();

	R.Dice.Initialize(Whole(O, TEXT("dice"), MAX_int32, MIN_int32, R.RoundSeed)); R.Chests->Dice.Initialize(Whole(O, TEXT("lootDice"), MAX_int32, MIN_int32, (int32)((uint32)R.RoundSeed * 13u + 5u)));
	R.Surfers->Dice.Initialize(Whole(O, TEXT("crowdDice"), MAX_int32, MIN_int32, R.RoundSeed));
	if (O->HasField(TEXT("nextWaveIn")))
	{
		R.Nonstop.Seconds = Num(O, TEXT("nextWaveIn"), 0., 10000.);
		R.Nonstop.Whole = Num(O, TEXT("nextWaveWhole"), R.Nonstop.Seconds, 10000., R.Nonstop.Seconds);
		R.Nonstop.LastRide = Now - Num(O, TEXT("sinceRide"), 0., 1e9, 1000.);
		R.Nonstop.LastResume = Now - Num(O, TEXT("sinceResume"), 0., 1e9, 1000.);
		R.Nonstop.Riders = Whole(O, TEXT("riders"), 10000);
		R.CarSpare = Num(O, TEXT("carSpare"), 0., 1e8); R.TankSpare = Num(O, TEXT("tankSpare"), 0., 1e8);
		R.CarSpareAt = Now - Num(O, TEXT("carSpareAgo"), 0., 1e8);
		R.TankSpareAt = Now - Num(O, TEXT("tankSpareAgo"), 0., 1e8);
		R.Surfers->Newer.NextLook = Now + Num(O, TEXT("leaderCheck"), 0., .25);
	}
	if (!bLoadsOther || O->HasField(TEXT("nextWaveIn")))
	{
		R.Surfers->NextId = Whole(O, TEXT("nextSurfer"), 100000000, 1, 1);
		R.Surfers->NextSmallCrest = Now + Num(O, TEXT("crestWait"), 0., 19.);
		R.Surfers->RiderWait = Num(O, TEXT("riderWait"), 0., 2.);
		R.Surfers->BringBackWait = Num(O, TEXT("bringBackWait"), 0., 2., .5);
		// Do not turn a destination that expired in the previous wave back into a live one.
		R.Surfers->RideGoalLeft = Whole(O, TEXT("rideGoalLeft"), 10000);
		R.Surfers->RideGoalUntil = Now + Num(O, TEXT("rideGoalFor"), 0., 10.);
		R.Surfers->RideGoal = FVector2f(Num(O, TEXT("rideGoalX"), -1e6, 1e6), Num(O, TEXT("rideGoalY"), -1e6, 1e6));
	}
	if (TArray<FName> Kinds = Names(O, TEXT("kinds")); Kinds.Num()) { Kinds.RemoveAll([&D](FName K) { return !D.Tower(K) || !D.Tower(K)->bReady; }); if (Kinds.Num()) R.Kinds = Kinds; }
	else if (bEndless) AEndless::AddKinds(&R, R.Kinds); // a save from before the kinds were kept. Endless brings every kind, like when this round went on after its win

	R.bEndless = bEndless; // weapons, towers, and finds all look at the wave and whether this is endless
	R.WaveNow = bEndless ? R.UsualWaves + Whole(O, TEXT("extra"), MostExtra) : Wave;
	if (bEndless) R.AddExtraWave();
	if (const TSharedPtr<FJsonObject> Mains = Part(O, TEXT("mainRoads")); Mains && !R.Roads.Roads.IsEmpty())
	{
		for (const auto& M : Mains->Values)
		{
			if (R.MainRoads.Num() >= 256) break;
			double V = 0.0;
			if (!FCString::IsNumeric(*M.Key) || !M.Value || !M.Value->TryGetNumber(V) || !FMath::IsFinite(V)) continue;
			const int32 W = FCString::Atoi(*M.Key);
			if (W >= 1 && W <= 100000) R.MainRoads.Add(W, (int32)FMath::Clamp(FMath::RoundToInt64(V), (int64)0, (int64)(R.Roads.Roads.Num() - 1)));
		}
	}
	if (const TSharedPtr<FJsonObject> Where = Part(O, TEXT("haunt")); Where && Where->HasField(TEXT("x")) && Where->HasField(TEXT("y")))
	{
		R.Haunt = FVector2f((float)Num(Where, TEXT("x"), -1000000.0, 1000000.0), (float)Num(Where, TEXT("y"), -1000000.0, 1000000.0));
		R.bHaunted = true;
	}

	// ---- the driver, and Kevin's driver of the day
	if (const FName Who = Word(TEXT("acting")); S.Driver == "Kevin" && Who != "Kevin" && D.Table("drivers").Find(Who)) R.Acting = Who;
	R.TakeCar();

	// ---- weapons and effects
	FLoadout& Load = R.Weapons->Load;
	if (const FName First = Word(TEXT("cameWith")); Load.Weapon(First)) R.CarInfo.StartingWeapon = First;
	else if (!O->HasField(TEXT("cameWith")) && (S.Car == "Buggy" || S.Car == "ShoppingCart"))
	{
		// Early saves listed weapons in slot order without naming the starter separately.
		// Keep the original recipe weights too, even after rewriting such a checkpoint.
		const auto Slots = Parts(O, TEXT("weapons"));
		if (!Slots.IsEmpty() && RoundFile::Word(Slots[0], TEXT("name")) == "PersonalWave") R.CarInfo.StartingWeapon = "PersonalWave";
	}
	R.Weapons->Start(R.CarInfo.StartingWeapon);
	R.Weapons->Dice.Initialize(Whole(O, TEXT("arsenalDice"), MAX_int32, MIN_int32, (int32)((uint32)R.RoundSeed * 31u + 7u)));
	const auto Carried = [&O](const TCHAR* Field, int32 Places, TFunctionRef<int32(FName)> Most)
	{
		TArray<FCarried> Out;
		for (const TSharedPtr<FJsonObject>& One : Parts(O, Field))
			if (const FName N = RoundFile::Word(One, TEXT("name")); Out.Num() < Places && !Out.ContainsByPredicate([N](const FCarried& C) { return C.Name == N; }))
				if (const int32 Top = Most(N)) Out.Add({ N, FMath::Clamp(Whole(One, TEXT("level"), 100), 1, Top), false, Yes(One, TEXT("forced")) });
		return Out;
	};
	Load.Weapons = Carried(TEXT("weapons"), FMath::RoundToInt(D.Rule("WeaponSlots")), [&Load](FName N) { return Load.Weapon(N) ? FLoadout::MostWeaponLevel(N) : 0; });
	Load.Effects = Carried(TEXT("effects"), FMath::RoundToInt(D.Rule("EffectSlots")), [&Load, &D](FName N) { return Load.Effect(N) ? FMath::RoundToInt(D.Rule("EffectMaxLevel")) : 0; });
	if (Load.Weapons.IsEmpty()) Load.Weapons = { { R.CarInfo.StartingWeapon, 1 } };
	Load.Merged.Append(Names(O, TEXT("merged")));
	for (const FName N : Names(O, TEXT("thrownOut"))) if (Load.Weapon(N) || Load.Effect(N)) Load.ThrownOut.Add(N);
	R.Weapons->BallHits = Whole(O, TEXT("ballHits"));
	EachSum(O, TEXT("dealt"), [&R](const FString& N, float V) { R.Weapons->Dealt.Add(FName(*N), V); });
	Load.Clock = R.Surfers->Clock();
	R.SeatDriver(); // adds everything up and bolts it onto the car
	if (O->HasField(TEXT("shield"))) R.bShield &= Yes(O, TEXT("shield"));
	R.RiderCredit = Num(O, TEXT("riderCredit"), 0., 1e7);
	// They had their tricks already, so nobody has to hear about it again. The wait before a merge goes on where it was.
	Load.News.Reset();
	for (const TSharedPtr<FJsonObject>& One : Parts(O, TEXT("weapons")))
		if (const FName N = RoundFile::Word(One, TEXT("name")); FCarried* C = Load.Weapons.FindByPredicate([N](const FCarried& X) { return X.Name == N; }))
		{
			if (C->bEvolved) C->Since = Load.Clock - Num(One, TEXT("evolvedFor"), 0.0, 100000.0);
			if (auto* Gun = R.Weapons->Guns.Find(N); Gun && One->HasField(TEXT("nextShot")))
			{
				if (const auto Attack = Part(One, TEXT("attack"))) if (FWeaponAct* Act = R.Weapons->Act(N))
				{
					FMapKeep Read(Attack.ToSharedRef(), true);
					Act->KeepAttack(Read);
				}
				Gun->Next = Now + Num(One, TEXT("nextShot"), -1e8, 10000.);
				Gun->Fired = Now - Num(One, TEXT("firedAgo"), 0., 1e8, 100.);
				Gun->Born = Now - Num(One, TEXT("bornAgo"), 0., 1e8, 100.);
				Gun->Every = Num(One, TEXT("interval"), .001, 10000., 1.);
				if (const int32 Shots = Whole(One, TEXT("shots"))) R.Weapons->Shots.Add(N, Shots);
				if (const int32 Hits = Whole(One, TEXT("hits"))) R.Weapons->Hits.Add(N, Hits);
			}
			R.Weapons->SetBornIn(N, Whole(One, TEXT("bornWave"), 100000, 0, R.WaveNow));
		}

	// ---- towers. One that has no place or no kind any more gives its XP back
	int64 Back = 0;
	TGuardValue<bool> Both(AEndless::bBothPaths, true); // and what is built stays built, whatever F1 says by now
	// A pair is built last, but may have fired before several later towers. Restore their
	// original order only for a complete permutation. Old and damaged lists keep build order.
	TMap<int32, ATowerActor*> Slots;
	TMap<ATowerActor*, float> Damage;
	const auto RestoreTower = [Now, &Slots, &Damage](ATowerActor& T, const TSharedPtr<FJsonObject>& Row)
	{
		const int32 Slot = Whole(Row, TEXT("slot"), MostTowersRead * 2, INDEX_NONE, INDEX_NONE);
		if (Slot >= 0) Slots.Add(Slot, &T);
		if (Row->HasField(TEXT("damage"))) Damage.Add(&T, (float)Num(Row, TEXT("damage"), 0., MostDamage));
		T.Cooldown = Num(Row, TEXT("cooldown"), -1e8, 10000., T.Cooldown);
		T.Charge = Num(Row, TEXT("charge"), 0., 1e6);
		T.bReleased = Yes(Row, TEXT("released")); T.bBeamOn = Yes(Row, TEXT("beam"));
		if (Row->HasField(TEXT("rain"))) T.RainUntil = Now + Num(Row, TEXT("rain"), 0., 10000.);
		T.ParkTime = Num(Row, TEXT("park"), 0., 10000.);
		T.OutTime = Num(Row, TEXT("outTime"), 0., 1e8);
		if (const auto Aim = Part(Row, TEXT("aim")); Aim && !T.Character())
		{
			T.AimPoint = Place(Aim);
			T.Yaw = Num(Aim, TEXT("yaw"), -1e8, 1e8); T.Pitch = Num(Aim, TEXT("pitch"), -90., 90.);
			T.Kick = Num(Aim, TEXT("kick"), 0., 10.); T.Squash = Num(Aim, TEXT("squash"), 0., 1., 1.);
			T.Clock = Num(Aim, TEXT("clock"), 0., 1e8); T.Ramp = Num(Aim, TEXT("ramp"), 0., 1e6, 1.);
			T.LockId = Whole(Aim, TEXT("lock"), 100000000, INDEX_NONE, INDEX_NONE);
			T.Lump = Num(Aim, TEXT("lump"), -1., 1000., -1.);
			// The next shot can fire before the next animation tick.
			// A newly built tower still carries its first-frame squash. A fully grown
			// one no longer recomputes that scale on its own.
			if (T.Squash >= 1.f)
			{
				T.CurrentScale = FVector::OneVector;
				if (!T.bInstanced || T.Pieces.IsEmpty()) T.SetActorScale3D(T.CurrentScale);
			}
			if (Aim->HasField(TEXT("shownKick")))
			{
				TGuardValue<float> Yaw(T.Yaw, float(Num(Aim, TEXT("shownYaw"), -1e8, 1e8, T.Yaw)));
				TGuardValue<float> Pitch(T.Pitch, float(Num(Aim, TEXT("shownPitch"), -90., 90., T.Pitch)));
				TGuardValue<float> Kick(T.Kick, float(Num(Aim, TEXT("shownKick"), 0., 10., T.Kick)));
				T.LastAimYaw = 1e9f; T.bVisualDirty = true;
				T.Animate(0.f, false);
			}
			else T.Animate(0.f, true);
			T.CoreSkipped = Num(Aim, TEXT("skipped"), 0., 1e8); T.bWasCulled = Yes(Aim, TEXT("culled"));
		}
		// Build can start a timer of its own, such as Max Volume's greeting. With a saved
		// clock set, even the absence of a timer is meaningful: it was already ready.
		if (Row->HasField(TEXT("cooldown"))) T.Timers.Reset();
		if (const auto Timers = Part(Row, TEXT("timers"))) for (const auto& Timer : Timers->Values)
		{
			if (T.Timers.Num() >= 128) break;
			const FString Name(Timer.Key);
			if (!Name.IsEmpty() && Name.Len() < NAME_SIZE)
				T.Timers.Add(FName(*Name), Now + Num(Timers, *Name, 0., 10000.));
		}
	};
	TArray<ATowerActor*> Here; // in the order of the file, with holes
	for (const TSharedPtr<FJsonObject>& One : Parts(O, TEXT("towers")))
	{
		if (Here.Num() >= MostTowersRead) break;
		Here.Add(nullptr);
		const FTowerInfo* I = D.Tower(RoundFile::Word(One, TEXT("kind")));
		if (!I) continue;
		const int32 Want[2] = { Whole(One, TEXT("a"), 6), Whole(One, TEXT("b"), 6) }, Id = Whole(One, TEXT("square"), MAX_int32);
		const int32 Worth = One->HasField(TEXT("spent")) ? Whole(One, TEXT("spent")) - CostOf(*I, Want[0], Want[1])
			: Whole(One, TEXT("worth"), 100000000, -100000000);
		const FVector At = Place(One);
		int32 Site = INDEX_NONE;
		if (Yes(One, TEXT("anywhere"))) Site = R.Roads.AddSite(At, (float)Num(One, TEXT("yaw"), -360.0, 360.0), (float)Num(One, TEXT("base"), 0.0, 5000.0)); // exactly where it stood
		// By place first, because squares can be numbered anew.
		else if (Site = R.Roads.Sites.IndexOfByPredicate([&At](const FTowerSite& T) { return FVector::Dist2D(T.Where, At) < 300.0; }); Site == INDEX_NONE) Site = R.Roads.Sites.IndexOfByPredicate([Id, &At](const FTowerSite& T) { return T.Id == Id && FVector::Dist2D(T.Where, At) < 3000.0; });
		if (Site == INDEX_NONE || R.TowerAt(Site)) { Back += (int64)CostOf(*I, Want[0], Want[1]) + Worth; continue; }
		const FTowerSite& Square = R.Roads.Sites[Site];
		// The two that look around stand like before, as long as their place hasn't moved.
		constexpr double Unknown = 1000.0;
		const double Turn = Num(One, TEXT("turn"), -360.0, 360.0, Unknown);
		const bool bAsBefore = Turn != Unknown && TowerFit::LooksAround(I->Name) && FVector::Dist(Square.Where, At) < 1.0;
		ATowerActor* T = R.GetWorld()->SpawnActor<ATowerActor>(ATowerActor::StaticClass(), bAsBefore ? FTransform(FRotator(0, Turn, 0), FVector(Square.Where.X, Square.Where.Y, Num(One, TEXT("foot"), -1000000.0, 1000000.0, Square.Where.Z))) : R.Stand(Site, I->Name));
		if (!T) { Back += (int64)CostOf(*I, Want[0], Want[1]) + Worth; continue; }
		T->Build(&R, I->Name, &Square, R.Towers.Num());
		T->Dice.Initialize(Whole(One, TEXT("dice"), MAX_int32, MIN_int32, T->Dice.GetCurrentSeed()));
		R.Towers.Add(T);
		Here.Last() = T;
		// The shorter path first, or the longer one would close it.
		const int32 First = Want[0] <= Want[1] ? 0 : 1;
		for (const int32 Path : { First, 1 - First }) while (T->Tier[Path] < Want[Path] && T->CanUpgrade(Path)) T->Upgrade(Path);
		Back += (int64)CostOf(*I, Want[0], Want[1]) - CostOf(*I, T->Tier[0], T->Tier[1]); // if this version allows less
		if (AEndless* E = AEndless::Of(&R); E && Worth) E->AddWorth(*T, Worth);
		// Files from before this was kept: the longer path.
		if (const int32 Lead = (int32)Num(One, TEXT("lead"), 0.0, 1.0, Want[0] >= Want[1] ? 0.0 : 1.0); T->Tier[Lead] > 2) AEndless::SetLead(&R, *T, Lead);
		T->bFree = Yes(One, TEXT("free")); T->Bar = (float)Num(One, TEXT("bar"), 0.0, 1e6); // from before towers had savings, both can be there: the free upgrade that waited is still one, and the bar is savings now
		const int32 GoalPath = Whole(One, TEXT("goalPath"), 1);
		T->SetGoal(1 - GoalPath, Whole(One, TEXT("otherGoal"), 6));
		T->SetGoal(GoalPath, Whole(One, TEXT("goalTier"), 6));
		T->bToldReady = T->IsReady();
		if (One->HasField(TEXT("placedIn"))) T->PlacedIn = Whole(One, TEXT("placedIn"));
		T->Earned = (float)Num(One, TEXT("earned"), 0.0, MostDamage); T->EarnedAtWaveStart = (float)Num(One, TEXT("earnedAtStart"), 0.0, MostDamage); T->EarnedLastWave = (float)Num(One, TEXT("earnedLast"), 0.0, MostDamage);
		if (Yes(One, TEXT("out"))) { T->Health = 0.f; T->HurtTower(1.f); }
		else T->Health = (float)Num(One, TEXT("health"), 1.0, T->MaxHealth, T->MaxHealth);
		RestoreTower(*T, One);
		if (T->Character()) T->Character()->PutBack((float)Num(One, TEXT("saved"), 0.0, 1e6)); // last, because the bank spills half when it is knocked out
	}
	TArray<ATowerActor*> Joined; // in the order of the file, with holes
	for (const TSharedPtr<FJsonObject>& Pair : Parts(O, TEXT("merges")))
	{
		if (Joined.Num() >= MostTowersRead / 2) break;
		const int32 One = Whole(Pair, TEXT("one"), Here.Num() - 1, -1, -1), Two = Whole(Pair, TEXT("two"), Here.Num() - 1, -1, -1);
		ATowerActor* Made = One != Two && Here.IsValidIndex(One) && Here.IsValidIndex(Two) && Here[One] && Here[Two] ? MergedTowers::Merge(R, *Here[One], *Here[Two], true) : nullptr;
		if (Made) Made->Dice.Initialize(Whole(Pair, TEXT("dice"), MAX_int32, MIN_int32, Made->Dice.GetCurrentSeed()));
		if (Made) RestoreTower(*Made, Pair);
		Joined.Add(Made);
	}
	bool bComplete = Slots.Num() == R.Towers.Num();
	for (int32 i = 0; bComplete && i < R.Towers.Num(); ++i) bComplete = Slots.Contains(i);
	if (bComplete) for (int32 i = 0; i < R.Towers.Num(); ++i)
	{
		R.Towers[i] = Slots[i];
		R.Towers[i]->Index = i;
	}
	for (const auto& Pair : Damage) R.News.DamageByTowerIndex.Add(Pair.Key->Index, Pair.Value);
	R.LinkTowers();
	{
		// The same numbers as in Picture(): the file's towers with their holes, then the merged ones. The round's own list has another order as soon as one was merged.
		TArray<ATowerActor*> BagTowers = Here;
		BagTowers.Append(Joined);
		FHandbags::Load(R, *O, BagTowers, {});
	}

	// ---- what was found and won. The wheel's blessing also counts for the car's health further down
	if (const TSharedPtr<FJsonObject> One = Part(O, TEXT("finds"))) if (AFinds* Finds = AFinds::Of(&R))
	{
		FFindsKept K;
		K.bDuck = Yes(One, TEXT("duck")); K.bCastle = Yes(One, TEXT("castle")); K.bLeap = Yes(One, TEXT("leap")); K.bFished = Yes(One, TEXT("fished"));
		K.Wheel = Whole(One, TEXT("wheel"), 2); K.CurseEnds = Whole(One, TEXT("curseEnds"));
		K.Blessing = RoundFile::Word(One, TEXT("blessing")); K.Curse = RoundFile::Word(One, TEXT("curse"));
		const FList* Due = nullptr;
		double What = 0.0;
		if (One->TryGetArrayField(TEXT("due"), Due)) for (const TSharedPtr<FJsonValue>& V : *Due) if (K.Due.Num() < 8 && V && V->TryGetNumber(What) && What >= 0.0 && What <= 2.0) K.Due.Add(FMath::RoundToInt32(What));
		Finds->PutBack(K);
	}

	if (bEndless) if (const auto Extra = Part(O, TEXT("endlessPlay"))) if (AEndless* E = AEndless::Of(&R))
	{
		FMapKeep Read(Extra.ToSharedRef(), true);
		const bool bFights = bLoadsOther && Yes(Part(O, TEXT("moment")), TEXT("fights"));
		E->Keep(Read, R.Wave() + (bFights ? 1 : 0));
	}

	// ---- where the round is
	R.Xp = (int32)FMath::Clamp<int64>((int64)Whole(O, TEXT("xp"), 100000000, -100000000) + Back, -100000000, 100000000); // Clamantha's credit goes below zero
	R.bUsedCredit = R.Xp < 0;
	R.XpBank = (float)Num(O, TEXT("xpBank"), 0.0, 1.0);
	R.TankHealth = FMath::Max((float)(Num(O, TEXT("tank"), 1.0, 1e9, R.TankMax) / Num(O, TEXT("tankMax"), 1.0, 1e9, R.TankMax)) * R.TankMax, 1.f);
	R.TankHealth = FMath::Min(R.TankHealth, R.TankMax);
	if (R.WaterTank) R.WaterTank->SetLook(R.TankLook());
	R.Health = (float)Num(O, TEXT("carHealth"), 1.0, R.MaxHealth, R.MaxHealth);
	R.RepairReady = Now + Num(O, TEXT("repairWait"), 0.0, 1000.0);
	if (const auto Drive = Part(O, TEXT("drive")); R.Buggy && Drive && Drive->HasField(TEXT("position")))
	{
		const auto Moment = bLoadsOther ? Part(O, TEXT("moment")) : nullptr;
		const bool bWreck = Yes(Moment, TEXT("lost")) && Yes(Moment, TEXT("wreck"));
		FBuggyMoment::Drive(*R.Buggy, *Drive, true, bWreck);
		R.ChargedUntil = Num(Drive, TEXT("chargedUntil"), 0., Now + 3600.);
		R.ChargeRate = Num(Drive, TEXT("chargeRate"), 0., 100.);
		R.FlyUntil = Num(Drive, TEXT("flyUntil"), 0., Now + 3600.);
		R.FlyReady = Num(Drive, TEXT("flyReady"), 0., Now + 3600.);
		R.FlyDamage = Num(Drive, TEXT("flyDamage"), 0., 1e4, 1.);
		R.bFanGrounded = Yes(Drive, TEXT("fanGrounded"));
		const int32 Launcher = Whole(Drive, TEXT("launchedBy"), MostTowersRead * 2, INDEX_NONE, INDEX_NONE);
		R.LaunchedBy = R.Tower(Launcher) ? Launcher : INDEX_NONE;
		R.Weapons->Landed = Num(Drive, TEXT("landed"), -100., Now, -100.);
		R.Weapons->DriftTime = Num(Drive, TEXT("driftTime"), 0., 1e8);
		if (Drive->HasField(TEXT("repairTime")) && !bWreck)
		{
			R.bInGarage = true;
			R.RepairTime = Num(Drive, TEXT("repairTime"), 0., R.RepairSeconds());
			R.Buggy->HoldAt(FVector(R.Roads.Tank.X, R.Roads.Tank.Y, R.Buggy->GetActorLocation().Z));
			if (R.WaterTank) R.WaterTank->SetGarageBusy(true);
		}
	}
	if (const double IceRest = R.IceAgeRest(), IceLeft = Num(O, TEXT("iceAgeLeft"), 0.0, IceRest); IceLeft > 0.0) R.LastIceAge = Now + IceLeft - IceRest;

	// ---- what the end of the round talks about
	const TSharedPtr<FJsonObject> News = Part(O, TEXT("news"));
	for (const FCount& C : AllCounts) R.News.*C.Where = Whole(News, C.Field);
	for (const FSum& X : AllSums) R.News.*X.Where = (float)Num(News, X.Field, 0.0, X.Most);
	R.News.BestTrick = Text(News, TEXT("bestTrick"));
	R.News.RoundSeconds = Num(O, TEXT("roundSeconds"), 0., 1e9, R.News.RoundSeconds);
	R.News.ExactSeconds = Num(O, TEXT("exactSeconds"), 0., 1e9, R.News.RoundSeconds);
	const FList* Visited = nullptr;
	if (News && News->TryGetArrayField(TEXT("visitedChestSites"), Visited))
	{
		for (const auto& Entry : *Visited)
		{
			double Site = 0;
			if (Entry && Entry->TryGetNumber(Site) && Site >= 0 && Site < R.Chests->AllPlaces().Num() && Site == int32(Site))
				R.News.VisitedChestSites.Add(int32(Site));
		}
	}
	EachSum(News, TEXT("tankBy"), [&R](const FString& N, float V) { R.News.TankBy.Add(N, V); });
	EachSum(News, TEXT("carBy"), [&R](const FString& N, float V) { R.News.CarBy.Add(N, V); });
	EachSum(News, TEXT("towerBy"), [&R](const FString& N, float V) { R.News.TowerBy.Add(N, V); });
	EachSum(News, TEXT("doneBy"), [&R](const FString& N, float V) { R.News.DoneBy.Add(FName(*N), V); });

	// ---- what lay around
	if (const TSharedPtr<FJsonObject> Rested = Part(O, TEXT("restedMerges")))
	{
		for (const auto& M : Rested->Values)
		{
			if (R.Chests->Rested.Num() >= 64) break;
			double Ago = 0.0;
			if (!M.Key.IsEmpty() && M.Key.Len() < NAME_SIZE && M.Value && M.Value->TryGetNumber(Ago) && FMath::IsFinite(Ago) && Ago >= 0.0)
				R.Chests->Rested.Add(FName(*M.Key), Load.Clock - FMath::Clamp(Ago, 0.0, 100000.0));
		}
	}
	R.Chests->RolledIn = Whole(O, TEXT("rolledIn"), 100000, -1, -1); R.Chests->Rolled = Whole(O, TEXT("rolled"), 1000); R.Chests->ThrownOuts = Whole(O, TEXT("thrownOuts"), 1000);
	R.Chests->Incoming = Whole(Part(O, TEXT("waterShow")), TEXT("incoming"), 8);
	R.Chests->Seen += R.Chests->Incoming;
	for (const TSharedPtr<FJsonObject>& One : Parts(O, TEXT("chests")))
	{
		if (R.Chests->Boxes.Num() >= MostChestsRead) break;
		R.Chests->PutBack(Place(One), Yes(One, TEXT("jump")), Yes(One, TEXT("gold")), (float)Num(One, TEXT("left"), 0.0, 1000.0), (float)Num(One, TEXT("falls"), 0.0, 1.0, -1.0));
	}
	for (const TSharedPtr<FJsonObject>& One : Parts(O, TEXT("chestsDue")))
	{
		if (R.Chests->Plan.Num() >= MostChestsRead) break;
		if (const int32 At = Whole(One, TEXT("place"), 100000, 0, -1); R.Chests->Places.IsValidIndex(At)) R.Chests->Plan.Add({ Now + Num(One, TEXT("in"), 0.0, 10000.0), At });
	}
	R.Chests->Plan.Sort([](const ALootField::FPlan& A, const ALootField::FPlan& B) { return A.At < B.At; });
	const auto RestoreStars = [&](const TCHAR* Key, int32 Limit)
	{
		for (const auto& One : Parts(O, Key))
		{
			if (R.Drops.Num() >= Limit) break;
			const FVector At = Place(One);
			const auto Start = Part(One, TEXT("from"));
			R.Drops.Add({ At, float(Num(One, TEXT("xp"), 0., 10000.)), float(Num(One, TEXT("age"), 0., 1000.)),
				float(Num(One, TEXT("fly"), -1., 1., -1.)), Start ? Place(Start) : At, Yes(One, TEXT("afloat")),
				float(Num(One, TEXT("pace"), .01, 100., 4.5)) });
		}
	};
	RestoreStars(TEXT("stars"), 300);
	if (R.Drops.Num() == 300) RestoreStars(TEXT("moreStars"), 65536);
	for (const TSharedPtr<FJsonObject>& One : Parts(O, TEXT("signs")))
	{
		if (R.Chests->Signs.Num() >= MostSignsRead) break;
		FOffer F;
		F.Name = RoundFile::Word(One, TEXT("name")); F.bEffect = Yes(One, TEXT("effect")); F.LeadsTo = RoundFile::Word(One, TEXT("leadsTo")); F.bCompletes = Yes(One, TEXT("completes"));
		if (const FName E = RoundFile::Word(One, TEXT("evolves")); FLoadout::Evolution(E)) { F.Evolves = E; F.Key = RoundFile::Word(One, TEXT("key")); F.bEvolves = Yes(One, TEXT("evolvesNow")); }
		const int32 Top = F.bEffect ? (Load.Effect(F.Name) ? FMath::RoundToInt(D.Rule("EffectMaxLevel")) : 0) : (Load.Weapon(F.Name) ? FLoadout::MostWeaponLevel(F.Name) : 0);
		if (Top <= 0) continue;
		F.To = Whole(One, TEXT("to"), Top, 1, 1); F.From = Whole(One, TEXT("from"), F.To); F.Rarity = Whole(One, TEXT("rarity"), 2);
		R.Chests->Signs.Add(F);
	}
	// Older checkpoints could keep all three cards after the chosen one had landed.
	// A live offer always starts at the carried level. Its target is strictly higher.
	const bool bAlreadyTaken = R.Chests->Signs.ContainsByPredicate([&Load](const FOffer& F)
	{
		return F.To > F.From && (F.bEffect ? Load.EffectLevel(F.Name) : Load.WeaponLevel(F.Name)) == F.To;
	});
	if (bAlreadyTaken) R.Chests->Signs.Reset();
	R.Chests->OpenLuck = float(Num(O, TEXT("openLuck"), -1.0, 10000.0, -1.0));
	R.Chests->Always = EFullPrize(Whole(O, TEXT("fullAlways"), 3)); R.Chests->Points = Whole(O, TEXT("chestPoints"), 1000000); R.Chests->FullOnes = Whole(O, TEXT("fullChests"), 100000);
	if (Yes(O, TEXT("asks"))) R.Chests->Open(Yes(O, TEXT("goldSigns")), R.Chests->OpenLuck);
	else if (R.Chests->Signs.Num() || Yes(O, TEXT("fullChest")))
	{
		// A full chest was counted when dealt. Opening it again could count it twice or ask about another merge.
		R.Chests->bFull = R.Chests->Signs.IsEmpty();
		for (const FOffer& F : R.Chests->Signs) for (const FName N : { F.Name, F.LeadsTo }) R.Weapons->Preload(N);
		R.Chests->bOpenGold = Yes(O, TEXT("goldSigns")); R.Chests->bPicking = true;
		R.Freeze(true);
		R.Noise2D("LootOpen");
	}
	R.Chests->Opened = Whole(O, TEXT("boxesOpened")); R.Chests->Missed = Whole(O, TEXT("boxesMissed"));
	R.Chests->EnemyDrops = Whole(O, TEXT("enemyDrops")); R.Chests->MarkedDrops = Whole(O, TEXT("markedDrops"));
	R.Chests->MapDrops = Whole(O, TEXT("mapDrops"));
	ASurprises::Load(R, Part(O, TEXT("surprises")));
	if (bAlreadyTaken || Yes(O, TEXT("took"))) ASurprises::PickDone(&R); // the chest that ran away may owe another one
	if (const auto Tide = Part(O, TEXT("tide"))) if (AMovingWater* MW = AMovingWater::Get(R.GetWorld()); MW && MW->Rise)
	{
		MW->Water.bUp = Yes(Tide, TEXT("up"));
		// A float lerp from the high level can finish a few millionths below Low.
		// Keep its actual endpoint so a round trip is stable, even at the end of the ebb.
		const double Low = MW->Rise->Low - .00001, High = MW->Rise->High + .00001;
		MW->Water.Level = Num(Tide, TEXT("level"), Low, High, MW->Rise->Low);
		MW->Water.From = Num(Tide, TEXT("from"), Low, High, MW->Water.Level);
		MW->Water.Seconds = MW->Water.Was = Num(Tide, TEXT("seconds"), -1., 1e8, 1000.);
		MW->Water.Clock = Now;
		MW->ApplyRestored(R);
		// A save on the exact frame the wave ends may precede Decide(). Let the next tick turn the water.
		MW->bWants = MW->Water.bUp;
	}
	AWaterShow::Load(R, Part(O, TEXT("waterShow")));
	// Redwater has just added the unopened chests on the boats. They were already
	// included in the total. Older saves keep the count reconstructed by both loaders.
	R.Chests->Seen = Whole(O, TEXT("boxesSeen"), 100000000, R.Chests->Seen, R.Chests->Seen);
	const auto Remaining = Part(O, TEXT("remaining"));
	TArray<int32> KeptIds;
	if (!bFinish && Remaining && !(bLoadsOther && Part(O, TEXT("moment")))) KeptIds = PutCrowd(R, Remaining);
	AMapTricks::PickedUp(R, Part(O, TEXT("mapKeeps")), KeptIds);
	Of = &R; Serial = R.Serial; bLeft = bTravels = false;
	if (bFinish)
	{
		bLeft = true; // Watch must not discard the win while its ending is still in progress.
		R.Phase = ERoundPhase::Won;
		R.News.Ended = R.Crowd()->Clock();
		R.FreeCar();
		End->NewRound();
		End->bWonBefore = Yes(O, TEXT("seenBefore"));
		End->KingAt = Place(O);
		End->KingYaw = float(Num(O, TEXT("finishYaw"), -360., 360.));
		End->Begin(EFinaleAct::Win);
		End->PaidRound = Whole(O, TEXT("finishPoints"));
	}
	return true;
}

// ---------------------------------------------------------------- any moment, for reports, pictures and tests

bool FRoundSave::HasGuest() const { return Guest.IsValid() && Guest->FromMoment(); }

void FRoundCrowdCopy::Expand(const TSharedRef<FJsonObject>& M) const
{
	FList Who, Leaving;
	Who.Reserve(Rows.Num());
	for (const FRow& Row : Rows)
	{
		const FSurfer& S = Row.State;
		const FKind& Kind = Kinds[Row.Kind];
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		if (S.bDead)
		{
			// RemoveAtSwap will fill this place from the back when the wipeout ends.
			// Without it the live crowd changes order, including who gets the next seat.
			One->SetNumberField(TEXT("slot"), Who.Num() + Leaving.Num());
			One->SetStringField(TEXT("kind"), Kind.Name);
			One->SetNumberField(TEXT("id"), S.Id); One->SetNumberField(TEXT("road"), S.Road);
			One->SetNumberField(TEXT("model"), S.Model);
			FSurfer Fall = S;
			FMapKeep Write(One, false);
			SurferKeep::Wipeout(Write, Fall, Now);
			Leaving.Add(MakeShared<FJsonValueObject>(One));
			continue;
		}
		One->SetStringField(TEXT("kind"), Kind.Name); One->SetNumberField(TEXT("road"), S.Road); One->SetNumberField(TEXT("along"), S.Along); One->SetNumberField(TEXT("off"), S.Off);
		One->SetNumberField(TEXT("x"), S.Pos.X); One->SetNumberField(TEXT("y"), S.Pos.Y); One->SetNumberField(TEXT("z"), S.Pos.Z);
		One->SetNumberField(TEXT("id"), S.Id);
		if (Row.bRobbed) One->SetBoolField(TEXT("robbed"), true);
		if (!Kind.bBoss) One->SetNumberField(TEXT("model"), S.Model);
		FSurfer Copy = S;
		FMapKeep Write(One, false);
		SurferKeep::Fighter(Write, Copy, Now, LastRoad, LastTower, Kind.bBoss, Kind.bKite, &Row.RestNames);
		if (S.bChestCarrier) One->SetBoolField(TEXT("carrier"), true);
		if (S.bExtraRider) One->SetBoolField(TEXT("extraRider"), true);
		// A rider has either a destination inland or a timed crossing. A surfer
		// swept along by a weapon also has mood Ride, but owns neither route.
		if (S.Mood == ESurferMood::Ride && S.bSurfsToCar && (S.bRidesIn || S.bRodeToCar || S.bInBreaker))
		{
			const TSharedRef<FJsonObject> Board = MakeShared<FJsonObject>();
			Board->SetNumberField(TEXT("age"), S.MoodTime); Board->SetNumberField(TEXT("yaw"), S.Yaw);
			Board->SetNumberField(TEXT("vx"), S.Vel.X); Board->SetNumberField(TEXT("vy"), S.Vel.Y);
			if (S.bInBreaker)
			{
				Board->SetNumberField(TEXT("centreX"), S.CrestCentre.X); Board->SetNumberField(TEXT("centreY"), S.CrestCentre.Y);
				Board->SetNumberField(TEXT("slotX"), S.CrestSlot.X); Board->SetNumberField(TEXT("slotY"), S.CrestSlot.Y);
				if (S.bCommitted) Board->SetBoolField(TEXT("committed"), true);
				Board->SetNumberField(TEXT("checkAt"), S.RideSide);
				Board->SetNumberField(TEXT("spread"), S.Look);
				Board->SetNumberField(TEXT("lane"), S.CrestLane);
				Board->SetNumberField(TEXT("startX"), S.CrestStart.X); Board->SetNumberField(TEXT("startY"), S.CrestStart.Y);
				Board->SetNumberField(TEXT("turn"), S.RideTo.Y);
			}
			else if (S.bRidesIn) { Board->SetNumberField(TEXT("toX"), S.RideTo.X); Board->SetNumberField(TEXT("toY"), S.RideTo.Y); }
			else { Board->SetNumberField(TEXT("crossing"), S.RideCrossing); Board->SetNumberField(TEXT("again"), S.CarAgain - Now); }
			One->SetObjectField(TEXT("board"), Board);
		}
		if (S.SoftUntil > Now) One->SetNumberField(TEXT("soft"), S.SoftUntil - Now);
		if (S.GroggyUntil > Now)
		{
			One->SetNumberField(TEXT("groggy"), S.GroggyUntil - Now);
			if (S.StopUntil == S.GroggyUntil && S.SoftUntil <= Now) One->SetBoolField(TEXT("waitingAtTank"), true);
		}
		if (S.StopUntil > Now && S.StopUntil <= S.SoftUntil && S.StopClip == ESurferClip::WhichWay)
			One->SetNumberField(TEXT("wipedOut"), S.StopUntil - Now);
		if (S.Part != 1.f) One->SetNumberField(TEXT("part"), S.Part);
		One->SetNumberField(TEXT("health"), S.Health); One->SetNumberField(TEXT("most"), S.MaxHealth); One->SetNumberField(TEXT("hits"), S.Hits);
		if (S.bFree) { One->SetBoolField(TEXT("free"), true); One->SetNumberField(TEXT("leaveAt"), S.LeaveAt); One->SetNumberField(TEXT("gate"), S.Gate); }
		if (S.FooledRest > Now) One->SetNumberField(TEXT("fooledRest"), S.FooledRest - Now);
		if (S.Turns > 0) One->SetNumberField(TEXT("turns"), S.Turns);
		if (Row.Fresh) One->SetObjectField(TEXT("fresh"), Row.Fresh);
		Who.Add(MakeShared<FJsonValueObject>(One));
	}
	M->SetArrayField(TEXT("surfers"), Who);
	if (Leaving.Num()) M->SetArrayField(TEXT("wipeouts"), Leaving);
}

void FRoundSave::SaveCrowd(const ARoundGame& R, const TSharedRef<FJsonObject>& O, const TSharedRef<FJsonObject>& M, FRoundCrowdCopy* Defer)
{
	const double Now = R.Surfers->Clock();
	// The next few arrivals of a kind share their predecessor's route. Spawn below
	// also plans walks, so these go back only after every existing surfer is present.
	const auto Walks = MakeShared<FJsonObject>();
	for (const auto& Entry : R.Surfers->Plans)
	{
		const auto& P = Entry.Value;
		if (P.Left <= 0 || P.Until < Now) continue;
		const auto Plan = MakeShared<FJsonObject>();
		Plan->SetNumberField(TEXT("left"), P.Left); Plan->SetNumberField(TEXT("gate"), P.Gate);
		Plan->SetNumberField(TEXT("until"), P.Until - Now); Plan->SetBoolField(TEXT("free"), P.bFree);
		Plan->SetNumberField(TEXT("leaveAt"), P.LeaveAt);
		Walks->SetObjectField(Entry.Key, Plan);
	}
	M->SetObjectField(TEXT("walks"), Walks);
	FList Shots;
	if (R.Effects) for (const FFxShot& Shot : R.Effects->Shots)
	{
		if (!Shot.FiredBy || !Shot.bHasTowerFlight) continue;
		const auto Row = MakeShared<FJsonObject>();
		Row->SetNumberField(TEXT("tower"), Shot.FiredBy->Index);
		Put(Row, TEXT("kind"), Shot.FiredBy->Info->Name);
		FFxShot Copy = Shot;
		FMapKeep Write(Row, false);
		TowerFlightKeep::Keep(Copy.TowerFlight, Copy, Write, R.Roads.Roads.Num() - 1);
		Shots.Add(MakeShared<FJsonValueObject>(Row));
	}
	if (Shots.Num()) M->SetArrayField(TEXT("towerShots"), Shots);
	FRoundCrowdCopy Immediate;
	FRoundCrowdCopy& Copy = Defer ? *Defer : Immediate;
	Copy.Now = Now; Copy.LastRoad = R.Roads.Roads.Num() - 1; Copy.LastTower = R.Towers.Num() - 1;
	Copy.Rows.Reserve(R.Surfers->Surfers.Num());
	TMap<const FEnemyInfo*, int32> Kinds;
	TMap<int32, int32> SavedSurferIds;
	SavedSurferIds.Reserve(R.Surfers->Surfers.Num());
	bool bWipeouts = false;
	for (const FSurfer& S : R.Surfers->Surfers)
	{
		if (S.bOurs || !S.Info) continue;
		int32* Kind = Kinds.Find(S.Info);
		if (!Kind)
		{
			const int32 Index = Copy.Kinds.Add({ S.Info->Name.ToString(), S.Info->bBoss, S.Info->Name == "KiteSurfer" });
			Kind = &Kinds.Add(S.Info, Index);
		}
		Copy.Rows.Emplace(S, *Kind, R.Surfers->Newer.Robbed.Contains(S.Id));
		if (S.bDead) { bWipeouts = true; continue; }
		if (FFreshBosses::Knows(S))
		{
			const auto Fresh = MakeShared<FJsonObject>();
			R.Surfers->Fresh.SaveBoss(S, *Fresh);
			if (!Fresh->Values.IsEmpty()) Copy.Rows.Last().Fresh = Fresh;
		}
		SavedSurferIds.Add(S.Id, SavedSurferIds.Num());
	}
	if (Defer)
	{
		// Reserve the original key order, even when a later field also holds IDs.
		M->SetArrayField(TEXT("surfers"), FList());
		if (bWipeouts) M->SetArrayField(TEXT("wipeouts"), FList());
	}
	else Copy.Expand(M);
	const auto Jobs = MakeShared<FJsonObject>();
	FMapKeep Work(Jobs, false, &SavedSurferIds);
	R.Surfers->Special.SaveProgress(Work);
	R.Surfers->Newer.Chains.SaveProgress(Work);
	M->SetObjectField(TEXT("jobs"), Jobs);
	if (AStormTide* Tide = AStormTide::Here(R.GetWorld()))
	{
		const auto Surf = MakeShared<FJsonObject>();
		FMapKeep Write(Surf, false, &SavedSurferIds);
		Tide->KeepRiders(Write);
		if (Surf->Values.Num()) M->SetObjectField(TEXT("stormRiders"), Surf);
	}
	if (ASurprises* Odd = ASurprises::Of(&R))
	{
		const auto Active = MakeShared<FJsonObject>();
		FMapKeep Write(Active, false, &SavedSurferIds);
		if (Odd->Small.KeepActive(*R.Surfers->Round, Write)) M->SetObjectField(TEXT("activeSurprise"), Active);
	}
	if (ADropShow* River = ADropShow::Here(R.GetWorld()))
	{
		const auto Regatta = MakeShared<FJsonObject>();
		FMapKeep Write(Regatta, false, &SavedSurferIds);
		River->KeepRace(Write);
		if (Regatta->Values.Num()) M->SetObjectField(TEXT("regatta"), Regatta);
	}
	// Whoever a map holds is in the list above, so what the map keeps is written again with their places in it.
	if (AMapTricks* MT = AMapTricks::Get(R.GetWorld())) if (const TSharedRef<FJsonObject> Keeps = MT->Kept(&SavedSurferIds); Keeps->Values.Num()) O->SetObjectField(TEXT("mapKeeps"), Keeps);
	if (SavedSurferIds.Num())
	{
		TMap<const ATowerActor*, int32> SnapTowerIds;
		for (int32 i = 0; i < R.Towers.Num(); ++i) if (R.Towers[i]) SnapTowerIds.Add(R.Towers[i], i);
		FHandbags::Save(R, *M, SnapTowerIds, SavedSurferIds);
	}
	{
		const TSharedRef<FJsonObject> Fresh = MakeShared<FJsonObject>();
		R.Surfers->Fresh.SaveField(*Fresh);
		if (!Fresh->Values.IsEmpty()) M->SetObjectField(TEXT("fresh"), Fresh);
	}
}

TSharedRef<FJsonObject> FRoundSave::Snap(const ARoundGame& R, const UProfile& Me)
{
	const TSharedRef<FJsonObject> O = Picture(R, Me, true), M = MakeShared<FJsonObject>();
	const bool bFights = R.Phase != ERoundPhase::Ready;
	const double Now = R.Surfers->Clock();
	if (bFights) O->SetNumberField(TEXT("wave"), FMath::Max(R.WaveNow - 1, 0)); // the last one that was cleared, like between waves
	if (!R.bSetup)
	{
		// A robot's round has no garage. This is the car it drives.
		const TSharedRef<FJsonObject> Levels = MakeShared<FJsonObject>();
		for (const TPair<FName, int32>& L : FCarModel::Levels(R.CarStage)) Levels->SetNumberField(L.Key.ToString(), L.Value);
		O->SetObjectField(TEXT("levels"), Levels);
	}

	M->SetBoolField(TEXT("fights"), bFights);
	if (R.Phase == ERoundPhase::Lost)
	{
		M->SetBoolField(TEXT("lost"), true);
		M->SetBoolField(TEXT("wreck"), R.bWrecked);
	}
	if (R.Buggy)
	{
		const TSharedRef<FJsonObject> Car = MakeShared<FJsonObject>();
		const FBuggyState& State = R.Buggy->GetState();
		PutPlace(Car, R.Buggy->GetActorLocation());
		Put(Car, TEXT("yaw"), R.Buggy->GetActorRotation().Yaw); Put(Car, TEXT("speed"), State.ForwardSpeed / 100.f); Put(Car, TEXT("boost"), State.Boost);
		M->SetObjectField(TEXT("car"), Car);
	}
	SaveCrowd(R, O, M);
	FList Next;
	if (bFights)
	{
		M->SetNumberField(TEXT("seconds"), Now - R.WaveClock);
		M->SetNumberField(TEXT("rush"), R.RushAt > 0.0 ? R.RushAt - Now : 0.0);
		M->SetBoolField(TEXT("shield"), R.bShield);
		M->SetNumberField(TEXT("waveSize"), R.WaveSize);
		M->SetNumberField(TEXT("waveKills"), R.News.WaveKills);
		M->SetNumberField(TEXT("riderCredit"), R.RiderCredit);
		M->SetBoolField(TEXT("crowned"), R.bCrowned);
		if (R.Surfers->NextSmallCrest > Now) M->SetNumberField(TEXT("nextCrest"), R.Surfers->NextSmallCrest - Now);
		for (const ARoundGame::FGroup& G : R.Queue)
		{
			const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
			One->SetNumberField(TEXT("in"), G.At - Now); Put(One, TEXT("kind"), G.Enemy); One->SetNumberField(TEXT("count"), G.Count); One->SetNumberField(TEXT("road"), G.Road);
			if (G.bChest) One->SetBoolField(TEXT("carrier"), true);
			if (G.bRidesIn) One->SetBoolField(TEXT("ridesIn"), true);
			if (G.bLooked) One->SetBoolField(TEXT("looked"), true);
			if (G.TurnedFrom != INDEX_NONE) One->SetNumberField(TEXT("turnedFrom"), G.TurnedFrom);
			if (G.EscortDelay > 0.f) One->SetNumberField(TEXT("escort"), G.EscortDelay);
			Next.Add(MakeShared<FJsonValueObject>(One));
		}
		M->SetArrayField(TEXT("queue"), Next);
		FList ChestPlan;
		for (const ALootField::FPlan& P : R.Chests->Plan)
		{
			const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
			One->SetNumberField(TEXT("in"), P.At - Now); One->SetNumberField(TEXT("place"), P.Place);
			ChestPlan.Add(MakeShared<FJsonValueObject>(One));
		}
		M->SetArrayField(TEXT("plan"), ChestPlan);
		if (R.Thrower)
		{
			FList Items, ItemWait;
			for (int32 i = 0; i < AItemThrower::Slots; ++i)
			{
				Items.Add(MakeShared<FJsonValueNumber>(R.Thrower->Count[i]));
				ItemWait.Add(MakeShared<FJsonValueNumber>(FMath::RoundToDouble(double(R.Thrower->Wait[i]) * 100.0) / 100.0));
			}
			M->SetArrayField(TEXT("items"), Items);
			M->SetArrayField(TEXT("itemWait"), ItemWait);
		}
	}
	if (AMapTricks* MT = AMapTricks::Get(R.GetWorld()); MT && MT->Plan)
	{
		const TSharedRef<FJsonObject> Ev = MakeShared<FJsonObject>();
		Ev->SetNumberField(TEXT("stage"), (int32)MT->Clock.Stage);
		Ev->SetNumberField(TEXT("seconds"), MT->Clock.Seconds);
		Ev->SetBoolField(TEXT("happened"), MT->Clock.bHappened);
		Ev->SetNumberField(TEXT("wait"), MT->Clock.Wait);
		Ev->SetBoolField(TEXT("asked"), MT->Clock.bAsked); Ev->SetBoolField(TEXT("ending"), MT->Clock.bEnough);
		Ev->SetNumberField(TEXT("served"), MT->Clock.Served);
		M->SetObjectField(TEXT("mapEvent"), Ev);
	}
	if (const AMovingWater* MW = AMovingWater::Get(R.GetWorld()); MW && MW->Rise)
	{
		const TSharedRef<FJsonObject> W = MakeShared<FJsonObject>();
		W->SetBoolField(TEXT("up"), MW->Water.bUp);
		W->SetNumberField(TEXT("level"), MW->Water.Level);
		W->SetNumberField(TEXT("from"), MW->Water.From);
		W->SetNumberField(TEXT("seconds"), MW->Water.Seconds);
		M->SetObjectField(TEXT("water"), W);
	}
	O->SetObjectField(TEXT("moment"), M);
	return O;
}

bool FRoundSave::LoadOther(ARoundGame& R, const UProfile& Me, const TSharedRef<FJsonObject>& Given)
{
	Open();
	const TSharedPtr<FJsonObject> Mine = Held;
	const TWeakObjectPtr<const ARoundGame> WasOf = Of;
	const int32 MyRounds = Rounds, WasSerial = Serial;
	const bool bWaits = Has(Me), bWasLeft = bLeft, bTravelled = bTravels;
	Held = Given; Rounds = Me.Payouts();
	bLoadsOther = true;
	const bool bGood = Restore(R, Me); // it says no before it touches anything
	bLoadsOther = false;
	Held = Mine; Rounds = MyRounds; bTravels = bTravelled;
	if (!bGood) { Of = WasOf; Serial = WasSerial; bLeft = bWasLeft; return false; }
	// If the player was in the middle of a round, that one now waits on the title.
	Of.Reset(); Serial = -1; bLeft = bWaits; bOwnWaits = bWaits;
	Guest = &R;
	const auto Moment = Part(Given, TEXT("moment"));
	PutMoment(R, Moment, Part(Part(Given, TEXT("drive")), TEXT("position")).IsValid());
	// Only practice can contain the end of a fight. Restore the result without replaying Lose or paying again.
	if (Yes(Moment, TEXT("lost")))
	{
		R.Phase = ERoundPhase::Lost;
		R.bWrecked = Yes(Moment, TEXT("wreck"));
		if (R.bWrecked) R.Health = 0.f;
		else R.TankHealth = 0.f;
		R.News.Ended = R.Surfers->Clock();
		R.Queue.Reset();
	}
	return true;
}

void FRoundSave::PutMoment(ARoundGame& R, const TSharedPtr<FJsonObject>& M, bool bHasDrive)
{
	if (!M) return;
	const FGameData& D = FGameData::Get();
	const auto Has = [](const TSharedPtr<FJsonObject>& O, const TCHAR* Field) { return O && O->HasField(Field); };
	if (const TSharedPtr<FJsonObject> Car = Part(M, TEXT("car")); !bHasDrive && R.Buggy && Has(Car, TEXT("x")) && Has(Car, TEXT("y")))
	{
		// A legacy moment has only heading and forward speed. Use the original ground placement.
		FVector At = Place(Car);
		if (!Has(Car, TEXT("z"))) At.Z = R.Surfers->GroundHere(FVector2f(At.X, At.Y));
		if (Has(Car, TEXT("boost"))) { R.Buggy->AddBoost(-1.f); R.Buggy->AddBoost((float)Num(Car, TEXT("boost"), 0.0, 1.0)); }
		R.Buggy->PlaceAt(At, FRotator(0, Num(Car, TEXT("yaw"), -360.0, 360.0), 0).Vector(), (float)Num(Car, TEXT("speed"), 0.0, 120.0));
	}
	double Now = R.Surfers->Clock();
	if (Yes(M, TEXT("fights")))
	{
		const int32 DiceWas = R.Dice.GetCurrentSeed(), LootDiceWas = R.Chests->Dice.GetCurrentSeed();
		struct FBefore { ATowerActor* Tower; float Start, Earned, Charge; double Rain; bool bReleased, bBeam; };
		TArray<FBefore> Before;
		for (ATowerActor* T : R.Towers) if (T) Before.Add({ T, T->EarnedAtWaveStart, T->EarnedLastWave, T->Charge, T->RainUntil, T->bReleased, T->bBeamOn });
		R.StartWave();
		R.Dice.Initialize(DiceWas); R.Chests->Dice.Initialize(LootDiceWas);
		for (const FBefore& B : Before)
		{
			B.Tower->EarnedAtWaveStart = B.Start; B.Tower->EarnedLastWave = B.Earned;
			B.Tower->Charge = B.Charge; B.Tower->RainUntil = B.Rain;
			B.Tower->bReleased = B.bReleased; B.Tower->bBeamOn = B.bBeam;
		}
		const double Since = Num(M, TEXT("seconds"), 0.0, 10000.0);
		R.WaveClock = R.News.WaveStarted = Now - Since;
		if (Has(M, TEXT("shield"))) R.bShield = Yes(M, TEXT("shield"));
		R.News.WaveKills = Whole(M, TEXT("waveKills"));
		R.RiderCredit = Num(M, TEXT("riderCredit"), 0., 1e7);
		R.bCrowned = Yes(M, TEXT("crowned"));
		if (Has(M, TEXT("waveSize"))) R.WaveSize = Whole(M, TEXT("waveSize"), 100000, 0, R.WaveSize);
		if (ACrowd::bBreakingWaves && Has(M, TEXT("nextCrest"))) R.Surfers->NextSmallCrest = Now + Num(M, TEXT("nextCrest"), 0., 19.);
		if (Has(M, TEXT("queue")))
		{
			R.Queue.Reset();
			if (!R.Roads.Roads.IsEmpty())
				for (const TSharedPtr<FJsonObject>& One : Parts(M, TEXT("queue")))
				{
					if (R.Queue.Num() >= MostQueueRead) break;
					const FName Kind = RoundFile::Word(One, TEXT("kind"));
					if (!D.Table("enemies").Find(Kind)) continue;
					R.Queue.Add({ Now + Num(One, TEXT("in"), -10000.0, 10000.0), Kind, Whole(One, TEXT("count"), 200, 1),
						Whole(One, TEXT("road"), R.Roads.Roads.Num() - 1), (float)Num(One, TEXT("escort"), 0.0, 10000.0),
						Whole(One, TEXT("turnedFrom"), R.Roads.Roads.Num() - 1, INDEX_NONE, INDEX_NONE),
						Yes(One, TEXT("carrier")), Yes(One, TEXT("ridesIn")), Yes(One, TEXT("looked")) });
				}
			// Do not permute simultaneous landings when the saved queue is already ordered.
			for (int32 i = 1; i < R.Queue.Num(); ++i) if (R.Queue[i].At < R.Queue[i-1].At)
			{
				R.Queue.StableSort([](const ARoundGame::FGroup& A, const ARoundGame::FGroup& B) { return A.At < B.At; });
				break;
			}
		}
		else
		{
			// Whoever landed before this moment is in the list of surfers, or beaten.
			for (ARoundGame::FGroup& G : R.Queue) G.At -= Since;
			R.Queue.RemoveAll([Now](const ARoundGame::FGroup& G) { return G.At < Now; });
		}
		if (Has(M, TEXT("rush"))) { const double In = Num(M, TEXT("rush"), 0.0, 10000.0); R.RushAt = In > 0.0 ? Now + In : 0.0; }
		else if (R.RushAt > 0.0) R.RushAt = R.RushAt - Since > Now ? R.RushAt - Since : 0.0;
		if (Has(M, TEXT("plan")))
		{
			R.Chests->Plan.Reset();
			if (!R.Chests->Places.IsEmpty())
				for (const TSharedPtr<FJsonObject>& One : Parts(M, TEXT("plan")))
				{
					if (R.Chests->Plan.Num() >= MostChestsRead) break;
					R.Chests->Plan.Add({ Now + Num(One, TEXT("in"), 0.0, 10000.0), Whole(One, TEXT("place"), R.Chests->Places.Num() - 1) });
				}
			R.Chests->Plan.Sort([](const ALootField::FPlan& A, const ALootField::FPlan& B) { return A.At < B.At; });
		}
		else
		{
			for (ALootField::FPlan& C : R.Chests->Plan) C.At -= Since;
			R.Chests->Plan.RemoveAll([Now](const ALootField::FPlan& C) { return C.At < Now; });
		}
		if (R.Thrower)
		{
			const FList* Items = nullptr;
			if (M->TryGetArrayField(TEXT("items"), Items))
				for (int32 i = 0; i < AItemThrower::Slots && i < Items->Num(); ++i)
					if (double V = 0.0; (*Items)[i] && (*Items)[i]->TryGetNumber(V) && FMath::IsFinite(V))
						R.Thrower->Count[i] = (int32)FMath::Clamp(FMath::RoundToInt64(V), (int64)0, (int64)100);
			const FList* Waits = nullptr;
			if (M->TryGetArrayField(TEXT("itemWait"), Waits))
				for (int32 i = 0; i < AItemThrower::Slots && i < Waits->Num(); ++i)
					if (double V = 0.0; (*Waits)[i] && (*Waits)[i]->TryGetNumber(V) && FMath::IsFinite(V))
						R.Thrower->Wait[i] = (float)FMath::Clamp(V, 0.0, 1000.0);
		}
	}
	if (const TSharedPtr<FJsonObject> Ev = Part(M, TEXT("mapEvent"))) if (AMapTricks* MT = AMapTricks::Get(R.GetWorld()))
	{
		MT->Clock.Reset();
		MT->Clock.Stage = (EMapEvent)Whole(Ev, TEXT("stage"), (int32)EMapEvent::Now, 0);
		MT->Clock.Seconds = (float)Num(Ev, TEXT("seconds"), 0.0, 10000.0);
		MT->Clock.bHappened = Yes(Ev, TEXT("happened"));
		MT->Clock.Wait = (float)Num(Ev, TEXT("wait"), -1.0, 10000.0, -1.0);
		MT->Clock.Served = Whole(Ev, TEXT("served"), 100000, -1, -1);
		MT->Clock.bAsked = Yes(Ev, TEXT("asked")); MT->Clock.bEnough = Yes(Ev, TEXT("ending"));
	}
	if (const TSharedPtr<FJsonObject> W = Part(M, TEXT("water"))) if (AMovingWater* MW = AMovingWater::Get(R.GetWorld()); MW && MW->Rise)
	{
		MW->Water.bUp = Yes(W, TEXT("up"));
		MW->Water.Level = (float)Num(W, TEXT("level"), -100.0, 1000.0, MW->Rise->Low);
		MW->Water.From = (float)Num(W, TEXT("from"), -100.0, 1000.0, MW->Water.Level);
		MW->Water.Seconds = MW->Water.Was = (float)Num(W, TEXT("seconds"), -1.0, 10000.0, 1000.0);
		MW->Water.Clock = Now;
		MW->ApplyRestored(R);
	}
	const auto LoadedSurferIds = PutCrowd(R, M);
	// Map events refer to places in the file, even if a missing enemy left a hole.
	if (AMapTricks* MT = AMapTricks::Get(R.GetWorld()))
	{
		TMap<int32, int32> NewIds;
		for (int32 i = 0; i < LoadedSurferIds.Num(); ++i) if (LoadedSurferIds[i]) NewIds.Add(i, LoadedSurferIds[i]);
		MT->ApplyRestored(R, Now, MT->LastKept, &NewIds);
	}
}

TArray<int32> FRoundSave::PutCrowd(ARoundGame& R, const TSharedPtr<FJsonObject>& M)
{
	const FGameData& D = FGameData::Get();
	const auto Has = [](const TSharedPtr<FJsonObject>& O, const TCHAR* Field) { return O && O->HasField(Field); };
	ACrowd& C = *R.Surfers;
	const double Now = C.Clock();
	const int32 Seed = C.Dice.GetCurrentSeed();
	int32 NextId = C.NextId;
	int32 Room = 1600; // more than F1 allows at once, so nobody gets lost on the way through a file
	TArray<int32> LoadedSurferIds;
	if (!R.Roads.Roads.IsEmpty())
	for (const TSharedPtr<FJsonObject>& One : Parts(M, TEXT("surfers")))
	{
		const FName Kind = RoundFile::Word(One, TEXT("kind"));
		if (Room-- <= 0 || !D.Table("enemies").Find(Kind)) { LoadedSurferIds.Add(0); continue; }
		const int32 Road = Whole(One, TEXT("road"), R.Roads.Roads.Num() - 1);
		const FVector At = Place(One);
		const bool bPlace = Has(One, TEXT("x")) && Has(One, TEXT("y"));
		const float Long = R.Roads.Roads[Road].Length(), Along = Has(One, TEXT("along")) || !bPlace ? (float)Num(One, TEXT("along"), 0.0, Long) : R.Roads.Roads[Road].Closest(FVector2f(At.X, At.Y));
		// Set the ID before Spawn registers this enemy with the crowd and special jobs.
		const int32 Id = Whole(One, TEXT("id"), 100000000);
		C.NextId = Id && !C.IdIndex.Contains(Id) ? Id : NextId;
		FSurfer& S = R.Surfers->Spawn(Kind, Road, Along, (float)Num(One, TEXT("off"), -5000.0, 5000.0), 1.f, 1.f);
		NextId = FMath::Max(NextId, C.NextId);
		if (Has(One, TEXT("mood"))) S.Off = Num(One, TEXT("off"), -5000., 5000.);
		S.bChestCarrier = Yes(One, TEXT("carrier"));
		if (!S.Info->bBoss && Has(One, TEXT("model")))
			S.Model = Whole(One, TEXT("model"), FMath::Max(C.Kind(S).Looks.Num() - 1, 0), 0, S.Model);
		if (!S.bChestCarrier && Kind == "SurferLeader" && Yes(One, TEXT("robbed")))
		{
			C.Newer.Robbed.Add(S.Id);
			if (S.Kind) S.Model = 1;
		}
		S.bExtraRider = S.Info->bCrowd && !S.bChestCarrier && Yes(One, TEXT("extraRider"));
		if (One->HasField(TEXT("part"))) S.Part = (float)Num(One, TEXT("part"), 0.01, 100.0);
		S.MaxHealth = (float)Num(One, TEXT("most"), 0.01, MostDamage, S.MaxHealth); S.Health = (float)Num(One, TEXT("health"), 0.01, S.MaxHealth, S.MaxHealth); S.Hits = (float)Num(One, TEXT("hits"), 0.0, 1000.0, 1.0);
		if (Has(One, TEXT("free")) || bPlace) { S.bFree = Yes(One, TEXT("free")); S.LeaveAt = (float)Num(One, TEXT("leaveAt"), 0.0, Long); S.Gate = FMath::RoundToInt32(Num(One, TEXT("gate"), -1.0, FWalkGrid::Gates - 1.0, -1.0)); }
		if (bPlace) { S.Pos = S.Was = Has(One, TEXT("z")) ? At : FVector(At.X, At.Y, R.Surfers->GroundHere(FVector2f(At.X, At.Y)) + S.Lift); }
		if (const double RestLeft = Num(One, TEXT("fooledRest"), 0.0, 1000.0); RestLeft > 0.0) S.FooledRest = Now + RestLeft;
		S.Turns = Whole(One, TEXT("turns"), 10);
		if (S.Info->bBoss) { S.Boss.Act = EBossAct::None; S.Boss.Wait[0] = 5.f; S.Boss.Wait[1] = 6.f; S.Boss.Wait[2] = 7.f; if (const float Share = S.Health / S.MaxHealth; S.Kind) S.Model = Share > FBossMoves::Of(S, TEXT("Step1"), .66f) ? 0 : Share > FBossMoves::Of(S, TEXT("Step2"), .33f) ? 1 : 2; } // it's been here for a while, and looks like it
		else if (bPlace)
		{
			const TSharedPtr<FJsonObject> Board = Part(One, TEXT("board"));
			const bool bIn = Has(Board, TEXT("toX")) && Has(Board, TEXT("toY"));
			const bool bCrossing = !bIn && Num(Board, TEXT("crossing"), 0., 45.) > 0.;
			const bool bCrest = ACrowd::bBreakingWaves && !bIn && !bCrossing && Has(Board, TEXT("centreX")) && Has(Board, TEXT("centreY"));
			if (ACrowd::bBreakingWaves && S.Info->bCrowd && Has(One, TEXT("soft")))
			{
				S.SoftUntil = Now + Num(One, TEXT("soft"), 0., BreakingWaves::ExposedSeconds);
				S.NextAttack = FMath::Max(S.NextAttack, S.SoftUntil);
			}
			if (S.Info->bCrowd && (bIn || bCrossing || bCrest) && !S.bChestCarrier && R.Surfers->Grid.IsLoaded())
			{
				R.Surfers->SetMood(S, ESurferMood::Ride);
				S.bSurfsToCar = true;
				S.bRidesIn = bIn;
				S.bRodeToCar = bCrossing;
				S.MoodTime = float(Num(Board, TEXT("age"), 0., 45.));
				S.Yaw = S.WasYaw = float(Num(Board, TEXT("yaw"), -360., 360.));
				S.Vel = FVector(Num(Board, TEXT("vx"), -6500., 6500.), Num(Board, TEXT("vy"), -6500., 6500.), 0.);
				if (bCrest)
				{
					S.bInBreaker = true;
					S.CrestCentre = FVector2f(Num(Board, TEXT("centreX"), -1e6, 1e6), Num(Board, TEXT("centreY"), -1e6, 1e6));
					S.CrestSlot = FVector2f(Num(Board, TEXT("slotX"), -5000., 5000.), Num(Board, TEXT("slotY"), -1500., 1500.));
					S.bCommitted = S.bFree && Yes(Board, TEXT("committed"));
					S.RideSide = float(Num(Board, TEXT("checkAt"), 0., 19.));
					if (Has(Board, TEXT("spread"))) S.Look = float(Num(Board, TEXT("spread"), 0., 1.));
					S.CrestLane = uint8(Whole(Board, TEXT("lane"), 4, 0, S.Id % 5));
					const FVector2f Landing = R.Roads.Roads[Road].At(0.f);
					S.CrestStart = FVector2f(Num(Board, TEXT("startX"), -1e6, 1e6, Landing.X), Num(Board, TEXT("startY"), -1e6, 1e6, Landing.Y));
					S.RideTo.Y = float(Num(Board, TEXT("turn"), -1., 1.));
				}
				else if (bIn) S.RideTo = FVector2f(Num(Board, TEXT("toX"), -1e6, 1e6), Num(Board, TEXT("toY"), -1e6, 1e6));
				else
				{
					S.RideCrossing = float(Num(Board, TEXT("crossing"), 0., 45.));
					S.CarAgain = Now + Num(Board, TEXT("again"), 0., 45.);
				}
				R.Surfers->Play(S, ESurferClip::Ride);
			}
			else
			{
				if (!Has(One, TEXT("mood")) || Whole(One, TEXT("mood")) == int32(ESurferMood::Ride))
					R.Surfers->WalkOn(S);
				if (ACrowd::bBreakingWaves && S.Info->bCrowd && Has(One, TEXT("groggy")))
				{
					S.GroggyUntil = Now + Num(One, TEXT("groggy"), 0., 180.);
					if (Yes(One, TEXT("waitingAtTank"))) { S.StopUntil = S.GroggyUntil; S.StopClip = ESurferClip::WhichWay; }
				}
				if (S.SoftUntil > Now && Has(One, TEXT("wipedOut")))
				{
					S.StopUntil = Now + Num(One, TEXT("wipedOut"), 0., S.SoftUntil - Now);
					S.StopClip = ESurferClip::WhichWay;
					S.MoodTime = float(BreakingWaves::ExposedSeconds - (S.SoftUntil - Now));
				}
			}
		}
		if (Has(One, TEXT("mood")))
		{
			FMapKeep Read(One.ToSharedRef(), true);
			SurferKeep::Fighter(Read, S, Now, R.Roads.Roads.Num() - 1, R.Towers.Num() - 1, S.Info->bBoss, S.Info->Name == "KiteSurfer");
			if (S.TankSlot != INDEX_NONE && S.Mood == ESurferMood::HitTank) C.TakenSlots.Add(S.TankSlot);
			else S.TankSlot = INDEX_NONE;
		}
		// The newer bosses own their active move, including the busy state outside the ordinary act range.
		if (FFreshBosses::Knows(S)) C.Fresh.LoadBoss(S, Part(One, TEXT("fresh")).Get());
		LoadedSurferIds.Add(S.Id);
	}
	C.NextId = NextId;
	if (R.Effects && R.Roads.Roads.Num()) for (const auto& Row : Parts(M, TEXT("towerShots")))
	{
		if (R.Effects->Shots.Num() >= 1024) break;
		const FName Kind = RoundFile::Word(Row, TEXT("kind"));
		ATowerActor* Tower = R.Tower(Whole(Row, TEXT("tower"), MostTowersRead * 2, INDEX_NONE, INDEX_NONE));
		if (!Tower || !Tower->Info || Tower->Info->Name != Kind || (Kind != "WaterCannon" && Kind != "Freezer")) continue;
		FFxShot Shot;
		Shot.From = Shot.To = Tower->GetActorLocation();
		Shot.Look = Kind == "Freezer" ? EFxLook::Snow : EFxLook::Water;
		Shot.bHasTowerFlight = true;
		FMapKeep Read(Row.ToSharedRef(), true);
		TowerFlightKeep::Keep(Shot.TowerFlight, Shot, Read, R.Roads.Roads.Num() - 1);
		FTowerFlight::Bind(*Tower, Shot);
		// Throw() would apply the player's effect size to this shot a second time.
		R.Effects->Shots.Add(MoveTemp(Shot));
	}
	if (const auto Walks = Part(M, TEXT("walks")))
	{
		C.Plans.Reset();
		for (const auto& Entry : Walks->Values)
		{
			const FString Key(Entry.Key);
			if (C.Plans.Num() >= 512) break;
			if (!Key.Len() || Key.Len() >= NAME_SIZE) continue;
			if (const auto Plan = Part(Walks, *Key))
			{
				auto& P = C.Plans.Add(Key);
				P.Left = Whole(Plan, TEXT("left"), 10000);
				P.Gate = Whole(Plan, TEXT("gate"), FWalkGrid::Gates - 1, INDEX_NONE, INDEX_NONE);
				P.Until = Now + Num(Plan, TEXT("until"), 0., 6.);
				P.bFree = Yes(Plan, TEXT("free")); P.LeaveAt = Num(Plan, TEXT("leaveAt"), 0., 10000.);
			}
		}
	}
	if (const auto Leaving = Parts(M, TEXT("wipeouts")); Leaving.Num() && R.Roads.Roads.Num())
	{
		TArray<FSurfer> All;
		int32 Live = 0;
		for (const auto& One : Leaving)
		{
			if (All.Num() >= 4096) break;
			const int32 Id = Whole(One, TEXT("id"), 100000000);
			const int32 Slot = Whole(One, TEXT("slot"), 4096);
			const FName Kind = RoundFile::Word(One, TEXT("kind"));
			if (!Id || C.IdIndex.Contains(Id) || !D.Table("enemies").Find(Kind) || Slot < All.Num()) continue;
			while (Live < C.Surfers.Num() && All.Num() < Slot) All.Add(MoveTemp(C.Surfers[Live++]));
			C.IdIndex.Add(Id, All.Num());
			FSurfer& Fall = All.AddDefaulted_GetRef();
			Fall.Id = Id; Fall.Info = &D.Enemy(Kind); Fall.Kind = C.KindOf(Kind);
			Fall.Road = Whole(One, TEXT("road"), R.Roads.Roads.Num() - 1);
			Fall.Model = Whole(One, TEXT("model"), FMath::Max(C.Kind(Fall).Looks.Num() - 1, 0));
			Fall.bDead = true; Fall.Health = 0.f; Fall.Mood = ESurferMood::Fly;
			FMapKeep Read(One.ToSharedRef(), true);
			SurferKeep::Wipeout(Read, Fall, Now);
			Fall.Was = Fall.Pos; Fall.WasYaw = Fall.Yaw;
		}
		while (Live < C.Surfers.Num()) All.Add(MoveTemp(C.Surfers[Live++]));
		C.RestoreSurfers(MoveTemp(All));
	}
	TMap<int32, int32> Ids;
	for (int32 i = 0; i < LoadedSurferIds.Num(); ++i) if (LoadedSurferIds[i]) Ids.Add(i, LoadedSurferIds[i]);
	if (const auto Jobs = Part(M, TEXT("jobs")))
	{
		FMapKeep Read(Jobs.ToSharedRef(), true, &Ids);
		C.Special.SaveProgress(Read);
		C.Newer.Chains.SaveProgress(Read);
	}
	if (const auto Surf = Part(M, TEXT("stormRiders"))) if (AStormTide* Tide = AStormTide::Here(R.GetWorld()))
	{
		FMapKeep Read(Surf.ToSharedRef(), true, &Ids);
		Tide->KeepRiders(Read);
	}
	if (const auto Active = Part(M, TEXT("activeSurprise"))) if (ASurprises* Odd = ASurprises::Of(&R))
	{
		FMapKeep Read(Active.ToSharedRef(), true, &Ids);
		Odd->Small.KeepActive(R, Read);
	}
	if (const auto Regatta = Part(M, TEXT("regatta"))) if (ADropShow* River = ADropShow::Here(R.GetWorld()))
	{
		FMapKeep Read(Regatta.ToSharedRef(), true, &Ids);
		River->KeepRace(Read);
	}
	C.FillCells();
	if (M->HasField(TEXT("handbags")))
	{
		// Replace any bags loaded from Picture() with the mid-wave moment's bags (which include fighting surfers).
		FHandbags::Clear(R);
		TArray<ATowerActor*> SnapTowers;
		for (ATowerActor* TowerPtr : R.Towers) SnapTowers.Add(TowerPtr);
		FHandbags::Load(R, *M, SnapTowers, LoadedSurferIds);
	}
	if (const TSharedPtr<FJsonObject> Fresh = Part(M, TEXT("fresh"))) R.Surfers->Fresh.LoadField(*Fresh);
	// Creating the actors above spent random numbers a second time.
	C.Dice.Initialize(Seed);
	return LoadedSurferIds;
}

// ---------------------------------------------------------------- trying things out

FString FRoundSave::Told(const UProfile& Me)
{
	if (!Has(Me)) return TEXT("nothing");
	return FString::Printf(TEXT("%s, %s, %d towers, %d weapons, %d XP, %s, capture %.2f ms, text %.2f ms, files %.2f ms"), *Word(TEXT("map")).ToString(), *Line(), Parts(Held, TEXT("towers")).Num(), Parts(Held, TEXT("weapons")).Num(), Whole(Held, TEXT("xp")), bUnsaved ? TEXT("NOT written") : TEXT("written"), LookMs, TextMs, FilesMs);
}

namespace
{
	/** A tower as it really is, merged ones too. Comparing the files alone would only find what is written into them. */
	struct FStanding { FName Kind; FVector At; float Yaw, Base; FIntPoint Tiers, Look; bool bOut; };

	TArray<FStanding> Standing(const ARoundGame& R)
	{
		TArray<FStanding> Out;
		for (const ATowerActor* T : R.AllTowers()) if (T && T->Info && T->Site)
		{
			const bool bWalks = T->Info->Name == "HermitCrab"; // Sublet goes for walks, so only his place counts
			Out.Add({ T->Info->Name, bWalks ? T->Site->Where : T->GetActorLocation(), bWalks ? 0.f : (float)T->GetActorRotation().Yaw, T->Site->Base, FIntPoint(T->Tier[0], T->Tier[1]), AEndless::LookOf(&R, *T), T->IsBroken() });
		}
		return Out;
	}

	/** The first tower that isn't there again. Merged ones may have another number in the list, so the order doesn't count. */
	FString Moved(const TArray<FStanding>& Was, const TArray<FStanding>& Is)
	{
		for (const FStanding& W : Was)
			if (!Is.ContainsByPredicate([&W](const FStanding& N) { return N.Kind == W.Kind && N.At.Equals(W.At, 2.0) && FMath::Abs(FMath::FindDeltaAngleDegrees(N.Yaw, W.Yaw)) < 1.f && FMath::Abs(N.Base - W.Base) < 1.f && N.Tiers == W.Tiers && N.Look == W.Look && N.bOut == W.bOut; }))
				return TEXT("the tower ") + W.Kind.ToString();
		return Was.Num() == Is.Num() ? FString() : FString(TEXT("how many towers there are"));
	}
}

/** Setting a car's rotation can change the last bit of it. Nothing else in the drive may differ. */
static bool SameDrive(const TSharedPtr<FJsonObject>& Was, const TSharedPtr<FJsonObject>& New)
{
	const auto Near = [](const TSharedPtr<FJsonObject>& A, const TSharedPtr<FJsonObject>& B, const TCHAR* Field)
	{
		double One = 0., Two = 0.;
		return A && B && A->TryGetNumberField(Field, One) && B->TryGetNumberField(Field, Two) && FMath::Abs(One - Two) < 1e-12;
	};
	const auto Same = MakeShared<FJsonObject>();
	Same->Values = New->Values;
	const TSharedPtr<FJsonObject> A = Part(Was, TEXT("axis")), B = Part(New, TEXT("axis"));
	if (Near(A, B, TEXT("x")) && Near(A, B, TEXT("y")) && Near(A, B, TEXT("z")) && Near(Was, New, TEXT("w")))
	{
		Same->SetField(TEXT("axis"), Was->TryGetField(FString(TEXT("axis"))));
		Same->SetField(TEXT("w"), Was->TryGetField(FString(TEXT("w"))));
	}
	return FJsonValue::CompareEqual(FJsonValueObject(Was), FJsonValueObject(Same));
}

FString FRoundSave::Compare(ARoundGame& Round, const UProfile& Me)
{
	if (!bOn || !CanKeep(Round)) return TEXT("Only between waves, after the first one");
	Keep(Round, Me);
	const TSharedPtr<FJsonObject> Was = CompletePicture();
	const TArray<FStanding> Stood = Standing(Round);
	if (!Restore(Round, Me)) return TEXT("This round can't be loaded");
	Keep(Round, Me);
	FString Off = Moved(Stood, Standing(Round));
	const TSharedPtr<FJsonObject> After = CompletePicture();
	for (const auto& F : Was->Values)
	{
		const TSharedPtr<FJsonValue> New = After->TryGetField(FString(F.Key));
		if (New && (FJsonValue::CompareEqual(*F.Value, *New) || (FString(F.Key) == TEXT("drive") && SameDrive(Part(Was, TEXT("drive")), Part(After, TEXT("drive")))))) continue;
		Off += (Off.IsEmpty() ? TEXT("") : TEXT(", ")) + FString(F.Key);
	}
	return Off;
}

void FRoundSave::Example(ARoundGame& R)
{
	if (!R.HasSetup()) return;
	if (!R.IsEndless()) R.SkipTo(FMath::Min(4, R.WaveCount()));
	R.Xp += 5000;
	for (int32 i = 0; i < R.Kinds.Num() && i < R.Roads.Sites.Num(); ++i)
	{
		ATowerActor* T = R.TowerAt(i);
		if (!T) T = R.Build(i, R.Kinds[i]);
		if (!T) continue;
		while (T->Tier[1] < i % 3 && T->CanUpgrade(1)) T->Upgrade(1);
		while (T->Tier[0] < i + 1 && T->CanUpgrade(0)) T->Upgrade(0);
		T->Feed(T->BarSize() * .4f);
	}
	if (R.Towers.Num() > 1) { R.Towers[0]->HurtTower(R.Towers[0]->MaxHealth * .5f); R.Towers[1]->Health = 0.f; R.Towers[1]->HurtTower(1.f); }
	R.LinkTowers();
	int32 Level = 1;
	for (const FName N : { FName("SharkPack"), FName("BeachBall"), FName("FireTrail") }) R.Weapons->Load.Give(N, Level++ % 3 + 1);
	for (int32 i = 0; i < 2 && i < R.Weapons->Load.EffectNames().Num(); ++i) R.Weapons->Load.Give(R.Weapons->Load.EffectNames()[i], i + 1);
	R.Weapons->Refresh();
	R.Xp = 777;
	R.HurtTank(R.TankMax * .3f, R.WaterTank ? R.WaterTank->GetActorLocation() : FVector::ZeroVector);
	R.HurtCar(R.MaxHealth * .25f);
	R.Chests->DropAhead();
}

FString FRoundSave::Tricky(ARoundGame& R)
{
	if (!R.HasSetup() || R.GetPhase() != ERoundPhase::Ready) return FString();
	Example(R);
	const int32 Had = R.Xp;
	R.Xp += 100000;
	TArray<FString> Got;
	const auto Grow = [](ATowerActor& T, int32 A, int32 B) { const int32 Want[2] = { A, B }, First = A <= B ? 0 : 1; for (const int32 P : { First, 1 - First }) while (T.Tier[P] < Want[P] && T.CanUpgrade(P)) T.Upgrade(P); };
	// Around the tank, every 8 metres
	const auto Look = [&R](FName Type, TFunctionRef<bool(const FBuildSpot&)> Takes)
	{
		if (!FBuildRules::Knows(R) || !FBuildRules::bAnywhere) return;
		for (int32 X = -120; X <= 120; X += 8) for (int32 Y = -120; Y <= 120; Y += 8) if (const FBuildSpot S = FBuildRules::Check(R, R.Map().Tank + FVector2f(X, Y) * 100.f, Type); S.bOk && Takes(S)) return;
	};
	// ---- a merged one, as steep as it gets
	FBuildSpot Best;
	Look("Freezer", [&Best](const FBuildSpot& S) { if (!Best.bOk || S.Base > Best.Base) Best = S; return false; });
	if (ATowerActor* One = Best.bOk ? R.BuildAt(Best, "Freezer") : nullptr)
	{
		ATowerActor* Two = nullptr;
		for (int32 k = 0; k < 16 && !Two; ++k)
			if (const FBuildSpot S = FBuildRules::Check(R, FVector2f(FVector2D(Best.Where)) + FVector2f(FMath::Cos(k * PI / 8.f), FMath::Sin(k * PI / 8.f)) * FBuildRules::SnapTo * 100.f, "WaterCannon"); S.bOk && FVector::Dist2D(S.Where, Best.Where) < 2200.) Two = R.BuildAt(S, "WaterCannon");
		if (Best.Base > 0.f) Got.Add(TEXT("a slope"));
		Grow(*One, 6, 2);
		if (Two) { Grow(*Two, 2, 6); if (MergedTowers::Merge(R, *Two, *One)) Got.Add(TEXT("a merged tower")); }
	}
	// ---- Kicker, who looks around before she decides how to stand. Then something beside her, so she would decide again.
	ATowerActor* Ramp = nullptr;
	Look("RampTower", [&R, &Ramp](const FBuildSpot& S) { Ramp = R.BuildAt(S, "RampTower"); return true; });
	if (Ramp)
	{
		Got.Add(TEXT("a ramp"));
		const FVector Before = Ramp->GetActorLocation() + Ramp->GetActorRightVector() * 1700.;
		if (const FBuildSpot S = FBuildRules::Check(R, FVector2f(Before.X, Before.Y), "LightningTower"); S.bOk) R.BuildAt(S, "LightningTower");
	}
	// ---- in endless, two long paths. The second one leads until the first one is finished.
	if (R.IsEndless() && AEndless::BothPaths(&R))
	{
		int32 n = 0;
		for (ATowerActor* T : R.Towers) if (T && T->Site && !T->Site->bAdded && !T->IsKnockedOut() && n < 2) { Grow(*T, 0, 4); Grow(*T, n++ ? 6 : 5, 4); }
		if (n) Got.Add(TEXT("two long paths"));
	}
	R.LinkTowers();
	R.Xp = Had;
	return Got.IsEmpty() ? FString(TEXT("No room on this map")) : TEXT("With ") + FString::Join(Got, TEXT(", "));
}

#endif
