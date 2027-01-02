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

	/** Formation offset (X = forward toward car, Y = right) for each squad and role. */
	FVector2f SlotFor(FName Squad, int32 Role, int32 Index, int32 Count)
	{
		const float Mid = Count > 1 ? float(Index) - float(Count - 1) * .5f : 0.f;
		if (Squad == "ShieldWall")
		{
			if (Role == 0) return FVector2f(240.f - FMath::Abs(Mid) * 45.f, Mid * 220.f);
			if (Role == 1) return FVector2f(-260.f, Mid * 280.f);
			return FVector2f(-30.f, (Index % 2 ? 1.f : -1.f) * (540.f + float(Index / 2) * 160.f));
		}
		if (Squad == "DrumLine")
		{
			if (Role == 0) return FVector2f(0.f, 0.f);
			const float A = float(Index) * UE_TWO_PI / float(FMath::Max(Count, 1));
			const float R = Role == 1 ? 320.f : 560.f;
			return FVector2f(FMath::Cos(A) * R, FMath::Sin(A) * R);
		}
		if (Squad == "MapDivers")
		{
			if (Role == 0) return FVector2f(-420.f, 680.f);
			if (Role == 1) return FVector2f(200.f, Mid * 320.f);
			return FVector2f(-320.f, 680.f + Mid * 210.f);
		}
		if (Squad == "TugOfWar")
		{
			if (Role == 0) return FVector2f(0.f, Index == 0 ? -950.f : 950.f);
			if (Role == 1) return FVector2f(0.f, Mid * 210.f);
			return FVector2f(-240.f, Mid * 420.f);
		}
		if (Squad == "HelmetBus")
		{
			if (Role == 0) return FVector2f(-300.f, Index == 0 ? -210.f : 210.f);
			if (Role == 1) return FVector2f(80.f, 0.f);
			return FVector2f(320.f - float(Index / 5) * 200.f, (float(Index % 5) - 2.f) * 190.f);
		}
		if (Squad == "BowlingAlley")
		{
			if (Role == 0) return FVector2f(460.f, Mid * 360.f);
			if (Role == 1) return FVector2f(-120.f - float(Index / 4) * 210.f, (float(Index % 4) - 1.5f) * 210.f);
			return FVector2f(-580.f, Mid * 230.f);
		}
		if (Squad == "BullRing")
		{
			if (Role == 0) return FVector2f(360.f, Mid * 520.f);
			if (Role == 1) return FVector2f(-180.f, Mid * 240.f);
			return FVector2f(-480.f, Mid * 340.f);
		}
		if (Squad == "AnchorTrap")
		{
			if (Role == 0) return FVector2f(420.f, Mid * 280.f);
			if (Role == 1) return FVector2f(-360.f, Mid * 360.f);
			return FVector2f(40.f, Mid * 300.f);
		}
		if (Squad == "BoxAmbush")
		{
			if (Role == 0) return FVector2f(280.f - FMath::Abs(Mid) * 90.f, Mid * 300.f);
			if (Role == 1) return FVector2f(-260.f, Mid * 290.f);
			return FVector2f(-520.f, Mid * 260.f);
		}
		if (Squad == "PinballPack")
		{
			if (Role == 1) return FVector2f(0.f, 0.f);
			const float A = float(Index) * UE_TWO_PI / float(FMath::Max(Count, 1));
			const float R = Role == 0 ? 340.f : 620.f;
			return FVector2f(FMath::Cos(A) * R, FMath::Sin(A) * R);
		}
		if (Squad == "PincerFlock")
		{
			if (Role == 0) { const float SideSign = Index < Count / 2 ? -1.f : 1.f; const int32 Local = Index % FMath::Max(Count / 2, 1); return FVector2f(220.f - float(Local) * 180.f, SideSign * (1150.f + float(Local) * 120.f)); }
			if (Role == 1) return FVector2f(350.f, Mid * 360.f);
			return FVector2f(-220.f, Mid * 360.f);
		}
		// BeachBully: VIP in centre, 4 Kitchen guards in a box around him, 2 WorriedMums behind.
		if (Role == 0) return FVector2f(0.f, 0.f);
		if (Role == 1) { static const FVector2f Box[4] = { { 260.f, -220.f }, { 260.f, 220.f }, { -220.f, -240.f }, { -220.f, 240.f } }; return Box[Index % 4]; }
		return FVector2f(-480.f, Mid * 340.f);
	}

	struct FSquadMember
	{
		int32 Id = 0;
		int32 Role = 0; // 0 = Lead, 1 = Escort, 2 = Support
		FVector2f Slot = FVector2f::ZeroVector;
		bool bBowled = false;
		FVector2f BowlWay = FVector2f(1.f, 0.f);
		float BowlLeft = 0.f;
	};

	struct FLiveSquad
	{
		int32 Serial = 0;
		const FTripSquadInfo* Info = nullptr;
		FVector2f Anchor = FVector2f::ZeroVector;
		FVector2f Forward = FVector2f(1.f, 0.f);
		TArray<FSquadMember> Members;
		float Age = 0.f, ActTimer = 0.f, RingTimer = 0.f, ShakeTimer = 0.f;
		bool bBroken = false;
		int32 LeadStart = 0, TotalStart = 0;
	};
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

	void BreakSquad(ARoadTrip& Trip, FLiveSquad& Q, const TCHAR* Callout, FName SoundName)
	{
		if (Q.bBroken) return;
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
				if (Role == 0 && (SquadName == "DrumLine" || SquadName == "MapDivers" || SquadName == "BeachBully")) S.Size *= 1.25f;
				if (SquadName == "HelmetBus" && Role != 0) S.Props |= SmallCrowd::HardHat;
				Q.Members.Add({ S.Id, Role, Slot, false, FVector2f(1.f, 0.f), 0.f });
				BySurfer.Add(S.Id, Q.Serial);
			}
		};
		AddRole(Info->Lead, Info->LeadCount, 0);
		AddRole(Info->Escort, Info->EscortCount, 1);
		AddRole(Info->Support, Info->SupportCount, 2);
		Q.LeadStart = Info->LeadCount;
		Q.TotalStart = Q.Members.Num();
		LastName = SquadName;

		BannerTitle = Info->Title;
		BannerLine = Info->Answer;
		BannerIcon = Info->Icon;
		BannerColor = Info->Color;
		BannerLeft = 5.5f;

		if (!Announced.Contains(SquadName))
		{
			Announced.Add(SquadName);
			Trip.Say(Info->Title + TEXT("   /   ") + Info->Answer);
		}
		else Trip.Say(Info->Title);
		Trip.Noise2D("WaveStart");
		return true;
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (BannerLeft > 0.f) BannerLeft = FMath::Max(0.f, BannerLeft - Dt);
		if (Active.IsEmpty() || !Trip.Car() || !Trip.Crowd()) return;

		ACrowd& C = *Trip.Crowd();
		const double Clock = C.Clock();
		const FBuggyState& CarState = Trip.Car()->GetState();
		const FVector2f CarPos = Flat2(Trip.Car()->GetActorLocation());
		const FVector2f CarVel = Flat2(CarState.Velocity);
		const float CarSpeed = CarVel.Size();

		for (int32 qi = Active.Num() - 1; qi >= 0; --qi)
		{
			FLiveSquad& Q = Active[qi];
			Q.Age += Dt;
			Q.RingTimer += Dt;
			Q.ActTimer -= Dt;

			// Prune dead members and compute centroid.
			FVector2f Sum = FVector2f::ZeroVector;
			int32 Alive = 0, Leads = 0, Escorts = 0;
			for (const FSquadMember& M : Q.Members)
			{
				if (const FSurfer* S = C.Find(M.Id); S && !S->bDead)
				{
					Sum += S->Flat();
					++Alive;
					if (M.Role == 0) ++Leads;
					else if (M.Role == 1) ++Escorts;
				}
			}
			const float FarAnchor = FVector2f::Distance(CarPos, Q.Anchor);
			if (Alive == 0 || Q.Age > 32.f || FarAnchor > 11500.f)
			{
				for (const FSquadMember& M : Q.Members) BySurfer.Remove(M.Id);
				Active.RemoveAtSwap(qi);
				continue;
			}
			const FVector2f Center = Sum / float(Alive);
			const FName SName = Q.Info->Name;

			// Advance squad anchor slowly toward the car while keeping readable orientation.
			const FVector2f ToCar = CarPos - Q.Anchor;
			const float DistToCar = ToCar.Size();
			const FVector2f WantFwd = ToCar.GetSafeNormal();
			const float TurnRate = (SName == "ShieldWall" || SName == "BeachBully") ? .42f : 1.5f;
			if (!WantFwd.IsNearlyZero())
			{
				const float Delta = FMath::FindDeltaAngleRadians(FMath::Atan2(Q.Forward.Y, Q.Forward.X), FMath::Atan2(WantFwd.Y, WantFwd.X));
				Q.Forward = Q.Forward.GetRotated(FMath::RadiansToDegrees(FMath::Clamp(Delta, -TurnRate * Dt, TurnRate * Dt)));
			}
			const float HoldDist = SName == "TugOfWar" ? 200.f : SName == "ShieldWall" ? 1100.f : 550.f;
			if (!Q.bBroken && DistToCar > HoldDist)
			{
				const float Advance = (SName == "DrumLine" ? 560.f : SName == "TugOfWar" ? 420.f : 440.f) * TripSettings::Speed;
				Q.Anchor += WantFwd * FMath::Min(Advance * Dt, DistToCar - HoldDist);
			}

			// Visual beacon on squad centre / key units.
			const bool bPulse = Q.RingTimer >= .65f;
			if (bPulse) Q.RingTimer = 0.f;

			// ---- Squad-specific synergies and driving answers ----
			if (SName == "ShieldWall")
			{
				// Draw glowing shield arc and check if driver flanked behind the wall.
				if (bPulse) Trip.Fx()->Ring(FVector(Q.Anchor.X, Q.Anchor.Y, Trip.FloorAt(Q.Anchor)), 520.f, Q.Info->Color, .55f);
				const float RearDot = FVector2f::DotProduct((CarPos - Q.Anchor).GetSafeNormal(), Q.Forward);
				if (!Q.bBroken && RearDot < .1f && DistToCar < 2800.f && CarSpeed > 550.f)
				{
					BreakSquad(Trip, Q, TEXT("Shield wall flanked!"), "Trick");
					for (const FSquadMember& M : Q.Members) if (FSurfer* S = C.Find(M.Id); S && !S->bDead)
					{
						C.Wear(*S, 2.2f, 5.f);
						if (M.Role == 1) { S->StopUntil = Clock + 2.5; S->StopClip = ESurferClip::Dazed; C.Hurt(*S, S->MaxHealth * .6f, { INDEX_NONE, "Ram" }); }
					}
				}
				// Throwers lob extra coordinated melons while shielded.
				if (!Q.bBroken && Leads > 0 && Q.ActTimer <= 0.f && DistToCar < 3800.f)
				{
					Q.ActTimer = Q.Info->Cooldown * .72f;
					for (const FSquadMember& M : Q.Members) if (M.Role == 1) if (FSurfer* S = C.Find(M.Id); S && !S->bDead)
					{
						const FVector2f Aim = CarPos + CarVel * .75f;
						Trip.Foes.Throw(Trip, S->Pos, Aim, 1.15f, 290.f, 5.5f, "ShieldWall", S->Id);
						Trip.Noise("MelonThrow", S->Pos);
						break;
					}
				}
			}
			else if (SName == "DrumLine")
			{
				FSurfer* Drummer = nullptr;
				for (const FSquadMember& M : Q.Members) if (M.Role == 0) if (FSurfer* S = C.Find(M.Id); S && !S->bDead) { Drummer = S; break; }
				if (Drummer && !Q.bBroken)
				{
					DrumAt = Drummer->Flat();
					DrumUntil = Clock + .25;
					DrumReach = Q.Info->Range * 100.f;
					const FVector Top = Drummer->Pos + FVector(0, 0, 260.);
					Trip.Fx()->LightBeam(Top, Top + FVector(0, 0, 850.), 42.f, Q.Info->Color, .85f, .45f);
					if (bPulse) Trip.Fx()->Disc(FVector(Drummer->Pos.X, Drummer->Pos.Y, Trip.FloorAt(Drummer->Flat())), 1100.f, Q.Info->Color, .22f);
					// Ramming the drummer silences the beat immediately.
					const float Gap = FVector2f::Distance(CarPos, Drummer->Flat());
					if (Gap < 420.f && (CarSpeed > 700.f || (Drummer->RammedUntil > 0. && Drummer->RammedUntil > Clock - .2)))
					{
						const FVector2f Knock = (CarVel.IsNearlyZero() ? (Drummer->Flat() - CarPos) : CarVel).GetSafeNormal() * 950.f;
						Drummer->Kick = FVector(Knock.X, Knock.Y, 680.);
						C.Hurt(*Drummer, Drummer->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
						BreakSquad(Trip, Q, TEXT("Drummer silenced!"), "BoltStun");
						for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
						{
							O->StopUntil = Clock + 3.0; O->StopClip = ESurferClip::Dazed;
							C.Wear(*O, 2.2f, 5.f);
						}
					}
				}
			}
			else if (SName == "MapDivers")
			{
				FSurfer* Scout = nullptr;
				for (const FSquadMember& M : Q.Members) if (M.Role == 0) if (FSurfer* S = C.Find(M.Id); S && !S->bDead) { Scout = S; break; }
				if (Scout && !Q.bBroken)
				{
					const FVector Top = Scout->Pos + FVector(0, 0, 240.);
					Trip.Fx()->LightBeam(Top, Top + FVector(0, 0, 950.), 46.f, Q.Info->Color, .9f, .5f);
					if (bPulse) Trip.Fx()->Ring(Scout->Pos, 320.f, Q.Info->Color, .5f);
					const float Gap = FVector2f::Distance(CarPos, Scout->Flat());
					if (Gap < 480.f && CarSpeed > 650.f)
					{
						C.Hurt(*Scout, Scout->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
					}
					// While scout holds the map, kites drop tight dive circles rapidly.
					if (Q.ActTimer <= 0.f && DistToCar < 4200.f)
					{
						Q.ActTimer = Q.Info->Cooldown * .65f;
						Trip.Foes.Mark(Trip, FTripDanger::EKind::Circle, CarPos + CarVel * .55f, 300.f, 1.05f, 6.f, "MapDivers", Scout->Id);
					}
				}
				else if (!Scout && !Q.bBroken)
				{
					BreakSquad(Trip, Q, TEXT("Map lost! The kites scatter!"), "Trick");
					for (const FSquadMember& M : Q.Members) if (M.Role == 1) if (FSurfer* K = C.Find(M.Id); K && !K->bDead)
					{
						C.Leave(*K, 0.f);
					}
				}
			}
			else if (SName == "TugOfWar")
			{
				FSurfer* Left = nullptr;
				FSurfer* Right = nullptr;
				for (const FSquadMember& M : Q.Members) if (M.Role == 0) if (FSurfer* S = C.Find(M.Id); S && !S->bDead)
				{
					if (!Left) Left = S; else Right = S;
				}
				if (Left && Right && !Q.bBroken)
				{
					const FVector2f A = Left->Flat(), B = Right->Flat(), AB = B - A;
					const float Len = FMath::Max(AB.Size(), 1.f);
					Trip.Fx()->Beam(Left->Pos + FVector(0, 0, 110.), Right->Pos + FVector(0, 0, 110.), 26.f, Q.Info->Color, .95f);
					const float T = FMath::Clamp(FVector2f::DotProduct(CarPos - A, AB) / (Len * Len), 0.f, 1.f);
					const FVector2f Closest = A + AB * T;
					const float RopeGap = FVector2f::Distance(CarPos, Closest);
					if (RopeGap < 260.f && T > .12f && T < .88f)
					{
						if (CarState.bBoosting || CarSpeed > 1550.f)
						{
							// Boost straight through the rope snaps it and slams both sides together!
							BreakSquad(Trip, Q, TEXT("ROPE SNAPPED!"), "LinkZap");
							const FVector2f Mid = (A + B) * .5f;
							for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
							{
								const FVector2f In = (Mid - O->Flat()).GetSafeNormal() * 1100.f;
								O->Kick = FVector(In.X, In.Y, 720.);
								C.Hurt(*O, O->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
							}
						}
						else if (Q.ActTimer <= 0.f)
						{
							Q.ActTimer = 1.1f;
							Trip.Car()->Bump(.35f, 3.f);
							Trip.Foes.Hit(Trip, 10.f, "TugOfWar", Closest, 450.f);
							Trip.Noise("Ram", Trip.Car()->GetActorLocation());
						}
					}
				}
			}
			else if (SName == "HelmetBus")
			{
				if (!Q.bBroken && Leads > 0)
				{
					// Moms continuously refresh helmets and heal the carrier while alive.
					if (Q.ActTimer <= 0.f)
					{
						Q.ActTimer = Q.Info->Cooldown;
						for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
						{
							if (M.Role != 0) O->Props |= SmallCrowd::HardHat;
							if (M.Role == 1) O->Health = FMath::Min(O->MaxHealth, O->Health + O->MaxHealth * .08f);
						}
						Trip.Fx()->Ring(FVector(Center.X, Center.Y, Trip.FloorAt(Center)), 850.f, Q.Info->Color, .5f);
						Trip.Noise("MumDress", FVector(Center.X, Center.Y, Trip.FloorAt(Center)));
					}
					for (const FSquadMember& M : Q.Members) if (M.Role == 0) if (FSurfer* Mum = C.Find(M.Id); Mum && !Mum->bDead)
					{
						const FVector Top = Mum->Pos + FVector(0, 0, 220.);
						Trip.Fx()->LightBeam(Top, Top + FVector(0, 0, 650.), 32.f, Q.Info->Color, .75f, .4f);
						if (FVector2f::Distance(CarPos, Mum->Flat()) < 480.f && CarSpeed > 650.f)
							C.Hurt(*Mum, Mum->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
					}
				}
				else if (!Q.bBroken && Leads == 0)
				{
					BreakSquad(Trip, Q, TEXT("No more helmets!"), "Trick");
					for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
					{
						O->Props &= ~SmallCrowd::HardHat;
						C.Wear(*O, 2.2f, 5.f);
						if (M.Role == 1) C.Hurt(*O, O->MaxHealth * .5f, { INDEX_NONE, "Ram" });
					}
				}
			}
			else if (SName == "BowlingAlley")
			{
				for (FSquadMember& M : Q.Members)
				{
					FSurfer* S = C.Find(M.Id);
					if (!S || S->bDead) continue;
					if (M.Role == 0 && !M.bBowled)
					{
						if (bPulse) Trip.Fx()->Ring(S->Pos, 240.f, Q.Info->Color, .45f);
						const float Gap = FVector2f::Distance(CarPos, S->Flat());
						if (Gap < 420.f && (CarSpeed > 700.f || (S->RammedUntil > 0. && S->RammedUntil > Clock - .2)))
						{
							M.bBowled = true;
							M.BowlLeft = 1.6f;
							// Bowl straight back through the squad behind him!
							FVector2f Aim = (Q.Anchor - S->Flat()).GetSafeNormal();
							if (Aim.IsNearlyZero()) Aim = CarVel.GetSafeNormal();
							if (Aim.IsNearlyZero()) Aim = -Q.Forward;
							M.BowlWay = Aim;
							Trip.Noise("PinballBumper", S->Pos);
							BreakSquad(Trip, Q, TEXT("STRIKE! Bowling through their pack!"), "PinballBumper");
						}
					}
					else if (M.bBowled)
					{
						M.BowlLeft -= Dt;
						Trip.Foes.Walk(Trip, *S, M.BowlWay, 2600.f, Dt, true);
						for (const FSquadMember& Other : Q.Members) if (Other.Id != M.Id) if (FSurfer* O = C.Find(Other.Id); O && !O->bDead)
						{
							if (FVector2f::Distance(S->Flat(), O->Flat()) < 480.f)
							{
								O->Kick = FVector(M.BowlWay.X * 1000.f, M.BowlWay.Y * 1000.f, 700.f);
								C.Hurt(*O, O->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
							}
						}
						if (M.BowlLeft <= 0.f) C.Hurt(*S, S->MaxHealth * 3.f, { INDEX_NONE, "Ram" });
					}
				}
			}
			else if (SName == "BullRing")
			{
				// Charging bulls trample their own rubber/box crew when the driver sidesteps!
				for (const FSquadMember& M : Q.Members) if (M.Role == 0) if (FSurfer* Bull = C.Find(M.Id); Bull && !Bull->bDead)
				{
					const float BullSpeed = float(Bull->Vel.Size2D());
					if (BullSpeed > 1300.f)
					{
						int32 Trampled = 0;
						for (const FSquadMember& Ally : Q.Members) if (Ally.Role != 0) if (FSurfer* O = C.Find(Ally.Id); O && !O->bDead)
						{
							if (FVector2f::Distance(Bull->Flat(), O->Flat()) < 360.f)
							{
								O->Kick = FVector(Bull->Vel.X * .6, Bull->Vel.Y * .6, 650.);
								C.Hurt(*O, O->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
								++Trampled;
							}
						}
						if (Trampled > 0 && !Q.bBroken)
						{
							BreakSquad(Trip, Q, TEXT("Ole! Bull bowled over his own crew!"), "PinballBonk");
							Bull->StopUntil = Clock + 3.0; Bull->StopClip = ESurferClip::Dazed;
							C.Wear(*Bull, 2.5f, 5.f);
						}
					}
					// If bull is dizzy, ramming him finishes him fast.
					if (Clock < Bull->StopUntil && FVector2f::Distance(CarPos, Bull->Flat()) < 420.f && CarSpeed > 600.f)
					{
						C.Hurt(*Bull, Bull->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
						if (!Q.bBroken) BreakSquad(Trip, Q, TEXT("Matador finish!"), "Trick");
					}
				}
				// Also reward clean sidestep when car keeps speed perpendicular to bulls' heading.
				if (!Q.bBroken && Q.Age > 1.2f && CarSpeed > 900.f)
				{
					const float SideDot = FMath::Abs(FVector2f::DotProduct(CarVel.GetSafeNormal(), Perp2(Q.Forward)));
					if (SideDot > .6f && DistToCar < 3800.f)
					{
						Q.ShakeTimer += Dt;
						if (Q.ShakeTimer > .75f)
						{
							BreakSquad(Trip, Q, TEXT("Bulls baited into their own crew!"), "PinballBonk");
							for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
							{
								if (M.Role != 0) C.Hurt(*O, O->MaxHealth * 2.f, { INDEX_NONE, "Ram" });
								else { O->StopUntil = Clock + 3.0; O->StopClip = ESurferClip::Dazed; C.Wear(*O, 2.5f, 5.f); }
							}
						}
					}
				}
			}
			else if (SName == "AnchorTrap")
			{
				// Drifting or boosting flings hitchhikers back into the MelonDads!
				const bool bShake = CarState.bDrifting || CarState.bBoosting;
				Q.ShakeTimer = bShake ? Q.ShakeTimer + Dt : FMath::Max(0.f, Q.ShakeTimer - Dt);
				if (!Q.bBroken && Q.ShakeTimer > .45f && DistToCar < 3200.f)
				{
					BreakSquad(Trip, Q, TEXT("Hitchhikers flung back at the throwers!"), "HitchOff");
					for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
					{
						if (M.Role == 0) { C.LetGo(*O, FVector(0, 0, 750)); C.Hurt(*O, O->MaxHealth * 2.5f, { INDEX_NONE, "Ram" }); }
						else if (M.Role == 1) { O->StopUntil = Clock + 2.5; O->StopClip = ESurferClip::Dazed; C.Wear(*O, 2.5f, 5.f); C.Hurt(*O, O->MaxHealth * .6f, { INDEX_NONE, "Ram" }); }
					}
				}
				// While car is slow, throwers punish hard.
				if (!Q.bBroken && CarSpeed < 650.f && Q.ActTimer <= 0.f && DistToCar < 3600.f)
				{
					Q.ActTimer = Q.Info->Cooldown * .6f;
					for (const FSquadMember& M : Q.Members) if (M.Role == 1) if (FSurfer* Dad = C.Find(M.Id); Dad && !Dad->bDead)
					{
						Trip.Foes.Throw(Trip, Dad->Pos, CarPos, 1.05f, 300.f, 6.f, "AnchorTrap", Dad->Id);
						Trip.Noise("MelonThrow", Dad->Pos);
						break;
					}
				}
			}
			else if (SName == "BoxAmbush")
			{
				// Sweeping wide past the box ring at high speed springs the boxes into empty air and scatters the geese.
				if (!Q.bBroken && CarSpeed > 1050.f && DistToCar > 800.f && DistToCar < 2500.f)
				{
					const float Tangential = FMath::Abs(FVector2f::DotProduct(CarVel.GetSafeNormal(), Perp2(Q.Forward)));
					if (Tangential > .55f) Q.ShakeTimer += Dt;
					if (Q.ShakeTimer > .55f)
					{
						BreakSquad(Trip, Q, TEXT("Ambush sprung on empty air!"), "SneakCaught");
						for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
						{
							if (M.Role == 0) C.Hurt(*O, O->MaxHealth * 2.f, { INDEX_NONE, "Ram" });
							else { O->WrongUntil = Clock + 3.0; C.Wear(*O, 2.2f, 5.f); }
						}
					}
				}
			}
			else if (SName == "PinballPack")
			{
				// Boost-ramming into the rubber bumper ring triggers a pinball chain reaction into the carrier!
				if (!Q.bBroken && (CarState.bBoosting || CarSpeed > 1450.f))
				{
					bool bHitRing = false;
					for (const FSquadMember& M : Q.Members) if (M.Role == 0) if (FSurfer* Rub = C.Find(M.Id); Rub && !Rub->bDead)
					{
						if (FVector2f::Distance(CarPos, Rub->Flat()) < 420.f) { bHitRing = true; break; }
					}
					if (bHitRing)
					{
						BreakSquad(Trip, Q, TEXT("PINBALL STRIKE! Rubber ring shattered!"), "PinballBumper");
						for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
						{
							const FVector2f Bounce = (O->Flat() - CarPos).GetSafeNormal() * 1100.f;
							O->Kick = FVector(Bounce.X, Bounce.Y, 720.);
							C.Hurt(*O, O->MaxHealth * (M.Role == 1 ? .85f : 2.5f), { INDEX_NONE, "Ram" });
							C.Wear(*O, 2.2f, 5.f);
						}
					}
				}
			}
			else if (SName == "PincerFlock")
			{
				// Cutting sharply through one goose wing leaves the other behind and exposes grounded kites!
				if (!Q.bBroken)
				{
					FVector2f LeftSum = FVector2f::ZeroVector, RightSum = FVector2f::ZeroVector;
					int32 LeftN = 0, RightN = 0;
					for (const FSquadMember& M : Q.Members) if (M.Role == 0) if (const FSurfer* G = C.Find(M.Id); G && !G->bDead)
					{
						if (M.Slot.Y < 0.f) { LeftSum += G->Flat(); ++LeftN; } else { RightSum += G->Flat(); ++RightN; }
					}
					const float DL = LeftN ? FVector2f::Distance(CarPos, LeftSum / float(LeftN)) : 9999.f;
					const float DR = RightN ? FVector2f::Distance(CarPos, RightSum / float(RightN)) : 9999.f;
					const bool bCutOneWing = CarSpeed > 800.f && ((DL < 850.f && DR > DL + 550.f) || (DR < 850.f && DL > DR + 550.f));
					if (bCutOneWing)
					{
						BreakSquad(Trip, Q, TEXT("Wing broken! Kites grounded!"), "GooseHonk");
						const bool bHitLeft = DL < DR;
						for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
						{
							if (M.Role == 0 && ((M.Slot.Y < 0.f) == bHitLeft)) C.Hurt(*O, O->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
							else if (M.Role == 1) { O->Lift = 0.f; O->DownUntil = Clock + 3.5; O->DownTaken = 2.4f; O->StopUntil = Clock + 2.5; O->StopClip = ESurferClip::Dazed; }
						}
					}
					else if (Q.ActTimer <= 0.f && DistToCar < 3600.f)
					{
						Q.ActTimer = Q.Info->Cooldown * .7f;
						Trip.Foes.Mark(Trip, FTripDanger::EKind::Circle, CarPos + CarVel * .4f, 310.f, 1.0f, 6.f, "PincerFlock", 0);
					}
				}
			}
			else if (SName == "BeachBully")
			{
				FSurfer* Vip = nullptr;
				for (const FSquadMember& M : Q.Members) if (M.Role == 0) if (FSurfer* S = C.Find(M.Id); S && !S->bDead) { Vip = S; break; }
				if (Vip && !Q.bBroken)
				{
					const FVector Top = Vip->Pos + FVector(0, 0, 250.);
					Trip.Fx()->LightBeam(Top, Top + FVector(0, 0, 950.), 46.f, Q.Info->Color, .95f, .5f);
					if (FVector2f::Distance(CarPos, Vip->Flat()) < 400.f && CarSpeed > 650.f)
					{
						C.Hurt(*Vip, Vip->MaxHealth * 2.5f, { INDEX_NONE, "Ram" });
					}
				}
				else if (!Vip && !Q.bBroken)
				{
					BreakSquad(Trip, Q, TEXT("VIP busted! Jackpot dropped!"), "ComberBursts");
					Trip.DropXp(FVector(Q.Anchor.X, Q.Anchor.Y, Trip.FloorAt(Q.Anchor)), 35.f);
					for (const FSquadMember& M : Q.Members) if (FSurfer* O = C.Find(M.Id); O && !O->bDead)
					{
						O->StopUntil = Clock + 2.8; O->StopClip = ESurferClip::Dazed;
						C.Wear(*O, 2.3f, 5.f);
					}
				}
			}
		}
	}

	bool MoveMember(ARoadTrip& Trip, FSurfer& S, float Dt)
	{
		const int32* SerialPtr = BySurfer.Find(S.Id);
		if (!SerialPtr) return false;
		FLiveSquad* Q = FindBySerial(*SerialPtr);
		if (!Q || Q->bBroken) return false;
		const FSquadMember* Member = Q->Members.FindByPredicate([&S](const FSquadMember& M) { return M.Id == S.Id; });
		if (!Member) return false;
		if (Member->bBowled) return true; // Step() drives the bowled roller

		const FName SName = Q->Info->Name;
		const FVector2f CarPos = Flat2(Trip.Car()->GetActorLocation());
		const float Dist = FVector2f::Distance(CarPos, S.Flat());

		// Roles that have their own specialized job in TripFoes keep doing it when close,
		// except formation-anchored units that hold their tactical shape.
		if (SName == "BullRing" && Member->Role == 0) return false; // Bulls use TripFoes::Bull charge
		if (SName == "AnchorTrap" && Member->Role == 0) return false; // Hitchhikers rush & board
		if (SName == "MapDivers" && Member->Role == 1) return false; // Kites dive
		if (SName == "PincerFlock" && Member->Role == 1) return false; // Kites dive
		if (SName == "BowlingAlley" && Member->Role == 0 && Dist < 1400.f) return false;

		// Hold tactical formation slot around Q.Anchor.
		if (Dist < 420.f && SName != "TugOfWar" && SName != "MapDivers") return false;
		const FVector2f Goal = WorldSlot(*Q, Member->Slot);
		const FVector2f ToGoal = Goal - S.Flat();
		const float Off = ToGoal.Size();
		const float BasePace = S.Info->Speed * 100.f * TripSettings::Speed * S.WalkShare(Trip.Crowd()->Clock()) * 1.35f;
		if (Off > 55.f) Trip.Foes.Walk(Trip, S, ToGoal / Off, FMath::Min(Off * 3.5f, BasePace * 1.6f), Dt);
		else Trip.Foes.Walk(Trip, S, Q->Forward, 0.f, Dt);
		S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Q->Forward.Y, Q->Forward.X));
		return true;
	}

	float WeaponMultiplier(const ARoadTrip& Trip, const FSurfer& S, FName /*Weapon*/) const
	{
		const int32* SerialPtr = BySurfer.Find(S.Id);
		if (!SerialPtr) return 1.f;
		const FLiveSquad* Q = FindBySerial(*SerialPtr);
		if (!Q) return 1.f;
		const FSquadMember* M = Q->Members.FindByPredicate([&S](const FSquadMember& X) { return X.Id == S.Id; });
		if (!M) return 1.f;
		if (Q->bBroken) return 1.5f;

		const FName SName = Q->Info->Name;
		const FVector2f CarPos = Flat2(Trip.Car()->GetActorLocation());
		if (SName == "ShieldWall")
		{
			const float FrontDot = FVector2f::DotProduct((CarPos - Q->Anchor).GetSafeNormal(), Q->Forward);
			if (FrontDot > .05f && CountRole(Trip, *Q, 0) > 0) return M->Role == 1 ? .12f : M->Role == 0 ? .35f : .7f;
			return 1.8f;
		}
		if (SName == "DrumLine") return M->Role == 0 ? .22f : .55f;
		if (SName == "MapDivers") return M->Role == 1 ? .3f : .9f;
		if (SName == "TugOfWar") return M->Role == 0 ? .2f : .45f;
		if (SName == "HelmetBus") return (M->Role == 1 && CountRole(Trip, *Q, 0) > 0) ? .25f : 1.f;
		if (SName == "BowlingAlley") return M->Role != 0 ? .4f : .75f;
		if (SName == "BullRing") return M->Role == 0 ? .35f : .6f;
		if (SName == "AnchorTrap") return M->Role == 1 ? .3f : .85f;
		if (SName == "BoxAmbush") return M->Role == 0 ? .22f : .55f;
		if (SName == "PinballPack") return (M->Role == 1 && CountRole(Trip, *Q, 0) >= 4) ? .2f : .45f;
		if (SName == "PincerFlock") return M->Role == 1 ? .3f : .7f;
		if (SName == "BeachBully")
		{
			const float FrontDot = FVector2f::DotProduct((CarPos - Q->Anchor).GetSafeNormal(), Q->Forward);
			if (M->Role == 0 && FrontDot > -.05f && CountRole(Trip, *Q, 1) >= 2) return .18f;
			return M->Role == 1 ? .45f : 1.f;
		}
		return 1.f;
	}

	void OnMemberDown(ARoadTrip& Trip, const FSurfer& S, const FDamageFrom& /*From*/)
	{
		const int32* SerialPtr = BySurfer.Find(S.Id);
		if (!SerialPtr) return;
		FLiveSquad* Q = FindBySerial(*SerialPtr);
		BySurfer.Remove(S.Id);
		if (!Q || Q->bBroken) return;
		const FSquadMember* M = Q->Members.FindByPredicate([&S](const FSquadMember& X) { return X.Id == S.Id; });
		if (!M) return;

		const FName SName = Q->Info->Name;
		if (SName == "MapDivers" && M->Role == 0)
		{
			BreakSquad(Trip, *Q, TEXT("Map lost! The kites scatter!"), "Trick");
			for (const FSquadMember& O : Q->Members) if (O.Role == 1) if (FSurfer* K = Trip.Crowd()->Find(O.Id); K && !K->bDead) Trip.Crowd()->Leave(*K, 0.f);
		}
		else if (SName == "DrumLine" && M->Role == 0)
		{
			BreakSquad(Trip, *Q, TEXT("Drummer silenced!"), "BoltStun");
			const double Until = Trip.Crowd()->Clock() + 3.0;
			for (const FSquadMember& O : Q->Members) if (FSurfer* X = Trip.Crowd()->Find(O.Id); X && !X->bDead) { X->StopUntil = Until; X->StopClip = ESurferClip::Dazed; Trip.Crowd()->Wear(*X, 2.2f, 5.f); }
		}
		else if (SName == "BeachBully" && M->Role == 0)
		{
			BreakSquad(Trip, *Q, TEXT("VIP busted! Jackpot dropped!"), "ComberBursts");
			Trip.DropXp(S.Pos, 35.f);
			const double Until = Trip.Crowd()->Clock() + 2.8;
			for (const FSquadMember& O : Q->Members) if (FSurfer* X = Trip.Crowd()->Find(O.Id); X && !X->bDead) { X->StopUntil = Until; X->StopClip = ESurferClip::Dazed; Trip.Crowd()->Wear(*X, 2.3f, 5.f); }
		}
		else if (SName == "HelmetBus" && M->Role == 0 && CountRole(Trip, *Q, 0) == 0)
		{
			BreakSquad(Trip, *Q, TEXT("No more helmets!"), "Trick");
			for (const FSquadMember& O : Q->Members) if (FSurfer* X = Trip.Crowd()->Find(O.Id); X && !X->bDead)
			{
				X->Props &= ~SmallCrowd::HardHat;
				Trip.Crowd()->Wear(*X, 2.2f, 5.f);
			}
		}
	}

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

void TripSquads::WentDown(ARoadTrip& Trip, const FSurfer& S, const FDamageFrom& From) { Store().OnMemberDown(Trip, S, From); }
void TripSquads::LeaveLand() { Store().ResetLive(); }

void TripSquads::PaintHud(const Sign::FPainter& P, const ARoadTrip& /*Trip*/, float W, float /*H*/)
{
	const FTripSquads& St = Store();
	if (St.BannerLeft <= 0.f || St.BannerTitle.IsEmpty()) return;
	const float Alpha = FMath::Clamp(St.BannerLeft * 1.4f, 0.f, 1.f);
	const float Wide = 430.f, High = 92.f;
	const FVector2f At(W - Wide - 26.f, 26.f);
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
