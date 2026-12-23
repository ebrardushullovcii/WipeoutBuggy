// The picture strips' pages of the F1 menu: little balls against strips, how big and how many, and a button for each strip.
#include "BuggyPawn.h"
#include "EngineUtils.h"
#include "FxField.h"
#include "FxStrips.h"
#include "GameData.h"
#include "Misc/FileHelper.h"
#include "StripFx.h"
#include "TunePanel.h"

namespace StripsPage
{
	static int32 Paint = 0; // 0 is each strip's own color
	static float FlashLeft = 0.f;

	/** The names in one of the two tables. The menu is built before there is a map, so it can't ask the strips themselves. */
	static TArray<FName> Names(const TCHAR* Table)
	{
		TArray<FString> Lines;
		TArray<FName> Out;
		FFileHelper::LoadFileToStringArray(Lines, *(FGameData::Folder() / Table));
		for (int32 i = 1; i < Lines.Num(); ++i) { FString Name; if (Lines[i].Split(TEXT(","), &Name, nullptr)) Out.Add(FName(*Name)); }
		return Out;
	}
	static const TArray<FName>& Paints() { static const TArray<FName> List = Names(TEXT("strip_paints.csv")); return List; }
	static FName Picked() { return Paints().IsValidIndex(Paint - 1) ? Paints()[Paint - 1] : FName(); }

	/** A spot on the ground, so many metres ahead of the car and to its right. */
	static FVector Spot(const ABuggyPawn* Car, float Ahead, float Aside)
	{
		const FVector Way = Car->GetActorForwardVector().GetSafeNormal2D(), P = Car->GetActorLocation() + Way * (Ahead * 100.f) + FVector(-Way.Y, Way.X, 0.0) * (Aside * 100.f);
		FHitResult Hit;
		FCollisionQueryParams Q(SCENE_QUERY_STAT(StripSpot), true, Car);
		return Car->GetWorld()->LineTraceSingleByObjectType(Hit, P + FVector(0, 0, 900), P - FVector(0, 0, 3000), FCollisionObjectQueryParams(ECC_WorldStatic), Q) ? Hit.ImpactPoint : P;
	}

	static void Show(const ABuggyPawn* Car, FName Name)
	{
		const AFxStrips* Strips = Car ? AFxStrips::Get(Car) : nullptr;
		const FStripSheet* S = Strips ? Strips->Sheets().FindByPredicate([Name](const FStripSheet& X) { return X.Name == Name; }) : nullptr;
		if (!S) return;
		// Each press shows the next look.
		static TMap<FName, int32> Turns;
		const int32 Turn = Turns.FindOrAdd(Name)++;
		const FVector Way = Car->GetActorForwardVector().GetSafeNormal2D(), Right(-Way.Y, Way.X, 0.0);
		FStrip P(Name, Spot(Car, FMath::Max(12.f, S->Cell.Y * 0.012f), 0.f), 1.f, Picked());
		P.Picture(Turn % S->Looks).Lasting(5.f).Moving(Car->GetState().Velocity); // it stays ahead of a moving car
		if (S->Facing == EStripFacing::Camera) P.At.Z += FMath::Max(S->Cell.Y * 0.5f, 120.f);
		if (S->Facing == EStripFacing::Along && !S->IsTall()) { P.At += FVector(0, 0, 150) - Right * S->Cell.X * 0.5f; P.Way = Right; }
		P.bAnySize = true;
		AFxStrips::Play(Car, P);
	}

	static AFxField* Balls(const UWorld* W) { for (TActorIterator<AFxField> It(W); It; ++It) return *It; return nullptr; }

	static FTunePageMaker Page(TEXT("Strips"), 36, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		const auto Strips = [Me] { const ABuggyPawn* Car = Me->Buggy(); return Car ? AFxStrips::Get(Car) : nullptr; };
		P.Choice(TEXT("Splashes, sand and mud are made of"), "StripShown", [] { return TArray<FString>{ TEXT("Little balls, as before"), TEXT("Picture strips"), TEXT("Both at once") }; }, [] { return AFxStrips::Shown; }, [](int32 I) { AFxStrips::Shown = I; }).Starts(1).EveryCar();
		P.Number(TEXT("Size"), TEXT("%"), "StripSize", 10, 20, 300, 0, [] { return AFxStrips::SizeOfAll * 100.0; }, [](double V) { AFxStrips::SizeOfAll = V / 100.0; }).Starts(100).EveryCar();
		P.Number(TEXT("Speed"), TEXT("%"), "StripSpeed", 10, 10, 200, 0, [] { return AFxStrips::SpeedOfAll * 100.0; }, [](double V) { AFxStrips::SpeedOfAll = V / 100.0; }).Starts(100).EveryCar();
		P.Number(TEXT("Glow of lightning, fire and sparks"), TEXT("%"), "StripGlow", 10, 0, 400, 0, [] { return AFxStrips::GlowOfAll * 100.0; }, [](double V) { AFxStrips::GlowOfAll = V / 100.0; }).Starts(100).EveryCar();
		P.Number(TEXT("How many at once"), TEXT(""), "StripMost", 20, 0, 600, 0, [] { return AFxStrips::Most; }, [](double V) { AFxStrips::Most = FMath::RoundToInt(V); }).Starts(160).EveryCar();
		P.Number(TEXT("How tall they may get on the road ahead"), TEXT("% of the screen"), "StripRoom", 5, 10, 100, 0, [] { return AFxStrips::Room * 100.0; }, [](double V) { AFxStrips::Room = V / 100.0; }).Starts(40).EveryCar();
		P.Number(TEXT("How much of the screen all of them may cover"), TEXT("%"), "StripCover", 25, 25, 800, 0, [] { return AFxStrips::MostCover * 100.0; }, [](double V) { AFxStrips::MostCover = V / 100.0; }).Starts(150).EveryCar();
		P.Action(TEXT("One splash: balls on the left, a strip on the right"), [Me]
		{
			const ABuggyPawn* Car = Me->Buggy();
			AFxField* Fx = Car ? Balls(Car->GetWorld()) : nullptr;
			if (!Fx) { Me->Say(TEXT("The balls need a round. Start one first")); return; }
			const int32 Was = AFxStrips::Shown;
			AFxStrips::Shown = 0; Fx->Splash(Spot(Car, 14.f, -3.f) + FVector(0, 0, 45), 1.2f);
			AFxStrips::Shown = 1; Fx->Splash(Spot(Car, 14.f, 3.f) + FVector(0, 0, 45), 1.2f);
			AFxStrips::Shown = Was;
		});
		P.Action(TEXT("50 splashes around the car, for 5 seconds"), [] { FlashLeft = 5.f; }, [Strips]
		{
			const AFxStrips* S = Strips();
			return S ? FString::Printf(TEXT("%d play, %.0f%% of the screen, %.2f ms"), S->LastDrawn(), S->Cover() * 100.f, S->Cost()) : FString();
		});
		P.Action(TEXT("A lightning strike"), [Me] { if (const ABuggyPawn* C = Me->Buggy()) StripFx::Strike(C, Spot(C, 28.f, 3.f), 2.f, Paint ? Picked() : FName("Storm")); });
		P.Action(TEXT("An explosion"), [Me] { if (const ABuggyPawn* C = Me->Buggy()) StripFx::Explode(C, Spot(C, 22.f, 3.f)); });
		P.Action(TEXT("A fire, for 5 seconds"), [Me] { if (const ABuggyPawn* C = Me->Buggy()) StripFx::Burn(C, Spot(C, 14.f, 3.f), 1.f, 5.f, Paint ? Picked() : FName("Fire")); });
		P.Action(TEXT("The car hits water"), [Me] { if (const ABuggyPawn* C = Me->Buggy()) StripFx::CarHitsWater(C, Spot(C, 0.f, 0.f), C->GetState().Velocity, 1.f); });

		Panel.EveryFrame([Me](float Dt)
		{
			const ABuggyPawn* Car = FlashLeft > 0.f ? Me->Buggy() : nullptr;
			if (!Car) return;
			FlashLeft -= Dt;
			// Each one lasts 0.8 seconds, so this many keep 50 of them going.
			static float Debt = 0.f;
			for (Debt = FMath::Min(Debt + Dt * 62.5f, 10.f); Debt >= 1.f; Debt -= 1.f)
			{
				const float A = FMath::FRand() * 2.f * PI, R = FMath::FRandRange(8.f, 30.f);
				AFxStrips::Play(Car, FStrip("Water_Splash", Spot(Car, FMath::Cos(A) * R, FMath::Sin(A) * R), 1.f, Picked()));
			}
		});
	}, [](UWorld* W) { return W && TActorIterator<ABuggyPawn>(W); });

	static FTunePageMaker Buttons(TEXT("Every strip"), 37, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Choice(TEXT("Color for all of these"), NAME_None, [] { TArray<FString> L{ TEXT("Their own") }; for (const FName& N : Paints()) L.Add(FName::NameToDisplayString(N.ToString(), false)); return L; }, [] { return Paint; }, [](int32 I) { Paint = I; }).Starts(0);
		// Enter plays it in front of the car. Again for its next look.
		for (const FName& Name : Names(TEXT("strips.csv")))
			P.Action(*Name.ToString().Replace(TEXT("_"), TEXT(" ")), [Me, Name] { Show(Me->Buggy(), Name); }, [Me, Name]
			{
				const ABuggyPawn* Car = Me->Buggy();
				const AFxStrips* S = Car ? AFxStrips::Get(Car) : nullptr;
				const FStripSheet* X = S ? S->Sheets().FindByPredicate([Name](const FStripSheet& K) { return K.Name == Name; }) : nullptr;
				return !X ? FString() : !S->HasArt() ? FString(TEXT("not imported yet")) : FString::Printf(TEXT("%.1f x %.1f m, %d looks"), X->Cell.X * 0.01f, X->Cell.Y * 0.01f, X->Looks);
			});
	}, [](UWorld* W) { return W && TActorIterator<ABuggyPawn>(W); });
}
