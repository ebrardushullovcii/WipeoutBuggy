#include "TripSpecial.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripLadders.h"
#include "TripSettings.h"
#include "TripTables.h"

namespace
{
	const FLinearColor Blue(.22f, .72f, 1.f), Ice(.75f, .95f, 1.f), Gold(1.f, .82f, .15f), Pink(1.f, .35f, .75f), Violet(.62f, .35f, 1.f), Red(1.f, .25f, .08f), Mud(.45f, .9f, .35f);

	bool Line(FName Driver, TFunctionRef<void(const FDataRow&)> Do)
	{
		bool bFound = false;
		TripTables::Read(TEXT("trip_specials.csv"), [&](const FDataRow& R) { if (FName(*R.Cells[0]) == Driver) { bFound = true; Do(R); } });
		return bFound;
	}
}

FString FTripSpecial::Say(FName Driver)
{
	FString Out;
	Line(Driver, [&Out](const FDataRow& R) { Out = R.Text("DisplayName") + TEXT(": ") + R.Text("What"); });
	return Out;
}

void FTripSpecial::Start(FName Driver)
{
	*this = FTripSpecial();
	if (Line(Driver, [this](const FDataRow& R) { Title = R.Text("DisplayName"); What = R.Text("What"); Needs = FMath::Max(R.Num("Charge"), 1.f); })) Who = Driver;
	Charge = .35f; // so the first one comes early, while everything is still new
}

float FTripSpecial::More(const ARoadTrip& Trip, const FSurfer& S) const
{
	if (Left <= 0.f) return 1.f;
	if (Does == "Pinchy") return 2.5f;
	if (Does == "Brrnard" && (Trip.Surfers->Clock() < S.FrozenUntil || S.Info->bBoss)) return 1.6f;
	return 1.f;
}

bool FTripSpecial::Press(ARoadTrip& Trip, FTripMeta& Meta)
{
	if (!IsReady()) return false;
	++Used;
	Charge = 0.f; bTold = false; Every = 0.f; Drops.Reset();
	Does = FName();
	if (TripDriverRanks::Second(Trip, *this)) return true;
	Does = Who;
	if (Who == "Kevin")
	{
		static const FName Others[] = { "NanaNitro", "BigTuna", "DJCoconut", "CaptainCrumbs", "Pinchy", "ProfessorPuddle", "TinaTorque", "LuckyLou", "SirFloats", "Brrnard", "ScaredyCrow", "BellaForte", "CaptainJetlag", "AuntieGravity" };
		Does = Others[Trip.Dice.RandHelper(UE_ARRAY_COUNT(Others))];
	}
	FString Called = Title;
	Line(Does, [&](const FDataRow& R) { Lasts = R.Num("Lasts"); if (Does != Who) Called = R.Text("DisplayName"); });
	Left = Lasts;
	ABuggyPawn& Car = *Trip.Buggy;
	ACrowd& Crowd = *Trip.Surfers;
	AFxField& Fx = *Trip.Effects;
	FTripStunts& Hits = Meta.Stunts;
	const FVector At = Car.GetActorLocation();
	const FVector2f C(At.X, At.Y), Way = FVector2f(Car.GetActorForwardVector().X, Car.GetActorForwardVector().Y).GetSafeNormal();
	const double Now = Crowd.Clock();
	Trip.Say(Called + TEXT("!"), true);
	Trip.Noise2D("Trick");
	Car.Shake(.25f);

	if (Does == "NanaNitro") { Car.AddBoost(1.f); Fx.Ring(At, 900.f, Red, .4f); Fx.Splash(At, 1.6f, EFxLook::Heat); }
	else if (Does == "BigTuna")
	{
		Hits.Bang(Trip, Meta, At, 24.f, 220.f, 1.f, "Special", Blue, 1300.f);
		for (int32 i = 0; i < 8; ++i) { const float A = i * UE_PI * .25f; const FVector P = At + FVector(FMath::Cos(A), FMath::Sin(A), 0.) * 1300.; Fx.Splash(P, 1.5f); }
		Fx.Splash(At, 2.6f); Trip.Noise("CannonSplash", At, 1.4f, .6f);
	}
	else if (Does == "DJCoconut")
	{
		for (FSurfer* S : Crowd.Gather(C, 2800.f)) if (!S->bDead && !S->Info->bBoss) { S->StopUntil = FMath::Max(S->StopUntil, Now + Lasts); S->StopClip = ESurferClip::Cheer; }
		Fx.Ring(At, 2800.f, Pink, .7f); Fx.Ring(At, 1900.f, Gold, .5f); Fx.Confetti(At + FVector(0, 0, 200), 50);
	}
	else if (Does == "CaptainCrumbs")
	{
		for (FXpDrop& D : Trip.Drops) if (D.Fly < 0.f) { D.Fly = 0.f; D.FlyFrom = D.At; D.Pace = 1.6f; }
		Fx.Ring(At, 2600.f, Gold, .7f);
	}
	else if (Does == "Pinchy") { Fx.Ring(At, 1200.f, Gold, .5f); Fx.Burst(At + FVector(0, 0, 150), 24, 1.3f, Gold, Red, 2.f); }
	else if (Does == "ProfessorPuddle") { Fx.Ring(At, 3500.f, Mud, .8f); Fx.Splash(At, 2.f); }
	else if (Does == "TinaTorque")
	{
		Trip.HealCar(Trip.MaxHealth * .4f);
		Trip.Feel.SafeUntil = FMath::Max(Trip.Feel.SafeUntil, Now + Lasts);
		Fx.Ring(At, 700.f, Mud, .5f); Fx.Confetti(At + FVector(0, 0, 160), 30);
	}
	else if (Does == "LuckyLou")
	{
		const int32 Roll = Trip.Dice.RandHelper(3);
		bWild = Roll == 2; Left = bWild ? Lasts : 0.f;
		const FVector2f P = C + Way * 1400.f;
		const FVector There(P.X, P.Y, Trip.FloorAt(P));
		if (Roll == 0) { Trip.Chests->DropGold(There); Trip.Say(TEXT("Jackpot!   /   A golden chest right ahead"), true); }
		else if (Roll == 1) { Meta.Money.Burst(Trip, There, 30, 9.f); Trip.Say(TEXT("It's raining money!"), true); }
		else Trip.Say(TEXT("Wild weapons!   /   Everything fires more than twice as fast"), true);
		Fx.Confetti(At + FVector(0, 0, 180), 60);
	}
	else if (Does == "SirFloats") { Trip.Feel.SafeUntil = FMath::Max(Trip.Feel.SafeUntil, Now + Lasts); Fx.Ring(At, 900.f, Blue, .5f); }
	else if (Does == "Brrnard")
	{
		for (FSurfer* S : Crowd.Gather(C, 3200.f))
		{
			if (S->bDead) continue;
			if (S->Info->bBoss) { Crowd.Chill(*S, .6f, Lasts); continue; }
			S->StopUntil = FMath::Max(S->StopUntil, Now + Lasts); S->FrozenUntil = FMath::Max(S->FrozenUntil, Now + Lasts); S->StopClip = ESurferClip::Hit;
		}
		Fx.Ring(At, 3200.f, Ice, .8f); Fx.Splash(At, 2.2f, EFxLook::Snow);
	}
	else if (Does == "ScaredyCrow")
	{
		for (FSurfer* S : Crowd.Gather(C, 2600.f))
		{
			if (S->bDead) continue;
			const FVector2f Out = (S->Flat() - C).GetSafeNormal() * 820.f;
			Hits.Hit(Trip, Meta, *S, 90.f, .5f, "Special", FVector(Out.X, Out.Y, 620.));
			if (!S->bDead && !S->Info->bBoss) { Crowd.KnockDown(*S, FVector(Out.X, Out.Y, 520.)); S->StopUntil = FMath::Max(S->StopUntil, Now + 3.2); }
		}
		Fx.Ring(At, 2600.f, Violet, .6f); Trip.Noise("GlareHorn", At, 1.f, 1.3f);
	}
	else if (Does == "BellaForte")
	{
		Hits.Lane(Trip, Meta, C, Way, 6000.f, 900.f, 260.f, 1.3f, "Special", 1200.f);
		for (int32 i = 1; i <= 8; ++i) { const FVector2f P = C + Way * (750.f * i); Fx.Ring(FVector(P.X, P.Y, Trip.FloorAt(P) + 40.f), 500.f + 70.f * i, Pink, .2f + .07f * i); }
		Trip.Noise("PianoHighNote", At, 1.4f);
	}
	else if (Does == "CaptainJetlag")
	{
		Car.AddBoost(1.f);
		for (int32 i = 0; i < 9; ++i) { const float Side = i % 2 ? 420.f : -420.f; Drops.Add({ C + Way * (1700.f + 950.f * i) + FVector2f(-Way.Y, Way.X) * Side, .5f + .28f * i }); }
	}
	else if (Does == "AuntieGravity")
	{
		for (FSurfer* S : Crowd.Gather(C, 2800.f))
			if (!S->bDead && !S->Info->bBoss) { Crowd.KnockDown(*S, FVector(0., 0., 1500. + 300. * Trip.Dice.FRand())); S->StopUntil = FMath::Max(S->StopUntil, Now + Lasts); }
		Fx.Ring(At, 2800.f, Violet, .9f);
	}
	TripDriverRanks::Better(Trip, *this);
	return true;
}

void FTripSpecial::Step(ARoadTrip& Trip, FTripMeta& Meta, float Dt)
{
	if (Who.IsNone() || !TripSettings::bSpecials) return;
	const int32 Rams = Trip.News.Rammed - RammedWas;
	RammedWas = Trip.News.Rammed;
	ABuggyPawn& Car = *Trip.Buggy;
	AFxField& Fx = *Trip.Effects;
	const FVector At = Car.GetActorLocation();
	const FVector2f C(At.X, At.Y);
	if (Left <= 0.f)
	{
		Charge = FMath::Min(1.f, Charge + (Dt + FMath::Min(Rams, 6) * .12f) * TripSettings::SpecialRate * (1.f + Meta.Sum("SpecialCharge")) / Needs);
		if (Charge >= 1.f && !bTold) { bTold = true; Trip.Noise2D("RepairDone"); }
		if (Charge >= 1.f && (TripSettings::bSpecialAuto || Meta.Decide) && Trip.Surfers->Alive() > 30) Press(Trip, Meta);
	}
	for (int32 i = Drops.Num() - 1; i >= 0; --i)
	{
		FDrop& D = Drops[i];
		const bool bFalls = D.Wait > .45f;
		if ((D.Wait -= Dt) <= .45f && bFalls)
		{
			FFxShot Shot; Shot.To = FVector(D.At.X, D.At.Y, Trip.FloorAt(D.At)); Shot.From = Shot.To + FVector(-500., 0., 2600.); Shot.Flight = .45f; Shot.Arch = 0.f; Shot.Size = 130.f; Shot.Look = EFxLook::Heat;
			Fx.Throw(Shot);
		}
		if (D.Wait > 0.f) continue;
		const FVector P(D.At.X, D.At.Y, Trip.FloorAt(D.At));
		Drops.RemoveAt(i);
		Meta.Stunts.Bang(Trip, Meta, P, 8.5f, 160.f, .9f, "Special", Red, 1000.f);
		Fx.Splash(P, 1.6f, EFxLook::Heat); Trip.Noise("CannonSplash", P, 1.1f, .8f);
	}
	if (Left <= 0.f) return;
	Left -= Dt; Every -= Dt;
	if (Does == "NanaNitro") Car.AddBoost(Dt);
	else if (Does == "ProfessorPuddle" && Every <= 0.f)
	{
		Every = .4f;
		for (FSurfer* S : Trip.Surfers->Gather(C, 3500.f)) if (!S->bDead) { Trip.Surfers->Chill(*S, S->Info->bBoss ? .4f : .75f, 1.f); S->WetUntil = FMath::Max(S->WetUntil, Trip.Surfers->Clock() + 1.5); }
	}
	else if (Does == "SirFloats" && Every <= 0.f)
	{
		Every = .5f;
		Meta.Stunts.Bang(Trip, Meta, At, 7.5f, 40.f, .25f, "Special", Blue, 900.f);
	}
	else if (Does == "AuntieGravity" && Left <= 0.f)
	{
		Meta.Stunts.Bang(Trip, Meta, At, 28.f, 180.f, .85f, "Special", Violet, 300.f);
		Trip.Noise("CannonSplash", At, 1.3f, .5f); Car.Shake(.3f);
	}
}

void FTripSpecial::Draw(ARoadTrip& Trip) const
{
	if (Left <= 0.f) return;
	const FVector P = Trip.Buggy->GetActorLocation();
	const FVector At(P.X, P.Y, Trip.FloorAt(FVector2f(P.X, P.Y)) + 20.f);
	const float Out = FMath::Min(Left * 2.f, 1.f);
	if (Does == "ProfessorPuddle") Trip.Effects->Disc(At, 3500.f, Mud, .10f * Out);
	else if (Does == "SirFloats") Trip.Effects->Disc(At, 750.f, Blue, .22f * Out);
	else if (Does == "TinaTorque") Trip.Effects->Disc(At, 420.f, Mud, .22f * Out);
	else if (Does == "Pinchy") Trip.Effects->Disc(At, 380.f, Gold, .22f * Out);
}
