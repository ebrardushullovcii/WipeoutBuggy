// Is Road Trip's land safe to drive on? play land <repo> [seeds] [seconds]: first the formula by itself, then a real car on it that boosts, brakes and throws the wheel around.
// Prints one line for each check and returns 1 if one failed.
#include "Stage.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripGround.h"
#include "TripSettings.h"
#include <cstdarg>
#include <cstdio>
#include <sys/wait.h>
#include <unistd.h>

namespace
{
	int Failed = 0;
	void Say(bool bGood, const char* What, const std::string& More) { Failed += !bGood; std::printf("%s  %s: %s\n", bGood ? "ok  " : "FAIL", What, More.c_str()); std::fflush(stdout); }
	std::string Text(const char* F, ...) { char B[600]; va_list A; va_start(A, F); std::vsnprintf(B, sizeof B, F, A); va_end(A); return B; }

	void Formula(int Seed, int Main)
	{
		const TArray<FLandZone> Zones = FEndlessLand::ReadZones(false); const auto Land = MakeShared<FEndlessLand>(Seed, Zones, Main); const FEndlessLand Again(Seed, Zones, Main); const FLandScenery Scene(Land);
		FRandomStream Dice(Seed); std::string Worst1; double Jump = 0, Steep = 0, Differs = 0; int Cliffs = 0, Same = 0; TArray<int> Seen; Seen.SetNumZeroed(Zones.Num()); TArray<double> Low, High, Worst; Low.Init(1e9, Zones.Num()); High.Init(-1e9, Zones.Num()); Worst.SetNumZeroed(Zones.Num());
		constexpr int N = 40000;
		for (int i = 0; i < N; ++i)
		{
			// Every fourth place is far out, where rounding would show first.
			const double Far = i % 4 ? 300000. : 6000000.; const FVector2D P(Dice.FRandRange(-1.f, 1.f) * Far, Dice.FRandRange(-1.f, 1.f) * Far); const double A = Dice.FRand() * 6.2831853;
			const FLandMix Mix = Land->MixAt(P); const float H = Land->Height(P); Differs = FMath::Max(Differs, double(FMath::Abs(H - Again.Height(P)))); ++Seen[Mix.Main];
			// Two places a hand apart: a jump there would be a wall nobody drew. 
			if (const double Step = FMath::Abs(Land->Height(P + FVector2D(std::cos(A), std::sin(A)) * 10.) - H); Step > Jump) { Jump = Step; const int32 Yard = Land->YardOf(Mix.Patch); Worst1 = Text("%s, %.0f m from its sight (%s), road %.1f, edge %.0f", ToUtf8(*Zones[Mix.Main].Name.ToString()).c_str(), Mix.ToMiddle, Yard < 0 ? "-" : ToUtf8(*Zones[Mix.Main].Yards[Yard].Sight.ToString()).c_str(), Land->RoadAt(P), Mix.ToEdge); }
			const FVector Up = Land->Normal(P); const double Slope = FMath::RadiansToDegrees(std::acos(FMath::Clamp(Up.Z, -1., 1.))); Steep = FMath::Max(Steep, Slope); Cliffs += Slope > 42.; Worst[Mix.Main] = FMath::Max(Worst[Mix.Main], Slope); if (Mix.Num == 1) { Low[Mix.Main] = FMath::Min(Low[Mix.Main], H * .01); High[Mix.Main] = FMath::Max(High[Mix.Main], H * .01); }
			float Sum = 0; for (int k = 0; k < Mix.Num; ++k) Sum += Mix.Share[k]; if (FMath::Abs(Sum - 1.f) > 1e-4f) ++Same;
		}
		Say(Differs == 0, "the same seed is the same land", Text("seed %d", Seed)); Say(Jump < 14., "no steps in the ground", Text("at most %.1f cm over 10 cm in ", Jump) + Worst1); Say(!Same, "shares add up", Text("%d places don't", Same));
		Say(Cliffs < N / 100, "slopes a car can climb", Text("steepest %.0f degrees, %.2f %% above 42", Steep, 100. * Cliffs / N));
		// Mostly the land the leg leads through, and only what fits it in between.
		std::string L; bool bFits = true; for (int i = 0; i < Zones.Num(); ++i) { if (!Seen[i]) continue; L += Text("%s %d%% %.0f..%.0f m %.0f deg  ", ToUtf8(*Zones[i].Name.ToString()).c_str(), 100 * Seen[i] / N, Low[i], High[i], Worst[i]); bFits &= i == Main || Zones[Main].Fits.Contains(Zones[i].Name); }
		Say(bFits && Seen[Main] > N * .6 && Seen[Main] < N * .8, "most of it is the main land, and the rest fits it", L);
		const FTransform Go = Land->Start(); const FVector2D G(Go.GetLocation()); Say(Land->ZoneAt(G).Name == Zones[Main].Name && Land->Normal(G).Z > .99 && (!FEndlessLand::HasRoad(Zones[Main]) || FMath::Abs(Land->RoadAt(G)) < 1.), "a level start on the road", Text("%.1f m from it", Land->RoadAt(G)));
		// Sights: in the middle of their patch, all kinds of them, and with room to drive around.
		double Off = 0, Tilt = 0; int Twice = 0; TMap<int32, int> Kinds; int Sights = 0; for (int Y = -12; Y <= 12; ++Y) for (int X = -12; X <= 12; ++X) { FLandThing T; if (!Scene.Sight({ X, Y }, T)) continue; ++Sights; ++Kinds.FindOrAdd(T.Model); if (!X && !Y) continue; FLandThing Beside; if (Scene.Sight({ X + 1, Y }, Beside) && Beside.Model == T.Model) ++Twice; Off = FMath::Max(Off, double(Land->MixAt(FVector2D(T.At)).ToMiddle)); for (int k = 0; k < 16; ++k) { const double A = k * .3927; Tilt = FMath::Max(Tilt, FMath::Abs(double(Land->Height(FVector2D(T.At) + FVector2D(std::cos(A), std::sin(A)) * 2600.)) - T.At.Z)); } }
		int Lines = 0, Shown = 0; for (int i = 0; i < Scene.Models().Num(); ++i) if (Scene.Models()[i].Kind == FLandModel::EKind::Sight && Scene.Models()[i].Zone == Main) { ++Lines; Shown += Kinds.Contains(i); } Say(!Twice && Shown == Lines && Sights == 625 && Off < 6. && Tilt < 400., "a sight in the middle of every patch", Text("%d, at most %.1f m off, the yard differs by %.0f cm, %d of %d kinds", Sights, Off, Tilt, Shown, Lines));
		// Giants: every square has one, both of the main land's are among them, never on a road or at the start, and the next one is less than 1.3 km away.
		{
			TMap<int32, int> Giants; int All = 0, OnRoad = 0; double Start = 1e9, Gap = 0;
			for (int Y = -5; Y <= 5; ++Y) for (int X = -5; X <= 5; ++X)
			{
				FLandThing G; if (!Scene.Giant({ X, Y }, G)) continue; ++All; ++Giants.FindOrAdd(G.Model); const FLandModel& M = Scene.Models()[G.Model]; const FVector2D P(G.At);
				OnRoad += FEndlessLand::HasRoad(Land->ZoneAt(P)) && FMath::Abs(Land->RoadAt(P)) < M.Solid - 15.; Start = FMath::Min(Start, P.Size() / 100. - M.Solid);
				double Next = 1e9; for (int k = 0; k < 9; ++k) { FLandThing B; if (k != 4 && Scene.Giant({ X + k % 3 - 1, Y + k / 3 - 1 }, B)) Next = FMath::Min(Next, (FVector2D(B.At) - P).Size() / 100.); } Gap = FMath::Max(Gap, Next);
			}
			int Own = 0; for (int i = 0; i < Scene.Models().Num(); ++i) Own += Scene.Models()[i].Kind == FLandModel::EKind::Giant && Scene.Models()[i].Zone == Main && Giants.Contains(i);
			Say(All == 121 && Own == 2 && Start > 120. && Gap < 1500. && OnRoad < 12, "giants to find the way by", Text("%d, %d of the main land's kinds, %.0f m from the start, %.0f m to the next at most, %d over a road", All, Own, Start, Gap, OnRoad));
		}
		// Things: never on top of each other's zone, none where a trip starts, and big ones leave room for the car.
		TMap<int32, int> Count; int Near = 0, Tight = 0, Most = 0; TArray<FVector2D> Big; TArray<double> R; for (int Y = -14; Y <= 14; ++Y) for (int X = -14; X <= 14; ++X) { TArray<FLandThing> T; Scene.OnTile({ X, Y }, 1.f, T); Most = FMath::Max(Most, T.Num()); for (const FLandThing& Q : T) { ++Count.FindOrAdd(Q.Model); Near += Q.At.Size2D() < 2500.; const FLandModel& M = Scene.Models()[Q.Model]; if (M.Kind == FLandModel::EKind::Big) { Big.Add(FVector2D(Q.At)); R.Add(M.Solid * 100.); } } }
		for (int i = 0; i < Big.Num(); ++i) for (int k = 0; k < i; ++k) Tight += (Big[i] - Big[k]).Size() < R[i] + R[k] + 500.; std::string Never; for (int i = 0; i < Scene.Models().Num(); ++i) if (Scene.Models()[i].Kind != FLandModel::EKind::Sight && Scene.Models()[i].Kind != FLandModel::EKind::Giant && Scene.Models()[i].Zone == Main && !Count.Contains(i)) Never += ToUtf8(*Scene.Models()[i].Name.ToString()) + " ";
		Say(!Near && !Tight && Never.empty(), "things stand where they should", Text("%d big ones, %d too close together, %d at the start, at most %d on a tile, never seen: %s", Big.Num(), Tight, Near, Most, Never.empty() ? "none" : Never.c_str()));
	}

	/** A car that nobody attacks. What it does changes every second or two: full lock at full boost, handbrake, reverse, long straights. */
	int Drive(const std::string& Repo, int Seed, double Seconds)
	{
		GLogLevel = ELogVerbosity::Type(2); FHarnessFiles::Saved = "/tmp/land/" + std::to_string(getpid()) + "/"; FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank")); TripSettings::Limit = 0; TripSettings::BossPeriod = 1e9f; TripSettings::PrizeTime = 1e9f; TripSettings::RowTime = 1e9f; TripSettings::GoalSeconds = 1e9f;
		UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d -TripLand=%d"), Seed, Seed % 8), Seed); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1; T->NextPrize = 1e9f; T->NextRow = 1e9f; T->NextRow = 1e9f;
		FRandomStream Dice(Seed * 77 + 5); ABuggyPawn& Car = *T->Car(); Car.bAutoDrive = true; float Fresh = 3, Back = 0, Next = 0, Gas = 1, Steer = 0, Stuck = 0, Longest = 0, Was = 0; bool bBoost = false, bDrift = false; double Metres = 0, Worst = 0, Seam = 0, Top = 0, Rough = 0, StuckX = 0, StuckY = 0; int Flips = 0, Stops = 0, Knocks = 0, Bad = 0, Hops = 0, Joins = 0; FVector Last = Car.GetActorLocation(); FString Where; TSet<int32> Zones; int32 Upside = 0;
		for (int Frame = 0; T->News.RoundSeconds < Seconds && Frame < Seconds * 200; ++Frame)
		{
			const float Dt = Frame % 5 ? 1.f / 60.f : 1.f / 30.f; const FBuggyState& S = Car.GetState(); const float Time = T->News.RoundSeconds;
			if (T->Loot()->IsPicking()) { T->Choose(0); W->Step(Dt); continue; }
			if (T->bAtFinish) { T->Press(EKeys::Enter); W->Step(Dt); continue; }
			if (Time >= Next) { Next = Time + Dice.FRandRange(.5f, 3.f); const float K = Dice.FRand(); Gas = K < .9f ? 1.f : -1.f; Steer = Dice.FRand() < .45f ? (Dice.FRand() < .5f ? -1.f : 1.f) : Dice.FRandRange(-.3f, .3f); bBoost = Dice.FRand() < .6f; bDrift = Dice.FRand() < .2f; Car.AddBoost(1.f); if (Dice.FRand() < .02f) { T->Visit(Dice.RandRange(0, T->Land->AllZones().Num() - 1)); Last = Car.GetActorLocation(); Fresh = Time + 3.f; } }
			// The way a person gets out of a corner: back, with the wheel turned.
			FBuggyInput& In = Car.AutoInput; In = FBuggyInput(); if (Stuck > 1.5f && Back < -1.f) Back = 1.6f; Back -= Dt; In.Throttle = Back > 0 ? -1.f : Gas; In.Steer = Steer; In.bBoost = bBoost && In.Throttle > 0; In.bDrift = bDrift && FMath::Abs(Steer) > .3f; // with the wheels straight it's the handbrake
			const float Before = T->News.RoundSeconds; W->Step(Dt); const float D = T->News.RoundSeconds - Before; if (D <= 0) continue;
			T->HealCar(T->CarMax()); const FVector At = Car.GetActorLocation(); const double Way = FVector::Dist2D(At, Last) * .01; if (Way < 20) Metres += Way; const float Pace = Way / D; Last = At; Top = FMath::Max(Top, double(Pace)); Zones.Add(T->ZoneIndex); Hops += S.GroundedWheels == 0;
			const float Floor = T->FloorAt(FVector2f(At.X, At.Y)); if (Floor - At.Z > Worst) { Worst = Floor - At.Z; if (Worst > 60 && !Bad++) std::printf("  seed %d: %.0f cm below the ground at %.0f %.0f, %.1f s\n", Seed, Worst, At.X * .01, At.Y * .01, Time); }
			Stuck = Pace < 1.2f ? Stuck + D : 0.f; if (Stuck > Longest) { Longest = Stuck; StuckX = At.X * .01; StuckY = At.Y * .01; Where = T->Land->AllZones()[T->ZoneIndex].DisplayName + FString::Printf(TEXT(", %.0f degrees, up %.2f, wheels %d"), std::acos(T->Land->Normal(FVector2D(At)).Z) * 57.3, Car.GetActorUpVector().Z, S.GroundedWheels); FVector Out = At; if (T->Ground->PushOut(Out, 300.f)) Where += TEXT(", at something solid"); }
			if (Stuck > 1.f && Frame % 15 == 0 && std::getenv("LAND_TALK")) std::printf("  %.1f s: at %.1f %.1f %.1f, %.0f cm over the ground, speed %.2f, gas %.0f, steer %.1f, wheels %d, nose %.2f %.2f %.2f, up %.2f\n", Time, At.X * .01, At.Y * .01, At.Z * .01, At.Z - Floor, S.Velocity.Size() * .01, In.Throttle, In.Steer, S.GroundedWheels, Car.GetActorForwardVector().X, Car.GetActorForwardVector().Y, Car.GetActorForwardVector().Z, Car.GetActorUpVector().Z);
			Stops = T->DoneStops.Num();
			// Where two tiles meet, the triangles of both have to be at the same height.
			if (Frame % 30 == 0 && Time > Fresh) for (int i = 0; i < 8; ++i) { const double Edge = std::floor(At.X / 9600.) * 9600., Y = At.Y + (i - 4) * 700.; const double Gap = FMath::Abs(T->FloorAt(FVector2f(Edge - 1., Y)) - T->FloorAt(FVector2f(Edge + 1., Y))); if (Gap > Seam) { Seam = Gap; if (Gap > 4.) std::printf("  seed %d: a seam of %.1f cm at %.2f %.2f, slope %.0f, car %.0f %.0f, %.1f s\n", Seed, Gap, Edge * .01, Y * .01, std::acos(T->Land->Normal(FVector2D(Edge, Y)).Z) * 57.3, At.X * .01, At.Y * .01, Time); } ++Joins; }
		}
		const bool bGood = Worst < 60 && Longest < 6 && Seam < 4 && T->News.RoundSeconds >= Seconds - 1;
		std::printf("%s  seed %d: %.0f s, %.1f km, %d zones, top %.0f km/h, in the air %.0f %%, %.0f cm below the ground, stood still %.1f s at most (%s, %.0f %.0f), put back %d times, %d sights, seams %.1f cm\n", bGood ? "ok  " : "FAIL", Seed, T->News.RoundSeconds, Metres * .001, Zones.Num(), Top * 3.6, 100. * Hops / FMath::Max(1., Seconds * 54), FMath::Max(0., Worst), Longest, ToUtf8(*Where).c_str(), StuckX, StuckY, Car.Recoveries, Stops, Seam); std::fflush(stdout);
		return bGood ? 0 : 1;
	}
}

int TestLand(const std::string& Repo, int Seeds, double Seconds)
{
	std::fflush(stdout); int Live = 0, St = 0; const int From = std::getenv("LAND_FROM") ? std::atoi(std::getenv("LAND_FROM")) : 1; const int AtOnce = std::max(1, std::getenv("HARNESS_AT_ONCE") ? std::atoi(std::getenv("HARNESS_AT_ONCE")) : 4);
	const auto Run = [&](auto&& What) { if (Live >= AtOnce) { wait(&St); Failed += St != 0; --Live; } const pid_t P = fork(); if (!P) { Failed = 0; _exit(What()); } ++Live; };
	for (int S = 0; S < 8; ++S) Run([&] { GLogLevel = ELogVerbosity::Type(2); FStage::Wake(Repo); FStage::LoadMap("", TEXT("Blank")); FStage::Open(TEXT("-TripSeed=1"), 1); std::printf("main land %d\n", S); Formula(S * 101 + 7, S); return Failed ? 1 : 0; });
	for (int S = From; S < From + Seeds; ++S) Run([&] { return Drive(Repo, S, Seconds); });
	while (wait(&St) > 0) Failed += St != 0; std::printf(Failed ? "%d failed\n" : "The land holds.\n", Failed); return Failed ? 1 : 0;
}
