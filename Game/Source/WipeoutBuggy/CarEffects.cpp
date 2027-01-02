// Wet socks, grudge, show-off, snacks and cactus hug: what they do, and how you see them. docs/more-effects.md is the plan.
#include "CarEffects.h"
#include "PhoneUnseen.h"
#include "ViewCull.h"
#include "SpeedSwitches.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "Kismet/GameplayStatics.h"
#include "LootScreen.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "RoundGame.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "WeaponTrick.h"

namespace
{
	// ---- the numbers that aren't in data/effects.csv or data/rules.csv. All of them are on the F1 page "Effect extras".
	FTrickNumber SockSeconds(TEXT("SockSeconds"), 3.f);        // how long somebody walks slower after a hit
	FTrickNumber GrudgeRest(TEXT("GrudgeRest"), 0.5f);         // one step per enemy at most this often, or a beam fills it in a moment
	FTrickNumber ShowSeconds(TEXT("ShowSeconds"), 5.f);        // how long the weapons do more after a trick
	FTrickNumber ShowRest(TEXT("ShowRest"), 3.f);              // a trick counts at most this often
	FTrickNumber DriftFrom(TEXT("DriftFrom"), 1.5f);           // a drift has to be longer than this
	FTrickNumber StumbleSeconds(TEXT("StumbleSeconds"), 0.5f); // how long the cactus stops somebody

	// ---- only for the eyes
	constexpr float DriftPause = 0.25f;    // a drift that only stops for this long goes on
	constexpr float SpineSeconds = 4.f;    // how long the spines stay in
	constexpr float PrintSeconds = 2.5f;
	constexpr int32 MostPrints = 48;
	constexpr float PrintEvery = 75.f;     // cm between two wet footprints
	constexpr float CharmSize[3] = { 0.8f, 1.f, 1.3f };
	constexpr float TurnSeconds = 1.5f;    // each charm while they all take turns
	constexpr float CardHeight = 330.f;    // cm above the car
	constexpr int32 Hooks = 6;

	// ---- sounds. None of these was made for the effects. The right ones are listed in docs/more-effects.md and only have to be put in here.
	const FName SquelchSound = "socks_squelch", ScratchSound = "grudge_scratch", ScoreSound = "show_score", BiteSound = "snack_bite", PrickSound = "hug_prick";

	/**
	 * Where a note and the spines go on everybody who isn't the usual surfer. Those have bones of their own, so theirs hang at a fixed place on the back.
	 * Metres behind the middle and above the ground, and how big. Guessed from the sizes in the art's READMEs, not seen in the game yet.
	 */
	struct FBack { const TCHAR* Enemy; float NoteBack, NoteUp, SpineUp, Size; };
	const FBack Backs[] = { { TEXT("SmallSurfer"), 0.12f, 0.72f, 0.42f, 0.7f }, { TEXT("TowerBreaker"), 0.38f, 1.6f, 0.95f, 1.3f }, { TEXT("CarHunter"), 0.5f, 2.1f, 1.6f, 1.2f }, { TEXT("KiteSurfer"), 0.18f, 1.2f, 0.75f, 1.f },
		{ TEXT("CrowdCarrier"), 0.8f, 2.4f, 1.1f, 1.8f }, { TEXT("SurfVan"), 6.6f, 3.6f, 2.f, 5.f }, { TEXT("BoardGiant"), 1.9f, 6.2f, 3.6f, 5.f }, { TEXT("SharkRider"), 1.2f, 5.6f, 3.2f, 4.f }, { TEXT("KiteCaptain"), 1.1f, 4.2f, 2.4f, 3.f } };
	const FBack AnyBack = { TEXT(""), 0.3f, 1.2f, 0.75f, 1.f };
	const FBack& BackOf(const FSurfer& S) { for (const FBack& B : Backs) if (S.Info->Name == B.Enemy) return B; return AnyBack; }
}

// ---------------------------------------------------------------- what they do

void FCarEffects::Clear()
{
	Marks.Reset(); Closest.Reset(); Stabs.Reset(); HotDogs.Reset(); Prints.Reset();
	NextPrint = 0; SnackWave = -1; Dropped = 0; NextTidy = 0;
	ShowUntil = NextShow = NextScratch = NextSquelch = 0;
	ShowAt = AteAt = WroteAt = HuggedAt = CameDown = -100;
	DriftOn = DriftOff = LastAir = 0;
	Lean = LeanSpeed = FVector2f::ZeroVector;
}

float FCarEffects::GrudgeOf(const FMark& M) const
{
	const FPower& P = Arms->Power();
	return FMath::Min(M.Steps * P.GrudgePerHit, P.GrudgeMost);
}

float FCarEffects::Bonus(const FSurfer& S) const
{
	const FMark* M = Marks.Find(S.Id);
	return (Now() < ShowUntil ? Arms->Power().TrickDamage : 0.f) + (M ? GrudgeOf(*M) : 0.f);
}

void FCarEffects::HitByCar(FSurfer& S)
{
	const FPower& P = Arms->Power();
	if (S.bDead || (P.HitSlow <= 0.f && P.GrudgePerHit <= 0.f)) return;
	const double T = Now();
	FMark& M = Marks.FindOrAdd(S.Id);
	if (P.HitSlow > 0.f)
	{
		// The same slowdown as frost: it follows MostSlow, and it starts again instead of adding up.
		Crowd().Chill(S, P.HitSlow, SockSeconds.Value);
		if (T >= M.SocksUntil && T >= NextSquelch)
		{
			NextSquelch = T + 0.15;
			Say(SquelchSound, S.Pos);
			Fx().Burst(S.Pos + Skyward(20), 4, 0.35f, Sea, Froth, 0.3f);
		}
		M.SocksUntil = T + SockSeconds.Value;
	}
	if (P.GrudgePerHit > 0.f && T >= M.NextStep)
	{
		M.NextStep = T + GrudgeRest.Value;
		if (GrudgeOf(M) >= P.GrudgeMost) return;
		++M.Steps;
		WroteAt = T;
		if (T >= NextScratch) { NextScratch = T + 0.3; Say(ScratchSound, CarAt()); }
	}
}

void FCarEffects::SurferDown(const FSurfer& S, const FDamageFrom& From)
{
	FMark M;
	if (Marks.RemoveAndCopyValue(S.Id, M) && GrudgeOf(M) >= Arms->Power().GrudgeMost * 0.5f && M.Steps > 0)
	{
		// The note is torn up.
		Fx().Burst(S.Pos + Skyward(130), 7, 0.5f, Sun, FLinearColor(1.f, 0.93f, 0.5f), 0.2f, 500.f);
		if (FSurfer* Him = Crowd().Find(S.Id, true)) Him->Wears = uint8(Him->Wears & ~OnSurfer::Notes);
	}
	const FPower& P = Arms->Power();
	if (!From.IsCar() || P.SnackChance <= 0.f || Dropped >= FMath::RoundToInt(Round().Rule("SnackMost")) || Dice().FRand() >= P.SnackChance) return;
	++Dropped;
	FHotDog& D = HotDogs.AddDefaulted_GetRef();
	D.At = D.FlyFrom = FVector(S.Pos.X, S.Pos.Y, Floor(S.Flat(), S.Pos.Z));
	D.Turn = Dice().FRandRange(0.f, 360.f);
}

void FCarEffects::HitTheCar(const FSurfer& S)
{
	if (Arms->Power().Thorns <= 0.f || S.bDead) return;
	FMark& M = Marks.FindOrAdd(S.Id);
	if (Now() < M.NextPrick) return;
	M.NextPrick = Now() + Round().Rule("ThornRestSeconds");
	Stabs.Add(S.Id);
}

void FCarEffects::Prick(FSurfer& S, float Share)
{
	const double T = Now();
	const FVector2f C = CarFlat();
	const FVector2f Off = (S.Flat() - C).GetSafeNormal();
	Marks.FindOrAdd(S.Id).PrickedAt = T;
	HuggedAt = T;
	Fx().Burst(S.Pos + Skyward(90), 5, 0.5f, FLinearColor(0.25f, 0.7f, 0.2f), FLinearColor(0.95f, 0.95f, 0.75f), 0.2f);
	Say(PrickSound, S.Pos);
	Say("surfer_voice_hurt", S.Pos, 0.7f, Dice().FRandRange(1.1f, 1.3f));
	// The usual stun, with the usual rest after it. Meanwhile they hop.
	if (Crowd().CanStop(S))
	{
		Crowd().Stop(S, StumbleSeconds.Value, false);
		if (!S.Info->bBoss) S.StopClip = ESurferClip::HotFeet;
	}
	S.Kick = FVector(Off.X * 380., Off.Y * 380., 620.); S.EndClip = ESurferClip::HotFeet;
	Crowd().Hurt(S, S.MaxHealth * Share * (S.Info->bBoss ? Round().Rule("ThornBossShare") : 1.f), { INDEX_NONE, "CactusHug" });
	S.Kick = FVector::ZeroVector; S.EndClip = ESurferClip::Num;
}

void FCarEffects::TrickDone(int32 Flips)
{
	const FPower& P = Arms->Power();
	const double T = Now();
	if (P.TrickReload <= 0 || T < NextShow || Round().IsOver()) return;
	NextShow = T + ShowRest.Value;
	ShowUntil = T + ShowSeconds.Value;
	ShowAt = T;
	bSeven = Flips >= 2;
	Reload(P.TrickReload);
	Say(ScoreSound, CarAt());
}

void FCarEffects::Reload(int32 Count)
{
	const double T = Now();
	const bool bBoosting = Car() && Car()->GetState().bBoosting;
	struct FWait { FName Name; double Next; };
	TArray<FWait> Waits;
	for (const FCarried& C : Arms->Load.Weapons)
	{
		const FWeaponInfo* Info = Arms->Load.Weapon(C.Name);
		const AArsenal::FGun* G = Arms->Guns.Find(C.Name);
		// Those that wait for a landing, a drift or the boost wouldn't go off now, so they don't use one up.
		if (!Info || !G || G->Next <= T || Info->Trigger == "Landing" || Info->Trigger == "Drift" || (Info->Trigger == "Boost" && !bBoosting)) continue;
		Waits.Add({ C.Name, G->Next });
	}
	Waits.Sort([](const FWait& A, const FWait& B) { return A.Next > B.Next; });
	for (int32 i = 0; i < FMath::Min(Count, Waits.Num()); ++i) Arms->Guns[Waits[i].Name].Next = T;
}

void FCarEffects::WatchDrift(float Dt)
{
	const ABuggyPawn* C = Car();
	if (!C) return;
	if (C->GetState().bDrifting) { DriftOn += Dt; DriftOff = 0.f; return; }
	if (DriftOn <= 0.f || (DriftOff += Dt) < DriftPause) return;
	const bool bLong = DriftOn > DriftFrom.Value;
	DriftOn = DriftOff = 0.f;
	if (bLong) TrickDone(0);
}

void FCarEffects::MoveHotDogs(float Dt)
{
	if (HotDogs.IsEmpty()) return;
	const FPower& P = Arms->Power();
	const FVector C = CarAt();
	const float Reach = (Round().CarStats().PickupRadius + P.PickupRadius) * 100.f, Lies = Round().Rule("XpDropSeconds");
	const FEffectInfo* Snacks = Arms->Load.Effect("Snacks");
	const float Heal = P.SnackHeal > 0.f ? P.SnackHeal : Snacks ? Snacks->Level2[0] : 0.f;
	for (int32 i = HotDogs.Num() - 1; i >= 0; --i)
	{
		FHotDog& D = HotDogs[i];
		D.Age += Dt;
		if (D.Fly < 0.f)
		{
			// A full car leaves it lying there for later.
			const bool bHungry = !Round().IsOver() && Round().CarHealth() < Round().CarMax() - 0.5f;
			if (bHungry && FVector::Dist2D(D.At, C) < Reach && FMath::Abs(D.At.Z - C.Z) < 900.) { D.Fly = 0.f; D.FlyFrom = D.At; }
			else if (D.Age > Lies) HotDogs.RemoveAtSwap(i);
			continue;
		}
		D.Fly += Dt * 3.5f;
		const float A = FMath::Min(D.Fly, 1.f);
		D.At = FMath::Lerp(D.FlyFrom, C, double(A * A)) + Skyward(190.f * FMath::Sin(A * PI));
		if (D.Fly < 1.f) continue;
		HotDogs.RemoveAtSwap(i);
		if (Round().IsOver()) continue;
		Round().HealCar(Round().CarMax() * Heal);
		AteAt = Now();
		Fx().Burst(C + Skyward(120), 8, 0.6f, FLinearColor(0.9f, 0.3f, 0.12f), Sun, 0.3f);
		Say(BiteSound, C);
	}
}

void FCarEffects::Move(float Dt)
{
	const double T = Now();
	if (Round().Wave() != SnackWave) { SnackWave = Round().Wave(); Dropped = 0; }
	WatchDrift(Dt);
	// A hit can end the round and clear everything, so the list is taken out first.
	const TArray<int32> Due = MoveTemp(Stabs);
	Stabs.Reset();
	const float Share = Arms->Power().Thorns;
	for (const int32 Id : Due) if (FSurfer* S = Round().IsOver() || Share <= 0.f ? nullptr : Who(Id)) Prick(*S, Share);
	if (T >= NextTidy)
	{
		NextTidy = T + 1.0;
		for (auto It = Marks.CreateIterator(); It; ++It) if (!Who(It.Key())) It.RemoveCurrent();
	}
	MoveHotDogs(Dt);
	MoveSigns();
	MoveAerial(Dt);
}

// ---------------------------------------------------------------- what you see on the enemies

void FCarEffects::MoveSigns()
{
	if (Marks.IsEmpty() && Closest.IsEmpty()) return;
	const double T = Now();
	const FPower& P = Arms->Power();
	// Whoever is already flying off keeps their socks on.
	for (FSurfer& S : Crowd().Surfers) if (!S.bDead) S.Wears = 0;
	Closest.Reset();
	struct FNear { int32 Id; double Far; uint8 Bits; };
	TArray<FNear> Signs;
	const FVector C = CarAt();
	for (const TPair<int32, FMark>& M : Marks)
	{
		const FSurfer* S = Who(M.Key);
		if (!S) continue;
		uint8 Bits = T < M.Value.SocksUntil ? OnSurfer::Socks : 0;
		if (T < M.Value.PrickedAt + SpineSeconds) Bits |= OnSurfer::Spines;
		if (M.Value.Steps > 0 && P.GrudgeMost > 0.f)
		{
			// One note at half the limit, three when it can't get any worse.
			const float Full = GrudgeOf(M.Value) / P.GrudgeMost;
			if (Full > 0.499f) Bits |= OnSurfer::Note1;
			if (Full > 0.999f) Bits |= OnSurfer::Note2 | OnSurfer::Note3;
		}
		if (Bits) Signs.Add({ M.Key, FVector::DistSquared(S->Pos, C), Bits });
	}
	Signs.Sort([](const FNear& A, const FNear& B) { return A.Far < B.Far; });
	for (int32 i = 0; i < FMath::Min(Signs.Num(), MostSigns); ++i)
	{
		FSurfer* S = Who(Signs[i].Id);
		if (!S) continue;
		S->Wears = Signs[i].Bits;
		Closest.Add(S->Id);
		if (!(Signs[i].Bits & OnSurfer::Socks) || Crowd().InAir(*S) || S->Info->bBoss || (S->Mood != ESurferMood::Walk && S->Mood != ESurferMood::Chase && S->Mood != ESurferMood::GoHome && S->Mood != ESurferMood::Roam)) continue;
		FMark& M = Marks[S->Id];
		if (FVector::DistSquared2D(M.LastPrint, S->Pos) < FMath::Square(PrintEvery)) continue;
		M.LastPrint = S->Pos;
		M.bLeft = !M.bLeft;
		const FVector Side = Toward(S->Yaw + 90.f) * (M.bLeft ? -16. : 16.);
		FPrint New;
		New.At = S->Pos + Side + Skyward(2.f);
		New.Turn = OnSlope(S->Pos, S->Yaw + Dice().FRandRange(-12.f, 12.f));
		New.Born = T;
		New.bDrops = Dice().FRand() < 0.3f;
		// The oldest one makes room.
		if (Prints.Num() < MostPrints) Prints.Add(New); else Prints[NextPrint++ % MostPrints] = New;
	}
}

void FCarEffects::DrawSigns()
{
	const double T = Now();
	for (const FPrint& F : Prints)
	{
		const float Age = float(T - F.Born);
		if (Age < 0.f || Age > PrintSeconds) continue;
		Put(F.bDrops ? "Drops" : "WetFootprint", FTransform(F.Turn, F.At), NAME_None, 0.f, nullptr, FMath::Min(1.f, (PrintSeconds - Age) * 1.5f));
	}
	for (const int32 Id : Closest)
	{
		// The usual surfer wears them on the bones, and the crowd draws that.
		const FSurfer* S = Who(Id);
		FMark* M = Marks.Find(Id);
		if (!S || !M || S->Kind == 0) continue;
		const FBack& B = BackOf(*S);
		const FTransform Body(FPropArt::Facing(S->Yaw), S->Pos, FVector(S->Size));
		const float Flap = 7.f * FMath::Sin(Clock() * 7.f + Id);
		const auto Stick = [&](FName Piece, int32 i, float Aside, float Up, float Turn, float Size)
		{
			Put(Piece, FTransform(FRotator(Turn, 0, Flap * (i < 3 ? 1.f : 0.f)), FVector(Aside, -B.NoteBack, Up) * 100., FVector(Size * B.Size)) * Body, NAME_None, 0.f, &M->Memo[i]);
		};
		if (S->Wears & OnSurfer::Note1) Stick("Note_KickMe", 0, 0.f, B.NoteUp, 0.f, 1.f);
		if (S->Wears & OnSurfer::Note2) Stick("Note_KickMe", 1, 0.22f * B.Size, B.NoteUp - 0.3f * B.Size, 14.f, 0.8f);
		if (S->Wears & OnSurfer::Note3) Stick("Note_KickMe", 2, -0.24f * B.Size, B.NoteUp - 0.18f * B.Size, -18.f, 0.8f);
		if (S->Wears & OnSurfer::Spines) Stick("Spines", 3, 0.f, B.SpineUp, 0.f, 1.5f);
	}
}

void FCarEffects::EachGrudge(TFunctionRef<void(const FSurfer&, float)> Do) const
{
	for (const TPair<int32, FMark>& M : Marks) if (const FSurfer* S = M.Value.Steps > 0 ? Who(M.Key) : nullptr) Do(*S, GrudgeOf(M.Value));
}

// ---------------------------------------------------------------- the aerial

void FCarEffects::FindPlace()
{
	const FCarModel& Model = Car()->Model();
	PlaceFor = Model.Name;
	Place = FAerialPlace();
	Place.Size = Model.PartSize;
	// No tested place for this car: behind the seat on the driver's far side, where the buggy has room.
	Place.Aerial = Place.Foot = FVector(-55, -120, 95) * Model.PartsAt + FVector(0, Model.Seat.X, Model.Seat.Z);
	FString Text;
	TSharedPtr<FJsonObject> Root;
	const TSharedPtr<FJsonObject>* Cars = nullptr;
	const TSharedPtr<FJsonObject>* Mine = nullptr;
	if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data/aerial_places.json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("cars"), Cars)) return;
	// The list writes monster-truck, the game MonsterTruck. The buggy is hero-buggy there, as in SpecialStunts.cpp.
	if (!(*Cars)->TryGetObjectField(FLootScreen::Icon(Model.Name), Mine) && !(*Cars)->TryGetObjectField(Model.Name.ToString(), Mine) && !(Model.Name == "Buggy" && (*Cars)->TryGetObjectField(TEXT("hero-buggy"), Mine))) { UE_LOG(LogTemp, Warning, TEXT("Effects: no place for the aerial on %s"), *Model.Name.ToString()); return; }
	// Blender's axes: Y is mirrored, and metres become centimetres.
	const auto Read = [Mine](const TCHAR* Field, FVector& Into)
	{
		const TArray<TSharedPtr<FJsonValue>>* N = nullptr;
		if (!(*Mine)->TryGetArrayField(Field, N) || N->Num() < 3) return false;
		Into = FVector((*N)[0]->AsNumber(), -(*N)[1]->AsNumber(), (*N)[2]->AsNumber()) * 100.;
		return true;
	};
	double Size = 0;
	if ((*Mine)->TryGetNumberField(TEXT("size"), Size)) Place.Size = float(Size);
	const bool bFoot = Read(TEXT("foot"), Place.Foot), bFree = Read(TEXT("aerial"), Place.Aerial);
	if (bFoot && !bFree) Place.Aerial = Place.Foot;
	// Some cars need a rod from the bodywork up to where the aerial has room.
	Place.bRod = bFoot && bFree && FVector::Dist(Place.Foot, Place.Aerial) > 3.;
}

FName FCarEffects::TurnOf() const
{
	const TArray<FName>& All = Arms->Load.EffectNames();
	return All.Num() ? All[FMath::FloorToInt(Clock() / TurnSeconds) % All.Num()] : NAME_None;
}

FName FCarEffects::CharmOn(int32 Hook, int32& CharmLevel) const
{
	if (bAllCharms)
	{
		// Six neighbours in the list. Every turn they move on by one hook.
		const TArray<FName>& All = Arms->Load.EffectNames();
		if (All.IsEmpty()) return NAME_None;
		const int32 Turn = FMath::FloorToInt(Clock() / TurnSeconds);
		CharmLevel = 1 + Turn / All.Num() % 3;
		return All[(Turn + Hook) % All.Num()];
	}
	const TArray<FCarried>& Mine = Arms->Load.Effects;
	if (!Mine.IsValidIndex(Hook)) return NAME_None;
	CharmLevel = Mine[Hook].Level;
	return Mine[Hook].Name;
}

FName FCarEffects::ClipOf(FName Effect, float& Time) const
{
	struct FMoves { const TCHAR* Effect; const TCHAR* Charm; const TCHAR* Loop; const TCHAR* Once; double At; };
	const FMoves Moves[] = { { TEXT("WetSocks"), TEXT("Charm_WetSocks"), TEXT("WetSocks_Drip"), TEXT(""), -100 }, { TEXT("Grudge"), TEXT("Charm_Grudge"), TEXT("Grudge_Flap"), TEXT("Grudge_Write"), WroteAt },
		{ TEXT("ShowOff"), TEXT("Charm_ShowOff"), TEXT("ShowOff_Swing"), TEXT("ShowOff_Score"), ShowAt }, { TEXT("Snacks"), TEXT("Charm_Snacks"), TEXT("Snacks_Swing"), TEXT("Snacks_Eat"), AteAt },
		{ TEXT("CactusHug"), TEXT("Charm_CactusHug"), TEXT("CactusHug_Wave"), TEXT("CactusHug_Hug"), HuggedAt } };
	Time = Clock();
	for (const FMoves& M : Moves)
	{
		if (Effect != M.Effect) continue;
		const float Since = float(Now() - M.At);
		if (*M.Once && Since >= 0.f && Since < ClipSeconds(M.Charm, M.Once)) { Time = Since; return M.Once; }
		return M.Loop;
	}
	return NAME_None;
}

void FCarEffects::MoveAerial(float Dt)
{
	const ABuggyPawn* C = Car();
	if (!C || Dt <= 0.f) return;
	const FBuggyState& Drives = C->GetState();
	if (Drives.GroundedWheels > 0 && LastAir > 0.5f) CameDown = Now();
	LastAir = Drives.GroundedWheels > 0 ? 0.f : Drives.AirTime;
	// A light spring: it leans back when the car pulls away, to the outside in a bend, and whips a little afterwards.
	const FVector Pull = C->GetActorRotation().UnrotateVector((Drives.Velocity - LastVelocity) / Dt);
	LastVelocity = Drives.Velocity;
	const FVector2f Aim(FMath::Clamp(float(-Pull.X) * 0.006f, -14.f, 14.f), FMath::Clamp(float(-Pull.Y) * 0.006f, -14.f, 14.f));
	const float Step = FMath::Min(Dt, 0.033f);
	LeanSpeed += ((Aim - Lean) * 190.f - LeanSpeed * 7.f) * Step;
	Lean += LeanSpeed * Step;
	Lean.X = FMath::Clamp(Lean.X, -22.f, 22.f); Lean.Y = FMath::Clamp(Lean.Y, -22.f, 22.f);
}

void FCarEffects::DrawAerial()
{
	if (!bAerial || AArsenal::bHideParts || !Car() || (Arms->Load.Effects.IsEmpty() && !bAllCharms)) return;
	if (PlaceFor != Car()->Model().Name) FindPlace();
	const FTransform Body = Car()->GetBody()->GetComponentTransform();
	if (Place.bRod)
	{
		// One metre long in its file, so it is stretched to reach from the car to the aerial.
		const FVector Up = Place.Aerial - Place.Foot;
		Put("Aerial_Rod", FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Up.GetSafeNormal()), Place.Foot, FVector(Place.Size * AerialScale, Place.Size * AerialScale, Up.Size() / 100.)) * Body, NAME_None, 0.f, &RodMemo);
	}
	// Art looks along +Y, so leaning ahead turns around X and leaning to the right turns around Y.
	const FTransform Stand = FTransform(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(Lean.X)) * FQuat(FVector::RightVector, FMath::DegreesToRadians(-Lean.Y)), Place.Aerial, FVector(Place.Size * AerialScale)) * Body;
	const float Since = float(Now() - CameDown);
	const bool bLands = Since >= 0.f && Since < ClipSeconds("Aerial", "Aerial_Land");
	const FName Clip = bLands ? "Aerial_Land" : Car()->GetState().Velocity.Size2D() > 500. ? "Aerial_Drive" : "Aerial_Idle";
	const float Time = bLands ? Since : Clock();
	Put("Aerial", Stand, Clip, Time, &AerialMemo);
	static const FName HookNames[Hooks] = { "Hook_1", "Hook_2", "Hook_3", "Hook_4", "Hook_5", "Hook_6" };
	static TMap<FName, FName> CharmNameCache;
	for (int32 i = 0; i < Hooks; ++i)
	{
		int32 CharmLevel = 1;
		const FName Effect = CharmOn(i, CharmLevel);
		if (Effect.IsNone()) continue;
		FName* Cached = CharmNameCache.Find(Effect);
		if (!Cached) Cached = &CharmNameCache.Add(Effect, FName(*(TEXT("Charm_") + Effect.ToString())));
		const FName Charm = *Cached;
		if (!Arms->Art().Has(Charm)) continue; // only the five new ones have a charm so far
		float CharmTime = 0.f;
		const FName Moves = ClipOf(Effect, CharmTime);
		// The charm swings a bit more than what it hangs on.
		const FTransform Hang(FQuat(FVector::ForwardVector, FMath::DegreesToRadians(Lean.X * 1.5f)), FVector::ZeroVector, FVector(CharmSize[FMath::Clamp(CharmLevel, 1, 3) - 1] * CharmScale));
		Put(Charm, Hang * Spot("Aerial", HookNames[i], Clip, Time) * Stand, Moves, CharmTime, &CharmMemo[i]);
	}
}

void FCarEffects::Draw()
{
	const double T = Now();
	DrawSigns();
	DrawAerial();
	const float Lies = Round().Rule("XpDropSeconds");
	const bool bPhoneOff = FPhoneUnseen::OffscreenSkip();
	const FViewCull* View = bPhoneOff && Arms ? &FViewCull::Current(Arms->GetWorld()) : nullptr;
	if (View && !View->bValid) View = nullptr;
	for (FHotDog& D : HotDogs)
	{
		// It blinks before it is gone, like XP.
		const float Left = Lies - D.Age;
		if (D.Fly < 0.f && Left < 4.f && FMath::Fmod(Left, 0.5f) < 0.2f) continue;
		if (View && !View->InFrustum(D.At, 220.f)) continue;
		const FTransform At(FPropArt::Facing(D.Turn + (D.Fly >= 0.f ? D.Fly * 540.f : 0.f)), D.At, FVector((D.Fly >= 0.f ? 1.f - 0.6f * FMath::Min(D.Fly, 1.f) : 1.f) * FMath::Min(D.Age * 5.f, 1.f)));
		if (Arms->Art().Has("Pickup_HotDog")) Put("Pickup_HotDog", At, "HotDog_Bob", D.Age, &D.Memo);
		else Fx().Star(D.At + Skyward(90), D.Age * 90.f, 2.2f, true); // until the model is in
	}
	const float Since = float(T - ShowAt);
	const FName Card = bSeven ? "Score_7" : "Score_6_5";
	if (!FSpeedLab::bNoNumbers && Since >= 0.f && Since < ClipSeconds(Card, "Score_Pop") && Car())
	{
		// The written side looks at the camera.
		const FVector At = CarAt() + Skyward(CardHeight);
		float Yaw = Car()->GetActorRotation().Yaw + 180.f;
		if (const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(Arms, 0)) Yaw = YawAlong(Cam->GetCameraLocation() - At);
		Put(Card, FTransform(FPropArt::Facing(Yaw + 180.f), At), "Score_Pop", Since, &CardMemo);
	}
}

TArray<FName> FCarEffects::Pieces() const { return { "Aerial", "Aerial_Rod", "Pickup_HotDog", "Note_KickMe", "Spines", "WetFootprint", "Drops", "Score_6_5", "Score_7", "Charm_WetSocks", "Charm_Grudge", "Charm_ShowOff", "Charm_Snacks", "Charm_CactusHug" }; }

// ---------------------------------------------------------------- for the F1 menu

void FCarEffects::DropHotDogs(int32 Count)
{
	const FVector2f C = CarFlat();
	const FVector Way = Ahead();
	for (int32 i = 0; i < Count; ++i)
	{
		const FVector2f P = C + FVector2f(Way.X, Way.Y) * (900.f + 280.f * i) + FVector2f(-Way.Y, Way.X) * Dice().FRandRange(-250.f, 250.f);
		FHotDog& D = HotDogs.AddDefaulted_GetRef();
		D.At = D.FlyFrom = FVector(P.X, P.Y, Floor(P, CarAt().Z));
		D.Turn = Dice().FRandRange(0.f, 360.f);
	}
}

void FCarEffects::PrickSomebody()
{
	const FVector2f C = CarFlat();
	FSurfer* First = nullptr;
	for (FSurfer* S : Crowd().Gather(C, 4000.f)) if (!First || FVector2f::DistSquared(S->Flat(), C) < FVector2f::DistSquared(First->Flat(), C)) First = S;
	const FEffectInfo* Hug = Arms->Load.Effect("CactusHug");
	if (First) Prick(*First, Arms->Power().Thorns > 0.f ? Arms->Power().Thorns : Hug ? Hug->Level[0] : 0.3f);
}

namespace EffectExtras
{
	void Lines(FTunePage& P)
	{
		const TCHAR* Of = TEXT("CarEffects");
		FTricks::Line(P, TEXT("Wet socks last"), TEXT("s"), Of, SockSeconds, 0.5, 0.5, 15, 1);
		FTricks::Line(P, TEXT("Grudge: time between two steps"), TEXT("s"), Of, GrudgeRest, 0.1, 0, 3, 1);
		FTricks::Line(P, TEXT("Show-off lasts"), TEXT("s"), Of, ShowSeconds, 0.5, 0.5, 20, 1);
		FTricks::Line(P, TEXT("Show-off: time between two tricks"), TEXT("s"), Of, ShowRest, 0.5, 0, 20, 1);
		FTricks::Line(P, TEXT("Show-off: a drift has to be longer than"), TEXT("s"), Of, DriftFrom, 0.1, 0.2, 5, 1);
		FTricks::Line(P, TEXT("Cactus hug: they stumble for"), TEXT("s"), Of, StumbleSeconds, 0.1, 0, 3, 1);
	}
}
