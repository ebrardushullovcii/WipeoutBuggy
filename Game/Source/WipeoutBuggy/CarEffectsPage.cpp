// The page "Effect extras" of the F1 menu: everything about wet socks, grudge, show-off, snacks and cactus hug that isn't a level. Those are on the page "Effects".
#include "Arsenal.h"
#include "CarEffects.h"
#include "Crowd.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Misc/CoreDelegates.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "SignKit.h"
#include "TunePanel.h"
#include "WeaponTrick.h"
#include "Widgets/SLeafWidget.h"

namespace EffectExtras
{
	/** The lines for the numbers in CarEffects.cpp. */
	void Lines(FTunePage& P);

	static ARoundGame* Round(const UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		ARoundGame* R = C ? C->GetRound() : nullptr;
		return R && R->Arms() ? R : nullptr;
	}

	/** How much more the next hit does, above everybody the car has a grudge against. */
	class SGrudges : public SLeafWidget
	{
	public:
		SLATE_BEGIN_ARGS(SGrudges) {}
		SLATE_END_ARGS()
		void Construct(const FArguments&, UTunePanel* InPanel) { Panel = InPanel; SetVisibility(EVisibility::HitTestInvisible); }
		virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(100, 100); }
		virtual int32 OnPaint(const FPaintArgs&, const FGeometry& Geo, const FSlateRect&, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle&, bool) const override
		{
			const UWorld* W = Panel.IsValid() ? Panel->World() : nullptr;
			const ARoundGame* R = Round(W);
			const APlayerController* Eyes = W ? W->GetFirstPlayerController() : nullptr;
			if (!R || !Eyes) return Layer;
			const Sign::FPainter P(Out, Geo, Layer, false);
			R->Arms()->Extras().EachGrudge([&](const FSurfer& S, float More)
			{
				FVector2D At;
				const float Up = S.Info->bBoss ? 800.f : 230.f * S.Size;
				if (!Eyes->ProjectWorldLocationToScreen(S.Pos + FVector(0, 0, Up), At, false)) return;
				P.Text(FString::Printf(TEXT("+%d%%"), FMath::RoundToInt(More * 100.f)), FVector2f(At) / FMath::Max(Geo.Scale, 0.01f), Sign::EFont::Black, 26, Sign::Mustard, Sign::EAlign::Center, 4);
			});
			return P.Layer + 1;
		}

	private:
		TWeakObjectPtr<UTunePanel> Panel;
	};

	static TSharedPtr<SWidget> Numbers;
	static TWeakObjectPtr<UWorld> NumbersIn;

	static void ClearNumbers(UWorld* Closing)
	{
		if (Closing && NumbersIn.Get() != Closing) return;
		if (Numbers.IsValid())
		{
			if (UWorld* W = Closing ? Closing : NumbersIn.Get())
				if (UGameViewportClient* V = W->GetGameViewport()) V->RemoveViewportWidgetContent(Numbers.ToSharedRef());
			Numbers.Reset();
		}
		NumbersIn.Reset();
	}

	/** Puts the numbers on the screen or takes them away, whichever the switch says. A new map starts without them. */
	static void Watch(UTunePanel& Panel)
	{
		static const FDelegateHandle OnTearDown = FWorldDelegates::OnWorldBeginTearDown.AddLambda([](UWorld* W) { ClearNumbers(W); });
		static const FDelegateHandle OnExit = FCoreDelegates::OnPreExit.AddLambda([] { ClearNumbers(nullptr); });
		UGameInstance* G = Panel.GetGameInstance();
		UGameViewportClient* V = G ? G->GetGameViewportClient() : nullptr;
		const bool bThere = Numbers.IsValid() && NumbersIn.Get() == Panel.World();
		if (!V || bThere == FCarEffects::bNumbers) return;
		if (Numbers.IsValid()) { V->RemoveViewportWidgetContent(Numbers.ToSharedRef()); Numbers.Reset(); }
		if (!FCarEffects::bNumbers) return;
		Numbers = SNew(SGrudges, &Panel);
		NumbersIn = Panel.World();
		V->AddViewportWidgetContent(Numbers.ToSharedRef(), 9);
	}

	static FTunePageMaker Page(TEXT("Effect extras"), 42, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		Me->EveryFrame([Me](float) { Watch(*Me); });
		const auto G = [Me] { return Round(Me->World()); };
		P.Action(TEXT("Snacks: drop 5 hot dogs in front of the car"), [G] { if (ARoundGame* R = G()) R->Arms()->Extras().DropHotDogs(5); }, [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%d on the ground"), R ? R->Arms()->Extras().HotDogsLying() : 0); });
		P.Action(TEXT("Snacks: take a quarter of the car's health, to get hungry"), [G] { if (ARoundGame* R = G()) R->HurtCar(FMath::Min(R->CarMax() * 0.25f, R->CarHealth() - 1.f)); }, [G] { const ARoundGame* R = G(); return FString::Printf(TEXT("%.0f of %.0f"), R ? R->CarHealth() : 0.f, R ? R->CarMax() : 0.f); });
		P.Action(TEXT("Cactus hug: prick the nearest surfer"), [G] { if (ARoundGame* R = G()) R->Arms()->Extras().PrickSomebody(); });
		P.Action(TEXT("Show-off: as if you had landed a flip"), [G, Me] { if (ARoundGame* R = G()) { if (R->Arms()->Power().TrickReload <= 0) Me->Say(TEXT("Give the car Show-off first, on the page Effects")); R->Arms()->Extras().TrickDone(1); } });
		P.Switch(TEXT("Grudge: show the numbers above enemies"), "GrudgeNumbers", [] { return FCarEffects::bNumbers; }, [](bool b) { FCarEffects::bNumbers = b; }).Starts(0);
		P.Switch(TEXT("Aerial with a charm for each effect"), "EffectAerial", [] { return FCarEffects::bAerial; }, [](bool b) { FCarEffects::bAerial = b; }).Starts(1);
		P.Number(TEXT("Size of the aerial with its charms"), TEXT("x"), "AerialScale", 0.1, 0.5, 3, 1, [] { return FCarEffects::AerialScale; }, [](double V) { FCarEffects::AerialScale = float(V); }).Starts(1);
		P.Number(TEXT("Size of only the charms"), TEXT("x"), "CharmScale", 0.1, 0.5, 3, 1, [] { return FCarEffects::CharmScale; }, [](double V) { FCarEffects::CharmScale = float(V); }).Starts(1);
		P.Switch(TEXT("All charms take turns on the aerial"), NAME_None, [] { return FCarEffects::bAllCharms; }, [](bool b) { FCarEffects::bAllCharms = b; }).Starts(0);
		P.Number(TEXT("Enemies who show socks, notes and spines"), TEXT("closest"), "EffectSigns", 10, 0, 200, 0, [] { return FCarEffects::MostSigns; }, [](double V) { FCarEffects::MostSigns = FMath::RoundToInt(V); }).Starts(40);
		P.Switch(TEXT("Nine merges take a second effect as their key"), "SecondKeys", [] { return FRecipe::bSecondKeys; }, [](bool b) { FRecipe::bSecondKeys = b; }).Starts(1);
		Lines(P);
	}, FTricks::Shown);
}
