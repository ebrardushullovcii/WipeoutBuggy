#pragma once
#include "FrameCost.h"
#include "HarnessCounters.h"
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#if !defined(_WIN32)
#include <dlfcn.h>
#endif
#include <string>
#include <unordered_map>
#include <vector>
#ifdef __APPLE__
#include <libproc.h>
#include <unistd.h>
#else
#include <time.h>
#endif

// Optional sidecar for direct 'play job' runs. Never put timings in the deterministic result.
// Measure only the world step. Watch(), checksums and writing the previous row stay outside.
class FStepCost
{
	FILE* File = nullptr;
	std::string OutPath;
	uint64_t Before = 0;
	double PartMs[FFrameCost::Num] = {};
	double FullPartMs[FFrameCost::Num] = {};
	double BetweenPartMs[FFrameCost::Num] = {};
	uint64_t TotalCost = 0;
	uint64_t FullCost = 0;
	uint64_t BetweenCost = 0;
	int32 Steps = 0;
	int32 FullSteps = 0;
	int32 BetweenSteps = 0;

	static uint64_t Read()
	{
#ifdef __APPLE__
		rusage_info_v4 R{};
		if (proc_pid_rusage(getpid(), RUSAGE_INFO_V4, reinterpret_cast<rusage_info_t*>(&R)) == 0)
			return R.ri_instructions;
#else
		timespec T{};
		if (clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &T) == 0)
			return uint64_t(T.tv_sec) * 1000000000 + T.tv_nsec;
#endif
		return 0;
	}

public:
	explicit FStepCost(const std::string& Out) : OutPath(Out)
	{
		const char* Enabled = std::getenv("HARNESS_STEP_COST");
		if (!Enabled || *Enabled != '1') return;
		File = std::fopen((Out + ".csv").c_str(), "w");
		if (!File) { std::perror("HARNESS_STEP_COST"); return; }
		FHarnessCounters::Reset();
		const char* TraceA = std::getenv("HARNESS_ALLOC_TOP");
		FHarnessCounters::bTraceAllocs.store(TraceA && *TraceA == '1', std::memory_order_relaxed);
#ifdef __APPLE__
		const char* Unit = "instructions";
#else
		const char* Unit = "cpu_ns";
#endif
		std::fprintf(File, "step,%s,wave,alive,towers,weapons,boss,opened,merged,between\n", Unit);
	}
	~FStepCost()
	{
		if (!File) return;
		std::fclose(File);
		if (FILE* P = std::fopen((OutPath + ".parts.json").c_str(), "w"))
		{
			std::fprintf(P, "{\"steps\":%d,\"total\":%llu,\"full_steps\":%d,\"full_total\":%llu,\"between_steps\":%d,\"between_total\":%llu,\"counters\":{\"phys_moves\":%llu,\"phys_col_toggles\":%llu,\"phys_movable_bodies\":%llu,\"inst_batches\":%llu,\"inst_transforms\":%llu,\"inst_prev_transforms\":%llu,\"inst_custom_calls\":%llu,\"inst_custom_floats\":%llu,\"inst_render_dirty\":%llu,\"tower_groups\":%llu,\"allocs\":%llu,\"frees\":%llu,\"alloc_bytes\":%llu,\"ray_casts\":%llu,\"overlaps\":%llu},\"parts\":{",
				Steps, (unsigned long long)TotalCost,
				FullSteps, (unsigned long long)FullCost,
				BetweenSteps, (unsigned long long)BetweenCost,
				(unsigned long long)FHarnessCounters::PhysMoves.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::PhysColToggles.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::PhysMovableBodies.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstBatches.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstTransforms.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstPrevTransforms.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstCustomCalls.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstCustomFloats.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstRenderDirty.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::TowerGroups.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::Allocs.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::Frees.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::AllocBytes.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::RayCasts.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::Overlaps.load(std::memory_order_relaxed));
			for (int32 i = 0; i < FFrameCost::Num; ++i)
			{
				std::string Name = ToUtf8(FFrameCost::Name(i));
				std::fprintf(P, "%s\"%s\":%.4f", i ? "," : "", Name.c_str(), PartMs[i]);
			}
			std::fprintf(P, "},\"full_parts\":{");
			for (int32 i = 0; i < FFrameCost::Num; ++i)
			{
				std::string Name = ToUtf8(FFrameCost::Name(i));
				std::fprintf(P, "%s\"%s\":%.4f", i ? "," : "", Name.c_str(), FullPartMs[i]);
			}
			std::fprintf(P, "},\"between_parts\":{");
			for (int32 i = 0; i < FFrameCost::Num; ++i)
			{
				std::string Name = ToUtf8(FFrameCost::Name(i));
				std::fprintf(P, "%s\"%s\":%.4f", i ? "," : "", Name.c_str(), BetweenPartMs[i]);
			}
			std::fprintf(P, "}}\n");
			std::fclose(P);
		}
		if (FHarnessCounters::bTraceAllocs.load(std::memory_order_relaxed))
		{
			FHarnessCounters::bTraceAllocs.store(false, std::memory_order_relaxed);
			uintptr_t Base = 0;
#if !defined(_WIN32)
			Dl_info Info{};
			if (dladdr((const void*)&FHarnessCounters::Reset, &Info)) Base = uintptr_t(Info.dli_fbase);
#endif
			std::vector<FHarnessCounters::FAllocSite> Top;
			for (size_t i = 0; i < FHarnessCounters::AllocSiteCap; ++i)
				if (FHarnessCounters::AllocSites[i].Count > 0) Top.push_back(FHarnessCounters::AllocSites[i]);
			std::sort(Top.begin(), Top.end(), [](const auto& A, const auto& B) { return A.Count > B.Count; });
			if (FILE* AF = std::fopen((OutPath + ".allocs.txt").c_str(), "w"))
			{
				const size_t Lim = std::min<size_t>(Top.size(), 40);
				for (size_t i = 0; i < Lim; ++i)
				{
					const auto& S = Top[i];
					auto Rel = [Base](uintptr_t P) -> unsigned long long { return (P > Base && P - Base < (1ULL << 32)) ? (unsigned long long)(P - Base) : 0ULL; };
					std::fprintf(AF, "%llu %llu 0x%llx 0x%llx 0x%llx\n",
						(unsigned long long)S.Count, (unsigned long long)S.Bytes, Rel(S.Pc0), Rel(S.Pc1), Rel(S.Pc2));
				}
				std::fclose(AF);
			}
			std::unordered_map<std::string, std::pair<uint64_t, uint64_t>> MergedBatches;
			for (size_t i = 0; i < FHarnessCounters::BatchSiteCap; ++i)
			{
				const FHarnessBatchSite& S = FHarnessCounters::BatchSites[i];
				if (S.Batches == 0) continue;
				auto& Agg = MergedBatches[S.Label[0] ? S.Label : "?"];
				Agg.first += S.Batches;
				Agg.second += S.Transforms;
			}
			std::vector<std::pair<std::string, std::pair<uint64_t, uint64_t>>> BTop(MergedBatches.begin(), MergedBatches.end());
			std::sort(BTop.begin(), BTop.end(), [](const auto& A, const auto& B) { return A.second.first > B.second.first; });
			if (FILE* BF = std::fopen((OutPath + ".batches.txt").c_str(), "w"))
			{
				const size_t Lim = std::min<size_t>(BTop.size(), 30);
				for (size_t i = 0; i < Lim; ++i)
					std::fprintf(BF, "%llu %llu %s\n", (unsigned long long)BTop[i].second.first, (unsigned long long)BTop[i].second.second, BTop[i].first.c_str());
				std::fclose(BF);
			}
		}
	}
	void Begin()
	{
		if (!File) return;
		FFrameCost::NextFrame();
		FHarnessCounters::bActive.store(true, std::memory_order_relaxed);
		Before = Read();
	}

	void End(int Step, const ARoundGame& Game, bool bBetween = false)
	{
		if (!File) return;
		const uint64_t After = Read();
		FHarnessCounters::bActive.store(false, std::memory_order_relaxed);
		if (const UWorld* W = Game.GetWorld())
		{
			uint64_t Mov = 0;
			for (const UPrimitiveComponent* P : W->Solids_)
				if (P && !P->Rigid && !P->bDisableCollision && P->Mobility == EComponentMobility::Movable && P->GetCollisionEnabled() != ECollisionEnabled::NoCollision)
					++Mov;
			FHarnessCounters::PhysMovableBodies.store(Mov, std::memory_order_relaxed);
		}
		if (const FTowerArt* Art = Game.TowerVisualsOrNull())
		{
			int32 Parts = 0, Groups = 0;
			Art->Count(Parts, Groups);
			FHarnessCounters::TowerGroups.store(uint64_t(Groups), std::memory_order_relaxed);
		}
		FFrameCost::NextFrame();
		const uint64_t Delta = Before && After > Before ? After - Before : 0;
		TotalCost += Delta;
		++Steps;
		if (bBetween) { BetweenCost += Delta; ++BetweenSteps; }
		else { FullCost += Delta; ++FullSteps; }
		for (int32 i = 0; i < FFrameCost::Num; ++i)
		{
			PartMs[i] += FFrameCost::Last[i];
			if (bBetween) BetweenPartMs[i] += FFrameCost::Last[i];
			else FullPartMs[i] += FFrameCost::Last[i];
		}
		const ACrowd* Crowd = Game.Crowd();
		const AArsenal* Arms = Game.Arms();
		std::fprintf(File, "%d,%llu,%d,%d,%d,%d,%d,%d,%d,%d\n", Step,
			(unsigned long long)Delta, Game.Wave(),
			Crowd ? Crowd->Alive() : 0, Game.AllTowers().Num(), Arms ? Arms->Load.Weapons.Num() : 0,
			Crowd && Crowd->Boss() ? 1 : 0, Game.Loot() ? Game.Loot()->Opened : 0, Arms ? Arms->Load.Merged.Num() : 0,
			bBetween ? 1 : 0);
	}
};
