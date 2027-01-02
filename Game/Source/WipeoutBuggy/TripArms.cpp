#include "TripArms.h"
#include "RoadTrip.h"
#include "Arsenal.h"

bool FTripArms::Shown(UWorld* World) { return World && ARoadTrip::In(World) != nullptr; }

bool FTripArms::Is(FName Weapon)
{
	for (const TCHAR* Name : Names()) if (Weapon == Name) return true;
	return false;
}

namespace
{
	/** Whose places each of them may borrow, the best first. */
	const TArray<FName>& HostsOf(FName Weapon)
	{
		static const TMap<FName, TArray<FName>> All = {
			{ "CouchSurfing", { "SharkPack", "UFO", "HarpoonChain" } }, { "HoldTheLine", { "HarpoonChain", "RubberDuckArmy", "CoconutMortar" } }, { "LoanShark", { "WhaleDrop", "BubbleBlower", "RubberDuckArmy" } },
			{ "MovingDay", { "BoomerangSurfboard", "BeachBall", "HarpoonChain" } }, { "AngryGoose", { "BeachBall", "WhaleDrop", "CoconutMortar" } }, { "LostProperty", { "RubberDuckArmy", "CoconutMortar", "BubbleBlower" } },
			{ "PassTheCorn", { "CoconutMortar", "RubberDuckArmy", "WhaleDrop" } }, { "BathTime", { "BubbleBlower", "WhaleDrop", "RubberDuckArmy" } }, { "BusLine", { "WhaleDrop", "BubbleBlower", "CoconutMortar" } }, { "CraterMice", { "BubbleBlower", "RubberDuckArmy", "WhaleDrop" } } };
		static const TArray<FName> Any = { "HarpoonChain", "BoomerangSurfboard", "RubberDuckArmy", "CoconutMortar", "WhaleDrop", "BubbleBlower" };
		const TArray<FName>* Has = All.Find(Weapon);
		return Has ? *Has : Any;
	}
}

FTransform FTripArmAct::Seat() const
{
	// Everybody gets a place in the order they came onto the car, so all of them see the same answer.
	TArray<FName, TInlineAllocator<8>> Used;
	FName Mine = HostsOf(Weapon)[0];
	for (const FCarried& C : Arms->Load.Weapons)
	{
		if (!FTripArms::Is(C.Name)) continue; // the others have places of their own
		for (const FName Host : HostsOf(C.Name))
		{
			if (Arms->Load.WeaponLevel(Host) > 0 || Used.Contains(Host)) continue;
			Used.Add(Host);
			if (C.Name == Weapon) Mine = Host;
			break;
		}
		if (C.Name == Weapon) break;
	}
	return FTransform(BodyNow().GetRotation(), PlaceOf(Mine).GetLocation());
}

/** Every one of them: take it at any level, with its last trick as the step after the last one, and make it stronger, wider or bigger. */
static FTunePageMaker TripArmGive(TEXT("Road Trip weapons"), 46, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const FDataTableFile& Cards = FGameData::Get().TripTable("weapons");
	const auto Title = [](const FDataRow& R) { return (R.Text("Kind") == TEXT("Super") ? TEXT("SUPER: ") : TEXT("")) + R.Text("DisplayName"); };
	for (const TCHAR* Of : FTripArms::Names())
	{
		const FName Name(Of);
		const FDataRow* R = Cards.Find(Name);
		if (!R) continue;
		const bool bTrick = FGameData::Get().TripTable("weapon_evolutions").Find(Name) != nullptr;
		const int32 Most = R->Text("Kind") == TEXT("Super") ? 1 : 5;
		const auto Level = [Me, Name, Most]
		{
			const ARoadTrip* T = ARoadTrip::In(Me->World());
			return !T ? 0 : T->Arms()->Load.IsEvolved(Name) ? Most + 1 : T->Arms()->Load.WeaponLevel(Name);
		};
		FTuneLine& X = P.Number(*Title(*R), TEXT(""), NAME_None, 1, 0, bTrick ? Most + 1 : Most, 0, Level, [Me, Name](double V)
		{
			ARoadTrip* T = ARoadTrip::In(Me->World());
			if (!T) return;
			const bool bNew = V > 0.5 && !T->Arms()->Load.WeaponLevel(Name);
			T->Arms()->Load.Give(Name, FMath::RoundToInt(V));
			if (bNew) T->Arms()->Welcome(Name); else T->Arms()->Refresh();
		}).Starts(0);
		if (bTrick) X.Text = [Level, Most, Name] { const int32 N = Level(); const FEvolution* E = FLoadout::Evolution(Name); return N > Most && E ? E->DisplayName : FString::FromInt(N); };
	}
	const auto Shares = [&](const TCHAR* What, const TCHAR* Key, TMap<FName, float>& Of, double Top)
	{
		TMap<FName, float>* Mine = &Of;
		for (const TCHAR* N : FTripArms::Names()) if (const FDataRow* R = Cards.Find(N))
		{
			const FName Name(N);
			P.Number(*(Title(*R) + What), TEXT("%"), FName(*(FString(Key) + N)), 5, 0, Top, 0, [Mine, Name] { const float* S = Mine->Find(Name); return S ? *S * 100.0 : 100.0; }, [Mine, Name](double V) { Mine->Add(Name, float(V / 100.0)); }).Starts(100);
		}
	};
	Shares(TEXT(", damage"), TEXT("Damage"), AArsenal::DamageOf, 500);
	Shares(TEXT(", area"), TEXT("Area"), AArsenal::AreaOf, 300);
	Shares(TEXT(", how big it looks"), TEXT("Size"), AArsenal::SizeOf, 300);
}, FTripArms::Shown);
