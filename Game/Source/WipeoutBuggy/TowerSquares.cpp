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
#include "PhoneRealCpu.h"
#include "PathLines.h"
#include "MergedTowers.h"
#include "RoadMap.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace TowerSquares
{
	struct FSquareCache
	{
		const FDataTableFile* Table = nullptr;
		const FDataRow* Rows[Kinds] = {};
		float Amounts[Kinds] = {};
		float SlowSeconds = 0.f;

		void Refresh()
		{
			const FDataTableFile* NowTable = &FGameData::Get().Table(WB_HOT_NAME("square_kinds"));
			if (Table == NowTable) return;
			Table = NowTable;
			const FName AmountCol = WB_HOT_NAME("Amount");
			const FName SecondsCol = WB_HOT_NAME("Seconds");
			for (int32 K = 0; K < Kinds; ++K)
			{
				Rows[K] = Table->Find(FName(Name(K)));
				Amounts[K] = Rows[K] ? Rows[K]->Num(AmountCol) : 0.f;
			}
			SlowSeconds = Rows[TowerSigns::Slow] ? Rows[TowerSigns::Slow]->Num(SecondsCol) : 0.f;
		}
	};
	static FSquareCache SquareCache;

	static const FDataRow* RowOf(int32 Kind)
	{
		if (Kind < 0 || Kind >= Kinds) return nullptr;
		if (FPhoneRealCpu::HotNames()) { SquareCache.Refresh(); return SquareCache.Rows[Kind]; }
		return FGameData::Get().Table("square_kinds").Find(FName(Name(Kind)));
	}

	const TCHAR* Name(int32 Kind) { return Kind == Xp ? TEXT("Xp") : TowerSigns::Name(Kind); }

	int32 Read(FName Word)
	{
		if (!Word.IsNone()) for (int32 K = 0; K < Kinds; ++K) if (Word == FName(Name(K))) return K;
		return None;
	}

	FLinearColor Color(int32 Kind) { return Kind == Xp ? Sign::Hex(0xF25CB4) : TowerSigns::Color(Kind); }

	void Draw(const Sign::FPainter& P, int32 Kind, FVector2f Centre, float Radius)
	{
		if (Kind != Xp) { TowerSigns::Draw(P, Kind, Centre, Radius); return; }
		// The star from the wallet, on a pink nothing else on the map has.
		P.Circle(Centre, Radius, Color(Kind), FMath::Max(1.7f, Radius * .15f), Sign::Ink);
		P.Piece(TEXT("xp-star"), Centre - FVector2f(Radius, Radius) * .82f, FVector2f(Radius, Radius) * 1.64f);
	}

	int32 Of(const FTowerSite& Site) { return bOn && !Site.bAdded ? Site.Kind : None; }
	bool IsQuiet(const FTowerSite& Site) { return !Site.bAdded && Of(Site) == None; }

	float Amount(int32 Kind)
	{
		if (Kind < 0 || Kind >= Kinds) return 0.f;
		if (Percent[Kind] >= 0.f) return Percent[Kind] * .01f;
		if (FPhoneRealCpu::HotNames()) { SquareCache.Refresh(); return SquareCache.Amounts[Kind]; }
		const FDataRow* R = RowOf(Kind);
		return R ? R->Num("Amount") : 0.f;
	}

	bool Has(const ATowerActor& T, int32 Kind) { return Kind >= 0 && (T.Squares >> Kind & 1); }

	bool Helps(int32 Kind, FName Tower)
	{
		if (Kind == None || Tower.IsNone()) return true;
		// He makes others hit harder, also flyers, but he touches nobody himself.
		if (Tower == "MaxVolume") return Kind != TowerSigns::Slow;
		if (Kind != TowerSigns::Flyers) return true;
		const FDataRow* R = FGameData::Get().Table("tower_flyers").Find(Tower);
		return !R || R->Name("HitsFlyers") != "Never";
	}

	FString Says(int32 Kind, FName Tower)
	{
		const FDataRow* R = RowOf(Kind);
		if (!R) return FString();
		const FTowerInfo* I = FGameData::Get().Tower(Tower);
		if (!Helps(Kind, Tower))
		{
			const FString Who = I ? I->DisplayName : FString(TEXT("this tower"));
			return Kind == TowerSigns::Flyers ? Who + TEXT(" doesn't aim at flyers") : TEXT("No help for ") + Who;
		}
		const FString Share = FString::FromInt(FMath::RoundToInt(Amount(Kind) * 100.f));
		FString Out = R->Text("Line").Replace(TEXT("{amount}"), *Share);
		if (Kind == TowerSigns::Slow) Out = Out.Replace(TEXT("{seconds}"), *FString::Printf(TEXT("%.1f"), SlowFor >= 0.f ? SlowFor : R->Num("Seconds")));
		if (Kind == TowerSigns::Flyers && I)
			if (const FDataRow* F = FGameData::Get().Table("tower_flyers").Find(Tower); F && F->Name("HitsFlyers") == "Path")
				Out += FString::Printf(TEXT(", from tier %d of %s"), F->Int("FromTier"), *FPathLines::DisplayName(F->Name("Path")));
		return Out;
	}

	FString Short(int32 Kind)
	{
		const int32 Share = FMath::RoundToInt(Amount(Kind) * 100.f);
		if (Kind == TowerSigns::Slow) { const FDataRow* R = RowOf(Kind); return FString::Printf(TEXT("-%d%%  %.1fs"), Share, SlowFor >= 0.f ? SlowFor : R ? R->Num("Seconds") : 0.f); }
		return Kind == Xp ? FString::Printf(TEXT("+%d%% XP"), Share) : FString::Printf(TEXT("+%d%%"), Share);
	}

	void Link(ARoundGame& Round)
	{
		const auto Bit = [](const FTowerSite* S) { const int32 K = S ? Of(*S) : None; return uint8(K == None ? 0 : 1 << K); };
		for (ATowerActor* T : Round.AllTowers()) if (T) T->Squares = MergedTowers::IsMerged(*T) ? 0 : Bit(T->Site);
		for (ATowerActor* T : Round.AllTowers()) if (T && MergedTowers::IsMerged(*T))
		{
			const FMergedAct* Act = static_cast<const FMergedAct*>(T->Character());
			for (int32 i = 0; i < 2; ++i) if (const ATowerActor* H = Act->Part(i)) T->Squares |= H->Squares;
			for (int32 i = 0; i < 2; ++i) if (ATowerActor* H = Act->Part(i)) H->Squares = T->Squares;
		}
		for (ATowerActor* T : Round.AllTowers()) if (T) T->Reach *= Farther(*T);
	}

	float Farther(const ATowerActor& T) { return Has(T, TowerSigns::Far) ? 1.f + Amount(TowerSigns::Far) : 1.f; }

	float FartherAt(const FRoadMap& Map, const FVector& Where)
	{
		for (int32 i = 0; i < Map.OwnSites; ++i) if (Of(Map.Sites[i]) == TowerSigns::Far && FVector::Dist2D(Map.Sites[i].Where, Where) < 1.) return 1.f + Amount(TowerSigns::Far);
		return 1.f;
	}

	static const ATowerActor* By(const ARoundGame& Round, int32 Index)
	{
		if (!bOn || Index == INDEX_NONE) return nullptr;
		const ATowerActor* T = Round.Tower(Index);
		// What it threw before may still fly, but without the bonus.
		return T && T->Squares && !T->IsKnockedOut() ? T : nullptr;
	}

	float Grip(const ARoundGame& Round, const FSurfer& S, int32 ByTower)
	{
		const ATowerActor* T = By(Round, ByTower);
		if (!T) return 1.f;
		const bool bStrong = S.Info->bBoss || S.Info->bStrongSign;
		float Times = 1.f;
		if (bStrong && Has(*T, TowerSigns::Strong)) Times *= 1.f + Amount(TowerSigns::Strong);
		if (S.Info->bFlies && Has(*T, TowerSigns::Flyers)) Times *= 1.f + Amount(TowerSigns::Flyers);
		if (!bStrong && !S.Info->bFlies && Has(*T, TowerSigns::Crowds)) Times *= 1.f + Amount(TowerSigns::Crowds);
		return Times;
	}

	float Hits(const ARoundGame& Round, const FSurfer& S, const FDamageFrom& From) { return Grip(Round, S, From.Tower); }

	void Touched(ACrowd& Crowd, const ARoundGame& Round, FSurfer& S, const FDamageFrom& From)
	{
		const ATowerActor* T = S.bDead ? nullptr : By(Round, From.Tower);
		if (!T || !Has(*T, TowerSigns::Slow)) return;
		const float Share = Amount(TowerSigns::Slow);
		if (Share <= 0.f || !ACrowd::IsFoe(S)) return;
		float Dur = SlowFor;
		if (Dur < 0.f)
		{
			if (FPhoneRealCpu::HotNames()) { SquareCache.Refresh(); Dur = SquareCache.SlowSeconds; }
			else { const FDataRow* R = RowOf(TowerSigns::Slow); Dur = R ? R->Num("Seconds") : 0.f; }
		}
		S.SquareSlow = FMath::Min(Round.Rule(WB_HOT_NAME("MostSlow")), Share * S.Info->SlowTaken);
		S.SquareSlowUntil = Crowd.Clock() + Dur;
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
		if (Grid.IsLoaded()) for (int32 i = 0; i < Map.OwnSites; ++i)
		{
			FTowerSite& S = Map.Sites[i];
			float Low = MAX_flt;
			for (int32 x = -4; x <= 4; ++x) for (int32 y = -4; y <= 4; ++y) Low = FMath::Min(Low, Grid.HeightAt(FVector2f(S.Where.X, S.Where.Y) + FVector2f(x, y).GetRotated(S.Yaw) * 100.f));
			// Anything more is the bottom of a lake or a second floor, not the ground it stands on.
			if (const float Gap = float(S.Where.Z) - Low; Gap > 3.f && Gap < 100.f) { S.Base = Gap; S.bLip = true; }
		}
	}

	bool IsStone(const FString& Mesh)
	{
		for (const TCHAR* Start : { TEXT("Berth"), TEXT("Foundation"), TEXT("Link_"), TEXT("Tower_squares"), TEXT("Aircraft_stands") }) if (Mesh.StartsWith(Start)) return true;
		return false;
	}

	static FTunePageMaker Page(TEXT("Special squares"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { const UWorld* W = Me->World(); const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C ? C->GetRound() : nullptr; };
		const auto Again = [G] { if (ARoundGame* R = G()) R->LinkTowers(); };
		P.Switch(TEXT("Special squares give towers something extra"), "SquaresOn", [] { return bOn; }, [Again](bool b) { bOn = b; Again(); }).Starts(1);
		const auto Strength = [&P, Again](const TCHAR* Text, const TCHAR* Key, int32 Kind, double Start) { P.Number(Text, TEXT("%"), Key, 5, 0, 200, 0, [Kind] { return Amount(Kind) * 100.0; }, [Kind, Again](double V) { Percent[Kind] = float(V); Again(); }).Starts(Start); };
		Strength(TEXT("Crowds: how much stronger it hits, pushes, stops and slows ordinary surfers"), TEXT("SquareCrowds"), TowerSigns::Crowds, 25);
		Strength(TEXT("Strong: the same for bosses and strong surfers"), TEXT("SquareStrong"), TowerSigns::Strong, 35);
		Strength(TEXT("Slow: how much slower whoever it hits walks"), TEXT("SquareSlow"), TowerSigns::Slow, 25);
		P.Number(TEXT("Slow: for how long"), TEXT("s"), "SquareSlowFor", 0.5, 0, 10, 1, [] { const FDataRow* R = RowOf(TowerSigns::Slow); return SlowFor >= 0.f ? SlowFor : R ? R->Num("Seconds") : 0.f; }, [](double V) { SlowFor = float(V); }).Starts(1.5);
		Strength(TEXT("Flyers: the same for flyers"), TEXT("SquareFlyers"), TowerSigns::Flyers, 50);
		Strength(TEXT("Far: more range"), TEXT("SquareFar"), TowerSigns::Far, 25);
		Strength(TEXT("XP: how much faster a tower saves"), TEXT("SquareXp"), Xp, 40);
		P.Switch(TEXT("Their signs show while driving past"), "SquareSigns", [] { return bWhileDriving; }, [](bool b) { bWhileDriving = b; }).Starts(1);
		P.Number(TEXT("From how far"), TEXT("m"), "SquareSignsFrom", 10, 20, 300, 0, [] { return SignsFrom; }, [](double V) { SignsFrom = float(V); }).Starts(90);
	}, [](UWorld* W) { const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; return C && C->GetRound(); });
}
