// The islands, their roads and the waves.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Set Sets[Waves] = {
		{ "First splash", Surfer, Surfer, 10, 1.08f }, { "Lost the parents", Kid, Surfer, 17, .71f },
		{ "Hard hats", Surfer, Heavy, 19, .83f }, { "Van full of kids", Kid, Surfer, 18, .68f, Van },
		{ "Kite weather", Kite, Rubber, 23, .75f }, { "Mum brought snacks", Heavy, Mum, 24, .8f },
		{ "No running!", Kid, Leader, 36, .47f }, { "The captain cuts in", Kite, Heavy, 26, .68f, Captain },
		{ "Extra baggage", Rubber, Carrier, 33, .62f }, { "Boarding school", Surfer, Leader, 44, .45f },
		{ "Last bus home", Heavy, Kite, 38, .55f, Van }, { "King of the beach", Heavy, Mum, 38, .63f, King }
	};
	const Island Islands[Maps] = {
		{ "Sunscreen Bay", "Wide bends and one very popular beach." },
		{ "Cactus Crossing", "They sprint on hot sand. Watch the last stretch." },
		{ "Slippery Slope", "Short turns. The last bend goes downhill fast." }
	};
	void Trail::Layout(int Map)
	{
		const std::vector<Point> Corners[] = {
			{ {42,340}, {284,340}, {284,210}, {881,210}, {881,511}, {401,511}, {401,829}, {1180,829}, {1180,356}, {1370,356} },
			{ {42,734}, {300,734}, {300,235}, {631,235}, {631,829}, {1260,829}, {1260,238}, {926,238}, {926,545}, {1369,545} },
			{ {42,252}, {523,252}, {523,557}, {242,557}, {242,839}, {826,839}, {826,215}, {1258,215}, {1258,560}, {1054,560}, {1054,853}, {1370,853} }
		};
		const auto& Turns = Corners[Map];
		Length = 0; Nodes.clear(); Lengths.clear();
		const auto Add = [this](Point P)
		{
			if (!Nodes.empty()) Length += Distance(P, Nodes.back());
			Nodes.push_back(P); Lengths.push_back(Length);
		};
		Add(Turns.front());
		for (int I = 1; I+1 < int(Turns.size()); ++I)
		{
			const Point Bend = Turns[I];
			const auto Near = [Bend](Point P) { return Bend + (P-Bend) * std::min(.48f, 112.f / Distance(P,Bend)); };
			const Point A = Near(Turns[I-1]), B = Near(Turns[I+1]);
			for (int K = 0; K <= 10; ++K)
			{
				const float T = K * .1f;
				Add(A * ((1-T)*(1-T)) + Bend * (2*T*(1-T)) + B * (T*T));
			}
		}
		Add(Turns.back());
	}
	float Match::PaceAt(float Along) const
	{
		if (Map == 1 && Along > Road.Length*.82f) return 1.3f;
		if (Map == 2 && Along > Road.Length*.73f) return 1.5f;
		return 1.f;
	}
}
