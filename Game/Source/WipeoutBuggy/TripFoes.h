#pragma once

#include "CoreMinimal.h"
#include "TripFolk.h"
#include "TripSecondHalf.h"

class ARoadTrip;
struct FBuggyLanding;
struct FSurfer;

/** What somebody in Road Trip does besides running at the car. */
enum class ETripJob : uint8 { None, Link, Ring, Run, Roll, Bull, Throw, Kite, Hitch, Steal, Dress, Hide, Build, Float, Fly, Sing, Pair };
/** What makes an elite special. Each has a colour of its own on the ground. */
enum class ETripTwist : uint8 { None, Swift, Giant, Splitter, Drummer, Thrower, Slammer, Bomber, Anchor, Num };

/**
 * A place where something is about to hit. It's on the ground before it hurts, so there is always time to steer away. The page in the browser and the game draw the same list.
 * A donut hits between Length and Radius, and a cone reaches Radius far with half an angle of Length.
 * A circle of Radius around At, a lane of Length and twice Radius from At along Way, or a front that runs outward from At to Radius.
 */
struct FTripDanger
{
	enum class EKind : uint8 { Circle, Lane, Front, Donut, Cone };
	EKind Kind = EKind::Circle;
	FVector2f At = FVector2f::ZeroVector, Way = FVector2f(1.f, 0.f);
	/** In cm, and how fast a front runs. */
	float Radius = 300.f, Length = 0.f, Pace = 1700.f;
	/** An arm that goes round its boss this fast, in radians a second. It keeps hurting until it ends. */
	float Turns = 0.f;
	/** On the crowd's clock. */
	double Born = 0, Lands = 0, Ends = 0;
	/** 0 for a lane that only shows the way. Whoever charges along it does the hitting. */
	float Damage = 0.f, Kick = 0.f;
	FName By;
	int32 Owner = 0;
	bool bDone = false;
	/** Only throws the car up. It shows in another color, and nobody has to run from it. */
	bool bToy = false;
	/** Comes after the car for the first part of its warning and then stays where it is. */
	bool bFollows = false;
	/** A red light: it stays with the car and only hits who is still driving when it ends. Whoever stands or flies gets a push when it turns green. */
	bool bStill = false;
	/** Driving faster than this is driving, in cm/s. */
	static constexpr float Stands = 450.f;
	/** 0 when it shows up, 1 when it hits. */
	float Share(double Clock) const { return FMath::Clamp(float((Clock - Born) / FMath::Max(Lands - Born, .01)), 0.f, 1.f); }
	/** Where a front is by now, in cm from At. */
	float Front(double Clock) const { return FMath::Clamp(float(Clock - Lands) * Pace, 0.f, Radius); }
	/** Whether a place is inside it. Not for a front, which is only where it runs. */
	bool Covers(const FVector2f& Where, float Margin = 0.f) const;
	/** Whether this place gets hit within the next so many seconds. For test drivers. */
	bool Reaches(const FVector2f& Where, double Clock, float Within, float Margin = 0.f) const;
};

struct FTripMind
{
	ETripJob Job = ETripJob::None;
	ETripTwist Twist = ETripTwist::None;
	int32 State = 0, Group = 0;
	float Time = 0.f, Next = 0.f, Carried = 0.f, Pace = 0.f;
	FVector2f Aim = FVector2f::ZeroVector, Way = FVector2f::ZeroVector;
	FVector Last = FVector::ZeroVector;
};

/** Coming closer, standing and waiting for their turn, running at the car, and everybody for himself. */
enum class ETripGroup : uint8 { Come, Wait, Rush, Loose };

/** A group of one kind. TripPacks.cpp moves the group, and everybody in it walks to his place. */
struct FTripGroup
{
	int32 Id = 0, Look = 0, Many = 0, Alive = 0;
	FName Kind;
	ETripGroup State = ETripGroup::Come;
	FVector2f At = FVector2f::ZeroVector, Way = FVector2f(1.f, 0.f);
	float Pace = 600.f, Wide = 0.f, Time = 0.f, Waited = 0.f;
	/** Still takes in whoever the car has left behind. */
	bool bGathers = false;
	TArray<FVector2f> Free;
};
struct FTripMate { int32 Group = 0; FVector2f Spot = FVector2f::ZeroVector; };

/** A row of people holding hands. It slides in front of the car. */
struct FTripLine
{
	TArray<int32> Who;
	FVector2f At = FVector2f::ZeroVector, Way = FVector2f(1.f, 0.f);
	bool bSet = false;
	float Time = 0.f;
};

struct FTripBoss
{
	int32 Id = 0, Next = 0, Phase = 0, Left = 0, State = 0;
	TArray<FName> Moves;
	FName Act;
	float Time = 0.f, Rest = 2.5f, Pace = 1.f, Began = 0.f, Health = 0.f, Spare = 0.f, Behind = 0.f, Lasts = 1.f;
	/** Seconds he is still open for a hit with the car, how often that happened, and how much of his health it cost. */
	bool bTired = false;
	/** He opens where he lands, because the car had already passed him. */
	bool bOpensNext = false, bAgain = false;
	float Open = 0.f, ByRam = 0.f;
	int32 Rams = 0;
	/** What the weapons have done to him, in how many seconds, and when his health is fitted to it again. Born is what he came with. */
	float Dealt = 0.f, Fought = 0.f, NextFit = 3.f, FitAt = 0.f, DealtAt = 0.f, Rate = 0.f, Born = 1.f;
	/** His fitted health never passes this. Hits for a share of his health would chase it up without an end. */
	float FitMost = 0.f;
	/** The king's last moment, and his arena. */
	bool bKneels = false;
	float Kneeling = 0.f, Court = 0.f, Spin = 1.f;
	double Roped = 0;
	FVector2f Middle = FVector2f::ZeroVector;
	TArray<TArray<FName>> Acts;
	bool bDives = false;
	FVector2f Aim = FVector2f::ZeroVector, Way = FVector2f::ZeroVector;
	FTripBossSecondHalf SecondHalf;
};

/** One row of data/trip_minutes.csv and of data/trip_bosses.csv. */
/** The big thing that only happens in one land, while it runs. See TripLands.cpp. */
struct FTripLandMove
{
	FName What;
	int32 Left = 0;
	float Time = 0.f, Turn = 1.f;
	FVector2f At = FVector2f::ZeroVector, Way = FVector2f::ZeroVector;
};

struct FTripMinute
{
	FName Name;
	FString Title;
	/** Only there. Any means anywhere. */
	FName Land;
	int32 From = 0, To = 0;
	TArray<TPair<FName, float>> Mix, Events;
	float Crowd = 1.f, Rate = 1.f;
};
struct FTripBossInfo
{
	FName Name, Land;
	int32 From = 0;
	float Health = 1.f, Pace = 1.f, Size = 1.f;
	/** How many times as long as the others he lasts at least. */
	float Lasts = 1.f;
	/** One list for each of his three acts. */
	TArray<TArray<FName>> Acts;
	FString Line;
};

/** What the enemies and bosses of Road Trip remember during one trip. ARoadTrip holds one as Foes, and Foes may look at everything in the trip.
 * TripHunt.cpp sends them, TripFoes.cpp is what each kind does, TripBosses.cpp the bosses. docs/road-trip-enemies.md explains it. */
struct FTripFoes
{
	/** Once, when a trip begins. */
	void Start(ARoadTrip& Trip);
	/** Every step while the trip runs, right before the crowd moves. */
	void Step(ARoadTrip& Trip, float Dt);
	/** Somebody was sent, before he is seen. */
	void Sent(ARoadTrip& Trip, FSurfer& Who);
	/** Moves whoever has a job of his own. False for everybody else. */
	bool Move(ARoadTrip& Trip, FSurfer& S, float Dt);
	/** Everybody without a job of his own, once he's at the car: he keeps a gap, and jumps at it from there. False while he's still on his way. */
	bool Mob(ARoadTrip& Trip, FSurfer& S, float Dt);
	/** Moves a boss. */
	void MoveBoss(ARoadTrip& Trip, FSurfer& S, float Dt);
	/** Sends the next boss: the one who lives in this land, or somebody who hasn't been here yet. */
	FSurfer& SendBoss(ARoadTrip& Trip, float Metres = 58.f, FName Want = NAME_None);
	/** As if the trip had just been won, to try the endless part. */
	void GoEndless(ARoadTrip& Trip);
	/** One of the events that data/trip_minutes.csv names. False when nobody knows it. */
	bool Event(ARoadTrip& Trip, FName What);
	FSurfer& SendElite(ARoadTrip& Trip, ETripTwist Twist = ETripTwist::None);
	/** Which minute it is by its theme, and whoever it sends next. */
	const FTripMinute* Minute() const { return Theme >= 0 ? &Minutes[Theme] : nullptr; }
	FName Pick(ARoadTrip& Trip) const;
	FName PickAny(ARoadTrip& Trip) const;
	/** How many of a kind may be around in that minute. */
	static int32 Most(FName Who, int32 Minute);
	void SetTheme(ARoadTrip& Trip, int32 Index);
	int32 Riders() const { return Aboard; }
	/** Everybody this close to a drummer runs faster. */
	float PaceOf(const FSurfer& S, double Clock) const;
	/** Themes and events, by the clock. */
	void Plan(ARoadTrip& Trip, bool bBreath);
	/** Whoever is busy with something doesn't turn up somewhere else. */
	bool Keeps(const FSurfer& S) const;
	/** Minutes since the win, and how much harder everything hits because of it. */
	float Late(const ARoadTrip& Trip) const;
	float LateHits(const ARoadTrip& Trip) const;
	/** What endless has added so far, for the screen: name and how many times. */
	TMap<FName, int32> Curses;
	/** Whether this kind comes in groups, how many they are by now, and a group of them at a place. With bRush they run at the car at once. */
	static bool InGroups(FName Who);
	int32 GroupSize(const ARoadTrip& Trip, FName Who) const;
	FTripGroup* SendGroup(ARoadTrip& Trip, FName Who, const FVector2f& At, int32 Many, bool bRush = false);
	/** A place for a group with room around it, so many metres away. */
	FVector2f Opening(ARoadTrip& Trip, float Least, float Most) const;
	/** Somebody the car has left behind goes ahead of it with others of his kind. */
	void Rejoin(ARoadTrip& Trip, FSurfer& S);
	/** With too many at the car at once, whoever isn't right next to it walks back out into a group and waits for his turn. */
	bool StepBack(ARoadTrip& Trip, FSurfer& S, float Metres);
	/** How many may press the car at once. */
	int32 FrontNow(const ARoadTrip& Trip) const;
	/** Walks him to his place in his group. False when he's on his own. */
	bool March(ARoadTrip& Trip, FSurfer& S, float Dt);
	/** Who is sent next. It stays the same until there is room for all of them. */
	FName Sends;
	TArray<FTripGroup> Groups;
	/** The boss who can be rammed right now, if there is one. */
	const FTripBoss* OpenBoss() const { return Alive.FindByPredicate([](const FTripBoss& B) { return B.Open > .2f; }); }
	int32 BossesAlive() const { return Alive.Num(); }
	const TArray<FTripBoss>& BossesHere() const { return Alive; }
	/** The trip goes on in another land: whoever was here is gone, with everything they were up to. */
	void LeaveLand() { Folk.Leave(); Groups.Reset(); Mates.Reset(); Sends = NAME_None; PlannedMinute = -1; Show = FTripLandMove(); Blasts.Reset(); Minds.Reset(); Lines.Reset(); Alive.Reset(); Dangers.Reset(); Later.Reset(); Working.Reset(); Queue.Reset(); Jumping = JumpingNow = Around = AroundNow = Aboard = 0; DrumUntil = 0; HitFrom = FVector2f::ZeroVector; }

	FTripFolk Folk;
	TArray<FTripMinute> Minutes;
	TArray<FTripBossInfo> Bosses;
	/** What is about to hit, for the drawing and for test drivers. */
	TArray<FTripDanger> Dangers;
	/** Where the special move that is hitting right now comes from. Zero in between. */
	FVector2f HitFrom = FVector2f::ZeroVector;
	/** What hit the car how hard, for the reports. */
	TMap<FName, float> Hurts;
	/** Every event there is, in the order of the F1 page. */
	static TConstArrayView<FName> Events();
	/** An event that belongs to one land. It is false while another one runs or a boss is there. */
	bool StartShow(ARoadTrip& Trip, FName What);
	static const TCHAR* TwistName(ETripTwist Twist);
	static FLinearColor TwistColor(ETripTwist Twist);

	/** What is left of a big hit. All of them together take about a third of the car within 14 seconds at most, so nobody loses a full car to one boss who stands on it. */
	float Spare(const ARoadTrip& Trip, float Damage);
	/** One of the land's patterns on the ground is running. */
	bool HasShow() const { return Show.Left > 0; }
private:
	FTripLandMove Show;
	/** Where a ticking elite goes off, and when. */
	TArray<TPair<double, FVector2f>> Blasts;
	float ToldAnchor = -100.f;
	void MoveShow(ARoadTrip& Trip, float Dt);
	friend class FTripShows;
	friend struct FTripFolk;
	friend struct FTripSave;
	friend struct FTripSecondHalf;
	friend struct FTripLaps;
	friend struct FTripSquads;
	TMap<int32, FTripMind> Minds;
	TMap<int32, FTripLine> Lines;
	TArray<FTripBoss> Alive;
	TArray<FName> Met, Coming;
	TMap<FName, float> CurseIn;
	float WonAt = -1.f;
	int32 LateMinutes = 0;
	/** How many are jumping at the car, and how many stand around it. Counted while the crowd moves. */
	int32 Jumping = 0, JumpingNow = 0, Around = 0, AroundNow = 0;
	float ToldAround = -100.f;
	void Endless(ARoadTrip& Trip, float Dt);
	TSet<FName> Told;
	/** How many of each kind there are right now. */
	TMap<FName, int32> Working;
	TSet<int32> Played;
	TArray<TPair<float, FName>> Queue;
	/** Whatever sends somebody while the crowd is moving waits here until the next step. */
	TArray<TFunction<void()>> Later;
	TMap<int32, FTripMate> Mates;
	float MatesIn = 0.f, NextRush = 0.f;
	int32 Pressing = 0;
	/** The place inside the king's ropes belongs to him and the car. Null while there is none. */
	const FTripBoss* KingsCourt() const { return Alive.FindByPredicate([](const FTripBoss& B) { return B.Court > 0.f; }); }
	void MoveGroups(ARoadTrip& Trip, float Dt);
	void ShowDanger(ARoadTrip& Trip);
	FTripGroup& Found(ARoadTrip& Trip, FName Who, const FVector2f& At, int32 Many);
	void Join(ARoadTrip& Trip, FTripGroup& G, FSurfer& S);
	static FVector2f Place(const FTripGroup& G, const FVector2f& Spot);
	int32 Theme = -1, LastGroup = 0, Aboard = 0, PlannedMinute = 0;
	/** What special moves may still take right now, as a share of a full car. It fills up again, so several mistakes in a row hurt but don't end a trip at once. */
	float Leeway = .35f;
	double LeewayAt = 0, HitRest = 0, NextMelon = 0, NextCharge = 0, NextDive = 0, NextMark = 0, DrumUntil = 0;
	FVector2f Drum = FVector2f::ZeroVector;
	float DriftLeft = 0.f, BoostFor = 0.f;

	FTripMind& Give(const FSurfer& S, ETripJob Job);
	/** One line about a kind the first time it comes. */
	void Tell(ARoadTrip& Trip, FName What, const TCHAR* Line);
	bool Hit(ARoadTrip& Trip, float Damage, FName By, const FVector2f& From, float Kick = 0.f, const FSurfer* Who = nullptr);
	FTripDanger& Mark(ARoadTrip& Trip, FTripDanger::EKind Kind, const FVector2f& At, float Radius, float Seconds, float Damage, FName By, int32 Owner = 0);
	FTripDanger& Lane(ARoadTrip& Trip, const FVector2f& At, const FVector2f& Way, float Length, float Half, float Seconds, FName By, int32 Owner);
	void Throw(ARoadTrip& Trip, const FVector& From, const FVector2f& To, float Seconds, float Radius, float Damage, FName By, int32 Owner);
	/** Where the car will be. */
	FVector2f Soon(ARoadTrip& Trip, float Seconds) const;
	void Walk(ARoadTrip& Trip, FSurfer& S, const FVector2f& Way, float Pace, float Dt, bool bRides = false);
	bool Touches(ARoadTrip& Trip, const FSurfer& S, float Metres) const;
	void MoveDangers(ARoadTrip& Trip, float Dt);
	void MoveLines(ARoadTrip& Trip, float Dt);
	void Elite(ARoadTrip& Trip, FSurfer& S, FTripMind& M, float Dt);
	void Gone(ARoadTrip& Trip, const FTripMind& M, const FSurfer* S);
	static bool IsPattern(FName Act);
	static bool Stands(FName Act);
	void Beat(ARoadTrip& Trip, FSurfer& S, FTripBoss& B, int32 i);
	bool Pattern(ARoadTrip& Trip, FSurfer& S, FTripBoss& B, float Dt);
	void Blow(ARoadTrip& Trip, const FTripBoss& B, float Time, float Dt);
	void Reel(ARoadTrip& Trip, FSurfer& S, FTripBoss& B, float Time, float Dt);
	void Opens(ARoadTrip& Trip, FSurfer& S, FTripBoss& B);
	void Rammed(ARoadTrip& Trip, FSurfer& S, FTripBoss& B);
	void Fight(ARoadTrip& Trip, FTripBoss& B, float Dt);
	void Court(ARoadTrip& Trip, FTripBoss& B, float Dt);
	int32 Openings = 0;
	bool StartMove(ARoadTrip& Trip, FSurfer& S, FTripBoss& B, FName Act);
	void ReadTables();
};
