#pragma once

#include "CoreMinimal.h"

class ARoadTrip;
struct FKey;
struct FTripRoute;
namespace Sign { class FPainter; class FSpots; }

/** A route somebody puts together: the land of every stretch, the last one with the king, one good house rule and one bad one. */
struct FTripOwnMap
{
	static constexpr int32 Stops = 6;
	/** Places in data/trip_zones.csv. */
	int32 Lands[Stops] = {};
	/** Places in the good and the bad half of data/trip_own_rules.csv, from 1 on. 0 is none. */
	int32 Good = 0, Bad = 0;
	/** A place in data/trip_levels.csv. */
	int32 Level = 1;
	/** Which of the sixteen names it has. */
	int32 Called = 0;
	bool operator==(const FTripOwnMap&) const = default;
};

/** Own routes. Everything about one is in its code of nine letters and digits, and its name as a route is "Own-" and that code, so the book, a saved trip and a friend need nothing else. */
namespace TripOwnRoute
{
	/** How many somebody can keep. */
	constexpr int32 Kept = 5;

	struct FRule { FName Name; FString Title, What, Icon; float Tough = 1.f, Pay = 0.f; };
	const TArray<FRule>& Good();
	const TArray<FRule>& Bad();
	const FRule* GoodOf(const FTripOwnMap& Map);
	const FRule* BadOf(const FTripOwnMap& Map);

	/** "K7Q-F2M-9XR". */
	FString Code(const FTripOwnMap& Map);
	/** Finds one in any text, such as a whole message from a friend. */
	bool Read(const FString& Text, FTripOwnMap& Out);
	FString Title(const FTripOwnMap& Map);
	FName NameOf(const FTripOwnMap& Map);
	bool IsOwn(FName Route);
	/** Null when the name isn't one of these. It stays where it is. */
	const FTripRoute* Find(FName Route);
	/** The luggage that an own route brings along, or None. */
	FName Trouble(FName Route);
	/** What it pays besides the level, 1.35 for 135%. */
	float Pays(const FTripOwnMap& Map);

	/** The garage has it. */
	bool IsOpen();
	/** The five on the shelf, and the one that is looked at. */
	int32 Current();
	void Look(int32 Which);
	FTripOwnMap Get(int32 Which);
	void Set(int32 Which, const FTripOwnMap& Map, bool bFromFriend = false);
	bool IsFromFriend(FName Route);
	FTripOwnMap Shuffled();

	// ---- F1
	inline float PayMore = 1.f;
}

/** The page where one is made. FTripPages holds one and gives it the keys while it is open. */
struct FTripMapDesk
{
	bool IsOpen() const { return bOpen; }
	void Open(Sign::FSpots& Spots);
	void Close() { bOpen = false; }
	/** What the desk wants from the garage after a key or a click. */
	enum class EWish : uint8 { None, Back, Drive };
	EWish TakeWish() { const EWish Was = Wish; Wish = EWish::None; return Was; }
	void Press(ARoadTrip& Trip, const FKey& Key, Sign::FSpots& Spots);
	void Paint(const Sign::FPainter& P, ARoadTrip& Trip, Sign::FSpots& Spots, float W, float H, double Now);
	/** The one that is being chosen: a stop from 0 to 5, 6 for the good rule, 7 for the bad one. */
	int32 Slot = 0;

private:
	bool bOpen = false;
	EWish Wish = EWish::None;
	double OpenedAt = 0., SaidAt = -100.;
	double Time = 0.;
	FString Said;
	void Tell(const FString& What) { Said = What; SaidAt = Time; }
	void Choose(ARoadTrip& Trip, int32 Which);
};
