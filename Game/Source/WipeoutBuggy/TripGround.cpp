#include "TripGround.h"

#include "Async/Async.h"
#include "Components/CapsuleComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/StaticMesh.h"
#include "UObject/StrongObjectPtr.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "PhysicalMaterials/PhysicalMaterial.h"
#include "ProceduralMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "TripFar.h"
#include "TripLight.h"
#include "TripSettings.h"

namespace TripGround
{
	constexpr int32 Steps = 32, Row = Steps + 1, Radius = 4;
	constexpr double Step = 300., Width = Step * Steps;
	FIntPoint Key(double X, double Y) { return { int32(FMath::FloorToDouble(X / Width)), int32(FMath::FloorToDouble(Y / Width)) }; }
	FVector Origin(FIntPoint K) { return FVector(K.X * Width, K.Y * Width, 0.); }
	int32 Distance(FIntPoint A, FIntPoint B) { return FMath::Max(FMath::Abs(A.X - B.X), FMath::Abs(A.Y - B.Y)); }

	double On(const TArray<FVector>& H, double AtX, double AtY)
	{
		const double X = FMath::Clamp(AtX / Step, 0., Steps - .001), Y = FMath::Clamp(AtY / Step, 0., Steps - .001);
		const int32 I = int32(X), J = int32(Y), A = J * Row + I;
		const double U = X - I, V = Y - J;
		if (U + V <= 1.) return H[A].Z * (1. - U - V) + H[A + 1].Z * U + H[A + Row].Z * V;
		return H[A + Row + 1].Z * (U + V - 1.) + H[A + 1].Z * (1. - V) + H[A + Row].Z * (1. - U);
	}

	struct FTile
	{
		TArray<FVector> Points, Normals;
		TArray<FColor> Paint;
		/** What the ground's material works its lines out from, see FLandLook. */
		TArray<FVector2D> Look[4];
		TArray<FLandThing> Things;
		/** What lies on the ground: patterns on the humps, ice, and water with a surface of its own. */
		struct FSheet
		{
			TArray<FVector> Points, Up;
			TArray<FColor> Paint;
			void Finish(const FVector& Base)
			{
				for (int32 i = 0; i < Points.Num(); i += 3)
				{
					const FVector N = ((Points[i + 2] - Points[i]) ^ (Points[i + 1] - Points[i])).GetSafeNormal();
					for (int32 c = 0; c < 3; ++c) { Up.Add(N); Points[i + c] -= Base; }
				}
			}
		} Sheets[3];
		int32 Zone = 0;
		FTile(const FEndlessLand& Land, const FLandScenery& Scenery, FIntPoint K, float More)
		{
			const FVector Base = Origin(K);
			// A one-sample apron gives neighbouring meshes exactly the same normals along the join.
			float Z[Row + 2][Row + 2];
			for (int32 Y = -1; Y <= Row; ++Y) for (int32 X = -1; X <= Row; ++X)
				Z[Y + 1][X + 1] = Land.Height(FVector2D(Base.X + X * Step, Base.Y + Y * Step));
			Points.Reserve(Row * Row); Normals.Reserve(Row * Row); Paint.Reserve(Row * Row);
			for (int32 Y = 0; Y < Row; ++Y) for (int32 X = 0; X < Row; ++X)
			{
				const FVector P(X * Step, Y * Step, Z[Y + 1][X + 1]);
				const FVector Up = FVector(Z[Y + 1][X] - Z[Y + 1][X + 2], Z[Y][X + 1] - Z[Y + 2][X + 1], Step * 2.).GetSafeNormal();
				Points.Add(P); Normals.Add(Up);
				const FVector2D At(Base + P);
				const FLandMix Mix = Land.MixAt(At);
				const FLandLook L = Land.LookAt(Mix, At, P.Z, Up);
				FColor C = Land.Paint(Mix, At, P.Z, Up, false).ToFColorSRGB();
				C.A = uint8(FMath::Clamp(L.Own * 255.f, 0.f, 255.f));
				Paint.Add(C);
				Look[0].Add(L.Piste); Look[1].Add(L.DesertMoon); Look[2].Add(L.SnowDeck); Look[3].Add(L.PoolAirport);
			}
			Zone = Land.MixAt(FVector2D(Base.X + Width * .5, Base.Y + Width * .5)).Main;
			Scenery.OnTile(K, More, Things);
			for (FLandThing& T : Things)
			{
				// On the triangles and not on the formula, or half of them would float.
				T.At -= Base;
				T.At.Z = On(Points, T.At.X, T.At.Y);
			}
			FTripGround::MakeHumps(Land, K, Sheets[0].Points, Sheets[0].Paint);
			FSheet All;
			FTripGround::MakeWater(Land, K, All.Points, All.Paint);
			for (int32 i = 0; i < All.Points.Num(); i += 3)
			{
				// The valley's lakes are frozen.
				const bool bIce = Land.ZoneAt(FVector2D(All.Points[i])).Pattern == ELandPattern::Pistes;
				FSheet& S = Sheets[bIce ? 1 : 2];
				for (int32 c = 0; c < 3; ++c) { S.Points.Add(All.Points[i + c]); S.Paint.Add(All.Paint[i + c]); }
			}
			for (FSheet& S : Sheets) S.Finish(Base);
		}
	};

	/** All of one model on one tile, a component for each of its pieces. */
	struct FGroup
	{
		TArray<UInstancedStaticMeshComponent*> Parts;
		TArray<int32> Slots;
	};

	struct FPiece
	{
		UProceduralMeshComponent* Mesh = nullptr;
		/** One for each of FTile's sheets. */
		UProceduralMeshComponent* Sheets[3] = {};
		TArray<FVector> Points;
		TArray<FLandThing> Things;
		TMap<int32, FGroup> Groups;
		TSet<int32> Down;
	};

	struct FSightPiece
	{
		FLandThing Thing;
		TArray<UStaticMeshComponent*> Parts;
		UCapsuleComponent* Pillar = nullptr;
		/** Below 1 while it makes room for the camera. */
		float Size = 1.f, Hold = 0.f, Seen = 1.f;
		bool bThin = false;
	};

	struct FPillar
	{
		FVector2D At;
		double Radius, Low, High;
	};

	class FStream final : public FTripGround
	{
		AActor& Owner;
		TSharedPtr<const FEndlessLand> Land;
		TArray<int32> Triangles;
		TMap<FIntPoint, FPiece> Live;
		TArray<FPiece> Pool;
		TMap<FIntPoint, TFuture<FTile>> Jobs;
		TArray<FIntPoint> Wanted;
		FIntPoint Center = FIntPoint(MAX_int32, MAX_int32);
		TStrongObjectPtr<UMaterialInterface> Paint, Skins[3];
		TStrongObjectPtr<UMaterialInstanceDynamic> Own, Water;
		FVector SunWas = FVector::ZeroVector;
		FTripLight Light;
		FTripFar Distant;
		float Belts = -1.f, Detail = -1.f, Roads = -1.f, Lamps = -1.f;
		FString PaintName;
		bool bWasWater = true;
		TSharedPtr<const FLandScenery> Things;
		/** The pieces of every model, and what has to be taken off a place so that the first one stands on it in its middle. */
		TArray<TArray<TStrongObjectPtr<UStaticMesh>>> Models;
		TArray<FVector> Foot;
		TMap<int32, TArray<FGroup>> Spare;
		TMap<FIntPoint, FSightPiece> Sights, Giants;
		TArray<UCapsuleComponent*> Pillars;
		TArray<FPillar> Hard;
		TArray<FVector> Rooms;
		TArray<FLandFall> Falls;
		TArray<uint8> Toys;
		FIntPoint PatchNow = FIntPoint(MAX_int32, MAX_int32), SquareNow = PatchNow;
		FVector WasAt = FVector::ZeroVector, LastEye = FVector::ZeroVector;
		int32 Knocked = 0;
		/** Something in the way. Copies of one model share a paint, so while it is see-through a twin with a paint of its own stands in for it. */
		struct FShy { FIntPoint Tile = FIntPoint(0, 0); int32 Slot = 0; float Size = 1.f, Hold = 0.f, Seen = 1.f; TArray<UStaticMeshComponent*> Twins; };
		TArray<FShy> Shy;
		TArray<UStaticMeshComponent*> FreeTwins;
		/** What a house the camera looks through wears on every map. */
		TStrongObjectPtr<UMaterialInterface> ThinPaint;
		bool bWasSolid = true;
		TArray<TStrongObjectPtr<UPhysicalMaterial>> Surfaces;
		TWeakObjectPtr<AActor> Sky;
		int32 Made = 0;

		FTransform Stand(const FLandThing& T, int32 Part, const FQuat& Turn = FQuat::Identity) const
		{
			const FLandModel& M = Things->Models()[T.Model];
			const FQuat Q = Turn * FRotator(0., T.Yaw, 0.).Quaternion();
			FTransform X(Q, T.At - FVector(0., 0., M.Sink * 100.), FVector(T.Scale));
			X.AddToTranslation(X.TransformVector(FVector(0., 0., M.Lift[Part] * 100.) - Foot[T.Model]));
			return X;
		}

		bool IsToy(int32 Model, uint8 Least = 1) const { return Toys.IsValidIndex(Model) && Toys[Model] >= Least; }

		void SetToys(const TArray<uint8>& Of) override { Toys = Of; }

		void ToysNear(const FVector& At, float Reach, TArray<FLandToy>& Out) const override
		{
			for (const auto& Pair : Live)
			{
				const FVector Base = Origin(Pair.Key);
				if (FMath::Abs(Base.X + Width * .5 - At.X) > Reach + Width * .5 || FMath::Abs(Base.Y + Width * .5 - At.Y) > Reach + Width * .5) continue;
				for (int32 i = 0; i < Pair.Value.Things.Num(); ++i)
				{
					const FLandThing& T = Pair.Value.Things[i];
					if (IsToy(T.Model) && !Pair.Value.Down.Contains(i) && FVector::DistSquared2D(Base + T.At, At) < FMath::Square(Reach)) Out.Add({ Pair.Key, i, T.Model, 0, Base + T.At, T.Yaw, T.Scale });
				}
			}
			for (int32 Of = 1; Of < 3; ++Of) for (const auto& Pair : Of == 1 ? Sights : Giants)
				if (const FLandThing& T = Pair.Value.Thing; IsToy(T.Model)) Out.Add({ Pair.Key, 0, T.Model, Of, T.At, T.Yaw, T.Scale }); // seen from everywhere, so they always move
		}

		void Pose(const FLandToy& Toy, int32 Part, const FTransform& Move) override
		{
			const auto Put = [&](const FLandThing& T, int32 P) { return FTransform(Move.GetRotation(), Move.GetTranslation() * 100., Move.GetScale3D()) * Stand(T, P); };
			if (Toy.Of)
			{
				FSightPiece* S = (Toy.Of == 1 ? Sights : Giants).Find(Toy.Tile);
				if (!S || S->Thing.Model != Toy.Model) return;
				FLandThing T = S->Thing;
				T.Scale *= S->Size;
				for (int32 P = 0, Of = 0; P < Models[T.Model].Num(); ++P)
				{
					if (!Models[T.Model][P].Get() || !S->Parts.IsValidIndex(Of)) continue;
					if (Part < 0 || Part == P) S->Parts[Of]->SetWorldTransform(Put(T, P));
					++Of;
				}
				return;
			}
			FPiece* P = Live.Find(Toy.Tile);
			if (!P || !P->Things.IsValidIndex(Toy.Slot) || P->Things[Toy.Slot].Model != Toy.Model || P->Down.Contains(Toy.Slot)) return;
			// What makes room for the camera right now is moved there.
			if (Shy.ContainsByPredicate([&](const FShy& F) { return F.Tile == Toy.Tile && F.Slot == Toy.Slot; })) return;
			const FGroup* G = P->Groups.Find(Toy.Model);
			const int32 At = G ? G->Slots.Find(Toy.Slot) : INDEX_NONE;
			if (At != INDEX_NONE) for (int32 i = 0; i < G->Parts.Num(); ++i) if (Part < 0 || Part == i) G->Parts[i]->UpdateInstanceTransform(At, Put(P->Things[Toy.Slot], i), false, true, true);
		}

		UCapsuleComponent* MakePillar()
		{
			UCapsuleComponent* C = NewObject<UCapsuleComponent>(&Owner);
			C->SetMobility(EComponentMobility::Movable);
			C->SetCollisionProfileName(TEXT("BlockAll"));
			C->SetCollisionObjectType(ECC_WorldStatic);
			C->SetGenerateOverlapEvents(false);
			C->RegisterComponent();
			return C;
		}

		/** An upright pillar. Its round ends stay below the ground and above the roof. */
		FPillar Raise(UCapsuleComponent* C, const FLandThing& T, const FVector& At)
		{
			const FLandModel& M = Things->Models()[T.Model];
			const float Share = M.Scale > 0.f ? T.Scale / M.Scale : 1.f, R = M.Solid * 100.f * Share, H = M.SolidHigh * 100.f * Share;
			C->SetCapsuleSize(R, H * .5f + R);
			C->SetWorldLocation(At + FVector(0., 0., H * .5));
			// Only a giant stops the camera. The rest makes room for it, and a hut behind the car used to push it right up to the wheels.
			C->SetCollisionResponseToChannel(ECC_Camera, M.Kind == FLandModel::EKind::Giant ? ECR_Block : ECR_Ignore);
			C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
			return { FVector2D(At), R, At.Z, At.Z + H };
		}

		/** Takes out what stands in the circles that have to stay free. True if there was something. */
		bool Free(TArray<FLandThing>& Of, FIntPoint K) const
		{
			if (Rooms.IsEmpty()) return false;
			const FVector Base = Origin(K);
			return Of.RemoveAll([&](const FLandThing& T)
			{
				for (const FVector& R : Rooms) if (FVector::DistSquared2D(Base + T.At, FVector(R.X, R.Y, 0.)) < R.Z * R.Z) return true;
				return false;
			}) > 0;
		}

		void Plant(FPiece& P, FIntPoint K)
		{
			TMap<int32, TArray<FTransform>> Where;
			for (int32 i = 0; i < P.Things.Num(); ++i)
			{
				const int32 Model = P.Things[i].Model;
				if (!P.Groups.Contains(Model)) P.Groups.Add(Model, Take(Model));
				P.Groups[Model].Slots.Add(i);
			}
			for (auto& Pair : P.Groups) for (int32 Part = 0; Part < Pair.Value.Parts.Num(); ++Part)
			{
				TArray<FTransform> All;
				All.Reserve(Pair.Value.Slots.Num());
				for (const int32 Slot : Pair.Value.Slots) All.Add(Stand(P.Things[Slot], Part));
				Pair.Value.Parts[Part]->SetWorldLocation(Origin(K));
				Pair.Value.Parts[Part]->AddInstances(All, false, false, false);
			}
		}

		FGroup Take(int32 Model)
		{
			if (TArray<FGroup>* Free = Spare.Find(Model)) if (!Free->IsEmpty()) return Free->Pop(EAllowShrinking::No);
			FGroup G;
			const FLandModel& M = Things->Models()[Model];
			for (const TStrongObjectPtr<UStaticMesh>& Shape : Models[Model])
			{
				if (!Shape.Get()) continue;
				UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(&Owner);
				C->SetStaticMesh(Shape.Get());
				C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				C->SetGenerateOverlapEvents(false);
				// A field's lightest shape is a plain box, made for rows without a gap. With gaps it looks like bricks.
				if (M.Kind == FLandModel::EKind::Field) C->SetForcedLodModel(1);
				if (M.Kind == FLandModel::EKind::Field || M.Kind == FLandModel::EKind::Tuft || M.Kind == FLandModel::EKind::Bed) { C->SetCastShadow(false); C->SetCullDistances(9000, 14000); }
				else if (M.Kind == FLandModel::EKind::Small) C->SetCullDistances(15000, 26000);
				C->RegisterComponent();
				G.Parts.Add(C);
			}
			return G;
		}

		void Clear(FPiece& P)
		{
			for (auto& Pair : P.Groups)
			{
				for (UInstancedStaticMeshComponent* C : Pair.Value.Parts) C->ClearInstances();
				Pair.Value.Slots.Reset();
				Spare.FindOrAdd(Pair.Key).Add(MoveTemp(Pair.Value));
			}
			P.Groups.Reset(); P.Things.Reset(); P.Down.Reset();
		}

		void Store(FPiece& P)
		{
			P.Mesh->SetVisibility(false);
			for (UProceduralMeshComponent* C : P.Sheets) C->SetVisibility(false);
			P.Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Clear(P);
			Pool.Add(MoveTemp(P));
		}

		/** Pillars for the houses and rocks around the car, and a list of them for the crowd. */
		void Harden()
		{
			Hard.Reset();
			int32 Used = 0;
			if (TripSettings::bSolid) for (auto& Pair : Live)
			{
				if (Distance(Pair.Key, Center) > 1) continue;
				for (const FLandThing& T : Pair.Value.Things)
				{
					const FLandModel& M = Things->Models()[T.Model];
					if (M.Kind != FLandModel::EKind::Big || M.Solid <= 0.f) continue;
					const FVector Post = FRotator(0., T.Yaw, 0.).RotateVector(FVector(M.PostX, M.PostY, 0.) * 100.);
					for (int32 Side = Post.IsZero() ? 1 : 0; Side < 2; ++Side)
					{
						if (Used == Pillars.Num()) Pillars.Add(MakePillar());
						Hard.Add(Raise(Pillars[Used++], T, Origin(Pair.Key) + T.At + Post * (Side ? 1. : -1.)));
					}
				}
			}
			for (int32 i = Used; i < Pillars.Num(); ++i) Pillars[i]->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			for (auto* Of : { &Sights, &Giants }) for (auto& Pair : *Of)
			{
				if (!Pair.Value.Pillar) continue;
				const FPillar P = Raise(Pair.Value.Pillar, Pair.Value.Thing, Pair.Value.Thing.At);
				if (TripSettings::bSolid) Hard.Add(P); else Pair.Value.Pillar->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			}
		}

		static FIntPoint PatchAt(const FVector& P)
		{
			constexpr double Size = FEndlessLand::ZoneSize * 100.;
			return { int32(FMath::FloorToDouble(P.X / Size + .5)), int32(FMath::FloorToDouble(P.Y / Size + .5)) };
		}

		void ShowSights(const FVector& Car, bool bAll)
		{
			constexpr int32 Far = 2;
			const FIntPoint Here = PatchAt(Car);
			bool bChanged = false;
			if (Here != PatchNow) for (auto It = Sights.CreateIterator(); It; ++It) if (Distance(It.Key(), Here) > Far)
			{
				Raze(It.Value());
				It.RemoveCurrent();
				bChanged = true;
			}
			PatchNow = Here;
			for (int32 Y = -Far; Y <= Far; ++Y) for (int32 X = -Far; X <= Far; ++X)
			{
				const FIntPoint K = Here + FIntPoint(X, Y);
				if (Sights.Contains(K) || (bChanged && !bAll)) continue; // one for each picture is plenty
				FSightPiece P;
				if (!Things->Sight(K, P.Thing)) continue;
				Build(P);
				Sights.Add(K, MoveTemp(P));
				bChanged = true;
			}
			// The giants are seen from twice as far, and there are few of them.
			constexpr double Wide = FLandScenery::GiantStep * 100.;
			const FIntPoint Square(FMath::FloorToInt32((Car.X + FEndlessLand::ZoneSize * 50.) / Wide), FMath::FloorToInt32((Car.Y + FEndlessLand::ZoneSize * 50.) / Wide));
			if (Square != SquareNow) for (auto It = Giants.CreateIterator(); It; ++It) if (Distance(It.Key(), Square) > 2)
			{
				Raze(It.Value());
				It.RemoveCurrent();
				bChanged = true;
			}
			SquareNow = Square;
			for (int32 Y = -2; Y <= 2; ++Y) for (int32 X = -2; X <= 2; ++X)
			{
				const FIntPoint K = Square + FIntPoint(X, Y);
				if (Giants.Contains(K) || (bChanged && !bAll)) continue;
				FSightPiece P;
				if (!Things->Giant(K, P.Thing)) continue;
				Build(P);
				Giants.Add(K, MoveTemp(P));
				bChanged = true;
			}
			if (bChanged) Harden();
		}

		static void Raze(FSightPiece& P)
		{
			for (UStaticMeshComponent* C : P.Parts) C->DestroyComponent();
			if (P.Pillar) P.Pillar->DestroyComponent();
		}

		void Build(FSightPiece& P)
		{
			const auto& Shapes = Models[P.Thing.Model];
			for (int32 i = 0; i < Shapes.Num(); ++i)
			{
				if (!Shapes[i].Get()) continue;
				UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(&Owner);
				C->SetMobility(EComponentMobility::Movable);
				C->SetStaticMesh(Shapes[i].Get());
				C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
				C->SetGenerateOverlapEvents(false);
				C->SetWorldTransform(Stand(P.Thing, i));
				C->RegisterComponent();
				P.Parts.Add(C);
			}
			if (Things->Models()[P.Thing.Model].Solid > 0.f) P.Pillar = MakePillar();
		}

		/** Whatever the car touches falls over, away from it. */
		void Knock(const FVector& Car, float Dt)
		{
			const FVector2D Moved(Car - WasAt);
			WasAt = Car;
			for (int32 i = Falls.Num() - 1; i >= 0; --i)
			{
				FLandFall& F = Falls[i];
				FPiece* P = Live.Find(F.Tile);
				if (F.Time >= 7.f || F.Size <= .01f || !P || !P->Things.IsValidIndex(F.Slot)) { Falls.RemoveAtSwap(i, EAllowShrinking::No); continue; }
				// It is down at 1. After that it only watches for a while whether the camera comes by.
				const float Was = F.Time, Full = F.Size;
				F.Time += Dt * (F.Time < 1.f ? 2.6f : 1.f);
				const double Down = FMath::Min(F.Time, 1.f);
				F.Turn = FQuat(FVector(-F.Away.Y, F.Away.X, 0.), FMath::DegreesToRadians(84. * Down * Down));
				const FGroup& G = P->Groups[P->Things[F.Slot].Model];
				const int32 At = G.Slots.Find(F.Slot);
				FLandThing T = P->Things[F.Slot];
				const FVector S = T.At + Origin(F.Tile) - LastEye, To = Car - LastEye;
				const double Along = (S.X * To.X + S.Y * To.Y) / FMath::Max(To.X * To.X + To.Y * To.Y, 1.);
				if (TripSettings::bClearView && (F.Size < 1.f || (Along > -.2 && Along < .95 && FVector2D(S - To * Along).Size() < 450.))) F.Size = FMath::Max(F.Size - Dt * 7.f, .01f);
				if (Was >= 1.f && F.Size == Full) continue;
				T.Scale *= F.Size;
				for (int32 Part = 0; Part < G.Parts.Num(); ++Part) G.Parts[Part]->UpdateInstanceTransform(At, Stand(T, Part, F.Turn), false, true, true);
			}
			// Standing still or put somewhere else: nothing to hit.
			const double Way = Moved.Size();
			if (Way < 1. || Way > 1500.) return;
			const FVector2D Ahead = Moved / Way;
			for (int32 Y = -1; Y <= 1; ++Y) for (int32 X = -1; X <= 1; ++X)
			{
				const FIntPoint K = Key(Car.X + X * 260., Car.Y + Y * 260.);
				if ((X || Y) && K == Center) continue;
				FPiece* P = Live.Find(K);
				if (!P) continue;
				const FVector Local = Car - Origin(K);
				for (int32 i = 0; i < P->Things.Num(); ++i)
				{
					const FLandThing& T = P->Things[i];
					const double DX = T.At.X - Local.X, DY = T.At.Y - Local.Y;
					if (DX * DX + DY * DY > 235. * 235. || Local.Z - T.At.Z > 330. || P->Down.Contains(i)) continue;
					const FLandModel::EKind Kind = Things->Models()[T.Model].Kind;
					if (Kind == FLandModel::EKind::Big || IsToy(T.Model, 2)) continue;
					P->Down.Add(i);
					FLandFall F;
					F.Tile = K; F.Slot = i;
					F.Away = (Ahead * 1.4 + FVector2D(DX, DY).GetSafeNormal()).GetSafeNormal();
					Falls.Add(F);
					if (Kind == FLandModel::EKind::Small) ++Knocked;
				}
			}
		}

		/** A house, a rock or a parked plane between the camera and the car, or around the camera. A corner or a wing tip doesn't count. Eye and To are where T counts from. */
		bool Hides(const FLandThing& T, const FVector& Eye, const FVector& To) const
		{
			for (int32 Part = 0; Part < Models[T.Model].Num(); ++Part)
			{
				const UStaticMesh* M = Models[T.Model][Part].Get();
				if (!M) continue;
				const FTransform X = Stand(T, Part);
				const FBox B = M->GetBoundingBox();
				const FVector A = X.InverseTransformPosition(Eye), E = X.InverseTransformPosition(Eye + To), Mid = B.GetCenter(), Half = B.GetExtent();
				if (B.ExpandBy(120. / FMath::Max(T.Scale, .01f)).IsInside(A)) return true;
				const FVector Core(Half.X * .65, Half.Y * .65, Half.Z);
				if (FMath::LineBoxIntersection(FBox(Mid - Core, Mid + Core), A, E, E - A)) return true;
			}
			return false;
		}

		/** What stands between the camera and the car, or around the camera, turns see-through for a moment. Without the paint for that it shrinks out of the way. */
		void ClearView(const FVector& Car, float Dt)
		{
			FVector Eye = Car; FRotator Aim;
			const APlayerController* PC = Owner.GetWorld()->GetFirstPlayerController();
			if (PC && TripSettings::bClearView) PC->GetPlayerViewPoint(Eye, Aim);
			LastEye = Eye;
			const FVector To = Car + FVector(0., 0., 60.) - Eye;
			const double Way = To.Size();
			// Most of the fight is in front of the car, so what hides the first metres there makes room too.
			const FVector Fight = To + FVector(To.X, To.Y, 0.).GetSafeNormal() * 1400.;
			if (Way > 200. && Way < 4000.) for (int32 Y = -1; Y <= 1; ++Y) for (int32 X = -1; X <= 1; ++X)
			{
				const FIntPoint K = Key(Car.X + X * 1500., Car.Y + Y * 1500.);
				if ((X || Y) && K == Center) continue;
				const FPiece* P = Live.Find(K);
				if (!P) continue;
				const FVector From = Eye - Origin(K);
				for (int32 i = 0; i < P->Things.Num(); ++i)
				{
					const FLandThing& T = P->Things[i];
					const FLandModel::EKind Kind = Things->Models()[T.Model].Kind;
					const bool bBig = Kind == FLandModel::EKind::Big;
					if ((!bBig && Kind != FLandModel::EKind::Small) || FVector2D(T.At - From).SizeSquared() > FMath::Square(Way + (bBig ? 3500. : 2000.)) || P->Down.Contains(i)) continue;
					if (bBig)
					{
						if (!Hides(T, From, To) && !Hides(T, From, Fight)) continue;
						FShy* House = Shy.FindByPredicate([&](const FShy& F) { return F.Tile == K && F.Slot == i; });
						if (!House) { House = &Shy.AddDefaulted_GetRef(); House->Tile = K; House->Slot = i; }
						House->Hold = .6f;
						continue;
					}
					const FVector S = T.At - From;
					// Along 1 is the car. What stands next to the line behind it, towards the fight, counts as well.
					const double Along = FMath::Clamp((S.X * To.X + S.Y * To.Y) / FMath::Max(To.X * To.X + To.Y * To.Y, 1.), 0., 1. + 1400. / Way), Off = FVector2D(S - To * Along).Size(), Up = To.Z * FMath::Min(Along, 1.) - S.Z;
					double Wide = 0., High = 0.;
					for (const TStrongObjectPtr<UStaticMesh>& M : Models[T.Model]) if (M)
					{
						const FBox B = M->GetBoundingBox();
						Wide = FMath::Max(Wide, B.GetExtent().Size2D() * .7 * T.Scale); High = FMath::Max(High, B.GetSize().Z * T.Scale);
					}
					// What stands in the first half of the way fills the picture, even beside the car.
					if (High > 350. && Along < 1. && FVector2D(S).Size() < Way + Wide) Wide += Way * (.6 - .4 * Along);
					// A crown or a parasol hides the car, a thin trunk below it doesn't.
					if (Up > High + 60. || Off > (Up > High * Things->Models()[T.Model].Crown - 40. ? Wide + 110. : FMath::Min(Wide, 60.) + 40.)) continue;
					FShy* Known = Shy.FindByPredicate([&](const FShy& F) { return F.Tile == K && F.Slot == i; });
					if (!Known) { Known = &Shy.AddDefaulted_GetRef(); Known->Tile = K; Known->Slot = i; }
					Known->Hold = .4f;
				}
			}
			for (auto* Group : { &Sights, &Giants }) for (TPair<FIntPoint, FSightPiece>& Pair : *Group)
			{
				FSightPiece& P = Pair.Value;
				P.Hold -= Dt;
				if (Way > 200. && Way < 4000. && FVector2D(P.Thing.At - Car).SizeSquared() < FMath::Square(Way + (Group == &Giants ? 16000. : 5000.)) && (Hides(P.Thing, Eye, To) || Hides(P.Thing, Eye, Fight))) P.Hold = .8f;
				const bool bFade = CanFade();
				P.Seen = Fade(P.Seen, P.Hold > 0.f && bFade, Dt);
				if (P.Seen < 1.f)
				{
					if (!P.bThin) for (UStaticMeshComponent* C : P.Parts) WearThin(C);
					P.bThin = true;
					for (UStaticMeshComponent* C : P.Parts) Show(C, P.Seen);
				}
				else if (P.bThin) { P.bThin = false; for (UStaticMeshComponent* C : P.Parts) C->EmptyOverrideMaterials(); }
				const float Was = P.Size;
				P.Size = FMath::Clamp(P.Size + (P.Hold > 0.f && !bFade ? -6.f : 2.5f) * Dt, .02f, 1.f);
				if (P.Size == Was) continue;
				FLandThing T = P.Thing;
				T.Scale *= P.Size;
				for (int32 Part = 0, Of = 0; Part < Models[T.Model].Num(); ++Part) if (Models[T.Model][Part].Get() && P.Parts.IsValidIndex(Of)) P.Parts[Of++]->SetWorldTransform(Stand(T, Part));
			}
			for (int32 i = Shy.Num() - 1; i >= 0; --i)
			{
				FShy& F = Shy[i];
				FPiece* P = Live.Find(F.Tile);
				if (!P || !P->Things.IsValidIndex(F.Slot) || P->Down.Contains(F.Slot)) { DropTwins(F); Shy.RemoveAtSwap(i, EAllowShrinking::No); continue; } // one that falls is moved in Knock
				F.Hold -= Dt;
				const bool bFade = CanFade();
				FLandThing T = P->Things[F.Slot];
				F.Seen = Fade(F.Seen, F.Hold > 0.f && bFade, Dt);
				const bool bTwin = F.Seen < 1.f, bSwap = bTwin == F.Twins.IsEmpty();
				if (bSwap) { if (bTwin) MakeTwins(F, T, Origin(F.Tile)); else DropTwins(F); }
				for (UStaticMeshComponent* C : F.Twins) Show(C, F.Seen);
				const float Was = F.Size;
				F.Size = FMath::Clamp(F.Size + (F.Hold > 0.f && !bFade ? -6.f : 3.f) * Dt, .02f, 1.f);
				if (F.Size == Was && !bSwap && bTwin) continue;
				T.Scale *= bTwin ? .001f : F.Size;
				const FGroup& G = P->Groups[T.Model];
				const int32 At = G.Slots.Find(F.Slot);
				for (int32 Part = 0; Part < G.Parts.Num(); ++Part) G.Parts[Part]->UpdateInstanceTransform(At, Stand(T, Part), false, true, true);
				if (F.Size >= 1.f && !bTwin) Shy.RemoveAtSwap(i, EAllowShrinking::No);
			}
		}

		bool CanFade() const { return TripSettings::bSeeThrough && ThinPaint.Get(); }

		void WearThin(UStaticMeshComponent* C) const
		{
			for (int32 i = 0; i < C->GetNumMaterials(); ++i)
			{
				UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(ThinPaint.Get(), C);
				M->CopyMaterialUniformParameters(C->GetMaterial(i));
				M->SetScalarParameterValue("Seen", 1.f);
				C->SetMaterial(i, M);
			}
		}

		static void Show(UStaticMeshComponent* C, float Seen)
		{
			for (int32 i = 0; i < C->GetNumMaterials(); ++i) if (UMaterialInstanceDynamic* M = Cast<UMaterialInstanceDynamic>(C->GetMaterial(i))) M->SetScalarParameterValue("Seen", Seen);
		}

		/** Quickly away, softly back. */
		static float Fade(float Seen, bool bInTheWay, float Dt)
		{
			const float To = bInTheWay ? FMath::Clamp(TripSettings::SeenThrough, 0.f, 1.f) : 1.f;
			Seen = FMath::FInterpTo(Seen, To, Dt, To < Seen ? 14.f : 5.f);
			return To >= 1.f && Seen > .98f ? 1.f : Seen;
		}

		void MakeTwins(FShy& F, const FLandThing& T, const FVector& Base)
		{
			for (int32 Part = 0; Part < Models[T.Model].Num(); ++Part)
			{
				UStaticMesh* Shape = Models[T.Model][Part].Get();
				if (!Shape) continue;
				UStaticMeshComponent* C = FreeTwins.IsEmpty() ? nullptr : FreeTwins.Pop(EAllowShrinking::No);
				if (!C)
				{
					C = NewObject<UStaticMeshComponent>(&Owner);
					C->SetMobility(EComponentMobility::Movable);
					C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
					C->SetGenerateOverlapEvents(false);
					C->RegisterComponent();
				}
				C->SetStaticMesh(Shape);
				WearThin(C);
				FTransform X = Stand(T, Part);
				X.AddToTranslation(Base);
				C->SetWorldTransform(X);
				C->SetVisibility(true);
				F.Twins.Add(C);
			}
		}

		void DropTwins(FShy& F)
		{
			for (UStaticMeshComponent* C : F.Twins) { C->SetVisibility(false); C->EmptyOverrideMaterials(); FreeTwins.Add(C); }
			F.Twins.Reset();
		}

		void Place(FIntPoint K, FTile&& T, bool bAsync)
		{
			FPiece P;
			if (!Pool.IsEmpty()) P = Pool.Pop(EAllowShrinking::No);
			else
			{
				P.Mesh = NewObject<UProceduralMeshComponent>(&Owner);
				P.Mesh->SetMobility(EComponentMobility::Movable);
				P.Mesh->SetCollisionProfileName(TEXT("BlockAll"));
				P.Mesh->SetCollisionObjectType(ECC_WorldStatic);
				P.Mesh->bUseComplexAsSimpleCollision = true;
				P.Mesh->SetCastShadow(false);
				P.Mesh->SetMaterial(0, Paint.Get());
				P.Mesh->RegisterComponent();
				for (int32 i = 0; i < 3; ++i)
				{
					UProceduralMeshComponent*& C = P.Sheets[i];
					C = NewObject<UProceduralMeshComponent>(&Owner);
					C->SetMobility(EComponentMobility::Movable);
					C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
					C->SetCastShadow(false);
					C->SetMaterial(0, Skins[i == 2 && !bWasWater ? 0 : i].Get());
					C->RegisterComponent();
				}
			}
			P.Mesh->SetWorldLocation(Origin(K));
			P.Mesh->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
			P.Mesh->bUseAsyncCooking = bAsync;
			P.Mesh->SetPhysMaterialOverride(Surfaces[T.Zone].Get());
			P.Mesh->CreateMeshSection(0, T.Points, Triangles, T.Normals, T.Look[0], T.Look[1], T.Look[2], T.Look[3], T.Paint, {}, true);
			P.Mesh->SetVisibility(true);
			for (int32 s = 0; s < 3; ++s)
			{
				const FTile::FSheet& S = T.Sheets[s];
				P.Sheets[s]->SetVisibility(!S.Points.IsEmpty());
				if (S.Points.IsEmpty()) { P.Sheets[s]->ClearAllMeshSections(); continue; }
				TArray<int32> Corners;
				Corners.Reserve(S.Points.Num());
				for (int32 i = 0; i < S.Points.Num(); ++i) Corners.Add(i);
				P.Sheets[s]->SetWorldLocation(Origin(K));
				P.Sheets[s]->CreateMeshSection(0, S.Points, Corners, S.Up, {}, S.Paint, {}, false);
			}
			P.Points = MoveTemp(T.Points);
			P.Things = MoveTemp(T.Things);
			Free(P.Things, K);
			Plant(P, K);
			Live.Add(K, MoveTemp(P));
			++Made;
		}
		/** Its own materials come with the Blank level. Before that was built again everything is plain paint. */
		static UMaterialInterface* Load(const TCHAR* Name)
		{
			const FString Path = TEXT("/Game/Art/Materials/");
			if (UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr, *(Path + Name + TEXT(".") + Name))) return M;
			UE_LOG(LogTemp, Warning, TEXT("Road Trip has no %s, so it uses plain paint. Test-Trip.ps1 -NewLevel makes it"), Name);
			return LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_Painted.M_Painted"));
		}
		/** The lands that no map has bring a ground of their own. They never share a tile with another land, so one paint is enough at a time. */
		void WearPaint()
		{
			const ELandPattern Is = Land->AllZones()[Land->MainLand()].Pattern;
			const TCHAR* Name = Is == ELandPattern::Park ? TEXT("M_TripPark") : Is == ELandPattern::City ? TEXT("M_TripCity") : Is == ELandPattern::Nap ? TEXT("M_TripNap") : TEXT("M_TripGround");
			if (Own.Get() && PaintName == Name) return;
			PaintName = Name;
			Own.Reset(UMaterialInstanceDynamic::Create(Load(Name), &Owner));
			Paint.Reset(Own.Get());
			for (auto& Pair : Live) Pair.Value.Mesh->SetMaterial(0, Paint.Get());
			for (FPiece& P : Pool) P.Mesh->SetMaterial(0, Paint.Get());
			Belts = Detail = Roads = Lamps = -1.f; // it hasn't heard of any of them yet
		}
	public:
		FStream(AActor& Actor, TSharedPtr<const FEndlessLand> Source) : Owner(Actor), Land(Source),
			Light(Actor, Source), Distant(Actor), Things(MakeShared<FLandScenery>(Source))
		{
			WearPaint();
			Skins[0].Reset(Load(TEXT("MI_TripSkin"))); Skins[1].Reset(Load(TEXT("MI_TripIce"))); Water.Reset(UMaterialInstanceDynamic::Create(Load(TEXT("MI_TripWater")), &Owner));
			Skins[2].Reset(Water.Get());
			ThinPaint.Reset(LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_Thin.M_Thin")));
			for (TActorIterator<AStaticMeshActor> It(Owner.GetWorld()); It; ++It) if (It->ActorHasTag("TripSky")) Sky = *It;
			for (const FLandZone& Z : Land->AllZones())
			{
				Surfaces.Emplace(NewObject<UPhysicalMaterial>(&Owner));
				Surfaces.Last()->SurfaceType = EPhysicalSurface(FMath::Clamp(Z.Surface, 1, 5));
			}
			for (const FLandModel& M : Things->Models())
			{
				auto& Shapes = Models.AddDefaulted_GetRef();
				for (const FString& Piece : M.Pieces) Shapes.Emplace(LoadObject<UStaticMesh>(nullptr, *(TEXT("/Game/Art/") + Piece + TEXT(".") + FPaths::GetCleanFilename(Piece))));
				FVector& F = Foot.Add_GetRef(FVector::ZeroVector);
				if (!Shapes[0].Get()) { UE_LOG(LogTemp, Warning, TEXT("Road Trip has no model %s"), *M.Pieces[0]); continue; }
				const FBox Box = Shapes[0]->GetBoundingBox();
				F.Z = Box.Min.Z;
				// Some pieces of the maps keep their place on the map inside the model. A palm that only leans keeps its trunk where it is.
				if (FMath::Abs(Box.GetCenter().X) > Box.GetSize().X * .5 || FMath::Abs(Box.GetCenter().Y) > Box.GetSize().Y * .5) { F.X = Box.GetCenter().X; F.Y = Box.GetCenter().Y; }
			}
			for (int32 Y = 0; Y < Steps; ++Y) for (int32 X = 0; X < Steps; ++X)
			{
				const int32 A = Y * Row + X;
				Triangles.Append({ A, A + Row, A + 1, A + 1, A + Row, A + Row + 1 });
			}
			for (int32 Y = -1; Y <= 1; ++Y) for (int32 X = -1; X <= 1; ++X)
				Place({X,Y}, FTile(*Land, *Things, {X,Y}, TripSettings::Scenery), false);
		}

		void Follow(const FVector& Car) override
		{
			if (Sky.IsValid()) Sky->SetActorLocation(Car);
			Light.Follow(Car, Owner.GetWorld()->GetDeltaSeconds());
			if (Own.Get() && (Belts != TripSettings::Belts || Detail != TripSettings::GroundDetail || Roads != TripSettings::Roads || Lamps != TripSettings::Lamps))
			{
				Own->SetScalarParameterValue("Belts", Belts = TripSettings::Belts);
				Own->SetScalarParameterValue("Detail", Detail = TripSettings::GroundDetail);
				Own->SetScalarParameterValue("Roads", Roads = TripSettings::Roads);
				Own->SetScalarParameterValue("Lamps", Lamps = TripSettings::Lamps);
			}
			if (Water.Get() && !SunWas.Equals(Light.SunDir(), .002))
			{
				SunWas = Light.SunDir();
				Water->SetVectorParameterValue("Sun", FLinearColor(-SunWas));
				Water->SetVectorParameterValue("SunColor", Light.SunColor());
			}
			if (bWasWater != TripSettings::bWater)
			{
				bWasWater = TripSettings::bWater;
				for (auto& Pair : Live) Pair.Value.Sheets[2]->SetMaterial(0, Skins[bWasWater ? 2 : 0].Get());
				for (FPiece& P : Pool) P.Sheets[2]->SetMaterial(0, Skins[bWasWater ? 2 : 0].Get());
			}
			const FIntPoint Here = Key(Car.X, Car.Y);
			if (Here != Center)
			{
				Center = Here;
				for (auto It = Live.CreateIterator(); It; ++It) if (Distance(It.Key(), Here) > Radius)
				{
					Store(It.Value());
					It.RemoveCurrent();
				}
				Wanted.Reset();
				for (int32 Y = -Radius; Y <= Radius; ++Y) for (int32 X = -Radius; X <= Radius; ++X)
				{
					const FIntPoint K = Here + FIntPoint(X, Y);
					if (!Live.Contains(K) && !Jobs.Contains(K)) Wanted.Add(K);
				}
				Harden();
				Wanted.Sort([Here](FIntPoint A, FIntPoint B) { return Distance(A, Here) > Distance(B, Here); });
			}
			Distant.Follow(Land, FVector2D((Here.X + .5) * Width, (Here.Y + .5) * Width), Radius, Paint.Get());
			for (auto It = Jobs.CreateIterator(); It; ++It) if (It.Value().IsReady())
			{
				if (Distance(It.Key(), Here) <= Radius) { auto Tile = It.Value().Get(); Place(It.Key(), MoveTemp(Tile), true); if (Distance(It.Key(), Center) <= 1) Harden(); } // the car may be next to it already
				It.RemoveCurrent();
				break; // at most one render upload and collision cook per picture
			}
			while (Jobs.Num() < 2 && !Wanted.IsEmpty())
			{
				const FIntPoint K = Wanted.Pop(EAllowShrinking::No);
				Jobs.Add(K, Async(EAsyncExecution::ThreadPool, [Source = Land, Scene = Things, K, More = TripSettings::Scenery] { return FTile(*Source, *Scene, K, More); }));
			}
			Tidy(Car);
		}

		void Tidy(const FVector& Car)
		{
			if (bWasSolid != TripSettings::bSolid) { bWasSolid = TripSettings::bSolid; Harden(); }
			ShowSights(Car, false);
			Knock(Car, Owner.GetWorld()->GetDeltaSeconds());
			ClearView(Car, Owner.GetWorld()->GetDeltaSeconds());
		}

		void PrepareLanding(const FVector& Car) override
		{
			// Only F1 teleports can cross the whole ring at once.
			Follow(Car);
			for (int32 Y = -1; Y <= 1; ++Y) for (int32 X = -1; X <= 1; ++X)
			{
				const FIntPoint K = Center + FIntPoint(X, Y);
				if (Live.Contains(K)) continue;
				Wanted.Remove(K);
				Jobs.Remove(K);
				Place(K, FTile(*Land, *Things, K, TripSettings::Scenery), false);
			}
			ShowSights(Car, true);
			Harden();
		}

		void Change(TSharedPtr<const FEndlessLand> To) override
		{
			Jobs.Reset(); // what the workers still make of the old land is thrown away
			Wanted.Reset();
			Falls.Reset();
			for (FShy& F : Shy) DropTwins(F);
			Shy.Reset();
			for (auto& Pair : Live) Store(Pair.Value);
			Live.Reset();
			// Most of what grows here grows nowhere else, and a long trip would take all of it along.
			for (auto& Pair : Spare) while (Pair.Value.Num() > 4) for (UInstancedStaticMeshComponent* C : Pair.Value.Pop(EAllowShrinking::No).Parts) C->DestroyComponent();
			for (auto* Of : { &Sights, &Giants }) { for (auto& Pair : *Of) Raze(Pair.Value); Of->Reset(); }
			Hard.Reset();
			Rooms.Reset();
			Knocked = 0;
			Land = To;
			WearPaint();
			Things = MakeShared<FLandScenery>(To); // the same tables, so its models have the same numbers
			Light.Change(To);
			Distant.Drop();
			Center = PatchNow = SquareNow = FIntPoint(MAX_int32, MAX_int32);
			WasAt = To->Start().GetLocation();
			PrepareLanding(WasAt);
		}

		bool IsWhole() const override { return Jobs.IsEmpty() && Wanted.IsEmpty(); }

		void MakeRoom(const TArray<FVector>& Circles) override
		{
			Rooms = Circles;
			bool bAny = false;
			for (auto& Pair : Live)
			{
				FPiece& P = Pair.Value;
				TArray<FLandThing> Stay;
				// What lies on the ground already is gone with it, so that nothing gets up again.
				for (int32 i = 0; i < P.Things.Num(); ++i) if (!P.Down.Contains(i)) Stay.Add(P.Things[i]);
				if (!Free(Stay, Pair.Key)) continue;
				Falls.RemoveAll([&](const FLandFall& F) { return F.Tile == Pair.Key; });
				for (int32 i = Shy.Num() - 1; i >= 0; --i) if (Shy[i].Tile == Pair.Key) { DropTwins(Shy[i]); Shy.RemoveAtSwap(i, EAllowShrinking::No); }
				Clear(P);
				P.Things = MoveTemp(Stay);
				Plant(P, Pair.Key);
				bAny = true;
			}
			if (bAny) Harden();
		}

		void Replant() override
		{
			for (auto& Pair : Live)
			{
				Clear(Pair.Value);
				FTile T(*Land, *Things, Pair.Key, TripSettings::Scenery);
				Pair.Value.Things = MoveTemp(T.Things);
				Free(Pair.Value.Things, Pair.Key);
				Plant(Pair.Value, Pair.Key);
			}
			Falls.Reset();
			for (FShy& F : Shy) DropTwins(F);
			Shy.Reset();
			Harden();
		}

		void AllSights(TArray<TPair<FIntPoint, FLandThing>>& Out) const override
		{
			for (const auto& Pair : Sights) Out.Emplace(Pair.Key, Pair.Value.Thing);
		}

		const FLandScenery& Scenery() const override { return *Things; }
		const TArray<FLandFall>& Falling() const override { return Falls; }
		int32 TakeKnocked() override { const int32 N = Knocked; Knocked = 0; return N; }

		bool PushOut(FVector& At, float Body) const override
		{
			bool bAny = false;
			for (const FPillar& P : Hard)
			{
				const FVector2D To(At.X - P.At.X, At.Y - P.At.Y);
				const double Room = P.Radius + Body, Far = To.SizeSquared();
				if (Far >= Room * Room || At.Z > P.High || At.Z < P.Low - 1500.) continue;
				const FVector2D Out = Far > 1. ? To / FMath::Sqrt(Far) : FVector2D(1., 0.);
				At.X = P.At.X + Out.X * Room; At.Y = P.At.Y + Out.Y * Room;
				bAny = true;
			}
			return bAny;
		}

		bool NearestSight(const FVector& At, FIntPoint& Patch, FLandThing& Thing, const TSet<FIntPoint>* Not) const override
		{
			double Best = TNumericLimits<double>::Max();
			for (const auto& Pair : Sights)
			{
				if (Not && Not->Contains(Pair.Key)) continue;
				const double D = FVector::DistSquared2D(Pair.Value.Thing.At, At);
				if (D < Best) { Best = D; Patch = Pair.Key; Thing = Pair.Value.Thing; }
			}
			return Best < TNumericLimits<double>::Max();
		}

		float Floor(const FVector2f& At) const override
		{
			const FIntPoint K = Key(At.X, At.Y);
			const FPiece* P = Live.Find(K);
			if (!P) return Land->Height(At);
			return On(P->Points, At.X - K.X * Width, At.Y - K.Y * Width);
		}
		int32 Built() const override { return Made; }
	};
}

TSharedPtr<FTripGround> FTripGround::Make(AActor& Owner, TSharedPtr<const FEndlessLand> Land)
{
	return MakeShared<TripGround::FStream>(Owner, Land);
}

void FTripGround::MakeHumps(const FEndlessLand& Land, FIntPoint K, TArray<FVector>& Points, TArray<FColor>& Paint)
{
	using namespace TripGround;
	const FVector Base = Origin(K);
	TArray<TPair<FVector2D, int32>> Humps;
	Land.HumpsIn(FVector2D(Base), Width, Humps);
	// The ground's own triangles, wherever they are: a hump may reach over the edge of its tile.
	const auto Floor = [&](const FVector2D& P)
	{
		const double X = P.X / Step, Y = P.Y / Step, I = FMath::FloorToDouble(X), J = FMath::FloorToDouble(Y), U = X - I, V = Y - J;
		const auto Z = [&](int32 DX, int32 DY) { return double(Land.Height(FVector2D((I + DX) * Step, (J + DY) * Step))); };
		return U + V <= 1. ? Z(0, 0) * (1. - U - V) + Z(1, 0) * U + Z(0, 1) * V : Z(1, 1) * (U + V - 1.) + Z(1, 0) * (1. - V) + Z(0, 1) * (1. - U);
	};
	constexpr int32 Wedges = 24, Rings = 6;
	static const FColor Red(236, 58, 48), White(250, 246, 232), Yellow(255, 196, 38), Blue(36, 130, 226), Orange(255, 138, 30), Cheese(255, 206, 74), Rind(240, 160, 40), Dark(38, 42, 52), Sand(255, 214, 140), Rust(150, 52, 30), Green(84, 168, 62), Navy(24, 84, 190);
	for (const TPair<FVector2D, int32>& Hump : Humps)
	{
		const FLandZone& Z = Land.AllZones()[Hump.Value];
		FVector At[Rings + 1][Wedges];
		for (int32 R = 0; R <= Rings; ++R) for (int32 W = 0; W < Wedges; ++W)
		{
			const double Away = FEndlessLand::HumpRadius * 97. * R / Rings, Turn = W * 2. * UE_PI / Wedges;
			const FVector2D P = Hump.Key + FVector2D(FMath::Cos(Turn), FMath::Sin(Turn)) * Away;
			At[R][W] = FVector(P.X, P.Y, Floor(P) + 16.);
		}
		for (int32 R = 0; R < Rings; ++R) for (int32 W = 0; W < Wedges; ++W)
		{
			const int32 Slice = W / 4, Half = W / 2, Next = (W + 1) % Wedges;
			FColor C;
			switch (Z.Pattern)
			{
			case ELandPattern::Strata: C = R < 2 ? Sand : R < 4 ? Rust : Orange; break;                                     // a target for daredevils
			case ELandPattern::Pistes: C = R < 2 ? Red : R < 4 ? White : Navy; break;
			case ELandPattern::Planks: C = R < 2 ? White : R == Rings - 1 ? White : Slice & 1 ? White : Red; break;         // a life ring
			case ELandPattern::Airfield: C = R < 1 ? Yellow : ((Half + R / 2) & 1) ? Dark : Yellow; break;                  // hazard stripes
			case ELandPattern::Fields: C = R < 1 ? Green : (Half & 1) ? Orange : FColor(226, 104, 20); break;               // a pumpkin
			case ELandPattern::Park: C = R < 1 ? White : ((Half + R * 2) % 4 < 2) ? FColor(255, 92, 150) : FColor(255, 240, 214); break;     // a lollipop somebody dropped
			default:
				if (Z.AirGravity < .9f) C = R == Rings - 1 ? Rind : ((W * 7 + R * 5) % 11 < 2) ? Rind : Cheese;             // a cheese with holes
				else C = R < 1 ? White : Slice & 1 ? White : Slice == 0 ? Red : Slice == 2 ? Yellow : Blue;                 // a beach ball
			}
			const FVector &A = At[R][W], &B = At[R][Next], &D = At[R + 1][W], &E = At[R + 1][Next];
			if (R) { Points.Append({ A, B, D, B, E, D }); for (int32 i = 0; i < 6; ++i) Paint.Add(C); }
			else { Points.Append({ A, E, D }); for (int32 i = 0; i < 3; ++i) Paint.Add(C); }
		}
	}
}

void FTripGround::MakeWater(const FEndlessLand& Land, FIntPoint K, TArray<FVector>& Points, TArray<FColor>& Paint)
{
	using namespace TripGround;
	const FVector Base = Origin(K);
	bool bAny = false;
	for (int32 i = 0; i < 9 && !bAny; ++i)
	{
		const FLandMix Mix = Land.MixAt(FVector2D(Base.X + (i % 3) * Width * .5, Base.Y + (i / 3) * Width * .5));
		for (int32 Z = 0; Z < Mix.Num; ++Z) bAny |= Land.AllZones()[Mix.Zone[Z]].Pool > -99.f || Land.AllZones()[Mix.Zone[Z]].Pattern == ELandPattern::Planks;
	}
	if (!bAny) return;
	TArray<FVector> Top;
	TArray<FColor> Look;
	TArray<bool> bWet;
	Top.Reserve(Row * Row); Look.Reserve(Row * Row); bWet.Reserve(Row * Row);
	for (int32 Y = 0; Y < Row; ++Y) for (int32 X = 0; X < Row; ++X)
	{
		const FVector2D P(Base.X + X * Step, Base.Y + Y * Step);
		const FLandMix Mix = Land.MixAt(P);
		const float Ground = Land.Height(P), Z = Land.WaterAt(P, Mix, Ground), Deep = (Z - Ground) * .01f;
		FColor C = Land.AllZones()[Mix.Main].Water.ToFColorSRGB();
		C.A = uint8(FMath::Clamp((Deep + 1.2f) * 70.f, 0.f, 250.f));
		Top.Add(FVector(P.X, P.Y, Z)); Look.Add(C); bWet.Add(Deep > 0.f);
	}
	for (int32 Y = 0; Y < Steps; ++Y) for (int32 X = 0; X < Steps; ++X)
	{
		const int32 A = Y * Row + X;
		// The same two triangles as the ground, or the shore would have teeth.
		for (const FIntVector& T : { FIntVector(A, A + Row, A + 1), FIntVector(A + 1, A + Row, A + Row + 1) })
		{
			if (!bWet[T.X] && !bWet[T.Y] && !bWet[T.Z]) continue;
			Points.Append({ Top[T.X], Top[T.Y], Top[T.Z] });
			Paint.Append({ Look[T.X], Look[T.Y], Look[T.Z] });
		}
	}
}

void FTripGround::MakeTile(const FEndlessLand& Land, const FLandScenery& Scenery, FIntPoint K, TArray<FVector>& Points, TArray<FColor>& Paint, TArray<FLandThing>& Things)
{
	TripGround::FTile T(Land, Scenery, K, TripSettings::Scenery);
	Points = MoveTemp(T.Points); Paint = MoveTemp(T.Paint); Things = MoveTemp(T.Things);
}
