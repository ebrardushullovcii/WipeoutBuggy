#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "RaceBrain.h"
#include "RaceLink.h"
#include "RaceSetup.h"
#include "RaceTape.h"
#include "RaceWire.h"

class ARaceDirector;
struct FRaceThing;

/** Somebody in an online race, this player included. */
struct FRacePerson
{
	int32 Slot = -1;
	FString Name, Address;
	FName Car = "Buggy", Driver = "NanaNitro";
	/** What's built into the car, by part. Everybody gets everything when the host wants a fair race. */
	TMap<FName, int32> Levels;
	/** A number only the people in this race know, so nobody else can speak for them. */
	uint32 Key = 0;
	bool bReady = false, bLoaded = false;
};

/**
 * An online race. Nobody needs a server: every game talks to every other one, and each decides about its own car.
 *
 * - Everybody's own car lives in their own game and never waits for anybody. In the other games it's a racer whose buttons, place and speed arrive 30 times a second, see RaceTape.h.
 * - One of them is the host. It also drives the Tank Chasers and starts the races. If the host leaves, the next one takes over, in the middle of a race too.
 * - Whoever leaves during a race leaves their car behind, and a Tank Chaser's brain drives it home.
 * - A ram counts when the one who rams sees it. Everything else that hurts counts when the one who is hurt sees it: water balloons, bananas, waves, bridges.
 * - All clocks follow the host's, so GO is the same moment for everybody, and the times at the finish can be compared.
 *
 * Nothing in here knows Steam, Epic or a network. That's the link, see RaceLink.h.
 */
class FRaceNet
{
public:
	static constexpr int32 Most = 8;
	static constexpr uint8 Version = 2;
	enum class EState : uint8 { Off, Opening, Joining, Lobby, Loading, Racing };

	/** The one this game is in. There's always one, and most of the time it's off. */
	static FRaceNet& Get();
	/** The same, but only if there's an online race right now. */
	static FRaceNet* Now() { FRaceNet& N = Get(); return N.State == EState::Loading || N.State == EState::Racing ? &N : nullptr; }

	// ---- For the menus
	void Host(TSharedRef<IRaceLink> Over, const FRacePerson& Who, const FRaceSetup& Race);
	void Join(TSharedRef<IRaceLink> Over, const FRacePerson& Who, const FString& Code);
	/** Tells the others and goes. */
	void Leave(const FString& Why = FString());
	void SetReady(bool bReady);
	/** Another car or driver. Not while racing. */
	void Dress(const FRacePerson& Who);
	void ChangeSetup(const FRaceSetup& Race);
	/** Host only: everybody loads the course. */
	bool Start();
	/** Host only: somebody has to go. */
	void Remove(int32 Slot);
	/** Right before a level loads and this game can't say anything for a while. The others wait instead of giving up. */
	void Busy();
	/** The others are in a race that began without us. */
	bool IsWaitingForNext() const { return State == EState::Lobby && bRaceOn; }
	/** After a race: back to waiting for the next one. */
	void BackToLobby();
	EState GetState() const { return State; }
	bool IsHost() const { return Me >= 0 && Me == HostSlot; }
	int32 GetMe() const { return Me; }
	int32 GetHost() const { return HostSlot; }
	const TArray<FRacePerson>& GetPeople() const { return People; }
	const FRacePerson* Person(int32 Slot) const { return People.FindByPredicate([Slot](const FRacePerson& P) { return P.Slot == Slot; }); }
	const FRaceSetup& GetSetup() const { return Setup; }
	const FString& GetCode() const { return Code; }
	/** What's built into this player's car in this race. */
	TMap<FName, int32> MyLevels() const;
	/** Why it ended, in words for the player. Stays until the next try. */
	const FString& GetProblem() const { return Problem; }
	/** The round trip to somebody, in ms, or -1. */
	float PingOf(int32 Slot) const;
	/** Somebody in this race hasn't been heard for this long, in seconds. */
	float SilenceOf(int32 Slot) const;
	/** What the host starts with: a course, four Tank Chasers, and everybody's own car fully upgraded, so the garage doesn't decide. */
	static FRaceSetup Usual();
	/** The rules that work with friends. */
	static TArray<const FRaceRuleRow*> Rules();
	/** Opens the level. Set by whoever runs the menus. */
	TFunction<void(const FString& Level)> Open;
	/** The level that has to open, until somebody has done it. Between two levels there's nobody, and the next one who comes looks here. */
	FString Pending;
	/** It ended while a race was running or loading, so the player has to get back to the menu, which says why. True once. */
	bool IsStranded() { const bool b = bStranded; bStranded = false; return b; }
	/** The answer to somebody who can't come in. */
	static TArray<uint8> No(const FString& Why);
	static bool IsHello(const TArray<uint8>& Bytes);
	/** Once a picture while no race runs. The race calls Before and After instead. */
	void Tick();

	// ---- For the race director
	void Enter(ARaceDirector& Race);
	void Exit(const ARaceDirector& Race);
	/** Everybody but the Tank Chasers, in the order of their places. */
	void FillGrid(ARaceDirector& Race);
	int32 RivalsNow() const { return RivalCount; }
	/** True while somebody is still loading. The countdown waits. */
	bool Waits() const { return !bGo; }
	/** News from the others, and the clock. Dt may come back a little longer or shorter. */
	void Before(ARaceDirector& Race, float& Dt);
	void After(ARaceDirector& Race);
	/** Who the Tank Chasers go by and go after: the best person who's still driving. */
	int32 Focus(const ARaceDirector& Race) const;
	/** Is anybody of the people still on the way? */
	bool AnyoneDriving(const ARaceDirector& Race) const;
	/** Things only one game decides, and the others have to hear of. */
	void TellRam(ARaceDirector& Race, FRacer& By, FRacer& To, float Damage, const FVector& Push, float Spin, FName Points, const FVector& Point);
	void TellStomp(ARaceDirector& Race, FRacer& By, FRacer& To);
	void TellHurt(const FRacer& Victim, int32 By, FName Points, bool bOut, float Clock);
	void TellItem(const FRaceThing& Thing, float Clock);
	void TellBox(int32 Box, int32 Racer, float Clock);
	void TellBridge(int32 Bridge, int32 Racer, float Clock);
	void TellGone(int32 Thing);
	void TellLoot(int32 Thing, int32 Owner, int32 Loot);
	void TellFinish(const FRacer& X);
	/** Last One Swims: the host says who that is. */
	void TellSwim(const FRacer& X);
	/** A number for everything that is thrown or dropped, the same in every game. */
	int32 NextThing() { return (Me + 1) * 100000 + ++Thrown; }
	/** This player's car passes through everyone for a moment, as the others see it do. False while somebody is still inside it. */
	void Ghost(FRacer& X, bool bOn);
	bool EndGhost(const ARaceDirector& Race, FRacer& X);

	// ---- F1, page "Online race"
	static inline float SendRate = 30.f, RivalRate = 20.f, Silence = 6.f;

	// For measuring
	struct FCount { int64 BytesOut = 0, BytesIn = 0, PacketsOut = 0, PacketsIn = 0, Refused = 0, Rams = 0, RamsHeard = 0, RamsCounted = 0; } Counts;

private:
	/** How things stand with one of the others. */
	struct FTalk
	{
		double Heard = 0., SentAt = 0.;
		uint16 SeqOut = 0, SeqIn = 0;
		bool bAny = false;
		/** When they said that a level loads, or 0. */
		double BusyAt = 0.;
		/** What has to arrive, in order. Goes along with every packet until the other one says it's there. */
		struct FNews { uint16 Id; bool bMore; TArray<uint8> Bytes; };
		TArray<FNews> Out;
		/** The beginning of something long that came in pieces. */
		TArray<uint8> Part;
		/** That something was too long, and the rest of it counts for nothing. */
		bool bSkip = false;
		uint16 NextOut = 1, NextIn = 1;
		/** Their clock against ours. */
		uint32 TheirTime = 0; double TheirTimeAt = 0.;
		struct FPing { double At, Trip, Ahead; };
		TArray<FPing> Pings;
		double Trip = -1., Ahead = 0.;
	};
	enum class ENews : uint8 { Welcome = 1, People, Ready, Dress, Setup, Load, Loaded, Go, Bye, Out, Ram, Stomp, Hurt, Item, Box, Bridge, Gone, Loot, Finish, Busy, Swim, Back };

	void Reset();
	/** The host decides about the longer course for everybody. */
	static FRaceSetup Settled(FRaceSetup Race);
	friend struct FTogetherTest;
	/** False, and out of the race, if this version doesn't know what the host has chosen. */
	bool HearSetup(FRaceReader& In);
	/** The car somebody drives in this race. */
	FName CarOf(const FRacePerson& P) const { return Setup.FixedCar.IsNone() ? P.Car : Setup.FixedCar; }
	void Fail(const FString& Why);
	void Begin(TSharedRef<IRaceLink> Over, const FRacePerson& Who);
	void Listen();
	void Hear(const FString& From, const TArray<uint8>& Bytes);
	void HearHello(const FString& From, FRaceReader& In);
	void HearNews(int32 From, FRaceReader& In);
	void HearCars(int32 From, FRaceReader& In);
	void Speak(bool bCars);
	/** One packet, with the news from this one on. Says which news would be next. */
	int32 Post(int32 Slot, FTalk& T, const TArray<uint8>& Cars, int32 First = 0);
	/** All the news at once, because this game can't say anything for a while after it. */
	void Flush();
	void TellGo();
	void Tell(int32 Slot, const FRaceWriter& News);
	void TellAll(const FRaceWriter& News);
	void TellPeople();
	/** Two people with the same driver get a number, so everybody can be told apart. */
	void NameApart();
	void WritePeople(FRaceWriter& W) const;
	void Lost(int32 Slot);
	/** Who decides once the host is gone: the first of those who still drive, or else the first of all. Everybody has to get the same answer, so it only looks at what everybody knows. */
	int32 NextHost() const;
	bool IsOut(int32 Slot) const { return !Roster.Contains(Slot) || Back.Contains(Slot); }
	void TakeOver(ARaceDirector& Race, int32 Slot);
	void LoadRace(FRaceReader& In);
	bool EverybodyLoaded() const;
	/** The host's clock, in seconds, as well as this game knows it. */
	double Shared() const { return Link ? Link->Now() + Ahead : 0.; }
	/** Seconds since GO. */
	double RaceTime() const;
	FRaceWriter News(ENews What) const { FRaceWriter W; W.U8(uint8(What)); return W; }
	/** Which game decides about this racer. */
	int32 OwnerOf(const FRacer& X) const { return X.Slot >= 0 && !X.bLeft ? X.Slot : HostSlot; }
	void WriteCars(ARaceDirector& Race, FRaceWriter& Out, bool bRivals);
	void HearCar(ARaceDirector& Race, FRacer& X, FRaceReader& In, double Sent);

	EState State = EState::Off;
	TSharedPtr<IRaceLink> Link;
	FRacePerson Mine;
	TArray<FRacePerson> People;
	TMap<int32, FTalk> Talks;
	FRaceSetup Setup;
	FString Problem, Code;
	int32 Me = -1, HostSlot = 0, RivalCount = 0, Thrown = 0;
	uint32 Session = 0, Hello = 0;
	double HelloAt = 0., Since = 0.;
	/** The moment of GO on the host's clock, and how far the host's clock is ahead of ours. */
	double GoAt = 0., Ahead = 0.;
	/** GO is known. */
	bool bGo = false;
	/** The host's clock isn't known yet, because the host is new. Until then our own goes on, and a GO on that clock waits here. */
	bool bAdrift = true, bNextGo = false;
	double NextGo = 0.;
	/** A new host says everything once more a little later, for those who hadn't noticed yet who the host is. */
	double AgainAt = 0.;
	/** A race is running, whether we are in it or not. */
	bool bClock = false, bRaceOn = false, bStranded = false;
	TWeakObjectPtr<ARaceDirector> Racing;
	/** Who started in this race, and which of them are back in the lobby. Their places stay taken until it's over. */
	TArray<int32> Roster, Back;
	/** From the clock of the physics to the race's. */
	double Later = 0.; bool bLater = false;
	double NextCars = 0., NextRivals = 0.;
	uint64 Ticked = 0;
	FTSTicker::FDelegateHandle Ticker;
};
