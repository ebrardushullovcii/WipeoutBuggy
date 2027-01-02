// The F1 page "Mini evolutions". Every evolution adds its own lines to it, next to its code.
#include "WeaponTrick.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TunePanel.h"

bool FTricks::Shown(UWorld* W)
{
	const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
	const ARoundGame* R = C ? C->GetRound() : nullptr;
	return R && R->Arms();
}

void FTricks::Line(FTunePage& P, const TCHAR* Text, const TCHAR* Unit, const TCHAR* OfWeapon, FTrickNumber& N, double Step, double Least, double Most, int32 Digits)
{
	FTrickNumber* It = &N;
	const FName Whose(OfWeapon), Stat(N.Stat);
	const auto Usual = [It, Whose, Stat] { return Table(Whose, Stat, It->Start); };
	P.Number(Text, Unit, FName(*(FString(TEXT("Trick")) + OfWeapon + N.Stat)), Step, Least, Most, Digits, [It, Usual] { return It->bMine ? It->Value : Usual(); },
		[It, Usual](double V) { It->Value = float(V); It->bMine = !FMath::IsNearlyEqual(It->Value, Usual(), 0.0001f); if (!It->bMine) It->Value = Usual(); }).Starts(Usual());
}

namespace
{
	TMap<TPair<FName, FName>, float> Numbers;
	bool bRead = false;
}

void FTricks::Read()
{
	bRead = true;
	Numbers.Reset();
	for (const FDataRow& R : FGameData::Get().TripTable("weapon_evolution_stats").Rows) Numbers.Add({ R.Name("Weapon"), R.Name("Stat") }, R.Num("Value"));
}

float FTricks::Table(FName OfWeapon, FName Stat, float Otherwise)
{
	if (!bRead) Read();
	const float* V = Numbers.Find({ OfWeapon, Stat });
	return V ? *V : Otherwise;
}

FName FTricks::Late(FName OfWeapon)
{
	static TMap<FName, FName> Names;
	if (const FName* Name = Names.Find(OfWeapon)) return *Name;
	return Names.Add(OfWeapon, FName(*(OfWeapon.ToString() + TEXT("+"))));
}

static FTunePageMaker TrickPage(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel& Panel)
{
	P.Switch(TEXT("Conga Line hits bosses and flyers even without dancers"), "TrickCongaSolo", [] { return FTricks::bCongaSolo; }, [](bool b) { FTricks::bCongaSolo = b; }).Starts(1);
	P.Switch(TEXT("Walkabout hits flyers above its pool"), "TrickWalkaboutAir", [] { return FTricks::bWalkaboutAir; }, [](bool b) { FTricks::bWalkaboutAir = b; }).Starts(1);
	P.Switch(TEXT("Walkies: More at once adds tornadoes"), "WalkiesPack", [] { return FTricks::bPack; }, [](bool b) { FTricks::bPack = b; }).Starts(1);
	P.Switch(TEXT("Gift Wrap: More at once sends extra dogs"), "GiftDogs", [] { return FTricks::bExtraDogs; }, [](bool b) { FTricks::bExtraDogs = b; }).Starts(1);
	P.Switch(TEXT("Walkabout: Longer lasting gives the drain more time"), "WalkaboutDuration", [] { return FTricks::bLongWalk; }, [](bool b) { FTricks::bLongWalk = b; }).Starts(1);
	P.Switch(TEXT("Walkies trails behind the car"), "TrickWalkBehind", [] { return FTricks::bWalkBehind; }, [](bool b) { FTricks::bWalkBehind = b; }).Starts(1);
	P.Switch(TEXT("Hall of Mirrors gets a beam for each extra shot"), "TrickMirrorExtras", [] { return FTricks::bMirrorExtras; }, [](bool b) { FTricks::bMirrorExtras = b; }).Starts(1);
	P.Switch(TEXT("Evolve all weapons on the car now, at any level and without an effect"), "TrickTry", [] { return FTricks::bTry; }, [](bool b) { FTricks::bTry = b; }).Starts(0);
	UTunePanel* Me = &Panel;
	const auto Again = [Me] { const ARoundController* C = Me->World() ? Cast<ARoundController>(Me->World()->GetFirstPlayerController()) : nullptr; if (ARoundGame* R = C ? C->GetRound() : nullptr; R && R->Arms()) R->Arms()->Load.Recount(); };
	P.Switch(TEXT("Weapons can evolve"), "Evolutions", [] { return FLoadout::bEvolutions; }, [Again](bool b) { FLoadout::bEvolutions = b; Again(); }).Starts(1);
	P.Switch(TEXT("The last level is enough, without the right effect"), "EvolveAnyEffect", [] { return FLoadout::bAnyEffect; }, [Again](bool b) { FLoadout::bAnyEffect = b; Again(); }).Starts(0);
	P.Number(TEXT("Damage of evolved weapons, 0 is what the table says"), TEXT("%"), "EvolvedDamage", 5, 0, 500, 0, [] { return FMath::Max(FLoadout::DamageShare, 0.f) * 100.0; }, [](double V) { FLoadout::DamageShare = V < 1. ? -1.f : float(V / 100.); }).Starts(0);
	const FGameData& D = FGameData::Get();
	const float Hold = D.Rule("EvolutionHoldSeconds"), Rest = D.Rule("EvolutionRestSeconds");
	P.Number(TEXT("Longest time an evolution holds a surfer"), TEXT("s"), "EvolutionHold", 0.5, 0.5, 6, 1, [] { return FTricks::HoldSeconds(); }, [Hold](double V) { FTricks::HoldFor = FMath::IsNearlyEqual(float(V), Hold) ? -1.f : float(V); }).Starts(Hold);
	P.Number(TEXT("Rest until another one can catch the same surfer"), TEXT("s"), "EvolutionRest", 0.5, 0, 30, 1, [] { return FTricks::RestSeconds(); }, [Rest](double V) { FTricks::RestFor = FMath::IsNearlyEqual(float(V), Rest) ? -1.f : float(V); }).Starts(Rest);
}, FTricks::Shown);
