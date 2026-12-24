#include "FilmTape.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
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
		// -FilmColour=full keeps colour at the picture's full size (yuv444p). The usual video stores it at half the size, which every player shows.
		FString Colour;
		FParse::Value(FCommandLine::Get(), TEXT("FilmColour="), Colour);
		const TCHAR* Format = Colour.Equals(TEXT("full"), ESearchCase::IgnoreCase) ? TEXT("yuv444p") : TEXT("yuv420p");
		// -FilmStill=120 also saves the film's 120th picture as it left the game, next to the film as <film>.still.bmp. That's the real screenshot a film can be checked against.
		Still = -1;
		FParse::Value(FCommandLine::Get(), TEXT("FilmStill="), Still);
		Count = 0;
		// Colours are written the way players read an HD film (BT.709) and the film says so. Without that, players guess, and greens and reds come out a little off.
		const FString Coding = FString::Printf(TEXT("-vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf %d -pix_fmt %s -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"), Crf, Format);
#if PLATFORM_WINDOWS
		const FString Command = FString::Printf(TEXT("\"\"%s\" -y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r %d -i - %s \"%s\"\""), *FFmpeg, Size.X, Size.Y, Rate, *Coding, *File);
		Pipe = _wpopen(*Command, L"wb");
#else
		// The Mac and Linux film the same way, for comparison films from there.
		const FString Command = FString::Printf(TEXT("\"%s\" -y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r %d -i - %s \"%s\""), *FFmpeg, Size.X, Size.Y, Rate, *Coding, *File);
		Pipe = popen(TCHAR_TO_UTF8(*Command), "w");
#endif
		if (!Pipe) { UE_LOG(LogTemp, Error, TEXT("Cannot start %s"), *FFmpeg); File.Reset(); return; }
	}
	fwrite(Pixels.GetData(), sizeof(FColor), Pixels.Num(), Pipe);
	if (Count++ == Still && Pixels.Num() == Size.X * Size.Y)
		FFileHelper::CreateBitmap(*(FPaths::ChangeExtension(File, TEXT("")) + TEXT(".still.bmp")), Size.X, Size.Y, Pixels.GetData());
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
