// The pages of the F1 menu that belong to the car and the island. See TuneMenu.h for how to add more.
#include "GameSettings.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "CarModels.h"
#include "GameData.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/TargetPoint.h"
#include "EngineSound.h"
#include "EngineUtils.h"
#include "Kismet/GameplayStatics.h"
#include "MapActors.h"
#include "MenuScreens.h"
#include "RoundController.h"
#include "Styling/CoreStyle.h"
#include "TunePanel.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Text/STextBlock.h"

namespace TunePages
{
	double Percent(double V) { return V * 100.0; }
	double Share(double V) { return V / 100.0; }
	double Kmh(double V) { return V * 3.6; }
	double Mps(double V) { return V / 3.6; }

	static FTunePageMaker Driving(TEXT("Driving"), 10, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Choice(TEXT("Car"), NAME_None, [] { TArray<FString> L; for (const FName C : FCarModel::Ready()) L.Add(FGameData::Get().Table("cars").Get(C).Text("DisplayName")); return L; },
			[Me] { return FMath::Max(FCarModel::Ready().Find(Me->Vehicle()), 0); },
			[Me](int32 I) { const TArray<FName> L = FCarModel::Ready(); ABuggyPawn* B = Me->Buggy(); if (B && L.IsValidIndex(I)) B->DriveThis(L[I]); });
		P.Choice(TEXT("Its upgrades"), NAME_None, [Me] { const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr; return TArray<FString>{ TEXT("New, no upgrades"), C && C->Menu() ? TEXT("From the garage") : TEXT("Today's"), TEXT("Fully upgraded") }; }, [Me] { return Me->PickedCar(); }, [Me](int32 I) { Me->PickCar(I); });
		P.Choice(TEXT("Setup (F2)"), NAME_None, [] { return TArray<FString>{ TEXT("1"), TEXT("2"), TEXT("3") }; }, [Me] { return Me->PickedSetup(); }, [Me](int32 I) { Me->PickSetup(I); });
		P.Tuning(TEXT("Top speed"), TEXT("km/h"), "TopSpeed", 2, 30, 140, 0, Kmh, Mps);
		P.Tuning(TEXT("Top speed with boost"), TEXT("km/h"), "BoostTopSpeed", 1, 40, 160, 0, Kmh, Mps);
		P.Tuning(TEXT("Acceleration"), TEXT("m/s²"), "EngineAccel", 1, 3, 40, 0);
		P.Tuning(TEXT("Grip in corners"), TEXT("%"), "SideGrip", 5, 20, 200, 0, [](double V) { return V / 29.0 * 100.0; }, [](double V) { return V / 100.0 * 29.0; });
		P.Tuning(TEXT("How quickly the steering reacts"), TEXT("%"), "SteerResponse", 10, 20, 300, 0, [](double V) { return V / 13.0 * 100.0; }, [](double V) { return V / 100.0 * 13.0; });
		P.Tuning(TEXT("Steering in the air"), TEXT("%"), "AirSteer", 10, 0, 400, 0, Percent, Share);
		P.Tuning(TEXT("Sand and mud slow you down"), TEXT("%"), "SoftGround", 10, 0, 250, 0, Percent, Share);
		P.Tuning(TEXT("Space as a brake"), TEXT("%"), "SpaceBrake", 10, 0, 300, 0, Percent, Share);
		P.Tuning(TEXT("Switching drift sides"), TEXT("s"), "DriftSwitchSeconds", 0.1, 0.2, 5, 1);
		P.Tuning(TEXT("Drift angle"), TEXT("°"), "DriftAngle", 2, 14, 70, 0);
		P.Tuning(TEXT("A drift slows you down to"), TEXT("km/h"), "DriftHoldSpeed", 2, 20, 76, 0, Kmh, Mps);
		P.Tuning(TEXT("Drifting for a full boost bar"), TEXT("s"), "DriftBoostPerSecond", 0.5, 2, 40, 1, [](double V) { return 1.0 / FMath::Max(V, 0.001); }, [](double V) { return 1.0 / FMath::Max(V, 0.001); });
		P.Tuning(TEXT("Jumps, floaty to heavy"), TEXT("%"), "Gravity", 5, 30, 250, 0, [](double V) { return V / 9.81 * 100.0; }, [](double V) { return V / 100.0 * 9.81; });
		P.Tuning(TEXT("Speed of flips"), TEXT("turns/s"), "FlipRate", 0.05, 0.2, 2, 2, [](double V) { return V / (2.0 * PI); }, [](double V) { return V * 2.0 * PI; });
		P.Tuning(TEXT("Shortest jump that flips"), TEXT("s"), "FlipMinAir", 0.05, 0.7, 4, 2);
		P.Tuning(TEXT("Springs, soft to stiff"), TEXT("%"), "SpringHz", 5, 50, 220, 0, [](double V) { return V / 1.65 * 100.0; }, [](double V) { return V / 100.0 * 1.65; });
		P.Tuning(TEXT("Bouncing after a landing"), TEXT("%"), "Bounciness", 10, 20, 500, 0, Percent, Share);
		P.Tuning(TEXT("Tips over sideways, 0 never to 10 easily"), TEXT(""), "TipEase", 0.5, 0, 10, 1);
	});

	static FTunePageMaker View(TEXT("Camera"), 20, [](FTunePage& P, UTunePanel&)
	{
		P.Tuning(TEXT("Distance"), TEXT("m"), "CamDistance", 0.2, 3, 16, 1).EveryCar();
		P.Tuning(TEXT("Height"), TEXT("m"), "CamHeight", 0.2, 0.6, 12, 1).EveryCar();
		P.Tuning(TEXT("How quickly it follows"), TEXT("%"), "CamTurn", 10, 20, 400, 0, [](double V) { return V / 4.2 * 100.0; }, [](double V) { return V / 100.0 * 4.2; }).EveryCar();
		P.Tuning(TEXT("Width of the view"), TEXT("°"), "CamFov", 2, 50, 120, 0).EveryCar();
		P.Tuning(TEXT("Gets wider at speed"), TEXT("%"), "CamWiden", 10, 0, 250, 0, Percent, Share).EveryCar();
		P.Tuning(TEXT("Shake"), TEXT("%"), "CamShake", 10, 0, 400, 0, Percent, Share).EveryCar();
		P.Tuning(TEXT("Houses in the way stay visible"), TEXT("%"), "CamWallSeen", 10, 0, 100, 0, Percent, Share).EveryCar();
		P.Tuning(TEXT("Houses push the camera in to"), TEXT("%"), "CamNearest", 5, 20, 100, 0, Percent, Share).EveryCar();
	});

	/** Everything the playground page remembers. */
	struct FPlay
	{
		float Slow = 1.f;
		bool bBoost = false, bMeter = false;
		double Longest = 0, Highest = 0;
		int32 Place = 0;
		TArray<FString> Names;
		TArray<FTransform> Places;
		// the jump that is going on, or the last one
		bool bAir = false, bRecord = false;
		FVector From = FVector::ZeroVector;
		double Length = 0, Air = 0;
		TSharedPtr<SWidget> Widget;
	};
	static FPlay Play;

	/** Places come from the map's own markers, so a new map brings its own. */
	static void FindPlaces(UWorld* W)
	{
		if (Play.Names.Num() || !W) return;
		TMap<FString, FTransform> Found;
		for (TActorIterator<ATargetPoint> It(W); It; ++It)
		{
			if (It->Tags.Num() < 2) continue;
			const FString Kind = It->Tags[0].ToString(), Full = It->Tags[1].ToString();
			FString Label;
			if (Full == TEXT("PlayerStart")) Label = TEXT("0Start");
			else if (Full == TEXT("Garage_Entry")) Label = TEXT("1Garage");
			else if (Kind == TEXT("Spawn")) Label = TEXT("3Ship ") + Full.RightChop(6).TrimStartAndEnd().Replace(TEXT("0"), TEXT(""));
			else if (Kind == TEXT("Launch"))
			{
				// PearlKey becomes "Jump to Pearl Key"
				Label = TEXT("4Jump to");
				for (const TCHAR C : Full.RightChop(7)) { if (FChar::IsUpper(C)) Label += TEXT(' '); Label += C; }
			}
			else if (Kind == TEXT("Loot")) Label = TEXT("5Loot spot ") + Full.RightChop(5);
			if (!Label.IsEmpty()) Found.Add(Label, It->GetActorTransform());
		}
		for (TActorIterator<AGeyser> It(W); It; ++It) { Found.Add(TEXT("2Gorge"), FTransform(It->Launch.GetSafeNormal2D().Rotation(), It->GetActorLocation() - It->Launch.GetSafeNormal2D() * 900.)); break; }
		Found.KeySort([](const FString& A, const FString& B) { return A < B; });
		for (const auto& F : Found) { Play.Names.Add(F.Key.RightChop(1)); Play.Places.Add(F.Value); }
	}

	static void Meter(UTunePanel& Panel)
	{
		UGameInstance* G = Panel.GetGameInstance();
		UGameViewportClient* V = G ? G->GetGameViewportClient() : nullptr;
		if (!V || Play.bMeter == Play.Widget.IsValid()) return;
		if (!Play.bMeter) { V->RemoveViewportWidgetContent(Play.Widget.ToSharedRef()); Play.Widget.Reset(); return; }
		Play.Widget = SNew(SBox).HAlign(HAlign_Center).VAlign(VAlign_Bottom).Padding(FMargin(0, 0, 0, 46)).Visibility(EVisibility::HitTestInvisible)
		[
			SNew(SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush")).BorderBackgroundColor(FLinearColor(0.012f, 0.03f, 0.055f, 0.8f)).Padding(FMargin(24, 10))
			[
				SNew(STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Bold", 18)).ColorAndOpacity_Lambda([] { return FSlateColor(Play.bRecord ? FLinearColor(1.f, 0.72f, 0.1f) : FLinearColor::White); })
				.Text_Lambda([] { return FText::FromString(FString::Printf(TEXT("%s%.1f m   %.1f s          Records: %.1f m, %.1f s"), Play.bRecord ? TEXT("RECORD!  ") : TEXT(""), Play.Length, Play.Air, Play.Longest, Play.Highest)); })
			]
		];
		V->AddViewportWidgetContent(Play.Widget.ToSharedRef(), 20);
	}

	/** Both speeds count: this one, and the player's own from the settings. */
	static void Pace(UWorld* W)
	{
		UTunePanel::TimeScale = Play.Slow;
		if (W) UGameplayStatics::SetGlobalTimeDilation(W, Play.Slow * FGameSettings::Live.Speed);
	}

	static FTunePageMaker Playground(TEXT("Playground"), 30, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Choice(TEXT("Jump to a place (Enter)"), NAME_None, [Me] { FindPlaces(Me->World()); return Play.Names; }, [] { return Play.Place; }, [](int32 I) { Play.Place = I; })
			.OnEnter([Me] { FindPlaces(Me->World()); if (ABuggyPawn* B = Me->Buggy()) if (Play.Places.IsValidIndex(Play.Place)) { const FTransform& T = Play.Places[Play.Place]; B->PlaceAt(T.GetLocation(), T.GetRotation().GetForwardVector()); Me->Say(Play.Names[Play.Place]); } });
		P.Number(TEXT("Speed of time"), TEXT("%"), "TimeSpeed", 10, 10, 200, 0, [] { return Play.Slow * 100.0; }, [Me](double V) { Play.Slow = V / 100.0; Pace(Me->World()); }).Starts(100)
			.OnEnter([Me] { Play.Slow = Play.Slow < 1.f ? 1.f : 0.3f; Pace(Me->World()); });
		P.Switch(TEXT("Endless boost"), "EndlessBoost", [] { return Play.bBoost; }, [](bool b) { Play.bBoost = b; });
		P.Switch(TEXT("Jump meter"), "JumpMeter", [] { return Play.bMeter; }, [](bool b) { Play.bMeter = b; });
		P.Number(TEXT("Record: length"), TEXT("m"), "RecordLength", 1, 0, 0, 1, [] { return Play.Longest; }, [](double V) { Play.Longest = V; }).Starts(0).Kept().Change = nullptr;
		P.Number(TEXT("Record: time in the air"), TEXT("s"), "RecordAir", 1, 0, 0, 1, [] { return Play.Highest; }, [](double V) { Play.Highest = V; }).Starts(0).Kept().Change = nullptr;

		Panel.EveryFrame([Me](float)
		{
			Meter(*Me);
			ABuggyPawn* B = Me->Buggy();
			if (!B) return;
			const FBuggyState& S = B->GetState();
			if (Play.bBoost) B->AddBoost(1.f);
			const bool bNow = S.GroundedWheels == 0;
			const FVector At = B->GetActorLocation();
			if (bNow && !Play.bAir) { Play.From = At; }
			if (bNow) { if (S.AirTime > 0.35f) { Play.Length = FVector::Dist2D(Play.From, At) / 100.0; Play.Air = S.AirTime; Play.bRecord = false; } }
			else if (Play.bAir && Play.Air > 0.35 && Play.bMeter && FVector::Dist2D(Play.From, At) / 100.0 < Play.Length + 5.0)
			{
				// Only while the meter is on, and only real jumps, not being put somewhere else.
				if (Play.Length > Play.Longest + 0.05 || Play.Air > Play.Highest + 0.05) { Play.Longest = FMath::Max(Play.Longest, Play.Length); Play.Highest = FMath::Max(Play.Highest, Play.Air); Play.bRecord = true; Me->Save(); }
			}
			Play.bAir = bNow;
		});
	});

	static FTunePageMaker SoundPage(TEXT("Sound"), 50, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		static double Engine = 100;
		P.Number(TEXT("Engine and tires"), TEXT("%"), "EngineVolume", 10, 0, 200, 0, [] { return Engine; }, [](double V) { Engine = V; }).Starts(100);
		Panel.EveryFrame([Me](float) { if (const ABuggyPawn* B = Me->Buggy()) if (UEngineSound* S = B->GetSound()) { const ARoundController* C = Cast<ARoundController>(B->GetController()); S->Volume = C && C->Menu() && C->Menu()->CoversWorld() ? 0.f : Engine / 100.0 * B->SoundScale * FGameSettings::Live.Effects; } });
	});
}
