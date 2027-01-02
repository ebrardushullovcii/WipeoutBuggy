#pragma once
#include <atomic>
#include <cstdint>
#include <mutex>
#include <string>
#include <unordered_map>

struct FHarnessAllocSite
{
	uintptr_t Pc0 = 0, Pc1 = 0, Pc2 = 0;
	uint64_t Count = 0, Bytes = 0;
};

struct FHarnessBatchStat
{
	uint64_t Batches = 0, Transforms = 0;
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
	static inline std::mutex BatchMu;
	static inline std::unordered_map<std::string, FHarnessBatchStat> BatchByPool;

	static void RecordInstBatch(const char* CompClass, const char* OwnerClass, const std::string& MeshName, uint64_t Tfs)
	{
		if (!bTraceAllocs.load(std::memory_order_relaxed)) return;
		std::string Key = std::string(OwnerClass ? OwnerClass : "?") + "::" + (CompClass ? CompClass : "?") + "/" + (MeshName.empty() ? "?" : MeshName);
		std::lock_guard<std::mutex> Lock(BatchMu);
		FHarnessBatchStat& S = BatchByPool[Key];
		++S.Batches;
		S.Transforms += Tfs;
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
		{
			std::lock_guard<std::mutex> Lock(BatchMu);
			BatchByPool.clear();
		}
	}
};
