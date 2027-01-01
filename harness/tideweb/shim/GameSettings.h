#pragma once

// The keys at the wheel for the browser, as they are in the game before anybody changes them.
#include "CoreMinimal.h"
#include "SignKit.h"

enum class EAct : uint8 { Go, Brake, Left, Right, Boost, Drift, Trick, Item1, Item2, Build, Wave, Menu };
struct FLiveSettings { float Dead = .2f; bool bAutoGas = false; };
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
		default: return FKey();
		}
	}
	bool Uses(EAct A, FKey K) const { return K.IsValid() && (KeyOf(A, 0) == K || KeyOf(A, 1) == K); }
	bool RightSteer() const { return false; }
	Sign::FKeyName Hint(EAct A) const { return A == EAct::Build ? Sign::FKeyName{ TEXT("B"), TEXT("Y") } : Sign::FKeyName{ TEXT(""), TEXT("") }; }
};
