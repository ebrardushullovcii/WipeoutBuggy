#pragma once
// The browser has no level and no controller, so nothing of this is ever there. TideBoard.cpp asks before it uses any of it.
#include "MenuScreens.h"
class ARoundController : public APlayerController
{
public:
	SMenuScreens* Menu() const { return nullptr; }
	struct FHost { template <class T> T* GetSubsystem() const { return nullptr; } };
	const FHost* GetGameInstance() const { static FHost H; return &H; }
	float GetInputAnalogKeyState(FKey) const { return 0; }
};
