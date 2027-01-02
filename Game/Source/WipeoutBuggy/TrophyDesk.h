#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "Trophies.h"
#include "TrophyDesk.generated.h"

class IGameStore;
class SWidget;

/**
 * Stands between what was earned and everybody who wants to know. Shows the sign, in a round, in a race and in the menus, and hands achievements and scores over to the store.
 * There is no list of what still has to be sent: it compares what is earned with what the store has, again and again. So it doesn't matter how long nobody was there,
 * whether the game was closed in between, or whether something got lost on the way.
 */
UCLASS()
class UTrophyDesk : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** What the sign says right now. */
	struct FSign { FString Head, Title, Icon; float Age = -1.f; };
	FSign Sign;
	static inline float SignStays = 5.f;
	/** From the F1 menu. */
	static inline bool bSigns = true;
	/** F1 and tests: a sign for this one, earned or not. */
	void Show(FName Trophy);
	/** A sign for something else that was won, such as a car from another mode. They come one after the other, after the achievements. */
	static void Tell(const FString& Head, const FString& Title, const FString& Icon) { FSign S; S.Head = Head; S.Title = Title; S.Icon = Icon; More.Add(S); }

	/** One look at what is missing. True when something went over. */
	static bool HandOver(IGameStore& Store);
	/** One score, if there is a new one. */
	static bool SendScore(IGameStore& Store);
	/** For the F1 menu. */
	static inline double HandedAt = -1.;
	static inline int32 Handed = 0;
	/** Steam takes ten scores in ten minutes, and one at a time. */
	static constexpr float ScoreEvery = 65.f;

private:
	bool Tick(float Dt);
	void Hang();
	void TakeDown();
	TSharedPtr<SWidget> Board;
	TWeakObjectPtr<UWorld> HungIn;
	TArray<FName> Shown;
	FTSTicker::FDelegateHandle Ticker;
	float Look = 0.f, Score = 0.f, Keep = 0.f, Cross = 0.f;
	static inline TArray<FSign> More;
	/** Full pages of the passport, as somebody has last been told. */
	int32 Pages = -1;
	static inline TMap<FName, int32> Told;
	static inline bool bOnItsWay = false;
};

/** The sign itself, for the desk and for pictures of it. */
TSharedRef<SWidget> MakeTrophySign(UTrophyDesk* Desk);
