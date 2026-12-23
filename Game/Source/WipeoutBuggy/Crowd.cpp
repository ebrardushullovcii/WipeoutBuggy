#include "Crowd.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "TowerActor.h"

namespace
{
	const TCHAR* ClipNames[] = { TEXT("Run"), TEXT("Idle"), TEXT("Attack"), TEXT("Hit"), TEXT("Slide"), TEXT("GetUp"), TEXT("Ride"), TEXT("Wipeout_A"), TEXT("Wipeout_B"), TEXT("Wipeout_C"), TEXT("Cheer"),
		TEXT("Surfer_Spun"), TEXT("Surfer_Bubble"), TEXT("Surfer_Dropped"), TEXT("Surfer_Blasted"), TEXT("Surfer_HotFeet"), TEXT("Surfer_Loud"), TEXT("Surfer_Dance_Point"), TEXT("Surfer_Dance_Swim"), TEXT("Surfer_Dance_Twist"), TEXT("Surfer_Dragged"), TEXT("Surfer_Swatted"), TEXT("Surfer_Stuffed"), TEXT("Surfer_StadiumWave") };
	constexpr float LaneHalf = 460.f;      // cm either side of the road's middle
	constexpr float Personal = 95.f;       // cm surfers like to keep between them
	constexpr float TankRing = 1460.f;     // where they stand to hit the tank
	constexpr float SlotWidth = 118.f;
	constexpr float SwingLands = 0.38f;    // seconds into a swing when it hits
	constexpr float GoneAfter = 1.15f;     // seconds a wipeout lasts before the foam takes it
}

ACrowd::ACrowd()
{
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
}

void ACrowd::LoadClips()
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* All = nullptr;
	if (FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/surfer_clips.json"))) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) && Root) Root->TryGetObjectField(TEXT("clips"), All);
	LookNames = { TEXT("Surfer") };
	const TArray<TSharedPtr<FJsonValue>>* More = nullptr;
	if (Root && Root->TryGetArrayField(TEXT("looks"), More) && More->Num()) { LookNames.Reset(); for (const TSharedPtr<FJsonValue>& V : *More) LookNames.Add(V->AsObject()->GetStringField(TEXT("name"))); }
	for (int32 i = 0; i < (int32)ESurferClip::Num; ++i)
	{
		const TSharedPtr<FJsonObject>* C = nullptr;
		if (!All || !(*All)->TryGetObjectField(ClipNames[i], C)) { Clips[i] = i ? Clips[0] : FClip(); Clips[i].bReal = false; continue; }
		Clips[i] = { (float)(*C)->GetNumberField(TEXT("start")), (float)(*C)->GetNumberField(TEXT("count")), (float)(*C)->GetNumberField(TEXT("fps")), (*C)->GetBoolField(TEXT("loop")), true };
	}
}

void ACrowd::Setup(ARoundGame* InRound, const FRoadMap* InMap)
{
	Round = InRound;
	Map = InMap;
	Dice.Initialize(Round->Seed());
	LoadClips();
	for (const FString& Name : LookNames) for (int32 L = 0; L < 4; ++L)
	{
		UStaticMesh* M = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/Crowd/%s_%d.%s_%d"), *Name, L, *Name, L)).TryLoad());
		if (L == 0 && !M) break;
		if (L == 0) Looks.AddDefaulted();
		if (!M) continue;
		UInstancedStaticMeshComponent* C = FInstancePool::Make(this, M, 9, L < 3);
		C->SetWorldPositionOffsetDisableDistance(0);
		C->BoundsScale = 2.5f;
		Meshes.Add(C);
		Looks.Last().Pools[L].Mesh = C;
	}
	if (UStaticMesh* M = Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Crowd/Suit_0.Suit_0")).TryLoad()))
	{
		Suit.Mesh = FInstancePool::Make(this, M, 9, true);
		Suit.Mesh->SetWorldPositionOffsetDisableDistance(0);
		Suit.Mesh->BoundsScale = 2.5f;
		Meshes.Add(Suit.Mesh);
	}
}

void ACrowd::Clear()
{
	Surfers.Reset(); Cells.Reset(); TakenSlots.Reset();
	AliveCount = Swinging = 0;
}

int32 ACrowd::PickLook(const FSurfer& Me)
{
	// Leave out what the four closest ones wear, then take the rarest look that is left. That way twins never stand together.
	const int32 N = Looks.Num();
	if (N < 2) return 0;
	TArray<int32> Count; Count.Init(0, N);
	float Near[4] = { 1e12f, 1e12f, 1e12f, 1e12f }; int32 Who[4] = { -1, -1, -1, -1 };
	for (const FSurfer& S : Surfers)
	{
		if (S.bDead || &S == &Me) continue;
		++Count[S.Model];
		float D = FVector::DistSquared2D(S.Pos, Me.Pos); int32 M = S.Model;
		for (int32 i = 0; i < 4; ++i) if (D < Near[i]) { Swap(D, Near[i]); Swap(M, Who[i]); }
	}
	int32 Best = 0; float Least = 1e9f;
	for (int32 k = 0; k < N; ++k)
	{
		const bool bTaken = k == Who[0] || k == Who[1] || k == Who[2] || k == Who[3];
		const float V = Count[k] + Dice.FRand() * 0.9f + (bTaken ? 1e6f : 0.f);
		if (V < Least) { Least = V; Best = k; }
	}
	return Best;
}

FSurfer& ACrowd::Spawn(FName Enemy, int32 Road, float Along, float Off, float HealthScale, float HitScale)
{
	FSurfer& S = Surfers.AddDefaulted_GetRef();
	S.Id = NextId++;
	S.Info = &FGameData::Get().Enemy(Enemy);
	S.Road = FMath::Clamp(Road, 0, Map->Roads.Num() - 1);
	S.Along = Along;
	S.Off = Off;
	S.WantOff = FMath::Clamp(Off * 1.f, -LaneHalf, LaneHalf);
	S.Health = S.MaxHealth = S.Info->Health * HealthScale;
	S.Hits = HitScale;
	S.Look = Dice.FRand();
	S.Size = Dice.FRandRange(0.94f, 1.08f);
	S.ClipTime = Dice.FRand() * 2.f;
	S.NextAttack = Now + Dice.FRand() * S.Info->AttackSeconds;
	const FRoad& R = Map->Roads[S.Road];
	const FVector2f P = R.At(Along, Off), F = R.Forward(Along);
	S.Yaw = S.WasYaw = FMath::RadiansToDegrees(FMath::Atan2(F.Y, F.X));
	S.Pos = FVector(P.X, P.Y, Ground(P, 1500.f));
	S.Was = S.Pos;
	S.Model = PickLook(S);
	++AliveCount;
	return S;
}

float ACrowd::Ground(const FVector2f& At, float FromZ)
{
	// Heights are traced once per metre and remembered. The first surfer over a spot pays, the rest are free.
	const auto Cell = [&](int32 X, int32 Y)
	{
		if (const float* H = Heights.Find(FIntPoint(X, Y))) return *H;
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(CrowdGround), true);
		const FVector P(X * 100.f, Y * 100.f, 0);
		const bool bHit = GetWorld()->LineTraceSingleByObjectType(Hit, FVector(P.X, P.Y, FromZ + 300.f), FVector(P.X, P.Y, -1200.f), FCollisionObjectQueryParams(ECC_WorldStatic), Q);
		return Heights.Add(FIntPoint(X, Y), bHit ? (float)Hit.ImpactPoint.Z : FromZ);
	};
	const float X = At.X / 100.f, Y = At.Y / 100.f;
	const int32 i = FMath::FloorToInt(X), j = FMath::FloorToInt(Y);
	return FMath::BiLerp(Cell(i, j), Cell(i + 1, j), Cell(i, j + 1), Cell(i + 1, j + 1), X - i, Y - j);
}

void ACrowd::FillCells()
{
	for (TPair<FIntPoint, TArray<int32>>& C : Cells) C.Value.Reset();
	for (int32 i = 0; i < Surfers.Num(); ++i)
		if (!Surfers[i].bDead) Cells.FindOrAdd(FIntPoint(CellOf(Surfers[i].Pos.X), CellOf(Surfers[i].Pos.Y))).Add(i);
}

TArray<FSurfer*> ACrowd::Gather(const FVector2f& At, float Radius)
{
	TArray<FSurfer*> Out;
	Near(At, Radius, [&](FSurfer& S) { Out.Add(&S); });
	return Out;
}

// ---------------------------------------------------------------- moving

void ACrowd::Advance(float Dt)
{
	Now += Dt;
	FillCells();
	Swinging = 0;
	for (const FSurfer& S : Surfers) if (S.bSwinging && S.bSwingAtCar) ++Swinging;
	const int32 Count = Surfers.Num();
	for (int32 i = 0; i < Count; ++i)
	{
		FSurfer& S = Surfers[i];
		S.Was = S.Pos; S.WasYaw = S.Yaw;
		S.MoodTime += Dt;
		S.Flash = FMath::Max(S.Flash - Dt * 5.f, 0.f);
		if (!S.bDead && Now < S.BurnUntil) Hurt(S, S.Burn * Dt, { S.BurnBy, NAME_None });
		Move(S, Dt);
	}
	for (int32 i = Surfers.Num() - 1; i >= 0; --i)
	{
		FSurfer& S = Surfers[i];
		if (!S.bDead || S.MoodTime < GoneAfter) continue;
		Round->FoamPuff(S.Pos, 1.f);
		Surfers.RemoveAtSwap(i, EAllowShrinking::No);
	}
	FillCells();
}

void ACrowd::MoveFlying(FSurfer& S, float Dt)
{
	S.Vel.Z -= 1500.f * Dt; // a bit heavier than real life, so nobody hangs in the way
	S.Pos += S.Vel * Dt;
	S.Spin += S.SpinSpeed * Dt;
	const float Floor = Ground(S.Flat(), S.Pos.Z);
	if (S.Pos.Z > Floor || S.Vel.Z > 0) return;
	S.Pos.Z = Floor;
	if (S.bDead)
	{
		// Bounce once or twice, then skid.
		if (S.Vel.Z < -320.f) { S.Vel.Z *= -0.38f; S.Vel.X *= 0.7f; S.Vel.Y *= 0.7f; Round->FoamPuff(S.Pos, 0.5f); }
		else { S.Vel.Z = 0; S.Vel *= FMath::Exp(-3.f * Dt); S.SpinSpeed *= FMath::Exp(-6.f * Dt); }
		return;
	}
	Round->FoamPuff(S.Pos, 0.5f);
	S.Vel.Z = 0;
	S.Spin = S.SpinSpeed = 0;
	SetMood(S, ESurferMood::Slide);
}

void ACrowd::Move(FSurfer& S, float Dt)
{
	const FRoad& R = Map->Roads[S.Road];
	ABuggyPawn* Car = Round->Car();

	if (S.Mood == ESurferMood::Fly || S.bDead) { MoveFlying(S, Dt); return; }
	if (S.Mood == ESurferMood::Cheer) { Play(S, ESurferClip::Cheer); return; }
	if (S.Mood == ESurferMood::Held)
	{
		Play(S, S.HoldClip);
		if (Now >= S.HoldUntil) LetGo(S, S.Vel);
		return;
	}
	if (S.Mood == ESurferMood::Ride)
	{
		// Carried along on the crest, then dropped off the back.
		S.Pos += S.Vel * Dt;
		const float Floor = Ground(S.Flat(), S.Pos.Z);
		const float Up = 165.f * FMath::Sin(FMath::Clamp(S.MoodTime / FMath::Max(S.RideSide, 0.1f), 0.f, 1.f) * PI * 0.62f + 0.3f);
		S.Pos.Z = Floor + FMath::Max(Up, 0.f);
		Play(S, ESurferClip::Ride);
		if (S.MoodTime >= S.RideSide)
		{
			S.Vel = FVector(S.Vel.X * 0.55f, S.Vel.Y * 0.55f, 260.f);
			S.SpinSpeed = Dice.FRandRange(-300.f, 300.f);
			SetMood(S, ESurferMood::Fly);
			Play(S, ESurferClip::Slide, 1.f, true);
			Round->Noise("Slide", S.Pos);
		}
		return;
	}
	if (S.Mood == ESurferMood::Slide)
	{
		const FVector2f V(S.Vel.X, S.Vel.Y);
		const float Speed = V.Size();
		const float Left = FMath::Max(Speed - 1500.f * Dt, 0.f);
		S.Vel = Speed > 1.f ? S.Vel * (Left / Speed) : FVector::ZeroVector;
		S.Pos.X += S.Vel.X * Dt; S.Pos.Y += S.Vel.Y * Dt;
		S.Pos.Z = Ground(S.Flat(), S.Pos.Z);
		Play(S, ESurferClip::Slide);
		if (Left <= 0.f && Now >= S.StopUntil) SetMood(S, ESurferMood::GetUp);
		return;
	}
	if (S.Mood == ESurferMood::GetUp)
	{
		Play(S, ESurferClip::GetUp, 1.6f);
		if (S.MoodTime > 0.42f)
		{
			S.Along = R.Closest(S.Flat(), S.Along, 45.f);
			SetMood(S, Now < S.AngryUntil ? ESurferMood::Chase : ESurferMood::GoHome);
		}
		return;
	}
	if (Now < S.StopUntil) { if (Now >= S.FrozenUntil) Play(S, S.StopClip); else S.ClipRate = 0.f; return; }

	const float Pace = S.Info->Speed * 100.f * SpeedScale * (Now < S.SlowUntil ? 1.f - S.Slow : 1.f);
	const auto Face = [&](const FVector2f& D, float Rate)
	{
		if (D.IsNearlyZero()) return;
		const float Want = FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X));
		S.Yaw += FMath::FindDeltaAngleDegrees(S.Yaw, Want) * FMath::Min(Rate * Dt, 1.f);
	};
	// Room between surfers. Everyone gives way a little, so a crowd flows instead of stacking.
	FVector2f Away = FVector2f::ZeroVector;
	Near(S.Flat(), Personal, [&](FSurfer& O)
	{
		if (O.Id == S.Id) return;
		FVector2f D = S.Flat() - O.Flat();
		const float L = D.Size();
		if (L < 1.f) D = FVector2f((S.Id * 7919) % 13 - 6.f, (S.Id * 104729) % 13 - 6.f);
		Away += D.GetSafeNormal() * (1.f - L / Personal);
	});
	Away = Away.GetClampedToMaxSize(1.6f) * 210.f;
	const auto Step = [&](const FVector2f& V)
	{
		S.Pos.X += V.X * Dt; S.Pos.Y += V.Y * Dt;
		const float Floor = Ground(S.Flat(), S.Pos.Z);
		S.Pos.Z = FMath::FInterpTo(S.Pos.Z, Floor, Dt, 16.f);
	};
	const auto WalkRate = [&](float V) { return FMath::Clamp(V / 400.f, 0.25f, 1.6f); };

	// ---- after the car
	if (Car && S.Info->CarDamage > 0.f && (S.Mood == ESurferMood::Chase || Now < S.AngryUntil))
	{
		const FVector2f C(Car->GetActorLocation().X, Car->GetActorLocation().Y);
		const FVector2f To = C - S.Flat();
		const float Far = To.Size();
		if (Now < S.AngryUntil && Far < Round->Rule("AggroLeash") * 100.f)
		{
			if (S.Mood != ESurferMood::Chase) { SetMood(S, ESurferMood::Chase); S.Tower = INDEX_NONE; }
			const float Reach = S.Info->AttackRange * 100.f + 110.f;
			Face(To, 9.f);
			if (S.bSwinging || (Far < Reach && Now >= S.NextAttack)) { Swing(S, Dt, true); Step(Away); return; }
			if (Far < Reach * 0.85f) { Play(S, ESurferClip::Idle); Step(Away); }
			else { Play(S, ESurferClip::Run, WalkRate(Pace) * 1.1f); Step(To.GetSafeNormal() * Pace + Away); }
			return;
		}
		S.Along = R.Closest(S.Flat(), S.Along, 60.f);
		SetMood(S, ESurferMood::GoHome);
	}

	// ---- at the tank
	if (S.Mood == ESurferMood::HitTank)
	{
		const float A = S.TankSlot % 1000 * (SlotWidth / TankRing), Ring = TankRing + S.TankSlot / 1000 * 125.f;
		const FVector2f Spot = Map->Tank + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Ring;
		const FVector2f To = Spot - S.Flat();
		if (To.Size() > 60.f && !S.bSwinging) { Face(To, 8.f); Play(S, ESurferClip::Run, WalkRate(Pace)); Step(To.GetSafeNormal() * FMath::Min(Pace, To.Size() * 6.f) + Away * 0.5f); return; }
		Face(Map->Tank - S.Flat(), 8.f);
		if (S.bSwinging || Now >= S.NextAttack) Swing(S, Dt, false); else Play(S, ESurferClip::Idle);
		return;
	}

	// ---- at a tower
	if (S.Mood == ESurferMood::HitTower)
	{
		ATowerActor* T = Round->Tower(S.Tower);
		if (!T || T->IsKnockedOut()) { S.Tower = INDEX_NONE; S.Along = R.Closest(S.Flat(), S.Along, 40.f); SetMood(S, ESurferMood::GoHome); return; }
		const FVector2f To = FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y) - S.Flat();
		if (To.Size() > 520.f && !S.bSwinging) { Face(To, 8.f); Play(S, ESurferClip::Run, WalkRate(Pace)); Step(To.GetSafeNormal() * Pace + Away); return; }
		Face(To, 8.f);
		if (S.bSwinging || Now >= S.NextAttack) Swing(S, Dt, false); else { Play(S, ESurferClip::Idle); Step(Away); }
		return;
	}

	// ---- back to the road
	if (S.Mood == ESurferMood::GoHome)
	{
		const FVector2f Spot = R.At(S.Along + 1.5f, FMath::Clamp(S.WantOff, -300.f, 300.f));
		const FVector2f To = Spot - S.Flat();
		if (To.Size() < 260.f)
		{
			S.Off = FVector2f::DotProduct(S.Flat() - R.At(S.Along), R.Side[FMath::Clamp(FMath::RoundToInt(S.Along), 0, R.Side.Num() - 1)]);
			SetMood(S, ESurferMood::Walk);
		}
		else { Face(To, 8.f); Play(S, ESurferClip::Run, WalkRate(Pace)); Step(To.GetSafeNormal() * Pace + Away); return; }
	}

	// ---- along the road
	if (S.Info->TowerAttackChance > 0.f)
	{
		const int32 T = Round->TowerBeside(S.Road, S.Along);
		if (T != INDEX_NONE && T != S.CheckedTower)
		{
			S.CheckedTower = T;
			if (Dice.FRand() < S.Info->TowerAttackChance) { S.Tower = T; SetMood(S, ESurferMood::HitTower); return; }
		}
	}
	const FVector2f F = R.Forward(S.Along), Side(-F.Y, F.X);
	S.Along += (Pace + FVector2f::DotProduct(Away, F) * 0.6f) * Dt / 100.f;
	S.Off = FMath::Clamp(S.Off + (FVector2f::DotProduct(Away, Side) + (S.WantOff - S.Off) * 0.25f) * Dt, -LaneHalf, LaneHalf);
	if (S.Along >= R.Length() - 3.f || FVector2f::Distance(S.Flat(), Map->Tank) < TankRing + 260.f) { PickTankSlot(S); SetMood(S, ESurferMood::HitTank); return; }
	const FVector2f Spot = R.At(S.Along, S.Off);
	const FVector2f D = Spot - S.Flat();
	Step(D / FMath::Max(Dt, 0.001f) * FMath::Min(12.f * Dt, 1.f));
	Face(F + D * 0.002f, 7.f);
	Play(S, ESurferClip::Run, WalkRate(Pace));
}

void ACrowd::PickTankSlot(FSurfer& S)
{
	if (S.TankSlot != INDEX_NONE) return;
	const FVector2f D = S.Flat() - Map->Tank;
	const int32 PerRing = FMath::FloorToInt(2.f * PI * TankRing / SlotWidth);
	const int32 Home = FMath::RoundToInt(FMath::Fmod(FMath::Atan2(D.Y, D.X) + 2.f * PI, 2.f * PI) * TankRing / SlotWidth);
	for (int32 Ring = 0; Ring < 4; ++Ring) for (int32 k = 0; k < 28; ++k)
	{
		const int32 Slot = ((Home + (k % 2 ? 1 : -1) * ((k + 1) / 2)) % PerRing + PerRing) % PerRing;
		// Leave the garage doors free, front and back.
		const float A = Slot * SlotWidth / TankRing;
		if (FMath::Abs(FMath::Cos(A)) < 0.36f) continue;
		const int32 Id = Ring * 1000 + Slot;
		if (TakenSlots.Contains(Id)) continue;
		TakenSlots.Add(Id);
		S.TankSlot = Id;
		return;
	}
	S.TankSlot = 4000 + Home % PerRing;
}

void ACrowd::Swing(FSurfer& S, float Dt, bool bAtCar)
{
	if (!S.bSwinging)
	{
		if (bAtCar && Swinging >= FMath::RoundToInt(Round->Rule("CarHitLimit"))) { Play(S, ESurferClip::Idle); return; }
		S.bSwinging = true; S.bSwingAtCar = bAtCar; S.SwingTime = 0.f;
		if (bAtCar) ++Swinging;
		Play(S, ESurferClip::Attack, 1.f, true);
	}
	const float Was = S.SwingTime;
	S.SwingTime += Dt;
	if (Was < SwingLands && S.SwingTime >= SwingLands)
	{
		if (S.bSwingAtCar) Round->SwingAtCar(S);
		else if (S.Mood == ESurferMood::HitTank) Round->HurtTank(S.Info->TankDamage * S.Hits, S.Pos);
		else if (S.Mood == ESurferMood::HitTower) Round->HurtTower(S.Tower, S.Info->TowerDamage * S.Hits);
	}
	const FClip& C = Clips[(int32)ESurferClip::Attack];
	const float Length = C.bReal ? FMath::Clamp((C.Count - 1) / C.Fps, 0.5f, S.Info->AttackSeconds) : 0.7f;
	if (S.SwingTime >= Length) { S.bSwinging = false; S.NextAttack = Now + FMath::Max(S.Info->AttackSeconds - Length, 0.05f); }
}

// ---------------------------------------------------------------- what happens to them

void ACrowd::SetMood(FSurfer& S, ESurferMood Mood)
{
	if (Mood != ESurferMood::HitTank && S.TankSlot != INDEX_NONE) { TakenSlots.Remove(S.TankSlot); S.TankSlot = INDEX_NONE; }
	S.Mood = Mood;
	S.MoodTime = 0.f;
	S.bSwinging = false;
}

void ACrowd::Play(FSurfer& S, ESurferClip Clip, float Rate, bool bRestart)
{
	if (Clip == ESurferClip::Run && Now < S.HotUntil && Clips[(int32)ESurferClip::HotFeet].bReal) { Clip = ESurferClip::HotFeet; Rate = 1.f; }
	S.ClipRate = Rate;
	if (S.Clip == Clip && !bRestart) return;
	S.LastClip = S.Clip; S.LastClipTime = S.ClipTime; S.ClipBlend = 0.f;
	S.Clip = Clip;
	S.ClipTime = Clips[(int32)Clip].bLoop ? S.Look * 1.7f : 0.f;
}

float ACrowd::Hurt(FSurfer& S, float Damage, const FDamageFrom& From)
{
	if (S.bDead || Damage <= 0.f) return 0.f;
	if (Now < S.FrozenUntil) Damage *= S.Brittle;
	const float Real = FMath::Min(S.Health, Damage);
	S.Health -= Real;
	if (Real > S.MaxHealth * 0.02f) S.Flash = 1.f;
	Round->SurferHurt(S, Real, From);
	if (From.IsCar() && Dice.FRand() < S.Info->TurnsOnCarChance) Anger(S);
	if (S.Health <= 0.001f) Beat(S, From);
	return Real;
}

void ACrowd::BlowToSea(FSurfer& S, float Along)
{
	if (S.TankSlot != INDEX_NONE) { TakenSlots.Remove(S.TankSlot); S.TankSlot = INDEX_NONE; }
	const FRoad& R = Map->Roads[S.Road];
	S.Along = Along; S.Tower = INDEX_NONE; S.AngryUntil = 0; S.bSwinging = false;
	const FVector2f P = R.At(Along, S.Off);
	S.Pos = FVector(P.X, P.Y, Ground(P, 1500.f) + 700.f);
	S.Was = S.Pos; S.Vel = FVector(0, 0, -200.f);
	SetMood(S, ESurferMood::Fly);
	Play(S, ESurferClip::WipeoutA, 1.f, true);
}

void ACrowd::Anger(FSurfer& S)
{
	if (S.Info->CarDamage > 0.f) S.AngryUntil = Now + Round->Rule("AggroSeconds");
}

void ACrowd::Beat(FSurfer& S, const FDamageFrom& From)
{
	S.bDead = true;
	--AliveCount;
	const bool bFrozen = Now < S.FrozenUntil;
	if (S.TankSlot != INDEX_NONE) { TakenSlots.Remove(S.TankSlot); S.TankSlot = INDEX_NONE; }
	// Off they go, away from whatever got them.
	FVector2f Dir = S.Flat() - Round->SourceOf(From);
	Dir = Dir.IsNearlyZero() ? FVector2f(1, 0) : Dir.GetSafeNormal();
	const float Kick = FMath::Max(FVector2f(S.Vel.X, S.Vel.Y).Size() * 0.8f, Dice.FRandRange(320.f, 620.f));
	S.Vel = !S.Kick.IsZero() ? S.Kick : FVector(Dir.X * Kick + Dice.FRandRange(-120.f, 120.f), Dir.Y * Kick + Dice.FRandRange(-120.f, 120.f), Dice.FRandRange(420.f, 720.f));
	S.Pos.Z += 10.f;
	S.SpinSpeed = Dice.FRandRange(260.f, 620.f) * (Dice.FRand() < 0.5f ? -1.f : 1.f);
	S.Mood = ESurferMood::Fly; S.MoodTime = 0.f; S.bSwinging = false;
	const bool bOwnEnd = S.EndClip != ESurferClip::Num && Clips[(int32)S.EndClip].bReal;
	if (bOwnEnd) S.SpinSpeed *= 0.4f;
	Play(S, bOwnEnd ? S.EndClip : (ESurferClip)((int32)ESurferClip::WipeoutA + Dice.RandRange(0, 2)), 1.f, true);
	if (Now < S.FlatUntil) S.MoodTime = GoneAfter; // a pancake doesn't fly, whoever pressed it shows the rest
	Round->SurferBeaten(S, From);
	if (bFrozen && S.ShatterShare > 0.f)
	{
		const FDamageFrom Ice{ S.FrozenBy, NAME_None };
		const float Blast = S.MaxHealth * S.ShatterShare;
		const FVector At = S.Pos;
		Round->IceBurst(At, S.ShatterRadius);
		S.ShatterShare = 0.f;
		for (FSurfer* O : Gather(FVector2f(At.X, At.Y), S.ShatterRadius * 100.f)) Hurt(*O, Blast, Ice);
	}
}

void ACrowd::Push(FSurfer& S, float Metres, const FVector2f& Direction, int32 ByTower)
{
	if (S.bDead || Now < S.PushRest || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Ride || S.Mood == ESurferMood::Held) return;
	const float P = Metres * S.Info->PushTaken;
	if (P <= 0.05f) return;
	S.PushRest = Now + Round->Rule("PushRestSeconds");
	const FVector2f D = Direction.IsNearlyZero() ? -Map->Roads[S.Road].Forward(S.Along) : Direction.GetSafeNormal();
	const float V = FMath::Sqrt(2.f * 1500.f * P * 100.f); // stops exactly P metres away
	S.Vel = FVector(D.X * V, D.Y * V, 0);
	SetMood(S, ESurferMood::Slide);
	Play(S, ESurferClip::Slide, 1.f, true);
	Round->Noise("Slide", S.Pos);
	if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
}

void ACrowd::Stop(FSurfer& S, float Seconds, bool bFrozen, int32 ByTower, bool bForce)
{
	if (S.bDead || (!bForce && Now < S.StopRest)) return;
	if (S.Info->bBoss && !bForce) Seconds *= 0.1f;
	S.StopUntil = FMath::Max(S.StopUntil, Now + Seconds);
	S.StopClip = ESurferClip::Hit;
	S.StopRest = S.StopUntil + Round->Rule("StunRestSeconds");
	S.bSwinging = false;
	if (bFrozen) { S.FrozenUntil = S.StopUntil; S.FrozenBy = ByTower; }
	if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
}

void ACrowd::Chill(FSurfer& S, float Share, float Seconds, int32 ByTower)
{
	if (S.bDead) return;
	Share = FMath::Min(Round->Rule("MostSlow"), Share * S.Info->SlowTaken);
	if (Now >= S.SlowUntil || Share >= S.Slow) { S.Slow = Share; S.SlowUntil = Now + Seconds; }
	if (ByTower != INDEX_NONE) { S.HeldBy = ByTower; S.HeldUntil = Now + 3.0; }
}

void ACrowd::KnockDown(FSurfer& S, const FVector& Speed)
{
	if (S.bDead || S.Mood == ESurferMood::Held) return;
	S.Vel = Speed;
	S.SpinSpeed = Dice.FRandRange(-240.f, 240.f);
	SetMood(S, ESurferMood::Fly);
	Play(S, ESurferClip::Slide, 1.f, true);
	Round->Noise("Slide", S.Pos);
}

bool ACrowd::Hold(FSurfer& S, float Seconds, ESurferClip Clip, bool bForce)
{
	if (S.bDead || S.Mood == ESurferMood::Held || S.Info->bBoss || S.Info->PushTaken < 0.2f || (!bForce && Now < S.StopRest)) return false;
	S.HoldUntil = Now + Seconds;
	S.StopRest = S.HoldUntil + Round->Rule("StunRestSeconds");
	S.HoldClip = Clip;
	S.Vel = FVector::ZeroVector;
	S.Spin = S.SpinSpeed = 0.f;
	SetMood(S, ESurferMood::Held);
	Play(S, Clip, 1.f, true);
	return true;
}

void ACrowd::LetGo(FSurfer& S, const FVector& Speed)
{
	if (S.bDead || S.Mood != ESurferMood::Held) return;
	S.Vel = Speed;
	SetMood(S, ESurferMood::Fly);
	Play(S, ESurferClip::Dropped, 1.f, true);
}

void ACrowd::StartRide(FSurfer& S, const FVector2f& Direction, float Seconds)
{
	if (S.bDead || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Ride || S.Mood == ESurferMood::Held || Now < S.PushRest) return;
	S.PushRest = Now + Round->Rule("PushRestSeconds");
	S.Vel = FVector(Direction.X, Direction.Y, 0);
	S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Direction.Y, Direction.X));
	SetMood(S, ESurferMood::Ride);
	S.RideSide = Seconds;
	Play(S, ESurferClip::Ride, 1.f, true);
}

void ACrowd::Celebrate()
{
	for (FSurfer& S : Surfers) if (!S.bDead) SetMood(S, ESurferMood::Cheer);
}

// ---------------------------------------------------------------- drawing

void ACrowd::Draw(float Dt)
{
	FVector Eye = FVector::ZeroVector;
	if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0)) Eye = Cam->GetCameraLocation();
	const bool bStill = GetWorld()->IsPaused();
	const auto Frame = [&](ESurferClip Clip, float Time)
	{
		const FClip& C = Clips[(int32)Clip];
		const float Last = FMath::Max(C.Count - 1.f, 0.f);
		const float T = Time * C.Fps;
		return C.Start + (C.bLoop ? FMath::Fmod(T, FMath::Max(Last, 1.f)) : FMath::Min(T, Last));
	};
	if (Looks.IsEmpty()) return;
	for (FLook& K : Looks) for (FInstancePool& P : K.Pools) P.Begin();
	Suit.Begin();
	static const FQuat Art(FRotator(0, -90, 0)); // the model faces +Y once it is in Unreal
	for (FSurfer& S : Surfers)
	{
		if (Now < S.FlatUntil) continue;
		if (!bStill)
		{
			S.ClipTime += Dt * (Now < S.FrozenUntil ? 0.f : S.ClipRate);
			S.LastClipTime += Dt;
			S.ClipBlend = FMath::Min(S.ClipBlend + Dt * 7.f, 1.f);
		}
		const FClip& C = Clips[(int32)S.Clip];
		FQuat Turn(FRotator(0, S.Yaw, 0));
		FVector At = S.Pos;
		// These clips turn around the middle of the body, the others stand on the ground.
		if (S.Clip >= ESurferClip::Spun && S.Clip <= ESurferClip::Blasted && C.bReal) At.Z += 85.f * S.Size;
		// Until a real clip exists for falling, tumble and lie down with the whole body.
		if (!C.bReal && S.Clip != ESurferClip::Run && S.Clip != ESurferClip::Idle && S.Clip != ESurferClip::Attack && S.Clip != ESurferClip::Cheer)
		{
			if (S.Mood == ESurferMood::Fly) { Turn = Turn * FQuat(FVector::RightVector, FMath::DegreesToRadians(S.Spin)); At.Z += 40.f; }
			else if (S.Mood == ESurferMood::Slide) { Turn = Turn * FQuat(FVector::RightVector, -1.35f); At.Z += 25.f; }
			else if (S.Mood == ESurferMood::GetUp) Turn = Turn * FQuat(FVector::RightVector, -1.35f * FMath::Clamp(1.f - S.MoodTime / 0.4f, 0.f, 1.f));
		}
		else if (S.Mood == ESurferMood::Fly) Turn = Turn * FQuat(FVector::UpVector, FMath::DegreesToRadians(S.Spin * 0.35f));
		const FTransform Tf(Turn * Art, At, FVector(S.Size));
		const FTransform Was(Turn * Art, bStill ? At : At - (S.Pos - S.Was), FVector(S.Size));

		const float Far = FVector::Dist(Eye, S.Pos);
		int32 L = Far < 1200.f ? 0 : Far < 3000.f ? 1 : Far < 6000.f ? 2 : 3;
		FInstancePool* Pools = Looks[FMath::Min(S.Model, Looks.Num() - 1)].Pools;
		while (L > 0 && !Pools[L].Mesh) --L;
		const float A = Frame(S.LastClip, S.LastClipTime), B = Frame(S.Clip, S.ClipTime);
		const float Fade = S.bDead ? FMath::Clamp((GoneAfter - S.MoodTime) * 5.f, 0.f, 1.f) : 1.f;
		const float Ice = Now < S.FrozenUntil ? 1.f : Now < S.SlowUntil ? 0.35f : 0.f;
		Pools[L].Add(Tf, Was, { A, B, S.ClipBlend, S.WasFrame, S.Flash, Ice, Now < S.WetUntil ? 1.f : 0.f, S.Look, Fade });
		if (S.Clip == ESurferClip::Stuffed) Suit.Add(Tf, Was, { A, B, S.ClipBlend, S.WasFrame, S.Flash, Ice, Now < S.WetUntil ? 1.f : 0.f, S.Look, Fade });
		S.WasFrame = B;
	}
	for (FLook& K : Looks) for (FInstancePool& P : K.Pools) P.End();
	Suit.End();
}
