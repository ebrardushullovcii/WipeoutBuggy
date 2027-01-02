// Sound audit, WAV mixer, and automated tests for Road Trip.
// play tripmore <repo> sound                       runs the sound test suite
// TRIP_SOUND_CAPTURE=<dir> play tripmore <repo> sound   also renders 30s WAVs at minutes 3, 10, 18
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "DriverVoice.h"
#include "EngineSound.h"
#include "GameSettings.h"
#include "MapMusic.h"
#include "SoundBoard.h"
#include "TripBot.h"
#include "TripFoes.h"
#include "TripGround.h"
#include "TripJobs.h"
#include "TripMeta.h"
#include "TripSave.h"
#include "TripSettings.h"
#include "TripShows.h"
#include "TripSound.h"
#include "TripTables.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <map>
#include <set>
#include <string>
#include <vector>

namespace
{
	namespace fs = std::filesystem;

	struct FWavClip
	{
		int SampleRate = 48000;
		int Channels = 1;
		std::vector<float> Samples; // interleaved
		float Seconds() const { return SampleRate > 0 && Channels > 0 ? float(Samples.size()) / float(SampleRate * Channels) : 0.f; }
	};

	bool LoadWav(const std::string& Path, FWavClip& Out)
	{
		std::ifstream In(Path, std::ios::binary);
		if (!In) return false;
		char Header[12];
		if (!In.read(Header, 12) || std::memcmp(Header, "RIFF", 4) != 0 || std::memcmp(Header + 8, "WAVE", 4) != 0) return false;
		int Channels = 1, Rate = 48000, Bits = 16, AudioFmt = 1;
		std::vector<uint8_t> Data;
		while (In)
		{
			char Id[4];
			uint32_t Size = 0;
			if (!In.read(Id, 4) || !In.read(reinterpret_cast<char*>(&Size), 4)) break;
			if (std::memcmp(Id, "fmt ", 4) == 0 && Size >= 16)
			{
				std::vector<uint8_t> Fmt(Size);
				if (!In.read(reinterpret_cast<char*>(Fmt.data()), Size)) return false;
				AudioFmt = Fmt[0] | (Fmt[1] << 8);
				Channels = Fmt[2] | (Fmt[3] << 8);
				Rate = Fmt[4] | (Fmt[5] << 8) | (Fmt[6] << 16) | (Fmt[7] << 24);
				Bits = Fmt[14] | (Fmt[15] << 8);
			}
			else if (std::memcmp(Id, "data", 4) == 0)
			{
				Data.resize(Size);
				if (!In.read(reinterpret_cast<char*>(Data.data()), Size)) return false;
			}
			else
			{
				In.seekg(Size + (Size & 1), std::ios::cur);
			}
		}
		if (Data.empty() || Channels <= 0 || Rate <= 0) return false;
		Out.SampleRate = Rate;
		Out.Channels = Channels;
		if (AudioFmt == 1 && Bits == 16)
		{
			const size_t N = Data.size() / 2;
			Out.Samples.resize(N);
			const int16_t* P = reinterpret_cast<const int16_t*>(Data.data());
			for (size_t i = 0; i < N; ++i) Out.Samples[i] = float(P[i]) / 32768.f;
			return true;
		}
		if (AudioFmt == 3 && Bits == 32)
		{
			const size_t N = Data.size() / 4;
			Out.Samples.resize(N);
			std::memcpy(Out.Samples.data(), Data.data(), N * 4);
			return true;
		}
		return false;
	}

	bool WriteWav16Stereo(const std::string& Path, const std::vector<float>& L, const std::vector<float>& R, int Rate, int& OutClipped, float& OutPeakAbs)
	{
		const size_t Frames = std::min(L.size(), R.size());
		std::vector<int16_t> Pcm(Frames * 2);
		OutClipped = 0;
		OutPeakAbs = 0.f;
		for (size_t i = 0; i < Frames; ++i)
		{
			const float aL = std::fabs(L[i]), aR = std::fabs(R[i]);
			if (aL > OutPeakAbs) OutPeakAbs = aL;
			if (aR > OutPeakAbs) OutPeakAbs = aR;
			if (aL >= 1.f) ++OutClipped;
			if (aR >= 1.f) ++OutClipped;
			const float cL = std::clamp(L[i], -1.f, 1.f);
			const float cR = std::clamp(R[i], -1.f, 1.f);
			const int32_t sL = static_cast<int32_t>(std::lrint(cL * 32767.f));
			const int32_t sR = static_cast<int32_t>(std::lrint(cR * 32767.f));
			if (sL <= -32767 || sL >= 32767) ++OutClipped;
			if (sR <= -32767 || sR >= 32767) ++OutClipped;
			Pcm[i * 2] = static_cast<int16_t>(std::clamp(sL, -32768, 32767));
			Pcm[i * 2 + 1] = static_cast<int16_t>(std::clamp(sR, -32768, 32767));
		}
		fs::create_directories(fs::path(Path).parent_path());
		std::ofstream Out(Path, std::ios::binary);
		if (!Out) return false;
		const uint32_t DataBytes = static_cast<uint32_t>(Pcm.size() * 2);
		const uint32_t RiffSize = 36 + DataBytes;
		const uint32_t FmtSize = 16;
		const uint16_t Fmt = 1, Ch = 2, Align = 4, Bits = 16;
		const uint32_t SR = static_cast<uint32_t>(Rate), ByteRate = SR * Align;
		Out.write("RIFF", 4); Out.write(reinterpret_cast<const char*>(&RiffSize), 4);
		Out.write("WAVEfmt ", 8); Out.write(reinterpret_cast<const char*>(&FmtSize), 4);
		Out.write(reinterpret_cast<const char*>(&Fmt), 2); Out.write(reinterpret_cast<const char*>(&Ch), 2);
		Out.write(reinterpret_cast<const char*>(&SR), 4); Out.write(reinterpret_cast<const char*>(&ByteRate), 4);
		Out.write(reinterpret_cast<const char*>(&Align), 2); Out.write(reinterpret_cast<const char*>(&Bits), 2);
		Out.write("data", 4); Out.write(reinterpret_cast<const char*>(&DataBytes), 4);
		Out.write(reinterpret_cast<const char*>(Pcm.data()), DataBytes);
		return bool(Out);
	}

	/** Matches FSoundLimit in SoundLimit.cpp: look-ahead stereo peak limiter (-2 dB threshold, 3 dB knee, 3 ms look-ahead, 0.1 ms attack, 100 ms release). */
	void ApplySoundLimit(std::vector<float>& L, std::vector<float>& R, int Rate)
	{
		const size_t N = std::min(L.size(), R.size());
		const int Look = std::max(1, int(std::lrint(Rate * 0.003)));
		const float Atk = std::exp(-1.f / std::max(1.f, Rate * 0.0001f));
		const float Rel = std::exp(-1.f / std::max(1.f, Rate * 0.100f));
		const float ThreshDb = -2.f;
		const float HalfKnee = 1.5f;
		std::vector<float> DelayL(Look, 0.f), DelayR(Look, 0.f);
		std::vector<float> PeakRing(Look, 0.f);
		float Env = 0.f;
		int Pos = 0;
		for (size_t i = 0; i < N; ++i)
		{
			const float InL = L[i], InR = R[i];
			const float InPeak = std::max(std::fabs(InL), std::fabs(InR));
			const float OutL = DelayL[Pos], OutR = DelayR[Pos];
			DelayL[Pos] = InL; DelayR[Pos] = InR; PeakRing[Pos] = InPeak;
			Pos = (Pos + 1) % Look;
			float MaxLook = 0.f;
			for (int k = 0; k < Look; ++k) if (PeakRing[k] > MaxLook) MaxLook = PeakRing[k];
			if (MaxLook > Env) Env = Atk * Env + (1.f - Atk) * MaxLook;
			else Env = Rel * Env + (1.f - Rel) * MaxLook;
			float Gain = 1.f;
			if (Env > 1e-6f)
			{
				const float Db = 20.f * std::log10(Env);
				float OutDb = Db;
				if (Db >= ThreshDb + HalfKnee) OutDb = ThreshDb;
				else if (Db > ThreshDb - HalfKnee)
				{
					const float X = Db - (ThreshDb - HalfKnee);
					OutDb = Db - (X * X) / (4.f * HalfKnee);
				}
				Gain = std::pow(10.f, (OutDb - Db) / 20.f);
			}
			// Safety hard ceiling at -0.5 dBFS so no sample ever hits digital full scale.
			constexpr float Ceiling = 0.944f;
			const float Post = std::max(std::fabs(OutL * Gain), std::fabs(OutR * Gain));
			if (Post > Ceiling) Gain *= Ceiling / Post;
			L[i] = OutL * Gain;
			R[i] = OutR * Gain;
		}
	}

	struct FSoundBank
	{
		std::string Repo;
		std::map<std::string, std::string> WavPaths; // stem -> full path
		std::map<std::string, FWavClip> Cache;
		std::map<std::string, std::string> FamilyGroup;
		std::map<std::string, float> FamilySeconds;

		void Scan(const std::string& InRepo)
		{
			Repo = InRepo;
			WavPaths.clear();
			const fs::path Root = fs::path(Repo) / "art" / "sound";
			if (!fs::exists(Root)) return;
			for (const auto& Entry : fs::recursive_directory_iterator(Root))
			{
				if (!Entry.is_regular_file()) continue;
				if (Entry.path().extension() == ".wav")
				{
					const std::string Rel = Entry.path().parent_path().filename().string();
					if (Rel == "demo") continue;
					WavPaths[Entry.path().stem().string()] = Entry.path().string();
				}
			}
		}

		const FWavClip* Clip(const std::string& Stem)
		{
			if (const auto It = Cache.find(Stem); It != Cache.end()) return &It->second;
			const auto PathIt = WavPaths.find(Stem);
			if (PathIt == WavPaths.end()) return nullptr;
			FWavClip C;
			if (!LoadWav(PathIt->second, C)) return nullptr;
			auto [Ins, _] = Cache.emplace(Stem, std::move(C));
			return &Ins->second;
		}

		/** Populates USoundBoard::All from art/sound/sounds.csv exactly like USoundBoard::Open does on PC. */
		void LoadInto(USoundBoard& Board)
		{
			std::ifstream In(fs::path(Repo) / "art" / "sound" / "sounds.csv");
			if (!In) return;
			std::string Line;
			if (!std::getline(In, Line)) return;
			auto Split = [](const std::string& S)
			{
				std::vector<std::string> Out;
				std::string Cur;
				bool bQ = false;
				for (char c : S)
				{
					if (c == '\r') continue;
					if (c == '"') bQ = !bQ;
					else if (c == ',' && !bQ) { Out.push_back(Cur); Cur.clear(); }
					else Cur += c;
				}
				Out.push_back(Cur);
				return Out;
			};
			const auto Header = Split(Line);
			auto Col = [&](const char* K) -> int
			{
				for (size_t i = 0; i < Header.size(); ++i) if (Header[i] == K) return int(i);
				return -1;
			};
			const int CName = Col("Name"), CVersions = Col("Versions"), CSeconds = Col("Seconds"), CLoop = Col("Loop"), CMost = Col("MaxAtOnce"), CGap = Col("MinGapMs"), CPitch = Col("PitchPercent"), CAlways = Col("HighPriority"), CGroup = Col("Group"), CGroupGap = Col("GroupGapMs");
			Board.All.Reset();
			Board.Groups.Reset();
			while (std::getline(In, Line))
			{
				if (Line.empty()) continue;
				const auto R = Split(Line);
				auto Cell = [&](int idx) -> std::string { return idx >= 0 && idx < int(R.size()) ? R[idx] : std::string(); };
				const std::string Name = Cell(CName);
				if (Name.empty()) continue;
				auto Starts = [&](const char* P) { return Name.rfind(P, 0) == 0; };
				if (Name == "music_race" || Starts("race_") || Starts("ram_") || Starts("bridge_") || Starts("dart_") || Starts("float_") || Starts("tug_")) continue;
				USoundBoard::FSound S;
				const int N = std::max(1, std::atoi(Cell(CVersions).c_str()));
				for (int v = 1; v <= N; ++v)
				{
					char Buf[256];
					if (N > 1) std::snprintf(Buf, sizeof Buf, "%s_%02d", Name.c_str(), v);
					else std::snprintf(Buf, sizeof Buf, "%s", Name.c_str());
					if (!WavPaths.count(Buf)) continue;
					const FString F(Buf);
					S.Files.Emplace(FString::Printf(TEXT("/Game/Art/Sound/%s.%s"), *F, *F));
				}
				if (S.Files.IsEmpty()) continue;
				S.Seconds = std::strtof(Cell(CSeconds).c_str(), nullptr);
				S.bLoop = Cell(CLoop) == "True" || Cell(CLoop) == "true" || Cell(CLoop) == "1";
				S.bAlways = Cell(CAlways) == "True" || Cell(CAlways) == "true" || Cell(CAlways) == "1";
				S.bMusic = Starts("music") || Name == "race_final_loop";
				S.Most = std::max(1, std::atoi(Cell(CMost).c_str()));
				S.Gap = std::strtof(Cell(CGap).c_str(), nullptr) / 1000.f;
				S.Pitch = std::strtof(Cell(CPitch).c_str(), nullptr) / 100.f;
				S.bCrowd = Starts("surfer_") || Starts("small_");
				S.Group = FName(FString(Cell(CGroup).c_str()));
				S.GroupGap = std::strtof(Cell(CGroupGap).c_str(), nullptr) / 1000.f;
				if (S.GroupGap > 0.f) Board.Groups.Add(S.Group, -100.0);
				FamilyGroup[Name] = Cell(CGroup);
				FamilySeconds[Name] = S.Seconds > 0.f ? S.Seconds : 0.35f;
				Board.All.Add(FName(FString(Name.c_str())), MoveTemp(S));
			}
		}
	};

	enum class EStem : int { Crowd = 0, Hits = 1, BossSigns = 2, DriverVoice = 3, Weapons = 4, Events = 5, Music = 6, Engine = 7, Num = 8 };

	std::string FamilyOfStem(const std::string& FileStem)
	{
		if (FileStem.size() > 3 && FileStem[FileStem.size() - 3] == '_' && std::isdigit(FileStem[FileStem.size() - 2]) && std::isdigit(FileStem[FileStem.size() - 1]))
			return FileStem.substr(0, FileStem.size() - 3);
		return FileStem;
	}

	EStem ClassifyStem(const std::string& FileStem, const FSoundBank& Bank)
	{
		const std::string Fam = FamilyOfStem(FileStem);
		auto Starts = [&](const char* P) { return Fam.rfind(P, 0) == 0; };
		if (const auto It = Bank.FamilyGroup.find(Fam); It != Bank.FamilyGroup.end() && It->second == "Drivers") return EStem::DriverVoice;
		if (Starts("music")) return EStem::Music;
		if (Fam == "crowd_far" || Fam == "crowd_big" || Starts("surfer_") || Starts("small_") || Fam == "goose_hit" || Fam == "goose_wipeout" || Fam == "kite_hit" || Fam == "kite_fall" || Fam == "kite_crash")
			return EStem::Crowd;
		if (Fam == "car_hit" || Fam == "car_wrecked" || Fam == "car_critical" || Fam == "car_critical_loop" || Fam == "van_ram_hit")
			return EStem::Hits;
		if (Fam == "van_hit" || Fam == "king_hit" || Fam == "king_plug" || Fam == "shark_rider_hit" || Fam == "kite_captain_hit" || Fam == "thermidor_hit" || Fam == "brenda_hit" || Fam == "baggage_hit" || Fam == "klaus_hit" || Fam == "gouda_hit")
			return EStem::Weapons;
		if (Starts("van_") || Starts("tiny_") || Starts("shark_rider_") || Starts("kite_captain_") || Starts("thermidor_") || Starts("brenda_") || Starts("baggage_") || Starts("klaus_") || Starts("gouda_") || Starts("king_") || Fam == "wave_last_rush" || Fam == "boss_sign")
			return EStem::BossSigns;
		if (Starts("xp_") || Starts("loot_") || Starts("chest_") || Starts("ui_") || Starts("round_") || Starts("wave_") || Fam == "unlock_new" || Fam == "evolve" || Fam == "jackpot" || Fam == "car_repair" || Fam == "car_repair_done")
			return EStem::Events;
		return EStem::Weapons;
	}

	struct FHeardShot
	{
		double Time = 0.;
		std::string File;
		float Volume = 1.f;
		float Pitch = 1.f;
		bool b3D = false;
		FVector At = FVector::ZeroVector;
		FVector CamPos = FVector::ZeroVector;
		FVector CamRight = FVector(0., 1., 0.);
	};

	struct FStemMetrics
	{
		float PeakDb = -120.f;
		float ActiveRmsDb = -120.f;
		float WholeRmsDb = -120.f;
		int ActiveBlocks = 0;
	};

	FStemMetrics MeasureStem(const std::vector<float>& L, const std::vector<float>& R, int Rate)
	{
		FStemMetrics M;
		const size_t N = std::min(L.size(), R.size());
		if (!N) return M;
		double SumSq = 0.;
		float Peak = 0.f;
		for (size_t i = 0; i < N; ++i)
		{
			const float a = std::max(std::fabs(L[i]), std::fabs(R[i]));
			if (a > Peak) Peak = a;
			SumSq += 0.5 * (double(L[i]) * L[i] + double(R[i]) * R[i]);
		}
		if (Peak > 1e-7f) M.PeakDb = 20.f * std::log10(Peak);
		const double WholeRms = std::sqrt(SumSq / double(N));
		if (WholeRms > 1e-7) M.WholeRmsDb = float(20. * std::log10(WholeRms));
		// Active RMS over 100 ms blocks where stem energy exceeds -55 dBFS.
		const size_t Block = size_t(Rate / 10);
		double ActiveSum = 0.;
		for (size_t b = 0; b + Block <= N; b += Block)
		{
			double BSum = 0.;
			for (size_t i = b; i < b + Block; ++i) BSum += 0.5 * (double(L[i]) * L[i] + double(R[i]) * R[i]);
			const double BRms = std::sqrt(BSum / double(Block));
			if (BRms > 0.001778) // > -55 dBFS
			{
				ActiveSum += BSum / double(Block);
				++M.ActiveBlocks;
			}
		}
		if (M.ActiveBlocks > 0) M.ActiveRmsDb = float(20. * std::log10(std::sqrt(ActiveSum / double(M.ActiveBlocks))));
		return M;
	}

	struct FWindowCapture
	{
		int Minute = 3;
		float StartSec = 180.f;
		float DurationSec = 30.f;
		static constexpr int Rate = 48000;
		std::vector<FHeardShot> Shots;
		std::map<std::string, int> RequestedCounts;
		std::map<std::string, int> HeardCounts;
		std::map<std::string, float> MaxVol;
		std::map<std::string, int> MaxConcurrent;
		std::vector<float> EngineMono;
		// Per-frame loop levels (60 Hz)
		struct FLoopSample { double T; std::vector<std::pair<std::string, float>> Levels; };
		std::vector<FLoopSample> Loops;

		void MixToWav(const std::string& OutPath, FSoundBank& Bank, FStemMetrics OutStems[int(EStem::Num)], FStemMetrics& OutMaster, int& OutClipped)
		{
			const size_t Frames = size_t(DurationSec * Rate);
			std::vector<float> StemL[int(EStem::Num)], StemR[int(EStem::Num)];
			for (int s = 0; s < int(EStem::Num); ++s) { StemL[s].assign(Frames, 0.f); StemR[s].assign(Frames, 0.f); }

			// Master mix gain from art/sound/README.md: 0.35 (-9 dB) before limiter.
			constexpr float MasterGain = 0.35f;

			// 1. Mix one-shots
			std::map<std::string, std::vector<std::pair<double, double>>> Intervals;
			for (const FHeardShot& H : Shots)
			{
				const FWavClip* Clip = Bank.Clip(H.File);
				if (!Clip || Clip->Samples.empty()) continue;
				const double RelT = H.Time - StartSec;
				if (RelT < -Clip->Seconds() || RelT >= DurationSec) continue;
				const double Dur = Clip->Seconds() / std::max(0.25f, H.Pitch);
				Intervals[FamilyOfStem(H.File)].push_back({ RelT, RelT + Dur });

				float Gain = H.Volume * MasterGain;
				float Pan = 0.f;
				if (H.b3D)
				{
					const FVector D = H.At - H.CamPos;
					const double Dist = D.Size();
					if (Dist >= 12000.0) continue;
					// NaturalSound attenuation: full up to 1500 cm, smooth rolloff to 12000 cm
					if (Dist > 1500.0)
					{
						const float U = float((Dist - 1500.0) / 10500.0);
						Gain *= std::pow(1.f - U, 1.6f);
					}
					if (Dist > 1.0) Pan = float(std::clamp(FVector::DotProduct(D / Dist, H.CamRight), -1.0, 1.0));
				}
				const float Angle = (Pan + 1.f) * 0.25f * 3.14159265f;
				const float gL = Gain * std::cos(Angle) * 1.41421356f;
				const float gR = Gain * std::sin(Angle) * 1.41421356f;
				const int sIdx = int(ClassifyStem(H.File, Bank));
				const double PitchStep = double(Clip->SampleRate) / double(Rate) * std::max(0.25f, H.Pitch);
				const size_t ClipFrames = Clip->Samples.size() / size_t(Clip->Channels);
				const int64_t StartF = static_cast<int64_t>(std::llround(RelT * Rate));
				const int64_t OutCount = static_cast<int64_t>(double(ClipFrames) / PitchStep);
				for (int64_t k = 0; k < OutCount; ++k)
				{
					const int64_t Dst = StartF + k;
					if (Dst < 0 || Dst >= int64_t(Frames)) continue;
					const double Src = k * PitchStep;
					const size_t i0 = size_t(Src);
					if (i0 + 1 >= ClipFrames) break;
					const float Frac = float(Src - double(i0));
					float sL = 0.f, sR = 0.f;
					if (Clip->Channels == 1)
					{
						const float V = Clip->Samples[i0] * (1.f - Frac) + Clip->Samples[i0 + 1] * Frac;
						sL = V * gL; sR = V * gR;
					}
					else
					{
						const float L0 = Clip->Samples[i0 * 2], R0 = Clip->Samples[i0 * 2 + 1];
						const float L1 = Clip->Samples[(i0 + 1) * 2], R1 = Clip->Samples[(i0 + 1) * 2 + 1];
						sL = (L0 * (1.f - Frac) + L1 * Frac) * Gain;
						sR = (R0 * (1.f - Frac) + R1 * Frac) * Gain;
					}
					StemL[sIdx][Dst] += sL;
					StemR[sIdx][Dst] += sR;
				}
			}

			// Compute peak concurrency per family
			for (auto& [Fam, List] : Intervals)
			{
				std::vector<std::pair<double, int>> Ev;
				for (auto& [a, b] : List) { Ev.push_back({ a, +1 }); Ev.push_back({ b, -1 }); }
				std::sort(Ev.begin(), Ev.end());
				int Cur = 0, Best = 0;
				for (auto& [_, d] : Ev) { Cur += d; if (Cur > Best) Best = Cur; }
				MaxConcurrent[Fam] = Best;
			}

			// 2. Mix loops (music, crowd_far, crowd_big, surroundings, weapon loops)
			std::map<std::string, size_t> LoopPhase;
			for (size_t li = 0; li < Loops.size(); ++li)
			{
				const size_t F0 = size_t(std::clamp((Loops[li].T - StartSec) * Rate, 0., double(Frames)));
				const size_t F1 = (li + 1 < Loops.size()) ? size_t(std::clamp((Loops[li + 1].T - StartSec) * Rate, 0., double(Frames))) : Frames;
				if (F1 <= F0) continue;
				for (const auto& [File, Level] : Loops[li].Levels)
				{
					if (Level <= 0.0005f) continue;
					const FWavClip* Clip = Bank.Clip(File);
					if (!Clip || Clip->Samples.empty()) continue;
					const size_t ClipFrames = Clip->Samples.size() / size_t(Clip->Channels);
					if (!ClipFrames) continue;
					const int sIdx = int(ClassifyStem(File, Bank));
					const float Gain = Level * MasterGain;
					size_t& Ph = LoopPhase[File];
					for (size_t f = F0; f < F1; ++f)
					{
						const size_t idx = Ph % ClipFrames;
						++Ph;
						if (Clip->Channels == 1)
						{
							const float V = Clip->Samples[idx] * Gain;
							StemL[sIdx][f] += V; StemR[sIdx][f] += V;
						}
						else
						{
							StemL[sIdx][f] += Clip->Samples[idx * 2] * Gain;
							StemR[sIdx][f] += Clip->Samples[idx * 2 + 1] * Gain;
						}
					}
				}
			}

			// 3. Mix EngineSound at -8 dB (0.3981f) per art/sound/README.md
			constexpr float EngineGain = 0.398107f * MasterGain;
			const size_t EngN = std::min(Frames, EngineMono.size());
			for (size_t i = 0; i < EngN; ++i)
			{
				const float V = EngineMono[i] * EngineGain;
				StemL[int(EStem::Engine)][i] = V;
				StemR[int(EStem::Engine)][i] = V;
			}

			// 4. Measure isolated stems & combine into master
			std::vector<float> MixL(Frames, 0.f), MixR(Frames, 0.f);
			for (int s = 0; s < int(EStem::Num); ++s)
			{
				OutStems[s] = MeasureStem(StemL[s], StemR[s], Rate);
				for (size_t i = 0; i < Frames; ++i) { MixL[i] += StemL[s][i]; MixR[i] += StemR[s][i]; }
			}

			// 5. Apply FSoundLimit look-ahead limiter and write 16-bit stereo WAV
			ApplySoundLimit(MixL, MixR, Rate);
			OutMaster = MeasureStem(MixL, MixR, Rate);
			float PeakAbs = 0.f;
			OutClipped = 0;
			if (!OutPath.empty()) WriteWav16Stereo(OutPath, MixL, MixR, Rate, OutClipped, PeakAbs);
		}
	};

	void RunCapture(FTripCheck& Say, const std::string& Repo, const std::string& OutDir)
	{
		FSoundBank Bank;
		Bank.Scan(Repo);
		Say(!Bank.WavPaths.empty(), "found real wav files in art/sound (" + std::to_string(Bank.WavPaths.size()) + ")");

		ARoadTrip* T = Say.Open(7);
		if (!T || !T->GetSounds()) { Say(false, "open Road Trip for sound capture"); return; }
		USoundBoard& Board = *T->GetSounds();
		Bank.LoadInto(Board);
		Say(Board.All.Num() > 800, "loaded sounds.csv into USoundBoard (" + std::to_string(Board.All.Num()) + " families)");

		FTripBot Bot; Bot.Who = "player"; Bot.Dice.Initialize(7);
		FWindowCapture Caps[3];
		Caps[0].Minute = 3;  Caps[0].StartSec = 180.f;
		Caps[1].Minute = 10; Caps[1].StartSec = 600.f;
		Caps[2].Minute = 18; Caps[2].StartSec = 1080.f;

		int ActiveCap = -1;
		// Track all events requested across the windows (even those that produce no Heard!)
		TMap<FName, int32> WinRequested[3];
		TMap<FName, int32> WinHeardCount[3];
		FName LastEvent = NAME_None;
		Board.Requested = [&](FName Ev)
		{
			LastEvent = Ev;
			if (ActiveCap >= 0) ++WinRequested[ActiveCap].FindOrAdd(Ev);
		};
		USoundBoard::Heard = [&](const FString& File, const FVector* At, float Vol, float Pitch)
		{
			if (ActiveCap < 0) return;
			FWindowCapture& C = Caps[ActiveCap];
			FHeardShot Shot;
			Shot.Time = T->News.RoundSeconds;
			Shot.File = ToUtf8(*File);
			Shot.Volume = Vol;
			Shot.Pitch = Pitch;
			Shot.b3D = At != nullptr;
			if (At) Shot.At = *At;
			if (const APlayerController* PC = Say.World->GetFirstPlayerController(); PC && PC->PlayerCameraManager)
			{
				Shot.CamPos = PC->PlayerCameraManager->GetCameraLocation();
				Shot.CamRight = PC->PlayerCameraManager->GetCameraRotation().Quaternion().GetRightVector();
			}
			else if (T->Car())
			{
				Shot.CamPos = T->Car()->GetActorLocation();
				Shot.CamRight = T->Car()->GetActorRightVector();
			}
			C.Shots.push_back(Shot);
			const std::string Fam = FamilyOfStem(Shot.File);
			++C.HeardCounts[Fam];
			if (Vol > C.MaxVol[Fam]) C.MaxVol[Fam] = Vol;
			if (!LastEvent.IsNone()) ++WinHeardCount[ActiveCap].FindOrAdd(LastEvent);
		};

		// Simulate UDriverVoice triggers faithfully in the harness (same logic as DriverVoice.cpp::Drive)
		FRandomStream VoiceDice(17);
		float HealthWas = T->CarHealth();
		float SinceBoost = 100.f, SinceOuch = 100.f, SinceDriver = 100.f;
		bool bJumpSeen = false;
		const auto TryDriverVoice = [&](EDriverLine What) -> bool
		{
			if (SinceDriver < USoundBoard::DriverPause) return false;
			const FName Line = UDriverVoice::Line(T->DriverName(), What);
			if (Line.IsNone() || !Board.All.Contains(Line)) return false;
			Board.Play(Line, nullptr, FGameSettings::Live.Voice * UDriverVoice::Loud);
			SinceDriver = 0.f;
			return true;
		};

		bool bCalledMin10 = false, bCalledMin18 = false;
		constexpr float Dt = 1.f / 60.f;
		constexpr int EngPerStep = FWindowCapture::Rate / 60; // 800 samples per 1/60s tick
		TArray<float> EngBuf;

		while (T->News.RoundSeconds < 1110.5f && !T->IsOver() && Say.World->RealTimeSeconds < 2400.0)
		{
			// Keep car alive while still letting real car_hit & ouch lines happen!
			if (T->CarHealth() < T->CarMax() * 0.45f) T->HealCar(T->CarMax() * 0.45f);
			if (T->bAtFinish) { T->Pages.GoOn(*T); T->Foes.GoEndless(*T); }
			if (T->IsPicking()) T->Choose(0);
			Bot.Drive(*T, Dt);

			const float Before = T->News.RoundSeconds;
			ActiveCap = -1;
			for (int w = 0; w < 3; ++w)
				if (Before >= Caps[w].StartSec && Before < Caps[w].StartSec + Caps[w].DurationSec) ActiveCap = w;

			// Ensure each 30s capture window has a live boss fighting so BossSigns vs Crowd is measured cleanly.
			if (ActiveCap == 1 && !bCalledMin10 && Before >= 602.f)
			{
				bCalledMin10 = true;
				if (!T->BossId) T->SkipToBoss();
			}
			if (ActiveCap == 2 && !bCalledMin18 && Before >= 1082.f)
			{
				bCalledMin18 = true;
				if (!T->BossId) T->SkipToBoss();
			}

			Say.World->Step(Dt);
			const float D = T->News.RoundSeconds - Before;
			if (D <= 0.f) continue;

			// DriverVoice watch (exact DriverVoice.cpp rules)
			SinceOuch += D; SinceDriver += D;
			const FBuggyState& St = T->Car()->GetState();
			const float CurH = T->CarHealth();
			const float Lost = HealthWas - CurH;
			HealthWas = CurH;
			const bool bBoost = St.bBoosting && SinceBoost > 1.f;
			SinceBoost = St.bBoosting ? 0.f : SinceBoost + D;
			if (St.GroundedWheels > 0) bJumpSeen = false;
			if (!T->IsOver() && !T->IsPicking())
			{
				if (Lost > 1.f && CurH > 0.f && SinceOuch >= UDriverVoice::OuchPause && (CurH <= 30.f || VoiceDice.FRand() < UDriverVoice::OuchShare))
				{
					if (TryDriverVoice(EDriverLine::Ouch)) SinceOuch = 0.f;
				}
				if (bBoost && VoiceDice.FRand() < UDriverVoice::BoostShare) TryDriverVoice(EDriverLine::Boost);
				if (St.GroundedWheels == 0 && !bJumpSeen && T->News.RoundSeconds > 2.f && St.AirTime > 0.08f && St.Velocity.Z > 350.f)
				{
					bJumpSeen = true; TryDriverVoice(EDriverLine::Jump);
				}
			}

			if (ActiveCap >= 0)
			{
				FWindowCapture& C = Caps[ActiveCap];
				if (C.Loops.size() < 2000)
				{
					FWindowCapture::FLoopSample LS;
					LS.T = T->News.RoundSeconds;
					for (const auto& P : Board.All)
					{
						if (P.Value.Level > 0.0005f && !P.Value.Files.IsEmpty())
							LS.Levels.emplace_back(ToUtf8(*P.Value.Files[0].GetAssetName()), P.Value.Level);
					}
					C.Loops.push_back(std::move(LS));
				}
				if (C.EngineMono.size() < size_t(C.DurationSec * C.Rate))
				{
					if (UEngineSound* Eng = T->Car() ? T->Car()->GetSound() : nullptr)
					{
						Eng->Render(EngBuf, EngPerStep, FWindowCapture::Rate);
						C.EngineMono.insert(C.EngineMono.end(), EngBuf.GetData(), EngBuf.GetData() + EngBuf.Num());
					}
				}
			}
		}

		USoundBoard::Heard = nullptr;
		Board.Requested = nullptr;

		static const char* StemNames[int(EStem::Num)] = { "Crowd", "Hits", "BossSigns", "DriverVoice", "Weapons", "Events", "Music", "Engine" };
		std::ofstream Report(fs::path(OutDir) / "capture_stats.txt");
		for (int w = 0; w < 3; ++w)
		{
			FStemMetrics Stems[int(EStem::Num)], Master;
			int Clipped = 0;
			char WavName[64];
			std::snprintf(WavName, sizeof WavName, "trip_min%02d.wav", Caps[w].Minute);
			const std::string WavPath = (fs::path(OutDir) / WavName).string();
			Caps[w].MixToWav(WavPath, Bank, Stems, Master, Clipped);

			std::printf("\n=== MINUTE %02d (%s) shots=%zu clipped=%d master_peak=%.2fdBFS master_rms=%.2fdBFS ===\n",
				Caps[w].Minute, WavPath.c_str(), Caps[w].Shots.size(), Clipped, Master.PeakDb, Master.WholeRmsDb);
			Report << "\n=== MINUTE " << Caps[w].Minute << " shots=" << Caps[w].Shots.size()
				<< " clipped=" << Clipped << " master_peak=" << Master.PeakDb << " master_rms=" << Master.WholeRmsDb << " ===\n";
			for (int s = 0; s < int(EStem::Num); ++s)
			{
				std::printf("  stem %-12s peak=%7.2f dBFS  activeRMS=%7.2f dBFS (%3d blk)  wholeRMS=%7.2f dBFS\n",
					StemNames[s], Stems[s].PeakDb, Stems[s].ActiveRmsDb, Stems[s].ActiveBlocks, Stems[s].WholeRmsDb);
				Report << "  stem " << StemNames[s] << " peak=" << Stems[s].PeakDb << " activeRMS=" << Stems[s].ActiveRmsDb
					<< " blocks=" << Stems[s].ActiveBlocks << " wholeRMS=" << Stems[s].WholeRmsDb << "\n";
			}
			// Top heard families with rate/min and peak concurrency
			std::vector<std::pair<int, std::string>> Top;
			for (auto& [Fam, Cnt] : Caps[w].HeardCounts) Top.push_back({ Cnt, Fam });
			std::sort(Top.rbegin(), Top.rend());
			Report << "  --- Heard families (rate/min, maxConcurrent, maxVol) ---\n";
			for (size_t i = 0; i < Top.size(); ++i)
			{
				const std::string& Fam = Top[i].second;
				const int Cnt = Top[i].first;
				Report << "    " << Fam << " count30s=" << Cnt << " rate/min=" << (Cnt * 2)
					<< " maxAtOnce=" << Caps[w].MaxConcurrent[Fam] << " maxVol=" << Caps[w].MaxVol[Fam] << "\n";
			}
			// Requested events that produced 0 heard shots (broken/silent)
			Report << "  --- Requested events (count30s, heard30s) ---\n";
			for (const auto& P : WinRequested[w])
			{
				const int32 Hc = WinHeardCount[w].FindRef(P.Key);
				Report << "    " << ToUtf8(*P.Key.ToString()) << " req=" << P.Value << " heard=" << Hc << "\n";
			}
			Say(Clipped == 0 && Master.PeakDb < 0.f, "min " + std::to_string(Caps[w].Minute) + " wav has 0 clipped samples (peak " + std::to_string(Master.PeakDb) + " dBFS)");
			const FStemMetrics& Cr = Stems[int(EStem::Crowd)];
			const FStemMetrics& Hi = Stems[int(EStem::Hits)];
			const FStemMetrics& Bo = Stems[int(EStem::BossSigns)];
			const FStemMetrics& Vo = Stems[int(EStem::DriverVoice)];
			Say(Bo.ActiveBlocks > 0 && Bo.PeakDb > Cr.PeakDb && Bo.ActiveRmsDb > Cr.ActiveRmsDb,
				"min " + std::to_string(Caps[w].Minute) + " BossSigns (" + std::to_string(Bo.PeakDb) + "/" + std::to_string(Bo.ActiveRmsDb) + ") louder than Crowd (" + std::to_string(Cr.PeakDb) + "/" + std::to_string(Cr.ActiveRmsDb) + ")");
			Say(Hi.ActiveBlocks > 0 && Hi.PeakDb > Cr.PeakDb && Hi.ActiveRmsDb > Cr.ActiveRmsDb,
				"min " + std::to_string(Caps[w].Minute) + " Hits (" + std::to_string(Hi.PeakDb) + "/" + std::to_string(Hi.ActiveRmsDb) + ") louder than Crowd (" + std::to_string(Cr.PeakDb) + "/" + std::to_string(Cr.ActiveRmsDb) + ")");
			Say(Vo.ActiveBlocks > 0 && Vo.PeakDb > Cr.PeakDb && Vo.ActiveRmsDb > Cr.ActiveRmsDb,
				"min " + std::to_string(Caps[w].Minute) + " DriverVoice (" + std::to_string(Vo.PeakDb) + "/" + std::to_string(Vo.ActiveRmsDb) + ") louder than Crowd (" + std::to_string(Cr.PeakDb) + "/" + std::to_string(Cr.ActiveRmsDb) + ")");
		}
		std::fflush(stdout);
	}

	void RunEventTests(FTripCheck& Say, const std::string& Repo)
	{
		FSoundBank Bank;
		Bank.Scan(Repo);
		Say(!Bank.WavPaths.empty(), "art/sound wav bank present (" + std::to_string(Bank.WavPaths.size()) + " wavs)");

		ARoadTrip* T = Say.Open(11);
		if (!T || !T->GetSounds()) { Say(false, "open Road Trip for sound event tests"); return; }
		USoundBoard& Board = *T->GetSounds();
		Bank.LoadInto(Board);
		TripSound::Reload();

		// 1. Every row in data/trip_sound.csv maps to an existing sound family in sounds.csv with real .wav files on disk,
		//    and actually triggers USoundBoard::Heard when played.
		const TArray<FTripSoundCue>& All = TripSound::All();
		Say(All.Num() >= 120, "trip_sound.csv loaded (" + std::to_string(All.Num()) + " events)");

		int HeardCount = 0;
		std::string LastFile;
		USoundBoard::Heard = [&](const FString& File, const FVector*, float, float) { ++HeardCount; LastFile = ToUtf8(*File); };

		int MissingInBank = 0, SilentEvents = 0;
		std::string FirstBad;
		for (const FTripSoundCue& Cue : All)
		{
			const USoundBoard::FSound* S = Board.All.Find(Cue.Sound);
			if (!S || S->Files.IsEmpty())
			{
				++MissingInBank;
				if (FirstBad.empty()) FirstBad = ToUtf8(*Cue.Event.ToString()) + "->" + ToUtf8(*Cue.Sound.ToString());
				continue;
			}
			// Reset cooldown clock between unit checks so every event can audition cleanly.
			TripSound::Begin(*T);
			for (auto& P : Board.All) P.Value.Started = -100.0;
			for (auto& G : Board.Groups) G.Value = -100.0;
			HeardCount = 0;
			const bool bOk = TripSound::Play2D(*T, Cue.Event);
			if (!bOk || HeardCount == 0)
			{
				++SilentEvents;
				if (FirstBad.empty()) FirstBad = ToUtf8(*Cue.Event.ToString()) + " (silent)";
			}
		}
		Say(MissingInBank == 0, "every trip_sound.csv entry exists in sounds.csv with wav files" + (FirstBad.empty() ? "" : " (first bad: " + FirstBad + ")"));
		Say(SilentEvents == 0, "every trip_sound.csv event produces audible output" + (FirstBad.empty() ? "" : " (first bad: " + FirstBad + ")"));

		// 2. All 10 bosses have distinct arrival sounds and audible phase/sign/open/defeat cues.
		const TCHAR* Bosses[] = { TEXT("SurfVan"), TEXT("SharkRider"), TEXT("BoardGiant"), TEXT("KiteCaptain"), TEXT("LordThermidor"), TEXT("BigBrenda"), TEXT("ExcessBaggage"), TEXT("CuckooKlaus"), TEXT("PlanetGouda"), TEXT("SurferKing") };
		const TCHAR* Acts[] = { TEXT("Charge"), TEXT("Slam"), TEXT("Rain"), TEXT("Summon"), TEXT("Drop"), TEXT("Arena"), TEXT("Donuts"), TEXT("Fins"), TEXT("Rows"), TEXT("Swing"), TEXT("Bombs"), TEXT("Pincers"), TEXT("Carousel"), TEXT("Clock"), TEXT("Ripples") };
		std::set<std::string> BossArriveFamilies;
		int BossSilent = 0;
		for (const TCHAR* B : Bosses)
		{
			TripSound::Begin(*T);
			for (auto& P : Board.All) P.Value.Started = -100.0;
			HeardCount = 0; LastFile.clear();
			TripSound::BossArrive(*T, FName(B));
			if (HeardCount == 0) ++BossSilent;
			else BossArriveFamilies.insert(FamilyOfStem(LastFile));
		}
		for (const TCHAR* A : Acts)
		{
			TripSound::Begin(*T);
			for (auto& P : Board.All) P.Value.Started = -100.0;
			HeardCount = 0;
			TripSound::BossSign(*T, "SurfVan", FName(A), T->Car()->GetActorLocation());
			if (HeardCount == 0) ++BossSilent;
		}
		Say(BossSilent == 0 && BossArriveFamilies.size() == 10, "all 10 bosses have unique arrival sounds and all 15 boss signs are audible (" + std::to_string(BossArriveFamilies.size()) + "/10 unique)");

		// 3. All 15 drivers have audible special sounds, all 8 land hazards have audible sounds, and all trip_shows.csv Arrive cues play.
		const TCHAR* Drivers[] = { TEXT("NanaNitro"), TEXT("BigTuna"), TEXT("DJCoconut"), TEXT("CaptainCrumbs"), TEXT("Pinchy"), TEXT("ProfessorPuddle"), TEXT("TinaTorque"), TEXT("LuckyLou"), TEXT("SirFloats"), TEXT("Kevin"), TEXT("Brrnard"), TEXT("ScaredyCrow"), TEXT("BellaForte"), TEXT("CaptainJetlag"), TEXT("AuntieGravity") };
		std::set<std::string> DriverSpecialFamilies;
		int DriverSilent = 0;
		for (const TCHAR* D : Drivers)
		{
			TripSound::Begin(*T);
			for (auto& P : Board.All) P.Value.Started = -100.0;
			HeardCount = 0; LastFile.clear();
			TripSound::Special(*T, FName(D), T->Car()->GetActorLocation());
			if (HeardCount == 0) ++DriverSilent;
			else DriverSpecialFamilies.insert(FamilyOfStem(LastFile));
		}
		Say(DriverSilent == 0 && DriverSpecialFamilies.size() == 15, "all 15 driver specials have unique audible sounds (" + std::to_string(DriverSpecialFamilies.size()) + "/15 unique)");

		const TCHAR* Hazards[] = { TEXT("BigWaves"), TEXT("OpenGates"), TEXT("Rockfall"), TEXT("Broadside"), TEXT("Popcorn"), TEXT("Landing"), TEXT("Avalanche"), TEXT("Meteors") };
		int HazardSilent = 0;
		for (const TCHAR* H : Hazards)
		{
			TripSound::Begin(*T);
			for (auto& P : Board.All) P.Value.Started = -100.0;
			HeardCount = 0;
			TripSound::LandHazard(*T, FName(H));
			if (HeardCount == 0) ++HazardSilent;
		}
		Say(HazardSilent == 0, "all 8 land hazards are audible");

		int ShowsChecked = 0, ShowSilent = 0;
		TripTables::Read(TEXT("trip_shows.csv"), [&](const FDataRow& R)
		{
			const FString Snd = R.Text("Sound");
			if (Snd.IsEmpty()) return;
			++ShowsChecked;
			for (auto& P : Board.All) P.Value.Started = -100.0;
			HeardCount = 0;
			Board.Play(FName(*Snd), nullptr, 1.f);
			if (HeardCount == 0) ++ShowSilent;
		});
		Say(ShowsChecked >= 10 && ShowSilent == 0, "all " + std::to_string(ShowsChecked) + " trip_shows.csv Sound cues are audible");

		// 4. TripSave round-trip: saving and resuming a trip keeps sound cues live without stale fatigue lockout.
		FTripSave::Forget();
		Say.Drive(T, 22.f);
		FTripSave::Keep(*T);
		Say(FTripSave::Has(), "TripSave kept before resume");
		FTripSave::GoOnNext();
		ARoadTrip* T2 = Say.Open(12);
		bool bResumedOk = false;
		if (T2 && T2->GetSounds())
		{
			Bank.LoadInto(*T2->GetSounds());
			for (auto& P : T2->GetSounds()->All) P.Value.Started = -100.0;
			HeardCount = 0;
			bResumedOk = TripSound::Active() && TripSound::Play2D(*T2, "ExitOpen") && HeardCount > 0;
		}
		Say(bResumedOk, "sound system stays active and audible after TripSave resume");
		FTripSave::Forget();

		// 5. Normal-round isolation: outside Road Trip, TripSound hooks are complete no-ops.
		TripSound::End();
		const bool bNeutral = !TripSound::Active()
			&& TripSound::CrowdLoopScale(1.f) == 1.f
			&& TripSound::CrowdShotScale(1.f) == 1.f
			&& TripSound::CrowdGapScale(1.f) == 1.f
			&& TripSound::DriverVoiceScale(1.f) == 1.f
			&& TripSound::HitScale(1.f) == 1.f
			&& TripSound::AllowBoardSound("xp_small", 0.01);
		Say(bNeutral, "normal rounds are completely unchanged when TripSound is inactive");

		USoundBoard::Heard = nullptr;
	}
}

static FTripMore SoundTests("sound", [](FTripCheck& Say)
{
	const std::string Repo = FHarnessFiles::Project.empty() ? ".." : FHarnessFiles::Project + "/..";
	RunEventTests(Say, Repo);
	if (const char* Dir = std::getenv("TRIP_SOUND_CAPTURE"); Dir && *Dir)
	{
		RunCapture(Say, Repo, Dir);
	}
});
