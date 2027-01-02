// Deals at the roadside: optional risk/reward markers that appear beside the road about every two minutes.
// Drive into the glowing marker to take the deal, or drive past to leave it. Six kinds in data/trip_deals.csv.
#include "TripDeals.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Camera/PlayerCameraManager.h"
#include "Crowd.h"
#include "Dom/JsonObject.h"
#include "EndlessLand.h"
#include "Engine/World.h"
#include "FxField.h"
#include "GameModes.h"
#include "GameFramework/PlayerController.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripCards.h"
#include "TripExtras.h"
#include "TripSettings.h"
#include "TripSound.h"
#include "TripSigns.h"
#include "TripTables.h"
#include "TunePanel.h"
#include "WeaponShow.h"

namespace
{
	TArray<FTripDealInfo> DealRows;
	int32 TestDealChoice = 0;

	FLinearColor ParseHexColor(const FString& HexText)
	{
		uint32 Raw = 0u;
		for (const TCHAR Ch : HexText)
		{
			const uint32 Digit = (Ch >= TEXT('0') && Ch <= TEXT('9')) ? uint32(Ch - TEXT('0'))
				: (Ch >= TEXT('A') && Ch <= TEXT('F')) ? uint32(10 + Ch - TEXT('A'))
				: (Ch >= TEXT('a') && Ch <= TEXT('f')) ? uint32(10 + Ch - TEXT('a')) : 16u;
			if (Digit < 16u) Raw = (Raw << 4) | Digit;
		}
		return Sign::Hex(Raw ? Raw : 0xA832D6u);
	}

	ETripDeal ParseDealKind(FName Key)
	{
		static const FName Names[] = { "CursedCard", "BloodChest", "EliteBet", "EarlyBoss", "ScrapSwap", "RushHour" };
		for (int32 i = 0; i < UE_ARRAY_COUNT(Names); ++i) if (Key == Names[i]) return ETripDeal(i);
		return ETripDeal::CursedCard;
	}

	FVector DealGroundSpot(const ARoadTrip& Trip, const FVector2f& Flat)
	{
		return FVector(Flat.X, Flat.Y, Trip.FloorAt(Flat));
	}

	/** Pinhole screen projection using the live player camera (works in Unreal and in the harness). */
	bool ProjectWorldPoint(const ARoadTrip& Trip, const FVector& WorldAt, float ScreenW, float ScreenH, FVector2f& OutScreen)
	{
		const UWorld* World = Trip.GetWorld();
		const APlayerController* PC = World ? World->GetFirstPlayerController() : nullptr;
		const APlayerCameraManager* Eye = PC ? PC->PlayerCameraManager : nullptr;
		const ABuggyPawn* Pawn = Trip.Car();
		if (!Eye || !Pawn) return false;
		const FVector Local = Eye->GetCameraRotation().UnrotateVector(WorldAt - Eye->GetCameraLocation());
		if (Local.X <= 80.) return false;
		const float HalfFovRad = FMath::DegreesToRadians(FMath::Clamp(Pawn->CameraFov(), 40.f, 130.f) * .5f);
		const float TanX = FMath::Max(FMath::Tan(HalfFovRad), .1f);
		const float TanY = TanX * (ScreenH / FMath::Max(ScreenW, 1.f));
		const float Nx = float(Local.Y / (Local.X * TanX));
		const float Ny = float(Local.Z / (Local.X * TanY));
		OutScreen = FVector2f((.5f + .5f * Nx) * ScreenW, (.5f - .5f * Ny) * ScreenH);
		return true;
	}
}

const TArray<FTripDealInfo>& TripDeals::All()
{
	if (DealRows.Num()) return DealRows;
	TripTables::Read(TEXT("trip_deals.csv"), [](const FDataRow& Row)
	{
		FTripDealInfo& Info = DealRows.AddDefaulted_GetRef();
		Info.Name = FName(*Row.Cells[0]);
		Info.Kind = ParseDealKind(Info.Name);
		Info.Title = Row.Text("DisplayName");
		Info.Get = Row.Text("Get");
		Info.Cost = Row.Text("Cost");
		Info.Icon = Row.Text("Icon");
		Info.Color = ParseHexColor(Row.Text("Color"));
		Info.ParamA = Row.Num("ParamA");
		Info.ParamB = Row.Num("ParamB");
		Info.ParamC = Row.Num("ParamC");
		Info.Duration = Row.Num("Duration");
	});
	return DealRows;
}

const FTripDealInfo* TripDeals::Find(FName Name)
{
	if (Name.IsNone()) return nullptr;
	return All().FindByPredicate([Name](const FTripDealInfo& D) { return D.Name == Name; });
}

void TripDeals::Reload()
{
	DealRows.Reset();
}

struct FTripDeals : FTripExtra
{
	virtual FName Name() const override { return "Deals"; }

	// ---- active trip state
	bool bOffered = false;
	int32 OfferedIndex = INDEX_NONE;
	int32 LastIndex = INDEX_NONE;
	int32 OfferZone = -1;
	FVector OfferSpot = FVector::ZeroVector;
	float OfferSince = 0.f;
	float NextOfferIn = -1.f;

	int32 Curses = 0;
	int32 Swaps = 0;
	int32 TakenCount = 0;
	int32 SkippedCount = 0;

	// Elite bounty bet
	float BetLeft = 0.f;
	float BetFull = 1.f;
	float BetStake = 0.f;
	int32 BetEliteId = 0;
	int32 BetZone = -1;

	// Early boss double prize
	bool bEarlyBossPending = false;

	// Rush hour timed crowd/XP surge
	float RushLeft = 0.f;
	float RushFull = 1.f;

	FRandomStream DealDice;

	const FTripDealInfo* OfferedInfo() const
	{
		const TArray<FTripDealInfo>& List = TripDeals::All();
		return bOffered && List.IsValidIndex(OfferedIndex) ? &List[OfferedIndex] : nullptr;
	}

	void ResetTrip()
	{
		bOffered = false;
		OfferedIndex = INDEX_NONE;
		LastIndex = INDEX_NONE;
		OfferZone = -1;
		OfferSpot = FVector::ZeroVector;
		OfferSince = 0.f;
		NextOfferIn = -1.f;
		Curses = 0;
		Swaps = 0;
		TakenCount = 0;
		SkippedCount = 0;
		BetLeft = 0.f;
		BetFull = 1.f;
		BetStake = 0.f;
		BetEliteId = 0;
		BetZone = -1;
		bEarlyBossPending = false;
		RushLeft = 0.f;
		RushFull = 1.f;
	}

	virtual void Start(ARoadTrip& Trip) override
	{
		ResetTrip();
		DealDice.Initialize(Trip.Seed() * 53 + 19);
		NextOfferIn = TripDeals::First;
	}

	virtual void Leave() override
	{
		ResetTrip();
	}

	bool CanOfferKind(const ARoadTrip& Trip, const FTripDealInfo& Info) const
	{
		if (Info.Kind == ETripDeal::EarlyBoss)
		{
			if (Trip.BossId != 0 || bEarlyBossPending) return false;
			if (!Trip.bWonTrip && (Trip.BossCount >= TripSettings::BossGoal || Trip.BossTime(Trip.BossCount) - Trip.News.RoundSeconds < 28.f)) return false;
		}
		else if (Info.Kind == ETripDeal::EliteBet)
		{
			if (BetLeft > 0.f || Trip.BossId != 0) return false;
		}
		else if (Info.Kind == ETripDeal::RushHour)
		{
			if (RushLeft > 0.f || Trip.BossId != 0) return false;
		}
		return true;
	}

	bool SpawnOffer(ARoadTrip& Trip, FName Which, bool bRightAhead)
	{
		const TArray<FTripDealInfo>& List = TripDeals::All();
		if (List.IsEmpty() || !Trip.Buggy) return false;
		if (NextOfferIn < 0.f) DealDice.Initialize(Trip.Seed() * 53 + 19);

		TArray<int32> Pool;
		const FName Filter = !Which.IsNone() ? Which : TripDeals::OnlyKind;
		for (int32 i = 0; i < List.Num(); ++i)
		{
			if (!Filter.IsNone())
			{
				if (List[i].Name == Filter && (Which == Filter || CanOfferKind(Trip, List[i]))) Pool.Add(i);
			}
			else if (i != LastIndex && CanOfferKind(Trip, List[i]))
			{
				Pool.Add(i);
			}
		}
		if (Pool.IsEmpty())
		{
			for (int32 i = 0; i < List.Num(); ++i)
				if (Filter.IsNone() ? CanOfferKind(Trip, List[i]) : List[i].Name == Filter) Pool.Add(i);
		}
		if (Pool.IsEmpty()) return false;

		OfferedIndex = LastIndex = Pool[DealDice.RandRange(0, Pool.Num() - 1)];
		bOffered = true;
		OfferSince = 0.f;
		OfferZone = Trip.ZoneIndex;
		const float SideSign = DealDice.FRand() < .5f ? -1.f : 1.f;
		const float AheadDist = bRightAhead ? 26.f : TripDeals::Ahead;
		const float SideDist = bRightAhead ? 0.f : SideSign * TripDeals::Side * DealDice.FRandRange(.82f, 1.18f);
		OfferSpot = DealGroundSpot(Trip, Trip.Ahead(AheadDist, SideDist));
		Trip.Noise2D("TripDealOffer");
		return true;
	}

	void ApplyCursedCard(ARoadTrip& Trip, const FTripDealInfo& Info)
	{
		FLoadout& Load = Trip.Weapons->Load;
		const float Rew = FMath::Max(TripDeals::RewardScale, .25f);
		// Upgrade the best carried non-max weapon, or give a gold upgrade if maxed.
		int32 BestIdx = INDEX_NONE;
		int32 BestScore = -1;
		for (int32 i = 0; i < Load.Weapons.Num(); ++i)
		{
			const FCarried& C = Load.Weapons[i];
			const int32 MaxL = FLoadout::MostWeaponLevel(C.Name);
			if (C.Level < MaxL)
			{
				const int32 Score = C.Level * 10 + (C.bEvolved ? 20 : 0);
				if (Score > BestScore) { BestScore = Score; BestIdx = i; }
			}
		}
		if (Load.Weapons.IsValidIndex(BestIdx))
		{
			FCarried& C = Load.Weapons[BestIdx];
			const int32 MaxL = FLoadout::MostWeaponLevel(C.Name);
			const int32 Bump = (C.Level <= 2 && Rew >= 1.f) ? 2 : 1;
			Load.Give(C.Name, FMath::Min(C.Level + Bump, MaxL));
			Trip.Weapons->Welcome(C.Name);
		}
		else if (Load.Weapons.Num())
		{
			Trip.Meta.GiveGold(Trip, Load.Weapons[0].Name);
		}
		// Plus a rare souvenir on top.
		const int32 BonusCards = Rew >= 1.5f ? 2 : 1;
		for (int32 k = 0; k < BonusCards; ++k)
		{
			if (const FTripPart* P = Trip.Meta.RandomSouvenir(Load.Power.Luck + .5f, true))
				Trip.Meta.Give(Trip, P->Name, 1);
		}
		++Curses;
		Trip.Meta.Count("DealCurses", 1.f);
		Trip.Meta.Refresh(Trip);
		Trip.Weapons->Refresh();
		Trip.Effects->Confetti(Trip.Buggy->GetActorLocation() + FVector(0., 0., 180.), 42);
		Trip.Effects->Ring(Trip.Buggy->GetActorLocation(), 1400.f, Info.Color, .6f);
		Trip.Noise2D("TripDealCurse");
		Trip.Say(Info.Title + TEXT("   /   ") + Info.Cost, true);
	}

	void ApplyBloodChest(ARoadTrip& Trip, const FTripDealInfo& Info)
	{
		const bool bDiscount = FTripBook::Get().IsOpen("Feature", "DealDiscount");
		const float Share = FMath::Clamp((Info.ParamA - (bDiscount ? Info.ParamB : 0.f)) * TripDeals::RiskScale, .05f, .85f);
		const float Cut = Trip.MaxHealth * Share;
		Trip.Health = FMath::Max(Trip.Health - Cut, 1.f);
		Trip.Hurts.Add({ Trip.Surfers->Clock(), Share, Trip.Buggy->GetActorLocation(), false });
		Trip.News.CarBy.FindOrAdd(TEXT("Deal")) += Cut;

		const FVector DropAt = DealGroundSpot(Trip, Trip.Ahead(10.f, 0.f));
		Trip.Chests->DropGold(DropAt);
		if (TripDeals::RewardScale >= 1.5f) Trip.Chests->Drop(DealGroundSpot(Trip, Trip.Ahead(14.f, 3.f)), false, 0.f, true);
		Trip.Meta.Money.Burst(Trip, DropAt, FMath::RoundToInt(6.f * TripDeals::RewardScale), 5.f);
		Trip.Meta.Count("DealBlood", 1.f);
		Trip.Effects->Confetti(DropAt + FVector(0., 0., 180.), 36);
		Trip.Effects->Ring(Trip.Buggy->GetActorLocation(), 1400.f, Info.Color, .6f);
		Trip.Noise2D("TripDealBlood");
		Trip.Say(Info.Title + TEXT("   /   Golden chest ahead"), true);
	}

	void SpawnBetElite(ARoadTrip& Trip, float ToughScale)
	{
		FSurfer& Elite = Trip.Foes.SendElite(Trip);
		Elite.MaxHealth *= FMath::Max(ToughScale, .5f);
		Elite.Health = Elite.MaxHealth;
		BetEliteId = Elite.Id;
		BetZone = Trip.ZoneIndex;
	}

	void ApplyEliteBet(ARoadTrip& Trip, const FTripDealInfo& Info)
	{
		const bool bDiscount = FTripBook::Get().IsOpen("Feature", "DealDiscount");
		const bool bGrace = FTripBook::Get().IsOpen("Feature", "DealGrace");
		const float Stake = FMath::Max(1.f, (Info.ParamA - (bDiscount ? 5.f : 0.f)) * TripDeals::RiskScale);
		float& PurseNow = Trip.Meta.Counted.FindOrAdd("Money");
		const float PaidStake = FMath::Min(PurseNow, Stake);
		PurseNow = FMath::Max(PurseNow - PaidStake, 0.f);

		BetStake = Stake;
		BetFull = BetLeft = FMath::Max(Info.Duration + (bGrace ? 6.f : 0.f), 10.f);
		SpawnBetElite(Trip, Info.ParamC * FMath::Max(TripDeals::RiskScale, .5f));
		Trip.Effects->Ring(Trip.Buggy->GetActorLocation(), 1400.f, Info.Color, .6f);
		Trip.Noise2D("TripDealBet");
		Trip.Say(Info.Title + TEXT("   /   Beat the marked elite in time"), true);
	}

	void ApplyEarlyBoss(ARoadTrip& Trip, const FTripDealInfo& Info)
	{
		FSurfer& Boss = Trip.Foes.SendBoss(Trip);
		const float Extra = FMath::Max(1.f + Info.ParamA * TripDeals::RiskScale, .5f);
		Boss.MaxHealth *= Extra;
		Boss.Health = Boss.MaxHealth;
		if (!Trip.BossId) { Trip.BossId = Boss.Id; Trip.LastBoss = Trip.News.RoundSeconds; }
		bEarlyBossPending = true;
		Trip.Effects->Ring(Trip.Buggy->GetActorLocation(), 1500.f, Info.Color, .6f);
		TripSound::Comes(Trip, Boss.Info->Name);
		Trip.Say(Info.Title + TEXT("   /   Beat him for double his prize"), true);
	}

	void ApplyScrapSwap(ARoadTrip& Trip, const FTripDealInfo& Info)
	{
		++Swaps;
		Trip.Meta.Count("DealSwaps", 1.f);
		Trip.Meta.Refresh(Trip);
		const int32 NeedNow = FMath::Max(Trip.Need() - Trip.Xp, 1);
		Trip.TakeStars(float(NeedNow) * FMath::Max(TripDeals::RewardScale, .5f), 0);
		Trip.Effects->Confetti(Trip.Buggy->GetActorLocation() + FVector(0., 0., 180.), 36);
		Trip.Effects->Ring(Trip.Buggy->GetActorLocation(), 1400.f, Info.Color, .6f);
		Trip.Noise2D("TripDealSwap");
		Trip.Say(Info.Title + TEXT("   /   ") + Info.Get, true);
	}

	void ApplyRushHour(ARoadTrip& Trip, const FTripDealInfo& Info)
	{
		RushFull = RushLeft = FMath::Max(Info.Duration, 10.f);
		Trip.Meta.Refresh(Trip);
		// Immediate wave pressure from both sides so the rush is felt right away.
		if (Trip.Surfers->Alive() + 20 <= TripSettings::Limit)
		{
			Trip.Foes.SendGroup(Trip, "Surfer", Trip.Ahead(34.f, -16.f), 10, true);
			Trip.Foes.SendGroup(Trip, "Surfer", Trip.Ahead(34.f, 16.f), 10, true);
		}
		Trip.Effects->Ring(Trip.Buggy->GetActorLocation(), 1500.f, Info.Color, .6f);
		Trip.Noise2D("TripDealRush");
		Trip.Say(Info.Title + TEXT("   /   Survive for a bonus chest"), true);
	}

	bool AcceptOffer(ARoadTrip& Trip)
	{
		const FTripDealInfo* Info = OfferedInfo();
		if (!Info) return false;
		const FTripDealInfo Chosen = *Info;
		bOffered = false;
		OfferedIndex = INDEX_NONE;
		OfferSince = 0.f;
		NextOfferIn = TripDeals::Gap;
		++TakenCount;
		Trip.Meta.Count("Deals", 1.f);
		switch (Chosen.Kind)
		{
		case ETripDeal::CursedCard: ApplyCursedCard(Trip, Chosen); break;
		case ETripDeal::BloodChest: ApplyBloodChest(Trip, Chosen); break;
		case ETripDeal::EliteBet:   ApplyEliteBet(Trip, Chosen); break;
		case ETripDeal::EarlyBoss:  ApplyEarlyBoss(Trip, Chosen); break;
		case ETripDeal::ScrapSwap:  ApplyScrapSwap(Trip, Chosen); break;
		case ETripDeal::RushHour:   ApplyRushHour(Trip, Chosen); break;
		case ETripDeal::Num: break;
		}
		return true;
	}

	void FinishBet(ARoadTrip& Trip, bool bWon)
	{
		const FTripDealInfo* Info = TripDeals::Find("EliteBet");
		const float Payout = (Info ? Info->ParamB : 45.f) * TripDeals::RewardScale;
		BetLeft = 0.f;
		BetEliteId = 0;
		const FVector CarAt = Trip.Buggy->GetActorLocation();
		if (bWon)
		{
			Trip.Meta.Count("DealBetsWon", 1.f);
			Trip.Meta.Money.Burst(Trip, CarAt + Trip.Buggy->GetActorForwardVector() * 1400., FMath::Max(FMath::RoundToInt(Payout * .5f), 12), 7.f);
			Trip.Meta.Count("Money", Payout * .5f);
			Trip.Chests->Drop(DealGroundSpot(Trip, Trip.Ahead(14.f, 0.f)), false, 0.f, true);
			Trip.TakeStars(float(FMath::Max(Trip.Need() - Trip.Xp, 1)) * .65f * TripDeals::RewardScale, 0);
			Trip.HealCar(Trip.MaxHealth * .25f * TripDeals::RewardScale);
			Trip.Effects->Confetti(CarAt + FVector(0., 0., 200.), 48);
			Trip.Effects->Ring(CarAt, 1600.f, FLinearColor(1.f, .78f, .1f), .6f);
			Trip.Noise2D("TripDealWon");
			Trip.Say(TEXT("Bet won!   /   Triple gas and a chest"), true);
		}
		else
		{
			if (Trip.Surfers->Alive() + 12 <= TripSettings::Limit)
				Trip.Foes.SendGroup(Trip, "Surfer", Trip.Ahead(26.f, 0.f), 12, true);
			Trip.HurtCar(Trip.MaxHealth * .10f * TripDeals::RiskScale, TEXT("Deal"), nullptr);
			Trip.Noise2D("TripDealLost");
			Trip.Say(TEXT("Bet lost   /   The crowd collects"), true);
		}
	}

	virtual void BossDown(ARoadTrip& Trip, FName Who) override
	{
		if (!bEarlyBossPending) return;
		bEarlyBossPending = false;
		const FTripDealInfo* Info = TripDeals::Find("EarlyBoss");
		const float Rew = FMath::Max(TripDeals::RewardScale, .25f);
		const int32 Coins = FMath::RoundToInt((Info ? Info->ParamB : 16.f) * Rew) + (FTripBook::Get().IsOpen("Feature", "DealBossLoot") ? 10 : 0);
		const float HealShare = (Info ? Info->ParamC : .20f) * Rew;
		const FVector CarAt = Trip.Buggy->GetActorLocation();

		Trip.Meta.RulesOwed += 1;
		Trip.Meta.Rolls += 1;
		Trip.Chests->DropGold(DealGroundSpot(Trip, Trip.Ahead(16.f, 0.f)));
		Trip.Meta.Money.Burst(Trip, CarAt + Trip.Buggy->GetActorForwardVector() * 1600., Coins, 9.f);
		Trip.HealCar(Trip.MaxHealth * HealShare);
		Trip.Meta.Count("DealBossesWon", 1.f);
		Trip.Effects->Confetti(CarAt + FVector(0., 0., 220.), 64);
		Trip.Noise2D("TripDealWon");
		Trip.Say(TEXT("Double boss prize!   /   Extra rule and golden chest"), true);
	}

	virtual void Stats(const ARoadTrip& Trip, TFunctionRef<void(FName, float)> Put) const override
	{
		const FTripBook& Book = FTripBook::Get();
		if (Curses > 0)
		{
			const FTripDealInfo* Info = TripDeals::Find("CursedCard");
			const float Soft = Book.IsOpen("Feature", "DealInsurance") ? .75f : 1.f;
			const float Mul = TripDeals::RiskScale * Soft * float(Curses);
			Put("FoeHits", (Info ? Info->ParamA : .22f) * Mul);
			Put("FoeHealth", (Info ? Info->ParamB : .10f) * Mul);
			Put("Repairs", -(Info ? Info->ParamC : .12f) * Mul);
		}
		if (Swaps > 0)
		{
			const FTripDealInfo* Info = TripDeals::Find("ScrapSwap");
			const float CutPer = FMath::Max((Info ? Info->ParamA : .18f) - (Book.IsOpen("Feature", "DealShopper") ? .03f : 0.f), .05f);
			Put("MaxHealth", -FMath::Min(CutPer * TripDeals::RiskScale * float(Swaps), .60f));
			Put("Damage", (Info ? Info->ParamB : .18f) * TripDeals::RewardScale * float(Swaps));
			Put("FireRate", (Info ? Info->ParamC : .12f) * TripDeals::RewardScale * float(Swaps));
		}
		if (RushLeft > 0.f)
		{
			const FTripDealInfo* Info = TripDeals::Find("RushHour");
			const float ExtraPay = Book.IsOpen("Feature", "DealPayout") ? .25f : 0.f;
			Put("XpGain", ((Info ? Info->ParamA : 1.f) + ExtraPay) * TripDeals::RewardScale);
			Put("Money", ((Info ? Info->ParamA : 1.f) + ExtraPay) * TripDeals::RewardScale);
			Put("Crowd", (Info ? Info->ParamB : .65f) * TripDeals::RiskScale);
			Put("FoeHits", (Info ? Info->ParamC : .25f) * TripDeals::RiskScale);
		}
	}

	void DrawMarker(ARoadTrip& Trip) const
	{
		const FTripDealInfo* Info = OfferedInfo();
		if (!Info || !Trip.Effects || !Trip.Surfers) return;
		const FWeaponShow::FScope ClearShow(NAME_None, 1.f);
		const float Clock = float(Trip.Surfers->Clock());
		const float Beat = .5f + .5f * FMath::Sin(Clock * 5.5f);
		const FVector At = OfferSpot + FVector(0., 0., 30.);
		const float Radius = TripDeals::Wide * 100.f;
		Trip.Effects->Disc(At, Radius, Info->Color, .30f + .12f * Beat);
		Trip.Effects->Disc(At, Radius * (.35f + .5f * FMath::Frac(Clock * .8f)), FLinearColor(1.f, .86f, .3f), .22f);
		Trip.Effects->Beam(At, At + FVector(0., 0., 3400.), 160.f + 35.f * Beat, Info->Color, .65f);
	}

	virtual void Step(ARoadTrip& Trip, float Dt) override
	{
		if (!Trip.Buggy || !Trip.Surfers) return;
		const FVector CarAt = Trip.Buggy->GetActorLocation();

		// 1. Active timed Elite bet
		if (BetLeft > 0.f)
		{
			if (BetEliteId == 0)
			{
				// Resumed from a saved trip while a bet was running.
				const FTripDealInfo* Info = TripDeals::Find("EliteBet");
				SpawnBetElite(Trip, (Info ? Info->ParamC : 1.45f) * FMath::Max(TripDeals::RiskScale, .5f));
			}
			else if (BetZone >= 0 && Trip.ZoneIndex != BetZone)
			{
				// Left the land cleanly: refund stake and cancel bet.
				Trip.Meta.Count("Money", BetStake);
				BetLeft = 0.f; BetEliteId = 0;
			}
			else if (const FSurfer* Elite = Trip.Surfers->Find(BetEliteId))
			{
				const FWeaponShow::FScope ClearShow(NAME_None, 1.f);
				const FVector Top = Elite->Pos + FVector(0., 0., 280. * Elite->Size);
				Trip.Effects->LightBeam(Top, Top + FVector(0., 0., 1400.), 65.f, FLinearColor(1.f, .82f, .1f), 1.f, .55f);
				BetLeft -= Dt;
				if (BetLeft <= 0.f) FinishBet(Trip, false);
			}
			else
			{
				FinishBet(Trip, true);
			}
		}

		// 2. Active timed Rush hour
		if (RushLeft > 0.f)
		{
			RushLeft -= Dt;
			if (RushLeft <= 0.f)
			{
				RushLeft = 0.f;
				Trip.Meta.Refresh(Trip);
				Trip.Meta.Count("DealRushesWon", 1.f);
				Trip.Chests->Drop(DealGroundSpot(Trip, Trip.Ahead(14.f, 0.f)), false, 0.f, true);
				Trip.HealCar(Trip.MaxHealth * .20f * TripDeals::RewardScale);
				Trip.Meta.Money.Burst(Trip, CarAt + Trip.Buggy->GetActorForwardVector() * 1400., FMath::RoundToInt(12.f * TripDeals::RewardScale), 7.f);
				Trip.Effects->Confetti(CarAt + FVector(0., 0., 200.), 42);
				Trip.Noise2D("TripDealWon");
				Trip.Say(TEXT("Survived double trouble!   /   Bonus chest and repairs"), true);
			}
		}

		// 3. Roadside offer lifecycle
		if (bOffered)
		{
			OfferSince += Dt;
			if (Trip.Journey.IsOpen() || (OfferZone >= 0 && Trip.ZoneIndex != OfferZone))
			{
				bOffered = false; OfferedIndex = INDEX_NONE; NextOfferIn = TripDeals::Gap * .4f;
				return;
			}
			if (FVector::Dist2D(CarAt, OfferSpot) < TripDeals::Wide * 100.f)
			{
				AcceptOffer(Trip);
				return;
			}
			if (OfferSince > 36.f || FVector::Dist2D(CarAt, OfferSpot) > (TripDeals::Ahead + 65.f) * 100.f)
			{
				bOffered = false; OfferedIndex = INDEX_NONE; ++SkippedCount;
				NextOfferIn = TripDeals::Gap * .55f;
				return;
			}
			DrawMarker(Trip);
			return;
		}

		// 4. Waiting to spawn next roadside offer
		if (!TripDeals::bOn || Trip.BossId != 0 || Trip.Journey.IsOpen() || Trip.RushLeft > 0.f || Trip.Moment.HoldLeft > 0.f) return;
		if (NextOfferIn < 0.f) NextOfferIn = TripDeals::First;
		if ((NextOfferIn -= Dt) > 0.f) return;
		NextOfferIn = 0.f;
		if (!Trip.bWonTrip && Trip.BossTime(Trip.BossCount) - Trip.News.RoundSeconds < 24.f) return;
		if (!SpawnOffer(Trip, NAME_None, false)) NextOfferIn = 15.f;
	}

	virtual void Keep(FJsonObject& Out) const override
	{
		const bool bAny = Curses > 0 || Swaps > 0 || TakenCount > 0 || SkippedCount > 0 || bEarlyBossPending || BetLeft > 0.f || RushLeft > 0.f || bOffered || LastIndex != INDEX_NONE;
		if (!bAny) return;
		Out.SetNumberField(TEXT("dealsNext"), NextOfferIn);
		Out.SetNumberField(TEXT("dealsLast"), LastIndex);
		Out.SetNumberField(TEXT("dealsCurses"), Curses);
		Out.SetNumberField(TEXT("dealsSwaps"), Swaps);
		Out.SetNumberField(TEXT("dealsTaken"), TakenCount);
		Out.SetNumberField(TEXT("dealsSkipped"), SkippedCount);
		Out.SetBoolField(TEXT("dealsEarlyBoss"), bEarlyBossPending);
		Out.SetNumberField(TEXT("dealsBetLeft"), BetLeft);
		Out.SetNumberField(TEXT("dealsBetFull"), BetFull);
		Out.SetNumberField(TEXT("dealsBetStake"), BetStake);
		Out.SetNumberField(TEXT("dealsRushLeft"), RushLeft);
		Out.SetNumberField(TEXT("dealsRushFull"), RushFull);
		Out.SetBoolField(TEXT("dealsOffered"), bOffered);
		if (bOffered)
		{
			if (const FTripDealInfo* Info = OfferedInfo()) Out.SetStringField(TEXT("dealsOfferKind"), Info->Name.ToString());
			Out.SetNumberField(TEXT("dealsOfferX"), OfferSpot.X);
			Out.SetNumberField(TEXT("dealsOfferY"), OfferSpot.Y);
			Out.SetNumberField(TEXT("dealsOfferZ"), OfferSpot.Z);
			Out.SetNumberField(TEXT("dealsOfferSince"), OfferSince);
		}
	}

	virtual void Resume(ARoadTrip& Trip, const FJsonObject& From) override
	{
		ResetTrip();
		DealDice.Initialize(Trip.Seed() * 53 + 19);
		NextOfferIn = TripDeals::First;
		if (From.Values.IsEmpty()) return;
		const auto GetNum = [&From](const TCHAR* Key, float Else = 0.f) { double V = Else; return From.TryGetNumberField(Key, V) ? float(V) : Else; };
		const auto GetInt = [&From](const TCHAR* Key, int32 Else = 0) { int32 V = Else; return From.TryGetNumberField(Key, V) ? V : Else; };
		NextOfferIn = GetNum(TEXT("dealsNext"), TripDeals::First);
		LastIndex = GetInt(TEXT("dealsLast"), INDEX_NONE);
		Curses = GetInt(TEXT("dealsCurses"));
		Swaps = GetInt(TEXT("dealsSwaps"));
		TakenCount = GetInt(TEXT("dealsTaken"));
		SkippedCount = GetInt(TEXT("dealsSkipped"));
		From.TryGetBoolField(TEXT("dealsEarlyBoss"), bEarlyBossPending);
		BetLeft = GetNum(TEXT("dealsBetLeft"));
		BetFull = FMath::Max(GetNum(TEXT("dealsBetFull"), 1.f), 1.f);
		BetStake = GetNum(TEXT("dealsBetStake"));
		RushLeft = GetNum(TEXT("dealsRushLeft"));
		RushFull = FMath::Max(GetNum(TEXT("dealsRushFull"), 1.f), 1.f);
		From.TryGetBoolField(TEXT("dealsOffered"), bOffered);
		if (bOffered)
		{
			FString KindText;
			From.TryGetStringField(TEXT("dealsOfferKind"), KindText);
			const TArray<FTripDealInfo>& List = TripDeals::All();
			OfferedIndex = List.IndexOfByPredicate([&KindText](const FTripDealInfo& D) { return D.Name == FName(*KindText); });
			if (OfferedIndex == INDEX_NONE) bOffered = false;
			else
			{
				OfferSpot = FVector(GetNum(TEXT("dealsOfferX")), GetNum(TEXT("dealsOfferY")), GetNum(TEXT("dealsOfferZ")));
				OfferSince = GetNum(TEXT("dealsOfferSince"));
				OfferZone = Trip.ZoneIndex;
			}
		}
	}

	virtual void Paint(const Sign::FPainter& P, const ARoadTrip& Trip, float W, float H) override
	{
		using namespace TripSigns;
		// 1. Offered roadside deal sign (readable in 2 seconds while driving)
		if (const FTripDealInfo* Info = OfferedInfo(); Info && Trip.Car())
		{
			const FVector CarLoc = Trip.Car()->GetActorLocation();
			const float Metres = float(FVector::Dist2D(OfferSpot, CarLoc)) * .01f;
			const FVector To = OfferSpot - CarLoc;
			const float RelYaw = FMath::UnwindDegrees(float(To.Rotation().Yaw - Trip.Car()->GetActorRotation().Yaw));
			const FString DistTag = FMath::Abs(RelYaw) < 18.f ? FString::Printf(TEXT("%d m ahead"), FMath::RoundToInt(Metres))
				: FString::Printf(TEXT("%d m %s"), FMath::RoundToInt(Metres), RelYaw < 0.f ? TEXT("left") : TEXT("right"));

			const FString GetLine = TEXT("+ ") + Info->Get;
			const FString CostLine = TEXT("- ") + Info->Cost;
			const float TitleW = Measure(Info->Title, Font(EFont::Sign, 30)).X + Measure(DistTag, Font(EFont::Black, 22)).X + 26.f;
			const float TextW = FMath::Max3(TitleW, Measure(GetLine, Font(EFont::ExtraBold, 23)).X, Measure(CostLine, Font(EFont::ExtraBold, 23)).X);
			const float BoxW = FMath::Clamp(TextW + 132.f, 340.f, 560.f);
			const float BoxH = 120.f;

			FVector2f Proj;
			const bool bOnScreen = ProjectWorldPoint(Trip, OfferSpot + FVector(0., 0., 950.), W, H, Proj) && Proj.X > 40.f && Proj.X < W - 40.f && Proj.Y > 60.f && Proj.Y < H * .72f;
			const float Scale = bOnScreen ? FMath::GetMappedRangeValueClamped(FVector2f(22.f, 120.f), FVector2f(.96f, .74f), Metres) : .92f;
			const FVector2f Mid = bOnScreen
				? FVector2f(FMath::Clamp(Proj.X, BoxW * Scale * .5f + 20.f, W - BoxW * Scale * .5f - 20.f), FMath::Clamp(Proj.Y, 180.f, H * .56f))
				: FVector2f(W * .5f, 124.f);

			const float PopIn = OfferSince <= 0.f ? 1.f : FMath::Max(Pop(OfferSince / .28f), .2f);
			const FPainter Card = P.Group(Mid - FVector2f(BoxW, BoxH) * .5f, { BoxW, BoxH }, Scale * PopIn, 0.f, { .5f, .5f });
			TripExtras::Cover(Mid - FVector2f(BoxW, BoxH) * .5f * Scale, FVector2f(BoxW, BoxH) * Scale);
			Card.Plate(EPlate::Navy, { 0.f, 0.f }, { BoxW, BoxH });
			Card.Fill({ 10.f, 12.f }, { 8.f, BoxH - 24.f }, Info->Color, 4.f);
			if (!Info->Icon.IsEmpty() && HasPicture(Info->Icon)) Card.Image(Info->Icon, { 28.f, 22.f }, { 74.f, 74.f });
			else Card.Circle({ 65.f, 60.f }, 32.f, Info->Color, 4.f, Cream);
			Card.Text(Info->Title, { 114.f, 10.f }, EFont::Sign, Fit(Info->Title, EFont::Sign, 30.f, BoxW - 230.f), Mustard);
			Card.Text(DistTag, { BoxW - 22.f, 14.f }, EFont::Black, 22.f, Cream, EAlign::Right);
			Card.Text(GetLine, { 114.f, 50.f }, EFont::ExtraBold, Fit(GetLine, EFont::ExtraBold, 23.f, BoxW - 134.f), Hex(0x6EE7B7));
			Card.Text(CostLine, { 114.f, 82.f }, EFont::ExtraBold, Fit(CostLine, EFont::ExtraBold, 23.f, BoxW - 134.f), Hex(0xFF8A80));
			P.Layer = Card.Layer;
		}

		// 2. Active deal timers and persistent pact badges (top right, clear of clock, boss bar, dares, and weapons)
		const auto DrawTimerCard = [&](const FString& Heading, const FString& Sub, float LeftSec, float FullSec, const FLinearColor& BarColor, bool bUrgent)
		{
			constexpr float CardW = 336.f, CardH = 92.f;
			const FVector2f At(W - 30.f - CardW, TripExtras::PlaceRight(CardH));
			P.Plate(bUrgent ? EPlate::Red : EPlate::Navy, At, { CardW, CardH });
			P.Text(Heading, At + FVector2f(18.f, 10.f), EFont::Sign, Fit(Heading, EFont::Sign, 24.f, 210.f), Mustard);
			P.Text(Watch(FMath::CeilToFloat(LeftSec)), At + FVector2f(CardW - 18.f, 8.f), EFont::Black, 28.f, bUrgent ? Cream : Mustard, EAlign::Right);
			P.Text(Sub, At + FVector2f(18.f, 40.f), EFont::Bold, Fit(Sub, EFont::Bold, 20.f, CardW - 36.f), Cream);
			P.Bar(At + FVector2f(18.f, 68.f), { CardW - 36.f, 14.f }, FMath::Clamp(LeftSec / FMath::Max(FullSec, .1f), 0.f, 1.f), BarColor, 6.f, true);
		};

		if (BetLeft > 0.f)
			DrawTimerCard(TEXT("Elite bet"), TEXT("Beat the marked elite"), BetLeft, BetFull, Mustard, BetLeft < 7.f);
		if (RushLeft > 0.f)
			DrawTimerCard(TEXT("Double trouble"), TEXT("2x XP and gas money"), RushLeft, RushFull, Hex(0xE01A7B), RushLeft < 7.f);
		if (bEarlyBossPending)
		{
			constexpr float CardW = 336.f, CardH = 54.f;
			const FVector2f At(W - 30.f - CardW, TripExtras::PlaceRight(CardH));
			P.Plate(EPlate::Teal, At, { CardW, CardH });
			P.Text(TEXT("Early boss: double prize"), At + FVector2f(CardW * .5f, 13.f), EFont::Sign, 23.f, Mustard, EAlign::Center);
		}
		if (Curses > 0 || Swaps > 0)
		{
			FString BadgeLine;
			if (Curses > 0) BadgeLine += FString::Printf(TEXT("Curse x%d"), Curses);
			if (Swaps > 0) BadgeLine += (BadgeLine.IsEmpty() ? TEXT("") : TEXT("   ")) + FString::Printf(TEXT("Chop shop x%d"), Swaps);
			const float PillW = FMath::Max(Measure(BadgeLine, Font(EFont::ExtraBold, 22)).X + 36.f, 160.f);
			const FVector2f At(W - 30.f - PillW, TripExtras::PlaceRight(40.f));
			P.Fill(At, { PillW, 40.f }, Ink.CopyWithNewOpacity(.78f), 12.f);
			P.Text(BadgeLine, At + FVector2f(PillW * .5f, 8.f), EFont::ExtraBold, 22.f, Hex(0xF6AD55), EAlign::Center);
		}
	}

	bool ShouldTake(const ARoadTrip& Trip) const
	{
		const FTripDealInfo* Info = OfferedInfo();
		if (!Info) return false;
		const float Hp = Trip.CarHealth() / FMath::Max(Trip.CarMax(), 1.f);
		const float Sec = Trip.News.RoundSeconds;
		const float BossIn = Trip.bWonTrip ? 999.f : Trip.BossTime(Trip.BossCount) - Sec;
		const int32 Level = Trip.Rank;
		switch (Info->Kind)
		{
		case ETripDeal::CursedCard:
			return (Curses == 0 && Hp >= .58f && Sec < 780.f) || (Curses == 1 && Hp >= .78f && Sec < 540.f);
		case ETripDeal::BloodChest:
			return Hp >= .76f && Trip.BossId == 0 && BossIn > 22.f;
		case ETripDeal::EliteBet:
			return Level >= 6 && Hp >= .62f && Trip.BossId == 0 && BossIn > 35.f;
		case ETripDeal::EarlyBoss:
			return Hp >= .74f && Level >= FMath::Max(4, int32(Sec / 55.f)) && Trip.BossId == 0 && Curses <= 1;
		case ETripDeal::ScrapSwap:
			return Swaps == 0 && Hp >= .70f && Curses < 2;
		case ETripDeal::RushHour:
			return Hp >= .72f && Level >= 5 && Trip.BossId == 0 && BossIn > 45.f && Curses < 2;
		case ETripDeal::Num:
			return false;
		}
		return false;
	}

	void Clear(ARoadTrip& Trip)
	{
		Curses = 0;
		Swaps = 0;
		BetLeft = 0.f;
		BetEliteId = 0;
		bEarlyBossPending = false;
		RushLeft = 0.f;
		bOffered = false;
		OfferedIndex = INDEX_NONE;
		Trip.Meta.Refresh(Trip);
	}
};

namespace
{
	FTripDeals& OnlyDeals() { static FTripDeals One; return One; }
}

FTripExtra& TheTripDeals() { return OnlyDeals(); }

bool TripDeals::State(FOfferState& Out)
{
	const FTripDeals& D = OnlyDeals();
	Out = FOfferState();
	Out.bOffered = D.bOffered;
	if (const FTripDealInfo* Info = D.OfferedInfo()) { Out.Name = Info->Name; Out.Kind = Info->Kind; }
	Out.Spot = D.OfferSpot;
	Out.Since = D.OfferSince;
	Out.Curses = D.Curses;
	Out.Swaps = D.Swaps;
	Out.Taken = D.TakenCount;
	Out.Skipped = D.SkippedCount;
	Out.bBetActive = D.BetLeft > 0.f;
	Out.bEarlyBossPending = D.bEarlyBossPending;
	Out.bRushActive = D.RushLeft > 0.f;
	Out.BetLeft = D.BetLeft;
	Out.RushLeft = D.RushLeft;
	return D.bOffered;
}

bool TripDeals::ShouldTakeClever(const ARoadTrip& Trip)
{
	return OnlyDeals().ShouldTake(Trip);
}

bool TripDeals::OfferNow(ARoadTrip& Trip, FName Which, bool bRightAhead)
{
	return OnlyDeals().SpawnOffer(Trip, Which, bRightAhead);
}

bool TripDeals::AcceptNow(ARoadTrip& Trip)
{
	return OnlyDeals().AcceptOffer(Trip);
}

void TripDeals::ClearNow(ARoadTrip& Trip)
{
	OnlyDeals().Clear(Trip);
}

namespace
{
	FTunePageMaker DealsPage(TEXT("Road Trip deals"), 48, [](FTunePage& P, UTunePanel& Panel)
	{
		P.Group = ETuneGroup::Modes;
		UTunePanel* Me = &Panel;
		const auto OnTrip = [](UWorld* World) { return ARoadTrip::In(World) != nullptr; };
		P.Switch(TEXT("Deals at the roadside"), "TripDeals", [] { return TripDeals::bOn; }, [](bool b) { TripDeals::bOn = b; }).Starts(1).EveryCar();
		P.Number(TEXT("First deal after"), TEXT("s"), "TripDealsFirst", 5, 10, 240, 0,
			[] { return TripDeals::First; }, [](double V) { TripDeals::First = float(V); }).Starts(75).EveryCar();
		P.Number(TEXT("Time between deals"), TEXT("s"), "TripDealsGap", 5, 20, 300, 0,
			[] { return TripDeals::Gap; }, [](double V) { TripDeals::Gap = float(V); }).Starts(115).EveryCar();
		P.Number(TEXT("Deal marker distance ahead"), TEXT("m"), "TripDealsAhead", 5, 25, 160, 0,
			[] { return TripDeals::Ahead; }, [](double V) { TripDeals::Ahead = float(V); }).Starts(88).EveryCar();
		P.Number(TEXT("Deal marker side offset"), TEXT("m"), "TripDealsSide", 2, 0, 50, 0,
			[] { return TripDeals::Side; }, [](double V) { TripDeals::Side = float(V); }).Starts(21).EveryCar();
		P.Number(TEXT("Deal marker pickup width"), TEXT("m"), "TripDealsWide", .5, 4, 20, 1,
			[] { return TripDeals::Wide; }, [](double V) { TripDeals::Wide = float(V); }).Starts(8.5).EveryCar();
		P.Number(TEXT("Deal reward size"), TEXT("x"), "TripDealsReward", .1, .25, 3, 2,
			[] { return TripDeals::RewardScale; }, [](double V) { TripDeals::RewardScale = float(V); }).Starts(1).EveryCar();
		P.Number(TEXT("Deal risk size"), TEXT("x"), "TripDealsRisk", .1, .25, 3, 2,
			[] { return TripDeals::RiskScale; }, [](double V) { TripDeals::RiskScale = float(V); }).Starts(1).EveryCar();
		P.Choice(TEXT("Offer a roadside deal now (Enter)"), NAME_None, []
		{
			TArray<FString> Labels;
			for (const FTripDealInfo& D : TripDeals::All()) Labels.Add(D.Title + TEXT(" / ") + D.Get + TEXT(" / ") + D.Cost);
			return Labels;
		}, [] { return TestDealChoice; }, [](int32 Idx) { TestDealChoice = Idx; })
			.OnEnter([Me]
			{
				ARoadTrip* R = ARoadTrip::In(Me->World());
				const TArray<FTripDealInfo>& All = TripDeals::All();
				if (R && All.IsValidIndex(TestDealChoice)) TripDeals::OfferNow(*R, All[TestDealChoice].Name, true);
			}).When(OnTrip);
		P.Action(TEXT("Accept the offered deal now"),
			[Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) TripDeals::AcceptNow(*R); },
			[] { TripDeals::FOfferState S; if (!TripDeals::State(S)) return FString(TEXT("None")); const FTripDealInfo* Info = TripDeals::Find(S.Name); return Info ? Info->Title : S.Name.ToString(); }).Live().When(OnTrip);
		P.Action(TEXT("Clear deal curses and timers"),
			[Me] { if (ARoadTrip* R = ARoadTrip::In(Me->World())) TripDeals::ClearNow(*R); },
			[] { TripDeals::FOfferState S; TripDeals::State(S); return FString::Printf(TEXT("Curses %d, Swaps %d"), S.Curses, S.Swaps); }).Live().When(OnTrip);
	}, [](UWorld* World) { return FGameModes::InMenu("RoadTrip") || ARoadTrip::In(World) != nullptr; });
}
