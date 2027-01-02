// Steam, straight on Steam's own interface. Unreal's Online Subsystem would bring sessions, voice and a second way to save along, and it can still be added beside this for playing together.
// It's only compiled in with [Stores] SteamAppId in Config/DefaultGame.ini, see WipeoutBuggy.Build.cs. harness/SteamTry.cpp runs all of it against a small stand-in for Steam.
#include "Stores.h"

#if !defined(WB_STEAM)
#define WB_STEAM 0
#endif

#if WB_STEAM

#include "HAL/FileManager.h"
#include "HAL/PlatformProcess.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "SafeFile.h"
#include "Trophies.h"

THIRD_PARTY_INCLUDES_START
#pragma warning(push)
#pragma warning(disable : 4996)
#include "steam/steam_api.h"
#pragma warning(pop)
THIRD_PARTY_INCLUDES_END

namespace
{
	/** Newer versions of Steam's interface have it all before the game starts, and some don't know this call any more. */
	template <class T> void AskForStats(T* Stats) { if constexpr (requires { Stats->RequestCurrentStats(); }) Stats->RequestCurrentStats(); }
}

class FSteamStore final : public FFolderStore
{
public:
	virtual ~FSteamStore() override { if (bUnstored && SteamUserStats()) SteamUserStats()->StoreStats(); SteamAPI_Shutdown(); }
	void Begin()
	{
		AskForStats(SteamUserStats());
		Id = FString::Printf(TEXT("%llu"), static_cast<unsigned long long>(SteamUser()->GetSteamID().ConvertToUint64()));
	}

	virtual FString Name() const override { return TEXT("Steam"); }
	virtual void Tick(float Dt) override
	{
		SteamAPI_RunCallbacks();
		Since += Dt;
		// Steam wants this minutes apart and not seconds. Something that was earned goes at once, and its own sign shows with it.
		if (bUnstored && (bUrgent || Since > 120.f)) { if (SteamUserStats()->StoreStats()) bUnstored = bUrgent = false; Since = 0.f; }
	}
	virtual bool IsReady() const override { return SteamUser() && !Id.IsEmpty() && IsListed(); }
	virtual FString Player() const override { return Id; }

	virtual bool Has(const FTrophy& T) const override
	{
		bool bHas = false;
		// One that isn't on the list yet would be handed over again and again. It counts as done until Steam knows it.
		return !SteamUserStats()->GetAchievement(TCHAR_TO_UTF8(*T.Name.ToString()), &bHas) ? FTrophies::Get().Has(T.Name) : bHas;
	}
	virtual void Give(const FTrophy& T) override { if (SteamUserStats()->SetAchievement(TCHAR_TO_UTF8(*T.Name.ToString()))) bUnstored = bUrgent = true; }
	virtual void Progress(const FTrophy& T, double Now, double) override
	{
		// The number has the achievement's name, and in Steamworks it's the achievement's "progress stat". Then Steam draws the bar by itself.
		const FString Stat = TEXT("n_") + T.Name.ToString();
		int32 Was = 0;
		if (!SteamUserStats()->GetStat(TCHAR_TO_UTF8(*Stat), &Was)) return;
		const int32 Is = FMath::FloorToInt32(FMath::Min(Now, 2.e9));
		if (Is > Was && SteamUserStats()->SetStat(TCHAR_TO_UTF8(*Stat), Is)) bUnstored = true;
	}
	virtual void Forget() override { SteamUserStats()->ResetAllStats(true); bUnstored = bUrgent = true; }

	virtual bool Post(FName Board, int32 Score, bool bLowIsBest, TFunction<void(bool)> Done) override
	{
		if (bBusy) return false;
		bBusy = true;
		Find(Board, bLowIsBest, [this, Score, Done](SteamLeaderboard_t Handle)
		{
			if (!Handle) { bBusy = false; Done(false); return; }
			const SteamAPICall_t Call = SteamUserStats()->UploadLeaderboardScore(Handle, k_ELeaderboardUploadScoreMethodKeepBest, Score, nullptr, 0);
			if (Call == k_uAPICallInvalid) { bBusy = false; Done(false); return; } // nothing would ever answer
			Posted = Done;
			PostCall.Set(Call, this, &FSteamStore::OnPosted);
		});
		return true;
	}
	virtual bool Ask(FName Board, bool bLowIsBest, bool bFriends, TFunction<void(bool, const TArray<FStoreRow>&)> Done) override
	{
		if (bBusy) return false;
		bBusy = true;
		Find(Board, bLowIsBest, [this, bFriends, Done](SteamLeaderboard_t Handle)
		{
			if (!Handle) { bBusy = false; Done(false, {}); return; }
			const SteamAPICall_t Call = SteamUserStats()->DownloadLeaderboardEntries(Handle, bFriends ? k_ELeaderboardDataRequestFriends : k_ELeaderboardDataRequestGlobal, 1, 10);
			if (Call == k_uAPICallInvalid) { bBusy = false; Done(false, {}); return; }
			Asked = Done;
			RowsCall.Set(Call, this, &FSteamStore::OnRows);
		});
		return true;
	}

	virtual bool HasCloud() const override
	{
		// Steam carries the files before the game starts and after it ends. Whoever has switched that off in Steam has switched it off.
		return !Id.IsEmpty() && SteamRemoteStorage() && SteamRemoteStorage()->IsCloudEnabledForAccount() && SteamRemoteStorage()->IsCloudEnabledForApp();
	}

protected:
	/** The same folder as in stores/steam/cloud.md. */
	virtual FString LetterFolder() const override { return HasCloud() ? FSafeFile::Folder() / TEXT("Cloud") / Id : FString(); }

private:
	/** Steam knows our achievements. False for a number that isn't set up yet. */
	bool IsListed() const { return SteamUserStats() && SteamUserStats()->GetNumAchievements() > 0; }

	void Find(FName Board, bool bLowIsBest, TFunction<void(SteamLeaderboard_t)> Then)
	{
		if (const SteamLeaderboard_t* Known = Handles.Find(Board)) { Then(*Known); return; }
		Looking = Board; Found = MoveTemp(Then);
		// Made on the spot if nobody has made it in Steamworks, so a new race needs no work there. What people see needs a name there, see stores/steam/leaderboards.csv.
		FindCall.Set(SteamUserStats()->FindOrCreateLeaderboard(TCHAR_TO_UTF8(*Board.ToString()), bLowIsBest ? k_ELeaderboardSortMethodAscending : k_ELeaderboardSortMethodDescending,
			bLowIsBest ? k_ELeaderboardDisplayTypeTimeMilliSeconds : k_ELeaderboardDisplayTypeNumeric), this, &FSteamStore::OnFound);
	}
	void OnFound(LeaderboardFindResult_t* R, bool bFailed)
	{
		const SteamLeaderboard_t Handle = bFailed || !R->m_bLeaderboardFound ? 0 : R->m_hSteamLeaderboard;
		if (Handle) Handles.Add(Looking, Handle);
		const TFunction<void(SteamLeaderboard_t)> Then = MoveTemp(Found);
		Found = nullptr;
		if (Then) Then(Handle);
	}
	void OnPosted(LeaderboardScoreUploaded_t* R, bool bFailed)
	{
		bBusy = false;
		const TFunction<void(bool)> Done = MoveTemp(Posted);
		Posted = nullptr;
		if (Done) Done(!bFailed && R->m_bSuccess);
	}
	void OnRows(LeaderboardScoresDownloaded_t* R, bool bFailed)
	{
		bBusy = false;
		TArray<FStoreRow> Rows;
		if (!bFailed)
			for (int32 i = 0; i < R->m_cEntryCount && i < 10; ++i)
			{
				LeaderboardEntry_t E;
				if (!SteamUserStats()->GetDownloadedLeaderboardEntry(R->m_hSteamLeaderboardEntries, i, &E, nullptr, 0)) continue;
				FStoreRow Row;
				Row.Rank = E.m_nGlobalRank; Row.Score = E.m_nScore; Row.bMe = E.m_steamIDUser == SteamUser()->GetSteamID();
				Row.Who = UTF8_TO_TCHAR(SteamFriends()->GetFriendPersonaName(E.m_steamIDUser));
				Rows.Add(MoveTemp(Row));
			}
		const TFunction<void(bool, const TArray<FStoreRow>&)> Done = MoveTemp(Asked);
		Asked = nullptr;
		if (Done) Done(!bFailed, Rows);
	}

	FString Id;
	float Since = 0.f;
	bool bUnstored = false, bUrgent = false, bBusy = false;
	TMap<FName, SteamLeaderboard_t> Handles;
	FName Looking;
	TFunction<void(SteamLeaderboard_t)> Found;
	TFunction<void(bool)> Posted;
	TFunction<void(bool, const TArray<FStoreRow>&)> Asked;
	CCallResult<FSteamStore, LeaderboardFindResult_t> FindCall;
	CCallResult<FSteamStore, LeaderboardScoreUploaded_t> PostCall;
	CCallResult<FSteamStore, LeaderboardScoresDownloaded_t> RowsCall;
};

TUniquePtr<IGameStore> MakeSteamStore()
{
#if PLATFORM_WINDOWS
	// Unreal loads this library late, so it has to be there before the first call, or that call is a crash. It lies with the engine's own copies.
	const FString Libraries = FPaths::EngineDir() / TEXT("Binaries/ThirdParty/Steamworks");
	TArray<FString> Versions;
	IFileManager::Get().FindFiles(Versions, *(Libraries / TEXT("Steamv*")), false, true);
	void* Library = FPlatformProcess::GetDllHandle(TEXT("steam_api64.dll")); // another part of the game may have loaded it already, or it lies beside the program
	for (const FString& V : Versions) if (!Library) Library = FPlatformProcess::GetDllHandle(*(Libraries / V / TEXT("Win64/steam_api64.dll")));
	if (!Library) { UE_LOG(LogTemp, Warning, TEXT("Steam's library isn't there. The game goes on without Steam.")); return nullptr; }
#if !UE_BUILD_SHIPPING
	// Started outside of Steam while trying things out, Steam asks this file who the game is. A copy that is sold never has one.
	if (const FString File = FPaths::Combine(FPlatformProcess::BaseDir(), TEXT("steam_appid.txt")); !FPaths::FileExists(File)) FFileHelper::SaveStringToFile(FString::FromInt(FStores::Setting(TEXT("SteamAppId"))), *File);
#endif
#endif
	if (!SteamAPI_Init() || !SteamUser() || !SteamUserStats()) { UE_LOG(LogTemp, Display, TEXT("Steam isn't running. The game goes on without it.")); return nullptr; }
	TUniquePtr<FSteamStore> Store = MakeUnique<FSteamStore>();
	Store->Begin();
	return Store;
}

#else

TUniquePtr<IGameStore> MakeSteamStore() { return nullptr; }

#endif
