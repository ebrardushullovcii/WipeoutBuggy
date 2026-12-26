#pragma once

#include "CoreMinimal.h"

class AActor;
class ARoundGame;
class UTextRenderComponent;

/**
 * The airport's departure board, live: which hall opens next, who comes out of it, and what Flight 9 is doing. The rows flip like on a real old board whenever something changes.
 * The board itself is a part of the map, with rows that never change. From close by these lie over them, on the side the camera looks at. AirportTrick.cpp runs it.
 */
class FAirportBoard
{
public:
	/** F1, the airport's page. */
	static inline bool bOn = true;
	/** From how many metres on the camera sees the live rows, instead of the map's own. */
	static inline float Seen = 220.f;

	static constexpr int32 Rows = 5;
	enum class EFlight : uint8 { Delayed, Landing, Landed };
	/** One row: number or hall, who comes, and what about it. */
	struct FRow { FString Is, Who, How; bool operator==(const FRow&) const = default; };

	/** Where the board stands, on the ground. */
	void Begin(AActor* InHome, const FVector& InAt) { Home = InHome; At = InAt; }
	/** Once a frame, also in a pause. Flap puts one dark plate on the board: middle, size, and how far it has flipped. */
	void Draw(ARoundGame& Round, const FVector& Eye, EFlight Flight, TFunctionRef<void(const FVector&, const FVector&, float)> Flap);
	/** By hand: every row flips once. */
	void Flip() { bFlip = true; }
	void Reset()
	{
		Now.Reset(); bFlip = false; Side = 0; NextLook = 0.;
		for (double& T : Flipped) T = -9.;
	}

private:
	static TArray<FRow> RowsFor(ARoundGame& Round, EFlight Flight);
	void Write(int32 Column, const FString& Text);
	TWeakObjectPtr<AActor> Home;
	FVector At = FVector::ZeroVector;
	/** Number, who, how, and Flight 9's own state in its own colour. */
	static constexpr int32 Columns = 4;
	TWeakObjectPtr<UTextRenderComponent> Texts[Columns];
	FString Written[Columns];
	TArray<FRow> Now;
	/** When each row began to flip, on the world's clock. */
	double Flipped[Rows] = { -9., -9., -9., -9., -9. };
	double NextLook = 0.;
	int32 Side = 0, LastLetters = -1;
	EFlight LastFlight = EFlight::Delayed;
	/** How far the writing of several rows has to go down to be in their middle, in cm. */
	float Sunk = 0.f;
	bool bFlip = false, bShown = false;
};

/**
 * A sign over the belt wherever a road is about to cross the runway, because on a belt nobody has a hand free to look around. It hangs on two balloons: there was no money for posts.
 * Only to look at. It says that the plane is late, then that it's on its way, and turns red while it lands.
 */
class FRunwaySigns
{
public:
	/** F1, the airport's page. */
	static inline bool bOn = true;
	/** From how many metres on they are there. */
	static inline float Seen = 170.f;
	/** Where one hangs, on the ground, and which way whoever should read it drives. */
	void Add(const FVector& At, const FVector2f& Way) { Signs.Add({ At, Way }); }
	/** Once a frame. Shape: 0 a cube, 1 a sphere, 2 a cylinder, then middle, size, colour, turn and glow. */
	void Draw(AActor* Home, double Time, const FVector& Eye, FAirportBoard::EFlight Flight, bool bComesNow, TFunctionRef<void(int32, const FVector&, const FVector&, const FLinearColor&, const FQuat&, float)> Bit);

private:
	struct FSign { FVector At; FVector2f Way; TWeakObjectPtr<UTextRenderComponent> Text; int32 Says = -1; bool bShown = false; };
	TArray<FSign> Signs;
};
