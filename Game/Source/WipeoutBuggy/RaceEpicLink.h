#pragma once

#include "RaceHomeLink.h"

/** Only with the keys of the game's product at Epic, see WipeoutBuggy.Build.cs. Everybody else builds the game without any of this. */
#ifndef WB_EPIC
#define WB_EPIC 0
#endif

#if WB_EPIC
/**
 * A race over the internet, through Epic Online Services. It's free, needs no account from the players, and works between a PC, a Mac and an iPhone.
 *
 * Every race is a lobby at Epic that carries its code. The packets go from player to player, directly where the routers let them and over Epic's relays where they don't.
 * An address is a player's number at Epic. It's the same for everybody, so the host can pass it on to the others.
 * Without the internet, or while nobody is signed in, this is the home network and nothing else. Races at home still show up in the list.
 */
class FRaceEpicLink : public IRaceLink, public TSharedFromThis<FRaceEpicLink>
{
public:
	FRaceEpicLink();
	virtual ~FRaceEpicLink() override;
	virtual FString Name() const override { return bHome ? Home.Name() : FString(TEXT("Epic")); }
	virtual void Host() override;
	virtual void Join(const FString& Code) override;
	virtual void Stop() override;
	virtual void Tick() override;
	virtual EState State() const override { return bHome ? Home.State() : Is; }
	virtual FString Problem() const override { return bHome ? Home.Problem() : Wrong; }
	virtual FString GetCode() const override { return bHome ? Home.GetCode() : MyCode; }
	virtual FString HostAddress() const override;
	virtual void Send(const FString& To, const TArray<uint8>& Bytes) override;
	virtual bool Receive(FString& From, TArray<uint8>& Bytes) override;
	virtual void Look(bool bOn) override { Home.Look(bOn); }
	virtual TArray<FOpenRace> Nearby() const override { return Home.Nearby(); }
	virtual void Describe(const FString& About, int32 People) override { Home.Describe(About, People); }
	virtual void TakeOver(const FString& Code) override;
	virtual bool IsCode(const FString& Text) const override { return Home.IsCode(Text); }

private:
	/** The sign-in takes a second. Whoever is faster than that waits for it here, and goes on at home if it doesn't work out. */
	enum class EWant : uint8 { Nothing, Host, Join };
	void OpenLobby();
	void Search();
	void Enter(const FString& Id);
	void Fail(const TCHAR* Why) { Is = EState::Failed; Wrong = Why; }

	FRaceHomeLink Home;
	/** Everything goes over the home network for now. */
	bool bHome = true;
	EState Is = EState::Off;
	FString MyCode, Lobby, Wrong;
	/** Whoever could be the host, the lobby's owner first. Usually that's them. If not, because the host has changed, the others get asked in turn. */
	TArray<FString> Members;
	/** Who answered. Only a host answers somebody it doesn't know. */
	FString Found;
	double FoundAt = 0.;
	double Since = 0., SearchAt = 0.;
	/** Goes up with every Stop, so an answer from Epic that comes too late is known as such. */
	int32 Try = 0;
	EWant Want = EWant::Nothing;
	double WaitTo = 0.;
	/** Opening or joining has to be done by then. */
	double DoneBy = 0.;
};
#endif
