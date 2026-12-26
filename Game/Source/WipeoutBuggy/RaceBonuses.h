#pragma once

#include "GameData.h"

/** The values a race takes from the garage and the driver picker. */
struct FRaceBonuses
{
	static inline bool bGarageRam = true, bDrivers = true;
	float Ram = 10.f, RamTaken = 1.f, DamageTaken = 1.f, Refill = 0.f, BoxReach = 210.f;
	bool bShield = false;

	static FString DriverText(FName Name)
	{
		const FDataRow& Row = FGameData::Get().Table("drivers").Get(Name);
		const FName Stat = Row.Name("Stat");
		if (bDrivers)
		{
			if (Stat == "BoostSeconds" || Stat == "BoostRefill" || Stat == "DamageTaken") return Row.Text("What");
			if (Stat == "PickupRadius") return FString::Printf(TEXT("Picks up item boxes from %d%% farther away"), FMath::RoundToInt(100.f * (Row.Num("Value") - 1.f)));
			if (Stat == "IgnoreFirstHit") return TEXT("Ignores the first hit of the race");
			if (Stat == "Random") return TEXT("Gets a random race bonus at the start");
		}
		return TEXT("No race bonus");
	}

	static FRaceBonuses Apply(FCarInfo& Info, FName Who, FName& RandomPick, FRandomStream& RandomStream)
	{
		FRaceBonuses Out;
		if (bGarageRam) { Out.Ram = Info.RamDamage; Out.RamTaken = Info.RamDamageTaken; }
		if (!bDrivers || Who.IsNone()) return Out;
		const FDataTableFile& Drivers = FGameData::Get().Table("drivers");
		if (Drivers.Get(Who).Name("Stat") == "Random")
		{
			// One choice per race, even when the driving settings are changed mid-race.
			static const FName Choices[] = { "NanaNitro", "BellaForte", "TinaTorque", "CaptainCrumbs", "SirFloats" };
			if (RandomPick.IsNone()) RandomPick = Choices[RandomStream.RandHelper(UE_ARRAY_COUNT(Choices))];
			Who = RandomPick;
		}
		const FDataRow& Bonus = Drivers.Get(Who);
		const FName Stat = Bonus.Name("Stat");
		const float Value = Bonus.Num("Value");
		if (Stat == "BoostSeconds") { if (float* Seconds = Info.Stats.Find(Stat)) *Seconds *= Value; }
		else if (Stat == "BoostRefill") Out.Refill = Value;
		else if (Stat == "DamageTaken") Out.DamageTaken = 1.f + Value;
		else if (Stat == "PickupRadius") Out.BoxReach *= Value;
		else if (Stat == "IgnoreFirstHit") Out.bShield = true;
		return Out;
	}

	/** Reapplying the garage setup must never replenish a spent shield. */
	bool TakeHit(float& Damage, bool& FirstHitTaken) const
	{
		const bool bBlocked = bShield && !FirstHitTaken;
		FirstHitTaken = true;
		if (bBlocked) return false;
		Damage *= DamageTaken;
		return true;
	}

	float RamHit(bool bByPlayer, bool bToPlayer, float RivalDamage) const
	{
		return (bByPlayer ? Ram : RivalDamage) * (bToPlayer ? RamTaken : 1.f);
	}
};
