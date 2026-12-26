// -MenuTest=mergeonce: merged towers in normal rounds. One pair can merge, for its own price, and never a second one, also after Save and Continue. In a round without luck nothing of it shows.
// Start it with an empty -ProfileDir=.
#include "FirstHour.h"
#include "GameData.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "MergedTowers.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundScreens.h"
#include "TowerActor.h"

void AMenuTest::FillMergeOnce()
{
	// Two finished pairs of the same two towers, between two waves. With some XP on top of one merge.
	const auto TwoPairs = [this]
	{
		Round->SkipTo(4);
		Round->Xp = 100000;
		const TArray<FTowerSite>& Sites = Round->Map().Sites;
		TArray<FName> Used;
		for (int32 a = 0; a < Sites.Num() && Used.Num() < 2; ++a) for (int32 b = 0; b < Sites.Num(); ++b)
		{
			if (a == b || !Sites[a].Group || Sites[a].Group != Sites[b].Group || Used.Contains(FName("Pair", Sites[a].Group)) || Round->TowerAt(a) || Round->TowerAt(b) || FVector::Dist2D(Sites[a].Where, Sites[b].Where) > 2200.) continue;
			if (!Round->Fits(a, "WaterCannon") || !Round->Fits(b, "Freezer")) continue;
			for (ATowerActor* T : { Round->Build(a, "WaterCannon"), Round->Build(b, "Freezer") }) if (T) while (T->Tier[0] < 6 && Round->PayUpgrade(*T, 0)) {}
			Used.Add(FName("Pair", Sites[a].Group));
			break;
		}
		Round->Xp = FMath::RoundToInt(FGameData::Get().Rule("MergeRoundXp")) * 2 + 277;
	};
	// A tower that hasn't merged, and could if the round let it.
	const auto Loose = [this]() -> ATowerActor*
	{
		for (ATowerActor* T : Round->AllTowers()) if (T && !MergedTowers::IsMerged(*T) && !MergedTowers::Whole(*Round, *T) && MergedTowers::Partner(*Round, *T)) return T;
		return nullptr;
	};
	const auto Merged = [this] { int32 N = 0; for (const ATowerActor* T : Round->AllTowers()) N += T && MergedTowers::IsMerged(*T); return N; };
	const auto Offers = [this] { ATowerActor* Other = nullptr; FMergeInfo Becomes; int32 N = 0; for (const ATowerActor* T : Round->AllTowers()) N += T && MergedTowers::Offered(*Round, *T, Other, Becomes); return N; };
	// What the board of the chosen tower really shows, not what the rule says.
	const auto Shows = [this] { return Player->Screens()->IsBoardOpen() && !Player->Screens()->TestSpot("Merge").Equals(Player->Screens()->TestSpot("NoSuchSpot")); };
	const auto Say = [this, Merged, Offers, Shows](const TCHAR* When)
	{
		UE_LOG(LogTemp, Display, TEXT("MENU: %s: seed %d, %.0f of 100, lucky %d, %d towers, %d merged, %d can merge now, on the board %d, %d XP"), When, Round->Seed(), MergedTowers::Chance(), MergedTowers::IsLucky(*Round), Round->AllTowers().Num(), Merged(), Offers(), Shows(), (int32)Round->Xp);
	};
	const auto LookAtOne = [this, Loose]
	{
		return TFunction<void()>([this, Loose]
		{
			Round->SetBuilding(true);
			Then([this, Loose] { if (ATowerActor* T = Loose()) { Player->Screens()->TestPick(NAME_None, FVector2f(FVector2D(T->GetActorLocation()))); Player->Screens()->Select(T, 0); } });
			Then([] {});
		});
	};
	const auto Leave = [this] { return TFunction<void()>([this] { Round->SetBuilding(false); Then([] {}); Press(EKeys::Escape); Point("LeaveRound"); Press(EKeys::Enter); Then([this] { Menu->Answer(true); }); }); };
	const auto Left = [this] { return Menu->Current() == EMenu::Title && FRoundSave::Get().Has(Me()); };
	const TFunction<void()> Continue = [this] { Press(EKeys::Enter); };
	const auto IsBack = [this] { return !Menu->IsOpen() && Round->GetPhase() == ERoundPhase::Ready && Round->Wave() == 3; };
	// A new round on Medium. With a share, it starts again until the round is one with luck, or one without.
	const auto Start = [this](float Share, bool bLucky)
	{
		return TFunction<void()>([this, Share, bLucky]
		{
			FFirstHour::AskedOn = 0; // whole rounds
			FMerged::bAnyRound = FMerged::bFree = false; FMerged::RoundXp = -1.f; FMerged::RoundChance = Share;
			FRoundSave::Get().Forget();
			Menu->Pick.Map = "Coast"; Menu->Pick.Difficulty = "Medium"; Menu->StartRound();
			for (int32 i = 0; i < 200 && MergedTowers::IsLucky(*Round) != bLucky; ++i) Round->Restart();
		});
	};
	const auto Plays = [this](bool bLucky) { return TFunction<bool()>([this, bLucky] { return !Menu->IsOpen() && Round->HasSetup() && !Round->IsEndless() && Round->DifficultyName() == "Medium" && MergedTowers::IsLucky(*Round) == bLucky; }); };
	const int32 Costs = FMath::RoundToInt(FGameData::Get().Rule("MergeRoundXp"));

	Stops = {
		// ---- every round, so 100 of 100
		{ TEXT("start"), 2.f, Start(100.f, true), Plays(true), false },
		{ TEXT("two_pairs"), 2.f, TwoPairs, [this, Say, Merged, Offers] { Say(TEXT("two pairs")); return Round->AllTowers().Num() == 4 && Merged() == 0 && Offers() == 4 && MergedTowers::Price(*Round) == FMath::RoundToInt(FGameData::Get().Rule("MergeRoundXp")); }, false },
		{ TEXT("offer"), 2.f, LookAtOne(), [Say, Shows] { Say(TEXT("the offer")); return Shows(); } },
		{ TEXT("merged"), 2.f, [this] { KillsWas = Round->Xp; Player->Screens()->TestFocus("Merge"); Press(EKeys::Enter); }, [this, Say, Merged, Costs] { Say(TEXT("merged with the key")); return Merged() == 1 && KillsWas - Round->Xp == Costs; } },
		{ TEXT("no_second"), 2.f, [this, Look = LookAtOne()] { Press(EKeys::Enter); Then(Look); }, [this, Say, Loose, Merged, Offers, Shows, Costs] { Say(TEXT("the second pair")); return Loose() && Player->Screens()->IsBoardOpen() && !Shows() && Offers() == 0 && Merged() == 1 && Round->Xp >= Costs && !MergedTowers::Buy(*Round, *Loose()); } },
		{ TEXT("left"), 2.f, Leave(), Left },
		{ TEXT("continued"), 3.f, Continue, [this, Say, IsBack, Merged, Costs] { Say(TEXT("after Continue")); return IsBack() && Merged() == 1 && Round->AllTowers().Num() == 5 && Round->Xp == Costs + 277; } },
		{ TEXT("still_no_second"), 2.f, LookAtOne(), [this, Say, Loose, Merged, Offers, Shows] { Say(TEXT("the second pair after Continue")); return Loose() && Player->Screens()->IsBoardOpen() && !Shows() && Offers() == 0 && Merged() == 1; } } };

	// ---- 20 of 100: first a round without luck, then one with it. Neither changes its mind when it's opened again.
	for (const bool bLucky : { false, true })
	{
		const FString Is = bLucky ? TEXT("lucky_") : TEXT("unlucky_");
		const auto Fits = [this, Say, Loose, Offers, Shows, bLucky](const TCHAR* When)
		{
			Say(When);
			return Loose() && Player->Screens()->IsBoardOpen() && MergedTowers::IsLucky(*Round) == bLucky && Shows() == bLucky && Offers() == (bLucky ? 4 : 0) && Round->Seed() == KillsWas;
		};
		Stops.Add({ Is + TEXT("start"), 2.f, Start(20.f, bLucky), Plays(bLucky), false });
		Stops.Add({ Is + TEXT("two_pairs"), 2.f, [this, TwoPairs] { TwoPairs(); KillsWas = Round->Seed(); }, [this, Loose] { return Round->AllTowers().Num() == 4 && Loose(); }, false });
		Stops.Add({ Is + TEXT("board"), 2.f, LookAtOne(), [Fits] { return Fits(TEXT("20 of 100")); } });
		Stops.Add({ Is + TEXT("left"), 2.f, Leave(), Left, false });
		Stops.Add({ Is + TEXT("continued"), 3.f, Continue, IsBack, false });
		Stops.Add({ Is + TEXT("board_again"), 2.f, LookAtOne(), [Fits] { return Fits(TEXT("20 of 100, after Continue")); } });
	}
	Stops.Add({ TEXT("over"), 1.f, [this] { FMerged::RoundChance = -1.f; Round->SetBuilding(false); FRoundSave::Get().Forget(); Round->Restart(); }, [this] { return Round->AllTowers().IsEmpty(); }, false });
}
