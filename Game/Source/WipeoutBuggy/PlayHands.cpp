// -Hands=<folder>: somebody plays from outside, with the real mouse and keys, as slowly as they like. The game stands still until <folder>/do comes, does its lines one after the other, writes <folder>/done and waits again.
// Lines: move X Y (pixels), click [right], press KEY, release KEY, tap KEY, wait SECONDS (of the game), shot FILE, quit. Start it with -benchmark -UseFixedTimeStep -FPS=20.
#ifndef WB_HARNESS // Slate and its windows are only in Unreal

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Framework/Application/SlateApplication.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "UnrealClient.h"
#include "Widgets/SWindow.h"

// Only for tests: a game for players never listens to a folder. The stand-in for Unreal has no window to click in.
#if !UE_BUILD_SHIPPING && !defined(WB_HARNESS)
namespace PlayHandsLocal
{
	FString Folder;
	TArray<FString> Todo;
	float Rest = 0;
	int Frames = 0;
	bool bBusy = false;
	FVector2D Mouse(300, 300);
	TSet<FKey> Down;

	TSharedPtr<SWindow> Window() { return GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWindow() : nullptr; }
	FVector2D At() { const auto W = Window(); return (W ? FVector2D(W->GetClientRectInScreen().GetTopLeft()) : FVector2D::ZeroVector) + Mouse; }
	void Move(FVector2D To)
	{
		const FVector2D Was = At();
		Mouse = To;
		FSlateApplication::Get().SetCursorPos(At());
		FSlateApplication::Get().ProcessMouseMoveEvent(FPointerEvent(0, 0, At(), Was, Down, FKey(), 0, FModifierKeysState()));
	}
	void Button(const FKey& K, bool bDown)
	{
		if (bDown) Down.Add(K); else Down.Remove(K);
		const FPointerEvent E(0, 0, At(), At(), Down, K, 0, FModifierKeysState());
		if (!bDown) FSlateApplication::Get().ProcessMouseButtonUpEvent(E);
		else if (const auto W = Window()) FSlateApplication::Get().ProcessMouseButtonDownEvent(W->GetNativeWindow(), E);
	}
	void Key(const FKey& K, bool bDown)
	{
		const FKeyEvent E(K, FModifierKeysState(), 0, false, 0, 0);
		if (bDown) FSlateApplication::Get().ProcessKeyDownEvent(E); else FSlateApplication::Get().ProcessKeyUpEvent(E);
	}
	bool Tick(float)
	{
		if (!GEngine || !GEngine->GameViewport || !Window() || ++Frames < 30) return true;
		const float Dt = FApp::GetDeltaTime();
		if (Rest > 0) { Rest -= Dt; return true; }
		while (Todo.Num())
		{
			const FString Line = Todo[0].TrimStartAndEnd(); Todo.RemoveAt(0);
			TArray<FString> W; Line.ParseIntoArrayWS(W);
			if (!W.Num()) continue;
			const FString& A = W[0];
			if (A == TEXT("move") && W.Num() > 2) { Move({ FCString::Atod(*W[1]), FCString::Atod(*W[2]) }); Rest = .01f; return true; }
			if (A == TEXT("click")) { const bool bRight = W.Num() > 1; Button(bRight ? EKeys::RightMouseButton : EKeys::LeftMouseButton, true); Todo.Insert(bRight ? TEXT("letgo right") : TEXT("letgo"), 0); Rest = .06f; return true; }
			if (A == TEXT("letgo")) { Button(W.Num() > 1 ? EKeys::RightMouseButton : EKeys::LeftMouseButton, false); Rest = .06f; return true; }
			if (A == TEXT("press") && W.Num() > 1) { Key(FKey(*W[1]), true); continue; }
			if (A == TEXT("release") && W.Num() > 1) { Key(FKey(*W[1]), false); continue; }
			if (A == TEXT("tap") && W.Num() > 1) { Key(FKey(*W[1]), true); Todo.Insert(TEXT("release ") + W[1], 0); Rest = .08f; return true; }
			if (A == TEXT("wait") && W.Num() > 1) { Rest = FCString::Atof(*W[1]); return true; }
			if (A == TEXT("shot") && W.Num() > 1) { FScreenshotRequest::RequestScreenshot(W[1], true, false); Rest = .12f; return true; }
			// Without the world the game runs many times as fast, and the signs still show.
			if (A == TEXT("world") && W.Num() > 1) { if (GEngine && GEngine->GameViewport) GEngine->GameViewport->bDisableWorldRendering = W[1] == TEXT("0"); return true; }
			if (A == TEXT("do") && W.Num() > 1) { if (GEngine && GEngine->GameViewport) GEngine->Exec(GEngine->GameViewport->GetWorld(), *Line.Mid(3)); return true; }
			if (A == TEXT("quit")) { FPlatformMisc::RequestExit(false); return false; }
			UE_LOG(LogTemp, Display, TEXT("HANDS: what is \"%s\"?"), *A);
		}
		if (bBusy) { bBusy = false; FFileHelper::SaveStringToFile(TEXT("ok"), *(Folder / TEXT("done"))); }
		const FString File = Folder / TEXT("do");
		for (int I = 0; I < 20 && !IFileManager::Get().FileExists(*File); ++I) FPlatformProcess::Sleep(.05f);
		if (!IFileManager::Get().FileExists(*File)) return true;
		FFileHelper::LoadFileToStringArray(Todo, *File); IFileManager::Get().Delete(*File); bBusy = true;
		return true;
	}
	static FDelayedAutoRegisterHelper Start(EDelayedRegisterRunPhase::EndOfEngineInit, []
	{
		if (FParse::Value(FCommandLine::Get(), TEXT("Hands="), Folder) && !Folder.IsEmpty()) FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&Tick));
	});
}
#endif
#endif
