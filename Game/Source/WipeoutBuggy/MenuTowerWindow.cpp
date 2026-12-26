// -MenuTest=towerwindow: opens the tower window on every tower with one path at tier 6, once for each path, and on every merged tower.
// Each time all of the tower has to be in the picture, on its own side of it, and the camera has to be outside the tower.
// -Windows=WaterCannon+SlushieMachine picks some. A VIEW: line in the log says how big each one is and where it ended up.
#include "Camera/PlayerCameraManager.h"
#include "GameData.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "MergedTowers.h"
#include "Misc/CommandLine.h"
#include "RoadMap.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundScreens.h"
#include "TowerActor.h"
#include "TowerSize.h"

void AMenuTest::FillTowerWindow()
{
	FString Given;
	FParse::Value(FCommandLine::Get(), TEXT("Windows="), Given);
	TArray<FString> Wanted;
	Given.ParseIntoArray(Wanted, TEXT("+"));
	const auto Wants = [Wanted](FName Which) { return Wanted.IsEmpty() || Wanted.Contains(Which.ToString()); };
	const auto TheTower = [this]() -> ATowerActor* { for (ATowerActor* T : Round->AllTowers()) if (T && !MergedTowers::IsMerged(*T)) return T; return nullptr; };
	// The camera glides to its place, and a picture with the world in it can take a second. So wait until it has stood still for a while.
	struct FStill { FVector Eye = FVector::ZeroVector; int32 Frames = 0; };
	const TSharedRef<FStill> Still = MakeShared<FStill>();
	const auto Settled = [this, Still]
	{
		if (!Player.IsValid() || !Player->PlayerCameraManager || !Player->Screens()->IsBoardOpen()) { Still->Frames = 0; return false; }
		const FVector From = Player->PlayerCameraManager->GetCameraLocation();
		Still->Frames = FVector::DistSquared(From, Still->Eye) < 1. ? Still->Frames + 1 : 0;
		Still->Eye = From;
		return Still->Frames >= 6;
	};
	const auto Open = [this, TheTower, Still] { Still->Frames = 0; Round->SetBuilding(true); Then([this, TheTower] { if (ATowerActor* T = TheTower()) Player->Screens()->Select(T, 0); }); };
	const auto Seen = [this, TheTower](FString Label)
	{
		const ATowerActor* T = TheTower();
		if (!T || !Player->Screens()->IsBoardOpen() || !Player->PlayerCameraManager) return false;
		const FTowerSize Size = FTowerSize::Of(*Round, *T);
		const FVector From = Player->PlayerCameraManager->GetCameraLocation();
		const double Beside = FVector::Dist2D(From, Size.Foot) - Size.Reach, Above = From.Z - Size.Foot.Z - Size.Height;
		int32 Wide = 0, Tall = 0;
		Player->GetViewportSize(Wide, Tall);
		// Sixteen points around its foot and sixteen around its top.
		FVector2D Low(1e9, 1e9), High(-1e9, -1e9), Middle;
		bool bAll = Size.Height > 0. && Wide > 0 && Player->ProjectWorldLocationToScreen(Size.Foot + FVector(0, 0, Size.Height * .5), Middle);
		for (int32 i = 0; i < 16 && bAll; ++i) for (const double Up : { 0., Size.Height })
		{
			const double A = i * UE_DOUBLE_PI / 8.;
			FVector2D P;
			if (!Player->ProjectWorldLocationToScreen(Size.Foot + FVector(FMath::Cos(A) * Size.Reach, FMath::Sin(A) * Size.Reach, Up), P)) { bAll = false; break; }
			Low = { FMath::Min(Low.X, P.X), FMath::Min(Low.Y, P.Y) }; High = { FMath::Max(High.X, P.X), FMath::Max(High.Y, P.Y) };
		}
		// All of it in the picture, and on one side of the middle, where the board isn't.
		const bool bIn = bAll && Low.X >= 0. && Low.Y >= 0. && High.X <= Wide && High.Y <= Tall;
		const bool bOutside = Beside > 300. || Above > 300.;
		UE_LOG(LogTemp, Display, TEXT("VIEW: %s reaches %.1f m sideways and %.1f m up. Camera %.1f m from its side, %.1f m above its top. In the picture from %d to %d %% across and %d to %d %% down: %s"),
			*Label, Size.Reach / 100., Size.Height / 100., Beside / 100., Above / 100.,
			bAll ? FMath::RoundToInt32(Low.X * 100. / Wide) : -1, bAll ? FMath::RoundToInt32(High.X * 100. / Wide) : -1, bAll ? FMath::RoundToInt32(Low.Y * 100. / Tall) : -1, bAll ? FMath::RoundToInt32(High.Y * 100. / Tall) : -1,
			!bOutside ? TEXT("THE CAMERA IS INSIDE IT") : !bIn ? TEXT("CUT OFF") : TEXT("ok"));
		return bIn && bOutside;
	};
	// Two squares side by side that both towers fit on. A single tower takes the first of them.
	const auto Stand = [this](FName One, FName Two, int32 Path) -> ATowerActor*
	{
		Round->Restart(); Round->Xp = 1000000;
		const TArray<FTowerSite>& Sites = Round->Map().Sites;
		for (int32 a = 0; a < Sites.Num(); ++a) for (int32 b = 0; b < Sites.Num(); ++b)
		{
			if (a == b || !Sites[a].Group || Sites[a].Group != Sites[b].Group || FVector::Dist2D(Sites[a].Where, Sites[b].Where) > 2200. || !Round->Fits(a, One) || (!Two.IsNone() && !Round->Fits(b, Two))) continue;
			ATowerActor* First = Round->Build(a, One);
			ATowerActor* Second = Two.IsNone() ? nullptr : Round->Build(b, Two);
			for (ATowerActor* T : { First, Second }) if (T)
			{
				while (T->Tier[Path] < 6 && Round->PayUpgrade(*T, Path)) {}
				while (T->Tier[1 - Path] < 2 && Round->PayUpgrade(*T, 1 - Path)) {}
			}
			if (First && Second) MergedTowers::Merge(*Round, *First, *Second);
			return First;
		}
		return nullptr;
	};
	Stops = { { TEXT("start"), 1.5f, [this] { FMerged::bAnyRound = true; Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false } };
	const FGameData& Data = FGameData::Get();
	for (const FName Kind : Data.TowerOrder)
	{
		const FTowerInfo* Info = Data.Towers.Find(Kind);
		if (!Info || !Info->bReady || MergedTowers::Info(Kind) || !Wants(Kind)) continue;
		for (int32 Path = 0; Path < 2; ++Path)
		{
			const FString Label = FString::Printf(TEXT("%s_%s6"), *Kind.ToString(), *FSpelled::Of(Info->Paths[Path]));
			Stops.Add({ Label, 150.f, [this, Stand, Open, Kind, Path] { if (Stand(Kind, NAME_None, Path)) Open(); }, [Seen, Label] { return Seen(Label); }, true, false, Settled });
		}
	}
	for (const FName Merged : MergedTowers::Names())
	{
		const TOptional<FMergeInfo> M = MergedTowers::Info(Merged);
		if (!M || !M->bReady || !Wants(Merged)) continue;
		const FString Label = Merged.ToString();
		Stops.Add({ Label, 150.f, [this, Stand, Open, M] { if (Stand(M->From[0], M->From[1], 0)) Open(); },
			[this, Seen, TheTower, Label] { const ATowerActor* T = TheTower(); return T && MergedTowers::Whole(*Round, *T) && Seen(Label); }, true, false, Settled });
	}
	Stops.Add({ TEXT("over"), .5f, [this] { FMerged::bAnyRound = false; Round->SetBuilding(false); Round->Restart(); }, [this] { return Round->AllTowers().IsEmpty(); }, false });
}
