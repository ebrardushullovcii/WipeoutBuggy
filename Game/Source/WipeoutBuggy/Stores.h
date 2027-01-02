#pragma once

#include "CoreMinimal.h"

struct FTrophy;

/** One line of a leaderboard. */
struct FStoreRow
{
	int32 Rank = 0, Score = 0;
	FString Who;
	bool bMe = false;
};

/**
 * What the game wants from the shop it was bought in: Steam, the App Store, or nobody.
 * Nothing else in the game knows which one it is. Everything here may fail or stay away, and then the game goes on without it:
 * what was earned is in Trophies.json, and FTrophyDesk hands it over whenever somebody is there to take it.
 * StoreSteam.cpp and StoreApple.cpp hold the real ones, docs/store-features.md says how it fits together.
 */
class IGameStore
{
public:
	virtual ~IGameStore() = default;
	/** For signs and the F1 menu: "Steam". Empty for nobody. */
	virtual FString Name() const { return FString(); }
	/** Every frame, in real seconds. */
	virtual void Tick(float) {}

	// ---- achievements
	/** Somebody is signed in, and it's known what they already have. Nothing is handed over before. */
	virtual bool IsReady() const { return false; }
	/** Who is signed in. Only ever compared with an earlier one and never shown. */
	virtual FString Player() const { return FString(); }
	virtual bool Has(const FTrophy&) const { return false; }
	virtual void Give(const FTrophy&) {}
	/** How far something is that isn't earned yet. */
	virtual void Progress(const FTrophy&, double /*Now*/, double /*Need*/) {}
	/** After a few of those: the store may send them now. */
	virtual void Flush() {}
	/** For F1: takes all of them back, in the store too. */
	virtual void Forget() {}

	// ---- leaderboards
	/** False when it can't take one right now. Done says whether it arrived. The store keeps the better of two scores. */
	virtual bool Post(FName /*Board*/, int32 /*Score*/, bool /*bLowIsBest*/, TFunction<void(bool)> /*Done*/) { return false; }
	/** The top ten, or the player's friends. False when it can't ask right now. */
	virtual bool Ask(FName /*Board*/, bool /*bLowIsBest*/, bool /*bFriends*/, TFunction<void(bool, const TArray<FStoreRow>&)> /*Done*/) { return false; }

	// ---- cloud saves: every computer leaves one letter, and reads those of the others. See CloudSaves.h
	virtual bool HasCloud() const { return false; }
	/** Whether the cloud is the one of Player(). iCloud belongs to the phone, whoever plays in Game Center. */
	virtual bool IsPlayersCloud() const { return true; }
	/** All letters, by the computer they are from. */
	virtual TMap<FString, FString> Letters() { return {}; }
	virtual bool PutLetter(const FString& /*From*/, const FString& /*Text*/) { return false; }
	/** Goes up when letters came in while the game runs. */
	virtual int32 News() const { return 0; }
};

/** A store whose letters are files in a folder that the store itself keeps the same on all computers, as Steam does. */
class FFolderStore : public IGameStore
{
public:
	virtual TMap<FString, FString> Letters() override;
	virtual bool PutLetter(const FString& From, const FString& Text) override;

protected:
	/** Empty for no cloud right now. */
	virtual FString LetterFolder() const = 0;
};

/** For the F1 menu and for tests: takes everything, remembers it until the game closes, and can be unplugged. Its letters go to Cloud/Pretend beside the saves. */
class FPretendStore : public FFolderStore
{
public:
	virtual FString Name() const override { return TEXT("a pretend store"); }
	virtual bool IsReady() const override { return bPlugged; }
	virtual FString Player() const override { return Who; }
	virtual bool Has(const FTrophy& T) const override;
	virtual void Give(const FTrophy& T) override;
	virtual void Progress(const FTrophy& T, double Now, double Need) override;
	virtual void Forget() override { Given.Reset(); Far.Reset(); }
	virtual bool Post(FName Board, int32 Score, bool bLowIsBest, TFunction<void(bool)> Done) override;
	virtual bool Ask(FName Board, bool bLowIsBest, bool bFriends, TFunction<void(bool, const TArray<FStoreRow>&)> Done) override;
	virtual bool HasCloud() const override { return bPlugged; }

	static inline bool bPlugged = true;
	/** Tests put their own cloud here. */
	static inline FString Folder;
	FString Who = TEXT("nobody");
	TSet<FName> Given;
	TMap<FName, double> Far;
	TMap<FName, int32> Scores;
	int32 Gifts = 0;

protected:
	virtual FString LetterFolder() const override;
};

/** Which store this is. */
struct FStores
{
	/** Never null. The first call starts it. */
	static IGameStore& Get();
	/** For the F1 menu: the pretend one in place of the real one. */
	static void Pretend(bool bOn);
	static bool IsPretend();
	/** Waiting for nobody: tests and the end of the game let go of it. */
	static void Close();
	/** A number from [Stores] in DefaultGame.ini. 0 as long as nobody has written one there. */
	static int32 Setting(const TCHAR* Name);
	static FString Word(const TCHAR* Name);
};

/** Null when this copy of the game wasn't made for that store, or the store doesn't run. */
TUniquePtr<IGameStore> MakeSteamStore();
TUniquePtr<IGameStore> MakeAppleStore();
