#include "LoadBook.h"
#include "Components/ActorComponent.h"
#include "Containers/Ticker.h"
#include "Dom/JsonObject.h"
#include "Engine/Engine.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "HAL/PlatformMemory.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PixelFormat.h"
#include "RoundPreload.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "SignKit.h"
#include "Sound/SoundWave.h"
#include "UObject/Package.h"
#include "UObject/UObjectArray.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectIterator.h"

namespace
{
	FLoadBook::FVisit ActiveVisit;
	TWeakObjectPtr<UWorld> Here;
	double AskedAt = 0.0, ShownAt = 0.0, LastPicture = 0.0;
	FDelegateHandle Before, After, Waits;
	FTSTicker::FDelegateHandle Ticking;

	// ---- the test
	TArray<FString> Trip;
	TArray<FLoadBook::FVisit> Done;
	FString LoadTag;
	float StayFor = 12.f;
	bool bTripRead = false, bCounted = false;

	void Leave(const FString&)
	{
		ActiveVisit = FLoadBook::FVisit();
		AskedAt = FPlatformTime::Seconds(); ShownAt = LastPicture = 0.0; bCounted = false;
		Here.Reset();
	}

	void Arrive(UWorld* World)
	{
		if (!World) return;
		if (RoundPreload::How == RoundPreload::EHow::Round) Sign::PreloadBasics();
		Here = World;
		ActiveVisit.Map = FPackageName::GetShortName(UWorld::RemovePIEPrefix(World->GetOutermost()->GetName()));
	}

	void Wait(const FString& File)
	{
		if (!Here.IsValid() || bCounted) return;
		ActiveVisit.Waited.Add(FPackageName::GetShortName(File));
		UE_LOG(LogTemp, Display, TEXT("Loading: the game waited for %s"), *File);
	}

	void ReadTrip()
	{
		bTripRead = true;
		FString List;
		if (!FParse::Value(FCommandLine::Get(), TEXT("LoadTest="), List)) return;
		List.ParseIntoArray(Trip, TEXT("+"));
		if (!FParse::Value(FCommandLine::Get(), TEXT("LoadTag="), LoadTag)) LoadTag = TEXT("loading");
		FParse::Value(FCommandLine::Get(), TEXT("LoadStay="), StayFor);
	}

	/** To the next level of the test, or the end of it. */
	void GoOn(UWorld* World)
	{
		while (Trip.Num() && !FPackageName::DoesPackageExist(TEXT("/Game/Maps/") + Trip[0]))
		{
			UE_LOG(LogTemp, Warning, TEXT("Loading: there is no level %s"), *Trip[0]);
			Trip.RemoveAt(0);
		}
		if (Trip.IsEmpty())
		{
			FLoadBook::Write(Done, LoadTag);
			FPlatformMisc::RequestExit(false);
			return;
		}
		const FString Next = TEXT("/Game/Maps/") + Trip[0];
		Trip.RemoveAt(0);
		UGameplayStatics::SetGamePaused(World, false);
		UGameplayStatics::OpenLevel(World, FName(*Next));
	}

	bool Tick(float)
	{
		UWorld* World = Here.Get();
		if (!World || !World->HasBegunPlay()) return true;
		if (!bTripRead)
		{
			ReadTrip();
			// The level the game started with counts as well, if it's the first one asked for.
			if (Trip.Num() && Trip[0] == ActiveVisit.Map) Trip.RemoveAt(0);
			else if (Trip.Num()) { GoOn(World); return true; }
		}
		const double Now = FPlatformTime::Seconds();
		if (ShownAt == 0.0)
		{
			ShownAt = LastPicture = Now;
			ActiveVisit.Open = AskedAt > 0.0 ? (Now - AskedAt) * 1000.0 : 0.0;
			UE_LOG(LogTemp, Display, TEXT("Loading: %s took %.0f ms"), *ActiveVisit.Map, ActiveVisit.Open);
			return true;
		}
		const double Took = (Now - LastPicture) * 1000.0;
		LastPicture = Now;
		if (Took > 60.0 && !bCounted && !LoadTag.IsEmpty()) UE_LOG(LogTemp, Display, TEXT("Loading: a picture took %.0f ms, %.2f s after %s opened"), Took, Now - ShownAt, *ActiveVisit.Map);
		if (!bCounted) { ActiveVisit.Longest = FMath::Max(ActiveVisit.Longest, Took); ActiveVisit.Slow += Took > 33.0; }
		if (LoadTag.IsEmpty() || bCounted || Now - ShownAt < StayFor || RoundPreload::Left() > 0) return true;
		bCounted = true;
		CollectGarbage(GARBAGE_COLLECTION_KEEPFLAGS);
		FLoadBook::Count(ActiveVisit);
		Done.Add(ActiveVisit);
		GoOn(World);
		return true;
	}

	/** What a picture takes with all of its smaller sizes. Without a graphics card there is no picture, so then this works it out from the size and kind of the file. */
	double SizeOf(const UTexture* Thing)
	{
		const UTexture2D* Flat = Cast<UTexture2D>(Thing);
		if (const uint32 Real = Thing->CalcTextureMemorySizeEnum(TMC_AllMips); Real > 0 || !Flat) return Real;
		FIntPoint Size = Flat->GetImportedSize();
#if WITH_EDITORONLY_DATA
		if (Flat->MaxTextureSize > 0) while (Size.GetMax() > Flat->MaxTextureSize) Size /= 2;
#endif
		const double PerPixel = Thing->CompressionSettings == TC_HDR_F32 ? 16. : Thing->CompressionSettings == TC_HDR ? 8. : Thing->CompressionSettings == TC_EditorIcon || Thing->CompressionSettings == TC_VectorDisplacementmap ? 4. : 1.;
		return PerPixel * Size.X * Size.Y * (PerPixel < 8. ? 4. / 3. : 1.);
	}

	/** "Art/Props" for /Game/Art/Props/Shark. Unreal's own things are one group. */
	FString FolderOf(const UObject* Thing)
	{
		const FString Path = Thing->GetOutermost()->GetName();
		TArray<FString> Parts;
		Path.ParseIntoArray(Parts, TEXT("/"));
		if (Parts.Num() < 3 || Parts[0] != TEXT("Game")) return TEXT("Unreal");
		// The maps' and races' own folders lie one deeper.
		const bool bDeeper = Parts.Num() > 4 && (Parts[2] == TEXT("Maps") || Parts[2] == TEXT("Parts") || Parts[2] == TEXT("Cars") || Parts[2] == TEXT("Drivers") || Parts[2] == TEXT("Towers"));
		return Parts.Num() < 4 ? Parts[1] : bDeeper ? Parts[2] / Parts[3] : Parts[2];
	}
}

void FLoadBook::Begin()
{
	// Which way to load, from the command line, to compare them: 0 when it first shows, 1 all there is, 2 only this round's.
	if (int32 How = 0; FParse::Value(FCommandLine::Get(), TEXT("LoadHow="), How)) RoundPreload::How = (RoundPreload::EHow)FMath::Clamp(How, 0, 2);
	Before = FCoreUObjectDelegates::PreLoadMap.AddStatic(&Leave);
	After = FCoreUObjectDelegates::PostLoadMapWithWorld.AddStatic(&Arrive);
	Waits = FCoreDelegates::OnSyncLoadPackage.AddStatic(&Wait);
	Ticking = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
}

void FLoadBook::End()
{
	FCoreUObjectDelegates::PreLoadMap.Remove(Before);
	FCoreUObjectDelegates::PostLoadMapWithWorld.Remove(After);
	FCoreDelegates::OnSyncLoadPackage.Remove(Waits);
	FTSTicker::RemoveTicker(Ticking);
}

void FLoadBook::Add(const TCHAR* Step, double Ms)
{
	for (TPair<FString, double>& S : ActiveVisit.Steps) if (S.Key == Step) { S.Value += Ms; return; }
	ActiveVisit.Steps.Emplace(Step, Ms);
}

const FLoadBook::FVisit& FLoadBook::Now() { return ActiveVisit; }

void FLoadBook::Count(FVisit& To)
{
	To.Folders.Reset(); To.Biggest.Reset();
	To.Used = FPlatformMemory::GetStats().UsedPhysical / 1048576.0;
	To.Objects = GUObjectArray.GetObjectArrayNumMinusAvailable();
	To.Components = 0;
	for (TObjectIterator<UActorComponent> It; It; ++It) To.Components += It->IsRegistered();
	const auto Put = [&To](const UObject* Thing, const TCHAR* What, double Bytes)
	{
		FFolder& F = To.Folders.FindOrAdd(FString(What) + TEXT(" ") + FolderOf(Thing));
		++F.Count; F.Mb += Bytes / 1048576.0;
		if (Bytes < 1048576.0) return;
		FString Name = Thing->GetPathName();
		if (const UTexture2D* T = Cast<UTexture2D>(Thing)) Name += FString::Printf(TEXT(" %dx%d %s%s"), T->GetImportedSize().X, T->GetImportedSize().Y, GetPixelFormatString(T->GetPixelFormat()), T->NeverStream ? TEXT(" always") : TEXT(""));
		To.Biggest.Emplace(MoveTemp(Name), Bytes / 1048576.0);
	};
	for (TObjectIterator<UTexture> It; It; ++It) if (!It->HasAnyFlags(RF_ClassDefaultObject)) Put(*It, TEXT("pictures"), SizeOf(*It));
	for (TObjectIterator<UStaticMesh> It; It; ++It) if (!It->HasAnyFlags(RF_ClassDefaultObject)) Put(*It, TEXT("models"), It->GetResourceSizeBytes(EResourceSizeMode::Exclusive));
	for (TObjectIterator<USkeletalMesh> It; It; ++It) if (!It->HasAnyFlags(RF_ClassDefaultObject)) Put(*It, TEXT("models"), It->GetResourceSizeBytes(EResourceSizeMode::Exclusive));
	for (TObjectIterator<USoundWave> It; It; ++It) if (!It->HasAnyFlags(RF_ClassDefaultObject)) Put(*It, TEXT("sounds"), It->GetResourceSizeBytes(EResourceSizeMode::Exclusive));
	To.Biggest.Sort([](const TPair<FString, double>& A, const TPair<FString, double>& B) { return A.Value > B.Value; });
}

void FLoadBook::Write(const TArray<FVisit>& Visits, const FString& InTag)
{
	FString Text;
	const auto Out = TJsonWriterFactory<>::Create(&Text);
	Out->WriteObjectStart();
	Out->WriteArrayStart(TEXT("maps"));
	for (const FVisit& V : Visits)
	{
		Out->WriteObjectStart();
		Out->WriteValue(TEXT("map"), V.Map); Out->WriteValue(TEXT("open_ms"), V.Open);
		Out->WriteValue(TEXT("longest_picture_ms"), V.Longest); Out->WriteValue(TEXT("pictures_over_33_ms"), V.Slow);
		Out->WriteArrayStart(TEXT("waited_for")); for (const FString& W : V.Waited) Out->WriteValue(W); Out->WriteArrayEnd();
		Out->WriteValue(TEXT("used_mb"), V.Used); Out->WriteValue(TEXT("art_mb"), V.Total());
		Out->WriteValue(TEXT("objects"), V.Objects); Out->WriteValue(TEXT("components"), V.Components);
		Out->WriteObjectStart(TEXT("steps_ms"));
		for (const TPair<FString, double>& S : V.Steps) Out->WriteValue(S.Key, S.Value);
		Out->WriteObjectEnd();
		Out->WriteObjectStart(TEXT("folders"));
		for (const TPair<FString, FFolder>& F : V.Folders)
		{
			Out->WriteObjectStart(F.Key);
			Out->WriteValue(TEXT("count"), F.Value.Count); Out->WriteValue(TEXT("mb"), F.Value.Mb);
			Out->WriteObjectEnd();
		}
		Out->WriteObjectEnd();
		Out->WriteObjectStart(TEXT("biggest"));
		for (const TPair<FString, double>& B : V.Biggest) Out->WriteValue(B.Key, B.Value);
		Out->WriteObjectEnd();
		Out->WriteObjectEnd();
	}
	Out->WriteArrayEnd();
	Out->WriteObjectEnd();
	Out->Close();
	const FString File = FPaths::ProjectSavedDir() / TEXT("LoadTests") / InTag + TEXT(".json");
	FFileHelper::SaveStringToFile(Text, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	UE_LOG(LogTemp, Display, TEXT("Loading: wrote %s"), *File);
}
