#pragma once

#include "GameSettings.h"

// Names of the lights on the controller picture. A binding has the same meaning in
// the Buttons page and the live previews, whether opened in a round or in a race.
namespace SettingsDiagram
{
	inline FString Button(EAct Act)
	{
		const FString Label = FGameSettings::Label(FGameSettings::Get().KeyOf(Act, true)).ToLower();
		if (Label == TEXT("left stick") || Label == TEXT("l3")) return TEXT("ls");
		if (Label == TEXT("right stick") || Label == TEXT("r3")) return TEXT("rs");
		if (Label.StartsWith(TEXT("d-pad"))) return TEXT("d");
		return Label;
	}

	inline FString Driving(FName Row)
	{
		if (Row == "gas") return Button(EAct::Go);
		if (Row == "boost") return Button(EAct::Boost);
		if (Row == "cam") return Button(EAct::Camera);
		if (Row == "camstick" || Row == "camflip" || Row == "camback") return FGameSettings::Get().RightSteer() ? TEXT("ls") : TEXT("rs");
		return FString();
	}
}
