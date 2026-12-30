// Writes down what happens in a race while the game's own race test runs it, for race_count.py. It only looks: a race runs the same with and without.
// Set HARNESS_WATCH=1 and it lands next to the test's report, as watch.json.
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceTrack.h"
#include "RaceWatch.h"
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <fstream>

namespace
{
	std::string Say(const char* How, ...)
	{
		char Text[400]; va_list A; va_start(A, How); std::vsnprintf(Text, sizeof(Text), How, A); va_end(A); return Text;
	}
	void Join(std::string& To, const std::string& What) { if (!To.empty()) To += ","; To += What; }
	std::string List(const TArray<float>& Of) { std::string Out; for (float V : Of) Join(Out, Say("%.2f", V)); return "[" + Out + "]"; }
}

void FRaceWatch::Event(const char* Kind, float T, float S) { Join(Events, Say("[%.2f,%.1f,\"%s\"]", T, S, Kind)); }

void FRaceWatch::Crawl(UWorld* W, const FRacer& Me, float T)
{
	// Eight rays around the car, 8 m long, along its own floor. Nothing in the game notices them.
	const FTransform At = Me.Car->GetActorTransform(); FCollisionQueryParams Q; Q.AddIgnoredActor(Me.Car);
	double Near = 800.; int32 Turn = -1; std::string What;
	for (int32 i = 0; i < 8; ++i)
	{
		const double A = i * UE_PI / 4.; const FVector Way = At.TransformVectorNoScale(FVector(std::cos(A), std::sin(A), 0.));
		FHitResult H; if (!W->LineTraceSingleByChannel(H, At.GetLocation(), At.GetLocation() + Way * 800., ECC_Vehicle, Q) || H.Distance >= Near) continue;
		Near = H.Distance; Turn = i * 45; What = "?";
		if (const UStaticMeshComponent* C = Cast<UStaticMeshComponent>(H.GetComponent()); C && C->GetStaticMesh()) What = ToUtf8(*C->GetStaticMesh()->GetName());
		else if (const AActor* Other = H.GetActor()) What = ToUtf8(*Other->GetName());
	}
	for (char& C : What) if (C == '"' || C == '\\') C = ' ';
	const FBuggyState& S = Me.State(); const FBuggyInput In = Me.Car->GetInput();
	// Second, station, sideways, half the road's width, above the road, km/h along the road, km/h at all, wheels on the ground, kind of ground, its share of the top speed,
	// gas, steering, boost, drift, spinning, how upright, health, shortcut, metres to the nearest thing, its angle from ahead, its name.
	Join(Slow, Say("[%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%.1f,%d,%d,%.2f,%.2f,%.2f,%d,%d,%d,%.2f,%.2f,%d,", T, Me.Spot.S, Me.Spot.U, Me.Spot.Half, Me.Spot.Above, (Me.Vel | Me.Spot.Dir) * 0.036, Me.Vel.Size() * 0.036, S.GroundedWheels, int32(S.Ground), S.GroundPace,
		In.Throttle, In.Steer, In.bBoost ? 1 : 0, In.bDrift ? 1 : 0, S.bSpinning ? 1 : 0, At.TransformVectorNoScale(FVector::UpVector).Z, Me.Health / FMath::Max(Me.MostHealth, 1.f), Me.Spot.Cut) + Say("%.1f,%d,\"%s\"]", Turn < 0 ? -1. : Near / 100., Turn, What.substr(0, 80).c_str()));
}

void FRaceWatch::Step(UWorld* W, float Dt)
{
	const ARaceGameMode* Mode = W->GetAuthGameMode<ARaceGameMode>();
	const ARaceDirector* Race = Mode ? Mode->GetDirector() : nullptr;
	if (!Race || !Race->GetTrack() || Race->GetRacers().IsEmpty()) return;
	const TArray<FRacer>& All = Race->GetRacers();
	if (Road.empty())
	{
		const ARaceTrack& R = *Race->GetTrack(); std::string Cuts;
		for (const FRaceCut& C : R.Cuts) Join(Cuts, Say("[%.1f,%.1f]", C.Start, C.End));
		Road = Say("\"length\":%.2f,\"lap\":%.2f,", R.Length, R.Lap) + "\"lips\":" + List(R.Lips) + ",\"gaps\":" + List(R.Gaps) + ",\"bridges\":" + List(R.Bridges) + ",\"cuts\":[" + Cuts + "]";
		Flights.resize(All.Num());
	}
	bMissed = Race->IsMissed();
	if (Race->GetPhase() != ERacePhase::Race) return;
	const float T = Race->GetClock();
	for (int32 i = 0; i < All.Num(); ++i)
	{
		const FRacer& X = All[i]; FFlight& F = Flights[i];
		const bool bAir = X.State().GroundedWheels == 0 && X.Fall <= 0.f && X.Down <= 0.f && !X.bFinished;
		if (bAir && F.Air <= 0.f) F = { 0.f, X.Spot.S, X.Spot.U, float(X.Vel.Size2D()) * 0.01f, X.Spot.Cut, X.HitAge < 1.5f };
		if (bAir) { F.Air += Dt; continue; }
		// Who, second it came down, from and to along the road, seconds in the air, m/s, sideways before and after, half the road's width there, shortcut before and after, fell, was hit just before.
		if (F.Air > 0.35f) Join(Air, Say("[%d,%.2f,%.1f,%.1f,%.2f,%.1f,%.1f,%.1f,%.1f,%d,%d,%d,%d]", X.bPlayer ? 1 : 0, T, F.S, X.Spot.S, F.Air, F.Speed, F.U, X.Spot.U, X.Spot.Half, F.Cut, X.Spot.Cut, X.Fall > 0.f ? 1 : 0, F.bHit ? 1 : 0));
		F.Air = 0.f;
	}
	const FRacer* Me = Race->GetPlayer();
	if (Me && !Me->bFinished)
	{
		if (Top.empty()) { const UBuggyTuning& U = Me->Car->Tuning(); Top = Say("\"top\":%.2f,\"boost_top\":%.2f", U.TopSpeed, U.BoostTopSpeed); }
		const float S = Me->Spot.S;
		const FSeen Now = { Me->Place, Me->Hits + Me->Rammed, Me->HitsTaken, Me->Wipeouts, Me->Falls, Me->StuckCount, Me->Item != ERaceItem::None, Me->Spot.Cut >= 0, Flights[Me->Id].Air > 0.5f };
		if (bStarted)
		{
			if (Now.Place != Was.Place) Event(Now.Place < Was.Place ? "passed" : "was passed", T, S);
			if (Now.Hits > Was.Hits) Event("hit someone", T, S);
			if (Now.Taken > Was.Taken) Event("got hit", T, S);
			if (Now.Wipeouts > Was.Wipeouts) Event("wiped out", T, S);
			if (Now.Falls > Was.Falls) Event("fell", T, S);
			if (Now.Stuck > Was.Stuck) Event("stuck", T, S);
			if (Now.bItem && !Was.bItem) Event("box", T, S);
			// Things that last count for as long as they last.
			if (Now.bCut || Was.bCut) if (Now.bCut != Was.bCut || T >= NextLong) Event("shortcut", T, S);
			if (Now.bAir || Was.bAir) if (Now.bAir != Was.bAir || T >= NextLong) Event("jump", T, S);
		}
		Was = Now; bStarted = true;
		if (T >= NextSlow && T > 8.f && Me->Fall <= 0.f && Me->Down <= 0.f && (Me->Vel | Me->Spot.Dir) < 1000.) { NextSlow = T + 0.5f; Crawl(W, *Me, T); }
	}
	if (T >= NextLong) NextLong = T + 0.5f;
	if (T >= NextSample)
	{
		NextSample += 1.f; std::string Row = Say("%.2f", T);
		for (const FRacer& X : All) Join(Row, Say("%.1f", X.Spot.S)); // the player first, then the rivals, in the order of "who"
		Join(Samples, "[" + Row + "]");
		if (Who.empty()) for (const FRacer& X : All) Join(Who, X.bPlayer ? "\"You\"" : "\"" + ToUtf8(*X.Row.Title) + "\"");
	}
}

void FRaceWatch::Save(const std::string& File) const
{
	if (Road.empty()) return;
	std::ofstream(File) << "{" << Road << (Top.empty() ? "" : ",") << Top << ",\"who\":[" << Who << "],\"at\":[" << Samples << "],\"air\":[" << Air << "],\"events\":[" << Events << "],\"slow\":[" << Slow << "],\"missed_end\":" << (bMissed ? "true" : "false") << "}";
}
