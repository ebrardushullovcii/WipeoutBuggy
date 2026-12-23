// The F1 page "Mini evolutions". Every evolution adds its own lines to it, next to its code.
#include "WeaponTrick.h"
#include "RoundController.h"
#include "RoundGame.h"

bool FTricks::Shown(UWorld* W)
{
	const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
	const ARoundGame* R = C ? C->GetRound() : nullptr;
	return R && R->Arms();
}

void FTricks::Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, const TCHAR* OfWeapon, FTrickNumber& N, double Step, double Least, double Most, int32 Digits)
{
	FTrickNumber* It = &N;
	P.Number(Text, Unit, FName(*(FString(TEXT("Trick")) + OfWeapon + N.Stat)), Step, Least, Most, Digits, [It] { return It->Value; }, [It](double V) { It->Value = V; }).Starts(N.Start);
}

FName FTricks::Late(FName OfWeapon)
{
	static TMap<FName, FName> Names;
	if (const FName* Name = Names.Find(OfWeapon)) return *Name;
	return Names.Add(OfWeapon, FName(*(OfWeapon.ToString() + TEXT("+"))));
}

static FTunePageMaker TrickPage(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	P.Switch(TEXT("Evolve the weapons on the car now"), "TrickTry", [] { return FTricks::bTry; }, [](bool b) { FTricks::bTry = b; }).Starts(0);
}, FTricks::Shown);
