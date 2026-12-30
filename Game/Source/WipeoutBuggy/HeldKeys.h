#pragma once

#include "CoreMinimal.h"
#include "BuggySim.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameSettings.h"
#include "UnrealClient.h"

/**
 * What the player holds down while a page opens and closes, for rounds and races.
 * Keys that drive go on driving once the page is gone, until they are let go. Whatever happens only once, like building, the next wave or a throw, stays silent until its key was let go.
 *
 * The car gets these keys straight from here and not as presses for the engine. Opening and closing a page flushes the engine's keys, up to a frame later than the page goes,
 * and a press in the same frame as the flush cancels out with the release it sends (UPlayerInput::ProcessNonAxesKeys counts one against the other). Then the key is dead until it is let go.
 */
struct FHeldKeys
{
	/** Track the device that actually moved a stick or pressed a button. Releasing a spare pad is not a switch. */
	void NoteInput(const FInputKeyEventArgs& Args, bool& bPad)
	{
		const bool bPress = Args.Event == IE_Pressed || Args.Event == IE_DoubleClick;
		if (!Args.Key.IsGamepadKey()) { if (bPress) bPad = false; return; }
		if (!bPress && !(Args.Event == IE_Axis && FMath::Abs(Args.AmountDepressed) > .4f)) return;
		bPad = true;
		ActivePad = Args.InputDevice;
	}

	bool UsingPad(FInputDeviceId Id) const { return !ActivePad.IsValid() || !Id.IsValid() || ActivePad == Id; }

	/** After Alt+Tab, sleep or a disconnect, a release may never reach the game. */
	void Interrupt()
	{
		Down.Reset(); Old.Reset(); Driving.Reset();
	}

	bool Woke();

	/** Every key, before anybody else gets it. True: it is what is left of a press on a page, and nobody else should hear of it. */
	bool Eats(const FInputKeyEventArgs& Args, bool bPage, bool bRace)
	{
		const FKey& K = Args.Key;
		if (K.IsAxis1D() || K.IsAxis2D() || K.IsMouseButton()) return false;
		if (Args.Event == IE_Released) { Down.Remove(K); Old.Remove(K); return false; }
		if (Args.Event == IE_Pressed) { Down.AddUnique(K); Driving.Remove(K); if (bPage) Old.AddUnique(K); else Old.Remove(K); return false; }
		if (Args.Event != IE_Repeat || bPage || !Old.Contains(K)) return false;
		if (!Drives(K, bRace)) return true;
		Driving.AddUnique(K); // also those that choose on a page: whoever still holds one by now means it
		return false;
	}

	/** Once per frame: what those keys ask of the car. */
	FBuggyInput Step(const APlayerController& Who, bool bPage, bool bRace)
	{
		const bool bClosed = bWas && !bPage;
		bWas = bPage;
		if (bPage) { Driving.Reset(); return FBuggyInput(); }
		// The window knows what is really down, and forgets it when somebody goes to another window. So nothing can get stuck.
		const UGameViewportClient* Client = Who.GetWorld() ? Who.GetWorld()->GetGameViewport() : nullptr;
		const FViewport* Window = Client ? Client->Viewport : nullptr;
		if (bClosed)
		{
			UE_LOG(LogTemp, Display, TEXT("HELD: a page closed. Down since then or before: %s. The window says: %s"), *Names(Down), Window ? *Names(Down.FilterByPredicate([Window](const FKey& K) { return Window->KeyState(K); })) : TEXT("nothing, there is none"));
			if (Window) Down.RemoveAll([Window](const FKey& K) { return !Window->KeyState(K); });
			Old = Down;
			// What chooses on a page may have closed this one with a short tap. It drives as soon as it repeats, or every tap on A would be a little boost.
			for (const FKey& K : Down) if (Drives(K, bRace) && !Chooses(K)) Driving.AddUnique(K);
		}
		Driving.RemoveAll([this, Window](const FKey& K) { return !Down.Contains(K) || (Window && !Window->KeyState(K)); });
		if (Driving != Told) { UE_LOG(LogTemp, Display, TEXT("HELD: the car now gets from held keys: %s"), *Names(Driving)); Told = Driving; }
		FBuggyInput Out;
		for (const FKey& K : Driving) Add(Out, Who, K);
		Out.Throttle = FMath::Clamp(Out.Throttle, -1.f, 1.f);
		Out.Steer = FMath::Clamp(Out.Steer, -1.f, 1.f);
		return Out;
	}

private:
	static bool Chooses(const FKey& K) { return K == EKeys::Enter || K == EKeys::SpaceBar || K == EKeys::Gamepad_FaceButton_Bottom || K == EKeys::Gamepad_FaceButton_Right; }
	/** What a key does while driving: its own action, or as a second key while nothing else has it. See ABuggyPawn::MapKeys. Count when it doesn't drive. */
	static EAct ActOf(const FKey& K, bool bRace)
	{
		const EAct A = FGameSettings::Get().Holder(K, K.IsGamepadKey());
		if (A == EAct::Go || A == EAct::Brake || A == EAct::Left || A == EAct::Right || A == EAct::Boost || A == EAct::Drift) return A;
		if (K == EKeys::Gamepad_RightShoulder) return A == EAct::Count || (bRace && !FGameSettings::InRace(A)) ? EAct::Drift : EAct::Count;
		if (A != EAct::Count) return EAct::Count;
		return K == EKeys::Up ? EAct::Go : K == EKeys::Down ? EAct::Brake : K == EKeys::Left ? EAct::Left : K == EKeys::Right ? EAct::Right : K == EKeys::RightShift ? EAct::Boost : K == EKeys::Gamepad_FaceButton_Left ? EAct::Drift : EAct::Count;
	}
	static bool Drives(const FKey& K, bool bRace) { return ActOf(K, bRace) != EAct::Count; }
	/** Only for keys that drive, so the race makes no difference any more. */
	static void Add(FBuggyInput& To, const APlayerController& Who, const FKey& K)
	{
		const EAct A = ActOf(K, true);
		if (A == EAct::Go || A == EAct::Brake)
		{
			// A trigger says itself how far it is pulled. This only helps out until it does.
			const bool bRight = K == EKeys::Gamepad_RightTrigger, bLeft = K == EKeys::Gamepad_LeftTrigger;
			if ((bRight || bLeft) && Who.GetInputAnalogKeyState(bRight ? EKeys::Gamepad_RightTriggerAxis : EKeys::Gamepad_LeftTriggerAxis) > 0.f) return;
			To.Throttle += A == EAct::Go ? 1.f : -1.f;
		}
		else if (A == EAct::Left || A == EAct::Right) To.Steer += A == EAct::Right ? 1.f : -1.f;
		else if (A == EAct::Boost) To.bBoost |= !FGameSettings::Live.bBoostToggle; // with "press once" it is a press, and that was over before the page
		else if (A == EAct::Drift) To.bDrift = true;
	}
	static FString Names(const TArray<FKey>& Keys)
	{
		FString Out;
		for (const FKey& K : Keys) Out += (Out.IsEmpty() ? TEXT("") : TEXT(", ")) + K.ToString();
		return Out.IsEmpty() ? FString(TEXT("nothing")) : Out;
	}

	/** Down right now, those of them that were pressed on a page or before it, those that drive the car from here, and what the log was told last. */
	FInputDeviceId ActivePad;
	int64 SleepMs = 0;
	bool bHaveClock = false;
	bool CheckSleep(int64 Total)
	{
		const bool bWoke = bHaveClock && Total - SleepMs > 1000;
		bHaveClock = true;
		SleepMs = Total;
		return bWoke;
	}
	TArray<FKey> Down, Old, Driving, Told;
	bool bWas = false;
};
