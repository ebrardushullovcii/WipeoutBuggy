// The F1 pages for achievements and for the cloud. Nothing on them changes how a round goes, but see "Rounds with changed rules count too".
#include "CloudSaves.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "HAL/PlatformTime.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RoundController.h"
#include "SaveSteps.h"
#include "Stores.h"
#include "Trophies.h"
#include "TrophyDesk.h"
#include "TunePanel.h"

namespace TrophyPage
{
	static int32 Picked = 0;
	static UTrophyDesk* Desk(const UTunePanel* Me) { const UWorld* W = Me->World(); return W && W->GetGameInstance() ? W->GetGameInstance()->GetSubsystem<UTrophyDesk>() : nullptr; }
	static SMenuScreens* Menu(const UTunePanel* Me) { const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr; return C ? C->Menu() : nullptr; }
	static const FTrophy* Here() { const TArray<FTrophy>& All = FTrophies::All(); return All.IsValidIndex(Picked) ? &All[Picked] : nullptr; }
	static FString StoreSays()
	{
		const IGameStore& S = FStores::Get();
		if (S.Name().IsEmpty()) return TEXT("none");
		return S.Name() + (S.IsReady() ? TEXT(", signed in") : TEXT(", nobody signed in"));
	}

	static FTunePageMaker Trophies(TEXT("Achievements"), 49, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Group = ETuneGroup::Rounds;
		P.Action(TEXT("Open the page"), [Me] { SMenuScreens* M = Menu(Me); if (M && M->Current() == EMenu::Title) M->OpenTrophies(); else Me->Say(TEXT("Go to the title first")); },
			[] { return FString::Printf(TEXT("%d of %d"), FTrophies::Get().HowMany(), FTrophies::All().Num()); });
		P.Switch(TEXT("Show a sign when one is earned"), "TrophySigns", [] { return UTrophyDesk::bSigns; }, [](bool b) { UTrophyDesk::bSigns = b; }).Starts(1);
		P.Number(TEXT("The sign stays"), TEXT("s"), "TrophySignStays", .5, 2, 12, 1, [] { return UTrophyDesk::SignStays; }, [](double V) { UTrophyDesk::SignStays = float(V); }).Starts(5);
		P.Switch(TEXT("Rounds with changed rules count too"), "TrophyF1Counts", [] { return FTrophies::bF1Counts; }, [](bool b) { FTrophies::bF1Counts = b; }).Starts(0);
		P.Action(TEXT("Does this round count"), [] {}, [] { return FTrophies::Get().IsSpoiled() ? FString(TEXT("no, F1 has changed its rules")) : FString(TEXT("yes")); });
		P.Choice(TEXT("Pick one"), NAME_None, [] { TArray<FString> Out; for (const FTrophy& T : FTrophies::All()) Out.Add(T.Title); return Out; }, [] { return Picked; }, [](int32 i) { Picked = i; });
		P.Action(TEXT("What it takes"), [] {}, [] { const FTrophy* T = Here(); return T ? T->What : FString(); });
		P.Action(TEXT("How far it is"), [] {}, [] { const FTrophy* T = Here(); return !T ? FString() : FTrophies::Get().Has(T->Name) ? FString(TEXT("earned")) : FString::Printf(TEXT("%.0f of %.0f"), FTrophies::Get().Now(*T), FTrophies::Get().Need(*T)); });
		P.Action(TEXT("Show its sign"), [Me] { UTrophyDesk* D = Desk(Me); const FTrophy* T = Here(); if (D && T) D->Show(T->Name); });
		P.Action(TEXT("Earn it or take it back"), [Me]
		{
			const FTrophy* T = Here();
			if (!T) return;
			if (FTrophies::Get().Has(T->Name)) { FTrophies::Get().TakeBack(T->Name); Me->Say(TEXT("Taken back. A store that has it gives it back")); }
			else FTrophies::Get().Give(T->Name);
		}).Careful();
		P.Action(TEXT("Store"), [] {}, [] { return StoreSays(); });
		P.Action(TEXT("Last handed over"), [] {}, [] { return UTrophyDesk::HandedAt < 0. ? FString(TEXT("never")) : FString::Printf(TEXT("%.0f s ago, %d in total"), FPlatformTime::Seconds() - UTrophyDesk::HandedAt, UTrophyDesk::Handed); });
		P.Switch(TEXT("Pretend there's a store"), NAME_None, [] { return FStores::IsPretend(); }, [](bool b) { FStores::Pretend(b); }).Starts(0);
		P.Switch(TEXT("The pretend store is online"), NAME_None, [] { return FPretendStore::bPlugged; }, [](bool b) { FPretendStore::bPlugged = b; }).Starts(1);
		P.Action(TEXT("Forget all achievements, in the store too"), [Me]
		{
			static double Asked = -100.;
			const double Now = FPlatformTime::Seconds();
			if (Now - Asked > 3.) { Asked = Now; Me->Say(TEXT("Press Enter again to lose all of them. The old file is kept"), 3.f); return; }
			Asked = -100.;
			FStores::Get().Forget();
			FTrophies::Get().ForgetAll();
			Me->Say(TEXT("All gone"));
		}).Careful();
	});

	static FTunePageMaker Clouds(TEXT("Cloud saves"), 50, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Group = ETuneGroup::Rounds;
		P.Switch(TEXT("Cloud saves"), "CloudSaves", [] { return FCloudSaves::bWanted; }, [](bool b) { FCloudSaves::bWanted = b; }).Starts(1);
		P.Action(TEXT("What it's doing"), [] {}, [] { const FString S = FCloudSaves::Get().Says(); return S.IsEmpty() ? FString(TEXT("no cloud here")) : S; });
		P.Action(TEXT("This device"), [] {}, [] { return FCloudSaves::Get().Device(); });
		P.Action(TEXT("Last written"), [] {}, [] { const double At = FCloudSaves::Get().PostedAt; return At < 0. ? FString(TEXT("not yet")) : FString::Printf(TEXT("%.0f s ago"), FPlatformTime::Seconds() - At); });
		P.Action(TEXT("Look for news now"), [Me]
		{
			const SMenuScreens* M = Menu(Me);
			UProfile* F = UProfile::Get(Me->World());
			if (!F || !M || M->Current() != EMenu::Title) { Me->Say(TEXT("Only on the title")); return; }
			if (!FCloudSaves::Get().IsOn()) { Me->Say(TEXT("There is no cloud here. \"Pretend there's a store\" on the Achievements page makes one"), 3.f); return; }
			if (FStores::IsPretend()) F->KeepCopy(); // those points are made up
			Me->Say(F->TakeInCloud() ? TEXT("Something new came in") : TEXT("Nothing new"));
		});
		P.Action(TEXT("Pretend another device has won a race and 500 points"), [Me]
		{
			if (!FStores::IsPretend() || !FCloudSaves::Get().IsOn()) { Me->Say(TEXT("First switch on \"Pretend there's a store\" on the Achievements page"), 3.f); return; }
			FStores::Get().PutLetter(TEXT("pretend"), FString::Printf(TEXT("{\"version\":1,\"profile\":{\"version\":%d,\"points\":500,\"racesWon\":[\"SaltRush\"],\"cloud\":{\"era\":%d,\"me\":\"pretend\",\"shares\":{\"pretend\":{\"points\":500,\"totals.rounds\":1}}}}}"),
				FSaveSteps::Now(TEXT("Profile")), FCloudSaves::Get().Era()));
			Me->Say(TEXT("It's in the cloud. \"Look for news now\" brings it here"), 3.f);
		}).Careful();
	});
}
