// The bosses of the five new maps: what they share. Their fights are in FreshFights.cpp, their pages of the F1 menu in FreshBossPages.cpp.
#include "Crowd.h"
#if defined(WB_FRESH_BOSSES) // from Crowd.h, once docs/new-bosses/hooks.patch is in
#include "FreshBosses.h"
#include "BossMoves.h"
#include "AttackMarks.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "EnemyDress.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "GameData.h"
#include "MapKeep.h"
#include "MergedTowers.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "TowerActor.h"
#if __has_include("MapTrick.h")
#include "MapTrick.h"
#define WB_FRESH_MAPS 1
#else
#define WB_FRESH_MAPS 0
#endif

namespace
{
	/** What the game knows about each of them besides the numbers. Lands is when a hit on the tank counts, Breaks when he changes to his last look, Lasts when he is gone, all as frames of the art. */
	struct FFreshKind { const TCHAR* Name; EFreshBoss Who; float Lands, Breaks, Lasts, Entrance, Stride; const TCHAR* Arrives; };
	const FFreshKind FreshKinds[] = {
		{ TEXT("LordThermidor"), EFreshBoss::Lobster, 34.f, 70.f, 300.f, 110.f, 0.f, TEXT("ThermidorArrives") },
		{ TEXT("BigBrenda"), EFreshBoss::Hen, 32.f, 60.f, 190.f, 110.f, 3.4f, TEXT("BrendaArrives") },
		{ TEXT("ExcessBaggage"), EFreshBoss::Baggage, 36.f, 30.f, 170.f, 110.f, 2.25f, TEXT("BaggageArrives") },
		{ TEXT("CuckooKlaus"), EFreshBoss::Clock, 32.f, 96.f, 200.f, 120.f, 0.f, TEXT("KlausArrives") },
		{ TEXT("PlanetGouda"), EFreshBoss::Mouse, 38.f, 270.f, 420.f, 120.f, 2.8f, TEXT("GoudaArrives") } };
	const FFreshKind* KindFor(EFreshBoss Who) { for (const FFreshKind& K : FreshKinds) if (K.Who == Who) return &K; return nullptr; }
	const FLinearColor WarnColor(1.f, .22f, .05f);
	/** None of the older bosses' acts, so towers and garden gnomes see that he is busy and nobody takes it for one of theirs. */
	constexpr EBossAct Busy = EBossAct(200);
}

// ---------------------------------------------------------------- numbers

EFreshBoss FFreshBosses::WhoIs(const FSurfer& S)
{
	if (!S.Info || !S.Info->bBoss) return EFreshBoss::None;
	static const TMap<FName, EFreshBoss> All = [] { TMap<FName, EFreshBoss> L; for (const FFreshKind& K : FreshKinds) L.Add(K.Name, K.Who); return L; }();
	const EFreshBoss* Is = All.Find(S.Info->Name);
	return Is ? *Is : EFreshBoss::None;
}

FName FFreshBosses::NameOf(EFreshBoss Who) { const FFreshKind* K = KindFor(Who); return K ? FName(K->Name) : FName(); }

float FFreshBosses::Usual(FName Row)
{
	const FDataRow* R = FGameData::Get().Table("boss_moves").Find(Row);
	return R ? R->Num("Value") : 0.f;
}

float FFreshBosses::Num(FName Row) { const float* V = Mine.Find(Row); return V ? *V : Usual(Row); }

float FFreshBosses::Num(EFreshBoss Who, const TCHAR* Stat, float Or)
{
	const FName Row(*FString::Printf(TEXT("%s_%s"), *NameOf(Who).ToString(), Stat));
	if (const float* V = Mine.Find(Row)) return *V;
	const FDataRow* R = FGameData::Get().Table("boss_moves").Find(Row);
	return R ? R->Num("Value") : Or;
}

void FFreshBosses::SetNum(FName Row, float Value)
{
	// What the table says isn't kept, so later changes there still count.
	if (FMath::IsNearlyEqual(Usual(Row), Value, 1e-4f)) Mine.Remove(Row); else Mine.Add(Row, Value);
}

// ---------------------------------------------------------------- setup

FFreshBosses::~FFreshBosses() { Detach(); }

void FFreshBosses::Detach()
{
	if (Current == this) Current = nullptr;
	Crowd = nullptr; Round = nullptr; Dress = nullptr;
}

void FFreshBosses::Setup(ACrowd& InCrowd, ARoundGame& InRound)
{
	Crowd = &InCrowd; Round = &InRound; Dress = &InCrowd.Newer.Dress;
	Current = this;
	Dice.GenerateNewSeed();
	for (ACrowd::FKind& K : Crowd->Kinds)
		for (const FFreshKind& F : FreshKinds)
			if (K.Name == F.Name) { K.Lands = (F.Lands - 1.f) / 30.f; K.Wide = 8.f; K.Kick = 0.f; K.Lasts = F.Lasts / 30.f; K.Stride = F.Stride; }
	bArt = FPaths::FileExists(FPaths::ProjectContentDir() / TEXT("Data/boss_props.json"));
	if (bArt) Art.Setup(Crowd, TEXT("boss_props.json"));
	if (UStaticMesh* RampCube = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")))
	{
		for (int32 RampIdx = 0; RampIdx < 2; ++RampIdx)
		{
			if (Ramps[RampIdx].IsValid()) continue;
			UStaticMeshComponent* RampComp = NewObject<UStaticMeshComponent>(Crowd);
			RampComp->SetMobility(EComponentMobility::Movable);
			RampComp->SetStaticMesh(RampCube);
			RampComp->SetVisibility(false);
			RampComp->SetGenerateOverlapEvents(false);
			RampComp->SetCanEverAffectNavigation(false);
			RampComp->SetCollisionObjectType(ECC_WorldDynamic);
			RampComp->SetCollisionResponseToAllChannels(ECR_Ignore);
			RampComp->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
			RampComp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			RampComp->RegisterComponent();
			Crowd->AddInstanceComponent(RampComp);
			Ramps[RampIdx] = RampComp;
		}
	}
	Clear();
}

void FFreshBosses::Clear()
{
	Minds.Reset(); Puddles.Reset(); Eggs.Reset(); Litter.Reset(); Hushed.Reset(); Socks.Reset(); Feathers.Reset(); Trail.Reset();
	if (Crowd) for (const FWaiterCall& W : WaiterCalls) Crowd->StopAttracting(W.Call);
	WaitersDue.Reset(); WaiterCalls.Reset();
	Feels = FBossForces();
	if (ABuggyPawn* C = bFelt ? Car() : nullptr) C->SetBoss(Feels);
	bFelt = false;
	for (TWeakObjectPtr<UStaticMeshComponent>& Ramp : Ramps) if (Ramp.IsValid()) Ramp->SetCollisionEnabled(ECollisionEnabled::NoCollision);
}

FFreshBosses::FMind* FFreshBosses::Find(const FSurfer& S) { return Minds.Find(S.Id); }

FFreshBosses::FMind& FFreshBosses::Meet(const FSurfer& S)
{
	if (FMind* M = Minds.Find(S.Id)) return *M;
	FMind& M = Minds.Add(S.Id);
	M.Who = WhoIs(S); M.Id = S.Id;
	if (M.Who == EFreshBoss::Mouse) FillRing(M);
	return M;
}

FSurfer* FFreshBosses::ById(int32 Id) const { return Crowd->Find(Id, true); }
FSurfer* FFreshBosses::Here(EFreshBoss Who) const { return Crowd->Surfers.FindByPredicate([Who](const FSurfer& S) { return !S.bDead && WhoIs(S) == Who; }); }
ABuggyPawn* FFreshBosses::Car() const { return Round ? Round->Car() : nullptr; }
bool FFreshBosses::CarDown() const { const ABuggyPawn* C = Car(); return C && (C->GetState().GroundedWheels > 0 || C->GetState().AirTime < 0.15f); }
float FFreshBosses::CarSpeed() const { const ABuggyPawn* C = Car(); return C ? (float)C->GetState().Velocity.Size2D() / 100.f : 0.f; }
double FFreshBosses::Now() const { return Crowd->Clock(); }
FVector2f FFreshBosses::Forward(const FSurfer& S) { return FVector2f(FMath::Cos(FMath::DegreesToRadians(S.Yaw)), FMath::Sin(FMath::DegreesToRadians(S.Yaw))); }

FVector2f FFreshBosses::ToCar(const FSurfer& S) const
{
	const ABuggyPawn* C = Car();
	return C ? FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y) - S.Flat() : FVector2f(1e6f, 0.f);
}

void FFreshBosses::Settle(FSurfer& S, float Dt) const { S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Crowd->Ground(S.Flat(), S.Pos.Z), Dt, 9.f); }

void FFreshBosses::TurnTo(FSurfer& S, const FVector2f& Way, float DegreesPerSecond, float Dt)
{
	if (Way.IsNearlyZero()) return;
	const float Want = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
	S.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(S.Yaw, Want), -DegreesPerSecond * Dt, DegreesPerSecond * Dt);
}

// ---------------------------------------------------------------- moves

float FFreshBosses::Seconds(const FSurfer& S, FName Clip, float Or) const
{
	const FOwnMove* Is = S.Kind ? Dress->Move(S.Info->Name, Clip) : nullptr;
	return Is ? Is->Seconds() : Or;
}

void FFreshBosses::Do(FSurfer& S, FMind& M, FName Move)
{
	M.Does = Move; M.Time = M.Was = 0.f; M.Count = 0;
	M.Clip = Move; M.ClipTime = 0.f; M.Rate = 1.f;
	if (M.Asked == Move) M.Asked = NAME_None;
	S.Boss.Act = Busy;
	S.bSwinging = false;
	// What you hear on the first frame of a move. Most of these are warnings: the hit has its own sound, because a tower can stop him in between.
	static const TMap<FName, FName> Begins = {
		{ "Butter", "ThermidorPours" }, { "Tip_Up", "ThermidorUp" },
		{ "Lay", "BrendaSits" }, { "Peck", "BrendaAims" }, { "Stare_In", "BrendaStare" }, { "Stare_Out", "BrendaWakes" },
		{ "Timber", "BaggageLeans" }, { "Timber_Up", "BaggageUp" }, { "Laundry", "BaggageSpins" }, { "Bite", "BaggageGrowl" },
		{ "Door_Shut", "KlausDoorShut" }, { "Backfire", "KlausBackfire" }, { "Boot", "KlausLiftsBoot" }, { "Midnight", "KlausBreath" },
		{ "Inhale", "GoudaInhale" }, { "Burp", "GoudaFull" }, { "Belly_In", "GoudaSits" } };
	if (const FName* Begin = Begins.Find(Move)) Round->Noise(*Begin, S.Pos);
}

void FFreshBosses::Sound(FSurfer& S, FMind& M)
{
	// The swing at the tank or at a tower. The sounds have the hit where the clip has it.
	if (S.bSwinging && !M.bSwung)
	{
		const FName Swings[] = { "ThermidorAttack", "BrendaAttack", "BaggageAttack", "KlausAttack", "GoudaAttack" };
		const int32 Who = M.Who == EFreshBoss::Lobster ? 0 : M.Who == EFreshBoss::Hen ? 1 : M.Who == EFreshBoss::Baggage ? 2 : M.Who == EFreshBoss::Clock ? 3 : 4;
		Round->Noise(Who != 2 || M.Stage == 0 ? Swings[Who] : M.Stage == 1 ? FName("BaggageAttackMiddle") : FName("BaggageAttackSmall"), S.Pos);
	}
	M.bSwung = S.bSwinging;

	// On his way: steps in time with the clip, and what rolls or runs.
	if (M.Does.IsNone() && M.Clip.IsNone() && !S.bSwinging && S.Mood == ESurferMood::Walk && S.Clip == ESurferClip::Run && S.ClipRate > 0.f)
	{
		float Each = 0.f; // seconds of the clip from one step to the next
		FName Step, Loop;
		switch (M.Who)
		{
		case EFreshBoss::Lobster: Loop = "thermidor_roll_loop"; break;
		case EFreshBoss::Hen: Step = "BrendaStep"; Each = 20.f / 30.f; break;
		case EFreshBoss::Baggage: if (M.Stage == 0) { Step = "BaggageStep"; Each = 24.f / 30.f; } else Loop = M.Stage == 1 ? "baggage_wheels_loop" : "baggage_run_loop"; break;
		case EFreshBoss::Mouse: Step = "GoudaStep"; Each = 40.f / 30.f; Loop = "gouda_feet_loop"; break;
		default: break; // Klaus steps with his second hand, see Clock()
		}
		if (Each > 0.f) if (const int32 Taken = FMath::FloorToInt(S.ClipTime / Each); Taken != M.Stepped) { M.Stepped = Taken; Round->Noise(Step, S.Pos); }
		if (!Loop.IsNone()) Crowd->Hum(Loop, S.Pos, 1.f);
		return;
	}
	FName Loop;
	if (M.Does == "Belly_Loop") Loop = M.Who == EFreshBoss::Lobster ? FName("thermidor_belly_loop") : FName();
	else if (M.Does == "Stare_Loop") Loop = "brenda_stare_loop";
	else if (M.Does == "Timber_Loop") Loop = "baggage_down_loop";
	else if (M.Does == "Hang") Loop = "baggage_hang_loop";
	else if (M.Does == "Dizzy") Loop = "klaus_dizzy_loop";
	else if (M.Does == "Stopped") Loop = "klaus_stopped_loop";
	else if (M.Does == "Float") Loop = "gouda_float_loop";
	else if (M.Does == "Inhale" && M.Clip == "Inhale_Loop") Loop = "gouda_inhale_loop";
	if (!Loop.IsNone()) Crowd->Hum(Loop, S.Pos, 1.f);
}

void FFreshBosses::Over(FSurfer& S, FMind& M)
{
	M.Does = NAME_None; M.Time = M.Was = 0.f; M.Count = 0; M.Taken = 1.f;
	M.Clip = NAME_None;
	S.Boss.Act = EBossAct::None;
	S.bSwinging = false;
	S.NextAttack = FMath::Max(S.NextAttack, Now() + 0.5);
}

void FFreshBosses::FromHere(FSurfer& S)
{
	S.Tower = INDEX_NONE;
	Crowd->WalkOn(S, 70.f); // he walks back to the road instead of jumping there
}

bool FFreshBosses::Wants(const FMind& M, FName Move, bool bMoment)
{
	if (M.Asked == Move) return true;
	const float* Rest = M.Rest.Find(Move);
	return bMoment && (!Rest || *Rest <= 0.f);
}

void FFreshBosses::Mark(FMind& M, float From, float To, float Half, float Share) { M.MarkFrom = From * 100.f; M.MarkTo = To * 100.f; M.MarkHalf = Half * 100.f; M.MarkShare = FMath::Clamp(Share, 0.05f, 1.f); }

bool FFreshBosses::Strike(FSurfer& S, float From, float To, float Half, float ToCarDamage, float Fling, float ToTowers, FName Sound)
{
	const FVector2f F = Forward(S);
	bool bHit = false;
	Round->Noise(Sound, S.Pos);
	Round->FoamPuff(S.Pos + FVector(F.X, F.Y, 0) * (From + To) * 50.f, 2.f);
	if (ABuggyPawn* C = Car(); C && CarDown())
	{
		const FVector2f D = ToCar(S);
		const float Ahead = FVector2f::DotProduct(D, F), Aside = FMath::Abs(D.X * F.Y - D.Y * F.X), Room = 130.f;
		if (Ahead > From * 100.f - Room && Ahead < To * 100.f + Room && Aside < Half * 100.f + Room && FMath::Abs(C->GetActorLocation().Z - S.Pos.Z) < 700.f)
		{
			bHit = true;
			Round->HurtCar(ToCarDamage * S.Hits, S.Info->Name.ToString(), &S);
			if (Fling > 0.f) C->Toss(FVector(F.X * Fling, F.Y * Fling, FMath::Min(Fling * 0.7f, 700.f)));
		}
	}
	if (ToTowers > 0.f)
		for (int32 i = 0; i < Round->AllTowers().Num(); ++i)
			if (const ATowerActor* T = Round->Tower(i); T && !T->IsKnockedOut() && TowerHeight(*T, S.Pos.Z))
			{
				const FVector2f D = FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y) - S.Flat();
				const float Ahead = FVector2f::DotProduct(D, F), Aside = FMath::Abs(D.X * F.Y - D.Y * F.X), Room = T->Girth() * 0.7f;
				if (Ahead > From * 100.f - Room && Ahead < To * 100.f + Room && Aside < Half * 100.f + Room) HitTower(i, ToTowers * S.Hits);
			}
	return bHit;
}

void FFreshBosses::HitTower(int32 Index, float Damage)
{
	const ATowerActor* T = Round->Tower(Index);
	if (!T) return;
	static const FName Most("TowerHitMost");
	if (FGameData::Get().Table("rules").Find(Most)) Damage = FMath::Min(Damage, T->MaxHealth * Round->Rule(Most));
	Round->HurtTower(Index, Damage);
}

bool FFreshBosses::Blast(FSurfer& S, const FVector& At, float Radius, float ToCarDamage, float Fling, float TowerRadius, float ToTowers)
{
	bool bHit = false;
	if (ABuggyPawn* C = Car(); C && CarDown() && FVector::Dist2D(C->GetActorLocation(), At) < Radius * 100.f + 100.f && FMath::Abs(C->GetActorLocation().Z - At.Z) < 700.f)
	{
		bHit = true;
		if (ToCarDamage > 0.f) Round->HurtCar(ToCarDamage * S.Hits, S.Info->Name.ToString(), &S);
		const FVector Out = (C->GetActorLocation() - At).GetSafeNormal2D();
		if (Fling > 0.f) C->Toss(FVector(Out.X * Fling, Out.Y * Fling, FMath::Min(Fling * 0.6f, 800.f)));
	}
	if (ToTowers > 0.f)
		for (int32 i = 0; i < Round->AllTowers().Num(); ++i)
			if (const ATowerActor* T = Round->Tower(i); T && !T->IsKnockedOut() && TowerHeight(*T, At.Z) && FVector::Dist2D(T->GetActorLocation(), At) < TowerRadius * 100.f) HitTower(i, ToTowers * S.Hits);
	return bHit;
}

float FFreshBosses::HealthForOthers(const FSurfer& S) const
{
	return S.MaxHealth / FMath::Max(S.Info->Health, 0.01f) * Round->DifficultyInfo().EnemyHealth / FMath::Max(Round->DifficultyInfo().BossHealth, 0.01f);
}

void FFreshBosses::Drop(FSurfer& S, FName Who, int32 Count, const FVector& At, float Fling)
{
	const float Health = HealthForOthers(S);
	for (int32 i = 0; i < Count; ++i)
	{
		const float A = (i + Dice.FRand() * 0.6f) * 2.f * PI / FMath::Max(Count, 1);
		const FVector Way(FMath::Cos(A), FMath::Sin(A), 0);
		Crowd->Births.Add({ Who, S.Road, S.Along, Health, S.Hits, At + Way * 90.f + FVector(0, 0, 60), Now() + i * 0.05, Way * Fling + FVector(0, 0, 360) });
	}
}

bool FFreshBosses::TowerHeight(const ATowerActor& T, double Z) const
{
	return FMath::Abs(T.GetActorLocation().Z - Z) <= Round->Rule("BossTowerHeight") * 100.;
}

ATowerActor* FFreshBosses::ClosestTower(const FVector& At, float Radius, bool bAwake) const
{
	ATowerActor* Best = nullptr;
	float Far = Radius * 100.f;
	for (ATowerActor* T : Round->AllTowers())
	{
		if (!T || T->IsKnockedOut() || MergedTowers::Whole(*Round, *T) || !TowerHeight(*T, At.Z) || (bAwake && Quiets(*T))) continue;
		if (const float D = FVector::Dist2D(T->GetActorLocation(), At); D < Far) { Far = D; Best = T; }
	}
	return Best;
}

void FFreshBosses::Quiet(ATowerActor& T, float Long, bool bCase, const FVector& From) { Hushed.Add({ &T, Now(), Now() + Long, bCase, From }); }

bool FFreshBosses::Quiets(const ATowerActor& T) const
{
	const double At = Crowd ? Crowd->Clock() : 0;
	const ATowerActor* Whole = Round ? MergedTowers::Whole(*Round, T) : nullptr;
	// A suitcase needs 0.9 seconds to get there.
	return Hushed.ContainsByPredicate([&](const FQuiet& Q) { return (Q.Who.Get() == &T || (Whole && Q.Who.Get() == Whole)) && At < Q.Until && At >= Q.Since + (Q.bCase ? 0.9 : 0.0); });
}

bool FFreshBosses::IsDown(const FSurfer& S) const { const FMind* M = Minds.Find(S.Id); return M && M->bDown; }

bool FFreshBosses::Move(FSurfer& S, float Dt)
{
	FMind& M = Meet(S);
	M.Was = M.Time; M.Time += Dt; M.ClipTime += Dt * M.Rate;
	M.MarkShare = 0.f;
	S.Boss.Haste = 1.f;

	const FFreshKind& Kind = *KindFor(M.Who);
	// From a saved round, or called by a tower: no big entrance.
	if (!M.bArrived && M.Does.IsNone() && S.Boss.Act == EBossAct::None) M.bArrived = true;
	if (!M.bArrived)
	{
		if (M.Does != "Entrance") { Do(S, M, "Entrance"); S.Boss.Act = EBossAct::Arrive; Round->Noise2D(Kind.Arrives); }
		Settle(S, Dt);
		if (M.Time >= Seconds(S, "Entrance", Kind.Entrance / 30.f)) { M.bArrived = true; Over(S, M); }
		return true;
	}
	// Something outside FFreshBosses cut the move short, such as Gnorman throwing him back into the sea.
	if (!M.Does.IsNone() && S.Boss.Act != Busy) { Over(S, M); M.Rolls = 0.f; M.bDown = false; }

	// Worn down in steps, like the tank. The suitcase does that in its own fight.
	if (M.Who != EFreshBoss::Baggage)
	{
		const float Share = S.Health / FMath::Max(S.MaxHealth, 1.f);
		const int32 Stage = Share > 0.66f ? 0 : Share > 0.33f ? 1 : 2;
		if (Stage > M.Stage)
		{
			Round->FoamPuff(S.Pos + FVector(0, 0, 400), 2.5f); S.Flash = 1.f;
			// The rubber band around a claw snaps and lands beside him: first the big one on his left, then the other.
			if (M.Who == EFreshBoss::Lobster) for (int32 Claw = M.Stage; Claw < Stage; ++Claw)
			{
				const FVector2f F = Forward(S), At = S.Flat() + (F * 1.f + FVector2f(F.Y, -F.X) * (Claw ? -9.f : 9.f)) * 100.f;
				Litter.Add({ "Thermidor_Band", FVector(At.X, At.Y, Crowd->Ground(At, S.Pos.Z + 200.f) + 50.f), S.Yaw + 40.f, Now(), Now() + 15., 90.f, FLinearColor(.05f, .2f, .8f) });
			}
			// The seven falls off the clock face, and later a spring jumps out.
			if (M.Who == EFreshBoss::Clock) for (int32 Lost = M.Stage; Lost < Stage; ++Lost)
			{
				const FVector2f F = Forward(S), At = S.Flat() + (F * 6.f + FVector2f(F.Y, -F.X) * (Lost ? -4.f : 3.f)) * 100.f;
				Litter.Add({ Lost ? FName("Klaus_Spring") : FName("Klaus_Number_Seven"), FVector(At.X, At.Y, Crowd->Ground(At, S.Pos.Z + 200.f) + 40.f), S.Yaw + 30.f, Now(), Now() + 15., 70.f, FLinearColor(1.f, .55f, .08f) });
			}
		}
		M.Stage = Stage;
	}
	S.Model = M.Stage;
	// A suitcase that has lost half of its own health wears plasters: looks 4 to 6, if the art has them.
	if (M.Who == EFreshBoss::Baggage && S.Kind && Crowd->Kind(S).Looks.Num() > 6)
	{
		const float Big = Num(M.Who, TEXT("BigUntil"), .5f), Middle = Num(M.Who, TEXT("MiddleUntil"), .18f);
		if (S.Health < S.MaxHealth * .5f * (M.Stage == 0 ? 1.f + Big : M.Stage == 1 ? Big + Middle : Middle)) S.Model = 4 + M.Stage;
	}

	// Stopped by a tower, or somebody has got hold of him. What he does while he's helpless goes on, unless The Big Hunk is wrestling him.
	if (Now() < S.StopUntil && (!M.bDown || S.StopClip == ESurferClip::Wrestled))
	{
		const bool bOffGround = M.Does == "Air" || M.Does == "Float" || M.Does == "Hang";
		const bool bHung = M.Does == "Hang";
		if (!M.Does.IsNone()) Over(S, M);
		if (bOffGround) { FromHere(S); if (bHung) S.RammedUntil = Now() + 1.; }
		M.Rolls = 0.f; M.bDown = false;
		Settle(S, Dt);
		if (Now() < S.FrozenUntil) S.ClipRate = 0.f;
		else Crowd->Play(S, S.StopClip == ESurferClip::Wrestled && Crowd->Has(S, ESurferClip::Wrestled) ? ESurferClip::Wrestled : ESurferClip::Dazed);
		return true;
	}
	if (S.Boss.Act == EBossAct::Show)
	{
		// What a merged tower asked him to do.
		S.Boss.Time += Dt;
		Crowd->Play(S, S.Boss.Shows); Settle(S, Dt);
		if (S.Boss.Time < Crowd->ClipSeconds(S, S.Boss.Shows)) return true;
		Over(S, M);
	}
	for (TPair<FName, float>& R : M.Rest) R.Value -= Dt;

	bool bBusy = false;
	switch (M.Who)
	{
	case EFreshBoss::Lobster: bBusy = Lobster(S, M, Dt); break;
	case EFreshBoss::Hen: bBusy = Hen(S, M, Dt); break;
	case EFreshBoss::Baggage: bBusy = Baggage(S, M, Dt); break;
	case EFreshBoss::Clock: bBusy = Clock(S, M, Dt); break;
	case EFreshBoss::Mouse: bBusy = Mouse(S, M, Dt); break;
	default: return false;
	}
	if (!S.bDead) Sound(S, M);
	return bBusy;
}

// ---------------------------------------------------------------- once a step

void FFreshBosses::Advance(float Dt)
{
	if (!Crowd) return;
	const double T = Now();
	if (const ABuggyPawn* C = Car())
	{
		const FVector2f P(C->GetActorLocation().X, C->GetActorLocation().Y);
		if (Trail.IsEmpty() || FVector2f::Distance(Trail.Last().At, P) > 100.f) Trail.Add({ P, T });
		if (Trail.Num() > 60) Trail.RemoveAt(0, Trail.Num() - 60);
	}
	Feels = FBossForces();
	Hushed.RemoveAll([&](const FQuiet& Q)
	{
		const ATowerActor* W = Q.Who.Get();
		if (!W || W->IsKnockedOut()) return true;
		// A bump with the car opens the suitcase.
		const ABuggyPawn* C = Car();
		const bool bBumped = Q.bCase && T > Q.Since + 0.9 && C && CarSpeed() > 3.f && FVector::Dist2D(C->GetActorLocation(), W->GetActorLocation()) < W->Girth() + 330.f;
		if (!bBumped && T < Q.Until) return false;
		if (Q.bCase) { Round->Noise("BaggageUnpack", W->GetActorLocation()); Round->Fx()->Burst(W->GetActorLocation() + FVector(0, 0, 350), 14, .9f, FLinearColor(.4f, .13f, .03f), FLinearColor(1.f, .1f, .3f)); }
		return true;
	});
	Puddles.RemoveAll([T](const FPuddle& P) { return T >= P.Until; });
	Litter.RemoveAll([T](const FLitter& L) { return T >= L.Until; });
	for (int32 i = 0; i < 2; ++i)
		if (Ramps[i].IsValid() && Ramps[i]->GetCollisionEnabled() != ECollisionEnabled::NoCollision && !Litter.ContainsByPredicate([i](const FLitter& L) { return L.Piece == (i ? FName("Baggage_Shell_Middle") : FName("Baggage_Shell_Big")); })) Ramps[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	for (const FPuddle& P : Puddles)
	{
		if (T < P.Since) continue;
		const FVector2f At(P.At.X, P.At.Y);
		if (const ABuggyPawn* C = Car(); C && CarDown() && FVector::Dist2D(C->GetActorLocation(), P.At) < P.Radius) Feels.Grip = FMath::Min(Feels.Grip, Num(EFreshBoss::Lobster, TEXT("ButterGrip"), 0.25f));
		// They slide forward on it, on their boards.
		const float Faster = Num(EFreshBoss::Lobster, TEXT("ButterSpeed"), 3.f) * Dt;
		Crowd->Near(At, P.Radius, [&](FSurfer& O) { if (!O.Info->bBoss && O.Mood == ESurferMood::Walk && !Crowd->InAir(O)) O.Along = FMath::Min(O.Along + Faster, Round->Map().Roads[O.Road].Length() - 4.f); });
	}
	RunEggs(Dt);
	RunSocks(Dt);
	for (int32 i = Feathers.Num() - 1; i >= 0; --i)
	{
		FFeather& Fl = Feathers[i];
		Fl.Age += Dt;
		if (Fl.Age >= Fl.Life) { Feathers.RemoveAtSwap(i); continue; }
		Fl.Vel *= FMath::Exp(-1.4f * Dt);
		Fl.Vel.Z -= 140.f * Dt;
		Fl.At += Fl.Vel * Dt;
		Fl.Rot += Fl.Spin * Dt;
	}
	RunWaiters();
}

void FFreshBosses::Celebrate()
{
	for (TPair<int32, FMind>& P : Minds)
	{
		FMind& M = P.Value;
		M.MarkShare = 0.f;
		M.Does = NAME_None;
		M.Clip = NAME_None;
		M.Rolls = 0.f;
		M.bDown = false;
	}
	WaitersDue.Reset();
	Socks.Reset();
}

void FFreshBosses::After(float Dt)
{
	for (auto It = Minds.CreateIterator(); It; ++It)
	{
		FSurfer* S = ById(It.Key());
		if (!S) { It.RemoveCurrent(); continue; }
		FMind& M = It.Value();
		if (!S->bDead) continue;
		const FFreshKind& Kind = *KindFor(M.Who);
		if (M.Does != "Beaten")
		{
			M.Does = "Beaten"; M.Count = 0; M.MarkShare = 0.f; M.Rolls = 0.f; M.From = S->Pos; M.To = FVector(Forward(*S).X, Forward(*S).Y, 0);
			if (M.Who == EFreshBoss::Baggage && !Here(EFreshBoss::Baggage)) Hushed.RemoveAll([](const FQuiet& Q) { return Q.bCase; });
			WaitersDue.RemoveAll([Id = S->Id](const FWaiterOrder& O) { return O.BossId == Id; });
			for (int32 i = WaiterCalls.Num() - 1; i >= 0; --i)
				if (WaiterCalls[i].BossId == S->Id) { Crowd->StopAttracting(WaiterCalls[i].Call); WaiterCalls.RemoveAtSwap(i); }
		}
		const float F = S->MoodTime * 30.f;
		// Frames count from 1, and the beaten one shows on exactly that frame.
		S->Model = F < Kind.Breaks - (M.Who == EFreshBoss::Mouse ? 0.f : 1.f) ? (M.Who == EFreshBoss::Baggage ? 2 : M.Stage) : 3;
		// A cloud of feathers when she loses hers, and another one when she faints.
		if (M.Who == EFreshBoss::Hen && M.Count < 2 && F >= (M.Count ? 91.f : 58.f))
		{
			++M.Count;
			Round->FoamPuff(S->Pos + FVector(0, 0, M.Count > 1 ? 150 : 600), 3.f);
			for (int32 i = 0; i < 6; ++i)
			{
				const FVector2f At = S->Flat() + FVector2f(Dice.FRandRange(350.f, 900.f), 0).GetRotated(Dice.FRandRange(0.f, 360.f));
				Litter.Add({ "Brenda_Feather", FVector(At.X, At.Y, Crowd->Ground(At, S->Pos.Z + 200.f)), float(Dice.FRandRange(0.f, 360.f)), Now(), Now() + 10., 40.f, FLinearColor(.95f, .88f, .75f) });
			}
		}
		if (M.Who != EFreshBoss::Mouse || F < 64.f) continue;
		// She leaves like a balloon: loops across the sky, smaller and smaller. Then a small mouse in a big suit falls into the dust.
		const float K = FMath::Clamp((F - 64.f) / (Kind.Breaks - 64.f), 0.f, 1.f);
		if (K < 1.f)
		{
			const float Loop = K * K * 6.f * PI, Far = K * 9000.f;
			S->Pos = M.From - M.To * Far + FVector(-M.To.Y, M.To.X, 0) * FMath::Sin(Loop) * 1500.f * K + FVector(0, 0, 3500.f * FMath::Sin(K * PI) + 900.f * (1.f - FMath::Cos(Loop)) * K);
			S->Size = FMath::Lerp(1.f, 0.12f, K);
			S->Yaw += 540.f * Dt;
		}
		else
		{
			S->Size = 1.f;
			S->Pos = M.From - M.To * 500.f;
			S->Pos.Z = Crowd->Ground(S->Flat(), M.From.Z) + FMath::Max(900.f - FMath::Square(F - Kind.Breaks) * 1.2f, 0.f);
		}
	}
	FeelCar(Dt);
}

void FFreshBosses::FeelCar(float Dt)
{
	ABuggyPawn* C = Car();
	if (!C) return;
	if (!bCarFeels) Feels = FBossForces();
	// Nothing to say is said once, so a car on a map without these bosses is never touched.
	if (Feels.IsIdle() && !bFelt) return;
	C->SetBoss(Feels);
	bFelt = !Feels.IsIdle();
}

// ---------------------------------------------------------------- what the map does

FVector2f FFreshBosses::Pull()
{
#if WB_FRESH_MAPS
	if (const FMapTrick* Is = FMapTrick::Get()) return FVector2f(Is->Car.Pull.X, Is->Car.Pull.Y);
#endif
	return FVector2f::ZeroVector;
}

FVector2f FFreshBosses::Belt(const FVector2f& At) const
{
#if WB_FRESH_MAPS
	if (Round->MapName() == "Airport") if (FMapTrick* Is = FMapTrick::Get()) return Is->Slide(At, 1.f);
#endif
	return FVector2f::ZeroVector;
}

bool FFreshBosses::Weightless()
{
#if WB_FRESH_MAPS
	if (const FMapTrick* Is = FMapTrick::Get()) return Is->Car.bFloat;
#endif
	return false;
}

// ---------------------------------------------------------------- drawing

void FFreshBosses::Pose(FSurfer& S, float& A, float& B, float& Blend)
{
	if (!Knows(S) || !S.Kind) return;
	FMind* Is = Find(S);
	if (!Is) return;
	FMind& M = *Is;
	const FFreshKind& Kind = *KindFor(M.Who);
	const FString Size = M.Who != EFreshBoss::Baggage || M.Stage == 0 ? FString() : M.Stage == 1 ? FString(TEXT("Mid_")) : FString(TEXT("Small_"));
	const FName Walks = M.Who == EFreshBoss::Lobster ? FName("Roll") : M.Who == EFreshBoss::Clock ? FName("Tick") : M.Who == EFreshBoss::Mouse ? FName("Bounce_Walk") : M.Stage == 0 || M.Who == EFreshBoss::Hen ? FName("Walk") : M.Stage == 1 ? FName("Mid_Roll") : FName("Small_Run");
	FName Want;
	double Time = S.ClipTime;
	if (S.bDead)
	{
		Want = "Wipeout"; Time = S.MoodTime;
		if (M.Who == EFreshBoss::Mouse && Time * 30. >= Kind.Breaks) { Time -= Kind.Breaks / 30.f; Want = Time < 2. ? FName("Tiny_Land") : FName("Tiny_Loop"); }
		// He finally has a tank of his own, and stays in it for a moment.
		if (M.Who == EFreshBoss::Lobster && Time >= 6. && Dress->Move(S.Info->Name, "Bath_Loop")) { Time -= 6.f; Want = "Bath_Loop"; }
	}
	else if (!M.Clip.IsNone()) { Want = M.Clip; Time = M.ClipTime; }
	else switch (S.Clip)
	{
	case ESurferClip::Run: case ESurferClip::Idle: case ESurferClip::Cheer:
		Want = Walks;
		if (M.Who == EFreshBoss::Clock) Time = M.Step;
		if (M.Who == EFreshBoss::Baggage && M.Stage > 0) Time /= 1.6; // the crowd already plays them as fast as it can
		break;
	case ESurferClip::Attack: 
		Want = FName(*(Size + TEXT("Attack"))); Time = S.SwingTime;
		// All three suitcases hit at the same moment, so the quicker ones begin later.
		if (M.Who == EFreshBoss::Baggage && M.Stage > 0) Time = FMath::Max(Time - (M.Stage == 1 ? 8. : 22.) / 30., 0.);
		break;
	case ESurferClip::Dazed: case ESurferClip::Hit: Want = FName(*(Size + TEXT("Stunned"))); break;
	// The moves for the merged towers are the crowd's own. Only the suitcases inside the big one need theirs.
	case ESurferClip::Souvenir: if (M.Who == EFreshBoss::Baggage && M.Stage > 0) Want = M.Stage == 1 ? "Mid_Souvenir" : "Small_Stunned"; break;
	case ESurferClip::Wash: if (M.Who == EFreshBoss::Baggage && M.Stage > 0) Want = M.Stage == 1 ? "Mid_Wash" : "Small_Stunned"; break;
	case ESurferClip::Refuse: if (M.Who == EFreshBoss::Baggage && M.Stage > 0) Want = M.Stage == 1 ? "Mid_Refuse" : "Small_Stunned"; break;
	case ESurferClip::Wrestled: if (M.Who == EFreshBoss::Baggage && M.Stage > 0) Want = M.Stage == 1 ? "Mid_Wrestled" : "Small_Stunned"; break;
	default: break;
	}
	const FOwnMove* Own = Want.IsNone() ? nullptr : Dress->Move(S.Info->Name, Want);
	if (!Own) { M.Shown = NAME_None; M.Frame = B; return; }
	const double T = Now();
	if (M.Shown != Want) { M.FromFrame = M.Frame > 0.f ? M.Frame : B; M.Changed = T; M.Shown = Want; }
	if (T >= S.FrozenUntil || S.bDead) M.Frame = Own->Frame(Time);
	A = M.FromFrame; B = M.Frame;
	Blend = FMath::Clamp((float)(T - M.Changed) * 7.f, 0.f, 1.f);
}

namespace
{
	/** One place for every frame of a picture of movements, at a moment between two of them. */
	FTransform PlaceAt(const TArray<FTransform>& Places, float Frame)
	{
		const int32 F = FMath::Clamp(FMath::FloorToInt(Frame), 0, Places.Num() - 1);
		FTransform X;
		X.Blend(Places[F], Places[FMath::Min(F + 1, Places.Num() - 1)], FMath::Clamp(Frame - F, 0.f, 1.f));
		return X;
	}
}

bool FFreshBosses::IsInside(const FSurfer& S) const
{
	const FMind* M = S.Kind ? Minds.Find(S.Id) : nullptr;
	return M && M->Who == EFreshBoss::Baggage && M->Stage > 0;
}

bool FFreshBosses::Hat(const FSurfer& S, FTransform& Out) const
{
	const FMind* M = S.Kind ? Minds.Find(S.Id) : nullptr;
	if (!M || M->Shown.IsNone()) return false;
	// The small suitcase has no place of its own in the art. It gets a small hat right on top.
	if (M->Who == EFreshBoss::Baggage && M->Stage == 2) { Out = FTransform(FQuat::Identity, FVector(0, 0, 250), FVector(.5f)); return true; }
	const TArray<FTransform>& Hats = Crowd->Kind(S).Hats;
	if (Hats.IsEmpty()) return false;
	Out.Blend(PlaceAt(Hats, M->FromFrame), PlaceAt(Hats, M->Frame), FMath::Clamp((float)(Now() - M->Changed) * 7.f, 0.f, 1.f));
	return true;
}

bool FFreshBosses::Wears(const FSurfer& S, FName Thing, FTransform& Out) const
{
	const FMind* M = Minds.Find(S.Id);
	const bool bFoam = Thing == "Foam";
	if (!M || M->Stage != 1 || M->Shown != (bFoam ? FName("Mid_Wash") : FName("Mid_Souvenir"))) return false;
	const auto* Worn = Crowd->Kind(S).Worn.Find(bFoam ? FName("MidFoam") : FName("MidGlobe"));
	const FOwnMove* Move = Dress->Move(S.Info->Name, M->Shown);
	if (!Worn || Worn->At.IsEmpty() || !Move) return false;
	Out = PlaceAt(Worn->At, M->Frame - Move->Start);
	Out.SetScale3D(Out.GetScale3D() * FMath::Clamp((float)(Now() - M->Changed) * 7.f, .05f, 1.f)); // it grows, like on all the others
	Out = Out * FTransform(FQuat(FRotator(0, S.Yaw - 90.f, 0)), S.Pos, FVector(S.Size));
	return true;
}

void FFreshBosses::Show(FName Piece, const FVector& At, const FQuat& Turn, float Size, float Radius, const FLinearColor& Color, bool bFlat)
{
	if (bArt && Art.Has(Piece)) { Art.Put(Piece, FTransform(Turn, At, FVector(Size))); return; }
	AFxField* Fx = Round->Fx();
	if (bFlat) { Fx->Disc(At, Radius * Size, Color, 0.85f); return; }
	const FVector Up = Turn.RotateVector(FVector(0, 0, Radius * Size));
	Fx->Beam(At - Up, At + Up, Radius * Size * 1.4f, Color, 0.15f);
}

void FFreshBosses::DrawMark(const FSurfer& S, const FMind& M)
{
	if (!bWarnings || M.MarkShare <= 0.f) return;
	// A row of spots that fills up until it lands.
	const FVector2f F = Forward(S);
	AttackMarks::Along(M.MarkFrom, M.MarkTo, M.MarkHalf, [&](float At)
	{
		const FVector2f P = S.Flat() + F * At;
		Round->Fx()->WarningDisc(FVector(P.X, P.Y, AttackMarks::Surface(Crowd->Ground(P, S.Pos.Z + 200.f))), M.MarkHalf, WarnColor, 0.18f + 0.42f * M.MarkShare);
	});
}

void FFreshBosses::Draw()
{
	if (Minds.IsEmpty() && Puddles.IsEmpty() && Eggs.IsEmpty() && Litter.IsEmpty() && Hushed.IsEmpty() && Socks.IsEmpty() && Feathers.IsEmpty() && Staged.IsEmpty()) { if (bArt) { Art.Begin(); Art.End(); } return; }
	if (bArt) Art.Begin();
	for (const TPair<int32, FMind>& P : Minds) if (const FSurfer* S = ById(P.Key); S && !S->bDead) DrawMark(*S, P.Value);
	DrawFights();
	for (const TPair<FName, TArray<FTransform>>& P : Staged) for (const FTransform& T : P.Value) Show(P.Key, T.GetLocation(), T.GetRotation(), float(T.GetScale3D().X), 85.f, FLinearColor::White);
	if (bArt) Art.End();
}

// ---------------------------------------------------------------- the F1 menu

bool FFreshBosses::Ask(EFreshBoss Who, FName Move)
{
	FSurfer* S = Crowd ? Here(Who) : nullptr;
	if (!S) return false;
	Meet(*S).Asked = Move;
	return true;
}

bool FFreshBosses::WearDown(EFreshBoss Who, float Share)
{
	FSurfer* S = Crowd ? Here(Who) : nullptr;
	if (!S) return false;
	S->Health = FMath::Max(S->MaxHealth * Share, 1.f);
	return true;
}

FString FFreshBosses::Say(EFreshBoss Who) const
{
	const FSurfer* S = Crowd ? Here(Who) : nullptr;
	const FMind* M = S ? Minds.Find(S->Id) : nullptr;
	if (!M) return TEXT("not here");
	return FString::Printf(TEXT("%.0f%% health, %s"), S->Health / FMath::Max(S->MaxHealth, 1.f) * 100.f, M->Does.IsNone() ? TEXT("walks") : *M->Does.ToString());
}

// ---------------------------------------------------------------- saved moments

namespace
{
	double ReadNum(const FJsonObject& O, const TCHAR* Field, double Least, double Most, double Or = 0.0)
	{
		double V = 0.0;
		return O.TryGetNumberField(Field, V) && FMath::IsFinite(V) ? FMath::Clamp(V, Least, Most) : Or;
	}
	void WritePlace(FJsonObject& O, const FVector& P) { O.SetNumberField(TEXT("x"), FMath::RoundToDouble(P.X * 100.0) / 100.0); O.SetNumberField(TEXT("y"), FMath::RoundToDouble(P.Y * 100.0) / 100.0); O.SetNumberField(TEXT("z"), FMath::RoundToDouble(P.Z * 100.0) / 100.0); }
	FVector ReadPlace(const FJsonObject& O) { constexpr double Far = 1000000.0; return FVector(ReadNum(O, TEXT("x"), -Far, Far), ReadNum(O, TEXT("y"), -Far, Far), ReadNum(O, TEXT("z"), -Far, Far)); }
}

void FFreshBosses::KeepMove(FMapKeep& K, FMind& M)
{
	K(TEXT("does"), M.Does); K(TEXT("time"), M.Time, 0.f, 3600.f); K(TEXT("was"), M.Was, 0.f, 3600.f);
	K(TEXT("count"), M.Count, 0, 10000); K(TEXT("arrived"), M.bArrived); K(TEXT("down"), M.bDown);
	K(TEXT("taken"), M.Taken, 0.f, 100.f); K(TEXT("aim"), M.Aim);
	K(TEXT("markFrom"), M.MarkFrom); K(TEXT("markTo"), M.MarkTo);
	K(TEXT("markHalf"), M.MarkHalf); K(TEXT("markShare"), M.MarkShare);
	K(TEXT("clip"), M.Clip); K(TEXT("rate"), M.Rate, 0.f, 100.f); K(TEXT("clipTime"), M.ClipTime, 0.f);
	switch (M.Who)
	{
	case EFreshBoss::Lobster:
		K(TEXT("rolls"), M.Rolls); K(TEXT("leant"), M.Leant); K(TEXT("gives"), M.Gives); K(TEXT("rollWay"), M.RollWay);
		break;
	case EFreshBoss::Hen:
		K(TEXT("lineA"), M.LineA); K(TEXT("lineB"), M.LineB); K(TEXT("around"), M.Around);
		K(TEXT("carAngle"), M.CarAngle); K(TEXT("hasCarAngle"), M.bHasCarAngle);
		break;
	case EFreshBoss::Baggage:
		K(TEXT("backFor"), M.BackFor);
		break;
	case EFreshBoss::Clock:
		K(TEXT("step"), M.Step); K(TEXT("snow"), M.Snow);
		break;
	case EFreshBoss::Mouse:
		K(TEXT("turned"), M.Turned); K(TEXT("broken"), M.Broken, 0.f, 1e30f);
		K(TEXT("landing"), M.Landing); K(TEXT("flung"), M.Flung);
		K(TEXT("from"), M.From); K(TEXT("to"), M.To);
		break;
	default: break;
	}
}

void FFreshBosses::SaveBoss(const FSurfer& S, FJsonObject& Into) const
{
	const FMind* M = Minds.Find(S.Id);
	if (!M) return;
	Into.SetNumberField(TEXT("stage"), M->Stage);
	const auto Move = MakeShared<FJsonObject>();
	FMapKeep Write(Move, false);
	FMind Copy = *M;
	KeepMove(Write, Copy);
	Move->SetBoolField(TEXT("active"), S.Boss.Act == Busy);
	const auto Wait = MakeShared<FJsonObject>();
	for (const auto& Pair : M->Rest) Wait->SetNumberField(Pair.Key.ToString(), Pair.Value);
	Move->SetObjectField(TEXT("rest"), Wait);
	Into.SetObjectField(TEXT("move"), Move);
	if (M->Who == EFreshBoss::Hen) Into.SetNumberField(TEXT("liftedIn"), M->LiftedIn);
	if (M->Who == EFreshBoss::Clock)
	{
		Into.SetNumberField(TEXT("hand"), M->Hand);
		Into.SetNumberField(TEXT("strikes"), M->Strikes);
		Into.SetNumberField(TEXT("punches"), M->Punches);
	}
	if (M->Who == EFreshBoss::Mouse)
	{
		TArray<TSharedPtr<FJsonValue>> Bits;
		for (const bool bOn : M->Ring) Bits.Add(MakeShared<FJsonValueBoolean>(bOn));
		Into.SetArrayField(TEXT("ring"), Bits);
		if (M->bRefills) Into.SetBoolField(TEXT("refills"), true);
	}
}

void FFreshBosses::LoadBoss(FSurfer& S, const FJsonObject* From)
{
	FMind& M = Meet(S);
	M.bArrived = true;
	const TSharedPtr<FJsonObject>* Move = nullptr;
	if (From && From->TryGetObjectField(TEXT("move"), Move) && *Move)
	{
		FMapKeep Read(Move->ToSharedRef(), true);
		KeepMove(Read, M);
		bool bActive = false;
		Read(TEXT("active"), bActive);
		if (!M.bArrived) S.Boss.Act = EBossAct::Arrive;
		else if (bActive && !M.Does.IsNone()) S.Boss.Act = Busy;
		const TSharedPtr<FJsonObject>* Wait = nullptr;
		if ((*Move)->TryGetObjectField(TEXT("rest"), Wait) && *Wait) for (const auto& Pair : (*Wait)->Values)
		{
			const FString Key(Pair.Key);
			if (M.Rest.Num() >= 64) break;
			if (Key.Len() && Key.Len() <= 64) M.Rest.Add(FName(*Key), float(ReadNum(**Wait, *Key, -1e6, 1e6)));
		}
	}
	const float Share = S.Health / FMath::Max(S.MaxHealth, 1.f);
	const int32 Guess = M.Who == EFreshBoss::Baggage
		? (Share <= Num(M.Who, TEXT("MiddleUntil"), .18f) + .002f ? 2 : Share <= Num(M.Who, TEXT("BigUntil"), .5f) + .002f ? 1 : 0)
		: (Share > 0.66f ? 0 : Share > 0.33f ? 1 : 2);
	M.Stage = From && From->HasField(TEXT("stage")) ? FMath::RoundToInt32(ReadNum(*From, TEXT("stage"), 0.0, 2.0, Guess)) : Guess;
	S.Model = M.Stage;
	if (M.Who == EFreshBoss::Hen && From) M.LiftedIn = FMath::RoundToInt32(ReadNum(*From, TEXT("liftedIn"), -1.0, 100000.0, -1.0));
	if (M.Who == EFreshBoss::Clock && From)
	{
		M.Hand = (float)ReadNum(*From, TEXT("hand"), 0.0, 1.0);
		M.Strikes = FMath::RoundToInt32(ReadNum(*From, TEXT("strikes"), 0.0, 10000.0));
		M.Punches = FMath::RoundToInt32(ReadNum(*From, TEXT("punches"), 1.0, 3.0, 1.0));
	}
	if (M.Who == EFreshBoss::Mouse)
	{
		const TArray<TSharedPtr<FJsonValue>>* Bits = nullptr;
		if (From && From->TryGetArrayField(TEXT("ring"), Bits) && !Bits->IsEmpty())
		{
			M.Ring.Reset();
			for (int32 i = 0; i < Bits->Num() && i < 32; ++i)
			{
				bool bOn = false;
				M.Ring.Add((*Bits)[i] && (*Bits)[i]->TryGetBool(bOn) && bOn);
			}
		}
		else FillRing(M);
		bool bRefill = false;
		if (From && From->TryGetBoolField(TEXT("refills"), bRefill)) M.bRefills = bRefill;
	}
}

// The king's wave and the passengers of a van or a carrier can outlive their sender.
void FFreshBosses::KeepIncoming(FMapKeep& K) const
{
	const int32 Last = Round->Map().Roads.Num() - 1;
	if (Last < 0) return;
	K.List(TEXT("waves"), Crowd->Waves, [Last](FMapKeep& One, TSharedPtr<FBossWave>& Ptr)
	{
		if (One.Reads()) Ptr = MakeShared<FBossWave>();
		FBossWave& W = *Ptr;
		One(TEXT("boss"), W.Boss); One(TEXT("damage"), W.CarDamage, 0.f);
		One(TEXT("speed"), W.Speed, .01f, 1000.f); One(TEXT("reach"), W.Reach, 0.f, 10000.f);
		One(TEXT("width"), W.Width, 0.f, 1000.f); One(TEXT("road"), W.Road, INDEX_NONE, Last);
		One(TEXT("along"), W.Along, 0.f, 10000.f); One(TEXT("at"), W.At); One(TEXT("way"), W.Way);
		One(TEXT("pos"), W.Pos); One(TEXT("yaw"), W.Yaw); One(TEXT("gone"), W.Gone);
		One(TEXT("time"), W.Time); One(TEXT("out"), W.Out); One(TEXT("hit"), W.bHitCar);
	}, 64);
	const double T = Now();
	K.List(TEXT("births"), Crowd->Births, [T, Last](FMapKeep& One, ACrowd::FBirth& B)
	{
		if (One.Reads()) B = { NAME_None, 0, 0.f, 1.f, 1.f, FVector::ZeroVector, T };
		One(TEXT("enemy"), B.Enemy); One(TEXT("road"), B.Road, 0, Last);
		One(TEXT("along"), B.Along, 0.f, 10000.f); One(TEXT("health"), B.Health, .001f, 1e9f);
		One(TEXT("hits"), B.Hits, 0.f, 1e6f); One(TEXT("at"), B.At); One(TEXT("speed"), B.Speed);
		double In = B.When - T;
		One(TEXT("in"), In, -1., 600.);
		if (One.Reads()) B.When = T + In;
	}, 1600);
	if (K.Reads())
	{
		const auto& Enemies = FGameData::Get().Table("enemies");
		Crowd->Births.RemoveAll([&](const ACrowd::FBirth& B) { return !Enemies.Find(B.Enemy); });
		for (auto& B : Crowd->Births) B.Along = FMath::Min(B.Along, Round->Map().Roads[B.Road].Length());
	}
}

void FFreshBosses::SaveField(FJsonObject& Into) const
{
	Into.SetNumberField(TEXT("dice"), Dice.GetCurrentSeed());
	if (Crowd->Waves.Num() || Crowd->Births.Num())
	{
		const auto Incoming = MakeShared<FJsonObject>();
		FMapKeep Write(Incoming, false);
		KeepIncoming(Write);
		Into.SetObjectField(TEXT("incoming"), Incoming);
	}
	const double T = Now();
	TArray<TSharedPtr<FJsonValue>> List;
	for (const FPuddle& P : Puddles)
	{
		if (P.Until <= T) continue;
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		WritePlace(*One, P.At);
		One->SetNumberField(TEXT("radius"), FMath::RoundToDouble(P.Radius * 100.0) / 100.0);
		One->SetNumberField(TEXT("left"), FMath::RoundToDouble((P.Until - T) * 100.0) / 100.0);
		List.Add(MakeShared<FJsonValueObject>(One));
	}
	if (!List.IsEmpty()) Into.SetArrayField(TEXT("puddles"), List);

	List.Reset();
	for (const FEgg& E : Eggs)
	{
		if (E.Hatches <= T) continue;
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		WritePlace(*One, E.At);
		One->SetNumberField(TEXT("road"), E.Road);
		One->SetNumberField(TEXT("along"), FMath::RoundToDouble(E.Along * 100.0) / 100.0);
		One->SetNumberField(TEXT("health"), FMath::RoundToDouble(E.Health * 100.0) / 100.0);
		One->SetNumberField(TEXT("hits"), FMath::RoundToDouble(E.Hits * 100.0) / 100.0);
		One->SetNumberField(TEXT("left"), E.Hatches - T);
		One->SetNumberField(TEXT("vx"), E.Vel.X); One->SetNumberField(TEXT("vy"), E.Vel.Y); One->SetNumberField(TEXT("vz"), E.Vel.Z);
		One->SetNumberField(TEXT("turned"), E.Turned);
		List.Add(MakeShared<FJsonValueObject>(One));
	}
	if (!List.IsEmpty()) Into.SetArrayField(TEXT("eggs"), List);

	List.Reset();
	for (const FQuiet& Q : Hushed)
	{
		const ATowerActor* W = Q.Who.Get();
		if (!W || W->IsKnockedOut() || Q.Until <= T) continue;
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		One->SetNumberField(TEXT("tower"), W->Index);
		if (W->Site && !W->Site->bAdded) One->SetNumberField(TEXT("square"), W->Site->Id);
		WritePlace(*One, W->GetActorLocation());
		One->SetBoolField(TEXT("case"), Q.bCase);
		One->SetNumberField(TEXT("age"), T - Q.Since);
		const auto Start = MakeShared<FJsonObject>();
		WritePlace(*Start, Q.From);
		One->SetObjectField(TEXT("from"), Start);
		One->SetNumberField(TEXT("left"), FMath::RoundToDouble((Q.Until - T) * 100.0) / 100.0);
		List.Add(MakeShared<FJsonValueObject>(One));
	}
	if (!List.IsEmpty()) Into.SetArrayField(TEXT("hushed"), List);

	List.Reset();
	for (const FLitter& L : Litter)
	{
		if (L.Until <= T || (L.Piece != "Baggage_Shell_Big" && L.Piece != "Baggage_Shell_Middle")) continue;
		const TSharedRef<FJsonObject> One = MakeShared<FJsonObject>();
		One->SetBoolField(TEXT("big"), L.Piece == "Baggage_Shell_Big");
		WritePlace(*One, L.At);
		One->SetNumberField(TEXT("yaw"), FMath::RoundToDouble(L.Yaw * 100.0) / 100.0);
		One->SetNumberField(TEXT("left"), FMath::RoundToDouble((L.Until - T) * 100.0) / 100.0);
		List.Add(MakeShared<FJsonValueObject>(One));
	}
	if (!List.IsEmpty()) Into.SetArrayField(TEXT("shells"), List);
}

void FFreshBosses::LoadField(const FJsonObject& From)
{
	const TSharedPtr<FJsonObject>* Incoming = nullptr;
	if (From.TryGetObjectField(TEXT("incoming"), Incoming) && *Incoming)
	{
		FMapKeep Read(Incoming->ToSharedRef(), true);
		KeepIncoming(Read);
	}
	if (From.HasField(TEXT("dice"))) Dice.Initialize(int32(FMath::RoundToInt64(ReadNum(From, TEXT("dice"), MIN_int32, MAX_int32, Dice.GetCurrentSeed()))));
	const double T = Now();
	const TArray<TSharedPtr<FJsonValue>>* List = nullptr;
	const TSharedPtr<FJsonObject>* One = nullptr;
	if (From.TryGetArrayField(TEXT("puddles"), List))
		for (const TSharedPtr<FJsonValue>& V : *List)
			if (V && V->TryGetObject(One) && *One)
				Puddles.Add({ ReadPlace(**One), T, T + ReadNum(**One, TEXT("left"), 0.1, 600.0, 5.0), (float)ReadNum(**One, TEXT("radius"), 50.0, 5000.0, 500.0) });

	if (From.TryGetArrayField(TEXT("eggs"), List))
		for (const TSharedPtr<FJsonValue>& V : *List)
			if (V && V->TryGetObject(One) && *One)
			{
				const int32 Road = FMath::RoundToInt32(ReadNum(**One, TEXT("road"), 0.0, FMath::Max(Round->Map().Roads.Num() - 1, 0)));
				const FVector Vel(ReadNum(**One, TEXT("vx"), -1e5, 1e5), ReadNum(**One, TEXT("vy"), -1e5, 1e5), ReadNum(**One, TEXT("vz"), -1e5, 1e5));
				Eggs.Add({ ReadPlace(**One), Vel, T + ReadNum(**One, TEXT("left"), 0., 600.0, 5.0), Road, (float)ReadNum(**One, TEXT("along"), 0.0, 10000.0), (float)ReadNum(**One, TEXT("health"), 0.01, 1000.0, 1.0), (float)ReadNum(**One, TEXT("hits"), 0.0, 1000.0, 1.0), (float)ReadNum(**One, TEXT("turned"), -1e7, 1e7) });
			}

	if (From.TryGetArrayField(TEXT("hushed"), List))
		for (const TSharedPtr<FJsonValue>& V : *List)
			if (V && V->TryGetObject(One) && *One)
			{
				ATowerActor* W = nullptr;
				double Sq = -1.0;
				if ((*One)->TryGetNumberField(TEXT("square"), Sq))
				{
					const int32 Id = FMath::RoundToInt32(Sq);
					for (ATowerActor* Cand : Round->AllTowers())
						if (Cand && Cand->Site && !Cand->Site->bAdded && Cand->Site->Id == Id) { W = Cand; break; }
				}
				if (!W && (*One)->HasField(TEXT("x")) && (*One)->HasField(TEXT("y")))
				{
					const FVector At = ReadPlace(**One);
					double Best = 100.0;
					for (ATowerActor* Cand : Round->AllTowers())
						if (Cand)
							if (const double D = FVector::Dist2D(Cand->GetActorLocation(), At); D < Best) { Best = D; W = Cand; }
				}
				if (!W) W = Round->Tower(FMath::RoundToInt32(ReadNum(**One, TEXT("tower"), 0.0, 10000.0, -1.0)));
				if (W && !W->IsKnockedOut())
				{
					bool bCase = false;
					(*One)->TryGetBoolField(TEXT("case"), bCase);
					// A case takes .9 s to reach a tower. Only older moments assume it already arrived.
					const TSharedPtr<FJsonObject>* Start = nullptr;
					const FVector Origin = (*One)->TryGetObjectField(TEXT("from"), Start) && *Start ? ReadPlace(**Start) : W->GetActorLocation();
					Hushed.Add({ W, T - ReadNum(**One, TEXT("age"), 0., 600., 1.), T + ReadNum(**One, TEXT("left"), 0., 600.0, 5.0), bCase, Origin });
				}
			}

	if (From.TryGetArrayField(TEXT("shells"), List))
		for (const TSharedPtr<FJsonValue>& V : *List)
			if (V && V->TryGetObject(One) && *One)
			{
				bool bBig = true;
				(*One)->TryGetBoolField(TEXT("big"), bBig);
				PlaceRamp(bBig, ReadPlace(**One), (float)ReadNum(**One, TEXT("yaw"), -360.0, 360.0), T + ReadNum(**One, TEXT("left"), 0.1, 600.0, 30.0));
			}
}
#endif
