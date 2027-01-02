#pragma once

// The keys at the wheel for the browser, as they are in the game before anybody changes them.
#include "CoreMinimal.h"
#include "SignKit.h"

enum class EAct : uint8 { Go, Brake, Left, Right, Boost, Drift, Trick, Item1, Item2, Build, Wave, Reset, Menu, Accept, Back, Path1, Path2, Undo, Goal, Slot1, Slot2, Slot3, Slot4, Slot5, Slot6, Slot7, Slot8, Slot9, Slot10 };
struct FLiveSettings { float Dead = .2f; bool bAutoGas = false, bCalm = false; };
class FGameSettings
{
public:
	static constexpr int32 Keyboard = 0, Pad = 1, Mouse = 2, Devices = 2;
	static inline FLiveSettings Live;
	static FGameSettings& Get() { static FGameSettings S; return S; }
	FKey KeyOf(EAct A, int32 D) const
	{
		switch (A)
		{
		case EAct::Go: return D ? EKeys::Gamepad_RightTrigger : EKeys::W;
		case EAct::Brake: return D ? EKeys::Gamepad_LeftTrigger : EKeys::S;
		case EAct::Left: return D ? FKey() : EKeys::A;
		case EAct::Right: return D ? FKey() : EKeys::D;
		case EAct::Boost: return D ? EKeys::Gamepad_FaceButton_Bottom : EKeys::LeftShift;
		case EAct::Trick: return D ? EKeys::Gamepad_LeftThumbstick : EKeys::H;
		case EAct::Item1: return D ? EKeys::Gamepad_FaceButton_Left : EKeys::E;
		case EAct::Item2: return D ? EKeys::Gamepad_FaceButton_Right : EKeys::Q;
		case EAct::Build: return D ? EKeys::Gamepad_FaceButton_Top : EKeys::B;
		case EAct::Wave: return D ? FKey() : EKeys::SpaceBar;
		case EAct::Reset: return D ? EKeys::Gamepad_DPad_Down : EKeys::R;
		default: return FKey();
		}
	}
	bool Uses(EAct A, FKey K) const { return K.IsValid() && (KeyOf(A, 0) == K || KeyOf(A, 1) == K); }
	bool RightSteer() const { return false; }
	Sign::FKeyName Hint(EAct A) const
	{
		static const TCHAR* const Digits[] = { TEXT("1"), TEXT("2"), TEXT("3"), TEXT("4"), TEXT("5"), TEXT("6"), TEXT("7"), TEXT("8"), TEXT("9"), TEXT("0") };
		if (A >= EAct::Slot1) return { Digits[int(A) - int(EAct::Slot1)], TEXT("") };
		switch (A)
		{
		case EAct::Build: return { TEXT("B"), TEXT("Y") };
		case EAct::Accept: return { TEXT("Enter"), TEXT("A") };
		case EAct::Back: return { TEXT("Esc"), TEXT("B") };
		case EAct::Path1: return { TEXT("Q"), TEXT("LB") };
		case EAct::Path2: return { TEXT("E"), TEXT("RB") };
		case EAct::Goal: return { TEXT(""), TEXT("X") };
		case EAct::Undo: return { TEXT("Z"), TEXT("") };
		default: return { TEXT(""), TEXT("") };
		}
	}
	FString Caption(EAct A, bool bPad) const { return bPad ? Hint(A).Pad : Hint(A).Key; }
};
