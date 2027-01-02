#pragma once
// A small stand-in for Steam, written from its public documentation, so StoreSteam.cpp compiles and runs without Valve's files. SteamTry.cpp plays Steam.
// It has only what the game uses. https://partner.steamgames.com/doc/api/isteamuserstats
#include <algorithm>
#include <cstdint>
#include <functional>
#include <map>
#include <set>
#include <string>
#include <vector>

typedef uint64_t SteamAPICall_t, SteamLeaderboard_t, SteamLeaderboardEntries_t;
const SteamAPICall_t k_uAPICallInvalid = 0;
typedef int32_t int32;
class CSteamID { public: uint64_t Id = 0; uint64_t ConvertToUint64() const { return Id; } bool operator==(const CSteamID& O) const { return Id == O.Id; } };
struct LeaderboardFindResult_t { SteamLeaderboard_t m_hSteamLeaderboard; uint8_t m_bLeaderboardFound; };
struct LeaderboardScoreUploaded_t { uint8_t m_bSuccess; SteamLeaderboard_t m_hSteamLeaderboard; int32 m_nScore; uint8_t m_bScoreChanged; int m_nGlobalRankNew, m_nGlobalRankPrevious; };
struct LeaderboardScoresDownloaded_t { SteamLeaderboard_t m_hSteamLeaderboard; SteamLeaderboardEntries_t m_hSteamLeaderboardEntries; int m_cEntryCount; };
struct LeaderboardEntry_t { CSteamID m_steamIDUser; int32 m_nGlobalRank, m_nScore, m_cDetails; uint64_t m_hUGC; };
enum ELeaderboardSortMethod { k_ELeaderboardSortMethodNone, k_ELeaderboardSortMethodAscending, k_ELeaderboardSortMethodDescending };
enum ELeaderboardDisplayType { k_ELeaderboardDisplayTypeNone, k_ELeaderboardDisplayTypeNumeric, k_ELeaderboardDisplayTypeTimeSeconds, k_ELeaderboardDisplayTypeTimeMilliSeconds };
enum ELeaderboardUploadScoreMethod { k_ELeaderboardUploadScoreMethodNone, k_ELeaderboardUploadScoreMethodKeepBest, k_ELeaderboardUploadScoreMethodForceUpdate };
enum ELeaderboardDataRequest { k_ELeaderboardDataRequestGlobal, k_ELeaderboardDataRequestGlobalAroundUser, k_ELeaderboardDataRequestFriends, k_ELeaderboardDataRequestUsers };

/** What Steam knows, for the tests. */
struct FFakeSteam
{
	struct FTable { std::string Name; bool bLowIsBest = false; std::map<uint64_t, int32> Best; };
	bool bRuns = true, bCloud = true, bFails = false;
	uint64_t Me = 76561190000000001ull;
	std::set<std::string> Listed, Earned, Stored;
	std::map<std::string, int32> Stats;
	std::vector<FTable> Tables;
	std::vector<std::pair<uint64_t, int32>> Rows;
	int Stores = 0, Uploads = 0;
	std::vector<std::function<void()>> Coming;
	static FFakeSteam& Get() { static FFakeSteam One; return One; }
};

class ISteamUser { public: CSteamID GetSteamID() { return { FFakeSteam::Get().Me }; } bool BLoggedOn() { return true; } };
class ISteamFriends { public: const char* GetFriendPersonaName(CSteamID Who) { return Who.Id == FFakeSteam::Get().Me ? "Me" : "Somebody"; } };
class ISteamRemoteStorage { public: bool IsCloudEnabledForAccount() { return true; } bool IsCloudEnabledForApp() { return FFakeSteam::Get().bCloud; } };
class ISteamUserStats
{
public:
	uint32_t GetNumAchievements() { return uint32_t(FFakeSteam::Get().Listed.size()); }
	bool GetAchievement(const char* N, bool* Out) { FFakeSteam& S = FFakeSteam::Get(); if (!S.Listed.count(N)) return false; *Out = S.Earned.count(N) > 0; return true; }
	bool SetAchievement(const char* N) { FFakeSteam& S = FFakeSteam::Get(); if (!S.Listed.count(N)) return false; S.Earned.insert(N); return true; }
	bool GetStat(const char* N, int32* Out) { FFakeSteam& S = FFakeSteam::Get(); const auto I = S.Stats.find(N); if (I == S.Stats.end()) return false; *Out = I->second; return true; }
	bool SetStat(const char* N, int32 V) { FFakeSteam& S = FFakeSteam::Get(); if (!S.Stats.count(N)) return false; S.Stats[N] = V; return true; }
	bool StoreStats() { FFakeSteam& S = FFakeSteam::Get(); ++S.Stores; S.Stored = S.Earned; return true; }
	bool ResetAllStats(bool) { FFakeSteam& S = FFakeSteam::Get(); S.Earned.clear(); for (auto& One : S.Stats) One.second = 0; return true; }
	// The answers of these come with RunCallbacks. The call's number says what it was: 1 find, 2 upload, 3 download, and then which table.
	SteamAPICall_t FindOrCreateLeaderboard(const char* N, ELeaderboardSortMethod Sort, ELeaderboardDisplayType)
	{
		FFakeSteam& S = FFakeSteam::Get();
		for (size_t i = 0; i < S.Tables.size(); ++i) if (S.Tables[i].Name == N) return 1000 + i;
		FFakeSteam::FTable New; New.Name = N; New.bLowIsBest = Sort == k_ELeaderboardSortMethodAscending;
		S.Tables.push_back(New);
		return 1000 + S.Tables.size() - 1;
	}
	SteamAPICall_t UploadLeaderboardScore(SteamLeaderboard_t H, ELeaderboardUploadScoreMethod, int32 Score, const int32*, int)
	{
		FFakeSteam& S = FFakeSteam::Get();
		++S.Uploads;
		if (S.bFails) return 2000 + H;
		FFakeSteam::FTable& T = S.Tables[H - 1];
		const auto I = T.Best.find(S.Me);
		if (I == T.Best.end() || (T.bLowIsBest ? Score < I->second : Score > I->second)) T.Best[S.Me] = Score;
		return 2000 + H;
	}
	SteamAPICall_t DownloadLeaderboardEntries(SteamLeaderboard_t H, ELeaderboardDataRequest, int, int) { return 3000 + H; }
	bool GetDownloadedLeaderboardEntry(SteamLeaderboardEntries_t, int i, LeaderboardEntry_t* Out, int32*, int)
	{
		FFakeSteam& S = FFakeSteam::Get();
		if (i >= int(S.Rows.size())) return false;
		*Out = { { S.Rows[i].first }, i + 1, S.Rows[i].second, 0, 0 };
		return true;
	}
};

inline bool SteamAPI_Init() { return FFakeSteam::Get().bRuns; }
inline void SteamAPI_Shutdown() {}
inline void SteamAPI_RunCallbacks() { auto Now = std::move(FFakeSteam::Get().Coming); FFakeSteam::Get().Coming.clear(); for (auto& One : Now) One(); }
inline ISteamUser* SteamUser() { static ISteamUser One; return &One; }
inline ISteamFriends* SteamFriends() { static ISteamFriends One; return &One; }
inline ISteamRemoteStorage* SteamRemoteStorage() { static ISteamRemoteStorage One; return &One; }
inline ISteamUserStats* SteamUserStats() { static ISteamUserStats One; return &One; }

inline void FakeAnswer(SteamAPICall_t Call, LeaderboardFindResult_t& R) { R = { Call - 1000 + 1, uint8_t(!FFakeSteam::Get().bFails) }; }
inline void FakeAnswer(SteamAPICall_t Call, LeaderboardScoreUploaded_t& R) { R = {}; R.m_hSteamLeaderboard = Call - 2000; R.m_bSuccess = !FFakeSteam::Get().bFails; }
inline void FakeAnswer(SteamAPICall_t Call, LeaderboardScoresDownloaded_t& R)
{
	FFakeSteam& S = FFakeSteam::Get();
	const FFakeSteam::FTable& T = S.Tables[Call - 3000 - 1];
	S.Rows.assign(T.Best.begin(), T.Best.end());
	std::stable_sort(S.Rows.begin(), S.Rows.end(), [&](const auto& A, const auto& B) { return T.bLowIsBest ? A.second < B.second : A.second > B.second; });
	R = { Call - 3000, 1, int(S.Rows.size()) };
}
template <class T, class P> class CCallResult
{
public:
	typedef void (T::*FDo)(P*, bool);
	void Set(SteamAPICall_t Call, T* Who, FDo Do) { FFakeSteam::Get().Coming.push_back([=] { P R; FakeAnswer(Call, R); (Who->*Do)(&R, false); }); }
};
