#pragma once

#include "CoreMinimal.h"

/** Where a gift from the passport goes. */
enum class EGift : uint8 { Roof, Horn, Show, Title, Count };

/** One line of data/passport_gifts.csv. */
struct FPassportGift
{
	FName Name;
	EGift Kind = EGift::Roof;
	FString Title, What, Icon;
	/** A model of props.json on the roof and in a show, or the name of a sound. */
	FName Piece, Idle, Busy;
	/** How high it is: cm on the roof and in a show, and points on the title. */
	float Tall = 60.f;
	/** Horns only: how loud, how many versions of the sound there are, and what the sign on the title says. */
	float Loud = 1.f;
	int32 Versions = 1;
	FString Says;
};

/**
 * What the pages of the passport bring: a figure for the roof, another horn, a show after a win, or somebody beside the car on the title. Looks and sounds only.
 * Every full page is one pick out of three. What was picked lies with the achievements, so the cloud brings it along.
 * What is on the car right now is this computer's own business and has a small file of its own.
 */
namespace PassportGifts
{
	const TArray<FPassportGift>& All();
	const FPassportGift* Find(FName Name);
	bool Owns(FName Name);
	int32 HowMany(EGift Kind = EGift::Count);
	/** Full pages nobody has picked anything for yet. */
	int32 Waiting();
	/** The three to choose from, and always the same three until one is taken. Fewer at the very end. */
	TArray<FName> Offers();
	/** Takes one of the three, and puts it on. */
	bool Take(FName Name);
	/** What is on right now. Nothing for the way the game comes. */
	const FPassportGift* Worn(EGift Kind);
	void Wear(EGift Kind, FName Name);
	/** The chosen horn, or the usual one. Returns what it says. */
	FString Honk(const UObject* World, const FPassportGift* Other = nullptr);

	/** F1: try one out without having it. None for what is really on. It's forgotten when the game closes. */
	inline FName Try[int32(EGift::Count)];
	inline float HornLoud = 1.f;
	/** F1: a gift to pick, without any stamps for it. */
	inline int32 Pretend = 0;
}
