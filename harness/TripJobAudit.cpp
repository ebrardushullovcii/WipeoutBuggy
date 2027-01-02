// Road Trip Job 10 audit & prover: measures all 20 jobs, 5 exit perks, 4 sight prizes, and 11 land events in whole trips,
// and proves every existing & proposed job is doable by real driving across multiple seeds.
// Usage:
//   play jobaudit <repo> <bot> <seeds> <seconds>   (env TRIP_ROUTE, TRIP_LEVEL, TRIP_SHOP, HARNESS_AT_ONCE)
//   play jobprove <repo> [seeds_per_job=6]         (drives all rows of data/trip_jobs.csv on their own lands)
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EndlessLand.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripBot.h"
#include "TripGround.h"
#include "TripScenery.h"
#include "TripSettings.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <string>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

namespace
{
	std::string Esc(const std::string& S)
	{
		std::string Out;
		Out.reserve(S.size() + 4);
		for (char C : S)
		{
			if (C == '"' || C == '\\') Out += '\\';
			if (C >= 32) Out += C;
		}
		return Out;
	}

	std::string FStr(const FName& N) { return ToUtf8(*N.ToString()); }
	std::string FStr(const FString& S) { return ToUtf8(*S); }

	struct FJobRec
	{
		std::string Name, Kind, Land, Prize, Outcome;
		bool bBig = false;
		float StartedAt = 0.f, Duration = 0.f, Did = 0.f, Need = 0.f, Full = 0.f;
		float XpGain = 0.f, XpNeed = 0.f, HpGain = 0.f, MoneyGain = 0.f;
		int ChestsGain = 0, GoldGain = 0;
	};

	struct FExitRec
	{
		std::string FromLand, PickedLand, Perk, OtherLand, OtherPerk;
		bool bHurt = false, bTaken = false;
		float At = 0.f, OpenFor = 0.f;
		float XpGain = 0.f, XpNeed = 0.f, HpGain = 0.f, MoneyGain = 0.f;
		int ChestsGain = 0, GoldGain = 0;
	};

	struct FSightRec
	{
		std::string Name, Land, Prize;
		bool bNeedsFix = false, bCompleted = false;
		float At = 0.f, Held = 0.f, HpHealed = 0.f;
	};

	struct FShowRec
	{
		std::string Name, Land;
		float At = 0.f;
		int SurferHits = 0;
		float CarDamage = 0.f;
		bool bCarOver = false, bCarHit = false;
	};

	int RunOneAudit(const std::string& Repo, const std::string& Who, int Seed, double Seconds)
	{
		FHarnessFiles::Saved = "/tmp/jobaudit/" + std::to_string(getpid()) + "/";
		FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
		FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s/data"), *FString(Repo.c_str())));
		if (std::getenv("TRIP_SHOP")) FTripBook::Get().BuyAll();
		if (std::getenv("TRIP_ROUTE"))
			for (const TCHAR* L : { TEXT("Coast"), TEXT("Moon"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski") })
				FTripBook::Get().Totals.FindOrAdd(FName(*(FString(TEXT("Land@")) + L))) += 1.f;
		if (std::getenv("TRIP_CAR")) TripSettings::bChallenges = false;
		for (const auto& [Kind, Env] : { std::pair{ "Level", "TRIP_LEVEL" }, { "Route", "TRIP_ROUTE" }, { "Car", "TRIP_CAR" } })
			if (const char* Is = std::getenv(Env))
				if (!FTripBook::Get().Pick(FName(Kind), FName(Is))) { std::printf("No %s called %s\n", Kind, Is); return 1; }

		UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed);
		ARoadTrip* T = ARoadTrip::In(W);
		if (!T) return 1;
		FTripBot Bot; Bot.Who = FName(FString(Who.c_str())); Bot.Dice.Initialize(Seed);

		const auto LandNow = [&]() -> std::string {
			const auto& Zs = T->Land->AllZones();
			return Zs.IsValidIndex(T->ZoneIndex) ? FStr(Zs[T->ZoneIndex].Name) : std::string("Unknown");
		};
		const auto ChestCounts = [&](int& Reg, int& Gold) {
			Reg = Gold = 0;
			for (const FChest& C : T->Chests->Boxes) if (!C.bLeaving) ++(C.bGold ? Gold : Reg);
		};
		const auto MoneyNow = [&]() -> float { return T->Meta.Counts().FindRef("Money"); };

		std::vector<FJobRec> JobRecs;
		std::vector<FExitRec> ExitRecs;
		std::vector<FSightRec> SightRecs;
		std::vector<FShowRec> ShowRecs;
		std::map<std::string, int> LandTicks;
		double CrowdedTime = 0.0, NormalTime = 0.0;
		float CrowdedXp = 0.f, NormalXp = 0.f;
		int CrowdedKills = 0, NormalKills = 0;

		// Job tracking state
		bool bWasOffered = false, bWasRunning = false;
		std::string CurJobName, CurJobKind, CurJobLand, CurJobPrize;
		float JobStartTime = 0.f, JobNeed = 0.f, JobFull = 0.f;
		int DoneWas = 0, FailedWas = 0;
		float LastDid = 0.f;
		bool bCurBig = false;
		// Track coin pickup window after a Money job or exit
		struct FMoneyWindow { bool bIsJob; size_t Idx; float Until; float BaseMoney; };
		std::vector<FMoneyWindow> MoneyWins;

		// Exit tracking state
		bool bExitsOpen = false;
		FExitRec PendingExit;
		bool bPendingReward = false;
		size_t PendingRewardIdx = 0;
		float PreRewardXp = 0.f, PreRewardHp = 0.f, PreRewardMoney = 0.f;
		int PreRewardReg = 0, PreRewardGold = 0;

		// Sight tracking state
		FIntPoint CurSightPatch(MAX_int32, MAX_int32);
		bool bInSightYard = false;
		FSightRec CurSight;
		int DoneStopsWas = 0;
		std::map<std::string, int> SightSeenNear;
		std::set<std::string> SightSeenPatchKeys;

		// Show tracking state
		bool bShowActive = false;
		FShowRec CurShow;
		int ShowHitsBase = 0;
		float ShowCarDmgBase = 0.f;
		FString LastNoticeSeen;

		float PrevXpEarned = T->News.XpEarned;
		int PrevKills = T->News.Kills;

		while (T->News.RoundSeconds < Seconds && !T->IsOver() && W->RealTimeSeconds < Seconds * 4)
		{
			const float Dt = 1.f / 60.f;
			const float Before = T->News.RoundSeconds;
			const float PreXp = T->News.XpEarned;
			const float PreHp = T->Health;
			const float PreMoney = MoneyNow();
			int PreReg = 0, PreGold = 0; ChestCounts(PreReg, PreGold);
			const bool bPreBetween = T->Journey.IsBetween();
			const float PreStopHeld = T->StopHeld;
			const bool bPreNeedsFix = T->bNeedsFix;

			Bot.Drive(*T, Dt);
			W->Step(Dt);

			const float Now = T->News.RoundSeconds;
			const float D = Now - Before;

			// Track exit reward firing right as Between finishes
			if (bPendingReward && bPreBetween && !T->Journey.IsBetween())
			{
				bPendingReward = false;
				int PostReg = 0, PostGold = 0; ChestCounts(PostReg, PostGold);
				FExitRec& ER = ExitRecs[PendingRewardIdx];
				ER.XpGain = T->News.XpEarned - PreXp;
				ER.XpNeed = float(T->Need());
				ER.HpGain = FMath::Max(0.f, T->Health - PreHp);
				ER.ChestsGain = FMath::Max(0, PostReg - PreReg);
				ER.GoldGain = FMath::Max(0, PostGold - PreGold);
				if (ER.Perk == "Money") MoneyWins.push_back({ false, PendingRewardIdx, Now + 8.f, PreMoney });
			}

			if (D <= 0.f) continue;

			// Land occupancy & Crowded stretch tracking
			LandTicks[LandNow()] += 1;
			const float DXp = T->News.XpEarned - PrevXpEarned;
			const int DKills = T->News.Kills - PrevKills;
			PrevXpEarned = T->News.XpEarned; PrevKills = T->News.Kills;
			if (T->Journey.bCrowded) { CrowdedTime += D; CrowdedXp += DXp; CrowdedKills += DKills; }
			else { NormalTime += D; NormalXp += DXp; NormalKills += DKills; }

			// Money burst collection windows (8 s after reward burst)
			for (int i = int(MoneyWins.size()) - 1; i >= 0; --i)
			{
				if (Now >= MoneyWins[i].Until)
				{
					const float Gained = MoneyNow() - MoneyWins[i].BaseMoney;
					if (MoneyWins[i].bIsJob) JobRecs[MoneyWins[i].Idx].MoneyGain = Gained;
					else ExitRecs[MoneyWins[i].Idx].MoneyGain = Gained;
					MoneyWins.erase(MoneyWins.begin() + i);
				}
			}

			// ---- 1. JOBS ----
			const bool bOff = T->Jobs.IsOffered();
			const bool bRun = T->Jobs.IsRunning();
			const FTripJobInfo* JI = T->Jobs.Info();
			static const char* KindNames[] = { "Deliver", "Collect", "Rings", "Ram", "Clean", "Drift", "Follow", "Air" };

			if (bOff && !bWasOffered && JI)
			{
				CurJobName = FStr(JI->Name);
				CurJobKind = KindNames[int(JI->Kind)];
				CurJobLand = LandNow();
				CurJobPrize = FStr(JI->Prize);
				JobStartTime = Now;
			}
			else if (bWasOffered && !bOff && !bRun)
			{
				// Offer expired or cleared on LeaveLand without starting
				FJobRec R;
				R.Name = CurJobName; R.Kind = CurJobKind; R.Land = CurJobLand; R.Prize = CurJobPrize;
				R.Outcome = "ignored"; R.StartedAt = JobStartTime; R.Duration = Now - JobStartTime;
				JobRecs.push_back(R);
			}

			if (bRun && !bWasRunning && JI)
			{
				CurJobName = FStr(JI->Name);
				CurJobKind = KindNames[int(JI->Kind)];
				CurJobLand = LandNow();
				CurJobPrize = FStr(JI->Prize);
				JobStartTime = Now;
				JobNeed = T->Jobs.Need;
				JobFull = T->Jobs.Full;
				bCurBig = T->Jobs.NextIsBig();
				LastDid = 0.f;
			}
			if (bRun) LastDid = T->Jobs.Did;

			if (bWasRunning && !bRun)
			{
				FJobRec R;
				R.Name = CurJobName; R.Kind = CurJobKind; R.Land = CurJobLand; R.Prize = CurJobPrize;
				R.bBig = bCurBig; R.StartedAt = JobStartTime; R.Duration = Now - JobStartTime;
				R.Need = JobNeed; R.Full = JobFull;
				if (T->Jobs.Done > DoneWas)
				{
					R.Outcome = "done"; R.Did = JobNeed;
					int PostReg = 0, PostGold = 0; ChestCounts(PostReg, PostGold);
					R.XpGain = T->News.XpEarned - PreXp;
					R.XpNeed = float(T->Need());
					R.HpGain = FMath::Max(0.f, T->Health - PreHp);
					R.ChestsGain = FMath::Max(0, PostReg - PreReg);
					R.GoldGain = FMath::Max(0, PostGold - PreGold);
					const size_t Idx = JobRecs.size();
					JobRecs.push_back(R);
					if (R.Prize == "Money") MoneyWins.push_back({ true, Idx, Now + 8.f, PreMoney });
				}
				else if (T->Jobs.Failed > FailedWas)
				{
					R.Outcome = "failed"; R.Did = LastDid;
					JobRecs.push_back(R);
				}
				else
				{
					R.Outcome = "left_land"; R.Did = LastDid;
					JobRecs.push_back(R);
				}
				DoneWas = T->Jobs.Done;
				FailedWas = T->Jobs.Failed;
			}
			bWasOffered = bOff;
			bWasRunning = bRun;

			// ---- 2. EXITS ----
			const bool bOpen = T->Journey.IsOpen();
			const auto& Zs = T->Land->AllZones();
			static const char* PerkNames[] = { "Chest", "Repair", "Stars", "Money", "Crowded" };
			if (bOpen && !bExitsOpen && T->Journey.Exits.Num() >= 2)
			{
				PendingExit = FExitRec{};
				PendingExit.FromLand = LandNow();
				PendingExit.PickedLand = FStr(Zs[T->Journey.Exits[0].Zone].Name);
				PendingExit.Perk = PerkNames[int(T->Journey.Exits[0].Perk)];
				PendingExit.OtherLand = FStr(Zs[T->Journey.Exits[1].Zone].Name);
				PendingExit.OtherPerk = PerkNames[int(T->Journey.Exits[1].Perk)];
				PendingExit.bHurt = T->Health < T->MaxHealth * .5f;
				PendingExit.At = Now;
				PendingExit.bTaken = false;
			}
			if (bOpen) PendingExit.OpenFor = T->Journey.OpenFor;
			if (bExitsOpen && !bOpen)
			{
				if (T->Journey.IsBetween())
				{
					PendingExit.bTaken = true;
					const FTripExit& G = T->Journey.Going();
					const std::string Picked = FStr(Zs[G.Zone].Name);
					const std::string PickedPerk = PerkNames[int(G.Perk)];
					if (Picked != PendingExit.PickedLand || PickedPerk != PendingExit.Perk)
					{
						std::swap(PendingExit.PickedLand, PendingExit.OtherLand);
						std::swap(PendingExit.Perk, PendingExit.OtherPerk);
					}
					PendingRewardIdx = ExitRecs.size();
					ExitRecs.push_back(PendingExit);
					bPendingReward = true;
					PreRewardXp = T->News.XpEarned;
					PreRewardHp = T->Health;
					PreRewardMoney = MoneyNow();
					ChestCounts(PreRewardReg, PreRewardGold);
				}
				else
				{
					// Exits closed without being taken (boss came)
					ExitRecs.push_back(PendingExit);
				}
			}
			bExitsOpen = bOpen;

			// ---- 3. SIGHTS ----
			{
				FIntPoint SP; FLandThing ST;
				if (T->Ground && T->Ground->NearestSight(T->Car()->GetActorLocation(), SP, ST))
				{
					const FLandModel& M = T->Ground->Scenery().Models()[ST.Model];
					const float Dist = float(FVector::Dist2D(ST.At, T->Car()->GetActorLocation()));
					const float Yard = T->Ground->Scenery().YardOf(M);
					if (Dist < 35000.f)
					{
						const std::string Key = LandNow() + ":" + std::to_string(T->Moves) + ":" + std::to_string(SP.X) + "," + std::to_string(SP.Y);
						if (SightSeenPatchKeys.insert(Key).second) SightSeenNear[FStr(M.Prize)] += 1;
					}
					if (!T->DoneStops.Contains(SP) && Dist <= Yard)
					{
						if (!bInSightYard || CurSightPatch != SP)
						{
							if (bInSightYard) SightRecs.push_back(CurSight);
							bInSightYard = true; CurSightPatch = SP;
							CurSight = FSightRec{};
							CurSight.Name = FStr(M.Name); CurSight.Land = LandNow(); CurSight.Prize = FStr(M.Prize);
							CurSight.bNeedsFix = T->bNeedsFix; CurSight.At = Now;
						}
						CurSight.Held = FMath::Max(CurSight.Held, T->StopHeld);
						if (bPreNeedsFix && T->Health > PreHp) CurSight.HpHealed += T->Health - PreHp;
					}
					else if (T->DoneStops.Num() > DoneStopsWas)
					{
						if (!bInSightYard)
						{
							CurSight = FSightRec{};
							CurSight.Name = FStr(M.Name); CurSight.Land = LandNow(); CurSight.Prize = FStr(M.Prize);
							CurSight.bNeedsFix = bPreNeedsFix; CurSight.At = Now;
						}
						CurSight.bCompleted = true;
						CurSight.Held = TripSettings::Hold;
						if (T->Health > PreHp) CurSight.HpHealed += T->Health - PreHp;
						SightRecs.push_back(CurSight);
						bInSightYard = false;
					}
					else if (bInSightYard && T->StopHeld <= 0.f && PreStopHeld > 0.f)
					{
						SightRecs.push_back(CurSight);
						bInSightYard = false;
					}
				}
				DoneStopsWas = T->DoneStops.Num();
			}

			// ---- 4. LAND EVENTS (TripShows) ----
			const bool bShowNow = T->Shows.IsOn();
			if (bShowNow && !bShowActive)
			{
				const FTripShow& S = T->Shows.Lines[T->Shows.Live[0].Line];
				CurShow = FShowRec{};
				CurShow.Name = FStr(S.Name);
				CurShow.Land = FStr(S.Land);
				CurShow.At = Now;
				ShowHitsBase = T->Shows.Hits;
				ShowCarDmgBase = T->Enemies().Hurts.FindRef(S.Name);
				bShowActive = true;
			}
			if (bShowActive)
			{
				if (T->Notice != LastNoticeSeen)
				{
					LastNoticeSeen = T->Notice;
					if (T->Notice.Contains(TEXT("Right over it")) || T->Notice.Contains(TEXT("Up the ice ramp")))
						CurShow.bCarOver = true;
				}
				if (!bShowNow)
				{
					CurShow.SurferHits = T->Shows.Hits - ShowHitsBase;
					CurShow.CarDamage = T->Enemies().Hurts.FindRef(FName(CurShow.Name.c_str())) - ShowCarDmgBase;
					CurShow.bCarHit = CurShow.CarDamage > 0.1f;
					ShowRecs.push_back(CurShow);
					bShowActive = false;
				}
			}
		}

		// Flush any open money windows / in-progress records
		for (const auto& MW : MoneyWins)
		{
			const float Gained = MoneyNow() - MW.BaseMoney;
			if (MW.bIsJob) JobRecs[MW.Idx].MoneyGain = Gained;
			else ExitRecs[MW.Idx].MoneyGain = Gained;
		}
		if (bShowActive)
		{
			CurShow.SurferHits = T->Shows.Hits - ShowHitsBase;
			CurShow.CarDamage = T->Enemies().Hurts.FindRef(FName(CurShow.Name.c_str())) - ShowCarDmgBase;
			CurShow.bCarHit = CurShow.CarDamage > 0.1f;
			ShowRecs.push_back(CurShow);
		}
		if (bInSightYard) SightRecs.push_back(CurSight);

		// Print one compact JSON line
		std::printf("{\"route\":\"%s\",\"driver\":\"%s\",\"seed\":%d,\"seconds\":%.1f,\"won\":%s,\"wrecked\":%s,\"level\":%d,\"money\":%.1f,\"crowdedSec\":%.1f,\"crowdedXp\":%.1f,\"normalSec\":%.1f,\"normalXp\":%.1f,\"sightsNear\":{",
			Esc(FStr(T->Journey.Route.Name)).c_str(), Esc(Who).c_str(), Seed, T->News.RoundSeconds,
			T->bWonTrip ? "true" : "false", T->IsOver() ? "true" : "false", T->Rank, MoneyNow(),
			CrowdedTime, CrowdedXp, NormalTime, NormalXp);
		bool bFirst = true;
		for (const auto& [K, V] : SightSeenNear) { std::printf("%s\"%s\":%d", bFirst ? "" : ",", Esc(K).c_str(), V); bFirst = false; }
		std::printf("},\"landSec\":{");
		bFirst = true;
		for (const auto& [K, V] : LandTicks) { std::printf("%s\"%s\":%.1f", bFirst ? "" : ",", Esc(K).c_str(), V / 60.0); bFirst = false; }
		std::printf("},\"jobs\":[");
		for (size_t i = 0; i < JobRecs.size(); ++i)
		{
			const auto& J = JobRecs[i];
			std::printf("%s{\"name\":\"%s\",\"kind\":\"%s\",\"land\":\"%s\",\"prize\":\"%s\",\"big\":%s,\"out\":\"%s\",\"t\":%.1f,\"dur\":%.1f,\"did\":%.2f,\"need\":%.2f,\"full\":%.1f,\"xp\":%.1f,\"xpNeed\":%.1f,\"hp\":%.1f,\"money\":%.1f,\"ch\":%d,\"gch\":%d}",
				i ? "," : "", Esc(J.Name).c_str(), Esc(J.Kind).c_str(), Esc(J.Land).c_str(), Esc(J.Prize).c_str(),
				J.bBig ? "true" : "false", Esc(J.Outcome).c_str(), J.StartedAt, J.Duration, J.Did, J.Need, J.Full,
				J.XpGain, J.XpNeed, J.HpGain, J.MoneyGain, J.ChestsGain, J.GoldGain);
		}
		std::printf("],\"exits\":[");
		for (size_t i = 0; i < ExitRecs.size(); ++i)
		{
			const auto& E = ExitRecs[i];
			std::printf("%s{\"from\":\"%s\",\"to\":\"%s\",\"perk\":\"%s\",\"other\":\"%s\",\"otherPerk\":\"%s\",\"hurt\":%s,\"taken\":%s,\"t\":%.1f,\"openFor\":%.1f,\"xp\":%.1f,\"xpNeed\":%.1f,\"hp\":%.1f,\"money\":%.1f,\"ch\":%d,\"gch\":%d}",
				i ? "," : "", Esc(E.FromLand).c_str(), Esc(E.PickedLand).c_str(), Esc(E.Perk).c_str(),
				Esc(E.OtherLand).c_str(), Esc(E.OtherPerk).c_str(), E.bHurt ? "true" : "false",
				E.bTaken ? "true" : "false", E.At, E.OpenFor, E.XpGain, E.XpNeed, E.HpGain, E.MoneyGain, E.ChestsGain, E.GoldGain);
		}
		std::printf("],\"sights\":[");
		for (size_t i = 0; i < SightRecs.size(); ++i)
		{
			const auto& S = SightRecs[i];
			std::printf("%s{\"name\":\"%s\",\"land\":\"%s\",\"prize\":\"%s\",\"fix\":%s,\"done\":%s,\"t\":%.1f,\"held\":%.2f,\"hp\":%.1f}",
				i ? "," : "", Esc(S.Name).c_str(), Esc(S.Land).c_str(), Esc(S.Prize).c_str(),
				S.bNeedsFix ? "true" : "false", S.bCompleted ? "true" : "false", S.At, S.Held, S.HpHealed);
		}
		std::printf("],\"shows\":[");
		for (size_t i = 0; i < ShowRecs.size(); ++i)
		{
			const auto& S = ShowRecs[i];
			std::printf("%s{\"name\":\"%s\",\"land\":\"%s\",\"t\":%.1f,\"hits\":%d,\"carDmg\":%.1f,\"over\":%s,\"carHit\":%s}",
				i ? "," : "", Esc(S.Name).c_str(), Esc(S.Land).c_str(), S.At, S.SurferHits, S.CarDamage,
				S.bCarOver ? "true" : "false", S.bCarHit ? "true" : "false");
		}
		std::printf("]}\n");
		std::fflush(stdout);
		return 0;
	}

	// Dedicated driver for proving whether any job (existing or proposed) is genuinely doable with real car physics.
	void DriveForJob(ARoadTrip& Trip, FTripBot& Bot, float Dt)
	{
		const FTripJobInfo* J = Trip.Jobs.Info();
		if (!J || !Trip.Jobs.IsRunning()) { Bot.Drive(Trip, Dt); return; }

		ABuggyPawn& Car = *Trip.Buggy;
		FBuggyInput& In = Car.AutoInput;
		Car.bAutoDrive = true;
		In = FBuggyInput();
		if (Trip.Loot()->IsPicking()) { Trip.Choose(0); return; }
		const FBuggyState& S = Car.GetState();
		const FVector At = Car.GetActorLocation();
		const float Pace = S.Velocity.Size2D() * .01f;
		const double Yaw = FMath::DegreesToRadians(Car.GetActorRotation().Yaw);

		const auto SteerTo = [&](const FVector& Target) -> float {
			const FVector2f To(float(Target.X - At.X), float(Target.Y - At.Y));
			const float Aim = std::atan2(To.Y, To.X);
			float Diff = Aim - float(Yaw);
			while (Diff > UE_PI) Diff -= UE_TWO_PI;
			while (Diff < -UE_PI) Diff += UE_TWO_PI;
			return Diff;
		};

		if (J->Kind == ETripTask::Clean)
		{
			// Evade crowd aggressively like a cautious player trying not to take a scratch.
			Bot.Who = "shy";
			Bot.Drive(Trip, Dt);
			return;
		}
		if (J->Kind == ETripTask::Ram)
		{
			// Aim straight for the nearest surfer cluster.
			Bot.Who = "ram";
			Bot.Drive(Trip, Dt);
			return;
		}
		if (J->Kind == ETripTask::Drift)
		{
			In.Throttle = 1.f;
			In.bBoost = Pace < 10.f && S.Boost > .1f;
			In.bDrift = Pace > 7.5f;
			In.Steer = 1.f;
			return;
		}
		if (J->Kind == ETripTask::Air)
		{
			// Actively seek nearby humps / slopes at full boost speed.
			TArray<TPair<FVector2D, int32>> Humps;
			Trip.Land->HumpsIn(FVector2D(At.X - 6000., At.Y - 6000.), 12000., Humps);
			FVector BestTarget = At + Car.GetActorForwardVector() * 4000.;
			double BestScore = -1e9;
			for (const auto& H : Humps)
			{
				const FVector2D D(H.Key.X - At.X, H.Key.Y - At.Y);
				const double Dist = D.Size();
				if (Dist < 500. || Dist > 10000.) continue;
				const float Ang = std::abs(SteerTo(FVector(H.Key.X, H.Key.Y, At.Z)));
				const double Score = -Dist * .001 - Ang * 2.5;
				if (Score > BestScore) { BestScore = Score; BestTarget = FVector(H.Key.X, H.Key.Y, At.Z); }
			}
			const float Diff = SteerTo(BestTarget);
			In.Throttle = 1.f;
			In.Steer = FMath::Clamp(Diff * 1.4f, -1.f, 1.f);
			In.bBoost = S.Boost > .05f;
			return;
		}
		if (J->Kind == ETripTask::Collect && Trip.Jobs.Places.Num() > 0)
		{
			// Always aim for the nearest remaining collectible instead of Places[0].
			int Best = 0; double BestD = 1e18;
			for (int i = 0; i < Trip.Jobs.Places.Num(); ++i)
			{
				const double D = FVector::DistSquared2D(At, Trip.Jobs.Places[i]);
				if (D < BestD) { BestD = D; Best = i; }
			}
			const float Diff = SteerTo(Trip.Jobs.Places[Best]);
			In.Steer = FMath::Clamp(Diff * 1.6f, -1.f, 1.f);
			In.Throttle = std::abs(Diff) > 1.1f && Pace > 7.f ? 0.f : 1.f;
			In.bBoost = std::abs(Diff) < .35f && S.Boost > .25f;
			return;
		}
		if (J->Kind == ETripTask::Follow && Trip.Jobs.Places.Num() > 0)
		{
			const float Dist = float(FVector::Dist2D(At, Trip.Jobs.Places[0])) * .01f;
			const float Diff = SteerTo(Trip.Jobs.Places[0]);
			In.Steer = FMath::Clamp(Diff * 1.6f, -1.f, 1.f);
			if (Dist < 9.f && Pace > 12.f) In.Throttle = .35f;
			else In.Throttle = std::abs(Diff) > 1.1f && Pace > 7.f ? 0.f : 1.f;
			In.bBoost = Dist > 18.f && std::abs(Diff) < .3f && S.Boost > .2f;
			return;
		}
		// Deliver & Rings: drive directly to Places[0] with corner lift-off.
		if (Trip.Jobs.Places.Num() > 0)
		{
			const float Diff = SteerTo(Trip.Jobs.Places[0]);
			In.Steer = FMath::Clamp(Diff * 1.7f, -1.f, 1.f);
			In.Throttle = std::abs(Diff) > .9f && Pace > 8.f ? 0.f : 1.f;
			In.bBoost = std::abs(Diff) < .3f && S.Boost > .2f;
			return;
		}
		Bot.Who = "worker";
		Bot.Drive(Trip, Dt);
	}
}

int AuditTripJobs(const std::string& Repo, const std::string& Who, int Seeds, double Seconds)
{
	int Live = 0;
	const int AtOnce = std::max(1, std::getenv("HARNESS_AT_ONCE") ? std::atoi(std::getenv("HARNESS_AT_ONCE")) : 4);
	std::fflush(stdout);
	for (int S = 1; S <= Seeds; ++S)
	{
		if (Live >= AtOnce) { wait(nullptr); --Live; }
		const pid_t P = fork();
		if (!P) _exit(RunOneAudit(Repo, Who, S, Seconds));
		if (P > 0) ++Live;
	}
	int Bad = 0, St = 0;
	while (wait(&St) > 0) Bad += St != 0;
	return Bad ? 1 : 0;
}

int ProveTripJobs(const std::string& Repo, int SeedsPerJob, const std::string& DataDir, int StartIdx)
{
	FHarnessFiles::Saved = "/tmp/jobprove/" + std::to_string(getpid()) + "/";
	FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank"));
	const std::string Dir = DataDir.empty() ? (Repo + "/data") : DataDir;
	FCommandLine::Set(FString::Printf(TEXT(" -DataDir=%s"), *FString(Dir.c_str())));
	const TArray<FTripJobInfo>& All = FTripJobs::All();
	static const char* KindNames[] = { "Deliver", "Collect", "Rings", "Ram", "Clean", "Drift", "Follow", "Air" };

	int Failed = 0;
	for (int32 JIdx = std::max(0, StartIdx); JIdx < All.Num(); ++JIdx)
	{
		const FTripJobInfo& Info = All[JIdx];
		int Wins = 0;
		double SumDur = 0.0, SumRatio = 0.0;
		std::map<std::string, std::pair<int, int>> PerLand;
		for (int S = 1; S <= SeedsPerJob; ++S)
		{
			const int Seed = 100 + JIdx * 17 + S;
			UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed);
			ARoadTrip* T = ARoadTrip::In(W);
			if (!T) return 1;
			T->Meta.Decide = [](const TArray<FTripCard>&) { return 0; };
			// Visit one of the job's allowed lands (rotating across seeds so all allowed lands are tested).
			const TArray<FLandZone>& Zs = T->Land->AllZones();
			std::string TestedLand;
			if (Info.Lands.Num() > 0)
			{
				const FName WantLand = Info.Lands[(S - 1) % Info.Lands.Num()];
				TestedLand = FStr(WantLand);
				const int32 ZIdx = Zs.IndexOfByPredicate([WantLand](const FLandZone& Z) { return Z.Name == WantLand; });
				if (ZIdx >= 0 && ZIdx != T->ZoneIndex) T->Visit(ZIdx);
			}
			else
			{
				const int32 ZIdx = (S - 1) % Zs.Num();
				TestedLand = FStr(Zs[ZIdx].Name);
				if (ZIdx != T->ZoneIndex) T->Visit(ZIdx);
			}
			// Warm up 12 seconds so crowd is active and car is rolling at cruise speed (realistic mid-trip start).
			FTripBot Bot; Bot.Who = "player"; Bot.Dice.Initialize(Seed);
			for (int F = 0; F < 12 * 60 && !T->IsOver(); ++F)
			{
				T->HealCar(T->CarMax());
				Bot.Drive(*T, 1.f / 60.f);
				W->Step(1.f / 60.f);
			}
			// Start the job cleanly without healing during Clean jobs!
			const int DoneBefore = T->Jobs.Done;
			const int FailBefore = T->Jobs.Failed;
			T->Jobs.Offer(*T, Info.Name);
			T->Jobs.Start(*T);
			const float T0 = T->News.RoundSeconds;
			float LastDid = 0.f;
			for (int F = 0; F < 95 * 60 && T->Jobs.IsRunning() && !T->IsOver(); ++F)
			{
				if (Info.Kind != ETripTask::Clean) T->HealCar(T->CarMax());
				DriveForJob(*T, Bot, 1.f / 60.f);
				W->Step(1.f / 60.f);
				if (T->Jobs.IsRunning()) LastDid = T->Jobs.Did;
			}
			const bool bWon = T->Jobs.Done > DoneBefore && T->Jobs.Failed == FailBefore;
			const float Dur = T->News.RoundSeconds - T0;
			Wins += bWon ? 1 : 0;
			PerLand[TestedLand].first += bWon ? 1 : 0;
			PerLand[TestedLand].second += 1;
			SumDur += Dur;
			SumRatio += bWon ? 1.0 : double(LastDid) / double(FMath::Max(Info.Need, .01f));
		}
		std::string LandSummary;
		for (const auto& [L, P] : PerLand) LandSummary += (LandSummary.empty() ? "" : " ") + L + ":" + std::to_string(P.first) + "/" + std::to_string(P.second);
		std::printf("%-18s %-8s need=%-4.1f sec=%-4.0f prize=%-7s  won=%d/%d  avgDur=%.1fs  avgProg=%.0f%%  [%s]\n",
			FStr(Info.Name).c_str(), KindNames[int(Info.Kind)],
			Info.Need, Info.Seconds, FStr(Info.Prize).c_str(),
			Wins, SeedsPerJob, SumDur / SeedsPerJob, 100.0 * SumRatio / SeedsPerJob, LandSummary.c_str());
		std::fflush(stdout);
		if (Wins == 0) ++Failed;
	}
	std::printf("jobprove done: %d jobs with 0 wins\n", Failed);
	return 0;
}
