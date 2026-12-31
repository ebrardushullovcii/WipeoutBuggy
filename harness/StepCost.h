#pragma once
#include "FrameCost.h"
#include "HarnessCounters.h"
#include <cstdio>
#include <cstdlib>
#include <string>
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
	uint64_t TotalCost = 0;
	int32 Steps = 0;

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
#ifdef __APPLE__
		const char* Unit = "instructions";
#else
		const char* Unit = "cpu_ns";
#endif
		std::fprintf(File, "step,%s,wave,alive,towers,weapons,boss,opened,merged\n", Unit);
	}
	~FStepCost()
	{
		if (!File) return;
		std::fclose(File);
		if (FILE* P = std::fopen((OutPath + ".parts.json").c_str(), "w"))
		{
			std::fprintf(P, "{\"steps\":%d,\"total\":%llu,\"counters\":{\"phys_moves\":%llu,\"phys_col_toggles\":%llu,\"phys_movable_bodies\":%llu,\"inst_batches\":%llu,\"inst_transforms\":%llu,\"inst_prev_transforms\":%llu,\"inst_custom_calls\":%llu,\"inst_custom_floats\":%llu,\"inst_render_dirty\":%llu,\"allocs\":%llu,\"frees\":%llu,\"alloc_bytes\":%llu},\"parts\":{",
				Steps, (unsigned long long)TotalCost,
				(unsigned long long)FHarnessCounters::PhysMoves.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::PhysColToggles.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::PhysMovableBodies.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstBatches.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstTransforms.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstPrevTransforms.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstCustomCalls.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstCustomFloats.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::InstRenderDirty.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::Allocs.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::Frees.load(std::memory_order_relaxed),
				(unsigned long long)FHarnessCounters::AllocBytes.load(std::memory_order_relaxed));
			for (int32 i = 0; i < FFrameCost::Num; ++i)
			{
				std::string Name = ToUtf8(FFrameCost::Name(i));
				std::fprintf(P, "%s\"%s\":%.4f", i ? "," : "", Name.c_str(), PartMs[i]);
			}
			std::fprintf(P, "}}\n");
			std::fclose(P);
		}
	}
	void Begin()
	{
		if (!File) return;
		FFrameCost::NextFrame();
		FHarnessCounters::bActive.store(true, std::memory_order_relaxed);
		Before = Read();
	}

	void End(int Step, const ARoundGame& Game)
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
		FFrameCost::NextFrame();
		const uint64_t Delta = Before && After > Before ? After - Before : 0;
		TotalCost += Delta;
		++Steps;
		for (int32 i = 0; i < FFrameCost::Num; ++i) PartMs[i] += FFrameCost::Last[i];
		const ACrowd* Crowd = Game.Crowd();
		const AArsenal* Arms = Game.Arms();
		std::fprintf(File, "%d,%llu,%d,%d,%d,%d,%d,%d,%d\n", Step,
			(unsigned long long)Delta, Game.Wave(),
			Crowd ? Crowd->Alive() : 0, Game.AllTowers().Num(), Arms ? Arms->Load.Weapons.Num() : 0,
			Crowd && Crowd->Boss() ? 1 : 0, Game.Loot() ? Game.Loot()->Opened : 0, Arms ? Arms->Load.Merged.Num() : 0);
	}
};
