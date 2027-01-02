#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "PropArt.h"
#include "Finds.generated.h"

class ABuggyPawn;
class ARoundGame;
class ATowerActor;
class UStaticMeshComponent;
struct FBuggyInput;
struct FBuggyLanding;
struct FDataTableFile;
struct FSurfer;
struct FTowerInfo;

/** A place for one of the finds, from the level's own markers or from data/find_spots.csv. */
struct FFindSpot
{
	FName Kind;
	/** Tells apart the places of one kind, like the hidden wheels 1 to 4. */
	int32 Number = 1;
	FVector At = FVector::ZeroVector;
	/** The way the car drives there. */
	float Yaw = 0;
	/** From the level, which then brings its own ground for it. */
	bool bMarker = false;
};

/** One of the twelve fields of the Wheel of Misfortune, from data/wheel_fields.csv. */
struct FWheelField
{
	FName Name, Stat;
	FString DisplayName;
	bool bCurse = false;
	float Value = 0, Every = 0;
};

/** What a saved round has to remember, so that nothing here can be had twice. */
struct FFindsKept
{
	bool bDuck = false, bCastle = false, bLeap = false, bFished = false;
	/** 0: the wheel waits, 1: he still owes a curse, 2: done. */
	int32 Wheel = 0;
	FName Blessing, Curse;
	int32 CurseEnds = 0;
	/** What was won and not handed out yet: 0 a chest of epics, 1 a free upgrade, 2 a weapon. */
	TArray<int32> Due;
};

/** What the wheel's fields do to the player's hands. Written once per step, read once per frame. */
struct FFindHands
{
	bool bMirror = false, bJump = false, bJumped = false, bWantsJump = false, bHeldDrift = false;
	float Gas = 1, Slip = 0;
};

/**
 * Things to find: the Golden Duck, the Wheel of Misfortune, the King of the Sandcastle, the Leap of Shame, the shopping cart's lost wheels and Gnorman.
 * The shrines count once per round, the secrets once and for all. Numbers are in data/finds.csv, places in data/find_spots.csv, and the art is explained in art/finds/README.md.
 * This file has what they share. The wheel's fields are in FindsWheel.cpp, Gnorman in FindsGnorman.cpp, the cart in CarCart.cpp. docs/finds.md says where the game calls all this.
 */
UCLASS()
class AFinds : public AActor
{
	GENERATED_BODY()

public:
	AFinds();
	static AFinds* Of(const ARoundGame* Game);
	/** Whether one of them stands this close, so nothing else gets put on top of it. */
	bool IsNear(const FVector2f& At, float Metres) const { return Spots.ContainsByPredicate([&](const FFindSpot& S) { return FVector2f::DistSquared(FVector2f(S.At.X, S.At.Y), At) < FMath::Square(Metres * 100.f); }); }
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;
	void Setup(ARoundGame* InRound);
	/** Keep the buried edges of the finds below the road, even on a slope. */
	static inline bool bFitGround = true;
	void FitGround();
	/** Called by the round, so pausing stops it. */
	void Advance(float Dt);
	/** Shows everything, also while paused. */
	void Draw(FPropArt& Art, float Dt);

	// ---- small questions from the rest of the game, all in one place
	/** Fills in what comes from secret_towers.csv and secret_cars.csv, once all tables are read. */
	static void AddData(TMap<FName, FDataTableFile>& Files, TMap<FName, FTowerInfo>& Towers);
	/** Gnorman comes along to every round once he is found, next to the four towers. */
	static void AddKinds(const ARoundGame* Game, TArray<FName>& Kinds);
	/** What the wheel and the cart do to the player's hands. Runs once per frame. */
	static void Steer(const ABuggyPawn* Car, FBuggyInput& Now);
	/** From how far surfers run after the car right now, in metres. 0 means the usual. */
	static inline float CallRadius = 0;
	/** The wheel's blessing, added to the car's effects. */
	static inline TMap<FName, float> Blessings;
	/** For sounds that climb: which version comes now, or -1 for any. */
	static int32 StepOf(FName Sound);
	/** The music steps back for these, and stops completely while Gnorman measures. */
	static bool IsBig(FName Event);
	static inline bool bHush = false;
	/** Hidden wheel 1 to 4 is found. The race calls this for number 4. Returns how many the player has now. Without bKeep it only counts until the game closes. */
	static int32 FoundWheel(const UObject* Where, int32 Number, bool bKeep = true);
	static int32 WheelsFound(const UObject* Where);
	static bool HasWheel(const UObject* Where, int32 Number);
	/** For the F1 menu, only until the game closes: one wheel is found or lies there again. The cart goes along, since it needs all four. */
	static void SetWheel(int32 Number, bool bFound);
	/** The big words for the fourth wheel. They stay longer than a trick's name, because they tell about a new car. */
	static inline const FString CartWords = TEXT("Shopping cart unlocked");
	/** Where the cart's receipt hangs, from its body, in cm. */
	static FVector ReceiptAt();
	/** True when a tower standing here (with its clearance Pad, in cm) would overlap one of the finds. */
	bool IsTaken(const FVector2f& At, float Pad) const;

	// ---- for a saved round
	FFindsKept Kept() const;
	void PutBack(const FFindsKept& Kept);
	/** The castle's crown lets every tower choose, but only one gets it. Such a tower has nothing of its own yet. Bar is what it had fought for. */
	bool IsGift(const ATowerActor& T) const;
	/** In endless a tower that moves is a new one on another square. The crown's offer goes with it, or it would keep a free upgrade that nobody takes back. */
	void GiftMoved(const ATowerActor& Old, ATowerActor& New);
	void GiftSold(ATowerActor& T);

	// ---- for the F1 menu
	/** A number from data/finds.csv, or what the menu made of it. */
	static float Num(FName Name);
	/** The same for a name written in the code, Num("CastleSeconds"), which is read once. See KeptNumbers.h. */
	static float Num(const ANSICHAR* Name);
	static void SetNum(FName Name, float To);
	/** Starts without waiting for a wave, and counts as often as you like. */
	static inline bool bAlways = false;
	/** A column of light on every place. */
	static inline bool bShowAll = false;
	/** F1 "What costs speed": tighten far distance culling on map finds using the active camera. */
	static inline bool bTightCull = false;
	/** The field each spin stops on, or -1 for any. */
	static inline int32 NextBlessing = -1, NextCurse = -1;
	static const TArray<FWheelField>& Fields();
	/** Puts the car in front of a place, facing it. */
	bool GoTo(FName Kind, int32 Number = 0);
	void DuckOnRoof();
	void WinDuck() { Pay(EPay::Epic); }
	void SpinNow() { if (Wheel == EWheel::Waits || Wheel == EWheel::Done) StartSpin(false); }
	/** A blessing or curse without the wheel. */
	void Take(int32 Field);
	void EndWheel();
	void WinCastle() { Pay(EPay::Tower); }
	void WinLeap() { Pay(EPay::Weapon); }
	/** All shrines work once more. */
	void Refill();
	/** For trying things out: the secret is found, or hides again. The player's file stays as it is, so this ends with the game. */
	void SetGnorman(bool bFound);
	void SetWheels(int32 Many);
	bool HasGnorman() const;
	/** Gnorman catches the closest boss, however far he is. */
	void FishNow();
	FString DuckText() const;
	FString WheelText() const;
	/** For the screens: the curse that's on, how many waves it still has (0 without one), and that in words. */
	FString CurseName() const;
	int32 CurseLeft() const;
	FString CurseStays() const;
	/** The small plate at the edge while a curse is on. From the F1 menu. */
	static inline bool bShowCurse = true;
	FString CastleText() const;
	FString LeapText() const;
	FString GnormanText() const;

private:
	friend struct FBuildUndo;
	enum class EDuck : uint8 { Nest, Roof, Leaps, Swims };
	enum class EWheel : uint8 { Waits, FirstSpin, Blesses, SecondSpin, Cheats, Curses, Done };
	enum class EPay : uint8 { Epic, Tower, Weapon };

	// ---- shared
	double Now() const;
	float Since(double When) const { return float(Now() - When); }
	const FFindSpot* Spot(FName Kind, int32 Number = 0) const;
	void ReadSpots();
	/** Invisible shapes to drive on or bump into, once they are imported. */
	UStaticMeshComponent* Solid(const TCHAR* Mesh, const FVector& At, const FQuat& Turn);
	void NewRound();
	bool MayStart(const FString& What);
	/** The line where tricks show up. */
	void Shout(const FString& Text, const FString& Worth);
	void Sound(FName Event, const FVector& At, float Volume = 1.f, float Pitch = 1.f) const;
	void Sound2D(FName Event) const;
	void Hum(FName Loop, float Volume) const;
	/** Everybody around the car comes after it. */
	void Call(float Metres);
	/** Adds speed to the car, in cm/s. */
	void Kick(const FVector& Speed) const;
	void Pay(EPay What) { Due.Add(What); }
	void PayOut();
	void WatchGift();
	void DropGift();
	/** Feels every hard landing and crash. */
	void Landed(const FBuggyLanding& L, float Earned);
	static bool Owned(const UObject* Where, FName Kind, FName Name);
	static void Own(const UObject* Where, FName Kind, FName Name, bool bKeep);
	static void ReadFields();
	/** Adds one mesh for this frame. Things far away are left out. */
	void Put(FPropArt& Art, FName Piece, const FTransform& At, FName Clip = NAME_None, float Time = 0, int32 Memo = -1, bool bLoop = false, float Seen = 320.f);
	FVector Eye = FVector::ZeroVector;

	// ---- one for each find
	void MoveDuck(float Dt);
	void MoveWheel(float Dt);
	void MoveFields(float Dt);
	void MoveCastle(float Dt);
	void MoveLeap(float Dt);
	void MoveSecrets(float Dt);
	void MoveGnorman(float Dt);
	void DrawDuck(FPropArt& Art);
	void DrawWheel(FPropArt& Art);
	void DrawCastle(FPropArt& Art);
	void DrawLeap(FPropArt& Art);
	void DrawSecrets(FPropArt& Art);
	void DrawGnorman(FPropArt& Art);

	UPROPERTY() TObjectPtr<ARoundGame> Round;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Solids;
	struct FFoot
	{
		UStaticMeshComponent* Mesh;
		FTransform Original, Fitted;
	};
	TArray<FFoot> Feet;
	FTransform Hill = FTransform::Identity;
	double WheelDrop = 0., NestDrop = 0.;
	double RimDrop(const FVector& At, double Radius) const;
	TWeakObjectPtr<ABuggyPawn> Felt;
	TArray<FFindSpot> Spots;
	TMap<int32, FPropMemo> Memos;
	TArray<EPay> Due;
	FRandomStream Dice;
	int32 Serial = -1;
	double Hinted = -100;
	FVector SpeedWas = FVector::ZeroVector;
	static inline TMap<FName, float> Changed;
	/** Found or hidden again until the game closes. What tests and the F1 menu find stays out of the player's file. */
	static inline TSet<FName> Session, Hidden;
	static inline TArray<FWheelField> AllFields;
	static inline int32 FlagStep = 0, HoopStep = 0, WheelStep = 0;

	// ---- the duck
	/** From the art to the car's roof. */
	FTransform Cushion(FPropArt& Art, FTransform* Throne = nullptr, FTransform* Pole = nullptr) const;
	EDuck Duck = EDuck::Nest;
	double DuckSince = 0, Offended = -100, Beamed = -100, Greeted = -100, Called = -100;
	float CarDamage = 0;
	FVector LeapFrom = FVector::ZeroVector;
	bool bDuckPaid = false;

	// ---- the wheel. Its angle is in degrees, and 30 more bring up the field before
	void StartSpin(bool bSecond);
	void Set(EWheel Next) { Wheel = Next; WheelSince = Now(); }
	void AddUp();
	EWheel Wheel = EWheel::Waits;
	double WheelSince = 0, Invited = -100;
	float Turn = 0, TurnFrom = 0, TurnTo = 0;
	int32 Blessing = INDEX_NONE, Curse = INDEX_NONE, CurseEnds = 0;
	bool bCheatHeard = false, bWarned = false;
	/** How long a curse lasts from now. */
	int32 CurseWaves(int32 Field) const;
	const FWheelField* Active(FName Name) const;
	int32 WavesDone() const;
	double FieldNext = 0, SlipUntil = 0, RobbedAt = -100;
	float SlipSide = 1;
	float Bumps = 0;
	static inline FFindHands Hands;

	// ---- the castle
	FVector CastleTop() const;
	float CastleWide() const;
	FVector SoftPlace(int32 i) const;
	bool bKing = false, bCrowned = false;
	float KingTime = 0;
	double CrownedAt = -100, FellAt = -100, ShoveNext = 0;
	float FellFrom = 0;
	double Squashed[12];

	// ---- the leap
	struct FHoop { FTransform At; float Along = 0; double Hit = -100, Touched = -100; };
	void HangHoops();
	TArray<FHoop> Hoops;
	float HungFor = -1;
	FTransform Jury;
	bool bJury = false, bLeaping = false, bLeapPaid = false;
	int32 NextHoop = 0;
	double Laughed = -100, Cheered = -100;
	float AlongWas = 0;

	// ---- what a shrine gives
	/** Who holds the crown's free upgrade right now. */
	TArray<TWeakObjectPtr<ATowerActor>> Gift;
	double GiftAt = 0;

	// ---- the lost wheels and Gnorman
	double WheelFoundAt = -100;
	int32 WheelFoundNumber = 0;
	/** Turns of the cart's squeaky wheel. */
	float Rolled = 0;
	/** Its receipt's clock, which runs with the speed. */
	float Flutter = 0;
	int32 GnormanSpot = INDEX_NONE;
	double GnormanFoundAt = -100;
	/** Where the boss hangs, and how the fishing goes. */
	FTransform GnormanPlace(const ATowerActor& T) const;
	FSurfer* Hooked();
	void StartFishing(ATowerActor& T, FSurfer& Boss);
	TWeakObjectPtr<ATowerActor> Fisher;
	double FishingSince = -100;
	int32 HookedId = 0;
	float FisherYaw = 0, FisherFrom = 0;
	FVector BossFrom = FVector::ZeroVector;
	bool bFished = false, bLetGo = false, bSplashed = false;

	struct FTakenCircle { FVector2f Center; float BaseRad; };
	struct FTakenSeg { FVector2f A, AB; float InvLen2, BaseRad; };
	mutable TArray<FTakenCircle> TakenCircles;
	mutable TArray<FTakenSeg> TakenSegs;
	mutable int32 TakenSpots = -1, TakenHoops = -1;
	mutable float TakenHung = -2.f;
	mutable bool bTakenJury = false;
	void RebuildTaken() const;
};
