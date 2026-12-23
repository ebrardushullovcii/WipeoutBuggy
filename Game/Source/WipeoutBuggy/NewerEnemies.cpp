// The rubber surfer, the leader and the tough ones: what they shrug off, what they carry, and when they hit the car. The chain is in ChainRings.cpp.
#include "NewerEnemies.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	const FName RubberName("RubberSurfer"), LeaderName("SurferLeader"), ChainName("ChainSurfer"), NoodlesName("SurferNoodles"), KitchenName("SurferKitchen"), BurnName("Burn");
	const FName CannonName("WaterCannon"), WhirlpoolName("Whirlpool");
	bool IsNewer(FName N) { return N == RubberName || N == LeaderName || N == ChainName || N == NoodlesName || N == KitchenName; }
}

FName FNewerEnemies::Burning() { return BurnName; }

FNewerEnemies::~FNewerEnemies() { if (Current == this) Current = nullptr; }

void FNewerEnemies::Setup(ACrowd& InCrowd, ARoundGame& InRound, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Keep)
{
	Crowd = &InCrowd; Round = &InRound;
	Current = this;
	Load();
	Chains.Setup(InCrowd, InRound, Dress);
	Dress.Setup(InCrowd, Keep);
}

void FNewerEnemies::Load()
{
	Extras.Reset();
	for (const FDataRow& R : FGameData::Get().Table("enemies").Rows)
	{
		// Older tables don't have these columns. Then everyone is as plain as before.
		const auto Num = [&R](FName Column, float Or) { return R.Columns->Contains(Column) ? R.Num(Column) : Or; };
		FExtra E;
		E.ShrugsOff = Num("ShrugsOff", 0.f); E.LeastDamage = Num("LeastDamage", 1.f); E.WaterTaken = Num("WaterTaken", 1.f);
		E.bGrows = !R.Columns->Contains("HealthGrows") || R.Flag("HealthGrows");
		Extras.Add(FName(*R.Cells[0]), E);
	}
}

void FNewerEnemies::Clear()
{
	if (!Crowd) return;
	Load();
	Robbed.Reset();
	NextLook = 0;
	Chains.Clear();
	Dress.Clear();
}

void FNewerEnemies::Spawned(FSurfer& S)
{
	if (S.Info->Name == ChainName) Chains.Join(S);
	// His second look is the one without the chest.
	else if (S.Info->Name == LeaderName && S.Kind) S.Model = 0;
}

void FNewerEnemies::Advance(float Dt)
{
	const ABuggyPawn* Car = Round->Car();
	bCarDown = Car && !Round->IsOver() && !(Car->GetState().GroundedWheels == 0 && Car->GetState().AirTime > 0.15f);
	if (Car) { CarAt = Car->GetActorLocation(); CarHalf = Car->Model().Box.Size() * Car->GetSize(); }
	Chains.Advance(Dt);

	const double Now = Crowd->Clock();
	if (Now < NextLook) return;
	NextLook = Now + 0.25;
	Dress.Tidy(Now);
	for (FSurfer& S : Crowd->Surfers)
	{
		if (S.Info->Name != LeaderName || S.bDead || S.Mood != ESurferMood::HitTank || Robbed.Contains(S.Id)) continue;
		// He got through. The chest has seen enough and leaves without him.
		Robbed.Add(S.Id);
		if (S.Kind) S.Model = 1;
		Round->FoamPuff(S.Pos + FVector(0, 0, 160), 1.2f);
		Round->Noise("ChestGone", S.Pos);
	}
}

bool FNewerEnemies::HitsCar(const FSurfer& S) const
{
	if (S.Mood != ESurferMood::Walk && S.Mood != ESurferMood::GoHome && S.Mood != ESurferMood::HitTank && S.Mood != ESurferMood::HitTower) return false;
	if (S.Info->bBoss || S.Info->bHuntsCar || S.Info->CarDamage <= 0.f || (!bEveryoneHits && !IsNewer(S.Info->Name))) return false;
	if (S.bSwinging) return S.bSwingAtCar; // whatever they began, they finish
	const double Now = Crowd->Clock();
	if (!bCarDown || Now < S.NextAttack || Now < S.AngryUntil || Crowd->InAir(S)) return false;
	// Nearly everyone is far away, so the cheap question comes first.
	const float Reach = S.Info->AttackRange * 100.f - 20.f;
	return FVector::DistSquared2D(CarAt, S.Pos) < FMath::Square(Reach + CarHalf) && FMath::Abs(CarAt.Z - S.Pos.Z) < 260.f && Round->GapToCar(S.Pos) < Reach;
}

float FNewerEnemies::Takes(FSurfer& S, float Damage, const FDamageFrom& From)
{
	if (From.IsCar() || S.Info->Name != RubberName || !bRubber) return Damage;
	if (S.bWashed)
	{
		// Without his rings he is a surfer like the others, and looks like one.
		if (S.Kind) { S.Kind = 0; S.Model = S.Id % Dress.Looks(); Round->FoamPuff(S.Pos + FVector(0, 0, 100), 1.f); }
		return Damage;
	}
	const FExtra* E = Extras.Find(S.Info->Name);
	if (!E) return Damage;
	const ATowerActor* T = Round->Tower(From.Tower);
	// He simply floats.
	if (T && T->Info && (T->Info->Name == CannonName || T->Info->Name == WhirlpoolName)) Damage *= E->WaterTaken;
	if (From.Weapon == BurnName) return Damage;
	const float Rest = FMath::Max(Damage * E->LeastDamage, Damage - E->ShrugsOff * S.MaxHealth);
	if (Damage > 0.f && Rest < Damage * 0.5f && Dress.Boing(S, Crowd->Clock())) Round->Noise("BallBounce", S.Pos, 0.35f, 1.25f);
	return Rest;
}

float FNewerEnemies::Health(FName Enemy, float Given) const
{
	const FExtra* E = Extras.Find(Enemy);
	if (!E || E->bGrows || !Round) return Given;
	// Only the difficulty and endless mode make these tougher. You see who is tough by what they wear.
	const int32 Extra = Round->IsEndless() ? FMath::Max(Round->Wave() - Round->WaveCount(), 0) : 0;
	return Round->DifficultyInfo().EnemyHealth * FMath::Pow(Round->Rule("EndlessHealthGrowth"), (float)Extra);
}

int32 FNewerEnemies::Chests(FSurfer& S, float Roll, float Share) const
{
	// A leader always has his, however little this wave's surfers are worth, unless he got through to the tank.
	if (S.Info->Name != LeaderName) return Roll < S.Info->ChestChance * Share ? 1 : 0;
	if (S.Kind) S.Model = 1;
	return !Robbed.Contains(S.Id) && Roll < S.Info->ChestChance ? 1 : 0;
}
