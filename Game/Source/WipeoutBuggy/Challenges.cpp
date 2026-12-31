#include "Challenges.h"
#include "BuggyPawn.h"
#include "GameData.h"
#include "FirstHour.h"
#include "LootField.h"
#include "Profile.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TowerActor.h"

namespace
{
	const FName KDriver("Driver");
	struct FFile { FName Name; const TCHAR* Slug; bool bCloseUp; };
	const FFile Files[] = {
		{ "NanaNitro", TEXT("nana-nitro"), false }, { "CaptainCrumbs", TEXT("captain-crumbs"), false }, { "BigTuna", TEXT("big-tuna"), false }, { "DJCoconut", TEXT("dj-coconut"), false }, { "Pinchy", TEXT("pinchy"), false },
		{ "ProfessorPuddle", TEXT("professor-puddle"), true }, { "TinaTorque", TEXT("tina-torque"), true }, { "LuckyLou", TEXT("lucky-lou"), true }, { "SirFloats", TEXT("sir-floats"), true }, { "Kevin", TEXT("kevin-the-intern"), true },
		{ "ScaredyCrow", TEXT("scaredy-crow"), true }, { "BellaForte", TEXT("bella-forte"), true }, { "CaptainJetlag", TEXT("captain-jetlag"), true }, { "Brrnard", TEXT("brrnard"), true }, { "AuntieGravity", TEXT("auntie-gravity"), true } };
	const FFile& FileOf(FName Driver) { for (const FFile& F : Files) if (F.Name == Driver) return F; return Files[0]; }
	const FDataRow& RuleOf(FName Driver)
	{
		static const FDataRow None;
		for (const FDataRow& R : FGameData::Get().Table("unlocks").Rows) if (R.Name("Kind") == KDriver && R.Name("Unlocks") == Driver) return R;
		return None;
	}
	/** Deep enough to be a dip and not a puddle, in cm. */
	constexpr float Deep = 40.f;
	/** A hop over a bump isn't a jump. */
	constexpr float RealJump = 0.45f;
}

const TArray<FName>& FChallenges::Everyone()
{
	static const TArray<FName> List = [] { TArray<FName> L; for (const FFile& F : Files) L.Add(F.Name); return L; }();
	return List;
}

float FChallenges::Need(FName Driver)
{
	// For some, the number in the table is a condition and not a count: which wave Kevin starts at, or how often Tina may fix the car.
	const FName What = RuleOf(Driver).Name("Needs");
	return What == "IdleWave" || What == "WinWithRepairs" ? 1.f : FMath::Max(RuleOf(Driver).Num("Amount"), 1.f);
}
FString FChallenges::Text(FName Driver) { return RuleOf(Driver).Text("What"); }
bool FChallenges::IsKnown(FName Driver, const UProfile& Me) { return Me.Owns("Map", RuleOf(Driver).Name("OpensWith")); }
FName FChallenges::MapFor(FName Driver) { return RuleOf(Driver).Name("OpensWith"); }
FString FChallenges::MapOf(FName Driver) { return FGameData::Get().Table("maps").Get(RuleOf(Driver).Name("OpensWith")).Text("DisplayName"); }
FString FChallenges::Icon(FName Driver, bool bSmall, bool bWorried)
{
	const FFile& F = FileOf(Driver);
	const FString Face = FString(TEXT("driver-")) + F.Slug, Mood = bWorried ? TEXT("-worried") : TEXT("");
	// The whole face where the close-up is missing, instead of a white square.
	const FString Near = Face + TEXT("-small") + Mood;
	return bSmall && F.bCloseUp && Sign::HasPicture(Near) ? Near : Face + Mood;
}
FString FChallenges::Photo(FName Driver) { return Driver == "NanaNitro" ? FString(TEXT("nana")) : FString(TEXT("photo-")) + FileOf(Driver).Slug; }

FString FChallenges::Progress(FName Driver, const UProfile& Me)
{
	const float Most = Need(Driver), Now = FMath::Min(Me.Challenge(Driver), Most);
	if (Most <= 1.f) return FString();
	if (Driver == "Pinchy") return FString::Printf(TEXT("%d:%02d of %d minutes"), FMath::FloorToInt(Now) / 60, FMath::FloorToInt(Now) % 60, FMath::RoundToInt(Most / 60.f));
	if (Driver == "BellaForte") return FString::Printf(TEXT("%d:%02d of %d minutes"), FMath::FloorToInt(Now) / 60, FMath::FloorToInt(Now) % 60, FMath::RoundToInt(Most / 60.f));
	if (Driver == "Brrnard") return FString::Printf(TEXT("%.1f of %d km"), FMath::FloorToFloat(Now / 100.f) / 10.f, FMath::RoundToInt(Most / 1000.f));
	if (Driver == "CaptainJetlag") return FString::Printf(TEXT("%d of %d seconds"), FMath::FloorToInt(Now), FMath::RoundToInt(Most));
	if (Driver == "AuntieGravity") return FString::Printf(TEXT("Your best: %.1f of %d seconds"), FMath::FloorToFloat(Now * 10.f) / 10.f, FMath::RoundToInt(Most));
	return FString::Printf(TEXT("%s%d of %d"), Driver == "ProfessorPuddle" || Driver == "SirFloats" || Driver == "ScaredyCrow" ? TEXT("") : TEXT("Your best: "), FMath::FloorToInt(Now), FMath::RoundToInt(Most));
}

void FChallenges::Say(FName Driver, const FString& What, bool bNew)
{
	// News about the same driver replaces the last line, a new driver waits for nobody.
	Notes.RemoveAll([Driver](const FNote& N) { return N.Driver == Driver && !N.bNew; });
	Notes.Add({ Driver, What, 0.f, bNew });
}

void FChallenges::Count(UProfile& Me, FName Driver, float To, const FString& What)
{
	if (Me.Owns(KDriver, Driver) || !IsKnown(Driver, Me)) return;
	if (To > Me.Challenge(Driver)) { Me.SetChallenge(Driver, To); Unsaved = FMath::Max(Unsaved, .001f); SinceCount = 0.f; }
	if (To >= Need(Driver))
	{
		Me.WelcomeDriver(Driver);
		Say(Driver, FGameData::Get().Table("drivers").Get(Driver).Text("DisplayName"), true);
	}
	else if (!What.IsEmpty()) Say(Driver, What);
}

void FChallenges::Watch(ARoundGame& Round, UProfile& Me, float Dt)
{
	for (FNote& N : Notes) N.Age += Dt;
	Notes.RemoveAll([](const FNote& N) { return N.Age > (N.bNew ? 5.f : 2.6f); });
	const ABuggyPawn* Car = Round.Car();
	if (!Round.HasSetup() || Round.bQuiet || !Car || Round.FromMoment()) return;
	const FRoundNews& N = Round.News;
	if (Serial != Round.Serial)
	{
		Serial = Round.Serial;
		Dips = 0;
		Wave = Drops = Knights = Landings = Beat = Rammed = 0; bIdle = bFighting = bOver = bWet = false; Dry = 0.f; SinceLanding = 100.f;
		Notes.Reset();
		if (Round.DriverName() == "Kevin") Say("Kevin", TEXT("Today: ") + FGameData::Get().Table("drivers").Get(Round.ActingDriver()).Text("What"));
	}
	// Writing the file takes a moment, so that happens when nothing moves, or once a drift between two waves is over.
	if (Unsaved > 0.f)
	{
		Unsaved += Dt; SinceCount += Dt;
		const bool bCalm = Round.GetPhase() != ERoundPhase::Fighting && (SinceCount > 1.f || Unsaved > 20.f);
		if (Dt <= 0.f || bCalm || Unsaved > 90.f) { Me.KeepBeside(); Unsaved = 0.f; }
	}

	// Kevin: a whole wave without touching anything.
	const bool bFight = Round.GetPhase() == ERoundPhase::Fighting;
	int32 Up = 0; for (const ATowerActor* T : Round.AllTowers()) Up += T != nullptr;
	if (bFight && (!bFighting || Wave != Round.Wave())) { bIdle = true; Wave = Round.Wave(); Towers = Up; Paid = N.Paid; Free = N.Free; }
	if (bFight && (Car->IsTouched() || Up > Towers || N.Paid != Paid || N.Free != Free)) bIdle = false;
	if (bFighting && !bFight && Round.GetPhase() != ERoundPhase::Lost && bIdle && Wave >= RuleOf("Kevin").Int("Amount") && Round.Wave() == Wave) Count(Me, "Kevin", 1.f);
	bFighting = bFight;

	if (Round.IsOver())
	{
		// The last hit, landing or pickup can also end the round. Read those
		// events once, without accruing time while the results are showing.
		if (bOver) return;
		Dt = 0.f;
		if (Round.GetPhase() == ERoundPhase::Won && Round.PlayedList() != FFirstHour::Waves() && N.Repairs <= RuleOf("TinaTorque").Int("Amount")) Count(Me, "TinaTorque", 1.f);
		bOver = true;
	}
	else
	{
		bOver = false; // Endless continues the same round after a win.
		if (Dt <= 0.f) return;
	}

	// The professor: into the sea, out again, and back in.
	const FBuggyState& S = Car->GetState();
	const bool bIn = S.WaterDepth > Deep || Car->Dips != Dips;
	Dips = Car->Dips;
	Dry = bIn || S.GroundedWheels < 2 ? 0.f : Dry + Dt;
	if (Dry >= 1.5f) bWet = false;
	if (bIn && !bWet)
	{
		bWet = true;
		const float To = Me.Challenge("ProfessorPuddle") + 1.f;
		Count(Me, "ProfessorPuddle", To, FString::Printf(TEXT("For science! Dip %d of %d"), FMath::RoundToInt(To), FMath::RoundToInt(Need("ProfessorPuddle"))));
	}

	// Pinchy: sideways.
	if (S.bDrifting && !Me.Owns(KDriver, "Pinchy"))
	{
		const float Was = Me.Challenge("Pinchy"), To = Was + Dt;
		const int32 Minute = FMath::FloorToInt(To / 60.f);
		Count(Me, "Pinchy", To, Minute > FMath::FloorToInt(Was / 60.f) ? FString::Printf(TEXT("Sideways for %d of %d minutes"), Minute, FMath::RoundToInt(Need("Pinchy") / 60.f)) : FString());
	}

	if (N.DropsTaken != Drops)
	{
		const bool bSay = N.DropsTaken / 100 > Drops / 100;
		Drops = N.DropsTaken;
		Count(Me, "CaptainCrumbs", Drops, bSay ? FString::Printf(TEXT("%d of %d XP drops"), Drops / 100 * 100, FMath::RoundToInt(Need("CaptainCrumbs"))) : FString());
	}
	if (N.KnightsBeaten != Knights)
	{
		const float To = Me.Challenge("SirFloats") + N.KnightsBeaten - Knights;
		Knights = N.KnightsBeaten;
		const int32 All = FMath::RoundToInt(To);
		Count(Me, "SirFloats", To, All == 1 || All % 5 == 0 ? FString::Printf(TEXT("%d of %d knights off their geese"), All, FMath::RoundToInt(Need("SirFloats"))) : FString());
	}
	if (N.bOnBoss) Count(Me, "BigTuna", 1.f);

	// The five who live on one map each. What they want counts only there.
	const FName Here = Round.MapName();
	const auto Sum = [&](FName Driver, float More, float Step, const TCHAR* Text, float Shown)
	{
		// Adds up over all rounds, and says so with every step.
		if (More <= 0.f || Here != MapFor(Driver) || Me.Owns(KDriver, Driver)) return;
		const float Was = Me.Challenge(Driver), To = Was + More;
		Count(Me, Driver, To, FMath::FloorToInt(To / Step) > FMath::FloorToInt(Was / Step) ? FString::Printf(TEXT("%d of %d %s"), FMath::RoundToInt(FMath::FloorToFloat(To / Step) * Step / Shown), FMath::RoundToInt(Need(Driver) / Shown), Text) : FString());
	};
	if (N.Rammed != Rammed) { const int32 More = N.Rammed - Rammed; Rammed = N.Rammed; Sum("ScaredyCrow", More, 25.f, TEXT("surfers out of the corn"), 1.f); }
	Sum("BellaForte", S.bDrifting ? Dt : 0.f, 30.f, TEXT("seconds of ballroom dancing"), 1.f);
	Sum("CaptainJetlag", S.GroundedWheels == 0 ? FMath::Min(Dt, S.AirTime - .3f) : 0.f, 10.f, TEXT("seconds of flying time"), 1.f);
	Sum("Brrnard", S.GroundedWheels ? FMath::Abs(S.ForwardSpeed) / 100.f * Dt : 0.f, 1000.f, TEXT("km through the snow"), 1000.f);
	// One long jump, and it has to end on the wheels or at least on the car.
	if (N.Landings != Landings && Here == MapFor("AuntieGravity") && N.LastAir > Me.Challenge("AuntieGravity"))
	{
		// Keep short records without announcing every bump. A near miss must read
		// the same here and in the garage, never as a full four seconds.
		const float Shown = FMath::FloorToFloat(N.LastAir * 10.f) / 10.f;
		Count(Me, "AuntieGravity", N.LastAir, N.LastAir > 1.5f ? FString::Printf(TEXT("%.1f of %d seconds without the ground"), Shown, FMath::RoundToInt(Need("AuntieGravity"))) : FString());
	}

	// The coconut: jump after jump, with little road in between.
	SinceLanding += S.GroundedWheels ? Dt : 0.f;
	if (N.Landings != Landings)
	{
		Landings = N.Landings;
		if (N.LastAir >= RealJump)
		{
			Beat = SinceLanding < 4.f ? Beat + 1 : 1;
			SinceLanding = 0.f;
			Count(Me, "DJCoconut", Beat, Beat >= 3 ? FString::Printf(TEXT("On the beat! %d of %d jumps"), Beat, FMath::RoundToInt(Need("DJCoconut"))) : FString());
		}
	}

	// Lou: the places where chests land are the hidden ones.
	if (const ALootField* Loot = Round.Loot())
		for (int32 i = 0; i < Loot->AllPlaces().Num(); ++i)
			if (!Round.News.VisitedChestSites.Contains(i) && FVector::DistSquared(Loot->AllPlaces()[i].GetLocation(), Car->GetActorLocation()) < FMath::Square(900.))
			{
				Round.News.VisitedChestSites.Add(i);
				Count(Me, "LuckyLou", Round.News.VisitedChestSites.Num(), FString::Printf(TEXT("Chest sites visited: %d of %d"), Round.News.VisitedChestSites.Num(), FMath::RoundToInt(Need("LuckyLou"))));
			}
}
