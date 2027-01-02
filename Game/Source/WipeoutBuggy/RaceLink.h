#pragma once

#include "CoreMinimal.h"

/**
 * How the games of one online race reach each other. This is the only part that knows a store or a service, and everything else talks to this.
 * A home network, Epic Online Services, Steam, or the test without any network each are one of these, see docs/online-races.md.
 *
 * It carries small packets that may get lost, come twice or come in another order, because that's what every one of these services does best. FRaceNet makes the rest of it.
 */
class IRaceLink
{
public:
	enum class EState : uint8 { Off, Looking, Open, Failed };
	/** More than this in one packet doesn't get through everywhere. Epic's limit is 1170, and most home connections take about 1400. */
	static constexpr int32 MostBytes = 1100;

	virtual ~IRaceLink() = default;
	/** The best way there is on this computer right now. */
	static TSharedRef<IRaceLink> Make();
	virtual FString Name() const = 0;
	/** Seconds, always going up, from any start. Every game has its own. */
	virtual double Now() const { return Clock ? Clock() : FPlatformTime::Seconds(); }
	/** Tests only: another time than the real one, for computers that are too slow for it. */
	static inline TFunction<double()> Clock;
	/** Opens a race that others can join. Once it's open, GetCode is what friends type in. */
	virtual void Host() = 0;
	/** Looks for a race with this code. Once it's open, HostAddress is who to talk to. */
	virtual void Join(const FString& Code) = 0;
	virtual void Stop() = 0;
	/** Called often, also while a level loads if the engine lets us. */
	virtual void Tick() {}
	virtual EState State() const = 0;
	/** What went wrong, in words for the player. */
	virtual FString Problem() const { return FString(); }
	virtual FString GetCode() const = 0;
	virtual FString HostAddress() const = 0;
	/** To an address: whatever the service calls a player. The host passes on the addresses it sees, so everybody can reach everybody. */
	virtual void Send(const FString& To, const TArray<uint8>& Bytes) = 0;
	virtual bool Receive(FString& From, TArray<uint8>& Bytes) = 0;

	/** Races somebody could join without typing a code: on this home network, or from friends on Steam. Look turns the looking on and off. */
	struct FOpenRace { FString Code, About; int32 People = 0; /** It goes over the internet, and not over this network. */ bool bOnline = false; };
	virtual void Look(bool) {}
	virtual TArray<FOpenRace> Nearby() const { return {}; }
	/** What the others read about this race before they join. Only the host says it. */
	virtual void Describe(const FString& About, int32 People) {}
	/** The host is gone and this game is the host from now on, so whoever looks for the race has to find this one. */
	virtual void TakeOver(const FString& Code) {}
	/** Whether this text could be a code, so the menu knows when to try it. */
	virtual bool IsCode(const FString& Text) const { return !Text.IsEmpty(); }
};

/** A connection that is worse than the real one, for testing: longer, uneven and with holes. Wraps any other. From F1, page "Online race". */
class FRaceWorseLink : public IRaceLink
{
public:
	/** One way, in milliseconds, for what this game sends. The round trip gets twice that if both games have it on. And the share of packets that get lost, 0 to 1. */
	static inline float Delay = 0.f, Uneven = 0.f, Lost = 0.f;

	explicit FRaceWorseLink(TSharedRef<IRaceLink> InReal) : Real(InReal), Dice(FMath::Rand()) {}
	virtual FString Name() const override { return Real->Name(); }
	virtual double Now() const override { return Real->Now(); }
	virtual void Host() override { Real->Host(); }
	virtual void Join(const FString& Code) override { Real->Join(Code); }
	virtual void Stop() override { Waiting.Reset(); Real->Stop(); }
	virtual void Tick() override;
	virtual EState State() const override { return Real->State(); }
	virtual FString Problem() const override { return Real->Problem(); }
	virtual FString GetCode() const override { return Real->GetCode(); }
	virtual FString HostAddress() const override { return Real->HostAddress(); }
	virtual void Send(const FString& To, const TArray<uint8>& Bytes) override;
	virtual bool Receive(FString& From, TArray<uint8>& Bytes) override { return Real->Receive(From, Bytes); }
	virtual void Look(bool bOn) override { Real->Look(bOn); }
	virtual TArray<FOpenRace> Nearby() const override { return Real->Nearby(); }
	virtual void Describe(const FString& About, int32 People) override { Real->Describe(About, People); }
	virtual void TakeOver(const FString& Code) override { Real->TakeOver(Code); }
	virtual bool IsCode(const FString& Text) const override { return Real->IsCode(Text); }
	void Roll(int32 Seed) { Dice.Initialize(Seed); }

private:
	struct FLate { double At; FString To; TArray<uint8> Bytes; };
	TSharedRef<IRaceLink> Real;
	TArray<FLate> Waiting;
	FRandomStream Dice;
};
