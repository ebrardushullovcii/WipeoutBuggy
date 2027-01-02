// What towers do: aiming, attacks, what they give each other, things on the path, abilities and what merges do together.
#include "TideCareer.h"
#include "TideLegends.h"
#include <algorithm>
#include <cmath>
#include <utility>

namespace Tide
{
	namespace
	{
		// Both arms of a merged tower, or the only one.
		struct Arms
		{
			Arm* List[2]; int Count;
			explicit Arms(Structure& T) : List{ &T, &T.Mate }, Count(T.Merge >= 0 ? 2 : 1) {}
			Arm** begin() { return List; }
			Arm** end() { return List + Count; }
		};
		float Pause(const Structure& T, const Arm& W)
		{
			float I = T.Star >= 0 ? Cast[T.Role].Interval : Kits[W.Type].Interval;
			switch (W.Type)
			{
			case Cannon: if (W.B >= 6) I = .2f; else if (W.B >= 5) I *= 1.25f; break;
			case Ice: if (W.B >= 3) I = .3f; break;
			case Zap: if (W.B >= 1) I *= .8f; if (W.B >= 3) I *= 1.6f; break;
			case Decoy: if (W.B >= 2) I *= .75f; break;
			case Ramp: if (W.A >= 2) I /= 1 + .1f*std::min(5.f, W.Rush); break;
			case Light: if (W.A >= 3) I *= .5f; break;
			case Guard: if (W.B >= 2) I *= .75f; break;
			case Urchin: if (W.A >= 1) I *= .72f; break;
			case Crab: if (W.B >= 1) I *= .8f; break;
			default: break;
			}
			if (T.bLegend) I *= LegendPace(W.Type);
			return I / (T.Fast * (T.Hurry > 0 ? 2.f : 1.f));
		}
		size_t CountNear(const std::vector<Unit>& All, Point C, float R)
		{
			size_t N = 0;
			const float R2 = R * R;
			for (const Unit& U : All) if (!U.Away() && DistSq(C, U.Pos) <= R2) ++N;
			return N;
		}
	}

	float Match::Might(const Structure& T, const Arm& W) const
	{
		// Per path, found by measuring with harness/tide/towers.cpp. It counts in full from the third step on.
		static constexpr float PathEdge[Kinds][2] = {
			{ .9f, 1 }, { 1, 1 }, { 1.1f, .85f }, { 1, 1.1f }, { 1.3f, 1 }, { 1.6f, 1.85f }, { 1.3f, .9f }, { .85f, 1 },
			{ 1.15f, 1 }, { 1, 1 }, { 1.2f, 2.3f }, { 1.3f, 1.1f }, { 1.2f, 1.7f }, { 1.4f, 1.35f }, { 1, 1 }
		};
		constexpr float M[Steps+1] = { 1, 1.2f, 1.5f, 2.1f, 2.8f, 3.7f, 5.f };
		if (T.Star >= 0) return std::pow(1.22f, float(T.Level-1)) * T.Strong * Tune.Damage;
		float V = M[W.Top()] * (W.Top() >= 3 ? PathEdge[W.Type][W.Lead()] : 1.f) * T.Strong * Tune.Damage * (T.Merge >= 0 ? 1.15f : 1.f);
		if (T.bLegend) V *= LegendPower(W.Type);
		return V;
	}
	Structure* Match::Owner(unsigned Id)
	{
		for (auto& T : Towers) if (T.Id == Id) return &T;
		return nullptr;
	}
	bool Match::Can(const Structure& T, const Arm& W, const Unit& U) const
	{
		return !U.Away() && (!U.Aloft() || Kits[W.Type].Air || T.High);
	}
	Match::UnitList Match::Near(Point C, float R)
	{
		UnitList Found;
		const float R2 = R * R;
		for (Unit& U : Pack) if (!U.Away() && DistSq(C,U.Pos) <= R2) Found.push_back(&U);
		return Found;
	}
	Match::UnitList Match::Pick(const Structure& T, const Arm& W, float Reach, int Count)
	{
		UnitList Found;
		const bool bSight = T.Sight || W.Type == Light;
		const float Sky = W.Type == Fan && W.B >= 3 ? Reach*1.8f : Reach;
		const float Reach2 = Reach * Reach, Sky2 = Sky * Sky;
		const bool bMaze = CustomOf(Map).What == Quirk::Maze;
		for (Unit& U : Pack)
			if (Can(T,W,U) && (!U.Unseen() || bSight) && DistSq(T.Pos,U.Pos) <= (U.Aloft() ? Sky2 : Reach2) && !(bMaze && !U.Aloft() && Hidden(T.Pos,U.Pos))) Found.push_back(&U);
		if (Found.size() <= 1) return Found;
		const auto Left = [this](const Unit* U) { return Roads[U->Way].Length - U->Along; };
		const auto Before = [&](const Unit* L, const Unit* R)
		{
			switch (T.Prefer)
			{
			case Aim::Last: return Left(L) > Left(R);
			case Aim::Strong: return L->Health != R->Health ? L->Health > R->Health : Left(L) < Left(R);
			case Aim::Close: return DistSq(T.Pos,L->Pos) < DistSq(T.Pos,R->Pos);
			default: return Left(L) < Left(R);
			}
		};
		if (int(Found.size()) > Count)
		{
			std::partial_sort(Found.begin(), Found.begin()+Count, Found.end(), Before);
			Found.resize(size_t(Count));
		}
		else std::sort(Found.begin(), Found.end(), Before);
		return Found;
	}
	bool Match::Spot(const Structure& T, float Reach, int& Way, float& Along)
	{
		int Seen = 0;
		const float Shared = ForkAt(); // up to the fork everybody is on the first road
		const float ReachSq = Reach * Reach + 1e-2f;
		constexpr float FreeSq = 25.f * 25.f + 1e-2f;
		for (int R = 0; R < int(Roads.size()); ++R)
		{
			if (Dry() >= 0 && R != Dry()) continue;
			const Trail& RoadRef = Roads[R];
			const bool bCached = !RoadRef.Spots.empty();
			size_t Idx = 0;
			for (float S = 30; S < RoadRef.Length-40; S += 27, ++Idx)
			{
				if (R > 0 && S < Shared) continue;
				const Point P = bCached && Idx < RoadRef.Spots.size() ? RoadRef.Spots[Idx] : RoadRef.At(S);
				if (DistSq(P,T.Pos) > ReachSq || Distance(P,T.Pos) > Reach || Hidden(T.Pos,P)) continue;
				bool bFree = true;
				for (const Thing& X : Things) if (X.Pace == 0 && DistSq(X.Pos,P) < FreeSq && Distance(X.Pos,P) < 25) { bFree = false; break; }
				if (bFree && Roll() * float(++Seen) < 1) { Way = R; Along = S; }
			}
		}
		return Seen > 0;
	}
	void Match::Lay(Structure& T, Item What, int Way, float Along, float Lasts, float Size, float Hit, float Pace, int Uses, int Rank)
	{
		Thing X;
		X.What = What; X.Way = Way; X.Along = std::clamp(Along, 0.f, Roads[Way].Length); X.Pos = Roads[Way].At(X.Along);
		X.Life = X.Total = Lasts; X.Size = Size; X.Hit = Hit; X.Pace = Pace; X.Uses = Uses; X.Rank = Rank; X.Owner = T.Id; X.Id = ++Ids;
		Things.push_back(X);
	}

	// Every hit goes through here, so weaknesses, armour and shields count for everything alike.
	void Match::Hurt(Structure* T, Unit& U, int What, float Power, bool Quiet)
	{
		if (U.Health <= 0 || U.Down > 0 || U.Rides > 0) return;
		const Visitor& V = Visitors[U.Type];
		if (V.Weak & What) Power *= 1.6f;
		if (V.Tough & What) Power *= .35f;
		if (More.bCursed) Power *= Shrugs(What);
		if (T && Won(Prize::Bosses) && (U.Boss() || U.Is(Large))) Power *= 1.25f;
		if (T && T->Under)
		{
			const bool bBig = U.Boss() || U.Is(Large), bHigh = U.Is(Flies);
			if (T->On(ForCrowds) && !bBig && !bHigh) Power *= 1 + Bonus[ForCrowds]*Tune.Squares;
			if (T->On(ForStrong) && bBig) Power *= 1 + Bonus[ForStrong]*Tune.Squares;
			if (T->On(ForFlyers) && bHigh) Power *= 1 + Bonus[ForFlyers]*Tune.Squares;
			if (T->On(ForSlow)) Chill(U,1.5f,Bonus[ForSlow]*Tune.Squares);
		}
		if (bAnyTalent && T && T->Star < 0) TalentHurt(T,U,What,Power);
		if ((What & Shock) && U.Wet > 0) Power *= 2;
		if (U.Weak > 0) Power *= 1 + U.WeakBy;
		if (U.Iced > 0 && U.Held > 0) Power *= 2;
		if (U.Soft > 0) Power *= 1.6f;
		if (U.Slow > 0 && Won(Prize::Ice)) Power *= 1.2f;
		if (!(What & (Spine | Heat)) && !Quiet && U.Armour > 0) Power = std::max(Power*.2f, Power - U.Armour);
		if (U.Type == Giant && T && U.Soft <= 0 && U.Plan != Smash)
		{
			// A shield in front: only towers he has already passed hit him properly.
			const Point Ahead = Roads[U.Way].At(U.Along+8) - Roads[U.Way].At(U.Along-8), Way = T->Pos - U.Pos;
			if (Ahead.X*Way.X + Ahead.Y*Way.Y > 0) Power *= .4f;
		}
		const float Meant = Power;
		if (U.Type == Gouda && U.Ring > 0) { if (!Quiet) --U.Ring; Power *= .12f; }
		if (U.Floats) Power *= Tune.Through;
		if (U.Titan) Power = Thick(U,What,Power);
		if (U.Type == Balloon) Power = std::min(Power, U.Max/(U.Low > 0 ? 3 : 6)); // two at a time once he is down
		const float Took = std::min(U.Health, Power);
		U.Health -= Power;
		if (Won(Prize::Straw) && !U.Boss() && !U.Floats && U.Health > 0 && U.Health < U.Max*.125f) U.Health = 0;
		if (!Quiet) U.Flash = .13f;
		if (T) T->Dealt += Took;
		if (U.Plan && U.Health > 0 && (U.Grit -= Meant*Grip) <= 0) Break(U);
		if (U.Health > 0) return;
		if (T)
		{
			++T->Kills;
			if (T->On(ForXp)) { T->Spare += float(V.Bounty)*Bonus[ForXp]*Tune.Squares; const int Whole = int(T->Spare); U.Purse += Whole; T->Spare -= float(Whole); }
			for (Arm* W : Arms(*T)) if (W->Type == Ramp) W->Rush = std::min(5.f, W->Rush+1);
		}
		if (Won(Prize::Domino) && !bTumbling)
		{
			// Only those who are beaten by somebody else start it, so one surfer never clears the whole road.
			bTumbling = true;
			EffectAt(Cue::Blast,U.Pos,U.Pos,Ramp,.3f,80);
			for (Unit* F : Near(U.Pos,80)) if (F != &U) Hurt(T,*F,Blow,std::min(U.Max*.15f,220.f));
			bTumbling = false;
		}
		if (U.Iced >= 2 && U.Held > 0)
		{
			U.Iced = 0;
			EffectAt(Cue::Blast,U.Pos,U.Pos,Ice,.35f,95);
			for (Unit* F : Near(U.Pos,95)) Hurt(T,*F,Cold,std::min(U.Max*.35f, 260.f));
		}
	}
	// Holding and pushing the same rider again and again works less and less.
	void Match::Hold(Unit& U, float Seconds, bool Strong)
	{
		if (U.Type == Roller || U.Linked || U.Is(Stays)) return;
		if (U.Boss()) Seconds *= .2f;
		else if (U.Is(Large) && !Strong) Seconds *= .4f;
		if (More.Rank(Curse::Coffee)) Seconds *= 1 - .28f*float(More.Rank(Curse::Coffee));
		Seconds /= 1 + U.Tired;
		U.Tired += Seconds * .55f;
		U.Held = std::max(U.Held, Seconds);
	}
	void Match::Push(Unit& U, float Far, bool Strong)
	{
		if (U.Linked || U.Is(Stays)) return;
		if (U.Type == Thermidor && U.Soft <= 0 && (U.Tilt += Far) > 130)
		{
			if (U.Plan) Break(U);
			U.Tilt = 0; U.Soft = 3; U.Held = 3;
			EffectAt(Cue::Horn,U.Pos,U.Pos,U.Type,.5f);
		}
		if (U.Boss()) Far *= .15f;
		else if (U.Is(Large) && !Strong) Far *= .35f;
		if (More.Rank(Curse::Coffee)) Far *= 1 - .28f*float(More.Rank(Curse::Coffee));
		if (U.Type == Roller) Far *= 1.8f;
		Far /= 1 + U.Tired;
		U.Tired += Far / 260;
		for (const Thing& X : Things) if (X.What == Item::Butter && X.Way == U.Way && std::fabs(X.Along-U.Along) < X.Size) { Far *= 2; break; }
		U.Along = std::max(0.f, U.Along - Far);
	}
	void Match::Chill(Unit& U, float Seconds, float By)
	{
		if (U.Boss()) By *= .4f;
		if (More.Rank(Curse::Coffee)) By *= 1 - .28f*float(More.Rank(Curse::Coffee));
		if (Won(Prize::Frost)) { Seconds *= 1.5f; By = std::min(.75f, By + .12f); }
		if (U.Slow <= 0 || By >= U.SlowBy) U.SlowBy = By;
		U.Slow = std::max(U.Slow, Seconds);
	}
	void Match::Weaken(Unit& U, float Seconds, float By)
	{
		if (U.Weak <= 0 || By >= U.WeakBy) U.WeakBy = By;
		U.Weak = std::max(U.Weak, Seconds);
	}
	void Match::Ignite(Structure& T, Unit& U, float Seconds, float Each)
	{
		if (U.Hot <= 0 || Each >= U.Burn) { U.Burn = Each; U.Burner = T.Id; }
		U.Hot = std::max(U.Hot, Seconds);
	}

	// What towers give their neighbours. Two of the same kind don't add up, different kinds do.
	void Match::Support()
	{
		for (auto& T : Towers) { T.Fast = Won(Prize::Overtime) ? 1.1f : 1; T.Cheap = Won(Prize::Sale) ? .9f : 1; T.bTip = false; T.Strong = (Owns(Gift::FlipFlop) ? 1.03f : 1) * (Won(Prize::Heavy) ? 1.12f : 1); T.Far = (Owns(Gift::Tire) ? 1.025f : 1) * (Won(Prize::Arms) ? 1.1f : 1); T.Sight = T.High = T.Steady = false; if (T.On(ForFar)) T.Far *= 1 + Bonus[ForFar]*Tune.Squares; T.Far *= View(T.Pos); if (Halved(T.Type) || (T.Merge >= 0 && Halved(T.Mate.Type))) T.Cheap *= .5f; }
		for (auto& T : Towers) if (T.Star < 0)
		{
			// What the workshop did for this kind, and for its partner after merging.
			const auto BoughtGain = [&](Gain G) { return Has(Tune.Shop,T.Type,G) || (T.Merge >= 0 && Has(Tune.Shop,T.Mate.Type,G)); };
			if (BoughtGain(Gain::Far)) T.Far *= 1.08f;
			if (BoughtGain(Gain::Strong)) T.Strong *= 1.08f;
			if (BoughtGain(Gain::Fast)) T.Fast *= 1.08f;
			const int Cheaper = std::max(Times(Tune.Shop,T.Type,Gain::Cheap), T.Merge >= 0 ? Times(Tune.Shop,T.Mate.Type,Gain::Cheap) : 0);
			for (int N = 0; N < Cheaper; ++N) T.Cheap *= .9f;
		}
		if (Won(Prize::Lonely) || Won(Prize::Neighbours)) for (auto& T : Towers) if (T.Star < 0)
		{
			const int N = Beside(T);
			if (!N && Won(Prize::Lonely)) T.Strong *= 1.35f;
			if (N && Won(Prize::Neighbours)) T.Strong *= 1 + .08f*float(std::min(4,N));
		}
		const size_t Count = Towers.size();
		thread_local std::vector<float> FastBuf, StrongBuf, FarBuf;
		thread_local std::vector<std::pair<int,size_t>> Best;
		FastBuf.assign(size_t(Kinds+1) * Count, 0.f);
		StrongBuf.assign(size_t(Kinds+1) * Count, 0.f);
		FarBuf.assign(size_t(Kinds+1) * Count, 0.f);
		for (size_t G = 0; G < Count; ++G)
		{
			Structure& Giver = Towers[G];
			if (Giver.Asleep > 0) continue;
			for (Arm* W : Arms(Giver))
			{
				const int A = W->A, B = W->B;
				if (W->Type != Volume && W->Type != Bank && W->Type != Fan && W->Type != Zap && W->Type != Light && W->Type != Guard && Giver.Star < 0) continue;
				const float R = Giver.Reach(*W) + (W->Type == Light ? -90.f : 0.f);
				const float R2 = R > 0.f ? R * R : -1.f;
				Best.clear();
				for (size_t I = 0; I < Count; ++I)
				{
					Structure& T = Towers[I];
					const bool bNear = DistSq(T.Pos,Giver.Pos) <= R2;
					const auto Give = [I, Count](std::vector<float>& To, int Kind, float V) { float& Slot = To[size_t(Kind)*Count + I]; Slot = std::max(Slot, V); };
					if (W->Type == Volume)
					{
						constexpr float Talk[Steps+1] = { .15f, .22f, .28f, .4f, .52f, .66f, .85f };
						if ((I != G || Giver.Merge >= 0) && (bNear || B >= 6)) { Give(StrongBuf,Volume,Giver.Loud > 0 ? 1.4f : Talk[A]); T.Steady = true; }
						if ((I != G || Giver.Merge >= 0) && B >= 1 && (bNear || B >= 5) && ((T.Type != Volume && T.Type != Bank) || T.Merge >= 0)) Best.push_back({ -T.Paid, I });
					}
					if (Giver.Star >= 0 && bNear && I != G)
					{
						if (Giver.Role == 1) Give(FastBuf,Kinds,.11f + .01f*float(Giver.Level));
						if (Giver.Role == 0) Give(StrongBuf,Kinds,.08f + .01f*float(Giver.Level));
						if (Giver.Role == 7) T.High = true;
						continue;
					}
					if ((I == G && Giver.Merge < 0) || !bNear) { if (I == G && W->Type == Guard && B >= 4) T.Steady = true; if (!(W->Type == Light && B >= 6)) continue; }
					if (W->Type == Fan) { if (B >= 1) Give(FastBuf,Fan,.1f); if (B >= 2) T.High = true; if (B >= 5) Give(FarBuf,Fan,.2f); }
					if (W->Type == Zap && B >= 4) Give(FastBuf,Zap,B >= 5 ? .25f : .2f);
					if (W->Type == Light) { if (B >= 1) Give(FarBuf,Light,B >= 6 ? .25f : .12f); if (B >= 2) T.Sight = true; }
					if (W->Type == Guard && B >= 4) T.Steady = true;
					if (W->Type == Bank && W->A >= 4) if (!T.bTip) { T.Cheap *= .85f; T.bTip = true; }
				}
				if (Best.empty()) continue;
				std::sort(Best.begin(), Best.end());
				const size_t Tapes = B >= 5 ? 5 : B >= 3 ? 3 : 1;
				for (size_t I = 0; I < std::min(Tapes, Best.size()); ++I)
				{
					float& F = FastBuf[size_t(Volume)*Count + Best[I].second]; F = std::max(F, B >= 6 ? .6f : B >= 4 ? .45f : B >= 2 ? .35f : .2f);
					if (B >= 4) { float& S = StrongBuf[size_t(Bank)*Count + Best[I].second]; S = std::max(S, B >= 6 ? .4f : .2f); }
				}
			}
		}
		for (size_t I = 0; I < Count; ++I) for (int K = 0; K <= Kinds; ++K)
		{
			const size_t At = size_t(K)*Count + I;
			Towers[I].Fast *= 1 + FastBuf[At]; Towers[I].Strong *= 1 + StrongBuf[At]; Towers[I].Far *= 1 + FarBuf[At];
		}
		if (Legends) SupportLegends();
		if (bAnyTalent) TalentSupport();
		if (More.bCursed) Jam();
	}

	void Match::Work(Structure& T, float Dt)
	{
		const float Rest = (Owns(Gift::Hourglass) ? Dt*1.12f : Dt) / (1 + .5f*float(More.Rank(Curse::Strike)));
		T.Special -= Dt; T.Ready = std::max(0.f, T.Ready-Rest); T.Again = std::max(0.f, T.Again-Rest); T.Hurry -= Dt; T.Loud -= Dt; T.Stored = std::min(60.f, T.Stored+Dt);
		if ((T.Asleep -= Owns(Gift::Stopwatch) ? Dt*1.5f : Dt) > 0) return;
		T.bPacked = false;
		const int Car = Won(Prize::Pit) && T.Star < 0 ? Hired() : -1;
		const float Pace = Car >= 0 && Distance(Towers[size_t(Car)].Pos,T.Pos) <= PitReach ? Dt*1.3f : Dt;
		const bool bBeat = int(Time*2) != int((Time-Dt)*2);
		for (Arm* W : Arms(T))
		{
			W->Rush = std::max(0.f, W->Rush - Dt*.6f);
			if (bBeat && W->Type == Ice && W->A >= 2)
				for (Unit* U : Near(T.Pos,T.Reach(*W)))
				{
					Chill(*U,.7f,W->A >= 5 ? .45f : .2f);
					if (W->A >= 5) Hurt(&T,*U,Cold,3.5f*Might(T,*W),true);
				}
			if (bBeat && W->Type == Light && W->A >= 6)
				for (Unit* U : Near(T.Pos,T.Reach(*W))) Ignite(T,*U,1.2f,9*Might(T,*W));
			if ((W->Wait -= Pace) > 0) continue;
			if (Fire(T,*W)) { W->Wait = Pause(T,*W); T.Kick = .17f; }
			else W->Wait = .06f;
		}
		if (T.Merge >= 0 && T.Special <= 0) Perform(T);
		if (T.bLegend && T.Special <= 0) PerformLegend(T);
	}

	bool Match::Fire(Structure& T, Arm& W)
	{
		const int A = W.A, B = W.B;
		const Kit& K = Kits[W.Type];
		const float P = K.Hit * Might(T,W), Reach = T.Reach(W);
		if (T.Star >= 0) return Shine(T);
		if (W.Type == Volume || (W.Type == Bank && B == 0)) return false;
		const auto Shoot = [&](Point To, float Seconds = .23f) { EffectAt(Cue::Shot,T.Pos,To,W.Type,Seconds); };
		const auto Blast = [&](Point At, float R) { EffectAt(Cue::Blast,At,At,W.Type,.3f,R); };
		const auto Group = [&](Point C, float R)
		{
			UnitList G;
			const float R2 = R * R;
			for (Unit& U : Pack) if (Can(T,W,U) && DistSq(C,U.Pos) <= R2) G.push_back(&U);
			return G;
		};
		const auto Drain = [&](Unit& U)
		{
			if (U.Boss() || U.Health <= 0 || U.Health > U.Max * (B >= 4 ? .3f : .2f)) return;
			Hurt(&T,U,Water,std::max(1.e6f, U.Health * 16.f),true);
			U.Health = std::min(U.Health, 0.f);
			if (B >= 5) { Blast(U.Pos,95); for (Unit* F : Group(U.Pos,95)) Hurt(&T,*F,Water,P*1.6f); }
		};

		if (W.Type == Urchin)
		{
			int Mine = 0;
			for (const Thing& X : Things) Mine += X.Owner == T.Id && X.What != Item::Tornado;
			const bool bSister = B >= 3;
			const int Most = bSister ? 2 : 5 + (A >= 1 ? 3 : 0) + (A >= 3 ? 4 : 0) + (A >= 5 ? 6 : 0);
			bool bDid = false;
			for (int I = 0; I < (A >= 3 && !bSister ? 3 : 1) && Mine < Most; ++I, ++Mine)
			{
				int Way = 0; float Along = 0;
				if (A >= 5 && Mine % 3 == 0)
				{
					Way = Dry() >= 0 ? Dry() : int(Roll()*float(Roads.size())) % int(Roads.size());
					Along = Roads[Way].Length - 60 - Roll()*220;
				}
				else if (!Spot(T,Reach,Way,Along)) break;
				Shoot(Roads[Way].At(Along),.35f);
				if (bSister) Lay(T,Item::Sister,Way,Along,1.e6f,44,P*4.6f,0,14,W.Top()*16+B);
				else Lay(T,Item::Urchin,Way,Along,1.e6f,24,P*(B >= 1 ? 1.7f : 1.f),0,A >= 3 ? 4 : 3,(A >= 3 ? 48 : 0) + B);
				bDid = true;
			}
			if (A >= 4)
				for (Unit* U : Pick(T,W,Reach*1.15f,3)) { Shoot(U->Pos); Hurt(&T,*U,Spine,P*1.5f); bDid = true; }
			return bDid;
		}

		auto Aimed = Pick(T,W,Reach,W.Type == Guard ? 24 : W.Type == Cannon && A >= 3 ? 40 : 8);
		if (Aimed.empty()) return false;
		Unit& First = *Aimed.front();
		++W.Shots;
		switch (W.Type)
		{
		case Cannon:
		{
			if (B >= 3)
			{
				// One straight jet through everybody. At six it stays on and grows hotter.
				W.Ramp = W.Focus == First.Id ? std::min(4.f, W.Ramp + (B >= 6 ? .06f : 0.f)) : 0.f;
				W.Focus = First.Id;
				const float Hit = P * (B >= 6 ? (First.Boss() ? 3.f : 1.8f)*(1+W.Ramp) : B >= 5 ? 8.f : 3.2f);
				const Point D = First.Pos - T.Pos; const float L = std::max(1.f, Distance(First.Pos,T.Pos));
				const Point To = T.Pos + D*(std::min(Reach, L+170)/L);
				Shoot(To, B >= 6 ? .22f : .25f);
				for (Unit* U : Group(T.Pos,Reach+20))
				{
					const Point E = U->Pos - T.Pos;
					const float S = (E.X*D.X + E.Y*D.Y)/L, Off = std::fabs(E.X*D.Y - E.Y*D.X)/L;
					if (S < 0 || S > L+170 || Off > (A >= 1 ? 39 : 27)) continue;
					U->Wet = 3.5f; U->Shown = 1.e6f;
					Hurt(&T,*U,B >= 4 ? Water|Heat : Water,U == &First ? Hit : Hit*.6f);
					if (A >= 2) Push(*U,B >= 6 ? 4.f : 15.f);
					if (B >= 4) Ignite(T,*U,3,P*.9f);
				}
				break;
			}
			Unit* Marks[2] = { &First, nullptr };
			int MarkN = 1;
			if (A >= 3) for (Unit* U : Aimed) if (Distance(U->Pos,First.Pos) > 120) { Marks[MarkN++] = U; break; }
			for (int MI = 0; MI < MarkN; ++MI)
			{
				Unit* M = Marks[MI];
				const Point C = M->Pos;
				const float R = 58.f + (A >= 1 ? 26.f : 0.f);
				Shoot(C); Blast(C,R);
				for (Unit* U : Group(C,R))
				{
					U->Wet = 3.5f; U->Shown = 1.e6f;
					Hurt(&T,*U,Water,P*(B >= 2 ? 1.7f : 1.f)*(U == M ? 1.25f : 1.f));
					if (A >= 2) Push(*U,15);
				}
				if (A >= 4) Lay(T,Item::Wave,M->Way,M->Along+40,A >= 5 ? 1.15f : .75f,A >= 5 ? 74.f : 50.f,P*(A >= 5 ? .5f : .38f),400,1000,A);
			}
			break;
		}
		case Ice:
			if (B >= 3)
			{
				Shoot(First.Pos,.32f);
				First.Iced = std::max(First.Iced, B >= 5 ? 2 : B >= 4 ? 1 : 0);
				if (First.Boss() || First.Is(Large) || First.Linked || First.Type == Roller) { Chill(First,1,A >= 1 ? .7f : .6f); Hold(First,.3f); }
				else First.Held = std::max(First.Held,.36f);
				Hurt(&T,First,Cold,P*(B >= 5 ? 2.f : 1.35f));
				for (Unit* U : Group(First.Pos,62)) if (U != &First) { Chill(*U,1.5f,A >= 1 ? .5f : .35f); Hurt(&T,*U,Cold,P*.35f); }
				break;
			}
			Shoot(First.Pos); Blast(First.Pos,A >= 3 ? 88.f : 62.f);
			for (Unit* U : Group(First.Pos,A >= 3 ? 88.f : 62.f))
			{
				Chill(*U,2.2f,A >= 1 ? .5f : .35f);
				Hurt(&T,*U,A >= 3 ? Cold|Blow : Cold,P*(A >= 3 ? 2.3f : 1.f));
			}
			Hold(First,B >= 2 ? 1.1f : .5f);
			if (A >= 4 && W.Shots%4 == 0)
			{
				int Way = 0; float Along = 0;
				if (Spot(T,Reach,Way,Along)) Lay(T,Item::Snowman,Way,Along,9,44,P*2,0,A >= 5 ? 6 : 4,A);
			}
			break;
		case Fan:
		{
			Shoot(First.Pos,.3f);
			for (Unit* U : Group(First.Pos,74))
			{
				if (U->Is(Flies)) { U->Low = B >= 3 ? 4.5f : 2.5f; if (U->Type == Captain && U->Soft <= 0) U->Soft = 1.5f; }
				U->Shown = 1.e6f;
				Hurt(&T,*U,Wind,P*(B >= 4 ? 2.6f : B >= 3 ? 1.8f : 1.f));
				Push(*U,(A >= 2 ? 44.f : 27.f) + (B >= 4 ? 25.f : 0.f), B >= 4);
				if (A >= 3 && !U->Is(Large) && !U->Boss()) { Hold(*U,.45f); Hurt(&T,*U,Blow,P*1.5f); }
			}
			if (A >= 4 && W.Shots%(A >= 5 ? 3 : 4) == 0)
				for (int I = 0; I < (A >= 5 ? 2 : 1); ++I) Lay(T,Item::Tornado,First.Way,First.Along+90+I*110,2.6f,60,P*(A >= 5 ? 1.7f : 2.f),190,1000,A);
			break;
		}
		case Zap:
		{
			if (B >= 3)
			{
				Shoot(First.Pos,.28f);
				Hold(First,.35f);
				const float Hit = P*(B >= 5 ? 12.f : 7.f)*(A >= 1 ? 1.2f : 1.f)*(B >= 5 && First.Boss() ? 1.5f : 1.f);
				Hurt(&T,First,Shock,Hit);
				if (A >= 2)
				{
					Unit* Jump = nullptr; float Best = 135;
					for (Unit* U : Group(First.Pos,135)) if (U != &First && Distance(First.Pos,U->Pos) < Best) { Best = Distance(First.Pos,U->Pos); Jump = U; }
					if (Jump) { EffectAt(Cue::Shot,First.Pos,Jump->Pos,Zap,.18f); Hurt(&T,*Jump,Shock,Hit*.3f); Hold(*Jump,.35f); }
				}
			}
			else
			{
				Unit* Hit[6]; int HitN = 0;
				Unit* Now = &First; Point From = T.Pos; float Power = P;
				for (int I = 0; Now && I < (A >= 2 ? 6 : 3); ++I)
				{
					EffectAt(Cue::Shot,From,Now->Pos,Zap,.18f);
					Hit[HitN++] = Now; From = Now->Pos;
					const bool bWet = Now->Wet > 0;
					Hurt(&T,*Now,Shock,Power*(A >= 1 ? 1.3f : 1.f));
					if (B >= 2) Hold(*Now,.3f);
					if (A >= 3 && bWet) for (Unit* U : Group(From,66)) if (U != Now) Hurt(&T,*U,Shock,P*.45f);
					Power *= .88f; Now = nullptr; float Best = 135;
					for (Unit* U : Group(From,135)) if (Distance(From,U->Pos) < Best && std::find(Hit,Hit+HitN,U) == Hit+HitN) { Best = Distance(From,U->Pos); Now = U; }
				}
			}
			if (A >= 4)
			{
				int Mine = 0;
				for (const Thing& X : Things) Mine += X.Owner == T.Id && X.What == Item::Cloud;
				int Way = 0; float Along = 0;
				if (Mine < (A >= 5 ? 3 : 1) && Spot(T,Reach,Way,Along)) Lay(T,Item::Cloud,Way,Along,8,105,P*1.1f,0,1000,A);
			}
			break;
		}
		case Decoy:
		{
			const int Most = (A >= 2 ? 6 : 3) + (A >= 4 ? 3 : 0);
			const Point C = First.Pos;
			Shoot(C,.35f);
			if (B >= 3)
			{
				const float R = B >= 4 ? 118.f : 90.f;
				Blast(C,R);
				for (Unit* U : Group(C,R)) { Hurt(&T,*U,Blow,P*(B >= 4 ? 8.f : 5.5f)); if (B >= 5) Ignite(T,*U,3,P*1.3f); }
			}
			int N = 0;
			for (Unit* U : Group(C,105))
			{
				if (++N > Most) break;
				Hold(*U,A >= 2 ? 1.35f : .95f,A >= 4);
				Hurt(&T,*U,Blow,P*((A >= 3 ? 6.f : 1.f) + (B >= 1 ? 1.6f : 0.f)));
				if (A >= 5 && !U->Purse) U->Purse = 2;
			}
			break;
		}
		case Whirlpool:
		{
			Point Pools[3]; int PoolN = 0;
			for (Unit* M : Aimed)
			{
				bool bFar = true;
				for (int Was = 0; Was < PoolN; ++Was) if (Distance(Pools[Was],M->Pos) < 95) bFar = false;
				if (!bFar) continue;
				const Point C = M->Pos; const int Way = M->Way; const float At = M->Along;
				Pools[PoolN++] = C;
				const float R = A >= 1 ? 105.f : 80.f;
				EffectAt(Cue::Blast,C,C,Whirlpool,.8f,R);
				auto In = Group(C,R);
				if (In.size() > 12) In.resize(12);
				for (Unit* U : In)
				{
					if (U->Way == Way && !U->Boss() && (!U->Is(Large) || A >= 5) && !U->Linked) U->Along += (At-U->Along) * .75f/(1+U->Tired*.5f);
					U->Wet = B >= 2 ? 9.f : 4.f; U->Shown = 1.e6f;
					if (A >= 5) U->Armour = 0;
					Hold(*U,A >= 2 ? 1.25f : .8f,A >= 5);
					if (A >= 1) Weaken(*U,3,.18f);
					Hurt(&T,*U,Water,P*(B >= 1 ? 1.5f : 1.f) + (A >= 4 ? P*.3f*std::min(8.f,float(In.size()-1)) : 0.f));
					if (B >= 3) Drain(*U);
				}
				if (PoolN >= (A >= 3 ? 3 : 1)) break;
			}
			if (B >= 4)
			{
				Unit* Top = nullptr;
				for (Unit* U : Group(T.Pos,Reach)) if (!Top || U->Health > Top->Health) Top = U;
				if (Top) { Shoot(Top->Pos,.4f); Hurt(&T,*Top,Water,P*7); Drain(*Top); }
			}
			break;
		}
		case Ramp:
		{
			const int Shots = A >= 5 ? 3 : B >= 4 ? 2 : 1;
			for (int I = 0; I < Shots && I < int(Aimed.size()); ++I)
			{
				Unit& U = *Aimed[I];
				const Point C = U.Pos; const float At = U.Along; const int Way = U.Way;
				Shoot(C);
				if (A >= 3) { Ignite(T,U,2.5f,P*.2f); Blast(C,68); for (Unit* F : Group(C,68)) if (F != &U) { Hurt(&T,*F,Blow|Heat,P*.75f); Ignite(T,*F,2.5f,P*.2f); } }
				Hurt(&T,U,A >= 3 ? Blow|Heat : Blow,P*(B >= 2 ? 1.6f : 1.f)*(B >= 5 && U.Is(Large) ? 2.f : 1.f));
				Push(U,(B >= 3 ? 170.f : 40.f) + (A >= 1 ? 22.f : 0.f),B >= 5);
				if (B >= 3) for (Unit& F : Pack) if (&F != &U && F.Way == Way && F.Along < At+20 && F.Along > At-190 && Can(T,W,F)) Hurt(&T,F,Blow,P*(B >= 5 ? 1.5f : .95f));
			}
			if (A >= 4 && W.Shots%5 == 0) { Blast(T.Pos,Reach); for (Unit* U : Group(T.Pos,Reach)) Hold(*U,.9f,true); }
			break;
		}
		case Light:
		{
			const int Beams = A >= 5 ? 4 : A >= 2 ? 2 : 1;
			W.Ramp = A >= 3 && W.Focus == First.Id ? std::min(1.8f,W.Ramp+.14f) : 0;
			W.Focus = First.Id;
			for (int I = 0; I < Beams && I < int(Aimed.size()); ++I)
			{
				Unit& U = *Aimed[I];
				Shoot(U.Pos,.3f);
				const auto Lit = [&](Unit& F, float Share)
				{
					F.Shown = std::max(F.Shown,4.f);
					Hurt(&T,F,Heat,P*Share*(I ? 1.f : 1+W.Ramp));
					Ignite(T,F,3,P*Share*(A >= 1 ? .42f : .28f));
					if (B >= 3) Weaken(F,3,.25f);
				};
				const Point C = U.Pos;
				Lit(U,A >= 3 ? .85f : 1.f);
				if (B >= 4 || A >= 4) for (Unit* F : Group(C,B >= 4 ? 85.f : 60.f)) if (F != &U) Lit(*F,B >= 4 ? .8f : .45f);
			}
			break;
		}
		case Guard:
		{
			const int Most = A >= 5 ? 6 : A >= 1 ? 3 : 2;
			int N = 0;
			for (int Round = 0; Round < 2 && N < Most; ++Round)
				for (Unit* U : Aimed)
				{
					if (N >= Most) break;
					if ((Round == 0) != (U->Held <= 0) || U->Health <= 0) continue;
					++N;
					Shoot(U->Pos,.3f);
					Hold(*U,A >= 2 ? 1.5f : 1.05f,A >= 3);
					Hurt(&T,*U,Blow,P*(A >= 3 ? 1.6f : 1.f)*(B >= 3 ? 1.5f : 1.f));
					if (A >= 4 || B >= 3)
					{
						const Point C = U->Pos;
						Blast(C,B >= 3 ? 72.f : 58.f);
						for (Unit* F : Group(C,B >= 3 ? 72.f : 58.f)) if (F != U) { Hurt(&T,*F,Blow,P*(B >= 3 ? 1.1f : .9f)); if (B >= 3) Hold(*F,.7f); }
					}
				}
			break;
		}
		case Crab:
		{
			Unit* Marks[4]; int MarkN = 0;
			if (B >= 6)
			{
				Unit* Best = &First; size_t Most = 0;
				for (Unit* U : Group(T.Pos,Reach)) if (const size_t N = CountNear(Pack,U->Pos,85); N > Most) { Most = N; Best = U; }
				Marks[MarkN++] = Best;
			}
			else Marks[MarkN++] = &First;
			for (Unit* U : Aimed) if (MarkN < (B >= 5 ? 4 : 1) && U != Marks[0]) Marks[MarkN++] = U;
			for (int I = 0; I < MarkN; ++I)
			{
				Unit& U = *Marks[I];
				const Point C = U.Pos; const float At = U.Along; const int Way = U.Way;
				const float Hit = P*(I ? .5f : 1.f)*(A >= 1 ? 1.35f : 1.f)*(B >= 4 ? 1.5f : 1.f);
				Shoot(C,.3f);
				Hurt(&T,U,Blow,Hit*(A >= 5 && (U.Is(Large) || U.Boss()) ? 1.9f : 1.f));
				if (A >= 2) Ignite(T,U,3,P*.2f);
				const float R = B >= 6 ? 90.f : A >= 3 ? 80.f : 0.f;
				if (R > 0) { Blast(C,R); for (Unit* F : Group(C,R)) if (F != &U) { Hurt(&T,*F,Blow,Hit*.7f); if (A >= 3) Ignite(T,*F,3,P*.2f); } }
				if (B >= 3 && I == 0) for (Unit& F : Pack) if (&F != &U && F.Way == Way && std::fabs(F.Along-At) < 150 && Can(T,W,F)) Hurt(&T,F,Blow,Hit*.45f);
			}
			if (A >= 4) for (int I = 0; I < (A >= 5 ? 4 : 2); ++I)
			{
				Unit& U = *Aimed[size_t(Roll()*float(Aimed.size())) % Aimed.size()];
				Shoot(U.Pos,.35f); Hurt(&T,U,Blow,P*.7f);
			}
			break;
		}
		case Shirt:
		{
			int N = 0;
			for (Unit* U : Aimed)
			{
				if (N >= (A >= 3 ? 3 : A >= 1 ? 2 : 1)) break;
				if (U->Boss() || U->Is(Stays) || (U->Is(Large) && B < 4)) { continue; }
				const bool bCaptain = B >= 3 && N == 0;
				++N;
				Shoot(U->Pos,.35f);
				U->Side = U->SideFull = (3.4f + (A >= 2 ? 1.4f : 0.f) + (B >= 2 ? 1.4f : 0.f) + (bCaptain ? 1.5f : 0.f)) / float(1+U->Worn);
				U->SideHit = P * (bCaptain ? 6.f : B >= 1 ? 1.6f : 1.f) * (B >= 4 && U->Is(Large) ? 1.6f : 1.f);
				U->Team = (A >= 4 ? 1 : 0) | (A >= 5 ? 2 : 0) | (B >= 5 ? 4 : 0);
				U->Burner = T.Id; U->Beat = 0; U->Held = 0;
			}
			if (!N) { Shoot(First.Pos); Hurt(&T,First,Blow,P*2.5f); }
			break;
		}
		case Signpost:
		{
			int N = 0;
			for (Unit* U : Aimed)
			{
				if (N++ >= (A >= 5 ? 8 : A >= 4 ? 5 : A >= 1 ? 2 : 1)) break;
				Shoot(U->Pos,.4f);
				Hurt(&T,*U,Blow,P*(B >= 1 ? 4.5f : A >= 3 ? 3.5f : 1.5f));
				Push(*U,A >= 2 ? 310.f : 200.f,A >= 5);
				if (A >= 3) Hold(*U,1.5f,A >= 5);
				if (A >= 4) Weaken(*U,5,.6f);
				if (B >= 2) Chill(*U,3,.4f);
			}
			if (B >= 3)
			{
				const Point C = First.Pos; const float At = First.Along; const int Way = First.Way;
				if (B >= 4) for (Unit* U : Group(C,130)) if (U->Way == Way)
				{
					if (!U->Is(Large) && !U->Boss()) U->Along += (At-U->Along)*.8f;
					Hold(*U,.8f);
				}
				Lay(T,Item::Bus,Way,At+150,1.6f,B >= 5 ? 88.f : 66.f,P*(B >= 5 ? 5.2f : 3.2f),330,1000,B);
			}
			break;
		}
		case Bank:
		{
			Shoot(First.Pos,.35f);
			if (B >= 5) for (Unit* U : Group(T.Pos,Reach)) { U->Armour = 0; Weaken(*U,3,.15f); }
			Hurt(&T,First,Blow,(B >= 3 ? 165.f : 28.f)*Might(T,W));
			break;
		}
		default: break;
		}
		return true;
	}

	void Match::Move(Thing& X, float Dt)
	{
		X.Life -= Dt;
		if (X.Pace > 0) { X.Along -= X.Pace*Dt; if (X.Along <= 0) { X.Life = 0; return; } X.Pos = Roads[X.Way].At(X.Along); }
		if (X.What == Item::Butter) return; // Live knows who slips on it
		if (X.What == Item::Swell)
		{
			// The king's wave rolls ahead of him and breaks over whatever stands beside the road.
			X.Along += 230*Dt;
			if (X.Along >= Roads[X.Way].Length-40) { X.Life = 0; return; }
			X.Pos = Roads[X.Way].At(X.Along);
			if ((X.Beat -= Dt) <= 0) { X.Beat = .45f; Daze(X.Pos,King,X.Size,2.6f,1); }
			return;
		}
		Structure* T = Owner(X.Owner);
		if (!T) { X.Life = 0; return; }
		if (X.What == Item::Cloud)
		{
			if ((X.Beat -= Dt) > 0) return;
			X.Beat = .75f;
			int N = 0;
			for (Unit* U : Near(X.Pos,X.Size)) { if (++N > 4) break; Hurt(T,*U,Shock,X.Hit); EffectAt(Cue::Shot,X.Pos,U->Pos,Zap,.15f); }
			return;
		}
		const bool bSpiny = X.What == Item::Urchin || X.What == Item::Sister;
		const float Wide = X.Pace > 0 ? 9.f + X.Pace*Dt : 13.f;
		for (Unit& U : Pack)
		{
			if (X.Uses <= 0) break;
			if (U.Way != X.Way || U.Struck == X.Id || std::fabs(U.Along-X.Along) > Wide || U.Health <= 0 || U.Down > 0 || U.Side > 0 || !U.Ashore || U.Rides > 0 || std::abs(U.Stray.X)+std::abs(U.Stray.Y) > 30) continue;
			if (U.Under > 0 && !bSpiny) continue;
			if (U.Aloft() && X.What != Item::Tornado && X.What != Item::Wave) continue;
			U.Struck = X.Id; --X.Uses;
			switch (X.What)
			{
			case Item::Urchin: case Item::Sister:
			{
				const int B = X.Rank%16;
				if (B >= 5) { U.Armour = 0; }
				Hurt(T,U,Spine,X.Hit*(B >= 5 && (U.Is(Large) || U.Boss()) ? 2.f : 1.f));
				if (B >= 2) Chill(U,3,.4f);
				if (B >= 4) X.Hit *= 1.07f;
				if (X.What == Item::Urchin && X.Rank >= 48) for (Unit* F : Near(X.Pos,52)) if (F != &U) { Hurt(T,*F,Spine,X.Hit*.5f); break; }
				break;
			}
			case Item::Snowman: Hold(U,1.5f,X.Rank >= 5); Hurt(T,U,Cold,X.Hit); break;
			case Item::Fridge: Hold(U,Recipes[5].Hold,true); Chill(U,3,.4f); Hurt(T,U,Cold,X.Hit); break;
			case Item::Tornado: if (U.Is(Flies)) U.Low = 3; U.Shown = 1.e6f; Hurt(T,U,Wind,X.Hit); Push(U,75,X.Rank >= 5); break;
			case Item::Wave: U.Wet = 4; U.Shown = 1.e6f; Hurt(T,U,Water,X.Hit); Push(U,X.Rank >= 5 ? 55.f : 26.f,X.Rank >= 5); break;
			case Item::Bus: Hurt(T,U,Blow,X.Hit*(X.Rank >= 5 && U.Is(Large) ? 1.6f : 1.f)); Push(U,30); break;
			default: break;
			}
		}
	}

	void Match::StepThings(float Dt)
	{
		if (Things.empty()) return;
		struct ActiveUnit { float Along; Unit* Ptr; };
		const size_t RoadCount = Roads.size();
		thread_local std::vector<std::vector<ActiveUnit>> ByWay;
		thread_local std::vector<float> WayMin, WayMax;
		if (ByWay.size() < RoadCount) ByWay.resize(RoadCount);
		WayMin.assign(RoadCount, 1.e9f);
		WayMax.assign(RoadCount, -1.e9f);
		for (size_t W = 0; W < RoadCount; ++W) ByWay[W].clear();
		for (Unit& U : Pack)
		{
			if (U.Health <= 0 || U.Down > 0 || U.Side > 0 || !U.Ashore || U.Rides > 0 || std::abs(U.Stray.X)+std::abs(U.Stray.Y) > 30) continue;
			const size_t W = size_t(U.Way);
			ByWay[W].push_back({ U.Along, &U });
			if (U.Along < WayMin[W]) WayMin[W] = U.Along;
			if (U.Along > WayMax[W]) WayMax[W] = U.Along;
		}
		unsigned LastOwnerId = 0;
		Structure* LastOwner = nullptr;
		const auto FindOwner = [&](unsigned Id) -> Structure*
		{
			if (Id == LastOwnerId && Id != 0) return LastOwner;
			LastOwnerId = Id;
			LastOwner = Owner(Id);
			return LastOwner;
		};
		for (Thing& X : Things)
		{
			X.Life -= Dt;
			if (X.Pace > 0) { X.Along -= X.Pace*Dt; if (X.Along <= 0) { X.Life = 0; continue; } X.Pos = Roads[X.Way].At(X.Along); }
			if (X.What == Item::Butter) continue;
			if (X.What == Item::Swell)
			{
				X.Along += 230*Dt;
				if (X.Along >= Roads[X.Way].Length-40) { X.Life = 0; continue; }
				X.Pos = Roads[X.Way].At(X.Along);
				if ((X.Beat -= Dt) <= 0) { X.Beat = .45f; Daze(X.Pos,King,X.Size,2.6f,1); }
				continue;
			}
			Structure* T = FindOwner(X.Owner);
			if (!T) { X.Life = 0; continue; }
			if (X.What == Item::Cloud)
			{
				if ((X.Beat -= Dt) > 0) continue;
				X.Beat = .75f;
				int N = 0;
				for (Unit* U : Near(X.Pos,X.Size)) { if (++N > 4) break; Hurt(T,*U,Shock,X.Hit); EffectAt(Cue::Shot,X.Pos,U->Pos,Zap,.15f); }
				continue;
			}
			if (X.Uses <= 0) continue;
			const size_t W = size_t(X.Way);
			auto& List = ByWay[W];
			if (List.empty()) continue;
			const float Wide = X.Pace > 0 ? 9.f + X.Pace*Dt : 13.f;
			if (X.Along + Wide < WayMin[W] || X.Along - Wide > WayMax[W]) continue;
			const bool bSpiny = X.What == Item::Urchin || X.What == Item::Sister;
			for (ActiveUnit& AU : List)
			{
				if (X.Uses <= 0) break;
				if (std::fabs(AU.Along - X.Along) > Wide) continue;
				Unit& U = *AU.Ptr;
				if (U.Struck == X.Id || U.Health <= 0 || U.Down > 0 || U.Side > 0 || !U.Ashore || U.Rides > 0) continue;
				if (U.Under > 0 && !bSpiny) continue;
				if (U.Aloft() && X.What != Item::Tornado && X.What != Item::Wave) continue;
				U.Struck = X.Id; --X.Uses;
				switch (X.What)
				{
				case Item::Urchin: case Item::Sister:
				{
					const int B = X.Rank%16;
					if (B >= 5) { U.Armour = 0; }
					Hurt(T,U,Spine,X.Hit*(B >= 5 && (U.Is(Large) || U.Boss()) ? 2.f : 1.f));
					if (B >= 2) Chill(U,3,.4f);
					if (B >= 4) X.Hit *= 1.07f;
					if (X.What == Item::Urchin && X.Rank >= 48) for (Unit* F : Near(X.Pos,52)) if (F != &U) { Hurt(T,*F,Spine,X.Hit*.5f); break; }
					break;
				}
				case Item::Snowman: Hold(U,1.5f,X.Rank >= 5); Hurt(T,U,Cold,X.Hit); break;
				case Item::Fridge: Hold(U,Recipes[5].Hold,true); Chill(U,3,.4f); Hurt(T,U,Cold,X.Hit); break;
				case Item::Tornado: if (U.Is(Flies)) U.Low = 3; U.Shown = 1.e6f; Hurt(T,U,Wind,X.Hit); Push(U,75,X.Rank >= 5); AU.Along = U.Along; if (U.Along < WayMin[W]) WayMin[W] = U.Along; if (U.Along > WayMax[W]) WayMax[W] = U.Along; break;
				case Item::Wave: U.Wet = 4; U.Shown = 1.e6f; Hurt(T,U,Water,X.Hit); Push(U,X.Rank >= 5 ? 55.f : 26.f,X.Rank >= 5); AU.Along = U.Along; if (U.Along < WayMin[W]) WayMin[W] = U.Along; if (U.Along > WayMax[W]) WayMax[W] = U.Along; break;
				case Item::Bus: Hurt(T,U,Blow,X.Hit*(X.Rank >= 5 && U.Is(Large) ? 1.6f : 1.f)); Push(U,30); AU.Along = U.Along; if (U.Along < WayMin[W]) WayMin[W] = U.Along; if (U.Along > WayMax[W]) WayMax[W] = U.Along; break;
				default: break;
				}
			}
		}
	}

	// A merge plays both towers and has one trick that neither had.
	void Match::Perform(Structure& T)
	{
		const Recipe& R = Recipes[T.Merge];
		const float M = std::max(Might(T,T), Might(T,T.Mate)), Hit = R.Hit*M;
		Point C = T.Pos;
		UnitList In;
		if (R.Radius <= 0 || R.Radius >= Anywhere) In = Near(T.Pos,R.Radius > 0 ? Anywhere : T.Reach());
		else
		{
			size_t Most = 0;
			for (Unit* U : Near(T.Pos,T.Reach())) if (const size_t N = CountNear(Pack,U->Pos,R.Radius); N > Most) { Most = N; C = U->Pos; }
			if (Most > 0) In = Near(C,R.Radius);
		}
		if (R.A == Cannon && R.B == Zap) In.erase(std::remove_if(In.begin(),In.end(),[](Unit* U){ return U->Wet <= 0; }),In.end());
		if (T.Merge == 5 || T.Merge == 11) In.erase(std::remove_if(In.begin(),In.end(),[](Unit* U){ return U->Aloft(); }),In.end());
		if (In.empty()) { T.Special = .3f; return; }
		T.Special = R.Every;
		EffectAt(Cue::Merge,T.Pos,C,T.Merge,.55f,R.Radius > 0 && R.Radius < Anywhere ? R.Radius : T.Reach());
		int Which = 0, Fines = 0;
		const int Way = In.front()->Way; float Middle = 0; int Same = 0;
		for (Unit* U : In) if (U->Way == Way) { Middle += U->Along; ++Same; }
		Middle /= float(std::max(1,Same));
		const auto Gather = [&](Unit& U) { if (U.Way == Way && !U.Is(Large) && !U.Boss() && !U.Linked) U.Along += (Middle-U.Along)*.75f/(1+U.Tired*.5f); };
		if (R.A == Ice && R.B == Zap)
			for (int I = 0; I < 3; ++I) Lay(T,Item::Fridge,In[size_t(I)%In.size()]->Way,In[size_t(I)%In.size()]->Along+70+I*60,3.2f,46,Hit,120,1000,5);
		const float WasGrip = Grip; Grip = 2.5f;
		for (Unit* U : In)
		{
			++Which;
			switch (T.Merge)
			{
			case 0: Chill(*U,5,R.Slow); U->Wet = 5; Hold(*U,R.Hold,true); Hurt(&T,*U,Water|Cold,Hit); break;
			case 1: U->Armour = 0; U->Wet = 5; U->Shown = 1.e6f; Push(*U,R.Push,true); Hurt(&T,*U,Water|Wind,Hit); break;
			case 2: EffectAt(Cue::Shot,T.Pos,U->Pos,Zap,.2f); Hold(*U,R.Hold); Hurt(&T,*U,Shock,Hit); break;
			case 3: Gather(*U); U->Wet = 8; Hold(*U,R.Hold,true); Hurt(&T,*U,Water|Blow,Hit); break;
			case 4: U->Shown = 1.e6f; Hold(*U,R.Hold,true); Hurt(&T,*U,Cold|Wind,Hit*(U->Is(Flies) ? 1.6f : 1.f)); break;
			case 5: break;
			case 6: Hold(*U,R.Hold,true); Weaken(*U,5,.4f); Hurt(&T,*U,Cold,Hit); break;
			case 7: if (U->Is(Flies)) U->Low = 5; U->Shown = 1.e6f; Gather(*U); Hold(*U,R.Hold); Hurt(&T,*U,Shock|Wind,Hit*(1+.06f*std::min(12.f,float(In.size())))); break;
			case 8: U->Shown = 1.e6f; Hold(*U,R.Hold,true); Hurt(&T,*U,Blow|Wind,Hit); Push(*U,R.Push,true); break;
			case 9: if (U->Is(Flies)) U->Low = 4; Gather(*U); if (!U->Purse) U->Purse = 1; Hold(*U,R.Hold); Hurt(&T,*U,Shock,Hit); break;
			case 10: U->Wet = 6; Hold(*U,R.Hold,true); Hurt(&T,*U,Water|Blow,Hit); if (Which <= 8 || U->Is(Large) || U->Boss()) Push(*U,R.Push,true); break;
			case 11: if (U->Aloft()) break; Hold(*U,R.Hold,true); U->Shown = 1.e6f; Weaken(*U,4,.2f); Hurt(&T,*U,Heat|Blow,Hit); if (++Fines <= 8) Coins += int(std::lround(Pay())); break;
			case 12: Gather(*U); U->Wet = 6; Chill(*U,4,R.Slow); Hold(*U,R.Hold,true); Hurt(&T,*U,Water,Hit); break;
			case 13: if (Which%2) Push(*U,R.Push,true); else Hold(*U,1,true); Hurt(&T,*U,Blow,Hit); break;
			default: break;
			}
		}
		Grip = WasGrip;
		if (T.Merge == 13) for (auto& F : Towers) if (Distance(F.Pos,T.Pos) <= T.Reach()) F.Hurry = std::max(F.Hurry,2.f);
	}

	void Match::Clap() { if (Won(Prize::Applause)) for (auto& F : Towers) F.Hurry = std::max(F.Hurry,7.f); }
	bool Match::Use(int Index, int Slot)
	{
		if (State != Phase::Running || More.bFixed || !Ability(Index,Slot) || (Slot ? Towers[Index].Again : Towers[Index].Ready) > 0 || Towers[Index].Asleep > 0) return false;
		Structure& T = Towers[Index];
		if (T.Star >= 0)
		{
			const bool bDid = Encore(T,Slot);
			if (bDid) Clap();
			return bDid;
		}
		// Whatever needs somebody to hit waits until somebody is there, and doesn't cost the whole wait for nothing.
		if (Near(T.Pos,Anywhere).empty())
		{
			bool bHelps = false;
			for (const Arm* W : Arms(T))
			{
				int Way = -1;
				for (int P = 0; P < 2; ++P) for (int I = 0; I < (P ? W->B : W->A); ++I) if (Rungs[W->Type][P][I].Cool > 0) Way = W->Type*2 + P;
				for (const int Of : { Cannon*2, Fan*2+1, Light*2+1, Volume*2, Urchin*2, Signpost*2+1 }) bHelps |= Way == Of;
			}
			if (!bHelps) return false;
		}
		float Cool = 0;
		const float WasGrip = Grip; Grip = 3;
		for (Arm* Now : Arms(T))
		{
			const Arm& W = *Now;
			const float M = Might(T,W), Reach = T.Reach(W);
			int Way = -1, Rank = 0;
			for (int P = 0; P < 2; ++P) for (int I = 0; I < (P ? W.B : W.A); ++I) if (Rungs[W.Type][P][I].Cool > 0) { Way = P; Rank = I; }
			if (Way < 0) continue;
			Cool = std::max(Cool, Rungs[W.Type][Way][Rank].Cool);
			const auto All = Near(T.Pos,Anywhere), In = Near(T.Pos,Reach);
			Unit* Top = nullptr;
			for (Unit* U : All) if (W.Type == Shirt && U->Is(Stays)) continue; else if (!Top || (U->Boss() != Top->Boss() ? U->Boss() : U->Health > Top->Health)) Top = U;
			EffectAt(Cue::Horn,T.Pos,T.Pos,W.Type,.8f,Reach);
			const auto Sweep = [&](Item What, float Size, float Hit, float Pace, int Most, int Rung = 6)
			{
				for (int R = 0; R < int(Roads.size()); ++R) for (int I = 0; I < Most; ++I)
					Lay(T,What,R,Roads[R].Length-20-I*150,12,Size,Hit,Pace,1000,Rung);
			};
			switch (W.Type*2 + Way)
			{
			case Cannon*2: Sweep(Item::Wave,95,34*M,620,3); break;
			case Ice*2: for (Unit* U : All) { U->Held = std::max(U->Held,U->Boss() ? 1.2f : 4.5f); Hurt(&T,*U,Cold,18*M); } break;
			case Ice*2+1: if (Top) { Top->Held = std::max(Top->Held,4.f); Top->Iced = 2; Hurt(&T,*Top,Cold,190*M); EffectAt(Cue::Blast,Top->Pos,Top->Pos,Ice,.6f,120); } break;
			case Fan*2: for (Unit* U : Near(T.Pos,Reach*1.4f)) { if (U->Is(Flies)) U->Low = 5; U->Shown = 1.e6f; Hurt(&T,*U,Wind,45*M); Push(*U,900,true); } break;
			case Fan*2+1: for (auto& F : Towers) if (Distance(F.Pos,T.Pos) <= Reach*1.3f) F.Hurry = std::max(F.Hurry,10.f); break;
			case Zap*2: for (Unit* U : All) { EffectAt(Cue::Shot,U->Pos-Point{0,260},U->Pos,Zap,.3f); Hurt(&T,*U,Shock,62*M); } break;
			case Zap*2+1: if (Top)
			{
				EffectAt(Cue::Shot,T.Pos,Top->Pos,Zap,.6f); EffectAt(Cue::Blast,Top->Pos,Top->Pos,Zap,.6f,150);
				for (Unit* U : Near(Top->Pos,150)) if (U != Top) Hurt(&T,*U,Shock,(20+1.6f*T.Stored)*M);
				Hurt(&T,*Top,Shock,(80+12*T.Stored)*M); T.Stored = 0;
			} break;
			case Decoy*2: Curtain = 5; for (Unit* U : All) Hurt(&T,*U,Blow,8*M); break;
			case Decoy*2+1: case Crab*2:
			{
				if (W.Type == Crab)
				{
					auto Rich = All;
					std::sort(Rich.begin(),Rich.end(),[](Unit* L, Unit* R) { return L->Health > R->Health; });
					for (size_t I = 0; I < std::min<size_t>(8,Rich.size()); ++I) { Hold(*Rich[I],3,true); Hurt(&T,*Rich[I],Blow,120*M); EffectAt(Cue::Blast,Rich[I]->Pos,Rich[I]->Pos,Crab,.5f,50); }
					break;
				}
				Unit* Best = nullptr; size_t Most = 0;
				for (Unit* U : All) if (const size_t N = CountNear(Pack,U->Pos,140); N > Most) { Most = N; Best = U; }
				if (Best) { const Point C = Best->Pos; EffectAt(Cue::Blast,T.Pos,C,Decoy,.7f,140); for (Unit* U : Near(C,140)) { Hurt(&T,*U,Blow|Heat,75*M); Hold(*U,1,true); } }
				break;
			}
			case Whirlpool*2: for (Unit* U : In) { U->Wet = 8; U->Armour = 0; U->Held = std::max(U->Held,U->Boss() ? .8f : 3.5f); Weaken(*U,7,1); Hurt(&T,*U,Water,30*M); } EffectAt(Cue::Blast,T.Pos,T.Pos,Whirlpool,1.2f,Reach); break;
			case Whirlpool*2+1: for (Unit* U : In) if (!U->Is(Stays)) { Hurt(&T,*U,Water,35*M); U->Along *= U->Boss() ? .5f : 0.f; U->Wet = 8; } break;
			case Ramp*2: if (!All.empty()) for (int I = 0; I < 10; ++I)
			{
				const Point C = All[size_t(Roll()*float(All.size())) % All.size()]->Pos;
				EffectAt(Cue::Blast,T.Pos,C,Ramp,.5f,85);
				for (Unit* U : Near(C,85)) Hurt(&T,*U,Blow|Heat,38*M);
			}
			break;
			case Ramp*2+1: if (Top)
			{
				const float At = Top->Along; const int Lane = Top->Way;
				Hurt(&T,*Top,Blow,150*M);
				for (Unit& U : Pack) if (&U != Top && U.Way == Lane && U.Along < At && !U.Away()) Hurt(&T,U,Blow,55*M);
				// Who was sent back again and again stands firmer, so nobody can hold a wave for ever.
				if (!Top->Is(Stays)) { Top->Along *= 1 - (Top->Boss() ? .4f : 1.f) / (1 + Top->Tired*.5f); Top->Tired += 1.5f; }
			} break;
			case Light*2+1: for (auto& F : Towers) if (Distance(F.Pos,T.Pos) <= Reach) { F.Hurry = std::max(F.Hurry,6.f); F.Wait = F.Mate.Wait = 0; } break;
			case Guard*2:
			{
				int N = 0;
				for (Unit* U : In) { if (++N > 12) break; Hurt(&T,*U,Blow,80*M); if (U->Boss()) U->Held = std::max(U->Held,3.f); else if (!U->Is(Stays)) U->Along = 0; }
				break;
			}
			case Volume*2: T.Loud = 8; Support(); break;
			case Urchin*2: Sweep(Item::Urchin,40,7*M,260,4,W.B); break;
			case Urchin*2+1: if (Top) { Top->Armour = 0; Hurt(&T,*Top,Spine,185*M); Hold(*Top,2,true); EffectAt(Cue::Blast,Top->Pos,Top->Pos,Urchin,.6f,70); } break;
			case Shirt*2: for (Unit* U : In) if (!U->Boss() && !U->Is(Stays) && (!U->Is(Large) || W.B >= 4)) { U->Side = U->SideFull = 7.f/float(1+U->Worn); U->SideHit = 26*M; U->Team = 1|2|(W.B >= 5 ? 4 : 0); U->Burner = T.Id; U->Beat = 0; } break;
			case Shirt*2+1: if (Top) { Top->Side = Top->SideFull = Top->Boss() ? 5.f : 10.f; Top->SideHit = 110*M; Top->Team = 1|4; Top->Burner = T.Id; Top->Beat = 0; } break;
			case Signpost*2: for (Unit* U : In) if (!U->Is(Stays)) { U->Held = std::max(U->Held,U->Boss() ? 1.f : 5.f); Weaken(*U,6,.5f); } break;
			case Signpost*2+1: Sweep(Item::Bus,95,30*M,430,3); break;
			case Bank*2+1: if (Top) { Hurt(&T,*Top,Heat,std::min(Top->Health,Top->Max*(Top->Boss() ? .1f : .34f)) + 40*M); EffectAt(Cue::Blast,Top->Pos,Top->Pos,Bank,.6f,60); } break;
			default: break;
			}
		}
		Grip = WasGrip;
		const bool bQuicker = Has(Tune.Shop,T.Type,Gain::Ready) || (T.Merge >= 0 && Has(Tune.Shop,T.Mate.Type,Gain::Ready));
		T.Ready = bQuicker ? Cool*.65f : Cool;
		Clap();
		return true;
	}

	// After a wave: pay, patches and gifts. Returns what the towers paid.
	int Match::Evening()
	{
		const bool bQuiet = Pack.empty();
		int Paid = 0;
		bool bGift = false;
		for (auto& T : Towers)
		{
			for (Arm* W : Arms(T))
			{
				if (bQuiet) W->Wait = W->Ramp = W->Rush = 0;
				if (W->Type == Guard && !Rule().Pure) Life = std::min(Full, Life + 1 + (W->B >= 1 ? 1 : 0) + (W->B >= 4 ? 1 : 0));
				if (W->Type == Bank)
				{
					Paid += int((float(Tide::Rent(W->A)) + (W->A >= 2 ? std::min(45.f, float(Deep())*1.1f) : 0.f)) * (W->A >= 5 && Life*2 < Full ? 2.f : 1.f) * Pay());
					bGift |= W->A >= 6;
				}
			}
			if (T.Star >= 0) { Teach(T,int(float(40+5*Deep())*More.Wits)); if (T.Role == 2) Paid += int(float(1+T.Level/4)*Pay()); if (bAnyTalent) TalentEvening(T); }
			if (bQuiet)
			{
				T.Special = T.Asleep = T.Hurry = T.Loud = 0; T.bPacked = false; T.Caught = 0;
				if (T.Star < 0 && (Has(Tune.Shop,T.Type,Gain::Ready) || (T.Merge >= 0 && Has(Tune.Shop,T.Mate.Type,Gain::Ready)))) T.Ready = 0;
			}
		}
		if (bGift)
		{
			int Best = -1, Path = 0, Price = 0;
			for (int I = 0; I < int(Towers.size()); ++I) for (int P = 0; P < 2; ++P)
				if (const int Cost = Towers[I].Price(P); Cost > Price && Cost <= 700) { Best = I; Path = P; Price = Cost; }
			if (Best >= 0) { Coins += Price; const int Worth = Towers[Best].Paid; if (Upgrade(Best,Path)) Towers[Best].Paid = Worth; else Coins -= Price; }
		}
		if (Legends) Paid += EveningLegends();
		return Paid;
	}
}
