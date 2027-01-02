// Road Trip bosses' second halves: every one of the ten bosses changes the fight once at <= 50% health,
// in a way that fits who they are and that the player answers by driving (not waiting).
// Every damaging hazard warns on the ground via FTripDanger with escape room for the slowest car (Lawnmower, 11 m/s)
// and routes damage through FTripFoes::Hit -> Spare (at most ~1/3 of a car in 14 seconds).
#include "TripSecondHalf.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "SignKit.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include "TripTables.h"

namespace
{
	TArray<FTripSecondHalfInfo> CachedRows;

	FVector2f Flat2(const FVector& V) { return FVector2f(float(V.X), float(V.Y)); }
	FVector2f UnitAngle(float Rad) { return FVector2f(FMath::Cos(Rad), FMath::Sin(Rad)); }
	float YawRad(const FVector2f& V) { return FMath::Atan2(V.Y, V.X); }
	FVector2f Perp(const FVector2f& V) { return FVector2f(-V.Y, V.X); }

	FLinearColor AccentOf(FName Boss)
	{
		if (Boss == "SurfVan") return FLinearColor(.15f, .85f, 1.f);
		if (Boss == "SharkRider") return FLinearColor(.1f, .7f, 1.f);
		if (Boss == "BoardGiant") return FLinearColor(1.f, .62f, .12f);
		if (Boss == "KiteCaptain") return FLinearColor(.35f, .92f, 1.f);
		if (Boss == "LordThermidor") return FLinearColor(1.f, .76f, .15f);
		if (Boss == "BigBrenda") return FLinearColor(1.f, .88f, .35f);
		if (Boss == "ExcessBaggage") return FLinearColor(.88f, .45f, 1.f);
		if (Boss == "CuckooKlaus") return FLinearColor(.35f, .95f, .85f);
		if (Boss == "PlanetGouda") return FLinearColor(1.f, .82f, .15f);
		return FLinearColor(1.f, .72f, .1f);
	}

	float WarnTime(const FTripSecondHalfInfo& Row)
	{
		return FMath::Max(Row.Warn * TripSettings::SecondHalfWarn, .55f);
	}

	float HitPower(const FTripSecondHalfInfo& Row)
	{
		return FMath::Max(Row.Damage * TripSettings::SecondHalfPower, 0.f);
	}
}

void FTripSecondHalf::PlaceToyCircle(ARoadTrip& Trip, FTripFoes& Foes, const FVector2f& At, float RadiusCm, float Duration, FName By, int32 Owner)
{
	FTripDanger& D = Foes.Mark(Trip, FTripDanger::EKind::Circle, At, RadiusCm, Duration, 0.f, By, Owner);
	D.bToy = true;
	D.Ends = D.Lands + .08;
}

void FTripSecondHalf::RewardAnswer(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row, int32 Stars, float Boost, bool bOpenBoss, const TCHAR* Callout)
{
	++B.SecondHalf.Answered;
	if (Stars > 0) Trip.TakeStars(Stars, 0);
	if (Boost > 0.f) Trip.Car()->AddBoost(Boost);
	if (!Row.EffectSound.IsNone() && Row.EffectSound != "None") Trip.Noise(Row.EffectSound, S.Pos);
	if (Callout && *Callout) Trip.Say(Callout, true);
	if (bOpenBoss && B.Open <= .2f && !B.bKneels)
	{
		Foes.Opens(Trip, S, B);
	}
}

void FTripSecondHalf::OpenVanRamp(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	const float Yaw = FMath::DegreesToRadians(S.Yaw);
	const FVector2f Forward = UnitAngle(Yaw), Side = Perp(Forward);
	const FVector2f RampAt = S.Flat() - Forward * 520.f;
	H.bRampOpen = true;
	H.RampLeft = 5.5f;
	H.Spot[0] = RampAt;
	H.Dir[0] = Forward;
	// Blue toy zone behind the open back doors invites the car to drive up the ramp.
	PlaceToyCircle(Trip, Foes, RampAt, 430.f, H.RampLeft, S.Info->Name, S.Id);
	// Red flank lanes warn off approaching from the sides so the player swings behind the van.
	const float Warn = WarnTime(Row), Half = Row.Radius * 100.f, Long = Row.Length * 100.f, Dmg = HitPower(Row);
	for (const float SignSide : { -1.f, 1.f })
	{
		FTripDanger& L = Foes.Lane(Trip, S.Flat() + Side * (SignSide * 620.f) - Forward * (Long * .4f), Forward, Long, Half, Warn, S.Info->Name, S.Id);
		L.Damage = Dmg;
	}
	Trip.Noise("VanDoorsOpen", S.Pos);
}

void FTripSecondHalf::SpawnLooseSharks(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	const FVector2f Here = Foes.Soon(Trip, 0.f);
	const FVector2f ToCar = (Here - S.Flat()).GetSafeNormal();
	const FVector2f Side = Perp(ToCar.IsNearlyZero() ? FVector2f(1.f, 0.f) : ToCar);
	const int32 Count = FMath::Clamp(FMath::RoundToInt(Row.Extra), 1, 2);
	const float Warn = WarnTime(Row), Dmg = HitPower(Row);
	for (int32 i = 0; i < Count; ++i)
	{
		const float Hand = i == 0 ? -1.f : 1.f;
		H.bAlive[i] = true;
		H.Spot[i] = S.Flat() + Side * (Hand * 1200.f);
		H.Dir[i] = (Here - H.Spot[i]).GetSafeNormal();
		if (H.Dir[i].IsNearlyZero()) H.Dir[i] = FVector2f(1.f, 0.f);
		H.Fuse[i] = i == 0 ? 3.8f : 1.8f;
		if (i == 0)
		{
			FTripDanger& L = Foes.Lane(Trip, H.Spot[0], H.Dir[0], Row.Length * 100.f, Row.Radius * 100.f, Warn, S.Info->Name, S.Id);
			L.Damage = Dmg;
			PlaceToyCircle(Trip, Foes, H.Spot[0], 360.f, Warn + 2.4f, S.Info->Name, S.Id);
		}
	}
	H.bAlive[2] = false;
	Trip.Splash(S.Pos, 2.4f);
}

void FTripSecondHalf::LayBrendaEggs(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	const FVector2f Center = Foes.Soon(Trip, .7f);
	const float Dist = Row.Length * 100.f, Fuse = FMath::Max(Row.Extra, 3.2f);
	const float Base = FMath::Fmod(float(Trip.Seed() * 1.37f) + H.Since * 1.9f + float(H.Count) * 1.1f, UE_TWO_PI);
	for (int32 i = 0; i < 3; ++i)
	{
		const float A = Base + i * (UE_TWO_PI / 3.f);
		H.Spot[i] = Center + UnitAngle(A) * Dist;
		H.Fuse[i] = Fuse;
		H.bAlive[i] = true;
		PlaceToyCircle(Trip, Foes, H.Spot[i], 380.f, Fuse, S.Info->Name, S.Id);
	}
	H.State = 1;
	Trip.Noise("BrendaLay", S.Pos);
}

void FTripSecondHalf::StartSecondHalf(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	H.bActive = true;
	H.Since = 0.f;
	H.Next = Row.Cooldown * .75f;
	H.State = 0;
	const FName Boss = S.Info->Name;
	const FLinearColor Accent = AccentOf(Boss);
	const FVector Floor(S.Pos.X, S.Pos.Y, Trip.FloorAt(S.Flat()) + 40.f);
	Trip.Fx()->Ring(Floor, 1300.f, Accent, .8f);
	Trip.Fx()->Burst(Floor + FVector(0, 0, 120), 45, 1100.f, Accent, FLinearColor(1.f, .95f, .7f), .9f);
	Trip.Car()->Shake(.5f);
	Trip.Say(S.Info->DisplayName + TEXT(" — ") + Row.Title + TEXT("   /   ") + Row.Hint, true);
	if (!Row.Sound.IsNone() && Row.Sound != "None") Trip.Noise(Row.Sound, S.Pos);

	const float Warn = WarnTime(Row), Dmg = HitPower(Row);
	const FVector2f Here = Foes.Soon(Trip, 0.f);
	const FVector2f ToCar = (Here - S.Flat()).GetSafeNormal();
	const FVector2f Aim = ToCar.IsNearlyZero() ? FVector2f(1.f, 0.f) : ToCar;

	if (Boss == "SurfVan")
	{
		OpenVanRamp(Trip, Foes, S, B, Row);
	}
	else if (Boss == "SharkRider")
	{
		SpawnLooseSharks(Trip, Foes, S, B, Row);
	}
	else if (Boss == "CuckooKlaus")
	{
		// Turns time back ONCE: bounded +10% health rewind, reverse clock spin, and a clear donut ring warning.
		if (!H.bRewound)
		{
			H.bRewound = true;
			const float Gain = S.MaxHealth * FMath::Clamp(Row.Extra, .04f, .15f);
			const float Cap = S.MaxHealth * .62f;
			S.Health = FMath::Min(S.Health + Gain, Cap);
			B.Health = S.Health;
			B.Spin = B.Spin >= 0.f ? -1.f : 1.f;
			FTripDanger& Ring = Foes.Mark(Trip, FTripDanger::EKind::Donut, S.Flat(), Row.Radius * 100.f, Warn, Dmg, Boss, S.Id);
			Ring.Length = Row.Length * 100.f;
			Ring.Kick = 650.f;
			// Safe inner pendulum pocket invites diving in once the chime rings.
			PlaceToyCircle(Trip, Foes, S.Flat(), FMath::Max(Row.Length * 100.f - 180.f, 450.f), Warn + 1.5f, Boss, S.Id);
			H.Spot[0] = S.Flat();
			H.ActiveLeft = Warn + 1.5f;
		}
	}
	else if (Boss == "BoardGiant")
	{
		H.Dir[0] = Aim;
		H.Spot[0] = S.Flat() - Aim * 650.f;
		H.ActiveLeft = 4.5f;
		FTripDanger& Shield = Foes.Mark(Trip, FTripDanger::EKind::Cone, S.Flat(), Row.Length * 100.f, Warn, Dmg, Boss, S.Id);
		Shield.Way = Aim;
		Shield.Length = Row.Extra;
		Shield.Kick = 750.f;
		PlaceToyCircle(Trip, Foes, H.Spot[0], 420.f, H.ActiveLeft, Boss, S.Id);
	}
	else if (Boss == "KiteCaptain")
	{
		const FVector2f Ahead = (Foes.Soon(Trip, 1.f) - Here).GetSafeNormal();
		const FVector2f Dir = Ahead.IsNearlyZero() ? Aim : Ahead;
		const FVector2f Side = Perp(Dir);
		const float Long = Row.Length * 100.f, Half = Row.Radius * 100.f, Gap = Row.Extra * 100.f;
		const FVector2f Start = Here + Dir * 600.f;
		H.Spot[0] = Start + Dir * (Long * .45f);
		H.Dir[0] = Dir;
		H.ActiveLeft = Warn + 2.8f;
		for (const float Hand : { -1.f, 1.f })
		{
			FTripDanger& L = Foes.Lane(Trip, Start + Side * (Hand * (Gap + Half)), Dir, Long, Half, Warn, Boss, S.Id);
			L.Damage = Dmg;
		}
		PlaceToyCircle(Trip, Foes, H.Spot[0], 450.f, H.ActiveLeft, Boss, S.Id);
		Trip.Noise("FanGust", S.Pos);
	}
	else if (Boss == "LordThermidor")
	{
		const FVector2f Mid = Foes.Soon(Trip, Warn * .85f);
		const FVector2f Side = Perp(Aim);
		for (int32 i = -1; i <= 1; ++i)
		{
			Foes.Mark(Trip, FTripDanger::EKind::Circle, Mid + Side * (float(i) * 950.f), Row.Radius * 100.f, Warn, Dmg, Boss, S.Id);
		}
		H.Spot[0] = S.Flat() + Side * 750.f;
		H.ActiveLeft = 4.5f;
		PlaceToyCircle(Trip, Foes, H.Spot[0], 390.f, H.ActiveLeft, Boss, S.Id);
		Trip.Noise("ThermidorPours", S.Pos);
	}
	else if (Boss == "BigBrenda")
	{
		LayBrendaEggs(Trip, Foes, S, B, Row);
	}
	else if (Boss == "ExcessBaggage")
	{
		const float OrbitR = Row.Length * 100.f, BagR = Row.Radius * 100.f;
		const float Base = YawRad(Aim);
		for (int32 i = 0; i < 4; ++i)
		{
			const FVector2f P = S.Flat() + UnitAngle(Base + i * (UE_PI * .5f)) * OrbitR;
			Foes.Mark(Trip, FTripDanger::EKind::Circle, P, BagR, Warn, Dmg, Boss, S.Id);
		}
		H.Angle = Base + UE_PI * .25f;
		H.Spot[0] = S.Flat() + UnitAngle(H.Angle) * OrbitR;
		H.ActiveLeft = 5.f;
		PlaceToyCircle(Trip, Foes, H.Spot[0], 390.f, H.ActiveLeft, Boss, S.Id);
	}
	else if (Boss == "PlanetGouda")
	{
		const float Band = Row.Radius * 100.f;
		FTripDanger& Ring = Foes.Mark(Trip, FTripDanger::EKind::Donut, S.Flat(), Band * 2.5f, Warn, Dmg, Boss, S.Id);
		Ring.Length = Band * 1.5f;
		const FVector2f Side = Perp(Aim);
		for (int32 i = 0; i < 2; ++i)
		{
			H.Spot[i] = S.Flat() + Side * ((i == 0 ? -1.f : 1.f) * Row.Length * 100.f);
			H.bAlive[i] = true;
			PlaceToyCircle(Trip, Foes, H.Spot[i], 390.f, 6.f, Boss, S.Id);
		}
		H.ActiveLeft = 6.f;
	}
	else if (Boss == "SurferKing")
	{
		const FVector2f Center = B.Court > 0.f ? B.Middle : S.Flat();
		H.Angle = YawRad(Aim);
		const FVector2f Dir = UnitAngle(H.Angle), Side = Perp(Dir);
		const float Half = Row.Radius * 100.f, Long = Row.Length * 100.f, EyeHalf = Row.Extra * 50.f;
		for (const float Hand : { -1.f, 1.f })
		{
			FTripDanger& L = Foes.Lane(Trip, Center + Side * (Hand * (EyeHalf + Half)) - Dir * (Long * .5f), Dir, Long, Half, Warn, Boss, S.Id);
			L.Damage = Dmg;
		}
		H.Spot[0] = Center + Dir * 650.f;
		H.ActiveLeft = 5.5f;
		PlaceToyCircle(Trip, Foes, H.Spot[0], 430.f, H.ActiveLeft, Boss, S.Id);
		Trip.Noise("KingWave", S.Pos);
	}
}

const TArray<FTripSecondHalfInfo>& FTripSecondHalf::All()
{
	if (CachedRows.IsEmpty())
	{
		TripTables::Read(TEXT("trip_second_half.csv"), [](const FDataRow& R)
		{
			FTripSecondHalfInfo Row;
			Row.Name = R.Name("Name");
			Row.Trigger = FMath::Clamp(R.Num("Trigger"), .1f, .9f);
			Row.Title = R.Text("Title");
			Row.Hint = R.Text("Hint");
			Row.Sound = R.Name("Sound");
			Row.EffectSound = R.Name("EffectSound");
			Row.Warn = FMath::Max(R.Num("Warn"), .6f);
			Row.Cooldown = FMath::Max(R.Num("Cooldown"), 3.f);
			Row.Damage = FMath::Max(R.Num("Damage"), 0.f);
			Row.Radius = FMath::Max(R.Num("Radius"), 1.f);
			Row.Length = FMath::Max(R.Num("Length"), 4.f);
			Row.Extra = R.Num("Extra");
			CachedRows.Add(MoveTemp(Row));
		});
	}
	return CachedRows;
}

const FTripSecondHalfInfo* FTripSecondHalf::Info(FName Boss)
{
	return All().FindByPredicate([Boss](const FTripSecondHalfInfo& Row) { return Row.Name == Boss; });
}

void FTripSecondHalf::Forget()
{
	CachedRows.Reset();
}

void FTripSecondHalf::AfterMove(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B)
{
	if (!TripSettings::bBossSecondHalf || !B.SecondHalf.bActive) return;
	const FTripSecondHalfInfo* Row = Info(S.Info->Name);
	if (!Row) return;
	if (S.Info->Name == "SurfVan" && !B.SecondHalf.bRampOpen && B.SecondHalf.Next <= 2.5f)
	{
		OpenVanRamp(Trip, Foes, S, B, *Row);
		B.SecondHalf.Next = Row->Cooldown;
	}
}

void FTripSecondHalf::OnPatternBeat(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, int32 BeatIndex)
{
	if (!TripSettings::bBossSecondHalf || !B.SecondHalf.bActive) return;
	const FTripSecondHalfInfo* Row = Info(S.Info->Name);
	if (!Row) return;
	const FName Boss = S.Info->Name;
	if (Boss == "CuckooKlaus" && B.Act == "Clock" && B.SecondHalf.bRewound)
	{
		// In the second half his clock hand also throws a reverse counterweight cone on every third beat.
		if (BeatIndex % 3 == 0)
		{
			FTripDanger& Counter = Foes.Mark(Trip, FTripDanger::EKind::Cone, S.Flat(), 2600.f, FMath::Max(1.1f * TripSettings::SecondHalfWarn, .6f), HitPower(*Row) * .85f, Boss, S.Id);
			Counter.Way = UnitAngle(YawRad(B.Way) - B.Spin * BeatIndex * .5f + UE_PI);
			Counter.Length = .24f;
		}
	}
	else if (Boss == "PlanetGouda" && B.Act == "Ripples" && BeatIndex == 0 && !B.SecondHalf.bAlive[0])
	{
		const FVector2f Side = Perp((Foes.Soon(Trip, 0.f) - S.Flat()).GetSafeNormal());
		const FVector2f UseSide = Side.IsNearlyZero() ? FVector2f(0.f, 1.f) : Side;
		B.SecondHalf.Spot[0] = S.Flat() + UseSide * (Row->Length * 100.f);
		B.SecondHalf.bAlive[0] = true;
		B.SecondHalf.ActiveLeft = 5.5f;
		PlaceToyCircle(Trip, Foes, B.SecondHalf.Spot[0], 390.f, 5.5f, Boss, S.Id);
	}
}

bool FTripSecondHalf::Step(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, float Dt)
{
	if (!TripSettings::bBossSecondHalf || S.bDead || !S.Info) return false;
	const FTripSecondHalfInfo* Row = Info(S.Info->Name);
	if (!Row) return false;
	FTripBossSecondHalf& H = B.SecondHalf;
	if (!H.bActive)
	{
		if (S.MaxHealth > 0.f && S.Health <= S.MaxHealth * Row->Trigger)
		{
			StartSecondHalf(Trip, Foes, S, B, *Row);
			return S.Info->Name == "SurfVan" && H.bRampOpen;
		}
		return false;
	}

	H.Since += Dt;
	H.Next -= Dt;
	const FName Boss = S.Info->Name;
	const FLinearColor Accent = AccentOf(Boss);
	const FVector CarPos = Trip.Car()->GetActorLocation();
	const FVector2f CarFlat = Flat2(CarPos);
	const FVector CarVel = Trip.Car()->GetState().Velocity;
	const float CarSpeed = float(CarVel.Size2D());
	const float Warn = WarnTime(*Row), Dmg = HitPower(*Row);

	// 1. SurfVan: open back doors act as a launch ramp; driving up from behind launches over the roof and slams the van.
	if (Boss == "SurfVan")
	{
		if (H.bRampOpen)
		{
			H.RampLeft -= Dt;
			S.Vel = FVector::ZeroVector;
			S.RammedUntil = FMath::Max(S.RammedUntil, Trip.Crowd()->Clock() + .2);
			const FVector2f Forward = H.Dir[0].GetSafeNormal(), Side = Perp(Forward);
			H.Spot[0] = S.Flat() - Forward * 520.f;
			const FVector BackL(H.Spot[0].X - Side.X * 260.f, H.Spot[0].Y - Side.Y * 260.f, Trip.FloorAt(H.Spot[0]) + 45.f);
			const FVector BackR(H.Spot[0].X + Side.X * 260.f, H.Spot[0].Y + Side.Y * 260.f, Trip.FloorAt(H.Spot[0]) + 45.f);
			const FVector Roof(S.Pos.X, S.Pos.Y, S.Pos.Z + 280.f);
			Trip.Fx()->Beam(BackL, Roof - FVector(Side.X * 120.f, Side.Y * 120.f, 0.f), 26.f, Accent, .9f);
			Trip.Fx()->Beam(BackR, Roof + FVector(Side.X * 120.f, Side.Y * 120.f, 0.f), 26.f, Accent, .9f);
			Trip.Fx()->Disc(FVector(H.Spot[0].X, H.Spot[0].Y, Trip.FloorAt(H.Spot[0]) + 8.f), 390.f, Accent, .4f);
			const FVector2f ToRamp = CarFlat - H.Spot[0];
			const bool bIntoDoors = FVector2f::DotProduct(Flat2(CarVel).GetSafeNormal(), Forward) > -.1f;
			if (ToRamp.Size() < 520.f && CarSpeed > 350.f && bIntoDoors)
			{
				H.bRampOpen = false;
				H.RampLeft = 0.f;
				S.StopUntil = 0.;
				S.RammedUntil = Trip.Crowd()->Clock() + 1.5;
				Trip.Car()->Toss(FVector(CarVel.X * 1.15, CarVel.Y * 1.15, 1650.));
				const float Chunk = S.MaxHealth * FMath::Clamp(Row->Extra, .05f, .14f);
				S.Health = FMath::Max(S.Health - Chunk, 1.f);
				B.Health = S.Health;
				B.ByRam += Chunk;
				++B.Rams;
				Trip.Fx()->Burst(Roof, 45, 1200.f, Accent, FLinearColor(1.f, .88f, .25f), 1.f);
				RewardAnswer(Trip, Foes, S, B, *Row, 8, .45f, true, TEXT("UP THE VAN RAMP!   /   Roof hit!"));
				return false;
			}
			else if (H.RampLeft <= 0.f)
			{
				H.bRampOpen = false;
				Trip.Noise("VanDoorsClose", S.Pos);
				return false;
			}
			return true;
		}
		else if (H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			OpenVanRamp(Trip, Foes, S, B, *Row);
			return true;
		}
		return false;
	}

	// 2. SharkRider: piggyback sharks swim off alone, draw fin wakes, warn red fin-lanes, then surface as blue ram targets.
	if (Boss == "SharkRider")
	{
		bool bAnyShark = false;
		for (int32 i = 0; i < 2; ++i)
		{
			if (!H.bAlive[i]) continue;
			bAnyShark = true;
			H.Fuse[i] -= Dt;
			// Orbit/patrol independently around the fight.
			const FVector2f ToCar = CarFlat - H.Spot[i];
			const float Far = ToCar.Size();
			const FVector2f GoalDir = (Far > 2200.f ? ToCar.GetSafeNormal() : Perp(ToCar.GetSafeNormal()) * (i == 0 ? 1.f : -1.f));
			H.Dir[i] = (H.Dir[i] * (1.f - FMath::Min(Dt * 2.5f, 1.f)) + GoalDir * FMath::Min(Dt * 2.5f, 1.f)).GetSafeNormal();
			H.Spot[i] += H.Dir[i] * (950.f * Dt);
			const FVector FinPos(H.Spot[i].X, H.Spot[i].Y, Trip.FloorAt(H.Spot[i]) + 35.f);
			FFxWave FinWave;
			FinWave.At = FinPos; FinWave.Yaw = FMath::RadiansToDegrees(YawRad(H.Dir[i])); FinWave.Size = .55f; FinWave.Rise = .8f;
			Trip.Fx()->Wave(FinWave, false);
			Trip.Fx()->Beam(FinPos, FinPos + FVector(0., 0., 160.), 24.f, Accent, .85f);
			if (H.Fuse[i] <= 0.f)
			{
				H.Fuse[i] = 4.6f + .8f * float(i);
				const FVector2f RushWay = (Foes.Soon(Trip, Warn * .85f) - H.Spot[i]).GetSafeNormal();
				H.Dir[i] = RushWay.IsNearlyZero() ? FVector2f(1.f, 0.f) : RushWay;
				FTripDanger& L = Foes.Lane(Trip, H.Spot[i], H.Dir[i], Row->Length * 100.f, Row->Radius * 100.f, Warn, Boss, S.Id);
				L.Damage = Dmg;
				// After lunging, the shark surfaces at the midpoint as a blue ram target.
				const FVector2f Surface = H.Spot[i] + H.Dir[i] * (Row->Length * 45.f);
				PlaceToyCircle(Trip, Foes, Surface, 360.f, Warn + 2.4f, Boss, S.Id);
				H.Spot[i] = Surface;
				Trip.Noise("SharkRises", FinPos);
			}
			if (FVector2f::Distance(CarFlat, H.Spot[i]) < 360.f && CarSpeed > 450.f)
			{
				H.bAlive[i] = false;
				Trip.Splash(FinPos, 2.f);
				RewardAnswer(Trip, Foes, S, B, *Row, 6, .3f, true, TEXT("LOOSE SHARK KNOCKED OUT!"));
			}
		}
		if (!bAnyShark && H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			SpawnLooseSharks(Trip, Foes, S, B, *Row);
		}
		return false;
	}

	// 3. BoardGiant: plants surfboard as a front shield while his rear arc stays open for a flank ram.
	if (Boss == "BoardGiant")
	{
		if (H.ActiveLeft > 0.f)
		{
			H.ActiveLeft -= Dt;
			const FVector2f Side = Perp(H.Dir[0]);
			const FVector BoardL(S.Pos.X + H.Dir[0].X * 320.f - Side.X * 650.f, S.Pos.Y + H.Dir[0].Y * 320.f - Side.Y * 650.f, Trip.FloorAt(S.Flat()) + 120.f);
			const FVector BoardR(S.Pos.X + H.Dir[0].X * 320.f + Side.X * 650.f, S.Pos.Y + H.Dir[0].Y * 320.f + Side.Y * 650.f, Trip.FloorAt(S.Flat()) + 120.f);
			Trip.Fx()->Beam(BoardL, BoardR, 42.f, Accent, .95f);
			if (FVector2f::Distance(CarFlat, H.Spot[0]) < 450.f && CarSpeed > 350.f)
			{
				H.ActiveLeft = 0.f;
				RewardAnswer(Trip, Foes, S, B, *Row, 6, .3f, true, TEXT("BEHIND HIS BOARD!"));
			}
		}
		else if (H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			const FVector2f Aim = (CarFlat - S.Flat()).GetSafeNormal();
			H.Dir[0] = Aim.IsNearlyZero() ? FVector2f(1.f, 0.f) : Aim;
			H.Spot[0] = S.Flat() - H.Dir[0] * 650.f;
			H.ActiveLeft = 4.5f;
			FTripDanger& Shield = Foes.Mark(Trip, FTripDanger::EKind::Cone, S.Flat(), Row->Length * 100.f, Warn, Dmg, Boss, S.Id);
			Shield.Way = H.Dir[0];
			Shield.Length = Row->Extra;
			Shield.Kick = 750.f;
			PlaceToyCircle(Trip, Foes, H.Spot[0], 420.f, H.ActiveLeft, Boss, S.Id);
			Trip.Noise("TinySmash", S.Pos);
		}
		return false;
	}

	// 4. KiteCaptain: crosswind squall lanes flanking a blue tailwind corridor that boosts and grounds him.
	if (Boss == "KiteCaptain")
	{
		if (H.ActiveLeft > 0.f)
		{
			H.ActiveLeft -= Dt;
			const FVector P0(H.Spot[0].X - H.Dir[0].X * 800.f, H.Spot[0].Y - H.Dir[0].Y * 800.f, Trip.FloorAt(H.Spot[0]) + 50.f);
			const FVector P1(H.Spot[0].X + H.Dir[0].X * 800.f, H.Spot[0].Y + H.Dir[0].Y * 800.f, Trip.FloorAt(H.Spot[0]) + 50.f);
			Trip.Fx()->Beam(P0, P1, 34.f, Accent, .85f);
			if (FVector2f::Distance(CarFlat, H.Spot[0]) < 460.f && CarSpeed > 450.f)
			{
				H.ActiveLeft = 0.f;
				S.Lift = 0.f;
				Trip.Noise("CaptainFalls", S.Pos);
				RewardAnswer(Trip, Foes, S, B, *Row, 7, .4f, true, TEXT("TAILWIND!   /   Kite line snapped!"));
			}
		}
		else if (H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			const FVector2f Ahead = (Foes.Soon(Trip, 1.f) - CarFlat).GetSafeNormal();
			const FVector2f Dir = Ahead.IsNearlyZero() ? FVector2f(1.f, 0.f) : Ahead;
			const FVector2f Side = Perp(Dir);
			const float Long = Row->Length * 100.f, Half = Row->Radius * 100.f, Gap = Row->Extra * 100.f;
			const FVector2f Start = CarFlat + Dir * 600.f;
			H.Spot[0] = Start + Dir * (Long * .45f);
			H.Dir[0] = Dir;
			H.ActiveLeft = Warn + 2.8f;
			for (const float Hand : { -1.f, 1.f })
			{
				FTripDanger& L = Foes.Lane(Trip, Start + Side * (Hand * (Gap + Half)), Dir, Long, Half, Warn, Boss, S.Id);
				L.Damage = Dmg;
			}
			PlaceToyCircle(Trip, Foes, H.Spot[0], 450.f, H.ActiveLeft, Boss, S.Id);
			Trip.Noise("FanGust", S.Pos);
		}
		return false;
	}

	// 5. LordThermidor: hot butter puddles ahead + open side flank to tip him over.
	if (Boss == "LordThermidor")
	{
		if (H.ActiveLeft > 0.f)
		{
			H.ActiveLeft -= Dt;
			Trip.Fx()->Disc(FVector(H.Spot[0].X, H.Spot[0].Y, Trip.FloorAt(H.Spot[0]) + 8.f), 360.f, Accent, .35f);
			if (FVector2f::Distance(CarFlat, H.Spot[0]) < 440.f && CarSpeed > 350.f)
			{
				H.ActiveLeft = 0.f;
				RewardAnswer(Trip, Foes, S, B, *Row, 6, .3f, true, TEXT("TIPPED THE LOBSTER!"));
			}
		}
		else if (H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			const FVector2f Aim = (CarFlat - S.Flat()).GetSafeNormal();
			const FVector2f UseAim = Aim.IsNearlyZero() ? FVector2f(1.f, 0.f) : Aim;
			const FVector2f Mid = Foes.Soon(Trip, Warn * .85f);
			const FVector2f Side = Perp(UseAim);
			for (int32 i = -1; i <= 1; ++i)
			{
				Foes.Mark(Trip, FTripDanger::EKind::Circle, Mid + Side * (float(i) * 950.f), Row->Radius * 100.f, Warn, Dmg, Boss, S.Id);
			}
			FTripDanger& Snip = Foes.Mark(Trip, FTripDanger::EKind::Cone, S.Flat(), Row->Length * 100.f, Warn, Dmg, Boss, S.Id);
			Snip.Way = UseAim;
			Snip.Length = Row->Extra;
			H.Spot[0] = S.Flat() + Side * 750.f;
			H.ActiveLeft = 4.5f;
			PlaceToyCircle(Trip, Foes, H.Spot[0], 390.f, H.ActiveLeft, Boss, S.Id);
			Trip.Noise("ThermidorButter", S.Pos);
		}
		return false;
	}

	// 6. BigBrenda: lays 3 golden eggs; drive over them to smash before they hatch, smashing all 3 opens her.
	if (Boss == "BigBrenda")
	{
		int32 Remaining = 0;
		int32 SmashedThisStep = 0;
		for (int32 i = 0; i < 3; ++i)
		{
			if (!H.bAlive[i]) continue;
			H.Fuse[i] -= Dt;
			const FVector EggAt(H.Spot[i].X, H.Spot[i].Y, Trip.FloorAt(H.Spot[i]) + 20.f);
			Trip.Fx()->LightBeam(EggAt, EggAt + FVector(0., 0., 520.), 48.f, Accent, .8f, .45f);
			if (FVector2f::Distance(CarFlat, H.Spot[i]) < 390.f)
			{
				H.bAlive[i] = false;
				++SmashedThisStep;
				++H.Count;
				Trip.Fx()->Burst(EggAt + FVector(0., 0., 70.), 30, 850.f, Accent, FLinearColor(1.f, .98f, .85f), .8f);
				Trip.Noise("EggOmelette", EggAt);
				Trip.TakeStars(5, 0);
				Trip.Car()->AddBoost(.25f);
				continue;
			}
			if (H.Fuse[i] <= 0.f)
			{
				H.bAlive[i] = false;
				Foes.Mark(Trip, FTripDanger::EKind::Circle, H.Spot[i], Row->Radius * 100.f, Warn, Dmg, Boss, S.Id).Kick = 550.f;
				Trip.Noise("EggHatch", EggAt);
				const FVector2f HatchAt = H.Spot[i];
				ARoadTrip* TripPtr = &Trip;
				Foes.Later.Add([TripPtr, HatchAt]
				{
					for (int32 k = 0; k < 4 && TripPtr->Crowd()->Alive() < TripSettings::Limit + 100; ++k)
					{
						const float A = k * (UE_TWO_PI / 4.f);
						TripPtr->Send("SmallSurfer", HatchAt + UnitAngle(A) * 240.f);
					}
				});
				continue;
			}
			++Remaining;
		}
		if (SmashedThisStep > 0 && Remaining == 0 && H.State == 1)
		{
			H.State = 0;
			RewardAnswer(Trip, Foes, S, B, *Row, 6, .25f, true, TEXT("ALL EGGS SCRAMBLED!"));
		}
		else if (Remaining == 0 && H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			LayBrendaEggs(Trip, Foes, S, B, *Row);
		}
		return false;
	}

	// 7. ExcessBaggage: scattered suitcase impact warnings + lost-and-found tag sitting in the safe gap.
	if (Boss == "ExcessBaggage")
	{
		if (H.ActiveLeft > 0.f)
		{
			H.ActiveLeft -= Dt;
			const FVector TagAt(H.Spot[0].X, H.Spot[0].Y, Trip.FloorAt(H.Spot[0]) + 25.f);
			Trip.Fx()->LightBeam(TagAt, TagAt + FVector(0., 0., 560.), 42.f, Accent, .85f, .45f);
			if (FVector2f::Distance(CarFlat, H.Spot[0]) < 430.f)
			{
				H.ActiveLeft = 0.f;
				RewardAnswer(Trip, Foes, S, B, *Row, 6, .35f, true, TEXT("BAGGAGE CLAIMED!"));
			}
		}
		else if (H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			const float OrbitR = Row->Length * 100.f, BagR = Row->Radius * 100.f;
			const float Base = YawRad(CarFlat - S.Flat());
			for (int32 i = 0; i < 4; ++i)
			{
				const FVector2f P = S.Flat() + UnitAngle(Base + i * (UE_PI * .5f)) * OrbitR;
				Foes.Mark(Trip, FTripDanger::EKind::Circle, P, BagR, Warn, Dmg, Boss, S.Id);
			}
			H.Angle = Base + UE_PI * .25f;
			H.Spot[0] = S.Flat() + UnitAngle(H.Angle) * OrbitR;
			H.ActiveLeft = 5.f;
			PlaceToyCircle(Trip, Foes, H.Spot[0], 390.f, H.ActiveLeft, Boss, S.Id);
			Trip.Noise("BaggageLid", S.Pos);
		}
		return false;
	}

	// 8. CuckooKlaus: rewound time once; reverse-hand chimes and safe inner pendulum pocket.
	if (Boss == "CuckooKlaus")
	{
		if (H.ActiveLeft > 0.f)
		{
			H.ActiveLeft -= Dt;
			H.Spot[0] = S.Flat();
			const float HandA = -H.Since * 2.4f;
			const FVector From(S.Pos.X, S.Pos.Y, Trip.FloorAt(S.Flat()) + 90.f);
			const FVector2f Tip2 = S.Flat() + UnitAngle(HandA) * 900.f;
			Trip.Fx()->Beam(From, FVector(Tip2.X, Tip2.Y, Trip.FloorAt(Tip2) + 90.f), 26.f, Accent, .9f);
			if (FVector2f::Distance(CarFlat, S.Flat()) < 540.f && CarSpeed > 450.f)
			{
				H.ActiveLeft = 0.f;
				RewardAnswer(Trip, Foes, S, B, *Row, 7, .35f, true, TEXT("PENDULUM JAMMED!"));
			}
		}
		else if (H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			// Twin opposite reverse clock-hand cones warn where the clock sweeps back.
			const float Base = YawRad(CarFlat - S.Flat()) + .55f * B.Spin;
			for (int32 i = 0; i < 2; ++i)
			{
				FTripDanger& Hand = Foes.Mark(Trip, FTripDanger::EKind::Cone, S.Flat(), 2600.f, Warn, Dmg, Boss, S.Id);
				Hand.Way = UnitAngle(Base + i * UE_PI);
				Hand.Length = .24f;
			}
			H.Spot[0] = S.Flat();
			H.ActiveLeft = Warn + 1.8f;
			PlaceToyCircle(Trip, Foes, S.Flat(), 520.f, H.ActiveLeft, Boss, S.Id);
			Trip.Noise("KlausCuckoo", S.Pos);
		}
		return false;
	}

	// 9. PlanetGouda: bouncy moon-cheese pads let you vault over his crater ripples.
	if (Boss == "PlanetGouda")
	{
		bool bAnyPad = false;
		if (H.ActiveLeft > 0.f)
		{
			H.ActiveLeft -= Dt;
			for (int32 i = 0; i < 2; ++i)
			{
				if (!H.bAlive[i]) continue;
				bAnyPad = true;
				const FVector PadAt(H.Spot[i].X, H.Spot[i].Y, Trip.FloorAt(H.Spot[i]) + 15.f);
				Trip.Fx()->Disc(PadAt, 370.f, Accent, .42f);
				if (FVector2f::Distance(CarFlat, H.Spot[i]) < 390.f)
				{
					H.bAlive[i] = false;
					const float Up = FMath::Max(Row->Extra * 100.f, 1100.f);
					Trip.Car()->Toss(FVector(CarVel.X, CarVel.Y, Up));
					RewardAnswer(Trip, Foes, S, B, *Row, 6, .3f, true, TEXT("CHEESE BOUNCE!"));
				}
			}
		}
		else
		{
			H.bAlive[0] = H.bAlive[1] = false;
		}
		if (!bAnyPad && H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			const float Band = Row->Radius * 100.f;
			FTripDanger& Ring = Foes.Mark(Trip, FTripDanger::EKind::Donut, S.Flat(), Band * 2.5f, Warn, Dmg, Boss, S.Id);
			Ring.Length = Band * 1.5f;
			const FVector2f Side = Perp((CarFlat - S.Flat()).GetSafeNormal());
			const FVector2f UseSide = Side.IsNearlyZero() ? FVector2f(0.f, 1.f) : Side;
			for (int32 i = 0; i < 2; ++i)
			{
				H.Spot[i] = S.Flat() + UseSide * ((i == 0 ? -1.f : 1.f) * Row->Length * 100.f);
				H.bAlive[i] = true;
				PlaceToyCircle(Trip, Foes, H.Spot[i], 390.f, 6.f, Boss, S.Id);
			}
			H.ActiveLeft = 6.f;
			Trip.Noise("GoudaRingBack", S.Pos);
		}
		return false;
	}

	// 10. SurferKing: shifting Royal Break lanes across his roped court with a wide moving safe eye.
	if (Boss == "SurferKing")
	{
		if (H.ActiveLeft > 0.f)
		{
			H.ActiveLeft -= Dt;
			const FVector EyeAt(H.Spot[0].X, H.Spot[0].Y, Trip.FloorAt(H.Spot[0]) + 20.f);
			Trip.Fx()->LightBeam(EyeAt, EyeAt + FVector(0., 0., 680.), 55.f, Accent, .9f, .45f);
			if (FVector2f::Distance(CarFlat, H.Spot[0]) < 430.f && CarSpeed > 450.f)
			{
				H.ActiveLeft = 0.f;
				RewardAnswer(Trip, Foes, S, B, *Row, 8, .4f, true, TEXT("THROUGH THE ROYAL BREAK!"));
			}
		}
		else if (H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			const FVector2f Center = B.Court > 0.f ? B.Middle : S.Flat();
			H.Angle += UE_PI * .5f;
			const FVector2f Dir = UnitAngle(H.Angle), Side = Perp(Dir);
			const float Half = Row->Radius * 100.f, Long = Row->Length * 100.f, EyeHalf = Row->Extra * 50.f;
			for (const float Hand : { -1.f, 1.f })
			{
				FTripDanger& L = Foes.Lane(Trip, Center + Side * (Hand * (EyeHalf + Half)) - Dir * (Long * .5f), Dir, Long, Half, Warn, Boss, S.Id);
				L.Damage = Dmg;
			}
			H.Spot[0] = Center + Dir * 650.f;
			H.ActiveLeft = 5.5f;
			PlaceToyCircle(Trip, Foes, H.Spot[0], 430.f, H.ActiveLeft, Boss, S.Id);
			Trip.Noise("KingWave", S.Pos);
		}
	}
	return false;
}

bool FTripSecondHalf::TriggerNow(ARoadTrip& Trip)
{
	if (!TripSettings::bBossSecondHalf || Trip.IsOver()) return false;
	FTripFoes& Foes = Trip.Enemies();
	for (FTripBoss& B : Foes.Alive)
	{
		FSurfer* S = Trip.Crowd()->Find(B.Id);
		if (!S || S->bDead) continue;
		const FTripSecondHalfInfo* Row = Info(S->Info->Name);
		if (!Row) continue;
		const float Target = S->MaxHealth * Row->Trigger;
		if (S->Health > Target) { S->Health = Target; B.Health = Target; }
		if (!B.SecondHalf.bActive) StartSecondHalf(Trip, Foes, *S, B, *Row);
		return true;
	}
	return false;
}

void FTripSecondHalf::Keep(const ARoadTrip& Trip, FJsonObject& Out)
{
	TArray<TSharedPtr<FJsonValue>> List;
	for (const FTripBoss& B : Trip.Foes.Alive)
	{
		if (!B.SecondHalf.bActive) continue;
		const FSurfer* S = Trip.Crowd() ? Trip.Crowd()->Find(B.Id) : nullptr;
		if (!S || S->bDead || !S->Info) continue;
		const TSharedRef<FJsonObject> Row = MakeShared<FJsonObject>();
		Row->SetStringField(TEXT("name"), S->Info->Name.ToString());
		Row->SetNumberField(TEXT("healthShare"), FMath::Clamp(S->Health / FMath::Max(S->MaxHealth, 1.f), .02f, 1.f));
		Row->SetNumberField(TEXT("phase"), B.Phase);
		Row->SetNumberField(TEXT("fought"), B.Fought);
		Row->SetNumberField(TEXT("rams"), B.Rams);
		Row->SetNumberField(TEXT("spin"), B.Spin);
		Row->SetBoolField(TEXT("rewound"), B.SecondHalf.bRewound);
		Row->SetNumberField(TEXT("state"), B.SecondHalf.State);
		Row->SetNumberField(TEXT("answered"), B.SecondHalf.Answered);
		Row->SetNumberField(TEXT("next"), FMath::Max(B.SecondHalf.Next, .5f));
		Row->SetNumberField(TEXT("angle"), B.SecondHalf.Angle);
		Row->SetBoolField(TEXT("court"), B.Court > 0.f);
		List.Add(MakeShared<FJsonValueObject>(Row));
	}
	if (List.Num()) Out.SetArrayField(TEXT("secondHalfBosses"), List);
}

void FTripSecondHalf::Resume(ARoadTrip& Trip, const FJsonObject& From)
{
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	if (!From.TryGetArrayField(TEXT("secondHalfBosses"), List) || !List) return;
	for (const TSharedPtr<FJsonValue>& Val : *List)
	{
		const TSharedPtr<FJsonObject>* Obj = nullptr;
		if (!Val.IsValid() || !Val->TryGetObject(Obj) || !Obj || !Obj->IsValid()) continue;
		FString BossStr;
		if (!(*Obj)->TryGetStringField(TEXT("name"), BossStr) || BossStr.IsEmpty()) continue;
		const FName BossName(*BossStr);
		if (!Info(BossName)) continue;
		// Respawn the active boss directly into its saved second half without re-running the one-time entry burst.
		FSurfer& S = Trip.Foes.SendBoss(Trip, 45.f, BossName);
		if (!Trip.BossId) Trip.BossId = S.Id;
		FTripBoss* Found = Trip.Foes.Alive.FindByPredicate([&S](const FTripBoss& X) { return X.Id == S.Id; });
		if (!Found) continue;
		double Share = .45, Fought = 0., Spin = 1., Next = 4., Angle = 0.;
		int32 Phase = 1, Rams = 0, State = 0, Answered = 0;
		bool bRewound = false, bCourt = false;
		(*Obj)->TryGetNumberField(TEXT("healthShare"), Share);
		(*Obj)->TryGetNumberField(TEXT("phase"), Phase);
		(*Obj)->TryGetNumberField(TEXT("fought"), Fought);
		(*Obj)->TryGetNumberField(TEXT("rams"), Rams);
		(*Obj)->TryGetNumberField(TEXT("spin"), Spin);
		(*Obj)->TryGetBoolField(TEXT("rewound"), bRewound);
		(*Obj)->TryGetNumberField(TEXT("state"), State);
		(*Obj)->TryGetNumberField(TEXT("answered"), Answered);
		(*Obj)->TryGetNumberField(TEXT("next"), Next);
		(*Obj)->TryGetNumberField(TEXT("angle"), Angle);
		(*Obj)->TryGetBoolField(TEXT("court"), bCourt);

		S.Health = S.MaxHealth * FMath::Clamp(float(Share), .02f, 1.f);
		Found->Health = S.Health;
		Found->Phase = FMath::Clamp(Phase, 0, 2);
		if (Found->Acts.Num()) Found->Moves = Found->Acts[FMath::Min(Found->Phase, Found->Acts.Num() - 1)];
		Found->Fought = float(Fought);
		Found->Rams = Rams;
		Found->Spin = float(Spin);
		Found->SecondHalf.bActive = true;
		Found->SecondHalf.bRewound = bRewound;
		Found->SecondHalf.State = State;
		Found->SecondHalf.Answered = Answered;
		Found->SecondHalf.Next = FMath::Max(float(Next), .5f);
		Found->SecondHalf.Angle = float(Angle);
		if (bCourt && TripSettings::KingCourt > 0.f)
		{
			const FVector CarAt = Trip.Car()->GetActorLocation();
			Found->Middle = (Flat2(CarAt) + S.Flat()) * .5f;
			Found->Court = TripSettings::KingCourt * 100.f;
		}
	}
}

void FTripSecondHalf::Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float /*H*/)
{
	if (!TripSettings::bBossSecondHalf || !Trip.Crowd()) return;
	for (const FTripBoss& B : Trip.Foes.BossesHere())
	{
		if (!B.SecondHalf.bActive) continue;
		const FSurfer* S = Trip.Crowd()->Find(B.Id);
		if (!S || S->bDead || !S->Info) continue;
		const FTripSecondHalfInfo* Row = Info(S->Info->Name);
		if (!Row) continue;
		const float In = Sign::Pop(B.SecondHalf.Since / .35f);
		const FString Banner = Row->Title.ToUpper() + TEXT("   —   ") + Row->Hint;
		const float Wide = FMath::Clamp(Sign::Measure(Banner, Sign::Font(Sign::EFont::ExtraBold, 24)).X + 64.f, 340.f, W - 80.f);
		const float High = 48.f;
		const FVector2f At((W - Wide) * .5f, 126.f);
		const Sign::FPainter Q = P.Group(At, { Wide, High }, In, 0.f, { .5f, .5f });
		Q.Plate(Sign::EPlate::Mustard, { 0.f, 0.f }, { Wide, High });
		Q.Text(Banner, { Wide * .5f, 10.f }, Sign::EFont::ExtraBold, 24, Sign::Ink, Sign::EAlign::Center);
		P.Layer = Q.Layer;
		return;
	}
}
