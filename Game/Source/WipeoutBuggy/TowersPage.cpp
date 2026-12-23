// The page of the F1 menu for the towers with a character of their own.
#include "BuggyPawn.h"
#include "GameData.h"
#include "KickerAct.h"
#include "PhonyAct.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace TowersPage
{
	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static ATowerActor* Closest(const ARoundGame* R, FName Type)
	{
		ATowerActor* Best = nullptr;
		if (R && R->Car()) for (ATowerActor* T : R->AllTowers()) if (T->Info->Name == Type && (!Best || FVector::Dist2D(T->GetActorLocation(), R->Car()->GetActorLocation()) < FVector::Dist2D(Best->GetActorLocation(), R->Car()->GetActorLocation()))) Best = T;
		return Best;
	}
	static int32 Main = 0, Tier = 0, Side = 0;

	static FTunePageMaker Kicker(TEXT("Kicker"), 41, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		P.Choice(TEXT("Path"), NAME_None, [] { return TArray<FString>{ TEXT("Stunt show"), TEXT("Kickboxer") }; }, [] { return Main; }, [](int32 I) { Main = I; });
		P.Number(TEXT("Tier"), TEXT(""), NAME_None, 1, 0, 6, 0, [] { return Tier; }, [](double V) { Tier = FMath::RoundToInt(V); }).Starts(0);
		P.Number(TEXT("Other path's tier"), TEXT(""), NAME_None, 1, 0, 2, 0, [] { return Side; }, [](double V) { Side = FMath::RoundToInt(V); }).Starts(0);
		P.Action(TEXT("Put her on the closest square, for free"), [G] { if (ARoundGame* R = G()) R->FreeTower("RampTower", Main == 0 ? Tier : Side, Main == 0 ? Side : Tier); });
		P.Action(TEXT("Take me to her ramp"), [G, Me]
		{
			ARoundGame* R = G();
			const ATowerActor* T = Closest(R, "RampTower");
			if (!T) { Me->Say(TEXT("Put her somewhere first")); return; }
			const FVector Way = T->GetActorRightVector();
			R->Car()->PlaceAt(T->GetActorLocation() - Way * 3000. + FVector(0, 0, 200), Way, 14.f);
			R->Car()->AddBoost(1.f);
		}, [] { return FKicker::Score < 0 ? FString(TEXT("No jump yet")) : FString::Printf(TEXT("Last jump: %d of 10"), FKicker::Score); });
		P.Number(TEXT("Extra push from the springy ramp"), TEXT("%"), "KickerSpring", 5, 0, 60, 0, [] { return FKicker::Spring; }, [](double V) { FKicker::Spring = V; }).Starts(15);
		P.Number(TEXT("How long you hang in the air"), TEXT("%"), "KickerHang", 10, 50, 250, 0, [] { return FKicker::Hang; }, [](double V) { FKicker::Hang = V; }).Starts(100);
		P.Number(TEXT("Help with aiming at the ramp"), TEXT("%"), "KickerAim", 25, 0, 200, 0, [] { return FKicker::Aim; }, [](double V) { FKicker::Aim = V; }).Starts(100);
		P.Number(TEXT("How far her boots shoot out"), TEXT("%"), "KickerReach", 10, 0, 100, 0, [] { return FKicker::Reach; }, [](double V) { FKicker::Reach = V; }).Starts(100);
	}, [](UWorld* W) { return Round(W) != nullptr; });

	static int32 PhonyMain = 0, PhonyTier = 0, PhonySide = 0;
	static FTunePageMaker Phony(TEXT("Big Phony"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Round(Me->World()); };
		P.Choice(TEXT("Path"), NAME_None, [] { return TArray<FString>{ TEXT("Superstar"), TEXT("Stuntman") }; }, [] { return PhonyMain; }, [](int32 I) { PhonyMain = I; });
		P.Number(TEXT("Tier"), TEXT(""), NAME_None, 1, 0, 6, 0, [] { return PhonyTier; }, [](double V) { PhonyTier = FMath::RoundToInt(V); }).Starts(0);
		P.Number(TEXT("Other path's tier"), TEXT(""), NAME_None, 1, 0, 2, 0, [] { return PhonySide; }, [](double V) { PhonySide = FMath::RoundToInt(V); }).Starts(0);
		P.Action(TEXT("Put him on the closest square, for free"), [G] { if (ARoundGame* R = G()) R->FreeTower("Decoy", PhonyMain == 0 ? PhonyTier : PhonySide, PhonyMain == 0 ? PhonySide : PhonyTier); });
		P.Action(TEXT("Fall over now (Stuntman 3 and up)"), [] { FPhony::bTopple = true; });
		P.Action(TEXT("Take off now (Stuntman 6)"), [] { FPhony::bLaunch = true; });
		P.Number(TEXT("From how far surfers fall for him"), TEXT("%"), "PhonyReach", 10, 20, 300, 0, [] { return FPhony::Reach; }, [](double V) { FPhony::Reach = V; }).Starts(100);
		P.Number(TEXT("How many fit around him"), TEXT("%"), "PhonyHolds", 25, 25, 500, 0, [] { return FPhony::Holds; }, [](double V) { FPhony::Holds = V; }).Starts(100);
		P.Number(TEXT("How long they stay"), TEXT("%"), "PhonyStay", 25, 25, 500, 0, [] { return FPhony::Stay; }, [](double V) { FPhony::Stay = V; }).Starts(100);
	}, [](UWorld* W) { return Round(W) != nullptr; });
}
