// Reads, writes and starts moments of a round. What's inside them is in RoundSave.cpp.
#include "Moments.h"
#include "Dom/JsonObject.h"
#include "HAL/FileManager.h"
#include "MapActors.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "Profile.h"
#include "RoundGame.h"
#include "RoundSave.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

TSharedPtr<FJsonObject> FMoments::Read(const FString& File)
{
	FString Text;
	TSharedPtr<FJsonObject> Root;
	if (!FFileHelper::LoadFileToString(Text, *File) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root) return nullptr;
	const TSharedPtr<FJsonObject>* Inside = nullptr;
	if (Root->TryGetObjectField(TEXT("round"), Inside) && Inside && *Inside) return *Inside;
	return Root->HasField(TEXT("map")) || Root->HasField(TEXT("race")) ? Root : nullptr;
}

bool FMoments::Write(const FString& File, const TSharedRef<FJsonObject>& Round)
{
	const TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetNumberField(TEXT("version"), 1);
	Root->SetObjectField(TEXT("round"), Round);
	FString Text;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Text));
	return FFileHelper::SaveStringToFile(Text, *File, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
}

TSharedPtr<FJsonObject> FMoments::Take(const ARoundGame& Round, const FString& What)
{
	const UProfile* Me = UProfile::Get(&Round);
	if (!Me || !Round.Crowd()) return nullptr;
	const TSharedRef<FJsonObject> O = FRoundSave::Snap(Round, *Me);
	const TSharedPtr<FJsonObject>* Moment = nullptr;
	if (O->TryGetObjectField(TEXT("moment"), Moment) && Moment && *Moment) (*Moment)->SetStringField(TEXT("what"), What);
	return O;
}

bool FMoments::Start(ARoundGame& Round, const TSharedRef<FJsonObject>& From, FString& Why)
{
	const UProfile* Me = UProfile::Get(&Round);
	if (const FName Map = MapOf(*From); Map != Round.MapName()) { Why = FString::Printf(TEXT("it belongs to the map %s"), *Map.ToString()); return false; }
	if (Me && FRoundSave::Get().LoadOther(Round, *Me, From)) return true;
	Why = TEXT("its car, driver, difficulty or wave isn't in this version of the game");
	return false;
}

FName FMoments::MapOf(const FJsonObject& Round)
{
	FString Map;
	return Round.TryGetStringField(TEXT("map"), Map) && Map.Len() < NAME_SIZE ? FName(*Map) : NAME_None;
}

TArray<FString> FMoments::Find(const FString& FileOrFolder)
{
	TArray<FString> Out;
	if (!FPaths::DirectoryExists(FileOrFolder)) { Out.Add(FileOrFolder); return Out; }
	IFileManager::Get().FindFiles(Out, *(FileOrFolder / TEXT("*.json")), true, false);
	Out.Sort();
	for (FString& F : Out) F = FileOrFolder / F;
	return Out;
}
