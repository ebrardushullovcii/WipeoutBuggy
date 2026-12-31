// The round's shared height map, looked at from outside: is it right on every map, and does it stay right when the ground changes.
// Run with: python3 harness/harness.py heights
#include "Stage.h"
#include "BuildFraming.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameData.h"
#include "HeightCache.h"
#include "MapTables.h"
#include "MapTrick.h"
#include "MovingWater.h"
#include "Misc/CommandLine.h"
#include "RoundController.h"
#include "RoundGame.h"
#include <cstdio>
#include <functional>
#include <map>
#include <string>
#include <vector>

namespace
{
	std::vector<std::string> Failed;
	void Expect(bool bCond, const std::string& Msg) { if (!bCond) Failed.push_back(Msg); }
	std::string Str(const FString& S) { return TCHAR_TO_UTF8(*S); }
	constexpr float Dt = 1.f / 30.f;

	struct FRoundHere
	{
		UWorld* W = nullptr; ARoundGame* R = nullptr;
		void Step(float Seconds) { for (float T = 0.f; T < Seconds; T += Dt) W->Step(Dt); }
	};

	FRoundHere Open(FName Map, int32 Wave, int32 Seed)
	{
		FRoundHere H;
		H.W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), Seed);
		for (TActorIterator<AActor> It(H.W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy();
		const ARoundController* PC = Cast<ARoundController>(H.W->GetFirstPlayerController());
		H.R = PC ? PC->GetRound() : nullptr;
		if (!H.R) return H;
		FRoundSetup S;
		S.Map = Map; S.Difficulty = "Medium";
		H.R->UseSetup(S);
		H.R->Restart();
		if (Wave > 0) H.R->SkipTo(Wave);
		return H;
	}

	// Kites fly straight to the tank, even across deep water. Use the actual grid
	// on each map, including water levels before and after the Dam drains.
	void BirdStars()
	{
		const float Reach = FGameData::Get().Car("Buggy", {}).PickupRadius * 100.f;
		int32 Moved = 0, Kept = 0;
		for (const TCHAR* Name : { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski"), TEXT("Moon") })
		{
			FRoadMap Map;
			FWalkGrid Grid;
			if (!Map.Load(Name) || !Grid.Load(Name, Map.Tank)) { Expect(false, "missing star grid " + Str(Name)); continue; }
			for (int Wave : { 5, 9, 13, 21 })
			{
				Grid.UseWave(Wave);
				for (const FRoad& Road : Map.Roads)
				{
					const FVector2f Start = Road.At(0.f);
					for (int i = 0; i < 100; ++i)
					{
						const FVector2f Point = Start + (Map.Tank - Start) * (i * .01f);
						const float Z = FMath::Max(Grid.HeightAt(Point), Grid.Water());
						const FVector Down(Point.X, Point.Y, Z);
						const FVector Land = FXpDrop::BirdLanding(Grid, Down, Reach);
						FVector2f Closest;
						const bool InReach = Grid.Left(Point) >= 0.f || Grid.Nearest(Point, Reach - .001f, Closest);
						if (Land == Down)
						{
							++Kept;
							Expect(InReach, Str(Name) + " left a gull's star out of reach");
						}
						else
						{
							++Moved;
							const FVector2f End(Land.X, Land.Y);
							Expect(Grid.Left(End) >= 0.f && FMath::Abs(Land.Z - Grid.HeightAt(End)) < FXpDrop::PickupHeight, Str(Name) + " moved a star off the route");
							if (InReach) Expect(FMath::Abs(Land.Z - Down.Z) >= FXpDrop::PickupHeight, Str(Name) + " moved a reachable star");
							Expect(FXpDrop::BirdLanding(Grid, Land, Reach) == Land, "landing must be stable");
						}
					}
				}
			}
		}
		std::printf("        bird drops: %d moved to land, %d left where they fell\n", Moved, Kept);
		Expect(Moved > 0 && Kept > Moved, "check both stranded and reachable stars");
	}

	// Does not need a collision bake. Even CI jobs with only Coast installed read every real ground grid.
	void BuildViews()
	{
		using namespace BuildFraming;
		const FRotator Wide(-OverviewPitch, -90.f, 0.f), Close(-Pitch, -90.f, 0.f);
		for (const TCHAR* Name : { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski"), TEXT("Moon") })
		{
			FRoadMap Map;
			FWalkGrid Grid;
			if (!Map.Load(Name) || !Grid.Load(Name, Map.Tank)) { Expect(false, "missing map or walking grid for " + Str(Name)); continue; }
			FVector Low, High;
			Bounds(Map, Grid, Low, High);
			// An off-route tower has to stay in the picture too.
			FVector ExtendedLow, ExtendedHigh;
			const FVector Extra(High.X + 1000., Low.Y - 1500., 0.);
			Map.AddSite(Extra, 0.f, 0.f);
			Bounds(Map, Grid, ExtendedLow, ExtendedHigh);
			Expect(ExtendedHigh.X >= Extra.X && ExtendedLow.Y <= Extra.Y, Str(Name) + ": a free build beyond the roads is cropped");
			Map.ForgetAdded();
			int32 OffMap = 0, OffRing = 0, Rings = 0;
			// The normal two-path card. Project into physical pixels like the viewport,
			// including the second tray row and a player who zoomed in before selecting.
			for (const int32 Pixels : { 720, 1080, 1440 })
			{
				const int32 Width = Pixels * 16 / 9;
				const float Scale = Pixels / 1080.f, W = Width / Scale, H = Pixels / Scale;
				for (const float Bottom : { H - 150.f, H - 271.f })
				{
					FVector Start; float Far;
					Overview(Low, High, W, H, Bottom, Start, Far, false);
					const auto Check = [&](const FVector& Centre, float Zoom, float Full)
					{
						FVector Aim = Start;
						float D = Zoom;
						CompareView(W, H, Bottom, Far, Centre, Full, 100.f, Aim, D);
						const bool Moved = D != Zoom || FVector::DistSquared(Aim, Start) > .01;
						if (Full <= 0.f || Full >= 50000.f) { OffRing += Moved; return; }
						// Independently reserve the painted card, pointer and stroke at the nearer screen edge.
						const bool Left = Centre.X > Start.X;
						const double MinX = (Left ? 22 + 572 + 43 + 6 : 12) * Scale, MaxX = Width - (Left ? 12 : 22 + 572 + 43 + 6) * Scale;
						const FRotator Down(-MapPitch(D, Far), -90.f, 0.f);
						for (const float R : { Full * .52f, Full })
						{
							++Rings;
							for (int32 I = 0; I < 120; ++I)
							{
								const double A = I * UE_DOUBLE_PI / 60.;
								const FVector P = Centre + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 0.);
								const FVector Q = Down.UnrotateVector(P - (Aim - Down.Vector() * D));
								if (Q.X < 1.) { ++OffRing; continue; }
								const double K = Width / (2. * FMath::Tan(FMath::DegreesToRadians(Fov * .5)) * Q.X);
								const double X = Width * .5 + Q.Y * K, Y = Pixels * .5 - Q.Z * K;
								OffRing += X < MinX || X > MaxX || Y < 139 * Scale || Y > (Bottom - 6) * Scale;
							}
						}
						if (Centre == Start && Zoom == Far && Full == 3100.f) OffRing += Moved;
					};
					Check(Start, Far, 3100.f);
					Check(Extra, 7000.f, 0.f);
					Check(Extra, 7000.f, 99900.f);
					for (const FTowerSite& Site : Map.Sites)
					{
						const FVector Centre(Site.Where.X, Site.Where.Y, Grid.HeightAt(FVector2f(Site.Where.X, Site.Where.Y)));
						for (const float Full : { 3100.f, 7280.f, 8500.f })
						{
							Check(Centre, Far, Full);
							Check(Centre, Far * .52f, Full);
						}
					}
				}
			}
			for (const float W : { 1728.f, 1920.f, 2520.f })
			{
				constexpr float H = 1080.f;
				// Independent perspective divide in the actual camera's local axes.
				const auto Inside = [&](const FVector& P, const FVector& Focus, float Distance, const FBox2f& Room, bool bBoard = false)
				{
					const FRotator& Down = bBoard ? Close : Wide;
					const FVector Q = Down.UnrotateVector(P - (Focus - Down.Vector() * Distance));
					if (Q.X < 1.) return false;
					const double K = W / (2. * FMath::Tan(FMath::DegreesToRadians(Fov * .5)) * Q.X);
					const double X = W * .5 + Q.Y * K, Y = H * .5 - Q.Z * K;
					return X >= Room.Min.X - .1 && X <= Room.Max.X + .1 && Y >= Room.Min.Y - .1 && Y <= Room.Max.Y + .1;
				};
				// The overview before selection, then the original fixed panel.
				for (const float Bottom : { H - 150.f, H - 271.f })
				{
					FVector Focus; float Far;
					Overview(Low, High, W, H, Bottom, Focus, Far, false);
					const FBox2f Room = MapSpace(W, Bottom, false);
					OffMap += !Inside(FVector(Map.Tank.X, Map.Tank.Y, Grid.HeightAt(Map.Tank)), Focus, Far, Room);
					for (const FRoad& Road : Map.Roads) for (const FVector2f& P : Road.Points)
						OffMap += !Inside(FVector(P.X, P.Y, Grid.HeightAt(P)), Focus, Far, Room);
					for (const FTowerSite& Site : Map.Sites)
						OffMap += !Inside(FVector(Site.Where.X, Site.Where.Y, Grid.HeightAt(FVector2f(Site.Where.X, Site.Where.Y))), Focus, Far, Room);
					for (double X : { Low.X, High.X }) for (double Y : { Low.Y, High.Y }) for (double Z : { Low.Z, High.Z })
						OffMap += !Inside(FVector(X, Y, Z), Focus, Far, Room);
				}
				for (const float Bottom : { H - 210.f, H - 340.f, H - 362.f, H - 524.f })
				{
					FVector Focus; float Far;
					Overview(Low, High, W, H, Bottom, Focus, Far);
					const FBox2f Room = MapSpace(W, Bottom);
					OffMap += !Inside(FVector(Map.Tank.X, Map.Tank.Y, Grid.HeightAt(Map.Tank)), Focus, Far, Room);
					for (const FRoad& Road : Map.Roads) for (const FVector2f& P : Road.Points)
						OffMap += !Inside(FVector(P.X, P.Y, Grid.HeightAt(P)), Focus, Far, Room);
					// The frame contains the whole measured building area, including the dry strips outside the routes.
					for (double X : { Low.X, High.X }) for (double Y : { Low.Y, High.Y }) for (double Z : { Low.Z, High.Z })
						OffMap += !Inside(FVector(X, Y, Z), Focus, Far, Room);
					for (const FTowerSite& Site : Map.Sites)
					{
						const FVector Centre(Site.Where.X, Site.Where.Y, Grid.HeightAt(FVector2f(Site.Where.X, Site.Where.Y)));
						OffMap += !Inside(Centre, Focus, Far, Room);
						for (const bool Left : { true, false }) for (const float Full : { 3100.f, 7280.f, 8500.f })
						{
							const FBox2f Free = PanelSpace(W, H, Left);
							FVector Aim = Centre; float D = 7000.f;
							FFit Fit(W, H, Free);
							Fit.Include(FVector::ZeroVector, Full);
							Fit.Apply(Aim, D, true);
							OffRing += D >= Far;
							for (const float Radius : { Full * .52f, Full })
							{
								++Rings;
								for (int32 I = 0; I < 120; ++I)
								{
									const double A = I * UE_DOUBLE_PI / 60.;
									OffRing += !Inside(Centre + FVector(FMath::Cos(A) * Radius, FMath::Sin(A) * Radius, 0.), Aim, D, Free, true);
								}
							}
						}
					}
				}
			}
			std::printf("        %-9s %d sites, %d rings, %d ground and %d ring failures\n", Str(Name).c_str(), Map.Sites.Num(), Rings, OffMap, OffRing);
			Expect(!OffMap, Str(Name) + ": the far zoom clips the map");
			Expect(Rings > 0 && !OffRing, Str(Name) + ": a ring is clipped or moves when already framed");
		}
	}

	/** What a ray straight down from far above finds, the way the map itself measures a square metre. */
	float FromSky(UWorld* W, int32 X, int32 Y, bool& bAll)
	{
		int32 Hits = 0; float Most = 0.f;
		return FHeightCache::TraceCellExact(W, X, Y, 7000.f, -1200.f, bAll, Hits, Most);
	}

	/** What somebody who stands at this height on this square metre would get from three rays, without any map. */
	float FromThere(UWorld* W, int32 X, int32 Y, float Z, bool& bAll)
	{
		int32 Hits = 0; float Most = 0.f;
		return FHeightCache::TraceCellExact(W, X, Y, FHeightCache::TopOfLevel(FHeightCache::LevelOf(Z)), Z, bAll, Hits, Most);
	}

	std::string Under(UWorld* W, int32 X, int32 Y, float Z)
	{
		FHitResult Hit;
		if (!W->LineTraceSingleByObjectType(Hit, FVector(X * 100. + 11., Y * 100. + 7., Z + 300.), FVector(X * 100. + 11., Y * 100. + 7., -1200.), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(NAME_None, true))) return "nothing";
		const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(Hit.GetComponent());
		return C && C->GetStaticMesh() ? Str(C->GetStaticMesh()->GetName()) : "something";
	}

	/**
	 * The map is filled from the walking grid before anybody measures. That is only right where the grid knows the ground. Here every such
	 * square metre of every map is held against rays, and then the map is warmed to its end, after which none of them may still be wrong.
	 */
	void Prefilled(const std::string& Maps)
	{
		const TGuardValue<bool> Shared(FHeightCache::bEnabled, true);
		int32 Tried = 0;
		for (const TCHAR* Map : { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski"), TEXT("Moon") })
		{
			if (Maps.empty() || !FStage::LoadMap(Maps, Map)) continue;
			FRoundHere H = Open(Map, 0, 3);
			if (!H.R) { Expect(false, "a round on " + Str(Map)); continue; }
			++Tried;
			FHeightCache& C = H.R->GroundHeights();
			const FRoadMap& M = H.R->Map();
			TSet<int32> OnRoad;
			for (const FRoad& Road : M.Roads) for (float A = 0.f; A < Road.Length(); A += 1.f)
			{
				const FVector2f P = Road.At(A);
				for (int32 dy = -3; dy <= 3; ++dy) for (int32 dx = -3; dx <= 3; ++dx) if (const int32 B = C.BaseIndex(FMath::FloorToInt(P.X * .01f) + dx, FMath::FloorToInt(P.Y * .01f) + dy); B != INDEX_NONE) OnRoad.Add(B);
			}
			struct FOff { int32 X, Y; float Seed, Real; };
			TArray<FOff> Off;
			struct FWhat { int32 Num = 0, Road = 0; float Most = 0.f; };
			std::map<std::string, FWhat> What;
			int32 Seeded = 0, RoadOff = 0, AtTank = 0;
			for (int32 i = 0; i < C.Base.Num(); ++i)
			{
				if (!C.BaseSeeded[i]) continue;
				const int32 X = C.BaseMinX + i % C.BaseW, Y = C.BaseMinY + i / C.BaseW;
				const float Z = C.Base[i].Z;
				bool bAll = false;
				const float Real = FromThere(H.W, X, Y, Z, bAll);
				if (!bAll) continue;
				++Seeded;
				AtTank += FVector2f::Distance(FVector2f(X * 100.f, Y * 100.f), M.Tank) < 2200.f;
				if (FMath::Abs(Real - Z) <= 5.f) continue;
				Off.Add({ X, Y, Z, Real });
				RoadOff += OnRoad.Contains(i);
				FWhat& W = What[Under(H.W, X, Y, Z)];
				++W.Num; W.Road += OnRoad.Contains(i); W.Most = FMath::Max(W.Most, FMath::Abs(Real - Z));
			}
			std::printf("        %-9s %d filled from the grid, %d of them more than 5 cm off, %d of those on a road\n", Str(Map).c_str(), Seeded, Off.Num(), RoadOff);
			for (const auto& W : What) std::printf("            %d over %s (%d on a road), at most %.0f cm\n", W.second.Num, W.first.c_str(), W.second.Road, W.second.Most);
			Expect(Seeded > 1000, Str(Map) + ": the grid filled only " + std::to_string(Seeded) + " square metres");
			Expect(RoadOff == 0, Str(Map) + ": " + std::to_string(RoadOff) + " square metres of road were filled with a height that is more than 5 cm off");
			Expect(AtTank == 0, Str(Map) + ": " + std::to_string(AtTank) + " square metres within 22 m of the tank came from the grid, which doesn't know the hump over the logs there");
			Expect(Off.Num() * 1000 <= Seeded, Str(Map) + ": " + std::to_string(Off.Num()) + " of " + std::to_string(Seeded) + " are more than 5 cm off, which is more than one in a thousand");
			// Warming goes over every one of them with a ray from the sky. Whatever it finds, the old wrong value must be gone.
			for (int32 i = 0; i < 4000 && C.Stats().WarmPending > 0; ++i) C.WarmParallel(H.W, 1.0, 4096);
			Expect(C.Stats().WarmPending == 0, Str(Map) + ": warming didn't come to an end");
			int32 Still = 0; float Most = 0.f;
			for (const FOff& O : Off)
			{
				const float Now = C.SampleCell(H.W, O.X, O.Y, O.Seed);
				if (FMath::Abs(Now - O.Real) > 5.f) { ++Still; Most = FMath::Max(Most, FMath::Abs(Now - O.Real)); }
			}
			Expect(Still == 0, Str(Map) + ": after warming " + std::to_string(Still) + " square metres still have the grid's wrong height, up to " + std::to_string(int32(Most)) + " cm off");
			// And what was right stays right: a few thousand spots all over the map, against rays.
			const FHeightCache::FTestReport Rep = FHeightCache::RunAccuracyTest(H.W, H.R, 2000, 1);
			std::printf("            %d spots against rays: %d over 5 cm, worst %.0f cm | splashes: %d of %d over 5 cm, worst %.0f cm\n", Rep.TotalSpots, Rep.Over5Cm, Rep.MaxDiffCm, Rep.SplashOver5Cm, Rep.SplashSpots, Rep.SplashMaxDiffCm);
			Expect(Rep.SplashMaxDiffCm <= 15.f, Str(Map) + ": a splash stands up to " + std::to_string(int32(Rep.SplashMaxDiffCm)) + " cm off the ground");
			Expect(Rep.Over5Cm * 500 <= Rep.TotalSpots, Str(Map) + ": " + std::to_string(Rep.Over5Cm) + " of " + std::to_string(Rep.TotalSpots) + " spots are more than 5 cm off");
			std::fflush(stdout);
		}
		if (!Tried) std::puts("        (no maps here, so nothing was tried)");
	}

	/**
	 * New surfers start on the ground, on all eight maps. They are put down by Spawn itself, so a height that is asked in a way the map doesn't expect shows up here:
	 * Spawn once asked from 15 m, and on Ski Lift, whose roads start 40 m up, everybody came out inside the mountain.
	 * What counts is a ray that follows the road down from the ship, and what the old lookups gave.
	 */
	void Starts(const std::string& Maps)
	{
		const TGuardValue<bool> Shared(FHeightCache::bEnabled, true);
		int32 Tried = 0;
		for (const TCHAR* Map : { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski"), TEXT("Moon") })
		{
			if (Maps.empty() || !FStage::LoadMap(Maps, Map)) continue;
			++Tried;
			std::vector<float> Old;
			// The last time the round starts with the old lookups and somebody switches the shared map on.
			for (const int32 Mode : { 0, 1, 2 })
			{
				const bool bShared = Mode > 0;
				FHeightCache::bEnabled = Mode == 1;
				FRoundHere H = Open(Map, 0, 3);
				if (!H.R) { Expect(false, "a round on " + Str(Map)); break; }
				Expect(H.R->GroundHeights().HasBase() == (Mode == 1), Str(Map) + ": the shared map takes memory only when it's on");
				if (Mode == 2) { FHeightCache::bEnabled = true; H.R->Crowd()->MeasureAgain(); }
				// Twice with the shared map: as the round starts, and after calm moments have warmed all of it.
				for (int32 Time = 0; Time < (bShared ? 2 : 1); ++Time)
				{
					FHeightCache& C = H.R->GroundHeights();
					if (Time) for (int32 i = 0; i < 4000 && C.Stats().WarmPending > 0; ++i) C.WarmParallel(H.W, 1.0, 4096);
					ACrowd& Crowd = *H.R->Crowd();
					int32 Inside = 0, Stuck = 0, Tries = 0, OffRay = 0, OffOld = 0, OffHere = 0; float MostRay = 0.f, MostOld = 0.f; size_t At = 0;
					const FRoadMap& M = H.R->Map();
					for (int32 Road = 0; Road < M.Roads.Num(); ++Road)
					{
						const FRoad& R = M.Roads[Road];
						float Ray = R.StartZ * 100.f;
						for (int32 Along = 0; Along < R.Points.Num(); ++Along)
						{
							// The middle of three rays, so a gap between planks or a post doesn't count.
							TArray<float> Three;
							for (const FVector2f& D : { FVector2f(11.f, 7.f), FVector2f(31.f, 23.f), FVector2f(-17.f, 37.f) })
							{
								const FVector2f P = R.At(float(Along)) + D;
								FHitResult Hit;
								if (H.W->LineTraceSingleByObjectType(Hit, FVector(P.X, P.Y, Ray + 300.), FVector(P.X, P.Y, -1200.), FCollisionObjectQueryParams(ECC_WorldStatic), FCollisionQueryParams(NAME_None, true))) Three.Add(float(Hit.ImpactPoint.Z));
							}
							Three.Sort();
							if (Three.Num() == 3) Ray = Three[1];
							if (Along > 20 && Along % 10) continue;
							for (const float Off : { 0.f, -300.f, 300.f })
							{
								const FSurfer& S = Crowd.Spawn("SmallSurfer", Road, float(Along), Off, 1.f, 0.f);
								const float Z = float(S.Pos.Z) - S.Lift;
								++Tries;
								if (Off == 0.f)
								{
									const float D = FMath::Abs(Z - FMath::Max(Ray, AMovingWater::SwimZ));
									OffRay += D > 100.f; MostRay = FMath::Max(MostRay, D);
									OffHere += FMath::Abs(Crowd.GroundHere(R.At(float(Along))) - Z) > 100.f;
									// Somebody who was thrown into the mountain, 6 m deep and with nothing below, comes out on top.
									const FVector2f P = R.At(float(Along));
									bool bNothing = true;
									for (int32 k = 0; k < 4 && bNothing; ++k) { int32 Hits = 0; float Most = 0.f; bool bAll = false; FHeightCache::TraceCellExact(H.W, FMath::FloorToInt(P.X * .01f) + (k & 1), FMath::FloorToInt(P.Y * .01f) + (k >> 1), Z - 280.f, 0.f, bAll, Hits, Most); bNothing = Hits == 0; }
									if (bNothing) { ++Inside; Stuck += FMath::Abs(Crowd.Ground(P, Z - 600.f) - Z) > 100.f; }
								}
								if (!bShared) { Old.push_back(Z); continue; }
								const float D = FMath::Abs(Z - Old[At++]);
								OffOld += D > 100.f; MostOld = FMath::Max(MostOld, D);
							}
						}
					}
					const std::string Way = Str(Map) + (!bShared ? ", old lookups" : Time ? ", shared map, warm" : ", shared map") + (Mode == 2 ? ", later" : "");
					std::printf("        %-35s %d put down | %d more than 1 m off the ray, at most %.0f cm | %d more than 1 m off the old lookups, at most %.0f cm | from inside the mountain %d of %d stay there\n", Way.c_str(), Tries, OffRay, MostRay, OffOld, MostOld, Stuck, Inside);
					std::fflush(stdout);
					Expect(Tries > 200, Way + ": only " + std::to_string(Tries) + " put down");
					Expect(OffRay == 0, Way + ": " + std::to_string(OffRay) + " new surfers aren't on their road, but up to " + std::to_string(int32(MostRay)) + " cm above or below it");
					Expect(OffOld == 0, Way + ": " + std::to_string(OffOld) + " new surfers stand elsewhere than with the old lookups, up to " + std::to_string(int32(MostOld)) + " cm");
					Expect(Stuck == 0, Way + ": " + std::to_string(Stuck) + " of " + std::to_string(Inside) + " who got into the mountain stay there");
					Expect(OffHere == 0, Way + ": GroundHere finds another ground than the road's at " + std::to_string(OffHere) + " places");
				}
			}
		}
		if (!Tried) std::puts("        (no maps here, so nothing was tried)");
	}

	/**
	 * Surfers who are really thrown, up and at a mountainside, as fans, bubbles and chain rings do it. As long as they rise nothing stops them, so the slope swallows them.
	 * On the way down nothing lies below them in there, and for a while they came to rest at that height and walked on inside the mountain.
	 */
	void Thrown(const std::string& Maps)
	{
		const TGuardValue<bool> Shared(FHeightCache::bEnabled, true);
		int32 Tried = 0, AllWent = 0;
		for (const TCHAR* Map : { TEXT("Dam"), TEXT("Corn"), TEXT("Ski"), TEXT("Moon") })
		{
			if (Maps.empty() || !FStage::LoadMap(Maps, Map)) continue;
			++Tried;
			FRoundHere H = Open(Map, 0, 7);
			if (!H.R) { Expect(false, "a round on " + Str(Map)); continue; }
			H.R->StartWave();
			H.R->SkipQueue();
			ACrowd& Crowd = *H.R->Crowd();
			const FRoadMap& M = H.R->Map();
			// Every slope on the map that rises by 4.5 m or more within 8 m, and where there's nothing below once somebody is inside.
			struct FSlope { FVector2f At, To; float Low; };
			std::vector<FSlope> Slopes;
			for (int32 X = -320; X <= 320; X += 3) for (int32 Y = -270; Y <= 270; Y += 3) for (int32 Way = 0; Way < 4; ++Way)
			{
				const FIntPoint To(Way == 0 ? 1 : Way == 1 ? -1 : 0, Way == 2 ? 1 : Way == 3 ? -1 : 0);
				bool bLow = false, bHigh = false, bAll = false; int32 Hits = 0; float Most = 0.f;
				const float Low = FromSky(H.W, X, Y, bLow), High = FromSky(H.W, X + To.X * 8, Y + To.Y * 8, bHigh);
				if (!bLow || !bHigh || High - Low < 450.f) continue;
				FHeightCache::TraceCellExact(H.W, X + To.X * 8, Y + To.Y * 8, Low + 200.f, 0.f, bAll, Hits, Most);
				if (!Hits) Slopes.push_back({ FVector2f(X * 100.f, Y * 100.f), FVector2f(float(To.X), float(To.Y)), Low });
			}
			TMap<int32, FVector> From;
			for (size_t i = 0; i < Slopes.size(); i += Slopes.size() / 300 + 1)
			{
				const FSlope& L = Slopes[i];
				FSurfer& S = Crowd.Spawn("SmallSurfer", 0, 30.f, 0.f, 5000.f, 0.f);
				S.Pos = FVector(L.At.X, L.At.Y, L.Low); S.Was = S.Pos;
				Crowd.KnockDown(S, FVector(L.To.X * 1600.f, L.To.Y * 1600.f, 700.f));
				From.Add(S.Id, S.Pos);
			}
			// Under the ground is who has nothing below and the ground at least a metre above.
			const auto Buried = [&](const FSurfer& S)
			{
				const int32 X = FMath::FloorToInt(S.Pos.X * .01f), Y = FMath::FloorToInt(S.Pos.Y * .01f);
				for (int32 k = 0; k < 4; ++k)
				{
					int32 Hits = 0; float Most = 0.f; bool bAll = false;
					FHeightCache::TraceCellExact(H.W, X + (k & 1), Y + (k >> 1), float(S.Pos.Z) + 100.f, -1200.f, bAll, Hits, Most);
					if (Hits) return false;
					if (FromSky(H.W, X + (k & 1), Y + (k >> 1), bAll) < S.Pos.Z + 100.f || !bAll) return false;
				}
				return true;
			};
			TMap<int32, bool> Went, Landed;
			for (float T = 0.f; T < 6.f; T += Dt)
			{
				H.W->Step(Dt);
				for (const FSurfer& S : Crowd.Surfers)
				{
					if (S.bDead || !From.Contains(S.Id)) continue;
					if (S.Mood == ESurferMood::Fly && Buried(S)) Went.Add(S.Id, true);
					if (S.Mood != ESurferMood::Fly) Landed.Add(S.Id, true);
				}
			}
			int32 Stay = 0, Here = 0; std::string Where;
			for (const FSurfer& S : Crowd.Surfers)
			{
				if (S.bDead || !From.Contains(S.Id)) continue;
				++Here;
				if (!Buried(S)) continue;
				if (++Stay <= 3) Where += " (" + std::to_string(int32(S.Pos.X)) + ", " + std::to_string(int32(S.Pos.Y)) + ", " + std::to_string(int32(S.Pos.Z)) + ")";
			}
			std::printf("        %-6s %d thrown, %d came down, %d are still here after 6 seconds | %d were inside the ground on the way, %d still are%s\n", Str(Map).c_str(), From.Num(), Landed.Num(), Here, Went.Num(), Stay, Where.c_str());
			std::fflush(stdout);
Expect(Landed.Num() == From.Num(), Str(Map) + ": everybody who was thrown comes down");
			AllWent += Went.Num();
			Expect(Stay == 0, Str(Map) + ": " + std::to_string(Stay) + " thrown surfers are still inside the mountain, for example at" + Where);
		}
		Expect(!Tried || AllWent >= 20, "only " + std::to_string(AllWent) + " of all who were thrown got into a slope, so this doesn't try what it's for");
		if (!Tried) std::puts("        (no maps here, so nothing was tried)");
	}

	/**
	 * Flight 9 stands on the runway from wave 21 on. It only stops the car: no ray that looks for the ground finds it, and the trick lifts
	 * people onto it. So the height map must not take the plane for ground, or somebody who walks from one square metre to the next drops 4 m.
	 */
	void Plane(const std::string& Maps)
	{
		if (Maps.empty() || !FStage::LoadMap(Maps, TEXT("Airport"))) { std::puts("        (no airport map here, so nothing was tried)"); return; }
		const FMapZone* Z = FMapTables::Zone("Airport", "PlaneStop");
		if (!Z) { Expect(false, "the plane's stop"); return; }
		const FVector2f Stop = Z->At;
		const TGuardValue<bool> Shared(FHeightCache::bEnabled, true);
		float SharedHighest = 0.f, OldHighest = 0.f;
		for (const bool bShared : { false, true })
		{
			FHeightCache::bEnabled = bShared;
			FRoundHere H = Open("Airport", 0, 5);
			if (!H.R) { Expect(false, "a round on the airport"); return; }
			H.Step(8.f);
			const float GridBefore = H.R->Crowd()->Grid.HeightAt(Stop);
			H.R->SkipTo(22);
			H.Step(1.f);
			const float GridNow = H.R->Crowd()->Grid.HeightAt(Stop);
			const FHeightCache& C = H.R->GroundHeights();
			int32 High = 0; float Most = 0.f;
			if (bShared) for (int32 i = 0; i < C.Base.Num(); ++i)
			{
				const int32 X = C.BaseMinX + i % C.BaseW, Y = C.BaseMinY + i / C.BaseW;
				if (FVector2f::Distance(FVector2f(X * 100.f, Y * 100.f), Stop) > 5000.f || C.Base[i].Z == FHeightCache::UnknownZ || C.Base[i].Z == FHeightCache::MultiZ) continue;
				bool bAll = false;
				const float Sky = FromSky(H.W, X, Y, bAll);
				if (bAll && C.Base[i].Z - Sky > 50.f) { ++High; Most = FMath::Max(Most, C.Base[i].Z - Sky); }
			}
			// People on their way home across the plane. Nobody throws them, so whoever is in the air fell off something.
			H.R->StartWave();
			H.R->SkipQueue();
			TArray<int32> Ids;
			// Put down all around the plane and on it, wherever the grid says somebody can walk.
			for (int32 dy = -36; dy <= 36; dy += 3) for (int32 dx = -36; dx <= 36; dx += 3)
			{
				const FVector2f P = Stop + FVector2f(dx * 100.f + 50.f, dy * 100.f + 50.f);
				if (!H.R->Crowd()->Grid.CanWalk(P)) continue;
				FSurfer& S = H.R->Crowd()->Spawn("SmallSurfer", 0, 30.f, 0.f, 5000.f, 0.f);
				S.Pos = FVector(P.X, P.Y, H.R->Crowd()->Ground(P, H.R->Crowd()->Grid.HeightAt(P) + 100.f)); S.Was = S.Pos;
				S.bFree = true; S.LeaveAt = 0.f; S.Gate = Ids.Num() % FWalkGrid::Gates; S.Mood = (Ids.Num() & 1) ? ESurferMood::Roam : ESurferMood::GoHome;
				Ids.Add(S.Id);
			}
			int32 Falls = 0; float Highest = -1e9f, Lowest = 1e9f;
			TMap<int32, ESurferMood> Was;
			for (float T = 0.f; T < 25.f; T += Dt)
			{
				H.W->Step(Dt);
				for (const FSurfer& S : H.R->Crowd()->Surfers)
				{
					if (S.bDead || !Ids.Contains(S.Id) || FVector2f::Distance(S.Flat(), Stop) > 4000.f) continue;
					const ESurferMood* Old = Was.Find(S.Id);
					if (S.Mood == ESurferMood::Fly && Old && *Old != ESurferMood::Fly) ++Falls;
					Was.Add(S.Id, S.Mood);
					Highest = FMath::Max(Highest, float(S.Pos.Z)); Lowest = FMath::Min(Lowest, float(S.Pos.Z));
				}
			}
			std::printf("        %s: the grid at the plane's stop is at %.0f, with the plane at %.0f | %d square metres within 50 m are more than 50 cm above the real ground (at most %.0f) | %d walkers fell %d times, with their feet between %.0f and %.0f\n",
				bShared ? "shared map " : "old lookups", GridBefore, GridNow, High, Most, Ids.Num(), Falls, Lowest, Highest);
			std::fflush(stdout);
			Expect(GridNow - GridBefore > 300.f, "the plane's grid is in use after wave 21");
			Expect(Ids.Num() > 200, "walkers on and around the plane");
			if (!bShared) { OldHighest = Highest; continue; }
			Expect(High == 0, std::to_string(High) + " square metres of the height map took the plane's surface for ground, up to " + std::to_string(int32(Most)) + " cm above the runway");
			Expect(Falls == 0, "walkers fell over " + std::to_string(Falls) + " times on the plane, where the ground under them jumps");
			SharedHighest = Highest;
		}
		Expect(SharedHighest <= OldHighest + 30.f, "feet are up to " + std::to_string(int32(SharedHighest)) + " with the shared map and " + std::to_string(int32(OldHighest)) + " with the old lookups. The plane is the trick's own lift, not ground");
	}
}

	/**
	 * Below a bridge, what the car carries stands on the ground and not on the deck above. The escort sharks swam in the air below Redwater's bridge,
	 * because a level is looked at from its top. Every square metre with room for a car below a deck is asked from the ground and from the deck.
	 */
	void BelowBridges(const std::string& Maps)
	{
		const TGuardValue<bool> Shared(FHeightCache::bEnabled, false);
		int32 All = 0;
		for (const TCHAR* Map : { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski"), TEXT("Moon") })
		{
			if (Maps.empty() || !FStage::LoadMap(Maps, Map)) continue;
			for (const bool bShared : { false, true })
			{
				FHeightCache::bEnabled = bShared;
				FRoundHere H = Open(Map, 0, 3);
				if (!H.R || !H.R->Arms()) { Expect(false, "a round on " + Str(Map)); continue; }
				H.Step(0.5f);
				const AArsenal& Arms = *H.R->Arms();
				FBox2f Box(ForceInit);
				for (const FRoad& Road : H.R->Map().Roads) for (float A = 0.f; A < Road.Length(); A += 10.f) Box += FVector2f(Road.At(A));
				const FCollisionObjectQueryParams Solid(ECC_WorldStatic);
				const FCollisionQueryParams Exact(NAME_None, true);
				int32 Below = 0, OnDeck = 0, Wrong = 0, Lost = 0; std::string First;
				// A square metre counts where all three of its points have a deck above, the ground below and room for a car between the two.
				struct FBelow { bool bRoom = false; float Ground = 0.f, Deck = 0.f; };
				std::map<std::pair<int32, int32>, FBelow> Seen;
				const auto Look = [&](int32 CX, int32 CY) -> const FBelow&
				{
					const auto Key = std::make_pair(CX, CY);
					if (const auto It = Seen.find(Key); It != Seen.end()) return It->second;
					FBelow B; B.bRoom = true; float Low = 1e30f, High = -1e30f;
					for (const FVector2f& Off : { FVector2f(11.f, 7.f), FVector2f(31.f, 23.f), FVector2f(-17.f, 37.f) })
					{
						const double PX = CX * 100. + Off.X, PY = CY * 100. + Off.Y;
						FHitResult Deck, Ground, Ceiling;
						if (!H.W->LineTraceSingleByObjectType(Deck, FVector(PX, PY, 7000.), FVector(PX, PY, -1200.), Solid, Exact)
							|| !H.W->LineTraceSingleByObjectType(Ground, FVector(PX, PY, Deck.ImpactPoint.Z - 150.), FVector(PX, PY, -1200.), Solid, Exact)
							// From inside a rock there is no ceiling.
							|| !H.W->LineTraceSingleByObjectType(Ceiling, FVector(PX, PY, Ground.ImpactPoint.Z + 20.), FVector(PX, PY, Deck.ImpactPoint.Z + 5.), Solid, Exact)
							|| Ceiling.ImpactPoint.Z - Ground.ImpactPoint.Z < 250.f) { B.bRoom = false; break; }
						Low = FMath::Min(Low, float(Ground.ImpactPoint.Z)); High = FMath::Max(High, float(Ground.ImpactPoint.Z)); B.Deck = FMath::Max(B.Deck, float(Deck.ImpactPoint.Z));
					}
					B.Ground = High;
					if (High - Low > 60.f) B.bRoom = false;
					return Seen.emplace(Key, B).first->second;
				};
				for (int32 X = FMath::FloorToInt(Box.Min.X / 100.f) - 30; X <= FMath::FloorToInt(Box.Max.X / 100.f) + 30; ++X) for (int32 Y = FMath::FloorToInt(Box.Min.Y / 100.f) - 30; Y <= FMath::FloorToInt(Box.Max.Y / 100.f) + 30; ++Y)
				{
					if (!Look(X, Y).bRoom) continue;
					const FBelow* C[4] = { &Look(X, Y), &Look(X + 1, Y), &Look(X, Y + 1), &Look(X + 1, Y + 1) };
					if (!C[1]->bRoom || !C[2]->bRoom || !C[3]->bRoom) continue;
					const float G = FMath::Max(FMath::Max(C[0]->Ground, C[1]->Ground), FMath::Max(C[2]->Ground, C[3]->Ground));
					const float D = FMath::Max(FMath::Max(C[0]->Deck, C[1]->Deck), FMath::Max(C[2]->Deck, C[3]->Deck));
					if (G - FMath::Min(FMath::Min(C[0]->Ground, C[1]->Ground), FMath::Min(C[2]->Ground, C[3]->Ground)) > 150.f) continue;
					const FVector2f P(X * 100.f + 37.f, Y * 100.f + 41.f);
					++Below;
					const float Says = Arms.Floor(P, G + 60.f, true);
					if (Says > G + 5.f)
					{
						++Wrong;
						if (First.size() < 300) { char L[160]; std::snprintf(L, sizeof L, " [%.0f, %.0f: ground %.0f, deck %.0f, the floor is %.0f]", P.X, P.Y, G, D, Says); First += L; }
					}
					// Whoever stands on the deck keeps the deck.
					float H00, H10, H01, H11, Fx, Fy;
					Arms.SampleLevelQuad(P, D + 60.f, H00, H10, H01, H11, Fx, Fy);
					if (FMath::Max(FMath::Max(H00, H10), FMath::Max(H01, H11)) > D + 150.f) continue; // something higher still stands on this deck
					++OnDeck;
					if (FMath::Abs(Arms.Floor(P, D + 60.f, true) - FMath::BiLerp(H00, H10, H01, H11, Fx, Fy)) > 0.5f) ++Lost;
				}
				// And the escort sharks themselves, with the car in the middle of a place that has a deck over it for 7 m around.
				if (!bShared)
				{
					// The place where a level's first look down finds the deck most often: there the sharks swam in the air.
					const std::pair<int32, int32>* Spot = nullptr; int32 Most = 0;
					for (const auto& [Key, B] : Seen)
					{
						if (!B.bRoom) continue;
						int32 Decks = 0;
						for (int32 DX = -6; DX <= 6; ++DX) for (int32 DY = -6; DY <= 6; ++DY)
						{
							const auto It = Seen.find({ Key.first + DX, Key.second + DY });
							if (It == Seen.end() || !It->second.bRoom || FMath::Abs(It->second.Ground - B.Ground) > 80.f) continue;
							float H00, H10, H01, H11, Fx, Fy;
							Arms.SampleLevelQuad(FVector2f((Key.first + DX) * 100.f + 1.f, (Key.second + DY) * 100.f + 1.f), B.Ground + 60.f, H00, H10, H01, H11, Fx, Fy);
							Decks += H00 > B.Ground + 150.f;
						}
						if (Decks > Most) { Spot = &Key; Most = Decks; }
					}
					if (Spot && Most >= 12)
					{
						const FVector Mid(Spot->first * 100. + 50., Spot->second * 100. + 50., Seen[*Spot].Ground);
						FRoundHere Wave = Open(Map, 1, 3);
						ABuggyPawn* Car = Wave.R ? Wave.R->Car() : nullptr;
						if (!Car || !Wave.R->Arms()) { Expect(false, "a wave on " + Str(Map)); continue; }
						AArsenal& A = *Wave.R->Arms();
						A.Load.Give("SharkPack", 5);
						A.Welcome("SharkPack");
						A.Refresh();
						// Each shark is held against the ground of its own square metre, wherever that has a deck over it and lies as high as the car's.
						float Highest = -1e30f; int32 Asked = 0;
						for (int32 i = 0; i < 90; ++i)
						{
							Car->SetActorLocation(Mid + FVector(0, 0, 60));
							Wave.W->Step(Dt);
							if (i < 45) continue; // they swim to their places first
							for (const AArsenal::FShark& K : A.Sharks)
							{
								const auto It = Seen.find({ FMath::FloorToInt(float(K.At.X) / 100.f), FMath::FloorToInt(float(K.At.Y) / 100.f) });
								if (K.T >= 0.f || It == Seen.end() || !It->second.bRoom || FMath::Abs(It->second.Ground - float(Mid.Z)) > 80.f) continue;
								++Asked;
								Highest = FMath::Max(Highest, float(K.At.Z) - It->second.Ground);
							}
						}
						std::printf("        %s: %d escort sharks around the car at %.0f, %.0f below a deck, asked %d times, the highest %.0f cm over its ground\n", TCHAR_TO_UTF8(Map), A.Sharks.Num(), Mid.X, Mid.Y, Asked, Highest);
						Expect(Asked > 0, Str(Map) + ": no escort shark swam below the deck");
						Expect(Highest < 100.f, Str(Map) + ": an escort shark swims " + std::to_string(int32(Highest)) + " cm over the ground below the deck");
					}
				}
				All += Below;
				std::printf("        %s, %s heights: %d square metres below a deck, %d with the wrong floor, %d of %d decks lost\n", TCHAR_TO_UTF8(Map), bShared ? "shared" : "own", Below, Wrong, Lost, OnDeck);
				Expect(Wrong == 0, Str(Map) + (bShared ? ", shared heights: " : ", own heights: ") + std::to_string(Wrong) + " of " + std::to_string(Below) + " square metres below a deck have the deck as their floor:" + First);
				Expect(Lost == 0, Str(Map) + ": " + std::to_string(Lost) + " square metres of deck lost their floor to the ground below");
			}
		}
		Expect(All > 0, "no map here has room below a deck, so nothing was tried");
	}

int TestHeights(const std::string& Repo, const std::string& Maps)
{
	FCommandLine::Set(FString(("-DataDir=" + Repo + "/data").c_str()));
	FStage::Wake(Repo);
	FGameData::Reload();
	FHeightCache::bEnabled = true; // the shared map ships switched off, and these tests are about it
	struct FCase { const char* Name; std::function<void()> Run; };
	const std::vector<FCase> Cases = { { "whole_map_and_upgrade_rings_fit", BuildViews }, { "bird_stars_reachable", BirdStars }, { "prefilled_heights_are_the_real_ground", [&] { Prefilled(Maps); } }, { "new_surfers_start_on_the_ground", [&] { Starts(Maps); } }, { "thrown_surfers_come_out_of_the_mountain", [&] { Thrown(Maps); } }, { "the_plane_leaves_the_ground_alone", [&] { Plane(Maps); } }, { "weapons_below_a_bridge_stand_on_the_ground", [&] { BelowBridges(Maps); } } };
	int32 Bad = 0;
	for (const FCase& C : Cases)
	{
		Failed.clear();
		C.Run();
		std::printf("  %s  %s\n", Failed.empty() ? "PASS" : "FAIL", C.Name);
		for (const std::string& F : Failed) std::printf("        - %s\n", F.c_str());
		Bad += !Failed.empty();
	}
	std::printf("\nHeight tests: %d passed, %d failed\n", int32(Cases.size()) - Bad, Bad);
	return Bad ? 1 : 0;
}
