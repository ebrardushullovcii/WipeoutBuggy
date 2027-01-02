#pragma once

#include "RaceNet.h"

class APlayerController;
class UProfile;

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
};
