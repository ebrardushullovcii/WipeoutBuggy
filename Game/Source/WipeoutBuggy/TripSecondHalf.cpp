// Road Trip bosses' second halves: every one of the bosses changes the fight once at <= 50% health,
// in a way that fits who they are and that the player answers by driving (not waiting).
// Every damaging hazard warns on the ground via FTripDanger with escape room for the slowest car (Lawnmower, 11 m/s)
// and routes damage through FTripFoes::Hit -> Spare (at most ~1/3 of a car in 14 seconds).
#include "TripSecondHalf.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "TripBook.h"
#include "RoadTrip.h"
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
		if (Boss == "RiggedRita") return FLinearColor(1.f, .35f, .8f);
		if (Boss == "RedLightFred") return FLinearColor(.25f, 1.f, .35f);
		if (Boss == "Lefty") return FLinearColor(.25f, .85f, .75f);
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
	++B.SecondHalf.Answered; Trip.Meta.Count("BossTricks", 1.f);
	if (Stars > 0) Trip.TakeStars(Stars, 0);
	if (Boost > 0.f) Trip.Car()->AddBoost(Boost);
	if (!Row.EffectSound.IsNone() && Row.EffectSound != "None") Trip.Noise(Row.EffectSound, S.Pos);
	if (Callout && *Callout) Trip.Say(Callout, true);
	if (bOpenBoss && B.Open <= .2f && !B.bKneels)
	{
		Foes.Opens(Trip, S, B);
		if (B.Open > 0.f && TripSettings::bChallenges && FTripBook::Get().IsOpen("Feature", "SlowClap")) { B.Open += 1.5f; S.StopUntil += 1.5; }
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
	// A row of eggs on the car's way, left and right in turns, with time for all three.
	const FVector2f Here = Foes.Soon(Trip, .3f), Motion = Flat2(Trip.Car()->GetState().Velocity), Way = Motion.SizeSquared() > 350.f * 350.f ? Motion.GetSafeNormal() : (Here - S.Flat()).GetSafeNormal();
	const float Dist = Row.Length * 100.f, Fuse = FMath::Max(Row.Extra, 3.2f);
	for (int32 i = 0; i < 3; ++i)
	{
		H.Spot[i] = Here + Way * (Dist * (i + 1)) + Perp(Way) * (i % 2 ? 500.f : -500.f);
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
	Trip.Fx()->Burst(Floor + FVector(0, 0, 120), 45, 1.6f, Accent, FLinearColor(1.f, .95f, .7f), .9f);
	Trip.Car()->Shake(.5f);
	Trip.Say(S.Info->DisplayName + TEXT(": ") + Row.Title + TEXT("   /   ") + Row.Hint, true);
	if (!Row.Sound.IsNone() && Row.Sound != "None") Trip.Noise(Row.Sound, S.Pos);

	if (Boss == "SurfVan") OpenVanRamp(Trip, Foes, S, B, Row);
	else if (Boss == "SharkRider") SpawnLooseSharks(Trip, Foes, S, B, Row);
	else if (Boss == "BigBrenda") LayBrendaEggs(Trip, Foes, S, B, Row);
	else
	{
		// The others finish what they're doing first.
		H.Next = .2f;
		if (Boss == "CuckooKlaus" && !H.bRewound)
		{
			// Turns time back, and a little of his health with it. Only once.
			H.bRewound = true;
			S.Health = FMath::Min(S.Health + S.MaxHealth * FMath::Clamp(Row.Extra, .04f, .15f), S.MaxHealth * .62f);
			B.Health = S.Health;
		}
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
			Row.Radius = FMath::Max(R.Num("Radius"), .05f);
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
				Trip.Fx()->Burst(Roof, 45, 1.7f, Accent, FLinearColor(1.f, .88f, .25f), 1.f);
				RewardAnswer(Trip, Foes, S, B, *Row, 8, .45f, true, TEXT("Up the van and onto the roof!"));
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
				RewardAnswer(Trip, Foes, S, B, *Row, 6, .3f, true, TEXT("One shark less!"));
			}
		}
		if (!bAnyShark && H.Next <= 0.f)
		{
			H.Next = Row->Cooldown;
			SpawnLooseSharks(Trip, Foes, S, B, *Row);
		}
		return false;
	}

	// 3. BigBrenda: lays 3 golden eggs; drive over them to smash before they hatch, smashing all 3 opens her.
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
				Trip.Fx()->Burst(EggAt + FVector(0., 0., 70.), 30, 1.2f, Accent, FLinearColor(1.f, .98f, .85f), .8f);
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
		// One may hatch. Two that don't are enough to stop her.
		H.State += SmashedThisStep;
		if (Remaining == 0 && H.State > 2)
		{
			H.State = 0;
			RewardAnswer(Trip, Foes, S, B, *Row, 6, .25f, true, TEXT("Scrambled eggs!"));
		}
		else if (Remaining == 0 && H.Next <= 0.f)
		{
			H.Next = Row->Cooldown; H.State = 0;
			LayBrendaEggs(Trip, Foes, S, B, *Row);
		}
		return false;
	}

	return Go(Trip, Foes, S, B, *Row, Dt);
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


// ---------------------------------------------------------------- the ones who stop everything else for it

void FTripSecondHalf::Begin(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	const FName Boss = S.Info->Name;
	const FVector2f Here = Foes.Soon(Trip, 0.f), Motion = Flat2(Trip.Car()->GetState().Velocity), To = Here - S.Flat();
	const FVector2f Aim = To.IsNearlyZero() ? FVector2f(1.f, 0.f) : To.GetSafeNormal(), Way = Motion.SizeSquared() > 350.f * 350.f ? Motion.GetSafeNormal() : -Aim, Side = Perp(Way);
	const float Warn = WarnTime(Row), Dmg = HitPower(Row);
	B.Act = NAME_None; B.Behind = 0.f;
	++H.Count; H.State = 1; H.Beat = 0.f; H.Angle = 0.f; H.ActiveLeft = Row.Length;
	for (int32 i = 0; i < 3; ++i) { H.bAlive[i] = false; H.bFlies[i] = false; H.Fuse[i] = 0.f; }
	if (H.Count > 1) Trip.Say(Row.Hint, true);
	if (Boss == "BoardGiant") { H.Dir[0] = Aim; H.Beat = .3f; Trip.Noise("TinySmash", S.Pos); }
	else if (Boss == "KiteCaptain")
	{
		// His three pegs stand on the car's way like a slalom.
		for (int32 i = 0; i < 3; ++i) { H.bAlive[i] = true; H.Spot[i] = Here + Way * (2200.f + 2400.f * i) + Side * (i % 2 ? 450.f : -450.f); }
		H.Beat = 1.2f;
		Trip.Noise("FanGust", S.Pos);
	}
	else if (Boss == "LordThermidor")
	{
		// All around the car, so one of them can always be between the two.
		for (int32 i = 0; i < 3; ++i) { H.bAlive[i] = true; H.Spot[i] = Here + Way * 1400.f + UnitAngle(YawRad(Aim) + UE_PI + (i - 1) * 1.15f) * 1300.f; }
		H.Beat = 1.1f;
		Trip.Noise("ThermidorPours", S.Pos);
	}
	else if (Boss == "ExcessBaggage")
	{
		const FVector2f Across = Perp(Aim);
		for (int32 i = 0; i < 3; ++i)
		{
			H.bAlive[i] = true; H.Fuse[i] = Warn;
			// Between the two of them, so whoever drives at him already has one in front of the car.
			H.Spot[i] = S.Flat() + Aim * FMath::Clamp(To.Size() * .5f, 1200.f, 2000.f) + Across * ((i - 1) * 750.f);
			Foes.Throw(Trip, S.Pos + FVector(0, 0, 200), H.Spot[i], Warn / FMath::Max(TripSettings::Warning, .1f), Row.Radius * 100.f, Dmg, Boss, S.Id);
		}
		Trip.Noise("BaggageBurst", S.Pos);
	}
	else if (Boss == "CuckooKlaus")
	{
		// The hand starts behind the car and goes the way the car has to go. It goes the way the car is already turning.
		const float Turn = Motion.X * -Aim.Y + Motion.Y * Aim.X;
		B.Spin = Turn < 0.f ? -1.f : 1.f;
		H.Dir[0] = Aim;
		FTripDanger& D = Foes.Lane(Trip, S.Flat(), UnitAngle(YawRad(Aim) - B.Spin * 1.3f), 3000.f, 170.f, Warn, Boss, S.Id);
		D.Damage = Dmg; D.Turns = B.Spin * Row.Radius; D.Ends = D.Lands + Row.Length - 1.5f;
		Trip.Noise("KlausCuckoo", S.Pos);
	}
	else if (Boss == "PlanetGouda")
	{
		const FVector2f Across = Perp(Aim);
		FTripDanger& Ring = Foes.Mark(Trip, FTripDanger::EKind::Donut, S.Flat(), Row.Radius * 250.f, Warn, Dmg, Boss, S.Id);
		Ring.Length = Row.Radius * 150.f;
		for (int32 i = 0; i < 2; ++i) { H.bAlive[i] = true; H.Spot[i] = Here + Way * 2000.f + Across * (i ? 700.f : -700.f); PlaceToyCircle(Trip, Foes, H.Spot[i], 390.f, Row.Length, Boss, S.Id); }
		Trip.Noise("GoudaRingBack", S.Pos);
	}
	else if (Boss == "SurferKing") { H.Spot[0] = Here; H.Fuse[0] = 0.f; H.Fuse[1] = 0.f; Trip.Noise("KingTantrum", S.Pos); }
	else BeginNew(Trip, Foes, S, B, Row);
}

void FTripSecondHalf::Finish(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	const int32 Id = S.Id;
	Foes.Dangers.RemoveAll([Id](const FTripDanger& D) { return D.Owner == Id; });
	H.State = 0; H.ActiveLeft = 0.f; H.Next = Row.Cooldown;
	for (bool& b : H.bAlive) b = false;
	S.Lift = 0.f; S.Pos.Z = Trip.FloorAt(S.Flat());
	S.Boss.Act = EBossAct::None;
	B.Act = NAME_None; B.Time = 0.f;
}

bool FTripSecondHalf::Go(ARoadTrip& Trip, FTripFoes& Foes, FSurfer& S, FTripBoss& B, const FTripSecondHalfInfo& Row, float Dt)
{
	FTripBossSecondHalf& H = B.SecondHalf;
	ACrowd& C = *Trip.Crowd();
	AFxField& Fx = *Trip.Fx();
	const FName Boss = S.Info->Name;
	const FLinearColor Accent = AccentOf(Boss);
	const FVector2f Here = Foes.Soon(Trip, 0.f), Motion = Flat2(Trip.Car()->GetState().Velocity), To = Here - S.Flat();
	const float Speed = Motion.Size(), Far = To.Size(), Warn = WarnTime(Row), Dmg = HitPower(Row);
	const auto Ground = [&](const FVector2f& P, float Up) { return FVector(P.X, P.Y, Trip.FloorAt(P) + Up); };
	if (!H.State)
	{
		// Never in the middle of a move, and never while he's open.
		if (H.Next <= 0.f && B.Act.IsNone() && B.Open <= 0.f && !B.bKneels && !S.bUnder && Far < 5500.f && C.Clock() > S.StopUntil) Begin(Trip, Foes, S, B, Row);
		else return false;
	}
	const auto Won = [&](int32 Stars, const TCHAR* Line) { Finish(Trip, Foes, S, B, Row); RewardAnswer(Trip, Foes, S, B, Row, Stars, .35f, true, Line); };
	const bool bUp = Boss == "KiteCaptain";
	if ((H.ActiveLeft -= Dt) <= 0.f || Far > 9000.f) { const bool bSlams = Boss == "BoardGiant" && Far < 2700.f; Finish(Trip, Foes, S, B, Row); if (bSlams) Foes.StartMove(Trip, S, B, "Slam"); return false; }
	H.Beat -= Dt;

	if (Boss == "BoardGiant")
	{
		// Everything bounces off his board. He turns slowly, so the way round is open.
		const float Off = FMath::FindDeltaAngleRadians(YawRad(H.Dir[0]), YawRad(To));
		H.Dir[0] = UnitAngle(YawRad(H.Dir[0]) + FMath::Clamp(Off, -Row.Radius * Dt, Row.Radius * Dt));
		Foes.Walk(Trip, S, H.Dir[0], 0.f, Dt);
		S.Yaw = FMath::RadiansToDegrees(YawRad(H.Dir[0]));
		C.Play(S, ESurferClip::SpecialLoop); C.Wear(S, .15f, .2f);
		const FVector2f Mid = S.Flat() + H.Dir[0] * 330.f, Wide = Perp(H.Dir[0]) * 680.f;
		for (int32 i = 0; i < 3; ++i) Fx.Beam(Ground(Mid - Wide, 90.f + 150.f * i), Ground(Mid + Wide, 90.f + 150.f * i), 110.f, Accent, .35f);
		// This is where he has no eyes.
		Fx.Disc(Ground(S.Flat() - H.Dir[0] * 800.f, 12.f), 520.f, FLinearColor(.1f, .7f, 1.f), .4f);
		if (H.Beat <= 0.f)
		{
			H.Beat = 2.6f;
			FTripDanger& D = Foes.Mark(Trip, FTripDanger::EKind::Cone, S.Flat(), 2000.f, Warn, Dmg, Boss, S.Id);
			D.Way = H.Dir[0]; D.Length = .42f; D.Kick = 700.f;
		}
		if (Far < 2000.f && FMath::Abs(Off) > 1.7f) { Won(6, TEXT("Behind you!")); return true; }
		return true;
	}
	if (bUp)
	{
		// Up he goes, out of reach. Three ropes hold his kite, and the car can tear out the pegs.
		const float Wants = 1400.f;
		S.Lift = FMath::FInterpTo(S.Lift, Wants, Dt, 2.2f);
		int32 Left = 0; FVector2f Mid = FVector2f::ZeroVector;
		const FVector2f Way = Speed > 350.f ? Motion / Speed : FVector2f::ZeroVector;
		for (int32 i = 0; i < 3; ++i) if (H.bAlive[i])
		{
			// A peg that was missed is put in again further on.
			if (const FVector2f Off = H.Spot[i] - Here; !Way.IsZero() && FVector2f::DotProduct(Off, Way) < -1300.f) H.Spot[i] = Here + Way * (3000.f + 1000.f * i) + Perp(Way) * (i % 2 ? 400.f : -400.f);
			if (FVector2f::Distance(H.Spot[i], Here) < 460.f)
			{
				H.bAlive[i] = false; Fx.Burst(Ground(H.Spot[i], 80.f), 24, 1.2f, Accent, FLinearColor::White, .6f); Trip.Noise("CaptainSwitch", Ground(H.Spot[i], 0.f)); Trip.TakeStars(3, 0);
				S.Lift = FMath::Max(S.Lift - 420.f, 500.f);
				continue;
			}
			++Left; Mid += H.Spot[i];
			Fx.Beam(Ground(H.Spot[i], 0.f), Ground(H.Spot[i], 260.f), 46.f, FLinearColor(1.f, .55f, .1f), .5f);
			Fx.Beam(Ground(H.Spot[i], 220.f), S.Pos + FVector(0, 0, 150), 12.f, FLinearColor::White, .6f);
			Fx.Disc(Ground(H.Spot[i], 12.f), 440.f, FLinearColor(.1f, .7f, 1.f), .4f);
		}
		if (!Left)
		{
			const FVector2f At = S.Flat();
			Won(7, TEXT("No strings attached!"));
			Fx.Splash(Ground(At, 0.f), 2.4f); Trip.Noise("CaptainFalls", S.Pos);
			return true;
		}
		// He hangs a good bit ahead, where he can be seen, and throws what he has.
		const FVector2f Goal = Here + (Way.IsZero() ? To.GetSafeNormal() * -1.f : Way) * 2600.f, Move = (Goal - S.Flat()) * FMath::Min(Dt * 1.8f, 1.f);
		const FVector2f P = S.Flat() + Move;
		S.Pos = FVector(P.X, P.Y, Trip.FloorAt(P) + S.Lift); S.Vel = FVector::ZeroVector;
		S.Yaw = FMath::RadiansToDegrees(YawRad(To));
		C.Play(S, ESurferClip::SpecialLoop); C.Wear(S, .15f, .2f);
		if (H.Beat <= 0.f)
		{
			H.Beat = 1.25f;
			const float A = Trip.Dice.FRand() * UE_TWO_PI;
			Foes.Throw(Trip, S.Pos, Foes.Soon(Trip, Warn) + UnitAngle(A) * Trip.Dice.FRandRange(150.f, 800.f), Warn / FMath::Max(TripSettings::Warning, .1f), 300.f, Dmg, Boss, S.Id);
		}
		return true;
	}
	if (Boss == "LordThermidor")
	{
		// Butter everywhere, and he only knows one way: straight at the car. Keep a puddle between you and him.
		for (int32 i = 0; i < 3; ++i)
		{
			if (FVector2f::Distance(H.Spot[i], Here) > 3200.f && B.Act.IsNone()) H.Spot[i] = Here + (Speed > 350.f ? Motion / Speed : -To.GetSafeNormal()) * 2000.f + UnitAngle(i * 2.1f) * 900.f;
			Fx.Disc(Ground(H.Spot[i], 12.f), Row.Radius * 100.f, FLinearColor(1.f, .85f, .25f), .65f);
			Fx.Disc(Ground(H.Spot[i], 16.f), Row.Radius * 55.f, FLinearColor(1.f, .96f, .6f), .6f);
			if (B.Act == "Charge" && S.Boss.Act == EBossAct::Charge && FVector2f::Distance(H.Spot[i], S.Flat()) < Row.Radius * 100.f + 180.f)
			{
				Fx.Burst(Ground(H.Spot[i], 60.f), 40, 1.4f, FLinearColor(1.f, .85f, .25f), FLinearColor::White, .3f);
				Trip.Noise("ThermidorTip", S.Pos); Trip.Splash(S.Pos, 2.f);
				Won(7, TEXT("He slipped on his own butter!"));
				return true;
			}
		}
		if (B.Act.IsNone() && H.Beat <= 0.f && B.Open <= 0.f)
		{
			if (Far > 900.f && Far < 5000.f && Foes.StartMove(Trip, S, B, "Charge")) { B.Left = 0; H.Beat = 1.1f; return false; }
		}
		if (!B.Act.IsNone() || B.Open > 0.f) return false;
		// Nothing but charges until the butter is gone.
		Foes.Walk(Trip, S, To.GetSafeNormal(), Far > 2400.f ? 900.f : Far < 1500.f ? -700.f : 0.f, Dt);
		return true;
	}
	if (Boss == "ExcessBaggage")
	{
		int32 Left = 0;
		for (int32 i = 0; i < 3; ++i) if (H.bAlive[i])
		{
			++Left;
			if (H.Fuse[i] > 0.f && !H.bFlies[i]) { H.Fuse[i] -= Dt; continue; }
			if (H.bFlies[i])
			{
				H.Spot[i] += H.Dir[i] * (4200.f * Dt); H.Fuse[i] -= Dt;
				for (FSurfer* O : C.Gather(H.Spot[i], 260.f)) if (!O->Info->bBoss) { O->Kick = FVector(H.Dir[i].X * 1100., H.Dir[i].Y * 1100., 700.); C.Hurt(*O, 60.f * Trip.ToughNow(), { INDEX_NONE, "Ram" }); O->Kick = FVector::ZeroVector; }
				if (FVector2f::Distance(H.Spot[i], S.Flat()) < 620.f) { Fx.Burst(Ground(H.Spot[i], 150.f), 40, 1.5f, Accent, FLinearColor::White, .5f); Trip.Noise("BaggageUnpack", S.Pos); Won(7, TEXT("Return to sender!")); return true; }
				if (H.Fuse[i] <= 0.f) { H.bAlive[i] = false; Fx.Burst(Ground(H.Spot[i], 90.f), 14, 1.0f, Accent, FLinearColor::White, .3f); continue; }
			}
			else if (FVector2f::Distance(H.Spot[i], Here) < 480.f && Speed > 400.f)
			{
				// Roughly at him is good enough.
				const FVector2f Way = Motion / Speed, At = (S.Flat() - H.Spot[i]).GetSafeNormal();
				H.Dir[i] = FVector2f::DotProduct(Way, At) > .4f ? At : Way;
				H.bFlies[i] = true; H.Fuse[i] = 1.3f; Trip.Noise("PinballBonk", Ground(H.Spot[i], 0.f)); Trip.TakeStars(2, 0);
			}
			const FVector2f Long = UnitAngle(i * 1.3f + (H.bFlies[i] ? H.Fuse[i] * 14.f : 0.f)) * 130.f;
			Fx.Beam(Ground(H.Spot[i] - Long, 110.f), Ground(H.Spot[i] + Long, 110.f), 190.f, Accent, .25f);
			if (!H.bFlies[i])
			{
				Fx.Disc(Ground(H.Spot[i], 12.f), 400.f, FLinearColor(.1f, .7f, 1.f), .4f);
				// Which way it has to go.
				const FVector2f At = (S.Flat() - H.Spot[i]).GetSafeNormal();
				Fx.Beam(Ground(H.Spot[i] + At * 420.f, 40.f), Ground(H.Spot[i] + At * 900.f, 40.f), 60.f, FLinearColor(.3f, .9f, 1.f), .7f);
			}
		}
		if (!Left) { Finish(Trip, Foes, S, B, Row); return false; }
		Foes.Walk(Trip, S, To.GetSafeNormal(), 0.f, Dt);
		C.Play(S, ESurferClip::Cheer);
		return true;
	}
	if (Boss == "CuckooKlaus")
	{
		// Around him, ahead of his hand, until his spring is wound too tight.
		Foes.Walk(Trip, S, To.GetSafeNormal(), 0.f, Dt);
		C.Play(S, ESurferClip::SpecialLoop); C.Wear(S, .5f, .2f);
		const FVector2f Now = To.GetSafeNormal();
		if (Far < 3600.f && Far > 250.f) H.Angle = FMath::Max(H.Angle + FMath::FindDeltaAngleRadians(YawRad(H.Dir[0]), YawRad(Now)) * B.Spin, 0.f);
		H.Dir[0] = Now;
		const float Part = FMath::Clamp(H.Angle / 4.5f, 0.f, 1.f), First = YawRad(Now) - B.Spin * H.Angle;
		for (int32 i = 0; i < 24; ++i)
		{
			const FVector2f P = S.Flat() + UnitAngle(First + B.Spin * 4.5f * i / 23.f) * 1400.f;
			const bool bDone = i / 23.f < Part;
			Fx.Disc(Ground(P, 14.f), bDone ? 150.f : 110.f + 50.f * (FMath::Frac(H.ActiveLeft * 1.5f + 1.f - i / 23.f) < .2f), bDone ? FLinearColor(1.f, .8f, .1f) : FLinearColor(.1f, .7f, 1.f), bDone ? .9f : .5f);
		}
		if (Part >= 1.f) { Trip.Noise("KlausMidnight", S.Pos); Fx.Burst(S.Pos + FVector(0, 0, 250), 45, 1.6f, FLinearColor(1.f, .8f, .1f), Accent, .8f); Won(8, TEXT("Overwound!")); }
		return true;
	}
	if (Boss == "PlanetGouda")
	{
		Foes.Walk(Trip, S, To.GetSafeNormal(), 0.f, Dt);
		C.Play(S, ESurferClip::SpecialLoop);
		for (int32 i = 0; i < 2; ++i) if (H.bAlive[i])
		{
			Fx.Disc(Ground(H.Spot[i], 15.f), 370.f, Accent, .5f);
			if (FVector2f::Distance(Here, H.Spot[i]) > 400.f) continue;
			// It throws the car right at him. He's open when it comes down.
			const float Up = FMath::Max(Row.Extra * 100.f, 900.f), Flight = 2.f * Up / 980.f;
			const FVector2f Fly = To.GetClampedToMaxSize(5200.f) * (-.8f / Flight);
			Trip.Car()->Toss(FVector(Fly.X, Fly.Y, Up));
			Won(6, TEXT("Cheese bounce!"));
			return true;
		}
		return true;
	}
	if (Boss == "SurferKing")
	{
		// Waves from everywhere, and one calm spot that wanders off. Three times.
		Foes.Walk(Trip, S, To.GetSafeNormal(), 0.f, Dt);
		C.Play(S, ESurferClip::BigWave); C.Wear(S, .5f, .2f);
		const float Calm = Row.Radius * 100.f;
		if (H.Fuse[0] > 0.f)
		{
			Fx.LightBeam(Ground(H.Spot[0], 20.f), Ground(H.Spot[0], 700.f), 70.f, FLinearColor(.1f, .7f, 1.f), .9f, .45f);
			Fx.Disc(Ground(H.Spot[0], 14.f), Calm, FLinearColor(.1f, .7f, 1.f), .4f);
			if ((H.Fuse[0] -= Dt) <= 0.f)
			{
				H.Fuse[1] += FVector2f::Distance(Here, H.Spot[0]) < Calm + 60.f;
				Trip.Noise("KingWaveBreaks", Ground(H.Spot[0], 0.f));
				if (++H.State > 3) { if (H.Fuse[1] > 1.5f) Won(8, TEXT("Calm as a royal!")); else Finish(Trip, Foes, S, B, Row); return true; }
				H.Beat = .25f;
			}
			return true;
		}
		if (H.Beat > 0.f) return true;
		FVector2f Spot = Here + UnitAngle((Speed > 350.f ? YawRad(Motion) : YawRad(To) + UE_PI) + Trip.Dice.FRandRange(-1.1f, 1.1f)) * 1250.f;
		if (B.Court > 0.f) Spot = B.Middle + (Spot - B.Middle).GetClampedToMaxSize(B.Court - Calm - 200.f);
		H.Spot[0] = Spot;
		FTripDanger& D = Foes.Mark(Trip, FTripDanger::EKind::Donut, Spot, 4200.f, Warn / FMath::Max(TripSettings::Warning, .1f), Dmg, Boss, S.Id);
		D.Length = Calm; H.Fuse[0] = float(D.Lands - D.Born);
		return true;
	}
	return GoNew(Trip, Foes, S, B, Row, Dt);
}
