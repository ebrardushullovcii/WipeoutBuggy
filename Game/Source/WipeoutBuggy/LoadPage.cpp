// The "Loading & memory" page of the F1 menu: how long this level took, what came for the round and what lies in memory now.
#include "FreshShadows.h"
#include "HAL/PlatformMemory.h"
#include "FirstLook.h"
#include "LoadBook.h"
#include "LowVramPool.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundArt.h"
#include "RoundGame.h"
#include "RoundPreload.h"
#include "Settle.h"
#include "ShaderPrep.h"
#include "SoundBoard.h"
#include "SpeedSwitches.h"
#include "TuneMenu.h"
#include "TunePanel.h"

namespace LoadPage
{
	static FLoadBook::FVisit Counted;

	/** It is on the page "What costs speed" too. */
	static FSpeedSwitch* Switch() { return FSpeedSwitches::All().FindByPredicate([](const FSpeedSwitch& Sw) { return Sw.Key == "LoadBeforeStart"; }); }

	static FTunePageMaker Page(TEXT("Loading & memory"), 51, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Choice(TEXT("What a round loads (from the next map on)"), "LoadHow",
			[] { return TArray<FString>{ TEXT("When it first shows"), TEXT("All there is, before the round"), TEXT("Only this round's, in the background") }; },
			[] { return (int32)RoundPreload::How; }, [](int32 To) { RoundPreload::How = (RoundPreload::EHow)FMath::Clamp(To, 0, 2); }).EveryCar();
		P.Choice(TEXT("When they come (from the next map on)"), "LoadBeforeStart",
			[] { TArray<FString> Out; if (const FSpeedSwitch* Sw = Switch()) for (const FSpeedSwitch::FChoice& C : Sw->Choices) Out.Add(C.Text); return Out; },
			[] { const FSpeedSwitch* Sw = Switch(); return Sw ? Sw->Now : 0; }, [](int32 To) { if (FSpeedSwitch* Sw = Switch()) FSpeedSwitches::Set(*Sw, To); }).Starts(0).EveryCar();
		P.Number(TEXT("Time per picture for getting models ready"), TEXT(" ms"), "LoadPoolMs", .1, .1, 5, 1, [] { return double(FRoundArt::PoolMs); }, [](double V) { FRoundArt::PoolMs = float(V); }).EveryCar();

		P.Switch(TEXT("The loading screen stays until the pictures run smoothly"), "SettleOn", [] { return FSettle::bOn; }, [](bool b) { FSettle::bOn = b; }).EveryCar();
		P.Number(TEXT("So long without a picture over 33 ms"), TEXT(" s"), "SettleSmooth", .05, 0, 2, 2, [] { return double(FSettle::SmoothFor); }, [](double V) { FSettle::SmoothFor = float(V); }).EveryCar();
		P.Number(TEXT("But never longer than"), TEXT(" s"), "SettleMost", .25, 0, 5, 2, [] { return double(FSettle::Most); }, [](double V) { FSettle::Most = float(V); }).EveryCar();
		P.Switch(TEXT("Behind it, shadows are drawn afresh once the level has swapped its pieces"), "FreshShadowsAtStart", [] { return FFreshShadows::bAtStart; }, [](bool b) { FFreshShadows::bAtStart = b; }).EveryCar();
		P.Switch(TEXT("The car, its weapons and the view get their sharp pictures behind the loading screen, not after it"), "FirstLookOn", [] { return FFirstLook::bOn; }, [](bool b) { FFirstLook::bOn = b; }).EveryCar();
		P.Switch(TEXT("Merged towers have sharp signs from the first moment: their pictures come as soon as two towers can become one"), "FirstLookMerged", [] { return FFirstLook::bMerged; }, [](bool b) { FFirstLook::bMerged = b; }).Starts(1).EveryCar();
		P.Number(TEXT("The loading screen waits for them at most"), TEXT(" s"), "FirstLookMost", .25, 0, 5, 2, [] { return double(FFirstLook::MostSeconds); }, [](double V) { FFirstLook::MostSeconds = float(V); }).EveryCar();

		P.Switch(TEXT("The loading screen stays until the graphics card has all shaders, and a race waits for them too"), "ShaderPrepOn", [] { return FShaderPrep::bOn; }, [](bool b) { FShaderPrep::bOn = b; }).EveryCar();
		P.Switch(TEXT("Also prepare shaders for every crowd outfit and distance on the next map"), "ShaderPrepCrowd", [] { return FShaderPrep::bCrowd; }, [](bool b) { FShaderPrep::bCrowd = b; }).Starts(0).EveryCar();
		P.Number(TEXT("But never longer than"), TEXT(" s"), "ShaderPrepMost", 5, 0, 120, 0, [] { return double(FShaderPrep::MostSeconds); }, [](double V) { FShaderPrep::MostSeconds = float(V); }).EveryCar();

		const auto Show = [&P](const TCHAR* Name, const TCHAR* Unit, int32 Digits, TFunction<double()> Get) { P.Number(Name, Unit, NAME_None, 1, 0, 1e6, Digits, MoveTemp(Get), [](double) {}).OnlyShown(); };
		Show(TEXT("This level opened in"), TEXT(" s"), 1, [] { return FLoadBook::Now().Open / 1000.0; });
		Show(TEXT("The loading screen stayed for so long after that"), TEXT(" s"), 2, [] { return double(FSettle::LastSeconds); });
		Show(TEXT("Before that it waited for shaders for"), TEXT(" s"), 2, [] { return double(FShaderPrep::LastSeconds); });
		Show(TEXT("The most shaders on their way at once"), TEXT(""), 0, [] { return double(FShaderPrep::LastMost); });
		Show(TEXT("Shaders on their way now"), TEXT(""), 0, [] { return double(FShaderPrep::Left()); });
		Show(TEXT("Shaders that held up a picture by over 20 ms since then"), TEXT(""), 0, [] { return double(FShaderPrep::Late()); });
		Show(TEXT("The longest picture behind it"), TEXT(" ms"), 0, [] { return double(FSettle::LastLongest); });
		Show(TEXT("The sharp pictures took so long behind it"), TEXT(" ms"), 0, [] { return double(FFirstLook::LastMs); });
		Show(TEXT("Pictures that were still on their way when it stopped waiting"), TEXT(""), 0, [] { return double(FFirstLook::LastLeft); });
		Show(TEXT("Longest picture since then"), TEXT(" ms"), 0, [] { return FLoadBook::Now().Longest; });
		Show(TEXT("Pictures over 33 ms since then"), TEXT(""), 0, [] { return double(FLoadBook::Now().Slow); });
		Show(TEXT("Models and pictures for this round"), TEXT(""), 0, [] { return double(FRoundArt::LastCount); });
		Show(TEXT("Still on their way"), TEXT(""), 0, [] { return double(FRoundArt::Left()); });
		Show(TEXT("All of them were here after"), TEXT(" s"), 1, [] { return double(FRoundArt::LastSeconds); });
		Show(TEXT("Files the game stopped and waited for since then"), TEXT(""), 0, [] { return double(FLoadBook::Now().Waited.Num()); });
		Show(TEXT("Memory the game uses"), TEXT(" MB"), 0, [] { return FPlatformMemory::GetStats().UsedPhysical / 1048576.0; });
		P.Action(TEXT("Graphics card memory & texture cap"), [] {}, [] { return FLowVramPool::StatusText(); }).OnlyShown();
		P.Choice(TEXT("Texture pool cap for small cards"), "LowVramCapMode",
			[] { return TArray<FString>{ TEXT("Auto by card memory"), TEXT("Off (never cap)"), TEXT("Pretend 4 GB card"), TEXT("Pretend 8 GB shared laptop"), TEXT("Pretend 16 GB shared laptop") }; },
			[] { return int32(FLowVramPool::Mode()); },
			[](int32 To) { FLowVramPool::SetMode(FLowVramPool::EMode(FMath::Clamp(To, 0, 4))); }).Starts(0).EveryCar();
		P.Number(TEXT("Texture pool cap override (0 = auto)"), TEXT(" MB"), "LowVramPoolMB", 50, 0, 1400, 0,
			[] { return double(FLowVramPool::OverridePoolMB()); },
			[](double V) { FLowVramPool::SetOverridePoolMB(FMath::RoundToInt(V)); }).Starts(0).EveryCar();

		UTunePanel* Me = &Panel;
		P.Action(TEXT("Count what lies in memory"), [Me]
		{
			FLoadBook::Count(Counted);
			Counted.Folders.ValueSort([](const FLoadBook::FFolder& A, const FLoadBook::FFolder& B) { return A.Mb > B.Mb; });
			TArray<FString> Lines;
			for (const TPair<FString, FLoadBook::FFolder>& F : Counted.Folders) Lines.Add(FString::Printf(TEXT("%7.1f MB in %4d %s"), F.Value.Mb, F.Value.Count, *F.Key));
			for (int32 i = 0; i < FMath::Min(40, Counted.Biggest.Num()); ++i) Lines.Add(FString::Printf(TEXT("%7.1f MB %s"), Counted.Biggest[i].Value, *Counted.Biggest[i].Key));
			for (const FString& Line : Lines) UE_LOG(LogTemp, Display, TEXT("Memory: %s"), *Line);
			const bool bSaved = FFileHelper::SaveStringArrayToFile(Lines, *(FPaths::ProjectSavedDir() / TEXT("Logs/Memory.txt")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
			Me->Say(FString::Printf(TEXT("%.0f MB of art, %d parts. %s"), Counted.Total(), Counted.Components, bSaved ? TEXT("See Saved/Logs/Memory.txt") : TEXT("Could not save the list.")));
		}, [] { return Counted.Folders.Num() ? FString::Printf(TEXT("%.0f MB"), Counted.Total()) : FString(); });
	});
}
