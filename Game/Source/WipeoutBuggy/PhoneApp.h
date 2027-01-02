#pragma once

#include "CoreMinimal.h"
#include "RaceSetup.h"
#include "RaceClub.h"
#include "SafeFile.h"

class UProfile;
class UWorld;

/**
 * Saves an interrupted race so that if iOS kills the app in the background, "Continue" on the title
 * restarts that race cleanly without disturbing any saved defense round underneath.
 */
class FRaceResume
{
public:
	static FRaceResume& Get();

	/** Record the active race right away (on start and before entering background), with what it is driven for. */
	void Keep(FName InRace);
	/** Clear once the race finishes, the player leaves, or a new defense round starts. */
	void Clear();
	/** Saved race name, or NAME_None. Lazily loads Race.json beside Profile.json. */
	FName Pending();
	/** The same race again. A cup goes by its card in the save, and a race of the day is today's. */
	FRaceStart Start(const UProfile& Me);
	/** True when a valid, playable race is waiting to be continued. */
	bool Has(const UProfile& Me);
	/** Reload on next query (for tests switching -ProfileDir=). */
	void Reset();

private:
	FRaceResume() : File(TEXT("Race"), FSafeFile::IsTest()) {}
	void Open();

	FSafeFile File;
	FString LastFolder;
	FName Race = NAME_None;
	FRaceStart What;
	bool bRead = false, bLastTest = false;
};

/**
 * iPhone app lifecycle citizenship:
 * - Screen auto-lock: stays awake during active play (round or race), sleeps when idle on menus/pause.
 * - Audio session & other-app music: obeys Silent switch (Ambient), ducks our music when another app plays
 *   music/podcasts while keeping effects, and recovers cleanly from headphone/AirPods route changes & interruptions.
 * - Low-memory warnings: proactively saves, trims reloadable UI/streaming/GC/RHI caches instead of Jetsam kill.
 * - PS5 / Bluetooth controller style detection & connect/disconnect tracking.
 * - 180-degree landscape rotation epoch so touch stick/look absorb coordinate flips without jumping.
 *
 * On PC everything is a no-op unless driven via F1 test controls or -faketouches.
 */
namespace FPhoneApp
{
	/** Install iOS observers (audio session, memory warning, orientation, controllers). Safe to call repeatedly. */
	void Init();

	/** Screen auto-lock: true while actively playing (round/race), false on menus/pause/results. */
	void SetPlaying(bool bPlaying);
	bool IsKeepingAwake();

	/** Multiplier (0..1) for all game music. 0 while another app (Music/Spotify/Podcasts) plays audio. */
	float MusicScale();
	bool IsOtherMusicPlaying();

	/** Gamepad presence on phone (ground truth including iOS GCController + F1 simulation override). */
	bool HasPad();
	/** Refresh FGameSettings::ActiveStyle from attached Apple controllers (PlayStation/Xbox/Switch). */
	void SyncPadStyle();

	/** Monotonic counter incremented on iOS landscape-left <-> landscape-right flips. */
	int32 OrientationEpoch();
	void NoteOrientationChanged();

	/** Release reloadable caches (UI textures, texture streaming, GC, RHI flush, OS trim) and proactively save. */
	void HandleMemoryWarning(UWorld* World = nullptr);
	int32 MemoryWarningCount();

	/** Register a world callback for proactive save on memory warning (latest active controller/menu). */
	void SetSaveHook(TFunction<void()> Hook);

	/** Human-readable status for F1 menu. */
	FString AudioRouteSummary();
	FString StatusSummary();

	// ---- F1 live test overrides (all default to off / real hardware)
	/** Pretend another app (Spotify/Apple Music) is playing: ducks game music, keeps effects. */
	extern bool bPretendOtherMusic;
	/** -1 asks hardware, 0 pretends no gamepad, 1 pretends PS5 controller connected. */
	extern int32 PretendPad;
}
