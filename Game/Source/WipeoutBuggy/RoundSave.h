#pragma once

#include "CoreMinimal.h"
#include "SafeFile.h"

class ARoundGame;
class FJsonObject;
class UProfile;

/**
 * One round, put away between two waves: map, difficulty, wave, tank, XP, towers, weapons, effects, car and driver. It lives in Round.json beside the profile.
 * It's written when a wave is cleared, when the world stands still between waves, and right before the next wave starts. Nothing is written in the middle of a fight,
 * so whoever leaves there starts that wave again. When a round ends, the file is emptied, so a lost round stays lost.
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
	/** Right before a wave starts. */
	void BeforeWave(const ARoundGame& Round);
	/** Every frame, after the round was paid. */
	void Watch(const ARoundGame& Round, const UProfile& Me, float RealDt);
	/** The player leaves, and the round waits. */
	void Leave() { bLeft = true; }
	/** The round is over, or somebody started another one. */
	void Forget();
	/** Starts the saved round where it was. False when this version of the game can't play it any more. */
	bool Load(ARoundGame& Round, const UProfile& Me);
	/** Gives up a waiting round: the waves it cleared are paid now. */
	void CashIn(UProfile& Me);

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
	float WriteMs = 0.f;

private:
	FRoundSave();
	void Open();
	void Write();
	static TSharedRef<FJsonObject> Picture(const ARoundGame& Round, const UProfile& Me);
	/** The car, the surfers and the wave from the part "moment". */
	static void PutMoment(ARoundGame& Round, const TSharedPtr<FJsonObject>& Moment);

	FSafeFile File;
	/** The round itself, or nothing. */
	TSharedPtr<FJsonObject> Held;
	/** How many rounds the profile had finished when it was saved. An old file that turns up again doesn't fit any more. */
	int32 Rounds = 0;
	bool bRead = false, bLeft = false, bStood = false;
	float SinceTry = 0.f;
	TWeakObjectPtr<const ARoundGame> Of;
	int32 Serial = -1;
	/** Somebody else's round, and whether the player's own one waits meanwhile. */
	TWeakObjectPtr<const ARoundGame> Guest;
	int32 GuestSerial = -1;
	bool bLoadsOther = false, bOwnWaits = false;
};
