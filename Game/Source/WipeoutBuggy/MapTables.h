#pragma once

#include "CoreMinimal.h"
#include "MapEventClock.h"

class FTunePage;

/** One number of a map's trick, from data/map_tricks.csv. The F1 menu changes Value, and everybody reads it from there. */
struct FMapNumber
{
	FName Map, Name;
	FString Line, Unit;
	double Value = 0., Start = 0., Step = 1., Least = 0., Most = 0.;
	int32 Digits = 0;
};

/** One place that belongs to a trick, from data/map_zones.csv. In the game's own axes and in cm. */
struct FMapZone
{
	FName Map, Kind, Name;
	/** Both are the same when the table only gives one. */
	FVector2f At = FVector2f::ZeroVector, To = FVector2f::ZeroVector;
	float Width = 0.f;
	/** Along a road: its number from 1 on, and metres from its start. */
	int32 Road = 0;
	float From = 0.f, Until = 0.f;
	/** The way from At to To. */
	FVector2f Way() const { return (To - At).GetSafeNormal(); }
	float Length() const { return FVector2f::Distance(At, To); }
};

/** The three tables behind the maps' tricks. Read once, when somebody asks for the first time. */
struct FMapTables
{
	/** Null when the table doesn't have it. The place in memory never changes. */
	static FMapNumber* Number(FName Map, FName Name);
	static TArray<const FMapZone*> Zones(FName Map, FName Kind);
	/** The first one of a kind, or null. */
	static const FMapZone* Zone(FName Map, FName Kind);
	/** The map's big event, or null if it has none or only water. */
	static FMapEventPlan* Event(FName Map);
	/** Puts these numbers of a map onto an F1 page, in this order. The names of the saved values are the map's name and the number's. */
	static void Lines(FTunePage& P, FName Map, std::initializer_list<const TCHAR*> Names);
};

/** A number of a trick, by name, for use in code: static const FMapValue Lean(TEXT("Ship"), TEXT("Lean")); */
struct FMapValue
{
	FMapValue(const TCHAR* InMap, const TCHAR* InName) : Map(InMap), Name(InName) {}
	float Get() const
	{
		if (!Is) Is = FMapTables::Number(FName(Map), FName(Name));
		return Is ? float(Is->Value) : 0.f;
	}
	operator float() const { return Get(); }
	/** For switches. */
	bool On() const { return Get() > .5f; }

private:
	const TCHAR* Map;
	const TCHAR* Name;
	mutable const FMapNumber* Is = nullptr;
};
