#include "TuneGroups.h"
#include "GameData.h"
#include "RaceData.h"
#include "TuneMenu.h"

namespace TuneGroups
{
	struct FKnown { const TCHAR* Text; ETuneGroup Group; };

	/** Old pages whose names would lead somewhere else, or nowhere. New pages don't belong in here: they say P.Group. */
	static const FKnown Pages[] = {
		{ TEXT("Look around"), ETuneGroup::Driving }, { TEXT("Playground"), ETuneGroup::Driving }, { TEXT("Surfing"), ETuneGroup::Driving },
		{ TEXT("Driver's view"), ETuneGroup::Weapons }, { TEXT("Enemies in the waves"), ETuneGroup::Surfers },
		{ TEXT("Kicker"), ETuneGroup::Towers }, { TEXT("Glare"), ETuneGroup::Towers }, { TEXT("Gurgle"), ETuneGroup::Towers }, { TEXT("Whistler"), ETuneGroup::Towers }, { TEXT("Big Phony"), ETuneGroup::Towers },
		{ TEXT("Finds"), ETuneGroup::Rounds }, { TEXT("Progress"), ETuneGroup::Rounds }, { TEXT("Dustin, the XP vacuum"), ETuneGroup::Rounds }, { TEXT("Dam finale"), ETuneGroup::Rounds },
		{ TEXT("Small surprises: new maps"), ETuneGroup::Rounds }, { TEXT("World"), ETuneGroup::Maps }, { TEXT("Ship's deck"), ETuneGroup::Maps }, { TEXT("Garage test drive"), ETuneGroup::Maps }, { TEXT("Pipe Dream's surprises"), ETuneGroup::Maps },
		{ TEXT("Strips"), ETuneGroup::Picture }, { TEXT("Every strip"), ETuneGroup::Picture }, { TEXT("Your rounds"), ETuneGroup::Tests }, { TEXT("F1 menu"), ETuneGroup::Tests } };

	static const FKnown Tables[] = {
		{ TEXT("cars"), ETuneGroup::Cars }, { TEXT("secret_cars"), ETuneGroup::Cars }, { TEXT("drivers"), ETuneGroup::Cars },
		{ TEXT("towers"), ETuneGroup::Towers }, { TEXT("merged_towers"), ETuneGroup::Towers }, { TEXT("secret_towers"), ETuneGroup::Towers },
		{ TEXT("enemies"), ETuneGroup::Surfers },
		{ TEXT("weapons"), ETuneGroup::Weapons }, { TEXT("super_weapons"), ETuneGroup::Weapons }, { TEXT("weapon_evolutions"), ETuneGroup::Weapons }, { TEXT("effects"), ETuneGroup::Weapons },
		{ TEXT("maps"), ETuneGroup::Maps } };

	/** What stands first wins when a page's name has two of them: "Speed test" is a test, "Map speed" is about speed. */
	static const FKnown Words[] = {
		{ TEXT("test tests problem problems log"), ETuneGroup::Tests },
		{ TEXT("picture pictures graphics engine light lights shadow shadows speed fast fps sound sounds music volume loading memory sign signs screen quality"), ETuneGroup::Picture },
		{ TEXT("weapon weapons effect effects merge merges evolution evolutions loot chest chests item items upgrade upgrades"), ETuneGroup::Weapons },
		{ TEXT("tower towers build building square squares"), ETuneGroup::Towers },
		{ TEXT("driving camera drift drifts jump jumps flip flips grip trick tricks steering boost"), ETuneGroup::Driving },
		{ TEXT("car cars garage driver drivers truck trucks bike"), ETuneGroup::Cars },
		{ TEXT("surfer surfers enemy enemies boss bosses crowd crowds kite kites"), ETuneGroup::Surfers },
		{ TEXT("round rounds wave waves endless balance xp star stars hour surprise surprises difficulty"), ETuneGroup::Rounds },
		{ TEXT("map maps race races racing rival rivals track road roads water sea sand snow desert plant plants tree trees animal animals bird birds weather wind"), ETuneGroup::Maps } };

	static bool Has(const TArray<FString>& Said, const TCHAR* List)
	{
		TArray<FString> Each;
		FString(List).ParseIntoArray(Each, TEXT(" "));
		for (const FString& One : Each) if (Said.Contains(One)) return true;
		return false;
	}

	static TArray<FString> Split(const FString& Text)
	{
		TArray<FString> Said;
		FTuneGroups::Plain(Text).ParseIntoArray(Said, TEXT(" "));
		return Said;
	}

	/** Everything in the game that has a name, made plain once: 125 pages ask for it at every start. */
	static const TArray<TPair<FString, ETuneGroup>>& Named()
	{
		static const TArray<TPair<FString, ETuneGroup>> All = []
		{
			TArray<TPair<FString, ETuneGroup>> List;
			const auto Add = [&List](const FString& Text, ETuneGroup Group) { if (const FString Is = FTuneGroups::Plain(Text); !Is.IsEmpty()) List.Add({ Is, Group }); };
			for (const FKnown& T : Tables) for (const FDataRow& R : FGameData::Get().Table(T.Text).Rows) for (const FName Column : { FName("DisplayName"), FName("Name") }) Add(R.Text(Column), T.Group);
			for (const auto& Track : FRaceData::Get().Tracks) Add(Track.Title, ETuneGroup::Maps); // races have tables of their own
			return List;
		}();
		return All;
	}

	static ETuneGroup FromTables(const FString& PageName)
	{
		const FString Is = FTuneGroups::Plain(PageName);
		// The whole name first: "Lost Luggage" is a car, and "Lost Luggage International" is a map.
		for (const auto& N : Named()) if (Is == N.Key) return N.Value;
		for (const auto& N : Named()) if (Is.StartsWith(N.Key + TEXT(" "))) return N.Value;
		return ETuneGroup::ByItself;
	}
}

const TCHAR* FTuneGroups::NameOf(ETuneGroup Group)
{
	switch (Group)
	{
	case ETuneGroup::Driving: return TEXT("Driving");
	case ETuneGroup::Cars: return TEXT("Cars");
	case ETuneGroup::Weapons: return TEXT("Weapons");
	case ETuneGroup::Towers: return TEXT("Towers");
	case ETuneGroup::Surfers: return TEXT("Surfers & bosses");
	case ETuneGroup::Rounds: return TEXT("Rounds");
	case ETuneGroup::Maps: return TEXT("Maps & races");
	case ETuneGroup::Modes: return TEXT("Game modes");
	case ETuneGroup::Picture: return TEXT("Picture, sound & speed");
	case ETuneGroup::Tests: return TEXT("Tests");
	default: return TEXT("More");
	}
}

FString FTuneGroups::Plain(const FString& Text)
{
	FString Out;
	for (const TCHAR C : Text)
	{
		if (FChar::IsAlnum(C)) Out.AppendChar(FChar::ToLower(C));
		else if (C != TEXT('\'') && !Out.IsEmpty() && !Out.EndsWith(TEXT(" "))) Out.AppendChar(TEXT(' '));
	}
	return Out.TrimEnd();
}

ETuneGroup FTuneGroups::Of(const FTunePage& Page)
{
	using namespace TuneGroups;
	if (Page.Group != ETuneGroup::ByItself) return Page.Group;
	for (const FKnown& K : Pages) if (Page.Name == K.Text) return K.Group;
	if (const ETuneGroup G = FromTables(Page.Name); G != ETuneGroup::ByItself) return G;
	const TArray<FString> Said = Split(Page.Name);
	for (const FKnown& W : Words) if (Has(Said, W.Text)) return W.Group;
	// The name says nothing, so its lines vote. One line alone may be a coincidence.
	ETuneGroup Best = ETuneGroup::More;
	int32 Most = 1;
	TArray<TArray<FString>> Lines;
	for (const FTuneLine& L : Page.Lines) Lines.Add(Split(L.Name));
	for (const FKnown& W : Words)
	{
		int32 Votes = 0;
		for (const TArray<FString>& L : Lines) Votes += Has(L, W.Text) ? 1 : 0;
		if (Votes > Most) { Most = Votes; Best = W.Group; }
	}
	return Best;
}
