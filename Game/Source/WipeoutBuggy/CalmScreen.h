#pragma once

#include "CoreMinimal.h"
#include "GameSettings.h"

class APlayerController;

/**
 * Which signs are on the screen while driving. Calm is how the game comes: small signs in the corners, and only what matters right now.
 * Everything else comes when it changes, stays for a few seconds and fades out again. Holding Tab, or left on the D-pad, shows all of it.
 * The player chooses in the settings, "Signs while driving". Which sign follows which rule is on the F1 page "Signs". How it's meant is in docs/calm-screen.md.
 *
 * Every screen has one of these. Each frame it says what is wanted, calls Step(), and paints each sign as strongly as Shown() says.
 */
class FCalmScreen
{
public:
	enum EPiece : uint8 { Health, Boost, Xp, Tank, Wave, Map, Weapons, Throws, Trick, Build, Place, Course, Points, Item, Count };
	enum EWhen : int32 { WhenItMatters, Always, Never };

	/** Few signs. Otherwise everything is there all the time, as big as before. */
	static bool IsOn();
	/** How big the signs are, and how many seconds they stay. */
	static inline float Size = .65f, Stay = 4.f;
	/** Most arrows at the edge of the screen. */
	static inline int32 Arrows = 2;
	/** Leave room for the boss independently of the two other directions. Zero still hides every arrow. */
	struct FEdgeRoom
	{
		int32 Left;
		bool bBoss;
		explicit FEdgeRoom(int32 Wanted) : Left(FMath::Clamp(Wanted, 0, 2)), bBoss(Left > 0) {}
		bool Take(bool bForBoss)
		{
			if (bForBoss && bBoss) { bBoss = false; return true; }
			if (bForBoss || !Left) return false;
			--Left;
			return true;
		}
	};
	static inline bool bGoldChests = true;
	/** The first wave in which some signs come by themselves, so they are met one after the other. */
	static inline int32 ButtonsFrom = 2, MapFrom = 3;
	/** Pixels between the line "Garage points" and the buttons below it on a race's end card, so the duck on the chosen button covers no words. */
	static inline float DuckRoom = 36.f;
	/** Pixels of dark outline around the trick's name while the trick runs. Its bar is only partly full then, and the name crosses the edge. */
	static inline float TrickOutline = 4.f;
	static inline int32 When[Count] = { Always, WhenItMatters, WhenItMatters, WhenItMatters, WhenItMatters, WhenItMatters, WhenItMatters, WhenItMatters, WhenItMatters, WhenItMatters, Always, WhenItMatters, WhenItMatters, WhenItMatters };
	/** For the F1 menu: as if the key was held for so many seconds. */
	static void ShowAll(float Seconds);

	/** The sign comes, or stays a while longer. */
	void Want(EPiece Piece, bool bNow) { if (bNow) Until[Piece] = Clock + Stay; }
	/** Want it whenever this number is another one than last time. The first time doesn't count. */
	void Watch(EPiece Piece, uint32 Value);
	/** Once per frame. The seconds only run while somebody drives. */
	void Step(const APlayerController* Who, float Dt, bool bDriving);
	/** From 0 to 1. */
	float Shown(EPiece Piece) const { return IsOn() ? Alpha[Piece] : 1.f; }
	/** How much room its neighbours leave for it, from 0 to 1. They only move in once it's nearly gone, so nothing lies on top of it. */
	float Room(EPiece Piece) const { return FMath::Min(Shown(Piece) / .3f, 1.f); }
	/** The key for everything is held. */
	bool IsPeeking() const { return bPeek; }
	/** What to paint for that key. Empty when the player uses it for something else. */
	static Sign::FKeyName Key();
	/** Everything goes, for a new round. */
	void Reset();

private:
	static inline double AllUntil = -1.;
	double Clock = 0., Until[Count] = {};
	float Alpha[Count] = {};
	uint32 Seen[Count] = {};
	bool bKnown[Count] = {}, bPeek = false;
};
