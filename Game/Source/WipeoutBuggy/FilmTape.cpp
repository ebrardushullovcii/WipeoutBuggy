#include "FilmTape.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/App.h"
#include "Widgets/SViewport.h"

void FFilmTape::Frame(UWorld* World)
{
#if PLATFORM_WINDOWS
	UGameViewportClient* View = World ? World->GetGameViewport() : nullptr;
	const TSharedPtr<SViewport> Screen = View ? View->GetGameViewportWidget() : nullptr;
	TArray<FColor> Pixels;
	FIntVector Size = FIntVector::ZeroValue;
	if (File.IsEmpty() || !Screen || !FSlateApplication::Get().TakeScreenshot(Screen.ToSharedRef(), Pixels, Size) || Pixels.IsEmpty()) return;
	if (!Pipe)
	{
		const int32 Rate = FMath::Max(FMath::RoundToInt(1.0 / FMath::Max(FApp::GetFixedDeltaTime(), 0.001)), 1);
		const FString Command = FString::Printf(TEXT("\"\"%s\" -y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r %d -i - -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \"%s\"\""), *FFmpeg, Size.X, Size.Y, Rate, *File);
		Pipe = _wpopen(*Command, L"wb");
		if (!Pipe) { UE_LOG(LogTemp, Error, TEXT("Cannot start %s"), *FFmpeg); File.Reset(); return; }
	}
	fwrite(Pixels.GetData(), sizeof(FColor), Pixels.Num(), Pipe);
#endif
}

void FFilmTape::Stop()
{
#if PLATFORM_WINDOWS
	if (Pipe) { _pclose(Pipe); Pipe = nullptr; }
#endif
	File.Reset();
}
