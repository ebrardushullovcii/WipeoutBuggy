// Every small surprise once on its own map: does it start, does it end by itself, and is everything put back when the wave is
// skipped, the round is lost or the player starts again in the middle of it. "Put back" is what a player would see: nobody
// still holds a sandwich or has his head in the sand, nobody is held or lured, and everybody who is left walks on.
// Run with: python3 harness/harness.py surprises
#include "Stage.h"
#include "Arsenal.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "Misc/CommandLine.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "Surprises.h"
#include "LootField.h"
#include "TankActor.h"
#include <cstdio>
#include <map>
#include <string>
#include <vector>

namespace
{
	std::vector<std::string> Failed;
	void Expect(bool bCond, const std::string& Msg) { if (!bCond) Failed.push_back(Msg); }
	std::string Str(const FString& S) { return TCHAR_TO_UTF8(*S); }
	constexpr float Dt = 1.f / 30.f;

	struct FRoundHere
	{
		UWorld* W = nullptr; ARoundGame* R = nullptr; ASurprises* S = nullptr;
		void Step(float Seconds) { for (float T = 0.f; T < Seconds; T += Dt) W->Step(Dt); }
		bool Runs() const { return S->Small.Running != ESmall::Num; }
	};

	FRoundHere Open(FName Map, int32 Wave, int32 Seed)
	{
		FRoundHere H;
		H.W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), Seed);
		for (TActorIterator<AActor> It(H.W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(H.W->GetFirstPlayerController());
		H.R = PC ? PC->GetRound() : nullptr;
		if (!H.R) return H;
		FRoundSetup S;
		S.Map = Map; S.Difficulty = "Medium";
		H.R->UseSetup(S);
		H.R->Restart();
		H.R->SkipTo(Wave);
		H.R->StartWave();
		H.S = ASurprises::Of(H.R);
		if (H.S) H.S->Prepare(H.R->Arms()->Art());
		return H;
	}

	/** What a player would still see of a surprise that is over. */
	struct FLeft { int32 Alive = 0, Props = 0, Lured = 0, Held = 0, Stopped = 0, Stood = 0; std::string Who; };
	FLeft Look(FRoundHere& H, float Seconds)
	{
		// The surprise has ended. During the cleanup check, let everyone
		// walk on without starting new knockdowns from unrelated crossings.
		const TGuardValue<bool> WalkOn(ACrowd::bBreakingWaves, false);
		std::map<int32, float> Was;
		for (const FSurfer& S : H.R->Surfers->Surfers) if (!S.bDead) Was[S.Id] = S.Left;
		H.Step(Seconds);
		FLeft L;
		const double Now = H.R->Surfers->Clock();
		for (const FSurfer& S : H.R->Surfers->Surfers)
		{
			if (S.bDead) continue;
			++L.Alive;
			L.Props += (S.Props & (SmallCrowd::Sandwich | SmallCrowd::Bitten)) != 0;
			// After a lost round all of them cheer, and nobody asks any more what one was on the way to.
			const bool bLured = S.Lure && S.Mood != ESurferMood::Cheer;
			L.Lured += bLured;
			if (bLured && L.Lured <= 3) L.Who += " [lured, mood " + std::to_string(int32(S.Mood)) + ", clip " + std::to_string(int32(S.Clip)) + "]";
			L.Held += S.Mood == ESurferMood::Held;
			// Riders who crossed on an earlier breaking wave may still be paying off their
			// saved time at the tank (`WhichWay`); that stop is unrelated to the surprise.
			L.Stopped += S.StopUntil > Now + 1.0 && S.StopClip != ESurferClip::WhichWay;
			const auto Before = Was.find(S.Id);
			// Only those who have nothing else to do: no flyer, no boss, nobody with a job of their own.
			if (Before == Was.end() || !SmallTools::IsNormal(S) || S.Info->Name != "Surfer" || S.Mood == ESurferMood::HitTank || S.Mood == ESurferMood::HitTower || S.Mood == ESurferMood::Roam || S.Mood == ESurferMood::Gather || S.Left < Before->second - 1.f || S.Left < 3.f) continue;
			++L.Stood;
			if (L.Stood <= 3) L.Who += " [mood " + std::to_string(int32(S.Mood)) + ", clip " + std::to_string(int32(S.Clip)) + ", " + std::to_string(int32(S.Left)) + " m left, was " + std::to_string(int32(Before->second)) + ", stopped for " + std::to_string(int32(S.StopUntil - Now)) + " s]";
		}
		return L;
	}
	void Clean(FRoundHere& H, const std::string& When, bool bWalks)
	{
		FVector At;
		Expect(!H.Runs(), When + ": it is over");
		Expect(!H.S->Small.Points(At), When + ": no arrow is left");
		const FLeft L = Look(H, 12.f);
		Expect(!L.Props, When + ": " + std::to_string(L.Props) + " still carry a sandwich");
		Expect(!L.Lured, When + ": " + std::to_string(L.Lured) + " are still lured" + L.Who);
		Expect(!L.Held, When + ": " + std::to_string(L.Held) + " are still held");
		Expect(!L.Stopped, When + ": " + std::to_string(L.Stopped) + " are still stopped");
		// With the car beside them the round can be lost meanwhile, and then everybody stands and cheers.
		if (bWalks && H.R->GetPhase() == ERoundPhase::Fighting) Expect(!L.Stood, When + ": " + std::to_string(L.Stood) + " of " + std::to_string(L.Alive) + " didn't walk on in 12 seconds:" + L.Who);
	}

	/** As from the F1 menu. Some only work with surfers close to the car, so the second try puts the car beside whoever is in front. */
	FString Begin(FRoundHere& H, ESmall Which)
	{
		FString Said = H.S->Small.StartNow(*H.R, Which);
		if (H.Runs() || !H.R->Car()) return Said;
		const FSurfer* First = nullptr;
		for (const FSurfer& S : H.R->Surfers->Surfers) if (!S.bDead && SmallTools::IsNormal(S) && (!First || S.Left < First->Left)) First = &S;
		if (!First) return Said;
		H.R->Car()->SetActorLocation(First->Pos + FVector(600, 0, 150));
		H.Step(1.f);
		Said = H.S->Small.StartNow(*H.R, Which);
		return H.Runs() ? Said + TEXT(" (with the car beside the surfers)") : Said;
	}

	void One(ESmall Which, const std::string& Maps)
	{
		FSmallSurprises Names;
		const FName Map = Names.All[(int32)Which]->Map();
		const std::string Title = Str(Names.Title(Which));
		if (!FStage::LoadMap(Maps, Map.ToString())) { std::printf("        (no map %s here)\n", Str(Map.ToString()).c_str()); return; }
		const int32 Wave = 9;
		// 1. Left alone it ends by itself.
		{
			FRoundHere H = Open(Map, Wave, 3);
			Expect(H.R && H.S, "a round on " + Str(Map.ToString()));
			if (!H.R || !H.S) return;
			H.Step(15.f);
			const FString Said = Begin(H, Which);
			Expect(H.Runs(), "it starts: " + Str(Said));
			if (!H.Runs()) return;
			float Took = 0.f;
			while (H.Runs() && Took < 300.f && // what the gulls keep comes back with the end of the wave, and in the flood that takes a while
				 H.R->GetPhase() == ERoundPhase::Fighting) { H.Step(0.5f); Took += 0.5f; }
			std::printf("        %-22s %-8s ran %.1f s%s\n", Title.c_str(), Str(Map.ToString()).c_str(), Took, H.S->Small.bStandIn[(int32)Which] ? ", in plain shapes" : "");
			Expect(!H.Runs() || H.R->GetPhase() != ERoundPhase::Fighting, "it ends by itself within 300 seconds");
			if (H.R->GetPhase() == ERoundPhase::Fighting) Clean(H, "after its own end", true);
		}
		// 2. The wave is skipped, the round is lost, or the player starts again, 4 seconds into it.
		for (int32 How = 0; How < 3; ++How)
		{
			FRoundHere H = Open(Map, Wave, 3);
			if (!H.R || !H.S) return;
			H.Step(15.f);
			Begin(H, Which);
			if (!H.Runs()) return;
			H.Step(4.f);
			const std::string When = How == 0 ? "wave skipped in the middle" : How == 1 ? "round lost in the middle" : "started again in the middle";
			if (How == 0) { H.R->SkipTo(Wave + 1); H.Step(0.2f); H.R->StartWave(); H.Step(3.f); }
			if (How == 1) { H.R->Lose(false); H.Step(3.f); }
			if (How == 2) { H.R->Restart(); H.R->SkipTo(Wave); H.R->StartWave(); H.Step(3.f); }
			Clean(H, When, How != 1);
			if (How == 1)
			{
				// And the next round after the lost one is like any other.
				H.R->Restart(); H.R->SkipTo(Wave); H.R->StartWave(); H.Step(3.f);
				Clean(H, "the round after the lost one", true);
			}
		}
	}
}

namespace
{
	const char* ChestIs(const FRunawayChest& C) { static const char* N[] = { "away", "sits", "notices", "runs", "skids", "lies", "digs", "shows" }; return N[(int32)C.State]; }
	const char* DustinIs(const FDustin& D) { static const char* N[] = { "away", "falls", "sits", "hops", "sucks", "burps", "flies", "shows" }; return N[(int32)D.State]; }

	/** The runaway chest: it runs, and digs itself in when nobody catches it. And nothing of it is left when the round ends under it. */
	void Chest(const std::string& Maps)
	{
		if (!FStage::LoadMap(Maps, TEXT("Coast"))) return;
		for (int32 How = 0; How < 4; ++How)
		{
			FRoundHere H = Open("Coast", 12, 5);
			if (!H.R || !H.S) return;
			H.Step(5.f);
			FRunawayChest& C = H.S->Chest;
			C.PutAhead(*H.R);
			H.Step(0.5f);
			Expect(C.State == FRunawayChest::EState::Sits, std::string("put ahead, it sits there like a chest: ") + ChestIs(C));
			FVector At;
			Expect(!ASurprises::Arrow(H.R, At), "no runaway arrow while it still sits like a chest");
			C.WakeNow(*H.R);
			H.Step(2.f);
			Expect(C.IsRunning(), std::string("woken, it runs: ") + ChestIs(C));
			Expect(FRunawayChest::bArrow && ASurprises::Arrow(H.R, At) && FVector::Dist(At, C.Where()) < 1.f && FCString::Strcmp(ASurprises::ArrowText(H.R), TEXT("Runs away")) == 0, "an arrow points to the chest while it runs");
			if (How == 0)
			{
				float Took = 2.f;
				while (C.State != FRunawayChest::EState::Away && Took < 60.f) { H.Step(0.5f); Took += 0.5f; }
				std::printf("        left alone it is gone after %.1f s\n", Took);
				Expect(C.State == FRunawayChest::EState::Away, std::string("left alone it digs itself in and is gone within a minute: ") + ChestIs(C));
			}
			if (How == 1) { C.CatchNow(*H.R); H.Step(1.f); Expect(!C.IsRunning(), std::string("caught, it stops running: ") + ChestIs(C)); }
			if (How == 2) { H.R->Lose(false); H.Step(5.f); Expect(!C.IsRunning(), std::string("the round is lost: it stops running: ") + ChestIs(C)); H.R->Restart(); H.R->SkipTo(12); H.R->StartWave(); H.Step(3.f); Expect(C.State == FRunawayChest::EState::Away, std::string("and the next round has none: ") + ChestIs(C)); }
			if (How == 3) { H.R->Restart(); H.R->SkipTo(12); H.R->StartWave(); H.Step(3.f); Expect(C.State == FRunawayChest::EState::Away, std::string("started again in the middle: none is left: ") + ChestIs(C)); }
			Expect(!C.IsRunning() && !ASurprises::Arrow(H.R, At), "no arrow after it is caught, gone, or the round ends");
		}
	}

	/** His little ones: about as many as planned, two at once late and far apart, never twice in a row at the same spot, and one that is driven over brings the stars around it. */
	void LittleOnes(const std::string& Maps)
	{
		if (!FStage::LoadMap(Maps, TEXT("Coast"))) return;
		FRoundHere H = Open("Coast", 1, 5);
		if (!H.R || !H.S) return;
		H.R->bEndlessHealth = true;
		FLittleDustins& L = H.S->Little;
		std::vector<FVector> Places;
		int32 Together = 0;
		for (int32 Wave = 2; Wave <= 29; ++Wave)
		{
			H.R->SkipTo(Wave); H.R->StartWave(); H.R->SkipQueue();
			L.TakeAway();
			// Just the clock of the little ones. The wave itself would take a minute each.
			for (int32 i = 0; i < 200; ++i) L.Advance(*H.R, 0.1f);
			std::vector<FVector> Now;
			L.Each([&](const FLittleDustins::FOne& O) { Now.push_back(O.At); });
			Together += Now.size() >= 2;
			for (size_t a = 0; a < Now.size(); ++a)
			{
				Expect(FVector::Dist2D(Now[a], H.R->WaterTank ? H.R->WaterTank->GetActorLocation() : FVector::ZeroVector) > 3500., "one stands at the tank");
				Expect(H.R->Crowd()->Grid.Left(FVector2f(Now[a].X, Now[a].Y)) >= 0.f, "one stands where nobody gets to");
				for (size_t b = 0; b < a; ++b) Expect(FVector::Dist2D(Now[a], Now[b]) > 3500., "two wait only " + std::to_string(int(FVector::Dist2D(Now[a], Now[b]) / 100)) + " m apart");
				if (Places.size()) Expect(FVector::Dist2D(Now[a], Places.back()) > 1000., "one comes back to the spot of the last");
			}
			Places.insert(Places.end(), Now.begin(), Now.end());
		}
		const float Want = ASurprises::Num(TEXT("LittlePerRound"));
		Expect(Places.size() >= Want - 3 && Places.size() <= Want + 3, std::to_string(Places.size()) + " came, and " + std::to_string(int(Want)) + " are planned");
		Expect(Together >= 2, "two at once only " + std::to_string(Together) + " times");
		// Driven over: what lies within reach comes, what lies farther stays.
		L.TakeAway(); H.R->Drops.Reset();
		L.PutAhead(*H.R);
		for (int32 i = 0; i < 8; ++i) L.Advance(*H.R, 0.1f);
		FVector At = FVector::ZeroVector;
		L.Each([&](const FLittleDustins::FOne& O) { At = O.At; });
		H.R->Car()->SetActorLocation(At + FVector(0, 0, 80));
		L.Advance(*H.R, 0.02f);
		Expect(!L.Taken, "without a star around it stays");
		const float Reach = ASurprises::Num(TEXT("LittleMetres")) * 100.f;
		for (int32 i = 0; i < 300; ++i) H.R->DropXp(At + FVector(Reach * .9f * (i + 1) / 300.f, 0, 0), 2.f);
		H.R->DropXp(At + FVector(Reach * 1.3f, 0, 0), 50.f);
		const float Had = H.R->News.XpEarned;
		L.Advance(*H.R, 0.02f);
		Expect(L.Taken == 1 && L.Stars == 300, "it took " + std::to_string(L.Stars) + " stars");
		for (int32 i = 0; i < 90; ++i) H.R->MoveDrops(1.f / 30.f);
		Expect(H.R->Stars().Num() == 1 && FMath::Abs(H.R->News.XpEarned - Had - 600.f) < 1.f, std::to_string(H.R->Stars().Num()) + " stars are left, and " + std::to_string(int(H.R->News.XpEarned - Had)) + " XP came in");
		// And a saved round goes on with those that wait.
		L.PutAhead(*H.R); for (int32 i = 0; i < 8; ++i) L.Advance(*H.R, 0.1f);
		const TSharedRef<FJsonObject> Kept = MakeShared<FJsonObject>();
		int32 Waits = 0, Again = 0;
		H.R->Drops.Reset();
		L.Each([&](const FLittleDustins::FOne& O) { Waits += O.Left > 0.f; });
		L.Save(*Kept); L.TakeAway(); L.Load(*Kept);
		L.Each([&](const FLittleDustins::FOne&) { ++Again; });
		Expect(Waits > 0 && Again == Waits, std::to_string(Again) + " of " + std::to_string(Waits) + " are there after loading");
	}

	/** Dustin the vacuum: he waits, and leaves by himself. And he is gone when the round ends or starts again. */
	void Dustin(const std::string& Maps)
	{
		if (!FStage::LoadMap(Maps, TEXT("Coast"))) return;
		for (int32 How = 0; How < 4; ++How)
		{
			FRoundHere H = Open("Coast", 5, 5);
			if (!H.R || !H.S) return;
			H.Step(5.f);
			FDustin& D = H.S->Dustin;
			D.PutAhead(*H.R);
			H.Step(3.f);
			Expect(D.IsWaiting(), std::string("put ahead, he waits for the car: ") + DustinIs(D));
			if (How == 0)
			{
				float Took = 3.f;
				while (D.State != FDustin::EState::Away && Took < 120.f && H.R->GetPhase() == ERoundPhase::Fighting) { H.Step(0.5f); Took += 0.5f; }
				std::printf("        left alone he is gone after %.1f s%s\n", Took, H.R->GetPhase() != ERoundPhase::Fighting ? " (the round ended first)" : "");
				Expect(D.State == FDustin::EState::Away || H.R->GetPhase() != ERoundPhase::Fighting, std::string("left alone he leaves within two minutes: ") + DustinIs(D));
			}
			if (How == 1)
			{
				D.FetchNow(*H.R);
				float Took = 0.f;
				while (D.State != FDustin::EState::Away && Took < 30.f) { H.Step(0.5f); Took += 0.5f; }
				std::printf("        fetched he is done after %.1f s\n", Took);
				Expect(D.State == FDustin::EState::Away, std::string("fetched, he gives the stars and flies off within half a minute: ") + DustinIs(D));
			}
			if (How == 2) { H.R->Lose(false); H.Step(5.f); const int32 Stars = H.R->Stars().Num(); H.Step(5.f); Expect(!D.IsSucking() && H.R->Stars().Num() <= Stars, "the round is lost: he takes no more stars"); H.R->Restart(); H.R->SkipTo(5); H.R->StartWave(); H.Step(3.f); Expect(D.State == FDustin::EState::Away, std::string("and the next round begins without him: ") + DustinIs(D)); }
			if (How == 3) { H.R->Restart(); H.R->SkipTo(5); H.R->StartWave(); H.Step(3.f); Expect(D.State == FDustin::EState::Away, std::string("started again in the middle: he is gone: ") + DustinIs(D)); }
		}
	}

	/** The tank's hats count some things over a round. A new round starts them at zero. */
	void Hats(const std::string& Maps)
	{
		if (!FStage::LoadMap(Maps, TEXT("Coast"))) return;
		FRoundHere H = Open("Coast", 12, 5);
		if (!H.R || !H.S) return;
		H.Step(3.f);
		// The king can fall many waves before the end. Reloading his wave must neither lose nor multiply its credit.
		FTankHats::Add("RoundTheMoon", 4); FTankHats::Add("Floaters", 6); FTankHats::Best("Boss", 1);
		const TSharedRef<FJsonObject> Saved = MakeShared<FJsonObject>();
		H.S->Hats.Save(*Saved);
		H.S->Hats.Reset();
		H.S->Hats.Load(*Saved);
		FTankHats::Add("Floaters", 2);
		H.S->Hats.Load(*Saved);
		Expect(FTankHats::More.FindRef("RoundTheMoon") == 4 && FTankHats::More.FindRef("Floaters") == 6 && FTankHats::More.FindRef("Boss") == 1, "two loads must restore the same moon hat progress");
		FTankHats::Bumped = 7; FTankHats::Queued = 9;
		H.S->Hats.Bounce();
		H.Step(2.f);
		H.R->Restart();
		H.Step(0.1f); // the surprises notice the new round in its first step
		Expect(FTankHats::More.IsEmpty(), "a new round cannot inherit the moon hats counts");
		Expect(!FTankHats::Bumped && !FTankHats::Queued, "a new round counts tumbleweeds and queuers from zero");
		H.R->SkipTo(12); H.R->StartWave(); H.Step(2.f);
		H.R->Lose(false);
		H.Step(5.f);
		Expect(H.R->IsOver(), "the tank's hat falls with the tank and nothing breaks");
	}
}

namespace
{
	/** A round that is started again in the middle of a surprise gets nothing of what the surprise still owed. And the gulls really carry stars off. */
	void NextRound(const std::string& Maps)
	{
		struct FTry { ESmall Which; const TCHAR* Map; const char* Name; };
		for (const FTry& T : { FTry{ ESmall::Gulls, TEXT("Coast"), "Gull Heist" }, FTry{ ESmall::Burps, TEXT("Dam"), "Plughole burps" } })
		{
			if (!FStage::LoadMap(Maps, T.Map)) { std::printf("        (no map %s here)\n", Str(T.Map).c_str()); continue; }
			// The burps' chest is in the air from about 5 to 9 seconds, and the gulls have their first stars after 4.
			for (const float After : { 6.f, 8.f })
			{
				FRoundHere H = Open(T.Map, 9, 3);
				if (!H.R || !H.S) return;
				H.Step(15.f);
				Begin(H, T.Which);
				Expect(H.Runs(), std::string(T.Name) + ": it starts");
				if (!H.Runs()) continue;
				const int32 Lay = H.R->Stars().Num();
				H.Step(After);
				if (T.Which == ESmall::Gulls)
				{
					Expect(H.Runs(), "Gull Heist: it is over after " + std::to_string(int32(After)) + " seconds, before the nest could be rammed");
					Expect(H.R->Stars().Num() < Lay, "Gull Heist: after " + std::to_string(int32(After)) + " seconds the gulls have taken none of " + std::to_string(Lay) + " stars");
				}
				H.R->Restart();
				const int32 Xp = H.R->Xp;
				H.Step(1.f);
				const std::string When = std::string(T.Name) + ", started again after " + std::to_string(int32(After)) + " seconds: ";
				Expect(H.R->Xp == Xp, When + std::to_string(H.R->Xp - Xp) + " XP of the old round came into the new one");
				Expect(!H.R->Stars().Num(), When + std::to_string(H.R->Stars().Num()) + " stars of the old round lie in the new one");
				Expect(!H.R->Loot()->Boxes.Num(), When + std::to_string(H.R->Loot()->Boxes.Num()) + " chest of the old round lies in the new one");
			}
		}
	}

	/** Somebody who can't dive finds out on the way that there is no lake, and walks on. */
	void MirageLetsGo(const std::string& Maps)
	{
		if (!FStage::LoadMap(Maps, TEXT("Redwater"))) { std::puts("        (no map Redwater here)"); return; }
		FRoundHere H = Open("Redwater", 9, 3);
		if (!H.R || !H.S) return;
		H.Step(1.f);
		ACrowd& C = *H.R->Surfers;
		C.Clear(); H.R->SkipQueue(); H.R->WaveSize = 8;
		// On the road beside the lake: twins, who have no dive of their own, and plain surfers, who do.
		const FVector2f Lake(-18600.f, 10400.f);
		int32 Road = 0; float Along = 0.f, Best = 1e9f;
		for (int32 r = 0; r < H.R->Map().Roads.Num(); ++r) { const FRoad& R = H.R->Map().Roads[r]; const float A = R.Closest(Lake); const float D = FVector2f::Distance(R.At(A, 0.f), Lake); if (D < Best) { Best = D; Road = r; Along = A; } }
		const int32 Twin = C.Spawn("Twins", Road, Along - 6.f, 0.f, 50.f, 0.f).Id;
		for (int32 i = 0; i < 5; ++i) C.Spawn("Surfer", Road, Along - 4.f + i * 1.5f, 0.f, 50.f, 0.f);
		H.Step(0.5f);
		const FSurfer* T = C.Find(Twin);
		Expect(T && !C.Has(*T, SmallCrowd::Dive), "Mirage: the twins can dive here, so this test checks nothing");
		H.S->Small.StartNow(*H.R, ESmall::Mirage);
		Expect(H.Runs(), "Mirage: it starts");
		if (!H.Runs() || !T) return;
		bool bDived = false;
		for (int32 i = 0; i < 30; ++i) { H.Step(0.1f); for (const FSurfer& S : C.Surfers) bDived |= !S.bDead && S.Id != Twin && S.Mood == ESurferMood::Held; }
		Expect(bDived, "Mirage: nobody dives into the lake");
		T = C.Find(Twin);
		if (!T) return;
		const float Was = T->Along;
		Expect(T->FooledRest <= C.Clock(), "Mirage: twins who never fell for it are " + std::to_string(int32(T->FooledRest - C.Clock())) + " seconds safe from the next decoy");
		H.Step(6.f);
		T = C.Find(Twin);
		if (!T) return;
		Expect(ACrowd::IsWalking(*T) && T->Along > Was + 5.f, "Mirage: twins who can't dive stand at the lake and never walk on (" + std::to_string(int32(T->Along - Was)) + " m in six seconds)");
	}

	/** A lunch break that is cut short ends its own stop, and not a longer one that a tower put on somebody meanwhile. */
	void LunchKeepsLongerStop(const std::string&)
	{
		FRoundHere H = Open("Coast", 9, 3);
		if (!H.R || !H.S) return;
		H.Step(30.f); // the first ones ride in and are on their feet by then
		Begin(H, ESmall::Lunch);
		Expect(H.Runs(), "Lunch Break: it starts");
		if (!H.Runs()) return;
		H.Step(4.f);
		ACrowd& C = *H.R->Surfers;
		const double Now = C.Clock();
		int32 Held = 0, Sat = 0;
		for (FSurfer& S : C.Surfers)
		{
			if (S.bDead || Now >= S.StopUntil || (S.Clip != SmallCrowd::Sit && S.Clip != SmallCrowd::Chew && S.Clip != SmallCrowd::ChewFast)) continue;
			++Sat;
			if (!Held) { C.Stop(S, 20.f, false, INDEX_NONE, true); Held = S.Id; }
		}
		Expect(Sat > 3 && Held, "Lunch Break: only " + std::to_string(Sat) + " sit and eat after four seconds, so this test checks nothing");
		if (!Held) return;
		// The wave ends, and the lunch with it.
		H.S->Small.WaveOver(*H.R);
		Expect(!H.Runs(), "Lunch Break: it doesn't end with its wave");
		// Others stand for their own reasons, such as those who came in on a breaking wave and wait at the tank.
		int32 Still = 0; std::string Who;
		for (const FSurfer& S : C.Surfers) if (!S.bDead && S.Id != Held && S.StopUntil > Now + 0.5 && (S.StopClip == SmallCrowd::Sit || S.StopClip == SmallCrowd::Chew || S.StopClip == SmallCrowd::ChewFast)) { ++Still; Who += " [clip " + std::to_string(int32(S.StopClip)) + ", mood " + std::to_string(int32(S.Mood)) + ", " + std::to_string(S.StopUntil - Now) + " s]"; }
		Expect(!Still, "Lunch Break: " + std::to_string(Still) + " still sit after it was cut short:" + Who);
		const FSurfer* S = C.Find(Held);
		Expect(S && S->StopUntil > Now + 19., "Lunch Break: cut short, it took a stop of 20 seconds off somebody (" + std::to_string(S ? S->StopUntil - Now : 0.) + " seconds are left)");
	}

	/** The safety inspection's queue goes back along the road from its sign. Close to the start of the road it is shorter, and nobody stands inside somebody else. */
	void Queue(const std::string& Maps)
	{
		if (!FStage::LoadMap(Maps, TEXT("Dam"))) { std::puts("        (no map Dam here)"); return; }
		for (const float From : { 0.5f, 120.f })
		{
			FRoundHere H = Open("Dam", 9, 3);
			if (!H.R || !H.S) return;
			H.Step(15.f);
			// 34 surfers in the 19 metres from here on, and nobody else.
			H.R->Crowd()->Clear(); H.R->SkipQueue();
			for (int32 i = 0; i < 34; ++i) H.R->Crowd()->Spawn("Surfer", 0, From + i * 0.55f, (i % 3 - 1) * 60.f, 50.f, 0.f);
			H.R->WaveSize = 34;
			H.Step(0.1f);
			const FString Said = H.S->Small.StartNow(*H.R, ESmall::Inspection);
			Expect(H.Runs(), "the inspection starts with 34 surfers " + std::to_string(int32(From)) + " m along the road: " + Str(Said));
			if (!H.Runs()) continue;
			H.Step(8.f);
			TArray<const FSurfer*> In;
			for (const FSurfer& S : H.R->Crowd()->Surfers) if (!S.bDead && S.Mood == ESurferMood::Held) In.Add(&S);
			int32 Close = 0;
			for (int32 a = 0; a < In.Num(); ++a) for (int32 b = a + 1; b < In.Num(); ++b) Close += FVector::Dist2D(In[a]->Pos, In[b]->Pos) < 30.;
			std::printf("        from %3.0f m along the road %d queue\n", From, In.Num());
			Expect(In.Num() >= 15, "only " + std::to_string(In.Num()) + " queue " + std::to_string(int32(From)) + " m along the road, so this checks little");
			Expect(!Close, std::to_string(Close) + " pairs of the " + std::to_string(In.Num()) + " in the queue stand inside each other, " + std::to_string(int32(From)) + " m along the road");
		}
	}
}

int TestSurprises(const std::string& Repo, const std::string& Maps)
{
	FCommandLine::Set(FString(("-DataDir=" + Repo + "/data").c_str()));
	FStage::Wake(Repo);
	FGameData::Reload();
	if (Maps.empty()) { std::puts("  (no maps here, so nothing was tried)"); return 0; }
	int32 Bad = 0;
	// The clock that starts them by itself is off, so only the one that is asked for runs.
	FSmallSurprises::bOn = false;
	for (int32 i = 0; i < (int32)ESmall::Num; ++i)
	{
		Failed.clear();
		One(ESmall(i), Maps);
		FSmallSurprises Names;
		std::printf("  %s  %s\n", Failed.empty() ? "PASS" : "FAIL", Str(Names.Title(ESmall(i))).c_str());
		for (const std::string& F : Failed) std::printf("        - %s\n", F.c_str());
		Bad += !Failed.empty();
	}
	struct FCase { const char* Name; void (*Run)(const std::string&); };
	for (const FCase& C : { FCase{ "Runaway chest", &Chest }, FCase{ "Dustin the vacuum", &Dustin }, FCase{ "The little Dustins", &LittleOnes }, FCase{ "Tank hats", &Hats }, FCase{ "Nothing of a surprise for the next round", &NextRound }, FCase{ "The inspection's queue", &Queue }, FCase{ "The mirage lets go of who can't dive", &MirageLetsGo }, FCase{ "A lunch cut short keeps a longer stop", &LunchKeepsLongerStop } })
	{
		Failed.clear();
		C.Run(Maps);
		std::printf("  %s  %s\n", Failed.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failed) std::printf("        - %s\n", F.c_str());
		Bad += !Failed.empty();
	}
	FSmallSurprises::bOn = true;
	std::printf("\nSurprise tests: %d passed, %d failed\n", int32(ESmall::Num) + 7 - Bad, Bad);
	return Bad ? 1 : 0;
}
