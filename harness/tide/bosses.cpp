// Measures every boss and every boss move across all levels, islands, and crew styles.
// Build: S=Game/Source/WipeoutBuggy; g++ -std=c++20 -O3 -march=native -pthread -I$S harness/tide/bosses.cpp $S/Tide{Defense,Towers,Rules,Attack,Riders,Heroes,Islands,Career,Waves,Events,Shape,Legends,Talents,MoreIslands,Maker,MakerCode,MakerPlay}.cpp -o /tmp/bosses
// Usage:
//   /tmp/bosses games [runs_per_island] [skill]      full games across all 13 islands and 4 levels (skill 1=average, 2=careful, 3=reactive)
//   /tmp/bosses signs [runs]                         controlled test of every boss move against ordinary crews on Easy/Medium/Hard/Storm
#include "TideCareer.h"
#include "TideDefense.h"
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <mutex>
#include <random>
#include <string>
#include <thread>
#include <vector>

using namespace Tide;

namespace
{
	Point Spot(const Match& Game, std::mt19937& Dice, int Trials, float Reach)
	{
		std::vector<float> Need;
		for (const Trail& R : Game.Roads)
		{
			float Cover = 1;
			for (const auto& T : Game.Towers) for (float S = 0; S < R.Length; S += 60) Cover += Distance(T.Pos, R.At(S)) < T.Reach();
			Need.push_back(1 / Cover);
		}
		Point Best;
		float Top = -1;
		for (int N = 0; N < Trials; ++N)
		{
			const Point P{ 128.f + Dice() % 1225, 178.f + Dice() % 735 };
			if (Game.Ground(P) != Site::Clear) continue;
			float Score = 0;
			for (size_t I = 0; I < Need.size(); ++I)
				for (float S = 0; S < Game.Roads[I].Length; S += 30)
					if (Distance(P, Game.Roads[I].At(S)) < Reach * .95f) Score += Need[I];
			if (Score > Top) { Top = Score; Best = P; }
		}
		return Best;
	}

	// Mirrors play.cpp's Skill 1 (average) and Skill 2 (careful), plus Skill 3 (careful + obeys boss signs).
	struct Bot
	{
		Match& Game;
		int Skill; // 1 = average, 2 = careful, 3 = careful + sign-obeying
		std::mt19937 Dice;
		unsigned Hero;
		std::vector<int> Path;

		int Main(const Structure& T)
		{
			while (Path.size() <= T.Id) Path.push_back(int(Dice() % 2));
			return Path[T.Id];
		}
		int Choose()
		{
			const int Count = int(Game.Towers.size());
			const int First[] = { Cannon, Zap, Ice, Light };
			if ((Skill >= 2 ? Count < 4 : Count < 2)) return First[Count];
			for (int I = 0; I < 9; ++I)
			{
				const int Type = int(Dice() % Kinds);
				int Alike = 0;
				for (const auto& T : Game.Towers) Alike += T.Has(Type);
				if (Alike >= (Skill >= 2 && (Type == Bank || Type == Volume) ? 1 : 2) || (Type == Bank && (Skill < 2 || Game.Wave > Game.Last() / 2)) || (Type == Volume && Count < 5)) continue;
				return Type;
			}
			return Cannon;
		}
		void Shop()
		{
			const int Most = 4 + Game.Wave / (Skill >= 2 ? 4 : 3);
			for (int I = 0; I < 90; ++I)
			{
				const int Count = int(Game.Towers.size());
				if (Game.Hired() < 0)
				{
					const int Star = int(Hero % Heroes);
					if (Game.Hire(Star, Spot(Game, Dice, Skill >= 2 ? 70 : 24, Cast[Star].Reach)) < 0) return;
					continue;
				}
				if (Count < Most)
				{
					const int Type = Choose();
					if (!Game.Afford(Kits[Type].Cost)) return;
					if (Game.Build(Type, Spot(Game, Dice, Skill >= 2 ? 70 : 24, Kits[Type].Reach)) < 0) return;
					continue;
				}
				if (Skill >= 2 && Game.Afford(MergeCost + 400))
				{
					bool bMade = false;
					for (int A = 0; A < Count && !bMade; ++A)
						for (int B = 0; B < Count && !bMade; ++B)
							bMade = Game.RecipeFor(A, B) >= 0 && Game.Fuse(A, B) >= 0;
					if (bMade) continue;
				}
				int Best = -1, Way = 0, Low = 1 << 30;
				for (int J = 0; J < Count; ++J) for (int P = 0; P < 2; ++P)
				{
					const Structure& T = Game.Towers[J];
					const Offer O = T.Next(P);
					if (O.Locked || !O.Price) continue;
					if (T.Merge < 0 && P != Main(T) && (P ? T.A : T.B) < 3) continue;
					const int Rank = Skill >= 2 ? O.Price : O.Price + int(Dice() % 300);
					if (Rank < Low) { Low = Rank; Best = J; Way = P; }
				}
				if (Best < 0 || !Game.Afford(Game.Towers[Best].Next(Way).Price) || !Game.Upgrade(Best, Way)) return;
			}
		}
		void Act()
		{
			const int H = Game.Hired();
			// Skill 3: actively obey boss signs (free packed towers, ram winding-up bosses, pop abilities/backwash on windup).
			if (Skill >= 3 && H >= 0)
			{
				const Unit* Winding = nullptr;
				for (const Unit& U : Game.Pack)
					if (U.Boss() && U.Plan > 0 && U.Wind > 0 && U.GritFull < 1e8f && !U.Aloft() && U.Under <= 0)
					{ Winding = &U; break; }
				const Structure* Packed = nullptr;
				for (const Structure& T : Game.Towers) if (T.bPacked) { Packed = &T; break; }
				if (Winding)
				{
					const Point To = Winding->Pos, From = Game.Towers[H].Pos;
					if (!Game.Towers[H].bDrives || Distance(Game.Towers[H].Goto, To) > 130)
					{
						const float D = std::max(1.f, Distance(To, From));
						if (!Game.Go(To + (To - From) * (90 / D))) Game.Go(To);
					}
					if (Game.Charge >= Game.SeaAt()) Game.Ring();
					for (int I = 0; I < int(Game.Towers.size()); ++I)
						for (int Slot = 0; Slot < 2; ++Slot)
							if (Game.Ability(I, Slot) && (Slot ? Game.Towers[I].Again : Game.Towers[I].Ready) <= 0)
								Game.Use(I, Slot);
				}
				else if (Packed && (!Game.Towers[H].bDrives || Distance(Game.Towers[H].Goto, Packed->Pos) > 90))
				{
					Game.Go(Packed->Pos);
				}
			}
			if (Game.Pack.size() >= 8 && Game.Charge >= Game.SeaAt()) Game.Ring();
			if (Skill >= 2 && H >= 0 && !Game.Towers[H].bDrives)
			{
				const Unit* First = nullptr;
				for (const Unit& U : Game.Pack) if (!U.Away() && !U.Aloft() && (!First || U.Along > First->Along)) First = &U;
				if (First)
				{
					const Point To = First->Pos, From = Game.Towers[H].Pos;
					const float D = std::max(1.f, Distance(To, From));
					if (!Game.Go(To + (To - From) * (80 / D))) Game.Go(To);
				}
			}
			for (int I = 0; I < int(Game.Towers.size()); ++I) for (int Slot = 0; Slot < 2; ++Slot)
			{
				const Structure& T = Game.Towers[I];
				if (!Game.Ability(I, Slot) || (Slot ? T.Again : T.Ready) > 0) continue;
				int Close = 0;
				for (const Unit& U : Game.Pack) if (Distance(U.Pos, T.Pos) < std::max(200.f, std::min(400.f, T.Reach()))) Close += U.Boss() ? 6 : 1;
				if (Close >= (Skill >= 2 ? 5 : 1)) Game.Use(I, Slot);
			}
		}
	};

	struct MoveStat
	{
		int Started = 0;
		int Broke = 0;
		int Landed = 0;
		int DiedDuring = 0;
		int ZeroEffect = 0;      // Landed with no observable effect (0 dazed, 0 traps blown, 0 ring/surfers, 0 jump, etc.)
		int TowersHit = 0;       // Total towers dazed or packed by Land
		int ExtraCount = 0;      // Traps blown (Flap), surfers eaten (Inhale), eggs/kids spawned
		double JumpSum = 0;      // Road px gained on jump/charge/swoop/dive/hop
		double GritShareSum = 0; // Share of Grit dealt before landing (for landed moves)
		int GritLandCount = 0;
		double SoftDuringWarn = 0;
		int BrokeByFan = 0;
		int PackedFreed = 0;
		int PackedTimedOut = 0;
	};

	struct BossStat
	{
		int Seen = 0;
		int Killed = 0;
		int Leaked = 0;
		int WavesLost = 0;
		double LiveSec = 0;
		double MaxShare = 0;
		double GritAvg = 0;
		double MaxHpAvg = 0;
		int ThermidorFlipped = 0;
		int ThermidorFlippedDuringWind = 0;
		int BrendaEggs = 0;
	};

	struct TrackUnit
	{
		int Type = 0;
		int Plan = 0;
		float AlongBefore = 0;
		float GritFull = 0;
		float GritLast = 0;
		float SoftLast = 0;
		float MaxHp = 0;
		float FarShare = 0;
		float Age = 0;
		float TiltLast = 0;
		int RingBefore = 0;
		bool Counted = false;
	};

	void RunGames(int RunsPerMap, int Skill)
	{
		// Stats per [Level][Move] and [Level][BossIndex]
		constexpr int NumBosses = King - Van + 1;
		MoveStat MStats[Levels][Moves];
		BossStat BStats[Levels][NumBosses];
		std::mutex Lock;

		WaveAt(1, 0);
		struct JobItem { int Map, Level, Seed; };
		std::vector<JobItem> Jobs;
		for (int L = 0; L < Levels; ++L)
			for (int M = 0; M < Maps; ++M)
				for (int R = 0; R < RunsPerMap; ++R)
					Jobs.push_back({ M, L, 8119 + R });

		std::atomic<size_t> Next{ 0 };
		std::vector<std::thread> Crew;
		for (unsigned N = 0; N < std::max(1u, std::thread::hardware_concurrency()); ++N)
		{
			Crew.emplace_back([&]
			{
				MoveStat LocalM[Levels][Moves];
				BossStat LocalB[Levels][NumBosses];
				for (size_t J; (J = Next++) < Jobs.size();)
				{
					const JobItem& It = Jobs[J];
					Match Game;
					Game.Begin(It.Map, It.Level);
					Bot P{ Game, Skill, std::mt19937(unsigned(It.Seed)), unsigned(It.Seed), {} };
					while (!Game.Finished())
					{
						P.Shop();
						if (Game.Choosing())
						{
							constexpr Prize Best[] = { Prize::Overtime, Prize::Heavy, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Piggy, Prize::Tips, Prize::Arms, Prize::Sale, Prize::Bosses, Prize::Lives, Prize::Frost, Prize::Crates, Prize::Sea, Prize::Glue, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit, Prize::Bumper };
							int At = Game.Wave / PrizeEvery % 3;
							if (Skill >= 2) for (const Prize B : Best) { const int I = Game.Three[0] == int(B) ? 0 : Game.Three[1] == int(B) ? 1 : Game.Three[2] == int(B) ? 2 : -1; if (I >= 0) { At = I; break; } }
							Game.Take(At);
						}
						Game.Send();
						int Frames = 0;
						std::vector<std::pair<unsigned, TrackUnit>> Track;
						auto FindTrack = [&](unsigned Id) -> TrackUnit&
						{
							for (auto& Kv : Track) if (Kv.first == Id) return Kv.second;
							Track.push_back({ Id, TrackUnit{} });
							return Track.back().second;
						};
						std::vector<std::pair<unsigned, float>> PreAsleep;
						std::vector<std::pair<unsigned, bool>> PrePacked;
						std::vector<unsigned> AliveIds;
						while (Game.State == Phase::Running)
						{
							if (++Frames % 15 == 0) P.Act();
							bool AnyBoss = !Track.empty();
							if (!AnyBoss) for (const Unit& U : Game.Pack) if (U.Boss()) { AnyBoss = true; break; }
							bool AnyPacked = false;
							for (const Structure& T : Game.Towers) if (T.bPacked) { AnyPacked = true; break; }
							if (!AnyBoss && !AnyPacked)
							{
								Game.Advance(1. / 30.);
								if (Frames > 30 * 400) break;
								continue;
							}
							int PreTraps = 0, PreEggs = 0;
							for (const Thing& X : Game.Things) PreTraps += (X.Pace == 0 && X.What != Item::Butter && X.What != Item::Swell);
							for (const Unit& U : Game.Pack) PreEggs += (U.Type == Egg);
							PreAsleep.clear(); PrePacked.clear();
							for (const Structure& T : Game.Towers) { PreAsleep.push_back({ T.Id, T.Asleep }); PrePacked.push_back({ T.Id, T.bPacked }); }
							auto WasAsleep = [&](unsigned Id) { for (const auto& P : PreAsleep) if (P.first == Id) return P.second; return 0.f; };
							auto WasPack = [&](unsigned Id) { for (const auto& P : PrePacked) if (P.first == Id) return P.second; return false; };

							for (const Unit& U : Game.Pack)
							{
								if (!U.Boss()) continue;
								auto& Tr = FindTrack(U.Id);
								if (!Tr.Counted)
								{
									Tr.Counted = true;
									Tr.Type = U.Type;
									Tr.MaxHp = U.Max;
									auto& BS = LocalB[It.Level][U.Type - Van];
									++BS.Seen;
									BS.MaxHpAvg += U.Max;
									BS.GritAvg += U.Max * .085f;
								}
								Tr.AlongBefore = U.Along;
								Tr.GritLast = U.Grit;
								Tr.SoftLast = U.Soft;
								Tr.TiltLast = U.Tilt;
								Tr.RingBefore = U.Ring;
								Tr.FarShare = std::max(Tr.FarShare, U.Along / Game.Roads[U.Way].Length);
								Tr.Age = U.Age;
							}

							const size_t FxBefore = Game.Effects.size();
							Game.Advance(1. / 30.);

							for (const Structure& T : Game.Towers)
							{
								if (WasPack(T.Id) && !T.bPacked)
								{
									bool bFreed = false;
									for (size_t I = FxBefore; I < Game.Effects.size(); ++I)
										if (Game.Effects[I].What == Cue::Freed && Distance(Game.Effects[I].From, T.Pos) < 5) bFreed = true;
									if (bFreed) ++LocalM[It.Level][Packing].PackedFreed;
									else ++LocalM[It.Level][Packing].PackedTimedOut;
								}
							}

							int PostTraps = 0, PostEggs = 0;
							for (const Thing& X : Game.Things) PostTraps += (X.Pace == 0 && X.What != Item::Butter && X.What != Item::Swell);
							for (const Unit& U : Game.Pack) PostEggs += (U.Type == Egg);
							if (PostEggs > PreEggs)
							{
								for (const Unit& U : Game.Pack) if (U.Type == Brenda) { LocalB[It.Level][Brenda - Van].BrendaEggs += (PostEggs - PreEggs); break; }
							}

							int NewlyDazed = 0, NewlyPacked = 0;
							for (const Structure& T : Game.Towers)
							{
								if (WasAsleep(T.Id) <= 0 && T.Asleep > 0 && !T.bPacked) ++NewlyDazed;
								if (!WasPack(T.Id) && T.bPacked) ++NewlyPacked;
							}

							AliveIds.clear();
							for (const Unit& U : Game.Pack)
							{
								if (!U.Boss()) continue;
								AliveIds.push_back(U.Id);
								auto& Tr = FindTrack(U.Id);
								if (U.Type == Thermidor && Tr.TiltLast > 0 && U.Tilt == 0 && U.Soft >= 2.8f && U.Held >= 2.8f)
								{
									++LocalB[It.Level][Thermidor - Van].ThermidorFlipped;
									if (U.Plan > 0) ++LocalB[It.Level][Thermidor - Van].ThermidorFlippedDuringWind;
								}
								if (Tr.Plan == 0 && U.Plan > 0)
								{
									Tr.Plan = U.Plan;
									Tr.GritFull = U.GritFull;
									Tr.GritLast = U.Grit;
									++LocalM[It.Level][U.Plan].Started;
									if (U.Soft > 0) LocalM[It.Level][U.Plan].SoftDuringWarn += 1;
								}
								else if (Tr.Plan > 0 && U.Plan == 0)
								{
									const int Mv = Tr.Plan;
									bool bBroke = false, bLanded = false;
									for (size_t I = 0; I < Game.Effects.size(); ++I)
									{
										const auto& E = Game.Effects[I];
										if (E.Total - E.Life > .04f) continue;
										if (E.What == Cue::Broke && E.Type == U.Type) bBroke = true;
										if (E.What == Cue::Land && E.Type == U.Type) bLanded = true;
									}
									auto& MS = LocalM[It.Level][Mv];
									if (bBroke)
									{
										++MS.Broke;
										if (Mv == Swoop && U.Low > 0) ++MS.BrokeByFan;
									}
									else if (bLanded)
									{
										++MS.Landed;
										if (Tr.GritFull > 0 && Tr.GritFull < 1e8f)
										{
											MS.GritShareSum += std::clamp((Tr.GritFull - Tr.GritLast) / Tr.GritFull, 0.f, 1.f);
											++MS.GritLandCount;
										}
										const float Jump = std::max(0.f, U.Along - Tr.AlongBefore);
										MS.JumpSum += Jump;
										bool bZero = false;
										if (Mv == Barge || Mv == Dive || Mv == Smash || Mv == Snip || Mv == Hop || Mv == Midnight)
										{
											MS.TowersHit += NewlyDazed;
											if (NewlyDazed == 0 && (Mv == Smash || Mv == Snip)) bZero = true;
											if (NewlyDazed == 0 && Jump < 5 && (Mv == Barge || Mv == Dive || Mv == Hop)) bZero = true;
										}
										else if (Mv == Packing)
										{
											MS.TowersHit += NewlyPacked;
											if (NewlyPacked == 0) bZero = true;
										}
										else if (Mv == Flap)
										{
											const int Blown = std::max(0, PreTraps - PostTraps);
											MS.ExtraCount += Blown;
											if (Blown == 0) bZero = true;
										}
										else if (Mv == Inhale)
										{
											const int Gained = std::max(0, U.Ring - Tr.RingBefore);
											MS.ExtraCount += Gained;
											if (Gained == 0) bZero = true;
										}
										else if (Mv == Swoop)
										{
											if (Jump < 5) bZero = true;
										}
										if (bZero) ++MS.ZeroEffect;
									}
									Tr.Plan = 0;
								}
							}
							for (auto ItT = Track.begin(); ItT != Track.end();)
							{
								if (std::find(AliveIds.begin(), AliveIds.end(), ItT->first) == AliveIds.end())
								{
									const auto& Tr = ItT->second;
									auto& BS = LocalB[It.Level][Tr.Type - Van];
									BS.LiveSec += Tr.Age;
									BS.MaxShare += Tr.FarShare;
									if (Tr.FarShare > .98f) ++BS.Leaked; else ++BS.Killed;
									if (Tr.Plan > 0) ++LocalM[It.Level][Tr.Plan].DiedDuring;
									ItT = Track.erase(ItT);
								}
								else ++ItT;
							}
							if (Frames > 30 * 400) break;
						}
						// Any bosses still alive when wave ended (i.e. game lost)
						for (const auto& [Id, Tr] : Track)
						{
							auto& BS = LocalB[It.Level][Tr.Type - Van];
							++BS.WavesLost;
							BS.LiveSec += Tr.Age;
							BS.MaxShare += Tr.FarShare;
						}
					}
				}
				std::lock_guard<std::mutex> G(Lock);
				for (int L = 0; L < Levels; ++L)
				{
					for (int M = 0; M < Moves; ++M)
					{
						auto& A = MStats[L][M]; const auto& B = LocalM[L][M];
						A.Started += B.Started; A.Broke += B.Broke; A.Landed += B.Landed; A.DiedDuring += B.DiedDuring;
						A.ZeroEffect += B.ZeroEffect; A.TowersHit += B.TowersHit; A.ExtraCount += B.ExtraCount;
						A.JumpSum += B.JumpSum; A.GritShareSum += B.GritShareSum; A.GritLandCount += B.GritLandCount;
						A.SoftDuringWarn += B.SoftDuringWarn; A.BrokeByFan += B.BrokeByFan;
						A.PackedFreed += B.PackedFreed; A.PackedTimedOut += B.PackedTimedOut;
					}
					for (int B = 0; B < NumBosses; ++B)
					{
						auto& A = BStats[L][B]; const auto& X = LocalB[L][B];
						A.Seen += X.Seen; A.Killed += X.Killed; A.Leaked += X.Leaked; A.WavesLost += X.WavesLost;
						A.LiveSec += X.LiveSec; A.MaxShare += X.MaxShare; A.GritAvg += X.GritAvg; A.MaxHpAvg += X.MaxHpAvg;
						A.ThermidorFlipped += X.ThermidorFlipped; A.ThermidorFlippedDuringWind += X.ThermidorFlippedDuringWind;
						A.BrendaEggs += X.BrendaEggs;
					}
				}
			});
		}
		for (auto& T : Crew) T.join();

		const char* LvlNames[Levels] = { "Easy", "Medium", "Hard", "Storm" };
		std::printf("\n=== FULL GAMES BOSS AUDIT (runs/map=%d, maps=%d, skill=%d) ===\n", RunsPerMap, Maps, Skill);
		for (int L = 0; L < Levels; ++L)
		{
			std::printf("\n--- LEVEL: %s ---\n", LvlNames[L]);
			std::printf("%-16s %5s %5s %5s %5s %7s %7s %6s %6s\n", "Boss", "Seen", "Kill", "Leak", "Lost", "AvgHP", "Grit", "Sec", "Far%");
			for (int B = 0; B < NumBosses; ++B)
			{
				const auto& S = BStats[L][B];
				if (!S.Seen) continue;
				std::printf("%-16s %5d %5d %5d %5d %7.0f %7.0f %6.1f %5.0f%%",
					Visitors[Van + B].Name, S.Seen, S.Killed, S.Leaked, S.WavesLost,
					S.MaxHpAvg / S.Seen, S.GritAvg / S.Seen, S.LiveSec / S.Seen, 100.0 * S.MaxShare / S.Seen);
				if (Van + B == Thermidor) std::printf("  [flipped=%d, duringWind=%d]", S.ThermidorFlipped, S.ThermidorFlippedDuringWind);
				if (Van + B == Brenda) std::printf("  [eggs=%.1f/boss]", double(S.BrendaEggs) / S.Seen);
				std::puts("");
			}
			std::printf("\n%-14s %6s %6s %6s %6s %6s %7s %7s %7s %7s\n",
				"Move", "Start", "Broke", "Brk%", "Land", "Died", "Zero%", "Tw/Lnd", "Grit%", "Extra");
			for (int M = 1; M < Moves; ++M)
			{
				const auto& S = MStats[L][M];
				if (!S.Started) { std::printf("%-14s %6d  (NEVER TRIGGERED)\n", Stunts[M].Name, 0); continue; }
				const int Resolved = S.Broke + S.Landed;
				const double BrkPct = Resolved ? 100.0 * S.Broke / Resolved : 0;
				const double ZeroPct = S.Landed ? 100.0 * S.ZeroEffect / S.Landed : 0;
				const double TwPer = S.Landed ? double(S.TowersHit) / S.Landed : 0;
				const double GritPct = S.GritLandCount ? 100.0 * S.GritShareSum / S.GritLandCount : 0;
				std::printf("%-14s %6d %6d %5.1f%% %6d %6d %6.1f%% %7.2f %6.1f%%",
					Stunts[M].Name, S.Started, S.Broke, BrkPct, S.Landed, S.DiedDuring, ZeroPct, TwPer, GritPct);
				if (M == Doors) std::printf("  softAtWarn=%.0f%%", 100.0 * S.SoftDuringWarn / S.Started);
				if (M == Swoop) std::printf("  byFan=%d avgJump=%.0f", S.BrokeByFan, S.Landed ? S.JumpSum / S.Landed : 0.0);
				if (M == Dive || M == Barge || M == Hop) std::printf("  avgJump=%.0f", S.Landed ? S.JumpSum / S.Landed : 0.0);
				if (M == Flap) std::printf("  traps/land=%.2f", S.Landed ? double(S.ExtraCount) / S.Landed : 0.0);
				if (M == Inhale) std::printf("  ring+/land=%.1f", S.Landed ? double(S.ExtraCount) / S.Landed : 0.0);
				if (M == Packing) std::printf("  freed=%d timeout=%d", S.PackedFreed, S.PackedTimedOut);
				std::puts("");
			}
		}
	}

	// Controlled probe: realistic mid-game crew at each boss's natural wave on each level.
	// Compares: (A) ordinary fire only (parked car), (B) + car ram during windup, (C) + Backwash during windup, (D) + 1 ability during windup, (E) + Fan for Kite Captain.
	void RunSigns(int Runs)
	{
		struct Case { int Boss; int Map; int Wave; int MaxLvl; };
		// Natural first-appearance waves (or typical wave) for all 10 bosses
		const Case Cases[] = {
			{ Van,       0, 10, 3 }, // Easy..Storm wave 10
			{ Captain,   0, 20, 3 }, // Easy..Storm wave 20
			{ Shark,     1, 20, 3 }, // Easy..Storm wave 20
			{ Giant,     3, 20, 3 }, // Easy..Storm wave 20
			{ Thermidor, 0, 30, 3 }, // Medium..Storm wave 30
			{ Brenda,    2, 20, 3 }, // Easy..Storm wave 20
			{ Baggage,   2, 30, 3 }, // Medium..Storm wave 30
			{ Klaus,     1, 30, 3 }, // Medium..Storm wave 30
			{ Gouda,     6, 30, 3 }, // Medium..Storm wave 30
			{ King,      0, 40, 3 }, // Hard wave 40, Storm wave 50 (we test 40 on Hard, 50 on Storm, 30 on Throne Medium)
		};
		const char* LvlNames[Levels] = { "Easy", "Medium", "Hard", "Storm" };
		std::printf("\n=== CONTROLLED SIGN COUNTER PROBE (runs=%d per boss/level/mode) ===\n", Runs);
		std::printf("Modes: Fire=ordinary crew (Skill 1) passive; +Ram=car rams on Warn; +Sea=Backwash on Warn; +Abil=ability on Warn; +Fan=adds Fan 0/3\n\n");

		struct JobSign { int CaseIdx, Level, Wave, Map; };
		std::vector<JobSign> Jobs;
		for (int Ci = 0; Ci < int(std::size(Cases)); ++Ci)
		{
			const auto& C = Cases[Ci];
			for (int L = 0; L <= C.MaxLvl; ++L)
			{
				const int W = (C.Boss == King) ? (L == 0 ? 30 : L == 1 ? 30 : L == 2 ? 40 : 50) : C.Wave;
				const int Map = (C.Boss == King && L <= 1) ? Throne : C.Map;
				if (W > WavesOn(Map, L)) continue;
				Jobs.push_back({ Ci, L, W, Map });
			}
		}
		std::vector<std::string> Lines(Jobs.size());
		WaveAt(1, 0);
		std::atomic<size_t> Next{ 0 };
		std::vector<std::thread> Crew;
		for (unsigned N = 0; N < std::max(1u, std::thread::hardware_concurrency()); ++N)
		{
			Crew.emplace_back([&]
			{
				for (size_t Ji; (Ji = Next++) < Jobs.size();)
				{
					const auto& J = Jobs[Ji];
					const auto& C = Cases[J.CaseIdx];
					const int L = J.Level, W = J.Wave, Map = J.Map;
					const int Modes = (C.Boss == Captain) ? 5 : 4;
					const char* MNames[5] = { "Fire", "+Ram", "+Sea", "+Abil", "+Fan" };
					char Buf[2048];
					int Pos = std::snprintf(Buf, sizeof(Buf), "%-15s %-6s W%02d (map %2d):", Visitors[C.Boss].Name, LvlNames[L], W, Map);

					for (int Mode = 0; Mode < Modes; ++Mode)
					{
						std::map<int, std::pair<int, int>> Res;
						double AvgGritPct = 0; int GritN = 0;
						for (int R = 0; R < Runs; ++R)
						{
							Rules Safe; Safe.Invincible = true;
							Match Game; Game.Tune = Safe; Game.Begin(Map, L);
							Bot P{ Game, 1, std::mt19937(unsigned(1001 + R)), unsigned(1001 + R), {} };
							for (int Cur = 0; Cur < W - 1; ++Cur)
							{
								P.Shop();
								if (Game.Choosing()) Game.Take(Game.Wave / PrizeEvery % 3);
								Game.Send();
								int F = 0;
								while (Game.State == Phase::Running && ++F < 30 * 300) { if (F % 15 == 0) P.Act(); Game.Advance(1. / 30.); }
							}
							P.Shop();
							if (Mode == 4)
							{
								Game.Coins += 2000;
								const Point FP = Spot(Game, P.Dice, 60, Kits[Fan].Reach);
								const int Fi = Game.Build(Fan, FP);
								if (Fi >= 0) { Game.Upgrade(Fi, 1); Game.Upgrade(Fi, 1); Game.Upgrade(Fi, 1); }
							}
							Game.Send();
							int LastPlan = 0; float GritFull = 0, GritLast = 0;
							bool UsedCounter = false;
							for (int F = 0; F < 30 * 180 && Game.State == Phase::Running; ++F)
							{
								Unit* B = nullptr;
								for (Unit& U : Game.Pack) if (U.Type == C.Boss) { B = &U; break; }
								if (B)
								{
									if (LastPlan == 0 && B->Plan > 0)
									{
										LastPlan = B->Plan; GritFull = B->GritFull; GritLast = B->Grit; UsedCounter = false;
									}
									if (B->Plan > 0 && B->GritFull < 1e8f && !UsedCounter)
									{
										if (Mode == 1)
										{
											const int H = Game.Hired();
											if (H >= 0 && !B->Aloft())
											{
												const Trail& Rd = Game.Roads[B->Way];
												// Approach from ahead along road (typical head-on ram)
												const Point Start = Rd.At(std::min(Rd.Length - 10.f, B->Along + 100));
												const Point End = Rd.At(std::max(10.f, B->Along - 100));
												Game.Towers[H].Pos = Start;
												Game.Towers[H].Heading = std::atan2(End.Y - Start.Y, End.X - Start.X);
												Game.Towers[H].Pace = DriveFast;
												Game.Towers[H].bDrives = true;
												Game.Towers[H].Turns = { End };
												Game.Towers[H].Goto = End;
												UsedCounter = true;
											}
										}
										else if (Mode == 2)
										{
											Game.Charge = Game.SeaAt();
											Game.Ring();
											UsedCounter = true;
										}
										else if (Mode == 3)
										{
											for (int I = 0; I < int(Game.Towers.size()); ++I)
												for (int Slot = 0; Slot < 2; ++Slot)
													if (Game.Ability(I, Slot)) { (Slot ? Game.Towers[I].Again : Game.Towers[I].Ready) = 0; Game.Use(I, Slot); UsedCounter = true; break; }
										}
									}
									if (B->Plan > 0) GritLast = B->Grit;
								}
								Game.Advance(1. / 30.);
								B = nullptr;
								for (Unit& U : Game.Pack) if (U.Type == C.Boss) { B = &U; break; }
								if (LastPlan > 0 && (!B || B->Plan == 0))
								{
									bool bBroke = false, bLanded = false;
									for (const auto& E : Game.Effects)
									{
										if (E.Total - E.Life > .04f) continue;
										if (E.What == Cue::Broke && E.Type == C.Boss) bBroke = true;
										if (E.What == Cue::Land && E.Type == C.Boss) bLanded = true;
									}
									if (bBroke || bLanded)
									{
										auto& Slot = Res[LastPlan];
										if (bBroke) ++Slot.first;
										++Slot.second;
										if (bLanded && GritFull > 0 && GritFull < 1e8f) { AvgGritPct += std::clamp((GritFull - GritLast) / GritFull, 0.f, 1.f); ++GritN; }
									}
									LastPlan = 0;
								}
							}
						}
						Pos += std::snprintf(Buf + Pos, sizeof(Buf) - size_t(Pos), "  %s=[", MNames[Mode]);
						bool First = true;
						for (const auto& [Mv, Pair] : Res)
						{
							if (Mv == Doors || Mv == Dive) continue;
							if (!First) Pos += std::snprintf(Buf + Pos, sizeof(Buf) - size_t(Pos), " ");
							First = false;
							Pos += std::snprintf(Buf + Pos, sizeof(Buf) - size_t(Pos), "%s:%d/%d", Stunts[Mv].Name, Pair.first, Pair.second);
						}
						if (GritN) Pos += std::snprintf(Buf + Pos, sizeof(Buf) - size_t(Pos), " g:%.0f%%", 100.0 * AvgGritPct / GritN);
						Pos += std::snprintf(Buf + Pos, sizeof(Buf) - size_t(Pos), "]");
					}
					Lines[Ji] = Buf;
				}
			});
		}
		for (auto& T : Crew) T.join();
		for (const auto& Ln : Lines) std::puts(Ln.c_str());
	}
	// Detailed root-cause breakdown for specific boss moves across all 13 islands and 4 levels.
	void RunDetail(int RunsPerMap)
	{
		struct Detail
		{
			int SmashLand = 0, SmashHit = 0, SmashNoTowerInWide = 0, SmashAllSteady = 0, SmashDecoy = 0, SmashAlreadyAsleep = 0;
			int SnipLand = 0, SnipHit = 0, SnipAllSteady = 0, SnipDecoy = 0, SnipAlreadyAsleep = 0, SnipOutRange = 0;
			int DiveStart = 0, DiveHadTarget = 0, DiveLand = 0, DiveHit = 0, DiveTargetTooFar = 0, DiveDecoy = 0, DiveSteady = 0;
			int PackLand = 0, PackPacked = 0, PackSteady = 0, PackDecoy = 0, PackSold = 0;
			int PackS3Freed = 0, PackS3Timeout = 0, PackS3TimeoutWhileWinding = 0, PackS3TimeoutUnreachable = 0;
			int SwellSpawned = 0, SwellDazed = 0;
			int ButterSpawned = 0, ButterSurferTicks = 0;
			int KlausSeen = 0, KlausDiedBeforeMid = 0, KlausStrikeBroke = 0, KlausStrikeLand = 0, KlausMidStart = 0;
			int GoudaWastedTurn = 0, GoudaHop = 0, GoudaInhale = 0;
			int FanInRangeSwoops = 0, FanInRangeBroke = 0, FanInRangeGroundedBefore = 0;
		};

		Detail Tot[Levels];
		std::mutex Lock;
		WaveAt(1, 0);
		struct Job { int Map, Level, Seed; };
		std::vector<Job> Jobs;
		for (int L = 0; L < Levels; ++L)
			for (int M = 0; M < Maps; ++M)
				for (int R = 0; R < RunsPerMap; ++R)
					Jobs.push_back({ M, L, 8119 + R });

		std::atomic<size_t> Next{ 0 };
		std::vector<std::thread> Crew;
		for (unsigned N = 0; N < std::max(1u, std::thread::hardware_concurrency()); ++N)
		{
			Crew.emplace_back([&]
			{
				Detail Loc[Levels];
				for (size_t Ji; (Ji = Next++) < Jobs.size();)
				{
					const auto& It = Jobs[Ji];
					auto& D = Loc[It.Level];
					for (int Skill : { 1, 3 })
					{
						Match Game;
						Game.Begin(It.Map, It.Level);
						Bot P{ Game, Skill, std::mt19937(unsigned(It.Seed)), unsigned(It.Seed), {} };
						while (!Game.Finished())
						{
							P.Shop();
							if (Game.Choosing())
							{
								constexpr Prize Best[] = { Prize::Overtime, Prize::Heavy, Prize::Neighbours, Prize::Ice, Prize::Domino, Prize::Straw, Prize::Piggy, Prize::Tips, Prize::Arms, Prize::Sale, Prize::Bosses, Prize::Lives, Prize::Frost, Prize::Crates, Prize::Sea, Prize::Glue, Prize::Wanted, Prize::Applause, Prize::Echo, Prize::Breath, Prize::Starter, Prize::Lonely, Prize::Pit, Prize::Bumper };
								int At = Game.Wave / PrizeEvery % 3;
								if (Skill >= 2) for (const Prize B : Best) { const int I = Game.Three[0] == int(B) ? 0 : Game.Three[1] == int(B) ? 1 : Game.Three[2] == int(B) ? 2 : -1; if (I >= 0) { At = I; break; } }
								Game.Take(At);
							}
							Game.Send();
							int Frames = 0;
							std::vector<std::pair<unsigned, int>> LastPlan;
							std::vector<std::pair<unsigned, Point>> LastMark;
							std::vector<std::pair<unsigned, float>> LastWide;
							std::vector<std::pair<unsigned, int>> LastDid;
							std::vector<std::pair<unsigned, float>> LastTrick;
							std::vector<std::pair<unsigned, bool>> SeenKlaus;
							std::vector<std::pair<unsigned, bool>> KlausHitMid;
							auto GetInt = [](auto& V, unsigned Id, int Def = 0) -> int& { for (auto& Kv : V) if (Kv.first == Id) return Kv.second; V.push_back({ Id, Def }); return V.back().second; };
							auto GetPt = [](auto& V, unsigned Id) -> Point& { for (auto& Kv : V) if (Kv.first == Id) return Kv.second; V.push_back({ Id, Point{} }); return V.back().second; };
							auto GetF = [](auto& V, unsigned Id) -> float& { for (auto& Kv : V) if (Kv.first == Id) return Kv.second; V.push_back({ Id, 0.f }); return V.back().second; };
							auto GetB = [](auto& V, unsigned Id) -> bool& { for (auto& Kv : V) if (Kv.first == Id) return Kv.second; V.push_back({ Id, false }); return V.back().second; };

							while (Game.State == Phase::Running && ++Frames < 30 * 400)
							{
								if (Frames % 15 == 0) P.Act();
								bool AnyBoss = false, AnyPacked = false, AnySwell = false, AnyButter = false;
								for (const Unit& U : Game.Pack) if (U.Boss()) { AnyBoss = true; break; }
								for (const Structure& T : Game.Towers) if (T.bPacked) { AnyPacked = true; break; }
								for (const Thing& X : Game.Things) { if (X.What == Item::Swell) AnySwell = true; if (X.What == Item::Butter) AnyButter = true; }
								if (!AnyBoss && !AnyPacked && !AnySwell && !AnyButter)
								{
									Game.Advance(1. / 30.);
									continue;
								}

								std::vector<std::pair<unsigned, float>> PreAsleep;
								std::vector<std::pair<unsigned, bool>> PrePacked;
								std::vector<std::pair<unsigned, bool>> PreSteady;
								for (const Structure& T : Game.Towers) { PreAsleep.push_back({ T.Id, T.Asleep }); PrePacked.push_back({ T.Id, T.bPacked }); PreSteady.push_back({ T.Id, T.Steady }); }
								auto WasAsleep = [&](unsigned Id) { for (const auto& X : PreAsleep) if (X.first == Id) return X.second; return 0.f; };
								auto WasPack = [&](unsigned Id) { for (const auto& X : PrePacked) if (X.first == Id) return X.second; return false; };
								auto WasSteady = [&](unsigned Id) { for (const auto& X : PreSteady) if (X.first == Id) return X.second; return false; };
								int PreSwell = 0, PreButter = 0;
								for (const Thing& X : Game.Things) { PreSwell += (X.What == Item::Swell); PreButter += (X.What == Item::Butter); }

								bool AnyWindingNow = false;
								for (const Unit& U : Game.Pack)
								{
									if (U.Boss() && U.Plan > 0 && U.Wind > 0 && U.GritFull < 1e8f && !U.Aloft() && U.Under <= 0) AnyWindingNow = true;
									if (Skill == 1 && U.Type == Klaus && !GetB(SeenKlaus, U.Id)) { GetB(SeenKlaus, U.Id) = true; ++D.KlausSeen; }
									if (Skill == 1 && U.Type == Gouda) { GetInt(LastDid, U.Id, 0) = U.Did; GetF(LastTrick, U.Id) = U.Trick; }
									if (U.Boss() && U.Plan > 0) { GetPt(LastMark, U.Id) = U.Mark; GetF(LastWide, U.Id) = U.MarkWide; }
								}
								if (Skill == 1 && AnyButter)
									for (const Unit& U : Game.Pack)
										if (!U.Boss() && !U.Aloft() && U.Spur > 1.4f) ++D.ButterSurferTicks;

								const size_t FxBefore = Game.Effects.size();
								Game.Advance(1. / 30.);

								// Skill 3: track Packing frees vs timeouts
								if (Skill == 3)
								{
									const int H = Game.Hired();
									for (const Structure& T : Game.Towers)
									{
										if (WasPack(T.Id) && !T.bPacked)
										{
											bool bFreed = false;
											for (size_t I = FxBefore; I < Game.Effects.size(); ++I)
												if (Game.Effects[I].What == Cue::Freed && Distance(Game.Effects[I].From, T.Pos) < 5) bFreed = true;
											if (bFreed) ++D.PackS3Freed;
											else
											{
												++D.PackS3Timeout;
												if (AnyWindingNow) ++D.PackS3TimeoutWhileWinding;
												if (H >= 0)
												{
													auto Rt = Game.Route(Game.Towers[H].Pos, T.Pos);
													if (Rt.empty() || Distance(Rt.back(), T.Pos) > DriveWide + 52) ++D.PackS3TimeoutUnreachable;
												}
											}
										}
									}
									continue;
								}

								// Skill 1 detailed diagnostics
								int PostSwell = 0, PostButter = 0;
								for (const Thing& X : Game.Things) { PostSwell += (X.What == Item::Swell); PostButter += (X.What == Item::Butter); }
								if (PostSwell > PreSwell) D.SwellSpawned += (PostSwell - PreSwell);
								if (PostButter > PreButter) D.ButterSpawned += (PostButter - PreButter);
								for (size_t I = FxBefore; I < Game.Effects.size(); ++I)
									if (Game.Effects[I].What == Cue::Doze && Game.Effects[I].Type == King) ++D.SwellDazed;

								for (const Unit& U : Game.Pack)
								{
									if (!U.Boss()) continue;
									int& PrevP = GetInt(LastPlan, U.Id, 0);
									if (U.Type == Gouda)
									{
										const int PrevDid = GetInt(LastDid, U.Id, 0);
										const float PrevTr = GetF(LastTrick, U.Id);
										if (PrevP == 0 && U.Plan == 0 && PrevTr <= 0.1f && U.Trick > 5.f && U.Did > PrevDid) ++D.GoudaWastedTurn;
									}
									if (PrevP == 0 && U.Plan > 0)
									{
										PrevP = U.Plan;
										GetPt(LastMark, U.Id) = U.Mark;
										GetF(LastWide, U.Id) = U.MarkWide;
										if (U.Plan == Dive)
										{
											++D.DiveStart;
											const Trail& Rd = Game.Roads[size_t(U.Way)];
											for (const auto& T : Game.Towers)
											{
												if (T.Star >= 0 || T.bPacked || Distance(T.Pos, U.Pos) >= 330) continue;
												float BestS = 0, BestD = 1e9f;
												for (float S = 0; S <= Rd.Length; S += 12) if (const float Dist = Distance(Rd.At(S), T.Pos); Dist < BestD) { BestD = Dist; BestS = S; }
												if (BestS >= U.Along) { ++D.DiveHadTarget; break; }
											}
										}
										if (U.Plan == Midnight) { ++D.KlausMidStart; GetB(KlausHitMid, U.Id) = true; }
										if (U.Plan == Hop) ++D.GoudaHop;
										if (U.Plan == Inhale) ++D.GoudaInhale;
									}
									else if (PrevP > 0 && U.Plan == 0)
									{
										const int Mv = PrevP;
										const Point Mk = GetPt(LastMark, U.Id);
										const float Wd = GetF(LastWide, U.Id);
										bool bBroke = false, bLanded = false;
										for (size_t I = 0; I < Game.Effects.size(); ++I)
										{
											const auto& E = Game.Effects[I];
											if (E.Total - E.Life > .04f) continue;
											if (E.What == Cue::Broke && E.Type == U.Type) bBroke = true;
											if (E.What == Cue::Land && E.Type == U.Type) bLanded = true;
										}
										if (Mv == Strike) { if (bBroke) ++D.KlausStrikeBroke; else if (bLanded) ++D.KlausStrikeLand; }
										if (bLanded && (Mv == Smash || Mv == Snip || Mv == Dive))
										{
											int NewDazed = 0;
											for (const auto& T : Game.Towers) if (WasAsleep(T.Id) <= 0 && T.Asleep > 0 && !T.bPacked) ++NewDazed;
											bool bDecoy = false, bInWide = false, bAwake = false, bNonSteady = false;
											for (const auto& T : Game.Towers)
											{
												if (T.Has(Decoy) && Distance(T.Pos, Mk) < T.Reach()) bDecoy = true;
												if (Distance(T.Pos, Mk) < Wd)
												{
													bInWide = true;
													if (WasAsleep(T.Id) <= 0)
													{
														bAwake = true;
														if (!WasSteady(T.Id)) bNonSteady = true;
													}
												}
											}
											if (Mv == Smash)
											{
												++D.SmashLand;
												if (NewDazed > 0) ++D.SmashHit;
												else if (bDecoy) ++D.SmashDecoy;
												else if (!bInWide) ++D.SmashNoTowerInWide;
												else if (!bAwake) ++D.SmashAlreadyAsleep;
												else if (!bNonSteady) ++D.SmashAllSteady;
											}
											else if (Mv == Snip)
											{
												++D.SnipLand;
												if (NewDazed > 0) ++D.SnipHit;
												else if (bDecoy) ++D.SnipDecoy;
												else if (!bInWide) ++D.SnipOutRange;
												else if (!bAwake) ++D.SnipAlreadyAsleep;
												else if (!bNonSteady) ++D.SnipAllSteady;
											}
											else if (Mv == Dive)
											{
												++D.DiveLand;
												if (NewDazed > 0) ++D.DiveHit;
												else if (bDecoy) ++D.DiveDecoy;
												else if (!bInWide) ++D.DiveTargetTooFar;
												else if (!bNonSteady) ++D.DiveSteady;
											}
										}
										if (bLanded && Mv == Packing)
										{
											++D.PackLand;
											bool bPackedAny = false, bPackedSteady = false;
											for (const auto& T : Game.Towers)
												if (!WasPack(T.Id) && T.bPacked) { bPackedAny = true; if (WasSteady(T.Id)) bPackedSteady = true; }
											if (bPackedAny) { ++D.PackPacked; if (bPackedSteady) ++D.PackSteady; }
											else
											{
												bool bDec = false;
												for (const auto& T : Game.Towers) if (T.Has(Decoy) && Distance(T.Pos, Mk) < 30) bDec = true;
												if (bDec) ++D.PackDecoy; else ++D.PackSold;
											}
										}
										PrevP = 0;
									}
								}
								// Track Klaus dying without ever reaching Midnight
								for (auto& Kv : SeenKlaus)
								{
									if (!Kv.second) continue;
									bool Alive = false;
									for (const Unit& U : Game.Pack) if (U.Id == Kv.first) { Alive = true; break; }
									if (!Alive) { Kv.second = false; if (!GetB(KlausHitMid, Kv.first)) ++D.KlausDiedBeforeMid; }
								}
							}
						}
					}
				}
				std::lock_guard<std::mutex> G(Lock);
				for (int L = 0; L < Levels; ++L)
				{
					auto& A = Tot[L]; const auto& B = Loc[L];
					A.SmashLand += B.SmashLand; A.SmashHit += B.SmashHit; A.SmashNoTowerInWide += B.SmashNoTowerInWide; A.SmashAllSteady += B.SmashAllSteady; A.SmashDecoy += B.SmashDecoy; A.SmashAlreadyAsleep += B.SmashAlreadyAsleep;
					A.SnipLand += B.SnipLand; A.SnipHit += B.SnipHit; A.SnipAllSteady += B.SnipAllSteady; A.SnipDecoy += B.SnipDecoy; A.SnipAlreadyAsleep += B.SnipAlreadyAsleep; A.SnipOutRange += B.SnipOutRange;
					A.DiveStart += B.DiveStart; A.DiveHadTarget += B.DiveHadTarget; A.DiveLand += B.DiveLand; A.DiveHit += B.DiveHit; A.DiveTargetTooFar += B.DiveTargetTooFar; A.DiveDecoy += B.DiveDecoy; A.DiveSteady += B.DiveSteady;
					A.PackLand += B.PackLand; A.PackPacked += B.PackPacked; A.PackSteady += B.PackSteady; A.PackDecoy += B.PackDecoy; A.PackSold += B.PackSold;
					A.PackS3Freed += B.PackS3Freed; A.PackS3Timeout += B.PackS3Timeout; A.PackS3TimeoutWhileWinding += B.PackS3TimeoutWhileWinding; A.PackS3TimeoutUnreachable += B.PackS3TimeoutUnreachable;
					A.SwellSpawned += B.SwellSpawned; A.SwellDazed += B.SwellDazed;
					A.ButterSpawned += B.ButterSpawned; A.ButterSurferTicks += B.ButterSurferTicks;
					A.KlausSeen += B.KlausSeen; A.KlausDiedBeforeMid += B.KlausDiedBeforeMid; A.KlausStrikeBroke += B.KlausStrikeBroke; A.KlausStrikeLand += B.KlausStrikeLand; A.KlausMidStart += B.KlausMidStart;
					A.GoudaWastedTurn += B.GoudaWastedTurn; A.GoudaHop += B.GoudaHop; A.GoudaInhale += B.GoudaInhale;
				}
			});
		}
		for (auto& T : Crew) T.join();

		const char* LvlNames[Levels] = { "Easy", "Medium", "Hard", "Storm" };
		std::printf("\n=== BOSS MOVE ROOT-CAUSE BREAKDOWN (runs/map=%d, maps=%d) ===\n", RunsPerMap, Maps);
		for (int L = 0; L < Levels; ++L)
		{
			const auto& D = Tot[L];
			std::printf("\n--- %s ---\n", LvlNames[L]);
			std::printf("  Smash:   land=%d hit=%d | zero: noTowerInWide=%d allSteady=%d decoy=%d alreadyAsleep=%d\n",
				D.SmashLand, D.SmashHit, D.SmashNoTowerInWide, D.SmashAllSteady, D.SmashDecoy, D.SmashAlreadyAsleep);
			std::printf("  Snip:    land=%d hit=%d | zero: allSteady=%d decoy=%d alreadyAsleep=%d outRange=%d\n",
				D.SnipLand, D.SnipHit, D.SnipAllSteady, D.SnipDecoy, D.SnipAlreadyAsleep, D.SnipOutRange);
			std::printf("  Dive:    start=%d hadTarget=%d land=%d hit=%d | zero: tooFar=%d decoy=%d steady=%d\n",
				D.DiveStart, D.DiveHadTarget, D.DiveLand, D.DiveHit, D.DiveTargetTooFar, D.DiveDecoy, D.DiveSteady);
			std::printf("  Packing: land=%d packed=%d (of which Steady=%d!) decoy=%d sold=%d | S3 freed=%d timeout=%d (whileWinding=%d unreachable=%d)\n",
				D.PackLand, D.PackPacked, D.PackSteady, D.PackDecoy, D.PackSold, D.PackS3Freed, D.PackS3Timeout, D.PackS3TimeoutWhileWinding, D.PackS3TimeoutUnreachable);
			std::printf("  Swell:   spawned=%d dazes=%d (%.2f/swell) | Butter: spawned=%d surferSec=%.1f\n",
				D.SwellSpawned, D.SwellDazed, D.SwellSpawned ? double(D.SwellDazed) / D.SwellSpawned : 0.0, D.ButterSpawned, D.ButterSurferTicks / 30.0);
			std::printf("  Klaus:   seen=%d diedBeforeMidnight=%d strikeBroke=%d strikeLand=%d midStart=%d\n",
				D.KlausSeen, D.KlausDiedBeforeMid, D.KlausStrikeBroke, D.KlausStrikeLand, D.KlausMidStart);
			std::printf("  Gouda:   hop=%d inhale=%d wastedTurns(Ring>=12)=%d\n",
				D.GoudaHop, D.GoudaInhale, D.GoudaWastedTurn);
		}
	}
}

int main(int argc, char** argv)
{
	const std::string Mode = argc > 1 ? argv[1] : "games";
	if (Mode == "games")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 16;
		const int Skill = argc > 3 ? std::atoi(argv[3]) : 1;
		RunGames(Runs, Skill);
	}
	else if (Mode == "signs")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 16;
		RunSigns(Runs);
	}
	else if (Mode == "detail")
	{
		const int Runs = argc > 2 ? std::atoi(argv[2]) : 8;
		RunDetail(Runs);
	}
	else
	{
		std::puts("Usage: bosses games [runs_per_island=16] [skill=1|2|3] | bosses signs [runs=16] | bosses detail [runs_per_island=8]");
	}
	return 0;
}
