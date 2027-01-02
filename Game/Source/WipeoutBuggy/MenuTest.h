#pragma once

#include "CoreMinimal.h"
#include "FilmTape.h"
#include "GameFramework/Actor.h"
#include "InputCoreTypes.h"
#include "MenuTest.generated.h"

class ARoundController;
class ARoundGame;
class SMenuScreens;
class UProfile;

/**
 * Goes through the menus by itself with real key presses, takes a picture of every page and checks that it did what it should.
 * -MenuTest=tour     every page and question         -MenuTest=pad   the same way to a round, with a gamepad
 * -MenuTest=trip     a whole Road Trip: from the title through every land, cards, a boss and the end, and back. See TripWalk.h
 * -MenuTest=hurry    from the title to driving with Enter only, and how long that takes
 * -MenuTest=save     plays, buys and changes settings   -MenuTest=load   a second start that has to find all of it   -MenuTest=damaged   the same after the file was broken
 * -MenuTest=drivers  every challenge, one after the other, and the entrances afterwards
 * -MenuTest=real     a whole round from the menu, played by the test driver, and what the end of it says. Takes minutes
 * -MenuTest=arrows   the arrows at the edge of the screen for bosses and chests. -Arrows=behind+x picks scenes, see MenuArrows.cpp
 * -MenuTest=cameras  the other cameras while driving: keys, mouse, stick, and whether the crowd is in the picture
 * -MenuTest=tricks   the trick button: crowd surfing and the belly flop, with a crowd in the way
 * -MenuTest=kept     F3 in a round, back to that moment, and every chest on the map
 * -MenuTest=slopes   towers on steep ground, their bases, and people who walk around them
 * -MenuTest=stars    a win, what its stars open, five waves of endless, and how that ends
 * -MenuTest=first    pictures of everything somebody new sees, from the title to a won round, and every map and race. Start it with -benchmark -UseFixedTimeStep -FPS=20
 * -MenuTest=races    the race cards: locked, open, and the way to the car. -RaceTrip goes on from there into a race and back
 * -MenuTest=continue a saved round: leaving, going on, starting another one, losing it, and towers that are hard to bring back
 * -MenuTest=nonstop  waves that come by themselves, the sign that counts down, and Dustin
 * -MenuTest=book     all upgrades: every page of it, from the title and in a round
 * -MenuTest=f1       the F1 menu: the old list, every group and page with the mouse, whether every line fits into its room, and the search with real keys
 * -MenuTest=calm     few signs, all of them with Tab, and six weapons from level 1 to mini evolutions, with a boss in front
 * -MenuTest=newcars  the garage and the driver page of every car, as if all were owned
 * -MenuTest=f3twice  F3 twice within one picture: the game goes on and every problem zip is whole. With -ReportTo=<empty folder> for the zips
 * -MenuTest=presses  the result takes no press in its first 0.95 seconds, and the pause page leads to the controls and back with every device
 * -MenuTest=newcomer what tells somebody new how to play: menus, settings, both lists of keys on keyboard and gamepad, and the signs of the first ten waves of the map it's started on
 * -MenuTest=carrier   buggy starter, one carrier amid 250 surfers, its build view and its dropped prize.
 * -MenuTest=gate     the sign at the open gate that offers the race: only after a win and between waves, a locked race says why, and its key saves the round and leads to driver and car. On the map it is started on
 * -MenuTest=trophies the achievements page with all its tabs and the leaderboards, the sign on the title and in a round, a lost round, and news from the cloud. With an empty -ProfileDir=
 * -MenuTest=flashes the question about flashing lights on the first start: both answers, only once, and again when F1 asks for it
 * -MenuTest=finishtip the tip after a lost round to finish one weapon first: only when it's true, once, and again when F1 asks for it
 * -MenuTest=mergeonce merged towers in normal rounds: the offer, the key, the price, no second pair, Save and Continue, and rounds with and without luck
 * -MenuTest=clothes  the basic enemies in the clothes of the map it is started on and in the coast's, from close by and as a full wave, and what both draw
 * -MenuTest=icecube  on the ship: the Ice Cube from both sides, the car over it through the groove, and the bumps until it breaks
 * -MenuTest=shipcompany  on the ship: the band in the pool and a car that pushes it, the buffet queue that steps aside, the captain in his uniform and the ship's apology, the counter
 * -MenuTest=cartricks the tricks of the six older cars, each in a crowd: as it starts, in the middle and at the end, and whether the car drives on. -TrickCars=Motorcycle+Dragster picks them
 * -MenuTest=smallnew the two small surprises of a new map: as each comes, from close by, and with the car driving to it. -Small=Mice+Cow picks them, -SmallBoth adds the plain shapes, -SmallPlain shows only those, -SmallSaucer checks the corn map's own saucer
 * -MenuTest=savepoint a round from the menu with the player's own choices, won to its first saved point. With -ProfileDir on a copy of a real save and -Waves=Normal
 * -MenuTest=goeson   a saved round goes on from the title, and the log says its wave, XP, towers and weapons. With -ProfileDir on a copy of a save
 * -MenuTest=mergefilm films the Tsunami's Big One or the Pinball's Jackpot with a big crowd: -Merge=Tsunami, -MergeBoss=SurfVan, with -MenuVideo and -FFmpeg
 * -MenuTest=carlook  each car from behind, full and lighter, from the player's camera and from 15 and 30 m. -LookCars=Buggy+StretchLimo
 * -MenuTest=riders   films the surfers who ride to the car: -RidePath=x:y/x:y in metres, -RideWave=20, -RideSeconds=30, -RideCheck for moving encounters with a level-one squirt gun, -RideBuild for the build return test with defaults, -RideSet=SurfSpeed:8 for other numbers, with -MenuVideo and -FFmpeg
 * -MenuTest=tide     tower defense on its first island: build, upgrade, merge, pause and leave. tidefilm is a film of the mode: -MenuVideo, -FFmpeg, and -TideNotes for the sounds to mix in
 * -MenuTest=tidewin  a whole game of tower defense with the mouse and keys, won at three times the speed, its stars and the next island. -TideLevel=0 to 2
 * -MenuTest=tidepad  the same place with a gamepad: a tower, an upgrade, a wave and the way out. Start it on the Tide level
 * -MenuTest=tidemaker islands that players make: see MenuTideMaker.cpp
 * -MenuTest=tideisles every island of tower defense in the middle of a wave, one picture each. -TideFrom=3 -TideTo=6 takes only some
 * -MenuTest=tidetrip from the title into the level of tower defense, a tower with the mouse on the real island, and back to the title's level
 * -MenuTest=tidelose the same lost with one tower, and a fresh start after it
 * -MenuTest=film -MenuVideo=file.mp4 -FFmpeg=...   films the way from the title to the first wave, and from a win back to the garage
 * -ProfileDir=folder is where it saves. Without it nothing is saved.   -MenuTag=name for the pictures
 */
UCLASS()
class AMenuTest : public AActor
{
	GENERATED_BODY()

public:
	AMenuTest();
	void Begin(const FString& InName);
	virtual void Tick(float Dt) override;

private:
	struct FStop { FString Name; float Seconds; TFunction<void()> Do; TFunction<bool()> Check; bool bShot = true; /** Goes on as soon as the check says yes, but gives up after the seconds. */ bool bUntil = false; /** Goes on as soon as this says yes, whatever the check says then. */ TFunction<bool()> When; };
	/** One after the other, with a painted frame in between, the way fingers do it. */
	void Press(const FKey& K);
	void Point(FName Spot);
	void Then(TFunction<void()> Do) { Typing.Add(MoveTemp(Do)); }
	void Fill();
	/** The second half. As one function it got too big for the compiler on Windows (C4883). */
	void FillRest();
	/** In MenuBook.cpp. */
	void FillBook();
	/** The island map, quick purchases and goal confirmation. */
	void FillIsland();
	/** In MenuTide.cpp. */
	void FillTide();
	void FillTideGame(bool bWin);
	void FillTideFilm();
	bool FillTideMoments();
	bool FillTideLegends();
	/** In MenuTideShow.cpp. */
	void FillTideShow();
	/** In MenuTidePace.cpp. */
	void FillTidePace();
	void FillTideTrip();
	/** In MenuTideMaker.cpp. */
	void FillTideMaker();
	/** In MenuTideModes.cpp: the bargains after the last wave, the puzzles and the journey. */
	bool FillTideModes();
	/** In MenuTideWeek.cpp. */
	void FillTideWeek();
	void FillTideMenus(); void WaitForPictures(int32 Count = MAX_int32);
	void InTheLevel();
	FVector2f Aimed(float X, float Y) const;
	void FillScreenWalk();
	void FillButtons();
	void FillControlCheck();
	void FillSquares();
	void FillSale();
	/** In MenuTricks.cpp. */
	void FillTricks();
	/** In MenuFriends.cpp. */
	void FillFriends();
	/** In MenuPresses.cpp. */
	void FillPresses();
	/** In MenuNewcomer.cpp. */
	void FillNewcomer();
	void FillDeparture();
	/** In MenuGate.cpp. */
	void FillGate();
	/** In MenuAuto.cpp. */
	void FillAuto();
	void FillPicture();
	void FillPhoneDrive();
	void FillPhoneTexts();
	void FillPhoneEdges();
	/** In MenuViews.cpp. */
	void FillViews();
	/** In MenuThrows.cpp. */
	void FillThrows();
	/** In MenuWaves.cpp. */
	void FillWaveSigns();
	void FillBoost();
	void FillFire();
	/** In MenuTrail.cpp. */
	void FillTrail();
	void FillCrowded();
	void FillBossWay();
	/** In MenuCameras.cpp. */
	void FillCameras();
	/** In MenuArrows.cpp. */
	void FillArrows();
	/** In MenuTowerWindow.cpp. */
	void FillTowerWindow();
	/** In MenuTrophyTest.cpp. */
	void FillTrophies();
	/** In MenuPassportTest.cpp. */
	void FillPassport();
	/** In MenuFlashes.cpp. */
	void FillFlashes();
	/** In MenuFinishTip.cpp. */
	void FillFinishTip();
	/** In MenuMergeOnce.cpp. */
	void FillMergeOnce();
	/** In MenuClothes.cpp. */
	void FillClothes();
	/** In ShipTrick.cpp. */
	void FillIceCube();
	void FillShipCompany();
	/** In MenuTune.cpp. */
	void FillTune();
	/** In TripWalk.cpp. */
	void FillTrip();
	/** In MenuMapPage.cpp. */
	void FillMapPage();
	void FillRunaway();
	void Drive();
	UProfile& Me() const;

	TArray<FStop> Stops;
	FString Name, Tag = TEXT("menu"), FirstFailure;
	TArray<TFunction<void()>> Typing;
	/** Called in every picture while a test wants it, for steering. */
	TFunction<void()> Always;
	int32 Rest = 0;
	FFilmTape Tape;
	double Film = 0, Picking = 0;
	int32 KillsWas = 0;
	FString Differs;
	float ChestTime = 0, Left2 = 0;
	bool bDrive = false;
	int32 NowAt = -1, Failed = 0;
	double Since = 0, Began = 0;
	bool bShotTaken = false;
	/** A camera of the test's own, for looking at the car from farther away. */
	UPROPERTY() TObjectPtr<class ACameraActor> Eye;
	TWeakObjectPtr<ARoundController> Player;
	SMenuScreens* Menu = nullptr;
	ARoundGame* Round = nullptr;
};
