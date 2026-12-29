// Building away from the marked squares: where it's allowed, and its page of the F1 menu.
#include "BuildRules.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Finds.h"
#include "GameData.h"
#include "MapTrick.h"
#include "MergedTowers.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerAct.h"
#include "TowerActor.h"
#include "TowerBase.h"
#include "TunePanel.h"
#include "TowerSquares.h"
#include "DamFinale.h"
#include "WhistlerAct.h"

bool FBuildRules::Knows(const ARoundGame& Round) { return Round.Crowd() && Round.Crowd()->Grid.IsLoaded(); }
int32 FBuildRules::Most(const ARoundGame& Round) { return MostTowers; }
int32 FBuildRules::Count(const ARoundGame& Round) { int32 N = 0; for (const ATowerActor* T : Round.AllTowers()) N += T && !MergedTowers::IsMerged(*T); return N; }

bool FBuildRules::CanMerge(FName A, FName B)
{
	for (const FDataRow& R : FGameData::Get().Table("merged_towers").Rows)
		if (R.Text("Ready").ToBool() && ((R.Name("Tower1") == A && R.Name("Tower2") == B) || (R.Name("Tower1") == B && R.Name("Tower2") == A))) return true;
	return false;
}

FBuildSpot FBuildRules::Check(const ARoundGame& Round, const FVector2f& At, FName Type, const ATowerActor* Leaving)
{
	for (int32 i = 0; i < Round.Map().OwnSites; ++i)
	{
		const FTowerSite& S = Round.Map().Sites[i];
		if (TowerSquares::Of(S) == TowerSquares::None || FVector2f::Distance(FVector2f(S.Where.X, S.Where.Y), At) > OntoSquare * 100.f) continue;
		const ATowerActor* There = Round.TowerAt(i);
		if (There && There != Leaving) break; // the usual rules say so
		FBuildSpot Out;
		Out.Where = S.Where; Out.Yaw = S.Yaw; Out.Base = S.Base; Out.Square = i;
		if (Round.IsCrowded(i, Type, Leaving)) Out.Why = TEXT("Too close to another tower");
		else if (!ADamFinale::IsDry(Round, i)) Out.Why = TEXT("Not in the water");
		else if (!Leaving && Count(Round) >= Most(Round)) Out.Why = FString::Printf(TEXT("%d towers is the most"), Most(Round));
		else if (const ABuggyPawn* Car = Leaving ? nullptr : Round.Car(); Car && FVector::Dist2D(Car->GetActorLocation(), Out.Where) < 650.f) Out.Why = TEXT("Your car is in the way");
		else if (!Leaving && !FWhistler::Room(Round, Type)) Out.Why = TEXT("One post for each beach is enough");
		else if (!TowerFit::Fits(Round, S, Type)) Out.Why = Type == "RampTower" ? TEXT("The ramp needs level ground") : TEXT("It doesn't fit here");
		else Out.bOk = true;
		return Out;
	}
	if (bSnap) for (int32 i = 0; i < Round.AllTowers().Num(); ++i)
	{
		const ATowerActor* T = Round.AllTowers()[i];
		if (!T || T == Leaving || !T->Info || !CanMerge(T->Info->Name, Type) || MergedTowers::Whole(Round, *T)) continue;
		const FVector2f There(T->GetActorLocation().X, T->GetActorLocation().Y), D = At - There;
		if (FMath::Abs(D.Size() / 100.f - SnapTo) > 5.f || D.IsNearlyZero()) continue;
		FBuildSpot S = Look(Round, There + D.GetSafeNormal() * SnapTo * 100.f, Type, Leaving);
		if (S.bOk) { S.Partner = i; return S; }
	}
	return Look(Round, At, Type, Leaving);
}

FBuildSpot FBuildRules::Look(const ARoundGame& Round, const FVector2f& Pointed, FName Type, const ATowerActor* Leaving)
{
	// The two that cars drive through need traces to find out how they stand. On half metres that happens once per place and not in every frame.
	const bool bGate = Type == "RampTower" || Type == "LifeguardPost";
	const FVector2f At = bGate ? FVector2f(FMath::RoundToFloat(Pointed.X / 50.f), FMath::RoundToFloat(Pointed.Y / 50.f)) * 50.f : Pointed;
	FBuildSpot Out;
	Out.Where = FVector(At.X, At.Y, 0.);
	const FWalkGrid& Grid = Round.Crowd()->Grid;
	const FRoadMap& Map = Round.Map();
	const auto No = [&Out](const TCHAR* Why) { Out.Why = Why; return Out; };

	// It stands like the closest square, so all towers look the same way.
	float Least = MAX_flt;
	for (int32 i = 0; i < Map.OwnSites; ++i) if (const float D = FVector2f::DistSquared(FVector2f(Map.Sites[i].Where.X, Map.Sites[i].Where.Y), At); D < Least) { Least = D; Out.Yaw = Map.Sites[i].Yaw; }

	// The ground under its 8 x 8 metres
	float Low = MAX_flt, High = -MAX_flt;
	bool bBlocked = false, bBehind = false;
	float Back = -MAX_flt;
	// One look per metre, because that is how fine the grid is. Posts and tree trunks fit between anything wider.
	// Sublet's camper van stands on 10 x 10, and its back hangs over that for another 3 m, a good metre above the ground. The front is +Y.
	const bool bVan = Type == "HermitCrab";
	const int32 Half = bVan ? 5 : 4;
	for (int32 x = -Half; x <= Half; ++x) for (int32 y = bVan ? -8 : -Half; y <= Half; ++y)
	{
		const FVector2f P = At + FVector2f(x, y).GetRotated(Out.Yaw) * 100.f;
		const float Z = Grid.HeightAt(P);
		if (y < -Half) { bBehind |= !Grid.CanWalk(P); Back = FMath::Max(Back, Z); continue; }
		Low = FMath::Min(Low, Z); High = FMath::Max(High, Z);
		bBlocked |= !Grid.CanWalk(P);
	}
	Out.Where.Z = High; Out.Base = High - Low > 10.f ? High - Low : 0.f;
	// On a base it stands a little higher, so the ground doesn't come through. Not those that cars drive through.
	if (Out.Base > 0.f && !bGate) { Out.Where.Z += FTowerBase::Lift; Out.Base += FTowerBase::Lift; }
	if (!Grid.IsInside(At)) return No(TEXT("Off the map"));
	if (const TCHAR* Why = FMapTrick::NoBuildFor(At, Type, Out.Yaw)) return No(Why);
	const FVector2f D = At - Map.Tank;
	if (D.Size() < FromTank * 100.f) return No(TEXT("Too close to the tank"));
	// Both ways out of the garage stay free.
	if (FMath::Abs(D.X) < 1000.f && FMath::Abs(D.Y) < 4000.f) return No(TEXT("Keep the garage free"));
	// Surfers can wade, so walking is fine in shallow water. Building isn't.
	if (Low < Grid.Water()) return No(TEXT("Not in the water"));
	const float Steepest = (bGate ? FMath::Min(Uneven, UnevenForGates) : Uneven) * 100.f;
	if (bBlocked) return No(High - Low > Steepest ? TEXT("Too steep") : TEXT("Something is in the way"));
	if (High - Low > Steepest || Back > High + 100.f) return No(TEXT("Too steep"));
	if (bBehind) return No(TEXT("Something is in the way"));

	if (!Leaving && Count(Round) >= Most(Round)) { Out.Why = FString::Printf(TEXT("%d towers is the most"), Most(Round)); return Out; }
	for (const ATowerActor* T : Round.AllTowers()) if (T && T != Leaving)
	{
		// The two halves of a merged tower stand in its middle, but they come back to their own places.
		const float Room = Between(T->Info ? T->Info->Name : NAME_None, Type) * 100.f - 1.f;
		if (FVector::Dist2D(T->GetActorLocation(), Out.Where) < Room || (T->Site && FVector::Dist2D(T->Site->Where, Out.Where) < Room)) return No(TEXT("Too close to another tower"));
	}
	for (int32 i = 0; i < Map.OwnSites; ++i) if (TowerSquares::Of(Map.Sites[i]) != TowerSquares::None && !Round.TowerAt(i) && FVector::Dist2D(Map.Sites[i].Where, Out.Where) < Between(Type, "RampTower") * 100.f - 1.f) return No(TEXT("Keep the special square free, or build on it"));
	if (Round.Crowd()->Special.IsCastle(At, 900.f)) return No(TEXT("A sandcastle is in the way"));
	if (const AFinds* Finds = AFinds::Of(&Round); Finds && Finds->IsTaken(At, bVan ? 950.f : 600.f)) return No(TEXT("Something is in the way"));
	for (const FRoad& R : Map.Roads)
	{
		if (FVector2f::Distance(R.Points[0], At) < FromShips * 100.f) return No(TEXT("Too close to where surfers land"));
		if (FVector2f::Distance(R.At(R.Closest(At)), At) < FromRoads * 100.f) return No(TEXT("Too close to the road"));
	}
	// Nobody may get locked in or out: most of the way around it has to stay open.
	int32 Open = 0;
	for (int32 k = 0; k < 16; ++k) Open += Grid.CanWalk(At + FVector2f(FMath::Cos(k * PI / 8.f), FMath::Sin(k * PI / 8.f)) * 800.f);
	if (Open < 11) return No(TEXT("Too tight, nobody could get past"));
	if (const ABuggyPawn* Car = Leaving ? nullptr : Round.Car(); Car && FVector::Dist2D(Car->GetActorLocation(), Out.Where) < 650.f) return No(TEXT("Your car is in the way"));
	if (!Leaving && !FWhistler::Room(Round, Type)) return No(TEXT("One post for each beach is enough"));
	FTowerSite Site;
	Site.Where = Out.Where; Site.Yaw = Out.Yaw; Site.Base = Out.Base; Site.bAdded = true;
	if (!TowerFit::Fits(Round, Site, Type)) return No(TEXT("The ramp needs level ground"));
	Out.bOk = true;
	return Out;
}

// ---------------------------------------------------------------- the F1 menu

namespace BuildPage
{
	static FString Found;

	/** To see what stands under a tower. It has to follow all the rules, so what it finds also depends on the lines above. */
	static void Steepest(ARoundGame& Round)
	{
		const ABuggyPawn* Car = Round.Car();
		const FTowerInfo* Kind = FGameData::Get().Tower("Freezer");
		if (!Car || !Kind || !FBuildRules::Knows(Round)) { Found = TEXT("Not here"); return; }
		const FVector2f Middle(Car->GetActorLocation().X, Car->GetActorLocation().Y);
		FBuildSpot Best;
		for (int32 x = -60; x <= 60; x += 4) for (int32 y = -60; y <= 60; y += 4)
			if (const FBuildSpot S = FBuildRules::Check(Round, Middle + FVector2f(x, y) * 100.f, "Freezer"); S.bOk && S.Base > Best.Base) Best = S;
		if (!Best.bOk) { Found = TEXT("No slope within 60 m"); return; }
		Round.Xp += Kind->BuildXp;
		Found = Round.BuildAt(Best, "Freezer") ? FString::Printf(TEXT("%.1f m uneven, %.0f m from the car"), Best.Base / 100.f, FVector::Dist2D(Best.Where, Car->GetActorLocation()) / 100.) : FString(TEXT("Not now"));
	}

	static FTunePageMaker Page(TEXT("Building"), 41, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { const UWorld* W = Me->World(); const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C ? C->GetRound() : nullptr; };
		P.Switch(TEXT("Build anywhere, not only on the map's own places"), "BuildAnywhere", [] { return FBuildRules::bAnywhere; }, [](bool b) { FBuildRules::bAnywhere = b; });
		P.Number(TEXT("Room between two towers"), TEXT("m"), "BuildRoom", 1, 8, 40, 0, [] { return FBuildRules::FromTowers; }, [](double V) { FBuildRules::FromTowers = V; }).Starts(14);
		P.Number(TEXT("Distance to the middle of a road"), TEXT("m"), "BuildFromRoad", 1, 0, 30, 0, [] { return FBuildRules::FromRoads; }, [](double V) { FBuildRules::FromRoads = V; }).Starts(12);
		P.Number(TEXT("Distance to the tank"), TEXT("m"), "BuildFromTank", 2, 14, 80, 0, [] { return FBuildRules::FromTank; }, [](double V) { FBuildRules::FromTank = V; }).Starts(26);
		P.Number(TEXT("Distance to where surfers land"), TEXT("m"), "BuildFromShip", 5, 0, 80, 0, [] { return FBuildRules::FromShips; }, [](double V) { FBuildRules::FromShips = V; }).Starts(25);
		P.Number(TEXT("How uneven the ground may be"), TEXT("m"), "BuildUneven", 0.5, 0.5, 8, 1, [] { return FBuildRules::Uneven; }, [](double V) { FBuildRules::Uneven = V; }).Starts(5);
		P.Switch(TEXT("Surfers go around towers"), "CrowdTowers", [] { return ACrowd::bAroundTowers; }, [](bool b) { ACrowd::bAroundTowers = b; });
		P.Number(TEXT("Most towers in a round"), TEXT(""), "BuildMost", 5, 5, 100, 0, [] { return FBuildRules::MostTowers; }, [](double V) { FBuildRules::MostTowers = FMath::RoundToInt(V); }).Starts(45);
		P.Switch(TEXT("Towers that could merge snap to each other"), "BuildSnap", [] { return FBuildRules::bSnap; }, [](bool b) { FBuildRules::bSnap = b; });
		P.Number(TEXT("They snap at"), TEXT("m"), "BuildSnapTo", 1, 10, 30, 0, [] { return FBuildRules::SnapTo; }, [](double V) { FBuildRules::SnapTo = V; }).Starts(18);
		P.Choice(TEXT("Under towers on a slope"), "BuildBase", [Me]
		{
			const TCHAR* const Own = FTowerBase::Shown == 0 && !FTowerBase::IsHere(Me->World()) ? TEXT("This map's own (not imported yet, so a block)") : TEXT("This map's own");
			return TArray<FString>{ Own, TEXT("The coast's"), TEXT("Redwater's"), TEXT("The dam's"), TEXT("A plain block") };
		}, [] { return FTowerBase::Shown; }, [G](int32 I) { FTowerBase::Shown = I; if (const ARoundGame* R = G()) FTowerBase::Renew(*R); }).Starts(0);
		P.Number(TEXT("They stand above the ground by (next towers)"), TEXT("cm"), "BuildBaseLift", 2, 0, 60, 0, [] { return FTowerBase::Lift; }, [](double V) { FTowerBase::Lift = V; }).Starts(12);
		P.Switch(TEXT("One wide base under merged towers (next merge)"), "BuildBaseWide", [] { return FTowerBase::bWide; }, [](bool b) { FTowerBase::bWide = b; });
		P.Action(TEXT("Build a freezer on the steepest place around the car"), [G] { if (ARoundGame* R = G()) Steepest(*R); }, [] { return Found; });
		P.Action(TEXT("5,000 XP for towers"), [G] { if (ARoundGame* R = G()) R->Xp += 5000; }, [G] { const ARoundGame* R = G(); return R ? FString::Printf(TEXT("%d towers, you have %d"), R->AllTowers().Num(), R->Xp) : FString(); });
	}, [](UWorld* W) { const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C && C->GetRound(); });
}
