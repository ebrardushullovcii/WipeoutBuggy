#include "Nonstop.h"
#include "Crowd.h"
#include "GameData.h"
#include "RoundGame.h"

namespace
{
	/** What the F1 menu changed. */
	TMap<FName, float> Changed;
}

float FNonstop::Num(FName Name)
{
	const float* Mine = Changed.Find(Name);
	return Mine ? *Mine : FGameData::Get().Rule(Name);
}

void FNonstop::SetNum(FName Name, float To)
{
	// Back at the table's number means the table counts again, also after somebody edits it.
	if (FMath::IsNearlyEqual(FGameData::Get().Rule(Name), To, 0.0001f)) Changed.Remove(Name); else Changed.Add(Name, To);
}

bool FNonstop::Runs(const ARoundGame& Round) { return bOn && !bByHand && (Round.HasSetup() || bRobots); }

bool FNonstop::InAction(const ARoundGame& Round)
{
	return Round.GetPhase() == ERoundPhase::Fighting || (Round.GetPhase() == ERoundPhase::Ready && Round.Wave() > 0 && Runs(Round));
}

bool FNonstop::IsNearlyOver(const ARoundGame& Round)
{
	if (!Runs(Round) || Round.QueueLeft()) return false;
	if (Round.Wave() >= Round.AllWaves().Num() && !Round.IsEndless()) return false; // the last one has to be won
	if (bWaitsForBoss && Round.Crowd()->Boss()) return false;
	return Round.Crowd()->Alive() <= FMath::FloorToInt(Round.SurfersInWave() * Num("NonstopShareLeft"));
}

void FNonstop::Wait(bool bLong)
{
	Seconds = Whole = FMath::Max(double(Num(bLong ? "NonstopFirstSeconds" : "NonstopNextSeconds")), 0.0);
	if (bLong) { LastResume = LastRide = -1000.; Riders = 0; }
}

void FNonstop::Resume(double Now, bool bLeftBuild)
{
	LastResume = Now;
	if (!bLeftBuild) return;
	Seconds = FMath::Max(Seconds, double(Num("NonstopAfterBuild")));
	Whole = FMath::Max(Whole, Seconds);
}

bool FNonstop::CanSendRiders(double Now) const
{
	return Now - LastResume >= Num("SurfQuiet") && Now - LastRide >= Num("SurfInterval");
}

bool FNonstop::Advance(ARoundGame& Round, float Dt)
{
	if (!Runs(Round) || !Round.CanStartWave()) return false;
	const double Was = Seconds;
	Seconds = FMath::Max(Seconds - double(Dt), 0.0);
	// The last three seconds can be heard.
	if (Seconds > 0.0 && Seconds < 3.0 && (Was >= 3.0 || FMath::CeilToInt(Was) != FMath::CeilToInt(Seconds))) Round.Noise2D("Click");
	return Seconds <= 0.0;
}
