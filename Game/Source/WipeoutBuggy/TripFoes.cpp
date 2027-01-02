// What each kind of enemy does in Road Trip. The car is more than twice as fast as a crowd on foot, so hardly anybody runs after it: they cut it off, block it,
// throw things to where it will be, or climb aboard. Everything that hurts a lot shows first where it will hit.
#include "TripFoes.h"
#include "Arsenal.h"
#include "BossMoves.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "SmallSurprises.h"
#include "TripLaps.h"
#include "TripSettings.h"
#include "TripSound.h"
#include "TripSquads.h"

namespace TripWork
{
	FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
	FVector2f Side(const FVector2f& F) { return FVector2f(-F.Y, F.X); }
	bool IsDown(const ABuggyPawn& Car) { return Car.GetState().GroundedWheels > 0 || Car.GetState().AirTime < .15f; }
}
using namespace TripWork;

bool FTripDanger::Covers(const FVector2f& Where, float Margin) const
{
	const FVector2f To = Where - At;
	const float Far = To.Size();
	if (Kind == EKind::Circle) return Far < Radius + Margin;
	if (Kind == EKind::Donut) return Far < Radius + Margin && Far > Length - Margin;
	const float Along = FVector2f::DotProduct(To, Way), Aside = FMath::Abs(To.X * Way.Y - To.Y * Way.X);
	if (Kind == EKind::Cone) return Far < Radius + Margin && (Far < Margin || FMath::Atan2(Aside, Along) < Length + Margin / FMath::Max(Far, 200.f));
	return Kind == EKind::Lane && Along > -Margin && Along < Length + Margin && Aside < Radius + Margin;
}

bool FTripDanger::Reaches(const FVector2f& Where, double Clock, float Within, float Margin) const
{
	if (bDone || bToy || bStill || Clock > Ends) return false; // nobody gets away from a red light by driving
	const FVector2f To = Where - At;
	if (Kind == EKind::Front)
	{
		if (Clock + Within < Lands) return false;
		const float Far = To.Size();
		return Far < Radius + Margin && Far > Front(Clock) - Margin && Far < Front(Clock + Within) + Margin;
	}
	if (Clock + Within < Lands) return false;
	if (Turns != 0.f)
	{
		// Where the arm will be by then.
		FTripDanger Then = *this;
		Then.Way = Way.GetRotated(FMath::RadiansToDegrees(Turns * Within * .5f));
		return Then.Covers(Where, Margin);
	}
	return Covers(Where, Margin);
}

const TCHAR* FTripFoes::TwistName(ETripTwist Twist)
{
	static const TCHAR* Names[] = { TEXT(""), TEXT("Speedy"), TEXT("Giant"), TEXT("Bursting"), TEXT("Drumming"), TEXT("Fruit-throwing"), TEXT("Stomping"), TEXT("Ticking"), TEXT("Clinging") };
	return Names[int32(Twist)];
}

FLinearColor FTripFoes::TwistColor(ETripTwist Twist)
{
	static const FLinearColor Colors[] = { FLinearColor::White, FLinearColor(.1f, .8f, 1.f), FLinearColor(1.f, .75f, .1f), FLinearColor(.4f, 1.f, .2f), FLinearColor(1.f, .2f, .8f), FLinearColor(1.f, .35f, .1f), FLinearColor(.6f, .3f, 1.f), FLinearColor(1.f, .05f, .05f), FLinearColor(.95f, .95f, 1.f) };
	return Colors[int32(Twist)];
}

// ---------------------------------------------------------------- what they share

FTripMind& FTripFoes::Give(const FSurfer& S, ETripJob Job)
{
	FTripMind& M = Minds.FindOrAdd(S.Id);
	M.Job = Job; M.State = 0; M.Time = 0.f;
	return M;
}

bool FTripFoes::Keeps(const FSurfer& S) const
{
	if (TripSquads::Keeps(S)) return true;
	const FTripMind* M = Minds.Find(S.Id);
	return M && (M->Job == ETripJob::Link || M->Job == ETripJob::Run || M->Job == ETripJob::Steal || M->State != 0);
}

void FTripFoes::Tell(ARoadTrip& Trip, FName What, const TCHAR* Line)
{
	if (Told.Contains(What) || (Trip.BossId && Trip.Surfers->Find(Trip.BossId))) return; // the next one gets to say it
	Told.Add(What);
	Trip.Say(Line);
}

FVector2f FTripFoes::Soon(ARoadTrip& Trip, float Seconds) const
{
	const FVector P = Trip.Buggy->GetActorLocation(), V = Trip.Buggy->GetState().Velocity;
	return Flat(P) + Flat(V) * Seconds;
}

bool FTripFoes::Touches(ARoadTrip& Trip, const FSurfer& S, float Metres) const
{
	return IsDown(*Trip.Buggy) && FMath::Abs(Trip.Buggy->GetActorLocation().Z - S.Pos.Z) < 330. && Trip.GapToCar(S.Pos) < Metres * 100.f;
}

float FTripFoes::Spare(const ARoadTrip& Trip, float Damage)
{
	const double Clock = Trip.Surfers->Clock();
	// The king's fight is three times as long as the others.
	const float Full = (KingsCourt() ? .2f : .3f) * TripLaps::HitScale(Late(Trip));
	Leeway = FMath::Min(Full, Leeway + float(Clock - LeewayAt) * Full / 14.f);
	LeewayAt = Clock;
	Damage = FMath::Min(Damage, FMath::Max(Leeway, .02f) * Trip.MaxHealth);
	Leeway -= Damage / Trip.MaxHealth;
	return Damage;
}

bool FTripFoes::Hit(ARoadTrip& Trip, float Damage, FName By, const FVector2f& From, float Kick, const FSurfer* Who)
{
	const double Clock = Trip.Surfers->Clock();
	// One at a time. Two things that land together count once, so a mistake costs a bit of health and never the trip.
	if (Clock < HitRest || Damage <= 0.f) return false;
	HitRest = Clock + FMath::Max(.7f - .04f * Late(Trip), .3f);
	const float Was = Trip.Health;
	// The first boss teaches, the later ones hurt.
	if (const FEnemyInfo* Its = FGameData::Get().Enemies.Find(By); Its && Its->bBoss) Damage *= FMath::Min(.65f + .15f * Trip.BossCount, 1.3f);
	// Later minutes hit harder, but never as fast as the crowd's health grows.
	Damage *= TripSettings::Danger * (.72f + .078f * Trip.Heat()) * LateHits(Trip);
	Damage = Spare(Trip, Damage);
	HitFrom = From;
	Trip.HurtCar(Damage, TEXT("Trip ") + By.ToString(), Who);
	HitFrom = FVector2f::ZeroVector;
	Hurts.FindOrAdd(By) += Was - Trip.Health;
	ABuggyPawn& Car = *Trip.Buggy;
	Car.Shake(.6f);
	if (Kick > 0.f)
	{
		const FVector2f Out = (Flat(Car.GetActorLocation()) - From).GetSafeNormal() * Kick;
		const FVector V = Car.GetState().Velocity;
		Car.Toss(FVector(V.X * .45 + Out.X, V.Y * .45 + Out.Y, 260.));
	}
	Trip.Effects->Foam(Car.GetActorLocation(), 1.f);
	return true;
}

FTripDanger& FTripFoes::Mark(ARoadTrip& Trip, FTripDanger::EKind Kind, const FVector2f& At, float Radius, float Seconds, float Damage, FName By, int32 Owner)
{
	FTripDanger& D = Dangers.AddDefaulted_GetRef();
	D.Kind = Kind; D.At = At; D.Radius = Radius; D.Damage = Damage; D.By = By; D.Owner = Owner;
	D.Born = Trip.Surfers->Clock();
	D.Lands = D.Born + Seconds * TripSettings::Warning;
	D.Ends = D.Lands + (Kind == FTripDanger::EKind::Front ? Radius / D.Pace : .12f);
	return D;
}

FTripDanger& FTripFoes::Lane(ARoadTrip& Trip, const FVector2f& At, const FVector2f& Way, float Length, float Half, float Seconds, FName By, int32 Owner)
{
	FTripDanger& D = Mark(Trip, FTripDanger::EKind::Lane, At, Half, Seconds, 0.f, By, Owner);
	D.Way = Way; D.Length = Length; D.Ends = D.Lands + 1.4;
	return D;
}

void FTripFoes::Throw(ARoadTrip& Trip, const FVector& From, const FVector2f& To, float Seconds, float Radius, float Damage, FName By, int32 Owner)
{
	const FTripDanger& D = Mark(Trip, FTripDanger::EKind::Circle, To, Radius, Seconds, Damage, By, Owner);
	FFxShot Shot;
	Shot.From = From + FVector(0, 0, 180); Shot.To = FVector(To.X, To.Y, Trip.FloorAt(To));
	Shot.Flight = float(D.Lands - D.Born); Shot.Arch = 900.f; Shot.Size = 75.f; Shot.Look = EFxLook::Heat;
	Trip.Effects->Throw(MoveTemp(Shot));
}

void FTripFoes::MoveDangers(ARoadTrip& Trip, float Dt)
{
	const double Clock = Trip.Surfers->Clock();
	const FBuggyState& Car = Trip.Buggy->GetState();
	const FVector2f Here = Flat(Trip.Buggy->GetActorLocation());
	const bool bMark = Clock >= NextMark;
	if (bMark) NextMark = Clock + .12;
	const FWeaponShow::FScope Plain(NAME_None, 1.f);
	for (FTripDanger& D : Dangers)
	{
		if (D.Kind == FTripDanger::EKind::Front && Clock >= D.Lands)
		{
			const float Front = D.Front(Clock), Far = FVector2f::Distance(Here, D.At);
			if (!D.bDone && FMath::Abs(Far - Front) < 170.f && Far < D.Radius)
			{
				D.bDone = true;
				// Boosting goes right through, and so does a jump.
				if (Car.bBoosting) { Trip.Say(TEXT("Right through his shock wave!"), true); Trip.TakeStars(3, 0); }
				else if (IsDown(*Trip.Buggy)) Hit(Trip, D.Damage, D.By, D.At, 700.f);
			}
			if (bMark) for (int32 i = 0; i < 20; ++i)
			{
				const float A = i * UE_TWO_PI / 20.f; const FVector2f P = D.At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Front;
				if (FVector2f::DistSquared(P, Here) < 4000.f * 4000.f) Trip.Effects->Puff(FVector(P.X, P.Y, Trip.FloorAt(P) + 50.f), 150.f, FLinearColor(1.f, .75f, .45f), .35f);
			}
			continue;
		}
		if (D.bFollows && D.Share(Clock) < .42f)
		{
			// It aims at where the car will be, so going straight on gets you caught and a turn or the brake doesn't.
			const FVector2f To = Soon(Trip, float(D.Lands - D.Born) * .58f) - D.At;
			if (D.Kind == FTripDanger::EKind::Lane) D.Way = To.GetSafeNormal();
			else D.At += To.GetClampedToMaxSize(6500.f * Dt);
		}
		if (D.bStill)
		{
			D.At = Here;
			if (D.bDone || Clock < D.Lands) continue;
			D.bDone = true;
			if (IsDown(*Trip.Buggy) && Car.Velocity.Size2D() > FTripDanger::Stands) { Hit(Trip, D.Damage, D.By, D.At, D.Kick); Trip.Say(TEXT("That was red!"), true); }
			else
			{
				// Green. Off it goes, with everything that was held back.
				Trip.Buggy->AddBoost(.4f);
				Trip.TakeStars(3, 0);
				Trip.Say(TEXT("GREEN!   /   Go, go, go!"), true);
				Trip.Effects->Ring(Trip.Buggy->GetActorLocation(), 900.f, FLinearColor(.2f, 1.f, .4f), .5f);
			}
			continue;
		}
		if (D.Turns != 0.f)
		{
			if (Clock < D.Lands) continue;
			D.Way = D.Way.GetRotated(FMath::RadiansToDegrees(D.Turns * Dt));
			if (D.Covers(Here, 60.f) && IsDown(*Trip.Buggy)) Hit(Trip, D.Damage, D.By, D.At, 400.f);
			continue;
		}
		if (!D.bDone && Clock >= D.Lands)
		{
			D.bDone = true;
			if (D.Damage > 0.f)
			{
				if (IsDown(*Trip.Buggy) && D.Covers(Here, 60.f)) Hit(Trip, D.Damage, D.By, D.At, D.Kick);
				TripSound::Lands(Trip, D);
				const auto Bang = [&](const FVector2f& P, float Big) { Trip.Effects->Splash(FVector(P.X, P.Y, Trip.FloorAt(P)), Big, EFxLook::Heat); };
				if (D.Kind == FTripDanger::EKind::Circle) Bang(D.At, .8f + D.Radius * .001f);
				else if (D.Kind == FTripDanger::EKind::Lane) for (float Far = 400.f; Far < D.Length; Far += 900.f) Bang(D.At + D.Way * Far, .8f);
				else if (D.Kind == FTripDanger::EKind::Donut) for (int32 i = 0; i < 8; ++i) Bang(D.At + D.Way.GetRotated(i * 45.f) * ((D.Radius + D.Length) * .5f), .9f);
				else for (const float Part : { -.6f, 0.f, .6f }) Bang(D.At + D.Way.GetRotated(FMath::RadiansToDegrees(D.Length * Part)) * (D.Radius * .6f), .9f);
			}
		}
	}
	Dangers.RemoveAll([Clock](const FTripDanger& D) { return Clock > D.Ends; });
	// The ground shows them. The fill grows towards the edge, and when it gets there, it hits.
	const auto Spot = [&](const FVector2f& P, float Radius, float Share, bool bToy = false)
	{
		// It lies on the slope, just above the highest bump, so no hill cuts a piece off.
		constexpr int32 Parts = 8;
		float Tops[Parts], Mean = 0.f, Lift = 0.f;
		FVector2f Edge[Parts], Tilt = FVector2f::ZeroVector;
		for (int32 i = 0; i < Parts; ++i)
		{
			Edge[i] = FVector2f(FMath::Cos(i * UE_TWO_PI / Parts), FMath::Sin(i * UE_TWO_PI / Parts)) * Radius * .9f;
			Tops[i] = Trip.FloorAt(P + Edge[i]);
			Mean += Tops[i] / Parts;
			Tilt += Edge[i] * Tops[i] * (2.f / (Parts * FMath::Square(Radius * .9f)));
		}
		Lift = FMath::Max(Trip.FloorAt(P) - Mean, 0.f);
		for (int32 i = 0; i < Parts; ++i) Lift = FMath::Max(Lift, Tops[i] - Mean - (Tilt | Edge[i]));
		const FQuat Lies = FQuat::FindBetweenNormals(FVector::UpVector, FVector(-Tilt.X, -Tilt.Y, 1.f).GetSafeNormal());
		const FVector At(P.X, P.Y, Mean + FMath::Min(Lift, 120.f));
		Trip.Effects->Disc(At, Radius, bToy ? FLinearColor(.1f, .7f, 1.f) : FLinearColor(1.f, .1f, .07f), .48f, Lies);
		Trip.Effects->Disc(At + FVector(0, 0, 4), Radius * Share, bToy ? FLinearColor(.3f, .9f, 1.f) : FLinearColor(1.f, .3f, .05f), .7f, Lies);
	};
	// Strips that follow the ground, in pieces short enough for its bumps.
	const FLinearColor Faint(1.f, .1f, .07f), Full(1.f, .3f, .05f), Rim(1.f, .85f, .6f);
	const auto Strip = [&](const FVector2f& A, const FVector2f& B, float Width, const FLinearColor& Color, float Alpha)
	{
		const FVector2f Mid = (A + B) * .5f, Across = FVector2f(A.Y - B.Y, B.X - A.X).GetSafeNormal() * (Width * .5f), L = Mid - Across, R = Mid + Across;
		const float Tilt = Width > 100.f ? Trip.FloorAt(R) - Trip.FloorAt(L) : 0.f;
		Trip.Effects->Band(FVector(A.X, A.Y, Trip.FloorAt(A)), FVector(B.X, B.Y, Trip.FloorAt(B)), FVector(R.X - L.X, R.Y - L.Y, Tilt), Width, Color, Alpha);
	};
	const auto Line = [&](const FVector2f& A, const FVector2f& B, float Width, const FLinearColor& Color, float Alpha)
	{
		const int32 Many = FMath::Max(FMath::CeilToInt(FVector2f::Distance(A, B) / 400.f), 1);
		for (int32 i = 0; i < Many; ++i) Strip(FMath::Lerp(A, B, float(i) / Many), FMath::Lerp(A, B, float(i + 1) / Many), Width, Color, Alpha);
	};
	const auto Arc = [&](const FTripDanger& D, float Turn, float R, float Width, const FLinearColor& Color, float Alpha)
	{
		if (R < 1.f) return;
		const int32 Many = FMath::Max(FMath::CeilToInt(2.f * Turn * R / FMath::Clamp(R * .2f, 90.f, 450.f)), 1);
		const auto At = [&](int32 i) { return D.At + D.Way.GetRotated(FMath::RadiansToDegrees((2.f * i / Many - 1.f) * Turn)) * R; };
		for (int32 i = 0; i < Many; ++i) Strip(At(i), At(i + 1), Width, Color, Alpha);
	};
	const auto Fill = [&](const FTripDanger& D, float Turn, float From, float To, const FLinearColor& Color, float Alpha)
	{
		const int32 Rows = FMath::CeilToInt((To - From) / 240.f);
		for (int32 i = 0; i < Rows; ++i) Arc(D, Turn, From + (To - From) * (i + .5f) / Rows, (To - From) / Rows, Color, Alpha);
	};
	for (const FTripDanger& D : Dangers)
	{
		const float Share = D.Share(Clock);
		if (D.Kind == FTripDanger::EKind::Front)
		{
			// Where he runs out, and then the wave itself: as wide as it hits.
			Arc(D, UE_PI, D.Radius, 50.f, Full, .8f);
			if (Clock < D.Lands) Spot(D.At, FMath::Min(D.Radius, 600.f), Share);
			else { Arc(D, UE_PI, D.Front(Clock), 300.f, Full, .9f); Arc(D, UE_PI, D.Front(Clock) + 150.f, 50.f, Rim, 1.f); }
			continue;
		}
		if (D.bDone && D.Kind != FTripDanger::EKind::Lane) continue;
		if (D.Kind == FTripDanger::EKind::Lane)
		{
			const FVector2f Side = FVector2f(-D.Way.Y, D.Way.X) * D.Radius, End = D.At + D.Way * D.Length, Now = FMath::Lerp(D.At, End, Share);
			// A lane that only shows where somebody will run is pale. Red is for ground that hits.
			const bool bHits = D.Damage > 0.f;
			Line(D.At, Now, D.Radius * 2.f, bHits ? Full : Rim, bHits ? .85f : .5f);
			Line(Now, End, D.Radius * 2.f, bHits ? Faint : Rim, bHits ? .55f : .25f);
			for (const float Hand : { -1.f, 1.f }) Line(D.At + Side * Hand, End + Side * Hand, 55.f, Rim, 1.f);
			Line(End - Side, End + Side, 55.f, Rim, 1.f);
		}
		else if (D.Kind == FTripDanger::EKind::Donut || D.Kind == FTripDanger::EKind::Cone)
		{
			const bool bCone = D.Kind == FTripDanger::EKind::Cone;
			const float From = bCone ? 0.f : D.Length, Turn = bCone ? D.Length : UE_PI, Now = FMath::Lerp(From, D.Radius, Share);
			Fill(D, Turn, From, Now, Full, .85f);
			Fill(D, Turn, Now, D.Radius, Faint, .55f);
			Arc(D, Turn, D.Radius, 55.f, Rim, 1.f);
			if (!bCone) Arc(D, Turn, From, 55.f, Rim, 1.f);
			else for (const float Hand : { -1.f, 1.f }) Line(D.At, D.At + D.Way.GetRotated(FMath::RadiansToDegrees(Turn * Hand)) * D.Radius, 55.f, Rim, 1.f);
		}
		else Spot(D.At, D.Radius, Share, D.bToy);
	}
}

void FTripFoes::Walk(ARoadTrip& Trip, FSurfer& S, const FVector2f& Way, float Pace, float Dt, bool bRides)
{
	S.Vel = FVector(Way.X * Pace, Way.Y * Pace, 0.);
	S.Pos += S.Vel * Dt;
	S.Pos.Z = Trip.FloorAt(S.Flat()) + S.Lift;
	if (!Way.IsNearlyZero()) S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
	Trip.Surfers->Play(S, Pace < 60.f ? ESurferClip::Idle : bRides ? ESurferClip::Ride : ESurferClip::Run, FMath::Clamp(Pace / 600.f, .5f, 1.8f));
}

// ---------------------------------------------------------------- once a step

void FTripFoes::Start(ARoadTrip& Trip)
{
	*this = FTripFoes();
	ReadTables();
	Trip.Surfers->Fresh.bOnlyLooks = true;
	if (Minutes.Num()) SetTheme(Trip, 0);
}

void FTripFoes::Step(ARoadTrip& Trip, float Dt)
{
	ACrowd& C = *Trip.Surfers;
	{
		const TArray<TFunction<void()>> Now = MoveTemp(Later);
		Later.Reset();
		for (const TFunction<void()>& Do : Now) Do();
	}
	const FBuggyState& Car = Trip.Buggy->GetState();
	DriftLeft = Car.bDrifting ? DriftLeft + Dt : 0.f;
	BoostFor = Car.bBoosting ? BoostFor + Dt : 0.f;
	// Whoever is gone gives back what he took, bursts, or frees his row.
	TArray<TPair<FTripMind, FSurfer>> Ends;
	for (auto It = Minds.CreateIterator(); It; ++It)
	{
		const FSurfer* S = C.Find(It.Key(), true);
		if (S && !S->bDead) continue;
		// Still lying there: beaten. Not there at all: he left.
		if (S) Ends.Emplace(It.Value(), *S); else Ends.Emplace(It.Value(), FSurfer());
		It.RemoveCurrent();
	}
	for (const auto& E : Ends) Gone(Trip, E.Key, E.Value.Info ? &E.Value : nullptr);
	Alive.RemoveAll([&C](const FTripBoss& B) { return !C.Find(B.Id); });
	for (FTripBoss& B : Alive)
	{
		// However strong the car is, a boss gets to show his moves: only so much of his health goes in a second. What isn't used is kept, up to a good hit.
		FSurfer* S = C.Find(B.Id);
		const float Most = S->MaxHealth / FMath::Max(TripSettings::BossLasts * B.Lasts * FMath::Max(1.f + Trip.Meta.Sum("BossHealth"), .1f), .1f);
		if (B.Health > 0.f)
		{
			B.Spare = FMath::Min(B.Spare + Most * Dt, S->MaxHealth * .12f / FMath::Max(B.Lasts, 1.f));
			const float Lost = FMath::Clamp(B.Health - S->Health, 0.f, B.Spare);
			B.Dealt += FMath::Max(B.Health - S->Health, 0.f);
			S->Health = FMath::Max(S->Health, B.Health - Lost);
			B.Spare -= Lost;
			// With weak weapons a fight must not go on for five minutes and hold up the whole trip. After a while he runs out of breath, and the last bit is still yours.
			const float Long = Trip.News.RoundSeconds - B.Began - TripSettings::BossTires * FMath::Max(B.Lasts * .5f, 1.f);
			if (TripSettings::BossTires > 0.f && Long > 0.f)
			{
				if (!B.bTired) { B.bTired = true; Trip.Say(S->Info->DisplayName + TEXT(" is running out of breath"), true); TripSound::Near(Trip, "TripOutOfBreath", S->Pos); }
				S->Health = FMath::Max(S->Health - S->MaxHealth * Dt / 50.f, FMath::Min(S->Health, S->MaxHealth * .02f));
			}
		}
		B.Health = S->Health;
		Fight(Trip, B, Dt);
	}
	Aboard = 0;
	const FTransform Seat = Trip.Buggy->GetActorTransform();
	for (auto& Pair : Minds)
	{
		FTripMind& M = Pair.Value;
		if (M.Job != ETripJob::Hitch || M.State != 1) continue;
		FSurfer* S = C.Find(Pair.Key);
		if (!S || S->Mood != ESurferMood::Held) { M.State = 0; continue; }
		// He sits on the roof and slows the car down. A drift, a jump or a long boost throws him off.
		S->HoldUntil = C.Clock() + .5;
		S->Pos = Seat.TransformPosition(FVector(-60. + 70. * (Aboard / 2), Aboard % 2 ? 60. : -60., 90.));
		S->Yaw = Trip.Buggy->GetActorRotation().Yaw + 180.f;
		++Aboard;
		M.Time += Dt;
		if (DriftLeft > .8f || BoostFor > 1.4f || Car.AirTime > .7f)
		{
			M.State = 2; M.Time = 0.f;
			const float A = Trip.Dice.FRand() * UE_TWO_PI;
			C.LetGo(*S, FVector(FMath::Cos(A) * 700., FMath::Sin(A) * 700., 800.));
			C.Hurt(*S, S->MaxHealth * 2.f, { INDEX_NONE, "Ram" });
			Trip.Noise("HitchOff", S->Pos);
		}
	}
	if (Aboard) Trip.Buggy->Bump(FMath::Pow(.93f, Aboard * Dt * 10.f * .35f), 9.f);
	Working.Reset();
	for (const FSurfer& S : C.Surfers) if (!S.bDead) ++Working.FindOrAdd(S.Info->Name);
	Folk.Step(Trip, *this, Dt);
	Endless(Trip, Dt);
	Jumping = JumpingNow; Around = AroundNow; JumpingNow = AroundNow = 0;
	if (Around >= 16 && Trip.Buggy->GetState().Velocity.Size2D() < 600. && Trip.News.RoundSeconds - ToldAround > 25.f)
	{
		ToldAround = Trip.News.RoundSeconds;
		Trip.Say(TEXT("Surrounded!   /   Boost to break out")); Trip.Noise2D("TripGang");
	}
	MoveShow(Trip, Dt);
	for (int32 i = Blasts.Num() - 1; i >= 0; --i) if (C.Clock() >= Blasts[i].Key)
	{
		const FVector2f At = Blasts[i].Value;
		Blasts.RemoveAtSwap(i);
		for (FSurfer* O : C.Gather(At, 950.f)) if (!O->Info->bBoss) { const FVector2f Out = (O->Flat() - At).GetSafeNormal() * 900.f; O->Kick = FVector(Out.X, Out.Y, 800.); C.Hurt(*O, 60.f * Trip.ToughNow(), { INDEX_NONE, "Ram" }); }
	}
	MoveLines(Trip, Dt);
	MoveGroups(Trip, Dt);
	MoveDangers(Trip, Dt);
	ShowDanger(Trip);
}

// ---------------------------------------------------------------- around the car

bool FTripFoes::Mob(ARoadTrip& Trip, FSurfer& S, float Dt)
{
	ACrowd& C = *Trip.Surfers;
	const double Clock = C.Clock();
	const FVector2f To = Soon(Trip, 0.f) - S.Flat(), Way = To.GetSafeNormal();
	const float Gap = Trip.GapToCar(S.Pos) * .01f, Drive = float(Trip.Buggy->GetState().Velocity.Size2D()) * .01f;
	// Nobody stands exactly where his neighbour does, or it would look like a parade.
	const float Mine = TripSettings::Keep + S.Look * FMath::Min(TripSettings::Keep * .4f, 1.4f);
	const auto Face = [&] { S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X)); };
	const auto Go = [&](float Metres) { S.Vel = FVector(Way.X * Metres * 100.f, Way.Y * Metres * 100.f, 0.); S.Pos += S.Vel * Dt; S.Pos.Z = Trip.FloorAt(S.Flat()); };
	if (Gap < 6.f) ++AroundNow;
	if (S.bSwinging)
	{
		// He crouches, jumps at the car, and goes back to where he was. Whoever has driven on by then isn't hit.
		const float Warn = FMath::Max(TripSettings::JumpWarning * TripSettings::Warning, .05f), Jump = .2f, Back = .45f, Was = S.SwingTime;
		S.SwingTime += Dt;
		++JumpingNow;
		Face();
		S.Lift = 0.f;
		if (S.SwingTime < Warn) Go(Gap < Mine + .6f ? -1.2f : 0.f);
		else if (S.SwingTime < Warn + Jump)
		{
			Go(FMath::Clamp((Gap - .35f) / FMath::Max(Warn + Jump - S.SwingTime, Dt), 0.f, 19.f));
			S.Lift = 85.f * FMath::Sin((S.SwingTime - Warn) / Jump * UE_PI);
			S.Pos.Z += S.Lift;
		}
		else
		{
			if (Was < Warn + Jump && Gap < 1.1f && IsDown(*Trip.Buggy) && FMath::Abs(Trip.Buggy->GetActorLocation().Z - S.Pos.Z) < 260.)
			{
				Trip.HurtCar(S.Info->CarDamage * TripSettings::Contact * TripSettings::JumpHits * (.42f + .24f * Trip.Heat()) * LateHits(Trip), S.Info->Name.ToString(), &S);
				Trip.Buggy->Shake(.12f);
				Trip.Effects->Foam(S.Pos + FVector(Way.X * 40., Way.Y * 40., 90.), .45f);
			}
			if (Gap < Mine) Go(-7.f);
		}
		if (S.SwingTime >= Warn + Jump + Back) { S.bSwinging = false; S.Lift = 0.f; S.NextAttack = Clock + S.Info->AttackSeconds * Trip.Dice.FRandRange(.5f, 1.1f); }
		return true;
	}
	if (Gap > Mine + .5f) return false;
	// A car that keeps moving is hard to jump at. One that stands is everybody's.
	if (Clock >= S.NextAttack && Gap < Mine + .5f && FMath::Max(Jumping, JumpingNow) < FMath::RoundToInt((TripSettings::Jumpers + .35f * Trip.Heat()) * (Trip.BossId ? .6f : 1.f) * FMath::GetMappedRangeValueClamped(FVector2f(5.f, 11.f), FVector2f(1.f, .4f), Drive)))
	{
		S.bSwinging = true; S.bSwingAtCar = true; S.SwingTime = 0.f;
		// His blow lands exactly when he does.
		C.Play(S, ESurferClip::Attack, FMath::Clamp(C.Kind(S).Lands / FMath::Max(TripSettings::JumpWarning * TripSettings::Warning + .2f, .1f), .3f, 3.f), true);
		Trip.Effects->Ring(S.Pos, 105.f, FLinearColor(1.f, .12f, .03f), FMath::Max(TripSettings::JumpWarning * TripSettings::Warning, .1f));
		return true;
	}
	// They step back from a car that crawls. One that comes at them with some speed still catches them.
	Face();
	Go(Gap < Mine - .3f && Drive < 4.f ? -FMath::Min((Mine - Gap) * 4.f, 3.8f) : 0.f);
	C.Play(S, S.Id % 3 ? ESurferClip::Idle : ESurferClip::Cheer);
	return true;
}

// ---------------------------------------------------------------- after the win

float FTripFoes::Late(const ARoadTrip& Trip) const
{
	return WonAt < 0.f ? 0.f : (Trip.News.RoundSeconds - WonAt) / 60.f * TripSettings::Overtime;
}

void FTripFoes::GoEndless(ARoadTrip& Trip) { Trip.bWonTrip = true; }

void FTripFoes::Endless(ARoadTrip& Trip, float Dt)
{
	if (!Trip.bWonTrip) return;
	if (WonAt < 0.f) { WonAt = Trip.News.RoundSeconds; LateMinutes = 0; }
	// Every minute brings a danger of its own, and it stays. None of them can be shot, so the strongest car has to keep driving well.
	// When all are here they come round again, twice as often. That's what ends every run in the end.
	static const FName All[] = { "Balls", "Geese", "Bosses", "Geysers", "Tide", "Rings" };
	if (const int32 Now = 1 + FMath::FloorToInt(Late(Trip)); Now > LateMinutes && TripSettings::Overtime > 0.f)
	{
		LateMinutes = Now;
		if (Coming.IsEmpty()) for (const FName Each : All) Coming.Insert(Each, Trip.Dice.RandRange(0, Coming.Num()));
		const FName Next = Coming.Pop();
		const int32 Times = ++Curses.FindOrAdd(Next);
		const TCHAR* Line = Next == "Balls" ? TEXT("Giant beach balls fall from the sky") : Next == "Geese" ? TEXT("The geese never stop") : Next == "Bosses" ? TEXT("One more boss at a time") :
			Next == "Geysers" ? TEXT("The ground blows up, boost through") : Next == "Tide" ? TEXT("Big waves roll across the road") : TEXT("They surround you again and again");
		Trip.Say(FString::Printf(TEXT("Endless, minute %d   /   %s%s"), Now, Line, Times > 1 ? TEXT(", even more often") : TEXT("")), true);
		Trip.Noise2D("LastRush");
	}
	const auto Due = [&](FName What, float Every)
	{
		const int32 Times = Curses.FindRef(What);
		if (!Times) return false;
		float& In = CurseIn.FindOrAdd(What);
		if ((In -= Dt) > 0.f) return false;
		const float Pace = TripLaps::bEnabled ? FMath::Min(float(Times), 1.f + .25f * float(FMath::Max(TripLaps::LapNow() - 1, 0))) * (1.f + .025f * Late(Trip)) : float(Times) * (1.f + .08f * Late(Trip));
		In = Every / Pace * Trip.Dice.FRandRange(.8f, 1.2f);
		return true;
	};
	const float A = Trip.Dice.FRand() * UE_TWO_PI, Warn = FMath::Max(1.f - .03f * Late(Trip), .7f) * TripSettings::Warning;
	if (Due("Balls", 1.5f))
	{
		const float Flight = 1.5f * Warn;
		const FVector2f P = Soon(Trip, Flight) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Trip.Dice.FRandRange(0.f, 700.f);
		Throw(Trip, FVector(P.X, P.Y, Trip.FloorAt(P) + 3000.f), P, 1.5f * Warn / TripSettings::Warning, 420.f, 10.f, "Beach balls", 0);
	}
	if (Due("Geese", 13.f)) Event(Trip, "Stampede");
	if (Due("Rings", 20.f)) Event(Trip, "Ring");
	if (Due("Geysers", 7.f)) Mark(Trip, FTripDanger::EKind::Front, Soon(Trip, 1.4f) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 500.f, 2000.f, 1.2f * Warn / TripSettings::Warning, 11.f, "Geysers");
	if (Due("Tide", 9.f))
	{
		// From the side, to where the car will be when it gets there.
		const FVector2f Way(FMath::Cos(A), FMath::Sin(A)), Start = Soon(Trip, 2.2f) - Way * 4400.f;
		FBossWave W;
		W.Boss = "Tide"; W.At = Start; W.Way = Way; W.Speed = 20.f; W.Reach = 95.f; W.Width = 24.f; W.Pos = FVector(Start.X, Start.Y, Trip.FloorAt(Start));
		W.CarDamage = 11.f * TripSettings::Danger * (.72f + .078f * Trip.Heat()) * LateHits(Trip);
		Trip.Surfers->SendWave(W);
		Lane(Trip, Start, Way, 9500.f, 1200.f, 1.5f, "Tide", 0);
	}
}

void FTripFoes::Sent(ARoadTrip& Trip, FSurfer& S)
{
	if (!TripSettings::bJobs || S.Info->bBoss) return;
	static const TMap<FName, ETripJob> Jobs = { { "TireRoller", ETripJob::Roll }, { "TowerBreaker", ETripJob::Bull }, { "MelonDad", ETripJob::Throw }, { "KiteSurfer", ETripJob::Kite }, { "Hitchhiker", ETripJob::Hitch }, { "Beachcomber", ETripJob::Steal }, { "WorriedMum", ETripJob::Dress }, { "Sneak", ETripJob::Hide }, { "Builder", ETripJob::Build }, { "BalloonSeller", ETripJob::Float }, { "Lullaby", ETripJob::Sing }, { "Twins", ETripJob::Pair } };
	const ETripJob* Job = Jobs.Find(S.Info->Name);
	if (!Job) { S.Lift = 0.f; return; }
	FTripMind& M = Give(S, *Job);
	M.Next = .6f + S.Look;
	switch (*Job)
	{
	case ETripJob::Roll: Tell(Trip, S.Info->Name, TEXT("Tire rollers   /   Ram them and they bowl over the others")); break;
	case ETripJob::Bull: Tell(Trip, S.Info->Name, TEXT("He charges   /   Get off the lane, then hit him while he's dizzy")); break;
	case ETripJob::Throw: Tell(Trip, S.Info->Name, TEXT("Melon dads throw to where you're going   /   Change direction")); break;
	case ETripJob::Kite: Tell(Trip, S.Info->Name, TEXT("Kites dive at you   /   Get them while they're on the ground")); break;
	case ETripJob::Hitch: Tell(Trip, S.Info->Name, TEXT("Hitchhikers slow you down   /   Drift, jump or boost to lose them")); break;
	case ETripJob::Steal: Tell(Trip, S.Info->Name, TEXT("Beachcomber!   /   Catch him before he's off with your stars")); break;
	case ETripJob::Dress: Tell(Trip, S.Info->Name, TEXT("Worried moms hand out helmets   /   Get them first")); break;
	case ETripJob::Hide: Tell(Trip, S.Info->Name, TEXT("Careful with cardboard boxes")); break;
	case ETripJob::Build: M.Next = 0.f; Tell(Trip, S.Info->Name, TEXT("Sandcastles hide the crowd   /   Boost through them")); break;
	case ETripJob::Float: M.Next = 1.5f; Tell(Trip, S.Info->Name, TEXT("He sends people by balloon   /   Shoot him down and they all drop")); break;
	case ETripJob::Sing: M.Next = 0.f; Tell(Trip, S.Info->Name, TEXT("His song makes the car sleepy   /   Ram him")); break;
	case ETripJob::Pair: Tell(Trip, S.Info->Name, TEXT("Twins wake each other up   /   Get both quickly")); break;
	default: break;
	}
}

float FTripFoes::LateHits(const ARoadTrip& Trip) const { return TripLaps::HitScale(Late(Trip)) * (1.f + TripSettings::Bite * FMath::Max(Trip.Heat() - 4.f, 0.f)); }

void FTripFoes::Gone(ARoadTrip& Trip, const FTripMind& M, const FSurfer* S)
{
	if (!S) return;
	const FVector At(S->Pos.X, S->Pos.Y, Trip.FloorAt(S->Flat()));
	Folk.Gone(Trip, *this, M, *S);
	if (M.Job == ETripJob::Steal && M.Carried > 0.f)
	{
		// More than he took, so chasing him pays.
		Trip.Drops.Add({ At, M.Carried * 1.5f, 0.f, -1.f, At });
		Trip.Noise("ComberBursts", At);
	}
	if (M.Twist == ETripTwist::None) return;
	Trip.HealCar(Trip.MaxHealth * .1f);
	if (M.Twist == ETripTwist::Bomber)
	{
		// He goes off a moment later, and takes the crowd around him along.
		Mark(Trip, FTripDanger::EKind::Circle, S->Flat(), 950.f, 1.6f, 14.f, "Bomber", 0).Kick = 900.f;
		Blasts.Add({ Trip.Surfers->Clock() + 1.6 * TripSettings::Warning, S->Flat() });
	}
	if (M.Twist == ETripTwist::Splitter)
	{
		for (int32 i = 0; i < 14 && Trip.Surfers->Alive() < TripSettings::Limit + 100; ++i)
		{
			const float A = i * UE_TWO_PI / 14.f;
			FSurfer& Kid = Trip.Send("SmallSurfer", S->Flat() + FVector2f(FMath::Cos(A), FMath::Sin(A)) * 200.f);
			Trip.Surfers->KnockDown(Kid, FVector(FMath::Cos(A) * 750., FMath::Sin(A) * 750., 550.));
		}
	}
}

// ---------------------------------------------------------------- holding hands

void FTripFoes::MoveLines(ARoadTrip& Trip, float Dt)
{
	ACrowd& C = *Trip.Surfers;
	const FVector2f Here = Flat(Trip.Buggy->GetActorLocation()), Motion = Flat(Trip.Buggy->GetState().Velocity);
	for (auto It = Lines.CreateIterator(); It; ++It)
	{
		FTripLine& L = It.Value();
		L.Time += Dt;
		int32 Left = 0, Closest = 0; float Near = 1e9f;
		for (const int32 Id : L.Who) if (const FSurfer* S = C.Find(Id))
		{
			++Left;
			if (const float Gap = Trip.GapToCar(S->Pos); Gap < Near) { Near = Gap; Closest = Id; }
		}
		const FVector2f To = Here - L.At;
		const float Ahead = FVector2f::DotProduct(To, L.Way);
		bool bEnd = Left < 5 || L.Time > 16.f || Ahead < -900.f;
		if (!bEnd && L.Time > 1.f)
		{
			// Across the car's way until it is close. Then they stand, and a late swerve gets around the end.
			if (!L.bSet && To.Size() < 1500.f) L.bSet = true;
			if (!L.bSet)
			{
				const FVector2f F = Motion.SizeSquared() > 250.f * 250.f ? Motion.GetSafeNormal() : To.GetSafeNormal();
				L.Way = (L.Way * (1.f - FMath::Min(Dt * 2.f, 1.f)) - F * FMath::Min(Dt * 2.f, 1.f)).GetSafeNormal();
				if (FVector2f::DotProduct(L.Way, -F) > 0.f)
				{
					const FVector2f OnWay = Here + F * FMath::Max(FVector2f::DotProduct(L.At - Here, F), 0.f), Over = OnWay - L.At;
					L.At += Over.GetSafeNormal() * FMath::Min(Over.Size(), 950.f * Dt);
				}
				L.At += L.Way * 380.f * Dt;
			}
			if (Near < 130.f && FMath::Abs(Trip.Buggy->GetActorLocation().Z - Trip.FloorAt(Here)) < 350.)
			{
				bEnd = true;
				const FBuggyState& Car = Trip.Buggy->GetState();
				if (Car.bBoosting)
				{
					Trip.Say(TEXT("STRIKE!   /   +6 XP")); Trip.Noise("TripStrike", Trip.Buggy->GetActorLocation());
					Trip.TakeStars(6, 0);
					for (const int32 Id : L.Who) if (FSurfer* S = C.Find(Id))
					{
						const FVector2f Out = (S->Flat() - Here).GetSafeNormal() * 500.f + Motion * .7f;
						S->Kick = FVector(Out.X, Out.Y, 700.);
						C.Hurt(*S, S->MaxHealth * 2.f, { INDEX_NONE, "Ram" });
					}
				}
				else if (IsDown(*Trip.Buggy))
				{
					const FSurfer* S = C.Find(Closest);
					Trip.Buggy->Bump(.35f, 3.f);
					Hit(Trip, 9.f, "Link", S ? S->Flat() : L.At);
					Trip.Noise("Ram", Trip.Buggy->GetActorLocation());
					for (const int32 Id : L.Who) if (FSurfer* O = C.Find(Id)) { O->StopUntil = C.Clock() + 1.1; O->StopClip = ESurferClip::Hit; }
				}
				else Trip.TakeStars(3, 0);
			}
		}
		if (!bEnd) continue;
		for (const int32 Id : L.Who) if (FTripMind* M = Minds.Find(Id)) M->Job = ETripJob::None;
		It.RemoveCurrent();
	}
}

// ---------------------------------------------------------------- everybody with a job

bool FTripFoes::Move(ARoadTrip& Trip, FSurfer& S, float Dt)
{
	if (TripSquads::Move(Trip, S, Dt)) return true;
	FTripMind* Mind = Minds.Find(S.Id);
	if (!Mind) return false;
	FTripMind& M = *Mind;
	ACrowd& C = *Trip.Surfers;
	const double Clock = C.Clock();
	if (M.Twist != ETripTwist::None) Elite(Trip, S, M, Dt);
	if (M.Job == ETripJob::None) return false;
	M.Time += Dt;
	const FVector2f Here = Flat(Trip.Buggy->GetActorLocation()), Motion = Flat(Trip.Buggy->GetState().Velocity), To = Here - S.Flat(), Way = To.GetSafeNormal();
	const float Far = To.Size() * .01f, Slow = S.WalkShare(Clock) * TripSettings::Speed, Usual = S.Info->Speed * 100.f * Slow;
	switch (M.Job)
	{
	case ETripJob::Link:
	{
		const FTripLine* L = Lines.Find(M.Group);
		if (!L) { M.Job = ETripJob::None; return false; }
		const int32 Seat = L->Who.Find(S.Id);
		const FVector2f Place = L->At + Side(L->Way) * ((Seat - (L->Who.Num() - 1) * .5f) * 165.f), Go = Place - S.Flat();
		Walk(Trip, S, Go.GetSafeNormal(), FMath::Min(Go.Size() / FMath::Max(Dt, .001f), 1350.f * Slow), Dt);
		S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(L->Way.Y, L->Way.X));
		return true;
	}
	case ETripJob::Ring:
	{
		const FVector2f In = M.Aim - S.Flat();
		if (M.Time > 7.f || In.Size() < 350.f) { M.Job = ETripJob::None; return false; }
		if (Trip.GapToCar(S.Pos) < (TripSettings::Keep + 1.5f) * 100.f) { M.Job = ETripJob::None; return false; }
		Walk(Trip, S, In.GetSafeNormal(), 330.f * Slow, Dt);
		return true;
	}
	case ETripJob::Run:
		// A stampede knows one direction.
		if (M.Time > M.Next)
		{
			// And runs on. The next flock is another one.
			if (Far > 45.f || M.Time > M.Next + 4.f) { M = FTripMind(); C.Leave(S, 0.f); return true; }
		}
		Walk(Trip, S, M.Way, M.Pace * Slow, Dt);
		if (Touches(Trip, S, .4f) && Hit(Trip, 7.f, "Stampede", S.Flat(), 0.f, &S)) Trip.Buggy->Bump(.8f, 4.f);
		return true;
	case ETripJob::Roll:
		if (M.State != 3 && C.Special.AtWork(S)) { M.State = 3; M.Time = 0.f; M.Way = (-Way + Motion.GetSafeNormal() * 1.5f).GetSafeNormal(); }
		if (M.State == 3)
		{
			// Rammed: he's a bowling ball now.
			Walk(Trip, S, M.Way, 2300.f, Dt, true);
			for (FSurfer* O : C.Gather(S.Flat(), 230.f)) if (O->Id != S.Id && !O->Info->bBoss) { O->Kick = FVector(M.Way.X * 900., M.Way.Y * 900., 650.); C.Hurt(*O, 40.f * Trip.ToughNow(), { INDEX_NONE, "Ram" }); }
			if (M.Time > 1.7f) C.Hurt(S, S.MaxHealth * 3.f, { INDEX_NONE, "Ram" });
			return true;
		}
		if (M.State == 0)
		{
			if (Far > 38.f || M.Time < M.Next || Clock < NextCharge) { Walk(Trip, S, (Soon(Trip, .8f) - S.Flat()).GetSafeNormal(), Usual, Dt, true); return true; }
			M.State = 1; M.Time = 0.f; NextCharge = Clock + .9;
			M.Way = (Soon(Trip, FMath::Min(Far / 20.f + .8f, 2.2f)) - S.Flat()).GetSafeNormal();
			Lane(Trip, S.Flat(), M.Way, 4600.f, 130.f, .9f, S.Info->Name, S.Id); TripSound::Near(Trip, "TripCharge", S.Pos, .8f, 1.2f);
			return true;
		}
		if (M.State == 1) { Walk(Trip, S, M.Way, 0.f, Dt); if (M.Time > .9f * TripSettings::Warning) { M.State = 2; M.Time = 0.f; } return true; }
		Walk(Trip, S, M.Way, 2000.f * Slow, Dt, true);
		if (Touches(Trip, S, .5f)) Hit(Trip, 9.f, "TireRoller", S.Flat(), 350.f, &S);
		if (M.Time > 2.3f) { M.State = 0; M.Time = 0.f; M.Next = 1.8f; }
		return true;
	case ETripJob::Bull:
		if (M.State == 0)
		{
			if (Far > 30.f || M.Time < M.Next || Clock < NextCharge) { Walk(Trip, S, (Soon(Trip, .8f) - S.Flat()).GetSafeNormal(), Usual * 1.5f, Dt); return true; }
			M.State = 1; M.Time = 0.f; NextCharge = Clock + .9;
			M.Way = (Soon(Trip, FMath::Min(Far / 19.f + .7f, 2.f)) - S.Flat()).GetSafeNormal();
			Lane(Trip, S.Flat(), M.Way, 3400.f, 170.f, 1.f, S.Info->Name, S.Id); TripSound::Near(Trip, "TripCharge", S.Pos);
			return true;
		}
		if (M.State == 1) { Walk(Trip, S, M.Way, 0.f, Dt); C.Play(S, ESurferClip::Cheer); if (M.Time > TripSettings::Warning) { M.State = 2; M.Time = 0.f; } return true; }
		Walk(Trip, S, M.Way, 1950.f * Slow, Dt);
		if (Touches(Trip, S, .6f)) Hit(Trip, 13.f, "TowerBreaker", S.Flat(), 800.f, &S);
		if (M.Time > 1.75f)
		{
			// Out of breath. Now everything hurts him more.
			M.State = 0; M.Time = -2.f; M.Next = 1.4f;
			S.StopUntil = Clock + 2.; S.StopClip = ESurferClip::Dazed;
			C.Wear(S, 1.8f, 2.f);
		}
		return true;
	case ETripJob::Throw:
	{
		// Keeps his distance.
		const float Wish = Far < 17.f ? -1.f : Far > 32.f ? 1.f : 0.f;
		if ((M.Next -= Dt) <= 0.f && Far < 48.f && Far > 7.f && Clock > NextMelon)
		{
			NextMelon = Clock + 1.1; // they take turns
			const float Flight = 1.25f + Far * .008f;
			M.Next = 3.4f; M.Time = 0.f;
			Throw(Trip, S.Pos, Soon(Trip, Flight * TripSettings::Warning * .95f) + FVector2f(Trip.Dice.FRandRange(-150.f, 150.f), Trip.Dice.FRandRange(-150.f, 150.f)), Flight, 280.f, 4.5f, "MelonDad", S.Id);
			Trip.Noise("MelonThrow", S.Pos);
			C.Play(S, ESurferClip::Attack, 1.f, true);
		}
		if (M.Time < .7f && M.Next > 2.6f) { S.Vel = FVector::ZeroVector; S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)); return true; }
		Walk(Trip, S, Wish ? Way * Wish : Way, Wish ? Usual * 1.3f : 0.f, Dt);
		S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
		return true;
	}
	case ETripJob::Kite:
		if (M.State == 0)
		{
			// Hangs in the air in front of the car.
			S.Lift = FMath::FInterpTo(S.Lift, 380.f, Dt, 3.f);
			const FVector2f Place = Soon(Trip, 1.1f) + Side(Motion.GetSafeNormal()) * ((S.Look - .5f) * 2600.f), Go = Place - S.Flat();
			Walk(Trip, S, Go.GetSafeNormal(), FMath::Min(Go.Size() * 1.5f, 1850.f * Slow), Dt, true);
			if ((M.Next -= Dt) <= 0.f && Far < 30.f && Clock > NextDive)
			{
				NextDive = Clock + 1.4; TripSound::Near(Trip, "TripDive", S.Pos);
				M.State = 1; M.Time = 0.f; M.Last = S.Pos;
				M.Aim = Soon(Trip, 1.4f * TripSettings::Warning);
				Mark(Trip, FTripDanger::EKind::Circle, M.Aim, 270.f, 1.4f, 5.f, "KiteSurfer", S.Id);
			}
			return true;
		}
		if (M.State == 1)
		{
			const float Part = FMath::Clamp(M.Time / (1.4f * TripSettings::Warning), 0.f, 1.f);
			const FVector2f P = FMath::Lerp(Flat(M.Last), M.Aim, FMath::Square(Part));
			S.Lift = 380.f * (1.f - Part * Part);
			S.Pos = FVector(P.X, P.Y, Trip.FloorAt(P) + S.Lift);
			S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(M.Aim.Y - M.Last.Y, M.Aim.X - M.Last.X));
			C.Play(S, ESurferClip::Attack);
			if (Part >= 1.f) { M.State = 2; M.Time = 0.f; S.DownUntil = Clock + 2.6; S.DownTaken = 1.5f; }
			return true;
		}
		S.Lift = 0.f;
		if (M.Time > 2.6f) { M.State = 0; M.Next = 2.5f + S.Look * 2.f; }
		Walk(Trip, S, Way, 0.f, Dt);
		return true;
	case ETripJob::Hitch:
		if (M.State == 0 && Aboard < 4 && Far < 5.f && Motion.Size() < 1500.f && IsDown(*Trip.Buggy) && M.Time > 1.f)
		{
			M.State = 1; M.Time = 0.f;
			if (!C.Hold(S, 1.f, ESurferClip::Ride, true)) { M.State = 0; return false; }
			Trip.Noise("HitchOn", S.Pos);
			return true;
		}
		Walk(Trip, S, (Soon(Trip, FMath::Min(Far / 14.f, 1.6f)) - S.Flat()).GetSafeNormal(), Usual * 1.9f, Dt);
		return true;
	case ETripJob::Steal:
	{
		if (M.State == 0)
		{
			// From star to star, and off once the sack is full.
			int32 Best = INDEX_NONE; float Least = 4500.f * 4500.f;
			for (int32 i = 0; i < Trip.Drops.Num(); ++i) if (Trip.Drops[i].Fly < 0.f)
				if (const float D2 = FVector2f::DistSquared(Flat(Trip.Drops[i].At), S.Flat()); D2 < Least) { Least = D2; Best = i; }
			if (M.Carried > 45.f || M.Time > 16.f) { M.State = 1; M.Time = 0.f; if (M.Carried > 0.f) Trip.Say(TEXT("He's getting away with your stars!")); }
			if (Best == INDEX_NONE) { Walk(Trip, S, Soon(Trip, 1.f).IsZero() ? Way : (Soon(Trip, 1.8f) - S.Flat()).GetSafeNormal(), Usual * 1.4f, Dt); return true; }
			if (Least < 260.f * 260.f) { M.Carried += Trip.Drops[Best].Xp; Trip.Drops.RemoveAtSwap(Best); Trip.Noise("ComberScoop", S.Pos); return true; }
			Walk(Trip, S, (Flat(Trip.Drops[Best].At) - S.Flat()).GetSafeNormal(), Usual * 1.6f, Dt);
			return true;
		}
		if (Far > 95.f || M.Time > 25.f) { M = FTripMind(); C.Leave(S, 0.f); return true; }
		// A bit slower than the car, so he can be caught.
		Walk(Trip, S, -Way.GetRotated(24.f * FMath::Sin(M.Time * 2.f)), 1120.f * Slow, Dt);
		return true;
	}
	case ETripJob::Dress:
		if ((M.Next -= Dt) <= 0.f)
		{
			M.Next = 4.f;
			int32 Given = 0;
			C.Near(S.Flat(), 1300.f, [&](FSurfer& O) { if (Given < 7 && O.Id != S.Id && !O.Info->bBoss && !(O.Props & SmallCrowd::HardHat)) { O.Props |= SmallCrowd::HardHat; ++Given; } });
			if (Given) { Trip.Effects->Ring(S.Pos, 1150.f, FLinearColor(1.f, .85f, .1f), .5f); Trip.Noise("MumDress", S.Pos); }
		}
		Walk(Trip, S, Far < 13.f ? -Way : Way, Far > 13.f && Far < 19.f ? 0.f : Usual * 1.3f, Dt);
		return true;
	case ETripJob::Hide:
		if (M.State == 0)
		{
			// Somebody left a box on the road.
			S.Vel = FVector::ZeroVector;
			C.Play(S, ESurferClip::Idle);
			if (Far > 10.f || M.Time < .8f) return true;
			M.State = 1; M.Time = 0.f; NextCharge = Clock + .9;
			M.Way = (Soon(Trip, .45f) - S.Flat()).GetSafeNormal();
			Trip.Noise("SneakCaught", S.Pos);
		}
		if (M.Time > 1.1f) { M.Job = ETripJob::None; return false; }
		Walk(Trip, S, M.Way, 1700.f * Slow, Dt);
		if (Touches(Trip, S, .3f)) Hit(Trip, 6.f, "Sneak", S.Flat(), 0.f, &S);
		return true;
	default: return Folk.Move(Trip, *this, S, M, Dt);
	}
}

// ---------------------------------------------------------------- elites

FSurfer& FTripFoes::SendElite(ARoadTrip& Trip, ETripTwist Twist)
{
	const int32 Now = int32(Trip.Heat());
	if (Twist == ETripTwist::None) Twist = ETripTwist(Trip.Dice.RandRange(1, Now < 2 ? 3 : int32(ETripTwist::Num) - 1));
	const FName Kind = Now >= 7 ? FName("SurferKitchen") : Now % 2 ? FName("SurferNoodles") : FName("RubberSurfer");
	// As tough as a handful of others by now, whoever is in the costume.
	const float Wants = (170.f + 60.f * Now) * (Twist == ETripTwist::Giant ? 2.2f : Twist == ETripTwist::Swift ? .7f : 1.f);
	FSurfer& S = Trip.Send(Kind, Trip.Ahead(46.f, Trip.Dice.FRandRange(-9.f, 9.f)), Wants / FGameData::Get().Enemy(Kind).Health);
	S.bChestCarrier = true;
	S.Size *= Twist == ETripTwist::Giant ? 2.1f : 1.55f;
	FTripMind& M = Minds.FindOrAdd(S.Id);
	M.Twist = Twist;
	M.Next = 2.5f;
	static const TCHAR* Lines_[] = { TEXT(""), TEXT("he's faster than he looks"), TEXT("he takes a lot, and carries a chest"), TEXT("he's full of kids"), TEXT("everybody near him runs faster"), TEXT("keep changing direction"), TEXT("boost through his shock wave"), TEXT("beat him in the crowd, and then get away"), TEXT("he throws a rope, and a boost tears it") };
	Trip.Say(FString(TwistName(Twist)) + TEXT(" ") + S.Info->DisplayName.ToLower() + TEXT("   /   ") + Lines_[int32(Twist)]); TripSound::Near(Trip, "TripTough", S.Pos);
	return S;
}

void FTripFoes::Elite(ARoadTrip& Trip, FSurfer& S, FTripMind& M, float Dt)
{
	const float Was = M.Carried;
	M.Carried += Dt;
	if (FMath::FloorToInt(Was * 2.f) != FMath::FloorToInt(M.Carried * 2.f)) Trip.Effects->Ring(S.Pos, 330.f * S.Size, TwistColor(M.Twist), .5f);
	const float Far = FVector::Dist2D(S.Pos, Trip.Buggy->GetActorLocation()) * .01f;
	// A light over him in his colour, so he can be found in any crowd.
	const FLinearColor Color = TwistColor(M.Twist);
	const float Tall = 260.f * S.Size, Beat = .5f + .5f * FMath::Sin(M.Carried * 6.f);
	const FVector Top = S.Pos + FVector(0, 0, Tall);
	Trip.Effects->LightBeam(Top, Top + FVector(0, 0, 900), 40.f, Color, .8f, .4f);
	const auto Bead = [&Trip](const FVector& At, float R, const FLinearColor& C, float Glow) { Trip.Effects->Beam(At - FVector(0, 0, R * .7), At + FVector(0, 0, R * .7), R * 1.6f, C, Glow); };
	const FVector2f Car = Soon(Trip, 0.f), Run(float(S.Vel.X), float(S.Vel.Y));
	if (M.Twist == ETripTwist::Swift)
	{
		// Streaks behind him.
		const FVector Back(-Run.X * .35f, -Run.Y * .35f, 0.);
		for (int32 i = -1; i <= 1; ++i) { const FVector At = S.Pos + FVector(-Run.Y, Run.X, 0.).GetSafeNormal() * (i * 45.) + FVector(0, 0, 90 + 50 * (i + 1)); Trip.Effects->Beam(At, At + Back, 12.f, Color, .6f); }
	}
	else if (M.Twist == ETripTwist::Drummer)
	{
		// This far reaches his drum.
		Drum = S.Flat(); DrumUntil = Trip.Surfers->Clock() + .2;
		Trip.Effects->Disc(FVector(S.Pos.X, S.Pos.Y, Trip.FloorAt(S.Flat())), 1500.f * FMath::Frac(M.Carried * 1.2f), Color, .16f);
	}
	else if (M.Twist == ETripTwist::Splitter)
	{
		// Something in there wants out.
		for (int32 i = 0; i < 4; ++i) { const float A = M.Carried * 3.f + i * UE_PI / 2.f; const FVector At = S.Pos + FVector(FMath::Cos(A) * 75., FMath::Sin(A) * 75., 110. + 30. * FMath::Sin(M.Carried * 9.f + i)) * S.Size; Bead(At, 24.f * S.Size, Color, .8f); }
	}
	else if (M.Twist == ETripTwist::Thrower) Bead(Top, 50.f + 14.f * Beat, Color, .9f);
	else if (M.Twist == ETripTwist::Bomber)
	{
		const float Close = FMath::Clamp(1.f - FVector2f::Distance(Car, S.Flat()) / 2500.f, 0.f, 1.f), Blink = FMath::Fmod(M.Carried * (1.5f + 5.f * Close), 1.f);
		Bead(Top, 60.f, Blink < .5f ? Color : FLinearColor(.1f, .02f, .02f), .95f);
	}
	else if (M.Twist == ETripTwist::Anchor && M.State == 1)
	{
		// The rope holds the car back until somebody gives up: 32 m, a boost, or him.
		const float Gap = FVector2f::Distance(Car, S.Flat());
		M.Aim.X += Dt;
		Trip.Effects->Beam(Top - FVector(0, 0, Tall * .4), Trip.Buggy->GetActorLocation() + FVector(0, 0, 60), 16.f, Color, .95f);
		Trip.Buggy->Bump(FMath::Pow(.55f, Dt), 9.f);
		if (Trip.Buggy->GetState().bBoosting || Gap > 3200.f || M.Aim.X > 6.f) { M.State = 0; M.Next = 5.f; Trip.Noise("HitchOff", S.Pos); S.StopUntil = Trip.Surfers->Clock() + 1.2; S.StopClip = ESurferClip::Hit; }
		return;
	}
	if ((M.Next -= Dt) > 0.f || Far > 34.f) return;
	if (M.Twist == ETripTwist::Thrower)
	{
		M.Next = 2.6f;
		for (int32 i = 0; i < 2; ++i) Throw(Trip, S.Pos, Soon(Trip, 1.3f * TripSettings::Warning) + FVector2f(Trip.Dice.FRandRange(-500.f, 500.f), Trip.Dice.FRandRange(-500.f, 500.f)) * float(i), 1.3f, 320.f, 8.f, "Thrower", S.Id);
	}
	else if (M.Twist == ETripTwist::Anchor && Far < 15.f)
	{
		M.State = 1; M.Aim.X = 0.f;
		Trip.Noise("HitchOn", S.Pos);
		if (Trip.News.RoundSeconds - ToldAnchor > 40.f) { ToldAnchor = Trip.News.RoundSeconds; Trip.Say(TEXT("He's got you on a rope!   /   Boost to tear it")); }
	}
	else if (M.Twist == ETripTwist::Slammer && Far < 20.f)
	{
		M.Next = 5.f;
		Mark(Trip, FTripDanger::EKind::Front, S.Flat(), 1700.f, 1.f, 9.f, "Slammer", S.Id);
		S.StopUntil = Trip.Surfers->Clock() + 1.1 * TripSettings::Warning; S.StopClip = ESurferClip::Attack;
	}
}
