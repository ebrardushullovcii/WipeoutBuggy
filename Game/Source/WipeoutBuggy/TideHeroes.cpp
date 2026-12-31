// Heroes: one driver without a car. Learns after every wave and has two tricks.
#include "TideDefense.h"
#include <algorithm>
#include <cmath>

namespace Tide
{
	const Hero Cast[Heroes] = {
		{ "Nana Nitro", "driver-nana-nitro", "Swings her handbag at everyone close by. Towers near her hit harder.", 280, 185, 1.1f, 17, Blow, true,
			{ "Full throttle", "Every tower works at double speed for 6 seconds", 45 }, { "What's in that bag?", "Knocks down everyone on the island, hardest the strongest", 60 } },
		{ "DJ Coconut", "driver-dj-coconut", "Throws coconuts to the beat. Towers near him work faster.", 250, 215, .55f, 12, Blow, true,
			{ "Drop the beat", "Everyone in reach has to dance", 35 }, { "Encore", "Every other tower's ability is ready again", 90 } },
		{ "Captain Crumbs", "driver-captain-crumbs", "His seagull pecks at three at a time. Finds a little XP after every wave.", 300, 230, .9f, 8, Wind, true,
			{ "Snack time", "Everyone beaten in the next 10 seconds pays 2 XP more", 50 }, { "Seagull swarm", "Gulls hit everyone and bring flyers down", 50 } },
		{ "Professor Puddle", "driver-professor-puddle", "Blows bubbles that soak a whole group.", 240, 215, 1.1f, 11, Water, true,
			{ "Bubble trouble", "Puts the strongest ten in bubbles", 40 }, { "Pop quiz", "Waves roll up every path and wash off all armour", 55 } },
		{ "Pinchy", "driver-pinchy", "Pinches one at a time. Every sixth pinch hurts five times as much.", 280, 190, .6f, 14, Spine, true,
			{ "Big pinch", "One terrible pinch for the strongest", 25 }, { "Snip snap", "Twenty pinches all over the island", 50 } },
		{ "Brrnard", "driver-brrnard", "His breath slows everyone in front of him.", 240, 200, 1, 11, Cold, true,
			{ "Cold snap", "Freezes everyone in reach", 35 }, { "Snowed in", "Snowmen on every path", 55 } },
		{ "Scaredy Crow", "driver-scaredy-crow", "Startles them so much that they jump back.", 240, 195, 1.2f, 21, Blow, true,
			{ "Boo!", "Everyone in reach runs back", 35 }, { "Haunted beach", "The whole island turns round and runs", 70 } },
		{ "Auntie Gravity", "driver-auntie-gravity", "Pulls flyers down, and lets her neighbours hit them.", 270, 220, 1.2f, 14, Shock, true,
			{ "Heavy feet", "Everyone is slower and takes more damage for 7 seconds", 40 }, { "Zero gravity", "Lifts everyone up and lets go", 55 } },
		{ "Kevin the intern", "driver-kevin-the-intern", "Pretends to be one of the others, a different one each time.", 240, 200, 1, 10, Blow, true,
			{ "Uh, this one?", "Whatever the hero he copies would do", 45 }, { "And this?", "The other thing", 60 } }
	};

	int Match::Hire(int Which, Point P)
	{
		P = Snap(P);
		if (Finished() || Which < 0 || Which >= Heroes || Hired() >= 0 || Crowded() || !Afford(Cast[Which].Cost) || Ground(P) != Site::Clear) return -1;
		Coins -= Cast[Which].Cost;
		Structure T;
		T.Type = Kinds; T.Pos = P; T.Paid = Cast[Which].Cost; T.Id = ++Ids;
		T.Star = Which; T.Level = Owns(Gift::Trophy) ? 2 : 1;
		T.Role = Which == Heroes-1 ? int(Roll()*float(Heroes-1)) % (Heroes-1) : Which;
		if (T.Role == 4) T.Prefer = Aim::Strong;
		if (const int Q = Square(P); Q >= 0) T.Under = 1u << Islands[Map].Squares[size_t(Q)].Kind;
		Towers.push_back(T);
		EffectAt(Cue::Build,P,P,Kinds,.38f);
		Support();
		return int(Towers.size())-1;
	}
	void Match::Teach(Structure& T, int Points)
	{
		T.Learned += Points;
		while (T.Needs() > 0 && T.Learned >= T.Needs())
		{
			T.Learned -= T.Needs(); ++T.Level;
			EffectAt(Cue::Build,T.Pos,T.Pos,Kinds,.6f);
		}
	}

	bool Match::Shine(Structure& T)
	{
		const Hero& H = Cast[T.Role];
		const float P = H.Hit * Might(T,T), Reach = T.Reach(T);
		const auto Aimed = Pick(T,T,Reach,6);
		if (Aimed.empty()) return false;
		Unit& First = *Aimed.front();
		++T.Shots;
		const Point C = First.Pos;
		const auto Shoot = [&](Point To) { EffectAt(Cue::Shot,T.Pos,To,Kinds,.25f); };
		Shoot(C);
		switch (T.Role)
		{
		case 0: EffectAt(Cue::Blast,C,C,Kinds,.3f,85); for (Unit* U : Near(C,85)) { Hurt(&T,*U,Blow,P); Push(*U,14); } break;
		case 1: Hurt(&T,First,Blow,P*1.4f); for (Unit* U : Near(C,45)) if (U != &First) Hurt(&T,*U,Blow,P*.7f); break;
		case 2: for (size_t I = 0; I < std::min<size_t>(3,Aimed.size()); ++I) { Shoot(Aimed[I]->Pos); Aimed[I]->Shown = 1.e6f; Hurt(&T,*Aimed[I],Wind,P*1.6f); } break;
		case 3: EffectAt(Cue::Blast,C,C,Kinds,.4f,80); for (Unit* U : Near(C,80)) { U->Wet = 5; U->Shown = 1.e6f; Hurt(&T,*U,Water,P*1.3f); } Hold(First,.6f); break;
		case 4: Hurt(&T,First,Spine,P*(T.Shots%6 == 0 ? 5.f : 1.3f)); break;
		case 5: EffectAt(Cue::Blast,C,C,Kinds,.3f,95); for (Unit* U : Near(C,95)) { Chill(*U,2.5f,.4f); Hurt(&T,*U,Cold,P); } break;
		case 6: EffectAt(Cue::Blast,C,C,Kinds,.3f,70); for (Unit* U : Near(C,70)) { Push(*U,55); Hurt(&T,*U,Blow,P); } break;
		default: for (Unit* U : Near(C,75)) { if (U->Is(Flies)) U->Low = 3.5f; Weaken(*U,2,.12f); Hurt(&T,*U,Shock,P*(U->Is(Flies) ? 1.8f : 1.f)); } break;
		}
		return true;
	}

	bool Match::Encore(Structure& T, int Slot)
	{
		const float M = Might(T,T), Reach = T.Reach(T);
		const auto All = Near(T.Pos,Anywhere), In = Near(T.Pos,Reach);
		Unit* Top = nullptr;
		for (Unit* U : All) if (!Top || (U->Boss() != Top->Boss() ? U->Boss() : U->Health > Top->Health)) Top = U;
		const auto Pin = [](Unit& U, float Seconds) { U.Held = std::max(U.Held, U.Boss() ? Seconds*.25f : Seconds); };
		const auto Everywhere = [&](Item What, float Lasts, float Size, float Hit, float Pace, int Uses, int Count)
		{
			for (int R = 0; R < int(Roads.size()); ++R) for (int I = 0; I < Count; ++I)
				Lay(T,What,R,Pace > 0 ? Roads[R].Length-20-float(I)*150 : Roads[R].Length*(float(I)+.6f)/float(Count),Lasts,Size,Hit,Pace,Uses,6);
		};
		EffectAt(Cue::Horn,T.Pos,T.Pos,Kinds,.8f,Slot ? 600.f : Reach);
		switch (T.Role*2 + Slot)
		{
		case 0: for (auto& F : Towers) F.Hurry = std::max(F.Hurry,6.f); break;
		case 1: for (Unit* U : All) { Hurt(&T,*U,Blow,(U == Top ? 110.f : 28.f)*M); Pin(*U,2); } break;
		case 2: for (Unit* U : In) { Pin(*U,4); Weaken(*U,4,.25f); } break;
		case 3: for (auto& F : Towers) if (F.Star < 0) F.Ready = 0; break;
		case 4: Feast = 10; break;
		case 5: for (Unit* U : All) { if (U->Is(Flies)) U->Low = 6; U->Shown = 1.e6f; Hurt(&T,*U,Wind,36*M); } break;
		case 6:
		{
			auto Rich = All;
			std::sort(Rich.begin(),Rich.end(),[](const Unit* L, const Unit* R) { return L->Health > R->Health; });
			for (size_t I = 0; I < std::min<size_t>(10,Rich.size()); ++I) { Rich[I]->Wet = 8; Pin(*Rich[I],5); EffectAt(Cue::Blast,Rich[I]->Pos,Rich[I]->Pos,Kinds,.6f,45); }
			break;
		}
		case 7: for (Unit* U : All) U->Armour = 0; Everywhere(Item::Wave,12,90,24*M,520,1000,3); break;
		case 8: if (Top) { EffectAt(Cue::Blast,Top->Pos,Top->Pos,Kinds,.5f,60); Hurt(&T,*Top,Spine,150*M); } break;
		case 9: for (int I = 0; I < 20 && !All.empty(); ++I) { Unit& U = *All[size_t(Roll()*float(All.size())) % All.size()]; EffectAt(Cue::Shot,T.Pos,U.Pos,Kinds,.4f); Hurt(&T,U,Spine,45*M); } break;
		case 10: for (Unit* U : In) { Pin(*U,3.5f); Hurt(&T,*U,Cold,16*M); } break;
		case 11: Everywhere(Item::Snowman,12,44,18*M,0,5,6); break;
		case 12: for (Unit* U : In) { Push(*U,420,true); Hurt(&T,*U,Blow,16*M); } break;
		case 13: Curtain = 6; break;
		case 14: for (Unit* U : All) { if (U->Is(Flies)) U->Low = 7; Chill(*U,7,.4f); Weaken(*U,7,.35f); } break;
		case 15: for (Unit* U : All) { if (!U->Boss() && !U->Is(Stays)) Pin(*U,1.5f); Hurt(&T,*U,Blow,(U->Is(Large) ? 60.f : 34.f)*M); } break;
		default: break;
		}
		(Slot ? T.Again : T.Ready) = Slot ? Cast[T.Role].Second.Cool : Cast[T.Role].First.Cool;
		return true;
	}
}
