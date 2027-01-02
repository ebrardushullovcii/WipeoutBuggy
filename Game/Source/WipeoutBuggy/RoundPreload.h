#pragma once

class ARoundGame;

/**
 * Warms meshes, textures, strip materials and instance pools before wave 1 begins
 * so mid-round spawns and weapon fires never stall on synchronous disk loads or shader/mesh compilation.
 */
namespace RoundPreload
{
	/** Enabled by default; can be toggled in F1 ("What costs speed") for fresh rounds. */
	/** OnDemand: everything when it's first shown. Everything: all there is, before the first picture. Round: only what the round can show, in the background, see RoundArt.h. */
	enum class EHow : uint8 { OnDemand, Everything, Round };
	inline EHow How = EHow::Round;

	void Warmup(ARoundGame& Round);
	/** How many things are still on their way. */
	int32 Left();
	/** The names of everything in /Game/Art/<Folder>. */
	const TArray<FString>& NamesIn(const TCHAR* Folder);
	/** Whether one of them is there. Asking the disk for each of hundreds that could be there is much slower. */
	bool IsIn(const TCHAR* Folder, const FString& Name);
}
