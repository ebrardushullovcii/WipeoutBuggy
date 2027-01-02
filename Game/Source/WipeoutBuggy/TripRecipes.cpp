// Recipes: 36 pairs of a weapon or stunt and a souvenir that do something together which neither does alone. See TripRecipes.h.
// A new one is a row in data/trip_recipes.csv: When says what starts it, Do what happens. Both are in FTripRecipes, and no two rows have the same pair of them.
#include "TripRecipes.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "Dom/JsonValue.h"
#include "FxField.h"
#include "GameModes.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripLadders.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	TArray<TripRecipes::FRow> Rows;
	TWeakObjectPtr<ARoadTrip> Road;
	FName Note(FName Recipe) { return FName(*(TEXT("Recipe.") + Recipe.ToString())); }
	bool On(const ARoadTrip& Trip, FName Thing);
	FVector Floor(const ARoadTrip& Trip, const FVector2f& P, float Up = 30.f) { return FVector(P.X, P.Y, Trip.FloorAt(P) + Up); }
	FVector2f Beside(const FVector2f& W) { return FVector2f(-W.Y, W.X); }
	FVector2f Toward(float Radians) { return FVector2f(FMath::Cos(Radians), FMath::Sin(Radians)); }
	FVector2f Turned(const FVector2f& W, float A) { return FVector2f(W.X * FMath::Cos(A) - W.Y * FMath::Sin(A), W.X * FMath::Sin(A) + W.Y * FMath::Cos(A)); }
	bool Heavy(const FSurfer& S) { return S.Info->bBoss || S.Info->PushTaken < .4f; }
}

const TArray<TripRecipes::FRow>& TripRecipes::All()
{
	if (Rows.Num()) return Rows;
	TripTables::Read(TEXT("trip_recipes.csv"), [](const FDataRow& R)
	{
		FRow X;
		X.Name = FName(*R.Cells[0]); X.A = R.Name("A"); X.B = R.Name("B"); X.When = R.Name("When"); X.Do = R.Name("Do"); X.Sound = R.Name("Sound");
		X.Title = R.Text("DisplayName"); X.What = R.Text("What"); X.Hint = R.Text("Hint");
		X.Amount = R.Num("Amount"); X.Rest = FMath::Max(R.Num("Rest"), .1f); X.Times = FMath::Max(R.Int("Times"), 1); X.Metres = R.Num("Metres"); X.Power = R.Num("Power");
		X.Color = FLinearColor(FColor::FromHex(R.Text("Color")));
		Rows.Add(X);
	});
	return Rows;
}

const TripRecipes::FRow* TripRecipes::Find(FName Name) { return All().FindByPredicate([Name](const FRow& R) { return R.Name == Name; }); }
bool TripRecipes::Known(FName Name) { return FTripBook::Get().Note(Note(Name)) > 0.f; }
int32 TripRecipes::Found() { int32 N = 0; for (const FRow& R : All()) N += Known(R.Name); return N; }
bool TripRecipes::Cooks(const ARoadTrip& Trip, const FRow& R) { return Try == R.Name || (On(Trip, R.A) && On(Trip, R.B)); }
void TripRecipes::Reload() { Rows.Reset(); }

FString TripRecipes::ForCard(FName Card)
{
	const ARoadTrip* Trip = bOn ? Road.Get() : nullptr;
	if (!Trip || !Trip->Arms() || On(*Trip, Card)) return FString();
	for (const FRow& R : All()) if ((R.A == Card && On(*Trip, R.B)) || (R.B == Card && On(*Trip, R.A))) return Known(R.Name) ? TEXT("Recipe: ") + R.Title : FString(TEXT("Smells like a recipe"));
	return FString();
}

struct FTripRecipes : FTripExtra
{
	struct FState { float Rest = 0.f, Sum = 0.f, Spin = 0.f; bool bCooks = false; };
	/** The blades and flamingos that go around the car for a while. */
	struct FRound { FName Of; float Left = 0.f, Turn = 0.f, Wide = 800.f, Flat = 0.f, Share = 0.f; int32 Many = 3; FLinearColor Color = FLinearColor::White; TMap<int32, float> Had; };
	/** A light that jumps from one to the next. */
	struct FJump { FName Of; FVector At = FVector::ZeroVector; int32 Left = 0; float Wait = 0.f, Reach = 1500.f, Flat = 0.f, Share = 0.f; FLinearColor Color = FLinearColor::White; TSet<int32> Had; };

	TMap<FName, FState> States;
	TArray<FRound> Rounds;
	TArray<FJump> Jumps;
	FTripMoves Did;
	FTripPush Push;
	FRandomStream Dice;
	float NextLook = 0.f, DriftNow = 0.f, CallLeft = 0.f;
	int32 ChestsWas = 0;
	FString Call;
	FLinearColor CallColor = FLinearColor::White;

	virtual FName Name() const override { return "Recipes"; }

	static bool Has(const ARoadTrip& Trip, FName Thing)
	{
		if (Trip.Meta.Souvenir(Thing) > 0 || Trip.Meta.Stunt(Thing) > 0) return true;
		const FLoadout& Load = Trip.Arms()->Load;
		if (Load.WeaponLevel(Thing) > 0) return true;
		// Two weapons that became one are both still there.
		for (const FName Super : Load.Merged) if (const FRecipe* R = Load.Recipe(Super)) if (R->Has(Thing)) return true;
		return false;
	}

	void Clear()
	{
		States.Reset(); Rounds.Reset(); Jumps.Reset(); Did.Reset(); Push.Reset(); TripRecipes::Went.Reset();
		NextLook = DriftNow = CallLeft = 0.f; ChestsWas = -1; Call.Reset();
	}

	virtual void Start(ARoadTrip& Trip) override { Clear(); Road = &Trip; Dice.Initialize(Trip.Seed() * 29 + 11); }
	virtual void Leave() override { Clear(); Road = nullptr; }

	// ---------------------------------------------------------------- what starts it

	/** How much of what a recipe waits for has come in this step, and how much it takes. */
	static void Read(const TripRecipes::FRow& R, const FTripMoves& M, float DriftNow, int32 Chests, float& More, float& Needs)
	{
		const FName W = R.When;
		Needs = 1.f; More = 0.f;
		if (W == "Every") More = 1.f;
		else if (W == "Kills") { More = float(M.Kills); Needs = R.Amount; }
		else if (W == "Rams") { More = float(M.Rams); Needs = R.Amount; }
		else if (W == "Shaves") { More = float(M.Shaves); Needs = R.Amount; }
		else if (W == "Land") More = M.bLanded && M.Air >= R.Amount ? 1.f : 0.f;
		else if (W == "Flip") More = float(M.Flips);
		else if (W == "Drift") More = M.Drift >= R.Amount ? 1.f : 0.f;
		else if (W == "Drifting") More = DriftNow > .2f ? 1.f : 0.f;
		else if (W == "Boosting") More = M.bBoost ? 1.f : 0.f;
		else if (W == "Fast") More = M.Pace > .9f ? 1.f : 0.f;
		else if (W == "Hurt") More = M.Hurt >= R.Amount ? 1.f : 0.f;
		else if (W == "Chest") More = float(Chests);
		else if (W == "Circle") More = float(M.Circles);
		else if (W == "Level") More = float(M.Levels);
	}

	// ---------------------------------------------------------------- what happens

	static void Hold(const ARoadTrip& Trip, FSurfer& S, float Seconds, ESurferClip Clip)
	{
		if (S.bDead || S.Info->bBoss) return;
		S.StopUntil = FMath::Max(S.StopUntil, Trip.Crowd()->Clock() + Seconds); S.StopClip = Clip;
	}

	FTripPush::FRoll& Roll(const TripRecipes::FRow& R, const FVector2f& From, const FVector2f& Way, float Flat, float Share, float Pace = 2600.f, float Left = 1.f)
	{
		FTripPush::FRoll X;
		X.Of = R.Name; X.At = From; X.Way = Way; X.Pace = Pace; X.Left = Left; X.Wide = R.Metres * 100.f; X.Flat = Flat; X.Share = Share; X.Color = R.Color;
		return Push.Rolls.Add_GetRef(X);
	}
	FTripPush::FLater& Later(const TripRecipes::FRow& R, const FVector2f& At, float Wait, float Flat, float Share)
	{
		FTripPush::FLater X;
		X.Of = R.Name; X.At = At; X.Wait = Wait; X.Metres = R.Metres; X.Flat = Flat; X.Share = Share; X.Color = R.Color; X.bFalls = true;
		return Push.Laters.Add_GetRef(X);
	}

	void Cook(ARoadTrip& Trip, const TripRecipes::FRow& R, const FTripMoves& M, const FVector2f& Way)
	{
		const FName D = R.Do;
		ACrowd& Crowd = *Trip.Crowd();
		AFxField& Fx = *Trip.Fx();
		FTripMeta& Meta = Trip.Meta;
		const float Share = R.Power * TripRecipes::Power, Flat = Share * 100.f, Wide = R.Metres * 100.f;
		const FVector2f C = M.C;
		const FVector At = M.At;
		const auto Near = [&](const FVector2f& P, float Radius) { return Crowd.Gather(P, Radius); };

		if (D == "Ring") { Meta.Stunts.Bang(Trip, Meta, Floor(Trip, C, 40.f), R.Metres, Flat, Share, R.Name, R.Color, 800.f); for (int32 i = 1; i <= 3; ++i) Fx.Ring(At + FVector(0, 0, 20.f * i), Wide * i / 3.f, R.Color, .25f + .1f * i); }
		else if (D == "Ball") { FTripPush::FRoll& X = Roll(R, C + Way * 400.f, Way, Flat, Share, 3000.f, 1.6f); X.bSnow = true; X.Throw = 1300.f; }
		else if (D == "Fan") for (int32 i = 0; i < R.Times; ++i) Roll(R, C + Way * 300.f, Turned(Way, .2f * (i - (R.Times - 1) * .5f)), Flat, Share, 2900.f, .75f);
		else if (D == "Star") for (int32 i = 0; i < R.Times; ++i) Roll(R, C, Toward(i * UE_TWO_PI / R.Times), Flat, Share, 2400.f, .7f);
		else if (D == "Sides") for (int32 i = 0; i < R.Times; ++i) Roll(R, C + Way * (260.f * (i / 2) - 130.f * (R.Times / 2 - 1)), Beside(Way) * (i % 2 ? 1.f : -1.f), Flat, Share, 2200.f, .9f);
		else if (D == "Back") for (int32 i = 0; i < R.Times; ++i) Roll(R, C - Way * 300.f, Turned(-Way, .3f * (i - (R.Times - 1) * .5f)), Flat, Share, 2300.f, .8f).bWave = R.Times < 4;
		else if (D == "Rain")
		{
			const TArray<FSurfer*> Those = Near(C + Way * 900.f, 2600.f);
			for (int32 i = 0; i < R.Times; ++i)
			{
				const FVector2f To = Those.Num() ? Those[Dice.RandRange(0, Those.Num() - 1)]->Flat() : C + Toward(Dice.FRand() * UE_TWO_PI) * Dice.FRandRange(500.f, 1900.f);
				FTripPush::FLater& X = Later(R, To, .5f + .13f * i, Flat, Share);
				if (i % 3 == 0) X.Sound = R.Sound;
			}
		}
		else if (D == "March") for (int32 i = 0; i < R.Times; ++i) { FTripPush::FLater& X = Later(R, C + Way * (900.f + 620.f * i), .45f + .14f * i, Flat, Share); if (i % 2 == 0) X.Sound = R.Sound; }
		else if (D == "Tail" || D == "Moat")
		{
			for (int32 i = 0; i < R.Times; ++i)
			{
				FTripPush::FPool P;
				P.At = D == "Tail" ? C - Way * 350.f : C + Toward(i * UE_TWO_PI / R.Times) * Wide * 1.2f;
				P.Left = D == "Tail" ? 4.f : 6.f; P.Wide = D == "Tail" ? Wide : Wide * .55f; P.Flat = Flat * .25f; P.Share = Share * .25f; P.Chill = D == "Moat" ? .45f : 0.f; P.Burn = D == "Tail" ? FMath::Max(Flat * .5f, 14.f) : 0.f; P.Color = R.Color;
				Push.Pools.Add(P);
			}
		}
		else if (D == "Whirl" || D == "Halo")
		{
			FTripPush::FWhirl X;
			X.Of = R.Name; X.At = D == "Halo" ? C : C + Way * 1900.f; X.bFollow = D == "Halo"; X.Left = 1.8f; X.Wide = Wide; X.Pull = 1500.f; X.Metres = R.Metres * .55f; X.Flat = Flat; X.Share = Share; X.Color = R.Color;
			Push.Whirls.Add(X);
		}
		else if (D == "Dance" || D == "Freeze" || D == "Loud")
		{
			const ESurferClip Dances[] = { ESurferClip::DancePoint, ESurferClip::DanceSwim, ESurferClip::DanceTwist };
			const FVector2f Mid = D == "Loud" ? C + Way * Wide * .5f : C;
			for (FSurfer* S : Near(Mid, D == "Loud" ? Wide * .6f : Wide))
			{
				if (S->bDead || (D == "Loud" && FVector2f::DotProduct(S->Flat() - C, Way) < 0.f)) continue;
				Meta.Stunts.Hit(Trip, Meta, *S, Flat, Share, R.Name);
				if (D == "Freeze" && !S->bDead && !S->Info->bBoss) S->FrozenUntil = FMath::Max(S->FrozenUntil, Crowd.Clock() + 2.5);
				Hold(Trip, *S, D == "Freeze" ? 2.5f : 3.f, D == "Dance" ? Dances[FMath::Abs(S->Id) % 3] : D == "Loud" ? ESurferClip::Loud : ESurferClip::Idle);
			}
			for (int32 i = 1; i <= 4; ++i) Fx.Ring(Floor(Trip, D == "Loud" ? C + Way * (Wide * .22f * i) : C, 40.f), D == "Loud" ? 240.f * i : Wide * i * .25f, R.Color, .2f + .12f * i);
			if (D == "Dance") Fx.Confetti(At + FVector(0, 0, 260), 30);
		}
		else if (D == "Juggle" || D == "Sneeze")
		{
			for (FSurfer* S : Near(C, Wide))
			{
				if (S->bDead) continue;
				if (D == "Juggle") Meta.Stunts.Hit(Trip, Meta, *S, Flat, Share, R.Name);
				if (S->bDead) continue;
				if (Heavy(*S)) { if (D == "Sneeze") Meta.Stunts.Hit(Trip, Meta, *S, Flat, Share, R.Name); continue; }
				const FVector2f Off = (S->Flat() - C).GetSafeNormal();
				Crowd.KnockDown(*S, D == "Juggle" ? FVector(Off.X * 120.f, Off.Y * 120.f, 1650.f) : FVector(Off.X * 1100.f, Off.Y * 1100.f, 420.f));
				if (D == "Sneeze") Meta.Stunts.Hit(Trip, Meta, *S, Flat, Share, R.Name);
			}
			Fx.Ring(At, Wide, R.Color, .6f);
			if (D == "Juggle") Fx.LightBeam(At + FVector(0, 0, 60), At + FVector(0, 0, 1500), Wide * .5f, R.Color, .6f, .35f);
			else Fx.Puff(At - FVector(Way.X, Way.Y, 0.) * 220. + FVector(0, 0, 70), 320.f, R.Color, .7f, .6f, 2.f);
		}
		else if (D == "Wave")
		{
			Meta.Stunts.Lane(Trip, Meta, C, Way, Wide, 850.f, Flat, Share, R.Name, 1000.f);
			FTripPush::FRoll& X = Roll(R, C + Way * 300.f, Way, 0.f, 0.f, 2800.f, Wide / 2800.f); X.Wide = 850.f; X.bWave = true;
		}
		else if (D == "Coins") { Meta.Money.Burst(Trip, Floor(Trip, C + Way * 1300.f), R.Times, R.Metres); Fx.Burst(Floor(Trip, C + Way * 1300.f, 120.f), 20, 1.3f, R.Color, FLinearColor::White, .8f); }
		else if (D == "Snack") { Trip.HealCar(Trip.CarMax() * .06f * TripRecipes::Power); Meta.Stunts.Bang(Trip, Meta, Floor(Trip, C, 40.f), R.Metres, Flat, Share, R.Name, R.Color, 600.f); Fx.Burst(At + FVector(0, 0, 170), 18, 1.f, R.Color, FLinearColor::White, .7f); }
		else if (D == "Orbit")
		{
			FRound* X = Rounds.FindByPredicate([&R](const FRound& O) { return O.Of == R.Name; });
			if (!X) X = &Rounds.AddDefaulted_GetRef();
			X->Of = R.Name; X->Left = FMath::Max(R.Rest / TripRecipes::Pace * .8f, 1.1f); X->Wide = Wide; X->Flat = Flat; X->Share = Share; X->Many = R.Times; X->Color = R.Color;
		}
		else if (D == "Chain")
		{
			FJump X;
			X.Of = R.Name; X.At = At + FVector(0, 0, 90); X.Left = R.Times; X.Reach = Wide; X.Flat = Flat; X.Share = Share; X.Color = R.Color;
			Jumps.Add(X);
		}
		if (!R.Sound.IsNone()) Trip.Noise(R.Sound, At, .8f);
	}

	void StepRounds(ARoadTrip& Trip, const FTripMoves& M, float Dt)
	{
		for (int32 i = Rounds.Num() - 1; i >= 0; --i)
		{
			FRound& X = Rounds[i];
			X.Turn += Dt * 4.6f;
			for (auto It = X.Had.CreateIterator(); It; ++It) if ((It.Value() -= Dt) <= 0.f) It.RemoveCurrent();
			for (int32 k = 0; k < X.Many; ++k)
			{
				const FVector2f Out = Toward(X.Turn + k * UE_TWO_PI / X.Many), P = M.C + Out * X.Wide, Along = Beside(Out);
				Trip.Fx()->Band(Floor(Trip, P - Along * 190.f, 70.f), Floor(Trip, P + Along * 30.f, 70.f), FVector(Out.X, Out.Y, 0.), 170.f, X.Color, .75f);
				Trip.Fx()->Puff(Floor(Trip, P, 95.f), 105.f, X.Color, .12f, .95f);
				for (FSurfer* S : Trip.Crowd()->Gather(P, 260.f))
				{
					if (S->bDead || X.Had.Contains(S->Id)) continue;
					X.Had.Add(S->Id, .9f);
					Trip.Meta.Stunts.Hit(Trip, Trip.Meta, *S, X.Flat, X.Share, X.Of, FVector(Along.X * 700.f, Along.Y * 700.f, 380.f));
				}
			}
			if ((X.Left -= Dt) <= 0.f) Rounds.RemoveAt(i);
		}
	}

	void StepJumps(ARoadTrip& Trip, float Dt)
	{
		for (int32 i = Jumps.Num() - 1; i >= 0; --i)
		{
			FJump& X = Jumps[i];
			if ((X.Wait -= Dt) > 0.f) continue;
			X.Wait = .07f;
			FSurfer* Next = nullptr;
			float Best = FMath::Square(X.Reach);
			const FVector2f From(X.At.X, X.At.Y);
			for (FSurfer* S : Trip.Crowd()->Gather(From, X.Reach))
			{
				const float Far = FVector2f::DistSquared(S->Flat(), From);
				if (!S->bDead && !X.Had.Contains(S->Id) && Far < Best) { Best = Far; Next = S; }
			}
			if (Next)
			{
				const FVector To = Next->Pos + FVector(0, 0, 100);
				X.Had.Add(Next->Id);
				Trip.Fx()->LightBeam(X.At, To, 20.f, X.Color, 2.5f);
				Trip.Fx()->Burst(To, 5, .8f, X.Color, FLinearColor::White, .5f);
				X.At = To;
				Trip.Meta.Stunts.Hit(Trip, Trip.Meta, *Next, X.Flat, X.Share, X.Of);
				X.Reach = FMath::Min(X.Reach, 900.f); // the first one may be far away
			}
			if (!Next || --X.Left <= 0) Jumps.RemoveAt(i);
		}
	}

	// ---------------------------------------------------------------- the trip

	/** Also on a dare, a vacation or the trip of the day: knowing one makes no car stronger. */
	void Discover(ARoadTrip& Trip, const TripRecipes::FRow& R)
	{
		FTripBook& Book = FTripBook::Get();
		if (TripRecipes::Known(R.Name) || TripRecipes::Try == R.Name) return;
		Book.SetNote(Note(R.Name), 1.f);
		Book.SetNote("Scrap.News", Book.Note("Scrap.News") + 1.f);
		Trip.Meta.Count("Recipes", 1.f);
		FTripSave::Soon();
		Trip.Say(TEXT("New recipe: ") + R.Title + TEXT(". ") + R.What, true);
		Trip.Noise2D("LootEpic");
		Trip.Fx()->Confetti(Trip.Car()->GetActorLocation() + FVector(0, 0, 260), 50);
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (!TripRecipes::bOn || Dt <= 0.f || !Trip.Car() || !Trip.Crowd() || !Trip.Fx()) return;
		Did.Read(Trip, Dt);
		const FTripMoves& M = PretendTripMoves ? *PretendTripMoves : Did;
		const FVector2f Way = M.Way.IsNearlyZero() ? FVector2f(1.f, 0.f) : M.Way;
		CallLeft = FMath::Max(CallLeft - Dt, 0.f);
		DriftNow = Trip.Car()->GetState().bDrifting && !M.bAir ? DriftNow + Dt : 0.f;
		if ((NextLook -= Dt) <= 0.f)
		{
			NextLook = .5f;
			for (const TripRecipes::FRow& R : TripRecipes::All())
			{
				const bool bNow = TripRecipes::Cooks(Trip, R);
				if (!bNow) { States.Remove(R.Name); continue; }
				FState& S = States.FindOrAdd(R.Name);
				if (!S.bCooks) { S.bCooks = true; Discover(Trip, R); }
			}
		}
		const int32 ChestsNow = FMath::RoundToInt(Trip.Meta.Counts().FindRef("Chests")), Chests = ChestsWas < 0 ? 0 : FMath::Max(ChestsNow - ChestsWas, 0);
		ChestsWas = ChestsNow;
		Push.Step(Trip, Dt);
		StepRounds(Trip, M, Dt);
		StepJumps(Trip, Dt);
		for (TPair<FName, FState>& X : States)
		{
			const TripRecipes::FRow* R = TripRecipes::Find(X.Key);
			if (!R) continue;
			FState& S = X.Value;
			float More, Needs;
			Read(*R, M, DriftNow, Chests, More, Needs);
			S.Rest = FMath::Max(S.Rest - Dt * TripRecipes::Pace, 0.f);
			S.Sum = FMath::Min(S.Sum + More, Needs * 2.f);
			if (S.Sum < Needs || S.Rest > 0.f) { if (Needs <= 1.f) S.Sum = 0.f; continue; }
			S.Sum = 0.f; S.Rest = R->Rest;
			++TripRecipes::Went.FindOrAdd(R->Name);
			if (R->Rest >= 4.f || R->Amount > 1.f) { Call = R->Title + TEXT("!"); CallColor = FMath::Lerp(R->Color, FLinearColor::White, .25f); CallLeft = 1.8f; }
			Cook(Trip, *R, M, Way);
		}
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		for (const TPair<FName, FState>& X : States)
			Out.SetArrayField(X.Key.ToString(), { MakeShared<FJsonValueNumber>(X.Value.Rest), MakeShared<FJsonValueNumber>(X.Value.Sum) });
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		for (const TripRecipes::FRow& R : TripRecipes::All())
		{
			const TArray<TSharedPtr<FJsonValue>>* L = nullptr;
			if (!From.TryGetArrayField(R.Name.ToString(), L) || L->Num() < 2) continue;
			FState& S = States.FindOrAdd(R.Name);
			S.Rest = float((*L)[0]->AsNumber()); S.Sum = float((*L)[1]->AsNumber()); S.bCooks = true;
		}
	}

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		if (!TripRecipes::bShow || CallLeft <= 0.f || Call.IsEmpty()) return;
		const float Long = FMath::Min(float(Measure(Call, Font(EFont::ExtraBold, 23.f)).X), 400.f) + 34.f;
		const FVector2f At(W - 118.f - Long, H - 560.f);
		P.Fill(At, { Long, 40.f }, Ink.CopyWithNewOpacity(.78f), 11.f);
		P.Text(Call, At + FVector2f(17.f, 8.f), EFont::ExtraBold, Fit(Call, EFont::ExtraBold, 23, 400.f), CallColor);
	}
};

namespace { bool On(const ARoadTrip& Trip, FName Thing) { return FTripRecipes::Has(Trip, Thing); } }

FTripExtra& TheTripRecipes() { static FTripRecipes Only; return Only; }

namespace
{
	bool OnRoad(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowRecipePage(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnRoad(World); }

	FTunePageMaker RecipePage(TEXT("Survival recipes"), 50, [](FTunePage& P, UTunePanel& Panel)
	{
		using namespace TripRecipes;
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		P.Switch(TEXT("Recipes: two things that do something together"), "TripRecipes", [] { return bOn; }, [](bool b) { bOn = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How hard recipes hit"), TEXT("x"), "TripRecipePower", .1, 0, 5, 1, [] { return Power; }, [](double V) { Power = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How often recipes come"), TEXT("x"), "TripRecipePace", .1, .2, 5, 1, [] { return Pace; }, [](double V) { Pace = float(V); }).Starts(1).EveryCar();
		P.Switch(TEXT("Say on the screen what cooks"), "TripRecipeShow", [] { return bShow; }, [](bool b) { bShow = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Try the next recipe without its two things"), []
		{
			const int32 i = All().IndexOfByPredicate([](const FRow& R) { return R.Name == Try; });
			Try = All().IsValidIndex(i + 1) ? All()[i + 1].Name : FName();
		}, [] { const FRow* R = Find(Try); return R ? R->Title + TEXT(": ") + R->What : FString(TEXT("None")); }).Live();
		P.Action(TEXT("What has cooked in this trip"), [] { Went.Reset(); }, []
		{
			FString Out;
			for (const TPair<FName, int32>& X : Went) if (const FRow* R = Find(X.Key)) Out += (Out.IsEmpty() ? TEXT("") : TEXT(", ")) + R->Title + FString::Printf(TEXT(" %d"), X.Value);
			return Out.IsEmpty() ? FString(TEXT("Nothing yet")) : Out;
		}).Live().When(OnRoad);
		P.Action(TEXT("Know all recipes"), [] { for (const FRow& R : All()) FTripBook::Get().SetNote(Note(R.Name), 1.f); }, [] { return FString::Printf(TEXT("%d of %d"), Found(), All().Num()); }).Live();
		P.Action(TEXT("Forget all recipes"), [] { for (const FRow& R : All()) FTripBook::Get().SetNote(Note(R.Name), 0.f); }).Live();
	}, ShowRecipePage);
}
