#include "CoreMinimal.h"
#include "SpeedSwitches.h"

// For measuring only, and not in the players' version: takes console commands while the iPhone app runs, so one start is enough to compare many settings.
// Put them into Saved/lab.txt, one per line. The game runs them within a quarter of a second, takes the file away and writes "PhoneLab: ..." into the log.
#if PLATFORM_IOS && !UE_BUILD_SHIPPING
#include "Components/StaticMeshComponent.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "GameFramework/WorldSettings.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundController.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"

namespace PhoneLab
{
	/** "Visit Harbour_gate 90 12": the camera looks at the first model of that name from 90 degrees and 12 m away. "Visit off" gives it back to the car. */
	static bool Visit(UWorld* World, const FString& What)
	{
		ARoundController* PC = World ? Cast<ARoundController>(World->GetFirstPlayerController()) : nullptr;
		TArray<FString> Parts; What.ParseIntoArrayWS(Parts);
		if (!PC || Parts.IsEmpty()) return false;
		if (Parts[0] == TEXT("off")) { PC->Watch.Reset(); return true; }
		const float Turn = Parts.Num() > 1 ? FCString::Atof(*Parts[1]) : 0.f, Away = (Parts.Num() > 2 ? FCString::Atof(*Parts[2]) : 12.f) * 100.f;
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			if (It->GetWorld() != World || !It->GetStaticMesh() || !It->GetStaticMesh()->GetName().Contains(Parts[0])) continue;
			const FVector To = It->Bounds.Origin, From = To + FRotator(0.f, It->GetComponentRotation().Yaw + Turn, 0.f).Vector() * Away + FVector(0., 0., Away * .15);
			PC->Watch = FTransform((To - From).Rotation(), From);
			UE_LOG(LogTemp, Display, TEXT("PhoneLab: found %s at %s, %.1f m big"), *It->GetStaticMesh()->GetName(), *(To / 100.).ToCompactString(), It->Bounds.SphereRadius / 50.);
			return true;
		}
		return false;
	}

	/** "Near 8": lists every model whose box comes within 8 m of the car, the flat ones too. */
	static bool Near(UWorld* World, double Metres)
	{
		const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		if (!PC || !PC->GetPawn()) return false;
		const FVector Car = PC->GetPawn()->GetActorLocation();
		UE_LOG(LogTemp, Display, TEXT("PhoneLab: the car is at %s"), *(Car / 100.).ToCompactString());
		for (TObjectIterator<UStaticMeshComponent> It; It; ++It)
		{
			if (It->GetWorld() != World || !It->GetStaticMesh() || !It->IsVisible() || It->GetOwner() == PC->GetPawn()) continue;
			const FBox Box = It->Bounds.GetBox();
			if (Box.ComputeSquaredDistanceToPoint(Car) > FMath::Square(Metres * 100.)) continue;
			UE_LOG(LogTemp, Display, TEXT("PhoneLab: near %s, size %s, of %s, %s"), *It->GetStaticMesh()->GetPathName(), *(Box.GetSize() / 100.).ToCompactString(), *GetNameSafe(It->GetOwner()), *GetNameSafe(It->GetMaterial(0)));
		}
		return true;
	}

	static bool Look(float)
	{
		const FString File = FPaths::ProjectSavedDir() / TEXT("lab.txt");
		TArray<FString> Lines;
		if (!GEngine || !IFileManager::Get().FileExists(*File) || !FFileHelper::LoadFileToStringArray(Lines, *File)) return true;
		IFileManager::Get().Delete(*File);
		UWorld* World = nullptr;
		for (const FWorldContext& C : GEngine->GetWorldContexts()) if (C.WorldType == EWorldType::Game && C.World()) World = C.World();
		for (const FString& Line : Lines)
		{
			FString Name;
			// "Picture Name": the whole picture with buttons, full size, as Saved/MenuTests/Name.png
			if (Line.TrimStartAndEnd().Split(TEXT("Picture "), nullptr, &Name) && !Name.IsEmpty())
			{
				FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / TEXT("MenuTests") / Name + TEXT(".png"), true, false);
				UE_LOG(LogTemp, Display, TEXT("PhoneLab: Picture %s: done"), *Name);
			}
			else if (Line.TrimStartAndEnd().Split(TEXT("Visit "), nullptr, &Name)) { UE_LOG(LogTemp, Display, TEXT("PhoneLab: Visit %s: %s"), *Name, Visit(World, Name) ? TEXT("done") : TEXT("UNKNOWN")); }
			// "Freeze 1" holds the moment, so the same picture can be taken with other settings. "Freeze 0" goes on.
			else if (Line.TrimStartAndEnd().Split(TEXT("Freeze "), nullptr, &Name))
			{
				AWorldSettings* Its = World ? World->GetWorldSettings() : nullptr;
				if (Its) { Its->MinGlobalTimeDilation = 1e-6f; Its->SetTimeDilation(FCString::Atoi(*Name) ? 1e-5f : 1.f); }
				UE_LOG(LogTemp, Display, TEXT("PhoneLab: Freeze %s: %s"), *Name, Its ? TEXT("done") : TEXT("UNKNOWN"));
			}
			// "Switch PhoneSpendPack 2": one of the speed switches, live, so a frozen moment can be taken with and without it.
			else if (Line.TrimStartAndEnd().Split(TEXT("Switch "), nullptr, &Name))
			{
				FString Key, Value; bool bDone = false;
				if (Name.Split(TEXT(" "), &Key, &Value))
					for (const FSpeedSwitch& Sw : FSpeedSwitches::All()) if (Sw.Key == FName(*Key) && Sw.Apply) { Sw.Apply(FCString::Atof(*Value)); bDone = true; break; }
				UE_LOG(LogTemp, Display, TEXT("PhoneLab: Switch %s: %s"), *Name, bDone ? TEXT("done") : TEXT("UNKNOWN"));
			}
			else if (Line.TrimStartAndEnd().Split(TEXT("Near "), nullptr, &Name)) { UE_LOG(LogTemp, Display, TEXT("PhoneLab: Near %s: %s"), *Name, Near(World, FCString::Atod(*Name)) ? TEXT("done") : TEXT("UNKNOWN")); }
			else if (const FString Command = Line.TrimStartAndEnd(); !Command.IsEmpty())
				UE_LOG(LogTemp, Display, TEXT("PhoneLab: %s: %s"), *Command, GEngine->Exec(World, *Command) ? TEXT("done") : TEXT("UNKNOWN"));
		}
		return true;
	}

	static struct FStart
	{
		FStart() { FCoreDelegates::OnPostEngineInit.AddLambda([] { FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Look), .25f); }); }
	} Start;
}
#endif
