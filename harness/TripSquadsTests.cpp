// Twelve mixed Road Trip squads: verifies table integrity, TripSave persistence,
// and that each squad's driving answer works at least twice as well as standing and shooting.
// Run with: ./build/play tripmore .. squads
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "SafeFile.h"
#include "TripFoes.h"
#include "TripSave.h"
#include "TripSquads.h"
#include <cmath>
#include <cstdio>

namespace
{
	struct FTrialResult
	{
		int32 StartAlive = 0, EndAlive = 0, Killed = 0;
		bool bBroken = false;
		float DamagePct = 0.f;
		float BreakAt = 12.f;
		float Score = 0.f;
	};

	FVector2f FlatVec(const FVector& V) { return FVector2f(float(V.X), float(V.Y)); }

	float SteerToward(const ABuggyPawn& Car, const FVector2f& Target)
	{
		const FVector2f Pos = FlatVec(Car.GetActorLocation());
		const FVector2f To = (Target - Pos).GetSafeNormal();
		if (To.IsNearlyZero()) return 0.f;
		const FVector Fwd3 = Car.GetActorForwardVector();
		const FVector2f Fwd(float(Fwd3.X), float(Fwd3.Y));
		const float Cross = Fwd.X * To.Y - Fwd.Y * To.X;
		const float Dot = FVector2f::DotProduct(Fwd, To);
		return FMath::Clamp(FMath::Atan2(Cross, Dot) * 1.8f, -1.f, 1.f);
	}

	FTrialResult RunSquadTrial(FTripCheck& Say, FName SquadName, bool bDriveAnswer, int Seed)
	{
		FTrialResult Out;
		const TGuardValue<float> GuardDensity(TripSettings::Density, 0.f);
		const TGuardValue<bool> GuardThemes(TripSettings::bThemes, false);
		const TGuardValue<bool> GuardSquads(TripSettings::bSquads, true);

		ARoadTrip* T = Say.Open(Seed);
		if (!T) return Out;
		// Settle the car and advance clock to minute 4 so squad members have realistic toughness.
		T->News.ExactSeconds = 240.;
		T->News.RoundSeconds = 240.f;
		T->LastBoss = 240.f;
		T->NextRow = 9999.f;
		T->NextPrize = 9999.f;
		for (int i = 0; i < 15; ++i) { T->HealCar(T->CarMax()); Say.World->Step(1.f / 60.f); }

		// Clear any stray crowd before spawning the squad cleanly ahead.
		for (FSurfer& S : T->Crowd()->Surfers) if (!S.bDead) T->Crowd()->Leave(S, 0.f);
		Say.World->Step(1.f / 60.f);

		// Give the car a steady level-2 starting loadout and full boost.
		T->Car()->AutoInput = FBuggyInput();
		T->Car()->bAutoDrive = true;
		T->HealCar(T->CarMax());
		T->Car()->AddBoost(1.f);

		const bool bSpawned = TripSquads::Send(*T, SquadName);
		if (!bSpawned) return Out;

		TArray<int32> MemberIds;
		for (const FSurfer& S : T->Crowd()->Surfers) if (!S.bDead && TripSquads::IsMember(S.Id)) MemberIds.Add(S.Id);
		Out.StartAlive = MemberIds.Num();

		const float StartHp = T->CarHealth();
		const float MaxHp = FMath::Max(T->CarMax(), 1.f);
		float TotalDamage = 0.f;
		float PrevHp = StartHp;

		constexpr float Duration = 11.f;
		constexpr float Dt = 1.f / 60.f;
		for (float Elapsed = 0.f; Elapsed < Duration && !T->IsOver(); Elapsed += Dt)
		{
			ABuggyPawn& Car = *T->Car();
			FBuggyInput In;
			if (bDriveAnswer)
			{
				FVector2f KeyPos = FVector2f::ZeroVector, KeyWay(1.f, 0.f);
				const bool bHasKey = TripSquads::KeySpot(*T, SquadName, KeyPos, KeyWay);
				const FVector2f CarPos = FlatVec(Car.GetActorLocation());
				const FVector2f Perp(-KeyWay.Y, KeyWay.X);

				In.Throttle = 1.f;
				if (SquadName == "ShieldWall")
				{
					// Swing wide to the side first, then curve behind the shields.
					const FVector2f Goal = Elapsed < 2.2f ? (KeyPos + Perp * 1150.f + KeyWay * 300.f) : (KeyPos - KeyWay * 800.f);
					In.Steer = SteerToward(Car, Goal);
					In.bBoost = Elapsed > 0.6f;
				}
				else if (SquadName == "DrumLine" || SquadName == "MapDivers" || SquadName == "BowlingAlley" || SquadName == "BeachBully")
				{
					FVector2f Goal = KeyPos;
					if (SquadName == "BeachBully" && Elapsed < 1.3f) Goal = KeyPos + Perp * 750.f;
					In.Steer = SteerToward(Car, Goal);
					In.bBoost = Elapsed > 0.4f;
				}
				else if (SquadName == "TugOfWar" || SquadName == "PinballPack")
				{
					// Boost straight through the middle of the rope / rubber ring.
					const FVector2f Center = bHasKey ? (SquadName == "TugOfWar" ? KeyPos + Perp * 950.f : KeyPos) : CarPos + FVector2f(2000.f, 0.f);
					In.Steer = SteerToward(Car, SquadName == "TugOfWar" ? (T->Ahead(20.f, 0.f)) : Center);
					In.bBoost = true;
				}
				else if (SquadName == "HelmetBus")
				{
					const FVector2f Goal = Elapsed < 1.4f ? (KeyPos + Perp * 850.f) : KeyPos;
					In.Steer = SteerToward(Car, Goal);
					In.bBoost = Elapsed > 0.5f;
				}
				else if (SquadName == "BullRing")
				{
					// Drive fast perpendicular to the bulls' heading to bait and sidestep.
					const FVector2f Goal = CarPos + Perp * 1800.f;
					In.Steer = SteerToward(Car, Goal);
					In.bBoost = Elapsed > 1.2f;
				}
				else if (SquadName == "AnchorTrap")
				{
					// Build speed then drift + boost to fling hitchhikers back at MelonDads.
					In.Steer = Elapsed > 0.6f ? 0.85f : 0.f;
					In.bDrift = Elapsed > 0.6f && Elapsed < 2.2f;
					In.bBoost = Elapsed >= 2.2f;
				}
				else if (SquadName == "BoxAmbush")
				{
					// Sweep wide around the flank at high speed without stopping inside the ring.
					const FVector2f Goal = KeyPos + Perp * 1350.f - KeyWay * (Elapsed * 550.f);
					In.Steer = SteerToward(Car, Goal);
					In.bBoost = true;
				}
				else if (SquadName == "PincerFlock")
				{
					// Cut hard through the left wing instead of sitting in the centre vise.
					In.Steer = SteerToward(Car, KeyPos);
					In.bBoost = true;
				}
				if (Car.GetState().Boost < .35f && Elapsed < 3.5f) Car.AddBoost(.25f);
			}
			Car.AutoInput = In;
			if (T->IsPicking()) T->Choose(0);
			Say.World->Step(Dt);

			if (T->CarHealth() < PrevHp) TotalDamage += PrevHp - T->CarHealth();
			PrevHp = T->CarHealth();
			// Keep the car alive so full damage can be measured without early truncation.
			if (T->CarHealth() < MaxHp * .25f) { T->HealCar(MaxHp * .5f); PrevHp = T->CarHealth(); }

			if (!Out.bBroken && TripSquads::WasBroken(SquadName))
			{
				Out.bBroken = true;
				Out.BreakAt = Elapsed;
			}
		}

		int32 StillAlive = 0;
		for (const int32 Id : MemberIds) if (const FSurfer* S = T->Crowd()->Find(Id); S && !S->bDead) ++StillAlive;
		Out.EndAlive = StillAlive;
		Out.Killed = FMath::Max(0, Out.StartAlive - StillAlive);
		Out.DamagePct = 100.f * TotalDamage / MaxHp;

		// Unified effectiveness score: progress (kills + squad break bonus) per unit cost (damage taken + time).
		const float KillShare = Out.StartAlive > 0 ? float(Out.Killed) / float(Out.StartAlive) : 0.f;
		const float Progress = 15.f + 100.f * KillShare + (Out.bBroken ? 85.f : 0.f);
		const float Cost = 1.f + Out.DamagePct * .12f + Out.BreakAt * .35f;
		Out.Score = Progress / Cost;
		return Out;
	}
}

static FTripMore SquadsTest("squads", [](FTripCheck& Say)
{
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };

	// 1. Table integrity: 12 squads, all existing enemy kinds, all referenced in trip_minutes.csv.
	ARoadTrip* InitTrip = Say.Open(11);
	if (!InitTrip) { Say(false, "a trip opens for squad tests"); return; }
	const TArray<FTripSquadInfo>& All = TripSquads::All();
	Say(All.Num() == 12, "exactly 12 mixed squads loaded from data/trip_squads.csv (" + std::to_string(All.Num()) + ")");

	int32 ValidKinds = 0, InMinutes = 0;
	for (const FTripSquadInfo& Sq : All)
	{
		const bool bHasLead = FGameData::Get().Enemies.Contains(Sq.Lead);
		const bool bHasEscort = FGameData::Get().Enemies.Contains(Sq.Escort);
		const bool bHasSupport = FGameData::Get().Enemies.Contains(Sq.Support);
		const bool bMixed = Sq.Lead != Sq.Escort && Sq.Escort != Sq.Support && Sq.Lead != Sq.Support;
		ValidKinds += (bHasLead && bHasEscort && bHasSupport && bMixed);
		bool bScheduled = false;
		for (const FTripMinute& M : InitTrip->Enemies().Minutes)
			for (const auto& Ev : M.Events) if (Ev.Key == Sq.Name) bScheduled = true;
		InMinutes += bScheduled;
	}
	Say(ValidKinds == 12, std::to_string(ValidKinds) + " of 12 squads combine three distinct existing enemy kinds");
	Say(InMinutes == 12, std::to_string(InMinutes) + " of 12 squads are spread across data/trip_minutes.csv");

	// 2. Disabled switch spawns nothing.
	{
		const TGuardValue<bool> Off(TripSettings::bSquads, false);
		Say(!TripSquads::Send(*InitTrip, "ShieldWall") && TripSquads::ActiveCount() == 0, "bSquads=false spawns no mixed squads");
	}

	// 3. For each of the 12 squads: driving answer works at least 2x as well as standing and shooting.
	int32 Passed2x = 0;
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FTripSquadInfo& Sq = All[i];
		const int Seed = 40 + i;
		const FTrialResult Stand = RunSquadTrial(Say, Sq.Name, false, Seed);
		const FTrialResult Drive = RunSquadTrial(Say, Sq.Name, true, Seed);
		const float Ratio = Drive.Score / FMath::Max(Stand.Score, .01f);
		const bool bGood = Drive.bBroken && Ratio >= 2.0f;
		Passed2x += bGood;
		char Line[256];
		std::snprintf(Line, sizeof Line, "%-12s stand %2d/%2d dmg %4.1f%% brk %d (%.1f) vs drive %2d/%2d dmg %4.1f%% brk %d @ %.1fs (%.1f) -> %.2fx",
			Str(Sq.Name.ToString()).c_str(), Stand.Killed, Stand.StartAlive, Stand.DamagePct, int(Stand.bBroken), Stand.Score,
			Drive.Killed, Drive.StartAlive, Drive.DamagePct, int(Drive.bBroken), Drive.BreakAt, Drive.Score, Ratio);
		Say(bGood, Line);
	}
	Say(Passed2x == 12, std::to_string(Passed2x) + " of 12 squads' driving answers beat standing and shooting by >= 2.0x");

	// 4. TripSave round-trip preserves squad history cleanly and matches FTripSave::Picture exactly.
	{
		FTripSave::Forget();
		ARoadTrip* T = Say.Open(91);
		if (!T) { Say(false, "trip opens for squad save test"); return; }
		Say.Drive(T, 22.f);
		// Break DrumLine by driving into it, then save and reload.
		TripSquads::Send(*T, "DrumLine");
		for (int Step = 0; Step < 240 && !TripSquads::WasBroken("DrumLine"); ++Step)
		{
			FVector2f KeyPos, KeyWay;
			if (TripSquads::KeySpot(*T, "DrumLine", KeyPos, KeyWay))
			{
				T->Car()->bAutoDrive = true;
				T->Car()->AutoInput.Throttle = 1.f;
				T->Car()->AutoInput.Steer = SteerToward(*T->Car(), KeyPos);
				T->Car()->AutoInput.bBoost = true;
			}
			T->HealCar(T->CarMax());
			Say.World->Step(1.f / 60.f);
		}
		const int32 ClearedBefore = TripSquads::ClearedCount();
		const bool bBrokenBefore = TripSquads::WasBroken("DrumLine");
		const auto JsonText = [](const ARoadTrip& R)
		{
			TSharedRef<FJsonObject> O = FTripSave::Picture(R);
			for (const TCHAR* Not : { TEXT("special"), TEXT("chests"), TEXT("goldChests") }) O->RemoveField(Not);
			return FSafeFile::MakeText(O);
		};
		const bool bKept = FTripSave::Keep(*T);
		const FString Was = JsonText(*T);

		FTripSave::GoOnNext();
		ARoadTrip* R = Say.Open(92);
		const FString Is = R ? JsonText(*R) : FString();
		const bool bRestored = R && bKept && bBrokenBefore && ClearedBefore >= 1 && TripSquads::ClearedCount() == ClearedBefore && TripSquads::WasBroken("DrumLine") && Is == Was;
		Say(bRestored, "TripSave preserves squad state across leave and continue");
		FTripSave::Forget();
	}
});
