#include "SafeFile.h"
#include "Dom/JsonObject.h"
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
	return IsRunningCommandlet() || FParse::Value(Line, TEXT("DriveTest="), Test) || FParse::Value(Line, TEXT("RoundTest="), Test) || FParse::Value(Line, TEXT("SpeedTest="), Test) || FParse::Value(Line, TEXT("WeaponTest="), Test) || FParse::Value(Line, TEXT("MenuTest="), Test) || FParse::Value(Line, TEXT("RaceTest="), Test);
}

TSharedPtr<FJsonObject> FSafeFile::Read(const FString& File)
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return nullptr;
	return Root->HasField(TEXT("version")) ? Root : nullptr;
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
	for (const TCHAR* Older : { TEXT(".copy"), TEXT(".previous"), TEXT(".new"), TEXT(".older-1"), TEXT(".older-2"), TEXT(".older-3") })
	{
		bAny |= Files.FileExists(*Path(Older));
		if (const TSharedPtr<FJsonObject> Copy = Read(Path(Older)))
		{
			UE_LOG(LogTemp, Warning, TEXT("Went back to %s"), *Path(Older));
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
		UE_LOG(LogTemp, Error, TEXT("Cannot save %s. The old one stays."), *Path());
		return false;
	}
	// A broken file must not replace the good one before it.
	if (bMainGood) Files.Copy(*Path(TEXT(".previous")), *Path());
	if (!Files.Move(*Path(), *New)) { UE_LOG(LogTemp, Error, TEXT("Cannot replace %s"), *Path()); return false; }
	bMainGood = true;
	// Right after that a second copy of the same, so one broken file costs nothing at all.
	Files.Copy(*Path(TEXT(".copy")), *Path());
	return true;
}

void FSafeFile::SetAside(const TCHAR* Why) const
{
	if (!bMemory) IFileManager::Get().Copy(*Path(*FString::Printf(TEXT(".%s-%s"), Why, *FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S")))), *Path());
}
