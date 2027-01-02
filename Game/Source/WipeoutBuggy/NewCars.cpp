// The tower bonuses, favorite grounds and habits of the five newest cars, and the plain shapes for everything they leave lying around.
#include "NewCars.h"
#include "TowerSquares.h"
#include "Components/BoxComponent.h"

#if defined(WB_NEW_CARS)
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "GameData.h"
#include "HomeCars.h"
#include "NewCarLooks.h"
#include "PropArt.h"
#include "RaceRival.h"
#include "RoundGame.h"
#include "TowTower.h"
#include "TowerActor.h"
#include "Trucks.h"

namespace NewCars
{
	const FName Buggy("Buggy"), Moto("Motorcycle"), Monster("MonsterTruck"), Mower("Lawnmower"), Bumper("BumperCar"), Swan("SwanBoat"), Dragster("Dragster"), Limo("StretchLimo");
	const FLinearColor Rubber(.02f, .02f, .022f), Gold(1.f, .6f, .08f), Rope(.62f, .02f, .05f), Straw(.86f, .6f, .16f), Clippings(.16f, .5f, .08f);

	/** Numbers somebody changed in the F1 menu, by car and column. */
	static TMap<TPair<FName, FName>, float>& Changed() { static TMap<TPair<FName, FName>, float> Is; return Is; }
	static TPair<FName, FName> Key(FName Car, FName Column) { return { Car, Column }; }

	/** A straw hat on its way. Its owner stayed behind. */
	struct FHat { FVector At = FVector::ZeroVector, Speed = FVector::ZeroVector; float T = 0.f, Turn = 0.f; FLinearColor Band = FLinearColor::White; };
	struct FMark { FVector At = FVector::ZeroVector; float Yaw = 0.f; double Until = 0; };
	/** What a round remembers about its car. */
	struct FMemory
	{
		TMap<TWeakObjectPtr<ATowerActor>, double> Bouncy;
		TMap<TWeakObjectPtr<ATowerActor>, double> Delivered;
		TSet<TWeakObjectPtr<ATowerActor>> LongNecks;
		TArray<FMark> Marks;
		TArray<FHat> Hats;
		TWeakObjectPtr<ATowerActor> Vip;
		/** The buggy's: how close a tower has to be in m, and how much more its bar gets there. */
		float NeighborReach = 0.f, NeighborMore = 0.f;
		/** The monster truck's: how close a tower has to be in m, and what share of its damage it doesn't get there. */
		float GuardReach = 0.f, GuardLess = 0.f;
		FVector2f LastMark = FVector2f::ZeroVector;
		double NextLook = 0, NextChill = 0, NextBale = 0;
		float Drifted = 0.f;
	};
	static FMemory& Memory() { static FMemory Is; return Is; }

	static FName CarOf(const ARoundGame& Round) { return Round.Car() ? Round.Car()->Model().Name : NAME_None; }
	static FVector2f FlatOf(const FVector& V) { return FVector2f(V.X, V.Y); }
	static FVector FootOf(const ABuggyPawn& Car) { return Car.GetActorLocation() - Car.GetActorUpVector() * Car.Model().HullHeight; }
	static float Away(const ATowerActor& T, const FVector& At) { return FVector::Dist2D(T.GetActorLocation(), At) / 100.f; }
	static FName GroundName(EBuggyGround G)
	{
		switch (G)
		{
		case EBuggyGround::Dirt: return "Dirt";
		case EBuggyGround::Grass: return "Grass";
		case EBuggyGround::Sand: return "Sand";
		case EBuggyGround::Mud: return "Mud";
		case EBuggyGround::Water: return "Water";
		case EBuggyGround::Wood: return "Wood";
		default: return NAME_None;
		}
	}
	// ---- plain shapes, one instanced mesh for each kind, like the stand-ins in ShoreKit.cpp
	constexpr int32 Shapes = 4;
	const TCHAR* const ShapeNames[Shapes] = { TEXT("Cube"), TEXT("Cylinder"), TEXT("Cone"), TEXT("Sphere") };
	struct FBox { FInstancePool Pool; TWeakObjectPtr<UInstancedStaticMeshComponent> Mesh; };
	static FBox Boxes[Shapes];

	static void EnsureShapes(ARoundGame& Round)
	{
		if (!Round.Fx()) return;
		UMaterialInterface* Paint = nullptr;
		for (int32 ShapeIdx = 0; ShapeIdx < Shapes; ++ShapeIdx)
		{
			FBox& BoxEntry = Boxes[ShapeIdx];
			if (BoxEntry.Mesh.IsValid()) continue;
			BoxEntry = FBox();
			if (UStaticMesh* ShapeMesh = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), ShapeNames[ShapeIdx], ShapeNames[ShapeIdx])).TryLoad()))
			{
				if (!Paint) Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
				// The puffs' material takes a color for every single one.
				BoxEntry.Mesh = FInstancePool::Make(Round.Fx(), ShapeMesh, 5, true, false, 16, Paint);
			}
			BoxEntry.Pool.Mesh = BoxEntry.Mesh.Get();
		}
	}

	static FPropArt& EnsurePainted(ARoundGame& Round)
	{
		// The hay bale is painted in its points, so it's in the same list as the boards, which keeps that paint. Never deleted, because models can't be let go after the engine.
		static FPropArt& Painted = *new FPropArt;
		static TWeakObjectPtr<AActor> Holder;
		if (Round.Fx() && Holder.Get() != Round.Fx())
		{
			Holder = Round.Fx();
			Painted.Setup(Round.Fx(), TEXT("finale.json"));
		}
		return Painted;
	}
}

bool FNewCars::Is(FName Car) { return Car == NewCars::Mower || Car == NewCars::Bumper || Car == NewCars::Swan || Car == NewCars::Dragster || Car == NewCars::Limo || FHomeCars::Is(Car); }

float FNewCars::GroundBonus(FName Car, FName Ground, bool bDrift)
{
	if (!UsesGround(Car)) return 0.f;
	const FDataRow* R = FGameData::Get().Table("car_extras").Find(Car);
	if (!R || R->Name("FavoriteGround") != Ground) return 0.f;
	const FName For = R->Name("FavoriteFor");
	return For == "Both" || For == (bDrift ? FName("Drifts") : FName("Tricks")) ? FMath::Max(Num(Car, "FavoriteBoost") - 1.f, 0.f) : 0.f;
}

FString FNewCars::GroundText(FName Car)
{
	if (!UsesGround(Car)) return FString();
	const FDataRow* R = FGameData::Get().Table("car_extras").Find(Car);
	return R && Num(Car, "FavoriteBoost") > 1.f ? R->Text("GroundWhat") : FString();
}

float FNewCars::Usual(FName Car, FName Column)
{
	const FDataRow* R = FGameData::Get().Table("car_extras").Find(Car);
	return R ? R->Num(Column) : 0.f;
}
float FNewCars::Num(FName Car, FName Column)
{
	const auto& Map = NewCars::Changed();
	if (!Map.IsEmpty()) if (const float* V = Map.Find(NewCars::Key(Car, Column))) return *V;
	return Usual(Car, Column);
}
void FNewCars::Set(FName Car, FName Column, float To)
{
	// The usual value stays out of the list, so a changed table still counts.
	if (FMath::IsNearlyEqual(To, Usual(Car, Column), 1.e-4f)) NewCars::Changed().Remove(NewCars::Key(Car, Column));
	else NewCars::Changed().Add(NewCars::Key(Car, Column), To);
}

// ---------------------------------------------------------------- the round

void FNewCars::Reset(ARoundGame& Round)
{
	NewCars::Memory() = NewCars::FMemory();
	FNewCarMoves::Forget();
	FHomeCars::Reset();
	FTrucks::Reset();
	FTow::PutBack(Round);
	if (Round.Car()) Round.Car()->SetPace(1.f);
	const FName CarName = NewCars::CarOf(Round);
	const bool bHasNewTrick = FNewCarTrick::Knows(CarName);
	if (Round.Fx() && (Is(CarName) || bHasNewTrick))
	{
		NewCars::EnsureShapes(Round);
		if (bHasNewTrick) NewCars::EnsurePainted(Round);
	}
}

void FNewCars::Slip(ARoundGame& Round, const FTransform& From, const FVector& Velocity, float Speed, bool bGhost)
{
	ABuggyPawn* Car = Round.Car();
	if (!Car || NewCars::CarOf(Round) != NewCars::Dragster) return;
	ACrowd* C = Round.Crowd();
	const float SlipFrom = Num(NewCars::Dragster, "HabitValue"), SlipWide = Num(NewCars::Dragster, "HabitRadius"), Share = Num(NewCars::Dragster, "HabitHealthShare") * (bGhost ? SlipGhosts : 1.f);
	Speed = FMath::Abs(Speed) / 100.f;
	if (SlipWide <= 0.f || Speed <= SlipFrom || (bGhost && SlipGhosts <= 0.f)) return;
	const double Now = C->Clock();
	const FVector At = From.GetLocation(), Side = From.GetUnitAxis(EAxis::Y);
	const FTransform Inv(FRotator(0, From.Rotator().Yaw, 0), At);
	const FVector2f Box = Car->Model().Box * Car->GetSize();
	const float Hard = FMath::Min(Speed / FMath::Max(SlipFrom, 1.f), 2.f);
	int32 Sucked = 0;
	for (FSurfer* S : C->Gather(NewCars::FlatOf(At), Box.X + SlipWide * 100.f + 300.f))
	{
		const FVector L = Inv.InverseTransformPosition(S->Pos);
		// Beside the car, not ahead: whoever stands in its way gets run over as always. A ghost drives through them, so it takes those along too.
		if (S->Info->bBoss || C->InAir(*S) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Ride || S->Mood == ESurferMood::Held || Now < S->RammedUntil || L.X > Box.X || L.X < -Box.X - 200.f || (!bGhost && FMath::Abs(L.Y) < Box.Y + 40.f) || FMath::Abs(L.Y) > Box.Y + SlipWide * 100.f || FMath::Abs(L.Z) > 230.f) continue;
		S->RammedUntil = Now + 1.;
		C->Hurt(*S, S->MaxHealth * Share * Hard, { INDEX_NONE, "Trick" });
		if (Sucked++ < 5 && NewCars::Memory().Hats.Num() < 40)
		{
			static const FLinearColor Bands[] = { FLinearColor(.9f, .05f, .08f), FLinearColor(.02f, .25f, .8f), FLinearColor(.95f, .25f, .55f), FLinearColor(.05f, .5f, .3f) };
			NewCars::Memory().Hats.Add({ S->Pos + FVector(0, 0, 190), Velocity * .55 - Side * FMath::Sign(L.Y) * 160. + FVector(0, 0, 330 + 40 * (Sucked % 3)), 0.f, float(S->Id % 360), Bands[S->Id & 3] });
		}
		if (!S->bDead) C->KnockDown(*S, (Velocity * .5 - Side * FMath::Sign(L.Y) * 260. + FVector(0, 0, 330)) * SlipPull);
	}
	if (Sucked)
	{
		Round.Noise("LimoSweep", At, FMath::Min(.5f + Sucked * .08f, 1.f));
		Round.Fx()->Puff(At - Velocity.GetSafeNormal() * 350. + FVector(0, 0, 60), 120.f, FLinearColor(.9f, .95f, 1.f), .4f, .5f);
	}
}

void FNewCars::Advance(ARoundGame& Round, float Dt)
{
	ABuggyPawn* Car = Round.Car();
	if (!Car) return;
	const FName Name = NewCars::CarOf(Round);
	NewCars::FMemory& M = NewCars::Memory();
	const FBuggyState& B = Car->GetState();
	const FVector At = Car->GetActorLocation();
	ACrowd* C = Round.Crowd();
	const double Now = C->Clock();

	// ---- the favorite ground, while it slides. Counted together, so the boost bar isn't asked every frame
	if (B.bDrifting)
	{
		if (const float More = GroundBonus(Name, NewCars::GroundName(B.Ground), true); More > 0.f) M.Drifted += More * Car->Tuning().DriftBoostPerSecond * Car->GetBoostGain() * FMath::Clamp((FMath::Abs(B.SlipAngle) - 10.f) / 16.f, 0.f, 1.f) * Dt;
		if (M.Drifted > .01f) { Car->AddBoost(M.Drifted); M.Drifted = 0.f; }
	}
	// ---- the good neighbor. Towers ask at every hit, so the numbers are only looked up here
	const bool bNeighbor = Name == NewCars::Buggy;
	M.NeighborReach = bNeighbor ? Num(Name, "TowerBonusRadius") : 0.f;
	M.NeighborMore = bNeighbor ? Num(Name, "TowerBonusValue") : 0.f;
	// ---- the bodyguard, the same way
	const bool bGuard = Name == NewCars::Monster;
	M.GuardReach = bGuard ? Num(Name, "TowerBonusRadius") : 0.f;
	M.GuardLess = bGuard ? FMath::Clamp(Num(Name, "TowerBonusValue"), 0.f, 1.f) : 0.f;
	// ---- the motorcycle's delivery: race past a tower and it fires faster for a while
	{
		bool bLink = false;
		if (Name == NewCars::Moto)
		{
			const float Reach = Num(Name, "TowerBonusRadius"), Lasts = Num(Name, "TowerBonusSeconds");
			if (Reach > 0.f && Lasts > 0.f && B.Velocity.Size2D() >= 900.f)
				for (ATowerActor* T : Round.AllTowers())
				{
					if (T->IsKnockedOut() || NewCars::Away(*T, At) >= Reach) continue;
					const double* Was = M.Delivered.Find(T);
					if (!Was || *Was < Now)
					{
						bLink = true;
						if (Round.Fx()) Round.Fx()->Ring(T->GetActorLocation(), 460.f, NewCars::Gold, .4f);
					}
					M.Delivered.Add(T, Now + Lasts);
				}
		}
		for (auto It = M.Delivered.CreateIterator(); It; ++It)
			if (!It.Key().IsValid() || It.Key()->IsKnockedOut() || It.Value() < Now || Name != NewCars::Moto) { It.RemoveCurrent(); bLink = true; }
		if (bLink) Round.LinkTowers();
	}
	FTrucks::Advance(Round, *Car, Dt);
	FTow::Advance(Round);
	if (!Is(Name)) return;
	const float Reach = Num(Name, "TowerBonusRadius"), Value = Num(Name, "TowerBonusValue"), Lasts = Num(Name, "TowerBonusSeconds");

	if (FHomeCars::Is(Name)) FHomeCars::Advance(Round, *Car, Dt);
	else if (Name == NewCars::Bumper)
	{
		// ---- bouncy castle: touch a tower, and whoever comes to hit it flies back
		for (ATowerActor* T : Round.AllTowers())
		{
			if (T->IsKnockedOut()) continue;
			if (NewCars::Away(*T, At) < Reach + Car->Model().Box.X * .01f)
			{
				double& Until = M.Bouncy.FindOrAdd(T);
				if (Until < Now) { Round.Noise("CastleUp", T->GetActorLocation()); Round.Fx()->Ring(T->GetActorLocation(), 520.f, NewCars::Rope, .5f); }
				Until = Now + Lasts;
			}
			const double* Until = M.Bouncy.Find(T);
			if (!Until || *Until < Now) continue;
			const FVector2f Mid = NewCars::FlatOf(T->GetActorLocation());
			for (FSurfer* S : C->Gather(Mid, T->Girth() + 130.f))
			{
				if (C->InAir(*S) || S->Mood == ESurferMood::Slide || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Held || FMath::Abs(S->Pos.Z - T->GetActorLocation().Z) > 600.) continue;
				C->Push(*S, 6.f * Value, (S->Flat() - Mid).GetSafeNormal());
				if (S->Mood == ESurferMood::Slide) { Round.Noise("CastleBoing", S->Pos); Round.Fx()->Puff(S->Pos + FVector(0, 0, 80), 70.f, NewCars::Rope, .3f, .5f); }
			}
		}
		for (auto It = M.Bouncy.CreateIterator(); It; ++It) if (!It.Key().IsValid() || It.Value() < Now) It.RemoveCurrent();
	}
	else if (Name == NewCars::Swan)
	{
		// ---- the long neck. Towers are told when somebody comes or goes, a bit later on the way out, so nobody flickers at the edge
		if (Now >= M.NextLook)
		{
			M.NextLook = Now + .25;
			bool bNew = false;
			for (ATowerActor* T : Round.AllTowers()) { const bool bHad = M.LongNecks.Contains(T); bNew |= bHad != (NewCars::Away(*T, At) < Reach + (bHad ? 2.f : 0.f)); }
			if (bNew) Round.LinkTowers();
		}
	}
	else if (Name == NewCars::Dragster)
	{
		const float Speed = FMath::Abs(B.ForwardSpeed) / 100.f;
		const FVector2f Here = NewCars::FlatOf(At);
		// ---- the slipstream: whoever it passes closely at speed is sucked along behind it, and the hats go first
		for (NewCars::FHat& H : M.Hats) { H.T += Dt; H.Speed.Z -= 420. * Dt; H.Speed *= FMath::Exp(-.9f * Dt); H.At += H.Speed * Dt; }
		M.Hats.RemoveAll([](const NewCars::FHat& H) { return H.T > 1.6f; });
		if (!Round.Trick.IsOn()) Slip(Round, FTransform(FRotator(0, Car->GetActorRotation().Yaw, 0), At), B.Velocity, B.ForwardSpeed, false);
		// ---- burnt rubber: two black lines near towers, and nobody likes to walk through them
		if (B.GroundedWheels >= 2 && B.Ground != EBuggyGround::Water && Speed > 8.f && FVector2f::Distance(Here, M.LastMark) > 150.f
			&& Round.AllTowers().ContainsByPredicate([&At, Reach](const ATowerActor* T) { return NewCars::Away(*T, At) < Reach; }))
		{
			M.LastMark = Here;
			const FVector Back = Car->GetActorTransform().TransformPositionNoScale(FVector(Car->Model().Wheels[2].X, 0, 0));
			M.Marks.Add({ FVector(Back.X, Back.Y, NewCars::FootOf(*Car).Z), float(Car->GetActorRotation().Yaw), Now + Lasts });
			if (M.Marks.Num() > 160) M.Marks.RemoveAt(0);
		}
		M.Marks.RemoveAll([Now](const NewCars::FMark& X) { return X.Until < Now; });
		if (Now >= M.NextChill)
		{
			M.NextChill = Now + .2;
			for (const NewCars::FMark& X : M.Marks) C->Near(NewCars::FlatOf(X.At), 210.f, [C, &X, Value](FSurfer& S) { if (!C->InAir(S) && FMath::Abs(S.Pos.Z - X.At.Z) < 250.) C->Chill(S, Value, .5f); });
		}
	}
	else if (Name == NewCars::Limo)
	{
		// ---- the closest tower is a very important tower
		ATowerActor* Best = nullptr;
		for (ATowerActor* T : Round.AllTowers()) if (!T->IsKnockedOut() && NewCars::Away(*T, At) < Reach && (!Best || NewCars::Away(*T, At) < NewCars::Away(*Best, At))) Best = T;
		if (Best && M.Vip.Get() != Best) Round.Noise("VipRope", Best->GetActorLocation());
		M.Vip = Best;

		// ---- in a drift the back end swings out and clears the road
		if (bSweep && B.bDrifting && B.GroundedWheels >= 2)
		{
			const FTransform Inv(FRotator(0, Car->GetActorRotation().Yaw, 0), At);
			const FVector2f Box = Car->Model().Box * Car->GetSize();
			const FVector Side = Car->GetActorRightVector();
			int32 Swept = 0;
			for (FSurfer* S : C->Gather(NewCars::FlatOf(At), Box.X + 250.f))
			{
				const FVector L = Inv.InverseTransformPosition(S->Pos);
				// Only behind the middle, and only on the side it swings to: the slide goes the other way than the nose points.
				if (S->Info->bBoss || C->InAir(*S) || S->Mood == ESurferMood::Fly || S->Mood == ESurferMood::Held || Now < S->RammedUntil || L.X > 40.f || L.X < -Box.X - 160.f || L.Y * B.SlipAngle < 0.f || FMath::Abs(L.Y) > Box.Y + 190.f || FMath::Abs(L.Z) > 230.f) continue;
				S->RammedUntil = Now + .8;
				C->KnockDown(*S, (Side * FMath::Sign(L.Y) * 780. + B.Velocity * .3 + FVector(0, 0, 420)) * SweepPower);
				++Swept;
			}
			if (Swept) Round.Noise("LimoSweep", At, FMath::Min(.6f + Swept * .1f, 1.2f));
		}
	}
}

void FNewCars::Link(ARoundGame& Round)
{
	NewCars::FMemory& M = NewCars::Memory();
	const FName CarName = NewCars::CarOf(Round);
	const bool bSwan = CarName == NewCars::Swan;
	TSet<TWeakObjectPtr<ATowerActor>> Near;
	if (bSwan)
		for (ATowerActor* T : Round.AllTowers())
		{
			if (NewCars::Away(*T, Round.Car()->GetActorLocation()) >= Num(NewCars::Swan, "TowerBonusRadius") + (M.LongNecks.Contains(T) ? 2.f : 0.f)) continue;
			T->Reach *= 1.f + Num(NewCars::Swan, "TowerBonusValue");
			Near.Add(T);
		}
	M.LongNecks = MoveTemp(Near);
	if (CarName == NewCars::Moto && Round.Crowd() && M.Delivered.Num())
	{
		const double Now = Round.Crowd()->Clock();
		const float More = FMath::Max(Num(NewCars::Moto, "TowerBonusValue"), 0.f);
		if (More > 0.f)
			for (ATowerActor* T : Round.AllTowers())
				if (const double* Until = M.Delivered.Find(T); Until && *Until >= Now && !T->IsKnockedOut()) T->Rate *= 1.f + More;
	}
}

float FNewCars::Worth(const ARoundGame& Round, const FDamageFrom& From)
{
	if (From.IsCar() || NewCars::CarOf(Round) != NewCars::Limo) return 1.f;
	const ATowerActor* Vip = NewCars::Memory().Vip.Get();
	return Vip && Vip == Round.Tower(From.Tower) ? 1.f + Num(NewCars::Limo, "TowerBonusValue") : 1.f;
}

float FNewCars::BarSpeed(const ARoundGame& Round, const ATowerActor& Tower)
{
	const NewCars::FMemory& M = NewCars::Memory();
	return M.NeighborReach > 0.f && Round.Car() && NewCars::Away(Tower, Round.Car()->GetActorLocation()) < M.NeighborReach ? 1.f + M.NeighborMore : 1.f;
}

float FNewCars::Guarded(const ARoundGame& Round, const ATowerActor& Tower)
{
	const NewCars::FMemory& M = NewCars::Memory();
	return M.GuardReach > 0.f && Round.Car() && NewCars::Away(Tower, Round.Car()->GetActorLocation()) < M.GuardReach ? 1.f - M.GuardLess : 1.f;
}

void FNewCars::Beaten(ARoundGame& Round, const FSurfer& S, const FDamageFrom& From)
{
	// Whoever the mower runs over ends up in the bag, or at least their things do.
	if (NewCars::CarOf(Round) != NewCars::Mower || !From.IsCar() || (From.Weapon != "Ram" && From.Weapon != "Trick" && From.Weapon != "SawWheels")) return;
	// Mown down by the wheels or the front: a hay bale rolls out at the side. The trick makes its own.
	if (const float Every = Num(NewCars::Mower, "HabitValue"); Every > 0.f && From.Weapon != "Trick" && Round.Crowd()->Clock() >= NewCars::Memory().NextBale && DropBale(Round)) NewCars::Memory().NextBale = Round.Crowd()->Clock() + Every;
	if (From.Weapon == "SawWheels") return;
	FNewCarMoves& Looks = FNewCarMoves::Get();
	Looks.Bag += 1.f / FMath::Max(BagHolds, 1.f);
	Round.Fx()->Burst(S.Pos + FVector(0, 0, 40), 6, .5f, NewCars::Clippings, NewCars::Straw);
	if (Looks.Bag < 1.f) return;
	Looks.Bag = 0.f; Looks.Burp = 1.f;
	const FVector Mouth = Round.Car()->GetBody()->GetComponentTransform().TransformPosition(FVector(0, -105, 162));
	Round.Fx()->Burst(Mouth, 26, .9f, NewCars::Clippings, NewCars::Straw);
	Round.Noise("MowerBurp", Mouth);
}

float FNewCars::Landed(ARoundGame& Round, const FBuggyLanding& L, float Earned)
{
	if (!Round.Car() || Earned <= 0.f || !L.bClean) return 0.f;
	const float More = Earned * GroundBonus(Round.Car()->Model().Name, NewCars::GroundName(Round.Car()->GetState().Ground), false);
	if (More > 0.f) Round.Car()->AddBoost(More);
	return More;
}

void FNewCars::Bounced(ABuggyPawn& Car, const FVector2f& From, float Speed)
{
	FNewCarMoves& Looks = FNewCarMoves::Get();
	Looks.BumpFrom = From.GetSafeNormal(); Looks.Bump = 0.f;
	Car.Shake(FMath::Clamp(Speed / 40.f, .1f, .5f));
}

FString FNewCars::Say(const ARoundGame* Round)
{
	if (!Round || !Round->Car()) return FString();
	const FName Name = NewCars::CarOf(*Round), Ground = NewCars::GroundName(Round->Car()->GetState().Ground);
	const FDataRow* R = FGameData::Get().Table("car_extras").Find(Name);
	return !R || Ground.IsNone() ? FString(TEXT("in the air")) : FString::Printf(TEXT("%s%s"), *Ground.ToString(), UsesGround(Name) && R->Name("FavoriteGround") == Ground ? TEXT(", its favorite") : TEXT(""));
}

void FNewCars::FillBag(float To) { FNewCarMoves& Looks = FNewCarMoves::Get(); if (To < Looks.Bag) Looks.Burp = 1.f; Looks.Bag = FMath::Clamp(To, 0.f, .99f); }
void FNewCars::TryBump(ARoundGame& Round, const FVector2f& From)
{
	if (!Round.Car()) return;
	Bounced(*Round.Car(), From, 12.f);
	Rang(Round);
}
void FNewCars::Rang(ARoundGame& Round)
{
	Round.Noise("BumperBoing", Round.Car()->GetActorLocation());
	if (FNewCarTrick* T = Round.Trick.IsOn() ? Round.Trick.Newer() : nullptr) T->Bumped(*Round.Car());
}
bool FNewCars::DropBale(ARoundGame& Round) { FNewCarTrick* T = Round.Trick.Newer(); return T && T->DropBale(Round); }

/** Called first by ABuggyPawn::HitBody. True when it bounced, so the car doesn't also slide along what it hit. */
bool ABuggyPawn::Bounce(const FVector& Away, const AActor* Off)
{
	if (Shape->Name != NewCars::Bumper || bHeld) return false;
	const FVector2f Wall = FVector2f(Away.X, Away.Y).GetSafeNormal();
	const float Now = GetWorld()->GetTimeSeconds();
	// How fast it was before the wall. By the time anybody hears about a hit, physics has already taken that speed away.
	// A rival isn't a wall: they drive too, so only the difference between the two counts. Off a wall the car would be thrown back from a rival right ahead at nearly its whole speed.
	const ARaceRival* Rival = Cast<ARaceRival>(Off);
	const FVector Their = Rival ? Rival->GetState().Velocity : FVector::ZeroVector, V = State.Velocity - Their;
	const float Into = -(float(V.X) * Wall.X + float(V.Y) * Wall.Y);
	// The ground and gentle slopes aren't walls. And one bump is one bump, however long they touch.
	if (Away.Z > .55 || Wall.IsNearlyZero() || Into < FNewCars::BounceFrom * 100.f || Now < BounceRest) return false;
	BounceRest = Now + .22f;
	const float Speed = V.Size2D();
	const FVector2f Back = (FVector2f(V.X, V.Y) + Wall * (2.f * Into)).GetSafeNormal() * Speed * (Rival ? FNewCars::RivalKeep : FNewCars::BounceKeep) + FVector2f(Their.X, Their.Y);
	Hull->SetPhysicsLinearVelocity(FVector(Back.X, Back.Y, FMath::Max(State.Velocity.Z, 60.)));
	// The nose comes round to the new way, or at least half of it when it hit head-on. Backwards is fine too, it's a bumper car.
	const FVector Nose = GetActorForwardVector();
	const float Turn = FMath::FindDeltaAngleDegrees(FMath::RadiansToDegrees(FMath::Atan2(Nose.Y, Nose.X)), FMath::RadiansToDegrees(FMath::Atan2(Back.Y, Back.X)));
	Hull->SetPhysicsAngularVelocityInRadians(FVector(0, 0, FMath::Clamp(FMath::DegreesToRadians(Turn) * 2.2f, -4.5f, 4.5f) * FNewCars::BounceTurn));
	const FVector From = GetActorRotation().UnrotateVector(-Away);
	FNewCars::Bounced(*this, FVector2f(From.X, From.Y), Speed / 100.f);
	OnBounced.Broadcast(Speed / 100.f);
	return true;
}

// ---------------------------------------------------------------- showing it

void FNewCars::Shape(const TCHAR* Which, const FLinearColor& Color, const FTransform& At, const FVector& Size, float Glow)
{
	for (int32 i = 0; i < NewCars::Shapes; ++i)
		if (FCString::Strcmp(NewCars::ShapeNames[i], Which) == 0) NewCars::Boxes[i].Pool.Add(FTransform(At.GetRotation(), At.GetLocation(), At.GetScale3D() * Size / 100.), { Color.R, Color.G, Color.B, Glow, 1.f });
}

void FNewCars::Draw(ARoundGame& Round, FPropArt& Art)
{
	FTow::Draw(Round);
	TowerSquares::DrawGround(Round);
	const FName Name = NewCars::CarOf(Round);
	FNewCarTrick* Trick = Round.Trick.Newer();
	const bool bNeeded = Is(Name) || Trick;
	if (!Round.Fx() || (!bNeeded && !NewCars::Boxes[0].Mesh.IsValid())) return;
	NewCars::EnsureShapes(Round);
	for (int32 i = 0; i < NewCars::Shapes; ++i) NewCars::Boxes[i].Pool.Begin();
	if (Trick)
	{
		FPropArt& Painted = NewCars::EnsurePainted(Round);
		Painted.Begin();
		Trick->Draw(Round, Art, Painted);
		Painted.End();
	}

	const NewCars::FMemory& M = NewCars::Memory();
	const double Now = Round.Crowd()->Clock();
	for (const NewCars::FMark& X : M.Marks)
	{
		// They get thinner at the end instead of vanishing all at once.
		const float Left = FMath::Clamp(float(X.Until - Now), 0.f, 1.f), Track = Round.Car() ? FMath::Abs(Round.Car()->Model().Wheels[2].Y) : 100.f;
		const FRotator Turn(0, X.Yaw, 0);
		for (const float Side : { -Track, Track }) Shape(TEXT("Cube"), NewCars::Rubber, FTransform(Turn, X.At + Turn.RotateVector(FVector(0, Side, 1.5))), FVector(165, 40.f * Left, 2));
	}
	if (Name == NewCars::Dragster) for (const NewCars::FHat& H : M.Hats)
	{
		const FTransform Its(FRotator(25.f * FMath::Sin(H.T * 9.f + H.Turn), H.Turn + H.T * 700.f, 0), H.At);
		const float Big = FMath::Clamp((1.6f - H.T) * 4.f, 0.f, 1.f);
		Shape(TEXT("Cylinder"), NewCars::Straw, Its, FVector(95, 95, 4) * Big);
		Shape(TEXT("Cylinder"), H.Band, FTransform(Its.GetRotation(), Its.TransformPosition(FVector(0, 0, 7 * Big))), FVector(52, 52, 12) * Big);
		Shape(TEXT("Sphere"), NewCars::Straw, FTransform(Its.GetRotation(), Its.TransformPosition(FVector(0, 0, 14 * Big))), FVector(48, 48, 34) * Big);
	}
	if (const ATowerActor* T = M.Vip.Get(); T && Name == NewCars::Limo)
	{
		constexpr int32 Posts = 8;
		const FVector Mid = T->GetActorLocation();
		FVector Before = FVector::ZeroVector;
		for (int32 i = 0; i <= Posts; ++i)
		{
			const float A = 2.f * PI * i / Posts;
			FVector P = Mid + FVector(FMath::Cos(A), FMath::Sin(A), 0) * 560.;
			P.Z = Round.Crowd()->Ground(NewCars::FlatOf(P), Mid.Z);
			const FVector Top = P + FVector(0, 0, 120);
			if (i < Posts) { Shape(TEXT("Cylinder"), NewCars::Gold, FTransform(P + FVector(0, 0, 60)), FVector(12, 12, 120), .4f); Shape(TEXT("Sphere"), NewCars::Gold, FTransform(Top), FVector(24), .6f); }
			if (i) // the rope hangs a little
			{
				const FVector Low = (Before + Top) * .5 - FVector(0, 0, 34);
				for (const TPair<FVector, FVector>& L : { TPair<FVector, FVector>(Before, Low), TPair<FVector, FVector>(Low, Top) }) Shape(TEXT("Cylinder"), NewCars::Rope, FTransform(FQuat::FindBetweenVectors(FVector::UpVector, L.Value - L.Key), (L.Key + L.Value) * .5), FVector(13, 13, (L.Value - L.Key).Size()));
			}
			Before = Top;
		}
	}
	for (const TPair<TWeakObjectPtr<ATowerActor>, double>& T : M.Bouncy)
		if (const ATowerActor* Is = T.Key.Get(); Is && T.Value > Now)
		{
			// A rubber ring around its foot that wobbles.
			constexpr int32 Bits = 14;
			const float Wobble = 1.f + .04f * FMath::Sin(float(Now) * 9.f);
			for (int32 i = 0; i < Bits; ++i) { const float A = 360.f * i / Bits; Shape(TEXT("Sphere"), i % 2 ? NewCars::Rope : FLinearColor(1.f, .75f, .1f), FTransform(FRotator(0, A, 0), Is->GetActorLocation() + FRotator(0, A, 0).RotateVector(FVector(430.f * Wobble, 0, 40))), FVector(110, 210, 110)); }
		}
	if (FNewCarTry::bGhost && Round.Car())
	{
		const FName Ghost(*(TEXT("Ghost_") + Name.ToString()));
		if (Art.Has(Ghost)) Art.Put(Ghost, FTransform(FPropArt::Facing(Round.Car()->GetActorRotation().Yaw), NewCars::FootOf(*Round.Car()) - Round.Car()->GetActorForwardVector() * 700.), "Ghost_Drift", float(Now));
	}
	for (NewCars::FBox& B : NewCars::Boxes) B.Pool.End();
}
#endif
