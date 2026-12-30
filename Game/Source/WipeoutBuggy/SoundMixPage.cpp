// F1 lines for the fine-tuning after the listening test, on the page about sound. See FTrim in SoundBoard.h.
#include "SoundBoard.h"
#include "InputCoreTypes.h"
#include "RaceSound.h"
#include "TunePanel.h"

namespace
{
	static FTunePageMaker MixLines(TEXT("Sound"), 54, [](FTunePage& P, UTunePanel&)
	{
		for (int32 i = 0; i < USoundBoard::Trims().Num(); ++i)
		{
			const USoundBoard::FTrim& T = USoundBoard::Trims()[i];
			P.Number(T.Label, TEXT("dB"), T.Key, .5, -12, 6, 1, [i] { return USoundBoard::Trims()[i].Now; }, [i](double V) { USoundBoard::Trims()[i].Now = float(V); }).Starts(T.Usual);
		}
		P.Number(TEXT("Fine-tuning: the big flood and storm step back after their first hit"), TEXT("dB"), "TrimWaves", .5, -12, 0, 1, [] { return USoundBoard::LongWaves; }, [](double V) { USoundBoard::LongWaves = float(V); }).Starts(-3);
		P.Number(TEXT("Tank in danger: first alarm"), TEXT("%"), "TankCallVolume", 5, 0, 200, 0, [] { return USoundBoard::TankCall * 100.0; }, [](double V) { USoundBoard::TankCall = float(V / 100.0); }).Starts(100);
		P.Number(TEXT("Tank in danger: later alarms"), TEXT("%"), "TankRepeatVolume", 5, 0, 200, 0, [] { return USoundBoard::TankRepeat * 100.0; }, [](double V) { USoundBoard::TankRepeat = float(V / 100.0); }).Starts(70);
		P.Switch(TEXT("Quiet tower sounds on the results screen"), "QuietResultTowers", [] { return USoundBoard::bQuietResults; }, [](bool b) { USoundBoard::bQuietResults = b; }).Starts(1);
		P.Number(TEXT("Hits get rarer in a thick crowd"), TEXT("%"), "ThinHits", 5, 0, 90, 0, [] { return USoundBoard::ThinHits * 100.0; }, [](double V) { USoundBoard::ThinHits = float(V / 100.0); }).Starts(40);
		P.Number(TEXT("Race: pause between two calls about your place"), TEXT("s"), "PlacePause", .5, 0, 10, 1, [] { return URaceSound::PlacePause; }, [](double V) { URaceSound::PlacePause = float(V); }).Starts(1.5);
	});
}
