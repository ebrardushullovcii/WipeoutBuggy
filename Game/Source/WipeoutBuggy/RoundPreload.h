#pragma once

class ARoundGame;

/**
 * Warms meshes, textures, strip materials and instance pools before wave 1 begins
 * so mid-round spawns and weapon fires never stall on synchronous disk loads or shader/mesh compilation.
 */
namespace RoundPreload
{
	/** Enabled by default; can be toggled in F1 ("What costs speed") for fresh rounds. */
	inline bool bEnabled = true;

	void Warmup(ARoundGame& Round);
}
