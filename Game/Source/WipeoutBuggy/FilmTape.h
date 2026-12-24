#pragma once

#include "CoreMinimal.h"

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
	FString File, FFmpeg;
	FILE* Pipe = nullptr;
	int32 Count = 0, Still = -1;
};
