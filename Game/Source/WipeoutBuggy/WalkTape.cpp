#include "WalkTape.h"
#include "BuggyPawn.h"
#include "Containers/Ticker.h"
#include "Crowd.h"
#include "HAL/FileManager.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "RoundController.h"
#include "RoundGame.h"

namespace
{
	constexpr float EverySeconds = 0.5f, KneeCm = 110.f;

	/** One surfer at one moment. Tools/walk_report.py reads exactly these 20 bytes. */
	struct FTapeRow
	{
		int32 Id;
		uint8 Kind, Mood, Road, Bits; // 1 plans to leave the road, 2 on the way to a gate, 4 stuck and escaping, 8 in the air or under ground, 16 through a wall since the last row, 32 held up by a tower or a weapon
		int16 X, Y, Z, Floor; // in the map's own axes: X and Y in 2 cm, Z of the feet and the ground right below in cm
		uint16 Left, Second; // metres to the tank times 10, and seconds of the round
	};
	static_assert(sizeof(FTapeRow) == 20);

	struct FWalkTaper
	{
		TWeakObjectPtr<UWorld> World;
		TUniquePtr<FArchive> Out;
		FString File;
		TArray<FName> Kinds;
		TMap<int32, FVector> Before;
		TMap<int32, double> AtTank, Born;
		TMap<FString, int32> Walls;
		double Next = 0.0;
		bool bArrive = false, bHold = false;
		float Share = -1.f;

		static int16 Small(double V) { return (int16)FMath::Clamp(FMath::RoundToInt(V), -32767, 32767); }

		void Names() const
		{
			FString Text = TEXT("kinds");
			for (const FName& K : Kinds) Text += TEXT(",") + K.ToString();
			for (const TPair<FString, int32>& W : Walls) Text += FString::Printf(TEXT("\nwall,%s,%d"), *W.Key, W.Value);
			FFileHelper::SaveStringToFile(Text, *(File + TEXT(".txt")));
		}

		bool Step(float)
		{
			UWorld* W = World.Get();
			const ARoundController* Player = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
			ARoundGame* Round = Player ? Player->GetRound() : nullptr;
			if (!W) { Names(); return false; }
			if (!Round || !Round->Crowd() || W->IsPaused()) return true;
			if (Share >= 0.f) ACrowd::FreeShare = Share;
			ACrowd& Crowd = *Round->Crowd();
			const double Now = Crowd.Clock();
			if (bArrive || bHold) { Round->bEndlessHealth = true; Round->HealCar(100000.f); }
			if (Now < Next) return true;
			Next = Now + EverySeconds;
			TMap<int32, FVector> Here;
			for (FSurfer& S : Crowd.Surfers)
			{
				if (S.bDead) continue;
				const bool bAir = Crowd.InAir(S) || S.bUnder || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held || S.Mood == ESurferMood::Ride;
				const FVector Feet = S.Pos - FVector(0., 0., S.Lift);
				int32 Kind = Kinds.Find(S.Info->Name);
				if (Kind == INDEX_NONE) { Kind = Kinds.Add(S.Info->Name); Names(); }
				FCollisionQueryParams Q(SCENE_QUERY_STAT(WalkTape), true);
				FHitResult Hit;
				const bool bGround = W->LineTraceSingleByObjectType(Hit, Feet + FVector(0., 0., 150.), Feet - FVector(0., 0., 3000.), FCollisionObjectQueryParams(ECC_WorldStatic), Q);
				const double Floor = bGround ? Hit.ImpactPoint.Z : -32000.;
				bool bWall = false;
				if (!bAir)
				{
					// Knee-high from where they were to where they are. Slopes don't count, only what stands upright.
					const FVector* Was = Before.Find(S.Id);
					if (Was && FVector::Dist2D(*Was, Feet) < 700. && W->LineTraceSingleByObjectType(Hit, *Was + FVector(0., 0., KneeCm), Feet + FVector(0., 0., KneeCm), FCollisionObjectQueryParams(ECC_WorldStatic), Q) && FMath::Abs(Hit.ImpactNormal.Z) < 0.5)
					{
						bWall = true;
						Walls.FindOrAdd(FString::Printf(TEXT("%s,%s,%.0f,%.0f"), *GetNameSafe(Hit.GetActor()), *GetNameSafe(Hit.GetComponent()), FMath::GridSnap(Hit.ImpactPoint.X / 100., 4.), FMath::GridSnap(-Hit.ImpactPoint.Y / 100., 4.)))++;
					}
					Here.Add(S.Id, Feet);
				}
				const bool bBusy = Now < S.StopUntil || Now < S.SlowUntil || Now < S.HeldUntil || Now < S.StaggerUntil || S.Lure != 0;
				FTapeRow Row{ S.Id, (uint8)Kind, (uint8)S.Mood, (uint8)S.Road, (uint8)((S.bFree ? 1 : 0) | (S.Gate >= 0 ? 2 : 0) | (Now < S.EscapeUntil ? 4 : 0) | (bAir ? 8 : 0) | (bWall ? 16 : 0) | (bBusy ? 32 : 0)),
					Small(S.Pos.X / 2.), Small(-S.Pos.Y / 2.), Small(Feet.Z), Small(Floor), (uint16)FMath::Clamp(S.Left * 10.f, 0.f, 65535.f), (uint16)FMath::Min(Now, 65535.) };
				Out->Serialize(&Row, sizeof(Row));
				if (!bArrive) continue;
				const double Since = Born.FindOrAdd(S.Id, Now);
				if (S.Mood == ESurferMood::HitTank) { if (Now - AtTank.FindOrAdd(S.Id, Now) > 3.) { if (S.Info->Name == "Twins") Crowd.Hurt(S, 1e9f, { INDEX_NONE, "Other" }); else Crowd.Leave(S, 0.1f); } }
				else if ((S.Info->bHuntsCar && Now - Since > 60.) || Now - Since > 400.) Crowd.Leave(S, 0.1f);
			}
			// The car, as somebody with the number -1. Whoever has reached one that stands still stays there on purpose.
			if (const ABuggyPawn* Car = Round->Car())
			{
				const FVector At = Car->GetActorLocation();
				FTapeRow Row{ -1, 255, 255, 0, 0, Small(At.X / 2.), Small(-At.Y / 2.), Small(At.Z), Small(At.Z), 0, (uint16)FMath::Min(Now, 65535.) };
				Out->Serialize(&Row, sizeof(Row));
			}
			Before = MoveTemp(Here);
			Out->Flush();
			return true;
		}
	};
}

void FWalkTape::Start(UWorld* World)
{
	TSharedPtr<FWalkTaper> T = MakeShared<FWalkTaper>();
	if (!World || !FParse::Value(FCommandLine::Get(), TEXT("WalkTape="), T->File)) return;
	T->World = World;
	T->bArrive = FParse::Param(FCommandLine::Get(), TEXT("WalkArrive"));
	T->bHold = FParse::Param(FCommandLine::Get(), TEXT("WalkHold"));
	if (float P = 0.f; FParse::Value(FCommandLine::Get(), TEXT("WalkShare="), P)) T->Share = P / 100.f;
	T->Out.Reset(IFileManager::Get().CreateFileWriter(*T->File));
	if (!T->Out) { UE_LOG(LogTemp, Warning, TEXT("WalkTape: can't write %s"), *T->File); return; }
	FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([T](float Dt) { return T->Step(Dt); }));
}
