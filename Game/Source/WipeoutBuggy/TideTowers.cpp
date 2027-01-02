// Towers: what they cost, their upgrade paths, merges and selling. What they do is in TideAttack.cpp.
#include "TideDefense.h"
#include "TideLegends.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Kit Kits[Kinds+1] = {
		{ "Water cannon", "cannon", "Flood", "Pressure", "Soaks groups. Wet surfers take double zap damage.", 70, 200, .85f, 9, Water, true },
		{ "Freezer", "freezer", "Blizzard", "Ice beam", "Slows everyone it hits and freezes the one in front.", 65, 190, 1.05f, 7, Cold, true },
		{ "Giant fan", "gusto", "Hurricane", "Tailwind", "Blows a group back and flyers to the ground.", 80, 205, 1.35f, 9, Wind, true },
		{ "Lightning", "livewire", "Storm", "Overcharge", "Jumps between surfers. Loves a good soaking.", 95, 215, 1.1f, 12, Shock, true },
		{ "Decoy", "decoy", "Superstar", "Stuntman", "Surfers stop to fight over a handbag. Troublemakers pick on it first.", 60, 180, 1.8f, 8, Blow, false },
		{ "Whirlpool", "whirlpool", "Spin cycle", "Plughole", "Pulls a group together into one wet heap.", 105, 205, 2.5f, 13, Water, false },
		{ "Ramp tower", "ramp", "Stunt show", "Kickboxer", "Heavy coconuts knock one surfer back.", 80, 205, 1.15f, 27, Blow, false },
		{ "Lighthouse", "lighthouse", "Searchlight", "Lookout", "Burns from far away and sees what others can't.", 110, 290, 1.5f, 14, Heat, true },
		{ "Lifeguard", "lifeguard", "Patrol", "Rescue", "Tackles runners two at a time and patches up the tank.", 95, 190, 1.4f, 13, Blow, false },
		{ "Max Volume", "max", "Big talk", "Audiobook", "Never shoots. Towers around him hit harder and stay awake.", 120, 200, 1, 0, 0, false },
		{ "Auntie Ouch", "ouch", "Playtime", "Sharp lessons", "Puts sleeping urchins on the road. Armour doesn't help.", 75, 170, 1.6f, 18, Spine, false },
		{ "Sublet", "sublet", "Property", "Always moving", "Pinches whoever has the most health.", 115, 210, 1.4f, 36, Blow, false, Aim::Strong },
		{ "Tank Topps", "topps", "Team spirit", "Star signing", "Whoever gets a free shirt fights for you.", 100, 210, 2.5f, 11, Blow, false },
		{ "Norbert", "norbert", "Scenic route", "Rush hour", "Sends a surfer a long way back down the road.", 100, 185, 2.5f, 14, Blow, false },
		{ "Clamantha", "clamantha", "Savings", "Loan shark", "Pays a bonus after every wave.", 165, 170, 2.4f, 0, Blow, true, Aim::Strong },
		{ "Hero", "hero", "", "", "Gets better by itself after every wave.", 0, 200, 1, 10, 0, true }
	};
	const int StepCost[Steps] = { 45, 75, 150, 330, 700, 1500 };
	const Rung Rungs[Kinds][2][Steps] = {
		{ // Water cannon
			{ { "Wide spray", "Each blast hits a wider area" }, { "Soapy water", "Surfers slide back a little" }, { "Twin barrels", "Two barrels, each at its own group" },
			  { "Rolling waves", "Every blast rolls up the road as a wave" }, { "Monster waves", "Bigger waves that carry the big ones too" }, { "Tsunami Machine", "Ability: flood every road from end to end", 40 } },
			{ { "Long lance", "Reaches farther" }, { "High pressure", "Hits much harder" }, { "Cutting jet", "Cuts through everyone in a line" },
			  { "Boiling water", "Hit surfers keep burning" }, { "Sharpshooter", "Far reach, and huge hits on the strongest" }, { "Boss Melter", "A constant beam that grows hotter on one target" } } },
		{ // Freezer
			{ { "Deep chill", "Slows more" }, { "Icy roads", "Everyone in reach is always a bit slower" }, { "Giant snowballs", "Big snowballs that really hurt" },
			  { "Snowmen", "Snowmen block the road" }, { "Snowstorm", "Everyone in reach is slowed and hurt all the time" }, { "Ice Age", "Ability: freeze the whole island", 45 } },
			{ { "Spyglass", "Reaches farther" }, { "Longer freeze", "Frozen for longer" }, { "Constant beam", "Holds one surfer frozen and hurts it" },
			  { "Double damage", "Whoever it freezes takes double damage from everything" }, { "Ice burst", "Whoever it freezes explodes into ice" }, { "Absolute Zero", "Ability: freeze the strongest, even a boss, and shatter it", 35 } } },
		{ // Giant fan
			{ { "Longer reach", "Reaches farther" }, { "Stronger push", "Pushes farther" }, { "Lift off", "Lifts small surfers and drops them" },
			  { "Tornado", "Sends a tornado up the road" }, { "Twin tornadoes", "Two at a time, and they carry the big ones" }, { "Category 6", "Ability: blow everyone in reach far back", 40 } },
			{ { "Fresh breeze", "Towers nearby work a bit faster" }, { "Updraft", "Towers nearby can hit flyers" }, { "Flyer catcher", "Pulls flyers down from far away" },
			  { "Wind tunnel", "Lands every gust as a heavy blast" }, { "Long arms", "Towers nearby reach farther" }, { "Flying Circus", "Ability: towers nearby work twice as fast", 40 } } },
		{ // Lightning
			{ { "Bigger zap", "Hits harder" }, { "Jumping sparks", "Jumps to twice as many" }, { "Wet and wild", "Wet surfers shock everyone near them" },
			  { "Storm cloud", "A storm cloud hangs over the road" }, { "Cloudy day", "Three clouds at once" }, { "Big Bang", "Ability: one strike hits everyone on the island", 40 } },
			{ { "Quick charge", "Fires faster" }, { "Stunner", "Hits stop surfers for a moment" }, { "One huge bolt", "Stops jumping and hits one with a huge bolt" },
			  { "Power lines", "Towers nearby work faster" }, { "Overload", "The bolt goes for the strongest and hits bosses harder" }, { "Mega Battery", "Ability: let out all the power saved since last time", 25 } } },
		{ // Decoy
			{ { "Spotlights", "Fools surfers from farther away" }, { "Autographs", "They queue for longer, and more of them" }, { "Paparazzi", "Camera flashes hurt everyone who stops" },
			  { "Fan club", "The big ones fall for it too" }, { "Souvenir shop", "Fans pay 2 XP extra when they wipe out" }, { "World Premiere", "Ability: everyone walks back to see the show", 45 } },
			{ { "Boxing gloves", "Whoever pokes it gets punched" }, { "Crash helmet", "Punches more often" }, { "Wobble man", "Topples onto everyone around him" },
			  { "Ten-ton bottom", "Lands harder and wider" }, { "Firework shorts", "Every landing burns" }, { "Blockbuster", "Ability: rocket onto the biggest group", 30 } } },
		{ // Whirlpool
			{ { "Wider bowl", "Bigger pools, and dizzy surfers take more damage" }, { "Stir it up", "Spins them for longer" }, { "Three of a kind", "Three whirlpools at once" },
			  { "Dizzy", "They swing their boards around and hit each other" }, { "Heavy duty", "The big ones get stuck and lose their armour" }, { "Maelstrom", "Ability: swallow everyone in reach, twice the damage", 40 } },
			{ { "Strong pull", "Hurts more" }, { "Soaked", "Stay wet for much longer" }, { "Plughole", "Nearly beaten surfers go down the drain" },
			  { "Big gulp", "Takes a big bite out of the strongest" }, { "Blocked pipes", "Whoever goes down comes up as a geyser" }, { "Royal Flush", "Ability: flush everyone in reach to the start, bosses halfway", 45 } } },
		{ // Ramp
			{ { "Springy ramp", "Knocks them farther" }, { "Score cards", "Every wipeout makes it shoot faster for a while" }, { "Ring of fire", "Burning coconuts burst" },
			  { "Ooooh!", "Every fifth shot makes everyone stop and stare" }, { "Stunt team", "Three shots at once" }, { "Perfect Ten", "Ability: ten stunt buggies land on the road", 30 } },
			{ { "Better aim", "Shoots farther" }, { "Heavy coconuts", "Hits harder" }, { "Bowling kick", "Kicks a surfer into everyone behind" },
			  { "One-two", "Two kicks at once" }, { "Heavy bowling", "Kicks the big ones too, and everybody lands harder" }, { "Golden Boot", "Ability: kick the strongest back to the sea, a boss almost halfway", 30 } } },
		{ // Lighthouse
			{ { "Brighter bulb", "Burns hotter" }, { "Follow spot", "A second beam" }, { "Magnifying glass", "Gets hotter the longer it stays on one" },
			  { "Sunburn", "Burning surfers set fire to each other" }, { "Second eye", "Four beams" }, { "High Noon", "A small sun. Everyone in reach burns" } },
			{ { "Binoculars", "Towers nearby reach farther" }, { "Signal flags", "Towers nearby see hidden surfers" }, { "Caught in the light", "Lit surfers take more damage from everything" },
			  { "High beams", "Lights up a whole group" }, { "Foghorn", "Ability: towers nearby fire at double speed", 35 }, { "All-Seeing Eye", "Every tower reaches farther and sees hidden surfers" } } },
		{ // Lifeguard
			{ { "Double shift", "A third lifeguard" }, { "Tough swim caps", "They hold on longer" }, { "Muscle Beach", "Strong enough for the big ones" },
			  { "Belly flop", "Every tackle splashes everyone around" }, { "Beach closed", "Six lifeguards who go farther" }, { "The Big Hunk", "Ability: carry off an armful and wrestle a boss", 35 } },
			{ { "First aid kit", "Patches up the tank more after each wave" }, { "On your marks", "Quicker, and farther" }, { "Rescue rings", "Big rings that stop a group" },
			  { "Life jackets", "Towers nearby can't be put out of action" }, { "Rescue helicopter", "Drops rings anywhere on the island" }, { "Nobody Gets Left Behind", "Saves the first eight surfers at the tank each wave (no bosses)" } } },
		{ // Max Volume
			{ { "Deep breath", "Towers nearby hit 22% harder" }, { "The long cable", "28% harder, and he reaches farther" }, { "Power suit", "Towers nearby hit 40% harder" },
			  { "Group hug", "Towers nearby hit 52% harder" }, { "Bestseller", "Towers nearby hit 66% harder" }, { "Maximum Volume", "85% harder. Ability: more than twice as hard for a while", 30 } },
			{ { "Side B", "The best tower nearby works 20% faster" }, { "Fast forward", "The best tower nearby works 35% faster" }, { "Box set", "The best three nearby work 35% faster" },
			  { "Podcast", "45% faster, and they hit 20% harder" }, { "Mail order", "Now for the best five, anywhere on the island" }, { "Live on Air", "60% faster, and every tower on the island hits harder" } } },
		{ // Auntie Ouch
			{ { "Bigger class", "More urchins" }, { "Field trip", "They walk farther before their nap" }, { "Hopscotch", "Whoever hops lands on the next one" },
			  { "Recess", "Urchins also roll straight at surfers" }, { "Sleepover", "A second class naps right by the tank" }, { "School's Out", "Ability: the whole school rolls up every road", 35 } },
			{ { "Extra pointy", "Steps hurt more" }, { "Splinters", "Whoever stepped on one limps" }, { "Big Sister", "Giant urchins that last for many steps" },
			  { "Growing pains", "Big Sister hurts more with every step" }, { "Steel toecaps", "Takes the armour off and hits the big ones harder" }, { "Please Sit Down", "Ability: a giant beanbag on the strongest. Not a beanbag", 25 } } },
		{ // Sublet
			{ { "Door knocker", "His claw hits harder" }, { "Housewarming", "Hot coals burn whoever he hits" }, { "Beach villa", "Sits on a whole group" },
			  { "Nosy neighbours", "Two old lobsters throw flowerpots too" }, { "Extension", "Flattens the big ones" }, { "Grand Hotel", "Ability: the strongest eight check in", 30 } },
			{ { "Running shoes", "Hits faster" }, { "Long lease", "Goes farther from home" }, { "Camper van", "Runs people over on the way" },
			  { "House keys", "His claw hits 50% harder" }, { "Flatmates", "Three small crabs come along" }, { "Worldwide Shipping", "Mails himself under the biggest group anywhere" } } },
		{ // Tank Topps
			{ { "Bigger squad", "Two shirts at once" }, { "Extra starch", "Shirts last longer" }, { "Triple shirt", "Three shirts at once" },
			  { "Pompoms", "The team hits everyone around them" }, { "Hand-me-downs", "The next one puts on a dropped shirt" }, { "Home Game", "Ability: a shirt for everyone in reach", 45 } },
			{ { "Size XL", "The team hits harder" }, { "Shin pads", "The team fights for longer" }, { "Team captain", "One captain who hits much harder" },
			  { "Size XXXL", "Big surfers can join the team too" }, { "Trophy cabinet", "Every wipeout adds time to the shirt" }, { "Transfer of the Century", "Ability: sign a boss for a few seconds", 45 } } },
		{ // Norbert
			{ { "Group ticket", "Two at a time" }, { "Scenic view", "The detour gets longer" }, { "Roundabout", "They walk round in a circle first" },
			  { "Guided tour", "Five at a time, too busy looking to protect themselves" }, { "Coach parties", "Eight at a time, and the big ones follow too" }, { "Spaghetti Junction", "Ability: everyone in reach goes round in circles", 40 } },
			{ { "Heavy signs", "Falling signs hurt" }, { "Wet paint", "They slip on the line and slow down" }, { "The Number 9", "A bus drives up the road and takes nobody along" },
			  { "Request stop", "They wait for the bus in one neat heap" }, { "Double-decker", "A wider bus that flattens the big ones" }, { "Rush Hour", "Ability: buses on every road", 35 } } },
		{ // Clamantha
			{ { "Long gloves", "Pays 26 XP after every wave" }, { "Bigger vault", "Pays 30 XP, plus up to 45 the later it gets" }, { "Gold card", "Pays 44 XP plus the extra" },
			  { "Coupons", "Upgrades near her cost 15% less" }, { "Rainy day fund", "Pays double while the tank is under half" }, { "Dividend Day", "Every wave one upgrade up to 700 XP is free" } },
			{ { "Small print", "Her shell snaps at surfers" }, { "Credit", "You may go 150 XP below zero" }, { "The loan shark", "He bites the strongest surfer" },
			  { "Better credit", "You may go 700 XP below zero" }, { "Repo men", "Takes the armour off everyone in reach" }, { "Hostile Takeover", "Ability: take a third of the strongest, a tenth of a boss", 20 } } }
	};
	const Guide Guides[Kinds] = {
		{ "Sprays a small group. Wet surfers take double damage from lightning.", { "Wider blasts and waves", "One long, hard jet" }, { ForCrowds, ForStrong }, { NoSign, ForFar } },
		{ "Slows everyone it hits and freezes the one in front.", { "Slows everyone in reach", "Freezes one, and that one takes more damage" }, { ForSlow, ForStrong }, { ForCrowds, NoSign } },
		{ "Blows a group back down the road, and flyers to the ground.", { "Pushes farther, then tornadoes", "Helps towers nearby, also against flyers" }, { ForCrowds, ForHelp }, { NoSign, ForFlyers } },
		{ "Jumps from surfer to surfer. Best against kites and wet surfers.", { "Jumps to more and more surfers", "One huge bolt" }, { ForCrowds, ForStrong }, { NoSign, ForHelp } },
		{ "Surfers stop here to fight over a handbag, while other towers shoot.", { "Stops more of them, for longer", "Punches back and falls on them" }, { ForSlow, ForCrowds }, { NoSign, NoSign } },
		{ "Pulls a group into one wet heap. Splashes then hit all of them.", { "Bigger pools, and more of them", "Pulls the weakened down the drain" }, { ForCrowds, ForStrong }, { NoSign, NoSign } },
		{ "Kicks heavy coconuts. Each hits one surfer hard and knocks them back.", { "Burning coconuts and more shots", "Harder kicks, farther away" }, { ForCrowds, ForStrong }, { NoSign, ForFar } },
		{ "Burns from far away, kites even more. Sees the ones who hide.", { "Hotter light and more beams", "Helps towers nearby see and reach farther" }, { ForCrowds, ForHelp }, { ForFar, ForFar } },
		{ "Tackles runners two at a time, and repairs the tank after each wave.", { "More and stronger lifeguards", "Stops groups and saves the tank" }, { ForCrowds, ForSlow }, { NoSign, ForHelp } },
		{ "Doesn't attack. Towers near him hit 15% harder and never fall asleep.", { "Towers nearby hit harder", "The best towers nearby work faster" }, { ForHelp, ForHelp }, { NoSign, NoSign } },
		{ "Puts spiny urchins on the road. They hurt, armour or not.", { "More urchins in more places", "Bigger urchins that hurt more" }, { ForCrowds, ForStrong }, { NoSign, ForCrowds } },
		{ "Pinches the surfer with the most health.", { "Hits harder and wider", "Faster, and walks anywhere" }, { ForStrong, ForStrong }, { ForCrowds, ForFar } },
		{ "Throws a free shirt. Whoever wears it fights for you for a while.", { "More surfers on your team", "Fewer players, but stronger ones" }, { ForCrowds, ForStrong }, { NoSign, NoSign } },
		{ "Sends one surfer a long way back down the road.", { "Sends back more, and farther", "A bus runs them over" }, { ForSlow, ForCrowds }, { NoSign, NoSign } },
		{ "Doesn't attack. Pays you 20 XP after every wave.", { "Pays more and more", "Lends you XP and starts to bite" }, { ForXp, ForStrong }, { NoSign, ForXp } }
	};
	const int Arrives[Kinds] = { Cannon, Ice, Zap, Fan, Decoy, Ramp, Whirlpool, Light, Guard, Urchin, Volume, Crab, Shirt, Signpost, Bank };
	// How much one more tower adds to a small team, in percent of the health its surfers may have: against crowds, the strong and flyers.
	static const short Adds[Kinds][2][Steps+1][3] = {
#include "TideStrength.inl"
	};
	int Rent(int Step) { constexpr int Each[Steps+1] = { 20, 26, 30, 44, 56, 72, 92 }; return Each[Step]; }

	const Recipe Recipes[Merges] = {
		{ Cannon, Ice, "Slushie Machine", "slushie-machine", "Blue slush floods the road. Everyone is stuck in it.", 6.5f, 0, 135, 1.5f, 0, .5f },
		{ Cannon, Fan, "Car Wash", "car-wash", "Giant brushes sweep the road back and scrub off armour.", 5.5f, 0, 170, 0, 170, 0 },
		{ Cannon, Zap, "Eel of Fortune", "eel-of-fortune", "Spins its wheel and shocks every wet surfer on the island.", 7, Anywhere, 75, .3f, 0, 0 },
		{ Cannon, Decoy, "Dunk Tank", "dunk-tank", "They line up to dunk it and get dunked themselves.", 4.5f, 155, 175, 2.2f, 0, 0 },
		{ Ice, Fan, "Snow Globe", "snow-globe", "Traps a group in a giant snow globe and shakes it.", 6, 110, 110, 2.4f, 0, 0 },
		{ Ice, Zap, "Frankenfridge", "frankenfridge", "Its snowmen come alive and march up the road hugging surfers.", 6.5f, 0, 20, .7f, 0, 0 },
		{ Ice, Decoy, "Free Samples", "free-samples", "Stuck to a giant ice cream by their tongues. They take more damage.", 7, 125, 40, 3, 0, 0 },
		{ Fan, Zap, "Bad Hair Day", "bad-hair-day", "Charges everyone up until they stick together. Flyers fall down.", 5.5f, 150, 85, .6f, 0, 0 },
		{ Fan, Decoy, "Wacky Walter", "wacky-walter", "Nobody can look away until he slaps them back up the road.", 4.2f, 155, 210, .8f, 340, 0 },
		{ Zap, Decoy, "Bug Zapper", "bug-zapper", "Can't resist the pretty light. Bzzt! One XP extra for each.", 6, 140, 105, .4f, 0, 0 },
		{ Whirlpool, Ramp, "Flume of Doom", "flume-of-doom", "In at the bottom of the slide, out at the top. Even the big ones.", 3.6f, 165, 330, .9f, 420, 0 },
		{ Light, Guard, "Speed Trap", "speed-trap", "NO RUNNING! Everyone stops and pays a fine.", 5.5f, 0, 100, 1.8f, 0, 0 },
		{ Volume, Whirlpool, "Go With the Flow", "go-with-the-flow", "They drift in a giant pool with their eyes closed.", 5.5f, 185, 130, 2.6f, 0, .5f },
		{ Volume, Ramp, "Good Coach, Bad Coach", "good-coach-bad-coach", "Half of them run back. The towers around get motivated.", 4.5f, 180, 190, 0, 310, 0 }
	};

	static float Extra(const Arm& W)
	{
		const int A = W.A, B = W.B;
		switch (W.Type)
		{
		case Cannon: return (B >= 1 ? 40.f : 0.f) + (B >= 5 ? 130.f : 0.f);
		case Ice: return B >= 1 ? 45.f : 0.f;
		case Fan: return A >= 1 ? 35.f : 0.f;
		case Decoy: return A >= 1 ? 40.f : 0.f;
		case Ramp: return B >= 1 ? 45.f : 0.f;
		case Light: return A >= 6 ? 20.f : 0.f;
		case Guard: return (A >= 5 ? 60.f : 0.f) + (B >= 2 ? 35.f : 0.f) + (B >= 5 ? Anywhere : 0.f);
		case Volume: return A >= 2 ? 50.f : 0.f;
		case Urchin: return A >= 2 ? 55.f : 0.f;
		case Crab: return (B >= 2 ? 60.f : 0.f) + (B >= 6 ? Anywhere : 0.f);
		default: return 0;
		}
	}
	float Rate(const Arm& W, int What)
	{
		if (What == BarReach) return std::min(10.f, std::max(.5f, (Kits[W.Type].Reach + Extra(W) + W.Top()*5.f - 130) / 30));
		const auto& Of = Adds[W.Type];
		const int Side = W.Lead(), Low = W.A < W.B ? W.A : W.B;
		// The side path adds its own little bit.
		const float V = float(Of[Side][W.Top()][What] + std::max(0, Of[1-Side][Low][What] - Of[0][0][What]));
		return V < 11 ? 0.f : std::min(10.f, 1.15f*std::log2(V/7));
	}
	float Structure::Reach(const Arm& W) const { return Star >= 0 ? (Cast[Role >= 0 ? Role : Star].Reach + float(Level)*5) * Far : (Kits[W.Type].Reach + Extra(W) + W.Top()*5.f + (bLegend ? LegendExtraReach(W.Type) : 0.f)) * Far; }
	float Structure::Reach() const { return Merge < 0 ? Reach(*this) : std::max(Reach(*this), Reach(Mate)); }

	Offer Structure::Next(int Path) const
	{
		Offer O;
		if (Path < 0 || Path > 1 || Star >= 0 || bLegend) return O;
		// In a merged tower each button belongs to one half and follows the path that half has gone farthest on.
		const Arm& W = Merge >= 0 && Path == 1 ? Mate : *this;
		const int Way = Merge >= 0 ? W.Lead() : Path;
		const int Now = Way ? W.B : W.A, Other = Way ? W.A : W.B;
		O.Title = Way ? Kits[W.Type].Right : Kits[W.Type].Left;
		O.Tier = Now;
		if (Now >= std::min(Steps, Roof)) return O;
		const Rung& R = Rungs[W.Type][Way][Now];
		O.Name = R.Name; O.Line = R.Line;
		O.Locked = Now >= SideSteps && Other > SideSteps;
		// Per hundred of the usual price, so that no path is a bargain or a waste.
		static const int Worth[Kinds][2] = {
			{ 130, 78 }, { 70, 110 }, { 138, 124 }, { 82, 86 }, { 86, 97 }, { 96, 96 }, { 84, 94 }, { 73, 106 },
			{ 92, 102 }, { 107, 122 }, { 92, 88 }, { 94, 96 }, { 76, 94 }, { 94, 98 }, { 138, 136 }
		};
		if (!O.Locked) O.Price = std::max(5, int(std::lround(StepCost[Now] * Worth[W.Type][Way] * Cheap / 500.f)) * 5);
		return O;
	}
	int Match::Credit() const
	{
		int Most = 0;
		for (const auto& T : Towers) for (const Arm* W : { static_cast<const Arm*>(&T), &T.Mate })
			if (W->Type == Bank) Most = std::max(Most, (T.bLegend || W->B >= 4) ? 700 : W->B >= 2 ? 150 : 0);
		return Most;
	}
	bool Match::Plan(int Index, int Path, int Step)
	{
		if (!Valid(Index) || Path < 0 || Path > 1 || Towers[size_t(Index)].Star >= 0 || Towers[size_t(Index)].bLegend) return false;
		Structure& T = Towers[size_t(Index)];
		const Offer Mine = T.Next(Path), Other = T.Next(1-Path);
		if (Step <= Mine.Tier || Step > std::min(Steps, T.Roof) || T.Goal[Path] == Step) { T.Goal[Path] = 0; return true; }
		if (T.Merge < 0 && Step > SideSteps)
		{
			if (Other.Tier > SideSteps) return false;
			T.Goal[1-Path] = std::min(T.Goal[1-Path], SideSteps);
		}
		T.Goal[Path] = Step;
		return true;
	}
	int Match::Strive()
	{
		if (Finished()) return -1;
		int Who = -1, Side = 0, Least = 0;
		for (int I = 0; I < int(Towers.size()); ++I) for (int Path = 0; Path < 2; ++Path)
		{
			Structure& T = Towers[size_t(I)];
			if (!T.Goal[Path]) continue;
			const Offer O = T.Next(Path);
			if (O.Tier >= T.Goal[Path] || !O.Price) { T.Goal[Path] = 0; continue; }
			if (Who < 0 || O.Price < Least) { Who = I; Side = Path; Least = O.Price; }
		}
		return Who >= 0 && Coins >= Least && Upgrade(Who,Side) ? Who : -1;
	}
	bool Match::Upgrade(int Index, int Path)
	{
		if (Finished() || More.bFixed || !Valid(Index)) return false;
		Structure& T = Towers[Index];
		const int Price = T.Price(Path);
		if (!Price || !Afford(Price)) return false;
		Arm& W = T.Merge >= 0 && Path == 1 ? T.Mate : T;
		const int Way = T.Merge >= 0 ? W.Lead() : Path;
		Coins -= Price; T.Paid += Price;
		++(Way ? W.B : W.A);
		Book.Tallest = std::max({ Book.Tallest,W.A,W.B });
		if (T.Merge < 0 && Way == 1 && T.B == 5 && (T.Type == Cannon || T.Type == Zap)) T.Prefer = Aim::Strong;
		Support();
		EffectAt(Cue::Build,T.Pos,T.Pos,T.Type,.4f);
		return true;
	}
	int Match::Worth(int Index) const
	{
		// In a puzzle nothing happened yet, so trying things out costs nothing.
		return More.Pads.empty() ? Towers[Index].Paid * 3 / 4 : Towers[Index].Paid;
	}
	bool Match::Sell(int Index)
	{
		if (Finished() || !Valid(Index) || Rule().Pure || More.bNoSelling || More.bFixed || Towers[Index].Star >= 0) return false;
		const int Refund = Worth(Index);
		if (Coins + Refund < 0)
		{
			int Left = 0;
			for (int I = 0; I < int(Towers.size()); ++I) if (I != Index)
				for (const Arm* W : { static_cast<const Arm*>(&Towers[I]), static_cast<const Arm*>(&Towers[I].Mate) })
					if (W->Type == Bank) Left = std::max(Left, (Towers[I].bLegend || W->B >= 4) ? 700 : W->B >= 2 ? 150 : 0);
			if (Coins + Refund < -Left) return false;
		}
		Coins += Refund;
		const unsigned Id = Towers[Index].Id;
		Things.erase(std::remove_if(Things.begin(), Things.end(), [Id](const Thing& X) { return X.Owner == Id; }), Things.end());
		Towers.erase(Towers.begin()+Index);
		Support();
		return true;
	}
	int Match::RecipeFor(int First, int Second) const
	{
		if (!Valid(First) || !Valid(Second) || First == Second || Rule().Apart) return -1;
		const auto& L = Towers[First];
		const auto& R = Towers[Second];
		if (L.Merge >= 0 || R.Merge >= 0 || L.bLegend || R.bLegend || L.Star >= 0 || R.Star >= 0 || Distance(L.Pos,R.Pos) > 280 || L.A+L.B < MergeNeeds || R.A+R.B < MergeNeeds) return -1;
		for (int I = 0; I < Merges; ++I)
		{
			const auto& M = Recipes[I];
			if ((M.A == L.Type && M.B == R.Type) || (M.B == L.Type && M.A == R.Type)) return I;
		}
		return -1;
	}
	int Match::Fuse(int First, int Second)
	{
		const int M = RecipeFor(First, Second);
		if (Finished() || More.bFixed || M < 0 || !Afford(Glue())) return -1;
		Structure& T = Towers[First];
		const Structure R = Towers[Second];
		Coins -= Glue(); T.Paid += Glue() + R.Paid;
		T.Mate = R;
		if (T.Type != Recipes[M].A) std::swap(static_cast<Arm&>(T), T.Mate);
		++Book.Merged;
		T.Merge = M; T.Kills += R.Kills; T.Dealt += R.Dealt; T.Ready = std::max(T.Ready, R.Ready); T.Special = 2; T.Under |= R.Under; T.Goal[0] = T.Goal[1] = 0;
		for (Thing& X : Things) if (X.Owner == R.Id) X.Owner = T.Id;
		EffectAt(Cue::Merge,R.Pos,T.Pos,M,.62f);
		Towers.erase(Towers.begin()+Second);
		Support();
		return First - (First > Second ? 1 : 0);
	}
	const Rung* Match::Ability(int Index, int Slot) const
	{
		if (!Valid(Index) || Slot < 0 || Slot > 1) return nullptr;
		const Structure& T = Towers[Index];
		if (T.Star >= 0) return T.Level < (Slot ? SecondTrick : FirstTrick) ? nullptr : Slot ? &Cast[T.Role].Second : &Cast[T.Role].First;
		if (Slot) return nullptr;
		for (const Arm* W : { static_cast<const Arm*>(&T), &T.Mate })
		{
			if (W->Type < 0) continue;
			for (int Way = 0; Way < 2; ++Way)
				for (int I = (Way ? W->B : W->A); I-- > 0;) if (Rungs[W->Type][Way][I].Cool > 0) return &Rungs[W->Type][Way][I];
		}
		return nullptr;
	}
}
