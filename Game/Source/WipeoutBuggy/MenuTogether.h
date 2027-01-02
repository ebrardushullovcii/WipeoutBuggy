#pragma once

#include "RaceNet.h"
#include "SignKit.h"

class APlayerController;
class UProfile;
class SMenuScreens;

/** What the page for racing with friends remembers while it's open, see MenuTogether.cpp. */
struct FTogether
{
	TSharedPtr<IRaceLink> Link;
	/** What has been typed so far. */
	FString Code;
	FRaceSetup Setup = FRaceNet::Usual();
	FRaceNet::EState Was = FRaceNet::EState::Off;

	/** This player, as the others see them. */
	static FRacePerson Who(const UProfile& Me);
	/** When the host starts a race, this player's level changes. Every level that can be left that way says so. */
	static void OpensFor(APlayerController* Who);

	// Tower Defense asks for a code in the same way, see TideWithFriend.cpp.
	/** What a key types into a code, or 0. */
	static TCHAR Typed(const FKey& K);
	/** One more letter, or a number or dot of an address. False if it can't be one. */
	static bool Type(FString& Code, TCHAR C);
	static void CodeSheet(SMenuScreens& M, Sign::FPainter& P, const FString& Code, FVector2f At, float Half, TFunction<void(TCHAR)> Type, TFunction<void()> Erase);
};
