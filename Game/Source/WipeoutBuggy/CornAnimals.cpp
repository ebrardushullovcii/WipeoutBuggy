// What the farm's animals do. The models are in art/map-corn/pieces, the numbers in data/map_tricks.csv.
#include "CornAnimals.h"
#include "BuggyPawn.h"
#include "CornField.h"
#include "MapTables.h"
#include "MapKeep.h"
#include "RoundGame.h"
#include "SmallNewMaps.h"

namespace AnimalFacts
{
	const TCHAR* Corn = TEXT("Corn");
	const FMapValue On(Corn, TEXT("Animals")), Many(Corn, TEXT("AnimalsMany")), Shy(Corn, TEXT("AnimalsShy"));
	/** What each of them plays, how long it looks at the car before it goes, and how fast it goes, in cm a second. */
	struct FKind { FName Piece, Rests, Notices, Leaves; float Looks, Speed, Close; FLinearColor Color; };
	const FKind Kinds[] = {
		{ "Crow", "Crow_Sit", "Crow_Photo", "Crow_Fly", 1.1f, 1300.f, 2400.f, FLinearColor(.03f, .03f, .07f) },
		{ "Hen", "Hen_Peck", "Hen_Startle", "Hen_Run", .6f, 750.f, 1700.f, FLinearColor(.9f, .85f, .75f) },
		{ "Pig", "Pig_Sun", "Pig_Up", "Pig_Run", .8f, 850.f, 2000.f, FLinearColor(.95f, .4f, .45f) } };
	/** They live between these distances from the car, in cm. */
	constexpr float Nearest = 4500.f, Farthest = 13000.f, Forgotten = 16000.f;
}

/** Flat ground beside the corn: nothing grows there, but corn is close, and no car is about to drive over it. */
bool FCornAnimals::FindSpot(const ARoundGame& Game, const FCornField& Field, const FVector& Eye, const FVector2f& Look, FVector2f& Out)
{
	using namespace AnimalFacts;
	for (int32 Try = 0; Try < 6; ++Try)
	{
		const float Turn = Dice.FRandRange(-75.f, 75.f), Far = Dice.FRandRange(Nearest, Farthest);
		const FVector2f P = FVector2f(Eye.X, Eye.Y) + Look.GetRotated(Turn) * Far;
		if (Field.Of(P) < 0 || Field.Grows(P)) continue;
		int32 Around = 0;
		for (int32 i = 0; i < 4; ++i) Around += Field.IsStanding(P + FVector2f(700.f, 0.f).GetRotated(i * 90.f));
		if (Around == 0 || Around == 4 || !SmallNew::IsOpen(Game, P, 250.f)) continue;
		if (All.ContainsByPredicate([&](const FAnimal& A) { return FVector2f::DistSquared(P, FVector2f(A.At.X, A.At.Y)) < FMath::Square(1200.f); })) continue;
		Out = P;
		return true;
	}
	return false;
}

void FCornAnimals::Keep(FMapKeep& K)
{
	int32 Seed = Dice.GetCurrentSeed();
	K(TEXT("animalDice"), Seed, MIN_int32, MAX_int32);
	if (K.Reads()) Dice.Initialize(Seed);
	K(TEXT("animalWait"), Wait);
	K.List(TEXT("animals"), All, [](FMapKeep& One, FAnimal& A)
	{
		int32 Kind = int32(A.Kind), Mood = int32(A.Mood);
		One(TEXT("kind"), Kind, 0, int32(EKind::Num) - 1);
		One(TEXT("mood"), Mood, 0, int32(EMood::Leaves));
		if (One.Reads()) { A.Kind = EKind(Kind); A.Mood = EMood(Mood); }
		One(TEXT("at"), A.At); One(TEXT("clock"), A.Clock, 0.f);
		One(TEXT("yaw"), A.Yaw); One(TEXT("turn"), A.Turn, -35.f, 35.f);
		One(TEXT("size"), A.Size, .95f, 1.2f);
	}, 60);
}

void FCornAnimals::Bring(const ARoundGame& Game)
{
	const ABuggyPawn* Car = Game.Car();
	if (!Car) return;
	All.Reset();
	const FVector P = Car->GetActorLocation(), F = Car->GetActorForwardVector().GetSafeNormal2D(), R(-F.Y, F.X, 0);
	for (int32 i = 0; i < (int32)EKind::Num; ++i)
	{
		FAnimal& A = All.AddDefaulted_GetRef();
		const FVector At = P + F * 2700. + R * ((i - 1) * 450.);
		A.Kind = (EKind)i; A.At = SmallNew::OnGround(Game, FVector2f(At.X, At.Y), At.Z);
		A.Yaw = FMath::RadiansToDegrees(FMath::Atan2(-F.Y, -F.X));
	}
	Wait = 20.f;
}

void FCornAnimals::Step(const ARoundGame& Game, const FCornField& Field, float Dt)
{
	using namespace AnimalFacts;
	const ABuggyPawn* Car = Game.Car();
	if (!On.On() || !Car) { All.Reset(); return; }
	const int32 Want = FMath::Max(0, FMath::RoundToInt(Many));
	if (All.Num() > Want) All.SetNum(Want);
	const FVector Eye = Car->GetActorLocation(), Vel = Car->GetVelocity();
	for (int32 i = All.Num() - 1; i >= 0; --i)
	{
		FAnimal& A = All[i];
		const FKind& K = Kinds[(int32)A.Kind];
		A.Clock += Dt;
		const FVector D = A.At - Eye;
		const double Far = D.Size2D();
		if (Far > Forgotten) { All.RemoveAtSwap(i); continue; }
		switch (A.Mood)
		{
		case EMood::Rests:
		{
			// The faster the car comes, the earlier they notice.
			const double Soon = K.Close * Shy + FMath::Max(Vel | D.GetSafeNormal2D(), 0.) * .9;
			if (Far < Soon) { A.Mood = EMood::Notices; A.Clock = 0.f; }
			break;
		}
		case EMood::Notices:
			A.Yaw += FMath::FindDeltaAngleDegrees(A.Yaw, SmallNew::YawOf(FVector2f(-D.X, -D.Y))) * FMath::Min(Dt * 8.f, 1.f) * (A.Kind == EKind::Pig ? 0.f : 1.f);
			if (A.Clock < K.Looks) break;
			A.Mood = EMood::Leaves; A.Clock = 0.f;
			A.Turn = Dice.FRandRange(-35.f, 35.f);
			break;
		case EMood::Leaves:
		{
			// Away from the car, the hen in a zigzag because she can't decide.
			const float Zig = A.Kind == EKind::Hen ? 40.f * FMath::Sin(A.Clock * 7.f) : 0.f;
			A.Yaw += FMath::FindDeltaAngleDegrees(A.Yaw, SmallNew::YawOf(FVector2f(D.X, D.Y)) + A.Turn + Zig) * FMath::Min(Dt * 6.f, 1.f);
			const FVector2f Way = FVector2f(FMath::Cos(FMath::DegreesToRadians(A.Yaw)), FMath::Sin(FMath::DegreesToRadians(A.Yaw)));
			const float Speed = K.Speed * FMath::Min(A.Clock * 3.f, 1.f);
			A.At.X += Way.X * Speed * Dt; A.At.Y += Way.Y * Speed * Dt;
			if (A.Kind == EKind::Crow) A.At.Z += 420. * Dt * FMath::Min(A.Clock * 2.f, 1.f);
			else A.At = SmallNew::OnGround(Game, FVector2f(A.At.X, A.At.Y), A.At.Z);
			if (A.Clock > 7.f) All.RemoveAtSwap(i);
			break;
		}
		}
	}
	// One new one now and then, far ahead, where nobody sees it come.
	Wait -= Dt;
	if (Wait > 0.f || All.Num() >= Want) return;
	Wait = .25f;
	FVector2f Look(Vel.X, Vel.Y), P;
	if (Look.SizeSquared() < FMath::Square(300.f)) Look = FVector2f(1.f, 0.f).GetRotated(Dice.FRandRange(0.f, 360.f));
	if (!FindSpot(Game, Field, Eye, Look.GetSafeNormal(), P)) return;
	FAnimal& A = All.AddDefaulted_GetRef();
	A.Kind = (EKind)Dice.RandRange(0, (int32)EKind::Num - 1);
	A.At = SmallNew::OnGround(Game, P, Eye.Z);
	A.Yaw = Dice.FRandRange(0.f, 360.f); A.Size = Dice.FRandRange(.95f, 1.2f); A.Clock = Dice.FRandRange(0.f, 8.f);
}

void FCornAnimals::Draw(FPropArt& Art, TFunctionRef<bool(FName)> Shows, TFunctionRef<void(const FVector&, const FVector&, const FLinearColor&, bool)> Plain)
{
	using namespace AnimalFacts;
	for (FAnimal& A : All)
	{
		const FKind& K = Kinds[(int32)A.Kind];
		if (!Shows(K.Piece))
		{
			const FVector Way = FRotator(0, A.Yaw, 0).Vector();
			Plain(A.At + FVector(0, 0, 70) * A.Size, FVector(120, 120, 130) * A.Size, K.Color, true);
			Plain(A.At + (Way * 55. + FVector(0, 0, 150)) * A.Size, FVector(75) * A.Size, K.Color, true);
			Plain(A.At + (Way * 100. + FVector(0, 0, 145)) * A.Size, FVector(30) * A.Size, FLinearColor(1.f, .45f, .05f), false);
			continue;
		}
		Art.Put(K.Piece, FTransform(FPropArt::Facing(A.Yaw), A.At, FVector(A.Size * 1.25f)), A.Mood == EMood::Rests ? K.Rests : A.Mood == EMood::Notices ? K.Notices : K.Leaves, A.Clock, &A.Memo);
	}
}
