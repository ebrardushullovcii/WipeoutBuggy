#include "FilmTape.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "SeatMasks.h"
#include "Framework/Application/SlateApplication.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Widgets/SViewport.h"
#if PLATFORM_MAC
#include "RHI.h"
#include "RHICommandList.h"
#include "Rendering/SlateRenderer.h"
#include "RenderingThread.h"
#include "Slate/SlateViewportProvider.h"
#include "Widgets/SWindow.h"
#endif
#include <stdio.h>

void FFilmTape::OpenPipe(int32 Width, int32 Height)
{
	const TCHAR* Format = Colour.Equals(TEXT("full"), ESearchCase::IgnoreCase) ? TEXT("yuv444p") : TEXT("yuv420p");
	// Colours are written the way players read an HD film (BT.709) and the film says so. Without that, players guess, and greens and reds come out a little off.
	const FString Coding = FString::Printf(TEXT("-vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf %d -pix_fmt %s -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv"), Crf, Format);
#if PLATFORM_WINDOWS
	const FString Command = FString::Printf(TEXT("\"\"%s\" -y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r %d -i - %s \"%s\"\""), *FFmpeg, Width, Height, Rate, *Coding, *File);
	Pipe = _wpopen(*Command, L"wb");
#else
	// The Mac and Linux film the same way, for comparison films from there.
	const FString Command = FString::Printf(TEXT("\"%s\" -y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r %d -i - %s \"%s\""), *FFmpeg, Width, Height, Rate, *Coding, *File);
	Pipe = popen(TCHAR_TO_UTF8(*Command), "w");
#endif
	if (!Pipe) { UE_LOG(LogTemp, Error, TEXT("Cannot start %s"), *FFmpeg); bPipeFailed = true; return; }
	PipeW = Width;
	PipeH = Height;
}

void FFilmTape::WriteFrame(const TArray<FColor>& Pixels, int32 Width, int32 Height)
{
	if (bPipeFailed || Pixels.Num() != Width * Height) return;
	if (!Pipe) OpenPipe(Width, Height);
	if (!Pipe || Width != PipeW || Height != PipeH) return;
	fwrite(Pixels.GetData(), sizeof(FColor), Pixels.Num(), Pipe);
	if (Count++ == Still)
		FFileHelper::CreateBitmap(*(FPaths::ChangeExtension(File, TEXT("")) + TEXT(".still.bmp")), Width, Height, Pixels.GetData());
}

#if PLATFORM_MAC
void FFilmTape::CaptureBackBuffer(SWindow& Window, ISlateViewportProvider& Provider)
{
	check(IsInRenderingThread());
	if (&Window != TargetWindow || RenderPending <= 0) return;
	--RenderPending;
	FRHITexture* BackBuffer = Provider.GetBackBufferResource();
	if (!BackBuffer) return;
	const FIntPoint Dim = BackBuffer->GetSizeXY();
	if (Dim.X <= 0 || Dim.Y <= 0) return;
	TArray<FColor> Pixels;
	FRHICommandListImmediate::Get().ReadSurfaceData(BackBuffer, FIntRect(0, 0, Dim.X, Dim.Y), Pixels, FReadSurfaceDataFlags());
	WriteFrame(Pixels, Dim.X, Dim.Y);
}
#endif

void FFilmTape::Frame(UWorld* World)
{
	if (File.IsEmpty()) return;
	UGameViewportClient* View = World ? World->GetGameViewport() : nullptr;
	const TSharedPtr<SViewport> Screen = View ? View->GetGameViewportWidget() : nullptr;
	if (!Screen) return;
	if (FParse::Param(FCommandLine::Get(), TEXT("SeatMasks")) && Count % 15 == 0)
		SeatMasks::Sample(World, File, Count);

#if PLATFORM_MAC
	// On macOS Metal -RenderOffscreen, Slate's TakeScreenshot redraws Slate synchronously inside Tick before
	// RedrawViewports, cycling Metal drawables out of phase (frozen/black 3D frames). Capturing in
	// OnBackBufferReadyToPresent reads the finished 3D + HUD frame right before present.
	if (!BackBufferHandle.IsValid())
	{
		const TSharedPtr<SWindow> Win = FSlateApplication::Get().FindWidgetWindow(Screen.ToSharedRef());
		FSlateRenderer* Renderer = FSlateApplication::Get().GetRenderer();
		if (!Win || !Renderer) return;
		FlushRenderingCommands();
		Rate = FMath::Max(FMath::RoundToInt(1.0 / FMath::Max(FApp::GetFixedDeltaTime(), 0.001)), 1);
		Crf = 20;
		FParse::Value(FCommandLine::Get(), TEXT("FilmCrf="), Crf);
		Crf = FMath::Clamp(Crf, 0, 40);
		Colour.Reset();
		FParse::Value(FCommandLine::Get(), TEXT("FilmColour="), Colour);
		Still = -1;
		FParse::Value(FCommandLine::Get(), TEXT("FilmStill="), Still);
		Count = 0;
		RenderPending = 0;
		TargetWindow = Win.Get();
		BackBufferHandle = Renderer->OnBackBufferReadyToPresent().AddRaw(this, &FFilmTape::CaptureBackBuffer);
	}
	ENQUEUE_RENDER_COMMAND(FilmTape_Arm)([this](FRHICommandListImmediate&) { ++RenderPending; });
#else
	TArray<FColor> Pixels;
	FIntVector Size = FIntVector::ZeroValue;
	if (!FSlateApplication::Get().TakeScreenshot(Screen.ToSharedRef(), Pixels, Size) || Pixels.IsEmpty()) return;
	if (!Pipe)
	{
		Rate = FMath::Max(FMath::RoundToInt(1.0 / FMath::Max(FApp::GetFixedDeltaTime(), 0.001)), 1);
		// -FilmCrf=15 keeps more of the picture than the usual 20, for films that compare looks.
		Crf = 20;
		FParse::Value(FCommandLine::Get(), TEXT("FilmCrf="), Crf);
		Crf = FMath::Clamp(Crf, 0, 40);
		// -FilmColour=full keeps colour at the picture's full size (yuv444p). The usual video stores it at half the size, which every player shows.
		Colour.Reset();
		FParse::Value(FCommandLine::Get(), TEXT("FilmColour="), Colour);
		// -FilmStill=120 also saves the film's 120th picture as it left the game, next to the film as <film>.still.bmp. That's the real screenshot a film can be checked against.
		Still = -1;
		FParse::Value(FCommandLine::Get(), TEXT("FilmStill="), Still);
		Count = 0;
	}
	WriteFrame(Pixels, Size.X, Size.Y);
#endif
}

void FFilmTape::Stop()
{
#if PLATFORM_MAC
	if (BackBufferHandle.IsValid())
	{
		FlushRenderingCommands();
		if (FSlateApplication::IsInitialized() && FSlateApplication::Get().GetRenderer())
			FSlateApplication::Get().GetRenderer()->OnBackBufferReadyToPresent().Remove(BackBufferHandle);
		BackBufferHandle.Reset();
		FlushRenderingCommands();
	}
	TargetWindow = nullptr;
	RenderPending = 0;
#endif
	if (Pipe)
	{
#if PLATFORM_WINDOWS
		_pclose(Pipe);
#else
		pclose(Pipe);
#endif
		Pipe = nullptr;
	}
	PipeW = PipeH = 0;
	bPipeFailed = false;
	File.Reset();
}
