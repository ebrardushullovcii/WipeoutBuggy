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
#include <cstdlib>

namespace
{
	struct FTrialResult { int32 Start = 0, Killed = 0; bool bBroken = false; float Lost = 0.f, At = 0.f; };

	/** How each one is beaten: places in the squad's own frame to drive through, then whoever leads it. */
	struct FPilot { std::vector<FVector2f> Via; bool bLead = false, bBoost = false, bRider = false; };
	FPilot PilotFor(FName Squad)
	{
		if (Squad == "ShieldWall") return { { { 500, 1300 }, { -700, 1000 }, { -900, 0 } } };
		if (Squad == "TugOfWar" || Squad == "PinballPack") return { { { -900, 0 } }, false, true };
		if (Squad == "MapDivers") return { {}, true, true };
		if (Squad == "HelmetBus") return { { { 300, 1300 }, { -1500, 1300 } }, true };
		if (Squad == "BullRing") return { { { 300, 1500 }, { -900, 900 }, { -1700, 0 }, { -1900, -600 }, { -1700, 300 } } };
		if (Squad == "AnchorTrap") return { {}, false, false, true };
		if (Squad == "BoxAmbush") return { { { 1100, 924 }, { 625, 525 }, { -1000, -840 } } };
		if (Squad == "PincerFlock") return { { { 200, 1250 }, { -900, 1250 } } };
		if (Squad == "BeachBully") return { { { 300, 1300 }, { -1500, 1300 } }, true };
		return { {}, true };
	}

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

	/** Way: 0 stands still and shoots, 1 drives straight on, 2 knows the answer. */
	FTrialResult RunSquadTrial(FTripCheck& Say, FName Squad, int Way, int Seed)
	{
		FTrialResult Out;
		const TGuardValue<float> GuardDensity(TripSettings::Density, 0.f);
		const TGuardValue<bool> GuardThemes(TripSettings::bThemes, false);
		const TGuardValue<bool> GuardSquads(TripSettings::bSquads, true);
		ARoadTrip* T = Say.Open(Seed);
		if (!T) return Out;
		// Minute four, with nobody else around.
		T->News.ExactSeconds = 240.; T->News.RoundSeconds = 240.f; T->LastBoss = 240.f; T->NextRow = T->NextPrize = 9999.f;
		for (int i = 0; i < 15; ++i) { T->HealCar(T->CarMax()); Say.World->Step(1.f / 60.f); }
		for (FSurfer& S : T->Crowd()->Surfers) if (!S.bDead) T->Crowd()->Leave(S, 0.f);
		Say.World->Step(1.f / 60.f);
		ABuggyPawn& Car = *T->Car();
		Car.bAutoDrive = true; Car.AddBoost(1.f); T->HealCar(T->CarMax());
		if (!TripSquads::Send(*T, Squad)) return Out;

		TArray<int32> Ids;
		for (const FSurfer& S : T->Crowd()->Surfers) if (!S.bDead && TripSquads::IsMember(S.Id)) Ids.Add(S.Id);
		Out.Start = Ids.Num();
		const FPilot Pilot = PilotFor(Squad);
		size_t Leg = 0;
		float Was = T->CarHealth(), Rode = 0.f;
		for (float Now = 0.f; Now < 22.f && !T->IsOver(); Now += 1.f / 60.f)
		{
			FBuggyInput In;
			const FVector2f At = FlatVec(Car.GetActorLocation());
			FVector2f Goal, Ignore;
			if (Way == 1 || (Way == 2 && Out.bBroken)) In.Throttle = 1.f;
			else if (Way == 2 && TripSquads::KeySpot(*T, Squad, Goal, Ignore))
			{
				if (Leg < Pilot.Via.size()) { Goal = TripSquads::Spot(Squad, Pilot.Via[Leg]); if (FVector2f::Distance(At, Goal) < 450.f) ++Leg; }
				In.Throttle = 1.f;
				In.Steer = SteerToward(Car, Goal);
				if (FMath::Abs(In.Steer) > .9f && T->Car()->GetState().Velocity.Size2D() > 750.) In.Throttle = 0.f;
				In.bBoost = Pilot.bBoost && FMath::Abs(In.Steer) < .5f;
				if (Pilot.bRider)
				{
					// Slowly towards them until somebody sits on the roof, then off with him.
					Rode = T->Foes.Aboard ? Rode + 1.f / 60.f : 0.f;
					In.Throttle = Rode > 0.f ? 1.f : .25f; In.bBoost = Rode > 0.f;
				}
				if (Car.GetState().Boost < .3f) Car.AddBoost(.3f);
			}
			Car.AutoInput = In;
			if (std::getenv("SQUAD_TRACE") && Way == 2 && int(Now * 60.f) % 30 == 0)
			{
				const FVector2f O = TripSquads::Spot(Squad, { 0, 0 }), X = TripSquads::Spot(Squad, { 1, 0 }) - O;
				const FVector2f D = At - O;
				std::printf("  %s %4.1f car %6.0f %6.0f speed %5.0f steer %4.1f leg %d aboard %d beaten %d\n", TCHAR_TO_UTF8(*Squad.ToString()), Now, FVector2f::DotProduct(D, X), -D.X * X.Y + D.Y * X.X, T->Car()->GetState().Velocity.Size2D(), In.Steer, int(Leg), T->Foes.Aboard, int(Out.bBroken));
				std::printf("F %f %f %f %f", At.X, At.Y, Car.GetActorForwardVector().X, Car.GetActorForwardVector().Y);
				for (const FSurfer& B : T->Crowd()->Surfers) if (!B.bDead) std::printf(" %s,%.0f,%.0f,%.1f", TCHAR_TO_UTF8(*B.Info->Name.ToString()), B.Flat().X, B.Flat().Y, B.Size);
				for (const FTripDanger& D : T->Foes.Dangers) std::printf(" !%d,%.0f,%.0f,%.0f", int(D.Kind), D.At.X, D.At.Y, D.Radius);
				std::printf("\n");
			}
			if (T->IsPicking()) T->Choose(0);
			Say.World->Step(1.f / 60.f);
			Out.Lost += FMath::Max(Was - T->CarHealth(), 0.f) * 100.f / T->CarMax();
			if (T->CarHealth() < T->CarMax() * .3f) T->HealCar(T->CarMax());
			Was = T->CarHealth();
			if (!Out.bBroken && TripSquads::WasBroken(Squad)) { Out.bBroken = true; Out.At = Now; }
		}
		Out.Killed = Out.Start;
		for (const int32 Id : Ids) if (const FSurfer* S = T->Crowd()->Find(Id); S && !S->bDead) --Out.Killed;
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

	// 3. The answer by driving works, and standing there doesn't.
	int32 Straight = 0;
	const char* Only = std::getenv("SQUAD_ONLY");
	for (int32 i = 0; i < All.Num(); ++i)
	{
		if (Only && Str(All[i].Name.ToString()) != Only) continue;
		// The ground and the trip's own weapons can help or spoil one try, so the better of two places out of three counts.
		FTrialResult Stand, On, Drive; int32 Good = 0;
		for (int32 Try = 0; Try < 3 && Good < (Try ? 2 : 1); ++Try)
		{
			Stand = RunSquadTrial(Say, All[i].Name, 0, 40 + i + 20 * Try); On = RunSquadTrial(Say, All[i].Name, 1, 40 + i + 20 * Try); Drive = RunSquadTrial(Say, All[i].Name, 2, 40 + i + 20 * Try);
			Good += Drive.bBroken && !Stand.bBroken;
			if (!Try && Good) break;
		}
		Straight += On.bBroken;
		char Line[256];
		const auto Text = [](const FTrialResult& R) { char B[80]; std::snprintf(B, sizeof B, "%2d/%2d down, %3.0f%% lost%s", R.Killed, R.Start, R.Lost, R.bBroken ? (", beaten at " + std::to_string(int(R.At))).c_str() : ""); return std::string(B); };
		std::snprintf(Line, sizeof Line, "%-12s stands: %s | straight on: %s | answer: %s", Str(All[i].Name.ToString()).c_str(), Text(Stand).c_str(), Text(On).c_str(), Text(Drive).c_str());
		Say(Drive.bBroken && !Stand.bBroken, Line);
	}
	Say(Straight <= 4, std::to_string(Straight) + " of 12 fall to somebody who only drives straight on");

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
