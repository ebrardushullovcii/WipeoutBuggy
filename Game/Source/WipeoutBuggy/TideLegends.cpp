// Legends: one pinnacle form per tower kind, forged from a step-6 tower and two step-5 towers on the opposite path.
#include "TideLegends.h"
#include <algorithm>
#include <cmath>
#include <utility>
#include <vector>

namespace Tide
{
	namespace TideLegendsLocal
	{
		inline float DistSq(Point LeftPos, Point RightPos)
		{
			const float Dx = LeftPos.X - RightPos.X;
			const float Dy = LeftPos.Y - RightPos.Y;
			return Dx * Dx + Dy * Dy;
		}

		inline size_t CountCluster(const std::vector<Unit>& AllUnits, Point Center, float Radius)
		{
			size_t Found = 0;
			const float RadiusSq = Radius * Radius;
			for (const Unit& One : AllUnits)
			{
				if (!One.Away() && DistSq(Center, One.Pos) <= RadiusSq) ++Found;
			}
			return Found;
		}

		inline Unit* PickStrongest(const std::vector<Unit*>& Pool)
		{
			Unit* BestUnit = nullptr;
			for (Unit* Candidate : Pool)
			{
				if (!BestUnit || (Candidate->Boss() != BestUnit->Boss() ? Candidate->Boss() : Candidate->Health > BestUnit->Health))
				{
					BestUnit = Candidate;
				}
			}
			return BestUnit;
		}
	}

	const LegendInfo LegendTable[Kinds] = {
		{ Cannon,   "King Tide",         "A scalding wall of water sweeps every road and strips all armour.", 3800, 5.2f, Anywhere, 1.85f, .82f, 45.f },
		{ Ice,      "Glacier Express",   "Drops a hailstorm on the biggest crowd and shatters frozen foes.",  3800, 5.0f, 165.f,    1.85f, .82f, 40.f },
		{ Fan,      "Eye of the Gale",   "A roaring vortex grounds every flyer and flings crowds skyward.",   3800, 5.0f, Anywhere, 1.85f, .82f, 50.f },
		{ Zap,      "National Grid",     "Chains ten thousand volts across every wet and heavy surfer.",      3900, 4.6f, Anywhere, 2.00f, .80f, 45.f },
		{ Decoy,    "Main Attraction",   "Red-carpet stampede: the crowd piles in, burns and drops gold.",    3800, 4.8f, 240.f,    1.90f, .82f, 45.f },
		{ Whirlpool,"Bermuda Plughole",  "Opens a giant sinkhole that drags crowds down and strips armour.",  3900, 5.2f, 210.f,    1.90f, .82f, 45.f },
		{ Ramp,     "Grand Stunt Arena", "A squad of flaming buggies leaps the road and bowls the lot over.", 3800, 4.4f, 210.f,    2.25f, .78f, 45.f },
		{ Light,    "Solar Flare",       "Blinds the whole island in white heat. Nowhere left to hide.",      3900, 5.2f, Anywhere, 1.85f, .82f, 60.f },
		{ Guard,    "Coastguard HQ",     "Sends out a rescue cutter that clears the lane and mends the tank.",3800, 4.8f, Anywhere, 2.15f, .78f, 50.f },
		{ Volume,   "Festival Stage",    "Turns the whole island up to eleven and rattles surfers loose.",   4200, 5.5f, 320.f,    1.85f, .85f, 60.f },
		{ Urchin,   "Headmistress",      "Blankets every road in giant armoured urchins that never miss.",    3800, 4.4f, Anywhere, 2.45f, .75f, 45.f },
		{ Crab,     "Grand Landlord",    "Collects rent from the biggest foes anywhere with a crushing snap.",3900, 4.4f, Anywhere, 2.00f, .80f, 50.f },
		{ Shirt,    "World Cup XI",      "Signs a whole squad at once, and their tackles hit like trucks.",   3800, 5.2f, 290.f,    1.85f, .82f, 45.f },
		{ Signpost, "Motorway Network",  "Sends a convoy of double-deckers roaring up every road at once.",   3800, 4.6f, Anywhere, 2.20f, .78f, 45.f },
		{ Bank,     "Central Bank",      "Pays a hefty dividend, upgrades a tower free and taxes bosses.",    4000, 5.5f, Anywhere, 2.10f, .80f, 45.f }
	};

	float LegendPower(int KindIndex)
	{
		return KindIndex >= 0 && KindIndex < Kinds ? LegendTable[KindIndex].PowerMult : 1.f;
	}

	float LegendPace(int KindIndex)
	{
		return KindIndex >= 0 && KindIndex < Kinds ? LegendTable[KindIndex].PaceMult : 1.f;
	}

	float LegendExtraReach(int KindIndex)
	{
		return KindIndex >= 0 && KindIndex < Kinds ? LegendTable[KindIndex].ExtraReach : 0.f;
	}

	int Match::LegendCost(int KindIndex) const
	{
		if (KindIndex < 0 || KindIndex >= Kinds) return 0;
		return LegendTable[KindIndex].Cost;
	}

	int Match::LegendCount() const
	{
		int TotalLegends = 0;
		for (int KindIdx = 0; KindIdx < Kinds; ++KindIdx)
		{
			if ((Legends >> KindIdx & 1u) != 0) ++TotalLegends;
		}
		return TotalLegends;
	}

	std::vector<int> Match::LegendSacrifices(int Index) const
	{
		std::vector<int> Picked;
		if (!Valid(Index)) return Picked;
		const Structure& Host = Towers[size_t(Index)];
		if (Host.Star >= 0 || Host.Merge >= 0 || Host.bLegend) return Picked;
		if (Host.A < Steps && Host.B < Steps) return Picked;

		const int OtherSide = Host.A >= Steps ? 1 : 0;
		struct CandidateSac
		{
			int TowerIdx;
			int OtherTier;
			int PaidAmount;
		};
		std::vector<CandidateSac> Eligible;
		for (int CheckIdx = 0; CheckIdx < int(Towers.size()); ++CheckIdx)
		{
			if (CheckIdx == Index) continue;
			const Structure& Peer = Towers[size_t(CheckIdx)];
			if (Peer.Star >= 0 || Peer.Merge >= 0 || Peer.bLegend || Peer.Type != Host.Type) continue;
			const int PeerTier = OtherSide ? Peer.B : Peer.A;
			if (PeerTier < LegendSacrificeStep) continue;
			Eligible.push_back({ CheckIdx, PeerTier, Peer.Paid });
		}
		if (int(Eligible.size()) < LegendSacrificeCount) return Picked;

		// Prefer step-5 sacrifices before step-6, then cheapest Paid, then earliest index.
		std::sort(Eligible.begin(), Eligible.end(), [](const CandidateSac& LeftCand, const CandidateSac& RightCand)
		{
			if (LeftCand.OtherTier != RightCand.OtherTier) return LeftCand.OtherTier < RightCand.OtherTier;
			if (LeftCand.PaidAmount != RightCand.PaidAmount) return LeftCand.PaidAmount < RightCand.PaidAmount;
			return LeftCand.TowerIdx < RightCand.TowerIdx;
		});
		Picked.push_back(Eligible[0].TowerIdx);
		Picked.push_back(Eligible[1].TowerIdx);
		return Picked;
	}

	bool Match::CanLegend(int Index) const
	{
		if (Finished() || !Valid(Index)) return false;
		const Structure& Host = Towers[size_t(Index)];
		if (Host.Star >= 0 || Host.Merge >= 0 || Host.bLegend) return false;
		if (Host.Type < 0 || Host.Type >= Kinds) return false;
		if ((Legends >> Host.Type & 1u) != 0) return false;
		if (Host.A < Steps && Host.B < Steps) return false;
		const int Fee = LegendCost(Host.Type);
		if (Fee <= 0 || !Afford(Fee)) return false;
		return int(LegendSacrifices(Index).size()) == LegendSacrificeCount;
	}

	int Match::Ascend(int Index)
	{
		if (!CanLegend(Index)) return -1;
		const std::vector<int> Sacs = LegendSacrifices(Index);
		if (int(Sacs.size()) != LegendSacrificeCount) return -1;

		Structure& Host = Towers[size_t(Index)];
		const int KindIdx = Host.Type;
		const int Fee = LegendCost(KindIdx);
		Coins -= Fee;
		Host.Paid += Fee;

		for (int SacIdx : Sacs)
		{
			const Structure& Sac = Towers[size_t(SacIdx)];
			Host.Paid += Sac.Paid;
			Host.Kills += Sac.Kills;
			Host.Dealt += Sac.Dealt;
			Host.Under |= Sac.Under;
			for (Thing& ActiveThing : Things)
			{
				if (ActiveThing.Owner == Sac.Id) ActiveThing.Owner = Host.Id;
			}
			EffectAt(Cue::Merge, Sac.Pos, Host.Pos, KindIdx, .7f);
		}

		Host.bLegend = true;
		Host.Special = 1.5f;
		Host.Ready = 0.f;
		Host.Asleep = 0.f;
		Host.bPacked = false;
		Host.Goal[0] = 0;
		Host.Goal[1] = 0;
		Legends |= (1u << KindIdx);

		int FirstErase = Sacs[0];
		int SecondErase = Sacs[1];
		if (FirstErase < SecondErase) std::swap(FirstErase, SecondErase);
		if (Index > FirstErase) --Index;
		Towers.erase(Towers.begin() + FirstErase);
		if (Index > SecondErase) --Index;
		Towers.erase(Towers.begin() + SecondErase);

		EffectAt(Cue::Horn, Towers[size_t(Index)].Pos, Towers[size_t(Index)].Pos, KindIdx, .9f, Towers[size_t(Index)].Reach());
		Support();
		return Index;
	}

	void Match::SupportLegends()
	{
		if (!Legends) return;
		const size_t TowerCount = Towers.size();
		for (size_t GiverIdx = 0; GiverIdx < TowerCount; ++GiverIdx)
		{
			const Structure& Giver = Towers[GiverIdx];
			if (!Giver.bLegend || Giver.Asleep > 0.f) continue;
			const float AuraR = Giver.Reach();
			const float AuraR2 = AuraR * AuraR;

			switch (Giver.Type)
			{
			case Volume:
				// Festival Stage: island-wide +45% damage, +35% speed, Steady for every tower.
				for (size_t RecvIdx = 0; RecvIdx < TowerCount; ++RecvIdx)
				{
					Structure& Recv = Towers[RecvIdx];
					Recv.Steady = true;
					if (RecvIdx == GiverIdx) continue;
					Recv.Strong *= 1.45f;
					Recv.Fast *= 1.35f;
				}
				break;
			case Light:
				// Solar Flare: every tower on the island sees hidden, +20% range, +15% damage.
				for (size_t RecvIdx = 0; RecvIdx < TowerCount; ++RecvIdx)
				{
					Structure& Recv = Towers[RecvIdx];
					Recv.Sight = true;
					if (RecvIdx == GiverIdx) continue;
					Recv.Far *= 1.20f;
					Recv.Strong *= 1.15f;
				}
				break;
			case Fan:
				// Eye of the Gale: towers in reach hit flyers and fire 25% faster + 15% range.
				for (size_t RecvIdx = 0; RecvIdx < TowerCount; ++RecvIdx)
				{
					Structure& Recv = Towers[RecvIdx];
					if (RecvIdx == GiverIdx || TideLegendsLocal::DistSq(Recv.Pos, Giver.Pos) > AuraR2) continue;
					Recv.High = true;
					Recv.Fast *= 1.25f;
					Recv.Far *= 1.15f;
				}
				break;
			case Zap:
				// National Grid: towers in reach fire 25% faster.
				for (size_t RecvIdx = 0; RecvIdx < TowerCount; ++RecvIdx)
				{
					Structure& Recv = Towers[RecvIdx];
					if (RecvIdx == GiverIdx || TideLegendsLocal::DistSq(Recv.Pos, Giver.Pos) > AuraR2) continue;
					Recv.Fast *= 1.25f;
				}
				break;
			case Guard:
				// Coastguard HQ: island-wide Steady (no tower put out of action).
				for (Structure& Recv : Towers) Recv.Steady = true;
				break;
			case Bank:
				// Central Bank: island-wide 15% upgrade discount.
				for (Structure& Recv : Towers)
				{
					if (!Recv.bTip) { Recv.Cheap *= .85f; Recv.bTip = true; }
				}
				break;
			default:
				break;
			}
		}
	}

	int Match::EveningLegends()
	{
		if (!Legends) return 0;
		int BonusPaid = 0;
		bool bLegendFreeUpgrade = false;
		for (const Structure& Tower : Towers)
		{
			if (!Tower.bLegend) continue;
			if (Tower.Type == Guard && !Rule().Pure)
			{
				Life = std::min(Full, Life + 3);
			}
			else if (Tower.Type == Bank)
			{
				BonusPaid += int(std::lround(180.f * Pay()));
				bLegendFreeUpgrade = true;
			}
		}
		if (bLegendFreeUpgrade)
		{
			int BestTower = -1;
			int BestPath = 0;
			int BestPrice = 0;
			for (int CheckIdx = 0; CheckIdx < int(Towers.size()); ++CheckIdx)
			{
				for (int PathIdx = 0; PathIdx < 2; ++PathIdx)
				{
					const int StepPrice = Towers[size_t(CheckIdx)].Price(PathIdx);
					if (StepPrice > BestPrice && StepPrice <= 1200)
					{
						BestTower = CheckIdx;
						BestPath = PathIdx;
						BestPrice = StepPrice;
					}
				}
			}
			if (BestTower >= 0)
			{
				Coins += BestPrice;
				const int SavedPaid = Towers[size_t(BestTower)].Paid;
				if (Upgrade(BestTower, BestPath)) Towers[size_t(BestTower)].Paid = SavedPaid;
				else Coins -= BestPrice;
			}
		}
		return BonusPaid;
	}

	void Match::PerformLegend(Structure& Tower)
	{
		const LegendInfo& Info = LegendTable[Tower.Type];
		const float TowerReach = Tower.Reach();
		const float Scale = Might(Tower, Tower);
		const std::vector<Unit*> AllActive = Near(Tower.Pos, Anywhere);
		if (AllActive.empty())
		{
			Tower.Special = .3f;
			return;
		}

		// Local-reach Legends wait until someone is in their wide trigger zone.
		const float TriggerReach = Info.Radius >= Anywhere ? Anywhere : std::max(TowerReach * 1.25f, Info.Radius);
		std::vector<Unit*> LocalPool = Info.Radius >= Anywhere ? AllActive : Near(Tower.Pos, TriggerReach);
		if (LocalPool.empty())
		{
			Tower.Special = .3f;
			return;
		}

		Tower.Special = Info.Every;
		const float SavedGrip = Grip;
		Grip = 3.5f;

		switch (Tower.Type)
		{
		case Cannon:
		{
			// King Tide: scalding tidal bore sweeps every active road, strips armour and burns.
			EffectAt(Cue::Horn, Tower.Pos, Tower.Pos, Cannon, .7f, TowerReach);
			for (int RoadIdx = 0; RoadIdx < int(Roads.size()); ++RoadIdx)
			{
				if (Dry() >= 0 && RoadIdx != Dry()) continue;
				Lay(Tower, Item::Wave, RoadIdx, Roads[size_t(RoadIdx)].Length - 20.f, 10.f, 105.f, 44.f * Scale, 560.f, 1000, Steps);
			}
			for (Unit* Target : AllActive)
			{
				Target->Wet = std::max(Target->Wet, 7.f);
				Target->Shown = 1.e6f;
				Target->Armour = 0.f;
				const float ScaldHit = (Target->Boss() ? 65.f : 30.f) * Scale;
				Hurt(&Tower, *Target, Water | Heat, ScaldHit);
				Ignite(Tower, *Target, 4.f, 12.f * Scale);
			}
			break;
		}
		case Ice:
		{
			// Glacier Express: hailstorm on densest group + shatter every chilled/frozen rider on the island.
			Point Center = LocalPool.front()->Pos;
			size_t BestCount = 0;
			for (Unit* Candidate : LocalPool)
			{
				const size_t NearN = TideLegendsLocal::CountCluster(Pack, Candidate->Pos, Info.Radius);
				if (NearN > BestCount) { BestCount = NearN; Center = Candidate->Pos; }
			}
			EffectAt(Cue::Blast, Tower.Pos, Center, Ice, .7f, Info.Radius);
			for (Unit* Target : Near(Center, Info.Radius))
			{
				Target->Iced = 2;
				Chill(*Target, 5.f, .65f);
				Hold(*Target, Target->Boss() ? 1.2f : 3.2f, true);
				Hurt(&Tower, *Target, Cold | Blow, 58.f * Scale);
			}
			for (Unit* Target : AllActive)
			{
				if (Target->Slow > 0.f || Target->Held > 0.f)
				{
					const float ShatterHit = (Target->Boss() ? 115.f : 42.f) * Scale;
					Hurt(&Tower, *Target, Cold, ShatterHit);
					EffectAt(Cue::Shot, Tower.Pos, Target->Pos, Ice, .25f);
				}
			}
			break;
		}
		case Fan:
		{
			// Eye of the Gale: ground every flyer, launch giant tornadoes on active roads, boost allies.
			EffectAt(Cue::Horn, Tower.Pos, Tower.Pos, Fan, .7f, TowerReach);
			for (Unit* Target : AllActive)
			{
				if (Target->Is(Flies))
				{
					Target->Low = std::max(Target->Low, 6.f);
					if (Target->Type == Captain && Target->Soft <= 0.f) Target->Soft = 2.f;
				}
				Target->Shown = 1.e6f;
				Hurt(&Tower, *Target, Wind, (Target->Is(Flies) ? 55.f : 26.f) * Scale);
				Push(*Target, 190.f, true);
			}
			for (int RoadIdx = 0; RoadIdx < int(Roads.size()); ++RoadIdx)
			{
				if (Dry() >= 0 && RoadIdx != Dry()) continue;
				const float RoadLen = Roads[size_t(RoadIdx)].Length;
				Lay(Tower, Item::Tornado, RoadIdx, RoadLen * .88f, 4.5f, 88.f, 42.f * Scale, 280.f, 1000, Steps);
				Lay(Tower, Item::Tornado, RoadIdx, RoadLen * .55f, 4.5f, 88.f, 42.f * Scale, 280.f, 1000, Steps);
			}
			for (Structure& Ally : Towers)
			{
				if (TideLegendsLocal::DistSq(Ally.Pos, Tower.Pos) <= TowerReach * TowerReach)
				{
					Ally.Hurry = std::max(Ally.Hurry, 2.5f);
				}
			}
			break;
		}
		case Zap:
		{
			// National Grid: chain superbolts across top 10 highest-health/wet targets + drop a storm cloud.
			std::vector<Unit*> Ranked = AllActive;
			std::sort(Ranked.begin(), Ranked.end(), [](const Unit* LeftU, const Unit* RightU)
			{
				const float LeftScore = LeftU->Health * (LeftU->Wet > 0.f ? 2.f : 1.f) * (LeftU->Boss() ? 1.5f : 1.f);
				const float RightScore = RightU->Health * (RightU->Wet > 0.f ? 2.f : 1.f) * (RightU->Boss() ? 1.5f : 1.f);
				return LeftScore > RightScore;
			});
			const size_t BoltCount = std::min<size_t>(10, Ranked.size());
			Point PrevPos = Tower.Pos;
			for (size_t StrikeIdx = 0; StrikeIdx < BoltCount; ++StrikeIdx)
			{
				Unit& Target = *Ranked[StrikeIdx];
				EffectAt(Cue::Shot, PrevPos, Target.Pos, Zap, .3f);
				PrevPos = Target.Pos;
				Hold(Target, .85f, true);
				const float BoltHit = (Target.Boss() ? 120.f : 72.f) * Scale * (StrikeIdx == 0 ? 1.4f : 1.f);
				Hurt(&Tower, Target, Shock, BoltHit);
			}
			int CloudCount = 0;
			for (const Thing& ActiveThing : Things)
			{
				if (ActiveThing.Owner == Tower.Id && ActiveThing.What == Item::Cloud) ++CloudCount;
			}
			if (CloudCount < 4 && !Ranked.empty())
			{
				Lay(Tower, Item::Cloud, Ranked[0]->Way, Ranked[0]->Along, 9.f, 130.f, 36.f * Scale, 0.f, 1000, Steps);
			}
			break;
		}
		case Decoy:
		{
			// Main Attraction: red-carpet stampede gathers crowd, blasts with fireworks, weakens and marks bonus gold.
			Point Center = LocalPool.front()->Pos;
			int AnchorWay = LocalPool.front()->Way;
			float AnchorAlong = LocalPool.front()->Along;
			size_t BestCount = 0;
			for (Unit* Candidate : LocalPool)
			{
				const size_t NearN = TideLegendsLocal::CountCluster(Pack, Candidate->Pos, Info.Radius);
				if (NearN > BestCount)
				{
					BestCount = NearN;
					Center = Candidate->Pos;
					AnchorWay = Candidate->Way;
					AnchorAlong = Candidate->Along;
				}
			}
			EffectAt(Cue::Blast, Tower.Pos, Center, Decoy, .75f, Info.Radius);
			for (Unit* Target : Near(Center, Info.Radius))
			{
				if (Target->Way == AnchorWay && !Target->Boss() && !Target->Is(Large) && !Target->Linked)
				{
					Target->Along += (AnchorAlong - Target->Along) * .75f / (1.f + Target->Tired * .5f);
				}
				Hold(*Target, 2.2f, true);
				Weaken(*Target, 5.f, .35f);
				Ignite(Tower, *Target, 4.f, 18.f * Scale);
				Hurt(&Tower, *Target, Blow | Heat, 78.f * Scale);
				if (Pay() > 0.f && Target->Purse < 4) Target->Purse = 4;
			}
			break;
		}
		case Whirlpool:
		{
			// Bermuda Plughole: giant vortex drags crowd in, strips armour, weakens, and drains < 40% non-bosses.
			Point Center = LocalPool.front()->Pos;
			int AnchorWay = LocalPool.front()->Way;
			float AnchorAlong = LocalPool.front()->Along;
			size_t BestCount = 0;
			for (Unit* Candidate : LocalPool)
			{
				const size_t NearN = TideLegendsLocal::CountCluster(Pack, Candidate->Pos, Info.Radius);
				if (NearN > BestCount)
				{
					BestCount = NearN;
					Center = Candidate->Pos;
					AnchorWay = Candidate->Way;
					AnchorAlong = Candidate->Along;
				}
			}
			EffectAt(Cue::Blast, Center, Center, Whirlpool, .9f, Info.Radius);
			std::vector<Unit*> CaughtUnits = Near(Center, Info.Radius);
			for (Unit* Target : CaughtUnits)
			{
				if (Target->Way == AnchorWay && !Target->Boss() && !Target->Linked)
				{
					Target->Along += (AnchorAlong - Target->Along) * .8f / (1.f + Target->Tired * .5f);
				}
				Target->Wet = 10.f;
				Target->Shown = 1.e6f;
				Target->Armour = 0.f;
				Weaken(*Target, 6.f, .40f);
				Hold(*Target, 1.9f, true);
				Hurt(&Tower, *Target, Water, (Target->Boss() ? 105.f : 56.f) * Scale);
				if (!Target->Boss() && Target->Health > 0.f && Target->Health <= Target->Max * .40f)
				{
					Hurt(&Tower, *Target, Water, std::max(1.e6f, Target->Health * 16.f), true);
					Target->Health = std::min(Target->Health, 0.f);
					EffectAt(Cue::Blast, Target->Pos, Target->Pos, Whirlpool, .35f, 110.f);
					for (Unit* SplashTarget : Near(Target->Pos, 110.f))
					{
						if (SplashTarget != Target) Hurt(&Tower, *SplashTarget, Water, 34.f * Scale);
					}
				}
			}
			break;
		}
		case Ramp:
		{
			// Grand Stunt Arena: 6 flaming stunt landings along the busiest cluster + bowling sweep down the lane.
			Unit* Focal = TideLegendsLocal::PickStrongest(LocalPool);
			if (Focal)
			{
				const int LaneWay = Focal->Way;
				const float FocalAlong = Focal->Along;
				const Trail& LaneRoad = Roads[size_t(LaneWay)];
				for (int LeapIdx = 0; LeapIdx < 6; ++LeapIdx)
				{
					const float DropAlong = std::clamp(FocalAlong - float(LeapIdx) * 70.f, Shoreline, LaneRoad.Length - 20.f);
					const Point DropPos = LaneRoad.At(DropAlong);
					EffectAt(Cue::Blast, Tower.Pos, DropPos, Ramp, .55f, 120.f);
					for (Unit* Target : Near(DropPos, 120.f))
					{
						const float LeapHit = (Target->Boss() || Target->Is(Large) ? 92.f : 52.f) * Scale;
						Hurt(&Tower, *Target, Blow | Heat, LeapHit);
						Ignite(Tower, *Target, 4.f, 20.f * Scale);
						Hold(*Target, 1.2f, true);
						Push(*Target, 165.f, true);
					}
				}
			}
			break;
		}
		case Light:
		{
			// Solar Flare: white-hot island pulse reveals all, ignites all, weakens all and scorches bosses/flyers.
			EffectAt(Cue::Horn, Tower.Pos, Tower.Pos, Light, .8f, TowerReach);
			for (Unit* Target : AllActive)
			{
				Target->Shown = 1.e6f;
				Weaken(*Target, 5.f, .35f);
				const float FlareHit = (Target->Boss() ? 75.f : Target->Is(Flies) ? 60.f : 24.f) * Scale;
				Hurt(&Tower, *Target, Heat, FlareHit);
				Ignite(Tower, *Target, 4.5f, 16.f * Scale);
			}
			break;
		}
		case Guard:
		{
			// Coastguard HQ: rescue cutter slams the furthest-along group on any road and throws them back.
			Unit* FrontMost = nullptr;
			float BestShare = -1.f;
			for (Unit* Candidate : AllActive)
			{
				const float RoadShare = Candidate->Along / std::max(1.f, Roads[size_t(Candidate->Way)].Length);
				if (RoadShare > BestShare) { BestShare = RoadShare; FrontMost = Candidate; }
			}
			if (FrontMost)
			{
				const float CutterRadius = 185.f;
				const Point StrikePos = FrontMost->Pos;
				EffectAt(Cue::Blast, Tower.Pos, StrikePos, Guard, .7f, CutterRadius);
				for (Unit* Target : Near(StrikePos, CutterRadius))
				{
					Hurt(&Tower, *Target, Blow, (Target->Boss() ? 140.f : 82.f) * Scale);
					Hold(*Target, Target->Boss() ? 1.8f : 2.8f, true);
					Weaken(*Target, 5.f, .30f);
					if (!Target->Boss()) Push(*Target, 260.f, true);
				}
			}
			break;
		}
		case Volume:
		{
			// Festival Stage: massive bass shockwave rattles armour off, stuns, weakens and hypes nearby towers.
			EffectAt(Cue::Blast, Tower.Pos, Tower.Pos, Volume, .75f, Info.Radius);
			for (Unit* Target : LocalPool)
			{
				Target->Armour = 0.f;
				Weaken(*Target, 5.f, .25f);
				Hold(*Target, 1.4f, true);
				Push(*Target, 110.f, true);
				Hurt(&Tower, *Target, Blow, 44.f * Scale);
			}
			for (Structure& Ally : Towers)
			{
				if (TideLegendsLocal::DistSq(Ally.Pos, Tower.Pos) <= Info.Radius * Info.Radius)
				{
					Ally.Hurry = std::max(Ally.Hurry, 2.2f);
				}
			}
			break;
		}
		case Urchin:
		{
			// Headmistress: blankets roads ahead of front threats with 3 giant armoured Sisters + 10 piercing spines.
			for (int RoadIdx = 0; RoadIdx < int(Roads.size()); ++RoadIdx)
			{
				if (Dry() >= 0 && RoadIdx != Dry()) continue;
				const float RoadLen = Roads[size_t(RoadIdx)].Length;
				float LeadAlong = RoadLen * .72f;
				for (Unit* Candidate : AllActive)
				{
					if (Candidate->Way == RoadIdx && Candidate->Along > LeadAlong) LeadAlong = Candidate->Along;
				}
				for (int DropIdx = 0; DropIdx < 3; ++DropIdx)
				{
					const float DropAt = std::clamp(LeadAlong + 40.f + float(DropIdx) * 48.f, Shoreline, RoadLen - 30.f);
					Lay(Tower, Item::Sister, RoadIdx, DropAt, 26.f, 56.f, 92.f * Scale, 0.f, 24, Steps * 16 + 5);
				}
			}
			std::vector<Unit*> Ranked = AllActive;
			std::sort(Ranked.begin(), Ranked.end(), [](const Unit* LeftU, const Unit* RightU) { return LeftU->Health > RightU->Health; });
			const size_t Volley = std::min<size_t>(10, Ranked.size());
			for (size_t SpineIdx = 0; SpineIdx < Volley; ++SpineIdx)
			{
				Unit& Target = *Ranked[SpineIdx];
				EffectAt(Cue::Shot, Tower.Pos, Target.Pos, Urchin, .28f);
				Target.Armour = 0.f;
				Chill(Target, 3.5f, .50f);
				Hurt(&Tower, Target, Spine, (Target.Boss() || Target.Is(Large) ? 135.f : 76.f) * Scale);
			}
			break;
		}
		case Crab:
		{
			// Grand Landlord: crushes top 4 highest-health foes anywhere with giant claw + rent percentage bite.
			std::vector<Unit*> Ranked = AllActive;
			std::sort(Ranked.begin(), Ranked.end(), [](const Unit* LeftU, const Unit* RightU)
			{
				return LeftU->Boss() != RightU->Boss() ? LeftU->Boss() : LeftU->Health > RightU->Health;
			});
			const size_t PinchCount = std::min<size_t>(4, Ranked.size());
			bool bCollectedRent = false;
			for (size_t PinchIdx = 0; PinchIdx < PinchCount; ++PinchIdx)
			{
				Unit& Target = *Ranked[PinchIdx];
				const Point PinchPos = Target.Pos;
				EffectAt(Cue::Blast, Tower.Pos, PinchPos, Crab, .5f, 95.f);
				const float RentShare = Target.Boss() ? std::min(Target.Max * .045f, 140.f * Scale) : std::min(Target.Max * .14f, 120.f * Scale);
				const float PinchHit = (Target.Boss() ? 145.f : 95.f) * Scale + RentShare;
				Hurt(&Tower, Target, Blow | Heat, PinchHit);
				Ignite(Tower, Target, 4.f, 18.f * Scale);
				Hold(Target, Target.Boss() ? 1.0f : 1.8f, true);
				for (Unit* SplashTarget : Near(PinchPos, 95.f))
				{
					if (SplashTarget != &Target) Hurt(&Tower, *SplashTarget, Blow, 42.f * Scale);
				}
				if (Target.Boss() && !bCollectedRent && Pay() > 0.f)
				{
					Coins += int(std::lround(10.f * Pay()));
					bCollectedRent = true;
				}
			}
			break;
		}
		case Shirt:
		{
			// World Cup XI: recruits up to 6 non-bosses onto your team with full gear + red-cards every boss.
			int Signed = 0;
			for (Unit* Target : LocalPool)
			{
				if (Signed >= 6) break;
				if (Target->Boss() || Target->Is(Stays)) continue;
				++Signed;
				EffectAt(Cue::Shot, Tower.Pos, Target->Pos, Shirt, .35f);
				Target->Side = Target->SideFull = 6.5f / float(1 + Target->Worn);
				Target->SideHit = 48.f * Scale;
				Target->Team = 1 | 2 | 4;
				Target->Burner = Tower.Id;
				Target->Beat = 0.f;
				Target->Held = 0.f;
			}
			for (Unit* Target : AllActive)
			{
				if (!Target->Boss()) continue;
				EffectAt(Cue::Blast, Tower.Pos, Target->Pos, Shirt, .5f, 95.f);
				Hold(*Target, 1.5f, true);
				Weaken(*Target, 5.f, .35f);
				Hurt(&Tower, *Target, Blow, 125.f * Scale);
			}
			break;
		}
		case Signpost:
		{
			// Motorway Network: double-decker convoy on every active road + weakens and turns back front runners.
			EffectAt(Cue::Horn, Tower.Pos, Tower.Pos, Signpost, .65f, TowerReach);
			for (int RoadIdx = 0; RoadIdx < int(Roads.size()); ++RoadIdx)
			{
				if (Dry() >= 0 && RoadIdx != Dry()) continue;
				const float RoadLen = Roads[size_t(RoadIdx)].Length;
				Lay(Tower, Item::Bus, RoadIdx, RoadLen - 15.f, 6.f, 105.f, 82.f * Scale, 410.f, 1000, Steps);
				Lay(Tower, Item::Bus, RoadIdx, RoadLen * .68f, 5.f, 105.f, 82.f * Scale, 410.f, 1000, Steps);
				Lay(Tower, Item::Bus, RoadIdx, RoadLen * .38f, 4.f, 105.f, 82.f * Scale, 410.f, 1000, Steps);
			}
			for (Unit* Target : AllActive)
			{
				if (Target->Along >= Roads[size_t(Target->Way)].Length * .50f)
				{
					Weaken(*Target, 5.f, .45f);
					Chill(*Target, 3.5f, .45f);
					Push(*Target, 240.f, true);
					Hurt(&Tower, *Target, Blow, 68.f * Scale);
				}
			}
			break;
		}
		case Bank:
		{
			// Central Bank: Wealth Tax hits strongest foes, strips armour across the island, and collects a capped tax.
			Unit* TopFoe = TideLegendsLocal::PickStrongest(AllActive);
			if (TopFoe)
			{
				EffectAt(Cue::Blast, Tower.Pos, TopFoe->Pos, Bank, .65f, 140.f);
				const float TaxShare = TopFoe->Boss() ? std::min(TopFoe->Max * .05f, 150.f * Scale) : std::min(TopFoe->Max * .22f, 130.f * Scale);
				Hurt(&Tower, *TopFoe, Heat | Blow, 120.f * Scale + TaxShare);
				for (Unit* NearFoe : Near(TopFoe->Pos, 140.f))
				{
					NearFoe->Armour = 0.f;
					Weaken(*NearFoe, 5.f, .25f);
					if (NearFoe != TopFoe) Hurt(&Tower, *NearFoe, Heat, 48.f * Scale);
				}
				if (Pay() > 0.f) Coins += int(std::lround(12.f * Pay()));
			}
			break;
		}
		default:
			break;
		}

		Grip = SavedGrip;
	}
}
