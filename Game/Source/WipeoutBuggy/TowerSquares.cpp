// The special tower squares: what each kind does, how it looks, and its page of the F1 menu.
#include "TowerSquares.h"

#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "EngineUtils.h"
#include "FlyerFacts.h"
#include "FxField.h"
#include "GameData.h"
#include "MapActors.h"
#include "MergedTowers.h"
#include "RoadMap.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace TowerSquares
{
	static const FDataRow* RowOf(int32 Kind) { return Kind >= 0 && Kind < Kinds ? FGameData::Get().Table("square_kinds").Find(FName(Name(Kind))) : nullptr; }

	const TCHAR* Name(int32 Kind) { return Kind == Xp ? TEXT("Xp") : TowerSigns::Name(Kind); }

	int32 Read(FName Word)
	{
		if (!Word.IsNone()) for (int32 K = 0; K < Kinds; ++K) if (Word == FName(Name(K))) return K;
		return None;
	}

	FLinearColor Color(int32 Kind) { return Kind == Xp ? Sign::Hex(0xF07F1B) : TowerSigns::Color(Kind); }

	void Draw(const Sign::FPainter& P, int32 Kind, FVector2f Centre, float Radius)
	{
		if (Kind != Xp) { TowerSigns::Draw(P, Kind, Centre, Radius); return; }
		P.Circle(Centre, Radius, Color(Kind), FMath::Max(1.7f, Radius * .15f), Sign::Ink);
		// Two arrows up, for levels.
		for (const float Y : { -.30f, .22f })
			P.Line(TArray<FVector2f>{ Centre + FVector2f(-.46f, Y + .28f) * Radius, Centre + FVector2f(0.f, Y - .18f) * Radius, Centre + FVector2f(.46f, Y + .28f) * Radius }, Sign::Cream, FMath::Max(2.f, Radius * .2f));
	}

	int32 Of(const FTowerSite& Site) { return bOn && !Site.bAdded ? Site.Kind : None; }
	bool IsQuiet(const FTowerSite& Site) { return !Site.bAdded && Of(Site) == None; }

	float Amount(int32 Kind)
	{
		if (Kind < 0 || Kind >= Kinds) return 0.f;
		if (Percent[Kind] >= 0.f) return Percent[Kind] * .01f;
		const FDataRow* R = RowOf(Kind);
		return R ? R->Num("Amount") : 0.f;
	}

	bool Helps(int32 Kind, FName Tower)
	{
		if (Kind == None || Tower.IsNone()) return true;
		// The one who only cheers has no range and no hits of his own.
		if (Tower == "MaxVolume") return Kind == Xp;
		if (Kind != TowerSigns::Flyers) return true;
		const FDataRow* R = FGameData::Get().Table("tower_flyers").Find(Tower);
		return !R || R->Name("HitsFlyers") != "Never";
	}

	FString Says(int32 Kind, FName Tower)
	{
		const FDataRow* R = RowOf(Kind);
		if (!R) return FString();
		if (!Helps(Kind, Tower)) { const FTowerInfo* I = FGameData::Get().Tower(Tower); return FString::Printf(TEXT("No help for %s"), I ? *I->DisplayName : TEXT("this tower")); }
		return FString::Printf(TEXT("%d%% %s"), FMath::RoundToInt(Amount(Kind) * 100.f), *R->Text("Line"));
	}

	void Link(ARoundGame& Round)
	{
		for (ATowerActor* T : Round.AllTowers()) if (T) T->Square = T->Site && !MergedTowers::IsMerged(*T) ? Of(*T->Site) : None;
		for (ATowerActor* T : Round.AllTowers()) if (T && MergedTowers::IsMerged(*T))
		{
			const FMergedAct* Act = static_cast<const FMergedAct*>(T->Character());
			ATowerActor* Halves[2] = { Act->Part(0), Act->Part(1) };
			for (const ATowerActor* H : Halves) if (H && T->Square == None) T->Square = H->Square;
			for (ATowerActor* H : Halves) if (H) H->Square = T->Square;
		}
		for (ATowerActor* T : Round.AllTowers()) if (T && T->Square == TowerSigns::Far) T->Reach *= 1.f + Amount(TowerSigns::Far);
	}

	static const ATowerActor* By(const ARoundGame& Round, const FDamageFrom& From)
	{
		if (!bOn || From.Tower == INDEX_NONE) return nullptr;
		const ATowerActor* T = Round.Tower(From.Tower);
		return T && T->Square != None ? T : nullptr;
	}

	float Hits(const ARoundGame& Round, const FSurfer& S, const FDamageFrom& From)
	{
		const ATowerActor* T = By(Round, From);
		if (!T) return 1.f;
		const bool bStrong = S.Info->bBoss || S.Info->bStrongSign;
		const bool bMeant = T->Square == TowerSigns::Strong ? bStrong : T->Square == TowerSigns::Flyers ? S.Info->bFlies : T->Square == TowerSigns::Crowds && !bStrong && !S.Info->bFlies;
		return bMeant ? 1.f + Amount(T->Square) : 1.f;
	}

	void Touched(ACrowd& Crowd, const ARoundGame& Round, FSurfer& S, const FDamageFrom& From)
	{
		const ATowerActor* T = S.bDead ? nullptr : By(Round, From);
		if (!T || T->Square != TowerSigns::Slow) return;
		const float Share = Amount(TowerSigns::Slow);
		const FDataRow* R = RowOf(TowerSigns::Slow);
		// Never in the way of a stronger one that is still on.
		if (Share > 0.f && (Crowd.Clock() >= S.SlowUntil || S.Slow < Share * S.Info->SlowTaken + .001f)) Crowd.Chill(S, Share, FMath::Max(SlowFor >= 0.f ? SlowFor : R ? R->Num("Seconds") : 0.f, float(S.SlowUntil - Crowd.Clock())), INDEX_NONE);
	}

	void DrawGround(ARoundGame& Round)
	{
		if (!bOn || !Round.Fx() || !Round.Car()) return;
		const FVector Eye = Round.Car()->GetActorLocation();
		for (const FTowerSite& S : Round.Map().Sites)
		{
			const int32 Kind = Of(S);
			if (Kind == None || (!Round.IsBuilding() && FVector::DistSquared2D(S.Where, Eye) > FMath::Square(22000.))) continue;
			// A bright rim around a quiet middle.
			Round.Fx()->Disc(S.Where, 560.f, Color(Kind), .55f);
			Round.Fx()->Disc(S.Where + FVector(0, 0, 3), 440.f, Sign::Cream, .22f);
		}
	}

	void Settle(FRoadMap& Map, const FWalkGrid& Grid)
	{
		if (Grid.IsLoaded() && !bOldStones) for (int32 i = 0; i < Map.OwnSites; ++i)
		{
			FTowerSite& S = Map.Sites[i];
			float Low = MAX_flt;
			for (int32 x = -4; x <= 4; ++x) for (int32 y = -4; y <= 4; ++y) Low = FMath::Min(Low, Grid.HeightAt(FVector2f(S.Where.X, S.Where.Y) + FVector2f(x, y).GetRotated(S.Yaw) * 100.f));
			// Anything more is the bottom of a lake or a second floor, not the ground it stands on.
			if (const float Gap = float(S.Where.Z) - Low; Gap > 3.f && Gap < 100.f) S.Base = Gap;
		}
	}

	bool IsStone(const FString& Mesh)
	{
		for (const TCHAR* Start : { TEXT("Berth"), TEXT("Foundation"), TEXT("Link_"), TEXT("Tower_squares"), TEXT("Aircraft_stands") }) if (Mesh.StartsWith(Start)) return true;
		return false;
	}

	void ShowStones(UWorld* World)
	{
		if (World) for (TActorIterator<AArtInstances> It(World); It; ++It)
		{
			TInlineComponentArray<UInstancedStaticMeshComponent*> All(*It);
			for (UInstancedStaticMeshComponent* C : All) if (C->GetStaticMesh() && IsStone(C->GetStaticMesh()->GetName())) C->SetVisibility(bOldStones);
		}
	}

	static FTunePageMaker Page(TEXT("Special squares"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { const UWorld* W = Me->World(); const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C ? C->GetRound() : nullptr; };
		const auto Again = [G] { if (ARoundGame* R = G()) R->LinkTowers(); };
		P.Switch(TEXT("Special squares give towers something extra"), "SquaresOn", [] { return bOn; }, [Again](bool b) { bOn = b; Again(); }).Starts(1);
		const auto Strength = [&P, Again](const TCHAR* Text, const TCHAR* Key, int32 Kind, double Start) { P.Number(Text, TEXT("%"), Key, 5, 0, 200, 0, [Kind] { return Amount(Kind) * 100.0; }, [Kind, Again](double V) { Percent[Kind] = float(V); Again(); }).Starts(Start); };
		Strength(TEXT("Crowds: more damage to ordinary surfers"), TEXT("SquareCrowds"), TowerSigns::Crowds, 25);
		Strength(TEXT("Strong: more damage to bosses and strong surfers"), TEXT("SquareStrong"), TowerSigns::Strong, 35);
		Strength(TEXT("Slow: how much slower whoever it hits walks"), TEXT("SquareSlow"), TowerSigns::Slow, 25);
		P.Number(TEXT("Slow: for how long"), TEXT("s"), "SquareSlowFor", 0.5, 0, 10, 1, [] { const FDataRow* R = RowOf(TowerSigns::Slow); return SlowFor >= 0.f ? SlowFor : R ? R->Num("Seconds") : 0.f; }, [](double V) { SlowFor = float(V); }).Starts(1.5);
		Strength(TEXT("Flyers: more damage to flyers"), TEXT("SquareFlyers"), TowerSigns::Flyers, 50);
		Strength(TEXT("Far: more range"), TEXT("SquareFar"), TowerSigns::Far, 25);
		Strength(TEXT("XP: how much faster a tower saves"), TEXT("SquareXp"), Xp, 40);
		P.Switch(TEXT("Their signs show while driving past"), "SquareSigns", [] { return bWhileDriving; }, [](bool b) { bWhileDriving = b; }).Starts(1);
		P.Number(TEXT("From how far"), TEXT("m"), "SquareSignsFrom", 10, 20, 300, 0, [] { return SignsFrom; }, [](double V) { SignsFrom = float(V); }).Starts(90);
		P.Switch(TEXT("The old squares' stones lie on the ground"), "SquareStones", [] { return bOldStones; }, [Me](bool b) { bOldStones = b; ShowStones(Me->World()); }).Starts(0);
	}, [](UWorld* W) { const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C && C->GetRound(); });
}
