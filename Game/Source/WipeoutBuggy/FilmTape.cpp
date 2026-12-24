#include "FilmTape.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Widgets/SViewport.h"
#include <stdio.h>

void FFilmTape::Frame(UWorld* World)
{
	UGameViewportClient* View = World ? World->GetGameViewport() : nullptr;
	const TSharedPtr<SViewport> Screen = View ? View->GetGameViewportWidget() : nullptr;
	TArray<FColor> Pixels;
	FIntVector Size = FIntVector::ZeroValue;
	if (File.IsEmpty() || !Screen || !FSlateApplication::Get().TakeScreenshot(Screen.ToSharedRef(), Pixels, Size) || Pixels.IsEmpty()) return;
	if (!Pipe)
	{
		const int32 Rate = FMath::Max(FMath::RoundToInt(1.0 / FMath::Max(FApp::GetFixedDeltaTime(), 0.001)), 1);
		// -FilmCrf=15 keeps more of the picture than the usual 20, for films that compare looks.
		int32 Crf = 20;
		FParse::Value(FCommandLine::Get(), TEXT("FilmCrf="), Crf);
		Crf = FMath::Clamp(Crf, 0, 40);
#if PLATFORM_WINDOWS
		const FString Command = FString::Printf(TEXT("\"\"%s\" -y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r %d -i - -c:v libx264 -preset veryfast -crf %d -pix_fmt yuv420p \"%s\"\""), *FFmpeg, Size.X, Size.Y, Rate, Crf, *File);
		Pipe = _wpopen(*Command, L"wb");
#else
		// The Mac and Linux film the same way, for comparison films from there.
		const FString Command = FString::Printf(TEXT("\"%s\" -y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r %d -i - -c:v libx264 -preset veryfast -crf %d -pix_fmt yuv420p \"%s\""), *FFmpeg, Size.X, Size.Y, Rate, Crf, *File);
		Pipe = popen(TCHAR_TO_UTF8(*Command), "w");
#endif
		if (!Pipe) { UE_LOG(LogTemp, Error, TEXT("Cannot start %s"), *FFmpeg); File.Reset(); return; }
	}
	fwrite(Pixels.GetData(), sizeof(FColor), Pixels.Num(), Pipe);
}

void FFilmTape::Stop()
{
	if (Pipe)
	{
#if PLATFORM_WINDOWS
		_pclose(Pipe);
#else
		pclose(Pipe);
#endif
		Pipe = nullptr;
	}
	File.Reset();
}
