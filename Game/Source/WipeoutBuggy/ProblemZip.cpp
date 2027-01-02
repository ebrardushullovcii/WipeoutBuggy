// The zip a friend can send after F3. See ProblemZip.h and docs/play-log.md.
#include "ProblemZip.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformMemory.h"
#include "HAL/PlatformMisc.h"
#include "HAL/PlatformOutputDevices.h"
#include "HAL/PlatformProcess.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Compression.h"
#include "Misc/Crc.h"
#include "Misc/DateTime.h"
#include "Misc/FileHelper.h"
#include "Misc/OutputDeviceRedirector.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "PlayLog.h"
#include "Policies/CondensedJsonPrintPolicy.h"
#include "Problems.h"
#include "RHI.h"
#include "SafeFile.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"
#include "UnrealEngine.h"

#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include "Windows/WindowsHWrapper.h"
#include <ShlObj.h>
#include "Windows/HideWindowsPlatformTypes.h"
#endif

namespace ProblemZipParts
{
	struct FEntry { FString Name; TArray<uint8> Data; };

	// ---- the zip itself. Unreal's own writer lives in a module that only the editor has, and this needs little.

	static void Put16(TArray<uint8>& To, uint32 V) { To.Add(uint8(V)); To.Add(uint8(V >> 8)); }
	static void Put32(TArray<uint8>& To, uint32 V) { Put16(To, V & 0xffff); Put16(To, V >> 16); }

	static TArray<uint8> Bytes(const FString& Text)
	{
		const FTCHARToUTF8 As(*Text);
		return TArray<uint8>(reinterpret_cast<const uint8*>(As.Get()), As.Length());
	}

	/** Smaller, if that works. A zlib stream is what a zip wants, with two bytes in front and four behind it. */
	static bool Squeeze(const TArray<uint8>& From, TArray<uint8>& To)
	{
		if (From.Num() < 200) return false;
		int32 Size = FCompression::CompressMemoryBound(NAME_Zlib, From.Num());
		TArray<uint8> Whole;
		Whole.SetNumUninitialized(Size);
		if (!FCompression::CompressMemory(NAME_Zlib, Whole.GetData(), Size, From.GetData(), From.Num()) || Size <= 6 || Size - 6 >= From.Num()) return false;
		if ((Whole[0] & 0x0f) != 8 || ((Whole[0] << 8) | Whole[1]) % 31 != 0 || (Whole[1] & 0x20)) return false; // not a plain zlib stream after all
		To = TArray<uint8>(Whole.GetData() + 2, Size - 6);
		return true;
	}

	static TArray<uint8> Zip(const TArray<FEntry>& Files, const FDateTime& When)
	{
		const uint32 Time = (When.GetHour() << 11) | (When.GetMinute() << 5) | (When.GetSecond() / 2), Date = (FMath::Max(When.GetYear() - 1980, 0) << 9) | (When.GetMonth() << 5) | When.GetDay();
		TArray<uint8> Out, List;
		for (const FEntry& F : Files)
		{
			TArray<uint8> Small;
			const bool bSmall = !F.Name.EndsWith(TEXT(".png")) && Squeeze(F.Data, Small);
			const TArray<uint8>& Data = bSmall ? Small : F.Data;
			const TArray<uint8> Name = Bytes(F.Name);
			const uint32 At = Out.Num();
			TArray<uint8> Same; // both headers have these in common
			Put16(Same, 20); Put16(Same, 0x0800); Put16(Same, bSmall ? 8 : 0); Put16(Same, Time); Put16(Same, Date);
			Put32(Same, FCrc::MemCrc32(F.Data.GetData(), F.Data.Num())); Put32(Same, Data.Num()); Put32(Same, F.Data.Num()); Put16(Same, Name.Num()); Put16(Same, 0);
			Put32(Out, 0x04034b50); Out.Append(Same); Out.Append(Name); Out.Append(Data);
			Put32(List, 0x02014b50); Put16(List, 20); List.Append(Same); Put16(List, 0); Put16(List, 0); Put16(List, 0); Put32(List, 0); Put32(List, At); List.Append(Name);
		}
		const uint32 ListAt = Out.Num();
		Out.Append(List);
		Put32(Out, 0x06054b50); Put16(Out, 0); Put16(Out, 0); Put16(Out, Files.Num()); Put16(Out, Files.Num()); Put32(Out, List.Num()); Put32(Out, ListAt); Put16(Out, 0);
		return Out;
	}

	// ---- taking names and paths out

	static bool Slash(TCHAR C) { return C == TEXT('/') || C == TEXT('\\'); }
	static bool Word(TCHAR C) { return FChar::IsAlnum(C) || C == TEXT('_'); }
	static const TCHAR* const Coded[4][2] = { { TEXT("%3A"), TEXT(":") }, { TEXT("%5C"), TEXT("\\") }, { TEXT("%2F"), TEXT("/") }, { TEXT("%20"), TEXT(" ") } };
	/** No folder has these in its name. */
	static bool Ends(TCHAR C) { return C < 32 || C == TEXT(':') || C == TEXT('*') || C == TEXT('?') || C == TEXT('"') || C == TEXT('<') || C == TEXT('>') || C == TEXT('|'); }
	static bool HoldsPeople(const FString& Folder) { return Folder.Equals(TEXT("Users"), ESearchCase::IgnoreCase) || Folder.Equals(TEXT("home"), ESearchCase::IgnoreCase) || Folder.Equals(TEXT("Documents and Settings"), ESearchCase::IgnoreCase); }

	/** Whether a path to somewhere on this computer starts at i, and how long the piece before its first folder is. */
	static bool Starts(const FString& S, int32 i, int32& Skip)
	{
		const int32 N = S.Len();
		const TCHAR Before = i > 0 ? S[i - 1] : TEXT(' ');
		const auto Is = [&](int32 k) { return k < N ? S[k] : TEXT('\0'); };
		if (FChar::IsAlpha(S[i]) && Is(i + 1) == TEXT(':') && Slash(Is(i + 2)) && !Word(Before)) { Skip = 2; return true; }
		if (S[i] == TEXT('\\') && Is(i + 1) == TEXT('\\') && !Slash(Before) && Word(Is(i + 2))) { Skip = 2; return true; }
		if (S[i] == TEXT('.') && Is(i + 1) == TEXT('.') && Slash(Is(i + 2)) && !Word(Before) && Before != TEXT('.')) { Skip = 2; return true; }
		if (Word(Before)) return false;
		const int32 At = Slash(S[i]) ? i + 1 : i;
		for (const TCHAR* Root : { TEXT("Users"), TEXT("home"), TEXT("Documents and Settings") })
			if (FCString::Strnicmp(*S + At, Root, FCString::Strlen(Root)) == 0 && Slash(Is(At + FCString::Strlen(Root)))) { Skip = At - i; return true; }
		if (S[i] == TEXT('/')) for (const TCHAR* Root : { TEXT("mnt/"), TEXT("tmp/"), TEXT("var/"), TEXT("root/"), TEXT("private/"), TEXT("Volumes/") })
			if (FCString::Strnicmp(*S + At, Root, FCString::Strlen(Root)) == 0) { Skip = 1; return true; }
		return false;
	}

	static FString NoName(const FString& S, const FString& Name, const TCHAR* Instead)
	{
		if (Name.Len() < 2) return S;
		FString Out;
		int32 From = 0;
		for (int32 At = 0; (At = S.Find(Name, ESearchCase::IgnoreCase, ESearchDir::FromStart, At)) != INDEX_NONE;)
		{
			const int32 End = At + Name.Len();
			if ((At > 0 && Word(S[At - 1])) || (End < S.Len() && Word(S[End]))) { ++At; continue; }
			Out += S.Mid(From, At - From) + Instead;
			From = At = End;
		}
		return From ? Out + S.Mid(From) : S;
	}

	/** Every folder goes, the file's own name stays: "D:\Games\Buggy\game.exe" becomes "[folder]/game.exe". Unless it's a person's or the computer's name, which goes from there in game data too. */
	static FString NoPaths(const FString& S, const FProblemZip::FParts& Who)
	{
		FString Out;
		Out.Reserve(S.Len());
		const int32 N = S.Len();
		for (int32 i = 0; i < N;)
		{
			int32 Skip = 0;
			if (!Starts(S, i, Skip)) { Out.AppendChar(S[i++]); continue; }
			int32 j = i + Skip;
			FString Last;
			while (j < N && Slash(S[j])) ++j;
			for (;;)
			{
				int32 k = j;
				while (k < N && !Slash(S[k]) && !Ends(S[k])) ++k;
				if (k >= N || !Slash(S[k]))
				{
					if (HoldsPeople(Last)) j = k; // the last piece is somebody's own folder
					break;
				}
				Last = S.Mid(j, k - j);
				j = k;
				while (j < N && Slash(S[j])) ++j;
			}
			int32 k = j;
			while (k < N && !Slash(S[k]) && !Ends(S[k])) ++k;
			if (k > j && k < N && S[k] == TEXT(':') && FChar::IsAlpha(S[k - 1])) --k; // the next path may already start here
			FString Leaf = NoName(S.Mid(j, k - j), Who.Machine, TEXT("[computer]"));
			for (const FString& One : Who.People) Leaf = NoName(Leaf, One, TEXT("[name]"));
			Out += TEXT("[folder]/") + Leaf;
			i = FMath::Max(k, i + 1);
		}
		return Out;
	}

	/** Unreal writes numbers into its log that belong to this computer or this Epic account for good, and what the headphones are called, which is often somebody's name. Those lines go. */
	static FString NoIds(const FString& Log)
	{
		TArray<FString> Lines;
		Log.ParseIntoArrayLines(Lines);
		FString Out;
		Out.Reserve(Log.Len());
		for (const FString& Line : Lines)
		{
			// The local Shipping crash file records every launch argument. Folder names and arbitrary values there are private.
			bool bTells = Line.Contains(TEXT("CommandLine:")) || Line.Contains(TEXT("Command Line:"));
			bTells |= Line.Contains(TEXT("LogAudio")) && Line.Contains(TEXT("device"));
			for (const TCHAR* Id : { TEXT("LoginId"), TEXT("MachineId"), TEXT("AccountId"), TEXT("DeviceId=") }) bTells |= Line.Contains(Id);
			if (!bTells) Out += Line + TEXT("\n");
		}
		return Out;
	}

	static TSharedPtr<FJsonValue> CleanValue(const TSharedPtr<FJsonValue>& V, const FProblemZip::FParts& Who);
	static TSharedRef<FJsonObject> CleanObject(const FJsonObject& O, const FProblemZip::FParts& Who)
	{
		const TSharedRef<FJsonObject> Out = MakeShared<FJsonObject>();
		for (const auto& P : O.Values) Out->SetField(P.Key, CleanValue(P.Value, Who));
		return Out;
	}
	static TSharedPtr<FJsonValue> CleanValue(const TSharedPtr<FJsonValue>& V, const FProblemZip::FParts& Who)
	{
		if (!V) return V;
		if (V->Type == EJson::String) return MakeShared<FJsonValueString>(FProblemZip::Clean(V->AsString(), Who, true));
		if (V->Type == EJson::Array)
		{
			TArray<TSharedPtr<FJsonValue>> All;
			for (const TSharedPtr<FJsonValue>& One : V->AsArray()) All.Add(CleanValue(One, Who));
			return MakeShared<FJsonValueArray>(All);
		}
		if (V->Type == EJson::Object) return MakeShared<FJsonValueObject>(CleanObject(*V->AsObject(), Who));
		return V;
	}

	/** Reads it, cleans every text in it and writes it again. What can't be read stays out, because then nobody knows what's in it. */
	static FString CleanJson(const FString& Text, const FProblemZip::FParts& Who)
	{
		TSharedPtr<FJsonObject> O;
		FString Out;
		if (FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), O) && O) FJsonSerializer::Serialize(CleanObject(*O, Who), TJsonWriterFactory<TCHAR, TCondensedJsonPrintPolicy<TCHAR>>::Create(&Out));
		return Out;
	}

	static bool Read(const FString& File, FString& Text) { return !File.IsEmpty() && FPaths::FileExists(File) && FFileHelper::LoadFileToString(Text, *File, FFileHelper::EHashOptions::None, FILEREAD_AllowWrite); }

	/** What stands between <Tag> and </Tag> in Unreal's own crash file. Only what's asked for leaves it, since the rest has names and numbers of the computer. */
	static FString Tag(const FString& Xml, const TCHAR* Name)
	{
		const FString Open = FString::Printf(TEXT("<%s>"), Name), Close = FString::Printf(TEXT("</%s>"), Name);
		const int32 From = Xml.Find(Open, ESearchCase::CaseSensitive), To = From == INDEX_NONE ? INDEX_NONE : Xml.Find(Close, ESearchCase::CaseSensitive, ESearchDir::FromStart, From);
		return To == INDEX_NONE ? FString() : Xml.Mid(From + Open.Len(), To - From - Open.Len()).TrimStartAndEnd();
	}

	/** The last three crashes of the last two weeks, the newest first. */
	static TArray<FString> Crashes(const FString& Folder)
	{
		struct FOne { FDateTime When; FString Text; };
		TArray<FOne> All;
		TArray<FString> Out, Names;
		if (Folder.IsEmpty()) return Out;
		IFileManager& Files = IFileManager::Get();
		const auto Fresh = [&Files](const FString& File, FDateTime& When) { When = Files.GetTimeStamp(*File); return FDateTime::UtcNow() - When < FTimespan::FromDays(14); };
		FDateTime When;
		FString Text;
		Files.FindFiles(Names, *(Folder / TEXT("ShippingCrash_*.txt")), true, false);
		for (const FString& One : Names) if (Fresh(Folder / One, When) && Read(Folder / One, Text)) All.Add({ When, One + TEXT("\n\n") + Text });
		Names.Reset();
		Files.FindFiles(Names, *(Folder / TEXT("*")), false, true);
		for (const FString& One : Names)
		{
			const FString File = Folder / One / TEXT("CrashContext.runtime-xml");
			if (!FPaths::FileExists(File) || !Fresh(File, When) || !Read(File, Text)) continue;
			if (Tag(Text, TEXT("CrashType")) == TEXT("Ensure")) continue; // only a complaint, the game went on
			FString Told;
			for (const TCHAR* Name : { TEXT("CrashType"), TEXT("ErrorMessage"), TEXT("CallStack"), TEXT("PCallStack"), TEXT("SecondsSinceStart"), TEXT("EngineVersion"), TEXT("BuildConfiguration") })
				if (const FString Is = Tag(Text, Name); !Is.IsEmpty()) Told += FString(Name) + TEXT(": ") + Is + TEXT("\n\n");
			if (!Told.IsEmpty()) All.Add({ When, TEXT("From Unreal's own crash file\n\n") + Told });
		}
		All.Sort([](const FOne& A, const FOne& B) { return A.When > B.When; });
		for (int32 i = 0; i < FMath::Min(All.Num(), 3); ++i) Out.Add(All[i].When.ToString(TEXT("%Y-%m-%d %H:%M UTC\n")) + All[i].Text);
		return Out;
	}

	static FString Setting(const TCHAR* Name)
	{
		const IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(Name);
		return V ? V->GetString() : FString(TEXT("?"));
	}
}

bool& FProblemZip::On()
{
	static bool bOn = UPlayLog::ForOthers();
	return bOn;
}

FString FProblemZip::Clean(const FString& Text, const FParts& Who, bool bData)
{
	using namespace ProblemZipParts;
	FString Plain = Text;
	// Some paths come the way a browser writes them.
	if (Plain.Contains(TEXT("%5C")) || Plain.Contains(TEXT("%2F"))) for (const TCHAR* const* One : { Coded[0], Coded[1], Coded[2], Coded[3] }) Plain = Plain.Replace(One[0], One[1]);
	FString Out = NoPaths(Plain, Who);
	if (!bData || Who.Machine.Len() >= 6) Out = NoName(Out, Who.Machine, TEXT("[computer]"));
	if (!bData) for (const FString& One : Who.People) Out = NoName(Out, One, TEXT("[name]"));
	return Out;
}

bool FProblemZip::Make(const FParts& Parts, const FString& File)
{
	using namespace ProblemZipParts;
	TArray<FEntry> In;
	FString Text, List;
	const auto Add = [&](const TCHAR* Name, const FString& Content, const TCHAR* What)
	{
		if (Content.IsEmpty()) return;
		In.Add({ Name, Bytes(Content) });
		List += FString::Printf(TEXT("%s: %s\n"), Name, What);
	};
	if (Read(Parts.Problem / TEXT("problem.json"), Text)) Add(TEXT("problem.json"), CleanJson(Text, Parts), TEXT("your words, where you were in the game and the last 15 seconds of driving"));
	if (TArray<uint8> Picture; FPaths::FileExists(Parts.Problem / TEXT("picture.png")) && FFileHelper::LoadFileToArray(Picture, *(Parts.Problem / TEXT("picture.png"))) && Picture.Num())
	{
		In.Add({ TEXT("picture.png"), MoveTemp(Picture) });
		List += TEXT("picture.png: what the game looked like at that moment\n");
	}
	if (Read(Parts.Problem / TEXT("moment.json"), Text)) Add(TEXT("moment.json"), CleanJson(Text, Parts), TEXT("the moment itself, so somebody else can go back to it"));
	if (Read(Parts.Round, Text))
	{
		TArray<FString> Lines;
		Text.ParseIntoArrayLines(Lines);
		FString Clear;
		for (const FString& Line : Lines) if (const FString One = CleanJson(Line, Parts); !One.IsEmpty()) Clear += One + TEXT("\n");
		Add(TEXT("round.jsonl"), Clear, TEXT("what happened in that round, or in the last one"));
	}
	if (Read(Parts.Settings, Text)) Add(TEXT("settings.json"), CleanJson(Text, Parts), TEXT("your settings and buttons in the game"));
	Add(TEXT("computer.txt"), Clean(Parts.Computer, Parts, false), TEXT("processor, memory, graphics card, Windows and picture quality"));
	const TArray<FString> Broken = Crashes(Parts.Crashes);
	for (int32 i = 0; i < Broken.Num(); ++i) Add(*FString::Printf(TEXT("crash-%d.txt"), i + 1), Clean(NoIds(Broken[i]), Parts, false), TEXT("why the game closed by itself, some time in the last two weeks"));
	if (!Parts.Log.IsEmpty() && Read(Parts.Log, Text))
	{
		constexpr int32 Most = 1000000;
		// Never starts in the middle of a line, where half a path would no longer look like one.
		if (Text.Len() > Most) { const int32 Line = Text.Find(TEXT("\n"), ESearchCase::CaseSensitive, ESearchDir::FromStart, Text.Len() - Most); Text = Line == INDEX_NONE ? FString() : Text.Mid(Line + 1); }
		Add(TEXT("log.txt"), Clean(NoIds(Text), Parts, false), TEXT("the game's own notes since it started"));
	}
	if (!In.Num()) return false;
	In.Insert({ TEXT("what-is-in-here.txt"), Bytes((FString(TEXT("A problem in Wipeout Buggy\n\n")) + (UPlayLog::ForStore() ? TEXT("Send this whole zip to the address on the game's store page.") : TEXT("Send this whole zip to whoever gave you the game.")) + FString(TEXT(" It was only saved on this computer, and the game sent it nowhere.\n\n")) + List
		+ TEXT("\nYour Windows user name, the name of your computer and the folders on it were taken out. Your own words are in here the way you typed them.\n")).Replace(TEXT("\n"), TEXT("\r\n"))) }, 0);

	// First under another name, so nobody ever sends half of it.
	IFileManager& Files = IFileManager::Get();
	const FString Half = File + TEXT(".part");
	Files.MakeDirectory(*FPaths::GetPath(File), true);
	if (FFileHelper::SaveArrayToFile(Zip(In, FDateTime::Now()), *Half) && Files.Move(*File, *Half)) return true;
	if (FPaths::FileExists(Half)) Files.Delete(*Half);
	return false;
}

FString FProblemZip::Desktop()
{
	FString Given;
	if (FParse::Value(FCommandLine::Get(), TEXT("ReportTo="), Given)) return Given;
	if (FSafeFile::IsTest()) return FString();
#if PLATFORM_WINDOWS
	// OneDrive often moves it, so the folder can't be guessed.
	PWSTR Path = nullptr;
	if (SUCCEEDED(SHGetKnownFolderPath(FOLDERID_Desktop, 0, nullptr, &Path))) Given = FString(Path);
	CoTaskMemFree(Path);
#else
	Given = FString(FPlatformProcess::UserHomeDir()) / TEXT("Desktop");
#endif
	return FPaths::DirectoryExists(Given) ? Given : FString();
}

FString FProblemZip::Facts()
{
	using namespace ProblemZipParts;
	FString Os, OsMore;
	FPlatformMisc::GetOSVersions(Os, OsMore);
	const FPlatformMemoryStats Memory = FPlatformMemory::GetStats();
	constexpr double GB = 1024.0 * 1024.0 * 1024.0;
	FString Out;
	const auto Say = [&Out](const TCHAR* What, const FString& Is) { Out += FString::Printf(TEXT("%s: %s\r\n"), What, *Is); };
	Say(TEXT("Game"), UPlayLog::GameVersion() + TEXT(", ") + LexToString(FApp::GetBuildConfiguration()));
	Say(TEXT("System"), Os + TEXT(" ") + OsMore);
	Say(TEXT("Processor"), FString::Printf(TEXT("%s, %d cores, %d threads"), *FPlatformMisc::GetCPUBrand().TrimStartAndEnd(), FPlatformMisc::NumberOfCores(), FPlatformMisc::NumberOfCoresIncludingHyperthreads()));
	Say(TEXT("Memory"), FString::Printf(TEXT("%.1f GB, %.1f GB of it free, the game uses %.1f GB"), Memory.TotalPhysical / GB, Memory.AvailablePhysical / GB, Memory.UsedPhysical / GB));
	Say(TEXT("Graphics card"), GRHIAdapterName);
	Say(TEXT("Its driver"), GRHIAdapterUserDriverVersion + TEXT(" (") + GRHIAdapterInternalDriverVersion + TEXT("), ") + GRHIAdapterDriverDate);
	if (GDynamicRHI)
	{
		FTextureMemoryStats Card;
		RHIGetTextureMemoryStats(Card);
		Say(TEXT("Its memory"), FString::Printf(TEXT("%.1f GB"), Card.DedicatedVideoMemory / GB));
		Say(TEXT("Drawn with"), GDynamicRHI->GetName());
	}
	Say(TEXT("Screen"), FString::Printf(TEXT("%d x %d, window mode %d"), GSystemResolution.ResX, GSystemResolution.ResY, int32(GSystemResolution.WindowMode)));
	FString Quality;
	for (const TCHAR* Name : { TEXT("sg.ResolutionQuality"), TEXT("sg.ViewDistanceQuality"), TEXT("sg.AntiAliasingQuality"), TEXT("sg.ShadowQuality"), TEXT("sg.GlobalIlluminationQuality"), TEXT("sg.ReflectionQuality"), TEXT("sg.PostProcessQuality"), TEXT("sg.TextureQuality"), TEXT("sg.EffectsQuality"), TEXT("sg.FoliageQuality"), TEXT("sg.ShadingQuality"), TEXT("r.ScreenPercentage"), TEXT("r.VSync"), TEXT("t.MaxFPS") })
		Quality += (Quality.IsEmpty() ? TEXT("") : TEXT(", ")) + FString(Name) + TEXT(" ") + Setting(Name);
	Say(TEXT("Quality"), Quality);
	Say(TEXT("Last minute of driving"), FProblems::LastMinute());
	Say(TEXT("Running for"), FString::Printf(TEXT("%.0f minutes"), (FPlatformTime::Seconds() - GStartTime) / 60.0));
	return Out;
}

FString FProblemZip::ForFriend(const FString& Problem, bool& bElsewhere)
{
	using namespace ProblemZipParts;
	bElsewhere = false;
	FParts P;
	P.Problem = Problem;
	P.Settings = FSafeFile::Folder() / TEXT("Settings.json");
	P.Crashes = FPaths::ProjectSavedDir() / TEXT("Crashes");
#if !UE_BUILD_SHIPPING
	if (GLog) GLog->Flush();
	P.Log = FPlatformOutputDevices::GetAbsoluteLogFilename();
#endif
	P.Computer = Facts();
	P.Machine = FPlatformProcess::ComputerName();
	for (const FString& One : { FString(FPlatformProcess::UserName(false)), FString(FPlatformProcess::UserName(true)), FPaths::GetCleanFilename(FString(FPlatformProcess::UserHomeDir()).TrimChar(TEXT('/')).TrimChar(TEXT('\\'))) })
		if (One.Len() > 1) P.People.AddUnique(One);
	// "Jane Miller" is often only called Jane. Short pieces like "van" are ordinary words.
	for (const FString& Whole : TArray<FString>(P.People))
	{
		TArray<FString> Pieces;
		Whole.ParseIntoArray(Pieces, TEXT(" "));
		for (const FString& One : Pieces) if (One.Len() > 3) P.People.AddUnique(One);
	}
	P.People.Sort([](const FString& A, const FString& B) { return A.Len() > B.Len(); });

	// That round's own file. Without a round, the last one from today: somebody may press F3 right after it.
	IFileManager& Files = IFileManager::Get();
	const FString Runs = UPlayLog::Folder(TEXT("Runs"));
	FString Text, Name;
	TSharedPtr<FJsonObject> O;
	if (Read(Problem / TEXT("problem.json"), Text) && FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), O) && O && O->TryGetStringField(TEXT("round"), Name)) P.Round = Runs / FPaths::GetCleanFilename(Name);
	else if (!O || !O->HasField(TEXT("race")))
	{
		TArray<FString> All;
		Files.FindFiles(All, *(Runs / TEXT("*.jsonl")), true, false);
		All.Sort();
		if (All.Num() && FDateTime::UtcNow() - Files.GetTimeStamp(*(Runs / All.Last())) < FTimespan::FromHours(24)) P.Round = Runs / All.Last();
	}

	const FString To = Desktop(), Called = FString(TEXT("Wipeout Buggy problem ")) + FDateTime::Now().ToString(TEXT("%Y-%m-%d %H.%M.%S"));
	// Several reports can finish in one frame. Check the folder we actually write to, also when Windows locks the desktop.
	const auto WriteIn = [&](const FString& Folder) -> FString
	{
		FString File = Folder / (Called + TEXT(".zip"));
		for (int32 i = 2; FPaths::FileExists(File); ++i) File = Folder / FString::Printf(TEXT("%s (%d).zip"), *Called, i);
		return Make(P, File) ? File : FString();
	};
	if (!To.IsEmpty()) if (const FString File = WriteIn(To); !File.IsEmpty()) return File;
	bElsewhere = true;
	return WriteIn(FPaths::ConvertRelativePathToFull(UPlayLog::Folder(TEXT("Reports"))));
}
