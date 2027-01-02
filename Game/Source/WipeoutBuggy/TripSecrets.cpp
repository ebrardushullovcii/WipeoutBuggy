// One secret in every land, to be worked out while driving: something odd to see, something to do with the car, something that answers.
#include "TripSecrets.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "EndlessLand.h"
#include "FxField.h"
#include "GameModes.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripSave.h"
#include "SignKit.h"
#include "TripBook.h"
#include "TripExtras.h"
#include "TripGround.h"
#include "TripScenery.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"

namespace
{
	bool bSecretsOn = true;
	float GuideMetres = 220.f;

	enum class ESecretKind : uint8 { Buoys, Goose, Drift, BoostRow, Deck, Circle, Park, Slalom, Toys };

	struct FSecretDef
	{
		FName Name, Zone, Place, Sight, RewardKind, Reward, Sound;
		ESecretKind Kind = ESecretKind::Buoys;
		FString Title, DoneLine;
		FString Hints[4];
		float Need = 1.f;
	};

	TArray<FSecretDef> Defs;
	bool bDefsLoaded = false;

	ESecretKind ParseKind(const FString& Word)
	{
		if (Word == TEXT("Goose")) return ESecretKind::Goose;
		if (Word == TEXT("Drift")) return ESecretKind::Drift;
		if (Word == TEXT("BoostRow")) return ESecretKind::BoostRow;
		if (Word == TEXT("Deck")) return ESecretKind::Deck;
		if (Word == TEXT("Circle")) return ESecretKind::Circle;
		if (Word == TEXT("Park")) return ESecretKind::Park;
		if (Word == TEXT("Slalom")) return ESecretKind::Slalom;
		if (Word == TEXT("Toys")) return ESecretKind::Toys;
		return ESecretKind::Buoys;
	}

	const TArray<FSecretDef>& AllDefs()
	{
		if (bDefsLoaded) return Defs;
		Defs.Reset();
		TripTables::Read(TEXT("trip_secrets.csv"), [](const FDataRow& R)
		{
			FSecretDef D;
			D.Name = FName(*R.Cells[0]);
			D.Zone = R.Name("Zone");
			D.Title = R.Text("DisplayName");
			D.Place = R.Name("Place");
			D.Sight = R.Name("Sight");
			D.Kind = ParseKind(R.Text("Kind"));
			D.Need = FMath::Max(R.Num("Need"), 1.f);
			D.RewardKind = R.Name("RewardKind");
			D.Reward = R.Name("Reward");
			D.Sound = R.Name("Sound");
			D.Hints[0] = R.Text("Hint0");
			D.Hints[1] = R.Text("Hint1");
			D.Hints[2] = R.Text("Hint2");
			D.Hints[3] = R.Text("Hint3");
			D.DoneLine = R.Text("DoneLine");
			Defs.Add(MoveTemp(D));
		});
		bDefsLoaded = Defs.Num() > 0;
		return Defs;
	}

	const FSecretDef* FindDef(FName Zone)
	{
		for (const FSecretDef& D : AllDefs()) if (D.Zone == Zone) return &D;
		return nullptr;
	}

	FName NoteSolved(FName Zone) { return FName(*(TEXT("Secret.Done.") + Zone.ToString())); }
	FName NoteVisits(FName Zone) { return FName(*(TEXT("Secret.Seen.") + Zone.ToString())); }
	FName NoteLook(FName Look) { return FName(*(TEXT("Secret.Look.") + Look.ToString())); }

	bool ZoneSolved(FName Zone) { return FTripBook::Get().Note(NoteSolved(Zone)) > .5f; }
	int32 ZoneVisits(FName Zone)
	{
		const FTripBook& Book = FTripBook::Get();
		const int32 ByNote = FMath::RoundToInt(Book.Note(NoteVisits(Zone)));
		const int32 ByLand = FMath::RoundToInt(Book.Total(FName(*(TEXT("Land@") + Zone.ToString()))));
		return FMath::Max(ByNote, ByLand);
	}

	FString LandTitle(FName Zone)
	{
		static TMap<FName, FString> Names;
		if (Names.IsEmpty())
		{
			TripTables::Read(TEXT("trip_zones.csv"), [](const FDataRow& R)
			{
				Names.Add(FName(*R.Cells[0]), R.Text("DisplayName"));
			});
		}
		const FString* Found = Names.Find(Zone);
		return Found ? *Found : Zone.ToString();
	}

	FString LookTitle(FName Look)
	{
		if (Look == "DeckCaptain") return TEXT("Deck captain");
		if (Look == "RunwayLights") return TEXT("Runway lights");
		if (Look == "BrassCompass") return TEXT("Brass compass");
		if (Look == "GrandExplorer") return TEXT("Grand explorer");
		return Look.ToString();
	}

	FString LookDesc(FName Look)
	{
		if (Look == "DeckCaptain") return TEXT("Golden wake rings behind your wheels as you cruise");
		if (Look == "RunwayLights") return TEXT("Amber landing lights pulsing around your car at speed");
		if (Look == "BrassCompass") return TEXT("A brass pulse that points toward a nearby land secret");
		if (Look == "GrandExplorer") return TEXT("A bright star trail wherever you drive");
		return Look.ToString();
	}

	FString RewardLine(const FSecretDef& D)
	{
		if (D.RewardKind == "Look") return TEXT("Look: ") + LookTitle(D.Reward) + TEXT(". ") + LookDesc(D.Reward);
		return FTripBook::TitleOf(D.RewardKind, D.Reward);
	}

	/** Explicit literal count names so harness/trip_tables.py can verify every secret goal. */
	void CountZoneGoal(ARoadTrip& Trip, FName Zone)
	{
		if (Zone == "Coast") Trip.Upgrades().Count("SecretCoast", 1.f);
		else if (Zone == "Moon") Trip.Upgrades().Count("SecretMoon", 1.f);
		else if (Zone == "Redwater") Trip.Upgrades().Count("SecretRedwater", 1.f);
		else if (Zone == "Dam") Trip.Upgrades().Count("SecretDam", 1.f);
		else if (Zone == "Ship") Trip.Upgrades().Count("SecretShip", 1.f);
		else if (Zone == "Corn") Trip.Upgrades().Count("SecretCorn", 1.f);
		else if (Zone == "Airport") Trip.Upgrades().Count("SecretAirport", 1.f);
		else if (Zone == "Ski") Trip.Upgrades().Count("SecretSki", 1.f);
		else if (Zone == "Park") Trip.Upgrades().Count("SecretPark", 1.f);
		else if (Zone == "City") Trip.Upgrades().Count("SecretCity", 1.f);
		else if (Zone == "Nap") Trip.Upgrades().Count("SecretNap", 1.f);
	}

	FLinearColor ColorOf(ESecretKind Kind)
	{
		switch (Kind)
		{
		case ESecretKind::Buoys: return FLinearColor(.15f, .88f, 1.f);
		case ESecretKind::Goose: return FLinearColor(1.f, .82f, .18f);
		case ESecretKind::Drift: return FLinearColor(.18f, .92f, .85f);
		case ESecretKind::BoostRow: return FLinearColor(1.f, .9f, .1f);
		case ESecretKind::Deck: return FLinearColor(1.f, .68f, .18f);
		case ESecretKind::Circle: return FLinearColor(.35f, 1.f, .35f);
		case ESecretKind::Park: return FLinearColor(.2f, 1.f, .45f);
		case ESecretKind::Slalom: return FLinearColor(.3f, .78f, 1.f);
		case ESecretKind::Toys: return FLinearColor(1.f, .35f, .65f);
		}
		return FLinearColor(1.f, .85f, .2f);
	}

	FString IconOf(FName Zone)
	{
		if (Zone == "Coast") return TEXT("tower-lighthouse");
		if (Zone == "Moon") return TEXT("enemy-boss-big-brenda");
		if (Zone == "Redwater") return TEXT("tornado-drift");
		if (Zone == "Dam") return TEXT("rubber-duck-army");
		if (Zone == "Ship") return TEXT("driver-captain-crumbs");
		if (Zone == "Corn") return TEXT("ufo");
		if (Zone == "Airport") return TEXT("car-lost-luggage");
		if (Zone == "Ski") return TEXT("car-snow-cat");
		if (Zone == "Park") return TEXT("enemy-boss-rigged-rita");
		if (Zone == "City") return TEXT("enemy-boss-red-light-fred");
		if (Zone == "Nap") return TEXT("enemy-boss-lefty");
		return TEXT("star3d");
	}

	struct FSecretsPage : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { return { TEXT("All"), TEXT("Still hidden"), TEXT("Found") }; }
		virtual int32 Columns() const override { return 4; }

		virtual FString Verb(const FTripTile& Tile) const override
		{
			const FSecretDef* D = FindDef(Tile.Name);
			if (!D || !ZoneSolved(D->Zone) || D->RewardKind != "Look") return FString();
			return FTripBook::Get().Note(NoteLook(D->Reward)) > .5f ? TEXT("Take off") : TEXT("Wear look");
		}

		virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) override
		{
			const FSecretDef* D = FindDef(Tile.Name);
			if (!D || !ZoneSolved(D->Zone) || D->RewardKind != "Look") return false;
			FTripBook& Book = FTripBook::Get();
			const bool bOn = Book.Note(NoteLook(D->Reward)) > .5f;
			Book.SetNote(NoteLook(D->Reward), bOn ? 0.f : 1.f);
			return true;
		}

		virtual TArray<FTripTile> Tiles(int32 Filter) const override
		{
			TArray<FTripTile> Out;
			const FTripBook& Book = FTripBook::Get();
			for (const FSecretDef& D : AllDefs())
			{
				const bool bDone = ZoneSolved(D.Zone);
				if (Filter == 1 && bDone) continue;
				if (Filter == 2 && !bDone) continue;
				const int32 Seen = ZoneVisits(D.Zone);
				const int32 Tier = FMath::Clamp(Seen, 0, 3);
				FTripTile T;
				T.Name = D.Zone;
				T.Icon = IconOf(D.Zone);
				T.Color = ColorOf(D.Kind);
				T.bOpen = bDone;
				T.bHidden = false;
				T.Most = 3;
				T.Level = bDone ? 3 : Tier;
				if (bDone)
				{
					T.Title = LandTitle(D.Zone) + TEXT(": ") + D.Title;
					T.What = D.DoneLine + TEXT(". Opened: ") + RewardLine(D);
					const bool bWorn = D.RewardKind == "Look" && Book.Note(NoteLook(D.Reward)) > .5f;
					T.bPicked = bWorn;
					T.Note = bWorn ? TEXT("Worn") : TEXT("Found");
				}
				else
				{
					T.Title = LandTitle(D.Zone);
					T.What = D.Hints[Tier];
					if (Seen > 0) T.Note = FString::Printf(TEXT("Hint %d/3"), Tier);
					else T.Note = TEXT("Unvisited");
					T.How = Seen >= 3 ? TEXT("Drive there and follow the clue") : TEXT("Visit this land again for a clearer clue");
					T.Now = float(Tier);
					T.Need = 3.f;
				}
				Out.Add(T);
			}
			return Out;
		}

		virtual FString Line() const override
		{
			int32 Found = 0;
			const auto& All = AllDefs();
			for (const FSecretDef& D : All) Found += ZoneSolved(D.Zone);
			return FString::Printf(TEXT("%d of %d secrets found. Hints grow clearer with every trip to a land"), Found, All.Num());
		}
	};
}

struct FTripSecrets : FTripExtra
{
	FName Zone;
	int32 ZoneIdx = INDEX_NONE;
	const FSecretDef* Active = nullptr;
	FVector Anchor = FVector::ZeroVector;
	TArray<FVector> Points;
	float AnchorYaw = 0.f;
	int32 StepIdx = 0, ToysWere = 0;
	float Meter = 0.f, Timer = 0.f, LastAngle = 0.f, WarnWait = 0.f, RingWait = 0.f, LookWait = 0.f, BellWait = 0.f;
	bool bHasAngle = false, bSolvedHere = false, bWasBoosting = false;
	TSet<FName> SeenThisTrip;
	FSecretsPage SecretsPage;

	virtual FName Name() const override { return "Secrets"; }

	TSharedPtr<const FEndlessLand> BuiltFor; // held, so that a new land never gets the same address
	void ResetActive()
	{
		Zone = NAME_None; ZoneIdx = INDEX_NONE; Active = nullptr;
		Anchor = FVector::ZeroVector; Points.Reset(); AnchorYaw = 0.f;
		StepIdx = 0; ToysWere = 0; Meter = 0.f; Timer = 0.f; LastAngle = 0.f;
		WarnWait = 0.f; RingWait = 0.f; bHasAngle = false; bSolvedHere = false;
	}

	virtual void Start(ARoadTrip& Trip) override
	{
		ResetActive();
		SeenThisTrip.Reset();
		LookWait = 0.f; BellWait = 0.f; bWasBoosting = false;
		SetupForCurrentLand(Trip, true);
	}

	virtual void Leave() override
	{
		ResetActive();
		SeenThisTrip.Reset();
		LookWait = 0.f; BellWait = 0.f; bWasBoosting = false;
	}

	static FVector SnapPoint(const ARoadTrip& Trip, const FVector2D& XY)
	{
		FVector Out(XY.X, XY.Y, Trip.FloorAt(FVector2f(float(XY.X), float(XY.Y))));
		if (Trip.Ground) Trip.Ground->PushOut(Out, 500.f);
		Out.Z = Trip.FloorAt(FVector2f(float(Out.X), float(Out.Y)));
		return Out;
	}

	void TeleportCar(ARoadTrip& Trip)
	{
		if (!Active || Points.IsEmpty() || !Trip.Car() || !Trip.Ground) return;
		const FVector Goal = TargetPoint();
		const FVector2D From = FVector2D(Goal.X, Goal.Y) - FVector2D(1., 0.).GetRotated(AnchorYaw) * 2800.;
		const FVector Where(From.X, From.Y, double(Trip.FloorAt(FVector2f(float(From.X), float(From.Y)))) + 145.);
		Trip.Ground->PrepareLanding(Where);
		const FVector2D Dir = (FVector2D(Goal.X, Goal.Y) - From).GetSafeNormal();
		Trip.Car()->PlaceAt(Where, FVector(Dir.X, Dir.Y, 0.));
	}

	bool FindAnchor(ARoadTrip& Trip, const FSecretDef& D, FVector2D& OutXY, float& OutYaw) const
	{
		if (!Trip.Land || !Trip.Ground || !Trip.Car()) return false;
		const FLandScenery& Sc = Trip.Ground->Scenery();
		const int32 MainZone = Trip.Land->MainLand();
		const FVector Car = Trip.Car()->GetActorLocation();
		const FVector2D CarXY(Car.X, Car.Y);
		const FIntPoint HomeTile(FMath::FloorToInt32(Car.X / FLandScenery::Tile), FMath::FloorToInt32(Car.Y / FLandScenery::Tile));

		// 1) Look for an existing place from data/trip_places.csv matching D.Place near where the car enters the land.
		int32 WantPlace = INDEX_NONE;
		for (int32 i = 0; i < Sc.Places().Num(); ++i)
			if (Sc.Places()[i].Zone == MainZone && Sc.Places()[i].Name == D.Place) { WantPlace = i; break; }

		bool bFound = false;
		double BestScore = 1e18;
		if (WantPlace != INDEX_NONE)
		{
			// A secret made of a place's own things can't do without it, so that one may be further away.
			const bool bNeeds = D.Kind == ESecretKind::Toys;
			for (int32 R = 0; R <= (bNeeds ? 40 : 12); ++R)
			{
				for (int32 Y = -R; Y <= R; ++Y) for (int32 X = -R; X <= R; ++X)
				{
					if (FMath::Max(FMath::Abs(X), FMath::Abs(Y)) != R) continue;
					int32 Set = 0; FVector2D Mid(0., 0.); float Yaw = 0.f;
					if (!Sc.PlaceOn(HomeTile + FIntPoint(X, Y), TripSettings::Scenery, Set, Mid, Yaw) || Set != WantPlace) continue;
					const double Dist = FVector2D::Distance(CarXY, Mid);
					if (Dist < (bNeeds ? 6000. : 14000.) || (!bNeeds && Dist > 48000.)) continue;
					const double Score = FMath::Abs(Dist - 26000.);
					if (Score < BestScore) { BestScore = Score; OutXY = Mid; OutYaw = Yaw; bFound = true; }
				}
				if (bFound && (BestScore < 8000. || R > 12)) return true;
			}
			if (bFound) return true;
		}

		// 2) Fallback: nearest existing sight from data/trip_scenery.csv in this land, offset cleanly outside its yard.
		const double PatchSize = FEndlessLand::ZoneSize * 100.;
		const FIntPoint HomePatch(FMath::FloorToInt32(Car.X / PatchSize), FMath::FloorToInt32(Car.Y / PatchSize));
		for (int32 R = 0; R <= 3; ++R)
		{
			for (int32 Y = -R; Y <= R; ++Y) for (int32 X = -R; X <= R; ++X)
			{
				if (FMath::Max(FMath::Abs(X), FMath::Abs(Y)) != R) continue;
				FLandThing Thing;
				if (!Sc.Sight(HomePatch + FIntPoint(X, Y), Thing)) continue;
				if (Trip.Land->ZoneOf(HomePatch + FIntPoint(X, Y)) != MainZone) continue;
				const FLandModel& M = Sc.Models()[Thing.Model];
				const FVector2D SightXY(Thing.At.X, Thing.At.Y);
				FVector2D Dir = CarXY - SightXY;
				Dir = Dir.IsNearlyZero() ? FVector2D(1., 0.) : Dir.GetSafeNormal();
				const double Offset = double(Sc.YardOf(M)) + 1600.;
				const FVector2D Cand = SightXY + Dir * Offset;
				const double Dist = FVector2D::Distance(CarXY, Cand);
				const double Score = (M.Name == D.Sight ? 0. : 4000.) + FMath::Abs(Dist - 26000.);
				if (Score < BestScore) { BestScore = Score; OutXY = Cand; OutYaw = float(FMath::RadiansToDegrees(FMath::Atan2(Dir.X, -Dir.Y))); bFound = true; } // along its yard, never into it
			}
		}
		if (bFound) return true;

		// 3) Guaranteed deterministic placement ahead of car if a seed has no matching sight nearby.
		const FVector2f Forward = (Trip.Ahead(15.f) - Trip.Ahead(0.f)).GetSafeNormal();
		const FVector2D Fwd = Forward.IsNearlyZero() ? FVector2D(1., 0.) : FVector2D(Forward.X, Forward.Y);
		OutXY = CarXY + Fwd * 25000.;
		OutYaw = float(FMath::RadiansToDegrees(FMath::Atan2(Fwd.Y, Fwd.X)));
		return true;
	}

	void BuildPoints(ARoadTrip& Trip, const FSecretDef& D, const FVector2D& Mid, float Yaw)
	{
		Points.Reset();
		const FVector2D Fwd = FVector2D(1., 0.).GetRotated(Yaw);
		const FVector2D Side(-Fwd.Y, Fwd.X);
		Anchor = SnapPoint(Trip, Mid);
		AnchorYaw = Yaw;

		switch (D.Kind)
		{
		case ESecretKind::Buoys:
			for (int32 i = 0; i < 3; ++i)
			{
				const double A = FMath::DegreesToRadians(double(Yaw) + i * 120.);
				Points.Add(SnapPoint(Trip, Mid + FVector2D(FMath::Cos(A), FMath::Sin(A)) * 5600.));
			}
			break;
		case ESecretKind::Goose:
			// P[0] = landing pad (anchor), P[1] = lost golden goose 115 m away to the side.
			Points.Add(Anchor);
			Points.Add(SnapPoint(Trip, Mid + Side * 11500.));
			break;
		case ESecretKind::Drift:
		case ESecretKind::Circle:
		case ESecretKind::Toys:
			Points.Add(Anchor);
			break;
		case ESecretKind::BoostRow:
		{
			const double Lat[4] = { 0., 800., -800., 0. };
			for (int32 i = 0; i < 4; ++i) Points.Add(SnapPoint(Trip, Mid + Fwd * (i * 4200.) + Side * Lat[i]));
			break;
		}
		case ESecretKind::Deck:
			// P[0] buffet stop, P[1] lifeboat reverse bay, P[2] bridge boost.
			Points.Add(SnapPoint(Trip, Mid + Side * 5200.));
			Points.Add(SnapPoint(Trip, Mid + Fwd * 5200.));
			Points.Add(SnapPoint(Trip, Mid - Side * 5200.));
			break;
		case ESecretKind::Park:
			// P[0] parking bay, P[1] lit ticket gate 75 m ahead.
			Points.Add(Anchor);
			Points.Add(SnapPoint(Trip, Mid + Fwd * 7500.));
			break;
		case ESecretKind::Slalom:
		{
			const double Lat[4] = { -1600., 1600., -1600., 0. };
			for (int32 i = 0; i < 4; ++i) Points.Add(SnapPoint(Trip, Mid + Fwd * (i * 5200.) + Side * Lat[i]));
			break;
		}
		}
	}

	void SetupForCurrentLand(ARoadTrip& Trip, bool bCountVisit)
	{
		if (!Trip.Land) return;
		const TArray<FLandZone>& Zones = Trip.Land->AllZones();
		const int32 Main = Trip.Land->MainLand();
		if (!Zones.IsValidIndex(Main)) return;
		const FName NewZone = Zones[Main].Name;
		if (bCountVisit && !SeenThisTrip.Contains(NewZone))
		{
			SeenThisTrip.Add(NewZone);
			FTripBook& Book = FTripBook::Get();
			Book.SetNote(NoteVisits(NewZone), Book.Note(NoteVisits(NewZone)) + 1.f);
		}
		if (Zone == NewZone && Active != nullptr && BuiltFor == Trip.Land) return; // the next stretch may be the same kind of land, but it is another one
		ResetActive();
		BuiltFor = Trip.Land;
		Zone = NewZone;
		ZoneIdx = Main;
		Active = FindDef(Zone);
		if (!Active) return;
		FVector2D Mid(0., 0.); float Yaw = 0.f;
		if (FindAnchor(Trip, *Active, Mid, Yaw)) BuildPoints(Trip, *Active, Mid, Yaw);
		bSolvedHere = false;
	}

	void Solve(ARoadTrip& Trip)
	{
		if (!Active || bSolvedHere) return;
		bSolvedHere = true;
		const FSecretDef& D = *Active;
		FTripBook& Book = FTripBook::Get();
		const bool bFirstTime = !ZoneSolved(D.Zone);
		if (bFirstTime)
		{
			Book.SetNote(NoteSolved(D.Zone), 1.f);
			Trip.Upgrades().Count("Secrets", 1.f);
			FTripSave::Soon();
		}
		CountZoneGoal(Trip, D.Zone);

		// Celebration: answer in sound, light, confetti, boost, and a golden chest or card right away.
		const FVector Car = Trip.Car() ? Trip.Car()->GetActorLocation() : Anchor;
		if (Trip.Fx())
		{
			Trip.Fx()->Ring(Car + FVector(0., 0., 50.), 2600.f, FLinearColor(1.f, .86f, .2f), .9f);
			Trip.Fx()->Confetti(Car + FVector(0., 0., 260.), 48);
		}
		if (Trip.Car()) Trip.Car()->AddBoost(1.f);
		if (Trip.Loot())
		{
			const FVector2f DropXY = Trip.Ahead(18.f);
			Trip.Loot()->DropGold(FVector(double(DropXY.X), double(DropXY.Y), double(Trip.FloorAt(DropXY))));
		}
		if (!D.Sound.IsNone()) Trip.Noise2D(D.Sound);
		Trip.Noise2D("LootEpic");
		Trip.Say(D.Title + TEXT("   /   ") + (bFirstTime ? RewardLine(D) : D.DoneLine), true);
	}

	void StepLooksAndPerks(ARoadTrip& Trip, float Dt)
	{
		if (!Trip.Car() || !Trip.Fx()) return;
		const FVector Car = Trip.Car()->GetActorLocation();
		const FBuggyState& State = Trip.Car()->GetState();
		const FTripBook& Book = FTripBook::Get();

		// BuoyBell souvenir: ringing brass shockwave when boost begins.
		BellWait = FMath::Max(0.f, BellWait - Dt);
		if (State.bBoosting && !bWasBoosting && BellWait <= 0.f && Trip.Upgrades().Souvenir("BuoyBell") > 0)
		{
			BellWait = 4.f;
			Trip.Fx()->Ring(Car + FVector(0., 0., 40.), 1400.f, FLinearColor(1.f, .82f, .2f), .45f);
			Trip.Noise2D("TripSecretStep");
			if (Trip.Crowd()) Trip.Blast(14.f, 45.f + 12.f * Trip.Wave());
		}
		bWasBoosting = State.bBoosting;

		// Visual-only Looks toggled on the Secrets page.
		if ((LookWait -= Dt) > 0.f) return;
		LookWait = .35f;
		if (Book.Note(NoteLook("DeckCaptain")) > .5f && float(State.Velocity.Size2D()) > 600.f)
			Trip.Fx()->Ring(Car + FVector(0., 0., 25.), 420.f, FLinearColor(1.f, .82f, .25f), .35f);
		if (Book.Note(NoteLook("RunwayLights")) > .5f && (float(State.Velocity.Size2D()) > 1800.f || State.GroundedWheels == 0))
			Trip.Fx()->Disc(Car + FVector(0., 0., 20.), 520.f, FLinearColor(1.f, .58f, .08f), .24f);
		if (Book.IsOpen("Look", "GrandExplorer") && float(State.Velocity.Size2D()) > 400.f)
			Trip.Fx()->Burst(Car - State.Velocity.GetSafeNormal2D() * 260. + FVector(0., 0., 50.), 3, .55f, FLinearColor(1.f, .86f, .2f), FLinearColor::White, .35f);
		if (Book.IsOpen("Look", "BrassCompass") && Active && !bSolvedHere && Points.Num() > 0)
		{
			const FVector Goal = TargetPoint();
			if (FVector::Dist2D(Car, Goal) < GuideMetres * 150.f)
			{
				const FVector Dir = (Goal - Car).GetSafeNormal2D();
				Trip.Fx()->Beam(Car + Dir * 400. + FVector(0., 0., 60.), Car + Dir * 1100. + FVector(0., 0., 60.), 45.f, FLinearColor(1.f, .82f, .25f), .35f);
			}
		}
	}

	FVector TargetPoint() const
	{
		if (!Active || Points.IsEmpty()) return Anchor;
		switch (Active->Kind)
		{
		case ESecretKind::Buoys:
		case ESecretKind::BoostRow:
		case ESecretKind::Deck:
		case ESecretKind::Slalom:
			return Points[FMath::Clamp(StepIdx, 0, Points.Num() - 1)];
		case ESecretKind::Goose:
			return StepIdx == 0 && Points.Num() > 1 ? Points[1] : Points[0];
		case ESecretKind::Park:
			return StepIdx == 0 ? Points[0] : (Points.Num() > 1 ? Points[1] : Points[0]);
		case ESecretKind::Drift:
		case ESecretKind::Circle:
		case ESecretKind::Toys:
			return Points[0];
		}
		return Anchor;
	}

	void DrawWorld(ARoadTrip& Trip, float Dt)
	{
		if (!Active || bSolvedHere || !Trip.Fx() || !Trip.Car() || Points.IsEmpty()) return;
		const FVector Car = Trip.Car()->GetActorLocation();
		const float MaxDist = GuideMetres * 100.f;
		if (FVector::Dist2D(Car, Anchor) > MaxDist && FVector::Dist2D(Car, TargetPoint()) > MaxDist) return;

		const float Clock = float(Trip.Crowd() ? Trip.Crowd()->Clock() : Trip.News.RoundSeconds);
		const float Beat = .5f + .5f * FMath::Sin(Clock * 5.f);
		const FLinearColor Base = ColorOf(Active->Kind);
		const FLinearColor Gold(1.f, .86f, .18f);

		if ((RingWait -= Dt) <= 0.f)
		{
			RingWait = .9f;
			Trip.Fx()->Ring(TargetPoint() + FVector(0., 0., 40.), 1100.f, Gold, .85f);
		}

		for (int32 i = 0; i < Points.Num(); ++i)
		{
			const FVector At = Points[i] + FVector(0., 0., 35.);
			bool bFocus = false;
			if (Active->Kind == ESecretKind::Goose) bFocus = (StepIdx == 0 && i == 1) || (StepIdx == 1 && i == 0);
			else if (Active->Kind == ESecretKind::Park) bFocus = (StepIdx == 0 && i == 0) || (StepIdx == 1 && i == 1);
			else if (Active->Kind == ESecretKind::Drift || Active->Kind == ESecretKind::Circle || Active->Kind == ESecretKind::Toys) bFocus = true;
			else bFocus = (i == StepIdx);

			const FLinearColor Col = bFocus ? Gold : Base;
			const float Radius = Active->Kind == ESecretKind::Drift ? 2600.f : Active->Kind == ESecretKind::Circle || Active->Kind == ESecretKind::Toys ? 2200.f : Active->Kind == ESecretKind::Park && i == 0 ? 900.f : 1100.f;
			Trip.Fx()->Disc(At, Radius, Col, bFocus ? .24f + .1f * Beat : .12f);
			Trip.Fx()->Beam(At, At + FVector(0., 0., bFocus ? 3400. : 1800.), bFocus ? 140.f + 35.f * Beat : 70.f, Col, bFocus ? .58f : .22f);
		}
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (!bSecretsOn || !Trip.Car() || !Trip.Land) return;
		SetupForCurrentLand(Trip, true);
		StepLooksAndPerks(Trip, Dt);
		if (!Active || bSolvedHere || Points.IsEmpty()) return;

		const FVector Car = Trip.Car()->GetActorLocation();
		const FBuggyState& State = Trip.Car()->GetState();
		const auto Near = [&](const FVector& Pt, float Metres) { return FVector::Dist2D(Car, Pt) < double(Metres) * 100.; };
		WarnWait = FMath::Max(0.f, WarnWait - Dt);

		switch (Active->Kind)
		{
		case ESecretKind::Buoys:
		{
			if (StepIdx > 0)
			{
				Timer += Dt;
				if (Timer > 45.f) { StepIdx = 0; Timer = 0.f; Trip.Noise2D("TripSecretOff"); }
			}
			// Wrong buoy resets order so random wandering can't brute-force it.
			for (int32 j = StepIdx + 1; j < Points.Num(); ++j)
			{
				if (Near(Points[j], 11.f))
				{
					if (StepIdx > 0 || WarnWait <= 0.f) { StepIdx = 0; Timer = 0.f; WarnWait = 1.5f; Trip.Noise2D("TripSecretOff"); }
					break;
				}
			}
			if (StepIdx < Points.Num() && Near(Points[StepIdx], 11.f))
			{
				if (Trip.Fx()) Trip.Fx()->Ring(Points[StepIdx], 1300.f, FLinearColor(1.f, .86f, .18f), .5f);
				Trip.Noise2D("TripSecretStep");
				++StepIdx;
				if (StepIdx == 1) Timer = 0.f;
				if (StepIdx >= Points.Num()) Solve(Trip);
			}
			break;
		}
		case ESecretKind::Goose:
		{
			if (Points.Num() < 2) break;
			if (StepIdx == 0)
			{
				if (Near(Points[1], 14.f) && float(State.Velocity.Size2D()) < 1600.f)
				{
					Meter += Dt;
					if (Meter >= 1.f)
					{
						StepIdx = 1; Meter = 0.f;
						Trip.Noise2D("GooseHonk");
						if (Trip.Fx()) Trip.Fx()->Ring(Points[1], 1400.f, FLinearColor(1.f, .85f, .2f), .6f);
					}
				}
				else Meter = FMath::Max(0.f, Meter - Dt * .5f);
			}
			else
			{
				const double Dist = FVector::Dist2D(Car, Points[1]);
				if (Dist < 4800.)
				{
					const FVector2D ToCar(Car.X - Points[1].X, Car.Y - Points[1].Y);
					if (Dist > 600.)
					{
						const FVector2D StepXY = ToCar.GetSafeNormal() * (1350. * double(Dt));
						const FVector2f NextXY(float(Points[1].X + StepXY.X), float(Points[1].Y + StepXY.Y));
						Points[1] = FVector(double(NextXY.X), double(NextXY.Y), double(Trip.FloorAt(NextXY)));
					}
				}
				else if (WarnWait <= 0.f)
				{
					WarnWait = 3.5f;
					Trip.Noise2D("GooseHonk");
				}
				if (FVector::Dist2D(Points[1], Points[0]) < 1400.) Solve(Trip);
			}
			break;
		}
		case ESecretKind::Drift:
		{
			if (Near(Points[0], 26.f) && State.bDrifting && State.GroundedWheels > 0)
			{
				const int32 Was = FMath::FloorToInt(Meter / 1.5f);
				Meter += Dt;
				const int32 Now = FMath::FloorToInt(Meter / 1.5f);
				if (Now > Was)
				{
					StepIdx = FMath::Min(Now, 3);
					Trip.Noise2D("Slide");
					if (Trip.Fx()) Trip.Fx()->Ring(Points[0], 2400.f, FLinearColor(.18f, .92f, .85f), .55f);
				}
				if (Meter >= Active->Need) Solve(Trip);
			}
			else if (!Near(Points[0], 34.f))
			{
				Meter = FMath::Max(0.f, Meter - Dt * .25f);
				StepIdx = FMath::FloorToInt(Meter / 1.5f);
			}
			break;
		}
		case ESecretKind::BoostRow:
		{
			if (StepIdx > 0)
			{
				Timer += Dt;
				if (Timer > 60.f) { StepIdx = 0; Timer = 0.f; Trip.Noise2D("TripSecretOff"); }
			}
			if (StepIdx < Points.Num() && Near(Points[StepIdx], 13.f))
			{
				if (StepIdx == 0 || State.bBoosting || float(State.Velocity.Size2D()) > 1500.f)
				{
					if (Trip.Fx()) Trip.Fx()->Ring(Points[StepIdx], 1300.f, FLinearColor(1.f, .9f, .1f), .45f);
					Trip.Noise2D("DuckHop");
					Trip.Car()->AddBoost(StepIdx == 0 ? .6f : .45f);
					++StepIdx;
					if (StepIdx == 1) Timer = 0.f;
					if (StepIdx >= Points.Num()) Solve(Trip);
				}
				else if (WarnWait <= 0.f)
				{
					WarnWait = 1.2f;
					Trip.Noise2D("DuckHop");
				}
			}
			break;
		}
		case ESecretKind::Deck:
		{
			if (Points.Num() < 3) break;
			if (StepIdx == 0)
			{
				if (Near(Points[0], 12.f) && float(State.Velocity.Size2D()) < 500.f)
				{
					Meter += Dt;
					if (Meter >= 1.5f)
					{
						StepIdx = 1; Meter = 0.f; Timer = 0.f;
						Trip.Noise2D("TripSecretStep");
						if (Trip.Fx()) Trip.Fx()->Ring(Points[0], 1400.f, FLinearColor(1.f, .75f, .2f), .55f);
					}
				}
				else Meter = 0.f;
			}
			else if (StepIdx == 1)
			{
				Timer += Dt;
				if (Timer > 45.f) { StepIdx = 0; Timer = 0.f; Meter = 0.f; Trip.Noise2D("TripSecretOff"); break; }
				const double BackSpeed = FVector::DotProduct(State.Velocity, Trip.Car()->GetActorForwardVector());
				if (Near(Points[1], 14.f) && BackSpeed < -150.)
				{
					Meter += Dt;
					if (Meter >= .5f)
					{
						StepIdx = 2; Timer = 0.f; Meter = 0.f;
						Trip.Noise2D("TripSecretStep");
						Trip.Car()->AddBoost(.45f);
						if (Trip.Fx()) Trip.Fx()->Ring(Points[1], 1500.f, FLinearColor(1.f, .75f, .2f), .55f);
					}
				}
				else Meter = FMath::Max(0.f, Meter - Dt * .5f);
			}
			else if (StepIdx == 2)
			{
				Timer += Dt;
				if (Timer > 45.f) { StepIdx = 0; Timer = 0.f; Trip.Noise2D("TripSecretOff"); break; }
				if (Near(Points[2], 13.f) && State.bBoosting) Solve(Trip);
			}
			break;
		}
		case ESecretKind::Toys:
		{
			// One thing of this place after the other, without a break.
			const int32 Used = Trip.Toys.Used;
			if (Near(Points[0], Active->Zone == "City" ? 44.f : 26.f) && Used > ToysWere)
			{
				StepIdx += Used - ToysWere; Timer = 0.f;
				Trip.Say(FString::Printf(TEXT("%s   /   %d of %d"), *Active->Title, FMath::Min(StepIdx, int32(Active->Need)), int32(Active->Need)));
				Trip.Noise2D("Trick");
				if (StepIdx >= int32(Active->Need)) Solve(Trip);
			}
			else if (StepIdx > 0 && (Timer += Dt) > 8.f) { StepIdx = 0; Timer = 0.f; Trip.Noise2D("Denied"); }
			ToysWere = Used;
			break;
		}
		case ESecretKind::Circle:
		{
			const double Dist = FVector::Dist2D(Car, Points[0]);
			if (Dist >= 700. && Dist <= 3400.)
			{
				const float Angle = float(FMath::Atan2(Car.Y - Points[0].Y, Car.X - Points[0].X));
				if (bHasAngle)
				{
					float Delta = Angle - LastAngle;
					while (Delta > UE_PI) Delta -= 2.f * UE_PI;
					while (Delta < -UE_PI) Delta += 2.f * UE_PI;
					const int32 Was = FMath::FloorToInt(FMath::Abs(Meter) / UE_PI);
					Meter += Delta;
					const int32 Now = FMath::FloorToInt(FMath::Abs(Meter) / UE_PI);
					if (Now > Was)
					{
						StepIdx = Now;
						Trip.Noise2D("TripSecretStep");
						if (Trip.Fx()) Trip.Fx()->Ring(Points[0], 2200.f, FLinearColor(.35f, 1.f, .35f), .5f);
					}
					if (FMath::Abs(Meter) >= Active->Need * 2.f * UE_PI) Solve(Trip);
				}
				LastAngle = Angle;
				bHasAngle = true;
			}
			else if (Dist > 4000.)
			{
				Meter = 0.f; StepIdx = 0; bHasAngle = false;
			}
			break;
		}
		case ESecretKind::Park:
		{
			if (Points.Num() < 2) break;
			if (StepIdx == 0)
			{
				if (Near(Points[0], 9.f) && float(State.Velocity.Size2D()) < 300.f)
				{
					Meter += Dt;
					if (Meter >= Active->Need)
					{
						StepIdx = 1; Timer = 25.f; Meter = 0.f;
						Trip.Noise2D("TripSecretStep");
						Trip.Car()->AddBoost(.35f);
						if (Trip.Fx()) Trip.Fx()->Ring(Points[0], 1200.f, FLinearColor(.2f, 1.f, .45f), .55f);
					}
				}
				else Meter = 0.f;
			}
			else
			{
				Timer -= Dt;
				if (Near(Points[1], 11.f)) Solve(Trip);
				else if (Timer <= 0.f) { StepIdx = 0; Timer = 0.f; Trip.Noise2D("TripSecretOff"); }
			}
			break;
		}
		case ESecretKind::Slalom:
		{
			if (StepIdx > 0)
			{
				Timer += Dt;
				if (Timer > 50.f) { StepIdx = 0; Timer = 0.f; Trip.Noise2D("TripSecretOff"); }
			}
			if (StepIdx < 3 && StepIdx < Points.Num() && Near(Points[StepIdx], 11.f))
			{
				if (Trip.Fx()) Trip.Fx()->Ring(Points[StepIdx], 1200.f, FLinearColor(.3f, .78f, 1.f), .45f);
				Trip.Noise2D("KickerScore");
				Trip.Car()->AddBoost(.25f);
				++StepIdx;
				if (StepIdx == 1) Timer = 0.f;
			}
			else if (StepIdx == 3 && Points.Num() >= 4 && Near(Points[3], 13.f))
			{
				if (State.bBoosting || State.GroundedWheels == 0) Solve(Trip);
				else if (WarnWait <= 0.f) { WarnWait = 1.2f; Trip.Noise2D("TripSecretOff"); }
			}
			break;
		}
		}

		DrawWorld(Trip, Dt);
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		if (Trip.Meta.Rule("SluiceRush")) Put("BoostRefill", .25f);
		if (Trip.Meta.Rule("BlackDiamond")) Put("TopSpeed", .1f);
		if (Trip.Meta.Rule("TouristTrap")) Put("Crowd", .25f);
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		if (!Active) return;
		Out.SetStringField(TEXT("zone"), Zone.ToString());
		Out.SetNumberField(TEXT("step"), StepIdx);
		Out.SetNumberField(TEXT("meter"), Meter);
		Out.SetNumberField(TEXT("timer"), Timer);
		Out.SetBoolField(TEXT("solved"), bSolvedHere);
		Out.SetNumberField(TEXT("ax"), Anchor.X);
		Out.SetNumberField(TEXT("ay"), Anchor.Y);
		Out.SetNumberField(TEXT("yaw"), AnchorYaw);
		TArray<TSharedPtr<FJsonValue>> Arr;
		for (const FVector& P : Points)
		{
			const auto Row = MakeShared<FJsonObject>();
			Row->SetNumberField(TEXT("x"), P.X);
			Row->SetNumberField(TEXT("y"), P.Y);
			Arr.Add(MakeShared<FJsonValueObject>(Row));
		}
		Out.SetArrayField(TEXT("points"), Arr);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		FString SavedZone;
		if (!From.TryGetStringField(TEXT("zone"), SavedZone) || SavedZone.IsEmpty()) return;
		SetupForCurrentLand(Trip, false);
		SeenThisTrip.Add(Zone); // this visit was counted before the break
		if (Zone != FName(*SavedZone) || !Active) return;
		double V = 0.;
		if (From.TryGetNumberField(TEXT("step"), V)) StepIdx = int32(V);
		if (From.TryGetNumberField(TEXT("meter"), V)) Meter = float(V);
		if (From.TryGetNumberField(TEXT("timer"), V)) Timer = float(V);
		bool bDone = false;
		if (From.TryGetBoolField(TEXT("solved"), bDone)) bSolvedHere = bDone;
		double AX = Anchor.X, AY = Anchor.Y, Yaw = AnchorYaw;
		if (From.TryGetNumberField(TEXT("ax"), AX) && From.TryGetNumberField(TEXT("ay"), AY))
			Anchor = FVector(AX, AY, double(Trip.FloorAt(FVector2f(float(AX), float(AY)))));
		if (From.TryGetNumberField(TEXT("yaw"), Yaw)) AnchorYaw = float(Yaw);
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		if (From.TryGetArrayField(TEXT("points"), Arr) && Arr->Num() > 0)
		{
			Points.Reset();
			for (const auto& Item : *Arr)
			{
				const TSharedPtr<FJsonObject>* Obj = nullptr;
				double PX = 0., PY = 0.;
				if (Item.IsValid() && Item->TryGetObject(Obj) && (*Obj)->TryGetNumberField(TEXT("x"), PX) && (*Obj)->TryGetNumberField(TEXT("y"), PY))
					Points.Add(FVector(PX, PY, double(Trip.FloorAt(FVector2f(float(PX), float(PY))))));
			}
		}
	}

	FString LiveStatus() const
	{
		if (!Active) return FString();
		if (bSolvedHere) return TEXT("Found");
		switch (Active->Kind)
		{
		case ESecretKind::Buoys: return FString::Printf(TEXT("Buoy %d of 3"), StepIdx + 1);
		case ESecretKind::Goose: return StepIdx == 0 ? TEXT("Slow down by the golden goose") : TEXT("Lead the goose to the landing pad");
		case ESecretKind::Drift: return FString::Printf(TEXT("Drift %.1f of %.1f s"), FMath::Min(Meter, Active->Need), Active->Need);
		case ESecretKind::BoostRow: return FString::Printf(TEXT("Boost duck %d of 4"), StepIdx + 1);
		case ESecretKind::Deck: return StepIdx == 0 ? TEXT("Stop at buffet") : StepIdx == 1 ? TEXT("Reverse into lifeboat bay") : TEXT("Boost through bridge");
		case ESecretKind::Circle: return FString::Printf(TEXT("Orbit %.1f of %.0f laps"), FMath::Abs(Meter) / (2.f * UE_PI), Active->Need);
		case ESecretKind::Park: return StepIdx == 0 ? FString::Printf(TEXT("Park %.1f of %.0f s"), Meter, Active->Need) : FString::Printf(TEXT("Reach gate %.0f s"), FMath::Max(0.f, Timer));
		case ESecretKind::Slalom: return StepIdx < 3 ? FString::Printf(TEXT("Gate %d of 3"), StepIdx + 1) : TEXT("Boost or jump the finish");
		case ESecretKind::Toys: return FString::Printf(TEXT("Hit %d of %.0f"), StepIdx, Active->Need);
		}
		return FString();
	}

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		if (!bSecretsOn || !Active || bSolvedHere || !Trip.Car() || Points.IsEmpty()) return;
		const FVector Car = Trip.Car()->GetActorLocation();
		const double Dist = FVector::Dist2D(Car, TargetPoint());
		const bool bStarted = StepIdx > 0 || Meter > .15f;
		if (!bStarted && Dist > 6500.) return;

		const FString Line = Active->Title + TEXT("   ") + LiveStatus();
		const FVector2f Size(420.f, 48.f);
		const FVector2f At(W * .5f - Size.X * .5f, H - 118.f);
		P.Fill(At, Size, FLinearColor(.04f, .07f, .12f, .78f), 12.f);
		P.Text(Line, At + FVector2f(Size.X * .5f, 11.f), Sign::EFont::ExtraBold, 22.f, TripSigns::Mustard, Sign::EAlign::Center, 2.f);
	}

	virtual FTripTilePage* Page(ETripShelf Shelf) override
	{
		return Shelf == ETripShelf::Secrets ? &SecretsPage : nullptr;
	}
};

namespace
{
	FTripSecrets& OnlySecrets()
	{
		static FTripSecrets Only;
		return Only;
	}

	bool OnTripWorld(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowSecretsPage(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnTripWorld(World); }

	FTunePageMaker SecretsTunePage(TEXT("Survival secrets"), 47, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto Trip = [Me] { return ARoadTrip::In(Me->World()); };
		P.Switch(TEXT("Secrets in every land"), "TripSecretsOn", [] { return bSecretsOn; }, [](bool b) { bSecretsOn = b; }).Starts(1).EveryCar();
		P.Number(TEXT("How far away a secret shows"), TEXT("m"), "TripSecretGuide", 20, 60, 500, 0,
			[] { return GuideMetres; }, [](double V) { GuideMetres = float(V); }).Starts(220).EveryCar();
		P.Action(TEXT("Drive to this land's secret"), [Trip] { if (ARoadTrip* T = Trip()) TripSecrets::TeleportTo(*T); },
			[] { const FTripSecretSpot S = TripSecrets::Current(); return S.bActive ? S.Title + TEXT(" (") + S.Status + TEXT(")") : FString(TEXT("None")); }).Live().When(OnTripWorld);
		P.Action(TEXT("Finish this land's secret now"), [Trip] { if (ARoadTrip* T = Trip()) TripSecrets::CompleteNow(*T); },
			[] { return FString::Printf(TEXT("%d of %d found"), TripSecrets::SolvedCount(), AllDefs().Num()); }).Live().When(OnTripWorld);
		P.Action(TEXT("Add one visit to every land (clearer hints)"), []
		{
			FTripBook& Book = FTripBook::Get();
			for (const FSecretDef& D : AllDefs()) Book.SetNote(NoteVisits(D.Zone), Book.Note(NoteVisits(D.Zone)) + 1.f);
		}).Live();
		P.Action(TEXT("Forget all secrets and hints"), []
		{
			FTripBook& Book = FTripBook::Get();
			for (const FSecretDef& D : AllDefs())
			{
				Book.SetNote(NoteSolved(D.Zone), 0.f);
				Book.SetNote(NoteVisits(D.Zone), 0.f);
				if (D.RewardKind == "Look") Book.SetNote(NoteLook(D.Reward), 0.f);
			}
			OnlySecrets().bSolvedHere = false;
		}).Live();
	}, ShowSecretsPage);
}

FTripExtra& TheTripSecrets() { return OnlySecrets(); }

FTripSecretSpot TripSecrets::Current()
{
	const FTripSecrets& S = OnlySecrets();
	FTripSecretSpot Out;
	if (!S.Active) return Out;
	Out.Name = S.Active->Name;
	Out.Zone = S.Active->Zone;
	Out.Title = S.Active->Title;
	Out.Status = S.LiveStatus();
	Out.Anchor = S.Anchor;
	Out.Points = S.Points;
	Out.Step = S.StepIdx;
	Out.Meter = S.Meter;
	Out.Need = S.Active->Need;
	Out.Timer = S.Timer;
	Out.bActive = true;
	Out.bSolved = S.bSolvedHere;
	return Out;
}

int32 TripSecrets::SolvedCount()
{
	int32 Count = 0;
	for (const FSecretDef& D : AllDefs()) Count += ZoneSolved(D.Zone);
	return Count;
}

bool TripSecrets::IsSolved(FName Zone) { return ZoneSolved(Zone); }
int32 TripSecrets::Visits(FName Zone) { return ZoneVisits(Zone); }

FString TripSecrets::HintFor(FName Zone)
{
	const FSecretDef* D = FindDef(Zone);
	if (!D) return FString();
	return ZoneSolved(Zone) ? D->DoneLine : D->Hints[FMath::Clamp(ZoneVisits(Zone), 0, 3)];
}

void TripSecrets::Reload() { bDefsLoaded = false; AllDefs(); }

void TripSecrets::TeleportTo(ARoadTrip& Trip) { OnlySecrets().TeleportCar(Trip); }

void TripSecrets::CompleteNow(ARoadTrip& Trip) { OnlySecrets().Solve(Trip); }
