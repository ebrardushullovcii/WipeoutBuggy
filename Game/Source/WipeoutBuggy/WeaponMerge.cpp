#include "WeaponMerge.h"
#include "Misc/FileHelper.h"
#include "RoundController.h"
#include "RoadTrip.h"
#include "RoundGame.h"
#include "TankActor.h"
#include "TripArms.h"
#include "TuneMenu.h"
#include "TunePanel.h"

void FMergeNumbers::RebuildCache()
{
	NameIndex.Reset();
	PairIndex.Reset();
	Effective.SetNumUninitialized(File.Num());
	NameIndex.Reserve(File.Num());
	PairIndex.Reserve(File.Num());
	for (int32 Idx = 0; Idx < File.Num(); ++Idx)
	{
		const FMergeLine& L = File[Idx];
		NameIndex.Add(L.Name, Idx);
		PairIndex.Add({ L.Merge, L.Stat }, Idx);
		const float* OverrideVal = Mine.Find(L.Name);
		Effective[Idx] = OverrideVal ? *OverrideVal : L.Value;
	}
}

void FMergeNumbers::Read()
{
	if (bRead && LastReadFrame == GFrameCounter) return;
	LastReadFrame = GFrameCounter;
	bRead = true;
	TArray<FString> Rows, OfTrips;
	if (!FFileHelper::LoadFileToStringArray(Rows, *(FGameData::Folder() / TEXT("merge_effect_stats.csv")))) return; // keeps the old numbers
	// The merges only Road Trip has.
	if (FFileHelper::LoadFileToStringArray(OfTrips, *(FGameData::Folder() / TEXT("trip_arm_effects.csv")))) for (int32 i = 1; i < OfTrips.Num(); ++i) Rows.Add(OfTrips[i]);
	TArray<FMergeLine> New;
	for (int32 i = 1; i < Rows.Num(); ++i)
	{
		TArray<FString> Cells;
		Rows[i].TrimStartAndEnd().ParseIntoArray(Cells, TEXT(","), false);
		if (Cells.Num() < 4) continue;
		FMergeLine& L = New.AddDefaulted_GetRef();
		L.Name = FName(*Cells[0]); L.Merge = FName(*Cells[1]); L.Stat = FName(*Cells[2]); L.Value = FCString::Atof(*Cells[3]);
	}
	if (New.Num())
	{
		File = MoveTemp(New);
		RebuildCache();
	}
}

const TArray<FMergeLine>& FMergeNumbers::Lines() { if (!bRead) Read(); return File; }

float FMergeNumbers::Value(FName Row)
{
	if (!bRead) Read();
	if (const int32* Idx = NameIndex.Find(Row)) return Effective[*Idx];
	if (const float* M = Mine.Find(Row)) return *M;
	return 0.f;
}

void FMergeNumbers::Change(FName Row, float To)
{
	if (!bRead) Read();
	const int32* Idx = NameIndex.Find(Row);
	if (Idx && FMath::IsNearlyEqual(File[*Idx].Value, To, 0.0001f))
	{
		Mine.Remove(Row);
		Effective[*Idx] = File[*Idx].Value;
	}
	else
	{
		Mine.Add(Row, To);
		if (Idx) Effective[*Idx] = To;
	}
}

float FMergeNumbers::Get(FName Merge, FName Stat)
{
	if (!bRead) Read();
	const int32* Idx = PairIndex.Find({ Merge, Stat });
	return Idx ? Effective[*Idx] : 0.f;
}

bool FMergeNumbers::On(FName Merge)
{
	static const FName OnStat(TEXT("On"));
	return bAll && Get(Merge, OnStat) > 0.5f;
}

bool FMergeAct::Fighting() const { return Round().GetPhase() == ERoundPhase::Fighting && Crowd().Alive() > 0; }

FVector FMergeAct::TankAt() const
{
	if (const ATankActor* T = Round().Tank()) return T->GetActorLocation();
	if (Cast<ARoadTrip>(&Round())) return CarAt(); // on the road there is nothing else to look after
	const FVector2f P = Round().Map().Tank;
	return OnFloor(P, CarAt().Z);
}

void FMergeAct::Daze(FSurfer& S, float Seconds) const
{
	if (S.bDead || Seconds <= 0.f) return;
	Crowd().Stop(S, Seconds, false, INDEX_NONE, !S.Info->bBoss);
}

/** All effects on two pages of the F1 menu: what is on, and every number. */
namespace MergePage
{
	static bool Shown(UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C && C->GetRound() && C->GetRound()->Arms();
	}

	static FString NameOf(const TCHAR* Merge)
	{
		for (const FDataRow& R : FGameData::Get().TripTable("weapons").Rows) if (R.Cells[0] == Merge) return R.Text("DisplayName");
		return Merge;
	}

	/** StandSeconds becomes "stand seconds". */
	static FString Spaced(const FString& Stat)
	{
		FString Out;
		for (const TCHAR C : Stat) { if (FChar::IsUpper(C) && Out.Len()) Out += TEXT(' '); Out += FChar::ToLower(C); }
		return Out;
	}

	/** bTrip: only the merges that Road Trip has for itself, otherwise only the others. */
	static void Switches(FTunePage& P, bool bTrip)
	{
		if (!bTrip) P.Switch(TEXT("All merge effects"), "MergeAll", [] { return FMergeNumbers::bAll; }, [](bool b) { FMergeNumbers::bAll = b; }).Starts(1);
		for (const FMergeEffect* E : FMergeEffect::All())
		{
			if (FTripArms::Is(E->Merge) != bTrip) continue;
			const FName Row(*(FString(E->Merge) + TEXT("_On")));
			const FMergeLine* L = FMergeNumbers::Lines().FindByPredicate([Row](const FMergeLine& X) { return X.Name == Row; });
			P.Switch(*(NameOf(E->Merge) + TEXT(": ") + E->Text), FName(*(TEXT("Merge") + Row.ToString())), [Row] { return FMergeNumbers::Value(Row) > 0.5f; }, [Row](bool b) { FMergeNumbers::Change(Row, b ? 1.f : 0.f); }).Starts(L && L->Value > 0.5f ? 1 : 0);
		}
		P.Action(TEXT("Start the effects of the merges on the car now"), [] { ++FMergeNumbers::Asked; });
	}

	static void Numbers(FTunePage& P, bool bTrip)
	{
		for (const FMergeEffect* E : FMergeEffect::All()) if (FTripArms::Is(E->Merge) == bTrip)
			for (const FMergeLine& L : FMergeNumbers::Lines())
			{
				if (L.Merge != E->Merge || L.Stat == "On") continue;
				const FName Row = L.Name;
				const FString Stat = L.Stat.ToString();
				const TCHAR* Unit = Stat.EndsWith(TEXT("Metres")) || Stat.EndsWith(TEXT("Radius")) ? TEXT("m") : Stat.EndsWith(TEXT("Seconds")) || Stat.EndsWith(TEXT("Every")) ? TEXT("s") : TEXT("");
				// Small numbers in small steps, and room for four times as much.
				const double Step = L.Value < 0.2f ? 0.01 : L.Value < 2.f ? 0.1 : L.Value < 10.f ? 0.5 : L.Value < 100.f ? 1. : L.Value < 1000.f ? 20. : 100.;
				P.Number(*(NameOf(E->Merge) + TEXT(": ") + Spaced(Stat)), Unit, FName(*(TEXT("Merge") + Row.ToString())), Step, 0, FMath::Max(L.Value * 4.f, 1.f), Step < 0.1 ? 2 : Step < 1. ? 1 : 0, [Row] { return FMergeNumbers::Value(Row); }, [Row](double V) { FMergeNumbers::Change(Row, V); }).Starts(L.Value);
			}
	}

	static FTunePageMaker SwitchPage(TEXT("Merge effects"), 47, [](FTunePage& P, UTunePanel&) { Switches(P, false); }, Shown);
	static FTunePageMaker NumberPage(TEXT("Merge numbers"), 48, [](FTunePage& P, UTunePanel&) { Numbers(P, false); }, Shown);
	static FTunePageMaker TripPage(TEXT("Survival merges"), 47, [](FTunePage& P, UTunePanel&) { Switches(P, true); Numbers(P, true); }, FTripArms::Shown);
}
