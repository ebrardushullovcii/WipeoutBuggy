// The drivers' page of the F1 menu: anybody behind the wheel, and their challenges without playing for them.
#include "BuggyPawn.h"
#include "Challenges.h"
#include "GameData.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

namespace DriverPage
{
	static ARoundController* Player(const UWorld* W) { return W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr; }
	static int32 Guest = 1, Nearly = 5;
	static TArray<FString> Names() { TArray<FString> L; for (const FName N : FChallenges::Everyone()) L.Add(FGameData::Get().Table("drivers").Get(N).Text("DisplayName")); return L; }

	static FTunePageMaker Page(TEXT("Drivers"), 46, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto R = [Me]() -> ARoundGame* { const ARoundController* C = Player(Me->World()); return C ? C->GetRound() : nullptr; };
		const auto G = [Me] { return UProfile::Get(Me->World()); };
		P.Choice(TEXT("Behind the wheel, right now"), NAME_None, [] { return Names(); }, [R] { const ARoundGame* X = R(); return X ? FMath::Max(FChallenges::Everyone().Find(X->DriverName()), 0) : 0; }, [R](int32 I) { if (ARoundGame* X = R()) X->SwapDriver(FChallenges::Everyone()[I]); });
		P.Switch(TEXT("Drivers' bonuses"), "DriverBonus", [] { return ARoundGame::bDriverBonus; }, [R](bool b) { ARoundGame::bDriverBonus = b; if (ARoundGame* X = R()) X->SwapDriver(X->DriverName()); });
		P.Choice(TEXT("Entrance of a new driver (Enter)"), NAME_None, [] { return Names(); }, [] { return Guest; }, [](int32 I) { Guest = I; })
			.OnEnter([G, Me]
			{
				UProfile* F = G(); const ARoundController* C = Player(Me->World());
				if (!F || !C || !C->Menu()) return;
				const FName Who = FChallenges::Everyone()[Guest];
				if (Who == "NanaNitro" || F->Owns("Driver", Who)) { Me->Say(TEXT("Already yours. Lock them all again below to see it once more")); return; }
				F->KeepCopy();
				F->WelcomeDriver(Who);
				C->Menu()->Open(EMenu::Ride);
			});
		P.Choice(TEXT("One step before this driver (Enter)"), NAME_None, [] { return Names(); }, [] { return Nearly; }, [](int32 I) { Nearly = I; })
			.OnEnter([G, Me]
			{
				UProfile* F = G(); const FName Who = FChallenges::Everyone()[Nearly];
				if (!F) return;
				const bool bAdds = Who == "ProfessorPuddle" || Who == "Pinchy" || Who == "SirFloats" || Who == "ScaredyCrow" || Who == "BellaForte" || Who == "CaptainJetlag" || Who == "Brrnard";
				if (!bAdds) { Me->Say(TEXT("That one has to happen in a single round")); return; }
				F->KeepCopy();
				// Nothing counts before the map that brings the driver is open.
				const bool bOpened = !FChallenges::IsKnown(Who, *F);
				if (bOpened) F->Unlock("Map", FChallenges::MapFor(Who));
				F->SetChallenge(Who, FChallenges::Need(Who) - (Who == "Pinchy" || Who == "BellaForte" || Who == "CaptainJetlag" ? 3.f : Who == "Brrnard" ? 40.f : 1.f)); F->Keep();
				Me->Say(bOpened ? FString::Printf(TEXT("%s is open now, too. %s"), *FChallenges::MapOf(Who), *FChallenges::Text(Who)) : FChallenges::Text(Who));
			});
		P.Action(TEXT("Selected challenge and progress"), [G, Me]
		{
			const UProfile* F = G();
			const FName Who = FChallenges::Everyone()[Nearly];
			if (F) Me->Say(Who == "NanaNitro" ? FString(TEXT("Your first driver")) : FChallenges::Text(Who), 5.f);
		}, [G]
		{
			const UProfile* F = G();
			const FName Who = FChallenges::Everyone()[Nearly];
			if (!F) return FString();
			if (F->Owns("Driver", Who)) return FString(TEXT("Yours"));
			if (!FChallenges::IsKnown(Who, *F)) return FString(TEXT("Open ")) + FChallenges::MapOf(Who);
			const FString How = FChallenges::Progress(Who, *F);
			return How.IsEmpty() ? FString(TEXT("Still to do")) : How;
		});
		P.Action(TEXT("Jump challenges: airport total and moon record"), [G, Me]
		{
			if (const UProfile* F = G()) Me->Say(FChallenges::Progress("CaptainJetlag", *F) + TEXT(" / ") + FChallenges::Progress("AuntieGravity", *F), 4.f);
		}, [G]
		{
			const UProfile* F = G();
			return F ? FString::Printf(TEXT("%.1f s / %.2f s"), F->Challenge("CaptainJetlag"), F->Challenge("AuntieGravity")) : FString();
		});
		P.Action(TEXT("Lock all drivers again"), [G, R] { if (UProfile* F = G()) { F->KeepCopy(); F->LockDrivers(); } if (ARoundGame* X = R()) X->SwapDriver("NanaNitro"); }, [G] { const UProfile* F = G(); int32 N = 0; if (F) for (const FName D : FChallenges::Everyone()) N += F->CanUse("Driver", D); return FString::Printf(TEXT("%d of %d are yours"), N, FChallenges::Everyone().Num()); });
	}, [](UWorld* W) { const ARoundController* C = Player(W); return C && C->Menu(); });
}
