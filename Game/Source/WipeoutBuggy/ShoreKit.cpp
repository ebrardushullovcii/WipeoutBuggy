// What the five towers from docs/new-towers.md share: loose pieces, things in the air, where people can walk, and plain figures until the models are there.
#include "ShoreKit.h"
#include "BuggyPawn.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "FxField.h"
#include "GameData.h"
#include "InstancePool.h"
#include "MapActors.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	/** Side of a square on the map of where people can walk, in cm, and how deep they wade. */
	constexpr float Square = 300.f, Wade = 60.f;
	/** So many squares are looked at before a search for a way gives up. */
	constexpr int32 MostSquares = 1400;

	constexpr int32 Shapes = 4;
	const TCHAR* const ShapeNames[Shapes] = { TEXT("Cube"), TEXT("Cylinder"), TEXT("Cone"), TEXT("Sphere") };
	UStaticMesh* ShapeMesh(const TCHAR* Shape) { return Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Engine/BasicShapes/%s.%s"), Shape, Shape)).TryLoad()); }

	TArray<FShoreAct*>& Acts() { static TArray<FShoreAct*> List; return List; }
	TMap<FName, TArray<FToyBit>>& Toys() { static TMap<FName, TArray<FToyBit>> List; return List; }

	/** The stand-ins of a whole round are four instanced meshes, one per shape. */
	struct FToyBox { FInstancePool Pool; TWeakObjectPtr<UInstancedStaticMeshComponent> Mesh; };
	FToyBox Boxes[Shapes];

	void EnsureBoxes(ARoundGame& Round)
	{
		if (!Round.Fx()) return;
		UMaterialInterface* Paint = nullptr;
		for (int32 ShapeIdx = 0; ShapeIdx < Shapes; ++ShapeIdx)
		{
			FToyBox& BoxEntry = Boxes[ShapeIdx];
			if (BoxEntry.Mesh.IsValid()) continue;
			BoxEntry = FToyBox();
			if (UStaticMesh* Mesh = ShapeMesh(ShapeNames[ShapeIdx]))
			{
				if (!Paint) Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
				// The puffs' material takes a color for every single one.
				BoxEntry.Mesh = FInstancePool::Make(Round.Fx(), Mesh, 5, true, false, 16, Paint);
			}
			BoxEntry.Pool.Mesh = BoxEntry.Mesh.Get();
		}
	}

	struct FSquare { float Z = 0.f; bool bFree = false; };
	/** What is known about the ground of this map, and where people walked in this round. */
	struct FGroundMap
	{
		TWeakObjectPtr<const UWorld> World;
		TMap<FIntVector, FSquare> Squares;
		float Water = 0.f;
		// Of the round
		int32 Serial = -1, Open = 0;
		TArray<FVector> Roads;
		TMap<FIntPoint, FVector> Tracks;
		double NextTrack = 0;
	};
	FGroundMap Known;
	FGroundMap& MapOf(ARoundGame& R)
	{
		if (Known.World.Get() != R.GetWorld()) { Known = FGroundMap(); Known.World = R.GetWorld(); Known.Water = (float)ADriveMap::WaterAt(R.GetWorld()); }
		if (Known.Serial != R.Serial) { Known.Serial = R.Serial; Known.Open = 0; Known.Roads.Reset(); Known.Tracks.Reset(); Known.NextTrack = 0; }
		return Known;
	}
	FIntPoint SquareOf(const FVector2f& At) { return FIntPoint(FMath::FloorToInt(At.X / Square), FMath::FloorToInt(At.Y / Square)); }
	FVector2f MiddleOf(const FIntPoint& P) { return FVector2f((P.X + 0.5f) * Square, (P.Y + 0.5f) * Square); }

	// An open stretch of road lets one negative wall test cover nine squares. A hit
	// says nothing about the individual squares, so they still get their original tests.
	// Only share the answer inside one search, while the collision scene is unchanged.
	struct FWallChecks
	{
		struct FArea { float Z; bool bEmpty; };
		TMap<FIntPoint, FArea> Areas;
		int32 Asked = 0;

		bool Clear(const UWorld& World, const FIntPoint& P, float Z)
		{
			if (++Asked <= 12) return false; // don't make a short search more expensive
			const FIntPoint Tile(FMath::FloorToInt(P.X / 3.f), FMath::FloorToInt(P.Y / 3.f));
			constexpr float Margin = 40.f;
			if (const FArea* Seen = Areas.Find(Tile)) return Seen->bEmpty && FMath::Abs(Z - Seen->Z) <= Margin;

			const FVector2f Mid = MiddleOf(FIntPoint(Tile.X * 3 + 1, Tile.Y * 3 + 1));
			// Enclose every 120 x 120 x 60 half-extent box, including its height
			// difference and a centimetre of slack at each boundary.
			const FVector Half(Square + 121.f, Square + 121.f, 61.f + Margin);
			const bool bEmpty = !World.OverlapAnyTestByObjectType(FVector(Mid.X, Mid.Y, Z + 160.f), FQuat::Identity,
				FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionShape::MakeBox(Half), FCollisionQueryParams(SCENE_QUERY_STAT(ShoreWalls), false));
			Areas.Add(Tile, { Z, bEmpty });
			return bEmpty;
		}
	};

	/** Looked at once and remembered, because the ground never changes. How high somebody comes from matters where a bridge crosses a road. */
	const FSquare& Look(ARoundGame& R, const FIntPoint& P, float FromZ, FWallChecks* Walls = nullptr)
	{
		FGroundMap& M = MapOf(R);
		const FIntVector Key(P.X, P.Y, FMath::FloorToInt(FromZ / 400.f));
		if (const FSquare* Is = M.Squares.Find(Key)) return *Is;
		FSquare New;
		const FVector2f At = MiddleOf(P);
		FHitResult Hit;
		if (R.GetWorld()->LineTraceSingleByObjectType(Hit, FVector(At.X, At.Y, FromZ + 300.f), FVector(At.X, At.Y, -1200.f), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(SCENE_QUERY_STAT(ShoreGround), true)))
		{
			New.Z = Hit.ImpactPoint.Z;
			New.bFree = New.Z > M.Water - Wade && ((Walls && Walls->Clear(*R.GetWorld(), P, New.Z)) ||
				!R.GetWorld()->OverlapAnyTestByObjectType(FVector(At.X, At.Y, New.Z + 160.f), FQuat::Identity, FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionShape::MakeBox(FVector(120, 120, 60)), FCollisionQueryParams(SCENE_QUERY_STAT(ShoreWalls), false)));
		}
		return M.Squares.Add(Key, New);
	}

	/** For finding a way: a square with the cheapest way to it so far, and the ones still to look at. */
	struct FNode { float Cost = 0.f, Z = 0.f; FIntPoint Before; bool bDone = false; };
	struct FOpen { float Guess; FIntPoint At; bool operator<(const FOpen& O) const { return Guess < O.Guess; } };
}

// ---------------------------------------------------------------- loose pieces

FToy::FToy(FName Piece, TArray<FToyBit> Bits) { Toys().Add(Piece, MoveTemp(Bits)); }

void FToy::Put(FPropArt& Art, FName Piece, const FTransform& At, FName Clip, float Time, FPropMemo* Memo, float Rock)
{
	if (Art.Has(Piece)) { Art.Put(Piece, At, Clip, Time, Memo); return; }
	const TArray<FToyBit>* Bits = Toys().Find(Piece);
	if (!Bits) return;
	const FTransform On = Rock ? FTransform(FRotator(Rock, 0, 0)) * At : At; // the art's side is X, so a pitch rocks it from foot to foot
	for (const FToyBit& B : *Bits)
		for (int32 i = 0; i < Shapes; ++i)
			if (FCString::Strcmp(ShapeNames[i], B.Shape) == 0) Boxes[i].Pool.Add(FTransform(B.Turned.Quaternion(), B.At, B.Size / 100.) * On, { B.Color.R, B.Color.G, B.Color.B, B.Glow, 1.f });
}

void FShoreAct::MoveThrown(float Dt)
{
	for (int32 i = Thrown.Num() - 1; i >= 0; --i)
	{
		FThrown& F = Thrown[i];
		F.Time += Dt;
		if (F.Follow && !F.Follow(F.To)) F.Follow = nullptr;
		if (F.Time < F.Flight) continue;
		const TFunction<void(const FVector&)> Land = MoveTemp(F.Land);
		const FVector At = F.To;
		Thrown.RemoveAt(i); // landing can throw the next one
		if (Land) Land(At);
	}
}

void FShoreAct::DrawThrown(FPropArt& Art)
{
	for (const FThrown& F : Thrown)
	{
		const float Q = FMath::Clamp(F.Time / FMath::Max(F.Flight, 0.05f), 0.f, 1.f);
		const FVector At = FMath::Lerp(F.From, F.To, double(Q)) + FVector(0, 0, 4.f * F.Arch * Q * (1.f - Q));
		FToy::Put(Art, F.Piece, FTransform(FRotator(F.Time * F.Spin, YawOf(FVector2f(float(F.To.X - F.From.X), float(F.To.Y - F.From.Y))) - 90.f, F.Time * F.Spin * 0.6f), At, FVector(F.Size)), F.Clip, F.Time);
	}
}

// ---------------------------------------------------------------- the round

void FShoreAct::Begin()
{
	Acts().AddUnique(this);
	EnsureBoxes(R);
}
void FShoreAct::End() { Acts().Remove(this); }

TArray<FShoreAct*> FShore::All(const ARoundGame& Round) { return Acts().FilterByPredicate([&Round](const FShoreAct* A) { return A->Where() == &Round; }); }
FShoreAct* FShore::Of(const ATowerActor* Tower) { FShoreAct* const* A = Acts().FindByPredicate([Tower](const FShoreAct* X) { return &X->Tower() == Tower; }); return A ? *A : nullptr; }
bool FShore::Is(FName Type) { return Type == "UrchinNursery" || Type == "HermitCrab" || Type == "ShirtCannon" || Type == "Signpost" || Type == "Bank"; }

bool FShore::Ask(const ARoundGame* Round, FName Type, FName What)
{
	if (!Round || !Round->Car()) return false;
	const FVector Car = Round->Car()->GetActorLocation();
	FShoreAct* Best = nullptr;
	for (FShoreAct* A : All(*Round))
		if ((Type.IsNone() || A->Tower().Info->Name == Type) && (!Best || FVector::DistSquared2D(A->Tower().GetActorLocation(), Car) < FVector::DistSquared2D(Best->Tower().GetActorLocation(), Car))) Best = A;
	if (Best) Best->Ask(What);
	return Best != nullptr;
}

void FShore::Advance(ARoundGame& Round, float Dt)
{
	FGroundMap& M = MapOf(Round);
	const TArray<FShoreAct*> Here = All(Round);
	if (Here.IsEmpty()) return;
	const double Now = Round.Crowd()->Clock();
	if (Now >= M.NextTrack && M.Tracks.Num() < 4000)
	{
		// Where they walk when it isn't on their road.
		M.NextTrack = Now + 0.5;
		for (const FSurfer& S : Round.Crowd()->Surfers)
			if (!S.bDead && !S.Info->bFlies && !S.Info->bBoss && (S.Mood == ESurferMood::Roam || (S.Mood == ESurferMood::Walk && FVector2f::Distance(S.Flat(), Round.Map().Roads[S.Road].At(S.Along)) > 800.f))) M.Tracks.Add(SquareOf(S.Flat()), S.Pos);
	}
	for (FShoreAct* A : Here) { A->MoveThrown(Dt); A->Always(Dt); }
}

void FShore::Draw(ARoundGame& Round, FPropArt& Art)
{
	const TArray<FShoreAct*> Here = All(Round);
	if (Here.IsEmpty() && !Boxes[0].Mesh.IsValid()) return;
	EnsureBoxes(Round);
	for (int32 i = 0; i < Shapes; ++i) Boxes[i].Pool.Begin();
	for (FShoreAct* A : Here) { A->Draw(Art); A->DrawThrown(Art); }
	for (FToyBox& B : Boxes) B.Pool.End();
}

FVector FShore::Middle(const ATowerActor& Tower) { const FShoreAct* A = Of(&Tower); return A ? A->Middle() : Tower.GetActorLocation(); }
FVector2f FShore::Beside(const ATowerActor& Tower, int32 Road) { const FShoreAct* A = Of(&Tower); return A ? A->Beside(Road) : Tower.Site->Near[Road]; }
FVector2f FShoreAct::Beside(int32 Road) const { return T.Site->Near[Road]; }

// ---------------------------------------------------------------- where people walk

void FShore::Ways(ARoundGame& Round, const FVector& At, float Radius, TArray<FVector>& Out)
{
	FGroundMap& M = MapOf(Round);
	const int32 Open = FMath::Min(FMath::Max(Round.RoadsOpen(), 1), Round.Map().Roads.Num());
	for (; M.Open < Open; ++M.Open)
	{
		const FRoad& Road = Round.Map().Roads[M.Open];
		float Z = Road.StartZ * 100.f;
		for (float Along = 12.f; Along < Road.Length() - 14.f; Along += 3.f)
		{
			const FVector2f P = Road.At(Along);
			Z = Round.Crowd()->Ground(P, Z);
			M.Roads.Add(FVector(P.X, P.Y, Z));
		}
	}
	const double Within = FMath::Square(double(Radius));
	for (const FVector& P : M.Roads) if (FVector::DistSquared2D(P, At) < Within) Out.Add(P);
	for (const TPair<FIntPoint, FVector>& P : M.Tracks) if (FVector::DistSquared2D(P.Value, At) < Within) Out.Add(P.Value);
}

bool FShore::CanStand(ARoundGame& Round, const FVector2f& At, float FromZ, float& Z)
{
	if (!Look(Round, SquareOf(At), FromZ).bFree) return false;
	Z = Round.Crowd()->Ground(At, FromZ);
	return Z > MapOf(Round).Water - Wade;
}

bool FShore::Straight(ARoundGame& Round, const FVector& From, const FVector& To, float Step, FVector* Reached)
{
	const FVector2f A(From.X, From.Y), B(To.X, To.Y);
	const int32 N = FMath::Max(FMath::CeilToInt(FVector2f::Distance(A, B) / (Square * 0.5f)), 1);
	FIntPoint Was = SquareOf(A);
	float Z = From.Z;
	if (Reached) *Reached = From;
	for (int32 i = 1; i <= N; ++i)
	{
		const FVector2f P = FMath::Lerp(A, B, float(i) / N);
		const FIntPoint On = SquareOf(P);
		if (On != Was)
		{
			const FSquare Next = Look(Round, On, Z);
			if (!Next.bFree || FMath::Abs(Next.Z - Z) > Step) return false;
			Was = On; Z = Next.Z;
		}
		if (Reached) *Reached = FVector(P.X, P.Y, Z);
	}
	return true;
}

bool FShore::FindWay(ARoundGame& Round, const FVector& From, const FVector& To, float Step, TArray<FVector>& Way)
{
	Way.Reset();
	const FIntPoint Start = SquareOf(FVector2f(From.X, From.Y)), End = SquareOf(FVector2f(To.X, To.Y));
	if (Start == End) { Way.Add(To); return true; }
	FWallChecks Walls;
	TMap<FIntPoint, FNode> Nodes;
	TArray<FOpen> Open;
	const auto Left = [&End](const FIntPoint& P) { return FVector2f(float(P.X - End.X), float(P.Y - End.Y)).Size(); };
	Nodes.Add(Start, { 0.f, float(From.Z), Start });
	Open.HeapPush({ Left(Start), Start });
	for (int32 Looked = 0; Open.Num() && Looked < MostSquares; ++Looked)
	{
		FOpen O;
		Open.HeapPop(O);
		FNode& Current = Nodes[O.At];
		if (Current.bDone) continue;
		Current.bDone = true;
		if (O.At == End)
		{
			Way.Add(To);
			for (FIntPoint P = Nodes[End].Before; P != Start; P = Nodes[P].Before) { const FVector2f At = MiddleOf(P); Way.Insert(FVector(At.X, At.Y, Nodes[P].Z), 0); }
			// Straight on wherever that works, so he doesn't walk along the squares.
			for (int32 i = 0; i + 2 < Way.Num();) if (Straight(Round, Way[i], Way[i + 2], Step)) Way.RemoveAt(i + 1); else ++i;
			return true;
		}
		const FNode Here = Current; // adding a neighbour may move the map
		for (int32 X = -1; X <= 1; ++X) for (int32 Y = -1; Y <= 1; ++Y)
		{
			if (!X && !Y) continue;
			const FIntPoint P(O.At.X + X, O.At.Y + Y);
			const FSquare Is = Look(Round, P, Here.Z, &Walls);
			if (!Is.bFree || FMath::Abs(Is.Z - Here.Z) > Step) continue;
			const float Cost = Here.Cost + (X && Y ? 1.414f : 1.f);
			if (const FNode* Old = Nodes.Find(P); Old && (Old->bDone || Old->Cost <= Cost)) continue;
			FNode New; New.Cost = Cost; New.Z = Is.Z; New.Before = O.At;
			Nodes.Add(P, New);
			Open.HeapPush({ Cost + Left(P), P });
		}
	}
	return false;
}

// ---------------------------------------------------------------- figures

float FShoreAct::Side(const FVector& At) const
{
	const FVector D = T.GetActorTransform().InverseTransformPositionNoScale(At);
	return FMath::UnwindDegrees(float(FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X))) - 90.f);
}

USceneComponent* FShoreAct::Joint(USceneComponent* On, const FVector& At)
{
	USceneComponent* J = NewObject<USceneComponent>(&T);
	J->SetMobility(EComponentMobility::Movable);
	J->SetupAttachment(On);
	J->SetRelativeLocation(At);
	J->RegisterComponent();
	T.Keep(J);
	return J;
}

UStaticMeshComponent* FShoreAct::Put(USceneComponent* On, const TCHAR* Shape, const FLinearColor& Color, const FVector& At, const FVector& Size, const FRotator& Turned)
{
	UStaticMeshComponent* S = NewObject<UStaticMeshComponent>(&T);
	S->SetStaticMesh(ShapeMesh(Shape));
	if (UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Atlas.M_Atlas")).TryLoad()))
	{
		UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Paint, S);
		M->SetVectorParameterValue("Tint", Color);
		M->SetScalarParameterValue("Rough", 0.6f);
		S->SetMaterial(0, M);
	}
	S->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	S->SetGenerateOverlapEvents(false);
	S->SetCanEverAffectNavigation(false);
	S->SetMobility(EComponentMobility::Movable);
	S->SetupAttachment(On);
	S->SetRelativeTransform(FTransform(Turned.Quaternion(), At, Size / 100.));
	S->RegisterComponent();
	T.Keep(S);
	return S;
}

UTextRenderComponent* FShoreAct::Write(USceneComponent* On, const TCHAR* Text, const FVector& At, float Size, const FColor& Color, float Yaw)
{
	UTextRenderComponent* W = NewObject<UTextRenderComponent>(&T);
	W->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	W->SetGenerateOverlapEvents(false);
	W->SetCanEverAffectNavigation(false);
	W->SetMobility(EComponentMobility::Movable);
	W->SetupAttachment(On);
	W->SetHorizontalAlignment(EHTA_Center);
	W->SetVerticalAlignment(EVRTA_TextCenter);
	W->SetWorldSize(Size);
	W->SetTextRenderColor(Color);
	W->SetRelativeLocationAndRotation(At, FRotator(0, Yaw, 0)); // text looks along +X
	W->SetText(FText::FromString(Text));
	W->RegisterComponent();
	T.Keep(W);
	return W;
}

void FShoreAct::Tint(UStaticMeshComponent* S, const FLinearColor& Color) { if (UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(S->GetMaterial(0))) M->SetVectorParameterValue("Tint", Color); }

void FShoreAct::Eyes(USceneComponent* On, const FVector& At, float Apart, float Size)
{
	for (const float X : { -Apart, Apart })
	{
		if (UStaticMeshComponent* White = Put(On, TEXT("Sphere"), FLinearColor(0.92f, 0.9f, 0.84f), At + FVector(X, 0, 0), FVector(Size, Size * 0.7f, Size * 1.1f))) White->bUseAttachParentBound = Cast<UStaticMeshComponent>(On) != nullptr;
		if (UStaticMeshComponent* Pupil = Put(On, TEXT("Sphere"), FLinearColor(0.015f, 0.015f, 0.02f), At + FVector(X * 0.94f, Size * 0.3f, -Size * 0.05f), FVector(Size * 0.42f, Size * 0.3f, Size * 0.5f))) Pupil->bUseAttachParentBound = Cast<UStaticMeshComponent>(On) != nullptr;
	}
}

void FShoreAct::Beat(float Dt)
{
	const bool bOut = T.IsKnockedOut();
	Clock += Dt;
	Sunk = FMath::FInterpConstantTo(Sunk, bOut ? 1.f : 0.f, Dt, bOut ? 0.8f : 1.6f);
	Bump = FMath::Max(Bump - Dt / FMath::Max(BumpSeconds, 0.05f), 0.f);
}
