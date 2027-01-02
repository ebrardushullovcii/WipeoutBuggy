// A stand-in for Epic's service: sign-in, lobbies and packets between games in processes of their own, through files and sockets in one folder.
// It shows that RaceEpicLink asks the right things in the right order and copes with answers that come late. It can't show that Epic itself agrees.
#include "CoreMinimal.h"
#include "IEOSSDKManager.h"
#include "CarModels.h"
#include "RaceEpicLink.h"
#include "RaceNet.h"
#include "eos_connect.h"
#include "eos_lobby.h"
#include "eos_p2p.h"
#include <chrono>
#include <cstdio>
#include <cstring>
#include <deque>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <functional>
#include <set>
#include <string>
#include <vector>
#include <sys/file.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <unistd.h>

namespace
{
	double Clock() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
	constexpr double Wait = 0.08;
	std::string Folder, Self;
	/** The sign-in doesn't work at all, as without the internet. */
	bool bOffline = false;

	struct FLater { double At; std::function<void()> Do; };
	std::deque<FLater> Later;
	void Soon(std::function<void()> Do) { Later.push_back({ Clock() + Wait, std::move(Do) }); }
	void TickService() { while (!Later.empty() && Later.front().At <= Clock()) { auto Do = std::move(Later.front().Do); Later.pop_front(); Do(); } }

	EOS_ProductUserId User(const std::string& Name) { static std::set<std::string> All; return reinterpret_cast<EOS_ProductUserId>(const_cast<std::string*>(&*All.insert(Name).first)); }
	const std::string& NameOf(EOS_ProductUserId U) { return *reinterpret_cast<const std::string*>(U); }

	/** One at a time, like a server would. */
	struct FLock { int F; FLock() : F(open((Folder + "/lock").c_str(), O_CREAT | O_RDWR, 0600)) { flock(F, LOCK_EX); } ~FLock() { close(F); } };
	struct FLobby
	{
		std::string Id, Code; std::vector<std::string> Members; // the owner first
		bool Load(const std::string& InId) { Id = InId; std::ifstream F(Folder + "/" + Id + ".lobby"); if (!std::getline(F, Code)) return false; for (std::string M; std::getline(F, M);) Members.push_back(M); return true; }
		void Save() const { const std::string P = Folder + "/" + Id + ".lobby"; if (Members.empty()) { std::filesystem::remove(P); return; } std::ofstream F(P); F << Code << "\n"; for (const auto& M : Members) F << M << "\n"; }
	};
	struct FSearch { std::string Code; std::vector<FLobby> Hits; };
	struct FChange { std::string Id, Code; };

	int Socket = -1;
	std::set<std::string> Known;
	EOS_P2P_OnIncomingConnectionRequestCallback OnKnock = nullptr; void* KnockData = nullptr;
	sockaddr_un Address(const std::string& Name) { sockaddr_un A = {}; A.sun_family = AF_UNIX; std::snprintf(A.sun_path, sizeof(A.sun_path), "%s/%s.s", Folder.c_str(), Name.c_str()); return A; }
}

// Every call of the SDK that the game makes. They're plain C functions.
EOS_DECLARE_FUNC(const char*) EOS_EResult_ToString(EOS_EResult R) { static char T[32]; std::snprintf(T, sizeof(T), "result %d", int(R)); return T; }
EOS_DECLARE_FUNC(EOS_Bool) EOS_ProductUserId_IsValid(EOS_ProductUserId U) { return U ? EOS_TRUE : EOS_FALSE; }
EOS_DECLARE_FUNC(EOS_ProductUserId) EOS_ProductUserId_FromString(const char* T) { return std::strlen(T) == 32 ? User(T) : nullptr; }
EOS_DECLARE_FUNC(EOS_EResult) EOS_ProductUserId_ToString(EOS_ProductUserId U, char* Out, int32_t* Size) { std::snprintf(Out, size_t(*Size), "%s", NameOf(U).c_str()); return EOS_EResult::EOS_Success; }
EOS_DECLARE_FUNC(EOS_HConnect) EOS_Platform_GetConnectInterface(EOS_HPlatform) { return nullptr; }
EOS_DECLARE_FUNC(EOS_HLobby) EOS_Platform_GetLobbyInterface(EOS_HPlatform) { return nullptr; }
EOS_DECLARE_FUNC(EOS_HP2P) EOS_Platform_GetP2PInterface(EOS_HPlatform) { return nullptr; }

EOS_DECLARE_FUNC(EOS_NotificationId) EOS_Connect_AddNotifyAuthExpiration(EOS_HConnect, const EOS_Connect_AddNotifyAuthExpirationOptions*, void*, const EOS_Connect_OnAuthExpirationCallback) { return 1; }
EOS_DECLARE_FUNC(void) EOS_Connect_CreateDeviceId(EOS_HConnect, const EOS_Connect_CreateDeviceIdOptions*, void* Data, const EOS_Connect_OnCreateDeviceIdCallback Then)
{
	Soon([=] { EOS_Connect_CreateDeviceIdCallbackInfo I = {}; I.ResultCode = bOffline ? EOS_EResult::EOS_NoConnection : EOS_EResult::EOS_Success; I.ClientData = Data; Then(&I); });
}
EOS_DECLARE_FUNC(void) EOS_Connect_Login(EOS_HConnect, const EOS_Connect_LoginOptions* O, void* Data, const EOS_Connect_OnLoginCallback Then)
{
	if (O->Credentials->Type != EOS_EExternalCredentialType::EOS_ECT_DEVICEID_ACCESS_TOKEN || !O->UserLoginInfo || !O->UserLoginInfo->DisplayName) std::abort(); // Epic refuses both
	Soon([=] { EOS_Connect_LoginCallbackInfo I = {}; I.ResultCode = EOS_EResult::EOS_InvalidUser; I.ClientData = Data; I.ContinuanceToken = reinterpret_cast<EOS_ContinuanceToken>(&Self); Then(&I); }); // always the first time here
}
EOS_DECLARE_FUNC(void) EOS_Connect_CreateUser(EOS_HConnect, const EOS_Connect_CreateUserOptions* O, void* Data, const EOS_Connect_OnCreateUserCallback Then)
{
	if (!O->ContinuanceToken) std::abort();
	Soon([=]
	{
		Socket = socket(AF_UNIX, SOCK_DGRAM | SOCK_NONBLOCK, 0);
		const sockaddr_un A = Address(Self);
		if (bind(Socket, reinterpret_cast<const sockaddr*>(&A), sizeof(A))) std::perror("bind");
		EOS_Connect_CreateUserCallbackInfo I = {}; I.ResultCode = EOS_EResult::EOS_Success; I.ClientData = Data; I.LocalUserId = User(Self); Then(&I);
	});
}

EOS_DECLARE_FUNC(void) EOS_Lobby_CreateLobby(EOS_HLobby, const EOS_Lobby_CreateLobbyOptions* O, void* Data, const EOS_Lobby_OnCreateLobbyCallback Then)
{
	if (!O->BucketId || O->MaxLobbyMembers != 8 || O->PermissionLevel != EOS_ELobbyPermissionLevel::EOS_LPL_PUBLICADVERTISED) std::abort();
	Soon([=] { FLobby L; L.Id = "L" + Self; L.Members = { Self }; { FLock Lock; L.Save(); } EOS_Lobby_CreateLobbyCallbackInfo I = {}; I.ResultCode = EOS_EResult::EOS_Success; I.ClientData = Data; I.LobbyId = L.Id.c_str(); Then(&I); });
}
EOS_DECLARE_FUNC(EOS_EResult) EOS_Lobby_UpdateLobbyModification(EOS_HLobby, const EOS_Lobby_UpdateLobbyModificationOptions* O, EOS_HLobbyModification* Out) { *Out = reinterpret_cast<EOS_HLobbyModification>(new FChange{ O->LobbyId, "" }); return EOS_EResult::EOS_Success; }
EOS_DECLARE_FUNC(EOS_EResult) EOS_LobbyModification_AddAttribute(EOS_HLobbyModification H, const EOS_LobbyModification_AddAttributeOptions* O) { if (!std::strcmp(O->Attribute->Key, "CODE")) reinterpret_cast<FChange*>(H)->Code = O->Attribute->Value.AsUtf8; return EOS_EResult::EOS_Success; }
EOS_DECLARE_FUNC(void) EOS_LobbyModification_Release(EOS_HLobbyModification H) { delete reinterpret_cast<FChange*>(H); }
EOS_DECLARE_FUNC(void) EOS_Lobby_UpdateLobby(EOS_HLobby, const EOS_Lobby_UpdateLobbyOptions* O, void* Data, const EOS_Lobby_OnUpdateLobbyCallback Then)
{
	const FChange C = *reinterpret_cast<FChange*>(O->LobbyModificationHandle);
	Soon([=] { { FLock Lock; FLobby L; if (L.Load(C.Id)) { L.Code = C.Code; L.Save(); } } EOS_Lobby_UpdateLobbyCallbackInfo I = {}; I.ResultCode = EOS_EResult::EOS_Success; I.ClientData = Data; I.LobbyId = C.Id.c_str(); Then(&I); });
}
EOS_DECLARE_FUNC(void) EOS_Lobby_LeaveLobby(EOS_HLobby, const EOS_Lobby_LeaveLobbyOptions* O, void* Data, const EOS_Lobby_OnLeaveLobbyCallback Then)
{
	const std::string Id = O->LobbyId;
	{ FLock Lock; FLobby L; if (L.Load(Id)) { std::erase(L.Members, Self); L.Save(); } }
	Soon([=] { EOS_Lobby_LeaveLobbyCallbackInfo I = {}; I.ResultCode = EOS_EResult::EOS_Success; I.ClientData = Data; I.LobbyId = Id.c_str(); Then(&I); });
}

EOS_DECLARE_FUNC(EOS_EResult) EOS_Lobby_CreateLobbySearch(EOS_HLobby, const EOS_Lobby_CreateLobbySearchOptions* O, EOS_HLobbySearch* Out) { *Out = reinterpret_cast<EOS_HLobbySearch>(new FSearch); return O->MaxResults ? EOS_EResult::EOS_Success : EOS_EResult::EOS_InvalidParameters; }
EOS_DECLARE_FUNC(EOS_EResult) EOS_LobbySearch_SetParameter(EOS_HLobbySearch H, const EOS_LobbySearch_SetParameterOptions* O) { if (!std::strcmp(O->Parameter->Key, "CODE")) reinterpret_cast<FSearch*>(H)->Code = O->Parameter->Value.AsUtf8; return EOS_EResult::EOS_Success; }
EOS_DECLARE_FUNC(void) EOS_LobbySearch_Release(EOS_HLobbySearch H) { delete reinterpret_cast<FSearch*>(H); }
EOS_DECLARE_FUNC(void) EOS_LobbySearch_Find(EOS_HLobbySearch H, const EOS_LobbySearch_FindOptions*, void* Data, const EOS_LobbySearch_OnFindCallback Then)
{
	Soon([=]
	{
		FSearch& S = *reinterpret_cast<FSearch*>(H);
		{ FLock Lock; for (const auto& E : std::filesystem::directory_iterator(Folder)) if (FLobby L; E.path().extension() == ".lobby" && L.Load(E.path().stem()) && L.Code == S.Code) S.Hits.push_back(L); }
		EOS_LobbySearch_FindCallbackInfo I = {}; I.ResultCode = S.Hits.empty() ? EOS_EResult::EOS_NotFound : EOS_EResult::EOS_Success; I.ClientData = Data; Then(&I);
	});
}
EOS_DECLARE_FUNC(EOS_ELoginStatus) EOS_Connect_GetLoginStatus(EOS_HConnect, EOS_ProductUserId) { return EOS_ELoginStatus::EOS_LS_LoggedIn; }
EOS_DECLARE_FUNC(EOS_EResult) EOS_LobbySearch_CopySearchResultByIndex(EOS_HLobbySearch H, const EOS_LobbySearch_CopySearchResultByIndexOptions* O, EOS_HLobbyDetails* Out)
{
	const FSearch& S = *reinterpret_cast<FSearch*>(H);
	if (O->LobbyIndex >= S.Hits.size()) return EOS_EResult::EOS_NotFound;
	*Out = reinterpret_cast<EOS_HLobbyDetails>(new FLobby(S.Hits[O->LobbyIndex])); return EOS_EResult::EOS_Success;
}
EOS_DECLARE_FUNC(void) EOS_LobbyDetails_Release(EOS_HLobbyDetails H) { delete reinterpret_cast<FLobby*>(H); }
EOS_DECLARE_FUNC(void) EOS_Lobby_JoinLobby(EOS_HLobby, const EOS_Lobby_JoinLobbyOptions* O, void* Data, const EOS_Lobby_OnJoinLobbyCallback Then)
{
	const std::string Id = reinterpret_cast<FLobby*>(O->LobbyDetailsHandle)->Id;
	Soon([=]
	{
		EOS_Lobby_JoinLobbyCallbackInfo I = {}; I.ClientData = Data; I.LobbyId = Id.c_str(); I.ResultCode = EOS_EResult::EOS_NotFound;
		{ FLock Lock; FLobby L; if (L.Load(Id)) { if (L.Members.size() >= 8) I.ResultCode = EOS_EResult::EOS_Lobby_TooManyPlayers; else { L.Members.push_back(Self); L.Save(); I.ResultCode = EOS_EResult::EOS_Success; } } }
		Then(&I);
	});
}
EOS_DECLARE_FUNC(EOS_EResult) EOS_Lobby_CopyLobbyDetailsHandle(EOS_HLobby, const EOS_Lobby_CopyLobbyDetailsHandleOptions* O, EOS_HLobbyDetails* Out) { FLock Lock; FLobby L; if (!L.Load(O->LobbyId)) return EOS_EResult::EOS_NotFound; *Out = reinterpret_cast<EOS_HLobbyDetails>(new FLobby(L)); return EOS_EResult::EOS_Success; }
// Epic may make anybody the new owner, and not the one who is the host of the race now. So here it's always the last one.
EOS_DECLARE_FUNC(EOS_ProductUserId) EOS_LobbyDetails_GetLobbyOwner(EOS_HLobbyDetails H, const EOS_LobbyDetails_GetLobbyOwnerOptions*) { const FLobby& L = *reinterpret_cast<FLobby*>(H); for (const auto& M : L.Members) if (L.Id == "L" + M) return User(M); if (L.Members.empty()) return nullptr; return User(L.Members[L.Members.size() > 1 ? L.Members.size() - 2 : 0]); }
EOS_DECLARE_FUNC(uint32_t) EOS_LobbyDetails_GetMemberCount(EOS_HLobbyDetails H, const EOS_LobbyDetails_GetMemberCountOptions*) { return uint32_t(reinterpret_cast<FLobby*>(H)->Members.size()); }
EOS_DECLARE_FUNC(EOS_ProductUserId) EOS_LobbyDetails_GetMemberByIndex(EOS_HLobbyDetails H, const EOS_LobbyDetails_GetMemberByIndexOptions* O) { return User(reinterpret_cast<FLobby*>(H)->Members[O->MemberIndex]); }

EOS_DECLARE_FUNC(EOS_NotificationId) EOS_P2P_AddNotifyPeerConnectionRequest(EOS_HP2P, const EOS_P2P_AddNotifyPeerConnectionRequestOptions*, void* Data, EOS_P2P_OnIncomingConnectionRequestCallback Then) { OnKnock = Then; KnockData = Data; return 1; }
EOS_DECLARE_FUNC(EOS_EResult) EOS_P2P_CloseConnections(EOS_HP2P, const EOS_P2P_CloseConnectionsOptions*) { Known.clear(); return EOS_EResult::EOS_Success; }
EOS_DECLARE_FUNC(EOS_EResult) EOS_P2P_AcceptConnection(EOS_HP2P, const EOS_P2P_AcceptConnectionOptions* O) { Known.insert(NameOf(O->RemoteUserId)); return EOS_EResult::EOS_Success; }
EOS_DECLARE_FUNC(EOS_EResult) EOS_P2P_SendPacket(EOS_HP2P, const EOS_P2P_SendPacketOptions* O)
{
	if (O->DataLengthBytes > EOS_P2P_MAX_PACKET_SIZE) std::abort();
	Known.insert(NameOf(O->RemoteUserId)); // whoever sends also wants to hear
	const std::string B = Self + std::string(static_cast<const char*>(O->Data), O->DataLengthBytes);
	const sockaddr_un A = Address(NameOf(O->RemoteUserId));
	sendto(Socket, B.data(), B.size(), 0, reinterpret_cast<const sockaddr*>(&A), sizeof(A));
	return EOS_EResult::EOS_Success;
}
EOS_DECLARE_FUNC(EOS_EResult) EOS_P2P_ReceivePacket(EOS_HP2P, const EOS_P2P_ReceivePacketOptions*, EOS_ProductUserId* Who, EOS_P2P_SocketId*, uint8_t*, void* Out, uint32_t* Size)
{
	char B[2048];
	for (ssize_t N; (N = recv(Socket, B, sizeof(B), 0)) >= 32;)
	{
		const std::string From(B, 32);
		if (!Known.count(From))
		{
			EOS_P2P_SocketId S = {}; EOS_P2P_OnIncomingConnectionRequestInfo I = {}; I.ClientData = KnockData; I.LocalUserId = User(Self); I.RemoteUserId = User(From); I.SocketId = &S;
			if (OnKnock) OnKnock(&I);
			if (!Known.count(From)) continue;
		}
		*Who = User(From); *Size = uint32_t(N - 32); std::memcpy(Out, B + 32, size_t(N - 32));
		return EOS_EResult::EOS_Success;
	}
	return EOS_EResult::EOS_NotFound;
}

/** Four games meet, two go, a fifth comes to a race whose host has changed, and one is offline. In real time, about 20 seconds. */
int PlayEpic()
{
	char Name[] = "/tmp/wb-epic-XXXXXX"; if (!mkdtemp(Name)) return 1;
	Folder = Name;
	IRaceLink::Clock = [] { return ::Clock(); };
	std::fflush(stdout);
	std::vector<pid_t> Kids;
	for (int I = 0; I < 6; ++I)
	{
		const pid_t Kid = fork();
		if (Kid) { Kids.push_back(Kid); continue; }
		char Number[33]; std::snprintf(Number, sizeof(Number), "%032x", 0xabc0 + I); Self = Number;
		FRaceNet& Net = FRaceNet::Get();
		TSharedRef<FRaceEpicLink> Link = MakeShared<FRaceEpicLink>();
		const auto Check = [I](bool b, const char* What) { if (!b) { std::printf("game %d: NOT %s\n", I, What); std::fflush(stdout); _exit(1); } };
		const auto Until = [&](double Most, auto&& Is) { for (const double End = Clock() + Most; Clock() < End;) { ++GFrameCounter; TickService(); Link->Tick(); Net.Tick(); if (Is()) return true; usleep(5000); } return false; };
		const auto InLobby = [&](int N) { return Net.GetState() == FRaceNet::EState::Lobby && Net.GetPeople().Num() == N; };
		const auto Code = [&] { std::string C; Check(Until(5, [&] { std::ifstream F(Folder + "/code"); return bool(std::getline(F, C)) && C.size() == 4; }), "a code"); return FString(C.c_str()); };
		FRacePerson Me; Me.Name = FString::Printf(TEXT("Player %d"), I); Me.Levels = FCarModel::Levels(2);
		bOffline = I == 5;
		if (I != 3 && I != 0) Until(0.6, [] { return false; }); // the sign-in, and two who are faster than that
		if (I == 5)
		{
			Net.Host(Link, Me, FRaceNet::Usual());
			Check(Until(2, [&] { return InLobby(1); }) && Link->Name() == TEXT("Home network"), "at home while offline");
			Net.Leave(); _exit(0);
		}
		if (I == 0)
		{
			// Somebody who opens a race, changes their mind at once and opens another one.
			Net.Host(Link, Me, FRaceNet::Usual()); Until(0.3, [] { return false; }); Net.Leave();
			Net.Host(Link, Me, FRaceNet::Usual());
			Check(Until(2, [&] { return InLobby(1); }) && Link->Name() == TEXT("Epic"), "open at Epic");
			{ std::ofstream F(Folder + "/code.new"); F << TCHAR_TO_UTF8(*Net.GetCode()) << "\n"; } std::filesystem::rename(Folder + "/code.new", Folder + "/code");
			Check(Until(8, [&] { return InLobby(4); }), "everybody here");
			Until(2, [] { return false; });
			Net.Leave(); Until(0.3, [] { return false; }); _exit(0);
		}
		if (I == 1)
		{
			Link->Look(true);
			Check(Until(6, [&] { for (const auto& R : Link->Nearby()) if (R.Code == Code()) return true; return false; }), "also in the list at home");
			Net.Join(Link, Me, Code());
		}
		if (I == 2 || I == 3) Net.Join(Link, Me, Code().ToLower());
		if (I < 4)
		{
			Check(Until(8, [&] { return InLobby(4); }), "in the lobby with everybody");
			Check(Until(4, [&] { int N = 0; for (const FRacePerson& X : Net.GetPeople()) N += Net.PingOf(X.Slot) >= 0.f; return N == 3; }), "in touch with everybody");
			Check(Until(8, [&] { return InLobby(3); }), "on without the host");
			if (Net.IsHost()) { std::ofstream(Folder + "/changed") << "1"; }
			Check(Until(14, [&] { return InLobby(4); }), "joined by somebody new");
			Until(1.5, [] { return false; });
			Net.Leave(); Until(0.3, [] { return false; }); _exit(0);
		}
		Check(Until(20, [&] { return std::filesystem::exists(Folder + "/changed"); }), "a new host");
		const double From = Clock();
		Net.Join(Link, Me, Code());
		Check(Until(12, [&] { return InLobby(4); }), "in a race whose host has changed");
		std::printf("found the new host after %.1f s\n", Clock() - From); std::fflush(stdout);
		Net.Leave(); Until(0.3, [] { return false; }); _exit(0);
	}
	int Bad = 0;
	for (const pid_t K : Kids) { int C = 0; waitpid(K, &C, 0); Bad += C != 0; }
	for (const auto& E : std::filesystem::directory_iterator(Folder)) if (E.path().extension() == ".lobby") { std::printf("a lobby was left behind\n"); ++Bad; }
	std::filesystem::remove_all(Folder);
	std::puts(Bad ? "Epic's stand-in: FAILED" : "Epic's stand-in: all good");
	return Bad ? 1 : 0;
}
