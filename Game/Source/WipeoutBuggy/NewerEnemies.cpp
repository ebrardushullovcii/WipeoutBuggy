// The rubber surfer, the leader and the tough ones: what they shrug off and what they carry. The chain is in ChainRings.cpp.
#include "NewerEnemies.h"
#include "Arsenal.h"
#include "Crowd.h"
#include "BuggyPawn.h"
#include "SoundBoard.h"
#include "SpeedSwitches.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	const FName RubberName("RubberSurfer"), LeaderName("SurferLeader"), ChainName("ChainSurfer"), NoodlesName("SurferNoodles"), KitchenName("SurferKitchen"), BurnName("Burn");
	const FName CannonName("WaterCannon"), WhirlpoolName("Whirlpool");
	const FName ArmorLeastName("ArmorLeast"), WeaponMaxLevelName("WeaponMaxLevel"), ArmorTierName("ArmorTier");
	const FName BallBounceName("BallBounce"), ChestGoneName("ChestGone"), EndlessHealthGrowthName("EndlessHealthGrowth");
}

FName FNewerEnemies::Burning() { return BurnName; }

FNewerEnemies::~FNewerEnemies() { Detach(); }

void FNewerEnemies::Detach()
{
	if (Current == this) Current = nullptr;
	Crowd = nullptr; Round = nullptr;
	Chains.Detach();
}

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
		// Older tables don't have these columns, and older rows leave them empty. Then everyone is as plain as before.
		const auto Num = [&R](FName Column, float Or) { return R.Text(Column).IsEmpty() ? Or : R.Num(Column); };
		FExtra E;
		E.ShrugsOff = Num("ShrugsOff", 0.f); E.LeastDamage = Num("LeastDamage", 1.f); E.WaterTaken = Num("WaterTaken", 1.f);
		E.bGrows = R.Text("HealthGrows").IsEmpty() || R.Flag("HealthGrows");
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
	// Their art asks for this, so you see them from 50 m away.
	else if (S.Info->Name == NoodlesName || S.Info->Name == KitchenName || (S.Info->Name == RubberName && S.Kind)) S.Size *= 1.1f;
}

void FNewerEnemies::Advance(float Dt)
{
	if (!Crowd) return;
	Chains.Advance(Dt);

	const double Now = Crowd->Clock();
	if (Now < NextLook) return;
	NextLook = Now + 0.25;
	Dress.Tidy(Now);
	for (auto It = Robbed.CreateIterator(); It; ++It) if (!Crowd->Find(*It)) It.RemoveCurrent();
	// Reuse the leader check. Never keep a surfer pointer beyond this pass.
	USoundBoard* Board = Round->GetSounds();
	const bool bListen = Board && USoundBoard::bDetails && !FSpeedLab::bNoSounds && Round->Car() && Round->GetPhase() == ERoundPhase::Fighting;
	const FVector Car = bListen ? Round->Car()->GetActorLocation() : FVector::ZeroVector;
	FNearbySounds Nearby;
	for (FSurfer& S : Crowd->Surfers)
	{
		if (bListen && !S.bDead) Nearby.Listen(*Round, S, Car);
		if (S.Info->Name != LeaderName || S.bChestCarrier || S.bDead || S.Mood != ESurferMood::HitTank || Robbed.Contains(S.Id)) continue;
		// He got through. The chest has seen enough and leaves without him.
		Robbed.Add(S.Id);
		if (S.Kind) S.Model = 1;
		Round->FoamPuff(S.Pos + FVector(0, 0, 160), 1.2f);
		Round->Noise(ChestGoneName, S.Pos);
	}
	if (bListen) Board->Nearby(Nearby, Car);
}

float FNewerEnemies::ArmorLeast() { return ArmorShare >= 0.f ? ArmorShare : FMath::Clamp(FGameData::Get().Rule(ArmorLeastName), 0.f, 1.f); }

/** Pots and pans are the reason to finish towers and weapons: the more upgrades, the more gets through. */
float FNewerEnemies::ThroughArmor(const FDamageFrom& From) const
{
	float Done = 1.f; // ramming, tricks, thrown things and merged ones always get through
	if (From.IsCar())
	{
		const FLoadout& Load = Round->Arms()->Load;
		const FWeaponInfo* W = Load.Weapon(From.Weapon);
		const int32 Level = Load.WeaponLevel(From.Weapon);
		if (W && !W->bSuper && Level > 0 && From.Item.IsNone()) Done = (Level - 1) / FMath::Max(FGameData::Get().Rule(WeaponMaxLevelName) - 1.f, 1.f);
	}
	else if (const ATowerActor* T = Round->Tower(From.Tower); T && !MergedTowers::IsMerged(*T)) Done = FMath::Max(T->Tier[0], T->Tier[1]) / FMath::Max(FGameData::Get().Rule(ArmorTierName), 1.f);
	return FMath::Lerp(ArmorLeast(), 1.f, FMath::Clamp(Done, 0.f, 1.f));
}

float FNewerEnemies::Takes(FSurfer& S, float Damage, const FDamageFrom& From)
{
	// Washed off or carried away, pots and pans protect nobody: Heavy duty, the repo men and Mum tidying up all set bWashed.
	if (S.Info->Name == KitchenName && !(S.bWashed && FEnemyDress::bWashOff)) return Damage * ThroughArmor(From);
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
	const float Shrug = E->ShrugsOff * S.MaxHealth * (From.Step > 0.f ? From.Step * 60.f : 1.f);
	const float Rest = FMath::Max(Damage * E->LeastDamage, Damage - Shrug);
	if (Damage > 0.f && Rest < Damage * 0.5f && Dress.Boing(S, Crowd->Clock())) Round->Noise(BallBounceName, S.Pos, 0.35f, 1.25f);
	return Rest;
}

float FNewerEnemies::Health(FName Enemy, float Given) const
{
	const FExtra* E = Extras.Find(Enemy);
	if (!E || E->bGrows || !Round) return Given;
	// Only the difficulty, the map and endless mode make these tougher. You see who is tough by what they wear.
	const int32 Extra = Round->IsEndless() ? FMath::Max(Round->Wave() - Round->WaveCount(), 0) : 0;
	constexpr double MostScale = 1e24;
	const double Scale = double(Round->DifficultyInfo().EnemyHealth) * double(Round->MapTougher()) * FMath::Pow(double(Round->Rule(EndlessHealthGrowthName)), double(Extra));
	return FMath::IsFinite(Scale) ? float(FMath::Min(Scale, MostScale)) : float(MostScale);
}

int32 FNewerEnemies::Chests(FSurfer& S, float Roll, float Share) const
{
	// A leader always has his, however little this wave's surfers are worth, unless he got through to the tank.
	if (S.Info->Name != LeaderName) return Roll < S.Info->ChestChance * Share ? 1 : 0;
	if (S.Kind) S.Model = 1;
	return !Robbed.Contains(S.Id) && Roll < S.Info->ChestChance ? 1 : 0;
}
