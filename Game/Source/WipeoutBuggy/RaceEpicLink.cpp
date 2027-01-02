#include "RaceEpicLink.h"

#if WB_EPIC
#include "IEOSSDKManager.h"
#include "RaceNet.h"
#include "eos_common.h"
#include "eos_connect.h"
#include "eos_lobby.h"
#include "eos_p2p.h"
#include "eos_sdk.h"

DEFINE_LOG_CATEGORY_STATIC(LogRaceEpic, Log, All);

namespace
{
	constexpr const char* Bucket = "race";
	constexpr const char* CodeKey = "CODE";
	constexpr const char* VersionKey = "VERSION";

	/** Epic answers a question by calling a plain function. This carries what to do then, and goes away after it. */
	template <typename TInfo> struct TAnswer
	{
		TFunction<void(const TInfo&)> Then;
		static void EOS_CALL Call(const TInfo* Info) { TUniquePtr<TAnswer> Me(static_cast<TAnswer*>(Info->ClientData)); Me->Then(*Info); }
		static TAnswer* Make(TFunction<void(const TInfo&)> What) { return new TAnswer{ MoveTemp(What) }; }
	};

	FString Words(EOS_EResult R) { return UTF8_TO_TCHAR(EOS_EResult_ToString(R)); }
	FString Number(EOS_ProductUserId Who)
	{
		char Out[EOS_PRODUCTUSERID_MAX_LENGTH + 1]; int32_t Size = sizeof(Out);
		return Who && EOS_ProductUserId_ToString(Who, Out, &Size) == EOS_EResult::EOS_Success ? FString(UTF8_TO_TCHAR(Out)) : FString();
	}

	EOS_P2P_SocketId Channel()
	{
		EOS_P2P_SocketId S = {};
		S.ApiVersion = EOS_P2P_SOCKETID_API_LATEST;
		FMemory::Memcpy(S.SocketName, "RACE", 5);
		return S;
	}

	/** Signed in at Epic as this device, once for the whole game. Nobody types or sees anything. */
	struct FEpic
	{
		IEOSPlatformHandlePtr Platform;
		EOS_ProductUserId Me = nullptr;
		bool bAsked = false, bAgain = false;
		double AgainAt = 0.;
		/** Whether somebody may talk to us now. */
		bool bOpen = false;

		static FEpic& Get() { static FEpic& One = *new FEpic; return One; } // never destroyed: at the very end Epic's part is gone before it
		bool IsIn() const { return Me != nullptr; }
		bool IsTrying() const { return bAsked && !Me; }
		EOS_HConnect Connect() const { return EOS_Platform_GetConnectInterface(*Platform); }
		EOS_HLobby Lobbies() const { return EOS_Platform_GetLobbyInterface(*Platform); }
		EOS_HP2P P2P() const { return EOS_Platform_GetP2PInterface(*Platform); }

		void Begin()
		{
			if (bAgain && Me && FPlatformTime::Seconds() >= AgainAt) { bAgain = false; SignIn(); return; }
			if (bAsked || FPlatformTime::Seconds() < AgainAt) return;
			bAsked = true;
			IEOSSDKManager* Sdk = IEOSSDKManager::Get();
			if (!Sdk) { Later(TEXT("the plugin EOSShared is off")); return; }
			if (!Platform)
			{
				FEOSSDKPlatformConfig C;
				C.Name = TEXT("WipeoutBuggy");
				C.ProductId = TEXT(WB_EPIC_PRODUCT); C.SandboxId = TEXT(WB_EPIC_SANDBOX); C.DeploymentId = TEXT(WB_EPIC_DEPLOYMENT);
				C.ClientId = TEXT(WB_EPIC_CLIENT); C.ClientSecret = TEXT(WB_EPIC_SECRET);
				C.bDisableOverlay = C.bDisableSocialOverlay = true;
				C.bEnableRTC = false; // no voices
				Sdk->AddPlatformConfig(C, true);
				Platform = Sdk->CreatePlatform(C.Name);
				if (!Platform) { Later(TEXT("no platform")); return; }
				EOS_Connect_AddNotifyAuthExpirationOptions Soon = { EOS_CONNECT_ADDNOTIFYAUTHEXPIRATION_API_LATEST };
				EOS_Connect_AddNotifyAuthExpiration(Connect(), &Soon, this, [](const EOS_Connect_AuthExpirationCallbackInfo* I) { static_cast<FEpic*>(I->ClientData)->SignIn(); });
			}
			EOS_Connect_CreateDeviceIdOptions O = {};
			O.ApiVersion = EOS_CONNECT_CREATEDEVICEID_API_LATEST;
			O.DeviceModel = "Player";
			using FInfo = EOS_Connect_CreateDeviceIdCallbackInfo;
			EOS_Connect_CreateDeviceId(Connect(), &O, TAnswer<FInfo>::Make([this](const FInfo& I)
			{
				// It's there already from the last time: just as good.
				if (I.ResultCode == EOS_EResult::EOS_Success || I.ResultCode == EOS_EResult::EOS_DuplicateNotAllowed) SignIn(); else Later(Words(I.ResultCode));
			}), &TAnswer<FInfo>::Call);
		}

	private:
		void Later(const FString& Why)
		{
			UE_LOG(LogRaceEpic, Warning, TEXT("Not signed in at Epic: %s"), *Why);
			bAsked = false;
			AgainAt = FPlatformTime::Seconds() + 20.;
		}
		void SignIn()
		{
			EOS_Connect_Credentials Key = {};
			Key.ApiVersion = EOS_CONNECT_CREDENTIALS_API_LATEST;
			Key.Type = EOS_EExternalCredentialType::EOS_ECT_DEVICEID_ACCESS_TOKEN;
			EOS_Connect_UserLoginInfo Who = {};
			Who.ApiVersion = EOS_CONNECT_USERLOGININFO_API_LATEST;
			Who.DisplayName = "Racer"; // Epic wants a name here. Nobody sees it
			EOS_Connect_LoginOptions O = {};
			O.ApiVersion = EOS_CONNECT_LOGIN_API_LATEST; O.Credentials = &Key; O.UserLoginInfo = &Who;
			using FInfo = EOS_Connect_LoginCallbackInfo;
			EOS_Connect_Login(Connect(), &O, TAnswer<FInfo>::Make([this](const FInfo& I)
			{
				if (I.ResultCode == EOS_EResult::EOS_Success) { In(I.LocalUserId); return; }
				if (I.ResultCode != EOS_EResult::EOS_InvalidUser) 
				{
					// The old ticket is good for a few more minutes, so a race goes on, and it tries again.
					if (Me && EOS_Connect_GetLoginStatus(Connect(), Me) == EOS_ELoginStatus::EOS_LS_LoggedIn)
					{
						UE_LOG(LogRaceEpic, Warning, TEXT("Not signed in again at Epic yet: %s"), *Words(I.ResultCode));
						bAgain = true; AgainAt = FPlatformTime::Seconds() + 20.;
						return;
					}
					Me = nullptr; Later(Words(I.ResultCode)); return;
				}
				// The first time on this device.
				EOS_Connect_CreateUserOptions New = {};
				New.ApiVersion = EOS_CONNECT_CREATEUSER_API_LATEST; New.ContinuanceToken = I.ContinuanceToken;
				using FNew = EOS_Connect_CreateUserCallbackInfo;
				EOS_Connect_CreateUser(Connect(), &New, TAnswer<FNew>::Make([this](const FNew& N) { if (N.ResultCode == EOS_EResult::EOS_Success) In(N.LocalUserId); else Later(Words(N.ResultCode)); }), &TAnswer<FNew>::Call);
			}), &TAnswer<FInfo>::Call);
		}
		void In(EOS_ProductUserId Who)
		{
			const bool bFirst = Me != Who;
			Me = Who;
			if (!bFirst) return;
			UE_LOG(LogRaceEpic, Display, TEXT("Signed in at Epic"));
			const EOS_P2P_SocketId S = Channel();
			EOS_P2P_AddNotifyPeerConnectionRequestOptions O = {};
			O.ApiVersion = EOS_P2P_ADDNOTIFYPEERCONNECTIONREQUEST_API_LATEST; O.LocalUserId = Me; O.SocketId = &S;
			EOS_P2P_AddNotifyPeerConnectionRequest(P2P(), &O, this, [](const EOS_P2P_OnIncomingConnectionRequestInfo* I)
			{
				const FEpic& E = *static_cast<FEpic*>(I->ClientData);
				if (!E.bOpen) return;
				EOS_P2P_AcceptConnectionOptions Yes = { EOS_P2P_ACCEPTCONNECTION_API_LATEST, I->LocalUserId, I->RemoteUserId, I->SocketId };
				EOS_P2P_AcceptConnection(E.P2P(), &Yes);
			});
		}
	};

	void LeaveLobby(const FString& Id)
	{
		if (Id.IsEmpty() || !FEpic::Get().IsIn()) return;
		const FTCHARToUTF8 Text(*Id);
		EOS_Lobby_LeaveLobbyOptions O = { EOS_LOBBY_LEAVELOBBY_API_LATEST, FEpic::Get().Me, Text.Get() };
		using FInfo = EOS_Lobby_LeaveLobbyCallbackInfo;
		EOS_Lobby_LeaveLobby(FEpic::Get().Lobbies(), &O, TAnswer<FInfo>::Make([](const FInfo&) {}), &TAnswer<FInfo>::Call);
	}

	EOS_Lobby_AttributeData Says(const char* Key, const char* Value)
	{
		EOS_Lobby_AttributeData A = {};
		A.ApiVersion = EOS_LOBBY_ATTRIBUTEDATA_API_LATEST; A.Key = Key; A.ValueType = EOS_ELobbyAttributeType::EOS_AT_STRING; A.Value.AsUtf8 = Value;
		return A;
	}
	EOS_Lobby_AttributeData Says(const char* Key, int64 Value)
	{
		EOS_Lobby_AttributeData A = {};
		A.ApiVersion = EOS_LOBBY_ATTRIBUTEDATA_API_LATEST; A.Key = Key; A.ValueType = EOS_ELobbyAttributeType::EOS_AT_INT64; A.Value.AsInt64 = Value;
		return A;
	}
}

FRaceEpicLink::FRaceEpicLink() { FEpic::Get().Begin(); }
FRaceEpicLink::~FRaceEpicLink() { Stop(); }

void FRaceEpicLink::Stop()
{
	++Try;
	LeaveLobby(Lobby);
	FEpic::Get().bOpen = false;
	if (!bHome && FEpic::Get().IsIn())
	{
		// Nobody from this race gets through to the next one.
		const EOS_P2P_SocketId S = Channel();
		EOS_P2P_CloseConnectionsOptions O = { EOS_P2P_CLOSECONNECTIONS_API_LATEST, FEpic::Get().Me, &S };
		EOS_P2P_CloseConnections(FEpic::Get().P2P(), &O);
	}
	Home.Stop();
	bHome = true;
	Is = EState::Off;
	Lobby.Reset(); MyCode.Reset(); Members.Reset(); Found.Reset(); Wrong.Reset();
	SearchAt = DoneBy = FoundAt = 0.;
	Want = EWant::Nothing;
}

void FRaceEpicLink::Host()
{
	Stop();
	if (FEpic::Get().IsTrying()) { bHome = false; Is = EState::Looking; Want = EWant::Host; WaitTo = Now() + 6.; return; }
	Home.Host(); // also over Epic, so that the race shows up in the list of whoever is at home
	if (FEpic::Get().IsIn()) OpenLobby();
}

void FRaceEpicLink::OpenLobby()
{
	FEpic& E = FEpic::Get();
	bHome = false;
	Is = EState::Looking;
	DoneBy = Now() + 20.;
	MyCode = Home.GetCode();
	Home.bOnline = true;
	if (MyCode.IsEmpty()) MyCode = FRaceHomeLink::NewCode(int32(FPlatformTime::Cycles()));
	EOS_Lobby_CreateLobbyOptions O = {};
	O.ApiVersion = EOS_LOBBY_CREATELOBBY_API_LATEST;
	O.LocalUserId = E.Me; O.MaxLobbyMembers = FRaceNet::Most; O.BucketId = Bucket;
	O.PermissionLevel = EOS_ELobbyPermissionLevel::EOS_LPL_PUBLICADVERTISED; // otherwise nobody finds it by its code
	using FInfo = EOS_Lobby_CreateLobbyCallbackInfo;
	EOS_Lobby_CreateLobby(E.Lobbies(), &O, TAnswer<FInfo>::Make([Weak = AsWeak(), Mine = Try](const FInfo& I)
	{
		const FString Id = I.LobbyId ? FString(UTF8_TO_TCHAR(I.LobbyId)) : FString();
		const TSharedPtr<FRaceEpicLink> Link = Weak.Pin();
		if (!Link || Link->Try != Mine) { if (I.ResultCode == EOS_EResult::EOS_Success) LeaveLobby(Id); return; }
		if (I.ResultCode != EOS_EResult::EOS_Success) { UE_LOG(LogRaceEpic, Warning, TEXT("No lobby: %s"), *Words(I.ResultCode)); Link->Fail(TEXT("Epic can't open a race right now. Try again in a moment.")); return; }
		Link->Lobby = Id;
		// The code comes onto it in a second step. Only then others find it.
		FEpic& E = FEpic::Get();
		EOS_HLobbyModification Change = nullptr;
		EOS_Lobby_UpdateLobbyModificationOptions Ask = { EOS_LOBBY_UPDATELOBBYMODIFICATION_API_LATEST, E.Me, I.LobbyId };
		if (EOS_Lobby_UpdateLobbyModification(E.Lobbies(), &Ask, &Change) != EOS_EResult::EOS_Success) { Link->Fail(TEXT("Epic can't open a race right now. Try again in a moment.")); return; }
		const FTCHARToUTF8 Code(*Link->MyCode);
		const EOS_Lobby_AttributeData Signs[] = { Says(CodeKey, Code.Get()), Says(VersionKey, int64(FRaceNet::Version)) };
		for (const EOS_Lobby_AttributeData& A : Signs)
		{
			EOS_LobbyModification_AddAttributeOptions Add = { EOS_LOBBYMODIFICATION_ADDATTRIBUTE_API_LATEST, &A, EOS_ELobbyAttributeVisibility::EOS_LAT_PUBLIC };
			EOS_LobbyModification_AddAttribute(Change, &Add);
		}
		EOS_Lobby_UpdateLobbyOptions Go = { EOS_LOBBY_UPDATELOBBY_API_LATEST, Change };
		using FDone = EOS_Lobby_UpdateLobbyCallbackInfo;
		EOS_Lobby_UpdateLobby(E.Lobbies(), &Go, TAnswer<FDone>::Make([Weak, Mine](const FDone& D)
		{
			const TSharedPtr<FRaceEpicLink> Link = Weak.Pin();
			if (!Link || Link->Try != Mine) return;
			if (D.ResultCode != EOS_EResult::EOS_Success) { Link->Fail(TEXT("Epic can't open a race right now. Try again in a moment.")); return; }
			FEpic::Get().bOpen = true;
			Link->Is = EState::Open;
		}), &TAnswer<FDone>::Call);
		EOS_LobbyModification_Release(Change);
	}), &TAnswer<FInfo>::Call);
}

void FRaceEpicLink::Join(const FString& Code)
{
	// An address is always the home network, and so is everything as long as nobody is signed in.
	// A race in the list at home that nobody opened at Epic is only there.
	const bool bAddress = Code.Contains(TEXT(".")) || Home.Nearby().ContainsByPredicate([&](const FOpenRace& R) { return R.Code == Code.ToUpper() && !R.bOnline; });
	if (!bAddress && FEpic::Get().IsTrying()) { Stop(); bHome = false; MyCode = Code.ToUpper(); Is = EState::Looking; Want = EWant::Join; WaitTo = Now() + 6.; return; }
	if (bAddress || !FEpic::Get().IsIn())
	{
		++Try;
		bHome = true;
		Home.Join(Code); // without a Stop before it, because it knows the races it has seen
		return;
	}
	Stop();
	bHome = false;
	MyCode = Code.ToUpper();
	Is = EState::Looking;
	Search();
}

void FRaceEpicLink::Search()
{
	SearchAt = Now() + 4.; // Epic allows 30 questions a minute
	FEpic& E = FEpic::Get();
	EOS_HLobbySearch Find = nullptr;
	EOS_Lobby_CreateLobbySearchOptions O = { EOS_LOBBY_CREATELOBBYSEARCH_API_LATEST, 1 };
	if (EOS_Lobby_CreateLobbySearch(E.Lobbies(), &O, &Find) != EOS_EResult::EOS_Success) return;
	const FTCHARToUTF8 Code(*MyCode);
	const EOS_Lobby_AttributeData Signs[] = { Says(EOS_LOBBY_SEARCH_BUCKET_ID, Bucket), Says(CodeKey, Code.Get()), Says(VersionKey, int64(FRaceNet::Version)) };
	for (const EOS_Lobby_AttributeData& A : Signs)
	{
		EOS_LobbySearch_SetParameterOptions P = { EOS_LOBBYSEARCH_SETPARAMETER_API_LATEST, &A, EOS_EComparisonOp::EOS_CO_EQUAL };
		EOS_LobbySearch_SetParameter(Find, &P);
	}
	EOS_LobbySearch_FindOptions Go = { EOS_LOBBYSEARCH_FIND_API_LATEST, E.Me };
	using FInfo = EOS_LobbySearch_FindCallbackInfo;
	EOS_LobbySearch_Find(Find, &Go, TAnswer<FInfo>::Make([Weak = AsWeak(), Mine = Try, Find](const FInfo& I)
	{
		ON_SCOPE_EXIT { EOS_LobbySearch_Release(Find); };
		const TSharedPtr<FRaceEpicLink> Link = Weak.Pin();
		if (!Link || Link->Try != Mine || Link->Is != EState::Looking || !Link->Lobby.IsEmpty()) return;
		EOS_LobbySearch_CopySearchResultByIndexOptions First = { EOS_LOBBYSEARCH_COPYSEARCHRESULTBYINDEX_API_LATEST, 0 };
		EOS_HLobbyDetails Details = nullptr;
		if (I.ResultCode != EOS_EResult::EOS_Success || EOS_LobbySearch_CopySearchResultByIndex(Find, &First, &Details) != EOS_EResult::EOS_Success) return; // not there yet, so it asks again
		Link->SearchAt = Link->Now() + 1000.;
		FEpic& E = FEpic::Get();
		EOS_Lobby_JoinLobbyOptions J = {};
		J.ApiVersion = EOS_LOBBY_JOINLOBBY_API_LATEST; J.LobbyDetailsHandle = Details; J.LocalUserId = E.Me;
		using FIn = EOS_Lobby_JoinLobbyCallbackInfo;
		EOS_Lobby_JoinLobby(E.Lobbies(), &J, TAnswer<FIn>::Make([Weak, Mine](const FIn& In)
		{
			const FString Id = In.LobbyId ? FString(UTF8_TO_TCHAR(In.LobbyId)) : FString();
			const TSharedPtr<FRaceEpicLink> Link = Weak.Pin();
			if (!Link || Link->Try != Mine) { if (In.ResultCode == EOS_EResult::EOS_Success) LeaveLobby(Id); return; }
			if (In.ResultCode == EOS_EResult::EOS_Success) { Link->Enter(Id); return; }
			UE_LOG(LogRaceEpic, Warning, TEXT("Not in the lobby: %s"), *Words(In.ResultCode));
			Link->Fail(In.ResultCode == EOS_EResult::EOS_Lobby_TooManyPlayers ? TEXT("That race is full.") : TEXT("That race can't be joined right now."));
		}), &TAnswer<FIn>::Call);
		EOS_LobbyDetails_Release(Details);
	}), &TAnswer<FInfo>::Call);
}

void FRaceEpicLink::Enter(const FString& Id)
{
	Lobby = Id;
	FEpic& E = FEpic::Get();
	const FTCHARToUTF8 Text(*Id);
	EOS_Lobby_CopyLobbyDetailsHandleOptions O = { EOS_LOBBY_COPYLOBBYDETAILSHANDLE_API_LATEST, Text.Get(), E.Me };
	EOS_HLobbyDetails Details = nullptr;
	if (EOS_Lobby_CopyLobbyDetailsHandle(E.Lobbies(), &O, &Details) != EOS_EResult::EOS_Success) { Fail(TEXT("That race can't be joined right now.")); return; }
	EOS_LobbyDetails_GetLobbyOwnerOptions Who = { EOS_LOBBYDETAILS_GETLOBBYOWNER_API_LATEST };
	if (const FString Owner = Number(EOS_LobbyDetails_GetLobbyOwner(Details, &Who)); !Owner.IsEmpty() && Owner != Number(E.Me)) Members.Add(Owner);
	EOS_LobbyDetails_GetMemberCountOptions Many = { EOS_LOBBYDETAILS_GETMEMBERCOUNT_API_LATEST };
	for (uint32 i = 0, N = EOS_LobbyDetails_GetMemberCount(Details, &Many); i < N; ++i)
	{
		EOS_LobbyDetails_GetMemberByIndexOptions At = { EOS_LOBBYDETAILS_GETMEMBERBYINDEX_API_LATEST, i };
		if (const FString M = Number(EOS_LobbyDetails_GetMemberByIndex(Details, &At)); !M.IsEmpty() && M != Number(E.Me)) Members.AddUnique(M);
	}
	EOS_LobbyDetails_Release(Details);
	if (Members.IsEmpty()) { Fail(TEXT("Nobody is in that race any more.")); return; }
	Since = Now();
	E.bOpen = true;
	Is = EState::Open;
}

FString FRaceEpicLink::HostAddress() const
{
	if (bHome) return Home.HostAddress();
	// Whoever answered, as long as they go on answering.
	if (Members.IsEmpty() || (!Found.IsEmpty() && Now() - FoundAt < 2.)) return Found;
	// The owner gets a little longer, because the first packets also have to find their way through two routers.
	const int32 Turn = FMath::Max(int32((Now() - Since) / 1.2) - 2, 0);
	return Members[Turn % Members.Num()];
}

void FRaceEpicLink::TakeOver(const FString& Code)
{
	// Epic gives the lobby a new owner by itself, and its code stays. Whoever joins asks everybody in it for the host.
	if (bHome) Home.TakeOver(Code);
}

void FRaceEpicLink::Tick()
{
	FEpic::Get().Begin();
	Home.Tick();
	if (Want != EWant::Nothing)
	{
		if (FEpic::Get().IsTrying() && Now() < WaitTo) return;
		const FString Code = MyCode;
		const EWant What = Want;
		Want = EWant::Nothing;
		if (FEpic::Get().IsIn()) { if (What == EWant::Join) Join(Code); else Host(); return; }
		// No internet, or Epic has a bad day.
		++Try;
		bHome = true;
		if (What == EWant::Join) Home.Join(Code); else Home.Host();
		return;
	}
	if (bHome) return;
	// At home nobody talks over this socket, but it still answers whoever is looking around.
	FString From; TArray<uint8> Bytes;
	if (Home.State() == EState::Open) for (int32 i = 0; i < 20 && Home.Receive(From, Bytes); ++i)
		if (FRaceNet::IsHello(Bytes)) Home.Send(From, FRaceNet::No(TEXT("This race needs the internet. Is this device online?")));
	if (Is == EState::Looking && DoneBy > 0. && Now() > DoneBy) { Fail(TEXT("Epic doesn't answer right now. Try again in a moment.")); return; }
	if (Is == EState::Looking && Lobby.IsEmpty() && Now() >= SearchAt) Search();
}

void FRaceEpicLink::Send(const FString& To, const TArray<uint8>& Bytes)
{
	if (bHome) { Home.Send(To, Bytes); return; }
	FEpic& E = FEpic::Get();
	if (!E.IsIn()) return;
	const EOS_ProductUserId Who = EOS_ProductUserId_FromString(TCHAR_TO_UTF8(*To));
	if (!EOS_ProductUserId_IsValid(Who)) return;
	const EOS_P2P_SocketId S = Channel();
	EOS_P2P_SendPacketOptions O = {};
	O.ApiVersion = EOS_P2P_SENDPACKET_API_LATEST;
	O.LocalUserId = E.Me; O.RemoteUserId = Who; O.SocketId = &S;
	O.Data = Bytes.GetData(); O.DataLengthBytes = uint32(Bytes.Num());
	O.Reliability = EOS_EPacketReliability::EOS_PR_UnreliableUnordered; // RaceNet says again what has to arrive
	EOS_P2P_SendPacket(E.P2P(), &O);
}

bool FRaceEpicLink::Receive(FString& From, TArray<uint8>& Bytes)
{
	if (bHome) return Home.Receive(From, Bytes);
	FEpic& E = FEpic::Get();
	if (!E.IsIn()) return false;
	EOS_P2P_ReceivePacketOptions O = { EOS_P2P_RECEIVEPACKET_API_LATEST, E.Me, EOS_P2P_MAX_PACKET_SIZE, nullptr };
	EOS_ProductUserId Who = nullptr; EOS_P2P_SocketId S = {}; uint8_t Part = 0; uint32_t Got = 0;
	S.ApiVersion = EOS_P2P_SOCKETID_API_LATEST;
	Bytes.SetNumUninitialized(EOS_P2P_MAX_PACKET_SIZE);
	if (EOS_P2P_ReceivePacket(E.P2P(), &O, &Who, &S, &Part, Bytes.GetData(), &Got) != EOS_EResult::EOS_Success) { Bytes.Reset(); return false; }
	Bytes.SetNum(int32(Got));
	From = Number(Who);
	if (Members.Contains(From) && (Found.IsEmpty() || Found == From || Now() - FoundAt >= 2.)) { Found = From; FoundAt = Now(); }
	return true;
}
#endif
