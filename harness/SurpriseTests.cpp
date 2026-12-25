// Every small surprise once on its own map: does it start, does it end by itself, and is everything put back when the wave is
// skipped, the round is lost or the player starts again in the middle of it. "Put back" is what a player would see: nobody
// still holds a sandwich or has his head in the sand, nobody is held or lured, and everybody who is left walks on.
// Run with: python3 harness/harness.py surprises
#include "Stage.h"
#include "Arsenal.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "Misc/CommandLine.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SmallSurprises.h"
#include "Surprises.h"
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
			L.Lured += S.Lure != 0;
			L.Held += S.Mood == ESurferMood::Held;
			L.Stopped += S.StopUntil > Now + 1.0;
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
		Expect(!L.Lured, When + ": " + std::to_string(L.Lured) + " are still lured");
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
			while (H.Runs() && Took < 90.f && H.R->GetPhase() == ERoundPhase::Fighting) { H.Step(0.5f); Took += 0.5f; }
			std::printf("        %-22s %-8s ran %.1f s%s\n", Title.c_str(), Str(Map.ToString()).c_str(), Took, H.S->Small.bStandIn[(int32)Which] ? ", in plain shapes" : "");
			Expect(!H.Runs() || H.R->GetPhase() != ERoundPhase::Fighting, "it ends by itself within 90 seconds");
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
			C.WakeNow(*H.R);
			H.Step(2.f);
			Expect(C.IsRunning(), std::string("woken, it runs: ") + ChestIs(C));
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
			FVector At;
			if (How) Expect(!C.IsRunning() || !ASurprises::Arrow(H.R, At), "no arrow to a chest that doesn't run");
		}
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
		FTankHats::Bumped = 7; FTankHats::Queued = 9;
		H.S->Hats.Bounce();
		H.Step(2.f);
		H.R->Restart();
		H.Step(0.1f); // the surprises notice the new round in its first step
		Expect(!FTankHats::Bumped && !FTankHats::Queued, "a new round counts tumbleweeds and queuers from zero");
		H.R->SkipTo(12); H.R->StartWave(); H.Step(2.f);
		H.R->Lose(false);
		H.Step(5.f);
		Expect(H.R->IsOver(), "the tank's hat falls with the tank and nothing breaks");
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
	for (const FCase& C : { FCase{ "Runaway chest", &Chest }, FCase{ "Dustin the vacuum", &Dustin }, FCase{ "Tank hats", &Hats } })
	{
		Failed.clear();
		C.Run(Maps);
		std::printf("  %s  %s\n", Failed.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failed) std::printf("        - %s\n", F.c_str());
		Bad += !Failed.empty();
	}
	FSmallSurprises::bOn = true;
	std::printf("\nSurprise tests: %d passed, %d failed\n", int32(ESmall::Num) + 3 - Bad, Bad);
	return Bad ? 1 : 0;
}
