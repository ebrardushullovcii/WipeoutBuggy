// What must always be true in a round. Whoever breaks a rule here has found a bug.
#include "RoundRules.h"
#include "BuggyPawn.h"
#include "EngineUtils.h"
#include "MapActors.h"
#include "RoundGame.h"
#include "TowerActor.h"

TArray<FString> FRoundRules::Check(const ARoundGame& Round, const ABuggyPawn& Car, float Seconds)
{
	TArray<FString> Out;
	const auto Broken = [this, &Out](FName Rule, const FString& Words) { if (!Said.Contains(Rule)) { Said.Add(Rule); Out.Add(Words); } };
	const ACrowd* Crowd = Round.Crowd();
	if (!Crowd || Round.IsOver()) { Empty = Off = 0.f; return Out; }

	// ---- the car
	const FVector At = Car.GetActorLocation();
	if (At.ContainsNaN()) Broken("CarNowhere", TEXT("The car's place isn't a number any more"));
	else if (TActorIterator<ADriveMap> It(Round.GetWorld()); It)
	{
		// The game puts the car back by itself. Only a car that stays out there is a bug.
		const bool bOut = At.X < It->PlayMin.X || At.Y < It->PlayMin.Y || At.X > It->PlayMax.X || At.Y > It->PlayMax.Y || At.Z < It->PlayMin.Z;
		Off = bOut ? Off + Seconds : 0.f;
		if (Off > 5.f) Broken("CarOffMap", TEXT("The car has been outside of the map for 5 seconds"));
	}
	if (!FMath::IsFinite(Round.CarHealth()) || Round.CarHealth() < -0.01f || Round.CarHealth() > Round.CarMax() * 1.001f + 0.01f) Broken("CarHealth", FString::Printf(TEXT("The car's health is %.1f of %.1f"), Round.CarHealth(), Round.CarMax()));

	// ---- the round
	if (!FMath::IsFinite(Round.TankShare()) || Round.TankShare() < -0.001f || Round.TankShare() > 1.001f) Broken("TankHealth", FString::Printf(TEXT("The tank is at %.1f%%"), Round.TankShare() * 100.f));
	// Clamantha gives credit, and the debt stays even if she is sold afterward.
	const bool bCredit = Round.bUsedCredit || Round.AllTowers().ContainsByPredicate([](const ATowerActor* T) { return T && T->Info && T->Info->Name == "Bank"; });
	if (Round.Xp < 0 && !bCredit) Broken("Xp", FString::Printf(TEXT("There are %d XP"), Round.Xp));
	float Sum = 0.f;
	for (const TPair<FString, float>& X : Round.News.TankBy) Sum += X.Value;
	if (FMath::Abs(Sum - Round.News.TankLost) > 1.f + Round.News.TankLost * 0.02f) Broken("TankSum", FString::Printf(TEXT("The tank lost %.0f, but all who did it add up to %.0f"), Round.News.TankLost, Sum));
	Empty = Round.GetPhase() == ERoundPhase::Fighting && !Round.QueueLeft() && !Crowd->Alive() ? Empty + Seconds : 0.f;
	if (Empty > 20.f) Broken("WaveHangs", FString::Printf(TEXT("Wave %d goes on for 20 seconds with nobody left"), Round.Wave()));

	// ---- the surfers
	const double Clock = Crowd->Clock();
	TMap<int32, FStill> Next;
	Next.Reserve(Crowd->Surfers.Num());
	for (const FSurfer& S : Crowd->Surfers)
	{
		if (S.bDead || S.bOurs || !S.Info) continue;
		if (S.Pos.ContainsNaN()) { Broken("SurferNowhere", FString::Printf(TEXT("The place of a %s isn't a number any more"), *S.Info->Name.ToString())); continue; }
		const float WithArmour = S.MaxHealth * (1.f + Crowd->Special.Armour(S));
		if (!FMath::IsFinite(S.Health) || S.Health > WithArmour * 1.001f + 0.01f) Broken("SurferHealth", FString::Printf(TEXT("A %s has %.1f of %.1f health"), *S.Info->Name.ToString(), S.Health, WithArmour));
		// Walking, and nothing slows, stops, holds or distracts this one, and no job of their own keeps them where they are. Then it has to get somewhere.
		const bool bFreeToGo = ACrowd::IsWalking(S) && !S.Info->bBoss && !S.Lure && !Crowd->Special.AtWork(S) && !S.IsSlowed(Clock) && Clock >= S.StopUntil && Clock >= S.FrozenUntil && Clock >= S.HoldUntil && Clock >= S.HeldUntil && Clock >= S.WrongUntil && Clock >= S.DizzyUntil && S.BackLeft <= 0.f && ACrowd::SpeedScale > 0.2f;
		if (!bFreeToGo) continue;
		const FStill* Was = Still.Find(S.Id);
		FStill Is = Was && FVector2f::Distance(Was->At, S.Flat()) < 200.f ? *Was : FStill{ S.Flat(), 0.f };
		Is.Time += Seconds;
		if (Is.Time > 15.f) Broken("SurferStuck", FString::Printf(TEXT("A %s has been standing at %.0f, %.0f for 15 seconds without a reason"), *S.Info->Name.ToString(), S.Pos.X / 100.f, -S.Pos.Y / 100.f));
		Next.Add(S.Id, Is);
	}
	Still = MoveTemp(Next);
	return Out;
}
