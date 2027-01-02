// The big moves of Road Trip's bosses, and the moment after them. Each boss has one or two that nobody else has, and each has its own answer with the car: out of the ring, between the rows, round behind his back.
// After a big move he is open for a few seconds. Weapons hurt him more then, and a car that rams him takes a good piece of his health. That's how a fight is won.
#include "TripFoes.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "TripBook.h"
#include "RoadTrip.h"
#include "TripGround.h"
#include "TripSettings.h"
#include "TripSound.h"

namespace
{
	/** Beats and seconds between them, how many more beats an angry boss has, and whether he stands still for it. */
	struct FPattern { int32 Beats; float Every; int32 More; bool bStands; };
	const FPattern* PatternOf(FName Act)
	{
		static const TMap<FName, FPattern> All = {
			{ "Donuts", { 2, 1.35f, 1, false } }, { "Fins", { 2, 1.3f, 1, false } }, { "Rows", { 3, 1.25f, 1, false } }, { "Swing", { 2, 1.2f, 1, true } }, { "Bombs", { 3, 1.05f, 1, false } },
			{ "Pincers", { 2, 1.15f, 1, false } }, { "Carousel", { 1, 6.2f, 0, true } }, { "Clock", { 14, .27f, 3, true } }, { "Ripples", { 4, .6f, 2, true } },
			{ "Claw", { 1, 1.7f, 1, true } }, { "Gust", { 1, 4.4f, 0, false } }, { "Hook", { 1, 3.2f, 1, false } },
			{ "RedLight", { 1, 3.1f, 1, true } }, { "Snap", { 2, 1.5f, 1, true } } };
		return All.Find(Act);
	}
	constexpr float GustWarn = 1.3f, GustBlows = 2.9f, GustPush = 1250.f, HookWarn = 1.15f, HookLong = 4600.f, HookWide = 170.f, HookPulls = 1.9f;
	float Angle(const FVector2f& V) { return FMath::Atan2(V.Y, V.X); }
	FVector2f Along(float A) { return FVector2f(FMath::Cos(A), FMath::Sin(A)); }
}

bool FTripFoes::IsPattern(FName Act) { return PatternOf(Act) != nullptr; }
bool FTripFoes::Stands(FName Act) { const FPattern* P = PatternOf(Act); return P && P->bStands; }

void FTripFoes::Beat(ARoadTrip& Trip, FSurfer& S, FTripBoss& B, int32 i)
{
	using EKind = FTripDanger::EKind;
	const FVector2f Here = Soon(Trip, 0.f), Drive = Soon(Trip, 1.f) - Here, To = Here - S.Flat();
	const FVector2f F = Drive.SizeSquared() > 250.f * 250.f ? Drive.GetSafeNormal() : -To.GetSafeNormal(), Side(-F.Y, F.X);
	const FName By = S.Info->Name;
	const float Warn = TripSettings::Warning;
	TripSound::Warns(Trip, S, B.Act, i);
	if (B.Act == "Donuts")
	{
		// Out of the ring or into its middle. Then the middle goes.
		if (i % 2 == 0)
		{
			if (i == 0) B.Aim = Soon(Trip, .8f);
			Mark(Trip, EKind::Donut, B.Aim, 2100.f, 1.6f, 12.f, By, S.Id).Length = 850.f;
		}
		else Mark(Trip, EKind::Circle, B.Aim, 1050.f, 1.35f, 12.f, By, S.Id).Kick = 600.f;
	}
	else if (B.Act == "Fins" || B.Act == "Rows")
	{
		// Lanes side by side with room between them. The next ones come where the gaps were.
		const bool bAcross = B.Act == "Fins";
		const FVector2f Way = bAcross ? Side : F, Next = bAcross ? F : Side, Middle = Soon(Trip, 1.2f * Warn);
		for (int32 k = -2; k <= 2; ++k)
			Lane(Trip, Middle + Next * (k * 1080.f + (i % 2 ? 540.f : 0.f)) - Way * 2700.f, Way, 5400.f, 240.f, 1.25f, By, S.Id).Damage = 10.f;
	}
	else if (B.Act == "Swing")
	{
		// One half in front of him, then the other one.
		const FVector2f Way = i % 2 ? -B.Way : To.GetSafeNormal();
		B.Way = Way;
		FTripDanger& D = Mark(Trip, EKind::Cone, S.Flat(), 2700.f, 1.15f, 14.f, By, S.Id);
		D.Way = Way; D.Length = 1.35f; D.Kick = 800.f;
	}
	else if (B.Act == "Bombs")
	{
		// A row across the road with one gap in it.
		const float Flight = 1.6f;
		const FVector2f Middle = Soon(Trip, Flight * Warn);
		const int32 Gap = Trip.Dice.RandRange(-2, 2), Half = B.Phase ? 0 : 1;
		for (int32 k = -5; k <= 5; ++k) if (k < Gap - Half || k > Gap + 1)
			Throw(Trip, S.Pos + FVector(0, 0, 250), Middle + Side * ((k - .5f) * 520.f), Flight, 290.f, 10.f, By, S.Id);
	}
	else if (B.Act == "Pincers")
	{
		// An X over the place where the car is going, then a plus.
		const FVector2f Middle = Soon(Trip, 1.15f * Warn);
		for (int32 k = 0; k < 2; ++k)
		{
			const FVector2f Way = Along(Angle(F) + (i % 2 ? .1f : UE_PI / 4.f) + k * UE_PI / 2.f);
			Lane(Trip, Middle - Way * 3000.f, Way, 6000.f, 250.f, 1.2f, By, S.Id).Damage = 11.f;
		}
	}
	else if (B.Act == "Carousel")
	{
		// Three arms go round him. Drive round with them, or stay far away.
		const float Turn = Trip.Dice.FRand() < .5f ? -1.f : 1.f;
		for (int32 k = 0; k < 3; ++k)
		{
			FTripDanger& D = Lane(Trip, S.Flat(), Along(Angle(To) + UE_PI / 3.f + k * UE_TWO_PI / 3.f), 3000.f, 170.f, 1.3f, By, S.Id);
			D.Damage = 10.f; D.Turns = Turn * (.5f + .12f * B.Phase); D.Ends = D.Lands + 4.6;
		}
	}
	else if (B.Act == "Clock")
	{
		// The hand starts behind him and comes round. Stay ahead of it, or get out of its reach.
		if (i == 0) { if (!B.SecondHalf.bRewound) B.Spin = Trip.Dice.FRand() < .5f ? -1.f : 1.f; B.Way = -To.GetSafeNormal(); }
		FTripDanger& D = Mark(Trip, EKind::Cone, S.Flat(), 2900.f, .95f, 11.f, By, S.Id);
		D.Way = Along(Angle(B.Way) + B.Spin * i * .5f); D.Length = .25f;
	}
	else if (B.Act == "Gust")
	{
		// His big fan. It blows the car at a strip along the road, and whoever steers against it stays off.
		const float Hand = Trip.Dice.FRand() < .5f ? -1.f : 1.f;
		B.Way = Side * Hand;
		FTripDanger& D = Lane(Trip, Here + B.Way * 1600.f - F * 1500.f, F, 11000.f, 520.f, GustWarn, By, S.Id);
		D.Damage = 9.f; D.Turns = .0001f; D.Ends = D.Lands + GustBlows * Warn;
		Trip.Noise("FanGust", S.Pos);
		if (Openings < 4) Trip.Say(TEXT("Wind!   /   Steer against it"), true);
	}
	else if (B.Act == "Hook")
	{
		// A line with a hook on it, straight at the car.
		B.Aim = S.Flat(); B.Way = (Soon(Trip, HookWarn * Warn * .8f) - S.Flat()).GetSafeNormal();
		Lane(Trip, B.Aim, B.Way, HookLong, HookWide, HookWarn, By, S.Id);
		Trip.Noise("CaptainSwitch", S.Pos);
	}
	else if (B.Act == "Ripples")
	{
		// Ring after ring, from him outward, and from the third act on back in again.
		const int32 Ring = i < 4 ? i : 7 - i;
		if (Ring == 0) Mark(Trip, EKind::Circle, S.Flat(), 720.f, 1.2f, 11.f, By, S.Id);
		else Mark(Trip, EKind::Donut, S.Flat(), (Ring + 1) * 720.f, 1.2f, 11.f, By, S.Id).Length = Ring * 720.f;
	}
	else if (B.Act == "Claw")
	{
		// The big claw hangs over the car and comes along, then it stops and drops. TripShowsNew.cpp draws it.
		FTripDanger& D = Mark(Trip, EKind::Circle, Soon(Trip, .4f), 420.f, 2.2f, 14.f, By, S.Id);
		D.Kick = 1100.f; D.bFollows = true;
		Trip.Noise("CaptainSwitch", S.Pos);
	}
	else if (B.Act == "RedLight")
	{
		// Red: whoever still drives when it ends has to pay. TripShowsNew.cpp hangs the light over the street.
		FTripDanger& D = Mark(Trip, EKind::Circle, Here, 560.f, 2.1f, 15.f, By, S.Id);
		D.Kick = 500.f; D.bStill = true;
		Trip.Say(TEXT("RED LIGHT!   /   Brake, or be in the air"), true);
		Trip.Noise("CaptainSwitch", S.Pos);
	}
	else if (B.Act == "Snap")
	{
		// He stretches after the car like a rubber band, then lets go.
		FTripDanger& D = Lane(Trip, S.Flat(), To.GetSafeNormal(), FMath::Min(To.Size() + 1800.f, 6500.f), 260.f, 1.7f, By, S.Id);
		D.Damage = 13.f; D.Kick = 900.f; D.bFollows = true;
	}
}

/** The wind of the kite captain's fan: streaks first, then it pushes the car and everybody small. */
void FTripFoes::Blow(ARoadTrip& Trip, const FTripBoss& B, float Time, float Dt)
{
	const float Warn = TripSettings::Warning, Strong = FMath::Clamp((Time - GustWarn * Warn * .5f) / (GustWarn * Warn * .5f), 0.f, 1.f) * FMath::Clamp(((GustWarn + GustBlows) * Warn - Time) * 3.f, 0.f, 1.f);
	const FVector2f Here = Soon(Trip, 0.f), Side(-B.Way.Y, B.Way.X);
	for (int32 i = 0; i < 16; ++i)
	{
		const float Run = FMath::Frac(Time * (.9f + .05f * (i % 5)) + i * .37f), Off = ((i * 7) % 16 - 7.5f) * 330.f;
		const FVector2f P = Here + Side * Off + B.Way * (Run * 4400.f - 2200.f), Q = P + B.Way * (260.f + 380.f * Strong);
		Trip.Effects->Beam(FVector(P.X, P.Y, Trip.FloorAt(P) + 90.f + 40.f * (i % 4)), FVector(Q.X, Q.Y, Trip.FloorAt(Q) + 90.f + 40.f * (i % 4)), 9.f + 9.f * Strong, FLinearColor(.75f, .95f, 1.f), .7f * FMath::Sin(Run * UE_PI));
	}
	if (Strong <= 0.f) return;
	// The side of a car catches all of it. With the nose turned a bit into the wind hardly anything is left.
	const FVector Nose = Trip.Buggy->GetActorForwardVector();
	const float Into = -float(Nose.X * B.Way.X + Nose.Y * B.Way.Y);
	Trip.Buggy->Knock(FVector(B.Way.X, B.Way.Y, 0.) * (GustPush * Strong * FMath::GetMappedRangeValueClamped(FVector2f(0.f, .4f), FVector2f(1.f, .1f), Into) * Dt));
	for (FSurfer& O : Trip.Surfers->Surfers) if (!O.bDead && !O.Info->bBoss && !O.bSwinging && FVector2f::Distance(O.Flat(), Here) < 4500.f) { O.Pos.X += B.Way.X * 420.f * Strong * Dt; O.Pos.Y += B.Way.Y * 420.f * Strong * Dt; }
}

/** The kite captain's hook. Once it has the car it pulls it over to him and then lifts it, unless a boost tears it off. */
void FTripFoes::Reel(ARoadTrip& Trip, FSurfer& S, FTripBoss& B, float Time, float Dt)
{
	const float Warn = TripSettings::Warning, Lands = HookWarn * Warn;
	ABuggyPawn& Car = *Trip.Buggy;
	const FVector2f Here = Soon(Trip, 0.f);
	const FVector Hand = S.Pos + FVector(0, 0, 200), Roof = Car.GetActorLocation() + FVector(0, 0, 90);
	if (Time < Lands) { B.Roped = 0.; return; }
	if (Time - Dt < Lands)
	{
		const FVector2f To = Here - B.Aim;
		const float Ahead = FVector2f::DotProduct(To, B.Way), Off = FMath::Abs(To.X * B.Way.Y - To.Y * B.Way.X);
		const bool bHas = Ahead > 0.f && Ahead < HookLong && Off < HookWide + 110.f && Roof.Z - Trip.FloorAt(Here) < 380.f;
		if (bHas) { B.Roped = 1.; Trip.Noise("CaptainHit", Roof); Trip.Say(TEXT("Hooked!   /   Boost to tear loose"), true); Car.Shake(.4f); }
	}
	if (B.Roped <= 0.)
	{
		// Missed: the line lies there for a moment.
		if (const float Left = 1.f - (Time - Lands) / .35f; Left > 0.f) { const FVector2f End = B.Aim + B.Way * (HookLong * Left); Trip.Effects->Beam(Hand, FVector(End.X, End.Y, Trip.FloorAt(End) + 60.f), 12.f, FLinearColor::White, .5f); }
		return;
	}
	const FVector2f Pull = (S.Flat() - Here).GetSafeNormal();
	if (Car.GetState().bBoosting)
	{
		B.Roped = 0.; S.Lift = 0.f; Trip.Meta.Count("HooksTorn", 1.f);
		Trip.Effects->Burst(Roof, 24, 1.1f, FLinearColor::White, FLinearColor(.35f, .92f, 1.f), .6f);
		Trip.Noise("CaptainFalls", Hand); Trip.TakeStars(4, 0); Trip.Say(TEXT("Torn loose!   /   +4 XP"), true);
		if (TripSettings::bChallenges && FTripBook::Get().IsOpen("Feature", "LineDancer")) { B.Act = NAME_None; B.Time = 0.f; Opens(Trip, S, B); }
		return;
	}
	Trip.Effects->Beam(Hand, Roof, 14.f, FLinearColor(1.f, .95f, .8f), .8f);
	Car.Knock(FVector(Pull.X, Pull.Y, 0.) * (1150.f * Dt));
	if (Time < Lands + HookPulls * Warn - .05f) return;
	// Up you go.
	B.Roped = 0.;
	const FVector V = Car.GetState().Velocity;
	Car.Toss(FVector(V.X * .4 + Pull.X * 500., V.Y * .4 + Pull.Y * 500., 950.));
	Hit(Trip, 10.f, S.Info->Name, S.Flat());
}

/** Runs the boss's big move. True once it's over. */
bool FTripFoes::Pattern(ARoadTrip& Trip, FSurfer& S, FTripBoss& B, float Dt)
{
	const FPattern& P = *PatternOf(B.Act);
	const float Warn = TripSettings::Warning, Every = P.Every * (B.Act == "Clock" ? 1.f : Warn);
	const int32 Beats = P.Beats + P.More * B.Phase;
	while (B.State < Beats && B.Time >= .25f + B.State * Every) { Beat(Trip, S, B, B.State); ++B.State; }
	if (B.Act == "Donuts" && B.State > 0)
	{
		// He drives the ring himself.
		const FVector2f Out = S.Flat() - B.Aim;
		const float A = Angle(Out) + 1.9f * Dt;
		const FVector2f Goal = B.Aim + Along(A) * FMath::FInterpTo(Out.Size(), 1500.f, Dt, 3.f), Go = Goal - S.Flat();
		Walk(Trip, S, Go.GetSafeNormal(), Go.Size() / FMath::Max(Dt, .001f), Dt);
	}
	if (B.Act == "Gust" && B.State > 0) Blow(Trip, B, B.Time - .25f, Dt);
	if (B.Act == "Hook" && B.State > 0) Reel(Trip, S, B, B.Time - .25f - (B.State - 1) * Every, Dt);
	Trip.Surfers->Play(S, B.State < Beats ? ESurferClip::SpecialLoop : ESurferClip::Attack);
	return B.State >= Beats && B.Time > .25f + (Beats - 1) * Every + (B.Act == "Carousel" ? 6.1f : B.Act == "Gust" ? GustWarn + GustBlows + .1f : B.Act == "Hook" ? HookWarn + HookPulls + .1f : 1.35f) * Warn;
}

void FTripFoes::Opens(ARoadTrip& Trip, FSurfer& S, FTripBoss& B)
{
	if (TripSettings::BossOpen <= 0.f) return;
	B.Open = TripSettings::BossOpen - .3f * B.Phase;
	S.Lift = 0.f; S.bUnder = false; S.Boss.Act = EBossAct::None;
	S.StopUntil = Trip.Surfers->Clock() + B.Open; S.StopClip = ESurferClip::Dazed;
	Trip.Surfers->Wear(S, 2.f, B.Open);
	if (++Openings <= 3) Trip.Say(S.Info->DisplayName + TEXT(" is worn out   /   Ram him now!"), true);
	TripSound::Near(Trip, "TripBossOpen", S.Pos);
}

void FTripFoes::Rammed(ARoadTrip& Trip, FSurfer& S, FTripBoss& B)
{
	ACrowd& C = *Trip.Surfers;
	ABuggyPawn& Car = *Trip.Buggy;
	const bool bBoost = Car.GetState().bBoosting;
	const float Piece = S.MaxHealth * TripSettings::BossRam * Trip.Meta.BossRam() * (bBoost ? 1.35f : 1.f) / FMath::Max(B.Lasts * .6f, 1.f);
	const FVector2f Out = (S.Flat() - Soon(Trip, 0.f)).GetSafeNormal();
	B.Open = 0.f; ++B.Rams;
	S.Worn = 1.f; S.WornUntil = 0.; S.StopUntil = C.Clock() + .5; S.StopClip = ESurferClip::Hit;
	S.RammedUntil = C.Clock() + 1.5;
	S.Flash = 1.f;
	S.Pos += FVector(Out.X * 350., Out.Y * 350., 0.);
	S.Pos.Z = Trip.FloorAt(S.Flat());
	const bool bLast = B.bKneels || S.Health - Piece <= 1.f;
	B.Act = NAME_None; B.Time = 0.f; B.Rest = 1.2f;
	S.Health = FMath::Max(S.Health - Piece, 1.f); B.Health = S.Health;
	B.ByRam += Piece;
	// The car bounces back a little and keeps its health: this was the plan.
	const FVector V = Car.GetState().Velocity;
	Car.Toss(FVector(V.X * .35 - Out.X * 350., V.Y * .35 - Out.Y * 350., 330.));
	Car.Shake(.9f);
	Trip.Effects->Burst(S.Pos + FVector(0, 0, 150), 50, 1.9f, FLinearColor(1.f, .75f, .1f), FLinearColor(1.f, .95f, .7f), 1.f);
	Trip.Effects->Ring(S.Pos, 1100.f, FLinearColor(1.f, .75f, .1f), .5f);
	Trip.Splash(S.Pos, 2.f);
	TripSound::Near(Trip, "TripBossHit", S.Pos);
	Trip.TakeStars(4, 0);
	if (!bLast) Trip.Say(bBoost ? TEXT("BOOST HIT!") : TEXT("DIRECT HIT!"), true);
	if (bLast) C.Hurt(S, S.MaxHealth * 10.f, { INDEX_NONE, "Ram" });
}

/** What a boss does besides his moves: how tough he is against this car, whether he can be rammed right now, and the king's arena. */
void FTripFoes::Fight(ARoadTrip& Trip, FTripBoss& B, float Dt)
{
	ACrowd& C = *Trip.Surfers;
	FSurfer& S = *C.Find(B.Id);
	const double Clock = C.Clock();
	// His health fits what this car's weapons do to him, so a weak build gets there and a strong one still sees the fight. Only part of the difference goes: a better build always wins faster.
	B.Fought += Dt;
	if (TripSettings::BossLength > 0.f && B.Fought >= B.NextFit)
	{
		B.NextFit = B.Fought + 2.5f;
		// What they did in the last moments counts as much as everything before. He gets what it takes for the rest of the fight.
		const float Now = (B.Dealt - B.DealtAt) / FMath::Max(B.Fought - B.FitAt, .1f);
		B.Rate = FMath::Max(B.FitAt > 0.f ? FMath::Lerp(B.Rate, Now, .5f) : Now, 1e-4f * B.Born);
		B.DealtAt = B.Dealt; B.FitAt = B.Fought;
		const float Wants = TripSettings::BossLength * FMath::Max(B.Lasts * .68f, 1.f), Share = FMath::Max(S.Health / S.MaxHealth, .01f);
		const float Long = FMath::Clamp(Wants * FMath::Pow(B.Born / B.Rate / Wants, .3f), Wants * (B.Lasts > 2.f ? .9f : .65f), Wants * 1.15f);
		if (B.FitMost <= 0.f) B.FitMost = 3.f * FMath::Max(B.Rate * Long, S.MaxHealth);
		const float Full = FMath::Min(FMath::Lerp(S.MaxHealth, B.Rate * FMath::Max(Long - B.Fought, Long * Share * .6f) / Share, .7f), B.FitMost);
		S.MaxHealth = Full; S.Health = B.Health = Full * Share;
	}
	// The king doesn't fall to a stray shot. He goes down on his knees and waits for the car.
	if (B.Lasts > 2.f && TripSettings::BossOpen > 0.f && !B.bKneels && S.Health < S.MaxHealth * .05f)
	{
		B.bKneels = true; B.Kneeling = 0.f;
		Dangers.RemoveAll([&S](const FTripDanger& D) { return D.Owner == S.Id; });
		Trip.Say(S.Info->DisplayName + TEXT(" is on his knees   /   Finish it with the car!"), true);
		Trip.Noise2D("TripBossKneels");
	}
	if (B.bKneels)
	{
		B.Kneeling += Dt;
		B.Open = 1.f; S.Lift = 0.f; S.bUnder = false;
		S.StopUntil = Clock + .5; S.StopClip = ESurferClip::Dazed;
		S.Health = B.Health = FMath::Max(S.Health, S.MaxHealth * .05f);
		if (B.Kneeling > 25.f) { Rammed(Trip, S, B); return; }
	}
	if (B.Open > 0.f)
	{
		B.Open -= Dt;
		S.RammedUntil = FMath::Max(S.RammedUntil, Clock + .1); // the usual bump would cost the car something
		const bool bVan = S.Info->Name == "SurfVan";
		const float Gap = Trip.GapToCar(S.Pos);
		if (Gap < (bVan ? 540.f : 480.f) && Trip.Buggy->GetState().Velocity.Size2D() > 600. && FMath::Abs(Trip.Buggy->GetActorLocation().Z - S.Pos.Z) < 700.) { Rammed(Trip, S, B); return; }
		// Driven past while he was open: he stumbles ahead once more, so that a miss isn't the end of the chance.
		const FVector V = Trip.Buggy->GetState().Velocity;
		const bool bPast = V.Size2D() > 400. && FVector::DotProduct(S.Pos - Trip.Buggy->GetActorLocation(), V) < 0. && Gap > 1400.f;
		B.Behind = bPast ? B.Behind + Dt : 0.f;
		if (!B.bKneels && B.bAgain && B.Behind > .35f && TripSettings::BossAhead > 0.f)
		{
			B.bAgain = false; B.Open = 0.f;
			S.StopUntil = 0.; S.Worn = 1.f; S.WornUntil = 0.;
			B.bOpensNext = StartMove(Trip, S, B, "Leap");
			return;
		}
		// A golden spot that pulses: this is where to go.
		const float Pulse = float(FMath::Fmod(Clock * 1.6, 1.));
		const FVector At(S.Pos.X, S.Pos.Y, Trip.FloorAt(S.Flat()));
		Trip.Effects->Disc(At, 620.f, FLinearColor(1.f, .7f, .05f), .35f);
		Trip.Effects->Disc(At + FVector(0, 0, 5), 620.f * (1.f - Pulse), FLinearColor(1.f, .95f, .5f), .5f);
	}
	if (B.Court > 0.f) Court(Trip, B, Dt);
}

/** The king's arena. Neither of them leaves it before one of them has won. */
void FTripFoes::Court(ARoadTrip& Trip, FTripBoss& B, float Dt)
{
	ABuggyPawn& Car = *Trip.Buggy;
	const FVector2f Here = Soon(Trip, 0.f), Out = Here - B.Middle;
	const float Far = Out.Size();
	if (Far > B.Court + 2500.f) { B.Middle = Here; return; } // carried off by something bigger: the court follows
	if (Far > B.Court - 150.f)
	{
		const FVector2f In = -Out / FMath::Max(Far, 1.f);
		const FVector V = Car.GetState().Velocity;
		const float Against = FMath::Min(float(V.X) * In.X + float(V.Y) * In.Y, 0.f);
		if (Against < 0.f && Trip.Surfers->Clock() > B.Roped)
		{
			B.Roped = Trip.Surfers->Clock() + .5;
			Car.Toss(FVector(V.X - In.X * Against * 1.6 + In.X * 500., V.Y - In.Y * Against * 1.6 + In.Y * 500., 260.));
			Trip.Noise("PersonalWave", Car.GetActorLocation(), .6f);
			Trip.Say(TEXT("Nobody leaves the king's court"), true);
		}
	}
	const int32 Many = 40;
	FVector Was;
	for (int32 i = 0; i <= Many; ++i)
	{
		const FVector2f P = B.Middle + Along(i * UE_TWO_PI / Many) * B.Court;
		const FVector Is(P.X, P.Y, Trip.FloorAt(P));
		if (i)
		{
			Trip.Effects->Beam(Was + FVector(0, 0, 150), Is + FVector(0, 0, 150), 34.f, FLinearColor(1.f, .7f, .08f), .9f);
			Trip.Effects->Beam(Was + FVector(0, 0, 70), Is + FVector(0, 0, 70), 20.f, FLinearColor(.95f, .1f, .25f), .5f);
		}
		if (i % 2 == 0) Trip.Effects->Beam(Is, Is + FVector(0, 0, 230), 30.f, FLinearColor(1.f, .9f, .6f), .6f);
		Was = Is;
	}
}
