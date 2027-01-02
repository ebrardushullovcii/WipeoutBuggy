#pragma once

#include "CoreMinimal.h"
#include "Arsenal.h"

/**
 * One weapon in its own files. WeaponWhale.cpp is the example: copy it, rename it, and change what it does.
 *
 * HOW TO WRITE A NEW ONE
 *
 * 1. Make Weapon<Name>.cpp with a class based on FWeaponAct, and register it at the end of the file with one line:
 *        static TWeaponAct<FWhaleAct> Whale(TEXT("WhaleDrop"), TEXT("Whales"));
 *    The first word is the Name in data/weapons.csv. The second is what the loot sign calls more of them ("Whales +1").
 *    Nothing else has to know about it. It gets its lines in the F1 menu by itself.
 *
 * 2. Fire(W) is called whenever the weapon may fire: every Interval from data/weapon_levels.csv, faster with Faster firing.
 *    Return false if there was nobody to fire at. Then it is asked again a moment later and the shot isn't used up.
 *    W has everything with all effects already in it: Count, Reach, Radius (cm), Damage, Seconds, Bounces, Look, and W.L for the raw row of the level.
 *    Weapons with Trigger Landing are not asked. They override Landed(). Trigger Boost and Drift are only asked while boosting or after 2 s of drifting.
 *
 * 3. Move(Dt) runs every frame, also when the weapon has just been merged away. So let things in flight finish, and check Level() where it matters.
 *    Keep your own things in arrays with a copy of the FShot they were fired with.
 *    A hit can end the round, and that calls Clear() in the middle of your loop. So copy what you still need before you hit anybody,
 *    and check IsValidIndex() afterwards, before you touch your array again.
 *
 * 4. Draw() shows everything for one frame with Put(). Models and clips come from Content/Data/props.json. Art looks along +Y, so turn it with FPropArt::Facing(Yaw).
 *    Draw things that move with their own FPropMemo, or they smear. Multiply the model's size by W.Look, but never the area that hurts:
 *    weapons are small at level 1 and grow. If a small one hits a big area, show the area with a ring or a shadow.
 *    Put at most about ten big things on the screen. More of them may still do damage unseen.
 *
 * 5. Pieces() lists the models, so they are loaded before the first shot. Part() names the clips of the part on the car.
 *    A new model also needs a line in FILES of Tools/export_weapons.py and one in Tools/bake_props.py. The parts' places are in art/.../places.json.
 *
 * 6. Say() plays a cue from SoundBoard.cpp, or simply a sound by its name in art/sound/sounds.csv. Hum() is for loops: call it every frame while it should be heard.
 *
 * 7. Surfers leave the roads soon. Never use S.Road, S.Along or the roads of the map. Use S.Pos, and Lead() for where somebody will be.
 *
 * 8. Numbers belong into data/, not into the code. Distances in the tables are metres, in the code centimetres. Z is up, yaw is in degrees.
 *
 * NAMES: the compiler treats a local variable with the name of a member as an error. Avoid Weapon, and the names of the functions below.
 *
 * THE LAST LEVEL: FireEvolved() is called instead of Fire() once the weapon has its mini evolution, see docs/weapon-evolutions.md.
 * Until it is written, it does the same as Fire(). IsEvolved() tells Move() and Draw(), and Evolve() is called once at the moment it happens.
 */
class FWeaponAct
{
public:
	virtual ~FWeaponAct() = default;

	virtual bool Fire(const FShot& W) = 0;
	virtual void Move(float Dt) {}
	virtual void Draw() {}
	/** A new round: forget everything. Things that hold surfers don't have to let go, they are gone too. */
	virtual void Clear() {}
	/** Optional state needed to continue the current attack after loading. */
	virtual void KeepAttack(struct FMapKeep& K) {}
	/** The remaining towers after this index have moved up one place. */
	virtual void ForgetTower(int32 Index) {}
	/** Loads any extra materials or pools once when the weapon is preloaded, never on the first combat frame. */
	virtual void Prewarm() {}

	// ---- the mini evolution
	virtual bool FireEvolved(const FShot& W) { return Fire(W); }
	virtual void Evolve() {}

	// ---- things that happen, only while the weapon is on the car
	/** The car came down after so many seconds in the air. */
	virtual void Landed(float AirTime) {}
	/** Somebody hit the car. */
	virtual void CarHit() {}
	/** Somebody was beaten, by this weapon or by anything else. */
	virtual void Beaten(const FSurfer& S, bool bMine) {}

	// ---- how it looks on the car
	virtual TArray<FName> Pieces() const { return {}; }
	/** Clips of the part on the car: what it does all the time, what it does with a shot, and how fast. */
	struct FPartClips { const TCHAR* Idle = TEXT(""); const TCHAR* Fire = TEXT(""); float Rate = 1.f; };
	virtual FPartClips Part() const { return {}; }

	FName Weapon;
	AArsenal* Arms = nullptr;

protected:
	// ---- the weapon itself
	/** 0 when it isn't on the car any more. */
	int32 Level() const;
	bool IsEvolved() const;
	/** The shot it would fire right now, for things that don't come from Fire(). */
	FShot Shot() const;
	/** How fast weapons fire right now: Faster firing, tower charges and the F1 rate slider. */
	float RateNow() const;
	/** A number from data/weapon_evolution_stats.csv. */
	float Trick(FName Stat, float Otherwise) const;
	/** Counts a shot for weapons that don't use Fire(), for the test rounds. */
	void CountShot() const;
	/** F1: fire even with nobody around. */
	bool Always() const { return AArsenal::bAlways; }

	// ---- the world
	ARoundGame& Round() const;
	ACrowd& Crowd() const;
	AFxField& Fx() const;
	/** Can be null for a moment at the start. */
	ABuggyPawn* Car() const;
	FRandomStream& Dice() const;
	/** Seconds that stop with the game. */
	double Now() const;
	/** Seconds for animations. */
	float Clock() const;
	FVector CarAt() const;
	FVector2f CarFlat() const;
	/** The way the car looks, flat. */
	FVector Ahead() const;
	bool Airborne() const;
	float DriftSeconds() const;
	/** Height of the ground. FromZ is about where you are, so that a bridge isn't mistaken for the gorge below it. */
	float Floor(const FVector2f& At, float FromZ) const;
	/** Fast visual-only floor height (no raycasts on walkable ground near FromZ). */
	float VisualFloor(const FVector2f& At, float FromZ) const;
	/** Lies flat on the ground there, looking along this yaw. For rings, shadows and puddles. */
	FQuat OnSlope(const FVector& At, float Yaw) const;

	// ---- finding somebody
	/** A surfer by Id, or null if that one is gone. Keep Ids, never pointers: the list moves. */
	FSurfer* Who(int32 Id) const;
	/** Everybody around a point that this weapon can hit, at any height. For picking a target. */
	AArsenal::FNearList Near(const FVector2f& At, float Radius, const FShot& W) const;
	/** The same for a point in space, for hitting: whoever stands on the bridge above or in the gorge below is left out. Flyers count, they are always a bit higher. */
	AArsenal::FNearList Near(const FVector& At, float Radius, const FShot& W) const;
	/** The one with the highest score, out of that many looked at. This is how a weapon gets its own taste. */
	FSurfer* Choose(TConstArrayView<FSurfer*> List, int32 Tries, TFunctionRef<float(const FSurfer&)> Score) const;
	FSurfer* Choose(const AArsenal::FNearList& List, int32 Tries, TFunctionRef<float(const FSurfer&)> Score) const;
	FSurfer* Any(TConstArrayView<FSurfer*> List) const;
	FSurfer* Any(const AArsenal::FNearList& List) const;
	int32 Around(const FVector2f& At, float Radius) const;
	/** Where a surfer will be after so many seconds. */
	FVector Lead(const FSurfer& S, float Seconds) const;

	// ---- hitting somebody
	/** One hit with everything that comes with it: push, stop, slow, damage, Bounce, critical hits. */
	void Strike(FSurfer& S, float Damage, const FShot& W, const FBlow& Blow = FBlow()) const;
	/** Only the damage. */
	void Wound(FSurfer& S, float Damage, const FShot& W, const FBlow& Blow = FBlow()) const;
	/** Pressed flat. bGone: they don't get up again. */
	void Flatten(FSurfer& S, float Seconds, bool bGone) const;
	/** Picks somebody up. From then on you set S.Pos yourself, every frame. False if that one can't be caught now: bosses, big ones, and whoever is still resting from the last time. Nobody is held forever, so at most 6 seconds. */
	bool Catch(FSurfer& S, float Seconds, ESurferClip Clip, float Rest = -1.f) const;
	/** Lets go before the time is over. The rest starts now. */
	void Release(FSurfer& S, const FVector& Speed) const;

	// ---- showing and sounding
	void Put(FName Piece, const FTransform& At, FName Clip = NAME_None, float Time = 0.f, FPropMemo* Memo = nullptr, float Fade = 1.f, float Flash = 0.f) const;
	/** Length of a clip in seconds. */
	float ClipSeconds(FName Piece, FName Clip) const;
	/** A named place on a piece at that moment, in the piece's own space. */
	FTransform Spot(FName Piece, FName Name, FName Clip = NAME_None, float Time = 0.f) const;
	/** Plays a clip once at a place and forgets it. */
	void Show(FName Piece, FName Clip, const FTransform& At, float Life, float Fade = 0.4f, float Rate = 1.f) const;
	/** Where the part sits on the car right now, and a point on it. */
	FTransform PartPlace(bool bRight = false) const;
	FVector PartPoint(FName Name, const FVector& Or) const;
	void Shake(const FVector& From, float Power) const;
	void Say(FName Sound, const FVector& At, float Volume = 1.f, float Pitch = 1.f) const;
	void Hum(FName Loop, const FVector& At, float Volume = 1.f) const;
	/** Does something later, unless the round starts over. */
	void After(float Seconds, TFunction<void()> Do) const;

	// ---- small helpers
	static FVector Skyward(float Z) { return FVector(0, 0, Z); }
	static float YawAlong(const FVector& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
	static FVector Toward(float Yaw) { return FRotator(0, Yaw, 0).Vector(); }
	static float Eased(float T) { T = FMath::Clamp(T, 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	static inline const FLinearColor Sun = FLinearColor(1.f, 0.72f, 0.1f), Fiery = FLinearColor(1.f, 0.36f, 0.04f), Pinky = FLinearColor(0.95f, 0.45f, 0.62f), Sea = FLinearColor(0.16f, 0.56f, 0.95f), Froth = FLinearColor(0.93f, 0.99f, 1.f), Dirt = FLinearColor(0.42f, 0.2f, 0.08f);
};

/** The list of all weapons in their own files. */
class FWeaponActMaker
{
public:
	FWeaponActMaker(const TCHAR* InWeapon, const TCHAR* InMany, TFunction<FWeaponAct*()> InMake) : Weapon(InWeapon), Many(InMany), Make(MoveTemp(InMake)) { All().Add(this); }
	static TArray<FWeaponActMaker*>& All() { static TArray<FWeaponActMaker*> List; return List; }
	static const FWeaponActMaker* Find(FName Name)
	{
		if (Name.IsNone()) return nullptr;
		static TMap<FName, const FWeaponActMaker*> ByName;
		if (ByName.Num() != All().Num())
		{
			ByName.Reset();
			ByName.Reserve(All().Num());
			for (const FWeaponActMaker* M : All()) ByName.Add(FName(M->Weapon), M);
		}
		const FWeaponActMaker* const* Found = ByName.Find(Name);
		return Found ? *Found : nullptr;
	}

	const TCHAR* Weapon;
	const TCHAR* Many;
	TFunction<FWeaponAct*()> Make;
};

template <class T> class TWeaponAct : public FWeaponActMaker
{
public:
	TWeaponAct(const TCHAR* InWeapon, const TCHAR* InMany) : FWeaponActMaker(InWeapon, InMany, [] { return static_cast<FWeaponAct*>(new T); }) {}
};
