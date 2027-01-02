#pragma once
#include <atomic>
#include <cstdint>
#include <cstdio>

struct FHarnessAllocSite
{
	uintptr_t Pc0 = 0, Pc1 = 0, Pc2 = 0;
	uint64_t Count = 0, Bytes = 0;
};

struct FHarnessBatchSite
{
	uintptr_t Key = 0;
	uint64_t Batches = 0, Transforms = 0;
	char Label[72] = {};
};

/** Per-step counters for iOS CPU work that the headless harness can count directly (physics tree mutations, instance updates, heap allocations). */
struct FHarnessCounters
{
	static inline std::atomic<bool> bActive{ false };
	static inline std::atomic<uint64_t> PhysMoves{ 0 };
	static inline std::atomic<uint64_t> PhysColToggles{ 0 };
	static inline std::atomic<uint64_t> PhysMovableBodies{ 0 };
	static inline std::atomic<uint64_t> InstBatches{ 0 };
	static inline std::atomic<uint64_t> InstTransforms{ 0 };
	static inline std::atomic<uint64_t> InstPrevTransforms{ 0 };
	static inline std::atomic<uint64_t> InstCustomCalls{ 0 };
	static inline std::atomic<uint64_t> InstCustomFloats{ 0 };
	static inline std::atomic<uint64_t> InstRenderDirty{ 0 };
	static inline std::atomic<uint64_t> TowerGroups{ 0 };
	static inline std::atomic<uint64_t> Allocs{ 0 };
	static inline std::atomic<uint64_t> Frees{ 0 };
	static inline std::atomic<uint64_t> AllocBytes{ 0 };
	static inline std::atomic<uint64_t> RayCasts{ 0 };
	static inline std::atomic<uint64_t> Overlaps{ 0 };
	static inline std::atomic<bool> bTraceAllocs{ false };

	using FAllocSite = FHarnessAllocSite;
	static constexpr size_t AllocSiteCap = 8192;
	static inline FAllocSite AllocSites[AllocSiteCap] = {};

	static constexpr size_t BatchSiteCap = 4096;
	static inline FHarnessBatchSite BatchSites[BatchSiteCap] = {};

	static FHarnessBatchSite* FindOrAddBatch(uintptr_t Key, bool& bOutNew)
	{
		size_t Idx = size_t((Key * 11400714819323198485ULL) >> 20) & (BatchSiteCap - 1);
		for (size_t Probe = 0; Probe < 64; ++Probe)
		{
			FHarnessBatchSite& S = BatchSites[(Idx + Probe) & (BatchSiteCap - 1)];
			if (S.Key == Key) { bOutNew = false; return &S; }
			if (S.Key == 0) { S.Key = Key; bOutNew = true; return &S; }
		}
		bOutNew = false;
		return nullptr;
	}

	static void RecordAlloc(uintptr_t Pc0, uintptr_t Pc1, uintptr_t Pc2, uint64_t Size)
	{
		uint64_t H = (Pc0 * 11400714819323198485ULL) ^ (Pc1 * 14029467366897019727ULL) ^ (Pc2 * 1609587929392839161ULL);
		size_t Idx = size_t(H) & (AllocSiteCap - 1);
		for (size_t Probe = 0; Probe < 64; ++Probe)
		{
			FAllocSite& S = AllocSites[(Idx + Probe) & (AllocSiteCap - 1)];
			if (S.Count == 0 || (S.Pc0 == Pc0 && S.Pc1 == Pc1 && S.Pc2 == Pc2))
			{
				S.Pc0 = Pc0; S.Pc1 = Pc1; S.Pc2 = Pc2;
				++S.Count;
				S.Bytes += Size;
				return;
			}
		}
	}

	static void Reset()
	{
		PhysMoves.store(0, std::memory_order_relaxed);
		PhysColToggles.store(0, std::memory_order_relaxed);
		PhysMovableBodies.store(0, std::memory_order_relaxed);
		InstBatches.store(0, std::memory_order_relaxed);
		InstTransforms.store(0, std::memory_order_relaxed);
		InstPrevTransforms.store(0, std::memory_order_relaxed);
		InstCustomCalls.store(0, std::memory_order_relaxed);
		InstCustomFloats.store(0, std::memory_order_relaxed);
		InstRenderDirty.store(0, std::memory_order_relaxed);
		TowerGroups.store(0, std::memory_order_relaxed);
		Allocs.store(0, std::memory_order_relaxed);
		Frees.store(0, std::memory_order_relaxed);
		AllocBytes.store(0, std::memory_order_relaxed);
		RayCasts.store(0, std::memory_order_relaxed);
		Overlaps.store(0, std::memory_order_relaxed);
		for (size_t i = 0; i < AllocSiteCap; ++i) AllocSites[i] = FAllocSite{};
		for (size_t i = 0; i < BatchSiteCap; ++i) BatchSites[i] = FHarnessBatchSite{};
	}
};
