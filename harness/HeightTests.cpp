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
}

	/**
	 * Below a bridge, what the car carries stands on the ground and not on the deck above. The escort sharks swam in the air below Redwater's bridge,
	 * because a level is looked at from its top. Every square metre with room for a car below a deck is asked from the ground and from the deck.
	 */
	void BelowBridges(const std::string& Maps)
	{
		int32 All = 0;
		for (const TCHAR* Map : { TEXT("Coast"), TEXT("Redwater"), TEXT("Dam"), TEXT("Ship"), TEXT("Corn"), TEXT("Airport"), TEXT("Ski"), TEXT("Moon") })
		{
			if (Maps.empty() || !FStage::LoadMap(Maps, Map)) continue;
			{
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
				std::printf("        %s, own heights: %d square metres below a deck, %d with the wrong floor, %d of %d decks lost\n", TCHAR_TO_UTF8(Map), Below, Wrong, Lost, OnDeck);
				Expect(Wrong == 0, Str(Map) + ", own heights: " + std::to_string(Wrong) + " of " + std::to_string(Below) + " square metres below a deck have the deck as their floor:" + First);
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
	struct FCase { const char* Name; std::function<void()> Run; };
	const std::vector<FCase> Cases = { { "whole_map_and_upgrade_rings_fit", BuildViews }, { "bird_stars_reachable", BirdStars }, { "weapons_below_a_bridge_stand_on_the_ground", [&] { BelowBridges(Maps); } } };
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
