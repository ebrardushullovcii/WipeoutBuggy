// Tests for the chest's second roll, for throwing one thing out, and for the small signs on the cards (LootField.h, Loadout.h, CardSigns.h).
// Whether a sign's facts are true in a fight is harness/card_signs_check.py's job. Run with: python3 harness/harness.py loot
#include "Stage.h"
#include "Arsenal.h"
#include "CardSigns.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "LootField.h"
#include "LootScreen.h"
#include "MapActors.h"
#include "Misc/CommandLine.h"
#include "Moments.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "RoundTest.h"
#include "WeaponMerge.h"
#include <cstdio>
#include <functional>
#include <set>
#include <string>
#include <vector>

namespace
{
	std::vector<std::string> Failed;
	void Expect(bool bCond, const std::string& Msg) { if (!bCond) Failed.push_back(Msg); }
	std::string Str(const FString& S) { return TCHAR_TO_UTF8(*S); }
	std::string Str(FName N) { return Str(N.ToString()); }
	TArray<FName> Names(const TArray<FOffer>& Signs) { TArray<FName> Out; for (const FOffer& O : Signs) Out.Add(O.Name); return Out; }
	std::string Listed(const TArray<FOffer>& Signs) { std::string Out; for (const FOffer& O : Signs) Out += (Out.empty() ? "" : ", ") + Str(O.Name) + " " + std::to_string(O.To); return Out; }
	bool Same(const TArray<FOffer>& A, const TArray<FOffer>& B)
	{
		if (A.Num() != B.Num()) return false;
		for (int32 i = 0; i < A.Num(); ++i) if (A[i].Name != B[i].Name || A[i].From != B[i].From || A[i].To != B[i].To || A[i].Rarity != B[i].Rarity || A[i].LeadsTo != B[i].LeadsTo || A[i].Evolves != B[i].Evolves || A[i].Key != B[i].Key) return false;
		return true;
	}

	ARoundGame* Coast(int32 Seed = 7)
	{
		UWorld* W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), Seed);
		for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController());
		ARoundGame* R = PC ? PC->GetRound() : nullptr;
		Expect(R != nullptr, "a round on the coast");
		if (!R) return nullptr;
		FRoundSetup S;
		S.Difficulty = "Medium"; S.Towers = { "WaterCannon", "Freezer", "GiantFan", "LightningTower" };
		R->UseSetup(S);
		R->Restart();
		R->StartWave();
		return R;
	}

	/** Whatever an enemy loses, wherever he was beaten: a car can fetch it and stays on the map. */
	void LostWhereACarGets()
	{
		ARoundGame* R = Coast();
		if (!R) return;
		ALootField& Loot = *R->Loot();
		const ADriveMap* Map = nullptr;
		for (TActorIterator<ADriveMap> It(R->GetWorld()); It; ++It) Map = *It;
		const FWalkGrid& Grid = R->Crowd()->Grid;
		const FCarGround& Ground = Loot.Ground();
		Expect(Ground.IsLoaded(), "the coast knows where a car gets to");
		FRandomStream Dice(11);
		int32 Moved = 0, Bad = 0, Close = 0; const int32 Many = 400;
		for (int32 i = 0; i < Many; ++i)
		{
			const FVector At(Dice.FRandRange(Map->PlayMin.X, Map->PlayMax.X), Dice.FRandRange(Map->PlayMin.Y, Map->PlayMax.Y), 300.);
			const FVector To = Loot.Landing(At);
			Moved += FVector::Dist2D(At, To) > 1.;
			if (Ground.IsGood(FVector2f(To.X, To.Y))) Close += To.X < Map->PlayMin.X + 2400. || To.X > Map->PlayMax.X - 2400. || To.Y < Map->PlayMin.Y + 2400. || To.Y > Map->PlayMax.Y - 2400.;
			else ++Bad;
		}
		Expect(Bad == 0, std::to_string(Bad) + " of " + std::to_string(Many) + " places leave a chest where no new car gets easily, also far out at sea");
		Expect(Moved > 0, "some of the places had to be left");
		Expect(Close == 0, std::to_string(Close) + " chests stand at the border");
		int32 Lost = 0, Walked = 0;
		for (const FRoad& Road : R->Map().Roads) for (const auto& P : Road.Points)
		{
			++Walked;
			const FVector To = Loot.Landing(FVector(P.X, P.Y, 300.));
			Lost += !Ground.IsGood(FVector2f(To.X, To.Y)) || Grid.Left(FVector2f(To.X, To.Y)) < 0.f;
		}
		Expect(Walked > 0 && Lost == 0, std::to_string(Lost) + " of " + std::to_string(Walked) + " places on the surfers' roads leave a chest where no new car gets easily");
		std::printf("        %d of %d places moved, %d too far out\n", Moved, Many, Bad);
		// One that lies well stays exactly there, also on a bridge.
		FVector2f Good = FVector2f::ZeroVector;
		for (const FVector2f& P : R->Map().Roads[0].Points) if (Loot.IsEasy(P)) { Good = P; break; }
		const FVector Here(Good.X, Good.Y, R->Arms()->Floor(Good, Grid.HeightAt(Good) + 100.f, true));
		Expect(FVector::Dist(Loot.Landing(Here), Here) < 1., "a good place isn't touched");
		Expect(FMath::Abs(Loot.Landing(Here + FVector(0, 0, 1500.)).Z - Here.Z) < 50., "one that was lost high up comes down to where a car drives");
		// A boss loses several at once. None lies on another one, and all of them lie well.
		const FVector2f Landing = R->Map().Roads[0].Points[0];
		Loot.Clear();
		for (int32 i = 0; i < 6; ++i) Loot.Drop(FVector(Landing.X, Landing.Y, 300.), false);
		for (const FChest& C : Loot.Chests()) Expect(Ground.IsGood(FVector2f(C.At.X, C.At.Y)), "each of a boss's chests lies well");
		// It jumps from where it was lost to where it lies, and only a long way is an event.
		FChest Hop; Hop.From = FVector(0, 0, 100); Hop.At = FVector(6000, 0, 900); Hop.Hops = 2.f; Hop.Peak = 800.f; Hop.Born = 10.;
		Expect(Hop.Flying(10.).Equals(Hop.From) && Hop.Flying(12.).Equals(Hop.At) && FMath::Abs(Hop.Flying(11.).Z - 1300.) < 1. && Hop.IsBigHop(), "a long jump goes from its owner to its place, over the middle");
		Hop.At = FVector(800, 0, 100);
		Expect(!Hop.IsBigHop() && Loot.HopPeak(Here, Here + FVector(600, 0, 0)) >= 90.f, "a few metres are only a hop");
		Expect(Loot.Chests().Num() == 6 && Loot.Closest() >= 4.4f, "and none on top of another one: " + std::to_string(Loot.Closest()) + " m");
		Loot.Clear();
	}

	/** The same for every map, from the files alone: wherever somebody is beaten on his way, pushed back or thrown far out, there is a good place, and not at the other end of the map. */
	void EveryMapHasPlaces()
	{
		Coast();
		FRandomStream Dice(5);
		for (const TCHAR* Name : { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski"), TEXT("Moon") })
		{
			FCarGround G;
			Expect(G.Load(Name), Str(FString(Name)) + " has a file that says where a car gets to");
			if (!G.IsLoaded()) continue;
			int32 Tried = 0, None = 0, Far = 0;
			for (const FDataRow& P : FGameData::Get().Table("map_road_points").Rows)
			{
				if (P.Name("Map") != FName(Name)) continue;
				for (int32 i = 0; i < 6; ++i)
				{
					const float A = Dice.FRandRange(0.f, 2.f * PI), Out = i * 1000.f;
					const FVector2f At(P.Num("X") * 100.f + FMath::Cos(A) * Out, -P.Num("Y") * 100.f + FMath::Sin(A) * Out);
					FVector2f Near;
					++Tried;
					if (!G.Nearest(At, Near, [](const FVector2f&) { return true; })) ++None;
					else Far += !G.IsGood(Near) || !G.IsMain(Near) || G.Far(Near) < 0.f || FVector2f::Distance(At, Near) > 15000.f;
				}
			}
			std::printf("        %s: %d places, %d squares are good for a chest, the farthest %.0f m from the tank\n", Str(FString(Name)).c_str(), Tried, G.Count(FCarGround::Good), G.Farthest());
			Expect(Tried > 0 && None == 0 && Far == 0, Str(FString(Name)) + ": " + std::to_string(None) + " places without and " + std::to_string(Far) + " with a place too far away, of " + std::to_string(Tried));
		}
	}

	/**
	 * On the ship a car also gets through the openings to the outside of the railing, and that was good enough once: chests lay on the gangways and in the nets.
	 * They have to be on the deck where he drives anyway. The railing is 146 m from the middle line on both sides, and 27 m in from the outer edge all around.
	 */
	void InsideTheShipsRailing()
	{
		Coast();
		FCarGround G;
		Expect(G.Load("Ship"), "the ship has a file that says where a car gets to");
		if (!G.IsLoaded()) return;
		// The sea is everything without ground that hangs together with the edge of the map.
		TArray<int32> Sea; TArray<uint8> Out; Out.Init(0, G.Kind.Num());
		for (int32 i = 0; i < G.Kind.Num(); ++i) if (!G.Kind[i] && (i % G.W == 0 || i % G.W == G.W - 1 || i < G.W || i >= G.Kind.Num() - G.W)) { Out[i] = 1; Sea.Add(i); }
		for (int32 n = 0; n < Sea.Num(); ++n)
			for (const FIntPoint& D : { FIntPoint(1, 0), FIntPoint(-1, 0), FIntPoint(0, 1), FIntPoint(0, -1) })
			{
				const int32 X = Sea[n] % G.W + D.X, Y = Sea[n] / G.W + D.Y, j = Y * G.W + X;
				if (X >= 0 && Y >= 0 && X < G.W && Y < G.H && !G.Kind[j] && !Out[j]) { Out[j] = 1; Sea.Add(j); }
			}
		int32 Good = 0, Outside = 0;
		for (int32 i = 0; i < G.Kind.Num(); ++i)
		{
			if (!(G.Kind[i] & FCarGround::Good)) continue;
			++Good;
			bool bNear = false;
			for (int32 dy = -16; dy <= 16 && !bNear; ++dy) for (int32 dx = -16; dx <= 16 && !bNear; ++dx)
			{
				const int32 X = i % G.W + dx, Y = i / G.W + dy;
				bNear = dx * dx + dy * dy <= 256 && X >= 0 && Y >= 0 && X < G.W && Y < G.H && Out[Y * G.W + X];
			}
			Outside += bNear;
		}
		Expect(Good > 20000 && Outside == 0, std::to_string(Outside) + " of " + std::to_string(Good) + " good places on the ship are less than 32 m from its outer edge, so at or outside of the railing");
		// Whoever is beaten on a gangway, all the way up to the opening, loses it onto the deck.
		int32 Tried = 0, Wrong = 0; float Farthest = 0.f;
		for (const FDataRow& P : FGameData::Get().Table("map_road_points").Rows)
		{
			if (P.Name("Map") != FName("Ship") || FMath::Abs(P.Num("Y")) < 140.f) continue;
			for (const float Aside : { -6.f, 0.f, 6.f })
			{
				const FVector2f At((P.Num("X") + Aside) * 100.f, -P.Num("Y") * 100.f);
				FVector2f Near;
				++Tried;
				if (!G.Nearest(At, Near, [](const FVector2f&) { return true; }, .2f) || FMath::Abs(Near.Y) > 14200.f) ++Wrong; else Farthest = FMath::Max(Farthest, FVector2f::Distance(At, Near) / 100.f);
			}
		}
		std::printf("        %d places on the gangways, the chest jumps at most %.0f m onto the deck\n", Tried, Farthest);
		Expect(Tried > 30 && Wrong == 0, std::to_string(Wrong) + " of " + std::to_string(Tried) + " places on the ship's gangways leave the chest outside of the railing");
	}

	void OncePerWave()
	{
		ARoundGame* R = Coast();
		if (!R) return;
		ALootField& Loot = *R->Loot();
		const int32 Wave = R->Wave();
		Expect(!Loot.CanRoll(), "nothing to roll while no chest is open");
		Loot.Open();
		const TArray<FOffer> First = Loot.Offers();
		Expect(Loot.IsPicking() && First.Num() == 3, "a chest shows three signs");
		Expect(Loot.RollsLeft() == 1 && Loot.CanRoll(), "one new roll in this wave");
		Expect(Loot.Roll(), "the roll works");
		Expect(Loot.Offers().Num() == 3, "three signs again");
		for (const FOffer& O : Loot.Offers()) Expect(!Names(First).Contains(O.Name), "all of them are new: " + Listed(First) + " became " + Listed(Loot.Offers()));
		const TArray<FOffer> Second = Loot.Offers();
		Expect(Loot.RollsLeft() == 0 && !Loot.CanRoll() && !Loot.Roll() && Same(Second, Loot.Offers()), "a second one does nothing");
		Loot.Take(0); Loot.Close();
		Expect(R->Arms()->Load.WeaponLevel(Second[0].Name) + R->Arms()->Load.EffectLevel(Second[0].Name) == Second[0].To, "the car has what the new sign said");
		Loot.Open();
		Expect(!Loot.CanRoll(), "the next chest of the same wave has none either");
		Loot.Take(0); Loot.Close();
		R->SkipTo(Wave + 1); R->StartWave();
		Expect(R->Wave() == Wave + 1, "the next wave");
		Loot.Open();
		Expect(Loot.RollsLeft() == 1 && Loot.CanRoll(), "the next wave brings another one");
		Loot.Take(0); Loot.Close();

		// Golden chests keep their promise.
		for (int32 i = 0; i < 60; ++i)
		{
			Loot.GiveBack();
			Loot.Open(true);
			Expect(Loot.Roll() && Loot.Offers().ContainsByPredicate([](const FOffer& O) { return O.Rarity > 0; }), "a golden chest still has a rare sign after a new roll");
			const int32 Rare = Loot.Offers().IndexOfByPredicate([](const FOffer& O) { return O.Rarity > 0; });
			Expect(Loot.ThrowOut(Rare) && Loot.Offers().ContainsByPredicate([](const FOffer& O) { return O.Rarity > 0; }), "and after its rare one was thrown out");
			Loot.Close();
		}
		// A quarter of an hour in F1: more per wave, or none.
		Loot.GiveBack();
		ALootField::RollsPerWave = 3;
		Loot.Open();
		Expect(Loot.Roll() && Loot.Roll() && Loot.Roll() && !Loot.Roll(), "F1 says three: three it is");
		ALootField::RollsPerWave = 0;
		Loot.GiveBack();
		Expect(!Loot.CanRoll(), "F1 says none");
		ALootField::RollsPerWave = -1;
		Loot.Close();
	}

	/** Everything at the top before the next weapon place is due, as in the owner's first round on version 13. */
	void NeverEmpty()
	{
		ARoundGame* R = Coast();
		if (!R) return;
		ALootField& Loot = *R->Loot();
		FLoadout& Load = R->Arms()->Load;
		const FGameData& D = FGameData::Get();
		const int32 All = FMath::RoundToInt(D.Rule("WeaponSlots")), Top = FMath::RoundToInt(D.Rule("WeaponMaxLevel")), EffectTop = FMath::RoundToInt(D.Rule("EffectMaxLevel"));
		int32 Wave = R->Wave();
		while (FLoadout::WeaponsBy(Wave) < All - 1) ++Wave;
		R->SkipTo(Wave); R->StartWave();
		Expect(FLoadout::WeaponsBy(R->Wave()) == All - 1, "one place is still closed in wave " + std::to_string(R->Wave()));
		const auto Fill = [&](int32 Many)
		{
			for (const FName N : Load.WeaponNames()) if (const FWeaponInfo* I = Load.Weapon(N); I && I->bReady && !I->bSuper && (Load.WeaponLevel(N) || Load.Weapons.Num() < Many)) Load.Give(N, Top);
			for (const FName N : Load.EffectNames()) if (Load.EffectLevel(N) || Load.Effects.Num() < D.Rule("EffectSlots")) Load.Give(N, EffectTop);
		};
		Fill(All - 1);
		Expect(Load.Weapons.Num() == All - 1 && Load.Possible(All - 1).IsEmpty(), "everything that's allowed so far is at the top");
		// No merge may be asked here, only what a chest without one does.
		const auto Open = [&] { Loot.Open(); if (Loot.IsPicking() && Loot.Asks().Num() && !Loot.Answer(NAME_None)) Loot.Close(); };
		const int32 Xp = R->Xp;
		Open();
		Expect(Loot.IsPicking() && Loot.Offers().Num() > 0, "the chest offers something");
		for (const FOffer& O : Loot.Offers()) Expect(!O.bEffect && !O.From, Str(O.Name) + " is a new weapon for the last place");
		Loot.Take(0); Loot.Close();
		Expect(Load.Weapons.Num() == All, "the car has " + std::to_string(Load.Weapons.Num()) + " weapons");
		// Now really everything.
		Fill(All);
		Expect(Load.Possible(All).IsEmpty(), "nothing can get better");
		const int32 Full = Loot.FullOnes;
		Open();
		Expect(Loot.IsFullChest() && R->IsPicking() && Loot.FullOnes == Full + 1 && Loot.Offers().IsEmpty() && Loot.FullOffers().Num() == 3, "three other cards");
		Expect(!Loot.CanRoll() && !Loot.CanThrow(0), "nothing to roll or throw out");
		const int32 More = Loot.XpNow();
		Expect(More >= FMath::RoundToInt(D.Rule("FullChestXp")), "worth at least the rule's XP");
		Loot.TakeFull(EFullPrize::Xp);
		Loot.TakeFull(EFullPrize::Xp);
		Expect(R->Xp == Xp + More, "it brings its XP once, " + std::to_string(R->Xp - Xp));
		Loot.Close();
		Expect(!Loot.IsPicking() && !R->IsPicking(), "and the round goes on");
		Expect(Str(R->News.TrickWorth).find(std::to_string(More)) != std::string::npos && !R->News.TrickText.IsEmpty(), "and says so: " + Str(R->News.TrickText) + " " + Str(R->News.TrickWorth));

		// Repairs: the card says what they do.
		R->HurtCar(R->CarMax() * .5f); R->FillTank(1e9f); R->HurtTank(R->TankNow() * .5f, FVector::ZeroVector);
		const float Tank = R->TankShare(), Car = R->CarHealth();
		Expect(Loot.BestFull() == EFullPrize::Repair, "half a tank: repairs help most");
		Open();
		const FString Says = Loot.FullOffers()[2].Lines[0];
		Loot.TakeFull(EFullPrize::Repair); Loot.Close();
		Expect(FMath::Abs(R->TankShare() - Tank - D.Rule("FullChestTank") * .01f) < .002f && R->CarHealth() > Car, "tank and car are better, " + Str(Says));
		Expect(Str(Says).find(std::to_string(FMath::RoundToInt(R->TankShare() * 100.f))) != std::string::npos, "and it's what the card said: " + Str(Says));

		// Garage points: in the profile right away, and never twice for the same ones.
		UProfile* Me = UProfile::Get(R);
		if (!Me) { Expect(false, "somebody's profile"); return; }
		const int32 Bank = Me->Points(), Each = Loot.PointsNow();
		Expect(Each == FMath::RoundToInt(D.Table("garage_points").Get("FullChest").Num("Points") * R->DifficultyInfo().GaragePoints) && Each > 0, "a chest pays " + std::to_string(Each));
		Open(); Loot.TakeFull(EFullPrize::Points, true); Loot.Close();
		Expect(Me->Points() == Bank + Each && Loot.Points == Each, "paid while the round goes on");
		Expect(Me->PayChests(R->Seed(), Each) == 0 && Me->Points() == Bank + Each, "going on from an older save pays nothing twice");

		// From now on without asking.
		Open();
		Expect(!R->IsPicking() && Me->Points() == Bank + 2 * Each && Loot.Points == 2 * Each, "the next one doesn't stop anybody");
		// Kept in a saved round, and an open chest comes back open.
		FString Why;
		const TSharedPtr<FJsonObject> Auto = FRoundSave::Snap(*R, *Me);
		Loot.Always = EFullPrize::None;
		Open();
		Expect(Loot.IsFullChest(), "it asks again");
		const int32 Counted = Loot.FullOnes;
		const TSharedPtr<FJsonObject> Asking = FRoundSave::Snap(*R, *Me);
		Loot.Close();
		// Something new to pick: the usual cards, whatever is taken without asking.
		Loot.Always = EFullPrize::Xp;
		const FName Gone = Load.Weapons.Last().Name;
		Load.Weapons.RemoveAll([Gone](const FCarried& C) { return C.Name == Gone; });
		Open();
		Expect(Loot.IsPicking() && !Loot.IsFullChest() && Loot.Offers().Num() > 0, "a free place brings the usual cards back");
		Loot.Take(0); Loot.Close();
		R->Restart(); R->StartWave();
		Expect(R->Loot()->Always == EFullPrize::None && !R->Loot()->Points, "a new round asks");
		if (!Auto || !Asking) { Expect(false, "pictures of the round"); return; }
		Expect(FMoments::Start(*R, Auto.ToSharedRef(), Why) && R->Loot()->Always == EFullPrize::Points && R->Loot()->Points == 2 * Each, "a saved round keeps it: " + Str(Why));
		Expect(FMoments::Start(*R, Asking.ToSharedRef(), Why) && R->Loot()->IsFullChest() && R->Loot()->Always == EFullPrize::None, "an open one comes back open: " + Str(Why));
		Expect(R->Loot()->FullOnes == Counted, "continuing a full choice counts that chest only once");
		Expect(R->Loot()->PointsNow() == 0, "practice pays nothing");
		R->Loot()->TakeFull(EFullPrize::Xp); R->Loot()->Close();
		Auto->SetNumberField(TEXT("fullAlways"), 1e300); Auto->SetNumberField(TEXT("chestPoints"), -5); Auto->SetNumberField(TEXT("fullChests"), 1e300);
		Expect(FMoments::Start(*R, Auto.ToSharedRef(), Why) && int32(R->Loot()->Always) <= 3 && R->Loot()->Points >= 0, "a broken file opens too");
	}

	void ThrownOut()
	{
		ARoundGame* R = Coast();
		if (!R) return;
		ALootField& Loot = *R->Loot();
		FLoadout& Load = R->Arms()->Load;
		Loot.Open();
		const TArray<FOffer> Before = Loot.Offers();
		const FName Goes = Before[1].Name;
		Expect(Loot.ThrowsLeft() == 1 && Loot.CanThrow(1) && Loot.ThrowOut(1), "one can go");
		Expect(Loot.Offers().Num() == 3 && Loot.Offers()[0].Name == Before[0].Name && Loot.Offers()[2].Name == Before[2].Name && !Names(Before).Contains(Loot.Offers()[1].Name), "the others stay and something new takes its place: " + Listed(Before) + " became " + Listed(Loot.Offers()));
		Expect(Loot.ThrowsLeft() == 0 && !Loot.CanThrow(0) && !Loot.ThrowOut(0), "only one in a round");
		// Only that one card is gone. Every place stays, and so does everything else that could hang there.
		{
			const auto Could = [&](bool bWithout) { std::set<std::string> Out; const TSet<FName> Was = Load.ThrownOut; if (!bWithout) Load.ThrownOut.Reset(); for (const FOffer& X : Load.Possible(6)) Out.insert(Str(X.Name) + " " + std::to_string(X.From)); Load.ThrownOut = Was; return Out; };
			std::set<std::string> All = Could(false), Left = Could(true);
			Expect(All.size() == Left.size() + 1, "of " + std::to_string(All.size()) + " cards " + std::to_string(Left.size()) + " are left");
			for (const std::string& N : Left) Expect(All.count(N) == 1, N + " wasn't there before");
		}
		Loot.Take(0); Loot.Close();
		FRandomStream Dice(3);
		bool bBack = false;
		for (int32 i = 0; i < 2000; ++i) bBack |= Names(Load.Roll(Dice)).Contains(Goes);
		Expect(!bBack, Str(Goes) + " never comes again");
		R->SkipTo(R->Wave() + 2); R->StartWave();
		Expect(Loot.ThrowsLeft() == 0 && Load.ThrownOut.Contains(Goes), "also not in later waves");
		R->Restart(); R->StartWave();
		Expect(Loot.ThrowsLeft() == 1 && R->Arms()->Load.ThrownOut.IsEmpty(), "a new round starts with everything");

		// What the car has stays, at its level.
		Load.Give("SharkPack", 2);
		Load.ThrownOut.Add("SharkPack");
		bBack = false;
		for (int32 i = 0; i < 500; ++i) bBack |= Names(Load.Roll(Dice)).Contains("SharkPack");
		Expect(!bBack && Load.WeaponLevel("SharkPack") == 2, "a weapon on the car keeps its level and gets no more");
		// Nothing leads to something that can't happen any more. Sharknado needs the sharks at their last level.
		FOffer O; O.Name = "TornadoDrift"; O.From = 0; O.To = 1;
		Load.Describe(O);
		Expect(O.LeadsTo != "Sharknado", "the tornado drift doesn't promise a Sharknado without sharks");
		const FRecipe* Shark = Load.Recipe("Sharknado");
		Expect(Shark && !Load.IsOpen(*Shark), "and the merge is closed");
		Load.ThrownOut.Reset();
		Expect(Shark && Load.IsOpen(*Shark), "without it, it's open");
		Load.Give("SharkPack", 5); Load.ThrownOut.Add("SharkPack");
		Expect(Load.IsOpen(*Shark), "sharks that are finished already don't close it");
		Load.ThrownOut.Reset();

		// A trick needs one of its effects. With all of them gone, the card says nothing about it.
		for (const FName N : Load.WeaponNames())
		{
			const FWeaponInfo* W = Load.Weapon(N);
			if (!W || W->bSuper || !FLoadout::Evolution(N)) continue;
			const TArray<FName> Keys = Load.KeysOf(N);
			if (Keys.IsEmpty() || Load.WeaponLevel(N)) continue;
			FOffer X; X.Name = N; X.To = 1;
			Load.ThrownOut.Reset(); Load.Describe(X);
			Expect(X.Evolves == N && Keys.Contains(X.Key), Str(N) + " names an effect for its trick");
			for (int32 i = 0; i < Keys.Num(); ++i)
			{
				Load.ThrownOut.Add(Keys[i]); Load.Describe(X);
				if (i < Keys.Num() - 1) Expect(X.Evolves == N && !Load.ThrownOut.Contains(X.Key), Str(N) + " names the other effect once one is gone");
				else Expect(X.Evolves.IsNone(), Str(N) + " promises no trick without any of its effects");
			}
			Load.ThrownOut.Reset();
		}
	}

	void NearlyEmpty()
	{
		ARoundGame* R = Coast();
		if (!R) return;
		ALootField& Loot = *R->Loot();
		FLoadout& Load = R->Arms()->Load;
		// Twelve full slots, and only two things left to improve.
		Load.Clear();
		int32 W = 0, E = 0;
		for (const FName N : Load.WeaponNames()) if (const FWeaponInfo* I = Load.Weapon(N); I && !I->bSuper && I->bReady && W < 6) { ++W; Load.Give(N, W == 1 ? 4 : 5); }
		for (const FName N : Load.EffectNames()) if (E < 6) { ++E; Load.Give(N, E == 1 ? 2 : 3); }
		Expect(Load.IsFull() && Load.Possible().Num() == 2, "two things left, there are " + std::to_string(Load.Possible().Num()));
		for (FCarried& C : Load.Weapons) C.Since = 1e9; // nobody asks about a merge now
		Loot.Open();
		Expect(Loot.Offers().Num() == 2 && !Loot.CanRoll() && !Loot.Roll() && Loot.RollsLeft() == 1, "a roll that can't bring anything new isn't used up");
		Expect(Loot.CanThrow(0) && Loot.ThrowOut(0) && Loot.Offers().Num() == 1, "one of two can go, and then one is left");
		ALootField::ThrowsPerRound = 5;
		Expect(Loot.ThrowsLeft() == 4 && !Loot.CanThrow(0) && !Loot.ThrowOut(0) && Loot.Offers().Num() == 1, "the last one can't: a chest never ends up empty");
		ALootField::ThrowsPerRound = -1;
		Loot.Take(0); Loot.Close();
	}

	void SaveAndContinue()
	{
		ARoundGame* R = Coast();
		if (!R) return;
		const UProfile* Me = UProfile::Get(R);
		if (!Me) { Expect(false, "somebody's profile"); return; }
		ALootField& Loot = *R->Loot();
		Loot.Open();
		Expect(Loot.Roll(), "rolled");
		const FName Out = Loot.Offers()[0].Name;
		Expect(Loot.ThrowOut(0), "threw one out");
		const TArray<FOffer> Hang = Loot.Offers();
		const TSharedPtr<FJsonObject> File = FRoundSave::Snap(*R, *Me);
		Expect(File.IsValid(), "a picture of the round");
		if (!File) return;
		Loot.Close();
		R->Restart(); R->StartWave();
		Expect(R->Loot()->RollsLeft() == 1 && R->Loot()->ThrowsLeft() == 1, "a new round in between");
		FString Why;
		Expect(FMoments::Start(*R, File.ToSharedRef(), Why), "continues: " + Str(Why));
		Expect(R->Loot()->IsPicking() && Same(R->Loot()->Offers(), Hang), "the same signs hang there: " + Listed(Hang) + " and now " + Listed(R->Loot()->Offers()));
		Expect(R->Loot()->RollsLeft() == 0 && !R->Loot()->CanRoll(), "the wave's roll stays used");
		Expect(R->Loot()->ThrowsLeft() == 0 && R->Arms()->Load.ThrownOut.Contains(Out) && R->Arms()->Load.ThrownOut.Num() == 1, Str(Out) + " stays out");
		R->Loot()->Take(0); R->Loot()->Close();

		// The Golden Duck's chest has nothing but epic ones, also in a new roll after continuing.
		const auto AllEpic = [R] { for (const FOffer& O : R->Loot()->Offers()) if (O.To - O.From > 1 && O.Rarity < 2) return false; return R->Loot()->Offers().Num() > 0; };
		R->Loot()->GiveBack();
		R->Loot()->Open(true, 1000.f);
		Expect(AllEpic(), "the duck's chest is all epic: " + Listed(R->Loot()->Offers()));
		const TSharedPtr<FJsonObject> Duck = FRoundSave::Snap(*R, *Me);
		R->Loot()->Close();
		Expect(Duck && FMoments::Start(*R, Duck.ToSharedRef(), Why) && R->Loot()->IsPicking(), "continues at the duck's chest: " + Str(Why));
		Expect(R->Loot()->Roll() && AllEpic(), "and a new roll there is all epic too: " + Listed(R->Loot()->Offers()));
		R->Loot()->Close();

		// A file from before there was any of this.
		for (const TCHAR* Field : { TEXT("rolledIn"), TEXT("rolled"), TEXT("thrownOuts"), TEXT("thrownOut") }) { Expect(File->HasField(Field), "the file has " + Str(FString(Field))); File->RemoveField(Field); }
		Expect(FMoments::Start(*R, File.ToSharedRef(), Why), "an old file opens: " + Str(Why));
		Expect(R->Loot()->RollsLeft() == 1 && R->Loot()->ThrowsLeft() == 1 && R->Arms()->Load.ThrownOut.IsEmpty(), "with both unused");
		R->Loot()->Close();
		// And one that somebody broke.
		File->SetNumberField(TEXT("rolledIn"), 1e300); File->SetNumberField(TEXT("rolled"), -5); File->SetNumberField(TEXT("thrownOuts"), 1e300); File->SetStringField(TEXT("thrownOut"), TEXT("SharkPack"));
		Expect(FMoments::Start(*R, File.ToSharedRef(), Why) && R->Loot()->ThrowsLeft() == 0 && R->Loot()->RollsLeft() <= 1, "a broken file opens too");
		R->Loot()->Close();
	}

	void RobotsOnlyWhenAsked()
	{
		// The same dice with and without the switch: the first chest of a round that never uses them must be the very same.
		TArray<FString> Picks[2];
		for (int32 Round = 0; Round < 2; ++Round)
		{
			ARoundGame* R = Coast(11);
			if (!R) return;
			ALootField& Loot = *R->Loot();
			Loot.Decide = [](const TArray<FOffer>& Offers) { return Offers.Num() - 1; };
			if (Round) { Loot.DecideRoll = [](const TArray<FOffer>&) { return false; }; Loot.DecideThrow = [](const TArray<FOffer>&) { return INDEX_NONE; }; }
			for (int32 i = 0; i < 12; ++i) Loot.Open();
			Picks[Round] = Loot.Picks;
			if (!Round) continue;
			int32 Asked = 0;
			// Twelve chests in the first wave leave hardly anything to offer, so this needs a fresh round.
			R->Restart(); R->StartWave();
			Loot.DecideRoll = [&Asked](const TArray<FOffer>&) { ++Asked; return true; };
			Loot.DecideThrow = [](const TArray<FOffer>&) { return 0; };
			Loot.Open(); Loot.Open();
			Expect(Asked == 1 && Loot.RollsLeft() == 0 && Loot.ThrowsLeft() == 0 && Loot.Picks.Num() == 4, "a robot that wants to uses each of them once: " + std::to_string(Loot.Picks.Num()) + " lines");
		}
		Expect(Picks[0].Num() == 12 && Picks[0] == Picks[1], "asking a robot that never wants to changes no dice");
	}

	void UpgradeNumbers()
	{
		FLoadout Load;
		Load.Reset("PersonalWave");
		const FGameData& Data = FGameData::Get();
		const int32 Max = FMath::RoundToInt(Data.Rule("WeaponMaxLevel"));
		for (FName N : Load.WeaponNames())
		{
			const FWeaponInfo* W = Load.Weapon(N);
			if (!W || !W->bReady || W->bSuper) continue;
			Expect(FLoadout::MostWeaponLevel(N) == Max && !Load.KeysOf(N).IsEmpty(), Str(N) + " can learn its trick");
			for (int32 L = 2; L <= Max; ++L)
			{
				FOffer O; O.Name = N; O.From = L - 1; O.To = L;
				FString What, By;
				const auto& A = Data.Weapon(N, L - 1);
				const auto& B = Data.Weapon(N, L);
				const std::string Label = Str(N) + " level " + std::to_string(L);
				Expect(B.Level == L && !B.New.IsEmpty() && FLootScreen::Change(Load, O, What, By), Label + " gives a visible upgrade");
				if (B.Count > A.Count) Expect(By == FString::Printf(TEXT("+%d"), B.Count - A.Count), Label + " count");
				if (N == "InflatableFlamingo" && L == 4) Expect(What == TEXT("Damage") && By == TEXT("+21%"), "sharper beaks, same orbit speed");
			}
		}
		for (FName N : Load.EffectNames())
		{
			FString Last;
			for (int32 L = 1; L <= 3; ++L)
			{
				FOffer O; O.Name = N; O.bEffect = true; O.To = L;
				FString What, Book, Card;
				Expect(FLootScreen::Change(Load, O, What, Book) && !Book.IsEmpty() && Book != Last, Str(N) + " has a distinct bonus at " + std::to_string(L));
				O.From = L - 1;
				Expect(FLootScreen::Change(Load, O, What, Card) && Card == (L == 1 ? Book : Last + TEXT(" to ") + Book), Str(N) + " chest agrees with the book");
				Load.Give(N, L);
				if (N == "FasterFiring") Expect(Book == FString::Printf(TEXT("+%d%%"), FMath::RoundToInt(Load.Power.FireRate * 100.f)), "fire rate agrees with the car");
				if (N == "ShowOff") Expect(Book == FString::Printf(TEXT("+%d"), Load.Power.TrickReload), "reload count agrees with the car");
				Last = Book;
			}
			Load.Give(N, 0);
		}
		// Each merged weapon has its own extra move, described on the merge card.
		for (const FRecipe& R : Load.AllRecipes()) if (R.bReady)
		{
			const FWeaponInfo* Super = Load.Weapon(R.Name);
			Expect(Super && Super->bSuper && Super->bReady && FWeaponActMaker::Find(R.Name) && FMergeNumbers::On(R.Name), Str(R.Name) + " is a live weapon with its move on");
		}
		const auto Quoted = [&](FName Super, FName Stat, int32 Amount, const TCHAR* Words)
		{
			const FWeaponInfo* Info = Load.Weapon(Super);
			Expect(Info && Info->What.Contains(Words) && FMergeNumbers::Get(Super, Stat) == Amount, Str(Super) + " card disagrees with " + Str(Stat));
		};
		Quoted("Pinball", "Hits", 2500, TEXT("2,500 hits"));
		Quoted("Pinball", "PerWave", 2, TEXT("Two per wave"));
		Quoted("CrabBombers", "Parts", 5, TEXT("Five parts"));
		Quoted("DriveIn", "Seats", 40, TEXT("40 sit"));
		Quoted("FireBrigade", "PerBucket", 10, TEXT("10 brigade kills"));
		// Each alternative printed in the book must work on its own.
		for (const FRecipe& R : Load.AllRecipes()) if (R.bReady)
			for (FName Key : { R.Effect, R.Effect2 }) if (R.IsKey(Key))
			{
				FLoadout Car;
				Car.Reset(R.Weapon1);
				Car.Give(R.Weapon1, Max); Car.Give(R.Weapon2, Max);
				Expect(!Car.CanMerge(true).Contains(R.Name), Str(R.Name) + " needs its effect");
				Car.Give(Key, R.EffectLevel);
				const std::string Label = Str(R.Name) + " with " + Str(Key);
				Expect(Car.IsEvolved(R.Weapon1) && Car.IsEvolved(R.Weapon2), Label + " teaches both tricks");
				Expect(Car.CanMerge(true).Contains(R.Name) && Car.Merge(R.Name) && Car.Weapons.Num() == 1 && Car.WeaponLevel(R.Name) == 1 && Car.EffectLevel(Key) == R.EffectLevel, Label + " returns one slot and keeps the effect");
			}
	}

	void Signs()
	{
		using S = FCardSigns::ESays;
		FLoadout Load;
		Load.Reset("PersonalWave");
		const FGameData& D = FGameData::Get();
		const auto Of = [&Load](FName N, bool bEffect, int32 To = 1) { FOffer O; O.Name = N; O.bEffect = bEffect; O.To = To; return FCardSigns::Of(Load, O); };
		for (const FName N : Load.WeaponNames())
		{
			const FWeaponInfo* W = Load.Weapon(N);
			if (W->bSuper || !W->bReady) continue;
			const auto Has = Of(N, false);
			Expect(Has.Num() == 3, Str(N) + " has three signs, it has " + std::to_string(Has.Num()));
			if (Has.Num() != 3) continue;
			Expect((Has[0] == S::Boost) == (W->Trigger == "Boost") && (Has[0] == S::Drift) == (W->Trigger == "Drift") && (Has[0] == S::Jump) == (W->Trigger == "Landing"), Str(N) + " says what sets it off");
			Expect((Has[2] == S::NoFlyers) == (W->FlyerDamage <= 0.f), Str(N) + " says whether it hits flyers");
			Expect(Has[1] == S::Strong || Has[1] == S::Grows, Str(N) + " is strong now or grows");
			Expect(Of(N, false, 5)[1] == S::Grown, Str(N) + " is fully grown at its last level");
			Expect(D.Table("card_signs").Find(N) != nullptr, Str(N) + " has a row in card_signs.csv");
		}
		for (const FName N : Load.EffectNames()) { const auto Has = Of(N, true); Expect(Has.Num() >= 2 && (Has[1] == S::Strong || Has[1] == S::Grows), Str(N) + " has its two signs"); Expect(Of(N, true, 3)[1] == S::Grown, Str(N) + " is fully grown at level 3"); }
		for (FName N : Load.EffectNames())
		{
			const FEffectInfo& E = *Load.Effect(N);
			for (int L = 1; L <= 3; ++L)
			{
				Load.Give(N, L);
				const FString Shown = E.OtherBonus(L);
				Expect(Shown.IsEmpty() == E.Stat2.IsNone(), Str(N) + " shows every bonus in the book");
				if (E.Stat2.IsNone()) continue;
				const FPower& P = Load.Power;
				FString Number;
				if (N == "CriticalHits" || N == "GiantMode")
					Number = FString::Printf(TEXT("%.2fx"), N == "CriticalHits" ? P.CritDamage : P.CarSize);
				else
				{
					const float Share = N == "Bounce" ? P.ExtraHitShare : N == "BigTank" ? P.BoostRefill :
						N == "ChainReaction" ? P.ExplodeHealthShare : N == "Grudge" ? P.GrudgeMost :
						N == "ShowOff" ? P.TrickDamage : P.SnackHeal;
					Number = FString::Printf(TEXT("%d%%"), FMath::RoundToInt(100.f * Share));
				}
				Expect(Shown.Contains(Number), Str(N) + " second bonus at level " + std::to_string(L) + " should be " + Str(Number));
			}
			Load.Give(N, 0);
		}
		for (const FDataRow& R : D.Table("card_signs").Rows) Expect(Load.Weapon(FName(*R.Cells[0])) || Load.Effect(FName(*R.Cells[0])), "card_signs.csv: " + Str(R.Cells[0]) + " is a weapon or an effect");
		Expect(Of("LightningLink", false)[0] == S::Towers && Of("TornadoDrift", false)[0] == S::Drift && Of("SharkPack", false)[2] == S::NoFlyers && Of("CoconutMortar", false)[2] == S::FewFlyers && Of("BeachBall", false)[2] == S::Flyers, "a few that everybody can check in the tables");
		Expect(Of("NoSuchThing", false).Num() < 3, "something without facts promises nothing about them");
	}
}

int TestLoot(const std::string& Repo, const std::string& Maps)
{
	GLogLevel = ELogVerbosity::Error;
	FCommandLine::Set(FString(("-DataDir=" + Repo + "/data").c_str()));
	FStage::Wake(Repo);
	FGameData::Reload();
	const bool bHaveMap = !Maps.empty() && FStage::LoadMap(Maps, TEXT("Coast"));
	struct FCase { const char* Name; std::function<void()> Run; bool bMap; };
	const std::vector<FCase> Cases = { { "a_new_roll_once_per_wave", OncePerWave, true }, { "thrown_out_for_the_round", ThrownOut, true }, { "a_chest_is_never_empty", NeverEmpty, true }, { "nearly_everything_full", NearlyEmpty, true }, { "save_and_continue", SaveAndContinue, true }, { "lost_where_a_car_gets", LostWhereACarGets, true }, { "every_map_has_places_for_chests", EveryMapHasPlaces, false }, { "chests_lie_inside_the_ships_railing", InsideTheShipsRailing, false }, { "robots_only_when_asked", RobotsOnlyWhenAsked, true }, { "every_card_has_its_signs", Signs, false }, { "upgrade_numbers_and_merge_keys", UpgradeNumbers, false } };
	int32 Bad = 0;
	for (const FCase& C : Cases)
	{
		if (C.bMap && !bHaveMap) { std::printf("  SKIP  %s (no coast map here)\n", C.Name); continue; }
		Failed.clear();
		C.Run();
		std::printf("  %s  %s\n", Failed.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failed) std::printf("        - %s\n", F.c_str());
		Bad += !Failed.empty();
	}
	return Bad ? 1 : 0;
}
