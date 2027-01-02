// Where does a brand new buggy get to on this map, and how many of the chests that enemies lose lie there? Measured with the game's own collision.
// -ReachDrive=12 then drives a brand new buggy from the tank to so many of them, one after the other, without a boost.
// /Game/Maps/Ship -RoundTest=idle -Waves=Normal -ReachTest -nullrhi, and -ReachOut=<folder> also writes reach-<map>.bin.gz there, for data/.
#include "CoreMinimal.h"
#if !UE_BUILD_SHIPPING && !defined(WB_HARNESS)
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CarGround.h"
#include "CollisionQueryParams.h"
#include "Components/PrimitiveComponent.h"
#include "Containers/Ticker.h"
#include "Crowd.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/HitResult.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "LootField.h"
#include "MapActors.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Nonstop.h"
#include "RoundController.h"
#include "RoundGame.h"

namespace
{
	struct FReachTest
	{
		ARoundGame* R = nullptr; ABuggyPawn* Car = nullptr; const ADriveMap* Map = nullptr; UWorld* World = nullptr;
		FCarGround G;
		TArray<float> Z;
		/** The lowest water of a round, and how high it stands in the wave that is counted. */
		float Low = 0.f, WaterNow = 0.f;
		/** One bit for each of the 8 neighbours a car can drive to and come back from. */
		TArray<uint8> Links;
		FCollisionQueryParams Ask{ SCENE_QUERY_STAT(ReachTest), false };
		static constexpr float NoZ = -1e6f;
		/** What a new buggy climbs and comes down easily. */
		static constexpr float Steep = 0.5f;
		/** What it gets up at all. */
		static constexpr float Steepest = 0.8f;

		static const FIntPoint* Steps() { static const FIntPoint S[8] = { { 1, 0 }, { -1, 0 }, { 0, 1 }, { 0, -1 }, { 1, 1 }, { -1, -1 }, { 1, -1 }, { -1, 1 } }; return S; }
		int32 Next(int32 i, int32 k) const { const int32 X = i % G.W + Steps()[k].X, Y = i / G.W + Steps()[k].Y; return X < 0 || Y < 0 || X >= G.W || Y >= G.H ? INDEX_NONE : Y * G.W + X; }

		/** Whatever can be pushed aside or moves by itself doesn't count as a wall. */
		template <class F> bool Solid(FHitResult& Hit, F&& Try)
		{
			for (int32 i = 0; i < 12; ++i)
			{
				if (!Try(Hit)) return false;
				const UPrimitiveComponent* C = Hit.GetComponent();
				if (!C || C->Mobility != EComponentMobility::Movable) return true;
				Ask.AddIgnoredComponent(C);
			}
			return true;
		}

		bool Free(const FVector& A, const FVector& B)
		{
			// As wide as the car, from a kerb up to its roof.
			const FVector Up(0, 0, 135);
			FHitResult Hit;
			return !Solid(Hit, [&](FHitResult& H) { return World->SweepSingleByChannel(H, A + Up, B + Up, FQuat::Identity, ECC_Vehicle, FCollisionShape::MakeSphere(95.f), Ask); });
		}

		struct FOpen { float D; int32 I; };
		static bool Sooner(const FOpen& A, const FOpen& B) { return A.D < B.D; }
		float Long(int32 k) const { return k < 4 ? G.Cell : G.Cell * UE_SQRT_2; }

		/** Spreads from these squares over all that are allowed, and says how far each one is. */
		TArray<float> Spread(const TArray<int32>& From, const TArray<uint8>& Over, const TArray<uint8>& By, float Most = MAX_flt) const
		{
			TArray<float> Far; Far.Init(MAX_flt, Over.Num());
			TArray<FOpen> Open;
			for (const int32 i : From) { Far[i] = 0.f; Open.HeapPush({ 0.f, i }, Sooner); }
			while (Open.Num())
			{
				FOpen O; Open.HeapPop(O, Sooner);
				if (O.D > Far[O.I]) continue;
				for (int32 k = 0; k < 8; ++k)
				{
					const int32 j = Next(O.I, k);
					if (!(By[O.I] & (1 << k)) || !Over[j]) continue;
					if (const float Way = O.D + Long(k); Way < Far[j] && Way <= Most) { Far[j] = Way; Open.HeapPush({ Way, j }, Sooner); }
				}
			}
			return Far;
		}

		/** The biggest connected piece of these squares that comes this close to the tank. */
		TArray<uint8> Biggest(const TArray<uint8>& Of, const TArray<uint8>& By, float Near) const
		{
			const FVector2f Tank(R->Map().Tank.X, R->Map().Tank.Y);
			TArray<uint8> Todo = Of, Out; Out.Init(0, Of.Num());
			TArray<int32> Best;
			for (int32 s = 0; s < Of.Num(); ++s)
			{
				if (!Todo[s]) continue;
				TArray<int32> Piece{ s }; Todo[s] = 0;
				bool bNear = false;
				for (int32 n = 0; n < Piece.Num(); ++n)
				{
					const int32 i = Piece[n];
					bNear |= FVector2f::Distance(G.Middle(i), Tank) < Near;
					for (int32 k = 0; k < 8; ++k) if (By[i] & (1 << k)) if (const int32 j = Next(i, k); Todo[j]) { Todo[j] = 0; Piece.Add(j); }
				}
				if (bNear && Piece.Num() > Best.Num()) Best = MoveTemp(Piece);
			}
			for (const int32 i : Best) Out[i] = 1;
			return Out;
		}

		void Measure()
		{
			FWalkGrid& Grid = R->Crowd()->Grid;
			Grid.UseWave(1000); Low = FMath::Min(Grid.Water(), Map->WaterLevel); Grid.UseWave(1);
			Ask.AddIgnoredActor(Car);
			G.X0 = Grid.OriginX(); G.Y0 = -(Grid.OriginY() + Grid.Height() * Grid.CellSize());
			G.W = FMath::CeilToInt(Grid.Width() * Grid.CellSize() / G.Cell); G.H = FMath::CeilToInt(Grid.Height() * Grid.CellSize() / G.Cell);
			const int32 N = G.W * G.H;
			Z.Init(NoZ, N); Links.Init(0, N); G.Kind.Init(0, N); G.Way.Init(FCarGround::None, N);
			TArray<uint8> Loose, Flat; Loose.Init(0, N); Flat.Init(0, N);
			for (int32 i = 0; i < N; ++i)
			{
				const FVector2f M = G.Middle(i);
				if (!Grid.IsInside(M) || M.X < Map->PlayMin.X + 600. || M.X > Map->PlayMax.X - 600. || M.Y < Map->PlayMin.Y + 600. || M.Y > Map->PlayMax.Y - 600.) continue;
				const double H = Grid.HeightAt(M);
				FHitResult Hit;
				if (!Solid(Hit, [&](FHitResult& O) { return World->LineTraceSingleByChannel(O, FVector(M.X, M.Y, H + 220.), FVector(M.X, M.Y, H - 250.), ECC_Vehicle, Ask); })) continue;
				if (Hit.bStartPenetrating || Hit.ImpactNormal.Z < 0.7f || Hit.ImpactPoint.Z < Low - Map->MaxWaterDepth * .8f) continue;
				Z[i] = Hit.ImpactPoint.Z;
				Flat[i] = Hit.ImpactNormal.Z > 0.82f && Z[i] > Low - 60.f;
			}
			for (int32 i = 0; i < N; ++i) if (Z[i] > NoZ) for (int32 k = 0; k < 8; k += 2)
			{
				// One half of the ways. The other half is the same, backwards.
				const int32 j = Next(i, k);
				if (j == INDEX_NONE || Z[j] <= NoZ) continue;
				const float Up = FMath::Abs(Z[j] - Z[i]) / Long(k);
				if (Up > Steepest) continue;
				const FVector2f A = G.Middle(i), B = G.Middle(j);
				if (!Free(FVector(A.X, A.Y, Z[i]), FVector(B.X, B.Y, Z[j]))) continue;
				Loose[i] |= 1 << k; Loose[j] |= 1 << (k + 1);
				if (Up <= Steep && Flat[i] && Flat[j]) { Links[i] |= 1 << k; Links[j] |= 1 << (k + 1); }
			}
			// Wherever a car gets at all, also steeply or through a narrow gap.
			TArray<uint8> Any; Any.Init(0, N);
			for (int32 i = 0; i < N; ++i) Any[i] = Loose[i] != 0;
			Any = Biggest(Any, Loose, 5000.f);
			// Easily: every place on the way has all of its neighbours, so it is some six metres wide.
			TArray<uint8> Easy; Easy.Init(0, N);
			for (int32 i = 0; i < N; ++i) Easy[i] = Links[i] == 255;
			Easy = Biggest(Easy, Links, 5000.f);
			// How far the closest square is that isn't easy.
			constexpr int32 Wide = 7;
			TArray<float> Room; Room.Init(0.f, N);
			for (int32 i = 0; i < N; ++i) if (Easy[i])
			{
				float Least = Wide * G.Cell;
				for (int32 dy = -Wide; dy <= Wide; ++dy) for (int32 dx = -Wide; dx <= Wide; ++dx)
				{
					const int32 X = i % G.W + dx, Y = i / G.W + dy;
					if (X < 0 || Y < 0 || X >= G.W || Y >= G.H || !Easy[Y * G.W + X]) Least = FMath::Min(Least, FMath::Sqrt(float(dx * dx + dy * dy)) * G.Cell);
				}
				Room[i] = Least;
			}
			TArray<uint8> Broad; Broad.Init(0, N);
			for (int32 i = 0; i < N; ++i) Broad[i] = Room[i] >= 550.f;
			Broad = Biggest(Broad, Links, 6000.f);
			int32 All = 0; for (const uint8 B : Broad) All += B;
			// The gangways on which surfers land belong to them: everything that only a narrow place near the landing connects with the rest.
			TArray<uint8> Theirs; Theirs.Init(0, N);
			for (const FRoad& Road : R->Map().Roads)
			{
				const int32 Last = FMath::Min(130, Road.Points.Num() / 2);
				int32 Cut = INDEX_NONE, Cells = 0;
				for (int32 p = Last; p > 4 && Cut == INDEX_NONE; --p)
				{
					const FVector2f P = Road.Points[p], Ahead = (Road.Points[p + 4] - Road.Points[p - 4]).GetSafeNormal();
					const int32 Here = G.Of(P);
					if (Here == INDEX_NONE || Room[Here] > 1150.f) continue;
					const float Reach = Room[Here] + 450.f;
					TArray<uint8> Left = Broad;
					for (int32 i = 0; i < N; ++i) if (Left[i] && FVector2f::Distance(G.Middle(i), P) < Reach) Left[i] = 0;
					TArray<int32> From;
					for (int32 i = 0; i < N; ++i) if (Left[i] && FVector2f::Distance(G.Middle(i), Road.Points[0]) < 1500.f && ((G.Middle(i) - P) | Ahead) < 0.f) From.Add(i);
					const TArray<float> Far = Spread(From, Left, Links);
					int32 Many = 0; for (const float F : Far) Many += F < MAX_flt;
					if (Many > All / 8) continue; // there's another way around
					Cut = p; Cells = Many;
					for (int32 i = 0; i < N; ++i)
					{
						const FVector2f Off = G.Middle(i) - P;
						if (Far[i] < MAX_flt || (Off.Size() < Reach && (Off | Ahead) < 100.f) || (FVector2f::Distance(G.Middle(i), Road.Points[0]) < 2500.f && (Off | Ahead) < 0.f)) Theirs[i] = 1;
					}
				}
				UE_LOG(LogTemp, Display, TEXT("REACH: landing %s: %s"), *Road.DisplayName, Cut == INDEX_NONE ? TEXT("in the open") : *FString::Printf(TEXT("a narrow way of %d m, %d squares belong to the surfers"), Cut, Cells));
			}
			// On the ship a walk and nets run around the outside of the railing, and all gangways and a few gaps lead there. Nobody drives or fights out there, so a rim this wide belongs to the surfers too.
			if (const float Rim = ADriveMap::NameOf(World) == "Ship" ? 3600.f : 0.f; Rim > 0.f)
			{
				TArray<uint8> Out; Out.Init(0, N);
				TArray<int32> Sea;
				for (int32 i = 0; i < N; ++i) if (!Any[i] && (i % G.W == 0 || i % G.W == G.W - 1 || i < G.W || i >= N - G.W)) { Out[i] = 1; Sea.Add(i); }
				for (int32 n = 0; n < Sea.Num(); ++n) for (int32 k = 0; k < 4; ++k) if (const int32 j = Next(Sea[n], k); j != INDEX_NONE && !Any[j] && !Out[j]) { Out[j] = 1; Sea.Add(j); }
				const int32 Around = FMath::CeilToInt(Rim / G.Cell);
				int32 Many = 0;
				for (const int32 i : Sea)
				{
					bool bEdge = false;
					for (int32 k = 0; k < 4 && !bEdge; ++k) if (const int32 j = Next(i, k); j != INDEX_NONE) bEdge = !Out[j];
					if (!bEdge) continue;
					for (int32 dy = -Around; dy <= Around; ++dy) for (int32 dx = -Around; dx <= Around; ++dx)
					{
						const int32 X = i % G.W + dx, Y = i / G.W + dy;
						if (X < 0 || Y < 0 || X >= G.W || Y >= G.H || (dx * dx + dy * dy) * FMath::Square(G.Cell) > FMath::Square(Rim)) continue;
						if (const int32 j = Y * G.W + X; !Theirs[j]) { Theirs[j] = 1; Many += Any[j]; }
					}
				}
				UE_LOG(LogTemp, Display, TEXT("REACH: a rim of %.0f m around the outside belongs to the surfers, %d squares"), Rim / 100.f, Many);
			}
			for (int32 i = 0; i < N; ++i) if (Theirs[i]) Broad[i] = 0;
			Broad = Biggest(Broad, Links, 6000.f);
			TArray<int32> From; TArray<uint8> Ours; Ours.Init(0, N);
			for (int32 i = 0; i < N; ++i) { Ours[i] = Easy[i] && !Theirs[i]; if (Broad[i]) From.Add(i); }
			const TArray<float> Off = Spread(From, Ours, Links, 700.f);
			// How far it is to drive from the start.
			const FVector Start = Map->Start.GetLocation();
			int32 First = INDEX_NONE; float Near = MAX_flt;
			for (int32 i = 0; i < N; ++i) if (Easy[i]) if (const float Away = FVector2f::Distance(G.Middle(i), FVector2f(Start.X, Start.Y)); Away < Near) { Near = Away; First = i; }
			if (First == INDEX_NONE) { UE_LOG(LogTemp, Error, TEXT("REACH: nothing to drive on around the start")); return; }
			const TArray<float> Far = Spread({ First }, Easy, Links);
			for (int32 i = 0; i < N; ++i)
			{
				if (Any[i]) G.Kind[i] |= FCarGround::Drives;
				if (Far[i] < MAX_flt) G.Way[i] = uint16(FMath::Min(FMath::RoundToInt((Far[i] + Near) / 100.f), 65000));
				if (Off[i] < MAX_flt) G.Kind[i] |= FCarGround::Drives | FCarGround::Main;
			}
			// Room to stop and to drive on: five metres around it are driven on too, without an edge.
			for (int32 i = 0; i < N; ++i) if (G.Kind[i] & FCarGround::Main)
			{
				const FVector2f M = G.Middle(i);
				bool bGood = Z[i] > Low - 30. && M.X > Map->PlayMin.X + 2500. && M.X < Map->PlayMax.X - 2500. && M.Y > Map->PlayMin.Y + 2500. && M.Y < Map->PlayMax.Y - 2500.;
				for (int32 dy = -3; dy <= 3 && bGood; ++dy) for (int32 dx = -3; dx <= 3 && bGood; ++dx)
				{
					const float Away = FMath::Sqrt(float(dx * dx + dy * dy)) * G.Cell;
					if (Away > 560.f || Away < 1.f) continue;
					const int32 X = i % G.W + dx, Y = i / G.W + dy, j = Y * G.W + X;
					bGood = X >= 0 && Y >= 0 && X < G.W && Y < G.H && Easy[j] && FMath::Abs(Z[j] - Z[i]) < Away * 0.4f + 15.f;
				}
				if (bGood) G.Kind[i] |= FCarGround::Good;
			}
		}

		/** Close enough to touch a chest from somewhere a car can be. */
		bool Reached(const FVector& What, uint8 From) const
		{
			const int32 Around = FMath::CeilToInt(450.f / G.Cell);
			const int32 X = FMath::FloorToInt((What.X - G.X0) / G.Cell), Y = FMath::FloorToInt((What.Y - G.Y0) / G.Cell);
			for (int32 B = Y - Around; B <= Y + Around; ++B) for (int32 A = X - Around; A <= X + Around; ++A)
			{
				if (A < 0 || B < 0 || A >= G.W || B >= G.H) continue;
				const int32 i = B * G.W + A;
				if (!(G.Kind[i] & From)) continue;
				if (FVector2f::Distance(G.Middle(i), FVector2f(What.X, What.Y)) < 450.f && FMath::Abs(Z[i] + 60. - What.Z) < 400. && Z[i] > WaterNow - 100.) return true;
			}
			return false;
		}

		/** Where a chest landed until 2 January 2027: wherever a surfer can walk. */
		FVector Before(const FVector& Where) const
		{
			const FWalkGrid& Grid = R->Crowd()->Grid;
			constexpr double Room = 2500.;
			const FVector2f At(FMath::Clamp(Where.X, Map->PlayMin.X + Room, Map->PlayMax.X - Room), FMath::Clamp(Where.Y, Map->PlayMin.Y + Room, Map->PlayMax.Y - Room));
			FVector2f Near;
			if ((FVector2f::Distance(At, FVector2f(Where.X, Where.Y)) < 1.f && Grid.Left(At) >= 0.f) || !Grid.Nearest(At, ALootField::LandReach, Near)) return Where;
			return FVector(Near.X, Near.Y, R->Arms()->Floor(Near, Grid.HeightAt(Near) + 100.f, true));
		}

		void Count(int32 Wave)
		{
			R->Crowd()->Grid.UseWave(Wave); WaterNow = FMath::Max(R->Crowd()->Grid.Water(), Low);
			ALootField& Loot = *R->Loot();
			FRandomStream Dice(7);
			const TArray<FRoad>& Roads = R->Map().Roads;
			static const TCHAR* const Names[] = { TEXT("on their way"), TEXT("pushed back"), TEXT("thrown or flying"), TEXT("held at the landing") };
			for (int32 Kind = 0; Kind < 4; ++Kind)
			{
				int32 Hops = 0, Higher = 0, Blocked = 0; float Top = 0.f; FVector TopFrom = FVector::ZeroVector, TopTo = TopFrom;
				int32 Out = 0, Never = 0, Still = 0, Awkward = 0, Moved = 0, Stars = 0; double Most = 0.; constexpr int32 N = 2000;
				for (int32 n = 0; n < N; ++n)
				{
					const FRoad& Road = Roads[Dice.RandRange(0, Roads.Num() - 1)];
					const int32 Last = Road.Points.Num() - 1;
					// Where the water is, nobody has landed yet.
					int32 Dry = 0; while (Dry < Last - 60 && R->Crowd()->Grid.Left(Road.Points[Dry]) < 0.f) ++Dry;
					int32 i = Dice.RandRange(Dry, Kind == 3 ? FMath::Min(Dry + 60, Last) : Last);
					FVector2f P = Road.Points[i];
					const FVector2f Ahead = (Road.Points[FMath::Min(i + 3, Last)] - Road.Points[FMath::Max(i - 3, 0)]).GetSafeNormal(), Across(-Ahead.Y, Ahead.X);
					P += Across * Dice.FRandRange(-500.f, 500.f);
					if (Kind == 1 || Kind == 3) P += -Ahead * Dice.FRandRange(0.f, 2500.f) + Across * Dice.FRandRange(-1000.f, 1000.f);
					if (Kind == 2) { const float A = Dice.FRandRange(0.f, 2.f * PI); P += FVector2f(FMath::Cos(A), FMath::Sin(A)) * Dice.FRandRange(0.f, 6000.f); }
					const FVector Where(P.X, P.Y, R->Arms()->Floor(P, R->Crowd()->Grid.HeightAt(P) + 200.f, true)), Old = Before(Where), To = Loot.Landing(Where);
					const bool bIn = Reached(Old, FCarGround::Main);
					Never += !Reached(Old, FCarGround::Drives); Out += !bIn; Awkward += bIn && !G.IsGood(FVector2f(Old.X, Old.Y));
					Still += !Reached(To, FCarGround::Main) || !Loot.Ground().IsOpen(FVector2f(To.X, To.Y));
					const double Far = FVector::Dist2D(Where, To); Moved += Far > 100.; Most = FMath::Max(Most, Far);
					Stars += !Reached(Where, FCarGround::Drives);
					if (Far > 300.)
					{
						bool bFree = true;
						const FVector Start(Where.X, Where.Y, FMath::Max(Where.Z, double(WaterNow)));
						const float Peak = Loot.HopPeak(Start, To, &bFree), Usual = Far < FChest::BigHop ? 90.f + float(Far) * .09f : FMath::Min(200.f + float(Far) * .15f, ALootField::HopHigh * 100.f);
						++Hops; Blocked += !bFree; Higher += bFree && Peak > Usual + 1.f;
						if (bFree && Peak > Top) { Top = Peak; TopFrom = Start; TopTo = To; }
					}
				}
				UE_LOG(LogTemp, Display, TEXT("REACH: %s in wave %d, %s: of 100 chests %.1f lay outside of the open ground (%.1f where no car gets at all), %.1f more were tight or close to an edge. Now %.1f don't lie well, %.1f move, at most %.0f m. Of 100 stars %.1f are out of reach"),
					*ADriveMap::NameOf(World).ToString(), Wave, Names[Kind], Out * 100.f / N, Never * 100.f / N, Awkward * 100.f / N, Still * 100.f / N, Moved * 100.f / N, Most / 100., Stars * 100.f / N);
				UE_LOG(LogTemp, Display, TEXT("REACH: %s in wave %d, %s: %d of them jump, %d higher than usual because something is in the way, at most %.0f m (from %.0f %.0f to %.0f %.0f), %d find no free way"),
					*ADriveMap::NameOf(World).ToString(), Wave, Names[Kind], Hops, Higher, Top / 100.f, TopFrom.X / 100., TopFrom.Y / 100., TopTo.X / 100., TopTo.Y / 100., Blocked);
			}
		}

		/** A picture from above as text: . nothing, - surfers only, + a car gets there, # good for a chest. */
		void Draw(const FString& File) const
		{
			FString Out;
			for (int32 Y = 0; Y < G.H; ++Y)
			{
				for (int32 X = 0; X < G.W; ++X)
				{
					const int32 i = Y * G.W + X;
					Out += G.Kind[i] & FCarGround::Good ? TEXT("#") : G.Kind[i] & FCarGround::Main ? TEXT("=") : G.Kind[i] & FCarGround::Drives ? TEXT("+") : R->Crowd()->Grid.Left(G.Middle(i)) >= 0.f ? TEXT("-") : TEXT(".");
				}
				Out += TEXT("\n");
			}
			FFileHelper::SaveStringToFile(Out, *File);
		}

		// ---- a new buggy fetches some of them
		int32 Legs = 0, Leg = 0, Got = 0, Late = 0, Backs = 0, Stuck = 0, Seen = 0;
		float LegTime = 0.f, Rest = 0.f, Slow = 0.f, Reverse = 0.f, Longest = 0.f;
		FVector Chest = FVector::ZeroVector;
		TArray<FVector2f> Route;
		FRandomStream Luck{ 3 };

		FVector Lost(int32 Kind)
		{
			const TArray<FRoad>& Roads = R->Map().Roads;
			const FRoad& Road = Roads[Luck.RandRange(0, Roads.Num() - 1)];
			const int32 Last = Road.Points.Num() - 1, i = Luck.RandRange(0, Kind ? Last : FMath::Min(60, Last));
			const float A = Luck.FRandRange(0.f, 2.f * PI);
			const FVector2f P = Road.Points[i] + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Luck.FRandRange(0.f, Kind == 2 ? 6000.f : 1500.f);
			return FVector(P.X, P.Y, R->Arms()->Floor(P, R->Crowd()->Grid.HeightAt(P) + 200.f, true));
		}

		void Plan()
		{
			// The quickest way over what was measured, rather in the open.
			const FVector C = Car->GetActorLocation();
			const auto Closest = [&](const FVector& To) { int32 Best = INDEX_NONE; float Least = MAX_flt; for (int32 i = 0; i < G.Kind.Num(); ++i) if (G.Way[i] != FCarGround::None) if (const float D2 = FVector2f::DistSquared(G.Middle(i), FVector2f(To.X, To.Y)); D2 < Least) { Least = D2; Best = i; } return Best; };
			const int32 From = Closest(Chest), To = Closest(C);
			TArray<float> Far; Far.Init(MAX_flt, G.Kind.Num()); TArray<int32> Then; Then.Init(INDEX_NONE, G.Kind.Num());
			TArray<FOpen> Open; Far[From] = 0.f; Open.HeapPush({ 0.f, From }, Sooner);
			while (Open.Num())
			{
				FOpen O; Open.HeapPop(O, Sooner);
				if (O.I == To) break;
				if (O.D > Far[O.I]) continue;
				for (int32 k = 0; k < 8; ++k)
				{
					const int32 j = Next(O.I, k);
					if (!(Links[O.I] & (1 << k)) || G.Way[j] == FCarGround::None) continue;
					const float D2 = O.D + (k < 4 ? 1.f : UE_SQRT_2) * (G.Kind[j] & FCarGround::Good ? 1.f : 3.f);
					if (D2 < Far[j]) { Far[j] = D2; Then[j] = O.I; Open.HeapPush({ D2, j }, Sooner); }
				}
			}
			Route.Reset();
			for (int32 i = To; i != INDEX_NONE; i = Then[i]) Route.Add(G.Middle(i));
			Route.Add(FVector2f(Chest.X, Chest.Y));
		}

		void Begin()
		{
			FNonstop::bByHand = true;
			FRoundSetup S; S.Map = ADriveMap::NameOf(World); S.Difficulty = "Medium"; S.Car = "Buggy"; // nothing bought for it
			R->UseSetup(S); R->Restart();
			Car = R->Car();
			R->bEndlessHealth = true; // nobody defends the tank meanwhile
			R->Loot()->Decide = [](const TArray<FOffer>&) { return 0; };
			Car->OnRecover = [this](const TCHAR*) { ++Backs; return false; };
			Car->bAutoDrive = true;
			Rest = 2.f;
		}

		bool Drive(float Dt)
		{
			FBuggyInput In;
			const FVector C = Car->GetActorLocation();
			if (Rest > 0.f)
			{
				// Whoever has it stops, and must still stand on the map then.
				Rest -= Dt;
				In.Throttle = Car->GetState().ForwardSpeed > 300.f ? -1.f : 0.f;
				Car->AutoInput = In;
				if (Rest > 0.f) return true;
				if (Leg >= Legs)
				{
					UE_LOG(LogTemp, Display, TEXT("REACH: %s: a new buggy fetched %d of %d, the longest took %.0f s, %d too late, put back %d times, stuck %d times"), *ADriveMap::NameOf(World).ToString(), Got, Legs, Longest, Late, Backs, Stuck);
					return false;
				}
				const FVector Where = Lost(Leg % 3);
				R->Loot()->Clear();
				R->Loot()->Drop(Where, false, 1000.f);
				Chest = R->Loot()->Chests().Last().At; Seen = R->Loot()->Opened;
				Plan(); LegTime = Slow = Reverse = 0.f; ++Leg;
				return true;
			}
			LegTime += Dt;
			if (R->Loot()->Opened > Seen || LegTime > 150.f)
			{
				const bool bGot = R->Loot()->Opened > Seen;
				Got += bGot; Late += bGot && LegTime > ALootField::CarrierSeconds(); Longest = FMath::Max(Longest, LegTime);
				UE_LOG(LogTemp, Display, TEXT("REACH: leg %d: %s at %.0f %.0f after %.0f s, %.0f m from the tank, %d surfers around, stuck %d times and put back %d times so far"), Leg, bGot ? TEXT("fetched") : TEXT("NOT fetched"), Chest.X / 100., Chest.Y / 100., LegTime, G.Far(FVector2f(Chest.X, Chest.Y)), R->Crowd()->Alive(), Stuck, Backs);
				Rest = 3.f;
				return true;
			}
			// Towards a point some way ahead on the route.
			int32 Here = 0; float Least = MAX_flt;
			for (int32 i = 0; i < Route.Num(); ++i) if (const float D2 = FVector2f::DistSquared(Route[i], FVector2f(C.X, C.Y)); D2 < Least) { Least = D2; Here = i; }
			if (Least > FMath::Square(2500.f)) { Plan(); return true; }
			const float Speed = Car->GetState().Velocity.Size2D();
			const FVector2f Ahead = Route[FMath::Min(Here + 4 + FMath::RoundToInt(Speed * .5f / G.Cell), Route.Num() - 1)];
			const float Turn = FMath::FindDeltaAngleDegrees(Car->GetActorForwardVector().Rotation().Yaw, FVector(Ahead.X - C.X, Ahead.Y - C.Y, 0).Rotation().Yaw);
			if (Reverse > 0.f) { Reverse -= Dt; In.Throttle = -1.f; In.Steer = Turn > 0.f ? -1.f : 1.f; }
			else
			{
				In.Steer = FMath::Clamp(Turn / 25.f, -1.f, 1.f);
				In.Throttle = FMath::Abs(Turn) > 50.f && Speed > 900.f ? -.4f : 1.f;
				Slow = Speed < 120.f ? Slow + Dt : 0.f;
				if (Slow > 2.f) { Slow = 0.f; Reverse = 1.4f; ++Stuck; }
			}
			Car->AutoInput = In;
			return true;
		}

		float Wait = 3.f;
		bool Tick(float Dt)
		{
			World = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr;
			const ARoundController* PC = World ? Cast<ARoundController>(World->GetFirstPlayerController()) : nullptr;
			R = PC ? PC->GetRound() : nullptr;
			Car = R ? R->Car() : nullptr;
			if (!Car || !R->Crowd() || !R->Crowd()->Grid.IsLoaded() || (Wait -= Dt) > 0.f) return true;
			if (Legs) { if (Drive(Dt)) return true; FPlatformMisc::RequestExit(false); return false; }
			for (TActorIterator<ADriveMap> It(World); It; ++It) Map = *It;
			if (!Map) return true;
			const FName Name = ADriveMap::NameOf(World);
			const double Began = FPlatformTime::Seconds();
			Measure();
			UE_LOG(LogTemp, Display, TEXT("REACH: %s: %d x %d squares, a car gets to %d, %d are good for a chest, the farthest %.0f m from the tank, measured in %.1f s"), *Name.ToString(), G.W, G.H, G.Count(FCarGround::Drives), G.Count(FCarGround::Good), G.Farthest(), FPlatformTime::Seconds() - Began);
			if (FString Folder; FParse::Value(FCommandLine::Get(), TEXT("ReachOut="), Folder))
			{
				const FString File = Folder / FString::Printf(TEXT("reach-%s"), *Name.ToString().ToLower());
				UE_LOG(LogTemp, Display, TEXT("REACH: %s %s"), *File, G.Save(File + TEXT(".bin.gz")) ? TEXT("written") : TEXT("could NOT be written"));
				Draw(File + TEXT(".txt"));
			}
			Count(1);
			if (Map->WaterLevel > Low + 100.f) for (const int32 Wave : { 7, 15 }) Count(Wave);
			R->Crowd()->Grid.UseWave(1);
			if (FParse::Value(FCommandLine::Get(), TEXT("ReachDrive="), Legs) && Legs > 0) { Begin(); return true; }
			FPlatformMisc::RequestExit(false);
			return false;
		}
	};
	FDelayedAutoRegisterHelper StartReachTest(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		if (!FParse::Param(FCommandLine::Get(), TEXT("ReachTest"))) return;
		const TSharedRef<FReachTest> Test = MakeShared<FReachTest>();
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Test](float Dt) { return Test->Tick(Dt); }));
	});
}
#endif
