#pragma once
// What each puzzle is about. harness/tide/puzzles.cpp finds the places, the purse and the health for it, and writes TidePuzzleList.cpp.
#include "TidePuzzles.h"

namespace
{
	using namespace Tide;
	constexpr unsigned K(std::initializer_list<int> L) { unsigned B = 0; for (const int I : L) B |= 1u << I; return B; }
	struct Spec
	{
		const char *Name, *Ask, *Hint;
		int Map;
		unsigned Kinds;
		int Purse, Pads;
		/** The thing it is about: every good answer has one of each of these. */
		unsigned Must;
		std::vector<std::vector<Group>> Waves;
		int Shift = 4;
		/** How many of the places are special squares, and whether one of them is close to the tank. */
		int Squares = 0;
		bool bLast = false, bMerge = false;
		std::vector<std::pair<Curse, int>> Hexes = {};
		int Roof() const { return bMerge ? 4 : Shift >= 9 || Waves.size() > 2 ? 3 : 2; }
		int Start() const { return bMerge ? Purse : Pads <= 3 ? Pads*(Roof() > 2 ? 310 : 230) : Pads*(Roof() > 2 ? 250 : 190); }
	};
	const std::vector<Spec> Specs = {
		// One thing each, and two or three places.
		{ "Wet hair", "Fourteen surfers, three places.", "Lightning hurts wet surfers twice as much. Who makes them wet?", 0, K({ Cannon, Zap }), 300, 3, K({ Cannon, Zap }), { { { Surfer, 14, .9f } } } },
		{ "Kitchen duty", "Six sets of pots and pans. No lightning.", "Metal gets hot. What burns from far away?", 0, K({ Cannon, Ramp, Light }), 420, 3, K({ Light }), { { { Pans, 6, 3 } } } },
		{ "Look up", "Eight kites. Most towers only look at their feet.", "First they have to come down. Then anybody can hit them.", 0, K({ Fan, Ramp, Urchin }), 380, 3, K({ Fan }), { { { Kite, 8, 1.6f } } } },
		{ "Fragile", "Nine cardboard boxes, and somebody in each.", "One tower sees through cardboard, and tells the others.", 0, K({ Ramp, Zap, Light }), 420, 3, K({ Light }), { { { Sneak, 9, 1.5f } } } },
		{ "Bouncy", "Twelve rubber rings. Lightning and blows bounce off.", "Rubber goes stiff in the cold, and it hates anything sharp.", 1, K({ Zap, Ice, Urchin }), 380, 3, K({ Urchin }), { { { Rubber, 12, 1.1f } } } },
		{ "Two by two", "Six pairs of twins. Beat both, or one wakes the other.", "Hit both at once.", 0, K({ Cannon, Ramp, Crab }), 400, 3, 0, { { { Twins, 6, 2.2f } } } },
		{ "Coat check", "Four carriers, and four nippers in every coat.", "Somebody has to be there when the coats open.", 1, K({ Ramp, Crab, Cannon }), 480, 3, K({ Cannon }), { { { Carrier, 4, 4 } } } },
		{ "Spare tires", "Eight tire rollers, faster than anything else.", "Nobody can hold them. Blow them back to where they came from.", 2, K({ Fan, Ice, Decoy, Zap }), 400, 3, K({ Fan }), { { { Roller, 8, 1.6f } } } },
		{ "Holding hands", "Ten chain surfers. Nobody can push or stop them.", "Something has to jump along the chain.", 0, K({ Ice, Zap, Fan }), 360, 3, K({ Zap }), { { { Chain, 10, .8f } } } },
		{ "Pop", "Five balloon sellers. A hit pops only one balloon.", "Many small hits beat one big one.", 2, K({ Fan, Ramp, Urchin, Light }), 480, 3, 0, { { { Balloon, 5, 3.4f } } } },
		{ "Noodle soup", "Eight pool noodles. Blows do nothing much.", "What is the worst thing for foam?", 1, K({ Ramp, Crab, Urchin }), 380, 3, K({ Urchin }), { { { Noodles, 8, 1.6f } } } },
		{ "Mum's the word", "Three worried mums feed fifteen surfers.", "Beat the snacks first, or hit everybody at once.", 0, K({ Cannon, Zap, Ramp }), 460, 3, 0, { { { Mum, 3, 4.5f, 1 }, { Surfer, 15, .9f } } } },
		// Where a tower stands matters as much as what it is.
		{ "Front row", "Nine surfers and five nippers. One place is golden.", "Read what the painted squares give.", 1, K({ Cannon, Ramp, Ice }), 340, 3, 0, { { { Surfer, 9, 1 }, { Kid, 5, .7f, 6 } } }, 4, 1 },
		{ "Last stop", "Four melon dads stop before the end and throw.", "They stop right in front of the tank. Who waits there?", 3, K({ Cannon, Ramp, Crab }), 440, 3, 0, { { { Melon, 4, 3.2f } } }, 4, 0, true },
		{ "Crossroads", "Sixteen surfers walk past the same place twice.", "One good place counts double here.", 4, K({ Cannon, Ice, Ramp }), 380, 3, 0, { { { Surfer, 16, .8f } } } },
		{ "Both piers", "Two roads and only three places.", "Look for the place that reaches both roads.", 5, K({ Cannon, Zap, Light }), 460, 3, 0, { { { Surfer, 8, 1.2f, 0, 0 }, { Surfer, 8, 1.2f, 0, 1 } } } },
		{ "Hot feet", "Ten breakers run the last stretch.", "Hit them before they start running.", 3, K({ Ramp, Crab, Light }), 620, 4, 0, { { { Heavy, 10, 2 } } } },
		{ "Downhill", "Fourteen nippers and a slippery last bend.", "Hold them at the top.", 7, K({ Ice, Cannon, Ramp, Decoy }), 420, 3, 0, { { { Kid, 14, .6f } } } },
		{ "Peak hour", "They come from both ends. Six boards on each side.", "Everybody meets in the middle.", 9, K({ Cannon, Ramp, Whirlpool }), 560, 4, 0, { { { Surfer, 6, 1.2f, 0, 0 }, { Surfer, 6, 1.2f, 0, 1 }, { Heavy, 2, 3, 6 } } } },
		{ "The long way", "Seven breakers on the longest road of all.", "Send them back once, and they have to walk it again.", 2, K({ Ramp, Signpost, Crab }), 560, 3, K({ Signpost }), { { { Heavy, 7, 2.4f } } } },
		// Towers that help others.
		{ "Louder!", "Twelve surfers, two breakers, and one tower that never shoots.", "A good speech is worth a whole tower.", 0, K({ Volume, Ramp, Cannon }), 620, 4, K({ Volume }), { { { Surfer, 12, 1 }, { Heavy, 2, 4, 5 } } } },
		{ "Good night", "Three lullaby singers put your towers to sleep.", "Somebody here is far too loud to sleep.", 1, K({ Volume, Ramp, Cannon }), 620, 3, K({ Volume }), { { { Lullaby, 3, 4 }, { Surfer, 10, 1 } } } },
		{ "Freeze, then squeeze", "Five breakers with armour. Small hits are wasted.", "Hold them still and hit them hard.", 1, K({ Ice, Crab, Zap }), 560, 3, 0, { { { Heavy, 5, 2.6f } } } },
		{ "Handbags", "Ten surfers who can't walk past a handbag.", "Let them fight over it where it hurts.", 0, K({ Decoy, Urchin, Ramp }), 380, 3, K({ Decoy }), { { { Surfer, 10, .9f }, { Kid, 6, .6f, 5 } } } },
		{ "Down the drain", "Eighteen nippers, all at once.", "Pull them together first. Then one hit counts for all.", 2, K({ Whirlpool, Ramp, Zap }), 460, 3, K({ Whirlpool }), { { { Kid, 18, .35f } } } },
		{ "Free shirts", "Ten surfers against your own team.", "Whoever gets a shirt fights for you. Give them time to fight.", 1, K({ Shirt, Ramp, Ice }), 480, 3, K({ Shirt }), { { { Surfer, 10, 1.1f } } } },
		{ "Spikes and ice", "Six pots and pans. No lightning, no fire.", "Spines forget about armour, but not about pans. Slow them down.", 2, K({ Ice, Urchin, Ramp, Cannon }), 620, 4, 0, { { { Pans, 6, 2.6f } } } },
		{ "Rough seas", "Three builders and their sandcastles.", "Water washes sandcastles away.", 1, K({ Ramp, Cannon, Urchin }), 480, 3, K({ Cannon }), { { { Builder, 3, 4 }, { Surfer, 6, 1.2f, 3 } } } },
		// One boss each.
		{ "No parking", "One surf van, three places.", "It is big, slow and alone. Forget about crowds.", 0, K({ Cannon, Crab, Zap }), 520, 3, 0, { { { Van, 1, 1 } } }, 9 },
		{ "Captain on deck", "The kite captain comes alone.", "Bring him down to earth.", 1, K({ Fan, Crab, Ramp, Zap }), 640, 3, K({ Fan }), { { { Captain, 1, 1 } } }, 9 },
		{ "Fin", "A shark rider. Water does nothing to her.", "What should you never have in a bath?", 2, K({ Cannon, Zap, Ramp }), 620, 3, K({ Zap }), { { { Shark, 1, 1 } } }, 9 },
		{ "Big board", "The board giant hides behind his board.", "Wood burns.", 0, K({ Light, Ramp, Cannon }), 680, 3, K({ Light }), { { { Giant, 1, 1 } } }, 9 },
		{ "Butter side down", "Lord Thermidor, in full armour.", "Cook him.", 4, K({ Light, Ice, Crab, Zap }), 760, 3, K({ Light }), { { { Thermidor, 1, 1 } } }, 9 },
		{ "Goose chase", "Big Brenda lays eggs wherever she walks.", "Save something for the eggs.", 0, K({ Zap, Crab, Light, Cannon }), 760, 4, 0, { { { Brenda, 1, 1 } } }, 9 },
		{ "Lost luggage", "Excess Baggage packs up one of your towers.", "Two good ones are safer than a single great one.", 1, K({ Urchin, Crab, Zap }), 760, 4, 0, { { { Baggage, 1, 1 } } }, 9 },
		{ "Cuckoo", "Klaus, and everybody who runs when he strikes.", "Metal and springs. What runs through both?", 2, K({ Zap, Ramp, Urchin, Ice }), 800, 4, K({ Zap }), { { { Klaus, 1, 1 }, { Surfer, 8, 1.5f, 4 } } }, 9 },
		// Under a curse.
		{ "Everybody different", "Union rules: the second of a kind works half as fast.", "One of each.", 0, K({ Cannon, Zap, Ramp, Ice }), 640, 4, 0, { { { Surfer, 18, .8f }, { Heavy, 2, 3, 6 } } }, 4, 0, false, false, { { Curse::Union, 3 } } },
		{ "Pea soup", "Sea fog. Nobody sees a third of what they should.", "Closer to the road.", 1, K({ Cannon, Ramp, Light }), 480, 4, 0, { { { Surfer, 14, .9f } } }, 4, 0, false, false, { { Curse::Fog, 3 } } },
		{ "Raincoats", "They read the weather forecast: water does very little.", "Use the towers that don't need it.", 0, K({ Cannon, Ice, Crab, Ramp }), 560, 3, 0, { { { Surfer, 14, .9f } } }, 4, 0, false, false, { { Curse::Raincoats, 3 } } },
		{ "Good glue", "Swim rings that hold for two thirds of the road.", "Wait for them near the end.", 2, K({ Ramp, Zap, Cannon }), 460, 4, 0, { { { Surfer, 12, 1 } } }, 4, 0, false, false, { { Curse::Rings, 3 } } },
		{ "Strong coffee", "Nobody can be slowed down today.", "Then hit harder.", 1, K({ Ice, Crab, Ramp, Decoy }), 540, 3, 0, { { { Surfer, 10, 1 }, { Heavy, 2, 3, 4 } } }, 4, 0, false, false, { { Curse::Coffee, 3 } } },
		// Several waves, and one crew for all of them.
		{ "Sink and air", "First pans, then kites. One crew for both.", "Something has to work against both.", 0, K({ Zap, Light, Fan, Ramp }), 680, 3, 0, { { { Pans, 4, 3 } }, { { Kite, 7, 1.5f } } } },
		{ "Rubber and rope", "Rubber rings first, then a chain.", "What one tower can't hurt, the other one can.", 1, K({ Zap, Urchin, Ramp, Ice }), 620, 3, K({ Zap, Urchin }), { { { Rubber, 9, 1.1f } }, { { Chain, 9, .8f } } } },
		{ "No lightning", "Two boxes of pots and pans, and a crowd behind them.", "Heat for the metal, and something wide for the crowd.", 2, K({ Cannon, Light, Ramp, Urchin }), 760, 4, K({ Light }), { { { Pans, 4, 3 } }, { { Surfer, 16, .8f } } } },
		{ "Moving house", "Boxes, then breakers, then nippers.", "See, smash, soak.", 0, K({ Light, Ramp, Cannon, Crab }), 900, 4, K({ Light }), { { { Sneak, 7, 1.5f } }, { { Heavy, 4, 2.4f } }, { { Kid, 16, .5f } } } },
		{ "Air and sea", "Kites above, surfers below.", "Wind works on both.", 4, K({ Fan, Cannon, Ramp, Urchin }), 620, 4, K({ Fan }), { { { Kite, 6, 1.8f }, { Surfer, 10, 1, 1 } }, { { Kite, 8, 1.3f } } } },
		{ "Loud and louder", "Loudmouths make everybody run.", "Get the loud ones early.", 0, K({ Ramp, Zap, Cannon, Ice }), 620, 4, 0, { { { Leader, 2, 5 }, { Surfer, 14, .9f, 1 } }, { { Leader, 3, 3 }, { Kid, 10, .7f, 1 } } } },
		{ "Low water", "The sea picks a dry road, three times.", "Nobody knows which road is next. Stand where they meet.", 6, K({ Cannon, Zap, Ramp, Light }), 760, 4, 0, { { { Surfer, 9, 1 } }, { { Surfer, 11, .9f } }, { { Surfer, 13, .8f } } } },
		{ "Short cut", "Some of them know a shorter way.", "Guard the short one. The long one has time.", 10, K({ Cannon, Ramp, Zap }), 680, 4, 0, { { { Surfer, 14, 1 } }, { { Heavy, 5, 2.2f } } } },
		{ "Four winds", "Four roads, four places, one tank.", "All roads end at the same tank.", 11, K({ Cannon, Zap, Light, Ramp }), 860, 4, 0, { { { Surfer, 16, .9f } }, { { Kid, 16, .6f } } } },
		// Two towers in one.
		{ "Slush fund", "Twenty surfers, and enough XP for one great idea.", "Water and ice, in one machine.", 0, K({ Cannon, Ice }), 1000, 2, K({ Cannon, Ice }), { { { Surfer, 20, .6f }, { Heavy, 4, 2.5f, 3 } } }, 8, 0, false, true },
		{ "Spin to win", "Sixteen chain surfers and some pans. Two towers can be one.", "Water and lightning belong together. Really together.", 1, K({ Cannon, Zap }), 1000, 2, K({ Cannon, Zap }), { { { Chain, 16, .7f }, { Pans, 3, 4, 3 } } }, 8, 0, false, true },
		{ "Snow globe", "Ten breakers want to be shaken.", "Cold and wind, in a glass ball.", 2, K({ Ice, Fan, Ramp }), 1180, 3, K({ Ice, Fan }), { { { Heavy, 10, 1.8f } } }, 8, 0, false, true },
		{ "Slide of no return", "Nine breakers and the biggest slide on the beach.", "Something that sucks, something that throws.", 0, K({ Whirlpool, Ramp, Cannon }), 1180, 3, K({ Whirlpool, Ramp }), { { { Heavy, 9, 1.9f } } }, 8, 0, false, true },
		{ "No running", "Twelve tire rollers ignore every sign but one.", "A lighthouse and a lifeguard write tickets together.", 2, K({ Light, Guard, Ramp }), 1180, 3, K({ Light, Guard }), { { { Roller, 12, 1.1f } } }, 8, 0, false, true },
		{ "Bad hair day", "Twelve kites and ten surfers, all with wild hair.", "Wind and lightning. Hold on to your hat.", 1, K({ Fan, Zap, Ramp }), 1180, 3, K({ Fan, Zap }), { { { Kite, 12, 1.1f }, { Surfer, 10, 1, 2 } } }, 8, 0, false, true },
		{ "Pep talk", "Fourteen noodles and a very good coach.", "One praises, one kicks. Put them together.", 0, K({ Volume, Ramp, Urchin }), 1200, 3, K({ Volume }), { { { Noodles, 14, 1.1f } } }, 8, 0, false, true },
		// The end.
		{ "Old enemies", "The giant and the van, one after the other.", "Strong against one. Strong enough for two.", 3, K({ Light, Crab, Zap, Ramp }), 1100, 4, 0, { { { Van, 1, 1 } }, { { Giant, 1, 1 } } }, 9 },
		{ "Cheese board", "Planet Gouda eats whoever walks beside her.", "Many quick hits for the ring. Then heat.", 4, K({ Light, Zap, Urchin, Cannon }), 1100, 4, 0, { { { Gouda, 1, 1 }, { Surfer, 10, 1.2f, 2 } } }, 9 },
		{ "Your Majesty", "The Surfer king, five places, all your XP.", "Everything you have learned so far.", 12, K({ Cannon, Zap, Crab, Light, Volume }), 1500, 5, 0, { { { Surfer, 16, .7f } }, { { King, 1, 1 } } }, 12 }
	};
}
