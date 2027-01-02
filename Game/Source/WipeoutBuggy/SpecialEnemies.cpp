// The ten enemies with a job of their own: their numbers, what all of them share, and how they are drawn. The jobs are in SpecialJobs.cpp and SpecialStunts.cpp.
#include "SpecialEnemies.h"
#include "Arsenal.h"
#include "AttackMarks.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "EnemyDress.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "Misc/PackageName.h"
#include "RoundArt.h"
#include "RoundGame.h"
#include "RoundPreload.h"
#include "TowerActor.h"

#ifdef WITH_SPECIAL_ENEMIES // from Crowd.h, once docs/newest-enemies/hooks.patch is in
namespace
{
	/** The names in the column Kind, in the order of ESpecialJob. */
	const FName JobNames[] = { NAME_None, "Thief", "Thrower", "Helper", "Sneak", "Hitcher", "Builder", "Balloon", "Singer", "Twin", "Roller" };
	/** Meshes on the bones of whoever carries them, called Enemy_Thing in the game. Goods is everything on the bone "board" that isn't part of the body. Chest: the same, fixed to their back for the crowd's own movements. */
	const TCHAR* ThingNames[] = { TEXT("Goods"), TEXT("Sack1"), TEXT("Sack2"), TEXT("Sack3"), TEXT("Sack4"), TEXT("Melon"), TEXT("Stuff"), TEXT("HoldsWings"), TEXT("HoldsPot"), TEXT("Wears"),
		TEXT("Balloon1"), TEXT("Balloon2"), TEXT("Balloon3"), TEXT("Balloon4"), TEXT("Balloon5"), TEXT("Balloon6"), TEXT("Balloon7"), TEXT("Balloon8"),
		TEXT("GoodsChest"), TEXT("StuffChest"), TEXT("Wink"),
		TEXT("SackBurst"), TEXT("SpoonNeck"), TEXT("SpoonHand"), TEXT("Lamp"), TEXT("Spiral"), TEXT("Hat"), TEXT("HatLoose"), TEXT("Sign") };
	/** What the looks for the three kinds of map end with, in the order of an enemy's looks. */
	const TCHAR* MapNames[] = { TEXT(""), TEXT("_Desert"), TEXT("_Dam") };
	const FName RightHalf("Right");       // the twins: where the right one's movements begin
	constexpr double SackBursts = 17. / 30., FindsSpoon = 56. / 30.; // frames 18 and 57 of the beachcomber's end
	constexpr double WobbleSpins = 39. / 30., ThrownSpins = 24. / 30.; // the tire roller gets spiral eyes on frame 40 of Tire_Wobble and on frame 25 of his end
	constexpr double BagTips = 24. / 30.; // frame 25 of the worried mum's end: the bag is over her

	const FLinearColor Yellow(1.f, .78f, .08f), White(.95f, .96f, .92f), Blue(.05f, .22f, .75f), Green(.05f, .36f, .06f), Wicker(.42f, .24f, .08f), Turquoise(.02f, .6f, .58f), Pink(.95f, .16f, .42f), Black(.02f, .02f, .025f), Sand(.8f, .58f, .3f), Moon(1.f, .9f, .45f);
}

// ---------------------------------------------------------------- numbers

const TMap<FName, float>& FSpecialEnemies::Table(bool bAgain)
{
	const auto Read = [] { TMap<FName, float> Out; for (const FDataRow& R : FGameData::Get().Table("enemy_moves").Rows) Out.Add(R.Name("Stat") == "InWaves" ? FName(*(TEXT("InWaves_") + R.Text("Enemy"))) : R.Name("Stat"), R.Num("Value")); return Out; };
	static TMap<FName, float> Values = Read(); // the F1 menu asks before the first round
	if (bAgain) Values = Read();
	return Values;
}

float FSpecialEnemies::Num(FName Stat)
{
	if (const float* V = Mine.Find(Stat)) return *V;
	const float* V = Table().Find(Stat);
	return V ? *V : 0.f;
}

float FSpecialEnemies::Usual(FName Stat, float Or)
{
	const float* V = Table().Find(Stat);
	return V ? *V : Or;
}

void FSpecialEnemies::SetNum(FName Stat, float Value)
{
	// The number from the table isn't kept, so later changes there still count.
	const float* InTable = Table().Find(Stat);
	if (InTable && FMath::IsNearlyEqual(*InTable, Value, 1e-4f)) Mine.Remove(Stat); else Mine.Add(Stat, Value);
}

ESpecialJob FSpecialEnemies::JobOf(FName Enemy)
{
	if (!HasNumbers()) return ESpecialJob::None;
	const FDataRow* R = FGameData::Get().Table("enemies").Find(Enemy);
	if (!R) return ESpecialJob::None;
	const FName Kind = R->Name("Kind");
	for (int32 i = 1; i < UE_ARRAY_COUNT(JobNames); ++i) if (JobNames[i] == Kind) return (ESpecialJob)i;
	return ESpecialJob::None;
}

TArray<FName> FSpecialEnemies::Known()
{
	TArray<FName> Out;
	for (const FDataRow& R : FGameData::Get().Table("enemies").Rows) if (JobOf(FName(*R.Cells[0])) != ESpecialJob::None) Out.Add(FName(*R.Cells[0]));
	return Out;
}

bool FSpecialEnemies::HasModel(FName Enemy) const { return Crowd && Crowd->HasModel(Enemy); }

bool FSpecialEnemies::Comes(FName Enemy)
{
	const FName Stat = WaveStat(Enemy);
	const float* V = Mine.Find(Stat);
	return (V ? *V : Usual(Stat, 1.f)) > 0.f;
}

TArray<FWaveGroup> FSpecialEnemies::InWave(const TArray<FWaveGroup>& Planned) const
{
	TArray<FWaveGroup> Out;
	for (FWaveGroup G : Planned)
	{
		const bool bJob = JobOf(G.Enemy) != ESpecialJob::None, bTough = G.Enemy == "SurferNoodles" || G.Enemy == "SurferKitchen";
		const bool bNewer = bJob || bTough || G.Enemy == "RubberSurfer" || G.Enemy == "SurferLeader" || G.Enemy == "ChainSurfer";
		if (bNewer && (!bInWaves || !Comes(G.Enemy) || (bJob && !bWithoutModel && !HasModel(G.Enemy))))
		{
			// The tough ones are part of the crowd itself, so without their gear they come as normal surfers. The others stay at home.
			if (!bTough) continue;
			G.Enemy = "Surfer";
		}
		else if (bJob) G.Count = FMath::RoundToInt(G.Count * HowMany);
		if (G.Count > 0) Out.Add(G);
	}
	return Out;
}

// ---------------------------------------------------------------- coming and going

FSpecialEnemies::~FSpecialEnemies() { Detach(); }

void FSpecialEnemies::Detach()
{
	if (Current == this) Current = nullptr;
	Crowd = nullptr; Round = nullptr; Dress = nullptr;
}

void FSpecialEnemies::Setup(ACrowd& InCrowd, ARoundGame& InRound, FEnemyDress& InDress, TArray<TObjectPtr<UInstancedStaticMeshComponent>>& Keep)
{
	Crowd = &InCrowd; Round = &InRound; Dress = &InDress;
	Current = this;
	Table(true);
	Pieces.Reset();
	CarryCache.Reset();
	for (const FName Enemy : Known())
	{
		if (!HasModel(Enemy)) continue;
		for (const TCHAR* Thing : ThingNames) for (const TCHAR* On : MapNames)
		{
			const FString Name = Enemy.ToString() + TEXT("_") + Thing + On;
			if (RoundPreload::How == RoundPreload::EHow::Round && FRoundArt::IsNeverHere(Name, Round->MapName(), [](const FString& N) { return RoundPreload::IsIn(TEXT("Crowd"), N + TEXT("_0")); })) continue;
			FPiece P;
			for (int32 L = 0; L < 4; ++L)
			{
				const FString Path = FString::Printf(TEXT("/Game/Art/Crowd/%s_%d"), *Name, L);
				// Most enemies have only a few of these, so ask before loading.
				if (!RoundPreload::IsIn(TEXT("Crowd"), FString::Printf(TEXT("%s_%d"), *Name, L))) { if (L == 0) break; continue; } // the others only follow the closest one
				UStaticMesh* M = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("%s.%s_%d"), *Path, *Name, L)).TryLoad());
				if (!M) continue;
				UInstancedStaticMeshComponent* C = FInstancePool::Make(Crowd, M, 9, L < 3);
				C->SetWorldPositionOffsetDisableDistance(0);
				C->BoundsScale = 2.5f; // the same settings as the surfers'
				Keep.Add(C);
				P.Pools[L].Mesh = C;
			}
			if (P.Pools[0].Mesh) Pieces.Add(FName(*Name), P);
		}
	}
	if (HasNumbers()) Props.Setup(Crowd);
}

void FSpecialEnemies::Clear()
{
	if (!Crowd) return;
	Table(true);
	Jobs.Reset(); Melons.Reset(); Castles.Reset(); TripCastles.Reset(); Naps.Reset(); Shows.Reset(); Alone.Reset();
	CarInAir = CarDrifts = 0.f;
	NextSweep = 0;
	SeatsOf = NAME_None; // the car may be another one now
}

void FSpecialEnemies::Spawned(FSurfer& S)
{
	const ESpecialJob Is = JobOf(S.Info->Name);
	if (Is == ESpecialJob::None) return;
	FJob& J = Jobs.Add(S.Id);
	J.Is = Is;
	J.Size = S.Size;
	J.Force = S.Hits;
	// They don't all start their job at the same moment.
	J.Next = Crowd->Clock() + S.Look * 1.5;
	if (S.Kind)
	{
		// Their looks are for the coast, the desert and the dam, not for telling them apart.
		const FName Map = Round->MapName();
		S.Model = Map == "Redwater" ? 1 : Map == "Dam" ? 2 : 0;
		// As big as the art asks for. The mum has a number of her own.
		if (Is != ESpecialJob::Singer && Is != ESpecialJob::Builder && Is != ESpecialJob::Twin && Is != ESpecialJob::Roller) S.Size *= 1.1f;
	}
	J.Walks = S.Size;
	if (Is == ESpecialJob::Twin && !bPairing) Alone.Add(S.Id);
}

// ---------------------------------------------------------------- what the jobs share

FSpecialEnemies::FJob* FSpecialEnemies::Find(const FSurfer& S) { return Jobs.IsEmpty() ? nullptr : Jobs.Find(S.Id); }
const FSpecialEnemies::FJob* FSpecialEnemies::Find(const FSurfer& S) const { return Jobs.IsEmpty() ? nullptr : Jobs.Find(S.Id); }

FSurfer* FSpecialEnemies::ById(int32 Id) const { return Crowd->Find(Id, true); }

FSurfer* FSpecialEnemies::Closest(TFunctionRef<bool(const FSurfer&, const FJob&)> Which) const
{
	const ABuggyPawn* Car = Round->Car();
	FSurfer* Best = nullptr;
	double Least = 1e18;
	if (Car) for (FSurfer& S : Crowd->Surfers)
	{
		const FJob* J = S.bDead ? nullptr : Find(S);
		if (!J || !Which(S, *J)) continue;
		const double D = FVector::DistSquared(S.Pos, Car->GetActorLocation());
		if (D < Least) { Least = D; Best = &S; }
	}
	return Best;
}

bool FSpecialEnemies::IsFree(const FSurfer& S) const
{
	return !S.bDead && ACrowd::IsWalking(S) && !Crowd->IsTricked(S) && Crowd->Clock() >= S.AngryUntil;
}

bool FSpecialEnemies::IsLoose(const FSurfer& S)
{
	return S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Slide || S.Mood == ESurferMood::Ride || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::GetUp;
}

bool FSpecialEnemies::IsRobbed(const FJob& J) const { return Crowd->Clock() < J.RobbedUntil; }

bool FSpecialEnemies::CarBeside(const FSurfer& S) const
{
	const ABuggyPawn* Car = Round->Car();
	if (!ACrowd::bAllHitCar || !Car || S.Info->CarDamage <= 0.f) return false;
	if (S.bSwinging) return true;
	return Crowd->Clock() >= S.NextAttack && FMath::Abs(Car->GetActorLocation().Z - S.Pos.Z) < 260. && Car->GetState().GroundedWheels > 0 && Round->GapToCar(S.Pos) < S.Info->AttackRange * 100.f - 20.f;
}

void FSpecialEnemies::Show(FJob& J, FName Clip) { J.Shown = Clip; J.ShownAt = Crowd->Clock(); }

void FSpecialEnemies::Enter(FJob& J, int32 Phase, FName Clip)
{
	J.Phase = Phase;
	J.Since = Crowd->Clock();
	J.bDone = false;
	Show(J, Clip);
}

float FSpecialEnemies::Seconds(const FSurfer& S, FName Clip, float Or) const
{
	const FOwnMove* M = S.Kind ? Dress->Move(S.Info->Name, Clip) : nullptr;
	return M ? M->Seconds() : Or;
}

void FSpecialEnemies::Play(FSurfer& S, ESurferClip Clip, float Rate) const
{
	S.ClipRate = Rate;
	if (S.Clip == Clip) return;
	S.LastClip = S.Clip; S.LastClipTime = S.ClipTime; S.ClipBlend = 0.f;
	S.Clip = Clip; S.ClipTime = S.Look * 1.7f;
}

bool FSpecialEnemies::Step(FSurfer& S, const FVector2f& Speed, float Dt) const
{
	S.Pos.X += Speed.X * Dt; S.Pos.Y += Speed.Y * Dt;
	const float Floor = Crowd->Ground(S.Flat(), S.Pos.Z);
	if (S.Pos.Z - Floor > 130.f) { Crowd->KnockDown(S, FVector(Speed.X, Speed.Y, 60.f)); return false; }
	S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Floor + S.Lift, Dt, 16.f);
	return true;
}

void FSpecialEnemies::Look(FSurfer& S, const FVector2f& To, float Dt, float Rate)
{
	if (To.IsNearlyZero()) return;
	S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X))) * FMath::Min(Rate * Dt, 1.f);
}

bool FSpecialEnemies::Wait(FSurfer& S, const FVector2f& To, const FVector2f& Away, float Dt) const
{
	Look(S, To, Dt);
	Play(S, ESurferClip::Idle);
	Step(S, Away * 0.5f, Dt);
	return true;
}

void FSpecialEnemies::LandOn(FSurfer& S, FJob& J, float Reach, int32 Most, float Share, bool bKnocks)
{
	J.bLandsOn = false;
	const int32 Me = S.Id;
	const FVector2f At = S.Flat();
	const FDamageFrom By{ J.ByTower, J.ByWeapon };
	Round->FoamPuff(S.Pos, 1.3f);
	for (FSurfer* O : Crowd->Gather(At, Reach))
	{
		if (Most <= 0) break;
		if (O->Id == Me || O->bDead || O->Info->bBoss || Crowd->InAir(*O)) continue;
		--Most;
		Crowd->Hurt(*O, O->MaxHealth * Share, By);
		const FVector2f Out = (O->Flat() - At).GetSafeNormal() * 320.f;
		if (bKnocks && !O->bDead) Crowd->KnockDown(*O, FVector(Out.X, Out.Y, 320.f));
	}
}

// ---------------------------------------------------------------- once a step

void FSpecialEnemies::Advance(float Dt)
{
	if (!Crowd || !HasNumbers()) return;
	const double Now = Crowd->Clock();
	PairUp();
	if (!Jobs.IsEmpty()) for (FSurfer& S : Crowd->Surfers)
	{
		FJob* J = S.bDead ? nullptr : Find(S);
		if (!J) continue;
		const bool bLoose = IsLoose(S), bStopped = Now < S.StopUntil;
		if ((bLoose && !J->bLoose) || (bStopped && !J->bStopped)) Disturb(S, *J, bLoose && !J->bLoose);
		J->bLoose = bLoose; J->bStopped = bStopped;
		if (J->Is == ESpecialJob::Helper && S.Kind) S.Size = J->Size * Num("MumSize");
		// Whoever stood still for the job walks a little faster until they are back with the others.
		if (J->Behind > 0.f && !J->Phase) J->Behind = FMath::Max(J->Behind - Dt * 0.4f, 0.f);
	}
	FlyMelons(Dt);
	RunCastles();
	RunNaps();
	Shows.RemoveAll([Now](const FShow& X) { return Now > X.Since + X.Seconds; });
	if (Now < NextSweep) return;
	NextSweep = Now + 0.25;
	TakeOffWashed();
	if (Jobs.IsEmpty()) return;
	for (auto It = Jobs.CreateIterator(); It; ++It) if (!Crowd->Find(It->Key, true)) It.RemoveCurrent();
}

void FSpecialEnemies::After(float Dt)
{
	if (!Crowd || Jobs.IsEmpty()) return;
	RunTwins();
	RunRiders(Dt);
	for (FSurfer& S : Crowd->Surfers)
	{
		FJob* J = Find(S);
		if (J && J->Is == ESpecialJob::Hitcher && !J->bTent) PutUpTent(S, *J);
		if (J && J->Is == ESpecialJob::Balloon && !J->Shown.IsNone() && Crowd->Clock() > J->ShownAt + Seconds(S, J->Shown, 0.f)) Show(*J, NAME_None);
		if (J && J->Is == ESpecialJob::Roller && !J->bNoTire && !S.bDead) TurnTire(S, *J);
		if (!J || !J->bLandsOn) continue;
		// Whoever flies has landed when their crash starts. The others when they stop falling, or when the ground has them.
		const bool bDown = J->Is == ESpecialJob::Balloon ? S.bDead && S.Clip == ESurferClip::WipeoutA : S.Mood != ESurferMood::Fly || (S.bDead && S.Pos.Z <= Crowd->Ground(S.Flat(), S.Pos.Z) + 5.f);
		if (!bDown) continue;
		if (J->Is == ESpecialJob::Balloon) LandOn(S, *J, Num("FallReach") * 100.f, 1000, Num("FallHealth"), false);
		else LandOn(S, *J, Num("LandOnReach") * 100.f, FMath::RoundToInt(Num("LandOnMost")), Num("LandOnHealth"), true);
	}
}

void FSpecialEnemies::Disturb(FSurfer& S, FJob& J, bool bLoose)
{
	const double Now = Crowd->Clock();
	switch (J.Is)
	{
	case ESpecialJob::Thief:
		// A full sack stays full.
		if (J.Phase == 1) Enter(J, 2);
		else if (!J.Phase) Show(J, NAME_None);
		break;
	case ESpecialJob::Sneak:
		if (bLoose && J.bHolds) DropBoard(S, J, true);
		else if (bLoose) Uncover(S, J, true);
		else if (!J.bFound) Show(J, "Sneak_Shiver"); // now he really is a tree
		break;
	case ESpecialJob::Hitcher:
		if (!J.Phase) Show(J, NAME_None);
		break;
	case ESpecialJob::Builder:
		// A stop only makes him wait. Somewhere else he has to start again.
		if (bLoose && J.Phase == 1) { Castles.RemoveAll([&S](const FCastle& C) { return C.Builder == S.Id && C.Left <= 0; }); J.Timer = 0.f; Enter(J, 0); }
		else if (J.Phase > 1) Enter(J, 0);
		break;
	case ESpecialJob::Balloon:
		if (Now < S.FrozenUntil || S.Mood == ESurferMood::Held) { J.bPopsOne = true; Crowd->Hurt(S, 1.f, { S.HeldBy, NAME_None }); }
		break;
	case ESpecialJob::Singer:
		if (J.Phase == 1) Round->Noise("LullabyBroken", S.Pos);
		J.Timer = 0.f; Enter(J, 0);
		break;
	case ESpecialJob::Roller:
		if (J.bNoTire) break;
		if (S.Mood == ESurferMood::Slide) S.Vel *= FMath::Sqrt(FMath::Max(Num("PushedFarther"), 0.f)); // twice as far takes only this much more speed
		else if (!bLoose)
		{
			// A short stop leaves him standing, and so does ice. For a longer one he falls over, and gets up when it ends.
			const float Falls = Seconds(S, "Tire_Wobble", 0.f);
			if (S.Kind && (Now < S.FrozenUntil || S.StopUntil - Now < Falls)) break;
			Enter(J, 2, "Tire_Wobble"); J.Since = S.StopUntil - Falls - Num("DizzySeconds"); Round->Noise("TireFalls", S.Pos);
		}
		else if (J.Phase) Enter(J, 0);
		break;
	case ESpecialJob::Twin:
		break;
	default:
		if (J.Phase) { J.Next = FMath::Max(J.Next, Now + 0.5); Enter(J, 0); }
	}
}

float FSpecialEnemies::Pace(const FSurfer& S) const
{
	const FJob* J = Find(S);
	if (!J) return 1.f;
	const float Usual = FMath::Max(S.Info->Speed, 0.1f);
	switch (J->Is)
	{
	case ESpecialJob::Thief: return J->Phase == 2 ? Num("FleeSpeed") / Usual : 1.f;
	case ESpecialJob::Helper: return J->Behind > 0.f ? 1.4f : 1.f;
	case ESpecialJob::Sneak: return J->bFound ? Num("ShameSpeed") / Usual : 1.f;
	case ESpecialJob::Twin: { const FJob* O = Jobs.Find(J->Partner); return J->Shown == "Twin_WakeLeft" || J->Shown == "Twin_WakeRight" ? 0.f : O && O->bHangs ? Num("DragSpeed") : 1.f; }
	case ESpecialJob::Roller: return J->bNoTire ? FGameData::Get().Enemy("Surfer").Speed / Usual : J->Slope < -0.17f ? Num("Downhill") : 1.f; // from about 10 degrees
	default: return 1.f;
	}
}

bool FSpecialEnemies::Move(FSurfer& S, float Dt, float Pace, const FVector2f& Away)
{
	FJob* J = Find(S);
	if (!J) return false;
	switch (J->Is)
	{
	case ESpecialJob::Thief: return MoveThief(S, *J, Dt, Pace, Away);
	case ESpecialJob::Thrower: return MoveThrower(S, *J, Dt, Away);
	case ESpecialJob::Helper: return MoveHelper(S, *J, Dt, Away);
	case ESpecialJob::Sneak: return MoveSneak(S, *J, Dt, Away);
	case ESpecialJob::Builder: return MoveBuilder(S, *J, Dt, Away);
	case ESpecialJob::Singer: return MoveSinger(S, *J, Dt, Away);
	case ESpecialJob::Hitcher: return MoveHitcher(S, *J, Dt);
	case ESpecialJob::Roller: return MoveRoller(S, *J, Dt, Away);
	case ESpecialJob::Twin: return !J->bLeads; // goes along, see KeepTogether
	default: return false;
	}
}

float FSpecialEnemies::Takes(FSurfer& S, float Damage, const FDamageFrom& From)
{
	FJob* J = Find(S);
	if (!J) return Damage;
	switch (J->Is)
	{
	case ESpecialJob::Sneak:
		if (From.IsCar()) Uncover(S, *J);
		return Damage;
	// On the car nothing reaches him, and whoever hangs in the shirt has had enough already.
	case ESpecialJob::Hitcher: return J->Phase ? 0.f : Damage;
	case ESpecialJob::Twin: return J->bHangs ? 0.f : Damage;
	// Pulled down to the ground, he is weak like anybody else.
	case ESpecialJob::Balloon: return J->bPopsOne || J->bPopsAll || Crowd->InAir(S) ? Pop(S, *J, From) : Damage;
	default: return Damage;
	}
}

bool FSpecialEnemies::AtWork(const FSurfer& S) const
{
	const FJob* J = Jobs.Find(S.Id);
	return J && J->Phase != 0;
}

bool FSpecialEnemies::Hides(const FSurfer& S) const
{
	if (S.bUnder) return true;
	const FJob* J = Find(S);
	return J && ((J->Is == ESpecialJob::Sneak && !J->bFound) || (J->Is == ESpecialJob::Hitcher && J->Phase) || J->bHangs);
}

void FSpecialEnemies::Beaten(FSurfer& S, const FDamageFrom& From)
{
	FJob* J = Find(S);
	if (!J) return;
	J->Shown = J->Asked = NAME_None;
	switch (J->Is)
	{
	case ESpecialJob::Thief:
	{
		const float All = J->Sack * Num("SackBack");
		const int32 Stars = FMath::Clamp(FMath::CeilToInt(All / 12.f), 0, 8);
		for (int32 i = 0; i < Stars; ++i)
		{
			const float A = i * 2.f * PI / Stars;
			const FVector2f At = S.Flat() + FVector2f(FMath::Cos(A), FMath::Sin(A)) * (Stars > 1 ? 150.f : 0.f);
			Round->DropXp(FVector(At.X, At.Y, Crowd->Ground(At, S.Pos.Z)), All / Stars);
		}
		if (Stars) { Round->Fx()->Burst(S.Pos + FVector(0, 0, 120), 14, 1.f, Yellow, White, 1.2f); Round->Noise("ComberBursts", S.Pos); }
		J->Sack = 0.f;
		break;
	}
	case ESpecialJob::Thrower:
		Round->Noise("MelonDown", S.Pos);
		if (S.Kind && Props.Has(Local(TEXT("MelonsFall"))))
		{
			// All his melons roll out, and he sits down on the last one. It bursts on frame 79.
			const FVector At(S.Pos.X, S.Pos.Y, Crowd->Ground(S.Flat(), S.Pos.Z));
			ShowOnce(Local(TEXT("MelonsFall")), "Melons_Fall", At, S.Yaw, 4.3f, S.Size);
			ShowOnce(Local(TEXT("MelonSplat")), "Splat", At - FRotator(0, S.Yaw, 0).Vector() * 36., S.Yaw, 2.f, 1.f, 78.f / 30.f);
		}
		break;
	case ESpecialJob::Helper: Round->Noise("MumDown", S.Pos); break;
	case ESpecialJob::Sneak: if (!J->bFound || J->bHolds) DropBoard(S, *J, true); break;
	case ESpecialJob::Singer: Round->Noise("LullabyDown", S.Pos); break;
	case ESpecialJob::Builder:
		// Beaten in time, so there is no castle. A finished one stays open.
		Castles.RemoveAll([&S](const FCastle& C) { return C.Builder == S.Id && C.Left <= 0; });
		break;
	case ESpecialJob::Balloon:
		J->bLandsOn = !S.Info->bFlies || Crowd->InAir(S);
		J->ByTower = From.Tower; J->ByWeapon = From.Weapon;
		Round->Noise("BalloonFalls", S.Pos);
		break;
	case ESpecialJob::Twin:
		// Both are done, and only one of them counts.
		if (FSurfer* O = ById(J->Partner); O && !O->bDead)
		{
			// Only the second defeat pays out, whichever half wore the badge.
			S.bChestCarrier |= O->bChestCarrier;
			Crowd->Leave(*O, FMath::Max((float)(S.GoneAt - Crowd->Clock()), 0.5f));
		}
		if (!Round->Detail("twins_hug", S.Pos, 1.5f)) Round->Noise("TwinDown", S.Pos);
		break;
	case ESpecialJob::Roller: Round->Noise("TireFalls", S.Pos); break;
	default: break;
	}
}

void FSpecialEnemies::Rob(FSurfer& S)
{
	FJob* J = Find(S);
	if (!J || S.bDead) return;
	J->RobbedUntil = Crowd->Clock() + Num("RobbedSeconds");
	switch (J->Is)
	{
	case ESpecialJob::Sneak: if (J->bHolds) DropBoard(S, *J, true); else Uncover(S, *J, true); break;
	case ESpecialJob::Balloon: J->bPopsAll = true; Crowd->Hurt(S, S.Health, {}); break;
	case ESpecialJob::Roller: LoseTire(S, *J); break;
	case ESpecialJob::Singer: J->Timer = 0.f; Enter(*J, 0); break;
	case ESpecialJob::Thrower: if (J->Phase) Enter(*J, 0); break;
	case ESpecialJob::Helper: Enter(*J, 0); break;
	default: break;
	}
}

// ---------------------------------------------------------------- drawing

void FSpecialEnemies::BeginDraw() { for (TPair<FName, FPiece>& P : Pieces) for (FInstancePool& Pool : P.Value.Pools) Pool.Begin(); }

void FSpecialEnemies::Stand(const FSurfer& S, FQuat& Turn, FVector& At) const
{
	const FJob* J = Find(S);
	if (!J || J->Is != ESpecialJob::Hitcher || !(J->Phase == 2 || (J->Phase == 1 && J->bDone)) || !Round->Car()) return;
	// Straight from the car, so she doesn't lag behind it.
	const FTransform T = SeatOf(*J);
	Turn = T.GetRotation(); At = T.GetLocation();
}

void FSpecialEnemies::Pose(const FSurfer& S, float& A, float& B, float& Blend)
{
	FJob* J = S.Kind ? Find(S) : nullptr;
	if (!J) return;
	PoseOwn(S, *J, A, B, Blend);
	// The right half of the shirt has all the same movements again, in the same order, further down in the picture.
	if (const FOwnMove* M = J->bRight ? Dress->Move(S.Info->Name, RightHalf) : nullptr) { A += M->Start; B += M->Start; }
}

FVector FSpecialEnemies::SeenAt(const FSurfer& S) const
{
	const FJob* J = Find(S);
	return J && J->Partner != INDEX_NONE ? J->Middle : S.Pos;
}

void FSpecialEnemies::PoseOwn(const FSurfer& S, FJob& Its, float& A, float& B, float& Blend)
{
	FJob* J = &Its;
	const double Now = Crowd->Clock();
	if (S.bDead)
	{
		J->Was = NAME_None; J->Frame = B;
		if (J->Is != ESpecialJob::Balloon) return;
		// On his way down, until the crowd starts his crash on the ground.
		if (const FOwnMove* Falls = S.Clip == ESurferClip::Slide ? Dress->Move(S.Info->Name, "Float_Fall") : nullptr) B = Falls->Frame(S.MoodTime);
		A = B; Blend = 1.f;
		return;
	}
	const bool bTree = J->Is == ESpecialJob::Sneak && !J->bFound;
	if (Now < S.FrozenUntil && !J->Was.IsNone() && !bTree) { A = B = J->Frame; Blend = 1.f; return; }
	const bool bAsked = Now < J->AskedUntil;
	FName Want = bAsked ? J->Asked : S.bSwinging || J->bCrowds ? FName() : J->Shown;
	double Time = Now - (bAsked ? J->AskedAt : J->ShownAt);
	if (bTree && !bAsked && Want.IsNone())
	{
		// In the crowd's own movements his head would come through the cardboard.
		if (S.bSwinging) { Want = "Sneak_Attack"; Time = S.SwingTime; }
		else if (S.Clip == ESurferClip::Hit) { Want = "Sneak_Hit"; Time = S.ClipTime; }
		else if (S.Clip != ESurferClip::Run) { Want = "Sneak_Freeze"; Time = Now + S.Look * 3.; }
	}
	const bool bRoller = J->Is == ESpecialJob::Roller, bWheel = bRoller && !J->bNoTire;
	if (bRoller && !bAsked && Want.IsNone()) Want = RollerClip(S, *J, Time);
	if (J->Is == ESpecialJob::Balloon && !bAsked && Want.IsNone()) Want = BalloonClip(S, Time);
	const FOwnMove* M = Want.IsNone() ? nullptr : Dress->Move(S.Info->Name, Want);
	const FName Is = M ? Want : FName();
	if (Is != J->Was) { J->Was = Is; J->Changed = Now; J->FromFrame = J->Frame; }
	const float In = (float)(Now - J->Changed) * 7.f; // as quick as the crowd
	if (M) { B = M->Frame(Time); A = B; Blend = 1.f; }
	if (In < 1.f) { A = J->FromFrame; Blend = In; }
	if (bWheel) { A = B; Blend = 1.f; } // halfway between two angles a wheel would shrink
	J->Frame = B;
}

void FSpecialEnemies::Things(const FSurfer& S, const FJob& J, TFunctionRef<void(const TCHAR*)> Put) const
{
	const double Now = Crowd->Clock(), Since = S.bDead ? S.MoodTime : 0.;
	const bool bRobbed = IsRobbed(J);
	// The crowd swings the bone "board" about like a surfboard. A basket must stay on the back, so there are two of it.
	const bool bOwn = S.bDead || !J.Shown.IsNone() || Now < J.AskedUntil || S.Clip == ESurferClip::Run || S.Clip == ESurferClip::Hit;
	// The crowd's other movements would carry the tire and the balloons around like a surfboard.
	const bool bSwings = !bOwn && S.Clip > ESurferClip::Ride && S.Clip != ESurferClip::Cheer;
	const bool bAway = J.Is == ESpecialJob::Roller && (J.bNoTire || bSwings);
	if (!bRobbed && !bAway && (J.Is != ESpecialJob::Sneak || J.bHolds || (!J.bFound && !S.bDead))) Put(bOwn || J.Is != ESpecialJob::Thrower ? TEXT("Goods") : TEXT("GoodsChest"));
	switch (J.Is)
	{
	case ESpecialJob::Thief:
	{
		const float Full = J.SackSeen / FMath::Max(Num("SackXp"), 1.f);
		Put(S.bDead && Since >= SackBursts ? TEXT("SackBurst") : ThingNames[1 + (Full <= 0.f ? 0 : Full < 0.5f ? 1 : Full < 1.f ? 2 : 3)]);
		Put(S.bDead && Since >= FindsSpoon ? TEXT("SpoonHand") : TEXT("SpoonNeck"));
		// The detector's lamp: twice a second while he searches, and like mad when it finds something.
		const bool bMad = J.Shown == "Comb_Beep" && Now < J.ShownAt + 25. / 30.;
		if (!bRobbed && !S.bDead && J.Phase != 2 && FMath::Fmod((Now + S.Look) * (bMad ? 7. : 2.), 1.) < 0.4) Put(TEXT("Lamp"));
		break;
	}
	case ESpecialJob::Thrower:
	{
		if (bRobbed || S.bDead) break; // then they roll away on their own
		Put(bOwn ? TEXT("Stuff") : TEXT("StuffChest"));
		const double T = Now - J.ShownAt;
		// He takes the next one from the pile on frame 13, or on frame 50 of the throw.
		if (J.Shown == "Dad_Take" ? T >= 12. / 30. : J.Phase == 1 || (J.Phase == 2 && (!J.bDone || T >= 49. / 30.))) Put(TEXT("Melon"));
		if (J.Shown == "Dad_Aim") { const double Aims = FMath::Fmod(T, 3.); if (Aims < 35. / 30. || Aims >= 74. / 30.) Put(TEXT("Wink")); }
		break;
	}
	case ESpecialJob::Helper:
	{
		const bool bTipped = S.bDead && Since >= BagTips;
		if (bTipped) Put(TEXT("Wears")); else if (!bRobbed) Put(TEXT("Stuff"));
		// Frames 13 to 34 of the movement: out of the bag, up, and onto somebody.
		const double T = Now - J.Since;
		if (J.Phase == 1 && !J.bDone && T >= 12. / 30.) Put(J.Holds > 1 ? TEXT("HoldsPot") : TEXT("HoldsWings"));
		break;
	}
	case ESpecialJob::Roller:
		if (S.bDead ? Since >= ThrownSpins : J.Shown == "Tire_Dizzy" || (J.Shown == "Tire_Wobble" && Now >= J.ShownAt + WobbleSpins)) Put(TEXT("Spiral"));
		break;
	case ESpecialJob::Balloon:
		Put(S.bDead ? TEXT("HatLoose") : TEXT("Hat"));
		if (S.bDead || bSwings) break;
		// The first one pops first. The sign hangs on the eighth, so it stays until the end.
		Put(TEXT("Sign"));
		for (int32 i = 8 - FMath::Min(Balloons(S), 8); i < 8; ++i) Put(ThingNames[10 + i]);
		break;
	default: break;
	}
}

void FSpecialEnemies::AddPiece(FName Name, int32 Lod, const FTransform& At, const FTransform& Was, TConstArrayView<float> Numbers)
{
	FPiece* P = Pieces.Find(Name);
	if (!P) return;
	int32 L = FMath::Clamp(Lod, 0, 3);
	while (L > 0 && !P->Pools[L].Mesh) --L;
	P->Pools[L].Add(At, Was, Numbers);
}

void FSpecialEnemies::Carry(const FSurfer& S, int32 Lod, const FTransform& At, const FTransform& Was, TConstArrayView<float> Numbers)
{
	const FJob* J = Find(S);
	if (!J) return;
	if (!S.Kind) { if (bShapes) Shapes(S, *J, At.GetLocation()); return; }
	if (Pieces.IsEmpty()) return;
	const int32 ModelIdx = FMath::Clamp(S.Model, 0, 2);
	const FName EnemyName = S.Info->Name;
	Things(S, *J, [&](const TCHAR* Thing)
	{
		const FCarryKey Key{ EnemyName, Thing, ModelIdx };
		FName* Cached = CarryCache.Find(Key);
		if (!Cached)
		{
			const FString Name = EnemyName.ToString() + TEXT("_") + Thing;
			const FName Here(*(Name + MapNames[ModelIdx]));
			Cached = &CarryCache.Add(Key, Pieces.Contains(Here) ? Here : FName(*Name));
		}
		AddPiece(*Cached, Lod, At, Was, Numbers);
	});
}

void FSpecialEnemies::Shapes(const FSurfer& S, const FJob& J, const FVector& At) const
{
	// Until the models are here: one big simple shape for each, so you can tell who it is from far away.
	if (S.bDead || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Slide || S.Mood == ESurferMood::GetUp) return;
	AFxField* Fx = Round->Fx();
	const FQuat Turn(FRotator(0, S.Yaw, 0));
	const auto P = [&](float Ahead, float Right, float Up) { return At + Turn.RotateVector(FVector(Ahead, Right, Up)) * S.Size; };
	const auto Bar = [&](const FVector& From, const FVector& To, float Width, const FLinearColor& Color, float Glow = 0.15f) { Fx->Beam(From, To, Width * S.Size, Color, Glow); };
	const bool bRobbed = IsRobbed(J);
	switch (J.Is)
	{
	case ESpecialJob::Thief:
	{
		const float Full = FMath::Clamp(J.Sack / FMath::Max(Num("SackXp"), 1.f), 0.f, 1.f), W = 40.f + 130.f * Full;
		Bar(P(-25.f - W * 0.5f, 0, 90), P(-25.f - W * 0.5f, 0, 120.f + 110.f * Full), W, Blue);
		if (Full > 0.f) Bar(P(-25.f - W * 0.5f, 0, 122.f + 110.f * Full), P(-25.f - W * 0.5f, 0, 134.f + 110.f * Full), W * 0.6f, Yellow, 1.5f);
		if (!bRobbed) { Bar(P(20, 25, 100), P(120, 25, 8), 6, Black); Bar(P(120, 25, 4), P(120, 25, 10), 45, White); }
		break;
	}
	case ESpecialJob::Thrower:
		if (bRobbed) break;
		Bar(P(-65, 0, 90), P(-65, 0, 215), 100, Wicker); Bar(P(-65, 0, 215), P(-65, 0, 262), 115, Green);
		if (J.Phase == 1 || (J.Phase == 2 && !J.bDone)) Bar(P(0, 0, 205), P(0, 0, 265), 70, Green);
		break;
	case ESpecialJob::Helper:
		Bar(P(0, 0, 186), P(0, 0, 192), 176, White); Bar(P(0, 0, 190), P(0, 0, 204), 130, Yellow);
		if (!bRobbed) Bar(P(-20, 45, 70), P(35, 45, 70), 60, Turquoise);
		if (J.Phase == 1 && !J.bDone) Bar(P(40, 0, 210), P(40, 0, 235), 45, J.Holds > 1 ? Black : Pink);
		break;
	case ESpecialJob::Sneak:
		if (J.bFound && !J.bHolds) break;
		for (int32 i = -1; i < 2; ++i) Bar(P(55, i * 50.f, 25), P(55, i * 50.f, 150), 10, Wicker);
		for (int32 i = -2; i < 3; ++i) Bar(P(55, i * 38.f, 150), P(55, i * 38.f, 280.f - FMath::Abs(i) * 28.f), 40, Green);
		break;
	case ESpecialJob::Hitcher:
		if (!bRobbed) { Bar(P(-45, 0, 80), P(-45, 0, 290), 60, Pink); Bar(P(-45, -50, 292), P(-45, 50, 292), 34, Turquoise); }
		break;
	case ESpecialJob::Builder:
		Bar(P(0, 0, 165), P(0, 0, 205), 55, Turquoise);
		if (!bRobbed) { Bar(P(20, 30, 90), P(-70, 30, 250), 9, Turquoise); Bar(P(-70, 30, 250), P(-95, 30, 295), 42, Turquoise); }
		break;
	case ESpecialJob::Balloon:
	{
		static const FLinearColor Colors[4] = { Pink, Yellow, Turquoise, White };
		for (int32 i = 0, N = Balloons(S); i < N; ++i)
		{
			const float A = i * 2.4f, R = i ? 60.f + 6.f * i : 0.f;
			const FVector B = P(FMath::Cos(A) * R, FMath::Sin(A) * R, 330.f - i * 9.f);
			Bar(P(0, 0, 190), B, 2, White); Bar(B, B + FVector(0, 0, 78. * S.Size), 72, Colors[i % 4], 0.3f);
		}
		break;
	}
	case ESpecialJob::Singer:
		Bar(P(-20, 0, 120), P(-30, 0, 370), 6, Wicker); Bar(P(-30, 0, 370), P(35, 0, 400), 5, Wicker);
		for (int32 i = 0; i < 5; ++i) { const float A = 0.9f + i * 0.9f, C = A + 0.9f; Bar(P(35.f - FMath::Sin(A) * 60.f, 0, 330.f + FMath::Cos(A) * 60.f), P(35.f - FMath::Sin(C) * 60.f, 0, 330.f + FMath::Cos(C) * 60.f), 30, Moon, 2.f); }
		break;
	case ESpecialJob::Twin:
		Bar(P(0, 0, 75), P(0, 0, 145), 105, Yellow);
		Bar(P(0, J.bRight ? -52 : 52, 110), P(0, J.bRight ? -45 : 45, 110), 60, White);
		break;
	case ESpecialJob::Roller:
		if (J.bNoTire) break;
		for (int32 i = 0; i < 10; ++i)
		{
			const float A = (i + J.Turned) * PI / 5.f, C = A + PI / 5.f;
			// Dizzy, it lies on the ground around him.
			const auto On = [&](float X) { return J.Phase == 2 ? P(FMath::Cos(X) * 100.f, FMath::Sin(X) * 100.f, 30) : P(FMath::Sin(X) * 105.f, 0, 120.f + FMath::Cos(X) * 105.f); };
			Bar(On(A), On(C), 44, i ? Black : White);
		}
		break;
	default: break;
	}
}

void FSpecialEnemies::ShowOnce(FName Piece, FName Clip, const FVector& At, float Yaw, float Lasts, float Size, float Later)
{
	if (!Props.Has(Piece)) return;
	Shows.Add({ Piece, Clip, FTransform(FPropArt::Facing(Yaw), At, FVector(Size)), Crowd->Clock() + Later, Lasts });
	Shows.Last().RestHeight = 0.f;
}

FName FSpecialEnemies::Local(const TCHAR* Piece) const
{
	const FName Map = Round->MapName(), Here(*(FString(Piece) + MapNames[Map == "Redwater" ? 1 : Map == "Dam" ? 2 : 0]));
	return Props.Has(Here) ? Here : FName(Piece);
}

void FSpecialEnemies::EndDraw()
{
	for (TPair<FName, FPiece>& P : Pieces) for (FInstancePool& Pool : P.Value.Pools) Pool.End();
	if (HasNumbers()) DrawProps();
}

void FSpecialEnemies::EndDrawPropsOnly()
{
	if (HasNumbers()) DrawProps();
}

void FSpecialEnemies::ForEachPool(TFunctionRef<void(FInstancePool&)> Fn)
{
	for (TPair<FName, FPiece>& Entry : Pieces) for (FInstancePool& PiecePool : Entry.Value.Pools) Fn(PiecePool);
}

void FSpecialEnemies::DrawProps()
{
	const double Now = Crowd->Clock();
	AFxField* Fx = Round->Fx();
	Props.Begin();
	for (const FShow& X : Shows)
	{
		if (Now < X.Since) continue;
		const float T = (float)(Now - X.Since);
		FTransform At = X.At;
		if (X.Lands > 0.f)
		{
			// Once over, and down on its face. Gravity is the crowd's.
			const float Flies = FMath::Min(T, X.Lands);
			At.SetLocation(At.GetLocation() + X.Speed * Flies - FVector(0, 0, 750. * Flies * Flies));
			At.SetRotation(At.GetRotation() * FQuat(FVector::XAxisVector, -2.5f * PI * Flies / X.Lands));
		}
		// A loose board or tire can land uphill of where it took off. Sample its final position.
		if (X.RestHeight >= 0.f && T >= X.Lands)
			Round->Arms()->RestOnSlope(At, At.GetLocation() - FVector(0, 0, X.RestHeight), 150.f);
		if (X.bGrows)
		{
			// The frames of Tent_Open.
			static const float Wide[] = { .05f, .155f, .45f, .85f, 1.06f, 1.03f, 1.f, 1.f, 1.f, 1.f, 1.f }, Tall[] = { .02f, .055f, .3f, .845f, 1.18f, 1.06f, .94f, .985f, 1.03f, 1.015f, 1.f };
			const float F = FMath::Min(T * 30.f, 9.999f);
			const int32 i = (int32)F;
			const float W = FMath::Lerp(Wide[i], Wide[i + 1], F - i), H = FMath::Lerp(Tall[i], Tall[i + 1], F - i);
			At.SetScale3D(At.GetScale3D() * FVector(W, W, H));
		}
		Props.Put(X.Piece, At, X.Clip, T, nullptr, FMath::Clamp((X.Seconds - T) * 4.f, 0.f, 1.f));
	}
	for (const FMelon& M : Melons)
	{
		const float T = FMath::Clamp(M.Time / FMath::Max(M.Flight, 0.1f), 0.f, 1.f);
		const FVector At = FMath::Lerp(M.From, M.To, T) + FVector(0, 0, 4. * T * (1. - T) * (600. + FVector::Dist2D(M.From, M.To) * 0.3));
		const FRotator Turn(M.Time * 260.f, (M.To - M.From).Rotation().Yaw, 0);
		if (const FName Melon = Local(TEXT("Melon")); Props.Has(Melon)) Props.Put(Melon, FTransform(Turn, At));
		else { const FVector Along = Turn.Vector() * 32.; Fx->Beam(At - Along, At + Along, 70, Green, 0.2f); }
		// Where it is going to be, so whoever drives there can leave.
		if (M.bAtCar) Fx->Disc(FVector(M.To.X, M.To.Y, AttackMarks::Surface(M.To.Z)), Num("MelonRadius") * 100.f, Pink, 0.35f);
	}
	TArray<FCastle> All = Castles;
	for (const FTripCastle& T : TripCastles) { FCastle& C = All.AddDefaulted_GetRef(); C.At = T.At; C.Yaw = T.Yaw; C.Built = T.Built; C.Opened = T.Opened; C.Left = T.Built >= 1.f; }
	for (const FCastle& C : All)
	{
		const FName Stage = Local(C.Built < 0.4f ? TEXT("CastleHeap") : C.Left <= 0 ? TEXT("CastleHalf") : TEXT("CastleOpen"));
		if (Props.Has(Stage))
		{
			// It pops up when it opens, and every guest squeezes it like a tube.
			const float T = (float)(Now - C.Opened), G = (float)(Now - C.Guest);
			const bool bRises = T < 1.f, bPosing = T < 2.7f, bSqueezed = G < 0.5f; // the little flag moves with his Build_Proud
			if (C.Left <= 0) Props.Put(Stage, FTransform(FPropArt::Facing(C.Yaw), C.At));
			else Props.Put(Stage, FTransform(FPropArt::Facing(C.Yaw), C.At), bRises ? "Hotel_Rise" : bPosing ? "Hotel_Flag" : bSqueezed ? "Hotel_Guest" : "Hotel_Open", bPosing ? T : bSqueezed ? G : T - 2.7f);
			continue;
		}
		const float H = 60.f + 340.f * C.Built;
		Fx->Beam(C.At, C.At + FVector(0, 0, H * 0.7f), 420, Sand, 0.1f);
		for (int32 i = 0; i < 4; ++i)
		{
			const FVector At = C.At + FRotator(0, C.Yaw + 45.f + i * 90.f, 0).Vector() * 250.;
			Fx->Beam(At, At + FVector(0, 0, H), 130, Sand * 0.9f, 0.1f);
			if (C.Left > 0) Fx->Beam(At + FVector(0, 0, H), At + FVector(0, 0, H + 110.f), 22, Turquoise, 0.3f);
		}
	}
	for (const FNap& N : Naps)
	{
		const ATowerActor* T = N.Who.Get();
		if (!T) continue;
		const float Slept = (float)(Now - N.Since), Awake = (float)(Now - N.Until);
		if (Props.Has("Nightcap"))
		{
			// It drops from above and wobbles, breathes with the tower, and jumps off when it wakes up.
			const FTransform Cap(N.Turn, N.Top, FVector(N.Size));
			if (Awake > 0.95f) continue;
			if (Awake >= 0.f) Props.Put("Nightcap", Cap, "Cap_Off", Awake);
			else if (Slept < 1.5f) Props.Put("Nightcap", Cap, "Cap_On", Slept);
			else Props.Put("Nightcap", Cap, "Cap_Sleep", Slept - 1.5f);
			// The letters turn only around their own feet, towards the player.
			const ABuggyPawn* Car = Round->Car();
			const FVector Letters = N.Top + FVector(0, 0, 175. * N.Size);
			const float Face = Car ? (float)(Car->GetActorLocation() - Letters).Rotation().Yaw : 0.f;
			if (Awake < 0.4f) Props.Put("Zzz", FTransform(FPropArt::Facing(Face), Letters, FVector(2.6 * FMath::Clamp(Slept - 0.5f, 0.01f, 1.f))), Awake >= 0.f ? "Zzz_End" : "Zzz_Loop", Awake >= 0.f ? Awake : Slept);
			continue;
		}
		if (Awake >= 0.f) continue;
		Fx->Beam(N.Top - FVector(0, 0, 60), N.Top + FVector(0, 0, 50), 240, Pink, 0.2f); Fx->Beam(N.Top + FVector(0, 0, 50), N.Top + FVector(70, 0, 190), 120, Pink, 0.2f); Fx->Beam(N.Top + FVector(70, 0, 190), N.Top + FVector(74, 0, 235), 50, White, 0.4f);
		// Three Z's that rise and turn towards nobody in particular.
		for (int32 i = 0; i < 3; ++i)
		{
			const float Up = FMath::Frac((float)Now * 0.35f + i / 3.f), Size = 45.f + 70.f * Up;
			const FVector At = N.Top + FVector(130. + 60. * FMath::Sin(Up * 9.f), 60., 200. + 420. * Up), R = FRotator(0, (float)Now * 40.f, 0).Vector() * Size;
			const FVector V(0, 0, Size);
			Fx->Beam(At - R + V, At + R + V, 18, White, 1.2f); Fx->Beam(At + R + V, At - R - V, 18, White, 1.2f); Fx->Beam(At - R - V, At + R - V, 18, White, 1.2f);
		}
	}
	Props.End();
}

// ---------------------------------------------------------------- for the screens and the F1 menu

TArray<FFarNews> FSpecialEnemies::FarAway() const
{
	TArray<FFarNews> Out;
	const double Now = Crowd ? Crowd->Clock() : 0;
	for (const FNap& N : Naps) if (N.Who.IsValid() && Now < N.Until) Out.Add({ N.Top, TEXT("Tower asleep"), "Lullaby" });
	for (const FCastle& C : Castles) if (C.Left > 0) Out.Add({ C.At + FVector(0, 0, 400), TEXT("Sandcastle"), "Builder" });
	return Out;
}

FString FSpecialEnemies::ShowOff()
{
	if (!Crowd) return {};
	FSurfer* S = Closest([this](const FSurfer& X, const FJob&) { return X.Kind && Dress->Names(X.Info->Name).Num(); });
	if (!S) return {};
	const TArray<FName> All = Dress->Names(S->Info->Name);
	FJob& J = *Find(*S);
	J.Asked = All[NextShown++ % All.Num()];
	J.AskedAt = Crowd->Clock();
	const FOwnMove* M = Dress->Move(S->Info->Name, J.Asked);
	J.AskedUntil = J.AskedAt + FMath::Max(M->bLoop ? 3.f : M->Seconds() + 0.5f, 1.f);
	if (FJob* Other = Jobs.Find(J.Partner)) { Other->Asked = J.Asked; Other->AskedAt = J.AskedAt; Other->AskedUntil = J.AskedUntil; }
	return S->Info->DisplayName + TEXT(": ") + J.Asked.ToString();
}

bool FSpecialEnemies::RobClosest()
{
	FSurfer* S = Crowd ? Closest([this](const FSurfer& X, const FJob& J) { return !IsRobbed(J); }) : nullptr;
	if (S) Rob(*S);
	return S != nullptr;
}

int32 FSpecialEnemies::ExposeAll()
{
	int32 N = 0;
	if (Crowd) for (FSurfer& S : Crowd->Surfers) if (FJob* J = S.bDead ? nullptr : Find(S); J && J->Is == ESpecialJob::Sneak && !J->bFound) { Uncover(S, *J); ++N; }
	return N;
}

bool FSpecialEnemies::JumpOnNow()
{
	const ABuggyPawn* Car = Crowd ? Round->Car() : nullptr;
	if (!Car) return false;
	FSurfer* S = Closest([&](const FSurfer& X, const FJob& J) { return J.Is == ESpecialJob::Hitcher && !J.Phase && IsFree(X) && FVector::Dist(X.Pos, Car->GetActorLocation()) < 3000.; });
	return S && GetOn(*S, *Find(*S));
}

bool FSpecialEnemies::RamNow()
{
	const ABuggyPawn* Car = Crowd ? Round->Car() : nullptr;
	if (!Car) return false;
	FSurfer* S = Closest([&](const FSurfer& X, const FJob& J) { return J.Is == ESpecialJob::Roller && !J.bNoTire && !J.Phase && IsFree(X) && FVector::Dist(X.Pos, Car->GetActorLocation()) < 6000.; });
	const FVector To = S ? S->Pos - Car->GetActorLocation() : FVector::ZeroVector;
	return S && Rammed(*S, FVector2f((float)To.X, (float)To.Y));
}

bool FSpecialEnemies::PopNow()
{
	FSurfer* S = Crowd ? Closest([](const FSurfer&, const FJob& J) { return J.Is == ESpecialJob::Balloon; }) : nullptr;
	if (!S) return false;
	Find(*S)->bPopsOne = true;
	Crowd->Hurt(*S, 1.f, {});
	return true;
}

FString FSpecialEnemies::Say() const
{
	if (!Crowd || !HasNumbers()) return {};
	const FSurfer* S = Closest([](const FSurfer&, const FJob&) { return true; });
	if (!S) return TEXT("nobody here");
	return FString::Printf(TEXT("%s, %.0f m"), *S->Info->DisplayName, FVector::Dist(S->Pos, Round->Car()->GetActorLocation()) / 100.);
}

#endif
