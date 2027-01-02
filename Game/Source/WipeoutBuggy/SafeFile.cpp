#include "SafeFile.h"
#include "PlayLog.h"
#include "SaveSteps.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"

const TCHAR* FSafeFile::ProfileName()
{
	return UPlayLog::ForStore() ? TEXT("WipeoutBuggyStore") : UPlayLog::ForFriends() ? TEXT("WipeoutBuggyFriends") : TEXT("WipeoutBuggy");
}

FString FSafeFile::Folder()
{
	FString Given;
	if (FParse::Value(FCommandLine::Get(), TEXT("ProfileDir="), Given)) return Given;
	// Best times and F1 values ask for this folder without asking whether they may write. So a run that isn't a player's never even gets to know where the real save is.
	if (IsTest()) return FPaths::Combine(FPaths::ProjectSavedDir(), TEXT("NoPlayer"));
	// The desktop has always used this profile, even in Development. Never migrate or mirror it.
	return FPaths::Combine(FPlatformProcess::UserSettingsDir(), ProfileName(), TEXT("Saved"));
}

bool FSafeFile::IsTest()
{
	FString Test;
	const TCHAR* Line = FCommandLine::Get();
	// A test that names its own folder may save there. That's how saving itself is tested.
	if (FParse::Value(Line, TEXT("ProfileDir="), Test)) return false;
	// Nobody plays unattended or without a picture. So whatever only measures or exports something stays away from the real save, even if it isn't called a test.
	if (FApp::IsUnattended() || !FApp::CanEverRender()) return true;
	if (IsRunningCommandlet() || FCString::Stristr(Line, TEXT("Test="))) return true;
	// These also start on their own in a normal window, without a Test= argument.
	// MapTour and RaceTrip award wins to get through the menus.
	for (const TCHAR* Switch : { TEXT("MapTour"), TEXT("RaceTrip"), TEXT("FingerTrip"), TEXT("RaceLook"), TEXT("LevelChangeTest"),
		TEXT("SettingsTest"), TEXT("HiddenTest"), TEXT("MoveBoxes") })
		if (FParse::Param(Line, Switch)) return true;
	return FParse::Value(Line, TEXT("MoveBoxes="), Test);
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

bool FSafeFile::KeepRejected()
{
	IFileManager& Files = IFileManager::Get();
	while (Rejected.Num())
	{
		if (bPretendFull) return false;
		// Gone already, perhaps a virus scanner took it. Nothing left to keep, and it mustn't stop every save after it.
		if (!Files.FileExists(*Rejected.Last())) { Rejected.Pop(); continue; }
		const FString Stamp = FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S"));
		FString Destination = Path(*(TEXT(".broken-") + Stamp));
		for (int32 i = 2; Files.FileExists(*Destination); ++i)
			Destination = Path(*FString::Printf(TEXT(".broken-%s-%d"), *Stamp, i));
		if (Files.Copy(*Destination, *Rejected.Last()) != 0) return false;
		Rejected.RemoveAt(Rejected.Num() - 1);
	}
	return true;
}

TSharedRef<FJsonObject> FSafeFile::Load(EFound& Found, FCheck Check)
{
	const TSharedRef<FJsonObject> Root = Find(Found, Check);
	if (Found == EFound::Nothing || Found == EFound::Lost) return Root;
	// Older or newer than this game: today's file stays in the folder under another name before anything changes. See SaveSteps.h.
	const int32 Now = FSaveSteps::Now(Name), Has = FSaveSteps::Of(*Root);
	bFromNewer = Has > Now;
	if (Has < Now) { SetAside(*FString::Printf(TEXT("before-v%d"), Now)); FSaveSteps::Lift(Name, *Root); }
	else if (bFromNewer)
	{
		TArray<FString> Kept;
		IFileManager::Get().FindFiles(Kept, *Path(TEXT(".from-newer-*")), true, false);
		if (Kept.IsEmpty()) SetAside(TEXT("from-newer")); // once, not with every start
	}
	return Root;
}

TSharedRef<FJsonObject> FSafeFile::Find(EFound& Found, FCheck Check)
{
	Found = EFound::Nothing;
	if (bMemory) return MakeShared<FJsonObject>();
	IFileManager& Files = IFileManager::Get();
	TSharedPtr<FJsonObject> Salvage;
	const auto Candidate = [&](const FString& Source) -> TSharedPtr<FJsonObject>
	{
		const TSharedPtr<FJsonObject> Value = Read(Source);
		if (Value && (!Check || Check(Value))) return Value;
		if (Value && !Salvage) Salvage = Value;
		if (Files.FileExists(*Source)) Rejected.AddUnique(Source);
		return nullptr;
	};
	if (const TSharedPtr<FJsonObject> Main = Candidate(Path()))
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
	if (bBroken) UE_LOG(LogTemp, Warning, TEXT("%s is broken. Looking for the one before."), *Path());
	bool bAny = bBroken;
	// .new is checked first: a valid .new only exists when the previous Save() was interrupted mid-Move, so it is newer than .copy.
	for (const TCHAR* Older : { TEXT(".new"), TEXT(".copy"), TEXT(".previous"), TEXT(".older-1"), TEXT(".older-2"), TEXT(".older-3") })
	{
		bAny |= Files.FileExists(*Path(Older));
		if (const TSharedPtr<FJsonObject> Copy = Candidate(Path(Older)))
		{
			UE_LOG(LogTemp, Warning, TEXT("Went back to %s"), *Path(Older));
			if (KeepRejected() && !bPretendFull)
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
	KeepRejected();
	if (Salvage) { Found = EFound::Partial; return Salvage.ToSharedRef(); }
	if (bAny) Found = EFound::Lost;
	return MakeShared<FJsonObject>();
}

std::atomic<float>& FSafeFile::PretendSlow()
{
	static std::atomic<float> Seconds{ [] { float Given = 0.f; FParse::Value(FCommandLine::Get(), TEXT("SlowSaves="), Given); return FMath::Clamp(Given, 0.f, 10.f); }() };
	return Seconds;
}

/** Rests when a test wants that, and says whether it does. */
bool FSafeFile::Slowly()
{
	const float Rest = PretendSlow();
	if (Rest > 0.f) FPlatformProcess::Sleep(Rest);
	return Rest > 0.f;
}

FString FSafeFile::MakeText(const TSharedRef<FJsonObject>& Root)
{
	// Read takes a file without a version for a broken one. Road Trip and Tower Defense wrote none, and everything won there was gone at the next start.
	if (!Root->HasField(TEXT("version"))) Root->SetNumberField(TEXT("version"), 1);
	FString Out;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Out));
	return Out;
}

bool FSafeFile::SaveText(const FString& Text)
{
	const bool bSlow = Slowly();
	if (bPretendFull || !KeepRejected()) return false;
	if (bMemory) return true;
	FString Back;
	IFileManager& Files = IFileManager::Get();
	const FString New = Path(TEXT(".new"));
	if (bSlow) { FFileHelper::SaveStringToFile(Text.Left(Text.Len() / 2), *New, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); Slowly(); }
	if (!FFileHelper::SaveStringToFile(Text, *New, FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) || !FFileHelper::LoadFileToString(Back, *New) || Back != Text)
	{
		Files.Delete(*New);
		UE_LOG(LogTemp, Error, TEXT("Cannot save %s. The old one stays."), *Path());
		return false;
	}
	// A broken file must not replace the good one before it.
	if (bMainGood) Files.Copy(*Path(TEXT(".previous")), *Path());
	// A move over another file takes that one away first. Usually nobody sees the moment without it.
	if (Slowly()) { Files.Delete(*Path()); Slowly(); }
	if (!Files.Move(*Path(), *New)) { Files.Delete(*New); UE_LOG(LogTemp, Error, TEXT("Cannot replace %s"), *Path()); return false; }
	bMainGood = true;
	Slowly();
	// Right after that a second copy of the same, so one broken file costs nothing at all.
	Files.Copy(*Path(TEXT(".copy")), *Path());
	return true;
}

void FSafeFile::SetAside(const TCHAR* Why) const
{
	if (!bMemory) IFileManager::Get().Copy(*Path(*FString::Printf(TEXT(".%s-%s"), Why, *FDateTime::Now().ToString(TEXT("%Y%m%d-%H%M%S")))), *Path());
}
