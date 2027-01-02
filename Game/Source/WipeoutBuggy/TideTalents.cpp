// Hero talents: 54 playstyle choices (9 heroes, levels 3, 6 and 9).
// Games where no talent is picked skip every hook and play identically.
#include "TideTalents.h"
#include "TideCareer.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const TalentInfo Talents[Heroes][TalentTiers][TalentChoices] = {
		// 0: Nana Nitro
		{
			{
				{ "Heavy shopping", "part-armor", "Ramming drops a heavy bag that stuns surfers nearby." },
				{ "Front porch", "repair", "Without driving: guards nearby towers from sleep and bosses." }
			},
			{
				{ "Brick inside", "critical-hits", "Every fourth swing cracks armour and sends them flying." },
				{ "Spare handbag", "more-at-once", "Flings a second bag at the surfer closest to the tank." }
			},
			{
				{ "Tea break", "faster-firing", "Full throttle wakes every tower and opens suitcases." },
				{ "Clear the aisle", "bounce", "What's in that bag? fills boost and speeds up ramming." }
			}
		},
		// 1: DJ Coconut
		{
			{
				{ "Sound system", "loud-speakers", "Opening a crate makes nearby surfers dance and weaken." },
				{ "Request line", "bigger-area", "Without driving: nearby towers reach further and spot boxes." }
			},
			{
				{ "Double bass", "chain-reaction", "Coconuts bounce to a second surfer and chill them." },
				{ "Syncopation", "dance-floor", "Ramming builds a groove that hurries towers you pass." }
			},
			{
				{ "Crowd surf", "personal-wave", "Drop the beat shoves dancing surfers back and pops rings." },
				{ "Afterparty", "longer-lasting", "Encore charges a third of the Backwash and returns sooner." }
			}
		},
		// 2: Captain Crumbs
		{
			{
				{ "Gull courier", "chest", "Without driving: his gull grabs crates, even a bit beyond his reach." },
				{ "Breadcrumb trail", "snacks", "Rammed surfers weaken. Every second one pays 1 XP more when beaten." }
			},
			{
				{ "Swoop and steal", "golden-duck", "Gull pecks pop swim rings and chip off surfer armour." },
				{ "Flock call", "air-time", "Pecks up to five targets and hits flyers much harder." }
			},
			{
				{ "All you can eat", "magnet", "Snack time drops a crate and speeds up gull pecks." },
				{ "Harbour raid", "tsunami", "Seagull swarm soaks everyone and drives flyers back." }
			}
		},
		// 3: Professor Puddle
		{
			{
				{ "Splash zone", "wet-socks", "Driving leaves puddles that soak and chill the road." },
				{ "Lab assistant", "bubble-blower", "Without driving: nearby towers soak every surfer they hit." }
			},
			{
				{ "Double suds", "bigger-area", "Every second bubble bursts twice and holds the crowd." },
				{ "Acid rain", "critical-hits", "Bubbles strip armour and leave soaked surfers fragile." }
			},
			{
				{ "Pop and splash", "chain-reaction", "Bubble trouble bursts around each trapped surfer." },
				{ "Extra credit", "personal-wave", "Pop quiz charges the Backwash and shoves the road back." }
			}
		},
		// 4: Pinchy
		{
			{
				{ "Sideways scuttle", "part-tires", "Drives faster; rams pierce armour and charge big pinches." },
				{ "Ambush claw", "cactus-hug", "Without driving: every fourth pinch is big and breaks boss moves." }
			},
			{
				{ "Clean clip", "hot-potato", "Big pinches finish surfers under a quarter health." },
				{ "Two claws", "more-at-once", "Pinches a second surfer beside the first, chipping armour." }
			},
			{
				{ "Boss cracker", "enemy-boss", "Big pinch breaks boss wind-ups and leaves them dazed." },
				{ "Pinch parade", "faster-firing", "Snip snap splashes onto neighbours around each pinch." }
			}
		},
		// 5: Brrnard
		{
			{
				{ "Snowplough", "frost-exhaust", "Ramming freezes surfers solid and leaves them brittle." },
				{ "Cool head", "ice-crack", "Without driving: nearby towers hit slowed and frozen surfers harder." }
			},
			{
				{ "Deep freeze", "longer-lasting", "Every third breath freezes the front surfer solid." },
				{ "Frostbite", "critical-hits", "Breath strips armour and weakens everyone it chills." }
			},
			{
				{ "Shatter snap", "chain-reaction", "Cold snap makes frozen surfers burst when beaten." },
				{ "Snowball fight", "king-of-the-sandcastle", "Snowed in puts down tougher snowmen across every road." }
			}
		},
		// 6: Scaredy Crow
		{
			{
				{ "Scarecrow sprint", "air-time", "Ramming startles nearby surfers back and pops swim rings." },
				{ "Lookout post", "show-off", "Without driving: spots hidden boxes for nearby towers and shoots far." }
			},
			{
				{ "Jump scare", "bounce", "Startled surfers drop armour and weaken; third shot holds." },
				{ "Crow flock", "more-at-once", "Grounds flyers, hits them harder and reaches further." }
			},
			{
				{ "Double take", "personal-wave", "Boo! breaks boss wind-ups in reach and cools down sooner." },
				{ "Ghost story", "last-stand", "Haunted beach leaves everyone chilled and weakened after." }
			}
		},
		// 7: Auntie Gravity
		{
			{
				{ "Orbit drive", "magnet", "Driving pulls nearby surfers back and grounds flyers." },
				{ "Heavy aura", "part-armor", "Without driving: nearby towers hit flyers harder and chill big ones." }
			},
			{
				{ "Falling apples", "critical-hits", "Grounded flyers and big surfers take a heavy extra slam." },
				{ "Static cling", "chain-reaction", "Shock arcs from her target onto three nearby surfers." }
			},
			{
				{ "Lead boots", "part-suspension", "Heavy feet holds surfers still and cools down sooner." },
				{ "Hard landing", "grudge", "Zero gravity halves armour, breaks stunts and doubles bosses." }
			}
		},
		// 8: Kevin the intern
		{
			{
				{ "Coffee run", "snacks", "Drives faster and every crate pays bonus XP or Backwash." },
				{ "Shadowing", "show-off", "Without driving: helps the nearest tower and copies its sight." }
			},
			{
				{ "Borrowed notes", "lucky", "Every fifth shot adds a trick borrowed from another hero." },
				{ "Read the manual", "race-map", "Ramming teaches Kevin faster and shakes off hitchhikers." }
			},
			{
				{ "Temp cover", "faster-firing", "Using either trick shaves a quarter off the other's wait." },
				{ "Promoted!", "crown", "Copies a fresh hero after every wave and trims both waits." }
			}
		}
	};

	const TalentInfo& TalentOf(int Hero, int Tier, int Choice)
	{
		static const TalentInfo Empty{ "", "", "" };
		if (Hero < 0 || Hero >= Heroes || Tier < 0 || Tier >= TalentTiers || Choice < 0 || Choice >= TalentChoices) return Empty;
		return Talents[Hero][Tier][Choice];
	}

	int Match::TalentWaiting(int Seat) const
	{
		const int H = Hired(Seat);
		if (H < 0 || Finished()) return -1;
		const Structure& T = Towers[size_t(H)];
		for (int Tier = 0; Tier < TalentTiers; ++Tier)
			if (T.Level >= TalentLevels[Tier] && T.Talent[Tier] < 0) return Tier;
		return -1;
	}

	bool Match::PickTalent(int Tier, int Choice, int Seat)
	{
		const int H = Hired(Seat);
		if (H < 0 || Finished() || Tier < 0 || Tier >= TalentTiers || Choice < 0 || Choice >= TalentChoices) return false;
		Structure& T = Towers[size_t(H)];
		if (T.Level < TalentLevels[Tier] || T.Talent[Tier] >= 0) return false;
		T.Talent[Tier] = Choice;
		bAnyTalent = true;
		Support();
		EffectAt(Cue::Build, T.Pos, T.Pos, Kinds, .45f);
		return true;
	}

	bool Match::HasTalent(int Tier, int Choice) const
	{
		const int H = Hired();
		if (H < 0 || Tier < 0 || Tier >= TalentTiers || Choice < 0 || Choice >= TalentChoices) return false;
		return Towers[size_t(H)].Talent[Tier] == Choice;
	}

	int Match::TalentChoice(int Tier) const
	{
		const int H = Hired();
		if (H < 0 || Tier < 0 || Tier >= TalentTiers) return -1;
		return Towers[size_t(H)].Talent[Tier];
	}

	void Match::TalentStep(Structure& T, float Dt)
	{
		if (!T.HasAnyTalent()) return;
		if (T.TalentClock > 0) T.TalentClock = std::max(0.f, T.TalentClock - Dt);
		if (T.TalentCool > 0) T.TalentCool = std::max(0.f, T.TalentCool - Dt);
		if (State != Phase::Running) return;

		// Kevin L6-1 (Read the manual): driving shakes off hitchhikers quickly via normal throw-off.
		if (T.Star == 8 && T.Talent[1] == 1 && std::abs(T.Pace) >= 120)
		{
			for (Unit& U : Pack) if (U.Rides > 0 && U.Host == T.Seat) U.Shakes += 2.5f * Dt;
		}

		// Professor Puddle L3-0 (Splash zone): driving leaves wet puddles along the road.
		if (T.Star == 3 && T.Talent[0] == 0 && std::abs(T.Pace) >= 120 && T.TalentClock <= 0)
		{
			bool bHit = false;
			for (Unit* U : Near(T.Pos, 115))
			{
				U->Wet = std::max(U->Wet, 6.f);
				Chill(*U, 2.f, .25f);
				bHit = true;
			}
			if (bHit) { T.TalentClock = .75f; EffectAt(Cue::Splash, T.Pos, T.Pos, Kinds, .35f, 95); }
		}

		// Auntie Gravity L3-0 (Orbit drive): driving tugs nearby surfers back and grounds flyers.
		if (T.Star == 7 && T.Talent[0] == 0 && std::abs(T.Pace) >= 120 && T.TalentClock <= 0)
		{
			bool bHit = false;
			for (Unit* U : Near(T.Pos, 145))
			{
				if (U->Is(Flies)) { U->Low = std::max(U->Low, 3.f); bHit = true; }
				if (!U->Boss() && Distance(U->Pos, T.Pos) <= 125) { Push(*U, 42); bHit = true; }
			}
			if (bHit) { T.TalentClock = .45f; EffectAt(Cue::Blast, T.Pos, T.Pos, Kinds, .3f, 110); }
		}
	}

	float Match::TalentSpeed(const Structure& T) const
	{
		if (!T.HasAnyTalent()) return 1.f;
		float Mult = 1.f;
		// Nana L9-1 (Clear the aisle): 6s speed surge after What's in that bag?
		if (T.Star == 0 && T.Talent[2] == 1 && T.TalentClock > 0) Mult *= 1.3f;
		// Pinchy L3-0 (Sideways scuttle): drives faster
		if (T.Star == 4 && T.Talent[0] == 0) Mult *= 1.2f;
		// Kevin L3-0 (Coffee run): drives faster
		if (T.Star == 8 && T.Talent[0] == 0) Mult *= 1.2f;
		return Mult;
	}

	bool Match::TalentKeepSpeedOnRam(const Structure& T) const
	{
		return T.Star == 0 && T.Talent[2] == 1 && T.TalentClock > 0;
	}

	int Match::TalentRamHarm(const Structure& T) const
	{
		return (T.Star == 4 && T.Talent[0] == 0) ? Spine : Blow;
	}

	void Match::TalentRam(Structure& T, Unit& U, float Fast, float RamHit)
	{
		if (!T.HasAnyTalent()) return;
		// Nana L3-0 (Heavy shopping): drops a heavy bag stunning nearby surfers (1.4s cooldown).
		if (T.Star == 0 && T.Talent[0] == 0 && T.TalentCool <= 0)
		{
			T.TalentCool = 1.4f;
			EffectAt(Cue::Blast, T.Pos, T.Pos, Kinds, .35f, 80);
			for (Unit* F : Near(T.Pos, 80))
			{
				Hold(*F, .7f);
				if (F != &U) Hurt(&T, *F, Blow, RamHit * .3f);
			}
		}
		// DJ Coconut L6-1 (Syncopation): ramming builds a groove that hurries nearby towers.
		if (T.Star == 1 && T.Talent[1] == 1)
		{
			T.TalentClock = std::min(6.f, T.TalentClock + 1.5f);
			for (auto& F : Towers) if (F.Star < 0 && Distance(F.Pos, T.Pos) <= PitReach) F.Hurry = std::max(F.Hurry, 1.2f);
		}
		// Captain Crumbs L3-1 (Breadcrumb trail): marks rammed surfer for +1 XP and weakens them.
		if (T.Star == 2 && T.Talent[0] == 1)
		{
			Weaken(U, 4.f, .15f);
			if (Pay() > 0 && U.Purse == 0 && U.Id % 2 == 0) U.Purse = 1; // every second one: all of them made him the only driver worth taking
		}
		// Pinchy L3-0 (Sideways scuttle): ramming counts toward his big-pinch cadence.
		if (T.Star == 4 && T.Talent[0] == 0) ++T.Shots;
		// Brrnard L3-0 (Snowplough): ramming freezes surfers solid and marks them brittle.
		if (T.Star == 5 && T.Talent[0] == 0)
		{
			Chill(U, 4.f, .5f);
			Hold(U, .9f);
			U.Iced = std::max(U.Iced, 1);
		}
		// Scaredy Crow L3-0 (Scarecrow sprint): ramming scatters nearby surfers back and pops swim rings.
		if (T.Star == 6 && T.Talent[0] == 0)
		{
			for (Unit* F : Near(T.Pos, 110))
			{
				F->Floats = false;
				if (F != &U) Push(*F, 55 * Fast);
			}
		}
		// Kevin L6-1 (Read the manual): ramming teaches Kevin faster.
		if (T.Star == 8 && T.Talent[1] == 1) Teach(T, 3);
	}

	float Match::TalentCrateReach(const Structure& T) const
	{
		if (T.Star == 2 && T.Talent[0] == 0) return T.Reach() * 1.3f;
		return DriveWide + 24.f;
	}

	void Match::TalentCrate(Structure& T, const Parcel& X)
	{
		if (!T.HasAnyTalent()) return;
		// Captain Crumbs L3-0 (Gull courier): gull swoop visual when fetching from afar.
		if (T.Star == 2 && T.Talent[0] == 0 && Distance(X.Pos, T.Pos) > DriveWide + 28.f)
			EffectAt(Cue::Shot, T.Pos, X.Pos, Kinds, .35f);
		// DJ Coconut L3-0 (Sound system): crate opening blasts a mini Drop the beat around it.
		if (T.Star == 1 && T.Talent[0] == 0)
		{
			EffectAt(Cue::Horn, X.Pos, X.Pos, Kinds, .5f, 200);
			for (Unit* U : Near(X.Pos, 200))
			{
				Hold(*U, 2.2f);
				Weaken(*U, 3.f, .2f);
			}
		}
		// Kevin L3-0 (Coffee run): every crate gives bonus XP (or Backwash charge in Piggy bank / No pay).
		if (T.Star == 8 && T.Talent[0] == 0)
		{
			if (Pay() > 0) Coins += int(std::round(25.f * Pay()));
			else Charge = std::min(SeaAt(), Charge + std::max(3, SeaAt() / 7));
		}
	}

	void Match::TalentShine(Structure& T, const std::vector<Unit*>& Aimed, float P, float Reach)
	{
		if (!T.HasAnyTalent() || Aimed.empty()) return;
		Unit& First = *Aimed.front();
		const Point C = First.Pos;
		const bool bParked = std::abs(T.Pace) < 60;

		// Nana Nitro L6
		if (T.Star == 0)
		{
			if (T.Talent[1] == 0 && T.Shots % 4 == 0)
			{
				// Brick inside: every 4th swing cracks armour and shoves harder.
				for (Unit* U : Near(C, 85)) { U->Armour *= .4f; Push(*U, 36, true); }
			}
			else if (T.Talent[1] == 1)
			{
				// Spare handbag: flings a second bag at the surfer closest to the tank in 1.45x reach.
				Unit* Front = nullptr;
				float BestLeft = 1e9f;
				const float FarR = Reach * 1.45f;
				for (Unit& U : Pack)
				{
					if (U.Away() || U.Aloft() || (U.Unseen() && !T.Sight) || Distance(T.Pos, U.Pos) > FarR) continue;
					const float Left = Roads[U.Way].Length - U.Along;
					if (Left < BestLeft) { BestLeft = Left; Front = &U; }
				}
				if (Front)
				{
					EffectAt(Cue::Shot, T.Pos, Front->Pos, Kinds, .25f);
					EffectAt(Cue::Blast, Front->Pos, Front->Pos, Kinds, .25f, 60);
					for (Unit* U : Near(Front->Pos, 60)) Hurt(&T, *U, Blow, P * .6f);
				}
			}
		}

		// DJ Coconut L6-0 (Double bass): coconut bounces once to a second surfer and chills.
		if (T.Star == 1 && T.Talent[1] == 0)
		{
			Unit* Next = nullptr; float Best = 115.f;
			for (Unit* U : Near(C, 115)) if (U != &First) if (const float D = Distance(C, U->Pos); D < Best) { Best = D; Next = U; }
			if (Next)
			{
				EffectAt(Cue::Shot, C, Next->Pos, Kinds, .2f);
				Chill(*Next, .9f, .25f);
				Hurt(&T, *Next, Blow, P * .85f);
			}
		}

		// Captain Crumbs L6
		if (T.Star == 2)
		{
			if (T.Talent[1] == 0)
			{
				// Swoop and steal: pecks pop swim rings and chip armour.
				for (size_t I = 0; I < std::min<size_t>(3, Aimed.size()); ++I)
				{
					Aimed[I]->Floats = false;
					Aimed[I]->Armour = std::max(0.f, Aimed[I]->Armour - 2.f);
				}
			}
			else if (T.Talent[1] == 1)
			{
				// Flock call: peck 2 extra targets (up to 5 total) and deal bonus to flyers.
				for (size_t I = 0; I < std::min<size_t>(3, Aimed.size()); ++I)
					if (Aimed[I]->Is(Flies)) Hurt(&T, *Aimed[I], Wind, P * .6f);
				for (size_t I = 3; I < std::min<size_t>(5, Aimed.size()); ++I)
				{
					EffectAt(Cue::Shot, T.Pos, Aimed[I]->Pos, Kinds, .25f);
					Aimed[I]->Shown = 1.e6f;
					Hurt(&T, *Aimed[I], Wind, P * (Aimed[I]->Is(Flies) ? 1.6f : .8f));
				}
			}
		}

		// Professor Puddle L6
		if (T.Star == 3)
		{
			if (T.Talent[1] == 0 && T.Shots % 2 == 0)
			{
				// Double suds: every second bubble bursts twice in a wider splash and holds up to 3.
				EffectAt(Cue::Blast, C, C, Kinds, .4f, 115);
				int HeldN = 0;
				for (Unit* U : Near(C, 115))
				{
					U->Wet = std::max(U->Wet, 5.f);
					Hurt(&T, *U, Water, P * .55f);
					if (++HeldN <= 3) Hold(*U, .55f);
				}
			}
			else if (T.Talent[1] == 1)
			{
				// Acid rain: bubbles strip armour and weaken soaked surfers.
				for (Unit* U : Near(C, 80))
				{
					U->Armour = std::max(0.f, U->Armour - 4.f);
					Weaken(*U, 3.5f, .18f);
				}
			}
		}

		// Pinchy L3-1 (Ambush claw) & L6 (Clean clip / Two claws)
		if (T.Star == 4)
		{
			const bool bNormalBig = (T.Shots % 6 == 0);
			const bool bAmbushBig = (T.Talent[0] == 1 && bParked && T.Shots % 4 == 0 && !bNormalBig);
			if (bAmbushBig)
			{
				// Upgrade this 4th shot into a big pinch (already dealt 1.3*P, add 3.7*P with Grip=3).
				const float WasGrip = Grip; Grip = 3;
				Hurt(&T, First, Spine, P * 3.7f);
				Grip = WasGrip;
				EffectAt(Cue::Blast, C, C, Kinds, .25f, 45);
			}
			else if (T.Talent[0] == 1 && bParked && bNormalBig && First.Plan && First.Health > 0)
			{
				// Extra grit pressure on boss wind-ups on normal 6th big pinch while parked.
				const float WasGrip = Grip; Grip = 3;
				Hurt(&T, First, Spine, P * .5f);
				Grip = WasGrip;
			}
			if (T.Talent[1] == 0 && (bNormalBig || bAmbushBig) && !First.Away())
			{
				// Clean clip: finish non-bosses under 25% health; extra spine bite on bosses.
				if (!First.Boss() && !First.Floats && First.Health > 0 && First.Health < First.Max * .25f)
					Hurt(&T, First, Spine, First.Health * 40.f + 1.f); // no pan and no helmet helps against it
				else if (First.Boss() && First.Health > 0)
					Hurt(&T, First, Spine, P * 1.0f);
			}
			else if (T.Talent[1] == 1 && Aimed.size() >= 2)
			{
				// Two claws: pinches a second surfer beside the first and chips armour.
				Unit& Second = *Aimed[1];
				EffectAt(Cue::Shot, T.Pos, Second.Pos, Kinds, .2f);
				Second.Armour = std::max(0.f, Second.Armour - 2.f);
				Hurt(&T, Second, Spine, P * .75f);
			}
		}

		// Brrnard L6
		if (T.Star == 5)
		{
			if (T.Talent[1] == 0 && T.Shots % 3 == 0)
			{
				// Deep freeze: every third breath freezes the front surfer solid.
				Hold(First, 1.4f);
				First.Iced = std::max(First.Iced, 1);
			}
			else if (T.Talent[1] == 1)
			{
				// Frostbite: strips armour and weakens everyone chilled.
				for (Unit* U : Near(C, 95))
				{
					U->Armour = std::max(0.f, U->Armour - 2.f);
					Weaken(*U, 3.f, .16f);
					Chill(*U, 3.5f, .4f);
				}
			}
		}

		// Scaredy Crow L3-1 (Lookout post reveal) & L6 (Jump scare / Crow flock)
		if (T.Star == 6)
		{
			if (T.Talent[0] == 1 && bParked)
			{
				for (Unit& U : Pack) if (U.Unseen() && Distance(T.Pos, U.Pos) <= Reach * 1.25f) U.Shown = 1.e6f;
			}
			if (T.Talent[1] == 0)
			{
				// Jump scare: strips armour and weakens startled surfers; 3rd shot holds front target.
				for (Unit* U : Near(C, 70)) { U->Armour = std::max(0.f, U->Armour - 3.f); Weaken(*U, 3.f, .16f); }
				if (T.Shots % 3 == 0) Hold(First, .9f);
			}
			else if (T.Talent[1] == 1)
			{
				// Crow flock: grounds flyers and deals bonus air damage.
				for (Unit* U : Near(C, 70)) if (U->Is(Flies)) { U->Low = std::max(U->Low, 4.f); Hurt(&T, *U, Blow, P * .65f); }
			}
		}

		// Auntie Gravity L6
		if (T.Star == 7)
		{
			if (T.Talent[1] == 0)
			{
				// Falling apples: grounded flyers and big/boss surfers take an extra slam.
				for (Unit* U : Near(C, 75))
					if (U->Is(Flies) || U->Is(Large) || U->Boss()) { U->Floats = false; Hurt(&T, *U, Blow, P * .75f); }
			}
			else if (T.Talent[1] == 1)
			{
				// Static cling: shock arcs to up to 3 nearby surfers.
				int Jumps = 0;
				for (Unit* U : Near(C, 145))
				{
					if (U == &First) continue;
					EffectAt(Cue::Shot, C, U->Pos, Zap, .2f);
					Hurt(&T, *U, Shock, P * .65f);
					if (++Jumps >= 3) break;
				}
			}
		}

		// Kevin L6-0 (Borrowed notes): every 5th shot adds a mini-trick from another hero.
		if (T.Star == 8 && T.Talent[1] == 0 && T.Shots % 5 == 0)
		{
			const int Borrow = (T.Role + T.Shots / 5) % (Heroes - 1);
			EffectAt(Cue::Blast, C, C, Kinds, .3f, 80);
			switch (Borrow)
			{
			case 0: for (Unit* U : Near(C, 80)) { Push(*U, 24); Hurt(&T, *U, Blow, P * .7f); } break;
			case 1: for (Unit* U : Near(C, 80)) Weaken(*U, 3.f, .18f); break;
			case 2: for (Unit* U : Near(C, 90)) { U->Shown = 1.e6f; Hurt(&T, *U, Wind, P * .7f); } break;
			case 3: for (Unit* U : Near(C, 85)) { U->Wet = std::max(U->Wet, 5.f); Hold(*U, .5f); } break;
			case 4: First.Armour = std::max(0.f, First.Armour - 4.f); Hurt(&T, First, Spine, P * 1.4f); break;
			case 5: for (Unit* U : Near(C, 90)) Chill(*U, 3.f, .4f); break;
			case 6: for (Unit* U : Near(C, 75)) Push(*U, 50); break;
			default: for (Unit* U : Near(C, 85)) { if (U->Is(Flies)) U->Low = std::max(U->Low, 3.5f); Hurt(&T, *U, Shock, P * .75f); } break;
			}
		}
	}

	void Match::TalentEncore(Structure& T, int Slot, float M, float Reach, const std::vector<Unit*>& All, const std::vector<Unit*>& In, Unit* Top)
	{
		if (!T.HasAnyTalent()) return;
		const auto Everywhere = [&](Item What, float Lasts, float Size, float Hit, float Pace, int Uses, int Count)
		{
			for (int R = 0; R < int(Roads.size()); ++R) for (int I = 0; I < Count; ++I)
				Lay(T, What, R, Pace > 0 ? Roads[R].Length - 20 - float(I) * 150 : Roads[R].Length * (float(I) + .6f) / float(Count), Lasts, Size, Hit, Pace, Uses, 6);
		};

		// Nana Nitro L9
		if (T.Star == 0)
		{
			if (T.Talent[2] == 0 && Slot == 0)
			{
				for (auto& F : Towers) { F.Asleep = 0; F.bPacked = false; }
				T.Ready = std::max(0.f, T.Ready - 10.f);
			}
			else if (T.Talent[2] == 1 && Slot == 1)
			{
				T.Fuel = 1.f;
				T.TalentClock = 6.f;
			}
		}
		// DJ Coconut L9
		else if (T.Star == 1)
		{
			if (T.Talent[2] == 0 && Slot == 0)
			{
				for (Unit* U : In) { U->Floats = false; Push(*U, 110, true); }
			}
			else if (T.Talent[2] == 1 && Slot == 1)
			{
				Charge = std::min(SeaAt(), Charge + std::max(1, SeaAt() / 3));
				T.Again = std::max(0.f, T.Again - 15.f);
			}
		}
		// Captain Crumbs L9
		else if (T.Star == 2)
		{
			if (T.Talent[2] == 0 && Slot == 0)
			{
				if (!Rule().Pure && !More.bNoCrates) Drop();
				T.TalentClock = 10.f;
				Support();
			}
			else if (T.Talent[2] == 1 && Slot == 1)
			{
				for (Unit* U : All)
				{
					U->Wet = std::max(U->Wet, 6.f);
					if (U->Is(Flies)) Push(*U, 180, true);
				}
			}
		}
		// Professor Puddle L9
		else if (T.Star == 3)
		{
			if (T.Talent[2] == 0 && Slot == 0)
			{
				auto Rich = All;
				std::sort(Rich.begin(), Rich.end(), [](const Unit* L, const Unit* R) { return L->Health > R->Health; });
				for (size_t I = 0; I < std::min<size_t>(10, Rich.size()); ++I)
				{
					const Point P = Rich[I]->Pos;
					for (Unit* F : Near(P, 90)) { F->Wet = std::max(F->Wet, 8.f); Hurt(&T, *F, Water, 18 * M); }
				}
			}
			else if (T.Talent[2] == 1 && Slot == 1)
			{
				Charge = std::min(SeaAt(), Charge + std::max(1, SeaAt() / 3));
				for (Unit* U : All) if (!U->Boss()) Push(*U, 85, true);
			}
		}
		// Pinchy L9
		else if (T.Star == 4)
		{
			if (T.Talent[2] == 0 && Slot == 0 && Top && !Top->Away())
			{
				if (Top->Plan) Break(*Top);
				Top->Soft = std::max(Top->Soft, 3.5f);
				Top->Held = std::max(Top->Held, 1.5f);
			}
			else if (T.Talent[2] == 1 && Slot == 1)
			{
				// Pinch parade: extra splash around alive surfers to match Snip snap's chaos.
				int Splashes = 0;
				for (Unit* U : All)
				{
					if (++Splashes > 12) break;
					for (Unit* F : Near(U->Pos, 55)) if (F != U) Hurt(&T, *F, Spine, 16 * M);
				}
			}
		}
		// Brrnard L9
		else if (T.Star == 5)
		{
			if (T.Talent[2] == 0 && Slot == 0)
			{
				for (Unit* U : In) U->Iced = 2;
			}
			else if (T.Talent[2] == 1 && Slot == 1)
			{
				// Snowball fight: upgrade the freshly laid snowmen and add 2 more per road.
				for (Thing& X : Things)
					if (X.What == Item::Snowman && X.Owner == T.Id && X.Life >= 11.5f) { X.Life = X.Total = 16.f; X.Uses = 8; X.Hit *= 1.35f; }
				Everywhere(Item::Snowman, 16, 48, 24 * M, 0, 8, 2);
			}
		}
		// Scaredy Crow L9
		else if (T.Star == 6)
		{
			if (T.Talent[2] == 0 && Slot == 0)
			{
				for (Unit* U : In) if (U->Boss() && U->Plan) Break(*U);
				T.Ready = std::max(0.f, T.Ready - 8.f);
			}
			else if (T.Talent[2] == 1 && Slot == 1)
			{
				for (Unit* U : All) { Chill(*U, 9.f, .35f); Weaken(*U, 8.f, .15f); }
			}
		}
		// Auntie Gravity L9
		else if (T.Star == 7)
		{
			if (T.Talent[2] == 0 && Slot == 0)
			{
				for (Unit* U : All) Hold(*U, U->Boss() ? .6f : 2.f, true);
				T.Ready = std::max(0.f, T.Ready - 12.f);
			}
			else if (T.Talent[2] == 1 && Slot == 1)
			{
				for (Unit* U : All)
				{
					U->Armour *= .5f;
					if (U->Boss() && U->Plan) Break(*U);
					if (U->Boss()) Hurt(&T, *U, Blow, 40 * M);
				}
			}
		}
		// Kevin L9-0 (Temp cover): using either trick shaves a quarter off the other's wait.
		else if (T.Star == 8 && T.Talent[2] == 0)
		{
			if (Slot == 0) T.Again *= .75f;
			else T.Ready *= .75f;
		}
		(void)Reach;
	}

	void Match::TalentSupport()
	{
		for (size_t C = size_t(Built()); C < Towers.size(); ++C) TalentSupport(int(C));
	}

	void Match::TalentSupport(int H)
	{
		Structure& HeroT = Towers[size_t(H)];
		if (!HeroT.HasAnyTalent()) return;
		const bool bParked = std::abs(HeroT.Pace) < 60;
		const float AuraR = HeroT.Reach();

		// Nana Nitro L3-1 (Front porch): parked, nearby towers are immune to sleep/daze.
		if (HeroT.Star == 0 && HeroT.Talent[0] == 1 && bParked)
		{
			const float PorchR = std::max(AuraR, PitReach);
			for (size_t I = 0; I < Towers.size(); ++I)
				if (int(I) != H && Distance(Towers[I].Pos, HeroT.Pos) <= PorchR) Towers[I].Steady = true;
		}
		// Pinchy L3-1 (Ambush claw): parked, reaches a bit further to snap passers-by.
		if (HeroT.Star == 4 && HeroT.Talent[0] == 1 && bParked)
		{
			HeroT.Far *= 1.15f;
		}
		// DJ Coconut L3-1 (Request line): parked, nearby towers reach further and spot boxes.
		if (HeroT.Star == 1 && HeroT.Talent[0] == 1 && bParked)
		{
			for (size_t I = 0; I < Towers.size(); ++I)
				if (int(I) != H && Distance(Towers[I].Pos, HeroT.Pos) <= AuraR) { Towers[I].Sight = true; Towers[I].Far *= 1.12f; }
		}
		// DJ Coconut L6-1 (Syncopation): groove speeds up towers within PitReach.
		if (HeroT.Star == 1 && HeroT.Talent[1] == 1 && HeroT.TalentClock > 0)
		{
			for (size_t I = 0; I < Towers.size(); ++I)
				if (int(I) != H && Distance(Towers[I].Pos, HeroT.Pos) <= PitReach) Towers[I].Fast *= 1.15f;
		}
		// Captain Crumbs L9-0 (All you can eat): rapid pecking during Snack time.
		if (HeroT.Star == 2 && HeroT.Talent[2] == 0 && HeroT.TalentClock > 0)
		{
			HeroT.Fast *= 1.35f;
		}
		// Scaredy Crow L3-1 (Lookout post): parked, spots hidden boxes for nearby towers and reaches a bit further.
		if (HeroT.Star == 6 && HeroT.Talent[0] == 1 && bParked)
		{
			HeroT.Sight = true;
			HeroT.Far *= 1.1f;
			for (size_t I = 0; I < Towers.size(); ++I)
				if (int(I) != H && Distance(Towers[I].Pos, HeroT.Pos) <= PitReach) Towers[I].Sight = true;
		}
		// Scaredy Crow L6-1 (Crow flock): reaches further down the road.
		if (HeroT.Star == 6 && HeroT.Talent[1] == 1) HeroT.Far *= 1.18f;

		// Kevin L3-1 (Shadowing): parked beside a tower, copies sight/air and speeds up + boosts closest tower.
		if (HeroT.Star == 8 && HeroT.Talent[0] == 1 && bParked)
		{
			int BestIdx = -1; float Best = PitReach;
			for (size_t I = 0; I < Towers.size(); ++I)
			{
				if (int(I) == H) continue;
				const float D = Distance(Towers[I].Pos, HeroT.Pos);
				if (D <= PitReach)
				{
					if (Towers[I].Sight || Towers[I].Has(Light)) HeroT.Sight = true;
					if (Towers[I].High || Kits[Towers[I].Type].Air || (Towers[I].Merge >= 0 && Kits[Towers[I].Mate.Type].Air)) HeroT.High = true;
					if (D < Best) { Best = D; BestIdx = int(I); }
				}
			}
			if (BestIdx >= 0) { HeroT.Fast *= 1.18f; Towers[size_t(BestIdx)].Strong *= 1.12f; }
		}
	}

	void Match::TalentHurt(Structure* T, Unit& U, int What, float& Power)
	{
		if (!T || T->Star >= 0) return;
		for (size_t C = size_t(Built()); C < Towers.size(); ++C) TalentHurt(*T,int(C),U,Power);
		(void)What;
	}

	void Match::TalentHurt(const Structure& T, int H, Unit& U, float& Power)
	{
		const Structure& HeroT = Towers[size_t(H)];
		if (!HeroT.HasAnyTalent() || std::abs(HeroT.Pace) >= 60) return;
		const float D = Distance(T.Pos, HeroT.Pos);

		// Nana Nitro L3-1 (Front porch): nearby towers hit bosses & large surfers harder.
		if (HeroT.Star == 0 && HeroT.Talent[0] == 1 && D <= std::max(HeroT.Reach(), PitReach) && (U.Boss() || U.Is(Large)))
			Power *= 1.18f;
		// Professor Puddle L3-1 (Lab assistant): nearby towers soak every surfer they hit.
		if (HeroT.Star == 3 && HeroT.Talent[0] == 1 && D <= PitReach)
			U.Wet = std::max(U.Wet, 3.f);
		// Brrnard L3-1 (Cool head): nearby towers hit slowed and frozen surfers harder.
		if (HeroT.Star == 5 && HeroT.Talent[0] == 1 && D <= PitReach && (U.Slow > 0 || U.Held > 0))
			Power *= 1.16f;
		// Auntie Gravity L3-1 (Heavy aura): nearby towers hit flyers harder and chill big ones.
		if (HeroT.Star == 7 && HeroT.Talent[0] == 1 && D <= PitReach)
		{
			if (U.Is(Flies)) Power *= 1.25f;
			if (U.Is(Large) || U.Boss()) Chill(U, 1.2f, .2f);
		}
	}

	void Match::TalentEvening(Structure& T)
	{
		if (!T.HasAnyTalent()) return;
		// Kevin L9-1 (Promoted!): switches to a fresh hero role every wave and trims both waits.
		if (T.Star == 8 && T.Talent[2] == 1)
		{
			T.Role = (T.Role + 1) % (Heroes - 1);
			T.Ready *= .5f;
			T.Again *= .5f;
			Support();
		}
	}
}
