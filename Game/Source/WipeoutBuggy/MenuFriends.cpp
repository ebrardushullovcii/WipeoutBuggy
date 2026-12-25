// -MenuTest=f3twice: F3 pressed twice within one picture, the way a nervous finger does it. The game has to go on, and every problem zip has to be whole.
// With -ReportTo=<empty folder> the zips for friends land there instead of on the desktop. The plain F3 is in -MenuTest=kept.
// It also checks that F1 and F2 do nothing once they are off, as in the friends' copy.
#include "MenuTest.h"
#include "Crowd.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/FileManager.h"
#include "InputCoreTypes.h"
#include "MenuScreens.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "PlayLog.h"
#include "ProblemZip.h"
#include "Problems.h"
#include "RoundGame.h"
#include "TunePanel.h"

static int32 CountZips(const FString& In)
{
	TArray<FString> Zips;
	if (!In.IsEmpty()) IFileManager::Get().FindFiles(Zips, *(In / TEXT("*.zip")), true, false);
	return Zips.Num();
}

void AMenuTest::FillFriends()
{
	// Real keys, as in -MenuTest=kept.
	const auto Tap = [](const FKey& K, uint32 Letter = 0) { const FKeyEvent E(K, FModifierKeysState(), 0, false, Letter, 0); FSlateApplication::Get().ProcessKeyDownEvent(E); FSlateApplication::Get().ProcessKeyUpEvent(E); };
	FString ZipTo;
	if (FParse::Value(FCommandLine::Get(), TEXT("ReportTo="), ZipTo)) FProblemZip::On() = true;
	const auto F1 = [this] { return GetGameInstance()->GetSubsystem<UTunePanel>(); };
	const TSharedRef<int32> Setup = MakeShared<int32>(0);
	const TSharedRef<bool> Right = MakeShared<bool>(false);
	const TSharedRef<int32> Before = MakeShared<int32>(0), ZipsWere = MakeShared<int32>(0);
	Stops = {
		{ TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); Round->bEndlessHealth = true; }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("playing"), 3.f, [this] { Round->StartWave(); Round->SkipQueue(); Round->LandSurfers(25); }, [this] { return Round->Crowd()->Alive() > 15; }, false },
		{ TEXT("f3_f3"), 1.5f, [Tap, Before] { FProblems::LookAgain(); *Before = FProblems::Moments().Num(); Tap(EKeys::F3); Tap(EKeys::F3); }, [this, Before]
		{
			UE_LOG(LogTemp, Display, TEXT("MENU: F3 twice in one picture kept %d moments. The world stands still: %d"), FProblems::Moments().Num() - *Before, GetWorld()->IsPaused());
			return FProblems::Moments().Num() > *Before;
		} },
		// A word and Enter for the question, and one more Enter in case the second F3 asked again.
		{ TEXT("answered"), 2.f, [this, Tap] { Then([Tap] { Tap(EKeys::A, TEXT('a')); }); Then([Tap] { Tap(EKeys::Enter); }); Then([Tap] { Tap(EKeys::Enter); }); }, [this, ZipTo]
		{
			TArray<FString> Zips;
			if (!ZipTo.IsEmpty()) IFileManager::Get().FindFiles(Zips, *(ZipTo / TEXT("*.zip")), true, false);
			bool bWhole = true;
			for (const FString& Zip : Zips) bWhole &= IFileManager::Get().FileSize(*(ZipTo / Zip)) > 50000;
			UE_LOG(LogTemp, Display, TEXT("MENU: after the answer the world stands still: %d, and there are %d zips"), GetWorld()->IsPaused(), Zips.Num());
			return !GetWorld()->IsPaused() && bWhole && (ZipTo.IsEmpty() || Zips.Num() >= 1);
		} },
		// Without the question a second F3 comes while the first zip still waits for its picture. Both have to be there in the end.
		{ TEXT("quick"), .15f, [Tap, ZipTo, ZipsWere] { FProblems::bAsks = false; *ZipsWere = CountZips(ZipTo); Tap(EKeys::F3); }, nullptr, false },
		{ TEXT("quicker"), 6.f, [Tap] { Tap(EKeys::F3); }, [ZipTo, ZipsWere]
		{
			FProblems::bAsks = true;
			UE_LOG(LogTemp, Display, TEXT("MENU: two quick ones made %d zips"), CountZips(ZipTo) - *ZipsWere);
			return ZipTo.IsEmpty() || CountZips(ZipTo) == *ZipsWere + 2;
		} },
		// In the friends' copy F1 and F2 do nothing. Here they're switched off by hand, and the first stop looks at what this copy really has.
		{ TEXT("no_f1"), 1.f, [F1, Tap, Setup, Right]
		{
			*Setup = F1()->PickedSetup();
			*Right = UTunePanel::KeysOn() == (!UPlayLog::ForFriends() || FParse::Param(FCommandLine::Get(), TEXT("F1")));
			UE_LOG(LogTemp, Display, TEXT("MENU: friends' copy %d, F1 and F2 work %d"), UPlayLog::ForFriends(), UTunePanel::KeysOn());
			UTunePanel::KeysOn() = false;
			Tap(EKeys::F1); Tap(EKeys::F2);
		}, [F1, Setup, Right] { return *Right && !F1()->IsOpen() && F1()->PickedSetup() == *Setup; } },
		{ TEXT("f1_again"), 1.f, [Tap] { UTunePanel::KeysOn() = true; Tap(EKeys::F1); }, [F1] { return F1()->IsOpen(); }, false },
		{ TEXT("f1_closed"), .5f, [Tap] { Tap(EKeys::F1); }, [F1] { return !F1()->IsOpen(); }, false },
		{ TEXT("goes_on"), 3.f, [] {}, [this] { return !GetWorld()->IsPaused() && Round->Crowd()->Alive() > 0; }, false } };
}
