#pragma once

#include "MenuScreens.h"
#include "TideDefense.h"
#include "TideJourney.h"
#include "TidePuzzles.h"
#include "TideSound.h"
#include "SafeFile.h"
#include "TideTogether.h"

struct FTideBoard;
class FTideFriends;
class IRaceLink;

/** A thick line with round ends and bends. Unreal and the browser each draw it their own way. */
void Ribbon(const Sign::FPainter& P, const TArray<FVector2f>& Path, float Thick, const FLinearColor& Color);

/** What shows the island in the world. Without one the board is painted flat, as in the browser. */
struct FTideEye
{
	virtual ~FTideEye() = default;
	/** Where a place on the island is on the screen, in the menus' units. Up is in cm. */
	virtual FVector2f Spot(Tide::Point At, float Up = 0) const = 0;
	/** What lies under a point of the screen. */
	virtual Tide::Point Under(FVector2f At) const = 0;
	/** Everything written over the island: lives, prizes, levels. */
	virtual void Over(const FTideBoard& Board, const Sign::FPainter& P) const = 0;
};

/** Lives only while the player is in Tower Defense. The rules and the buttons. ATideWorld shows the island. */
struct FTideBoard
{
	Tide::Match Game;
	FSafeFile Scores{ TEXT("Tide"), FSafeFile::IsTest() };
	int Best[Tide::Places][Tide::Levels] = {};
	/** The last wave anybody saw there. */
	int Farthest[Tide::Places][Tide::Levels] = {};
	TArray<FVector2f> Plants;
	int Island = 0, Level = 0, Tool = -1, Selected = -1, Page = 0, Speed = 1;
	Tide::Point Cursor{ 530, 367 };
	/** Where the tower in the hand would stand: a special square takes it from close by. */
	Tide::Point Aimed() const { return Tool >= 0 ? Game.Snap(Cursor) : Cursor; }
	/** What a special square of this kind gives, and whether it helps this tower. */
	static FString Gives(int Kind);
	static bool Helps(int Kind, int Type);
	static FLinearColor Tint(int Kind);
	void Squares(const Sign::FPainter& P) const;
	bool bSetup = true, bPaused = false, bMerge = false, bAuto = false, bStick = false, bSaved = true, bOpened = false;
	float Delay = 0, Toast = 0;
	/** Seconds since the game ended. Whoever is still tapping away must not hit a button on the result. */
	float Ended = 0;
	void Cheer(SMenuScreens& M, float From, float To);
	FVector2f Stick = FVector2f::ZeroVector;
	FString Message;
	static inline bool bAll = false;
	static inline Tide::Rules Settings;
	static inline int Jump = 1;
	/** Somebody plays with a finger, so no keys are named. */
	static inline bool bTouch = false;
	/** How loud the towers are. */
	static inline float Loud = 1;
	/** The one that is open, for F1. */
	static inline FTideBoard* Live = nullptr;
	/** Set while the real island is there. */
	static inline FTideEye* Eye = nullptr;
	/** The browser paints shots and things on the road through that camera as well. In Unreal they are real. */
	static inline bool bThrough = false;
	/** The way to the island's own level and back. False while there is none, and then the page opens where it is. */
	static inline bool (*Away)(UWorld*) = nullptr;
	static inline bool (*Home)(UWorld*) = nullptr;
	/** Counts the games, so that the world knows when a new one began. */
	static inline uint32 Games = 0;
	FTideBoard();
	~FTideBoard();
	/** The menus' size, and how much they shrink on a narrow screen. */
	static float Wide(const SMenuScreens& M) { return M.W; }
	static float Tall(const SMenuScreens& M) { return M.H; }
	static float Shrunk(const SMenuScreens& M) { return M.Fit; }
	static bool Start(UWorld* World);
	static void Tuning(class FTunePage& P, class UTunePanel& Panel);
	/** Carry: the souvenirs of a game that is continued. */
	void Begin(int Which, int Difficulty, int Rule = 0, unsigned Luck = 0, int Carry = -1);
	void Update(SMenuScreens& M, float Dt);
	void Paint(SMenuScreens& M, Sign::FPainter& P);
	void Board(const Sign::FPainter& P) const;
	/** Low: what belongs under the towers, so that they stay to be seen. High: words and whoever flies off. */
	void Flying(const Sign::FPainter& P, bool bLow = true, bool bHigh = true) const;
	void Panel(SMenuScreens& M, Sign::FPainter& P, float X);
	void Choose(SMenuScreens& M, Sign::FPainter& P, float X);
	// TideIslesPage.cpp: the page with all islands.
	void ShowIslands(SMenuScreens& M, Sign::FPainter& P);
	void Scenery(SMenuScreens& M, Sign::FPainter& P, int Which, bool bBlurred, float Dim) const;
	static FString Photo(int Which);
	static FName CardId(int Which) { return Which == Tide::Throne ? FName("King") : FName(*FString::Printf(TEXT("Island%d"),Which)); }
	bool FirstTime() const;
	// TidePages.cpp: what is behind the signs, and how a game ends.
	void Frame(SMenuScreens& M, Sign::FPainter& P, const FString& Title, int Which);
	void ShellPurse(const Sign::FPainter& P, float Right) const;
	void ShowEnd(SMenuScreens& M, Sign::FPainter& P, float X);
	void PointAt(SMenuScreens& M);
	void Pick(int Type);
	void Place(SMenuScreens& M);
	void Buy(SMenuScreens& M, int Path);
	void Merge();
	static inline int MostTags = 10;
	/** What the first picture of a game needs. It is loaded before the game begins, or the first lesson would have holes. */
	void Fetch() const;
	/** The towers it can merge with, the closest of each kind. */
	TArray<int> Partners() const;
	void FuseWith(int Partner);
	/** Makes the chosen tower a legend, for two others of its kind. */
	void Ascend(SMenuScreens& M);
	/** The mouse is on that button, so the two that would go are marked. */
	bool bGives = false;
	/** When a legend was heard last. */
	TMap<unsigned, FVector2f> Acts;
	static FString NameOf(const Tide::Structure& T);
	static FString DoesOf(const Tide::Structure& T);
	void Legend(const Sign::FPainter& P, FVector2f At, FVector2f Size) const;
	void Sell();
	void Launch(SMenuScreens& M);
	void Back(SMenuScreens& M);
	bool Press(SMenuScreens& M, FKey Key);
	/** In TideMakerShow.cpp: keys for the page where players make islands, before the menus turn them into steps. */
	bool Makes(SMenuScreens& M, FKey Key, bool bRepeat);
	bool Makes(SMenuScreens& M, FVector2f Way);
	TSharedPtr<struct FTideMaker> Maker;
	void MakerPage(SMenuScreens& M, Sign::FPainter& P, float X);
	void OpenMaker(SMenuScreens& M);
	/** This game is on an island a player has drawn. It earns nothing. */
	bool Drawn() const { return Island == Tide::Homemade; }
	void Step(FVector2f D);
	void Shift(FVector2f By);
	void Tell(const FString& Words) { Message = Words; Toast = 2.2f; }
	/** Says why not, and it sounds like that. */
	void Refuse(const FString& Words) { Tell(Words); FTideSound::Did = FTideSound::EDid::Refused; }
	void Backwash();
	/** A crowd is getting through: how many lives there were when the wave began, and the wave that was called out. While it lasts, whatever could still help flashes. */
	int LifeWas = 0, Breached = 0;
	static inline float BreachAt = .2f;
	/** Only for a test: as few doors on the islands page as a new player sees. */
	static inline bool bFew = false;
	void Breaking();
	bool Flashing(float Seconds) const { return Breached == Game.Wave && Breached > 0 && Game.State == Tide::Phase::Running && FMath::Fmod(Seconds,.5f) < .28f; }
	/** The riders this player has met, one bit each, and whose card is up. */
	uint32 Met = 0;
	int Card = -1;
	float CardLeft = 0;
	void Introduce(float Dt);
	void Seen();
	/** A game that waits to be continued, as text, written whenever something was bought between waves. */
	FSafeFile Shelved{ TEXT("TideGame"), FSafeFile::IsTest() };
	FString Kept;
	bool bKeptMine = false; // what is kept is the game that is on, and not one from before
	bool bTolled = false; // somebody was beaten since the last save
	/** The game that waited when somebody picked another island on the page with all of them. */
	FString PickedOver = TEXT("-");
	void Keep();
	/** Everything a game that waits needs besides its first line, each with a name. Add yours to KeepMore and ResumeMore. */
	void KeepMore();
	void ResumeMore();
	void Also(const TCHAR* Key, const FString& Value);
	FString Also(const TCHAR* Key) const;
	/** The wave that was lost, as it was before it began, and whether this game has been helped that way. Then it earns one star at most. */
	FString Lost;
	bool bHelped = false;
	/** The F1 menu ended this game to show how that looks, so nothing of it is kept. */
	bool bPretend = false;
	void TryAgain(SMenuScreens& M);
	/** What this game has earned. The best one ever is in Best. */
	int StarsNow() const { return Game.State != Tide::Phase::Won ? 0 : bHelped ? 1 : Game.Life >= Game.Full ? 3 : Game.Life*2 >= Game.Full ? 2 : 1; }
	void Forget();
	void NoteTolls();
	void Discover(unsigned& Of, int Which);
	bool Resume();
	/** What the button says: the island, the wave. Empty without one. */
	FString Waiting() const;
	/** What the game of the day is, as long as it isn't won and somebody has played here before. */
	FString DayWaits() const;
	/** Sets off a tower's ability. Below zero: the next one that is ready. */
	void Unleash(SMenuScreens& M, int Index = -1, int Slot = 0);
	/** Heroes are tools too, after the towers. Another one opens with every island that was won. */
	static constexpr int Tools = Tide::Kinds + Tide::Heroes;
	bool Known(int Hero) const { return bAll || Hero < 3 + Wins(); }
	int Price(int What) const { return What < Tide::Kinds ? Game.Cost(What) : 0; }
	/** Nothing built yet: only the driver is here. */
	bool Bare() const { for (const auto& T : Game.Towers) if (T.Star < 0) return false; return true; }
	/** Sends the driver to this place, or as close to it as there is land. */
	void Send(SMenuScreens& M, Tide::Point To);
	/** The crate here, if there is one. */
	const Tide::Parcel* Crate(Tide::Point P) const;
	/** Has opened a crate before in this game, and needs no more help with them. */
	bool bUnpacked = false;
	/** The three prizes after every fifth wave, and how long they have been on the table. */
	void Prizes(SMenuScreens& M, Sign::FPainter& P);
	/** One card of two to four to choose from. Tag is a small red label at the bottom, such as a price. */
	struct FOffer { FString Art, Name, Line, Tag; bool bCan = true; };
	/** Dims the island and deals the cards. Each is a button called Prize0, Prize1 and so on. */
	void Hand(SMenuScreens& M, Sign::FPainter& P, const FString& Head, const FString& Under, const TArray<FOffer>& Offers, float Age, TFunction<void(int)> Take);
	void TakePrize(SMenuScreens& M, int Which);
	float Dealt = 0;
	/** What lies on the table now. The driver's talents wait until the wave is over and the prize is taken. */
	enum class EAsk : uint8 { Nothing, Prize, Talent, Bargain };
	EAsk Asks() const { return bSetup || Game.Finished() ? EAsk::Nothing : Game.Bargaining() ? EAsk::Bargain : Game.Choosing() ? EAsk::Prize : Game.State == Tide::Phase::Ready && Game.TalentWaiting(Seat()) >= 0 ? EAsk::Talent : EAsk::Nothing; }
	EAsk Asked = EAsk::Nothing;
	void Talents(SMenuScreens& M, Sign::FPainter& P);
	// TidePuzzleShow.cpp: sixty small ones. Everything is built before it starts, and then nobody may get through.
	/** The one on the board, or -1, and the one the page shows. */
	int Riddle = -1, Puzzling = 0;
	/** Stars for each, and the crew that was sent last. */
	TArray<uint8> Solved;
	Tide::Answer Tried;
	int Spare = 0, Fails = 0;
	bool bHint = false;
	int PuzzlesWon() const;
	bool PuzzleOpen(int Which) const;
	void StartPuzzle(SMenuScreens& M, int Which);
	/** The player is done building: the same crew once more on a fresh board, and off it goes. False when nothing stands there. */
	bool SendPuzzle(SMenuScreens& M);
	/** Back to building, with the crew that was there. */
	void PlanPuzzle();
	/** Called while one runs. True when it is over. */
	bool FollowPuzzle(SMenuScreens& M, float Dt);
	void ShowPuzzles(SMenuScreens& M, Sign::FPainter& P, float X);
	void PuzzleHud(SMenuScreens& M, Sign::FPainter& P, float X);
	void PuzzleEnd(SMenuScreens& M, Sign::FPainter& P, float X);
	/** The places to build on, as rings. */
	void ShowPads(const Sign::FPainter& P) const;
	FString PlacesLeft() const;
	// TideJourneyShow.cpp: seven islands in a row on a map with forks. The rules are in TideJourney.h.
	Tide::Journey Tour;
	/** A journey is under way, the game on the board is one of its islands, the next game begins as one, and F1 helped with it. */
	bool bOnTour = false, bTouring = false, bNextStop = false, bTourHelped = false;
	/** Steps that were won, and the one the next journey is set to. */
	int ToursWon = 0, TourStep = 0;
	/** An island that waits has a file of its own. Aside is the usual game that waits meanwhile. */
	FSafeFile Camp{ TEXT("TideJourney"), FSafeFile::IsTest() };
	FString Camped, Aside;
	/** F1 held the island, and the rest goes as usual. */
	bool bFinishNow = false;
	FString TourLine() const;
	void NoteTour(class FJsonObject& Data) const;
	void RecallTour(const class FJsonObject& Data);
	void SetOut(SMenuScreens& M);
	void GoTo(SMenuScreens& M, int Lane_);
	void Land(SMenuScreens& M);
	void StepOff();
	void ResumeTour(int Lives);
	void EndStop(SMenuScreens& M);
	void TourEnd(SMenuScreens& M, Sign::FPainter& P, float X);
	void ShowJourney(SMenuScreens& M, Sign::FPainter& P, float X);
	void TourStart(SMenuScreens& M, Sign::FPainter& P);
	void TourVisit(SMenuScreens& M, Sign::FPainter& P, FVector2f At, FVector2f Size);
	void TourResult(SMenuScreens& M, Sign::FPainter& P);
	void TourCard(SMenuScreens& M, Sign::FPainter& P, FName Id, FVector2f At, FVector2f Size, const FString& Art, const FString& Name, const FString& Line, const FString& Tag, bool bCan, bool bDone, TFunction<void()> Take) const;
	FString TourAdvice() const;
	// TideCurseShow.cpp: after the last wave every fifth one brings three prizes, each with a curse, and points for what was held.
	void Bargains(SMenuScreens& M, Sign::FPainter& P);
	void TakeBargain(SMenuScreens& M, int Which);
	void CurseHud(SMenuScreens& M, Sign::FPainter& P, float X);
	/** On the last page, where the advice would be. False in a game that had an end. */
	void EndScore(const Sign::FPainter& P, FVector2f At, float Wide) const;
	void KeepCurses();
	void ResumeCurses();
	/** The best score after the last wave on each island, on any level. */
	int HighScore[Tide::Places] = {};
	bool bNewScore = false;
	/** A boss walks in: their own sound, their name on a big sign, and the camera leans towards them. Then the same for the moment they fall. */
	void Bosses(SMenuScreens& M, float Dt);
	void Billboard(const Sign::FPainter& P, float Mid, float Floor) const;
	/** How far the camera should lean towards a boss right now, and where. */
	float Stare(Tide::Point& To) const;
	/** Slower than usual for a moment, unless the player drives. */
	double Slowed() const;
	int Guest = -1, Fallen = -1;
	unsigned Newcomer = 0, Greeted = 0;
	static constexpr float Enters = 3.6f;
	float Entering = 0, Falling = 0;
	bool bStares = false;
	Tide::Point Spotlit;
	static inline float Leans = 1.f;
	static inline bool bSlows = true;
	/** Who was at the wheel last. */
	int Driver = 0;
	/** How many the car has hit in one go, and how long ago the last one was. */
	int Bowled = 0;
	float BowledFor = 0, Spoke = 0;
	/** Whoever has just taken the wheel says so. */
	int Greets = -1;
	/** At the wheel instead of above the island. The same key as in a round goes from one to the other. In TideWheel.cpp, and the browser has a file of its own. */
	bool bWheel = false, bDrove = false;
	TSet<FKey> Pressed;
	FVector2f WheelAt = FVector2f::ZeroVector;
	void AtWheel(SMenuScreens& M, bool bOn);
	void Drive(SMenuScreens& M, float Dt);
	/** Whether this key means something at the wheel, so that the board doesn't hear it. */
	bool WheelKey(SMenuScreens& M, FKey Key);
	void Hold(FKey Key, bool bDown) { if (bDown) Pressed.Add(Key); else Pressed.Remove(Key); }
	void WheelHud(SMenuScreens& M, Sign::FPainter& P);
	// TideRaceShow.cpp: the races between the waves.
	/** What the player holds down at the wheel. The real car of a race listens to it, see TideRaceWorld.h. */
	struct FHeld { float Gas = 0, Turn = 0; bool bBoost = false, bDrift = false; } Held;
	/** How the real car of this driver drives. Nothing where there is no such car, as in the browser, and then the board's own car races. */
	static inline Tide::Wheels (*RealCar)(int Star) = nullptr;
	/** F1 and tests: a robot is at the wheel in races. */
	static inline bool bRobot = false;
	Tide::Pilot Robot;
	/** The player wants back to the last gate. */
	bool bPutBack = false;
	/** The three courses lie on the table, since so many seconds, and the one that is pointed at. */
	bool bCourses = false;
	/** The camera of a race is still down at the car, or on its way. The prize stays on the screen until it is back. */
	static inline bool bAtCar = false;
	float CoursesFor = 0;
	int Looking = 0;
	/** The course whose gates stand on the island before anybody has started. */
	const Tide::Course* Shown() const;
	bool StartRace(int Which);
	void RaceStep(SMenuScreens& M, float Dt);
	void RaceDoor(SMenuScreens& M, Sign::FPainter& P);
	void RaceCards(SMenuScreens& M, Sign::FPainter& P);
	void RaceHud(SMenuScreens& M, Sign::FPainter& P);
	/** Best times on each course, in hundredths of a second, and the best medals. */
	int Fastest[Tide::Places][Tide::CoursesEach] = {}, Shiny[Tide::Places][Tide::CoursesEach] = {};
	/** What the last frame of a race looked like, to hear what has changed. */
	int RaceHeard = -1, Gone = 0;
	float RaceOver = 0;
	bool bRecord = false;
	/** The way in and out, as a button. */
	void WheelButton(SMenuScreens& M, Sign::FPainter& P, FVector2f At, FVector2f Size);
	// TideWithFriend.cpp: two people, two computers, one island. The browser has none of it.
	/** There while this is a game for two, also while nobody has come yet. Nothing in it counts: no stars, shells, jobs or days. */
	TSharedPtr<FTideFriends> Friends;
	/** Everything a player does to the game goes through here, so that the other one's game hears of it. */
	int Do(const Tide::Order& O) { return Friends ? DoTogether(O) : Tide::Obey(Game,O,0); }
	int Do(Tide::Order::Kind What, int A = 0, int B = 0, Tide::Point At = {}, Tide::Point To = {}) { return Do(Tide::Order{ What, A, B, At, To, {} }); }
	int DoTogether(const Tide::Order& O);
	/** Which driver is this player's, and where they stand among the towers, or -1. */
	int Seat() const;
	int Own() const { return Game.Hired(Seat()); }
	bool IsTheirs(const Tide::Structure& T) const { return T.Star >= 0 && T.Seat != Seat(); }
	bool MayUndo() const;
	/** Every picture of a game for two: hears the other one and answers. */
	void Meanwhile(SMenuScreens& M, float Dt);
	void AdvanceTogether(double Seconds);
	/** The wave has begun, whoever sent it. */
	void Sent(SMenuScreens& M);
	void Faster();
	void OpenForFriend(SMenuScreens& M, int Which);
	void JoinFriend(SMenuScreens& M, const FString& To);
	void LeaveFriend();
	void TypeCode(SMenuScreens& M, TCHAR C);
	bool FriendKey(SMenuScreens& M, const FKey& Key);
	void ShowFriend(SMenuScreens& M, Sign::FPainter& P);
	void FriendHud(SMenuScreens& M, Sign::FPainter& P) const;
	/** The end of a game for two. True if it has painted the buttons itself. */
	bool FriendEnd(SMenuScreens& M, Sign::FPainter& P, FVector2f Big, FVector2f Small, float Wide);
	TSharedPtr<IRaceLink> FriendLine;
	FString FriendCode, FriendWrong;
	Tide::Phase FriendPhase = Tide::Phase::Ready;
	/** The settings both games play with. */
	std::vector<float> Agreed;
	static FString Called(int What) { return UTF8_TO_TCHAR((What < Tide::Kinds ? Tide::Kits[What].Name : Tide::Cast[What - Tide::Kinds].Name)); }
	// TideCard.cpp: what a tower does and what an upgrade changes.
	/** Towers along the bottom, in the real level. The browser keeps them on the right, because its pictures were taken for that. */
	bool Below() const { return Eye && !bThrough; }
	void Tray(SMenuScreens& M, Sign::FPainter& P);
	void Explain(const Sign::FPainter& P, int Type, FVector2f Foot, bool bLeft) const;
	void Traffic(const Sign::FPainter& P) const;
	void Tags(const Sign::FPainter& P) const;
	static FLinearColor Shade(int Merge);
	void Compare(SMenuScreens& M, Sign::FPainter& P, float Low, float Right);
	void MergeSheet(SMenuScreens& M, Sign::FPainter& P, float Low, float Right);
	void Wave(SMenuScreens& M, Sign::FPainter& P, FVector2f At, FVector2f Size);
	/** Where the tray begins, whether its card covers what is said there, and which tower the card beside it belongs to. */
	float Rim = 842;
	/** Turns of the mouse wheel the camera hasn't followed yet. */
	int Wheel = 0;
	bool bCovered = false, bCardLeft = false;
	FVector2f CardEnd = FVector2f::ZeroVector; // the lower right corner of the chosen tower's card
	unsigned CardOf = 0;
	int Peek = -1;
	/** How many kinds of towers this player has met. A new one after every wave, in every usual game, until all are there. */
	int Crew = Tide::Kinds, Fresh = -1;
	float FreshFor = 0;
	bool Open(int Type) const;
	void Meet();
	/** The game before each of the last purchases. Until the wave begins they can be taken back. */
	TArray<Tide::Match> Undone;
	void Remember(const Tide::Match& Was);
	void Undo(SMenuScreens& M);
	/** What each tower did in the wave that just ended, over its head for a moment. */
	TMap<unsigned, int> Began;
	float Tally = 0;
	void Aim();
	/** On a gamepad: what the chosen tower saves up for goes one step further on the side it leads with, and after the sixth it stops. */
	void SaveUp(SMenuScreens& M);
	/** How loud each part of the music should be: the calm tune, then groove, drive, tune, wild and boss. All of them run side by side. */
	static constexpr int Parts = 6;
	void Score(float (&Want)[Parts]) const;
	/** Which song this wave, or the next one while nobody fights, should have. */
	int32 Song() const;
	float Heat = 0, Mixed[Parts] = {};
	void Mix(float Dt);
	/** Lets the parts sound. In MenuTide.cpp, and in the browser's own file. */
	void Band();
	static inline float Tunes = 1, Surf = 1;
	/** Where the mouse took a tower or hero from the tray, to drag it onto the island. */
	FVector2f Grabbed = FVector2f(-1,-1);
	void LetGo(SMenuScreens& M);
	void Things(const Sign::FPainter& P) const;
	void Riders(const Sign::FPainter& P) const;
	// TideShelf.cpp: souvenirs, the game of the day, and what the board says about the next wave.
	enum class EView : uint8 { Islands, Souvenirs, Today, Workshop, Book, Puzzles, Journey, Maker, Friend };
	EView View = EView::Islands;
	/** The souvenirs that came along, one bit each, and the one the last win earned. */
	unsigned Gifts = 0;
	// TideClub.cpp: jobs, shells and the workshop.
	uint32 JobsDone[Tide::Places] = {};
	uint32 NewJobs = 0;
	unsigned long long Shop = 0;
	int Gifted = 0, Bench = 0;
	bool bJobs = false;
	/** The beach bag: how many of each helper there are, whether it is open, and what the last game put in. */
	int Bag[Tide::Helpers] = {};
	bool bBag = false;
	TArray<int> Brought;
	int InBag() const { int N = 0; for (const int B : Bag) N += B; return N; }
	/** What a finished game puts into it. First is a win that nobody had before. */
	void FillBag(bool bFirst);
	void BagHud(SMenuScreens& M, Sign::FPainter& P);
	void UseHelper(SMenuScreens& M, int Which);
	void OpenBag(SMenuScreens& M, bool bOpen);
	/** Free play: all the XP, a tank that holds, any wave and any surfer. Nothing of it counts. */
	bool bPlayful = false;
	int Guinea = 0;
	void StartFree();
	void FreeHud(SMenuScreens& M, Sign::FPainter& P);
	FString JobWords;
	float JobFor = 0;
	static inline int Benchful = 0;
	/** What there was when this game began, for the last page. */
	int ShellsBefore = 0;
	int ShellsEarned() const;
	int ShellsLeft() const;
	unsigned long long Improved() const;
	void CheckJobs(SMenuScreens& M);
	void ShowJobs(SMenuScreens& M, const Sign::FPainter& P, FVector2f At, bool bLive) const;
	void JobHud(SMenuScreens& M, Sign::FPainter& P);
	void ShowShop(SMenuScreens& M, Sign::FPainter& P, float X);
	static void ClubTuning(class FTunePage& P);
	/** Storm is for islands that were won on Hard. */
	bool Dares(int Which, int Hardness) const { return Hardness < 3 || bAll || Best[Which][2] > 0; }
	// TideSchool.cpp: the first game teaches by playing.
	int Learned = 0, Lesson = -1, Pupil = -1, GoodFor = -1;
	float Breath = 0, Lasts[16] = {};
	Tide::Point Good;
	void Learn(float Dt);
	bool Hushed() const;
	bool Teach(SMenuScreens& M, Sign::FPainter& P, FVector2f At);
	static void SchoolTuning(class FTunePage& P);
	/** The tower the mouse is over: it says its name and what it does. */
	int Over3D = -1;
	float SheetWide = 1920;
	int Towering(FVector2f Mouse) const;
	/** The small label with the steps under each tower, where it was drawn last. It can be seen when the tower behind it cannot, so a click on it counts for that tower. */
	mutable TMap<int,FBox2f> Labels;
	int Labelled(FVector2f Mouse) const { for (const auto& L : Labels) if (L.Value.IsInsideOrOn(Mouse)) return Game.Valid(L.Key) ? L.Key : -1; return -1; }
	// TideBook.cpp: who came and how often they were beaten, and which towers were merged.
	int Toll[Tide::Riders] = {}, Chapter = 0, Entry = 0;
	uint32 Glued = 0, Crowned = 0;
	/** Gnorman was found on his island, and may be placed once in every game. */
	bool bGnorman = false;
	/** This game is played with nothing from the workshop and no souvenirs, see Barefoot.h. */
	bool bBare = false;
	void Meet(SMenuScreens& M);
	/** Lets him hide, if this is his island and nobody found him yet. */
	void Hide();
	void ShowBook(SMenuScreens& M, Sign::FPainter& P, float X);
	void Note(const Tide::Effect& E);
	FString Tolls() const;
	void Recall(const FString& Line);
	int Newest = -1;
	/** 0 takes what was earned, 1 all of them, 2 none. For F1. */
	static inline int Pockets = 0;
	/** F1: how many days from now the game of the day is. */
	static inline int Ahead = 0;
	/** From the title's page for today: the next one opens with its game of the day. */
	static inline bool bOpensDay = false;
	/** Or with the boss of the week. */
	static inline bool bOpensBoss = false;
	/** The day this game belongs to, or -1 for any other game. */
	int Day = -1;
	/** The island and level that were picked before the game of the day, or -1. */
	int Usual = -1, UsualLevel = 0;
	int LastDay = -1, Streak = 0, Longest = 0, DaysWon = 0;
	/** Counts down while the life ring is on the screen. */
	float Ringed = 0;
	int AllStars() const;
	unsigned Taken() const;
	static int Today();
	bool Beaten(int Which) const { return LastDay >= Which; }
	void StartDay(SMenuScreens& M);
	void WinDay();
	void ShowShelf(SMenuScreens& M, Sign::FPainter& P, float X);
	// TideWeekShow.cpp: the boss of the week, the time trials, and the page they share with the game of the day.
	/** The event this game belongs to, and the one the next game begins with. */
	Tide::Contest Event, Ticket;
	/** The same game for everybody, so nothing comes along that somebody else may not have. */
	bool Shared() const { return Friends || Day >= 0 || Event.On() || Riddle >= 0 || bTouring || Drawn(); }
	/** The best anybody did in one event. Mark is how far they got with a giant, Time in seconds and 0 without one. */
	struct FShowRecord { int Number = 0, Medal = 0; float Mark = 0, Time = 0; TArray<float> Splits; };
	/** Giants, giants in extra large and time trials, the newest last. */
	enum EShown { Regular, Large, Trials, ShowKinds };
	TArray<FShowRecord> Records[ShowKinds];
	const FShowRecord* RecordOf(EShown Kind, int Number) const;
	/** The most tiers anybody beat of each boss, and in extra large. */
	int Felled[2][Tide::Giants] = {};
	int EventShells = 0;
	/** What the last event brought, for its last page. */
	FString EventNews;
	/** Begun from F1 with something changed, so that it doesn't count. */
	bool bOnlyTry = false;
	/** What F1 asked for, for the next picture: 1 the giant, 2 in extra large, 3 the trial. */
	int Wanted = 0;
	/** Since when the ring that burst last and the last drink were seen. */
	float SawBurst = 1.e6f, SawDrink = 1.e6f;
	int SawBeaten = 99;
	static inline int WeeksOn = 0, TrialsOn = 0, TierFrom = 1;
	/** Events open with the first island that was won. */
	/** For the title's page for today: whether this week's giant is beaten, and how far somebody got. */
	bool GiantDone() const;
	FString GiantLine() const;
	bool Festive() const { return bAll || Wins() > 0; }
	static int ThisWeek() { return Tide::WeekOf(Today()) + WeeksOn; }
	static int ThisTrial() { return Tide::TrialOf(Today()) + TrialsOn; }
	void StartShow(SMenuScreens& M, Tide::Contest C);
	void SaveShow();
	FString KeepShow() const;
	static Tide::Contest TicketOf(const FString& Line);
	void ResumeShow(const FString& Line);
	void NoteShows(class FJsonObject& Data) const;
	void RecallShows(const class FJsonObject& Data);
	/** At the end of a wave in a time trial: how far ahead of the best time, or behind it. */
	FString Split() const;
	void WatchShow(SMenuScreens& M);
	FString EventLine() const;
	/** Whose postcard is picked: today's game, the boss or the trial. */
	int EventCard = 0;
	void ShowEvents(SMenuScreens& M, Sign::FPainter& P, float X);
	void ShowHud(SMenuScreens& M, Sign::FPainter& P, float X);
	bool ShoutShow(const Sign::FPainter& P, float Mid, float Floor, float Size) const;
	FString EndOfShow() const;
	void EndShow(const Sign::FPainter& P, FVector2f Mid, float Age) const;
	static void ShowTuning(class FTunePage& P);
	void Warn(SMenuScreens& M, Sign::FPainter& P, float X);
	void ShowRing(const Sign::FPainter& P, float X) const;
	FString WonLine() const;
	static void ShelfTuning(class FTunePage& P);
	/** A small map of an island, 318 by 226 at size 1, with rings where one may build. In TidePaint.cpp. */
	static void Little(const Sign::FPainter& P, int Which, FVector2f At, float Size = 1, const std::vector<Tide::Point>& Pads = {});
	/** The special rule picked for the next game, the page they stand on, and what was won with them: one bit each. */
	/** Lives lost to each rider in this game. */
	int Leaks[Tide::Riders] = {};
	FString Advice() const;
	int Twist = 0;
	bool bRules = false;
	uint32 Medals[Tide::Places] = {};
	unsigned Seed = 77;
	void Rules(SMenuScreens& M, Sign::FPainter& P, float X);
	/** Special rules open on an island once it was won. */
	bool Bendable(int Which) const { return bAll || Best[Which][0] || Best[Which][1] || Best[Which][2]; }
	static inline int Crowd = 20, Whom = 0;
	bool Unlocked(int Which) const;
	/** After a win: the next open island that isn't won yet on this difficulty, or -1. */
	int Following() const;
	/** Islands won so far, on any difficulty. */
	int Wins() const;
	void Save();
	void Write();
	/** After the win, with the same towers. */
	void GoOn(SMenuScreens& M);
	void Listen(SMenuScreens& M, float Seconds);
	/** One sound of the game's, quieter than the buttons. In MenuTide.cpp, and in the browser's own file. */
	static void Play(SMenuScreens& M, const TCHAR* Name, int32 Versions, float Volume);
};
