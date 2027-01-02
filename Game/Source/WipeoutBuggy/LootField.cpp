#include "LootField.h"
#include "PhoneHeat.h"
#include "PhoneSleep.h"
#include "PhoneUnseen.h"
#include "ViewCull.h"
#include "CalmScreen.h"
#include "Endless.h"
#include "MapActors.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Engine/TargetPoint.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "MapTrick.h"
#include "Misc/ScopeExit.h"
#include "Newcomers.h"
#include "RoundGame.h"
#include "Surprises.h"

namespace
{
	constexpr float FallSeconds = 0.95f, FallFrom = 5200.f, LeaveSeconds = 0.7f;
	/** Two chests closer than this look like one standing on the other, and you'd open both at once. */
	constexpr double ChestRoom = 450.;
	const FLinearColor LootPurple(0.45f, 0.13f, 1.f), LootGold(1.f, 0.7f, 0.12f);
}

float FChest::InAir() const { return Hops > 0.f ? Hops : FallSeconds; }

ALootField::ALootField() { RootComponent = CreateDefaultSubobject<USceneComponent>("Root"); }
double ALootField::Now() const { return Round->Crowd()->Clock(); }

void ALootField::Setup(ARoundGame* InRound)
{
	Round = InRound;
	Dice.Initialize(int32(uint32(Round->Seed()) * 13u + 5u));
	CarGround.Load(Round->MapName()); SeenWater = -1e9f;
	for (TActorIterator<ADriveMap> It(GetWorld()); It; ++It) { BorderLow = FVector2f(It->PlayMin.X, It->PlayMin.Y); BorderHigh = FVector2f(It->PlayMax.X, It->PlayMax.Y); }
	ReadPlaces();
}

void ALootField::ReadPlaces()
{
	// The table says where they stand. harness/ChestTests.cpp drives a new buggy at every one of its spots.
	Places.Reset(); Hard.Reset();
	const FDataTableFile& Table = FGameData::Get().Table("map_loot_spots");
	const FName Here = ADriveMap::NameOf(GetWorld());
	const bool bTable = Table.Columns.Contains("Z") && Table.Rows.ContainsByPredicate([Here](const FDataRow& R) { return R.Name("Map") == Here; });
	ON_SCOPE_EXIT
	{
		for (FTransform& P : Places)
		{
			const float D = DropAround(P.GetLocation()); Hard.Add(D > 0.6f); UE_LOG(LogTemp, Display, TEXT("Loot spot at %.0f, %.0f, height %.1f: %.0f%% of the ways lead to an edge%s"), P.GetLocation().X / 100, -P.GetLocation().Y / 100, P.GetLocation().Z / 100, D * 100, D > 0.6f ? TEXT(", golden") : TEXT(""));
			// The markers hang a little over the ground, where the painted chests used to be. A real one stands on it. Those that hang high up on purpose stay there.
			FHitResult Hit;
			const FVector At = P.GetLocation();
			if (GetWorld()->LineTraceSingleByObjectType(Hit, At + FVector(0, 0, 30), At - FVector(0, 0, 200), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(LootSpot), true)) && !Hit.bStartPenetrating) P.SetLocation(Hit.ImpactPoint);
		}
	};
	if (!bTable) for (TActorIterator<ATargetPoint> It(GetWorld()); It; ++It) if (It->Tags.Num() && It->Tags[0] == "Loot") Places.Add(It->GetActorTransform());
	if (Places.Num()) return;
	for (const FDataRow& R : Table.Rows)
	{
		if (R.Name("Map") != Here) continue;
		const FVector2f P = ToGame(R.Num("X"), R.Num("Y"));
		Places.Add(FTransform(FVector(P.X, P.Y, bTable ? R.Num("Z") * 100.f : Round->Arms()->Floor(P, 9000.f))));
	}
}

float ALootField::DropAround(const FVector& At) const
{
	// Walk away from the spot in 16 directions: how many end at an edge, like that of a roof or a cliff, or in the sea? A slope you can drive up doesn't count.
	int32 Edges = 0;
	const double Water = ADriveMap::WaterAt(GetWorld());
	for (int32 i = 0; i < 16; ++i)
	{
		const float A = i * PI / 8.f;
		double Last = At.Z;
		for (float R = 200.f; R <= 2000.f; R += 150.f)
		{
			const FVector P(At.X + FMath::Cos(A) * R, At.Y + FMath::Sin(A) * R, Last);
			FHitResult Hit;
			const bool bHit = GetWorld()->LineTraceSingleByObjectType(Hit, P + FVector(0, 0, 250), P - FVector(0, 0, 6000), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(LootSpot), true));
			if (!bHit || Hit.ImpactPoint.Z < Last - 230. || Hit.ImpactPoint.Z < Water) { ++Edges; break; }
			Last = Hit.ImpactPoint.Z;
		}
	}
	return Edges / 16.f;
}

void ALootField::Clear()
{
	if (Round) Dice.Initialize(int32(uint32(Round->Seed()) * 13u + 5u));
	Plan.Reset(); Boxes.Reset(); Signs.Reset(); Merges.Reset(); Rested.Reset(); PendingPreloads.Reset(); Picks.Reset();
	bPicking = bTook = bFull = false;
	Always = EFullPrize::None; Points = FullOnes = 0;
	TimeBefore = 0;
	Opened = Missed = Seen = EnemyDrops = MarkedDrops = MapDrops = Incoming = 0;
	RolledIn = -1; Rolled = ThrownOuts = 0;
}

int32 ALootField::MapCount(int32 Previous, int32 Count) const
{
	if (!bCarriers) return Count;
	const float Fraction = MapFraction();
	return FMath::RoundToInt((Previous + Count) * Fraction) - FMath::RoundToInt(Previous * Fraction);
}

void ALootField::PlanWave(int32 Count)
{
	// First, in case the round's clock has just started again. Otherwise the next KeepTime() moves this new plan back with the old chests, and every chest of the wave falls at once.
	KeepTime();
	Plan.Reset();
	const double T = Now();
	TArray<int32> Free;
	for (int32 i = 0; i < Places.Num(); ++i) if (!Boxes.ContainsByPredicate([&](const FChest& C) { return FVector::Dist2D(C.At, Places[i].GetLocation()) < ChestRoom; })) Free.Add(i);
	const int32 N = FMath::RoundToInt(Count * ChestScale);
	for (int32 i = 0; i < N && Free.Num(); ++i)
	{
		const int32 k = Dice.RandRange(0, Free.Num() - 1);
		Plan.Add({ T + Round->Rule("ChestFirstSecond") + i * Round->Rule("ChestEverySeconds"), Free[k] });
		Free.RemoveAtSwap(k);
	}
}

bool ALootField::IsFree(const FVector& At) const
{
	return !Boxes.ContainsByPredicate([&](const FChest& C) { return !C.bLeaving && FVector::Dist2D(C.At, At) < ChestRoom; });
}

FVector ALootField::Beside(const FVector& At) const
{
	if (IsFree(At)) return At;
	// First at about the same height, so a chest stays on its roof. If there's no such place, anywhere near.
	for (const double Step : { 150., 1e9 })
		for (int32 i = 0; i < 48; ++i)
		{
			const double A = i * PI / 8., R = ChestRoom * (1.05 + i / 16);
			FVector P(At.X + FMath::Cos(A) * R, At.Y + FMath::Sin(A) * R, At.Z);
			P.Z = Round->Arms()->Floor(FVector2f(P.X, P.Y), At.Z, true);
			if (FMath::Abs(P.Z - At.Z) < Step && IsFree(P)) return P;
		}
	return At;
}

float ALootField::Closest() const
{
	double Best = 1e12;
	for (int32 i = 0; i < Boxes.Num(); ++i) for (int32 k = 0; k < i; ++k) Best = FMath::Min(Best, FVector::DistSquared2D(Boxes[i].At, Boxes[k].At));
	return Boxes.Num() > 1 ? float(FMath::Sqrt(Best) / 100.) : 0.f;
}

void ALootField::LookAtWater() const
{
	const FWalkGrid& Grid = Round->Crowd()->Grid;
	if (!Grid.IsLoaded() || !CarGround.IsLoaded() || Grid.Water() == SeenWater) return;
	SeenWater = Grid.Water();
	CarGround.UseWater(SeenWater, [&Grid](const FVector2f& P) { return Grid.HeightAt(P); });
}

bool ALootField::IsEasy(const FVector2f& At) const
{
	// The water, and on the airport the plane, can be somewhere else now than when it was measured.
	const FWalkGrid& Grid = Round->Crowd()->Grid;
	if (!CarGround.IsOpen(At) || (Grid.IsLoaded() && Grid.Left(At) < 0.f)) return false;
	const float Room = FromBorder * 100.f;
	return At.X > BorderLow.X + Room && At.X < BorderHigh.X - Room && At.Y > BorderLow.Y + Room && At.Y < BorderHigh.Y - Room;
}

FVector ALootField::StarLanding(const FVector& Where, float PickupReach) const
{
	const FVector2f At(Where.X, Where.Y);
	if (!bLand || !CarGround.IsLoaded()) return Where;
	LookAtWater();
	const FWalkGrid& Grid = Round->Crowd()->Grid;
	// A star floats, so only ground that a car can wade to counts.
	const auto Gets = [&](const FVector2f& P) { return CarGround.CanDrive(P) && Grid.HeightAt(P) > Grid.Water() - 90.f; };
	if (FMath::Abs(Where.Z - Grid.HeightAt(At)) < FXpDrop::PickupHeight * .5f)
	{
		if (Gets(At)) return Where;
		for (int32 i = 0; i < 8; ++i) if (Gets(At + FVector2f(FMath::Cos(i * PI / 4.f), FMath::Sin(i * PI / 4.f)) * PickupReach * .7f)) return Where;
	}
	FVector2f Near;
	if (!CarGround.Nearest(At, Near, [this](const FVector2f& P) { return IsEasy(P); })) return Where;
	return FVector(Near.X, Near.Y, Round->Arms()->Floor(Near, Grid.HeightAt(Near) + 100.f, true));
}

FVector ALootField::Landing(const FVector& Where) const
{
	const FWalkGrid& Grid = Round->Crowd()->Grid;
	if (!bLand || !Grid.IsLoaded()) return Where;
	FVector2f At(Where.X, Where.Y);
	if (CarGround.IsLoaded())
	{
		LookAtWater();
		const auto Height = [&](const FVector2f& P) { return Round->Arms()->Floor(P, Grid.HeightAt(P) + 100.f, true); };
		// On a roof or under a bridge nobody knows whether a car gets there, so there it goes to the ground that was measured.
		if (IsEasy(At) && IsFree(Where) && FMath::Abs(Where.Z - Height(At)) < 150.) return Where;
		FVector2f Near;
		if (CarGround.Nearest(At, Near, [this](const FVector2f& P) { return IsEasy(P) && IsFree(FVector(P.X, P.Y, 0.)); }, .2f)) return FVector(Near.X, Near.Y, Height(Near));
	}
	// A map that hasn't been measured only knows where surfers walk.
	// Not beside the border: whoever fetches it at full speed would be off the map and put back.
	if (TActorIterator<ADriveMap> It(GetWorld()); It)
	{
		const double Room = FromBorder * 100.;
		At.X = float(FMath::Clamp(double(At.X), It->PlayMin.X + Room, FMath::Max(It->PlayMax.X - Room, It->PlayMin.X + Room)));
		At.Y = float(FMath::Clamp(double(At.Y), It->PlayMin.Y + Room, FMath::Max(It->PlayMax.Y - Room, It->PlayMin.Y + Room)));
	}
	// The grid knows from where a way leads to the tank, over dry ground that isn't steep.
	const bool bMoved = FVector2f::Distance(At, FVector2f(Where.X, Where.Y)) > 1.f;
	if (!bMoved && Grid.Left(At) >= 0.f) return Where; // also on a bridge above it
	FVector2f Near;
	if (!Grid.Nearest(At, LandReach, Near)) return Where;
	return FVector(Near.X, Near.Y, Round->Arms()->Floor(Near, Grid.HeightAt(Near) + 100.f, true));
}

float ALootField::HopPeak(const FVector& From, const FVector& To, bool* bFree) const
{
	const double Far = FVector::Dist2D(From, To);
	// A few metres are only a hop. A long one stays low enough to be seen from the car on its whole way.
	const float Low = Far < FChest::BigHop ? 90.f + float(Far) * .09f : FMath::Min(200.f + float(Far) * .15f, HopHigh * 100.f);
	if (bFree) *bFree = true;
	FCollisionQueryParams Ask(SCENE_QUERY_STAT(LootHop), false);
	if (Round && Round->Car()) Ask.AddIgnoredActor(Round->Car());
	FChest Try; Try.From = From; Try.At = To; Try.Hops = 1.f;
	constexpr int32 Parts = 12;
	constexpr double Ends = .07; // it stands on the ground there
	for (float High = Low; High < 4500.f; High = High * 1.3f + 60.f)
	{
		Try.Peak = High;
		bool bHits = false;
		for (int32 i = 0; i < Parts && !bHits; ++i)
		{
			const auto At = [&](int32 k) { return Try.OnArc(Ends + (1. - 2. * Ends) * k / Parts) + FVector(0, 0, 110); };
			FHitResult Hit;
			// Whoever was beaten inside of something only has to get out of it.
			bHits = GetWorld()->SweepSingleByChannel(Hit, At(i), At(i + 1), FQuat::Identity, ECC_Vehicle, FCollisionShape::MakeSphere(70.f), Ask) && !(Hit.bStartPenetrating && i < 2);
		}
		if (!bHits) return High;
	}
	if (bFree) *bFree = false;
	return FMath::Max(Low, 2300.f);
}

void ALootField::Drop(const FVector& Where, bool bJump, float CustomStay, bool bQuiet)
{
	// First, for the same reason as in PlanWave(): a chest born right after the clock started again was moved back with the old ones, and left at once.
	KeepTime();
	// The map's own spots have been checked. Everybody else's chest may have been lost in the sea, behind a fence or at the border.
	const FVector Lands = bJump ? Where : Landing(Where), At = bJump || !CarGround.IsLoaded() ? Beside(Lands) : Lands;
	if (!bJump) UE_LOG(LogTemp, Display, TEXT("CHEST: lost at %.0f %.0f %.0f, lies at %.0f %.0f %.0f"), Where.X, Where.Y, Where.Z, At.X, At.Y, At.Z);
	FChest C;
	C.At = At; C.Floor = At.Z; C.Born = Now(); C.bJump = bJump;
	const int32 Place = bJump ? Places.IndexOfByPredicate([&](const FTransform& P) { return FVector::Dist2D(P.GetLocation(), Where) < 50.; }) : INDEX_NONE;
	C.bGold = Hard.IsValidIndex(Place) && Hard[Place];
	C.Stay = StaySeconds > 0.f ? StaySeconds : CustomStay > 0.f ? CustomStay : Round->Rule("ChestSeconds");
	// Far from its owner it has to be seen going there, or it looks lost.
	if (const double Far = FVector::Dist2D(Where, At); !bJump && Far > 300.)
	{
		// Whoever went down in the sea loses it at the surface.
		C.From = FVector(Where.X, Where.Y, FMath::Max(Where.Z, ADriveMap::WaterAt(GetWorld())));
		C.Peak = HopPeak(C.From, C.At);
		C.Hops = Far < FChest::BigHop ? 0.45f + float(Far) / 2500.f : FMath::Clamp(0.8f + float(Far) / 5000.f, FallSeconds, 1.9f);
	}
	C.Until = C.Born + C.InAir() + C.Stay;
	if (const ABuggyPawn* Car = Round->Car()) C.Yaw = (Car->GetActorLocation() - At).Rotation().Yaw;
	Boxes.Add(C);
	++Seen;
	if (!bQuiet) Round->Noise2D("ChestAppear");
}

void ALootField::PutBack(const FVector& At, bool bJump, bool bGold, float Left, float Falls)
{
	KeepTime();
	FChest C;
	C.At = At; C.Floor = At.Z; C.bJump = bJump; C.bGold = bGold;
	// It was born before the save. Born right now, it would fall a second time.
	C.bLanded = Falls < 0.f;
	C.Born = Now() - (C.bLanded ? FallSeconds + 1.f : FMath::Clamp(Falls, 0.001f, FallSeconds));
	C.Stay = Left; C.Until = Now() + Left;
	if (const ABuggyPawn* Car = Round->Car()) C.Yaw = (Car->GetActorLocation() - At).Rotation().Yaw;
	Boxes.Add(C);
	++Seen;
}

void ALootField::DropAhead(bool bGold)
{
	const ABuggyPawn* Car = Round->Car();
	if (!Car) return;
	const FVector P = Car->GetActorLocation() + Car->GetActorForwardVector().GetSafeNormal2D() * (1800. + Car->GetState().Velocity.Size2D() * 1.1);
	Drop(FVector(P.X, P.Y, Round->Arms()->Floor(FVector2f(P.X, P.Y), Car->GetActorLocation().Z, true)), false);
	Boxes.Last().bGold = bGold;
}

void ALootField::DropTogether()
{
	const ABuggyPawn* Car = Round->Car();
	if (!Car) return;
	const FVector P = Car->GetActorLocation() + Car->GetActorForwardVector().GetSafeNormal2D() * 2500.;
	const FVector At(P.X, P.Y, Round->Arms()->Floor(FVector2f(P.X, P.Y), Car->GetActorLocation().Z));
	for (int32 i = 0; i < 3; ++i) Drop(At, false);
}

void ALootField::DropEverywhere() { for (const FTransform& P : Places) Drop(P.GetLocation(), true); }
float ALootField::SecondsLeft(const FChest& C) const { return FMath::Max(float(C.Until - Now()), 0.f); }

void ALootField::KeepTime()
{
	// The round's clock starts again whenever the crowd is cleared, and tests do that in the middle of a round.
	// Chests and their plan are timed by that clock. Left alone, a chest that had landed was suddenly born in the future,
	// its wobble grew without end, and it was drawn with a size and place that are no numbers at all.
	const double T = Now();
	if (T < TimeBefore)
	{
		const double Back = TimeBefore - T;
		for (FChest& B : Boxes) { B.Born -= Back; B.Until -= Back; }
		for (auto& P : Plan) P.At -= Back;
	}
	TimeBefore = T;
}

void ALootField::Advance(float Dt)
{
	if (FPhoneSleep::SleepIdle() && Boxes.IsEmpty() && Plan.IsEmpty() && Incoming == 0)
	{
		if (Round && Round->Arms())
		{
			if (float* HurryLoop = Round->Arms()->Loops.Find("chest_hurry_loop"); HurryLoop && *HurryLoop != 0.f) *HurryLoop = 0.f;
		}
		return;
	}
	KeepTime();
	const double T = Now();
	if (Incoming > 0 && !bPicking)
	{
		--Incoming;
		++Opened; FNewcomers::OpenedChest();
		Open(false);
		if (bPicking) return;
	}
	while (Plan.Num() && T >= Plan[0].At)
	{
		int32 P = Plan[0].Place;
		Plan.RemoveAt(0);
		if (!Places.IsValidIndex(P)) continue;
		if (!IsFree(Places[P].GetLocation()))
		{
			// Somebody lost a chest right here since the wave began: another spot takes this one.
			TArray<int32> Free;
			for (int32 i = 0; i < Places.Num(); ++i) if (IsFree(Places[i].GetLocation()) && !Plan.ContainsByPredicate([i](const FPlan& N) { return N.Place == i; })) Free.Add(i);
			if (Free.Num()) P = Free[Dice.RandRange(0, Free.Num() - 1)];
		}
		Drop(Places[P].GetLocation(), true);
		++MapDrops;
	}
	const ABuggyPawn* Car = Round->Car();
	const double Water = ADriveMap::WaterAt(GetWorld());
	for (FChest& B : Boxes)
	{
		if (B.bLanded && !B.bLeaving)
		{
			// A belt may take it along, but not to where nobody gets it.
			const FVector Was = B.At;
			const float Up = FMapTrick::Carry(B.At, Round->Crowd()->Grid, Dt);
			if (!B.bJump && bLand && IsEasy(FVector2f(Was.X, Was.Y)) && !IsEasy(FVector2f(B.At.X, B.At.Y))) B.At = Was; else B.Floor += Up;
		}
		B.At.Z = FMath::Max(B.Floor, Water);
	}
	if (!Car) return;
	ASurprises::Watch(Round, Boxes); // one of them may get up and run
	const FVector C = Car->GetActorLocation();
	AFxField* Fx = Round->Fx();
	const FChest* Closest = nullptr; double Best = 1e12;
	for (FChest& B : Boxes) if (B.bLanded && !B.bLeaving) if (const double D = FVector::DistSquared(B.At, C); D < Best) { Best = D; Closest = &B; }
	int32 Reached = INDEX_NONE;
	float Hurry = 0.f;
	for (int32 i = 0; i < Boxes.Num(); ++i)
	{
		FChest& B = Boxes[i];
		const float Age = float(T - B.Born), Left = float(B.Until - T);
		if (!B.bLanded && Age >= B.InAir())
		{
			B.bLanded = true;
			Round->Noise("LootDrop", B.At);
			Fx->Burst(B.At, 14, 0.9f, FLinearColor(0.7f, 0.5f, 0.3f), LootGold, 0.4f);
			Fx->Ring(B.At, 500.f, (FCalmScreen::bGoldChests || B.bGold) ? LootGold : LootPurple, 0.5f);
		}
		if (!B.bLanded) continue;
		// It keeps its eyes on you.
		const FVector To = C - B.At;
		if (!FPhoneSleep::SleepIdle() || To.SizeSquared2D() < 9000.0 * 9000.0)
			B.Yaw += FMath::FindDeltaAngleDegrees(B.Yaw, float(To.Rotation().Yaw)) * FMath::Min(Dt * 4.f, 1.f);
		if (&B == Closest)
		{
			if (Left < 10.f) Hurry = FMath::Clamp(1.4f - float(To.Size()) / 9000.f, 0.5f, 1.f);
			B.Clack += Dt;
			if (B.Clack > 4.f && Left >= 10.f) { B.Clack = 0.f; Round->Noise("LootIdle", B.At); }
		}
		if (!B.bLeaving && Left <= 0.f) { B.bLeaving = true; B.Until = T; ++Missed; Round->Noise("ChestGone", B.At); Fx->Foam(B.At + FVector(0, 0, 40), 1.f); }
		if (!B.bLeaving && !bPicking && Reached == INDEX_NONE && To.Size2D() < 500. + 60. * (Car->GetSize() - 1.f) && FMath::Abs(To.Z) < 420.) Reached = i;
	}
	Round->Arms()->Loops.FindOrAdd("chest_hurry_loop") = Hurry;
	if (Reached != INDEX_NONE && Boxes.IsValidIndex(Reached)) Touch(Reached);
	Boxes.RemoveAll([T](const FChest& B) { return B.bLeaving && T - B.Until > LeaveSeconds; });
}

void ALootField::Touch(int32 i)
{
	const FVector At = Boxes[i].At;
	const bool bGold = Boxes[i].bGold;
	Boxes.RemoveAt(i);
	++Opened; FNewcomers::OpenedChest();
	Round->Fx()->Confetti(At + FVector(0, 0, 80), bGold ? 90 : 40);
	Open(bGold);
}

void ALootField::Open(bool bGold, float Luck)
{
	if (!Round || Round->IsOver()) return;
	bOpenGold = bGold; OpenLuck = Luck; bTook = bFull = false;
	Signs.Reset();
	// Even with everything full, a merge can still be waiting.
	Merges = Round->Arms()->Load.CanMerge();
	// "Keep both" holds for a while: the same merge isn't asked again at the very next chest.
	Merges.RemoveAll([this, Now = Round->Arms()->Load.Clock, Rest = FLoadout::AskAgainAfter()](FName N) { const double* At = Rested.Find(N); return At && Now >= *At && Now - *At < Rest; });
	if (Decide)
	{
		if (Merges.IsEmpty() ? Deal() : Answer(DecideMerge ? DecideMerge(Merges) : Merges[0]))
		{
			if (DecideThrow) while (ThrowOut(DecideThrow(Signs))) {}
			if (DecideRoll) while (CanRoll() && DecideRoll(Signs) && Roll()) {}
			Take(FMath::Clamp(Decide(Signs), 0, Signs.Num() - 1));
		}
		Signs.Reset();
		return;
	}
	if (Merges.IsEmpty() && !Deal()) return;
	for (const FName N : Merges) if (!N.IsNone()) PendingPreloads.AddUnique(N);
	++SignsChanged; // Two picks from a runaway chest need not have an unpaused frame between them.
	bPicking = true;
	Round->Freeze(true);
	Round->Noise2D("LootOpen");
}

int32 ALootField::WaveNow() const { return Round ? Round->Wave() : 0; }
int32 ALootField::MostWeapons() const
{
	if (Round->IsEndless()) return MAX_int32;
	// Whoever has everything they may have by now gets the next place early. A chest that has nothing to offer is no prize.
	const int32 All = FMath::RoundToInt(FGameData::Get().Rule("WeaponSlots"));
	int32 Most = FLoadout::WeaponsBy(FMath::Max(Round->Wave(), 1));
	while (Most < All && Round->Arms()->Load.Possible(Most).IsEmpty()) ++Most;
	return Most;
}

static FAutoConsoleVariableRef CardsInAChest(TEXT("wb.ChestCards"), ALootField::Cards, TEXT("How many cards a chest offers. 0 is the rule LootChoices."));

TArray<FOffer> ALootField::DrawSigns(bool bRareForSure, TConstArrayView<FName> NotThese, int32 Count)
{
	return Round->Arms()->Load.Roll(Dice, bOpenGold ? (OpenLuck >= 0.f ? OpenLuck : GoldLuck) : 0.f, bRareForSure, MostWeapons(), NotThese, Count > 0 ? Count : Cards);
}

void ALootField::PreloadSigns()
{
	if (!Decide) for (const FOffer& O : Signs) for (const FName N : { O.Name, O.LeadsTo }) if (!N.IsNone()) PendingPreloads.AddUnique(N);
}

/** Three signs for what the car carries right now. */
bool ALootField::Deal()
{
	Signs = DrawSigns(bOpenGold);
	if (Signs.IsEmpty())
	{
		// Nothing left to improve: XP, garage points or repairs, see FullChest.cpp.
		++FullOnes;
		if (Decide) { GiveFull(DecideFull ? DecideFull() : BestFull()); return false; }
		if (Always != EFullPrize::None) { GiveFull(Always); return false; }
		return bFull = true;
	}
	PreloadSigns();
	return true;
}

namespace
{
	TArray<FName> NamesOf(const TArray<FOffer>& Signs) { TArray<FName> Out; for (const FOffer& O : Signs) Out.Add(O.Name); return Out; }
	/** For the round's report: what hangs there now. */
	FString Listed(const TArray<FOffer>& Signs) { FString Out; for (const FOffer& O : Signs) Out += (Out.IsEmpty() ? TEXT("") : TEXT(", ")) + O.Name.ToString(); return Out; }
}

bool ALootField::CanRoll() const
{
	if (!Round || Signs.IsEmpty() || RollsLeft() <= 0) return false;
	const TArray<FName> Here = NamesOf(Signs);
	return Round->Arms()->Load.Possible(MostWeapons()).ContainsByPredicate([&Here](const FOffer& O) { return !Here.Contains(O.Name); });
}

bool ALootField::Roll()
{
	if (!CanRoll()) return false;
	const int32 Wave = WaveNow();
	if (RolledIn != Wave) { RolledIn = Wave; Rolled = 0; }
	++Rolled; ++SignsChanged;
	Signs = DrawSigns(bOpenGold, NamesOf(Signs));
	Picks.Add(FString::Printf(TEXT("%d rolled again: %s"), Wave, *Listed(Signs)));
	PreloadSigns();
	return true;
}

bool ALootField::CanThrow(int32 Sign) const
{
	if (!Round || !Signs.IsValidIndex(Sign) || ThrowsLeft() <= 0) return false;
	// A chest never ends up empty: somebody else hangs beside it, or something can take its place.
	if (Signs.Num() > 1)
	{
		if (!bOpenGold || Signs[Sign].Rarity == 0) return true;
		for (int32 i = 0; i < Signs.Num(); ++i) if (i != Sign && Signs[i].Rarity > 0) return true;
	}
	const TArray<FName> Here = NamesOf(Signs);
	return Round->Arms()->Load.Possible(MostWeapons()).ContainsByPredicate([&Here](const FOffer& O) { return !Here.Contains(O.Name); });
}

bool ALootField::ThrowOut(int32 Sign)
{
	if (!CanThrow(Sign)) return false;
	FLoadout& Load = Round->Arms()->Load;
	const TArray<FName> Here = NamesOf(Signs);
	const FName Goes = Signs[Sign].Name;
	++ThrownOuts; ++SignsChanged;
	Load.ThrownOut.Add(Goes);
	// The two that stay keep hanging, so the new one must be something else. A golden chest still has its rare one.
	bool bRare = false;
	for (int32 i = 0; i < Signs.Num(); ++i) bRare |= i != Sign && Signs[i].Rarity > 0;
	const bool bElse = Load.Possible(MostWeapons()).ContainsByPredicate([&Here](const FOffer& O) { return !Here.Contains(O.Name); });
	TArray<FOffer> New;
	if (bElse) New = DrawSigns(bOpenGold && !bRare, Here, 1);
	if (New.Num()) Signs[Sign] = New[0]; else Signs.RemoveAt(Sign);
	// The others may have led to something that needs what is gone.
	for (FOffer& O : Signs) Load.Describe(O);
	Picks.Add(FString::Printf(TEXT("%d threw out %s"), WaveNow(), *Goes.ToString()));
	PreloadSigns();
	return true;
}

void ALootField::GiveBack()
{
	RolledIn = -1; Rolled = ThrownOuts = 0; ++SignsChanged;
	if (Round && Round->Arms()) { Round->Arms()->Load.ThrownOut.Reset(); for (FOffer& O : Signs) Round->Arms()->Load.Describe(O); }
}

bool ALootField::Answer(FName Super)
{
	const bool bYes = Merges.Contains(Super) && Round->Arms()->Load.Merge(Super);
	// Only the three that had a card were turned down.
	if (!bYes) for (int32 i = 0; i < FMath::Min(Merges.Num(), 3); ++i) Rested.Add(Merges[i], Round->Arms()->Load.Clock);
	Merges.Reset();
	if (bYes)
	{
		Picks.Add(FString::Printf(TEXT("%d merged %s"), Round->Wave(), *Super.ToString()));
		Round->Arms()->Welcome(Super);
		const FWeaponInfo* Info = Round->Arms()->Load.Weapon(Super);
		Round->GiveSticker(Super, Info ? Info->DisplayName : Super.ToString());
	}
	return Deal();
}

void ALootField::Take(int32 Sign)
{
	if (!Signs.IsValidIndex(Sign)) return;
	const FOffer O = Signs[Sign];
	bTook = bPicking;
	Round->Arms()->Load.Take(O);
	Picks.Add(FString::Printf(TEXT("%d %s %d%s"), Round->Wave(), *O.Name.ToString(), O.To, O.bEvolves ? *(TEXT(" evolves ") + O.Evolves.ToString()) : TEXT("")));
	if (O.bEffect) Round->Arms()->Refresh(); else Round->Arms()->Welcome(O.Name);
}

void ALootField::Close()
{
	if (!bPicking) return;
	bPicking = bTook = bFull = false;
	Signs.Reset(); Merges.Reset(); PendingPreloads.Reset();
	if (ABuggyPawn* Car = Round ? Round->Car() : nullptr) Car->SetBlur(0.f);
	Round->Freeze(false);
	ASurprises::PickDone(Round); // the chest that ran away gives more than one
}

void ALootField::StepPreload()
{
	if (PendingPreloads.Num() > 0 && Round && Round->Arms())
	{
		const FName NextPreload = PendingPreloads[0];
		PendingPreloads.RemoveAt(0);
		Round->Arms()->Preload(NextPreload);
	}
}

void ALootField::Draw(FPropArt& Art, float Dt)
{
	StepPreload();
	if (FPhoneUnseen::IsWorldCovered(GetWorld())) return;
	if (AEndless* E = AEndless::Of(Round)) E->Draw(Art, Dt);
	KeepTime();
	const double T = Now();
	AFxField* Fx = Round->Fx();
	const bool bOffCull = FPhoneUnseen::OffscreenSkip();
	const FViewCull* View = bOffCull ? &FViewCull::Current(GetWorld()) : nullptr;
	if (View && !View->bValid) View = nullptr;
	// Keep the prize above the crowd. Leaders already have the chest on their back.
	if (bShowCarriers && (!FPhoneSleep::SleepIdle() || Round->Crowd()->Alive() > 0)) for (const FSurfer& S : Round->Crowd()->Surfers)
	{
		if (!S.bChestCarrier || S.bDead || S.bOurs) continue;
		const float Radius = S.Info->bBoss ? 670.f : 235.f;
		if (View && !View->InFrustum(S.Pos + FVector(0.0, 0.0, 160.0), Radius + 160.f)) continue;
		Fx->Disc(S.Pos + FVector(0, 0, 20), Radius, LootGold, .45f);
		if (!S.Info->bBoss && S.Info->Name != "SurferLeader")
		{
			const FVector Above = S.Pos + FVector(0, 0, 310. + 20. * FMath::Sin(T * 4.));
			Art.Put("LootBox", FTransform(FPropArt::Facing(S.Yaw), Above, FVector(1.25 * FPhoneLook::Loot)), "Loot_Idle", float(T));
		}
	}
	for (FChest& B : Boxes)
	{
		// Cull off-screen chests (including their tall light pillar) before RestOnSlope queries and FX submission.
		// One that jumps, and its trail, can be in the picture long before the place where it lands.
		const double Far = B.HopFar();
		const bool bArc = B.Hops > 0.f && T - B.Born < B.Hops + FMath::Max(HopTrail, 0.f);
		if (View && !View->InFrustum(B.At + FVector(0.0, 0.0, 2600.0), 3800.f) && !(bArc && View->InFrustum((B.From + B.At) * .5 + FVector(0, 0, B.Peak * .5), float(Far) * .5f + B.Peak + 300.f))) continue;
		const float Age = float(T - B.Born), Left = float(B.Until - T), Gone = B.bLeaving ? float(T - B.Until) / LeaveSeconds : 0.f;
		float Z = 0.f, Wide = 1.f, High = 1.f;
		FName Clip = "Loot_Idle"; float Time = Age;
		FVector Aside = FVector::ZeroVector;
		if (!B.bLanded && B.Hops > 0.f)
		{
			// In one jump from its owner to where it lies.
			Aside = B.Flying(T) - B.At;
			High = 1.15f; Wide = 0.95f;
		}
		else if (!B.bLanded) { const float A = FMath::Min(Age / FallSeconds, 1.f); Z = FallFrom * (1.f - A * A); High = 1.25f; Wide = 0.9f; }
		else if (B.bLeaving) { Z = 420.f * FMath::Sin(Gone * PI) ; Wide = High = FMath::Max(1.f - Gone * Gone, 0.02f); }
		else
		{
			const float S = Age - B.InAir();
			const float Wobble = FMath::Exp(-S * 6.f) * FMath::Cos(S * 24.f);
			High = 1.f - 0.4f * Wobble; Wide = 1.f + 0.3f * Wobble;
			if (Left < 10.f)
			{
				// About to leave: it hops on the spot, faster and faster.
				const double Pace = Left < 4.f ? 11.0 : 7.0;
				const float H = float(FMath::Abs(FMath::Sin(T * Pace)));
				Z = 45.f * H; High *= 0.9f + 0.18f * H; Time *= 2.5f;
			}
		}
		if (bArc && HopTrail > 0.f && Far >= FChest::BigHop)
		{
			// The way it took stays there as an arc for a moment: this is where it came from, and that is where it went.
			const double Now1 = FMath::Min(double(Age) / B.Hops, 1.);
			const float Stays = Age <= B.Hops ? 1.f : 1.f - (Age - B.Hops) / HopTrail;
			const FVector Car = Round->Car() ? Round->Car()->GetActorLocation() : B.At, Up(0, 0, 110);
			const FLinearColor Tone = (FCalmScreen::bGoldChests || B.bGold) ? LootGold : LootPurple;
			const int32 Parts = FMath::Clamp(FMath::RoundToInt(Far / 300.), 8, 26);
			for (int32 k = 0; k < Parts; ++k)
			{
				const double Q = double(k) / Parts, End = FMath::Min(double(k + 1) / Parts, Now1);
				if (End <= Q) break;
				const FVector P = B.OnArc(Q) + Up;
				// As thick in the picture from far away as from close by, and thinner toward where it began.
				const float Thick = FMath::Clamp(float(FVector::Dist(P, Car)) / 75.f, 32.f, 190.f) * Stays * (.35f + .65f * float(Q));
				Fx->Beam(P, B.OnArc(End) + Up, Thick, Tone, 2.f);
				if (k % 3 == 1) Fx->Star(P, float(FMath::Fmod(T * 200.0 + k * 70.0, 360.0)), FMath::Clamp(Thick / 18.f, 1.2f, 8.f), true);
			}
		}
		const float Size = (B.bGold ? 2.2f : 1.7f) * FPhoneLook::Loot;
		FTransform Pose(FPropArt::Facing(B.Yaw), B.At, FVector(Wide, Wide, High) * Size);
		if (B.bLanded && !B.bLeaving) Round->Arms()->RestOnSlope(Pose, B.At, 5.f);
		Pose.AddToTranslation(FVector(0, 0, Z) + Aside);
		Art.Put("LootBox", Pose, Clip, Time, &B.Memo, 1.f, Left < 4.f && !B.bLeaving && FMath::Frac(T * 4.) > 0.5 ? 0.35f : 0.f);
		if (!Art.Has("LootBox")) Fx->Star(B.At + FVector(0, 0, 120.f + Z), float(FMath::Fmod(T * 90.0, 360.0)), 3.f, true);
		if (B.bLeaving) continue;
		// A column of light, so you find it from across the gorge. Thin enough not to hide anything.
		const float Pulse = 1.f + 0.18f * float(FMath::Sin(T * 3.0)), Fade = FMath::Clamp(FMath::Min(Age * 2.f, Left), 0.f, 1.f);
		// It burns down like a candle: the shorter it is, the less time is left.
		const FLinearColor Light = (FCalmScreen::bGoldChests || B.bGold) ? LootGold : LootPurple;
		const float High2 = (B.bGold ? 6200.f : 4200.f) * (0.12f + 0.88f * FMath::Clamp(Left / FMath::Max(B.Stay, 1.f), 0.f, 1.f));
		const FVector Low = B.At + FVector(0, 0, 160.f), Top = B.At + FVector(0, 0, 160.f + High2);
		const double Eye = Round->Car() ? FVector::Dist2D(B.At, Round->Car()->GetActorLocation()) : 0.;
		const float Wide2 = FMath::Clamp(float(Eye) / 90.f, 34.f, 230.f) * Pulse * Fade * (B.bGold ? 1.25f : 1.f); // stays easy to see from the other end of the map
		Fx->Beam(Low, Top, Wide2, Light, B.bGold ? 2.6f : 2.f);
		Fx->Star(Top + FVector(0, 0, 60), float(FMath::Fmod(T * 120.0, 360.0)), FMath::Clamp(Wide2 / 22.f, 1.6f, 9.f), B.bGold);
		for (int32 k = 0; k < 3; ++k)
		{
			const float H = float(FMath::Frac(T * 0.35 + k / 3.0));
			Fx->Disc(B.At + FVector(0, 0, 30.f + H * 600.f), (260.f - 150.f * H) * Fade, Light, 0.5f * (1.f - H));
		}
	}
}
