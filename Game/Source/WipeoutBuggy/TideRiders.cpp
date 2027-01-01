// Whoever comes up the path: their table, how fast they go and what they get up to.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Visitor Visitors[Riders] = {
		// Name, picture, health, pace, pay, lives lost, traits, weak to, tough against, armour, tip
		{ "Surfer", "surfer", 36, 93, 3, 1, 0, 0, 0, 0, "Just a lot of them. While somebody still wears a swim ring, most hits bounce off." },
		{ "Nipper", "small", 24, 144, 2, 1, 0, 0, 0, 0, "Quick but weak." },
		{ "Breaker", "breaker", 99, 68, 5, 2, Armoured|Large, Heat, 0, 5, "Armour takes a bite out of every hit, and he puts towers out of action. Use big hits, spines or fire." },
		{ "Kite", "flyer", 52, 121, 4, 2, Flies, Wind, 0, 0, "Flies over most things. Fans blow him down, lightning and water reach him." },
		{ "Rubber", "rubber", 44, 88, 4, 1, 0, Spine|Cold, Shock|Blow, 0, "Lightning and blows bounce off. Spines and cold don't." },
		{ "Loudmouth", "leader", 65, 89, 5, 2, 0, 0, 0, 0, "Everyone near him runs faster. Get him first." },
		{ "Worried mum", "mum", 57, 79, 5, 2, 0, 0, 0, 0, "Her snacks heal everyone near her." },
		{ "Carrier", "carrier", 110, 69, 7, 3, Large, 0, 0, 0, "Four nippers in one coat. Beaten? They all come out." },
		{ "Pool noodles", "noodles", 90, 88, 5, 2, 0, Spine, Blow, 0, "His noodles soften every blow. Spines pop them." },
		{ "Pots and pans", "tough", 170, 72, 9, 3, Armoured, Shock|Heat, Spine, 11, "Kitchen armour all over. Metal loves lightning and gets hot." },
		{ "Cardboard sneak", "sneak", 48, 82, 5, 2, Hides, Water, 0, 0, "Towers don't see him in his box. Water and wind ruin it, a lighthouse sees through it." },
		{ "Get-along twins", "twins", 58, 90, 3, 1, 0, 0, 0, 0, "Beat both within a few seconds, or one wakes the other." },
		{ "Balloon seller", "balloon-seller", 100, 60, 7, 3, Flies, Spine, 0, 0, "Eight balloons, and no hit pops more than one. Use quick hits." },
		{ "Tire roller", "tire-roller", 62, 168, 6, 2, 0, Wind|Cold, 0, 0, "Very fast, and nobody can hold him. A push sends him far back." },
		{ "Lullaby singer", "lullaby", 84, 78, 6, 2, 0, 0, 0, 0, "Sings towers to sleep. Next to Max Volume they stay awake." },
		{ "Castle builder", "builder", 92, 74, 7, 2, 0, 0, 0, 0, "Leaves sandcastles full of nippers. Water washes them away." },
		{ "Melon dad", "melon-dad", 95, 72, 7, 2, 0, 0, 0, 0, "Stops before the end and throws melons at the tank. Keep a tower there." },
		{ "Beachcomber", "beachcomber", 78, 84, 4, 2, 0, 0, 0, 0, "Pockets what the others drop. Beat him and you get more back." },
		{ "Chain surfer", "chain", 64, 86, 4, 1, 0, Shock, 0, 0, "Hand in hand nobody can push or stop them. Break the chain." },
		{ "Sandcastle", "builder", 70, 0, 1, 0, Stays, Water, Spine, 0, "Nippers come out of it soon. Water washes it away." },
		{ "Goose egg", "small", 60, 0, 1, 0, Stays, Heat, 0, 0, "Two nippers hatch from it soon." },
		{ "Surf van", "boss-van", 700, 56, 50, 8, Chief|Large, 0, 0, 0, "Everything hurts more while its doors are open." },
		{ "Kite captain", "boss-kite-captain", 900, 65, 75, 10, Chief|Flies, Wind, 0, 0, "Flies, and darts ahead. A fan brings him down, and then he's soft." },
		{ "Shark rider", "boss-shark-rider", 1000, 62, 80, 10, Chief, Shock, Water, 0, "Dives under the path where only spines get her. Save the big hits." },
		{ "Board giant", "boss", 1500, 44, 90, 15, Chief|Large, Heat, 0, 0, "His shield is in front. Hit him from behind." },
		{ "Lord Thermidor", "boss-lord-thermidor", 1300, 54, 90, 15, Chief|Armoured|Large, Heat, Cold, 16, "Thick shell. Push him often enough and he lands on his back." },
		{ "Big Brenda", "boss-big-brenda", 1500, 58, 95, 15, Chief|Large, 0, Wind, 0, "Lays eggs on the way. They hatch if you leave them." },
		{ "Excess Baggage", "boss-excess-baggage", 1400, 43, 100, 20, Chief|Large, Spine, Blow, 0, "Packs up the nearest tower. Every suitcase that breaks lets a carrier out." },
		{ "Cuckoo Klaus", "boss-cuckoo-klaus", 1700, 47, 105, 20, Chief|Large, Shock, 0, 6, "On the hour everybody runs. Just before that everything hurts him more." },
		{ "Planet Gouda", "boss-planet-gouda", 1150, 46, 120, 25, Chief|Large, Heat, 0, 0, "Every hit breaks one thing in her ring, big or small. Then hit her belly." },
		{ "Surfer king", "boss-surfer-king", 2200, 49, 150, 30, Chief|Large, 0, 0, 4, "His waves put towers out of action, and he brings his court." }
	};

	// Whatever is different about a new arrival.
	void Match::Meet(Unit& U)
	{
		U.Id = ++Ids;
		U.Armour = Visitors[U.Type].Armour * (1 + float(Wave)*.05f);
		U.Trick = 2.5f + Roll()*1.5f;
		U.Own = U.Boss() || U.Type == Chain ? 1.f : .9f + Roll()*.2f;
		if (Rule().Boxes && !U.Boss() && !U.Is(Stays) && U.Id%5 == 0) U.Boxed = 1;
		if (U.Type == Gouda) U.Ring = 24 + Wave/2;
		if (U.Type == Castle || U.Type == Egg) { U.Trick = 5; U.Lane = 0; }
	}

	// A few times a second: who is near whom.
	void Match::Mingle()
	{
		std::vector<const Unit*> Loud, Chains;
		for (const Unit& U : Pack)
		{
			if (U.Away()) continue;
			if (U.Type == Leader) Loud.push_back(&U);
			if (U.Type == Chain) Chains.push_back(&U);
		}
		for (Unit& U : Pack)
		{
			U.Spur = 1; U.Linked = false;
			if (U.Type != Leader) for (const Unit* L : Loud) if (Distance(L->Pos,U.Pos) < 146) { U.Spur = 1.33f; break; }
			if (U.Type == Chain) for (const Unit* C : Chains) if (C != &U && C->Way == U.Way && std::fabs(C->Along-U.Along) < 75) { U.Linked = true; break; }
		}
	}

	float Match::Walk(const Unit& U) const
	{
		if (U.Down > 0 || U.Is(Stays)) return 0;
		float Pace = Visitors[U.Type].Pace * U.Own * Tune.Speed * Grades[Level].Pace * PaceAt(U.Along, U.Way) * U.Spur;
		Pace *= Rule().Pace * (Owns(Gift::Sandcastle) ? .985f : 1.f);
		return Rushed > 0 ? Pace*1.6f : Pace;
	}
	float Match::Stride(const Unit& U) const
	{
		const float Pace = Walk(U);
		if (Pace <= 0 || !U.Ashore) return Pace;
		if (U.Side > 0) return Pace * (1 - 1.7f*U.Mood());
		// The premiere, but bosses only stop to look.
		if (Curtain > 0 && !U.Linked) return U.Boss() ? Pace*.4f : -Pace*.9f;
		if (U.Type == Melon && U.Throws > 0 && U.Throws < 5) return 0;
		if (U.Type == Van && U.Soft > 0) return 0;
		if (U.Held > 0 && U.Under <= 0) return Pace * (1 - U.Mood());
		return U.Slow > 0 ? Pace * (1 - U.SlowBy * U.Mood()) : Pace;
	}

	void Match::Daze(const Unit& By, float Radius, float Seconds, int Count)
	{
		// Decoys get it first and don't mind at all.
		for (const auto& T : Towers) if (T.Has(Decoy) && Distance(T.Pos,By.Pos) < T.Reach()) { EffectAt(Cue::Doze,By.Pos,T.Pos,By.Type,.5f); return; }
		std::vector<Structure*> Found;
		for (auto& T : Towers) if (T.Asleep <= 0 && !T.Steady && Distance(T.Pos,By.Pos) < Radius) Found.push_back(&T);
		std::sort(Found.begin(), Found.end(), [&By](const Structure* L, const Structure* R) { return Distance(L->Pos,By.Pos) < Distance(R->Pos,By.Pos); });
		for (int I = 0; I < std::min(Count,int(Found.size())); ++I)
		{
			Found[I]->Asleep = Seconds;
			EffectAt(Cue::Doze,By.Pos,Found[I]->Pos,By.Type,.6f);
		}
	}

	// Everything about one rider except walking.
	void Match::Live(Unit& U, float Dt)
	{
		U.Age += Dt; U.Flash -= Dt; U.Wet -= Owns(Gift::Socks) ? Dt*.7f : Dt; U.Slow -= Dt; U.Held -= Dt; U.Hot -= Dt; U.Weak -= Dt; U.Shown -= Dt; U.Low -= Dt; U.Soft -= Dt; U.Under -= Dt;
		U.Tired = std::max(0.f, U.Tired - Dt*.22f);
		if (U.Held <= 0) U.Iced = 0;
		if (U.Down > 0)
		{
			if ((U.Down -= Dt) > 0) return;
			U.Health = U.Max*.5f; U.Down = 0;
			EffectAt(Cue::Horn,U.Pos,U.Pos,U.Type,.4f);
		}
		if (U.Hot > 0) Hurt(Owner(U.Burner),U,Heat,U.Burn*Dt,true);
		if (U.Side > 0)
		{
			Structure* T = Owner(U.Burner);
			if ((U.Beat -= Dt) <= 0)
			{
				U.Beat = .4f;
				int N = 0;
				for (Unit* F : Near(U.Pos,U.Team & 1 ? 86.f : 52.f))
				{
					if (++N > (U.Team & 1 ? 6 : 1)) break;
					Hurt(T,*F,Blow,U.SideHit);
					Hold(*F,.4f);
					if (F->Health <= 0 && (U.Team & 4)) U.Side += .9f;
				}
				// Fighting your friends hurts you too.
				if (N && !U.Boss()) Hurt(T,U,Blow,U.SideHit*.3f,true);
			}
			// Whoever has been here for long wants to go on: a lone surfer could otherwise change sides for ever.
			U.Side -= Dt * (1 - U.Mood()) * 8;
			if ((U.Side -= Dt) <= 0 && !U.Boss())
			{
				// Every shirt lasts shorter than the one before, so nobody wears them for ever.
				++U.Worn;
				Hurt(T,U,Blow,U.SideHit*2,true);
			}
			if (U.Side <= 0 && (U.Team & 2) && U.SideFull > 1.5f)
				for (Unit* F : Near(U.Pos,110)) if (F != &U && !F->Is(Large) && !F->Is(Stays))
				{
					F->Side = F->SideFull = U.SideFull*.6f/float(1+F->Worn); F->SideHit = U.SideHit; F->Team = U.Team; F->Burner = U.Burner; F->Beat = 0;
					break;
				}
			return;
		}
		if (U.Health > 0 && U.Under <= 0) Trick(U,Dt);
	}

	void Match::Trick(Unit& U, float Dt)
	{
		const auto Horn = [&] { EffectAt(Cue::Horn,U.Pos,U.Pos,U.Type,.5f); };
		const auto Call = [&](int Type, int Count, float Gap = 55) { for (int I = 0; I < Count; ++I) Coming.push_back({ Type, U.Along - 30 - float(I)*Gap, U.Way }); };
		if (U.Boss() && U.Stage < 3 && U.Health < U.Max*(.75f - .25f*float(U.Stage)))
		{
			// A quarter down: free again, and help arrives.
			++U.Stage; U.Held = U.Slow = 0; U.Weak = 0;
			Horn();
			switch (U.Type)
			{
			case Van: Call(Surfer,4); break;
			case Captain: Call(Kite,3); break;
			case Shark: Call(Roller,2); U.Under = 2.6f; break;
			case Giant: Call(Heavy,2); break;
			case Thermidor: Call(Pans,2); break;
			case Brenda: Call(Egg,3,45); break;
			case Baggage: Call(Carrier,1); break;
			case Klaus: Call(Balloon,2); break;
			case Gouda: Call(Rubber,4); break;
			case King: Call(Leader,1); Call(Kid,6,30); break;
			default: break;
			}
		}
		if (U.Type == Melon && U.Throws == 0 && Roads[U.Way].Length - U.Along < 330) { U.Throws = 1; U.Trick = 2.5f; }
		if ((U.Trick -= Dt) > 0) return;
		U.Trick = 6;
		switch (U.Type)
		{
		case Heavy: U.Trick = 5; Daze(U,115,1.8f,1); break;
		case Mum:
			for (Unit* F : Near(U.Pos,142)) if (!F->Boss() && !F->Is(Stays)) F->Health = std::min(F->Max, F->Health + F->Max*.13f);
			Horn(); break;
		case Lullaby: Daze(U,185,2.6f,2); Horn(); break;
		case Builder: U.Trick = 7; Coming.push_back({ Castle, U.Along+45, U.Way }); break;
		case Castle: U.Health = 0; U.Lost = 1; Call(Kid,3,28); break;
		case Egg: U.Health = 0; U.Lost = 1; Call(Kid,2,28); break;
		case Melon:
			if (U.Throws < 1 || U.Throws >= 5) break;
			++U.Throws; U.Trick = 4;
			if (!Tune.Invincible) Life = std::max(0,Life-1);
			++Book.Leaked;
			EffectAt(Cue::Shot,U.Pos,Roads[U.Way].Nodes.back(),Ramp,.6f);
			EffectAt(Cue::Leak,Roads[U.Way].Nodes.back(),Roads[U.Way].Nodes.back(),U.Type,.6f);
			break;
		case Van: U.Soft = 1.6f; Call(Kid,3); Horn(); break;
		case Captain: if (U.Low <= 0) { U.Held = U.Slow = 0; U.Along += 110; } Horn(); break;
		case Shark: U.Trick = 7.5f; U.Under = 2.4f; U.Held = 0; Horn(); break;
		case Giant: U.Trick = 7; Daze(U,170,2.5f,2); Horn(); break;
		case Thermidor: Daze(U,170,2.2f,1); break;
		case Brenda: Coming.push_back({ Egg, U.Along-40, U.Way }); break;
		case Baggage: U.Trick = 7; Daze(U,260,5,1); break;
		case Klaus:
			// Winding up first, then he strikes.
			if (U.Throws == 0) { U.Throws = 1; U.Soft = 3; U.Trick = 3; }
			else { U.Throws = 0; U.Trick = 8; Rushed = 2.6f; Horn(); }
			break;
		case Gouda: U.Trick = 9; if (U.Ring <= 0) { U.Ring = 24 + Wave/2; Horn(); } break;
		case King: Daze(U,290,2,4); Horn(); break;
		default: break;
		}
	}

	// Somebody has no health left. False when it is not over yet.
	bool Match::Fall(Unit& U)
	{
		if (U.Lost > 0) return true;
		if (U.Type == Twins && U.Pair && U.Down <= 0)
		{
			for (Unit& F : Pack) if (F.Id == U.Pair)
			{
				if (F.Health <= 0 || F.Down > 0) { F.Pair = 0; F.Down = 0; F.Health = 0; break; }
				U.Down = 3.2f; U.Health = 1; U.Held = U.Side = U.Hot = 0;
				return false;
			}
		}
		if (U.Type == Carrier) for (int I = 0; I < 4; ++I) Coming.push_back({ Kid, U.Along - float(I)*34, U.Way });
		int Drop = Visitors[U.Type].Bounty;
		if (Feast > 0 && !U.Is(Stays)) Drop += 2;
		bool bStolen = false;
		if (U.Type != Comber && !U.Boss())
			for (Unit& F : Pack) if (F.Type == Comber && !F.Away() && &F != &U && Distance(F.Pos,U.Pos) < 135) { F.Purse += Drop; bStolen = true; break; }
		if (U.Type == Comber) Drop += U.Purse*5/4; else if (!bStolen) Drop += U.Purse;
		if (!bStolen) Coins += int(std::lround(Pay() * float(Drop)));
		++Popped; if (U.Boss()) ++Book.Bosses;
		Charge = std::min(SeaAt(),Charge+1);
		return true;
	}

	// The helicopter carries the first ones home again.
	bool Match::Rescue(Unit& U)
	{
		if (U.Boss()) return false;
		for (auto& T : Towers)
			for (const Arm* W : { static_cast<const Arm*>(&T), static_cast<const Arm*>(&T.Mate) })
				if (W->Type == Guard && W->B >= 6 && T.Caught < 8)
				{
					++T.Caught;
					EffectAt(Cue::Save,T.Pos,U.Pos,Guard,.8f);
					U.Along = U.Far = U.Stuck = 0; U.Ashore = false; U.Throws = 0; U.Age = 0; U.Struck = 0;
					return true;
				}
		return false;
	}
}
