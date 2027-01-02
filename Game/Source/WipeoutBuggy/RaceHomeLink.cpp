#include "RaceHomeLink.h"
#include "RaceEpicLink.h"
#include "IPAddress.h"
#include "RaceWire.h"
#include "SocketSubsystem.h"
#include "Sockets.h"

namespace
{
	constexpr uint8 HomeMagic = 0xB7, HomeVersion = 2;
	enum EKind : uint8 { KAsk = 1, KHere };
	ISocketSubsystem* Sockets() { return ISocketSubsystem::Get(PLATFORM_SOCKETSUBSYSTEM); }
}

bool FRaceHomeLink::IsCode(const FString& Text) const
{
	if (Text.Contains(TEXT("."))) return Address(Text, FirstPort).IsValid();
	if (Text.Len() != CodeLetters) return false;
	for (const TCHAR C : Text.ToUpper()) { int32 At; if (!FString(Letters).FindChar(C, At)) return false; }
	return true;
}

TSharedPtr<FInternetAddr> FRaceHomeLink::Address(const FString& Text, int32 Port) const
{
	FString Ip = Text, After;
	if (Text.Split(TEXT(":"), &Ip, &After)) Port = FCString::Atoi(*After);
	TArray<FString> Parts;
	if (Ip.ParseIntoArray(Parts, TEXT("."), false) != 4 || Port < 1024 || Port > 65535 || !Sockets()) return nullptr;
	for (const FString& P : Parts) if (P.IsEmpty() || P.Len() > 3 || !P.IsNumeric() || FCString::Atoi(*P) < 0 || FCString::Atoi(*P) > 255) return nullptr;
	const TSharedRef<FInternetAddr> A = Sockets()->CreateInternetAddr();
	bool bGood = false;
	A->SetIp(*Ip, bGood);
	A->SetPort(Port);
	if (!bGood) return nullptr;
	return A;
}

FSocket* FRaceHomeLink::MakeSocket(bool bHost)
{
	ISocketSubsystem* S = Sockets();
	for (int32 i = 0; S && i < (bHost ? Ports : 1); ++i)
	{
		FSocket* One = S->CreateSocket(NAME_DGram, TEXT("Race"), false);
		if (!One) return nullptr;
		const TSharedRef<FInternetAddr> At = S->CreateInternetAddr();
		At->SetAnyAddress();
		At->SetPort(bHost ? FirstPort + i : 0);
		if (One->SetNonBlocking(true) && One->SetBroadcast(true) && One->Bind(*At)) return One;
		One->Close();
		S->DestroySocket(One);
	}
	return nullptr;
}

bool FRaceHomeLink::Open(bool bHost)
{
	Close();
	ISocketSubsystem* S = Sockets();
	if (!S) { Wrong = TEXT("This computer has no network."); return false; }
	bool bAll = false;
	const TSharedRef<FInternetAddr> Mine = S->GetLocalHostAddr(*GLog, bAll);
	Own = Mine->ToString(false);
	Socket = MakeSocket(bHost);
	if (Socket) return true;
	Wrong = TEXT("The network lets nobody in. Is another program using it?");
	return false;
}

void FRaceHomeLink::Close()
{
	for (FSocket** One : { &Socket, &Door })
	{
		if (!*One) continue;
		(*One)->Close();
		if (ISocketSubsystem* S = Sockets()) S->DestroySocket(*One);
		*One = nullptr;
	}
	Known.Reset();
}

TSharedRef<IRaceLink> IRaceLink::Make()
{
#if WB_EPIC
	return MakeShared<FRaceWorseLink>(MakeShared<FRaceEpicLink>());
#else
	return MakeShared<FRaceWorseLink>(MakeShared<FRaceHomeLink>());
#endif
}

FString FRaceHomeLink::NewCode(int32 Seed)
{
	FRandomStream Dice(Seed);
	FString Code;
	for (int32 i = 0; i < CodeLetters; ++i) Code += Letters[Dice.RandRange(0, FCString::Strlen(Letters) - 1)];
	return Code;
}

void FRaceHomeLink::TakeOver(const FString& Code)
{
	if (!Socket || Is != EState::Open || Door) return;
	MyCode = Code;
	Wanted.Reset();
	Goal.Reset();
	Door = MakeSocket(true);
}

void FRaceHomeLink::Stop() { Close(); bOnline = false; Is = EState::Off; bLooking = false; Seen.Reset(); Goal.Reset(); Wanted.Reset(); Direct.Reset(); MyCode.Reset(); }

void FRaceHomeLink::Host()
{
	Stop();
	if (!Open(true)) { Is = EState::Failed; return; }
	MyCode = NewCode(int32(FPlatformTime::Cycles64() ^ uint64(Socket->GetPortNo()) * 7919));
	Is = EState::Open;
}

void FRaceHomeLink::Join(const FString& Code)
{
	// Somebody picked it from the list, so it's known already where it is.
	const FSeen* Had = Seen.FindByPredicate([&](const FSeen& S) { return S.Race.Code == Code.ToUpper(); });
	const FString At = Had ? Had->At : FString();
	Stop();
	if (!Open(false)) { Is = EState::Failed; return; }
	MyCode = Code.ToUpper();
	if (const TSharedPtr<FInternetAddr> There = Code.Contains(TEXT(".")) ? Address(Code, FirstPort) : nullptr)
	{
		Goal = Text(*There);
		if (!Code.Contains(TEXT(":"))) { Direct = Code; DirectTo = Now() + 12.; }
	}
	else Goal = At;
	Wanted = MyCode;
	Is = Goal.IsEmpty() ? EState::Looking : EState::Open;
	AskAt = 0.;
}

void FRaceHomeLink::Look(bool bOn)
{
	if (bOn == bLooking || (Is != EState::Off && Is != EState::Failed)) return;
	bLooking = bOn;
	Seen.Reset();
	AskAt = 0.;
	if (!bOn) Close(); else if (!Open(false)) bLooking = false;
}

TArray<IRaceLink::FOpenRace> FRaceHomeLink::Nearby() const { TArray<FOpenRace> L; for (const FSeen& S : Seen) L.Add(S.Race); return L; }

void FRaceHomeLink::Ask()
{
	FRaceWriter W;
	W.U8(HomeMagic); W.U8(HomeVersion); W.U8(KAsk); W.Text(Wanted, 8);
	for (int32 i = 0; i < Ports; ++i)
	{
		const TSharedRef<FInternetAddr> Everybody = Sockets()->CreateInternetAddr();
		Everybody->SetBroadcastAddress();
		Everybody->SetPort(FirstPort + i);
		SendTo(*Everybody, W.B);
		// Two games on one computer, also without any network.
		if (const TSharedPtr<FInternetAddr> Here = Address(TEXT("127.0.0.1"), FirstPort + i)) SendTo(*Here, W.B);
	}
}

void FRaceHomeLink::Tick()
{
	const double Time = Now();
	if (Socket && !Direct.IsEmpty() && Time < DirectTo && Time >= AskAt)
	{
		AskAt = Time + 0.7;
		FRaceWriter W;
		W.U8(HomeMagic); W.U8(HomeVersion); W.U8(KAsk); W.Text(FString(), 8);
		for (int32 i = 0; i < Ports; ++i) if (const TSharedPtr<FInternetAddr> At = Address(Direct, FirstPort + i)) SendTo(*At, W.B);
	}
	if (!Socket || (!bLooking && Is != EState::Looking)) return;
	if (Time >= AskAt) { AskAt = Time + 0.7; Ask(); }
	Seen.RemoveAll([Time](const FSeen& S) { return Time - S.When > 4.; });
	// Nobody else reads the socket yet, and a race can't say anything before it's found.
	FString From; TArray<uint8> Bytes;
	while (Socket && (bLooking || Is == EState::Looking) && Receive(From, Bytes)) {}
}

bool FRaceHomeLink::HearAsking(const TSharedRef<FInternetAddr>& From, const TArray<uint8>& Bytes)
{
	if (Bytes.Num() < 3 || Bytes[0] != HomeMagic) return false;
	FRaceReader In(Bytes);
	In.U8();
	if (In.U8() != HomeVersion) return true;
	const uint32 Kind = In.U8();
	const FString Code = In.Text(8);
	if (In.bBad) return true;
	if (Kind == KAsk && Is == EState::Open && Wanted.IsEmpty() && (Code.IsEmpty() || Code == MyCode))
	{
		FRaceWriter W;
		W.U8(HomeMagic); W.U8(HomeVersion); W.U8(KHere); W.Text(MyCode, 8); W.Text(About, 48); W.U8(People); W.U8(bOnline);
		SendTo(*From, W.B);
	}
	if (Kind == KHere && !Direct.IsEmpty() && Now() < DirectTo) { Goal = Text(*From); Direct.Reset(); return true; }
	if (Kind != KHere || (!bLooking && Is != EState::Looking)) return true;
	FSeen S;
	S.Race.Code = Code; S.Race.About = In.Text(48); S.Race.People = FMath::Clamp(int32(In.U8()), 1, 8); S.Race.bOnline = In.U8() != 0;
	S.At = Text(*From); S.When = Now();
	if (In.bBad || !IsCode(Code) || Code.Contains(TEXT("."))) return true;
	if (Is == EState::Looking) { if (Code == Wanted) { Goal = S.At; Is = EState::Open; } return true; }
	// The same race answers from the network and from this computer itself.
	if (FSeen* Had = Seen.FindByPredicate([&](const FSeen& X) { return X.Race.Code == Code; })) *Had = S; else if (Seen.Num() < 20) Seen.Add(S);
	return true;
}

void FRaceHomeLink::SendTo(const FInternetAddr& To, const TArray<uint8>& Bytes)
{
	int32 Sent = 0;
	if (Socket) Socket->SendTo(Bytes.GetData(), Bytes.Num(), Sent, To);
}

void FRaceHomeLink::Send(const FString& To, const TArray<uint8>& Bytes)
{
	const TSharedPtr<FInternetAddr>* A = Known.Find(To);
	if (!A)
	{
		const TSharedPtr<FInternetAddr> New = Address(To, FirstPort);
		if (!New) return;
		if (Known.Num() >= 64) Known.Reset(); // strangers can't keep friends out
		A = &Known.Add(To, New);
	}
	SendTo(**A, Bytes);
}

FString FRaceHomeLink::Text(const FInternetAddr& A) const
{
	const FString S = A.ToString(true);
	return S.StartsWith(TEXT("127.")) && !Own.IsEmpty() && !Own.StartsWith(TEXT("0.")) ? FString::Printf(TEXT("%s:%d"), *Own, A.GetPort()) : S;
}

bool FRaceHomeLink::Receive(FString& From, TArray<uint8>& Bytes)
{
	for (int32 Tries = 0; Door && Tries < 20; ++Tries)
	{
		const TSharedRef<FInternetAddr> Who = Sockets()->CreateInternetAddr();
		int32 Got = 0;
		Bytes.SetNumUninitialized(2048);
		if (!Door->RecvFrom(Bytes.GetData(), Bytes.Num(), Got, *Who) || Got <= 0) break;
		Bytes.SetNum(Got);
		HearAsking(Who, Bytes);
	}
	// A socket that gives an error once goes on afterwards: Windows reports that somebody's port has closed this way.
	for (int32 Tries = 0; Socket && Tries < 200; ++Tries)
	{
		const TSharedRef<FInternetAddr> Who = Sockets()->CreateInternetAddr();
		int32 Got = 0;
		Bytes.SetNumUninitialized(2048);
		if (!Socket->RecvFrom(Bytes.GetData(), Bytes.Num(), Got, *Who))
		{
			const ESocketErrors Why = Sockets()->GetLastErrorCode();
			if (Why == SE_EWOULDBLOCK || Why == SE_NO_ERROR) break;
			continue;
		}
		if (Got <= 0) continue;
		Bytes.SetNum(Got);
		if (HearAsking(Who, Bytes)) continue;
		From = Text(*Who);
		return true;
	}
	Bytes.Reset();
	return false;
}
