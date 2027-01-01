#pragma once

#include "CoreMinimal.h"

class UWorld;
struct FSurfer;

/**
 * You always see your own car. Late in a round a hundred surfers stand around it, and those between the camera and the car used to hide it completely.
 * Whoever is in the way gets small until they aren't any more, with everything they wear and carry, like a tower in the way (InTheWay.cpp). They stay solid and where they are,
 * so you still see who is at your back. Nobody beside the car or ahead of it ever changes, and nothing plays differently: only the picture knows.
 * Looking behind, the car isn't in the picture. Then only those right in front of the lens get small.
 */
struct FSeeCar
{
	// ---- F1, page "Camera"
	static inline bool bOn = true;
	/** So much of their size they keep. */
	static inline float Small = 0.3f;
	/** How big the car counts, next to its body. More also clears what stands close beside the line to it. */
	static inline float Room = 1.1f;
	/**
	 * A boss is far too big for that, and one who suddenly is small would look beaten. So the camera makes way: it rises over him, and where that isn't enough
	 * it slips in between him and the car, as with a wall. Only when he leaves no room at all he isn't drawn, and a round sign with his face shows where he stands.
	 */
	/** So many degrees it may rise for him, and so long he may stand in the picture before he isn't drawn. */
	static inline float BossRise = 18.f, BossWait = 0.7f;
	/** So near the lens, in cm, he isn't drawn at all. A phone cuts off whatever is closer than 4 m with a hard edge, so there he goes before single pieces of him hang in the air. */
	static inline float BossLens = 40.f;
	/** So many degrees it may step aside around the car instead, and how far below the middle of the picture the car may get, so the road ahead and the horizon stay in it. */
	static inline float BossSide = 18.f, BossLow = 18.f;
	/** The body of a boss: where he stands, which way he looks, and half his length, half his width and his height in cm. */
	struct FBody { FVector At = FVector::ZeroVector; FVector2f Way = FVector2f(1.f, 0.f); float Long = 300.f, Wide = 300.f, Tall = 800.f; };
	/** How big a boss is drawn, from his model as it's loaded. Without it the sizes in BodyOf count. Box is in his own directions: ahead, right, up. */
	static void Learn(FName Who, const FBox& Box);
	/** The box of a model has room for everything he ever does with his arms and his board. What stands there is a bit more than half as big, and what sticks out on his roof more than that. */
	static inline float BodyShare = 0.75f;
	/**
	 * What sticks out of him counts too once it covers most of the car: then the time until he isn't drawn runs as well. This much of his box, and the same as BodyShare is off.
	 * More than half of the car's width has to be behind it, so he doesn't disappear only because he stands beside it.
	 */
	static inline float EdgeShare = 0.75f;
	static FBody BodyOf(const FSurfer& S) { return BodyOf(S, BodyShare); }
	static FBody BodyOf(const FSurfer& S, float Share);
	/** How much of the way from one place to another is free of him, from 0 to 1. Grow makes him that much bigger all around. */
	static float FreeOf(const FBody& Body, const FVector& From, const FVector& To, float Grow);
	/** With so many in the way at once, the camera has risen as far as it does for them: this share of what it does in a thick crowd. From higher up more is in the picture, and that costs. */
	static inline float RiseAt = 14.f, Rise = 0.5f;
	/** How many are in the way right now. */
	static inline int32 Now = 0;
	/** For measuring: everybody is only counted and keeps their size. */
	static inline bool bOnlyCounts = false;

	/** Where the lens and the car are in this picture. Asked once, and then for every surfer. */
	struct FView
	{
		bool bAny = false, bCar = false;
		FVector Eye = FVector::ZeroVector;
		FVector2f Way = FVector2f::ZeroVector; // from the lens to the car, seen from above
		float Far = 1.f, Drop = 0.f, Until = 0.f, Radius = 0.f;
	};
	/** From the camera behind the car. Any other one, like the building view, sees everybody as they are. */
	static FView Look(const UWorld* World);
	/** For one place. bCar is off when the car isn't in the picture. */
	static FView From(const FVector& Eye, const FVector& Car, float CarSize, bool bCar);

	/** Does somebody stand between the lens and the car, or right in front of the lens? Foot is where they stand, Half and Tall in cm. */
	static bool Hides(const FView& View, const FVector& Foot, float Half, float Tall)
	{
		const FVector To = Foot - View.Eye;
		const FVector2f P{ FVector2D(To) };
		const float Low = float(To.Z), Top = Low + Tall, Flat = P.Size();
		if (Flat - Half < 190.f && Low < 80.f && Top > -80.f) return true;
		if (!View.bCar) return false;
		const float Along = P | View.Way;
		if (Along <= 0.f || Along >= View.Until) return false; // behind the lens, or as far away as the car
		const float Share = Along / View.Far, Line = View.Drop * Share;
		const float Side = FMath::Max(FMath::Abs(P.X * View.Way.Y - P.Y * View.Way.X) - Half, 0.f), Over = FMath::Max3(Low - Line, Line - Top, 0.f);
		return Side * Side + Over * Over < FMath::Square(View.Radius * Share);
	}
	/** Does most of the car's width lie behind him with all that sticks out? ToCar goes from the lens to the car. */
	static bool EdgeCovers(const FView& View, const FSurfer& S, const FVector& Foot, const FVector& ToCar);
	/** How much of them is seen in this picture. Moves softly, and waits a moment before it grows back, so nobody at the edge flickers. Writes only to this surfer, so workers may call it. */
	static float Keep(const FView& View, FSurfer& S, const FVector& Foot, float Wide, float Dt);
	/** A giant next to the camera takes no more of the picture than LensRoom.h allows. 1 for everybody else. */
	static float Fit(const FView& View, const FSurfer& S, const FVector& Foot);
	/** Makes somebody that small, for their place now and for the one before. Fade is how see-through they are. */
	static void Apply(const FSurfer& S, float Keep, FTransform& At, FTransform& Was, float& Fade);
};
