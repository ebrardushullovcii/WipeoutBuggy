// The weapon, effect and loot pages of the F1 menu. Left and Right change a level, and it is on the car right away.
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CardSigns.h"
#include "LootField.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"
#include "WeaponAct.h"

namespace ArsenalPage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		ARoundGame* R = C ? C->GetRound() : nullptr;
		return R && R->Arms() ? R : nullptr;
	}
	static bool Shown(UWorld* W) { return Round(W) != nullptr; }

	static void Set(ARoundGame* R, FName Name, int32 Level)
	{
		if (!R) return;
		const bool bNew = Level > 0 && !R->Arms()->Load.WeaponLevel(Name) && R->Arms()->Load.Weapon(Name);
		R->Arms()->Load.Give(Name, Level);
		if (bNew) R->Arms()->Welcome(Name); else R->Arms()->Refresh();
	}

	/** A line per weapon or effect. 0 means it isn't on the car. */
	static void Line(FTunePage& P, UTunePanel* Me, const TCHAR* Text, FName Name, int32 Most, bool bEffect, int32 Start)
	{
		// One step after the last level is the mini evolution, even without its effect.
		const bool bTrick = !bEffect && FGameData::Get().Table("weapon_evolutions").Find(Name) != nullptr;
		const auto Level = [Me, Name, bEffect, bTrick, Most, Start]
		{
			const ARoundGame* R = Round(Me->World());
			if (!R) return Start;
			const FLoadout& L = R->Arms()->Load;
			return bEffect ? L.EffectLevel(Name) : bTrick && L.IsEvolved(Name) ? Most + 1 : L.WeaponLevel(Name);
		};
		FTuneLine& X = P.Number(Text, TEXT(""), NAME_None, 1, 0, bTrick ? Most + 1 : Most, 0, Level, [Me, Name](double V) { Set(Round(Me->World()), Name, FMath::RoundToInt(V)); }).Starts(Start);
		if (bTrick) X.Text = [Level, Most, Name] { const int32 N = Level(); const FEvolution* E = FLoadout::Evolution(Name); return N > Most && E ? E->DisplayName : FString::FromInt(N); };
	}

	static void Fill(ARoundGame* R, TConstArrayView<const TCHAR*> Weapons, TConstArrayView<const TCHAR*> Effects)
	{
		if (!R) return;
		FLoadout& L = R->Arms()->Load;
		L.Clear();
		for (const TCHAR* W : Weapons) L.Give(W, 5);
		for (const TCHAR* E : Effects) L.Give(E, 3);
		R->Arms()->Refresh();
		for (const TCHAR* W : Weapons) R->Arms()->Welcome(W);
	}

	/** Both weapons of a merge with their tricks, and a chest that asks. */
	static void NearlySuper(ARoundGame* R, FName Super)
	{
		const FRecipe* Recipe = R ? R->Arms()->Load.Recipe(Super) : nullptr;
		if (!Recipe) return;
		FLoadout& L = R->Arms()->Load;
		L.Clear(); L.Merged.Reset();
		L.Give(Recipe->Weapon1, 5); L.Give(Recipe->Weapon2, 5); L.Give(Recipe->Effect, FMath::Max(Recipe->EffectLevel, 1));
		for (FCarried& C : L.Weapons) C.Since = -1000.;
		R->Arms()->Refresh();
	}

	static FTunePageMaker WeaponLines(TEXT("Weapons"), 41, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const struct { const TCHAR* Text; const TCHAR* Name; int32 Most; } All[] = {
			{ TEXT("Personal wave"), TEXT("PersonalWave"), 5 }, { TEXT("Shark pack"), TEXT("SharkPack"), 5 }, { TEXT("Beach ball"), TEXT("BeachBall"), 5 }, { TEXT("Coconut mortar"), TEXT("CoconutMortar"), 5 }, { TEXT("Rubber duck army"), TEXT("RubberDuckArmy"), 5 },
			{ TEXT("Boomerang surfboard"), TEXT("BoomerangSurfboard"), 5 }, { TEXT("Tornado drift: drift for 2 seconds"), TEXT("TornadoDrift"), 5 }, { TEXT("Meteor landing: jump"), TEXT("MeteorLanding"), 5 }, { TEXT("Fire trail: boost"), TEXT("FireTrail"), 5 }, { TEXT("Bubble blower"), TEXT("BubbleBlower"), 5 },
			{ TEXT("Loud speakers"), TEXT("LoudSpeakers"), 5 }, { TEXT("Disco ball"), TEXT("DiscoBall"), 5 }, { TEXT("Harpoon chain"), TEXT("HarpoonChain"), 5 }, { TEXT("Giant octopus"), TEXT("GiantOctopus"), 5 }, { TEXT("Inflatable flamingo"), TEXT("InflatableFlamingo"), 5 } };
		const FName Starter = FGameData::Get().Table("cars").Get("Buggy").Name("StartingWeapon");
		for (const auto& W : All) Line(P, Me, W.Text, W.Name, W.Most, false, FName(W.Name) == Starter ? 1 : 0);
		// Weapons in their own files bring their lines along.
		for (const FWeaponActMaker* M : FWeaponActMaker::All()) for (const FDataRow& R : FGameData::Get().Table("weapons").Rows) if (R.Cells[0] == M->Weapon)
		{
			const bool bSuper = R.Text("Kind") == TEXT("Super");
			Line(P, Me, *((bSuper ? TEXT("SUPER: ") : TEXT("")) + R.Text("DisplayName")), FName(M->Weapon), bSuper ? 1 : 5, false, FName(M->Weapon) == Starter ? 1 : 0);
		}
		P.Action(TEXT("Take everything off the car"), [Me] { Fill(Round(Me->World()), {}, {}); }, [Me] { const ARoundGame* R = Round(Me->World()); return FString::Printf(TEXT("%d of 6 slots used"), R ? R->Arms()->Load.Weapons.Num() : 0); });
	}, Shown);

	static FTunePageMaker EffectLines(TEXT("Effects"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const TPair<const TCHAR*, const TCHAR*> All[] = { { TEXT("More at once"), TEXT("MoreAtOnce") }, { TEXT("Bigger area"), TEXT("BiggerArea") }, { TEXT("Faster firing"), TEXT("FasterFiring") }, { TEXT("Longer lasting"), TEXT("LongerLasting") }, { TEXT("Bounce"), TEXT("Bounce") },
			{ TEXT("Critical hits"), TEXT("CriticalHits") }, { TEXT("Speed is power"), TEXT("SpeedIsPower") }, { TEXT("Air time"), TEXT("AirTime") }, { TEXT("Giant mode"), TEXT("GiantMode") }, { TEXT("Lucky"), TEXT("Lucky") }, { TEXT("Magnet"), TEXT("Magnet") }, { TEXT("Big tank"), TEXT("BigTank") },
			{ TEXT("Armor"), TEXT("Armor") }, { TEXT("Chain reaction"), TEXT("ChainReaction") }, { TEXT("Last stand"), TEXT("LastStand") },
			{ TEXT("Wet socks"), TEXT("WetSocks") }, { TEXT("Grudge"), TEXT("Grudge") }, { TEXT("Show-off: flip or drift"), TEXT("ShowOff") }, { TEXT("Snacks"), TEXT("Snacks") }, { TEXT("Cactus hug"), TEXT("CactusHug") } };
		for (const auto& E : All) Line(P, Me, E.Key, E.Value, 3, true, 0);
		P.Action(TEXT("Take all effects off"), [Me] { if (ARoundGame* R = Round(Me->World())) { R->Arms()->Load.Effects.Reset(); R->Arms()->Load.Give("MoreAtOnce", 0); R->Arms()->Refresh(); } }, [Me] { const ARoundGame* R = Round(Me->World()); return FString::Printf(TEXT("%d of 6 slots used"), R ? R->Arms()->Load.Effects.Num() : 0); });
	}, Shown);

	static int32 Mix = 0, Super = 0;
	static FTunePageMaker LootLines(TEXT("Loot"), 43, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		P.Action(TEXT("A chest right in front of the car"), [G] { if (ARoundGame* R = G()) R->Loot()->DropAhead(); }, [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%d on the map"), R ? R->Loot()->Chests().Num() : 0); });
		P.Action(TEXT("A golden chest, like after a good jump"), [G] { if (ARoundGame* R = G()) R->Loot()->DropAhead(true); }, [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%d golden spots"), R ? R->Loot()->GoldSpots() : 0); });
		P.Action(TEXT("A chest on every loot spot"), [G] { if (ARoundGame* R = G()) R->Loot()->DropEverywhere(); }, [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%d spots"), R ? R->Loot()->Spots() : 0); });
		P.Action(TEXT("Somebody is beaten at each landing and loses a chest: it jumps to where you get it"), [G]
		{
			if (ARoundGame* R = G()) for (const FRoad& Road : R->Map().Roads) if (Road.Points.Num()) R->Loot()->Drop(FVector(Road.Points[0].X, Road.Points[0].Y, R->Arms()->Floor(Road.Points[0], R->Crowd()->Grid.HeightAt(Road.Points[0]) + 200.f, true)), false);
		});
		P.Switch(TEXT("A chest an enemy loses lands where a car can fetch it"), "ChestLand", [] { return ALootField::bLand; }, [](bool b) { ALootField::bLand = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Such a chest stays this far from the border"), TEXT("m"), "ChestFromBorder", 5, 0, 80, 0, [] { return ALootField::FromBorder; }, [](double V) { ALootField::FromBorder = float(V); }).Starts(25).EveryCar();
		P.Number(TEXT("A lost chest jumps this high, and higher only over something in its way"), TEXT("m"), "ChestHopHigh", 1, 3, 30, 0, [] { return ALootField::HopHigh; }, [](double V) { ALootField::HopHigh = float(V); }).Starts(8).EveryCar();
		P.Switch(TEXT("Its sign travels along on a long jump"), "ChestHopSign", [] { return ALootField::bHopSign; }, [](bool b) { ALootField::bHopSign = b; }).Starts(1).EveryCar();
		P.Number(TEXT("Its trail stays after the landing, 0 is no trail"), TEXT("s"), "ChestHopTrail", .25, 0, 5, 2, [] { return ALootField::HopTrail; }, [](double V) { ALootField::HopTrail = float(V); }).Starts(1).EveryCar();
		P.Action(TEXT("Three chests on the same spot, they should land side by side"), [G] { if (ARoundGame* R = G()) R->Loot()->DropTogether(); }, [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%.1f m between the closest two"), R ? R->Loot()->Closest() : 0.f); });
		P.Choice(TEXT("Six weapons at the top level (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("The first six"), TEXT("Things that fall and burn"), TEXT("The party"), TEXT("Two super weapons and friends"), TEXT("The steady ones") }; }, [] { return Mix; }, [](int32 I) { Mix = I; })
			.OnEnter([G]
			{
				static const TArray<const TCHAR*> Mixes[5] = { { TEXT("PersonalWave"), TEXT("SharkPack"), TEXT("BeachBall"), TEXT("CoconutMortar"), TEXT("RubberDuckArmy"), TEXT("BoomerangSurfboard") }, { TEXT("WhaleDrop"), TEXT("TornadoDrift"), TEXT("MeteorLanding"), TEXT("FireTrail"), TEXT("BubbleBlower"), TEXT("CoconutMortar") },
					{ TEXT("DiscoBall"), TEXT("LoudSpeakers"), TEXT("HarpoonChain"), TEXT("GiantOctopus"), TEXT("SharkPack"), TEXT("BubbleBlower") }, { TEXT("Tsunami"), TEXT("Pinball"), TEXT("SharkPack"), TEXT("RubberDuckArmy"), TEXT("CoconutMortar"), TEXT("GiantOctopus") },
					{ TEXT("PopcornCannon"), TEXT("SquirtGun"), TEXT("FlipFlopLauncher") } };
				Fill(G(), Mixes[Mix], {});
			});
		P.Choice(TEXT("Everything for a merge, and a chest that asks (Enter)"), NAME_None, [G]
			{
				TArray<FString> Out;
				if (const ARoundGame* R = G()) for (const FRecipe& X : R->Arms()->Load.AllRecipes()) { const FWeaponInfo* I = R->Arms()->Load.Weapon(X.Name); Out.Add((I ? I->DisplayName : X.Name.ToString()) + (X.bReady ? TEXT("") : TEXT(", not in the game yet"))); }
				if (Out.IsEmpty()) Out.Add(TEXT("Only in a round"));
				return Out;
			}, [] { return Super; }, [](int32 I) { Super = I; })
			.OnEnter([G] { if (ARoundGame* R = G()) if (const TArray<FRecipe>& All = R->Arms()->Load.AllRecipes(); All.IsValidIndex(Super)) { NearlySuper(R, All[Super].Name); R->Loot()->DropAhead(); } });
		P.Action(TEXT("Merge now, if two weapons on the car are ready"), [G] { if (ARoundGame* R = G()) for (const FName N : R->Arms()->Load.CanMerge(true)) if (R->Arms()->Load.Merge(N)) { R->Arms()->Welcome(N); R->Noise2D("LootMerge"); break; } },
			[G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%d possible"), R ? R->Arms()->Load.CanMerge(true).Num() : 0); });
		const float Waits = FGameData::Get().Rule("MergeWaitSeconds");
		P.Number(TEXT("Wait before a chest offers a merge"), TEXT("s"), "MergeWait", 5, 0, 300, 0, [] { return FLoadout::WaitForMerge(); }, [Waits](double V) { FLoadout::MergeWait = FMath::IsNearlyEqual(float(V), Waits) ? -1.f : float(V); }).Starts(Waits);
		const float Rests = FGameData::Get().Rule("MergeAskAgainSeconds");
		P.Number(TEXT("After \"keep both\", a chest asks again after"), TEXT("s"), "MergeRest", 10, 0, 600, 0, [] { return FLoadout::AskAgainAfter(); }, [Rests](double V) { FLoadout::MergeRest = FMath::IsNearlyEqual(float(V), Rests) ? -1.f : float(V); }).Starts(Rests);
		// ---- the two buttons on the chest's screen, and the small signs on its cards
		P.Number(TEXT("New cards per wave, 0 takes the button away"), TEXT(""), "LootRerolls", 1, 0, 20, 0, [] { return ALootField::MostRolls(); }, [](double V) { const int32 N = FMath::RoundToInt(V); ALootField::RollsPerWave = N == ALootField::UsualRolls() ? -1 : N; }).Starts(ALootField::UsualRolls()).EveryCar();
		P.Number(TEXT("Things to throw out per round, 0 takes the button away"), TEXT(""), "LootThrowOuts", 1, 0, 20, 0, [] { return ALootField::MostThrows(); }, [](double V) { const int32 N = FMath::RoundToInt(V); ALootField::ThrowsPerRound = N == ALootField::UsualThrows() ? -1 : N; }).Starts(ALootField::UsualThrows()).EveryCar();
		P.Action(TEXT("Have both again, and take back what was thrown out (Enter)"), [G] { if (ARoundGame* R = G()) R->Loot()->GiveBack(); }, [G]
			{
				const ARoundGame* R = G();
				if (!R) return FString(TEXT("Only in a round"));
				const FLoadout& L = R->Arms()->Load;
				FString Out;
				for (const FName N : L.ThrownOut) { const FWeaponInfo* W = L.Weapon(N); const FEffectInfo* E = L.Effect(N); Out += (Out.IsEmpty() ? TEXT("") : TEXT(", ")) + (W ? W->DisplayName : E ? E->DisplayName : N.ToString()); }
				return FString::Printf(TEXT("%d and %d left, out: %s"), R->Loot()->RollsLeft(), R->Loot()->ThrowsLeft(), Out.IsEmpty() ? TEXT("nothing") : *Out);
			});
		P.Switch(TEXT("Effect cards show the old bonus beside the new one"), "CardBefore", [] { return FCardSigns::bBefore; }, [](bool b) { FCardSigns::bBefore = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Small signs on the cards"), "CardSigns", [] { return FCardSigns::bShow; }, [](bool b) { FCardSigns::bShow = b; }).Starts(1).EveryCar();
		P.Switch(TEXT("Hunt a chest carrier from the next wave"), "ChestCarriers", [] { return ALootField::bCarriers; }, [](bool b) { ALootField::bCarriers = b; }).Starts(1).EveryCar();
		P.Number(TEXT("The last wave with several prizes, from the next wave on"), TEXT(""), "PrizesToWave", 1, 0, 30, 0, [] { return double(ALootField::LastPrizes >= 0.f ? ALootField::LastPrizes : FGameData::Get().Rule("PrizesToWave")); }, [](double V) { ALootField::LastPrizes = float(V); }).Starts(FGameData::Get().Rule("PrizesToWave")).EveryCar();
		P.Number(*FString::Printf(TEXT("Prizes in each wave from wave %d to the last one above, on the map and on marked enemies (every other wave has one)"), FMath::RoundToInt(FGameData::Get().Rule("PrizesFromWave"))), TEXT(""), "PrizesPerWave", 1, 1, 5, 0,
			[] { return ALootField::ManyPrizes >= 0.f ? ALootField::ManyPrizes : FGameData::Get().Rule("PrizesPerWave"); }, [](double V) { ALootField::ManyPrizes = float(V); }).Starts(FGameData::Get().Rule("PrizesPerWave")).EveryCar();
		// A chest when everything on the car is maxed, see FullChest.cpp.
		P.Action(TEXT("Everything on the car to its last level, and open a chest (Enter)"), [G, Me]
		{
			ARoundGame* R = G();
			if (!R || !R->Arms() || R->IsPicking() || R->IsOver()) { Me->Say(TEXT("Only while a round is running"), 3.f); return; }
			FLoadout& L = R->Arms()->Load;
			const int32 Top = FMath::RoundToInt(R->Rule("WeaponMaxLevel")), Slots = FMath::RoundToInt(R->Rule("WeaponSlots")), EffectTop = FMath::RoundToInt(R->Rule("EffectMaxLevel")), EffectSlots = FMath::RoundToInt(R->Rule("EffectSlots"));
			for (const FName N : L.WeaponNames()) if (const FWeaponInfo* I = L.Weapon(N); I && I->bReady && !I->bSuper && (L.WeaponLevel(N) || L.Weapons.Num() < Slots)) L.Give(N, Top);
			for (const FName N : L.EffectNames()) if (L.EffectLevel(N) || L.Effects.Num() < EffectSlots) L.Give(N, EffectTop);
			R->Arms()->Refresh();
			R->Loot()->Open();
		});
		P.Number(TEXT("Full chest: XP for towers"), TEXT("XP"), "FullChestXp", 25, 0, 1000, 0, [] { return ALootField::FullXp >= 0.f ? ALootField::FullXp : FGameData::Get().Rule("FullChestXp"); }, [](double V) { ALootField::FullXp = float(V); }).Starts(FGameData::Get().Rule("FullChestXp")).EveryCar();
		P.Number(TEXT("Full chest: garage points, on Easy"), TEXT(""), "FullChestPoints", 1, 0, 500, 0, [] { return ALootField::FullPoints >= 0.f ? ALootField::FullPoints : FGameData::Get().Table("garage_points").Get("FullChest").Num("Points"); }, [](double V) { ALootField::FullPoints = float(V); }).Starts(FGameData::Get().Table("garage_points").Get("FullChest").Num("Points")).EveryCar();
		P.Number(TEXT("Full chest: repairs so much of the tank"), TEXT("%"), "FullChestTank", 5, 0, 100, 0, [] { return ALootField::FullTank >= 0.f ? ALootField::FullTank : FGameData::Get().Rule("FullChestTank"); }, [](double V) { ALootField::FullTank = float(V); }).Starts(FGameData::Get().Rule("FullChestTank")).EveryCar();
		P.Number(TEXT("Full chest: and of the car"), TEXT("%"), "FullChestCar", 5, 0, 100, 0, [] { return ALootField::FullCar >= 0.f ? ALootField::FullCar : FGameData::Get().Rule("FullChestCar"); }, [](double V) { ALootField::FullCar = float(V); }).Starts(FGameData::Get().Rule("FullChestCar")).EveryCar();
		P.Number(TEXT("Full chest: and of each damaged tower"), TEXT("%"), "FullChestTowers", 5, 0, 100, 0, [] { return ALootField::FullTowers >= 0.f ? ALootField::FullTowers : FGameData::Get().Rule("FullChestTowers"); }, [](double V) { ALootField::FullTowers = float(V); }).Starts(FGameData::Get().Rule("FullChestTowers")).EveryCar();
		P.Choice(TEXT("Full chest: without asking, for this round"), NAME_None, [] { TArray<FString> All; for (int32 i = 0; i < 4; ++i) All.Add(ALootField::NameOf(EFullPrize(i))); return All; },
			[G] { const ARoundGame* R = G(); return R && R->Loot() ? int32(R->Loot()->Always) : 0; }, [G](int32 I) { if (ARoundGame* R = G()) if (R->Loot()) R->Loot()->Always = EFullPrize(FMath::Clamp(I, 0, 3)); });
		P.Switch(TEXT("Show the carrier and chest badge"), "ShowCarriers", [] { return ALootField::bShowCarriers; }, [](bool b) { ALootField::bShowCarriers = b; }).Starts(1).EveryCar();
		const auto Marked = [G]
		{
			int32 N = 0;
			if (const ARoundGame* R = G()) for (const FSurfer& S : R->Crowd()->Surfers) N += S.bChestCarrier && !S.bDead;
			return FString::Printf(TEXT("%d marked"), N);
		};
		P.Action(TEXT("Bring a marked armored surfer near the car"), [G] { if (ARoundGame* R = G()) R->DropSurfers(1, "SurferKitchen", true); }, Marked);
		P.Action(TEXT("Bring marked twins near the car"), [G] { if (ARoundGame* R = G()) R->DropSurfers(1, "Twins", true); }, Marked);
		const auto ShareLine = [&P](const TCHAR* Title, FName Key, float& Override)
		{
			const float Usual = FGameData::Get().Rule(Key);
			P.Number(Title, TEXT("%"), Key, 1, 0, 100, 0, [&Override, Usual] { return (Override < 0.f ? Usual : Override) * 100.; },
				[&Override, Usual](double V) { Override = FMath::IsNearlyEqual(float(V), Usual * 100.f) ? -1.f : float(V * .01); }).Starts(Usual * 100.).EveryCar();
		};
		ShareLine(TEXT("Random map chests kept over the round"), "MapChestShare", ALootField::MapShare);
		ShareLine(TEXT("Bonus chest chance kept for ordinary surfers"), "LooseChestShare", ALootField::LooseShare);
		P.Number(TEXT("A marked enemy's chest stays for"), TEXT("s"), "CarrierSeconds", 5, 5, 300, 0, [] { return ALootField::CarrierSeconds(); }, [](double V) { ALootField::CarrierStay = float(V); }).Starts(FGameData::Get().Rule("CarrierSeconds")).EveryCar();
		P.Number(TEXT("Map chests per wave after the share"), TEXT("%"), "ChestCount", 50, 0, 600, 0, [] { return ALootField::ChestScale * 100.0; }, [](double V) { ALootField::ChestScale = V / 100.0; }).Starts(100);
		P.Number(TEXT("Chests stay for, 0 is the usual time"), TEXT("s"), "ChestStay", 15, 0, 300, 0, [] { return ALootField::StaySeconds; }, [](double V) { ALootField::StaySeconds = V; }).Starts(0);
		P.Number(TEXT("Cards in a chest"), TEXT(""), "ChestCards", 1, 1, 4, 0, [] { return double(ALootField::Cards > 0 ? ALootField::Cards : FMath::RoundToInt(FGameData::Get().Rule("LootChoices"))); }, [](double V) { ALootField::Cards = FMath::RoundToInt(V); }).Starts(3);
		P.Number(TEXT("Extra luck in golden chests"), TEXT("%"), "GoldLuck", 20, 0, 400, 0, [] { return ALootField::GoldLuck * 100.0; }, [](double V) { ALootField::GoldLuck = V / 100.0; }).Starts(120);
		P.Number(TEXT("Damage of all weapons"), TEXT("%"), "WeaponDamage", 10, 0, 1000, 0, [] { return AArsenal::DamageScale * 100.0; }, [](double V) { AArsenal::DamageScale = V / 100.0; }).Starts(100);
		P.Number(TEXT("How fast all weapons fire"), TEXT("%"), "WeaponRate", 10, 10, 500, 0, [] { return AArsenal::RateScale * 100.0; }, [](double V) { AArsenal::RateScale = V / 100.0; }).Starts(100);
		P.Number(TEXT("Shaking from big hits"), TEXT("%"), "WeaponShake", 10, 0, 300, 0, [] { return AArsenal::ShakeScale * 100.0; }, [](double V) { AArsenal::ShakeScale = V / 100.0; }).Starts(100);
		P.Switch(TEXT("Waves roll out even with nobody around"), NAME_None, [] { return AArsenal::bAlways; }, [](bool b) { AArsenal::bAlways = b; }).Starts(0);
		P.Switch(TEXT("Hide the parts on the car"), "HideParts", [] { return AArsenal::bHideParts; }, [](bool b) { AArsenal::bHideParts = b; }).Starts(0);
	}, Shown);

	static FTunePageMaker TasteLines(TEXT("Weapon habits"), 44, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Choice(TEXT("Personal wave"), "WaveBeat", [] { return TArray<FString>{ TEXT("Every 3.5 s"), TEXT("Every 5 s, hits harder") }; }, [] { return AArsenal::WaveBeat; }, [](int32 I) { AArsenal::WaveBeat = I; }).Starts(0);
		P.Switch(TEXT("Every weapon picks its own targets (off: anyone in reach)"), "WeaponTastes", [] { return AArsenal::bTastes; }, [](bool b) { AArsenal::bTastes = b; }).Starts(1);
		P.Switch(TEXT("Surfers who get blown away knock others over"), "Bowling", [] { return AArsenal::bBowling; }, [](bool b) { AArsenal::bBowling = b; }).Starts(1);
		P.Switch(TEXT("Rubber ducks burst when somebody hits you"), "DucksHitBack", [] { return AArsenal::bDucksHitBack; }, [](bool b) { AArsenal::bDucksHitBack = b; }).Starts(1);
		P.Number(TEXT("Beach ball grows with every 50 hits, 0 is never"), TEXT("%"), "BallGrowth", 0.5, 0, 25, 1, [] { return AArsenal::BallGrowth; }, [](double V) { AArsenal::BallGrowth = V; }).Starts(2.5);
		P.Number(TEXT("No ball gets wider than this"), TEXT("m"), "BallLargest", 1, 4, 40, 0, [] { return AArsenal::BallLargest * 2.0; }, [](double V) { AArsenal::BallLargest = float(V / 2.0); }).Starts(11);
		P.Action(TEXT("Make the beach ball 500 hits older"), [Me] { if (ARoundGame* R = Round(Me->World())) R->Arms()->BallHits += 500; }, [Me] { const ARoundGame* R = Round(Me->World()); return FString::Printf(TEXT("%.0f%% of its first size"), R ? R->Arms()->BallSize() * 100.f : 100.f); });
	}, Shown);

	static FTunePageMaker SizeLines(TEXT("Weapon sizes"), 45, [](FTunePage& P, UTunePanel&)
	{
		P.Number(TEXT("All weapons"), TEXT("%"), "SizeAll", 5, 20, 300, 0, [] { return AArsenal::SizeAll * 100.0; }, [](double V) { AArsenal::SizeAll = V / 100.0; }).Starts(100);
		static const TPair<const TCHAR*, const TCHAR*> All[] = { { TEXT("Personal wave"), TEXT("PersonalWave") }, { TEXT("Shark pack"), TEXT("SharkPack") }, { TEXT("Beach ball"), TEXT("BeachBall") }, { TEXT("Coconut mortar"), TEXT("CoconutMortar") },
			{ TEXT("Rubber duck army"), TEXT("RubberDuckArmy") }, { TEXT("Boomerang surfboard"), TEXT("BoomerangSurfboard") }, { TEXT("Tornado drift"), TEXT("TornadoDrift") }, { TEXT("Meteor landing"), TEXT("MeteorLanding") }, { TEXT("Fire trail"), TEXT("FireTrail") },
			{ TEXT("Bubble blower"), TEXT("BubbleBlower") }, { TEXT("Harpoon chain"), TEXT("HarpoonChain") }, { TEXT("Inflatable flamingo"), TEXT("InflatableFlamingo") } };
		const auto Slider = [&P](const TCHAR* Text, const TCHAR* Weapon)
		{
			const FName Name(Weapon);
			P.Number(Text, TEXT("%"), FName(*(FString(TEXT("Size")) + Weapon)), 5, 20, 300, 0, [Name] { const float* S = AArsenal::SizeOf.Find(Name); return S ? *S * 100.0 : 100.0; }, [Name](double V) { AArsenal::SizeOf.Add(Name, V / 100.0); }).Starts(100);
		};
		for (const auto& W : All) Slider(W.Key, W.Value);
		for (const FWeaponActMaker* M : FWeaponActMaker::All()) for (const FDataRow& R : FGameData::Get().Table("weapons").Rows) if (R.Cells[0] == M->Weapon) Slider(*R.Text("DisplayName"), M->Weapon);
		P.Number(TEXT("How much Bigger area also makes them look bigger. The hits always grow fully"), TEXT("%"), "AreaLook", 10, 0, 100, 0, [] { return AArsenal::AreaLook * 100.0; }, [](double V) { AArsenal::AreaLook = float(V / 100.0); }).Starts(50);
	}, Shown);

	/** One line per weapon and super weapon, 100 is what weapon_levels.csv says. */
	static void Shares(FTunePage& P, const TCHAR* Key, TMap<FName, float>& Of, double Most)
	{
		TMap<FName, float>* Mine = &Of;
		for (const FDataRow& R : FGameData::Get().Table("weapons").Rows)
		{
			const FName Name(*R.Cells[0]);
			P.Number(*((R.Text("Kind") == TEXT("Super") ? TEXT("SUPER: ") : TEXT("")) + R.Text("DisplayName")), TEXT("%"), FName(*(Key + Name.ToString())), 5, 0, Most, 0, [Mine, Name] { const float* S = Mine->Find(Name); return S ? *S * 100.0 : 100.0; }, [Mine, Name](double V) { Mine->Add(Name, float(V / 100.0)); }).Starts(100);
		}
	}

	static FTunePageMaker StrengthLines(TEXT("Weapon strength"), 45, [](FTunePage& P, UTunePanel&) { Shares(P, TEXT("Damage"), AArsenal::DamageOf, 500); }, Shown);
	static FTunePageMaker AreaLines(TEXT("Weapon areas"), 45, [](FTunePage& P, UTunePanel&) { Shares(P, TEXT("Area"), AArsenal::AreaOf, 300); }, Shown);
}
