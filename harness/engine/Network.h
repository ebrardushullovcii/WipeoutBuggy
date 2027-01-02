#pragma once
// Unreal's sockets, as far as RaceHomeLink.cpp uses them, on the real ones of this computer. So a race over the home network can be tried here too.
#include <arpa/inet.h>
#include <cerrno>
#include <fcntl.h>
#include <netinet/in.h>
#include <sys/socket.h>
#include <unistd.h>
#define PLATFORM_SOCKETSUBSYSTEM FName("UNIX")
enum ESocketErrors { SE_NO_ERROR, SE_EWOULDBLOCK, SE_OTHER };
namespace ESocketReceiveFlags { enum Type { None, Peek }; }
inline const FName NAME_DGram("DGram");
class FInternetAddr
{
public:
	sockaddr_in A{};
	FInternetAddr() { A.sin_family = AF_INET; }
	void SetIp(const TCHAR* S, bool& bGood) { bGood = inet_pton(AF_INET, ToUtf8(S).c_str(), &A.sin_addr) == 1; }
	void SetPort(int32 P) { A.sin_port = htons(uint16_t(P)); }
	int32 GetPort() const { return ntohs(A.sin_port); }
	void SetAnyAddress() { A.sin_addr.s_addr = INADDR_ANY; }
	void SetBroadcastAddress() { A.sin_addr.s_addr = INADDR_BROADCAST; }
	FString ToString(bool bPort) const { char B[64]; inet_ntop(AF_INET, &A.sin_addr, B, sizeof(B)); FString S(B); return bPort ? S + FString::Printf(TEXT(":%d"), GetPort()) : S; }
};
class FSocket
{
public:
	int F = -1;
	~FSocket() { Close(); }
	bool Close() { if (F >= 0) ::close(F); F = -1; return true; }
	bool SetNonBlocking(bool = true) { return fcntl(F, F_SETFL, O_NONBLOCK) == 0; }
	bool SetBroadcast(bool b = true) { int X = b; return setsockopt(F, SOL_SOCKET, SO_BROADCAST, &X, sizeof(X)) == 0; }
	bool Bind(const FInternetAddr& At) { return ::bind(F, (const sockaddr*)&At.A, sizeof(At.A)) == 0; }
	int32 GetPortNo() const { sockaddr_in X{}; socklen_t N = sizeof(X); getsockname(F, (sockaddr*)&X, &N); return ntohs(X.sin_port); }
	bool SendTo(const uint8* B, int32 N, int32& Sent, const FInternetAddr& To) { Sent = int32(::sendto(F, B, size_t(N), MSG_NOSIGNAL, (const sockaddr*)&To.A, sizeof(To.A))); return Sent == N; }
	bool RecvFrom(uint8* B, int32 N, int32& Got, FInternetAddr& From, ESocketReceiveFlags::Type = ESocketReceiveFlags::None)
	{
		socklen_t L = sizeof(From.A);
		Got = int32(::recvfrom(F, B, size_t(N), 0, (sockaddr*)&From.A, &L));
		if (Got >= 0) return true;
		Got = 0;
		return errno == EWOULDBLOCK;
	}
};
class ISocketSubsystem
{
public:
	static ISocketSubsystem* Get(const FName& = NAME_None) { static ISocketSubsystem One; return &One; }
	FSocket* CreateSocket(const FName&, const FString&, bool = false) { const int F = ::socket(AF_INET, SOCK_DGRAM, 0); if (F < 0) return nullptr; FSocket* S = new FSocket; S->F = F; return S; }
	void DestroySocket(FSocket* S) { delete S; }
	TSharedRef<FInternetAddr> CreateInternetAddr() { return MakeShared<FInternetAddr>(); }
	ESocketErrors GetLastErrorCode() { return errno == EWOULDBLOCK ? SE_EWOULDBLOCK : SE_OTHER; }
	/** Asks which of this computer's addresses leads outside. Nothing is sent for that. */
	TSharedRef<FInternetAddr> GetLocalHostAddr(FOutputDeviceRedirector&, bool& bAll)
	{
		bAll = false;
		TSharedRef<FInternetAddr> Mine = MakeShared<FInternetAddr>();
		FInternetAddr Out; bool bGood; Out.SetIp(TEXT("192.0.2.1"), bGood); Out.SetPort(9);
		const int F = ::socket(AF_INET, SOCK_DGRAM, 0);
		socklen_t N = sizeof(Mine->A);
		if (::connect(F, (const sockaddr*)&Out.A, sizeof(Out.A)) == 0) getsockname(F, (sockaddr*)&Mine->A, &N);
		::close(F);
		return Mine;
	}
};
