// What Tower Defense sounds like.
#include "TideSound.h"
#include "TunePanel.h"

namespace TideSoundLocal
{
	/** What TideIslandShow plays. It names events, and these are the sounds behind them. */
	const TCHAR* const Shows[] = { TEXT("tower_alarm"), TEXT("bubble_blow"), TEXT("van_horn"), TEXT("pinball_bounce"), TEXT("disco_end"), TEXT("tornado_end"), TEXT("tsunami_wave"), TEXT("king_wave"), TEXT("tire_tank"), TEXT("tire_falls"),
		TEXT("bumper_boing"), TEXT("cannon_flood"), TEXT("tornado_start"), TEXT("kite_captain_switch"), TEXT("swan_honk"), TEXT("wheelie_down"), TEXT("king_wave_break"), TEXT("tsunami_ride"), TEXT("whale_fall"), TEXT("whale_flop"),
		TEXT("ramp_ooh"), TEXT("ramp_launch"), TEXT("fan_gust"), TEXT("disco_start"), TEXT("speaker_beat"), TEXT("gnorman_too_small") };
}

const TSet<FName>& FTideSound::Used()
{
	static TSet<FName> All;
	if (All.IsEmpty()) for (const TCHAR* Name : TideSoundLocal::Shows) All.Add(Name);
	return All;
}

static FTunePageMaker TideSoundPage(TEXT("Tower Defense: sound"), 74, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Rounds;
	P.Number(TEXT("Loudness of what the islands do: sirens, big waves, the plane"), TEXT("%"), "TideIslandsLoud", 5, 0, 300, 0, [] { return FTideSound::Islands * 100.; }, [](double V) { FTideSound::Islands = float(V * .01); }).Starts(100);
});
