// Makes the zip that a friend sends after F3 (ProblemZip.h), out of files full of names and folder paths.
// harness/problem_zip.py writes those files and then looks into the zip. Run with: python3 harness/harness.py problemzip
#include "Dom/JsonObject.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "ProblemZip.h"
#include "Problems.h"
#include <cstdio>
#include <string>

int TestProblemZip(const std::string& Place)
{
	const FString In = FString(Place.c_str());
	FCommandLine::Set(*(FString(TEXT("-ProfileDir=\"")) + In + TEXT("\"")));
	FProblemZip::FParts P;
	P.Problem = In / TEXT("problem");
	P.Round = In / TEXT("round.jsonl");
	P.Settings = In / TEXT("Settings.json");
	P.Log = In / TEXT("game.log");
	P.Crashes = In / TEXT("Crashes");
	P.Computer = FProblemZip::Facts();
	// The second one has a space and letters that aren't English, the way FProblemZip::ForFriend would list her: whole, and each longer piece.
	P.People = { TEXT("Jo Miller"), TEXT("JoMiller"), TEXT("Max"), TEXT("\u00c5sa M\u00fcller"), TEXT("M\u00fcller") };
	P.Machine = TEXT("DESKTOP-4F2K9QX");
	if (FProblemZip::On()) { std::puts("The zip is on without anybody asking for it"); return 1; }
	if (!FProblemZip::Make(P, In / TEXT("out/All of it.zip"))) { std::puts("The zip couldn't be made"); return 1; }
	// A zip of nothing, and one that can't be written.
	if (FProblemZip::Make(FProblemZip::FParts(), In / TEXT("out/Nothing.zip"))) { std::puts("There's a zip of nothing"); return 1; }
	if (FProblemZip::Make(P, In / TEXT("game.log/Nowhere.zip"))) { std::puts("It says it wrote a zip where none can be"); return 1; }
	// A regular file in place of the desktop forces every quick report into Saved/Reports.
	FCommandLine::Set(*(FString(TEXT("-ProfileDir=\"")) + In + TEXT("\" -ReportTo=\"") + In + TEXT("/game.log\"")));
	TArray<FString> Folders;
	for (int32 i = 1; i <= 4; ++i) Folders.Add(FProblems::Report(nullptr, TEXT("Problem"), FString::FromInt(i)));
	for (const FString& Folder : Folders)
	{
		bool bElsewhere = false;
		if (FProblemZip::ForFriend(Folder, bElsewhere).IsEmpty() || !bElsewhere) { std::puts("A quick report did not reach the fallback folder"); return 1; }
	}
	// Line by line, so the script can say which one went wrong.
	FString Lines;
	FFileHelper::LoadFileToString(Lines, *(In / TEXT("lines.txt")));
	TArray<FString> All;
	Lines.ParseIntoArrayLines(All);
	FString Out;
	for (const FString& One : All) Out += FProblemZip::Clean(One, P, false) + TEXT("\n") + FProblemZip::Clean(One, P, true) + TEXT("\n");
	return FFileHelper::SaveStringToFile(Out, *(In / TEXT("out/lines.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM) ? 0 : 1;
}
