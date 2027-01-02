// How the car feels in Road Trip next to an ordinary round, in numbers: play feel <repo> <maps folder> [Name=value for a line of the F1 page]
// The same simple driver goes flat out along a road of Sunburn Beach and through the endless land. Nothing can wreck the car.
#include "Stage.h"
#include "TripBot.h"
#include "EndlessLand.h"
#include "EngineUtils.h"
#include "LootField.h"
#include "BuggyPawn.h"
#include "Nonstop.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TripSettings.h"
#include <cstdio>
#include <cstdlib>
#include <sys/wait.h>
#include <unistd.h>

bool SetTripLine(const std::string& Name, float V);

namespace
{
	struct FFeel
	{
		double Time = 0, Air = 0, Two = 0, Speed = 0, Bob = 0, High = 0, Lean = 0, Turn = 0, Shake = 0; int Hops = 0, Long = 0; bool bUp = false; float Was = 0, WasZ = 0; double Up = 0;
		void Add(ABuggyPawn& Car, double Dt)
		{
			const FBuggyState& S = Car.GetState(); Time += Dt; const bool bAir = !S.GroundedWheels; Air += bAir * Dt; Two += (S.GroundedWheels < 4) * Dt; Speed += S.Velocity.Size2D() * .01 * Dt; Bob += FMath::Abs(S.Velocity.Z) * .01 * Dt; High += S.HighUp * .01 * Dt;
			Shake += FMath::Abs(S.Velocity.Z - WasZ) * .01; WasZ = S.Velocity.Z; Turn += FMath::Abs(S.AngularVelocity.Z) * Dt;
			Up = bAir ? Up + Dt : 0; if (bAir && Up > .25 && !bUp) { ++Hops; bUp = true; } if (!bAir) bUp = false; if (bAir && Up > 1 && Up - Dt <= 1) ++Long;
		}
		void Say(const char* Name) const { std::printf("%-26s %4.0f s  %5.1f km/h  in the air %4.1f %%  not on all wheels %4.1f %%  hops a minute %4.1f  over a second %4.1f  up and down %4.2f m/s  jolts %5.1f m/s2\n", Name, Time, Speed / Time * 3.6, Air / Time * 100, Two / Time * 100, Hops / Time * 60, Long / Time * 60, Bob / Time, Shake / Time); std::fflush(stdout); }
	};
	void Toward(ABuggyPawn& Car, const FVector2D& To) { Car.bAutoDrive = true; FBuggyInput& In = Car.AutoInput; In = FBuggyInput(); In.Throttle = 1; const FVector F = Car.GetActorForwardVector(), At = Car.GetActorLocation(); const double A = std::atan2(To.Y - At.Y, To.X - At.X) - std::atan2(F.Y, F.X); In.Steer = float(FMath::Clamp(std::atan2(std::sin(A), std::cos(A)) * 1.6, -1., 1.)); In.bBoost = std::fmod(Car.GetWorld()->GetTimeSeconds(), 8.) < 2.; }
}

int TestFeel(const std::string& Repo, const std::string& Maps, const std::vector<std::string>& Lines)
{
	std::fflush(stdout);
	for (const std::string Map : { "Coast", "Redwater" }) if (!fork())
	{
		FStage::Wake(Repo); if (!FStage::LoadMap(Maps, FString(Map.c_str()))) _exit(1); UWorld* W = FStage::Open(TEXT("-RoundTest=idle -Waves=Normal -Difficulty=Medium"), 5); const ARoundController* PC = Cast<ARoundController>(W->GetFirstPlayerController()); ARoundGame* G = PC ? PC->GetRound() : nullptr; if (!G) _exit(1); for (TActorIterator<AActor> It(W); It; ++It) if (It->GetClass()->CppName == "ARoundTest") It->Destroy(); FNonstop::bByHand = true; FRoundSetup S; S.Map = FName(FString(Map.c_str())); S.Difficulty = "Medium"; S.Car = "Buggy"; G->UseSetup(S); G->Restart(); ABuggyPawn& Car = *G->Car(); FFeel F;
		const auto& P = G->Map().Roads[0].Points; int At = int(P.Num()) - 5; const FVector2D A(P[At].X, P[At].Y), B(P[At - 4].X, P[At - 4].Y); FHitResult Hit; float Floor = 0; if (W->LineTraceSingleByChannel(Hit, FVector(A.X, A.Y, 20000), FVector(A.X, A.Y, -20000), ECC_Vehicle)) Floor = Hit.ImpactPoint.Z; Car.PlaceAt(FVector(A.X, A.Y, Floor + 120), FVector((B - A).GetSafeNormal(), 0));
		int Way = -1; for (int i = 0; i < 60 * 90; ++i)
		{
			const FVector C = Car.GetActorLocation(); while (At > 2 && At < P.Num() - 3 && FVector2D::Distance(FVector2D(P[At].X, P[At].Y), FVector2D(C)) < 1400) At += Way; if (At <= 2) Way = 1, At = 3; if (At >= P.Num() - 3) Way = -1, At = P.Num() - 4;
			Toward(Car, FVector2D(P[At].X, P[At].Y)); W->Step(1.f / 60.f); if (i > 120) F.Add(Car, 1. / 60);
		}
		F.Say(("a round, " + Map).c_str()); _exit(0);
	} else wait(nullptr);
	FStage::Wake(Repo);
	for (const char* Zone : { "Coast", "Redwater", "Moon", "Dam", "Ship", "Corn", "Airport", "Ski" }) if (!fork())
	{
		FFeel F; for (int Seed = 1; Seed <= 3; ++Seed)
		{
			FStage::LoadMap("", TEXT("Blank")); for (const std::string& L : Lines) SetTripLine(L.substr(0, L.find('=')), float(std::atof(L.c_str() + L.find('=') + 1))); SetTripLine("Density", 0);
			UWorld* W = FStage::Open(FString::Printf(TEXT("-TripSeed=%d"), Seed), Seed); ARoadTrip* T = ARoadTrip::In(W); if (!T) _exit(1); int Which = 0; for (int i = 0; i < T->Land->AllZones().Num(); ++i) if (T->Land->AllZones()[i].Name == Zone) Which = i;
			T->Visit(Which); 
			for (int i = 0; i < 60 * 40; ++i) { T->Health = T->MaxHealth; if (T->Loot()->IsPicking()) T->Press(EKeys::Enter); ABuggyPawn& Car = *T->Car(); const double A = Seed * 2.1 + .5 * std::sin(i / 60. * .25); Toward(Car, FVector2D(Car.GetActorLocation()) + FVector2D(std::cos(A), std::sin(A)) * 9000.);/* straight out into the land, not in circles on the level start */ W->Step(1.f / 60.f); if (i > 120 && T->Land->AllZones()[T->ZoneIndex].Name == Zone) F.Add(Car, 1. / 60); }
		}
		F.Say(("a trip, " + std::string(Zone)).c_str()); _exit(0);
	} else wait(nullptr);
	return 0;
}
