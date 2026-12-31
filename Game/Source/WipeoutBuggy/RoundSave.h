#pragma once

#include "CoreMinimal.h"
#include "SafeFile.h"

class ARoundGame;
class FJsonObject;
class UProfile;
struct FRoundCrowdCopy;

/**
 * One round, put away between two waves: map, difficulty, wave, tank, XP, towers, weapons, effects, car and driver. It lives in Round.json beside the profile.
 * It's written when a wave is cleared, when the world stands still between waves, and right before the next wave starts. Nothing is written in the middle of a fight,
 * so whoever leaves there starts that wave again. When a round ends, the file is emptied, so a lost round stays lost.
 * Keep takes an owned snapshot. SaveWriter expands the crowd, makes text and writes the file. Leaving waits for all three.
 * MenuContinue.cpp has the menu's side of it and the F1 page.
 */
class FRoundSave
{
public:
	static FRoundSave& Get();

	/** A round is waiting or being played, and the profile hasn't moved on since. */
	bool Has(const UProfile& Me);
	/** What's saved is the round that is being played right now. */
	bool IsOf(const ARoundGame& Round) const;
	/** Between two waves, with at least one of them done. */
	static bool CanKeep(const ARoundGame& Round);
	/** The player can leave this round and go on later. */
	bool CanWait(const ARoundGame& Round, const UProfile& Me);

	void Keep(const ARoundGame& Round, const UProfile& Me);
	/** Only while a level that is about to close still has all its actors. Later nothing is kept any more, so half a round never replaces a good one. */
	static inline bool bStillWhole = false;
	/** Waits until everything is in the files. For leaving a round and closing the game, never while somebody plays. */
	void Finish();
	/** Save and leave during a fight can retry the last checkpoint, never the live fight. */
	void FlushCheckpoint(const UProfile& Me);
	/** Right before a wave starts. */
	void BeforeWave(const ARoundGame& Round);
	/** Every frame, after the round was paid. */
	void Watch(const ARoundGame& Round, const UProfile& Me, float RealDt);
	/** The player leaves, and the round waits. */
	void Leave() { bLeft = true; }
	/** The round is over, or somebody started another one. */
	void Forget(const UProfile* Me = nullptr);
	/** Retires any waiting saved round, even while a guest moment or report is open. */
	void ClearWaiting(const UProfile* Me = nullptr);
	/** Starts the saved round where it was. False when this version of the game can't play it any more. */
	bool Load(ARoundGame& Round, UProfile& Me);
	/** Gives up a waiting round: the waves it cleared are paid now. */
	void CashIn(UProfile& Me);
	/** Stored in the same write as the win. Returning here never replays the payout. */
	static void KeepFinish(const ARoundGame& Round, UProfile& Me, int32 Paid);
	bool IsFinish(const UProfile& Me) const;
	void CompleteFinish(UProfile& Me, int32 Bonus);

	// ---- for reports, pictures and tests, never for the player's own file. See Moments.h
	/** The round as it is right now, also in the middle of a wave. The same as a saved round, and its part "moment" says where the car and every surfer are. */
	static TSharedRef<FJsonObject> Snap(const ARoundGame& Round, const UProfile& Me);
	/** Goes on from something like that, or from anybody's saved round. The player's own one keeps waiting. False when it belongs to another map or another version of the game. */
	bool LoadOther(ARoundGame& Round, const UProfile& Me, const TSharedRef<FJsonObject>& Given);
	/** The round that is on came from there, so it never takes the place of the player's own. */
	bool HasGuest() const;

	// ---- for the menus
	/** The wave that comes next: "wave 7", or "extra wave 3". */
	FString Line() const;
	FName Word(const TCHAR* Field) const;
	TArray<FName> Towers() const;
	int32 Cleared() const;
	bool IsEndless() const;
	int32 Worth(const UProfile& Me) const;

	// ---- for the F1 menu
	static inline bool bOn = true;
	/** What's in it, in a few words. */
	FString Told(const UProfile& Me);
	/** Saves, starts the round again from that, saves once more, and says what isn't the same. Nothing when all of it is. */
	FString Compare(ARoundGame& Round, const UProfile& Me);
	/** Wave 4 with towers, weapons, a chest and some damage, so there is something to save. */
	static void Example(ARoundGame& Round);
	/** That, and the towers that are hardest to bring back: merged on a slope, a ramp, and in endless two long paths. Says which of them found room. */
	static FString Tricky(ARoundGame& Round);

	/** The last try to write the file failed. It's tried again every few seconds. */
	bool bUnsaved = false;
	/** On the way to the map where the round was. The menus there go on with it. */
	bool bTravels = false;
	/** What it took of the picture, then the writer’s time preparing text and writing the files. */
	float LookMs = 0.f, TextMs = 0.f, FilesMs = 0.f;

private:
	FRoundSave();
	void Open();
	bool Restore(ARoundGame& Round, const UProfile& Me);
	void RestoreUnlockCount(UProfile& Me) const;
	/** With bWaits it comes back when the files are written. */
	void Write(bool bWaits, const UProfile* Me = nullptr);
	/** What the writer has to say, once it's done. */
	void Hear();
	static TSharedRef<FJsonObject> Picture(const ARoundGame& Round, const UProfile& Me, bool bMoment = false, FRoundCrowdCopy* Defer = nullptr);
	static void SaveCrowd(const ARoundGame& R, const TSharedRef<FJsonObject>& O, const TSharedRef<FJsonObject>& M, FRoundCrowdCopy* Defer = nullptr);
	static TArray<int32> PutCrowd(ARoundGame& R, const TSharedPtr<FJsonObject>& M);
	/** The car, the surfers and the wave from the part "moment". */
	static void PutMoment(ARoundGame& Round, const TSharedPtr<FJsonObject>& Moment, bool bHasDrive);

	FSafeFile File;
	/** The round itself, or nothing. */
	TSharedPtr<FJsonObject> Held;
	/** Only the per-surfer rows are deferred. The menu can read the rest immediately. */
	TSharedPtr<FRoundCrowdCopy> Deferred;
	TSharedPtr<FJsonObject> CompletePicture() const;
	/** How many ends of rounds the profile had paid when it was saved. An old file that turns up again doesn't fit any more. */
	int32 Rounds = 0;
	bool bRead = false, bLeft = false, bStood = false;
	/** The open chest's signs as they were at the last look, see ALootField::SignsChanged. */
	int32 SignsSeen = 0;
	float SinceTry = 0.f;
	TWeakObjectPtr<const ARoundGame> Of;
	int32 Serial = -1;
	/** Somebody else's round, and whether the player's own one waits meanwhile. */
	TWeakObjectPtr<const ARoundGame> Guest;
	bool bLoadsOther = false, bOwnWaits = false;
};
