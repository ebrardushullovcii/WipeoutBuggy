#include "RaceLink.h"

void FRaceWorseLink::Send(const FString& To, const TArray<uint8>& Bytes)
{
	if (Lost > 0.f && Dice.FRand() < Lost) return;
	const float Wait = FMath::Max(Delay + (Uneven > 0.f ? Dice.FRandRange(-Uneven, Uneven) : 0.f), 0.f) * 0.001f;
	if (Wait <= 0.f && Waiting.IsEmpty()) { Real->Send(To, Bytes); return; }
	Waiting.Add({ Real->Now() + Wait, To, Bytes });
}

void FRaceWorseLink::Tick()
{
	const double Time = Real->Now();
	for (int32 i = 0; i < Waiting.Num();)
	{
		if (Waiting[i].At > Time) { ++i; continue; }
		Real->Send(Waiting[i].To, Waiting[i].Bytes);
		Waiting.RemoveAt(i);
	}
	Real->Tick();
}
