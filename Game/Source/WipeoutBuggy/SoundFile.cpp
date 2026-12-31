#include "SoundFile.h"
#include "HAL/PlatformTime.h"

#if defined(WB_HARNESS)

void FSoundFile::Begin() {}
bool FSoundFile::IsCapturing() { return false; }
double FSoundFile::Clock() { return FPlatformTime::Seconds(); }

#else

#include "Audio.h"
#include "AudioDevice.h"
#include "AudioDeviceManager.h"
#include "AudioMixerDevice.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "HAL/PlatformMisc.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "SoundBoard.h"

DEFINE_LOG_CATEGORY_STATIC(LogSoundFile, Display, All);

namespace SoundFile
{
	enum class EStep : uint8 { Off, Waits, Records, Done };
	EStep Step = EStep::Off;
	FString File;
	float From = 5.f, Seconds = 15.f;
	bool bQuit = false;
	/** Seconds of play so far, then seconds of recording. */
	double Played = 0., Taped = 0.;
	TArray<TPair<float, FString>> Began;

	UWorld* World()
	{
		if (GEngine) for (const FWorldContext& C : GEngine->GetWorldContexts()) if (UWorld* W = C.World(); W && W->IsGameWorld() && W->HasBegunPlay()) return W;
		return nullptr;
	}

	Audio::FMixerDevice* Mixer()
	{
		FAudioDevice* Main = GEngine ? GEngine->GetMainAudioDeviceRaw() : nullptr;
		return Main && Main->IsNonRealtime() ? static_cast<Audio::FMixerDevice*>(Main) : nullptr;
	}

	/** Shipping has no log, so the note beside the file says it too. */
	void Note(const FString& Text)
	{
		UE_LOG(LogSoundFile, Display, TEXT("SoundFile: %s"), *Text);
		FFileHelper::SaveStringToFile(Text + TEXT("\n"), *FPaths::ChangeExtension(File, TEXT("json")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM);
	}

	void End()
	{
		if (Step == EStep::Off || Step == EStep::Done) return;
		const bool bBegan = Step == EStep::Records;
		Step = EStep::Done;
		Audio::FMixerDevice* M = Mixer();
		if (!M || !bBegan) { Note(M ? TEXT("{\"error\":\"the game ended before SoundFrom\"}") : TEXT("{\"error\":\"the game has no sound of its own to record\"}")); return; }
		float Wide = 0.f, Rate = 0.f;
		const Audio::FAlignedFloatBuffer& Mix = M->StopRecording(nullptr, Wide, Rate);
		const int32 Channels = FMath::Max(FMath::RoundToInt(Wide), 1), Hz = FMath::RoundToInt(Rate);
		const int32 Frames = FMath::Min(Mix.Num() / Channels, FMath::RoundToInt(Seconds * Rate));
		if (Frames <= 0 || Hz <= 0) { Note(TEXT("{\"error\":\"nothing was rendered\"}")); return; }
		// Otherwise every sound in the file would sit at another time than in the list, and a busy fight would sound calm.
		const double Heard = double(Mix.Num() / Channels) / Hz;
		if (FMath::Abs(Heard - Taped) > FMath::Max(.25, Taped * .05)) { Note(FString::Printf(TEXT("{\"error\":\"%.2f seconds of sound for %.2f seconds of play\"}"), Heard, Taped)); return; }
		TArray<int16> Out;
		Out.SetNumUninitialized(Frames * Channels);
		double Sum = 0.;
		float Peak = 0.f;
		int32 Over = 0;
		for (int32 i = 0; i < Out.Num(); ++i)
		{
			const float V = Mix[i], Loud = FMath::Abs(V);
			Peak = FMath::Max(Peak, Loud); Sum += double(V) * V; Over += Loud > 1.f;
			Out[i] = int16(FMath::RoundToInt(FMath::Clamp(V, -1.f, 1.f) * 32767.f));
		}
		TArray<uint8> Wav;
		SerializeWaveFile(Wav, reinterpret_cast<const uint8*>(Out.GetData()), Out.Num() * int32(sizeof(int16)), Channels, Hz);
		if (!FFileHelper::SaveArrayToFile(Wav, *File)) { Note(TEXT("{\"error\":\"the file couldn't be written\"}")); return; }
		const auto Decibels = [](double Level) { return Level > 0.00001 ? 20. * FMath::LogX(10., Level) : -100.; };
		FString List;
		for (const TPair<float, FString>& B : Began) List += FString::Printf(TEXT("%s[%.2f,\"%s\"]"), List.IsEmpty() ? TEXT("") : TEXT(","), B.Key, *B.Value);
		Note(FString::Printf(TEXT("{\"seconds\":%.2f,\"rate\":%d,\"channels\":%d,\"peakDb\":%.1f,\"averageDb\":%.1f,\"cutOff\":%d,\"silent\":%s,\"began\":[%s]}"),
			double(Frames) / Hz, Hz, Channels, Decibels(Peak), Decibels(FMath::Sqrt(Sum / Out.Num())), Over, Peak > 0.001f ? TEXT("false") : TEXT("true"), *List));
	}

	bool Tick(float Dt)
	{
		if (Step == EStep::Waits)
		{
			UWorld* W = World();
			if (!W) return true;
			Played += Dt;
			if (Played < From) return true;
			Audio::FMixerDevice* M = Mixer();
			if (!M) { End(); }
			else
			{
				M->StartRecording(nullptr, Seconds + 1.f);
				Step = EStep::Records;
				UE_LOG(LogSoundFile, Display, TEXT("SoundFile: begins at %.4f of the game's clock"), FApp::GetCurrentTime());
				// Films without speakers use the same place, and theirs was first.
				if (!USoundBoard::Heard) USoundBoard::Heard = [](const FString& Name, const FVector*, float, float) { if (Step == EStep::Records) Began.Emplace(float(Taped), Name); };
				return true;
			}
		}
		else if (Step == EStep::Records)
		{
			// A little more than asked for, and End cuts it to length.
			Taped += Dt;
			if (Taped < Seconds + .25f) return true;
			End();
		}
		if (bQuit) FPlatformMisc::RequestExit(false, TEXT("SoundFile"));
		return false;
	}
}

namespace SoundFile
{
	/** Unreal's own way to render sound for a file and not for the speakers, and past what the tests bring along: with -nosound or -benchmark there would be nothing to record. */
	void AskForSound()
	{
		static bool bAsked = false;
		FString Line = FCommandLine::Get(), Given;
		if (bAsked || !FParse::Value(*Line, TEXT("SoundFile="), Given)) return;
		bAsked = true;
		Line += TEXT(" ");
		Line.ReplaceInline(TEXT(" -benchmark "), TEXT(" -UseFixedTimeStep "), ESearchCase::IgnoreCase);
		FCommandLine::Set(*(Line + TEXT("-DeterministicAudio -enablesound")));
	}

#if IS_MONOLITHIC
	// Unreal decides very early, and only once, whether there is sound at all. In the packed game this comes before that. The editor loads the game's code later, so there the command line has to be right.
	FDelayedAutoRegisterHelper Early(EDelayedRegisterRunPhase::StartOfEnginePreInit, [] { FCoreDelegates::OnOutputDevicesInit.AddStatic(&AskForSound); });
#endif
}

void FSoundFile::Begin()
{
	using namespace SoundFile;
	const TCHAR* Line = FCommandLine::Get();
	if (IsRunningCommandlet() || !FParse::Value(Line, TEXT("SoundFile="), File) || File.IsEmpty()) return;
	File = FPaths::ConvertRelativePathToFull(File);
	FParse::Value(Line, TEXT("SoundFrom="), From);
	FParse::Value(Line, TEXT("SoundSeconds="), Seconds);
	Seconds = FMath::Clamp(Seconds, .5f, 600.f);
	bQuit = FParse::Param(Line, TEXT("SoundQuit"));
	float Fps = 60.f; // Shipping doesn't read it by itself
	FParse::Value(Line, TEXT("FPS="), Fps);
	Step = EStep::Waits;
	if (!FApp::CanEverRenderAudio())
	{
		Step = EStep::Done;
		Note(TEXT("{\"error\":\"sound is off: in the editor's program leave out -benchmark, and -nosound needs -enablesound beside it\"}"));
		if (bQuit) FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([](float) { FPlatformMisc::RequestExit(false, TEXT("SoundFile")); return false; }));
		return;
	}
	AskForSound();
	const double Frame = 1. / FMath::Clamp(Fps, 10.f, 240.f);
	FApp::SetFixedDeltaTime(Frame);
	// Unreal looks at this once, when it opens the sound, and then renders that much with every frame. It would still say 1/30 there, which at 60 frames gave two seconds of sound for one of play.
	FApp::SetDeltaTime(Frame);
	FApp::SetUseFixedTimeStep(true);
	FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
	FCoreDelegates::OnEnginePreExit.AddStatic(&End);
}

bool FSoundFile::IsCapturing() { return SoundFile::Step == SoundFile::EStep::Waits || SoundFile::Step == SoundFile::EStep::Records; }
double FSoundFile::Clock() { return SoundFile::Step == SoundFile::EStep::Off ? FPlatformTime::Seconds() : FApp::GetCurrentTime(); }

#endif
