#pragma once
#include <atomic>
#include <cstdint>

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
	static inline std::atomic<uint64_t> Allocs{ 0 };
	static inline std::atomic<uint64_t> Frees{ 0 };
	static inline std::atomic<uint64_t> AllocBytes{ 0 };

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
		Allocs.store(0, std::memory_order_relaxed);
		Frees.store(0, std::memory_order_relaxed);
		AllocBytes.store(0, std::memory_order_relaxed);
	}
};
