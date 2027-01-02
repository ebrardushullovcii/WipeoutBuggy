#include "TripSets.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripSettings.h"
#include "TripSound.h"
#include "TripTables.h"

namespace
{
	TArray<FTripSet> Sets;
	TMap<FName, TArray<int32>> Where;
	bool bRead = false;

	void ReadSets()
	{
		Sets.Reset(); Where.Reset();
		TripTables::Read(TEXT("trip_sets.csv"), [](const FDataRow& R)
		{
			FTripSet S;
			S.Name = FName(*R.Cells[0]); S.Title = R.Text("DisplayName");
			S.Color = FLinearColor(FColor::FromHex(R.Text("Color")));
			S.What[0] = R.Text("At2"); S.What[1] = R.Text("At4"); S.What[2] = R.Text("At6");
			TArray<FString> Names;
			R.Text("Members").ParseIntoArray(Names, TEXT(" "));
			for (const FString& N : Names) { S.Members.Add(FName(*N)); Where.FindOrAdd(FName(*N)).Add(Sets.Num()); }
			Sets.Add(S);
		});
		bRead = Sets.Num() > 0; // see TripCards.cpp: an empty answer isn't kept
	}

	FVector2f Nose(const ABuggyPawn& Car)
	{
		const FVector V = Car.GetState().Velocity, D = V.SizeSquared2D() > 400. * 400. ? V : Car.GetActorForwardVector();
		return FVector2f(D.X, D.Y).GetSafeNormal();
	}
	constexpr float BreakerPace = 2600.f, BreakerWide = 620.f;
}

const TArray<FTripSet>& FTripSets::All() { if (!bRead) ReadSets(); return Sets; }
void FTripSets::Reload() { ReadSets(); }
const FTripSet* FTripSets::Find(FName Set) { return All().FindByPredicate([Set](const FTripSet& S) { return S.Name == Set; }); }
const TArray<int32>& FTripSets::Of(FName Card)
{
	All();
	static const TArray<int32> None;
	const TArray<int32>* Found = Where.Find(Card);
	return Found ? *Found : None;
}

int32 FTripSets::Has(FName Set) const { return Has(All().IndexOfByPredicate([Set](const FTripSet& S) { return S.Name == Set; })); }
int32 FTripSets::Tier(FName Set) const { return TierOf(Has(Set)); }
bool FTripSets::IsOf(FName Card, FName Set) const { const TArray<int32>& In = Of(Card); return In.ContainsByPredicate([Set](int32 i) { return Sets[i].Name == Set; }); }

int32 FTripSets::Leading() const
{
	int32 Best = INDEX_NONE;
	for (int32 i = 0; i < Counts.Num(); ++i) if (Counts[i] >= 2 && (Best == INDEX_NONE || Counts[i] > Counts[Best])) Best = i;
	return Best;
}

bool FTripSets::IsNew(const ARoadTrip& Trip, const FTripMeta& Meta, FName Card) const
{
	const FLoadout& Load = Trip.Weapons->Load;
	return !Load.WeaponLevel(Card) && !Load.EffectLevel(Card) && !Meta.Stunt(Card) && !Meta.Souvenir(Card) && !Meta.Rule(Card);
}

void FTripSets::Recount(ARoadTrip& Trip, const FTripMeta& Meta)
{
	TArray<int32> Was = MoveTemp(Counts);
	Counts.Init(0, All().Num()); Real = Counts;
	const auto Add = [this](FName Card, int32 Many = 1) { for (const int32 i : Of(Card)) Counts[i] += Many; };
	const FLoadout& Load = Trip.Weapons->Load;
	for (const FCarried& C : Load.Weapons) { const FWeaponInfo* W = Load.Weapon(C.Name); Add(C.Name, W && W->bSuper ? 2 : 1); }
	for (const FCarried& C : Load.Effects) Add(C.Name);
	for (const TArray<FTripHas>* List : { &Meta.Stunted, &Meta.Souvenirs, &Meta.Rules }) for (const FTripHas& H : *List) Add(H.Name);
	for (int32 i = 0; i < Counts.Num(); ++i)
	{
		if (Sets[i].Name == Meta.CarSet()) ++Counts[i];
		Real[i] = Counts[i];
		if (Sets[i].Name == Meta.Badge) ++Counts[i];
		if (const int32* More = Extra.Find(Sets[i].Name)) Counts[i] += *More;
		const int32 Now = TierOf(Counts[i]);
		if (!TripSettings::bSets) Counts[i] = 0;
		else if (Was.IsValidIndex(i) && Now > TierOf(Was[i]))
		{
			Trip.Say(Sets[i].Title + FString::Printf(TEXT(" %d   /   "), Needs[Now - 1]) + Sets[i].What[Now - 1], true);
			TripSound::Play2D(Trip, "SetTier");
			Trip.Effects->Ring(Trip.Buggy->GetActorLocation(), 900.f, Sets[i].Color, .6f);
			Trip.Effects->Burst(Trip.Buggy->GetActorLocation() + FVector(0, 0, 150), 16, 1.2f, Sets[i].Color, FLinearColor::White);
		}
	}
}

void FTripSets::Put(TFunctionRef<void(FName, float)> Add) const
{
	if (Tier("Party")) Add("CritChance", .12f);
	if (Tier("Ram")) { Add("Ram", .6f); Add("DamageTaken", -.12f); }
	if (Tier("Speed")) Add("TopSpeed", .07f);
	if (Tier("Air") >= 3) Add("AirDamage", 1.f);
}

float FTripSets::More(const ARoadTrip& Trip, const FSurfer& S, FName Weapon) const
{
	float M = 1.f;
	const double Now = Trip.Surfers->Clock();
	if (const int32 T = Tier("Water"); T && (Now < S.WetUntil || S.IsSlowed(Now) || Now < S.FrozenUntil)) M *= T >= 3 ? 1.6f : 1.25f;
	if (Tier("Animals") && IsOf(Weapon, "Animals")) M *= 1.25f;
	if (Tier("Party") >= 3 && Now < S.StopUntil && S.StopClip == ESurferClip::Cheer) M *= 1.75f;
	return M;
}

void FTripSets::Hit(ARoadTrip& Trip, FSurfer& S, FName Weapon, float Damage)
{
	if (S.bDead) return;
	const double Now = Trip.Surfers->Clock();
	if (Tier("Water") && IsOf(Weapon, "Water")) S.WetUntil = FMath::Max(S.WetUntil, Now + 3.);
	if (Tier("Fire") && IsOf(Weapon, "Fire"))
	{
		S.Burn = FMath::Max(Now < S.BurnUntil ? S.Burn : 0.f, Damage * .3f);
		S.BurnUntil = FMath::Max(S.BurnUntil, Now + 3.); S.BurnBy = INDEX_NONE;
	}
}

void FTripSets::Beaten(ARoadTrip& Trip, const FSurfer& S)
{
	const double Now = Trip.Surfers->Clock();
	if (Tier("Fire") >= 2 && Now < S.BurnUntil && Pops.Num() < 24) Pops.Add({ S.Pos, S.MaxHealth, Now + .12 + .1 * Trip.Dice.FRand() });
	if (const int32 T = Tier("Weird"); T && Ghosts.Num() < 24 && Trip.Dice.FRand() < (T >= 3 ? .16f : .08f))
	{
		FSurfer* To = nullptr;
		for (FSurfer* O : Trip.Surfers->Gather(S.Flat(), 1400.f)) if (!O->bDead && O->Id != S.Id && (!To || O->Health > To->Health)) To = O;
		if (!To) return;
		const int32 Id = To->Id;
		ACrowd* Crowd = Trip.Surfers;
		const FVector Last = To->Pos;
		FFxShot Shot; Shot.From = S.Pos + FVector(0, 0, 100); Shot.To = Last; Shot.Flight = .55f; Shot.Arch = 380.f; Shot.Size = 70.f; Shot.Look = EFxLook::Snow; Shot.Trail = 5;
		Shot.Follow = [Crowd, Id, Last] { const FSurfer* O = Crowd->Find(Id); return O ? O->Pos + FVector(0, 0, 90) : Last; };
		Trip.Effects->Throw(Shot);
		Ghosts.Add({ Id, S.MaxHealth * .7f, .55f });
	}
}

/** Down the road from the nose: a lane that everybody in it feels. */
void FTripSets::Boom(ARoadTrip& Trip, FTripMeta& Meta, bool bFar)
{
	const ABuggyPawn& Car = *Trip.Buggy;
	const FVector At = Car.GetActorLocation();
	const FVector2f C(At.X, At.Y), Way = Nose(Car);
	const float Long = bFar ? 5600.f : 3800.f, Wide = bFar ? 560.f : 440.f;
	Meta.Stunts.Lane(Trip, Meta, C, Way, Long, Wide, 90.f, bFar ? .75f : .55f, "Speed", 900.f);
	const FLinearColor Color = Find("Speed") ? Find("Speed")->Color : FLinearColor::White;
	for (int32 i = 1; i <= (bFar ? 6 : 4); ++i)
	{
		const FVector2f P = C + Way * (Long * i / (bFar ? 6.f : 4.f));
		Trip.Effects->Ring(FVector(P.X, P.Y, Trip.FloorAt(P) + 40.f), Wide * (.55f + .1f * i), Color, .25f + .06f * i);
	}
	TripSound::PlayAt(Trip, "SetSpeedBoom", At);
	Trip.Buggy->Shake(.15f);
}

void FTripSets::Landed(ARoadTrip& Trip, FTripMeta& Meta, const FBuggyLanding& Touch)
{
	const int32 T = Tier("Air");
	if (!T || Touch.AirTime < .45f) return;
	const float Air = FMath::Min(Touch.AirTime, 3.f), Twice = T >= 3 ? 2.f : 1.f;
	const FVector At = Trip.Buggy->GetActorLocation();
	const FLinearColor Color = Find("Air") ? Find("Air")->Color : FLinearColor::White;
	Meta.Stunts.Bang(Trip, Meta, At, 7.f + 5.f * Air, 40.f * Twice * (1.f + Air), FMath::Min((.22f + .2f * Air) * Twice, 1.2f), "Air", Color, 700.f + 200.f * Air);
	Trip.Effects->Splash(At, 1.f + .5f * Air, EFxLook::Snow);
	TripSound::PlayAt(Trip, "SetAirSlam", At);
	if (T >= 2 && FMath::Abs(Touch.Flips) > .7f) { Trip.Weapons->FireNow(); FlipRush = 4.f; }
}

void FTripSets::Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt)
{
	// A card, a merge, a new car: whatever it was, twice a second is soon enough.
	if ((NextCount -= Dt) <= 0.f)
	{
		NextCount = .5f;
		const TArray<int32> Was = Counts;
		Recount(Trip, Meta);
		bool bNews = false;
		for (int32 i = 0; i < Counts.Num(); ++i) bNews |= TierOf(Counts[i]) != TierOf(Was.IsValidIndex(i) ? Was[i] : 0);
		if (bNews) Meta.Refresh(Trip);
	}
	ABuggyPawn& Car = *Trip.Buggy;
	ACrowd& Crowd = *Trip.Surfers;
	AFxField& Fx = *Trip.Effects;
	const FVector At = Car.GetActorLocation();
	const FVector2f C(At.X, At.Y);
	const double Now = Crowd.Clock();
	const bool bSomebody = Crowd.Alive() > 0;

	// ---- water: a breaker rolls down the road ahead
	if (const int32 T = Tier("Water"); T >= 2 && bSomebody && (NextBreaker -= Dt) <= 0.f)
	{
		NextBreaker = T >= 3 ? 5.f : 9.f;
		FBreaker B; B.Way = Nose(Car); B.At = C + B.Way * 500.f; B.Left = T >= 3 ? 1.9f : 1.5f;
		Breakers.Add(B);
		TripSound::PlayAt(Trip, "SetWaterWave", At);
	}
	for (int32 i = Breakers.Num() - 1; i >= 0; --i)
	{
		FBreaker& B = Breakers[i];
		B.At += B.Way * (BreakerPace + float(Car.GetState().Velocity.Size2D()) * .5f) * Dt;
		for (FSurfer* S : Crowd.Gather(B.At, BreakerWide))
		{
			const FVector2f To = S->Flat() - B.At;
			if (S->bDead || FMath::Abs(FVector2f::DotProduct(To, B.Way)) > 260.f || B.Had.Contains(S->Id)) continue;
			B.Had.Add(S->Id);
			S->WetUntil = FMath::Max(S->WetUntil, Now + 5.);
			Meta.Stunts.Hit(Trip, Meta, *S, 60.f, .5f, "Water", FVector(B.Way.X * 1100., B.Way.Y * 1100., 520.));
		}
		if ((B.Left -= Dt) <= 0.f) { Fx.Splash(FVector(B.At.X, B.At.Y, Trip.FloorAt(B.At)), 1.6f); Breakers.RemoveAt(i); }
	}

	// ---- fire: whoever burns goes off when beaten
	int32 Popped = 0;
	for (int32 i = Pops.Num() - 1; i >= 0 && Popped < 6; --i)
	{
		if (Now < Pops[i].When) continue;
		const FPop P = Pops[i];
		Pops.RemoveAtSwap(i); ++Popped;
		const bool bBig = Tier("Fire") >= 3;
		const float Wide = bBig ? 620.f : 430.f;
		for (FSurfer* S : Crowd.Gather(FVector2f(P.At.X, P.At.Y), Wide))
		{
			if (S->bDead) continue;
			if (bBig) { S->Burn = FMath::Max(Now < S->BurnUntil ? S->Burn : 0.f, P.Health * .12f); S->BurnUntil = FMath::Max(S->BurnUntil, Now + 2.5); S->BurnBy = INDEX_NONE; }
			Crowd.Hurt(*S, P.Health * (bBig ? .6f : .4f), { INDEX_NONE, "Fire" });
		}
		Fx.Burst(P.At + FVector(0, 0, 120), 7, .9f, FLinearColor(1.f, .32f, .03f), FLinearColor(1.f, .82f, .2f), 2.f);
		if (Popped == 1) TripSound::PlayAt(Trip, "SetFirePop", P.At);
		if (FVector::DistSquared2D(P.At, At) > FMath::Square(700.)) Fx.Ring(P.At, Wide, FLinearColor(1.f, .42f, .05f), .28f);
	}

	// ---- animals: feeding time
	const int32 Kills = Trip.News.Kills - KillsWas;
	KillsWas = Trip.News.Kills;
	Wild -= Dt; WildRest -= Dt;
	if (const int32 T = Tier("Animals"); T >= 2 && Wild <= 0.f)
	{
		WildKills += Kills;
		if (WildKills >= 60 && WildRest <= 0.f)
		{
			WildKills = 0; Wild = 5.f; WildRest = T >= 3 ? 10.f : 19.f;
			if (T >= 3) Trip.HealCar(Trip.MaxHealth * .05f);
			Trip.Say(TEXT("Feeding time!"));
			TripSound::Play2D(Trip, "SetAnimalsRush");
			Fx.Ring(At, 1100.f, Find("Animals")->Color, .5f);
			Fx.Confetti(At + FVector(0, 0, 180), 18);
		}
	}
	for (const FCarried& X : Trip.Weapons->Load.Weapons)
	{
		const float Rush = (Wild > 0.f && IsOf(X.Name, "Animals") ? 1.2f : 0.f) + (FlipRush > 0.f ? .6f : 0.f) + (&X == &Trip.Weapons->Load.Weapons[0] ? ARoadTrip::FirstHelp(X.Name, X.Level) : 0.f);
		FOwnPower* Own = Trip.Weapons->Load.Own.Find(X.Name);
		if (!Own && Rush > 0.f) Own = &Trip.Weapons->Load.Own.Add(X.Name);
		if (Own) Own->Rush = Rush;
	}
	FlipRush -= Dt;

	// ---- party: the beat drops
	if (const int32 T = Tier("Party"); T >= 2 && bSomebody && (NextBeat -= Dt) <= 0.f)
	{
		NextBeat = T >= 3 ? 7.f : 10.f;
		const float Wide = T >= 3 ? 2300.f : 1700.f;
		for (FSurfer* S : Crowd.Gather(C, Wide))
		{
			if (S->bDead || S->Info->bBoss) continue;
			S->StopUntil = FMath::Max(S->StopUntil, Now + (T >= 3 ? 2.4 : 1.8)); S->StopClip = ESurferClip::Cheer;
		}
		const FLinearColor Color = Find("Party")->Color;
		Fx.Ring(At, Wide, Color, .5f); Fx.Ring(At, Wide * .7f, FLinearColor(1.f, .85f, .2f), .35f);
		TripSound::PlayAt(Trip, "SetPartyBeat", At);
	}

	// ---- ramming: shock waves
	const int32 More = Trip.News.Rammed - RammedWas;
	RammedWas = Trip.News.Rammed;
	NextShock -= Dt; NextBossRam -= Dt;
	if (const int32 T = Tier("Ram"); T >= 2)
	{
		Rammed += More;
		if (Rammed >= 10 && NextShock <= 0.f)
		{
			Rammed = 0; NextShock = 1.2f;
			const FVector2f Way = Nose(Car);
			const FVector Ahead = At + FVector(Way.X, Way.Y, 0.) * 500.;
			Meta.Stunts.Bang(Trip, Meta, Ahead, T >= 3 ? 15.f : 10.f, 80.f, T >= 3 ? .8f : .55f, "Ram", Find("Ram")->Color, 1100.f);
			TripSound::PlayAt(Trip, "SetRamShock", At);
			Car.Shake(.2f);
			if (T >= 3) Trip.HealCar(Trip.MaxHealth * .015f);
		}
	}

	// ---- speed: a boom down the road
	const float Top = FMath::Max(Car.Tuning().TopSpeed, 1.f), Pace = float(Car.GetState().Velocity.Size2D()) * .01f;
	if (const int32 T = Tier("Speed"); T >= 2)
	{
		Fast = Pace > Top * .85f ? Fast + Dt : FMath::Max(0.f, Fast - Dt * 2.f);
		if (Fast >= (T >= 3 ? 1.5f : 3.f)) { Fast = 0.f; Boom(Trip, Meta, T >= 3); }
	}

	// ---- odd company: ghosts, and a whirl ahead of the car
	for (int32 i = Ghosts.Num() - 1; i >= 0; --i)
	{
		if ((Ghosts[i].Left -= Dt) > 0.f) continue;
		const FGhost G = Ghosts[i];
		Ghosts.RemoveAtSwap(i);
		if (FSurfer* S = Crowd.Find(G.To); S && !S->bDead) { Crowd.Hurt(*S, G.Damage * (S->Info->bBoss ? .5f : 1.f), { INDEX_NONE, "Weird" }); TripSound::PlayAt(Trip, "SetWeirdGhost", S->Pos); }
	}
	if (const int32 T = Tier("Weird"); T >= 2 && bSomebody && Whirl.Left <= 0.f && (NextWhirl -= Dt) <= 0.f)
	{
		NextWhirl = T >= 3 ? 8.f : 12.f;
		Whirl.At = C + Nose(Car) * (900.f + float(Car.GetState().Velocity.Size2D()) * .8f);
		Whirl.Left = 1.5f; Whirl.Wide = T >= 3 ? 2600.f : 1900.f;
		TripSound::PlayAt(Trip, "SetWeirdWhirl", FVector(Whirl.At.X, Whirl.At.Y, At.Z));
	}
	if (Whirl.Left > 0.f)
	{
		for (FSurfer* S : Crowd.Gather(Whirl.At, Whirl.Wide))
		{
			if (S->bDead || S->Info->bBoss || S->Mood == ESurferMood::Held) continue;
			const FVector2f To = Whirl.At - S->Flat();
			const float Far = To.Size();
			if (Far < 150.f) continue;
			const FVector2f Go = (To / Far + FVector2f(-To.Y, To.X) / Far * .35f) * FMath::Min(Far, 1900.f * Dt);
			S->Pos.X += Go.X; S->Pos.Y += Go.Y; S->Pos.Z = FMath::Max(S->Pos.Z, double(Trip.FloorAt(S->Flat())));
			S->StopUntil = FMath::Max(S->StopUntil, Now + .15);
		}
		if ((Whirl.Left -= Dt) <= 0.f)
		{
			const FVector Mid(Whirl.At.X, Whirl.At.Y, Trip.FloorAt(Whirl.At) + 60.f);
			Meta.Stunts.Bang(Trip, Meta, Mid, 9.f, 90.f, .75f, "Weird", Find("Weird")->Color, 950.f);
			Fx.Burst(Mid, 18, 1.5f, Find("Weird")->Color, FLinearColor(.5f, 1.f, .8f), 1.5f);
			TripSound::PlayAt(Trip, "SetWeirdPop", Mid);
		}
	}
}

void FTripSets::Draw(ARoadTrip& Trip) const
{
	for (const FBreaker& B : Breakers)
	{
		FFxWave W; W.At = FVector(B.At.X, B.At.Y, Trip.FloorAt(B.At)); W.Yaw = FMath::RadiansToDegrees(FMath::Atan2(B.Way.Y, B.Way.X));
		W.Size = 1.5f; W.Rise = FMath::Clamp(B.Left * 2.5f, .2f, 1.f);
		Trip.Effects->Wave(W);
	}
	if (Whirl.Left > 0.f && Find("Weird"))
	{
		const float U = 1.f - Whirl.Left / 1.5f;
		const FVector Mid(Whirl.At.X, Whirl.At.Y, Trip.FloorAt(Whirl.At) + 30.f);
		for (int32 i = 0; i < 3; ++i) Trip.Effects->Disc(Mid, FMath::Lerp(Whirl.Wide, 250.f, FMath::Frac(U * 2.f + i / 3.f)), Find("Weird")->Color, .16f);
	}
}
