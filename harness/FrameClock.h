#pragma once
#include <algorithm>
#include <cctype>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <sstream>
#include <string>
#include <vector>

/**
 * Seeded frame-time generator for testing uneven frames (jitter, periodic spikes, one-off pauses)
 * in both defense rounds (Rounds.cpp) and races (Main.cpp).
 *
 * Spec syntax (comma or '+' separated clauses, case-insensitive):
 *   steady                       normal steady BaseDt (default)
 *   jitter <lo>-<hi>             uniform frame time in [lo, hi] ms (or single <pm> ms around BaseDt)
 *   spike <lo>-<hi> every <sec>  periodic hitch of [lo, hi] ms (or single <ms>) every ~sec seconds (+-25%)
 *   pause <sec> at <when>        one long frame of <sec> seconds once SimTime >= <when> seconds
 */
struct FFrameClock
{
	struct FSpike { double LoMs = 0, HiMs = 0, Every = 0, Next = 0; };
	struct FPause { double Seconds = 0, At = 0; bool bDone = false; };

	double Base = 2.0 * 0.008333;
	bool bJitter = false;
	bool bUnclamped = false;
	double JitterLoMs = 0, JitterHiMs = 0;
	std::vector<FSpike> Spikes;
	std::vector<FPause> Pauses;
	uint64_t Rng = 1;

	static std::string Trim(std::string S)
	{
		size_t A = 0; while (A < S.size() && std::isspace((unsigned char)S[A])) ++A;
		size_t B = S.size(); while (B > A && std::isspace((unsigned char)S[B - 1])) --B;
		S = S.substr(A, B - A);
		for (char& C : S) C = (char)std::tolower((unsigned char)C);
		return S;
	}

	static bool ParseNum(const std::string& S, double& Out)
	{
		if (S.empty()) return false;
		char* End = nullptr;
		Out = std::strtod(S.c_str(), &End);
		return End && *End == '\0' && std::isfinite(Out);
	}

	static bool ParseRange(const std::string& Tok, double& Lo, double& Hi)
	{
		const size_t Dash = Tok.find('-');
		if (Dash == std::string::npos) { if (!ParseNum(Tok, Lo)) return false; Hi = Lo; return true; }
		if (!ParseNum(Tok.substr(0, Dash), Lo) || !ParseNum(Tok.substr(Dash + 1), Hi)) return false;
		if (Hi < Lo) std::swap(Lo, Hi);
		return true;
	}

	double Unit()
	{
		Rng += 0x9E3779B97F4A7C15ULL;
		uint64_t Z = Rng;
		Z = (Z ^ (Z >> 30)) * 0xBF58476D1CE4E5B9ULL;
		Z = (Z ^ (Z >> 27)) * 0x94D049BB133111EBULL;
		Z = Z ^ (Z >> 31);
		return double(Z >> 11) * (1.0 / 9007199254740992.0);
	}

	double Range(double Lo, double Hi) { return Lo + (Hi - Lo) * Unit(); }

	void Setup(double BaseDt, const std::string& Spec, uint64_t Seed)
	{
		Base = BaseDt;
		bJitter = false;
		bUnclamped = false;
		Spikes.clear();
		Pauses.clear();
		Rng = Seed ^ 0xA5A5A5A55A5A5A5AULL;
		if (Spec.empty()) return;

		std::string S = Spec;
		for (char& C : S) if (C == '+' || C == ';') C = ',';
		std::stringstream SS(S);
		std::string Part;
		while (std::getline(SS, Part, ','))
		{
			Part = Trim(Part);
			if (Part.empty() || Part == "steady") continue;
			if (Part == "unclamped") { bUnclamped = true; continue; }
			std::istringstream Words(Part);
			std::string Kind;
			Words >> Kind;
			bool bOk = false;
			if (Kind == "jitter")
			{
				std::string Tok, Extra;
				if ((Words >> Tok) && !(Words >> Extra))
				{
					double Lo = 0, Hi = 0;
					if (ParseRange(Tok, Lo, Hi) && Lo > 0.0 && Hi > 0.0)
					{
						if (Tok.find('-') == std::string::npos)
						{
							const double Mid = Base * 1000.0;
							JitterLoMs = std::max(1.0, Mid - Lo);
							JitterHiMs = std::max(JitterLoMs, Mid + Lo);
						}
						else
						{
							JitterLoMs = std::max(0.5, Lo);
							JitterHiMs = std::max(JitterLoMs, Hi);
						}
						bJitter = true;
						bOk = true;
					}
				}
			}
			else if (Kind == "spike")
			{
				std::string RangeTok, EveryWord, Extra;
				double Period = 0;
				if ((Words >> RangeTok >> EveryWord >> Period) && !(Words >> Extra) && EveryWord == "every" && Period > 0.0)
				{
					double Lo = 0, Hi = 0;
					if (ParseRange(RangeTok, Lo, Hi) && Lo > 0.0 && Hi > 0.0)
					{
						FSpike Sp;
						Sp.LoMs = std::max(1.0, Lo);
						Sp.HiMs = std::max(Sp.LoMs, Hi);
						Sp.Every = Period;
						Sp.Next = Range(0.5 * Period, Period);
						Spikes.push_back(Sp);
						bOk = true;
					}
				}
			}
			else if (Kind == "pause")
			{
				double Dur = 0, When = 0;
				std::string AtWord, Extra;
				if ((Words >> Dur >> AtWord >> When) && !(Words >> Extra) && AtWord == "at" && Dur > 0.0 && When >= 0.0)
				{
					Pauses.push_back({ Dur, When, false });
					bOk = true;
				}
			}
			if (!bOk)
				std::fprintf(stderr, "HARNESS: ignoring invalid frames clause '%s'\n", Part.c_str());
		}
	}

	float Next(double SimTime)
	{
		double Dt = bJitter ? Range(JitterLoMs, JitterHiMs) * 0.001 : Base;
		for (FSpike& Sp : Spikes)
		{
			if (SimTime >= Sp.Next)
			{
				Dt = std::max(Dt, Range(Sp.LoMs, Sp.HiMs) * 0.001);
				Sp.Next = SimTime + Range(0.75 * Sp.Every, 1.25 * Sp.Every);
			}
		}
		for (FPause& P : Pauses)
		{
			if (!P.bDone && SimTime >= P.At)
			{
				P.bDone = true;
				Dt = std::max(Dt, P.Seconds);
			}
		}
		return float(Dt);
	}
};
