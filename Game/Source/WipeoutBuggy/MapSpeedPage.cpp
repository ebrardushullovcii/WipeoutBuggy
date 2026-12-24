// F1 page "Map speed": the cheaper ways that belong to one map or to the things on it, next to what they did in the last pictures.
// The switches are the same as on "What costs speed", which saves them. See ShipRest.h and KeptNumbers.h.
#include "KeptNumbers.h"
#include "ShipRest.h"
#include "SpeedSwitches.h"
#include "TunePanel.h"

namespace MapSpeedPage
{
	static FSpeedSwitch* Find(FName Key)
	{
		return FSpeedSwitches::All().FindByPredicate([Key](const FSpeedSwitch& Sw) { return Sw.Key == Key; });
	}

	static void Line(FTunePage& P, const TCHAR* Title, FName Key)
	{
		P.Choice(Title, FName(),
			[Key]
			{
				TArray<FString> Out;
				if (const FSpeedSwitch* Sw = Find(Key)) for (const FSpeedSwitch::FChoice& Ch : Sw->Choices) Out.Add(Ch.Text);
				return Out;
			},
			[Key] { const FSpeedSwitch* Sw = Find(Key); return Sw ? Sw->Now : 0; },
			[Key](int32 Choice) { if (FSpeedSwitch* Sw = Find(Key)) FSpeedSwitches::Set(*Sw, Choice); }).Starts(0).EveryCar();
	}

	static FTunePageMaker Page(TEXT("Map speed"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		Line(P, TEXT("Cruise ship: loungers and beach balls are sent to the graphics card"), "ShipThingsRest");
		P.Number(TEXT("Cruise ship: how far off a lounger on the screen may be drawn"), TEXT("dots"), "ShipRestDots", 0.25, 0., 8., 2,
			[] { return double(FShipRest::Dots); }, [](double V) { FShipRest::Dots = float(V); }).Starts(0.5).EveryCar();
		P.Action(TEXT("Cruise ship: pictures that sent them, of the last hundred"), [] {}, [] { return FString::FromInt(FShipRest::SentOfHundred); });
		Line(P, TEXT("Shrines, Gnorman and the leaning ship read their numbers from the table"), "TableNumbersOnce");
		P.Action(TEXT("Numbers they asked for in the last picture"), [] {}, [] { return FString::FromInt(FKeptNumbers::AskedBefore); });
	});
}
