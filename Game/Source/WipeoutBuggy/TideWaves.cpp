// Who comes, wave by wave: the forty everybody meets, ten more for Storm, each island's own six, and the Surfer king's court.
#include "TideDefense.h"
#include "TideFarIslands.h"
#include "TideMoreIslands.h"
#include <algorithm>
#include <cmath>
#include <map>
#include <mutex>
#include <utility>

namespace Tide
{
	namespace
	{
		// Every new rider first comes alone. After a hard wave comes an easy one, and every tenth brings a boss.
		std::vector<Set> Tables()
		{
			std::vector<Set> W = {
				{ "First splash", { { Surfer, 10, 1.2f } } },
				{ "More of them", { { Surfer, 16, .95f } } },
				{ "Lost the parents", { { Kid, 12, .8f }, { Surfer, 6, 1.1f, 6 } } },
				{ "Hard hats", { { Heavy, 5, 1.9f }, { Surfer, 10, .9f, 5 } } },
				{ "Kite weather", { { Kite, 8, 1.3f }, { Kid, 10, .6f, 7 } } },
				{ "Pool noodles", { { Noodles, 8, 1.3f }, { Surfer, 14, .7f, 5 } } },
				{ "Rubber ducks", { { Rubber, 12, .9f }, { Heavy, 5, 1.7f, 5 } } },
				{ "School trip", { { Kid, 34, .4f } } },
				{ "Mom brought snacks", { { Mum, 2, 5.f, 1 }, { Heavy, 7, 1.5f }, { Surfer, 8, .8f, 6 } } },
				{ "First boss", { { Surfer, 10, .9f }, { Local, 1, 1, 5 }, { Kid, 10, .6f, 12 } } },
				{ "Nobody in this box", { { Sneak, 5, 2.f, 1 }, { Surfer, 10, .9f } } },
				{ "No running!", { { Leader, 3, 5.f }, { Kid, 28, .5f, .4f } } },
				{ "Seeing double", { { Twins, 12, 1.f }, { Kite, 10, .9f, 5 } } },
				{ "Extra baggage", { { Carrier, 8, 1.7f }, { Surfer, 14, .7f, 4 } } },
				{ "Ninety-nine balloons", { { Balloon, 4, 3.f, 1 }, { Surfer, 24, .5f } } },
				{ "Built like a pier", { { Heavy, 16, .95f }, { Mum, 3, 4.f, 3 } } },
				{ "Finders keepers", { { Comber, 4, 3.f, 1 }, { Rubber, 18, .7f } } },
				{ "Pots and pans", { { Pans, 7, 1.8f }, { Kite, 14, .8f, 5 } } },
				{ "Going my way?", { { Hitcher, 7, 1.6f }, { Kid, 26, .5f, 4 }, { Mum, 3, 3.f, 6 } } },
				{ "Second boss", { { Kite, 12, .8f }, { Local, 1, 1, 6 }, { Twins, 10, .9f, 13 } } },
				{ "Out of control", { { Roller, 5, 2.4f }, { Surfer, 12, .8f, 3 } } },
				{ "Boarding school", { { Leader, 5, 3.f }, { Noodles, 24, .6f, .5f } } },
				{ "Building site", { { Builder, 4, 3.f }, { Heavy, 12, 1.1f, 3 } } },
				{ "Bedtime", { { Lullaby, 4, 3.f, 1 }, { Kite, 14, .8f, 3 }, { Rubber, 14, .7f, 2 } } },
				{ "Two buses", { { Van, 2, 7.f, 2 }, { Sneak, 12, 1.1f } } },
				{ "Hand in hand", { { Chain, 14, .8f }, { Kite, 20, .7f, 3 }, { Balloon, 1, 1, 8 }, { Kid, 12, .5f, 6 } } },
				{ "They want your driver", { { Hunter, 8, 1.8f }, { Heavy, 18, .8f, 4 }, { Pans, 5, 2.2f, 6 } } },
				{ "Dad's got a melon", { { Melon, 4, 3.4f, 2 }, { Noodles, 20, .7f } } },
				{ "Wind force nine", { { Kite, 20, .7f }, { Balloon, 2, 4.f, 3 } } },
				{ "Third boss", { { Heavy, 12, 1.f }, { Local, 1, 1, 5 }, { Mum, 3, 4.f, 9 } } },
				{ "Beach party", { { Surfer, 40, .4f } } },
				{ "Lost luggage", { { Carrier, 20, .8f }, { Comber, 5, 2.4f, 2 } } },
				{ "Bus lane", { { Van, 4, 4.5f, 1 }, { Twins, 24, .6f, 3 } } },
				{ "Pushy parents", { { Mum, 8, 2.f }, { Hitcher, 8, 1.6f, 2 }, { Leader, 5, 2.4f, 1 }, { Chain, 20, .7f, 2 } } },
				{ "Sky full of kites", { { Kite, 44, .4f }, { Balloon, 8, 1.8f, 2 } } },
				{ "Demolition derby", { { Roller, 14, 1.1f }, { Hunter, 9, 1.5f, 3 }, { Builder, 4, 2.6f, 2 }, { Sneak, 8, 1.f, 5 } } },
				{ "The whole kitchen", { { Pans, 20, .95f }, { Lullaby, 5, 3.f, 2 } } },
				{ "Rush at sunset", { { Leader, 8, 2.f }, { Kid, 50, .3f, .5f }, { Rubber, 24, .55f, 6 } } },
				{ "Last bus home", { { Van, 5, 3.4f, 1 }, { Melon, 5, 2.4f, 2 }, { Hunter, 7, 1.6f, 4 }, { Hitcher, 7, 1.6f, 1 }, { Carrier, 12, 1.f, 3 } } },
				{ "Everyone's favorite boss", { { Local, 1, 1, 6 }, { Pans, 10, 1.4f }, { Noodles, 24, .7f, 3 }, { Mum, 5, 3.f, 8 } } },
				// From here on only Storm.
				{ "The calm before", { { Surfer, 50, .35f }, { Kid, 30, .35f, 6 } } },
				{ "Double-deckers", { { Van, 6, 3.f, 1 }, { Carrier, 20, .8f, 2 } } },
				{ "Cardboard city", { { Sneak, 34, .5f }, { Builder, 7, 2.2f, 1 }, { Lullaby, 5, 3.f, 3 } } },
				{ "Hail of noodles", { { Noodles, 46, .4f }, { Mum, 7, 2.4f, 1 } } },
				{ "Black sky", { { Kite, 56, .32f }, { Balloon, 12, 1.4f, 2 } } },
				{ "Iron chef", { { Pans, 30, .7f }, { Heavy, 24, .8f, 3 }, { Leader, 6, 3.f, 1 } } },
				{ "Fruit salad", { { Melon, 14, 1.3f }, { Twins, 36, .45f, 2 } } },
				{ "Runaway tires", { { Roller, 34, .55f }, { Chain, 34, .5f, 2 } } },
				{ "All hands on deck", { { Carrier, 24, .75f }, { Pans, 14, 1.3f, 2 }, { Hunter, 10, 1.3f, 3 }, { Comber, 6, 2.f, 1 }, { Kite, 24, .6f, 5 } } },
				{ "The perfect wave", { { Local, 1, 1, 6 }, { Van, 3, 7.f, 2 }, { Captain, 1, 1, 14 }, { Pans, 14, 1.2f }, { Leader, 8, 2.f, 1 }, { Kid, 50, .3f, 3 } } }
			};
			return W;
		}
		/**
		 * What only this island gets, in place of the usual wave: each one is a small party of its own. Only who comes and in what mix counts here.
		 * How many is worked out, so that it weighs as much as the wave it stands in for and no island gets harder by it.
		 */
		constexpr int Parties = 6, When[Parties] = { 16, 22, 25, 32, 35, 38 };
		const std::vector<std::vector<Set>>& Own()
		{
			static const std::vector<std::vector<Set>> Every = {
				{ // Sunscreen Bay: a day at the beach
					{ "Ice cream queue", { { Kid, 20, .5f }, { Mum, 3, 4.f, 2 } } }, { "Volleyball match", { { Surfer, 14, .5f }, { Roller, 3, 2.f, 3 }, { Twins, 10, .7f, 5 } } },
					{ "Sandcastle contest", { { Builder, 6, 2.4f }, { Kid, 20, .5f, 3 } } }, { "Sunburnt and cross", { { Heavy, 20, .7f }, { Rubber, 10, .8f, 3 } } },
					{ "Parasol squall", { { Kite, 30, .5f }, { Surfer, 20, .5f, 2 } } }, { "Full parking lot", { { Van, 3, 5.f }, { Carrier, 10, 1.3f, 2 }, { Kid, 30, .35f, 4 } } } },
				{ // Rubber Ring: everything that floats
					{ "Ring toss", { { Rubber, 22, .6f } } }, { "Inflatable army", { { Rubber, 16, .6f }, { Balloon, 3, 2.5f, 2 } } },
					{ "Round and round", { { Roller, 8, 1.3f }, { Rubber, 14, .7f, 2 } } }, { "Pool party", { { Noodles, 20, .6f }, { Rubber, 24, .5f, 2 } } },
					{ "Bath time", { { Mum, 7, 2.f }, { Rubber, 40, .4f, 1 } } }, { "The big duck race", { { Rubber, 60, .3f }, { Leader, 7, 2.2f, 1 } } } },
				{ // Lazy River: nobody hurries
					{ "Sunday drivers", { { Heavy, 10, 1.3f }, { Carrier, 5, 2.2f, 2 } } }, { "Afternoon nap", { { Carrier, 10, 1.3f }, { Mum, 4, 3.f, 1 } } },
					{ "Sing-along cruise", { { Lullaby, 7, 2.f }, { Surfer, 16, .7f, 2 } } }, { "Slow boat", { { Pans, 12, 1.3f }, { Heavy, 12, 1.1f, 4 } } },
					{ "Drifting along", { { Balloon, 10, 1.5f }, { Carrier, 12, 1.2f, 3 } } }, { "River cruise", { { Van, 4, 4.f }, { Heavy, 18, .9f, 2 } } } },
				{ // Cactus Crossing: prickly and tough
					{ "Cowboy boots", { { Heavy, 14, 1.f }, { Leader, 3, 4.f, 1 } } }, { "Tumbleweeds", { { Roller, 12, .9f } } },
					{ "Gold rush", { { Comber, 7, 1.9f }, { Pans, 6, 1.8f, 2 } } }, { "Hot hot hot", { { Kid, 40, .3f }, { Roller, 10, 1.2f, 3 } } },
					{ "Wagon train", { { Van, 3, 5.f }, { Chain, 24, .6f, 1 } } }, { "High noon", { { Pans, 16, 1.1f }, { Leader, 7, 2.2f, 1 }, { Roller, 10, 1.3f, 5 } } } },
				{ // Flip-Flop: always two of a kind
					{ "Left foot, right foot", { { Twins, 22, .55f } } }, { "Double trouble", { { Twins, 16, .6f }, { Surfer, 10, .7f, 2 } } },
					{ "Mixed doubles", { { Twins, 20, .55f }, { Leader, 4, 3.f, 1 } } }, { "Mirror, mirror", { { Twins, 30, .4f }, { Carrier, 8, 1.5f, 2 } } },
					{ "Two by two", { { Chain, 26, .5f }, { Twins, 26, .5f, 2 } } }, { "Lost flip-flops", { { Twins, 40, .35f }, { Comber, 6, 2.f, 1 }, { Chain, 20, .6f, 4 } } } },
				{ // Twin Piers: dockers and passengers
					{ "All aboard", { { Carrier, 9, 1.3f }, { Kid, 12, .6f, 2 } } }, { "Dock workers", { { Heavy, 12, 1.f }, { Carrier, 5, 2.f, 2 } } },
					{ "Cargo day", { { Carrier, 12, 1.1f }, { Sneak, 10, 1.f, 2 } } }, { "Ferry's in", { { Surfer, 30, .4f }, { Carrier, 14, 1.f, 3 } } },
					{ "Customs check", { { Sneak, 24, .6f }, { Carrier, 14, 1.1f, 2 } } }, { "Cruise ship", { { Mum, 8, 1.8f }, { Carrier, 18, .9f, 1 }, { Kid, 36, .3f, 3 } } } },
				{ // Low Tide: whatever the sea leaves behind
					{ "Beachcombers' breakfast", { { Comber, 5, 2.4f }, { Surfer, 20, .6f, 1 } } }, { "Muddy boots", { { Heavy, 12, 1.f }, { Comber, 3, 3.f, 2 } } },
					{ "Night swim", { { Lullaby, 6, 2.4f }, { Noodles, 14, .8f, 2 } } }, { "Treasure map", { { Comber, 9, 1.6f }, { Sneak, 16, .8f, 2 } } },
					{ "Dark clouds", { { Kite, 28, .5f }, { Lullaby, 6, 2.6f, 2 }, { Balloon, 5, 2.4f, 3 } } }, { "Ghost ship", { { Sneak, 30, .5f }, { Van, 3, 5.f, 2 }, { Lullaby, 5, 3.f, 1 } } } },
				{ // Slippery Slope: fast, and then faster
					{ "Sled race", { { Kid, 30, .4f }, { Leader, 3, 4.f, 1 } } }, { "Out of brakes", { { Roller, 11, .9f }, { Kid, 12, .5f, 4 } } },
					{ "Ski school", { { Leader, 5, 2.4f }, { Kid, 30, .35f, .5f } } }, { "Snowball fight", { { Kid, 44, .3f }, { Builder, 6, 2.2f, 2 } } },
					{ "Snowslide", { { Roller, 22, .7f }, { Heavy, 14, 1.f, 1 } } }, { "Downhill final", { { Roller, 20, .7f }, { Leader, 8, 2.f, 1 }, { Twins, 30, .4f, 3 } } } },
				{ // Sandcastle: builders everywhere
					{ "Buckets and spades", { { Kid, 24, .45f }, { Heavy, 6, 1.7f, 2 } } }, { "Kitchen equipment", { { Pans, 5, 2.f }, { Kid, 20, .5f, 1 } } },
					{ "Planning permission", { { Builder, 8, 1.8f }, { Heavy, 8, 1.4f, 2 } } }, { "Royal guard", { { Pans, 14, 1.1f }, { Builder, 5, 2.6f, 1 } } },
					{ "Whole new town", { { Builder, 14, 1.2f }, { Mum, 6, 2.5f, 1 } } }, { "Storm the castle", { { Builder, 10, 1.6f }, { Pans, 12, 1.3f, 1 }, { Chain, 24, .5f, 3 } } } },
				{ // Rush Hour: traffic
					{ "Morning traffic", { { Surfer, 26, .45f }, { Carrier, 4, 2.4f, 2 } } }, { "Flat tires", { { Roller, 9, 1.1f }, { Surfer, 12, .7f, 2 } } },
					{ "Late for work", { { Leader, 7, 1.8f }, { Surfer, 30, .4f, .5f } } }, { "Traffic jam", { { Carrier, 16, .9f }, { Heavy, 10, 1.3f, 2 } } },
					{ "Bus strike", { { Chain, 30, .45f }, { Leader, 8, 1.9f, 1 } } }, { "Evening traffic", { { Van, 4, 4.f }, { Roller, 16, .9f, 1 }, { Surfer, 40, .3f, 2 } } } },
				{ // Short Cut: sneaky
					{ "Psst, this way", { { Surfer, 16, .7f }, { Sneak, 5, 1.8f, 2 } } }, { "Smugglers", { { Carrier, 8, 1.4f }, { Sneak, 6, 1.6f, 2 } } },
					{ "Somebody talked", { { Comber, 5, 2.2f }, { Sneak, 10, 1.1f, 1 }, { Kid, 16, .6f, 2 } } }, { "Through the back door", { { Sneak, 22, .6f }, { Pans, 7, 1.9f, 2 } } },
					{ "Nothing to see here", { { Sneak, 30, .5f }, { Balloon, 7, 1.9f, 2 } } }, { "Moving day", { { Sneak, 34, .45f }, { Carrier, 16, 1.f, 1 }, { Van, 2, 6.f, 3 } } } },
				{ // Four Winds: the sky
					{ "First gust", { { Kite, 16, .8f }, { Surfer, 12, .8f, 2 } } }, { "Lost balloons", { { Balloon, 6, 1.9f }, { Kite, 8, 1.f, 2 } } },
					{ "Crosswind", { { Kite, 20, .6f }, { Twins, 12, .8f, 2 } } }, { "Air show", { { Kite, 32, .45f }, { Balloon, 5, 2.4f, 1 } } },
					{ "North, south, east, west", { { Kite, 16, .6f }, { Heavy, 12, 1.f, 1 }, { Roller, 10, 1.2f, 2 }, { Noodles, 16, .7f, 3 } } }, { "Eye of the storm", { { Kite, 40, .35f }, { Balloon, 10, 1.6f, 1 }, { Lullaby, 6, 2.6f, 2 } } } }
			};
			return Every;
		}
		float Weight(const Set& S) { float W = 0; for (const Group& G : S.Groups) W += G.Count * Visitors[G.Type].Health; return W; }
		/** As many of them as the wave they stand in for is worth, in about the same time. */
		Set Fair(Set S, const Set& For)
		{
			const float Times = Weight(For) / std::max(1.f, Weight(S));
			for (Group& G : S.Groups) if (G.Count) { G.Count = std::max(1, int(std::lround(float(G.Count) * Times))); G.Gap = std::max(.28f, G.Gap / std::max(Times, .4f)); }
			S.Groups.erase(std::remove_if(S.Groups.begin(), S.Groups.end(), [](const Group& G) { return !G.Count; }), S.Groups.end());
			return S;
		}
		/** The Surfer king's own island: thirty waves on every level. His court comes back one by one, every third wave, and he comes last. */
		std::vector<Set> Court()
		{
			return {
				{ "Who's there?", { { Surfer, 14, .8f }, { Kid, 8, .6f, 5 } } },
				{ "Palace guard", { { Heavy, 6, 1.6f }, { Surfer, 12, .8f, 3 } } },
				{ "The van is back", { { Van, 1, 1, 4 }, { Kid, 12, .6f } } },
				{ "Royal kites", { { Kite, 14, .8f }, { Rubber, 8, .9f, 4 } } },
				{ "The king's nannies", { { Mum, 4, 2.6f }, { Kid, 26, .4f, .5f } } },
				{ "The captain is back", { { Captain, 1, 1, 4 }, { Noodles, 10, 1.f } } },
				{ "Court jesters", { { Twins, 16, .6f }, { Roller, 3, 2.6f, 3 } } },
				{ "Royal parcels", { { Sneak, 14, .8f }, { Carrier, 4, 2.2f, 3 } } },
				{ "The shark is back", { { Shark, 1, 1, 4 }, { Heavy, 10, 1.1f } } },
				{ "Balloons for the king", { { Balloon, 6, 1.8f }, { Surfer, 24, .5f } } },
				{ "Heralds", { { Leader, 6, 2.f }, { Chain, 20, .6f, .5f } } },
				{ "The giant is back", { { Giant, 1, 1, 4 }, { Twins, 14, .7f } } },
				{ "The royal kitchen", { { Pans, 9, 1.4f }, { Kid, 24, .4f, 2 } } },
				{ "Treasury", { { Comber, 6, 2.f }, { Carrier, 9, 1.4f, 2 } } },
				{ "The lord is back", { { Thermidor, 1, 1, 4 }, { Rubber, 18, .6f } } },
				{ "Royal architects", { { Builder, 8, 1.8f }, { Heavy, 12, 1.f, 2 } } },
				{ "The king's lullaby", { { Lullaby, 7, 2.f }, { Noodles, 22, .6f, 1 } } },
				{ "Brenda is back", { { Brenda, 1, 1, 4 }, { Kite, 16, .7f } } },
				{ "Chariot race", { { Roller, 18, .8f }, { Van, 1, 1, 4 } } },
				{ "Chain of command", { { Chain, 30, .5f }, { Leader, 7, 2.f, 1 } } },
				{ "The baggage is back", { { Baggage, 1, 1, 4 }, { Carrier, 10, 1.3f } } },
				{ "Fruit for the king", { { Melon, 8, 1.8f }, { Surfer, 36, .4f } } },
				{ "Royal air force", { { Kite, 36, .4f }, { Balloon, 7, 1.9f, 2 } } },
				{ "Klaus is back", { { Klaus, 1, 1, 4 }, { Pans, 9, 1.5f } } },
				{ "The whole staff", { { Mum, 7, 2.f }, { Carrier, 12, 1.f, 1 }, { Hitcher, 8, 1.5f, 2 }, { Twins, 24, .5f, 3 } } },
				{ "Last line of knights", { { Pans, 18, .9f }, { Heavy, 18, .9f, 2 } } },
				{ "Gouda is back", { { Gouda, 1, 1, 4 }, { Roller, 12, 1.1f } } },
				{ "A short silence", { { Kid, 50, .3f } } },
				{ "Red carpet", { { Leader, 9, 1.7f }, { Van, 3, 4.f, 2 }, { Hunter, 8, 1.5f, 3 }, { Chain, 26, .45f, 1 } } },
				{ "The Surfer king", { { King, 1, 1, 7 }, { Pans, 10, 1.3f }, { Captain, 1, 1, 24 }, { Kid, 40, .35f, 12 }, { Shark, 1, 1, 40 } } }
			};
		}
		void Close(Set& S)
		{
			S.Lead = S.Groups.front().Type;
			S.Count = 0; S.Coming.clear();
			for (const Group& G : S.Groups)
			{
				S.Count += G.Count;
				auto Known = std::find_if(S.Coming.begin(), S.Coming.end(), [&G](const Set::Some& K) { return K.Type == G.Type; });
				if (Known == S.Coming.end()) S.Coming.push_back({ G.Type, G.Count }); else Known->Count += G.Count;
				if (G.Type >= Van) S.Boss = std::max(S.Boss, G.Type);
			}
		}
	}
	// Who comes in wave 10, 20 and 30, island by island. The king always comes last.
	static const int Bosses[][3] = {
		{ Van, Captain, Thermidor },
		{ Van, Shark, Klaus },
		{ Van, Brenda, Baggage },
		{ Van, Giant, Thermidor },
		{ Captain, Shark, Klaus },
		{ Van, Captain, Baggage },
		{ Van, Brenda, Gouda },
		{ Van, Giant, Thermidor },
		{ Van, Brenda, Gouda },
		{ Captain, Shark, Klaus },
		{ Captain, Giant, Gouda },
		{ Van, Captain, Baggage }
	};
	static_assert(sizeof(Bosses) / sizeof(Bosses[0]) + ExtraMaps + FarMaps == Throne, "Bosses plus ExtraMaps and FarMaps must cover every regular island before Throne");
	/** For islands that players draw: the wave everybody meets, with Local for its boss. Past the written ones the last twenty come again, each round with more. */
	Set PlainWave(int Number)
	{
		static const std::vector<Set> All = Tables();
		Number = std::max(1, Number);
		if (Number <= int(All.size())) return All[size_t(Number-1)];
		const int Past = Number - int(All.size()) - 1, Times = std::min(Past / 20 + 1, 40);
		Set S = All[All.size() - 20 + size_t(Past % 20)];
		for (Group& G : S.Groups) if (G.Type != Local && G.Type < Van) { G.Count = std::min(80, int(float(G.Count) * (1 + .25f * float(Times)))); G.Gap = std::max(.28f, G.Gap / (1 + .25f * float(Times))); }
		return S;
	}
	void CloseWave(Set& S) { Close(S); }

	const Set& WaveAt(int Number, int Map)
	{
		if (Map == Homemade) return DrawnWave(Number);
		static const std::vector<std::vector<Set>> All = []
		{
			std::vector<std::vector<Set>> Every;
			const auto BuildIsland = [&](const int (&Three)[3], const std::vector<Set>& OwnSet)
			{
				auto T = Tables();
				for (int W = 0; W < int(T.size()); ++W)
				{
					for (Group& G : T[W].Groups) if (G.Type == Local) G.Type = W/10 < 3 ? Three[W/10] : King;
					Close(T[W]);
				}
				for (int N = 0; N < Parties && size_t(N) < OwnSet.size(); ++N)
				{
					T[size_t(When[N]-1)] = Fair(OwnSet[size_t(N)], T[size_t(When[N]-1)]);
					Close(T[size_t(When[N]-1)]);
				}
				Every.push_back(std::move(T));
			};
			for (size_t M = 0; M < sizeof(Bosses) / sizeof(Bosses[0]); ++M)
				BuildIsland(Bosses[M], M < Own().size() ? Own()[M] : std::vector<Set>{});
			for (int Slot = 0; Slot < ExtraMaps; ++Slot)
			{
				int Three[3] = {};
				ExtraBosses(Slot, Three);
				BuildIsland(Three, ExtraOwnWaves(Slot));
			}
			for (int Slot = 0; Slot < FarMaps; ++Slot)
			{
				int Three[3] = {};
				FarBosses(Slot, Three);
				BuildIsland(Three, FarWaves(Slot));
			}
			auto Last = Court();
			for (Set& S : Last) Close(S);
			Every.push_back(std::move(Last));
			return Every;
		}();
		const std::vector<Set>& Table = All[size_t(std::clamp(Map, 0, int(All.size())-1))];
		const int Full = int(Table.size());
		Number = std::max(1, Number);
		if (Number <= Full) return Table[size_t(Number-1)];
		// Endless: the last twenty waves again, each round with more riders, closer together.
		static std::mutex Lock;
		static std::map<int, Set> Made;
		const int Key = Number*Maps + std::clamp(Map, 0, Maps-1);
		std::lock_guard<std::mutex> Sync(Lock);
		auto Found = Made.find(Key);
		if (Found == Made.end())
		{
			const int Past = Number - Full - 1, Times = Past / 20 + 1;
			Set S = Table[size_t(Full - 20 + Past % 20)];
			for (Group& G : S.Groups)
			{
				const bool bBoss = G.Type >= Van;
				G.Count = bBoss ? G.Count + std::min(Times, 10) : std::min(80, int(G.Count * (1 + .25f * Times)));
				G.Gap = bBoss ? G.Gap : std::max(.28f, G.Gap / (1 + .25f * Times));
			}
			Close(S);
			Found = Made.emplace(Key, std::move(S)).first;
		}
		return Found->second;
	}
	float Growth(int Number, bool bBoss)
	{
		const float W = float(Number-1);
		return bBoss ? 1 + W*.2f + W*W*.012f : 1 + W*.16f + W*W*.028f;
	}
}
