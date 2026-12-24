#pragma once

#include "CoreMinimal.h"

class ISlateViewportProvider;
class SWindow;
class UWorld;

/** Films the game's screen, frame by frame, into a video file. Needs a fixed frame rate and ffmpeg. For tests. */
class FFilmTape
{
public:
	~FFilmTape() { Stop(); }
	bool IsOn() const { return !File.IsEmpty(); }
	void Start(const FString& InFile, const FString& InFFmpeg) { File = InFile; FFmpeg = InFFmpeg; }
	void Frame(UWorld* World);
	void Stop();

private:
	void OpenPipe(int32 Width, int32 Height);
	void WriteFrame(const TArray<FColor>& Pixels, int32 Width, int32 Height);
#if PLATFORM_MAC
	void CaptureBackBuffer(SWindow& Window, ISlateViewportProvider& Provider);
	FDelegateHandle BackBufferHandle;
	void* TargetWindow = nullptr;
	int32 RenderPending = 0;
#endif

	FString File, FFmpeg, Colour;
	FILE* Pipe = nullptr;
	int32 Count = 0, Still = -1, Rate = 60, Crf = 20, PipeW = 0, PipeH = 0;
	bool bPipeFailed = false;
};
