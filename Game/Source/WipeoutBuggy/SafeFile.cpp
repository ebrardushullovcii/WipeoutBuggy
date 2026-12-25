#include "SafeFile.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/CommandLine.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

FString FSafeFile::Folder()
{
	FString Given;
	if (FParse::Value(FCommandLine::Get(), TEXT("ProfileDir="), Given)) return Given;
	return FPaths::Combine(FPlatformProcess::UserSettingsDir(), TEXT("WipeoutBuggy"), TEXT("Saved"));
}

bool FSafeFile::IsTest()
{
	FString Test;
	const TCHAR* Line = FCommandLine::Get();
	// A test that names its own folder may save there. That's how saving itself is tested.
	if (FParse::Value(Line, TEXT("ProfileDir="), Test)) return false;
	// Every test is called something with Test=. No list, because a new test that was forgotten in it would play with the real save.
	return IsRunningCommandlet() || FCString::Stristr(Line, TEXT("Test=")) != nullptr;
}

TSharedPtr<FJsonObject> FSafeFile::Read(const FString& File)
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return nullptr;
	const TSharedPtr<FJsonValue> Ver = Root->TryGetField(TEXT("version"));
	double Version = 0.0;
	return Ver && Ver->Type == EJson::Number && Ver->TryGetNumber(Version) && FMath::IsFinite(Version) && Version >= 1.0 ? Root : nullptr;
}

TSharedRef<FJsonObject> FSafeFile::Load(EFound& Found)
{
	Found = EFound::Nothing;
	if (bMemory) return MakeShared<FJsonObject>();
	IFileManager& Files = IFileManager::Get();
	if (const TSharedPtr<FJsonObject> Main = Read(Path()))
	{
		Found = EFound::Good;
		bMainGood = true;
		// A leftover .new beside a healthy main file is stale; drop it so a later crash falls back to .copy.
		if (!bPretendFull && Files.FileExists(*Path(TEXT(".new")))) Files.Delete(*Path(TEXT(".new")));
		// Once a day a copy moves into the row of older ones.
		const FDateTime Newest = Files.GetTimeStamp(*Path(TEXT(".older-1")));
		if (Newest == FDateTime::MinValue() || FDateTime::UtcNow() - Newest > FTimespan::FromHours(20))
		{
			Files.Copy(*Path(TEXT(".older-3")), *Path(TEXT(".older-2")));
			Files.Copy(*Path(TEXT(".older-2")), *Path(TEXT(".older-1")));
			Files.Copy(*Path(TEXT(".older-1")), *Path());
			Files.SetTimeStamp(*Path(TEXT(".older-1")), FDateTime::UtcNow());
		}
		return Main.ToSharedRef();
	}
	const bool bBroken = Files.FileExists(*Path());
	if (bBroken) { SetAside(TEXT("broken")); UE_LOG(LogTemp, Warning, TEXT("%s is broken. Looking for the one before."), *Path()); }
	bool bAny = bBroken;
	// .new is checked first: a valid .new only exists when the previous Save() was interrupted mid-Move, so it is newer than .copy.
	for (const TCHAR* Older : { TEXT(".new"), TEXT(".copy"), TEXT(".previous"), TEXT(".older-1"), TEXT(".older-2"), TEXT(".older-3") })
	{
		bAny |= Files.FileExists(*Path(Older));
		if (const TSharedPtr<FJsonObject> Copy = Read(Path(Older)))
		{
			UE_LOG(LogTemp, Warning, TEXT("Went back to %s"), *Path(Older));
			if (!bPretendFull)
			{
				const bool bIsNew = FCString::Strcmp(Older, TEXT(".new")) == 0;
				const FString Stage = Path(TEXT(".new"));
				if (bIsNew || Files.Copy(*Stage, *Path(Older)) == 0)
				{
					// Leave bMainGood false so an immediate post-recovery Save() (such as UProfile::Initialize)
					// does not overwrite .previous with the backup we just recovered from.
					if (Files.Move(*Path(), *Stage))
					{
						if (bIsNew) Files.Copy(*Path(TEXT(".copy")), *Path());
					}
					else if (!bIsNew) Files.Delete(*Stage);
				}
			}
			Found = EFound::Backup;
			return Copy.ToSharedRef();
		}
	}
	if (bAny) Found = EFound::Lost;
	return MakeShared<FJsonObject>();
}

bool FSafeFile::Save(const TSharedRef<FJsonObject>& Root)
{
	if (bPretendFull) return false;
	if (bMemory) return true;
	FString Text, Back;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Text));
	IFileManager& Files = IFileManager::Get();
	const FString New = Path(TEXT(".new"));
	if (!FFileHelper::SaveStringToFile(Text, *New, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) || !FFileHelper::LoadFileToString(Back, *New) || Back != Text)
	{
		Files.Delete(*New);
		UE_LOG(LogTemp, Error, TEXT("Cannot save %s. The old one stays."), *Path());
		return false;
	}
	// A broken file must not replace the good one before it.
	if (bMainGood) Files.Copy(*Path(TEXT(".previous")), *Path());
	if (!Files.Move(*Path(), *New)) { Files.Delete(*New); UE_LOG(LogTemp, Error, TEXT("Cannot replace %s"), *Path()); return false; }
	bMainGood = true;
	// Right after that a second copy of the same, so one broken file costs nothing at all.
	Files.Copy(*Path(TEXT(".copy")), *Path());
	return true;
}

void FSafeFile::SetAside(const TCHAR* Why) const
{
	if (!bMemory) IFileManager::Get().Copy(*Path(*FString::Printf(TEXT(".%s-%s"), Why, *FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S")))), *Path());
}
