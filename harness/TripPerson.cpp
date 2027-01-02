// Human-like Road Trip drivers for balance testing:
//   evening  - a first evening at the keyboard
//   regular  - a regular player
//   fan      - a fan of the genre
// Every driver sees only what is inside the game's camera picture, reacts after 0.25 to 0.5 s,
// steers with discrete keyboard keys (-1 / 0 / +1), focuses on one thing at a time,
// makes human steering and judgement mistakes, picks cards by what sounds fun, and forgets the special.
#include "TripPerson.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBot.h"
#include <algorithm>
#include <cmath>
#include <deque>
#include <vector>

namespace TripPersonLocal
{
	struct FProfile
	{
		float SightMetres = 56.f;
		float EdgeMargin = 0.94f;
		float ReactMin = 0.32f;
		float ReactMax = 0.40f;
		float DwellMin = 0.90f;
		float DwellMax = 1.40f;
		float SwitchPause = 0.18f;
		float InterruptDist = 17.f;
		float InterruptDeg = 32.f;
		float FullTurnDeg = 24.f;
		float DeadzoneDeg = 11.f;
		float TapOn = 0.12f;
		float TapOff = 0.10f;
		float MinHold = 0.11f;
		float LiftGasChance = 0.08f;
		float UnstickDelay = 1.35f;
		float WrongWayChance = 0.09f;
		float OverHoldRate = 0.22f;
		float MarginErrorCm = 170.f;
		float OpenBossNotice = 0.70f;
		float BoostThreshold = 0.55f;
		bool bSmartBoost = false;
		bool bUsesDrift = false;
		float RepairHealth = 0.48f;
		float ExitNotice = 0.75f;
		float JobInterest = 0.45f;
		float CardNoise = 2.0f;
		float FunBias = 1.0f;
		float EvolveWeight = 6.5f;
		float SetWeight = 2.0f;
		float GoesWithWeight = 3.5f;
		float NewToyBonus = 3.2f;
		float RiskyRulePenalty = 0.5f;
		float RerollFloor = 3.0f;
		float SpecialForgetMin = 18.f;
		float SpecialForgetMax = 50.f;
		float SpecialUseChance = 0.50f;
		float SpecialPanicHp = 0.55f;
	};

	const FProfile& ProfileOf(EPersonKind Kind)
	{
		static const FProfile Evening = {
			/*SightMetres*/ 44.f, /*EdgeMargin*/ 0.84f,
			/*ReactMin*/ 0.42f, /*ReactMax*/ 0.50f,
			/*DwellMin*/ 1.60f, /*DwellMax*/ 2.40f, /*SwitchPause*/ 0.28f,
			/*InterruptDist*/ 11.f, /*InterruptDeg*/ 20.f,
			/*FullTurnDeg*/ 28.f, /*DeadzoneDeg*/ 16.f,
			/*TapOn*/ 0.17f, /*TapOff*/ 0.12f, /*MinHold*/ 0.16f,
			/*LiftGasChance*/ 0.30f, /*UnstickDelay*/ 2.00f,
			/*WrongWayChance*/ 0.20f, /*OverHoldRate*/ 0.48f, /*MarginErrorCm*/ 300.f,
			/*OpenBossNotice*/ 0.28f, /*BoostThreshold*/ 0.82f,
			/*bSmartBoost*/ false, /*bUsesDrift*/ false,
			/*RepairHealth*/ 0.30f, /*ExitNotice*/ 0.42f, /*JobInterest*/ 0.22f,
			/*CardNoise*/ 3.8f, /*FunBias*/ 1.5f, /*EvolveWeight*/ 1.2f,
			/*SetWeight*/ 0.2f, /*GoesWithWeight*/ 0.6f, /*NewToyBonus*/ 4.2f,
			/*RiskyRulePenalty*/ -2.8f, /*RerollFloor*/ -99.f,
			/*SpecialForgetMin*/ 65.f, /*SpecialForgetMax*/ 160.f,
			/*SpecialUseChance*/ 0.18f, /*SpecialPanicHp*/ 0.42f
		};
		static const FProfile Regular = {
			/*SightMetres*/ 52.f, /*EdgeMargin*/ 0.90f,
			/*ReactMin*/ 0.34f, /*ReactMax*/ 0.43f,
			/*DwellMin*/ 1.15f, /*DwellMax*/ 1.75f, /*SwitchPause*/ 0.22f,
			/*InterruptDist*/ 15.f, /*InterruptDeg*/ 28.f,
			/*FullTurnDeg*/ 25.f, /*DeadzoneDeg*/ 13.f,
			/*TapOn*/ 0.14f, /*TapOff*/ 0.11f, /*MinHold*/ 0.13f,
			/*LiftGasChance*/ 0.14f, /*UnstickDelay*/ 1.55f,
			/*WrongWayChance*/ 0.13f, /*OverHoldRate*/ 0.30f, /*MarginErrorCm*/ 210.f,
			/*OpenBossNotice*/ 0.58f, /*BoostThreshold*/ 0.64f,
			/*bSmartBoost*/ false, /*bUsesDrift*/ false,
			/*RepairHealth*/ 0.42f, /*ExitNotice*/ 0.68f, /*JobInterest*/ 0.40f,
			/*CardNoise*/ 2.6f, /*FunBias*/ 1.25f, /*EvolveWeight*/ 2.8f,
			/*SetWeight*/ 0.6f, /*GoesWithWeight*/ 1.2f, /*NewToyBonus*/ 3.5f,
			/*RiskyRulePenalty*/ -0.4f, /*RerollFloor*/ 1.2f,
			/*SpecialForgetMin*/ 55.f, /*SpecialForgetMax*/ 125.f,
			/*SpecialUseChance*/ 0.25f, /*SpecialPanicHp*/ 0.46f
		};
		static const FProfile Fan = {
			/*SightMetres*/ 62.f, /*EdgeMargin*/ 0.98f,
			/*ReactMin*/ 0.25f, /*ReactMax*/ 0.31f,
			/*DwellMin*/ 0.65f, /*DwellMax*/ 1.00f, /*SwitchPause*/ 0.14f,
			/*InterruptDist*/ 22.f, /*InterruptDeg*/ 40.f,
			/*FullTurnDeg*/ 21.f, /*DeadzoneDeg*/ 9.f,
			/*TapOn*/ 0.10f, /*TapOff*/ 0.08f, /*MinHold*/ 0.09f,
			/*LiftGasChance*/ 0.03f, /*UnstickDelay*/ 1.05f,
			/*WrongWayChance*/ 0.06f, /*OverHoldRate*/ 0.11f, /*MarginErrorCm*/ 100.f,
			/*OpenBossNotice*/ 0.86f, /*BoostThreshold*/ 0.58f,
			/*bSmartBoost*/ true, /*bUsesDrift*/ true,
			/*RepairHealth*/ 0.55f, /*ExitNotice*/ 0.88f, /*JobInterest*/ 0.62f,
			/*CardNoise*/ 1.4f, /*FunBias*/ 0.90f, /*EvolveWeight*/ 7.5f,
			/*SetWeight*/ 2.8f, /*GoesWithWeight*/ 4.2f, /*NewToyBonus*/ 2.2f,
			/*RiskyRulePenalty*/ 2.4f, /*RerollFloor*/ 3.6f,
			/*SpecialForgetMin*/ 25.f, /*SpecialForgetMax*/ 65.f,
			/*SpecialUseChance*/ 0.52f, /*SpecialPanicHp*/ 0.56f
		};
		return Kind == EPersonKind::Evening ? Evening : Kind == EPersonKind::Fan ? Fan : Regular;
	}

	struct FCamView
	{
		bool bValid = false;
		FVector CarPos = FVector::ZeroVector;
		FVector CamPos = FVector::ZeroVector;
		FQuat CamQuat = FQuat::Identity;
		double Wide = 1.0;
		double WideZ = 0.5625;
	};

	FCamView CaptureCam(ARoadTrip& Trip, double EdgeMargin)
	{
		FCamView V;
		const ABuggyPawn* Car = Trip.Car();
		if (!Car) return V;
		const UWorld* W = Trip.GetWorld();
		const APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr;
		const APlayerCameraManager* Eye = PC ? PC->PlayerCameraManager : nullptr;
		if (!Eye) return V;
		V.bValid = true;
		V.CarPos = Car->GetActorLocation();
		V.CamPos = Eye->GetCameraLocation();
		V.CamQuat = Eye->GetCameraRotation().Quaternion();
		V.Wide = FMath::Tan(FMath::DegreesToRadians(Car->CameraFov() * .5)) * EdgeMargin;
		V.WideZ = V.Wide * 9. / 16.;
		return V;
	}

	bool SeePlace(const FCamView& V, const FVector& Place, double MaxMetres)
	{
		if (!V.bValid) return false;
		const double MaxCm = MaxMetres * 100.;
		const double Dx = Place.X - V.CarPos.X, Dy = Place.Y - V.CarPos.Y;
		if (Dx * Dx + Dy * Dy > MaxCm * MaxCm) return false;
		const FVector To = V.CamQuat.UnrotateVector(Place + FVector(0, 0, 150) - V.CamPos);
		return To.X > 50. && FMath::Abs(To.Y) < To.X * V.Wide && FMath::Abs(To.Z) < To.X * V.WideZ;
	}

	bool SeeDanger(const FCamView& V, const FTripDanger& D, const FVector2f& CarPos, double CarZ, double Clock, const FProfile& P)
	{
		const auto Check = [&](const FVector2f& Pt)
		{
			return SeePlace(V, FVector(Pt.X, Pt.Y, CarZ), P.SightMetres);
		};
		if (Check(D.At)) return true;
		if (D.Kind == FTripDanger::EKind::Lane)
		{
			if (Check(D.At + D.Way * (D.Length * 0.5f)) || Check(D.At + D.Way * D.Length)) return true;
			const float Proj = FMath::Clamp(FVector2f::DotProduct(CarPos - D.At, D.Way), 0.f, D.Length);
			return Check(D.At + D.Way * Proj);
		}
		if (D.Kind == FTripDanger::EKind::Front)
		{
			const FVector2f Dir = (CarPos - D.At).GetSafeNormal();
			const float R = Clock >= D.Lands ? D.Front(Clock) : FMath::Min(D.Radius, 400.f);
			return Check(D.At + Dir * R);
		}
		const FVector2f Dir = (CarPos - D.At).GetSafeNormal();
		return Check(D.At + Dir * D.Radius);
	}

	float AngleDeltaDeg(float FromDeg, float ToDeg)
	{
		float D = FMath::Fmod(ToDeg - FromDeg + 540.f, 360.f) - 180.f;
		if (D < -180.f) D += 360.f;
		return D;
	}

	float DirToDeg(const FVector2f& V)
	{
		return FMath::RadiansToDegrees(std::atan2(V.Y, V.X));
	}

	bool HasFunWord(const FString& Lower)
	{
		static const TCHAR* Words[] = {
			TEXT("shark"), TEXT("nuclear"), TEXT("fire"), TEXT("flame"), TEXT("meteor"),
			TEXT("ufo"), TEXT("alien"), TEXT("octopus"), TEXT("kraken"), TEXT("whale"),
			TEXT("disco"), TEXT("laser"), TEXT("tornado"), TEXT("tsunami"), TEXT("black hole"),
			TEXT("flamingo"), TEXT("popcorn"), TEXT("duck"), TEXT("whoopee"), TEXT("ram"),
			TEXT("doughnut"), TEXT("bomb"), TEXT("boom"), TEXT("bang"), TEXT("wild"),
			TEXT("giant"), TEXT("gravity"), TEXT("ghost"), TEXT("pinball"), TEXT("flip-flop"),
			TEXT("no speed limit"), TEXT("wide load"), TEXT("hot sauce"), TEXT("snow globe"),
			TEXT("blender"), TEXT("abduction"), TEXT("bowling"), TEXT("crab")
		};
		for (const TCHAR* W : Words)
			if (Lower.Contains(W)) return true;
		return false;
	}

	bool IsRiskyCard(FName Name)
	{
		return Name == "CrackedWindshield" || Name == "Passengers" || Name == "WildAnimals" || Name == "DeadEnd";
	}

	bool IsSurvivalCard(FName Name)
	{
		return Name == "SpareTire" || Name == "BumperSticker" || Name == "DuctTape" || Name == "SecondSpare" || Name == "TuneHealth" || Name == "FreeParking";
	}

	enum class EFocus : uint8
	{
		Cruise,
		Dodge,
		OpenBoss,
		Boss,
		Chest,
		Stars,
		Repair,
		Exit,
		Job,
		Unstick
	};

	struct FSeenFoe
	{
		FVector2f Pos = FVector2f::ZeroVector;
		bool bBig = false;
		bool bBoss = false;
		bool bChain = false;
	};

	struct FSnapshot
	{
		double Clock = 0.;
		FVector2f CarPos = FVector2f::ZeroVector;
		float CarYaw = 0.f;
		float Pace = 0.f;
		float HealthShare = 1.f;
		float Boost = 0.f;
		bool bGrounded = true;
		bool bBoosting = false;
		bool bJustHurt = false;
		FVector2f HurtFrom = FVector2f::ZeroVector;
		bool bHasHurtFrom = false;
		bool bBossInView = false;
		bool bOpenBossInView = false;
		bool bBossKneeling = false;
		FVector2f BossPos = FVector2f::ZeroVector;
		int32 OpenBossId = 0;
		bool bHasChest = false;
		FVector2f ChestPos = FVector2f::ZeroVector;
		bool bHasStar = false;
		FVector2f StarPos = FVector2f::ZeroVector;
		int32 StarCount = 0;
		bool bHasRepair = false;
		float RepairYawDeg = 0.f;
		float RepairMetres = 999.f;
		bool bHasExit = false;
		FVector2f ExitPos = FVector2f::ZeroVector;
		bool bHasJob = false;
		FVector2f JobPos = FVector2f::ZeroVector;
		bool bJobDrift = false;
		bool bChainAhead = false;
		bool bFrontAhead = false;
		int32 CloseCrowd = 0;
		std::vector<FTripDanger> Dangers;
		std::vector<FSeenFoe> Foes;
	};
}

struct FTripPerson::FImpl
{
	EPersonKind Kind = EPersonKind::Regular;
	std::deque<TripPersonLocal::FSnapshot> History;
	float SampleAcc = 0.f;
	float PickWait = 0.f;
	float ReactDelay = 0.35f;
	float ReactJitterIn = 0.f;
	TripPersonLocal::EFocus Focus = TripPersonLocal::EFocus::Cruise;
	float FocusLeft = 0.f;
	float SwitchPause = 0.f;
	FVector2f FocusPoint = FVector2f::ZeroVector;
	double FocusDangerBorn = -1.;
	int32 FocusDangerOwner = -1;
	int32 KeySteer = 0;
	int32 KeyThrottle = 1;
	float KeyHoldLeft = 0.f;
	float TapPhase = 0.f;
	bool bTapOn = false;
	float OopsTimer = 0.f;
	int32 OopsSteer = 0;
	float SlowTimer = 0.f;
	float BackTimer = 0.f;
	int32 BackSteer = -1;
	float WanderYaw = 0.f;
	float WanderLeft = 0.f;
	float LastHealth = -1.f;
	float SpecialReadyFor = 0.f;
	float SpecialNextCheck = 0.f;
	bool bWasSpecialReady = false;
	bool bWasOpenInView = false;
	bool bNoticedOpenBoss = false;
	float KneelRecheck = 0.f;
	int32 LastExitCount = 0;
	bool bNoticedExit = false;
	int32 LastRerollDealt = -1;
	bool bWasPicking = false;
};

FTripPerson::FTripPerson() : Impl(std::make_unique<FImpl>()) {}
FTripPerson::~FTripPerson() = default;
FTripPerson::FTripPerson(FTripPerson&&) noexcept = default;
FTripPerson& FTripPerson::operator=(FTripPerson&&) noexcept = default;

EPersonKind FTripPerson::Parse(FName Name)
{
	if (Name == "evening" || Name == "first") return EPersonKind::Evening;
	if (Name == "regular") return EPersonKind::Regular;
	if (Name == "fan") return EPersonKind::Fan;
	return EPersonKind::None;
}

void FTripPerson::Reset(FName Name, int32 Seed)
{
	Who = Name;
	Dice.Initialize(Seed ? Seed : 1);
	Stats = FPersonStats();
	Impl = std::make_unique<FImpl>();
	Impl->Kind = Parse(Name);
	if (Impl->Kind == EPersonKind::None) Impl->Kind = EPersonKind::Regular;
	const TripPersonLocal::FProfile& P = TripPersonLocal::ProfileOf(Impl->Kind);
	Impl->ReactDelay = Dice.FRandRange(P.ReactMin, P.ReactMax);
	Impl->SpecialNextCheck = Dice.FRandRange(P.SpecialForgetMin, P.SpecialForgetMax);
}

int32 FTripPerson::PickCard(ARoadTrip& Trip)
{
	using namespace TripPersonLocal;
	const TArray<FTripCard>& Cards = Trip.Meta.Cards(Trip);
	if (Cards.IsEmpty()) return 0;
	if (Trip.Meta.About() == ETripPick::Merge)
	{
		// Almost everybody merges two weapons into a super weapon, though a first-evening player sometimes keeps both out of curiosity.
		const float MergeChance = Impl->Kind == EPersonKind::Evening ? 0.60f : Impl->Kind == EPersonKind::Regular ? 0.96f : 0.99f;
		if (Cards.Num() > 1 && Dice.FRand() > MergeChance) return Cards.Num() - 1;
		return 0;
	}
	if (Trip.Meta.TakesAll()) return 0;

	const FProfile& P = ProfileOf(Impl->Kind);
	const float HpShare = Trip.Health / FMath::Max(Trip.MaxHealth, 1.f);

	auto ScoreCards = [&](int32& BestIdx, float& BestScore, bool& bBestFun)
	{
		const TArray<FTripCard>& Cur = Trip.Meta.Cards(Trip);
		BestIdx = 0;
		BestScore = -1e9f;
		bBestFun = false;
		for (int32 i = 0; i < Cur.Num(); ++i)
		{
			const FTripCard& C = Cur[i];
			float Worth = 1.0f;
			bool bFun = false;
			const FString Lower = (C.Title + TEXT(" ") + C.What).ToLower();
			if (HasFunWord(Lower)) { Worth += 2.6f * P.FunBias; bFun = true; }
			Worth += float(C.Rarity) * 1.7f * P.FunBias;
			if (C.Kind == ETripCard::Weapon)
			{
				if (C.From == 0) { Worth += P.NewToyBonus; bFun = true; }
				else Worth += 1.2f + float(C.Level) * 0.45f;
			}
			else if (C.Kind == ETripCard::Stunt)
			{
				Worth += (C.From == 0 ? P.NewToyBonus * 0.95f : 1.6f) * P.FunBias;
				bFun = true;
			}
			else if (C.Kind == ETripCard::Gold)
			{
				Worth += (C.Way == "Double" || C.Way == "Heavy" ? 3.5f : 2.2f);
				bFun = true;
			}
			else if (C.Kind == ETripCard::Rule)
			{
				// Wild-sounding rules tempt first-evening players even when risky!
				if (IsRiskyCard(C.Name))
				{
					Worth -= P.RiskyRulePenalty * (HpShare < 0.55f ? 1.8f : 1.0f);
					if (Impl->Kind == EPersonKind::Evening) bFun = true;
				}
				else
				{
					Worth += 2.2f * P.FunBias;
					bFun = true;
				}
			}
			else if (C.Kind == ETripCard::Effect || C.Kind == ETripCard::Souvenir)
			{
				if (IsRiskyCard(C.Name)) Worth -= P.RiskyRulePenalty * (HpShare < 0.6f ? 1.6f : 0.8f);
				else if (IsSurvivalCard(C.Name))
				{
					const float Need = Impl->Kind == EPersonKind::Evening ? 0.28f : Impl->Kind == EPersonKind::Regular ? 0.48f : 0.58f;
					Worth += HpShare < Need ? 4.5f : -0.6f * P.FunBias;
				}
				else Worth += 0.4f;
			}
			else if (C.Kind == ETripCard::TuneUp)
			{
				if (C.Name == "TuneHealth" && HpShare < 0.5f) Worth += 3.5f;
				else Worth += 0.5f;
			}

			if (C.bEvolves)
			{
				const bool bNotices = Impl->Kind != EPersonKind::Evening || Dice.FRand() < 0.35f;
				if (bNotices) { Worth += P.EvolveWeight; bFun = true; }
			}
			if (!C.GoesWith.IsEmpty()) Worth += P.GoesWithWeight;
			if (Trip.Meta.Sets.IsNew(Trip, Trip.Meta, C.Name)) Worth += P.SetWeight;

			Worth += Dice.FRandRange(-P.CardNoise, P.CardNoise);
			if (Worth > BestScore)
			{
				BestScore = Worth;
				BestIdx = i;
				bBestFun = bFun;
			}
		}
	};

	int32 BestIdx = 0;
	float BestScore = 0.f;
	bool bBestFun = false;
	ScoreCards(BestIdx, BestScore, bBestFun);

	// Regulars and fans occasionally hit reroll if the whole hand looks boring.
	if (BestScore < P.RerollFloor && Trip.Meta.CanRoll() && Impl->LastRerollDealt != Trip.Meta.Dealt)
	{
		Impl->LastRerollDealt = Trip.Meta.Dealt;
		if (Trip.Meta.Roll(Trip))
		{
			++Stats.RerollsUsed;
			ScoreCards(BestIdx, BestScore, bBestFun);
		}
	}

	++Stats.CardsPicked;
	if (bBestFun) ++Stats.FunCardsPicked;
	return BestIdx;
}

void FTripPerson::Drive(ARoadTrip& Trip, float Dt)
{
	using namespace TripPersonLocal;
	ABuggyPawn& Car = *Trip.Buggy;
	FBuggyInput& In = Car.AutoInput;
	Car.bAutoDrive = true;
	In = FBuggyInput();

	if (Trip.bAtFinish) { Trip.Press(EKeys::Enter); return; }
	if (Trip.Loot()->IsPicking())
	{
		if (!Impl->bWasPicking) { Impl->bWasPicking = true; Impl->PickWait = 0.f; }
		if ((Impl->PickWait += FApp::GetDeltaTime()) > 0.5f)
		{
			Impl->PickWait = 0.f;
			Impl->bWasPicking = false;
			Trip.Choose(PickCard(Trip));
			// Coming back from the card screen breaks focus briefly, like a real person resuming control.
			Impl->SwitchPause = FMath::Max(Impl->SwitchPause, 0.20f);
		}
		return;
	}
	Impl->bWasPicking = false;

	const FProfile& P = ProfileOf(Impl->Kind);
	const double Clock = Trip.Crowd()->Clock();
	const FBuggyState& S = Car.GetState();
	const FVector At = Car.GetActorLocation();
	const FVector2f Pos(At.X, At.Y);
	const float Yaw = Car.GetActorRotation().Yaw;
	const float Pace = S.Velocity.Size2D() * 0.01f;
	const float HpShare = Trip.Health / FMath::Max(Trip.MaxHealth, 1.f);
	++Stats.Frames;

	// ---- 1. Sample what is currently in the camera picture (20 Hz) ----
	Impl->SampleAcc -= Dt;
	if (Impl->History.empty() || Impl->SampleAcc <= 0.f)
	{
		Impl->SampleAcc = 0.05f;
		FSnapshot Snap;
		Snap.Clock = Clock;
		Snap.CarPos = Pos;
		Snap.CarYaw = Yaw;
		Snap.Pace = Pace;
		Snap.HealthShare = HpShare;
		Snap.Boost = S.Boost;
		Snap.bGrounded = S.GroundedWheels > 0;
		Snap.bBoosting = S.bBoosting;
		if (Impl->LastHealth >= 0.f && Trip.Health < Impl->LastHealth - 0.5f)
		{
			Snap.bJustHurt = true;
			if (Trip.Hurts.Num() && Trip.Hurts.Last().bFrom)
			{
				Snap.bHasHurtFrom = true;
				Snap.HurtFrom = FVector2f(Trip.Hurts.Last().From.X, Trip.Hurts.Last().From.Y);
			}
		}
		Impl->LastHealth = Trip.Health;

		const FCamView Cam = CaptureCam(Trip, P.EdgeMargin);

		// Visible dangers only (must pass camera frustum check).
		for (const FTripDanger& D : Trip.Enemies().Dangers)
		{
			if (D.bDone || D.bToy || Clock > D.Ends) continue;
			const bool bVisible = SeeDanger(Cam, D, Pos, At.Z, Clock, P);
			if (bVisible)
			{
				Snap.Dangers.push_back(D);
				if (D.Kind == FTripDanger::EKind::Front && D.Reaches(Pos, Clock, 0.7f, 260.f)) Snap.bFrontAhead = true;
			}
			else if (D.Reaches(Pos, Clock, 0.65f, 180.f))
			{
				++Stats.OffscreenDangers;
			}
		}

		// Visible foes within sight (capped to closest 64 so sampling stays cheap).
		struct FDistFoe { float DistSq; FSeenFoe Foe; };
		std::vector<FDistFoe> Seen;
		Seen.reserve(64);
		const float FoeSightCm = FMath::Min(P.SightMetres, 36.f) * 100.f;
		const double FoeSightM = FMath::Min<double>(P.SightMetres, 36.);
		Trip.Crowd()->Near(Pos, FoeSightCm, [&](const FSurfer& X)
		{
			if (X.bDead || X.bUnder) return;
			const float D2 = FVector2f::DistSquared(Pos, X.Flat());
			if (D2 < 1000.f * 1000.f) ++Snap.CloseCrowd;
			if (!SeePlace(Cam, X.Pos, FoeSightM)) return;
			const bool bChain = X.Info->Name == "ChainSurfer";
			if (bChain && D2 < 1800.f * 1800.f) Snap.bChainAhead = true;
			FSeenFoe F;
			F.Pos = X.Flat();
			F.bBig = X.Info->bBoss || X.MaxHealth > 150.f;
			F.bBoss = X.Info->bBoss;
			F.bChain = bChain;
			Seen.push_back({ D2, F });
		});
		if (Seen.size() > 64)
		{
			std::nth_element(Seen.begin(), Seen.begin() + 64, Seen.end(), [](const FDistFoe& A, const FDistFoe& B) { return A.DistSq < B.DistSq; });
			Seen.resize(64);
		}
		Snap.Foes.reserve(Seen.size());
		for (const FDistFoe& DF : Seen) Snap.Foes.push_back(DF.Foe);

		// Open boss (must be in camera picture).
		if (const FTripBoss* Open = Trip.Enemies().OpenBoss())
		{
			if (const FSurfer* BX = Trip.Crowd()->Find(Open->Id); BX && !BX->bUnder && SeePlace(Cam, BX->Pos, P.SightMetres))
			{
				Snap.bOpenBossInView = true;
				Snap.bBossKneeling = Open->bKneels;
				Snap.bBossInView = true;
				Snap.BossPos = BX->Flat();
				Snap.OpenBossId = Open->Id;
			}
		}
		else if (const FSurfer* BX = Trip.BossId ? Trip.Crowd()->Find(Trip.BossId) : nullptr)
		{
			if (!BX->bUnder && SeePlace(Cam, BX->Pos, P.SightMetres))
			{
				Snap.bBossInView = true;
				Snap.BossPos = BX->Flat();
			}
		}

		// Nearest visible chest.
		float BestChest = 1e18f;
		for (const FChest& B : Trip.Loot()->Chests())
		{
			if (!SeePlace(Cam, B.At, P.SightMetres)) continue;
			const float D2 = FVector2f::DistSquared(Pos, FVector2f(B.At.X, B.At.Y));
			if (D2 < BestChest) { BestChest = D2; Snap.bHasChest = true; Snap.ChestPos = FVector2f(B.At.X, B.At.Y); }
		}

		// Brightest visible star cluster (a real player looks at a pile of stars on screen).
		float BestStarD2 = 1e18f;
		const double StarSightM = FMath::Min<double>(P.SightMetres, 32.);
		for (const FXpDrop& D : Trip.Stars())
		{
			if (!SeePlace(Cam, D.At, StarSightM)) continue;
			++Snap.StarCount;
			const float D2 = FVector2f::DistSquared(Pos, FVector2f(D.At.X, D.At.Y));
			if (D2 < BestStarD2 && D2 > 120.f * 120.f) { BestStarD2 = D2; Snap.bHasStar = true; Snap.StarPos = FVector2f(D.At.X, D.At.Y); }
		}

		// HUD arrows the real game draws on screen (repair stop, active job, exit gates).
		if (Trip.bNeedsFix && !Trip.StopName.IsEmpty() && Trip.StopMetres < 350.f)
		{
			Snap.bHasRepair = true;
			Snap.RepairYawDeg = Yaw + Trip.StopTurn;
			Snap.RepairMetres = Trip.StopMetres;
		}
		if (Trip.Journey.Exits.Num())
		{
			const TArray<FTripExit>& Out = Trip.Journey.Exits;
			const FTripExit& Pick = (HpShare < P.RepairHealth && Out.Last().Perk == ETripPerk::Repair) ? Out.Last() : Out[0];
			if (SeePlace(Cam, Pick.At, 140.) || Trip.Journey.OpenFor > 2.5f)
			{
				Snap.bHasExit = true;
				Snap.ExitPos = FVector2f(Pick.At.X, Pick.At.Y);
			}
		}
		if (Trip.Jobs.Places.Num())
		{
			const FVector& Jp = Trip.Jobs.Places[0];
			if (Trip.Jobs.IsRunning() || SeePlace(Cam, Jp, P.SightMetres))
			{
				Snap.bHasJob = true;
				Snap.JobPos = FVector2f(Jp.X, Jp.Y);
				if (const FTripJobInfo* J = Trip.Jobs.IsRunning() ? Trip.Jobs.Info() : nullptr)
					Snap.bJobDrift = J->Kind == ETripTask::Drift;
			}
		}

		Impl->History.push_back(std::move(Snap));
		while (Impl->History.size() > 18 && Clock - Impl->History.front().Clock > 0.75)
			Impl->History.pop_front();
	}

	// ---- 2. Reaction delay (0.25 to 0.50 s) ----
	if ((Impl->ReactJitterIn -= Dt) <= 0.f)
	{
		Impl->ReactJitterIn = Dice.FRandRange(1.2f, 2.4f);
		Impl->ReactDelay = Dice.FRandRange(P.ReactMin, P.ReactMax);
	}
	const double TargetClock = Clock - double(Impl->ReactDelay);
	const FSnapshot* Perceived = &Impl->History.front();
	for (const FSnapshot& Snap : Impl->History)
	{
		if (Snap.Clock <= TargetClock) Perceived = &Snap;
		else break;
	}
	const FSnapshot& Eye = *Perceived;

	// ---- 3. Special forgetfulness ----
	if (Trip.Meta.Special.IsReady())
	{
		if (!Impl->bWasSpecialReady)
		{
			Impl->bWasSpecialReady = true;
			Impl->SpecialReadyFor = 0.f;
			Impl->SpecialNextCheck = Dice.FRandRange(P.SpecialForgetMin, P.SpecialForgetMax);
		}
		Impl->SpecialReadyFor += Dt;
		Stats.SpecialReadySeconds += Dt;
		Impl->SpecialNextCheck -= Dt;
		if (Impl->SpecialNextCheck <= 0.f)
		{
			const bool bUrgent = Impl->Kind == EPersonKind::Evening
				? (Eye.HealthShare < P.SpecialPanicHp)
				: (Eye.HealthShare < P.SpecialPanicHp || Eye.bBossInView || Eye.CloseCrowd > 18);
			if (bUrgent && Dice.FRand() < P.SpecialUseChance)
			{
				if (Trip.Meta.Special.Press(Trip, Trip.Meta))
				{
					++Stats.SpecialsUsed;
					Impl->bWasSpecialReady = false;
				}
			}
			// If they forgot again, they don't re-check every 4 seconds; it slips their mind for another stretch.
			Impl->SpecialNextCheck = Dice.FRandRange(P.SpecialForgetMin * 0.45f, P.SpecialForgetMax * 0.65f);
		}
	}
	else
	{
		Impl->bWasSpecialReady = false;
	}

	// ---- 4. Stuck in crowd (clumsy human unsticking) ----
	Impl->SlowTimer = (Eye.Pace < 2.5f && Eye.bGrounded) ? Impl->SlowTimer + Dt : 0.f;
	if (Impl->SlowTimer > P.UnstickDelay)
	{
		Impl->BackTimer = Dice.FRandRange(0.75f, 1.15f);
		Impl->BackSteer = Dice.FRand() < 0.5f ? -1 : 1;
		Impl->SlowTimer = 0.f;
		Impl->Focus = EFocus::Unstick;
		Impl->FocusLeft = Impl->BackTimer;
		++Stats.FocusSwitches;
	}
	if (Impl->BackTimer > 0.f)
	{
		Impl->BackTimer -= Dt;
		In.Throttle = -1.f;
		In.Steer = float(Impl->BackSteer);
		In.bBoost = P.bSmartBoost && Eye.Boost > 0.25f && Impl->BackTimer < 0.35f;
		return;
	}

	// ---- 5. Check acute visible dangers (with human margin error & tunnel-vision check) ----
	const float EyeYawRad = FMath::DegreesToRadians(Eye.CarYaw);
	const FVector2f EyeFwd(std::cos(EyeYawRad), std::sin(EyeYawRad));
	const FTripDanger* UrgentDanger = nullptr;
	float UrgentDist = 1e9f;
	bool bTunnelMissedDanger = false;
	for (const FTripDanger& D : Eye.Dangers)
	{
		// A first-evening player doesn't yet recognize every ground warning ring/lane on sight.
		if (Impl->Kind == EPersonKind::Evening && (((int32(D.Born * 97.) + D.Owner) & 0x7fffffff) % 100) >= 55) continue;
		const float EffMargin = FMath::Max(40.f, 220.f - P.MarginErrorCm);
		bool bThreat = false;
		const float MaxLook = Impl->Kind == EPersonKind::Evening ? 14.f : Impl->Kind == EPersonKind::Regular ? 18.f : 22.f;
		for (const float M : { 0.f, 6.f, 13.f, 21.f })
		{
			if (M > MaxLook) break;
			const FVector2f Probe = Eye.CarPos + EyeFwd * (M * 100.f);
			const double Arrive = Eye.Clock + double(M / FMath::Max(Eye.Pace, 6.f));
			if (D.Reaches(Probe, Arrive, 0.55f, EffMargin)) { bThreat = true; break; }
		}
		if (!bThreat) continue;

		const float DistM = FVector2f::Distance(Eye.CarPos, D.At) * 0.01f;
		const float OffDeg = FMath::Abs(AngleDeltaDeg(Eye.CarYaw, DirToDeg(D.At - Eye.CarPos)));
		const bool bBusy = Impl->Focus != EFocus::Cruise && Impl->Focus != EFocus::Dodge && Impl->FocusLeft > 0.f;
		const bool bBreaksTunnel = !bBusy || (DistM < P.InterruptDist && OffDeg < P.InterruptDeg) || Eye.bJustHurt;
		if (!bBreaksTunnel)
		{
			bTunnelMissedDanger = true;
			continue;
		}
		// Did reaction delay already make it too late to dodge?
		if (D.Lands - Clock < double(Impl->ReactDelay * 0.55f)) ++Stats.LateDangers;
		if (DistM < UrgentDist)
		{
			UrgentDist = DistM;
			UrgentDanger = &D;
		}
	}
	if (bTunnelMissedDanger) ++Stats.TunnelMisses;

	// ---- 6. Single-thing-at-a-time attention spotlight ----
	Impl->FocusLeft -= Dt;
	Impl->SwitchPause = FMath::Max(0.f, Impl->SwitchPause - Dt);
	if (!Eye.bOpenBossInView) Impl->bWasOpenInView = false;

	if (UrgentDanger)
	{
		const bool bNewDanger = (Impl->Focus != EFocus::Dodge) || (UrgentDanger->Born != Impl->FocusDangerBorn || UrgentDanger->Owner != Impl->FocusDangerOwner);
		if (bNewDanger)
		{
			Impl->Focus = EFocus::Dodge;
			Impl->FocusDangerBorn = UrgentDanger->Born;
			Impl->FocusDangerOwner = UrgentDanger->Owner;
			Impl->FocusPoint = UrgentDanger->At;
			Impl->FocusLeft = Dice.FRandRange(0.55f, 0.95f);
			Impl->SwitchPause = P.SwitchPause * 0.5f;
			++Stats.FocusSwitches;
			// Occasional human wrong-way flinch!
			if (Dice.FRand() < P.WrongWayChance)
			{
				const float DangerDeg = AngleDeltaDeg(Eye.CarYaw, DirToDeg(UrgentDanger->At - Eye.CarPos));
				Impl->OopsSteer = DangerDeg >= 0.f ? 1 : -1; // turns TOWARD danger briefly!
				Impl->OopsTimer = Dice.FRandRange(0.24f, 0.40f);
				++Stats.Mistakes;
			}
		}
	}
	else if (Impl->FocusLeft <= 0.f)
	{
		// Pick ONE single thing from the delayed camera picture to look at for the next Dwell window.
		EFocus NextFocus = EFocus::Cruise;
		FVector2f NextPt = Eye.CarPos + EyeFwd * 2500.f;

		if (Eye.bOpenBossInView)
		{
			if (!Impl->bWasOpenInView)
			{
				Impl->bWasOpenInView = true;
				Impl->bNoticedOpenBoss = Dice.FRand() < (Eye.bBossKneeling ? FMath::Max(P.OpenBossNotice, 0.55f) : P.OpenBossNotice);
				Impl->KneelRecheck = 5.5f;
			}
			else if (Eye.bBossKneeling && !Impl->bNoticedOpenBoss)
			{
				Impl->KneelRecheck -= FMath::Max(P.DwellMin, 1.f);
				if (Impl->KneelRecheck <= 0.f)
				{
					Impl->bNoticedOpenBoss = Dice.FRand() < FMath::Max(P.OpenBossNotice, 0.55f);
					Impl->KneelRecheck = 5.5f;
				}
			}
			if (Impl->bNoticedOpenBoss)
			{
				NextFocus = EFocus::OpenBoss;
				NextPt = Eye.BossPos;
			}
		}
		else
		{
			Impl->bWasOpenInView = false;
		}

		if (NextFocus == EFocus::Cruise && Eye.bHasRepair && Eye.HealthShare < P.RepairHealth)
		{
			NextFocus = EFocus::Repair;
			const float RRad = FMath::DegreesToRadians(Eye.RepairYawDeg);
			NextPt = Eye.CarPos + FVector2f(std::cos(RRad), std::sin(RRad)) * (Eye.RepairMetres * 100.f);
		}
		else if (NextFocus == EFocus::Cruise && Eye.bHasExit)
		{
			if (Trip.Journey.Exits.Num() != Impl->LastExitCount)
			{
				Impl->LastExitCount = Trip.Journey.Exits.Num();
				Impl->bNoticedExit = Dice.FRand() < P.ExitNotice;
			}
			if (Impl->bNoticedExit)
			{
				NextFocus = EFocus::Exit;
				NextPt = Eye.ExitPos;
			}
		}
		else if (NextFocus == EFocus::Cruise && Eye.bHasChest)
		{
			NextFocus = EFocus::Chest;
			NextPt = Eye.ChestPos;
		}
		else if (NextFocus == EFocus::Cruise && Eye.bHasJob && Dice.FRand() < P.JobInterest)
		{
			NextFocus = EFocus::Job;
			NextPt = Eye.JobPos;
		}
		else if (NextFocus == EFocus::Cruise && Eye.bBossInView && Dice.FRand() < 0.65f)
		{
			NextFocus = EFocus::Boss;
			NextPt = Eye.BossPos;
		}
		else if (NextFocus == EFocus::Cruise && Eye.bHasStar && (Eye.StarCount >= 2 || Dice.FRand() < 0.65f))
		{
			NextFocus = EFocus::Stars;
			NextPt = Eye.StarPos;
		}

		if (NextFocus != Impl->Focus)
		{
			Impl->SwitchPause = P.SwitchPause;
			++Stats.FocusSwitches;
		}
		Impl->Focus = NextFocus;
		Impl->FocusPoint = NextPt;
		Impl->FocusLeft = Dice.FRandRange(P.DwellMin, P.DwellMax);
	}
	else
	{
		// Keep tracking the single chosen target in the delayed picture.
		if (Impl->Focus == EFocus::OpenBoss && Eye.bOpenBossInView) Impl->FocusPoint = Eye.BossPos;
		else if (Impl->Focus == EFocus::Boss && Eye.bBossInView) Impl->FocusPoint = Eye.BossPos;
		else if (Impl->Focus == EFocus::Chest && Eye.bHasChest) Impl->FocusPoint = Eye.ChestPos;
		else if (Impl->Focus == EFocus::Stars && Eye.bHasStar) Impl->FocusPoint = Eye.StarPos;
		else if (Impl->Focus == EFocus::Job && Eye.bHasJob) Impl->FocusPoint = Eye.JobPos;
		else if (Impl->Focus == EFocus::Exit && Eye.bHasExit) Impl->FocusPoint = Eye.ExitPos;
		else if (Impl->Focus == EFocus::Repair && Eye.bHasRepair)
		{
			const float RRad = FMath::DegreesToRadians(Eye.RepairYawDeg);
			Impl->FocusPoint = Eye.CarPos + FVector2f(std::cos(RRad), std::sin(RRad)) * (Eye.RepairMetres * 100.f);
		}
	}

	// ---- 7. Compute desired turn angle from the ONE active focus (using only delayed picture) ----
	float DesiredDeltaDeg = 0.f;
	if (Impl->Focus == EFocus::Dodge && UrgentDanger)
	{
		if (Impl->Kind != EPersonKind::Fan)
		{
			// First-evening and regular players don't solve multi-danger trajectories: they swerve away from the ONE danger they noticed.
			const float DangerDeg = AngleDeltaDeg(Eye.CarYaw, DirToDeg(UrgentDanger->At - Eye.CarPos));
			DesiredDeltaDeg = DangerDeg >= 0.f ? -50.f : 50.f;
		}
		else
		{
			// A genre fan glances left/straight/right up to 20 m (still delayed, camera-only, and keyboard-steered).
			float BestWorth = -1e9f;
			float BestDeg = 0.f;
			const float EffMargin = FMath::Max(40.f, 220.f - P.MarginErrorCm);
			for (const float CandDeg : { -48.f, 0.f, 48.f })
			{
				const float A = FMath::DegreesToRadians(Eye.CarYaw + CandDeg);
				const FVector2f F(std::cos(A), std::sin(A));
				float Worth = -0.02f * FMath::Abs(CandDeg);
				for (const FTripDanger& D : Eye.Dangers)
				{
					for (const float M : { 0.f, 8.f, 18.f })
						if (D.Reaches(Eye.CarPos + F * (M * 100.f), Eye.Clock + double(M / FMath::Max(Eye.Pace, 6.f)), 0.55f, EffMargin))
							Worth -= 8.f;
				}
				for (const FSeenFoe& Foe : Eye.Foes)
				{
					if (!Foe.bBig) continue;
					const FVector2f To = Foe.Pos - Eye.CarPos;
					const float L = To.Size();
					if (L > 100.f && L < 1600.f && FVector2f::DotProduct(To / L, F) > 0.85f) Worth -= 3.f;
				}
				if (Worth > BestWorth) { BestWorth = Worth; BestDeg = CandDeg; }
			}
			DesiredDeltaDeg = BestDeg;
		}
	}
	else if (Impl->Focus == EFocus::Boss)
	{
		// Circle the boss loosely at ~18 m while waiting for him to open.
		const FVector2f To = Impl->FocusPoint - Eye.CarPos;
		const float DistM = To.Size() * 0.01f;
		const float BaseDeg = AngleDeltaDeg(Eye.CarYaw, DirToDeg(To));
		// First-evening players often drive straight too close to a boss instead of kiting at arm's length.
		const float KiteDist = Impl->Kind == EPersonKind::Evening ? 10.f : Impl->Kind == EPersonKind::Regular ? 15.f : 20.f;
		DesiredDeltaDeg = DistM > KiteDist ? BaseDeg : AngleDeltaDeg(Eye.CarYaw, DirToDeg(To) + 58.f);
	}
	else if (Impl->Focus == EFocus::Cruise)
	{
		if ((Impl->WanderLeft -= Dt) <= 0.f)
		{
			Impl->WanderLeft = Dice.FRandRange(1.6f, 3.2f);
			Impl->WanderYaw = Dice.FRandRange(-28.f, 28.f);
		}
		if (Impl->Kind == EPersonKind::Evening)
		{
			// A first-evening player drives into whatever group is ahead to bowl them over, only swerving late from a giant boss right in front.
			DesiredDeltaDeg = Impl->WanderYaw;
			for (const FSeenFoe& Foe : Eye.Foes)
			{
				if (!Foe.bBoss) continue;
				const FVector2f To = Foe.Pos - Eye.CarPos;
				const float L = To.Size();
				if (L > 100.f && L < 1300.f)
				{
					const float Off = AngleDeltaDeg(Eye.CarYaw, DirToDeg(To));
					if (FMath::Abs(Off) < 28.f) { DesiredDeltaDeg = Off >= 0.f ? -45.f : 45.f; break; }
				}
			}
		}
		else if (Impl->Kind == EPersonKind::Regular)
		{
			// A regular player cruises forward and only swerves around big surfers or bosses directly ahead (not a 64-foe repulsion solver).
			DesiredDeltaDeg = Impl->WanderYaw;
			for (const FSeenFoe& Foe : Eye.Foes)
			{
				if (!Foe.bBig) continue;
				const FVector2f To = Foe.Pos - Eye.CarPos;
				const float L = To.Size();
				if (L > 100.f && L < 1500.f)
				{
					const float Off = AngleDeltaDeg(Eye.CarYaw, DirToDeg(To));
					if (FMath::Abs(Off) < 26.f) { DesiredDeltaDeg = Off >= 0.f ? -42.f : 42.f; break; }
				}
			}
		}
		else
		{
			float BestWorth = -1e9f;
			float BestDeg = Impl->WanderYaw;
			for (const float CandDeg : { -38.f, 0.f, 38.f })
			{
				const float A = FMath::DegreesToRadians(Eye.CarYaw + CandDeg);
				const FVector2f F(std::cos(A), std::sin(A));
				float Worth = -0.015f * FMath::Abs(CandDeg - Impl->WanderYaw);
				int32 Small = 0, Big = 0;
				for (const FSeenFoe& Foe : Eye.Foes)
				{
					const FVector2f To = Foe.Pos - Eye.CarPos;
					const float L = To.Size();
					if (L < 150.f || L > 2400.f) continue;
					if (FVector2f::DotProduct(To / L, F) > 0.88f)
					{
						if (Foe.bBig) ++Big;
						else ++Small;
					}
				}
				Worth += 0.35f * float(FMath::Min(Small, 5)) - 0.55f * float(FMath::Max(Small - 6, 0)) - 2.6f * float(Big);
				if (Worth > BestWorth) { BestWorth = Worth; BestDeg = CandDeg; }
			}
			DesiredDeltaDeg = BestDeg;
		}
	}
	else
	{
		// Pure single-focus steering toward OpenBoss, Chest, Stars, Repair, Exit, or Job.
		const FVector2f To = Impl->FocusPoint - Eye.CarPos;
		DesiredDeltaDeg = To.SizeSquared() > 2500.f ? AngleDeltaDeg(Eye.CarYaw, DirToDeg(To)) : 0.f;
	}

	// ---- 8. Keyboard digital steering (-1 / 0 / +1) + human mistakes ----
	Impl->KeyHoldLeft = FMath::Max(0.f, Impl->KeyHoldLeft - Dt);

	if (Impl->OopsTimer > 0.f)
	{
		Impl->OopsTimer -= Dt;
		Impl->KeySteer = Impl->OopsSteer;
	}
	else if (Impl->SwitchPause <= 0.f && Impl->KeyHoldLeft <= 0.f)
	{
		const int32 PrevSteer = Impl->KeySteer;
		// Occasional accidental over-hold on the previous key!
		if (PrevSteer != 0 && Dice.FRand() < P.OverHoldRate * Dt * 8.f)
		{
			Impl->OopsSteer = PrevSteer;
			Impl->OopsTimer = Dice.FRandRange(0.15f, 0.28f);
			++Stats.Mistakes;
		}
		else if (FMath::Abs(DesiredDeltaDeg) >= P.FullTurnDeg)
		{
			Impl->KeySteer = DesiredDeltaDeg > 0.f ? 1 : -1;
			Impl->KeyHoldLeft = P.MinHold;
			Impl->bTapOn = true;
		}
		else if (FMath::Abs(DesiredDeltaDeg) >= P.DeadzoneDeg)
		{
			// Keyboard tapping: alternate short A/D presses and releases to approximate a gentler curve.
			Impl->TapPhase -= Dt;
			if (Impl->TapPhase <= 0.f)
			{
				Impl->bTapOn = !Impl->bTapOn;
				Impl->TapPhase = Impl->bTapOn ? P.TapOn : P.TapOff;
			}
			Impl->KeySteer = Impl->bTapOn ? (DesiredDeltaDeg > 0.f ? 1 : -1) : 0;
			Impl->KeyHoldLeft = P.MinHold * 0.6f;
		}
		else
		{
			Impl->KeySteer = 0;
			Impl->bTapOn = false;
			Impl->KeyHoldLeft = P.MinHold * 0.5f;
		}
		if (Impl->KeySteer != PrevSteer) ++Stats.KeySteerChanges;
	}

	// Digital keyboard throttle (-1 / 0 / +1): first-evening players sometimes let off W on hard turns.
	Impl->KeyThrottle = 1;
	if (Impl->KeySteer != 0 && FMath::Abs(DesiredDeltaDeg) > 48.f && Eye.Pace > 11.f && Dice.FRand() < P.LiftGasChance * Dt * 4.f)
		Impl->KeyThrottle = 0;

	// A red light: whoever has noticed it brakes until it is green.
	for (const FTripDanger& D : Eye.Dangers) if (D.bStill && !D.bDone && Clock - D.Born > Impl->ReactDelay && D.Lands - Clock < 1.3) Impl->KeyThrottle = Eye.Pace > 1.5f ? -1 : 0;

	In.Throttle = float(Impl->KeyThrottle);
	In.Steer = float(Impl->KeySteer);

	// Drift on keyboard (Space) for genre fans on tight turns or drift jobs.
	if (P.bUsesDrift && Eye.Pace > 9.f && (Eye.bJobDrift || (Impl->KeySteer != 0 && FMath::Abs(DesiredDeltaDeg) > 60.f)))
		In.bDrift = true;

	// Boost on keyboard (Shift).
	if (P.bSmartBoost)
	{
		const bool bBreakThrough = (Eye.bChainAhead || Eye.bFrontAhead || Eye.CloseCrowd > 16 || Impl->Focus == EFocus::OpenBoss) && Eye.Boost > 0.14f;
		In.bBoost = bBreakThrough || Eye.Boost > P.BoostThreshold || (Eye.bBoosting && Eye.Boost > 0.12f);
	}
	else
	{
		// First-evening & regular players mostly mash boost when the bar looks full.
		In.bBoost = Eye.Boost > P.BoostThreshold || (Eye.bBoosting && Eye.Boost > 0.18f);
	}
}
