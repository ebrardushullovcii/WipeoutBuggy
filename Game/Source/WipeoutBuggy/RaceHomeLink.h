#pragma once

#include "RaceLink.h"

class FInternetAddr;
class FSocket;

/**
 * A race on the home network, without any account or service. One UDP socket carries everything.
 *
 * The host sits on one of eight ports. Whoever looks for a race asks all of them, on every computer nearby and on this one, and every host answers with its code.
 * Instead of a code, people can also type an address such as 192.168.1.20. That helps where a network lets nobody ask around, and it works through a private network like Tailscale too.
 */
class FRaceHomeLink : public IRaceLink
{
public:
	static constexpr int32 FirstPort = 47870, Ports = 8, CodeLetters = 4;
	/** No vowels, so no code turns into a word, and nothing that looks like something else. */
	static constexpr const TCHAR* Letters = TEXT("BCDFGHJKLMNPQRSTVWXZ");

	static FString NewCode(int32 Seed);
	virtual ~FRaceHomeLink() override { Close(); }
	virtual FString Name() const override { return TEXT("Home network"); }
	virtual void Host() override;
	virtual void Join(const FString& Code) override;
	virtual void Stop() override;
	virtual void Tick() override;
	virtual EState State() const override { return Is; }
	virtual FString Problem() const override { return Wrong; }
	virtual FString GetCode() const override { return MyCode; }
	virtual FString HostAddress() const override { return Goal; }
	virtual void Send(const FString& To, const TArray<uint8>& Bytes) override;
	virtual bool Receive(FString& From, TArray<uint8>& Bytes) override;
	virtual void Look(bool bOn) override;
	virtual TArray<FOpenRace> Nearby() const override;
	virtual void Describe(const FString& InAbout, int32 InPeople) override { About = InAbout; People = InPeople; }
	virtual void TakeOver(const FString& Code) override;
	virtual bool IsCode(const FString& Text) const override;
	/** Here it only shows that there is a race. The race itself goes over the internet. */
	bool bOnline = false;

private:
	static FSocket* MakeSocket(bool bHost);
	bool Open(bool bHost);
	void Close();
	void Ask();
	/** Questions and answers of the looking itself. True if it was one, and the race never sees it. */
	bool HearAsking(const TSharedRef<FInternetAddr>& From, const TArray<uint8>& Bytes);
	void SendTo(const FInternetAddr& To, const TArray<uint8>& Bytes);
	/** An address for everybody: this computer is called 127.0.0.1 only by itself. */
	FString Text(const FInternetAddr& A) const;
	TSharedPtr<FInternetAddr> Address(const FString& Text, int32 Port) const;

	/** Everything goes through the first one. The second is only for a game that became the host later: it listens where people ask, and the answer comes from the first. */
	FSocket* Socket = nullptr;
	FSocket* Door = nullptr;
	EState Is = EState::Off;
	FString MyCode, Wanted, Goal, Wrong, About, Own;
	int32 People = 1;
	bool bLooking = false;
	double AskAt = 0.;
	/** Joined at an address. The race may have moved to another door there, when somebody else became the host, so it knocks at all of them for a while. */
	FString Direct;
	double DirectTo = 0.;
	struct FSeen { FOpenRace Race; FString At; double When; };
	TArray<FSeen> Seen;
	TMap<FString, TSharedPtr<FInternetAddr>> Known;
};
