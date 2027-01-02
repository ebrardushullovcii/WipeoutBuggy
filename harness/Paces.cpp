// Nobody counts pictures here: nothing is drawn. So the game's PaceTest.cpp, which asks the graphics card, stays out.
#include "PaceTest.h"

void FPaceTest::Start(UWorld*, const FString&, int32) {}
bool FPaceTest::IsRunning() { return false; }
void FPaceTest::Hide(UWorld*, bool) {}
void FPaceTest::Look(UWorld*, const FString&) {}
