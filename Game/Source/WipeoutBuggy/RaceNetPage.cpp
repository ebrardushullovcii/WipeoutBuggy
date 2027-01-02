// The F1 page for online races: how good the connection is, and a worse one to try.
#include "GameFramework/PlayerController.h"
#include "RaceNet.h"
#include "RaceScreens.h"
#include "TunePanel.h"

namespace RaceNetPage
{
	static void Part(FTunePage& P, const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, int32 Digits, double Times, float& Value)
	{
		float* V = &Value;
		P.Number(Name, Unit, Key, Step, Least, Most, Digits, [V, Times] { return *V * Times; }, [V, Times](double New) { *V = float(New / Times); }).Starts(Value * Times).EveryCar();
	}
	static FString Connection()
	{
		const FRaceNet& Net = FRaceNet::Get();
		if (Net.GetState() == FRaceNet::EState::Off) return TEXT("no race with friends");
		FString S;
		for (const FRacePerson& X : Net.GetPeople()) if (X.Slot != Net.GetMe()) S += FString::Printf(TEXT("%s%s %.0f ms"), S.IsEmpty() ? TEXT("") : TEXT(", "), *X.Name, Net.PingOf(X.Slot));
		return S.IsEmpty() ? FString(TEXT("alone")) : S;
	}

	static FTunePageMaker Page(TEXT("Race with friends"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Group = ETuneGroup::Maps;
		P.Action(TEXT("Round trip to everybody (Enter says it again)"), [Me] { Me->Say(Connection()); }, [] { return Connection(); });
		P.Switch(TEXT("Names over the cars"), "NetNames", [] { return SRaceScreens::bNameTags; }, [](bool b) { SRaceScreens::bNameTags = b; }).Starts(1).EveryCar().Looks();
		Part(P, TEXT("Try a worse connection: this much later, one way"), TEXT("ms"), "NetDelay", 10, 0, 500, 0, 1, FRaceWorseLink::Delay);
		Part(P, TEXT("Try a worse connection: uneven by"), TEXT("ms"), "NetUneven", 5, 0, 200, 0, 1, FRaceWorseLink::Uneven);
		Part(P, TEXT("Try a worse connection: packets that get lost"), TEXT("%"), "NetLost", 1, 0, 50, 0, 100, FRaceWorseLink::Lost);
		Part(P, TEXT("How often your car is sent, a second"), TEXT(""), "NetRate", 5, 5, 60, 0, 1, FRaceNet::SendRate);
		Part(P, TEXT("How often the host sends the Tank Chasers, a second"), TEXT(""), "NetRivalRate", 5, 2, 60, 0, 1, FRaceNet::RivalRate);
		Part(P, TEXT("Somebody silent for this long has left"), TEXT("s"), "NetSilence", 1, 2, 30, 0, 1, FRaceNet::Silence);
		Part(P, TEXT("Other cars slide to their true place within"), TEXT("s"), "NetSoft", 0.02, 0.02, 0.6, 2, 1, FRaceTape::Soft);
		Part(P, TEXT("Further off than this, they jump there"), TEXT("m"), "NetJump", 1, 1, 50, 0, 0.01, FRaceTape::JumpFrom);
	});
}
