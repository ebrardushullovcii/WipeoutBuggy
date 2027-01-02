#pragma once
// What the robots of play.cpp choose besides towers: prizes, bargains and the like. Include it after play.cpp.
#include "TideCurses.h"

namespace
{
	/** How well liked a prize is, the best first. */
	constexpr Prize Liked[] = { Prize::Overtime, Prize::Heavy, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Piggy, Prize::Tips, Prize::Arms, Prize::Sale, Prize::Bosses, Prize::Lives, Prize::Frost, Prize::Crates, Prize::Sea, Prize::Glue, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit, Prize::Bumper };
	float Likes(int P) { for (int I = 0; I < Prizes; ++I) if (int(Liked[I]) == P) return 1 - float(I)/float(Prizes); return 0; }
	int PickPrize(Match& G, Player& P, int Skill)
	{
		if (Skill == 4) return P.PickPrize4();
		if (Skill < 2) return G.Wave/PrizeEvery % 3;
		int Best = 0; for (int I = 1; I < 3; ++I) if (Likes(G.Three[I]) > Likes(G.Three[Best])) Best = I;
		return Best;
	}
	/** How much the next step of a curse would take away from these towers, as a share of their strength. */
	float Hurts(const Match& G, Curse C)
	{
		float All = 0, Hit = 0; int Of[Kinds] = {}, Built = 0; const int R = G.More.Rank(C) + 1;
		for (const auto& T : G.Towers)
		{
			if (T.Star >= 0) continue;
			++Built; const float W = float(T.Paid); All += W; const int Nth = ++Of[T.Type], Harm = Kits[T.Type].Harm;
			const auto Is = [&](int What) { return (Harm & What) != 0; };
			switch (C)
			{
			case Curse::Union: if (Nth > 4-R) Hit += W*.5f; break;
			case Curse::Raincoats: if (Is(Water | Cold)) Hit += W*.3f; break;
			case Curse::Boots: if (Is(Shock)) Hit += W*.3f; break;
			case Curse::Helmets: if (Is(Blow | Spine)) Hit += W*.3f; break;
			case Curse::Coffee: if (T.Has(Ice) || T.Has(Fan) || T.Has(Whirlpool) || T.Has(Decoy) || T.Has(Signpost)) Hit += W*.3f; break;
			case Curse::Kites: if (!Kits[T.Type].Air && !T.High) Hit += W*.3f; break;
			case Curse::Boxes: if (!T.Sight) Hit += W*.25f; break;
			case Curse::Hats: if (Kits[T.Type].Hit < 14) Hit += W*.3f; break;
			default: Hit += W*.12f; break;
			}
		}
		return C == Curse::Rent ? float(std::max(0,Built-6))*.02f : All > 0 ? Hit/All : 0;
	}
	int PickBargain(const Match& G, int Skill)
	{
		if (Skill < 2) return G.More.Bargains % 3;
		int Best = 0; float Top = -9;
		for (int I = 0; I < 3; ++I)
		{
			const float V = (G.Three[I] >= Prizes ? .3f : Likes(G.Three[I]))*.15f - Hurts(G,Curse(G.More.Offered[I]));
			if (V > Top) { Top = V; Best = I; }
		}
		return Best;
	}
}
