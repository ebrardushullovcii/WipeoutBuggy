// Twelve mixed enemy squads for Road Trip. Each squad pairs enemy kinds that reinforce each other
// until the driver breaks their synergy with the right manoeuvre. Numbers live in data/trip_squads.csv.
#include "TripSquads.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "RoundScreens.h"
#include "SmallSurprises.h"
#include "TripExtras.h"
#include "TripFoes.h"
#include "TripSettings.h"
#include "TripSigns.h"
#include "TripTables.h"

namespace
{
	FVector2f Flat2(const FVector& V) { return FVector2f(float(V.X), float(V.Y)); }
	FVector2f Perp2(const FVector2f& F) { return FVector2f(-F.Y, F.X); }

	FLinearColor HexColor(const FString& Text)
	{
		uint32 Value = 0;
		for (int32 i = 0; i < Text.Len(); ++i)
		{
			const TCHAR Ch = Text[i];
			const int32 Digit = (Ch >= '0' && Ch <= '9') ? (Ch - '0') : (Ch >= 'A' && Ch <= 'F') ? (10 + Ch - 'A') : (Ch >= 'a' && Ch <= 'f') ? (10 + Ch - 'a') : -1;
			if (Digit >= 0) Value = (Value << 4) | uint32(Digit);
		}
		return Sign::Hex(Value ? Value : 0xE67E22u);
	}

	/** Where somebody stands: X towards the car, Y to the right. */
	FVector2f SlotFor(FName Squad, int32 Role, int32 Index, int32 Count)
	{
		const float Mid = Count > 1 ? float(Index) - float(Count - 1) * .5f : 0.f;
		const float Side = Index % 2 ? 1.f : -1.f;
		const auto Circle = [&](float R) { const float A = float(Index) * UE_TWO_PI / float(FMath::Max(Count, 1)); return FVector2f(FMath::Cos(A) * R, FMath::Sin(A) * R); };
		if (Squad == "ShieldWall")
		{
			if (Role == 0) return FVector2f(260.f - FMath::Abs(Mid) * 50.f, Mid * 230.f);
			if (Role == 1) return FVector2f(-320.f, Mid * 280.f);
			return FVector2f(-60.f, Side * (560.f + float(Index / 2) * 170.f));
		}
		if (Squad == "DrumLine")
		{
			// Three rows of five with the drummer in the middle.
			if (Role == 0) return FVector2f::ZeroVector;
			if (Role == 1) return FVector2f(-270.f, Mid * 230.f);
			if (Index < 5) return FVector2f(270.f, float(Index - 2) * 230.f);
			static const float Row[4] = { -460.f, -230.f, 230.f, 460.f };
			return FVector2f(0.f, Row[(Index - 5) % 4]);
		}
		if (Squad == "MapDivers")
		{
			if (Role == 0) return FVector2f::ZeroVector;
			if (Role == 1) return FVector2f(350.f, Mid * 340.f);
			return FVector2f(-260.f - float(Index / 2) * 200.f, Side * 130.f);
		}
		if (Squad == "TugOfWar")
		{
			if (Role == 0) return FVector2f(0.f, Side * 950.f);
			if (Role == 1) return FVector2f(0.f, (Index < Count / 2 ? -1.f : 1.f) * (330.f + float(Index % FMath::Max(Count / 2, 1)) * 150.f));
			return FVector2f(-300.f, Mid * 420.f);
		}
		if (Squad == "HelmetBus")
		{
			if (Role == 0) return FVector2f(-420.f, Side * 260.f);
			if (Role == 1) return FVector2f(-60.f, 0.f);
			return FVector2f(420.f - float(Index / 5) * 200.f, (float(Index % 5) - 2.f) * 190.f);
		}
		if (Squad == "BowlingAlley")
		{
			// Pins: one, two, three, two.
			static const FVector2f Pins[8] = { { 0.f, 0.f }, { -190.f, -110.f }, { -190.f, 110.f }, { -380.f, -220.f }, { -380.f, 0.f }, { -380.f, 220.f }, { -570.f, -110.f }, { -570.f, 110.f } };
			if (Role == 0) return FVector2f(560.f, Mid * 420.f);
			if (Role == 1) return Pins[Index % 8];
			return FVector2f(-780.f, Mid * 230.f);
		}
		if (Squad == "BullRing")
		{
			if (Role == 0) return FVector2f(560.f, Side * 420.f);
			if (Role == 1) return FVector2f(-60.f, Mid * 240.f);
			return FVector2f(-330.f, Mid * 330.f);
		}
		if (Squad == "AnchorTrap")
		{
			if (Role == 0) return FVector2f(420.f, Mid * 280.f);
			if (Role == 1) return FVector2f(-360.f, Mid * 360.f);
			return FVector2f(40.f, Mid * 300.f);
		}
		if (Squad == "BoxAmbush")
		{
			// The boxes lie in one row that runs askew, so the car has to line up with it.
			if (Role == 0) return FVector2f(Mid * 250.f, Mid * 210.f);
			if (Role == 1) return FVector2f(-500.f + Mid * 90.f, 620.f + Mid * 180.f);
			return FVector2f(450.f + Mid * 90.f, -620.f + Mid * 180.f);
		}
		if (Squad == "PinballPack")
		{
			if (Role == 1) return FVector2f::ZeroVector;
			return Circle(Role == 0 ? 360.f : 640.f);
		}
		if (Squad == "PincerFlock")
		{
			if (Role == 0) return FVector2f(240.f - float(Index % FMath::Max(Count / 2, 1)) * 180.f, (Index < Count / 2 ? -1.f : 1.f) * (1200.f + float(Index % FMath::Max(Count / 2, 1)) * 110.f));
			if (Role == 1) return FVector2f(-350.f, Mid * 360.f);
			return FVector2f(-620.f, Mid * 360.f);
		}
		// BeachBully: two guards ahead of the star, two beside him, and his back is open.
		if (Role == 0) return FVector2f(-120.f, 0.f);
		if (Role == 1) { static const FVector2f Box[4] = { { 260.f, -150.f }, { 260.f, 150.f }, { 60.f, -380.f }, { 60.f, 380.f } }; return Box[Index % 4]; }
		return FVector2f(140.f, Side * 640.f);
	}

	struct FSquadMember
	{
		int32 Id = 0;
		/** 0 leads, 1 and 2 go along. */
		int32 Role = 0;
		FVector2f Slot = FVector2f::ZeroVector;
		/** A tire roller on his way back through his own people. */
		bool bBowled = false;
		float BowlLeft = 0.f;
		FVector2f BowlWay = FVector2f(1.f, 0.f);
		/** Sits on the car's roof. */
		bool bRides = false;
	};

	struct FLiveSquad
	{
		int32 Serial = 0;
		const FTripSquadInfo* Info = nullptr;
		FVector2f Anchor = FVector2f::ZeroVector;
		FVector2f Forward = FVector2f(1.f, 0.f);
		TArray<FSquadMember> Members;
		float Age = 0.f, ActTimer = 0.f, RingTimer = 0.f, BumpTimer = 0.f, RowTimer = 0.f;
		/** Boxes run down in a row, or people the bulls have trampled. */
		int32 InARow = 0;
		/** Beaten by driving. Everybody left takes more for a moment. */
		bool bBroken = false;
		/** They have nothing left to do together and go on as everybody else. */
		bool bOver = false;
	};

	/** Some stand under a beam of light: weapons hardly touch them, and the car knocks them over at once. */
	bool InTheLight(FName Squad, int32 Role)
	{
		return Role == 0 && (Squad == "DrumLine" || Squad == "MapDivers" || Squad == "HelmetBus" || Squad == "BeachBully");
	}
}

struct FTripSquads : FTripExtra
{
	TArray<FLiveSquad> Active;
	TMap<int32, int32> BySurfer; // Surfer.Id -> FLiveSquad.Serial
	TSet<FName> Announced;
	TSet<FName> BrokenEver;
	int32 NextSerial = 0;
	int32 Cleared = 0;
	FName LastName;
	float BannerLeft = 0.f;
	FString BannerTitle, BannerLine, BannerIcon;
	FLinearColor BannerColor = FLinearColor(1.f, .6f, .1f);
	double DrumUntil = 0.;
	FVector2f DrumAt = FVector2f::ZeroVector;
	float DrumReach = 1800.f;

	/** After this long they go on as everybody else. */
	static constexpr float MostAge = 34.f;

	virtual FName Name() const override { return "Squads"; }

	void ResetLive()
	{
		Active.Reset();
		BySurfer.Reset();
		DrumUntil = 0.;
		BannerLeft = 0.f;
	}

	virtual void Start(ARoadTrip& Trip) override
	{
		ResetLive();
		Announced.Reset();
		BrokenEver.Reset();
		NextSerial = 0;
		Cleared = 0;
		LastName = NAME_None;
	}

	virtual void Leave() override { ResetLive(); }

	virtual void Keep(FJsonObject& Out) const override
	{
		Out.SetNumberField(TEXT("cleared"), Cleared);
		if (!LastName.IsNone()) Out.SetStringField(TEXT("last"), LastName.ToString());
		TArray<FName> SeenSorted = Announced.Array();
		SeenSorted.Sort([](const FName& A, const FName& B) { return A.ToString() < B.ToString(); });
		TArray<TSharedPtr<FJsonValue>> SeenArr;
		for (const FName N : SeenSorted) SeenArr.Add(MakeShared<FJsonValueString>(N.ToString()));
		if (SeenArr.Num()) Out.SetArrayField(TEXT("seen"), SeenArr);

		TArray<FName> BrokenSorted = BrokenEver.Array();
		BrokenSorted.Sort([](const FName& A, const FName& B) { return A.ToString() < B.ToString(); });
		TArray<TSharedPtr<FJsonValue>> BrokenArr;
		for (const FName N : BrokenSorted) BrokenArr.Add(MakeShared<FJsonValueString>(N.ToString()));
		if (BrokenArr.Num()) Out.SetArrayField(TEXT("broken"), BrokenArr);
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		ResetLive();
		Announced.Reset();
		BrokenEver.Reset();
		double Val = 0.;
		Cleared = From.TryGetNumberField(TEXT("cleared"), Val) ? int32(Val) : 0;
		FString LastStr;
		LastName = From.TryGetStringField(TEXT("last"), LastStr) && !LastStr.IsEmpty() ? FName(*LastStr) : NAME_None;
		const TArray<TSharedPtr<FJsonValue>>* Arr = nullptr;
		FString Elem;
		if (From.TryGetArrayField(TEXT("seen"), Arr))
			for (const auto& V : *Arr) if (V.IsValid() && V->TryGetString(Elem) && !Elem.IsEmpty()) Announced.Add(FName(*Elem));
		if (From.TryGetArrayField(TEXT("broken"), Arr))
			for (const auto& V : *Arr) if (V.IsValid() && V->TryGetString(Elem) && !Elem.IsEmpty()) BrokenEver.Add(FName(*Elem));
	}

	FLiveSquad* FindBySerial(int32 Serial)
	{
		return Active.FindByPredicate([Serial](const FLiveSquad& Q) { return Q.Serial == Serial; });
	}
	const FLiveSquad* FindBySerial(int32 Serial) const
	{
		return Active.FindByPredicate([Serial](const FLiveSquad& Q) { return Q.Serial == Serial; });
	}

	static FVector2f WorldSlot(const FLiveSquad& Q, const FVector2f& Slot)
	{
		return Q.Anchor + Q.Forward * Slot.X + Perp2(Q.Forward) * Slot.Y;
	}

	int32 CountRole(const ARoadTrip& Trip, const FLiveSquad& Q, int32 Role) const
	{
		int32 Alive = 0;
		for (const FSquadMember& M : Q.Members)
			if (M.Role == Role) if (const FSurfer* S = Trip.Crowd()->Find(M.Id); S && !S->bDead) ++Alive;
		return Alive;
	}

	int32 CountAlive(const ARoadTrip& Trip, const FLiveSquad& Q) const
	{
		int32 Alive = 0;
		for (const FSquadMember& M : Q.Members)
			if (const FSurfer* S = Trip.Crowd()->Find(M.Id); S && !S->bDead) ++Alive;
		return Alive;
	}

	/** The driver had the answer. */
	void BreakSquad(ARoadTrip& Trip, FLiveSquad& Q, const TCHAR* Callout, FName SoundName)
	{
		if (Q.bBroken) return;
		Q.Age = FMath::Max(Q.Age, MostAge - 7.f);
		Q.bBroken = true;
		++Cleared;
		BrokenEver.Add(Q.Info->Name);
		Trip.TakeStars(Q.Info->BonusXp, 0);
		Trip.Say(FString(Callout) + FString::Printf(TEXT("   /   +%d XP"), FMath::RoundToInt(Q.Info->BonusXp)), true);
		Trip.Noise2D(SoundName);
		Trip.Fx()->Confetti(FVector(Q.Anchor.X, Q.Anchor.Y, Trip.FloorAt(Q.Anchor) + 180.f), 28);
		BannerLeft = FMath::Min(BannerLeft, 1.2f);
	}

	bool SpawnSquad(ARoadTrip& Trip, FName SquadName)
	{
		if (!TripSettings::bSquads || !Trip.Car() || !Trip.Crowd()) return false;
		const FTripSquadInfo* Info = TripSquads::Find(SquadName);
		if (!Info) return false;
		// Keep at most 2 mixed squads active so formations stay readable.
		if (Active.Num() >= 2) return false;
		const int32 Need = Info->LeadCount + Info->EscortCount + Info->SupportCount;
		if (Trip.Crowd()->Alive() + Need > TripSettings::Limit + 90) return false;

		const FVector2f CarPos = Flat2(Trip.Car()->GetActorLocation());
		const FVector2f Anchor = Trip.Ahead(FMath::Clamp(Info->Range + 8.f, 26.f, 40.f), 0.f);
		const FVector2f Fwd = (CarPos - Anchor).GetSafeNormal();

		FLiveSquad& Q = Active.AddDefaulted_GetRef();
		Q.Serial = ++NextSerial;
		Q.Info = Info;
		Q.Anchor = Anchor;
		Q.Forward = Fwd.IsNearlyZero() ? FVector2f(1.f, 0.f) : Fwd;
		Q.ActTimer = 1.1f;

		const float Scale = FMath::Clamp(TripSettings::SquadPower, .25f, 3.f);
		auto AddRole = [&](FName EnemyKind, int32 Count, int32 Role)
		{
			if (EnemyKind.IsNone() || Count <= 0) return;
			for (int32 i = 0; i < Count; ++i)
			{
				const FVector2f Slot = SlotFor(SquadName, Role, i, Count);
				const FVector2f Pos = WorldSlot(Q, Slot);
				FSurfer& S = Trip.Send(EnemyKind, Pos, Scale);
				S.Mood = ESurferMood::Chase;
				S.MoodTime = 1.f;
				if (InTheLight(SquadName, Role)) S.Size *= 1.2f;
				if (SquadName == "HelmetBus" && Role != 0) S.Props |= SmallCrowd::HardHat;
				FSquadMember& M = Q.Members.AddDefaulted_GetRef();
				M.Id = S.Id; M.Role = Role; M.Slot = Slot;
				BySurfer.Add(S.Id, Q.Serial);
			}
		};
		AddRole(Info->Lead, Info->LeadCount, 0);
		AddRole(Info->Escort, Info->EscortCount, 1);
		AddRole(Info->Support, Info->SupportCount, 2);
		LastName = SquadName;

		BannerTitle = Info->Title;
		BannerLine = Info->Answer;
		BannerIcon = Info->Icon;
		BannerColor = Info->Color;
		BannerLeft = 7.f;

		Announced.Add(SquadName);
		Trip.Noise2D("WaveStart");
		return true;
	}

	/** Everything a squad looks at in one step. */
	struct FNow
	{
		ARoadTrip& Trip;
		ACrowd& C;
		double Clock;
		FVector2f Car, Vel;
		float Speed, Dt;
		bool bBoost;
	};

	template <typename F> static void Each(const FNow& N, FLiveSquad& Q, int32 Role, F&& Do)
	{
		for (FSquadMember& M : Q.Members) if (Role < 0 || M.Role == Role) if (FSurfer* S = N.C.Find(M.Id); S && !S->bDead) Do(M, *S);
	}
	static void Fell(const FNow& N, FSurfer& S, const FVector2f& Way = FVector2f::ZeroVector)
	{
		if (!Way.IsZero()) S.Kick = FVector(Way.X, Way.Y, 700.);
		N.C.Hurt(S, S.MaxHealth * 3.f, { INDEX_NONE, "Ram" });
	}
	static void Daze(const FNow& N, FSurfer& S, float Seconds)
	{
		S.StopUntil = N.Clock + Seconds; S.StopClip = ESurferClip::Dazed;
		N.C.Wear(S, 2.2f, Seconds + 2.f);
	}
	void DazeAll(const FNow& N, FLiveSquad& Q, float Seconds) { Each(N, Q, -1, [&](FSquadMember&, FSurfer& S) { Daze(N, S, Seconds); }); }
	static FVector On(const FNow& N, const FVector2f& At, float Up = 0.f) { return FVector(At.X, At.Y, N.Trip.FloorAt(At) + Up); }
	/** Run into, with some speed. */
	static bool Rams(const FNow& N, const FSurfer& S, float Reach = 380.f) { return N.Speed > 650.f && FVector2f::Distance(N.Car, S.Flat()) < Reach; }
	/** From ahead of them: 1 is straight ahead, -1 right behind. */
	static float Front(const FLiveSquad& Q, const FVector2f& Car) { return FVector2f::DotProduct((Car - Q.Anchor).GetSafeNormal(), Q.Forward); }
	/** The car bounces off somebody it can't get past. */
	void Bounce(const FNow& N, FLiveSquad& Q, const FSurfer& S, float Damage)
	{
		if (Q.BumpTimer > 0.f) return;
		Q.BumpTimer = 1.1f;
		if (Damage > 0.f) N.Trip.Foes.Hit(N.Trip, Damage, S.Info->Name, S.Flat());
		const FVector2f Out = (N.Car - S.Flat()).GetSafeNormal() * 750.f + N.Vel * .1f;
		N.Trip.Car()->Toss(FVector(Out.X, Out.Y, 220.));
		N.Trip.Noise("PinballBumper", S.Pos);
	}

	void StepShieldWall(const FNow& N, FLiveSquad& Q)
	{
		const FSurfer* Last = nullptr;
		int32 Shields = 0;
		const float Ahead = Front(Q, N.Car);
		Each(N, Q, 0, [&](FSquadMember&, FSurfer& S)
		{
			// The wall is a light from shield to shield.
			if (Last && FVector2f::Distance(Last->Flat(), S.Flat()) < 520.f) N.Trip.Fx()->Beam(Last->Pos + FVector(0, 0, 120.), S.Pos + FVector(0, 0, 120.), 34.f, Q.Info->Color, .9f);
			Last = &S; ++Shields;
			if (Ahead > .3f && FVector2f::Distance(N.Car, S.Flat()) < 300.f && N.Speed > 500.f) Bounce(N, Q, S, 0.f);
		});
		if (!Shields || !CountRole(N.Trip, Q, 1)) { Q.bOver = true; return; }
		const float Far = FVector2f::Distance(N.Car, Q.Anchor);
		if (Ahead < -.1f && Far < 2600.f && N.Speed > 550.f)
		{
			BreakSquad(N.Trip, Q, TEXT("Round the back!"), "Trick");
			DazeAll(N, Q, 2.5f);
			return;
		}
		if (Q.ActTimer > 0.f || Far > 3800.f) return;
		Q.ActTimer = Q.Info->Cooldown;
		const int32 Turn = int32(Q.Age * .7f) % CountRole(N.Trip, Q, 1);
		int32 i = 0;
		Each(N, Q, 1, [&](FSquadMember&, FSurfer& S)
		{
			if (i++ != Turn) return;
			N.Trip.Foes.Throw(N.Trip, S.Pos, N.Car + N.Vel * .75f, 1.15f, 290.f, 6.f, S.Info->Name, S.Id);
			N.Trip.Noise("MelonThrow", S.Pos);
		});
	}

	void StepDrumLine(const FNow& N, FLiveSquad& Q, bool bPulse)
	{
		bool bPlays = false;
		Each(N, Q, 0, [&](FSquadMember&, FSurfer& S)
		{
			if (Rams(N, S, 400.f)) { Fell(N, S, N.Vel * .6f); return; }
			bPlays = true;
			DrumAt = S.Flat(); DrumUntil = N.Clock + .25; DrumReach = Q.Info->Range * 100.f;
			if (bPulse) N.Trip.Fx()->Ring(On(N, S.Flat()), 1100.f, Q.Info->Color, .6f);
		});
		if (bPlays) return;
		BreakSquad(N.Trip, Q, TEXT("No drummer, no band!"), "BoltStun");
		DazeAll(N, Q, 3.f);
	}

	void StepMapDivers(const FNow& N, FLiveSquad& Q, bool bPulse)
	{
		FSurfer* Scout = nullptr;
		Each(N, Q, 0, [&](FSquadMember&, FSurfer& S) { if (Rams(N, S, 430.f)) Fell(N, S, N.Vel * .6f); else Scout = &S; });
		if (!Scout)
		{
			BreakSquad(N.Trip, Q, TEXT("No map, no idea!"), "Trick");
			Each(N, Q, 1, [&](FSquadMember&, FSurfer& S) { S.Lift = 0.f; S.DownUntil = N.Clock + 3.5; S.DownTaken = 2.4f; });
			DazeAll(N, Q, 3.f);
			return;
		}
		Q.Anchor = Scout->Flat();
		if (bPulse) N.Trip.Fx()->Ring(On(N, Scout->Flat()), 320.f, Q.Info->Color, .5f);
		if (!CountRole(N.Trip, Q, 1)) { Q.bOver = true; return; }
		// As long as somebody reads the map, the kites know where the car is going.
		if (Q.ActTimer > 0.f || FVector2f::Distance(N.Car, Q.Anchor) > 4200.f) return;
		Q.ActTimer = Q.Info->Cooldown;
		N.Trip.Foes.Mark(N.Trip, FTripDanger::EKind::Circle, N.Car + N.Vel * .8f, 300.f, 1.05f, 6.f, Q.Info->Escort, Scout->Id);
	}

	void StepTugOfWar(const FNow& N, FLiveSquad& Q)
	{
		FSurfer* Ends[2] = {};
		Each(N, Q, 0, [&](FSquadMember& M, FSurfer& S) { Ends[M.Slot.Y > 0.f] = &S; });
		if (!Ends[0] || !Ends[1]) { Q.bOver = true; return; }
		const FVector2f A = Ends[0]->Flat(), B = Ends[1]->Flat(), AB = B - A;
		N.Trip.Fx()->Beam(Ends[0]->Pos + FVector(0, 0, 110.), Ends[1]->Pos + FVector(0, 0, 110.), 26.f, Q.Info->Color, .95f);
		const float T = FVector2f::DotProduct(N.Car - A, AB) / FMath::Max(AB.SizeSquared(), 1.f);
		if (T < .06f || T > .94f || FVector2f::Distance(N.Car, A + AB * T) > 240.f) return;
		if (N.bBoost)
		{
			BreakSquad(N.Trip, Q, TEXT("Snap!"), "LinkZap");
			const FVector2f Mid = (A + B) * .5f;
			Each(N, Q, -1, [&](FSquadMember&, FSurfer& S) { Fell(N, S, (Mid - S.Flat()).GetSafeNormal() * 1100.f); });
		}
		else Bounce(N, Q, *Ends[0], 10.f);
	}

	void StepHelmetBus(const FNow& N, FLiveSquad& Q)
	{
		int32 Mums = 0;
		Each(N, Q, 0, [&](FSquadMember&, FSurfer& S) { if (Rams(N, S)) Fell(N, S, N.Vel * .6f); else ++Mums; });
		if (!Mums)
		{
			BreakSquad(N.Trip, Q, TEXT("No more helmets!"), "Trick");
			Each(N, Q, -1, [&](FSquadMember&, FSurfer& S) { S.Props &= ~SmallCrowd::HardHat; });
			DazeAll(N, Q, 2.f);
			return;
		}
		if (CountAlive(N.Trip, Q) == Mums) { Q.bOver = true; return; }
		Each(N, Q, 1, [&](FSquadMember&, FSurfer& S) { if (Front(Q, N.Car) > .25f && FVector2f::Distance(N.Car, S.Flat()) < 380.f && N.Speed > 400.f) Bounce(N, Q, S, 5.f); });
		if (Q.ActTimer > 0.f) return;
		Q.ActTimer = Q.Info->Cooldown;
		Each(N, Q, -1, [&](FSquadMember& M, FSurfer& S) { if (M.Role) S.Props |= SmallCrowd::HardHat; });
		N.Trip.Fx()->Ring(On(N, Q.Anchor), 700.f, Q.Info->Color, .5f);
	}

	void StepBowlingAlley(const FNow& N, FLiveSquad& Q, bool bPulse)
	{
		int32 Rollers = 0;
		Each(N, Q, 0, [&](FSquadMember& M, FSurfer& S)
		{
			++Rollers;
			if (!M.bBowled)
			{
				if (bPulse) N.Trip.Fx()->Ring(On(N, S.Flat()), 240.f, Q.Info->Color, .45f);
				if (!Rams(N, S, 400.f)) return;
				M.bBowled = true; M.BowlLeft = 1.6f;
				BreakSquad(N.Trip, Q, TEXT("Strike!"), "PinballBumper");
			}
			// At the next pin that still stands, and straight on after the last.
			const FSurfer* Pin = nullptr;
			float Least = 2200.f;
			Each(N, Q, -1, [&](FSquadMember& O, FSurfer& P) { if (O.Role) if (const float D = FVector2f::Distance(P.Flat(), S.Flat()); D < Least) { Least = D; Pin = &P; } });
			if (Pin) M.BowlWay = (Pin->Flat() - S.Flat()).GetSafeNormal();
			else if (M.BowlWay.Equals(FVector2f(1.f, 0.f))) M.BowlWay = N.Vel.GetSafeNormal();
			N.Trip.Foes.Walk(N.Trip, S, M.BowlWay, 2600.f, N.Dt, true);
			Each(N, Q, -1, [&](FSquadMember& O, FSurfer& P) { if (O.Role && FVector2f::Distance(P.Flat(), S.Flat()) < 300.f) Fell(N, P, M.BowlWay * 1000.f); });
			if ((M.BowlLeft -= N.Dt) <= 0.f) Fell(N, S);
		});
		if (!Rollers && !Q.bBroken) Q.bOver = true;
	}

	void StepBullRing(const FNow& N, FLiveSquad& Q)
	{
		int32 Bulls = 0;
		FSurfer* Sorry = nullptr;
		Each(N, Q, 0, [&](FSquadMember&, FSurfer& Bull)
		{
			++Bulls;
			const FTripMind* Mind = N.Trip.Foes.Minds.Find(Bull.Id);
			if (!Mind || Mind->Job != ETripJob::Bull || Mind->State != 2) return;
			Each(N, Q, -1, [&](FSquadMember& M, FSurfer& S)
			{
				if (!M.Role || FVector2f::Distance(Bull.Flat(), S.Flat()) > 260.f) return;
				Fell(N, S, Mind->Way * 1000.f);
				++Q.InARow; Sorry = &Bull;
			});
		});
		if (!Bulls || CountAlive(N.Trip, Q) == Bulls) { Q.bOver = true; return; }
		if (Q.InARow < 2 || !Sorry) return;
		BreakSquad(N.Trip, Q, TEXT("Ole! Wrong target!"), "PinballBonk");
		DazeAll(N, Q, 3.f);
	}

	void StepAnchorTrap(const FNow& N, FLiveSquad& Q)
	{
		// Somebody who rode along a moment ago and is gone now was shaken off.
		bool bOff = false;
		int32 Left = 0;
		for (FSquadMember& M : Q.Members) if (M.Role == 0)
		{
			const FTripMind* Mind = N.Trip.Foes.Minds.Find(M.Id);
			const FSurfer* S = N.C.Find(M.Id);
			const bool bAlive = S && !S->bDead;
			const bool bRides = bAlive && Mind && Mind->Job == ETripJob::Hitch && Mind->State == 1;
			// One who was shot off the roof doesn't count: only driving shakes them off.
			bOff |= M.bRides && Mind && Mind->Job == ETripJob::Hitch && Mind->State == 2;
			M.bRides = bRides;
			Left += bAlive;
		}
		FSurfer* Dad = nullptr;
		float Least = 3000.f;
		Each(N, Q, 1, [&](FSquadMember&, FSurfer& S) { if (const float D = FVector2f::Distance(N.Car, S.Flat()); D < Least) { Least = D; Dad = &S; } });
		if (bOff && Dad)
		{
			N.Trip.Fx()->LightBeam(On(N, N.Car, 200.f), Dad->Pos + FVector(0, 0, 120.), 50.f, Q.Info->Color, 1.f, .6f);
			BreakSquad(N.Trip, Q, TEXT("Return to sender!"), "HitchOff");
			Each(N, Q, 1, [&](FSquadMember&, FSurfer& S) { Fell(N, S, (S.Flat() - N.Car).GetSafeNormal() * 900.f); });
			DazeAll(N, Q, 2.5f);
			return;
		}
		if (!Left || !CountRole(N.Trip, Q, 1)) { Q.bOver = true; return; }
		if (Q.ActTimer > 0.f || !Dad) return;
		Q.ActTimer = Q.Info->Cooldown;
		N.Trip.Foes.Throw(N.Trip, Dad->Pos, N.Car + N.Vel * .5f, 1.1f, 290.f, 6.f, Dad->Info->Name, Dad->Id);
		N.Trip.Noise("MelonThrow", Dad->Pos);
	}

	void StepBoxAmbush(const FNow& N, FLiveSquad& Q)
	{
		if ((Q.RowTimer -= N.Dt) <= 0.f) Q.InARow = 0;
		int32 Boxes = 0;
		Each(N, Q, 0, [&](FSquadMember&, FSurfer& S)
		{
			if (!Rams(N, S, 300.f)) { ++Boxes; return; }
			Fell(N, S, N.Vel * .6f);
			++Q.InARow; Q.RowTimer = 3.f;
			N.Trip.Noise("SneakCaught", S.Pos);
		});
		if (Q.InARow >= 3)
		{
			BreakSquad(N.Trip, Q, TEXT("Signed, sealed, flattened!"), "PinballBumper");
			Each(N, Q, 0, [&](FSquadMember&, FSurfer& S) { Fell(N, S, N.Vel * .4f); });
			DazeAll(N, Q, 3.f);
		}
		else if (Boxes + Q.InARow < 3) Q.bOver = true;
	}

	void StepPinballPack(const FNow& N, FLiveSquad& Q)
	{
		int32 Ring = 0;
		FSurfer* Hit = nullptr;
		Each(N, Q, 0, [&](FSquadMember&, FSurfer& S) { ++Ring; if (FVector2f::Distance(N.Car, S.Flat()) < 360.f) Hit = &S; });
		if (Ring < 4 || !CountRole(N.Trip, Q, 1)) { Q.bOver = true; return; }
		N.Trip.Fx()->Disc(On(N, Q.Anchor, 12.f), 430.f, Q.Info->Color, .2f);
		if (!Hit) return;
		if (!N.bBoost) { if (N.Speed > 500.f) Bounce(N, Q, *Hit, 0.f); return; }
		BreakSquad(N.Trip, Q, TEXT("Pinball!"), "PinballBumper");
		Each(N, Q, -1, [&](FSquadMember&, FSurfer& S) { Fell(N, S, (S.Flat() - N.Car).GetSafeNormal() * 1100.f); });
	}

	void StepPincerFlock(const FNow& N, FLiveSquad& Q)
	{
		FVector2f Sum[2] = { FVector2f::ZeroVector, FVector2f::ZeroVector };
		int32 Many[2] = {};
		Each(N, Q, 0, [&](FSquadMember& M, FSurfer& S) { const int32 W = M.Slot.Y > 0.f; Sum[W] += S.Flat(); ++Many[W]; });
		if (!Many[0] || !Many[1]) { Q.bOver = true; return; }
		const float L = FVector2f::Distance(N.Car, Sum[0] / float(Many[0])), R = FVector2f::Distance(N.Car, Sum[1] / float(Many[1]));
		if (N.Speed > 800.f && FMath::Min(L, R) < 650.f && FMath::Abs(L - R) > 650.f)
		{
			BreakSquad(N.Trip, Q, TEXT("Wing clipped!"), "GooseHonk");
			Each(N, Q, 0, [&](FSquadMember& M, FSurfer& S) { if ((M.Slot.Y > 0.f) == (R < L)) Fell(N, S, N.Vel * .6f); });
			Each(N, Q, 1, [&](FSquadMember&, FSurfer& S) { S.Lift = 0.f; S.DownUntil = N.Clock + 3.5; S.DownTaken = 2.4f; });
			DazeAll(N, Q, 2.5f);
		}
	}

	void StepBeachBully(const FNow& N, FLiveSquad& Q)
	{
		const float Ahead = Front(Q, N.Car);
		if (Ahead > .25f) Each(N, Q, 1, [&](FSquadMember&, FSurfer& S) { if (FVector2f::Distance(N.Car, S.Flat()) < 300.f && N.Speed > 400.f) Bounce(N, Q, S, 7.f); });
		bool bVip = false;
		Each(N, Q, 0, [&](FSquadMember&, FSurfer& S) { if (Ahead < .25f && Rams(N, S)) Fell(N, S, N.Vel * .6f); else bVip = true; });
		if (bVip) return;
		BreakSquad(N.Trip, Q, TEXT("No autographs!"), "ComberBursts");
		N.Trip.DropXp(On(N, Q.Anchor), 35.f);
		DazeAll(N, Q, 2.8f);
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (BannerLeft > 0.f) BannerLeft = FMath::Max(0.f, BannerLeft - Dt);
		if (Active.IsEmpty() || !Trip.Car() || !Trip.Crowd()) return;
		const FBuggyState& State = Trip.Car()->GetState();
		const FVector2f Vel = Flat2(State.Velocity);
		const FNow N{ Trip, *Trip.Crowd(), Trip.Crowd()->Clock(), Flat2(Trip.Car()->GetActorLocation()), Vel, Vel.Size(), Dt, State.bBoosting };
		for (int32 i = Active.Num() - 1; i >= 0; --i)
		{
			FLiveSquad& Q = Active[i];
			Q.Age += Dt; Q.RingTimer += Dt; Q.ActTimer -= Dt; Q.BumpTimer -= Dt;
			const FVector2f ToCar = N.Car - Q.Anchor;
			const float Far = ToCar.Size();
			if (Q.bOver || Q.Age > MostAge || Far > 11500.f || !CountAlive(Trip, Q))
			{
				if (!Q.bBroken && BannerTitle == Q.Info->Title) BannerLeft = FMath::Min(BannerLeft, 1.f);
				for (const FSquadMember& M : Q.Members) BySurfer.Remove(M.Id);
				Active.RemoveAt(i);
				continue;
			}
			const FName Who = Q.Info->Name;
			if (!Q.bBroken && Far > 1.f)
			{
				// They come closer as one. The slow ones to turn are the ones to drive around.
				const FVector2f Want = ToCar / Far;
				const float Turn = Who == "BoxAmbush" || Who == "BullRing" ? 0.f : Who == "ShieldWall" || Who == "BeachBully" || Who == "HelmetBus" || Who == "PincerFlock" ? .3f : 1.5f;
				const float Delta = FMath::FindDeltaAngleRadians(FMath::Atan2(Q.Forward.Y, Q.Forward.X), FMath::Atan2(Want.Y, Want.X));
				Q.Forward = Q.Forward.GetRotated(FMath::RadiansToDegrees(FMath::Clamp(Delta, -Turn * Dt, Turn * Dt)));
				const float Hold = Who == "TugOfWar" || Who == "DrumLine" || Who == "HelmetBus" ? 200.f : Who == "ShieldWall" ? 1100.f : 550.f;
				const float Pace = (Who == "BoxAmbush" ? 0.f : Who == "BullRing" ? 200.f : Who == "DrumLine" ? 560.f : 440.f) * TripSettings::Speed;
				// An outing and a parade walk where they look, whoever drives behind them.
				if (Who == "HelmetBus" || Who == "BeachBully") Q.Anchor += Q.Forward * (Far > 250.f ? 330.f * TripSettings::Speed * Dt : 0.f);
				else if (Far > Hold) Q.Anchor += Want * FMath::Min(Pace * Dt, Far - Hold);
			}
			const bool bPulse = Q.RingTimer >= .65f;
			if (bPulse) Q.RingTimer = 0.f;
			if (!Q.bBroken) Each(N, Q, 0, [&](FSquadMember& M, FSurfer& S)
			{
				if (!InTheLight(Who, M.Role)) return;
				const FVector Top = S.Pos + FVector(0, 0, 240.);
				Trip.Fx()->LightBeam(Top, Top + FVector(0, 0, 950.), 46.f, Q.Info->Color, .9f, .5f);
			});
			if (Who == "BowlingAlley") { StepBowlingAlley(N, Q, bPulse); continue; }
			if (Q.bBroken) continue;
			if (Who == "ShieldWall") StepShieldWall(N, Q);
			else if (Who == "DrumLine") StepDrumLine(N, Q, bPulse);
			else if (Who == "MapDivers") StepMapDivers(N, Q, bPulse);
			else if (Who == "TugOfWar") StepTugOfWar(N, Q);
			else if (Who == "HelmetBus") StepHelmetBus(N, Q);
			else if (Who == "BullRing") StepBullRing(N, Q);
			else if (Who == "AnchorTrap") StepAnchorTrap(N, Q);
			else if (Who == "BoxAmbush") StepBoxAmbush(N, Q);
			else if (Who == "PinballPack") StepPinballPack(N, Q);
			else if (Who == "PincerFlock") StepPincerFlock(N, Q);
			else if (Who == "BeachBully") StepBeachBully(N, Q);
		}
	}

	bool MoveMember(ARoadTrip& Trip, FSurfer& S, float Dt)
	{
		const int32* Serial = BySurfer.Find(S.Id);
		if (!Serial) return false;
		FLiveSquad* Q = FindBySerial(*Serial);
		const FSquadMember* M = Q ? Q->Members.FindByPredicate([&S](const FSquadMember& X) { return X.Id == S.Id; }) : nullptr;
		if (!M) return false;
		if (M->bBowled) return true;
		if (Q->bBroken || Q->bOver) return false;

		ACrowd& C = *Trip.Crowd();
		const FName Who = Q->Info->Name;
		const FVector2f Car = Flat2(Trip.Car()->GetActorLocation());
		const float Dist = FVector2f::Distance(Car, S.Flat());
		const float CarSpeed = float(Trip.Car()->GetState().Velocity.Size2D());
		const float Usual = S.Info->Speed * 100.f * TripSettings::Speed * S.WalkShare(C.Clock());

		if (M->Role == 0)
		{
			// Some go about their own work once the car is near.
			if (Who == "BullRing")
			{
				// He charges from his place and walks back to it.
				FTripMind* Mind = Trip.Foes.Minds.Find(S.Id);
				if (Mind && (Mind->State || (Dist < 2900.f && Mind->Time >= Mind->Next))) return false;
				if (Mind) Mind->Time += Dt;
			}
			if (Who == "AnchorTrap") return false;
			if (Who == "BowlingAlley" && Dist < 1600.f) return false;
			if (Who == "BoxAmbush")
			{
				if (Dist < 900.f && CarSpeed < 650.f) return false;
				S.Vel = FVector::ZeroVector;
				S.StopUntil = C.Clock() + .1; S.StopClip = ESurferClip::Idle;
				return true;
			}
			if (Who == "MapDivers" && Dist < 3200.f)
			{
				// Off with the map, but not as fast as a car.
				const FVector2f Off = (S.Flat() - Car).GetSafeNormal();
				Trip.Foes.Walk(Trip, S, (Off + Perp2(Off) * .3f * FMath::Sin(Q->Age * 1.3f)).GetSafeNormal(), 1200.f * FMath::Min(TripSettings::Speed, 1.2f), Dt);
				return true;
			}
		}
		if (M->Role == 1 && (Who == "MapDivers" || Who == "PincerFlock")) return false; // Kites dive.
		// Whoever is at the car goes for it, as long as the others don't need him where he stands.
		if (Dist < 420.f && M->Role == 2) return false;

		FVector2f Slot = M->Slot;
		// The two wings close in, so there isn't forever to choose one.
		if (Who == "PincerFlock" && M->Role == 0) Slot.Y *= FMath::Clamp(1.25f - Q->Age * .06f, .3f, 1.f);
		const FVector2f To = WorldSlot(*Q, Slot) - S.Flat();
		const float Off = To.Size();
		Trip.Foes.Walk(Trip, S, Off > 55.f ? To / Off : Q->Forward, Off > 55.f ? FMath::Min(Off * 3.5f, FMath::Max(Usual * 2.2f, 700.f)) : 0.f, Dt);
		S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Q->Forward.Y, Q->Forward.X));
		return true;
	}

	/** Only what can be seen stops a weapon: a shield, a box, a helmet, the light and the bubble. */
	float WeaponMultiplier(const ARoadTrip& Trip, const FSurfer& S, FName Weapon) const
	{
		const int32* Serial = BySurfer.Find(S.Id);
		const FLiveSquad* Q = Serial ? FindBySerial(*Serial) : nullptr;
		const FSquadMember* M = Q ? Q->Members.FindByPredicate([&S](const FSquadMember& X) { return X.Id == S.Id; }) : nullptr;
		if (!M || Q->bBroken || Q->bOver || Weapon == "Ram") return 1.f;
		const FName Who = Q->Info->Name;
		if (InTheLight(Who, M->Role)) return .2f;
		if (Who == "ShieldWall" && M->Role != 2) return Front(*Q, Flat2(Trip.Car()->GetActorLocation())) > .05f ? .2f : 1.f;
		if (Who == "HelmetBus") return .45f;
		if (Who == "BoxAmbush" && M->Role == 0) return .2f;
		if (Who == "PinballPack" && M->Role == 1) return .15f;
		return 1.f;
	}

	void OnMemberDown(const FSurfer& S) { BySurfer.Remove(S.Id); }

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		TripSquads::PaintHud(P, Trip, W, H);
	}
};

static FTripSquads& Store() { static FTripSquads Only; return Only; }
FTripExtra& TheTripSquads() { return Store(); }

const TArray<FTripSquadInfo>& TripSquads::All()
{
	static TArray<FTripSquadInfo> List;
	if (List.Num()) return List;
	TripTables::Read(TEXT("trip_squads.csv"), [](const FDataRow& R)
	{
		FTripSquadInfo S;
		S.Name = R.Name("Name");
		S.Title = R.Text("Title");
		S.Answer = R.Text("Answer");
		S.Icon = R.Text("Icon");
		S.Lead = R.Name("Lead");
		S.LeadCount = R.Int("LeadCount");
		S.Escort = R.Name("Escort");
		S.EscortCount = R.Int("EscortCount");
		S.Support = R.Name("Support");
		S.SupportCount = R.Int("SupportCount");
		S.Range = FMath::Max(R.Num("Range"), 8.f);
		S.Cooldown = FMath::Max(R.Num("Cooldown"), .6f);
		S.BonusXp = R.Num("BonusXp");
		S.Color = HexColor(R.Text("Color"));
		List.Add(MoveTemp(S));
	});
	return List;
}

const FTripSquadInfo* TripSquads::Find(FName Name)
{
	return Name.IsNone() ? nullptr : All().FindByPredicate([Name](const FTripSquadInfo& S) { return S.Name == Name; });
}

bool TripSquads::IsSquad(FName Name) { return Find(Name) != nullptr; }
bool TripSquads::Send(ARoadTrip& Trip, FName Name) { return Store().SpawnSquad(Trip, Name); }
bool TripSquads::Move(ARoadTrip& Trip, FSurfer& S, float Dt) { return Store().MoveMember(Trip, S, Dt); }
bool TripSquads::Keeps(const FSurfer& S) { return Store().BySurfer.Contains(S.Id); }
float TripSquads::WeaponScale(const ARoadTrip& Trip, const FSurfer& S, FName Weapon) { return Store().WeaponMultiplier(Trip, S, Weapon); }

float TripSquads::PaceOf(const FSurfer& S, double Clock)
{
	const FTripSquads& St = Store();
	if (Clock < St.DrumUntil && FVector2f::DistSquared(S.Flat(), St.DrumAt) < St.DrumReach * St.DrumReach) return 1.55f;
	return 1.f;
}

void TripSquads::WentDown(ARoadTrip&, const FSurfer& S, const FDamageFrom&) { Store().OnMemberDown(S); }
void TripSquads::LeaveLand() { Store().ResetLive(); }

void TripSquads::PaintHud(const Sign::FPainter& P, const ARoadTrip& /*Trip*/, float W, float /*H*/)
{
	const FTripSquads& St = Store();
	if (St.BannerLeft <= 0.f || St.BannerTitle.IsEmpty()) return;
	const float Alpha = FMath::Clamp(St.BannerLeft * 1.4f, 0.f, 1.f);
	const float Wide = 430.f, High = 92.f;
	const FVector2f At(W - Wide - 30.f, TripExtras::PlaceRight(High));
	TripExtras::Cover(At, { Wide, High });
	const Sign::FPainter Q = P.Faded(Alpha);
	Q.Plate(Sign::EPlate::Navy, At, { Wide, High });
	if (!St.BannerIcon.IsEmpty() && Sign::HasPicture(St.BannerIcon)) Q.Image(St.BannerIcon, At + FVector2f(16.f, 14.f), { 64.f, 64.f });
	const float Tx = 94.f, Room = Wide - Tx - 18.f;
	Q.Text(St.BannerTitle, At + FVector2f(Tx, 12.f), Sign::EFont::Sign, TripSigns::Fit(St.BannerTitle, Sign::EFont::Sign, 28.f, Room), Sign::Mustard);
	Q.Text(St.BannerLine, At + FVector2f(Tx, 50.f), Sign::EFont::Bold, TripSigns::Fit(St.BannerLine, Sign::EFont::Bold, 20.f, Room), Sign::Cream);
	P.Layer = Q.Layer;
}

int32 TripSquads::ActiveCount() { return Store().Active.Num(); }
int32 TripSquads::ClearedCount() { return Store().Cleared; }
FName TripSquads::ActiveName() { return Store().Active.Num() && Store().Active[0].Info ? Store().Active[0].Info->Name : NAME_None; }
bool TripSquads::WasBroken(FName Name) { return Store().BrokenEver.Contains(Name); }
bool TripSquads::IsMember(int32 SurferId) { return Store().BySurfer.Contains(SurferId); }

bool TripSquads::KeySpot(const ARoadTrip& Trip, FName Name, FVector2f& OutPos, FVector2f& OutWay)
{
	const FTripSquads& St = Store();
	const FLiveSquad* Q = St.Active.FindByPredicate([Name](const FLiveSquad& X) { return X.Info && X.Info->Name == Name; });
	if (!Q) return false;
	OutWay = Q->Forward;
	for (const FSquadMember& M : Q->Members) if (M.Role == 0) if (const FSurfer* S = Trip.Crowd()->Find(M.Id); S && !S->bDead)
	{
		OutPos = S->Flat();
		return true;
	}
	OutPos = Q->Anchor;
	return true;
}

FVector2f TripSquads::Spot(FName Name, const FVector2f& Slot)
{
	const FLiveSquad* Q = Store().Active.FindByPredicate([Name](const FLiveSquad& X) { return X.Info && X.Info->Name == Name; });
	return Q ? FTripSquads::WorldSlot(*Q, Slot) : FVector2f::ZeroVector;
}
