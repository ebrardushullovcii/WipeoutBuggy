#pragma once

#include "CoreMinimal.h"
#include "ViewCull.h"

class UWorld;

/**
 * The cruise ship's loungers and beach balls rest in the picture until you could see that they moved.
 *
 * About 75 of them slide over the deck whenever the ship leans, which is about 225 pieces. Their kind is sent to the graphics card as a whole whenever one piece of it moved,
 * so one lounger that trembles against the rail at the far end of the ship, 400 m away, sent all of them again in every picture.
 *
 * Where a thing really is stays exact and is counted in every picture as before: sliding, bouncing off the rail and the car knocking it away don't change.
 * Only the place it is drawn at waits. It is drawn anew as soon as one of its kind is on the screen, or within a wide rim around it,
 * and is off by more than half a dot there. Then all of its kind are drawn where they really are, because sending them costs the same for one as for all.
 * So nothing on the screen is ever further from its real place than half a dot, and nothing jumps when you come near or turn round:
 * what is outside the rim is put right before it comes in.
 *
 * F1, "Map speed" and "What costs speed": "Ship: loungers and beach balls are sent". It starts at "In every picture", as before, until somebody has looked at it on a real screen:
 * the cloud counted it and saw no picture of it. "Map speed" also has how many dots a thing may be off, 0.5 to start with, and how many pictures in a hundred sent them.
 *
 * It saves little, see docs/map-speed.md: while the ship leans and you drive among the loungers, 94 pictures in 100 still send them.
 */
struct FShipRest
{
	/** Where a thing is drawn, and how it's turned. */
	struct FShown
	{
		FVector2f At = FVector2f::ZeroVector;
		float Turn = 0.f, High = 0.f;
		bool bSet = false;
	};

	/** Once per picture, before the things are looked at. */
	explicit FShipRest(const UWorld* World);
	/** Every thing of a kind, before any is drawn: is it off by more than you could see? Kind is 0 for loungers and 1 for balls. */
	void Look(const FShown& Shown, const FVector2f& At, float Turn, int32 Kind);
	/** True when this kind is drawn where it really is in this picture. Then put At, Turn and the ground's height into its FShown. */
	bool Follows(int32 Kind) const { return bFollows[Kind]; }
	/** After the last thing: counts for the F1 line. */
	void Done();

	/** From the F1 menu, off to start with: until it's on, every thing follows in every picture, as before. */
	static inline bool bOn = false;
	/** How far from its real place a thing on the screen may be drawn, in dots of the picture. */
	static inline float Dots = 0.5f;
	/** Of the last hundred pictures with loose things, how many drew them anew. */
	static inline int32 SentOfHundred = 0;
	/** Since the game started: pictures with loose things, and those that drew them anew. For the speed test's report. */
	static inline int32 AllPictures = 0, AllSent = 0;

private:
	const FViewCull& View;
	/** Centimetres that one dot covers, one centimetre in front of the camera. */
	double DotPerDeep = 0.;
	bool bFollows[2] = { false, false };
	static inline int32 Pictures = 0, Sent = 0;
};
