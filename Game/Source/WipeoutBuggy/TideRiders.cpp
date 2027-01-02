// Whoever comes up the path: their table, how fast they go and what they get up to.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Visitor Visitors[Riders] = {
		// Name, picture, health, pace, pay, lives lost, traits, weak to, tough against, armour, tip
		{ "Surfer", "surfer", 36, 93, 3, 1, 0, 0, 0, 0, "Hits bounce off the swim rings. They slip off a third of the way along, or when the car hits." },
		{ "Nipper", "small", 24, 144, 2, 1, 0, 0, 0, 0, "Quick but weak." },
		{ "Breaker", "breaker", 99, 68, 5, 2, Armoured|Large, Heat, 0, 5, "Armour shrinks small hits, and he knocks towers out. Use big hits, spines or fire." },
		{ "Kite", "flyer", 52, 121, 4, 2, Flies, Wind|Shock|Heat, 0, 0, "Flies over most towers. Fans blow him down; lightning and lighthouses hit him too." },
		{ "Rubber", "rubber", 44, 88, 4, 1, 0, Spine|Cold, Shock|Blow, 0, "Lightning and blows bounce off. Spines and cold don't." },
		{ "Loudmouth", "leader", 65, 89, 5, 2, 0, 0, 0, 0, "Everyone near him runs faster. Get him first." },
		{ "Worried mum", "mum", 57, 79, 5, 2, 0, 0, 0, 0, "Her snacks heal everyone near her." },
		{ "Carrier", "carrier", 110, 69, 7, 3, Large, 0, 0, 0, "Four nippers in one coat. Beaten? They all come out." },
		{ "Pool noodles", "noodles", 90, 88, 5, 2, 0, Spine, Blow, 0, "His noodles soften every blow. Spines pop them." },
		{ "Pots and pans", "tough", 170, 72, 9, 3, Armoured, Shock|Heat, Spine, 11, "Kitchen armour all over. Metal loves lightning and gets hot." },
		{ "Cardboard sneak", "sneak", 48, 82, 5, 2, Hides, Water, 0, 0, "Towers don't see him in his box. Water and wind ruin it, a lighthouse sees through it." },
		{ "Get-along twins", "twins", 58, 90, 3, 1, 0, 0, 0, 0, "Beat both within a few seconds, or one wakes the other." },
		{ "Balloon seller", "balloon-seller", 100, 60, 7, 3, Flies, Spine, 0, 0, "A bunch of balloons, and a hit pops only one. Two, once a fan has him down." },
		{ "Tire roller", "tire-roller", 62, 168, 6, 2, 0, Wind|Cold, 0, 0, "Very fast, and nobody can hold him. A push sends him far back." },
		{ "Lullaby singer", "lullaby", 84, 78, 6, 2, 0, 0, 0, 0, "Sings towers to sleep. Next to Max Volume they stay awake." },
		{ "Castle builder", "builder", 92, 74, 7, 2, 0, 0, 0, 0, "Leaves sandcastles full of nippers. Water washes them away." },
		{ "Melon dad", "melon-dad", 95, 72, 7, 2, 0, 0, 0, 0, "Stops before the end and throws melons at the tank. Keep a tower there." },
		{ "Beachcomber", "beachcomber", 78, 84, 4, 2, 0, 0, 0, 0, "Pockets what the others drop. Beat him and you get more back." },
		{ "Chain surfer", "chain", 64, 86, 4, 1, 0, Shock, 0, 0, "Hand in hand nobody can push or stop them. Break the chain." },
		{ "Car hunter", "hunter", 66, 118, 6, 1, 0, Blow, 0, 0, "Leaves the road to get your driver. Ram him first, or lead him past your towers." },
		{ "Hitchhiker", "hitchhiker", 54, 90, 6, 2, 0, Wind, 0, 0, "Jumps onto a slow car and rides along to the tank. Boost or swerve to throw her off." },
		{ "Sandcastle", "builder", 70, 0, 1, 0, Stays, Water, Spine, 0, "Nippers come out of it soon. Water washes it away." },
		{ "Goose egg", "small", 60, 0, 1, 0, Stays, Heat, 0, 0, "Two nippers hatch from it soon." },
		{ "Surf van", "boss-van", 700, 56, 50, 8, Chief|Large, 0, 0, 0, "Its charge knocks towers out. Everything hurts more while its doors are open." },
		{ "Kite captain", "boss-kite-captain", 900, 65, 75, 10, Chief|Flies, Wind, 0, 0, "Swoops far ahead to where his shadow lies. A fan brings him down, and then he's soft." },
		{ "Shark rider", "boss-shark-rider", 1000, 62, 80, 10, Chief, Shock, Water, 0, "Dives and comes up beside the next tower. Save the big hits for when she's there." },
		{ "Board giant", "boss", 1500, 44, 90, 15, Chief|Large, Heat, 0, 0, "His shield is in front. Hit him hard while he lifts the board, and he drops it." },
		{ "Lord Thermidor", "boss-lord-thermidor", 1300, 54, 90, 15, Chief|Armoured|Large, Heat, Cold, 16, "Push him often enough and he lands on his back. Surfers race over his butter, and slip on it." },
		{ "Big Brenda", "boss-big-brenda", 1500, 58, 95, 15, Chief|Large, 0, Wind, 0, "Lays eggs that hatch if you leave them. Her wings blow traps off the road." },
		{ "Excess Baggage", "boss-excess-baggage", 1400, 43, 100, 20, Chief|Large, Spine, Blow, 0, "Packs a tower into a suitcase. Drive there and it's free again." },
		{ "Cuckoo Klaus", "boss-cuckoo-klaus", 1700, 47, 105, 20, Chief|Large, Shock, 0, 6, "On the hour everybody runs. Hit him hard just before, and his clock backfires." },
		{ "Planet Gouda", "boss-planet-gouda", 1150, 46, 120, 25, Chief|Large, Heat, 0, 0, "Every hit breaks one thing in her ring. She eats surfers to mend it, unless you stop her." },
		{ "Surfer king", "boss-surfer-king", 2200, 49, 150, 30, Chief|Large, 0, 0, 4, "His wave rolls ahead of him and puts towers out of action. Hit him hard while he plunges." }
	};

	const Stunt Stunts[Moves] = {
		{ "", "", 0, 0 },
		{ "Doors open", "Now everything hurts it more", .8f, 0 },
		{ "Charge", "Hit it hard, or its ram hits your towers", 1.9f, 125 },
		{ "Swoop", "A fan brings him down", 1.8f, 90 },
		{ "Dive", "She comes up at the next tower", 2.5f, 155 },
		{ "Smash", "Hit him hard, and he drops the board", 2.2f, 165 },
		{ "Snip", "Hit him hard before the claw closes", 2.2f, 130 },
		{ "Butter", "Push them while they slip", 1.3f, 70 },
		{ "Wings", "Hit her hard, or she clears traps and slows", 1.9f, 250 },
		{ "Packing", "Hit him hard, or drive there to free it", 1.9f, 60 },
		{ "On the hour", "Hit him hard now, and his clock backfires", 3.f, 0 },
		{ "Midnight", "Hit him hard now, and his clock backfires", 3.f, 210 },
		{ "Belly flop", "Hit her hard before she jumps", 1.8f, 140 },
		{ "Big breath", "Hit her hard before she eats a new ring", 2.3f, 230 },
		{ "Big wave", "Hit him hard while he plunges", 2.4f, 120 }
	};

	// Whatever is different about a new arrival.
	void Match::Meet(Unit& U)
	{
		U.Id = ++Ids;
		U.Armour = (Visitors[U.Type].Armour + (More.Rank(Curse::Hats) ? 3.f + 5.f*float(More.Rank(Curse::Hats)) : 0.f)) * (1 + float(Deep())*.05f);
		U.Trick = 2.5f + Roll()*1.5f;
		U.Own = U.Boss() || U.Type == Chain ? 1.f : .9f + Roll()*.2f;
		if (Rule().Boxes && !U.Boss() && !U.Is(Stays) && U.Id%5 == 0) U.Boxed = 1;
		if (const int R = More.Rank(Curse::Boxes); R && !U.Boss() && !U.Is(Stays) && U.Id%unsigned(5-R) == 0) U.Boxed = 1;
		if (U.Type == Gouda) U.Ring = 24 + Deep()/2;
		if (U.Type == Castle || U.Type == Egg) { U.Trick = 5; U.Lane = 0; }
	}

	// A few times a second: who is near whom.
	void Match::Mingle()
	{
		thread_local std::vector<const Unit*> Loud, Chains;
		Loud.clear(); Chains.clear();
		bool bHasButter = false;
		for (const Thing& X : Things) if (X.What == Item::Butter) { bHasButter = true; break; }
		for (const Unit& U : Pack)
		{
			if (U.Away()) continue;
			if (U.Type == Leader) Loud.push_back(&U);
			if (U.Type == Chain) Chains.push_back(&U);
		}
		if (Wave <= 3) for (Unit& U : Pack) if (!U.bMet)
		{
			bool bFar = !Towers.empty();
			for (const Structure& T : Towers) bFar &= Distance(T.Pos,U.Pos) > T.Reach() + 10;
			U.bMet = !bFar || U.Along > Roads[size_t(U.Way)].Length*.6f;
		}
		constexpr float LoudSq = 146.f * 146.f + 1e-2f;
		for (Unit& U : Pack)
		{
			U.Spur = 1; U.Linked = false;
			if (bHasButter && !U.Boss() && !U.Aloft())
				for (const Thing& X : Things) if (X.What == Item::Butter && X.Way == U.Way && std::fabs(X.Along-U.Along) < X.Size) U.Spur = 1.45f;
			if (U.Type != Leader && !Loud.empty())
				for (const Unit* L : Loud) if (DistSq(L->Pos,U.Pos) <= LoudSq && Distance(L->Pos,U.Pos) < 146) { U.Spur = std::max(U.Spur,1.33f); break; }
			if (U.Type == Chain && !Chains.empty())
				for (const Unit* C : Chains) if (C != &U && C->Way == U.Way && std::fabs(C->Along-U.Along) < 75) { U.Linked = true; break; }
		}
	}

	float Match::Walk(const Unit& U) const
	{
		if (U.Down > 0 || U.Is(Stays) || U.Rides > 0) return 0;
		if (U.Stray.X*U.Stray.X + U.Stray.Y*U.Stray.Y > 400) return 0;
		float Pace = Visitors[U.Type].Pace * U.Own * Tune.Speed * Grades[Level].Pace * PaceAt(U.Along, U.Way) * U.Spur;
		Pace *= Rule().Pace * (Owns(Gift::Sandcastle) ? .985f : 1.f);
		if (Wave <= 3 && !U.bMet && !Towers.empty() && !U.Boss() && More.Waves.empty()) Pace *= Tune.Eager;
		// Once he's the last one on the road, a giant has no patience left. Nobody wants to watch him stroll.
		if (U.Titan && Pack.size() == 1 && Sent >= Total() && Follows() < 0) Pace *= 1.8f;
		return Rushed > 0 ? Pace*1.6f : Pace;
	}
	float Match::Stride(const Unit& U) const
	{
		if (U.bHooked) return 0;
		const float Pace = Walk(U);
		if (Pace <= 0 || !U.Ashore) return Pace;
		if (U.Side > 0) return Pace * (1 - 1.7f*U.Mood());
		// The premiere, but bosses only stop to look.
		if (Curtain > 0 && !U.Linked) return U.Boss() ? Pace*.4f : -Pace*.9f;
		if (U.Type == Melon && U.Throws > 0 && U.Throws < 5) return 0;
		if (U.Type == Van && U.Soft > 0) return 0;
		// Nobody walks on while they wind up, or while they lie there afterwards.
		if (U.Wind > 0 && U.Plan != Strike && U.Plan != Midnight) return Pace*.12f;
		if (U.Held > 0 && U.Under <= 0) return Pace * (1 - U.Mood());
		return U.Slow > 0 ? Pace * (1 - U.SlowBy * U.Mood()) : Pace;
	}

	void Match::Daze(const Unit& By, float Radius, float Seconds, int Count) { Daze(By.Pos,By.Type,Radius,Seconds,Count); }
	void Match::Daze(Point At, int By, float Radius, float Seconds, int Count)
	{
		// Decoys get it first and don't mind at all.
		for (const auto& T : Towers) if (T.Has(Decoy) && Distance(T.Pos,At) < T.Reach()) { EffectAt(Cue::Doze,At,T.Pos,By,.5f); return; }
		std::vector<Structure*> Found;
		for (auto& T : Towers) if (T.Asleep <= 0 && !T.Steady && Distance(T.Pos,At) < Radius) Found.push_back(&T);
		std::sort(Found.begin(), Found.end(), [At](const Structure* L, const Structure* R) { return Distance(L->Pos,At) < Distance(R->Pos,At); });
		for (int I = 0; I < std::min(Count,int(Found.size())); ++I)
		{
			Found[I]->Asleep = Seconds;
			EffectAt(Cue::Doze,At,Found[I]->Pos,By,.6f);
		}
	}

	// ---------------------------------------------------------------- what bosses do

	float Match::Closest(int Way, Point P) const
	{
		const Trail& R = Roads[size_t(Way)];
		float Best = 0, Near2 = 1e9f;
		for (float S = 0; S <= R.Length; S += 12) if (const float D = Distance(R.At(S),P); D < Near2) { Near2 = D; Best = S; }
		return Best;
	}

	/** Begins to wind up. Everybody sees what comes and where, and there is time to do something about it. */
	void Match::Brace(Unit& U, int What, Point Mark, float MarkAlong)
	{
		const Stunt& S = Stunts[What];
		U.Plan = What; U.Wind = U.WindFull = S.Seconds; U.Mark = Mark; U.MarkAlong = MarkAlong; U.MarkWide = S.Wide;
		// Usual fire alone isn't enough. An ability, the Backwash, a merged tower's trick or the car is.
		U.Grit = U.GritFull = What == Doors || What == Dive || What == Pour ? 1e9f : U.Titan ? U.Max * .022f : std::min(U.Max * .085f, 2200.f);
		if (What == Dive) { U.Under = S.Seconds; U.Held = 0; }
		if (What == Doors || What == Strike || What == Midnight) U.Soft = S.Seconds;
		EffectAt(Cue::Warn,U.Pos,Mark,U.Type,S.Seconds,S.Wide);
	}

	/** Somebody hit hard enough. The move is off, and for a moment the boss takes everything. */
	void Match::Break(Unit& U, bool bLoud)
	{
		const int Was = U.Plan;
		U.Plan = NoMove; U.Wind = 0; U.Trick = std::max(U.Trick,5.f);
		if (!bLoud) return;
		U.Soft = 2.6f; U.Held = std::max(U.Held,1.8f);
		if (Was == Strike || Was == Midnight) { U.Soft = 4; U.Held = 3; U.Throws = 0; U.Health = std::max(1.f,U.Health - U.Max*.05f); ++U.Did; }
		if (Was == Inhale) U.Ring = 0;
		EffectAt(Cue::Broke,U.Pos,U.Pos,U.Type,1.1f,float(Was));
	}

	/** And this is what happens if nobody did. */
	void Match::Land(Unit& U)
	{
		const Trail& R = Roads[size_t(U.Way)];
		const int What = U.Plan;
		const auto Call = [&](int Type, int Count, float Gap = 55) { for (int I = 0; I < Count; ++I) Coming.push_back({ Type, U.Along - 30 - float(I)*Gap, U.Way }); };
		U.Plan = NoMove; U.Wind = 0; ++U.Did;
		EffectAt(Cue::Land,U.Pos,U.Mark,U.Type,.6f,U.MarkWide);
		switch (What)
		{
		case Doors: U.Soft = 1.f; Call(Kid,3); break;
		case Barge: U.Along = std::min(R.Length-60,std::max(U.Along,U.MarkAlong)); Daze(U.Mark,U.Type,U.MarkWide,3,2); break;
		case Swoop: if (U.Low <= 0) { U.Held = U.Slow = 0; U.Along = std::max(U.Along,U.MarkAlong); } break;
		case Dive: U.Along = std::max(U.Along,U.MarkAlong); U.Under = 0; U.Soft = 2.f; Daze(U.Mark,U.Type,U.MarkWide,3.5f,1); break;
		case Smash: Daze(U.Mark,U.Type,U.MarkWide,3.2f,3); break;
		case Snip: Daze(U.Mark,U.Type,U.MarkWide,2.6f,2); break;
		case Pour: { Thing X; X.What = Item::Butter; X.Way = U.Way; X.Along = U.MarkAlong; X.Pos = U.Mark; X.Life = X.Total = 11; X.Size = U.MarkWide; X.Uses = 100000; X.Id = ++Ids; Things.push_back(X); break; }
		case Flap:
			for (Thing& X : Things) if (X.What != Item::Butter && X.What != Item::Swell && X.Pace == 0 && Distance(X.Pos,U.Pos) < U.MarkWide) X.Life = 0;
			for (Unit* F : Near(U.Pos,U.MarkWide)) if (F != &U && !F->Is(Stays)) { F->Slow = 0; if (!F->Boss()) F->Held = 0; }
			break;
		case Packing:
		{
			Structure* Best = nullptr;
			for (auto& T : Towers) if (T.Star < 0 && !T.bPacked && !T.Steady && (!Best || Distance(T.Pos,U.Mark) < Distance(Best->Pos,U.Mark))) Best = &T;
			if (!Best || Distance(Best->Pos,U.Mark) > 30) break; // sold in the meantime
			if (Best->Has(Decoy)) { EffectAt(Cue::Doze,U.Pos,Best->Pos,U.Type,.5f); break; }
			Best->Asleep = 9; Best->bPacked = true;
			break;
		}
		case Midnight: Daze(U,U.MarkWide,3,4); Call(Kid,8,24); Rushed = 2.6f; if (U.Titan) Mend(&U,0); break;
		case Strike: Rushed = 2.6f; if (U.Titan) Mend(&U,0); break;
		case Hop: U.Along = std::max(U.Along,U.MarkAlong); Daze(U.Mark,U.Type,U.MarkWide,3,3); break;
		case Inhale:
		{
			int N = 0;
			for (Unit* F : Near(U.Pos,U.MarkWide)) if (N < 3 && !F->Boss() && !F->Is(Large) && !F->Is(Stays)) { ++N; F->Health = 0; F->Lost = 1; F->Purse = 0; }
			U.Ring = std::min(24 + Deep()/2, std::max(0,U.Ring) + 6 + N*6);
			if (U.Titan) Mend(&U,.012f*float(N));
			break;
		}
		case Plunge:
		{
			Thing X; X.What = Item::Swell; X.Way = U.Way; X.Along = U.Along + 60; X.Pos = R.At(X.Along); X.Life = X.Total = 2.1f; X.Size = U.MarkWide; X.Uses = 100000; X.Id = ++Ids;
			Things.push_back(X);
			Call(U.Health < U.Max*.34f ? Surfer : Kid,4,34);
			break;
		}
		default: break;
		}
	}

	bool Match::Seat(Point P)
	{
		if (Gnome.Is == Angler::Sitting || Finished() || Ground(P) != Site::Clear) return false;
		Gnome = Angler();
		Gnome.Is = Angler::Sitting; Gnome.Pos = P;
		return true;
	}

	Point Match::Nook() const
	{
		Point Best = Door(); float Far = 0;
		for (float X = 130; X < 1400; X += 15) for (float Y = 200; Y < 880; Y += 15)
		{
			const Point P{ X,Y };
			if (Ground(P) != Site::Clear) continue;
			bool bFree = true;
			for (const auto& S : Islands[Map].Squares) bFree &= Distance(P,S.At) > 110;
			if (const float D = From(P); bFree && D > Far) { Far = D; Best = P; }
		}
		return Best;
	}

	void Match::Fish(float Dt)
	{
		if (Gnome.Is != Angler::Sitting) return;
		if (Gnome.Time < 0)
		{
			if (State != Phase::Running || Wave < Gnome.Again) return;
			const Unit* Best = nullptr;
			for (const Unit& U : Pack) if (U.Boss() && !U.Titan && U.Ashore && U.Under <= 0 && U.Health > 0 && Distance(U.Pos,Gnome.Pos) < Angler::Reach && (!Best || Distance(U.Pos,Gnome.Pos) < Distance(Best->Pos,Gnome.Pos))) Best = &U;
			if (!Best) return;
			Gnome.Fish = Best->Id; Gnome.Time = 0; Gnome.Again = Wave + Angler::Rest;
			EffectAt(Cue::Hook,Gnome.Pos,Best->Pos,Best->Type,1);
			return;
		}
		const float Was = Gnome.Time;
		if ((Gnome.Time += Dt) > Angler::Over) { Gnome.Time = -1; Gnome.Fish = 0; }
		for (Unit& U : Pack) if (U.Id == Gnome.Fish && U.Health > 0)
		{
			if (Gnome.Time >= Angler::Hooks && Gnome.Time < Angler::Lands && !U.bHooked) { U.bHooked = true; U.Under = 0; if (U.Plan) Break(U,false); }
			if (Was >= Angler::Lands || Gnome.Time < Angler::Lands) continue;
			// Too small. The whole way once more, soaking wet and with a third less health.
			U.bHooked = false;
			U.Health *= 1 - Angler::Share;
			U.Along = U.Far = 1; U.Stray = {}; U.Stuck = U.Held = U.Slow = 0; U.Wet = 12; U.Ashore = false; U.Trick = 5;
			U.Pos = Roads[size_t(U.Way)].At(U.Along);
			EffectAt(Cue::Splash,Gnome.Pos,U.Pos,U.Type,1.6f);
		}
	}

	/** Car hunters and hitchhikers only have eyes for the driver. */
	void Match::Hunt(Unit& U, float Dt)
	{
		const int H = U.Rides > 0 ? Hired(U.Host) : Nearest(U.Pos);
		Structure* T = H >= 0 ? &Towers[size_t(H)] : nullptr;
		const float Off = std::sqrt(U.Stray.X*U.Stray.X + U.Stray.Y*U.Stray.Y);
		const auto Home = [&](float Step) { U.Stray = Off <= Step ? Point{ 0,0 } : U.Stray*((Off-Step)/Off); };
		const float Step = Visitors[U.Type].Pace * Grades[Level].Pace * (U.Slow > 0 ? 1-U.SlowBy : 1.f) * Dt;
		if (U.Held > 0) return;
		if (U.Type == Hunter)
		{
			if (!T || Distance(T->Pos,U.Pos) > 330 || U.Shakes > 9 || U.Throws >= 2) { Home(Step*1.2f); return; }
			U.Shakes += Dt; // after a while they give up and go for the tank like everybody else
			const Point Way = T->Pos - U.Pos;
			const float D = std::max(1.f,Distance(T->Pos,U.Pos));
			if (D > DriveWide*.8f) { const Point To = U.Pos + Way*(Step*1.25f/D); if (Inland(Map,To) > 10) U.Stray = U.Stray + Way*(Step*1.25f/D); return; }
			if (T->Asleep > 0 || std::abs(T->Pace) > 200) return; // at speed the car wins
			// He kicks the door, and the driver needs a moment.
			++U.Throws; T->Asleep = 1.6f; T->Pace *= -.3f; T->Gas = 0;
			U.Held = 1.4f;
			EffectAt(Cue::Board,U.Pos,T->Pos,U.Type,.6f);
			return;
		}
		// The hitchhiker: waits for a slow car to come by, and gets off close to the tank.
		if (!T || U.Rides < 0) { U.Rides = std::min(0.f,U.Rides+Dt); return; }
		const float Tank = Distance(T->Pos,Roads[size_t(U.Way)].Nodes.back());
		if (U.Rides > 0)
		{
			U.Rides += Dt;
			U.Shakes += (T->bBoost && std::abs(T->Pace) > 300 ? 1.f : 0.f)*Dt + (std::abs(T->Turn) > .7f && std::abs(T->Pace) > 180 ? 1.2f : 0.f)*Dt - .15f*Dt;
			const bool bThrown = U.Shakes > .9f, bOff = Tank < 210 || U.Rides > 7.f;
			if (!bThrown && !bOff) { U.Shakes = std::max(0.f,U.Shakes); return; }
			U.Rides = -8; U.Shakes = 0; T->Riding = std::max(0,T->Riding-1);
			const float Here = Closest(U.Way,T->Pos);
			U.Along = U.Far = std::clamp(bThrown ? Here : std::max(Here,U.Along),Shoreline,Roads[size_t(U.Way)].Length-90);
			EffectAt(Cue::Board,T->Pos,Roads[size_t(U.Way)].At(U.Along),U.Type,.6f,bThrown ? 2.f : 1.f);
			if (bThrown) { Hurt(T,U,Blow,U.Max*.6f,true); U.Held = 1.5f; for (Unit* F : Near(Roads[size_t(U.Way)].At(U.Along),80)) if (F != &U) Hurt(T,*F,Blow,U.Max*.35f); }
			return;
		}
		if (T->Riding < 3 && std::abs(T->Pace) < 240 && Tank > 320 && Distance(T->Pos,U.Pos) < DriveWide+34)
		{
			U.Rides = .01f; U.Host = T->Seat; U.Shakes = 0; U.Hit = .8f; ++T->Riding;
			EffectAt(Cue::Board,U.Pos,T->Pos,U.Type,.6f);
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
		if (U.Health > 0 && !U.bHooked && (U.Under <= 0 || U.Plan == Dive)) Trick(U,Dt);
	}

	void Match::Trick(Unit& U, float Dt)
	{
		const auto Horn = [&] { EffectAt(Cue::Horn,U.Pos,U.Pos,U.Type,.5f); };
		const auto Call = [&](int Type, int Count, float Gap = 55) { for (int I = 0; I < Count; ++I) Coming.push_back({ Type, U.Along - 30 - float(I)*Gap, U.Way }); };
		if (U.Titan) Loom(U,Dt);
		if (U.Titan && U.Stage < GiantRings && U.Health < U.Max*(.75f - .25f*float(U.Stage)))
		{
			++U.Stage; U.Held = U.Slow = 0; U.Weak = 0;
			Horn();
			Burst(U);
		}
		else if (U.Boss() && !U.Titan && U.Stage < 3 && U.Health < U.Max*(.75f - .25f*float(U.Stage)))
		{
			// A quarter down: free again, and help arrives.
			++U.Stage; U.Held = U.Slow = 0; U.Weak = 0;
			Horn();
			switch (U.Type)
			{
			case Van: Call(Surfer,4); break;
			case Captain: Call(Kite,3); break;
			case Shark: Call(Roller,2); break;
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
		if (U.Type == Hunter || U.Type == Hitcher) { Hunt(U,Dt); return; }
		if (U.Plan)
		{
			if (U.Held > 0 && !U.Aloft() && U.Plan != Dive) U.Wind -= Dt*.5f; // held, it takes longer
			else U.Wind -= Dt;
			if (U.Type == Captain && U.Low > 0) Break(U);
			else if (U.Wind <= 0) Land(U);
			return;
		}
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
		case Egg: U.Health = 0; U.Lost = 1; Call(Kid,2,28); if (Fair.Boss == Brenda) Mend(nullptr,.012f); break;
		case Melon:
			if (U.Throws < 1 || U.Throws >= 5) break;
			++U.Throws; U.Trick = 4;
			if (Bags > 0) --Bags; else Spill(U.Way,1);
			++Book.Leaked;
			EffectAt(Cue::Shot,U.Pos,Roads[U.Way].Nodes.back(),Ramp,.6f);
			EffectAt(Cue::Leak,Roads[U.Way].Nodes.back(),Roads[U.Way].Nodes.back(),U.Type,.6f,1);
			break;
		default: if (U.Boss()) Scheme(U); break;
		}
	}

	/** Which of their moves comes next, and where it lands. */
	void Match::Scheme(Unit& U)
	{
		const Trail& R = Roads[size_t(U.Way)];
		const float Left = R.Length - U.Along, Pause = 1/std::max(.2f,Tune.Boldness);
		const auto Ahead = [&](float Far) { return std::min(R.Length-70,U.Along+Far); };
		const auto Tower = [&](float Within, bool bFront) -> const Structure*
		{
			const Structure* Best = nullptr; float Top = Within;
			for (const auto& T : Towers)
			{
				if (T.Star >= 0 || T.bPacked || T.Asleep > 0 || T.Steady) continue;
				if (bFront && Closest(U.Way,T.Pos) < U.Along) continue;
				if (const float D = Distance(T.Pos,U.Pos); D < Top) { Top = D; Best = &T; }
			}
			return Best;
		};
		switch (U.Type)
		{
		case Van:
			U.Trick = 6.5f*Pause;
			if (const Structure* T = U.Did%2 ? Tower(270,true) : nullptr; T && Left > 200) Brace(U,Barge,T->Pos,std::min(Ahead(130),Closest(U.Way,T->Pos)));
			else Brace(U,Doors,U.Pos);
			break;
		case Captain: U.Trick = 8*Pause; if (U.Low <= 0 && Left > 260) Brace(U,Swoop,R.At(Ahead(160)),Ahead(160)); break;
		case Shark:
		{
			U.Trick = 9*Pause;
			const Structure* T = Tower(330,true);
			const float To = T ? std::min(Ahead(250),std::max(U.Along+60,Closest(U.Way,T->Pos))) : Ahead(120);
			if (Left > 180) Brace(U,Dive,R.At(To),To);
			break;
		}
		case Giant:
		{
			U.Trick = 8*Pause;
			const Point At = R.At(Ahead(70));
			bool bIn = false;
			for (const auto& T : Towers) if (T.Star < 0 && !T.bPacked && T.Asleep <= 0 && !T.Steady && Distance(T.Pos,At) < Stunts[Smash].Wide) { bIn = true; break; }
			if (bIn) Brace(U,Smash,At); else U.Trick = 1.5f;
			break;
		}
		case Thermidor:
			U.Trick = 6.5f*Pause;
			if (const Structure* T = U.Did%2 ? nullptr : Tower(210,false)) Brace(U,Snip,T->Pos);
			else if (Left > 260) Brace(U,Pour,R.At(Ahead(110)),Ahead(110));
			break;
		case Brenda:
		{
			U.Trick = 6*Pause;
			bool bNeed = false;
			for (const Thing& X : Things) if (X.Pace == 0 && X.What != Item::Butter && X.What != Item::Swell && Distance(X.Pos,U.Pos) < Stunts[Flap].Wide) { bNeed = true; break; }
			if (!bNeed) for (const Unit* F : Near(U.Pos,Stunts[Flap].Wide)) if (F != &U && !F->Is(Stays) && (F->Slow > 0 || F->Held > 0)) { bNeed = true; break; }
			if (U.Did >= 2 && bNeed) { U.Did = 0; Brace(U,Flap,U.Pos); }
			else { ++U.Did; Coming.push_back({ Egg, U.Along-40, U.Way }); }
			break;
		}
		case Baggage: U.Trick = 9*Pause; if (const Structure* T = Tower(280,false)) Brace(U,Packing,T->Pos); else U.Trick = 1.5f; break;
		case Klaus: U.Trick = 8.5f*Pause; Brace(U,U.Did%3 == 2 ? Midnight : Strike,U.Pos); break;
		case Gouda:
			U.Trick = 8.5f*Pause;
			if (U.Did%2 == 1 && U.Ring < 12) Brace(U,Inhale,U.Pos);
			else if (Left > 260) Brace(U,Hop,R.At(Ahead(130)),Ahead(130));
			break;
		case King: U.Trick = (U.Health < U.Max*.34f ? 6.5f : 8.5f)*Pause; if (Left > 220) Brace(U,Plunge,R.At(Ahead(160)),Ahead(160)); break;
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
		if (const int R = More.Rank(Curse::Stowaways); R && !U.Boss() && !U.Is(Stays) && U.Type != Kid && U.Id%unsigned(5-R) == 0) for (int I = 0; I < 2; ++I) Coming.push_back({ Kid, U.Along + 30 + float(I)*40, U.Way });
		if (U.Type == Carrier) for (int I = 0; I < 4; ++I) Coming.push_back({ Kid, U.Along - float(I)*34, U.Way });
		int Drop = Visitors[U.Type].Bounty;
		if (Feast > 0 && !U.Is(Stays)) Drop += 1;
		bool bStolen = false;
		if (U.Type != Comber && !U.Boss())
			for (Unit& F : Pack) if (F.Type == Comber && !F.Away() && &F != &U && Distance(F.Pos,U.Pos) < 135) { F.Purse += Drop; bStolen = true; break; }
		if (U.Type == Comber) Drop += U.Purse*5/4; else if (!bStolen) Drop += U.Purse;
		if (!bStolen) Coins += int(std::lround(Pay() * float(Drop) * Worth(U.Way,U.Along)));
		++Popped; if (U.Boss()) { Bow(U); ++Book.Bosses; if (Won(Prize::Wanted)) Coins += int(300*Pay()); }
		Charge = std::min(SeaAt(),Charge+1);
		return true;
	}

	// The helicopter carries the first ones home again.
	bool Match::Rescue(Unit& U)
	{
		if (U.Boss() || (Endless && WaveAge > 240)) return false;
		for (auto& T : Towers)
			for (const Arm* W : { static_cast<const Arm*>(&T), static_cast<const Arm*>(&T.Mate) })
				if (W->Type == Guard && W->B >= 6 && T.Caught < 8)
				{
					++T.Caught;
					EffectAt(Cue::Save,T.Pos,U.Pos,Guard,.8f);
					U.Along = U.Far = U.Stuck = 0; U.Ashore = false; U.Throws = 0; U.Age = 0; U.Struck = 0; U.Shown = 1.e6f;
					return true;
				}
		return false;
	}
}
