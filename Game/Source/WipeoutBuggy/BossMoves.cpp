// The big moves of the kite captain, the shark rider and the surfer king, and the building blocks they are made of. Docs: docs/boss-moves.md.
#include "BossMoves.h"
#include "AttackMarks.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "DamFinale.h"
#include "FxField.h"
#include "MapTrick.h"
#include "MovingWater.h"
#include "PhoneHeat.h"
#include "RoundGame.h"
#include "ShoreKit.h"
#include "SoftSpots.h"
#include "TowerActor.h"

// ---------------------------------------------------------------- numbers

float FBossMoves::Num(FName Row, float Or)
{
	const float* V = Mine.Find(Row);
	return V ? *V : Usual(Row, Or);
}

float FBossMoves::Usual(FName Row, float Or)
{
	const FDataRow* R = FGameData::Get().Table("boss_moves").Find(Row);
	return R ? R->Num("Value") : Or;
}

void FBossMoves::Set(FName Row, float Value)
{
	// A number that is the same as in the table isn't kept, so later changes there still count.
	const FDataRow* InTable = FGameData::Get().Table("boss_moves").Find(Row);
	if (InTable && FMath::IsNearlyEqual(InTable->Num("Value"), Value, 1e-4f)) Mine.Remove(Row); else Mine.Add(Row, Value);
}

namespace BossArt
{
	/** Moments in the moves, from the notes in art/bosses. Their frames start at 1 and there are 30 a second. */
	constexpr float At(float Frame) { return (Frame - 1.f) / 30.f; }

	constexpr float FinRises = At(24), DiveUnder = At(26), PopOut = At(31), PopHits = At(38);
	constexpr float WaveLeaves = At(61), CrewJumps = At(22), RobeTears = At(9);
	constexpr float SwoopDown = At(35), SwoopHits = At(44);
	constexpr float CaptainFlies = 430.f, CaptainFalls = 420.f; // cm above the ground, and cm/s²: his fall sounds as long as it takes from there

	/** Seats on the king's wave, in m: to the side, forward, up. */
	const FVector KingSeats[] = { { 5.3, 4.2, 4.97 }, { -5.3, 4.2, 4.38 }, { 6.9, 1.7, 5.82 }, { -6.9, 1.7, 5.23 }, { 0, 7.51, 2.59 } };

	static float Smooth(float X) { X = FMath::Clamp(X, 0.f, 1.f); return X * X * (3.f - 2.f * X); }
	static FVector2f Front(const FSurfer& S) { const float A = FMath::DegreesToRadians(S.Yaw); return FVector2f(FMath::Cos(A), FMath::Sin(A)); }
	static float YawOf(const FVector2f& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
	/** Swimming in a storm tide or a flood, so there is no sand to throw around. */
	static bool Swims(const FVector& At) { return At.Z <= FMath::Max((double)AMovingWater::SwimZ, ADamFinale::FloodZ) + 20.; }
	/** How high the captain hangs during his swoop. The art keeps him in one place, so the game brings him down to the car and back up. */
	static float SwoopHeight(float Time, float Length)
	{
		const float Down = Smooth((Time - (SwoopDown - 0.15f)) / (SwoopHits - SwoopDown + 0.15f)), Up = Smooth((Time - SwoopHits - 0.25f) / FMath::Max(Length - SwoopHits - 0.25f, 0.1f));
		return FMath::Lerp(CaptainFlies, 40.f, Down - Up);
	}
}

double AttackMarks::Surface(double Floor)
{
	return FMath::Max3(Floor, double(AMovingWater::SwimZ + AMovingWater::Wish.Wade * 100.f), ADamFinale::FloodZ);
}

// ---------------------------------------------------------------- building blocks

ACrowd::FCarSeen ACrowd::SeeCar(const FSurfer& S) const
{
	FCarSeen Out;
	const ABuggyPawn* Car = Round->Car();
	if (!Car) return Out;
	Out.To = FVector2f(Car->GetActorLocation().X, Car->GetActorLocation().Y) - S.Flat();
	Out.Far = Out.To.Size();
	Out.bDown = Car->GetState().GroundedWheels > 0 || Car->GetState().AirTime < 0.15f;
	return Out;
}

void ACrowd::TurnBoss(FSurfer& S, const FVector2f& To, float DegreesPerSecond, float Dt)
{
	if (To.IsNearlyZero()) return;
	S.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(S.Yaw, BossArt::YawOf(To)), -DegreesPerSecond * Dt, DegreesPerSecond * Dt);
}

void ACrowd::Hum(FName Loop, const FVector& At, float Volume)
{
	if (!Round->Car()) return;
	float& V = Hums.FindOrAdd(Loop);
	V = FMath::Max(V, Volume * FMath::Clamp(1.3f - float(FVector::Dist(At, Round->Car()->GetActorLocation())) / 7000.f, 0.f, 1.f));
}

void ACrowd::HitTower(int32 Index, float Damage)
{
	const ATowerActor* T = Round->Tower(Index);
	if (!T) return;
	// No full tower breaks from one hit, as soon as rules.csv has the rule for it.
	static const FName Most("TowerHitMost");
	if (FGameData::Get().Table("rules").Find(Most)) Damage = FMath::Min(Damage, T->MaxHealth * Round->Rule(Most));
	Round->HurtTower(Index, Damage);
}

bool ACrowd::StrikeAhead(FSurfer& S, const FBossStrike& Hit)
{
	const FVector2f F = BossArt::Front(S);
	const float Floor = Ground(S.Flat(), S.Pos.Z);
	const double Tall = Round->Rule("BossTowerHeight") * 100.;
	const auto InStrip = [&](const FVector& At, float Extra, double Limit)
	{
		const FVector2f To = FVector2f(At.X, At.Y) - S.Flat();
		const float Ahead = FVector2f::DotProduct(To, F), Aside = FMath::Abs(To.X * F.Y - To.Y * F.X);
		return Ahead > -100.f && Ahead < Hit.Reach * 100.f + Extra && Aside < Hit.Width * 50.f + Extra && FMath::Abs(At.Z - Floor) <= Limit;
	};
	if (Hit.TowerDamage > 0.f)
		for (int32 i = 0; i < Round->AllTowers().Num(); ++i)
			if (const ATowerActor* T = Round->Tower(i); T && !T->IsKnockedOut() && InStrip(T->GetActorLocation(), 300.f, Tall)) HitTower(i, Hit.TowerDamage * Force(S));
	if (Hit.CarDamage <= 0.f || !SeeCar(S).bDown || !InStrip(Round->Car()->GetActorLocation(), 0.f, 600.)) return false;
	Round->HurtCar(Hit.CarDamage * Force(S), S.Info->Name.ToString(), &S);
	Round->Car()->Toss(FVector(F.X * Hit.Kick, F.Y * Hit.Kick, Hit.Up) * 100.f);
	return true;
}

bool ACrowd::WantsSmash(const FSurfer& S, const FCarSeen& Car) const
{
	// A little closer than the hit reaches, so driving on in a straight line isn't enough to get away.
	return S.Boss.Wait[2] <= 0.f && Car.bDown && !S.bSwinging && Car.Far < FBossMoves::Of(S, TEXT("StrikeReach"), 15.f) * 90.f && FVector2f::DotProduct(Car.To.GetSafeNormal(), BossArt::Front(S)) > 0.2f;
}

void ACrowd::MoveSmash(FSurfer& S, float Dt, float Was, const FCarSeen& Car)
{
	const float Time = S.Boss.Time, Lands = Kind(S).Lands, Length = ClipSeconds(S, ESurferClip::Attack);
	if (Was <= 0.f)
	{
		static const TMap<FName, FName> Sounds = { { "BoardGiant", "TinySmash" }, { "KiteCaptain", "CaptainSwoop" }, { "SharkRider", "SharkRiderBite" }, { "SurferKing", "KingAttack" } };
		if (const FName* Sound = Sounds.Find(S.Info->Name)) Round->Noise(*Sound, S.Pos);
	}
	Play(S, ESurferClip::Attack);
	const float Floor = Ground(S.Flat(), S.Pos.Z);
	S.Pos.Z = FMath::FInterpTo(S.Pos.Z, S.Info->bFlies ? Floor + BossArt::SwoopHeight(Time, Length) : Floor, Dt, S.Info->bFlies ? 14.f : 9.f);
	if (S.Info->bFlies) S.Lift = S.Pos.Z - Floor;
	// It follows you while it winds up. The last moment before the hit it can't turn any more: then you can dodge.
	if (Time < Lands - 0.35f) TurnBoss(S, Car.To, 70.f, Dt);
	if (Was < Lands && Time >= Lands)
	{
		const FVector2f F = BossArt::Front(S);
		FBossStrike Hit;
		Hit.Reach = FBossMoves::Of(S, TEXT("StrikeReach"), 15.f); Hit.Width = FBossMoves::Of(S, TEXT("StrikeWidth"), 8.4f); Hit.CarDamage = S.Info->CarDamage;
		Round->Splash(FVector(S.Pos.X, S.Pos.Y, Floor) + FVector(F.X, F.Y, 0) * Hit.Reach * 60.f, 2.2f);
		StrikeAhead(S, Hit);
	}
	if (Time >= Length) EndAct(S);
}

void ACrowd::Coast(FSurfer& S, float Dt, float Share)
{
	const FRoad& R = Map->Roads[S.Road];
	if (S.Mood == ESurferMood::Walk && S.Along < R.Length() - 4.f && FVector2f::Distance(S.Flat(), Map->Tank) > 2200.f)
	{
		S.Along += S.Info->Speed * SpeedScale * SlowedBy(S) * Share * Dt;
		const FVector2f D = R.At(S.Along, S.Off) - S.Flat();
		S.Pos.X += D.X * FMath::Min(12.f * Dt, 1.f); S.Pos.Y += D.Y * FMath::Min(12.f * Dt, 1.f);
		TurnBoss(S, R.Forward(S.Along), 60.f, Dt);
	}
	S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Ground(S.Flat(), S.Pos.Z) + S.Lift, Dt, 9.f);
}

void ACrowd::DropCrew(FSurfer& S, TConstArrayView<FVector> Seats, int32 Many, FName Enemy)
{
	if (Seats.IsEmpty()) return;
	const FVector2f F = BossArt::Front(S), Side(-F.Y, F.X);
	// As tough as their kind usually is in this wave, not as tough as the boss they sit on.
	const float Health = S.MaxHealth / FMath::Max(S.Info->Health, 0.01f) * Round->DifficultyInfo().EnemyHealth / FMath::Max(Round->DifficultyInfo().BossHealth, 0.01f);
	for (int32 i = 0; i < Many; ++i)
	{
		const FVector Seat = Seats[i % Seats.Num()] * 100. * S.Size;
		const FVector2f At = S.Flat() + Side * (float)Seat.X + F * (float)Seat.Y;
		const FVector2f Jump = Side * (FMath::Sign((float)Seat.X) * 420.f + Dice.FRandRange(-90.f, 90.f)) + F * Dice.FRandRange(180.f, 380.f);
		Births.Add({ Enemy, S.Road, S.Along, Health, S.Hits, FVector(At.X, At.Y, S.Pos.Z + Seat.Z), Now + 0.3 * (i / Seats.Num()), FVector(Jump.X, Jump.Y, Dice.FRandRange(260.f, 380.f)) });
	}
}

FSurfer* ACrowd::BossNamed(FName Name, const FVector& To)
{
	FSurfer* Best = nullptr;
	for (FSurfer& S : Surfers) if (!S.bDead && S.Info->Name == Name && (!Best || FVector::DistSquared2D(S.Pos, To) < FVector::DistSquared2D(Best->Pos, To))) Best = &S;
	return Best;
}

bool ACrowd::StartMove(FSurfer& S, EBossAct Move)
{
	if (S.bDead || !S.Info->bBoss || !S.Kind || S.Mood == ESurferMood::Cheer) return false;
	if (S.Boss.Act != EBossAct::None) EndAct(S);
	switch (Move)
	{
	case EBossAct::Switch: if (!S.Info->bFlies || !FindRoad(S, true)) return false; break;
	case EBossAct::Dive: if (!FindWayUp(S)) return false; break;
	case EBossAct::Fall: S.Boss.Rest = 0; Ground(S, 1.f); return S.Boss.bFalls;
	case EBossAct::Tantrum:
	{
		// It takes a real step down, so everything that comes with being worn down can be tried as well.
		const float Next = S.Model == 0 ? FBossMoves::Of(S, TEXT("Step1"), 0.66f) : S.Model == 1 ? FBossMoves::Of(S, TEXT("Step2"), 0.33f) : 0.f;
		if (Next <= 0.f) return false;
		S.Health = FMath::Min(S.Health, S.MaxHealth * FMath::Max(Next - 0.01f, 0.01f));
		break;
	}
	default: break;
	}
	Act(S, Move);
	return true;
}

// ---------------------------------------------------------------- a wave that rolls

void ACrowd::SendWave(const FBossWave& Wave)
{
	TSharedPtr<FBossWave> W = MakeShared<FBossWave>(Wave);
	float Hint = W->Pos.IsZero() ? (Levels.IsValidIndex(0) && Levels[0].Num() ? Levels[0].Last() : 1500.f) : (float)W->Pos.Z;
	if (Map->Roads.IsValidIndex(W->Road))
	{
		W->At = Map->Roads[W->Road].At(W->Along); W->Way = Map->Roads[W->Road].Forward(W->Along);
		if (Levels.IsValidIndex(W->Road) && Levels[W->Road].Num()) Hint = Levels[W->Road][FMath::Clamp(FMath::RoundToInt(W->Along), 0, Levels[W->Road].Num() - 1)];
	}
	W->Way = W->Way.GetSafeNormal();
	W->Pos = FVector(W->At.X, W->At.Y, Ground(W->At, Hint));
	W->Yaw = BossArt::YawOf(W->Way);
	Waves.Add(W);
}

void ACrowd::MoveWaves(float Dt)
{
	ABuggyPawn* Car = Round->Car();
	for (const TSharedPtr<FBossWave>& Each : Waves)
	{
		FBossWave& W = *Each;
		W.Time += Dt;
		if (W.Out >= 0.f) { W.Out += Dt; continue; }
		const float Step = W.Speed * Dt;
		W.Gone += Step;
		bool bEnd = W.Gone >= W.Reach;
		if (Map->Roads.IsValidIndex(W.Road))
		{
			const FRoad& R = Map->Roads[W.Road];
			W.Along += Step;
			bEnd |= W.Along >= R.Length() - 4.f;
			W.At = R.At(W.Along); W.Way = R.Forward(W.Along);
		}
		else W.At += W.Way * Step * 100.f;
		const float Floor = Ground(W.At, W.Pos.Z), Up = Floor - W.Pos.Z;
		// Straight ahead there may be a house, a cliff or an edge. It breaks there.
		if (!Map->Roads.IsValidIndex(W.Road) && FMath::Abs(Up) > 250.f) bEnd = true;
		W.Pos = FVector(W.At.X, W.At.Y, bEnd ? W.Pos.Z : FMath::FInterpTo(W.Pos.Z, Floor, Dt, 12.f));
		W.Yaw += FMath::FindDeltaAngleDegrees(W.Yaw, BossArt::YawOf(W.Way)) * FMath::Min(6.f * Dt, 1.f);
		// The tank only fears those who get there on their own.
		bEnd |= FVector2f::Distance(W.At, Map->Tank) < 1700.f;
		Hum(W.HumsLike, W.Pos, 1.f);
		if (Car && !Round->IsOver() && !W.bHitCar && (Car->GetState().GroundedWheels > 0 || Car->GetState().AirTime < 0.15f))
		{
			const FVector D = Car->GetActorLocation() - W.Pos;
			const float A = FMath::DegreesToRadians(W.Yaw), Ahead = D.X * FMath::Cos(A) + D.Y * FMath::Sin(A), Aside = FMath::Abs(D.Y * FMath::Cos(A) - D.X * FMath::Sin(A));
			if (Ahead > -300.f && Ahead < 200.f + Step * 100.f && Aside < W.Width * 50.f && FMath::Abs(D.Z) < 450.)
			{
				W.bHitCar = true;
				Round->HurtCar(W.CarDamage, W.Boss.ToString());
				Car->Toss(FVector(W.Way.X * W.Kick, W.Way.Y * W.Kick, W.Up) * 100.f);
				Round->Splash(Car->GetActorLocation(), 1.8f);
			}
		}
		if (bEnd)
		{
			W.Out = 0.f;
			Round->Noise(W.Breaks, W.Pos);
			Round->Splash(W.Pos, 2.4f);
			for (int32 i = -2; i <= 2; ++i) Round->FoamPuff(W.Pos + FVector(-W.Way.Y, W.Way.X, 0) * W.Width * 20.f * i, 1.6f);
		}
	}
	Waves.RemoveAll([](const TSharedPtr<FBossWave>& W) { return W->Out > 0.9f; });
}

// ---------------------------------------------------------------- the kite captain

bool ACrowd::Sink(FSurfer& S, float Dt)
{
	const float Floor = Ground(S.Flat(), S.Pos.Z);
	S.Vel.Z -= BossArt::CaptainFalls * Dt;
	S.Pos.Z = FMath::Max(S.Pos.Z + S.Vel.Z * Dt, Floor);
	S.Lift = S.Pos.Z - Floor;
	if (S.Lift > 1.f) return false;
	S.Vel.Z = 0.f;
	return true;
}

/** Another road that brings him closer to the tank, and how high he has to fly to get there. */
bool ACrowd::FindRoad(FSurfer& S, bool bAnyRoad)
{
	FBossState& B = S.Boss;
	const FVector2f ToTank = Map->Tank - S.Flat();
	const float Left = ToTank.Size() / 100.f, Want = Left - FBossMoves::Of(S, TEXT("SwitchForward"), 50.f);
	if (Want < 25.f && !bAnyRoad) return false; // so close to the tank, he just goes there
	const int32 Open = bAnyRoad ? Map->Roads.Num() : FMath::Min(Round->RoadsOpen(), Map->Roads.Num());
	struct FPlace { int32 Road; float Along, Far; };
	TArray<FPlace> Found;
	for (int32 r = 0; r < Open; ++r)
	{
		if (r == S.Road) continue;
		const FRoad& R = Map->Roads[r];
		for (int32 i = R.Points.Num() - 1; i >= 0; --i)
		{
			const FVector2f P = R.Points[i];
			if (FVector2f::Distance(P, Map->Tank) < FMath::Max(Want, 25.f) * 100.f) continue;
			// Never back, and not so far to the side that he shows the tank his back on the way.
			const FVector2f Way = P - S.Flat();
			if (Way.Size() > 800.f && FVector2f::DotProduct(Way.GetSafeNormal(), ToTank.GetSafeNormal()) > 0.25f) Found.Add({ r, (float)i, Way.Size() });
			break;
		}
	}
	if (Found.IsEmpty()) return false;
	// One of the two closest, or he would be on his way for half a minute.
	Found.Sort([](const FPlace& L, const FPlace& R) { return L.Far < R.Far; });
	const FPlace Pick = Found[Dice.RandHelper(FMath::Min(Found.Num(), 2))];
	B.Road = Pick.Road; B.Along = Pick.Along;
	B.From = S.Pos; B.To = Map->Roads[B.Road].Points[FMath::RoundToInt(B.Along)];
	const FVector2f Way = B.To - S.Flat();
	B.Long = Way.Size();
	// Rocks, bridges and houses on the way: he flies over them. Looked up from above by itself, because the crowd's own memory is about where people walk.
	constexpr int32 Steps = 40;
	const TArray<float>& High = Levels[B.Road];
	const float End = Ground(B.To, High[FMath::Clamp(FMath::RoundToInt(B.Along), 0, High.Num() - 1)]);
	TArray<float> Top;
	for (int32 i = 0; i <= Steps; ++i)
	{
		const FVector2f P = S.Flat() + Way * ((float)i / Steps);
		const float Usual = FMath::Lerp((float)S.Pos.Z - S.Lift, End, (float)i / Steps);
		FHitResult Hit;
		const FCollisionQueryParams Q(SCENE_QUERY_STAT(BossFlight), true);
		const bool bHit = GetWorld()->LineTraceSingleByObjectType(Hit, FVector(P.X, P.Y, FMath::Max((float)S.Pos.Z, End) + 4000.f), FVector(P.X, P.Y, -1200.f), FCollisionObjectQueryParams(ECC_WorldStatic), Q);
		Top.Add(bHit ? FMath::Max((float)Hit.ImpactPoint.Z, Usual) : Usual);
	}
	B.Path.Reset();
	for (int32 i = 0; i <= Steps; ++i) B.Path.Add(FMath::Max3(Top[FMath::Max(i - 1, 0)], Top[i], Top[FMath::Min(i + 1, Steps)]) + BossArt::CaptainFlies);
	B.Path[0] = S.Pos.Z; B.Path.Last() = End + BossArt::CaptainFlies;
	return true;
}

bool ACrowd::MoveCaptain(FSurfer& S, float Dt, float Was, const FCarSeen& Car)
{
	FBossState& B = S.Boss;
	if (B.bFalls)
	{
		// A fan, a jump or a merged tower got him. Whatever he was doing is over.
		if (B.Act != EBossAct::None) EndAct(S);
		B.bFalls = false;
		B.Until = Now + 60.0;
		Act(S, EBossAct::Fall);
		// Down at the same time as in the sound, from however high up.
		const float Time = FMath::Sqrt(2.f * BossArt::CaptainFlies / BossArt::CaptainFalls);
		S.Vel = FVector(0, 0, -FMath::Max(S.Lift - BossArt::CaptainFlies, 0.f) / Time);
		if (S.Lift > 100.f) Round->Noise("CaptainFalls", S.Pos);
	}
	switch (B.Act)
	{
	case EBossAct::Switch:
	{
		if (Was <= 0.f) Round->Noise("CaptainSwitch", S.Pos);
		const FVector2f Way = B.To - S.Flat();
		const float Left = Way.Size();
		// First he looks where he wants to go. Then you can see it coming.
		TurnBoss(S, Way, 200.f, Dt);
		Play(S, B.Time < 0.35f ? ESurferClip::Run : ESurferClip::Dash);
		if (B.Time >= 0.35f && Left > 1.f)
		{
			const float Step = FMath::Min(FBossMoves::Of(S, TEXT("SwitchSpeed"), 12.f) * 100.f * SpeedScale * SlowedBy(S) * FMath::Min((B.Time - 0.35f) * 2.f, 1.f) * Dt, Left);
			S.Pos.X += Way.X / Left * Step; S.Pos.Y += Way.Y / Left * Step;
		}
		const float Share = FMath::Clamp(1.f - Left / FMath::Max(B.Long, 1.f), 0.f, 1.f) * (B.Path.Num() - 1);
		const int32 i = FMath::Min(FMath::FloorToInt(Share), B.Path.Num() - 2);
		if (B.Path.IsValidIndex(i)) S.Pos.Z = FMath::FInterpTo(S.Pos.Z, FMath::Lerp(B.Path[i], B.Path[i + 1], Share - i), Dt, 4.f);
		S.Lift = S.Pos.Z - Ground(S.Flat(), S.Pos.Z);
		Hum("kite_captain_fly_loop", S.Pos, 1.f);
		if (Left < 40.f) EndAct(S);
		return true;
	}
	case EBossAct::Smash: MoveSmash(S, Dt, Was, Car); return true;
	case EBossAct::Fall:
		Play(S, ESurferClip::Slide);
		if (Sink(S, Dt))
		{
			Act(S, EBossAct::Crash);
			B.Until = Now + FBossMoves::Of(S, TEXT("DownSeconds"), 7.f) - ClipSeconds(S, ESurferClip::TakeOff);
			Round->FoamPuff(S.Pos, 2.5f);
			if (BossArt::Swims(S.Pos)) Round->Splash(S.Pos, 2.f);
		}
		return true;
	case EBossAct::Crash: case EBossAct::Down:
		Sink(S, Dt);
		Play(S, B.Act == EBossAct::Crash ? ESurferClip::Crash : ESurferClip::Dazed);
		if (B.Act == EBossAct::Down) Hum("kite_captain_down_loop", S.Pos, 1.f);
		if (B.Act == EBossAct::Crash && B.Time >= ClipSeconds(S, ESurferClip::Crash)) Act(S, EBossAct::Down);
		else if (B.Act == EBossAct::Down && Now >= B.Until) Act(S, EBossAct::TakeOff);
		return true;
	case EBossAct::TakeOff:
		if (Was <= 0.f) Round->Noise("CaptainUp", S.Pos);
		Play(S, ESurferClip::TakeOff);
		if (B.Time >= ClipSeconds(S, ESurferClip::TakeOff)) EndAct(S);
		return true;
	default: break;
	}
	Hum("kite_captain_fly_loop", S.Pos, 0.8f);
	// At the tank nothing else sets his height: the same swoop, and back up after he was on the ground.
	if (S.bSwinging || S.Mood == ESurferMood::HitTank) S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Ground(S.Flat(), S.Pos.Z) + (S.bSwinging ? BossArt::SwoopHeight(S.SwingTime, ClipSeconds(S, ESurferClip::Attack)) : S.Lift), Dt, S.bSwinging ? 14.f : 5.f);
	if (S.bSwinging) return false;
	if (WantsSmash(S, Car)) { Act(S, EBossAct::Smash); return true; }
	if (B.Wait[0] <= 0.f && S.Mood == ESurferMood::Walk)
	{
		if (FindRoad(S, false)) { Act(S, EBossAct::Switch); return true; }
		B.Wait[0] = 2.f;
	}
	return false;
}

// ---------------------------------------------------------------- the shark rider

/** Where she will come up: next to the closest tower ahead, or simply farther along her road. */
bool ACrowd::FindWayUp(FSurfer& S)
{
	FBossState& B = S.Boss;
	const FRoad& R = Map->Roads[S.Road];
	const float Reach = FBossMoves::Of(S, TEXT("PopReach"), 30.f), Last = R.Length() - 22.f, Seconds = FBossMoves::Of(S, TEXT("DiveSeconds"), 3.f);
	B.Road = S.Road; B.Tower = INDEX_NONE;
	float Best = Reach;
	for (int32 i = 0; i < Round->AllTowers().Num(); ++i)
	{
		const ATowerActor* T = Round->Tower(i);
		if (!T || T->IsKnockedOut()) continue;
		const FVector2f By = FShore::Beside(*T, S.Road), At(T->GetActorLocation().X, T->GetActorLocation().Y);
		const float Ahead = By.Y - S.Along;
		// Only what stands close to her road and in front of her. She never goes back.
		if (By.X > Reach || Ahead < 0.f || Ahead >= Best || By.Y > Last || Room(S.Road, By.Y) < LaneRoom) continue;
		const FVector2f Side = (R.At(By.Y) - At).GetSafeNormal(), Spot = At + Side * 1100.f;
		if (Side.IsNearlyZero()) continue;
		const float Floor = Ground(Spot, T->GetActorLocation().Z + 500.f);
		if (FMath::Abs(Floor - T->GetActorLocation().Z) > 400.f || FMath::Abs(Floor - Ground(R.At(By.Y), Floor + 500.f)) > 400.f) continue; // up on a rock, or behind a wall
		Best = Ahead;
		B.Tower = i; B.To = Spot; B.Along = By.Y;
	}
	if (B.Tower == INDEX_NONE)
	{
		B.Along = FMath::Min(S.Along + S.Info->Speed * SpeedScale * (Seconds + 1.f), Last);
		if (B.Along < S.Along + 1.f || Room(S.Road, B.Along) < LaneRoom) return false;
		B.To = R.At(B.Along, S.Off);
	}
	return true;
}

bool ACrowd::MoveShark(FSurfer& S, float Dt, float Was, const FCarSeen& Car)
{
	FBossState& B = S.Boss;
	const auto Settle = [&] { S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Ground(S.Flat(), S.Pos.Z), Dt, 9.f); };
	const auto Spray = [&](float Size) { if (BossArt::Swims(S.Pos)) Round->Splash(S.Pos, Size); else Round->FoamPuff(S.Pos, Size); };
	// Out of reach from the moment her body is gone until she breaks the ground again, and that takes as long as the number says.
	const float DiveLength = ClipSeconds(S, ESurferClip::Dive), Under = FMath::Max(FBossMoves::Of(S, TEXT("DiveSeconds"), 3.f) - (DiveLength - BossArt::DiveUnder) - BossArt::PopOut, 0.2f);
	switch (B.Act)
	{
	case EBossAct::Dive:
		if (Was <= 0.f) { Round->Noise("SharkDives", S.Pos); B.Wait[0] = FBossMoves::Of(S, TEXT("DiveEvery"), 12.f); }
		Play(S, ESurferClip::Dive); Settle();
		if (Was < BossArt::DiveUnder && B.Time >= BossArt::DiveUnder) { S.bUnder = true; Spray(2.f); }
		if (B.Time >= DiveLength) { B.From = S.Pos; S.bUnder = true; S.ViewSize = 1.f; S.ViewHold = 0.f; Act(S, EBossAct::Under); }
		return true;
	case EBossAct::Under:
	{
		// Along her road, and only at its end over to the tower.
		const FRoad& R = Map->Roads[S.Road];
		const float K = FMath::Clamp(B.Time / Under, 0.f, 1.f);
		const FVector2f Start = FVector2f(B.From.X, B.From.Y) - R.At(S.Along), End = B.To - R.At(B.Along);
		const FVector2f At = R.At(FMath::Lerp(S.Along, B.Along, K)) + Start * (1.f - BossArt::Smooth(K * 2.f)) + End * BossArt::Smooth(K * 2.f - 1.f);
		const FVector2f Way = At - S.Flat();
		S.Pos.X = At.X; S.Pos.Y = At.Y; S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Ground(At, S.Pos.Z), Dt, 20.f);
		if (Way.Size() > 2.f) TurnBoss(S, Way, 260.f, Dt);
		Hum("shark_rider_under_loop", S.Pos, 1.f);
		if (K < 1.f) return true;
		S.Along = B.Along;
		// Her face to the tower. Nobody sees her turn down there.
		const ATowerActor* T = Round->Tower(B.Tower);
		S.Yaw = BossArt::YawOf(T ? FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y) - S.Flat() : R.Forward(S.Along));
		S.WasYaw = S.Yaw;
		Act(S, EBossAct::Pop);
		Round->Noise("SharkRises", S.Pos);
		return true;
	}
	case EBossAct::Pop:
		Play(S, ESurferClip::Pop); Settle();
		if (Was < BossArt::PopOut && B.Time >= BossArt::PopOut) { S.bUnder = false; Spray(3.f); }
		if (Was < BossArt::PopHits && B.Time >= BossArt::PopHits)
		{
			// The number is for the tower next to her. Towers in the round can be gone or in ruins by now.
			const ATowerActor* T = Round->Tower(B.Tower);
			if (T && !T->IsKnockedOut() && FVector::Dist2D(T->GetActorLocation(), S.Pos) < 1500. && FMath::Abs(T->GetActorLocation().Z - S.Pos.Z) <= Round->Rule("BossTowerHeight") * 100.) HitTower(B.Tower, FBossMoves::Of(S, TEXT("PopDamage"), 40.f) * Force(S));
			FBossStrike Hit;
			Hit.Reach = FBossMoves::Of(S, TEXT("StrikeReach"), 10.5f); Hit.Width = FBossMoves::Of(S, TEXT("StrikeWidth"), 5.f); Hit.CarDamage = S.Info->CarDamage;
			StrikeAhead(S, Hit);
			const FVector2f F = BossArt::Front(S);
			Round->Splash(S.Pos + FVector(F.X, F.Y, 0) * 600.f, 2.f);
		}
		if (B.Time >= ClipSeconds(S, ESurferClip::Pop)) EndAct(S);
		return true;
	case EBossAct::Smash: MoveSmash(S, Dt, Was, Car); return true;
	default: break;
	}
	Hum("shark_rider_swim_loop", S.Pos, 0.8f);
	if (WantsSmash(S, Car)) { Act(S, EBossAct::Smash); return true; }
	// Not on bridges: there is nothing under her to dive into.
	if (B.Wait[0] <= 0.f && S.Mood == ESurferMood::Walk && S.Along > 18.f && Room(S.Road, S.Along) >= LaneRoom)
	{
		if (FindWayUp(S)) { Act(S, EBossAct::Dive); return true; }
		B.Wait[0] = 2.f;
	}
	return false;
}

// ---------------------------------------------------------------- the surfer king

bool ACrowd::MoveKing(FSurfer& S, float Dt, float Was, const FCarSeen& Car)
{
	FBossState& B = S.Boss;
	const float Share = S.Health / FMath::Max(S.MaxHealth, 1.f), Step2 = FBossMoves::Of(S, TEXT("Step2"), 0.33f);
	const int32 Look = Share > FBossMoves::Of(S, TEXT("Step1"), 0.66f) ? 0 : Share > Step2 ? 1 : 2;
	const bool bAngry = Share <= Step2;
	Hum("king_ride_loop", S.Pos, 0.8f);
	switch (B.Act)
	{
	case EBossAct::BigWave:
	{
		// Three plunges, however long the warning is, and the wave leaves on the third.
		const float Warning = FMath::Max(FBossMoves::Of(S, TEXT("WaveWarning"), 2.f), 0.3f);
		if (Was <= 0.f) { Round->Noise("KingWave", S.Pos); B.Wait[0] = FBossMoves::Of(S, bAngry ? TEXT("AngryWave") : TEXT("WaveEvery"), 16.f); }
		Play(S, ESurferClip::BigWave, B.Time < Warning ? BossArt::WaveLeaves / Warning : 1.f);
		Coast(S, Dt);
		if (Was < Warning && B.Time >= Warning)
		{
			const FVector2f F = BossArt::Front(S);
			const float Starts = FBossMoves::Of(S, TEXT("WaveStart"), 12.f);
			FBossWave W;
			W.Boss = S.Info->Name;
			W.CarDamage = FBossMoves::Of(S, TEXT("WaveDamage"), 20.f) * Force(S);
			W.Speed = FBossMoves::Of(S, TEXT("WaveSpeed"), 12.f); W.Reach = FBossMoves::Of(S, TEXT("WaveReach"), 35.f); W.Width = FBossMoves::Of(S, TEXT("WaveWidth"), 18.f);
			// On his road it follows the road. Anywhere else it rolls the way he looks.
			if (S.Mood == ESurferMood::Walk) { W.Road = S.Road; W.Along = S.Along + Starts; }
			W.At = S.Flat() + F * Starts * 100.f; W.Way = F; W.Pos = S.Pos;
			SendWave(W);
			const float Near = FBossMoves::Of(S, TEXT("WaveTowers"), 25.f) * 100.f, Damage = FBossMoves::Of(S, TEXT("WaveKnock"), 35.f) * Force(S);
			const double Tall = Round->Rule("BossTowerHeight") * 100.;
			for (int32 i = 0; i < Round->AllTowers().Num(); ++i)
				if (const ATowerActor* T = Round->Tower(i); T && !T->IsKnockedOut() && FVector::Dist2D(T->GetActorLocation(), S.Pos) < Near && FMath::Abs(T->GetActorLocation().Z - S.Pos.Z) <= Tall) { HitTower(i, Damage); Round->Splash(T->GetActorLocation() + FVector(0, 0, 200), 1.5f); }
		}
		if (B.Time >= Warning + FMath::Max(ClipSeconds(S, ESurferClip::BigWave) - BossArt::WaveLeaves, 0.3f)) EndAct(S);
		return true;
	}
	case EBossAct::Drop:
		if (Was <= 0.f) { Round->Noise("KingDrop", S.Pos); B.Wait[1] = FBossMoves::Of(S, TEXT("DropEvery"), 6.f); }
		Play(S, ESurferClip::Drop);
		Coast(S, Dt);
		if (Was < BossArt::CrewJumps && B.Time >= BossArt::CrewJumps) DropCrew(S, BossArt::KingSeats, FMath::RoundToInt(FBossMoves::Of(S, bAngry ? TEXT("AngryDrop") : TEXT("DropCount"), 5.f)));
		if (B.Time >= FMath::Max(ClipSeconds(S, ESurferClip::Drop), BossArt::CrewJumps + 0.2f)) EndAct(S);
		return true;
	case EBossAct::Tantrum:
		if (Was <= 0.f) Round->Noise("KingTantrum", S.Pos);
		Play(S, ESurferClip::Tantrum);
		Coast(S, Dt, 0.f);
		if (B.Time >= BossArt::RobeTears && S.Model < Look) { S.Model = Look; S.Flash = 1.f; Round->FoamPuff(S.Pos + FVector(0, 0, 400), 2.5f); }
		if (B.Time >= ClipSeconds(S, ESurferClip::Tantrum)) EndAct(S);
		return true;
	case EBossAct::Smash: MoveSmash(S, Dt, Was, Car); return true;
	default: break;
	}
	if (S.bSwinging) return false;
	if (S.Model < Look) { Act(S, EBossAct::Tantrum); return true; }
	if (WantsSmash(S, Car)) { Act(S, EBossAct::Smash); return true; }
	const bool bOnRoad = S.Mood == ESurferMood::Walk;
	if (B.Wait[0] <= 0.f && bOnRoad && FVector2f::Distance(S.Flat(), Map->Tank) > 3500.f) { Act(S, EBossAct::BigWave); return true; }
	if (B.Wait[1] <= 0.f && (bOnRoad || S.Mood == ESurferMood::HitTank || S.Mood == ESurferMood::HitTower)) { Act(S, EBossAct::Drop); return true; }
	return false;
}

// ---------------------------------------------------------------- what belongs to it

void ACrowd::DrawMoves(FPropArt& Art)
{
	Newer.Chains.DrawWeakLink();
	const auto Loop = [&Art](FName Piece, FName Clip, double Time) { const float All = Art.Seconds(Piece, Clip); return All > 0.f ? (float)FMath::Fmod(Time, (double)All) : 0.f; };
	for (const TSharedPtr<FBossWave>& Each : Waves)
	{
		FBossWave& W = *Each;
		if (!Art.Has(W.Piece)) { if (W.Out < 0.f) { FFxWave Plain; Plain.At = W.Pos; Plain.Yaw = W.Yaw; Plain.Size = W.Width / 6.f; Plain.Rise = FMath::Min(W.Time * 3.f, 1.f); Round->Fx()->Wave(Plain); } continue; }
		const float Rise = Art.Seconds(W.Piece, "Rise");
		const FName Clip = W.Out >= 0.f ? "Break" : W.Time < Rise ? "Rise" : "Roll";
		const float Time = W.Out >= 0.f ? W.Out : W.Time < Rise ? W.Time : Loop(W.Piece, "Roll", W.Time - Rise);
		Art.Put(W.Piece, FTransform(FPropArt::Facing(W.Yaw), W.Pos, FVector(W.Width / FMath::Max(W.PieceWidth, 0.1f))), Clip, Time, &W.Memo, FMath::Clamp((0.9f - W.Out) * 5.f, 0.f, 1.f));
	}
	const auto DrawOneBoss = [this, &Art, &Loop](const FSurfer& S)
	{
		const FBossState& B = S.Boss;
		// On a phone the sun throws a real one. Both together were a black hole in the ground.
		if (bBossShadows && !USoftSpots::bReal && !(S.bUnder && B.Act == EBossAct::Under))
		{
			// Soft round ground shadow under every boss, tilted onto the slope. One instanced quad per boss instead of real WPO shadows across 700 surfers.
			const FName Who = S.Info->Name;
			float Side = 480.f, Long = 480.f;
			if (Who == "SurfVan") { Side = 440.f; Long = 720.f; }
			else if (Who == "BoardGiant") { Side = 480.f; Long = 440.f; }
			else if (Who == "KiteCaptain") { Side = 460.f; Long = 460.f; }
			else if (Who == "SharkRider") { Side = 420.f; Long = 620.f; }
			else if (Who == "SurferKing") { Side = 740.f; Long = 740.f; }
			else if (Who == "LordThermidor") { Side = 480.f; Long = 640.f; }
			else if (Who == "BigBrenda") { Side = 480.f; Long = 560.f; }
			else if (Who == "CuckooKlaus") { Side = 450.f; Long = 390.f; }
			else if (Who == "PlanetGouda") { Side = 620.f; Long = 620.f; }
			else if (Who == "ExcessBaggage")
			{
				const int32 Stage = S.Model == 3 ? 2 : S.Model % 4;
				if (Stage == 0) { Side = 540.f; Long = 380.f; }
				else if (Stage == 1) { Side = 360.f; Long = 260.f; }
				else { Side = 165.f; Long = 135.f; }
			}
			Side *= BossShadowSize; Long *= BossShadowSize;
			const float FloorZ = Ground(S.Flat(), float(S.Pos.Z) + 200.f);
			const float Sample = FMath::Clamp(FMath::Min(Side, Long) * 0.5f, 100.f, 260.f);
			const float Zx = Ground(S.Flat() + FVector2f(Sample, 0.f), FloorZ + 200.f) - Ground(S.Flat() - FVector2f(Sample, 0.f), FloorZ + 200.f);
			const float Zy = Ground(S.Flat() + FVector2f(0.f, Sample), FloorZ + 200.f) - Ground(S.Flat() - FVector2f(0.f, Sample), FloorZ + 200.f);
			const FQuat Tilt = FQuat::FindBetweenNormals(FVector::UpVector, FVector(-Zx, -Zy, 2.f * Sample).GetSafeNormal());
			// Roads are domed, so a flat shadow would lie half under them. It goes up to the highest ground below it, but never climbs a wall.
			float Lift = 0.f;
			for (int32 i = 0; i < 16; ++i)
			{
				const float Angle = i * PI / 4.f, Out = i < 8 ? 0.45f : 0.85f;
				const FVector Turned = FPropArt::Facing(S.Yaw).RotateVector(FVector(FMath::Cos(Angle) * Side, FMath::Sin(Angle) * Long, 0.f) * Out);
				const FVector2f By(Turned.X, Turned.Y);
				Lift = FMath::Max(Lift, Ground(S.Flat() + By, FloorZ + 200.f) - (FloorZ + (By.X * Zx + By.Y * Zy) / (2.f * Sample)));
			}
			Lift = FMath::Min(Lift, 60.f) + 10.f;
			const float Above = FMath::Max(float(S.Pos.Z) - FloorZ, 0.f);
			const float Air = FMath::Clamp(1.f - Above / 2600.f, 0.35f, 1.f);
			const float Shade = (S.bDead ? FMath::Clamp((float)(S.GoneAt - Now) * 5.f, 0.f, 1.f) : 1.f) * BossShadowDark * Air;
			if (Shade > 0.01f)
			{
				if (Art.Has("Burp_Shadow"))
					Art.Put("Burp_Shadow", FTransform(Tilt * FPropArt::Facing(S.Yaw), FVector(S.Pos.X, S.Pos.Y, FloorZ + Lift), FVector(Side / 400.f * S.Size * Air, Long / 400.f * S.Size * Air, 1.f)), NAME_None, 0.f, &Pieces.FindOrAdd(S.Id).Shadow, Shade);
				else
					Round->Fx()->Disc(FVector(S.Pos.X, S.Pos.Y, FloorZ + Lift), (Side + Long) * 0.45f * S.Size * Air, FLinearColor(0.02f, 0.02f, 0.05f), 0.32f * Shade);
			}
		}
		if (S.bDead) return;
		// These marks follow his aim until he commits. Only car attacks get
		// them, never the same animation played against a tower or the tank.
		if (FBossMoves::bWarnings)
		{
			const auto Mark = [&](FVector2f Origin, FVector2f Way, float From, float To, float Radius, float Until)
			{
				if (B.Time >= Until) return;
				AttackMarks::Along(From, To, Radius, [&](float Dist)
				{
					const FVector2f Spot = Origin + Way * Dist;
					const double Floor = AttackMarks::Surface(Ground(Spot, S.Pos.Z + 200.f));
					Round->Fx()->WarningDisc(FVector(Spot.X, Spot.Y, Floor), Radius, FLinearColor(1.f, .22f, .05f), .18f + .42f * B.Time / Until);
				});
			};
			if (B.Act == EBossAct::Smash || B.Act == EBossAct::Pop)
				Mark(S.Flat(), BossArt::Front(S), -100.f, FBossMoves::Of(S, TEXT("StrikeReach"), 15.f) * 100.f, FBossMoves::Of(S, TEXT("StrikeWidth"), 8.4f) * 50.f, B.Act == EBossAct::Pop ? BossArt::PopHits : Kind(S).Lands);
			else if (B.Act == EBossAct::Warn)
				Mark(S.Flat(), BossArt::Front(S), 640.f, 2000.f, 440.f, FBossMoves::RamStrikes);
			else if (B.Act == EBossAct::BigWave)
			{
				// The crest rises across the road, even where the road turns.
				const float Start = FBossMoves::Of(S, TEXT("WaveStart"), 12.f), Half = FBossMoves::Of(S, TEXT("WaveWidth"), 18.f) * 50.f;
				const FRoad& Road = Map->Roads[S.Road];
				const bool bRoad = S.Mood == ESurferMood::Walk;
				const FVector2f F = bRoad ? Road.Forward(S.Along + Start) : BossArt::Front(S);
				const FVector2f Center = bRoad ? Road.At(S.Along + Start) : S.Flat() + F * Start * 100.f;
				Mark(Center, FVector2f(-F.Y, F.X), -Half, Half, 250.f, FMath::Max(FBossMoves::Of(S, TEXT("WaveWarning"), 2.f), .3f));
			}
		}
		if (S.Info->Name == "KiteCaptain")
		{
			// Before he strikes, his shadow gets darker and smaller where he is going to land.
			const float Lands = Kind(S).Lands, Time = B.Act == EBossAct::Smash ? B.Time : S.bSwinging ? S.SwingTime : -1.f;
			if (Time < 0.f || Time > Lands) return;
			const FVector2f F = BossArt::Front(S);
			const float K = Time / Lands, Ahead = FBossMoves::Of(S, TEXT("StrikeReach"), 9.f) * 55.f;
			const FVector2f P = S.Flat() + F * Ahead;
			Round->Fx()->Disc(FVector(P.X, P.Y, Ground(P, S.Pos.Z) + 12.f), FMath::Lerp(700.f, 380.f, K), FLinearColor(0.02f, 0.02f, 0.05f), 0.2f + 0.45f * K);
			return;
		}
		if (S.Info->Name != "SharkRider") return;
		// Too close to the lens she isn't drawn, see SeeCar.h. Then her slabs of earth go with her, or they hang in front of it in pieces.
		if (FPhoneHeat::On() && S.ViewSize < 0.5f) return;
		FMovePieces& P = Pieces.FindOrAdd(S.Id);
		const FTransform Here(FPropArt::Facing(S.Yaw), S.Pos);
		const bool bSwims = BossArt::Swims(S.Pos);
		// The heap of sand is a flat square of 14 m around its edge. On a slope its corners stood in the air, so it lies along the ground there, and a bit deeper.
		FTransform Lies = Here;
		if (FPhoneLook::bLaySand && !bSwims)
		{
			const auto High = [&](float X, float Y) { const FVector2f At = S.Flat() + FVector2f(X, Y); return FVector(At.X, At.Y, Ground(At, S.Pos.Z + 300.f)); };
			const FVector Up = ((High(500.f, 0.f) - High(-500.f, 0.f)) ^ (High(0.f, 500.f) - High(0.f, -500.f))).GetSafeNormal();
			if (Up.Z > 0.6) { const FQuat Lean = FQuat::FindBetweenNormals(FVector::UpVector, Up); Lies = FTransform(Lean * Here.GetRotation(), S.Pos - Up * 22.); }
		}
		// In the ski valley it's snow, not sand.
		const auto Show = [&](FName Piece, FName Clip, float Time, FPropMemo& Memo) { const FTransform& At = Piece == "SandBulge" ? Lies : Here; if (!FMapTrick::ShowsInstead(Piece, At, Clip, Time, S.Id)) Art.Put(Piece, At, Clip, Time, &Memo); };
		if (B.Act == EBossAct::Arrive && !bSwims) Show("SandBulge", "Bulge_Burst", B.Time + 0.5f, P.Sand);
		if (B.Act == EBossAct::Dive && B.Time >= BossArt::FinRises) Show("SharkFin", "Fin_Rise", B.Time - BossArt::FinRises, P.Fin);
		if (B.Act == EBossAct::Under) Show("SharkFin", "Fin_Run", Loop("SharkFin", "Fin_Run", B.Time), P.Fin);
		if (B.Act == EBossAct::Pop)
		{
			if (B.Time < Art.Seconds("SharkFin", "Fin_Sink")) Show("SharkFin", "Fin_Sink", B.Time, P.Fin);
			if (!bSwims) Show("SandBulge", "Bulge_Burst", B.Time, P.Sand);
		}
		if (!bSwims && (B.Act == EBossAct::Under || (B.Act == EBossAct::None && S.Clip == ESurferClip::Run && S.ClipRate > 0.f))) Show("SandWake", "Wake", Loop("SandWake", "Wake", B.Act == EBossAct::Under ? B.Time : S.ClipTime), P.Wake);
	};
	if (FPropArt::bFastPath && !bHasDyingBoss)
	{
		for (const int32 BossIdx : Bosses)
		{
			if (Surfers.IsValidIndex(BossIdx) && Surfers[BossIdx].Info->bBoss) DrawOneBoss(Surfers[BossIdx]);
		}
	}
	else
	{
		for (const FSurfer& S : Surfers)
		{
			if (S.Info->bBoss) DrawOneBoss(S);
		}
	}
}
