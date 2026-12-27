#pragma once

#include "CoreMinimal.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "UnrealClient.h"

/**
 * What the player holds down while a page opens and closes, for rounds and races.
 * Keys that drive count at once when the page is gone, as if they had just been pressed. Whatever happens only once, like building, the next wave or a throw, stays silent until the key was let go.
 */
struct FHeldKeys
{
	/** Every key, before anybody else gets it. True: it is what is left of a press on a page, and nobody else should hear of it. */
	bool Eats(const FInputKeyEventArgs& Args, bool bPage, bool bRace)
	{
		const FKey& K = Args.Key;
		if (K.IsAxis1D() || K.IsAxis2D() || K.IsMouseButton()) return false;
		if (Args.Event == IE_Released) { Down.Remove(K); Old.Remove(K); return false; }
		if (Args.Event == IE_Pressed) { Down.AddUnique(K); if (bPage) Old.AddUnique(K); else Old.Remove(K); return false; }
		return Args.Event == IE_Repeat && !bPage && Old.Contains(K) && !Drives(K, bRace);
	}

	/** Once per frame. The keys the car should get now, in the frame after a page closed. */
	TArray<FKey> HandOver(const APlayerController& Who, bool bPage, bool bRace)
	{
		TArray<FKey> Out;
		const bool bClosed = bWas && !bPage;
		bWas = bPage;
		if (!bClosed) return Out;
		// The window knows what is really down, and forgets it when somebody goes to another window. So nothing can get stuck.
		const UGameViewportClient* Client = Who.GetWorld() ? Who.GetWorld()->GetGameViewport() : nullptr;
		const FViewport* Window = Client ? Client->Viewport : nullptr;
		if (Window) Down.RemoveAll([Window](const FKey& K) { return !Window->KeyState(K); });
		Old = Down;
		for (const FKey& K : Down)
			// What chooses on a page may have closed this one with a short tap. It drives as soon as it repeats, or every tap on A would be a little boost.
			if (Drives(K, bRace) && !Chooses(K) && !Who.IsInputKeyDown(K)) Out.Add(K);
		return Out;
	}

private:
	static bool Chooses(const FKey& K) { return K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom || K == EKeys::Gamepad_FaceButton_Right; }
	static bool Drives(const FKey& K, bool bRace)
	{
		const EAct A = FGameSettings::Get().Holder(K, K.IsGamepadKey());
		if (A == EAct::Go || A == EAct::Brake || A == EAct::Left || A == EAct::Right || A == EAct::Boost || A == EAct::Drift) return true;
		// The second keys for driving, while nothing else has them. See ABuggyPawn::MapKeys.
		if (K == EKeys::Gamepad_RightShoulder) return A == EAct::Count || (bRace && !FGameSettings::InRace(A));
		return A == EAct::Count && (K == EKeys::Up || K == EKeys::Down || K == EKeys::Left || K == EKeys::Right || K == EKeys::RightShift || K == EKeys::Gamepad_FaceButton_Left);
	}

	/** Down right now, and those of them that were pressed on a page or before it. */
	TArray<FKey> Down, Old;
	bool bWas = false;
};
