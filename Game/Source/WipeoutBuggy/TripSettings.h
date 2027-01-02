#pragma once

#include "CoreMinimal.h"

namespace TripSettings
{
	inline int32 Limit = 1000, BossGoal = 6, CardsGoal = 0, Seed = 0;
	inline float Density = 1.f, BossPeriod = 180.f, GoalSeconds = 1200.f, XpRate = 1.f, Speed = 1.f, Tough = 1.f, BossTough = 1.f;
	inline float Tricks = 1.f, RowTime = 26.f, PrizeTime = 48.f;
	/** Enemies and bosses: how hard their own moves hit, how long you're warned, and how long a boss rests between two moves. */
	inline float Danger = 1.f, Warning = 1.f, BossRest = 1.f;
	/** How much of the car a new level repairs. */
	inline float LevelHeal = .13f;
	/** From level 5 to 22 each level costs so many times as much as the last. */
	inline float LevelGrowth = 1.28f;
	/** Luck for the cards of a new level, on top of the car's own. With 1, half of them give two levels at once and a quarter three. So a trip stops less often, and every stop counts. */
	inline float CardLuck = 1.f;
	/** A chest with one more of a souvenir you have goes into the car without a stop. */
	inline bool bOnlyCard = true;
	inline float MostLuck = 1.5f; // in a chest
	/** How hard the crowd hits. */
	inline float Contact = .85f;
	/** The crowd around the car: metres they keep from it, how many jump at it at once, how hard one such jump hits, how long you see it coming, and how long a full car lasts among them at least. */
	inline float Keep = 3.f, Jumpers = 6.f, JumpHits = .55f, JumpWarning = .5f, Surrounded = 6.f;
	/** The crowd comes in groups: how big they are, metres they stop from the car until it's their turn, metres of room between two of them, how many people may be at the car before the next group runs at it, and how much that grows with the danger. */
	inline bool bGroups = true;
	inline float GroupSize = 1.f, GroupHold = 25.f, GroupGap = 9.f, Front = 14.f, FrontGrows = 4.f;
	/** How big dangerous people are, and how big the bright spot under them is. 0 is no spot. */
	/** How many of the minutes belong to the land of this leg, as long as it has one left. */
	inline float LandMinutes = .7f;
	/** The crowd wears what people wear in that land. */
	inline bool bLandClothes = true;
	inline float DangerSize = 1.f, Spots = 1.f;
	/** Metres a boss keeps in front of a car that drives, so you can see him. 0 lets him follow. And how many people a second there can be at most. */
	/** How clearly a hit on the car shows: the red side of the screen, the shake and the number. 0 is off. */
	inline float HitShows = 1.f;
	/** How wide a beach ball gets at most, in metres. A trip lasts so long that they used to grow until they covered the picture. */
	inline float Ball = 6.f;
	/** How strong the jets of extra tornadoes are, and how many degrees the camera looks up at a tall boss at most. */
	inline float Storms = .4f, BossLookUp = 14.f, BossLean = 6.f;
	/** How many chests in the picture show their time at once. */
	inline int32 ChestTags = 1;
	/** The clock and the level stay on the screen. Otherwise they only come when something happens, like the wave in a round. */
	inline bool bClock = true;
	inline float BossAhead = 27.f, MostNew = 90.f;
	/** How much ordinary surfers take before they fly, times what the minute asks for. */
	inline float Thick = 1.f;
	/** How much harder everything hits with every minute of danger after the first five, so a car that is nearly full still has something to fear. */
	inline float Bite = .1f;
	/** What happens when a boss comes and goes: with a big sign or not, seconds of slow motion, how long cards wait after it, and how far the wave reaches in metres. */
	inline bool bBossShow = true;
	inline float BossSlow = 1.2f, BossHold = 1.8f, BossWave = 45.f;
	/** The share of its health that a car in bad shape gets back at a sight. */
	inline float Fix = .5f;
	/** Somebody's first trips come with a second spare tire. */
	inline bool bFirstSpare = true;
	/** Seconds a boss lasts at least. */
	inline float BossLasts = 75.f;
	/** Off by default: after so many seconds he gets tired and loses health by himself, all of it within 50 seconds. 0 is never. */
	inline float BossTires = 0.f;
	/** How long a boss is open after a big move, the share of his health a hit with the car takes then, how long his fight should last (0 leaves his health alone), and how wide the king's arena is in metres (0 is none). */
	inline float BossOpen = 4.f, BossRam = .08f, BossLength = 75.f, KingCourt = 46.f;
	/** Bosses change the fight once at half health, how long their extra warnings last, and how hard they hit. */
	inline bool bBossSecondHalf = true;
	inline float SecondHalfWarn = 1.f, SecondHalfPower = 1.f;
	/** Endless: how fast it gets worse after the win. 0 leaves it as it was. */
	inline float Overtime = 1.f;
	inline bool bThemes = true, bJobs = true, bElites = true, bSquads = true;
	inline float SquadPower = 1.f;
	/** How hard stunts hit, how often a card is one, how many cards can be rolled again or thrown out in a trip, and how many prizes a chest has at least. */
	inline float StuntPower = 1.f, StuntShare = 1.f;
	/** Sets of cards that belong together, the driver's special on its own key, whether that fires by itself, and how fast it charges. */
	inline bool bSets = true, bSpecials = true, bSpecialAuto = false;
	inline float SpecialRate = 1.f;
	/** Weapons at their last level go on in gold: whether, how often such a card comes, and how much each is worth. */
	inline bool bGold = true;
	inline float GoldShare = .4f, GoldWorth = 1.f;
	/** How often a card comes from the set the car has the most of. */
	inline float SetShare = .35f;
	/** So many metres around the car the player's own effects stay calm, and how much of them is left right beside it. 0 m: as in a round. */
	/** How much of what sand and mud take from the car is left. A round has roads to drive on, and here the whole land is the road. */
	inline float SoftGround = .3f;
	/** The light on the ground under the car. */
	inline float CarLight = 1.f;
	/** The arrow over the car, which comes when a lot of people and weapons are around it. 0: none. */
	inline float CarMark = 1.f;
	/** How far the surfers turn their noise down when many are around the car. */
	inline float CrowdEase = 1.f;
	/** Who clears the beach gets company sooner: so many times as many come when nobody is left. It fades out until half of the crowd of this minute is there. */
	inline float Refill = 2.5f;
	/** A drift this long calls the tornado. In the thick of a crowd nobody holds one for the two seconds of the main game. */
	inline float DriftFor = .9f;
	inline float CalmNear = 6.f, CalmLeft = .4f;
	/** So many percent of the picture one thing of the player's may fill before it gets smaller. 0: as much as it likes. */
	inline float OneThing = 2.5f;
	/** The share of the shots a boss gets that could go at anybody. */
	inline float BossFirst = .5f;
	/** Metres at which a weapon that picks its target still finds a boss in front of the car, and whether the trip's own table of weapons counts. */
	inline float BossSight = 48.f;
	inline bool bWeaponTable = true;
	/** How much of the help a car's first weapon gets at low levels: the Start column of the same table. */
	inline float FirstHelp = 1.f;
	/** The shop: whether what was bought counts, what things cost, and how much a coin is worth. */
	inline bool bShop = true;
	inline float Prices = 1.f, MoneyRate = 1.f;
	/** Driving is the first weapon of a trip: how much harder the car rams than in an ordinary round, and how much of the dents it keeps. */
	inline float RamPower = 2.5f, RamDents = .35f;
	/** How much a hit with the car shakes the picture, what a streak of hits pays, whether stars ring higher in a row, and seconds nothing hurts after the cards. */
	inline float RamShows = 1.f, Streaks = 1.f, Breather = .8f;
	inline bool bStarScale = true;
	inline int32 Rolls = 2, Throws = 2, Prizes = 1;
	inline bool bPair = false, bPowers = true, bChases = true, bChallenges = true;
	// The land. Scenery is how much stands around, Belts how fast they run in m/s, Knock how much boost a tree gives.
	inline float Scenery = 1.f, Belts = 9.f, Knock = .03f, Hold = 4.f;
	/** How the land looks: each with its own map's light, clouds and water, how strong the sun is, how thick the haze, and how much is drawn on the ground besides its paint. */
	inline bool bOwnLight = true, bClouds = true, bWater = true, bClearView = true, bHorizon = true;
	/** What is in the way turns see-through instead of small, and how much of it is still seen. */
	inline bool bSeeThrough = true;
	inline float SeenThrough = .2f;
	inline float SunPower = 1.f, Haze = 1.f, GroundDetail = 1.f;
	/** How clearly the dirt roads show, 0 to 1. */
	inline float Roads = 1.f;
	/** How bright the little lamps along the paths of the amusement park are. */
	inline float Lamps = 1.f;
	/** Seconds between two yawns in The Big Nap. 0 keeps everybody awake. */
	inline float Yawn = 9.f;
	/** Every land shows its map's big moments: seconds between two of them, and how hard they hit the crowd and the car. 0 seconds is never. */
	inline float ShowEvery = 55.f, ShowCrowd = 1.f, ShowCar = 1.f;
	inline bool bSolid = true, bSights = true;
	/** What the things along the road do when the car comes: whether, how high trampolines throw it, and how hard they hit the crowd. */
	inline bool bToys = true;
	inline float ToyPower = 1.f, ToyCrowd = 1.f;
	/** Every land plays its own map's music and background. */
	inline bool bLandMusic = true;
}
