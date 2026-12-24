#include "FxField.h"
#include "RoundGame.h"
#include "WeaponCarPart.h"

/**
 * Gulp, the mini evolution of the inflatable flamingo. He has found the buffet: his neck shoots out, swallows a surfer whole, and the lump squeaks down into his belly.
 * When he's full he burps them all out over the biggest crowd. Nobody can be inside for longer than anybody may be held, so he also burps when it takes too long.
 */
class FGulpAct : public FCarPartAct
{
	/** Somebody he ate. Size is how big he was before. */
	struct FLunch { int32 Id = 0; float Size = 1; };
	/** One neck on its way out and back, with whoever is in the beak or on the way down. */
	struct FReach { FShot W; int32 Target = 0; FLunch Guest; float T = 0; bool bBit = false; FVector Way = FVector::ZeroVector; FPropMemo Memo; };
	struct FFlight { FShot W; int32 Id = 0; FVector From, To; float T = 0; };
	static constexpr int32 Heads = 3, Belly = 5;
	FReach Necks[Heads];
	bool bOut[Heads] = {};
	TArray<FLunch> Inside;
	TArray<FFlight> Flights;
	/** When the first one of this meal was bitten. */
	double First = 0, Swallowed = -100;
	/** Seconds into the burp, or below 0. */
	float BurpT = -1.f, BurpYaw = 0.f;
	bool bLetGo = false;
	FShot BurpShot;
	FPropMemo Body, Small[Heads], Long, Word;

	/** From the art, at 24 a second: the beak shuts on frame 7, the guest is out of sight on 16, the lump arrives on 29. The burp lets go on frame 21. */
	static constexpr float Bites = 6 / 24.f, Hides = 15 / 24.f, Arrives = 28 / 24.f, LetsGo = 20 / 24.f;
	static constexpr float Flying = 0.8f, Dizzy = 1.f;
	/** The beak of the long neck is about this far out when he lets go, in cm. */
	static constexpr float BeakOut = 410.f;
	/** Size 1 of the blast is this many metres long. */
	static constexpr float BlastLong = 7.f;
	static constexpr ESurferClip InBeak = WeaponClips::Gulped<ESurferClip>(), InAir = WeaponClips::Burped<ESurferClip>();
	static inline const FLinearColor Green = FLinearColor(0.45f, 0.9f, 0.2f);

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber Room = FTrickNumber(TEXT("Room"), 5.f); // surfers until he's full. The belly shows up to five
	static inline FTrickNumber Patience = FTrickNumber(TEXT("Patience"), 2.9f); // s after the first bite, then he burps with fewer. More doesn't fit into the six seconds they may be held
	static inline FTrickNumber GuestDamage = FTrickNumber(TEXT("GuestDamage"), 2.f); // whoever was inside, when he lands, as a share of Damage
	static inline FTrickNumber BurpDamage = FTrickNumber(TEXT("BurpDamage"), 1.5f); // whoever is hit by the burp, as a share of Damage
	static inline FTrickNumber BurpLong = FTrickNumber(TEXT("BurpLong"), 7.f); // m, at the Reach of level 5. Bigger area comes on top
	static inline FTrickNumber BurpWide = FTrickNumber(TEXT("BurpWide"), 5.f); // m
	static inline FTrickNumber UsualReach = FTrickNumber(TEXT("UsualReach"), 12.f); // m, that Reach
	static inline FTrickNumber SnapWide = FTrickNumber(TEXT("SnapWide"), 3.f); // m, whoever stands this close to somebody he bites gets a peck. 0 is nobody
	/** From the F1 menu. */
	static inline bool bBurpNow = false;

	virtual TArray<FName> Pieces() const override { return { "Gulp", "Gulp_Head_1", "Gulp_Head_2", "Gulp_Head_3", "Gulp_HitchArms", "GulpNeck", "BurpBlast", "BurpWord" }; }
	virtual bool OwnPart() const override { return true; }
	virtual void Clear() override { for (bool& b : bOut) b = false; Inside.Reset(); Flights.Reset(); BurpT = -1.f; First = 0; Swallowed = -100; bBurpNow = false; }

	/** Every shot is one more surfer, as long as a head is free and there is room. */
	virtual bool Fire(const FShot& W) override
	{
		// While he burps with the middle head, the other two are already hungry again.
		const bool bBurps = BurpT >= 0.f;
		if ((bBurps && !bLetGo) || !Car() || SinceEvolved() < ClipSeconds("Gulp", "Gulp_Appear")) return false;
		bool bAny = false;
		for (int32 n = FMath::Max(W.Count - Heads + 1, 1); n > 0 && !Full(); --n)
		{
			int32 h = bBurps ? 1 : 0;
			while (h < Heads && bOut[h]) ++h;
			if (h == Heads) break;
			TArray<FSurfer*> List = Near(CarAt(), W.Reach, W);
			List.RemoveAll([this](const FSurfer* S) { return S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || Wanted(S->Id); });
			// Whoever fits comes first, and the close ones before the others.
			const FSurfer* S = Choose(List, 12, [&](const FSurfer& O) { return (CanGrab(O) ? 3.f : 0.f) - FVector2f::Distance(O.Flat(), CarFlat()) / W.Reach; });
			if (!S) break;
			bOut[h] = bAny = true;
			Necks[h] = FReach();
			Necks[h].W = W; Necks[h].Target = S->Id; Necks[h].Way = S->Pos + Skyward(100.f * S->Size) - Collar(h);
			Say("gulp_swallow", CarAt());
		}
		return bAny;
	}

	virtual void Move(float Dt) override
	{
		if (WatchPart()) Say("gulp_appears", CarAt());
		if (!IsOn() || !Car()) { SpitOut(); return; }
		for (int32 h = 0; h < Heads; ++h) if (bOut[h]) Swallow(h, Dt);

		Inside.RemoveAll([this](const FLunch& L) { return !Hide(L); });

		if (BurpT < 0.f)
		{
			bool bBusy = false;
			for (const bool b : bOut) bBusy |= b;
			if (!bBusy && (bBurpNow || (Inside.Num() && (Full() || Now() - First > Waits())))) StartBurp();
			bBurpNow = false;
		}
		else
		{
			BurpT += Dt;
			if (!bLetGo && BurpT < LetsGo) BurpYaw += FMath::FindDeltaAngleDegrees(BurpYaw, Thick(BurpShot)) * FMath::Min(Dt * 3.f, 1.f);
			if (!bLetGo && BurpT >= LetsGo) { bLetGo = true; Burp(); }
			if (BurpT >= ClipSeconds("Gulp", "Gulp_Burp")) BurpT = -1.f;
		}
		Fly(Dt);
	}

	virtual void Draw() override
	{
		if (!PartShown()) return;
		const FTransform At = PartNow();
		float Time; const FName Clip = BodyClip(Time);
		Put("Gulp", At, Clip, Time, &Body);
		if (FMath::Abs(BodyNow().InverseTransformPosition(At.GetLocation()).Y) > 200.) Put("Gulp_HitchArms", At); // he sits on a bumper
		static const FName Little[Heads] = { "Gulp_Head_1", "Gulp_Head_2", "Gulp_Head_3" };
		for (int32 h = 0; h < Heads; ++h)
		{
			// The small head is gone while its long neck is out. For the burp that's the one in the middle.
			if (bOut[h]) Put("GulpNeck", NeckNow(h), "GulpNeck_Swallow", Necks[h].T, &Necks[h].Memo);
			else if (h || BurpT < 0.f) Put(Little[h], At, Clip, Time, &Small[h]);
		}
		if (BurpT < 0.f) return;
		Put("GulpNeck", LongNeck(), "GulpNeck_Burp", BurpT, &Long);
		if (const float Ago = BurpT - LetsGo; Ago >= 0.f && Ago < ClipSeconds("BurpWord", "Burp_Word"))
		{
			const FVector P = CarAt() + Skyward(430);
			Put("BurpWord", FTransform(FPropArt::Facing(YawAlong(Car()->CameraPlace().GetLocation() - P)), P, FVector(0.6)), "Burp_Word", Ago, &Word);
		}
	}

private:
	static bool HasClip(const FSurfer& S) { return InBeak != ESurferClip::Num && S.Kind == 0; }
	bool Wanted(int32 Id) const { for (int32 h = 0; h < Heads; ++h) if (bOut[h] && Necks[h].Target == Id) return true; return false; }
	/** Whoever is still on the way counts too, and he stops eating when it takes too long. */
	bool Full() const
	{
		int32 N = Inside.Num();
		for (int32 h = 0; h < Heads; ++h) N += bOut[h] && (!Necks[h].bBit || Necks[h].Guest.Id);
		return N >= FMath::Clamp(FMath::RoundToInt(Tuned(Room)), 1, 12) || (Inside.Num() && Now() - First > Waits());
	}
	/** Swallowing, burping and flying have to fit into the seconds somebody may be held. */
	float Waits() const { return FMath::Min(Tuned(Patience), LongestHold - 32 / 24.f - LetsGo - Flying - 0.1f); }

	FName BodyClip(float& Time) const
	{
		static const FName Idles[Belly + 1] = { "Gulp_Idle_0", "Gulp_Idle_1", "Gulp_Idle_2", "Gulp_Idle_3", "Gulp_Idle_4", "Gulp_Idle_5" };
		static const FName Swallows[Belly] = { "Gulp_Swallow_1", "Gulp_Swallow_2", "Gulp_Swallow_3", "Gulp_Swallow_4", "Gulp_Swallow_5" };
		if (BurpT >= 0.f) { Time = BurpT; return "Gulp_Burp"; }
		if (SinceEvolved() < ClipSeconds("Gulp", "Gulp_Appear")) { Time = SinceEvolved(); return "Gulp_Appear"; }
		const int32 N = FMath::Min(Inside.Num(), Belly);
		if (const float Ago = float(Now() - Swallowed); N && Ago < ClipSeconds("Gulp", "Gulp_Swallow_1")) { Time = Ago; return Swallows[N - 1]; }
		Time = Clock();
		return Idles[N];
	}

	/** Where a neck comes out of him. */
	FVector Collar(int32 h) const
	{
		static const FName Spots[Heads] = { "Gulp_Spot_1", "Gulp_Spot_2", "Gulp_Spot_3" };
		float Time; const FName Clip = BodyClip(Time);
		return OnPart().TransformPosition(Spot("Gulp", Spots[h], Clip, Time).GetLocation());
	}
	/** Turned and stretched so that the beak shuts exactly there. Short again at the start and at the end, to fit the small head. */
	FTransform NeckNow(int32 h) const
	{
		const FReach& N = Necks[h];
		const FVector Shut = Spot("GulpNeck", "GulpNeck_Guest", "GulpNeck_Swallow", Bites).GetLocation();
		const FQuat Base = FPropArt::Facing(YawAlong(N.Way));
		const float Whole = float(N.Way.Size() / FMath::Max(Shut.Size(), 1.)), Rest = float(OnPart().GetScale3D().X);
		const float Far = N.T < Bites ? Eased(N.T / Bites) : 1.f - Eased((N.T - 0.5f) / 0.6f);
		return FTransform(FQuat::FindBetweenVectors(Base.RotateVector(Shut), N.Way) * Base, Collar(h), FVector(FMath::Lerp(Rest, FMath::Clamp(Whole, 0.25f, 3.f), Far)));
	}

	void Swallow(int32 h, float Dt)
	{
		FReach& N = Necks[h];
		N.T += Dt;
		if (!N.bBit)
		{
			// Until it bites, the beak follows him. After that the neck stays as long as it is, however fast the car goes.
			FSurfer* S = Who(N.Target);
			if (S) N.Way = S->Pos + Skyward(100.f * S->Size) - Collar(h);
			if (N.T < Bites) return;
			N.bBit = true;
			if (!S || S->bDead || S->Mood == ESurferMood::Held || N.Way.Size() > N.W.Reach * 1.4f) return; // snap, and nothing
			const FVector Bitten = S->Pos;
			const int32 Lunch = S->Id;
			const FShot Pecks = N.W;
			if (Grab(*S, LongestHold, HasClip(*S) ? InBeak : ESurferClip::Dropped))
			{
				N.Guest.Id = S->Id; N.Guest.Size = S->Size;
				bool bNobody = Inside.IsEmpty();
				for (int32 i = 0; i < Heads; ++i) bNobody &= i == h || !bOut[i] || !Necks[i].Guest.Id;
				if (bNobody) First = Now();
			}
			else
			{
				// Too big for the neck, or still dizzy from the last time: a peck.
				const FShot W = N.W;
				FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.Kick = N.Way.GetSafeNormal2D() * 600. + Skyward(500);
				Strike(*S, W.Damage * Tuned(GuestDamage), W, Blow);
			}
			// Such a beak doesn't fit between two surfers without bumping into the others.
			TArray<int32> Bumped;
			if (const float Wide = Tuned(SnapWide) * 100.f; Wide > 0.f) for (const FSurfer* O : Near(Bitten, Wide, Pecks)) if (!O->bDead && O->Id != Lunch && O->Mood != ESurferMood::Held) Bumped.Add(O->Id);
			for (const int32 Id : Bumped)
			{
				FSurfer* O = Who(Id);
				if (!O) continue;
				FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.bAlone = true; Blow.Kick = (O->Pos - Bitten).GetSafeNormal2D() * 450. + Skyward(Dice().FRandRange(400.f, 600.f));
				Strike(*O, Pecks.Damage, Pecks, Blow);
			}
			if (Bumped.Num()) Fx().Ring(Bitten, Tuned(SnapWide) * 100.f, FLinearColor(1.f, 0.35f, 0.65f), 0.3f);
			return;
		}
		if (N.Guest.Id && N.T >= Hides && !Hide(N.Guest)) N.Guest.Id = 0;
		if (N.Guest.Id && N.T >= Arrives) { Inside.Add(N.Guest); N.Guest.Id = 0; Swallowed = Now(); }
		else if (FSurfer* S = N.T < Hides ? Who(N.Guest.Id) : nullptr; S && S->Mood == ESurferMood::Held)
		{
			S->Pos = NeckNow(h).TransformPosition(Spot("GulpNeck", "GulpNeck_Guest", "GulpNeck_Swallow", N.T).GetLocation()) - Skyward(HasClip(*S) ? 0.f : 85.f * S->Size);
			S->Yaw = YawAlong(N.Way); S->Vel = FVector::ZeroVector;
		}
		if (N.T >= ClipSeconds("GulpNeck", "GulpNeck_Swallow")) bOut[h] = false;
	}
	/** Inside him nobody sees them: they sit in the belly, as small as a crumb. False when it isn't his guest any more. */
	bool Hide(const FLunch& L) const
	{
		FSurfer* S = Who(L.Id);
		if (!S) return false;
		const bool bMine = S->Mood == ESurferMood::Held;
		S->Size = bMine ? 0.02f : L.Size;
		if (bMine) { S->Pos = OnPart().TransformPosition(FVector(0, 0, 45)); S->Vel = FVector::ZeroVector; }
		return bMine;
	}
	/** He is merged away, or the car is: everybody gets out at once, and nobody is hurt. */
	void SpitOut()
	{
		for (int32 h = 0; h < Heads; ++h) if (bOut[h]) { if (Necks[h].Guest.Id) Inside.Add(Necks[h].Guest); bOut[h] = false; }
		for (const FFlight& F : Flights) if (FSurfer* S = Who(F.Id)) Release(*S, FVector::ZeroVector);
		for (const FLunch& L : Inside) if (FSurfer* S = Who(L.Id); S && S->Mood == ESurferMood::Held)
		{
			S->Size = L.Size;
			Release(*S, Toward(Dice().FRandRange(0.f, 360.f)) * 400. + Skyward(500));
		}
		Inside.Reset(); Flights.Reset(); BurpT = -1.f; bBurpNow = false;
	}

	// ---- the burp
	float Grown(const FShot& W) const { return W.Reach / FMath::Max(Tuned(UsualReach) * 100.f, 1.f); }
	/** How far away from the car the burp ends. */
	float BurpEnd(const FShot& W) const { return BeakOut + Tuned(BurpLong) * 100.f * Grown(W); }
	/** Whether the burp gets somebody there. Out: from the car to him. */
	bool Smells(const FVector& Out, float Yaw, const FShot& W) const
	{
		const FVector Way = Toward(Yaw);
		const double Far = Out | Way;
		return Far > 100. && Far < BurpEnd(W) && (Out - Way * Far).Size2D() < Tuned(BurpWide) * 50.f * Grown(W);
	}
	/** Towards most of them. */
	float Thick(const FShot& W) const
	{
		const TArray<FSurfer*> List = Near(CarAt(), BurpEnd(W), W);
		float Best = 0.f, BestYaw = BurpYaw;
		for (int32 i = 0; i < 16; ++i)
		{
			const float Yaw = BurpYaw + 22.5f * i;
			float N = 0.f;
			for (const FSurfer* S : List) N += S->Mood != ESurferMood::Held && Smells(S->Pos - CarAt(), Yaw, W);
			if (N > Best) { Best = N; BestYaw = Yaw; }
		}
		return BestYaw;
	}
	FTransform LongNeck() const
	{
		const float Far = Eased(BurpT / 0.3f) * (1.f - Eased((BurpT - 1.4f) / 0.5f)), Rest = float(OnPart().GetScale3D().X);
		return FTransform(FPropArt::Facing(BurpYaw), Collar(0), FVector(FMath::Lerp(Rest, FMath::Max(Rest, Grown(BurpShot)), Far)));
	}

	void StartBurp()
	{
		BurpT = 0.f; bLetGo = false;
		BurpShot = FTricks::Stronger(Shot());
		BurpYaw = YawAlong(Ahead());
		BurpYaw = Thick(BurpShot);
		Say("gulp_burp", CarAt());
	}

	/** BUUURP. Everybody in the way gets blown off his feet, and the guests fly along. */
	void Burp()
	{
		const FShot W = BurpShot; // a copy, because a hit can end the round and clear everything
		const float Big = Grown(W), Yaw = BurpYaw;
		const FVector Way = Toward(Yaw), Here = CarAt(), Beak = LongNeck().TransformPosition(Spot("GulpNeck", "GulpNeck_Beak", "GulpNeck_Burp", LetsGo).GetLocation());
		FVector End = Here + Way * BurpEnd(W);
		End.Z = Floor(FVector2f(End.X, End.Y), Here.Z) + 100.f;
		Show("BurpBlast", "Burp_Blast", FTransform(Along(End - Beak), Beak, FVector(Tuned(BurpLong) * Big / BlastLong)), ClipSeconds("BurpBlast", "Burp_Blast"), 0.3f);
		Fx().Ring(End - Skyward(80), Tuned(BurpWide) * 50.f * Big, Green, 0.4f);
		Shake(Here, 0.4f);

		// The guests land all over the place he burped at.
		const double Crowds = Crowd().Clock();
		for (const FLunch& L : Inside)
		{
			FSurfer* S = Who(L.Id);
			if (!S || S->Mood != ESurferMood::Held) continue;
			FFlight F;
			F.W = W; F.Id = L.Id; F.From = Beak;
			F.To = Here + Way * (BurpEnd(W) * Dice().FRandRange(0.55f, 1.1f)) + Toward(Yaw + 90.f) * (Tuned(BurpWide) * 50.f * Big * Dice().FRandRange(-1.f, 1.f));
			F.To.Z = Floor(FVector2f(F.To.X, F.To.Y), Here.Z);
			F.T = -0.05f * Flights.Num();
			S->Size = L.Size; S->Pos = Beak; S->Yaw = Yaw;
			S->HoldClip = InAir != ESurferClip::Num && S->Kind == 0 ? InAir : ESurferClip::Dropped;
			S->HoldUntil = FMath::Max(S->HoldUntil, Crowds + Flying + 0.6);
			Flights.Add(MoveTemp(F));
		}
		Inside.Reset();

		TArray<FSurfer*> List = Near(Here, BurpEnd(W), W);
		List.RemoveAll([&](const FSurfer* S) { return S->Mood == ESurferMood::Held || !Smells(S->Pos - Here, Yaw, W); });
		for (FSurfer* S : List)
		{
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Way * Dice().FRandRange(700.f, 1100.f) + Skyward(Dice().FRandRange(400.f, 700.f));
			Strike(*S, W.Damage * Tuned(BurpDamage), W, Blow);
		}
	}

	void Fly(float Dt)
	{
		for (int32 k = 0; k < Flights.Num(); ++k)
		{
			FFlight& F = Flights[k];
			F.T += Dt;
			FSurfer* S = Who(F.Id);
			if (!S || S->Mood != ESurferMood::Held) { Flights.RemoveAt(k--); continue; }
			const float U = FMath::Clamp(F.T / Flying, 0.f, 1.f);
			const float Middle = (S->HoldClip == InAir ? 85.f : 0.f) * S->Size; // that clip turns around the middle of the body
			S->Pos = FMath::Lerp(F.From, F.To + Skyward(Middle), (double)U) + Skyward(220.f * 4.f * U * (1.f - U));
			S->Vel = FVector::ZeroVector;
			if (U < 1.f) continue;
			// Down again, and dizzy for a moment. Then he has his time off from being eaten.
			const FShot W = F.W;
			const FVector P = F.To;
			Flights.RemoveAt(k--);
			S->Pos = P; S->HoldClip = ESurferClip::Dazed;
			S->HoldUntil = Crowd().Clock() + Dizzy;
			S->StopRest = S->HoldUntil + Round().Rule("StunRestSeconds");
			Fx().Splash(P, 0.6f);
			Wound(*S, W.Damage * Tuned(GuestDamage), W);
		}
	}
};

static TWeaponAct<TLateAct<FGulpAct>> Gulp(TEXT("InflatableFlamingo+"), TEXT("Flamingos"));

static FTunePageMaker GulpLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Flamingo, Gulp: surfers until he's full"), TEXT(""), TEXT("InflatableFlamingo"), FGulpAct::Room, 1, 1, 12, 0);
	FTricks::Line(P, TEXT("Flamingo, Gulp: burps after the first bite at the latest"), TEXT("s"), TEXT("InflatableFlamingo"), FGulpAct::Patience, 0.1, 0.5, 2.9, 1);
	FTricks::Line(P, TEXT("Flamingo, Gulp: damage to whoever was inside"), TEXT("of a peck"), TEXT("InflatableFlamingo"), FGulpAct::GuestDamage, 0.1, 0, 10, 1);
	FTricks::Line(P, TEXT("Flamingo, Gulp: damage of the burp"), TEXT("of a peck"), TEXT("InflatableFlamingo"), FGulpAct::BurpDamage, 0.1, 0, 10, 1);
	FTricks::Line(P, TEXT("Flamingo, Gulp: length of the burp"), TEXT("m"), TEXT("InflatableFlamingo"), FGulpAct::BurpLong, 1, 3, 30, 0);
	FTricks::Line(P, TEXT("Flamingo, Gulp: width of the burp"), TEXT("m"), TEXT("InflatableFlamingo"), FGulpAct::BurpWide, 1, 2, 24, 0);
	FTricks::Line(P, TEXT("Flamingo, Gulp: his bite also pecks everybody within"), TEXT("m"), TEXT("InflatableFlamingo"), FGulpAct::SnapWide, 0.5, 0, 8, 1);
	P.Action(TEXT("Flamingo, Gulp: burp now"), [] { FGulpAct::bBurpNow = true; });
}, FTricks::Shown);
