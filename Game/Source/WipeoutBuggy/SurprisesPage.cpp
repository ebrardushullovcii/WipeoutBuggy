// The surprises' page of the F1 menu: the chest that runs away and the tank's hats. Numbers come from data/surprises.csv.
#include "GameData.h"
#include "Profile.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "Surprises.h"
#include "TankActor.h"
#include "TunePanel.h"

namespace SurprisesPage
{
	static ARoundGame* Game(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C ? C->GetRound() : nullptr;
	}
	static bool Shown(UWorld* W) { return ASurprises::Of(Game(W)) != nullptr; }

	static int32 Clip = 0, Hat = 0, Tank = 0;

	/** A number from data/surprises.csv. It counts right away, and its key is its name in the table. */
	static void Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, int32 Digits)
	{
		const FDataRow* R = FGameData::Get().Table("surprises").Find(Name);
		P.Number(Text, Unit, FName(*(TEXT("Surprise") + Name.ToString())), Step, Least, Most, Digits, [Name] { return double(ASurprises::Num(Name)); }, [Name](double V) { ASurprises::SetNum(Name, float(V)); }).Starts(R ? R->Num("Value") : Least);
	}
	static TArray<FString> HatNames(const TCHAR* First, const TCHAR* Second)
	{
		TArray<FString> Out;
		if (First) Out.Add(First);
		if (Second) Out.Add(Second);
		for (const FHatInfo& H : FTankHats::All()) Out.Add(H.DisplayName);
		return Out;
	}

	static FTunePageMaker Lines(TEXT("Surprises"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto G = [Me] { return Game(Me->World()); };
		const auto Do = [G](TFunction<void(ASurprises&, ARoundGame&)> What) { return TFunction<void()>([G, What] { ARoundGame* R = G(); if (ASurprises* S = ASurprises::Of(R)) What(*S, *R); }); };

		// ---- the chest that runs away
		P.Switch(TEXT("Runaway chest: in the game"), "RunawayOn", [] { return FRunawayChest::bOn; }, [](bool b) { FRunawayChest::bOn = b; }).Starts(1);
		P.Action(TEXT("Runaway chest: put one 30 m ahead"), Do([](ASurprises& S, ARoundGame& R) { S.Chest.PutAhead(R); }), [G] { ARoundGame* R = G(); const ASurprises* S = ASurprises::Of(R); return S ? S->Chest.Told(*R) : FString(); });
		P.Action(TEXT("Runaway chest: run, right now"), Do([](ASurprises& S, ARoundGame& R) { S.Chest.WakeNow(R); }));
		P.Action(TEXT("Runaway chest: caught, right now"), Do([](ASurprises& S, ARoundGame& R) { S.Chest.CatchNow(R); }));
		P.Action(TEXT("Runaway chest: got away, right now"), Do([](ASurprises& S, ARoundGame& R) { S.Chest.DigNow(R); }));
		P.Choice(TEXT("Runaway chest: show this in front of the car (Enter)"), NAME_None, [] { return FRunawayChest::ClipNames(); }, [] { return Clip; }, [](int32 i) { Clip = i; })
			.OnEnter(Do([](ASurprises& S, ARoundGame& R) { S.Chest.ShowClip(R, Clip); }));
		P.Action(TEXT("Runaway chest: take it away"), Do([](ASurprises& S, ARoundGame& R) { S.Chest.TakeAway(R); }));
		P.Switch(TEXT("Runaway chest: an arrow points to it while it runs"), "RunawayArrow", [] { return FRunawayChest::bArrow; }, [](bool b) { FRunawayChest::bArrow = b; }).Starts(0);
		Line(P, TEXT("Runaway chest: first wave, from the next round on"), TEXT(""), "RunawayFirstWave", 1, 1, 15, 0);
		Line(P, TEXT("Runaway chest: comes in one of so many waves, from the next round on"), TEXT(""), "RunawayWaves", 1, 1, 10, 0);
		Line(P, TEXT("Runaway chest: notices you from"), TEXT("m"), "RunawayNoticeMetres", 1, 6, 60, 0);
		Line(P, TEXT("Runaway chest: sees a fast car this long before"), TEXT("s"), "RunawayLeadSeconds", 0.1, 0, 4, 1);
		Line(P, TEXT("Runaway chest: speed"), TEXT("m/s"), "RunawaySpeed", 0.5, 3, 30, 1);
		Line(P, TEXT("Runaway chest: turns"), TEXT("degrees/s"), "RunawayTurn", 20, 40, 720, 0);
		Line(P, TEXT("Runaway chest: looks around every"), TEXT("s"), "RunawayThinkSeconds", 0.05, 0.05, 2, 2);
		Line(P, TEXT("Runaway chest: slower by this much when it's tired"), TEXT("s"), "RunawayTiredSeconds", 0.05, 0, 3, 2);
		Line(P, TEXT("Runaway chest: stays away from the tank"), TEXT("m"), "RunawayTankMetres", 5, 0, 120, 0);
		Line(P, TEXT("Runaway chest: seconds to catch it"), TEXT("s"), "RunawaySeconds", 1, 3, 90, 0);
		Line(P, TEXT("Runaway chest: picks when you caught it"), TEXT(""), "RunawayPicks", 1, 1, 5, 0);
		Line(P, TEXT("Runaway chest: XP when it got away"), TEXT("XP"), "RunawayXp", 5, 0, 200, 0);

		// ---- the tank's hats
		P.Switch(TEXT("Tank hats: in the game"), "HatsOn", [] { return FTankHats::bShow; }, [](bool b) { FTankHats::bShow = b; }).Starts(1);
		P.Choice(TEXT("Tank hats: try one on"), NAME_None, [] { return HatNames(TEXT("The one from the garage"), TEXT("None")); }, [] { return FTankHats::TryOn; }, [G](int32 i) { FTankHats::TryOn = i; if (ARoundGame* R = G()) if (ASurprises* S = ASurprises::Of(R)) S->Hats.Prepare(*R); });
		P.Action(TEXT("Tank hats: bounce"), Do([](ASurprises& S, ARoundGame&) { S.Hats.Bounce(); }));
		P.Choice(TEXT("Tank hats: how bad the tank looks (Enter)"), NAME_None, [] { return TArray<FString>{ TEXT("Healthy"), TEXT("Worried"), TEXT("Crying"), TEXT("Burst") }; }, [] { return Tank; }, [](int32 i) { Tank = i; })
			.OnEnter([G] { if (const ARoundGame* R = G(); R && R->Tank()) R->Tank()->SetLook(Tank); });
		Line(P, TEXT("Tank hats: slips over the eye in"), TEXT("s"), "HatSlipSeconds", 0.1, 0.1, 4, 1);
		Line(P, TEXT("Tank hats: falls off in"), TEXT("s"), "HatFallSeconds", 0.1, 0.1, 4, 1);
		Line(P, TEXT("Tank hats: rest between two bounces"), TEXT("s"), "HatBounceRest", 0.1, 0, 5, 1);
		P.Choice(TEXT("Tank hats: have this one, or give it back (Enter)"), NAME_None, [] { return HatNames(nullptr, nullptr); }, [] { return Hat; }, [](int32 i) { Hat = i; })
			.OnEnter([Me]
			{
				if (!FTankHats::All().IsValidIndex(Hat)) return;
				// This changes what belongs to the player, so the old file is kept once.
				const FHatInfo& H = FTankHats::All()[Hat];
				const bool bHas = FTankHats::Owns(H.Name);
				FTankHats::KeepCopy();
				FTankHats::SetOwned(H.Name, !bHas);
				if (!bHas) FTankHats::Wear(H.Name);
				if (ARoundGame* R = Game(Me->World())) if (ASurprises* S = ASurprises::Of(R)) S->Hats.Prepare(*R);
				Me->Say(H.DisplayName + (bHas ? TEXT(": given back") : TEXT(": yours, and on the tank")));
			});
		P.Action(TEXT("Tank hats: how far you are with that one"), [Me] { if (FTankHats::All().IsValidIndex(Hat)) Me->Say(FTankHats::All()[Hat].What, 4.f); },
			[G] { ARoundGame* R = G(); const ASurprises* S = ASurprises::Of(R); return S && FTankHats::All().IsValidIndex(Hat) ? S->Hats.Told(*R, FTankHats::All()[Hat]) : FString(); });
		P.Action(TEXT("Tank hats: retry saving the collection"), [Me]
		{
			FTankHats::RetrySave();
			Me->Say(FTankHats::Unsaved() ? TEXT("Could not save hats yet") : TEXT("Hat collection saved"));
		}, [] { return FTankHats::Unsaved() ? FString(TEXT("Waiting for disk")) : FString::Printf(TEXT("%d of %d saved"), FTankHats::Owned(), FTankHats::All().Num()); });
		P.Switch(TEXT("Tank hats: rounds without the menu can win them too"), "HatsAlways", [] { return FTankHats::bAlways; }, [](bool b) { FTankHats::bAlways = b; }).Starts(0);
	}, Shown);
}
