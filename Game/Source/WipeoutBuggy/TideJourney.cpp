// The journey: the map with its forks, what lies between two islands, and what travels along.
#include "TideJourney.h"
#include "TideCurses.h"
#include <algorithm>
#include <cstdlib>

namespace Tide
{
	const StopRule Signs[StopRules] = {
		{ "No tricks", "check", -1, 0, "Nothing special. Enjoy it." },
		{ nullptr, nullptr, int(Curse::Fog) }, { nullptr, nullptr, int(Curse::Raincoats) }, { nullptr, nullptr, int(Curse::Boots) }, { nullptr, nullptr, int(Curse::Helmets) },
		{ nullptr, nullptr, int(Curse::Rent) }, { nullptr, nullptr, int(Curse::Kites) }, { nullptr, nullptr, int(Curse::Boxes) }, { nullptr, nullptr, int(Curse::Hats) },
		{ nullptr, nullptr, int(Curse::Stowaways) }, { nullptr, nullptr, int(Curse::Downhill) }, { nullptr, nullptr, int(Curse::Union) }, { nullptr, nullptr, int(Curse::Coffee) },
		{ nullptr, nullptr, int(Curse::Diva) },
		{ "No breaks", "no-speed-limit", -1, 3 }, { "Big trouble", "giant-mode", -1, 4 }, { "Hot sand", "hot-sauce", -1, 5 }, { "Small crew", "no-parking", -1, 8 }, { "Pay cut", "lucky-penny", -1, 1 }
	};
	const Harder Hards[HardSteps+1] = {
		{ "First trip", "Twenty lives, seven islands and one king." },
		{ "Big bosses", "Every boss has 30% more health." },
		{ "Small tank", "The tank sets out with four lives less." },
		{ "High season", "Shops charge a quarter more." },
		{ "Well fed", "All surfers have 12% more health." },
		{ "Cheap tape", "Repairs mend a third less." },
		{ "Strict rules", "Curses on islands are one step stronger." },
		{ "Long days", "Every island has one more wave." },
		{ "Bad luck", "On the way, things go wrong more often." },
		{ "Empty purse", "You land on every island with 15% less XP." },
		{ "The king's guest", "The king brings Brenda and Klaus." }
	};
	using D = Deed;
	const Encounter Encounters[Meetings] = {
		{ "Miracle polish", "sunscreen-slick", "A man sells tank polish from a suitcase. It smells of coconut.", {
			{ "Polish the tank", 7, { { D::Room, 3 } }, "It shines, and it holds three lives more.", { { D::Lives, -3 } }, "That was sun cream. The tank slid off the jetty." },
			{ "Drink it", 5, { { D::Lesson, 2 } }, "Your driver sees everything much clearer now.", { { D::Lives, -2 }, { D::Cash, 10 } }, "Your driver is sick. The man pays you not to tell anybody." } } },
		{ "The hitchhiker", "enemy-hitchhiker", "Somebody with a surfboard wants a lift to the next island.", {
			{ "Take him along", 6, { { D::Cash, 35 } }, "He pays well, and he leaves his board in the boot.", { { D::Hex, 1 } }, "He told all his friends where you are going." },
			{ "Honk and drive on", 10, { { D::Start, 10 } }, "You're early. That's worth 10% more XP on the next island." } } },
		{ "Seagull with a wallet", "seagull-thief", "A gull sits on a post. It has a wallet, and it isn't even its own.", {
			{ "Offer it chips", 8, { { D::Cash, 25 } }, "Fair trade. The gull is very happy.", { { D::Cash, -10 } }, "It took the chips. And your wallet." },
			{ "Chase it", 4, { { D::Cash, 60 } }, "It dropped everything and swore at you.", { { D::Lives, -2 } }, "It knows other gulls. Many other gulls." } } },
		{ "Lost luggage", "car-lost-luggage", "A suitcase goes round and round on the beach. Nobody wants it.", {
			{ "Open it", 6, { { D::Prize, 1 } }, "Somebody packed for exactly this trip!", { { D::Hex, 1 } }, "It was full of curses. Who packs curses?" },
			{ "Hand it in", 10, { { D::Cash, 15 } }, "The finder's reward is 15 dollars and a firm handshake." } } },
		{ "Driving school", "racing-stripes", "An old lady offers a lesson. Her car has no doors left.", {
			{ "The easy course", 10, { { D::Lesson, 1 } }, "Mirror, signal, splash. Very good." },
			{ "The other course", 5, { { D::Lesson, 3 } }, "Nobody has ever passed it before!", { { D::Lives, -3 } }, "Now your car has no doors either." } } },
		{ "The wishing well", "buoy-bell", "People throw money in. It's just a hole with water.", {
			{ "Throw in 20", 7, { { D::Cash, -20 }, { D::Prize, 1 } }, "Something comes flying back out!", { { D::Cash, -20 } }, "Plop." },
			{ "Take some out", 5, { { D::Cash, 40 } }, "Nobody saw that.", { { D::Cash, 20 }, { D::Hex, 2 } }, "Somebody saw that." } } },
		{ "Puncture", "spare-tire", "There's a fork in the road. It's an actual fork.", {
			{ "Mend it yourself", 5, { { D::Lesson, 1 } }, "Good as new. Your driver learned something.", { { D::Lives, -1 } }, "Well, now it's two forks." },
			{ "Call somebody, 15", 10, { { D::Cash, -15 }, { D::Lives, 3 } }, "They mended the tank as well. Nice people." } } },
		{ "Beach party", "disco-ball", "Loud music, free drinks, and everybody has a surfboard.", {
			{ "Dance", 5, { { D::Calm, 1 } }, "They liked you. No tricks on the next island.", { { D::Hex, 1 } }, "You stepped on somebody's foot. Everybody's foot." },
			{ "Pull the plug", 6, { { D::Start, 20 } }, "They all overslept. 20% more XP on the next island.", { { D::Lives, -3 } }, "Water fights are bad for a tank of water." } } },
		{ "Crystal ball", "crystal-ball", "For ten dollars she tells you the future.", {
			{ "Pay her", 8, { { D::Cash, -10 }, { D::Calm, 1 } }, "She knows a quiet day on the next island.", { { D::Cash, -10 } }, "She sees a person who is ten dollars poorer." },
			{ "Look for yourself", 4, { { D::Prize, 1 } }, "You see yourself with a prize. And there it is!", { { D::Lives, -2 } }, "You see a ball. It rolls off the table onto the tank." } } },
		{ "Garden gnome", "garden-gnome", "He stands in the middle of the road and says nothing.", {
			{ "Carry him aside", 7, { { D::Room, 2 } }, "There was a spare canister under him.", { { D::Lives, -2 } }, "He is made of concrete, and now your foot is flat." },
			{ "Wait", 5, { { D::Lesson, 1 }, { D::Cash, 10 } }, "Patience pays. Ten dollars, to be exact.", { { D::Start, -10 } }, "He won. You're late: 10% less XP on the next island." } } },
		{ "Pawn shark", "pawn-shark", "He wants to buy something of yours. He won't say why.", {
			{ "Sell him a prize", 10, { { D::Lose, 1 }, { D::Cash, 70 } }, "70 dollars! He already took one." },
			{ "Sell him a story", 6, { { D::Cash, 25 } }, "He cried. He paid.", { { D::Cash, -15 } }, "He told a better one, and you paid." } } },
		{ "Ice cream van", "car-ice-cream-truck", "It plays your song. It can't be a trap. Can it?", {
			{ "One for everybody", 8, { { D::Cash, -10 }, { D::Lives, 4 } }, "Everybody feels better. The tank too, somehow.", { { D::Cash, -10 } }, "Sold out. He keeps the money." },
			{ "The big one", 5, { { D::Lesson, 2 } }, "Brain freeze, and then pure genius.", { { D::Lives, -2 } }, "Just brain freeze." } } },
		{ "Shopping cart race", "car-shopping-cart", "Three grannies want to race you to the corner.", {
			{ "Race them", 5, { { D::Cash, 50 } }, "By a nose! They pay in coins.", { { D::Cash, -20 } }, "They do this every day. You don't." },
			{ "Cheer them on", 10, { { D::Lives, 2 } }, "They give you biscuits and two lives." } } },
		{ "Treasure map", "secret-map", "An X on a beach. It may also be a coffee stain.", {
			{ "Dig here", 5, { { D::Prize, 1 }, { D::Cash, 10 } }, "It was an X!", { { D::Start, -10 } }, "It was coffee. And now it's late." },
			{ "Sell the map", 10, { { D::Cash, 20 } }, "Somebody loves coffee stains." } } },
		{ "Rubber duck parade", "rubber-duck-army", "Hundreds of them. They have right of way.", {
			{ "Let them pass", 10, { { D::Lives, 2 } }, "The last one salutes. The tank feels better." },
			{ "Join in", 5, { { D::Prize, 1 } }, "They made you an honorary duck, with a prize.", { { D::Hex, 1 }, { D::Lives, 1 } }, "You quacked at the wrong duck." } } },
		{ "Roadworks", "road-works", "Closed until further notice. The notice is from last year.", {
			{ "Go through", 6, { { D::Start, 15 } }, "A short cut! 15% more XP on the next island.", { { D::Lives, -3 } }, "There was a hole. It was closed for a reason." },
			{ "Help out", 10, { { D::Cash, 20 } }, "Honest work for 20 dollars. How unusual." } } },
		{ "The goose", "goose-in-the-back", "It sits in your car. It wasn't there before.", {
			{ "Let it drive", 4, { { D::Lesson, 3 } }, "Your driver takes notes the whole way.", { { D::Cash, -25 } }, "It drove to a casino." },
			{ "Ask it to leave", 6, { { D::Cash, 20 } }, "It left an egg. A golden one, sort of.", { { D::Lives, -2 } }, "It said no. With its beak." } } },
		{ "Palace guard", "paper-crown", "The king wants to know what you want.", {
			{ "Just holidays", 5, { { D::Calm, 1 } }, "He believes you. No tricks on the next island.", { { D::Hex, 1 } }, "With a tank of water? Nice try." },
			{ "Your crown", 4, { { D::Prize, 1 }, { D::Room, 2 } }, "He laughed so hard that he gave you his lunch.", { { D::Hex, 2 } }, "The king doesn't find that funny." } } },
		{ "Yard sale", "shop-bin", "Everything must go. Most of it should have gone long ago.", {
			{ "A mystery box, 30", 9, { { D::Cash, -30 }, { D::Prize, 1 } }, "It's a good one!", { { D::Cash, -30 } }, "It's a smaller box." },
			{ "An old canister, 15", 10, { { D::Cash, -15 }, { D::Room, 3 } }, "It fits! The tank holds three lives more." } } },
		{ "Airmail", "paper-airplane", "A paper plane lands on the bonnet. 'Help, I'm stuck on an island. It's lovely.'", {
			{ "Write back", 7, { { D::Calm, 1 } }, "He knows the next island well. No tricks there.", { { D::Cash, -5 } }, "The stamp was five dollars." },
			{ "Keep the paper", 7, { { D::Room, 1 }, { D::Cash, 10 } }, "It patches a hole, and ten dollars were folded into it.", { { D::Cash, -10 } }, "It was a parking ticket." } } }
	};

	namespace
	{
		/** The same for the same numbers, on every computer. */
		unsigned Mix(unsigned A, unsigned B) { unsigned H = (A ^ (B*2654435761u)) * 2246822519u; H ^= H >> 15; H *= 3266489917u; return H ^ (H >> 13); }
		/** Islands for each column, and how many waves of a usual game are behind it. Extension Cord is missing: with so few waves there is no time to lay cables, and four out of five robots were lost there. */
		const std::vector<int> Where[Stops] = { { 0, 1, 2 }, { 0, 1, 2, 3, 4, 12 }, { 2, 3, 4, 5, 6, 12, 18, 21 }, { 4, 5, 6, 7, 8, 13, 15, 18, 21 }, { 7, 8, 9, 13, 14, 15, 20 }, { 9, 10, 11, 14, 17, 19, 20, 22, 23 }, { Throne } };
		constexpr int Behind[Stops] = { 0, 4, 8, 12, 16, 20, 24 }, Long[Stops] = { 8, 8, 9, 10, 10, 11, 12 };
		/** XP to land with: what somebody would have put into towers by then. */
		constexpr int Purse[Stops] = { 320, 900, 1550, 2300, 3200, 4200, 5600 };
		/** A driver has seven islands to grow up, not one. */
		float Wits = .6f, Boldness = .9f;
		float Tough[Stops] = { .95f, .95f, .9f, .88f, .86f, .92f, 1.13f };
		const std::vector<int> Chiefs[Stops] = { { Van, Captain }, { Van, Captain, Shark }, { Captain, Shark, Giant, Klaus }, { Shark, Giant, Brenda, Thermidor }, { Brenda, Thermidor, Baggage, Klaus }, { Baggage, Klaus, Gouda, Thermidor }, { King } };
		struct Rolls
		{
			unsigned S;
			int operator()(int Most) { S = S*1664525u + 1013904223u; return Most > 0 ? int((S >> 9) % unsigned(Most)) : 0; }
			template<class T> const T& Of(const std::vector<T>& All) { return All[size_t((*this)(int(All.size())))]; }
		};
		using Chart = std::vector<std::vector<Stop>>;
		Chart Draw(unsigned Seed, int Step)
		{
			Rolls R{ Mix(Seed,77) };
			Chart C(Stops, std::vector<Stop>(Lanes));
			for (int Col = 0; Col < Stops; ++Col)
			{
				const bool bLast = Col == Stops-1;
				// Three different islands side by side, and none that stood in the last two columns.
				std::vector<int> Maps_ = Where[Col];
				if (!bLast) for (int Back = 1; Back <= 2 && Col >= Back; ++Back) for (const Stop& O : C[size_t(Col-Back)]) if (int(Maps_.size()) > Lanes) Maps_.erase(std::remove(Maps_.begin(),Maps_.end(),O.Map),Maps_.end());
				std::vector<int> Ways;
				for (int L = 0; L < Lanes; ++L)
				{
					Stop& S = C[size_t(Col)][size_t(L)];
					if (bLast && L != 1) continue;
					const int I = R(int(Maps_.size())); S.Map = Maps_[size_t(I)]; if (Maps_.size() > 1) Maps_.erase(Maps_.begin()+I);
					S.Waves = Long[Col] + (Step >= 7 ? 1 : 0);
					S.Boss = R.Of(Chiefs[Col]);
					// The first islands are easy to read. Later ones always have something.
					S.Sign = bLast ? 0 : Col == 0 ? (L == 1 ? 0 : 1 + R(StopRules-1)) : 1 + R(StopRules-1);
					// A first journey leaves time between the waves on its first three islands.
					const auto Hurried = [&](int Sign) { return Step == 0 && Col < 3 && Signs[Sign].Play == 3; };
					for (int Again = 0; Again < 20 && S.Sign && (Hurried(S.Sign) || (Signs[S.Sign].Hex == int(Curse::Rent) && Col < 2) || (Signs[S.Sign].Play == 8 && Col > 4)); ++Again) S.Sign = 1 + R(StopRules-1);
					for (int O = 0; O < L; ++O) if (S.Sign && C[size_t(Col)][size_t(O)].Sign == S.Sign) S.Sign = 1 + (S.Sign % (StopRules-1));
					if (Hurried(S.Sign)) ++S.Sign;
					S.Rank = std::min(CurseTop, (Col >= 4 ? 2 : 1) + (Step >= 6 ? 1 : 0));
					const int G = R(10);
					S.Gets = bLast ? Bounty::Cash : G < 5 ? Bounty::Prize : G < 7 ? Bounty::Cash : G < 9 ? Bounty::Lesson : Bounty::Lives;
					S.Much = S.Gets == Bounty::Prize ? R(Prizes) : S.Gets == Bounty::Cash ? 50 + 10*R(4) : S.Gets == Bounty::Lesson ? 2 : 6;
					if (Col > 0)
					{
						const int W = R(10);
						S.Before = bLast ? Way::Repair : W < 4 ? Way::Shop : W < 6 ? Way::Repair : Way::Event;
						// Never the same thing on all three.
						if (L == 2 && C[size_t(Col)][0].Before == S.Before && C[size_t(Col)][1].Before == S.Before && !bLast) S.Before = S.Before == Way::Event ? Way::Shop : Way::Event;
					}
				}
			}
			for (int Col = 0; Col+1 < Stops; ++Col) for (int L = 0; L < Lanes; ++L)
			{
				int& To = C[size_t(Col)][size_t(L)].Roads;
				if (Col+2 == Stops) { To = 2; continue; }
				// To the one right ahead, and mostly to a neighbour as well.
				To = 1 << L; if (L == 1) To |= R(2) ? 1 : 4; else if (R(4)) To |= 2;
				if (L == 1 && R(3) == 0) To = 5;
			}
			// Everybody can be reached from somewhere.
			for (int Col = 1; Col+1 < Stops; ++Col) for (int L = 0; L < Lanes; ++L)
			{
				int From = 0; for (const Stop& S : C[size_t(Col-1)]) From |= S.Roads;
				if (!(From >> L & 1)) C[size_t(Col-1)][size_t(L)].Roads |= 1 << L;
			}
			return C;
		}
		const Chart& ChartOf(unsigned Seed, int Step)
		{
			thread_local unsigned Had = 0; thread_local int At = -1; thread_local Chart C;
			if (At != Step || Had != Seed) { C = Draw(Seed,Step); Had = Seed; At = Step; }
			return C;
		}
		/** The waves of an island with its boss at the end and no other before. */
		std::vector<Set> WavesFor(const Stop& S, int Col, int Step)
		{
			std::vector<Set> All;
			for (int W = 1; W <= S.Waves; ++W)
			{
				Set O = WaveAt(Behind[Col]+W,S.Map);
				const bool bLast = W == S.Waves;
				O.Groups.erase(std::remove_if(O.Groups.begin(),O.Groups.end(),[](const Group& G) { return G.Type >= Van || G.Type == Local; }),O.Groups.end());
				if (O.Groups.empty()) O.Groups.push_back({ Surfer, 10+W, .9f });
				if (bLast)
				{
					O.Name = Visitors[S.Boss].Name;
					O.Groups.insert(O.Groups.begin(),{ S.Boss, 1, 1 });
					if (Step >= 10 && Col == Stops-1) { O.Groups.push_back({ Brenda, 1, 1, 12 }); O.Groups.push_back({ Klaus, 1, 1, 26 }); }
				}
				O.Coming.clear(); O.Count = 0; O.Boss = -1;
				CloseWave(O);
				All.push_back(std::move(O));
			}
			return All;
		}
	}

	/** For harness/tide/journeys.cpp, to try other strengths. */
	void TryJourney(const float* V) { for (int I = 0; I < Stops; ++I) Tough[I] = V[I]; Boldness = V[Stops]; Wits = V[Stops+1]; }

	const char* LineOf(const Stop& S)
	{
		const StopRule& R = Signs[S.Sign];
		return R.Hex >= 0 ? Hexes[R.Hex].Line[std::clamp(S.Rank,1,CurseTop)-1] : R.Play ? Twists[R.Play].Line : R.Line;
	}
	std::string NameOf(const Stop& S)
	{
		const StopRule& R = Signs[S.Sign];
		return R.Hex >= 0 ? std::string(Hexes[R.Hex].Name) + " " + Roman(S.Rank) : R.Name;
	}

	Journey SetOut(unsigned Seed, int Step, int Driver)
	{
		Journey J;
		J.Seed = Seed ? Seed : 1; J.Step = std::clamp(Step,0,HardSteps); J.Driver = std::clamp(Driver,0,Heroes-1);
		if (J.Step >= 2) J.Lives = J.Full = 16;
		J.Cash = 20;
		return J;
	}
	unsigned Journey::Dice(unsigned Salt) const { return Mix(Mix(Seed,unsigned(Done)*131u+17u),Salt); }
	Stop Journey::At(int Column, int Lane) const { return Column >= 0 && Column < Stops && Lane >= 0 && Lane < Lanes ? ChartOf(Seed,Step)[size_t(Column)][size_t(Lane)] : Stop(); }
	Stop Journey::Here() const
	{
		Stop S = Path.empty() ? Stop() : At(int(Path.size())-1,Path.back());
		if (Try >= 0) S.Before = Way::Event;
		return S;
	}
	int Journey::Open() const { return Now != Stage::Map ? 0 : Path.empty() ? (1 << Lanes)-1 : Here().Roads; }
	bool Journey::Go(int Lane)
	{
		if (Lane < 0 || Lane >= Lanes || !(Open() >> Lane & 1)) return false;
		Path.push_back(Lane); Gone = 0; Answered = -1; bWell = false; Brought.clear();
		Now = Here().Before == Way::Straight ? Stage::Island : Stage::Visit;
		return true;
	}

	Ware Journey::Offer(int Which) const
	{
		Ware W; if (Which < 0 || Which >= Offers) return W;
		const auto Costs = [this](int P) { return Step >= 3 ? (P*5+3)/4 : P; };
		// Two prizes nobody has yet, and something useful.
		if (Which < 2)
		{
			// What was bought a moment ago still counts as free, or the other offers would change.
			Rolls R{ Dice(3) };
			std::vector<int> Two; for (int Deal = 0; Deal < 200 && Two.size() < 2; ++Deal) { const int I = R(Prizes); if (std::find(Two.begin(),Two.end(),I) == Two.end() && (!(Taken >> I & 1) || (Gone >> int(Two.size()) & 1))) Two.push_back(I); }
			if (int(Two.size()) <= Which) { W.Kind = Ware::SomeLives; W.Much = 4; W.Price = Costs(30); return W; }
			W.Kind = Ware::APrize; W.Much = Two[size_t(Which)]; W.Price = Costs(55 + int(Dice(9u+unsigned(Which)))%3*5);
			return W;
		}
		switch (Dice(5) % 5)
		{
		case 0: W = Ware{ Ware::ALesson, 1, Costs(25) }; break;
		case 1: W = Ware{ Ware::SomeLives, 5, Costs(30) }; break;
		case 2: W = Ware{ Ware::MoreRoom, 3, Costs(35) }; break;
		case 3: W = Ware{ Ware::EarlyStart, 25, Costs(25) }; break;
		default: W = Ware{ Ware::QuietDay, 1, Costs(25) }; break;
		}
		if (W.Kind == Ware::QuietDay && !Here().Sign) W = Ware{ Ware::SomeLives, 5, Costs(30) };
		return W;
	}
	bool Journey::Buy(int Which)
	{
		if (Now != Stage::Visit || Here().Before != Way::Shop || Which < 0 || Which >= Offers || (Gone >> Which & 1)) return false;
		const Ware W = Offer(Which);
		if (Cash < W.Price) return false;
		Cash -= W.Price; Gone |= 1 << Which;
		switch (W.Kind)
		{
		case Ware::APrize: Gain(W.Much); break;
		case Ware::ALesson: Do({ Deed::Lesson, W.Much },0); break;
		case Ware::SomeLives: Do({ Deed::Lives, W.Much },0); break;
		case Ware::MoreRoom: Do({ Deed::Room, W.Much },0); break;
		case Ware::EarlyStart: Do({ Deed::Start, W.Much },0); break;
		case Ware::QuietDay: Do({ Deed::Calm, 1 },0); break;
		}
		return true;
	}
	int Journey::Mends() const { const int All = std::max(4,Full*2/5); return Step >= 5 ? (All*2+2)/3 : All; }
	bool Journey::Mend(int Which)
	{
		if (Now != Stage::Visit || Here().Before != Way::Repair || Answered >= 0 || Which < 0 || Which > 1) return false;
		Answered = Which; bWell = true; Brought.clear();
		Do(Which ? Outcome{ Deed::Lesson, 2 } : Outcome{ Deed::Lives, Mends() },0);
		return true;
	}
	int Journey::Event() const
	{
		if (Try >= 0 && Try < Meetings) return Try;
		// None comes twice in a journey: they're dealt like cards.
		std::vector<int> All; for (int I = 0; I < Meetings; ++I) All.push_back(I);
		Rolls R{ Mix(Seed,4242) };
		for (int I = Meetings-1; I > 0; --I) std::swap(All[size_t(I)],All[size_t(R(I+1))]);
		return All[size_t(Done % Meetings)];
	}
	int Journey::LuckOf(int Which) const { const int L = Encounters[Event()].Answers[Which].Luck; return L >= 10 ? 10 : L - (Step >= 8 ? 1 : 0); }
	bool Journey::Can(int Which) const
	{
		for (const Outcome& E : Encounters[Event()].Answers[Which].Good) if ((E.What == Deed::Cash && E.Much < 0 && Cash < -E.Much) || (E.What == Deed::Lose && !Taken)) return false; // can't pay for that, or has nothing to sell
		return true;
	}
	bool Journey::Answer(int Which)
	{
		if (Now != Stage::Visit || Here().Before != Way::Event || Answered >= 0 || Which < 0 || Which > 1) return false;
		const Reply& A = Encounters[Event()].Answers[Which];
		if (!Can(Which)) return false;
		Answered = Which; bWell = int(Dice(21u+unsigned(Which)) % 10) < LuckOf(Which); Brought.clear();
		unsigned Salt = 31;
		for (const Outcome& E : bWell ? A.Good : A.Bad) Do(E,Salt++);
		return true;
	}
	void Journey::Gain(int Prize)
	{
		if (Prize < 0 || Prize >= Prizes || (Taken >> Prize & 1)) { Cash += 40; Brought.push_back({ Deed::Cash, 40 }); return; }
		Taken |= 1u << Prize;
		if (Tide::Prize(Prize) == Tide::Prize::Lives) { Full += 6; Lives += 6; }
		Brought.push_back({ Deed::Prize, Prize });
	}
	void Journey::Do(Outcome E, unsigned Salt)
	{
		const auto Any = [&](unsigned Bits) { std::vector<int> All; for (int I = 0; I < Prizes; ++I) if (Bits >> I & 1) All.push_back(I); return All.empty() ? -1 : All[size_t(Dice(Salt) % unsigned(All.size()))]; };
		switch (E.What)
		{
		case Deed::None: return;
		case Deed::Cash: E.Much = std::max(E.Much,-Cash); Cash += E.Much; break;
		// Nobody loses a journey on the road: one life always stays.
		case Deed::Lives: E.Much = std::clamp(E.Much,1-Lives,Full-Lives); Lives += E.Much; break;
		case Deed::Room: Full += E.Much; Lives += E.Much; break;
		case Deed::Lesson: E.Much = std::min(E.Much,TopLevel-Level); Level += E.Much; break;
		case Deed::Prize: Gain(Any(~Taken & ((1u << Prizes)-1))); return;
		case Deed::Lose:
			E.Much = Any(Taken); if (E.Much < 0) return;
			Taken &= ~(1u << E.Much);
			if (Prize(E.Much) == Prize::Lives) { Full = std::max(6,Full-6); Lives = std::min(Lives,Full); }
			break;
		case Deed::Hex: { const int C = int(Dice(Salt+7) % unsigned(Curses)); Hexes[C] = (unsigned char)std::min(CurseTop,Hexes[C]+E.Much); Brought.push_back({ Deed::Hex, C }); return; }
		case Deed::Start: Head += E.Much; break;
		case Deed::Calm: bCalm = true; break;
		}
		Brought.push_back(E);
	}
	bool Journey::Leave()
	{
		if (Now != Stage::Visit || (Here().Before != Way::Shop && Answered < 0)) return false;
		Now = Stage::Island; Try = -1; return true;
	}

	void Journey::Begin(Match& G) const
	{
		const Stop S = Here(); const int Col = int(Path.size())-1;
		if (!S.On()) return;
		const StopRule& R = Signs[bCalm ? 0 : S.Sign];
		G.Begin(S.Map,1,R.Play,Mix(Seed,unsigned(Col)+900u) | 1u);
		Extras& E = G.More;
		E.Waves = WavesFor(S,Col,Step); E.Shift = Behind[Col];
		E.Health = Tough[Col] * (Step >= 4 ? 1.12f : 1.f); E.Bosses = Boldness * (Step >= 1 ? 1.3f : 1.f);
		E.bNoPrizes = E.bNoBag = true; E.Wits = Wits;
		if (R.Hex >= 0) G.Hex(Curse(R.Hex),S.Rank);
		for (int I = 0; I < Curses; ++I) if (Hexes[I]) G.Hex(Curse(I),std::min(CurseTop,E.Ranks[I]+Hexes[I]));
		G.Taken = Taken;
		G.Full = Full; G.Life = Lives;
		G.Coins = int(float(Purse[Col]) * float(100+Head-(Step >= 9 ? 15 : 0)) / 100.f);
		if (const int H = G.Hire(Driver,G.Door()); H >= 0)
		{
			Structure& T = G.Towers[size_t(H)];
			T.Level = Level; T.Learned = Learned;
			for (int I = 0; I < TalentTiers; ++I) T.Talent[I] = Talents[I];
			G.Support();
		}
	}
	int Journey::Wage() const { return 30 + 3*int(Path.size()); }
	void Journey::Finish(const Match& G)
	{
		if (Now != Stage::Island || !G.Finished()) return;
		const Stop S = Here();
		Waves += G.State == Phase::Won ? G.Wave : G.Wave-1; Popped += G.Popped; Lost += G.Book.Leaked;
		Lives = std::max(0,G.Life); Full = std::max(G.Full,Lives);
		if (const int H = G.Hired(); H >= 0) { const Structure& T = G.Towers[size_t(H)]; Level = T.Level; Learned = T.Learned; for (int I = 0; I < TalentTiers; ++I) Talents[I] = T.Talent[I]; }
		Head = 0; bCalm = false; for (auto& H : Hexes) H = 0;
		Brought.clear();
		if (G.State != Phase::Won) { Now = Stage::Lost; return; }
		++Done;
		if (Done >= Stops) { Now = Stage::Won; return; }
		Now = Stage::Map;
		Do({ Deed::Cash, Wage() },0);
		switch (S.Gets)
		{
		case Bounty::Prize: Gain(S.Much); break;
		case Bounty::Cash: Do({ Deed::Cash, S.Much },0); break;
		case Bounty::Lives: Do({ Deed::Lives, S.Much },0); break;
		case Bounty::Lesson: Do({ Deed::Lesson, S.Much },0); break;
		}
	}

	std::string Journey::Write() const
	{
		std::string L;
		const auto Put = [&](long long V) { if (!L.empty()) L += ','; L += std::to_string(V); };
		Put(Seed); Put(Step); Put(int(Now)); Put(Done); Put(Lives); Put(Full); Put(Cash); Put(Driver); Put(Level); Put(Learned);
		for (const int T : Talents) Put(T);
		Put(Taken); Put(Head); Put(bCalm); Put(Gone); Put(Answered); Put(bWell); Put(Waves); Put(Popped); Put(Lost);
		L += ",p"; for (const int P : Path) L += char('0'+P);
		L += ",h"; for (const int H : Hexes) L += char('0'+H);
		return L;
	}
	bool Journey::Read(const std::string& Line)
	{
		std::vector<std::string> B(1);
		for (const char C : Line) if (C == ',') B.emplace_back(); else B.back() += C;
		if (B.size() != 24) return false;
		size_t At_ = 0; const auto Get = [&](long long Low, long long High) { const long long V = std::atoll(B[At_++].c_str()); return std::clamp(V,Low,High); };
		Journey J;
		J.Seed = unsigned(Get(1,0xffffffffll)); J.Step = int(Get(0,HardSteps)); J.Now = Stage(Get(0,int(Stage::Lost))); J.Done = int(Get(0,Stops));
		J.Lives = int(Get(0,999)); J.Full = int(Get(1,999)); J.Cash = int(Get(0,99999)); J.Driver = int(Get(0,Heroes-1)); J.Level = int(Get(1,TopLevel)); J.Learned = int(Get(0,100000));
		for (int& T : J.Talents) T = int(Get(-1,TalentChoices-1));
		J.Taken = unsigned(Get(0,(1ll << Prizes)-1)); J.Head = int(Get(-50,200)); J.bCalm = Get(0,1) != 0; J.Gone = int(Get(0,(1 << Offers)-1)); J.Answered = int(Get(-1,1)); J.bWell = Get(0,1) != 0;
		J.Waves = int(Get(0,9999)); J.Popped = int(Get(0,9999999)); J.Lost = int(Get(0,99999));
		const std::string& P = B[22]; const std::string& H = B[23];
		if (P.empty() || P[0] != 'p' || H.size() != size_t(Curses)+1 || H[0] != 'h') return false;
		for (size_t I = 1; I < P.size(); ++I) { const int L = P[I]-'0'; if (L < 0 || L >= Lanes || J.Path.size() >= size_t(Stops) || !J.At(int(J.Path.size()),L).On()) return false; J.Path.push_back(L); }
		for (int I = 0; I < Curses; ++I) J.Hexes[I] = (unsigned char)std::clamp(H[size_t(I)+1]-'0',0,CurseTop);
		// A tank that is on the way somewhere has to be on the map.
		const int Want = J.Done + (J.Now == Stage::Visit || J.Now == Stage::Island || J.Now == Stage::Lost ? 1 : 0);
		if (int(J.Path.size()) != Want || J.Lives > J.Full || (J.Lives == 0 && !J.Over())) return false;
		*this = std::move(J);
		return true;
	}
}
