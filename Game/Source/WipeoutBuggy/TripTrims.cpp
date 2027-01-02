// What a car can wear that makes nothing stronger. What there is stands in data/trip_trims.csv, and where the antenna of each car is in data/trip_masts.csv.
#include "TripTrims.h"
#include "BuggyPawn.h"
#include "CarModels.h"
#include "Crowd.h"
#include "GameModes.h"
#include "PropArt.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripExtras.h"
#include "TripFreight.h"
#include "TripSettings.h"
#include "TripTables.h"
#include "TunePanel.h"
#include "ViewCull.h"

using namespace TripTrims;

namespace
{
	constexpr int32 TrimKinds = int32(EKind::Count), MostNodes = 8, RodParts = 5, RopeParts = 3;
	const TCHAR* const KindWords[TrimKinds] = { TEXT("Top"), TEXT("Air"), TEXT("Tow"), TEXT("Fall"), TEXT("Horn") };
	const TCHAR* const Shelves[TrimKinds] = { TEXT("Antenna"), TEXT("In the air"), TEXT("On a string"), TEXT("Boss falls"), TEXT("Horns") };
	const FLinearColor TrimColors[TrimKinds] = { FLinearColor(.1f, .45f, .5f), FLinearColor(.13f, .33f, .7f), FLinearColor(.75f, .17f, .1f), FLinearColor(.42f, .25f, .7f), FLinearColor(.9f, .5f, .08f) };

	/** In the art's own axes and in metres: where the antenna stands, how high the whole car is, and where it ends at the back. */
	struct FMast { float Back = 1.5f, Left = .75f, Up = 1.2f, Top = 2.1f, Tail = 1.9f, Wide = 1.25f; };

	TArray<FTrim> KeptTrims;
	TMap<FName, FMast> Masts;

	FTripBook& Book() { return FTripBook::Get(); }
	FName Owns(FName N) { return FName(*(TEXT("Trim.Own.") + N.ToString())); }
	FName Wears(FName N) { return FName(*(TEXT("Trim.On.") + N.ToString())); }
	int32 Costs(const FTrim& T) { return FMath::RoundToInt(T.Price * TripSettings::Prices / 10.f) * 10; }

	const FTrim* Hauls = nullptr;

	/** What the car shows right now: what F1 tries, or what is worn. */
	const FTrim* Shows(EKind K) { return K == EKind::Tow && Hauls ? Hauls : !bTrims ? nullptr : !Try[int32(K)].IsNone() ? Find(Try[int32(K)]) : Worn(K); }

	const FMast& MastOf(FName Car) { All(); static const FMast Usual; const FMast* M = Masts.Find(Car); return M ? *M : Usual; }

	/** The body without the art's own axes: it faces +X, and its place is the middle of the ground under the car. */
	FTransform FrameOf(const ABuggyPawn& Car) { const FTransform T = Car.GetBody()->GetComponentTransform(); return FTransform(T.GetRotation() * FRotator(0., 90., 0.).Quaternion(), T.GetLocation()); }

	float HashOf(int32 i, int32 k) { const float X = FMath::Sin(i * 12.9898f + k * 78.233f) * 43758.5453f; return X - FMath::FloorToFloat(X); }

	/** Where a car is and how it moves. */
	struct FCarNow
	{
		FTransform Body;
		FVector Velocity = FVector::ZeroVector;
		FName Car;
		/** How high the frame is over the ground. */
		float Hull = 0.f;
		TFunctionRef<float(const FVector2f&)> Floor;
	};

	/** Everything that hangs on one car. The road has one, and the picture in the garage another. */
	struct FRig
	{
		const FTrim* Is[TrimKinds] = {};
		FVector2f Lean = FVector2f::ZeroVector, LeanBy = FVector2f::ZeroVector;
		FVector Was = FVector::ZeroVector, Push = FVector::ZeroVector;
		FQuat Face = FQuat::Identity;
		FVector Lag = FVector::ZeroVector;
		struct FNode { FVector At = FVector::ZeroVector; FQuat Roll = FQuat::Identity; float Fall = 0.f, Yaw = 0.f, Tip = 0.f, Next = 1.f; };
		FNode Nodes[MostNodes];
		float Clock = 0.f, Steps = 0.f;
		bool bFresh = true;
		FNow Now;
		FPropMemo Memos[96];

		static FVector Local(const FMast& M, float Back, float Left, float Up, float Hull) { return FVector(-Back * 100.f, -Left * 100.f, Up * 100.f - Hull); }
		static FVector Hook(const FMast& M, float Hull) { return Local(M, M.Tail - .05f, 0.f, .5f, Hull); }
		static float RodLong(const FMast& M) { return FMath::Clamp(M.Top - M.Up + .35f, .8f, 1.7f) * 100.f; }
		static int32 Links(const FTrim& T) { return FMath::Clamp(T.Many, 1, MostNodes); }

		void Move(const FCarNow& C, float Dt)
		{
			Dt = FMath::Clamp(Dt, 0.f, .05f);
			const FVector At = C.Body.GetLocation();
			const FMast& M = MastOf(C.Car);
			if (bFresh || FVector::DistSquared(At, Was) > FMath::Square(3000.)) Settle(C, M);
			Clock += Dt;
			if (Dt <= 0.f) return;

			// The antenna is a spring: it leans back when the car pulls away, and swings on for a while.
			const FVector Pull = C.Body.GetRotation().UnrotateVector(C.Velocity - Push) / (Dt * 980.f);
			Push = C.Velocity; Was = At;
			const FVector2f Wants = FVector2f(FMath::Clamp(float(-Pull.X), -2.5f, 2.5f), FMath::Clamp(float(-Pull.Y), -2.5f, 2.5f)) * .16f * Bend;
			constexpr float Stiff = 110.f, Soft = 3.2f;
			LeanBy += ((Wants - Lean) * Stiff - LeanBy * Soft) * Dt;
			Lean += LeanBy * Dt;
			if (const float Far = Lean.Size(); Far > .6f) { Lean *= .6f / Far; LeanBy *= .5f; }

			// Who flies along turns a little later than the car and falls back a bit at speed.
			Face = FQuat::Slerp(Face, FRotator(0., C.Body.Rotator().Yaw, 0.).Quaternion(), 1.f - FMath::Exp(-4.f * Dt)).GetNormalized();
			Lag = FMath::Lerp(Lag, (C.Velocity * -.035).GetClampedToMaxSize(130.), 1.f - FMath::Exp(-3.f * Dt));

			if (const FTrim* T = Is[int32(EKind::Tow)]) Pull1(C, M, *T, Dt);
		}

		void Settle(const FCarNow& C, const FMast& M)
		{
			bFresh = false;
			Was = C.Body.GetLocation(); Push = C.Velocity; Lean = LeanBy = FVector2f::ZeroVector; Lag = FVector::ZeroVector;
			Face = FRotator(0., C.Body.Rotator().Yaw, 0.).Quaternion();
			const FTrim* T = Is[int32(EKind::Tow)];
			FVector From = C.Body.TransformPosition(Hook(M, C.Hull));
			for (int32 i = 0; i < MostNodes; ++i)
			{
				From -= Face.GetForwardVector() * LinkLong(T, i);
				Nodes[i] = FNode(); Nodes[i].At = FVector(From.X, From.Y, C.Floor(FVector2f(From.X, From.Y))); Nodes[i].Yaw = float(Face.Rotator().Yaw); Nodes[i].Next = .4f + .3f * i;
			}
		}

		static float LinkLong(const FTrim* T, int32 i) { return i == 0 ? 210.f * StringLong : T ? FMath::Max(T->Gap, 40.f) * Size : 60.f; }

		/** Each one is pulled by the one in front of it, falls down by itself, and stays on the ground. */
		void Pull1(const FCarNow& C, const FMast& M, const FTrim& T, float Dt)
		{
			FVector From = C.Body.TransformPosition(Hook(M, C.Hull));
			const float Fast = float(C.Velocity.Size2D());
			for (int32 i = 0; i < Links(T); ++i)
			{
				FNode& N = Nodes[i];
				const FVector Old = N.At;
				N.Fall -= 980.f * 1.6f * Dt;
				N.At.Z += N.Fall * Dt;
				const float Long = LinkLong(&T, i);
				if (const FVector Way = N.At - From; Way.SizeSquared() > FMath::Square(Long)) N.At = From + Way.GetSafeNormal() * Long;
				const float Floor = C.Floor(FVector2f(N.At.X, N.At.Y));
				const bool bDown = N.At.Z <= Floor + 1.f;
				if (bDown)
				{
					N.At.Z = Floor; N.Fall = FMath::Max(N.Fall, 0.f);
					// Nothing on a string stays down for long.
					if (T.Move != EMove::Walk && Fast > 500.f && (N.Next -= Dt) <= 0.f)
					{
						N.Next = .25f + .9f * HashOf(int32(Clock * 60.f), i);
						N.Fall = FMath::Min(Fast * .12f, 330.f) * (T.Move == EMove::Roll ? .7f : 1.f);
					}
				}
				const FVector Went = N.At - Old;
				const FVector Flat(Went.X, Went.Y, 0.);
				const FVector Ahead = From - N.At;
				const float Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(Ahead.Y, Ahead.X)));
				N.Yaw += FMath::FindDeltaAngleDegrees(N.Yaw, Yaw) * (1.f - FMath::Exp(-10.f * Dt));
				N.Tip = FMath::Lerp(N.Tip, bDown ? 0.f : FMath::Clamp(N.Fall * .05f, -14.f, 14.f), 1.f - FMath::Exp(-9.f * Dt));
				if (T.Move == EMove::Roll && !Flat.IsNearlyZero())
					N.Roll = (FQuat(FVector(-Flat.Y, Flat.X, 0.).GetSafeNormal(), Flat.Size() / FMath::Max(T.Up * Size, 20.f)) * N.Roll).GetNormalized();
				From = N.At + FVector(0., 0., 30.);
			}
			Steps += Dt * FMath::Clamp(Fast / 500.f, .35f, 2.4f);
		}

		void Put(FPropArt& Art, int32& Memo, FName Piece, const FTransform& At, FName Clip = NAME_None, float Time = 0.f)
		{
			if (!Art.Has(Piece)) return;
			Art.Need(Piece);
			Art.Put(Piece, At, Clip, Time, Memo < UE_ARRAY_COUNT(Memos) ? &Memos[Memo] : nullptr);
			++Memo; ++Drawn;
		}

		/** A thin line, for the antenna and the string. The model is one metre long and stands. */
		void Line(FPropArt& Art, int32& Memo, const FVector& A, const FVector& B, float Thick)
		{
			const FVector Way = B - A;
			const double Long = Way.Size();
			if (Long < 1.) return;
			Put(Art, Memo, "Aerial_Rod", FTransform(FQuat::FindBetweenNormals(FVector::UpVector, Way / Long), A, FVector(Thick, Thick, Long / 100.)));
		}

		float TimeOf(const FPropArt& Art, const FTrim& T, float At) const
		{
			const float Long = Art.Seconds(T.Piece, T.Clip);
			if (Long <= .05f) return 0.f;
			if (T.Clip == "Pan_Size" || T.Clip == "SmoothieJug_Fill") return Long - .04f;
			// The hats only know how to bounce once, so they rest in between.
			return T.Clip == "Hat_Bounce" ? FMath::Min(FMath::Fmod(At, 2.6f), Long) : FMath::Fmod(At, Long);
		}

		void Draw(FPropArt& Art, const FCarNow& C)
		{
			const FMast& M = MastOf(C.Car);
			int32 Memo = 0;
			if (const FTrim* T = Is[int32(EKind::Top)])
			{
				const FQuat Body = C.Body.GetRotation();
				FVector At = C.Body.TransformPosition(Local(M, M.Back, M.Left, M.Up - .03f, C.Hull));
				FQuat Turn = Body;
				const float Part = RodLong(M) / RodParts;
				for (int32 i = 0; i < RodParts; ++i)
				{
					// It bends more the higher it gets.
					const FVector2f Here = Lean * (float(i + 1) / RodParts * 1.5f);
					Turn = Body * FQuat(FVector(0., 1., 0.), Here.X) * FQuat(FVector(1., 0., 0.), -Here.Y);
					const FVector To = At + Turn.GetUpVector() * Part;
					Line(Art, Memo, At, To, .8f - .09f * i);
					At = To;
				}
				Now.Top = At; Now.Lean = FMath::RadiansToDegrees(float(Lean.Size()));
				const FQuat Art90 = Turn * FPropArt::Facing(0.f);
				Put(Art, Memo, T->Piece, FTransform(Art90, At + Turn.GetUpVector() * (T->Up * Size), FVector(T->Scale * Size)), T->Clip, TimeOf(Art, *T, Clock));
			}
			if (const FTrim* T = Is[int32(EKind::Air)])
			{
				const float Side = M.Wide * 100.f + 75.f, High = FMath::Max(M.Top * 100.f - 20.f, 190.f) - C.Hull;
				for (int32 i = 0; i < Links(*T); ++i)
				{
					const float Ti = Clock + i * 1.7f;
					const bool bFlies = T->Move == EMove::Fly;
					const FVector Off(-30.f - i * T->Gap * Size + 26.f * FMath::Sin(Ti * 1.1f), (i % 2 ? -1.f : 1.f) * (Side + 18.f * FMath::Sin(Ti * .8f)), High + (bFlies ? 16.f : 24.f) * FMath::Sin(Ti * (bFlies ? 2.3f : 1.3f)) + 30.f * (i % 2));
					const FVector At = C.Body.GetLocation() + Face.RotateVector(Off) + Lag;
					const FQuat Turn = Face * FQuat(FVector(1., 0., 0.), FMath::DegreesToRadians((bFlies ? 7.f : 4.f) * FMath::Sin(Ti * 1.7f))) * FPropArt::Facing(0.f);
					Put(Art, Memo, T->Piece, FTransform(Turn, At + FVector(0., 0., T->Up * Size), FVector(T->Scale * Size)), T->Clip, TimeOf(Art, *T, Ti));
					if (T->Piece == "Cat_Body") Put(Art, Memo, "Cat_Balloon_1", FTransform(Turn, At + FVector(0., 0., T->Up * Size), FVector(T->Scale * Size)), T->Clip, TimeOf(Art, *T, Ti)); // his balloon is a model of its own
					if (!i) Now.Air = At;
				}
			}
			if (const FTrim* T = Is[int32(EKind::Tow)])
			{
				FVector From = C.Body.TransformPosition(Hook(M, C.Hull));
				for (int32 i = 0; i < Links(*T); ++i)
				{
					const FNode& N = Nodes[i];
					const float S = T->Scale * Size;
					const FVector Knot = N.At + FVector(0., 0., T->Move == EMove::Roll ? T->Up * Size : 24.f);
					// The string hangs through a little when it isn't pulled.
					const float Slack = FMath::Clamp(LinkLong(T, i) * 1.03f - float(FVector::Dist(From, Knot)), 0.f, 60.f) + (i ? 0.f : 5.f);
					FVector A = From;
					for (int32 k = 1; k <= RopeParts; ++k)
					{
						const float X = float(k) / RopeParts;
						FVector B = FMath::Lerp(From, Knot, X);
						B.Z = FMath::Max(B.Z - Slack * 4.f * X * (1.f - X), FMath::Min(Knot.Z, From.Z) - 22.);
						Line(Art, Memo, A, B, .42f); A = B;
					}
					if (T->Move == EMove::Roll)
					{
						// The beach ball's own middle is at its foot.
						const FVector Core(0., 0., T->Piece == "BeachBall" ? 50. * S : 0.);
						Put(Art, Memo, T->Piece, FTransform(N.Roll, N.At + FVector(0., 0., T->Up * Size) - N.Roll.RotateVector(Core), FVector(S)), T->Clip);
					}
					else
					{
						const float Shake = T->Move == EMove::Bump ? 5.f * FMath::Sin(Clock * 9.f + i * 2.f) * FMath::Min(float(C.Velocity.Size2D()) / 2000.f, 1.f) : 0.f;
						const FQuat Turn = FRotator(N.Tip, N.Yaw, Shake).Quaternion() * FPropArt::Facing(0.f);
						Put(Art, Memo, T->Piece, FTransform(Turn, N.At + FVector(0., 0., T->Up * Size), FVector(S)), T->Clip, TimeOf(Art, *T, T->Move == EMove::Walk ? Steps + i * .13f : Clock + i * .4f));
					}
					if (!i) { Now.Tow = N.At; Now.Rope = float(FVector::Dist(From, N.At)); }
					From = Knot;
				}
			}
		}
	};

	FTripTile TileOf(const FTrim& T)
	{
		FTripTile Out;
		Out.Name = T.Name; Out.Title = T.Title; Out.What = T.What; Out.Icon = T.Icon; Out.Color = TrimColors[int32(T.Kind)]; Out.bDisc = true;
		const int32 Price = Costs(T);
		if (Has(T)) { Out.bPicked = Worn(T.Kind) == &T; return Out; }
		if (FTripGoal How; Book().HowToOpen("Trim", T.Name, How)) { Out.bOpen = false; Out.How = How.What; Out.Now = How.Now; Out.Need = How.Need; return Out; }
		Out.Note = Sign::Number(Price); Out.bCosts = true;
		Out.bFaint = Book().Money() < Price;
		if (Out.bFaint) Out.What += FString::Printf(TEXT("\n\n%s gas money is still missing"), *Sign::Number(Price - Book().Money()));
		return Out;
	}
}

const TArray<FTrim>& TripTrims::All()
{
	if (KeptTrims.Num()) return KeptTrims;
	TripTables::Read(TEXT("trip_trims.csv"), [](const FDataRow& R)
	{
		FTrim T;
		T.Name = FName(*R.Cells[0]); T.Piece = R.Name("Piece"); T.Clip = R.Name("Clip"); T.Title = R.Text("DisplayName"); T.What = R.Text("What"); T.Icon = R.Text("Icon");
		T.Scale = R.Num("Scale"); T.Up = R.Num("Up"); T.Gap = R.Num("Gap"); T.Many = R.Int("Many"); T.Price = R.Int("Price");
		for (int32 i = 0; i < TrimKinds; ++i) if (R.Text("Kind") == KindWords[i]) T.Kind = EKind(i);
		static const TCHAR* const Ways[] = { TEXT(""), TEXT("Fly"), TEXT("Hover"), TEXT("Bump"), TEXT("Roll"), TEXT("Wheels"), TEXT("Walk") };
		const FString Move = R.Text("Move");
		if (T.Kind == EKind::Horn) T.Sound = FName(*Move);
		else for (int32 i = 1; i < UE_ARRAY_COUNT(Ways); ++i) if (Move == Ways[i]) T.Move = EMove(i);
		KeptTrims.Add(T);
	});
	Masts.Reset();
	TripTables::Read(TEXT("trip_masts.csv"), [](const FDataRow& R) { Masts.Add(FName(*R.Cells[0]), { R.Num("Back"), R.Num("Left"), R.Num("Up"), R.Num("Top"), R.Num("Tail"), R.Num("Wide") }); });
	return KeptTrims;
}

const FTrim* TripTrims::Find(FName Name) { return All().FindByPredicate([Name](const FTrim& T) { return T.Name == Name; }); }

/** One that costs nothing comes with the car, unless a challenge gives it. */
bool TripTrims::Has(const FTrim& T)
{
	if (Book().Note(Owns(T.Name)) > .5f) return true;
	return T.Price <= 0 && Book().IsOpenAlways("Trim", T.Name);
}

const FTrim* TripTrims::Worn(EKind Kind) { return All().FindByPredicate([Kind](const FTrim& T) { return T.Kind == Kind && Book().Note(Wears(T.Name)) > .5f && Has(T); }); }

void TripTrims::Wear(const FTrim& T, bool bOn)
{
	if (bOn) for (const FTrim& X : All()) if (X.Kind == T.Kind && &X != &T && Book().Note(Wears(X.Name)) != 0.f) Book().SetNote(Wears(X.Name), 0.f);
	Book().SetNote(Wears(T.Name), bOn ? 1.f : 0.f);
}

bool TripTrims::Buy(const FTrim& T)
{
	const int32 Price = Costs(T);
	if (Has(T) || T.Price <= 0 || !Book().IsOpenAlways("Trim", T.Name) || Book().Money() < Price) return false;
	Book().SetNote(Owns(T.Name), 1.f);
	Book().Pay(-Price);
	return true;
}

int32 TripTrims::Owned() { int32 Out = 0; for (const FTrim& T : All()) Out += Has(T); return Out; }
void TripTrims::Reload() { KeptTrims.Reset(); Masts.Reset(); }

/** The trip calls it like every other extra. */
struct FTripTrims : FTripExtra
{
	FRig Rig;
	TUniquePtr<FPropArt> Art;
	TWeakObjectPtr<ARoadTrip> Road;
	/** What flies about after a boss. */
	struct FBit { FVector At, Speed, Axis; float Spin = 0.f, Born = 0.f; int32 Hops = 0; };
	TArray<FBit> Bits;
	FPropMemo BitMemos[32];
	const FTrim* Throws = nullptr;
	float Clock = 0.f, Look = 0.f, Quiet = 0.f;
	bool bBoss = false;

	virtual FName Name() const override { return "Trims"; }

	virtual void Start(ARoadTrip& Trip) override
	{
		Leave();
		Road = &Trip; Rig = FRig(); bBoss = false; Look = 2.f; Quiet = 0.f; Clock = 0.f;
	}

	virtual void Leave() override { Art.Reset(); Bits.Reset(); Throws = nullptr; Road = nullptr; Flying = 0; }

	bool Honk(ARoadTrip& Trip, float Volume = 1.f)
	{
		const FTrim* T = Shows(EKind::Horn);
		if (!T || Quiet > 0.f) return T != nullptr;
		Quiet = .45f; ++Honked;
		Trip.Noise2D(T->Sound, Volume);
		return true;
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		Quiet -= Dt;
		if ((Look -= Dt) > 0.f) return;
		Look = .25f;
		// A boss who comes is greeted once.
		bool bHere = false;
		if (Trip.Crowd()) for (const FSurfer& S : Trip.Crowd()->Surfers) if (!S.bDead && S.Info->bBoss) { bHere = true; break; }
		if (bHere && !bBoss && bHonks) Honk(Trip, .8f);
		bBoss = bHere;
	}

	void Party(ARoadTrip& Trip)
	{
		const FTrim* T = Shows(EKind::Fall);
		if (!T || !Trip.Car()) return;
		Throws = T; Bits.Reset();
		const FVector At = Trip.Car()->GetActorLocation(), With = Trip.Car()->GetState().Velocity * .85;
		const int32 Many = FMath::Min(T->Many, int32(UE_ARRAY_COUNT(BitMemos)));
		for (int32 i = 0; i < Many; ++i)
		{
			FBit B;
			const float A = (i + HashOf(i, 1)) / Many * UE_TWO_PI, Out = 260.f + 420.f * HashOf(i, 2);
			B.At = At + FVector(FMath::Cos(A) * 90.f, FMath::Sin(A) * 90.f, 130.f);
			B.Speed = With + FVector(FMath::Cos(A) * Out, FMath::Sin(A) * Out, 750.f + 700.f * HashOf(i, 3));
			B.Axis = FVector(HashOf(i, 4) - .5f, HashOf(i, 5) - .5f, HashOf(i, 6) * .4f).GetSafeNormal();
			B.Spin = 3.f + 7.f * HashOf(i, 7); B.Born = Clock + .025f * i;
			Bits.Add(B);
		}
	}

	virtual void BossDown(ARoadTrip& Trip, FName Who) override
	{
		if (bHonks) Honk(Trip);
		Party(Trip);
	}

	virtual void Draw(ARoadTrip& Trip, float Dt) override
	{
		Drawn = 0;
		ABuggyPawn* Car = Trip.Car();
		bool bAny = Bits.Num() > 0;
		for (int32 i = 0; i < 3; ++i) { const FTrim* T = Shows(EKind(i)); if (Rig.Is[i] != T) { Rig.Is[i] = T; if (i == int32(EKind::Tow)) Rig.bFresh = true; } bAny |= T != nullptr; }
		if (!Car || (!bAny && !Art)) return;
		if (!Art) { Art = MakeUnique<FPropArt>(); Art->Setup(&Trip, TEXT("props.json"), true); }
		Clock += Dt;
		const auto Floor = [&Trip](const FVector2f& At) { return Trip.FloorAt(At); };
		const FName On = FTripMeta::OnRoad(Trip);
		const FCarNow C{ FrameOf(*Car), Car->GetState().Velocity, On, 0.f, Floor };
		Rig.Move(C, Dt);
		Art->Begin();
		Rig.Draw(*Art, C);
		Fly(Trip, Dt);
		Art->End();
	}

	void Fly(ARoadTrip& Trip, float Dt)
	{
		constexpr float Lasts = 4.2f;
		Dt = FMath::Min(Dt, .05f);
		for (int32 i = Bits.Num() - 1; i >= 0; --i)
		{
			FBit& B = Bits[i];
			const float Age = Clock - B.Born;
			if (Age > Lasts) { Bits.RemoveAtSwap(i, EAllowShrinking::No); continue; }
			if (Age < 0.f || !Throws) continue;
			B.Speed.Z -= 980. * 1.15 * Dt;
			B.At += B.Speed * Dt;
			const float Low = Trip.FloorAt(FVector2f(B.At.X, B.At.Y)) + 12.f;
			if (B.At.Z < Low) { B.At.Z = Low; B.Speed = FVector(B.Speed.X * .6, B.Speed.Y * .6, B.Hops++ < 3 ? FMath::Abs(B.Speed.Z) * .45 : 0.); B.Spin *= .6f; }
			const float S = Throws->Scale * Size * FMath::Clamp(FMath::Min(Age * 6.f, (Lasts - Age) * 3.f), .01f, 1.f);
			if (!Art->Has(Throws->Piece)) continue;
			Art->Need(Throws->Piece);
			// Places in the list change when one is gone, so nobody remembers where it was. They are too small to blur.
			Art->Put(Throws->Piece, FTransform(FQuat(B.Axis, B.Spin * Age), B.At, FVector(S)), Throws->Clip, Rig.TimeOf(*Art, *Throws, Age + i * .1f));
			++Drawn;
		}
		Flying = Bits.Num();
	}

	virtual void End(ARoadTrip& Trip) override
	{
		// What was bought in the garage counts at the end of the next trip, because only trips count. Twice is no harm.
		const int32 Own = Bought(), Was = FMath::RoundToInt(Book().Note("Trim.Counted"));
		if (Own > Was) { Trip.Upgrades().Count("Trims", float(Own - Was)); Book().SetNote("Trim.Counted", float(Own)); }
		if (!Trip.bWonTrip || bCounted == &Trip) return;
		bCounted = &Trip;
		if (Trip.Journey.Level.Name == "Hard" || Trip.Journey.Level.Name == "Wipeout") Trip.Upgrades().Count("WonHard", 1.f);
		if (Trip.Journey.Level.Name == "Wipeout") Trip.Upgrades().Count("WonWipeout", 1.f);
		if (Worn(EKind::Top) && Worn(EKind::Air) && Worn(EKind::Tow)) Trip.Upgrades().Count("DressedUp", 1.f);
	}
	TWeakObjectPtr<ARoadTrip> bCounted;
	static int32 Bought() { int32 Out = 0; for (const FTrim& T : All()) Out += T.Price > 0 && Has(T); return Out; }

	// ---------------------------------------------------------------- the page

	struct FShelfPage : FTripTilePage
	{
		virtual TArray<FString> Filters() const override { TArray<FString> Out; for (const TCHAR* S : Shelves) Out.Add(S); return Out; }
		virtual int32 Columns() const override { return 6; }
		virtual TArray<FTripTile> Tiles(int32 Filter) const override { TArray<FTripTile> Out; for (const FTrim& T : All()) if (int32(T.Kind) == Filter) Out.Add(TileOf(T)); return Out; }
		virtual FString Verb(const FTripTile& Tile) const override
		{
			const FTrim* T = Find(Tile.Name);
			return !T || !Tile.bOpen ? FString() : Has(*T) ? (Tile.bPicked ? TEXT("Take it off") : TEXT("Put it on")) : TEXT("Buy it for ") + Sign::Number(Costs(*T));
		}
		virtual bool Take(ARoadTrip& Trip, const FTripTile& Tile) override
		{
			const FTrim* T = Find(Tile.Name);
			if (!T || (!Has(*T) && !Buy(*T))) return false;
			Wear(*T, !Tile.bPicked);
			if (T->Kind == EKind::Horn && !Tile.bPicked) Trip.Noise2D(T->Sound);
			return true;
		}
		virtual FString Line() const override { return FString::Printf(TEXT("%d of %d. They only look good"), Owned(), All().Num()); }
	} Shelf;
	virtual FTripTilePage* Page(ETripShelf Of) override { return Of == ETripShelf::Trims && All().Num() ? &Shelf : nullptr; }
};

FTripExtra& TheTripTrims() { static FTripTrims Only; return Only; }
namespace { FTripTrims& Mine() { return static_cast<FTripTrims&>(TheTripTrims()); } }

const FNow& TripTrims::Now() { return Mine().Rig.Now; }
bool TripTrims::Honk(ARoadTrip& Trip) { return Mine().Honk(Trip); }
void TripTrims::Party(ARoadTrip& Trip) { Mine().Party(Trip); }

void TripTrims::Haul(const FTrim* What) { Hauls = What; }

/** Something to deliver hangs on the same string. */
static const FTrim* Seen(FName Look) { if (const TripFreight::FPiece* P = TripFreight::Find(Look)) return &P->Trim; return Find(Look); }

void TripTrims::Dress(ABuggyPawn& Car, FPropArt& Art, FName Look)
{
	const FTransform Frame = FrameOf(Car);
	const float Ground = float(Frame.GetLocation().Z);
	const auto Floor = [Ground](const FVector2f&) { return Ground; };
	const FCarNow C{ Frame, FVector::ZeroVector, Car.Model().Name, 0.f, Floor };
	FRig Rig;
	for (int32 i = 0; i < 3; ++i) Rig.Is[i] = Worn(EKind(i));
	if (const FTrim* T = Seen(Look); T && int32(T->Kind) < 3) Rig.Is[int32(T->Kind)] = T;
	Rig.Move(C, 0.f);
	Rig.Clock = .4f;
	// The player's camera is somewhere else, and would leave out what it can't see.
	const TGuardValue<bool> Cull(FViewCull::bPropCull, false);
	Art.Begin(); Rig.Draw(Art, C); Art.End();
}

FTitleCar::FDress TripTrims::Picture(FName Look)
{
	FTitleCar::FDress Out;
	const FTrim* T = Seen(Look);
	FString Key = Look.ToString();
	for (int32 i = 0; i < 3; ++i) if (const FTrim* On = T && int32(T->Kind) == i ? T : Worn(EKind(i))) Key += TEXT("+") + On->Name.ToString();
	Out.Key = FName(*Key);
	Out.Wear = [Look](ABuggyPawn& Car, FPropArt& Art) { Dress(Car, Art, Look); };
	const bool bTow = (T && T->Kind == EKind::Tow) || Worn(EKind::Tow);
	// From behind and the left, where the antenna is. Whatever is on the string needs more room.
	Out.View = FRotator(-9, bTow ? 68 : 52, 0);
	Out.Middle = FVector(bTow ? -190 : -30, 0, 70);
	Out.Farther = bTow ? 1.75f : 1.3f;
	return Out;
}

namespace
{
	bool OnRoad(UWorld* World) { return ARoadTrip::In(World) != nullptr; }
	bool ShowTrimsPage(UWorld* World) { return FGameModes::InMenu("RoadTrip") || OnRoad(World); }

	FTunePageMaker TrimsTunePage(TEXT("Survival car stuff"), 52, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto Trip = [Me] { return ARoadTrip::In(Me->World()); };
		P.Switch(TEXT("Things on the car that only look good"), "TripTrims", [] { return bTrims; }, [](bool b) { bTrims = b; }).Starts(1).EveryCar();
		static const TCHAR* const Says[TrimKinds] = { TEXT("Try the next one on the antenna"), TEXT("Try the next one in the air"), TEXT("Try the next one on a string"), TEXT("Try what flies when a boss falls"), TEXT("Try the next horn") };
		for (int32 i = 0; i < TrimKinds; ++i)
			P.Action(Says[i], [i]
			{
				const TArray<FTrim>& List = All();
				int32 At = List.IndexOfByPredicate([i](const FTrim& T) { return T.Name == Try[i]; });
				do ++At; while (List.IsValidIndex(At) && int32(List[At].Kind) != i);
				Try[i] = List.IsValidIndex(At) ? List[At].Name : NAME_None;
			}, [i] { const FTrim* T = Find(Try[i]); return T ? T->Title : FString(TEXT("What the car wears")); }).Live();
		P.Number(TEXT("How big they are"), TEXT("x"), "TripTrimSize", .1, .4, 3, 1, [] { return Size; }, [](double V) { Size = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How much the antenna swings"), TEXT("x"), "TripTrimBend", .1, 0, 3, 1, [] { return Bend; }, [](double V) { Bend = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("How long the string is"), TEXT("x"), "TripTrimString", .1, .5, 3, 1, [] { return StringLong; }, [](double V) { StringLong = float(V); }).Starts(1).EveryCar();
		P.Switch(TEXT("The horn greets bosses"), "TripHonks", [] { return bHonks; }, [](bool b) { bHonks = b; }).Starts(1).EveryCar();
		P.Action(TEXT("Honk now"), [Trip] { if (ARoadTrip* T = Trip()) Honk(*T); }, [] { return FString::Printf(TEXT("%d times"), Honked); }).Live().When(OnRoad);
		P.Action(TEXT("As if a boss fell"), [Trip] { if (ARoadTrip* T = Trip()) Party(*T); }, [] { return FString::Printf(TEXT("%d in the air"), Flying); }).Live().When(OnRoad);
		P.Action(TEXT("Get all of them"), [] { for (const FTrim& T : All()) Book().SetNote(Owns(T.Name), 1.f); }, [] { return FString::Printf(TEXT("%d of %d"), Owned(), All().Num()); }).Live();
		P.Action(TEXT("Give all of them away"), [] { Book().Prune([](FName K) { return K.ToString().StartsWith(TEXT("Trim.")); }); }).Live();
	}, ShowTrimsPage);
}
